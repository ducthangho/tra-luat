"""Shadow Gate L2: chạy cli.py thật trong tiến trình riêng trên kênh HTTP loopback cô lập.
Oracle là http_journal.jsonl do máy chủ ghi, độc lập với lời khai của bộ xử lý. Mỗi phép kiểm có nhãn riêng để
đột biến L2M chỉ được tính KILLED khi đỏ đúng nhãn đích."""
import argparse, hashlib, json, os, platform, random, shutil, subprocess, sys, tempfile, threading, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.dont_write_bytecode = True
import cli
import schema as S
from gate import ProtectedWriteGate, StaleFenceError
HERE = Path(__file__).resolve().parent
REPO, OWNER, WAIT_S = "ducthangho/tra-luat", "ducthangho", 15
OPEN, NOW, CLOSE = "2026-12-21T12:00:00Z", "2026-12-21T13:00:00Z", "2026-12-21T14:00:00Z"
USED, CHANNELS = {"agent_invocations": 7, "cloud_minutes": 12}, {"l2-dedup": "l2-verifier"}
# Nguyên byte từ GitHub (đọc 2026-12-23): Issue #1814, quyết định 7912476617, lệnh 7912485322. test_reconciler kiểm SHA-256.
ISSUE_1814 = "Đề xuất Mission riêng theo §3.1. Chưa có quyết định start, chưa cấp lease hoặc quyền triển khai. Không sửa Mission #1035. Cần đối chiếu #1488, #1527, #1666 trước các thay đổi cài đặt hoặc CI.\n\n```yaml\nschema_version: 1\nmission_id: gh-1814\nrevision: 1\nstate: proposed\nplan_hash: de906e5fdcf60344a8dbfcb271b66b0fc990d8cdbd525a8e2df494dde2085993\nsupersedes_revision: null\nchange_request: null\nbase_sha: 30866b0807c382ffc6df4141e51f3938b1680bb0\nrisk: sensitive\nrequires_live: false\n```\n\n## Hướng đề xuất\nQuản lý tập trung công cụ và phụ thuộc Tra Luật trên Desktop, ASUS, Claude Code Cloud, Codex Cloud, Windows và Linux. Một danh mục chuẩn, kiểm tra nguồn mỗi 7 ngày, chỉ ghim và triển khai bản đã kiểm thử.\n\n## Nghiệm thu\n- Đối chiếu ops/cong_cu.yaml và nguồn phụ thuộc hiện hữu. Một chủ sở hữu mỗi pin, giữ Actionlint 1.7.7, giải trình mọi thiếu, lệch, ngoại lệ và phụ thuộc bắc cầu.\n- CLI và giao diện chung kế hoạch có hạn, từ chối thay đổi ngoài xác nhận. Kiểm kê PATH và bản quản lý, Doctor, đăng ký, cập nhật từng công cụ, nhóm hoặc toàn bộ, repair, reinstall, kích hoạt theo shell và quay lui mốc tốt.\n- Phân biệt mới phát hành và đã duyệt. Kiểm tương thích, băm, cài ngoại tuyến, mẫu PDF/DOCX, khôi phục, lỗi nguồn, khóa tệp, cache Python và lỗi giao dịch trước khi cập nhật script cài đặt. Không áp dụng khi thiếu bằng chứng.\n- Bảng nhiều máy nhận biên nhận đã lọc. Thử từng đợt qua Desktop Commander hoặc cơ chế quản trị được duyệt, dừng khi lệch. Cần bằng chứng độc lập cho Desktop, ASUS, mỗi Cloud khởi động mới và từng hệ điều hành kiến trúc hỗ trợ trước phát hành.\n- Đánh giá Rust bằng phép đo đối chiếu Python. Từng packet qua đúng gate và hồ sơ land, không đồng nhất merge với triển khai.\n\n## Ràng buộc và thứ tự\n- A: đối chiếu danh mục chỉ đọc, ngoại tuyến. B sau A: danh mục chuẩn, khóa và theo dõi nguồn. C sau B: giao dịch, CLI và phục hồi. D sau C: GUI, Doctor và hồ sơ. E sau D: thử đa máy, đối chứng Cloud và đánh giá Rust. Tách packet con trước khi vượt trần.\n- Không thay policy, CI, pin, profile, PATH mặc định hoặc triển khai thật theo quyền lập kế hoạch. Mỗi tác động E4/E5 cần quyết định riêng. Mọi gọi model qua Common Launch. Giữ ADR-0060/0062/0068/0069.\n- V7.1 là bằng chứng thử nghiệm ngoài repo. Không nhập nguyên gói hoặc lấy quyết định từ Mission khác.\n\n## Bản chuẩn để duyệt\nSHA-256 của đúng dòng JSON UTF-8 dưới đây, không BOM, không ký tự xuống dòng cuối. Ngân sách là đề xuất theo §3.1, các trần thấp hơn của từng packet vẫn áp dụng.\n\n```json\n{\"acceptance_criteria\":[\"Đối chiếu ops/cong_cu.yaml và nguồn phụ thuộc hiện hữu. Một chủ sở hữu mỗi pin, giữ Actionlint 1.7.7, giải trình mọi thiếu, lệch, ngoại lệ và phụ thuộc bắc cầu.\",\"CLI và giao diện chung kế hoạch có hạn, từ chối thay đổi ngoài xác nhận. Kiểm kê PATH và bản quản lý, Doctor, đăng ký, cập nhật từng công cụ, nhóm hoặc toàn bộ, repair, reinstall, kích hoạt theo shell và quay lui mốc tốt.\",\"Phân biệt mới phát hành và đã duyệt. Kiểm tương thích, băm, cài ngoại tuyến, mẫu PDF/DOCX, khôi phục, lỗi nguồn, khóa tệp, cache Python và lỗi giao dịch trước khi cập nhật script cài đặt. Không áp dụng khi thiếu bằng chứng.\",\"Bảng nhiều máy nhận biên nhận đã lọc. Thử từng đợt qua Desktop Commander hoặc cơ chế quản trị được duyệt, dừng khi lệch. Cần bằng chứng độc lập cho Desktop, ASUS, mỗi Cloud khởi động mới và từng hệ điều hành kiến trúc hỗ trợ trước phát hành.\",\"Đánh giá Rust bằng phép đo đối chiếu Python. Từng packet qua đúng gate và hồ sơ land, không đồng nhất merge với triển khai.\"],\"constraints\":[\"A: đối chiếu danh mục chỉ đọc, ngoại tuyến. B sau A: danh mục chuẩn, khóa và theo dõi nguồn. C sau B: giao dịch, CLI và phục hồi. D sau C: GUI, Doctor và hồ sơ. E sau D: thử đa máy, đối chứng Cloud và đánh giá Rust. Tách packet con trước khi vượt trần.\",\"Không thay policy, CI, pin, profile, PATH mặc định hoặc triển khai thật theo quyền lập kế hoạch. Mỗi tác động E4/E5 cần quyết định riêng. Mọi gọi model qua Common Launch. Giữ ADR-0060/0062/0068/0069.\",\"V7.1 là bằng chứng thử nghiệm ngoài repo. Không nhập nguyên gói hoặc lấy quyết định từ Mission khác.\"],\"envelope\":{\"max_agent_invocations\":50,\"max_attempts_per_packet\":3,\"max_cloud_minutes\":360,\"max_inbox_backlog\":100,\"max_packets\":20,\"max_parallel_workers\":2,\"max_run_minutes\":90,\"max_successor_depth\":5,\"provider_budgets\":{},\"same_failure_limit\":2},\"objective\":\"Quản lý tập trung công cụ và phụ thuộc Tra Luật trên Desktop, ASUS, Claude Code Cloud, Codex Cloud, Windows và Linux. Một danh mục chuẩn, kiểm tra nguồn mỗi 7 ngày, chỉ ghim và triển khai bản đã kiểm thử.\",\"requires_live\":false,\"risk\":\"sensitive\"}\n```\n"
DECISION_1814 = "Quyết định chủ kho — ghi hộ\n\nNgữ cảnh câu hỏi trong phiên Codex Cloud: duyệt hướng và yêu cầu bắt đầu Mission #1814 R1, plan_hash `de906e5fdcf60344a8dbfcb271b66b0fc990d8cdbd525a8e2df494dde2085993`, cho ghi hộ quyết định trên Issue. Pha A đối chiếu danh mục ngoại tuyến, các pha tiếp theo theo kế hoạch đã trình. Chưa cấp lease hay quyền triển khai.\n\nNguyên văn chủ kho:\n> Đồng ý, làm theo quy trình tới khi đủ điều kiện merge\n\nGhi nhận duyệt hướng và yêu cầu start đúng gh-1814 R1 theo băm trên. Biên nhận chuyển trạng thái thuộc bộ xử lý canonical §3.1/§3.3. Dừng ở mốc đủ điều kiện merge. Không tự cấp ngoại lệ E4/E5, không phê duyệt trước đặc tả hoặc SHA sản phẩm."
COMMAND_1814 = "/mission start\n\n```yaml\ncommand_id: gh-1814-r1-start-7912476617\nmission_id: gh-1814\nrevision: 1\nplan_hash: de906e5fdcf60344a8dbfcb271b66b0fc990d8cdbd525a8e2df494dde2085993\nexpected_state: proposed\ndecision_url: https://github.com/ducthangho/tra-luat/issues/1814#issuecomment-7912476617\n```\n\nĐầu vào inbox theo §3.1. Chỉ reconciler canonical được xác thực và chuyển trạng thái theo §3.3, §11. Chưa có event và projection khớp thì giữ proposed, không cấp lease."

class L2Failure(AssertionError):
    def __init__(self, label, detail=""):
        super().__init__(f"{label}: {detail}")
        self.label = label
def check(condition, label, detail=""):
    if not condition: raise L2Failure(label, detail)
MUTANT_LINE = "MUTANT {id} file={file} before={before} after={after} case={case} label={label} result={result}"
def mutate(data, anchor, replacement):
    """Thay đúng một mỏ neo nguyên văn; mỏ neo không duy nhất là lỗi của bảng đột biến."""
    if data.count(anchor.encode("utf-8")) != 1: raise ValueError(f"mỏ neo không duy nhất: {anchor!r}")
    return data.replace(anchor.encode("utf-8"), replacement.encode("utf-8"))
def mutant_record(mutant, name, before, after, case, label):
    return {"id": mutant, "file": f"ops/mission_start/{name}", "before": hashlib.sha256(before).hexdigest(),
            "after": hashlib.sha256(after).hexdigest(), "case": case, "label": label, "result": "KILLED"}

class Channel:
    """Issue giữ trạng thái như GitHub: comment, quyền, chứng cứ khử trùng, lỗi được bơm và nhật ký request."""
    def __init__(self, number, body, journal_path=None):
        self.number, self.body, self.journal_path = number, body, journal_path
        self.comments, self.entries, self.faults, self.hidden, self.proofs = [], [], [], set(), {}
        self.permissions, self.highest, self.next_id = {OWNER: (200, "admin")}, 0, 9000
        self.lock, self.guard = threading.RLock(), lambda kind, obj: None
    def add(self, body, login=OWNER, at=NOW, oid=None, edited=None, kind="User"):
        self.next_id += 1
        oid = oid or self.next_id
        self.comments.append({"id": oid, "html_url": f"https://github.com/{REPO}/issues/{self.number}#issuecomment-{oid}", "body": body,
                              "created_at": at, "updated_at": edited or at, "user": {"login": login, "type": kind}})
        return oid
    def get(self, oid): return next(item for item in self.comments if item["id"] == oid)
    def handle(self, method, path, payload=None, epoch=None):
        """Trả (status, dữ liệu, mất_phản_hồi)."""
        with self.lock:
            kind = self._kind(payload["body"]) if payload else None
            fault = self.faults.pop(0)[1] if self.faults and kind == self.faults[0][0] else None
            status, data = self._write(method, path, payload["body"], kind, epoch, fault) if payload else self._read(path)
            dropped = status == "drop" or fault in ("drop_before_commit", "drop_after_commit", "hide_after_commit")
            entry = {"method": method, "path": path, "kind": kind, "fence_epoch": epoch, "status": status, "fault": fault,
                     "body_sha256": S.raw_utf8_sha256(payload["body"]) if payload else None}
            self.entries.append(entry)
            if self.journal_path:
                with open(self.journal_path, "a", encoding="utf-8", newline="\n") as handle: handle.write(json.dumps(entry, sort_keys=True) + "\n")
            return status, data, dropped
    @staticmethod
    def _kind(body):
        kind = S.marker_kind(body)
        return "paused_event" if kind == "state_event" and '"event_type":"paused"' in body else kind
    def _read(self, path):
        route, _, query = path.partition("?")
        base, visible = f"repos/{REPO}/", [item for item in self.comments if item["id"] not in self.hidden]
        if route == f"{base}issues/{self.number}":
            return 200, {"id": 1, "body": self.body, "created_at": OPEN, "updated_at": OPEN, "comments": len(visible), "user": {"login": OWNER, "type": "User"}}
        if route == f"{base}issues/{self.number}/comments":
            size, page = (int(part.split("=")[1]) for part in query.split("&"))
            return 200, [dict(item) for item in visible[(page - 1) * size:page * size]]
        name = route.rsplit("/", 1)[-1]
        if route.startswith(f"{base}issues/comments/"): return next(((200, dict(item)) for item in visible if str(item["id"]) == name), (404, None))
        if route.startswith(f"{base}dedup-proofs/"): return (200, self.proofs[name]) if name in self.proofs else (404, None)
        if route.startswith(f"{base}collaborators/"):
            found = self.permissions.get(route.split("/")[4], (404, None))
            return (found := found() if callable(found) else found)[0], {"permission": found[1]}
        return 404, None
    def _write(self, method, path, body, kind, epoch, fault):
        if epoch is None or epoch < self.highest: return 409, {"message": "stale X-Fence-Epoch"}
        self.highest = epoch
        self.guard(kind, S.parse_marker(S.marker_kind(body), body))
        if fault in ("drop_before_commit", "lie"): return 201, {}
        if method == "PATCH": self.get(int(path.rsplit("/", 1)[-1])).update(body=body, updated_at=NOW)
        else:
            oid = self.add(body)
            if fault == "hide_after_commit": self.hidden.add(oid)
        return 200 if method == "PATCH" else 201, {}
    def objects(self, kind):
        return [S.loads_strict(item["body"].split("\n")[2]) for item in self.comments if self._kind(item["body"]) == kind and item["user"]["login"] == OWNER]
    def counts(self): return tuple(len(self.objects(kind)) for kind in ("state_event", "audit", "paused_event"))
    def writes(self, kind=None): return [entry["kind"] for entry in self.entries if entry["method"] != "GET" and kind in (None, entry["kind"])]

class Mission(Channel):
    """Mission mẫu gh-77 có một quyết định duyệt hợp lệ; `genesis_1814` dùng nguyên byte thật."""
    def __init__(self, journal_path=None, *, backlog=4, close=CLOSE, revision=1, genesis_1814=False):
        plan = {"envelope": {"max_agent_invocations": 50, "max_cloud_minutes": 360, "max_inbox_backlog": backlog,
                             "max_run_minutes": 90}, "objective": "mẫu", **({"activation_close_utc": close} if close else {})}
        line = S.canonical_json(plan)
        self.mission_id, self.revision, self.plan_hash = "gh-77", revision, S.raw_utf8_sha256(line)
        body = (f"```yaml\nmission_id: gh-77\nrevision: {revision}\nstate: proposed\nplan_hash: {self.plan_hash}\n"
                f"envelope:\n  max_packets: 20\nacceptance_criteria: []\n```\n\n{S.PLAN_HEADING}\n```json\n{line}\n```\n")
        super().__init__(1814 if genesis_1814 else 77, ISSUE_1814 if genesis_1814 else body, journal_path)
        if genesis_1814:
            self.mission_id = "gh-1814"
            self.decision = self.add(DECISION_1814, at="2026-12-21T12:47:46Z", oid=7912476617)
            self.command = self.add(COMMAND_1814, at="2026-12-21T12:48:06Z", oid=7912485322)
        else: self.decision = self.add(f"Duyệt start gh-77 R{revision} theo plan_hash `{self.plan_hash}`.", at=OPEN)
        self.url = self.get(self.decision)["html_url"]
    def command_body(self, operation, command_id, over):
        fields = {"command_id": command_id, "mission_id": self.mission_id, "revision": self.revision, "repo": REPO,
                  "plan_hash": self.plan_hash, "expected_state": "proposed", "decision_url": self.url, "expected_state_revision": 0, **over}
        rows = "\n".join(f"{key}: {value}" for key, value in fields.items() if value is not None)
        return f"/mission {operation}\n\n```yaml\n{rows}\n```\n"
    def start(self, command_id="c1", at="2026-12-21T12:30:00Z", login=OWNER, **over): return self.add(self.command_body("start", command_id, over), login, at)
    def resume(self, command_id, block_id, **over): return self.add(self.command_body("resume", command_id, {"operation": "resume", "block_id": block_id, **over}))
    def redeliver(self, original, **proof):
        """Giao lại nguyên văn dưới object mới, kèm chứng cứ kênh hợp lệ trừ các trường bị ghi đè."""
        source = self.get(original)
        oid, command = self.add(source["body"]), S.parse_start_command(source["body"])
        self.proofs[str(oid)] = {"channel_id": "l2-dedup", "original_object_id": str(original), "actor": OWNER, "linked_command_id": command["command_id"],
                                 "decision_url": command["decision_url"], "verified_by": "l2-verifier", **proof}
        return oid
def readback_mismatches(event, projection):
    """F: mỗi trường trong 8 trường bị đổi riêng trên từng nguồn; băm được tính lại để chỉ còn đúng một sai lệch."""
    for source in ("event", "projection"):
        for key, value in (("mission_id", "gh-0"), ("command_id", "khac"), ("event_id", "khac"), ("revision", 9), ("plan_hash", "0" * 64),
                           ("state", "blocked"), ("last_consumed_event_id", "khac"), ("activation_close_utc", "2026-12-21T13:59:59Z")):
            pair = {"event": json.loads(json.dumps(event)), "projection": json.loads(json.dumps(projection))}
            target = pair[source]
            (target["checkpoint"] if key in target["checkpoint"] else target)[key] = value
            if key == "event_id": target["checkpoint"]["last_consumed_event_id"] = value
            target["state_hash"] = S.canonical_sha256(target["checkpoint"])
            yield source, key, pair["event"], pair["projection"]
def expected_readback(event):
    point = event["checkpoint"]
    return {**{key: point[key] for key in ("mission_id", "revision", "plan_hash")}, **{key: event[key] for key in ("command_id", "event_id", "activation_close_utc")}}

class Lab:
    """Một kênh, một gate_dir và các tiến trình cli.py thật; mọi thứ nằm trong thư mục tạm ngoài kho."""
    logs, posts, killed, _lock = hashlib.sha256(), {}, [], threading.Lock()  # các kịch bản chạy song song cùng ghi vào đây
    def __init__(self, scenario, stage="empty", **options):
        """stage: "queued" có sẵn lệnh start chờ xử lý, "running" đã start xong một lượt."""
        self.scenario, self.stage, self.temporary = scenario, stage, tempfile.TemporaryDirectory(prefix="tl-l2-")
        self.dir = Path(self.temporary.name)
        self.gate_dir, self.children = self.dir / "gate", []
        self.channel = channel = Mission(self.dir / "http_journal.jsonl", **options)
        class Handler(BaseHTTPRequestHandler):
            def reply(self):
                length, epoch = int(self.headers.get("Content-Length") or 0), self.headers.get("X-Fence-Epoch")
                payload = json.loads(self.rfile.read(length)) if length else None
                status, data, dropped = channel.handle(self.command, self.path[1:], payload, int(epoch) if epoch else None)
                if dropped: return
                self.send_response(status)
                self.end_headers()
                self.wfile.write(json.dumps(data).encode("utf-8"))
            do_GET = do_POST = do_PATCH = reply
            def log_message(self, *arguments): """Nhật ký chính thức là http_journal.jsonl."""
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
    def __enter__(self):
        self.fact = self.channel.start() if self.stage != "empty" else None
        if self.stage == "running": self.expect("l2_start", ("DONE", False), (1, 0, 0))
        return self
    def __exit__(self, *failure):
        for child in self.children:
            if child.poll() is None: child.kill()
            child.communicate()
        self.server.shutdown()
        self.server.server_close()
        journal = self.dir / "http_journal.jsonl"
        with Lab._lock:
            Lab.logs.update(journal.read_bytes() if journal.exists() else b"")
            Lab.posts.setdefault(self.scenario, Counter()).update(f"{row['method']} {row['kind']}" for row in self.channel.entries if row["method"] != "GET")
        self.temporary.cleanup()
    def spawn(self, holder, *extra, pause=None, page=10):
        command = [sys.executable, "-B", str(HERE / "cli.py"), "--channel-url", self.url, "--expected-repo", REPO, "--mission-id", self.channel.mission_id,
                   "--issue", str(self.channel.number), "--holder-id", holder, "--gate-dir", str(self.gate_dir), "--process-page-size", str(page),
                   "--test-hook-now-utc", NOW, "--test-hook-budget-used", json.dumps(USED), "--test-hook-channels", json.dumps(CHANNELS), *extra]
        if pause: command += ["--barrier-dir", str(self.dir), "--test-hook-crash-at", pause]
        environ = {key: value for key, value in os.environ.items() if not key.upper().startswith("TL_MISSION_START")}
        child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.children.append(child)
        return child
    def finish(self, child):
        out, err = child.communicate(timeout=4 * WAIT_S)
        with Lab._lock: Lab.logs.update(out + err)
        try: result = json.loads(out)
        except ValueError: return f"CRASH rc={child.returncode} {err.decode('utf-8', 'replace')[-300:]}", False
        self.lease_readback = result["lease_readback"]
        return result["outcome"], result["needs_wake"]
    def run(self, holder="w1", *extra, **options): return self.finish(self.spawn(holder, *extra, **options))
    def wait_ready(self, holder, child):
        path, deadline = self.dir / f"{holder}.ready", time.monotonic() + WAIT_S
        while True:
            try: return path.read_text(encoding="utf-8")
            except OSError:
                check(child.poll() is None and time.monotonic() < deadline, "l2_barrier", f"{holder} rc={child.poll()}")
                time.sleep(0.01)
    def go(self, holder): (self.dir / f"{holder}.go").touch()
    def kill_at(self, boundary, *extra):
        child = self.spawn("victim", *extra, pause=boundary)
        check(self.wait_ready("victim", child) == f"READY:{boundary}", "l2_boundary", boundary)
        child.kill()
        child.communicate(timeout=WAIT_S)
        check(child.returncode != 0, "l2_killed", boundary)
        with Lab._lock: Lab.killed.append({"boundary": boundary, "pid": child.pid, "returncode": child.returncode})
    def state(self, name):
        path = self.gate_dir / name
        if not path.exists(): return []
        text = path.read_text(encoding="utf-8")
        return [json.loads(line) for line in text.splitlines()] if name.endswith("l") else json.loads(text)
    def expect(self, label, outcome, counts, holder="w1", *extra, **options):
        seen = self.run(holder, *extra, **options)
        check(seen == outcome and self.channel.counts() == counts, label, f"{seen} {self.channel.counts()}")
    def expect_started(self, label):
        """T = (1,0,0): một event, projection khớp, witness đúng một băm event, t0 và ngân sách nguyên vẹn."""
        event, projection = self.channel.objects("state_event"), self.channel.objects("state_projection")
        check(self.channel.counts() == (1, 0, 0) and len(projection) == 1, label, str(self.channel.counts()))
        point, witness = event[0]["checkpoint"], self.state("witness.json")
        check(projection[0]["checkpoint"] == point and point["activated_at_utc"] == NOW and point["budget_used"] == USED
              and point["budget_limit"] == {"agent_invocations": 50, "cloud_minutes": 360}, label, "checkpoint")
        check(witness == {"events": [S.canonical_sha256(event[0])], "rejected": []}, label, "witness")
    def expect_paused(self, label):
        """V(1) = (1,1,1), projection paused đọc lại được và cả hai khoá bền đã đóng."""
        projection, fence = self.channel.objects("state_projection"), self.state("fence.json")
        check(self.channel.counts() == (1, 1, 1) and [item["checkpoint"]["state"] for item in projection] == ["paused"]
              and fence["dispatch_locked"] and fence["writes_closed"], label, f"{self.channel.counts()} {fence}")
    def expect_one_mismatch(self, label):
        audit = self.channel.objects("audit")[0]
        check(len(self.channel.writes("audit")) == 1 and (audit["decision_code"], audit["command_id"]) == ("mismatch", "c1"), label, str(audit))
def scenario_1():
    """Tranh khoá hai tiến trình thật và fencing."""
    with Lab("L2-1", "queued") as lab:
        first = lab.spawn("p1", pause="lock_held")
        lab.wait_ready("p1", first)
        second = lab.run("p2")
        check(second == ("BUSY", False) and not lab.channel.writes(), "l2m_lock", str(second))
        lab.go("p1")
        outcome = lab.finish(first)
        check(lab.channel.writes() == ["state_event", "state_projection"], "l2m_order", str(lab.channel.writes()))
        check(outcome == ("DONE", False) and lab.lease_readback == [True, "ok"], "l2_winner", str(outcome))
        lab.expect_started("l2_winner_state")
        gate = ProtectedWriteGate(lab.gate_dir, lambda: NOW)
        transport = cli.LocalChannelTransport(lab.url, REPO, 77, gate)
        with gate.session("p1"): old_epoch = gate.read_fence()["fence_epoch"]
        with gate.session("p1"):
            before, body = len(lab.channel.writes()), S.render_marker("audit", audit_sample(lab.channel))
            try:
                transport.post_audit(gate.authorize_write("p1", old_epoch, "audit"), body)
                refused = False
            except (StaleFenceError, S.TransportError) as exc: refused = isinstance(exc, StaleFenceError)
            check(refused and len(lab.channel.writes()) == before, "l2m_fence", "epoch cũ chạm được kênh")
        check(transport._send("POST", f"repos/{REPO}/issues/77/comments", {"body": body}, 0)[0] == 409, "l2_server_fence")
    with Lab("L2-1", "queued") as lab:
        racers = [lab.spawn(name, pause="start") for name in ("r1", "r2")]
        for name, child in zip(("r1", "r2"), racers): lab.wait_ready(name, child)
        for name in ("r1", "r2"): lab.go(name)
        seen = {lab.finish(child)[0] for child in racers}
        check("DONE" in seen and seen <= {"DONE", "BUSY", "IDLE"}, "l2_race", str(seen))
        check(len(lab.channel.writes("state_event")) == 1, "l2_race_one_event")
        lab.expect_started("l2_race_state")
def audit_sample(channel):
    return {"schema": "mission_audit.v1", "repo": REPO, "mission_id": channel.mission_id, "fact_kind": "mission_start", "object_id": "1",
            "received_content_sha256": "0" * 64, "decision_code": "stale", "command_id": "x", "actor": OWNER, "created_at_utc": NOW, "block_id": None}
def scenario_2():
    """Giết thật tiến trình tại từng biên rồi để tiến trình kế tiếp hội tụ."""
    for boundary, outcome in (("before_intent", "DONE"), ("after_dispatched_before_append", "AMBIGUOUS"), ("after_append_before_response", "RECOVERED"),
                              ("after_projection_before_readback", "RECOVERED"), ("after_response_before_projection", "RECOVERED")):
        with Lab("L2-2", "queued") as lab:
            lab.kill_at(boundary)
            if outcome == "RECOVERED": lab.channel.permissions[OWNER] = (404, None)
            seen = lab.run("w2")
            check(seen == (outcome, False), f"l2_{boundary}", str(seen))
            if outcome == "AMBIGUOUS":
                lab.expect("l2_no_retry", ("AMBIGUOUS", False), (0, 0, 0), "w3")
                check(not lab.channel.writes() and lab.state("fence.json")["ambiguous_block"], "l2_no_retry_posts")
                continue
            lab.expect_started(f"l2_{boundary}_state")
            lab.expect(f"l2_{boundary}_idle", ("IDLE", False), (1, 0, 0), "w3")
            check(len(lab.channel.writes("state_event")) == 1, f"l2_{boundary}_posts")
    for boundary, outcome in (("before_audit", "DONE"), ("after_audit_before_response", "RECOVERED")):
        with Lab("L2-2") as lab:
            lab.channel.start(plan_hash="a" * 64)
            lab.kill_at(boundary)
            lab.expect(f"l2_{boundary}", (outcome, False), (0, 1, 0), "w2")
            lab.expect(f"l2_{boundary}_idle", ("IDLE", False), (0, 1, 0), "w3")
            lab.expect_one_mismatch(f"l2_{boundary}_posts")
    with Lab("L2-2", "running", backlog=2) as lab:
        for index in range(2): lab.channel.start(f"late-{index}")
        lab.kill_at("after_paused_before_projection")
        lab.expect("l2_paused_recovery", ("PAUSED", False), (1, 1, 1), "w2")
        lab.expect_paused("l2_paused_state")
        check([len(lab.channel.writes(kind)) for kind in ("audit", "paused_event")] == [1, 1], "l2_paused_posts")
def scenario_3():
    """Mất phản hồi HTTP: không bao giờ gửi lại, chỉ hội tụ khi nguồn bền xác nhận dương tính."""
    for kind, fault, label in (("state_event", "drop_before_commit", "l2m_timeout_event"), ("state_event", "drop_after_commit", "l2_timeout_committed"),
                               ("audit", "hide_after_commit", "l2m_timeout_audit")):
        with Lab("L2-3") as lab:
            oid = lab.channel.start(**({"plan_hash": "a" * 64} if kind == "audit" else {}))
            lab.channel.faults.append((kind, fault))
            check(lab.run() == ("AMBIGUOUS", False) and lab.state("fence.json")["ambiguous_block"], "l2_blocked", label)
            seen = lab.run("w2")
            check(len(lab.channel.writes(kind)) == 1, label, str(lab.channel.writes()))
            if fault == "drop_after_commit":
                check(seen == ("RECOVERED", False), label, str(seen))
                lab.expect_started(label)
                continue
            check(seen == ("AMBIGUOUS", False) and lab.channel.get(oid), label, str(seen))
            if fault == "hide_after_commit":
                lab.channel.hidden.clear()
                lab.expect("l2_audit_revealed", ("RECOVERED", False), (0, 1, 0), "w3")
                lab.expect_one_mismatch(label)
def scenario_4():
    """Burst, phân trang, mất wake, B2 và F06."""
    with Lab("L2-4") as lab:
        facts = [lab.channel.start(f"c{index}", f"2026-12-21T12:3{index}:00Z") for index in range(3)]
        random.Random(7).shuffle(lab.channel.comments)
        for step, outcome in enumerate((("PAGE", True), ("PAGE", True), ("DONE", False))): lab.expect("l2_page", outcome, (1, step, 0), f"w{step}", page=1)
        check(lab.channel.objects("state_event")[0]["object_id"] == str(facts[0]), "l2_first_in_order")
        lab.expect("l2_page_idle", ("IDLE", False), (1, 2, 0))
    with Lab("L2-4", backlog=3) as lab:
        facts = [lab.channel.start(f"c{index}") for index in range(3)]
        lab.expect("l2_prestart_overload", ("HOLD", False), (0, 0, 0))
        block = lab.state("external_blocks.jsonl")[-1]
        check([item["object_id"] for item in block["facts_snapshot"]] == [str(oid) for oid in facts], "l2_keep_facts")
        lab.channel.resume("r1", block["block_id"])
        for _ in range(2): lab.expect("l2_real_overload", ("HOLD", False), (0, 1, 0), "w1", "--allow-fixture-resume")
    for revoked in (False, True):
        with Lab("L2-4") as lab:
            for index in range(3): lab.channel.start(f"c{index}", f"2026-12-21T12:3{index}:00Z")
            lab.expect("l2_false_count", ("HOLD", False), (0, 0, 0), "w1", "--test-hook-backlog-count", "4")
            lab.expect("l2_block_is_durable", ("HOLD", False), (0, 0, 0))
            lab.channel.resume("r1", lab.state("external_blocks.jsonl")[-1]["block_id"])
            lab.expect("l2_resume", ("UNBLOCKED", True), (0, 1, 0), "w1", "--allow-fixture-resume")
            audit = lab.channel.objects("audit")[0]
            check((audit["fact_kind"], audit["decision_code"]) == ("mission_resume", "resume_unblocked") and not lab.channel.objects("state_projection"), "l2_resume_audit")
            if revoked:
                lab.channel.permissions[OWNER] = (200, "read")
                lab.expect("l2_resume_then_revoked", ("PAGE", True), (0, 2, 0), "w1", page=1)
                continue
            lab.expect("l2_after_resume", ("DONE", False), (1, 3, 0), "w1", "--allow-fixture-resume")
            check(lab.channel.objects("state_event")[0]["checkpoint"]["budget_used"] == USED, "l2_resume_budget")
    with Lab("L2-4", "running", backlog=2) as lab:
        for index in range(2): lab.channel.start(f"late-{index}")
        child = lab.spawn("w2", pause="before_audit")
        lab.wait_ready("w2", child)
        fence = lab.state("fence.json")
        check(fence["dispatch_locked"] and not fence["writes_closed"], "l2_dispatch_locked_first", str(fence))
        lab.go("w2")
        check(lab.finish(child) == ("PAUSED", False), "l2_f06")
        lab.expect_paused("l2_f06_state")
        lab.expect("l2_f06_once", ("PAUSED", False), (1, 1, 1), "w3")
    with Lab("L2-4", "running") as lab:
        lab.channel.comments.remove(lab.channel.get(lab.fact))
        lab.expect("l2_deleted_fact", ("PAUSED", False), (1, 1, 1))
        lab.expect_paused("l2_deleted_fact_state")
    with Lab("L2-4", "running") as lab:
        item = next(row for row in lab.channel.comments if S.marker_kind(row["body"]) == "state_event")
        item["body"] = S.render_marker("state_event", {**lab.channel.objects("state_event")[0], "prev_event_hash": "0" * 64})
        lab.expect("l2_broken_chain", ("BLOCKED", False), (1, 0, 0))
        check(lab.state("incident_audit.jsonl") and lab.state("fence.json")["dispatch_locked"], "l2_broken_chain_incident")
def scenario_5():
    """Khử trùng K."""
    with Lab("L2-5", "running") as lab:
        lab.expect("l2_same_object", ("IDLE", False), (1, 0, 0))
        lab.channel.redeliver(lab.fact)
        lab.expect("l2_duplicate", ("DONE", False), (1, 1, 0))
        lab.expect("l2_duplicate_once", ("IDLE", False), (1, 1, 0))
        check(lab.channel.objects("audit")[0]["decision_code"] == "duplicate", "l2_duplicate_code")
    for change in ("content", "channel"):
        with Lab("L2-5", "running") as lab:
            if change == "content": lab.channel.start(expected_state="running")
            else: lab.channel.redeliver(lab.fact, channel_id="ngoai-danh-sach")
            lab.expect(f"l2_conflict_{change}", ("PAUSED", False), (1, 1, 1))
            lab.expect_paused(f"l2_conflict_{change}_state")
    with Lab("L2-5", "queued") as lab:
        lab.channel.permissions[OWNER] = (200, "read")
        lab.expect("l2_denied", ("DONE", False), (0, 1, 0))
        lab.channel.permissions[OWNER] = (200, "admin")
        lab.expect("l2_denied_is_final", ("IDLE", False), (0, 1, 0))
        check(lab.channel.objects("audit")[0]["decision_code"] == "denied", "l2_denied_code")
def scenario_6():
    """Genesis #1814 nguyên byte, nhánh E, revoke và readback F."""
    with Lab("L2-6", genesis_1814=True) as lab:
        lab.expect("l2_genesis", ("DONE", False), (1, 0, 0))
        lab.expect_started("l2_genesis_state")
        event, projection = lab.channel.objects("state_event")[0], lab.channel.objects("state_projection")[0]
        fence, expected = lab.state("fence.json"), expected_readback(event)
        check(S.verify_lease_eligibility_readback(event, projection, fence, expected, NOW)[0], "l2_f_positive")
        for source, key, bad_event, bad_projection in readback_mismatches(event, projection):
            check(not S.verify_lease_eligibility_readback(bad_event, bad_projection, fence, expected, NOW)[0], "l2_f_field", f"{source}.{key}")
        ProtectedWriteGate(lab.gate_dir, lambda: NOW).revoke("w1")
        fence, before = lab.state("fence.json"), len(lab.channel.writes())
        check(fence["dispatch_locked"] and fence["writes_closed"], "l2_revoke_locks")
        check(not S.verify_lease_eligibility_readback(event, projection, fence, expected, NOW)[0], "l2_f_locked")
        lab.channel.start("sau-thu-hoi")
        for holder in ("w1", "w2"): lab.expect("l2_revoked", ("HOLD", False), (1, 0, 0), holder)
        check(len(lab.channel.writes()) == before, "l2_revoked_zero_post")
    with Lab("L2-6", "queued") as lab:
        ProtectedWriteGate(lab.gate_dir, lambda: NOW).revoke("w1")
        for holder in ("w1", "w2"): lab.expect("l2_revoke_before", ("HOLD", False), (0, 0, 0), holder)
        check(not lab.channel.writes(), "l2_revoke_before_zero_post")
    for name, options, change, code in decision_cases():
        with Lab("L2-6", "empty" if "genesis_1814" in options else "queued", **options) as lab:
            change(lab.channel)
            wanted = {"T": (1, 0, 0), "H": (0, 0, 0)}.get(code, (0, 1, 0))
            lab.expect(f"l2_{name}", ("HOLD" if code == "H" else "DONE", False), wanted)
            if wanted[1]: check(lab.channel.objects("audit")[0]["decision_code"] == code, f"l2_{name}", code)
MCR = f"```yaml\nschema: mcr_approved.v1\nrepo: {REPO}\nmission_id: gh-77\nchange_request_id: mcr-77-1\nsupersedes_revision: 1\ndecision: approved\n```"
CANCELLED = f"```yaml\nschema: mission_cancelled.v1\nrepo: {REPO}\nmission_id: gh-77\nreason: dừng\n```"
def decision_cases():
    """(nhãn, cấu hình Mission, thay đổi, kết luận T, H hoặc decision_code), dùng chung cho unit và L2.
    Thứ tự có nghĩa: ca đích của một đột biến đứng trước mọi ca khác mà đột biến ấy cũng làm đỏ."""
    genesis, close = {"genesis_1814": True}, {"close": NOW}
    def permission(status, value=None): return lambda channel: channel.permissions.update({OWNER: (status, value)})
    def decision(**fields): return lambda channel: channel.get(channel.decision).update(fields)
    def last(**fields): return lambda channel: channel.comments[-1].update(fields)
    def command(old, new, **fields): return lambda channel: channel.comments[-1].update(body=channel.comments[-1]["body"].replace(old, new), **fields)
    def add(body, *author): return lambda channel: channel.add(body.format(url=channel.url), *author)
    def both(*changes): return lambda channel: [change(channel) for change in changes]
    def proxy(suffix): return lambda channel: decision(body=f"{S.PROXY_HEADING}{suffix}\n{channel.get(channel.decision)['body']}")(channel)
    def second_read_fails(channel):
        answers = iter([(200, "admin"), (200, "read")])
        channel.permissions[OWNER] = lambda: next(answers)
    stranger, no_quote = {"login": "nguoi-la", "type": "User"}, proxy("\n\nNgữ cảnh: duyệt")
    return (
        ("g_positive", genesis, both(), "T"), ("g_bac_revoke", genesis, add("bac: {url}", "ai-do"), "revoked"),
        ("g_proxy_edited", genesis, decision(updated_at="2026-12-21T12:50:00Z"), "H"),
        ("g_non_genesis_esr", {"revision": 2}, command("expected_state_revision: 0\n", ""), "invalid_schema"),
        ("g_close_utc_r1", close, command("expected_state_revision: 0\n", "", created_at=NOW, updated_at=NOW), "out_of_window"),
        ("g_r1_without_close", {"close": None}, command("expected_state_revision: 0\n", ""), "T"), ("e_second_auth", {}, second_read_fails, "denied"),
        ("e_user_type", {}, last(user={"login": OWNER, "type": "Bot"}), "denied"),
        ("e_allowlist", {}, both(last(user=stranger), lambda c: c.permissions.update({"nguoi-la": (200, "admin")})), "denied"),
        ("e_http_404_vs_500", {}, permission(404), "denied"), ("e_http_404_vs_500", {}, permission(500), "H"), ("e_http_timeout", {}, permission("drop"), "H"),
        ("e_http_read", {}, permission(200, "read"), "denied"), ("e_bac_global", {}, add("bac: {url}", "ai-do"), "revoked"),
        ("e_priority", {}, both(add("bac: {url}"), permission(200, "read")), "revoked"), ("e_close_boundary", close, both(), "out_of_window"),
        ("e_at_open", {}, last(created_at=OPEN, updated_at=OPEN), "T"),
        ("e_no_spoof", {}, lambda c: c.add(S.render_marker("audit", audit_sample(c)), "ke-gia-mao"), "T"), ("e_proxy_without_quote", {}, no_quote, "H"),
        ("e_proxy_with_suffix", {}, proxy(" (phiên Codex)"), "H"), ("e_proxy_stranger", {}, both(no_quote, decision(user=stranger)), "denied"),
        ("e_cancelled", {}, add(CANCELLED), "revoked"), ("e_cancelled_extra_key", {}, add(CANCELLED.replace("dừng", "dừng\nthem: 1")), "H"),
        ("e_mcr", {}, add(MCR), "revoked"), ("e_mcr_bad_id", {}, add(MCR.replace("mcr-77-1", "77-1")), "H"), ("e_mcr_other_revision", {"revision": 2}, add(MCR), "T"),
        ("e_mcr_superseded_command", {"revision": 2}, both(command("\nrevision: 2", "\nrevision: 1"), add(MCR)), "revoked"),
        ("e_wrong_hash", {}, command("plan_hash: ", "plan_hash: " + "0" * 64 + "\nrisk: "), "invalid_schema"),
        ("e_wrong_mission", {}, command("mission_id: gh-77", "mission_id: gh-78"), "mismatch"), ("e_wrong_repo", {}, command(f"repo: {REPO}", "repo: a/b"), "mismatch"),
        ("e_wrong_state", {}, command("expected_state: proposed", "expected_state: running"), "stale"),
        ("e_wrong_state_revision", {}, command("expected_state_revision: 0", "expected_state_revision: 1"), "stale"))
SCENARIOS = {"L2-1": scenario_1, "L2-2": scenario_2, "L2-3": scenario_3, "L2-4": scenario_4, "L2-5": scenario_5, "L2-6": scenario_6}
_ORDER = '        self._write(snap, "state_event", event, event_id)\n'
_AMBIGUOUS = '            self.gate.mark_ambiguous(intent)\n            return "AMBIGUOUS", False\n'
_RETRY = ('            if intent["kind"] != "{}":\n                return "AMBIGUOUS", False\n' '            self.gate._record(intent, "aborted_before_send")\n'
          '            self.gate._save_fence(in_flight_intent_id=None, ambiguous_block=None)\n')
_REORDER = "        snap.events = [event]\n        self._project(snap)\n" + _ORDER
L2_MUTANTS = (
    ("L2M-1", "gate.py", "try: _lock_fd(fd)", "try: pass", "L2-1", "l2m_lock"),
    ("L2M-2", "gate.py", 'if fence_epoch != fence["fence_epoch"]:', "if False:", "L2-1", "l2m_fence"),
    ("L2M-3", "reconciler.py", _ORDER, _REORDER, "L2-1", "l2m_order"),
    ("L2M-4", "reconciler.py", _AMBIGUOUS, _RETRY.format("state_event"), "L2-3", "l2m_timeout_event"),
    ("L2M-5", "reconciler.py", _AMBIGUOUS, _RETRY.format("audit"), "L2-3", "l2m_timeout_audit"))
def run_mutant(row):
    """Chạy trên bản sao tạm ngoài kho; chỉ KILLED khi kịch bản đích đỏ đúng nhãn đích."""
    mutant, name, anchor, replacement, scenario, label = row
    with tempfile.TemporaryDirectory(prefix="tl-l2m-") as directory:
        for path in HERE.glob("*.py"): shutil.copyfile(path, Path(directory) / path.name)
        receipt, before = Path(directory) / "out.json", (HERE / name).read_bytes()
        after = mutate(before, anchor, replacement)
        (Path(directory) / name).write_bytes(after)
        done = subprocess.run([sys.executable, "-B", str(Path(directory) / "shadow_gate_l2.py"), "--only", scenario, "--out", str(receipt)],
                              capture_output=True, check=False, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        failed = json.loads(receipt.read_text(encoding="utf-8"))["scenarios"] if receipt.exists() else {}
    killed = done.returncode == 1 and failed.get(scenario, {}).get("label") == label
    return {**mutant_record(mutant, name, before, after, scenario, label), "result": "KILLED" if killed else "SURVIVED"}
def run_scenario(name):
    try: SCENARIOS[name]()
    except L2Failure as exc: return {"result": "failed", "label": exc.label, "detail": str(exc)}
    return {"result": "passed"}
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--only", choices=sorted(SCENARIOS))
    parser.add_argument("--run-mutants", action="store_true")
    args = parser.parse_args(argv)
    names = [name for name in SCENARIOS if args.only in (None, name)]
    with ThreadPoolExecutor(max_workers=1 if os.name == "nt" else 4) as pool:
        outcomes = dict(zip(names, pool.map(run_scenario, names)))
        mutants = list(pool.map(run_mutant, L2_MUTANTS)) if args.run_mutants else []
    for name in names: print(name, outcomes[name])
    for row in mutants: print(MUTANT_LINE.format(**row))
    files = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(HERE.glob("*.py"))}
    receipt = {"schema": "shadow_gate_l2_receipt.v1", "code_files_sha256": files, "code_sha256": S.canonical_sha256(files),
               "os": platform.platform(), "python": platform.python_version(), "scenarios": outcomes, "http_writes": {name: dict(tally) for name, tally in Lab.posts.items()},
               "killed_processes": Lab.killed, "mutants": mutants, "logs_sha256": Lab.logs.hexdigest(), "finished_at_utc": cli.utc_now()}
    passed = all(row["result"] == "passed" for row in outcomes.values()) and all(row["result"] == "KILLED" for row in mutants)
    data = S.canonical_json({**receipt, "passed": passed}).encode("utf-8") + b"\n"
    Path(args.out).write_bytes(data)
    print(f"L2 passed={passed} receipt_sha256={hashlib.sha256(data).hexdigest()}")
    return 0 if passed else 1
if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr): stream.reconfigure(encoding="utf-8")
    sys.exit(main())
