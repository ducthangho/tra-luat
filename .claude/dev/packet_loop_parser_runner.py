"""Parser runner: admit one qualified lab profile, grant the wrapper its run region and supervise receipt publication.

`run` takes its pin and health registry only from the administrator-protected lab location fixed below and proves the OS
grant again on every invocation. `qualify-fixture` drives the same lifecycle on synthetic operator-supplied resources and
prints raw per-case logs for an auditor; nothing it writes is ever read by `run`. `confirm` is the caller's step after it has seen the launcher exit: until then a healthy verdict is provisional and admits nothing. The caller consumes the delivered bytes and never opens the announced name again: nothing protects that name once the launcher has let go.
Lab layout (operator-placed, administrator-only): launch.json {"lab" (Windows), "store", "uids": [run, reader] (WSL2), "pwsh", "artifacts" (the preloaded pinned parser artifacts, read by the t37 harness only)}; in `approved` beside it (Windows:
<lab>/wp1663-approved) record.json {"kind": "approved", "receipts", "not_after", "profile", "incident"}, digest (its owner-confirmed SHA-256) and state.json. A blocked registry records the blocking run ID as "incident": a later approval is admitted only when it cites that marker and the operator-restored registry still carries it. A refusal prints the observed values.
"""
import contextlib
import ctypes
import hashlib
import json
import os
import platform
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
                                   ("GetFileInformationByHandleEx", B, H, ctypes.c_int, ctypes.c_void_p, D), ("SetFileInformationByHandle", B, H, ctypes.c_int, ctypes.c_void_p, D)):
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
def opened(path, access, share, mode=3, flags=0x02200000):
    """Windows handle on the object at a name itself, directories included, without following a reparse point."""
    handle = K.CreateFileW(str(path), access, share, None, mode, flags, None)
    return ok(handle not in (None, H(-1).value)) and handle
def shut(handle):
    """Close one reference. True only when the OS itself says that it closed."""
    return bool(K.CloseHandle(handle)) if WINDOWS else os.close(handle) is None
def bounded(limit, step):
    """Run one OS call that may stall off the calling thread and wait for it no longer than `limit`. True only when it has completed by then: a call that was merely started in time, or failed, is no completion."""
    done = []
    def run():
        with contextlib.suppress(OSError, ValueError):
            done.append((step(),))
    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(max(0.0, limit - now()))
    return bool(done)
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
def created(path, access=0x80, share=7):
    """A new plain directory, held from its creation: the publication directory, the run region and every stage are made here and nowhere else. Windows gets the reference from the creating call itself, so no name is opened a second time to learn what was made. POSIX has no such call: the parent is held first and must be this principal's alone to write, the directory is made and then opened through that held parent, and so nothing else can put another object at the name in between. What cannot be shown is refused before anything is issued; whatever a failed attempt made stays where it is, for controlled recovery."""
    if WINDOWS:
        handle = opened(path, access, share, 1, 0x03200010)  # CREATE_NEW of a directory: FILE_ATTRIBUTE_DIRECTORY with backup and POSIX semantics. An existing name fails the call.
    else:
        parent = os.open(os.path.dirname(path), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            owner = os.fstat(parent)
            if owner.st_uid != os.geteuid() or owner.st_mode & 0o022:
                raise OSError("exclusive creation cannot be shown: the held parent is not this principal's alone to write")
            os.mkdir(os.path.basename(path), 0o755, dir_fd=parent)
            handle = os.open(os.path.basename(path), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        finally:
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
    api.GetTokenInformation(token, kind, None, 0, ctypes.byref(size))
    data = ctypes.create_string_buffer(size.value)
    ok(api.GetTokenInformation(token, kind, data, size, ctypes.byref(size)))
    ok(api.ConvertSidToStringSidW(ctypes.c_void_p.from_buffer(data), ctypes.byref(text)))
    return text.value
def lower(process, level=LOW):
    """Drop a Windows process token to a lower integrity level. The controller does it to every lowered role while that is still suspended: the OS then denies the role every write-up from its first instruction. A reader is dropped once more, to Untrusted, once it has loaded. False when the OS did not apply it."""
    api, token, sid = ctypes.WinDLL("advapi32", use_last_error=True), H(), ctypes.c_void_p()
    label = api.ConvertStringSidToSidW(level, ctypes.byref(sid)) and struct.pack("PLL", sid.value, 0x20, 0)  # TOKEN_MANDATORY_LABEL: the SID with SE_GROUP_INTEGRITY.
    return bool(label and api.OpenProcessToken(H(process), 0x88, ctypes.byref(token)) and api.SetTokenInformation(token, 25, label, len(label)))  # TOKEN_ADJUST_DEFAULT | TOKEN_QUERY
def labelled(handle, level=LOW):
    """Give a directory this launcher created and holds (with WRITE_OWNER) a low mandatory label, inherited by everything made below it: the one place a role of that level may write (the run region: Low, the worker and not the readers). Set on the held handle itself by the kernel's own call, which needs no right but WRITE_OWNER, reads nothing back and opens no name. False when the OS did not apply it; no other object's rights are touched."""
    api, descriptor = ctypes.WinDLL("advapi32", use_last_error=True), ctypes.c_void_p()
    parsed = api.ConvertStringSecurityDescriptorToSecurityDescriptorW(f"S:(ML;OICI;NW;;;{level})", 1, ctypes.byref(descriptor), None)
    return bool(parsed and api.SetKernelObjectSecurity(H(handle), 0x10, descriptor))  # LABEL_SECURITY_INFORMATION, with the label ACE of the parsed descriptor.
def proven(handle, expected, what):
    """Custody continues only on the object itself: an open handle must be the object that was issued, sealed or held."""
    if identity(handle) != expected:
        raise OSError(what)
    return handle
def dispose(handle):
    """Delete the object behind a Windows handle that has delete access, by handle and never by name, then close it. On POSIX the caller has already unlinked the names that were this object."""
    if WINDOWS and not K.SetFileInformationByHandle(handle, 21, struct.pack("<L", 3), 4):  # FileDispositionInfoEx: delete with POSIX semantics. Else the classic disposition.
        ok(K.SetFileInformationByHandle(handle, 4, b"\1", 1))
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
        shut(held)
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
def qualified(launch=None):
    """Everything that must hold before any effect, short of the profile lock. Only fixtures pass `launch`; `run` uses the fixed place."""
    launch = launch or lab()
    config = json.loads(guarded(launch))
    approved = Path(config["lab"]) / "wp1663-approved" if WINDOWS else launch.parent / "approved"
    record, pinned = guarded(approved / "record.json"), guarded(approved / "digest").decode("ascii").strip()
    if digest(record) != pinned:
        raise Refused("approved record differs from the owner-confirmed digest")
    record, seen, uids = json.loads(record), profile(config, pinned), config.get("uids") or []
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
    return config, seen, pinned, approved, record.get("incident")
class Arbiter:
    """The one serializer of `run` for a profile, under one exclusive lock from the state check to the final write. No path through `run` or `qualify-fixture` turns an inflight or suspended registry back to available, and the incident marker a blocked registry carries is this run's ID: only an approval that cites the recorded marker matches a restored registry."""
    def __init__(self, path, key, pinned, incident=None):
        self.key, self.pinned, self.incident, self.run_id = key, pinned, incident, os.urandom(16).hex()
        try:
            guarded(Path(path))  # The registry is an authority object like the pin: its parent and itself must be administrator-only before it is opened.
            self.file = open(path, "r+b", buffering=0)
            if WINDOWS:
                self.file.seek(1 << 30)
                msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise Refused(f"health registry unavailable or held by another run: {exc}") from exc
    def write(self, **state):
        data = json.dumps(dict(dict(profile=self.key, approval=self.pinned, incident=self.incident), **state)).encode()
        self.file.seek(0)
        self.file.write(data.ljust(os.fstat(self.file.fileno()).st_size))  # Padded over the old record: nothing is truncated under the lock.
        os.fsync(self.file.fileno())
    def admit(self, deadline):
        """Durable inflight marker before any effectful permit, carrying the run's one record: run ID, profile and the absolute `deadline` on the OS counter that no grant, cutoff or observation of this run may pass. Anything but a readable `available` under this profile, this approval and the incident marker that approval cites refuses."""
        self.deadline = deadline
        self.file.seek(0)
        try:
            state = json.loads(self.file.read())
            seen = state.get("profile"), state.get("approval"), state.get("state"), state.get("incident")
        except (ValueError, AttributeError):
            seen = None, None, "unreadable", None
        if seen != (self.key, self.pinned, "available", self.incident):
            self.file.close()
            raise Refused(f"profile is {seen[2]}, or its registry names another profile, approval or incident marker (registry: {seen[3]}, approved record: {self.incident}); this runner's key is {self.key}")
        self.write(state="inflight", run_id=self.run_id, incident=self.run_id, deadline=deadline)
    def settle(self, evidence):
        """Health follows the records, never a label: a run settles only when the evidence names this very run, profile and admission deadline, carries the wrapper's observed exit, and satisfies the one terminal predicate with the outcome it claims. Even then the launcher writes no more than the provisional `settling`, still under the run's own incident marker: it admits nothing until `confirm`. Anything missing, foreign, duplicated, late or unverified suspends, and is stored for comparison. Written off the decision thread: if it stalls or fails, the inflight marker on disk keeps refusing. The run's one cutoff binds here too: the evidence must name the wrapper among the holders it saw stopped, a decision at or after C is never healthy, and the write is awaited no longer than C."""
        left = (evidence.get("cutoff") or 0.0) - now()
        bound = (evidence.get("run_id"), evidence.get("profile"), evidence.get("deadline")) == (self.run_id, self.key, self.deadline) and isinstance(evidence.get("exit_at"), float) and evidence.get("wrapper") in (evidence.get("holders") or ()) and left > 0
        state = "settling" if bound and evidence.get("outcome") in HEALTHY and judge(evidence) == evidence["outcome"] else "suspended"
        return state if bounded(now() + left, lambda: self.write(state=state, run_id=self.run_id, evidence=evidence, incident=self.run_id)) else "inflight"
    def confirm(self, run_id):
        """The observer outside the launcher's process. Holding this lock is the OS's own word that the launcher, which held it from admission to its last write, is gone; only then, only for the provisional record of that very run under this profile and approval, and only before that run's cutoff on the same counter, does the profile return to available under the marker its approval cites. The confirmation is itself an effect and counts only once it has completed: a blocked `confirming` record must be durable before C, then `available` carries the time at which that was seen, and C is read once more after that last write and its flush have returned. A write that failed, or came back at or after C, is replaced by a suspension under this run's own marker. In every other case nothing is written: the record stays blocked until requalification."""
        self.file.seek(0)
        due = fine = False
        with contextlib.suppress(ValueError, AttributeError, KeyError, TypeError):
            state = json.loads(self.file.read())
            seen, cutoff = (state.get("profile"), state.get("approval"), state.get("state"), state.get("run_id")), state["evidence"]["cutoff"]
            due = seen == (self.key, self.pinned, "settling", run_id) and now() < cutoff
        if due:
            try:
                self.write(state="confirming", run_id=run_id, incident=run_id, evidence=state["evidence"])
                if (seen_at := now()) < cutoff:
                    self.write(state="available", run_id=run_id, confirmed=round(seen_at, 4))
                    fine = now() < cutoff
            finally:
                if not fine:
                    self.write(state="suspended", run_id=run_id, incident=run_id, evidence=state["evidence"])
        return fine
class Actor:
    """One supervised process per file-touching role (on Windows also the wrapper), owned with all its descendants before it can act: POSIX starts it in its own session and process group; Windows starts it suspended, confirms it inside its own kill-on-close Job, lowers every role in LOWERED (the wrapper included: it never runs with the launcher's rights over pin, registry or checkout) to Low integrity and only then resumes it. `job` is None when that was not confirmed: on Windows the process then never ran. The controller exchanges bounded messages with it and may stop it at any time."""
    def __init__(self, role, argv=None, **options):
        self.role, self.replies, self.late, self.seq, self.signs, self.kin, inside = role, queue.Queue(), [], 0, {}, [], WINDOWS and B()
        pipes, start = {} if argv else dict(stdin=subprocess.PIPE, stdout=subprocess.PIPE), dict(creationflags=4) if WINDOWS else dict(start_new_session=True)  # Windows: CREATE_SUSPENDED.
        self.process = process = subprocess.Popen(argv or [sys.executable, "-I", "-B", str(SELF), "actor", role], **pipes, **start, **options)
        self.job, handle = (K.CreateJobObjectW(None, None), int(process._handle)) if WINDOWS else (os.getpgid(process.pid) == process.pid or None, None)
        fine = not WINDOWS or (self.job and K.SetInformationJobObject(self.job, 9, struct.pack("<16xL124x", 0x2000), 144) and K.AssignProcessToJobObject(self.job, handle) and K.IsProcessInJob(handle, self.job, ctypes.byref(inside)) and inside.value and (role not in LOWERED or lower(handle)))  # JOBOBJECT_EXTENDED_LIMIT_INFORMATION carrying KILL_ON_JOB_CLOSE, no breakaway, then membership as the OS reports it.
        self.job = self.job if fine and not (WINDOWS and ctypes.WinDLL("ntdll").NtResumeProcess(H(handle))) else process.kill()  # Windows, unconfirmed or not resumed: stopped while still suspended, and no job.
        threading.Thread(target=self.pump, daemon=True).start()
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
            with contextlib.suppress(OSError, TypeError):
                return pid if os.getpgid(pid) == self.process.pid else None
            return None
        inside, handle = B(), K.OpenProcess(0x1400, False, pid) if self.job and isinstance(pid, int) else None  # PROCESS_QUERY_INFORMATION | PROCESS_QUERY_LIMITED_INFORMATION: enough to ask for Job membership and for the token's label, and for nothing else.
        if handle and not (K.IsProcessInJob(handle, self.job, ctypes.byref(inside)) and inside.value):
            handle = shut(handle) and None
        return handle or None
    def pump(self):
        for line in self.process.stdout or ():  # The wrapper keeps the launcher's own output and sends nothing here.
            reply = json.loads(line)  # Without "seq" it is unsolicited: the wrapper's exit code from the namespace agent, or one occurrence of a fixture hold entered ("mark:<point>#<request>") or self-ended ("done:"). The controller keeps the time at which it received a hold signal itself, outside the held actor.
            self.replies.put(reply) if "seq" in reply else self.signs.update(reply if "exit" in reply else dict.fromkeys(reply, now()))
    def ask(self, limit, **message):
        """Send one request and wait for its own reply until `limit`, which bounds the sending too: an actor that stopped reading its pipe cannot hold the controller. Older replies are kept as late evidence and never used."""
        if self.process.poll() is not None or now() >= limit:
            return None
        self.seq += 1
        line = json.dumps(dict(message, seq=self.seq)).encode() + b"\n"
        if not bounded(limit, lambda: (self.process.stdin.write(line), self.process.stdin.flush())):
            return None
        while (left := limit - now()) > 0:
            try:
                reply = self.replies.get(timeout=left)
            except queue.Empty:
                break
            if reply.get("seq") == self.seq:
                return reply
            self.late.append(reply)
        return None
def hold(request, point):
    """Fixture-only pause. For as long as this one occurrence lasts the actor keeps a gate of its own, a file nobody else can open (Windows) or lock (POSIX): the OS frees it when the hold ends or the process dies, so the witness role observes entry, persistence and release without asking the held actor. The actor's own signals to the controller stay a raw log, never the evidence. Two requests held at the same point never share a gate."""
    wait, sign = (request.get("holds") or {}).get(point), f"{point}#{request.get('seq')}"
    if wait is not None:
        until, mark = now() + wait if wait >= 0 else float("inf"), os.path.join(request["marks"], sign)
        gate = opened(mark, 0x40000000, 0, 2, 0x80) if WINDOWS else os.open(mark, os.O_CREAT | os.O_RDWR, 0o644)  # Windows: created for writing and shared with nobody.
        if not WINDOWS:
            fcntl.flock(gate, fcntl.LOCK_EX)
        emit({"mark:" + sign: now()})
        while now() < until:
            time.sleep(0.005)
        shut(gate)
        emit({"done:" + sign: now()})
def folder(state, request):
    """Hold the publication directory once per actor and prove that it is the provisioned object. POSIX names inside it are then resolved through that held descriptor, never through the path again."""
    if "dir" not in state:
        state["dir"] = proven(request.get("fd") or (opened(request["dir"], 0x81, 3) if WINDOWS else os.open(request["dir"], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)), request["dir_id"], "publication directory is not the provisioned object")
    return Path(request["dir"] if WINDOWS else f"/proc/self/fd/{state['dir']}")
def cells(role, request):
    """The negative cells of one lowered role, each asked for every write right: the publication directory, every guarded authority object (the pin files, the registry file and their directory; on Windows the pinned checkout) and, for a reader, also what only the worker may have rights on: the run region and, on WSL2, the checkout copy its identity owns."""
    return [request["dir"], *(request.get("guard") or ()), *(filter(None, (request.get("region"), request.get("checkout"))) if role in READERS else ())]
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
            marks.append(now())  # Created exclusively.
            stream.write(bytes.fromhex(request["data"]))
            marks.append(now())  # Written.
            os.fsync(stream.fileno())
            marks.append(now())  # Flushed: the OS has answered for the device.
            made = identity(msvcrt.get_osfhandle(stream.fileno()) if WINDOWS else stream.fileno())
        state["kept"] = proven(opened(base / TMP, 0x80010000, 1) if WINDOWS else os.open(base / TMP, os.O_RDONLY | os.O_NOFOLLOW), made, "the sealed object changed before the keeper held it")
        marks.append(now())  # Identified, closed for writing, opened again for read and delete, and proven to be the same object.
        return dict(id=made, sha256=digest(content(state["kept"])), ms=[round((after - before) * 1000) for before, after in zip(marks, [*marks[1:], now()])])  # `ms`: what this role itself spent on each step, in milliseconds: directory proof and name lookup, exclusive creation, write, flush, the change from writer to holder, and the hash. A raw observation for whoever reads a seal that missed C-3 s (it arrives with the late reply): it says where the time went, and it decides nothing.
    if op == "give":  # A copy for another role while the original stays here. POSIX roles find the object again by identity under the held directory.
        copy = ctypes.c_void_p()
        if WINDOWS:
            target = ok(K.OpenProcess(0x40, False, request["pid"]))  # PROCESS_DUP_HANDLE
            ok(K.DuplicateHandle(K.GetCurrentProcess(), state["kept"], target, ctypes.byref(copy), 0, False, 2))
            shut(target)
        return dict(handle=copy.value, to=request["pid"])  # `to`: the process this copy was made in, as the keeper was told.
    if op in ("adopt", "held"):  # Acknowledge with the identity seen on what was actually received or is still kept, never with the value that was announced, and with the process that holds it: a copy made in any other process is not in this one's table.
        state["kept"] = state["kept"] if op == "held" else request["handle"] if WINDOWS else os.open(folder(state, request) / TMP, os.O_RDONLY | os.O_NOFOLLOW)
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
        handle = opened(request["path"], 0x80000000, 7) if WINDOWS else os.open(request["path"], os.O_RDONLY | os.O_NOFOLLOW)
        seen = dict(id=identity(handle), sha256=digest(data := content(handle)), **(dict(hex=data.hex()) if request.get("whole") else {}))
        hold(request, f"{role}.verify")
        shut(handle)
        fake = dict(id=dict(id="00"), digest=dict(sha256="00"), partial=dict(sha256=None))  # Mocked observations of the fixture.
        return {**seen, **fake.get(request.get("tamper"), {})}
    if op == "revoke":  # Through the kept object only: Windows disposes by handle, POSIX unlinks the names that still are that object, under the held directory.
        for name in () if WINDOWS else (TMP, FINAL):
            with contextlib.suppress(FileNotFoundError):
                if os.stat(folder(state, request) / name, follow_symlinks=False).st_ino == os.fstat(state["kept"]).st_ino:
                    os.unlink(folder(state, request) / name)
        return dict(revoked=True, id=(identity(state["kept"]), dispose(state.pop("kept")))[0])  # Affirmed with the identity of the object this role actually held and disposed.
    if op == "close":  # The final handle close: the OS's own answer for each reference this role still held, an empty list when it held none. One that raises is an error reply, never a close.
        return dict(closed=[shut(handle) for handle in filter(None, [state.pop(key, None) for key in ("kept", "dir", "stage")] + list(state.pop("members", {}).values()))])
    if op == "absent":  # Only a definite lookup miss is absence. Access, sharing and pending-delete errors stay inconclusive.
        try:
            return dict(path=request["path"], absent=not os.stat(request["path"], follow_symlinks=False))
        except OSError as exc:
            return dict(path=request["path"], absent=True if isinstance(exc, FileNotFoundError) else None, note=str(exc))
    if op == "stage":  # Windows custody: the keeper creates the stage inside the proven run directory and holds the created object from that very call. No name is opened a second time to learn what was made, so nothing can be swapped in between creation and the identity it issues. The grant is the launcher's: `region` and `region_id` name the object the launcher itself created and holds, and the peer's path only says which run directory inside it to look at.
        run = os.path.join(request["region"], os.path.basename(os.path.dirname(request["path"])))
        parents = [opened(path, 0x81, 3) for path in (request["region"], run)]  # Listed and not shared for delete: neither can be renamed or replaced while the stage is made, so the run directory proven here is a child of the granted region itself.
        try:
            if [identity(parent) for parent in parents] != [request["region_id"], request["parent"]] or not plain(parents[1]) or not re.fullmatch("packet-loop-[a-f0-9]{32}", os.path.basename(run)):  # A plain child by its own name: no link, and no way back out of the region.
                raise OSError("stage parent is not a run directory of the granted region")
            state["root"] = os.path.join(run, "stage")
            state["stage"] = created(state["root"])
        finally:
            for parent in parents:
                shut(parent)
        return dict(path=state["root"], identity=identity(state["stage"]))
    if op == "release" and "pin" not in state:  # From here the keeper itself holds the root against rename and delete, with the right to dispose it last; the wrapper has traded its own pin away.
        state["pin"] = state["stage"] = (opened(state["root"], 0x10081, 3), shut(state["stage"]))[0]
    proven(state["stage"], request["identity"], "stage is not the issued object")
    held = state.setdefault("members", {})
    reply = accounted(state, request, inventory(state["root"], None, held), state["stage"])
    if reply:  # A refusal keeps the stage and everything in it as they are, strangers included; a seal answers typed.
        return reply
    for path in reversed(list(held)):  # Children first. A deny-delete handle must close before a delete handle can open, so each name is reopened and disposed only while it still is the object that was held.
        was = (identity(held[path]), shut(held.pop(path)))[0]
        dispose(proven(opened(os.path.join(state["root"], path), 0x10080, 7), was, f"stage member changed between custody and disposal: {path}"))
    dispose(state.pop("stage"))  # The emptied root goes last, through the handle that has held it since this release began.
    return dict(custody="gone", inventory=state.get("sealed"))  # The same digest the seal answered with (none when no seal preceded): the wrapper ties what was removed to what both parser starts were given.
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
        spaces, uid = os.open("/proc/self/ns", os.O_RDONLY | os.O_DIRECTORY), request["uid"]  # Stays readable after the child remounts /proc.
        state.update(uid=uid, stage=request["stage"])
        report, told = os.pipe2(os.O_CLOEXEC)
        pid = os.fork()
        if not pid:
            try:  # PID 1 of the new namespace: its own /proc, the launcher's stdout, then the controller UID for good. The run identity is measured here, by itself and in the namespaces it will work in: it may write the run region; the checkout's whole filesystem shows read-only to it; and it may write neither the checkout nor any guarded authority object. Only then does it become the wrapper.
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
        os.close(told)
        rights = json.loads(os.read(report, 1 << 16) or b"[]")
        os.close(report)
        if not (rights and all(rights)):
            raise OSError(f"the run identity's rights inside its own namespace are not the granted ones: {rights}")
        threading.Thread(target=lambda: emit(dict(exit=os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]))), daemon=True).start()
        return dict(pid=pid, rights=rights, principal="|".join([str(uid)] + [os.readlink(name, dir_fd=spaces) for name in ("pid_for_children", "mnt")]))
    if op == "stage":  # Created, mounted and held in the launcher's own directory, where no run principal can rename. Exec is allowed; setuid and devices are not.
        made = created(stage)  # Exclusive creation under the held parent, which only the provisioner can write: the bare directory this request has just made, held before anything is mounted on its name.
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
    for handle in (*state.pop("members").values(), state.pop("held")):  # `release`: the whole stage filesystem is detached. A busy mount is reported, never forced.
        os.close(handle)
    if libc.umount2(os.fsencode(stage), 0):
        raise OSError(ctypes.get_errno(), "stage is still in use")
    os.rmdir(stage)
    return dict(custody="gone", inventory=state.get("sealed"))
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
        except (OSError, KeyError, ValueError) as exc:
            reply = dict(error=f"{type(exc).__name__}: {exc}")
        emit(dict(reply, seq=request["seq"]))
    return 0
def judge(evidence, final=True):
    """The one terminal predicate: the lifecycle's outcome and the arbiter's health decision both come from here, and only from records the controller stamped when it received them. Every required record must exist exactly once, name the sealed object where it concerns one, and fall inside its own window of the one cutoff C; the roles' own answers must prove them ready, the worker's write included; at the end every holder must have been seen gone, once, and a wrapper's observed exit must not pass C. Missing, wrong, duplicate and out-of-window records all give "unconfirmed". `final=False` is the same predicate before the holders are closed: the confirmation at C-1 s and the recovery at C-0.25 s."""
    trace, cutoff, sealed, names, receivers = evidence.get("trace") or [], evidence.get("cutoff") or 0.0, evidence.get("sealed") or {}, evidence.get("names") or [], evidence.get("receivers") or {}  # `receivers`: per role, the process the OS showed inside that role's own owned group when it answered ready.
    def got(event, role, before=float("inf"), **want):  # The one record of this kind (for a lookup: of this name), received inside its window and carrying every wanted value; None when it is missing, duplicated, late or different.
        found = [note for note in trace if (note.get("event"), note.get("role"), (note.get("reply") or {}).get("path")) == (event, role, want.get("path"))]
        fits = len(found) == 1 and found[0].get("at", before) < before and all((found[0].get("reply") or {}).get(key) == value for key, value in want.items())
        return found[0] if fits else None
    def freed(stage):  # An issued stage is accounted for by three records, each present exactly once: its custodian's seal of that very object, the same custodian's release of that same inventory inside C-3 s, and the launcher's own observer seeing the stage's name absent. Only a run in which no seal was ever asked for (a stager that failed) has a release without one: of the failed writer's own ledger, which the custodian compared before it removed anything. A seal that was asked and not given, or given twice, frees nothing.
        made, role = stage.get("reply") or {}, stage.get("role")
        seal = (got("seal-stage", role, custody="sealed", identity=made.get("identity")) or {}).get("reply") or {}
        known = bool(seal.get("inventory")) or not any(note.get("event") == "seal-stage" for note in trace)
        return bool(made.get("path")) and known and got("release", role, cutoff - START, custody="gone", inventory=seal.get("inventory")) and got("absent", "observer", cutoff, path=made["path"], absent=True)
    def let_go(before):  # The keeper's one close, answered inside its window: the OS closed every reference the keeper still held, at least the sealed object's directory when there was a sealed object. A keeper that never answered is dead at the end, but nobody has seen what it held let go.
        marks = ((got("close", ROLES[1], before) or {}).get("reply") or {}).get("closed")
        return isinstance(marks, list) and bool(marks or not sealed) and all(mark is True for mark in marks)
    if not cutoff or len(set(names)) != 2:  # Without the cutoff, or without exactly the two distinct names of the publication directory, nothing can be decided.
        return "unconfirmed"
    if cutoff > evidence.get("deadline", cutoff) or [note.get("n") for note in trace] != list(range(1, len(trace) + 1)):  # The cutoff never passes the deadline fixed at admission, and every observation carries its own number in the order the controller made it: a lost, repeated, inserted or reordered record leaves a gap that nothing below can explain away.
        return "unconfirmed"
    holders = {*ROLES, *(evidence.get("holders") or ()), *(note.get("role") for note in trace if note.get("event") == "stopped")}  # The roles that always exist, the holders the controller declared, and whoever else left a stop record.
    ready = [note for note in trace if note.get("event") == "ready" and "role" not in note]  # The controller's one conclusion on readiness. It is not taken on its word: each asked role's own answer must show the same.
    def able(role):  # The positive proof of one role, in its own single answer before C: it is the role it was started as; a worker probe has itself written in its region; and where the OS separates the principals, every write right a lowered role asked for was denied.
        reply = (got("ready", role, cutoff) or {}).get("reply") or {}
        return reply.get("role") == role and (role != "worker" or reply.get("wrote") is True) and (role not in LOWERED or ready[0].get("readers") != "os-verified" or bool(reply.get("denied")) and all(mark is True for mark in reply["denied"]))
    if len(ready) != 1 or ready[0].get("fine") is not True or not all(able(role) for role in holders if role in ROLES or role == "worker"):  # No health without that proof: roles that were not shown contained, separated and able leave the lifecycle unconfirmed, whatever else its records say and whatever label it carries.
        return "unconfirmed"
    last, stages = got("released", None, cutoff) or {}, [note for note in trace if note.get("event") == "stage"]
    closed = not final or (
        all(got("stopped", role, cutoff, gone=True) for role in holders)
        and bool(last.get("closed")) and all(mark is True for mark in last["closed"]) and let_go(cutoff)
        and len(stages) < 2 and all(freed(note) for note in stages) and not any(note.get("event") == "retained" for note in trace)
        and evidence.get("exit_at", 0.0) <= cutoff)  # At the end, inside the same C: every holder seen gone, every reference the keeper and the controller held closed with success, the one issued stage freed and reported retained by nobody, and the wrapper's observed exit.
    if not any(note.get("event") == "seal" for note in trace):  # Nothing was claimed: both names must be observed absent.
        return "idle" if closed and all(got("absent", "observer", cutoff, path=name, absent=True) for name in names) else "unconfirmed"
    handed = all(got("adopt", role, cutoff - START, id=sealed.get("id"), pid=receivers.get(role, "unproven")) for role in ("recovery", "publisher"))  # Both handoffs acknowledged with the sealed identity before the permit window closed, each by the very process that was proven to be that role: an acknowledgment from any other process, or for a role whose receiver was never proven, is no handoff.
    if closed and handed and len(sealed) == 2 and sealed.get("sha256") == evidence.get("expected") and got("permit", None, cutoff - START) and got("install", "publisher", cutoff - CONFIRM, installed=True) and got("read", "verifier", cutoff - CONFIRM, **sealed) and got("held", "keeper", cutoff - CONFIRM, id=sealed.get("id")) and (not final or got("read", "observer", cutoff, **sealed)):
        return "published"
    limit = cutoff - TAIL
    quiet = [got("stopped", role, limit, gone=True) for role in ROLES[:4]]
    affirmed = [note for note in (got("revoke", role, limit, revoked=True, id=sealed.get("id")) for role in ROLES[:2]) if note]
    if sealed:  # A sealed object needs the affirmed disposition of exactly one contender, for that object, asked only after publisher and verifier were both seen gone; recovery counts only through a handoff it acknowledged. A run whose announced receipt then failed its final observation is revoked, but never healthy.
        undone = len(affirmed) == 1 and all(quiet[2:]) and max(note["at"] for note in quiet[2:]) <= affirmed[0]["at"] and (affirmed[0]["role"] == ROLES[1] or bool(got("adopt", ROLES[0], id=sealed.get("id"), pid=receivers.get(ROLES[0], "unproven"))))
    else:
        undone = not got("permit", None)
    return "recovered" if closed and undone and not any((note.get("event"), note.get("role")) == ("read", "observer") for note in trace) and all(quiet) and let_go(limit) and all(got("absent", "observer", limit, path=name, absent=True) for name in names) else "unconfirmed"
class Lifecycle:
    """Controller and watchdog of one publication directory. This thread only exchanges bounded messages and polls process exits; every file operation, close and lookup runs in an actor it can stop."""
    def __init__(self, directory, reader=None, held=None, worker=None, **fixture):
        self.fixture, self.reader, self.worker, self.trace, self.outcome, self.cutoff, self.sealed, self.expected, self.handed, self.actors, self.peers = fixture, reader, worker or {}, [], "idle", None, {}, None, [], {}, {}
        self.held = held = held or (opened(directory, 0x80, 7) if WINDOWS else os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))  # The controller's own reference, on `run` the one its creating call returned: its identity is the object every role must find.
        self.marks = f"{directory}-holds" if fixture.get("holds") else None  # Fixture only: where a held actor keeps its gate, beside the publication directory and never in it.
        self.common, self.names, self.owned = dict(dir=str(directory), dir_id=identity(held), fd=None if WINDOWS else held, holds=fixture.get("holds"), marks=self.marks, **self.worker), [str(Path(directory) / name) for name in (FINAL, TMP)], [held]  # `owned`: every reference the launcher itself opened for this run; all are closed, and each close judged, at the end. No role exists yet: `ready` starts them, on `run` only after the claim.
        if self.marks and WINDOWS:  # Labelled, so that a lowered reader can keep a gate there too.
            self.owned.append(created(self.marks, 0x80081, 3))
            labelled(self.owned[-1], UNTRUSTED)
        elif self.marks:
            os.mkdir(self.marks)
    def note(self, event, **data):
        self.trace.append(dict(event=event, n=len(self.trace) + 1, at=round(now(), 4), **data))  # `n`: this observation's own number, in the order the controller made it.
    def evidence(self, **observed):
        return dict(trace=self.trace, cutoff=self.cutoff, sealed=self.sealed, expected=self.expected, names=self.names, holders=sorted(self.actors), receivers=self.peers, roots={role: actor.process.pid for role, actor in self.actors.items()}, **observed)  # `holders`: declared by the controller from the actors it started, so a stop record that is missing cannot go unnoticed. `receivers`: the proven process of each role; `roots`, the processes the controller itself started, only show a reader of the log whether a launcher stood in between.
    def ask(self, role, limit, **message):
        reply = self.actors[role].ask(limit, **self.common, **message) if role in self.actors else None  # A role that was never started answers nothing.
        if reply and role in ROLES[2:4] and self.fixture.get("tamper") == dict(install="lost", read="late").get(message["op"], 0):  # Mocked observations: a dropped acknowledgment, or a confirmation that only arrives after C-1 s. Kept as late evidence, never used.
            reply = self.actors[role].late.append(dict(mocked=reply))
        self.note(message["op"], role=role, reply=reply)
        return reply or {}
    def ready(self, limit):
        """The file-touching roles start here and nowhere earlier: on `run` only once the single claim has been accepted. No role is asked anything unless every one of them, and the wrapper, is confirmed inside its own owned group. Then every role answers before any permit: the OS denies each lowered role every write right, asked one by one, on each of its own `cells`; the worker probe, which carries the wrapper's own policy, has written in the run region, where both readers are denied; and the OS shows every lowered process, the wrapper included, under the principal that was measured."""
        uid, apart, trusted = self.worker.get("runs_as"), dict(user=self.reader, group=self.reader, extra_groups=[]) if self.reader else {}, dict(pass_fds=[] if WINDOWS else [self.held])
        self.actors.update({role: Actor(role, **(apart if role in READERS else trusted)) for role in ROLES})
        if self.worker:  # Not the wrapper, but a process made the same way under the same policy, which the OS confirms for both below.
            self.actors["worker"] = Actor("worker", **(dict(user=uid, group=uid, extra_groups=[]) if uid else {}))
        if self.marks:  # Fixture only: the observer of holds, apart from every role that can be held.
            self.actors["witness"] = Actor("witness")
        owned, split = all(actor.job for actor in self.actors.values()) and not self.fixture.get("uncontained"), bool(WINDOWS or self.reader)  # The fixture knob mocks a containment that could not be confirmed.
        asked, principal = [role for role in self.actors if role in ROLES or role == "worker"], {**dict.fromkeys(READERS, self.reader), "worker": uid}
        for loaded in filter(None, [self.actors[role].member((self.actors[role].ask(limit, op="loaded") or {}).get("pid")) for role in READERS] if WINDOWS and owned else []):  # A process created at Untrusted could not load the system libraries, so the controller takes a reader there once it runs: from outside, and only the process the OS shows in that role's own group. Whether it worked is read from the token below, never assumed.
            self.owned.append(loaded)
            lower(loaded, UNTRUSTED)
        fine = owned and all((reply := self.ask(role, limit, op="ready")).get("role") == role and (reply.get("denied") == [True] * len(WRITES) * len(cells(role, self.common)) or not split or role not in LOWERED) and (role != "worker" or reply.get("wrote") is True) for role in asked)
        answered = {note["role"]: (note["reply"] or {}).get("pid") for note in self.trace if note["event"] == "ready" and note.get("role")}  # Which process says it answered as each role...
        proofs = {role: self.actors[role].member(pid) for role, pid in answered.items()}  # ...and whether the OS shows that very process inside the role's own owned group.
        self.peers.update({role: answered[role] for role in asked if proofs.get(role)})  # Only a proven process is a role's receiver: every later handoff names it and proves it again, and the predicate holds each acknowledgment against it.
        self.owned += [proof for proof in proofs.values() if proof] if WINDOWS else []  # Kept to the end, so that no proven ID can come to name another process during the run; closed and judged with the controller's other references.
        fine = fine and all(role in self.peers for role in asked) and all(token_sid(25, int(proofs.get(role) or actor.process._handle)) == (UNTRUSTED if role in READERS else LOW) if WINDOWS else principal.get(role) in (None, os.stat(f"/proc/{actor.process.pid}").st_uid) for role, actor in self.actors.items() if role in LOWERED and actor.process.poll() is None)  # Windows: Untrusted integrity for a reader, Low for the worker, asked of the token of the process that answered as the role (of the root for the wrapper, which answers nothing here). WSL2: on `run`, the reader UID and the run UID. A process that has already ended can no longer act; whatever it failed to answer is missing above.
        self.note("ready", fine=fine, owned=owned, readers="os-verified" if split else "same principal: fixture only")
        self.outcome = "idle" if fine else "not_ready" if owned else "uncontained"
        return fine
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
        gone = whole and actor.left() == 0 and now() >= visible
        while actor.kin:  # The references taken for this stop are closed whatever it showed.
            shut(actor.kin.pop())
        after = witness("free") if holding else None  # After it: the release, observed apart from the entry.
        released = sorted(set(holding or ()) & set(after or ()))  # Only a gate the witness answered for both times, held before the stop and opened by the witness after it, was ended by the stop. A gate that is missing from either answer, or met any other error, leaves the hold unproven.
        self.note("stopped", role=role, reply=dict(gone=gone, running=before, holding=holding, released=released))
        return gone
    def publish(self, payload, cutoff):
        """Install by C-3 s and confirm by C-1 s, or revoke and observe absence by C-0.25 s. Returns the confirmed record or None."""
        self.cutoff, self.expected = cutoff, digest(payload)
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
            self.owned += [proof] if WINDOWS and proof else []
            self.handed += [role] if granted else []
        if granted and now() < cutoff - START:
            self.note("permit")  # The single install permit. The acknowledgment below is an observation, never the proof.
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
    def finish(self, limit, **observed):
        """After the wrapper has gone: one independent observation of the announced name against the sealed identity and digest (a mismatch is revoked and looked up like any failed confirmation), then every holder still running is stopped and seen gone, the controller's own handles are closed, and the one predicate decides over everything recorded, the observed exit included."""
        self.cutoff = limit = self.cutoff or limit  # One cutoff from the first decision to the last close: C as publication fixed it, else the caller's. No step here gets a later one.
        if "observer" not in self.actors:  # The wrapper ended without a claim: nothing was granted, and the roles start only now, under the same limit, to observe that no name exists.
            self.ready(limit)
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
        mine, closed = [handle for handle in self.owned + [actor.job for actor in self.actors.values()] if handle] if WINDOWS else list(self.owned), []
        bounded(limit, lambda: [closed.append(shut(handle)) for handle in mine])  # Off the decision thread, like every other close: closing a directory reference is a file operation, and it can wait behind a holder's unfinished one on the same directory. Awaited no longer than C; nothing is waited for after it.
        self.note("released", closed=(done := list(closed)) + [None] * (len(mine) - len(done)))  # Every reference the launcher opened for this run (publication directory, run region) and every Job handle, closed last, in this order; each result is recorded and judged. None: not shown closed by C, which is judged like a close that failed.
        result, late = self.evidence(**observed), {role: actor.late for role, actor in self.actors.items() if actor.late}
        self.outcome = judge(result) if self.outcome in HEALTHY else self.outcome
        held = sorted({hold.split("#")[0] for note in self.trace if note["event"] == "stopped" for hold in note["reply"]["released"]})  # Hold points with an occurrence the witness saw held when its actor's forced stop began and free once that actor was gone: only the stop ended it.
        return dict(result, outcome=self.outcome, held=held, late=late, hex=seen.get("hex"), signs={sign: at for actor in self.actors.values() for sign, at in actor.signs.items()})
class Channel:
    """The one typed channel to the controller wrapper, under the name the launcher chose for this run. Its peer is identified through the OS. On WSL2 the launcher listens on a socket it hands to the run UID. On Windows the lowered wrapper cannot write to an object the launcher makes, so the wrapper serves the pipe (an object of its own integrity level) and the launcher connects to it, then asks the OS which process serves the end it reached: another process that took the name first is a peer mismatch, and the claim is refused."""
    def __init__(self, path, run_id, uid):
        self.lines, self.peer, self.name = queue.Queue(), None, f"wp1663-{run_id}" if WINDOWS else str(path)
        if not WINDOWS:
            self.server = socket.socket(socket.AF_UNIX)
            self.server.bind(self.name)
            os.chown(self.name, uid, 0)
            self.server.listen(1)
        threading.Thread(target=self.pump, daemon=True).start()
    def pump(self):
        """Off the decision thread: reach one peer, record who the OS says it is, then forward its lines."""
        with contextlib.suppress(OSError, EOFError, ValueError):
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
            rest = b""
            while chunk := link.recv_bytes() if WINDOWS else link.recv(1 << 16):
                *lines, rest = (rest + chunk).split(b"\n")
                for line in lines:
                    self.lines.put(json.loads(line))
def claim(grant, nonce, peer, expected):
    """One grant per nonce, to the peer the OS identified as the wrapper this launcher started, before expiry. A failed claim spends it."""
    fresh = not grant["claims"] and nonce == grant["nonce"] and peer == expected and now() < grant["expires"]
    grant["claims"] += 1 if fresh else 2
    return fresh
def supervise(config, run_id, key, forward, deadline, guard=()):
    """Effects start here, after the inflight marker, in this order: the publication directory and the run region, each held from the call that made it; the channel; the wrapper; its single claim; and only then the roles, the stage, publication and the final observation. Nothing gets a deadline of its own: every limit below is `deadline`, fixed at admission, or the one cutoff inside it. The evidence it returns names this run, profile and deadline and carries the wrapper's observed exit."""
    store = Path(config["store"]).resolve() / f"packet-loop-{run_id}"  # The parent name under which the stage module recognises a stage issued for a run (WSL2: <store>/packet-loop-<run ID>/stage).
    work, held = store / "work", created(store)
    region = created(work, 0x80081, 3)  # Held for the whole run, on Windows listed and not shared for delete, so nobody renames or replaces it: the grant names this object's ID, and the wrapper must make its run directory directly under it.
    if WINDOWS and not labelled(region):  # The lowered wrapper may write here and nowhere else.
        raise OSError("the run region could not be labelled for the lowered worker")
    uid, reader = (None, None) if WINDOWS else config["uids"]
    cycle, channel = Lifecycle(store, reader=reader, held=held, worker=dict(region=str(work), region_id=identity(region), checkout=None if WINDOWS else str(HERE.parents[1]), runs_as=uid, guard=[str(path) for path in guard])), Channel(store / "channel", run_id, uid)
    cycle.owned.append(region)  # Closed and judged with the controller's other references.
    grant, entered = dict(nonce=os.urandom(16).hex(), expires=deadline, claims=0), {}
    env = dict(os.environ, TEMP=str(work), TMP=str(work), TMPDIR=str(work))
    argv = [config["pwsh"], "-NoProfile", "-File", str(HERE / BUILD[1]), "-ChiPacketLoop", "-ParserGrant", f"{channel.name}|{grant['nonce']}", *forward]
    if WINDOWS:  # The wrapper and everything it starts live in one Job of their own from before the wrapper's first instruction; the final halt of every actor observes that group empty.
        cycle.actors["wrapper"] = wrapper = Actor("wrapper", argv, env=env)
        custodian, peer, principal = "keeper", wrapper.process.pid, str(wrapper.process.pid)
    else:  # The run UID owns its work directory and the lab's isolated checkout copy, which admission proved and the provisioner turns read-only inside the run's namespace. Git therefore needs no trust exception, also in a child that resets its own configuration; the fixture's own settings come from a file the launcher writes.
        (work / ".gitconfig").write_text("[core]\n\tautocrlf = false\n\teol = lf\n\tabbrev = 7\n")
        os.chown(work / ".gitconfig", uid, uid), os.chown(region, uid, uid)  # The region through the held descriptor, not through its name.
        out, custodian = os.dup(1), "namespace"
        cycle.owned.append(out)
        cycle.actors[custodian] = wrapper = Actor(custodian, pass_fds=[out])
        entered = cycle.ask(custodian, min(now() + 30, deadline), op="enter", uid=uid, stage=str(store / "stage"), argv=argv, env=dict(env, HOME=str(work), GIT_CONFIG_GLOBAL=str(work / ".gitconfig")), stdout=out)
        peer, principal = (entered.get("pid"), uid), entered.get("principal")
    shown, cutoff, abandoned, late = None, None, False, False
    while wrapper.process.poll() is None and (WINDOWS or "pid" in entered and "exit" not in wrapper.signs) or not channel.lines.empty():
        if now() > (cutoff or deadline):  # The wrapper outlived its own cutoff or, having named none, the deadline fixed at admission: stop it (Windows: its whole Job), record the overrun and serve nothing more. Its exit is then not awaited here; the final halt observes it, and this run is never healthy.
            late = True
            (wrapper.job and K.TerminateJobObject(wrapper.job, 1)) if WINDOWS else os.kill(entered["pid"], 9)
            break
        try:
            request = channel.lines.get(timeout=0.01)
        except queue.Empty:
            continue
        op, live = request.get("op"), grant["claims"] == 1 and now() < grant["expires"]
        if live and cutoff is None and request.get("cutoff"):  # The one cutoff C of stage release, publication and recovery: fixed by the first request that names it, never beyond the 10 s cleanup ceiling or the admission deadline whatever the wrapper claims.
            cutoff = min(float(request["cutoff"]), now() + 10, deadline)
        if op == "hello":
            fresh = claim(grant, request.get("nonce"), channel.peer, peer)
            if fresh and not cycle.ready(min(now() + 30, deadline)):  # The claim comes first and is bound to the held region; only then do the roles start and answer for their rights. If they are not contained and separated as measured, the grant is spent: no stage, no work, no later request.
                fresh, grant["claims"] = False, 2
            reply = dict(run_id=run_id, expires=grant["expires"], principal=principal, region=identity(region), stage=None if WINDOWS else str(store / "stage")) if fresh else dict(error=f"grant unknown, replayed, expired or claimed by another peer, or the roles are {cycle.outcome}")  # WSL2 names the provisioner's own stage path up front, so a stage that fails half-way is still looked up where it was made.
        elif not live:
            reply = dict(error="no valid grant")
        elif op in ("stage", "seal", "release"):  # Stage work under a named cutoff ends by C-3 s, the last start of publication.
            fields = {key: request.get(key) for key in ("path", "parent", "identity", "ledger")}  # `ledger`: the digest of the writer's own record, which the custodian compares with what it finds.
            reply = cycle.ask(custodian, min(now() + 10, (cutoff or deadline) - START), op={"seal": "seal-stage"}.get(op, op), **fields) or dict(error="provisioner did not answer in time")
        elif op == "publish" and cutoff and cycle.cutoff is None:
            payload = bytes.fromhex(request["data"])
            if json.loads(payload).get("cleanup") is not True:  # The receipt itself says that its stage was retained or not shown removed. It is still published, as evidence, but this run leaves the profile blocked.
                cycle.note("retained")
            shown = cycle.publish(payload, cutoff)
            reply = shown or dict(error=f"publication {cycle.outcome}")
        else:
            abandoned, reply = op == "abandon", {} if op == "abandon" else dict(error="unknown or repeated request")
        line = json.dumps(dict(reply, seq=request.get("seq"))).encode() + b"\n"
        bounded(cutoff or deadline, lambda: channel.write(line))  # A wrapper that stopped reading cannot keep this loop from its own limit.
    exited, code = now(), wrapper.process.returncode if WINDOWS else wrapper.signs.get("exit")  # The wrapper's actual exit as this controller observed it, on the one clock: the predicate holds it against C too.
    result = cycle.finish(min(cutoff or exited + 10, deadline), exit_at=exited, run_id=run_id, profile=key, deadline=deadline, wrapper="wrapper" if WINDOWS else custodian)  # Under the cutoff the wrapper named; a run that never named one gets the 10 s cleanup ceiling from its observed exit, fixed here once and never past the admission deadline. `wrapper`: the holder whose stop record stands for the wrapper's whole group.
    silent = result["outcome"] == "idle" and grant["claims"] and not abandoned  # A claimed grant that ends without a publication or an explicit abandon left no verdict.
    outcome = "uncontained" if not (wrapper.job and (WINDOWS or "pid" in entered)) else "exit_late" if late or exited > (cutoff or deadline) else "silent_exit" if silent else result["outcome"]  # A wrapper whose containment was not confirmed never ran: an explicit failure, not an idle run.
    if outcome == "published":  # Announced here and nowhere earlier: after the final observation, by the launcher that made it. The caller consumes the delivered bytes, which the reader role read through its one open while the keeper still held the object.
        print(f"  biên nhận parser: {shown['path']}", flush=True)
        print(f"  parser receipt verified: {shown['id']} {shown['sha256']}", flush=True)
        print(f"  parser receipt delivered: {result['hex']}", flush=True)
    return outcome, 1 if code is None else code, dict(result, exit_code=code, outcome=outcome)
def run(forward):
    """Ordinary route. Pin, profile and health are settled before any effect; then one grant, one wrapper and one verdict."""
    try:
        config, seen, pinned, approved, incident = qualified()
        arbiter = Arbiter(approved / "state.json", digest(seen), pinned, incident)
        arbiter.admit(now() + config.get("run_seconds", 14460))  # The run's one deadline, fixed and made durable here, before the first effect.
    except Exception as exc:  # Whatever cannot be proven is a refusal: nothing has been created, granted or started yet.
        print(f"  parser admission: backend_unqualified — {type(exc).__name__}: {exc}", flush=True)
        return 4
    outcome, code, evidence = "unconfirmed", 1, {}
    try:
        outcome, code, evidence = supervise(config, arbiter.run_id, arbiter.key, forward, arbiter.deadline, [approved, *(approved / name for name in ("record.json", "digest", "state.json")), *([HERE.parents[1]] if WINDOWS else [])])  # Guarded against every lowered role, each object on its own: the authority directory, both pin files and the registry file, and on Windows the pinned checkout (WSL2 turns it read-only inside the run's namespace, where the run identity itself is measured against it).
    finally:
        print(f"  parser profile: {(health := arbiter.settle(evidence))} — {outcome}; cutoff {evidence.get('cutoff')}; run {arbiter.run_id}", flush=True)  # Provisional at best. The caller holds this process's actual exit against the same C, on the same OS counter, and only its `confirm` returns the profile.
    return code if outcome in HEALTHY and health == "settling" else 1
def confirm(run_id):
    """`confirm <run ID>`, by the caller once it has seen the launcher exit: pin and profile are proven again, and the arbiter's lock and the run's own cutoff decide (see Arbiter.confirm). Whatever cannot be shown leaves the profile blocked."""
    fine = False
    try:
        config, seen, pinned, approved, incident = qualified()
        fine = Arbiter(approved / "state.json", digest(seen), pinned, incident).confirm(run_id)
    except Exception as exc:
        print(f"  parser confirmation: refused — {type(exc).__name__}: {exc}", flush=True)
    print(f"  parser profile: {'available' if fine else 'blocked'} — confirmation of run {run_id}", flush=True)
    return 0 if fine else 1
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
    cycle.owned += [zone] if zone else []
    fine = cycle.ready(cutoff or now() + 5)
    cutoff = cutoff or now() + (lead if fine else 5)
    shown = cycle.publish(payload, cutoff) if fine else None
    result = cycle.finish(cutoff)  # What publication confirmed on the way is shown only when the final outcome is that publication.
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
def main(command="", target="", *rest):
    """run [wrapper arguments] | confirm <run ID> | qualify-fixture <new directory>. No argument, variable or record can move the pin or the grant."""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if command == "qualify-fixture":
        return qualify(target, "--once" in rest, *(dict(zip(rest, rest[1:])).get(option) for option in ("--tamper", "--cutoff", "--case")))
    if command == "confirm":
        return confirm(target)
    return actor(target) if command == "actor" else run([target, *rest] if target else []) if command == "run" else 2

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
