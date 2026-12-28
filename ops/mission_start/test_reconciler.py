"""Kiểm đóng bảng A1..F, Genesis R1 nguyên byte và 70 đột biến LA1..LISO của bộ xử lý canonical.
Đột biến chỉ KILLED khi ca đích ném đúng TargetFailure mang đúng nhãn đích; AssertionError khác, traceback hay
nhãn khác đều làm đỏ bộ kiểm, vì chúng không chứng minh được chốt đang thử có răng."""
import ast, io, json, os, sys, tempfile, types, unittest
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from pathlib import Path
from unittest import mock
sys.dont_write_bytecode = True
import shadow_gate_l2 as L2
from shadow_gate_l2 import NOW, OWNER, REPO, USED, Mission
HERE = Path(__file__).resolve().parent
STACK = ("schema", "gate", "reconciler", "cli")
SOURCES = {name: (HERE / name).read_bytes() for name in ("schema.py", "gate.py", "reconciler.py", "cli.py", "shadow_gate_l2.py")}

REAL_FSYNC, FAST_FSYNC = os.fsync, mock.patch("os.fsync", lambda fd: None)  # độ bền trước mất điện do Shadow Gate L2 đo bằng fsync thật
def setUpModule(): FAST_FSYNC.start()
def tearDownModule():
    FAST_FSYNC.stop()
    if os.fsync is not REAL_FSYNC: raise AssertionError("os.fsync chưa được hoàn nguyên")
class TargetFailure(L2.L2Failure): """Chỉ các phép chk của bộ này ném, nên mã đang thử không giả được tín hiệu."""
def load_stack(name=None, data=None):
    """Nạp bốn module từ bytes trong RAM theo thứ tự phụ thuộc, thay đúng một tệp nếu có; ra khỏi khối with thì sys.modules về nguyên trạng."""
    stack = types.SimpleNamespace()
    with mock.patch.dict(sys.modules):
        for key in STACK:
            module = sys.modules[key] = types.ModuleType(key)
            module.__file__ = str(HERE / f"{key}.py")
            exec(compile(data if name == f"{key}.py" else SOURCES[f"{key}.py"], module.__file__, "exec"), module.__dict__)
            setattr(stack, key, module)
    return stack
def isolated(source):
    """Phân tích tĩnh: không import mô hình bóng, không có đường import động nào để vòng qua phép kiểm này."""
    for node in ast.walk(ast.parse(source)):
        for text in (getattr(node, field, None) for field in ("id", "module", "name", "value")):  # Name, ImportFrom, alias, Constant
            if type(text) is str and ("mission_shadow" in text or text.split(".")[0] in ("importlib", "runpy", "__import__")): return False
    return True

class World:
    """Kênh trong RAM và một gate_dir tạm, chạy trên đúng bộ module đang được thử."""
    def __init__(self, case, **options):
        self.m, self.refuses, self.channel = case.m, case.refuses, Mission(**options)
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
    def crash(self, boundary, **options):
        """Dừng đột ngột tại một biên: KeyboardInterrupt không lớp nào trong bộ xử lý được phép nuốt."""
        def hook(name):
            if name == boundary: raise KeyboardInterrupt(boundary)
        self.refuses(KeyboardInterrupt, lambda: self.run("victim", test_hook=hook, **options), f"crash_{boundary}")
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
# wp2038: dòng plan R3 nguyên văn (băm b1e7c0e9…, đọc 27-12-2026) và dữ kiện đo độc lập: seed (revision, phụ thuộc, băm spec) cùng hai nguồn ghim.
R3_PLAN_LINE = '{"acceptance_criteria":["Đạt các fixture và phản chứng của từng đặc tả đã ghim đúng phần được giao. Thiếu dữ liệu phải ghi lý do.","P5 kiểm chứng A, A′, B, tính ròng cả trace và fallback, kiểm phục dựng hai bản.","P6 đối chiếu H/C/M, dự báo mù, đối soát R6 và T0/T1/T2, luôn giu_ci_master.","Review độc lập, audit, cổng áp dụng trên SHA thật. P6 cần human_audited và human readback trước land. Không thay CI, gate, importer, chính sách dọn hoặc quyền."],"activation_close_utc":"2026-12-30T06:00:00Z","envelope":{"max_agent_invocations":50,"max_attempts_per_packet":3,"max_cloud_minutes":360,"max_inbox_backlog":100,"max_packets":20,"max_parallel_workers":2,"max_run_minutes":90,"max_successor_depth":5,"provider_budgets":{"claude":{"executor":2800000,"reviewer":1000000},"codex":{"dispatcher_and_separate_audit":600000,"executor":1200000,"reviewer":1000000},"unit":"gross_input_plus_output_tokens_cache_included_once"},"same_failure_limit":2,"wave_1_budget":{"accounting":"single durable dispatcher, serialized admission, no overbooking, idempotent receipts, uncertainty retains reservation and stops further launches, no implicit transfer","gross_tokens":6600000,"limits":{"alert_percent":80,"dispatcher_and_audit_minutes":60,"executor_minutes":[60,30],"pause_percent":100,"review_minutes":[30,15],"review_round_tokens_each":500000,"unallocated_minutes":30},"planned_worker_minutes":330,"preparation":"separate accounting, same provider quota still applies","reserve_before_launch":["verified per-turn token bound including tools and retries","verified provider daily and monthly hard limits, current used and all outstanding holds","remaining mission and role capacity","worker minutes and slot","price basis and applicable spending allowance"],"scope":"implementation only, wp2031 wp2032 wp2033 wp2034 wp2035 share remaining R2 wave 1 capacity, including review, audit and dispatch, no reset","unavailable":"paused: budget_infeasible","unit":"uncached_input + cache_creation + cache_read + output, each exactly once","worker_minutes":360}},"objective":"Hai công cụ ngoại tuyến độc lập để đánh giá chọn ca G5 và định lượng chi phí CI hậu merge lặp lại. Chỉ fixture, không mở kỳ đo thật.","packet_plan":{"base_sha":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","change_request_id":"mcr-2009-001","constraints":["Một tệp mỗi packet. Trần ADR-0053. Đánh giá lại quy mô ở 405 dòng thêm theo chỉ thị chủ kho.","Đợt đầu chỉ gồm hai chuỗi wp2031 → wp2033 → wp2035 và wp2032 → wp2034. Hai đầu luồng có thể chạy song song. Cùng tệp chỉ sau tích hợp, nhả quyền và kiểm drift. P5b và P6b chưa được giao.","Hai vị trí gồm cả reviewer. Không đổi CI, thẩm quyền, importer, đường gốc hoặc phát hành. Mọi phép đo thật cần quyết định riêng.","Chủ kho đã chỉ định Codex thực hiện wp2032 và wp2034 theo ADR-0045. Ghi trong từng lease, Claude Code Opus review độc lập, human_audited và human readback đúng SHA trước land. wp2007 vẫn hoãn.","Hai phần b cần duyệt riêng sau khi xác minh kết quả, drift và ngân sách. Không dùng lại ngân sách đợt một.","Review chỉ trên SHA bất biến, giữ đủ tài liệu bắt buộc và tải theo dòng khi có căn cứ. Mẫu thiếu dữ kiện phải báo chưa đo được.","Giữ miễn giảm đã duyệt trong phạm vi từng packet khi ghi đủ căn cứ. Miễn full mutant audit, miễn K3 sau review độc lập. Windows và CI hậu merge ghi nhận kết quả, đỏ vẫn phải xử lý. Không miễn tự kiểm, phản chứng hẹp hoặc review."],"deferred":["wp2006","wp2007"],"dispatcher":"Codex","publication_decision":null,"seeds":[{"dependencies":[],"estimated_added_lines":[265,332],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2031","packet_issue":2031,"phase":"P5a1","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2031-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"546c70fc2baf2508f33558e33d1c6bbb0e1ebc87","spec_hash":"cb79e1f5a1413caa4af61bd40f4cbbff3ae96947f7801e912d896535325b3d37","spec_ref":"refs/heads/ops/wp2031-p5a1-spec-r2-mcr1","spec_tree":"563ce8b9becf3ea766e138242b2001bd25fd1a30","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8114333615","dependencies":[],"estimated_added_lines":[335,399],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2032","packet_issue":2032,"phase":"P6a1","review_class":"sensitive","reviewer":"Claude Code Opus","revision":3,"source":"ops/specs/wp2032-r3.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"0adac7ab7208893080f05f1ed883ae76097b1443","spec_hash":"4595f54931c8935f538dccb448b0ea26053746f216db2c6db617544d02a4cea1","spec_ref":"refs/heads/ops/wp2032-p6a1-spec-r3-mcr1","spec_tree":"445b1a5bdf1311dc766ed784052e87b4de10ee2a","write_set":["ops/do_tai_dung_ci.py"]},{"dependencies":["wp2031"],"estimated_added_lines":[276,330],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2033","packet_issue":2033,"phase":"P5a2","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2033-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"a3e333d90942150a57cf2039f34d447bbcd2c141","spec_hash":"70bcedb1746f2bacfe0f80225db608c99ac55a6fe551121d272bb2fcaccae164","spec_ref":"refs/heads/ops/wp2033-p5a2-spec-r2-mcr1","spec_tree":"d2ab3c6604a0c3f38ac5a75bccfc78de2c922150","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8114333615","dependencies":["wp2032"],"estimated_added_lines":[150,251],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2034","packet_issue":2034,"phase":"P6a2","review_class":"sensitive","reviewer":"Claude Code Opus","revision":3,"source":"ops/specs/wp2034-r3.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"0ee58f4326d7ff78ac61a1e8351de84ff5a9fbf9","spec_hash":"8b3324a73b5e872bde331bbb5a995921db306506371d07812bd358a2b2e01107","spec_ref":"refs/heads/ops/wp2034-p6a2-spec-r3-mcr1","spec_tree":"a91d4cdecf2318058ac0131d3d3a4cb0909c7a50","write_set":["ops/do_tai_dung_ci.py"]},{"dependencies":["wp2033"],"estimated_added_lines":[270,354],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2035","packet_issue":2035,"phase":"P5a3","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2035-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"8ed8520d54f4948c7a3854eb0d0211fb72e7f0b2","spec_hash":"7cfca5f16db824ef1ee650afa680bc9c8cd737d6c4169ef1bb962c2fee739b58","spec_ref":"refs/heads/ops/wp2035-p5a3-spec-r2-mcr1","spec_tree":"bae373316355414ad569976f695517278098e895","write_set":["ops/do_chon_ca_g5.py"]},{"dependencies":["wp2035"],"estimated_added_lines":[225,300],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2006","packet_issue":2006,"phase":"P5b","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2006-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"3f72d1f0a08f6bc21c329fa4537437d7c25ad3de","spec_hash":"f424a5a035e392a2bc1c8906b12402583eef833c6c6357dd1452d082939d2e79","spec_ref":"refs/heads/ops/wp2006-p5b-spec-r2-mcr1","spec_tree":"d447af998e74c95e119d4fb173015c643df06580","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8109455154","dependencies":["wp2034"],"estimated_added_lines":[225,311],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2007","packet_issue":2007,"phase":"P6b","review_class":"sensitive","reviewer":"Claude Code Opus","revision":2,"source":"ops/specs/wp2007-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"83da10d892f7be9e7455287b7b33636466978091","spec_hash":"97656a32d118d6aded5ae3ae72aaa7b14b04a91ce6eda88b27f64ff4cf44abbc","spec_ref":"refs/heads/ops/wp2007-p6b-spec-r2-mcr1","spec_tree":"f6be98cbe222997e4629e6f02084c5079c325163","write_set":["ops/do_tai_dung_ci.py"]}],"superseded":["wp2008","wp2004"],"wave_1":["wp2031","wp2032","wp2033","wp2034","wp2035"]},"requires_live":false,"risk":"sensitive"}'
R3_FACTS = [("wp2031", 2, [], "cb79e1f5"), ("wp2032", 3, [], "4595f549"), ("wp2033", 2, ["wp2031"], "70bcedb1"), ("wp2034", 3, ["wp2032"], "8b3324a7"),
            ("wp2035", 2, ["wp2033"], "7cfca5f1"), ("wp2006", 2, ["wp2035"], "f424a5a0"), ("wp2007", 2, ["wp2034"], "97656a32")]
def r3_payload():
    plan = json.loads(R3_PLAN_LINE)["packet_plan"]
    seeds = [{"packet_id": s["packet_id"], "revision": s["revision"], "generation": 2, "spec_ref": s["spec_ref"], "spec_commit": s["spec_commit"], "spec_path": s["source"],
              "spec_sha256": s["spec_hash"], "depends_on": s["dependencies"]} for s in plan["seeds"]]
    return {"schema": "mcr_install_payload.v1", "plan_line": R3_PLAN_LINE, "cancelled": ["wp2004", "wp2008"], "eligible": ["wp2031", "wp2032"], "seeds": seeds,
            "invalidated_leases": [{"lease_id": "wp2004-r1-g1-codex", "packet_id": "wp2004", "generation": 1}, {"lease_id": "wp2008-r1-g1-claude", "packet_id": "wp2008", "generation": 1}]}
# #2053: dòng plan R4 nguyên văn (băm 3f48b42c…) và dữ kiện seed/generation (chỉ wp2031 và wp2032 lên G3).
R4_PLAN_LINE = '{"acceptance_criteria":["Đạt các fixture và phản chứng của từng đặc tả đã ghim đúng phần được giao. Thiếu dữ liệu phải ghi lý do.","P5 kiểm chứng A, A′, B, tính ròng cả trace và fallback, kiểm phục dựng hai bản.","P6 đối chiếu H/C/M, dự báo mù, đối soát R6 và T0/T1/T2, luôn giu_ci_master.","Review độc lập, audit, cổng áp dụng trên SHA thật. P6 cần human_audited và human readback trước land. Không thay CI, gate, importer, chính sách dọn hoặc quyền."],"activation_close_utc":"2026-12-30T06:00:00Z","envelope":{"max_agent_invocations":50,"max_attempts_per_packet":3,"max_cloud_minutes":360,"max_inbox_backlog":100,"max_packets":20,"max_parallel_workers":2,"max_run_minutes":90,"max_successor_depth":5,"provider_budgets":{"claude":{"executor":2800000,"reviewer":1000000},"codex":{"dispatcher_and_separate_audit":600000,"executor":1200000,"reviewer":1000000},"unit":"gross_input_plus_output_tokens_cache_included_once"},"same_failure_limit":2,"wave_1_budget":{"accounting":"single durable dispatcher, serialized admission, no overbooking, idempotent receipts, uncertainty retains reservation and stops further launches, no implicit transfer","gross_tokens":6600000,"limits":{"alert_percent":80,"dispatcher_and_audit_minutes":60,"executor_minutes":[60,30],"pause_percent":100,"review_minutes":[30,15],"review_round_tokens_each":500000,"unallocated_minutes":30},"planned_worker_minutes":330,"preparation":"separate accounting, same provider quota still applies","reserve_before_launch":["verified per-turn token bound including tools and retries","verified provider daily and monthly hard limits, current used and all outstanding holds","remaining mission and role capacity","worker minutes and slot","price basis and applicable spending allowance"],"scope":"implementation only, wp2031 wp2032 wp2033 wp2034 wp2035 share remaining R2 wave 1 capacity, including review, audit and dispatch, no reset","unavailable":"paused: budget_infeasible","unit":"uncached_input + cache_creation + cache_read + output, each exactly once","worker_minutes":360}},"objective":"Hai công cụ ngoại tuyến độc lập để đánh giá chọn ca G5 và định lượng chi phí CI hậu merge lặp lại. Chỉ fixture, không mở kỳ đo thật.","packet_plan":{"base_sha":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","change_request_id":"mcr-2009-002","constraints":["Một tệp mỗi packet. Trần ADR-0053. Đánh giá lại quy mô ở 405 dòng thêm theo chỉ thị chủ kho.","Đợt đầu chỉ gồm hai chuỗi wp2031 → wp2033 → wp2035 và wp2032 → wp2034. Hai đầu luồng có thể chạy song song. Cùng tệp chỉ sau tích hợp, nhả quyền và kiểm drift. P5b và P6b chưa được giao.","Hai vị trí gồm cả reviewer. Không đổi CI, thẩm quyền, importer, đường gốc hoặc phát hành. Mọi phép đo thật cần quyết định riêng.","Chủ kho đã chỉ định Codex thực hiện wp2032 và wp2034 theo ADR-0045. Ghi trong từng lease, Google Antigravity (Gemini Helium High) review độc lập wp2032, Claude Code Opus review độc lập wp2034, human_audited và human readback đúng SHA trước land. wp2007 vẫn hoãn.","Hai phần b cần duyệt riêng sau khi xác minh kết quả, drift và ngân sách. Không dùng lại ngân sách đợt một.","Review chỉ trên SHA bất biến, giữ đủ tài liệu bắt buộc và tải theo dòng khi có căn cứ. Mẫu thiếu dữ kiện phải báo chưa đo được.","Giữ miễn giảm đã duyệt trong phạm vi từng packet khi ghi đủ căn cứ. Miễn full mutant audit, miễn K3 sau review độc lập. Windows và CI hậu merge ghi nhận kết quả, đỏ vẫn phải xử lý. Không miễn tự kiểm, phản chứng hẹp hoặc review."],"deferred":["wp2006","wp2007"],"dispatcher":"Codex","publication_decision":null,"seeds":[{"dependencies":[],"estimated_added_lines":[265,332],"exception":null,"executor":"Google Antigravity (Gemini Helium High)","packet_id":"wp2031","packet_issue":2031,"phase":"P5a1","review_class":"sensitive","reviewer":"Codex","revision":3,"source":"ops/specs/wp2031-r3.md","spec_base":"00e522e5defaf43051eb945a68da48f20251bb0f","spec_commit":"c89ebdd385b91e2078f16a13ba4c2186c47bae1f","spec_hash":"b6d6afd355e5629a16a4efa7e1065be0810c11acba6845920bc8f6d01d38a1d4","spec_ref":"refs/heads/ops/wp2031-p5a1-spec-r3-mcr2","spec_tree":"14d515c658d905839489b11f6ec41149c4e5f066","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8114333615","dependencies":[],"estimated_added_lines":[335,399],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2032","packet_issue":2032,"phase":"P6a1","review_class":"sensitive","reviewer":"Google Antigravity (Gemini Helium High)","revision":3,"source":"ops/specs/wp2032-r3.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"0adac7ab7208893080f05f1ed883ae76097b1443","spec_hash":"4595f54931c8935f538dccb448b0ea26053746f216db2c6db617544d02a4cea1","spec_ref":"refs/heads/ops/wp2032-p6a1-spec-r3-mcr1","spec_tree":"445b1a5bdf1311dc766ed784052e87b4de10ee2a","write_set":["ops/do_tai_dung_ci.py"]},{"dependencies":["wp2031"],"estimated_added_lines":[276,330],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2033","packet_issue":2033,"phase":"P5a2","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2033-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"a3e333d90942150a57cf2039f34d447bbcd2c141","spec_hash":"70bcedb1746f2bacfe0f80225db608c99ac55a6fe551121d272bb2fcaccae164","spec_ref":"refs/heads/ops/wp2033-p5a2-spec-r2-mcr1","spec_tree":"d2ab3c6604a0c3f38ac5a75bccfc78de2c922150","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8114333615","dependencies":["wp2032"],"estimated_added_lines":[150,251],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2034","packet_issue":2034,"phase":"P6a2","review_class":"sensitive","reviewer":"Claude Code Opus","revision":3,"source":"ops/specs/wp2034-r3.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"0ee58f4326d7ff78ac61a1e8351de84ff5a9fbf9","spec_hash":"8b3324a73b5e872bde331bbb5a995921db306506371d07812bd358a2b2e01107","spec_ref":"refs/heads/ops/wp2034-p6a2-spec-r3-mcr1","spec_tree":"a91d4cdecf2318058ac0131d3d3a4cb0909c7a50","write_set":["ops/do_tai_dung_ci.py"]},{"dependencies":["wp2033"],"estimated_added_lines":[270,354],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2035","packet_issue":2035,"phase":"P5a3","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2035-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"8ed8520d54f4948c7a3854eb0d0211fb72e7f0b2","spec_hash":"7cfca5f16db824ef1ee650afa680bc9c8cd737d6c4169ef1bb962c2fee739b58","spec_ref":"refs/heads/ops/wp2035-p5a3-spec-r2-mcr1","spec_tree":"bae373316355414ad569976f695517278098e895","write_set":["ops/do_chon_ca_g5.py"]},{"dependencies":["wp2035"],"estimated_added_lines":[225,300],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2006","packet_issue":2006,"phase":"P5b","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2006-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"3f72d1f0a08f6bc21c329fa4537437d7c25ad3de","spec_hash":"f424a5a035e392a2bc1c8906b12402583eef833c6c6357dd1452d082939d2e79","spec_ref":"refs/heads/ops/wp2006-p5b-spec-r2-mcr1","spec_tree":"d447af998e74c95e119d4fb173015c643df06580","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8109455154","dependencies":["wp2034"],"estimated_added_lines":[225,311],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2007","packet_issue":2007,"phase":"P6b","review_class":"sensitive","reviewer":"Claude Code Opus","revision":2,"source":"ops/specs/wp2007-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"83da10d892f7be9e7455287b7b33636466978091","spec_hash":"97656a32d118d6aded5ae3ae72aaa7b14b04a91ce6eda88b27f64ff4cf44abbc","spec_ref":"refs/heads/ops/wp2007-p6b-spec-r2-mcr1","spec_tree":"f6be98cbe222997e4629e6f02084c5079c325163","write_set":["ops/do_tai_dung_ci.py"]}],"superseded":["wp2008","wp2004"],"wave_1":["wp2031","wp2032","wp2033","wp2034","wp2035"]},"requires_live":false,"risk":"sensitive"}'
R4_FACTS = [("wp2031", 3, 3, [], "b6d6afd3"), ("wp2032", 3, 3, [], "4595f549"), ("wp2033", 2, 2, ["wp2031"], "70bcedb1"), ("wp2034", 3, 2, ["wp2032"], "8b3324a7"),
            ("wp2035", 2, 2, ["wp2033"], "7cfca5f1"), ("wp2006", 2, 2, ["wp2035"], "f424a5a0"), ("wp2007", 2, 2, ["wp2034"], "97656a32")]
R4_GEN = {"wp2031": 3, "wp2032": 3, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2}
def r4_payload():
    plan = json.loads(R4_PLAN_LINE)["packet_plan"]
    seeds = [{"packet_id": s["packet_id"], "revision": s["revision"], "generation": R4_GEN[s["packet_id"]], "spec_ref": s["spec_ref"], "spec_commit": s["spec_commit"], "spec_path": s["source"],
              "spec_sha256": s["spec_hash"], "depends_on": s["dependencies"]} for s in plan["seeds"]]
    return {"schema": "mcr_install_payload.v1", "plan_line": R4_PLAN_LINE, "cancelled": ["wp2004", "wp2008"], "eligible": ["wp2031", "wp2032"], "seeds": seeds,
            "invalidated_leases": [{"lease_id": "wp2031-r2-g2-claude", "packet_id": "wp2031", "generation": 2}, {"lease_id": "wp2032-r3-g2-codex", "packet_id": "wp2032", "generation": 2}]}
# MCR-2009-003: dòng plan R5 (băm 4f4bc1fc…), ngoại lệ duy nhất E2 wp2031 lượt 4 cho F7/F8 từ e0c6662, trần 450; chỉ wp2031 lên G4, giữ wp2032 G3.
R5_E2_EXCEPTION = ("E2 wp2031 only. Override envelope.max_attempts_per_packet=3 for wp2031 only with a total limit of 4, including 3 consumed. "
                   "Authorize exactly attempt 4 from e0c6662a0ca8f7ecc360ca4c326dcabeb892ac8c for F7 and F8 only. Preserve all prior attempts, "
                   "findings, review history, independent review and other limits. Maximum 450 added lines without packing statements. No extra time, budget or land authority.")
R5_PLAN_LINE = (R4_PLAN_LINE
                .replace('"change_request_id":"mcr-2009-002"', '"change_request_id":"mcr-2009-003"', 1)
                .replace('"exception":null,"executor":"Google Antigravity (Gemini Helium High)"', f'"exception":"{R5_E2_EXCEPTION}","executor":"Google Antigravity (Gemini Helium High)"', 1))
R5_FACTS = [("wp2031", 3, 4, [], "b6d6afd3"), ("wp2032", 3, 3, [], "4595f549"), ("wp2033", 2, 2, ["wp2031"], "70bcedb1"), ("wp2034", 3, 2, ["wp2032"], "8b3324a7"),
            ("wp2035", 2, 2, ["wp2033"], "7cfca5f1"), ("wp2006", 2, 2, ["wp2035"], "f424a5a0"), ("wp2007", 2, 2, ["wp2034"], "97656a32")]
R5_GEN = {"wp2031": 4, "wp2032": 3, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2}
def r5_payload():
    plan = json.loads(R5_PLAN_LINE)["packet_plan"]
    seeds = [{"packet_id": s["packet_id"], "revision": s["revision"], "generation": R5_GEN[s["packet_id"]], "spec_ref": s["spec_ref"], "spec_commit": s["spec_commit"], "spec_path": s["source"],
              "spec_sha256": s["spec_hash"], "depends_on": s["dependencies"]} for s in plan["seeds"]]
    return {"schema": "mcr_install_payload.v1", "plan_line": R5_PLAN_LINE, "cancelled": ["wp2004", "wp2008"], "eligible": ["wp2031", "wp2032"], "seeds": seeds,
            "invalidated_leases": [{"lease_id": "wp2031-r3-g3-google_antigravity", "packet_id": "wp2031", "generation": 3}]}
# MCR-2009-004: dòng plan R6 nguyên văn từ payload.json (băm 5389e814…); thay wp2031 (vô hiệu G4) bằng wp2068 G5, giữ wp2032 G3 và năm seed khác G2.
R6_PLAN_LINE = '{"acceptance_criteria":["Đạt các fixture và phản chứng của từng đặc tả đã ghim đúng phần được giao. Thiếu dữ liệu phải ghi lý do.","P5 kiểm chứng A, A′, B, tính ròng cả trace và fallback, kiểm phục dựng hai bản.","P6 đối chiếu H/C/M, dự báo mù, đối soát R6 và T0/T1/T2, luôn giu_ci_master.","Review độc lập, audit, cổng áp dụng trên SHA thật. P6 cần human_audited và human readback trước land. Không thay CI, gate, importer, chính sách dọn hoặc quyền."],"activation_close_utc":"2026-12-30T06:00:00Z","envelope":{"max_agent_invocations":50,"max_attempts_per_packet":3,"max_cloud_minutes":360,"max_inbox_backlog":100,"max_packets":20,"max_parallel_workers":2,"max_run_minutes":90,"max_successor_depth":5,"provider_budgets":{"claude":{"executor":2800000,"reviewer":1000000},"codex":{"dispatcher_and_separate_audit":600000,"executor":1200000,"reviewer":1000000},"unit":"gross_input_plus_output_tokens_cache_included_once"},"same_failure_limit":2,"wave_1_budget":{"accounting":"single durable dispatcher, serialized admission, no overbooking, idempotent receipts, uncertainty retains reservation and stops further launches, no implicit transfer","gross_tokens":6600000,"limits":{"alert_percent":80,"dispatcher_and_audit_minutes":60,"executor_minutes":[60,30],"pause_percent":100,"review_minutes":[30,15],"review_round_tokens_each":500000,"unallocated_minutes":30},"planned_worker_minutes":330,"preparation":"separate accounting, same provider quota still applies","reserve_before_launch":["verified per-turn token bound including tools and retries","verified provider daily and monthly hard limits, current used and all outstanding holds","remaining mission and role capacity","worker minutes and slot","price basis and applicable spending allowance"],"scope":"implementation only, wp2068 wp2032 wp2033 wp2034 wp2035 share remaining R2 wave 1 capacity, including review, audit and dispatch, no reset","unavailable":"paused: budget_infeasible","unit":"uncached_input + cache_creation + cache_read + output, each exactly once","worker_minutes":360}},"objective":"Hai công cụ ngoại tuyến độc lập để đánh giá chọn ca G5 và định lượng chi phí CI hậu merge lặp lại. Chỉ fixture, không mở kỳ đo thật.","packet_plan":{"base_sha":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","change_request_id":"mcr-2009-004","constraints":["Một tệp mỗi packet. Trần ADR-0053. Đánh giá lại quy mô ở 405 dòng thêm theo chỉ thị chủ kho. Riêng wp2068, ngoại lệ ADR-0053 đã duyệt một tệp, tối đa +500 gồm cả phần kế thừa. Không tăng số lượt hay thời hạn.","Đợt đầu chỉ gồm hai chuỗi wp2068 → wp2033 → wp2035 và wp2032 → wp2034. Hai đầu luồng có thể chạy song song. Cùng tệp chỉ sau tích hợp, nhả quyền và kiểm drift. P5b và P6b chưa được giao.","Hai vị trí gồm cả reviewer. Không đổi CI, thẩm quyền, importer, đường gốc hoặc phát hành. Mọi phép đo thật cần quyết định riêng.","Chủ kho đã chỉ định Codex thực hiện wp2032 và wp2034 theo ADR-0045. Ghi trong từng lease, Google Antigravity (Gemini Helium High) review độc lập wp2032, Claude Code Opus review độc lập wp2034, human_audited và human readback đúng SHA trước land. wp2007 vẫn hoãn.","Hai phần b cần duyệt riêng sau khi xác minh kết quả, drift và ngân sách. Không dùng lại ngân sách đợt một.","Review chỉ trên SHA bất biến, giữ đủ tài liệu bắt buộc và tải theo dòng khi có căn cứ. Mẫu thiếu dữ kiện phải báo chưa đo được.","Giữ miễn giảm đã duyệt trong phạm vi từng packet khi ghi đủ căn cứ. Miễn full mutant audit, miễn K3 sau review độc lập. Windows và CI hậu merge ghi nhận kết quả, đỏ vẫn phải xử lý. Không miễn tự kiểm, phản chứng hẹp hoặc review.","wp2033 bị chặn. Đặc tả R2 của wp2033 chỉ để tham chiếu, chưa cấp quyền. Chỉ soạn và review revision mới sau khi wp2068 đã tích hợp và nhả lease. Ghim đúng SHA tích hợp và phụ thuộc wp2068 trước khi cập nhật hồ sơ và xét cấp việc. Giữ nguyên G3 của wp2032, không tái cấp hoặc thi công lại."],"deferred":["wp2006","wp2007"],"dispatcher":"Codex","publication_decision":null,"seeds":[{"dependencies":[],"estimated_added_lines":[482,500],"exception":"ADR-0053 owner-approved wp2068 only: 1 file, +500 total from verified integration base including inherited code. F8/F9 only. Reuse fa5ba72b98d587cca830ae6be51bf204056cce46 and preserve history including inherited classes per ADR-0069 Q3. No carry-over of the wp2031 attempt exception.","executor":"Google Antigravity (Gemini Helium High)","packet_id":"wp2068","packet_issue":2068,"phase":"P5a1","review_class":"sensitive","reviewer":"Codex","revision":1,"source":"ops/specs/wp2068.md","spec_base":"cc8e7827c958a4e3ab8d06010f4fad39caaca9ff","spec_commit":"08064c8a7d058b3aef03b106ea83499bf9a68721","spec_hash":"d230652887d00fb3a50c3b0c10547059d1efa18fa3f5f314892f9f378b593762","spec_ref":"refs/heads/ops/wp2068-p5a1-spec-r1-mcr4","spec_tree":"f1d5c9fa7a4321c64faf0be00fb4c12cc9b87105","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8114333615","dependencies":[],"estimated_added_lines":[335,399],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2032","packet_issue":2032,"phase":"P6a1","review_class":"sensitive","reviewer":"Google Antigravity (Gemini Helium High)","revision":3,"source":"ops/specs/wp2032-r3.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"0adac7ab7208893080f05f1ed883ae76097b1443","spec_hash":"4595f54931c8935f538dccb448b0ea26053746f216db2c6db617544d02a4cea1","spec_ref":"refs/heads/ops/wp2032-p6a1-spec-r3-mcr1","spec_tree":"445b1a5bdf1311dc766ed784052e87b4de10ee2a","write_set":["ops/do_tai_dung_ci.py"]},{"dependencies":["wp2068"],"estimated_added_lines":[276,330],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2033","packet_issue":2033,"phase":"P5a2","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2033-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"a3e333d90942150a57cf2039f34d447bbcd2c141","spec_hash":"70bcedb1746f2bacfe0f80225db608c99ac55a6fe551121d272bb2fcaccae164","spec_ref":"refs/heads/ops/wp2033-p5a2-spec-r2-mcr1","spec_tree":"d2ab3c6604a0c3f38ac5a75bccfc78de2c922150","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8114333615","dependencies":["wp2032"],"estimated_added_lines":[150,251],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2034","packet_issue":2034,"phase":"P6a2","review_class":"sensitive","reviewer":"Claude Code Opus","revision":3,"source":"ops/specs/wp2034-r3.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"0ee58f4326d7ff78ac61a1e8351de84ff5a9fbf9","spec_hash":"8b3324a73b5e872bde331bbb5a995921db306506371d07812bd358a2b2e01107","spec_ref":"refs/heads/ops/wp2034-p6a2-spec-r3-mcr1","spec_tree":"a91d4cdecf2318058ac0131d3d3a4cb0909c7a50","write_set":["ops/do_tai_dung_ci.py"]},{"dependencies":["wp2033"],"estimated_added_lines":[270,354],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2035","packet_issue":2035,"phase":"P5a3","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2035-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"8ed8520d54f4948c7a3854eb0d0211fb72e7f0b2","spec_hash":"7cfca5f16db824ef1ee650afa680bc9c8cd737d6c4169ef1bb962c2fee739b58","spec_ref":"refs/heads/ops/wp2035-p5a3-spec-r2-mcr1","spec_tree":"bae373316355414ad569976f695517278098e895","write_set":["ops/do_chon_ca_g5.py"]},{"dependencies":["wp2035"],"estimated_added_lines":[225,300],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2006","packet_issue":2006,"phase":"P5b","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2006-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"3f72d1f0a08f6bc21c329fa4537437d7c25ad3de","spec_hash":"f424a5a035e392a2bc1c8906b12402583eef833c6c6357dd1452d082939d2e79","spec_ref":"refs/heads/ops/wp2006-p5b-spec-r2-mcr1","spec_tree":"d447af998e74c95e119d4fb173015c643df06580","write_set":["ops/do_chon_ca_g5.py"]},{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8109455154","dependencies":["wp2034"],"estimated_added_lines":[225,311],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2007","packet_issue":2007,"phase":"P6b","review_class":"sensitive","reviewer":"Claude Code Opus","revision":2,"source":"ops/specs/wp2007-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"83da10d892f7be9e7455287b7b33636466978091","spec_hash":"97656a32d118d6aded5ae3ae72aaa7b14b04a91ce6eda88b27f64ff4cf44abbc","spec_ref":"refs/heads/ops/wp2007-p6b-spec-r2-mcr1","spec_tree":"f6be98cbe222997e4629e6f02084c5079c325163","write_set":["ops/do_tai_dung_ci.py"]}],"superseded":["wp2008","wp2004","wp2031"],"wave_1":["wp2068","wp2032","wp2033","wp2034","wp2035"]},"requires_live":false,"risk":"sensitive"}'
R6_FACTS = [("wp2068", 1, 5, [], "d2306528"), ("wp2032", 3, 3, [], "4595f549"), ("wp2033", 2, 2, ["wp2068"], "70bcedb1"), ("wp2034", 3, 2, ["wp2032"], "8b3324a7"),
            ("wp2035", 2, 2, ["wp2033"], "7cfca5f1"), ("wp2006", 2, 2, ["wp2035"], "f424a5a0"), ("wp2007", 2, 2, ["wp2034"], "97656a32")]
R6_GEN = {"wp2068": 5, "wp2032": 3, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2}
def r6_payload():
    plan = json.loads(R6_PLAN_LINE)["packet_plan"]
    seeds = [{"packet_id": s["packet_id"], "revision": s["revision"], "generation": R6_GEN[s["packet_id"]], "spec_ref": s["spec_ref"], "spec_commit": s["spec_commit"], "spec_path": s["source"],
              "spec_sha256": s["spec_hash"], "depends_on": s["dependencies"]} for s in plan["seeds"]]
    return {"schema": "mcr_install_payload.v1", "plan_line": R6_PLAN_LINE, "cancelled": ["wp2004", "wp2008", "wp2031"], "eligible": ["wp2032", "wp2068"], "seeds": seeds,
            "invalidated_leases": [{"lease_id": "wp2031-r3-g4-google_antigravity", "packet_id": "wp2031", "generation": 4}]}
# MCR-2009-005: dòng plan R7 nguyên văn từ payload.json (băm 95620bd7…); chỉ vô hiệu wp2032 G3 và tăng wp2032 lên G4, giữ wp2068 G5 và năm seed khác G2.
R7_PLAN_LINE = (R6_PLAN_LINE
                .replace('"change_request_id":"mcr-2009-004"', '"change_request_id":"mcr-2009-005"', 1)
                .replace("Giữ nguyên G3 của wp2032, không tái cấp hoặc thi công lại.",
                         "Riêng wp2032 R3, vô hiệu G3 đã hết hạn và cho phép cấp G4 một lần để cập nhật nền lên mission/2009/integration tại c6ab236ea73a4aa281f4d9b30de4eb83958844bf. "
                         "Giữ mốc nghiệm thu gốc 00e522e5defaf43051eb945a68da48f20251bb0f và toàn bộ lịch sử. "
                         "Tái sử dụng đúng nội dung ops/do_tai_dung_ci.py của d221e21715629587946a99614188d519a19c6bda, SHA-256 90ed006133df5d49bbe7fe3fcfa258b3186ec48c64fee3ad13dfed27f1af369d. "
                         "Không đổi mã chức năng, không mở rộng phạm vi. Codex thực hiện theo ADR-0045, Antigravity Gemini Helium High review độc lập trên SHA mới. "
                         "Chỉ chạy kiểm thử tập trung. Trình chủ kho duyệt SHA, human audit, readback và P3 trước khi push. Không tự chuyển miễn P3 sang SHA mới. Không cấp lại wp2068 đã tích hợp.", 1))
R7_FACTS = [("wp2068", 1, 5, [], "d2306528"), ("wp2032", 3, 4, [], "4595f549"), ("wp2033", 2, 2, ["wp2068"], "70bcedb1"), ("wp2034", 3, 2, ["wp2032"], "8b3324a7"),
            ("wp2035", 2, 2, ["wp2033"], "7cfca5f1"), ("wp2006", 2, 2, ["wp2035"], "f424a5a0"), ("wp2007", 2, 2, ["wp2034"], "97656a32")]
R7_GEN = {"wp2068": 5, "wp2032": 4, "wp2033": 2, "wp2034": 2, "wp2035": 2, "wp2006": 2, "wp2007": 2}
def r7_payload():
    plan = json.loads(R7_PLAN_LINE)["packet_plan"]
    seeds = [{"packet_id": s["packet_id"], "revision": s["revision"], "generation": R7_GEN[s["packet_id"]], "spec_ref": s["spec_ref"], "spec_commit": s["spec_commit"], "spec_path": s["source"],
              "spec_sha256": s["spec_hash"], "depends_on": s["dependencies"]} for s in plan["seeds"]]
    return {"schema": "mcr_install_payload.v1", "plan_line": R7_PLAN_LINE, "cancelled": ["wp2004", "wp2008", "wp2031"], "eligible": ["wp2032", "wp2068"], "seeds": seeds,
            "invalidated_leases": [{"lease_id": "wp2032-r3-g3-codex", "packet_id": "wp2032", "generation": 3}]}
# MCR-2009-006: dòng plan R8 nguyên văn từ payload.json (băm c2e80dda…); thay wp2034 bằng wp2098 G1, wp2033 G3; giữ wp2032 G4 và wp2068 G5, ba seed còn lại G2; không vô hiệu lease trong transition.
R8_PLAN_LINE = (R6_PLAN_LINE
                .replace("implementation only, wp2068 wp2032 wp2033 wp2034 wp2035 share", "implementation only, wp2068 wp2032 wp2033 wp2098 wp2035 share", 1)
                .replace('"change_request_id":"mcr-2009-004"', '"change_request_id":"mcr-2009-006"', 1)
                .replace("wp2032 → wp2034.", "wp2032 → wp2098.", 1)
                .replace("Chủ kho đã chỉ định Codex thực hiện wp2032 và wp2034 theo ADR-0045. Ghi trong từng lease, Google Antigravity (Gemini Helium High) review độc lập wp2032, Claude Code Opus review độc lập wp2034, human_audited và human readback đúng SHA trước land. wp2007 vẫn hoãn.",
                         "Giữ lịch sử ADR-0045 của wp2032. wp2098 cần chủ kho chỉ định riêng Codex theo ADR-0045 trước khi kích hoạt, Antigravity Gemini Helium High review độc lập, human_audited và human readback đúng SHA trước land. wp2007 vẫn hoãn.", 1)
                .replace("wp2033 bị chặn. Đặc tả R2 của wp2033 chỉ để tham chiếu, chưa cấp quyền. Chỉ soạn và review revision mới sau khi wp2068 đã tích hợp và nhả lease. Ghim đúng SHA tích hợp và phụ thuộc wp2068 trước khi cập nhật hồ sơ và xét cấp việc. Giữ nguyên G3 của wp2032, không tái cấp hoặc thi công lại.",
                         'wp2068 và wp2032 đã tích hợp, không cấp lại. wp2033 R3 phụ thuộc wp2068 và wp2098 R2 kế nhiệm wp2034 phụ thuộc wp2032, cùng ghim nền 83e45c5914ae6f122a21261b12dc49787f27bc03. Trước cấp từng lease phải có phê duyệt, xác minh nhả quyền cũ, drift và loại trừ toàn kho. Claude Code Opus chỉ dự phòng khi có quyết định chuyển vai. Giữ lịch sử, không tự chuyển miễn riêng SHA. Áp ADR-0072 theo phạm vi hiệu lực. Không giao wp2035 hoặc phần b trong lượt này.","wp2007 chỉ đổi liên kết phụ thuộc dự kiến sang wp2098. R2 của wp2007 chỉ để tham chiếu, tiếp tục hoãn, phải duyệt revision và generation mới trước khi cấp việc. Không tự áp ngoại lệ ADR-0045 sang ID mới. Giữ nguyên quyền và giới hạn các phần còn lại.', 1)
                .replace('{"dependencies":["wp2068"],"estimated_added_lines":[276,330],"exception":null,"executor":"Claude Code Opus","packet_id":"wp2033","packet_issue":2033,"phase":"P5a2","review_class":"sensitive","reviewer":"Codex","revision":2,"source":"ops/specs/wp2033-r2.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"a3e333d90942150a57cf2039f34d447bbcd2c141","spec_hash":"70bcedb1746f2bacfe0f80225db608c99ac55a6fe551121d272bb2fcaccae164","spec_ref":"refs/heads/ops/wp2033-p5a2-spec-r2-mcr1","spec_tree":"d2ab3c6604a0c3f38ac5a75bccfc78de2c922150","write_set":["ops/do_chon_ca_g5.py"]}',
                         '{"dependencies":["wp2068"],"estimated_added_lines":[276,330],"exception":null,"executor":"Google Antigravity (Gemini Helium High)","packet_id":"wp2033","packet_issue":2033,"phase":"P5a2","review_class":"sensitive","reviewer":"Codex","revision":3,"source":"ops/specs/wp2033-r3.md","spec_base":"83e45c5914ae6f122a21261b12dc49787f27bc03","spec_commit":"d147afd4db4fc33fff37aca4e2e0b3751ba3292d","spec_hash":"c8676796f749fe5a61bbef4f1acbfbb67c5fec2897a61b182ec5119a237b1f2c","spec_ref":"refs/heads/ops/wp2033-p5a2-spec-r3-mcr6","spec_tree":"d5cbf507d822ed083b0965cae2d4d28d4506dd88","write_set":["ops/do_chon_ca_g5.py"]}', 1)
                .replace('{"decision_url":"https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8114333615","dependencies":["wp2032"],"estimated_added_lines":[150,251],"exception":"ADR-0045 owner designation","executor":"Codex","human_audit_required":true,"packet_id":"wp2034","packet_issue":2034,"phase":"P6a2","review_class":"sensitive","reviewer":"Claude Code Opus","revision":3,"source":"ops/specs/wp2034-r3.md","spec_base":"e287652d1c4f75a5b5bb40cefb6ddf544819c679","spec_commit":"0ee58f4326d7ff78ac61a1e8351de84ff5a9fbf9","spec_hash":"8b3324a73b5e872bde331bbb5a995921db306506371d07812bd358a2b2e01107","spec_ref":"refs/heads/ops/wp2034-p6a2-spec-r3-mcr1","spec_tree":"a91d4cdecf2318058ac0131d3d3a4cb0909c7a50","write_set":["ops/do_tai_dung_ci.py"]}',
                         '{"dependencies":["wp2032"],"estimated_added_lines":[150,251],"exception":"ADR-0045 owner designation required for wp2098 before activation. Preserve wp2034 history, F3 and F5 per ADR-0069 Q3.","executor":"Codex","human_audit_required":true,"packet_id":"wp2098","packet_issue":2098,"phase":"P6a2","review_class":"sensitive","reviewer":"Google Antigravity (Gemini Helium High)","revision":2,"source":"ops/specs/wp2098-r2.md","spec_base":"83e45c5914ae6f122a21261b12dc49787f27bc03","spec_commit":"3d4cf944844c074eba75450fb5cdeea01c521584","spec_hash":"5354f27c3560648c03e12e5c6b7f868dc704897afc341b5095338591f71b48e4","spec_ref":"refs/heads/ops/wp2098-p6a2-spec-r2-mcr6","spec_tree":"5b47f87214f1be33a2d8104d96db7bb1e74b9b75","write_set":["ops/do_tai_dung_ci.py"]}', 1)
                .replace('"dependencies":["wp2034"]', '"dependencies":["wp2098"]', 1)
                .replace('"superseded":["wp2008","wp2004","wp2031"]', '"superseded":["wp2008","wp2004","wp2031","wp2034"]', 1)
                .replace('"wave_1":["wp2068","wp2032","wp2033","wp2034","wp2035"]', '"wave_1":["wp2068","wp2032","wp2033","wp2098","wp2035"]', 1))
R8_FACTS = [("wp2068", 1, 5, [], "d2306528"), ("wp2032", 3, 4, [], "4595f549"), ("wp2033", 3, 3, ["wp2068"], "c8676796"), ("wp2098", 2, 1, ["wp2032"], "5354f27c"),
            ("wp2035", 2, 2, ["wp2033"], "7cfca5f1"), ("wp2006", 2, 2, ["wp2035"], "f424a5a0"), ("wp2007", 2, 2, ["wp2098"], "97656a32")]
R8_GEN = {"wp2068": 5, "wp2032": 4, "wp2033": 3, "wp2098": 1, "wp2035": 2, "wp2006": 2, "wp2007": 2}
def r8_payload():
    plan = json.loads(R8_PLAN_LINE)["packet_plan"]
    seeds = [{"packet_id": s["packet_id"], "revision": s["revision"], "generation": R8_GEN[s["packet_id"]], "spec_ref": s["spec_ref"], "spec_commit": s["spec_commit"], "spec_path": s["source"],
              "spec_sha256": s["spec_hash"], "depends_on": s["dependencies"]} for s in plan["seeds"]]
    return {"schema": "mcr_install_payload.v1", "plan_line": R8_PLAN_LINE, "cancelled": ["wp2004", "wp2008", "wp2031", "wp2034"], "eligible": ["wp2032", "wp2068"], "seeds": seeds,
            "invalidated_leases": []}
# MCR-2009-007: dòng plan R9 nguyên văn từ payload.json (băm 44805f39…); thay wp2033 bằng wp2110 G1; giữ wp2098 G1, wp2032 G4 và wp2068 G5, ba seed còn lại G2; không vô hiệu lease trong transition.
R9_PLAN_LINE = (R8_PLAN_LINE
                .replace("implementation only, wp2068 wp2032 wp2033 wp2098 wp2035 share", "implementation only, wp2068 wp2032 wp2110 wp2098 wp2035 share", 1)
                .replace('"change_request_id":"mcr-2009-006"', '"change_request_id":"mcr-2009-007"', 1)
                .replace("Không tăng số lượt hay thời hạn.",
                         "Không tăng số lượt hay thời hạn. Chỉ wp2110 được thêm tối đa 560 dòng trong một tệp, tính cả phần kế thừa. Rà tại +405 và +504.", 1)
                .replace("wp2068 → wp2033 → wp2035", "wp2068 → wp2110 → wp2035", 1)
                .replace("wp2033 R3 phụ thuộc wp2068", "wp2110 R1 kế nhiệm wp2033 phụ thuộc wp2068", 1)
                .replace("Giữ nguyên quyền và giới hạn các phần còn lại.",
                         'Giữ nguyên quyền và giới hạn các phần còn lại.","wp2110 giữ 7 lớp F01–F07, kế thừa 2606dcf60dce473538458e65859d2effc45e4fef. Phải xử lý G3 của wp2033, kiểm drift và loại trừ toàn kho trước G1 theo ADR-0073. Không cấp lại wp2098, không mang lease R8 sang R9. Chỉ đổi liên kết dự kiến của wp2035, chưa cho phép cấp việc và phải đồng bộ đặc tả trước khi giao.', 1)
                .replace('{"dependencies":["wp2068"],"estimated_added_lines":[276,330],"exception":null,"executor":"Google Antigravity (Gemini Helium High)","packet_id":"wp2033","packet_issue":2033,"phase":"P5a2","review_class":"sensitive","reviewer":"Codex","revision":3,"source":"ops/specs/wp2033-r3.md","spec_base":"83e45c5914ae6f122a21261b12dc49787f27bc03","spec_commit":"d147afd4db4fc33fff37aca4e2e0b3751ba3292d","spec_hash":"c8676796f749fe5a61bbef4f1acbfbb67c5fec2897a61b182ec5119a237b1f2c","spec_ref":"refs/heads/ops/wp2033-p5a2-spec-r3-mcr6","spec_tree":"d5cbf507d822ed083b0965cae2d4d28d4506dd88","write_set":["ops/do_chon_ca_g5.py"]}',
                         '{"dependencies":["wp2068"],"estimated_added_lines":[505,535],"exception":"ADR-0053: 1 tệp / +560 so với B, bao gồm mã kế thừa. Giữ toàn bộ lịch sử wp2033.","executor":"Google Antigravity (Gemini Helium High)","packet_id":"wp2110","packet_issue":2110,"phase":"P5a2","review_class":"sensitive","reviewer":"Codex","revision":1,"source":"ops/specs/wp2110-r1.md","spec_base":"83e45c5914ae6f122a21261b12dc49787f27bc03","spec_commit":"213c8ec22187ebe208a47ec831bf34fdd7b13ed9","spec_hash":"46546e37211d55f0200a5124869c931c062df1607e292c5d15f4514178683e12","spec_ref":"refs/heads/ops/wp2110-p5a2-spec-r1-mcr7","spec_tree":"5e80dd18783e91c716a4ccb64ca6bfa80bbedd74","write_set":["ops/do_chon_ca_g5.py"]}', 1)
                .replace('"dependencies":["wp2033"]', '"dependencies":["wp2110"]', 1)
                .replace('"superseded":["wp2008","wp2004","wp2031","wp2034"]', '"superseded":["wp2008","wp2004","wp2031","wp2034","wp2033"]', 1)
                .replace('"wave_1":["wp2068","wp2032","wp2033","wp2098","wp2035"]', '"wave_1":["wp2068","wp2032","wp2110","wp2098","wp2035"]', 1))
R9_FACTS = [("wp2068", 1, 5, [], "d2306528"), ("wp2032", 3, 4, [], "4595f549"), ("wp2110", 1, 1, ["wp2068"], "46546e37"), ("wp2098", 2, 1, ["wp2032"], "5354f27c"),
            ("wp2035", 2, 2, ["wp2110"], "7cfca5f1"), ("wp2006", 2, 2, ["wp2035"], "f424a5a0"), ("wp2007", 2, 2, ["wp2098"], "97656a32")]
R9_GEN = {"wp2068": 5, "wp2032": 4, "wp2110": 1, "wp2098": 1, "wp2035": 2, "wp2006": 2, "wp2007": 2}
def r9_payload():
    plan = json.loads(R9_PLAN_LINE)["packet_plan"]
    seeds = [{"packet_id": s["packet_id"], "revision": s["revision"], "generation": R9_GEN[s["packet_id"]], "spec_ref": s["spec_ref"], "spec_commit": s["spec_commit"], "spec_path": s["source"],
              "spec_sha256": s["spec_hash"], "depends_on": s["dependencies"]} for s in plan["seeds"]]
    return {"schema": "mcr_install_payload.v1", "plan_line": R9_PLAN_LINE, "cancelled": ["wp2004", "wp2008", "wp2031", "wp2033", "wp2034"], "eligible": ["wp2032", "wp2068"], "seeds": seeds,
            "invalidated_leases": []}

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
        junk = [{key: [bad]} for key in self.m.schema.INVENTORY_LISTS for bad in ("", 123)]
        for label, base, changes in (("a1_multi_writer", INVENTORY, [{"active_writers_count": 2}]), ("a1_unverified_admin", ABSENT, [{"infra_admin_verified": False}]),
                                     ("a1_contradiction", ABSENT, [{"ambiguous_writes_count": 1}, {"owner_confirmed": False}, {"write_principals": ["p"]}, {"la": 1}]),
                                     ("a1_bad_value", INVENTORY, [{"active_writers_count": -1}, *junk])):
            for change in changes: self.chk(classify({**base, **change}) == "U", label, str(change))
    def test_A2_personal_grant(self):
        def valid(active=(), s_revoked=True, **change):
            return self.m.schema.validate_personal_write_grant({**GRANT, **change}, active, {"landed": True, "grant_revoked": s_revoked}, NOW)[0]
        self.chk(valid(), "a2_positive")
        for label, change in (("a2_no_agent", {"execution_mode": "agent_lease"}), ("a2_exclusive", {"active": [GRANT]}), ("a2_expiry", {"expires_at_utc": NOW}),
                              ("a2_s_before_l", {"s_revoked": False}), ("a2_person", {"responsible_person": "la"}),
                              ("a2_reused", {"decision_already_used": True}), ("a2_deploy", {"stage": "deploy"}), ("a2_paths", {"write_set": []}), ("a2_extra", {"them": 1})):
            self.chk(not valid(**change), label)
    def test_B_order_pages_and_wake(self):
        world = World(self)
        for index in (2, 0, 1): world.channel.start(f"c{index}", f"2026-12-21T12:3{index}:00Z")
        first = world.run(process_page_size=1)
        self.chk(sum(world.channel.counts()) == 1, "b_page_size")
        self.chk([event["command_id"] for event in world.channel.objects("state_event")] == ["c0"], "b_order")
        self.chk(first == ("PAGE", True), "b_needs_wake", str(first))
        rest = [world.run(process_page_size=1) for _ in range(3)]
        self.chk(rest == [("PAGE", True), ("DONE", False), ("IDLE", False)] and world.codes() == ["stale", "stale"], "b_pages", str(rest))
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
        try:
            with first.session("w1"): self.refuses(G.BusyError, lambda: second.acquire("w2"), "c_os_lock")
        finally: second.release()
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
        self.refuses(self.m.gate.StaleFenceError, lambda: world.gate().acquire("w1"), "c_revoked_holder")
        with world.gate().session("w2") as gate:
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
        self.chk(world.state("witness.json") == {"events": [L2.S.canonical_sha256(world.channel.objects("state_event")[0])], "rejected": []}, "d1_witness")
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
            self.chk((world.run("w2"), world.run("w3"), world.channel.counts()) == (("RECOVERED", False), ("IDLE", False), (1, 0, 0)), "d1_recovered", str(fault))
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
            self.chk(self.m.reconciler._consumed_violation(world.worker("probe")._read()) is not None, "d2_consumed_fact", change)
            self.chk(world.run() == ("PAUSED", False) and world.channel.counts() == (1, 1, 1), "d2_f06_paused_v1", str(world.channel.counts()))
            fence, point = world.state("fence.json"), world.channel.objects("state_projection")[0]["checkpoint"]
            self.chk(fence["writes_closed"] and (point["state"], point["state_revision"]) == ("paused", 2), "d2_f06_closed")
            self.chk(world.run("w2") == ("PAUSED", False) and world.channel.counts() == (1, 1, 1), "d2_f06_once")
    def test_D3_crash_then_converge(self):
        world, _ = self.started()
        world.channel.start(expected_state="running")  # cùng K với lệnh đã dùng nhưng khác nội dung
        world.crash("before_audit")
        self.chk(world.state("fence.json")["dispatch_locked"] and world.channel.counts() == (1, 0, 0), "d3_half_f06")
        worker = world.worker("torn")
        save = worker.gate._save_fence
        def torn(**changes):
            if "writes_closed" in changes: raise KeyboardInterrupt("đã ghi sổ settled, chưa ghi fence")
            save(**changes)
        with mock.patch.object(worker.gate, "_save_fence", torn): self.refuses(KeyboardInterrupt, worker.run, "d3_torn_settle")
        journal = (world.dir / "intents.jsonl").read_bytes()
        self.chk(world.state("intents.jsonl")["status"] == "settled" and world.state("fence.json")["in_flight_intent_id"], "d3_settled_before_fence")
        self.chk(world.run("w2") == ("PAUSED", False) and world.channel.counts() == (1, 1, 1), "d3_f06_conflict", str(world.channel.counts()))
        self.chk(world.state("fence.json")["writes_closed"] and (world.dir / "intents.jsonl").read_bytes() == journal, "d3_f06_closed_without_downgrade")
    def test_D3_external_block_lifecycle(self):
        (world, _), fixture = self.queued(), {"allow_fixture_resume": True}
        world.run(test_backlog_count=4)
        block = world.state("external_blocks.jsonl")["block_id"]
        world.channel.start("c2")
        self.chk(world.run(test_backlog_count=5) == ("HOLD", False) and world.state("external_blocks.jsonl")["block_id"] == block, "d3_keep_block_id")
        world.channel.resume("r1", block)
        world.crash("after_audit_before_response", **fixture)
        self.chk(world.run("w2", **fixture) == ("UNBLOCKED", True) and world.codes() == ["resume_unblocked"]
                 and world.state("external_blocks.jsonl")["schema"] == "external_block_cleared.v1", "d3_resume_after_crash", str(world.codes()))
        world = World(self)
        for change in ({"plan_hash": "a" * 64}, {}): world.channel.start(**change)
        self.chk(world.run() == ("BLOCKED", False), "d3_integrity_block")
        world.channel.resume("r1", world.state("external_blocks.jsonl")["block_id"])
        self.chk(world.run(**fixture) == ("BLOCKED", False) and world.codes() == ["mismatch"], "d3_integrity_not_resumable", str(world.codes()))
    def test_D3_reject_before_dispatch(self):
        world = World(self)
        for command_id, login in (("c0", "system"), ("c1", OWNER), ("c2", " ")): world.channel.start(command_id, login=login)
        seen = [(row["actor"], row["decision_code"]) for row in world.channel.objects("audit")] if world.run() == ("DONE", False) else None
        self.chk(seen == [("system", "denied"), ("ghost", "denied")] and world.channel.counts() == (1, 2, 0), "d3_public_login_system", str(seen))
        worker, before = world.worker(), world.state("intents.jsonl")
        with worker.gate.session("w1"): self.refuses(self.m.schema.SchemaError, lambda: worker._write(None, "audit", {}, "k"), "d3_render_first")
        self.chk(world.state("intents.jsonl") == before and not world.state("fence.json")["in_flight_intent_id"], "d3_no_intent")
        for marker in [row["body"] for row in world.channel.comments if L2.S.marker_kind(row["body"]) in ("state_event", "state_projection")]:
            late, _ = self.queued()
            self.chk(late.run(test_hook=lambda boundary: late.channel.add(marker) if boundary == "before_intent" else None) == ("HOLD", False)
                     and not late.channel.writes(), "d3_changed_between_checks", marker[:40])
        good = self.m.cli.Transport._comment(world.channel.comments[0])
        for change in ({"id": 0}, {"updated_at": "x"}, {"body": "\ud800"}, {"user": {"login": None, "type": "User"}}, {"user": {"login": "a", "type": 1}}):
            self.refuses(self.m.schema.TransportError, lambda c=change: self.m.cli.Transport._comment({**good, **c}), "d3_comment_shape")
    def test_EG_decision_cases(self):
        for name, options, change, wanted in L2.decision_cases():
            world = World(self, **options)
            if "genesis_1814" not in options: world.channel.start()
            change(world.channel)
            world.run()
            self.chk(world.verdict() == [wanted], name, f"{world.verdict()} thay vì {wanted}")
    def test_E_parsers(self):
        S, body = self.m.schema, L2.COMMAND_1814
        bad_revisions = ("true", "1.0", "9" * 5000, "&a 1", "", "1\nrevision: 1", "1\nla: 1", "\n  x: 1")
        for old, new in (*(("revision: 1", f"revision: {value}") for value in bad_revisions), ("/mission start", "/mission start "),
                         ("issues/1814", "issues/" + "9" * 5000), ("proposed\n", "proposed\n<<: *a\n"), ("command_id: gh", "command_id: \ud800gh"), ("\nĐầu vào", "\n```yaml\na: 1\n```\nĐầu vào")):
            self.refuses(S.SchemaError, lambda text=body.replace(old, new, 1): S.parse_start_command(text), "e_parser_closed")
        self.chk(S.parse_start_command(body.replace("state: proposed", "state: running"))["expected_state"] == "running", "e_syntax_only")
        for text in ('{"a":1.5}', '{"a":NaN}', '{"a":1,"a":2}', '"\\ud800"'): self.refuses(S.SchemaError, lambda t=text: S.loads_strict(t), "e_json")
        audit = L2.audit_sample(Mission())
        for change in ({"decision_code": "resume_unblocked"}, {"block_id": "b"}, {"command_id": None}, {"them": 1},
                       {"fact_kind": "incident", "decision_code": "integrity_violation", "command_id": None}):
            self.refuses(S.SchemaError, lambda c=change: S.validate_audit({**audit, **c}), "e_audit_closed")
        self.chk(S.validate_audit({**audit, "actor": "system"}), "e_audit_public_login")
        self.chk([S._REPO(repo) for repo in ("a/b", "../b", "a/..", "a/.")] == [True, False, False, False], "e_repo_segments")
    def test_K_dedup(self):
        world, fact = self.started()
        digest = sha256(world.channel.get(fact)["body"].encode("utf-8")).hexdigest()
        self.chk(world.channel.objects("state_event")[0]["command_content_sha256"] == digest, "k_raw_utf8_hash")
        world.channel.redeliver(fact)
        self.chk(world.run() == ("DONE", False) and world.codes() == ["duplicate"], "k_duplicate")
        self.chk(world.run() == ("IDLE", False) and world.channel.counts() == (1, 1, 0), "k_no_dup_audit")
        for field in ("channel_id", "original_object_id", "linked_command_id", "actor", "verified_by"):
            world, fact = self.started()
            world.channel.redeliver(fact, **{field: "khac"})
            self.chk(world.run() == ("PAUSED", False) and world.channel.counts() == (1, 1, 1), "k_channel_proof", field)
        for change, code in (({"login": "nguoi-la"}, "denied"), ({"repo": "other/repo"}, "mismatch")):
            world, _ = self.started()
            world.channel.start(**change)
            self.chk(world.run() == ("DONE", False) and world.codes() == [code], "k_other_key_cannot_pause", str(world.codes()))
    def test_K_settled_and_pending(self):
        world, _ = self.queued()
        world.channel.permissions[OWNER] = (200, "read")
        world.run()
        world.channel.permissions[OWNER] = (200, "admin")
        self.chk(world.run() == ("IDLE", False) and world.codes() == ["denied"], "k_settled_before_auth")
        world, original = self.queued()
        world.channel.get(world.channel.redeliver(original)).update(created_at="2026-12-21T12:29:00Z", updated_at="2026-12-21T12:29:00Z")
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
        world, _ = self.started(close=None)
        world.channel.start("c2", expected_state_revision=None)
        self.chk(world.run() == ("DONE", False) and world.codes() == ["invalid_schema"], "g_esr_after_start")
    def live(self, *extra, e4=True, environ=None, **changes):
        """Chạy main(--mode live) với gh giả; trả (rc, số lời gọi gh, kênh)."""
        (world, _), calls, identity = self.queued(), [], ("c" * 40, "d" * 40)
        channel = world.channel
        record = {"schema": "e4_live_activation.v1", "repo": REPO, "mission_id": "gh-77", "revision": 1, "plan_hash": channel.plan_hash, "command_id": "c1",
                  "code_commit_sha": identity[0], "code_tree_sha": identity[1], "e5c_grant_revoked_ref": "refs/x", "l2_receipt_sha256": "e" * 64, "expires_at_utc": L2.CLOSE, **changes}
        rows = "\n".join(f"{key}: {value}" for key, value in record.items())
        oid = channel.add(f"Duyệt E4\n```yaml\n{rows}\n```")
        url = channel.get(oid)["html_url"]
        if e4 == "revoked": channel.add(f"bac: {url}")
        if e4 in ("other_issue", "no_origin", "pr_alias"):  # API trả comment theo ID trên toàn kho; PR alias trả /pull/N dù issue_url là /issues/N
            channel.get(oid)["html_url"] = url.replace("/77#", "/1847#") if e4 == "other_issue" else (url.replace("/issues/", "/pull/") if e4 == "pr_alias" else None)
            if e4 == "pr_alias": channel.get(oid)["issue_url"] = f"https://api.github.com/repos/{REPO}/issues/77"; channel.add(f"bac: {channel.get(oid)['html_url']}")
        def runner(command, input=None, env=None, **options):
            calls.append((command, env))
            status, data, _ = channel.handle(command[6], command[7], json.loads(input) if input else None, channel.highest)
            return types.SimpleNamespace(returncode=0, stdout=f"HTTP/2.0 {status} X\r\nA: b\r\n\r\n{json.dumps(data)}".encode("utf-8"))
        arguments = ["--mode", "live", "--expected-repo", REPO, "--mission-id", "gh-77", "--confirm-live-mission", "gh-77", "--issue", "77",
                     "--gate-dir", str(world.dir), "--holder-id", "w1", *(["--e4-decision-url", url] if e4 else []), *extra]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = self.m.cli.main(arguments, environ=environ or {}, runner=runner, identity=lambda: identity, clock=lambda: NOW)
        self.chk(calls or not world.dir.exists(), "live_refused_before_gate_dir")
        return code, calls, channel
    def test_LIVE_transport_framing(self):
        def send(stdout, code=0):
            done = types.SimpleNamespace(returncode=code, stdout=stdout)
            return self.m.cli.GitHubApiTransport(REPO, 77, environ={}, runner=lambda *a, **k: done)._send("GET", "x")
        final = b'HTTP/2.0 200 OK\r\nA: b\r\n\r\n{"a":\n\n"HTTP/1.1 500"}'
        for prefix in (b"", b"HTTP/1.1 100 Continue\r\n\r\n", b"HTTP/1.1 200 Connection established\r\n\r\n", b"HTTP/1.1 302 Found\r\nLocation: y\r\n\r\n"):
            self.chk(send(prefix + final) == (200, {"a": "HTTP/1.1 500"}), "live_multi_header", str(prefix))
        self.chk(send(b"HTTP/2.0 404 Not Found\r\n\r\n", 1) == (404, None), "live_error_status")
        for stdout, code in ((b"HTTP/2.0 200 OK\r\n\r\n", 1), (b"HTTP/2.0 200 OK\r\nA: b\r\n", 0), (b"", 1), (b"{}", 0)):
            self.refuses(self.m.schema.TransportError, lambda: send(stdout, code), "live_rc_mismatch")
    def test_LIVE_activation(self):
        code, calls, channel = self.live(environ={"GH_HOST": "evil.example", "gh_host": "bad.example", "GH_REPO": "a/b", "gh_repo": "x/y"})
        self.chk(all(env.get("GH_HOST") == "github.com" and all(k.upper() != "GH_REPO" and (k.upper() != "GH_HOST" or k == "GH_HOST") for k in env) for _, env in calls), "live_pin_repo_host")
        self.chk(code == 0 and channel.counts() == (1, 0, 0) and all(f"repos/{REPO}/" in command[7] for command, _ in calls), "live_positive")
        self.chk(self.live(e4=False)[0] == 2, "live_require_e4")
        for field in ("code_commit_sha", "code_tree_sha"): self.chk(self.live(**{field: "f" * 40})[0] == 2, "live_e4_sha")
        for label, *extra in (("b2_forbidden_live", "--allow-fixture-resume"), ("live_forbid_hooks", "--test-hook-now-utc", NOW), ("live_forbid_hooks", "--barrier-dir", "x"),
                              ("live_forbid_hooks", "--test-hook-backlog-count", "0"), ("live_bad_target", "--expected-repo", "a/.."), ("live_bad_target", "--issue", "0")):
            self.chk(self.live(*extra)[:2] == (2, []), label, str(extra))
        for name in ("TL_MISSION_START_HOOK_X", "TL_MISSION_START_TEST", "tl_mission_start_test"):
            self.chk(self.live(environ={name: "1"})[:2] == (2, []), "live_forbid_hooks", name)
        for options in ({"e4": "revoked"}, {"e4": "other_issue"}, {"e4": "no_origin"}, {"e4": "pr_alias"}, {"expires_at_utc": NOW}, {"mission_id": "gh-78"}, {"them": 1},
                        {"environ": {"CI": "true"}}, {"command_id": "c9"}):  # c9: E4 hợp lệ nhưng cho lệnh khác nên giữ chặn (HOLD = 11), không phải lỗi cấu hình
            code, _, channel = self.live(**options)
            self.chk(code == (11 if "command_id" in options else 2) and not channel.writes(), "live_e4_closed", str(options))
    def test_LISO_static_isolation(self):
        for name, source in getattr(self, "sources", SOURCES).items(): self.chk(isolated(source), "liso_no_mission_shadow", name)
    # --- wp2038: MCR-2009-001, chuyển tiếp R2 -> R3 (E5 #2038), F1 và F2 ---
    def mcr_world(self, mission="gh-77", tweak=None, **changes):
        """gh-77 R2 đang running + quyết định E4/E5 MỚI (mcr_approved.v1 + mcr_install.v1) + hai nguồn ghim đúng ID thật 8114678044/8114529077,
        chuyển tiếp gh-2009 chép sang gh-77 với plan R3 thật. Patch gỡ khi doCleanups, nên mỗi ca gọi doCleanups trước ca sau (F10)."""
        world, _ = self.started(revision=2)
        S, ch = self.m.schema, world.channel
        ids = {ch._kind(item["body"]): item["id"] for item in ch.comments if ch._kind(item["body"])}
        payload = r3_payload()
        if tweak: tweak(payload)
        for oid, body in ((8114678044, "MCR-2009-001 chủ kho duyệt R3, ghi hộ"), (8114529077, "MCR-2009-001 hồ sơ R3 sau review")): ch.add(body, oid=oid)
        raw = lambda oid: S.raw_utf8_sha256(ch.get(oid)["body"])
        found = {**S.TRANSITIONS[(REPO, "gh-2009")], "from_plan_hash": ch.plan_hash, "to_plan_hash": S.raw_utf8_sha256(R3_PLAN_LINE),
                 "r2_event": [ids["state_event"], raw(ids["state_event"])], "r2_projection": [ids["state_projection"], raw(ids["state_projection"])],
                 "sources": {"approval": [8114678044, raw(8114678044)], "dossier": [8114529077, raw(8114529077)]}}
        for patcher in (mock.patch.dict(S.TRANSITIONS, {(REPO, mission): found}), mock.patch.dict(S.MCR_LITERAL_IDS, {"mcr-2009-001": (REPO, "gh-77", 2)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        def decide(command_id="i1", **changes):
            record = {"schema": "mcr_install.v1", "repo": REPO, "mission_id": "gh-77", **{key: found[key] for key in S.TRANSITION_KEYS}, "command_id": command_id,
                      "payload_sha256": S.canonical_sha256(payload), "master_sha": "c" * 40, "code_commit_sha": "c" * 40, "code_tree_sha": "d" * 40,
                      "expires_at_utc": L2.CLOSE, "decision": "approved", **changes}
            mcr = f"schema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-2009-001\nsupersedes_revision: 2\ndecision: approved"
            yaml = "\n".join(f"{key}: {value}" for key, value in record.items())
            decision = ch.add(f"Duyệt E4/E5 install\n```yaml\n{mcr}\n```\n```yaml\n{yaml}\n```")
            return decision, {"decision_url": ch.get(decision)["html_url"], "payload": payload, "verify_world": lambda *args: None, "identity": ("c" * 40, "d" * 40)}
        decision, transition = decide(**changes)
        return world, transition, {"decision": decision, "approval": 8114678044, "dossier": 8114529077, "decide": decide, **ids}
    def pair(self, world): return [world.channel.objects("state_event")[-1], world.channel.objects("state_projection")[0]]
    def test_MCR_real_pins(self):
        S = self.m.schema
        found, payload = S.TRANSITIONS[(REPO, "gh-2009")], r3_payload()
        self.chk(S.raw_utf8_sha256(R3_PLAN_LINE) == found["to_plan_hash"] and S.check_install_payload(payload, found) == payload, "mcr_real_plan")
        self.chk([(s["packet_id"], s["revision"], s["depends_on"], s["spec_sha256"][:8]) for s in payload["seeds"]] == R3_FACTS, "mcr_real_seeds")
        self.chk({role: pin[0] for role, pin in found["sources"].items()} == {"approval": 8114678044, "dossier": 8114529077}
                 and [found["r2_event"][0], found["r2_projection"][0]] == [8113488768, 8113489289], "mcr_real_sources")
        bad = [lambda p: p["seeds"][2].update(packet_id="wp2036"), lambda p: p["seeds"][2].update(revision=3), lambda p: p["seeds"][2].update(generation=1),
               lambda p: p["seeds"][2].update(spec_ref="refs/heads/x"), lambda p: p["seeds"][2].update(spec_commit="f" * 40), lambda p: p["seeds"][2].update(spec_path="x.md"),
               lambda p: p["seeds"][2].update(spec_sha256="f" * 64), lambda p: p["seeds"][2].update(depends_on=[]), lambda p: p["seeds"].pop(),
               lambda p: p["invalidated_leases"][0].update(lease_id="wp2004-r1-g1-claude"), lambda p: p["invalidated_leases"][1].update(generation=2),
               lambda p: p.update(cancelled=["wp2004"]), lambda p: p.update(eligible=["wp2031"]), lambda p: p.update(plan_line="{}")]
        for change in bad:
            payload = r3_payload()
            change(payload)
            self.refuses(S.SchemaError, lambda: S.check_install_payload(payload, found), "mcr_plan_binding")
    def test_MCR_git_world(self):
        found, payload = self.m.schema.TRANSITIONS[(REPO, "gh-2009")], r3_payload()
        for seed in payload["seeds"]: seed["spec_sha256"] = sha256(b"spec").hexdigest()
        def world(heads=None, blob=0, listing=0):
            refs = {"refs/heads/master": "c" * 40, **{self.m.cli.G1_REFS[k]: v for k, v in found["g1_heads"].items()}, **{s["spec_ref"]: s["spec_commit"] for s in payload["seeds"]}, **(heads or {})}
            calls = []
            def run(command, **options):
                calls.append(command[3])
                if command[3] == "ls-remote": return types.SimpleNamespace(returncode=listing, stdout="\n".join(f"{v}\t{k}" for k, v in refs.items()).encode())
                return types.SimpleNamespace(returncode=blob, stdout=b"spec")
            return self.m.cli.git_world(payload, {"master_sha": "c" * 40}, found, run), calls.count("ls-remote")
        self.chk(world() == (None, 1), "mcr_git_positive", str(world()))
        for change in ({"heads": {"refs/heads/master": "d" * 40}}, {"heads": {"refs/heads/ops/wp2004-r1-g1-lease": "d" * 40}},
                       {"heads": {payload["seeds"][3]["spec_ref"]: "d" * 40}}, {"blob": 128}, {"listing": 128}):
            self.chk(world(**change)[0] is not None, "mcr_git_snapshot", str(change))
    def test_MCR_literal_id(self):
        S, url = self.m.schema, f"https://github.com/{REPO}/issues/2009#issuecomment-1"
        def verdict(change_id, repo=REPO, mission="gh-2009", revision=2):
            body = (f"```yaml\nschema: mcr_approved.v1\nrepo: {repo}\nmission_id: {mission}\nchange_request_id: {change_id}\n"
                    f"supersedes_revision: {revision}\ndecision: approved\n```")
            try: S.scan_revocations([{"id": 1, "body": body, "created_at": NOW, "updated_at": NOW, "user": {"login": OWNER, "type": "User"}}], url, REPO, mission, 2)
            except S.Reject as exc: return exc.code
            except S.Hold: return "hold"
        self.chk(verdict("mcr-2009-001") == "revoked" and verdict("mcr-77-1", mission="gh-77") == "revoked", "mcr_literal_positive")
        for change_id, extra in (("mcr-2009-000", {}), ("mcr-2009-0010", {}), ("mcr-2009-01", {}), ("MCR-2009-001", {}), ("mcr-2009-001x", {}),
                                 ("mcr-2009-001", {"mission": "gh-2010"}), ("mcr-2009-001", {"revision": 3}), ("mcr-2009-001", {"repo": "khac/repo"})):
            self.chk(verdict(change_id, **extra) == "hold", "mcr_literal_closed", f"{change_id} {extra}")
    def test_MCR_install(self):
        world, transition, ids = self.mcr_world()
        ch, S = world.channel, self.m.schema
        reader, old = world.worker("doc", transition=transition), self.pair(world)
        helper = lambda pair: S.verify_lease_eligibility_readback(*pair, world.state("fence.json"), L2.expected_readback(pair[0]), NOW)[0]
        self.chk(reader.readback(old) == (True, "ok") and not helper(old), "mcr_r2_valid_before")
        worker = world.worker(transition=transition)
        self.chk(worker.run() == ("INSTALLED", False) and worker.lease_readback == (True, "ok"), "mcr_install", f"{worker.lease_readback} {worker.observations}")
        (event, projection), point = self.pair(world), self.pair(world)[0]["checkpoint"]
        self.chk(len(ch.objects("state_event")) == 2 and len(ch.objects("state_projection")) == 1 and projection["checkpoint"] == point
                 and (point["revision"], point["state_revision"], point["activated_at_utc"], point["budget_used"]) == (3, 2, old[0]["activated_at_utc"], USED)
                 and event["prev_event_hash"] == old[0]["event_hash"] and projection["command_id"] == "i1", "mcr_chain_checkpoint")
        self.chk([(a["role"], a["object_id"]) for a in event["anchors"]] == [("decision", str(ids["decision"])), ("approval", "8114678044"), ("dossier", "8114529077")]
                 and event["transition"] == transition["payload"], "mcr_anchors")
        self.chk(world.state("fence.json")["dispatch_locked"] is False, "mcr_no_lock_dispatch")
        writes, again = len(ch.writes()), world.worker(transition=transition)
        self.chk(again.run() == ("IDLE", False) and again.lease_readback == (True, "ok") and len(ch.writes()) == writes, "mcr_idempotent")
        self.chk(reader.readback([event, projection]) == (True, "ok") and reader.readback(old)[0] is False and not helper([event, projection])
                 and world.worker("doc").readback([event, projection])[0] is False and reader.readback(None)[0] is False, "mcr_old_snapshot")
        self.chk(reader.readback([event, projection], lease=["wp2004-r1-g1-codex", 1])[0] is False and reader.readback([event, projection], lease=["wp2031-r2-g2", 2])[0], "mcr_g1_lease")
        moved = ids["decide"]("i2")[1]
        for label, request in (("mcr_replay_url", moved), ("mcr_replay_payload", {**transition, "payload": {**transition["payload"], "eligible": []}})):
            self.chk(world.run(transition=request) == ("HOLD", False) and world.worker("doc", transition=request).readback([event, projection])[0] is False
                     and len(ch.writes()) == writes, label)
        ch.start("c9")
        self.chk(world.run(transition=transition) == ("DONE", False) and world.codes() == ["revoked"] and len(ch.objects("state_event")) == 2, "mcr_r2_start_refused")
    def test_MCR_install_refusals(self):
        S = self.m.schema
        def edit(role, **fields): return lambda world, transition, ids: world.channel.get(ids[role]).update(**fields)
        def drift(world, transition, ids):
            item, obj = world.channel.get(ids["state_projection"]), world.channel.objects("state_projection")[0]
            point = {**obj["checkpoint"], "state_revision": 100}
            item["body"] = S.render_marker("state_projection", {**obj, "checkpoint": point, "state_hash": S.canonical_sha256(point)})
        cases = [("mcr_e5_mismatch", {"to_plan_hash": "f" * 64}), ("mcr_e5_mismatch", {"change_request_id": "mcr-77-002"}), ("mcr_e5_mismatch", {"payload_sha256": "f" * 64}),
                 ("mcr_e5_expired", {"expires_at_utc": NOW}), ("mcr_e5_artifact", {"code_tree_sha": "e" * 40}), ("mcr_wrong_mission", {"mission_id": "gh-78"}),
                 ("mcr_wrong_mission", {"mission": "gh-78"}), ("mcr_plan_closure", {"tweak": lambda payload: payload.update(eligible=["wp2031"])})]
        cases += [("mcr_permission", lambda world, transition, ids: world.channel.permissions.update({OWNER: (200, "read")})),
                  ("mcr_revoked", lambda world, transition, ids: world.channel.add(f"bac: {transition['decision_url']}")),
                  ("mcr_cancelled", lambda world, transition, ids: world.channel.add(f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```")),
                  ("mcr_edited", edit("decision", updated_at=L2.CLOSE)), ("mcr_source_hash", edit("approval", body="khác")),
                  ("mcr_source_hash", lambda world, transition, ids: world.channel.comments.remove(world.channel.get(ids["dossier"]))),
                  ("mcr_projection_drift", drift), ("mcr_world", lambda world, transition, ids: transition.update(verify_world=lambda *args: "master lệch"))]
        for label, change in cases + [("mcr_control", None)]:
            world, transition, ids = self.mcr_world(**(change if type(change) is dict else {}))
            if callable(change): change(world, transition, ids)
            before = list(world.channel.writes())
            seen = world.run(transition=transition)
            self.chk(seen == ("INSTALLED", False) if change is None else seen == ("HOLD", False) and world.channel.writes() == before, label, str(seen))
            self.doCleanups()
        world, transition, ids = self.mcr_world()
        ch, before = world.channel, list(world.channel.writes())
        for target in (int(ch.objects("state_event")[0]["object_id"]), ids["dossier"]):
            body = ch.get(target)["body"]
            hook = lambda boundary, target=target, body=body: ch.get(target).update(body=body + "x") if boundary == "before_install" else None
            self.chk(world.run(transition=transition, test_hook=hook) == ("HOLD", False) and ch.writes() == before, "mcr_race", str(target))
            ch.get(target)["body"] = body
        with world.gate().session("khac"): self.chk(world.run(transition=transition) == ("BUSY", False) and ch.writes() == before, "mcr_busy")
        with world.gate().session("khoa") as gate: gate.lock_dispatch()
        self.chk(world.run(transition=transition) == ("BLOCKED", False) and ch.writes() == before and world.state("fence.json")["dispatch_locked"], "mcr_prior_lock")
        self.chk(world.worker("doc", transition=transition).readback(self.pair(world))[0] is False, "mcr_prior_lock")
    def test_MCR_crash_recovery(self):
        world, transition, _ = self.mcr_world()
        old, reader = self.pair(world), world.worker("doc", transition=transition)
        world.crash("after_response_before_projection", transition=transition)
        self.chk(reader.readback(self.pair(world))[0] is False and reader.readback(old)[0] is False, "mcr_inflight_refused")
        self.chk(world.run("w2", transition=transition) == ("RECOVERED", False) and len(world.channel.objects("state_event")) == 2
                 and len(world.channel.objects("state_projection")) == 1, "mcr_recover_once")
        new = self.pair(world)
        self.chk(new[1]["checkpoint"]["revision"] == 3 and reader.readback(new) == (True, "ok") and reader.readback(old)[0] is False, "mcr_recover_gate")
        world, transition, ids = self.mcr_world()
        world.crash("after_response_before_projection", transition=transition)
        world.channel.get(ids["dossier"])["body"] += " sửa"
        self.chk(world.run("w2", transition=transition)[0] == "RECOVERED" and world.worker("doc", transition=transition).readback(self.pair(world))[0] is False, "mcr_recover_tamper")
        self.chk(world.run("w3", transition=transition) == ("PAUSED", False) and world.channel.counts() == (2, 1, 1), "mcr_recover_tamper")
        for label, change in (("mcr_recover_stale_fact", lambda tr, ids, ch: ch.get(ids["dossier"]).update(body="sửa") or {"transition": {**tr, "identity": ("d" * 40, "e" * 40)}}),
                              ("mcr_recover_no_transition", lambda tr, ids, ch: {}),
                              ("mcr_recover_start_command", lambda tr, ids, ch: {"authorized_command": {"command_id": ch.objects("state_event")[0]["command_id"], "revision": 2, "plan_hash": ch.plan_hash}}),
                              ("mcr_recover_wrong_command", lambda tr, ids, ch: {"transition": ids["decide"]("i2")[1]})):
            world, transition, ids = self.mcr_world()
            world.crash("after_response_before_projection", transition=transition)
            request, before = change(transition, ids, world.channel), list(world.channel.writes())
            self.chk(world.run("w2", **request) == ("HOLD", False) and world.channel.writes() == before
                     and world.worker("doc", **request).readback(self.pair(world))[0] is False, label)
        self.chk([world.run(holder, transition=transition) for holder in ("w3", "w4")] == [("RECOVERED", False), ("IDLE", False)]
                 and (len(world.channel.objects("state_event")), len(world.channel.objects("state_projection"))) == (2, 1), "mcr_recover_after_refusal")
        world, transition, _ = self.mcr_world()
        world.crash("after_dispatched_before_append", transition=transition)
        self.chk(world.run("w2", transition=transition) == ("AMBIGUOUS", False) and len(world.channel.objects("state_event")) == 1
                 and world.worker("doc", transition=transition).readback(self.pair(world))[0] is False, "mcr_ambiguous_no_repeat")
    def test_MCR_source_tamper(self):
        for role in ("decision", "approval", "dossier", "delete", "bac", "cancel"):
            world, transition, ids = self.mcr_world()
            ch, closed = world.channel, role in ("bac", "cancel")
            self.chk(world.run(transition=transition)[0] == "INSTALLED", "mcr_install")
            if role == "delete": ch.comments.remove(ch.get(ids["dossier"]))
            elif role == "bac": ch.add(f"bac: {transition['decision_url']}")
            elif role == "cancel": ch.add(f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```")
            else: ch.get(ids[role])["body"] += " "
            self.chk(world.worker("doc", transition=transition).readback(self.pair(world))[0] is False, "mcr_source_readback", role)
            self.chk(world.run("w2", transition=transition) == ("HOLD" if closed else "PAUSED", False) and ch.counts() == ((2, 0, 0) if closed else (2, 1, 1)), "mcr_source_f06", role)
            point = ch.objects("state_projection")[0]["checkpoint"]
            self.chk(point["revision"] == 3 and (closed or point["state"] == "paused" and world.state("fence.json")["writes_closed"]), "mcr_no_rollback", role)
            self.doCleanups()
        world, transition, _ = self.mcr_world()
        world.run(transition=transition)
        next(item for item in world.channel.comments if '"event_type":"install"' in item["body"])["updated_at"] = L2.CLOSE
        self.chk(world.run("w2", transition=transition) == ("BLOCKED", False) and world.worker("doc", transition=transition).readback(self.pair(world))[0] is False, "mcr_chain_broken")
    # --- #2053: MCR-2009-002, chuyển tiếp R3 -> R4 trên chuỗi bất biến R2 -> R3 -> R4 ---
    def mcr_r4_world(self, tweak=None, **changes):
        world, r3_tr, r3_ids = self.mcr_world()
        S, ch = self.m.schema, world.channel
        r3_tr_no_world = {**r3_tr, "verify_world": lambda *args: None}
        self.chk(world.run(transition=r3_tr_no_world) == ("INSTALLED", False), "mcr_r4_setup_r3")
        r3_event_id = next(item["id"] for item in ch.comments if '"event_type":"install"' in item["body"])
        r3_proj_id = r3_ids["state_projection"]
        payload = r4_payload()
        if tweak: tweak(payload)
        for oid, body in ((8119540769, "MCR-2009-002 chủ kho duyệt phân vai"), (8119550443, "MCR-2009-002 biên nhận hồ sơ")): ch.add(body, oid=oid)
        raw = lambda oid: S.raw_utf8_sha256(ch.get(oid)["body"])
        r4_found = {**S.FOLLOWUP_TRANSITIONS[(REPO, "gh-2009")], "r3_event": [r3_event_id, raw(r3_event_id)], "r3_projection": [r3_proj_id, raw(r3_proj_id)],
                    "r3_decision": [r3_ids["decision"], raw(r3_ids["decision"])],
                    "sources": {"approval": [8119540769, raw(8119540769)], "dossier": [8119550443, raw(8119550443)]}}
        for patcher in (mock.patch.dict(S.FOLLOWUP_TRANSITIONS, {(REPO, "gh-77"): r4_found}), mock.patch.dict(S.MCR_LITERAL_IDS, {"mcr-2009-002": (REPO, "gh-77", 3)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        def decide(command_id="i4", **over):
            record = {"schema": "mcr_install.v1", "repo": REPO, "mission_id": "gh-77", **{key: r4_found[key] for key in S.TRANSITION_KEYS}, "command_id": command_id,
                      "payload_sha256": S.canonical_sha256(payload), "master_sha": "a" * 40, "code_commit_sha": "a" * 40, "code_tree_sha": "b" * 40,
                      "expires_at_utc": L2.CLOSE, "decision": "approved", **over}
            mcr = f"schema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-2009-002\nsupersedes_revision: 3\ndecision: approved"
            yaml = "\n".join(f"{key}: {value}" for key, value in record.items())
            decision = ch.add(f"Duyệt E4/E5 R4 install\n```yaml\n{mcr}\n```\n```yaml\n{yaml}\n```")
            return decision, {"decision_url": ch.get(decision)["html_url"], "payload": payload, "verify_world": lambda *args: None, "identity": ("a" * 40, "b" * 40)}
        decision, transition = decide(**changes)
        return world, transition, r3_tr, {"decision": decision, "r3_event": r3_event_id, "r3_decision": r3_ids["decision"], "r3_approval": r3_ids["approval"],
                                          "r3_dossier": r3_ids["dossier"], "approval": 8119540769, "dossier": 8119550443, "projection": r3_proj_id, "decide": decide}
    def test_MCR_r4_real_pins(self):
        S = self.m.schema
        found, payload = S.FOLLOWUP_TRANSITIONS[(REPO, "gh-2009")], r4_payload()
        self.chk(S.raw_utf8_sha256(R4_PLAN_LINE) == found["to_plan_hash"] and S.check_install_payload(payload, found) == payload, "mcr_r4_plan")
        self.chk([(s["packet_id"], s["revision"], s["generation"], s["depends_on"], s["spec_sha256"][:8]) for s in payload["seeds"]] == R4_FACTS, "mcr_r4_seeds")
        self.chk(found["r3_event"][0] == 8118401937 and found["r3_projection"][0] == 8113489289 and found["r3_decision"][0] == 8118395912
                 and {role: pin[0] for role, pin in found["sources"].items()} == {"approval": 8119540769, "dossier": 8119550443}, "mcr_r4_sources")
        bad = [lambda p: p["seeds"][0].update(generation=2), lambda p: p["seeds"][1].update(generation=2), lambda p: p["seeds"][2].update(generation=3),
               lambda p: p["seeds"][0].update(spec_sha256="f" * 64), lambda p: p["invalidated_leases"][0].update(lease_id="wp2004-r1-g1-codex"),
               lambda p: p["invalidated_leases"][1].update(generation=3), lambda p: p.update(eligible=["wp2031"]), lambda p: p.update(plan_line="{}")]
        for change in bad:
            p = r4_payload()
            change(p)
            self.refuses(S.SchemaError, lambda: S.check_install_payload(p, found), "mcr_r4_closure")
    def test_MCR_r4_git_world_and_literal_id(self):
        S, found, payload = self.m.schema, self.m.schema.FOLLOWUP_TRANSITIONS[(REPO, "gh-2009")], r4_payload()
        for seed in payload["seeds"]: seed["spec_sha256"] = sha256(b"spec").hexdigest()
        def world(heads=None, blob=0, listing=0):
            # Cố ý không có ref G1 cũ hoặc đã đổi SHA: R4 chỉ phụ thuộc G2.
            refs = {"refs/heads/master": "a" * 40, "refs/heads/ops/wp2004-r1-g1-lease": "f" * 40, **{self.m.cli.G2_REFS[k]: v for k, v in found["lease_heads"].items()},
                    **{s["spec_ref"]: s["spec_commit"] for s in payload["seeds"]}, **(heads or {})}
            def run(command, **options):
                if command[3] == "ls-remote": return types.SimpleNamespace(returncode=listing, stdout="\n".join(f"{v}\t{k}" for k, v in refs.items()).encode())
                return types.SimpleNamespace(returncode=blob, stdout=b"spec")
            return self.m.cli.git_world(payload, {"master_sha": "a" * 40}, found, run)
        self.chk(world() is None, "mcr_r4_git_ok_without_g1")
        for bad in ({"heads": {"refs/heads/ops/wp2031-r2-g2-lease": "0" * 40}}, {"heads": {"refs/heads/ops/wp2032-r3-g2-lease": "0" * 40}},
                    {"heads": {"refs/heads/master": "0" * 40}}, {"heads": {payload["seeds"][0]["spec_ref"]: "0" * 40}}, {"blob": 128}, {"listing": 128}):
            self.chk(world(**bad) is not None, "mcr_r4_git_refuse", str(bad))
        url = f"https://github.com/{REPO}/issues/2009#issuecomment-1"
        def verdict(cid, repo=REPO, mission="gh-2009", rev=3):
            body = f"```yaml\nschema: mcr_approved.v1\nrepo: {repo}\nmission_id: {mission}\nchange_request_id: {cid}\nsupersedes_revision: {rev}\ndecision: approved\n```"
            try: S.scan_revocations([{"id": 1, "body": body, "created_at": NOW, "updated_at": NOW, "user": {"login": OWNER, "type": "User"}}], url, REPO, mission, 3)
            except S.Reject as exc: return exc.code
            except S.Hold: return "hold"
        self.chk(verdict("mcr-2009-002") == "revoked", "mcr_r4_literal_ok")
        for cid, extra in (("mcr-2009-003", {}), ("mcr-2009-002", {"rev": 2}), ("mcr-2009-002", {"mission": "gh-2010"}), ("mcr-2009-002", {"repo": "khac/repo"})):
            self.chk(verdict(cid, **extra) == "hold", "mcr_r4_literal_closed", f"{cid} {extra}")
    def test_MCR_r4_install_and_refusals(self):
        world, r4_tr, r3_tr, ids = self.mcr_r4_world()
        ch, S = world.channel, self.m.schema
        r3_pair = self.pair(world)
        r3_reader, r4_reader = world.worker("doc3", transition=r3_tr), world.worker("doc4", transition=r4_tr)
        self.chk(r3_reader.readback(r3_pair) == (True, "ok") and r4_reader.readback(r3_pair)[0] is False, "mcr_r4_before_readback")
        worker = world.worker(transition=r4_tr)
        self.chk(worker.run() == ("INSTALLED", False) and worker.lease_readback == (True, "ok"), "mcr_r4_install", f"{worker.lease_readback} {worker.observations}")
        r4_pair = self.pair(world)
        event, proj = r4_pair
        pt = event["checkpoint"]
        self.chk(len(ch.objects("state_event")) == 3 and len(ch.objects("state_projection")) == 1 and proj["checkpoint"] == pt
                 and (pt["revision"], pt["state_revision"], pt["activated_at_utc"], pt["budget_used"], pt["plan_hash"]) == (4, 3, r3_pair[0]["activated_at_utc"], USED, S.raw_utf8_sha256(R4_PLAN_LINE))
                 and event["prev_event_hash"] == r3_pair[0]["event_hash"] and proj["command_id"] == "i4" and world.state("fence.json")["dispatch_locked"] is False, "mcr_r4_chain")
        writes = len(ch.writes())
        self.chk(world.run("w2", transition=r4_tr) == ("IDLE", False) and len(ch.writes()) == writes, "mcr_r4_idempotent")
        self.chk(r4_reader.readback(r4_pair) == (True, "ok") and r4_reader.readback(r3_pair)[0] is False and r3_reader.readback(r4_pair)[0] is False
                 and world.run("w3", transition=r3_tr) == ("HOLD", False) and len(ch.writes()) == writes, "mcr_r4_no_r3_replay")
        for lease in (["wp2004-r1-g1-codex", 1], ["wp2008-r1-g1-claude", 1], ["wp2031-r2-g2-claude", 2], ["wp2032-r3-g2-codex", 2]):
            self.chk(r4_reader.readback(r4_pair, lease=lease)[0] is False, "mcr_r4_voided_lease", str(lease))
        for lease in (["wp2031-r3-g3", 3], ["wp2032-r3-g3", 3], ["wp2033-r2-g2", 2]):
            self.chk(r4_reader.readback(r4_pair, lease=lease) == (True, "ok"), "mcr_r4_new_lease", str(lease))
        self.doCleanups()
        for label, change in (("mcr_r4_skip_r3", None), ("mcr_r4_r3_source", "r3_dossier"), ("mcr_r4_r3_dec", "r3_decision"),
                              ("mcr_r4_src", "dossier"), ("mcr_r4_perm", "perm"), ("mcr_r4_proj_drift", "drift"),
                              ("mcr_r4_bac", "bac"), ("mcr_r4_world", "world")):
            if change is None:
                w, r3, _ = self.mcr_world()
                self.chk(w.run(transition={**r3, "payload": r4_payload()}) == ("HOLD", False) and len(w.channel.objects("state_event")) == 1, label)
                self.doCleanups()
                continue
            w, tr, _, d = self.mcr_r4_world()
            if change in ("r3_dossier", "r3_decision", "dossier"): w.channel.get(d[change])["body"] += "x"
            elif change == "perm": w.channel.permissions[OWNER] = (200, "read")
            elif change == "bac": w.channel.add(f"bac: {tr['decision_url']}")
            elif change == "world": tr["verify_world"] = lambda *args: "G2 lệch"
            elif change == "drift":
                item, obj = w.channel.get(d["projection"]), w.channel.objects("state_projection")[0]
                pt = {**obj["checkpoint"], "state_revision": 99}
                item["body"] = S.render_marker("state_projection", {**obj, "checkpoint": pt, "state_hash": S.canonical_sha256(pt)})
            before = list(w.channel.writes())
            self.chk(w.run(transition=tr) == ("HOLD", False) and w.channel.writes() == before, label)
            self.doCleanups()
    def test_MCR_r4_crash_recovery(self):
        world, r4_tr, r3_tr, ids = self.mcr_r4_world()
        r3_pair, reader = self.pair(world), world.worker("doc", transition=r4_tr)
        world.crash("after_response_before_projection", transition=r4_tr)
        self.chk(reader.readback(self.pair(world))[0] is False and reader.readback(r3_pair)[0] is False, "mcr_r4_inflight")
        self.chk(world.run("w2", transition=r3_tr) == ("HOLD", False), "mcr_r4_recover_wrong_tr")
        self.chk(world.run("w2", transition=ids["decide"]("i9")[1]) == ("HOLD", False), "mcr_r4_recover_wrong_cmd")
        self.chk(world.run("w2", transition=r4_tr) == ("RECOVERED", False) and len(world.channel.objects("state_event")) == 3, "mcr_r4_recover_ok")
        self.chk(reader.readback(self.pair(world)) == (True, "ok") and world.run("w3", transition=r4_tr) == ("IDLE", False), "mcr_r4_recover_settled")
        self.doCleanups()
        world, r4_tr, _, _ = self.mcr_r4_world()
        world.crash("after_dispatched_before_append", transition=r4_tr)
        self.chk(world.run("w2", transition=r4_tr) == ("AMBIGUOUS", False) and len(world.channel.objects("state_event")) == 2
                 and world.worker("doc", transition=r4_tr).readback(self.pair(world))[0] is False, "mcr_r4_ambiguous")
    # --- MCR-2009-003: chuyển tiếp R4 -> R5 trên chuỗi bất biến R2 -> R3 -> R4 -> R5 ---
    def mcr_r5_world(self, tweak=None, **changes):
        world, r4_tr, r3_tr, r4_ids = self.mcr_r4_world()
        S, ch = self.m.schema, world.channel
        self.chk(world.run(transition=r4_tr) == ("INSTALLED", False), "mcr_r5_setup_r4")
        r4_event_id = ch.comments[[i for i, item in enumerate(ch.comments) if '"event_type":"install"' in item["body"]][-1]]["id"]
        r4_proj_id, r4_dec_id = r4_ids["projection"], r4_ids["decision"]
        start_event = ch.objects("state_event")[0]
        r2_dec_id = int(S.DECISION_URL.fullmatch(start_event["decision_url"])[3])
        payload = r5_payload()
        if tweak: tweak(payload)
        raw = lambda oid: S.raw_utf8_sha256(ch.get(oid)["body"])
        r5_found = {**S.R5_TRANSITIONS[(REPO, "gh-2009")], "r4_event": [r4_event_id, raw(r4_event_id)], "r4_projection": [r4_proj_id, raw(r4_proj_id)],
                    "r4_decision": [r4_dec_id, raw(r4_dec_id)], "r2_decision": [r2_dec_id, raw(r2_dec_id)],
                    "sources": {"r4_decision": [r4_dec_id, raw(r4_dec_id)], "r4_event": [r4_event_id, raw(r4_event_id)]}}
        for patcher in (mock.patch.dict(S.R5_TRANSITIONS, {(REPO, "gh-77"): r5_found}), mock.patch.dict(S.MCR_LITERAL_IDS, {"mcr-2009-003": (REPO, "gh-77", 4)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        def decide(command_id="i5", approved_block=None, **over):
            record = {"schema": "mcr_install.v1", "repo": REPO, "mission_id": "gh-77", **{key: r5_found[key] for key in S.TRANSITION_KEYS}, "command_id": command_id,
                      "payload_sha256": S.canonical_sha256(payload), "master_sha": "e" * 40, "code_commit_sha": "e" * 40, "code_tree_sha": "f" * 40,
                      "expires_at_utc": L2.CLOSE, "decision": "approved", **over}
            mcr = approved_block if approved_block is not None else f"schema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-2009-003\nsupersedes_revision: 4\ndecision: approved"
            yaml = "\n".join(f"{key}: {value}" for key, value in record.items())
            head = f"Duyệt E4/E5 R5 install\n```yaml\n{mcr}\n```\n" if mcr else "Duyệt E4/E5 R5 install\n"
            decision = ch.add(f"{head}```yaml\n{yaml}\n```")
            return decision, {"decision_url": ch.get(decision)["html_url"], "payload": payload, "verify_world": lambda *args: None, "identity": ("e" * 40, "f" * 40)}
        decision, transition = decide(**changes)
        return world, transition, r4_tr, r3_tr, {**r4_ids, "decision": decision, "r2_decision": r2_dec_id, "r2_decision_url": start_event["decision_url"],
                                                "r4_event": r4_event_id, "r4_decision": r4_dec_id, "r4_approval": r4_ids["approval"], "r4_dossier": r4_ids["dossier"], "decide": decide}
    def test_MCR_r5_real_pins(self):
        S = self.m.schema
        found, payload = S.R5_TRANSITIONS[(REPO, "gh-2009")], r5_payload()
        self.chk(S.raw_utf8_sha256(R5_PLAN_LINE) == found["to_plan_hash"] and S.check_install_payload(payload, found) == payload, "mcr_r5_plan")
        self.chk([(s["packet_id"], s["revision"], s["generation"], s["depends_on"], s["spec_sha256"][:8]) for s in payload["seeds"]] == R5_FACTS, "mcr_r5_seeds")
        parsed = json.loads(R5_PLAN_LINE)
        wp2031_seed = parsed["packet_plan"]["seeds"][0]
        self.chk(parsed["envelope"]["max_attempts_per_packet"] == 3 and wp2031_seed["exception"] == R5_E2_EXCEPTION
                 and all(seed["exception"] is None or seed["packet_id"] in ("wp2031", "wp2032", "wp2034", "wp2007") for seed in parsed["packet_plan"]["seeds"]), "mcr_r5_e2_only")
        self.chk(found["r4_event"][0] == 8121282626 and found["r4_projection"][0] == 8113489289 and found["r4_decision"][0] == 8121272050
                 and found["r2_decision"] == [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"]
                 and found["sources"] == {"approval": [8123157825, "6de140d99904283559520a295c53f2f8e751b8f6d59cb80d31c6996e562c4170"],
                                          "dossier": [8123158254, "df9862abf6cdd1fba4da4140eebf52c4d02e8af0fe16bce02551febbd1094cf8"]}
                 and found["lease_heads"] == {"wp2031-r3-g3-google_antigravity": "370f9df3e9e288c004360ae6c1bafbf681b46b7f"}, "mcr_r5_sources")
        self.chk([step["change_request_id"] for step in S.transition_chain(REPO, "gh-2009")] == ["mcr-2009-001", "mcr-2009-002", "mcr-2009-003", "mcr-2009-004", "mcr-2009-005", "mcr-2009-006", "mcr-2009-007"], "mcr_r5_chain_len")
        bad = [lambda p: p["seeds"][0].update(generation=3), lambda p: p["seeds"][1].update(generation=4), lambda p: p["seeds"][2].update(generation=3),
               lambda p: p["seeds"][0].update(spec_sha256="f" * 64), lambda p: p["invalidated_leases"][0].update(lease_id="wp2031-r2-g2-claude"),
               lambda p: p["invalidated_leases"][0].update(generation=2), lambda p: p["invalidated_leases"].append({"lease_id": "wp2032-r3-g3-codex", "packet_id": "wp2032", "generation": 3}),
               lambda p: p.update(eligible=["wp2031"]), lambda p: p.update(plan_line=R4_PLAN_LINE)]
        for change in bad:
            p = r5_payload()
            change(p)
            self.refuses(S.SchemaError, lambda: S.check_install_payload(p, found), "mcr_r5_closure")
    def test_MCR_r5_git_world_and_literal_id(self):
        S, found, payload = self.m.schema, self.m.schema.R5_TRANSITIONS[(REPO, "gh-2009")], r5_payload()
        for seed in payload["seeds"]: seed["spec_sha256"] = sha256(b"spec").hexdigest()
        def world(heads=None, blob=0, listing=0):
            # Không phụ thuộc ref G1/G2 đã bàn giao; chỉ kiểm master, ref G3 của wp2031 và bảy đặc tả trên một snapshot.
            refs = {"refs/heads/master": "e" * 40, "refs/heads/ops/wp2004-r1-g1-lease": "f" * 40, "refs/heads/ops/wp2031-r2-g2-lease": "f" * 40,
                    **{self.m.cli.G3_REFS[k]: v for k, v in found["lease_heads"].items()}, **{s["spec_ref"]: s["spec_commit"] for s in payload["seeds"]}, **(heads or {})}
            calls = []
            def run(command, **options):
                calls.append(command[3])
                if command[3] == "ls-remote": return types.SimpleNamespace(returncode=listing, stdout="\n".join(f"{v}\t{k}" for k, v in refs.items()).encode())
                return types.SimpleNamespace(returncode=blob, stdout=b"spec")
            return self.m.cli.git_world(payload, {"master_sha": "e" * 40}, found, run), calls.count("ls-remote")
        self.chk(world() == (None, 1), "mcr_r5_git_ok_without_g1_g2")
        for bad in ({"heads": {"refs/heads/ops/wp2031-r3-g3-lease": "0" * 40}}, {"heads": {"refs/heads/master": "0" * 40}},
                    {"heads": {payload["seeds"][0]["spec_ref"]: "0" * 40}}, {"blob": 128}, {"listing": 128}):
            self.chk(world(**bad)[0] is not None, "mcr_r5_git_refuse", str(bad))
        url = f"https://github.com/{REPO}/issues/2009#issuecomment-1"
        def verdict(cid, repo=REPO, mission="gh-2009", rev=4):
            body = f"```yaml\nschema: mcr_approved.v1\nrepo: {repo}\nmission_id: {mission}\nchange_request_id: {cid}\nsupersedes_revision: {rev}\ndecision: approved\n```"
            try: S.scan_revocations([{"id": 1, "body": body, "created_at": NOW, "updated_at": NOW, "user": {"login": OWNER, "type": "User"}}], url, REPO, mission, 4)
            except S.Reject as exc: return exc.code
            except S.Hold: return "hold"
        self.chk(verdict("mcr-2009-003") == "revoked", "mcr_r5_literal_ok")
        for cid, extra in (("mcr-2009-004", {}), ("mcr-2009-003", {"rev": 3}), ("mcr-2009-003", {"mission": "gh-2010"}), ("mcr-2009-003", {"repo": "khac/repo"})):
            self.chk(verdict(cid, **extra) == "hold", "mcr_r5_literal_closed", f"{cid} {extra}")
    def test_MCR_r5_install_and_refusals(self):
        world, r5_tr, r4_tr, r3_tr, ids = self.mcr_r5_world()
        ch, S = world.channel, self.m.schema
        r4_pair = self.pair(world)
        r3_reader, r4_reader, r5_reader = world.worker("doc3", transition=r3_tr), world.worker("doc4", transition=r4_tr), world.worker("doc5", transition=r5_tr)
        self.chk(r4_reader.readback(r4_pair) == (True, "ok") and r5_reader.readback(r4_pair)[0] is False, "mcr_r5_before_readback")
        worker = world.worker(transition=r5_tr)
        self.chk(worker.run() == ("INSTALLED", False) and worker.lease_readback == (True, "ok"), "mcr_r5_install", f"{worker.lease_readback} {worker.observations}")
        r5_pair = self.pair(world)
        event, proj = r5_pair
        pt = event["checkpoint"]
        self.chk(len(ch.objects("state_event")) == 4 and len(ch.objects("state_projection")) == 1 and proj["checkpoint"] == pt
                 and (pt["revision"], pt["state_revision"], pt["activated_at_utc"], pt["budget_used"], pt["plan_hash"]) == (5, 4, r4_pair[0]["activated_at_utc"], USED, S.raw_utf8_sha256(R5_PLAN_LINE))
                 and event["prev_event_hash"] == r4_pair[0]["event_hash"] and proj["command_id"] == "i5" and world.state("fence.json")["dispatch_locked"] is False, "mcr_r5_chain")
        self.chk([(a["role"], a["object_id"]) for a in event["anchors"]] == [("decision", str(ids["decision"])), ("r4_decision", str(ids["r4_decision"])), ("r4_event", str(ids["r4_event"]))], "mcr_r5_anchors")
        writes = len(ch.writes())
        self.chk(world.run("w2", transition=r5_tr) == ("IDLE", False) and len(ch.writes()) == writes, "mcr_r5_idempotent")
        self.chk(r5_reader.readback(r5_pair) == (True, "ok") and r5_reader.readback(r4_pair)[0] is False
                 and r4_reader.readback(r5_pair)[0] is False and r3_reader.readback(r5_pair)[0] is False
                 and world.run("w3", transition=r4_tr) == ("HOLD", False) and world.run("w3", transition=r3_tr) == ("HOLD", False) and len(ch.writes()) == writes, "mcr_r5_no_replay")
        for lease in (["wp2004-r1-g1-codex", 1], ["wp2008-r1-g1-claude", 1], ["wp2031-r2-g2-claude", 2], ["wp2032-r3-g2-codex", 2], ["wp2031-r3-g3-google_antigravity", 3]):
            self.chk(r5_reader.readback(r5_pair, lease=lease)[0] is False, "mcr_r5_voided_lease", str(lease))
        for lease in (["wp2031-r3-g4-google_antigravity", 4], ["wp2032-r3-g3-codex", 3], ["wp2033-r2-g2", 2]):
            self.chk(r5_reader.readback(r5_pair, lease=lease) == (True, "ok"), "mcr_r5_retained_and_new_lease", str(lease))
        self.doCleanups()
        for label, change in (("mcr_r5_skip_r4", "skip"), ("mcr_r5_r3_src", "r3_dossier"), ("mcr_r5_r3_dec", "r3_decision"),
                              ("mcr_r5_r4_src", "r4_dossier"), ("mcr_r5_r4_dec", "r4_decision"), ("mcr_r5_r4_event", "r4_event"),
                              ("mcr_r5_no_dual_approval", "no_approval"), ("mcr_r5_replay_r4_dec", "replay_r4"), ("mcr_r5_bad_e5", "bad_e5"),
                              ("mcr_r5_expired", "expired"), ("mcr_r5_artifact", "artifact"), ("mcr_r5_perm", "perm"),
                              ("mcr_r5_bac", "bac"), ("mcr_r5_bac_r4", "bac_r4"), ("mcr_r5_cancel", "cancel"), ("mcr_r5_proj_drift", "drift"), ("mcr_r5_world", "world")):
            if change == "skip":
                w, r4, r3, _ = self.mcr_r4_world()
                with mock.patch.dict(S.R5_TRANSITIONS, {(REPO, "gh-77"): S.R5_TRANSITIONS[(REPO, "gh-2009")]}):
                    self.chk(w.run(transition={**r4, "payload": r5_payload()}) == ("HOLD", False) and len(w.channel.objects("state_event")) == 2, label)
                self.doCleanups()
                continue
            w, tr, r4, _, d = self.mcr_r5_world()
            if change in ("r3_dossier", "r3_decision", "r4_dossier", "r4_decision", "r4_event"): w.channel.get(d[change])["body"] += "x"
            elif change == "no_approval": tr = d["decide"]("i6", approved_block="")[1]
            elif change == "replay_r4": tr = {**tr, "decision_url": r4["decision_url"]}
            elif change == "bad_e5": tr = d["decide"]("i6", payload_sha256="0" * 64)[1]
            elif change == "expired": tr = d["decide"]("i6", expires_at_utc=NOW)[1]
            elif change == "artifact": tr = d["decide"]("i6", code_tree_sha="0" * 40)[1]
            elif change == "perm": w.channel.permissions[OWNER] = (200, "read")
            elif change == "bac": w.channel.add(f"bac: {tr['decision_url']}")
            elif change == "bac_r4": w.channel.add(f"bac: {r4['decision_url']}")
            elif change == "cancel": w.channel.add(f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```")
            elif change == "world": tr["verify_world"] = lambda *args: "G3 lệch"
            elif change == "drift":
                item, obj = w.channel.get(d["projection"]), w.channel.objects("state_projection")[0]
                pt = {**obj["checkpoint"], "state_revision": 99}
                item["body"] = S.render_marker("state_projection", {**obj, "checkpoint": pt, "state_hash": S.canonical_sha256(pt)})
            before = list(w.channel.writes())
            self.chk(w.run(transition=tr) == ("HOLD", False) and w.channel.writes() == before, label)
            self.doCleanups()
        for role in ("r3_dossier", "r4_dossier", "r4_decision"):
            w, tr, _, _, d = self.mcr_r5_world()
            self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r5_tamper_setup", role)
            w.channel.get(d[role])["body"] += " "
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r5_tamper_readback", role)
            self.chk(w.run("w2", transition=tr) == ("PAUSED", False) and w.channel.objects("state_projection")[0]["checkpoint"]["revision"] == 5
                     and w.state("fence.json")["writes_closed"], "mcr_r5_tamper_f06", role)
            self.doCleanups()
    def test_MCR_r5_crash_recovery(self):
        world, r5_tr, r4_tr, _, ids = self.mcr_r5_world()
        r4_pair, reader = self.pair(world), world.worker("doc", transition=r5_tr)
        world.crash("after_response_before_projection", transition=r5_tr)
        self.chk(reader.readback(self.pair(world))[0] is False and reader.readback(r4_pair)[0] is False, "mcr_r5_inflight")
        self.chk(world.run("w2", transition=r4_tr) == ("HOLD", False) and world.run("w2", transition=ids["decide"]("i9")[1]) == ("HOLD", False), "mcr_r5_recover_wrong_tr")
        self.chk(world.run("w2", transition=r5_tr) == ("RECOVERED", False) and len(world.channel.objects("state_event")) == 4, "mcr_r5_recover_ok")
        self.chk(reader.readback(self.pair(world)) == (True, "ok") and world.run("w3", transition=r5_tr) == ("IDLE", False), "mcr_r5_recover_settled")
        self.doCleanups()
        for role in ("r3_dossier", "r4_dossier"):
            world, r5_tr, _, _, ids = self.mcr_r5_world()
            world.crash("after_response_before_projection", transition=r5_tr)
            world.channel.get(ids[role])["body"] += " sửa"
            self.chk(world.run("w2", transition=r5_tr)[0] == "RECOVERED" and world.worker("doc", transition=r5_tr).readback(self.pair(world))[0] is False, "mcr_r5_recover_tamper", role)
            self.chk(world.run("w3", transition=r5_tr) == ("PAUSED", False) and world.channel.counts() == (4, 1, 1), "mcr_r5_recover_f06", role)
            self.doCleanups()
        world, r5_tr, _, _, _ = self.mcr_r5_world()
        world.crash("after_dispatched_before_append", transition=r5_tr)
        self.chk(world.run("w2", transition=r5_tr) == ("AMBIGUOUS", False) and len(world.channel.objects("state_event")) == 3
                 and world.worker("doc", transition=r5_tr).readback(self.pair(world))[0] is False, "mcr_r5_ambiguous")
    def test_MCR_r5_r2_decision_and_projection_identity(self):
        def mutate_r2(ch, d, kind):
            if kind == "bac": ch.add(f"bac: {d['r2_decision_url']}")
            elif kind == "delete": ch.comments.remove(ch.get(d["r2_decision"]))
            elif kind == "actor": ch.get(d["r2_decision"])["user"] = {"login": "nguoi-la", "type": "User"}
            elif kind == "body": ch.get(d["r2_decision"])["body"] += " "
            elif kind == "edited": ch.get(d["r2_decision"])["updated_at"] = L2.CLOSE
            elif kind == "perm": ch.permissions[OWNER] = (200, "read")
            elif kind == "url": ch.get(d["r2_decision"])["html_url"] = d["r2_decision_url"].replace("/issues/", "/pull/")
        def swap_projection(ch, old_id, replace):
            item = ch.get(old_id)
            ch.comments.remove(item)
            if replace: ch.add(item["body"], oid=max(c["id"] for c in ch.comments if c["id"] < 100000) + 100)
        for kind in ("bac", "delete", "actor", "body", "edited", "perm", "url"):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, d = self.mcr_r5_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r5_r2_setup", f"{kind}:{stage}")
                pair = self.pair(w)
                mutate_r2(w.channel, d, kind)
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r5_r2_hold", f"{kind}:{stage}")
                if stage != "before_install":
                    self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r5_r2_readback", f"{kind}:{stage}")
                self.doCleanups()
        for replace in (False, True):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, d = self.mcr_r5_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r5_proj_setup", f"{replace}:{stage}")
                pair = self.pair(w)
                swap_projection(w.channel, d["projection"], replace)
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r5_proj_hold", f"{replace}:{stage}")
                if stage != "before_install":
                    self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r5_proj_readback", f"{replace}:{stage}")
                self.doCleanups()
        w, tr, _, _, d = self.mcr_r5_world()
        hook = lambda boundary: swap_projection(w.channel, d["projection"], True) if boundary == "after_projection_before_readback" else None
        self.chk(w.run(transition=tr, test_hook=hook) == ("AMBIGUOUS", False)
                 and w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r5_proj_swapped_after_patch")
        self.doCleanups()
    # --- MCR-2009-004: chuyển tiếp R5 -> R6 trên chuỗi bất biến R2 -> R3 -> R4 -> R5 -> R6 ---
    def mcr_r6_world(self, tweak=None, **changes):
        world, r5_tr, r4_tr, r3_tr, r5_ids = self.mcr_r5_world()
        S, ch = self.m.schema, world.channel
        self.chk(world.run(transition=r5_tr) == ("INSTALLED", False), "mcr_r6_setup_r5")
        r5_event_id = ch.comments[[i for i, item in enumerate(ch.comments) if '"event_type":"install"' in item["body"]][-1]]["id"]
        r5_proj_id, r5_dec_id = r5_ids["projection"], r5_ids["decision"]
        payload = r6_payload()
        if tweak: tweak(payload)
        for oid, body in ((8125565172, "#2009 duyệt kế hoạch R6"), (8125565567, "#2009 hồ sơ MCR R6")): ch.add(body, oid=oid)
        raw = lambda oid: S.raw_utf8_sha256(ch.get(oid)["body"])
        r6_found = {**S.R6_TRANSITIONS[(REPO, "gh-2009")], "r5_event": [r5_event_id, raw(r5_event_id)], "r5_projection": [r5_proj_id, raw(r5_proj_id)],
                    "r5_decision": [r5_dec_id, raw(r5_dec_id)], "r2_decision": [r5_ids["r2_decision"], raw(r5_ids["r2_decision"])],
                    "sources": {"approval": [8125565172, raw(8125565172)], "dossier": [8125565567, raw(8125565567)]}}
        for patcher in (mock.patch.dict(S.R6_TRANSITIONS, {(REPO, "gh-77"): r6_found}), mock.patch.dict(S.MCR_LITERAL_IDS, {"mcr-2009-004": (REPO, "gh-77", 5)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        def decide(command_id="i6", approved_block=None, **over):
            record = {"schema": "mcr_install.v1", "repo": REPO, "mission_id": "gh-77", **{key: r6_found[key] for key in S.TRANSITION_KEYS}, "command_id": command_id,
                      "payload_sha256": S.canonical_sha256(payload), "master_sha": "a" * 40, "code_commit_sha": "a" * 40, "code_tree_sha": "b" * 40,
                      "expires_at_utc": L2.CLOSE, "decision": "approved", **over}
            mcr = approved_block if approved_block is not None else f"schema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-2009-004\nsupersedes_revision: 5\ndecision: approved"
            yaml = "\n".join(f"{key}: {value}" for key, value in record.items())
            head = f"Duyệt E4/E5 R6 install\n```yaml\n{mcr}\n```\n" if mcr else "Duyệt E4/E5 R6 install\n"
            decision = ch.add(f"{head}```yaml\n{yaml}\n```")
            return decision, {"decision_url": ch.get(decision)["html_url"], "payload": payload, "verify_world": lambda *args: None, "identity": ("a" * 40, "b" * 40)}
        decision, transition = decide(**changes)
        return world, transition, r5_tr, r4_tr, r3_tr, {**r5_ids, "decision": decision, "r5_event": r5_event_id, "r5_decision": r5_dec_id,
                                                       "approval": 8125565172, "dossier": 8125565567, "decide": decide}
    def test_MCR_r6_real_pins(self):
        S = self.m.schema
        found, payload = S.R6_TRANSITIONS[(REPO, "gh-2009")], r6_payload()
        self.chk(S.raw_utf8_sha256(R6_PLAN_LINE) == found["to_plan_hash"] and S.check_install_payload(payload, found) == payload, "mcr_r6_plan")
        self.chk([(s["packet_id"], s["revision"], s["generation"], s["depends_on"], s["spec_sha256"][:8]) for s in payload["seeds"]] == R6_FACTS, "mcr_r6_seeds")
        self.chk(payload["eligible"] == ["wp2032", "wp2068"] and "wp2033" not in payload["eligible"]
                 and payload["cancelled"] == ["wp2004", "wp2008", "wp2031"]
                 and payload["invalidated_leases"] == [{"lease_id": "wp2031-r3-g4-google_antigravity", "packet_id": "wp2031", "generation": 4}], "mcr_r6_scope")
        self.chk(found["r5_event"] == [8123740427, "067194dcfe58356a8c417af10cd3a68220da2e41254805547e470ec916ba36a6"]
                 and found["r5_projection"] == [8113489289, "f1a4e6b432065f20ac0bfca203ee3c90806c11fefe7d234b5ce4592c67d2a43d"]
                 and found["r5_decision"] == [8123734728, "05ffe974139e22dd37f643827aed79ff847e01549e63e7e8dec287c5b316afe4"]
                 and found["r2_decision"] == [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"]
                 and found["sources"] == {"approval": [8125565172, "ac3c5ebd4957ab3b507a7bb741cf5bf838844cc12b6f85eae76f1baa47438e05"],
                                          "dossier": [8125565567, "400317f554ed808d52b549e3af1e461fe52c53abae31dda2dd8e9c714c75be87"]}
                 and found["lease_heads"] == {"wp2031-r3-g4-google_antigravity": "d70b7cf0289de2411d1d22664cd7e0b8e0cefb09"}, "mcr_r6_sources")
        self.chk([step["change_request_id"] for step in S.transition_chain(REPO, "gh-2009")] == ["mcr-2009-001", "mcr-2009-002", "mcr-2009-003", "mcr-2009-004", "mcr-2009-005", "mcr-2009-006", "mcr-2009-007"], "mcr_r6_chain_len")
        bad = [lambda p: p["seeds"][0].update(generation=4), lambda p: p["seeds"][1].update(generation=4), lambda p: p["seeds"][2].update(generation=3),
               lambda p: p["seeds"][2].update(depends_on=[]), lambda p: p["seeds"][0].update(spec_sha256="f" * 64),
               lambda p: p["invalidated_leases"][0].update(lease_id="wp2031-r3-g3-google_antigravity"), lambda p: p["invalidated_leases"][0].update(generation=3),
               lambda p: p["invalidated_leases"].append({"lease_id": "wp2032-r3-g3-codex", "packet_id": "wp2032", "generation": 3}),
               lambda p: p.update(eligible=["wp2032", "wp2033", "wp2068"]), lambda p: p.update(eligible=["wp2068", "wp2032"]),
               lambda p: p.update(cancelled=["wp2004", "wp2008"]), lambda p: p.update(plan_line=R5_PLAN_LINE)]
        for change in bad:
            p = r6_payload()
            change(p)
            self.refuses(S.SchemaError, lambda: S.check_install_payload(p, found), "mcr_r6_closure")
    def test_MCR_r6_git_world_and_literal_id(self):
        S, found, payload = self.m.schema, self.m.schema.R6_TRANSITIONS[(REPO, "gh-2009")], r6_payload()
        for seed in payload["seeds"]: seed["spec_sha256"] = sha256(b"spec").hexdigest()
        def world(heads=None, blob=0, listing=0):
            # Không phụ thuộc ref G1/G2/G3 cũ; kiểm master, ref G4 wp2031 và bảy đặc tả trên một snapshot.
            refs = {"refs/heads/master": "1" * 40, "refs/heads/ops/wp2004-r1-g1-lease": "f" * 40, "refs/heads/ops/wp2031-r3-g3-lease": "f" * 40,
                    **{self.m.cli.G4_REFS[k]: v for k, v in found["lease_heads"].items()}, **{s["spec_ref"]: s["spec_commit"] for s in payload["seeds"]}, **(heads or {})}
            calls = []
            def run(command, **options):
                calls.append(command[3])
                if command[3] == "ls-remote": return types.SimpleNamespace(returncode=listing, stdout="\n".join(f"{v}\t{k}" for k, v in refs.items()).encode())
                return types.SimpleNamespace(returncode=blob, stdout=b"spec")
            return self.m.cli.git_world(payload, {"master_sha": "1" * 40}, found, run), calls.count("ls-remote")
        self.chk(world() == (None, 1), "mcr_r6_git_ok_without_prior_refs")
        for bad in ({"heads": {"refs/heads/ops/wp2031-r3-g4-lease": "0" * 40}}, {"heads": {"refs/heads/master": "0" * 40}},
                    {"heads": {payload["seeds"][0]["spec_ref"]: "0" * 40}}, {"blob": 128}, {"listing": 128}):
            self.chk(world(**bad)[0] is not None, "mcr_r6_git_refuse", str(bad))
        url = f"https://github.com/{REPO}/issues/2009#issuecomment-1"
        def verdict(cid, repo=REPO, mission="gh-2009", rev=5):
            body = f"```yaml\nschema: mcr_approved.v1\nrepo: {repo}\nmission_id: {mission}\nchange_request_id: {cid}\nsupersedes_revision: {rev}\ndecision: approved\n```"
            try: S.scan_revocations([{"id": 1, "body": body, "created_at": NOW, "updated_at": NOW, "user": {"login": OWNER, "type": "User"}}], url, REPO, mission, 5)
            except S.Reject as exc: return exc.code
            except S.Hold: return "hold"
        self.chk(verdict("mcr-2009-004") == "revoked", "mcr_r6_literal_ok")
        for cid, extra in (("mcr-2009-005", {}), ("mcr-2009-004", {"rev": 4}), ("mcr-2009-004", {"mission": "gh-2010"}), ("mcr-2009-004", {"repo": "khac/repo"})):
            self.chk(verdict(cid, **extra) == "hold", "mcr_r6_literal_closed", f"{cid} {extra}")
    def test_MCR_r6_install_and_refusals(self):
        world, r6_tr, r5_tr, r4_tr, r3_tr, ids = self.mcr_r6_world()
        ch, S = world.channel, self.m.schema
        r5_pair = self.pair(world)
        readers = [world.worker(f"doc{n}", transition=tr) for n, tr in ((3, r3_tr), (4, r4_tr), (5, r5_tr), (6, r6_tr))]
        self.chk(readers[2].readback(r5_pair) == (True, "ok") and readers[3].readback(r5_pair)[0] is False, "mcr_r6_before_readback")
        worker = world.worker(transition=r6_tr)
        self.chk(worker.run() == ("INSTALLED", False) and worker.lease_readback == (True, "ok"), "mcr_r6_install", f"{worker.lease_readback} {worker.observations}")
        r6_pair = self.pair(world)
        event, proj = r6_pair
        pt = event["checkpoint"]
        self.chk(len(ch.objects("state_event")) == 5 and len(ch.objects("state_projection")) == 1 and proj["checkpoint"] == pt
                 and (pt["revision"], pt["state_revision"], pt["activated_at_utc"], pt["budget_used"], pt["plan_hash"]) == (6, 5, r5_pair[0]["activated_at_utc"], USED, S.raw_utf8_sha256(R6_PLAN_LINE))
                 and event["prev_event_hash"] == r5_pair[0]["event_hash"] and proj["command_id"] == "i6" and world.state("fence.json")["dispatch_locked"] is False, "mcr_r6_chain")
        self.chk([(a["role"], a["object_id"]) for a in event["anchors"]] == [("decision", str(ids["decision"])), ("approval", "8125565172"), ("dossier", "8125565567")], "mcr_r6_anchors")
        writes = len(ch.writes())
        self.chk(world.run("w2", transition=r6_tr) == ("IDLE", False) and len(ch.writes()) == writes, "mcr_r6_idempotent")
        self.chk(readers[3].readback(r6_pair) == (True, "ok") and readers[3].readback(r5_pair)[0] is False
                 and all(r.readback(r6_pair)[0] is False for r in readers[:3])
                 and all(world.run("w3", transition=tr) == ("HOLD", False) for tr in (r5_tr, r4_tr, r3_tr)) and len(ch.writes()) == writes, "mcr_r6_no_replay")
        for lease in (["wp2004-r1-g1-codex", 1], ["wp2008-r1-g1-claude", 1], ["wp2031-r2-g2-claude", 2], ["wp2032-r3-g2-codex", 2],
                      ["wp2031-r3-g3-google_antigravity", 3], ["wp2031-r3-g4-google_antigravity", 4]):
            self.chk(readers[3].readback(r6_pair, lease=lease)[0] is False, "mcr_r6_voided_lease", str(lease))
        for lease in (["wp2068-r1-g5-google_antigravity", 5], ["wp2032-r3-g3-codex", 3], ["wp2034-r3-g2", 2]):
            self.chk(readers[3].readback(r6_pair, lease=lease) == (True, "ok"), "mcr_r6_retained_and_new_lease", str(lease))
        self.doCleanups()
        controls = ("skip", "r7", "r3_dossier", "r3_decision", "r4_dossier", "r4_decision", "r4_event", "r5_decision", "r5_event",
                    "approval", "dossier", "use_approval", "use_dossier", "no_approval", "replay_r5", "bad_e5",
                    "expired", "artifact", "perm", "bac", "bac_r5", "cancel", "drift", "world")
        for change in controls:
            if change == "skip":
                w, r5, _, _, _ = self.mcr_r5_world()
                with mock.patch.dict(S.R6_TRANSITIONS, {(REPO, "gh-77"): S.R6_TRANSITIONS[(REPO, "gh-2009")]}):
                    self.chk(w.run(transition={**r5, "payload": r6_payload()}) == ("HOLD", False) and len(w.channel.objects("state_event")) == 3, "mcr_r6_skip_r5")
                self.doCleanups()
                continue
            w, tr, r5, _, _, d = self.mcr_r6_world()
            if change == "r7": tr = {**tr, "payload": {**r6_payload(), "plan_line": R6_PLAN_LINE.replace('"mcr-2009-004"', '"mcr-2009-005"', 1)}}
            elif change in ("r3_dossier", "r3_decision", "r4_dossier", "r4_decision", "r4_event", "r5_decision", "r5_event", "approval", "dossier"):
                w.channel.get(d[change])["body"] += "x"
            elif change in ("use_approval", "use_dossier"): tr = {**tr, "decision_url": w.channel.get(d[change[4:]])["html_url"]}
            elif change == "no_approval": tr = d["decide"]("i7", approved_block="")[1]
            elif change == "replay_r5": tr = {**tr, "decision_url": r5["decision_url"]}
            elif change == "bad_e5": tr = d["decide"]("i7", payload_sha256="0" * 64)[1]
            elif change == "expired": tr = d["decide"]("i7", expires_at_utc=NOW)[1]
            elif change == "artifact": tr = d["decide"]("i7", code_tree_sha="f" * 40)[1]
            elif change == "perm": w.channel.permissions[OWNER] = (200, "read")
            elif change == "bac": w.channel.add(f"bac: {tr['decision_url']}")
            elif change == "bac_r5": w.channel.add(f"bac: {r5['decision_url']}")
            elif change == "cancel": w.channel.add(f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```")
            elif change == "world": tr["verify_world"] = lambda *args: "G4 lệch"
            elif change == "drift":
                item, obj = w.channel.get(d["projection"]), w.channel.objects("state_projection")[0]
                pt = {**obj["checkpoint"], "state_revision": 99}
                item["body"] = S.render_marker("state_projection", {**obj, "checkpoint": pt, "state_hash": S.canonical_sha256(pt)})
            before = list(w.channel.writes())
            self.chk(w.run(transition=tr) == ("HOLD", False) and w.channel.writes() == before, f"mcr_r6_{change}")
            self.doCleanups()
        w, tr, _, _, _, d = self.mcr_r6_world()
        off_issue = {oid: w.channel.get(oid) for oid in (8125565172, 8125565567)}
        for item in off_issue.values(): w.channel.comments.remove(item)
        orig_send = w.transport._send
        def send(method, path, payload=None, fence_epoch=None):
            if method == "GET":
                for oid, item in off_issue.items():
                    if path == f"repos/{REPO}/issues/comments/{oid}": return 200, item
            return orig_send(method, path, payload, fence_epoch)
        with mock.patch.object(w.transport, "_send", send):
            self.chk(w.run(transition=tr) == ("INSTALLED", False) and w.worker("doc", transition=tr).readback(self.pair(w)) == (True, "ok"), "mcr_r6_off_issue_fact")
            off_issue.pop(8125565172)
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False and w.run("w2", transition=tr) == ("PAUSED", False), "mcr_r6_off_issue_404")
        self.doCleanups()
        for role in ("r4_dossier", "r5_decision", "approval", "dossier"):
            w, tr, _, _, _, d = self.mcr_r6_world()
            self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r6_tamper_setup", role)
            w.channel.get(d[role])["body"] += " "
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r6_tamper_readback", role)
            self.chk(w.run("w2", transition=tr) == ("PAUSED", False) and w.channel.objects("state_projection")[0]["checkpoint"]["revision"] == 6
                     and w.state("fence.json")["writes_closed"], "mcr_r6_tamper_f06", role)
            self.doCleanups()
    def test_MCR_r6_crash_recovery_and_pins(self):
        world, r6_tr, r5_tr, _, _, ids = self.mcr_r6_world()
        r5_pair, reader = self.pair(world), world.worker("doc", transition=r6_tr)
        world.crash("after_response_before_projection", transition=r6_tr)
        self.chk(reader.readback(self.pair(world))[0] is False and reader.readback(r5_pair)[0] is False, "mcr_r6_inflight")
        self.chk(world.run("w2", transition=r5_tr) == ("HOLD", False) and world.run("w2", transition=ids["decide"]("i9")[1]) == ("HOLD", False), "mcr_r6_recover_wrong_tr")
        self.chk(world.run("w2", transition=r6_tr) == ("RECOVERED", False) and len(world.channel.objects("state_event")) == 5
                 and len(world.channel.objects("state_projection")) == 1, "mcr_r6_recover_ok")
        self.chk(reader.readback(self.pair(world)) == (True, "ok") and world.run("w3", transition=r6_tr) == ("IDLE", False), "mcr_r6_recover_settled")
        self.doCleanups()
        for role in ("r4_dossier", "dossier"):
            world, r6_tr, _, _, _, ids = self.mcr_r6_world()
            world.crash("after_response_before_projection", transition=r6_tr)
            world.channel.get(ids[role])["body"] += " sửa"
            self.chk(world.run("w2", transition=r6_tr)[0] == "RECOVERED" and world.worker("doc", transition=r6_tr).readback(self.pair(world))[0] is False, "mcr_r6_recover_tamper", role)
            self.chk(world.run("w3", transition=r6_tr) == ("PAUSED", False) and world.channel.counts() == (5, 1, 1), "mcr_r6_recover_f06", role)
            self.doCleanups()
        world, r6_tr, _, _, _, _ = self.mcr_r6_world()
        world.crash("after_dispatched_before_append", transition=r6_tr)
        self.chk(world.run("w2", transition=r6_tr) == ("AMBIGUOUS", False) and len(world.channel.objects("state_event")) == 4
                 and world.worker("doc", transition=r6_tr).readback(self.pair(world))[0] is False, "mcr_r6_ambiguous")
        self.doCleanups()
        def swap_projection(ch, old_id, replace):
            item = ch.get(old_id)
            ch.comments.remove(item)
            if replace: ch.add(item["body"], oid=max(c["id"] for c in ch.comments if c["id"] < 100000) + 100)
        for kind in ("bac", "delete", "body", "perm"):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, d = self.mcr_r6_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r6_r2_setup", f"{kind}:{stage}")
                pair = self.pair(w)
                if kind == "bac": w.channel.add(f"bac: {d['r2_decision_url']}")
                elif kind == "delete": w.channel.comments.remove(w.channel.get(d["r2_decision"]))
                elif kind == "body": w.channel.get(d["r2_decision"])["body"] += " "
                elif kind == "perm": w.channel.permissions[OWNER] = (200, "read")
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r6_r2_hold", f"{kind}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r6_r2_readback", f"{kind}:{stage}")
                self.doCleanups()
        for replace in (False, True):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, d = self.mcr_r6_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r6_proj_setup", f"{replace}:{stage}")
                pair = self.pair(w)
                swap_projection(w.channel, d["projection"], replace)
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r6_proj_hold", f"{replace}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r6_proj_readback", f"{replace}:{stage}")
                self.doCleanups()
        w, tr, _, _, _, d = self.mcr_r6_world()
        hook = lambda boundary: swap_projection(w.channel, d["projection"], True) if boundary == "after_projection_before_readback" else None
        self.chk(w.run(transition=tr, test_hook=hook) == ("AMBIGUOUS", False)
                 and w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r6_proj_swapped_after_patch")
        self.doCleanups()
    # --- MCR-2009-005: chuyển tiếp R6 -> R7 trên chuỗi bất biến R2 -> R3 -> R4 -> R5 -> R6 -> R7 ---
    def mcr_r7_world(self, tweak=None, **changes):
        world, r6_tr, r5_tr, r4_tr, r3_tr, r6_ids = self.mcr_r6_world()
        S, ch = self.m.schema, world.channel
        self.chk(world.run(transition=r6_tr) == ("INSTALLED", False), "mcr_r7_setup_r6")
        r6_event_id = ch.comments[[i for i, item in enumerate(ch.comments) if '"event_type":"install"' in item["body"]][-1]]["id"]
        r6_proj_id, r6_dec_id = r6_ids["projection"], r6_ids["decision"]
        payload = r7_payload()
        if tweak: tweak(payload)
        for oid, body in ((8138564963, "#2009 duyệt kế hoạch R7"), (8138565428, "#2009 hồ sơ MCR R7")): ch.add(body, oid=oid)
        raw = lambda oid: S.raw_utf8_sha256(ch.get(oid)["body"])
        r7_found = {**S.R7_TRANSITIONS[(REPO, "gh-2009")], "r6_event": [r6_event_id, raw(r6_event_id)], "r6_projection": [r6_proj_id, raw(r6_proj_id)],
                    "r6_decision": [r6_dec_id, raw(r6_dec_id)], "r2_decision": [r6_ids["r2_decision"], raw(r6_ids["r2_decision"])],
                    "sources": {"approval": [8138564963, raw(8138564963)], "dossier": [8138565428, raw(8138565428)]}}
        for patcher in (mock.patch.dict(S.R7_TRANSITIONS, {(REPO, "gh-77"): r7_found}), mock.patch.dict(S.MCR_LITERAL_IDS, {"mcr-2009-005": (REPO, "gh-77", 6)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        def decide(command_id="i7", approved_block=None, **over):
            record = {"schema": "mcr_install.v1", "repo": REPO, "mission_id": "gh-77", **{key: r7_found[key] for key in S.TRANSITION_KEYS}, "command_id": command_id,
                      "payload_sha256": S.canonical_sha256(payload), "master_sha": "c" * 40, "code_commit_sha": "c" * 40, "code_tree_sha": "d" * 40,
                      "expires_at_utc": L2.CLOSE, "decision": "approved", **over}
            mcr = approved_block if approved_block is not None else f"schema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-2009-005\nsupersedes_revision: 6\ndecision: approved"
            yaml = "\n".join(f"{key}: {value}" for key, value in record.items())
            head = f"Duyệt E4/E5 R7 install\n```yaml\n{mcr}\n```\n" if mcr else "Duyệt E4/E5 R7 install\n"
            decision = ch.add(f"{head}```yaml\n{yaml}\n```")
            return decision, {"decision_url": ch.get(decision)["html_url"], "payload": payload, "verify_world": lambda *args: None, "identity": ("c" * 40, "d" * 40)}
        decision, transition = decide(**changes)
        return world, transition, r6_tr, r5_tr, r4_tr, r3_tr, {**r6_ids, "decision": decision, "r6_event": r6_event_id, "r6_decision": r6_dec_id,
                                                              "approval": 8138564963, "dossier": 8138565428, "decide": decide}
    def test_MCR_r7_real_pins(self):
        S = self.m.schema
        found, payload = S.R7_TRANSITIONS[(REPO, "gh-2009")], r7_payload()
        self.chk(S.raw_utf8_sha256(R7_PLAN_LINE) == found["to_plan_hash"] and S.check_install_payload(payload, found) == payload, "mcr_r7_plan")
        self.chk([(s["packet_id"], s["revision"], s["generation"], s["depends_on"], s["spec_sha256"][:8]) for s in payload["seeds"]] == R7_FACTS, "mcr_r7_seeds")
        self.chk(payload["eligible"] == ["wp2032", "wp2068"] and payload["cancelled"] == ["wp2004", "wp2008", "wp2031"]
                 and payload["invalidated_leases"] == [{"lease_id": "wp2032-r3-g3-codex", "packet_id": "wp2032", "generation": 3}], "mcr_r7_scope")
        self.chk(found["r6_event"] == [8126862311, "1d9c4ffb5cb006d26cbb97a36baf38200183a36f470bef13bde2ad7a1b0d6ad1"]
                 and found["r6_projection"] == [8113489289, "c919c2700fe885eb4fa8951d53b3bf0040972f56e9428a3ccc5077640ec86a71"]
                 and found["r6_decision"] == [8126856610, "2e2a05b29c361fdc3ea0ad5b55a37391d6ef09eb07025a53c8ab023fa5a1bed0"]
                 and found["r2_decision"] == [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"]
                 and found["sources"] == {"approval": [8138564963, "c29f06775c33db11e0465b732486648893b82344d5d0b6422cc859fd75c9e97b"],
                                          "dossier": [8138565428, "68c13eaa8ef605c68b6f59b1067164142df3aea22b1686c07d841ee9a861ac78"]}
                 and found["lease_heads"] == {"wp2032-r3-g3-codex": "062a6f0e12619ed4e832a4193a61521827fd9a99"}, "mcr_r7_sources")
        self.chk([step["change_request_id"] for step in S.transition_chain(REPO, "gh-2009")] == ["mcr-2009-001", "mcr-2009-002", "mcr-2009-003", "mcr-2009-004", "mcr-2009-005", "mcr-2009-006", "mcr-2009-007"], "mcr_r7_chain_len")
        bad = [lambda p: p["seeds"][0].update(generation=6), lambda p: p["seeds"][1].update(generation=3), lambda p: p["seeds"][2].update(generation=3),
               lambda p: p["seeds"][2].update(depends_on=[]), lambda p: p["seeds"][1].update(spec_sha256="f" * 64),
               lambda p: p["invalidated_leases"][0].update(lease_id="wp2031-r3-g4-google_antigravity"), lambda p: p["invalidated_leases"][0].update(generation=2),
               lambda p: p["invalidated_leases"].append({"lease_id": "wp2068-r1-g5-google_antigravity", "packet_id": "wp2068", "generation": 5}),
               lambda p: p.update(eligible=["wp2032"]), lambda p: p.update(cancelled=["wp2004", "wp2008"]), lambda p: p.update(plan_line=R6_PLAN_LINE)]
        for change in bad:
            p = r7_payload()
            change(p)
            self.refuses(S.SchemaError, lambda: S.check_install_payload(p, found), "mcr_r7_closure")
    def test_MCR_r7_git_world_and_literal_id(self):
        S, found, payload = self.m.schema, self.m.schema.R7_TRANSITIONS[(REPO, "gh-2009")], r7_payload()
        for seed in payload["seeds"]: seed["spec_sha256"] = sha256(b"spec").hexdigest()
        def world(heads=None, blob=0, listing=0):
            # Không phụ thuộc ref G1/G2/G3(wp2031)/G4 cũ; kiểm master, ref G3 wp2032 và bảy đặc tả trên một snapshot.
            refs = {"refs/heads/master": "c" * 40, "refs/heads/ops/wp2004-r1-g1-lease": "f" * 40, "refs/heads/ops/wp2031-r3-g4-lease": "f" * 40,
                    **{self.m.cli.G3_REFS[k]: v for k, v in found["lease_heads"].items()}, **{s["spec_ref"]: s["spec_commit"] for s in payload["seeds"]}, **(heads or {})}
            calls = []
            def run(command, **options):
                calls.append(command[3])
                if command[3] == "ls-remote": return types.SimpleNamespace(returncode=listing, stdout="\n".join(f"{v}\t{k}" for k, v in refs.items()).encode())
                return types.SimpleNamespace(returncode=blob, stdout=b"spec")
            return self.m.cli.git_world(payload, {"master_sha": "c" * 40}, found, run), calls.count("ls-remote")
        self.chk(world() == (None, 1), "mcr_r7_git_ok_without_prior_refs")
        for bad in ({"heads": {"refs/heads/ops/wp2032-r3-g3-lease": "0" * 40}}, {"heads": {"refs/heads/master": "0" * 40}},
                    {"heads": {payload["seeds"][1]["spec_ref"]: "0" * 40}}, {"blob": 128}, {"listing": 128}):
            self.chk(world(**bad)[0] is not None, "mcr_r7_git_refuse", str(bad))
        self.chk("G3" in world(heads={"refs/heads/ops/wp2032-r3-g3-lease": "0" * 40})[0], "mcr_r7_git_gen_label")
        url = f"https://github.com/{REPO}/issues/2009#issuecomment-1"
        def verdict(cid, repo=REPO, mission="gh-2009", rev=6):
            body = f"```yaml\nschema: mcr_approved.v1\nrepo: {repo}\nmission_id: {mission}\nchange_request_id: {cid}\nsupersedes_revision: {rev}\ndecision: approved\n```"
            try: S.scan_revocations([{"id": 1, "body": body, "created_at": NOW, "updated_at": NOW, "user": {"login": OWNER, "type": "User"}}], url, REPO, mission, 6)
            except S.Reject as exc: return exc.code
            except S.Hold: return "hold"
        self.chk(verdict("mcr-2009-005") == "revoked", "mcr_r7_literal_ok")
        for cid, extra in (("mcr-2009-006", {}), ("mcr-2009-005", {"rev": 5}), ("mcr-2009-005", {"mission": "gh-2010"}), ("mcr-2009-005", {"repo": "khac/repo"})):
            self.chk(verdict(cid, **extra) == "hold", "mcr_r7_literal_closed", f"{cid} {extra}")
    def test_MCR_r7_install_and_refusals(self):
        world, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr, ids = self.mcr_r7_world()
        ch, S = world.channel, self.m.schema
        r6_pair = self.pair(world)
        readers = [world.worker(f"doc{n}", transition=tr) for n, tr in ((3, r3_tr), (4, r4_tr), (5, r5_tr), (6, r6_tr), (7, r7_tr))]
        self.chk(readers[3].readback(r6_pair) == (True, "ok") and readers[4].readback(r6_pair)[0] is False, "mcr_r7_before_readback")
        worker = world.worker(transition=r7_tr)
        self.chk(worker.run() == ("INSTALLED", False) and worker.lease_readback == (True, "ok"), "mcr_r7_install", f"{worker.lease_readback} {worker.observations}")
        r7_pair = self.pair(world)
        event, proj = r7_pair
        pt = event["checkpoint"]
        self.chk(len(ch.objects("state_event")) == 6 and len(ch.objects("state_projection")) == 1 and proj["checkpoint"] == pt
                 and (pt["revision"], pt["state_revision"], pt["activated_at_utc"], pt["budget_used"], pt["plan_hash"]) == (7, 6, r6_pair[0]["activated_at_utc"], USED, S.raw_utf8_sha256(R7_PLAN_LINE))
                 and event["prev_event_hash"] == r6_pair[0]["event_hash"] and proj["command_id"] == "i7" and world.state("fence.json")["dispatch_locked"] is False, "mcr_r7_chain")
        self.chk([(a["role"], a["object_id"]) for a in event["anchors"]] == [("decision", str(ids["decision"])), ("approval", "8138564963"), ("dossier", "8138565428")], "mcr_r7_anchors")
        writes = len(ch.writes())
        self.chk(world.run("w2", transition=r7_tr) == ("IDLE", False) and len(ch.writes()) == writes, "mcr_r7_idempotent")
        self.chk(readers[4].readback(r7_pair) == (True, "ok") and readers[4].readback(r6_pair)[0] is False
                 and all(r.readback(r7_pair)[0] is False for r in readers[:4])
                 and all(world.run("w3", transition=tr) == ("HOLD", False) for tr in (r6_tr, r5_tr, r4_tr, r3_tr)) and len(ch.writes()) == writes, "mcr_r7_no_replay")
        for lease in (["wp2004-r1-g1-codex", 1], ["wp2008-r1-g1-claude", 1], ["wp2031-r2-g2-claude", 2], ["wp2032-r3-g2-codex", 2],
                      ["wp2031-r3-g3-google_antigravity", 3], ["wp2031-r3-g4-google_antigravity", 4], ["wp2032-r3-g3-codex", 3]):
            self.chk(readers[4].readback(r7_pair, lease=lease)[0] is False, "mcr_r7_voided_lease", str(lease))
        for lease in (["wp2032-r3-g4-codex", 4], ["wp2068-r1-g5-google_antigravity", 5], ["wp2034-r3-g2", 2]):
            self.chk(readers[4].readback(r7_pair, lease=lease) == (True, "ok"), "mcr_r7_retained_and_new_lease", str(lease))
        self.doCleanups()
        controls = ("skip", "r8", "r4_dossier", "r5_decision", "r6_decision", "r6_event", "approval", "dossier",
                    "use_approval", "use_dossier", "no_approval", "replay_r6", "bad_e5", "expired", "artifact", "perm", "bac", "bac_r6", "cancel", "drift", "world")
        for change in controls:
            if change == "skip":
                w, r6, _, _, _, _ = self.mcr_r6_world()
                with mock.patch.dict(S.R7_TRANSITIONS, {(REPO, "gh-77"): S.R7_TRANSITIONS[(REPO, "gh-2009")]}):
                    self.chk(w.run(transition={**r6, "payload": r7_payload()}) == ("HOLD", False) and len(w.channel.objects("state_event")) == 4, "mcr_r7_skip_r6")
                self.doCleanups()
                continue
            w, tr, r6, _, _, _, d = self.mcr_r7_world()
            if change == "r8": tr = {**tr, "payload": {**r7_payload(), "plan_line": R7_PLAN_LINE.replace('"mcr-2009-005"', '"mcr-2009-006"', 1)}}
            elif change in ("r4_dossier", "r5_decision", "r6_decision", "r6_event", "approval", "dossier"):
                w.channel.get(d[change])["body"] += "x"
            elif change in ("use_approval", "use_dossier"): tr = {**tr, "decision_url": w.channel.get(d[change[4:]])["html_url"]}
            elif change == "no_approval": tr = d["decide"]("i8", approved_block="")[1]
            elif change == "replay_r6": tr = {**tr, "decision_url": r6["decision_url"]}
            elif change == "bad_e5": tr = d["decide"]("i8", payload_sha256="0" * 64)[1]
            elif change == "expired": tr = d["decide"]("i8", expires_at_utc=NOW)[1]
            elif change == "artifact": tr = d["decide"]("i8", code_tree_sha="f" * 40)[1]
            elif change == "perm": w.channel.permissions[OWNER] = (200, "read")
            elif change == "bac": w.channel.add(f"bac: {tr['decision_url']}")
            elif change == "bac_r6": w.channel.add(f"bac: {r6['decision_url']}")
            elif change == "cancel": w.channel.add(f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```")
            elif change == "world": tr["verify_world"] = lambda *args: "G3 lệch"
            elif change == "drift":
                item, obj = w.channel.get(d["projection"]), w.channel.objects("state_projection")[0]
                pt = {**obj["checkpoint"], "state_revision": 99}
                item["body"] = S.render_marker("state_projection", {**obj, "checkpoint": pt, "state_hash": S.canonical_sha256(pt)})
            before = list(w.channel.writes())
            self.chk(w.run(transition=tr) == ("HOLD", False) and w.channel.writes() == before, f"mcr_r7_{change}")
            self.doCleanups()
        w, tr, _, _, _, _, d = self.mcr_r7_world()
        off_issue = {oid: w.channel.get(oid) for oid in (8138564963, 8138565428)}
        for item in off_issue.values(): w.channel.comments.remove(item)
        orig_send = w.transport._send
        def send(method, path, payload=None, fence_epoch=None):
            if method == "GET":
                for oid, item in off_issue.items():
                    if path == f"repos/{REPO}/issues/comments/{oid}": return 200, item
            return orig_send(method, path, payload, fence_epoch)
        with mock.patch.object(w.transport, "_send", send):
            self.chk(w.run(transition=tr) == ("INSTALLED", False) and w.worker("doc", transition=tr).readback(self.pair(w)) == (True, "ok"), "mcr_r7_off_issue_fact")
            off_issue.pop(8138564963)
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False and w.run("w2", transition=tr) == ("PAUSED", False), "mcr_r7_off_issue_404")
        self.doCleanups()
        for role in ("r5_decision", "r6_decision", "approval", "dossier"):
            w, tr, _, _, _, _, d = self.mcr_r7_world()
            self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r7_tamper_setup", role)
            w.channel.get(d[role])["body"] += " "
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r7_tamper_readback", role)
            self.chk(w.run("w2", transition=tr) == ("PAUSED", False) and w.channel.objects("state_projection")[0]["checkpoint"]["revision"] == 7
                     and w.state("fence.json")["writes_closed"], "mcr_r7_tamper_f06", role)
            self.doCleanups()
    def test_MCR_r7_crash_recovery_and_pins(self):
        world, r7_tr, r6_tr, _, _, _, ids = self.mcr_r7_world()
        r6_pair, reader = self.pair(world), world.worker("doc", transition=r7_tr)
        world.crash("after_response_before_projection", transition=r7_tr)
        self.chk(reader.readback(self.pair(world))[0] is False and reader.readback(r6_pair)[0] is False, "mcr_r7_inflight")
        self.chk(world.run("w2", transition=r6_tr) == ("HOLD", False) and world.run("w2", transition=ids["decide"]("i9")[1]) == ("HOLD", False), "mcr_r7_recover_wrong_tr")
        self.chk(world.run("w2", transition=r7_tr) == ("RECOVERED", False) and len(world.channel.objects("state_event")) == 6
                 and len(world.channel.objects("state_projection")) == 1, "mcr_r7_recover_ok")
        self.chk(reader.readback(self.pair(world)) == (True, "ok") and world.run("w3", transition=r7_tr) == ("IDLE", False), "mcr_r7_recover_settled")
        self.doCleanups()
        for role in ("r5_decision", "dossier"):
            world, r7_tr, _, _, _, _, ids = self.mcr_r7_world()
            world.crash("after_response_before_projection", transition=r7_tr)
            world.channel.get(ids[role])["body"] += " sửa"
            if role == "r5_decision":
                before = list(world.channel.writes())
                self.chk(world.run("w2", transition=r7_tr) == ("HOLD", False) and world.channel.writes() == before
                         and world.worker("doc", transition=r7_tr).readback(self.pair(world))[0] is False, "mcr_r7_recover_tamper", role)
                self.chk(world.run("w3", transition=r7_tr) == ("HOLD", False) and world.channel.writes() == before
                         and world.channel.counts() == (6, 0, 0), "mcr_r7_recover_hold", role)
            else:
                self.chk(world.run("w2", transition=r7_tr)[0] == "RECOVERED" and world.worker("doc", transition=r7_tr).readback(self.pair(world))[0] is False, "mcr_r7_recover_tamper", role)
                self.chk(world.run("w3", transition=r7_tr) == ("PAUSED", False) and world.channel.counts() == (6, 1, 1), "mcr_r7_recover_f06", role)
            self.doCleanups()
        world, r7_tr, _, _, _, _, _ = self.mcr_r7_world()
        world.crash("after_dispatched_before_append", transition=r7_tr)
        self.chk(world.run("w2", transition=r7_tr) == ("AMBIGUOUS", False) and len(world.channel.objects("state_event")) == 5
                 and world.worker("doc", transition=r7_tr).readback(self.pair(world))[0] is False, "mcr_r7_ambiguous")
        self.doCleanups()
        def swap_projection(ch, old_id, replace):
            item = ch.get(old_id)
            ch.comments.remove(item)
            if replace: ch.add(item["body"], oid=max(c["id"] for c in ch.comments if c["id"] < 100000) + 100)
        for kind in ("bac", "delete", "body", "perm"):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, _, d = self.mcr_r7_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r7_r2_setup", f"{kind}:{stage}")
                pair = self.pair(w)
                if kind == "bac": w.channel.add(f"bac: {d['r2_decision_url']}")
                elif kind == "delete": w.channel.comments.remove(w.channel.get(d["r2_decision"]))
                elif kind == "body": w.channel.get(d["r2_decision"])["body"] += " "
                elif kind == "perm": w.channel.permissions[OWNER] = (200, "read")
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r7_r2_hold", f"{kind}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r7_r2_readback", f"{kind}:{stage}")
                self.doCleanups()
        for replace in (False, True):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, _, d = self.mcr_r7_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r7_proj_setup", f"{replace}:{stage}")
                pair = self.pair(w)
                swap_projection(w.channel, d["projection"], replace)
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r7_proj_hold", f"{replace}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r7_proj_readback", f"{replace}:{stage}")
                self.doCleanups()
        w, tr, _, _, _, _, d = self.mcr_r7_world()
        hook = lambda boundary: swap_projection(w.channel, d["projection"], True) if boundary == "after_projection_before_readback" else None
        self.chk(w.run(transition=tr, test_hook=hook) == ("AMBIGUOUS", False)
                 and w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r7_proj_swapped_after_patch")
        self.doCleanups()
    # --- MCR-2009-006: chuyển tiếp R7 -> R8 trên chuỗi bất biến R2 -> R3 -> R4 -> R5 -> R6 -> R7 -> R8 ---
    def mcr_r8_world(self, tweak=None, **changes):
        world, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr, r7_ids = self.mcr_r7_world()
        S, ch = self.m.schema, world.channel
        self.chk(world.run(transition=r7_tr) == ("INSTALLED", False), "mcr_r8_setup_r7")
        r7_event_id = ch.comments[[i for i, item in enumerate(ch.comments) if '"event_type":"install"' in item["body"]][-1]]["id"]
        r7_proj_id, r7_dec_id = r7_ids["projection"], r7_ids["decision"]
        payload = r8_payload()
        if tweak: tweak(payload)
        for oid, body in ((8145451398, "#2009 duyệt kế hoạch R8"), (8145452105, "#2009 hồ sơ MCR R8")): ch.add(body, oid=oid)
        raw = lambda oid: S.raw_utf8_sha256(ch.get(oid)["body"])
        r8_found = {**S.R8_TRANSITIONS[(REPO, "gh-2009")], "r7_event": [r7_event_id, raw(r7_event_id)], "r7_projection": [r7_proj_id, raw(r7_proj_id)],
                    "r7_decision": [r7_dec_id, raw(r7_dec_id)], "r2_decision": [r7_ids["r2_decision"], raw(r7_ids["r2_decision"])],
                    "sources": {"approval": [8145451398, raw(8145451398)], "dossier": [8145452105, raw(8145452105)]}}
        for patcher in (mock.patch.dict(S.R8_TRANSITIONS, {(REPO, "gh-77"): r8_found}), mock.patch.dict(S.MCR_LITERAL_IDS, {"mcr-2009-006": (REPO, "gh-77", 7)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        def decide(command_id="i8", approved_block=None, **over):
            record = {"schema": "mcr_install.v1", "repo": REPO, "mission_id": "gh-77", **{key: r8_found[key] for key in S.TRANSITION_KEYS}, "command_id": command_id,
                      "payload_sha256": S.canonical_sha256(payload), "master_sha": "c" * 40, "code_commit_sha": "c" * 40, "code_tree_sha": "d" * 40,
                      "expires_at_utc": L2.CLOSE, "decision": "approved", **over}
            mcr = approved_block if approved_block is not None else f"schema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-2009-006\nsupersedes_revision: 7\ndecision: approved"
            yaml = "\n".join(f"{key}: {value}" for key, value in record.items())
            head = f"Duyệt E4/E5 R8 install\n```yaml\n{mcr}\n```\n" if mcr else "Duyệt E4/E5 R8 install\n"
            decision = ch.add(f"{head}```yaml\n{yaml}\n```")
            return decision, {"decision_url": ch.get(decision)["html_url"], "payload": payload, "verify_world": lambda *args: None, "identity": ("c" * 40, "d" * 40)}
        decision, transition = decide(**changes)
        return world, transition, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr, {**r7_ids, "decision": decision, "r7_event": r7_event_id, "r7_decision": r7_dec_id,
                                                                     "approval": 8145451398, "dossier": 8145452105, "decide": decide}
    def test_MCR_r8_real_pins(self):
        S = self.m.schema
        found, payload = S.R8_TRANSITIONS[(REPO, "gh-2009")], r8_payload()
        self.chk(S.raw_utf8_sha256(R8_PLAN_LINE) == found["to_plan_hash"] and S.check_install_payload(payload, found) == payload, "mcr_r8_plan")
        self.chk([(s["packet_id"], s["revision"], s["generation"], s["depends_on"], s["spec_sha256"][:8]) for s in payload["seeds"]] == R8_FACTS, "mcr_r8_seeds")
        self.chk(payload["eligible"] == ["wp2032", "wp2068"] and payload["cancelled"] == ["wp2004", "wp2008", "wp2031", "wp2034"]
                 and payload["invalidated_leases"] == [] and found["leases"] == [] and found["lease_heads"] == {}, "mcr_r8_scope")
        self.chk(found["r7_event"] == [8139093055, "2f9838129096a120cf921d885df6da002f4df39bc94f07ff932c1982961fd596"]
                 and found["r7_projection"] == [8113489289, "6be8c781d5bc3cc8adcbe316e9b1f8f2a8cd52c697009308b74ee13fc9ba3f3b"]
                 and found["r7_decision"] == [8139088634, "15c8671c7c4702b657c2d025123e5ddd218c4b4e811883b67852ffcc26b561c7"]
                 and found["r2_decision"] == [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"]
                 and found["sources"] == {"approval": [8145451398, "fa450acbf9f1f89e44fdc4be33833b8d92a8ed4bebf23b1f0545ff5c4a41c616"],
                                          "dossier": [8145452105, "e09dc0d15ef439e9552ed7efff94cb94b84d8ba3b229be0f1a44a590733ada62"]}, "mcr_r8_sources")
        self.chk([step["change_request_id"] for step in S.transition_chain(REPO, "gh-2009")] == ["mcr-2009-001", "mcr-2009-002", "mcr-2009-003", "mcr-2009-004", "mcr-2009-005", "mcr-2009-006", "mcr-2009-007"], "mcr_r8_chain_len")
        bad = [lambda p: p["seeds"][0].update(generation=6), lambda p: p["seeds"][1].update(generation=3), lambda p: p["seeds"][2].update(generation=2),
               lambda p: p["seeds"][3].update(generation=2), lambda p: p["seeds"][4].update(generation=3), lambda p: p["seeds"][2].update(depends_on=[]),
               lambda p: p["seeds"][6].update(depends_on=["wp2034"]), lambda p: p["seeds"][3].update(spec_sha256="f" * 64),
               lambda p: p["seeds"][2].update(spec_ref="refs/heads/ops/wp2033-p5a2-spec-r2-mcr1"),
               lambda p: p["invalidated_leases"].append({"lease_id": "wp2032-r3-g3-codex", "packet_id": "wp2032", "generation": 3}),
               lambda p: p["invalidated_leases"].append({"lease_id": "wp2034-r3-g2-codex", "packet_id": "wp2034", "generation": 2}),
               lambda p: p.update(eligible=["wp2032"]), lambda p: p.update(cancelled=["wp2004", "wp2008", "wp2031"]), lambda p: p.update(plan_line=R7_PLAN_LINE)]
        for change in bad:
            p = r8_payload()
            change(p)
            self.refuses(S.SchemaError, lambda: S.check_install_payload(p, found), "mcr_r8_closure")
    def test_MCR_r8_git_world_and_literal_id(self):
        S, found, payload = self.m.schema, self.m.schema.R8_TRANSITIONS[(REPO, "gh-2009")], r8_payload()
        for seed in payload["seeds"]: seed["spec_sha256"] = sha256(b"spec").hexdigest()
        def world(heads=None, blob=0, listing=0):
            # Không có lease ref trong R8; chỉ kiểm master và bảy đặc tả trên một snapshot origin.
            refs = {"refs/heads/master": "c" * 40, **{s["spec_ref"]: s["spec_commit"] for s in payload["seeds"]}, **(heads or {})}
            calls = []
            def run(command, **options):
                calls.append(command[3])
                if command[3] == "ls-remote": return types.SimpleNamespace(returncode=listing, stdout="\n".join(f"{v}\t{k}" for k, v in refs.items()).encode())
                return types.SimpleNamespace(returncode=blob, stdout=b"spec")
            return self.m.cli.git_world(payload, {"master_sha": "c" * 40}, found, run), calls.count("ls-remote")
        self.chk(world() == (None, 1), "mcr_r8_git_ok_without_lease_refs")
        for bad in ({"heads": {"refs/heads/master": "0" * 40}}, {"heads": {payload["seeds"][2]["spec_ref"]: "0" * 40}},
                    {"heads": {payload["seeds"][3]["spec_ref"]: "0" * 40}}, {"blob": 128}, {"listing": 128}):
            self.chk(world(**bad)[0] is not None, "mcr_r8_git_refuse", str(bad))
        url = f"https://github.com/{REPO}/issues/2009#issuecomment-1"
        def verdict(cid, repo=REPO, mission="gh-2009", rev=7):
            body = f"```yaml\nschema: mcr_approved.v1\nrepo: {repo}\nmission_id: {mission}\nchange_request_id: {cid}\nsupersedes_revision: {rev}\ndecision: approved\n```"
            try: S.scan_revocations([{"id": 1, "body": body, "created_at": NOW, "updated_at": NOW, "user": {"login": OWNER, "type": "User"}}], url, REPO, mission, 7)
            except S.Reject as exc: return exc.code
            except S.Hold: return "hold"
        self.chk(verdict("mcr-2009-006") == "revoked", "mcr_r8_literal_ok")
        for cid, extra in (("mcr-2009-007", {}), ("mcr-2009-006", {"rev": 6}), ("mcr-2009-006", {"mission": "gh-2010"}), ("mcr-2009-006", {"repo": "khac/repo"})):
            self.chk(verdict(cid, **extra) == "hold", "mcr_r8_literal_closed", f"{cid} {extra}")
    def test_MCR_r8_install_and_refusals(self):
        world, r8_tr, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr, ids = self.mcr_r8_world()
        ch, S = world.channel, self.m.schema
        r7_pair = self.pair(world)
        readers = [world.worker(f"doc{n}", transition=tr) for n, tr in ((3, r3_tr), (4, r4_tr), (5, r5_tr), (6, r6_tr), (7, r7_tr), (8, r8_tr))]
        self.chk(readers[4].readback(r7_pair) == (True, "ok") and readers[5].readback(r7_pair)[0] is False, "mcr_r8_before_readback")
        worker = world.worker(transition=r8_tr)
        self.chk(worker.run() == ("INSTALLED", False) and worker.lease_readback == (True, "ok"), "mcr_r8_install", f"{worker.lease_readback} {worker.observations}")
        r8_pair = self.pair(world)
        event, proj = r8_pair
        pt = event["checkpoint"]
        self.chk(len(ch.objects("state_event")) == 7 and len(ch.objects("state_projection")) == 1 and proj["checkpoint"] == pt
                 and (pt["revision"], pt["state_revision"], pt["activated_at_utc"], pt["budget_used"], pt["plan_hash"]) == (8, 7, r7_pair[0]["activated_at_utc"], USED, S.raw_utf8_sha256(R8_PLAN_LINE))
                 and event["prev_event_hash"] == r7_pair[0]["event_hash"] and proj["command_id"] == "i8" and world.state("fence.json")["dispatch_locked"] is False, "mcr_r8_chain")
        self.chk([(a["role"], a["object_id"]) for a in event["anchors"]] == [("decision", str(ids["decision"])), ("approval", "8145451398"), ("dossier", "8145452105")], "mcr_r8_anchors")
        writes = len(ch.writes())
        self.chk(world.run("w2", transition=r8_tr) == ("IDLE", False) and len(ch.writes()) == writes, "mcr_r8_idempotent")
        self.chk(readers[5].readback(r8_pair) == (True, "ok") and readers[5].readback(r7_pair)[0] is False
                 and all(r.readback(r8_pair)[0] is False for r in readers[:5])
                 and all(world.run("w3", transition=tr) == ("HOLD", False) for tr in (r7_tr, r6_tr, r5_tr, r4_tr, r3_tr)) and len(ch.writes()) == writes, "mcr_r8_no_replay")
        for lease in (["wp2004-r1-g1-codex", 1], ["wp2008-r1-g1-claude", 1], ["wp2031-r2-g2-claude", 2], ["wp2032-r3-g2-codex", 2],
                      ["wp2031-r3-g3-google_antigravity", 3], ["wp2031-r3-g4-google_antigravity", 4], ["wp2032-r3-g3-codex", 3]):
            self.chk(readers[5].readback(r8_pair, lease=lease)[0] is False, "mcr_r8_voided_lease", str(lease))
        for lease in (["wp2068-r1-g5-google_antigravity", 5], ["wp2032-r3-g4-codex", 4], ["wp2033-r3-g3-google_antigravity", 3], ["wp2098-r2-g1-codex", 1], ["wp2035-r2-g2", 2]):
            self.chk(readers[5].readback(r8_pair, lease=lease) == (True, "ok"), "mcr_r8_retained_and_new_lease", str(lease))
        self.doCleanups()
        controls = ("skip", "r9", "r5_decision", "r6_decision", "r7_decision", "r7_event", "approval", "dossier",
                    "use_approval", "use_dossier", "no_approval", "replay_r7", "bad_e5", "expired", "artifact", "perm", "bac", "bac_r7", "cancel", "drift", "world")
        for change in controls:
            if change == "skip":
                w, r7, _, _, _, _, _ = self.mcr_r7_world()
                with mock.patch.dict(S.R8_TRANSITIONS, {(REPO, "gh-77"): S.R8_TRANSITIONS[(REPO, "gh-2009")]}):
                    self.chk(w.run(transition={**r7, "payload": r8_payload()}) == ("HOLD", False) and len(w.channel.objects("state_event")) == 5, "mcr_r8_skip_r7")
                self.doCleanups()
                continue
            w, tr, r7, _, _, _, _, d = self.mcr_r8_world()
            if change == "r9": tr = {**tr, "payload": {**r8_payload(), "plan_line": R8_PLAN_LINE.replace('"mcr-2009-006"', '"mcr-2009-007"', 1)}}
            elif change in ("r5_decision", "r6_decision", "r7_decision", "r7_event", "approval", "dossier"):
                w.channel.get(d[change])["body"] += "x"
            elif change in ("use_approval", "use_dossier"): tr = {**tr, "decision_url": w.channel.get(d[change[4:]])["html_url"]}
            elif change == "no_approval": tr = d["decide"]("i9", approved_block="")[1]
            elif change == "replay_r7": tr = {**tr, "decision_url": r7["decision_url"]}
            elif change == "bad_e5": tr = d["decide"]("i9", payload_sha256="0" * 64)[1]
            elif change == "expired": tr = d["decide"]("i9", expires_at_utc=NOW)[1]
            elif change == "artifact": tr = d["decide"]("i9", code_tree_sha="f" * 40)[1]
            elif change == "perm": w.channel.permissions[OWNER] = (200, "read")
            elif change == "bac": w.channel.add(f"bac: {tr['decision_url']}")
            elif change == "bac_r7": w.channel.add(f"bac: {r7['decision_url']}")
            elif change == "cancel": w.channel.add(f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```")
            elif change == "world": tr["verify_world"] = lambda *args: "spec lệch"
            elif change == "drift":
                item, obj = w.channel.get(d["projection"]), w.channel.objects("state_projection")[0]
                pt = {**obj["checkpoint"], "state_revision": 99}
                item["body"] = S.render_marker("state_projection", {**obj, "checkpoint": pt, "state_hash": S.canonical_sha256(pt)})
            before = list(w.channel.writes())
            self.chk(w.run(transition=tr) == ("HOLD", False) and w.channel.writes() == before, f"mcr_r8_{change}")
            self.doCleanups()
        w, tr, _, _, _, _, _, d = self.mcr_r8_world()
        off_issue = {oid: w.channel.get(oid) for oid in (8145451398, 8145452105)}
        for item in off_issue.values(): w.channel.comments.remove(item)
        orig_send = w.transport._send
        def send(method, path, payload=None, fence_epoch=None):
            if method == "GET":
                for oid, item in off_issue.items():
                    if path == f"repos/{REPO}/issues/comments/{oid}": return 200, item
            return orig_send(method, path, payload, fence_epoch)
        with mock.patch.object(w.transport, "_send", send):
            self.chk(w.run(transition=tr) == ("INSTALLED", False) and w.worker("doc", transition=tr).readback(self.pair(w)) == (True, "ok"), "mcr_r8_off_issue_fact")
            off_issue.pop(8145451398)
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False and w.run("w2", transition=tr) == ("PAUSED", False), "mcr_r8_off_issue_404")
        self.doCleanups()
        for role in ("r6_decision", "r7_decision", "approval", "dossier"):
            w, tr, _, _, _, _, _, d = self.mcr_r8_world()
            self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r8_tamper_setup", role)
            w.channel.get(d[role])["body"] += " "
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r8_tamper_readback", role)
            self.chk(w.run("w2", transition=tr) == ("PAUSED", False) and w.channel.objects("state_projection")[0]["checkpoint"]["revision"] == 8
                     and w.state("fence.json")["writes_closed"], "mcr_r8_tamper_f06", role)
            self.doCleanups()
    def test_MCR_r8_crash_recovery_and_pins(self):
        world, r8_tr, r7_tr, _, _, _, _, ids = self.mcr_r8_world()
        r7_pair, reader = self.pair(world), world.worker("doc", transition=r8_tr)
        world.crash("after_response_before_projection", transition=r8_tr)
        self.chk(reader.readback(self.pair(world))[0] is False and reader.readback(r7_pair)[0] is False, "mcr_r8_inflight")
        self.chk(world.run("w2", transition=r7_tr) == ("HOLD", False) and world.run("w2", transition=ids["decide"]("i9")[1]) == ("HOLD", False), "mcr_r8_recover_wrong_tr")
        self.chk(world.run("w2", transition=r8_tr) == ("RECOVERED", False) and len(world.channel.objects("state_event")) == 7
                 and len(world.channel.objects("state_projection")) == 1, "mcr_r8_recover_ok")
        self.chk(reader.readback(self.pair(world)) == (True, "ok") and world.run("w3", transition=r8_tr) == ("IDLE", False), "mcr_r8_recover_settled")
        self.doCleanups()
        for role in ("r6_decision", "dossier"):
            world, r8_tr, _, _, _, _, _, ids = self.mcr_r8_world()
            world.crash("after_response_before_projection", transition=r8_tr)
            world.channel.get(ids[role])["body"] += " sửa"
            if role == "r6_decision":
                before = list(world.channel.writes())
                self.chk(world.run("w2", transition=r8_tr) == ("HOLD", False) and world.channel.writes() == before
                         and world.worker("doc", transition=r8_tr).readback(self.pair(world))[0] is False, "mcr_r8_recover_tamper", role)
                self.chk(world.run("w3", transition=r8_tr) == ("HOLD", False) and world.channel.writes() == before
                         and world.channel.counts() == (7, 0, 0), "mcr_r8_recover_hold", role)
            else:
                self.chk(world.run("w2", transition=r8_tr)[0] == "RECOVERED" and world.worker("doc", transition=r8_tr).readback(self.pair(world))[0] is False, "mcr_r8_recover_tamper", role)
                self.chk(world.run("w3", transition=r8_tr) == ("PAUSED", False) and world.channel.counts() == (7, 1, 1), "mcr_r8_recover_f06", role)
            self.doCleanups()
        world, r8_tr, _, _, _, _, _, _ = self.mcr_r8_world()
        world.crash("after_dispatched_before_append", transition=r8_tr)
        self.chk(world.run("w2", transition=r8_tr) == ("AMBIGUOUS", False) and len(world.channel.objects("state_event")) == 6
                 and world.worker("doc", transition=r8_tr).readback(self.pair(world))[0] is False, "mcr_r8_ambiguous")
        self.doCleanups()
        def swap_projection(ch, old_id, replace):
            item = ch.get(old_id)
            ch.comments.remove(item)
            if replace: ch.add(item["body"], oid=max(c["id"] for c in ch.comments if c["id"] < 100000) + 100)
        for kind in ("bac", "delete", "body", "perm"):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, _, _, d = self.mcr_r8_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r8_r2_setup", f"{kind}:{stage}")
                pair = self.pair(w)
                if kind == "bac": w.channel.add(f"bac: {d['r2_decision_url']}")
                elif kind == "delete": w.channel.comments.remove(w.channel.get(d["r2_decision"]))
                elif kind == "body": w.channel.get(d["r2_decision"])["body"] += " "
                elif kind == "perm": w.channel.permissions[OWNER] = (200, "read")
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r8_r2_hold", f"{kind}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r8_r2_readback", f"{kind}:{stage}")
                self.doCleanups()
        for replace in (False, True):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, _, _, d = self.mcr_r8_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r8_proj_setup", f"{replace}:{stage}")
                pair = self.pair(w)
                swap_projection(w.channel, d["projection"], replace)
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r8_proj_hold", f"{replace}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r8_proj_readback", f"{replace}:{stage}")
                self.doCleanups()
        w, tr, _, _, _, _, _, d = self.mcr_r8_world()
        hook = lambda boundary: swap_projection(w.channel, d["projection"], True) if boundary == "after_projection_before_readback" else None
        self.chk(w.run(transition=tr, test_hook=hook) == ("AMBIGUOUS", False)
                 and w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r8_proj_swapped_after_patch")
        self.doCleanups()
    # --- MCR-2009-007: chuyển tiếp R8 -> R9 trên chuỗi bất biến R2 -> R3 -> R4 -> R5 -> R6 -> R7 -> R8 -> R9 ---
    def mcr_r9_world(self, tweak=None, **changes):
        world, r8_tr, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr, r8_ids = self.mcr_r8_world()
        S, ch = self.m.schema, world.channel
        self.chk(world.run(transition=r8_tr) == ("INSTALLED", False), "mcr_r9_setup_r8")
        r8_event_id = ch.comments[[i for i, item in enumerate(ch.comments) if '"event_type":"install"' in item["body"]][-1]]["id"]
        r8_proj_id, r8_dec_id = r8_ids["projection"], r8_ids["decision"]
        payload = r9_payload()
        if tweak: tweak(payload)
        for oid, body in ((8150391310, "#2009 duyệt kế hoạch R9"), (8150391940, "#2009 hồ sơ MCR R9")): ch.add(body, oid=oid)
        raw = lambda oid: S.raw_utf8_sha256(ch.get(oid)["body"])
        r9_found = {**S.R9_TRANSITIONS[(REPO, "gh-2009")], "r8_event": [r8_event_id, raw(r8_event_id)], "r8_projection": [r8_proj_id, raw(r8_proj_id)],
                    "r8_decision": [r8_dec_id, raw(r8_dec_id)], "r2_decision": [r8_ids["r2_decision"], raw(r8_ids["r2_decision"])],
                    "sources": {"approval": [8150391310, raw(8150391310)], "dossier": [8150391940, raw(8150391940)]}}
        for patcher in (mock.patch.dict(S.R9_TRANSITIONS, {(REPO, "gh-77"): r9_found}), mock.patch.dict(S.MCR_LITERAL_IDS, {"mcr-2009-007": (REPO, "gh-77", 8)})):
            patcher.start()
            self.addCleanup(patcher.stop)
        def decide(command_id="i9", approved_block=None, **over):
            record = {"schema": "mcr_install.v1", "repo": REPO, "mission_id": "gh-77", **{key: r9_found[key] for key in S.TRANSITION_KEYS}, "command_id": command_id,
                      "payload_sha256": S.canonical_sha256(payload), "master_sha": "c" * 40, "code_commit_sha": "c" * 40, "code_tree_sha": "d" * 40,
                      "expires_at_utc": L2.CLOSE, "decision": "approved", **over}
            mcr = approved_block if approved_block is not None else f"schema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-2009-007\nsupersedes_revision: 8\ndecision: approved"
            yaml = "\n".join(f"{key}: {value}" for key, value in record.items())
            head = f"Duyệt E4/E5 R9 install\n```yaml\n{mcr}\n```\n" if mcr else "Duyệt E4/E5 R9 install\n"
            decision = ch.add(f"{head}```yaml\n{yaml}\n```")
            return decision, {"decision_url": ch.get(decision)["html_url"], "payload": payload, "verify_world": lambda *args: None, "identity": ("c" * 40, "d" * 40)}
        decision, transition = decide(**changes)
        return world, transition, r8_tr, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr, {**r8_ids, "decision": decision, "r8_event": r8_event_id, "r8_decision": r8_dec_id,
                                                                            "approval": 8150391310, "dossier": 8150391940, "decide": decide}
    def test_MCR_r9_real_pins(self):
        S = self.m.schema
        found, payload = S.R9_TRANSITIONS[(REPO, "gh-2009")], r9_payload()
        self.chk(S.raw_utf8_sha256(R9_PLAN_LINE) == found["to_plan_hash"] and S.check_install_payload(payload, found) == payload, "mcr_r9_plan")
        self.chk([(s["packet_id"], s["revision"], s["generation"], s["depends_on"], s["spec_sha256"][:8]) for s in payload["seeds"]] == R9_FACTS, "mcr_r9_seeds")
        self.chk(payload["eligible"] == ["wp2032", "wp2068"] and payload["cancelled"] == ["wp2004", "wp2008", "wp2031", "wp2033", "wp2034"]
                 and payload["invalidated_leases"] == [] and found["leases"] == [] and found["lease_heads"] == {}, "mcr_r9_scope")
        self.chk(found["r8_event"] == [8147937991, "e6025372314ac667a125e3b0d535d51919764af61e7271834de448363e29e0f9"]
                 and found["r8_projection"] == [8113489289, "e79932a66f436547ba86453811c5fe5c673025a96890d11c8c846335e6406121"]
                 and found["r8_decision"] == [8147928445, "4831e1736d9411b063a6c96f89494305cdb52e5eea4e0ad413c399e154796d14"]
                 and found["r2_decision"] == [8113469181, "ee9cd8a1b2ba4e306f133f94ce7ecab14ece45c6713a375879087e673417e71b"]
                 and found["sources"] == {"approval": [8150391310, "e9d671985031fcac191f21a234980ee48097248b97c3adb1c590786d8f256131"],
                                          "dossier": [8150391940, "1c65ae98a4eb922da77f25107d080e332495318970e0c54cb6106464e1784b01"]}, "mcr_r9_sources")
        self.chk([step["change_request_id"] for step in S.transition_chain(REPO, "gh-2009")] == ["mcr-2009-001", "mcr-2009-002", "mcr-2009-003", "mcr-2009-004", "mcr-2009-005", "mcr-2009-006", "mcr-2009-007"], "mcr_r9_chain_len")
        bad = [lambda p: p["seeds"][0].update(generation=6), lambda p: p["seeds"][1].update(generation=3), lambda p: p["seeds"][2].update(generation=2),
               lambda p: p["seeds"][3].update(generation=2), lambda p: p["seeds"][4].update(generation=3), lambda p: p["seeds"][2].update(depends_on=[]),
               lambda p: p["seeds"][4].update(depends_on=["wp2033"]), lambda p: p["seeds"][2].update(spec_sha256="f" * 64),
               lambda p: p["seeds"][2].update(spec_ref="refs/heads/ops/wp2033-p5a2-spec-r3-mcr6"),
               lambda p: p["invalidated_leases"].append({"lease_id": "wp2033-r3-g3-google_antigravity", "packet_id": "wp2033", "generation": 3}),
               lambda p: p["invalidated_leases"].append({"lease_id": "wp2032-r3-g4-codex", "packet_id": "wp2032", "generation": 4}),
               lambda p: p.update(eligible=["wp2032"]), lambda p: p.update(cancelled=["wp2004", "wp2008", "wp2031", "wp2034"]), lambda p: p.update(plan_line=R8_PLAN_LINE)]
        for change in bad:
            p = r9_payload()
            change(p)
            self.refuses(S.SchemaError, lambda: S.check_install_payload(p, found), "mcr_r9_closure")
    def test_MCR_r9_git_world_and_literal_id(self):
        S, found, payload = self.m.schema, self.m.schema.R9_TRANSITIONS[(REPO, "gh-2009")], r9_payload()
        for seed in payload["seeds"]: seed["spec_sha256"] = sha256(b"spec").hexdigest()
        def world(heads=None, blob=0, listing=0):
            # Không có lease ref trong R9; chỉ kiểm master và bảy đặc tả trên một snapshot origin.
            refs = {"refs/heads/master": "c" * 40, **{s["spec_ref"]: s["spec_commit"] for s in payload["seeds"]}, **(heads or {})}
            calls = []
            def run(command, **options):
                calls.append(command[3])
                if command[3] == "ls-remote": return types.SimpleNamespace(returncode=listing, stdout="\n".join(f"{v}\t{k}" for k, v in refs.items()).encode())
                return types.SimpleNamespace(returncode=blob, stdout=b"spec")
            return self.m.cli.git_world(payload, {"master_sha": "c" * 40}, found, run), calls.count("ls-remote")
        self.chk(world() == (None, 1), "mcr_r9_git_ok_without_lease_refs")
        for bad in ({"heads": {"refs/heads/master": "0" * 40}}, {"heads": {payload["seeds"][2]["spec_ref"]: "0" * 40}},
                    {"heads": {payload["seeds"][4]["spec_ref"]: "0" * 40}}, {"blob": 128}, {"listing": 128}):
            self.chk(world(**bad)[0] is not None, "mcr_r9_git_refuse", str(bad))
        url = f"https://github.com/{REPO}/issues/2009#issuecomment-1"
        def verdict(cid, repo=REPO, mission="gh-2009", rev=8):
            body = f"```yaml\nschema: mcr_approved.v1\nrepo: {repo}\nmission_id: {mission}\nchange_request_id: {cid}\nsupersedes_revision: {rev}\ndecision: approved\n```"
            try: S.scan_revocations([{"id": 1, "body": body, "created_at": NOW, "updated_at": NOW, "user": {"login": OWNER, "type": "User"}}], url, REPO, mission, 8)
            except S.Reject as exc: return exc.code
            except S.Hold: return "hold"
        self.chk(verdict("mcr-2009-007") == "revoked", "mcr_r9_literal_ok")
        for cid, extra in (("mcr-2009-008", {}), ("mcr-2009-007", {"rev": 7}), ("mcr-2009-007", {"mission": "gh-2010"}), ("mcr-2009-007", {"repo": "khac/repo"})):
            self.chk(verdict(cid, **extra) == "hold", "mcr_r9_literal_closed", f"{cid} {extra}")
    def test_MCR_r9_install_and_refusals(self):
        world, r9_tr, r8_tr, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr, ids = self.mcr_r9_world()
        ch, S = world.channel, self.m.schema
        r8_pair = self.pair(world)
        readers = [world.worker(f"doc{n}", transition=tr) for n, tr in ((3, r3_tr), (4, r4_tr), (5, r5_tr), (6, r6_tr), (7, r7_tr), (8, r8_tr), (9, r9_tr))]
        self.chk(readers[5].readback(r8_pair) == (True, "ok") and readers[6].readback(r8_pair)[0] is False, "mcr_r9_before_readback")
        worker = world.worker(transition=r9_tr)
        self.chk(worker.run() == ("INSTALLED", False) and worker.lease_readback == (True, "ok"), "mcr_r9_install", f"{worker.lease_readback} {worker.observations}")
        r9_pair = self.pair(world)
        event, proj = r9_pair
        pt = event["checkpoint"]
        self.chk(len(ch.objects("state_event")) == 8 and len(ch.objects("state_projection")) == 1 and proj["checkpoint"] == pt
                 and (pt["revision"], pt["state_revision"], pt["activated_at_utc"], pt["budget_used"], pt["plan_hash"]) == (9, 8, r8_pair[0]["activated_at_utc"], USED, S.raw_utf8_sha256(R9_PLAN_LINE))
                 and event["prev_event_hash"] == r8_pair[0]["event_hash"] and proj["command_id"] == "i9" and world.state("fence.json")["dispatch_locked"] is False, "mcr_r9_chain")
        self.chk([(a["role"], a["object_id"]) for a in event["anchors"]] == [("decision", str(ids["decision"])), ("approval", "8150391310"), ("dossier", "8150391940")], "mcr_r9_anchors")
        writes = len(ch.writes())
        self.chk(world.run("w2", transition=r9_tr) == ("IDLE", False) and len(ch.writes()) == writes, "mcr_r9_idempotent")
        self.chk(readers[6].readback(r9_pair) == (True, "ok") and readers[6].readback(r8_pair)[0] is False
                 and all(r.readback(r9_pair)[0] is False for r in readers[:6])
                 and all(world.run("w3", transition=tr) == ("HOLD", False) for tr in (r8_tr, r7_tr, r6_tr, r5_tr, r4_tr, r3_tr)) and len(ch.writes()) == writes, "mcr_r9_no_replay")
        for lease in (["wp2004-r1-g1-codex", 1], ["wp2008-r1-g1-claude", 1], ["wp2031-r2-g2-claude", 2], ["wp2032-r3-g2-codex", 2],
                      ["wp2031-r3-g3-google_antigravity", 3], ["wp2031-r3-g4-google_antigravity", 4], ["wp2032-r3-g3-codex", 3]):
            self.chk(readers[6].readback(r9_pair, lease=lease)[0] is False, "mcr_r9_voided_lease", str(lease))
        for lease in (["wp2068-r1-g5-google_antigravity", 5], ["wp2032-r3-g4-codex", 4], ["wp2110-r1-g1-google_antigravity", 1], ["wp2098-r2-g1-codex", 1], ["wp2035-r2-g2", 2]):
            self.chk(readers[6].readback(r9_pair, lease=lease) == (True, "ok"), "mcr_r9_retained_and_new_lease", str(lease))
        self.doCleanups()
        controls = ("skip", "r10", "r6_decision", "r7_decision", "r8_decision", "r8_event", "approval", "dossier",
                    "use_approval", "use_dossier", "no_approval", "replay_r8", "bad_e5", "expired", "artifact", "perm", "bac", "bac_r8", "cancel", "drift", "world")
        for change in controls:
            if change == "skip":
                w, r8, _, _, _, _, _, _ = self.mcr_r8_world()
                with mock.patch.dict(S.R9_TRANSITIONS, {(REPO, "gh-77"): S.R9_TRANSITIONS[(REPO, "gh-2009")]}):
                    self.chk(w.run(transition={**r8, "payload": r9_payload()}) == ("HOLD", False) and len(w.channel.objects("state_event")) == 6, "mcr_r9_skip_r8")
                self.doCleanups()
                continue
            w, tr, r8, _, _, _, _, _, d = self.mcr_r9_world()
            if change == "r10": tr = {**tr, "payload": {**r9_payload(), "plan_line": R9_PLAN_LINE.replace('"mcr-2009-007"', '"mcr-2009-008"', 1)}}
            elif change in ("r6_decision", "r7_decision", "r8_decision", "r8_event", "approval", "dossier"):
                w.channel.get(d[change])["body"] += "x"
            elif change in ("use_approval", "use_dossier"): tr = {**tr, "decision_url": w.channel.get(d[change[4:]])["html_url"]}
            elif change == "no_approval": tr = d["decide"]("i10", approved_block="")[1]
            elif change == "replay_r8": tr = {**tr, "decision_url": r8["decision_url"]}
            elif change == "bad_e5": tr = d["decide"]("i10", payload_sha256="0" * 64)[1]
            elif change == "expired": tr = d["decide"]("i10", expires_at_utc=NOW)[1]
            elif change == "artifact": tr = d["decide"]("i10", code_tree_sha="f" * 40)[1]
            elif change == "perm": w.channel.permissions[OWNER] = (200, "read")
            elif change == "bac": w.channel.add(f"bac: {tr['decision_url']}")
            elif change == "bac_r8": w.channel.add(f"bac: {r8['decision_url']}")
            elif change == "cancel": w.channel.add(f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```")
            elif change == "world": tr["verify_world"] = lambda *args: "spec lệch"
            elif change == "drift":
                item, obj = w.channel.get(d["projection"]), w.channel.objects("state_projection")[0]
                pt = {**obj["checkpoint"], "state_revision": 99}
                item["body"] = S.render_marker("state_projection", {**obj, "checkpoint": pt, "state_hash": S.canonical_sha256(pt)})
            before = list(w.channel.writes())
            self.chk(w.run(transition=tr) == ("HOLD", False) and w.channel.writes() == before, f"mcr_r9_{change}")
            self.doCleanups()
        w, tr, _, _, _, _, _, _, d = self.mcr_r9_world()
        off_issue = {oid: w.channel.get(oid) for oid in (8150391310, 8150391940)}
        for item in off_issue.values(): w.channel.comments.remove(item)
        orig_send = w.transport._send
        def send(method, path, payload=None, fence_epoch=None):
            if method == "GET":
                for oid, item in off_issue.items():
                    if path == f"repos/{REPO}/issues/comments/{oid}": return 200, item
            return orig_send(method, path, payload, fence_epoch)
        with mock.patch.object(w.transport, "_send", send):
            self.chk(w.run(transition=tr) == ("INSTALLED", False) and w.worker("doc", transition=tr).readback(self.pair(w)) == (True, "ok"), "mcr_r9_off_issue_fact")
            off_issue.pop(8150391310)
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False and w.run("w2", transition=tr) == ("PAUSED", False), "mcr_r9_off_issue_404")
        self.doCleanups()
        for role in ("r7_decision", "r8_decision", "approval", "dossier"):
            w, tr, _, _, _, _, _, _, d = self.mcr_r9_world()
            self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r9_tamper_setup", role)
            w.channel.get(d[role])["body"] += " "
            self.chk(w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r9_tamper_readback", role)
            self.chk(w.run("w2", transition=tr) == ("PAUSED", False) and w.channel.objects("state_projection")[0]["checkpoint"]["revision"] == 9
                     and w.state("fence.json")["writes_closed"], "mcr_r9_tamper_f06", role)
            self.doCleanups()
    def test_MCR_r9_crash_recovery_and_pins(self):
        world, r9_tr, r8_tr, _, _, _, _, _, ids = self.mcr_r9_world()
        r8_pair, reader = self.pair(world), world.worker("doc", transition=r9_tr)
        world.crash("after_response_before_projection", transition=r9_tr)
        self.chk(reader.readback(self.pair(world))[0] is False and reader.readback(r8_pair)[0] is False, "mcr_r9_inflight")
        self.chk(world.run("w2", transition=r8_tr) == ("HOLD", False) and world.run("w2", transition=ids["decide"]("i10")[1]) == ("HOLD", False), "mcr_r9_recover_wrong_tr")
        self.chk(world.run("w2", transition=r9_tr) == ("RECOVERED", False) and len(world.channel.objects("state_event")) == 8
                 and len(world.channel.objects("state_projection")) == 1, "mcr_r9_recover_ok")
        self.chk(reader.readback(self.pair(world)) == (True, "ok") and world.run("w3", transition=r9_tr) == ("IDLE", False), "mcr_r9_recover_settled")
        self.doCleanups()
        for role in ("r7_decision", "dossier"):
            world, r9_tr, _, _, _, _, _, _, ids = self.mcr_r9_world()
            world.crash("after_response_before_projection", transition=r9_tr)
            world.channel.get(ids[role])["body"] += " sửa"
            if role == "r7_decision":
                before = list(world.channel.writes())
                self.chk(world.run("w2", transition=r9_tr) == ("HOLD", False) and world.channel.writes() == before
                         and world.worker("doc", transition=r9_tr).readback(self.pair(world))[0] is False, "mcr_r9_recover_tamper", role)
                self.chk(world.run("w3", transition=r9_tr) == ("HOLD", False) and world.channel.writes() == before
                         and world.channel.counts() == (8, 0, 0), "mcr_r9_recover_hold", role)
            else:
                self.chk(world.run("w2", transition=r9_tr)[0] == "RECOVERED" and world.worker("doc", transition=r9_tr).readback(self.pair(world))[0] is False, "mcr_r9_recover_tamper", role)
                self.chk(world.run("w3", transition=r9_tr) == ("PAUSED", False) and world.channel.counts() == (8, 1, 1), "mcr_r9_recover_f06", role)
            self.doCleanups()
        world, r9_tr, _, _, _, _, _, _, _ = self.mcr_r9_world()
        world.crash("after_dispatched_before_append", transition=r9_tr)
        self.chk(world.run("w2", transition=r9_tr) == ("AMBIGUOUS", False) and len(world.channel.objects("state_event")) == 7
                 and world.worker("doc", transition=r9_tr).readback(self.pair(world))[0] is False, "mcr_r9_ambiguous")
        self.doCleanups()
        def swap_projection(ch, old_id, replace):
            item = ch.get(old_id)
            ch.comments.remove(item)
            if replace: ch.add(item["body"], oid=max(c["id"] for c in ch.comments if c["id"] < 100000) + 100)
        for kind in ("bac", "delete", "body", "perm"):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, _, _, _, d = self.mcr_r9_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r9_r2_setup", f"{kind}:{stage}")
                pair = self.pair(w)
                if kind == "bac": w.channel.add(f"bac: {d['r2_decision_url']}")
                elif kind == "delete": w.channel.comments.remove(w.channel.get(d["r2_decision"]))
                elif kind == "body": w.channel.get(d["r2_decision"])["body"] += " "
                elif kind == "perm": w.channel.permissions[OWNER] = (200, "read")
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r9_r2_hold", f"{kind}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r9_r2_readback", f"{kind}:{stage}")
                self.doCleanups()
        for replace in (False, True):
            for stage in ("before_install", "recovery", "after_install"):
                w, tr, _, _, _, _, _, _, d = self.mcr_r9_world()
                if stage == "recovery": w.crash("after_response_before_projection", transition=tr)
                elif stage == "after_install": self.chk(w.run(transition=tr) == ("INSTALLED", False), "mcr_r9_proj_setup", f"{replace}:{stage}")
                pair = self.pair(w)
                swap_projection(w.channel, d["projection"], replace)
                before = list(w.channel.writes())
                self.chk(w.run("w2", transition=tr) == ("HOLD", False) and w.channel.writes() == before, "mcr_r9_proj_hold", f"{replace}:{stage}")
                if stage != "before_install": self.chk(w.worker("doc", transition=tr).readback(pair)[0] is False, "mcr_r9_proj_readback", f"{replace}:{stage}")
                self.doCleanups()
        w, tr, _, _, _, _, _, _, d = self.mcr_r9_world()
        hook = lambda boundary: swap_projection(w.channel, d["projection"], True) if boundary == "after_projection_before_readback" else None
        self.chk(w.run(transition=tr, test_hook=hook) == ("AMBIGUOUS", False)
                 and w.worker("doc", transition=tr).readback(self.pair(w))[0] is False, "mcr_r9_proj_swapped_after_patch")
        self.doCleanups()
    def test_mutants(self):
        records = [run_mutant(row) for row in MUTANTS]
        for record in records: print(L2.MUTANT_LINE.format(**record))
        self.assertEqual([record["id"] for record in records if record["result"] != "KILLED"], [])
        self.assertTrue(verify_mutant_audit(records))
        first, last = (next(i for i, row in enumerate(records) if row["id"] == name) for name in ("LISO-1a", "LISO-1b"))
        swapped = list(records)
        swapped[first], swapped[last] = {**records[last], "id": "LISO-1a"}, {**records[first], "id": "LISO-1b"}
        for name, bad in (("drop", records[:-1]), ("dup", records + [records[-1]]), ("swap_body", swapped),
                          ("extra_id", records + [{**records[-1], "id": "LISO-6a"}])): self.assertFalse(verify_mutant_audit(bad), name)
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
    ("LD1-2", R_, L2._ORDER, L2._REORDER, "D1_write_order_and_intent", "d1_write_order"),
    ("LD1-3", R_, "if fresh.broken or expected not in _durable(fresh, kind):", "if False:", "D1_readback_event", "d1_readback_event"),
    ("LD1-4", R_, L2._AMBIGUOUS, L2._RETRY.format("state_event"), "D1_ambiguous_and_recovery", "d1_no_retry_ambiguous"),
    ("LD1-5", R_, 'if fence["writes_closed"]: return "HOLD", False', 'S.check_permission(*self.transport.get_permission(snap.events[0]["actor"]))', "D1_rebuild_projection", "d1_recover_no_auth"),
    ("LD1-6", R_, '"checkpoint": last["checkpoint"],', '"checkpoint": {**last["checkpoint"], "budget_used": last["checkpoint"]["budget_limit"]},', "D1_rebuild_projection", "d1_preserve_t0_budget"),
    ("LD2-1", R_, 'if event["prev_event_hash"] != previous:', "if False:", "D2_broken_chain", "d2_prev_hash"),
    ("LD2-2", R_, 'if event["state_hash"] != S.canonical_sha256(point) or event["event_hash"] != S.canonical_sha256(body):', "if False:", "D2_broken_chain", "d2_event_hash"),
    ("LD2-3", R_, "if self.gate.witness() != durable:", "if False:", "D2_broken_chain", "d2_witness"),
    ("LD2-4", R_, 'if fact is None or S.raw_utf8_sha256(fact["body"]) != stored:', "if False:", "D2_consumed_fact_f06", "d2_consumed_fact"),
    ("LD2-5", R_, 'if violation: return self._f06(snap, "integrity_violation", violation)', 'if violation: return "IDLE", False', "D2_consumed_fact_f06", "d2_f06_paused_v1"),
    ("LD2-6", R_, 'self.gate.lock_dispatch()\n            return "BLOCKED", False', 'return self._f06(snap, "integrity_violation", reason)', "D2_broken_chain", "d2_corrupt_no_append"),
    ("LE-1", S_, 'if user["login"] not in ALLOWLIST:', "if False:", "EG_decision_cases", "e_allowlist"),
    ("LE-2", R_, "second = self._second_check(snap, genesis, fact, first)", "second = first", "EG_decision_cases", "e_second_auth"),
    ("LE-3", S_, "if status == 404 or status == 200 and", "if status == 200 and", "EG_decision_cases", "e_http_404_vs_500"),
    ("LE-4", S_, 'if user["type"] != "User":', "if False:", "EG_decision_cases", "e_user_type"),
    ("LE-5", R_, "S.scan_revocations(", 'case.genesis["has_close"] or S.scan_revocations(', "EG_decision_cases", "e_bac_global"),
    ("LE-6", S_, "or now >= closing)", "or now > closing)", "EG_decision_cases", "e_close_boundary"),
    ("LE-7", R_, "elif not S.is_trusted(item):", "elif False:", "EG_decision_cases", "e_no_spoof"),
    ("LE-8", S_, 'REJECTION_PRIORITY = ("invalid_schema", "revoked", "denied",', 'REJECTION_PRIORITY = ("invalid_schema", "denied", "revoked",', "EG_decision_cases", "e_priority"),
    ("LK-1", R_, 'command, digest = case.command, S.raw_utf8_sha256(fact["body"])', 'command, digest = case.command, S.raw_utf8_sha256(fact["body"].strip())', "K_dedup", "k_raw_utf8_hash"),
    ("LK-2", R_, 'if str(fact["id"]) not in settled]', 'if str(fact["id"]) not in settled or not snap.events]', "K_settled_and_pending", "k_settled_before_auth"),
    ("LK-3", R_, "if frozen or not same or not self._proof_valid(fact, original, command):", "if frozen or not same:", "K_dedup", "k_channel_proof"),
    ("LK-4", R_, 'snap.audits if record["fact_kind"] != "incident"}', 'snap.audits if record["fact_kind"] != "incident" and record["decision_code"] != "duplicate"}', "K_dedup", "k_no_dup_audit"),
    ("LK-5", R_, 'return next((fact for fact in twins if str(fact["id"]) == named), head)', "return head", "K_settled_and_pending", "k_pending_original"),
    ("LF-1", S_, 'for key in ("mission_id", "command_id", "event_id")):', "for key in ()):", "F_lease_readback", "f_cmd_event_id"),
    ("LF-2", S_, 'for key in ("revision", "plan_hash")):', "for key in ()):", "F_lease_readback", "f_plan_rev"),
    ("LF-3", S_, 'if closed or fence["dispatch_locked"] is not False or fence["writes_closed"] is not False:', "if False:", "F_lease_readback", "f_window_lock"),
    ("LF-4", S_, 'in (("event", state_event), ("projection", state_projection)):', 'in (("projection", state_projection),):', "F_lease_readback", "f_both_sources"),
    ("LG-1", S_, "if has_revocation_line(comments, decision_url):", "if False:", "EG_decision_cases", "g_bac_revoke"),
    ("LG-2", S_, 'if decision["updated_at"] != decision["created_at"]:', "if False:", "EG_decision_cases", "g_proxy_edited"),
    ("LG-3", S_, 'if "expected_state_revision" not in command and (late or state_revision >= 1):', "if False:", "EG_decision_cases", "g_non_genesis_esr"),
    ("LG-4", S_, "if closing is not None and (", 'if closing is not None and genesis["revision"] > 1 and (', "EG_decision_cases", "g_close_utc_r1"),
    ("LLIVE-1", C_, "identity())}", "identity()) if args.e4_decision_url else {}}", "LIVE_activation", "live_require_e4"),
    ("LLIVE-2", C_, 'if (record["code_commit_sha"], record["code_tree_sha"]) != tuple(identity):', "if False:", "LIVE_activation", "live_e4_sha"),
    ("LLIVE-3", C_, "if flags or names:", "if flags:", "LIVE_activation", "live_forbid_hooks"),
    ("LLIVE-4", C_, 'self.environ["GH_HOST"] = "github.com"', "pass", "LIVE_activation", "live_pin_repo_host"),
] + [(f"LISO-{i}{half}", name, None, line, "LISO_static_isolation", "liso_no_mission_shadow")
     for half, line in (("a", "import ops.mission_shadow.start\n"), ("b", 'import importlib; importlib.import_module("ops.mission_shadow.start")\n'))
     for i, name in enumerate(SOURCES, 1)]
def mutate(row):
    """Thay đúng một mỏ neo duy nhất, hoặc chèn đúng một dòng đầu khi mỏ neo là None."""
    source = SOURCES[row[1]]
    return row[3].encode("utf-8") + source if row[2] is None else L2.mutate(source, row[2], row[3])
def expected_record(row): return L2.mutant_record(row[0], row[1], SOURCES[row[1]], mutate(row), f"test_{row[4]}", row[5])
def run_mutant(row):
    record, data, caught = expected_record(row), mutate(row), None
    fields = {"sources": {row[1]: data}} if row[2] is None else {"m": load_stack(row[1], data)}
    case = type("MutantCase", (MissionStartTest,), fields)(record["case"])
    try: getattr(case, record["case"])()
    except Exception as exc: caught = exc
    finally: case.doCleanups()
    killed = type(caught) is TargetFailure and caught.label == row[5]
    return {**record, "result": "KILLED" if killed else f"SURVIVED({caught!r})"}
def verify_mutant_audit(records):
    """Dựng lại độc lập từng dòng từ bảng đóng: đủ 70 ID đúng thứ tự, đúng tệp, băm, ca và nhãn."""
    return [row[0] for row in MUTANTS] == EXPECTED_IDS and len(EXPECTED_IDS) == 70 and records == [expected_record(row) for row in MUTANTS]
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"): _stream.reconfigure(encoding="utf-8")
if __name__ == "__main__": unittest.main()
