# -*- coding: utf-8 -*-
"""tl_core.env_setup — WP1595 (lát fixture): consumer `tl env setup` từ secret `tra-luat-env` (alias active).

Chỉ adapter giả do harness tiêm qua `Context`; CLI thật chưa có adapter nên thoát TRƯỚC mọi dò host/credential.
Module KHÔNG tự đọc biến môi trường, token hay adapter ngoài.
rc: 0 đạt · 2 đầu vào · 3 chưa xác minh · 4 xung đột · 5 blocked.
Hai đường quyết định duy nhất: `_publish` xuất bản state; `grant` cấp thao tác managed qua `_final` tại biên effect.
"""
import datetime as _dt
import hashlib
import json
import os
import stat
import threading
import time
import unicodedata

if os.name == "nt":
    import _winapi
    import msvcrt
else:
    import fcntl

SCHEMA = "tra-luat-env.v1"
BUNDLE_SCHEMA = "tl-bundle.v1"
RECORD_SCHEMA = "tl-env-authority.v1"
RECORD = "authority.json"
LOCK_NAME = "writer.lock"
PROOF = "durable.json"           # bằng chứng barrier authority: ràng digest bytes + danh tính tệp; không cấp quyền
STAGE_PREFIX = ".stage-"
PRINCIPAL = "loader"
MODES = ("check", "apply", "offline")
OPS = ("webapp", "provider")
BUNDLES = (("TL_SECRETS_FILEID", "secrets_sha256", "secrets"),
           ("TL_AGENT_CREDS_FILEID", "agent_creds_sha256", "agent_creds"))
EPOCHS = (("key_epoch", "min_key_epoch"), ("pair_epoch", "min_pair_epoch"))
FLOORS = ("min_key_epoch", "min_pair_epoch")
PAYLOAD_INTS = ("key_epoch", "min_key_epoch", "pair_epoch", "min_pair_epoch", "receipt_ttl")
PAYLOAD_TEXTS = ("operation_id", "TL_MASTER_KEY", "TL_WEBAPP", "TL_TOKEN", "webapp_deployment",
                 "TL_SECRETS_FILEID", "TL_AGENT_CREDS_FILEID", "secrets_sha256", "agent_creds_sha256")
RECORD_KEYS = ("schema", "active", "installed_version", "high_water", "min_key_epoch", "min_pair_epoch", "receipt")
ACTIVE_KEYS = ("version", "digest", "key_epoch", "pair_epoch", "operation_id")
RECEIPT_SCOPE = ("target", "principal", "phase", "session")
RECEIPT_KEYS = RECEIPT_SCOPE + ("version", "auth", "verified", "checked_at", "expires_at")
EVIDENCE_TYPES = {"target": str, "version": int, "digest": str,
                  "min_key_epoch": int, "min_pair_epoch": int, "revoked": bool}
PROJECTION_KEYS = ("target", "phase", "installed_version", "verified_version", "checked_at", "expires_at")
WIN_SHARING_ERRORS = (32, 33)    # ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION
IO_DEADLINE = 2.0                # giây; hạn chót CỨNG cho freshness và dispatch của grant
_NET = (TimeoutError, ConnectionError, OSError)
_TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_BINARY = getattr(os, "O_BINARY", 0)
_REPARSE_POINT = 0x400
_EMPTY = {"schema": RECORD_SCHEMA, "active": None, "installed_version": 0, "high_water": 0,
          "min_key_epoch": 0, "min_pair_epoch": 0, "receipt": None}
_os_write = os.write             # seam cho test chèn ghi ngắn; production luôn là os.write


class _Stop(Exception):
    """Dừng luồng với mã rc, lý do ổn định và chi tiết lỗi OS (nếu có)."""

    def __init__(self, rc, reason, detail=None):
        super().__init__(rc, reason)
        self.rc, self.reason, self.detail = rc, reason, detail


def _need(ok, rc, reason):
    if not ok:
        raise _Stop(rc, reason)


class Broker:
    """Cổng cấp phép trong tiến trình, khởi tạo đóng; chỉ setup rc 0 mở. Chốt thu hồi chỉ tăng, CHỈ từ dữ liệu đã
    xác thực, trước mọi ghi state; `mutex` tuần tự hoá đóng/mở với `_final` tại biên effect, không giữ qua I/O."""

    def __init__(self):
        self.mutex = threading.Lock()
        self.authority = None
        self.why = "UNVERIFIED"
        self.seq = 0
        self.seen = {"version": 0, "digest": None, "min_key_epoch": 0, "min_pair_epoch": 0}
        self.revoked = set()

    def observe(self, version, digest, floors, revoked=False):
        seen = self.seen
        if revoked:
            self.revoked.add((version, digest))
        if any(floors[name] > seen[name] for name in FLOORS) and version >= seen["version"]:
            seen.update(version=version, digest=digest)
        for name in FLOORS:
            seen[name] = max(seen[name], floors[name])

    def blocked(self, active):
        return ((active["version"], active["digest"]) in self.revoked
                or any(active[epoch] < self.seen[floor] for epoch, floor in EPOCHS))

    def close(self, why):
        with self.mutex:
            self.authority, self.why = None, why

    def open(self, ctx, rec, started):
        with self.mutex:   # CHÍNH quyết định của biên effect; mẫu đồng hồ lấy sau readback
            reason = _final(ctx, rec, started, False)
            if reason is None:
                self.authority, self.why = dict(rec["active"]), None
            return reason


def _final(ctx, rec, started, need_open):
    """MỘT quyết định cuối dưới broker.mutex: chốt thu hồi, receipt còn hạn theo mẫu đồng hồ MỚI không lùi, (grant)
    cổng mở đúng authority đã đọc. None = được phép."""
    if ctx.broker.blocked(rec["active"]):
        return "REVOKED"
    now = ctx.clock()
    if not (type(now) in (int, float) and now >= started and _receipt_ok(ctx, rec, now)):
        return "RECEIPT_INVALID"
    if need_open and ctx.broker.authority != rec["active"]:
        return ctx.broker.why or "AUTHORITY_CHANGED"
    return None


class Context:
    """Mọi I/O ngoài (store, transport/spy, đồng hồ, env, config, điểm lỗi) do harness tiêm; `lstat` là seam test."""

    def __init__(self, *, root, temp_base, target, session="session-1", store=None, transport=None, clock=None,
                 env=None, config=None, repo=None, pinned=None, dossier=None, native_auth=None, projection=None,
                 acl_probe=None, fault=None, lstat=None, phase="loader"):
        self.__dict__.update((name, value) for name, value in locals().items() if name != "self")
        self.env, self.config, self.pinned, self.dossier = (dict(x or {}) for x in (env, config, pinned, dossier))
        self.fault = fault or (lambda point: None)
        self.lstat = lstat or os.lstat
        self.broker = Broker()


# ---- tiện ích ----
def _iso(t):
    return _dt.datetime.fromtimestamp(int(t), _dt.timezone.utc).strftime(_TIME_FORMAT)


def _ts(text):
    return int(_dt.datetime.strptime(text, _TIME_FORMAT).replace(tzinfo=_dt.timezone.utc).timestamp())


def _loads(data):
    try:
        return json.loads(data.decode("utf-8"))
    except ValueError:
        return None


def _encode(obj):
    return json.dumps(obj, sort_keys=True, indent=1).encode("utf-8") + b"\n"


def _is_int(value, low=0):
    return type(value) is int and value >= low


def _is_text(value):
    return isinstance(value, str) and value != ""


def _name_ok(name):
    return bool(name) and name not in (".", "..") and not any(c in name for c in "/\\:")


def _inside(base, path):
    try:
        return os.path.commonpath([base, path]) == base != path
    except ValueError:
        return False


def _ident(st):
    return None if st is None else (st.st_dev, st.st_ino)


def _os_stop(err, reason):
    """Lỗi OS khi đọc/ghi state: chỉ sharing violation Win32 thật (32/33) là rc 3 tạm thời, còn lại rc 5."""
    detail = {"errno": err.errno, "winerror": getattr(err, "winerror", None)}
    if detail["winerror"] in WIN_SHARING_ERRORS:
        return _Stop(3, "SHARING_VIOLATION", detail)
    return _Stop(5, reason, detail)


def _bounded(call, *args):
    """I/O tiêm có hạn chót CỨNG: chạy ở luồng riêng; quá IO_DEADLINE ⇒ TimeoutError và kết quả trễ bị bỏ."""
    box = {}

    def work():
        try:
            box["value"] = call(*args)
        except BaseException as err:   # chuyển nguyên lỗi về luồng gọi
            box["error"] = err
    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    worker.join(IO_DEADLINE)
    if worker.is_alive():
        raise TimeoutError("io deadline")
    if "error" in box:
        raise box["error"]
    return box["value"]


class _Gate:
    """Biên effect: transport PHẢI phát qua `gate(effect)`. Nhận NGUYÊN TỬ một lần dưới broker.mutex + khoá gate:
    hạn chót đơn điệu VÀ `_final`; effect chạy NGOÀI mọi khoá. State: pending · started · mã từ chối (không gửi)."""

    def __init__(self, ctx, rec, started):
        self.lock, self.ctx, self.rec, self.started = threading.Lock(), ctx, rec, started
        self.deadline, self.state = time.monotonic() + IO_DEADLINE, "pending"

    def __call__(self, effect):
        with self.ctx.broker.mutex, self.lock:
            first = self.state == "pending"
            if first:
                late = time.monotonic() >= self.deadline
                self.state = "DISPATCH_NOT_STARTED" if late else _final(self.ctx, self.rec, self.started, True) or "started"
            if not (first and self.state == "started"):
                return False
        effect()
        return True

    def settle(self):   # grant gọi trước khi trả: pending ⇒ đóng vĩnh viễn; không chờ effect
        with self.lock:
            if self.state == "pending":
                self.state = "DISPATCH_NOT_STARTED"
            return self.state


# ---- đầu vào ----
def resolve_profile(explicit, env, config):
    """--profile > TL_PROFILE > defaultProfile > vbqppl; phải khớp ĐÚNG một profile."""
    pick = explicit or env.get("TL_PROFILE") or config.get("defaultProfile") or "vbqppl"

    def norm(value):
        return unicodedata.normalize("NFC", str(value)).casefold().strip()

    known = {"vbqppl", "vbthuong", *(config.get("profiles") or {})}
    hits = [name for name in known if norm(name) == norm(pick)]
    _need(hits == [pick], 2, "PROFILE_AMBIGUOUS" if len(hits) > 1 else "PROFILE_UNKNOWN")
    return pick


def _preflight(ctx, mode, expect, profile):
    _need(mode in MODES and (expect is None or _is_int(expect, 1)), 2, "INPUT_INVALID")
    resolve_profile(profile, ctx.env, ctx.config)
    repo = os.path.realpath(ctx.repo) if ctx.repo else ""
    tl_repo = ctx.env.get("TL_REPO")
    _need(not tl_repo or os.path.realpath(tl_repo) == repo, 2, "TL_REPO_MISMATCH")
    for entry in (ctx.env.get("PATH") or "").split(os.pathsep):
        shadow = entry and os.path.isfile(os.path.join(entry, "tl.py"))
        _need(not shadow or os.path.realpath(entry) == os.path.join(repo, "scripts"), 2, "TL_PATH_SHADOW")
    if mode == "offline":   # offline không đòi N, nguồn khoá hay pin
        return
    _need(ctx.store is not None, 2, "KEY_SOURCE_UNDECLARED")
    _need(_is_text(ctx.pinned.get("endpoint")) and _is_text(ctx.pinned.get("deployment")), 2, "WEBAPP_PIN_UNDECLARED")
    name = str(ctx.target)   # host chưa có bản ghi: chặn trước khi tạo gì; bản ghi rỗng được xét lại dưới khoá
    first_host = _name_ok(name) and not os.path.lexists(os.path.join(ctx.root, name, RECORD))
    _need(mode != "apply" or expect is not None or not first_host, 2, "FIRST_HOST_NEEDS_EXPECT")


# ---- đường state: neo danh tính, ghim thư mục, kiểm lại, khoá ----
def _agent_writable(ctx, path, st):
    """nt chưa có phép kiểm ACL hiệu lực ⇒ coi là agent ghi được, trừ khi harness tiêm probe."""
    if ctx.acl_probe is not None:
        return bool(ctx.acl_probe(path))
    return os.name == "nt" or bool(st.st_mode & 0o022)


def _checked_stat(ctx, path, is_kind):
    """lstat một thành phần state: không link/reparse, đúng loại, agent không ghi được. None nếu chưa có."""
    try:
        st = ctx.lstat(path)
    except FileNotFoundError:
        return None
    link = stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & _REPARSE_POINT
    _need(not link, 5, "UNSAFE_LINK")
    _need(is_kind(st.st_mode), 5, "UNSAFE_PATH")
    _need(not _agent_writable(ctx, path, st), 5, "AGENT_WRITABLE_STATE")
    return st


class _Dir:
    """Thư mục state đã xác minh, giữ mở. POSIX: mọi thao tác qua dir_fd; Windows: handle không chia sẻ DELETE.
    fsync trên fd này là primitive flush thư mục của cả hai nền (Windows: FlushFileBuffers trên handle thư mục)."""

    def __init__(self, path, parent=None):
        self.path = path
        if os.name == "nt":   # GENERIC_READ|WRITE · chia sẻ READ|WRITE · OPEN_EXISTING · BACKUP_SEMANTICS|OPEN_REPARSE
            self.fd = msvcrt.open_osfhandle(_winapi.CreateFile(path, 0xC0000000, 3, 0, 3, 0x02200000, 0), 0)
            self.dir_fd = None
        else:   # `parent`: mở qua thư mục cha đã ghim (thư mục vừa tạo), không qua pathname
            where = parent.at(os.path.basename(path)) if parent else path
            self.fd = self.dir_fd = os.open(where, os.O_RDONLY | os.O_DIRECTORY | _NOFOLLOW,
                                            dir_fd=parent.dir_fd if parent else None)

    def at(self, name):
        return name if self.dir_fd is not None else os.path.join(self.path, name)

    def ident(self, name):   # danh tính mục NGAY bây giờ, qua thư mục đã ghim; None nếu vắng
        try:
            return _ident(os.stat(self.at(name), dir_fd=self.dir_fd, follow_symlinks=False))
        except FileNotFoundError:
            return None

    def open(self, name, flags, mode=0o600, expect=None):   # `expect`: handle vừa mở phải ĐÚNG tệp đã neo
        fd = os.open(self.at(name), flags | _NOFOLLOW | _BINARY, mode, dir_fd=self.dir_fd)
        if expect is not None and _ident(os.fstat(fd)) != expect:
            os.close(fd)
            raise _Stop(5, "WRITE_PATH_CHANGED")
        return fd

    def replace(self, src, dst):
        os.replace(self.at(src), self.at(dst), src_dir_fd=self.dir_fd, dst_dir_fd=self.dir_fd)

    def unlink(self, name):
        os.unlink(self.at(name), dir_fd=self.dir_fd)


class _Paths:
    """Đường state neo trong vùng tạm; danh tính (dev, ino) giữ từ lúc neo, kiểm lại ngay trước mọi ghi/xoá."""

    def __init__(self, ctx):
        base = os.path.realpath(ctx.temp_base)
        name = str(ctx.target)
        self.root = os.path.abspath(ctx.root)
        _need(_name_ok(name) and _inside(base, self.root), 5, "UNSAFE_PATH")
        _need(os.path.realpath(self.root) == self.root, 5, "UNSAFE_PATH")
        self.target = os.path.join(self.root, name)
        self.record = os.path.join(self.target, RECORD)
        self.lock = os.path.join(self.target, LOCK_NAME)
        self.proof = os.path.join(self.target, PROOF)
        self.view = self.view_dir = self.digest = None
        if ctx.projection:
            view = os.path.abspath(ctx.projection)
            parent = os.path.dirname(view)
            _need(_inside(base, view) and not _inside(self.root, view), 5, "UNSAFE_PROJECTION")
            _need(os.path.realpath(parent) == parent, 5, "UNSAFE_PROJECTION")
            self.view, self.view_dir = view, parent
        self.ident = {}
        self.pins = {}

    def identity(self, ctx):
        kinds = [(self.root, stat.S_ISDIR), (self.target, stat.S_ISDIR), (self.record, stat.S_ISREG),
                 (self.lock, stat.S_ISREG), (self.proof, stat.S_ISREG)]
        if self.view:
            kinds += [(self.view_dir, stat.S_ISDIR), (self.view, stat.S_ISREG)]
        found = {path: _ident(_checked_stat(ctx, path, kind)) for path, kind in kinds}
        _need(found[self.root] is not None, 5, "UNSAFE_PATH")
        return found

    def anchor(self, ctx, create=False):
        """Kiểm rồi ghim; apply ghim root, tạo đích QUA root và khoá O_EXCL; danh tính mới từ handle, không pathname."""
        self.ident = self.identity(ctx)
        made = create and self.ident[self.target] is None
        if create:
            root = self.pins[self.root] = _Dir(self.root)
        if made:
            os.mkdir(root.at(os.path.basename(self.target)), 0o700, dir_fd=root.dir_fd)
            self.pins[self.target] = _Dir(self.target, root)
            self.ident[self.target] = _ident(os.fstat(self.pins[self.target].fd))
        for path in (self.target, self.view_dir):
            if path and path not in self.pins and self.ident[path] is not None:
                self.pins[path] = _Dir(path)
        self.recheck(ctx)   # thư mục đã ghim đúng là thư mục đã kiểm
        if create and self.ident[self.lock] is None:
            fd = self.pins[self.target].open(LOCK_NAME, os.O_RDWR | os.O_CREAT | os.O_EXCL)
            self.ident[self.lock] = _ident(os.fstat(fd))
            os.close(fd)
        if create:
            ctx.fault("created")
            self.recheck(ctx)

    def recheck(self, ctx):
        """Kiểm lại NGAY trước mỗi ghi/xoá: mọi đường còn đúng danh tính đã neo, thư mục ghim vẫn ở đúng đường đó."""
        now = self.identity(ctx)
        pinned = all(_ident(os.fstat(pin.fd)) == now[path] for path, pin in self.pins.items())   # cả Windows
        _need(now == self.ident and pinned, 5, "WRITE_PATH_CHANGED")

    def close(self):
        for pin in self.pins.values():
            os.close(pin.fd)
        self.pins = {}


def _lock(ctx, paths):
    """Khoá OS HIỆN CÓ (không tạo), thử MỘT lần, chung cho apply/check/grant: bận/chưa có ⇒ rc 3 hoặc deny."""
    _need(paths.ident.get(paths.lock) is not None, 3, "UNVERIFIED")   # chưa từng có writer cho đích này
    paths.recheck(ctx)
    ctx.fault("lock-open")
    fd = paths.pins[paths.target].open(LOCK_NAME, os.O_RDWR, expect=paths.ident[paths.lock])
    try:
        if os.name == "nt":
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        raise _Stop(3, "LOCK_BUSY")
    try:   # đã giữ khoá: mọi đường (đích, bản ghi, khoá, proof) vẫn đúng danh tính đã kiểm
        ctx.fault("locked")
        paths.recheck(ctx)
    except BaseException:
        _unlock(fd)
        raise
    return fd


def _unlock(fd):
    if fd is not None:   # OS cũng tự nhả khi tiến trình chết
        if os.name == "nt":
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        os.close(fd)


# ---- bản ghi authority: đọc có kiểu, xuất bản nguyên khối có bằng chứng độ bền ----
def _hex64(digest):
    return isinstance(digest, str) and len(digest) == 64 and set(digest) <= set("0123456789abcdef")


def _active_ok(active):
    if not isinstance(active, dict) or sorted(active) != sorted(ACTIVE_KEYS):
        return False
    return (_hex64(active["digest"]) and _is_int(active["version"], 1) and _is_int(active["key_epoch"])
            and _is_int(active["pair_epoch"]) and _is_text(active["operation_id"]))


def _receipt_typed(receipt):   # miền giá trị TRƯỚC khi dùng: version int ≥ 1 (không bool/float), chuỗi, giờ UTC
    if not isinstance(receipt, dict) or sorted(receipt) != sorted(RECEIPT_KEYS) or not _is_int(receipt["version"], 1):
        return False
    try:
        texts = all(_is_text(receipt[key]) for key in RECEIPT_KEYS if key != "version")
        return texts and _ts(receipt["checked_at"]) <= _ts(receipt["expires_at"])
    except (TypeError, ValueError, OverflowError):
        return False


def _record_ok(rec):
    if not isinstance(rec, dict) or sorted(rec) != sorted(RECORD_KEYS) or rec["schema"] != RECORD_SCHEMA:
        return False
    if not all(_is_int(rec[key]) for key in ("installed_version", "high_water") + FLOORS):
        return False
    active, receipt = rec["active"], rec["receipt"]
    if active is None:
        return rec["installed_version"] == rec["high_water"] == 0 and receipt is None
    if not _active_ok(active) or not rec["installed_version"] == active["version"] <= rec["high_water"]:
        return False
    if any(active[epoch] < rec[floor] for epoch, floor in EPOCHS):
        return False
    return receipt is None or _receipt_typed(receipt)


def _read_record(paths):
    """Đọc qua handle khớp danh tính đã neo; nhớ digest bytes vừa đọc để đối chiếu bằng chứng bền."""
    ident = paths.ident.get(paths.record)
    if ident is None:   # chưa có thư mục đích hoặc bản ghi lúc neo
        return None
    with os.fdopen(paths.pins[paths.target].open(RECORD, os.O_RDONLY, expect=ident), "rb") as f:
        data = f.read()
    paths.digest = hashlib.sha256(data).hexdigest()
    rec = _loads(data)
    _need(_record_ok(rec), 5, "RECORD_UNVERIFIABLE")
    return rec


def _proven(paths):
    """Bằng chứng barrier khớp ĐÚNG digest + danh tính authority vừa đọc; thiếu/cũ ⇒ False, kể cả sau restart."""
    ident, record = paths.ident.get(paths.proof), paths.ident.get(paths.record)
    if ident is None or record is None:
        return False
    with os.fdopen(paths.pins[paths.target].open(PROOF, os.O_RDONLY, expect=ident), "rb") as f:
        proof = _loads(f.read())
    return proof == {"record_sha256": paths.digest, "record_ident": list(record)}


def _flush_dir(ctx, pin, point="sync-dir"):
    """Flush thư mục đã ghim bằng primitive OS thật; không chứng minh được ⇒ rc 5, không có nhánh 'giả lập'."""
    try:
        ctx.fault(point)
        os.fsync(pin.fd)
    except OSError:
        raise _Stop(5, "DURABILITY_UNVERIFIED")
    return "fsync-dir"


def _write_all(ctx, fd, data):   # ghi ĐỦ byte qua handle stage rồi flush; lỗi ⇒ rc 5
    try:
        view = memoryview(data)
        while view:
            written = _os_write(fd, view)
            _need(written > 0, 5, "DURABILITY_UNVERIFIED")
            view = view[written:]
        ctx.fault("sync-file")
        os.fsync(fd)
    except OSError:
        raise _Stop(5, "DURABILITY_UNVERIFIED")


def _require_delete_sharing(path):
    """Windows: MoveFileEx chỉ báo lỗi 5 chung khi đích đang bị giữ. Mở thử đích với quyền DELETE (tự chia sẻ đủ)
    để holder thiếu FILE_SHARE_DELETE hiện ra tường minh là WinError 32. Lỗi 5 của replace vẫn là rc 5."""
    if os.name == "nt" and os.path.lexists(path):
        _winapi.CloseHandle(_winapi.CreateFile(path, 0x00010000, 7, 0, 3, 0x00200000, 0))


def _publish(ctx, paths, directory, final, data, mode, point):
    """Đường DUY NHẤT xuất bản state: stage O_EXCL (danh tính từ handle) → ghi + flush → kiểm lại; POSIX giữ handle
    tới replace (Windows phải đóng: thiếu FILE_SHARE_DELETE) → stage và đích ĐÚNG tệp đã ghi. Lỗi: chỉ xoá stage
    còn là tệp của lần này."""
    pin = paths.pins[directory]
    name, base = "%s%s.tmp" % (STAGE_PREFIX, os.urandom(8).hex()), os.path.basename(final)
    paths.recheck(ctx)
    fd = pin.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    staged = _ident(os.fstat(fd))
    try:
        _write_all(ctx, fd, data)
        ctx.fault(point)
        if os.name == "nt":
            os.close(fd)
            fd = None
        ctx.fault("replace")
        paths.recheck(ctx)
        _need(pin.ident(name) == staged, 5, "WRITE_PATH_CHANGED")
        _require_delete_sharing(final)
        pin.replace(name, base)
        _need(pin.ident(base) == staged, 5, "WRITE_PATH_CHANGED")
    except Exception as err:
        try:
            if pin.ident(name) == staged:
                pin.unlink(name)
        except OSError:   # không dọn được thì lần apply sau dọn dưới khoá; lỗi gốc vẫn được trả
            pass
        raise _os_stop(err, "STATE_WRITE_FAILED") if isinstance(err, OSError) else err
    finally:
        if fd is not None:
            os.close(fd)
    paths.ident[final] = staged


def _commit(ctx, paths, rec, out, switch):
    """Xuất bản bản ghi authority, flush thư mục, đọc lại qua thư mục đã ghim, kiểm đường, rồi cập nhật bản chiếu."""
    _publish(ctx, paths, paths.target, paths.record, _encode(rec), 0o600, "staged")
    if switch:
        out["switches"] = 1   # con trỏ đã đổi: báo đúng kể cả khi bước sau lỗi
    out["durability"] = _prove(ctx, paths, rec)
    _project(ctx, paths, rec)


def _project(ctx, paths, rec):
    """Bản chiếu metadata cho agent theo bản ghi đã bền; KHÔNG là căn cứ cấp quyền. Ghi khi byte khác (phục hồi)."""
    paths.recheck(ctx)
    if paths.view:
        receipt = rec["receipt"] or {}
        view = _encode({"target": ctx.target, "phase": ctx.phase, "installed_version": rec["installed_version"],
                        "verified_version": receipt.get("version"), "checked_at": receipt.get("checked_at"),
                        "expires_at": receipt.get("expires_at")})
        if paths.ident.get(paths.view) is not None:
            with os.fdopen(paths.pins[paths.view_dir].open(os.path.basename(paths.view), os.O_RDONLY,
                                                           expect=paths.ident[paths.view]), "rb") as f:
                if f.read() == view:
                    return
        _publish(ctx, paths, paths.view_dir, paths.view, view, 0o644, "projection")


def _prove(ctx, paths, rec):
    """Barrier authority: flush thư mục, đọc lại qua handle đã đối chiếu; CHỈ sau đó công bố bằng chứng."""
    durability = _flush_dir(ctx, paths.pins[paths.target])
    _need(_read_record(paths) == rec, 3, "READBACK_MISMATCH")
    proof = {"record_sha256": paths.digest, "record_ident": list(paths.ident[paths.record])}
    _publish(ctx, paths, paths.target, paths.proof, _encode(proof), 0o600, "proof")
    return durability


def read_projection(path):
    """Đường ĐỌC duy nhất của agent: chỉ các khoá metadata an toàn."""
    with open(path, "rb") as f:
        view = _loads(f.read())
    return {key: view.get(key) for key in PROJECTION_KEYS}


def _clean_stages(ctx, paths):   # stage mồ côi của lần crash trước: dưới khoá, qua thư mục ghim, sau kiểm lại
    pin = paths.pins[paths.target]
    for name in os.listdir(pin.path if pin.dir_fd is None else pin.dir_fd):
        if name.startswith(STAGE_PREFIX):
            paths.recheck(ctx)
            pin.unlink(name)


# ---- payload, gói, danh tính, receipt ----
def _lookup(ctx):
    try:
        result = ctx.store.lookup()
    except _NET:
        raise _Stop(3, "STORE_UNREACHABLE")
    ok = isinstance(result, dict) and set(result) == {"payload", "version"}   # không sắp khoá kiểu lẫn
    _need(ok and _is_int(result["version"], 1) and isinstance(result["payload"], bytes), 4, "PAYLOAD_MALFORMED")
    return result["version"], result["payload"]


def _payload(raw, now):
    """Kiểm kiểu/schema; TTL phải biểu diễn được UTC từ `now` TRƯỚC mọi ghi. Sàn xét ở `_run` sau khi đã chốt."""
    p = _loads(raw)
    _need(isinstance(p, dict) and p.get("schema") == SCHEMA, 4, "PAYLOAD_MALFORMED")
    _need(all(_is_text(p.get(key)) for key in PAYLOAD_TEXTS), 4, "PAYLOAD_MALFORMED")
    _need(all(_is_int(p.get(key)) for key in PAYLOAD_INTS) and p["receipt_ttl"] >= 1, 4, "PAYLOAD_MALFORMED")
    try:
        _iso(now + p["receipt_ttl"])
    except (OverflowError, ValueError, OSError):
        raise _Stop(4, "PAYLOAD_MALFORMED")
    return p


def _check_identity(ctx, p):
    pinned = (ctx.pinned["endpoint"], ctx.pinned["deployment"])
    _need((p["TL_WEBAPP"], p["webapp_deployment"]) == pinned, 4, "ENDPOINT_MISMATCH")
    if not ctx.native_auth or not os.path.lexists(ctx.native_auth):
        return
    try:   # chỉ ĐỌC danh tính auth native, không bao giờ ghi đè
        with open(ctx.native_auth, "rb") as f:
            native = _loads(f.read())
        found = (native.get("account_id"), native.get("issuer"))
    except (OSError, AttributeError):
        found = None
    expected = (ctx.dossier.get("account_id"), ctx.dossier.get("issuer"))
    _need(found == expected and all(map(_is_text, expected)), 4, "NATIVE_IDENTITY_MISMATCH")


def _check_bundles(ctx, p):
    from gws_cred_store import decrypt   # dùng lại đúng hàm giải mã; schema gói kiểm tại đây
    for fid_key, sha_key, kind in BUNDLES:
        try:
            blob = ctx.store.fetch(p[fid_key])
        except _NET:
            raise _Stop(3, "STORE_UNREACHABLE")
        _need(isinstance(blob, bytes) and hashlib.sha256(blob).hexdigest() == p[sha_key], 4, "BUNDLE_HASH_MISMATCH")
        try:
            bundle = _loads(decrypt(blob, p["TL_MASTER_KEY"]))
        except ValueError:
            bundle = None
        tags = (BUNDLE_SCHEMA, kind, p["operation_id"])
        ok = isinstance(bundle, dict) and (bundle.get("schema"), bundle.get("kind"), bundle.get("operation_id")) == tags
        _need(ok, 4, "BUNDLE_TAG_OR_SCHEMA")


def _probe(ctx, p):
    try:
        auth = ctx.transport.probe(p["TL_WEBAPP"], p["TL_TOKEN"], p["webapp_deployment"])
    except _NET:
        raise _Stop(3, "WEBAPP_TIMEOUT")
    _need(auth != "denied", 4, "WEBAPP_AUTH_DENIED")
    _need(auth == "ok", 3, "READBACK_MISSING")


def _receipt(ctx, version, digest, now, ttl):
    return {"target": ctx.target, "principal": PRINCIPAL, "phase": ctx.phase, "session": ctx.session,
            "version": version, "auth": "ok", "verified": "sha256:" + digest,
            "checked_at": _iso(now), "expires_at": _iso(now + ttl)}


def _receipt_ok(ctx, rec, now):
    """Receipt phải thuộc đúng đích, principal, pha và phiên; đúng số, digest; còn hạn theo đồng hồ tiêm."""
    receipt = (rec or {}).get("receipt")
    active = (rec or {}).get("active")
    if not receipt or not active:
        return False
    scope = (ctx.target, PRINCIPAL, ctx.phase, ctx.session)
    try:
        return (tuple(receipt[key] for key in RECEIPT_SCOPE) == scope
                and receipt["version"] == active["version"] == rec["installed_version"]
                and receipt["auth"] == "ok"
                and receipt["verified"] == "sha256:" + active["digest"]
                and _ts(receipt["checked_at"]) <= now < _ts(receipt["expires_at"]))
    except (TypeError, ValueError):
        return False


# ---- luồng setup ----
def _run(ctx, mode, expect, paths, out):
    rec = _read_record(paths) or dict(_EMPTY)
    # host mới xét trên authority đã khoá và kiểm kiểu: bản ghi rỗng (high-water 0) cũng phải có N
    _need(mode != "apply" or expect is not None or rec["high_water"] > 0, 2, "FIRST_HOST_NEEDS_EXPECT")
    if mode == "apply":
        _clean_stages(ctx, paths)
    active = rec["active"] or {}
    broker = ctx.broker
    seen = broker.seen
    version, raw = _lookup(ctx)
    digest = hashlib.sha256(raw).hexdigest()
    now = ctx.clock()   # một mẫu cho receipt; cổng chỉ mở sau mẫu MỚI ở bước cuối
    floors = {floor: max(rec[floor], seen[floor]) for floor in FLOORS}

    # payload là bằng chứng thu hồi CHỈ khi xác thực xong (kiểu, số, endpoint, hai gói, auth); khi đó chốt từng sàn
    # NGAY, trước mọi từ chối riêng của request và mọi ghi. Dữ liệu sai/timeout không đổi chốt hay state.
    for known in (active, seen):
        _need(version != known.get("version") or digest == known.get("digest"), 4, "SAME_VERSION_DIGEST_MISMATCH")
    p = _payload(raw, now)
    same = active.get("version") == version
    _check_identity(ctx, p)
    if not same:
        _check_bundles(ctx, p)
    _probe(ctx, p)
    broker.observe(version, digest, p)   # mọi quyết định sau đọc chốt này qua broker.blocked
    # rc 4: tài nguyên cũ hơn mọi thứ đã thấy, kể cả chốt thu hồi trong RAM; ưu tiên dù có expect N
    _need(version >= max(rec["high_water"], seen["version"]), 4, "ALIAS_BELOW_HIGH_WATER")
    _need(expect is None or version <= expect, 4, "ALIAS_BEYOND_EXPECT")
    for epoch, floor in EPOCHS:
        _need(p[floor] >= floors[floor], 4, "FLOOR_LOWERED")
        _need(p[epoch] >= p[floor], 4, "EPOCH_BELOW_FLOOR")
    candidate = {"version": version, "digest": digest, "key_epoch": p["key_epoch"],
                 "pair_epoch": p["pair_epoch"], "operation_id": p["operation_id"]}
    _need(not broker.blocked(candidate), 4, "REVOKED")

    # rc 3 chỉ sau mọi kiểm rc 4: alias trễ hợp lệ là chờ, nhưng không được che xung đột
    _need(expect is None or version >= expect, 3, "ALIAS_NOT_YET")
    wrote = False
    if mode == "check":
        _need(same, 3, "UPDATE_PENDING")
    else:
        if not same:
            rec = dict(rec, active=candidate, installed_version=version, high_water=version, receipt=None,
                       min_key_epoch=p["min_key_epoch"], min_pair_epoch=p["min_pair_epoch"])
            _commit(ctx, paths, rec, out, switch=True)
            ctx.fault("replaced")
        if not _receipt_ok(ctx, rec, now):   # cùng version + digest: chỉ hoàn thiện bằng chứng
            rec = dict(rec, receipt=_receipt(ctx, version, digest, now, p["receipt_ttl"]))
            _commit(ctx, paths, rec, out, switch=False)
            wrote = True
        elif not _proven(paths):   # barrier lần trước lỗi: apply xuất bản lại dưới khoá rồi mới công bố bằng chứng
            _commit(ctx, paths, rec, out, switch=False)
        else:
            _project(ctx, paths, rec)
    # mở cổng ở bước CUỐI: readback authority + barrier, RỒI mẫu đồng hồ mới dưới mutex (`_final`)
    ctx.fault("readback")
    final = _read_record(paths)
    _need(_receipt_ok(ctx, final, now), 3, "RECEIPT_INVALID")
    _need(_proven(paths), 5, "DURABILITY_UNVERIFIED")
    reason = broker.open(ctx, final, now)
    if reason and wrote:   # pending sau switch: receipt vừa ghi không được để lại như đã xác minh
        _commit(ctx, paths, dict(final, receipt=None), out, switch=False)
    _need(reason is None, 4 if reason == "REVOKED" else 3, reason)


def setup(ctx, mode, expect=None, profile=None):
    """Điểm vào của harness: trả {mode, rc, reason, switches[, state, detail, durability]}."""
    ctx.broker.close("SETUP_IN_PROGRESS")   # mọi lỗi, kể cả ngoại lệ bất ngờ, để cổng đóng
    out = {"mode": mode, "switches": 0}
    lock = paths = None
    try:
        _preflight(ctx, mode, expect, profile)
        paths = _Paths(ctx)
        paths.anchor(ctx, create=(mode == "apply"))
        if mode == "offline":   # chỉ báo trạng thái đã có, chưa xác minh; không lookup
            rec = _read_record(paths) or _EMPTY
            out["state"] = {"installed_version": rec["installed_version"], "high_water": rec["high_water"],
                            "verified_version": (rec["receipt"] or {}).get("version")}
            raise _Stop(3, "OFFLINE_UNVERIFIED")
        if mode == "apply":
            # MỖI apply flush root (mục đích lần cài đầu) và đích (rename lần trước) trước khoá/lookup; lỗi ⇒ rc 5
            _flush_dir(ctx, paths.pins[paths.root], "sync-root")
            out["durability"] = _flush_dir(ctx, paths.pins[paths.target])
        lock = _lock(ctx, paths)
        _run(ctx, mode, expect, paths, out)
        out.update(rc=0, reason="VERIFIED")
    except _Stop as stop:
        out.update(rc=stop.rc, reason=stop.reason, detail=stop.detail)
    except OSError as err:
        stop = _os_stop(err, "STATE_IO_ERROR")
        out.update(rc=stop.rc, reason=stop.reason, detail=stop.detail)
    finally:
        _unlock(lock)
        if paths:
            paths.close()
    if out["rc"] != 0:
        ctx.broker.close(out["reason"])
    return out


# ---- cổng cấp phép ----
def grant(ctx, op, session):
    """Điểm cấp DUY NHẤT; giữ khoá OS từ đọc bản ghi tới hết dispatch; mọi deny đóng cổng trước khi trả."""
    broker = ctx.broker
    broker.seq += 1
    seq = broker.seq
    reason = "OP_NOT_ALLOWED" if op not in OPS else "WRONG_SCOPE" if session != ctx.session else None
    if reason is None:
        lock = paths = None
        try:
            paths = _Paths(ctx)
            paths.anchor(ctx)
            lock = _lock(ctx, paths)   # giữ tới hết dispatch
            reason = _decide(ctx, paths, op, seq)
        except _Stop as stop:
            reason = stop.reason
        except OSError as err:
            reason = _os_stop(err, "STATE_IO_ERROR").reason
        finally:
            _unlock(lock)
            if paths:
                paths.close()
        if reason is not None:
            broker.close(reason)
    return {"seq": seq, "op": op, "allow": reason is None, "reason": reason or "ALLOW"}


def _decide(ctx, paths, op, seq):
    """Một lần cấp dưới khoá OS: receipt → freshness → `_final` → dispatch qua gate (`_final` LẠI tại biên effect).
    Không giữ broker.mutex khi chờ transport. None khi đã dispatch và được xác nhận, hoặc lý do deny."""
    broker = ctx.broker
    rec = _read_record(paths)
    started = ctx.clock()
    if not _receipt_ok(ctx, rec, started):
        return "RECEIPT_INVALID"
    if not _proven(paths):
        return "DURABILITY_UNVERIFIED"
    reason = _freshness_reason(ctx, broker, rec)
    if reason:
        return reason
    with broker.mutex:
        reason = _final(ctx, rec, started, True)
    if reason:
        return reason
    gate = _Gate(ctx, rec, started)   # hạn chót + quyết định kiểm TẠI biên effect, không chỉ ở phía chờ
    try:
        _bounded(ctx.transport.forward, op, seq, gate)
        failed = False
    except _NET:
        failed = True
    state = gate.settle()   # chưa bắt đầu (kể cả hết hạn/từ chối): chắc chắn không gửi, kể cả về sau
    if state != "started":
        return state
    # đã bắt đầu đúng hạn mà chưa xác nhận: trạng thái chưa rõ, không tự retry, không khai hoàn tác được
    return "DISPATCH_UNCONFIRMED" if failed else None


def _freshness_reason(ctx, broker, rec):
    """Freshness online phải trỏ ĐÚNG authority đã lưu; chỉ bằng chứng đúng kiểu/miền/đích, không mâu thuẫn số đã
    biết mới được chốt, TRƯỚC khi xét, nên một sàn lùi không che sàn anh em vừa tăng."""
    try:
        evidence = _bounded(ctx.transport.freshness, ctx.target, PRINCIPAL, ctx.phase, ctx.session)
    except _NET:
        return "UNVERIFIED"
    typed = isinstance(evidence, dict) and all(type(evidence.get(k)) is t for k, t in EVIDENCE_TYPES.items())
    if not (typed and _hex64(evidence["digest"]) and min(evidence[k] for k in ("version",) + FLOORS) >= 0
            and evidence["target"] == ctx.target):
        return "UNVERIFIED"
    active = rec["active"]
    for known in (active, broker.seen):   # cùng số khác digest: không phải bằng chứng thu hồi tin được
        if evidence["version"] == known["version"] and evidence["digest"] != known["digest"]:
            return "STALE"
    regressed = any(evidence[floor] < max(rec[floor], broker.seen[floor]) for floor in FLOORS)
    broker.observe(evidence["version"], evidence["digest"], evidence, revoked=evidence["revoked"])
    if evidence["revoked"] or broker.blocked(active):
        return "REVOKED"
    if regressed:
        return "FLOOR_REGRESSION"
    if (evidence["version"], evidence["digest"]) != (active["version"], active["digest"]):
        return "STALE"
    return None


def cli_main(a):
    """CLI thật CHƯA có adapter: thoát trước mọi dò host/credential; không lookup/switch/ghi."""
    mode = "apply" if getattr(a, "apply", False) else ("offline" if getattr(a, "offline", False) else "check")
    expect = getattr(a, "expect_version", None)
    if expect is not None and expect < 1:
        rc, reason = 2, "EXPECT_VERSION_INVALID"
    elif mode == "offline":
        rc, reason = 3, "OFFLINE_UNVERIFIED"
    else:
        rc, reason = 5, "NO_ADAPTER"
    print(json.dumps({"schema": "env_setup.v1", "mode": mode, "rc": rc, "reason": reason,
                      "lookups": 0, "switches": 0, "writes": 0}, sort_keys=True))
    return rc
