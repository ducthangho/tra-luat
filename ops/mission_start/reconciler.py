"""Bộ reconciler canonical duy nhất cho mọi đường gọi (manual, scheduled, auto) của một Mission Issue.
Một lượt chạy: đọc đủ nguồn bền -> kiểm chuỗi -> đối chiếu lần ghi dở -> kiểm witness và fact đã tiêu thụ ->
dựng lại projection -> xét ngưỡng dừng -> xử lý tối đa process_page_size fact. Kết quả là (outcome, needs_wake)."""
from types import SimpleNamespace
import schema as S
from gate import AmbiguousError, BusyError, StaleFenceError
MAX_PAGES = 50
FROZEN_COMMAND = ("gh-1814", "gh-1814-r1-start-7912476617")  # #1821 R3 §3.4: cấm gửi lại #1814
MARKER_OF = {"state_event": "state_event", "paused_event": "state_event", "audit": "audit", "state_projection": "state_projection"}
AFTER_POST = {"state_event": "after_append_before_response", "audit": "after_audit_before_response", "paused_event": "after_paused_before_response",
              "state_projection": "after_projection_before_readback"}
class IntegrityError(Exception): """Chuỗi bền không còn đáng tin: không được nối thêm bất cứ thứ gì vào nó."""
def _order(comment): return S.parse_utc(comment["created_at"]), comment["id"]
def _classify(snap, kind, item):
    try: obj = S.parse_marker(kind, item["body"])
    except S.SchemaError as exc: return snap.broken.append(f"{kind} {item['id']}: {exc}")
    if kind != "state_projection" and item["updated_at"] != item["created_at"]: snap.broken.append(f"{kind} {item['id']} đã bị sửa")
    if kind == "state_projection": snap.projections.append((item["id"], obj))
    else: (snap.events if kind == "state_event" else snap.audits).append((_order(item), obj))
def _durable(snap, kind):
    objects = {"state_event": snap.events, "audit": snap.audits, "state_projection": [obj for _, obj in snap.projections]}[MARKER_OF[kind]]
    return [S.canonical_sha256(obj) for obj in objects]
def _settled(snap):
    """object_id của mọi fact đã kết toán, cả chấp nhận lẫn từ chối."""
    return {event["object_id"] for event in snap.events[:1]} | {record["object_id"] for record in snap.audits if record["fact_kind"] != "incident"}
def _consumed_violation(snap):
    """Fact đã dùng bị sửa hoặc xoá. Chỉ xét actor trong allowlist, để người lạ xoá comment của mình không dừng được Mission."""
    used = [(event["object_id"], event["command_content_sha256"]) for event in snap.events[:1]]
    used += [(record["object_id"], record["received_content_sha256"]) for record in snap.audits if record["fact_kind"] != "incident" and record["actor"] in S.ALLOWLIST]
    for object_id, stored in used:
        fact = snap.by_id.get(int(object_id))
        if fact is None or S.raw_utf8_sha256(fact["body"]) != stored: return f"fact {object_id} đã tiêu thụ với băm {stored} bị sửa hoặc xoá"
    return None
def _seal(event):
    event["state_hash"] = S.canonical_sha256(event["checkpoint"])
    return S.validate_state_event({**event, "event_hash": S.canonical_sha256(event)})
def _projection(snap):
    """Dựng trọn projection từ chuỗi: checkpoint của event cuối, định danh và hạn của event start gốc."""
    start, last = snap.events[0], snap.events[-1]
    return {"schema": "mission_state_projection.v1", "checkpoint": last["checkpoint"], "command_id": start["command_id"],
            "event_id": last["event_id"], "activation_close_utc": start["activation_close_utc"], "state_hash": last["state_hash"]}

class MissionStartReconciler:
    def __init__(self, gate, transport, repo, mission_id, *, holder_id, clock, invocation_mode="manual", mode="shadow-channel", allow_fixture_resume=False, fetch_page_size=100,
                 process_page_size=10, expected_generation=None, approved_channels=None, budget_used=None, authorized_command=None, test_hook=None, test_backlog_count=None):
        if mode not in ("shadow-channel", "live"): raise ValueError(f"mode lạ: {mode}")
        if mode == "live" and (allow_fixture_resume or test_hook or test_backlog_count is not None or authorized_command is None):
            raise ValueError("--mode live cấm allow_fixture_resume, mọi hook thử nghiệm, và đòi đúng một lệnh đã được E4 cho phép")
        if not 1 <= fetch_page_size <= 100 or process_page_size < 1: raise ValueError("cỡ trang ngoài miền")
        self.gate, self.transport, self.repo, self.mission_id = gate, transport, repo, mission_id
        self.holder_id, self.clock, self.invocation_mode, self.mode = holder_id, clock, invocation_mode, mode
        self.allow_fixture_resume, self.expected_generation = allow_fixture_resume, expected_generation
        self.fetch_page_size, self.process_page_size = fetch_page_size, process_page_size
        self.approved_channels, self.authorized_command = dict(approved_channels or {}), authorized_command
        self.initial_budget = budget_used or {"agent_invocations": 0, "cloud_minutes": 0}
        self.hook, self.backlog_count = test_hook or (lambda boundary: None), test_backlog_count
        self.observations, self.lease_readback, self.recovered = [], None, False
    def run(self):
        try:
            with self.gate.session(self.holder_id):
                self.hook("lock_held")
                return self._run_locked()
        except BusyError: return "BUSY", False
        except AmbiguousError: return "AMBIGUOUS", False
        except (S.Hold, S.TransportError, StaleFenceError) as exc:
            self.observations.append(f"hold: {exc}")
            return "HOLD", False
    def _read(self):  # --- Đọc nguồn bền ---
        issue, comments, broken = self.transport.get_issue(), {}, []
        for page in range(1, MAX_PAGES + 1):
            batch = self.transport.list_comments(page, self.fetch_page_size)
            for item in batch:
                if comments.setdefault(item["id"], item) != item: broken.append(f"object {item['id']} khác nội dung giữa hai trang")
            if len(batch) < self.fetch_page_size: break
        else: raise S.Hold("vượt trần số trang")
        if len(comments) < issue["comments"]: raise S.Hold("đọc thiếu comment")
        snap = SimpleNamespace(issue=issue, by_id=comments, broken=broken, events=[], audits=[], projections=[], facts=[], resumes=[])
        for item in comments.values():
            kind, heading = S.marker_kind(item["body"]), item["body"].split("\n", 1)[0].strip()
            if kind is None: {"/mission start": snap.facts, "/mission resume": snap.resumes}.get(heading, []).append(item)
            elif not S.is_trusted(item): self.observations.append(f"bỏ qua marker giả mạo {item['id']}")
            else: _classify(snap, kind, item)
        snap.events = [event for _, event in sorted(snap.events, key=lambda pair: pair[0])]
        snap.audits = [record for _, record in sorted(snap.audits, key=lambda pair: pair[0])]
        return snap
    def _genesis(self, snap):
        genesis = S.parse_mission_issue(snap.issue["body"])
        if genesis["mission_id"] != self.mission_id or not S.is_trusted(snap.issue): raise S.Hold("thân Issue không phải Mission được giao hoặc không do chủ kho lập")
        if not snap.events and genesis["state"] != "proposed": raise S.Hold("chưa có event mà trạng thái bền khác proposed")
        return genesis
    def _verify_chain(self, snap, genesis):  # --- Kiểm chuỗi, witness và fact đã tiêu thụ ---
        if snap.broken: raise IntegrityError("; ".join(snap.broken))
        if len(snap.projections) > 1: raise IntegrityError("nhiều hơn một state-projection")
        previous = S.genesis_hash(genesis, self.repo)
        for index, event in enumerate(snap.events):
            point = event["checkpoint"]
            if event["event_type"] != ("start", "paused")[min(index, 1)] or index > 1: raise IntegrityError("thứ tự event không hợp lệ")
            if event["prev_event_hash"] != previous: raise IntegrityError("đứt prev_event_hash")
            body = {key: value for key, value in event.items() if key != "event_hash"}
            if event["state_hash"] != S.canonical_sha256(point) or event["event_hash"] != S.canonical_sha256(body): raise IntegrityError("sai state_hash hoặc event_hash")
            kept = {**snap.events[0]["checkpoint"], "state": point["state"], "state_revision": index + 1, "last_consumed_event_id": event["event_id"],
                    "mission_id": genesis["mission_id"], "revision": genesis["revision"], "plan_hash": genesis["plan_hash"]}
            if point != kept or event["activation_close_utc"] != genesis["activation_close_utc"]: raise IntegrityError("checkpoint lệch genesis hoặc event start")
            previous = event["event_hash"]
        keys = [S.audit_key(record) for record in snap.audits]
        if len(set(keys)) != len(keys) or any((record["repo"], record["mission_id"]) != (self.repo, self.mission_id) for record in snap.audits):
            raise IntegrityError("audit trùng khoá hoặc sai Mission")
        if not snap.events and any(p["checkpoint"]["state"] != "proposed" for _, p in snap.projections): raise IntegrityError("có projection khác proposed trước start")
    def _recover_in_flight(self, snap):
        """Đối chiếu chỉ-đọc lần ghi dở. Trả outcome để dừng, hoặc None khi được đi tiếp."""
        intent = self.gate.in_flight()
        if intent is None: return ("AMBIGUOUS", False) if self.gate.read_fence()["ambiguous_block"] else None
        if intent["expected_object_sha256"] in _durable(snap, intent["kind"]):
            self.gate.commit(intent)
            if intent["kind"] in ("audit", "state_projection"): self.gate.settle(intent)
        elif intent["kind"] == "state_projection" and snap.projections: self.gate.clear_ambiguous_projection(intent)
        elif intent["status"] in ("committed_verified", "settled"): raise IntegrityError("event đã xác minh nay biến mất")
        else:
            self.gate.mark_ambiguous(intent)
            return "AMBIGUOUS", False
        self.gate.adopt(self.holder_id)
        self.recovered = True
        return None
    def _run_locked(self):  # --- Một lượt dưới khoá ---
        snap = self._read()
        genesis = self._genesis(snap)
        try:
            self._verify_chain(snap, genesis)
            halted = self._recover_in_flight(snap)
            if halted: return halted
            durable = {"events": _durable(snap, "state_event"), "rejected": _durable(snap, "audit")}
            if self.gate.witness() != durable: raise IntegrityError("nguồn bền lệch witness.json")
        except IntegrityError as exc: return self._chain_broken(snap, genesis, str(exc))
        settled, violation = _settled(snap), _consumed_violation(snap)
        pending = [fact for fact in snap.facts if str(fact["id"]) not in settled]
        count = len(pending) if self.backlog_count is None else self.backlog_count
        overloaded = count >= genesis["envelope"]["max_inbox_backlog"]
        if snap.events: stopped = self._after_start(snap, genesis, pending, violation, overloaded)
        else: stopped = self._before_start(snap, genesis, pending, violation, overloaded, count)
        if stopped: return stopped
        if not pending: return "IDLE", False
        return self._process(snap, genesis, pending)
    def _after_start(self, snap, genesis, pending, violation, overloaded):
        fence, paused = self.gate.read_fence(), snap.events[-1]["event_type"] == "paused"
        if [obj for _, obj in snap.projections] != [_projection(snap)]:
            if fence["writes_closed"]: return "HOLD", False
            self._project(snap)
            return ("PAUSED", False) if paused else ("RECOVERED", bool(pending or violation))
        if paused: return "PAUSED", False
        if fence["writes_closed"]:
            if violation: self.gate.incident("integrity_violation", violation)
            return ("HOLD" if pending or violation else "IDLE"), False
        unfinished = next((record for record in snap.audits if record["fact_kind"] == "incident"), None)
        if unfinished: return self._f06(snap, unfinished["decision_code"], None)
        if violation: return self._f06(snap, "integrity_violation", violation)
        if overloaded: return self._f06(snap, "overload_blocked", sorted(str(fact["id"]) for fact in pending))
        # Đã khoá phát việc mà chưa có audit incident: F06 bị ngắt trước bước 2, xung đột còn trong hàng đợi thì làm nốt.
        conflict = next((fact for fact in pending if self._redelivery(snap, fact) == "conflict"), None) if fence["dispatch_locked"] else None
        if conflict: return self._handle(snap, genesis, conflict)
        if self.recovered: return "RECOVERED", bool(pending)
        return ("BLOCKED", False) if fence["dispatch_locked"] else None
    def _before_start(self, snap, genesis, pending, violation, overloaded, count):
        if violation: return self._violated(snap, genesis, violation)
        if self.gate.read_fence()["writes_closed"]: return ("HOLD" if pending else "IDLE"), False
        if overloaded: self._block_external(snap, genesis, f"backlog {count} >= {genesis['envelope']['max_inbox_backlog']}", "HOLD")
        block = self.gate.active_block()
        if block is not None:
            if block["reason"].startswith("integrity"): return "BLOCKED", False
            return self.allow_fixture_resume and self._resume(snap, genesis, block, pending, overloaded) or ("HOLD", False)
        return ("RECOVERED", bool(pending)) if self.recovered else None
    def _violated(self, snap, genesis, detail):
        """Fact bị xâm phạm trên chuỗi còn tin được: sau start là F06, trước start là chặn ngoài."""
        if snap.events: return self._f06(snap, "integrity_violation", detail)
        self.gate.incident("integrity_violation", detail)
        return self._block_external(snap, genesis, f"integrity: {detail}", "BLOCKED")
    def _chain_broken(self, snap, genesis, reason):
        self.gate.incident("chain_broken", reason)
        if snap.events:
            self.gate.lock_dispatch()
            return "BLOCKED", False
        return self._block_external(snap, genesis, f"integrity: {reason}", "BLOCKED")
    def _block_external(self, snap, genesis, reason, outcome):
        """§3.7: chưa có start thì chặn ở ngoài chuỗi, giữ đủ mọi fact, không ghi event paused giả.
        Khối đang mở giữ nguyên block_id; chỉ sự cố toàn vẹn mới được thay một khối quá tải."""
        current = self.gate.active_block()
        if current is not None and (current["reason"].startswith("integrity") or not reason.startswith("integrity")): return outcome, False
        facts = [{"object_id": str(fact["id"]), "content_sha256": S.raw_utf8_sha256(fact["body"])} for fact in sorted(snap.facts, key=_order)]
        receipt = {"schema": "external_block_receipt.v1", "repo": self.repo, "mission_id": self.mission_id, "prior_state": None if snap.events or snap.projections
                   else "proposed", "revision": genesis["revision"], "plan_hash": genesis["plan_hash"], "cursor": snap.audits[-1]["object_id"] if snap.audits else None,
                   "facts_snapshot": facts, "reason": reason, "budget_used": self._budget(), "activated_at_utc": None, "budget_limit": genesis["budget_limit"]}
        block_id = f"block-{S.canonical_sha256(receipt)[:32]}"
        self.gate.block({**receipt, "block_id": block_id, "created_at_utc": self.clock()})
        return outcome, False
    def _budget(self): return self.gate.carried_budget() or self.initial_budget
    def _process(self, snap, genesis, pending):  # --- Xử lý fact ---
        queue = sorted(pending, key=_order)
        for _ in range(min(self.process_page_size, len(queue))):
            fact = self._original_first(queue)
            queue.remove(fact)
            stopped = self._handle(snap, genesis, fact)
            if stopped: return stopped
        return ("PAGE", True) if queue else ("DONE", False)
    def _key(self, fact):
        try: command = S.parse_start_command(fact["body"])
        except S.SchemaError: return None, None
        return (command.get("repo", self.repo), command["mission_id"], command["revision"], command["command_id"]), command
    def _original_first(self, queue):
        """Bản giao lại không được thế chỗ bản gốc còn chờ, kể cả khi nó đứng trước trong thứ tự."""
        head, (key, _) = queue[0], self._key(queue[0])
        twins = [fact for fact in queue[1:] if key is not None and self._key(fact)[0] == key]
        proof = self.transport.get_dedup_proof(head["id"]) if twins else None
        named = proof.get("original_object_id") if type(proof) is dict else None
        return next((fact for fact in twins if str(fact["id"]) == named), head)
    def _redelivery(self, snap, fact):
        """§3.2: None là lệnh mới (kể cả người lạ chép command_id), "duplicate" là giao lại có chứng cứ, còn lại là "conflict"."""
        key, command = self._key(fact)
        if key is None or not S.is_trusted(fact): return None
        used = [event["object_id"] for event in snap.events[:1]]
        used += [record["object_id"] for record in snap.audits if record["fact_kind"] == "mission_start" and record["decision_code"] != "duplicate"]
        originals = [snap.by_id[int(object_id)] for object_id in used if int(object_id) in snap.by_id]
        original = next((item for item in originals if S.is_trusted(item) and self._key(item)[0] == key), None)
        if original is None: return None
        same, frozen = original["body"] == fact["body"], (command["mission_id"], command["command_id"]) == FROZEN_COMMAND
        if frozen or not same or not self._proof_valid(fact, original, command): return "conflict"
        return "duplicate"
    def _proof_valid(self, fact, original, command):
        try: proof = S.check_closed(self.transport.get_dedup_proof(fact["id"]), S.DEDUP_PROOF, "dedup_channel_proof")
        except S.SchemaError: return False
        actor = fact["user"]["login"]
        return (self.approved_channels.get(proof["channel_id"]) == proof["verified_by"] and proof["original_object_id"] == str(original["id"]) and proof["actor"] == actor
                and original["user"]["login"] == actor and proof["linked_command_id"] == command["command_id"] and proof["decision_url"] == command["decision_url"])
    def _handle(self, snap, genesis, fact):
        """Trả outcome để dừng lượt chạy, hoặc None khi fact đã kết toán (audit hoặc start) và được xét fact kế tiếp."""
        relation = self._redelivery(snap, fact)
        if relation == "conflict":
            return self._violated(snap, genesis, f"fact {fact['id']} trùng khoá lệnh, băm {S.raw_utf8_sha256(fact['body'])}, thiếu chứng cứ kênh")
        if relation == "duplicate": return self._audit(snap, fact, "duplicate")
        try:
            first = self._evaluate(snap, genesis, fact, S.parse_start_command)
            self.hook("before_intent")
            second = self._second_check(snap, genesis, fact, first)
        except S.Reject as verdict: return self._audit(snap, fact, verdict.code)
        return self._accept(snap, genesis, fact, second)
    def _second_check(self, snap, genesis, fact, first):
        """Mốc 2, ngay trước intent: đọc lại toàn bộ nguồn và xét lại đủ tiền điều kiện (A) và (B)."""
        fresh = self._read()
        if (fresh.broken or fresh.issue["body"] != snap.issue["body"] or fresh.by_id.get(fact["id"]) != fact
                or fresh.events != snap.events or fresh.projections != snap.projections): raise S.Hold("nguồn đổi giữa hai mốc kiểm")
        second = self._evaluate(fresh, genesis, fact, S.parse_start_command)
        if second.decision_sha != first.decision_sha: raise S.Hold("quyết định đổi giữa hai mốc kiểm")
        return second
    def _evaluate(self, source, genesis, fact, parser):
        """Các bước chạy đúng theo REJECTION_PRIORITY; bước đầu tiên bác hoặc giữ là kết luận."""
        point = source.events[-1]["checkpoint"] if source.events else {"state": "proposed", "state_revision": 0}
        try:
            command = parser(fact["body"])
            S.check_command_context(command, genesis, point["state_revision"], self.expected_generation)
        except S.SchemaError as exc: raise S.Reject("invalid_schema", str(exc)) from exc
        target = S.DECISION_URL.fullmatch(command["decision_url"])
        local = (target[1], int(target[2])) == (self.repo, self.transport.issue_number)
        case = SimpleNamespace(command=command, genesis=genesis, fact=fact, source=source, point=point, local=local,
                               decision=source.by_id.get(int(target[3])) if local else None, decision_sha=None, now=self.clock())
        for code in S.REJECTION_PRIORITY[1:]: getattr(self, f"_check_{code}")(case)
        return case
    def _check_revoked(self, case):
        revision = min(case.command["revision"], case.genesis["revision"])  # lệnh nhắm revision đã bị MCR thay là revoked, không phải mismatch
        S.scan_revocations(list(case.source.by_id.values()), case.command["decision_url"], self.repo, self.mission_id, revision)
    def _check_denied(self, case):
        S.check_actor(case.fact["user"])
        if case.fact["updated_at"] != case.fact["created_at"]: raise S.Hold("comment lệnh đã bị sửa")
        if case.local and case.decision is None: raise S.Hold("không đọc được comment quyết định")
        actors = [case.fact["user"]["login"]]
        if case.decision is not None:
            S.check_actor(case.decision["user"])
            S.check_decision_integrity(case.decision)
            case.decision_sha = S.raw_utf8_sha256(case.decision["body"])
            actors.append(case.decision["user"]["login"])
        for actor in dict.fromkeys(actors): S.check_permission(*self.transport.get_permission(actor))
    def _check_out_of_window(self, case):
        if case.decision is not None: S.check_window(case.genesis, case.fact["created_at"], case.decision["created_at"], case.now)
    def _check_mismatch(self, case): S.check_match(case.command, case.genesis, self.repo, self.transport.issue_number, case.decision, self.expected_generation)
    def _check_stale(self, case): S.check_fresh(case.command, case.point["state"], case.point["state_revision"])
    def _write(self, snap, kind, obj, target_key, parent_event_id=None):  # --- Ghi hai pha ---
        """kiểm schema -> intent bền -> capability -> POST -> đọc lại -> witness. Không rõ kết quả thì chặn, không gửi lại."""
        expected, body = S.canonical_sha256(obj), S.render_marker(MARKER_OF[kind], obj)
        intent = self.gate.prepare(kind, expected, target_key, parent_event_id)
        fence = self.gate.read_fence()
        try: cap = self.gate.authorize_write(self.holder_id, fence["fence_epoch"], kind)
        except StaleFenceError:
            self.gate.abort(intent)
            raise
        self.gate.dispatch(intent)
        if kind == "state_event": self.hook("after_dispatched_before_append")
        try:
            if kind == "state_projection": self.transport.upsert_state_projection(cap, body, snap.projections[0][0] if snap.projections else None)
            else: getattr(self.transport, f"post_{kind}")(cap, body)
            self.hook(AFTER_POST[kind])
            fresh = self._read()
            if fresh.broken or expected not in _durable(fresh, kind): raise S.Hold("đọc lại không thấy bản ghi vừa gửi")
        except (S.TransportError, S.Hold) as exc:
            self.gate.mark_ambiguous(intent)
            raise AmbiguousError(str(exc)) from exc
        self.gate.commit(intent)
        if kind in ("audit", "state_projection"): self.gate.settle(intent)
        snap.events, snap.audits, snap.projections = fresh.events, fresh.audits, fresh.projections
    def _audit(self, snap, fact, code, fact_kind="mission_start", block_id=None):
        self._post_audit(snap, fact_kind, str(fact["id"]), S.raw_utf8_sha256(fact["body"]), code, (fact["user"]["login"] or "").strip() or "ghost",
                         S.extract_command_id(fact["body"]), block_id)
    def _post_audit(self, snap, fact_kind, object_id, digest, code, actor, command_id=None, block_id=None):
        self.hook("before_audit")
        record = {"schema": "mission_audit.v1", "repo": self.repo, "mission_id": self.mission_id, "fact_kind": fact_kind, "object_id": object_id,
                  "received_content_sha256": digest, "decision_code": code, "command_id": command_id, "actor": actor, "created_at_utc": self.clock(), "block_id": block_id}
        self._write(snap, "audit", record, S.audit_key(record))
    def _accept(self, snap, genesis, fact, case):
        command, digest = case.command, S.raw_utf8_sha256(fact["body"])
        authorized = {key: command[key] for key in ("command_id", "revision", "plan_hash")}
        if self.mode == "live" and authorized != self.authorized_command: raise S.Hold("lệnh không phải lệnh được E4 cho phép")
        identity = [self.repo, self.mission_id, command["revision"], command["command_id"], str(fact["id"]), digest]
        event_id = f"start-{S.canonical_sha256(identity)[:32]}"
        point = {"mission_id": self.mission_id, "revision": command["revision"], "plan_hash": command["plan_hash"], "state": "running", "state_revision": 1,
                 "activated_at_utc": case.now, "budget_used": self._budget(), "budget_limit": genesis["budget_limit"], "last_consumed_event_id": event_id}
        event = _seal({"schema": "mission_state_event.v1", "event_type": "start", "event_id": event_id, "checkpoint": point, "command_id": command["command_id"],
                       "object_id": str(fact["id"]), "command_content_sha256": digest, "decision_url": command["decision_url"], "actor": fact["user"]["login"],
                       "activated_at_utc": case.now, "invocation_mode": self.invocation_mode, "activation_close_utc": genesis["activation_close_utc"],
                       "prev_event_hash": S.genesis_hash(genesis, self.repo), "pause_reason": None, "evidence_hash": None})
        self._write(snap, "state_event", event, event_id)
        self.hook("after_response_before_projection")
        self._project(snap)
        expected = {**point, "event_id": event_id, "command_id": command["command_id"], "activation_close_utc": genesis["activation_close_utc"]}
        self.lease_readback = S.verify_lease_eligibility_readback(snap.events[-1], snap.projections[0][1], self.gate.read_fence(), expected, self.clock())
    def _project(self, snap):
        projection = _projection(snap)
        self._write(snap, "state_projection", projection, "state_projection", projection["event_id"])
    def _f06(self, snap, code, evidence):
        """F06: khoá phát việc -> audit -> event paused -> projection paused -> đóng cổng ghi (trong settle)."""
        self.gate.lock_dispatch()
        record = next((item for item in snap.audits if item["fact_kind"] == "incident"), None)
        if record is None:
            digest = S.canonical_sha256([code, evidence])
            self.gate.incident(code, str(evidence))
            self._post_audit(snap, "incident", f"incident-{digest[:32]}", digest, code, "system")
            record = next(item for item in snap.audits if item["fact_kind"] == "incident")
        last = snap.events[-1]
        event_id = f"paused-{S.canonical_sha256([last['event_hash'], S.audit_key(record)])[:32]}"
        point = {**last["checkpoint"], "state": "paused", "last_consumed_event_id": event_id, "state_revision": last["checkpoint"]["state_revision"] + 1}
        cleared = dict.fromkeys(("command_id", "object_id", "command_content_sha256", "decision_url"))
        event = {key: value for key, value in last.items() if key != "event_hash"}
        event = _seal({**event, **cleared, "event_type": "paused", "event_id": event_id, "actor": "system", "invocation_mode": self.invocation_mode,
                            "checkpoint": point, "pause_reason": code, "prev_event_hash": last["event_hash"], "evidence_hash": S.canonical_sha256(record)})
        self._write(snap, "paused_event", event, event_id)
        self.hook("after_paused_before_projection")
        self._project(snap)
        return "PAUSED", False
    def _resume(self, snap, genesis, block, pending, overloaded):  # --- B2: chỉ trên fixture ---
        """Gỡ chặn ngoài, không phải start: vẫn proposed, không có t0, ngân sách giữ nguyên.
        Chỉ audit bền mang đúng block_id (schema buộc nó là resume_unblocked) mới gỡ được, nên lượt sau crash gỡ nốt mà không ghi audit kép."""
        settled = _settled(snap)
        queue = sorted((fact for fact in snap.resumes if str(fact["id"]) not in settled), key=_order)
        while True:
            approved = next((record for record in snap.audits if record["block_id"] == block["block_id"]), None)
            if approved is not None:
                digest = S.canonical_sha256(approved)
                self.gate.clear_block(block["block_id"], digest, block["budget_used"])
                return "UNBLOCKED", bool(pending)
            if not queue: return None
            fact = queue.pop(0)
            try:
                case = self._evaluate(snap, genesis, fact, S.parse_resume_command)
                if case.command["block_id"] != block["block_id"]: raise S.Reject("mismatch", "block_id không hiện hành")
                if overloaded: raise S.Reject("overload_blocked", "vẫn còn quá tải thật")
            except S.Reject as verdict: self._audit(snap, fact, verdict.code, "mission_resume")
            else: self._audit(snap, fact, "resume_unblocked", "mission_resume", block["block_id"])
