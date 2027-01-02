#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WP1595 — harness fixture `tl env setup` (adapter giả, đồng hồ tiêm, đóng mạng).

Dùng: python scripts/tl_core/env_setup_test.py [--checkout P] [--only ID] [--no-mutants]
NOT_RUN/ABSENT không là PASS; rc 0 chỉ khi 0 FAIL/ABSENT và mọi đột biến bị bắt ĐÚNG ca, đúng assertion.
Allow/deny luôn do module quyết; harness chỉ tiêm nguồn dữ liệu, đồng hồ và transport/spy."""
import functools
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import types

SENT, WEB = "SENTINEL-1595", "https://sentinel-1595.invalid/exec"
KEY, TOK = SENT + "-master-key", SENT + "-token"
SECRET_ENV = {"TL_MASTER_KEY": KEY, "TL_SECRETS_FILEID": SENT, "TL_AGENT_CREDS_FILEID": SENT,
              "TL_WEBAPP": WEB, "TL_TOKEN": TOK}
SPY = "allow=False, delta spy 0"   # dấu hiệu assertion hành vi: grant phải deny và spy không nhận gì
EGRESS, NOTES, REASONS, CTS, CASES = [], [], [], [], []
INPUTS, AGENT_W, SESSION = set(), set(), None   # INPUTS: đầu vào cố ý mang sentinel; tệp khác phải sạch


def _no_egress(*args, **kwargs):
    EGRESS.append(args)
    raise ConnectionError("fixture: egress bị chặn")

socket.socket.connect = socket.socket.connect_ex = socket.create_connection = _no_egress

def _arg(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default

CHECKOUT = os.path.realpath(_arg("--checkout", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
README, TL = os.path.join(CHECKOUT, "ops", "environment", "README.md"), os.path.join(CHECKOUT, "scripts", "tl.py")
sys.path.insert(0, os.path.join(CHECKOUT, "scripts"))   # gws_cred_store của chính checkout

def _load(name):
    path = os.path.join(CHECKOUT, "scripts", "tl_core", name + ".py")
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("wp1595_" + name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

M = _load("env_setup")

class Fail(Exception): pass
class NotRun(Exception): pass
class Crash(BaseException): pass

def check(cond, msg):
    if not cond:
        raise Fail(msg)

def reason_is(want, got, where):
    if want is not None and want != got:
        REASONS.append("%s: cần %s, có %s" % (where, want, got))

def rd(path):
    return pathlib.Path(path).read_bytes() if os.path.isfile(path) else None

def wr(path, data):
    pathlib.Path(path).write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())

def leaked(data):
    data = data.encode() if isinstance(data, str) else data
    return SENT.lower().encode() in data.lower() or any(ct in data for ct in CTS)

@functools.lru_cache(maxsize=None)
def _enc(kind, operation_id, key):
    from gws_cred_store import encrypt
    bundle = {"schema": M.BUNDLE_SCHEMA, "kind": kind, "operation_id": operation_id}
    CTS.append(encrypt(json.dumps(bundle).encode(), key))
    return CTS[-1]


class Fake:
    """Store + transport giả: đếm lookup, spy chuyển tiếp. KHÔNG quyết định allow/deny."""

    def __init__(self):
        self.lookups, self.forwards, self.bundles, self.auth = 0, [], {}, "ok"
        self.alias = self.envelope = self.fresh = None   # envelope: thay nguyên phong bì lookup
        self.hook = self.stall = self.pre = self.inside = None   # hook: một lần trong lookup/freshness; stall/pre/
        self.after, self.tried = None, threading.Event()   # inside/after: treo trước/ngay trước/trong/sau biên effect

    def publish(self, v, ke=1, pe=1, mk=0, mp=0, ttl=600, drop=(), swap=None, hold=False, **over):
        p = {"schema": M.SCHEMA, "operation_id": "op-%d-%d" % (v, ke), "key_epoch": ke, "min_key_epoch": mk,
             "pair_epoch": pe, "min_pair_epoch": mp, "TL_MASTER_KEY": "%s-%d" % (KEY, ke), "TL_WEBAPP": WEB,
             "TL_TOKEN": TOK, "webapp_deployment": "dep-1", "receipt_ttl": ttl}
        for fid_key, sha_key, kind in M.BUNDLES:
            other_kind, other_key = (swap or {}).get(kind, (None, None))   # gói thay: kind khác / khoá khác
            p[fid_key] = "%s-%s-%d" % (SENT, kind, v)
            blob = _enc(other_kind or kind, p["operation_id"], other_key or p["TL_MASTER_KEY"])
            self.bundles[p[fid_key]] = blob
            p[sha_key] = hashlib.sha256(blob).hexdigest()
        p.update(over)
        for key in drop:
            p.pop(key)
        payload = json.dumps(p, sort_keys=True).encode()
        self.alias = (v, payload)
        self.fresh = self.fresh if hold else {"version": v, "digest": hashlib.sha256(payload).hexdigest(),
                      "min_key_epoch": mk, "min_pair_epoch": mp, "revoked": False}
        return p

    def _fire(self):
        hook, self.hook = self.hook, None
        if hook:
            hook()

    def lookup(self):
        self.lookups += 1
        self._fire()
        return self.envelope or {"version": self.alias[0], "payload": self.alias[1]}

    def fetch(self, fid):
        return self.bundles.get(fid)

    def forward(self, op, seq, gate):
        """Transport hợp tác: hiệu ứng (spy) chỉ xảy ra bên trong gate; sau khi được thả vẫn THỬ gửi muộn."""
        if self.stall is not None:
            self.stall.wait(30)
        self.pre and self.pre()
        gate(lambda: self.forwards.append([op, seq]) or self.inside and self.inside.wait(10))
        self.tried.set()
        if self.after is not None:
            self.after.wait(30)
            raise ConnectionError("đã gửi, kết quả chưa rõ")

    def probe(self, endpoint, token, deployment):
        if self.auth == "timeout":
            raise TimeoutError("webapp")
        return self.auth

    def freshness(self, target, principal, phase, session):
        self._fire()
        if self.fresh is None:
            raise ConnectionError("freshness")
        return dict({"target": target}, **self.fresh)


class Clock:
    def __init__(self, t=1_900_000_000):
        self.t = t

    def __call__(self):
        return self.t


class IdentityShift:
    """Seam lstat chỉ cho test: sau `arm()`, thư mục đích báo danh tính khác như bị thay sau lần kiểm đầu.
    Giữ nguyên mọi thuộc tính stat thật (st_file_attributes trên Windows). `enabled=False` là đối chứng âm."""

    def __init__(self, path, enabled):
        self.path, self.enabled, self.armed = path, enabled, False

    def arm(self):
        self.armed = self.enabled

    def __call__(self, path):
        st = os.lstat(path)
        if not (self.armed and path == self.path):
            return st
        fields = {name: getattr(st, name) for name in dir(st) if name.startswith("st_")}
        fields["st_ino"] += 1
        return types.SimpleNamespace(**fields)


def ctx_args(base, root, fake, **kw):
    args = dict(root=root, temp_base=base, target="desk", store=fake, transport=fake, clock=Clock(), repo=CHECKOUT,
                pinned={"endpoint": WEB, "deployment": "dep-1"}, projection=os.path.join(base, "view", "agent-view.json"),
                dossier={"account_id": "acct-1", "issuer": "https://issuer.invalid"},
                acl_probe=(lambda p: p in AGENT_W) if os.name == "nt" else None)
    args.update(kw)
    return args


def mkdtemp():
    return os.path.realpath(tempfile.mkdtemp(dir=SESSION))

def mkctx(v=None, **kw):
    base = mkdtemp()
    for sub in ("root", "view"):
        os.mkdir(os.path.join(base, sub), 0o700)
    ctx = M.Context(**ctx_args(base, os.path.join(base, "root"), Fake(), **kw))
    if v is not None:
        ctx.transport.publish(v)
    return ctx

def tdir(ctx):
    return os.path.join(ctx.root, ctx.target)

def rec_path(ctx):
    return os.path.join(tdir(ctx), M.RECORD)

def raw(ctx):
    return rd(rec_path(ctx))

def ptr(ctx):
    data = json.loads(raw(ctx) or b"null")
    if not isinstance(data, dict):
        return data
    active = data.get("active") or {}
    return (active.get("version"), data.get("high_water"), data.get("min_key_epoch"),
            data.get("min_pair_epoch"), data.get("installed_version"))

def no_fault(point):
    return None

def fault_at(point, exc, nth=1):
    hits = []
    def fault(name):
        if name == point:
            hits.append(name)
            if len(hits) == nth:
                raise exc
    return fault

def sharing_error():
    err = PermissionError(13, "sharing violation (mô phỏng)")
    err.winerror = 32
    return err


def grant(ctx, allowed, reason=None, session=None, where="grant"):
    """Gọi thật điểm cấp của module. HÀNH VI: allow và delta spy (đúng 1 khi allow, 0 khi deny); lý do xét riêng."""
    before = len(ctx.transport.forwards)
    decision = M.grant(ctx, "webapp", session or ctx.session)
    want = [["webapp", decision["seq"]]] if allowed else []
    check(decision["allow"] == allowed and ctx.transport.forwards[before:] == want,
          "HÀNH VI %s: cần allow=%s, delta spy %d: %s" % (where, allowed, len(want), decision))
    reason_is(reason, decision["reason"], where)
    return decision


def step(ctx, mode, rc, expect=None, *, lookups=None, switches=0, profile=None, reason=None):
    """Chạy setup. Điểm lỗi gọi thật điểm cấp TRƯỚC khi xét rc, nên spy là assertion hành vi đầu tiên; rồi
    (rc, switch, lookup), con trỏ và không chuyển tiếp; mã lý do xét riêng."""
    fake = ctx.transport
    lookups_before, forwards_before, pointer_before = fake.lookups, len(fake.forwards), ptr(ctx)
    result = M.setup(ctx, mode, expect=expect, profile=profile)
    where = "setup %s exp=%s [%s]" % (mode, expect, reason)
    if rc != 0:
        grant(ctx, False, where="grant sau " + where)
    got = (result["rc"], result["switches"], None if lookups is None else fake.lookups - lookups_before)
    check(got == (rc, switches, lookups), "HÀNH VI %s: (rc, switch, lookup) = %s, cần %s (%s)"
          % (where, got, (rc, switches, lookups), result["reason"]))
    check(switches or ptr(ctx) == pointer_before, "HÀNH VI %s: con trỏ đổi khi switch 0" % where)
    check(len(fake.forwards) == forwards_before, "HÀNH VI %s: setup không được chuyển tiếp" % where)
    reason_is(reason, result["reason"], where)
    return result


def pstep(ctx, v, rc, reason, **pub):
    ctx.transport.publish(v, **pub)
    return step(ctx, "apply", rc, v, lookups=1, switches=int(rc == 0), reason=reason)

def installed(v=1, **pub):
    ctx = mkctx()
    pstep(ctx, v, 0, None, **pub)
    return ctx

def link(src, dst, directory=True):
    try:
        os.symlink(src, dst, target_is_directory=directory)
    except (OSError, NotImplementedError):
        if os.name != "nt" or not directory:
            return False
        __import__("_winapi").CreateJunction(src, dst)
    return True

def run(args, env=None, cwd=None, timeout=300, stdin=None):
    return subprocess.run([sys.executable, "-B", *args], env=env, cwd=cwd, input=stdin, capture_output=True,
                          text=True, encoding="utf-8", timeout=timeout)


AUDIT = """import atexit, os, runpy, sys, tempfile
seen, W, T = [], os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND, tempfile.gettempdir()
BASE = (T, os.path.join(T, ".tl_wtest"))   # thăm dò TMPDIR lúc import tl.py: có từ base, mọi lệnh, ngoài write set
sys.addaudithook(lambda e, a: seen.append(e) if (e == "open" and (set(str(a[1] or "")) & set("wax+") or (a[2] or 0) & W)
                 or e.split(".")[0] in ("socket", "subprocess", "urllib", "http") or e in ("os.mkdir", "os.rename",
                 "os.remove", "os.rmdir", "os.truncate", "os.chmod", "os.system")) and str(a and a[0]) not in BASE else None)
atexit.register(lambda: sys.stderr.write("\\nCLI_EFFECTS %s\\n" % sorted(set(seen))))
sys.argv = sys.argv[1:]
sys.path[0] = os.path.dirname(os.path.abspath(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def cli(args, extra=None, home=None):
    """CLI thật trong tiến trình con có audit hook: đo TÁC DỤNG PHỤ thực tế (ghi tệp, mạng, tiến trình con)."""
    home = home or mkdtemp()
    env = {"PATH": os.environ.get("PATH", ""), "HOME": home, "USERPROFILE": home, "PYTHONUTF8": "1"}
    if os.name == "nt":
        env.update({k: os.environ[k] for k in ("SYSTEMROOT", "TEMP", "TMP") if k in os.environ})
    env.update(extra or {})
    p = run(["-c", AUDIT, TL, *args], env, cwd=home)
    p.effects = (re.findall(r"CLI_EFFECTS (.*)", p.stderr) or ["?"])[-1]
    return p


def case(*ids, module=True):
    """Đăng ký ca; module=False chạy được cả trên baseline thiếu env_setup (CLI thật)."""
    def register(fn):
        CASES.append((ids, fn, module))
        return fn
    return register


# ---- ca mô phỏng ----
@case("missing_key_windows", "malformed_payload")
def t_missing_key():
    ctx = mkctx(1, store=None)
    for mode in ("apply", "check"):
        step(ctx, mode, 2, 1, lookups=0, reason="KEY_SOURCE_UNDECLARED")
    step(mkctx(1, pinned={"endpoint": WEB}), "apply", 2, 1, lookups=0, reason="WEBAPP_PIN_UNDECLARED")
    check(not os.path.lexists(tdir(ctx)), "HÀNH VI thiếu nguồn khoá: đích phải không đổi")
    for drop in ("TL_MASTER_KEY", "schema", "operation_id", "TL_WEBAPP", "webapp_deployment"):
        pstep(mkctx(), 1, 4, "PAYLOAD_MALFORMED", drop=(drop,))
    payload = mkctx(1).transport.alias[1]
    pstep(mkctx(), 1, 4, "PAYLOAD_MALFORMED", ttl=10 ** 18)   # TTL không biểu diễn được UTC: rc 4 trước mọi ghi
    for envelope in ({"version": 1}, {"payload": payload}, {"version": 0, "payload": payload}, ["v1"],
                     {0: payload, "version": 1}):   # khoá kiểu lẫn: rc 4 có kiểu, không TypeError
        ctx = mkctx(1)
        ctx.transport.envelope = envelope   # phong bì thiếu trường/sai kiểu: rc 4 có kiểu, không văng ngoại lệ
        step(ctx, "apply", 4, 1, lookups=1, reason="PAYLOAD_MALFORMED")
    check(not EGRESS, "egress thật phải 0: %s" % EGRESS)


@case("bundle_pair_endpoint")
def t_bundle_pair():
    ctx = installed(1, mk=1, mp=1)
    fake, old = ctx.transport, (ctx.transport.alias, ctx.transport.fresh)
    grant(ctx, True)
    pointer = ptr(ctx)
    rows = [(dict(swap={"agent_creds": (None, KEY + "-khac")}), "ok", 4, "BUNDLE_TAG_OR_SCHEMA"),
            (dict(swap={"agent_creds": ("secrets", None)}), "ok", 4, "BUNDLE_TAG_OR_SCHEMA"),
            (dict(TL_WEBAPP="https://khac.invalid/exec"), "ok", 4, "ENDPOINT_MISMATCH"),
            ({}, "denied", 4, "WEBAPP_AUTH_DENIED"), ({}, "timeout", 3, "WEBAPP_TIMEOUT")]
    for pub, auth, rc, why in rows:   # gói 1 luôn đạt; chỉ gói 2/cặp/endpoint sai; v2 nâng cả hai sàn
        fake.auth = auth
        pstep(ctx, 2, rc, why, ke=2, pe=2, mk=2, mp=2, hold=True, **pub)   # freshness tin cậy vẫn trỏ v1
        check(ptr(ctx) == pointer, "HÀNH VI: con trỏ/high-water phải giữ")
        fake.auth, fake.alias, fake.fresh = "ok", old[0], dict(old[1])   # dữ liệu chưa xác thực không nâng chốt:
        step(ctx, "check", 0, lookups=1)                                 # v1 hợp lệ vẫn mở lại, spy đúng 1
        grant(ctx, True)


@case("profile_path", "first_host")
def t_profile():
    shadow = mkdtemp()
    wr(os.path.join(shadow, "tl.py"), b"")
    cfg = {"defaultProfile": "duan", "profiles": {"duan": {}, "DuAn": {}, "hoso": {}}}
    rows = [({}, "khong-co", "PROFILE_UNKNOWN"), ({}, None, "PROFILE_AMBIGUOUS"),
            ({"env": {"TL_PROFILE": "HOSO"}}, None, "PROFILE_UNKNOWN"),
            ({"env": {"TL_REPO": shadow}}, "hoso", "TL_REPO_MISMATCH"), ({"env": {"PATH": shadow}}, "hoso", "TL_PATH_SHADOW")]
    for kw, profile, why in rows:
        step(mkctx(1, config=cfg, **kw), "apply", 2, 1, lookups=0, profile=profile, reason=why)
    ctx = mkctx(1, config=cfg, env={"TL_PROFILE": "hoso", "PATH": os.path.join(CHECKOUT, "scripts")})
    step(ctx, "apply", 0, 1, lookups=1, switches=1)   # TL_PROFILE thắng defaultProfile mơ hồ
    ctx = mkctx(1)
    step(ctx, "apply", 2, None, lookups=0, reason="FIRST_HOST_NEEDS_EXPECT")
    step(ctx, "check", 3, None, lookups=0, reason="UNVERIFIED")   # chưa có khoá: check không tạo, không lookup
    result = step(ctx, "offline", 3, None, lookups=0, reason="OFFLINE_UNVERIFIED")
    check(result["state"]["installed_version"] == 0 and not os.path.lexists(tdir(ctx)), "offline host mới không ghi")
    os.mkdir(tdir(ctx), 0o700)
    wr(rec_path(ctx), M._EMPTY)   # bản ghi hợp lệ nhưng rỗng (high-water 0): vẫn là host mới
    step(ctx, "apply", 2, None, lookups=0, reason="FIRST_HOST_NEEDS_EXPECT")


@case("alias_overlap")
def t_alias():
    ctx = installed(2)
    rows = [(1, 600, "ALIAS_BELOW_HIGH_WATER"), (3, 600, "ALIAS_BEYOND_EXPECT"),
            (2, 601, "SAME_VERSION_DIGEST_MISMATCH")]
    for v, ttl, why in rows:
        ctx.transport.publish(v, ttl=ttl)
        step(ctx, "apply", 4, 2, lookups=1, reason=why)
    step(installed(1), "apply", 3, 2, lookups=1, reason="ALIAS_NOT_YET")   # high-water = alias N-1
    step(mkctx(1), "apply", 3, 2, lookups=1, reason="ALIAS_NOT_YET")       # high-water < alias N-1
    # alias dưới expect nhưng gói lệch hoặc auth bị từ chối: rc 4 thắng rc 3
    ctx = mkctx()
    ctx.transport.publish(1, swap={"agent_creds": ("secrets", None)})
    step(ctx, "apply", 4, 2, lookups=1, reason="BUNDLE_TAG_OR_SCHEMA")
    ctx = mkctx(1)
    ctx.transport.auth = "denied"
    step(ctx, "apply", 4, 2, lookups=1, reason="WEBAPP_AUTH_DENIED")


@case("crash_offline")
def t_crash():
    for point in ("staged", "replaced"):
        ctx = installed(1)
        before = raw(ctx)
        ctx.transport.publish(2, ke=2, pe=2, mk=2, mp=2)
        ctx.fault = fault_at(point, Crash(point))
        try:
            M.setup(ctx, "apply", 2)
            raise Fail("HÀNH VI: phải crash tại " + point)
        except Crash:
            ctx.fault = no_fault
            ctx.broker = M.Broker()   # tiến trình chết: broker mới, cổng đóng
        view = M.read_projection(ctx.projection)
        if point == "staged":
            check(raw(ctx) == before, "HÀNH VI crash trước replace: bản ghi trước phải nguyên")
        else:
            fresh = ptr(ctx) == (2, 2, 2, 2, 2) and json.loads(raw(ctx))["receipt"] is None
            check(fresh and (view["installed_version"], view["verified_version"]) == (2, None),
                  "HÀNH VI crash sau replace: số/sàn/installed mới, verified null")
        step(ctx, "check", 3, lookups=1)
        step(ctx, "apply", 0, 2, lookups=1, switches=int(point == "staged"))   # retry: chỉ hoàn thiện readback
        grant(ctx, True)
    good = json.loads(raw(installed(1)))
    malformed = [{"schema": M.RECORD_SCHEMA}, dict(good, active=dict(good["active"], version=0), installed_version=0),
                 dict(good, high_water=0), dict(good, receipt={"version": 1}), dict(good, min_key_epoch=5)]
    for rec in malformed:
        ctx = installed(1)
        wr(rec_path(ctx), rec)
        for mode in ("check", "apply"):
            step(ctx, mode, 5, 1, lookups=0, reason="RECORD_UNVERIFIABLE")
    NOTES.append(("crash_offline.agent_principal", "agent không mở được file quyền cần principal OS riêng (tích hợp)"))


def _hold_exclusive(path):
    """Process thật cùng principal loader mở bản ghi với share mode 0 để replace gặp sharing violation."""
    code = "import _winapi,sys\n_winapi.CreateFile(sys.argv[1],0x80000000,0,0,3,0,0)\nprint('held',flush=True)\nsys.stdin.read()\n"
    holder = subprocess.Popen([sys.executable, "-c", code, path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    check(holder.stdout.readline().strip() == "held", "holder không giữ được handle")
    return holder


def _blocked_v1(ctx, why="ALIAS_BELOW_HIGH_WATER"):
    for mode, expect in (("check", None), ("apply", 1)):
        step(ctx, mode, 4, expect, lookups=1, reason=why)
        grant(ctx, False, "REVOKED")


def _revoked_write_blocked(native):
    """v2 nâng sàn trên v1, replace thất bại vì sharing; freshness và alias trễ nên chỉ chốt trong broker chặn."""
    ctx = installed(1)
    grant(ctx, True)   # authority v1 đã xác minh: deny sau đó không phải do chưa từng mở
    fake = ctx.transport
    old_alias, old_fresh, before, lookups = fake.alias, dict(fake.fresh), raw(ctx), fake.lookups
    fake.publish(2, ke=2, pe=2, mk=2, mp=2)
    new_alias, new_fresh = fake.alias, dict(fake.fresh)
    fake.fresh = old_fresh
    holders = []

    def at_write(point):   # Windows thật: process khác giữ bản ghi ngay sau khi stage xong; nơi khác: mô phỏng
        if point == "staged" and native and not holders:
            holders.append(_hold_exclusive(rec_path(ctx)))
        if point == "replace" and not native:
            raise sharing_error()
    ctx.fault = at_write
    try:
        result = M.setup(ctx, "apply", 2)
    finally:
        for holder in holders:
            holder.stdin.close()
            holder.wait(60)
    ctx.fault = no_fault
    grant(ctx, False, "REVOKED")   # spy trước: state cũ còn nguyên nhưng credential đã bị sàn mới thu hồi
    got = (result["rc"], result["switches"], fake.lookups - lookups, raw(ctx) == before)
    check(got == (3, 0, 1, True), "HÀNH VI sharing: (rc, switch, lookup, bản ghi trước nguyên) = %s" % (got,))
    check((result["detail"] or {}).get("winerror") in M.WIN_SHARING_ERRORS,
          "HÀNH VI sharing: cần lỗi sharing Win32 tường minh, không phải lỗi ghi chung: %s" % result)
    reason_is("SHARING_VIOLATION", result["reason"], "setup sharing")
    fake.alias = old_alias   # alias/freshness cũ không được mở lại chốt
    _blocked_v1(ctx)
    fake.alias, fake.fresh = new_alias, new_fresh   # phục hồi hợp lệ ở v2 mở lại được
    step(ctx, "apply", 0, 2, lookups=1, switches=1)
    grant(ctx, True)


def _source_revocation():
    """Nguồn báo thu hồi v1 hoặc nâng một sàn khi sàn kia lùi; chỉ version mới đáp ứng mọi sàn mới phục hồi."""
    for bad, why in (({"revoked": True}, "REVOKED"), ({"min_key_epoch": 0, "min_pair_epoch": 2}, "FLOOR_LOWERED")):
        ctx = installed(1, mk=1, mp=1)
        fake, good = ctx.transport, dict(ctx.transport.fresh)
        grant(ctx, True)
        fake.fresh = dict(good, **bad)
        grant(ctx, False, "REVOKED")
        fake.fresh = good
        _blocked_v1(ctx, why)
        pstep(ctx, 2, 0, None, ke=2, pe=2, mk=1, mp=2)
        grant(ctx, True)


def _setup_revocation():
    """Cập nhật hợp lệ vượt expect hoặc sàn lùi/anh em tăng vẫn chốt thu hồi; alias cũ không mở lại v1."""
    for pub, expect, why in ((dict(ke=2, pe=2, mk=2, mp=2), 1, "ALIAS_BEYOND_EXPECT"),
                             (dict(ke=2, pe=2, mk=0, mp=2), 2, "FLOOR_LOWERED")):
        ctx = installed(1, mk=1, mp=1)
        fake = ctx.transport
        old = fake.alias, dict(fake.fresh)
        grant(ctx, True)
        fake.publish(2, **pub)
        fake.fresh = old[1]   # freshness còn trễ: chỉ chốt của setup chặn được
        step(ctx, "apply", 4, expect, lookups=1, reason=why)
        grant(ctx, False, "REVOKED")
        fake.alias = old[0]
        _blocked_v1(ctx)
        pstep(ctx, 3, 0, None, ke=3, pe=3, mk=2, mp=2)   # phục hồi hợp lệ: version mới đáp ứng mọi sàn đã chốt
        grant(ctx, True)


def _restart_revocation():
    """R2 sau restart subprocess thật trên v1 (mk=1,mp=1): v2 không nâng sàn không khoá oan; v2 nâng sàn phải chặn."""
    ctx = installed(1, mk=1, mp=1)
    grant(ctx, True)
    cases = [(dict(ke=2, pe=2, mk=1, mp=1), "apply", 1, 4, "ALIAS_BEYOND_EXPECT", False),
             (dict(ke=2, pe=2, mk=1, mp=1), "check", None, 3, "UPDATE_PENDING", False),
             (dict(ke=2, pe=2, mk=0, mp=1), "apply", 2, 4, "FLOOR_LOWERED", False),
             (dict(ke=2, pe=2, mk=1, mp=1), "grant", None, 0, "STALE", False),
             (dict(ke=2, pe=2, mk=2, mp=1), "apply", 1, 4, "ALIAS_BEYOND_EXPECT", True),
             (dict(ke=2, pe=2, mk=0, mp=2), "apply", 2, 4, "FLOOR_LOWERED", True),
             (dict(ke=2, pe=2, mk=2, mp=1), "grant", None, 0, "REVOKED", True)]
    rows, _ = restart(ctx, r2=[(pub, mode, exp) for pub, mode, exp, _, _, _ in cases])
    for (_, mode, exp, want_rc, want_why, revoked), (r_bad, r_chk, r_gr, fwds) in zip(cases, rows):
        if mode == "grant":
            check(not r_bad["allow"], "HÀNH VI R2 grant sau restart phải deny: %s" % r_bad)
        else:
            check(r_bad["rc"] == want_rc, "HÀNH VI R2 sau restart %s/%s: %s" % (mode, exp, r_bad))
        reason_is(want_why, r_bad["reason"], "R2 bad " + mode)
        want = (4, False, []) if revoked else (0, True, [["webapp", r_gr["seq"]]])
        got = (r_chk["rc"], r_gr["allow"], fwds)
        check(got == want, "HÀNH VI R2 sau restart revoked=%s: có %s, cần %s (%s %s)" % (revoked, got, want, r_chk, r_gr))
        reason_is("ALIAS_BELOW_HIGH_WATER" if revoked else "VERIFIED", r_chk["reason"], "R2 check")
        reason_is("REVOKED" if revoked else "ALLOW", r_gr["reason"], "R2 grant")

def _win_handles():
    """Windows native P6: _Dir chỉ đọc không mở GENERIC_WRITE; stage giữ handle không chia sẻ WRITE tới replace."""
    import ctypes, msvcrt
    d, flush = mkdtemp(), ctypes.WinDLL("kernel32", use_last_error=True).FlushFileBuffers
    flush.argtypes, flush.restype = [ctypes.c_void_p], ctypes.c_int
    for writable in (True, False):
        pin = M._Dir(d, writable=writable)
        try:
            ctypes.set_last_error(0)
            ok, err = bool(flush(msvcrt.get_osfhandle(pin.fd))), ctypes.get_last_error()
            check(M._ident(os.fstat(pin.fd)) == M._ident(os.lstat(d)) and ((ok and M._flush_dir(mkctx(), pin) == "fsync-dir") if writable else (not ok and err == 5)),
                  "HÀNH VI Windows _Dir %s: %s (err=%d)" % (("ghi", "flush phải đạt", err) if writable else ("chỉ đọc", "không được mở GENERIC_WRITE / ERROR_ACCESS_DENIED", err)))
        finally:
            os.close(pin.fd)
    ctx, probed = installed(1), []
    def probe_stage(name):
        if name == "replace" and not probed:
            p = os.path.join(tdir(ctx), [n for n in os.listdir(tdir(ctx)) if n.startswith(M.STAGE_PREFIX)][0])
            try:
                with open(p, "r+b"):
                    raise Fail("HÀNH VI stage Windows: handle stage phải còn giữ tới replace")
            except PermissionError:
                probed.append(p)
    ctx.transport.publish(2)
    ctx.fault = probe_stage
    step(ctx, "apply", 0, 2, lookups=1, switches=1)
    check(len(probed) == 1, "HÀNH VI stage Windows: phải kiểm handle stage tại replace")

WIN_ONLY_REASON = "cần Windows native M3/M4: process cùng principal loader giữ handle bản ghi"
@case("windows_sharing")
def t_win_sharing():
    if os.name != "nt":
        raise NotRun(WIN_ONLY_REASON)
    _revoked_write_blocked(native=True)
    _win_handles()

@case("grant_after_revocation")
def t_grant_revoked():
    _revoked_write_blocked(native=False)
    _source_revocation()
    _setup_revocation()
    _restart_revocation()

def child_restart():
    spec = json.loads(sys.stdin.read())   # kênh riêng qua stdin: không artifact nào chứa payload
    bundles = {fid: bytes.fromhex(blob) for fid, blob in spec["bundles"].items()}
    if spec.get("r2"):
        out = []
        for pub, mode, expect in spec["r2"]:
            fake = Fake()   # mỗi ca một Broker + spy mới hoàn toàn sau restart
            fake.alias, fake.bundles = (spec["version"], spec["payload"].encode()), dict(bundles)
            v1_alias, v1_fresh = fake.alias, dict(spec["fresh"])
            ctx = M.Context(**ctx_args(spec["base"], spec["root"], fake, clock=Clock(spec["now"])))
            fake.publish(2, **pub)
            if mode == "grant":   # sau restart, grant gặp freshness v2 trước khi quay về v1
                r_bad = M.grant(ctx, "webapp", ctx.session)
            else:
                fake.fresh = v1_fresh
                r_bad = M.setup(ctx, mode, expect=expect)
            fake.alias, fake.fresh = v1_alias, v1_fresh
            out.append([r_bad, M.setup(ctx, "check"), M.grant(ctx, "webapp", ctx.session), fake.forwards])
        print(json.dumps({"steps": out, "forwards": []}))
        return 0
    fake = Fake()   # spy mới đếm từ 0; không thừa hưởng RAM hay quyết định cũ
    fake.alias, fake.bundles = (spec["version"], spec["payload"].encode()), bundles
    ctx = M.Context(**ctx_args(spec["base"], spec["root"], fake, clock=Clock(spec["now"])))
    steps = [M.grant(ctx, "webapp", ctx.session)]   # freshness không xác minh được
    fake.fresh = spec["fresh"]   # online ổn nhưng tiến trình CHƯA xác minh lại; rồi check online; rồi cấp
    steps += [M.grant(ctx, "webapp", ctx.session), M.setup(ctx, "check"), M.grant(ctx, "webapp", ctx.session)]
    print(json.dumps({"steps": steps, "forwards": fake.forwards}))
    return 0

def restart(ctx, r2=None):
    fake = ctx.transport
    spec = {"root": ctx.root, "base": ctx.temp_base, "now": ctx.clock(), "version": fake.alias[0],
            "payload": fake.alias[1].decode(), "fresh": fake.fresh, "r2": r2,
            "bundles": {fid: blob.hex() for fid, blob in fake.bundles.items()}}
    child = run([__file__, "--checkout", CHECKOUT, "--restart-child"], stdin=json.dumps(spec))
    check(child.returncode == 0, "restart child lỗi: " + child.stderr[-500:])
    data = json.loads(child.stdout)
    return data["steps"], data["forwards"]

@case("fresh_allow")
def t_fresh_allow():
    ctx = installed(1, mk=1, mp=1)
    grant(ctx, True)   # ca dương: readback N còn hạn, epoch hợp lệ ⇒ spy nhận đúng 1
    fake = ctx.transport
    steps, forwards = restart(ctx)
    check(not steps[0]["allow"] and not steps[1]["allow"], "HÀNH VI restart: receipt cũ không mở quyền: %s" % steps)
    check(steps[2]["rc"] == 0 and steps[3]["allow"] and forwards == [["webapp", steps[3]["seq"]]],
          "HÀNH VI restart: xác minh online lại rồi mới allow, spy đúng 1: %s %s" % (steps, forwards))
    reason_is("UNVERIFIED", steps[0]["reason"], "restart grant 1")
    good = dict(fake.fresh)
    rows = [({"digest": "0" * 64}, "STALE"), ({"version": 2}, "STALE"),
            ({"digest": "0" * 64, "min_key_epoch": 5}, "STALE"),
            ({"min_key_epoch": 0}, "FLOOR_REGRESSION"), ({"min_pair_epoch": 0}, "FLOOR_REGRESSION"),
            ({"version": "1"}, "UNVERIFIED"), ({"target": "khac"}, "UNVERIFIED"),
            ({"version": 0, "min_key_epoch": 99, "min_pair_epoch": 99}, "UNVERIFIED"),
            ({"version": True, "min_key_epoch": 99}, "UNVERIFIED"), ({"min_key_epoch": -1, "min_pair_epoch": 99}, "UNVERIFIED"),
            ({"digest": "g" * 64, "min_key_epoch": 99}, "UNVERIFIED"), ({"extra": 1, "min_key_epoch": 99}, "UNVERIFIED")]
    for edit, why in rows:
        fake.fresh = good
        step(ctx, "check", 0, lookups=1)
        grant(ctx, True)   # đối chứng dương trước mỗi biến thể
        fake.fresh = dict(good, **edit)
        grant(ctx, False, why)
    fake.fresh = good
    step(ctx, "check", 0, lookups=1)
    grant(ctx, True)   # đối chứng dương sau biến thể cuối: không rò sàn vào broker.seen
    ctx2 = installed(1, mk=1, mp=1)
    ctx2.broker = M.Broker()   # sau restart (seen.version==0): version 0 phải UNVERIFIED, không va sentinel -> STALE
    f2 = dict(ctx2.transport.fresh)
    ctx2.transport.fresh = dict(f2, version=0, min_key_epoch=99, min_pair_epoch=99)
    grant(ctx2, False, "UNVERIFIED", where="V2 version=0 sau restart")
    ctx2.transport.fresh = f2
    step(ctx2, "check", 0, lookups=1)
    grant(ctx2, True)
    _grant_races(ctx)


def _grant_races(ctx):
    """Freshness/forward không được làm cũ quyết định hay treo giữ khoá quá hạn; nhả khoá cho writer."""
    fake, clock = ctx.transport, ctx.clock
    t0 = clock.t
    rows = [(lambda: setattr(clock, "t", t0 + 601), "RECEIPT_INVALID"), (lambda: setattr(clock, "t", t0 + 5), "RECEIPT_INVALID"),
            (lambda: M.setup(ctx, "offline"), "OFFLINE_UNVERIFIED")]
    for hook, why in rows:
        clock.t = t0 + 10
        step(ctx, "check", 0, lookups=1)
        grant(ctx, True)
        fake.hook = hook
        grant(ctx, False, why)
    _expiry_at_effect()
    deadline, M.IO_DEADLINE = M.IO_DEADLINE, 0.3
    try:
        check(deadline == 2.0, "HÀNH VI G4: mặc định IO_DEADLINE phải 2.0s: %r" % (deadline,))
        # freshness/forward treo trước, sau hoặc bên trong biên effect (cả webapp/provider): cắt đúng hạn, không retry
        for stalled, why, op in (("freshness", "UNVERIFIED", "webapp"), ("forward", "DISPATCH_NOT_STARTED", "webapp"),
                                 ("sent", "DISPATCH_UNCONFIRMED", "webapp"), ("inside", "DISPATCH_UNCONFIRMED", "webapp"), ("inside", "DISPATCH_UNCONFIRMED", "provider")):
            release, fake.tried = threading.Event(), threading.Event()
            clock.t = t0 + 10
            step(ctx, "check", 0, lookups=1)
            fake.hook = functools.partial(release.wait, 10) if stalled == "freshness" else None
            fake.stall, fake.after, fake.inside = (release if stalled == s else None for s in ("forward", "sent", "inside"))
            started, before = time.monotonic(), len(fake.forwards)
            decision = M.grant(ctx, op, ctx.session)
            sent = [[op, decision["seq"]]] if stalled in ("sent", "inside") else []
            check(not decision["allow"] and fake.forwards[before:] == sent, "HÀNH VI grant %s: %s, chỉ phần đã bắt đầu đúng hạn: %s" % (stalled, SPY, decision))
            reason_is(why, decision["reason"], "grant " + stalled)
            check(time.monotonic() - started < 2, "HÀNH VI grant: %s treo phải bị cắt ở hạn chót" % stalled)
            step(ctx, "apply", 0, 1, lookups=1)   # khoá OS và mutex quyết định đã nhả: writer không bị chặn
            release.set()
            check(stalled == "freshness" or fake.tried.wait(10), "transport được thả phải chạy tới gate")
            check(fake.forwards[before:] == sent, "HÀNH VI gửi muộn/retry sau khi grant trả về: %s" % fake.forwards[before:])
            fake.stall = fake.after = fake.inside = None
        bounded, M._bounded = M._bounded, lambda call, *args: call(*args)   # bên gọi KHÔNG cắt theo giờ:
        try:                                                                 # chỉ hạn chót tại biên effect chặn
            step(ctx, "check", 0, lookups=1)
            fake.pre, before = functools.partial(time.sleep, 0.5), len(fake.forwards)
            decision = M.grant(ctx, "provider", ctx.session)
            check(not decision["allow"] and fake.forwards[before:] == [], "HÀNH VI hạn chót tại biên effect: %s: %s" % (SPY, decision))
            reason_is("DISPATCH_NOT_STARTED", decision["reason"], "hạn chót tại biên effect")
        finally:
            M._bounded, fake.pre = bounded, None
        _gate_validation_races()
    finally:
        M.IO_DEADLINE = deadline
    check(M.IO_DEADLINE == 2.0, "HÀNH VI G4: sau phục hồi IO_DEADLINE phải 2.0s: %r" % (M.IO_DEADLINE,))
    for op in M.OPS:
        _g4_park_case(op, False)

def _spy_joins(joins, workers=None, barrier=None):
    class _JoinSpy(threading.Thread):
        def start(self):
            self._park = bool(barrier and barrier[0][0])
            return super().start()
        def join(self, timeout=None):
            joins.append(timeout)
            if self._park:
                self._park = False
                check(barrier[1].wait(5), "HÀNH VI G4: barrier timeout")
                barrier[2][0] = 100.0 + M.IO_DEADLINE + 0.1
            else:
                super().join(timeout)
            if workers is not None and self.is_alive():
                workers.append(self)
    return type("_Thr", (), {"Thread": _JoinSpy, "__getattr__": lambda self, n: getattr(threading, n)})()

def _g4_park_case(op, barrier):
    o_time, o_thr, o_rec = M.time, M.threading, M._recheck_reason
    ctx, mono, armed, ready, dl = installed(1, ttl=3), [100.0], [False], [False], M.IO_DEADLINE
    fake, fixed, ent, rel = ctx.transport, types.SimpleNamespace(monotonic=lambda: mono[0]), threading.Event(), threading.Event()
    ev, early, held, joins, workers = [], [False], [], [], []
    def lstat_park(p):
        if armed[0]:
            armed[0] = False
            ev.append("worker_enter")
            ent.set()
            early[0] = not rel.wait(6)
            ev.append("worker_unblocked")
        return os.lstat(p)
    def rec_wrap(c, p):
        held.append(p)
        try:
            return o_rec(c, p)
        finally:
            ev.append("worker_done")
    pins_live = lambda: len(held) == 1 and held[0]._closing and held[0]._users == 1 and held[0].pins and all(os.fstat(p.fd) for p in held[0].pins.values())
    M.threading = _spy_joins(joins, workers, (ready, ent, mono) if barrier else None)
    M._recheck_reason, ctx.lstat, fake.tried, fake.pre = rec_wrap, lstat_park, threading.Event(), functools.partial(armed.__setitem__, 0, True)
    M.time, fake.hook = (fixed, functools.partial(ready.__setitem__, 0, True)) if barrier else (o_time, None)
    started, before, (lo, hi) = time.monotonic(), len(fake.forwards), ((0.2, 2.0) if dl < 1.0 else (1.8, 4.0))
    try:
        dec = M.grant(ctx, op, ctx.session)
        dt = time.monotonic() - started
        ev.append("terminal")
        check(ent.is_set() and not early[0] and "worker_done" not in ev and not dec["allow"] and fake.forwards[before:] == [] and dec["reason"] == "DISPATCH_NOT_STARTED" and (barrier or lo <= dt < hi) and joins and all(t == dl for t in joins), "HÀNH VI G4 %s cắt hạn chót: dt=%.3f joins=%s %s: %s" % (op, dt, joins, SPY, dec))
        check(pins_live(), "HÀNH VI G4 %s: handle còn dùng" % op)
        M.time, M.threading, M._recheck_reason, ctx.lstat, fake.pre = o_time, o_thr, o_rec, os.lstat, None
        step(ctx, "apply", 0, 1, lookups=1)
        ev.append("writer_done")
        check(not early[0] and "worker_done" not in ev and pins_live(), "HÀNH VI G4 %s: handle còn dùng" % op)
        M.time = fixed if barrier else o_time
        rel.set()
        check(len(workers) == 1 and fake.tried.wait(5), "HÀNH VI G4 %s: timeout hạ tầng" % op)
        threading.Thread.join(workers[0], 5)
        check(not workers[0].is_alive() and not early[0] and not held[0].pins and held[0]._users == 0 and fake.forwards[before:] == [], "HÀNH VI G4 %s: gửi muộn/rò handle" % op)
        check(ev == ["worker_enter", "terminal", "writer_done", "worker_unblocked", "worker_done"], "HÀNH VI G4 %s trật tự sai: %s" % (op, ev))
        if not barrier and dl >= 1.0:
            M.threading, fake.pre, joins[:] = _spy_joins(joins), functools.partial(time.sleep, 0.45), []
            dec2 = M.grant(ctx, op, ctx.session)
            check(dec2["allow"] and dec2["reason"] == "ALLOW" and fake.forwards[before:] == [[op, dec2["seq"]]] and joins and all(t == dl for t in joins), "HÀNH VI G4 mặc định 2s %s: %s %s" % (op, joins, dec2))
    finally:
        rel.set()
        ent.is_set() and fake.tried.wait(2)
        for w in workers:
            threading.Thread.join(w, 2)
        M.time, M.threading, M._recheck_reason, ctx.lstat, fake.pre = o_time, o_thr, o_rec, os.lstat, None

def _gate_validation_races():
    o_time = M.time
    for op in M.OPS:
        ctx, mono, armed, hits = installed(1, ttl=3), [100.0], [False], [0]
        fake, t0, arm = ctx.transport, ctx.clock.t, functools.partial(armed.__setitem__, 0, True)
        M.time = types.SimpleNamespace(monotonic=lambda: mono[0])
        try:
            for allow, why, act in ((False, "DISPATCH_NOT_STARTED", lambda: mono.__setitem__(0, 100.0 + M.IO_DEADLINE + 0.1)), (False, "RECEIPT_INVALID", lambda: (mono.__setitem__(0, 100.1), setattr(ctx.clock, "t", t0 + 4))), (True, "ALLOW", lambda: mono.__setitem__(0, 100.0 + M.IO_DEADLINE - 0.1))):
                mono[0], ctx.clock.t, hits[0], fake.pre = 100.0, t0, 0, None
                step(ctx, "check", 0, lookups=1)
                ctx.lstat, fake.pre, before = (lambda p, a=act: (armed.__setitem__(0, False), hits.__setitem__(0, hits[0] + 1), a(), os.lstat(p))[3] if armed[0] else os.lstat(p)), arm, len(fake.forwards)
                dec = M.grant(ctx, op, ctx.session)
                check(hits[0] == 1 and dec["allow"] == allow and fake.forwards[before:] == ([[op, dec["seq"]]] if allow else []) and dec["reason"] == why, "HÀNH VI G3 %s/%s: %s: %s" % (op, why, SPY, dec))
        finally:
            M.time, ctx.lstat, fake.pre = o_time, os.lstat, None
        _g4_park_case(op, True)
        _g4_park_case(op, False)


def _expiry_at_effect():
    """Receipt TTL 3 giây, đồng hồ tới giây 4 (hoặc lùi) NGAY trước biên effect: deny, 0 gửi; rồi ca dương spy 1."""
    for op, shift in ((o, s) for o in M.OPS for s in (4, -1)):
        ctx = installed(1, ttl=3)
        fake, t0 = ctx.transport, ctx.clock.t
        fake.pre = functools.partial(setattr, ctx.clock, "t", t0 + shift)
        decision = M.grant(ctx, op, ctx.session)
        check(not decision["allow"] and fake.forwards == [], "HÀNH VI hết hạn tại effect: %s %s" % (SPY, decision))
        reason_is("RECEIPT_INVALID", decision["reason"], "hết hạn tại effect %s %+d" % (op, shift))
        fake.pre, ctx.clock.t = None, t0
        step(ctx, "check", 0, lookups=1)
        decision = M.grant(ctx, op, ctx.session)
        check(decision["allow"] and fake.forwards == [[op, decision["seq"]]], "HÀNH VI ca dương %s: %s" % (op, decision))

@case("cache_receipt")
def t_cache():
    ctx = installed(1)
    good, t0 = raw(ctx), ctx.clock.t
    rows = [({}, t0 + 601), ({}, t0 - 5), ({"version": 7}, t0), (None, t0), ({"target": "khac"}, t0),
            ({"principal": "agent"}, t0), ({"phase": "agent"}, t0), ({"session": "khac"}, t0)]
    def put(rec):   # harness đóng vai loader: ghi bản ghi VÀ ký lại bằng chứng bền, chỉ phép kiểm receipt còn lại
        wr(rec_path(ctx), rec)
        st = os.stat(rec_path(ctx))
        wr(os.path.join(tdir(ctx), M.PROOF), {"record_sha256": hashlib.sha256(raw(ctx)).hexdigest(),
                                             "record_ident": [st.st_dev, st.st_ino]})
    for edit, now in rows:
        put(good)
        ctx.clock.t = t0
        step(ctx, "check", 0, lookups=1)
        grant(ctx, True)
        rec = json.loads(good)
        rec["receipt"] = None if edit is None else dict(rec["receipt"], **edit)
        put(rec)
        ctx.clock.t = now
        step(ctx, "check", 3, lookups=1, reason="RECEIPT_INVALID")
    ctx.clock.t = t0
    for edit in ({"version": True}, {"version": 1.0}, {"checked_at": "x"}, {"auth": 1},
                 {"checked_at": "1969-01-01T00:00:00Z"}):   # sai kiểu / trước 1970 (V3), proof hợp lệ
        put(dict(json.loads(good), receipt=dict(json.loads(good)["receipt"], **edit)))
        step(ctx, "check", 5, lookups=0, reason="RECORD_UNVERIFIABLE")
    put(good)
    step(ctx, "check", 0, lookups=1)
    grant(ctx, False, "WRONG_SCOPE", session="phien-khac")
    for mode in ("check", "apply"):   # hết hạn TRONG lần readback cuối, sau mọi mẫu đồng hồ cũ: không mở cổng
        ctx = installed(1)
        ctx.fault = lambda name, c=ctx.clock, t=ctx.clock.t: setattr(c, "t", t + 601) if name == "readback" else None
        step(ctx, mode, 3, 1, lookups=1, reason="RECEIPT_INVALID")
    for mode, delta in (("check", 601), ("check", -5), ("apply", 601), ("apply", -5)):
        ctx = installed(1) if mode == "check" else mkctx(1)
        clock, t0 = ctx.clock, ctx.clock.t
        def drifting(clock=clock, t0=t0, delta=delta):
            now, clock.t = clock.t, t0 + delta
            return now
        ctx.clock = drifting   # đồng hồ đổi GIỮA lúc lập receipt và lúc mở cổng: setup không được báo rc 0
        step(ctx, mode, 3, 1, lookups=1, switches=int(mode == "apply"), reason="RECEIPT_INVALID")
        ctx.clock = clock
        stored = (json.loads(raw(ctx))["receipt"] is None, M.read_projection(ctx.projection)["verified_version"])
        check(mode == "check" or stored == (True, None), "HÀNH VI pending sau switch: receipt/bản chiếu phải null")

@case("loader_boundary")
def t_boundary():
    ctx = installed(1)
    fake, before, home = ctx.transport, raw(ctx), mkdtemp()
    lookups = fake.lookups
    env = {"PATH": os.environ.get("PATH", ""), "HOME": home, **{k: os.environ[k] for k in ("SYSTEMROOT",) if os.name == "nt"}}
    child = run([__file__, "--checkout", CHECKOUT, "--agent-child", ctx.projection], env)
    view = json.loads(child.stdout or "{}")
    shown = (view.get("installed_version"), view.get("verified_version"))
    check(child.returncode == 0 and set(view) == set(M.PROJECTION_KEYS) and shown == (1, 1),
          "agent chỉ thấy metadata an toàn: %s %s" % (view, child.stderr[-300:]))
    check(not leaked(child.stdout + child.stderr + json.dumps(env)) and not leaked(rd(ctx.projection)), "sentinel lộ phía agent")
    check(raw(ctx) == before and fake.lookups == lookups and os.listdir(home) == [], "agent không ghi state, không gọi store")
    source = rd(os.path.join(CHECKOUT, "scripts", "tl_core", "env_setup.py")).decode("utf-8")
    check("os.environ" not in source and "getenv" not in source, "module không được tự dò env/token")
    modes = [stat.S_IMODE(os.stat(path).st_mode) & 0o077 for path in (tdir(ctx), rec_path(ctx))]
    check(os.name != "posix" or modes == [0, 0], "bản ghi quyền phải chỉ principal loader: %s" % modes)

@case("newer_local_state", "wrong_principal", "legacy_writer")
def t_native():
    nat = os.path.join(mkdtemp(), "auth.json")
    native = {"account_id": "acct-1", "issuer": "https://issuer.invalid", "last_refresh": "2030-01-01T00:00:00Z"}
    ctx = mkctx(native_auth=nat)
    rows = [(1, native, 0), (2, native, 0), (3, dict(native, account_id="khac"), 4), (3, dict(native, issuer="khac"), 4)]
    INPUTS.add(nat + ".snapshot")
    for v, auth, rc in rows:
        wr(nat, auth)
        wr(nat + ".snapshot", dict(native, last_refresh="20%d-06-01T00:00:00Z" % (31 if v == 1 else 29), refresh_token=SENT))
        want = rd(nat)
        pstep(ctx, v, rc, "NATIVE_IDENTITY_MISMATCH" if rc else None)
        check(rd(nat) == want, "HÀNH VI: auth native phải giữ nguyên (v%d)" % v)
    wr(nat, {})   # auth rỗng và hồ sơ đích rỗng không phải "cùng danh tính"
    pstep(mkctx(native_auth=nat, dossier={}), 1, 4, "NATIVE_IDENTITY_MISMATCH")
    ctx = installed(1)
    bundles, fid = ctx.transport.bundles, ctx.transport.publish(2)["TL_SECRETS_FILEID"]
    bundles[fid] = bundles[fid][:-1] + bytes([bundles[fid][-1] ^ 1])   # writer cũ sửa ciphertext sau khi chốt digest
    step(ctx, "apply", 4, 2, lookups=1, reason="BUNDLE_HASH_MISMATCH")

@case("recovered_bundle", "revoked_bundle")
def t_recovery():
    ctx = installed(1)   # intent v2 (epoch 2) abandoned; bản thay v3 có khoá/cặp mới, nâng hai sàn
    pstep(ctx, 3, 0, None, ke=3, pe=3, mk=3, mp=3)
    grant(ctx, True)
    rows = [(dict(ke=2, pe=2, mk=2, mp=2), "FLOOR_LOWERED"), (dict(ke=2, pe=3, mk=3, mp=3), "EPOCH_BELOW_FLOOR"),
            (dict(ke=3, pe=2, mk=3, mp=3), "EPOCH_BELOW_FLOOR"), (dict(ke=4, pe=4, mk=1, mp=3), "FLOOR_LOWERED")]
    for pub, why in rows:
        pstep(ctx, 4, 4, why, **pub)
    check(ptr(ctx) == (3, 3, 3, 3, 3), "HÀNH VI: không hạ sàn, không switch")

def _set_agent_w(path, writable, mode):
    (AGENT_W.add if writable else AGENT_W.discard)(path) if os.name == "nt" else os.chmod(path, mode)


@case("unsafe_state")
def t_unsafe():
    ctx = mkctx(1, target=".." + os.sep + "thoat")
    step(ctx, "apply", 5, 1, lookups=0, reason="UNSAFE_PATH")
    check(not os.path.lexists(os.path.join(ctx.temp_base, "thoat")), "traversal không được tạo gì")
    step(mkctx(1, temp_base=mkdtemp()), "apply", 5, 1, lookups=0, reason="UNSAFE_PATH")   # root ngoài vùng tạm
    elsewhere = mkdtemp()
    ctx = mkctx(1)
    if link(elsewhere, tdir(ctx)):
        step(ctx, "apply", 5, 1, lookups=0, reason="UNSAFE_LINK")
        check(os.listdir(elsewhere) == [], "HÀNH VI: không được ghi qua link")
    else:
        NOTES.append(("unsafe_state.symlink", "nền này không tạo được symlink"))
    for path_of, mode in ((lambda c: c.root, 0o777), (tdir, 0o777), (rec_path, 0o666)):
        ctx = installed(1)
        before = raw(ctx)
        _set_agent_w(path_of(ctx), True, mode)
        ctx.transport.publish(2)
        for m in ("check", "apply"):
            step(ctx, m, 5, 2, lookups=0, reason="AGENT_WRITABLE_STATE")
        check(raw(ctx) == before, "HÀNH VI: bản ghi phải không đổi")
    _unsafe_projection()
    _unsafe_durability()


def _unsafe_projection():
    escape = mkctx(1, projection=os.path.join(SESSION, "thoat-view.json"))
    step(escape, "apply", 5, 1, lookups=0, reason="UNSAFE_PROJECTION")
    check(not os.path.lexists(escape.projection), "bản chiếu ngoài vùng tạm không được tạo")
    ctx = mkctx(1)
    ctx.projection = os.path.join(ctx.root, "view.json")
    step(ctx, "apply", 5, 1, lookups=0, reason="UNSAFE_PROJECTION")
    ctx = mkctx(1)
    ctx.projection = os.path.join(ctx.temp_base, "vang", "view.json")   # thiếu thư mục cha projection
    step(ctx, "apply", 5, 1, lookups=0, reason="UNSAFE_PROJECTION")
    victim = os.path.join(mkdtemp(), "victim.json")
    wr(victim, b"giu-nguyen")
    ctx = mkctx(1)
    if not link(victim, ctx.projection, directory=False):
        NOTES.append(("unsafe_state.projection_link", "nền này không tạo được symlink tệp"))
        return
    step(ctx, "apply", 5, 1, lookups=0, reason="UNSAFE_LINK")
    check(rd(victim) == b"giu-nguyen", "HÀNH VI: không được ghi qua link bản chiếu")


def _unsafe_durability():
    eio = OSError(5, "I/O (mô phỏng)")
    ctx = mkctx(1)   # lần cài đầu: barrier mục đích trong root lỗi ⇒ rc 5 trước khoá/lookup; retry flush LẠI root
    ctx.fault = fault_at("sync-root", eio)
    step(ctx, "apply", 5, 1, lookups=0, reason="DURABILITY_UNVERIFIED")
    ctx.fault = (hits := []).append
    step(ctx, "apply", 0, 1, lookups=1, switches=1)
    check(hits.count("sync-root") == 1, "HÀNH VI sync-root: retry phải flush lại mục đích trong root: %s" % hits)
    # (điểm, lần thứ, switch đã xảy ra, lookup, rc check ngay sau): flush thư mục trước khoá · flush stage ·
    # barrier sau replace version (receipt null) · barrier sau replace receipt (receipt đầy đủ đã thấy được)
    rows = [("sync-dir", 1, 0, 0, 3), ("sync-file", 1, 0, 1, 3), ("sync-dir", 2, 1, 1, 3), ("sync-dir", 3, 1, 1, 5)]
    for point, nth, switched, lookups, check_rc in rows:
        ctx = installed(1)
        ctx.transport.publish(2)
        ctx.fault = fault_at(point, eio, nth)
        step(ctx, "apply", 5, 2, lookups=lookups, switches=switched, reason="DURABILITY_UNVERIFIED")
        ctx.fault = no_fault
        step(ctx, "check", check_rc, lookups=1, reason="DURABILITY_UNVERIFIED" if check_rc == 5 else None)
        steps, forwards = restart(ctx)   # tiến trình mới thấy receipt còn hạn nhưng thiếu bằng chứng barrier
        check(not any(s.get("allow") for s in steps) and steps[2]["rc"] == check_rc and forwards == [],
              "HÀNH VI restart sau lỗi barrier %s#%d: %s %s" % (point, nth, steps, forwards))
        result = step(ctx, "apply", 0, 2, lookups=1, switches=1 - switched)   # retry hoàn thiện, không switch lại
        check(result.get("durability") == "fsync-dir", "HÀNH VI: VERIFIED cần flush thư mục thật: %s" % result)
        grant(ctx, True)
    pin = M._Dir(mkdtemp(), writable=True)
    try:
        check(M._flush_dir(mkctx(), pin) == "fsync-dir", "HÀNH VI: primitive flush thật phải đạt trên handle mở")
    finally:
        os.close(pin.fd)   # handle thư mục đã mất: chính primitive flush thật phải lỗi ⇒ rc 5, không nhánh giả lập
    try:
        M._flush_dir(mkctx(), pin)
        raise Fail("HÀNH VI: primitive flush thật phải lỗi khi handle thư mục mất")
    except M._Stop as stop:
        check(stop.rc == 5, "HÀNH VI: primitive flush thật lỗi phải rc 5")
    ctx = installed(1)
    ctx.transport.publish(2)
    ctx.fault = fault_at("replace", PermissionError(13, "không phải sharing"))
    step(ctx, "apply", 5, 2, lookups=1, reason="STATE_WRITE_FAILED")
    ctx.fault = no_fault
    original = M._os_write
    try:
        for writer, rc, why in ((lambda fd, data: os.write(fd, data[:1]), 0, None),   # ghi ngắn: lặp tới đủ
                                (lambda fd, data: 0, 5, "DURABILITY_UNVERIFIED")):
            M._os_write = writer
            step(mkctx(1), "apply", rc, 1, lookups=1, switches=int(rc == 0), reason=why)
    finally:
        M._os_write = original


def _swap(directory, kind, elsewhere, blocked):
    """Chuyển thư mục đã kiểm đi, đặt thư mục mới (hoặc link) vào đường cũ; Windows chặn đổi tên thư mục đang ghim."""
    try:
        os.rename(directory, directory + ".cu")
    except PermissionError:
        blocked.append(directory)
        return
    os.mkdir(directory, 0o700) if kind == "dir" else wr(directory, b"x") if kind == "file" else link(elsewhere, directory) if kind == "link" else None


@case("write_path_race")
def t_race():
    for mode, enabled, pub in (("apply", False, True), ("apply", True, True), ("check", True, False), ("check", True, True)):
        ctx, before = (c := installed(1)), raw(c)
        ctx.lstat, ctx.transport.hook = (shift := IdentityShift(tdir(ctx), enabled)), shift.arm
        pub and ctx.transport.publish(2)
        step(ctx, mode, 5 if enabled else 0, 2 if mode == "apply" else None, lookups=1, switches=int(mode == "apply" and not enabled), reason="WRITE_PATH_CHANGED" if enabled else None)
        check(not enabled or raw(ctx) == before and sorted(os.listdir(tdir(ctx))) == sorted([M.RECORD, M.LOCK_NAME, M.PROOF]), "HÀNH VI: đích đổi danh tính: không ghi stage/bản ghi")
    for victim in (M.RECORD, M.PROOF):   # ABA quanh mở handle readback/proof: khôi phục trước recheck cuối ⇒ chỉ expect bắt
        ctx, armed, sw, why, rep = installed(1), [False], [], [], []
        p, orig = (q := os.path.join(tdir(ctx), victim)), os.lstat(q).st_ino
        ctx.fault = lambda n, p=p, a=armed, s=sw: (os.rename(p, p + ".cu"), wr(p, rd(p + ".cu")), os.chmod(p, 0o600), s.append(os.lstat(p).st_ino), a.__setitem__(0, True)) if n == "readback" else None
        ctx.lstat = lambda path, c=ctx, p=p, a=armed, w=why, r=rep: ((a.__setitem__(0, False), w.append(c.broker.why), os.replace(p + ".cu", p), r.append(True)) if a[0] else None, os.lstat(path))[1]
        step(ctx, "check", 5, lookups=1, reason="WRITE_PATH_CHANGED")
        ctx.fault, ctx.lstat = no_fault, os.lstat
        check(len(sw) == 1, "HÀNH VI ABA %s: one_change" % victim)
        check(sw[0] != orig, "HÀNH VI ABA %s: distinct" % victim)
        check(why == ["WRITE_PATH_CHANGED"], "HÀNH VI ABA %s: reason" % victim)
        check(os.lstat(p).st_ino == orig and bool(rep), "HÀNH VI ABA %s: restored%s" % (victim, "" if rep else " (fixture replace failed)"))
        check(not os.path.lexists(p + ".cu"), "HÀNH VI ABA %s: cleanup" % victim)
        check(step(ctx, "check", 0, lookups=1)["rc"] == 0, "HÀNH VI ABA %s: recheck" % victim)
        check(grant(ctx, True)["allow"], "HÀNH VI ABA %s: grant" % victim)
    for victim in (M.LOCK_NAME, M.RECORD):   # thay tệp (cùng byte, khác danh tính) giữa kiểm lại và mở handle
        ctx, seen = installed(1), []
        ctx.fault = lambda n, p=os.path.join(tdir(ctx), victim), s=seen: (wr(p + ".moi", rd(p)), os.chmod(p + ".moi", 0o600), os.replace(p + ".moi", p)) if n == "lock-open" else s.append(n) if n == "locked" else None
        grant(ctx, False, "WRITE_PATH_CHANGED", where="grant thay %s" % victim)
        ctx.transport.publish(2)
        step(ctx, "apply", 5, 2, lookups=0, reason="WRITE_PATH_CHANGED")
        ctx.fault = no_fault
        check((victim != M.LOCK_NAME or not seen) and step(ctx, "apply", 0, 2, lookups=1, switches=1)["rc"] == 0 and grant(ctx, True)["allow"], "HÀNH VI lock-open %s: %s" % (victim, seen))
    _race_create_stage_lock()
    _race_post_io()
    for mode, point, kind in (("apply", "lookup", "dir"), ("apply", "lookup", "link"), ("apply", "replace", "dir"), ("apply", "projection", "dir"), ("check", "lookup", "dir"), ("check", "lookup", "link")):
        ctx, elsewhere, blocked = installed(1), mkdtemp(), []
        directory, before = os.path.dirname(ctx.projection) if point == "projection" else tdir(ctx), raw(ctx)
        swap = functools.partial(_swap, directory, kind, elsewhere, blocked)
        if mode == "apply":
            ctx.transport.publish(2)
        if point == "lookup":
            ctx.transport.hook = swap
        else:
            ctx.fault = lambda name, point=point: swap() if name == point else None
        result = M.setup(ctx, mode, 2 if mode == "apply" else None)
        ctx.fault = no_fault
        if blocked:   # Windows: thư mục đang ghim không đổi tên được, thao tác vẫn trên đúng thư mục đã kiểm
            check(os.name == "nt" and (result["rc"], result["switches"]) == (0, int(mode == "apply")), "HÀNH VI ghim: %s" % result)
            continue
        grant(ctx, False)
        check((result["rc"], result["switches"]) == (5, int(point == "projection")), "HÀNH VI đổi đường tại %s/%s/%s phải rc 5: %s" % (mode, point, kind, result))
        reason_is("UNSAFE_LINK" if kind == "link" else "WRITE_PATH_CHANGED", result["reason"], "đổi đường " + point)
        check(os.listdir(elsewhere) == [] and (kind == "link" or os.listdir(directory) == []), "HÀNH VI: không được ghi vào đích mới (%s)" % point)
        moved = os.listdir(directory + ".cu")
        check(not [n for n in moved if n.startswith(M.STAGE_PREFIX)], "HÀNH VI: stage phải dọn qua thư mục đã ghim")
        check(point == "projection" or rd(os.path.join(directory + ".cu", M.RECORD)) == before, "HÀNH VI: bản ghi cũ phải nguyên (%s)" % point)


def _race_create_stage_lock():
    """(1) P4 tráo root trước mkdir · (2) created · (3) stage bị thay · (4) khoá đổi sau giữ · (5) projection sau ghi."""
    for kind in ("dir", "link", "file", "missing"):   # P4: tráo root GIỮA identity và _Dir(root), TRƯỚC os.mkdir
        ctx, elsewhere, blocked = mkctx(1), mkdtemp(), []
        ctx.fault = lambda n, r=ctx.root, k=kind, e=elsewhere, b=blocked: _swap(r, k, e, b) if n == "pin-root" else None
        why = {"dir": "WRITE_PATH_CHANGED", "link": "UNSAFE_LINK", "missing": "STATE_IO_ERROR", "file": "STATE_IO_ERROR" if os.name == "posix" else "UNSAFE_PATH"}[kind]
        step(ctx, "apply", 5, 1, lookups=0, reason=why)
        check(os.listdir(elsewhere) == [] and (kind != "dir" or os.listdir(ctx.root) == []),
              "HÀNH VI tráo root trước mkdir (%s): không được tạo đích" % kind)
    for victim in ("root", M.LOCK_NAME):
        ctx = mkctx(1)
        shift = ctx.lstat = IdentityShift(ctx.root if victim == "root" else os.path.join(tdir(ctx), victim), True)
        ctx.fault = lambda name, shift=shift: shift.arm() if name == "created" else None
        step(ctx, "apply", 5, 1, lookups=0, reason="WRITE_PATH_CHANGED")
        check(not os.path.lexists(rec_path(ctx)), "HÀNH VI tạo đích/khoá bị thay: không ghi bản ghi (%s)" % victim)
    ctx, before, foreign = (c := installed(1)), raw(c), []
    def swap_stage(name):
        if name == "replace" and not foreign:
            path = os.path.join(tdir(ctx), [n for n in os.listdir(tdir(ctx)) if n.startswith(M.STAGE_PREFIX)][0])
            wr(path + ".moi", rd(path))
            os.rename(path, path + ".cu")   # giữ handle stage tới replace (cả Windows): đổi tên ra ngoài rồi thế tệp lạ
            os.rename(path + ".moi", path)
            foreign.append(path)
    ctx.transport.publish(2)
    ctx.fault = swap_stage
    result = M.setup(ctx, "apply", 2)
    ctx.fault = no_fault
    grant(ctx, False)
    check((result["rc"], result["switches"], raw(ctx) == before) == (5, 0, True), "HÀNH VI stage bị thay: %s" % result)
    check(os.path.lexists(foreign[0]), "HÀNH VI stage bị thay: không xoá tệp không do lần này tạo")
    ctx = installed(1)
    shift = ctx.lstat = IdentityShift(os.path.join(tdir(ctx), M.LOCK_NAME), True)
    ctx.fault = lambda name: shift.arm() if name == "locked" else None
    def no_io():
        raise Fail("HÀNH VI khoá bị thay sau khi giữ: không được gọi freshness")
    ctx.transport.hook = no_io
    grant(ctx, False, "WRITE_PATH_CHANGED", where="grant khoá bị thay sau khi giữ")
    ctx.transport.hook, shift.armed = None, False
    ctx.transport.publish(2)
    step(ctx, "apply", 5, 2, lookups=0, reason="WRITE_PATH_CHANGED")
    ctx, hits, pos = installed(1), [], []   # P6: hạ quyền projection sau ghi, khôi phục ở readback ⇒ chỉ recheck sau projection bắt
    wr(ctx.projection, b"{}\n")
    ctx.fault = lambda n, p=ctx.projection: (_set_agent_w(p, n == "projected", 0o666 if n == "projected" else 0o644), hits.append(n)) if n in ("projected", "readback") else None
    try:
        step(ctx, "apply", 5, 1, lookups=1, switches=0, reason="AGENT_WRITABLE_STATE")
    finally:
        ctx.fault, _ = pos.append, _set_agent_w(ctx.projection, False, 0o644)
    wr(ctx.projection, b"{}\n")
    check(hits == ["projected"] and ctx.broker.authority is None and step(ctx, "apply", 0, 1, lookups=1, switches=0)["rc"] == 0 and "projected" in pos and "readback" in pos and M.read_projection(ctx.projection)["verified_version"] == 1 and grant(ctx, True)["allow"], "HÀNH VI projection sau ghi: %s %s" % (hits, pos))


def _race_post_io():
    """P5: hạ quyền (authority/target/proof/projection) trong lookup, freshness, effect và readback ⇒ chặn, broker đóng, 0 gửi."""
    fake = (ctx := installed(1)).transport
    for path_of, bad, ok in ((rec_path, 0o666, 0o600), (tdir, 0o777, 0o700), (lambda c: c.projection, 0o666, 0o644)):
        p = path_of(ctx)
        try:
            fake.hook = functools.partial(_set_agent_w, p, True, bad)
            step(ctx, "check", 5, lookups=1, reason="AGENT_WRITABLE_STATE")
            _set_agent_w(p, False, ok)
            step(ctx, "check", 0, lookups=1)
            grant(ctx, True)
            fake.tried.clear()
            fake.hook = functools.partial(_set_agent_w, p, True, bad)
            grant(ctx, False, "AGENT_WRITABLE_STATE", where="grant sau freshness")
            check(not fake.tried.is_set(), "HÀNH VI grant sau freshness: không được vào forward khi state đổi")
        finally:
            _set_agent_w(p, False, ok)
    step(ctx, "check", 0, lookups=1)
    grant(ctx, True)
    try:
        fake.pre = functools.partial(_set_agent_w, rec_path(ctx), True, 0o666)
        grant(ctx, False, "AGENT_WRITABLE_STATE", where="grant hạ quyền tại effect")
    finally:
        fake.pre, _ = None, _set_agent_w(rec_path(ctx), False, 0o600)
    for mode, path_of, bad, ok in (("check", rec_path, 0o666, 0o600), ("check", tdir, 0o777, 0o700), ("check", lambda c: os.path.join(tdir(c), M.PROOF), 0o666, 0o600), ("check", lambda c: c.projection, 0o666, 0o644), ("apply", rec_path, 0o666, 0o600)):
        c = installed(1) if mode == "apply" else ctx
        mode == "apply" and c.transport.publish(2)
        p, ino = path_of(c), []
        try:
            c.fault = lambda n, p=p, b=bad, s=ino: (s.append(os.lstat(p).st_ino), _set_agent_w(p, True, b)) if n == "readback" else None
            step(c, mode, 5, 2 if mode == "apply" else None, lookups=1, switches=int(mode == "apply"), reason="AGENT_WRITABLE_STATE")
            check(c.broker.authority is None and ino == [os.lstat(p).st_ino], "HÀNH VI P5 %s readback: broker đóng, giữ inode" % mode)
        finally:
            c.fault, _ = no_fault, _set_agent_w(p, False, ok)
        grant(c, False, where="P5 %s broker đóng" % mode)
        step(c, "check", 0, lookups=1, reason="VERIFIED")
        grant(c, True)


@case("competing_apply")
def t_compete():
    a = installed(1)
    fake = a.transport
    b = M.Context(**ctx_args(a.temp_base, a.root, fake, clock=a.clock))
    step(b, "check", 0, lookups=1)
    grant(b, True)   # đối chứng: B có authority đã xác minh trước tranh chấp
    seen = {}
    def b_runs(with_grant):   # ép lịch: B chạy khi A giữ khoá (lookup hoặc freshness của grant)
        lookups, forwards = fake.lookups, len(fake.forwards)
        seen.update(check=M.setup(b, "check"), check_lookups=fake.lookups - lookups)
        got = (seen["check"]["rc"], seen["check"]["reason"], seen["check_lookups"])
        check(got == (3, "LOCK_BUSY", 0), "HÀNH VI check B gặp writer bận: rc 3, lookup 0: %s" % (got,))
        seen.update(setup=M.setup(b, "apply", 2), lookups=fake.lookups - lookups)
        if with_grant:
            seen.update(grant=M.grant(b, "webapp", b.session), forwards=len(fake.forwards) - forwards)
    fake.publish(2)
    fake.hook, lookups = functools.partial(b_runs, True), fake.lookups
    result_a = M.setup(a, "apply", 2)
    check((seen["setup"]["rc"], seen["setup"]["reason"], seen["setup"]["switches"], seen["lookups"]) == (3, "LOCK_BUSY", 0, 0),
          "writer B phải rc 3, lookup 0, switch 0: %s" % seen)
    check(not seen["grant"]["allow"] and seen["forwards"] == 0, "khoá bận: deny, delta spy 0: %s" % seen)
    check((result_a["rc"], result_a["switches"], fake.lookups - lookups) == (0, 1, 1), "writer A switch 1: %s" % result_a)
    before = raw(a)
    step(b, "apply", 0, 2, lookups=1, switches=0)
    check(raw(a) == before, "retry cùng version: B không ghi lần hai")
    seen.clear()
    fake.hook = functools.partial(b_runs, False)   # writer chen vào giữa kiểm và dispatch của grant
    grant(a, True)
    check((seen["setup"]["rc"], seen["setup"]["reason"], seen["lookups"]) == (3, "LOCK_BUSY", 0),
          "grant giữ khoá tới dispatch: %s" % seen)

# ---- ca CLI thật: chạy được cả trên baseline ----
@case("lazy_route", module=False)
def t_lazy():
    home = mkdtemp()
    p = cli(["env", "setup", "--offline", "--config", os.path.join(home, "vang.json")], home=home)
    check(p.returncode == 3 and json.loads(p.stdout or "{}").get("reason") == "OFFLINE_UNVERIFIED",
          "route lười: %s %s" % (p.returncode, p.stderr[-300:]))
    p = cli(["env", "setup", "--help"])
    check(p.returncode == 0 and all(x in p.stdout for x in ("--apply", "--offline", "--expect-version")),
          "help thiếu cờ: %s" % p.stderr[-300:])

@case("flag_conflict", module=False)
def t_flags():
    p = cli(["env", "setup", "--offline", "--apply"])
    check(p.returncode == 2 and not p.stdout.strip() and "not allowed with argument" in p.stderr,
          "--offline --apply phải rc 2 ở parser: %s %s" % (p.returncode, p.stderr[-200:]))

def _observe_io(fn, att, lks):
    orig = {n: getattr(os, n) for n in ("fsync", "write", "replace", "rename", "unlink", "remove", "mkdir", "makedirs", "chmod", "truncate", "ftruncate") if hasattr(os, n)}
    ow, oo, o_win, wf = M._os_write, os.open, getattr(M, "_winapi", None), os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_APPEND
    for n, f in orig.items():
        setattr(os, n, lambda *a, _n="os." + n, _f=f, **kw: (att.append(_n), _f(*a, **kw))[1])
    M._os_write, os.open = (lambda *a, **kw: (att.append("os.write"), ow(*a, **kw))[1]), (lambda p, fl, *a, **kw: ((att if (fl & wf) or (fl & os.O_RDWR and os.path.basename(os.fsdecode(p)) != M.LOCK_NAME) else lks if fl & os.O_RDWR else []).append("os.open"), oo(p, fl, *a, **kw))[1])
    o_win and setattr(M, "_winapi", types.SimpleNamespace(CloseHandle=o_win.CloseHandle, CreateFile=lambda *a: (att.append("CreateFile") if (a[1] & 0x40010006) or a[4] != 3 else None, o_win.CreateFile(*a))[1]))
    try:
        return fn()
    finally:
        M._os_write, os.open = ow, oo
        o_win and setattr(M, "_winapi", o_win)
        for n, f in orig.items():
            setattr(os, n, f)

@case("registry_metadata", module=False)
def t_registry():
    reg = _load("command_registry")
    meta, summary = reg.NESTED_COMMAND_META.get("env setup") or {}, reg.registry_summary()["commands"].get("env setup") or {}
    check((meta.get("risk"), meta.get("read_only"), meta.get("write_scope"), meta.get("supports_dry_run")) == ("medium", False, "local", True), "tuple sai: %s" % meta)
    check(summary.get("read_only") is False and summary.get("write_scope") == "local" and "env" not in reg.COMMAND_META, "inventory: %s" % summary)
    check(M is not None, "env_setup vắng mặt: không đo được check chỉ đọc")
    ctx = installed(1)
    def tree():   # cả vùng tạm (đích, root, bản chiếu): danh tính, mtime thư mục và byte
        paths = [p for d, _, names in os.walk(ctx.temp_base) for p in [d] + [os.path.join(d, n) for n in names]]
        return {p: (os.lstat(p).st_ino, os.lstat(p).st_mtime_ns, rd(p)) for p in paths}
    before, fake, lookups, forwards, ctx.fault = tree(), ctx.transport, ctx.transport.lookups, len(ctx.transport.forwards), (hits := []).append
    res = _observe_io(lambda: M.setup(ctx, "check"), att := [], lks := [])
    check(tree() == before, "check phải chỉ đọc: có tác dụng phụ trên đĩa")
    check(not (w := [p for p in hits if p not in ("lock-open", "locked", "readback")]), "check phải chỉ đọc: chạm đường ghi/flush %s" % w)
    check(not att and len(lks) == 1, "check phải chỉ đọc: thử primitive ghi/flush %s (locks=%s)" % (att, lks))
    check((res["rc"], res["reason"], res["switches"], fake.lookups - lookups, len(fake.forwards) - forwards) == (0, "VERIFIED", 0, 1, 0), "HÀNH VI setup check: %s" % res)
    pin, ferr, probe = M._Dir(tdir(ctx), writable=False), None, os.path.join(ctx.temp_base, "f3-snap.tmp")
    try:
        _observe_io(lambda: os.fsync(pin.fd), att2 := [], lks2 := [])
    except OSError as err:
        ferr = err
    finally:
        os.close(pin.fd)
    same_disk = tree() == before
    wr(probe, b"x")
    diff_disk = tree() != before
    os.unlink(probe)
    check(att2 == ["os.fsync"] and not lks2 and same_disk and diff_disk and (ferr is not None) == (os.name == "nt"), "đối chứng âm F3: %s %r" % (att2, ferr))
    _check_mutant_policy()

@case("docs_examples", module=False)
def t_docs():
    text = rd(README).decode("utf-8")
    block = re.search(r"<!-- env-setup-examples:start -->\n(.*?)<!-- env-setup-examples:end -->", text, re.S)
    check(block and "E4" in text and all("| %d |" % rc in text for rc in (0, 2, 3, 4, 5)), "README thiếu ví dụ/mã lỗi/E4")
    lines = [ln for ln in block.group(1).splitlines() if ln.strip() and not ln.startswith("```")]
    check(len(lines) >= 4, "README cần ít nhất 4 ví dụ")
    pattern = r"python scripts/tl\.py env setup((?: --[a-z-]+(?: \d+)?)*)  # rc (\d)(?: ([A-Z_]+))?"
    for line in lines:
        example = re.fullmatch(pattern, line)
        check(example, "ví dụ ngoài `env setup` (LIVE/in bí mật?): " + line)
        p = cli(["env", "setup", *example.group(1).split()], SECRET_ENV)
        check(p.returncode == int(example.group(2)) and not leaked(p.stdout + p.stderr), "ví dụ lệch output: " + line)
        check(not example.group(3) or json.loads(p.stdout)["reason"] == example.group(3), "ví dụ lệch lý do: " + line)

@case("log_sentinel", "fake_adapter_scope", module=False)
def t_cli_scope():
    rows = [(["--offline"], 3), ([], 5), (["--apply", "--expect-version", "3"], 5),
            (["--offline", "--apply"], 2), (["--expect-version", "x"], 2), (["--expect-version", "0"], 2)]
    for args, rc in rows:
        home = mkdtemp()
        p = cli(["env", "setup", *args], SECRET_ENV, home)
        check(p.effects == "[]", "%s: CLI side effect thực tế (ghi/mạng/tiến trình): %s" % (args, p.effects))
        out = json.loads(p.stdout or '{"lookups": 0, "switches": 0, "writes": 0}')
        check(p.returncode == rc and (out["lookups"], out["switches"], out["writes"]) == (0, 0, 0),
              "%s: rc %s %s" % (args, p.returncode, p.stderr[-200:]))
        check(rc == 2 or out.get("mode"), "%s: thiếu JSON env_setup" % args)
        check(not leaked(p.stdout + p.stderr) and os.listdir(home) == [], "%s: lộ sentinel hoặc có ghi" % args)
    control = os.path.join(mkdtemp(), "input-control.txt")
    wr(control, SENT.encode())
    INPUTS.add(control)
    for directory, dirs, names in os.walk(SESSION):   # mọi artifact của phiên, kể cả auth native giả
        dirs[:] = [d for d in dirs if d != "mutant"]
        for path in (os.path.join(directory, name) for name in names):
            is_input = path in INPUTS
            check(leaked(rd(path) or b"") == is_input,
                  ("đầu vào cố ý phải mang sentinel: " if is_input else "artifact lộ sentinel: ") + path)
    check(not EGRESS, "egress thật phải 0")


# ---- đột biến độc lập: chỉ "killed" khi đỏ ĐÚNG ca và đúng assertion ----
ES, RM, END = "scripts/tl_core/env_setup.py", "ops/environment/README.md", "<!-- env-setup-examples:end -->"
GR, FA, WR, US, CR, CA = ("grant_after_revocation", "fresh_allow", "write_path_race",
                          "unsafe_state", "cache_receipt", "competing_apply")
OBS = "broker.observe(version, digest, p, floors)"
MUTANTS = [   # (ca, tệp, chuỗi gốc xuất hiện đúng MỘT lần, chuỗi thay, dấu hiệu assertion)
    ("lazy_route", "scripts/tl.py", '    "env",   # WP1595', "    # đột biến eager-load:", "route lười"),
    ("flag_conflict", "scripts/tl_core/cli.py", "eg = ep.add_mutually_exclusive_group()", "eg = ep", "--offline --apply"),
    ("registry_metadata", "scripts/tl_core/command_registry.py", '"env setup":          _m("medium", False,', '"env setup":          _m("medium", True,', "tuple sai"),
    (US, ES, "_need(not _agent_writable(", "_need(True or _agent_writable(", "AGENT_WRITABLE_STATE"),
    (US, ES, 'if detail["winerror"] in WIN_SHARING_ERRORS:', "if True:", "STATE_WRITE_FAILED"),
    (US, ES, "os.fsync(pin.fd)", "pass", "primitive flush thật"),
    (WR, ES, "_need(now == self.ident and pinned,", "_need(True,", "WRITE_PATH_CHANGED"),
    (WR, ES, "if expect is not None and _ident(os.fstat(fd)) != expect:", "if False:", "None [WRITE_PATH"),
    (GR, ES, OBS, "pass", SPY),
    ("windows_sharing", ES, OBS, "pass", SPY),   # Linux: not_run; Windows: native
    (GR, ES, OBS, "expect is not None and version > expect or " + OBS, SPY),
    ("bundle_pair_endpoint", ES, "    p = _payload(raw, now)\n", "    p = _payload(raw, now)\n    " + OBS + "\n", "(rc, switch, lookup)"),
    (US, ES, '_need(_proven(paths), 5, "DURABILITY_UNVERIFIED")', "pass", "check exp=None [DURABILITY_UNVERIFIED]"),
    (US, ES, '_flush_dir(ctx, paths.pins[paths.root], "sync-root")', "None", "exp=1 [DURABILITY_UNVERIFIED]"),
    (CR, ES, "now >= started and _receipt_ok(ctx, rec, now)", "True", "[RECEIPT_INVALID]: (rc"),
    (FA, ES, "now >= started and _receipt_ok(ctx, rec, now)", "True", SPY),
    (FA, ES, "or _final(self.ctx, self.rec, self.started, True) or", "or None or", "HÀNH VI hết hạn tại effect"),
    (FA, ES, "                return False\n        effect()", "                return False\n            effect()", "phải bị cắt ở hạn chót"),
    (FA, ES, "late = time.monotonic() >= self.deadline", "late = False", "hạn chót tại biên effect"),
    (CR, ES, "if reason and wrote:", "if False:", "pending sau switch"),
    (CR, ES, ' or not _is_int(receipt["version"], 1)', "", "[RECORD_UNVERIFIABLE]"),
    (FA, ES, 'evidence["digest"] != known["digest"]', "False", "(rc, switch, lookup)"),
    (WR, ES, 'ctx.fault("locked")\n        paths.recheck(ctx)', 'ctx.fault("locked")', "khoá bị thay sau khi giữ"),
    (WR, ES, "_need(pin.ident(name) == staged,", "_need(True,", "stage bị thay"),
    (WR, ES, "if pin.ident(name) == staged:", "if True:", "stage bị thay"),
    (CA, ES, "lock = _lock(ctx, paths)\n", 'lock = _lock(ctx, paths) if mode == "apply" else None\n', "check B gặp writer bận"),
    ("registry_metadata", ES, '        _need(same, 3, "UPDATE_PENDING")\n', '        _need(same, 3, "UPDATE_PENDING")\n        _prove(ctx, paths, rec)\n', "chỉ đọc"),
    ("fake_adapter_scope", ES, '    print(json.dumps({"schema": "env_setup.v1"', '    __import__("socket").socket().close()\n    print(json.dumps({"schema": "env_setup.v1"', "side effect"),
    (GR, ES, '(active["version"], active["digest"]) in self.revoked', "False", SPY),
    (GR, ES, 'broker.observe(evidence["version"], evidence["digest"], evid', "pass  # (", SPY),
    (FA, ES, 'need_open and ctx.broker.authority != rec["active"]', "False", "HÀNH VI restart"),
    (FA, ES, "worker.join(IO_DEADLINE)", "worker.join()", SPY),
    (FA, ES, 'if (evidence["version"], evidence["digest"]) !=', 'if False and (evidence["version"], 0) !=', SPY),
    (FA, ES, "if regressed:", "if False:", SPY),
    (CR, ES, "tuple(receipt[key] for key in RECEIPT_SCOPE) == scope", "True", SPY),
    ("profile_path", ES, 'expect is not None or rec["high_water"] > 0', "True", SPY),
    ("wrong_principal", ES, "found == expected and all(map(_is_text, expected))", "found == expected", SPY),
    (CA, ES, "lock = _lock(ctx, paths)\n", "lock = _lock(ctx, paths)\n        _unlock(lock)\n        lock = None\n", "B gặp writer bận"),
    (CA, ES, "lock = _lock(ctx, paths)   # giữ tới", "lock = None   # giữ tới", "B gặp writer bận"),
    ("docs_examples", RM, END, "python scripts/tl.py bootstrap --env code  # rc 0\n" + END, "ví dụ ngoài"),
    ("docs_examples", RM, END, 'echo "$TL_MASTER_KEY"  # rc 0\n' + END, "ví dụ ngoài"),
    (GR, ES, "base = floors or seen", "base = seen", "R2 sau restart"),
    (WR, ES, "self.recheck(ctx)   # xác nhận handle root TRƯỚC mkdir", "pass", "tráo root trước mkdir"),
    (WR, ES, "paths.recheck(ctx)   # kiểm lại danh tính/quyền SAU I/O ngoài (check/apply), trước quyết định mở cổng", "pass", "setup check exp=None [WRITE_PATH_CHANGED]"),
    (WR, ES, "paths.recheck(ctx)   # kiểm lại danh tính/quyền SAU freshness, trước forward/gate", "pass", "không được vào forward"),
    (WR, ES, "_recheck_reason(self.ctx, self.paths)", "None", SPY),
    (WR, ES, "paths.recheck(ctx)   # áp cùng hợp đồng danh tính/nội dung cho projection sau ghi", "pass", "[AGENT_WRITABLE_STATE]"),
    ("windows_sharing", ES, "access = 0xC0000000 if writable else 0x80000000", "access = 0xC0000000", "GENERIC_WRITE"),
    ("windows_sharing", ES, "CreateFile(self.at(name), 0xC0000000, 5,", "CreateFile(self.at(name), 0xC0000000, 7,", "handle stage"),
    (FA, ES, 'evidence["version"] >= 1', 'evidence["version"] >= 0', "(rc, switch, lookup)"),
    (FA, ES, "set(evidence) == set(EVIDENCE_TYPES)", "True", "(rc, switch, lookup)"),
    (FA, ES, "min(evidence[f] for f in FLOORS) >= 0", "True", "(rc, switch, lookup)"),
    (CR, ES, '0 <= _ts(receipt["checked_at"]) <=', '_ts(receipt["checked_at"]) <=', "[RECORD_UNVERIFIABLE]"),
]
WIN_ONLY_MUTANTS = frozenset({("windows_sharing", ES, OBS, "pass"), ("windows_sharing", ES, "access = 0xC0000000 if writable else 0x80000000", "access = 0xC0000000"), ("windows_sharing", ES, "CreateFile(self.at(name), 0xC0000000, 5,", "CreateFile(self.at(name), 0xC0000000, 7,")})
EXTRA_MUTANTS = [   # ca bổ sung r18 (G3/G4, P5, F3): bắt buộc đo trên cả Linux và Windows
    (FA, ES, '        try:\n            err = _recheck_reason(self.ctx, self.paths)\n        finally:\n            self.paths.close(release=True)\n        with self.ctx.broker.mutex, self.lock:\n            if self.state != "checking":\n                return False\n            late = time.monotonic() >= self.deadline', '        early = time.monotonic() >= self.deadline\n        try:\n            err = _recheck_reason(self.ctx, self.paths)\n        finally:\n            self.paths.close(release=True)\n        with self.ctx.broker.mutex, self.lock:\n            if self.state != "checking":\n                return False\n            late = early', "HÀNH VI G3"),
    (FA, ES, '        try:\n            err = _recheck_reason(self.ctx, self.paths)\n        finally:\n            self.paths.close(release=True)', '        with self.lock:\n            try:\n                err = _recheck_reason(self.ctx, self.paths)\n            finally:\n                self.paths.close(release=True)', "cắt hạn chót"),
    (FA, ES, "if self._closing and not self._users else", "if self._closing else", "handle còn dùng"),
    (WR, ES, "paths.recheck(ctx)   # kiểm lại quyền/danh tính sau readback/proof, ngay trước mở broker", "pass", "[AGENT_WRITABLE_STATE]"),
    ("registry_metadata", ES, '        _need(same, 3, "UPDATE_PENDING")\n', '        _need(same, 3, "UPDATE_PENDING")\n        os.fsync(paths.pins[paths.target].fd)\n', "thử primitive ghi/flush"),
]
EXPECTED_PRIOR_CASES = (
    "lazy_route", "flag_conflict", "registry_metadata", US, US, US, WR, WR, GR, "windows_sharing", GR, "bundle_pair_endpoint",
    US, US, CR, FA, FA, FA, FA, CR, CR, FA, WR, WR, WR, CA,
    "registry_metadata", "fake_adapter_scope", GR, GR, FA, FA, FA, FA, CR, "profile_path", "wrong_principal", CA, CA, "docs_examples",
    "docs_examples", GR, WR, WR, WR, WR, WR, "windows_sharing", "windows_sharing", FA, FA, FA, CR)
EXPECTED_EXTRA_CASES = (FA, FA, FA, WR, "registry_metadata")
EXPECTED_MUTANT_DIGESTS = (   # F4b: băm chuẩn hoá độc lập của 58 mục (tag, case, rel, old, new, marker)
    "98d71e35a21e3786", "331e7ebddc91499b", "a79a60867fd8fd72", "66a801aefb8fda39", "f7089b82face765e", "a477fd0e4b8a944c",
    "c849057c2795f3a0", "3fe8aa59c0597e9b", "876139f45de6dfac", "5dc79feeab2fb586", "2d5f33a5d65bcf03", "d0d0b3d5152c870b",
    "a62cc25429c900c9", "1216809847711866", "327e4007f76a7b88", "380aedebf75a45bd", "6ede9f35364a3f4e", "05226079e2f36dda",
    "cd8fc418b5d5cc78", "909286d0abb8c86e", "bca7dea7dc707aed", "5e5967ffff485b36", "d5059c54b3ae7665", "925da71a150ac9a1",
    "4f4f3bc4e5745a7e", "9a377527479c7bcd", "750c9a2ccb8eee45", "85d76ee8c55c0e06", "3731939b3b383213", "f69cb148fdb1c121",
    "fe66fba6c2cdbb1d", "df7c813d4abfef2f", "77a0b44876a5336e", "292f6c40b22703c2", "a6656f14877f1c16", "fbd426166d401b62",
    "85a7f8c655a5ef57", "2ca6f27d970d383f", "6350035301549b62", "5faf338f19487d39", "302b2088d50ab594", "50adaaff4d1dd871",
    "c0db29eae0309a14", "9f95e06746eaf59e", "b5a490baf4b71c46", "577f574e2171121f", "8eb0aca50d6c73ad", "057a73f648e87ce3",
    "06d77ce64ef10d80", "7348d0c978841f83", "68c2aa3d45507ca2", "6dbc93bc14e4b42b", "90c6871d87e6b041", "24f095e3b960fa8e",
    "a8719ce4967831f0", "9ac9501a45f5bba1", "177f0a49c6dfde1a", "96e5f7fca7e6c968",
)

def _mutant_digest(tag, entry):
    return hashlib.sha256(json.dumps([tag, *entry], ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest()[:16]

def _catalogue_ok(mutants, extras, expected=EXPECTED_MUTANT_DIGESTS):
    got = tuple(_mutant_digest(tag, m) for tag, rows in (("MUTANT", mutants), ("EXTRA_MUTANT", extras)) for m in rows)
    return len(mutants) == 53 and len(extras) == 5 and len(got) == 58 and len(got) == len(expected) and len(set(got)) == len(got) and got == tuple(expected)

def _mutant_verdict(cid, rel, old, new, marker, rc, out, plat=None):
    plat, lines = os.name if plat is None else plat, (out or "").splitlines()
    if type(rc) is not int or rc not in (0, 1, 3):
        return "ABNORMAL_EXIT", "rc=%r" % (rc,)
    if rc == 0:
        return "SURVIVED", ""
    if rc == 3:
        ok = plat != "nt" and (cid, rel, old, new) in WIN_ONLY_MUTANTS and ("NOT_RUN %s: %s" % (cid, WIN_ONLY_REASON)) in lines and not any(ln.startswith(("FAIL ", "ABSENT ", "PASS ")) for ln in lines)
        return ("not_run" if ok else "UNMEASURED_MANDATORY"), ([ln for ln in lines if ln.startswith("NOT_RUN ")] or ["rc=3"])[0][:160]
    prefix = "FAIL %s:" % cid
    fails = [ln for ln in lines if ln.startswith(prefix)]
    matched = [ln for ln in fails if marker and marker in ln[len(prefix):]]
    return ("killed", matched[0][:160]) if matched else ("MISATTRIBUTED", (fails[0] if fails else "rc=1")[:160])

def _mutants_bad(results, plat=None, expected=None):
    plat = os.name if plat is None else plat
    cat_bad = [] if _catalogue_ok(MUTANTS, EXTRA_MUTANTS) else ["CATALOGUE_MISMATCH"]
    expected = tuple([("MUTANT", *m[:4]) for m in MUTANTS] + [("EXTRA_MUTANT", *m[:4]) for m in EXTRA_MUTANTS]) if expected is None else tuple(expected)
    valid = [x for x in results if isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], tuple) and len(x[0]) == 5]
    got_ids, want_nr = [mid for mid, _ in valid], set() if plat == "nt" else ({("MUTANT", *w) for w in WIN_ONLY_MUTANTS} & set(expected))
    checks = [(len(results) != len(expected), "COUNT_MISMATCH"), (len(valid) != len(results), "INVALID_ENTRY"), (len(set(got_ids)) != len(got_ids), "DUPLICATE_ID"),
              (set(got_ids) != set(expected), "ID_SET_MISMATCH"), (set(got_ids) == set(expected) and tuple(got_ids) != expected, "ORDER_MISMATCH"),
              ({mid for mid, v in valid if v == "not_run"} != want_nr, "NOT_RUN_MISMATCH")]
    return cat_bad + [v for _, v in valid if v not in ("killed", "not_run")] + [tag for failed, tag in checks if failed]

def _suite_summary(counts, mutants, run_full, only, plat=None):
    bad = _mutants_bad(mutants, plat=plat) if run_full else []
    killed = [m[0][0] for m in mutants if isinstance(m, tuple) and len(m) == 2 and isinstance(m[0], tuple) and m[0] and m[1] == "killed"]
    pt, et = (len(MUTANTS), len(EXTRA_MUTANTS)) if run_full else (0, 0)
    line = "== env_setup fixture: pass %d, fail %d, absent %d, not_run %d; mutants killed %d/%d (extra %d/%d), survived/invalid %d ==" % (counts["PASS"], counts["FAIL"], counts["ABSENT"], counts["NOT_RUN"], killed.count("MUTANT"), pt, killed.count("EXTRA_MUTANT"), et, len(bad))
    return (1 if (counts["FAIL"] or counts["ABSENT"] or bad) else (3 if only is not None and not counts["PASS"] else 0)), bad, line

def _check_mutant_policy():
    run_ids = tuple([("MUTANT", *m[:4]) for m in MUTANTS] + [("EXTRA_MUTANT", *m[:4]) for m in EXTRA_MUTANTS])
    check(len(MUTANTS) == 53 and len(EXTRA_MUTANTS) == 5 and len(WIN_ONLY_MUTANTS) == 3 and len(EXPECTED_MUTANT_DIGESTS) == 58 and len(set(EXPECTED_MUTANT_DIGESTS)) == 58 and _catalogue_ok(MUTANTS, EXTRA_MUTANTS) and tuple(m[0] for m in MUTANTS) == EXPECTED_PRIOR_CASES and tuple(m[0] for m in EXTRA_MUTANTS) == EXPECTED_EXTRA_CASES, "F4 danh mục sai")
    m_swap = list(MUTANTS)
    m_swap[42], m_swap[46] = m_swap[46], m_swap[42]
    e_swap = [EXTRA_MUTANTS[1], EXTRA_MUTANTS[0], *EXTRA_MUTANTS[2:]]
    m_old = list(MUTANTS)
    m_old[42] = (*MUTANTS[42][:2], MUTANTS[46][2], *MUTANTS[42][3:])
    m_mark = list(MUTANTS)
    m_mark[0] = (*MUTANTS[0][:4], MUTANTS[0][4] + " ")
    m_new = list(MUTANTS)
    m_new[0] = (*MUTANTS[0][:3], MUTANTS[0][3] + " ", MUTANTS[0][4])
    check(not any(_catalogue_ok(m, e) for m, e in ((m_swap, EXTRA_MUTANTS), (MUTANTS, e_swap), (m_old, EXTRA_MUTANTS), (m_mark, EXTRA_MUTANTS), (m_new, EXTRA_MUTANTS))), "F4b không bắt trôi danh mục")
    check(all(m[0] in {cid for ids, _, _ in CASES for cid in ids} for m in MUTANTS + EXTRA_MUTANTS) and WIN_ONLY_MUTANTS <= {(c, r, o, n) for c, r, o, n, _ in MUTANTS}, "F4 neo sai")
    miss = run([__file__, "--checkout", CHECKOUT, "--no-mutants", "--only", "khong-ton-tai"])
    check(miss.returncode == 3 and (vm := _mutant_verdict("khong-ton-tai", ES, OBS, "pass", SPY, miss.returncode, miss.stdout)[0]) == "UNMEASURED_MANDATORY" and _mutants_bad([vm]), "F4 ID thiếu phải fail")
    rw = None if os.name == "nt" else run([__file__, "--checkout", CHECKOUT, "--no-mutants", "--only", "windows_sharing"])
    wout = "NOT_RUN windows_sharing: %s\n" % WIN_ONLY_REASON if rw is None else rw.stdout
    check(rw is None or (rw.returncode == 3 and ("NOT_RUN windows_sharing: " + WIN_ONLY_REASON) in rw.stdout.splitlines()), "F4 Linux windows_sharing rc 3")
    syn = "FAIL %s: %s\n" % (GR, SPY)
    check(_mutant_verdict(GR, ES, OBS, "pass", SPY, 1, syn)[0] == "killed" and _mutant_verdict(GR, ES, OBS, "pass", SPY, 1, "FAIL %s: %s\n" % (FA, SPY))[0] == "MISATTRIBUTED" and _mutant_verdict(GR, ES, OBS, "pass", SPY, 1, "FAIL %s: sai\n" % GR)[0] == "MISATTRIBUTED", "F4a ca/marker")
    check(all(_mutant_verdict(GR, ES, OBS, "pass", SPY, rc, syn)[0] == want for rc, want in ((0, "SURVIVED"), (2, "ABNORMAL_EXIT"), (124, "ABNORMAL_EXIT"), (-9, "ABNORMAL_EXIT"), (3, "UNMEASURED_MANDATORY"))), "F4a mã thoát bất thường")
    check(all(_mutant_verdict(GR, ES, OBS, "pass", SPY, 3, "NOT_RUN %s: %s\n" % (GR, WIN_ONLY_REASON), p)[0] == "UNMEASURED_MANDATORY" for p in ("posix", "nt")) and all(_mutant_verdict("windows_sharing", ES, OBS, "pass", SPY, 3, b, "posix")[0] == "UNMEASURED_MANDATORY" for b in ("NOT_RUN windows_sharing: sai\n", "", wout + "FAIL windows_sharing: %s\n" % SPY)), "F4 bắt buộc/ngoại lệ sai")
    check(all(_mutant_verdict(c, r, o, n, SPY, 3, wout, "posix")[0] == "not_run" and _mutant_verdict(c, r, o, n, SPY, 3, wout, "nt")[0] == "UNMEASURED_MANDATORY" and _mutant_verdict(c, r, o, n, SPY, 1, "FAIL %s: %s\n" % (c, SPY), "nt")[0] == "killed" for c, r, o, n in WIN_ONLY_MUTANTS), "F4 ngoại lệ")
    win_ids, ok_c, nr_c = {("MUTANT", *w) for w in WIN_ONLY_MUTANTS}, {"PASS": 1, "FAIL": 0, "ABSENT": 0, "NOT_RUN": 0}, {"PASS": 0, "FAIL": 0, "ABSENT": 0, "NOT_RUN": 1}
    win_ok, lin_ok = [(m, "killed") for m in run_ids], [(m, "not_run" if m in win_ids else "killed") for m in run_ids]
    check(_suite_summary(ok_c, win_ok, True, None, "nt")[0] == 0 and _suite_summary(ok_c, lin_ok, True, None, "posix")[0] == 0 and _suite_summary(ok_c, [], False, None, "nt")[0] == 0 and _suite_summary(ok_c, [], False, FA, "nt")[0] == 0 and _suite_summary(nr_c, [], False, FA, "posix")[0] == 3, "F4b ca dương/lọc")
    bad_win = [win_ok[:53], win_ok[:57], win_ok + [win_ok[0]], [win_ok[0], win_ok[0]] + win_ok[2:], [win_ok[1], win_ok[0]] + win_ok[2:], [], ["killed"] * 53, ["killed"] * 57, ["killed"] * 58]
    bad_win += [win_ok[:-1] + [(("EXTRA_MUTANT", FA, ES, "khac", "khac"), "killed")], win_ok[:-1] + [(run_ids[-1], "not_run")], win_ok[:-1] + [(run_ids[-1], "ABNORMAL_EXIT")]] + [win_ok[:53 + i] + win_ok[54 + i:] for i in range(5)]
    w2 = set(list(win_ids)[:2])
    bad_lin = [lin_ok[:53], lin_ok[:57], [(m, "not_run" if m in w2 else "killed") for m in run_ids], [(m, "not_run" if m in (w2 | {run_ids[0]}) else "killed") for m in run_ids]]
    check(all(_suite_summary(ok_c, rows, True, None, "nt")[0] == 1 for rows in bad_win) and all(_suite_summary(ok_c, rows, True, None, "posix")[0] == 1 for rows in bad_lin), "F4b tổng hợp")
    henv = dict(os.environ, PYTHONUTF8="0", PYTHONIOENCODING="cp1258")
    cp = subprocess.run([sys.executable, "-B", __file__, "--checkout", CHECKOUT, "--no-mutants", "--only", "crash_offline"], env=henv, capture_output=True, timeout=300)
    note_ln = "NOT_RUN crash_offline.agent_principal: agent không mở được file quyền cần principal OS riêng (tích hợp)"
    check(cp.returncode == 0 and not cp.stderr and note_ln in cp.stdout.decode("utf-8", "strict").splitlines(), "F5 cp1258 lỗi xuất UTF-8: rc=%s err=%r" % (cp.returncode, cp.stderr[-200:]))

def run_mutants():
    tree = os.path.join(SESSION, "mutant")
    shutil.copytree(os.path.join(CHECKOUT, "scripts"), os.path.join(tree, "scripts"), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(os.path.dirname(README), os.path.join(tree, os.path.dirname(RM)))
    def child(*only):
        try:
            return run([__file__, "--checkout", tree, "--no-mutants", *only], timeout=1800)
        except subprocess.TimeoutExpired:
            return types.SimpleNamespace(returncode=124, stdout="")
    results = []
    if child().returncode != 0:   # đối chứng: bản sao CHƯA đột biến phải xanh
        print("MUTANT control: CONTROL_FAILED", flush=True)
        results.append((("CONTROL", "", "", "", ""), "CONTROL_FAILED"))
    for tag, case_id, rel, old, new, marker in [("MUTANT", *m) for m in MUTANTS] + [("EXTRA_MUTANT", *m) for m in EXTRA_MUTANTS]:
        path = os.path.join(tree, rel)
        original, verdict, why = rd(path), "ANCHOR_MISSING", ""
        if original is not None and original.count(old.encode()) == 1:
            wr(path, original.replace(old.encode(), new.encode()))
            try:
                p = child("--only", case_id)
            finally:
                wr(path, original)
            verdict, why = _mutant_verdict(case_id, rel, old, new, marker, p.returncode, p.stdout)
        print("%s %s %s %r: %s %s" % (tag, case_id, rel, new.strip()[:40], verdict, why), flush=True)
        results.append(((tag, case_id, rel, old, new), verdict))
    return results

def _run_case(fn, needs_module):
    del REASONS[:]
    if needs_module and M is None:   # baseline: hành vi mới chưa có — tách khỏi ca chạy được mà đỏ
        return "ABSENT", "scripts/tl_core/env_setup.py vắng mặt (baseline, không phải pass)"
    try:
        fn()
        check(not REASONS, "MÃ LÝ DO lệch (%d): %s" % (len(REASONS), "; ".join(REASONS[:3])))
        return "PASS", ""
    except NotRun as e:
        return "NOT_RUN", str(e)
    except Exception as e:   # noqa: BLE001 — mọi lỗi của ca là FAIL có tên
        return "FAIL", "%s: %s" % (type(e).__name__, e)

def _utf8_stdio():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors=getattr(stream, "errors", None))

def main():
    global SESSION
    _utf8_stdio()
    if "--restart-child" in sys.argv:
        return child_restart()
    if "--agent-child" in sys.argv:
        print(json.dumps(M.read_projection(_arg("--agent-child")), sort_keys=True))
        return 0
    SESSION, only = os.path.realpath(tempfile.mkdtemp(prefix="wp1595-fixture-")), _arg("--only")
    counts, mutants, run_full = {"PASS": 0, "FAIL": 0, "ABSENT": 0, "NOT_RUN": 0}, [], not (only is not None or "--no-mutants" in sys.argv or M is None)
    try:
        for ids, fn, needs_module in CASES:
            if only is not None and only not in ids:
                continue
            status, msg = _run_case(fn, needs_module)
            for case_id in ids:
                counts[status] += 1
                print(status, case_id + (": " + msg if msg else ""), flush=True)
        for name, why in NOTES:
            counts["NOT_RUN"] += 1
            print("NOT_RUN %s: %s" % (name, why))
        if run_full:
            mutants = run_mutants()
    finally:
        shutil.rmtree(SESSION, ignore_errors=True)
    rc, _, summary = _suite_summary(counts, mutants, run_full, only)
    print(summary)
    return rc

if __name__ == "__main__":
    sys.exit(main())
