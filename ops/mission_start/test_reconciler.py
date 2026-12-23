"""Kiểm đóng bảng A1..F, Genesis R1 nguyên byte và 70 đột biến LA1..LISO của bộ xử lý canonical.
Đột biến chỉ KILLED khi ca đích ném đúng TargetFailure mang đúng nhãn đích; AssertionError khác, traceback hay
nhãn khác đều làm đỏ bộ kiểm, vì chúng không chứng minh được chốt đang thử có răng."""
import ast, io, json, os, sys, tempfile, types, unittest
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from pathlib import Path
sys.dont_write_bytecode = True
os.fsync = lambda fd: None  # độ bền trước mất điện không đo được ở đây; Shadow Gate L2 chạy fsync thật
import shadow_gate_l2 as L2
from shadow_gate_l2 import NOW, OWNER, REPO, USED, Mission
HERE = Path(__file__).resolve().parent
STACK = ("schema", "gate", "reconciler", "cli")
SOURCES = {name: (HERE / name).read_bytes() for name in ("schema.py", "gate.py", "reconciler.py", "cli.py", "shadow_gate_l2.py")}

class TargetFailure(AssertionError):
    def __init__(self, label, detail=""):
        super().__init__(f"{label}: {detail}")
        self.label = label
def load_stack(name=None, data=None):
    """Nạp bốn module từ bytes trong RAM, thay đúng một tệp nếu có, rồi trả sys.modules về nguyên trạng."""
    saved, stack = {key: sys.modules.pop(key, None) for key in STACK}, types.SimpleNamespace()
    try:
        for key in STACK:
            module = sys.modules[key] = types.ModuleType(key)
            module.__file__ = str(HERE / f"{key}.py")
            exec(compile(data if name == f"{key}.py" else SOURCES[f"{key}.py"], module.__file__, "exec"), module.__dict__)
            setattr(stack, key, module)
    finally:
        for key, module in saved.items():
            sys.modules.pop(key, None)
            if module is not None: sys.modules[key] = module
    return stack
def isolated(source):
    """Phân tích tĩnh: không import mô hình bóng, không có đường import động nào để vòng qua phép kiểm này."""
    for node in ast.walk(ast.parse(source)):
        names = [alias.name for alias in node.names] if isinstance(node, (ast.Import, ast.ImportFrom)) else []
        names += [node.module or ""] if isinstance(node, ast.ImportFrom) else [node.id] if isinstance(node, ast.Name) else []
        names += [node.value] if isinstance(node, ast.Constant) and isinstance(node.value, str) else []
        if any("mission_shadow" in name or name.split(".")[0] in ("importlib", "runpy", "__import__") for name in names): return False
    return True

class World:
    """Kênh trong RAM và một gate_dir tạm, chạy trên đúng bộ module đang được thử."""
    def __init__(self, case, **options):
        self.m, self.channel = case.m, Mission(**options)
        temporary = tempfile.TemporaryDirectory(prefix="tl-l1-")
        case.addCleanup(temporary.cleanup)
        self.dir, channel, m = Path(temporary.name) / "gate", self.channel, case.m
        class Memory(m.cli.Transport):
            def _send(self, method, path, payload=None, fence_epoch=None):
                status, data, dropped = channel.handle(method, path, payload, fence_epoch)
                if dropped: raise m.schema.TransportError("mất phản hồi")
                return status, data
            def get_dedup_proof(self, comment_id): return channel.proofs.get(str(comment_id))
        self.transport = Memory(REPO, channel.number)
    def gate(self): return self.m.gate.ProtectedWriteGate(self.dir, lambda: NOW)
    def worker(self, holder="w1", now=NOW, **options):
        self.transport.gate = self.m.gate.ProtectedWriteGate(self.dir, lambda: now)
        return self.m.reconciler.MissionStartReconciler(self.transport.gate, self.transport, REPO, self.channel.mission_id, holder_id=holder,
                                                        clock=lambda: now, **{"budget_used": USED, "approved_channels": L2.CHANNELS, **options})
    def run(self, *arguments, **options): return self.worker(*arguments, **options).run()
    def verdict(self): return self.codes() or ["T" if self.channel.counts()[0] else "H"]
    def codes(self): return [record["decision_code"] for record in self.channel.objects("audit")]
    def state(self, name): return json.loads((self.dir / name).read_text(encoding="utf-8").splitlines()[-1])
    def tamper(self, kind, **changes):
        """Sửa một bản ghi bền, tính lại các băm không bị chỉ định, và cho witness khớp để cô lập đúng một chốt."""
        item = next(row for row in self.channel.comments if self.channel._kind(row["body"]) == kind)
        obj = {**self.channel.objects(kind)[0], **changes}
        if "event_hash" in obj and "event_hash" not in changes:
            obj["event_hash"] = L2.S.canonical_sha256({key: value for key, value in obj.items() if key != "event_hash"})
        item["body"] = L2.S.render_marker(kind, obj)
        (self.dir / "witness.json").write_text(json.dumps({"events": [L2.S.canonical_sha256(obj)], "rejected": []}), encoding="utf-8")
INVENTORY = {"triggers": ["t"], "service_endpoints": ["e"], "write_principals": ["p"], "entrypoints": ["c"], "repo": REPO, "oid": "a" * 40,
             "deployed_hash": "b" * 64, "lock_domain": "l", "durable_state_store": "d", "grant_revoke_authority": "g", "old_instance_revocation_proof": "x",
             "checked_at_utc": NOW, "owner_confirmed": True, "infra_admin_verified": True, "active_writers_count": 1, "ambiguous_writes_count": 0}
ABSENT = {**INVENTORY, "triggers": [], "service_endpoints": [], "write_principals": [], "entrypoints": [], "deployed_hash": None, "active_writers_count": 0}
GRANT = {"decision_e5_url": f"https://github.com/{REPO}/issues/1#issuecomment-2", "packet_issue": 1, "base_sha": "a" * 40, "spec_hash": "b" * 64, "write_set": ["a.py"],
         "responsible_person": OWNER, "independent_verifier": "agy", "expires_at_utc": L2.CLOSE, "budget": USED, "revocation_method": "revoke",
         "execution_mode": "human_direct_under_protocol_3_1_bootstrap", "phase": "L", "stage": "build", "decision_already_used": False, "deploy_decision_url": None}

class MissionStartTest(unittest.TestCase):
    m = load_stack()
    def chk(self, condition, label, detail=""):
        if not condition: raise TargetFailure(label, detail)
    def refuses(self, error, action, label):
        try: action()
        except error: return
        raise TargetFailure(label, "không bị từ chối")
    def forbid(self, channel, label, *kinds):
        def guard(kind, obj): self.chk(kinds != () and kind not in kinds, label, f"POST {kind}")
        channel.guard = guard
    def queued(self, **options):
        world = World(self, **options)
        return world, world.channel.start()
    def started(self, **options):
        world, fact = self.queued(**options)
        self.chk(world.run() == ("DONE", False) and world.channel.counts() == (1, 0, 0), "start")
        return world, fact
    def test_A1_inventory(self):
        classify = self.m.schema.classify_service_inventory
        self.chk((classify(INVENTORY), classify(ABSENT)) == ("R", "N"), "a1_positive")
        for key in INVENTORY:
            for base in (INVENTORY, ABSENT): self.chk(classify({name: value for name, value in base.items() if name != key}) == "U", "a1_missing_field", key)
        self.chk(classify({**INVENTORY, "active_writers_count": 2}) == "U", "a1_multi_writer")
        self.chk(classify({**ABSENT, "infra_admin_verified": False}) == "U", "a1_unverified_admin")
        for change in ({"ambiguous_writes_count": 1}, {"owner_confirmed": False}, {"write_principals": ["p"]}, {"la": 1}):
            self.chk(classify({**ABSENT, **change}) == "U", "a1_contradiction", str(change))
    def test_A2_personal_grant(self):
        closed = {"landed": True, "grant_revoked": True}
        def valid(active=(), phase=closed, **change): return self.m.schema.validate_personal_write_grant({**GRANT, **change}, active, phase, NOW)[0]
        self.chk(valid(), "a2_positive")
        self.chk(not valid(execution_mode="agent_lease"), "a2_no_agent")
        self.chk(not valid(active=[GRANT]), "a2_exclusive")
        self.chk(not valid(phase={"landed": True, "grant_revoked": False}), "a2_s_before_l")
        self.chk(not valid(expires_at_utc=NOW), "a2_expiry")
        for change in ({"responsible_person": "la"}, {"decision_already_used": True}, {"stage": "deploy"}, {"write_set": []}, {"them": 1}):
            self.chk(not valid(**change), "a2_other", str(change))
    def test_B_order_pages_and_wake(self):
        world = World(self)
        for index in (2, 0, 1): world.channel.start(f"c{index}", f"2026-12-21T12:3{index}:00Z")
        first = world.run(process_page_size=1)
        self.chk(sum(world.channel.counts()) == 1, "b_page_size")
        self.chk([event["command_id"] for event in world.channel.objects("state_event")] == ["c0"], "b_order")
        self.chk(first == ("PAGE", True), "b_needs_wake", str(first))
        self.chk([world.run(process_page_size=1) for _ in range(3)] == [("PAGE", True), ("DONE", False), ("IDLE", False)], "b_pages")
        self.chk(world.channel.counts() == (1, 2, 0) and world.codes() == ["stale", "stale"], "b_result")
    def test_B_backlog_before_start(self):
        world = World(self, backlog=3)
        facts = [world.channel.start(f"c{index}") for index in range(3)]
        self.forbid(world.channel, "b_no_prestart_paused")
        try: self.chk(world.run() == ("HOLD", False), "b_backlog_eq")
        except TargetFailure as exc: raise exc if world.state("fence.json")["dispatch_locked"] else TargetFailure("b_backlog_eq") from exc
        block = world.state("external_blocks.jsonl")
        self.chk([item["object_id"] for item in block["facts_snapshot"]] == [str(oid) for oid in facts], "b_keep_facts")
        self.chk(world.run() == ("HOLD", False) and len(block) == 14 and block["prior_state"] == "proposed", "b_block_durable")
    def test_B2_resume_on_fixture(self):
        (world, _), options = self.queued(), {"allow_fixture_resume": True}
        self.chk(world.run(test_backlog_count=4) == ("HOLD", False), "b2_block")
        block = world.state("external_blocks.jsonl")["block_id"]
        good = world.channel.command_body("resume", "r1", {"operation": "resume", "block_id": block})
        self.refuses(self.m.schema.SchemaError, lambda: self.m.schema.parse_resume_command(good.replace(block, "5")), "b2_block_id")
        for key in self.m.schema.RESUME:
            bad = "\n".join(line for line in good.split("\n") if not line.startswith(f"{key}:"))
            self.refuses(self.m.schema.SchemaError, lambda body=bad: self.m.schema.parse_resume_command(body), "b2_ten_keys")
        world.channel.resume("r0", "block-khac")
        self.chk(world.run(**options) == ("HOLD", False) and world.codes() == ["mismatch"], "b2_wrong_block")
        world.channel.resume("r1", block)
        self.chk(world.run(**options) == ("UNBLOCKED", True) and world.channel.counts() == (0, 2, 0), "b2_stay_proposed")
        self.chk(world.codes()[-1] == "resume_unblocked" and world.channel.objects("audit")[-1]["block_id"] == block, "b2_audit")
        self.chk(world.run(**options) == ("DONE", False), "b2_then_start")
        self.chk(world.channel.objects("state_event")[0]["checkpoint"]["budget_used"] == USED, "b2_keep_budget")
        self.refuses(ValueError, lambda: world.worker(mode="live", authorized_command={}, **options), "b2_live_reconciler")
    def test_B2_real_overload(self):
        world = World(self, backlog=2)
        for index in range(2): world.channel.start(f"c{index}")
        world.run()
        world.channel.resume("r1", world.state("external_blocks.jsonl")["block_id"])
        self.chk(world.run(allow_fixture_resume=True) == ("HOLD", False) and world.codes() == ["overload_blocked"], "b2_real_overload")
    def test_C_lock_fence_and_capability(self):
        world, G = World(self), self.m.gate
        first, second = world.gate(), world.gate()
        with first.session("w1"): self.refuses(G.BusyError, lambda: second.acquire("w2"), "c_os_lock")
        second.release()
        world.transport.gate, rogue = first, types.SimpleNamespace(fence_epoch=9)
        body = L2.S.render_marker("audit", L2.audit_sample(world.channel))
        self.refuses(G.StaleFenceError, lambda: world.transport.post_audit(rogue, body), "c_no_direct_write")
        with first.session("w1"):
            self.refuses(G.StaleFenceError, lambda: first.authorize_write("w1", 1, "audit"), "c_stale_fence")
            cap = first.authorize_write("w1", 2, "audit")
            self.refuses(G.StaleFenceError, lambda: world.transport.post_state_event(cap, body), "c_kind_bound")
            self.refuses(G.StaleFenceError, lambda: world.transport.post_audit(cap, body), "c_single_use")
            first.dispatch(first.prepare("state_event", "0" * 64, "e1"))
        with second.session("w2"):
            fence = second.read_fence()
            self.chk(fence["holder_id"] == "w1" and fence["fence_epoch"] == 2, "c_no_handoff_inflight")
            self.refuses(G.AmbiguousError, lambda: second.adopt("w2"), "c_no_adopt")
        self.chk(not world.channel.writes(), "c_zero_post")
    def test_C_revoke_closes_writes(self):
        world, _ = self.started()
        world.gate().revoke("w1")
        gate = world.gate()
        self.refuses(self.m.gate.StaleFenceError, lambda: gate.acquire("w1"), "c_revoked_holder")
        with gate.session("w2"):
            fence = gate.read_fence()
            self.refuses(self.m.gate.WritesClosedError, lambda: gate.authorize_write("w2", fence["fence_epoch"], "audit"), "c_revoke_write_lock")
            self.chk(fence["dispatch_locked"] and fence["writes_closed"], "c_revoke_flags")
    def test_D1_write_order_and_intent(self):
        (world, _), seen = self.queued(), []
        def guard(kind, obj):
            seen.append(kind)
            intent = world.state("intents.jsonl")
            self.chk(intent["status"] == "dispatched" and intent["expected_object_sha256"] == L2.S.canonical_sha256(obj), "d1_intent")
            self.chk(seen == ["state_event", "state_projection"][:len(seen)], "d1_write_order", str(seen))
        world.channel.guard = guard
        worker = world.worker()
        self.chk(worker.run() == ("DONE", False) and worker.lease_readback == (True, "ok"), "d1_done")
        witness = world.state("witness.json")
        self.chk(witness == {"events": [L2.S.canonical_sha256(world.channel.objects("state_event")[0])], "rejected": []}, "d1_witness")
        with world.gate().session("doc") as gate: self.chk({row["status"] for row in gate.intents().values()} == {"settled"}, "d1_settled")
    def test_D1_readback_event(self):
        world, _ = self.queued()
        store = world.channel.add
        world.channel.add = lambda body: store(body.replace('"invocation_mode":"manual"', '"invocation_mode":"auto"'))
        self.forbid(world.channel, "d1_readback_event", "state_projection")
        self.chk(world.run() == ("AMBIGUOUS", False), "d1_readback_outcome")
    def test_D1_ambiguous_and_recovery(self):
        world, _ = self.queued()
        world.channel.faults.append(("state_event", "drop_before_commit"))
        seen = [world.run(), world.run("w2"), world.run("w3")]
        self.chk(len(world.channel.writes()) == 1, "d1_no_retry_ambiguous", str(world.channel.writes()))
        self.chk(seen == [("AMBIGUOUS", False)] * 3, "d1_stays_ambiguous", str(seen))
        for fault in (("state_event", "drop_after_commit"), ("state_projection", "drop_after_commit")):
            world, _ = self.queued()
            world.channel.faults.append(fault)
            self.chk(world.run() == ("AMBIGUOUS", False), "d1_lost_response")
            self.chk(world.run("w2") == ("RECOVERED", False) and world.run("w3") == ("IDLE", False), "d1_recovered", str(fault))
            self.chk(world.channel.counts() == (1, 0, 0), "d1_one_event")
    def test_D1_rebuild_projection(self):
        world, _ = self.started()
        world.channel.permissions[OWNER] = (500, None)
        for holder, now in (("w2", "2026-12-21T13:00:01Z"), ("w3", "2026-12-21T13:00:02Z")):
            world.channel.comments = [item for item in world.channel.comments if world.channel._kind(item["body"]) != "state_projection"]
            self.chk(world.run(holder, now) == ("RECOVERED", False), "d1_recover_no_auth")
            point, event = world.channel.objects("state_projection")[0]["checkpoint"], world.channel.objects("state_event")[0]
            self.chk(point == event["checkpoint"] and (point["activated_at_utc"], point["budget_used"]) == (NOW, USED), "d1_preserve_t0_budget")
    def test_D1_torn_journal(self):
        world, _ = self.started()
        with open(world.dir / "intents.jsonl", "ab") as handle: handle.write(b'{"intent_id":"cut')
        world.channel.start("c2")
        self.chk(world.run("w2") == ("DONE", False) and world.codes() == ["stale"], "d1_torn_tail")
        (world.dir / "fence.json").unlink()
        self.refuses(self.m.gate.GateError, lambda: world.run("w3"), "d1_lost_fence")
    def test_D2_broken_chain(self):
        for label, change in (("d2_prev_hash", {"prev_event_hash": "0" * 64}), ("d2_event_hash", {"event_hash": "0" * 64})):
            world, _ = self.started()
            world.tamper("state_event", **change)
            self.forbid(world.channel, "d2_corrupt_no_append")
            self.chk(world.run() == ("BLOCKED", False), label)
            self.chk(world.state("incident_audit.jsonl")["code"] == "chain_broken" and world.state("fence.json")["dispatch_locked"], "d2_incident")
        world, _ = self.started()
        (world.dir / "witness.json").write_text('{"events":[],"rejected":[]}', encoding="utf-8")
        self.chk(world.run() == ("BLOCKED", False) and world.channel.counts() == (1, 0, 0), "d2_witness")
    def test_D2_consumed_fact_f06(self):
        for change in ("edit", "delete"):
            world, fact = self.started()
            if change == "edit": world.channel.get(fact)["body"] += " "
            else: world.channel.comments.remove(world.channel.get(fact))
            outcome = world.run()
            self.chk(world.state("fence.json")["dispatch_locked"] or world.channel.counts() != (1, 0, 0) or outcome != ("IDLE", False)
                     or not self.violation_seen(world), "d2_f06_paused_v1", change)
            self.chk(outcome == ("PAUSED", False) and world.channel.counts() == (1, 1, 1), "d2_consumed_fact", str(outcome))
            fence, point = world.state("fence.json"), world.channel.objects("state_projection")[0]["checkpoint"]
            self.chk(fence["writes_closed"] and (point["state"], point["state_revision"]) == ("paused", 2), "d2_f06_closed")
            self.chk(world.run("w2") == ("PAUSED", False) and world.channel.counts() == (1, 1, 1), "d2_f06_once")
    def violation_seen(self, world):
        worker = world.worker("probe")
        return self.m.reconciler._consumed_violation(worker._read()) is not None
    def test_E_authority(self):
        def verdict(label, wanted, prepare, login=OWNER, **options):
            world = World(self, **options)
            fact = world.channel.start(login=login)
            prepare(world.channel, fact)
            world.run()
            self.chk(world.verdict() == [wanted], label, f"{world.verdict()} thay vì {wanted}")
        flips = iter([(200, "admin"), (200, "read")])
        verdict("e_second_auth", "denied", lambda c, f: c.permissions.update({OWNER: lambda: next(flips)}))
        verdict("e_allowlist", "denied", lambda c, f: c.permissions.update({"nguoi-la": (200, "admin")}), login="nguoi-la")
        verdict("e_http_404_vs_500", "denied", lambda c, f: c.permissions.update({OWNER: (404, None)}))
        verdict("e_http_404_vs_500", "H", lambda c, f: c.permissions.update({OWNER: (500, None)}))
        verdict("e_user_type", "denied", lambda c, f: c.get(f).update(user={"login": OWNER, "type": "Bot"}))
        verdict("e_bac_global", "revoked", lambda c, f: c.add(f"bac: {c.url}", "ai-do"))
        verdict("e_close_boundary", "out_of_window", lambda c, f: None, close=NOW)
        verdict("e_priority", "revoked", lambda c, f: (c.add(f"bac: {c.url}"), c.permissions.update({OWNER: (200, "read")})))
        def spoof(channel, fact): channel.add(L2.S.render_marker("audit", L2.audit_sample(channel)), "ke-gia-mao")
        verdict("e_no_spoof", "T", spoof)
    def test_E_shared_negative_cases(self):
        for name, options, change, wanted in L2.negative_cases():
            world = World(self, **options)
            if not options.get("genesis_1814"): world.channel.start()
            change(world.channel)
            world.run()
            self.chk(world.verdict() == [wanted], f"e_{name}", str(world.codes()))
    def test_E_parsers(self):
        S, body = self.m.schema, L2.COMMAND_1814
        for old, new in (("/mission start", "/mission start "), ("revision: 1", "revision: true"), ("revision: 1", "revision: 1.0"),
                         ("revision: 1", "revision: &a 1"), ("revision: 1", "revision:"), ("revision: 1", "revision: 1\nrevision: 1"),
                         ("revision: 1", "revision: 1\nla: 1"), ("revision: 1", "revision:\n  x: 1"), ("proposed\n", "proposed\n<<: *a\n"),
                         ("command_id: gh", "command_id: \ud800gh"), ("\nĐầu vào", "\n```yaml\na: 1\n```\nĐầu vào")):
            self.refuses(S.SchemaError, lambda text=body.replace(old, new, 1): S.parse_start_command(text), "e_parser_closed")
        self.chk(S.parse_start_command(body.replace("state: proposed", "state: running"))["expected_state"] == "running", "e_syntax_only")
        for text in ('{"a":1.5}', '{"a":NaN}', '{"a":1,"a":2}', '"\\ud800"'): self.refuses(S.SchemaError, lambda t=text: S.loads_strict(t), "e_json")
        audit = L2.audit_sample(Mission())
        for change in ({"decision_code": "resume_unblocked"}, {"block_id": "b"}, {"command_id": None}, {"them": 1}, {"actor": "system"}):
            self.refuses(S.SchemaError, lambda c=change: S.validate_audit({**audit, **c}), "e_audit_closed")
    def test_K_dedup(self):
        world, fact = self.started()
        event = world.channel.objects("state_event")[0]
        self.chk(event["command_content_sha256"] == sha256(world.channel.get(fact)["body"].encode("utf-8")).hexdigest(), "k_raw_utf8_hash")
        world.channel.redeliver(fact)
        self.chk(world.run() == ("DONE", False) and world.codes() == ["duplicate"], "k_duplicate")
        world.run()
        self.chk(world.channel.counts() == (1, 1, 0), "k_no_dup_audit")
        for field in ("channel_id", "original_object_id", "linked_command_id", "actor", "verified_by"):
            world, fact = self.started()
            world.channel.redeliver(fact, **{field: "khac"})
            self.chk(world.run() == ("PAUSED", False) and world.channel.counts() == (1, 1, 1), "k_channel_proof", field)
        world, _ = self.started()
        world.channel.start(login="nguoi-la")
        self.chk(world.run() == ("DONE", False) and world.codes() == ["denied"], "k_stranger_cannot_pause")
    def test_K_settled_and_pending(self):
        world, _ = self.queued()
        world.channel.permissions[OWNER] = (200, "read")
        world.run()
        world.channel.permissions[OWNER] = (200, "admin")
        self.chk(world.run() == ("IDLE", False) and world.codes() == ["denied"], "k_settled_before_auth")
        world, original = self.queued()
        copy = world.channel.redeliver(original)
        world.channel.get(copy).update(created_at="2026-12-21T12:29:00Z", updated_at="2026-12-21T12:29:00Z")
        world.run()
        self.chk(world.channel.objects("state_event")[0]["object_id"] == str(original), "k_pending_original")
        self.chk(world.codes() == ["duplicate"], "k_pending_copy")
    def test_F_lease_readback(self):
        world, _ = self.started()
        event, projection = world.channel.objects("state_event")[0], world.channel.objects("state_projection")[0]
        fence, expected, verify = world.state("fence.json"), L2.expected_readback(event), self.m.schema.verify_lease_eligibility_readback
        self.chk(verify(event, projection, fence, expected, NOW)[0], "f_positive")
        rows = sorted(L2.readback_mismatches(event, projection), key=lambda row: row[0], reverse=True)
        labels = {"mission_id": "f_cmd_event_id", "command_id": "f_cmd_event_id", "event_id": "f_cmd_event_id", "revision": "f_plan_rev", "plan_hash": "f_plan_rev"}
        self.chk(len(rows) == 16, "f_eight_fields_two_sources")
        for source, key, bad_event, bad_projection in rows:
            label = "f_both_sources" if source == "event" else labels.get(key, "f_state_or_close")
            self.chk(not verify(bad_event, bad_projection, fence, expected, NOW)[0], label, f"{source}.{key}")
        for change, now in (({"dispatch_locked": True}, NOW), ({"writes_closed": True}, NOW), ({}, L2.CLOSE)):
            self.chk(not verify(event, projection, {**fence, **change}, expected, now)[0], "f_window_lock")
    def test_G_genesis_1814(self):
        S, plan = self.m.schema, L2.ISSUE_1814.split("```json\n")[1].split("\n")[0]
        digests = [S.raw_utf8_sha256(text)[:8] for text in (L2.ISSUE_1814, plan, L2.DECISION_1814, L2.COMMAND_1814)]
        self.chk(digests == ["f265be9c", "de906e5f", "a133be99", "3701d804"], "g_raw_bytes", str(digests))
        genesis, no_esr = {"genesis_1814": True}, lambda c: c.start(expected_state_revision=None)
        for label, wanted, options, change in (
                ("g_positive", "T", genesis, lambda c: None), ("g_bac_revoke", "revoked", genesis, lambda c: c.add(f"bac: {c.url}")),
                ("g_proxy_edited", "H", genesis, lambda c: c.get(c.decision).update(updated_at="2026-12-21T12:50:00Z")),
                ("g_non_genesis_esr", "invalid_schema", {"revision": 2}, no_esr), ("g_close_utc_r1", "out_of_window", {"close": NOW}, no_esr),
                ("g_r1_without_close", "T", {"close": None}, no_esr)):
            world = World(self, **options)
            change(world.channel)
            world.run()
            self.chk(world.verdict() == [wanted], label, str(world.verdict()))
        world.channel.start("c2", expected_state_revision=None)
        self.chk(world.run() == ("DONE", False) and world.codes() == ["invalid_schema"], "g_esr_after_start")
    def live(self, *extra, e4=True, environ=None, **changes):
        """Chạy main(--mode live) với gh giả; trả (rc, số lời gọi gh, kênh)."""
        (world, _), calls, identity = self.queued(), [], ("c" * 40, "d" * 40)
        channel = world.channel
        record = {"schema": "e4_live_activation.v1", "repo": REPO, "mission_id": "gh-77", "revision": 1, "plan_hash": channel.plan_hash,
                  "command_id": "c1", "code_commit_sha": identity[0], "code_tree_sha": identity[1], "e5c_grant_revoked_ref": "refs/x",
                  "l2_receipt_sha256": "e" * 64, "expires_at_utc": L2.CLOSE, **changes}
        rows = "\n".join(f"{key}: {value}" for key, value in record.items())
        oid = channel.add(f"Duyệt E4\n```yaml\n{rows}\n```")
        url = f"https://github.com/{REPO}/issues/77#issuecomment-{oid}"
        if e4 == "revoked": channel.add(f"bac: {url}")
        def runner(command, input=None, env=None, **options):
            calls.append((command, env))
            status, data, _ = channel.handle(command[6], command[7], json.loads(input) if input else None, channel.highest)
            return types.SimpleNamespace(returncode=0, stdout=f"HTTP/2.0 {status} X\r\nA: b\r\n\r\n{json.dumps(data)}".encode("utf-8"))
        arguments = ["--mode", "live", "--expected-repo", REPO, "--mission-id", "gh-77", "--confirm-live-mission", "gh-77", "--issue", "77",
                     "--gate-dir", str(world.dir), "--holder-id", "w1", *(["--e4-decision-url", url] if e4 else []), *extra]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = self.m.cli.main(arguments, environ=environ or {}, runner=runner, identity=lambda: identity, clock=lambda: NOW)
        return code, calls, channel
    def test_LIVE_activation(self):
        code, calls, channel = self.live(environ={"GH_HOST": "evil.example", "GH_REPO": "a/b"})
        self.chk(all(env.get("GH_HOST") == "github.com" and "GH_REPO" not in env for _, env in calls), "live_pin_repo_host")
        self.chk(code == 0 and channel.counts() == (1, 0, 0) and all(f"repos/{REPO}/" in command[7] for command, _ in calls), "live_positive")
        self.chk(self.live(e4=False)[0] == 2, "live_require_e4")
        for field in ("code_commit_sha", "code_tree_sha"): self.chk(self.live(**{field: "f" * 40})[0] == 2, "live_e4_sha")
        code, calls, _ = self.live("--allow-fixture-resume")
        self.chk((code, calls) == (2, []), "b2_forbidden_live")
        for extra, environ in ((("--test-hook-now-utc", NOW), {}), (("--barrier-dir", "x"), {}), ((), {"TL_MISSION_START_HOOK_X": "1"}),
                               ((), {"TL_MISSION_START_TEST": "1"})):
            code, calls, _ = self.live(*extra, environ=environ)
            self.chk((code, calls) == (2, []), "live_forbid_hooks", str(extra or environ))
        for options in ({"e4": "revoked"}, {"expires_at_utc": NOW}, {"mission_id": "gh-78"}, {"them": 1}, {"environ": {"CI": "true"}}):
            code, _, channel = self.live(**options)
            self.chk(code == 2 and not channel.writes(), "live_e4_closed", str(options))
        code, _, channel = self.live(command_id="c9")
        self.chk(code == 11 and not channel.writes(), "live_only_authorized_command")
    def test_LISO_static_isolation(self):
        for name, source in getattr(self, "sources", SOURCES).items(): self.chk(isolated(source), "liso_no_mission_shadow", name)
    def test_mutants(self):
        records = [run_mutant(row) for row in MUTANTS]
        for record in records: print(MUTANT_LINE.format(**record))
        self.assertEqual([record["id"] for record in records if record["result"] != "KILLED"], [])
        self.assertTrue(verify_mutant_audit(records))
        first, last = (next(i for i, row in enumerate(records) if row["id"] == name) for name in ("LISO-1a", "LISO-1b"))
        swapped = list(records)
        swapped[first], swapped[last] = {**records[last], "id": "LISO-1a"}, {**records[first], "id": "LISO-1b"}
        for name, bad in (("drop", records[:-1]), ("dup", records + [records[-1]]), ("swap_body", swapped),
                          ("extra_id", records + [{**records[-1], "id": "LISO-6a"}])): self.assertFalse(verify_mutant_audit(bad), name)
MUTANT_LINE = "MUTANT {id} file={file} before={before} after={after} case={case} label={label} result={result}"
FAMILIES = (("LA1", 3), ("LA2", 4), ("LB", 6), ("LB2", 5), ("LC", 5), ("LD1", 6), ("LD2", 6), ("LE", 8), ("LK", 5), ("LF", 4), ("LG", 4), ("LLIVE", 4))
EXPECTED_IDS = [f"{family}-{i}" for family, count in FAMILIES for i in range(1, count + 1)] + [f"LISO-{i}{half}" for half in "ab" for i in range(1, 6)]
S_, G_, R_, C_ = "schema.py", "gate.py", "reconciler.py", "cli.py"
# (ID, tệp, mỏ neo nguyên văn duy nhất, thay thế, ca đích, nhãn đích)
MUTANTS = [
    ("LA1-1", S_, " or any(key not in record for key in INVENTORY_FIELDS)", "", "A1_inventory", "a1_missing_field"),
    ("LA1-2", S_, "if writers > 1:", "if False:", "A1_inventory", "a1_multi_writer"),
    ("LA1-3", S_, 'if get("infra_admin_verified") is not True:', "if False:", "A1_inventory", "a1_unverified_admin"),
    ("LA2-1", S_, 'if grant["execution_mode"] != "human_direct_under_protocol_3_1_bootstrap":', "if False:", "A2_personal_grant", "a2_no_agent"),
    ("LA2-2", S_, "if len(active_grants) != 0:", "if False:", "A2_personal_grant", "a2_exclusive"),
    ("LA2-3", S_, 'if grant["phase"] == "L" and phase_s_state', "if False and phase_s_state", "A2_personal_grant", "a2_s_before_l"),
    ("LA2-4", S_, 'if parse_utc(grant["expires_at_utc"]) <= now:', "if False:", "A2_personal_grant", "a2_expiry"),
    ("LB-1", R_, "queue = sorted(pending, key=_order)", "queue = list(pending)", "B_order_pages_and_wake", "b_order"),
    ("LB-2", R_, "range(min(self.process_page_size, len(queue)))", "range(len(queue))", "B_order_pages_and_wake", "b_page_size"),
    ("LB-3", R_, 'count >= genesis["envelope"]', 'count > genesis["envelope"]', "B_backlog_before_start", "b_backlog_eq"),
    ("LB-4", R_, 'self._block_external(snap, genesis, f"backlog', 'self._f06(snap, "overload_blocked", None) or (f"backlog', "B_backlog_before_start", "b_no_prestart_paused"),
    ("LB-5", R_, "for fact in sorted(snap.facts, key=_order)]", "for fact in sorted(snap.facts, key=_order)[1:]]", "B_backlog_before_start", "b_keep_facts"),
    ("LB-6", R_, '("PAGE", True)', '("PAGE", False)', "B_order_pages_and_wake", "b_needs_wake"),
    ("LB2-1", S_, 'block_id=_text)', 'block_id=lambda v: True)', "B2_resume_on_fixture", "b2_block_id"),
    ("LB2-2", R_, 'return "UNBLOCKED", bool(pending)', "return self._process(snap, genesis, pending)", "B2_resume_on_fixture", "b2_stay_proposed"),
    ("LB2-3", R_, 'digest, block["budget_used"])', 'digest, dict.fromkeys(block["budget_used"], 0))', "B2_resume_on_fixture", "b2_keep_budget"),
    ("LB2-4", R_, "if overloaded: raise", "if False: raise", "B2_real_overload", "b2_real_overload"),
    ("LB2-5", C_, '("barrier_dir", "allow_fixture_resume", "channel_url")', '("barrier_dir", "channel_url")', "LIVE_activation", "b2_forbidden_live"),
    ("LC-1", G_, "try: _lock_fd(fd)", "try: pass", "C_lock_fence_and_capability", "c_os_lock"),
    ("LC-2", C_, "self.gate.consume(cap, kind)", "pass", "C_lock_fence_and_capability", "c_no_direct_write"),
    ("LC-3", G_, 'if fence_epoch != fence["fence_epoch"]:', "if False:", "C_lock_fence_and_capability", "c_stale_fence"),
    ("LC-4", G_, "if not unresolved: self._rotate", "if True: self._rotate", "C_lock_fence_and_capability", "c_no_handoff_inflight"),
    ("LC-5", G_, 'if fence["writes_closed"]:', "if False:", "C_revoke_closes_writes", "c_revoke_write_lock"),
    ("LD1-1", R_, "self.gate.dispatch(intent)", "pass", "D1_write_order_and_intent", "d1_intent"),
    ("LD1-2", R_, L2._ORDER, "        snap.events = [event]\n        self._project(snap)\n" + L2._ORDER, "D1_write_order_and_intent", "d1_write_order"),
    ("LD1-3", R_, "if fresh.broken or expected not in _durable(fresh, kind):", "if False:", "D1_readback_event", "d1_readback_event"),
    ("LD1-4", R_, L2._AMBIGUOUS, L2._RETRY.format("state_event"), "D1_ambiguous_and_recovery", "d1_no_retry_ambiguous"),
    ("LD1-5", R_, '            self._project(snap)\n            return ("PAUSED"', '            S.check_permission(*self.transport.get_permission(snap.events[0]["actor"]))\n'
     '            self._project(snap)\n            return ("PAUSED"', "D1_rebuild_projection", "d1_recover_no_auth"),
    ("LD1-6", R_, '"checkpoint": last["checkpoint"],', '"checkpoint": {**last["checkpoint"], "budget_used": {"agent_invocations": 0, "cloud_minutes": 0}},',
     "D1_rebuild_projection", "d1_preserve_t0_budget"),
    ("LD2-1", R_, 'if event["prev_event_hash"] != previous:', "if False:", "D2_broken_chain", "d2_prev_hash"),
    ("LD2-2", R_, 'if event["state_hash"] != S.canonical_sha256(point) or event["event_hash"] != S.canonical_sha256(body):', "if False:", "D2_broken_chain", "d2_event_hash"),
    ("LD2-3", R_, "if self.gate.witness() != durable:", "if False:", "D2_broken_chain", "d2_witness"),
    ("LD2-4", R_, 'if fact is None or S.raw_utf8_sha256(fact["body"]) != stored:', "if False:", "D2_consumed_fact_f06", "d2_consumed_fact"),
    ("LD2-5", R_, 'if violation: return self._f06(snap, "integrity_violation", violation)', 'if violation: return "IDLE", False', "D2_consumed_fact_f06", "d2_f06_paused_v1"),
    ("LD2-6", R_, 'self.gate.lock_dispatch()\n            return "BLOCKED", False', 'return self._f06(snap, "integrity_violation", reason)', "D2_broken_chain", "d2_corrupt_no_append"),
    ("LE-1", S_, 'if user["login"] not in ALLOWLIST:', "if False:", "E_authority", "e_allowlist"),
    ("LE-2", R_, "second = self._second_check(snap, genesis, fact, first)", "second = first", "E_authority", "e_second_auth"),
    ("LE-3", S_, "if status == 404 or status == 200 and", "if status == 200 and", "E_authority", "e_http_404_vs_500"),
    ("LE-4", S_, 'if user["type"] != "User":', "if False:", "E_authority", "e_user_type"),
    ("LE-5", R_, "S.scan_revocations(", 'case.genesis["has_close"] or S.scan_revocations(', "E_authority", "e_bac_global"),
    ("LE-6", S_, "or now >= closing)", "or now > closing)", "E_authority", "e_close_boundary"),
    ("LE-7", R_, "elif not S.is_trusted(item):", "elif False:", "E_authority", "e_no_spoof"),
    ("LE-8", S_, 'REJECTION_PRIORITY = ("invalid_schema", "revoked", "denied",', 'REJECTION_PRIORITY = ("invalid_schema", "denied", "revoked",', "E_authority", "e_priority"),
    ("LK-1", R_, 'command, digest = case.command, S.raw_utf8_sha256(fact["body"])', 'command, digest = case.command, S.raw_utf8_sha256(fact["body"].strip())', "K_dedup", "k_raw_utf8_hash"),
    ("LK-2", R_, 'if str(fact["id"]) not in settled]', 'if str(fact["id"]) not in settled or not snap.events]', "K_settled_and_pending", "k_settled_before_auth"),
    ("LK-3", R_, "if frozen or not same or not self._proof_valid(fact, original, command):", "if frozen or not same:", "K_dedup", "k_channel_proof"),
    ("LK-4", R_, 'if record["fact_kind"] != "incident": settled', 'if record["fact_kind"] != "incident" and record["decision_code"] != "duplicate": settled', "K_dedup", "k_no_dup_audit"),
    ("LK-5", R_, 'return next((fact for fact in twins if str(fact["id"]) == named), head)', "return head", "K_settled_and_pending", "k_pending_original"),
    ("LF-1", S_, 'for key in ("mission_id", "command_id", "event_id")):', "for key in ()):", "F_lease_readback", "f_cmd_event_id"),
    ("LF-2", S_, 'for key in ("revision", "plan_hash")):', "for key in ()):", "F_lease_readback", "f_plan_rev"),
    ("LF-3", S_, 'if closed or fence["dispatch_locked"] is not False or fence["writes_closed"] is not False:', "if False:", "F_lease_readback", "f_window_lock"),
    ("LF-4", S_, 'in (("event", state_event), ("projection", state_projection)):', 'in (("projection", state_projection),):', "F_lease_readback", "f_both_sources"),
    ("LG-1", S_, "if has_revocation_line(comments, decision_url):", "if False:", "G_genesis_1814", "g_bac_revoke"),
    ("LG-2", S_, 'if decision["updated_at"] != decision["created_at"]:', "if False:", "G_genesis_1814", "g_proxy_edited"),
    ("LG-3", S_, 'if "expected_state_revision" not in command and (late or state_revision >= 1):', "if False:", "G_genesis_1814", "g_non_genesis_esr"),
    ("LG-4", S_, "if closing is not None and (", 'if closing is not None and genesis["revision"] > 1 and (', "G_genesis_1814", "g_close_utc_r1"),
    ("LLIVE-1", C_, "identity())}", "identity()) if args.e4_decision_url else {}}", "LIVE_activation", "live_require_e4"),
    ("LLIVE-2", C_, 'if (record["code_commit_sha"], record["code_tree_sha"]) != tuple(identity):', "if False:", "LIVE_activation", "live_e4_sha"),
    ("LLIVE-3", C_, "if flags or names:", "if flags:", "LIVE_activation", "live_forbid_hooks"),
    ("LLIVE-4", C_, 'self.environ["GH_HOST"] = "github.com"', "pass", "LIVE_activation", "live_pin_repo_host"),
] + [(f"LISO-{i}{half}", name, None, line, "LISO_static_isolation", "liso_no_mission_shadow")
     for half, line in (("a", "import ops.mission_shadow.start\n"), ("b", 'import importlib; importlib.import_module("ops.mission_shadow.start")\n'))
     for i, name in enumerate(SOURCES, 1)]
def mutate(row):
    """Thay đúng một mỏ neo duy nhất, hoặc chèn đúng một dòng đầu khi mỏ neo là None."""
    _, name, anchor, replacement, _, _ = row
    source = SOURCES[name]
    if anchor is None: return replacement.encode("utf-8") + source
    if source.count(anchor.encode("utf-8")) != 1: raise ValueError(f"{row[0]}: mỏ neo không duy nhất")
    return source.replace(anchor.encode("utf-8"), replacement.encode("utf-8"))
def expected_record(row):
    return {"id": row[0], "file": f"ops/mission_start/{row[1]}", "before": sha256(SOURCES[row[1]]).hexdigest(),
            "after": sha256(mutate(row)).hexdigest(), "case": f"test_{row[4]}", "label": row[5], "result": "KILLED"}
def run_mutant(row):
    record, data = expected_record(row), mutate(row)
    fields, result = {"sources": {row[1]: data}} if row[2] is None else {"m": load_stack(row[1], data)}, unittest.TestResult()
    case, caught = type("MutantCase", (MissionStartTest,), fields)(record["case"]), []
    method = getattr(case, record["case"])
    def observed():
        try: method()
        except BaseException as exc:
            caught.append(exc)
            raise
    setattr(case, record["case"], observed)
    case.run(result)
    killed = len(caught) == 1 and type(caught[0]) is TargetFailure and caught[0].label == row[5]
    return {**record, "result": "KILLED" if killed else f"SURVIVED({caught[0]!r})" if caught else "SURVIVED"}
def verify_mutant_audit(records):
    """Dựng lại độc lập từng dòng từ bảng đóng: đủ 70 ID đúng thứ tự, đúng tệp, băm, ca và nhãn."""
    return [row[0] for row in MUTANTS] == EXPECTED_IDS and len(EXPECTED_IDS) == 70 and records == [expected_record(row) for row in MUTANTS]
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"): _stream.reconfigure(encoding="utf-8")

if __name__ == "__main__": unittest.main()
