#!/usr/bin/env python3
"""reap.py - chay MOT lenh con trong mot vung chua toan cay, dung duoc ca cay, chung minh khong con hau due.

Windows: Job object (KILL_ON_JOB_CLOSE), lenh con khoi tao o trang thai treo, gan vao job roi moi chay.
POSIX:   PR_SET_CHILD_SUBREAPER tren chinh reap.py; moi hau due mo coi deu nhan reap.py lam cha.
dung: reap.py --timeout S --stdout F --stderr F --report R [--cwd D] -- lenh ...
report (JSON): rc, timed_out, seconds, leftover_killed, remaining_after_kill (phai = 0), platform.
Ma thoat cua reap.py: 0 khi bao cao da ghi va remaining_after_kill == 0; 3 khi con hau due; 2 khi loi doi so.
Chi dung thu vien chuan."""
import json, os, subprocess, sys, time

WIN = os.name == "nt"


def _parse(argv):
    if "--" not in argv:
        raise SystemExit(2)
    i = argv.index("--")
    opts, cmd = argv[:i], argv[i + 1:]
    if len(opts) % 2 or not cmd:
        raise SystemExit(2)
    d = dict(zip(opts[::2], opts[1::2]))
    need = {"--timeout", "--stdout", "--stderr", "--report"}
    if not need <= set(d) or set(d) - need - {"--cwd"}:
        raise SystemExit(2)
    return float(d["--timeout"]), d["--stdout"], d["--stderr"], d["--report"], d.get("--cwd"), cmd


# ------------------------------------------------------------------ Windows
if WIN:
    import ctypes
    from ctypes import wintypes as W
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    ntdll = ctypes.WinDLL("ntdll")

    class _IO(ctypes.Structure):
        _fields_ = [(n, ctypes.c_ulonglong) for n in ("r", "w", "o", "rt", "wt", "ot")]

    class _BASIC(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                    ("LimitFlags", W.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", W.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", W.DWORD), ("SchedulingClass", W.DWORD)]

    class _EXT(ctypes.Structure):
        _fields_ = [("Basic", _BASIC), ("Io", _IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    class _ACCT(ctypes.Structure):
        _fields_ = [("TotalUserTime", ctypes.c_longlong), ("TotalKernelTime", ctypes.c_longlong),
                    ("ThisPeriodTotalUserTime", ctypes.c_longlong), ("ThisPeriodTotalKernelTime", ctypes.c_longlong),
                    ("TotalPageFaultCount", W.DWORD), ("TotalProcesses", W.DWORD),
                    ("ActiveProcesses", W.DWORD), ("TotalTerminatedProcesses", W.DWORD)]

    k32.CreateJobObjectW.restype = W.HANDLE
    k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, W.LPCWSTR]
    k32.SetInformationJobObject.argtypes = [W.HANDLE, ctypes.c_int, ctypes.c_void_p, W.DWORD]
    k32.QueryInformationJobObject.argtypes = [W.HANDLE, ctypes.c_int, ctypes.c_void_p, W.DWORD, ctypes.c_void_p]
    k32.AssignProcessToJobObject.argtypes = [W.HANDLE, W.HANDLE]
    k32.TerminateJobObject.argtypes = [W.HANDLE, W.UINT]
    ntdll.NtResumeProcess.argtypes = [W.HANDLE]

    def _job():
        h = k32.CreateJobObjectW(None, None)
        if not h:
            raise OSError(ctypes.get_last_error(), "CreateJobObjectW")
        info = _EXT()
        info.Basic.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE, KHONG cho breakaway
        if not k32.SetInformationJobObject(h, 9, ctypes.byref(info), ctypes.sizeof(info)):
            raise OSError(ctypes.get_last_error(), "SetInformationJobObject")
        return h

    def _active(h):
        a = _ACCT()
        if not k32.QueryInformationJobObject(h, 1, ctypes.byref(a), ctypes.sizeof(a), None):
            raise OSError(ctypes.get_last_error(), "QueryInformationJobObject")
        return a.ActiveProcesses

    def _start(cmd, cwd, out, err, env):
        job = _job()
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=err, env=env,
                             creationflags=0x4 | 0x200)  # CREATE_SUSPENDED | CREATE_NEW_PROCESS_GROUP
        if not k32.AssignProcessToJobObject(job, int(p._handle)):
            e = ctypes.get_last_error()
            p.kill()
            raise OSError(e, "AssignProcessToJobObject")
        if ntdll.NtResumeProcess(int(p._handle)) != 0:
            p.kill()
            raise OSError(0, "NtResumeProcess")
        return p, job

    def _kill_tree(p, job):
        killed = max(0, _active(job))
        k32.TerminateJobObject(job, 1)
        han = time.monotonic() + 30
        while _active(job) and time.monotonic() < han:
            time.sleep(0.1)
        return killed, _active(job)

# ------------------------------------------------------------------ POSIX
else:
    import signal

    def _subreaper():
        import ctypes
        libc = ctypes.CDLL(None, use_errno=True)
        if libc.prctl(36, 1, 0, 0, 0) != 0:  # PR_SET_CHILD_SUBREAPER
            raise OSError(ctypes.get_errno(), "PR_SET_CHILD_SUBREAPER")

    def _descendants(root):
        ppid = {}
        for d in os.listdir("/proc"):
            if not d.isdigit():
                continue
            try:
                with open(f"/proc/{d}/stat", "rb") as f:
                    s = f.read().decode("utf-8", "replace")
                ppid[int(d)] = int(s[s.rindex(")") + 2:].split()[1])
            except (OSError, ValueError, IndexError):
                pass
        out, todo = set(), [root]
        while todo:
            x = todo.pop()
            for c, pp in ppid.items():
                if pp == x and c not in out:
                    out.add(c)
                    todo.append(c)
        return out

    def _reap_zombies():
        while True:
            try:
                pid, _ = os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                return
            if pid == 0:
                return

    def _start(cmd, cwd, out, err, env):
        _subreaper()
        return subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=err, env=env,
                                start_new_session=True), None

    def _kill_tree(p, job):
        me, killed = os.getpid(), set()
        for _ in range(200):
            ds = _descendants(me)
            if not ds:
                break
            for x in ds:
                try:
                    os.kill(x, signal.SIGKILL)
                    killed.add(x)
                except ProcessLookupError:
                    pass
            time.sleep(0.05)
            _reap_zombies()
        return len(killed), len(_descendants(me))


def main(argv):
    timeout, so, se, rep, cwd, cmd = _parse(argv)
    t0, rc, timed_out = time.monotonic(), None, False
    with open(so, "wb") as out, open(se, "wb") as err:
        p, job = _start(cmd, cwd, out, err, os.environ.copy())
        try:
            rc = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
        killed, remaining = _kill_tree(p, job)  # LUON chay: ca het gio lan ca hau due mo coi sau khi con chinh thoat
        # Het gio: rc LUON la None. Khong doc p.wait() sau khi giet - tren POSIX bo gom zombie co the da thu hoi con
        # chinh va Popen tra 0 khi ECHILD, tuc mot ca het gio se hien nhu rc=0.
    r = dict(rc=rc, timed_out=timed_out, seconds=round(time.monotonic() - t0, 3), leftover_killed=killed,
             remaining_after_kill=remaining, platform="windows" if WIN else "posix")
    with open(rep, "w", encoding="utf-8") as f:
        json.dump(r, f, sort_keys=True)
    return 0 if remaining == 0 else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
