"""Điểm vào CLI duy nhất của bộ xử lý canonical Mission start, cùng hai kênh Transport.
Mặc định chạy trên kênh thử loopback. `--mode live` chỉ mở khi đọc lại được quyết định E4 còn hiệu lực cho đúng
cây mã đang chạy, và không nhận bất kỳ cờ hay biến môi trường thử nghiệm nào."""
import argparse, hashlib, http.client, json, os, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit
sys.dont_write_bytecode = True  # không để lại __pycache__ làm bẩn cây mã mà E4 phải đối chiếu
import schema as S
from gate import GateError, ProtectedWriteGate, StaleFenceError
from reconciler import MissionStartReconciler
HERE = Path(__file__).resolve().parent
TIMEOUT_S, MAX_PAGES, MAX_BYTES, BARRIER_TIMEOUT_S = 30, 50, 10 * 1024 * 1024, 15
TEST_ENV_PREFIXES = ("TL_MISSION_START_HOOK", "TL_MISSION_START_TEST")
EXIT_CODES = {"BUSY": 10, "HOLD": 11, "AMBIGUOUS": 12, "BLOCKED": 13, "PAUSED": 14}
class ConfigError(Exception): """Cấu hình bị từ chối trước khi chạm gate_dir hay kênh."""

class Transport:
    """Giao diện kênh theo đường dẫn REST của GitHub. Mọi lệnh ghi phải mang capability do cổng đã gắn cấp."""
    def __init__(self, repo, issue_number, gate=None): self.repo, self.issue_number, self.gate = repo, issue_number, gate
    def _send(self, method, path, payload=None, fence_epoch=None):
        """Trả (HTTP status, JSON đã giải mã) hoặc ném TransportError khi không có phản hồi tin được."""
        raise NotImplementedError
    def _get(self, path):
        status, data = self._send("GET", path)
        if status != 200: raise S.TransportError(f"GET {path}: HTTP {status}")
        return data
    @staticmethod
    def _comment(raw):
        try:
            user = raw["user"] or {"login": "", "type": ""}
            item = {"id": raw["id"], "body": raw["body"] or "", "created_at": raw["created_at"],
                    "updated_at": raw["updated_at"], "user": {"login": user["login"], "type": user["type"]}}
            for moment in (item["created_at"], item["updated_at"]): S.parse_utc(moment)
            S.canonical_json(item)  # surrogate ở bất kỳ trường nào cũng không băm và không ghi lại được
        except (KeyError, TypeError, S.SchemaError) as exc: raise S.TransportError(f"comment thiếu trường: {exc}") from exc
        if type(item["id"]) is not int or item["id"] < 1 or any(type(text) is not str for text in (item["body"], *item["user"].values())):
            raise S.TransportError("comment sai kiểu")
        return {**item, "html_url": raw.get("html_url")}
    def get_issue(self):
        raw = self._get(f"repos/{self.repo}/issues/{self.issue_number}")
        count = raw.get("comments") if type(raw) is dict else None
        if type(count) is not int: raise S.TransportError("Issue thiếu số comment")
        return {**self._comment(raw), "comments": count}
    def list_comments(self, page, per_page, issue_number=None):
        if page > MAX_PAGES: raise S.TransportError("vượt trần số trang")
        number = issue_number or self.issue_number
        raw = self._get(f"repos/{self.repo}/issues/{number}/comments?per_page={per_page}&page={page}")
        if type(raw) is not list: raise S.TransportError("danh sách comment sai kiểu")
        return [self._comment(item) for item in raw]
    def get_comment(self, comment_id): return self._comment(self._get(f"repos/{self.repo}/issues/comments/{comment_id}"))
    def get_permission(self, actor):
        """GitHub gộp maintain vào "write" ở trường permission; vai thật nằm ở role_name."""
        status, data = self._send("GET", f"repos/{self.repo}/collaborators/{quote(actor, safe='')}/permission")
        data = data if type(data) is dict else {}
        return status, "maintain" if data.get("role_name") == "maintain" else data.get("permission")
    def get_dedup_proof(self, comment_id):
        """Không có kênh khử trùng nào được duyệt, trừ khi lớp con khai khác."""
        return None
    def _post(self, cap, kind, body, comment_id=None):
        if self.gate is None: raise StaleFenceError("transport chưa gắn cổng ghi")
        self.gate.consume(cap, kind)
        path = f"repos/{self.repo}/issues/" + (f"comments/{comment_id}" if comment_id else f"{self.issue_number}/comments")
        status, _ = self._send("PATCH" if comment_id else "POST", path, {"body": body}, cap.fence_epoch)
        if status not in (200, 201): raise S.TransportError(f"ghi {kind}: HTTP {status}")
    def post_state_event(self, cap, body): self._post(cap, "state_event", body)
    def post_paused_event(self, cap, body): self._post(cap, "paused_event", body)
    def post_audit(self, cap, body): self._post(cap, "audit", body)
    def upsert_state_projection(self, cap, body, comment_id=None): self._post(cap, "state_projection", body, comment_id)
def _decode(data):
    if len(data) > MAX_BYTES: raise S.TransportError("phản hồi vượt trần kích thước")
    try: return json.loads(data.decode("utf-8")) if data.strip() else None
    except ValueError as exc: raise S.TransportError("phản hồi không phải JSON") from exc

class GitHubApiTransport(Transport):
    """`gh api` ghim github.com và đúng repo; GH_REPO, GH_HOST của môi trường không có tác dụng."""
    def __init__(self, repo, issue_number, gate=None, *, environ=None, runner=subprocess.run, allow_ci=False):
        super().__init__(repo, issue_number, gate)
        source = os.environ if environ is None else environ
        if not allow_ci and any(value.lower() == "true" for key, value in source.items() if key.upper() in ("CI", "GITHUB_ACTIONS")):
            raise ConfigError("từ chối chạy live trong CI khi không có --allow-ci-live")
        self.runner, self.environ = runner, {key: value for key, value in source.items() if key.upper() not in ("GH_REPO", "GH_HOST")}
        self.environ["GH_HOST"] = "github.com"
    def _send(self, method, path, payload=None, fence_epoch=None):
        command = ["gh", "api", "--include", "--hostname", "github.com", "--method", method, path]
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        try: done = self.runner(command + (["--input", "-"] if data else []), input=data, capture_output=True, timeout=TIMEOUT_S, env=self.environ, check=False)
        except (OSError, subprocess.SubprocessError) as exc: raise S.TransportError(f"gh api hỏng: {type(exc).__name__}") from exc
        first, body = [], done.stdout
        while body.startswith(b"HTTP/"):  # 100 Continue, proxy và 3xx đứng trước khối cuối; thân JSON không bao giờ mở đầu bằng HTTP/
            head, sep, body = body.replace(b"\r\n", b"\n").partition(b"\n\n")
            if not sep: raise S.TransportError("phản hồi HTTP thiếu dấu kết thúc header")
            first = head.split(b"\n", 1)[0].split()
        if len(first) < 2 or not first[1].isdigit(): raise S.TransportError(f"gh api rc={done.returncode} không có dòng trạng thái HTTP")
        status = int(first[1])
        if 200 <= status < 300 and done.returncode != 0: raise S.TransportError(f"gh api rc={done.returncode} dù HTTP {status}")
        return status, _decode(body)

class LocalChannelTransport(Transport):
    """Kênh thử HTTP loopback; mang thêm X-Fence-Epoch để máy chủ tự kiểm fencing độc lập."""
    def __init__(self, url, repo, issue_number, gate=None, timeout=TIMEOUT_S):
        super().__init__(repo, issue_number, gate)
        parts = urlsplit(url)
        if parts.scheme != "http" or parts.hostname != "127.0.0.1" or not parts.port: raise ConfigError("kênh thử chỉ được là http://127.0.0.1:<port>")
        self.port, self.timeout = parts.port, min(timeout, TIMEOUT_S)
    def _send(self, method, path, payload=None, fence_epoch=None):
        headers = {"Content-Type": "application/json"}
        if fence_epoch is not None: headers["X-Fence-Epoch"] = str(fence_epoch)
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=self.timeout)
        try:
            connection.request(method, "/" + path, None if payload is None else json.dumps(payload), headers)
            response = connection.getresponse()
            return response.status, _decode(response.read(MAX_BYTES + 1))
        except (OSError, http.client.HTTPException) as exc: raise S.TransportError(f"mất phản hồi: {type(exc).__name__}") from exc
        finally: connection.close()
    def get_dedup_proof(self, comment_id):
        status, data = self._send("GET", f"repos/{self.repo}/dedup-proofs/{comment_id}")
        return data if status == 200 else None
def code_identity():
    """(commit, tree của ops/mission_start) đang chạy; cây bẩn hoặc không đo được thì không có danh tính."""
    def git(*arguments):
        done = subprocess.run(["git", "-C", str(HERE), *arguments], capture_output=True, encoding="utf-8", errors="replace", timeout=TIMEOUT_S, check=False)
        if done.returncode != 0: raise ConfigError(f"git {arguments[0]} rc={done.returncode}")
        return done.stdout.strip()
    if git("status", "--porcelain", "--ignored", "--", "."): raise ConfigError("cây ops/mission_start không sạch")
    return git("rev-parse", "HEAD"), git("rev-parse", "HEAD:./")
def verify_e4(transport, url, mission_id, now_utc, identity):
    """Đọc lại và xác minh e4_live_activation.v1; trả lệnh duy nhất được phép, mọi sai lệch đều ném ConfigError."""
    target = S.DECISION_URL.fullmatch(url or "")
    if target is None or target[1] != transport.repo: raise ConfigError("thiếu --e4-decision-url hợp lệ trên đúng repo")
    try:
        decision = transport.get_comment(int(target[3]))
        # API phân giải ID comment trên toàn kho; html_url phải khớp chính xác để không nhận PR comment /pull/N qua issue_url /issues/N.
        if decision["html_url"] != url: raise ConfigError("comment E4 không thuộc Issue ghi trong --e4-decision-url")
        S.check_actor(decision["user"])
        S.check_decision_integrity(decision)
        S.check_permission(*transport.get_permission(decision["user"]["login"]))
        for number in dict.fromkeys((int(target[2]), transport.issue_number)):
            page, batch = 1, transport.list_comments(1, 100, number)
            while batch:
                if S.has_revocation_line(batch, url): raise ConfigError("quyết định E4 đã bị thu hồi")
                page, batch = page + 1, transport.list_comments(page + 1, 100, number) if len(batch) == 100 else []
        blocks = [text for language, text, _ in S.fenced_blocks(decision["body"].replace("\r\n", "\n")) if S.is_yaml(language) and "e4_live_activation.v1" in text]
        if len(blocks) != 1: raise ConfigError("phải có đúng một khối e4_live_activation.v1")
        record = S.check_closed(S.parse_flat_yaml(blocks[0]), S.E4_ACTIVATION, "e4_live_activation")
        genesis = S.parse_mission_issue(transport.get_issue()["body"])
        expired = S.parse_utc(now_utc) >= S.parse_utc(record["expires_at_utc"])
    except (S.SchemaError, S.Reject, S.Hold, S.TransportError) as exc: raise ConfigError(f"E4 không xác minh được: {exc}") from exc
    if (record["code_commit_sha"], record["code_tree_sha"]) != tuple(identity): raise ConfigError("cây mã đang chạy không phải cây được E4 duyệt")
    if expired or (record["repo"], record["mission_id"]) != (transport.repo, mission_id) or any(record[key] != genesis[key] for key in ("mission_id", "revision", "plan_hash")):
        raise ConfigError("E4 hết hạn hoặc không dành cho Mission này")
    return {key: record[key] for key in ("command_id", "revision", "plan_hash")}
G1_REFS = {"wp2004-r1-g1-codex": "refs/heads/ops/wp2004-r1-g1-lease", "wp2008-r1-g1-claude": "refs/heads/ops/wp2008-r1-g1-lease"}  # ref thật, đo 27-12-2026
G2_REFS = {"wp2031-r2-g2-claude": "refs/heads/ops/wp2031-r2-g2-lease", "wp2032-r3-g2-codex": "refs/heads/ops/wp2032-r3-g2-lease"}  # ref G2 cho R3 -> R4 (#2053)
G3_REFS = {"wp2031-r3-g3-google_antigravity": "refs/heads/ops/wp2031-r3-g3-lease", "wp2032-r3-g3-codex": "refs/heads/ops/wp2032-r3-g3-lease"}  # ref G3 cho R4 -> R5 (MCR-2009-003) & R6 -> R7 (MCR-2009-005)
G4_REFS = {"wp2031-r3-g4-google_antigravity": "refs/heads/ops/wp2031-r3-g4-lease"}  # ref G4 cho R5 -> R6 (MCR-2009-004)
LEASE_REFS = {**G1_REFS, **G2_REFS, **G3_REFS, **G4_REFS}
def git_world(payload, record, found, run=subprocess.run):
    """wp2038 AC2/F5: master, bảy spec ref và hai nhánh G1 đối chiếu trên MỘT lần ls-remote origin (không tin ref cục bộ cũ); blob spec phải có sẵn
    và đúng băm. Không đo được là lệch."""
    def git(*arguments):
        try: done = run(["git", "-C", str(HERE), *arguments], capture_output=True, timeout=TIMEOUT_S, check=False)
        except (OSError, subprocess.SubprocessError): return None
        return done.stdout if done.returncode == 0 else None
    listing = git("ls-remote", "origin")
    if listing is None: return "không đọc được snapshot origin"
    heads = {ref: sha for sha, _, ref in (line.partition("\t") for line in listing.decode("ascii", "replace").splitlines())}
    if heads.get("refs/heads/master") != record["master_sha"]: return "origin/master lệch master_sha đã duyệt"
    refs = found["lease_heads"] if "lease_heads" in found else found["g1_heads"]
    gens = {row["lease_id"]: row["generation"] for row in found["leases"]}
    for lease_id, head in refs.items():
        if heads.get(LEASE_REFS.get(lease_id)) != head: return f"nhánh G{gens.get(lease_id, found['to_revision'] - 2)} {lease_id} lệch đầu đã ghi"
    for seed in payload["seeds"]:
        blob = git("cat-file", "blob", f"{seed['spec_commit']}:{seed['spec_path']}")
        if heads.get(seed["spec_ref"]) != seed["spec_commit"] or blob is None or hashlib.sha256(blob).hexdigest() != seed["spec_sha256"]:
            return f"spec {seed['packet_id']} lệch ref, commit hoặc băm"
    return None
def load_json(path, flag):
    try: return S.loads_strict(Path(path).read_text(encoding="utf-8"))
    except OSError as exc: raise ConfigError(f"không đọc được {flag}: {type(exc).__name__}") from exc
def utc_now(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def make_hook(barrier_dir, pause_at, holder_id):
    """Hook thử: tại biên được chọn ghi READY:<biên> rồi đợi <holder>.go; quá hạn thì thoát 97, không treo."""
    def hook(boundary):
        if boundary == pause_at:
            ready = Path(barrier_dir) / f"{holder_id}.ready"
            ready.with_suffix(".tmp").write_text(f"READY:{boundary}", encoding="utf-8")
            os.replace(ready.with_suffix(".tmp"), ready)
            deadline = time.monotonic() + BARRIER_TIMEOUT_S
            while not ready.with_suffix(".go").exists():
                if time.monotonic() > deadline: raise SystemExit(97)
                time.sleep(0.005)
    return hook
def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--mode", choices=("shadow-channel", "live"), default="shadow-channel")
    parser.add_argument("--invocation-mode", choices=("manual", "scheduled", "auto"), default="manual")
    for name, kind in (("--expected-repo", str), ("--mission-id", str), ("--gate-dir", str), ("--holder-id", str), ("--issue", int)):
        parser.add_argument(name, type=kind, required=True)
    for name, default in (("--process-page-size", 10), ("--fetch-page-size", 100), ("--test-hook-backlog-count", None)):
        parser.add_argument(name, type=int, default=default)
    for name in ("--channel-url", "--confirm-live-mission", "--e4-decision-url", "--barrier-dir", "--mcr-install-decision-url", "--mcr-install-payload", "--readback-snapshot",
                 "--test-hook-crash-at", "--test-hook-now-utc", "--test-hook-budget-used", "--test-hook-channels"):
        parser.add_argument(name)
    for name in ("--allow-fixture-resume", "--allow-ci-live"): parser.add_argument(name, action="store_true")
    return parser
def refuse_test_surface(args, environ):
    flags = [name for name, value in vars(args).items() if value is not None and value is not False
             and (name.startswith("test_hook_") or name in ("barrier_dir", "allow_fixture_resume", "channel_url"))]
    names = [name for name in environ if name.upper().startswith(TEST_ENV_PREFIXES)]
    if flags or names: raise ConfigError(f"--mode live cấm bề mặt thử nghiệm: {sorted(flags + names)}")
def main(argv=None, *, environ=None, runner=subprocess.run, identity=code_identity, clock=utc_now):
    environ = os.environ if environ is None else environ
    args = build_parser().parse_args(argv)
    try:
        if args.mode == "live": refuse_test_surface(args, environ)
        if not S._REPO(args.expected_repo) or args.issue < 1: raise ConfigError("--expected-repo hoặc --issue không hợp lệ")
        transition, snapshot = None, load_json(args.readback_snapshot, "--readback-snapshot") if args.readback_snapshot else None
        if args.mcr_install_decision_url or args.mcr_install_payload:  # wp2038: quyết định mcr_install.v1 tự mang E4/E5 và artifact, reconciler kiểm dưới khoá
            if not (args.mcr_install_decision_url and args.mcr_install_payload): raise ConfigError("chuyển tiếp MCR đòi cả --mcr-install-decision-url lẫn --mcr-install-payload")
            transition = {"decision_url": args.mcr_install_decision_url, "payload": load_json(args.mcr_install_payload, "--mcr-install-payload"), "verify_world": git_world}
            transition["identity"] = identity() if args.mode == "live" else None
        if args.mode == "live":
            if args.confirm_live_mission != args.mission_id: raise ConfigError("--confirm-live-mission phải khớp --mission-id")
            transport = GitHubApiTransport(args.expected_repo, args.issue, environ=environ, runner=runner, allow_ci=args.allow_ci_live)
            options = {} if transition else {"authorized_command": verify_e4(transport, args.e4_decision_url, args.mission_id, clock(), identity())}
        else:
            transport, fixed = LocalChannelTransport(args.channel_url or "", args.expected_repo, args.issue), args.test_hook_now_utc
            clock = (lambda: fixed) if fixed else clock
            budget, channels = (json.loads(text or "null") for text in (args.test_hook_budget_used, args.test_hook_channels))
            options = {"allow_fixture_resume": args.allow_fixture_resume, "test_backlog_count": args.test_hook_backlog_count, "budget_used": budget,
                       "approved_channels": channels, "test_hook": make_hook(args.barrier_dir, args.test_hook_crash_at, args.holder_id)}
        transport.gate = ProtectedWriteGate(args.gate_dir, clock)
        worker = MissionStartReconciler(transport.gate, transport, args.expected_repo, args.mission_id, holder_id=args.holder_id, clock=clock, mode=args.mode,
                                        invocation_mode=args.invocation_mode, fetch_page_size=args.fetch_page_size, process_page_size=args.process_page_size,
                                        transition=transition, **options)
    except (ConfigError, ValueError) as exc:
        print(f"mission_start: {exc}", file=sys.stderr)
        return 2
    try:
        if args.mode != "live": options["test_hook"]("start")
        if args.readback_snapshot:
            worker.lease_readback = worker.readback(snapshot)
            outcome, needs_wake = ("READBACK" if worker.lease_readback[0] else "HOLD"), False
        else: outcome, needs_wake = worker.run()
    except GateError as exc:
        print(f"mission_start: cổng hỏng: {exc}", file=sys.stderr)
        return 3
    print(json.dumps({"outcome": outcome, "needs_wake": needs_wake, "lease_readback": worker.lease_readback, "observations": worker.observations}, ensure_ascii=True))
    return EXIT_CODES.get(outcome, 0)
if __name__ == "__main__": sys.exit(main())
