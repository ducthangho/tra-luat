"""Parser runner: admit one qualified lab profile, grant the wrapper its run region and supervise receipt publication.

`run` takes its pin and health registry only from the administrator-protected lab location fixed below and proves the OS
grant again on every invocation. `qualify-fixture` drives the same lifecycle on synthetic operator-supplied resources and
prints raw per-case logs for an auditor; nothing it writes is ever read by `run`. `read` only observes an announced name.
Lab layout (operator-placed, administrator-only): launch.json {"lab" (Windows), "store", "uids": [run, reader] (WSL2), "pwsh"}; in `approved` beside it (Windows:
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
WRITES = (0x2, 0x4, 0x40, 0x10000) if WINDOWS else (os.W_OK,)  # Asked one by one of a reader role: add file, add directory, delete child, delete (POSIX: write on the directory). Each must be denied on its own.
if WINDOWS:
    import msvcrt
    from ctypes import wintypes
    from multiprocessing.connection import Listener
    K, H, D, B = ctypes.WinDLL("kernel32", use_last_error=True), wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL
    for _name, _result, *_args in (("CreateFileW", H, wintypes.LPCWSTR, D, D, ctypes.c_void_p, D, D, H), ("OpenProcess", H, D, B, D), ("GetCurrentProcess", H),
                                   ("CloseHandle", B, H), ("DuplicateHandle", B, H, H, H, ctypes.POINTER(H), D, B, D), ("CreateJobObjectW", H, ctypes.c_void_p, wintypes.LPCWSTR), ("AssignProcessToJobObject", B, H, H), ("TerminateJobObject", B, H, D),
                                   ("SetInformationJobObject", B, H, ctypes.c_int, ctypes.c_void_p, D), ("QueryInformationJobObject", B, H, ctypes.c_int, ctypes.c_void_p, D, ctypes.c_void_p), ("IsProcessInJob", B, H, H, ctypes.c_void_p),
                                   ("GetFileInformationByHandleEx", B, H, ctypes.c_int, ctypes.c_void_p, D), ("SetFileInformationByHandle", B, H, ctypes.c_int, ctypes.c_void_p, D)):
        getattr(K, _name).restype, getattr(K, _name).argtypes = _result, _args  # Typed, so that 64-bit handles survive the call.
else:
    import fcntl
class Refused(Exception):
    """Admission denied before any effect. The message is the recorded reason."""
def now():
    """Seconds on the OS monotonic counter that the wrapper's Stopwatch reads, so both sides share one clock."""
    if not WINDOWS:
        return time.clock_gettime(time.CLOCK_MONOTONIC)
    tick, rate = ctypes.c_int64(), ctypes.c_int64()
    K.QueryPerformanceCounter(ctypes.byref(tick))
    K.QueryPerformanceFrequency(ctypes.byref(rate))
    return tick.value / rate.value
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
    return K.CloseHandle(handle) if WINDOWS else os.close(handle)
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
def lower(process):
    """The controller drops a still-suspended Windows reader's token to Low integrity: the OS then denies that role every write-up from its first instruction. False when the OS did not apply it."""
    api, token, sid = ctypes.WinDLL("advapi32", use_last_error=True), H(), ctypes.c_void_p()
    label = api.ConvertStringSidToSidW("S-1-16-4096", ctypes.byref(sid)) and struct.pack("PLL", sid.value, 0x20, 0)  # TOKEN_MANDATORY_LABEL: the SID with SE_GROUP_INTEGRITY.
    return bool(label and api.OpenProcessToken(H(process), 0x88, ctypes.byref(token)) and api.SetTokenInformation(token, 25, label, len(label)))  # TOKEN_ADJUST_DEFAULT | TOKEN_QUERY
def proven(handle, expected, what):
    """Custody continues only on the object itself: an open handle must be the object that was issued, sealed or held."""
    if identity(handle) != expected:
        raise OSError(what)
    return handle
def dispose(handle):
    """Delete the object behind a Windows handle that has delete access, by handle and never by name, then close it. On POSIX the caller has already unlinked the names that were this object."""
    if WINDOWS and not K.SetFileInformationByHandle(handle, 21, struct.pack("<L", 3), 4):  # FileDispositionInfoEx: delete with POSIX semantics. Else the classic disposition.
        ok(K.SetFileInformationByHandle(handle, 4, b"\1", 1))
    shut(handle)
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
    def admit(self):
        """Durable inflight marker before any effectful permit. Anything but a readable `available` under this profile, this approval and the incident marker that approval cites refuses."""
        self.file.seek(0)
        try:
            state = json.loads(self.file.read())
            seen = state.get("profile"), state.get("approval"), state.get("state"), state.get("incident")
        except (ValueError, AttributeError):
            seen = None, None, "unreadable", None
        if seen != (self.key, self.pinned, "available", self.incident):
            self.file.close()
            raise Refused(f"profile is {seen[2]}, or its registry names another profile, approval or incident marker (registry: {seen[3]}, approved record: {self.incident}); this runner's key is {self.key}")
        self.write(state="inflight", run_id=self.run_id, incident=self.run_id)
    def settle(self, evidence):
        """Health follows the records, never a label: available only when the evidence names this very run and profile, carries the wrapper's observed exit, and satisfies the one terminal predicate with the outcome it claims. Anything missing, foreign, duplicated, late or unverified suspends, and is stored for comparison. Written off the decision thread: if it stalls or fails, the inflight marker on disk keeps refusing. The run's one cutoff binds here too: the evidence must name the wrapper among the holders it saw stopped, a decision at or after C is never healthy, and the write is awaited no longer than C."""
        left = (evidence.get("cutoff") or 0.0) - now()
        bound = (evidence.get("run_id"), evidence.get("profile")) == (self.run_id, self.key) and isinstance(evidence.get("exit_at"), float) and evidence.get("wrapper") in (evidence.get("holders") or ()) and left > 0
        state, done = "available" if bound and evidence.get("outcome") in HEALTHY and judge(evidence) == evidence["outcome"] else "suspended", []
        record = dict(state=state, run_id=self.run_id, evidence=evidence, **({} if state == "available" else dict(incident=self.run_id)))  # Healthy: back to the marker the approval cites.
        writer = threading.Thread(target=lambda: done.append(self.write(**record)), daemon=True)
        writer.start()
        writer.join(max(0.0, left))
        return state if done else "inflight"
class Actor:
    """One supervised process per file-touching role (on Windows also the wrapper), owned with all its descendants before it can act: POSIX starts it in its own session and process group; Windows starts it suspended, confirms it inside its own kill-on-close Job, lowers a reader role to Low integrity and only then resumes it. `job` is None when that was not confirmed: on Windows the process then never ran. The controller exchanges bounded messages with it and may stop it at any time."""
    def __init__(self, role, argv=None, **options):
        self.role, self.replies, self.late, self.seq, self.signs, inside = role, queue.Queue(), [], 0, {}, WINDOWS and B()
        pipes, start = {} if argv else dict(stdin=subprocess.PIPE, stdout=subprocess.PIPE), dict(creationflags=4) if WINDOWS else dict(start_new_session=True)  # Windows: CREATE_SUSPENDED.
        self.process = process = subprocess.Popen(argv or [sys.executable, "-I", "-B", str(SELF), "actor", role], **pipes, **start, **options)
        self.job, handle = (K.CreateJobObjectW(None, None), int(process._handle)) if WINDOWS else (os.getpgid(process.pid) == process.pid or None, None)
        fine = not WINDOWS or (self.job and K.SetInformationJobObject(self.job, 9, struct.pack("<16xL124x", 0x2000), 144) and K.AssignProcessToJobObject(self.job, handle) and K.IsProcessInJob(handle, self.job, ctypes.byref(inside)) and inside.value and (role not in READERS or lower(handle)))  # JOBOBJECT_EXTENDED_LIMIT_INFORMATION carrying KILL_ON_JOB_CLOSE, no breakaway, then membership as the OS reports it.
        self.job = self.job if fine and not (WINDOWS and ctypes.WinDLL("ntdll").NtResumeProcess(H(handle))) else process.kill()  # Windows, unconfirmed or not resumed: stopped while still suspended, and no job.
        threading.Thread(target=self.pump, daemon=True).start()
    def left(self):
        """Processes the OS still shows in the owned group: on Windows the Job's active count (at least one until the root's own exit is seen), on POSIX the process group. -1 when it cannot be observed."""
        data, alive = ctypes.create_string_buffer(48), int(self.process.poll() is None)  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION: ActiveProcesses at byte 40.
        with contextlib.suppress(ProcessLookupError):
            return (max(alive, struct.unpack_from("<L", data, 40)[0]) if self.job and K.QueryInformationJobObject(self.job, 1, data, 48, None) else -1) if WINDOWS else alive or int(os.killpg(self.process.pid, 0) is None)
        return 0
    def pump(self):
        for line in self.process.stdout or ():  # The wrapper keeps the launcher's own output and sends nothing here.
            reply = json.loads(line)  # Without "seq" it is unsolicited: the wrapper's exit code from the namespace agent, or one occurrence of a fixture hold entered ("mark:<point>#<request>") or self-ended ("done:"). The controller keeps the time at which it received a hold signal itself, outside the held actor.
            self.replies.put(reply) if "seq" in reply else self.signs.update(reply if "exit" in reply else dict.fromkeys(reply, now()))
    def ask(self, limit, **message):
        """Send one request and wait for its own reply until `limit`. Older replies are kept as late evidence and never used."""
        if self.process.poll() is not None or now() >= limit:
            return None
        self.seq += 1
        try:
            self.process.stdin.write(json.dumps(dict(message, seq=self.seq)).encode() + b"\n")
            self.process.stdin.flush()
        except OSError:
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
    """Fixture-only pause. Entry and a self-ended exit of this one occurrence are reported to the controller, which witnesses them outside the holding actor: two requests held at the same point never share a signal."""
    wait, sign = (request.get("holds") or {}).get(point), f"{point}#{request.get('seq')}"
    if wait is not None:
        until = now() + wait if wait >= 0 else float("inf")
        emit({"mark:" + sign: now()})
        while now() < until:
            time.sleep(0.005)
        emit({"done:" + sign: now()})
def folder(state, request):
    """Hold the publication directory once per actor and prove that it is the provisioned object. POSIX names inside it are then resolved through that held descriptor, never through the path again."""
    if "dir" not in state:
        state["dir"] = proven(request.get("fd") or (opened(request["dir"], 0x81, 3) if WINDOWS else os.open(request["dir"], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)), request["dir_id"], "publication directory is not the provisioned object")
    return Path(request["dir"] if WINDOWS else f"/proc/self/fd/{state['dir']}")
def perform(state, request):
    """Worker side of the publication and custody roles. Every operation here may stall, which is why none runs in the controller."""
    op, role = request["op"], state["role"]
    def refused(right):  # What the OS answers when this role asks for one write right on the publication directory. Only an access denial counts as denied.
        try:
            return not (shut(opened(request["dir"], right, 7)) if WINDOWS else os.access(request["dir"], right))
        except OSError as exc:
            return getattr(exc, "winerror", 0) == 5
    if op == "ready":  # A reader role answers for every write right separately: one denial of a combined request would not show that each is withheld.
        return dict(role=role, denied=[refused(right) for right in WRITES] if role in READERS else None)
    if op == "seal":  # Occupied names are refused untouched. Else create exclusively, end write authority, then hold read+delete on the sealed object.
        base = folder(state, request)
        if any(os.path.lexists(base / name) for name in (TMP, FINAL)):
            return dict(refused="preclaimed")
        with open(base / TMP, "xb", buffering=0) as stream:
            stream.write(bytes.fromhex(request["data"]))
            os.fsync(stream.fileno())
            made = identity(msvcrt.get_osfhandle(stream.fileno()) if WINDOWS else stream.fileno())
        state["kept"] = proven(opened(base / TMP, 0x80010000, 1) if WINDOWS else os.open(base / TMP, os.O_RDONLY | os.O_NOFOLLOW), made, "the sealed object changed before the keeper held it")
        return dict(id=made, sha256=digest(content(state["kept"])))
    if op == "give":  # A copy for another role while the original stays here. POSIX roles find the object again by identity under the held directory.
        copy = ctypes.c_void_p()
        if WINDOWS:
            target = ok(K.OpenProcess(0x40, False, request["pid"]))  # PROCESS_DUP_HANDLE
            ok(K.DuplicateHandle(K.GetCurrentProcess(), state["kept"], target, ctypes.byref(copy), 0, False, 2))
            shut(target)
        return dict(handle=copy.value)
    if op in ("adopt", "held"):  # Acknowledge with the identity seen on what was actually received or is still kept, never with the value that was announced.
        state["kept"] = state["kept"] if op == "held" else request["handle"] if WINDOWS else os.open(folder(state, request) / TMP, os.O_RDONLY | os.O_NOFOLLOW)
        return dict(id=identity(state["kept"]))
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
    if op == "read":  # By the announced name only, read-only, sharing delete with the keeper. Observed values, never expected ones. One open: the caller's readback consumes the very bytes that were hashed, as "text".
        handle = opened(request["path"], 0x80000000, 7) if WINDOWS else os.open(request["path"], os.O_RDONLY | os.O_NOFOLLOW)
        seen = dict(id=identity(handle), sha256=digest(data := content(handle)), **(dict(text=data.decode("utf-8", "replace")) if request.get("text") else {}))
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
    if op == "close":  # The final handle close. The process ends afterwards, and the OS closes whatever is left.
        for handle in filter(None, [state.pop(key, None) for key in ("kept", "dir", "stage")] + list(state.pop("members", {}).values())):
            shut(handle)
        return dict(closed=True)
    if op == "absent":  # Only a definite lookup miss is absence. Access, sharing and pending-delete errors stay inconclusive.
        try:
            return dict(path=request["path"], absent=not os.stat(request["path"], follow_symlinks=False))
        except OSError as exc:
            return dict(path=request["path"], absent=True if isinstance(exc, FileNotFoundError) else None, note=str(exc))
    if op == "stage":  # Windows custody: the keeper creates the stage inside the proven run directory and holds the created object from that very call. No name is opened a second time to learn what was made, so nothing can be swapped in between creation and the identity it issues.
        parent = proven(opened(os.path.dirname(request["path"]), 0x80, 7), request["parent"], "stage parent is not the run directory")
        state["stage"], state["root"] = opened(request["path"], 0x80, 7, 1, 0x03200010), request["path"]  # CREATE_NEW of a directory: FILE_ATTRIBUTE_DIRECTORY with backup and POSIX semantics. An existing name fails the call.
        shut(parent)
        if not plain(state["stage"]):  # Whatever the call made instead stays where it is, for controlled recovery.
            raise OSError("the stage was not created as a plain directory")
        return dict(identity=identity(state["stage"]))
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
    """What a custodian itself finds below a held stage root once the writer has finished: sorted rows of relative path, object ID and content hash for every file, and of the bare path for every plain directory. Top-down, each entry is opened once, kept in `held` (on Windows sharing neither write nor delete) and typed, identified and read through that handle only. A link or reparse point is never entered. `top` is the held root descriptor on POSIX, where every name resolves through a held descriptor; Windows lists below `root`, which the caller holds."""
    rows, tree = [], [("", top)]
    for base, handle in tree:
        for name in os.listdir(os.path.join(root, base) if WINDOWS else handle):
            path = f"{base}/{name}" if base else name
            if path not in held:
                held[path] = opened(os.path.join(root, path), 0x80000000, 1) if WINDOWS else os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=handle)
            nested = plain(held[path])
            tree += [(path, held[path])] if nested else []
            rows.append([path, None, None] if nested else [path, identity(held[path]), digest(content(held[path]))])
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
        pid = os.fork()
        if not pid:
            try:  # PID 1 of the new namespace: its own /proc, the launcher's stdout, then the controller UID for good.
                mount("proc", "/proc", "proc", 14)
                os.dup2(request["stdout"], 1)
                os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
                os.setgroups([])
                os.setgid(uid)
                os.setuid(uid)
                os.execve(request["argv"][0], request["argv"], request["env"])
            finally:
                os._exit(126)
        threading.Thread(target=lambda: emit(dict(exit=os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]))), daemon=True).start()
        return dict(pid=pid, principal="|".join([str(uid)] + [os.readlink(name, dir_fd=spaces) for name in ("pid_for_children", "mnt")]))
    if op == "stage":  # Created, mounted and held in the launcher's own directory, where no run principal can rename. Exec is allowed; setuid and devices are not.
        if not admin_only(os.path.dirname(stage)):  # Exclusive creation: only the provisioner can make or replace a name in this parent.
            raise OSError("the stage parent is not the provisioner's own directory")
        os.mkdir(stage, 0o700)
        made = os.open(stage, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)  # The bare directory this request has just made, held before anything is mounted on its name.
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
    """The one terminal predicate: the lifecycle's outcome and the arbiter's health decision both come from here, and only from records the controller stamped when it received them. Every required record must exist exactly once, name the sealed object where it concerns one, and fall inside its own window of the one cutoff C; at the end every holder must have been seen gone, once, and a wrapper's observed exit must not pass C. Missing, wrong, duplicate and out-of-window records all give "unconfirmed". `final=False` is the same predicate before the holders are closed: the confirmation at C-1 s and the recovery at C-0.25 s."""
    trace, cutoff, sealed, names = evidence.get("trace") or [], evidence.get("cutoff") or 0.0, evidence.get("sealed") or {}, evidence.get("names") or []
    def got(event, role, before=float("inf"), **want):  # The one record of this kind (for a lookup: of this name), received inside its window and carrying every wanted value; None when it is missing, duplicated, late or different.
        found = [note for note in trace if (note.get("event"), note.get("role"), (note.get("reply") or {}).get("path")) == (event, role, want.get("path"))]
        fits = len(found) == 1 and found[0].get("at", before) < before and all((found[0].get("reply") or {}).get(key) == value for key, value in want.items())
        return found[0] if fits else None
    def freed(stage):  # An issued stage is accounted for by its custodian's single affirmed release inside C-3 s, of exactly what that custodian sealed (of nothing, when it acknowledged no seal).
        seals = [(note.get("reply") or {}).get("inventory") for note in trace if (note.get("event"), note.get("role")) == ("seal-stage", stage.get("role")) and (note.get("reply") or {}).get("custody") == "sealed"]
        return got("release", stage.get("role"), cutoff - START, custody="gone", inventory=seals[-1] if seals else None)
    if not cutoff or len(set(names)) != 2:  # Without the cutoff, or without exactly the two distinct names of the publication directory, nothing can be decided.
        return "unconfirmed"
    holders = {*ROLES, *(evidence.get("holders") or ()), *(note.get("role") for note in trace if note.get("event") == "stopped")}  # The roles that always exist, the holders the controller declared, and whoever else left a stop record.
    last = got("released", None, cutoff) or {}
    closed = not final or (
        all(got("stopped", role, cutoff, gone=True) for role in holders)
        and bool(last.get("closed")) and all(mark is True for mark in last["closed"])
        and all(freed(note) for note in trace if note.get("event") == "stage")
        and evidence.get("exit_at", 0.0) <= cutoff)  # At the end, inside the same C: every holder seen gone, every reference the controller issued closed with success, every issued stage released, and the wrapper's observed exit.
    if not any(note.get("event") == "seal" for note in trace):  # Nothing was claimed: the announced name must be observed absent.
        return "idle" if closed and got("absent", "observer", cutoff, path=names[0], absent=True) else "unconfirmed"
    handed = all(got("adopt", role, cutoff - START, id=sealed.get("id")) for role in ("recovery", "publisher"))  # Both handoffs acknowledged with the sealed identity before the permit window closed.
    if closed and handed and len(sealed) == 2 and sealed.get("sha256") == evidence.get("expected") and got("permit", None, cutoff - START) and got("install", "publisher", cutoff - CONFIRM, installed=True) and got("read", "verifier", cutoff - CONFIRM, **sealed) and got("held", "keeper", cutoff - CONFIRM, id=sealed.get("id")) and (not final or got("read", "observer", cutoff, **sealed)):
        return "published"
    limit = cutoff - TAIL
    quiet = [got("stopped", role, limit, gone=True) for role in ROLES[:4]]
    affirmed = [note for note in (got("revoke", role, limit, revoked=True, id=sealed.get("id")) for role in ROLES[:2]) if note]
    if sealed:  # A sealed object needs the affirmed disposition of exactly one contender, for that object, asked only after publisher and verifier were both seen gone; recovery counts only through a handoff it acknowledged. A run whose announced receipt then failed its final observation is revoked, but never healthy.
        undone = len(affirmed) == 1 and all(quiet[2:]) and max(note["at"] for note in quiet[2:]) <= affirmed[0]["at"] and (affirmed[0]["role"] == ROLES[1] or bool(got("adopt", ROLES[0], id=sealed.get("id"))))
    else:
        undone = not got("permit", None)
    return "recovered" if closed and undone and not any((note.get("event"), note.get("role")) == ("read", "observer") for note in trace) and all(quiet) and all(got("absent", "observer", limit, path=name, absent=True) for name in names) else "unconfirmed"
class Lifecycle:
    """Controller and watchdog of one publication directory. This thread only exchanges bounded messages and polls process exits; every file operation, close and lookup runs in an actor it can stop."""
    def __init__(self, directory, reader=None, **fixture):
        self.fixture, self.reader, self.trace, self.outcome, self.cutoff, self.sealed, self.expected, self.handed = fixture, reader, [], "idle", None, {}, None, []
        self.held = held = opened(directory, 0x80, 7) if WINDOWS else os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)  # The controller's own reference: its identity is the object every role must find.
        self.common, self.names, self.owned = dict(dir=str(directory), dir_id=identity(held), fd=None if WINDOWS else held, holds=fixture.get("holds")), [str(Path(directory) / name) for name in (FINAL, TMP)], [held]  # `owned`: every reference the launcher itself opened for this run; all are closed, and each close judged, at the end.
        apart, trusted = dict(user=reader, group=reader, extra_groups=[]) if reader else {}, dict(pass_fds=[] if WINDOWS else [held])
        self.actors = {role: Actor(role, **(apart if role in READERS else trusted)) for role in ROLES}
    def note(self, event, **data):
        self.trace.append(dict(event=event, at=round(now(), 4), **data))
    def evidence(self, **observed):
        return dict(trace=self.trace, cutoff=self.cutoff, sealed=self.sealed, expected=self.expected, names=self.names, holders=sorted(self.actors), **observed)  # `holders`: declared by the controller from the actors it started, so a stop record that is missing cannot go unnoticed.
    def ask(self, role, limit, **message):
        reply = self.actors[role].ask(limit, **self.common, **message)
        if reply and role in ROLES[2:4] and self.fixture.get("tamper") == dict(install="lost", read="late").get(message["op"], 0):  # Mocked observations: a dropped acknowledgment, or a confirmation that only arrives after C-1 s. Kept as late evidence, never used.
            reply = self.actors[role].late.append(dict(mocked=reply))
        self.note(message["op"], role=role, reply=reply)
        return reply or {}
    def ready(self, limit):
        """No role is asked anything unless every one of them is confirmed inside its own owned group. Then every role answers before any permit, and the OS shows the reader roles under a principal it denies each write right in the publication directory, asked one by one."""
        owned, split = all(actor.job for actor in self.actors.values()) and not self.fixture.get("uncontained"), bool(WINDOWS or self.reader)  # The fixture knob mocks a containment that could not be confirmed.
        fine = owned and all((reply := self.ask(role, limit, op="ready")).get("role") == role and (reply.get("denied") == [True] * len(WRITES) or not split or role not in READERS) for role in ROLES)
        fine = fine and all(token_sid(25, int(process._handle)) == "S-1-16-4096" if WINDOWS else self.reader in (None, os.stat(f"/proc/{process.pid}").st_uid) for process in [self.actors[role].process for role in READERS])  # Windows: Low integrity. WSL2: on `run`, the reader UID.
        self.note("ready", fine=fine, owned=owned, readers="os-verified" if split else "same principal: fixture only")
        self.outcome = "idle" if fine else "not_ready" if owned else "uncontained"
        return fine
    def halt(self, role, limit):
        """Stop one actor's whole owned group and observe that the OS shows no process of it left: a dead process holds no handle. Recorded with it, as the controller itself saw them when the stop began: what was still running in the group, and the hold occurrences this actor had entered and not ended. A fixture may mock a slow observation."""
        actor, visible, before = self.actors[role], now() + self.fixture.get("quiesce", {}).get(role, 0), self.actors[role].left()
        signs = dict(actor.signs)  # One snapshot: the pump thread keeps adding to the live record.
        holding = sorted(sign[5:] for sign in signs if sign.startswith("mark:") and "done:" + sign[5:] not in signs)
        with contextlib.suppress(OSError):
            (K.TerminateJobObject(actor.job, 1) if WINDOWS else os.killpg(actor.process.pid, 9)) if actor.job else actor.process.kill()
        while now() < limit and (actor.left() or now() < visible):
            time.sleep(0.002)
        gone = actor.left() == 0 and now() >= visible
        self.note("stopped", role=role, reply=dict(gone=gone, running=before, holding=holding))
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
            granted = granted and self.ask(role, cutoff - START, op="adopt", handle=self.ask("keeper", cutoff - START, op="give", pid=self.actors[role].process.pid).get("handle")).get("id") == sealed["id"]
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
        seen = self.ask("observer", limit, op="read", path=self.names[0], text=True) if self.outcome == "published" else self.sealed  # The reader role's one open yields identity, digest and the very bytes that are later delivered to the caller.
        if any(seen.get(key) != value for key, value in self.sealed.items()):
            self.recover(limit)
        if self.outcome == "idle":
            self.ask("observer", limit, op="absent", path=self.names[0])
        self.ask("keeper", min(limit, now() + SLICE), op="close")
        for role in [role for role in self.actors if role not in {note.get("role") for note in self.trace if note["event"] == "stopped"}]:
            self.halt(role, limit)
        self.note("released", closed=[bool(K.CloseHandle(handle)) for handle in self.owned + [actor.job for actor in self.actors.values()] if handle] if WINDOWS else [os.close(handle) is None for handle in self.owned])  # Every reference the launcher opened for this run (publication directory, run region) and every Job handle, closed last; each result is recorded and judged.
        result, late = self.evidence(**observed), {role: actor.late for role, actor in self.actors.items() if actor.late}
        self.outcome = judge(result) if self.outcome in HEALTHY else self.outcome
        held = sorted({hold.split("#")[0] for note in self.trace if note["event"] == "stopped" for hold in note["reply"]["holding"]})  # Hold points with an occurrence that was entered and had not ended by itself when its actor's forced stop began.
        return dict(result, outcome=self.outcome, held=held, late=late, text=seen.get("text"), signs={sign: at for actor in self.actors.values() for sign, at in actor.signs.items()})
class Channel:
    """The one typed channel to the controller wrapper, created by the launcher. Its peer is identified through the OS."""
    def __init__(self, path, run_id, uid):
        self.lines, self.peer, self.name = queue.Queue(), None, f"wp1663-{run_id}" if WINDOWS else str(path)
        if WINDOWS:
            self.server = Listener(rf"\\.\pipe\{self.name}", family="AF_PIPE")
        else:
            self.server = socket.socket(socket.AF_UNIX)
            self.server.bind(self.name)
            os.chown(self.name, uid, 0)
            self.server.listen(1)
        threading.Thread(target=self.pump, daemon=True).start()
    def pump(self):
        """Off the decision thread: accept one peer, record who the OS says it is, then forward its lines."""
        with contextlib.suppress(OSError, EOFError, ValueError):
            if WINDOWS:
                link, pid = self.server.accept(), D()
                K.GetNamedPipeClientProcessId(H(link.fileno()), ctypes.byref(pid))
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
def supervise(config, run_id, key, forward):
    """Effects start here, after the inflight marker: region, actors, grant, wrapper, publication and the final observation. The evidence it returns names this run and profile and carries the wrapper's observed exit."""
    store = Path(config["store"]).resolve() / f"packet-loop-{run_id}"  # The parent name under which the stage module recognises a stage issued for a run (WSL2: <store>/packet-loop-<run ID>/stage).
    (work := store / "work").mkdir(parents=True)
    region = opened(work, 0x80, 7) if WINDOWS else os.open(work, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)  # Held for the whole run: the grant names this object's ID, and the wrapper must find its run directory directly under it.
    uid, reader = (None, None) if WINDOWS else config["uids"]
    cycle, channel = Lifecycle(store, reader=reader), Channel(store / "channel", run_id, uid)
    cycle.owned.append(region)  # Closed and judged with the controller's other references.
    if not cycle.ready(now() + 30):
        return cycle.outcome, 1, cycle.finish(now() + 5)
    grant, entered = dict(nonce=os.urandom(16).hex(), expires=now() + config.get("run_seconds", 14460), claims=0), {}
    env = dict(os.environ, TEMP=str(work), TMP=str(work), TMPDIR=str(work))
    argv = [config["pwsh"], "-NoProfile", "-File", str(HERE / BUILD[1]), "-ChiPacketLoop", "-ParserGrant", f"{channel.name}|{grant['nonce']}", *forward]
    if WINDOWS:  # The wrapper and everything it starts live in one Job of their own from before the wrapper's first instruction; the final halt of every actor observes that group empty.
        cycle.actors["wrapper"] = wrapper = Actor("wrapper", argv, env=env)
        custodian, peer, principal = "keeper", wrapper.process.pid, str(wrapper.process.pid)
    else:  # The run UID owns its work directory and the lab's isolated checkout copy, which admission proved and the provisioner turns read-only inside the run's namespace. Git therefore needs no trust exception, also in a child that resets its own configuration; the fixture's own settings come from a file the launcher writes.
        (work / ".gitconfig").write_text("[core]\n\tautocrlf = false\n\teol = lf\n\tabbrev = 7\n")
        os.chown(work / ".gitconfig", uid, uid), os.chown(work, uid, uid)
        out, custodian = os.dup(1), "namespace"
        cycle.owned.append(out)
        cycle.actors[custodian] = wrapper = Actor(custodian, pass_fds=[out])
        entered = cycle.ask(custodian, now() + 30, op="enter", uid=uid, stage=str(store / "stage"), checkout=str(HERE.parents[1]), argv=argv, env=dict(env, HOME=str(work), GIT_CONFIG_GLOBAL=str(work / ".gitconfig")), stdout=out)
        peer, principal = (entered.get("pid"), uid), entered.get("principal")
    shown, cutoff, abandoned, late = None, None, False, False
    while wrapper.process.poll() is None and (WINDOWS or "pid" in entered and "exit" not in wrapper.signs) or not channel.lines.empty():
        if cutoff and now() > cutoff and not late:  # The wrapper outlived its own cutoff: stop it (Windows: its whole Job) and record the overrun.
            late = True
            (wrapper.job and K.TerminateJobObject(wrapper.job, 1)) if WINDOWS else os.kill(entered["pid"], 9)
        try:
            request = channel.lines.get(timeout=0.01)
        except queue.Empty:
            continue
        op, live = request.get("op"), grant["claims"] == 1 and now() < grant["expires"]
        if live and cutoff is None and request.get("cutoff"):  # The one cutoff C of stage release, publication and recovery: fixed by the first request that names it, never beyond the 10 s cleanup ceiling whatever the wrapper claims.
            cutoff = min(float(request["cutoff"]), now() + 10)
        if op == "hello":
            fresh = claim(grant, request.get("nonce"), channel.peer, peer)
            reply = dict(run_id=run_id, expires=grant["expires"], principal=principal, region=identity(region), stage=None if WINDOWS else str(store / "stage")) if fresh else dict(error="grant unknown, replayed, expired or claimed by another peer")  # WSL2 names the provisioner's own stage path up front, so a stage that fails half-way is still looked up where it was made.
        elif not live:
            reply = dict(error="no valid grant")
        elif op in ("stage", "seal", "release"):  # Stage work under a named cutoff ends by C-3 s, the last start of publication.
            fields = {key: request.get(key) for key in ("path", "parent", "identity", "ledger")}  # `ledger`: the digest of the writer's own record, which the custodian compares with what it finds.
            reply = cycle.ask(custodian, min(now() + 10, (cutoff or float("inf")) - START), op={"seal": "seal-stage"}.get(op, op), **fields) or dict(error="provisioner did not answer in time")
        elif op == "publish" and cutoff and cycle.cutoff is None:
            shown = cycle.publish(bytes.fromhex(request["data"]), cutoff)
            reply = shown or dict(error=f"publication {cycle.outcome}")
        else:
            abandoned, reply = op == "abandon", {} if op == "abandon" else dict(error="unknown or repeated request")
        with contextlib.suppress(OSError):
            channel.write(json.dumps(dict(reply, seq=request.get("seq"))).encode() + b"\n")
    exited, code = now(), wrapper.process.returncode if WINDOWS else wrapper.signs.get("exit")  # The wrapper's actual exit as this controller observed it, on the one clock: the predicate holds it against C too.
    result = cycle.finish(cutoff or exited + 10, exit_at=exited, run_id=run_id, profile=key, wrapper="wrapper" if WINDOWS else custodian)  # Under the cutoff the wrapper named; a run that never named one gets the 10 s cleanup ceiling from its observed exit, fixed here once. `wrapper`: the holder whose stop record stands for the wrapper's whole group.
    silent = result["outcome"] == "idle" and grant["claims"] and not abandoned  # A claimed grant that ends without a publication or an explicit abandon left no verdict.
    outcome = "uncontained" if not (wrapper.job and (WINDOWS or "pid" in entered)) else "exit_late" if late or bool(cutoff and exited > cutoff) else "silent_exit" if silent else result["outcome"]  # A wrapper whose containment was not confirmed never ran: an explicit failure, not an idle run.
    if outcome == "published":  # Announced here and nowhere earlier: after the final observation, by the launcher that made it. The caller consumes the delivered bytes, which the reader role read through its one open while the keeper still held the object.
        print(f"  biên nhận parser: {shown['path']}", flush=True)
        print(f"  parser receipt verified: {shown['id']} {shown['sha256']}", flush=True)
        print(f"  parser receipt delivered: {(result['text'] or '').encode().hex()}", flush=True)
    return outcome, 1 if code is None else code, dict(result, exit_code=code, outcome=outcome)
def run(forward):
    """Ordinary route. Pin, profile and health are settled before any effect; then one grant, one wrapper and one verdict."""
    try:
        config, seen, pinned, approved, incident = qualified()
        arbiter = Arbiter(approved / "state.json", digest(seen), pinned, incident)
        arbiter.admit()
    except Exception as exc:  # Whatever cannot be proven is a refusal: nothing has been created, granted or started yet.
        print(f"  parser admission: backend_unqualified — {type(exc).__name__}: {exc}", flush=True)
        return 4
    outcome, code, evidence = "unconfirmed", 1, {}
    try:
        outcome, code, evidence = supervise(config, arbiter.run_id, arbiter.key, forward)
    finally:
        print(f"  parser profile: {(health := arbiter.settle(evidence))} — {outcome}; cutoff {evidence.get('cutoff')}", flush=True)  # The caller holds this process's actual exit against the same C, on the same OS counter.
    return code if outcome in HEALTHY and health == "available" else 1
ACK ={"publisher.ack": -1}  # A withheld acknowledgment puts the revocation decision exactly at C-1 s, where the 750 ms window binds.
CASES = {  # name: (fixture knobs, expected outcome, holds that only the forced stop may end; None is unchecked). Seconds; -1 holds until stopped.
    "timely": ({}, "published", []),
    "held-publisher.ready": (dict(holds={"publisher.ready": -1}), "not_ready", ["publisher.ready"]),  # Startup; then stage, publish, acknowledgment, verifier.
    **{f"held-{point}": (dict(holds={point: -1}), "recovered", [point]) for point in ("keeper.seal", "publisher.install", "publisher.ack", "verifier.verify")},
    "self-release": (dict(holds={"verifier.verify": 0.2}), "published", []),  # Control: a hold that ends by itself proves no revocation.
    **{f"mocked-{fake}": (dict(tamper=fake), "recovered", []) for fake in ("id", "digest", "partial", "lost", "late")},  # Other ID, other digest, partial record, lost and late confirmation.
    "exhausted-after-seal": (dict(lead=3.2, holds={"recovery.adopt": 0.3}), "recovered", None),  # Sealed in time, but the handoff outlives C-3 s: no permit.
    "preclaimed": (dict(preclaim=True), "refused", []),
    "mocked-uncontained": (dict(uncontained=True), "uncontained", []),  # Containment of the actors not confirmed: no role is asked anything, and `run` suspends.
    **{f"held-{point}": (dict(tamper="id", holds={point: -1}), "unconfirmed" if point == "observer.absent" else "recovered", [point]) for point in ("recovery.revoke", "keeper.close", "observer.absent")},  # Disposition, final close, lookup.
    "quiesce-450": (dict(holds=ACK, quiesce={"publisher": 0.45}), "recovered", ["publisher.ack"]),  # Each delay alone fits the 750 ms window...
    "close-350": (dict(holds=ACK, quiesce={"keeper": 0.35}), "recovered", ["publisher.ack"]),
    "compound-800": (dict(holds=ACK, quiesce={"publisher": 0.45, "keeper": 0.35}), "unconfirmed", ["publisher.ack"]),  # ...together they do not: red, and `run` suspends.
    "compound-in-window": (dict(holds={**ACK, "keeper.close": 0.1, "observer.absent": 0.1}, quiesce={"publisher": 0.15}), "recovered", ["publisher.ack"]),
    "compound-late": (dict(holds={**ACK, "keeper.close": 0.15, "observer.absent": 0.4}, quiesce={"publisher": 0.3}), "unconfirmed", None),
}
def fixture(directory, payload=b'{"fixture": true}\n', lead=4.0, preclaim=False, **knobs):
    """One lifecycle on a synthetic directory. It measures; it can never admit, pin or unblock anything for `run`."""
    (directory := Path(directory)).mkdir(parents=True, exist_ok=True)
    if preclaim:
        (directory / FINAL).write_bytes(b"prior")
    cycle = Lifecycle(directory, **knobs)
    shown = cycle.publish(payload, now() + lead) if cycle.ready(now() + 5) else None
    return dict(cycle.finish(now() + 5), kind="fixture", shown=shown, mocked=sorted({"tamper", "quiesce", "uncontained"} & set(knobs)))
def qualify(directory, once=False, tamper=None):
    """`qualify-fixture`: raw per-case logs on synthetic resources. Evidence for an auditor, never a pin and never an admission."""
    if once:  # One lifecycle on the given directory with the payload from stdin: the wrapper fixture's publication adapter.
        print(json.dumps(fixture(directory, sys.stdin.buffer.read(), **(dict(tamper=tamper) if tamper else {}))))
        return 0
    red = []
    for name, (knobs, expected, held) in CASES.items():
        result = fixture(Path(directory) / name, **knobs)
        red += [name] if result["outcome"] != expected or held not in (None, result["held"]) else []
        print(json.dumps(dict(result, case=name, expected=expected, expected_held=held)), flush=True)
    print(json.dumps(dict(kind="fixture", platform=platform.platform(), build={name: digest(path.read_bytes()) for name in BUILD if (path := HERE / name).is_file()}, red=red)))
    return 1 if red else 0
def main(command="", target="", *rest):
    """run [wrapper arguments] | qualify-fixture <new directory> | read <path>. No argument, variable or record can move the pin or the grant."""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if command == "read":  # Independent caller readback of an announced name: file ID, SHA-256 and the very text that was hashed, as this process observes them through one open.
        print(json.dumps(perform(dict(role="caller"), dict(op="read", path=target, text=True))))
        return 0
    if command == "qualify-fixture":
        return qualify(target, "--once" in rest, dict(zip(rest, rest[1:])).get("--tamper"))
    return actor(target) if command == "actor" else run([target, *rest] if target else []) if command == "run" else 2

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
