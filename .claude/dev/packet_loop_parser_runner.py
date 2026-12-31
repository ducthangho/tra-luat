"""Parser runner: admit one qualified lab profile, grant the wrapper its run region and supervise receipt publication.

`run` takes its pin and health registry only from the administrator-protected lab location fixed below and proves the OS
grant again on every invocation. `qualify-fixture` drives the same lifecycle on synthetic operator-supplied resources and
prints raw per-case logs for an auditor; nothing it writes is ever read by `run`. `confirm` is the caller's step after it has seen the launcher exit: until then a healthy verdict is provisional and admits nothing. The caller consumes the delivered bytes and never opens the announced name again: nothing protects that name once the launcher has let go.
Lab layout (operator-placed, administrator-only): launch.json {"lab" (Windows), "store", "uids": [run, reader] (WSL2), "pwsh", "artifacts" (the preloaded pinned parser artifacts, read by the t37 harness only)}; in `approved` beside it (Windows:
<lab>/wp1663-approved) record.json {"kind": "approved", "receipts", "not_after", "profile", "so_key", "the_he", "incident", "so_id"}, digest (its owner-confirmed SHA-256) and the append-only health ledger so-<so_key>/ (lock `khoa`, entries `<seq>.json`): launch.json also carries "run_seconds" and "du_tru_giay" (D). The old overwritten state.json is neither read nor written. A refusal prints the observed values.
"""
import contextlib
import ctypes
import errno
import hashlib
import json
import math
import ntpath
import os
import platform
import posixpath
import queue
import re
import socket
import stat
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

SELF = Path(__file__).resolve()
HERE, WINDOWS = SELF.parent, platform.system() == "Windows"
BUILD = (SELF.name, "chay-cong-windows.ps1", "packet_loop_markdown_stage.py", "packet_loop_markdown.py", "packet_loop_test.py", "packet_loop_markdown_html.mjs", "packet_loop_markdown_lock.json", "packet_loop.py", "launcher.py")  # What an approval pins by content beside the exact commit and tree of a checkout without uncommitted changes: the helper, the wrapper, the stager, both parser consumers, the HTML driver, the parser lock, and the validator and launcher module the selftest loads. A checkout that lacks one of them is refused.
START, CONFIRM, TAIL, SLICE = 3.0, 1.0, 0.25, 0.2  # Seconds before the one cutoff C: last install permit, confirmation, observed absence. SLICE bounds one recovery step.
TMP, FINAL, STAGE_MIB = "receipt.tmp", "receipt.json", 256
ROLES, READERS, HEALTHY = ("recovery", "keeper", "publisher", "verifier", "observer"), ("verifier", "observer"), ("published", "recovered", "idle")  # The first two roles are the disposition contenders, the first four hold the sealed object or its name.
WRITES = (0x2, 0x4, 0x40, 0x10000) if WINDOWS else (os.W_OK,)  # Asked one by one of a lowered role: add file, add directory, delete child, delete (POSIX: write on the directory). Each must be denied on its own.
LOWERED = (*READERS, "worker", "wrapper")  # Roles that never get the launcher's own rights: the readers, the worker probe and, on Windows, the wrapper itself. Windows drops each to Low integrity while it is still suspended, and a reader once more, to Untrusted, as soon as it has loaded and before it is asked anything about a file: the run region is labelled Low for the worker, so a reader left at Low could write there. WSL2 runs each under a UID of its own.
LOW, UNTRUSTED = "S-1-16-4096", "S-1-16-0"  # Mandatory integrity levels. The controller reads each role's level from the role's own token, never from what the role says.
if WINDOWS:
    import msvcrt
    from ctypes import wintypes
    from multiprocessing.connection import Client
    K, H, D, B = ctypes.WinDLL("kernel32", use_last_error=True), wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL
    for _name, _result, *_args in (("CreateFileW", H, wintypes.LPCWSTR, D, D, ctypes.c_void_p, D, D, H), ("OpenProcess", H, D, B, D), ("GetCurrentProcess", H), ("WaitForSingleObject", D, H, D),
                                   ("CloseHandle", B, H), ("DuplicateHandle", B, H, H, H, ctypes.POINTER(H), D, B, D), ("CreateJobObjectW", H, ctypes.c_void_p, wintypes.LPCWSTR), ("AssignProcessToJobObject", B, H, H), ("TerminateJobObject", B, H, D),
                                   ("SetInformationJobObject", B, H, ctypes.c_int, ctypes.c_void_p, D), ("QueryInformationJobObject", B, H, ctypes.c_int, ctypes.c_void_p, D, ctypes.c_void_p), ("IsProcessInJob", B, H, H, ctypes.c_void_p),
                                   ("GetFileInformationByHandleEx", B, H, ctypes.c_int, ctypes.c_void_p, D), ("SetFileInformationByHandle", B, H, ctypes.c_int, ctypes.c_void_p, D),
                                   ("WriteFile", B, H, ctypes.c_void_p, D, ctypes.POINTER(D), ctypes.c_void_p), ("FlushFileBuffers", B, H), ("GetTickCount64", ctypes.c_ulonglong)):
        getattr(K, _name).restype, getattr(K, _name).argtypes = _result, _args  # Typed, so that 64-bit handles survive the call.
else:
    import fcntl
class Refused(Exception):
    """Admission denied before any effect. The message is the recorded reason."""
def now():
    """Seconds on the OS monotonic counter that the wrapper's Stopwatch reads, so both sides share one clock: CPython's performance counter is that counter itself, CLOCK_MONOTONIC or QueryPerformanceCounter over its frequency, with no origin of its own."""
    return time.perf_counter()
def ok(result):
    if not result:
        raise ctypes.WinError(ctypes.get_last_error())
    return result
def digest(value):
    """SHA-256 of bytes, or of the canonical JSON of anything else."""
    return hashlib.sha256(value if isinstance(value, bytes) else json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
def so_key(seen):
    """Key of the health ledger: the digest of the observed profile without `approval`, so that the ledger directory and its lock `khoa` stay the same object across every generation the owner approves. The approval digest lives only in the pin and in each entry's `approval` field."""
    return digest({key: value for key, value in seen.items() if key != "approval"})
def opened(path, access, share, mode=3, flags=0x02200000):
    """Windows handle on the object at a name itself, directories included, without following a reparse point."""
    handle = K.CreateFileW(str(path), access, share, None, mode, flags, None)
    return ok(handle not in (None, H(-1).value)) and handle
def shut(handle):
    """Close one reference. True only when the OS itself says that it closed."""
    return bool(K.CloseHandle(handle)) if WINDOWS else os.close(handle) is None
def let(handle):
    """Close a reference that is on no list: the OS's own no is a failure of the step that held it, never passed over."""
    ok(shut(handle))
def bounded(limit, step):
    """Run one OS call that may stall off the calling thread and wait for it no longer than `limit`. True only when it has completed by then: a call that was merely started in time, or failed, is no completion."""
    done = []
    def run():
        with contextlib.suppress(OSError, ValueError):
            step()
            done.append(now())
    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(max(0.0, limit - now()))
    return bool(done) and done[0] < limit
def identity(handle):
    """Volume and file ID of an open object, in the encoding the wrapper and the stage module already use."""
    if WINDOWS:
        data = ctypes.create_string_buffer(24)
        ok(K.GetFileInformationByHandleEx(handle, 18, data, 24))
        return data.raw.hex().upper()
    info = os.fstat(handle)
    return struct.pack("<IIQ", os.major(info.st_dev), os.minor(info.st_dev), info.st_ino).hex().upper()
def plain(handle):
    """Is the open object itself a directory and no reparse point? Asked of the handle, never of a name."""
    if not WINDOWS:
        return stat.S_ISDIR(os.fstat(handle).st_mode)
    tag = ctypes.create_string_buffer(8)  # FILE_ATTRIBUTE_TAG_INFO: the attributes come first.
    return bool(K.GetFileInformationByHandleEx(handle, 9, tag, 8)) and struct.unpack_from("<L", tag)[0] & 0x410 == 0x10
_STATES, _UNISSUED = [], []
is_held = lambda h: any(h in (s.get("kept"), s.get("stage"), s.get("dir"), s.get("held"), *(s.get("members") or {}).values()) for s in _STATES)
def unwind(handle, exc):
    try:
        let(handle)
    except BaseException as c_exc:
        raise OSError(f"{exc}; close failed: {c_exc}") from exc
def with_state(fn):
    def wrapped(state, request):
        _STATES.append(state)
        try:
            return fn(state, request)
        finally:
            _STATES.pop()
    return wrapped
def unissued(fn):
    def wrapped(*a, **kw):
        _UNISSUED.append(box := [])
        try:
            return fn(*a, **kw)
        except BaseException as exc:
            _ = box and unwind(box.pop(), exc)
            raise
        finally:
            _UNISSUED.pop()
    return wrapped
@unissued
def created(path, access=0x80, share=7, parent_id=None):
    if WINDOWS:
        above = opened_as(os.path.dirname(path), 0x81, 3, parent_id, "the parent is not the object its creator holds") if parent_id else None
        try:
            _UNISSUED[-1].append(handle := opened(path, access, share, 1, 0x03200010))
        except BaseException as exc:
            _ = above and unwind(above, exc)
            raise
        else:
            if above:
                let(above)
    else:
        parent = os.open(os.path.dirname(path), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            if parent_id and identity(parent) != parent_id:
                raise OSError("the parent is not the object its creator holds")
            owner = os.fstat(parent)
            if owner.st_uid != os.geteuid() or owner.st_mode & 0o022:
                raise OSError("exclusive creation cannot be shown: the held parent is not this principal's alone to write")
            os.mkdir(os.path.basename(path), 0o755, dir_fd=parent)
            _UNISSUED[-1].append(handle := os.open(os.path.basename(path), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent))
        except BaseException as exc:
            unwind(parent, exc)
            raise
        os.close(parent)
    if not plain(handle):
        raise OSError("the directory was not created as a plain directory")
    return handle
def content(handle):
    """The bytes behind an open handle, which stays open: whoever hashes them and whoever consumes them use this one read."""
    if WINDOWS:
        copy = H()
        ok(K.DuplicateHandle(K.GetCurrentProcess(), handle, K.GetCurrentProcess(), ctypes.byref(copy), 0, False, 2))
        handle = msvcrt.open_osfhandle(copy.value, os.O_RDONLY)
    with os.fdopen(handle if WINDOWS else os.dup(handle), "rb") as stream:
        stream.seek(0)
        return stream.read()
def token_sid(kind, process=None):
    """A SID from a process token, read through the OS: kind 1 is the user, 25 the mandatory integrity label."""
    api, token, size, text = ctypes.WinDLL("advapi32", use_last_error=True), H(), D(), ctypes.c_wchar_p()
    ok(api.OpenProcessToken(H(process or K.GetCurrentProcess()), 8, ctypes.byref(token)))
    try:
        api.GetTokenInformation(token, kind, None, 0, ctypes.byref(size))
        data = ctypes.create_string_buffer(size.value)
        ok(api.GetTokenInformation(token, kind, data, size, ctypes.byref(size)))
        ok(api.ConvertSidToStringSidW(ctypes.c_void_p.from_buffer(data), ctypes.byref(text)))
    finally:
        let(token.value)
    return text.value
def lower(process, level=LOW):
    """Drop a Windows process token to a lower integrity level. The controller does it to every lowered role while that is still suspended: the OS then denies the role every write-up from its first instruction. A reader is dropped once more, to Untrusted, once it has loaded. False when the OS did not apply it, or did not close the token again."""
    api, token, sid = ctypes.WinDLL("advapi32", use_last_error=True), H(), ctypes.c_void_p()
    label = api.ConvertStringSidToSidW(level, ctypes.byref(sid)) and struct.pack("PLL", sid.value, 0x20, 0)  # TOKEN_MANDATORY_LABEL: the SID with SE_GROUP_INTEGRITY.
    if not (label and api.OpenProcessToken(H(process), 0x88, ctypes.byref(token))):  # TOKEN_ADJUST_DEFAULT | TOKEN_QUERY
        return False
    done = api.SetTokenInformation(token, 25, label, len(label))
    return bool(shut(token.value) and done)
def labelled(handle, level=LOW):
    """Give a directory this launcher created and holds (with WRITE_OWNER) a low mandatory label, inherited by everything made below it: the one place a role of that level may write (the run region: Low, the worker and not the readers). Set on the held handle itself by the kernel's own call, which needs no right but WRITE_OWNER, reads nothing back and opens no name. False when the OS did not apply it; no other object's rights are touched."""
    api, descriptor = ctypes.WinDLL("advapi32", use_last_error=True), ctypes.c_void_p()
    parsed = api.ConvertStringSecurityDescriptorToSecurityDescriptorW(f"S:(ML;OICI;NW;;;{level})", 1, ctypes.byref(descriptor), None)
    return bool(parsed and api.SetKernelObjectSecurity(H(handle), 0x10, descriptor))  # LABEL_SECURITY_INFORMATION, with the label ACE of the parsed descriptor.
def proven(handle, expected, what, own=None):
    try:
        return handle if identity(handle) == expected else (_ for _ in ()).throw(OSError(what))
    except BaseException as exc:
        _ = (not is_held(handle) if own is None else own) and unwind(handle, exc)
        raise
def guard_opened_as(fn):
    max_ln = max(ln for _, _, ln in fn.__code__.co_lines() if ln)
    def wrapped(*a, **kw):
        called, seen, orig = [], [], globals()["shut"]
        globals()["shut"] = lambda h: (called.append(h), seen.append(r := orig(h)), r)[2]
        try:
            return fn(*a, **kw)
        except BaseException as exc:
            globals()["shut"], tb = orig, exc.__traceback__
            while tb and tb.tb_frame.f_code is not fn.__code__:
                tb = tb.tb_next
            if called and (not seen or not seen[0]):
                raise OSError(f"{a[4] if len(a) > 4 else kw.get('what', exc)}; close failed: {exc}") from exc
            _ = not called and tb and "handle" in tb.tb_frame.f_locals and tb.tb_lineno < max_ln - 1 and unwind(tb.tb_frame.f_locals["handle"], exc)
            raise
        finally:
            globals()["shut"] = orig
    return wrapped
@guard_opened_as
def opened_as(path, access, share, expected, what):
    handle = opened(path, access, share)
    if identity(handle) != expected:
        shut(handle)
        raise OSError(what)
    return handle
def dispose(handle, own=None):
    try:
        if WINDOWS and not K.SetFileInformationByHandle(handle, 21, struct.pack("<L", 3), 4):
            ok(K.SetFileInformationByHandle(handle, 4, b"\1", 1))
    except BaseException as exc:
        _ = (not is_held(handle) if own is None else own) and unwind(handle, exc)
        raise
    ok(shut(handle))  # The classic disposition takes effect with this close: one that failed affirms nothing.
def admin_only(target, extra=()):
    """Mockable OS observation: may only the administrator (plus `extra` Windows trustees) change this object?"""
    if not WINDOWS:
        info = os.stat(target, follow_symlinks=False)
        return info.st_uid == 0 and not info.st_mode & 0o022
    out, descriptor, api = ctypes.c_wchar_p(), ctypes.c_void_p(), ctypes.WinDLL("advapi32", use_last_error=True)
    if api.GetNamedSecurityInfoW(ctypes.c_wchar_p(str(target)), 1, 5, None, None, None, None, ctypes.byref(descriptor)):
        raise OSError(f"cannot read the security descriptor of {target}")
    ok(api.ConvertSecurityDescriptorToStringSecurityDescriptorW(descriptor, 1, 5, ctypes.byref(out), None))
    owner, allowed = re.match(r"O:(.+?)D:", out.value), {"BA", "SY", *extra}
    aces = re.findall(r"\(([^;]*);([^;]*);([^;]*);[^;]*;[^;]*;([^)]*)\)", out.value)  # Type, flags, rights and trustee of each ACE.
    loose = [ace for ace in aces if ace[0] != "D" and "IO" not in ace[1] and ace[3] not in allowed and (ace[0] != "A" or ace[2] not in ("FR", "0x1200a9", "0x120089"))]  # Others: plain read only.
    return bool(owner) and owner[1] in allowed and "NO_ACCESS_CONTROL" not in out.value and not loose
def guarded(path):
    """Bytes of an authority file. Its parent and itself must be administrator-only before anything is read."""
    if not (admin_only(path.parent) and admin_only(path)):
        raise Refused(f"authority object is not administrator-only: {path}")
    return path.read_bytes()
def lab():
    """The protected launch configuration. The OS fixes its place; the candidate, env, argv and workers cannot."""
    if not WINDOWS:
        return Path("/var/lib/tra-luat/wp1663/launch.json")
    system = ctypes.create_unicode_buffer(260)
    ok(K.GetSystemWindowsDirectoryW(system, 260))
    return Path(Path(system.value).anchor, "ProgramData", "tra-luat", "wp1663", "launch.json")
def profile(config, pinned):
    """This runner as observed now. The approved record must name exactly this, and the health registry is keyed by it."""
    store = config["store"]
    if WINDOWS:
        name, serial, held = ctypes.create_unicode_buffer(64), D(), opened(store, 0x80, 7)
        ok(K.GetVolumeInformationByHandleW(H(held), None, 0, ctypes.byref(serial), None, None, name, 64))  # Asked of the store's own handle: the volume that actually holds the region answers, also behind a mount point or junction.
        volume, who = f"{name.value}:{serial.value:08X}:{K.GetDriveTypeW(Path(store).anchor)}", token_sid(1)  # Drive type 3 is a fixed local disk.
        let(held)
    else:
        device, who = os.stat(store).st_dev, f"uid:{os.geteuid()}"
        kinds = {row.split()[2]: row.split(" - ")[1].split()[0] for row in Path("/proc/self/mountinfo").read_text().splitlines()}
        volume = f"{kinds[f'{os.major(device)}:{os.minor(device)}']}:{os.statvfs(store).f_fsid:016X}"  # The type and the filesystem's own ID of the volume that holds the store.
    git = ["git", "-c", "safe.directory=*", "-C", str(HERE)]  # Command scope, for these two read-only queries alone: no machine-wide trust is written or needed.
    source = subprocess.run([*git, "rev-parse", "HEAD", "HEAD^{tree}"], capture_output=True, text=True, check=False).stdout.split()  # Exact commit and tree of this checkout, read only.
    dirty = subprocess.run([*git, "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True, check=False)
    source = source if dirty.returncode == 0 and not dirty.stdout.strip() else []  # A tracked file that differs from the commit makes HEAD and tree say nothing about the bytes that would run.
    build = {name: digest(path.read_bytes()) if (path := HERE / name).is_file() else None for name in BUILD}
    checkout = None if WINDOWS else f"uid:{os.stat(HERE.parents[1]).st_uid}"  # WSL2: who owns the checkout the run identity will read.
    return dict(algorithm="sha256", platform=f"{platform.system()}-{platform.machine().lower()}", release=platform.release(), host=platform.node(), filesystem=volume, source=source, build=build, checkout=checkout, config=digest(config), provisioner=who, approval=pinned)
def approved_dir(config, launch):
    """The owner's approval directory beside the launch configuration: pin, digest and the health ledger `so-<key>`."""
    return Path(config["lab"]) / "wp1663-approved" if WINDOWS else Path(launch).parent / "approved"
REASONS = {  # The six causes `qualified` refuses for, each with a message of its own (R3 section 4 point 3).
    1: "(1) cha của gốc lab không đạt: không tồn tại, hay không chỉ quản trị ghi được",
    2: "(2) thiếu launch.json",
    3: "(3) có launch.json mà thiếu record.json hay digest",
    4: "(4) sai HEAD",
    5: "(5) sai tree",
    6: "(6) sai build",
}
def qualified(launch=None, observe=None):
    """Everything that must hold before any effect, short of the ledger lock. Only the in-process injection of RT passes `launch`; `run` uses the fixed place of `lab()`. Returns the configuration, the observed profile, the pinned digest, the approval directory, the parsed pin and its exact bytes (the snapshot every later step compares again under `khoa`)."""
    launch = Path(launch or lab())
    try:
        parent_fine = launch.parent.is_dir() and admin_only(launch.parent)
    except OSError:
        parent_fine = False
    if not parent_fine:
        raise Refused(f"{REASONS[1]}: {launch.parent}")
    if not launch.is_file():
        raise Refused(f"{REASONS[2]}: {launch}")
    config = json.loads(guarded(launch))
    approved = approved_dir(config, launch)
    if not ((approved / "record.json").is_file() and (approved / "digest").is_file()):
        raise Refused(f"{REASONS[3]}: {approved}")
    pin_bytes, pinned = guarded(approved / "record.json"), guarded(approved / "digest").decode("ascii").strip()
    record = pin_bytes
    if digest(record) != pinned:
        raise Refused("approved record differs from the owner-confirmed digest")
    record, seen, uids = json.loads(record), (observe or profile)(config, pinned), config.get("uids") or []  # `observe`: only the in-process injection of RT passes a synthetic observation, as a parameter; nothing patches the module.
    approved_profile = record.get("profile") if isinstance(record.get("profile"), dict) else {}
    source, want = seen.get("source") or [], approved_profile.get("source") or []
    if len(source) == 2 and len(want) == 2 and source[0] != want[0]:  # HEAD, tree and build are each compared on their own, so that each mismatch carries its own cause.
        raise Refused(f"{REASONS[4]}: observed {source[0]}, approved {want[0]}")
    if len(source) == 2 and len(want) == 2 and source[1] != want[1]:
        raise Refused(f"{REASONS[5]}: observed {source[1]}, approved {want[1]}")
    if None not in seen["build"].values() and approved_profile.get("build") != seen["build"]:
        raise Refused(f"{REASONS[6]}: {sorted(name for name in seen['build'] if (approved_profile.get('build') or {}).get(name) != seen['build'][name])}")
    fits = dict(Windows=seen["platform"] == "Windows-amd64" and re.fullmatch("NTFS:[0-9A-F]{8}:3", seen["filesystem"]), Linux=seen["platform"] == "Linux-x86_64" and seen["release"].lower().endswith("microsoft-standard-wsl2") and seen["filesystem"].split(":")[0] == "ext4" and sorted({0, *uids})[1:] == sorted(uids) and len(uids) == 2 and seen["checkout"] == f"uid:{uids[0]}")
    if not fits.get(platform.system()) or len(seen["source"]) != 2:  # Checked on what is observed now, before the record is consulted: an approval cannot widen the supported set.
        raise Refused(f"unsupported profile: only Windows x64 on a fixed local NTFS volume, or WSL2 Linux x64 on ext4 with two distinct non-root run identities and the lab's isolated checkout copy owned by the run identity, from a checkout without uncommitted changes whose commit and tree can be read; observed {json.dumps(seen)}")
    if None in seen["build"].values():  # Every file the gate executes is pinned by content: an absent one cannot be approved as absent.
        raise Refused(f"the checkout lacks a pinned build member: {sorted(name for name, pin in seen['build'].items() if pin is None)}")
    wrong = [key for key in seen if key != "approval" and record.get("profile", {}).get(key) != seen[key]]
    if record.get("kind") != "approved" or not record.get("receipts") or wrong:
        raise Refused(f"approved record is fixture output, lacks audited receipts or names another runner: {wrong}; observed {json.dumps(seen)}")
    if record["not_after"] <= time.time():  # Seconds since the epoch, set by the owner with the approval.
        raise Refused("approval expired")
    if WINDOWS and not admin_only(config["store"], (token_sid(1),)):
        raise Refused("the operator-granted region is writable by other principals")
    if not WINDOWS and (os.geteuid() or not hasattr(os, "unshare")):
        raise Refused("the WSL2 provisioner needs the lab's administrative identity and Python 3.12")
    if record.get("so_key") != so_key(seen) or so_key(dict(approved_profile, approval=None)) != so_key(seen):  # The pin names the ledger key it was approved for, recomputed from the observed profile without `approval`.
        raise Refused(f"approved record names another ledger key: pin {record.get('so_key')}, observed {so_key(seen)}")
    return config, seen, pinned, approved, record, pin_bytes
# ---- The append-only health ledger (R3 section 1). It replaces the overwritten `state.json` registry entirely: nothing reads or writes that file any more.
SCHEMA, ORDER = "so-khoe.v1", ("inflight", "settling", "available", "ben", "xac:W", "xong", "ket")
COMMON = ("schema", "seq", "kind", "profile", "approval", "the_he", "prev", "prev_id")
RUNF = ("run_id", "C", "D", "boot_id")
FIELDS = {  # Required fields of each kind besides COMMON. Exactly these keys: a missing, forbidden or unknown field is a wrong schema, i.e. a torn entry.
    "operator": (),
    "xac:operator": ("nguoi", "muc", "muc_sha256", "muc_id"),
    "inflight": (*RUNF, "luc"),
    "settling": (*RUNF, "E", "digest_E", "H", "quyet_luc"),
    "available": RUNF,
    "ben": (*RUNF, "moc_truoc_chot"),
    "xac:W": (*RUNF, "nguoi", "muc", "muc_sha256", "muc_id", "bien_nhan"),
    "xong": (*RUNF, "muc", "muc_sha256", "muc_id", "H", "sau_dau"),
    "ket": (*RUNF, "muc", "muc_sha256", "muc_id", "bien_nhan_cuoi"),
    "muon": (*RUNF, "ly_do"),
    "suspended": (*RUNF, "ly_do"),
}
PHASES = {"admission": 0, "settle": 1, "confirm": 2, "chot": 3, "xac": 4, "ket": 6}  # Length of the current run's prefix each phase requires (R3 section 1 point 7).
ENTRY, PROBE = re.compile(r"(\d{12})\.json"), re.compile(r"do-\d+-[0-9a-f]{32}")
MARK = re.compile(r"\d{1,12}\.\d{6}")
FS_APPEND_FL, FS_IMMUTABLE_FL = 0x20, 0x10
WIN_DIR_DENIED = (("DELETE", 0x10000), ("FILE_DELETE_CHILD", 0x40), ("FILE_ADD_SUBDIRECTORY", 0x4), ("WRITE_DAC", 0x40000), ("WRITE_OWNER", 0x80000))  # Every right the ledger directory denies, asked one by one. 0x2 (FILE_ADD_FILE) is granted and never asked.
WIN_ENTRY_DENIED = (("FILE_WRITE_DATA", 0x2), ("FILE_APPEND_DATA", 0x4), ("FILE_WRITE_EA", 0x10), ("FILE_WRITE_ATTRIBUTES", 0x100), ("DELETE", 0x10000), ("WRITE_DAC", 0x40000), ("WRITE_OWNER", 0x80000))
class Late(Exception):
    """The clock passed an entry's gate before its commit mark: the entry stays unmarked, i.e. torn."""
def canon(value):
    """The one-line canonical JSON of an entry or a receipt."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
def mark(seconds):
    """A mark on the shared counter as recorded: six decimals."""
    return f"{seconds:.6f}"
def us(value):
    """Integer microseconds of a recorded mark: a string of exactly six decimals, or a finite non-negative number that is first written as one. None for a missing, mistyped, NaN, infinite or overflowing mark: every comparison of marks goes through here."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        value = mark(value) if math.isfinite(value) and 0 <= value < 1e12 else None
    return int(value.replace(".", "")) if isinstance(value, str) and MARK.fullmatch(value) else None
def role_of(data):
    """`kind`, or for a certification `xac:<nguoi>`: the roles the grammar and the schema distinguish."""
    return f"xac:{data.get('nguoi')}" if data.get("kind") == "xac" else data.get("kind")
def told(E, event, role):
    """The one reply of this record in the evidence; {} when it is missing or not alone. An object is sealed once and by the keeper: a `seal` of any other role counts too, so it cannot stand beside the keeper's."""
    found = [note for note in E.get("trace") or () if note.get("event") == event and (event == "seal" or note.get("role") == role)]
    return found[0].get("reply") or {} if len(found) == 1 and found[0].get("role") == role else {}
def ban_giao(E):
    """What the caller must find in its hands (Y2), from the observer's side: the ID and the bytes the observer read, and the ID of the publication directory as the launcher's own creating reference showed it; `khong` for an outcome that published nothing. Computed from the evidence every time, so the line the caller checked and the line `chot` rebuilds under the lock are one statement."""
    if E.get("outcome") != "published":
        return "khong"
    seen = told(E, "read", "observer")
    data = bytes.fromhex(seen.get("hex") or "")
    return f"{seen.get('id')}:{E.get('dir_id')}:{len(data)}:{digest(data)}"
def ban_giao_line(run_id, E):
    """The handoff itself, by value: the caller never opens a name. ID, directory and digest are what the keeper answered when it sealed the object, the bytes are what the observer read: the caller holds this line against the settling line, which carries the other side of each."""
    kept, data = told(E, "seal", "keeper"), bytes.fromhex(E["hex"])
    return f"parser ban-giao: published; run {run_id}; id {kept.get('id')}; parent {kept.get('dir')}; bytes {len(data)}; sha256 {kept.get('sha256')}; hex {data.hex()}"
def strict_json(data):
    """One JSON text with one meaning: UTF-8, no member named twice once its escapes are read, no NaN or infinity. Raises ValueError otherwise."""
    def pairs(items):
        if len({name for name, _ in items}) != len(items):
            raise ValueError("a member is named twice")
        return dict(items)
    def refuse(constant):
        raise ValueError(f"not a JSON number: {constant}")
    return json.loads(bytes(data).decode("utf-8"), object_pairs_hook=pairs, parse_constant=refuse)
def wrapper_word(data):
    """The receipt inside its own sealed bytes: an object, read strictly, or an empty one."""
    try:
        return seen if isinstance(seen := strict_json(data), dict) else {}
    except (RecursionError, ValueError):
        return {}
TEXT, WHOLE, NUMBER = lambda value: isinstance(value, str) and value != "", lambda value: type(value) is int, lambda value: type(value) in (int, float) and abs(value) < 1e15  # A mark on a clock: a number that is not finite, or an integer no float can hold, is none.
ID = lambda value, windows=None: isinstance(value, str) and re.fullmatch(f"[0-9A-F]{{{48 if (WINDOWS if windows is None else windows) else 32}}}", value) is not None  # As `identity` writes it: 16 bytes on POSIX, 24 on Windows.
PID = lambda value, windows=None: WHOLE(value) and value > 0 and (value < (1 << 32) or not (WINDOWS if windows is None else bool(windows)))
HASH, HEX, LIST = lambda value: isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None, lambda value: isinstance(value, str) and re.fullmatch("(?:[0-9a-f]{2})+", value) is not None, lambda value: isinstance(value, list)
def exactly(*wanted):
    """One of these very values, of the same type."""
    return lambda value: any(type(value) is type(want) and value == want for want in wanted)
def maybe(test):
    return lambda value, windows=None: value is None or (test(value, windows) if test is ID else test(value))
# The forms of everything that is said on a channel, member by member. What a run says is taken only when it has exactly the members of its form, each with a value of the kind a working step gives; one more, one less or another kind, an `error` included, is no step of a healthy run.
REQUESTS = {  # By the wrapper, on its one channel; each with its `op` and `seq`.
    "hello": dict(nonce=TEXT), "stage": dict(path=TEXT, parent=ID), "seal": dict(identity=ID, ledger=HASH), "release": dict(identity=ID, ledger=maybe(HASH), cutoff=NUMBER),
    "publish": dict(data=lambda value: isinstance(value, str) and re.fullmatch("(?:[0-9A-Fa-f]{2})+", value) is not None, cutoff=NUMBER), "abandon": dict(cutoff=maybe(NUMBER))}
ANSWERS = {  # By a role, to the request it was asked; each with its `seq`. More than one form: the step has more than one good end.
    "loaded": [dict(pid=lambda value: WHOLE(value) and 0 < value < (1 << 32))], "enter": [dict(pid=lambda value: WHOLE(value) and value > 0, rights=LIST, principal=TEXT)], "ready": [dict(role=TEXT, pid=PID, wrote=maybe(exactly(True)), denied=maybe(LIST))],
    "stage": [dict(path=TEXT, identity=ID)], "seal-stage": [dict(custody=exactly("sealed"), identity=ID, members=lambda value: WHOLE(value) and value > 0, inventory=HASH)], "release": [dict(custody=exactly("gone"), identity=ID, inventory=maybe(HASH))],
    "seal": [dict(id=ID, sha256=HASH, dir=ID, ms=lambda value: LIST(value) and all(WHOLE(part) for part in value))], "give": [dict(handle=maybe(lambda value: WHOLE(value) and value > 0), to=PID)], "adopt": [dict(id=maybe(ID), pid=PID)], "held": [dict(id=ID, pid=PID)], "install": [dict(installed=exactly(True))], "read": [dict(id=exactly(None), sha256=exactly(None)), dict(id=ID, sha256=HASH)], "read:observer": [dict(id=ID, sha256=HASH, hex=HEX)],
    "revoke": [dict(revoked=exactly(True), id=ID), dict(revoked=exactly(False))], "close": [dict(refs=LIST, object=exactly("none", "held", "gone"), made=maybe(ID), closed=LIST)], "absent": [dict(path=TEXT, absent=exactly(True), note=TEXT)], "holding": [dict(holding=LIST, free=LIST, probes=LIST)]}
RECORDS = {  # By the controller itself: a record of its own, or the end of a role as it saw it.
    "claim": dict(fresh=exactly(True)), "ready": dict(fine=exactly(True), owned=exactly(True), readers=TEXT), "handoff": dict(role=TEXT, refused=PID), "permit": {}, "abandon": {}, "recovery": dict(outcome=TEXT, left_ms=WHOLE), "released": dict(refs=LIST, closed=LIST)}
STOPPED = dict(gone=exactly(True), running=WHOLE, holding=maybe(LIST), released=LIST)
def shaped(said, form, windows=None, **more):
    """Is this message of exactly this form?"""
    form = dict(form, **more)
    return isinstance(said, dict) and set(said) == set(form) and all(test(said[key], windows) if test.__code__.co_argcount == 2 else test(said[key]) for key, test in form.items())
def asked_well(request):
    """A request of the wrapper in the form of its kind."""
    op = request.get("op") if isinstance(request, dict) else None
    return isinstance(op, str) and op in REQUESTS and shaped(request, REQUESTS[op], op=TEXT, seq=WHOLE)
def in_turn(request, count, asked, cutoff):
    """Does this request also say what the ones before it settled? Its own number on the channel, the stage that was issued and the ledger that was sealed (`asked`: the custodian's last answers), and the one cutoff once it was named."""
    issued, sealed = asked.get("stage") or {}, asked.get("seal-stage") or {}
    return request["seq"] == count and ("cutoff" not in request or cutoff is None or request["cutoff"] == cutoff) and ("identity" not in request or request["identity"] == issued.get("identity")) and (request["op"] != "release" or not sealed or request["ledger"] == sealed.get("inventory"))
def answered_well(op, reply, role=None, windows=None):
    """In a form of this question; where a role is asked for more than the others are, in its own."""
    return any(shaped(reply, form, windows, seq=lambda value: WHOLE(value) and value > 0) for form in ANSWERS.get(f"{op}:{role}") or ANSWERS.get(op, ()))
def recorded_well(note, windows=None):
    """One record of the trace: the controller's own, or what a role answered; an answer that never came is recorded as none, and what that means is for the place where it is missing."""
    event, common = note.get("event") if isinstance(note, dict) else None, dict(event=TEXT, n=WHOLE, at=NUMBER)
    if isinstance(event, str) and event in RECORDS and ("role" not in note or event == "handoff"):
        return shaped(note, RECORDS[event], windows, **common)
    return TEXT(event) and shaped(note, dict(role=TEXT, reply=lambda reply: shaped(reply, STOPPED, windows) if event == "stopped" else reply is None or answered_well(event, reply, note.get("role"), windows)), windows, **common)
def signal(role, line, holds=(), seen=(), sent=None, answered=0):
    """What an actor says unasked: the wrapper's exit once, from the provisioner alone, or a granted fixture hold of its open request entered then ended."""
    (name, value), *more = line.items()
    if more or name in seen:
        return False
    if role == "namespace" and name == "exit":
        return WHOLE(value)
    kind, _, rest = name.partition(":")
    found = rest.isascii() and (kind == "mark" and re.fullmatch(rf"({role}\.([a-z-]+))#([1-9]\d*)", rest) or kind == "done" and re.fullmatch(rf"({role}\.([a-z-]+))#([1-9]\d*)", rest))
    op = (sent or {}).get(int(found[3])) if found and NUMBER(value) and found[1] in holds else None
    if not op or int(found[3]) != answered + 1 or found[2] not in (op, *(["ack"] * (op == "install")), *(["verify"] * (op == "read"))):
        return False
    return not any(f"done:{k[5:]}" not in seen for k in seen if k.startswith("mark:")) and (found[2] != op or f"mark:{role}.{'ack' if op == 'install' else 'verify'}#{found[3]}" not in seen) if kind == "mark" else f"mark:{rest}" in seen
def payload_run(data):
    """The run a receipt names at the root of its own sealed bytes, or None."""
    return wrapper_word(data).get("run_id")
def settling_line(st):
    E = st.get("E") or {}
    return f"parser profile: settling — {E.get('outcome')}; C {st['C']}; D {st['D']}; run {st['run_id']}; ban_giao {ban_giao(E)}; H {st['H']}; quyet_luc {st['quyet_luc']}"
def chot_line(ben, H):
    return f"parser chot: ben; run {ben.data['run_id']}; C {ben.data['C']}; H {H}; seq {ben.seq}; sha256 {digest(ben.raw)}; id {ben.id}; moc {digest(ben.data['moc_truoc_chot'].encode())}"
def xac_line(xac, xong):
    return f"parser xac: xong; run {xac.data['run_id']}; C {xac.data['C']}; H {xong.data['H']}; seq {xac.seq}; muc {xac.data['muc']}; xong {xong.seq}; sau_dau {xong.data['sau_dau']}"
class Muc:
    """One entry as read from disk through its own read handle: number, exact bytes, object identity, commit mark, and the parsed record when it is whole. `torn` names why it is not valid on disk."""
    def __init__(self, seq, raw, oid, sealed, data=None, torn=None):
        self.seq, self.raw, self.id, self.sealed, self.data, self.torn = seq, raw, oid, sealed, data, torn
def parsed(seq, raw, oid, sealed):
    """Validity on disk (R3 section 1 point 5): whole bytes in canonical form, the schema of its own kind, the number of its name, and the commit mark. No criterion depends on the exit code of the process that wrote it."""
    def reject(constant):
        raise ValueError(f"non-finite constant {constant}")
    try:
        data = json.loads(raw, parse_constant=reject)
        whole = isinstance(data, dict) and canon(data) == raw
    except (ValueError, TypeError, UnicodeDecodeError):
        data, whole = None, False
    if not whole:
        return Muc(seq, raw, oid, sealed, None, "không đủ byte hay không chuẩn hóa")
    want = FIELDS.get(role_of(data))
    if want is None or set(data) != {*COMMON, *want} or data.get("schema") != SCHEMA:
        extra = sorted(set(data) - {*COMMON, *(want or ())}) if want is not None else []
        return Muc(seq, raw, oid, sealed, None, f"sai lược đồ của {role_of(data)}: {extra or sorted({*COMMON, *(want or ())} - set(data))}")
    if data.get("seq") != seq:
        return Muc(seq, raw, oid, sealed, None, "seq trong nội dung khác tên tệp")
    if not sealed:
        return Muc(seq, raw, oid, sealed, None, "thiếu dấu cam kết")
    return Muc(seq, raw, oid, sealed, data)
def certifies(entry, target):
    """The three anchors of a certification: number, SHA-256 and object identity of the entry it certifies."""
    for field, want in (("muc", target.seq), ("muc_sha256", digest(target.raw)), ("muc_id", target.id)):
        if entry.data.get(field) != want:
            return f"mục {entry.seq}: {field} không chứng nhận mục {target.seq}"
    return None
def receipt(slip, name, run, C, H, before, line, moc=None):
    """W-receipt of the mark table: the caller's observation of one command, entirely before H, read when its line arrived and built only after its exit and drain."""
    if not isinstance(slip, dict):
        return "thiếu bien_nhan"
    for field, want in (("run_id", run), ("C", C), ("H", H)):
        if slip.get(field) != want:
            return f"bien_nhan.{field}"
    if moc is not None and slip.get("moc") != moc:
        return "bien_nhan.moc"
    seen = slip.get(name)
    if not isinstance(seen, dict):
        return f"bien_nhan.{name}"
    if seen.get("rc") != 0 or isinstance(seen.get("rc"), bool):
        return f"bien_nhan.{name}.rc"
    if seen.get("xa") is not True:
        return f"bien_nhan.{name}.xa"
    if seen.get("dong") != line:
        return f"bien_nhan.{name}.dong"
    ticks = [us(seen.get(key)) for key in ("tick_doc", "tick_thoat", "tick_xa", "tick_dung")]
    start, end = us(before), us(H)
    if None in ticks or start is None or end is None:
        return f"bien_nhan.{name}: mốc thiếu hay sai kiểu"
    read, exited, drained, built = ticks
    if not start <= read <= built < end:
        return f"bien_nhan.{name}.tick_doc/tick_dung"
    if not start <= exited <= drained <= built:
        return f"bien_nhan.{name}.tick_thoat/tick_xa"
    left = seen.get("con_ms")
    if not isinstance(left, int) or isinstance(left, bool) or left != (end - read) // 1000 or left <= 0:
        return f"bien_nhan.{name}.con_ms"
    return None
def bound_evidence(inf, st, key, platform_name):
    """Binding of the stored evidence E to its run (R3 section 1 point 7, table E), independent of `judge`: `judge` alone still says `idle` for another wrapper role among the holders, for an exit before admission, and for an observation after H."""
    E, luc, H, decided = st.get("E"), us(inf.get("luc")), us(st.get("H")), us(st.get("quyet_luc"))
    if not isinstance(E, dict):
        return "E"
    limit = us(inf["C"]) - us(inf["D"]) if us(inf.get("C")) is not None and us(inf.get("D")) is not None else None
    if luc is None or H is None or limit is None:
        return "mốc của run thiếu hay sai kiểu"
    if E.get("run_id") != inf["run_id"]:
        return "E.run_id"
    if E.get("profile") != inf["profile"] or E.get("profile") != key:
        return "E.profile"
    if us(E.get("deadline")) != limit:
        return "E.deadline"
    cutoff = us(E.get("cutoff"))
    if cutoff is None or not luc < cutoff <= limit or cutoff != H:
        return "E.cutoff"
    if decided is None or not luc <= decided < H:
        return "quyet_luc"
    exit_at = E.get("exit_at")
    if not isinstance(exit_at, float) or us(exit_at) is None or not luc <= us(exit_at) <= decided:
        return "E.exit_at"
    if E.get("os") != platform_name:
        return "E.os"
    want = "wrapper" if platform_name == "windows" else "namespace"
    if E.get("wrapper") != want or not isinstance(E.get("holders"), list) or want not in E["holders"]:
        return "E.wrapper"
    trace = E.get("trace")
    if not isinstance(trace, list) or [note.get("n") if isinstance(note, dict) else None for note in trace] != list(range(1, len(trace) + 1)):
        return "E.trace: số thứ tự"
    marks = [us(note.get("at")) for note in trace]
    if any(at is None or not luc <= at <= decided for at in marks):
        return "E.trace: mốc quan sát ngoài [inflight.luc, quyet_luc]"
    if any(later < earlier for earlier, later in zip(marks, marks[1:])):
        return "E.trace: mốc quan sát giảm"
    if E.get("outcome") not in HEALTHY or judge(E) != E["outcome"]:
        return "E.outcome"
    if E["outcome"] == "published" and payload_run(bytes.fromhex(E["hex"])) != inf["run_id"]:
        return "E.hex: run_id"
    if digest(E) != st.get("digest_E"):
        return "digest_E"
    return None
class Chain:
    """What `read_chain` found in a well-formed prefix: the operator entries and their certification, every closed RUN, the current run's prefix and a final HONG."""
    def __init__(self):
        self.ops, self.khoi, self.runs, self.cur, self.hong, self.entries = [], None, [], [], None, []
def check_in_run(entry, run, platform_name, key):
    """Constraints that bind as soon as an entry of a run appears: shared run fields, and per kind its anchors, receipts and marks."""
    role, data = role_of(entry.data), entry.data
    head = run[0].data if run else data
    if any(data.get(field) != head.get(field) for field in RUNF):
        return f"mục {entry.seq}: run_id, C, D hay boot_id khác inflight của run"
    if role == "inflight":
        luc, C, D = us(data.get("luc")), us(data.get("C")), us(data.get("D"))
        if None in (luc, C, D) or D <= 0 or not luc < C - D:
            return f"mục {entry.seq}: mốc của inflight"
        return None
    if role == "settling":
        return bound_evidence(run[0].data, data, key, platform_name)
    st = run[1].data
    if role == "ben":
        try:
            moc = json.loads(data["moc_truoc_chot"])
        except (ValueError, TypeError):
            moc = None
        if not isinstance(moc, dict) or moc.get("settling") != settling_line(st):
            return f"mục {entry.seq}: moc_truoc_chot không chứa nguyên dòng settling"
        read, decided, H = us(moc.get("tick_doc")), us(st["quyet_luc"]), us(st["H"])
        if read is None or not decided <= read < H:
            return f"mục {entry.seq}: moc_truoc_chot.tick_doc ngoài [quyet_luc, H)"
        return None
    if role == "xac:W":
        ben = run[3]
        return certifies(entry, ben) or receipt(data["bien_nhan"], "chot", data["run_id"], data["C"], st["H"], st["quyet_luc"], chot_line(ben, st["H"]), digest(ben.data["moc_truoc_chot"].encode()))
    if role == "xong":
        if certifies(entry, run[4]):
            return certifies(entry, run[4])
        if data.get("H") != st["H"]:
            return f"mục {entry.seq}: H của xong khác H của run"
        after = us(data.get("sau_dau"))
        if after is None or not after < us(st["H"]):
            return f"mục {entry.seq}: sau_dau không trước H"
        return None
    if role == "ket":
        return certifies(entry, run[5]) or receipt(data["bien_nhan_cuoi"], "xac", data["run_id"], data["C"], st["H"], run[5].data["sau_dau"], xac_line(run[4], run[5]))
    return None
def read_chain(entries, pin, pinned, key, platform_name):
    """The one prefix predicate (R3 section 1 point 7): the same check for the stored history and for the state expected after an append, at every length. Returns a Chain, or the reason as a string. `entries` are those after `incident`, in order of `seq`."""
    chain, expected, prev, prev_id = Chain(), pin["incident"] + 1, pinned, pin["so_id"]
    for entry in entries:
        if entry.seq != expected:
            return f"thiếu mục {expected}"
        if entry.torn:
            return f"mục {entry.seq} rách: {entry.torn}"
        data = entry.data
        if data["the_he"] != pin["the_he"] or data["profile"] != key or data["approval"] != pinned:
            return f"mục {entry.seq}: the_he, profile hay approval khác pin"
        if data["prev"] != prev:
            return f"mục {entry.seq}: prev gãy"
        if data["prev_id"] != prev_id:
            return f"mục {entry.seq}: prev_id gãy"
        prev, prev_id, expected = digest(entry.raw), entry.id, expected + 1
    chain.entries, runs_seen = list(entries), set()
    for index, entry in enumerate(entries):
        role = role_of(entry.data)
        if chain.hong:
            return f"mục {entry.seq}: còn mục sau HONG"
        if chain.khoi is None:
            if role == "operator":
                chain.ops.append(entry)
                continue
            if role == "xac:operator" and chain.ops:
                reason = certifies(entry, chain.ops[-1])
                if reason:
                    return reason
                chain.khoi = entry
                continue
            return f"mục {entry.seq}: vai {role} trong KHOI" if role == "xac:W" or chain.ops else f"mục {entry.seq}: mục đầu không phải operator"
        if role in ("muon", "suspended"):
            owner = chain.cur or (chain.runs[-1] if chain.runs else None)
            if owner is None or entry.data["run_id"] != owner[0].data["run_id"]:
                return f"mục {entry.seq}: HONG không thuộc run cuối"
            chain.hong = entry
            continue
        want = ORDER[len(chain.cur)]
        if role == "xac:operator":
            return f"mục {entry.seq}: vai xac[operator] trong RUN"
        if role != want:
            return f"mục {entry.seq}: {role} ở vị trí của {want}"
        if role == "inflight":
            if entry.data["run_id"] in runs_seen:
                return f"mục {entry.seq}: run trùng {entry.data['run_id']}"
            runs_seen.add(entry.data["run_id"])
        reason = check_in_run(entry, chain.cur, platform_name, key)
        if reason:
            return reason if reason.startswith("mục ") else f"mục {entry.seq} ({role}): {reason}"
        chain.cur.append(entry)
        if len(chain.cur) == len(ORDER):
            chain.runs.append(chain.cur)
            chain.cur = []
    return chain
def hop_le(chain, phase, run=None):
    """`Dat(last, current)` as a tuple, or `Chan(reason)` as a string. Admission takes only `KHOI RUN*`; every other phase the run named by the command at exactly its length."""
    if isinstance(chain, str):
        return chain
    if chain.khoi is None:
        return "chưa có KHOI được chứng nhận"
    if chain.hong:
        return f"sổ có HONG ({role_of(chain.hong.data)})"
    need = PHASES[phase]
    if phase == "admission" and chain.cur:
        return f"run {chain.cur[0].data['run_id']} chưa chứng nhận: mục cuối {role_of(chain.cur[-1].data)}"
    if len(chain.cur) != need:
        return f"pha {phase}: run hiện hành dài {len(chain.cur)}, cần {need}"
    if need and chain.cur[0].data["run_id"] != run:
        return f"pha {phase}: run hiện hành là {chain.cur[0].data['run_id']}, không phải {run}"
    return (chain.entries[-1], chain.cur)
class So:
    """The health ledger `so-<key>` of one profile, on a file system layer `fs` (native below, simulated by RT). Every decision reads the ledger under the lock on the stable object `khoa`; every entry is created exclusively, written through its creating handle, flushed, read back, gated where its kind has a gate, marked through that same handle and read back marked. `snapshot` is the pin and digest a qualification saw: under the lock they must still be byte for byte the same."""
    def __init__(self, fs, key, clock=None, snapshot=None):
        self.fs, self.key, self.clock, self.snapshot = fs, key, clock or now, snapshot
    def pin(self):
        """Pin and digest as they are under the lock. A snapshot taken before the lock must match bytes, hash and generation; the pin's hash must equal the digest. Refused before any decision otherwise."""
        record, pinned = self.fs.read_pin()
        if record is None or pinned is None:
            raise Refused("chưa có pin hay digest")
        pinned = pinned.decode("ascii").strip()
        if self.snapshot is not None and (record, pinned) != self.snapshot:
            raise Refused("pin hay digest đổi sau qualification: không dùng lại kết quả qualify từ trước khóa")
        if digest(record) != pinned:
            raise Refused("pin khác digest dưới khóa")
        data = json.loads(record)
        if data.get("so_key") != self.key or not isinstance(data.get("incident"), int) or not isinstance(data.get("the_he"), int):
            raise Refused("pin không mang so_key, incident hay the_he của sổ này")
        return data, pinned
    def names(self):
        """Every name in the ledger directory: `khoa`, entries `<seq>.json` and probe objects `do-<generation>-<hex>`. Anything else refuses. `seq` comes from entry names only."""
        names = self.fs.list()
        strange = [name for name in names if name != "khoa" and not ENTRY.fullmatch(name) and not PROBE.fullmatch(name)]
        if strange:
            raise Refused(f"tên lạ trong thư mục sổ: {strange}")
        return sorted(int(ENTRY.fullmatch(name)[1]) for name in names if ENTRY.fullmatch(name))
    def entry(self, seq):
        """One entry through a read handle of its own: bytes, identity, mark."""
        handle = self.fs.open_read(f"{seq:012d}.json")
        try:
            return parsed(seq, self.fs.read(handle), self.fs.identity(handle), self.fs.marked(handle))
        finally:
            self.fs.close(handle)
    def entries(self, pin):
        """Entries after `incident`, read in order. The entry `incident` itself is never opened."""
        return [self.entry(seq) for seq in self.names() if seq > pin["incident"]]
    def chain(self, pin, pinned, extra=()):
        return read_chain([*self.entries(pin), *extra], pin, pinned, self.key, self.fs.platform)
    def rights(self, pin):
        """Effective protection (R3 section 1 point 6), checked before every effect. None, or the right that was found open."""
        fs = self.fs
        if fs.platform == "windows":
            for name, bit in WIN_DIR_DENIED:
                if fs.try_open(None, bit) != "denied":
                    return f"thư mục sổ mở được với {name}"
            last = [seq for seq in self.names() if seq > pin["incident"]]
            for name, bit in WIN_ENTRY_DENIED if last else ():
                if fs.try_open(f"{last[-1]:012d}.json", bit) != "denied":
                    return f"mục cuối mở được với {name}"
            return None
        if not fs.flags(None) & FS_APPEND_FL:
            return "thư mục sổ thiếu cờ +a"
        for seq in [seq for seq in self.names() if seq > pin["incident"]]:
            if not fs.flags(f"{seq:012d}.json") & FS_IMMUTABLE_FL:
                entry = self.entry(seq)  # On POSIX `+i` is the commit mark itself: an entry that is torn by its own reading (no mark, short bytes, wrong schema) is named torn, with that reason (G11); only a whole, marked entry that lacks the flag is a protection failure. Both refuse.
                return f"mục {seq} rách: {entry.torn}" if entry.torn else f"mục {seq} thiếu cờ +i"
        probe = f"do-{pin['the_he']}-{os.urandom(16).hex()}"
        for step, args in (("create", (probe,)), ("seal", (probe,))):
            if fs.probe(step, *args):
                return f"vật thử: {step} không được"
        for step, args, more in (("unlink", (probe,), {}), ("rename", (probe, f"do-{pin['the_he']}-{os.urandom(16).hex()}"), dict(noreplace=True)), ("append", (probe,), {})):
            code = fs.probe(step, *args, **more)  # The rename goes to a new probe name that does not exist yet, with RENAME_NOREPLACE.
            if code == 0:
                return f"vật thử: {step} thành công, thiếu bảo vệ"
            if code == errno.EACCES:
                return f"vật thử: {step} trả EACCES, không tới được cờ"
            if code != errno.EPERM:
                return f"vật thử: {step} trả errno {code}"
        return None
    def append(self, data, gate=None, after_mark=False):
        """`them_muc`, under the lock the caller holds. Returns (seq, sha256, identity[, sau_dau]) only when every step succeeded; any failure raises, and the entry may then exist under its name without its mark: a torn entry."""
        fs, raw, name = self.fs, canon(data), f"{data['seq']:012d}.json"
        try:
            made = fs.create(name)
        except FileExistsError as exc:
            raise Refused(f"trùng tên mục {name}") from exc
        try:
            done = 0
            while done < len(raw):
                wrote = fs.write(made, raw[done:])
                if not wrote or wrote <= 0:
                    raise OSError(f"ghi trả 0 trên {name}")
                done += wrote
            fs.flush(made)
            fs.sync_dir()
            reader = fs.open_read(name)
            try:
                if fs.read(reader) != raw:
                    raise OSError(f"đọc lại lệch trên {name}")
                oid = fs.identity(reader)
                if gate is not None and not self.clock() < gate:
                    raise Late(f"qua cửa {mark(gate)} trước dấu của {name}")
                fs.mark(made)
                fs.flush(made)
                if not fs.marked(reader):
                    raise OSError(f"thiếu dấu cam kết trên {name}")
                after = self.clock() if after_mark else None
            finally:
                fs.close(reader)
        finally:
            fs.close(made)
        return (data["seq"], digest(raw), oid) + ((after,) if after_mark else ())
    def draft(self, chain, pin, pinned, kind, **fields):
        """The next entry after a well-formed chain, with its anchors from the last entry (the generation root for `incident + 1`)."""
        last = chain.entries[-1] if chain.entries else None
        return dict(schema=SCHEMA, seq=(last.seq if last else pin["incident"]) + 1, kind=kind, profile=self.key, approval=pinned, the_he=pin["the_he"], prev=digest(last.raw) if last else pinned, prev_id=last.id if last else pin["so_id"], **fields)
    def checked(self, chain, pin, pinned, data):
        """The prefix predicate on the expected state after the append. A reason refuses before anything is written."""
        expected = read_chain([*chain.entries, Muc(data["seq"], canon(data), "(dự kiến)", True, data)], pin, pinned, self.key, self.fs.platform)
        if isinstance(expected, str):
            raise Refused(f"trạng thái dự kiến không hợp lệ: {expected}")
        return expected
    def late_entry(self, pin, pinned, run, why):
        """The one diagnostic `muon` after a failed attempt (the G3 exception): anchored to the physical last name, whatever its state, without a gate. It never carries a broken chain through any ordinary phase: HONG is refused by every phase."""
        with contextlib.suppress(Exception):
            names = self.names()
            last = names[-1] if names else None
            if last is not None and last > pin["incident"]:
                handle = self.fs.open_read(f"{last:012d}.json")
                try:
                    prev, prev_id = digest(self.fs.read(handle)), self.fs.identity(handle)
                finally:
                    self.fs.close(handle)
            else:
                prev, prev_id = pinned, pin["so_id"]
            data = dict(schema=SCHEMA, seq=(last or pin["incident"]) + 1, kind="muon", profile=self.key, approval=pinned, the_he=pin["the_he"], prev=prev, prev_id=prev_id, ly_do=str(why), **{field: run[field] for field in RUNF})
            return self.append(data)
        return None
    def run_fields(self, chain, run):
        head = next((block[0].data for block in [*chain.runs, chain.cur] if block and block[0].data["run_id"] == run), None)
        return {field: head[field] for field in RUNF} if head else None
    def health(self):
        """Admission read from disk only, under the lock the caller holds: pin again, the ledger directory is the object `so_id` names, protection holds, and `hop_le(admission)` gives `KHOI RUN*`. Returns (pin, pinned, chain) or refuses with the reason."""
        pin, pinned = self.pin()
        if self.fs.dir_identity() != pin["so_id"]:
            raise Refused(f"sổ khỏe chặn: định danh thư mục sổ khác so_id {pin['so_id']}")
        denied = self.rights(pin)
        if denied:
            raise Refused(f"sổ khỏe chặn: {denied}")
        chain = self.chain(pin, pinned)
        state = hop_le(chain, "admission")
        if isinstance(state, str):
            raise Refused(f"sổ khỏe chặn: {state}")
        return pin, pinned, chain
    def admit(self, run, C, D, boot):
        """Admission (`run`, before `inflight`): protection, `KHOI RUN*`, then the inflight entry under the gate C − D. Returns (pin, pinned, inflight data, written)."""
        with self.fs.lock():
            pin, pinned, chain = self.health()
            data = self.draft(chain, pin, pinned, "inflight", run_id=run, C=mark(C), D=mark(D), boot_id=boot, luc=mark(self.clock()))
            self.checked(chain, pin, pinned, data)
            try:
                return pin, pinned, data, self.append(data, gate=C - D)
            except Late as exc:
                self.late_entry(pin, pinned, data, exc)
                raise Refused(str(exc)) from exc
    def step(self, phase, run, kind, gate_of=None, before=None, **fields):
        """One ordinary append under the lock: pin again, `hop_le` at this phase, the caller's own checks on the current run, the prefix predicate on the expected state, the append. A gate failure leaves a diagnostic `muon`."""
        with self.fs.lock():
            pin, pinned = self.pin()
            chain = self.chain(pin, pinned)
            state = hop_le(chain, phase, run)
            if isinstance(state, str):
                raise Refused(state)
            run_fields = {field: chain.cur[0].data[field] for field in RUNF}
            try:
                if before:
                    fields.update(before(chain, state[1]) or {})
                data = self.draft(chain, pin, pinned, kind, **run_fields, **fields)
                self.checked(chain, pin, pinned, data)
                return chain, data, self.append(data, gate=gate_of(chain) if gate_of else None)
            except Late as exc:  # Only a gate failure adds the diagnostic `muon`; a failed write or flush leaves the torn entry last (G1).
                self.late_entry(pin, pinned, run_fields, exc)
                raise
    def same_C(self, chain, C):
        if chain.cur[0].data["C"] != mark(C):
            raise Refused(f"C {mark(C)} khác C của run {chain.cur[0].data['C']}")
    def gate_H(self, chain):
        """The early check before any name is created, then the same H as the gate before the mark."""
        H = float(chain.cur[1].data["H"])
        if not self.clock() < H:
            raise Late(f"qua H {chain.cur[1].data['H']} trước khi thêm")
        return H
    def settle(self, run, evidence, H=None, digest_E=None):
        """`run`, after supervision: `settling` only for a healthy outcome whose evidence is bound to this run (table E), written before H with `quyet_luc` read here; otherwise `suspended`. `H` is the cutoff the lifecycle fixed once, at the first cutoff request (R3 section 2 point 3), handed in on its own and never read from the evidence it binds: `E.cutoff` is checked against it here exactly as on every later read, and without a fixed H nothing is healthy. `digest_E` is the digest taken when the evidence was finalised (by default here); the prefix predicate recomputes it before anything is written. Returns ("settling", data) or ("khong-khoe", reason)."""
        with self.fs.lock():
            pin, pinned = self.pin()
            chain = self.chain(pin, pinned)
            state = hop_le(chain, "settle", run)
            if isinstance(state, str):
                raise Refused(state)
            run_fields, decided, outcome = {field: chain.cur[0].data[field] for field in RUNF}, self.clock(), evidence.get("outcome")
            if outcome not in HEALTHY or judge(evidence) != outcome:
                reason = str(outcome)
            elif isinstance(H, bool) or not isinstance(H, (int, float)) or us(H) is None:
                reason = f"{outcome}; không có cutoff H đã chốt"
            else:
                reason = None
            if reason is None:
                data = self.draft(chain, pin, pinned, "settling", **run_fields, E=evidence, digest_E=digest(evidence) if digest_E is None else digest_E, H=mark(H), quyet_luc=mark(decided))
                try:
                    self.checked(chain, pin, pinned, data)
                except Refused as exc:
                    reason = f"{outcome}; {exc}"
            if reason is None:
                try:
                    self.append(data, gate=float(data["H"]))
                except Late as exc:
                    self.late_entry(pin, pinned, run_fields, exc)
                    raise
                return "settling", data
            data = self.draft(chain, pin, pinned, "suspended", **run_fields, ly_do=f"khong-khoe — {reason}")
            self.checked(chain, pin, pinned, data)
            self.append(data)
            return "khong-khoe", reason
    def confirm(self, run, C):
        chain, data, written = self.step("confirm", run, "available", gate_of=self.gate_H, before=lambda chain, cur: self.same_C(chain, C))
        return chain.cur[1].data["H"], written
    def chot(self, run, C, seq, sha, moc):
        def before(chain, cur):
            self.same_C(chain, C)
            if cur[2].seq != seq or digest(cur[2].raw) != sha:
                raise Refused(f"mục cuối không phải available seq {seq} sha256 {sha}")
            self.gate_H(chain)
            return dict(moc_truoc_chot=moc)
        chain, data, written = self.step("chot", run, "ben", gate_of=self.gate_H, before=before)
        return chain.cur[1].data["H"], written
    def xac(self, run, C, slip):
        """`xac` then `xong` under one holding of the lock: the certification under the gate H, `sau_dau` read right after its mark was read back, and `xong` (without a gate) only when `sau_dau < H`."""
        with self.fs.lock():
            pin, pinned = self.pin()
            chain = self.chain(pin, pinned)
            state = hop_le(chain, "xac", run)
            if isinstance(state, str):
                raise Refused(state)
            self.same_C(chain, C)
            run_fields, ben, H = {field: chain.cur[0].data[field] for field in RUNF}, chain.cur[3], chain.cur[1].data["H"]
            data = self.draft(chain, pin, pinned, "xac", **run_fields, nguoi="W", muc=ben.seq, muc_sha256=digest(ben.raw), muc_id=ben.id, bien_nhan=slip)
            self.checked(chain, pin, pinned, data)
            try:
                seq, sha, oid, after = self.append(data, gate=float(H), after_mark=True)
            except Late as exc:
                self.late_entry(pin, pinned, run_fields, exc)
                raise
            if not us(mark(after)) < us(H):
                self.late_entry(pin, pinned, run_fields, f"sau_dau {mark(after)} ≥ H {H}")
                return "muon", H, seq, None, mark(after)
            done = read_chain([*chain.entries, Muc(seq, canon(data), oid, True, data)], pin, pinned, self.key, self.fs.platform)
            if isinstance(done, str):
                raise Refused(done)
            last = self.draft(done, pin, pinned, "xong", **run_fields, muc=seq, muc_sha256=sha, muc_id=oid, H=H, sau_dau=mark(after))
            self.checked(done, pin, pinned, last)
            return "xong", H, seq, self.append(last)[0], mark(after)
    def ket(self, run, C, slip):
        """Only W calls it, once it has observed the whole chain before H. `hop_le(ket)` is the one check that the last entry is `xong`; no gate."""
        def before(chain, cur):
            self.same_C(chain, C)
            xong = cur[5]
            return dict(muc=xong.seq, muc_sha256=digest(xong.raw), muc_id=xong.id, bien_nhan_cuoi=slip)
        chain, data, written = self.step("ket", run, "ket", before=before)
        return chain.cur[1].data["H"], written
    def tam_dung(self, run):
        """Three exclusive results, in this order: a structurally invalid ledger (`da-chan`), a valid one whose last run is not R (`khong-them`), R as the last run (`suspended`)."""
        with self.fs.lock():
            pin, pinned = self.pin()
            chain = self.chain(pin, pinned)
            if isinstance(chain, str) or chain.khoi is None or chain.hong:
                return "da-chan", chain if isinstance(chain, str) else "chưa có KHOI" if chain.khoi is None else "sổ có HONG"
            last = chain.cur or (chain.runs[-1] if chain.runs else None)
            if last is None or last[0].data["run_id"] != run:
                return "khong-them", None
            data = self.draft(chain, pin, pinned, "suspended", **{field: last[0].data[field] for field in RUNF}, ly_do="tam-dung")
            self.checked(chain, pin, pinned, data)
            return "suspended", self.append(data)[0]
    def measure(self):
        """`cap --do`: what the record is built from. `max_seq` counts torn entries and never probe objects."""
        record, _ = self.fs.read_pin()
        return dict(so_key=self.key, so_id=self.fs.dir_identity(), max_seq=max(self.names(), default=0), the_he=json.loads(record).get("the_he") if record else None, pin_sha256=digest(record) if record else "")
    def cap_do(self):
        self.fs.prepare()  # Ledger directory and `khoa` made exclusively when missing, never replaced.
        with self.fs.lock():
            return self.measure()
    def cap_ban(self, candidate, seen=None):
        """`cap --ban`: under `khoa` for the whole command, exactly one branch: install a new generation, continue the present one, or refuse."""
        with self.fs.lock():
            record, raw_digest = self.fs.read_pin()
            pinned = raw_digest.decode("ascii").strip() if raw_digest else None
            if self.snapshot is not None and (record, pinned) != self.snapshot:
                raise Refused("lech; pin hay digest đổi sau lần đo")
            if pinned is None:
                raise Refused("lech; chưa có digest của chủ kho")
            measured = self.measure()
            if record is None or digest(record) != pinned:
                cand = json.loads(candidate)
                old = json.loads(record).get("the_he", 0) if record else 0
                profile_ok = isinstance(cand.get("profile"), dict) and so_key(cand["profile"]) == self.key and (seen is None or all(cand["profile"].get(key) == value for key, value in seen.items() if key != "approval"))
                for field, fine in (("digest", digest(candidate) == pinned), ("the_he", cand.get("the_he") == old + 1), ("incident", cand.get("incident") == measured["max_seq"]), ("so_id", cand.get("so_id") == measured["so_id"]), ("profile", cand.get("so_key") == self.key and profile_ok)):
                    if not fine:
                        raise Refused(f"lech; {field}: ứng viên {cand.get(field) if field != 'digest' else digest(candidate)}")
                self.fs.install_pin(candidate)
                again, again_digest = self.fs.read_pin()
                if again != candidate or digest(again) != pinned:
                    raise Refused("lech; pin đọc lại khác ứng viên")
                pin, branch, chain = cand, "cai", read_chain([], cand, pinned, self.key, self.fs.platform)
            else:
                pin = json.loads(record)
                for reason, fine in (("so-quay-lui", measured["max_seq"] >= pin.get("incident", 0)), ("so_id", measured["so_id"] == pin.get("so_id")), ("so_key", pin.get("so_key") == self.key)):
                    if not fine:
                        raise Refused(f"can the he moi; ly_do {reason}")
                chain = self.chain(pin, pinned)
                if isinstance(chain, str) or chain.khoi is not None or chain.runs or chain.cur or chain.hong:
                    raise Refused(f"can the he moi; ly_do {chain if isinstance(chain, str) else 'sau incident không chỉ có operator'}")
                branch = "tiep"
            first = self.draft(chain, pin, pinned, "operator")
            self.checked(chain, pin, pinned, first)
            seq, sha, oid = self.append(first)
            chain = read_chain([*chain.entries, Muc(seq, canon(first), oid, True, first)], pin, pinned, self.key, self.fs.platform)
            second = self.draft(chain, pin, pinned, "xac", nguoi="operator", muc=seq, muc_sha256=sha, muc_id=oid)
            self.checked(chain, pin, pinned, second)
            return branch, seq, self.append(second)[0]
class NativeFs:
    """The ledger's file system layer on the real OS (measured natively only in wp1685-tach-b). Windows: CreateFileW with the creating handle kept to the last step, READONLY as the commit mark set through that handle, rights probed by opening with each denied right. POSIX (ext4 in WSL2): O_CREAT|O_EXCL at 0o444, `+i` through FS_IOC_SETFLAGS on the creating descriptor, `+a` on the directory, effectful probes on probe objects only."""
    GET, SET = 0x80086601, 0x40086602
    def __init__(self, path):
        self.path, self.platform = Path(path), "windows" if WINDOWS else "posix"
    def prepare(self):
        with contextlib.suppress(FileExistsError):
            os.mkdir(self.path)
        with contextlib.suppress(FileExistsError):
            os.close(os.open(self.path / "khoa", os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o644))
    @contextlib.contextmanager
    def lock(self):
        """The lock on `khoa`, which is never renamed or replaced, and never on a data file."""
        with open(self.path / "khoa", "r+b", buffering=0) as held:
            if WINDOWS:
                held.seek(1 << 30)
                while True:
                    try:
                        msvcrt.locking(held.fileno(), msvcrt.LK_LOCK, 1)
                        break
                    except OSError:
                        continue
            else:
                fcntl.flock(held, fcntl.LOCK_EX)
            try:
                yield identity(msvcrt.get_osfhandle(held.fileno()) if WINDOWS else held.fileno())
            finally:
                if WINDOWS:
                    held.seek(1 << 30)
                    with contextlib.suppress(OSError):
                        msvcrt.locking(held.fileno(), msvcrt.LK_UNLCK, 1)
    def list(self):
        return os.listdir(self.path)
    def create(self, name):
        if WINDOWS:
            handle = K.CreateFileW(str(self.path / name), 0x40000000 | 0x100 | 0x100000, 1, None, 1, 0x80000000 | 0x80, None)  # GENERIC_WRITE | FILE_WRITE_ATTRIBUTES | SYNCHRONIZE, FILE_SHARE_READ, CREATE_NEW, FILE_FLAG_WRITE_THROUGH.
            if handle in (None, H(-1).value):
                code = ctypes.get_last_error()
                raise FileExistsError(name) if code == 80 else ctypes.WinError(code)
            return handle
        return os.open(self.path / name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_CLOEXEC, 0o444)
    def write(self, handle, data):
        if WINDOWS:
            done = D()
            ok(K.WriteFile(handle, data, len(data), ctypes.byref(done), None))
            return done.value
        return os.write(handle, data)
    def flush(self, handle):
        ok(K.FlushFileBuffers(handle)) if WINDOWS else os.fsync(handle)
    def sync_dir(self):
        if not WINDOWS:
            held = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(held)
            finally:
                os.close(held)
    def open_read(self, name):
        return opened(self.path / name, 0x80000000, 3, 3, 0x80) if WINDOWS else os.open(self.path / name, os.O_RDONLY | os.O_NOFOLLOW)
    def read(self, handle):
        return content(handle)
    def identity(self, handle):
        return identity(handle)
    def mark(self, handle):
        if WINDOWS:
            ok(K.SetFileInformationByHandle(handle, 0, struct.pack("<qqqqL4x", 0, 0, 0, 0, 0x1), 40))  # FileBasicInfo: times unchanged, FILE_ATTRIBUTE_READONLY.
        else:
            import array
            flags = array.array("i", [0])
            fcntl.ioctl(handle, self.GET, flags, True)
            flags[0] |= FS_IMMUTABLE_FL
            fcntl.ioctl(handle, self.SET, flags, True)
    def marked(self, handle):
        if WINDOWS:
            info = ctypes.create_string_buffer(40)
            ok(K.GetFileInformationByHandleEx(handle, 0, info, 40))
            return bool(struct.unpack_from("<L", info, 32)[0] & 0x1)
        import array
        flags = array.array("i", [0])
        fcntl.ioctl(handle, self.GET, flags, True)
        return bool(flags[0] & FS_IMMUTABLE_FL)
    def close(self, handle):
        shut(handle)
    def dir_identity(self):
        held = opened(self.path, 0x80, 7) if WINDOWS else os.open(self.path, os.O_RDONLY | os.O_DIRECTORY)
        try:
            return identity(held)
        finally:
            shut(held)
    def try_open(self, name, access):
        handle = K.CreateFileW(str(self.path / name if name else self.path), access, 7, None, 3, 0x02200000, None)
        if handle not in (None, H(-1).value):
            shut(handle)  # Opened: closed at once, nothing written.
            return "opened"
        return "denied" if ctypes.get_last_error() == 5 else f"error {ctypes.get_last_error()}"
    def flags(self, name):
        import array
        held = os.open(self.path / name if name else self.path, os.O_RDONLY | os.O_NOFOLLOW)
        try:
            flags = array.array("i", [0])
            fcntl.ioctl(held, self.GET, flags, True)
            return flags[0]
        finally:
            os.close(held)
    def probe(self, step, name, other=None, noreplace=False):
        """Effectful protection probes on a probe object `do-…` only, never on an entry. 0 on success, else the errno."""
        if not PROBE.fullmatch(name) or (other is not None and not PROBE.fullmatch(other)) or (step == "rename" and not noreplace):
            return -1
        target = self.path / name
        try:
            if step == "create":
                shut(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o444))
            elif step == "seal":
                held = os.open(target, os.O_RDONLY)
                try:
                    self.mark(held)
                finally:
                    os.close(held)
            elif step == "unlink":
                os.unlink(target)
            elif step == "rename":
                libc = ctypes.CDLL(None, use_errno=True)
                if libc.renameat2(-100, str(target).encode(), -100, str(self.path / other).encode(), 1):  # AT_FDCWD, RENAME_NOREPLACE to a new probe name.
                    return ctypes.get_errno()
            elif step == "append":
                shut(os.open(target, os.O_WRONLY | os.O_APPEND))
            return 0
        except OSError as exc:
            return exc.errno or -1
    def read_pin(self):
        approved = self.path.parent
        record, pinned = approved / "record.json", approved / "digest"
        return (record.read_bytes() if record.is_file() else None), (pinned.read_bytes() if pinned.is_file() else None)
    def install_pin(self, data):
        approved = self.path.parent
        spare = approved / f"record.json.{os.urandom(8).hex()}"
        with open(spare, "xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(spare, approved / "record.json")
    def boot_id(self):
        if not WINDOWS:
            return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        return f"tick:{round(time.time() - K.GetTickCount64() / 1000, -1):.0f}"
class Actor:
    """One supervised process per file-touching role (on Windows also the wrapper), owned with all its descendants before it can act: POSIX starts it in its own session and process group; Windows starts it suspended, confirms it inside its own kill-on-close Job, lowers every role in LOWERED (the wrapper included: it never runs with the launcher's rights over pin, registry or checkout) to Low integrity and only then resumes it. `job` is None when that was not confirmed: on Windows the process then never ran. The controller exchanges bounded messages with it and may stop it at any time."""
    whole, stuck, lowered, holds, sent = False, False, False, (), None
    def __init__(self, role, argv=None, holds=(), **options):
        self.role, self.holds, self.replies, self.late, self.asked, self.sent, self.seq, self.signs, self.kin, inside = role, set(holds), queue.Queue(), [], {}, {}, 0, {}, [], WINDOWS and B()
        pipes, start = {} if argv else dict(stdin=subprocess.PIPE, stdout=subprocess.PIPE), dict(creationflags=4) if WINDOWS else dict(start_new_session=True)
        self.process = process = subprocess.Popen(argv or [sys.executable, "-I", "-B", str(SELF), "actor", role], **pipes, **start, **options)
        self.job, handle = (K.CreateJobObjectW(None, None), int(process._handle)) if WINDOWS else (os.getpgid(process.pid) == process.pid or None, None)
        fine = not WINDOWS or (self.job and K.SetInformationJobObject(self.job, 9, struct.pack("<16xL124x", 0x2000), 144) and K.AssignProcessToJobObject(self.job, handle) and K.IsProcessInJob(handle, self.job, ctypes.byref(inside)) and inside.value and (role not in LOWERED or lower(handle)))
        self.job = self.job if fine and not (WINDOWS and ctypes.WinDLL("ntdll").NtResumeProcess(H(handle))) else process.kill()
        self.lowered = bool(WINDOWS and self.job and role in LOWERED)
        self.reader = threading.Thread(target=self.pump, daemon=True)
        self.reader.start()
    def keep(self, reply):
        """An answer that is not the one now waited for, with the request it belongs to; none when no open request has its number."""
        op, about = self.asked.pop(reply["seq"], (None, None))
        self.late.append(dict(op=op, about=about, reply=reply))
    def heard(self, limit):
        """Once the group is gone: whatever it still said before that is read to its end and kept as late evidence. False when that end was not seen by `limit`, or when a line before it was no answer."""
        self.reader.join(max(0.0, limit - now()))
        while not self.replies.empty():
            self.keep(self.replies.get())
        return self.whole and not self.reader.is_alive()
    def left(self):
        """Processes the OS still shows in the owned group: on Windows the Job's active count (at least one until the root's own exit is seen), on POSIX the process group. -1 when it cannot be observed."""
        data, alive = ctypes.create_string_buffer(48), int(self.process.poll() is None or any(K.WaitForSingleObject(handle, 0) for handle in self.kin))  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION: ActiveProcesses at byte 40. `kin` (Windows, set when a stop begins): a process whose own object is not yet signalled still counts as left, whatever the Job's accounting says.
        with contextlib.suppress(ProcessLookupError):
            return (max(alive, struct.unpack_from("<L", data, 40)[0]) if self.job and K.QueryInformationJobObject(self.job, 1, data, 48, None) else -1) if WINDOWS else alive or int(os.killpg(self.process.pid, 0) is None)
        return 0
    def family(self):
        """Windows: a waitable reference to every process the OS lists in the owned Job at this moment, a launcher's child included, and whether that is all of them; elsewhere nothing, the process group already answers for all of them. The root's exit says nothing about a child, and the Job's accounting drops a terminated process before the kernel has closed that process's handles: only each process object itself, once signalled, shows that what it held is released. A list the OS did not give, or not in full, and a listed process that could not be referenced are missing observations: the stop is then never seen complete."""
        data = ctypes.create_string_buffer(8 + 8 * 64)  # JOBOBJECT_BASIC_PROCESS_ID_LIST: assigned, listed, then the IDs.
        if not (WINDOWS and self.job and K.QueryInformationJobObject(self.job, 3, data, len(data), None)):
            return [], not WINDOWS
        assigned, listed = struct.unpack_from("<LL", data)
        seen = [(K.OpenProcess(0x100000, False, pid), ctypes.get_last_error()) for pid in struct.unpack_from(f"<{listed}Q", data, 8)]  # SYNCHRONIZE alone.
        return [handle for handle, _ in seen if handle], assigned <= listed and all(handle or code == 87 for handle, code in seen)  # ERROR_INVALID_PARAMETER: no such process any more, so nothing is left to wait for.
    def member(self, pid):
        """The process `pid` only when the OS itself shows it inside this actor's owned group, else None. The root this controller started need not be the process that works: an interpreter started through a virtual environment's launcher runs as that launcher's child, in the same Job and under the same lowered token. So whoever answers as a role says which process it is, that word is only where to look, and only what the OS confirms here is ever named as the receiver of a handoff. Windows returns a process handle, which keeps the ID from naming any other process until the caller closes it; POSIX returns the ID once the OS places it in the actor's own process group."""
        if not WINDOWS:
            with contextlib.suppress(OSError, OverflowError, TypeError):
                if PID(pid, False):
                    return pid if os.getpgid(pid) == self.process.pid else None
            return None
        inside, handle = B(), K.OpenProcess(0x101400, False, pid) if self.job and PID(pid, True) else None  # PROCESS_QUERY_INFORMATION | PROCESS_QUERY_LIMITED_INFORMATION: enough to ask for Job membership and for the token's label, and for nothing else.
        if handle and not (K.IsProcessInJob(handle, self.job, ctypes.byref(inside)) and inside.value):
            self.stuck, handle = not shut(handle) or self.stuck, None  # One the OS did not close is remembered: this actor's stop is then never seen complete.
        return handle or None
    def pump(self):
        with contextlib.suppress(AttributeError, OSError, RecursionError, TypeError, ValueError):
            self.listen()
            self.whole = self.role != "namespace" or "exit" in self.signs  # End reached, every line valid, and namespace reported the wrapper's exit once.
    def listen(self):
        answered = 0
        for line in self.process.stdout or ():  # The wrapper keeps the launcher's own output and sends nothing here.
            if not bytes(line).endswith(b"\n"):
                raise ValueError("unterminated actor line")
            reply = strict_json(line)  # Without "seq" it is unsolicited: the wrapper's exit code from the namespace agent, or one occurrence of a fixture hold entered ("mark:<point>#<request>") or self-ended ("done:"). The controller keeps the time at which it received a hold signal itself, outside the held actor.
            ans = isinstance(reply, dict) and WHOLE(reply.get("seq")) and not any(f"done:{k[5:]}" not in self.signs for k in self.signs if k.startswith("mark:"))
            if not isinstance(reply, dict) or not reply or not ans and not signal(self.role, reply, self.holds, self.signs, self.sent, answered):  # Neither an answer nor a signal: nobody knows what was meant.
                raise ValueError("a line of an actor is an answer or a signal")
            if ans and isinstance(reply["seq"], int):
                if reply["seq"] <= answered:
                    raise ValueError("answer sequence must increase")
                answered = reply["seq"]
            self.replies.put(reply) if ans else self.signs.update(reply if "exit" in reply else dict.fromkeys(reply, now()))
    def ask(self, limit, **message):
        """Send one request and wait for its own reply until `limit`, which bounds the sending too: an actor that stopped reading its pipe cannot hold the controller. Older replies are kept as late evidence and never used."""
        if self.process.poll() is not None or now() >= limit:
            return None
        self.seq += 1
        self.sent, self.asked[self.seq] = {**(self.sent or {}), self.seq: message["op"]}, (message["op"], message.get("pid"))
        line = json.dumps(dict(message, seq=self.seq)).encode() + b"\n"
        if not bounded(limit, lambda: (self.process.stdin.write(line), self.process.stdin.flush())):
            return None
        while (left := limit - now()) > 0:
            try:
                reply = self.replies.get(timeout=left)
            except queue.Empty:
                break
            if reply["seq"] == self.seq:
                self.asked.pop(self.seq)
                return reply
            self.keep(reply)
        return None
def hold(request, point):
    guard, request = request if isinstance(request, tuple) else (None, request)
    try:
        if (wait := (request.get("holds") or {}).get(point)) is not None:
            until, sign, closed = (now() + wait if wait >= 0 else float("inf")), f"{point}#{request.get('seq')}", False
            gate = opened(os.path.join(request["marks"], sign), 0x40000000, 0, 2, 0x80) if WINDOWS else os.open(os.path.join(request["marks"], sign), os.O_CREAT | os.O_RDWR, 0o644)
            try:
                _ = WINDOWS or fcntl.flock(gate, fcntl.LOCK_EX)
                emit({"mark:" + sign: now()})
                while now() < until:
                    time.sleep(0.005)
                closed = True
                let(gate)
                emit({"done:" + sign: now()})
            except BaseException as exc:
                _ = closed or unwind(gate, exc)
                raise
    except BaseException as exc:
        _ = guard is not None and unwind(guard, exc)
        raise
def folder(state, request):
    if "dir" not in state:
        own, handle = request.get("fd") is None, request.get("fd") or (opened(request["dir"], 0x81, 3) if WINDOWS else os.open(request["dir"], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))
        try:
            got = identity(handle)
        except BaseException as exc:
            _ = own and unwind(handle, exc)
            raise
        if got != request["dir_id"]:
            let(handle)
            raise OSError("publication directory is not the provisioned object")
        state["dir"] = handle
    return Path(request["dir"] if WINDOWS else f"/proc/self/fd/{state['dir']}")
def cells(role, request):
    """The negative cells of one lowered role, each asked for every write right: the publication directory, every guarded authority object (the pin files, the registry file and their directory; on Windows the pinned checkout) and, for a reader, also what only the worker may have rights on: the run region and, on WSL2, the checkout copy its identity owns."""
    return [request["dir"], *(request.get("guard") or ()), *(filter(None, (request.get("region"), request.get("checkout"))) if role in READERS else ())]
@with_state
def perform(state, request):
    """Worker side of the publication and custody roles. Every operation here may stall, which is why none runs in the controller."""
    op, role = request["op"], state["role"]
    def refused(path, right):  # What the OS answers when this role asks for one write right on one object. Only an access denial counts as denied; a handle that opened was granted, however its close goes.
        try:
            return (shut(opened(path, right, 7)), False)[1] if WINDOWS else not os.access(path, right)
        except OSError as exc:
            return getattr(exc, "winerror", 0) == 5
    if op == "loaded":  # This interpreter runs and has its libraries; nothing else is claimed. The controller lowers a reader for the second time between this answer and the first request that touches a file.
        return dict(pid=os.getpid())
    if op == "ready":  # A lowered role answers for every write right separately, on each of its own negative cells: one denial of a combined request would not show that each is withheld.
        wrote = None
        if role == "worker":  # The one positive of the matrix, measured by this role itself: it makes and removes a file of its own in the run region.
            try:
                probe = os.path.join(request["region"], f"rights-{os.getpid()}")
                open(probe, "xb").close()
                os.unlink(probe)
                wrote = True
            except OSError as exc:  # Not written. The OS's own answer is kept as the reason; it is never True, so it is never the positive.
                wrote = f"{type(exc).__name__}: {exc}"
        return dict(role=role, pid=os.getpid(), wrote=wrote, denied=[refused(path, right) for path in cells(role, request) for right in WRITES] if role in LOWERED else None)  # `pid`: which process answers as this role. The controller does not take it on its word: the OS must show that process inside this role's own owned group.
    if op == "holding":  # The witness asks the OS and never the held actor: a gate is held exactly while its holder lives and has not ended the hold itself. Three answers, never two: a sharing or lock refusal is held, a gate that opened is free, and any other error is neither, so it can show no hold and no release.
        seen, free, probes, began = [], [], [], now()
        for name in sorted(os.listdir(request["marks"])):
            code = None
            try:
                gate = opened(os.path.join(request["marks"], name), 0x80000000, 7) if WINDOWS else os.open(os.path.join(request["marks"], name), os.O_RDONLY)
                try:
                    if not WINDOWS:
                        fcntl.flock(gate, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    shut(gate)
            except OSError as exc:
                code = getattr(exc, "winerror", None) or exc.errno or -1
                seen += [name] if getattr(exc, "winerror", None) in (32, 33) or isinstance(exc, BlockingIOError) else []
            free += [name] if code is None else []
            probes.append([name, code, round((now() - began) * 1000)])
        return dict(holding=seen, free=free, probes=probes)  # `probes`: per gate, the OS's own answer to this witness (None: the gate opened, it is free) and the milliseconds from the arrival of this request to the end of that probe, the listing included in the first. A raw observation for whoever reads an answer that came too late to count: it says which call the witness was waiting in, and it decides nothing.
    if op == "seal":  # Occupied names are refused untouched. Else create exclusively, end write authority, then hold read+delete on the sealed object.
        marks, base = [now()], folder(state, request)  # `marks`: this role's own reading of the shared counter when the request reached it and after each step below, in the order the steps run. Nothing is moved, skipped or done ahead of the request to make a step shorter: the flush stays the full flush of the written object.
        if any(os.path.lexists(base / name) for name in (TMP, FINAL)):
            return dict(refused="preclaimed")
        marks.append(now())  # The publication directory held and proven, and both names looked up.
        with open(base / TMP, "xb", buffering=0) as stream:
            state["object"] = "held"  # From this instant on there is something to dispose, whatever becomes of the steps below or of the answer.
            state["made"] = made = identity(msvcrt.get_osfhandle(stream.fileno()) if WINDOWS else stream.fileno())  # Which object that is, from the creating reference itself.
            marks.append(now())  # Created exclusively.
            stream.write(bytes.fromhex(request["data"]))
            marks.append(now())  # Written.
            os.fsync(stream.fileno())
            marks.append(now())  # Flushed: the OS has answered for the device.
        state["kept"] = proven(opened(base / TMP, 0x80010000, 1) if WINDOWS else os.open(base / TMP, os.O_RDONLY | os.O_NOFOLLOW), made, "the sealed object changed before the keeper held it")
        marks.append(now())  # Identified, closed for writing, opened again for read and delete, and proven to be the same object.
        return dict(id=made, sha256=digest(content(state["kept"])), dir=identity(state["dir"]), ms=[round((after - before) * 1000) for before, after in zip(marks, [*marks[1:], now()])])  # `ms`: what this role itself spent on each step, in milliseconds: directory proof and name lookup, exclusive creation, write, flush, the change from writer to holder, and the hash. A raw observation for whoever reads a seal that missed C-3 s (it arrives with the late reply): it says where the time went, and it decides nothing.
    if op == "give":  # A copy for another role while the original stays here. POSIX roles find the object again by identity under the held directory.
        copy = ctypes.c_void_p()
        if WINDOWS:
            target = ok(K.OpenProcess(0x40, False, request["pid"]))  # PROCESS_DUP_HANDLE
            try:
                ok(K.DuplicateHandle(K.GetCurrentProcess(), state["kept"], target, ctypes.byref(copy), 0, False, 2))
            finally:
                let(target)
        return dict(handle=copy.value, to=request["pid"])  # `to`: the process this copy was made in, as the keeper was told.
    if op in ("adopt", "held"):  # Acknowledge with the identity seen on what was actually received or is still kept, never with the value that was announced, and with the process that holds it: a copy made in any other process is not in this one's table.
        with contextlib.suppress(FileNotFoundError) if op == "adopt" else contextlib.nullcontext():  # A POSIX role that looks only after the keeper has removed the name finds nothing: said as an answer, and no acknowledgment.
            state["kept"] = state["kept"] if op == "held" else request["handle"] if WINDOWS else os.open(folder(state, request) / TMP, os.O_RDONLY | os.O_NOFOLLOW)
        if "kept" not in state:
            return dict(id=None, pid=os.getpid())
        return dict(id=identity(state["kept"]), pid=os.getpid())
    if op == "install":  # Never replaces a name. Windows renames the held object itself; POSIX links the name that still is that object.
        base = folder(state, request)
        if WINDOWS:
            name = str(base / FINAL).encode("utf-16-le")
            info = struct.pack("<8xQL", 0, len(name)) + name + b"\0\0"  # FILE_RENAME_INFO: no replace, no root, byte length, name.
            ok(K.SetFileInformationByHandle(state["kept"], 3, info, len(info)))
        else:
            if os.stat(base / TMP, follow_symlinks=False).st_ino != os.fstat(state["kept"]).st_ino:
                raise OSError("the temporary name is no longer the sealed object")
            os.link(base / TMP, base / FINAL, follow_symlinks=False)
            os.unlink(base / TMP)
        hold(request, f"{role}.ack")
        return dict(installed=True)
    if op == "read":  # By the announced name only, read-only, sharing delete with the keeper. Observed values, never expected ones. One open: the caller is given the very bytes that were hashed here, as "hex".
        try:
            handle = opened(request["path"], 0x80000000, 7) if WINDOWS else os.open(request["path"], os.O_RDONLY | os.O_NOFOLLOW)
        except FileNotFoundError:  # No such name: an answer of its own, which confirms nothing.
            return dict(id=None, sha256=None)
        try:
            seen = dict(id=identity(handle), sha256=digest(data := content(handle)), **(dict(hex=data.hex()) if request.get("whole") else {}))
        except BaseException as exc:
            unwind(handle, exc)
            raise
        hold((handle, request), f"{role}.verify")
        let(handle)
        fake = dict(id=dict(id="00" * (24 if WINDOWS else 16)), digest=dict(sha256="00" * 32), partial=dict(sha256=digest(b"")))  # Mocked observations of the fixture.
        return {**seen, **fake.get(request.get("tamper"), {})}
    if op == "revoke" and "kept" not in state:  # Nothing is held here to dispose: said as an answer, for it is no failure of this step. What became of an object made on the way is said at the close.
        return dict(revoked=False)
    if op == "revoke":  # Through the kept object only: Windows disposes by handle, POSIX unlinks the names that still are that object, under the held directory.
        for name in () if WINDOWS else (TMP, FINAL):
            with contextlib.suppress(FileNotFoundError):
                if os.stat(folder(state, request) / name, follow_symlinks=False).st_ino == os.fstat(state["kept"]).st_ino:
                    os.unlink(folder(state, request) / name)
        was = (identity(state["kept"]), dispose(state["kept"]))[0]
        state.pop("kept")
        state["object"] = "gone"  # Only now: a disposal that failed on the way leaves it held, and the close below says so.
        return dict(revoked=True, id=was)  # Affirmed with the identity of the object this role actually held and disposed.
    if op == "close":  # The final handle close: the OS's own answer for each reference this role still held, an empty list when it held none. One that raises is an error reply, never a close.
        kept = [(key, state.pop(key)) for key in ("kept", "dir", "stage") if state.get(key)] + [(f"member:{path}", handle) for path, handle in state.pop("members", {}).items()]
        return dict(refs=[key for key, _ in kept], object=state.get("object", "none"), made=state.get("made"), closed=[shut(handle) for _, handle in kept])  # `object`: what became of the one object this role may have made: never made, still held, or disposed; `made`: which one that was. `refs` names each reference beside its own answer, so that the predicate can hold them against what this role had to close.
    if op == "absent":  # Only a definite lookup miss is absence. Access, sharing and pending-delete errors stay inconclusive.
        try:
            return dict(path=request["path"], absent=not os.stat(request["path"], follow_symlinks=False))
        except OSError as exc:
            return dict(path=request["path"], absent=True if isinstance(exc, FileNotFoundError) else None, note=str(exc))
    if op == "stage":
        return stage_win(state, request)
    if op == "release" and "pin" not in state:
        release_pin(state, request)
    proven(state["stage"], request["identity"], "stage is not the issued object")
    held = state.setdefault("members", {})
    reply = accounted(state, request, inventory(state["root"], None, held), state["stage"])
    if reply:  # A refusal keeps the stage and everything in it as they are, strangers included; a seal answers typed.
        return reply
    for path in reversed(list(held)):  # Children first. A deny-delete handle must close before a delete handle can open, so each name is reopened and disposed only while it still is the object that was held.
        was = (identity(held[path]), let(held.pop(path)))[0]
        dispose(proven(opened(os.path.join(state["root"], path), 0x10080, 7), was, f"stage member changed between custody and disposal: {path}"))
    was = identity(state["stage"])
    dispose(state.pop("stage"))  # The emptied root goes last, through the handle that has held it since this release began.
    return dict(custody="gone", identity=was, inventory=state.get("sealed"))  # The object that was removed, and the same digest the seal answered with (none when no seal preceded): the wrapper ties what was removed to what both parser starts were given.
def release_pin(state, request=None):
    pin = opened_as(state["root"], 0x10081, 3, identity(state["stage"]), "the stage name no longer holds the object the custodian made")
    try:
        let(state["stage"])
    except BaseException as exc:
        unwind(pin, exc)
        raise
    state["pin"] = state["stage"] = pin
def stage_win(state, request):
    parent, parents = None, []
    try:
        run, parents = os.path.join(request["region"], os.path.basename(os.path.dirname(request["path"]))), []
        try:
            for path in (request["region"], run):
                parents.append(opened(path, 0x81, 3))
            if [identity(parent) for parent in parents] != [request["region_id"], request["parent"]] or not plain(parents[1]) or not re.fullmatch("packet-loop-[a-f0-9]{32}", os.path.basename(run)):
                raise OSError("stage parent is not a run directory of the granted region")
            state["root"] = os.path.join(run, "stage")
            state["stage"] = created(state["root"])
        finally:
            for parent in parents:
                let(parent)
        return dict(path=state["root"], identity=identity(state["stage"]))
    except BaseException as exc:
        for rest in parents[parents.index(parent) + 1:] if parent in parents else ():
            try:
                let(rest)
            except BaseException as c_exc:
                exc = OSError(f"{exc}; close failed: {c_exc}")
        raise exc
def inventory(root, top, held):
    """What a custodian itself finds below a held stage root once the writer has finished: sorted rows of relative path, object ID and content hash for every file, and of relative path, object ID and no hash for every plain directory, so that a directory replaced by another object is a difference even when every byte below it is the same. Top-down, each entry is opened once, kept in `held` (on Windows sharing neither write nor delete) and typed, identified and read through that handle only. A link or reparse point is never entered. `top` is the held root descriptor on POSIX, where every name resolves through a held descriptor; Windows lists below `root`, which the caller holds."""
    rows, tree = [], [("", top)]
    for base, handle in tree:
        for name in os.listdir(os.path.join(root, base) if WINDOWS else handle):
            path = f"{base}/{name}" if base else name
            if path not in held:
                held[path] = opened(os.path.join(root, path), 0x80000000, 1) if WINDOWS else os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=handle)
            nested = plain(held[path])
            tree += [(path, held[path])] if nested else []
            rows.append([path, identity(held[path]), None if nested else digest(content(held[path]))])
    return sorted(rows)
def accounted(state, request, rows, root):
    """The one custody decision of both custodians, taken after the writer has finished and before anything is acknowledged or removed. A seal needs the writer's own ledger digest, and it must equal what the custodian finds. A release repeats the comparison against what was sealed, or against the ledger a failed writer left; without any ledger only a truly empty stage is this run's to remove. Returns the refusal that keeps everything as it is, the typed seal, or None when the release may proceed."""
    sealing = request["op"] == "seal-stage"
    ledger = state["sealed"] if "sealed" in state and not sealing else request.get("ledger")
    if not ((digest(rows) == ledger) if isinstance(ledger, str) else not (sealing or rows)):
        return dict(error="stage members are not what the writer recorded; everything is retained untouched", observed=digest(rows), members=len(rows))
    if not sealing:
        return None
    state["sealed"] = ledger
    return dict(custody="sealed", identity=identity(root), members=len(rows), inventory=ledger)
@with_state
def namespace(state, request):
    """Trusted WSL2 provisioner inside the run's own mount and PID namespaces. It keeps every reference it issues."""
    op, libc, stage = request["op"], ctypes.CDLL(None, use_errno=True), state.get("stage")
    def mount(source, target, kind, flags, data=None):
        if libc.mount(source and source.encode(), os.fsencode(target), kind and kind.encode(), flags, data and data.encode()):
            raise OSError(ctypes.get_errno(), f"mount {target}")
    if op == "enter":
        os.unshare(os.CLONE_NEWNS | os.CLONE_NEWPID)
        mount(None, "/", None, 0x44000)  # MS_REC | MS_PRIVATE: no mount made for this run reaches the host.
        mount(request["checkout"], request["checkout"], None, 0x5000)  # MS_BIND | MS_REC: the pinned checkout onto itself, inside this run's namespace only...
        mount(None, request["checkout"], None, 0x1021)  # ...then MS_REMOUNT | MS_BIND | MS_RDONLY: the run identity owns the copy it reads but cannot change a byte of it. Nothing on the checkout itself is altered.
        spaces, uid, pipes = os.open("/proc/self/ns", os.O_RDONLY | os.O_DIRECTORY), request["uid"], []
        try:
            try:
                state.update(uid=uid, stage=request["stage"])
                pipes[:] = report, told = os.pipe2(os.O_CLOEXEC)
                pid = os.fork()
                if not pid:
                    try:
                        mount("proc", "/proc", "proc", 14)
                        os.dup2(request["stdout"], 1)
                        os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
                        os.setgroups([])
                        os.setgid(uid)
                        os.setuid(uid)
                        rights = [os.access(request["region"], os.W_OK), bool(os.statvfs(request["checkout"]).f_flag & os.ST_RDONLY), *(not os.access(path, os.W_OK) for path in (request["checkout"], *request["guard"]))]
                        os.write(told, json.dumps(rights).encode())
                        if all(rights):
                            os.execve(request["argv"][0], request["argv"], request["env"])
                    finally:
                        os._exit(126)
                pipes.pop()
                os.close(told)
                rights = json.loads(os.read(report, 1 << 16) or b"[]")
                pipes.pop()
                os.close(report)
                if not (rights and all(rights)):
                    raise OSError(f"the run identity's rights inside its own namespace are not the granted ones: {rights}")
                threading.Thread(target=lambda: emit(dict(exit=os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]))), daemon=True).start()
                return dict(pid=pid, rights=rights, principal="|".join([str(uid)] + [os.readlink(name, dir_fd=spaces) for name in ("pid_for_children", "mnt")]))
            finally:
                for fd in reversed(pipes):
                    with contextlib.suppress(OSError):
                        os.close(fd)
        finally:
            os.close(spaces)
    if op == "stage":  # Created, mounted and held in the launcher's own directory, where no run principal can rename. Exec is allowed; setuid and devices are not.
        region = os.open(request["region"], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            if not plain(region) or identity(region) != request["region_id"] or len(names := [name for name in os.listdir(region) if re.fullmatch("packet-loop-[0-9a-f]{32}", name)]) != 1:
                raise OSError("stage parent is not a run directory of the granted region")
            run_dir = os.open(names[0], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=region)
            try:
                if not plain(run_dir) or identity(run_dir) != request["parent"]:
                    raise OSError("stage parent is not a run directory of the granted region")
            finally:
                os.close(run_dir)
        finally:
            os.close(region)
        made = created(stage, parent_id=request["dir_id"])  # Exclusive creation under the held parent, which only the provisioner can write: the bare directory this request has just made, held before anything is mounted on its name.
        try:
            mount("tmpfs", stage, "tmpfs", 6, f"size={STAGE_MIB}m,mode=700,uid={state['uid']},gid={state['uid']}")  # MS_NOSUID | MS_NODEV
            state["held"] = os.open(stage, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except OSError:  # Made but not acquired: undo exactly the directory this request made, only while the name still is that object and holds nothing. Anything else stays for controlled recovery.
            if os.path.samestat(os.stat(stage, follow_symlinks=False), os.fstat(made)) and not os.listdir(made):
                os.rmdir(stage)
            raise
        finally:
            os.close(made)
        return dict(path=stage, identity=identity(state["held"]))
    proven(state["held"], request["identity"], "stage is not the issued object")
    if op == "seal-stage":  # Write authority ends for every principal: the stage filesystem itself turns read-only before the parser phase, and the held object's own filesystem must show it.
        mount(None, stage, None, 0x27)  # MS_REMOUNT | MS_RDONLY | MS_NOSUID | MS_NODEV
        if not os.fstatvfs(state["held"]).f_flag & os.ST_RDONLY:
            return dict(error="the stage filesystem did not turn read-only")
    reply = accounted(state, request, inventory(None, state["held"], state.setdefault("members", {})), state["held"])  # Read through the held object: the same recursive rows and the same decision as the Windows keeper.
    if reply:
        return reply
    was = identity(state["held"])
    err = None
    for handle in (*state.pop("members").values(), state.pop("held")):  # `release`: the whole stage filesystem is detached. A busy mount is reported, never forced.
        try:
            os.close(handle)
        except OSError as exc:
            err = err or exc
    if err:
        raise err
    if libc.umount2(os.fsencode(stage), 0):
        raise OSError(ctypes.get_errno(), "stage is still in use")
    os.rmdir(stage)
    return dict(custody="gone", identity=was, inventory=state.get("sealed"))
def emit(reply):
    os.write(1, json.dumps(reply).encode() + b"\n")  # One unbuffered write per line, also from the waiting thread.
def actor(role):
    """Worker loop: one JSON request per line and one reply per request, until the controller closes the pipe or stops the process."""
    state, serve = dict(role=role), namespace if role == "namespace" else perform
    for line in sys.stdin.buffer:
        request = json.loads(line)
        try:
            hold(request, f"{role}.{request['op']}")
            reply = serve(state, request)
        except Exception as exc:  # Whatever went wrong is said: a role that died of it would only look silent.
            reply = dict(error=f"{type(exc).__name__}: {exc}")
        emit(dict(reply, seq=request["seq"]))
    return 0
class Broken(Exception):
    """The records are not what one healthy run leaves."""
def due(evidence, asked, given):
    """The references the launcher must have opened for a run with these holders, by name: known from the holders it declared, the roles that answered and the handoffs that were made, never from the list it closed. So a reference that was never put on that list is missing here (DT1-04)."""
    holders, names = evidence["holders"], ["store"] + ["region"] * ("worker" in evidence["holders"])
    if evidence.get("os") != "windows":
        return sorted(names + ["stdout"] * ("namespace" in holders))
    return sorted(names + ["marks"] * ("witness" in holders) + [f"job:{role}" for role in holders] + [f"loaded:{role}" for role in READERS] + [f"proof:{role}" for role in asked] + [f"handoff:{role}" for role in given])
def judge(evidence, final=True):
    """The one terminal predicate: the lifecycle's outcome and the arbiter's health decision both come from here, and only from records the controller stamped when it received them. Anything but the records of one healthy run is "unconfirmed". `final=False` is the same predicate before the holders are closed: the confirmation at C-1 s and the recovery at C-0.25 s."""
    try:
        return replay(evidence, final)
    except (Broken, AttributeError, LookupError, TypeError, ValueError):  # Also a record of another shape.
        return "unconfirmed"
def replay(evidence, final):
    """Reads the trace once, from its first record to its last, as the controller made it. At every step the records already read say which record must come next, from whom, with which values and inside which window of the one cutoff C; a record that is missing, repeated, moved, foreign, late or different is Broken there, and so is one more record after the last (DT1-02)."""
    trace, cutoff, sealed, names, receivers, holders = evidence["trace"], evidence["cutoff"], evidence["sealed"], evidence["names"], evidence["receivers"], set(evidence["holders"])  # `receivers`: per role, the process the OS showed inside that role's own owned group when it answered ready. `holders`: every actor the controller started.
    def need(fine):
        if not fine:
            raise Broken
    need(type(final) is bool)
    need(evidence["os"] in ("posix", "windows"))
    need(LIST(names) and len(names) == len(set(names)) == 2 and all(TEXT(name) for name in names) and ID(evidence["dir_id"], windows := evidence["os"] == "windows"))
    wrapper, run = "wrapper" if windows else "namespace", bool(holders & {"namespace", "wrapper"})
    need(holders == {*ROLES, "worker", wrapper} if run else set(ROLES) <= holders <= {*ROLES, "worker", "witness"})
    need((run or not ({"deadline", "exit_at", "exit_code"} & set(evidence))) and (final or "exit_code" not in evidence or WHOLE(evidence["exit_code"])))
    deadline, exit_at = evidence.get("deadline", cutoff), evidence.get("exit_at", 0.0)
    need(all(NUMBER(mark) for mark in (cutoff, deadline, exit_at)) and cutoff <= deadline)
    need(isinstance(evidence["cells"], dict) and set(evidence["cells"]) == {*LOWERED, "namespace"} and all(WHOLE(count) and count > 0 for count in evidence["cells"].values()))
    need([note.get("n") for note in trace] == list(range(1, len(trace) + 1)) and LIST(evidence["holders"]) and len(evidence["holders"]) == len(holders))
    need(isinstance(roots := evidence.get("roots"), dict) and set(roots) == holders and all(PID(pid, windows) for pid in roots.values()))
    need("stage_in" in evidence and maybe(TEXT)(evidence.get("stage_in")) and (not run or TEXT(evidence.get("stage_in"))) and isinstance(evidence.get("late"), dict) and all(LIST(answers) for answers in evidence["late"].values()))
    need(((LIST(hv := evidence.get("held")) and all(TEXT(x) for x in hv)) if "held" in evidence else not final) and ((isinstance(sv := evidence.get("signs"), dict) and all(TEXT(k) and (WHOLE(v) if k == "exit" else NUMBER(v)) for k, v in sv.items())) if "signs" in evidence else not final))
    need(not (run and final) or "deadline" in evidence and "exit_at" in evidence and WHOLE(evidence.get("exit_code")))
    need(all(recorded_well(note, windows) for note in trace))  # Each record has the form of its kind before anything is concluded from it.
    rest = [note for note in reversed(trace) if not ("witness" in holders and (note["event"], note.get("role")) == ("holding", "witness"))]  # Next record last. What a fixture's witness saw of a hold is raw observation: it decides nothing.
    w_obs = [note for note in trace if "witness" in holders and note["event"] == "holding" and note.get("role") == "witness"]
    need(bool(trace) and (not w_obs or w_obs[-1] is not trace[-1] and all(NUMBER(note.get("at")) and note["at"] < cutoff for note in w_obs)))
    start, confirm, tail = cutoff - START, cutoff - CONFIRM, cutoff - TAIL
    def ahead(event, role=None):
        return bool(rest) and (rest[-1]["event"], rest[-1].get("role")) == (event, role)
    def step(event, role=None, before=float("inf")):  # The next record: of this kind, from this role, received inside its window. Returns the whole note.
        need(ahead(event, role) and rest[-1]["at"] < before)
        return rest.pop()
    def answer(event, role, before=float("inf")):
        return step(event, role, before).get("reply") or {}
    def stopped(role, before):
        step("stopped", role, before)
        holders.discard(role)
    def absent(path, before):
        need(answer("absent", "observer", before).get("path") == path)
    def shut_all(entry, *wanted):  # Exactly these references, by name, and the OS's own yes for each of them.
        need(sorted(entry["refs"]) in wanted and len(entry["closed"]) == len(entry["refs"]) and all(mark is True for mark in entry["closed"]))
    def let_go(before, state, own, *wanted):  # The keeper's one close: the OS closed exactly the references it had to hold at that point, and the one object it may have made is the one the records above speak of, in the state they left it in.
        reply = answer("close", "keeper", before)
        need((reply["object"], reply["made"]) == (state, own))
        shut_all(reply, *wanted)
    copies = [note["reply"] for note in trace if note["event"] == "give"] + [said["reply"] for answers in evidence["late"].values() for said in answers if said["op"] == "give"]
    need(all((reply["handle"] is None) is (evidence["os"] != "windows") for reply in copies if reply))  # A copy has a number in its receiver's own table on Windows; a POSIX role is given none.
    installed, asked, given, handed = False, [*ROLES, *(["worker"] if "worker" in holders else [])], [], []  # `given`: roles a copy was made for; `handed`: those that acknowledged it.
    if "namespace" in holders:
        entered = answer("enter", "namespace")
        need(len(entered["rights"]) == evidence["cells"]["namespace"] and all(mark is True for mark in entered["rights"]))
    if run:  # A run has a wrapper, and it claimed its grant exactly once, before any role was started (G3-CLAIM-1). A second `hello` leaves a second record, which fits nowhere.
        step("claim")
    ready = {role: answer("ready", role, cutoff) for role in asked}
    whole = step("ready", None, cutoff)
    need(whole["readers"] == "os-verified" if run or windows else whole["readers"] in ("os-verified", "same principal: fixture only"))  # Only a POSIX fixture may keep its readers under one principal.
    need(isinstance(receivers, dict) and all(PID(pid, windows) for pid in receivers.values()) and len(receivers) == len(set(receivers.values())) == len(asked) and ("namespace" not in holders or entered["pid"] not in receivers.values()))  # Each role answers from its own proven process, apart from the wrapper, and no foreign role is listed.
    for role, reply in ready.items():  # The controller's conclusion is not taken on its word: each role is the one it was started as, answered from the process that was proven to be it, and, where the OS separates the principals, was denied every one of the write rights the controller had it ask for (`cells`: how many, counted by the controller); the worker probe has itself written in its region.
        need(reply["role"] == role and reply["pid"] == receivers.get(role) and reply["wrote"] is (True if role == "worker" else None))
        need((reply["denied"] is None) is (role not in LOWERED))
        need(role not in LOWERED or len(reply["denied"]) == evidence["cells"][role] and all(mark is True if whole["readers"] == "os-verified" else type(mark) is bool for mark in reply["denied"]))
    custodian, stage, made, inventory = "namespace" if "namespace" in holders else "keeper", None, {}, None
    if ahead("stage", custodian):  # At most one stage, its seal by its custodian, and the release of that same inventory inside C-3 s. A stager that failed asks for no seal; the custodian then compared the failed writer's own ledger before it removed anything.
        made = answer("stage", custodian)
        stage, mod = made["path"], ntpath if windows else posixpath
        place = mod.dirname(stage) if not windows else mod.dirname(mod.dirname(stage))  # The provisioner's own directory, or one run directory below the region.
        need(mod.basename(stage) == "stage" and place == evidence["stage_in"] and stage[len(place):len(place) + 1] in ("/", "\\") and "//" not in stage and (not windows or "\\\\" not in stage and not ("/" in stage and "\\" in stage)) and made["identity"] != evidence["dir_id"] and (not windows or re.fullmatch("packet-loop-[0-9a-f]{32}", mod.basename(mod.dirname(stage))) is not None))
        if ahead("seal-stage", custodian):
            seal = answer("seal-stage", custodian)
            inventory = seal["inventory"]
            need(seal["identity"] == made["identity"])
        freed = answer("release", custodian, start)
        need((freed["identity"], freed["inventory"]) == (made["identity"], inventory))
    def lates(own):  # What came too late granted nothing, and still has to be what a working step answers: to a request that was made, in its form, and about the very objects and processes of this run. `own`: the object the keeper disposed of when nothing was sealed in time.
        slots = {role: [(note["event"], note["reply"]["seq"] if note["reply"] else None) for note in trace if note.get("role") == role and "reply" in note and note["event"] != "stopped"] for role in evidence["holders"]}
        for role, answers in evidence["late"].items():
            need(role in slots)
            for said in answers:
                op, reply = said["op"], said["reply"]
                need(answered_well(op, reply, role, windows) and set(said) == {"op", "about", "reply"})
                at = next((index for index, item in enumerate(slots[role]) if item == (op, None)), None)
                need(at is not None)  # To a question whose record was left without its answer. `loaded` has no record: a reader that was not taken down for want of it was never ready.
                slots[role][at] = (op, reply["seq"])
                need(op != "adopt" or all(note["reply"] for note in trace if note["event"] == "give"))
                need(op not in ("seal", "revoke") or "id" not in reply or reply["id"] == (sealed["id"] if sealed else own))
                need(reply.get("id") is not None or "id" not in reply or op == "adopt" and role == "recovery" and evidence["os"] != "windows" or op == "read" and not installed)  # Nothing found. A POSIX recovery looks for the name itself, and the keeper had removed it by then; a verifier finds none where nobody installed it.
                need(op != "revoke" or role != "recovery" or reply["revoked"])
                need(op not in ("adopt", "held") or reply["pid"] == receivers[role])
                need(op != "seal" or reply["dir"] == evidence["dir_id"])
                need(op != "give" or PID(said["about"], windows))
                need(reply["to"] == said["about"] == receivers[given[-1]] if op == "give" else said["about"] is None)
        need(all((nums := [seq for _, seq in items if seq is not None]) == sorted(set(nums)) for items in slots.values()))  # Each answer of one role to a question of its own, in the order they were asked.
    finishing = lambda: need(not run or all(note["at"] >= exit_at for note in rest))  # Every record left by `finish` after the launcher saw the wrapper exit carries `at >= exit_at`.
    def ended(state=None, own=None, *refs):  # What follows on every path once the wrapper has gone, inside C: the stage's name seen absent, the keeper's close unless recovery already had it, every holder still running seen gone, and every reference of the launcher's own closed.
        if stage:
            absent(stage, cutoff)
        if state:
            let_go(cutoff, state, own, *refs)
        while holders:  # The order of these stops says nothing.
            need(rest and rest[-1].get("role") in holders)
            stopped(rest[-1]["role"], cutoff)
        shut_all(step("released", None, cutoff), due(evidence, asked, given))
        need(not rest)
    if not ahead("seal", "keeper"):  # Nothing was published: both names are observed absent, and the keeper held nothing.
        need(final and sealed == {})
        if run:  # Said by the wrapper itself; one that merely ended left no idle run.
            step("abandon")
        finishing()
        for name in names:
            absent(name, cutoff)
        lates(None)
        ended("none", None, [])
        return "idle"
    kept = step("seal", "keeper")
    reply = kept.get("reply") or {}
    need({key: reply[key] for key in ("id", "sha256") if reply} == sealed)
    need(not sealed or kept["at"] < start and reply["dir"] == evidence["dir_id"] and sealed["id"] != evidence["dir_id"])  # Sealed in time, in the very directory the launcher made, as another object; or not known to be sealed at all, and then nobody is given anything below.
    need(HASH(evidence.get("expected")))
    granted, confirmed = bool(sealed) and sealed["sha256"] == evidence["expected"], False
    for role in ("recovery", "publisher"):  # The handoffs, recovery first. The first one that is refused or not acknowledged with the sealed identity ends them; one that is must have gone to the proven process of that role and come back from it before C-3 s.
        if granted and ahead("handoff", role):
            need(rest.pop()["refused"] in receivers.values())
            granted = False
        elif granted:
            give, adopt = step("give", "keeper"), step("adopt", role)
            to, got, receiver = (give.get("reply") or {}).get("to"), adopt.get("reply") or {}, receivers[role]
            granted = got.get("id") == sealed["id"]
            need(not got or got["id"])  # In time, the keeper still holds the name.
            need(to in (None, receiver) and got.get("pid") in (None, receiver) and (not got or to) and all(note["at"] < start for note in (give, adopt) if note["reply"]))  # An answer that is here was here in time, whatever became of the handoff.
            given.append(role)
            handed += [role] if granted else []
    if granted and ahead("permit"):  # The single install permit, only after both acknowledgments and inside its window. What follows it either confirms the publication by C-1 s or sends it to recovery.
        step("permit", None, start)
        notes = [step("install", "publisher"), step("read", "verifier"), step("held", "keeper")]
        install, read, held = [note.get("reply") or {} for note in notes]
        need(all(note["at"] < confirm for note in notes if note["reply"]))
        installed = bool(install) or any(said["op"] == "install" and said["reply"].get("installed") is True for said in evidence["late"].get("publisher") or ())
        confirmed = bool(install) and {key: read.get(key) for key in sealed} == sealed and held.get("id") == sealed["id"]
        need(not read or read["id"] or not installed)  # The announced name is missing only when nobody said that it was installed.
        need(held.get("pid") in (None, receivers["keeper"]))  # Whatever it said, it was said by the process proven to be the keeper.
    elif granted:  # Everything was acknowledged and still no permit: only because its window had passed.
        need(rest and rest[-1]["at"] >= start)
    if confirmed:
        if final:  # The bytes the caller is handed are the ones the observer read through its one open, and they hash to the sealed digest (Astra-4).
            finishing()
            shown = answer("read", "observer", cutoff)
            need({key: shown.get(key) for key in sealed} == sealed and evidence["hex"] == shown["hex"] and digest(bytes.fromhex(shown["hex"])) == sealed["sha256"])
            ended("held", sealed["id"], ["dir", "kept"])
        need(not rest)
        lates(None)
        return "published"
    for role in ("publisher", "verifier"):  # Recovery, inside C-0.25 s. Both users of the names are gone before any disposition is asked.
        stopped(role, tail)
    affirmed, own = False, None
    if "recovery" in handed:  # Recovery first, through the copy it acknowledged, and only then.
        reply = answer("revoke", "recovery", tail)
        affirmed = bool(reply.get("id"))
        need(not reply or affirmed)  # It held the object: it cannot have had nothing to dispose of.
        need(not affirmed or reply["id"] == sealed["id"])
    if not affirmed:  # The keeper disposes through its original. With a sealed object that must be affirmed, for that object; without one the names below and the references the keeper lets go of show that nothing is left.
        reply = answer("revoke", "keeper", tail)
        own = reply.get("id")
        need(own == sealed["id"] if sealed else reply)
        need(own != evidence["dir_id"])
    let_go(tail, *(("gone", own, ["dir"]) if own else ("held", sealed["id"], ["dir", "kept"]) if sealed else ("none", None, [], ["dir"])))  # An object made too late to be answered for is not one that was never made: it counts only as disposed, and what was disposed is what the keeper made.
    lates(own)
    for role in ("recovery", "keeper"):
        stopped(role, tail)
    for name in names:
        absent(name, tail)
    if final:
        need(step("recovery", None, tail)["outcome"] == "recovered")
        finishing()
        ended()
    need(not rest)
    return "recovered"
class Lifecycle:
    principals, wrapper_peer = {}, None
    def __init__(self, directory, reader=None, held=None, worker=None, **fixture):
        self.fixture, self.reader, self.worker, self.trace, self.outcome, self.cutoff, self.sealed, self.expected, self.handed, self.actors, self.peers = fixture, reader, worker or {}, [], "idle", None, {}, None, [], {}, {}
        self.publish_started, self.principals, self.wrapper_peer = False, dict(fixture.get("principals") or {}), None
        self.held = held = held or (opened(directory, 0x80, 7) if WINDOWS else os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))  # The controller's own reference, on `run` the one its creating call returned: its identity is the object every role must find.
        self.marks = f"{directory}-holds" if fixture.get("holds") else None  # Fixture only: where a held actor keeps its gate, beside the publication directory and never in it.
        self.common, self.names, self.owned = dict(dir=str(directory), dir_id=identity(held), fd=None if WINDOWS else held, holds=fixture.get("holds"), marks=self.marks, **self.worker), [str(Path(directory) / name) for name in (FINAL, TMP)], [("store", held)]  # `owned`: every reference the launcher itself opened for this run, by name; all are closed, and each close judged, at the end. No role exists yet: `ready` starts them, on `run` only after the claim.
        if self.marks and WINDOWS:  # Labelled, so that a lowered reader can keep a gate there too.
            self.owned.append(("marks", created(self.marks, 0x80081, 3)))
            labelled(self.owned[-1][1], UNTRUSTED)
        elif self.marks:
            os.mkdir(self.marks)
    def note(self, event, at=None, **data):
        self.trace.append(dict(event=event, n=len(self.trace) + 1, at=now() if at is None else at, **data))  # `n`: this observation's own number, in the order the controller made it.
    def evidence(self, **observed):
        return dict(trace=self.trace, os="windows" if WINDOWS else "posix", cells={role: len(WRITES) * len(cells(role, self.common)) for role in LOWERED} | dict(namespace=3 + len(self.common.get("guard") or ())), cutoff=self.cutoff, sealed=self.sealed, expected=self.expected, names=self.names, dir_id=self.common["dir_id"], stage_in=self.common.get("region") if WINDOWS else self.common["dir"], holders=sorted(self.actors), receivers=self.peers, late={role: list(actor.late) for role, actor in self.actors.items() if actor.late}, roots={role: actor.process.pid for role, actor in self.actors.items()}, **observed)  # `holders`: declared by the controller from the actors it started, so a stop record that is missing cannot go unnoticed. `receivers`: the proven process of each role; `roots`, the processes the controller itself started, only show a reader of the log whether a launcher stood in between.
    def late(self, role, message, reply):
        """In hand, but not in time: kept with the request it answers, and no answer from here on."""
        self.actors[role].late.append(dict(op=message["op"], about=message.get("pid"), reply=reply))
    def ask(self, role, limit, **message):
        reply = self.actors[role].ask(limit, **self.common, **message) if role in self.actors else None  # A role that was never started answers nothing.
        if reply and role in ROLES[2:4] and self.fixture.get("tamper") == dict(install="lost", read="late").get(message["op"], 0):  # Mocked observations: a dropped acknowledgment, or a confirmation that only arrives after C-1 s. Kept as late evidence, never used.
            reply = self.late(role, message, reply)
        at = now()
        if reply and at >= limit:  # Received, but not before its limit by the very clock the record is stamped with: late evidence, like every answer after it.
            reply = self.late(role, message, reply)
        self.note(message["op"], at=at, role=role, reply=reply)
        return reply or {}
    def ready(self, limit):
        """The file-touching roles start here and nowhere earlier: on `run` only once the single claim has been accepted. No role is asked anything unless every one of them, and the wrapper, is confirmed inside its own owned group. Then every role answers before any permit: the OS denies each lowered role every write right, asked one by one, on each of its own `cells`; the worker probe, which carries the wrapper's own policy, has written in the run region, where both readers are denied; and the OS shows every lowered process, the wrapper included, under the principal that was measured."""
        uid, apart, trusted, holds = self.worker.get("runs_as"), dict(user=self.reader, group=self.reader, extra_groups=[]) if self.reader else {}, dict(pass_fds=[] if WINDOWS else [self.held]), {p for p, w in (self.fixture.get("holds") or {}).items() if w is not None}
        self.actors.update({role: Actor(role, holds=holds, **(apart if role in READERS else trusted)) for role in ROLES})
        if self.worker:  # Not the wrapper, but a process made the same way under the same policy, which the OS confirms for both below.
            self.actors["worker"] = Actor("worker", holds=holds, **(dict(user=uid, group=uid, extra_groups=[]) if uid else {}))
        if self.marks:  # Fixture only: the observer of holds, apart from every role that can be held.
            self.actors["witness"] = Actor("witness", holds=holds)
        owned, split = all(actor.job for actor in self.actors.values()) and not self.fixture.get("uncontained"), bool(WINDOWS or self.reader)
        me = None if WINDOWS else os.geteuid()
        asked, principal = [role for role in self.actors if role in ROLES or role == "worker"], {**dict.fromkeys(READERS, self.reader if split else me), "worker": uid if uid is not None else (-1 if "namespace" in self.actors or split else me), **self.principals}
        lowered = []
        for role, loaded in [(role, self.actors[role].member(said["pid"] if answered_well("loaded", said := self.actors[role].ask(limit, op="loaded")) else None)) for role in READERS] if WINDOWS and owned else []:
            if loaded:
                self.owned.append((f"loaded:{role}", loaded))
                lowered.append(bool(lower(loaded, UNTRUSTED)))
            else:
                lowered.append(False)
        fine = owned and all((reply := self.ask(role, limit, op="ready")).get("role") == role and (reply.get("denied") == [True] * len(WRITES) * len(cells(role, self.common)) or not split or role not in LOWERED) and (role != "worker" or reply.get("wrote") is True) for role in asked)
        answered = {note["role"]: (note["reply"] or {}).get("pid") for note in self.trace if note["event"] == "ready" and note.get("role")}
        proofs = {role: self.actors[role].member(pid) for role, pid in answered.items()}
        self.peers.update({role: answered[role] for role in asked if proofs.get(role)})
        self.owned += [(f"proof:{role}", proof) for role, proof in proofs.items() if proof] if WINDOWS else []
        fine = fine and all(lowered) and all(role in self.peers and self.actors[role].process.poll() is None for role in asked) and all(role not in LOWERED or role == "wrapper" and actor.process.poll() is not None or (token_sid(25, int(proofs.get(role) or actor.process._handle)) == (UNTRUSTED if role in READERS else LOW) if WINDOWS else principal.get(role) in (None, os.stat(f"/proc/{proofs[role]}").st_uid)) for role, actor in self.actors.items()) and self.verified(proofs, me, uid)
        self.note("ready", fine=fine, owned=owned, readers="os-verified" if split else "same principal: fixture only")
        self.outcome = "idle" if fine else "not_ready" if owned else "uncontained"
        return fine
    def verified(self, proofs, me, uid):
        def safe(fn, *a):
            with contextlib.suppress(OSError):
                return fn(*a)
        if WINDOWS:
            def win_role(role, actor):
                if not TEXT(want := self.principals.get(role, me_sid)):
                    return False
                if actor.process.poll() is not None:
                    return role == "wrapper" and actor.lowered and safe(token_sid, 1, int(actor.process._handle)) == want
                ref = proofs.get(role) if role not in ("wrapper", "witness") else actor.member(actor.process.pid)
                live = bool(ref) and K.WaitForSingleObject(ref, 0) == 258 and safe(token_sid, 1, int(ref)) == want
                return bool(shut(ref)) and live if role in ("wrapper", "witness") and ref else live
            return TEXT(me_sid := safe(token_sid, 1)) and all(win_role(r, a) for r, a in self.actors.items())
        def proc_ok(actor, pid, want):
            if not (PID(pid, False) and WHOLE(want) and want >= 0 and actor.member(pid) == pid) or (pfd := safe(os.open, f"/proc/{pid}", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)) is None:
                return False
            sfd, ok_p = None, False
            with contextlib.suppress(IndexError, OSError, ValueError):
                if (st := os.fstat(pfd)).st_ino == os.stat(f"/proc/{pid}").st_ino and st.st_uid == want and b") " in (raw := os.read(sfd := os.open("stat", os.O_RDONLY, dir_fd=pfd), 512)):
                    parts = raw.rsplit(b") ", 1)[1].split()
                    ok_p = len(parts) >= 3 and parts[0] not in (b"Z", b"X", b"x") and int(parts[2]) == actor.process.pid
            return all((sfd is None or shut(sfd) is True, shut(pfd) is True, ok_p))
        want_u = lambda r: self.principals.get(r, self.reader if r in READERS and ("namespace" in self.actors or self.reader is not None) else uid if r == "worker" and ("namespace" in self.actors or uid is not None) else me)
        ns, wp, wwant = self.actors.get("namespace"), self.wrapper_peer or {}, self.principals.get("wrapper", uid)
        ok_all = WHOLE(me) and me >= 0 and all((r in proofs or a.process.poll() is None) and (t := proofs.get(r) if r in proofs else a.process.pid) and proc_ok(a, t, want_u(r)) for r, a in self.actors.items())
        return bool(ok_all and (not ns or PID(wpid := wp.get("pid"), False) and wpid != ns.process.pid and WHOLE(wwant) and wwant >= 0 and wwant != want_u("namespace") and wp.get("rights") == [True] * (3 + len(self.common.get("guard") or ())) and ("exit" in ns.signs and wwant == uid or proc_ok(ns, wpid, wwant))))
    def halt(self, role, limit):
        """Stop one actor's whole owned group and observe that the OS shows no process of it left: a dead process holds no handle. Recorded with it: what was still running in the group when the stop began; the hold occurrences of this role whose gates the witness found held at that moment, asked of the OS and not of the actor; and, as a second observation once the group is gone, which of those gates the OS then showed free. A witness that gave no answer in time is recorded as `holding: null` and proves nothing. A fixture may mock a slow observation."""
        actor, visible, before = self.actors[role], now() + self.fixture.get("quiesce", {}).get(role, 0), self.actors[role].left()
        def witness(answer):  # What the witness itself saw of this role's gates under `answer` ("holding" or "free"), or None when it gave no such answer inside its slice. An observation that was not made is not an observation of nothing: it shows neither a hold nor its release, and no later answer stands in for it.
            seen = self.ask("witness", min(limit, now() + SLICE), op="holding").get(answer) if "witness" in self.actors and role != "witness" else []
            return None if seen is None else [sign for sign in seen if sign.startswith(role + ".")]
        holding = witness("holding")  # Before the stop: still held at the point of enforcement, so the operation had not ended by itself.
        actor.kin, whole = actor.family()  # Also before the stop: every process then in the group, so that "gone" below means each of them has exited and let go of what it held, not only the root this controller started.
        with contextlib.suppress(OSError):
            (K.TerminateJobObject(actor.job, 1) if WINDOWS else os.killpg(actor.process.pid, 9)) if actor.job else actor.process.kill()
        while now() < limit and (actor.left() or now() < visible):
            time.sleep(0.002)
        gone = whole and actor.left() == 0 and now() >= visible and not actor.stuck and actor.heard(limit)
        while actor.kin:  # The references taken for this stop are closed whatever it showed, and one the OS did not close leaves the stop unconfirmed.
            gone = shut(actor.kin.pop()) is True and gone
        after = witness("free") if holding else None  # After it: the release, observed apart from the entry.
        released = sorted(set(holding or ()) & set(after or ()))  # Only a gate the witness answered for both times, held before the stop and opened by the witness after it, was ended by the stop. A gate that is missing from either answer, or met any other error, leaves the hold unproven.
        self.note("stopped", role=role, reply=dict(gone=gone, running=before, holding=holding, released=released))
        return gone
    def publish(self, payload, cutoff):
        """Install by C-3 s and confirm by C-1 s, or revoke and observe absence by C-0.25 s, under the cutoff H already fixed. Returns the confirmed record or None. It never sets `cutoff` itself."""
        self.publish_started, self.expected = True, digest(payload)
        sealed = self.ask("keeper", cutoff - START, op="seal", data=payload.hex())
        if sealed.get("refused"):  # Occupied names: nothing of this run exists and nothing foreign is touched.
            self.outcome = "refused"
            return None
        self.sealed = {key: sealed[key] for key in ("id", "sha256") if sealed.get(key)}  # What the keeper read from the sealed object itself: every later record must name it.
        granted = len(self.sealed) == 2 and self.sealed["sha256"] == self.expected
        for role in ("recovery", "publisher"):  # Recovery first. Each acknowledges the identity it actually received while the keeper keeps the original; a wrong or missing one starts no further actor.
            receiver = self.peers.get(self.fixture.get("stray") or role)  # The process proven to be this role. The fixture knob mocks a misdirection: it names the proven process of another role instead.
            proof = granted and self.actors[role].member(receiver)  # Proven again at the handoff itself, by the OS and for this role's own group; on Windows the reference is then held across the handoff. Anything else is refused before the keeper gives a copy to anyone.
            if granted and not proof:
                self.note("handoff", role=role, refused=receiver)
            granted = bool(proof) and self.ask(role, cutoff - START, op="adopt", handle=self.ask("keeper", cutoff - START, op="give", pid=receiver).get("handle")).get("id") == sealed["id"]
            self.owned += [(f"handoff:{role}", proof)] if WINDOWS and proof else []
            self.handed += [role] if granted else []
        if granted and (at := now()) < cutoff - START:
            self.note("permit", at=at)  # The single install permit. The acknowledgment below is an observation, never the proof.
            for role, request in (("publisher", dict(op="install")), ("verifier", dict(op="read", path=self.names[0], tamper=self.fixture.get("tamper"))), ("keeper", dict(op="held"))):
                self.ask(role, cutoff - CONFIRM, **request)
            if judge(self.evidence(), final=False) == "published":  # Decided from the stamped records alone: a reply received at or after C-1 s confirms nothing.
                self.outcome = "published"
                return dict(path=self.names[0], **self.sealed)
        self.recover()
        return None
    def recover(self, limit=None):
        """No further permit. Stop publisher and verifier; only once both were seen gone is a disposition asked, and then one contender affirms it for the sealed object itself (recovery through the copy it acknowledged at the handoff, the keeper through the original when recovery never acknowledged one or does not affirm); the keeper closes, both holders are stopped and seen gone, and only then both names are looked up. The predicate wants each of these records once, in this order, inside C-0.25 s."""
        limit = limit or self.cutoff - TAIL
        if all([self.halt(role, limit) for role in ROLES[2:4]]):  # Both are stopped in any case; a holder still alive leaves the object undisposed and the outcome unconfirmed.
            if not (ROLES[0] in self.handed and self.ask(ROLES[0], min(limit, now() + SLICE), op="revoke").get("revoked")):
                self.ask(ROLES[1], min(limit, now() + SLICE), op="revoke")
        self.ask("keeper", min(limit, now() + SLICE), op="close")
        for role in ROLES[:2]:
            self.halt(role, limit)
        for name in self.names:
            self.ask("observer", min(limit, now() + SLICE), op="absent", path=name)
        self.outcome = judge(self.evidence(), final=False)
        self.note("recovery", outcome=self.outcome, left_ms=round((limit - now()) * 1000))
    def finish(self, cleanup_limit, evidence_cutoff, **observed):
        """After the wrapper has gone: one independent observation of the announced name against the sealed identity and digest (a mismatch is revoked and looked up like any failed confirmation), then every holder still running is stopped and seen gone, the controller's own handles are closed, and the one predicate decides over everything recorded, the observed exit included. `cleanup_limit` only bounds the cleanup; `evidence_cutoff` is H when it was fixed, else None, and is never replaced by the cleanup limit: without a cutoff request `E.cutoff` stays None and `judge` says `unconfirmed`."""
        limit = cleanup_limit
        if evidence_cutoff != self.cutoff:  # H is fixed in one place only; a caller that names another one is no evidence of it.
            self.outcome = "unconfirmed"
        if "observer" not in self.actors:  # The wrapper ended without an accepted claim: nothing was granted, no role was started, and none is started now. Never healthy (G3-CLAIM-1).
            self.outcome = "unclaimed"
        seen = self.ask("observer", limit, op="read", path=self.names[0], whole=True) if self.outcome == "published" else self.sealed  # The reader role's one open yields identity, digest and the very bytes that are later delivered to the caller.
        if any(seen.get(key) != value for key, value in self.sealed.items()):
            self.recover(limit)
        stages = [note["reply"]["path"] for note in self.trace if note["event"] == "stage" and (note["reply"] or {}).get("path")]
        for name in (self.names if self.outcome == "idle" else []) + stages:  # Both names of a run that published nothing, and the stage the custodian says it removed: each looked up by this launcher's own observer, whatever the wrapper reported.
            self.ask("observer", limit, op="absent", path=name)
        if not any(note["event"] == "close" for note in self.trace):  # Once in a run. A recovery has already asked, and a close nobody saw answered is never asked again.
            self.ask("keeper", min(limit, now() + SLICE), op="close")
        for role in [role for role in self.actors if role not in {note.get("role") for note in self.trace if note["event"] == "stopped"}]:
            self.halt(role, limit)
        mine, closed = self.owned + [(f"job:{role}", actor.job) for role, actor in self.actors.items() if WINDOWS and actor.job], []
        bounded(limit, lambda: [closed.append(shut(handle)) for _, handle in mine])  # Off the decision thread, like every other close: closing a directory reference is a file operation, and it can wait behind a holder's unfinished one on the same directory. Awaited no longer than C; nothing is waited for after it.
        self.note("released", refs=[name for name, _ in mine], closed=(done := list(closed)) + [None] * (len(mine) - len(done)))  # Every reference the launcher opened for this run (publication directory, run region) and every Job handle, closed last, in this order; each result is recorded and judged. None: not shown closed by C, which is judged like a close that failed.
        held = sorted({hold.split("#")[0] for note in self.trace if note["event"] == "stopped" for hold in note["reply"]["released"]})
        result = dict(self.evidence(**observed, hex=seen.get("hex")), held=held, signs={sign: at for actor in self.actors.values() for sign, at in actor.signs.items()})
        self.outcome = judge(result) if self.outcome in HEALTHY else self.outcome
        return dict(result, outcome=self.outcome)
class Channel:
    """The one typed channel to the controller wrapper, under the name the launcher chose for this run. Its peer is identified through the OS. On WSL2 the launcher listens on a socket it hands to the run UID. On Windows the lowered wrapper cannot write to an object the launcher makes, so the wrapper serves the pipe (an object of its own integrity level) and the launcher connects to it, then asks the OS which process serves the end it reached: another process that took the name first is a peer mismatch, and the claim is refused."""
    def __init__(self, path, run_id, uid):
        self.lines, self.peer, self.ended, self.name = queue.Queue(), None, None, f"wp1663-{run_id}" if WINDOWS else str(path)
        if not WINDOWS:
            self.server = socket.socket(socket.AF_UNIX)
            self.server.bind(self.name)
            os.chown(self.name, uid, 0)
            self.server.listen(1)
        threading.Thread(target=self.pump, daemon=True).start()
    def pump(self):
        """Off the decision thread: reach one peer, record who the OS says it is, then forward its lines. `ended` is set after the last of them: "whole" when the peer's end is gone and every byte it sent was a line that is now in the queue, else "cut". Until then more may come, however empty the queue is."""
        rest, whole = b"", True
        try:
            if WINDOWS:
                link, pid = None, D()
                while link is None:  # Until the wrapper has made its pipe. A wrapper that never does is seen by the controller as a wrapper that exits without a claim.
                    try:
                        link = Client(rf"\\.\pipe\{self.name}", family="AF_PIPE")
                    except FileNotFoundError:
                        time.sleep(0.02)
                K.GetNamedPipeServerProcessId(H(link.fileno()), ctypes.byref(pid))
                self.peer, self.write = pid.value, link.send_bytes
            else:
                link = self.server.accept()[0]
                self.peer, self.write = struct.unpack("3i", link.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))[:2], link.sendall
            while (chunk := link.recv_bytes() if WINDOWS else link.recv(1 << 16)) or WINDOWS:  # An empty read ends a socket; on a pipe it is only an empty message, and the end is EOFError.
                *lines, rest = (rest + chunk).split(b"\n")
                for line in lines:
                    if not isinstance(request := strict_json(line), dict):
                        raise ValueError("a request is an object")
                    self.lines.put(request)
        except EOFError:  # The peer closed its end. Whatever it had sent was read before the OS said so.
            pass
        except (OSError, RecursionError, ValueError):  # Any other failure to read, a connection that was reset included, or a line that is no request: nobody knows what else there was.
            whole = False
        if not WINDOWS:  # One wrapper, one connection: whoever else reached the socket has said something that nobody read.
            with contextlib.suppress(BlockingIOError):
                self.server.setblocking(False)
                self.server.accept()
                whole = False
            self.server.close()
        self.ended = "whole" if whole and not rest else "cut"
def claim(grant, nonce, peer, expected):
    """One grant per nonce, to the peer the OS identified as the wrapper this launcher started, before expiry. A failed claim spends it."""
    fresh = not grant["claims"] and nonce == grant["nonce"] and peer == expected and now() < grant["expires"]
    grant["claims"] += 1 if fresh else 2
    return fresh
def fixed_cutoff(requested, deadline, clock=None):
    """H = min(the cutoff the wrapper sent, now + 10, C − D), fixed once at the first cutoff request."""
    return min(float(requested), (clock or now)() + 10, deadline)
def take_cutoff(current, requested, deadline, clock=None):
    """H once fixed stays; the first request fixes it."""
    return current if current is not None else fixed_cutoff(requested, deadline, clock)
def cleanup_limit(cutoff, exited, deadline):
    """The cleanup limit only: H when fixed, else the observed exit + 10 s, never past C − D. It is never the evidence cutoff."""
    return min(cutoff if cutoff else exited + 10, deadline)
def wrapper_argv(config, channel_name, nonce, deadline, forward):
    """The wrapper's argv. `-HanRun` carries C − D with six decimals: the wrapper's own cleanup cutoff never passes it."""
    return [config["pwsh"], "-NoProfile", "-File", str(HERE / BUILD[1]), "-ChiPacketLoop", "-ParserGrant", f"{channel_name}|{nonce}", "-HanRun", mark(deadline), *forward]
def supervise(config, run_id, key, forward, deadline, guard=(), fixed=None):
    """Effects start here, after the inflight marker, in this order: the publication directory and the run region, each held from the call that made it; the channel; the wrapper; its single claim; and only then the roles, the stage, publication and the final observation. Nothing gets a deadline of its own: every limit below is `deadline`, fixed at admission, or the one cutoff inside it. The evidence it returns names this run, profile and deadline and carries the wrapper's observed exit."""
    store = Path(config["store"]).resolve() / f"packet-loop-{run_id}"  # The parent name under which the stage module recognises a stage issued for a run (WSL2: <store>/packet-loop-<run ID>/stage).
    work, held = store / "work", created(store)
    region = created(work, 0x80081, 3, parent_id=identity(held))  # Held for the whole run, on Windows listed and not shared for delete, so nobody renames or replaces it: the grant names this object's ID, and the wrapper must make its run directory directly under it.
    if WINDOWS and not labelled(region):  # The lowered wrapper may write here and nowhere else.
        raise OSError("the run region could not be labelled for the lowered worker")
    uid, reader = (None, None) if WINDOWS else config["uids"]
    cycle, channel = Lifecycle(store, reader=reader, held=held, worker=dict(region=str(work), region_id=identity(region), checkout=None if WINDOWS else str(HERE.parents[1]), runs_as=uid, guard=[str(path) for path in guard])), Channel(store / "channel", run_id, uid)
    cycle.owned.append(("region", region))  # Closed and judged with the controller's other references.
    grant, entered = dict(nonce=os.urandom(16).hex(), expires=deadline, claims=0), {}
    env = dict(os.environ, TEMP=str(work), TMP=str(work), TMPDIR=str(work))
    argv = wrapper_argv(config, channel.name, grant["nonce"], deadline, forward)
    if WINDOWS:  # The wrapper and everything it starts live in one Job of their own from before the wrapper's first instruction; the final halt of every actor observes that group empty.
        cycle.actors["wrapper"] = wrapper = Actor("wrapper", argv, env=env)
        custodian, peer, principal = "keeper", wrapper.process.pid, str(wrapper.process.pid)
    else:  # The run UID owns its work directory and the lab's isolated checkout copy, which admission proved and the provisioner turns read-only inside the run's namespace. Git therefore needs no trust exception, also in a child that resets its own configuration; the fixture's own settings come from a file the launcher writes.
        (work / ".gitconfig").write_text("[core]\n\tautocrlf = false\n\teol = lf\n\tabbrev = 7\n")
        os.chown(work / ".gitconfig", uid, uid), os.chown(region, uid, uid)  # The region through the held descriptor, not through its name.
        out, custodian = os.dup(1), "namespace"
        cycle.owned.append(("stdout", out))
        cycle.actors[custodian] = wrapper = Actor(custodian, pass_fds=[out])
        entered = cycle.ask(custodian, min(now() + 30, deadline), op="enter", uid=uid, stage=str(store / "stage"), argv=argv, env=dict(env, HOME=str(work), GIT_CONFIG_GLOBAL=str(work / ".gitconfig")), stdout=out)
        peer, principal = (entered.get("pid"), uid), entered.get("principal")
    shown, cutoff, named, count, abandoned, late, gone = None, None, None, 0, False, False, None  # `named`: the cutoff as the wrapper first wrote it; `count`: the requests it has sent.
    # `gone`: when this controller first saw the wrapper ended.
    while (alive := wrapper.process.poll() is None and (WINDOWS or "pid" in entered and "exit" not in wrapper.signs)) or channel.peer and not channel.ended or not channel.lines.empty():  # After the wrapper has gone, on until its channel is read to the end: a request it sent last is still a request.
        gone = gone or (None if alive else now())
        if gone and now() > cleanup_limit(cutoff, gone, deadline):  # Whoever still holds the channel open after the wrapper cannot keep this loop: what was not read to its end by the cleanup limit stays cut.
            break
        if not gone and now() > (cutoff or deadline):  # The wrapper outlived its own cutoff or, having named none, the deadline fixed at admission: stop it (Windows: its whole Job), record the overrun and serve nothing more. Its exit is then not awaited here; the final halt observes it, and this run is never healthy.
            late = True
            (wrapper.job and K.TerminateJobObject(wrapper.job, 1)) if WINDOWS else os.kill(entered["pid"], 9)
            break
        try:
            request = channel.lines.get(timeout=0.01)
        except queue.Empty:
            continue
        op, live = request.get("op"), grant["claims"] == 1 and now() < grant["expires"]
        count += 1
        well = asked_well(request) and in_turn(request, count, {note["event"]: note["reply"] for note in cycle.trace if note.get("role") == custodian}, named) and (request["op"] != "stage" or WINDOWS or request["path"] == str(store / "stage"))
        if well and live and request.get("cutoff") is not None:  # The one cutoff H of stage release, publication and recovery: fixed by the first request that names it, never beyond the 10 s cleanup ceiling or the run deadline C − D whatever the wrapper claims. The only place that sets the lifecycle's cutoff; a later request does not move it.
            named, cutoff = request["cutoff"], take_cutoff(cutoff, request["cutoff"], deadline)
            cycle.cutoff = cutoff
        if not well:  # Not a request in the form of its kind: it is answered, and it stays on record.
            reply = dict(error="unknown or malformed request")
            cycle.note("strange")
        elif op == "hello":
            fresh = claim(grant, request.get("nonce"), channel.peer, peer)
            cycle.note("claim", fresh=fresh)  # Every `hello` leaves its record: the predicate wants exactly one, accepted (G3-CLAIM-1).
            cycle.wrapper_peer = None if WINDOWS else dict(pid=entered.get("pid"), rights=entered.get("rights"), peer=channel.peer)
            if fresh and not cycle.ready(min(now() + 30, deadline)):  # The claim comes first and is bound to the held region; only then do the roles start and answer for their rights. If they are not contained and separated as measured, the grant is spent: no stage, no work, no later request.
                fresh, grant["claims"] = False, 2
            reply = dict(run_id=run_id, expires=grant["expires"], principal=principal, region=identity(region), stage=None if WINDOWS else str(store / "stage")) if fresh else dict(error=f"grant unknown, replayed, expired or claimed by another peer, or the roles are {cycle.outcome}")  # WSL2 names the provisioner's own stage path up front, so a stage that fails half-way is still looked up where it was made.
        elif not live:
            reply = dict(error="no valid grant")
            cycle.note("strange")
        elif op in ("stage", "seal", "release"):  # Stage work under a named cutoff ends by C-3 s, the last start of publication.
            fields = {key: request.get(key) for key in ("path", "parent", "identity", "ledger")}  # `ledger`: the digest of the writer's own record, which the custodian compares with what it finds.
            reply = cycle.ask(custodian, min(now() + 10, (cutoff or deadline) - START), op={"seal": "seal-stage"}.get(op, op), **fields) or dict(error="provisioner did not answer in time")
            if op == "stage" and reply.get("path") != request["path"] or op == "seal" and reply.get("inventory") != request["ledger"]:  # What the custodian answered must match the path or ledger the wrapper asked for.
                cycle.note("strange")
        elif op == "publish" and cutoff and not cycle.publish_started:  # One publication: a release first leaves it open, a second publish is refused.
            payload = bytes.fromhex(request["data"])
            if foreign := payload_run(payload) != run_id:  # The receipt names its run inside the bytes that are sealed; one that names another run, or none, is never published for this one (Y2).
                cycle.note("foreign")
            elif json.loads(payload).get("cleanup") is not True:  # The receipt itself says that its stage was retained or not shown removed. It is still published, as evidence, but this run leaves the profile blocked.
                cycle.note("retained")
            shown = None if foreign else cycle.publish(payload, cutoff)
            reply = shown or dict(error="receipt of another run" if foreign else f"publication {cycle.outcome}")
        else:
            abandoned, reply = op == "abandon", {} if op == "abandon" else dict(error="unknown or repeated request")
            cycle.note("abandon" if abandoned else "strange")  # What the wrapper said last, and whatever it asked that no healthy run asks.
        line = json.dumps(dict(reply, seq=request["seq"] if WHOLE(request.get("seq")) else None)).encode() + b"\n"
        if not bounded(cutoff or deadline, lambda: channel.write(line)) and op != "abandon":  # Nobody took this answer, so nobody acted on it; only after its last word may the wrapper be gone already.
            cycle.note("unheard")
        # A wrapper that stopped reading cannot keep this loop from its own limit.
    if channel.peer and channel.ended != "whole":  # Not read to its end: nobody can say what else was asked.
        cycle.note("cut")
    if fixed is not None:  # The one cutoff H as fixed at the first request, handed to the ledger on its own: `settle` binds the evidence's cutoff to it and never reads H from the evidence.
        fixed["H"] = cutoff
    exited, code = gone or now(), wrapper.process.returncode if WINDOWS else wrapper.signs.get("exit")  # The wrapper's actual exit as this controller observed it, on the one clock: the predicate holds it against C too.
    result = cycle.finish(cleanup_limit(cutoff, exited, deadline), cutoff, exit_at=exited, exit_code=code, run_id=run_id, profile=key, deadline=deadline, wrapper="wrapper" if WINDOWS else custodian)  # Cleanup under H, or without a cutoff request under the 10 s ceiling from the observed exit, never past C − D; the evidence keeps H or None. `wrapper`: the holder whose stop record stands for the wrapper's whole group.
    outcome = "uncontained" if not (wrapper.job and (WINDOWS or "pid" in entered)) else "exit_late" if late or exited > (cutoff or deadline) else result["outcome"]  # A wrapper whose containment was not confirmed never ran: an explicit failure, not an idle run.
    if outcome == "published":  # Announced here and nowhere earlier: after the final observation, by the launcher that made it. The caller consumes the delivered bytes, which the reader role read through its one open while the keeper still held the object.
        print(f"  biên nhận parser: {shown['path']}", flush=True)
        print(f"  {ban_giao_line(run_id, result)}", flush=True)  # From the evidence alone: every reference of this run is closed by now.
    return outcome, 1 if code is None else code, dict(result, outcome=outcome)
RUN_ID = re.compile(r"[0-9a-f]{32}")
def seconds(value, what="C"):
    """A mark handed over on the command line: six decimals on the shared counter."""
    if us(value) is None or not isinstance(value, str):
        raise Refused(f"{what} sai dạng: {value!r}")
    return float(value)
def admission(qualification, C, run_id, fs=None, clock=None):
    """The ledger admission `run` uses, after `qualified` and before any other effect: D from launch.json, the run deadline C − D, then the inflight entry. Each refusal has its own message. Returns (ledger, C, D, inflight)."""
    config, seen, pinned, approved, record, pin_bytes = qualification
    clock = clock or now
    D = config.get("du_tru_giay")  # Read only after `qualified` has returned the configuration.
    if isinstance(D, bool) or not isinstance(D, (int, float)) or not math.isfinite(D) or D <= 0:
        raise Refused(f"thiếu D hay D ≤ 0: du_tru_giay {D!r}")
    if not isinstance(run_id, str) or not RUN_ID.fullmatch(run_id):
        raise Refused(f"run_id sai dạng: {run_id!r}")
    C = seconds(C)
    if C - D <= clock():
        raise Refused(f"C − D ≤ now: C {mark(C)}, D {mark(D)}")
    if C - clock() > config.get("run_seconds", 14460):
        raise Refused(f"C − now > run_seconds: C {mark(C)}")
    key = so_key(seen)
    so = So(fs or NativeFs(approved / f"so-{key}"), key, clock, snapshot=(pin_bytes, pinned))
    return (so, C, D, so.admit(run_id, C, D, so.fs.boot_id())[2])
def settle_run(so, run_id, evidence, code, H=None, digest_E=None):
    """`settling` with its line, or the unhealthy branch: no `settling`, a `suspended`, RC 5. `H`: the cutoff the lifecycle fixed, never taken from the evidence; without one the run is not healthy."""
    try:
        state = so.settle(run_id, evidence, H, digest_E)
    except Exception as exc:
        print(f"  parser profile: tu-choi — {type(exc).__name__}: {exc}; run {run_id}", flush=True)
        return 1
    if state[0] == "settling":
        print(f"  {settling_line(state[1])}", flush=True)
        return 1 if code is None else code
    print(f"  parser profile: khong-khoe — {state[1]}; run {run_id}", flush=True)
    return 5
def run(forward, launch=None, C=None, run_id=None, fs=None, clock=None):
    """Ordinary route: `qualified` first, before anything else and before D is read; a refusal there is the one `backend_unqualified` line and RC 4. Then the ledger admission, one grant, one wrapper, and `settling` or the unhealthy branch."""
    try:
        qualification = qualified(launch)
    except Exception as exc:  # Whatever cannot be proven is a refusal: nothing has been created, granted or started yet.
        print(f"  parser admission: backend_unqualified — {type(exc).__name__}: {exc}", flush=True)
        return 4
    try:
        so, C, D, inflight = admission(qualification, C, run_id, fs, clock)
    except Exception as exc:
        print(f"  parser admission: tu-choi — {type(exc).__name__}: {exc}; run {run_id}", flush=True)
        return 1
    config, approved, pinned = qualification[0], qualification[3], qualification[2]
    print(f"  parser admission: run {run_id}; C {inflight['C']}; D {inflight['D']}; profile {so.key}; approval {pinned}", flush=True)
    outcome, code, evidence, fixed = "unconfirmed", 1, {}, {}
    try:
        outcome, code, evidence = supervise(config, run_id, so.key, forward, C - D, [approved, *(approved / name for name in ("record.json", "digest")), so.fs.path, *([HERE.parents[1]] if WINDOWS else [])], fixed=fixed)  # Guarded against every lowered role, each object on its own: the authority directory, both pin files and the ledger directory, and on Windows the pinned checkout.
    finally:
        final, taken = dict(evidence, outcome=outcome) if evidence else dict(outcome=outcome), None
        with contextlib.suppress(TypeError, ValueError):  # Evidence that cannot be digested is refused inside `settle_run`, where the same serialisation fails again under its own report.
            taken = digest(final)
        rc = settle_run(so, run_id, final, code, fixed.get("H"), taken)  # H as the lifecycle fixed it, apart from the evidence that must name it; the digest of the evidence as finalised here.
    return rc
def ledger(launch=None, fs=None, clock=None):
    """Pin and profile proven again, and the ledger with the qualified snapshot."""
    config, seen, pinned, approved, record, pin_bytes = qualified(launch)
    key = so_key(seen)
    return So(fs or NativeFs(approved / f"so-{key}"), key, clock, snapshot=(pin_bytes, pinned)), pinned
def confirm(C, run_id, launch=None, fs=None, clock=None):
    """`confirm --C --run`: under the lock, `hop_le(confirm)`, then `available` before H."""
    try:
        so, pinned = ledger(launch, fs, clock)
        H, (seq, sha, oid) = so.confirm(run_id, seconds(C))
    except Exception as exc:
        print(f"  parser confirm: tu-choi — {type(exc).__name__}: {exc}; run {run_id}", flush=True)
        return 1
    print(f"  parser confirm: available; run {run_id}; C {mark(float(C))}; H {H}; seq {seq}; sha256 {sha}; profile {so.key}; approval {pinned}", flush=True)
    return 0
def chot(C, run_id, seq, sha, moc, launch=None, fs=None, clock=None):
    """`chot --C --run --seq --sha --moc`: `ben` after the `available` it names, before H, keeping the caller's marks verbatim."""
    try:
        so, pinned = ledger(launch, fs, clock)
        H, (number, digest_ben, oid) = so.chot(run_id, seconds(C), int(seq), sha, moc)
    except Exception as exc:
        print(f"  parser chot: tu-choi — {type(exc).__name__}: {exc}; run {run_id}", flush=True)
        return 1
    print(f"  parser chot: ben; run {run_id}; C {mark(float(C))}; H {H}; seq {number}; sha256 {digest_ben}; id {oid}; moc {digest(moc.encode())}", flush=True)
    return 0
def xac(C, run_id, slip, launch=None, fs=None, clock=None):
    """`xac --C --run --bien-nhan`: `xac` and `xong` under one lock; `muon` when the mark was read back at or after H."""
    try:
        so, pinned = ledger(launch, fs, clock)
        state, H, number, closing, after = so.xac(run_id, seconds(C), json.loads(slip))
    except Late as exc:
        print(f"  parser xac: muon; run {run_id}; C {C}; ly_do {exc}", flush=True)
        return 1
    except Exception as exc:
        print(f"  parser xac: tu-choi — {type(exc).__name__}: {exc}; run {run_id}", flush=True)
        return 1
    if state != "xong":
        print(f"  parser xac: muon; run {run_id}; C {mark(float(C))}; H {H}", flush=True)
        return 1
    print(f"  parser xac: xong; run {run_id}; C {mark(float(C))}; H {H}; seq {number}; muc {number - 1}; xong {closing}; sau_dau {after}", flush=True)
    return 0
def ket(C, run_id, slip, launch=None, fs=None, clock=None):
    """`ket --C --run --bien-nhan-cuoi`, called by W alone."""
    try:
        so, pinned = ledger(launch, fs, clock)
        H, (number, sha, oid) = so.ket(run_id, seconds(C), json.loads(slip))
    except Exception as exc:
        print(f"  parser ket: tu-choi — {type(exc).__name__}: {exc}; run {run_id}", flush=True)
        return 1
    print(f"  parser ket: dat; run {run_id}; C {mark(float(C))}; H {H}; seq {number}; xong {number - 1}", flush=True)
    return 0
def tam_dung(run_id, launch=None, fs=None, clock=None):
    """`tam-dung --run R`: always exit 0; the line says which of the three results it was."""
    try:
        so, pinned = ledger(launch, fs, clock)
        state, detail = so.tam_dung(run_id)
    except Exception as exc:
        state, detail = "da-chan", f"{type(exc).__name__}: {exc}"
    line = {"da-chan": f"parser tam-dung: da-chan; run {run_id}; ly_do {detail}", "khong-them": f"parser tam-dung: khong-them; run {run_id}", "suspended": f"parser tam-dung: suspended; run {run_id}; seq {detail}"}[state]
    print(f"  {line}", flush=True)
    return 0
def cap(mode, candidate=None, launch=None, fs=None, observe=None):
    """`cap --do` | `cap --ban <candidate record>`, by the operator. Neither reads H, C or D."""
    try:
        launch = Path(launch or lab())
        config = json.loads(guarded(launch))
        seen = (observe or profile)(config, None)
        key = so_key(seen)
        so = So(fs or NativeFs(approved_dir(config, launch) / f"so-{key}"), key)
        if mode == "--do":
            print(canon(so.cap_do()).decode(), flush=True)
            return 0
        branch, first, second = so.cap_ban(Path(candidate).read_bytes(), seen)
    except Exception as exc:
        print(f"  parser cap: {exc}", flush=True)
        return 1
    print(f"  parser cap: {branch}; operator {first}; xac {second}", flush=True)
    return 0
ACK = {"publisher.ack": -1}  # A withheld acknowledgment puts the revocation decision exactly at C-1 s, where the 750 ms window binds.
CASES = {  # name: (fixture knobs, expected outcome, holds that only the forced stop may end; None is unchecked). Seconds; -1 holds until stopped.
    "timely": ({}, "published", []),
    "held-publisher.ready": (dict(holds={"publisher.ready": -1}), "not_ready", ["publisher.ready"]),  # Startup; then stage, publish, acknowledgment, verifier.
    **{f"held-{point}": (dict(holds={point: -1}), "unconfirmed" if point == "keeper.seal" else "recovered", [point]) for point in ("keeper.seal", "publisher.install", "publisher.ack", "verifier.verify")},  # A keeper held to its stop never answers its close, here and in `held-keeper.close`: nothing was installed or it was revoked, but the missing close keeps the profile blocked.
    "self-release": (dict(holds={"verifier.verify": 0.2}), "published", []),  # Control: a hold that ends by itself proves no revocation.
    **{f"mocked-{fake}": (dict(tamper=fake), "recovered", []) for fake in ("id", "digest", "partial", "lost", "late")},  # Other ID, other digest, partial record, lost and late confirmation.
    "exhausted-after-seal": (dict(lead=3.2, holds={"recovery.adopt": 0.3}), "recovered", None),  # Sealed in time, but the handoff outlives C-3 s: no permit.
    "preclaimed": (dict(preclaim=True), "refused", []),
    "mocked-uncontained": (dict(uncontained=True), "uncontained", []),  # Containment of the actors not confirmed: no role is asked anything, and `run` suspends.
    **{f"held-{point}": (dict(tamper="id", holds={point: -1}), "recovered" if point == "recovery.revoke" else "unconfirmed", [point]) for point in ("recovery.revoke", "keeper.close", "observer.absent")},  # Disposition, final close, lookup.
    "quiesce-450": (dict(holds=ACK, quiesce={"publisher": 0.45}), "recovered", ["publisher.ack"]),  # Each delay alone fits the 750 ms window...
    "close-350": (dict(holds=ACK, quiesce={"keeper": 0.35}), "recovered", ["publisher.ack"]),
    "compound-800": (dict(holds=ACK, quiesce={"publisher": 0.45, "keeper": 0.35}), "unconfirmed", ["publisher.ack"]),  # ...together they do not: red, and `run` suspends.
    "compound-in-window": (dict(holds={**ACK, "keeper.close": 0.1, "observer.absent": 0.1}, quiesce={"publisher": 0.15}), "recovered", ["publisher.ack"]),
    "compound-late": (dict(holds={**ACK, "keeper.close": 0.15, "observer.absent": 0.4}, quiesce={"publisher": 0.3}), "unconfirmed", None),
}
def fixture(directory, payload=b'{"fixture": true}\n', lead=4.0, preclaim=False, cutoff=None, **knobs):
    """One lifecycle on a synthetic directory. It measures; it can never admit, pin or unblock anything for `run`. A caller's `cutoff` is the one C of everything here, readiness and the last close included; without one, C is fixed once, when the roles have answered, and never moved."""
    (directory := Path(directory)).mkdir(parents=True, exist_ok=True)
    if preclaim:
        (directory / FINAL).write_bytes(b"prior")
    zone = created(f"{directory}-work", 0x80081, 3) if WINDOWS and cutoff is None else None  # The native matrix on Windows: a region of its own, labelled like the run region, for the worker probe. (WSL2 separates by UID, which only the lab's `run` has.)
    applied = labelled(zone) if zone else None  # Not applied (False): the probe cannot write there, and the case is not ready. The result carries the OS's answer as `zone`, so a setup that failed is told apart from a role that failed.
    if zone:
        knobs.setdefault("worker", dict(region=f"{directory}-work"))
    cycle = Lifecycle(directory, **knobs)
    if zone is None and (path := (knobs.get("worker") or {}).get("region")):
        with contextlib.suppress(OSError):
            zone = opened(path, 0x80, 7) if WINDOWS else os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    cycle.owned += [("region", zone)] if zone is not None else []
    fine = cycle.ready(cutoff or now() + 5)
    cutoff = cycle.cutoff = cutoff or now() + (lead if fine else 5)  # The fixture's own first cutoff request: the one place its lifecycle's cutoff is set.
    shown = cycle.publish(payload, cutoff) if fine else None
    result = cycle.finish(cutoff, cutoff)  # What publication confirmed on the way is shown only when the final outcome is that publication.
    return dict(result, kind="fixture", shown=shown if result["outcome"] == "published" else None, zone=applied, mocked=sorted({"tamper", "quiesce", "uncontained", "stray"} & set(knobs)))
def premise(knobs, expected, result):
    """The phase in which a matrix case lost its own precondition, or None when its measurement stands. A case concludes about confirmation, revocation or the 750 ms window only on a run that itself shows what the case is about: the seal answered inside C-3 s with identity and digest (unless the case holds the seal itself or expects no lifecycle at all); the single permit (unless the case exhausts the window before it); and every hold it keeps until stopped, found held by the witness when the forced stop began and free once that actor was gone. Without these the outcome label says nothing about time, whatever it reads: the case is red under the phase named here, its timing is not counted, and nothing is retried, extended or re-timed to make up for it."""
    holds = knobs.get("holds") or {}
    staged = expected in ("published", "recovered", "unconfirmed") and "keeper.seal" not in holds
    if staged and len(result["sealed"]) != 2:
        spent = [reply["ms"] for reply in (result.get("late") or {}).get("keeper", ()) if reply.get("ms")]  # A seal the keeper did complete, whose answer reached the controller only after C-3 s, is named as that, with the keeper's own step times: the object was made and flushed, but not in time to count. It stays this case's lost precondition.
        return f"seal, answered only after C-3 s; the keeper's own steps took {spent[0]} ms" if spent else "seal"
    if staged and "lead" not in knobs and not any(note["event"] == "permit" for note in result["trace"]):
        return "handoff"
    if not any(wait == -1 and point not in result["held"] for point, wait in holds.items()):
        return None
    blind = [note.get("n") for note in result["trace"] if (note.get("event"), note.get("reply", 0)) == ("holding", None)]  # A hold the witness was asked about and gave no answer for in time is named as that, with whatever it answered later: that answer was made at another moment and proves nothing about this one. It stays this case's lost precondition.
    return f"hold, the witness gave no answer in time at observations {blind}; what it answered late: {(result.get('late') or {}).get('witness')}" if blind else "hold"
def unfinished(result):
    """For whoever reads a red case; it decides nothing and stands for no record. The first step, from the first forced stop on, that the controller's own records show unfinished: a request that got no answer inside its limit or an error for one, a stop that did not see its group gone, or a reference of the keeper or the launcher not shown closed. A case that kept its precondition and still ran out of its window is thereby read under the phase that overran (observation, disposition, final close, lookup or release), not as a slow quiesce."""
    begun, stopped = False, set()
    for note in result["trace"]:
        begun, reply = begun or note.get("event") in ("holding", "stopped"), note.get("reply")
        if begun and note.get("role") not in stopped and ("reply" in note and reply is None or "error" in (reply or {}) or (reply or {}).get("gone") is False or not all(mark is True for mark in (*note.get("closed", ()), *(reply or {}).get("closed", ())))):
            return f"{note['event']} ({note.get('role')}), observation {note.get('n')}"
        stopped |= {note.get("role")} if note.get("event") == "stopped" else set()  # A role already stopped answers nothing more: the later close asked of it is no step of its own.
def qualify(directory, once=False, tamper=None, cutoff=None, case=None):
    """`qualify-fixture`: raw per-case logs on synthetic resources. Evidence for an auditor, never a pin and never an admission."""
    if once:  # One lifecycle on the given directory with the payload from stdin, under the caller's own cutoff on the shared counter when it names one: the wrapper fixture's publication adapter. `case` takes the knobs of one matrix case, holds included, into that same cutoff, and the result says in which phase that case lost its precondition, if it did.
        knobs = CASES[case][0] if case else dict(tamper=tamper) if tamper else {}
        result = fixture(directory, sys.stdin.buffer.read(), cutoff=cutoff and float(cutoff), **knobs)
        expected, fault = CASES[case][1] if case else "published", premise(knobs, CASES[case][1], result) if case else None
        print(json.dumps(dict(result, fault=fault, unfinished=unfinished(result))))
        return 0 if result["outcome"] == expected and not fault else 1  # Never a pass on the way there: the final outcome is the one this call was made for, or the caller sees a failure.
    red = []
    for name, (knobs, expected, held) in CASES.items():
        result = fixture(Path(directory) / name, **knobs)
        fault = premise(knobs, expected, result)  # Root phase first: a case without its precondition is red even when its label happens to match.
        red += [name] if fault or result["outcome"] != expected or held not in (None, result["held"]) else []
        print(json.dumps(dict(result, case=name, expected=expected, expected_held=held, fault=fault, unfinished=unfinished(result))), flush=True)
        if name in red:  # One readable line per red case, after its raw log and never instead of it: what was expected, what was observed, the phase in which the case lost its precondition, and the first step the records show unfinished once the stops had begun.
            print(f"  red {name}: outcome {result['outcome']}, expected {expected}; held {result['held']}, expected {held}; precondition lost in phase: {fault}; first unfinished step: {unfinished(result)}", flush=True)
    print(json.dumps(dict(kind="fixture", platform=platform.platform(), build={name: digest(path.read_bytes()) for name in BUILD if (path := HERE / name).is_file()}, red=red)))
    return 1 if red else 0
COMMANDS = {  # Options each ledger command takes, all required. Anything else on the line is a strange argument: RC 2.
    "confirm": ("--C", "--run"), "chot": ("--C", "--run", "--seq", "--sha", "--moc"), "xac": ("--C", "--run", "--bien-nhan"),
    "ket": ("--C", "--run", "--bien-nhan-cuoi"), "tam-dung": ("--run",),
}
def options(rest, known):
    """Leading `--name value` pairs. None when a name is not known or lacks its value: `--D` among them is a strange argument."""
    values, index = {}, 0
    while index < len(rest) and rest[index].startswith("--"):
        if rest[index] not in known or index + 1 >= len(rest) or rest[index] in values:
            return None, rest
        values[rest[index]] = rest[index + 1]
        index += 2
    return values, list(rest[index:])
def main(command="", *rest):
    """run --C <C> --run <run> [wrapper arguments] | confirm | chot | xac | ket | tam-dung | cap --do | cap --ban <record> | qualify-fixture <new directory>. No argument, variable or record can move the pin or the grant; D comes from launch.json only."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    target = rest[0] if rest else ""
    if command == "qualify-fixture":
        tail = rest[1:]
        return qualify(target, "--once" in tail, *(dict(zip(tail, tail[1:])).get(option) for option in ("--tamper", "--cutoff", "--case")))
    if command == "actor":
        return actor(target)
    if command == "run":
        values, forward = options(rest, ("--C", "--run"))
        if values is None or "--D" in forward:
            print(f"  parser admission: doi-so-la — {list(rest)}", flush=True)
            return 2
        return run(forward, C=values.get("--C"), run_id=values.get("--run"))
    if command == "cap":
        return cap(target, rest[1] if len(rest) > 1 else None) if target in ("--do", "--ban") and len(rest) == (2 if target == "--ban" else 1) else 2
    if command in COMMANDS:
        values, extra = options(rest, COMMANDS[command])
        if values is None or extra or set(values) != set(COMMANDS[command]):
            return 2
        get = lambda name: values[name]
        if command == "confirm":
            return confirm(get("--C"), get("--run"))
        if command == "chot":
            return chot(get("--C"), get("--run"), get("--seq"), get("--sha"), get("--moc"))
        if command == "xac":
            return xac(get("--C"), get("--run"), get("--bien-nhan"))
        if command == "ket":
            return ket(get("--C"), get("--run"), get("--bien-nhan-cuoi"))
        return tam_dung(get("--run"))
    return 2

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
