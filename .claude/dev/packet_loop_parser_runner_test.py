"""Fixture cases for the parser runner: admission and health on a synthetic lab with mocked OS observations, the grant, the native lifecycle matrix, and the
health ledger (`tc-*`) on a simulated file system, object identity and monotonic clock.
Run `python -I -B packet_loop_parser_runner_test.py`: every case, raw lifecycle logs, exit 0 only when every case holds.
Run `python -I -B packet_loop_parser_runner_test.py --chon <ID,...>`: exactly those ledger cases, `ok  <ID>` or `FAIL  <ID>: <assertion>` each, then one line
with the set that ran and its SHA-256 (names in order, each followed by LF, UTF-8). An unknown ID is RC 2; in this mode `runner.fixture` and `runner.qualify`
raise, and reaching either is RC 3. Everything lives in one temporary directory or in memory; no protected lab location, real profile, service or checkout
file is read or written, no ACL or attribute is changed on a real object, and nothing printed here is an admission."""
import contextlib
import errno
import hashlib
import importlib.util
import io
import itertools
import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
def load(name):
    """Load a module beside this file by path, before any other import of it: under `-I` this directory is not on `sys.path`."""
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
writer = load("packet_loop_markdown_stage")
runner = load("packet_loop_parser_runner")
runner.admin_only = lambda target, extra=(): "loose" not in str(target)  # Mocked defensive observation: only paths named "loose" are writable by others.
if not runner.WINDOWS:
    EUID, CHOWN, runner.os.geteuid = runner.os.geteuid, runner.os.chown, lambda: 0  # Mocked: the synthetic lab is "run" by the administrative identity. No privileged call is reached here.
MOCK = dict(platform="Windows-amd64", filesystem="NTFS:00000000:3") if runner.WINDOWS else dict(platform="Linux-x86_64", release="6.6.87.2-microsoft-standard-WSL2", filesystem="ext4:0000000000000000", checkout="uid:1000")  # Mocked observation of a supported host, so that these cases do not depend on where they run. A lab's own "observed" entry replaces parts of it for that lab only.
MOCK["source"] = ["c" * 40, "d" * 40]  # Mocked too: a readable commit and tree without uncommitted changes.
def observe(config, pinned):
    """The synthetic observation, handed to `qualified(observe=...)` as a parameter. The module's own `profile` is never replaced."""
    seen = dict(algorithm="sha256", release="r", host="h", build={name: "b" * 64 for name in runner.BUILD}, checkout=None, config=runner.digest(config), provisioner="p", approval=pinned)
    seen.update(MOCK)
    seen.update(config.get("observed", {}))
    return seen
REFUSED = {  # case: (what differs from the approved lab or from the supported host, text the refusal must carry)
    "wrong record hash": (dict(digest="0" * 64), "owner-confirmed digest"), "fixture-only output": (dict(record=dict(kind="fixture")), "fixture output"),
    "no audited receipts": (dict(record=dict(receipts=[])), "audited receipts"), "expired approval": (dict(record=dict(not_after=0)), "expired"),
    "other helper build": (dict(build={}), runner.REASONS[6]), "other OS release": (dict(release="other"), "['release']"), "other filesystem": (dict(filesystem="other"), "['filesystem']"),
    "other provisioner rights": (dict(provisioner="other"), "['provisioner']"), "loose authority": ({}, runner.REASONS[1]), "missing pin": (dict(unpin=True), "record.json"),
    "unreadable registry": (dict(state="{"), "rách"), "suspended registry": (dict(state='{"state": "suspended"}'), "HONG"), "other architecture, approved as observed": (dict(observed=dict(platform=MOCK["platform"].split("-")[0] + "-arm64")), "unsupported profile"),
    **({"removable exFAT volume, approved as observed": (dict(observed=dict(filesystem="exFAT:00000000:2")), "unsupported profile")} if runner.WINDOWS else {"kernel that is not WSL2": (dict(observed=dict(release="6.8.0-generic")), "unsupported profile"), "store on 9p": (dict(observed=dict(filesystem="9p")), "unsupported profile"), "one identity for both roles": (dict(uids=[1000, 1000]), "unsupported profile"), "root as a run identity": (dict(uids=[0, 1000]), "unsupported profile")}),
    "missing build member, approved as observed": (dict(observed=dict(build=dict.fromkeys(runner.BUILD))), "lacks a pinned build member"),
    "uncommitted change in the checkout, approved as observed": (dict(observed=dict(source=[])), "unsupported profile"),
    **({} if runner.WINDOWS else {"checkout owned by another identity, approved as observed": (dict(observed=dict(checkout="uid:0")), "unsupported profile")}),
}
def LabFs(approved):
    """The simulated ledger layer of a synthetic lab on disk: pin and digest are the lab's real files in its temporary directory; entries, lock, marks and rights stay simulated (no real flag or ACL is set). Built at call time, after the simulated layer below is defined."""
    class Layer(FakeFs):
        def read_pin(self):
            self.note("read_pin")
            record, pinned = approved / "record.json", approved / "digest"
            return (record.read_bytes() if record.is_file() else None), (pinned.read_bytes() if pinned.is_file() else None)
        def install_pin(self, data):
            self.note("install_pin")
            (approved / "record.json").write_bytes(data)
    layer = Layer("windows" if runner.WINDOWS else "posix")
    layer.path = approved / "so-sim"
    layer.prepare()
    return layer
class Site:
    """A synthetic lab: launch.json, pin and digest on disk, the health ledger simulated. The clock starts before any real counter reading, so evidence a native lifecycle stamped later still falls after admission."""
    def __init__(self, launch, approved, config):
        self.launch, self.approved, self.config, self.fs, self.clock = launch, approved, config, LabFs(approved), Clock(1.0)
        self.clock.fs = self.fs
    def key(self):
        return runner.so_key(observe(self.config, None))
    def ledger(self):
        return runner.So(self.fs, self.key(), self.clock)
    def candidate(self, **change):
        old = json.loads((self.approved / "record.json").read_bytes())
        names = [int(name[:12]) for name in self.fs.objs if runner.ENTRY.fullmatch(name)]
        data = dict(old, the_he=old["the_he"] + 1, incident=max(names, default=0), so_id=self.fs.dir_id)
        data.update(change)
        return runner.canon(data)
    def approve(self, candidate):
        """The owner approves a candidate: its SHA-256 goes into the digest file. Nothing is installed."""
        (self.approved / "digest").write_bytes(runner.digest(candidate).encode())
def lab(root, record=None, digest=None, state=None, unpin=False, marker=None, uids=(1000, 1001), observed=None, **profile):
    """A synthetic approved profile as an operator would place it, its ledger provisioned (`KHOI`). Keywords change what the owner approved, what the ledger holds (`state`: "{" leaves a torn entry last, a suspended state leaves a run suspended), the two run identities or what the host is observed to be. `marker` is accepted for the inherited call sites and carries no meaning in the append-only ledger."""
    approved, config = root / ("wp1663-approved" if runner.WINDOWS else "approved"), dict(lab=str(root), store=str(root), uids=list(uids), pwsh="pwsh", observed=observed or {}, du_tru_giay=5, run_seconds=1e9)
    approved.mkdir(parents=True, exist_ok=True)
    seen = observe(config, None)
    approved_profile = {key: value for key, value in seen.items() if key != "approval"}
    approved_profile.update(profile)
    data = runner.canon(dict(dict(kind="approved", receipts=["audit"], not_after=time.time() + 600, profile=approved_profile, so_key=runner.so_key(seen), the_he=1, incident=0, so_id="DIR-1"), **(record or {})))
    pinned = digest or runner.digest(data)
    for path, text in ((root / "launch.json", json.dumps(config).encode()), (approved / "record.json", None if unpin else data), (approved / "digest", pinned.encode())):
        path.unlink(missing_ok=True) if text is None else path.write_bytes(text)  # `unpin`: the approved record is missing.
    site = Site(root / "launch.json", approved, config)
    if not unpin and digest is None:
        tried(site.ledger().cap_ban, data)
    if state == "{":
        site.fs.objs[named(max([int(name[:12]) for name in site.fs.objs if runner.ENTRY.fullmatch(name)], default=0) + 1)] = Obj("OBJ-rach", b"{")
    elif state:
        tried(lambda: (site.ledger().admit(run_id(0xD4), 1e9, 5.0, site.fs.boot), site.ledger().tam_dung(run_id(0xD4))))
    return root / "launch.json", site
class Admitted:
    """One admitted run on a synthetic lab: the ledger, its run ID, C and D."""
    def __init__(self, site, so, run, C, D):
        self.site, self.so, self.run_id, self.C, self.D, self.key = site, so, run, C, D, so.key
        self.deadline = C - D
RUNS = itertools.count(0x100)
def last_role(site):
    """The role of the last entry of a lab's simulated ledger, read from its bytes; "rách" for a torn one."""
    last = max(int(name[:12]) for name in site.fs.objs if runner.ENTRY.fullmatch(name))
    obj = site.fs.objs[named(last)]
    entry = runner.parsed(last, bytes(obj.data), obj.id, obj.marked)
    return runner.role_of(entry.data) if entry.data else "rách"
def admit(launch, site):
    """The `run` admission path up to the durable inflight entry: `qualified` on the synthetic lab, then the same admission `run` uses. Returns the admitted run, or the refusal text."""
    try:
        site.clock.t = 1.0  # Before every counter reading a native lifecycle may have stamped.
        qualification = runner.qualified(launch, observe=observe)
        run = run_id(next(RUNS))
        so, C, D, inflight = runner.admission(qualification, mark(1e9), run, site.fs, site.clock)
        return Admitted(site, so, run, C, D)
    except Exception as exc:
        return f"{type(exc).__name__}: {exc}"
def bound(admitted, base):
    """Mocked binding of real fixture records to an admitted run: its run ID, ledger key and run deadline C − D, an exit inside the cutoff, one accepted claim before any role, readers of another principal, a worker probe where the fixture had none, and the wrapper role of this platform as a declared holder that entered, was seen stopped and whose reference was closed. Only a supervised lab run produces these for real."""
    text = json.dumps(base)
    if base.get("outcome") == "published":  # The receipt names its run inside the sealed bytes: the fixture's own payload is replaced by one that names this run, with its digest, everywhere at once.
        data = payload(admitted.run_id)
        text = text.replace(base["hex"], data.hex()).replace(base["sealed"]["sha256"], runner.digest(data))
    evidence = json.loads(text)
    role, trace, last = "wrapper" if runner.WINDOWS else "namespace", evidence["trace"], evidence["trace"][-1]
    trace.insert(-1, dict(event="stopped", role=role, at=last["at"], reply=dict(gone=True, running=0, holding=[], released=[])))
    last["refs"].append("job:wrapper" if runner.WINDOWS else "stdout")
    last["closed"].append(True)
    trace[:0] = [dict(event="enter", role="namespace", at=trace[0]["at"], reply=dict(pid=77, rights=[True] * base["cells"]["namespace"], principal="p", seq=1))] * (not runner.WINDOWS) + [dict(event="claim", fresh=True, at=trace[0]["at"])]
    for entry in trace:  # A fixture on POSIX has one principal; a run never has, so what its lowered roles would have measured is mocked with the rest.
        if entry["event"] == "ready" and "fine" in entry:
            entry.update(readers="os-verified")
        elif entry["event"] == "ready" and entry["role"] in runner.LOWERED:
            entry["reply"].update(denied=[True] * evidence["cells"][entry["role"]])
    if "worker" not in evidence["holders"]:  # The matrix on POSIX has no worker probe either; a run always has.
        place = next(index for index, entry in enumerate(trace) if "fine" in entry)
        trace.insert(place, dict(event="ready", role="worker", at=trace[place]["at"], reply=dict(role="worker", pid=78, wrote=True, denied=[True] * evidence["cells"]["worker"], seq=1)))
        trace.insert(-1, dict(event="stopped", role="worker", at=last["at"], reply=dict(gone=True, running=0, holding=[], released=[])))
        last["refs"].append("region")
        last["closed"].append(True)
        evidence["receivers"].update(worker=78)
        evidence["roots"].update(worker=78)
        evidence["holders"].append("worker")
    evidence["holders"].append(role)
    evidence.update(roots={**evidence["roots"], role: 79}, trace=[dict(entry, n=index) for index, entry in enumerate(trace, 1)], run_id=admitted.run_id, profile=admitted.key, deadline=admitted.deadline, exit_at=float(trace[finish_idx(trace)]["at"]), exit_code=0, wrapper=role)
    return evidence
def settled(admitted, evidence, late=0.0, confirm=None):
    """Settle on the lab's clock 0.2 s before the evidence's own cutoff, or `late` seconds later: the records were stamped by an earlier lifecycle, and the ledger holds `quyet_luc` against that same cutoff. Returns "settling", "suspended" (the unhealthy branch) or the refusal text."""
    admitted.site.clock.t = (evidence.get("cutoff") or 0.0) - 0.2 + late
    try:
        state = admitted.so.settle(admitted.run_id, evidence, evidence.get("cutoff"))  # Mocked: the H the stamping lifecycle fixed is the cutoff it exported; a record without one has no fixed H.
        return "settling" if state[0] == "settling" else "suspended"
    except (runner.Refused, runner.Late, OSError) as exc:
        return f"{type(exc).__name__}: {exc}"
def returned(admitted, site, evidence, late=0.0, run=None, hook=None):
    """The caller's step: `confirm` of that run (or `run`) on the same clock, 0.15 s before the cutoff or `late` seconds later. True only when `available` was written; `hook` mocks a write whose flush returns after H."""
    site.clock.t = evidence["cutoff"] - 0.15 + late if late != 0.15 else float(mark(evidence["cutoff"]))  # `late=0.15` means H itself, as the ledger writes it: the sum above, or the raw cutoff, can fall just below that mark.
    if hook:
        site.fs.hooks[("flush", named(max(int(name[:12]) for name in site.fs.objs if runner.ENTRY.fullmatch(name)) + 1))] = hook
    try:
        site.ledger().confirm(run or admitted.run_id, admitted.C)
        return True
    except (runner.Refused, runner.Late, OSError):
        return False
    finally:
        site.fs.hooks.clear()
def completed(admitted, site, evidence):
    """After `available`: `chot`, `xac` with its receipt, `ket` with the final receipt, all inside the run's own cutoff, then admission from disk."""
    so, run, H = site.ledger(), admitted.run_id, evidence["cutoff"]
    st = next(runner.parsed(seq, bytes(site.fs.objs[named(seq)].data), site.fs.objs[named(seq)].id, True) for seq in sorted((int(name[:12]) for name in site.fs.objs if runner.ENTRY.fullmatch(name)), reverse=True) if json.loads(bytes(site.fs.objs[named(seq)].data)).get("kind") == "settling")
    available = max(int(name[:12]) for name in site.fs.objs if runner.ENTRY.fullmatch(name))
    decided = float(st.data["quyet_luc"])
    moc = json.dumps(dict(settling=runner.settling_line(st.data), tick_doc=mark(decided + 0.01)))
    site.clock.t = H - 0.14
    so.chot(run, admitted.C, available, runner.digest(bytes(site.fs.objs[named(available)].data)), moc)
    obj = site.fs.objs[named(available + 1)]
    ben = runner.parsed(available + 1, bytes(obj.data), obj.id, obj.marked)
    ticks = [mark(decided + step) for step in (0.02, 0.03, 0.04, 0.05)]
    slip = dict(run_id=run, C=mark(admitted.C), H=st.data["H"], moc=runner.digest(moc.encode()), chot=dict(rc=0, xa=True, dong=runner.chot_line(ben, st.data["H"]), tick_doc=ticks[0], tick_thoat=ticks[1], tick_xa=ticks[2], tick_dung=ticks[3], con_ms=(us(st.data["H"]) - us(ticks[0])) // 1000))
    site.clock.t = H - 0.1
    state, _, seq, closing, after = so.xac(run, admitted.C, slip)
    xac_entry, xong_entry = [runner.parsed(number, bytes(site.fs.objs[named(number)].data), site.fs.objs[named(number)].id, True) for number in (seq, closing)]
    ticks = [mark(float(after) + step) for step in (0.001, 0.002, 0.003, 0.004)]
    final = dict(run_id=run, C=mark(admitted.C), H=st.data["H"], xac=dict(rc=0, xa=True, dong=runner.xac_line(xac_entry, xong_entry), tick_doc=ticks[0], tick_thoat=ticks[1], tick_xa=ticks[2], tick_dung=ticks[3], con_ms=(us(st.data["H"]) - us(ticks[0])) // 1000))
    so.ket(run, admitted.C, final)
    with site.fs.lock():
        site.ledger().health()
    return True
def custody(root, before=None, after=None, seal=True, ledger=True):
    """One native keeper custody round on inert files (Windows). The keeper creates and holds the stage; this process plays the writer and records its ledger the way the stager does; `before` spoils the stage ahead of the seal and `after` behind it. Returns the seal reply, the release reply, what the stage holds at the end (None once it is gone) and what it held just before the release."""
    (stage := root / f"packet-loop-{'0' * 32}" / "stage").parent.mkdir(parents=True)
    keeper, ask = dict(role="keeper"), lambda op, **more: runner.perform(keeper, dict(more, op=op, path=str(stage)))
    grant = dict(region=str(root), region_id=runner.identity(runner.opened(root, 0x80, 7)), parent=runner.identity(runner.opened(stage.parent, 0x80, 7)))  # What the launcher grants: the region object it holds, and the run directory the peer named inside it.
    if not all(isinstance(tried(ask, "stage", **dict(grant, **{wrong: "00"})), OSError) for wrong in ("region_id", "parent")) or any(stage.parent.iterdir()):  # Negative control of every round, before its own stage exists: under another region object, or another run directory, the keeper refuses before it creates anything.
        raise OSError("the keeper did not refuse an object outside the grant, or made something under it")
    issued = ask("stage", **grant)["identity"]
    with writer.held(stage / "nested", new=True) as (_, nested, _):  # The stager's own creating call, held as the stager holds it while it writes below.
        for name in ("member", "nested/inner"):
            (stage / name).write_bytes(name.encode())
    record = writer.custody({"nested": [nested, None], **{name: [writer.member_id((stage / name).stat()), writer.digest(name.encode())] for name in ("member", "nested/inner")}})  # The directory by the object ID its creating call returned, as the stager records each one it makes: the keeper must read the same ID from its own handle.
    if before:
        before(stage)
    sealed = ask("seal-stage", identity=issued, ledger=record) if seal else {}
    if after:
        after(stage)
    held =sorted(path.relative_to(stage).as_posix() for path in stage.rglob("*"))
    released = ask("release", identity=issued, **(dict(ledger=record) if ledger else {}))
    left = sorted(path.relative_to(stage).as_posix() for path in stage.rglob("*")) if stage.exists() else None
    ask("close")
    return sealed, released, left, held
def tried(step, *given, **named):
    """A setup step that must not end the run: its result, or the exception it raised, as a value. The case that owns the setup prints that failure; every case that depends on it fails on the value and is still reported."""
    try:
        return step(*given, **named)
    except Exception as exc:
        return exc
# ---- Health ledger cases (`tc-*`): a simulated file system, object identities and monotonic clock. No real file, ACL or flag is touched.
class Died(BaseException):
    """A simulated process death at a boundary: nothing after it runs in that process, and nothing catches it as an ordinary error."""
class Forbidden(BaseException):
    """`runner.fixture` or `runner.qualify` reached in `--chon` mode."""
class Clock:
    """The simulated monotonic counter: it stands, jumps, or follows a script of readings; every reading is logged with whether the ledger lock was held."""
    def __init__(self, t=10.0, fs=None):
        self.t, self.script, self.fs = t, [], fs
    def __call__(self):
        if self.script:
            self.t = self.script.pop(0)
        if self.fs:
            self.fs.log.append(("clock", None, self.t, self.fs.locked))
        return self.t
class Obj:
    """One simulated object: bytes, identity (new on every creation, kept when only a name goes) and the commit mark."""
    def __init__(self, oid, data=b"", marked=False):
        self.id, self.data, self.marked = oid, bytearray(data), marked
class FakeFs:
    """The ledger's file system layer, simulated. Every call is logged as (op, name, details..., lock held); `writes` plans the results of the next writes; `hooks[(op, name or "*")]` runs at that call and may raise, kill the process or move the clock; Windows ACLs and POSIX flags with their errno are simulated, including the rights of an open handle against a later open."""
    WRITE = 0x40000000 | 0x100 | 0x100000
    def __init__(self, platform="posix"):
        self.platform, self.objs, self.log, self.handles = platform, {}, [], {}
        self.ids, self.hids = itertools.count(1), itertools.count(1)
        self.dir_id, self.locked, self.current = "DIR-1", False, None
        self.pin, self.writes, self.hooks, self.corrupt, self.mark_noop = [None, None], [], {}, set(), False
        self.dir_denied = {bit for _, bit in runner.WIN_DIR_DENIED}
        self.entry_denied = {bit for _, bit in runner.WIN_ENTRY_DENIED}
        self.dir_flags, self.immutable, self.boot = runner.FS_APPEND_FL, True, "boot-1"
        self.probes = dict(create=0, seal=0, unlink=errno.EPERM, rename=errno.EPERM, append=errno.EPERM)
    def note(self, op, name=None, *more):
        self.log.append((op, name, *more, self.locked))
    def fire(self, op, name):
        for key in ((op, name), (op, "*")):
            if key in self.hooks:
                self.hooks[key](self, name)
    def prepare(self):
        self.note("prepare")
        self.objs.setdefault("khoa", Obj("KHOA-1"))
    @contextlib.contextmanager
    def lock(self):
        if self.locked:
            raise AssertionError("khóa lồng nhau")
        self.note("lock", "khoa", self.objs["khoa"].id)
        self.locked = True
        try:
            yield self.objs["khoa"].id
        finally:
            self.locked = False
            self.note("unlock", "khoa")
    def list(self):
        self.note("list")
        return sorted(self.objs)
    def handle(self, name, kind, access):
        number = next(self.hids)
        self.handles[number] = (name, self.objs[name], kind, access)
        return number
    def create(self, name):
        self.note("create", name, self.WRITE)
        self.fire("create", name)
        if name in self.objs:
            raise FileExistsError(name)
        self.objs[name], self.current = Obj(f"OBJ-{next(self.ids)}"), name
        return self.handle(name, "tao", self.WRITE)
    def write(self, handle, data):
        name, obj = self.handles[handle][:2]
        plan = self.writes.pop(0) if self.writes else len(data)
        self.note("write", name, plan if isinstance(plan, int) else type(plan).__name__)
        self.fire("write", name)
        if isinstance(plan, BaseException):
            raise plan
        obj.data += data[:max(plan, 0)]
        return plan
    def flush(self, handle):
        self.note("flush", self.handles[handle][0], self.handles[handle][2])
        self.fire("flush", self.handles[handle][0])
    def sync_dir(self):
        self.note("sync_dir", self.current)
        self.fire("sync_dir", self.current)
    def open_read(self, name):
        self.note("open_read", name, 0x80000000)
        self.fire("open_read", name)
        if name not in self.objs:
            raise FileNotFoundError(name)
        return self.handle(name, "doc", 0x80000000)
    def read(self, handle):
        name, obj = self.handles[handle][:2]
        self.note("read", name)
        self.fire("read", name)
        data = bytes(obj.data)
        return data[:-1] + bytes([data[-1] ^ 1]) if name in self.corrupt and data else data
    def identity(self, handle):
        self.note("identity", self.handles[handle][0])
        return self.handles[handle][1].id
    def mark(self, handle):
        name, obj, kind, access = self.handles[handle]
        self.note("mark", name, kind)
        self.fire("mark", name)
        if kind != "tao" or not access & 0x100:
            raise PermissionError(errno.EACCES, f"handle {kind} không có FILE_WRITE_ATTRIBUTES")
        if not self.mark_noop:
            obj.marked = True
    def marked(self, handle):
        name, obj = self.handles[handle][:2]
        self.note("marked", name)
        self.fire("marked", name)
        return obj.marked
    def close(self, handle):
        name, _, kind, _ = self.handles.pop(handle)
        self.note("close", name, kind)
    def dir_identity(self):
        self.note("dir_identity")
        return self.dir_id
    def try_open(self, name, access):
        result = "denied" if access in (self.entry_denied if name else self.dir_denied) else "opened"
        self.note("try_open", name, access, result)
        return result
    def flags(self, name):
        self.note("flags", name)
        if name is None:
            return self.dir_flags
        return runner.FS_IMMUTABLE_FL if self.objs[name].marked and self.immutable else 0
    def probe(self, step, name, other=None, noreplace=False):
        self.note("probe", name, step, other, noreplace, other in self.objs if other else None)
        code = self.probes[step]
        if code == 0 and step == "create":
            self.objs[name] = Obj(f"OBJ-{next(self.ids)}")
        elif code == 0 and step == "seal":
            self.objs[name].marked = True
        elif code == 0 and step == "unlink":
            self.objs.pop(name, None)
        elif code == 0 and step == "rename":
            self.objs[other] = self.objs.pop(name)
        return code
    def read_pin(self):
        self.note("read_pin")
        return tuple(self.pin)
    def install_pin(self, data):
        self.note("install_pin")
        self.pin[0] = data
    def boot_id(self):
        return self.boot
    def reopen_mark(self, name):
        """Outside the ledger: a later open of an entry with FILE_WRITE_ATTRIBUTES once its creating handle has closed (Windows ACE)."""
        self.note("reopen", name, 0x100)
        return "denied" if 0x100 in self.entry_denied else "opened"
    def remove(self, name):
        """Outside the ledger: dropping a name in place, as a tail cut would."""
        protected = 0x10000 in self.entry_denied if self.platform == "windows" else bool(self.dir_flags & runner.FS_APPEND_FL or (self.objs[name].marked and self.immutable))
        self.note("remove", name, protected)
        if protected:
            raise PermissionError(errno.EPERM, name)
        del self.objs[name]
    def copy_back(self, names):
        """Outside the ledger: a restore from a copy makes new objects with the same bytes and marks."""
        for name in names:
            old = self.objs[name]
            self.objs[name] = Obj(f"OBJ-{next(self.ids)}", bytes(old.data), old.marked)
PROFILE = dict(algorithm="sha256", platform="Linux-x86_64", source=["c" * 40, "d" * 40], build={"x": "b" * 64})
KEY = runner.so_key(PROFILE)
mark, us = runner.mark, runner.us
def named(seq):
    return f"{seq:012d}.json"
def need(fine, message):
    if not fine:
        raise AssertionError(message)
def refusal(step, *given, **named_args):
    """The refusal or failure text of a step, None when it went through."""
    try:
        step(*given, **named_args)
    except (runner.Refused, runner.Late, OSError) as exc:
        return f"{type(exc).__name__}: {exc}"
    return None
def heard(step, *given, **named_args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = step(*given, **named_args)
    return rc, out.getvalue()
def said(step, *given, **named_args):
    rc, out = heard(step, *given, **named_args)
    return rc, out.strip()
@contextlib.contextmanager
def patched(owner, attribute, value):
    old = getattr(owner, attribute)
    setattr(owner, attribute, value)
    try:
        yield
    finally:
        setattr(owner, attribute, old)
def nested(data, path, value):
    *head, last = path.split(".")
    for key in head:
        data = data[key]
    if value is KeyError:
        data.pop(last, None)
    else:
        data[last] = value
oid = lambda byte, platform="posix": byte * (24 if platform in ("windows", True) else 16)
REF, CHA = oid("0A"), oid("0C")
D64 = "d" * 64  # The inventory of a sealed stage.
def payload(run, cleanup=True):
    return json.dumps(dict(cleanup=cleanup, run_id=run)).encode()
PIDS = dict(recovery=11, keeper=12, publisher=13, verifier=14, observer=15, worker=16)  # The process that was proven to be each role.
NAMES = ["/sim/receipt.json", "/sim/receipt.tmp"]
STAGE = dict(posix="/sim/stage", windows=f"/sim/work/packet-loop-{'0' * 32}/stage")
r = lambda event, role=None, /, **reply: dict(event=event, role=role, reply=reply)
gave = lambda role, **adopted: [r("give", "keeper", handle=7, to=PIDS[role]), r("adopt", role, **adopted) if adopted else dict(event="adopt", role=role, reply=None)]
took, gone = (lambda role, p="posix": gave(role, id=oid("0A", p), pid=PIDS[role])), (lambda role: r("stopped", role, gone=True, running=1, holding=[], released=[]))
tried_out = lambda sealed, p="posix", **read: [dict(event="permit"), r("install", "publisher", installed=True), r("read", "verifier", **{**sealed, **read}), r("held", "keeper", id=oid("0A", p), pid=PIDS["keeper"])]
undone = lambda *asked, refs, object, p="posix": [gone("publisher"), gone("verifier"), *asked, r("close", "keeper", refs=refs, object=object, made=None if object == "none" else oid("0A", p), closed=[True] * len(refs)), gone("recovery"), gone("keeper"), *(r("absent", "observer", path=name, absent=True, note="vắng") for name in NAMES), dict(event="recovery", outcome="recovered", left_ms=9)]
seal, revoke = (lambda sealed, p="posix", **more: r("seal", "keeper", **sealed, dir=oid("0C", p), ms=[1], **more)), (lambda role, **reply: r("revoke", role, **reply))
TOLD = {"idle": lambda x, p: [dict(event="abandon"), *(r("absent", "observer", path=name, absent=True, note="vắng") for name in NAMES)], "published": lambda x, p: [seal(x, p), *took("recovery", p), *took("publisher", p), *tried_out(x, p), r("read", "observer", **x)], "recovered": lambda x, p: [seal(x, p), *took("recovery", p), *took("publisher", p), *tried_out(x, p, id=oid("00", p)), *undone(revoke("recovery", revoked=True, id=oid("0A", p)), refs=["kept", "dir"], object="held", p=p)],
        "keeper-thay": lambda x, p: [seal(x, p), *took("recovery", p), *took("publisher", p), *tried_out(x, p, id=oid("00", p)), *undone(dict(event="revoke", role="recovery", reply=None), revoke("keeper", revoked=True, id=oid("0A", p)), refs=["dir"], object="gone", p=p)], "het-cua": lambda x, p: [seal(x, p), *took("recovery", p), *took("publisher", p), *undone(revoke("recovery", revoked=True, id=oid("0A", p)), refs=["kept", "dir"], object="held", p=p)],
        "tu-choi-recovery": lambda x, p: [seal(x, p), dict(event="handoff", role="recovery", refused=15), *undone(revoke("keeper", revoked=True, id=oid("0A", p)), refs=["dir"], object="gone", p=p)], "tu-choi-publisher": lambda x, p: [seal(x, p), *took("recovery", p), dict(event="handoff", role="publisher", refused=15), *undone(revoke("recovery", revoked=True, id=oid("0A", p)), refs=["kept", "dir"], object="held", p=p)],
        "recovery-im": lambda x, p: [seal(x, p), *gave("recovery"), *undone(revoke("keeper", revoked=True, id=oid("0A", p)), refs=["dir"], object="gone", p=p)], "publisher-im": lambda x, p: [seal(x, p), *took("recovery", p), *gave("publisher"), *undone(revoke("recovery", revoked=True, id=oid("0A", p)), refs=["kept", "dir"], object="held", p=p)],
        "sai-byte": lambda x, p: [seal(dict(x, sha256="e" * 64), p), *undone(revoke("keeper", revoked=True, id=oid("0A", p)), refs=["dir"], object="gone", p=p)], "chua-niem": lambda x, p: [dict(event="seal", role="keeper", reply=None), *undone(revoke("keeper", revoked=False), refs=[], object="none", p=p)],
        "chua-niem-dir": lambda x, p: [dict(event="seal", role="keeper", reply=None), *undone(revoke("keeper", revoked=False), refs=["dir"], object="none", p=p)], "niem-muon": lambda x, p: [dict(event="seal", role="keeper", reply=None), *undone(revoke("keeper", revoked=True, id=oid("0A", p)), refs=["dir"], object="gone", p=p)]}
finish_idx = lambda trace: next(i for i, n in enumerate(trace) if (n["event"], n.get("role")) == ("read", "observer") or i > 0 and trace[i - 1]["event"] in ("abandon", "recovery"))
def told(path, platform="posix", stage=False, data=None, luc=10.0, cutoff=100.0, **run):
    """One whole evidence of a healthy path as the launcher of a run on this platform leaves it, 0.02 s between two records; what comes only because its window had passed stands at that window."""
    data = payload(R1) if data is None else data
    windows, ref, cha, stg, sealed = platform == "windows", oid("0A", platform), oid("0C", platform), oid("5A", platform), dict(id=oid("0A", platform), sha256=runner.digest(data))
    outcome, middle = path if path in ("idle", "published") else "recovered", TOLD[path](sealed, platform)
    asked, wrapper = [*runner.ROLES, "worker"], "wrapper" if windows else "namespace"
    lowered = lambda role: dict(denied=[True] * 4) if role in ("verifier", "observer", "worker") else dict(denied=None)
    notes = [r("enter", "namespace", pid=77, rights=[True] * 6, principal="p")] * (not windows) + [dict(event="claim", fresh=True)]
    notes += [r("ready", role, role=role, pid=PIDS[role], wrote=role == "worker" or None, **lowered(role)) for role in asked] + [dict(event="ready", fine=True, owned=True, readers="os-verified")]
    if stage:
        custodian = "keeper" if windows else "namespace"
        place = STAGE[platform]
        whole = [r("seal-stage", custodian, custody="sealed", identity=stg, members=1, inventory=D64)] * (stage != "hong")  # A stager that failed asks for no seal.
        notes += [r("stage", custodian, path=place, identity=stg), *whole, r("release", custodian, custody="gone", identity=stg, inventory=D64 if whole else None)]
    notes += middle + [r("absent", "observer", path=STAGE[platform], absent=True, note="vắng")] * bool(stage)
    if outcome != "recovered":
        notes.append(r("close", "keeper", refs=["kept", "dir"] if outcome == "published" else [], object="held" if outcome == "published" else "none", made=ref if outcome == "published" else None, closed=[True, True] if outcome == "published" else []))
    gone = {note["role"] for note in notes if note["event"] == "stopped"}
    notes += [r("stopped", role, gone=True, running=0, holding=[], released=[]) for role in (wrapper, *asked) if role not in gone]
    refs = ["store", "region", "stdout"]
    if windows:
        refs = ["store", "region", "loaded:verifier", "loaded:observer", *(f"proof:{role}" for role in asked), *(f"handoff:{note['role']}" for note in middle if note["event"] == "adopt"), *(f"job:{role}" for role in (wrapper, *asked))]
    notes.append(dict(event="released", refs=refs, closed=[True] * len(refs)))
    late = cutoff - 3.0 - luc if path == "het-cua" else 0.5
    ends = next((index for index, note in enumerate(notes) if note["event"] == "stopped"), 0)
    for index, note in enumerate(notes):
        if note.get("reply") and note["event"] != "stopped":
            note = notes[index] = dict(note, reply=dict(note["reply"], seq=index + 1, **(dict(handle=None) if note["event"] == "give" and not windows else {})))
    trace = [dict(json.loads(json.dumps(note)), n=index, at=round(luc + (late if index > ends else 0.5) + 0.02 * index, 4)) for index, note in enumerate(notes, 1)]
    for note in trace:
        if (note["event"], note.get("role")) == ("read", "observer"):
            note["reply"]["hex"] = data.hex()
    known = middle[0].get("reply") if middle[0]["event"] == "seal" else None
    return dict(dict(os=platform, cells=dict(verifier=4, observer=4, worker=4, wrapper=4, namespace=6), trace=trace, cutoff=cutoff, sealed={key: known[key] for key in ("id", "sha256") if key in (known or {})}, expected=sealed["sha256"] if outcome != "idle" else None, names=list(NAMES), dir_id=cha, stage_in="/sim/work" if windows else "/sim", exit_code=0, late={}, holders=sorted((wrapper, *asked)), receivers=dict(PIDS), roots={r_: PIDS.get(r_, 50) for r_ in sorted((wrapper, *asked))}, held=[], signs={}, hex=data.hex() if outcome == "published" else None, exit_at=float(round(trace[finish_idx(trace)]["at"] - 0.01, 4)), deadline=cutoff, wrapper=wrapper, outcome=outcome), **run)
class Lab:
    """One simulated ledger with its pin and digest. Defaults: C = 110 s, D = 5 s, H = 100 s; admission at 10 s, settle at 30 s, confirm 31 s, chot 32 s, xac 40 s, ket 45 s."""
    def __init__(self, platform="posix", C=110.0, D=5.0, H=100.0, provision=True):
        self.fs = FakeFs(platform)
        self.clock, self.C, self.D, self.H = Clock(10.0, self.fs), C, D, H
        self.fs.prepare()
        if provision:
            self.provision()
    def ledger(self):
        return runner.So(self.fs, KEY, self.clock)
    def max_seq(self):
        return max([int(name[:12]) for name in self.fs.objs if runner.ENTRY.fullmatch(name)], default=0)
    def candidate(self, the_he=None, incident=None, so_id=None, **extra):
        old = json.loads(self.fs.pin[0]) if self.fs.pin[0] else None
        data = dict(kind="approved", receipts=["audit"], profile=PROFILE, so_key=KEY, the_he=(old["the_he"] + 1 if old else 1) if the_he is None else the_he, incident=self.max_seq() if incident is None else incident, so_id=self.fs.dir_id if so_id is None else so_id)
        data.update(extra)
        return runner.canon(data)
    def provision(self, candidate=None):
        candidate = candidate or self.candidate()
        self.fs.pin[1] = runner.digest(candidate).encode()
        return self.ledger().cap_ban(candidate)
    def pinned(self):
        return self.fs.pin[1].decode()
    def pin(self):
        return json.loads(self.fs.pin[0])
    def entry(self, seq):
        obj = self.fs.objs[named(seq)]
        return runner.parsed(seq, bytes(obj.data), obj.id, obj.marked)
    def last(self):
        return self.entry(self.max_seq())
    def roles(self):
        return [runner.role_of(self.entry(seq).data) if self.entry(seq).data else "rách" for seq in range(self.pin()["incident"] + 1, self.max_seq() + 1)]
    def find(self, run, role):
        for seq in range(self.max_seq(), self.pin()["incident"], -1):
            entry = self.entry(seq)
            if entry.data and runner.role_of(entry.data) == role and entry.data.get("run_id") == run:
                return entry
        raise AssertionError(f"không có {role} của {run}")
    def verdict(self):
        """Admission after a simulated restart: a new ledger object reads nothing but the disk."""
        try:
            with self.fs.lock():
                self.ledger().health()
            return "khoe"
        except runner.Refused as exc:
            return str(exc)
    def evidence(self, run, luc=10.0, cutoff=None, path="idle", stage=False, data=None):
        """The synthetic evidence E of one healthy path (`TOLD`), bound to this run: every observation after admission, the exit before finish, the cutoff H."""
        return told(path, self.fs.platform, stage, data or payload(run), luc=luc, cutoff=self.H if cutoff is None else cutoff, run_id=run, profile=KEY, deadline=self.C - self.D)
    def admit(self, run, t=10.0):
        self.clock.t = t
        return self.ledger().admit(run, self.C, self.D, self.fs.boot)
    def settle(self, run, t=30.0, E=None, H=None, digest_E=None):
        """`settle` with the cutoff this lab's lifecycle fixed (`self.H`, unless the case names another), handed in apart from the evidence it binds."""
        luc = float(self.find(run, "inflight").data["luc"])
        self.clock.t = t
        return self.ledger().settle(run, E if E is not None else self.evidence(run, luc), self.H if H is None else H, digest_E)
    def confirm(self, run, t=31.0):
        self.clock.t = t
        return self.ledger().confirm(run, self.C)
    def moc(self, run, tick=30.5):
        st = self.find(run, "settling")
        return json.dumps(dict(settling=runner.settling_line(st.data), tick_doc=mark(tick)), ensure_ascii=False)
    def chot(self, run, t=32.0, tick=30.5, seq=None, sha=None):
        available = self.find(run, "available")
        moc = self.moc(run, tick)
        self.clock.t = t
        return self.ledger().chot(run, self.C, seq or available.seq, sha or runner.digest(available.raw), moc)
    def slip(self, run, ticks=(33.0, 33.5, 34.0, 35.0), **change):
        """W's `bien_nhan` of `chot`, from the ledger as W would have read the line."""
        ben, H = self.find(run, "ben"), self.find(run, "settling").data["H"]
        read, exited, drained, built = ticks
        slip = dict(run_id=run, C=mark(self.C), H=H, moc=runner.digest(ben.data["moc_truoc_chot"].encode()), chot=dict(rc=0, xa=True, dong=runner.chot_line(ben, H), tick_doc=mark(read), tick_thoat=mark(exited), tick_xa=mark(drained), tick_dung=mark(built), con_ms=(us(H) - us(mark(read))) // 1000))
        for path, value in change.items():
            nested(slip, path.replace("__", "."), value)
        return slip
    def xac(self, run, t=40.0, slip=None):
        slip = slip if slip is not None else self.slip(run)
        self.clock.t = t
        return self.ledger().xac(run, self.C, slip)
    def slip_end(self, run, ticks=(41.0, 41.5, 42.0, 43.0), **change):
        """W's `bien_nhan_cuoi` of `xac`."""
        xac, xong = self.find(run, "xac:W"), self.find(run, "xong")
        H, read, exited, drained, built = xong.data["H"], *ticks
        slip = dict(run_id=run, C=mark(self.C), H=H, xac=dict(rc=0, xa=True, dong=runner.xac_line(xac, xong), tick_doc=mark(read), tick_thoat=mark(exited), tick_xa=mark(drained), tick_dung=mark(built), con_ms=(us(H) - us(mark(read))) // 1000))
        for path, value in change.items():
            nested(slip, path.replace("__", "."), value)
        return slip
    def ket(self, run, t=45.0, slip=None):
        slip = slip if slip is not None else self.slip_end(run)
        self.clock.t = t
        return self.ledger().ket(run, self.C, slip)
    def to(self, run, upto="ket"):
        """One run through the ledger commands up to and including `upto`."""
        for step in ("inflight", "settling", "available", "ben", "xac", "ket"):
            if step == "settling":
                need(self.settle(run)[0] == "settling", "settle không ra settling")
            else:
                dict(inflight=self.admit, available=self.confirm, ben=self.chot, xac=self.xac, ket=self.ket)[step](run)
            if step == upto:
                return self
        return self
    def forge(self, kind, run=None, marked=True, **fields):
        """A hand-made entry after the physical last name, anchored to it: what a ledger built by hand would hold."""
        last, pin = self.max_seq(), self.pin()
        if last > pin["incident"]:
            obj = self.fs.objs[named(last)]
            prev, prev_id = runner.digest(bytes(obj.data)), obj.id
        else:
            prev, prev_id = self.pinned(), pin["so_id"]
        head = {field: self.find(run, "inflight").data[field] for field in runner.RUNF} if run else {}
        data = dict(schema=runner.SCHEMA, seq=last + 1, kind=kind, profile=KEY, approval=self.pinned(), the_he=pin["the_he"], prev=prev, prev_id=prev_id)
        data.update(head)
        data.update(fields)
        self.fs.objs[named(last + 1)] = Obj(f"OBJ-{next(self.fs.ids)}", runner.canon(data), marked)
        return last + 1
    def rebuild(self, seq, mutate=None, text=None):
        """Change one entry and rewrite every later one as new objects, recomputing prev and prev_id and following the changed SHA-256 and identities in later anchors and lines, so that only the mutated field is wrong."""
        pin, swap = self.pin(), dict(text or {})
        for number in range(seq, self.max_seq() + 1):
            obj = self.fs.objs[named(number)]
            body = runner.canon(json.loads(bytes(obj.data))).decode()
            for old, new in swap.items():
                body = body.replace(old, new)
            data = json.loads(body)
            if number == seq and mutate:
                mutate(data)
            if number > pin["incident"] + 1:
                before = self.fs.objs[named(number - 1)]
                data["prev"], data["prev_id"] = runner.digest(bytes(before.data)), before.id
            raw, oid = runner.canon(data), f"OBJ-{next(self.fs.ids)}"
            swap[runner.digest(bytes(obj.data))], swap[obj.id] = runner.digest(raw), oid
            obj.data, obj.id = bytearray(raw), oid
    def cli(self):
        """The CLI functions of the runner on this ledger: `ledger()` is replaced for the duration, nothing else."""
        return patched(runner, "ledger", lambda launch=None, fs=None, clock=None: (self.ledger(), self.pinned()))
def ops(fs, name, start=0):
    """The logged operations on one name, from a log position on."""
    return [entry for entry in fs.log[start:] if entry[1] == name]
def run_id(n):
    return f"{n:032x}"
R1, R2, R3 = run_id(0xA1), run_id(0xB2), run_id(0xC3)
def reset_E(data):
    data["digest_E"] = runner.digest(data["E"])
TC = {}
def case(name):
    def register(function):
        TC[name] = function
        return function
    return register
@case("tc-ghi-ngan-roi-du")
def _():
    lab = Lab()
    lab.fs.writes = [10]
    lab.admit(R1)
    entry = lab.last()
    need(entry.torn is None and runner.role_of(entry.data) == "inflight", f"mục không hợp lệ: {entry.torn}")
    need([op[2] for op in ops(lab.fs, named(entry.seq)) if op[0] == "write"] == [10, len(entry.raw) - 10], "vòng ghi không ghi tiếp phần còn lại")
    return f"N={len(entry.raw)}"
def short_write(tail):
    lab = Lab()
    before = lab.max_seq()
    lab.fs.writes = [10, tail]
    failed = refusal(lab.admit, R1)
    name = named(before + 1)
    need(failed and lab.max_seq() == before + 1 and lab.entry(before + 1).torn, f"không có đúng một mục rách: {failed}")
    after_zero = [op[0] for op in ops(lab.fs, name) if op[0] in ("flush", "mark")]
    need(not after_zero, f"sau lần ghi hỏng vẫn có {after_zero}")
    need(lab.verdict() != "khoe", "admission khỏe với mục rách")
    return failed
@case("tc-ghi-ngan-roi-0")
def _():
    need("ghi trả 0" in short_write(0), "lỗi không nêu ghi trả 0")
@case("tc-ghi-ngan-roi-loi")
def _():
    short_write(OSError(errno.EIO, "lỗi ghi giả lập"))
@case("tc-chet-giua-vong")
def _():
    lab = Lab()
    lab.fs.writes = [10, Died()]
    with contextlib.suppress(Died):
        lab.admit(R1)
    need(lab.last().torn and lab.verdict() != "khoe", "mục rách không chặn")
    measured = lab.ledger().measure()
    need(measured["max_seq"] == lab.max_seq(), "đo max_seq bỏ mục rách")
    lab.provision(lab.candidate(incident=measured["max_seq"]))
    need(lab.pin()["incident"] == lab.max_seq() - 2 and lab.verdict() == "khoe", f"phục hồi sai: {lab.verdict()}")
def fsync_fail(op):
    lab = Lab().to(R1, "settling")
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[(op, target if op == "flush" else "*")] = lambda fs, name: (_ for _ in ()).throw(OSError(errno.EIO, "fsync giả lập")) if name == target else None
    with lab.cli():
        rc, out = said(runner.confirm, mark(lab.C), R1)
    need(rc != 0 and lab.entry(lab.max_seq()).torn and named(lab.max_seq()) == target, f"confirm rc {rc}, available không rách: {out}")
    need(lab.verdict() != "khoe", "admission khỏe")
@case("tc-fsync-tep-loi")
def _():
    fsync_fail("flush")
@case("tc-fsync-thu-muc-loi")
def _():
    fsync_fail("sync_dir")
@case("tc-fsync-ben-loi")
def _():
    lab = Lab().to(R1, "available")
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[("flush", target)] = lambda fs, name: (_ for _ in ()).throw(OSError(errno.EIO, "fsync giả lập"))
    with lab.cli():
        rc, out = said(runner.chot, mark(lab.C), R1, str(lab.max_seq()), runner.digest(lab.last().raw), lab.moc(R1))
    need(rc != 0, f"chot rc 0: {out}")
    need(named(lab.max_seq()) == target and lab.last().torn, "mục cuối không phải ben rách (G1)")
    need(lab.verdict() != "khoe", "admission khỏe")
@case("tc-dau-tren-handle-tao")
def _():
    for platform in ("windows", "posix"):
        lab = Lab(platform)
        start = len(lab.fs.log)
        lab.admit(R1)
        name = named(lab.max_seq())
        seen = ops(lab.fs, name, start)
        created = [op for op in seen if op[0] == "create"]
        need(len(created) == 1 and created[0][2] & 0x100 and created[0][2] & 0x40000000 and created[0][2] & 0x100000, f"{platform}: handle tạo không có GENERIC_WRITE | FILE_WRITE_ATTRIBUTES | SYNCHRONIZE")
        need([op[2] for op in seen if op[0] == "mark"] == ["tao"] and [op[2] for op in seen if op[0] == "flush"] == ["tao", "tao"], f"{platform}: dấu hay flush không trên handle tạo")
        need(all(op[2] == 0x80000000 for op in seen if op[0] == "open_read") and not any(op[0] == "reopen" for op in seen), f"{platform}: có lần mở lại mục để ghi hay đặt dấu")
        need(lab.last().torn is None, f"{platform}: mục không hợp lệ")
@case("tc-dau-dat-muon-windows")
def _():
    lab = Lab("windows")
    lab.fs.hooks[("mark", named(lab.max_seq() + 1))] = lambda fs, name: (_ for _ in ()).throw(Died())
    with contextlib.suppress(Died):
        lab.admit(R1)
    name = named(lab.max_seq())
    lab.fs.handles.clear()  # The process is gone: its creating handle closed with it.
    need(lab.fs.reopen_mark(name) == "denied", "ACL giả lập cho mở lại với FILE_WRITE_ATTRIBUTES")
    need(lab.last().torn and lab.verdict() != "khoe", "mục rách không còn rách")
@case("tc-dau-dong-som")
def _():
    lab = Lab()
    start = len(lab.fs.log)
    lab.admit(R1)
    seen = [op for op in ops(lab.fs, named(lab.max_seq()), start)]
    kinds = [(op[0], op[2] if op[0] in ("close", "mark") else None) for op in seen]
    need(kinds[-1] == ("close", "tao") and kinds[-2] == ("close", "doc") and kinds[-3][0] == "marked", f"thứ tự đóng sai: {kinds[-3:]}")
@case("tc-dau-thu-tu")
def _():
    lab = Lab()
    starts = {}
    for step in ("inflight", "settling", "available", "ben", "xac"):
        starts[step] = (len(lab.fs.log), lab.max_seq() + 1)
        lab.to(R1, step) if step == "inflight" else dict(settling=lambda: lab.settle(R1), available=lambda: lab.confirm(R1), ben=lambda: lab.chot(R1), xac=lambda: lab.xac(R1))[step]()
    for step, (start, seq) in starts.items():
        name, sequence = named(seq), []
        for entry in lab.fs.log[start:]:
            if entry[0] == "clock" and sequence and sequence[-1] == "read":
                sequence.append("clock")
            elif entry[1] == name and entry[0] in ("write", "flush", "read", "mark", "marked"):
                sequence.append(entry[0])
            elif entry[0] == "sync_dir" and entry[1] == name:
                sequence.append("sync_dir")
            if entry[0] == "close" and entry[1] == name and entry[2] == "tao":
                break
        need(sequence == ["write", "flush", "sync_dir", "read", "clock", "mark", "flush", "marked"], f"{step}: {sequence}")
@case("tc-dau-qua-cua-truoc-dau")
def _():
    lab = Lab()
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[("read", target)] = lambda fs, name: setattr(lab.clock, "t", 200.0)
    need(refusal(lab.admit, R1), "admission qua cửa vẫn thành công")
    need(not any(op[0] == "mark" for op in ops(lab.fs, target)), "đặt dấu sau phép so cửa thất bại")
    need(lab.entry(int(target[:12])).torn and runner.role_of(lab.last().data or {}) == "muon" and lab.last().torn is None, "không có muon có dấu riêng sau mục bị chặn")
    need(lab.verdict() != "khoe", "admission khỏe")
@case("tc-dau-chet-truoc-dau")
def _():
    lab = Lab()
    lab.fs.hooks[("mark", named(lab.max_seq() + 1))] = lambda fs, name: (_ for _ in ()).throw(Died())
    with contextlib.suppress(Died):
        lab.admit(R1)
    entry = lab.last()
    need(entry.torn == "thiếu dấu cam kết" and lab.verdict() != "khoe", f"mục: {entry.torn}")
@case("tc-doc-lai-lech")
def _():
    lab = Lab()
    target = named(lab.max_seq() + 1)
    lab.fs.corrupt.add(target)
    failed = refusal(lab.admit, R1)
    lab.fs.corrupt.clear()
    need(failed and "đọc lại lệch" in failed and not any(op[0] == "mark" for op in ops(lab.fs, target)), f"{failed}")
    need(lab.verdict() != "khoe", "admission khỏe")
@case("tc-ben-dau-sau-cua")
def _():
    lab = Lab().to(R1, "available")
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[("read", target)] = lambda fs, name: setattr(lab.clock, "t", 99.995)
    lab.fs.hooks[("mark", target)] = lambda fs, name: setattr(lab.clock, "t", 100.005)
    start = len(lab.fs.log)
    lab.chot(R1, t=99.99)
    lab.fs.hooks.clear()  # The two clock moves belong to the write of `ben` only: `xac` reads `ben` back while it checks the prefix, and a hook left armed would pull the clock back before H.
    need(lab.last().torn is None and runner.role_of(lab.last().data) == "ben", "ben không có dấu")
    trail = [entry for entry in lab.fs.log[start:] if entry[0] == "clock" or (entry[1] == target and entry[0] in ("read", "mark"))]
    gate = [trail[index + 1][2] for index, entry in enumerate(trail[:-1]) if entry[0] == "read" and trail[index + 1][0] == "clock"]
    need(gate == [99.995] and lab.clock.t == 100.005, f"phép so trước dấu của ben không ở 99,995 s hay dấu không xong ở 100,005 s: {gate}, {lab.clock.t}")
    xac_name, start = named(lab.max_seq() + 1), len(lab.fs.log)
    failed = refusal(lab.xac, R1, t=100.006)
    xac_gate = [entry[2] for entry in lab.fs.log[start:] if entry[0] == "clock"]
    need(xac_gate and xac_gate[-1] >= lab.H and not any(op[0] == "mark" for op in ops(lab.fs, xac_name, start)), f"cửa trước dấu của xac không thấy qua H hay xac có lời gọi đặt dấu: {xac_gate}")
    need(failed and lab.entry(lab.max_seq() - 1).torn and runner.role_of(lab.last().data) == "muon", f"xac: {failed}; {lab.roles()}")
    need(lab.verdict() != "khoe", "admission khỏe")
def blocked(lab, why=""):
    seen = lab.verdict()
    need(seen != "khoe" and why in seen, f"admission kế: {seen}; cần chan {why!r}")
    return seen
def healthy(lab):
    seen = lab.verdict()
    need(seen == "khoe", f"admission kế: {seen}")
def die_at(lab, op, seq):
    lab.fs.hooks[(op, named(seq))] = lambda fs, name: (_ for _ in ()).throw(Died())
@case("tc-ben-khong-xac")
def _():
    blocked(Lab().to(R1, "ben"), "chưa chứng nhận")
@case("tc-operator-khong-xac")
def _():
    lab = Lab(provision=False)
    die_at(lab, "create", 2)
    with contextlib.suppress(Died):
        lab.provision()
    need(lab.roles() == ["operator"], f"{lab.roles()}")
    blocked(lab, "KHOI")
@case("tc-xac-sai-muc")
def _():
    for field, wrong in (("muc", None), ("muc_sha256", "0" * 64), ("muc_id", "OBJ-khac")):
        lab = Lab().to(R1)
        seq = lab.find(R1, "xac:W").seq
        right = lab.entry(seq).data[field]
        lab.rebuild(seq, lambda data: data.update({field: seq - 2 if wrong is None else wrong}))
        blocked(lab, field)
        lab.rebuild(seq, lambda data: data.update({field: right}))  # Control: the same field set back, every anchor recomputed.
        healthy(lab)
@case("tc-admission-giua-ben-va-xac")
def _():
    lab = Lab().to(R1, "ben")
    failed = refusal(lab.admit, R2, 50.0)
    need(failed and "chưa chứng nhận" in failed, f"{failed}")
@case("tc-xac-loi-rach")
def _():
    lab = Lab().to(R1, "ben")
    lab.fs.writes = [7, Died()]
    with contextlib.suppress(Died):
        lab.xac(R1)
    need(lab.last().torn, "xac không rách")
    blocked(lab)
@case("tc-xac-loi-cua-truoc")
def _():
    lab = Lab().to(R1, "ben")
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[("read", target)] = lambda fs, name: setattr(lab.clock, "t", 100.0)
    need(refusal(lab.xac, R1), "xac qua cửa vẫn thành công")
    need(not any(op[0] == "mark" for op in ops(lab.fs, target)) and runner.role_of(lab.last().data) == "muon", "G3")
    blocked(lab)
@case("tc-xac-loi-khong-xong")
def _():
    lab = Lab().to(R1, "ben")
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[("read", target)] = lambda fs, name: setattr(lab.clock, "t", 99.995)
    lab.fs.hooks[("mark", target)] = lambda fs, name: setattr(lab.clock, "t", 100.005)
    die_at(lab, "marked", lab.max_seq() + 1)
    start, died = len(lab.fs.log), False
    try:
        lab.xac(R1, t=99.99)
    except Died:
        died = True
    lab.fs.hooks.clear()  # The death belongs to the `xac` process only: the restart below is a new process that reads the disk, and no clock move or death of the old one may follow it there.
    lab.fs.handles.clear()  # The process is gone: its handles closed with it.
    need(died, "tiến trình xac không chết ở điểm định trước")
    seen = lab.fs.log[start:]
    marked_at = next((index for index, entry in enumerate(seen) if entry[:2] == ("mark", target)), None)
    gate = [entry[2] for entry in seen[:marked_at] if entry[0] == "clock"] if marked_at is not None else []
    need(marked_at is not None and gate and gate[-1] == 99.995 and lab.clock.t == 100.005, f"G4: phép so trước dấu không đạt ở 99,995 s hay dấu không xong ở 100,005 s: {gate}, {lab.clock.t}")
    need(not any(entry[0] == "clock" for entry in seen[marked_at:]), "G4: tiến trình đã đọc sau_dau trước khi chết")
    need(lab.fs.objs[target].marked and runner.role_of(lab.last().data) == "xac:W" and lab.last().torn is None, f"G4: xac không bền có dấu: {lab.roles()}")
    need("xong" not in lab.roles() and lab.max_seq() == int(target[:12]), f"G4: có xong hay mục sau xac: {lab.roles()}")
    blocked(lab, "chưa chứng nhận")
@case("tc-xac-loi-tam-dung-dat")
def _():
    lab = Lab().to(R1, "xac")
    with lab.cli():
        rc, out = said(runner.tam_dung, R1)
    need(rc == 0 and "parser tam-dung: suspended" in out and runner.role_of(lab.last().data) == "suspended", f"G7: {out}")
    blocked(lab, "HONG")
@case("tc-xac-loi-khong-ket")
def _():
    lab = Lab().to(R1, "xac")
    lab.fs.hooks[("create", named(lab.max_seq() + 1))] = lambda fs, name: (_ for _ in ()).throw(OSError(errno.EIO, "tạo tên giả lập lỗi"))
    with lab.cli():
        rc, out = said(runner.tam_dung, R1)
    need(runner.role_of(lab.last().data) == "xong", f"G8: {lab.roles()}")
    blocked(lab, "chưa chứng nhận")
    lab.fs.hooks.clear()
    lab.ket(R1)
    healthy(lab)
@case("tc-xac-loi-suspended-rach")
def _():
    torn = Lab().to(R1, "xac")
    die_at(torn, "mark", torn.max_seq() + 1)
    with contextlib.suppress(Died):
        torn.ledger().tam_dung(R1)
    need(torn.last().torn, "suspended không rách")
    blocked(torn)
    whole = Lab().to(R1, "xac")
    whole.ledger().tam_dung(R1)
    need(runner.role_of(whole.last().data) == "suspended", "không có suspended")
    blocked(whole, "HONG")
@case("tc-W-chet-truoc-ket")
def _():
    lab = Lab().to(R1, "xac")
    blocked(lab, "chưa chứng nhận")
    lab.clock.t = 99.997
    failed = refusal(lab.ledger().admit, R2, lab.C, lab.D, "boot-1")
    need(failed and "chưa chứng nhận" in failed, f"phản chứng 3.1: {failed}")
@case("tc-ket-thieu-dau")
def _():
    for platform in ("posix", "windows"):  # POSIX: the missing mark is also a missing `+i`, and admission must name the entry torn for that reason, not a protection failure. Windows: no flag stands in for the mark.
        dead = Lab(platform).to(R1, "xac")
        target = dead.max_seq() + 1
        die_at(dead, "mark", target)
        with contextlib.suppress(Died):
            dead.ket(R1)
        dead.fs.hooks.clear()  # Restart: the death belongs to the old process.
        need(dead.max_seq() == target and runner.role_of(json.loads(bytes(dead.fs.objs[named(target)].data))) == "ket", f"{platform}: không có tên ket đủ byte")
        need(dead.last().torn == "thiếu dấu cam kết", f"{platform}: G11 chết trước dấu: {dead.last().torn}")
        blocked(dead, f"mục {target} rách: thiếu dấu cam kết")
        unread = Lab(platform).to(R1, "xac")
        unread.fs.mark_noop = True
        failed = refusal(unread.ket, R1)
        need(failed and "thiếu dấu" in failed and unread.last().torn == "thiếu dấu cam kết", f"{platform}: G11 đọc lại: {failed}")
        blocked(unread, f"mục {target} rách: thiếu dấu cam kết")
        sealed = Lab(platform).to(R1)  # Control: the same run with `ket` marked is healthy.
        need(runner.role_of(sealed.last().data) == "ket", f"{platform}: đối chứng không có ket")
        healthy(sealed)
@case("tc-ket-co-dau")
def _():
    for late in (45.0, 100.5):
        lab = Lab().to(R1, "xac")
        xong = lab.max_seq()
        start = len(lab.fs.log)
        with lab.cli():
            lab.clock.t = late
            rc, out = said(runner.ket, mark(lab.C), R1, json.dumps(lab.slip_end(R1)))
        want = f"parser ket: dat; run {R1}; C {mark(lab.C)}; H {mark(lab.H)}; seq {xong + 1}; xong {xong}"
        need(rc == 0 and out == want, f"{late}: rc {rc}: {out!r}")
        created = next(index for index, entry in enumerate(lab.fs.log) if index >= start and entry[:2] == ("create", named(xong + 1)))
        closed = next(index for index, entry in enumerate(lab.fs.log) if index > created and entry[0] == "close" and entry[1] == named(xong + 1) and entry[2] == "tao")
        need(not any(entry[0] == "clock" for entry in lab.fs.log[created:closed]), "them_muc(ket) đọc đồng hồ")
        healthy(lab)
@case("tc-ket-W-khong-ro")
def _():
    results = []
    for variant in ("rc khác 0 sau khi ghi", "dòng in sai seq", "bên gọi chết trước khi đọc dòng"):
        lab = Lab().to(R1)
        results.append(lab.verdict())
    need(results == ["khoe"] * 3, f"G13: {results}")
@case("tc-ket-treo")
def _():
    lab = Lab().to(R1, "xac")
    lab.clock.t = lab.C
    need(runner.role_of(lab.last().data) == "xong", "tại C mục cuối không phải xong")
    blocked(lab, "chưa chứng nhận")
    lab.ket(R1, t=lab.C + 1)
    healthy(lab)
KET_WRONG = {
    3: dict(xac__dong="?"), 5: dict(xac__rc=1), 6: dict(xac__xa=False), 7: dict(xac__con_ms=0), 8: dict(H="99.000000"),
}
@case("tc-ket-sai")
def _():
    for variant in range(1, 9):
        if variant in (1, 2):
            lab = Lab().to(R1, "ben")
            if variant == 1:
                ben = lab.find(R1, "ben")
                lab.forge("xac", R1, nguoi="W", muc=ben.seq, muc_sha256=runner.digest(ben.raw), muc_id=ben.id, bien_nhan=lab.slip(R1))
                so, tried_checked, start_log = lab.ledger(), [], len(lab.fs.log)
                orig_checked = so.checked
                so.checked = lambda *a, **kw: (tried_checked.append(a[3].get("kind") if len(a) > 3 else None), orig_checked(*a, **kw))[1]
                before = lab.max_seq()
                failed = refusal(so.ket, R1, lab.C, {})
                need(failed and "pha ket" in failed and not tried_checked and lab.max_seq() == before and not any(e[0] == "create" for e in lab.fs.log[start_log:]), f"biến thể 1: {failed}; checked={tried_checked}")
                pos, pos_checked = Lab().to(R1, "xac"), []
                pos_so = pos.ledger()
                orig_pos = pos_so.checked
                pos_so.checked = lambda *a, **kw: (pos_checked.append(a[3].get("kind") if len(a) > 3 else None), orig_pos(*a, **kw))[1]
                pos_so.ket(R1, pos.C, pos.slip_end(R1))
                need(pos_checked == ["ket"], f"biến thể 1 đối chứng dương: checked={pos_checked}")
                continue
            before = lab.max_seq()
            failed = refusal(lab.ledger().ket, R1, lab.C, {})
            need(failed and lab.max_seq() == before, f"biến thể {variant}: {failed}")
            continue
        lab = Lab().to(R1, "xac")
        slip = lab.slip_end(R1, **KET_WRONG.get(variant, {}))
        if variant == 3:
            slip["xac"]["dong"] = lab.slip_end(R1)["xac"]["dong"][:-1] + "9"
        if variant == 4:
            slip["xac"]["dong"] = lab.slip_end(R1)["xac"]["dong"].replace(f"; seq {lab.max_seq() - 1};", f"; seq {lab.max_seq() - 9};")
        before = lab.max_seq()
        failed = refusal(lab.ket, R1, slip=slip)
        need(failed and lab.max_seq() == before and "bien_nhan" in failed, f"biến thể {variant}: {failed}")
        xong = lab.last()
        lab.forge("ket", R1, muc=xong.seq, muc_sha256=runner.digest(xong.raw), muc_id=xong.id, bien_nhan_cuoi=slip)
        blocked(lab, "bien_nhan")
    lab = Lab().to(R1, "xac")
    xong = lab.last()
    lab.forge("ket", R1, muc=xong.seq - 1, muc_sha256=runner.digest(xong.raw), muc_id=xong.id, bien_nhan_cuoi=lab.slip_end(R1))
    blocked(lab, "muc")
@case("tc-ket-lich-su-sai")
def _():
    lab = Lab().to(R1).to(R2)
    ket = lab.find(R1, "ket")
    lab.rebuild(ket.seq, lambda data: nested(data, "bien_nhan_cuoi.xac.dong", data["bien_nhan_cuoi"]["xac"]["dong"] + " "))
    blocked(lab, f"mục {ket.seq}")
@case("tc-ket-hai-lan")
def _():
    lab = Lab().to(R1)
    before = lab.max_seq()
    need(refusal(lab.ket, R1, slip={}) and lab.max_seq() == before, "ket lần hai thêm mục")
@case("tc-xac-sau-dau-qua-H")
def _():
    lab = Lab().to(R1, "ben")
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[("mark", target)] = lambda fs, name: setattr(lab.clock, "t", 100.002)
    with lab.cli():
        lab.clock.t = 99.99
        rc, out = said(runner.xac, mark(lab.C), R1, json.dumps(lab.slip(R1)))
    need(rc != 0 and out.startswith("parser xac: muon;") and runner.role_of(lab.last().data) == "muon", f"G5: {rc} {out} {lab.roles()}")
    need("xong" not in lab.roles(), "có xong")
    blocked(lab, "HONG")
@case("tc-xong-ghi-sau-H")
def _():
    lab = Lab().to(R1, "ben")
    xong = named(lab.max_seq() + 2)
    lab.fs.hooks[("create", xong)] = lambda fs, name: setattr(lab.clock, "t", 100.010)
    with lab.cli():
        lab.clock.t = 99.998
        rc, out = said(runner.xac, mark(lab.C), R1, json.dumps(lab.slip(R1)))
    need(rc == 0 and "sau_dau 99.998000" in out and lab.last().torn is None and runner.role_of(lab.last().data) == "xong", f"{rc} {out}")
    created = next(index for index, entry in enumerate(lab.fs.log) if entry[:2] == ("create", xong))
    need(not any(entry[0] == "clock" for entry in lab.fs.log[created:]), "them_muc(xong) đọc đồng hồ")
    blocked(lab, "chưa chứng nhận")
    lab.ket(R1, t=100.5, slip=lab.slip_end(R1, ticks=(99.998, 99.998, 99.998, 99.999)))
    healthy(lab)
@case("tc-xong-sai")
def _():
    for field, change in (("sau_dau", dict(sau_dau="100.000000")), ("H", dict(H="99.000000")), ("muc", None)):
        lab = Lab().to(R1, "xac")
        seq = lab.max_seq()
        lab.rebuild(seq, lambda data: data.update(change or dict(muc=seq - 2)))
        blocked(lab, field if field != "sau_dau" else "sau_dau")
@case("tc-xac-hai-lan")
def _():
    lab = Lab().to(R1, "xac")
    before = lab.max_seq()
    need(refusal(lab.ledger().xac, R1, lab.C, {}) and lab.max_seq() == before, "xac lần hai thêm mục")
    hand = Lab().to(R1, "ben")
    ben = hand.find(R1, "ben")
    for _ in range(2):
        hand.forge("xac", R1, nguoi="W", muc=ben.seq, muc_sha256=runner.digest(ben.raw), muc_id=ben.id, bien_nhan=hand.slip(R1))
    blocked(hand)
@case("tc-xac-lich-su-sai")
def _():
    lab = Lab().to(R1).to(R2)
    seq = lab.find(R1, "xac:W").seq
    lab.rebuild(seq, lambda data: data.update(muc_id="OBJ-khac"))
    blocked(lab, "muc_id")
BIEN_NHAN = {1: None, 2: dict(chot__rc=1), 3: dict(chot__xa=False), 4: "dong", 5: "ben-khac", 6: dict(chot__con_ms=0), 7: dict(moc="0" * 64), 8: dict(H="99.000000")}
@case("tc-bien-nhan")
def _():
    for variant, change in BIEN_NHAN.items():
        lab = Lab().to(R1, "ben")
        if change is None:
            slip = None
        elif isinstance(change, dict):
            slip = lab.slip(R1, **change)
        else:
            slip = lab.slip(R1)
            line = slip["chot"]["dong"]
            slip["chot"]["dong"] = line[:-1] + ("0" if line[-1] != "0" else "1") if change == "dong" else line.replace(f"; seq {lab.max_seq()};", f"; seq {lab.max_seq() - 7};")
        before = lab.max_seq()
        failed = refusal(lab.ledger().xac, R1, lab.C, slip)
        need(failed and lab.max_seq() == before, f"biến thể {variant}: lệnh không từ chối: {failed}")
        ben = lab.last()
        lab.forge("xac", R1, nguoi="W", muc=ben.seq, muc_sha256=runner.digest(ben.raw), muc_id=ben.id, bien_nhan=slip)
        blocked(lab, "bien_nhan")
@case("tc-bien-nhan-dung")
def _():
    lab = Lab().to(R1, "ben")
    state = lab.xac(R1)
    need(state[0] == "xong" and lab.roles()[-2:] == ["xac:W", "xong"], f"{state}")
    lab.ket(R1)
    healthy(lab)
@case("tc-xac-sai-run")
def _():
    for field, value in (("run_id", R2), ("C", "111.000000")):
        lab = Lab().to(R1, "ben")
        need(refusal(lab.xac, R1, slip=lab.slip(R1, **{field: value})), f"{field}: lệnh không từ chối")
        ben = lab.last()
        lab.forge("xac", R1, nguoi="W", muc=ben.seq, muc_sha256=runner.digest(ben.raw), muc_id=ben.id, bien_nhan=lab.slip(R1, **{field: value}))
        blocked(lab, f"bien_nhan.{field}")
@case("tc-ben-xac-operator")
def _():
    lab = Lab().to(R1, "ben")
    ben = lab.last()
    seq = lab.forge("xac", nguoi="operator", muc=ben.seq, muc_sha256=runner.digest(ben.raw), muc_id=ben.id)
    blocked(lab, "xac[operator] trong RUN")
    xac = lab.entry(seq)
    lab.forge("xong", R1, muc=xac.seq, muc_sha256=runner.digest(xac.raw), muc_id=xac.id, H=mark(lab.H), sau_dau="40.000000")
    blocked(lab, "xac[operator] trong RUN")
    need(refusal(lab.xac, R1, slip={}) and "xac[operator]" in refusal(lab.xac, R1, slip={}), "lệnh xac không nêu vai")
@case("tc-khoi-xac-W")
def _():
    lab = Lab(provision=False)
    die_at(lab, "create", 2)
    with contextlib.suppress(Died):
        lab.provision()
    operator = lab.entry(1)
    lab.forge("xac", nguoi="W", muc=1, muc_sha256=runner.digest(operator.raw), muc_id=operator.id, bien_nhan={}, run_id=R1, C="110.000000", D="5.000000", boot_id="boot-1")
    blocked(lab, "xac:W trong KHOI")
@case("tc-run-trung")
def _():
    lab = Lab().to(R1).to(R2)
    lab.rebuild(lab.find(R2, "inflight").seq, text={R2: R1})
    blocked(lab, f"run trùng {R1}")
    closed = Lab().to(R1)
    before = closed.max_seq()
    failed = refusal(closed.admit, R1)
    need(failed and "run trùng" in failed and closed.max_seq() == before, f"(b): {failed}")
def E_variants(lab):
    """Thirteen evidences that `judge` holds healthy (or that only a hand-made ledger can carry), each wrong in exactly one row of table E."""
    base = lambda: lab.evidence(R1)
    def edit(change):
        E = base()
        change(E)
        return E
    def at(index, value):
        return lambda E: E["trace"][index].update(at=value)
    summary = next(index for index, note in enumerate(base()["trace"]) if note["event"] == "ready" and "role" not in note)
    return {
        "E.run_id": (edit(lambda E: E.update(run_id=R3)), None),
        "E.profile": (edit(lambda E: E.update(profile="khac")), None),
        "E.deadline": (edit(lambda E: E.update(deadline=lab.C - lab.D + 1)), None),
        "E.cutoff": (edit(lambda E: E.update(cutoff=lab.H - 1.0)), None),  # The evidence names another cutoff than the H the lifecycle fixed (lab.H), which is handed to `settle` and stored on its own.
        "quyet_luc": (base(), dict(quyet_luc="100.500000")),
        "E.exit_at": (edit(lambda E: E.update(exit_at=9.0)), None),
        "E.wrapper": (edit(lambda E: E.update(wrapper="keeper")), None),
        "E.os": (told("idle", "windows", luc=10.0, cutoff=lab.H, run_id=R1, profile=KEY, deadline=lab.C - lab.D), None),
        "mốc quan sát ngoài": (edit(at(next(index for index, note in enumerate(base()["trace"]) if note["event"] == "claim"), 100.5)), None),
        "E.outcome": (edit(lambda E: E.update(outcome="published")), None),
        "digest_E": (base(), dict(digest_E="0" * 64)),
        "mốc quan sát ngoài [": (edit(at(summary, 9.0)), None),
        "giảm": (edit(lambda E: (E["trace"][summary].update(at=E["trace"][summary + 1]["at"] + 0.05))), None),
    }
@case("tc-E-binding")
def _():
    probe = Lab()
    control = Lab().to(R1, "inflight")  # Positive control of the settle phase: the unbroken evidence under the H the lifecycle fixed settles, with H and digest_E as handed in.
    state = control.settle(R1)
    need(state[0] == "settling" and state[1]["H"] == mark(control.H) and state[1]["E"]["cutoff"] == control.H and state[1]["digest_E"] == runner.digest(state[1]["E"]) and control.roles()[-1] == "settling", f"đối chứng pha settle: {state}")
    hand = Lab().to(R1, "inflight")  # Positive control of the read path: the same entry built by hand passes table E; admission stops only because the run is not certified.
    E = hand.evidence(R1)
    hand.forge("settling", R1, E=E, digest_E=runner.digest(E), H=mark(hand.H), quyet_luc="30.000000")
    blocked(hand, "chưa chứng nhận")
    for row, (E, stored) in E_variants(probe).items():
        if row in ("E.wrapper", "E.os", "E.exit_at", "mốc quan sát ngoài"):
            need(runner.judge(E) == "idle", f"{row}: judge không còn trả idle, phản chứng 3.2 mất tiền đề")
        lab = Lab().to(R1, "inflight")  # Every row at the settle phase too, the cutoff and digest rows included: H is the lab's fixed H, never the value under test, and a wrong digest is the one handed in with the evidence.
        state = lab.settle(R1, t=100.5 if row == "quyet_luc" else 30.0, E=E, digest_E=(stored or {}).get("digest_E"))
        want = "published" if row == "E.outcome" else row.rstrip(" [")  # `judge` itself refuses a label it does not give, before table E.
        need(state[0] == "khong-khoe" and want in str(state[1]) and "settling" not in lab.roles() and lab.roles()[-1] == "suspended", f"{row}: pha settle: {state}; {lab.roles()}")
        lab = Lab().to(R1, "inflight")
        fields = dict(E=E, digest_E=runner.digest(E), H=mark(lab.H), quyet_luc="30.000000")
        fields.update(stored or {})
        lab.forge("settling", R1, **fields)
        blocked(lab, row.rstrip(" ["))
def poison(lab):
    seq = lab.find(R1, "settling").seq
    lab.rebuild(seq, lambda data: (data["E"].update(wrapper="keeper"), reset_E(data)))
@case("tc-E-binding-pha")
def _():
    for upto, command in (("settling", lambda lab: lab.confirm(R1)), ("available", lambda lab: lab.chot(R1)), ("ben", lambda lab: lab.ledger().xac(R1, lab.C, {})), ("xac", lambda lab: lab.ledger().ket(R1, lab.C, {}))):
        lab = Lab().to(R1, upto)
        poison(lab)
        before = lab.max_seq()
        failed = refusal(command, lab)
        need(failed and "E.wrapper" in failed and lab.max_seq() == before, f"{upto}: {failed}")
@case("tc-pha-settle-hien-hanh")
def _():
    lab = Lab().to(R1).to(R2, "inflight")
    need(lab.settle(R2)[0] == "settling", "settle của r2 không thêm settling")
    other = Lab().to(R1).to(R3, "inflight")
    before = other.max_seq()
    need(refusal(other.ledger().settle, R2, other.evidence(R2), other.H) and other.max_seq() == before, "settle nhận inflight của run khác")
@case("tc-pha-confirm-hien-hanh")
def _():
    lab = Lab().to(R1).to(R2, "settling")
    lab.confirm(R2)
    need(lab.roles()[-1] == "available", "confirm không thêm available")
@case("tc-pha-chot-hien-hanh")
def _():
    lab = Lab().to(R1).to(R2, "available")
    lab.chot(R2)
    need(lab.roles()[-1] == "ben", "chot không thêm ben")
@case("tc-pha-xac-hien-hanh")
def _():
    lab = Lab().to(R1).to(R2, "ben")
    lab.xac(R2)
    need(lab.roles()[-2:] == ["xac:W", "xong"], "xac không thêm xac và xong")
@case("tc-pha-ket-hien-hanh")
def _():
    lab = Lab().to(R1).to(R2, "xac")
    lab.ket(R2)
    need(lab.roles()[-1] == "ket", "ket không thêm ket")
    healthy(lab)
@case("tc-pha-lich-su-thieu-xac")
def _():
    for upto in ("ben", "xac"):
        lab = Lab().to(R1, upto)
        lab.forge("inflight", None, run_id=R2, C=mark(lab.C), D=mark(lab.D), boot_id="boot-1", luc="50.000000")
        with lab.fs.lock():
            so = lab.ledger()
            pin, pinned = so.pin()
            chain = so.chain(pin, pinned)
        results = {phase: runner.hop_le(chain, phase, R2) for phase in runner.PHASES}
        need(all(isinstance(result, str) for result in results.values()), f"{upto}: {results}")
@case("tc-pha-sai-do-dai")
def _():
    lab = Lab().to(R1, "available")
    need(refusal(lab.confirm, R1), "confirm nhận run đã tới available")
@case("tc-tam-dung-da-chan")
def _():
    for absent in (False, True):
        lab = Lab().to(R1, "available")
        lab.fs.objs[named(lab.max_seq())].marked = False
        before = lab.max_seq()
        with lab.cli():
            rc, out = said(runner.tam_dung, R3 if absent else R1)
        need(rc == 0 and out.startswith("parser tam-dung: da-chan") and "khong-them" not in out and lab.max_seq() == before, f"{absent}: {out}")
@case("tc-tam-dung-khong-them")
def _():
    lab = Lab().to(R1)
    before = lab.max_seq()
    with lab.cli():
        rc, out = said(runner.tam_dung, R3)
    need(rc == 0 and out == f"parser tam-dung: khong-them; run {R3}" and lab.max_seq() == before, out)
@case("tc-tam-dung-run-cu-hop-le")
def _():
    lab = Lab().to(R1).to(R2)
    with lab.cli():
        rc, out = said(runner.tam_dung, R1)
    need(rc == 0 and "khong-them" in out, out)
    healthy(lab)
@case("tc-tam-dung-sau-xong")
def _():
    for upto in ("xac", "ket"):
        lab = Lab().to(R1, upto)
        with lab.cli():
            rc, out = said(runner.tam_dung, R1)
        need(rc == 0 and "parser tam-dung: suspended" in out and lab.roles()[-1] == "suspended", f"{upto}: {out}")
        blocked(lab, "HONG")
@case("tc-tam-dung-sau-ben")
def _():
    lab = Lab().to(R1, "ben")
    lab.ledger().tam_dung(R1)
    need(lab.roles()[-1] == "suspended", "không có suspended")
    blocked(lab, "HONG")
@case("tc-quyet-luc-lich-su")
def _():
    lab = Lab().to(R1)
    lab.clock.t = 86400.0 + 50
    start = len(lab.fs.log)
    healthy(lab)
    need(not any(entry[0] == "clock" for entry in lab.fs.log[start:]), "kiểm run lịch sử đọc đồng hồ")
@case("tc-quyet-luc-qua-cutoff")
def _():
    lab = Lab().to(R1, "settling")
    lab.rebuild(lab.last().seq, lambda data: data.update(quyet_luc="100.000000"))
    blocked(lab, "quyet_luc")
@case("tc-seq-cap-trong-khoa")
def _():
    lab = Lab().to(R1)
    creates = [index for index, entry in enumerate(lab.fs.log) if entry[0] == "create"]
    need(creates, "không có lần tạo nào")
    for index in creates:
        listed = max(position for position in range(index) if lab.fs.log[position][0] == "list")
        need(lab.fs.log[index][-1] and lab.fs.log[listed][-1] and not any(entry[0] == "unlock" for entry in lab.fs.log[listed:index]), f"lần tạo {lab.fs.log[index][1]} không cùng lần giữ khóa với lần liệt kê")
@case("tc-incident-bo-vat-thu")
def _():
    lab = Lab()
    lab.fs.objs["do-1-" + "a" * 32] = Obj("OBJ-vat-thu")
    need(lab.ledger().measure()["max_seq"] == 2, "max_seq tính vật thử")
    lab.admit(R1)
    need(lab.max_seq() == 3 and lab.roles()[-1] == "inflight", "seq tính vật thử")
    lab.fs.objs["do-1-" + "b" * 32] = Obj("OBJ-vat-thu-2")
    lab.provision(lab.candidate())
    need(lab.pin()["incident"] == 3, "incident tính vật thử")
def rewrite_last(lab, **change):
    obj = lab.fs.objs[named(lab.max_seq())]
    data = json.loads(bytes(obj.data))
    data.update(change)
    obj.data = bytearray(runner.canon(data))
@case("tc-chi-sai-prev")
def _():
    lab = Lab().to(R1)
    rewrite_last(lab, prev="0" * 64)
    blocked(lab, "prev gãy")
@case("tc-chi-sai-prev-id")
def _():
    lab = Lab().to(R1)
    rewrite_last(lab, prev_id="OBJ-khac")
    blocked(lab, "prev_id")
def rooted():
    lab = Lab(provision=False)
    for seq in (1, 2, 3):
        lab.fs.objs[named(seq)] = Obj(f"OBJ-cu-{seq}", b"{rach")
    lab.provision()
    return lab
@case("tc-goc-chuoi")
def _():
    lab = rooted()
    need(lab.pin()["incident"] == 3 and lab.roles() == ["operator", "xac:operator"], f"{lab.roles()}")
    start = len(lab.fs.log)
    healthy(lab)
    need(not ops(lab.fs, named(3), start), "admission mở đối tượng seq = incident")
    for field, wrong in (("prev", "0" * 64), ("prev_id", "OBJ-khac")):
        bad = rooted()
        bad.rebuild(4, lambda data: data.update({field: wrong}))
        blocked(bad, f"{field} gãy")
def restored(keep):
    lab = Lab().to(R1)
    for seq in range(keep + 1, lab.max_seq() + 1):
        del lab.fs.objs[named(seq)]
    lab.fs.copy_back([named(seq) for seq in range(1, keep + 1)])
    return lab
@case("tc-prefix-1-2-ban-sao")
def _():
    lab = restored(2)
    need(lab.roles()[-1] == "xac:operator", "mục cuối không phải xac[operator]")
    blocked(lab, "prev_id gãy")
@case("tc-prefix-1-7-ban-sao")
def _():
    lab = restored(7)
    need(lab.roles()[-1] == "xac:W", f"{lab.roles()}")
    blocked(lab, "prev_id gãy")
@case("tc-prefix-1-8-ban-sao")
def _():
    lab = restored(8)
    need(lab.roles()[-1] == "xong", f"{lab.roles()}")
    blocked(lab, "prev_id gãy")
@case("tc-cat-duoi-co-bao-ve")
def _():
    for platform in ("posix", "windows"):
        lab = Lab(platform).to(R1)
        before = {name: (bytes(obj.data), obj.id) for name, obj in lab.fs.objs.items()}
        need(isinstance(refusal(lab.fs.remove, named(lab.max_seq())) or "", str) and refusal(lab.fs.remove, named(lab.max_seq())), f"{platform}: bỏ được tên mục cuối")
        need({name: (bytes(obj.data), obj.id) for name, obj in lab.fs.objs.items()} == before, f"{platform}: sổ đổi")
@case("tc-cat-duoi-thieu-bao-ve")
def _():
    lab = Lab().to(R1)
    lab.fs.dir_flags, lab.fs.immutable = 0, False
    lab.fs.remove(named(lab.max_seq()))
    blocked(lab, "+a")
@case("tc-khoi-phuc-thu-muc-khac")
def _():
    lab = Lab().to(R1)
    lab.fs.dir_id = "DIR-2"
    blocked(lab, "so_id")
@case("tc-mat-so-sau-cap-dau")
def _():
    lab = Lab()
    for seq in (1, 2):
        del lab.fs.objs[named(seq)]
    blocked(lab, "KHOI")
def rolled_back():
    lab = Lab(provision=False)
    for seq in range(1, 9):
        lab.fs.objs[named(seq)] = Obj(f"OBJ-cu-{seq}", b"{rach")
    lab.provision()
    for seq in range(7, lab.max_seq() + 1):
        del lab.fs.objs[named(seq)]
    return lab
@case("tc-so-quay-lui")
def _():
    lab = rolled_back()
    need(lab.pin()["incident"] == 8 and lab.max_seq() == 6, "dựng sai")
    blocked(lab, "KHOI")
@case("tc-sao-luu-the-he-cu")
def _():
    lab = Lab().to(R1)
    old = lab.fs.pin[0]
    lab.provision(lab.candidate())
    healthy(lab)
    lab.fs.pin[0] = old
    blocked(lab, "pin khác digest")
@case("tc-cap-dau")
def _():
    lab = Lab()
    incident = lab.pin()["incident"]
    need(lab.roles() == ["operator", "xac:operator"] and lab.entry(incident + 1).data["kind"] == "operator" and lab.entry(incident + 2).data["nguoi"] == "operator", f"{lab.roles()}")
    healthy(lab)
@case("tc-phuc-hoi-so-trong")
def _():
    lab = Lab()
    for seq in (1, 2):
        del lab.fs.objs[named(seq)]
    blocked(lab)
    lab.provision(lab.candidate(incident=0))
    need(lab.pin()["the_he"] == 2 and lab.roles() == ["operator", "xac:operator"], f"{lab.roles()}")
    healthy(lab)
@case("tc-phuc-hoi-sau-muc-rach")
def _():
    lab = Lab()
    lab.fs.writes = [Died()]
    with contextlib.suppress(Died):
        lab.admit(R1)
    blocked(lab)
    lab.provision(lab.candidate())
    need(lab.pin()["incident"] == 3 and lab.roles() == ["operator", "xac:operator"], f"incident {lab.pin()['incident']}")
    healthy(lab)
@case("tc-phuc-hoi-trong-khoa")
def _():
    lab = Lab().to(R1)
    start = len(lab.fs.log)
    lab.provision(lab.candidate())
    window = lab.fs.log[start:]
    locks = [index for index, entry in enumerate(window) if entry[0] == "lock"]
    need(len(locks) == 1, f"{len(locks)} lần giữ khóa")
    inside = window[locks[0]:next(index for index, entry in enumerate(window) if entry[0] == "unlock")]
    need([entry[0] for entry in inside if entry[0] in ("dir_identity", "install_pin", "create")][:1] == ["dir_identity"] and sum(entry[0] == "create" for entry in inside) == 2 and any(entry[0] == "install_pin" for entry in inside), "đo lại, cài pin, operator, xac không cùng một lần giữ khóa")
    need(any(entry[0] == "list" for entry in inside), "max seq không đo lại dưới khóa")
@case("tc-record-cai-nguyen-van")
def _():
    lab = Lab(provision=False)
    candidate = lab.candidate()
    lab.provision(candidate)
    need(lab.fs.pin[0] == candidate and runner.digest(lab.fs.pin[0]) == lab.pinned(), "pin khác byte đã duyệt")
@case("tc-record-giu-byte")
def _():
    lab = Lab(provision=False)
    data = json.loads(lab.candidate())
    data["ghi_chu_chu_kho"] = "chỉ chủ kho thêm"
    candidate = json.dumps(data, separators=(", ", ":   "), ensure_ascii=False).encode()
    lab.provision(candidate)
    need(lab.fs.pin[0] == candidate, "byte pin khác byte ứng viên")
    again = runner.canon(json.loads(candidate))
    need(runner.digest(again) != runner.digest(candidate), "đối chứng: chuẩn hóa lại cho cùng byte")
    return f"ung_vien {runner.digest(candidate)}; chuan_hoa_lai {runner.digest(again)}"
@case("tc-record-lech-duoi-khoa")
def _():
    for change in ("muc-moi", "so_id"):
        lab = Lab().to(R1)
        measured = lab.ledger().cap_do()
        candidate = lab.candidate(incident=measured["max_seq"], so_id=measured["so_id"])
        old_pin = lab.fs.pin[0]
        if change == "muc-moi":
            lab.admit(R2)
        else:
            lab.fs.dir_id = "DIR-9"
        before = lab.max_seq()
        lab.fs.pin[1] = runner.digest(candidate).encode()
        failed = refusal(lab.ledger().cap_ban, candidate)
        need(failed and ("incident" if change == "muc-moi" else "so_id") in failed, f"{change}: {failed}")
        need(lab.fs.pin[0] == old_pin and lab.max_seq() == before, f"{change}: đã cài hay đã thêm")
@case("tc-operator-chet-giua")
def _():
    lab = Lab(provision=False)
    die_at(lab, "create", 2)
    with contextlib.suppress(Died):
        lab.provision()
    blocked(lab)
    lab.fs.hooks.clear()
    branch = lab.ledger().cap_ban(lab.fs.pin[0])
    need(branch[0] == "tiep" and lab.roles() == ["operator", "operator", "xac:operator"], f"{branch} {lab.roles()}")
    healthy(lab)
@case("tc-run-tron-chuoi")
def _():
    healthy(Lab().to(R1).to(R2))
@case("tc-operator-khong-lien-incident")
def _():
    lab = Lab(provision=False)
    candidate = lab.candidate()
    lab.fs.pin = [candidate, runner.digest(candidate).encode()]
    lab.forge("inflight", None, run_id=R1, C="110.000000", D="5.000000", boot_id="boot-1", luc="10.000000")
    blocked(lab, "không phải operator")
@case("tc-cap-do")
def _():
    fs = FakeFs()
    so = runner.So(fs, KEY)
    first = so.cap_do()
    need(first == dict(so_key=KEY, so_id="DIR-1", max_seq=0, the_he=None, pin_sha256=""), f"{first}")
    khoa = fs.objs["khoa"].id
    lab = Lab()
    names = sorted(lab.fs.objs)
    again = lab.ledger().cap_do()
    need(lab.fs.objs["khoa"].id == "KHOA-1" == khoa and sorted(lab.fs.objs) == names and again["max_seq"] == 2 and again["pin_sha256"] == runner.digest(lab.fs.pin[0]), f"{again}")
def operator_only():
    lab = Lab(provision=False)
    die_at(lab, "create", 2)
    with contextlib.suppress(Died):
        lab.provision()
    lab.fs.hooks.clear()
    return lab
@case("tc-cap-tiep")
def _():
    lab = operator_only()
    pin, before, start = lab.fs.pin[0], lab.max_seq(), len(lab.fs.log)
    branch = lab.ledger().cap_ban(b"{}")
    need(branch[0] == "tiep" and lab.fs.pin[0] == pin and not any(entry[0] == "install_pin" for entry in lab.fs.log[start:]), "cài lại pin")
    need(lab.max_seq() == before + 2 and lab.roles()[-2:] == ["operator", "xac:operator"], f"{lab.roles()}")
    healthy(lab)
@case("tc-cap-tiep-so-quay-lui")
def _():
    lab = rolled_back()
    before, start = sorted(lab.fs.objs), len(lab.fs.log)
    failed = refusal(lab.ledger().cap_ban, lab.fs.pin[0])
    need(failed and "can the he moi; ly_do so-quay-lui" in failed, f"{failed}")
    need(sorted(lab.fs.objs) == before and not any(entry[0] in ("create", "install_pin") for entry in lab.fs.log[start:]), "đã ghi")
    blocked(lab)
class Untouchable:
    """An approval value that cannot be serialised: a key computed from it would fail."""
@case("tc-so-key-on-dinh")
def _():
    need(runner.so_key(dict(PROFILE, approval="a" * 64)) == runner.so_key(dict(PROFILE, approval="b" * 64)) == runner.so_key(dict(PROFILE, approval=Untouchable())) == KEY, "so_key phụ thuộc approval")
    lab = Lab().to(R1)
    khoa = lab.fs.objs["khoa"].id
    lab.provision(lab.candidate())
    need(lab.fs.objs["khoa"].id == khoa and lab.pin()["so_key"] == KEY and lab.pin()["the_he"] == 2, "thế hệ mới không ở đúng thư mục và khóa cũ")
    healthy(lab)
@case("tc-luoc-do-operator")
def _():
    for seq, field, value in ((1, "run_id", R1), (1, "C", "110.000000"), (1, "D", "5.000000"), (1, "boot_id", "boot-1"), (2, "bien_nhan", {})):
        lab = Lab()
        lab.rebuild(seq, lambda data: data.update({field: value}))
        blocked(lab, f"'{field}'")
    lab = Lab().to(R1, "available")
    lab.rebuild(lab.max_seq(), lambda data: data.update(la=1))
    blocked(lab, "'la'")
@case("tc-cap-tiep-sau-run")
def _():
    lab = Lab().to(R1)
    before = sorted(lab.fs.objs)
    failed = refusal(lab.ledger().cap_ban, lab.fs.pin[0])
    need(failed and "can the he moi" in failed and sorted(lab.fs.objs) == before, f"{failed}")
def cap_wrong(field, **change):
    lab = Lab().to(R1)
    candidate = lab.candidate(**change)
    lab.fs.pin[1] = (runner.digest(candidate) if field != "digest" else "0" * 64).encode()
    pin, before, start = lab.fs.pin[0], lab.max_seq(), len(lab.fs.log)
    failed = refusal(lab.ledger().cap_ban, candidate)
    need(failed and f"lech; {field}" in failed, f"{field}: {failed}")
    need(lab.fs.pin[0] == pin and lab.max_seq() == before and not any(entry[0] in ("install_pin", "create") for entry in lab.fs.log[start:]), f"{field}: đã cài hay đã thêm")
@case("tc-cap-digest-lech")
def _():
    cap_wrong("digest")
@case("tc-cap-the-he-sai")
def _():
    cap_wrong("the_he", the_he=5)
@case("tc-cap-incident-sai")
def _():
    cap_wrong("incident", incident=1)
@case("tc-cap-so-id-lech")
def _():
    cap_wrong("so_id", so_id="DIR-9")
@case("tc-cap-profile-lech")
def _():
    cap_wrong("profile", profile=dict(PROFILE, build={}))
@case("tc-xac-operator-khong-cua-H")
def _():
    lab = Lab(provision=False)
    start = len(lab.fs.log)
    lab.provision()
    need(not any(entry[0] == "clock" for entry in lab.fs.log[start:]), "cap đọc đồng hồ")
    healthy(lab)
def denied(platform, rights=None, entry=None, **setup):
    lab = Lab(platform).to(R1)
    if rights is not None:
        lab.fs.dir_denied.discard(rights)
    if entry is not None:
        lab.fs.entry_denied.discard(entry)
    for key, value in setup.items():
        setattr(lab.fs, key, value)
    start = len(lab.fs.log)
    seen = lab.verdict()
    need(not any(entry_[0] == "write" for entry_ in lab.fs.log[start:]), "phép thử quyền đã ghi")
    return lab, seen
@case("tc-muc-mo-ghi-duoc")
def _():
    need("FILE_WRITE_DATA" in denied("windows", entry=0x2)[1], "không nêu quyền")
@case("tc-muc-mo-xoa-duoc")
def _():
    need("mục cuối mở được với DELETE" in denied("windows", entry=0x10000)[1], "không nêu quyền")
@case("tc-muc-mo-ea-duoc")
def _():
    need("FILE_WRITE_EA" in denied("windows", entry=0x10)[1] and "FILE_WRITE_ATTRIBUTES" in denied("windows", entry=0x100)[1], "không nêu quyền")
@case("tc-thu-muc-doi-dacl-duoc")
def _():
    need("WRITE_DAC" in denied("windows", rights=0x40000)[1], "không nêu quyền")
@case("tc-thu-muc-xoa-con-duoc")
def _():
    need("FILE_DELETE_CHILD" in denied("windows", rights=0x40)[1], "không nêu quyền")
@case("tc-thu-muc-chi-them")
def _():
    lab, seen = denied("windows")
    need(seen == "khoe", seen)
    tries = [entry for entry in lab.fs.log if entry[0] == "try_open" and entry[1] is None]
    need(sum(entry[2] == 0x4 and entry[3] == "denied" for entry in tries[-len(runner.WIN_DIR_DENIED):]) == 1 and not any(entry[2] == 0x2 for entry in tries), "thử 0x4 không đúng một lần, hay có thử 0x2")
@case("tc-thu-muc-them-con-duoc")
def _():
    need("FILE_ADD_SUBDIRECTORY" in denied("windows", rights=0x4)[1], "không nêu quyền")
@case("tc-thieu-co-a")
def _():
    need("+a" in denied("posix", dir_flags=0)[1], "không nêu cờ")
@case("tc-muc-thieu-co-i")
def _():
    need("+i" in denied("posix", immutable=False)[1], "không nêu cờ")
def probe_open(step, code=0):
    lab = Lab().to(R1)
    before = {name: (bytes(obj.data), obj.id) for name, obj in lab.fs.objs.items() if runner.ENTRY.fullmatch(name)}
    lab.fs.probes[step] = code
    seen = lab.verdict()
    need({name: (bytes(obj.data), obj.id) for name, obj in lab.fs.objs.items() if runner.ENTRY.fullmatch(name)} == before, "mục đổi byte hay định danh")
    need(all(runner.PROBE.fullmatch(entry[1]) for entry in lab.fs.log if entry[0] == "probe"), "phép thử chạm tên không phải vật thử")
    return seen
@case("tc-vat-thu-unlink-duoc")
def _():
    need("unlink thành công" in probe_open("unlink"), "không chặn")
@case("tc-vat-thu-rename-duoc")
def _():
    need("rename thành công" in probe_open("rename"), "không chặn")
@case("tc-vat-thu-ghi-duoc")
def _():
    need("append thành công" in probe_open("append"), "không chặn")
@case("tc-vat-thu-eacces")
def _():
    need("không tới được cờ" in probe_open("unlink", errno.EACCES), "không nêu lý do riêng")
@case("tc-rename-noreplace")
def _():
    lab = Lab().to(R1)
    healthy(lab)
    renames = [entry for entry in lab.fs.log if entry[0] == "probe" and entry[2] == "rename"]
    need(renames and all(runner.PROBE.fullmatch(entry[3]) and entry[3] != entry[1] and entry[4] is True and entry[5] is False for entry in renames), f"{renames}")
@case("tc-vat-thu-con-lai")
def _():
    lab = Lab().to(R1)
    for _ in range(3):
        healthy(lab)
    need(sum(bool(runner.PROBE.fullmatch(name)) for name in lab.fs.objs) >= 3, "không còn vật thử")
@case("tc-ten-la")
def _():
    lab = Lab()
    lab.fs.objs["la.txt"] = Obj("OBJ-la")
    blocked(lab, "tên lạ")
@case("tc-dat-i-loi")
def _():
    lab = Lab()
    lab.fs.hooks[("mark", named(lab.max_seq() + 1))] = lambda fs, name: (_ for _ in ()).throw(PermissionError(errno.EPERM, "FS_IOC_SETFLAGS: thiếu CAP_LINUX_IMMUTABLE"))
    failed = refusal(lab.admit, R1)
    need(failed and lab.last().torn == "thiếu dấu cam kết", f"{failed}")
    need(not any(entry[0] == "marked" for entry in ops(lab.fs, named(lab.max_seq()))), "đọc lại dấu sau khi đặt dấu lỗi")
    blocked(lab)
@case("tc-khong-doi-ten")
def _():
    for platform in ("posix", "windows"):
        lab = Lab(platform).to(R1)
        healthy(lab)
        need(not any(entry[0] == "remove" for entry in lab.fs.log), f"{platform}: đường công bố bỏ tên")
        need(all(runner.PROBE.fullmatch(entry[1]) for entry in lab.fs.log if entry[0] == "probe" and entry[2] in ("rename", "unlink")), f"{platform}: đổi tên hay xóa ngoài vật thử")
@case("tc-khoa-on-dinh")
def _():
    lab = Lab().to(R1)
    healthy(lab)
    need({entry[2] for entry in lab.fs.log if entry[0] == "lock"} == {"KHOA-1"}, "khóa trên đối tượng khác")
    need(all(entry[-1] for entry in lab.fs.log if entry[0] in ("list", "open_read", "read", "create", "read_pin")), "đọc quyết định ngoài khóa")
@case("tc-dua-admission")
def _():
    lab = Lab()
    lab.admit(R1)
    failed = refusal(lab.admit, R2)
    need(failed and "inflight" in failed, f"{failed}")
def binding(mutate, why):
    """One settling entry wrong in one way: refused on all five paths, `confirm`, `chot`, `xac`, `ket` and admission, without adding an entry. Every argument of a command is set up from the real run before the mutation, as W would have observed it (the `settling` line in `moc`, the receipts); only the `available` named by `chot` is read after it, by number, so that the one wrong thing is the mutated `settling` and the fixture never has to find that run again by the field the mutation changed."""
    def prepared(lab, upto):
        if upto == "settling":
            return lambda: lab.confirm(R1)
        if upto == "available":
            moc, seq = lab.moc(R1), lab.find(R1, "available").seq
            return lambda: lab.ledger().chot(R1, lab.C, seq, runner.digest(lab.entry(seq).raw), moc)
        if upto == "ben":
            slip = lab.slip(R1)
            return lambda: lab.ledger().xac(R1, lab.C, slip)
        if upto == "xac":
            slip = lab.slip_end(R1)
            return lambda: lab.ledger().ket(R1, lab.C, slip)
        return None
    for upto in ("settling", "available", "ben", "xac", "ket"):
        lab = Lab().to(R1, upto)
        command = prepared(lab, upto)
        if command is not None:  # Positive control on an untouched twin: the same prepared command goes through.
            twin = Lab().to(R1, upto)
            need(refusal(prepared(twin, upto)) is None, f"{upto}: đối chứng dương bị từ chối")
        lab.rebuild(lab.find(R1, "settling").seq, mutate)
        before = lab.max_seq()
        failed = blocked(lab) if command is None else refusal(command)
        need(failed and why in failed and lab.max_seq() == before, f"{upto}: {failed}")
@case("tc-settling-digest-sai")
def _():
    binding(lambda data: data.update(digest_E="0" * 64), "digest_E")
@case("tc-settling-judge-khac")
def _():
    binding(lambda data: (data["E"].update(outcome="published"), reset_E(data)), "E.outcome")
@case("tc-profile-khac-pin")
def _():
    binding(lambda data: data.update(profile="khac"), "profile")
@case("tc-approval-khac-pin")
def _():
    binding(lambda data: data.update(approval="0" * 64), "approval")
@case("tc-run-khac")
def _():
    binding(lambda data: data.update(run_id=R3), "run_id")
@case("tc-C-khac")
def _():
    binding(lambda data: data.update(C="111.000000"), "C, D")
def qualification(lab, **config):
    """A qualification as `qualified` would return it, for the injected admission: configuration, observed profile, pinned digest, approval directory, pin and its bytes."""
    settings = dict(du_tru_giay=5, run_seconds=14460)
    settings.update(config)
    for key in [key for key, value in settings.items() if value is KeyError]:
        settings.pop(key)
    return settings, dict(PROFILE, approval=lab.pinned()), lab.pinned(), Path("/sim/approved"), lab.pin(), lab.fs.pin[0]
def admitted(lab, C="110.000000", run=R1, **config):
    return runner.admission(qualification(lab, **config), C, run, lab.fs, lab.clock)
@case("tc-C-da-qua")
def _():
    lab = Lab()
    lab.clock.t, start = 105.5, len(lab.fs.log)
    failed = refusal(admitted, lab)
    need(failed and "C − D ≤ now" in failed and not any(entry[0] == "create" for entry in lab.fs.log[start:]), f"{failed}")
@case("tc-C-qua-xa")
def _():
    lab = Lab()
    start = len(lab.fs.log)
    failed = refusal(admitted, lab, run_seconds=50)
    need(failed and "run_seconds" in failed and not any(entry[0] == "create" for entry in lab.fs.log[start:]), f"{failed}")
@case("tc-D-thieu")
def _():
    texts = set()
    for value in (KeyError, 0, -1):
        lab = Lab()
        start = len(lab.fs.log)
        failed = refusal(admitted, lab, du_tru_giay=value)
        need(failed and "thiếu D hay D ≤ 0" in failed and not any(entry[0] == "create" for entry in lab.fs.log[start:]), f"{value}: {failed}")
        texts.add(failed)
    need(len(texts) == 3, "ba biến thể cùng một thông điệp không nêu giá trị")
@case("tc-run-sai-dang")
def _():
    lab = Lab()
    start = len(lab.fs.log)
    failed = refusal(admitted, lab, run="khong-hex")
    need(failed and "run_id sai dạng" in failed and not any(entry[0] == "create" for entry in lab.fs.log[start:]), f"{failed}")
@case("tc-D-tu-launch")
def _():
    lab = Lab()
    so, C, D, inflight = admitted(lab)
    need(inflight["D"] == "5.000000" and lab.last().data["D"] == "5.000000", f"{inflight['D']}")
    def reached(*_, **__):
        raise AssertionError("qualified được gọi dù argv có --D")
    with patched(runner, "qualified", reached):
        rc, out = said(runner.main, "run", "--C", "110.000000", "--run", R1, "--D", "7")
    need(rc == 2, f"rc {rc}: {out}")
@case("tc-qualified-truoc-D")
def _():
    empty = Path(tempfile.mkdtemp(prefix="wp1685-q-"))
    rc, out = said(runner.run, [], launch=empty / "launch.json", C="110.000000", run_id=R1)
    need(rc == 4 and "parser admission: backend_unqualified" in out and runner.REASONS[2] in out, f"rc {rc}: {out}")
    need("du_tru_giay" not in out and " D " not in out and not any(path.name.startswith("so-") for path in empty.rglob("*")), f"{out}")
@case("tc-cua-runner-C-tru-D")
def _():
    late = Lab()
    late.clock.script = [104.8, 104.8, 104.8, 105.001]
    target = named(late.max_seq() + 1)
    failed = refusal(admitted, late)
    need(failed and not any(entry[0] == "mark" for entry in ops(late.fs, target)), f"ở C − D + 1 ms vẫn ghi: {failed}")
    fine = Lab()
    fine.clock.script = [104.8, 104.8, 104.8, 104.999]
    admitted(fine)
    need(fine.last().torn is None and fine.roles()[-1] == "inflight", "trước C − D không ghi được")
    sup = Lab(C=100.0, D=5.0)
    sup.fs.path = Path("/sim/approved/so-sim")
    seen = []
    with patched(runner, "qualified", lambda launch=None: qualification(sup)), patched(runner, "supervise", lambda config, run_id, key, forward, deadline, guard=(), fixed=None: (seen.append(deadline), ("unconfirmed", 1, {}))[1]):
        rc, out = said(runner.run, [], C="100.000000", run_id=R1, fs=sup.fs, clock=Clock(0.2, sup.fs))
    need(len(seen) == 1 and mark(seen[0]) == "95.000000", f"E3-B deadline={mark(seen[0]) if seen else None}, cần 95.000000 (rc={rc}: {out})")
    return f"supervise deadline={mark(seen[0])}"
@case("tc-H-theo-cutoff")
def _():
    for confirm_at, fine in ((31.0, False), (29.0, True)):
        lab = Lab(C=100.0, D=5.0, H=30.0)
        lab.admit(R1)
        need(lab.settle(R1, t=20.0)[0] == "settling", "không settle được")
        failed = refusal(lab.confirm, R1, t=confirm_at)
        if fine:
            need(not failed and lab.roles()[-1] == "available", f"ở 29 s: {failed}")
        else:
            need(failed and "available" not in lab.roles() and lab.roles()[-1] == "muon", f"ở 31 s: {lab.roles()}")
            blocked(lab, "HONG")
@case("tc-cutoff-runner-min")
def _():
    H = runner.fixed_cutoff(104, 95.0, clock=lambda: 94.0)
    need(H == 95.0 and runner.take_cutoff(H, 90, 95.0) == 95.0, f"H {H}")
    lab = Lab(C=100.0, D=5.0, H=95.0)
    lab.admit(R1)
    state = lab.settle(R1)
    need(state[0] == "settling" and runner.settling_line(state[1]).endswith(f"H 95.000000; quyet_luc {mark(30.0)}") and state[1]["E"]["cutoff"] == 95.0, runner.settling_line(state[1]))
def stub_cycle():
    cycle = object.__new__(runner.Lifecycle)
    cycle.fixture, cycle.trace, cycle.outcome, cycle.cutoff, cycle.sealed, cycle.expected, cycle.handed, cycle.peers, cycle.owned = {}, [], "idle", None, {}, None, [], {}, []
    cycle.names, cycle.publish_started, cycle.common = ["/sim/receipt.json", "/sim/receipt.tmp"], False, dict(dir="/sim", dir_id="D1")
    class Role:
        process, late, signs, job = type("P", (), dict(pid=1))(), [], {}, None
    cycle.actors = {"observer": Role()}
    cycle.ask = lambda role, limit, **message: cycle.note(message["op"], role=role, reply={}) or {}
    cycle.halt = lambda role, limit: True
    return cycle
@case("tc-cutoff-khong-request")
def _():
    cycle = stub_cycle()
    limit = runner.cleanup_limit(None, runner.now(), runner.now() + 30)
    result = cycle.finish(limit, None, exit_at=1.0)
    need(cycle.cutoff is None and result["cutoff"] is None and result["outcome"] == "unconfirmed" and runner.judge(result) == "unconfirmed", f"E.cutoff {result['cutoff']}, outcome {result['outcome']}")
    lab = Lab().to(R1, "inflight")
    rc, out = said(runner.settle_run, lab.ledger(), R1, dict(result, run_id=R1), 0)
    need(rc == 5 and out == f"parser profile: khong-khoe — unconfirmed; run {R1}" and lab.roles() == ["operator", "xac:operator", "inflight", "suspended"], f"rc {rc}: {out}; {lab.roles()}")
@case("tc-khong-khoe-suspended")
def _():
    lab = Lab().to(R1, "inflight")
    rc, out = said(runner.settle_run, lab.ledger(), R1, dict(lab.evidence(R1), outcome="exit_late"), 0)
    need(rc == 5 and out == f"parser profile: khong-khoe — exit_late; run {R1}" and "settling" not in lab.roles() and lab.roles()[-1] == "suspended", f"rc {rc}: {out}")
@case("tc-han-run-wrapper")
def _():
    argv = runner.wrapper_argv(dict(pwsh="pwsh"), "kenh", "nonce", 95.0, ["-ChiCa", "t1"])
    need(argv[argv.index("-HanRun") + 1] == "95.000000" and argv[-2:] == ["-ChiCa", "t1"], f"{argv}")
@case("tc-chot-sai-muc-cuoi")
def _():
    lab = Lab().to(R1, "available")
    need(refusal(lab.chot, R1, seq=lab.max_seq() - 1) and lab.roles()[-1] == "available", "chot nhận seq khác")
@case("tc-chot-loai-khac")
def _():
    """The settling line handed back at `chot` names another kind of ending, everything else the same: refused by the line the ledger rebuilds."""
    lab = Lab().to(R1, "available")
    available, moc = lab.find(R1, "available"), lab.moc(R1)
    lab.clock.t = 32.0
    got = refusal(lab.ledger().chot, R1, lab.C, available.seq, runner.digest(available.raw), moc.replace("settling — idle", "settling — recovered"))
    need("settling — idle" in moc and lab.roles()[-1] == "available" and got and "moc_truoc_chot" in got, f"đổi loại kết cục trong dòng settling: {got}, sổ {lab.roles()[-1]}")
@case("tc-chot-qua-cua")
def _():
    lab = Lab().to(R1, "available")
    target = named(lab.max_seq() + 1)
    failed = refusal(lab.chot, R1, t=100.0)
    need(failed and not any(entry[0] == "create" and entry[1] == target and json.loads(bytes(lab.fs.objs[target].data) or b"{}").get("kind") == "ben" for entry in lab.fs.log), "đã tạo tên ben")
    need("ben" not in lab.roles() and lab.roles()[-1] == "muon", f"{lab.roles()}")
    blocked(lab, "HONG")
def late_after_flush(step):
    lab = Lab().to(R1, "available" if step == "ben" else "ben")
    target = named(lab.max_seq() + 1)
    lab.fs.hooks[("flush", target)] = lambda fs, name: setattr(lab.clock, "t", 100.0)
    need(refusal(lab.chot if step == "ben" else lab.xac, R1), f"{step} vẫn thành công")
    need(lab.entry(int(target[:12])).torn and lab.roles()[-1] == "muon", f"{lab.roles()}")
    blocked(lab)
@case("tc-chot-qua-cua-sau-fsync")
def _():
    late_after_flush("ben")
@case("tc-xac-qua-cua-sau-fsync")
def _():
    late_after_flush("xac")
@case("tc-xac-C-cong-4")
def _():
    lab = Lab().to(R1, "ben")
    with lab.cli():
        lab.clock.t = lab.C + 4
        rc, out = said(runner.xac, mark(lab.C), R1, json.dumps(lab.slip(R1)))
    need(rc != 0 and "muon" in out and lab.roles()[-1] == "muon", f"G6: {rc} {out}")
    blocked(lab)
@case("tc-boot-id-khac")
def _():
    lab = Lab().to(R1)
    lab.rebuild(lab.find(R1, "available").seq, lambda data: data.update(boot_id="boot-2"))
    blocked(lab, "boot_id")
@case("tc-dong-ho-dung")
def _():
    lab = Lab().to(R1, "available")
    lab.chot(R1, t=99.99)
    need(lab.last().torn is None and lab.roles()[-1] == "ben", "đồng hồ đứng trước cửa mà không đặt dấu")
@case("tc-dong-ho-nhay")
def _():
    lab = Lab()
    target = named(lab.max_seq() + 1)
    lab.clock.script = [10.0, 200.0]
    failed = refusal(lab.admit, R1)
    need(failed and not any(entry[0] == "mark" for entry in ops(lab.fs, target)), "đặt dấu sau phép so thấy qua cửa")
    need(lab.last().torn is None and lab.roles()[-1] == "muon", "muon không có dấu riêng")
    blocked(lab)
def qlab(root, observed=None, record_profile=None, skip=()):
    """A synthetic lab on disk for `qualified(launch=..., observe=observe)`: launch.json, record.json, digest."""
    root.mkdir(parents=True, exist_ok=True)
    config = dict(lab=str(root), store=str(root), uids=[1000, 1001], pwsh="pwsh", observed=observed or {}, du_tru_giay=5)
    approved = runner.approved_dir(config, root / "launch.json")
    approved.mkdir(parents=True, exist_ok=True)
    seen = observe(config, None)
    approved_profile = {key: value for key, value in seen.items() if key != "approval"}
    approved_profile.update(record_profile or {})
    record = runner.canon(dict(kind="approved", receipts=["audit"], not_after=time.time() + 600, profile=approved_profile, so_key=runner.so_key(seen), the_he=1, incident=0, so_id="DIR-1"))
    if "launch" not in skip:
        (root / "launch.json").write_bytes(json.dumps(config).encode())
    if "record" not in skip:
        (approved / "record.json").write_bytes(record)
    (approved / "digest").write_bytes(runner.digest(record).encode())
    return root / "launch.json"
def qualify_reason(number, launch):
    try:
        runner.qualified(launch, observe=observe)
    except runner.Refused as exc:
        text = str(exc)
        need(runner.REASONS[number] in text and not any(runner.REASONS[other] in text for other in runner.REASONS if other != number), f"nguyên nhân {number}: {text}")
        need(not any(path.name.startswith("so-") for path in Path(launch).parent.rglob("*")), "có hiệu ứng: thư mục sổ")
        return text
    raise AssertionError(f"nguyên nhân {number}: qualified không từ chối")
def qualify_control(root):
    """The positive control on the same call: the correct lab qualifies, and the same admission the runner uses is green on a simulated ledger."""
    launch = qlab(root / "doi-chung")
    qualification = runner.qualified(launch, observe=observe)
    config, seen, pinned, approved, record, pin_bytes = qualification
    fs, clock = FakeFs(), Clock(10.0)
    fs.prepare()
    fs.pin = [pin_bytes, pinned.encode()]
    runner.So(fs, runner.so_key(seen), clock).cap_ban(pin_bytes)
    so, C, D, inflight = runner.admission(qualification, "110.000000", R1, fs, clock)
    need(inflight["kind"] == "inflight", "đối chứng không xanh")
QROOT = []
def qroot():
    if not QROOT:
        QROOT.append(Path(tempfile.mkdtemp(prefix="wp1685-q-")))
    return QROOT[0]
@case("tc-cha-khong-dat")
def _():
    qualify_control(qroot() / "cha")
    qualify_reason(1, qroot() / "khong-co" / "launch.json")
    loose = qroot() / "cha-loose"
    loose.mkdir(exist_ok=True)
    qualify_reason(1, loose / "launch.json")
@case("tc-thieu-launch")
def _():
    qualify_control(qroot() / "launch")
    (qroot() / "trong").mkdir(exist_ok=True)
    qualify_reason(2, qroot() / "trong" / "launch.json")
@case("tc-thieu-record")
def _():
    qualify_control(qroot() / "record")
    qualify_reason(3, qlab(qroot() / "thieu-record", skip=("record",)))
@case("tc-sai-head")
def _():
    qualify_control(qroot() / "head")
    qualify_reason(4, qlab(qroot() / "sai-head", record_profile=dict(source=["0" * 40, "d" * 40])))
@case("tc-sai-tree")
def _():
    qualify_control(qroot() / "tree")
    qualify_reason(5, qlab(qroot() / "sai-tree", record_profile=dict(source=["c" * 40, "0" * 40])))
@case("tc-sai-build")
def _():
    qualify_control(qroot() / "build")
    qualify_reason(6, qlab(qroot() / "sai-build", record_profile=dict(build={name: "0" * 64 for name in runner.BUILD})))
# ---- Bàn giao (Y2): dòng, trường, byte và run.
def published(lab, run, change=None):
    """A complete publication; `change` edits it before it is numbered."""
    E = lab.evidence(run, path="published")
    if change:
        change(E)
    E["trace"] = [dict(entry, n=index, at=round(10.5 + 0.02 * index, 4)) for index, entry in enumerate(E["trace"], 1)]
    E["exit_at"] = float(round(of(E, "read", "observer")["at"] - 0.01, 4))
    return E
def of(E, event, role):
    return next(entry for entry in E["trace"] if (entry["event"], entry.get("role")) == (event, role))
def only(what, change, judged=True):
    """One change in an otherwise complete publication: unbroken it settles; broken, the predicate (unless `judged` says the ledger alone decides), the settlement and the next admission all refuse."""
    lab = Lab().to(R1, "inflight")
    whole = published(lab, R1)
    need(runner.judge(whole) == "published" and lab.settle(R1, E=whole)[0] == "settling", f"đối chứng dương không còn khỏe: {runner.judge(whole)}")
    lab = Lab().to(R1, "inflight")
    broken = published(lab, R1, change)
    need(runner.judge(broken) == ("unconfirmed" if judged else "published"), f"{what}: judge nói {runner.judge(broken)}")
    state = lab.settle(R1, E=broken)[0]
    need(state != "settling", f"{what}: bảng E của sổ vẫn nhận")
    need(refusal(lab.admit, R2), f"{what}: admission kế vẫn nhận")
@case("tc-bg-dong")
def _():
    lab = Lab().to(R1, "inflight")
    E, data = published(lab, R1), payload(R1)
    line, sha = runner.settling_line(lab.settle(R1, E=E)[1]), runner.digest(data)
    need(f"; ban_giao {REF}:{CHA}:{len(data)}:{sha}; H " in line, line)
    need(runner.ban_giao_line(R1, E) == f"parser ban-giao: published; run {R1}; id {REF}; parent {CHA}; bytes {len(data)}; sha256 {sha}; hex {data.hex()}", "dòng bàn giao sai grammar")
    other = data.hex() + "20"
    def shown(E):  # Every value the two lines carry, by its own name.
        parts, (ref, parent, count, sha) = dict(part.split(" ", 1) for part in runner.ban_giao_line(R1, E).split("; ")[1:]), runner.ban_giao(E).split(":")
        return {**{f"giao.{name}": value for name, value in parts.items()}, "settling.id": ref, "settling.parent": parent, "settling.bytes": count, "settling.sha256": sha}
    for name, change, moved in (  # One source changed at a time: exactly the values the specification takes from it move.
            ("seal.id", lambda E: of(E, "seal", "keeper")["reply"].update(id=oid("0B")), {"giao.id"}), ("seal.dir", lambda E: of(E, "seal", "keeper")["reply"].update(dir=oid("0B")), {"giao.parent"}),
            ("seal.sha256", lambda E: of(E, "seal", "keeper")["reply"].update(sha256="e" * 64), {"giao.sha256"}), ("E.hex", lambda E: E.update(hex=other), {"giao.bytes", "giao.hex"}),
            ("observer.id", lambda E: of(E, "read", "observer")["reply"].update(id=oid("0B")), {"settling.id"}), ("observer.hex", lambda E: of(E, "read", "observer")["reply"].update(hex=other), {"settling.bytes", "settling.sha256"}),
            ("dir_id", lambda E: E.update(dir_id=oid("0B")), {"settling.parent"}), ("observer.sha256", lambda E: of(E, "read", "observer")["reply"].update(sha256="e" * 64), set()),
            ("verifier", lambda E: of(E, "read", "verifier")["reply"].update(id=oid("0B"), sha256="e" * 64), set()), ("sealed", lambda E: E["sealed"].update(id=oid("0B"), sha256="e" * 64), set()), ("expected", lambda E: E.update(expected="e" * 64), set())):
        changed = json.loads(json.dumps(E))
        change(changed)
        before, after = shown(E), shown(changed)
        need({key for key in before if before[key] != after[key]} == moved, f"đổi {name} làm đổi {sorted(key for key in before if before[key] != after[key])}, cần {sorted(moved)}")
    need({runner.ban_giao(dict(E, outcome=outcome)) for outcome in ("recovered", "idle")} == {"khong"}, "recovered hay idle vẫn khai bàn giao")
@case("tc-bg-cung-do-dai-sai-byte")
def _():
    other = payload(R2).hex()
    only("byte khác cùng độ dài", lambda E: (E.update(hex=other), of(E, "read", "observer")["reply"].update(hex=other)))
@case("tc-bg-hex-khac-luot-doc")
def _():
    only("lượt đọc của observer có byte khác", lambda E: of(E, "read", "observer")["reply"].update(hex=(payload(R1) + b" ").hex()))
    only("không có byte nào", lambda E: (E.update(hex=None), of(E, "read", "observer")["reply"].pop("hex")))
@case("tc-bg-sai-id")
def _():
    only("observer đọc định danh khác", lambda E: of(E, "read", "observer")["reply"].update(id=oid("0B")))
    only("observer báo SHA-256 khác", lambda E: of(E, "read", "observer")["reply"].update(sha256="e" * 64))
@case("tc-bg-sai-cha")
def _():
    only("keeper niêm ở thư mục khác", lambda E: E.update(dir_id=oid("0D")))
    only("không ai nêu thư mục", lambda E: (E.update(dir_id=None), of(E, "seal", "keeper")["reply"].update(dir=None)))
    only("vai khác trả lời seal", lambda E: of(E, "seal", "keeper").update(role="publisher"))  # The answer of another role is not the keeper's.
    only("keeper trả lời seal hai lần", lambda E: E["trace"].insert(E["trace"].index(of(E, "seal", "keeper")) + 1, json.loads(json.dumps(of(E, "seal", "keeper")).replace(CHA, oid("0D")))))  # Two answers to one seal: which directory it was is unknown.
    only("vai khác cũng trả lời seal", lambda E: E["trace"].insert(E["trace"].index(of(E, "seal", "keeper")) + 1, dict(of(E, "seal", "keeper"), role="publisher")))
@case("tc-bg-run-trong-byte")
def _():
    def foreign(E):  # Consistent everywhere: only the run named inside the bytes is another one.
        old, new = payload(R1), payload(R2)
        E.update(json.loads(json.dumps(E).replace(old.hex(), new.hex()).replace(runner.digest(old), runner.digest(new))))
    only("run khác trong byte", foreign, judged=False)
    idle = Lab().to(R1, "inflight")
    try:
        state = idle.settle(R1, E=idle.evidence(R1))[0]
    except Exception as exc:  # An idle run hands over no bytes: nothing there to read.
        state = f"{type(exc).__name__}: {exc}"
    need(state == "settling", f"bảng E từ chối lượt idle: {state}")
    for what, data, want in (("đúng", payload(R1), R1), ("viết bằng ký tự thoát", payload(R1).replace(b"run_id", b"run\\u005fid"), R1), ("lặp", b'{"run_id": "x", "run_id": "%s"}' % R1.encode(), None), ("lặp qua ký tự thoát", b'{"run\\u005fid": "x", "run_id": "%s"}' % R1.encode(), None),
                             ("lặp ngược", b'{"run_id": "%s", "run\\u005fid": "x"}' % R1.encode(), None), ("lồng", b'{"a": {"run_id": "%s"}}' % R1.encode(), None), ("NaN", b'{"a": NaN, "run_id": "%s"}' % R1.encode(), None), ("Infinity", b'{"a": -Infinity, "run_id": "%s"}' % R1.encode(), None), ("khóa khác lặp", b'{"a": 1, "a": 1, "run_id": "%s"}' % R1.encode(), None), ("khóa lồng lặp", b'{"a": {"b": 1, "\\u0062": 1}, "run_id": "%s"}' % R1.encode(), None),
                             ("UTF-16", payload(R1).decode().encode("utf-16"), None), ("có BOM", b"\xef\xbb\xbf" + payload(R1), None), ("lồng quá sâu", b"[" * 200000, None), ("không phải object", b"[]", None), ("không phải UTF-8", b"\xff", None), ("vắng", b"{}", None)):
        try:
            seen = runner.payload_run(data)
        except Exception as exc:  # Never an exception to its caller either.
            seen = type(exc).__name__
        need(seen == want, f"run trong byte, ca {what}: {seen}")
# ---- Nối thật: `runner.run` với Lifecycle, `judge`, sổ và dòng lệnh thật; chỉ hệ điều hành, tiến trình và kênh là giả.
class FakeOs:
    def __init__(self, uids, world):
        self.uids, self.world, self.proc_fds = uids, world, {}
    __getattr__ = lambda self, name: getattr(os_real, name, 0) if name.startswith(("O_", "CLONE_")) else getattr(os_real, name)
    mkdir = lambda self, path, mode=0o777, dir_fd=None: self.world.make(self.world.paths[dir_fd] + "/" + path if dir_fd is not None else path)
    fstat = lambda self, handle: type("St", (), dict(st_uid=self.world.pfd_uids.get(p := self.proc_fds[handle][0], self.uids[p]), st_ino=p, st_mode=0o40555))() if handle in self.proc_fds else type("St", (), dict(st_uid=0, st_ino=1, st_mode=0o40755))()
    geteuid, urandom, chown, killpg, kill, dup = (lambda self: 0), (lambda self, c: b"\0" * c), (lambda self, *_: None), (lambda self, *_: None), (lambda self, *_: None), (lambda self, fd: self.world.issue("stdout"))
    getpgid = lambda self, pid: 1 if (self.world.bad_pgrp == pid or self.world.stray(pid, base := 50 if pid == 77 and "namespace" in self.world.roles.values() else (pid - 500 if pid - 500 in self.world.roles else pid))) else base
    def open(self, path, flags, dir_fd=None):
        full = f"{self.proc_fds[dir_fd][1]}/{path}" if dir_fd in self.proc_fds else (self.world.paths[dir_fd] + "/" + str(path) if dir_fd else str(path))
        if not full.startswith("/proc/"):
            return self.world.opened(full, 0, "posix")
        if (pid := int(full.split("/")[2])) not in self.uids or self.world.dead_proc == pid:
            raise ProcessLookupError(pid)
        self.proc_fds[h := self.world.issue(f"proc:{pid}:{Path(full).name}")] = (pid, full)
        return h
    def read(self, handle, count):
        if handle not in self.proc_fds:
            return os_real.read(handle, count)
        if (pid := self.proc_fds[handle][0]) in self.world.bad_stat:
            return b"corrupt\n"
        base, role = (b_ := 50 if pid == 77 and "namespace" in self.world.roles.values() else (pid - 500 if pid - 500 in self.world.roles else pid)), ("wrapper" if pid == 77 else self.world.roles.get(b_))
        dead = (pid > 500 and self.world.dies == f"con:{role}") or (pid == 77 and self.world.dies == "wrapper") or self.world.zombie_proc == pid
        pgrp = self.world.stat_pgrps.get(pid, 1 if (self.world.how == f"ngoai-nhom-{role}" or self.world.bad_pgrp == pid) else base)
        return f"{pid} (python3) {'Z' if dead else 'S'} 1 {pgrp} {pgrp}\n".encode()
    close = lambda self, handle: (self.proc_fds.pop(handle, None), None if self.world.close(handle) else (_ for _ in ()).throw(OSError(errno.EIO, "đóng thất bại")))[1]
    stat = lambda self, path, **more: os_real.stat(path, **more) if not str(path).startswith("/proc/") else (_ for _ in ()).throw(ProcessLookupError(path)) if (pid := int(str(path).split("/")[2])) not in self.uids or self.world.dead_proc == pid else type("St", (), dict(st_uid=self.uids[pid], st_ino=pid))()
os_real, ACTOR, PosixSimPath = runner.os, runner.Actor, type("PosixSimPath", (type(Path()),), dict(__str__=lambda self: super(PosixSimPath, self).__str__().replace("\\", "/")))
class Lines(runner.queue.Queue):
    __init__ = lambda self, world: (super(Lines, self).__init__(), setattr(self, "world", world))[0]
    get = lambda self, block=True, timeout=None: (setattr(self.world.clock, "t", self.world.clock.t + (timeout or 0)) if self.empty() else None) or super(Lines, self).get(False)
class World:
    def __init__(self, tmp, run, how, windows, fail=None):
        self.tmp, self.run, self.how, self.windows, self.fail, self.starts, self.data, self.shown, self.argv, self.replies, self.trace, self.asked, self.last = tmp, run, how, windows, fail, [], None, False, None, [], [], None, None
        self.sent, self.code, self.script, self.mute, self.twist, self.unread, self.members, self.peer, self.quits, self.garbled, self.dies = None, None, None, None, {}, {}, {}, None, None, None, None
        self.sids, self.uids_map, self.pfd_uids, self.stat_pgrps, self.bad_stat, self.unlowered, self.wrapper_exited, self.token_deny, self.dead_proc, self.zombie_proc, self.bad_pgrp, self.strip_sync, self.token_kind, self.access_map, self.aux_handles, self.aux_asks, self.aux_fail = {}, {}, {}, {}, set(), False, False, None, None, None, None, False, 25, {}, set(), 0, None
        (self.how, _, self.muon), self.object, self.levels, self.token, self.token_child, self.child_handles, self.shares = how.partition("|"), "none", {}, None, False, set(), {}
        self.ids, self.paths, self.names, self.closed, self.asks, self.calls, self.kept, self.roles, self.ops, self.lines, self.ends = {}, {}, {}, [], 0, [], [], {}, [], Lines(self), 0
    gone = property(lambda self: self.lines.empty() if self.quits is None else 0 < self.quits <= len(self.replies))
    exit = property(lambda self: 137 if self.how == "thoat-137" else self.code or 0)
    issue = lambda self, what: self.ids.__setitem__(h := 1001 + len(self.ids), what) or h
    identity = lambda self, handle: (_ for _ in ()).throw(OSError(errno.EBADF, "handle đã đóng")) if handle in self.closed else self.ids[handle]
    def close(self, handle):
        need(handle not in self.closed and handle in self.ids, f"đóng tham chiếu không được cấp hay đã đóng: {handle}")
        idx = (setattr(self, "aux_asks", self.aux_asks + 1) or self.aux_asks - 1) if (aux := handle in self.aux_handles) else (setattr(self, "asks", self.asks + 1) or self.asks - 1)
        return False if idx == (self.aux_fail if aux else self.fail) else (self.closed.append(handle), handle in self.paths and self.calls.append(("close", Path(self.paths[handle]).name)), True)[2]
    make = lambda self, path: (os_real.makedirs(path), self.calls.append(("make", Path(path).name)), self.names.__setitem__(Path(path), oid("0C" if Path(path).name.startswith("packet-loop-") else "0E", self.windows)))[0]
    def opened(self, path, access, share, mode=3, flags=0):
        _ = (self.make(path), self.shares.__setitem__(Path(path).name, share)) if mode == 1 else self.calls.append(("open", Path(path).name, share))
        self.paths[handle := self.issue(oid(f"{len(self.ids):02X}", self.windows) if self.how == "cha-khac" and mode != 1 else self.names.get(Path(path), oid("0F", self.windows)))] = str(path)
        return handle
    def actor(self, role, argv=None, **options):
        world, pid = self, 50 + len(self.starts)
        self.starts.append(role)
        self.roles[pid] = role
        class Fake(ACTOR):
            def __init__(self):
                self.job = 0 if world.how == f"khong-job-{role}" else world.issue(f"job:{role}") if world.windows else pid
                self.late, self.asked, self.kin, self.replies, self.whole = [], {99: ("held", None)}, [], runner.queue.Queue(), role != world.garbled
                self.reader = type("T", (), dict(join=lambda self, limit: None, is_alive=lambda self: False))()
                self.lowered = bool(world.windows and role in runner.LOWERED and not world.unlowered)
                _ = world.windows and role in runner.LOWERED and world.how != f"sai-principal-{role}" and world.levels.__setitem__(role, runner.LOW)
                _ = role in world.unread and self.replies.put(world.unread[role])
                exited = lambda: (world.windows and world.wrapper_exited and role == "wrapper") or (world.windows and role == "wrapper" or world.how == "namespace-chet" and role == "namespace") and world.gone or role == world.dies and f"ready:{role}" in world.ops
                self.process = type("P", (), dict(pid=pid, _handle=10**6 + pid, returncode=property(lambda self: world.exit), poll=lambda self: 0 if exited() else None, kill=lambda self: None))()
            signs = property(lambda self: dict(exit=world.exit) if (world.gone or world.wrapper_exited and role == "namespace") and world.how != "namespace-chet" else {})
            left = lambda self: 0
            def ask(self, limit, op, **more):
                if runner.now() >= limit:
                    return None
                reply, self.seq = world.answer(role, pid, op, more), getattr(self, "seq", 0) + 1
                reply = {k: v for k, v in {**reply, "seq": self.seq, **world.twist.get(f"{op}:{role}", {})}.items() if v is not KeyError} if reply else reply
                if op == "loaded" and reply and not runner.WHOLE(reply.get("seq")):
                    self.whole = False
                    return None
                if op == "loaded" and reply and reply["seq"] != self.seq:
                    return self.keep(reply)
                _ = world.muon == f"{op}:{role}" and setattr(world.clock, "t", limit + 0.001)
                return reply
        self.argv, runner.os.uids[77], base_u = argv or self.argv, 7 if self.how == "sai-principal-wrapper" else self.uids_map.get("wrapper", 1000), options.get("user") if options.get("user") is not None else 0
        _ = self.wrapper_exited and not self.windows and setattr(self, "dead_proc", 77)
        runner.os.uids[pid] = 7 if self.how == f"sai-principal-{role}" else self.uids_map.get(role, base_u)
        runner.os.uids[pid + 500] = 7 if self.how == f"sai-principal-con-{role}" else self.uids_map.get(f"con:{role}", runner.os.uids[pid])
        _ = role in ("verifier", "observer", "worker") and (self.how == f"sai-principal-{role}" and self.pfd_uids.setdefault(pid, base_u), self.how == f"sai-principal-con-{role}" and self.pfd_uids.setdefault(pid + 500, base_u))
        return Fake()
    def answer(self, role, pid, op, more):
        sha, ref, stg, par = self.data and runner.digest(self.data), oid("0A", self.windows), oid("5A", self.windows), oid("5B", self.windows)
        self.argv = more.get("argv") or self.argv
        self.ops.append(f"{op}:{role}")
        if f"{op}:{role}" == dict(PATHS_NOI).get(self.how, (None,))[0] or self.how == f"mat:{op}:{role}":
            return None
        if op == "seal":
            if self.how == "niem-loi":
                return dict(error="OSError: publication directory is not the provisioned object")
            self.data, self.kept, self.object = bytes.fromhex(more["data"]), ["kept", "dir"], "held"
            return dict(id=ref, sha256=runner.digest(self.data), dir=more["dir_id"], ms=[1])
        if op == "ready":
            child = self.how == f"sai-principal-con-{role}" or f"con:{role}" in self.sids or f"con:{role}" in self.uids_map or self.dies == f"con:{role}" or self.bad_pgrp == pid + 500 or pid + 500 in self.pfd_uids or pid + 500 in self.stat_pgrps
            return dict(role=role, pid=pid + 500 if child else pid, wrote=role == "worker" or None, denied=[True] * len(runner.WRITES) * len(runner.cells(role, more)) if role in runner.LOWERED else None)
        _ = op == "install" and setattr(self, "shown", True)
        if op == "revoke":
            if role == "keeper" and "kept" not in self.kept:
                return dict(revoked=False)
            self.kept, self.object = (["dir"], "gone") if role == "keeper" else (self.kept, self.object)
            return dict(revoked=True, id=ref)
        return {"loaded": dict(pid=pid), "enter": dict(pid=77, rights=[self.how != "thieu-quyen"] * (3 + len(more.get("guard") or ())), principal="p"), "give": dict(handle=7 if self.windows else None, to=more.get("pid")), "adopt": dict(id=ref, pid=pid), "held": dict(id=ref, pid=pid), "install": dict(installed=True), "read": dict(id=ref, sha256=sha, **(dict(hex=self.data.hex()) if more.get("whole") else {})) if self.data else None, "stage": dict(path="/noi/khac/stage" if self.how == "stage-noi-khac" else str(runner.Path(more.get("region") or "") / f"packet-loop-{self.run}" / "stage") if self.windows else str(runner.Path(more.get("dir") or "") / "stage"), identity=stg) if more.get("parent") == par else dict(error="stage parent is not a run directory of the granted region"), "seal-stage": dict(custody="sealed", identity=stg, members=3, inventory=more.get("ledger")), "release": dict(custody="gone", identity=stg, inventory=D64 if any(done.startswith("seal-stage") for done in self.ops) else None), "close": dict(refs=list(self.kept), object=self.object, made=None if self.object == "none" else ref, closed=[True] * len(self.kept)), "absent": dict(path=more.get("path"), absent=True, note="vắng")}.get(op)
    def stray(self, raw_pid, base=None):
        role = "wrapper" if raw_pid == 77 and not self.windows else self.roles.get(base or raw_pid)
        self.members[role] = self.members.get(role, 0) + 1
        return (self.how == "ngoai-nhom" and role == "observer") or self.how == f"ngoai-nhom-{role}" or "seal:keeper" in self.ops and (self.how, role) in (("roi-nhom", "recovery"), ("roi-nhom-publisher", "publisher"))
    def api(self):
        world = self
        owner = lambda h: "launcher" if (h := getattr(h, "value", h)) == 1 else world.roles[h - 10**6] if h >= 10**6 else str(world.ids[h]).split(":")[-1]
        def open_process(_, access, inherit, pid):
            if (pid := pid & ((1 << 32) - 1)) % 500 not in world.roles or access != 0x101400 and world.how in ("nhom-kin", "nhom-da-het") and pid > 500:
                return 0
            world.access_map[handle := world.issue(("" if access == 0x101400 else "kin:") + world.roles[pid % 500])] = access & ~0x100000 if world.strip_sync else access
            _ = pid > 500 and world.child_handles.add(handle)
            _ = access == 0x101400 and world.roles[pid % 500] == "wrapper" and world.aux_handles.add(handle)
            return handle
        def in_job(_, handle, job, answer):
            if not (world.access_map.get(raw := getattr(handle, "value", handle), 0x1FFFFF) & 0x1400):
                return 0
            answer._obj.value = world.ids[job] == f"job:{(who := owner(raw))}" and world.how not in ("ngoai-nhom", f"ngoai-nhom-{who}") and not (world.how.startswith("roi-nhom") and world.stray(next(p for p, r_ in world.roles.items() if r_ == who)))
            return world.how != "nhom-khong-hoi-duoc"
        listed = lambda _, job, kind, data, size, more: (runner.struct.pack_into("<LLQQ", data, 0, 3 if world.how == "nhom-thieu" else 2, 2, p := next(p for p, r_ in world.roles.items() if world.ids[job] == f"job:{r_}"), p + 500), world.how != "nhom-khong-doc")[1]
        def open_token(_, process, access, token):
            if not (world.access_map.get(raw := getattr(process, "value", process), 0x1FFFFF) & 0x1400) or world.token_deny == (who := owner(raw)):
                return 0
            token._obj.value = issued = world.issue(f"token:{who}")
            _ = raw in world.child_handles and world.child_handles.add(issued)
            return 1
        def read_token(_, token, kind, data, size, needed):
            _ = kind == 1 and world.aux_handles.add(token.value)
            needed._obj.value, world.token, world.token_kind, world.token_child = 8, world.ids[token.value].split(":")[1], kind, token.value in world.child_handles
            return data is not None
        def name_sid(_, sid, text):
            key = f"con:{world.token}" if world.token_child and f"con:{world.token}" in world.sids else world.token
            text._obj.value = world.sids.get(key, world.sids.get("launcher", "S-1-5-21-1000")) if world.token_kind == 1 else ("S-1-16-8192" if world.token_child and world.how == f"sai-principal-con-{world.token}" else world.levels.get(world.token, "S-1-16-8192"))
            return 1
        sid_of = lambda _, level, sid: (setattr(sid._obj, "value", 1), setattr(world, "level", level), 1)[2]
        write_token = lambda _, token, kind, label, size: (world.levels.__setitem__(who, world.level) if world.how != f"sai-principal-{(who := world.ids[token.value].split(':')[1])}" else None, 1)[1]
        wait_one = lambda _, h, ms: 0xFFFFFFFF if not (world.access_map.get(raw := getattr(h, "value", h), 0x1FFFFF) & 0x100000) else 0 if ((who := owner(raw)) == world.dies and f"ready:{who}" in world.ops or raw in world.child_handles and world.dies == f"con:{who}") else 258
        yes, real = (lambda *_: 1), runner.ctypes
        kernel = type("K", (), dict(TerminateJobObject=yes, CloseHandle=lambda _, h: world.close(h), OpenProcess=open_process, IsProcessInJob=in_job, QueryInformationJobObject=listed, GetCurrentProcess=lambda _: 1, WaitForSingleObject=wait_one))()
        security = type("A", (), dict(OpenProcessToken=open_token, GetTokenInformation=read_token, ConvertSidToStringSidW=name_sid, ConvertStringSidToSidW=sid_of, SetTokenInformation=write_token, ConvertStringSecurityDescriptorToSecurityDescriptorW=yes, SetKernelObjectSecurity=yes))()
        Types = type("Types", (), dict(WinDLL=staticmethod(lambda *_, **__: security), get_last_error=staticmethod(lambda: 87 if world.how == "nhom-da-het" else 5), __getattr__=lambda self, n: getattr(real, n)))
        return dict(K=kernel, ctypes=Types(), H=real.c_void_p, D=real.c_uint32, B=real.c_int)
    def channel(self, path, *_):
        world, hello, late = self, dict(op="hello", nonce="00" * 16), runner.now() + 2.9 if self.how == "chua-niem" else 60.0
        said = lambda what, **more: dict(op="publish", data=(what if isinstance(what, bytes) else json.dumps(what).encode()).hex(), cutoff=late, **more)
        publish, abandon = said(payload(self.run)), dict(op="abandon", cutoff=60.0)
        stage = [dict(op="stage", path="<stage>", parent=oid("5B", self.windows)), dict(op="seal", identity=oid("5A", self.windows), ledger=D64), dict(op="release", identity=oid("5A", self.windows), ledger=D64, cutoff=60.0)]
        whole, undone, exact = [hello, *stage, publish], [hello, stage[0], dict(stage[2], ledger=None)], isinstance(self.script, list)
        self.script = self.script(hello, stage, publish, abandon) if callable(self.script) else self.script or {"idle": [hello, abandon], "bare": [hello, publish], "chua-niem": [hello, publish], "run-khac": [hello, said(payload(R3))], "chi-la": [*undone, dict(op="la")], "stage-hong": [*undone, abandon], "khong-claim": [], "kenh-treo": [hello], "lam-truoc-claim": [*stage, publish], "hello-hai": [*whole, hello], "hello-hai-nghi": [hello, abandon, hello], "hello-muon-nghi": [hello, abandon], "bo-khong-nghe": [hello, abandon], "giu-lai": [hello, *stage, said(payload(self.run, False))], "im-lang": undone, "la-lung": [hello, dict(op="la"), abandon], "publish-hai": [*whole, publish], "sai-nonce": [dict(hello, nonce="x"), hello, publish]}.get(self.how, whole)
        self.script = [dict(line, **({} if exact or "seq" in line else dict(seq=index))) for index, line in enumerate(self.script, 1)]
        stage_paths = {"<stage>": str(runner.Path(path).parent / "work" / f"packet-loop-{self.run}" / "stage") if self.windows else str(runner.Path(path).parent / "stage"), "<stage-khac>": str(runner.Path(path).parent / "work" / f"packet-loop-{'0' * 32}" / "stage")}
        _ = [self.lines.put(dict(line, path=stage_paths[line["path"]]) if isinstance(line.get("path"), str) and line["path"] in stage_paths else line) for line in self.script]
        self.mute, self.sent = {"khong-nghe": 4, "bo-khong-nghe": 1}.get(self.how) if self.mute is None else self.mute, self.lines.qsize()
        write_ch = lambda _, data: (_ for _ in ()).throw(BrokenPipeError()) if (world.replies.append(json.loads(data)) or len(world.replies) - 1 == world.mute) else None
        def end_ch(_):
            world.ends += world.lines.empty()
            _ = world.how.startswith("hello-muon") and world.ends == 3 and world.lines.put(hello)
            return "cut" if world.how == "kenh-cut" else None if world.how == "kenh-treo" or (world.how.startswith("hello-muon") and world.ends < 4) else "whole"
        return type("Kenh", (), dict(lines=self.lines, name="kenh", peer=self.peer or ((1, 1) if self.how == "sai-peer" else 50 if self.windows else (77, 1000)), write=write_ch, ended=property(end_ch)))()
PATHS_NOI = {  # How one simulated run goes: (the one request that gets no answer, the outcome). All of them healthy.
    "published": (None, "published"), "bare": (None, "published"), "idle": (None, "idle"), "stage-hong": (None, "idle"), "bo-khong-nghe": (None, "idle"), "chua-niem": (None, "recovered"), "published|seal:keeper": (None, "recovered"), "mat-xac-nhan": ("install:publisher", "recovered"),
    "adopt-im": ("adopt:recovery", "recovered"), "publisher-im": ("adopt:publisher", "recovered"), "roi-nhom": (None, "recovered"), "roi-nhom-publisher": (None, "recovered")}
@contextlib.contextmanager
def host(lab, run, how="published", fail=None):
    """`runner.run` on this lab's ledger, clock and platform, with everything below the OS boundary replaced. Every reading of the counter moves it by 0.1 ms."""
    now, windows, _ = (lambda: (setattr(lab.clock, "t", lab.clock.t + 0.0001), lab.clock.t)[1]), lab.fs.platform == "windows", [setattr(runner, n, getattr(runner, n, None)) for n in "KHDB"]
    p_cls = PosixSimPath if not windows and os_real.name == "nt" else Path
    with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
        tmp_s = str(p_cls(tmp))
        world, lab.fs.path = World(tmp_s, run, how, windows, fail), "/sim/so"
        world.clock = lab.clock
        def judge(evidence, final=True, real=runner.judge):  # The real predicate; only the trace it was last asked about is kept, for the message of a red case.
            world.last = evidence
            if not final and world.asked is None:
                world.trace, world.asked = list(evidence["trace"]), real(evidence, final)
            return real(evidence, final)
        settle = lambda so, run, evidence, *more, real=runner.settle_run: (setattr(world, "final", evidence), real(so, run, evidence, *more))[1]
        config, granted = dict(du_tru_giay=lab.D, run_seconds=1000, store=tmp_s, uids=[1000, 1001], pwsh="pwsh"), (lambda r: r or (_ for _ in ()).throw(OSError("hệ điều hành từ chối")))
        for name, value in dict(WINDOWS=windows, Path=p_cls, judge=judge, settle_run=settle, os=FakeOs({}, world), now=now, opened=world.opened, plain=lambda _: True, ok=granted, Actor=world.actor, NativeFs=lambda *_: lab.fs, Channel=world.channel, identity=world.identity, qualified=lambda launch=None: (config, PROFILE, lab.pinned(), p_cls(tmp), None, lab.fs.pin[0]), **(world.api() if windows else {})).items():
            stack.enter_context(patched(runner, name, value))
        yield world
def that(lab, args, t, how):
    """One runner command as the caller starts it, at the caller's time: real code and real arguments, the lines with the times at which they would be read."""
    lab.clock.t = t + 0.1
    with host(lab, args[args.index("--run") + 1], how) if args[0] == "run" else lab.cli() as world:
        rc, out = heard(runner.main, *args)
    lab.argv = [str(part) for part in getattr(world, "argv", None) or ()] or getattr(lab, "argv", [])
    lines = [line for line in out.splitlines() if line.strip()]
    return rc, [dict(t=round(lab.clock.t + 0.01 * index, 6), text=line) for index, line in enumerate(lines, 1)], round(lab.clock.t + 0.01 * len(lines), 6)
KEPT = []  # The lab and the host of the last ride, for a run that ended by raising.
def ride(how="published", platform="posix", fail=None, **given):
    """One whole run through the real launcher, ledger and command line on a host that goes this way."""
    lab = Lab(platform, C=100.0, D=5.0, H=60.0)
    with host(lab, R1, how, fail) as world:
        vars(world).update(given)
        KEPT[:] = [lab, world, None, ""]
        rc, out = heard(runner.main, "run", "--C", "100.000000", "--run", R1, "-HanGiay", "100")  # As W starts it.
    return lab, world, rc, out
def through(how, platform="posix"):
    lab, world, rc, out = ride(how, platform)
    need(len(world.replies) == world.sent and (world.sent < 2 or "region" in world.replies[0]), f"chưa tới điểm đo: launcher trả lời {world.replies}; rc {rc}: {out}")
    return lab, world, rc, out
@case("tc-noi-published")
def _():
    lab, world, rc, out = through("published")
    lines, E = out.splitlines(), lab.last().data.get("E") or {}
    need(world.argv[-2:] == ["-HanGiay", "100"], f"đối số của W không tới wrapper: {world.argv[-2:]}")
    steps = [f"{note['event']}:{note.get('role')}" for note in world.trace if note["event"] in ("seal", "adopt", "permit", "install", "read", "held")]
    need("error" not in world.replies[-1], f"publish bị từ chối: {world.replies[-1].get('error')}; các bước đã có {steps}; judge khi ấy nói {world.asked}")
    need(lab.roles()[-1] == "settling", f"sổ không settling: {lab.roles()}; {out}")
    need(rc == 0, f"rc của lượt publish: {rc}")
    heads = [line.split(":")[0] for line in lines]
    need(heads == ["  parser admission", "  biên nhận parser", "  parser ban-giao", "  parser profile"], f"thứ tự dòng ra: {heads}")
    need(lines[2] == "  " + runner.ban_giao_line(R1, E), f"dòng bàn giao khác chứng cứ: {lines[2]}")
    need(lines[3] == "  " + runner.settling_line(lab.last().data), f"dòng settling khác sổ: {lines[3]}")
@case("tc-noi-run-khac")
def _():
    lab, world, rc, out = through("run-khac")
    need(world.data is None, "đã niêm byte nêu run khác")
    need(world.replies[1].get("error") == "receipt of another run", f"trả lời publish: {world.replies[1]}")
    need("ban-giao" not in out, f"vẫn in dòng bàn giao: {out}")
    need("khong-khoe — " in out, f"không báo khong-khoe: {out}")
    need(rc == 5, f"rc của lượt bị từ chối: {rc}")
    for platform in ("posix", "windows"):
        lab, world, rc, out = ride(platform=platform, script=lambda hello, stage, publish, abandon: [hello, dict(publish, data=payload(R3).hex()), abandon])
        need(rc == 5 and lab.roles()[-1] == "suspended", f"{platform}: công bố cho run khác rồi bỏ cuộc: rc {rc}, sổ {lab.roles()[-1]}")
@case("tc-noi-khoe")
def _():
    """Every healthy way one run can go, on both platforms, through the real launcher code: healthy in the ledger too, and this host itself counts every reference it issued as closed exactly once."""
    for platform in ("posix", "windows"):
        for how, (_, want) in PATHS_NOI.items():
            lab, world, rc, out = through(how, platform=platform)
            E = lab.last().data.get("E") or {}
            refs = world.last["trace"][-1].get("refs")
            need(E.get("outcome") == want and rc == 0, f"{platform} {how}: rc {rc}, cần {want}; đã đóng {refs}")
            need(sorted(world.closed) == sorted(world.ids) and len(world.ids) > 3, f"{platform} {how}: tham chiếu chưa đóng: {[world.ids[h] for h in world.ids if h not in world.closed and h not in world.aux_handles] or [world.ids[h] for h in world.ids if h not in world.closed]}")
@case("tc-noi-khong-claim")
def _():
    for platform in ("posix", "windows"):
        lab, world, rc, out = through("khong-claim", platform=platform)
        need(len(world.starts) == 1, f"{platform}: chưa claim mà đã khởi {world.starts}")
        need(rc == 5 and "khong-khoe — unclaimed" in out and lab.roles()[-1] == "suspended", f"{platform}: rc {rc}: {out}; {lab.roles()}")
@case("tc-noi-lam-truoc-claim")
def _():
    lab, world, rc, out = ride("lam-truoc-claim")
    need(world.starts == ["namespace"] and world.ops == ["enter:namespace"] and world.data is None, f"thao tác trước claim đã tới các vai: {world.starts}; {world.ops}")
    need(rc == 5 and "khong-khoe — unclaimed" in out, f"rc {rc}: {out}")
@case("tc-noi-claim-sai")
def _():
    """A claim by another nonce, or by a peer that the OS shows to differ from the started wrapper in any one part."""
    for how, platform, peer in (("sai-peer", "posix", (1, 1)), ("sai-peer", "posix", (999, 1000)), ("sai-peer", "posix", (77, 5)), ("sai-peer", "windows", 999), ("sai-nonce", "posix", None), ("sai-nonce", "windows", None)):
        lab, world, rc, out = ride(how, platform, peer=peer)
        need(len(world.replies) == world.sent and all("error" in reply for reply in world.replies), f"{platform} {how} {peer}: launcher trả lời {['lỗi' if 'error' in reply else 'nhận' for reply in world.replies]}")
        need(len(world.starts) == 1 and rc == 5 and "khong-khoe — unclaimed" in out, f"{platform} {how} {peer}: rc {rc}: {out}; khởi {world.starts}")
    need(not runner.claim(dict(nonce="n", expires=0, claims=0), "n", 1, 1), "claim hết hạn vẫn nhận")
@case("tc-noi-hello-hai")
def _():
    for how in ("hello-hai", "hello-hai-nghi"):
        lab, world, rc, out = through(how)
        need("error" in world.replies[-1] and rc == 5 and "khong-khoe — unconfirmed" in out and "ban-giao" not in out, f"{how}: rc {rc}, câu trả lời cuối {['nhận', 'lỗi']['error' in world.replies[-1]]}, ban-giao {'có' if 'ban-giao' in out else 'không'}")
@case("tc-noi-cha")
def _():
    for platform in ("posix", "windows"):
        world = through("published", platform=platform)[1]
        store, share = next(name for kind, name, *_ in world.calls if kind == "make"), 3 if platform == "windows" else "posix"
        made = world.calls.index(("make", "work"))
        need(world.calls[made - 1] == ("open", store, share), f"{platform}: ngay trước khi tạo vùng chạy phải mở cha, không chia sẻ quyền xóa: {world.calls[:made + 1]}")
        need(platform == "posix" or world.shares["work"] == 3, f"vùng chạy chia sẻ quyền xóa: {world.shares}")
        got = tried(ride, "cha-khac", platform)  # The name of the publication directory leads to another object by then.
        need(KEPT[1].starts == [] and ("make", "work") not in KEPT[1].calls and any(kind == "make" for kind, *_ in KEPT[1].calls), f"{platform}: cha là đối tượng khác mà vẫn tạo vùng chạy: {KEPT[1].calls[1:3]}, {type(got).__name__}")
        need(("close", store) in world.calls[made:] and ("close", store) not in world.calls[:made], f"{platform}: cha bị nhả trước khi vùng chạy có: {world.calls}")
@case("tc-noi-dong-hong")
def _():
    """Each closing call of a run refused by the OS in its turn, temporary references included: that run is never healthy. Also on the way where recovery is found outside its own group just before the handoff, and on the one where the seal came too late."""
    counts = []
    for platform in ("posix", "windows"):
        for how in ("published", "roi-nhom", "roi-nhom-publisher", "published|seal:keeper"):
            whole = through(how, platform=platform)[1]
            for fail in range(whole.asks):
                got = tried(ride, how, platform, fail=fail)  # A refused closing on the way may raise; `run` still writes its verdict first.
                lab, world, rc, out = KEPT if isinstance(got, Exception) else got
                left = [world.ids[handle] for handle in world.ids if handle not in world.closed]
                need(world.asks > fail, f"{platform} {how}: chưa tới lần đóng {fail}")
                need(lab.roles()[-1] == "suspended" and (isinstance(got, Exception) or rc != 0) and "ban-giao" not in out, f"{platform} {how}: lần đóng {fail} thất bại, còn mở {left[:1]}, mà sổ vẫn {lab.roles()[-1]}")
            _ = [need((r_ := KEPT if isinstance(g_ := tried(ride, how, platform, aux_fail=af), Exception) else g_)[1].aux_asks > af and r_[0].roles()[-1] == "suspended" and (isinstance(g_, Exception) or r_[2] != 0) and "ban-giao" not in r_[3], f"{platform} {how}: lần đóng phụ {af} thất bại, mà sổ vẫn {r_[0].roles()[-1]}") for af in range(whole.aux_asks)]
            counts.append(whole.asks)
    return f"{counts} lần đóng"
@case("tc-noi-niem-muon")
def _():
    """The keeper made its object, but too late to be answered for: healthy only when it disposed of that very object and says so. Its late answer grants nothing, and is still held against what it disposed of."""
    for platform in ("posix", "windows"):
        rows = lambda o: {"huỷ xong": ({}, True), "mất câu trả lời thu hồi": (dict(how="mat:revoke:keeper|seal:keeper"), False), "thu hồi hỏng": (dict(twist={"revoke:keeper": dict(error="OSError: không đóng được")}), False),
                          "đã huỷ đối tượng khác": (dict(twist={"revoke:keeper": dict(id=o)}), False), "huỷ mà không nêu đối tượng": (dict(twist={"revoke:keeper": dict(id=None)}), False), "lần đóng nêu đối tượng khác": (dict(twist={"close:keeper": dict(made=o)}), False), "lần đóng không nêu đối tượng": (dict(twist={"close:keeper": dict(made=None)}), False),
                          "huỷ và đóng cùng nêu đối tượng khác câu trả lời muộn": (dict(twist={"revoke:keeper": dict(id=o), "close:keeper": dict(made=o)}), False), "câu trả lời muộn ở thư mục khác": (dict(twist={"seal:keeper": dict(dir=o)}), False), "nói đã huỷ mà chưa từng tạo": (dict(twist={"close:keeper": dict(object="none", made=None)}), False)}
        for what, (given, fine) in rows(oid("0B", platform)).items():
            lab, world, rc, out = ride(platform=platform, **dict(dict(how="published|seal:keeper"), **given))
            need(world.data and world.last["sealed"] == {} and world.last["late"]["keeper"][0]["reply"]["sha256"] == runner.digest(world.data), f"chưa tới điểm đo: {world.last['sealed']}")
            need(rc == (0 if fine else 5) and lab.roles()[-1] == ("settling" if fine else "suspended"), f"{platform}, {what}: rc {rc}")
@case("tc-khong-con-ten")
def _():
    """A role that looks for a name nobody has any more says just that. It is no failure where the launcher's own steps explain it, and no acknowledgment anywhere."""
    none, bare = dict(id=None, sha256=None), {"revoke:recovery": dict(revoked=False, id=KeyError)}
    rows = {"adopt muộn, tên đã gỡ": (dict(how="published|adopt:recovery", twist={"adopt:recovery": dict(id=None)}), True), "adopt muộn của publisher, vốn đã dừng trước khi tên bị gỡ": (dict(how="published|adopt:publisher", twist={"adopt:publisher": dict(id=None)}), False), "adopt kịp mà không thấy tên": (dict(twist={"adopt:recovery": dict(id=None)}), False), "chưa cài, verifier không thấy tên": (dict(how="mat:install:publisher", twist={"read:verifier": none}), True), "chưa cài, verifier nói muộn là không thấy tên": (dict(how="mat:install:publisher|read:verifier", twist={"read:verifier": none}), True), "đã cài mà verifier không thấy tên": (dict(twist={"read:verifier": none}), False),
            "observer không thấy tên": (dict(twist={"read:observer": none}), False), "recovery đã nhận mà nói không giữ gì": (dict(how="mat-xac-nhan", twist=bare), False), "câu ấy tới muộn": (dict(how="mat-xac-nhan|revoke:recovery", twist=bare), False)}
    for platform in ("posix", "windows"):
        for what, (given, fine) in rows.items():
            fine = fine and (platform == "posix" or "adopt" not in what)  # A Windows role is handed the object itself, and looks for no name.
            lab, world, rc, out = ride(platform=platform, **given)
            need(set(given["twist"]) <= set(world.ops) and rc == (0 if fine else 5) and lab.roles()[-1] == ("settling" if fine else "suspended") and "ban-giao" not in out, f"{platform}, {what}: rc {rc}, sổ {lab.roles()[-1]}")
    with tempfile.TemporaryDirectory() as root:  # The real steps, on a real directory of this host.
        need(tried(runner.perform, dict(role="verifier"), dict(op="read", path=str(Path(root) / runner.FINAL))) == none, "tên chưa có mà read không nói thế")
        if not runner.WINDOWS:  # There the copy itself is received, and no name is looked up.
            held = runner.os.open(root, runner.os.O_RDONLY)
            need(tried(runner.perform, state := dict(role="recovery"), dict(op="adopt", dir=root, dir_id=runner.identity(held))) == dict(id=None, pid=runner.os.getpid()) and "kept" not in state, "tên đã gỡ mà adopt không nói thế")
            for handle in (held, state["dir"]):
                runner.os.close(handle)
@case("tc-doi-tuong")
def _():
    """The keeper's own word on its object, through its real steps on a real directory of this host."""
    with tempfile.TemporaryDirectory() as root:
        held = runner.opened(root, 0x80, 7) if runner.WINDOWS else runner.os.open(root, runner.os.O_RDONLY)
        this = runner.identity(held)
        runner.shut(held)
        ask = lambda state, op, **more: tried(runner.perform, state, dict(more, op=op, dir=root, dir_id=this))
        words = lambda state: ask(state, "close").get("object")
        need(words(dict(role="keeper")) == "none", "chưa làm gì mà nói có đối tượng")
        state = dict(role="keeper")
        need("id" in (made := ask(state, "seal", data="00")) and (state.get("object"), state.get("made")) == ("held", made["id"]), "đã niêm mà không nói còn giữ")
        with patched(runner, "dispose", lambda handle: (_ for _ in ()).throw(OSError("không huỷ được"))):
            need(str(ask(state, "revoke")) == "không huỷ được" and state.get("object") == "held" and "kept" in state, "huỷ hỏng mà không còn nói đang giữ")
        need(ask(dict(role="keeper"), "revoke") == dict(revoked=False), "không giữ gì mà thu hồi không trả lời đúng dạng")
        need(ask(state, "revoke") == dict(revoked=True, id=made["id"]) and ask(dict(state), "close") == dict(refs=["dir"], object="gone", made=made["id"], closed=[True]), "đã huỷ mà không nói đã hết, hay nói đối tượng khác")
        def failing(_):
            raise OSError("không ghi xuống được")
        state = dict(role="keeper")
        with patched(runner.os, "fsync", failing):
            need(str(ask(state, "seal", data="00")) == "không ghi xuống được" and state.get("made") and words(state) == "held", "đã tạo mà ghi hỏng: phải nói còn giữ")
        (Path(root) / runner.TMP).unlink()
        with patched(runner, "proven", lambda *_: (runner.shut(_[0]), (_ for _ in ()).throw(OSError("mở lại hỏng"))) if _[2].startswith("the sealed") else _[0]):  # Closed here, where a real keeper would end with its process: Windows removes no directory holding an open file.
            state = dict(role="keeper")
            need(str(ask(state, "seal", data="00")) == "mở lại hỏng" and state.get("made") and words(state) == "held", "đã tạo mà niêm hỏng: phải nói còn giữ")
@case("tc-huy-khong-dong")
def _():
    """The real disposal, on both hosts' calls: when the reference that carries it does not close, nothing was disposed, whoever asks."""
    class Sim(FakeOs):
        def fstat(self, handle):
            return type("St", (), dict(st_ino=1))
        def stat(self, path, **_):
            raise FileNotFoundError(str(path))
        def close(self, handle):
            if not shuts:
                raise OSError("hệ điều hành từ chối")
    def ok(result):
        if not result:
            raise OSError("hệ điều hành từ chối")
        return result
    runner.K = getattr(runner, "K", None)
    for windows in (False, True):
        for shuts in (True, False):
            state = dict(role="keeper", kept=5, dir=6, object="held")
            fake = dict(WINDOWS=windows, os=Sim({}, None), ok=ok, identity=lambda _: "S1", folder=lambda *_: Path("/sim"), K=type("K", (), dict(SetFileInformationByHandle=lambda *_: 1, CloseHandle=lambda *_: shuts))())
            with contextlib.ExitStack() as stack:
                for name, value in fake.items():
                    stack.enter_context(patched(runner, name, value))
                got = tried(runner.perform, state, dict(op="revoke"))
            want = (str(dict(revoked=True, id="S1")), "gone", False) if shuts else ("hệ điều hành từ chối", "held", True)
            need((str(got), state["object"], "kept" in state) == want, f"{'windows' if windows else 'posix'}, đóng {'được' if shuts else 'hỏng'}: {got}, đối tượng {state['object']}")
@case("tc-thu-muc-khac")
def _():
    """A publication directory that is another object: refused, and the reference just taken to it is let go of at once."""
    log, stack = steps({2: "S2"})
    state = dict(role="keeper")
    with stack:
        got = tried(runner.perform, state, dict(op="seal", dir="/sim/cong-bo", dir_id="S1", data="00"))
    need((str(got), log, "dir" in state) == ("publication directory is not the provisioned object", [("mở", "cong-bo", 3), ("đọc", 2), ("đóng", 2)], False), f"{got}; các bước {log}; còn giữ {state.get('dir')}")
@case("tc-noi-hello-muon")
def _():
    for platform in ("posix", "windows"):
        for how in ("hello-muon", "hello-muon-nghi"):
            lab = Lab(platform, C=100.0, D=5.0, H=60.0)
            with host(lab, R1, how) as world:
                rc, out = heard(runner.main, "run", "--C", "100.000000", "--run", R1)
            need(len(world.replies) > 1 and "region" in world.replies[0] and "error" not in world.replies[-2], f"chưa tới điểm đo: {platform} {how}")
            need(len(world.replies) == world.sent + 1 and "error" in world.replies[-1], f"{platform} {how}: hello gửi sau cùng không được đọc; trả lời {len(world.replies)} lần, rc {rc}")
            need(rc == 5 and "khong-khoe — unconfirmed" in out and "ban-giao" not in out, f"{platform} {how}: rc {rc}")
@case("tc-noi-kenh-cut")
def _():
    for platform in ("posix", "windows"):
        lab, world, rc, out = through("kenh-cut", platform)
        need(rc == 5 and "khong-khoe — unconfirmed" in out, f"{platform}: kênh không đọc được tới cuối: rc {rc}")
@case("tc-noi-con-trong-hang")
def _():
    """The wrapper is already gone while what it sent last still waits in the queue: it is read, and it counts."""
    for platform in ("posix", "windows"):
        lab, world, rc, out = ride(platform=platform, script=lambda hello, stage, publish, abandon: [hello, abandon, hello], quits=2)
        need(len(world.replies) == 3 and rc == 5 and lab.roles()[-1] == "suspended", f"{platform}: trả lời {len(world.replies)} trên 3, rc {rc}, sổ {lab.roles()[-1]}")
@case("tc-noi-qua-han")
def _():
    """A wrapper that outlives its own cutoff, whatever it had published by then."""
    for platform in ("posix", "windows"):
        for how in ("published", "idle"):
            lab, world, rc, out = ride(how, platform, quits=0)
            need(len(world.replies) == world.sent and rc == 5 and "khong-khoe — exit_late" in out and 0 <= lab.clock.t - world.final["cutoff"] < 1, f"{platform} {how}: rc {rc} lúc {lab.clock.t:.1f}: {out}")
@case("tc-noi-kenh-treo")
def _():
    """Somebody keeps the channel open after the wrapper has gone: the launcher waits no longer than its cleanup limit, and the run is not healthy."""
    for platform in ("posix", "windows"):
        lab, world, rc, out = through("kenh-treo", platform=platform)
        need(rc == 5 and "khong-khoe" in out and [note["event"] for note in world.final["trace"]].count("cut") == 1, f"{platform}: rc {rc}, không ghi kênh chưa đọc hết")
        need(19 < lab.clock.t < 25, f"{platform}: chờ kênh tới {lab.clock.t:.0f} s")
@case("tc-noi-khong-tron")
def _():
    """Runs that ended without saying what they did, or said something no healthy run says: each through the real launcher, and each refused by the predicate itself on the evidence it left, whatever label the launcher gave."""
    for platform in ("posix", "windows"):
        for how, said in (("im-lang", "wrapper thoát mà không nói bỏ hay công bố"), ("giu-lai", "biên nhận nói stage còn bị giữ"), ("la-lung", "yêu cầu lạ trước khi bỏ"), ("publish-hai", "công bố hai lần"), ("niem-loi", "keeper trả lời seal bằng lỗi"), ("chi-la", "chỉ có một yêu cầu lạ sau cùng"), ("khong-nghe", "không ai nhận câu trả lời publish"), ("stage-noi-khac", "stage ở nơi khác"), ("thieu-quyen", "provisioner nói thiếu quyền"), ("namespace-chet", "provisioner chết khi wrapper chưa báo exit")):
            lab = Lab(platform, C=100.0, D=5.0, H=60.0)
            with host(lab, R1, how) as world:
                rc, out = heard(runner.main, "run", "--C", "100.000000", "--run", R1)
            if how in ("thieu-quyen", "namespace-chet") and platform == "windows":
                continue  # There is no provisioner there.
            need("observer" in world.starts and len(world.replies) == world.sent, f"chưa tới điểm đo: {platform} {how}: {len(world.replies)} trên {world.sent} trả lời")
            need(runner.judge(world.final) == "unconfirmed", f"{platform}, {said}: judge nói {runner.judge(world.final)}")
            need(rc == 5 and "ban-giao" not in out, f"{platform}, {said}: rc {rc}")
@case("tc-noi-san-sang")
def _():
    """Objective 8 & DK-47: OS-observed principal, owned group, liveness and integrity lowering for every declared role."""
    rows_out = []
    for platform in ("posix", "windows"):
        win, mgr, obs = platform == "windows", "wrapper" if platform == "windows" else "namespace", "S-1-5-21-9999" if platform == "windows" else 7
        for how, said in (*((f"khong-job-{role}", "uncontained") for role in (*runner.ROLES, "worker", mgr)), *((f"sai-principal-{role}", "not_ready") for role in ("verifier", "observer", "worker", *["wrapper"] * win)), *((f"sai-principal-con-{role}", "not_ready") for role in ("verifier", "observer", "worker"))):
            _, world, rc, out = ride(how, platform)
            need("worker" in world.starts and f"khong-khoe — {said}" in out and rc == 5 and world.data is None, f"{platform} {how}: rc {rc}, {'đã' if world.data else 'chưa'} niêm")
        for role in (*runner.ROLES, "worker"):
            for how_d in ("published", f"sai-principal-{role}"):
                _, wd, rcd, outd = ride(how_d, platform, dies=role)
                need(f"ready:{role}" in wd.ops and "khong-khoe — not_ready" in outd and rcd == 5 and wd.data is None, f"{platform} {how_d}: {role} trả lời rồi chết: rc {rcd}, {'đã' if wd.data else 'chưa'} niêm")
        for idx_r, role in enumerate((*runner.ROLES, "worker", mgr)):
            rpid = 50 if role == "namespace" else (51 + idx_r if not win else 50 + idx_r)
            _, world, rc, out = ride("published", platform, **(dict(sids={role: obs}) if win else dict(uids_map={role: obs})))
            need("worker" in world.starts and "khong-khoe — not_ready" in out and rc == 5 and world.data is None, f"{platform} sai-danh-tinh-{role}: rc {rc}")
            rows_out.append(f"{platform}:{role}:principal=sai({obs})->not_ready")
            extra_p = () if win else ((("pfd-uid", "idle", dict(pfd_uids={rpid: 7})), ("stat-pgrp", "idle", dict(stat_pgrps={rpid: 999}))) + (() if role == mgr else (("pfd-uid-con", "idle", dict(pfd_uids={rpid + 500: 7})), ("stat-pgrp-con", "idle", dict(stat_pgrps={rpid + 500: 999})), ("mat-nhom-con", "published", dict(bad_pgrp=rpid + 500)))))
            for label, how_k, kw in (*extra_p, *(() if role == mgr else (("con", "published", dict(sids={f"con:{role}": obs}) if win else dict(uids_map={f"con:{role}": obs})), ("chet-con", "published", dict(dies=f"con:{role}")), ("nhom", f"ngoai-nhom-{role}", {})))):
                _, wc, rcc, outc = ride(how_k, platform, **kw)
                need((not label.startswith("chet-") or f"ready:{role}" in wc.ops) and "khong-khoe — not_ready" in outc and rcc == 5 and wc.data is None, f"{platform} {label}-{role}: rc {rcc}")
        need((not win or ride("published", "windows", token_deny="keeper")[2] == 5 and ride("published", "windows", strip_sync=True)[2] == 5) and (win or all(ride("idle", "posix", **kw)[2] == 5 for kw in (dict(pfd_uids={77: 7}), dict(stat_pgrps={77: 999}), dict(bad_stat={51}))) and ride("namespace-chet", "posix")[2] == 5 and ride("ngoai-nhom-wrapper", "posix")[2] == 5 and ride("published", "posix", dies="wrapper")[2] == 5), f"{platform} token/sync/namespace/wrapper-group")
        need(ride("idle", platform, wrapper_exited=True)[2] == 0 and ride("idle" if win else "thieu-quyen", platform, wrapper_exited=True, **({"unlowered": True} if win else {}))[2] == 5, f"{platform} wrapper-thoat")
        rows_out.append(f"{platform}:wrapper_exited:proven=0,unproven=5")
        with host(Lab(platform), R1, "idle") as ww:
            cyc, cyc_b = runner.Lifecycle(Path(ww.tmp) / "wf1", holds={"verifier.verify": 0.01}), runner.Lifecycle(Path(ww.tmp) / "wf2", holds={"verifier.verify": 0.01}, principals=dict(witness="S-1-5-21-8888" if win else 88))
            need(cyc.ready(runner.now() + 5) is True and "witness" in cyc.actors and cyc_b.ready(runner.now() + 5) is False and cyc_b.outcome == "not_ready", f"{platform} witness principal")
            rows_out.append(f"{platform}:witness:ok=True,sai_principal=not_ready")
    for role in runner.READERS:
        for more in (dict(error="x"), dict(pid=None), dict(pid=KeyError), dict(pid=0), dict(pid=-1), dict(pid=1 << 32)):
            _, world, rc, out = ride(platform="windows", twist={f"loaded:{role}": more})
            need(f"loaded:{role}" in world.ops and rc == 5 and "khong-khoe — not_ready" in out, f"{role} trả lời loaded với {more['pid'] if isinstance(more.get('pid'), int) else list(more)}: rc {rc}")
    _ = [need(ok, m) for ok, m in ((all(runner.answered_well("loaded", dict(pid=p, seq=1)) for p in (1, (1 << 32) - 1)), "loaded từ chối pid hợp lệ"), (not runner.answered_well("loaded", dict(pid=0, seq=1)), "loaded nhận pid=0"), (not runner.answered_well("loaded", dict(pid=1 << 32, seq=1)), "loaded nhận pid=2^32"), (not any(runner.answered_well("loaded", dict(pid=v, seq=1)) for v in (True, "50", 1.0, None, -1)), "loaded nhận pid sai kiểu"))]
    kin, seen_acc = object.__new__(ACTOR), []
    kin.job, kin.process, runner.K, runner.B = 1, type("P", (), dict(pid=1))(), getattr(runner, "K", None), getattr(runner, "B", None)
    with patched(runner, "WINDOWS", False), patched(runner, "os", type("O", (), dict(getpgid=lambda _, p: (_ for _ in ()).throw(OverflowError()) if p >= (1 << 31) else 1))()):
        need(kin.member(1) == 1 and all(kin.member(bad) is None for bad in (0, -1, True, "1")) and tried(kin.member, 1 << 100) is None, "posix member nhận pid sai")
    with patched(runner, "WINDOWS", True), patched(runner, "B", runner.ctypes.c_int), patched(runner, "K", type("K", (), dict(OpenProcess=lambda _, a, i, p: (seen_acc.append(a) or 9), IsProcessInJob=lambda _, h, j, b: setattr(b._obj, "value", 1) or 1))()):
        need(kin.member(1) == 9 and seen_acc == [0x101400] and all(kin.member(bad) is None for bad in (0, -1, True, "1", 1 << 32, 1 + (1 << 32))), "windows member access/DWORD")
    return "; ".join(rows_out)
@case("tc-dung-vai")
def _():
    """One stop: seen complete only when the OS listed the whole group, none of it is left, every reference taken for the stop or for one question before it is closed, and what the role had still said is read to its end."""
    for what, whole, left, closed, stuck, heard_out, want in (("trọn", True, 0, True, False, True, True), ("không liệt kê đủ nhóm", False, 0, True, False, True, False), ("còn tiến trình", True, 1, True, False, True, False), ("không đóng được tham chiếu", True, 0, False, False, True, False), ("một tham chiếu trước đó chưa đóng", True, 0, True, True, True, False), ("chưa đọc hết lời của vai", True, 0, True, False, False, False)):
        cycle, times, shut, runner.K = stub_cycle(), itertools.count(1), [], getattr(runner, "K", None)
        cycle.actors = dict(keeper=type("A", (), dict(job=1, kin=[], stuck=stuck, heard=lambda self, limit: heard_out, process=type("P", (), dict(pid=1))(), left=lambda self: left, family=lambda self: ([5, 6], whole)))())
        with patched(runner, "WINDOWS", True), patched(runner, "now", lambda: next(times) / 10), patched(runner, "K", type("K", (), dict(TerminateJobObject=lambda *_: 1, CloseHandle=lambda _, handle: shut.append(handle) or closed))()):
            got = runner.Lifecycle.halt(cycle, "keeper", 2.0)
        need(got is want and of(dict(trace=cycle.trace), "stopped", "keeper")["reply"]["gone"] is want, f"{what}: {got}, cần {want}")
        need(sorted(shut) == [5, 6], f"{what}: chỉ đóng {shut}")
@case("tc-nhom-con")
def _():
    """What counts as left in a group, asked of each source on its own: the root, every referenced process, the Job's accounting, or on POSIX the process group. One of them that still shows a process is enough."""
    runner.K, runner.D, runner.B = [getattr(runner, name, None) for name in "KDB"]
    for what, root, waiting, count, answered, want in (("hết", 0, (), 0, 1, 0), ("tiến trình gốc còn", None, (), 0, 1, 1), ("tham chiếu đầu chưa báo", 0, (7,), 0, 1, 1), ("tham chiếu sau chưa báo", 0, (8,), 0, 1, 1), ("Job còn đếm", 0, (), 2, 1, 2), ("không hỏi được Job", 0, (), 0, 0, -1)):
        def asked(_, job, kind, data, size, more):
            runner.struct.pack_into("<L", data, 40, count)
            return answered
        kin = object.__new__(ACTOR)
        kin.job, kin.kin, kin.process = 1, [7, 8], type("P", (), dict(poll=lambda self: root))()
        with patched(runner, "WINDOWS", True), patched(runner, "K", type("K", (), dict(WaitForSingleObject=lambda _, handle, ms: 258 if handle in waiting else 0, QueryInformationJobObject=asked))()):
            got = kin.left()
        need(got == want, f"{what}: {got}, cần {want}")
    kin, answers = object.__new__(ACTOR), [False, True]
    kin.job = 1
    with patched(runner, "WINDOWS", True), patched(runner, "B", runner.ctypes.c_int), patched(runner, "K", type("K", (), dict(OpenProcess=lambda *_: 9, IsProcessInJob=lambda *_: 1, CloseHandle=lambda *_: answers.pop(0)))()):
        seen = [(kin.member(5), kin.stuck) for _ in range(2)]
    need(seen == [(None, True)] * 2, f"tham chiếu hỏi thành viên không đóng được rồi lần sau đóng được: {seen}")
    for what, root, there, want in (("hết", 0, False, 0), ("tiến trình gốc còn", None, False, 1), ("nhóm còn", 0, True, 1)):
        def killpg(self, pid, sign):
            if not there:
                raise ProcessLookupError
        kin = object.__new__(ACTOR)
        kin.job, kin.kin, kin.process = 1, [], type("P", (), dict(pid=5, poll=lambda self: root))()
        with patched(runner, "WINDOWS", False), patched(runner, "os", type("O", (), dict(killpg=killpg))()):
            got = kin.left()
        need(got == want, f"posix, {what}: {got}, cần {want}")
@case("tc-nhom-liet-ke")
def _():
    """The processes of a group as the OS lists them: each one is referenced, or known to be gone; one that is neither, in whatever place, leaves the list incomplete."""
    runner.K = getattr(runner, "K", None)
    for count in (1, 2, 3, 5):
        for bad in (None, *range(count)):
            for code in (5, 87):
                def listed(_, job, kind, data, size, more):
                    runner.struct.pack_into(f"<LL{count}Q", data, 0, count, count, *range(100, 100 + count))
                    return 1
                kin, seen = object.__new__(ACTOR), []
                kin.job = 9
                fake = dict(WINDOWS=True, K=type("K", (), dict(QueryInformationJobObject=listed, OpenProcess=lambda _, access, inherit, pid: seen.append(pid) or (0 if pid - 100 == bad else pid + 900)))(), ctypes=type("Ct", (), dict(get_last_error=staticmethod(lambda: code), create_string_buffer=staticmethod(runner.ctypes.create_string_buffer))))
                with contextlib.ExitStack() as stack:
                    for key, value in fake.items():
                        stack.enter_context(patched(runner, key, value))
                    got = kin.family()
                need(got == ([pid + 900 for pid in range(100, 100 + count) if pid - 100 != bad], bad is None or code == 87) and seen == list(range(100, 100 + count)), f"nhóm {count}, tiến trình {bad} không mở được (mã {code}): {got}, đã hỏi {seen}")
@case("tc-noi-nhom")
def _():
    """What the OS says of an actor's group, on the real reading of it: a process outside the group is nobody's receiver, and a group that was not listed whole, or whose process could not be referenced, was not seen to end."""
    for platform, how, fine in (("posix", "ngoai-nhom", False), ("windows", "ngoai-nhom", False), ("windows", "nhom-khong-hoi-duoc", False), ("windows", "nhom-khong-doc", False), ("windows", "nhom-thieu", False), ("windows", "nhom-kin", False), ("windows", "nhom-da-het", True)):
        lab = Lab(platform, C=100.0, D=5.0, H=60.0)
        with host(lab, R1, how) as world:
            rc, out = heard(runner.main, "run", "--C", "100.000000", "--run", R1)
        need("observer" in world.starts and (rc == 0) is fine and lab.roles()[-1] == ("settling" if fine else "suspended"), f"{platform} {how}: rc {rc}, sổ {lab.roles()[-1]}")
        need(sorted(world.closed) == sorted(world.ids), f"{platform} {how}: tham chiếu chưa đóng: {[world.ids[handle] for handle in world.ids if handle not in world.closed]}")
@case("tc-vang")
def _():
    """A name is absent only when the OS says that there is none; any other failure to look is neither."""
    with tempfile.TemporaryDirectory() as root:
        ask = lambda name: runner.perform(dict(role="observer"), dict(op="absent", path=str(Path(root) / name)))["absent"]
        (Path(root) / "co").write_bytes(b"")
        def refused(*_, **__):
            raise PermissionError(errno.EACCES, "không được xem")
        with patched(runner.os, "stat", refused):
            kin = ask("vang")
        need((ask("co"), ask("vang"), kin) == (False, True, None), f"có {ask('co')}, vắng {ask('vang')}, không được xem {kin}")
@case("tc-noi-quyen")
def _():
    """How many rights a role had to be asked for: the launcher's count against one made here from the objects this host has."""
    for platform in ("posix", "windows"):
        lab, world, rc, out = through("idle", platform=platform)
        guards, each = 4 + (platform == "windows"), len(runner.WRITES)
        reader = 1 + guards + 1 + (platform == "posix")  # The publication directory, the guarded objects, the run region, and on WSL2 the checkout copy.
        want = {**dict.fromkeys(("verifier", "observer"), reader * each), "worker": (1 + guards) * each, "wrapper": (1 + guards) * each, "namespace": 3 + guards}
        need(world.last["cells"] == want, f"{platform}: số quyền phải hỏi {world.last['cells']}, cần {want}")
@case("tc-kenh-het")
def _():
    """The reading thread itself, on both kinds of channel: `ended` stands only after the last line, and says whether the end was seen and every byte before it was a request."""
    one, two, gone = b'{"a":1}\n', b'{"b":2}\n', dict(posix=b"", windows=EOFError())
    rows = {"trọn": ([one + two[:3], two[3:], "hết"], 2, "whole"), "kết nối bị ngắt đột ngột": ([one, ConnectionResetError()], 1, "cut"), "ống bị gãy": ([one, BrokenPipeError()], 1, "cut"), "còn byte thừa": ([one + b'{"op":"hello"', "hết"], 1, "cut"), "dòng hỏng": ([one + b"la\n" + two, "hết"], 1, "cut"), "một trường nêu hai lần": ([one + b'{"op":"release","op":"abandon"}\n' + two, "hết"], 1, "cut"), "số không phải số": ([one + b'{"cutoff":NaN}\n' + two, "hết"], 1, "cut"), "dòng không phải yêu cầu": ([one + b"null\n" + two, "hết"], 1, "cut"),
            "lỗi đọc giữa chừng": ([one, OSError(errno.EIO, "đọc hỏng"), two, "hết"], 1, "cut"), "dòng lồng quá sâu": ([one, b"[" * 200000 + b"\n", "hết"], 1, "cut")}
    for platform in ("posix", "windows"):
        for what, (chunks, count, want) in {**rows, **({"thông điệp rỗng": ([one, b"", two, "hết"], 2, "whole")} if platform == "windows" else {"có kết nối thứ hai": ([one, "hết"], 1, "cut")})}.items():
            channel, left = object.__new__(runner.Channel), [gone[platform] if chunk == "hết" else chunk for chunk in chunks]
            class Link:
                send_bytes = sendall = fileno = lambda self, *_: 0
                def getsockopt(self, *_):
                    return runner.struct.pack("3i", 77, 1000, 0)
                def recv(self, *_):
                    need(channel.ended is None, "đã khai hết trước khi đọc xong")
                    chunk = left.pop(0)
                    if isinstance(chunk, Exception):
                        raise chunk
                    return chunk
                recv_bytes = recv
            channel.name, channel.lines, channel.peer, channel.ended = "kenh", runner.queue.Queue(), None, None
            waits = []
            waiting = [1] + [1] * (what == "có kết nối thứ hai")
            def accept(self):
                if not waiting:
                    raise BlockingIOError
                waiting.pop()
                return Link(), None
            channel.server = type("S", (), dict(accept=accept, setblocking=lambda _, value: waits.append(value), close=lambda _: waits.append("đóng")))()
            for name in ("K", "H", "D", "Client"):
                setattr(runner, name, getattr(runner, name, None))
            fake = dict(WINDOWS=platform == "windows", socket=type("So", (), dict(SOL_SOCKET=1, SO_PEERCRED=17)), Client=lambda *_, **__: Link(), H=lambda value: value, D=runner.ctypes.c_uint32, K=type("K", (), dict(GetNamedPipeServerProcessId=lambda _, handle, pid: setattr(pid._obj, "value", 50)))())
            with contextlib.ExitStack() as stack:
                for name, value in fake.items():
                    stack.enter_context(patched(runner, name, value))
                channel.pump()
            need((channel.lines.qsize(), channel.ended, channel.peer) == (count, want, 50 if platform == "windows" else (77, 1000)), f"{platform}, {what}: {channel.lines.qsize()} dòng, {channel.ended}")
            need(waits == ([False, "đóng"] if platform == "posix" else []), f"{platform}, {what}: chỗ nghe {waits}")
@case("tc-tra-loi-muon")
def _():
    """A reply in hand at its limit by the clock the record is stamped with is no reply, whatever was asked and however finely the two marks differ: limit and record are the same unrounded readings."""
    asked = [(op, role) for role, ops in dict(keeper="ready seal give held revoke close stage seal-stage release", recovery="ready adopt revoke", publisher="ready adopt install", verifier="ready read", observer="ready read absent", worker="ready", namespace="enter stage seal-stage release", witness="holding").items() for op in ops.split()]
    for op, role in asked:
        for limit, ticks, want in [(limit, ticks, want) for limit in (10.0, 10.20562, 10.00008, 10.000049) for ticks, want in (((math.nextafter(limit, 0),), dict(id="x")), ((limit,), None), ((math.nextafter(limit, 99),), None), ((limit - 0.000001,), dict(id="x")), ((limit + 0.000002,), None), ((limit - 0.0001, limit), dict(id="x")))]:
            cycle, late, clock = stub_cycle(), [], itertools.chain(ticks, itertools.repeat(ticks[-1]))
            cycle.actors = {role: type("A", (), dict(late=late, ask=lambda self, limit, **_: dict(id="x")))()}
            with patched(runner, "now", lambda: next(clock)):
                got = runner.Lifecycle.ask(cycle, role, limit, op=op)
            note = cycle.trace[-1]
            need((note["reply"], got, len(late), note["at"]) == (want, want or {}, int(want is None), ticks[0]), f"{op}:{role}, nhận lúc {ticks[0]!r}, hạn {limit}: ghi {note['reply']} lúc {note['at']!r}")
@case("tc-xong-dung-han")
def _():
    """A bounded step counts by when it ended, not by when that was seen; one that failed or never ended does not count."""
    for what, start, end, fails, want in (("trước hạn", 9.0, 9.999999, False, True), ("xong đúng hạn", 9.0, 10.0, False, False), ("xong sau hạn", 9.0, 10.01, False, False), ("bắt đầu và xong đúng hạn", 10.0, 10.0, False, False), ("hỏng", 9.0, 9.5, True, False)):
        clock = [start]
        def step():
            clock[0] = end
            if fails:
                raise OSError("hỏng")
        with patched(runner, "now", lambda: clock[0]):
            got = runner.bounded(10.0, step)
        need(got is want, f"{what}: {got}, cần {want}")
    clock = [9.0]
    def late():  # Ended in time, looked at only after the limit: it still counts by when it ended.
        clock[0] = 9.9
    def now():
        value = clock[0]
        if value == 9.9:
            clock[0] = 11.0
        return value
    with patched(runner, "now", now):
        got = runner.bounded(10.0, late)
    need(got is True, f"xong trước hạn, nhìn thấy sau hạn: {got}")
@case("tc-noi-tra-loi-muon")
def _():
    """In whole runs: each answer in its turn comes only at its own limit. It is then recorded as none, and what the launcher asks next and the verdict are those of an answer that never came."""
    healthy = {"give:keeper", "adopt:recovery", "adopt:publisher", "install:publisher", "read:verifier", "held:keeper", "seal:keeper", "revoke:recovery"}  # What the lifecycle may lose and still undo in time.
    counts = []
    for platform in ("posix", "windows"):
        for base in ("published", "mat-xac-nhan", "adopt-im", "chua-niem"):
            ops = [op for op in dict.fromkeys(through(base, platform=platform)[1].ops) if not op.startswith("loaded:")]
            counts.append(len(ops))
            for op in ops:
                lab, world, rc, out = ride(f"{base}|{op}", platform)
                seen = [note["reply"] for note in world.final["trace"] if of_note(note) == op]
                need(seen and None in seen, f"{platform} {base}: {op} tới đúng hạn mà sổ vẫn ghi {str(seen[:1])[:60]}")
                need("ban-giao" not in out and (lab.roles()[-1] == "suspended" and rc != 0 or op in healthy), f"{platform} {base}: {op} tới đúng hạn, rc {rc}, sổ {lab.roles()[-1]}")
                asked = [of_note(note) for note in world.final["trace"]]
                need(op != "revoke:recovery" or "revoke:keeper" in asked, f"{platform} {base}: recovery không trả lời kịp mà keeper không được hỏi thu hồi")
        lab, world, rc, out = ride("published|give:keeper", platform, twist={"give:keeper": dict(to=999)})
        need("give:keeper" in world.ops and rc == 5 and lab.roles()[-1] == "suspended", f"{platform}: give muộn cho tiến trình khác: rc {rc}, sổ {lab.roles()[-1]}")
        lab, world, rc, out = ride("published|seal:keeper", platform, twist={"seal:keeper": dict(seq=999)})
        need(rc == 5 and lab.roles()[-1] == "suspended", f"{platform}: seal muộn mang seq=999 sau close: rc {rc}, sổ {lab.roles()[-1]}")
    return f"{counts} câu hỏi"
@case("tc-cho-phep-mep")
def _():
    """The single permit on either side of its window, however finely the two marks differ; the records of the controller itself carry the same unrounded reading."""
    seen = dict(id="i", sha256=runner.digest(b"x"))
    for cutoff in (10.0, 10.20562, 10.000049):
        start = cutoff - runner.START
        for at, want in ((math.nextafter(start, 0), True), (start - 0.000001, True), (start, False), (math.nextafter(start, 99), False), (start + 0.000002, False)):
            cycle = stub_cycle()
            cycle.peers, cycle.recover = dict(recovery=1, publisher=2), lambda: None
            cycle.actors = {role: type("A", (), dict(member=lambda self, pid: pid))() for role in cycle.peers}
            cycle.ask = lambda role, limit, **_: seen
            cycle.evidence = dict
            with patched(runner, "now", lambda: at), patched(runner, "judge", lambda *_, **__: "la"):
                runner.Lifecycle.publish(cycle, b"x", cutoff)
                cycle.note("la")
            need([note["event"] for note in cycle.trace] == ["permit", "la"][not want:] and {note["at"] for note in cycle.trace} == {at}, f"cửa {start!r}, lúc {at!r}: {[(note['event'], note['at']) for note in cycle.trace]}")
@case("tc-doc-het-loi")
def _():
    """What a role had still said when its group was gone is read to its end and kept; an end that was not seen is no end."""
    good, g3, (mi3, di3, m3, d3, m4, d4) = [b'{"seq": 1, "id": "a"}\n', b'{"seq": 2, "error": "b"}\n'], b'{"seq": 3, "installed": true}\n', (b'{"mark:publisher.install#3": 1.0}\n', b'{"done:publisher.install#3": 1.2}\n', b'{"mark:publisher.ack#3": 1.5}\n', b'{"done:publisher.ack#3": 2.5}\n', b'{"mark:publisher.ack#4": 3.0}\n', b'{"done:publisher.ack#4": 3.5}\n')
    issued = {1: "ready", 2: "adopt", 3: "install", 4: "install"}
    for what, holds, sent, lines, count, whole in (("trọn", (), issued, good, 2, True), ("không nói gì", (), issued, [], 0, True), ("dòng hỏng ở giữa", (), issued, [good[0], b'{"error": "x", "seq"\n', good[1]], 1, False), ("dòng cụt ở cuối", (), issued, [*good, b'{"seq": 3'], 2, False), ("mark không có holds", (), issued, [*good, m3], 2, False), ("done không có holds", (), issued, [*good, d3], 2, False),
            ("mark hợp lệ", ("publisher.ack",), issued, [*good, m3], 2, True), ("mark rồi done hợp lệ", ("publisher.ack",), issued, [*good, m3, d3, g3], 3, True), ("hai điểm giữ cùng yêu cầu", ("publisher.install", "publisher.ack"), issued, [*good, mi3, di3, m3, d3, g3], 3, True), ("hai số yêu cầu hợp lệ", ("publisher.ack",), issued, [*good, m3, d3, g3, m4, d4], 3, True),
            ("mark lặp", ("publisher.ack",), issued, [*good, m3, d3, m3], 2, False), ("mark mới khi mark cũ chưa done", ("publisher.install", "publisher.ack"), issued, [*good, mi3, m3], 2, False), ("trả lời khi mark chưa done", ("publisher.ack",), issued, [*good, m3, g3], 2, False), ("mark op sau ack", ("publisher.install", "publisher.ack"), issued, [*good, m3, d3, mi3], 2, False),
            ("done không có mark", ("publisher.ack",), issued, [*good, d3], 2, False), ("done trước mark", ("publisher.ack",), issued, [*good, d3, m3], 2, False), ("done lặp", ("publisher.ack",), issued, [*good, m3, d3, d3], 2, False),
            ("mark yêu cầu chưa cấp", ("publisher.ack",), {1: "ready", 2: "adopt"}, [*good, m3], 2, False), ("mark sai yêu cầu đang mở", ("publisher.ack",), issued, [good[0], m3, d3, good[1]], 1, False), ("mark điểm khác op đã cấp", ("publisher.ack",), {1: "ready", 2: "adopt", 3: "adopt"}, [*good, m3], 2, False),
            ("mark điểm chưa cấp", ("publisher.ack",), issued, [*good, mi3], 2, False), ("done điểm chưa cấp", ("publisher.ack",), issued, [*good, di3], 2, False), ("mark sai vai", ("keeper.ready",), issued, [b'{"mark:keeper.ready#1": 1}\n'], 0, False), ("done sai vai", ("keeper.ready",), issued, [b'{"done:keeper.ready#1": 1}\n'], 0, False), ("mark #0", ("publisher.ack",), issued, [*good, b'{"mark:publisher.ack#0": 1}\n'], 2, False), ("mark #03", ("publisher.ack",), issued, [*good, b'{"mark:publisher.ack#03": 1}\n'], 2, False), ("done #0", ("publisher.ack",), issued, [*good, b'{"done:publisher.ack#0": 1}\n'], 2, False),
            ("seq âm", (), issued, [b'{"seq": -1, "id": "a"}\n'], 0, False), ("seq không tăng", (), issued, [good[0], good[0]], 1, False), ("seq không dương", (), issued, [b'{"seq": 0, "id": "a"}\n'], 0, False), ("nhảy seq rồi mark câu đã trả lời", ("publisher.ack",), {1: "ready", 2: "install"}, [b'{"seq": 2, "installed": true}\n', b'{"mark:publisher.ack#2": 1.0}\n'], 1, False), ("mark giá trị bool", ("publisher.ack",), issued, [*good, b'{"mark:publisher.ack#3": true}\n'], 2, False), ("done giá trị bool", ("publisher.ack",), issued, [*good, m3, b'{"done:publisher.ack#3": true}\n'], 2, False), ("done sai yêu cầu đang mở", ("publisher.ack",), issued, [*good, m3, d4], 2, False),
            *((f"dòng lạ {odd!r}", ("publisher.ack",), issued, [good[0], odd, g3 if b'"seq": 2' in odd else good[1]], 1, False) for odd in (b'{"seq": 2, "seq": 2}\n', b'{"mark:keeper.close#2": 1}\n', b"3\n", b"[]\n", b"{}\n", b"null\n", b'"a"\n', b'{"error": "close failed"}\n', b'{"id": "a"}\n', b'{"seq": "1", "id": "a"}\n', b'{"seq": true, "id": "a"}\n', b'{"seq": null}\n', b'{"exit": 0}\n', b'{"mark:publisher.ack#2": 1, "error": "x"}\n', b'{"mark:publisher.ack": 1}\n', b'{"mark:publisher.ack#2": "x"}\n', b'{"done:publisher.ack#2": "x"}\n', b'{"la:publisher.ack#2": 1}\n'))):
        kin = object.__new__(ACTOR)
        kin.role, kin.holds, kin.sent, kin.asked, kin.replies, kin.late, kin.signs, kin.process = "publisher", holds, sent, {}, runner.queue.Queue(), [], {}, type("P", (), dict(stdout=lines))()
        kin.reader = type("T", (), dict(join=lambda self, limit: kin.pump(), is_alive=lambda self: False))()
        got = kin.heard(runner.now() + 1)
        need((got, len(kin.late)) == (whole, count), f"{what}: {got}, đọc được {len(kin.late)} câu")
    sig_rows = ((("keeper", {"mark:keeper.ready#1": 1.0}, {"keeper.ready"}, {}, issued, 0), True, "signal mark sai vai"), (("publisher", {"mark:keeper.ready#1": 1.0}, {"keeper.ready"}, {}, issued, 0), False, "signal mark sai vai"), (("verifier", {"mark:verifier.verify#1": 1.0}, {"verifier.verify"}, {}, {1: "read"}, 0), True, "signal verify theo op read"), (("verifier", {"mark:verifier.verify#1": 1.0}, {"verifier.verify"}, {}, {1: "ready"}, 0), False, "signal verify theo op read"), (("verifier", {"mark:verifier.read#1": 2.0}, {"verifier.read", "verifier.verify"}, {"mark:verifier.verify#1": 1.0, "done:verifier.verify#1": 1.5}, {1: "read"}, 0), False, "signal verify theo op read"), (("publisher", {"done:publisher.ack#3": 2.0}, {"publisher.ack"}, {"mark:publisher.ack#3": 1.0}, issued, 2), True, "signal done sai vai"), (("publisher", {"done:keeper.ready#1": 2.0}, {"keeper.ready"}, {"mark:keeper.ready#1": 1.0}, issued, 0), False, "signal done sai vai"), (("publisher", {"done:publisher.ack#03": 2.0}, {"publisher.ack"}, {"mark:publisher.ack#03": 1.0}, issued, 2), False, "signal done #03"), (("publisher", {"mark:publisher.ack#1\u0660": 1.0}, {"publisher.ack"}, {}, {10: "install"}, 9), False, "signal mark chữ số Unicode"), (("publisher", {"done:publisher.ack#1\u0660": 2.0}, {"publisher.ack"}, {"mark:publisher.ack#1\u0660": 1.0}, {10: "install"}, 9), False, "signal done chữ số Unicode"))
    _ = [need(bool(runner.signal(*args)) is want, msg) for args, want, msg in sig_rows]
    for role, lines, whole in (("namespace", [b'{"exit": 0}\n'], True), ("namespace", [b'{"exit": -9}\n'], True), ("namespace", [b'{"exit": 0}'], False), ("namespace", [b"[" * 200000 + b"\n"], False), ("namespace", [], False), ("namespace", [b'{"exit": 0}\n', b'{"exit": 0}\n'], False), ("namespace", [b'{"exit": "0"}\n'], False), ("namespace", [b'{"exit": true}\n'], False), ("namespace", [b'{"exit": 0, "la": 1}\n'], False), ("wrapper", [b'{"exit": 0}\n'], False)):
        kin = object.__new__(ACTOR)
        kin.whole, kin.role, kin.replies, kin.signs, kin.process = False, role, runner.queue.Queue(), {}, type("P", (), dict(stdout=lines))()
        need(tried(kin.pump) is None and kin.whole is whole and (set(kin.signs) == {"exit"}) is (whole or len(lines) == 2), f"{role} nói {[lines[0][:20]] if lines and len(lines[0]) > 80 else lines!r}: {kin.whole}, {kin.signs}")
    for platform in ("posix", "windows"):  # And through to the ledger: one role whose words were not all understood.
        for role in [*runner.ROLES, "worker", "namespace" if platform == "posix" else "wrapper"]:
            lab, world, rc, out = ride(platform=platform, garbled=role)
            need(rc == 5 and lab.roles()[-1] == "suspended" and "ban-giao" not in out, f"{platform}: {role} nói một dòng không hiểu được: rc {rc}, sổ {lab.roles()[-1]}")
    seen_h, cyc = {}, stub_cycle()
    vars(cyc).update(fixture=dict(holds={"publisher.ack": -1, "keeper.close": None}), reader=None, worker=dict(region="/r"), held=1, marks="/m")
    with patched(runner, "Actor", lambda r, **kw: (seen_h.__setitem__(r, kw.get("holds")), type("A", (), dict(job=0))())[1]):
        runner.Lifecycle.ready(cyc, 1.0)
    need(seen_h == dict.fromkeys((*runner.ROLES, "worker", "witness"), {"publisher.ack"}), f"ready không truyền holds: {seen_h}")
    for alive in (False, True):
        kin, waited = object.__new__(ACTOR), []
        kin.asked, kin.replies, kin.late, kin.whole = {4: ("give", 7)}, runner.queue.Queue(), [], True
        kin.reader = type("T", (), dict(join=lambda self, limit: waited.append(limit), is_alive=lambda self: alive))()
        kin.replies.put(dict(seq=4, error="a")), kin.replies.put(dict(seq=5, error="b"))
        with patched(runner, "now", lambda: 9.0):
            got = kin.heard(10.0)
        need((got, kin.late, waited) == (not alive, [dict(op="give", about=7, reply=dict(seq=4, error="a")), dict(op=None, about=None, reply=dict(seq=5, error="b"))], [1.0]), f"luồng đọc {'còn chạy' if alive else 'đã xong'}: {got}, {kin.late}, chờ {waited}")
@case("tc-noi-loi")
def _():
    """In whole runs: each answer in its turn is an error, as when a reference the step took did not close: in time, at its limit, or only read once the role had been stopped. Never healthy, whatever is undone after it."""
    counts, wrong = [], dict(error="OSError: hệ điều hành từ chối")
    for platform in ("posix", "windows"):
        for base in ("published", "mat-xac-nhan", "adopt-im"):
            ops = [op for op in dict.fromkeys(through(base, platform=platform)[1].ops) if not op.startswith("loaded:")]
            counts.append(len(ops))
            for op in ops:
                for what, how, given in (("kịp", base, dict(twist={op: wrong})), ("muộn", f"{base}|{op}", dict(twist={op: wrong})), ("đọc được sau khi dừng", base, dict(unread={op.split(":")[1]: dict(wrong, seq=99)}))):
                    lab, world, rc, out = ride(how, platform, **given)
                    need(op in world.ops, f"chưa tới điểm đo: {op}")
                    need(op == dict(PATHS_NOI).get(base, (None,))[0] and what != "đọc được sau khi dừng" or lab.roles()[-1] == "suspended" and "ban-giao" not in out, f"{platform} {base}: {op} trả lời bằng lỗi, {what}: rc {rc}, sổ {lab.roles()[-1]}")
    return f"{counts} câu hỏi"
@case("tc-noi-dinh-danh")
def _():
    """In whole runs: every identity a role names, changed on its own. The object made, handed over, held, read, disposed and let go of is one object, and so are the stage and the processes; where the lifecycle can still undo the run it does, and nothing is published."""
    seen = 0
    undone = {("seal:keeper", "sha256"), ("adopt:recovery", "id"), ("adopt:publisher", "id"), ("read:verifier", "id"), ("read:verifier", "sha256"), ("held:keeper", "id")}
    for platform in ("posix", "windows"):
        custodian, other, cha, stg, oth = "keeper" if platform == "windows" else "namespace", oid("0B", platform), oid("0C", platform), oid("5A", platform), oid("0F", platform)
        for base, fields in (("published", {"seal:keeper": ("id", "sha256", "dir"), "give:keeper": ("to",), "adopt:recovery": ("id", "pid"), "adopt:publisher": ("id", "pid"), "read:verifier": ("id", "sha256"), "held:keeper": ("id", "pid"), "read:observer": ("id", "sha256"), "close:keeper": ("made", "object"), f"stage:{custodian}": ("identity", "path"), f"seal-stage:{custodian}": ("identity", "inventory"), f"release:{custodian}": ("identity", "inventory"), "absent:observer": ("path",), "ready:recovery": ("pid", "role")}),
                             ("mat-xac-nhan", {"revoke:recovery": ("id",), "close:keeper": ("made", "object"), "absent:observer": ("path",)}), ("adopt-im", {"revoke:keeper": ("id",), "close:keeper": ("made", "object")})):
            for op, names in fields.items():
                for name in names:
                    for value in (other, None):
                        lab, world, rc, out = ride(base, platform, twist={op: {name: value}})
                        seen += 1
                        need(op in world.ops, f"chưa tới điểm đo: {op}")
                        state = lab.roles()[-1]
                        need("ban-giao" not in out and (state == "suspended" or (op, name) in undone and lab.last().data["E"]["outcome"] == "recovered"), f"{platform} {base}: {op} nêu {name} = {value}: rc {rc}, sổ {state}")
        raw = payload(R1).hex()
        checks = [("seal-stage trả danh mục khác yêu cầu", "published", {f"seal-stage:{custodian}": dict(inventory="e" * 64), f"release:{custodian}": dict(inventory="e" * 64)}, lambda h, st, p, a: [h, st[0], st[1], dict(st[2], ledger="e" * 64), p]), ("read:observer trả hex chữ hoa", "published", {"read:observer": dict(hex=raw.upper())}, None), ("read:observer trả hex có khoảng trắng", "published", {"read:observer": dict(hex=" ".join(raw[i:i + 2] for i in range(0, len(raw), 2)))}, None), ("stage trùng thư mục công bố", "published", {f"{ev}:{custodian}": dict(identity=cha) for ev in ("stage", "seal-stage", "release")}, lambda h, st, p, a: [h, st[0], dict(st[1], identity=cha), dict(st[2], identity=cha), p]),
                  ("biên nhận trùng thư mục công bố", "published", {**{op: dict(id=cha) for op in ("seal:keeper", "adopt:recovery", "adopt:publisher", "read:verifier", "held:keeper", "read:observer")}, "close:keeper": dict(made=cha)}, None), ("đối tượng tạo muộn trùng thư mục công bố", "published|seal:keeper", {"seal:keeper": dict(id=cha), "revoke:keeper": dict(id=cha), "close:keeper": dict(made=cha)}, None), ("give vắng mà adopt trả lời kịp đối tượng khác", "mat:give:keeper", {"adopt:recovery": dict(id=oth)}, None), ("stage.parent sai đối tượng", "published", {}, lambda h, st, p, a: [h, dict(st[0], parent=oth), *st[1:], p]), ("seal.id sai độ rộng nền", "published", {"seal:keeper": dict(id=oid("0A", "posix" if platform == "windows" else "windows"))}, None), *([("keeper trả stage ở thư mục run khác yêu cầu", "published", {}, lambda h, st, p, a: [h, dict(st[0], path="<stage-khac>"), *st[1:], p])] if platform == "windows" else [])]
        for what, base, tw, sc in checks:
            lab, _, rc, out = ride(base, platform, twist=tw, **({"script": sc} if sc else {}))
            seen += 1
            need(rc == 5 and lab.roles()[-1] == "suspended" and "ban-giao" not in out, f"{platform}: {what}: rc {rc}, sổ {lab.roles()[-1]}")
        for what, base, tw in (("biên nhận trùng stage", "published", {**{op: dict(id=stg) for op in ("seal:keeper", "adopt:recovery", "adopt:publisher", "read:verifier", "held:keeper", "read:observer")}, "close:keeper": dict(made=stg)}), ("đối tượng tạo muộn trùng stage", "published|seal:keeper", {"seal:keeper": dict(id=stg), "revoke:keeper": dict(id=stg), "close:keeper": dict(made=stg)})):
            lab, _, rc, out = ride(base, platform, twist=tw)
            seen += 1
            need(rc == 0 and lab.roles()[-1] == "settling" and ("ban-giao" in out) is (base == "published"), f"{platform}: {what} phải khỏe: rc {rc}, sổ {lab.roles()[-1]}")
    return f"{seen} định danh"
@case("tc-noi-yeu-cau")
def _():
    """Every kind of request the wrapper can send, one more at every place of three healthy scripts, the places before its claim included: never healthy. And every answer of those scripts in its turn that nobody takes: only the last word of a wrapper that gave up may go unheard."""
    scripts = {"published": lambda hello, stage, publish, abandon: [hello, *stage, publish], "idle": lambda hello, stage, publish, abandon: [hello, abandon], "stage hỏng": lambda hello, stage, publish, abandon: [hello, stage[0], stage[2], abandon]}
    kinds = {"hello": lambda *a: a[0], "stage": lambda *a: a[1][0], "seal": lambda *a: a[1][1], "release": lambda *a: a[1][2], "publish": lambda *a: a[2], "abandon": lambda *a: a[3], "lạ": lambda *a: dict(op="la"), "không tên": lambda *a: {}, "tên không phải chữ": lambda *a: dict(op=[1])}
    seen = 0
    for platform in ("posix", "windows"):
        for name, script in scripts.items():
            count = len(script({}, [{}] * 3, {}, {}))
            for place in range(count + 1):
                for kind, extra in kinds.items():
                    lab, world, rc, out = ride(platform=platform, script=lambda *a: [*script(*a)[:place], extra(*a), *script(*a)[place:]])
                    seen += 1
                    if (name, kind, place) == ("stage hỏng", "seal", 2):  # Sealed, given back, then given up: that too is a healthy way to end without a receipt.
                        need(rc == 0 and lab.roles()[-1] == "settling", f"{platform}: stage đã niêm, đã nhả, rồi bỏ: rc {rc}")
                        continue
                    need(len(world.replies) == count + 1 and rc == 5 and lab.roles()[-1] == "suspended" and "ban-giao" not in out, f"{platform}, {name}: thêm {kind} ở {place}: rc {rc}, sổ {lab.roles()[-1]}")
            for mute in range(count):
                lab, world, rc, out = ride(platform=platform, script=script, mute=mute)
                seen += 1
                fine = name != "published" and mute == count - 1
                need(len(world.replies) == count and rc == (0 if fine else 5) and lab.roles()[-1] == ("settling" if fine else "suspended"), f"{platform}, {name}: không ai nhận câu trả lời thứ {mute}: rc {rc}, sổ {lab.roles()[-1]}")
    return f"{seen} lượt"
# ---- Câu của từng đường khỏe: thiếu, lặp, đổi chỗ, chèn, giá trị, cửa. Quét máy trên mọi đường, có và không có stage, cả hai nền.
def every():
    for path in TOLD:
        for stage in (False, True, "hong"):
            for platform in ("posix", "windows"):
                E = told(path, platform, stage)
                yield f"{path} stage={stage} {platform}", E, E["outcome"]
def level(E, notes):
    """The same evidence with these records, they and the answers in them numbered afresh: only their order and their presence can tell."""
    return runner.judge(dict(E, trace=[dict(entry, n=index, **(dict(reply=dict(entry["reply"], seq=index)) if "seq" in (entry.get("reply") or ()) else {})) for index, entry in enumerate(notes, 1)]))
def numbered(note, windows=True):
    """The same record with the number of its request, where it is an answer, and with no handle where the platform gives none."""
    return dict(note, reply=dict(note["reply"], seq=1, **(dict(handle=None) if note["event"] == "give" and not windows else {}))) if note.get("reply") and note["event"] != "stopped" else note
def of_note(entry):
    return f"{entry['event']}:{entry.get('role') or '-'}"
@case("tc-noi-mau-yeu-cau")
def _():
    seen, deep = 0, []
    for _ in range(20000):
        deep = [deep]
    for platform in ("posix", "windows"):
        for path in ("published", "idle", "stage-hong"):
            script = ride(path, platform)[1].script
            for at, line in enumerate(script):
                bad_vals = (None, "", [], {}, True, "x y", float("inf"), 10**400, "0A", oid("0F", platform != "windows"))
                changes = [{k: v for k, v in line.items() if k != g} for g in line] + [dict(line, la=1)] + [dict(line, **{k: v}) for k in line for v in bad_vals if (v not in ("0A", oid("0F", platform != "windows")) or k in ("parent", "identity")) and not (v is None and (line["op"], k) in (("abandon", "cutoff"), *[("release", "ledger")] * (path == "stage-hong")))]
                changes += [dict(line, seq=v) for v in (0, -1, at, at + 2)] + [dict(line, **{k: v}) for k, v in dict(identity=oid("0F", platform), ledger="e" * 64, cutoff=61.0, path="/noi/khac/stage").items() if k in line and not (path == "idle" and k == "cutoff" or path == "stage-hong" and k == "ledger")]
                for bad in changes:
                    said, seen = "số quá lớn" if 10**400 in bad.values() else bad, seen + 1
                    _ = (need(isinstance(got := tried(ride, path, platform, script=[*script[:at], bad, *script[at + 1:]]), tuple), f"{platform} {path}: yêu cầu {at} thành {said}: launcher dừng vì {type(got).__name__}"), need(got[2] == 5 and got[0].roles()[-1] == "suspended" and "ban-giao" not in got[3], f"{platform} {path}: yêu cầu {at} thành {said}: rc {got[2]}, sổ {got[0].roles()[-1]}"))
                    need(platform != "posix" or line["op"] != "stage" or "stage:namespace" not in got[1].ops, f"{platform} {path}: stage sai đường dẫn vẫn gửi namespace")
        _ = (need(isinstance(got := tried(ride, "idle", platform, script=[dict(op="hello", nonce="00" * 16, seq=1), dict(op="abandon", cutoff=60.0, seq=deep)]), tuple), f"{platform}: số thứ tự lồng sâu: launcher dừng vì {type(got).__name__}"), need(got[2] == 5 and [n["event"] for n in got[1].final["trace"]].count("strange") == 1, f"{platform}: số thứ tự lồng sâu: rc {got[2]}"))
    return f"{seen} yêu cầu"
@case("tc-cau-chung")
def _():
    for what, E, want in every():
        need(runner.judge(E) == want, f"đối chứng dương {what}: {runner.judge(E)}")
    for path in TOLD:
        lab = Lab(D=5.0).to(R1, "inflight")
        need(lab.settle(R1, t=99.9, E=lab.evidence(R1, path=path))[0] == "settling", f"sổ không nhận {path}")
@case("tc-cau-thieu")
def _():
    for what, E, want in every():
        for at, entry in enumerate(E["trace"]):
            need(level(E, E["trace"][:at] + E["trace"][at + 1:]) == "unconfirmed", f"{what}: thiếu {of_note(entry)} ở {at} vẫn khỏe")
@case("tc-cau-thieu-khoi")
def _():
    """Whole neighbouring stretches missing, as when a step of the lifecycle and all it records is skipped."""
    for what, E, want in every():
        notes = E["trace"]
        for one in range(len(notes)):
            for other in range(one + 2, len(notes) + 1):
                need(level(E, notes[:one] + notes[other:]) == "unconfirmed", f"{what}: thiếu cả đoạn {of_note(notes[one])} tới {of_note(notes[other - 1])} ở {one} vẫn khỏe")
@case("tc-cau-lap")
def _():
    for what, E, want in every():
        for at, entry in enumerate(E["trace"]):
            for place in range(at, len(E["trace"]) + 1):
                need(level(E, E["trace"][:place] + [entry] + E["trace"][place:]) == "unconfirmed", f"{what}: {of_note(entry)} của {at} lặp ở {place} vẫn khỏe")
@case("tc-cau-doi-cho")
def _():
    for what, E, want in every():
        notes, last = E["trace"], len(E["trace"]) - 1
        free = next(at for at in range(last, 0, -1) if notes[at - 1]["event"] != "stopped")  # From here on only the final stops, whose order says nothing.
        for one in range(last + 1):
            for other in range(one + 1, last + 1):
                changed = list(notes)
                changed[one], changed[other] = notes[other], notes[one]
                same = free <= one and other < last
                need(level(E, changed) == (want if same else "unconfirmed"), f"{what}: đổi chỗ {of_note(notes[one])} ở {one} với {of_note(notes[other])} ở {other}: cần {want if same else 'unconfirmed'}")
STRANGE = lambda p: [dict(event="abandon"), dict(event="strange"), dict(event="foreign"), dict(event="retained"), dict(event="handoff", role="recovery", refused=15), dict(event="claim", fresh=True), dict(event="claim", fresh=False), r("holding", "witness", holding=[], free=[], probes=[]), dict(event="recovery", outcome="recovered", left_ms=1), dict(event="released", refs=[], closed=[]), dict(event="la"), gone("la"), *took("publisher", p), *tried_out(dict(id=oid("0A", p), sha256="e" * 64), p), revoke("recovery", revoked=True, id=oid("0A", p)), revoke("keeper", revoked=True, id=oid("0A", p)), r("read", "observer", id=oid("0A", p), sha256="e" * 64, hex="00"), r("close", "keeper", refs=[], object="none", made=None, closed=[]), dict(event="seal", role="keeper", reply=None), *(r("stage", role, path="s", identity=oid("5A", p)) for role in ("keeper", "namespace")), r("absent", "observer", path=NAMES[0], absent=True, note="vắng"), r("enter", "namespace", pid=1, rights=[True] * 6, principal="p")]  # Each in the form of its kind, so that only its place can tell.
STRETCH = lambda p: [took("recovery", p), took("publisher", p), took("recovery", p) + took("publisher", p), gave("recovery"), gave("publisher"), tried_out(dict(id=oid("0A", p), sha256=runner.digest(payload(R1))), p), tried_out(dict(id=oid("00", p), sha256="00" * 32), p), *([r("stage", role, path="s", identity=oid("5A", p)), r("release", role, custody="gone", identity=oid("5A", p), inventory=None)] for role in ("namespace", "keeper"))]  # Whole steps.
@case("tc-cau-chen")
def _():
    for what, E, want in every():
        stretches = STRETCH(E["os"])
        for place in range(len(E["trace"]) + 1):
            for extra in [*([one] for one in STRANGE(E["os"])), *stretches]:
                got = level(E, E["trace"][:place] + [dict(numbered(note, E["os"] == "windows"), at=E["trace"][max(place - 1, 0)]["at"]) for note in extra] + E["trace"][place:])
                right = want if what.startswith("het-cua") and (extra is stretches[6]) and of_note(E["trace"][place - 1]) == "adopt:publisher" else "unconfirmed"  # A permit in time whose confirmation then failed: the very sentence of `recovered`.
                need(got == right, f"{what}: chèn {' '.join(map(of_note, extra))} ở {place}: {got}, cần {right}")
def bent(value):
    """Other values of one field: gone wrong in every way its kind allows, those that still have the form of the field included."""
    if isinstance(value, bool):
        return [not value, None] + [1] * value
    if isinstance(value, list):
        return [None, [], *([value[:-1], [*value, value[-1]], [*value[:-1], None], *([*value[:at], not value[at] if isinstance(value[at], bool) else "la", *value[at + 1:]] for at in range(len(value)))] if value else [["la"]]), *([[1, *value[1:]]] if value and value[0] is True else [])]
    if isinstance(value, int):
        return ["la", None, value + 1000, 0, -1, float(value), True]
    if value is None:
        return ["la", [], 1]
    return ["la", None, "e" * 64, "0F", "0F" * 16, "0F" * 24, *([word for word in ("held", "none", "gone") if word != value] if value in ("none", "held", "gone") else ())]
BOTH = ("posix", "windows")
TU_DO = {  # (scope, field): (platforms, kind, reason). Closed table of every field not constrained on that platform; merges the old FREE table.
    ("enter", "principal"): (("posix",), str, "chỉ để người đọc và wrapper tự đối chiếu; judge không quyết định"), ("seal-stage", "members"): (BOTH, 1, "số thành viên phụ thuộc gói artifact; mẫu chỉ đòi nguyên dương"),
    ("seal", "ms"): (BOTH, [int], "thời gian từng bước niêm để chẩn đoán trễ; chỉ để người đọc"), ("give", "handle"): (("windows",), 1, "số handle Windows cấp trong bảng đích; POSIX bị ràng buộc là None"),
    ("absent", "note"): (BOTH, str, "ghi chú lỗi OS khi tra vắng; chỉ để người đọc"), ("holding", "holding"): (BOTH, list, "quan sát thô của witness về cổng giữ ở fixture; không quyết định"),
    ("holding", "free"): (BOTH, list, "quan sát thô của witness về cổng mở ở fixture; không quyết định"), ("holding", "probes"): (BOTH, list, "mốc từng phép dò của witness để chẩn đoán ở fixture; không quyết định"),
    ("recovery", "left_ms"): (BOTH, int, "thời gian còn lại trước C−0,25 s để chẩn đoán; chỉ để người đọc"), ("stopped", "running"): (BOTH, int, "số tiến trình còn chạy lúc bắt đầu dừng; chỉ để người đọc"),
    ("stopped", "holding"): (BOTH, list, "cổng giữ witness thấy trước khi dừng ở fixture; chỉ để người đọc"), ("stopped", "released"): (BOTH, list, "cổng giữ witness thấy nhả sau khi dừng ở fixture; chỉ để người đọc"),
    ("evidence", "exit_code"): (BOTH, int, "giá trị mã thoát thuộc gói wp1685-bien-nhan (#2048); gói này chỉ buộc kiểu số nguyên"), ("evidence", "roots"): (BOTH, dict, "PID tiến trình gốc launcher khởi để người đọc (dict khớp tập holders với PID hợp lệ theo nền); bàn giao dùng receivers"),
    ("evidence", "held"): (BOTH, list, "tóm tắt điểm giữ từ stopped.released cho fixture/qualify; không quyết định"), ("evidence", "signs"): (BOTH, dict, "nhật ký thô tín hiệu tự phát; Actor đã kiểm khi đọc và exit đã tách sang exit_code"),
}
def loose(E, at, field, value):
    entry = E["trace"][at]
    role, event, path, platform = entry.get("role"), entry["event"], E["outcome"], E["os"]
    if field == "seq":  # Any number that keeps the answers of this role in the order they were asked.
        mine = [value if index == at else note["reply"]["seq"] for index, note in enumerate(E["trace"]) if note.get("role") == role and note.get("reply") and note["event"] != "stopped"]
        return type(value) is int and value > 0 and mine == sorted(set(mine))
    if (event, field) == ("enter", "pid"):
        return type(value) is int and value > 0 and value not in E["receivers"].values()
    if value is KeyError:
        return False
    if (free := TU_DO.get((event, field))) and platform in free[0]:
        return type(value) is int and value > 0 if free[1] == 1 else isinstance(value, list) and all(type(part) is int for part in value) if free[1] == [int] else type(value) is free[1] or value is None and field == "holding"
    formed = value in (oid("0F", platform), "e" * 64) and (value == "e" * 64) is (field == "sha256")  # Another object, but said as a working step says one.
    if path == "recovered" and formed and (event == "held" and field == "id" or (event, role) == ("read", "verifier")):  # The confirmation had failed already: at the verifier's own read.
        return True
    return event == "adopt" and field == "id" and formed and E["trace"][at + 1]["event"] == "stopped"  # The last handoff, acknowledged with another object: that too is one of the healthy sentences.
@case("tc-cau-gia-tri")
def _():
    seen = 0
    for what, E, want in every():
        for at, entry in enumerate(E["trace"]):
            rep = entry.get("reply")
            for field in [k for k in (rep or entry) if rep or k not in ("event", "role", "n", "at", "reply")]:
                cur = (rep or entry)[field]
                for value in [*bent(cur), KeyError]:
                    if not (value == cur and type(value) is type(cur) and value != [1, *(cur or [0])[1:]] or value is None and cur is None):
                        changed = json.loads(json.dumps(E))
                        tgt = changed["trace"][at]["reply"] if rep else changed["trace"][at]
                        tgt.pop(field) if value is KeyError else tgt.__setitem__(field, value)
                        seen += 1
                        need((got := runner.judge(changed)) == (right := want if loose(E, at, field, value) else "unconfirmed"), f"{what}: {of_note(entry)} ở {at}, {field} = {value!r}: {got}, cần {right}")
            _ = not rep or [need(runner.judge(dict(E, trace=[dict(entry, reply=dict(rep, **{m: "ff"})) if i == at else n for i, n in enumerate(E["trace"])])) == "unconfirmed", f"{what}: {of_note(entry)} ở {at} có trường lạ {m}: vẫn khỏe") for m in ("la", "hex", "error")]
            _ = [need(runner.judge(dict(E, trace=[dict(entry, **{f: v}) if i == at else n for i, n in enumerate(E["trace"])])) == "unconfirmed", f"{what}: {of_note(entry)} ở {at}, {f} = {v}: vẫn khỏe") for f, v in (("event", "la"), ("role", "la"), ("n", 0), ("n", entry["n"] + 1), ("n", float(entry["n"])), ("n", True), ("at", None), ("at", float("nan")), ("la", 1)) if v is not entry.get(f)]
    with patched(runner, "WINDOWS", True):
        _ = [need(not runner.PID(0, False), "PID nhận 0"), need(not runner.PID(1 << 32, True), "PID Windows nhận 2^32"), need(runner.PID(1 << 32, False), "PID theo tham số windows")]
    _ = [need(runner.answered_well(op, rep, "keeper", win) is (not win), f"PID 2^32 ở {op} win={win}") for win in (True, False) for op, rep in (("ready", dict(role="keeper", pid=1 << 32, wrote=None, denied=None, seq=1)), ("give", dict(handle=1 if win else None, to=1 << 32, seq=1)), ("adopt", dict(id=oid("0A", win), pid=1 << 32, seq=1)), ("held", dict(id=oid("0A", win), pid=1 << 32, seq=1)))]
    need(not runner.recorded_well(dict(event="handoff", role="recovery", refused=1 << 32, n=1, at=1.0), True) and runner.recorded_well(dict(event="handoff", role="recovery", refused=1 << 32, n=1, at=1.0), False), "PID 2^32 ở handoff")
    return f"{seen} giá trị"
def fixture_ev(platform, has_worker=True, has_witness=True):
    E, seen = told("recovered", platform), numbered(r("holding", "witness", holding=[], free=[], probes=[]))
    wr, drop = E["wrapper"], {E["wrapper"], *(() if has_worker else ("worker",))}
    E = {k: v for k, v in E.items() if k not in ("deadline", "exit_at", "exit_code")}
    E["holders"] = sorted([r_ for r_ in E["holders"] if r_ not in drop] + ["witness"] * has_witness)
    E.update(receivers={k: v for k, v in E["receivers"].items() if k not in drop}, roots={r_: PIDS.get(r_, 80) for r_ in E["holders"]}, stage_in=None if not has_worker and platform == "windows" else E["stage_in"])
    notes = [n for n in E["trace"] if n["event"] not in ("enter", "claim") and n.get("role") not in drop]
    first, refs = next(i for i, n in enumerate(notes) if n["event"] == "stopped"), [x for x in notes[-1]["refs"] if x not in ("stdout", f"job:{wr}", *(("region", "job:worker", "proof:worker") if not has_worker else ()))] + ["marks", "job:witness"] * (platform == "windows" and has_witness)
    notes[-1].update(refs=refs, closed=[True] * len(refs))
    return E, seen, [*notes[:first], *([dict(seen, at=11.0)] * has_witness), *notes[first:-1], *([dict(gone("witness"), at=notes[-1]["at"]), dict(seen, at=notes[-1]["at"], reply=dict(seen["reply"], seq=2))] * has_witness), notes[-1]]
@case("tc-cau-fixture")
def _():
    """N03-N10 fixtures without wrapper: 3 exit keys forbidden, cells preserved, witness observations and late replies verified."""
    ctx_log = []
    for platform in ("posix", "windows"):
        E, seen, notes = fixture_ev(platform)
        same = [dict(n, readers="same principal: fixture only") if "fine" in n else n for n in notes]
        _ = [need(ok, m) for ok, m in ((level(E, notes) == "recovered", f"đối chứng dương {platform}: {level(E, notes)}"), (level(E, same) == ("recovered" if platform == "posix" else "unconfirmed") and level(told("recovered", platform), [dict(n, readers="same principal: fixture only") if "fine" in n else n for n in told("recovered", platform)["trace"]]) == "unconfirmed", f"{platform}: chỉ fixture POSIX mới được để reader chung một principal"), (level(E, [dict(n, readers="la") if "fine" in n else n for n in notes]) == "unconfirmed", f"{platform}: fixture readers='la' vẫn khỏe"))]
        _ = [need(level(E, [dict(n, reply=dict(n["reply"], denied=d)) if (n["event"], n.get("role")) == ("ready", "verifier") else n for n in src]) == w, m) for src, d, w, m in ((same, [False, True, False, True], "recovered" if platform == "posix" else "unconfirmed", f"{platform}: fixture denied={[False, True, False, True]!r}: cần {'recovered' if platform == 'posix' else 'unconfirmed'}"), (same, [False, "rac", None, True], "unconfirmed", f"{platform}: fixture denied={[False, 'rac', None, True]!r}: cần unconfirmed"), (same, [False, True, False], "unconfirmed", f"{platform}: fixture denied={[False, True, False]!r}: cần unconfirmed"), (notes, [False, True, False, True], "unconfirmed", f"{platform}: os-verified mà denied có False vẫn khỏe"))]
        need(all(level(E, [dict(n, reply=dict(n["reply"], **{f: "la"})) if (n["event"], n.get("role")) == ("holding", "witness") else n for n in notes]) == "unconfirmed" for f in ("holding", "free", "probes")), f"{platform}: holding trường sai kiểu vẫn khỏe")
        miss, w_bad = [dict(n, reply=None) if i == len(notes) - 2 else n for i, n in enumerate(notes)], (dict(op="holding", about=None, reply=dict(error="x", seq=99)), dict(op="holding", about=None, reply=dict(holding="la", free=[], probes=[], seq=99)), dict(op="install", about=None, reply=dict(installed=True, seq=99)), dict(op="holding", about=1, reply=dict(holding=[], free=[], probes=[], seq=99)))
        _ = [need(level(dict(E, late=dict(witness=[bw])), src) == w, f"{platform}: câu muộn witness {bw}: cần {w}") for src, bw, w in ((miss, dict(op="holding", about=None, reply=dict(holding=["a"], free=["b"], probes=[["g", 1, 2]], seq=99)), "recovered"), *((miss, w_, "unconfirmed") for w_ in w_bad), (notes, dict(op="holding", about=None, reply=dict(holding=[], free=[], probes=[], seq=99)), "unconfirmed"))]
        f_notes, _ = [*notes[:-1], dict(gone("la"), at=notes[-1]["at"]), dict(notes[-1], refs=[*notes[-1]["refs"], *(["job:la"] if platform == "windows" else [])], closed=[True] * (len(notes[-1]["refs"]) + (platform == "windows")))], ctx_log.append(f"{platform}:witness_late:paired_1_ok,err_or_extra=unconfirmed")
        need(level(dict(E, holders=[*E["holders"], "la"], roots={**E["roots"], "la": 99}), f_notes) == "unconfirmed", f"{platform}: fixture có vai lạ vẫn khỏe")
        _ = [need((got_c := level(E, [*notes[:pl], dict(ex, at=notes[max(pl - 1, 0)]["at"]), *notes[pl:]])) == "unconfirmed", f"{platform}: chèn {of_note(ex)} ở {pl}: {got_c}") for ex in (dict(seen, role="keeper"), dict(seen, event="install", reply=dict(installed=True, seq=1)), dict(gone("witness"))) for pl in range(len(notes) + 1)]
        _ = [need(level(dict(E, holders=[h for h in E["holders"] if h != "witness"], roots={k: v for k, v in E["roots"].items() if k != "witness"}), notes) == "unconfirmed", f"{platform}: quan sát của một witness không khai vẫn được bỏ qua"), need(level(E, [dict(event="claim", fresh=True, at=10.5), *notes]) == "unconfirmed", f"{platform}: claim ở lượt không có wrapper vẫn khỏe"), need(level({k: v for k, v in E.items() if k != "stage_in"}, notes) == "unconfirmed", f"{platform}: fixture thiếu stage_in"), need(level(dict(E, stage_in=None), notes) == "recovered" and all(level(dict(E, stage_in=bad), notes) == "unconfirmed" for bad in ("", 1)), f"{platform}: fixture stage_in sai kiểu"), need(platform != "windows" or level(E, [dict(n, refs=[x for x in n["refs"] if x != "marks"], closed=n["closed"][1:]) if n["event"] == "released" else n for n in notes]) == "unconfirmed", "thiếu tham chiếu marks vẫn khỏe")]
        j_mid = lambda E_m, ns_m: runner.judge(dict(E_m, trace=[dict(n, n=i + 1) for i, n in enumerate(ns_m)]), final=False)
        for code, wk, wt in ((("N03", False, False), ("N04", False, True), ("N05", True, False), ("N06", True, True)) if platform == "windows" else (("N07", False, False), ("N08", False, True), ("N09", True, False), ("N10", True, True))):
            Ef, sw, nf = fixture_ev(platform, wk, wt)
            tails = lambda at_v: (dict(sw, at=at_v, reply=dict(sw["reply"], seq=99)), dict(sw, at=at_v, reply=None), dict(sw, at=Ef["cutoff"] + 1.0, reply=dict(sw["reply"], seq=99)))
            need(level(Ef, nf) == "recovered" and set(Ef["cells"]) == {*runner.LOWERED, "namespace"} and all(level(dict(Ef, **{ek: ev}), nf) == "unconfirmed" for ek in ("deadline", "exit_at", "exit_code") for ev in (None, 0 if ek == "exit_code" else Ef["cutoff"])) and all(level(Ef, [*nf, ex]) == "unconfirmed" for ex in tails(nf[-1]["at"])), f"{code} {platform}")
            if wt:
                nf_r, Ep_b = nf[:max(i for i, n in enumerate(nf) if n["event"] == "absent") + 1], {k: v for k, v in told("published", platform).items() if k not in ("deadline", "exit_at", "exit_code")}
                np_b = [n for n in Ep_b["trace"] if n["event"] not in ("enter", "claim") and n.get("role") not in {Ep_b["wrapper"], *(() if wk else ("worker",))}]
                u_p, Ep_f = next(i for i, n in enumerate(np_b) if (n["event"], n.get("role")) == ("held", "keeper")), dict(Ep_b, holders=Ef["holders"], receivers=Ef["receivers"], roots=Ef["roots"], stage_in=Ef["stage_in"])
                np_f = [*np_b[:u_p], dict(sw, at=np_b[u_p]["at"]), np_b[u_p]]
                need(all(level(Ef, [dict(n, at=bad_t) if i == len(nf) - 2 else n for i, n in enumerate(nf)]) == "unconfirmed" for bad_t in (Ef["cutoff"], Ef["cutoff"] + 1.0)) and j_mid(Ef, nf_r) == "recovered" and j_mid(Ep_f, np_f) == "published" and all(j_mid(Ef, [*nf_r, ex]) == "unconfirmed" for ex in tails(nf_r[-1]["at"])) and all(j_mid(Ep_f, [*np_f, ex]) == "unconfirmed" for ex in tails(np_f[-1]["at"])), f"{code} {platform} witness tail/mid")
            ctx_log.append(f"{code}:{platform}:ok,3keys_absent_enforced,witness_tail_mid_closed")
    return "; ".join(ctx_log)
@case("tc-cau-tham-chieu")
def _():
    """The names and the answers of a close changed together, so that they still agree with each other: only what had to be closed can tell."""
    for what, E, want in every():
        for at, entry in enumerate(E["trace"]):
            said = entry if entry["event"] == "released" else entry.get("reply") if entry["event"] == "close" else None
            if said is None:
                continue
            refs = said["refs"]
            unsealed = entry["event"] == "close" and what.startswith("chua-niem")
            for changed in [*(refs[:index] + refs[index + 1:] for index in range(len(refs))), *([*refs, name] for name in ["la", *refs]), *([*refs, name] for name in ("kept", "dir") if name not in refs), refs[::-1]]:
                E["trace"][at] = dict(entry, refs=changed, closed=[True] * len(changed)) if said is entry else dict(entry, reply=dict(said, refs=changed, closed=[True] * len(changed)))
                right = want if sorted(changed) == sorted(refs) or unsealed and changed in ([], ["dir"]) else "unconfirmed"
                need(runner.judge(E) == right, f"{what}: {of_note(entry)} đóng {changed}: {runner.judge(E)}, cần {right}")
            E["trace"][at] = entry
@case("tc-cau-doi")
def _():
    for platform in ("posix", "windows"):
        def both(path, stage=False):
            need(runner.judge(E := told(path, platform, stage)) == E["outcome"], f"đối chứng dương {path}")
            return E
        edit = lambda path, fn, stage=False: (fn(E := both(path, stage)) and None) or E
        set_rep = lambda E, ev, role, **kw: of(E, ev, role).update(reply=None if kw == {"reply": None} else dict(of(E, ev, role)["reply"], **kw))
        agent, ref, cha, stg, oth, other_p = "namespace" if platform == "posix" else "keeper", oid("0A", platform), oid("0C", platform), oid("5A", platform), oid("0F", platform), "posix" if platform == "windows" else "windows"
        rows = {"stage không có đường dẫn, không ai tra tên nó": dict(both("idle", True), trace=[dict(n, reply=dict(n["reply"], path="")) if (n["event"], n.get("role")) == ("stage", agent) else n for n in both("idle", True)["trace"] if n["event"] != "absent" or n["reply"]["path"] != STAGE[platform]]), "stage của người giữ khác": dict(both("idle", True), trace=[dict(n, role="keeper" if platform == "posix" else "namespace") if n["event"] in ("stage", "seal-stage", "release") else n for n in both("idle", True)["trace"]])}
        for path in ("idle", "published", "recovered"):
            for role in PIDS:
                rows[f"{path}: không ai biết tiến trình của {role}"] = edit(path, lambda E, r_=role: E["receivers"].pop(r_))
                rows.update({f"{path}: {role} trả lời từ tiến trình của {other}": edit(path, lambda E, r_=role, o_=other: set_rep(E, "ready", r_, pid=PIDS[o_])) for other in PIDS if other != role})
        for role in ("verifier", "observer", "worker"):
            for count, denied, label in ((0, [], f"không hỏi {role} quyền nào"), *([(True, [True], "cells.verifier là bool")] if role == "verifier" else [])):
                rows[label] = dict(edit("published", lambda F, r_=role, d_=denied: set_rep(F, "ready", r_, denied=d_)), cells=dict(both("published")["cells"], **{role: count}))
        if platform == "posix":
            for count, rights, label in ((0, [], "không hỏi namespace quyền nào"), (True, [True], "cells.namespace là bool")):
                rows[label] = dict(edit("published", lambda F, r_=rights: set_rep(F, "enter", "namespace", rights=r_)), cells=dict(both("published")["cells"], namespace=count))
            rows["wrapper trùng tiến trình với một vai"] = edit("published", lambda F: set_rep(F, "enter", "namespace", pid=PIDS["recovery"]))
        E_sh = both("published")
        rows["hai vai chung một tiến trình"] = dict(E_sh, receivers=dict(E_sh["receivers"], publisher=PIDS["recovery"]), trace=[dict(n, reply=dict(n["reply"], pid=PIDS["recovery"])) if n.get("role") == "publisher" and "pid" in (n.get("reply") or {}) else dict(n, reply=dict(n["reply"], to=PIDS["recovery"])) if n["event"] == "give" and (n.get("reply") or {}).get("to") == PIDS["publisher"] else n for n in E_sh["trace"]])
        rows["receivers chứa vai lạ nêu ở handoff"] = dict(edit("tu-choi-recovery", lambda F: of(F, "handoff", "recovery").update(refused=999)), receivers=dict(both("tu-choi-recovery")["receivers"], la=999))
        rows["receivers thừa vai lạ trùng PID"] = dict(both("published"), receivers=dict(both("published")["receivers"], la=PIDS["recovery"]))
        for path in ("idle", "published", "recovered", "niem-muon"):
            rows[f"{path}: stage trùng thư mục công bố"] = dict(both(path, True), trace=[dict(n, reply=dict(n["reply"], identity=cha)) if (n.get("reply") or {}).get("identity") == stg else n for n in both(path, True)["trace"]])
            if path != "idle":
                rows[f"{path}: biên nhận trùng thư mục công bố"] = json.loads(json.dumps(both(path, True)).replace(ref, cha))
                need(runner.judge(json.loads(json.dumps(both(path, True)).replace(ref, stg))) == both(path, True)["outcome"], f"{platform}, {path}: biên nhận trùng stage phải vẫn khỏe")
        for extra, add_refs, extra_notes in (("la", ["job:la"], []), ("witness", ["marks", "job:witness"], [numbered(r("holding", "witness", holding=[], free=[], probes=[]))])):
            Ep = both("published")
            rf = Ep["trace"][-1]["refs"] + add_refs * (platform == "windows")
            rows[f"holders có {extra} ở lượt run"] = dict(Ep, holders=sorted([*Ep["holders"], extra]), roots={**Ep["roots"], extra: 99}, trace=[*Ep["trace"][:-1], *[dict(n, at=Ep["trace"][4]["at"]) for n in extra_notes], dict(gone(extra), at=Ep["trace"][-1]["at"]), dict(Ep["trace"][-1], refs=rf, closed=[True] * len(rf))])
        other_w, Ei = "wrapper" if platform == "posix" else "namespace", both("idle")
        rf_w = [nm.replace("wrapper", "namespace") for nm in Ei["trace"][-1]["refs"]] if platform == "windows" else [nm for nm in Ei["trace"][-1]["refs"] if nm != "stdout"]
        rows["holders dùng wrapper của nền khác"] = dict(Ei, holders=sorted([other_w if h == Ei["wrapper"] else h for h in Ei["holders"]]), roots={other_w if k == Ei["wrapper"] else k: v for k, v in Ei["roots"].items()}, trace=[*([dict(numbered(r("enter", "namespace", pid=77, rights=[True] * 6, principal="p")), at=Ei["trace"][0]["at"])] * (platform == "windows")), *[dict(gone(other_w), at=n["at"]) if (n["event"], n.get("role")) == ("stopped", Ei["wrapper"]) else n for n in Ei["trace"][:-1] if n["event"] != "enter"], dict(Ei["trace"][-1], refs=rf_w, closed=[True] * len(rf_w))])
        for path in ("idle", "published"):
            Ew = both(path)
            rf_nw = [nm for nm in Ew["trace"][-1]["refs"] if nm not in ("region", "job:worker", "proof:worker")]
            rows[f"lượt {path} không có worker"] = dict(Ew, holders=[h for h in Ew["holders"] if h != "worker"], receivers={k: v for k, v in Ew["receivers"].items() if k != "worker"}, roots={k: v for k, v in Ew["roots"].items() if k != "worker"}, trace=[*[n for n in Ew["trace"][:-1] if n.get("role") != "worker"], dict(Ew["trace"][-1], refs=rf_nw, closed=[True] * len(rf_nw))])
        made, tardy = dict(id=ref, sha256="e" * 64, dir=cha, ms=[1], seq=1), lambda op, reply, about=None: dict(op=op, about=about, reply=reply)
        rows["câu niêm muộn nêu một đối tượng, keeper nói chưa từng tạo"] = dict(both("chua-niem"), late=dict(keeper=[tardy("seal", dict(made, seq=of(both("chua-niem"), "seal", "keeper")["n"]))]))
        fits = {"seal": ("keeper", made, None), "give": ("keeper", dict(handle=7 if platform == "windows" else None, to=PIDS["recovery"], seq=1), PIDS["recovery"]), "revoke:recovery": ("recovery", dict(revoked=True, id=ref, seq=1), None), "adopt": ("publisher", dict(id=ref, pid=PIDS["publisher"], seq=1), None), "held": ("keeper", dict(id=ref, pid=PIDS["keeper"], seq=1), None), "install": ("publisher", dict(installed=True, seq=1), None), "read": ("verifier", dict(id=ref, sha256=runner.digest(payload(R1)), seq=1), None)}
        for name, (role, reply, about) in fits.items():
            op, base_p = name.split(":")[0], {"seal": "niem-muon", "give": "recovery-im", "adopt": "publisher-im", "revoke:recovery": "keeper-thay"}.get(name, "recovered")
            unanswered = lambda **more: dict(edit(base_p, lambda E: next(n for n in reversed(E["trace"]) if (n["event"], n.get("role")) == (op, role)).update(reply=None)), **more)
            slot = next(n["n"] for n in reversed(unanswered()["trace"]) if (n["event"], n.get("role")) == (op, role))
            reply, taken = dict(reply, seq=slot), next(n["reply"]["seq"] for n in both("recovered")["trace"] if n.get("role") == role and n.get("reply"))
            right = tardy(op, reply, about)
            need(runner.judge(unanswered(late={role: [right]})) == "recovered" and (op not in ("adopt", "held", "read") or runner.judge(unanswered(late={role: [tardy(op, dict(reply, id=oth), about)]})) == "recovered"), f"{platform}: câu muộn đúng của {name}")
            if op == "read":
                E_ld = dict(unanswered(), trace=[dict(n, reply=dict(n["reply"], seq=2)) if (n["event"], n.get("role")) == ("ready", "verifier") else n for n in unanswered()["trace"]])
                need(all(runner.judge(unanswered(late={role: [tardy(op, dict(reply, **pt), about)]})) == "recovered" for pt in (dict(sha256="e" * 64), dict(id=oth, sha256="e" * 64))) and runner.judge(dict(E_ld, late=dict(verifier=[tardy("read", dict(reply, seq=3))]))) == "recovered" and runner.judge(dict(E_ld, late=dict(verifier=[tardy("read", dict(reply, seq=1))]))) == "unconfirmed", f"{platform}: read muộn sau loaded(1)/ready(2)")
            rows.update({f"hai câu muộn cho một câu hỏi: {name}": unanswered(late={role: [right, dict(right, reply=dict(reply, seq=slot + 1))]}), f"câu muộn mang số của một câu đã trả lời: {name}": unanswered(late={role: [dict(right, reply=dict(reply, seq=taken))]}), f"câu muộn sai thứ tự số trước ready: {name}": unanswered(late={role: [dict(right, reply=dict(reply, seq=1))]}), f"câu muộn của một câu đã được trả lời: {name}": dict(both("recovered"), late={role: [right]}), f"câu muộn của vai lạ: {name}": unanswered(late={"la": [right]})})
            ok_other = lambda k, v: k == "seq" and v == 999 and role != "keeper" or (op, k, v) in (("adopt", "id", None), ("seal", "sha256", "e" * 64)) or op in ("adopt", "held", "read") and k == "id" and v == oth or op == "read" and k == "sha256" and v == "e" * 64
            rows.update({f"câu muộn của {name} là {bad}": unanswered(late={role: [tardy(op, bad, about)]}) for bad in [dict(reply, **{k: v}) for k in reply for v in (("0F", oid("0B", other_p), None, 999, "e" * 64, oth) if k != "handle" else ("la", 7 if reply[k] is None else None)) if not ok_other(k, v)] + [{k: v for k, v in reply.items() if k != g} for g in reply] + [dict(reply, la=1), dict(error="x", seq=slot), {}, None]})
            rows.update({f"câu muộn {what}: {name}": unanswered(late={role: [entry]}) for what, entry in (("không rõ yêu cầu", dict(right, op=None)), ("của yêu cầu khác", dict(right, op="close")), ("thừa trường", dict(right, la=1)), *(("nêu about khác None", dict(right, about=999)) for _ in [1] if op != "give"))})
        g_seq = of(both("recovery-im"), "give", "keeper")["n"]
        rows["give muộn cho tiến trình khác"] = dict(edit("recovery-im", lambda E: set_rep(E, "give", "keeper", reply=None)), late=dict(keeper=[tardy("give", dict(handle=7 if platform == "windows" else None, to=999, seq=g_seq), PIDS["recovery"])]))
        rows["give muộn cho một vai khác, cả câu hỏi lẫn câu trả lời"] = dict(rows["give muộn cho tiến trình khác"], late=dict(keeper=[tardy("give", dict(handle=7 if platform == "windows" else None, to=PIDS["publisher"], seq=g_seq), PIDS["publisher"])]))
        rows.update({f"give muộn với about={bad_a!r}": dict(rows["give muộn cho tiến trình khác"], late=dict(keeper=[tardy("give", dict(handle=7 if platform == "windows" else None, to=PIDS["recovery"], seq=g_seq), bad_a)])) for bad_a in (float(PIDS["recovery"]), True, 0, -1, str(PIDS["recovery"]), None, 1 << 32)})
        Ef_w, _, nf_w = fixture_ev(platform)
        need(level(dict(Ef_w, late=dict(witness=[tardy("holding", dict(holding=[], free=[], probes=[], seq=99))])), [dict(n, reply=None) if i == len(nf_w) - 2 else n for i, n in enumerate(nf_w)]) == "recovered", f"{platform}: witness đã khai")
        rows["câu muộn của witness không khai"] = dict(both("idle"), late=dict(witness=[tardy("holding", dict(holding=[], free=[], probes=[], seq=1))]))
        rows.update({f"{path}: có một câu muộn là lỗi": dict(both(path), late=dict(verifier=[tardy("read", dict(error="x", seq=1))])) for path in ("idle", "published")})
        rows["recovery nhận mà keeper chưa từng trao"] = edit("published", lambda E: set_rep(E, "give", "keeper", reply=None))
        for la in (False, True):
            Er = both("recovery-im")
            ad = dict(id=oth, pid=PIDS["recovery"], seq=of(Er, "adopt", "recovery")["n"])
            rows[f"give vắng mà adopt trả lời {'muộn' if la else 'kịp đối tượng khác'}"] = dict(Er, late=dict(recovery=[tardy("adopt", ad)]) if la else {}, trace=[dict(n, reply=None) if (n["event"], n.get("role")) == ("give", "keeper") else dict(n, reply=None if la else ad) if (n["event"], n.get("role")) == ("adopt", "recovery") else n for n in Er["trace"]])
        for rl in (False, True):
            Ec = both("recovered")
            rd = dict(id=None, sha256=None, seq=of(Ec, "read", "verifier")["n"])
            rows[f"install muộn=True mà read=None (late={rl})"] = dict(Ec, late=dict(publisher=[tardy("install", dict(installed=True, seq=of(Ec, "install", "publisher")["n"]))], **({} if not rl else dict(verifier=[tardy("read", rd)]))), trace=[dict(n, reply=None) if (n["event"], n.get("role")) == ("install", "publisher") else dict(n, reply=None if rl else rd) if (n["event"], n.get("role")) == ("read", "verifier") else n for n in Ec["trace"]])
        Esb, Eri, Ere = both("sai-byte"), both("recovery-im"), both("recovered")
        rows.update({"expected=None khi đã yêu cầu niêm": dict(edit("sai-byte", lambda E: set_rep(E, "seal", "keeper", sha256=runner.digest(payload(R1)))), sealed=dict(Esb["sealed"], sha256=runner.digest(payload(R1))), expected=None), "cutoff và deadline là inf": dict(both("idle"), cutoff=float("inf"), deadline=float("inf")), "cutoff là bool": dict(both("idle"), trace=[dict(n, at=round(0.01 * i, 4)) for i, n in enumerate(both("idle")["trace"], 1)], cutoff=True, deadline=2.0, exit_at=0.05), "không ai xác nhận đã đặt tên": edit("published", lambda E: set_rep(E, "install", "publisher", reply=None)), "danh mục hai bên cùng không phải một băm": dict(both("idle", True), trace=[dict(n, reply=dict(n["reply"], inventory="la")) if (n["event"], n.get("role")) in (("seal-stage", agent), ("release", agent)) else n for n in both("idle", True)["trace"]]),
                     "keeper còn giữ mà không nêu đối tượng, và không ai được trả lời lúc niêm": edit("chua-niem", lambda E: set_rep(E, "close", "keeper", object="held")), "keeper không thu hồi mà chỉ đóng": dict(Eri, trace=[dict(n, reply=dict(revoked=False, seq=1)) if (n["event"], n.get("role")) == ("revoke", "keeper") else dict(n, reply=dict(n["reply"], refs=["kept", "dir"], object="held", closed=[True, True])) if (n["event"], n.get("role")) == ("close", "keeper") else n for n in Eri["trace"]]),
                     "keeper huỷ và đóng cùng nêu đối tượng khác cái đã niêm": dict(Eri, trace=[dict(n, reply=dict(n["reply"], id=oid("0B", platform))) if (n["event"], n.get("role")) == ("revoke", "keeper") else dict(n, reply=dict(n["reply"], made=oid("0B", platform))) if (n["event"], n.get("role")) == ("close", "keeper") else n for n in Eri["trace"]]), "cả hai cùng thu hồi": dict(Ere, trace=[*Ere["trace"][:Ere["trace"].index(of(Ere, "revoke", "recovery")) + 1], dict(numbered(revoke("keeper", revoked=True, id=ref)), at=of(Ere, "revoke", "recovery")["at"]), *[dict(n, reply=dict(n["reply"], refs=["dir"], object="gone", closed=[True])) if (n["event"], n.get("role")) == ("close", "keeper") else n for n in Ere["trace"][Ere["trace"].index(of(Ere, "revoke", "recovery")) + 1:]]])})
        for what, E in rows.items():
            need(level(E, E["trace"]) == "unconfirmed", f"{platform}, {what}: vẫn {level(E, E['trace'])}")
@case("tc-cau-cho-stage")
def _():
    """Where the stage was made, one part of its path at a time, the lookup of its name following along."""
    for platform, right, wrong in (("posix", "/sim/stage", ("/sim/stage2", "/sim/Stage", "/sim2/stage", "/sim/a/stage", "/sim//stage", "/sim\\stage", "/stage", "stage", "")), ("windows", STAGE["windows"], ("/sim/work/a/stage2", "/sim/work2/a/stage", "/sim/work/a/b/stage", "/sim/work/stage", "/sim/work/../stage", "/sim/work/./stage", "/sim/work/la/stage", f"/sim/work/packet-loop-{'A' * 32}/stage", f"/sim/work/packet-loop-{'0' * 31}/stage", f"/sim/work//packet-loop-{'0' * 32}/stage", f"/sim/work\\packet-loop-{'0' * 32}\\stage", "/a/stage", "stage", ""))):
        for path in (right, *wrong):
            for base in ("published", "idle"):
                E = told(base, platform, True)
                for note in E["trace"]:
                    if (note.get("reply") or {}).get("path") == right:
                        note["reply"]["path"] = path
                need(runner.judge(E) == (E["outcome"] if path == right else "unconfirmed"), f"{platform} {base}: stage ở {path!r}: {runner.judge(E)}")
    win_right = rf"C:\work\packet-loop-{'0' * 32}\stage"
    for stage_in, path, want in ((r"C:\work", win_right, "published"), (r"C:\work", rf"C:\work\\packet-loop-{'0' * 32}\stage", "unconfirmed"), (r"C:\work", rf"C:\work/packet-loop-{'0' * 32}/stage", "unconfirmed"), (r"C:\work", rf"C:\work\packet-loop-{'0' * 32}/stage", "unconfirmed"), ("C:", rf"C:packet-loop-{'0' * 32}\stage", "unconfirmed"), (r"C:\work", rf"D:\work\packet-loop-{'0' * 32}\stage", "unconfirmed")):
        E = dict(told("published", "windows", True), stage_in=stage_in)
        for note in E["trace"]:
            if (note.get("reply") or {}).get("path") == STAGE["windows"]:
                note["reply"]["path"] = path
        need(runner.judge(E) == want, f"windows {stage_in}: stage ở {path!r}: {runner.judge(E)}")
@case("tc-cau-ngoai-so")
def _():
    for what, E, want in every():
        published, ref, other_p, f0_at, win = want == "published", oid("0A", E["os"]), "posix" if E["os"] == "windows" else "windows", E["trace"][finish_idx(E["trace"])]["at"], E["os"] == "windows"
        rows = [("os", other_p, False), ("os", "la", False), ("os", None, False), *(("cells", dict(E["cells"], **{role: count}), role == "wrapper" or role == "namespace" and win) for role in E["cells"] for count in (3, 5)), ("cells", dict(E["cells"], wrapper=True), False), ("cells", dict(E["cells"], wrapper=0), False), ("cells", {k: v for k, v in E["cells"].items() if k != "wrapper"}, False), ("cells", dict(E["cells"], la=1), False), ("cells", None, False), ("cutoff", None, False), ("cutoff", float("inf"), False), ("sealed", {}, not E["sealed"]), ("sealed", [], False), ("sealed", None, False), ("sealed", dict(id=ref), False), ("sealed", dict(E["sealed"], sha256="0" * 64), False), ("expected", "0" * 64, not published and not any(n["event"] in ("handoff", "adopt") for n in E["trace"])), ("expected", None, want == "idle"), ("expected", "E" * 64, want == "idle"), ("names", NAMES[:1] * 2, False), ("names", NAMES[::-1], published), ("names", "la", False), ("dir_id", oid("0D", E["os"]), not E["sealed"]), ("dir_id", "0D", False), ("dir_id", oid("0D", other_p), False), ("dir_id", None, False), ("dir_id", "la", False), ("hex", "00", not published), ("hex", None, not published), ("exit_at", E["cutoff"] + 0.01, False), ("exit_at", E["cutoff"], False), ("exit_at", f0_at, True), ("exit_at", math.nextafter(f0_at, 1e9), False), ("exit_at", True, False), ("exit_at", float("-inf"), False), ("deadline", E["cutoff"] - 0.01, False), ("deadline", float("inf"), False), ("deadline", E["cutoff"], True), ("exit_at", KeyError, False), ("deadline", KeyError, False), ("outcome", "la", True), ("late", None, False), ("late", KeyError, False), ("late", dict(keeper=""), False), ("late", dict(keeper=[1]), False), ("late", dict(publisher=[dict(op="install", about=None, reply=dict(installed=True, seq=1))]), False), ("late", dict(publisher=[dict(installed=True)]), False), ("signs", {"exit": 0}, True), ("signs", None, False), ("signs", KeyError, False), ("signs", True, False), ("signs", {"x": "la"}, False), ("held", ["publisher.ack"], True), ("held", None, False), ("held", KeyError, False), ("held", True, False), ("held", [1], False), ("wrapper", "la", True), ("exit_code", 1, True), ("exit_code", -9, True), *(("exit_code", v, False) for v in (None, KeyError, True, False, "0", 0.0, 1.5)), ("names", [*NAMES, NAMES[0]], False), ("names", [NAMES[0], 1], False), ("names", [NAMES[0], ""], False), ("stage_in", "/noi/khac", "stage=False" in what), ("stage_in", None, False), ("stage_in", "", False), ("stage_in", 1, False), ("stage_in", KeyError, False)]
        rows += [("roots", {k: v + 100 for k, v in E["roots"].items()}, True), ("roots", {k: 55 for k in E["roots"]}, True), ("roots", KeyError, False), ("roots", None, False), ("roots", [], False), ("roots", {**E["roots"], "la": 99}, False), *(("roots", {k: v for k, v in E["roots"].items() if k != r_}, False) for r_ in E["holders"]), *(("roots", {**E["roots"], "keeper": bad_p}, False) for bad_p in (0, -1, True, 1.0, "12", None)), ("roots", {**E["roots"], "keeper": 1 << 32}, not win)]
        rows += [("holders", [*E["holders"], "la"], False), ("holders", [*E["holders"], E["holders"][0]], False), ("holders", dict.fromkeys(E["holders"]), False)] + [("holders", [who for who in E["holders"] if who != role], False) for role in E["holders"]] + [("receivers", dict(E["receivers"], **{role: 99}), False) for role in PIDS] + [("receivers", {who: pid for who, pid in PIDS.items() if who != role}, False) for role in PIDS] + [("receivers", {k: float(v) for k, v in E["receivers"].items()}, False), ("receivers", [], False)]
        for field, value, same in rows:
            if not (field in E and E[field] == value and type(E[field]) is type(value)):
                got = runner.judge({name: kept for name, kept in E.items() if name != field} if value is KeyError else dict(E, holders=value, roots={k: E["roots"].get(k, 99) for k in value}) if field == "holders" and isinstance(value, list) else dict(E, **{field: value}))
                need(got == (want if same else "unconfirmed"), f"{what}: {field} = {value!r}: {got}, cần {want if same else 'unconfirmed'}")
    for platform, bad_pid, want in (("posix", True, "unconfirmed"), ("windows", True, "unconfirmed"), ("windows", 12 + (1 << 32), "unconfirmed"), ("posix", 12 + (1 << 32), "published")):
        E = told("published", platform, False)
        E = dict(E, receivers=dict(E["receivers"], keeper=bad_pid), trace=[dict(n, reply=dict(n["reply"], pid=1 if bad_pid is True else bad_pid)) if n.get("role") == "keeper" and n.get("reply") and "pid" in n["reply"] else n for n in E["trace"]])
        need(runner.judge(E) == want, f"{platform}: receivers keeper={bad_pid!r}: {runner.judge(E)}")
    for code, platform in (("N01", "windows"), ("N02", "posix")):
        Em = told("published", platform)
        mid = {k: v for k, v in dict(Em, trace=Em["trace"][:max(i for i, n in enumerate(Em["trace"]) if n["event"] == "held") + 1]).items() if k not in ("deadline", "exit_at", "exit_code", "held", "signs")}
        need(runner.judge(mid, final=False) == "published" and runner.judge(mid, final=True) == "unconfirmed" and all(runner.judge(dict(mid, **{ek: bv}), final=False) == "unconfirmed" for ek, bv in (("deadline", None), ("deadline", True), ("exit_at", None), ("exit_at", True), ("exit_code", None), ("exit_code", True), ("exit_code", 1.5), ("held", True), ("signs", True))), f"{code} mid-run vs final khóa")
    return "N01(windows), N02(posix): DK-11, DK-65, roots, held, signs"
def strange():
    """Closes whose names or answers are of another kind and still count right."""
    for refs, closed in ((dict(store=1, region=1, stdout=1), [True] * 3), (["store", "region", "stdout"], {True: 1, 2: 1, 3: 1})):
        E = told("idle")
        E["trace"][-1].update(refs=refs, closed=closed)
        yield E
    E = told("idle")
    of(E, "close", "keeper")["reply"].update(refs=[], closed="")
    yield E
@case("tc-cau-sai-dang")
def _():
    for E in ({}, dict(trace=None), dict(told("idle"), trace=[None]), dict(told("idle"), holders=None), dict(told("published"), hex="zz"), *strange(), dict(told("published"), receivers=None)):
        need(tried(runner.judge, E) == "unconfirmed", f"chứng cứ sai dạng: {tried(runner.judge, E)!r}")
def window(E, at):
    """The end of the window of one record, written out from the specification: C, C-1, C-3, C-0.25, or None where the record carries none of its own."""
    entry, C, recovered = E["trace"][at], E["cutoff"], E["outcome"] == "recovered"
    event, role, reply = entry["event"], entry.get("role"), entry.get("reply") or {}
    first = next((index for index, note in enumerate(E["trace"]) if note["event"] == "stopped"), 0)
    last = next((index for index, note in enumerate(E["trace"]) if note["event"] == "recovery"), -1)
    if recovered and first <= at <= last:
        return C - 0.25
    if event == "release" or event == "permit" or event == "seal" and E["sealed"]:
        return C - 3
    if event in ("give", "adopt"):  # An answer that is on record was in time, whatever became of the run.
        return C - 3 if reply else None
    if event in ("install", "held") or (event, role) == ("read", "verifier"):
        return C - 1 if reply else None
    return None if event in ("enter", "claim", "abandon", "stage", "seal-stage", "seal", "handoff") else C
@case("tc-cau-cua")
def _():
    for what, E, want in every():
        for at, entry in enumerate(E["trace"]):
            end = window(E, at)
            for value, right in (((end, "unconfirmed"), (math.nextafter(end, 0), want), (end - 0.0001, want), (end + 0.0001, "unconfirmed")) if end else ((E["cutoff"] + 5, want),)):
                changed = dict(E, trace=[dict(note, at=value) if index == at else note for index, note in enumerate(E["trace"])])
                need(runner.judge(changed) == right, f"{what}: {of_note(entry)} ở {at}, nhận lúc {value}: {runner.judge(changed)}, cần {right}")
    E = told("het-cua")
    first = next(index for index, note in enumerate(E["trace"]) if note["event"] == "stopped")
    for value, right in ((E["cutoff"] - 3.0001, "unconfirmed"), (E["cutoff"] - 3, "recovered")):
        need(runner.judge(dict(E, trace=[dict(note, at=value) if index == first else note for index, note in enumerate(E["trace"])])) == right, f"đủ hai xác nhận, không permit, dừng lúc {value}: cần {right}")
    for platform, path, stage in itertools.product(("posix", "windows"), ("published", "recovered", "idle"), (False, True)):
        F = told(path, platform, stage)
        for idx in {finish_idx(F["trace"]), next(i for i, n in enumerate(F["trace"]) if (n["event"], n.get("role")) == ("stopped", F["wrapper"])), len(F["trace"]) - 1}:
            need(runner.judge(dict(F, trace=[dict(n, at=F["exit_at"] - 0.0001) if i == idx else n for i, n in enumerate(F["trace"])])) == "unconfirmed", f"{platform} {path} stage={stage}: bản ghi finish ở {idx} trước exit_at vẫn khỏe")
        need(path != "recovered" or runner.judge(dict(F, exit_at=F["trace"][next(i for i, n in enumerate(F["trace"]) if n["event"] == "stopped")]["at"] - 0.01)) == "recovered", f"{platform}: phục hồi sau khi wrapper thoát phải vẫn khỏe")
@case("tc-cau-giua-chung")
def _():
    """`final=False`: the confirmation and the recovery as the lifecycle asks them, each with exactly the records there are at that moment."""
    for path, last in (("published", "held"), *((path, "absent") for path in TOLD if path not in ("idle", "published"))):
        E = told(path)
        upto = max(index for index, note in enumerate(E["trace"]) if note["event"] == last) + 1
        for count in range(len(E["trace"]) + 1):
            got = runner.judge(dict(E, trace=E["trace"][:count]), final=False)
            need(got == (E["outcome"] if count == upto else "unconfirmed"), f"{path}, {count} bản ghi đầu: {got}")
    need(runner.judge(told("idle"), final=False) == "unconfirmed", "idle giữa chừng")
@case("tc-dong-ten")
def _():
    with patched(runner, "shut", lambda handle: handle != 3):
        state = dict(role="keeper", kept=1, dir=2, stage=3, pin=3, members={"a": 4})
        reply = runner.perform(state, dict(op="close"))
        need(reply == dict(refs=["kept", "dir", "stage", "member:a"], object="none", made=None, closed=[True, True, False, True]) and runner.perform(state, dict(op="close")) == dict(refs=[], object="none", made=None, closed=[]), f"{reply}; {state}")
    with patched(runner, "WINDOWS", True), patched(runner, "identity", lambda _: CHA), patched(runner, "created", lambda *_: 9), patched(runner, "labelled", lambda *_: True):
        cycle = runner.Lifecycle("/sim/d", held=1, holds={"a": -1})
    need(("marks", 9) in cycle.owned, f"marks không có trong owned: {cycle.owned}")
@case("tc-cha-provisioner")
def _():
    class Reached(Exception): pass
    seen, sim = [], type("S", (FakeOs,), dict(open=lambda s, p, f, dir_fd=None: 3 if dir_fd == 2 else 2, listdir=lambda s, h: [f"packet-loop-{'0' * 32}"], close=lambda s, h: None))({}, None)
    def created(path, *_, parent_id=None):
        seen.append(parent_id)
        raise Reached
    with patched(runner, "WINDOWS", False), patched(runner, "os", sim), patched(runner, "identity", lambda h: {2: "R2", 3: "P3"}[h]), patched(runner, "created", created), patched(runner, "ctypes", type("Ct", (), dict(CDLL=lambda *_, **__: None))):
        need(isinstance(tried(runner.namespace, dict(stage="/sim/stage", uid=1), dict(op="stage", dir_id=CHA, region="/sim/work", region_id="R2", parent="P3")), Reached) and seen == [CHA], f"provisioner tạo stage không so cha: {seen}")
@case("tc-cha-sai-luc-tao")
def _():
    wrong = "OSError: the parent is not the object its creator holds"
    with tempfile.TemporaryDirectory() as root, contextlib.nullcontext() if runner.WINDOWS else patched(runner.os, "geteuid", lambda: runner.os.stat(root).st_uid):  # The identity that owns this directory, whoever runs the test.
        root = Path(root).resolve()
        held = runner.opened(root, 0x80, 7) if runner.WINDOWS else runner.os.open(root, runner.os.O_RDONLY)
        right = runner.identity(held)
        runner.shut(held)
        said = refusal(runner.created, root / "a", parent_id="00")
        need(said == wrong and not (root / "a").exists(), f"cha sai vẫn tạo: {said}")
        runner.shut(runner.created(root / "a", parent_id=right))
        need((root / "a").is_dir(), "cha đúng mà không tạo")
def steps(ids, fail=()):
    """The Windows calls on named objects, in the order they are made: opening gives 2, 3, ... with these IDs, and `fail` names the calls the OS refuses."""
    log, given = [], itertools.count(2)
    opened = lambda path, access, share, mode=3, flags=0: (log.append(("tạo" if mode == 1 else "mở", Path(path).name, share)), (_ for _ in ()).throw(OSError(f"không {log[-1][0]} được")) if log[-1][:2] in fail else next(given))[1]
    identity = lambda handle: (log.append(("đọc", handle)), (_ for _ in ()).throw(OSError("không đọc được định danh")) if log[-1] in fail else ids[handle])[1]
    close, ok = (lambda _, handle: (log.append(("đóng", handle)), log[-1] not in fail)[1]), (lambda r: r or (_ for _ in ()).throw(OSError("hệ điều hành từ chối")))
    fake = dict(WINDOWS=True, K=type("K", (), dict(CloseHandle=close, OpenProcess=lambda *_: next(given), DuplicateHandle=lambda *_: 1, GetCurrentProcess=lambda _: 0))(), opened=opened, identity=identity, ok=ok, plain=lambda _: True, dispose=lambda handle: log.append(("huỷ", handle)))
    stack = contextlib.ExitStack()
    runner.K = getattr(runner, "K", None)
    for name, value in fake.items():
        stack.enter_context(patched(runner, name, value))
    return log, stack
@case("tc-cha-cua-rieng")
def _():
    """POSIX: a directory is made only below a parent that this principal alone may write, and only a plain directory is handed on."""
    class Sim(FakeOs):
        owner, mode, made = 0, 0o40755, False
        def fstat(self, handle):
            return type("St", (), dict(st_uid=self.owner, st_mode=self.mode))
        def open(self, *_, **__):
            return 5
        def mkdir(self, *_, **__):
            self.made = True
        close = lambda self, handle: None
    alone = "exclusive creation cannot be shown: the held parent is not this principal's alone to write"
    for what, change, kind, said, made in (("của riêng", {}, True, "5", True), ("chủ khác", dict(owner=7), True, alone, False), ("nhóm ghi được", dict(mode=0o40775), True, alone, False), ("ai cũng ghi được", dict(mode=0o40757), True, alone, False), ("cái vừa tạo không phải thư mục thường", {}, False, "the directory was not created as a plain directory", True)):
        sim = Sim({}, None)
        vars(sim).update(change)
        with patched(runner, "WINDOWS", False), patched(runner, "os", sim), patched(runner, "plain", lambda _: kind):
            got = tried(runner.created, "/sim/a/b")
        need((str(got), sim.made) == (said, made), f"{what}: {got}, {'đã' if sim.made else 'chưa'} tạo")
@case("tc-cha-giu-luc-tao")
def _():
    """Windows: the parent is opened against rename and delete, proven, and let go only once the new directory exists; whatever fails on the way leaves no directory issued."""
    right = [("mở", "run", 3), ("đọc", 2), ("tạo", "a", 7), ("đóng", 2)]
    for what, ids, fail, want, said in (("đúng cha", {2: "S1"}, (), right, 3), ("cha khác", {2: "S2"}, (), [right[0], right[1], ("đóng", 2)], "the parent is not the object its creator holds"), ("không mở được cha", {}, [("mở", "run")], right[:1], "không mở được"),
                                        ("không đọc được cha", {}, [("đọc", 2)], right[:2], "không đọc được định danh"), ("không tạo được", {2: "S1"}, [("tạo", "a")], right, "không tạo được"), ("không nhả được cha", {2: "S1"}, [("đóng", 2)], right, "hệ điều hành từ chối")):
        log, stack = steps(ids, fail)
        with stack:
            got = tried(runner.created, "/sim/run/a", parent_id="S1")
        need((log[:len(want)], str(got)) == (want, str(said)), f"{what}: {got}; các bước {log}")
@case("tc-nha-doi-tuong-khac")
def _():
    """The stage name opened again at release: still the object the custodian made, or another one. The peer names the new one either way."""
    begun, other = [("đọc", 1), ("mở", "stage", 3), ("đọc", 2)], "the stage name no longer holds the object the custodian made"
    for what, there, fail, want, said in (("đúng đối tượng", "S1", (), [*begun, ("đóng", 1), ("đọc", 2), ("đọc", 2), ("huỷ", 2)], dict(custody="gone", identity="S1", inventory=None)), ("đối tượng khác", "S2", (), [*begun, ("đóng", 2)], other), ("không mở được", "S1", [("mở", "stage")], begun[:2], "không mở được"),
                                          ("không đọc được", "S1", [("đọc", 2)], [*begun, ("đóng", 2)], "không đọc được định danh"), ("không nhả được handle cũ", "S1", [("đóng", 1)], [*begun, ("đóng", 1), ("đóng", 2)], "hệ điều hành từ chối")):
        log, stack = steps({1: "S1", 2: there}, fail)
        with stack, patched(runner, "inventory", lambda *_: []):
            state = dict(role="keeper", root="/sim/stage", stage=1)
            reply = tried(runner.perform, state, dict(op="release", identity=there, path="/sim/stage"))
        need((log, str(reply)) == (want, str(said)), f"{what}: {reply}; các bước {log}")
        need(isinstance(said, dict) or state["stage"] == 1, f"{what}: keeper đã bỏ handle đang giữ")
@case("tc-dong-tam")
def _():
    """A reference that is on no list, held only for one step: when the OS does not close it the step fails."""
    stage = f"/sim/work/packet-loop-{'0' * 32}/stage"
    rows = {"cha của stage": (dict(role="keeper"), dict(op="stage", region="/sim/work", region_id="S2", path=stage, parent="S3"), {2: "S2", 3: "S3", 4: "S4"}, ("đóng", 3)), "tệp vừa đọc": (dict(role="verifier"), dict(op="read", path="/sim/x"), {2: "S2"}, ("đóng", 2)), "tệp observer vừa đọc": (dict(role="observer"), dict(op="read", path="/sim/x", whole=True), {2: "S2"}, ("đóng", 2)),
            "tiến trình nhận bản sao": (dict(role="keeper", kept=9), dict(op="give", pid=5), {}, ("đóng", 2)), "thành viên stage": (dict(role="keeper", root="/sim/stage", stage=1, pin=1, members={"m": 8}, sealed=None), dict(op="release", identity="S1"), {1: "S1", 8: "S8", 2: "S8"}, ("đóng", 8))}
    for what, (state, request, ids, last) in rows.items():
        for fail in ((), (last,)):
            log, stack = steps(ids, fail)
            with stack, patched(runner, "content", lambda _: b"x"), patched(runner, "inventory", lambda *_: []), patched(runner, "accounted", lambda *_: None):
                got = tried(runner.perform, json.loads(json.dumps(state)), dict(request))
            need(last in log and (str(got) == "hệ điều hành từ chối" if fail else isinstance(got, dict)), f"{what}, đóng {'thất bại' if fail else 'được'}: {got}; các bước {log}")
    log_r, stack_r = steps({2: "S2"})
    with stack_r, patched(runner, "content", lambda _: (_ for _ in ()).throw(OSError("đọc hỏng"))):
        got_r = tried(runner.perform, dict(role="verifier"), dict(op="read", path="/sim/x"))
    need(isinstance(got_r, OSError) and ("đóng", 2) in log_r, f"đọc lỗi giữa chừng rò handle: {log_r}")
    log_g, stack_g = steps({})
    with stack_g:
        runner.K.DuplicateHandle = lambda *_: 0
        got_g = tried(runner.perform, dict(role="keeper", kept=9), dict(op="give", pid=5))
    need(isinstance(got_g, OSError) and ("đóng", 2) in log_g, f"give lỗi giữa chừng rò target: {log_g}")
    for fn_p in (lambda: runner.proven(2, "S1", "owned"), lambda: runner.proven(1, "S1", "borrowed", False), lambda: runner.folder({}, dict(dir="/sim/d", dir_id="S1")), lambda: runner.created("/sim/d")):
        log_i, stk_i = steps({1: "S1", 2: "S2"}, [("đọc", 2), ("đọc", 1)])
        with stk_i, patched(runner, "plain", lambda h: (_ for _ in ()).throw(OSError("plain lỗi"))):
            got_i = tried(fn_p)
        need(isinstance(got_i, OSError) and (("đóng", 2) in log_i) is (("đọc", 1) not in log_i), f"rò/đóng nhầm handle tạm: {log_i}")
    for sh_ok, ct_real in ((True, runner.ctypes), (False, runner.ctypes)):
        closed_d = []
        with patched(runner, "WINDOWS", True), patched(runner, "K", type("K", (), dict(SetFileInformationByHandle=lambda *_: 0, CloseHandle=lambda _, h: (closed_d.append(h), sh_ok)[1]))()), patched(runner, "ctypes", type("Ct", (), dict(WinError=staticmethod(lambda *_: OSError("disp lỗi")), get_last_error=staticmethod(lambda: 5), __getattr__=lambda s, n: getattr(ct_real, n)))()):
            ed = tried(runner.dispose, 42)
        need(isinstance(ed, OSError) and closed_d == [42] and ("close failed" in str(ed)) is (not sh_ok), f"dispose 2 phép lỗi sh={sh_ok}: {ed!r}, {closed_d}")
        for tag, call_f in (("opened_as", lambda: runner.opened_as("/s", 1, 3, "S1", "w")), ("proven", lambda: runner.proven(42, "S1", "w")), ("folder", lambda: runner.folder({}, dict(dir="/s", dir_id="S1"))), ("created", lambda: runner.created("/s")), ("read", lambda: runner.perform(dict(role="verifier"), dict(op="read", path="/s"))), ("hold", lambda: runner.hold((42, dict(holds={"p": 1}, marks="/m", seq=1)), "p")), ("release_pin", lambda: runner.release_pin(dict(root="/s", stage=99)))):
            cl_s = []
            with patched(runner, "WINDOWS", True), patched(runner, "opened", lambda *a: 43 if cl_s or tag == "hold" else 42), patched(runner, "identity", lambda h: "S1" if tag == "release_pin" else (_ for _ in ()).throw(OSError("initial"))), patched(runner, "plain", lambda h: (_ for _ in ()).throw(OSError("initial"))), patched(runner, "emit", lambda *_: (_ for _ in ()).throw(OSError("initial"))), patched(runner, "shut", lambda h: (_ for _ in ()).throw(OSError("initial")) if h == 99 else (cl_s.append(h), sh_ok)[1]), patched(runner, "ok", lambda r: r or (_ for _ in ()).throw(OSError("shut=False"))):
                es = tried(call_f)
            need(isinstance(es, OSError) and "initial" in str(es) and ("close failed" in str(es)) is (not sh_ok) and (42 in cl_s), f"{tag} sh={sh_ok}: {es!r}, {cl_s}")
    cl_nat, (p_real, w_real) = [], os_real.pipe()
    os_real.close(w_real)
    os_real.close(p_real)
    sim_n = type("N", (FakeOs,), dict(open=lambda s, p, f, dir_fd=None: p_real if dir_fd is None else 77, fstat=lambda s, h: type("St", (), dict(st_uid=0, st_mode=0o40755))(), geteuid=lambda s: 0, mkdir=lambda s, *a, **k: None, close=lambda s, h: cl_nat.append(h) if h == 77 else os_real.close(h)))({}, None)
    with patched(runner, "WINDOWS", False), patched(runner, "os", sim_n):
        en = tried(runner.created, "/sim/d/sub")
    need(isinstance(en, OSError) and en.errno == errno.EBADF and cl_nat == [77], f"native os.close lỗi trên parent: {en!r}, {cl_nat}")
@case("tc-tao-stage")
def _():
    """The keeper's stage: made only between two parents that are the granted objects, opened against rename, let go of whatever happens; what is refused is refused before anything is made."""
    grant, where = dict(op="stage", region="/sim/work", region_id="S2", parent="S3"), "/sim/work/packet-loop-" + "0" * 32
    right, refused = [("mở", "work", 3), ("mở", Path(where).name, 3), ("đọc", 2), ("đọc", 3), ("tạo", "stage", 7), ("đóng", 2), ("đóng", 3), ("đọc", 4)], "stage parent is not a run directory of the granted region"
    for what, change, ids, flat, fail, said, made in (("đúng", {}, {}, (), (), None, True), ("vùng khác", {}, {2: "KHAC"}, (), (), refused, False), ("thư mục run khác", {}, {3: "KHAC"}, (), (), refused, False), ("hai cha đổi chỗ", {}, {2: "S3", 3: "S2"}, (), (), refused, False), ("thư mục run là một liên kết", {}, {}, (3,), (), refused, False),
                                                      ("tên run lạ", dict(path="/sim/work/la/stage"), {}, (), (), refused, False), ("không mở được thư mục run", {}, {}, (), (("mở", Path(where).name),), "không mở được", False), ("cha thứ nhất không đóng được", {}, {}, (), (("đóng", 2),), "hệ điều hành từ chối", True), ("cha thứ hai không đóng được", {}, {}, (), (("đóng", 3),), "hệ điều hành từ chối", True)):
        log, stack = steps({2: "S2", 3: "S3", 4: "S4", **ids}, fail)
        with stack, patched(runner, "plain", lambda handle: handle not in flat):
            got = tried(runner.perform, dict(role="keeper"), dict(dict(grant, path=where + "/stage"), **change))
        need((isinstance(got, dict) and (Path(got["path"]), got["identity"]) == (Path(where, "stage"), "S4") and log == right) if said is None else str(got) == said, f"{what}: {got}; các bước {log}")
        need((("tạo", "stage", 7) in log) is made and ("đóng", 2) in log and (("đóng", 3) in log or fail == (("mở", Path(where).name),)), f"{what}: các bước {log}")
@case("tc-go-stage")
def _():
    """What a custodian removes: exactly what it sealed, or the ledger a failed writer left, or nothing at all; and each member only while its name still is the object that was held. A refusal disposes of nothing."""
    rows, other = [["m", "S8", "h"]], [["la", "S9", "h"]]
    kept = "stage members are not what the writer recorded; everything is retained untouched"
    for op, sealed, ledger, found, want in (("release", rows, None, rows, "gone"), ("release", rows, None, other, None), ("release", rows, other, other, None), ("release", None, rows, rows, "gone"), ("release", None, rows, other, None), ("release", None, None, rows, None), ("release", None, None, [], "gone"), ("release", rows, None, [], None),
                                            ("seal-stage", None, rows, rows, "sealed"), ("seal-stage", None, rows, other, None), ("seal-stage", None, None, [], None), ("seal-stage", rows, other, rows, None)):
        state, request = dict(sealed=runner.digest(sealed)) if sealed is not None else {}, dict(op=op, ledger=None if ledger is None else runner.digest(ledger))
        with patched(runner, "identity", lambda _: "S1"):
            got = runner.accounted(state, request, found, 1)
        need((got is None if want == "gone" else (got or {}).get("custody") == "sealed" if want else (got or {}).get("error") == kept), f"{op}, đã niêm {sealed}, sổ người ghi {ledger}, thấy {found}: {got}")
    for what, there, seen, gone in (("đúng thành viên", "S8", rows, True), ("thành viên đã bị thay", "KHAC", rows, False), ("danh mục khác", "S8", other, False)):
        log, stack = steps({1: "S1", 8: "S8", 2: there})
        with stack, patched(runner, "inventory", lambda *_: seen):
            got = tried(runner.perform, dict(role="keeper", root="/sim/stage", stage=1, members={"m": 8}, pin=1, sealed=runner.digest(rows)), dict(op="release", identity="S1"))
        need([step for step in log if step[0] == "huỷ"] == ([("huỷ", 2), ("huỷ", 1)] if gone else []) and (there != "KHAC" or ("đóng", 2) in log) and (isinstance(got, dict) and got.get("custody") == "gone") is gone, f"{what}: {got}; các bước {log}")
@case("tc-provisioner")
def _():
    """The WSL2 custodian on simulated mounts: the stage it names is the one it holds, it is sealed only once its filesystem shows read-only, and it is gone only when the OS let go of the mount."""
    class Sim(FakeOs):
        ST_RDONLY = 1
        def __init__(self, readonly, entries=None, fail_close=()):
            self.log, self.readonly, self.entries, self.fail_close = [], readonly, [f"packet-loop-{'0' * 32}"] if entries is None else entries, set(fail_close)
        open = lambda self, path, flags, dir_fd=None: 3 if dir_fd == 2 else 2 if path == "/sim/work" else 5
        stat = fstat = lambda self, *_, **__: type("St", (), dict(st_uid=0, st_mode=0o40755, st_dev=1, st_ino=1))()
        listdir, rmdir, fstatvfs = (lambda self, h: list(self.entries) if h == 2 else []), (lambda self, p: self.log.append(("gỡ", str(p)))), (lambda self, h: type("V", (), dict(f_flag=self.readonly))())
        def close(self, handle):
            self.log.append(("đóng", handle))
            if handle in self.fail_close:
                raise OSError("không đóng được")
    ledger, refused = runner.digest([]), "stage parent is not a run directory of the granted region"
    for what, op, state, held, readonly, codes, want, steps_wanted in (
            ("tạo", "stage", {}, "S5", 0, {}, dict(path="/sim/stage", identity="S5"), [("đóng", 3), ("đóng", 2), ("đóng", 7)]), ("mount lỗi", "stage", {}, "S5", 0, dict(mount=1), "mount /sim/stage", [("đóng", 3), ("đóng", 2), ("gỡ", "/sim/stage"), ("đóng", 7)]), ("niêm", "seal-stage", dict(held=5), "S5", 1, {}, dict(custody="sealed", identity="S5", members=0, inventory=ledger), []), ("niêm mà còn ghi được", "seal-stage", dict(held=5), "S5", 0, {}, dict(error="the stage filesystem did not turn read-only"), []),
            ("niêm đối tượng khác", "seal-stage", dict(held=5), "KHAC", 1, {}, "stage is not the issued object", []), ("gỡ", "release", dict(held=5, sealed=ledger), "S5", 1, {}, dict(custody="gone", identity="S5", inventory=ledger), [("đóng", 5), ("gỡ", "/sim/stage")]),
            ("gỡ đối tượng khác", "release", dict(held=5, sealed=ledger), "KHAC", 1, {}, "stage is not the issued object", []), ("gỡ mà còn bận", "release", dict(held=5, sealed=ledger), "S5", 1, dict(umount2=1), "stage is still in use", [("đóng", 5)])):
        sim, libc = Sim(readonly), type("L", (), {name: (lambda self, *_, code=codes.get(name, 0): code) for name in ("mount", "umount2")})()
        fake = dict(os=sim, WINDOWS=False, identity=lambda handle, h=held: {2: "R2", 3: "P3", 5: h}[handle], created=lambda path, parent_id=None: 7, inventory=lambda *_: [], ctypes=type("Ct", (), dict(CDLL=lambda *_, **__: libc, get_errno=lambda: 16)))
        with contextlib.ExitStack() as stack:
            [stack.enter_context(patched(runner, name, value)) for name, value in fake.items()]
            got = tried(runner.namespace, dict(state, stage="/sim/stage", uid=1000), dict(op=op, identity="S5", dir_id="D", ledger=ledger, region="/sim/work", region_id="R2", parent="P3"))
        need(((got if isinstance(got, dict) else getattr(got, "strerror", None) or str(got)), sim.log) == (want, steps_wanted), f"{what}: {got!r}; các bước {sim.log}")
    sim_rel = Sim(1, fail_close=(10,))
    with patched(runner, "os", sim_rel), patched(runner, "WINDOWS", False), patched(runner, "identity", lambda h: "S5"), patched(runner, "inventory", lambda *_: []), patched(runner, "ctypes", type("Ct", (), dict(CDLL=lambda *_, **__: type("L", (), dict(umount2=lambda *_: 0))()))):
        got_rel = tried(runner.namespace, dict(held=5, members={"a": 10, "b": 11}, sealed=ledger, stage="/sim/stage"), dict(op="release", identity="S5"))
    need(isinstance(got_rel, OSError) and sim_rel.log == [("đóng", 10), ("đóng", 11), ("đóng", 5)], f"release đóng lỗi giữa chừng: {got_rel!r}, {sim_rel.log}")
    for what, entries, ids, flat, fail_close, want_err, want_log in (("vùng không thường", None, {}, (2,), (), refused, [("đóng", 2)]), ("vùng sai định danh", None, {2: "KHAC"}, (), (), refused, [("đóng", 2)]), ("không có thư mục run", [], {}, (), (), refused, [("đóng", 2)]), ("tên hex hoa", [f"packet-loop-{'A' * 32}"], {}, (), (), refused, [("đóng", 2)]), ("hai thư mục run", [f"packet-loop-{'0' * 32}", f"packet-loop-{'1' * 32}"], {}, (), (), refused, [("đóng", 2)]), ("thư mục run không thường", None, {}, (3,), (), refused, [("đóng", 3), ("đóng", 2)]), ("thư mục run sai định danh", None, {3: "KHAC"}, (), (), refused, [("đóng", 3), ("đóng", 2)]), ("không đóng được run_dir", None, {}, (), (3,), "không đóng được", [("đóng", 3), ("đóng", 2)]), ("không đóng được region", None, {}, (), (2,), "không đóng được", [("đóng", 3), ("đóng", 2)])):
        sim, made = Sim(0, entries, fail_close), []
        with contextlib.ExitStack() as stack:
            [stack.enter_context(patched(runner, name, value)) for name, value in dict(os=sim, WINDOWS=False, plain=lambda h, fl=flat: h not in fl, identity=lambda h, d={2: "R2", 3: "P3", **ids}: d[h], created=lambda *a, **kw: made.append(1) or 7, ctypes=type("Ct", (), dict(CDLL=lambda *_, **__: None))).items()]
            got = tried(runner.namespace, dict(stage="/sim/stage", uid=1000), dict(op="stage", dir_id="D", region="/sim/work", region_id="R2", parent="P3"))
        need(not made and str(got) == want_err and sim.log == want_log, f"{what}: {got!r}, tạo={made}, log={sim.log}")
    for rights, ok_enter in (([True, True, True], True), ([False, True, True], False), ("fork_err", False)):
        closed_ns = []
        ns_os = type("E", (FakeOs,), dict(unshare=lambda s, f: None, open=lambda s, p, f: 9, pipe2=lambda s, f: (10, 11), fork=(lambda s: (_ for _ in ()).throw(OSError("fork"))) if rights == "fork_err" else (lambda s: 42), read=lambda s, fd, n: json.dumps(rights).encode(), readlink=lambda s, n, dir_fd=None: f"{n}:[1]", close=lambda s, h: closed_ns.append(h)))({}, None)
        with patched(runner, "WINDOWS", False), patched(runner, "os", ns_os), patched(runner, "ctypes", type("Ct", (), dict(CDLL=lambda *_, **__: type("L", (), dict(mount=lambda *_: 0))()))), patched(runner.threading, "Thread", lambda *_, **__: type("T", (), dict(start=lambda s: None))()):
            got_e = tried(runner.namespace, {}, dict(op="enter", checkout="/c", region="/r", uid=1000, stage="/s", argv=["a"], env={}, stdout=1, guard=[]))
        need(isinstance(got_e, dict) is ok_enter and {9, 10, 11} <= set(closed_ns), f"enter ok={ok_enter}: {got_e!r}, đóng {closed_ns}")
    if not runner.WINDOWS:
        class Reached(Exception): pass
        id_of = lambda p: (fd := os_real.open(p, os_real.O_RDONLY | os_real.O_DIRECTORY), runner.identity(fd), os_real.close(fd))[1]
        with tempfile.TemporaryDirectory() as tmp, patched(runner, "created", lambda *a, **kw: (_ for _ in ()).throw(Reached())), patched(runner, "ctypes", type("Ct", (), dict(CDLL=lambda *_, **__: None))):
            work, outside, run_p = Path(tmp) / "work", Path(tmp) / "outside", Path(tmp) / "work" / f"packet-loop-{'0' * 32}"
            work.mkdir(), outside.mkdir(), run_p.mkdir(), (work / ".gitconfig").write_text("")
            call = lambda parent, reg=work, rid=id_of(work): tried(runner.namespace, dict(stage=str(Path(tmp) / "stage"), uid=1000), dict(op="stage", dir_id="D", region=str(reg), region_id=rid, parent=parent))
            oid_out, pid_run = id_of(outside), id_of(run_p)
            need(isinstance(call(pid_run), Reached) and isinstance(call(oid_out), OSError) and ((wl := Path(tmp) / "wl").symlink_to(work), isinstance(call(pid_run, wl), OSError))[1] and (run_p.rmdir(), run_p.symlink_to(outside), isinstance(call(oid_out), OSError))[2] and (run_p.unlink(), run_p.write_bytes(b""), isinstance(call(pid_run), OSError))[2], "WSL2 thật: kiểm thư mục run")
@case("tc-ten-cua-ai")
def _():
    """POSIX names are touched only while they still are the object that is held: a foreign one is neither removed nor published."""
    class Sim(FakeOs):
        def __init__(self, there):
            self.log, self.there = [], there
        def fstat(self, handle):
            return type("St", (), dict(st_ino=1))
        def stat(self, path, **_):
            if (ino := self.there.get(Path(path).name)) is None:
                raise FileNotFoundError(str(path))
            return type("St", (), dict(st_ino=ino))
        def unlink(self, path):
            self.log.append(("xoá", Path(path).name))
        def link(self, one, two, **_):
            self.log.append(("nối", Path(two).name))
        def close(self, handle):
            pass
    ours, foreign = dict(revoked=True, id="S1"), "the temporary name is no longer the sealed object"
    for op, there, want, log in (("revoke", {runner.TMP: 1}, ours, [("xoá", runner.TMP)]), ("revoke", {runner.FINAL: 1}, ours, [("xoá", runner.FINAL)]), ("revoke", {runner.TMP: 9, runner.FINAL: 1}, ours, [("xoá", runner.FINAL)]), ("revoke", {runner.TMP: 1, runner.FINAL: 9}, ours, [("xoá", runner.TMP)]), ("revoke", {}, ours, []),
                                 ("install", {runner.TMP: 1}, dict(installed=True), [("nối", runner.FINAL), ("xoá", runner.TMP)]), ("install", {runner.TMP: 9}, foreign, [])):
        sim = Sim(there)
        with contextlib.ExitStack() as stack:
            for name, value in dict(WINDOWS=False, os=sim, identity=lambda _: "S1", folder=lambda *_: Path("/sim")).items():
                stack.enter_context(patched(runner, name, value))
            got = tried(runner.perform, dict(role="publisher", kept=5), dict(op=op))
        need(((got if isinstance(got, dict) else str(got)), sim.log) == (want, log), f"{op}, tên {there}: {got}; đã {sim.log}")
@case("tc-quyen-tung-cau")
def _():
    """One write right is withheld only when the OS denied it: an object that opened, a name that is not there and any other error are no denial; and the worker wrote only if it wrote."""
    need(runner.WRITES == ((2, 4, 64, 65536) if runner.WINDOWS else (2,)), f"bảng quyền ghi: {runner.WRITES}")
    runner.K = getattr(runner, "K", None)
    def opened(path, right, share):
        if Path(path).name == "mo":
            return 3
        raise type("E", (OSError,), dict(winerror=dict(cam=5, vang=2, ban=32)[Path(path).name]))()
    for platform in ("windows", "posix"):  # One right granted among the denied, in every place.
        for granted in (2, 4, 0x40, 0x10000):
            def one(path, right, share):
                if right == granted:
                    return 3
                raise type("E", (OSError,), dict(winerror=5))()
            fake = dict(WINDOWS=platform == "windows", WRITES=(2, 4, 0x40, 0x10000), opened=one, shut=lambda _: True, cells=lambda role, request: ["/sim/a", "/sim/b"], **(dict(os=type("O", (FakeOs,), dict(access=lambda self, path, right: right == granted))({}, None)) if platform == "posix" else {}))
            with contextlib.ExitStack() as stack:
                for key, value in fake.items():
                    stack.enter_context(patched(runner, key, value))
                got = runner.perform(dict(role="observer"), dict(op="ready"))["denied"]
            need(got == [right != granted for right in (2, 4, 0x40, 0x10000)] * 2, f"{platform}, chỉ quyền {granted:#x} được cấp: {got}")
    with tempfile.TemporaryDirectory() as root:
        for platform, table in (("windows", dict(cam=True, vang=False, ban=False, mo=False)), ("posix", dict(cam=True, mo=False))):
            for name, denied in table.items():
                fake = dict(WINDOWS=platform == "windows", WRITES=(2, 4), opened=opened, shut=lambda _: True, cells=lambda role, request: ["/sim/cam", f"/sim/{name}"], **(dict(os=type("O", (FakeOs,), dict(access=lambda self, path, right: Path(path).name == "mo"))({}, None)) if platform == "posix" else {}))
                with contextlib.ExitStack() as stack:
                    for key, value in fake.items():
                        stack.enter_context(patched(runner, key, value))
                    got = runner.perform(dict(role="verifier"), dict(op="ready"))["denied"]
                need(got == [True, True, denied, denied], f"{platform}, {name}: {got}")
        for region, want in ((root, True), (str(Path(root, "khong-co")), False)):
            with patched(runner, "cells", lambda *_: []):
                got = runner.perform(dict(role="worker"), dict(op="ready", region=region))["wrote"]
            need((got is True) is want and not list(Path(root).iterdir()), f"worker ghi vào {'vùng của nó' if want else 'chỗ không có'}: {got!r}")
@case("tc-hoi-that")
def _():
    """The real exchange with a role: only the answer to this very request is one, an older one is kept as late evidence, and a role whose step fails in whatever way says so under the number it was asked."""
    old, right = dict(seq=1, error="cũ", to=9), dict(seq=2, id="x")
    for what, queued, want, late in (("đúng câu", [right], right, []), ("câu cũ tới trước", [old, right], right, [old]), ("chỉ có câu cũ", [old], None, [old])):
        kin, sent = object.__new__(ACTOR), []
        kin.asked, kin.seq, kin.late, kin.replies = {1: ("cu", 3)}, 1, [], runner.queue.Queue()
        kin.process = type("P", (), dict(poll=lambda self: None, stdin=type("I", (), dict(write=lambda self, line: sent.append(json.loads(line)), flush=lambda self: None))()))()
        for reply in queued:
            kin.replies.put(reply)
        got = kin.ask(runner.now() + (0.05 if want is None else 5), op="la")
        need((got, [entry["reply"] for entry in kin.late], sent) == (want, late, [dict(op="la", seq=2)]), f"{what}: {got}, muộn {kin.late}, đã gửi {sent}")
        need(all((entry["op"], entry["about"]) == ("cu", 3) for entry in kin.late) and set(kin.asked) == ({1} if not late else set()) | ({2} if want is None else set()), f"{what}: câu muộn ghi cho {kin.late}, còn chờ {kin.asked}")
    for wrong in (OSError("a"), KeyError("b"), ValueError("c"), RuntimeError("d")):
        said = []
        def serve(state, request):
            raise wrong
        with patched(runner, "perform", serve), patched(runner, "emit", said.append), patched(runner.sys, "stdin", type("I", (), dict(buffer=[b'{"op": "la", "seq": 7}\n']))()):
            rc = tried(runner.actor, "keeper")
        need(rc == 0 and said == [dict(error=f"{type(wrong).__name__}: {wrong}", seq=7)], f"vai hỏng vì {type(wrong).__name__}: {rc!r}, nói {said}")
    with tempfile.TemporaryDirectory() as root:
        held = runner.opened(root, 0x80, 7) if runner.WINDOWS else runner.os.open(root, runner.os.O_RDONLY)
        this, state = runner.identity(held), dict(role="keeper")
        runner.shut(held)
        with patched(runner, "content", lambda _: b"thu doc duoc"):
            got = runner.perform(state, dict(op="seal", dir=root, dir_id=this, data="00"))
        runner.perform(state, dict(op="revoke", dir=root, dir_id=this)), runner.perform(state, dict(op="close"))
        need(got["sha256"] == runner.digest(b"thu doc duoc"), "SHA-256 lúc niêm là của byte được yêu cầu, không phải của byte đọc lại")
@case("tc-tao-vai")
def _():
    """Windows: a role runs only once the OS has confirmed its own Job, its membership and its lower level. Whatever is missing, it is stopped while still suspended and has no Job."""
    for name in "KHDB":
        setattr(runner, name, getattr(runner, name, None))
    real, summary = runner.ctypes, []
    for role in ("keeper", "observer", "worker", "wrapper"):
        for missing in (None, "CreateJobObjectW", "SetInformationJobObject", "AssignProcessToJobObject", "IsProcessInJob", "inside", "lower", "resume"):
            log = []
            def in_job(_, handle, job, answer, m=missing):
                answer._obj.value = m != "inside"
                return m != "IsProcessInJob"
            process = type("P", (), dict(pid=5, _handle=6, stdout=(), kill=lambda self: log.append("giết")))()
            kernel = type("K", (), dict(CreateJobObjectW=lambda *_, m=missing: 0 if m == "CreateJobObjectW" else 9, IsProcessInJob=in_job, **{name: (lambda *_, name=name, m=missing: m != name) for name in ("SetInformationJobObject", "AssignProcessToJobObject")}))()
            Types = type("Types", (), dict(WinDLL=staticmethod(lambda *_, m=missing, lg=log, **__: type("N", (), dict(NtResumeProcess=lambda *_: lg.append("chạy") or int(m == "resume")))()), __getattr__=lambda self, name: getattr(real, name)))
            fake = dict(WINDOWS=True, K=kernel, B=real.c_int, H=real.c_void_p, ctypes=Types(), lower=lambda handle, m=missing, lg=log: lg.append("hạ") or m != "lower", subprocess=type("S", (), dict(Popen=lambda *_, **__: process, PIPE=-1)))
            with contextlib.ExitStack() as stack:
                for key, value in fake.items():
                    stack.enter_context(patched(runner, key, value))
                got = ACTOR(role, argv=["pwsh"] if role == "wrapper" else None)
                got.reader.join(5)
            fine = missing is None or missing == "lower" and role == "keeper"
            need(got.job == (9 if fine else None) and got.lowered is (fine and role in runner.LOWERED) and ("giết" in log) is not fine and ("chạy" in log) is (fine or missing == "resume") and ("hạ" in log) is (role in runner.LOWERED and missing in (None, "lower", "resume")), f"{role}, thiếu {missing}: job {got.job}, {log}")
        summary.append(f"windows:{role}:job+inside+{'lower+' if role in runner.LOWERED else ''}resume")
    return "; ".join(summary)
def member_round(replace):
    """The writer's record of a small stage, then what the custodian finds after `replace`, both through real files; equal bytes throughout."""
    with tempfile.TemporaryDirectory() as root:
        stage = Path(root).resolve() / "stage"
        (stage / "nested").mkdir(parents=True)
        for name in ("member", "nested/inner"):
            (stage / name).write_bytes(name.encode())
        rows = {"nested": [writer.member_id((stage / "nested").stat()), None], **{name: [writer.member_id((stage / name).stat()), writer.digest(name.encode())] for name in ("member", "nested/inner")}}
        replace(stage)
        top, held = (runner.opened(stage, 0x81, 7) if runner.WINDOWS else runner.os.open(stage, runner.os.O_RDONLY)), {}
        try:
            return runner.accounted({}, dict(op="seal-stage", ledger=writer.custody(rows)), runner.inventory(stage, top, held), top)
        finally:
            for handle in (*held.values(), top):
                runner.shut(handle)
def replaced(change):
    need(member_round(lambda stage: None).get("custody") == "sealed", "đối chứng dương: cây không đổi phải niêm được")
    need("retained" in member_round(change).get("error", ""), "cây có đối tượng khác, cùng byte, vẫn được niêm")
@case("tc-thay-thu-muc-con")
def _():
    replaced(lambda stage: ((stage / "nested").rename(stage.parent / "old"), (stage / "nested").mkdir(), (stage.parent / "old" / "inner").rename(stage / "nested" / "inner")))
@case("tc-thay-tep-cung-byte")
def _():
    replaced(lambda stage: ((stage / "member").rename(stage.parent / "old"), (stage / "member").write_bytes(b"member")))
@case("tc-loader-thu-muc-khac")
def _():
    need(Path(runner.__file__).resolve().parent == HERE, f"runner nạp từ {runner.__file__}")
    elsewhere = tempfile.mkdtemp(prefix="wp1685-loader-")
    done = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--chon", "tc-cap-dau"], cwd=elsewhere, capture_output=True, text=True, timeout=300, check=False)
    need(done.returncode == 0 and "ok  tc-cap-dau" in done.stdout, f"rc {done.returncode}: {done.stdout[-400:]} {done.stderr[-400:]}")
@case("tc-dong-mien")
def _():
    """WP2115-MA1-04: pure-observation domain closure across 4 surfaces (asked_well, answered_well, recorded_well, judge/bound_evidence/supervise), 16 TU_DO, unique rows, zero SINGLE/form_rej."""
    used, rows_all, seen_rows = set(), [], set()
    EVIDENCE_KEYS = ("trace", "os", "cells", "cutoff", "sealed", "expected", "names", "dir_id", "stage_in", "holders", "receivers", "late", "roots", "hex", "outcome", "held", "signs", "exit_at", "exit_code", "run_id", "profile", "deadline", "wrapper")
    same_v = lambda a, b: type(a) is type(b) and a == b
    w_ok = lambda w: all(w) if isinstance(w, tuple) else bool(w)
    for platform in BOTH:
        oth, win = oid("0F", platform), platform == "windows"
        (_, w_pub, rc_p, _), (_, w_idle, rc_i, _) = ride("published", platform), ride("idle", platform)
        need(rc_p == 0 and rc_i == 0 and len(EVIDENCE_KEYS) == 23 and set(w_pub.final) == set(EVIDENCE_KEYS), f"{platform}: tập khóa evidence lệch: {set(w_pub.final) ^ set(EVIDENCE_KEYS)}")
        seen_fields, kinds, pool = set(), {}, (None, True, False, 1, 2, 1.5, "x", "abandon", "permit", "none", "held", "gone", "sealed", "/noi/khac", "aa", "e" * 64, oth, [True], [])
        def rec(group, ev, key, ctx, kind, obs):
            need((rk := (platform, group, ev, key, ctx)) not in seen_rows and kind in ("tự do", "ràng buộc", "không áp dụng") and (kind == "không áp dụng" or kinds.setdefault((group, ev, key), kind) == kind), f"{platform}: trùng/lệch {rk} ({kind})")
            seen_rows.add(rk)
            _ = kind != "không áp dụng" and seen_fields.add((group, ev, key))
            rows_all.append((*rk, kind, obs))
        for op, form in runner.REQUESTS.items():
            base, scr = ("idle", w_idle.script) if op == "abandon" else ("published", w_pub.script)
            at = next(i for i, line in enumerate(scr) if line["op"] == op)
            with patched(runner, "WINDOWS", win):
                need(runner.asked_well(scr[at]) and not runner.asked_well(dict(scr[at], la=1)) and ride(base, platform, script=[*scr[:at], dict(scr[at], la=1), *scr[at + 1:]])[2] == 5, f"{platform}: request {op} mẫu dương/la")
                for key in ("op", "seq", *form):
                    need(not (TU_DO.get((op, key)) and platform in TU_DO[(op, key)][0]), f"{platform}: request {op}.{key} TU_DO")
                    av = "la" if key == "op" else at + 2 if key == "seq" else (1.0 if op == "abandon" else 61.0) if key == "cutoff" else oth if key in ("parent", "identity") else "e" * 64 if key == "ledger" else payload(R3).hex() if key == "data" else "/noi/khac/stage" if op == "stage" else "x"
                    dm, db, da = {k: v for k, v in scr[at].items() if k != key}, dict(scr[at], **{key: []}), dict(scr[at], **{key: av})
                    mo, bo, ao = [(runner.asked_well(d), ride(base, platform, script=[*scr[:at], d, *scr[at + 1:]])[2]) for d in (dm, db, da)]
                    need(mo == (False, 5) and bo == (False, 5) and ao[1] == 5 and (ao[0] or not any(runner.asked_well(dict(scr[at], **{key: pv})) for pv in pool if not same_v(pv, scr[at][key]))), f"{platform}: request {op}.{key} {mo}/{bo}/{ao}")
                    rec("REQUESTS", op, key, base, "ràng buộc", dict(miss=mo, bad=bo, alt=ao))
        lab_e = Lab(platform).to(R1, "inflight")
        inf, sample, (E_fix, _, fn) = lab_e.find(R1, "inflight").data, [lab_e.evidence(R1, path=p, stage=s) for p, s in (("published", True), ("recovered", False), ("tu-choi-recovery", False), ("idle", False), ("chua-niem", False))], fixture_ev(platform)
        E_fix["trace"] = [dict(n, n=i, **(dict(reply=dict(n["reply"], seq=i)) if "seq" in (n.get("reply") or ()) else {})) for i, n in enumerate(fn, 1)]
        rel_run = lambda E: (runner.judge(E), runner.bound_evidence(inf, dict(E=E, digest_E=runner.digest(E), H=mark(lab_e.H), quyet_luc=mark(30.0)), KEY, platform))
        need(all(E.get("outcome") in runner.HEALTHY and rel_run(E) == (E["outcome"], None) for E in sample) and runner.judge(E_fix) == "recovered", f"{platform}: đối chứng dương hỏng")
        put = lambda E, i, k, v, rep=True: (C := json.loads(json.dumps(E)), t := ((C["trace"][i]["reply"] if rep else C["trace"][i]) if i is not None else C), t.pop(k) if v is KeyError else t.__setitem__(k, v), C)[3]
        for fk in ("deadline", "exit_at", "exit_code"):
            need((fo := (fk not in E_fix, runner.judge(dict(E_fix, **{fk: None})), runner.judge(dict(E_fix, **{fk: 0 if fk == "exit_code" else E_fix["cutoff"]})))) == (True, "unconfirmed", "unconfirmed"), f"{platform}: fixture {fk} {fo}")
            rec("EVIDENCE_FIXTURE", "fixture", fk, "N03-N10", "không áp dụng", fo)
        iv, iu, due_obs = next(i for i, n in enumerate(sample[0]["trace"]) if (n["event"], n.get("role")) == ("read", "verifier")), next(i for i, n in enumerate(sample[4]["trace"]) if n["event"] == "revoke"), runner.due(sample[0], [*runner.ROLES, "worker"], ["recovery", "publisher"])
        for grp_a, sc_a, ky_a, ct_a, ba_E, ba_i, ba_r, vals_a in (("ANSWERS", "read", "hex", "published:verifier", sample[0], iv, "verifier", (None, "00")), ("ANSWERS", "revoke", "id", "chua-niem:keeper", sample[4], iu, "keeper", (None, oth))):
            ao_abs = (ky_a not in ba_E["trace"][ba_i]["reply"], *[((runner.answered_well(sc_a, (ca_ := put(ba_E, ba_i, ky_a, v_))["trace"][ba_i]["reply"], ba_r, win), runner.recorded_well(ca_["trace"][ba_i], win)), rel_run(ca_)) for v_ in vals_a])
            need(ao_abs[0] and all(w_ == (False, False) and r_[0] == "unconfirmed" for w_, r_ in ao_abs[1:]), f"{platform}: vắng bắt buộc {sc_a}.{ky_a} {ao_abs}")
            rec(grp_a, sc_a, ky_a, ct_a, "không áp dụng", ao_abs)
        p_obs = ("enter" not in due_obs, {"loaded:verifier", "loaded:observer"} <= set(due_obs), level(sample[0], [dict(numbered(r("enter", "namespace", pid=77, rights=[True] * 6, principal="p"), True), at=sample[0]["trace"][0]["at"]), *sample[0]["trace"]])) if win else (not any(x.startswith("loaded:") for x in due_obs), all(n["event"] != "loaded" for n in sample[0]["trace"]), "loaded" not in sample[0])
        need(p_obs == ((True, True, "unconfirmed") if win else (True, True, True)), f"{platform}: sự kiện khác nền {p_obs}")
        rec("ANSWERS" if win else "TRACE", "enter" if win else "loaded", "*", "N01" if win else "N02", "không áp dụng", p_obs)
        def check_key(group, scope, key, ctx, E, idx, in_rep, is_fix, ev_n, role_n, fp, alt_v, bad_t):
            w_fn = (lambda _: None) if idx is None else (lambda C: (runner.answered_well(ev_n, C["trace"][idx]["reply"], role_n, win), runner.recorded_well(C["trace"][idx], win))) if group == "ANSWERS" else (lambda C: runner.recorded_well(C["trace"][idx], win))
            r_fn, r_good = ((lambda C: runner.judge(C)), (lambda r_: r_ == "recovered")) if is_fix else (rel_run, (lambda r_: r_ == (E["outcome"], None)))
            cur = ((E["trace"][idx]["reply"] if in_rep else E["trace"][idx]) if idx is not None else E)[key]
            need((idx is None or w_ok(w_fn(E))) and r_good(r_fn(E)), f"{platform}: mẫu dương {group}.{scope}.{key}")
            cm, cb = put(E, idx, key, KeyError, in_rep), put(E, idx, key, bad_t, in_rep)
            mo, bo = (w_fn(cm), r_fn(cm)), (w_fn(cb), r_fn(cb))
            need((idx is None or (not w_ok(mo[0]) and not w_ok(bo[0]))) and not r_good(mo[1]) and not r_good(bo[1]), f"{platform}: xóa/sai-kiểu {group}.{scope}.{key} {mo}/{bo}")
            if (free := TU_DO.get((scope, key))) and platform in free[0]:
                c0, c1 = put(E, idx, key, fp[0], in_rep), put(E, idx, key, fp[1], in_rep)
                f0, f1 = (w_fn(c0), r_fn(c0)), (w_fn(c1), r_fn(c1))
                need(not same_v(fp[0], fp[1]) and (idx is None or (w_ok(f0[0]) and w_ok(f1[0]))) and r_good(f0[1]) and r_good(f1[1]), f"{platform}: TU_DO {scope}.{key} {f0}/{f1}")
                used.add((platform, scope, key))
                return rec(group, scope, key, ctx, "tự do", dict(miss=mo, bad=bo, free0=f0, free1=f1))
            ca = put(E, idx, key, alt_v, in_rep)
            ao = (w_fn(ca), r_fn(ca))
            need(not same_v(alt_v, cur) and not r_good(ao[1]) and (idx is None or w_ok(ao[0]) or not any(w_ok(w_fn(put(E, idx, key, pv, in_rep))) for pv in pool if not same_v(pv, cur))), f"{platform}: ràng buộc {group}.{scope}.{key} {ao}")
            rec(group, scope, key, ctx, "ràng buộc", dict(miss=mo, bad=bo, alt=ao))
        for key in ("seq", "pid"):
            lr = dict(pid=51, seq=1)
            need(not (TU_DO.get(("loaded", key)) and platform in TU_DO[("loaded", key)][0]) and runner.answered_well("loaded", lr, windows=win) and not runner.answered_well("loaded", dict(lr, pid=1 << 32), windows=win), f"{platform}: loaded.{key}")
            ml, bl, al = [(runner.answered_well("loaded", {k: v for k, v in dict(lr, **{key: v_}).items() if v is not KeyError}, windows=win), *([ride("published", platform, twist={"loaded:verifier": {key: v_}})[2]] if win else ())) for v_ in (KeyError, True, 52 if key == "pid" else 2)]
            need(not ml[0] and not bl[0] and al[0] and (not win or (ml[1], bl[1], al[1]) == (5, 5, 5)), f"{platform}: loaded.{key} {ml}/{bl}/{al}")
            rec("ANSWERS", "loaded", key, "N01" if win else "N02", "ràng buộc", dict(miss=ml, bad=bl, alt=al))
        for op, forms in runner.ANSWERS.items():
            if op == "loaded" or (op == "enter" and win):
                continue
            ev, role = ("read", "observer") if op == "read:observer" else ("read", "verifier") if op == "read" else (op, None)
            for key in dict.fromkeys(("seq", *(k for f in forms for k in f))):
                E, idx = next((E, i) for E in ([E_fix] if op == "holding" else sample) for i, n in enumerate(E["trace"]) if n["event"] == ev and (role is None or n.get("role") == role) and n.get("reply") and key in n["reply"] and (op != "ready" or key != "wrote" or n["role"] == "worker") and (op != "ready" or key != "denied" or n["role"] == "verifier"))
                cur, r_seqs, rn = E["trace"][idx]["reply"][key], [n["reply"]["seq"] for n in E["trace"] if n.get("role") == E["trace"][idx].get("role") and n.get("reply") and "seq" in n["reply"]], E["trace"][idx]["role"]
                fp = ("p1", "p2") if key in ("principal", "note") else (2, 5) if key in ("members", "handle") else ([1, 2], [3]) if key == "ms" else (["a"], ["b"])
                alt = 1 if (op, key) == ("give", "handle") else False if cur is True and (op, key) != ("ready", "wrote") else (r_seqs[0] if cur != r_seqs[0] else r_seqs[-1] + 1) if key == "seq" else PIDS["recovery"] if (op, key) == ("enter", "pid") else [False] * len(cur) if key in ("rights", "denied") and isinstance(cur, list) else None if (op, key) == ("ready", "wrote") else PIDS["observer"] if key in ("pid", "to") else "keeper" if key == "role" else ("none" if cur != "none" else "held") if key == "object" else "/noi/khac" if key == "path" else "e" * 64 if key in ("sha256", "inventory") else "aa" if key == "hex" else ("la" if key == "custody" else ["dir", "kept", "stage"] if key in ("refs", "closed") else oth)
                check_key("ANSWERS", op, key, f"{E.get('outcome', 'fixture')}:{rn}", E, idx, True, op == "holding", ev, rn, fp, alt, True if (TU_DO.get((op, key)) and platform in TU_DO[(op, key)][0]) else (False if (op, key) == ("ready", "wrote") else {}))
                if (op, key) in {("seal", "sha256"), ("adopt", "id"), ("read", "id"), ("read", "sha256"), ("held", "id")}:
                    need((ro := ride("published", platform, twist={f"{ev}:{rn}": {key: alt}})[0].last().data["E"]["outcome"]) == "recovered", f"{platform}: {op}.{key} -> {ro}")
                    rec("ANSWERS", op, key, f"published->recovered:{rn}", "ràng buộc", dict(well=(runner.answered_well(ev, put(E, idx, key, alt)["trace"][idx]["reply"], rn, win), runner.recorded_well(put(E, idx, key, alt)["trace"][idx], win)), ride=ro))
            if op == "revoke":
                check_key("ANSWERS", "revoke", "revoked", "chua-niem:keeper", sample[4], iu, True, False, "revoke", "keeper", None, True, {})
        ir_v = next(i for i, n in enumerate(sample[0]["trace"]) if (n["event"], n.get("role")) == ("ready", "verifier"))
        check_key("ANSWERS", "ready", "wrote", "published:verifier", sample[0], ir_v, True, False, "ready", "verifier", None, True, False)
        for ev, form in runner.RECORDS.items():
            E, idx = next((E, i) for E in sample for i, n in enumerate(E["trace"]) if n["event"] == ev and ("role" not in n or ev == "handoff"))
            need(ev == "handoff" or (not runner.recorded_well(put(E, idx, "role", "keeper", False)["trace"][idx], win) and runner.judge(put(E, idx, "role", "keeper", False)) == "unconfirmed"), f"{platform}: record {ev} role lọt")
            for key in dict.fromkeys(("event", "n", "at", *(["role"] if ev == "handoff" else ()), *form)):
                cur_r = E["trace"][idx][key]
                m_alt = ("abandon" if ev == "permit" else "permit" if ev == "abandon" else "la") if key == "event" else False if cur_r is True else "same principal: fixture only" if (ev, key) == ("ready", "readers") else cur_r + 1 if key == "n" else 100.5 if key == "at" else "publisher" if key == "role" else 999 if key == "refused" else "idle" if key == "outcome" else ["la"] if key == "refs" else [False] * len(E["trace"][idx].get("closed") or ())
                check_key("RECORDS", ev, key, f"{E['outcome']}:{ev}", E, idx, False, False, ev, None, (5, 12), m_alt, True if key in ("left_ms", "readers") else None)
        st_i, ev_alts = next(i for i, n in enumerate(sample[0]["trace"]) if n["event"] == "stopped"), dict(trace=[], os="posix" if win else "windows", cells=dict(sample[0]["cells"], verifier=5), cutoff=sample[0]["cutoff"] - 1.0, sealed=dict(sample[0]["sealed"], id=oth), expected="e" * 64, names=["/sim/a", "/sim/a"], dir_id=oid("0D", platform), stage_in="/noi/khac", holders=[*sample[0]["holders"], "la"], receivers=dict(sample[0]["receivers"], keeper=999), late=dict(publisher=[dict(op="install", about=None, reply=dict(installed=True, seq=99))]), wrapper="namespace" if win else "wrapper", hex=payload(R2).hex(), outcome="idle", exit_at=sample[0]["cutoff"], run_id=R2, profile="0" * 64, deadline=sample[0]["cutoff"] - 0.01)
        for key in runner.STOPPED:
            check_key("STOPPED", "stopped", key, "published", sample[0], st_i, True, False, "stopped", None, (0, 3) if key == "running" else (None, ["a"]) if key == "holding" else ([], ["a"]), False, "la")
        for key in EVIDENCE_KEYS:
            check_key("EVIDENCE", "evidence", key, "published:final=True", sample[0], None, False, False, "evidence", None, (0, -9) if key == "exit_code" else ({k: v + 10 for k, v in sample[0]["roots"].items()}, {k: 77 for k in sample[0]["roots"]}) if key == "roots" else ([], ["publisher.ack"]) if key == "held" else ({}, {"mark:p#1": 1.0}), ev_alts.get(key), dict(sample[0]["roots"], keeper=0) if key == "roots" else ("la" if key == "os" else True))
        for ctx_n, base_n in (("recovered:final=True", sample[1]), ("idle:final=True", sample[3])):
            check_key("EVIDENCE", "evidence", "names", ctx_n, base_n, None, False, False, "evidence", None, None, ["/sim/a", "/sim/b"], True)
        want_f = {("REQUESTS", op, k) for op, fm in runner.REQUESTS.items() for k in ("op", "seq", *fm)} | {("ANSWERS", op, k) for op, fms in runner.ANSWERS.items() if not (op == "enter" and win) for k in ("seq", *(x for f in fms for x in f))} | {("RECORDS", ev, k) for ev, fm in runner.RECORDS.items() for k in dict.fromkeys(("event", "n", "at", *(["role"] if ev == "handoff" else ()), *fm))} | {("STOPPED", "stopped", k) for k in runner.STOPPED} | {("EVIDENCE", "evidence", k) for k in EVIDENCE_KEYS}
        need(seen_fields == want_f, f"{platform}: thiếu/thừa trường: {sorted(want_f ^ seen_fields)}")
    need(len(TU_DO) == 16 and used == (wf := {(p, k[0], k[1]) for k, (ps, _, _) in TU_DO.items() for p in ps}), f"mục TU_DO thừa/thiếu: {sorted(wf ^ used)}")
    return "\n    ".join([f"{len(rows_all)} dòng đóng miền (2 nền), {len(TU_DO)} mục TU_DO khớp trọn", *(f"{p}|{g}|{ev}|{k}|{c}|{kd}|obs={ob}" for p, g, ev, k, c, kd, ob in rows_all)])
MANIFEST = "tc-ghi-ngan-roi-du tc-ghi-ngan-roi-0 tc-ghi-ngan-roi-loi tc-chet-giua-vong tc-fsync-tep-loi tc-fsync-thu-muc-loi tc-fsync-ben-loi tc-dau-tren-handle-tao tc-dau-dat-muon-windows tc-dau-dong-som tc-dau-thu-tu tc-dau-qua-cua-truoc-dau tc-dau-chet-truoc-dau tc-doc-lai-lech tc-ben-dau-sau-cua tc-ben-khong-xac tc-operator-khong-xac tc-xac-sai-muc tc-admission-giua-ben-va-xac tc-xac-loi-rach tc-xac-loi-cua-truoc tc-xac-loi-khong-xong tc-xac-loi-tam-dung-dat tc-xac-loi-khong-ket tc-xac-loi-suspended-rach tc-W-chet-truoc-ket tc-ket-thieu-dau tc-ket-co-dau tc-ket-W-khong-ro tc-ket-treo tc-ket-sai tc-ket-lich-su-sai tc-ket-hai-lan tc-xac-sau-dau-qua-H tc-xong-ghi-sau-H tc-xong-sai tc-xac-hai-lan tc-xac-lich-su-sai tc-bien-nhan tc-bien-nhan-dung tc-xac-sai-run tc-ben-xac-operator tc-khoi-xac-W tc-run-trung tc-E-binding tc-E-binding-pha tc-pha-settle-hien-hanh tc-pha-confirm-hien-hanh tc-pha-chot-hien-hanh tc-pha-xac-hien-hanh tc-pha-ket-hien-hanh tc-pha-lich-su-thieu-xac tc-pha-sai-do-dai tc-tam-dung-da-chan tc-tam-dung-khong-them tc-tam-dung-run-cu-hop-le tc-tam-dung-sau-xong tc-tam-dung-sau-ben tc-quyet-luc-lich-su tc-quyet-luc-qua-cutoff tc-seq-cap-trong-khoa tc-incident-bo-vat-thu tc-chi-sai-prev tc-chi-sai-prev-id tc-goc-chuoi tc-prefix-1-2-ban-sao tc-prefix-1-7-ban-sao tc-prefix-1-8-ban-sao tc-cat-duoi-co-bao-ve tc-cat-duoi-thieu-bao-ve tc-khoi-phuc-thu-muc-khac tc-mat-so-sau-cap-dau tc-so-quay-lui tc-sao-luu-the-he-cu tc-cap-dau tc-phuc-hoi-so-trong tc-phuc-hoi-sau-muc-rach tc-phuc-hoi-trong-khoa tc-record-cai-nguyen-van tc-record-giu-byte tc-record-lech-duoi-khoa tc-operator-chet-giua tc-run-tron-chuoi tc-operator-khong-lien-incident tc-cap-do tc-cap-tiep tc-cap-tiep-so-quay-lui tc-so-key-on-dinh tc-luoc-do-operator tc-cap-tiep-sau-run tc-cap-digest-lech tc-cap-the-he-sai tc-cap-incident-sai tc-cap-so-id-lech tc-cap-profile-lech tc-xac-operator-khong-cua-H tc-muc-mo-ghi-duoc tc-muc-mo-xoa-duoc tc-muc-mo-ea-duoc tc-thu-muc-doi-dacl-duoc tc-thu-muc-xoa-con-duoc tc-thu-muc-chi-them tc-thu-muc-them-con-duoc tc-thieu-co-a tc-muc-thieu-co-i tc-vat-thu-unlink-duoc tc-vat-thu-rename-duoc tc-vat-thu-ghi-duoc tc-vat-thu-eacces tc-rename-noreplace tc-vat-thu-con-lai tc-ten-la tc-dat-i-loi tc-khong-doi-ten tc-khoa-on-dinh tc-dua-admission tc-settling-digest-sai tc-settling-judge-khac tc-profile-khac-pin tc-approval-khac-pin tc-run-khac tc-C-khac tc-C-da-qua tc-C-qua-xa tc-D-thieu tc-run-sai-dang tc-D-tu-launch tc-qualified-truoc-D tc-cua-runner-C-tru-D tc-H-theo-cutoff tc-cutoff-runner-min tc-cutoff-khong-request tc-khong-khoe-suspended tc-han-run-wrapper tc-chot-sai-muc-cuoi tc-chot-loai-khac tc-chot-qua-cua tc-chot-qua-cua-sau-fsync tc-xac-qua-cua-sau-fsync tc-xac-C-cong-4 tc-boot-id-khac tc-dong-ho-dung tc-dong-ho-nhay tc-cha-khong-dat tc-thieu-launch tc-thieu-record tc-sai-head tc-sai-tree tc-sai-build tc-bg-dong tc-bg-cung-do-dai-sai-byte tc-bg-hex-khac-luot-doc tc-bg-sai-id tc-bg-sai-cha tc-bg-run-trong-byte tc-noi-published tc-noi-run-khac tc-noi-khoe tc-noi-khong-claim tc-noi-lam-truoc-claim tc-noi-claim-sai tc-noi-hello-hai tc-noi-cha tc-noi-dong-hong tc-noi-niem-muon tc-khong-con-ten tc-doi-tuong tc-huy-khong-dong tc-thu-muc-khac tc-noi-hello-muon tc-noi-kenh-cut tc-noi-con-trong-hang tc-noi-qua-han tc-noi-kenh-treo tc-noi-khong-tron tc-noi-san-sang tc-dung-vai tc-nhom-con tc-nhom-liet-ke tc-noi-nhom tc-vang tc-noi-quyen tc-kenh-het tc-tra-loi-muon tc-xong-dung-han tc-noi-tra-loi-muon tc-cho-phep-mep tc-doc-het-loi tc-noi-loi tc-noi-dinh-danh tc-noi-yeu-cau tc-noi-mau-yeu-cau tc-cau-chung tc-cau-thieu tc-cau-thieu-khoi tc-cau-lap tc-cau-doi-cho tc-cau-chen tc-cau-gia-tri tc-cau-fixture tc-cau-tham-chieu tc-cau-doi tc-cau-cho-stage tc-cau-ngoai-so tc-cau-sai-dang tc-cau-cua tc-cau-giua-chung tc-dong-ten tc-cha-provisioner tc-cha-sai-luc-tao tc-cha-cua-rieng tc-cha-giu-luc-tao tc-nha-doi-tuong-khac tc-dong-tam tc-tao-stage tc-go-stage tc-provisioner tc-ten-cua-ai tc-quyen-tung-cau tc-hoi-that tc-tao-vai tc-thay-thu-muc-con tc-thay-tep-cung-byte tc-loader-thu-muc-khac tc-dong-mien".split()
MANIFEST_SHA256 = "74deac9ee393dbf371a65801d41f91f5266d0581aadab9b943a4fd653ed273dd"
def names_digest(names):
    """SHA-256 of the names in the order given, each followed by one LF, UTF-8."""
    return hashlib.sha256("".join(f"{name}\n" for name in names).encode()).hexdigest()
def chon(ids):
    """`--chon`: exactly these cases, in this order. `runner.fixture` and `runner.qualify` raise for the whole run."""
    unknown = [name for name in ids if name not in TC]
    if unknown or not ids:
        print(f"chon: ID lạ {unknown}", flush=True)
        return 2
    def forbidden(*_, **__):
        raise Forbidden("runner.fixture hay runner.qualify được gọi ở chế độ --chon")
    runner.fixture = runner.qualify = forbidden
    failed = []
    for name in ids:
        try:
            detail = TC[name]()
            print(f"ok  {name}" + (f"\n    {detail}" if detail else ""), flush=True)
        except Forbidden as exc:
            print(f"FAIL  {name}: {exc}", flush=True)
            return 3
        except Died as exc:
            failed.append(name)
            print(f"FAIL  {name}: tiến trình giả lập chết ngoài dự kiến: {exc!r}", flush=True)
        except Exception as exc:
            failed.append(name)
            print(f"FAIL  {name}: {type(exc).__name__}: {exc}", flush=True)
    registered = list(TC) == MANIFEST and names_digest(MANIFEST) == MANIFEST_SHA256
    print(f"chon: {len(ids)} ca; sha256 {names_digest(ids)}; {len(failed)} FAIL {failed}; manifest {'khop' if registered else 'LECH'}", flush=True)
    return 1 if failed or not registered else 0
def main():
    red, reached, root = [], [0], Path(tempfile.mkdtemp(prefix="wp1663-runner-"))
    def check(name, fine, detail=""):  # One reported case. A callable `fine` is evaluated here: a case whose own evaluation fails is red with that failure, a case whose setup failed is red with the setup's failure, and every case after it is still reached. A failure is printed with its type and its full text, which for an OS error names the call's own paths.
        reached[0] += 1
        try:
            fine = not isinstance(detail, Exception) and (fine() if callable(fine) else fine)  # A setup that failed is this case's failure exactly as it was raised: nothing is evaluated on the exception it left behind, so no second error can stand in for the first, and the case is red whatever its own expression would have said.
        except Exception as exc:
            fine, detail = False, exc if isinstance(detail, str) and not detail else f"{type(exc).__name__}: {exc}, raised while this case was evaluated on: {detail!r}"  # What the case was given stays in the report beside what it raised: a refusal text or a record is not lost behind the error it caused.
        print(("ok  " if fine else "RED ") + name + ("" if fine else f": {type(detail).__name__}: {detail}" if isinstance(detail, Exception) else f": {detail}"), flush=True)
        red.extend([] if fine else [name])
    def site(name, **how):  # A synthetic lab and the first admission on it: launch file, registry, and the arbiter or its refusal text. A lab that could not be made leaves that failure in all three places.
        made = tried(lab, root / name, **how)
        return (*made, admit(*made)) if isinstance(made, tuple) else (made, made, made)
    for name, (change, reason) in REFUSED.items():
        seen = site(name.replace(" ", "-"), **change)[2]
        check(f"refused before any effect: {name}", isinstance(seen, str) and reason in seen, seen)
    launch, state, first = site("good")
    check("admitted: the inflight marker is durable before any permit", lambda: isinstance(first, Admitted) and last_role(state) == "inflight", first)
    check("refused: a racing run under the profile lock", lambda: "chưa chứng nhận" in str(admit(launch, state)))
    with (native_id := (lambda: contextlib.nullcontext() if runner.WINDOWS else patched(runner.os, "geteuid", EUID)))():
        good, undone = tried(runner.fixture, root / "evidence-published"), tried(runner.fixture, root / "evidence-recovered", tamper="id")  # Real records of one timely publication and one affirmed recovery, as the native lifecycle stamped them. `bound` copies them under an arbiter's own run. Neither is taken as that evidence on its label: the two cases below hold each against the predicate and against the files themselves, and every later case that builds on one repeats the predicate on its own copy.
        note = lambda e, event, role: next(n for n in e["trace"] if (n["event"], n.get("role")) == (event, role))  # Finds one record; the controller's own summary of readiness has no role.
        check("evidence: the timely fixture is a publication with positive proof — the roles answered ready, the predicate itself says `published`, the record shown names the sealed object, and the published name holds exactly those bytes", lambda: good["outcome"] == runner.judge(good) == "published" and note(good, "ready", None)["fine"] is True and good["shown"] == dict(path=good["names"][0], **good["sealed"]) and runner.digest(Path(good["names"][0]).read_bytes()) == good["sealed"]["sha256"] == good["expected"], good)
        check("evidence: the tampered fixture is an affirmed recovery — the predicate itself says `recovered`, nothing was shown, the mocked observation is labelled, and neither name exists", lambda: undone["outcome"] == runner.judge(undone) == "recovered" and undone["shown"] is None and undone["mocked"] == ["tamper"] and not any(Path(name).exists() for name in undone["names"]), undone)
        print("  handoff receivers:", tried(lambda: dict(interpreter=runner.sys.executable, roots=good["roots"], receivers=good["receivers"])), flush=True)  # For the reader of the log only: where a launcher stood between (a virtual environment's redirector on Windows), a role's root is not the process that answered as it.
        check("handoff: each copy was given to, and acknowledged by, the very process that answered ready as that role and that the OS showed inside that role's own owned group", lambda: [give["reply"]["to"] for give in good["trace"] if give["event"] == "give"] == [good["receivers"][role] for role in ("recovery", "publisher")] and all(isinstance(good["receivers"][role], int) and good["receivers"][role] == note(good, "ready", role)["reply"]["pid"] == note(good, "adopt", role)["reply"]["pid"] for role in ("recovery", "publisher")), good)
        astray = tried(runner.fixture, root / "handoff-astray", stray="observer")  # Mocked misdirection, refused natively: the controller is made to name another role's proven process as the receiver of both handoffs.
        check("refused: a handoff addressed to a process outside the receiving role's own group — the OS's answer refuses it before the keeper gives any copy, no permit follows, and the keeper revokes the sealed object through the original", lambda: astray["outcome"] == runner.judge(astray) == "recovered" and len(astray["sealed"]) == 2 and astray["mocked"] == ["stray"] and not {"give", "adopt", "permit", "install"} & {entry["event"] for entry in astray["trace"]} and note(astray, "handoff", "recovery")["refused"] == astray["receivers"]["observer"] != astray["receivers"]["recovery"] and note(astray, "revoke", "keeper")["reply"].get("revoked") is True and not any(Path(name).exists() for name in astray["names"]), astray)
        short = tried(runner.fixture, root / "never-sealed", lead=2.9)  # Real: the cutoff is too near for the seal to be asked at all, so there is nothing to hand over or to dispose.
        check("recovered: a cutoff too near for any seal — nobody is given anything, no permit, the keeper affirms no disposal and held no object, and neither name exists", lambda: short["outcome"] == runner.judge(short) == "recovered" and short["sealed"] == {} and not {"handoff", "give", "adopt", "permit"} & {entry["event"] for entry in short["trace"]} and note(short, "revoke", "keeper")["reply"]["revoked"] is False and note(short, "close", "keeper")["reply"]["refs"] == [] and not any(Path(name).exists() for name in short["names"]), short)
        if not runner.WINDOWS:
            (wdir := root / "worker-region").mkdir()
            worked = tried(runner.fixture, root / "evidence-worker", worker=dict(region=str(wdir)))
            check("evidence: a POSIX fixture with a worker closes its region and publishes", lambda: worked["outcome"] == runner.judge(worked) == "published" and "region" in note(worked, "released", None)["refs"], worked)
    timed, lost = runner.CASES["compound-800"], lambda **seen: runner.premise(timed[0], timed[1], dict(dict(sealed=dict(id="i", sha256="s"), trace=[dict(event="permit")], held=["publisher.ack"]), **seen))  # Synthetic records, no lifecycle: only the rule that names the phase. The matrix below applies it to every native case.
    check("precondition (synthetic records): a timing case counts only with its seal, its permit and its hold observed; with one of them missing its label is refused under the phase that was lost", lambda: [lost(), lost(sealed={}), lost(trace=[]), lost(held=[])] == [None, "seal", "handoff", "hold"] and lost(held=[], trace=[dict(event="permit"), dict(event="holding", n=2, role="witness", reply=None)]).startswith("hold, the witness gave no answer in time at observations [2]") and [runner.unfinished(dict(trace=[dict(event="close", n=1, role="keeper", reply=None), *rest])) for rest in ([], [dict(event="stopped", n=2, role="keeper", reply=dict(gone=False))], [dict(event="stopped", n=2, role="keeper", reply=dict(gone=True)), dict(event="close", n=3, role="keeper", reply=None), dict(event="released", n=4, closed=[True, None])])] == [None, "stopped (keeper), observation 2", "released (None), observation 4"])  # wp1685 r2 g3, still synthetic: a hold the witness never answered for is named as that and stays lost; and the reader's pointer names the first step left unfinished once the stops began (an unanswered request before them, or to a role already stopped, is none).
    broken = {"a healthy label without records": (good, lambda e: e.update(trace=[])), "a missing confirmation": (good, lambda e: e["trace"].remove(note(e, "read", "verifier"))), "a duplicate record": (good, lambda e: e["trace"].append(note(e, "held", "keeper"))), "a confirmation of another identity": (good, lambda e: note(e, "read", "verifier")["reply"].update(id=oid("00", runner.WINDOWS))), "a confirmation received at C-1 s": (good, lambda e: note(e, "read", "verifier").update(at=e["cutoff"] - runner.CONFIRM)), "an exit after the cutoff": (good, lambda e: e.update(exit_at=e["cutoff"] + 0.01)), "no observed exit": (good, lambda e: e.pop("exit_at")), "another run ID": (good, lambda e: e.update(run_id="another-run")), "another profile": (good, lambda e: e.update(profile="other")),
              "a recovery no contender affirmed": (undone, lambda e: note(e, "revoke", "recovery")["reply"].update(revoked=False)), "a recovery both contenders affirm": (undone, lambda e: e["trace"].append(dict(note(e, "revoke", "recovery"), role="keeper"))), "an absence observed at C-0.25 s": (undone, lambda e: note(e, "absent", "observer").update(at=e["cutoff"] - runner.TAIL)), "a stop that left a process": (undone, lambda e: note(e, "stopped", "keeper")["reply"].update(gone=False))}
    broken.update({"a launcher reference whose close failed": (good, lambda e: note(e, "released", None)["closed"].__setitem__(0, False)), "a launcher reference that is not on the list it closed": (good, lambda e: [note(e, "released", None)[key].pop(0) for key in ("refs", "closed")]), "a second claim after everything else": (good, lambda e: e["trace"].append(dict(note(e, "claim", None), at=e["trace"][-1]["at"]))), "no accepted claim": (good, lambda e: e["trace"].remove(note(e, "claim", None))), "a lost wrapper stop record": (good, lambda e: e["trace"].remove(note(e, "stopped", e["wrapper"]))), "a wrapper that is not among the declared holders": (good, lambda e: e.update(wrapper="another")), "no cutoff": (good, lambda e: e.update(cutoff=None)), "only one name of the publication directory": (undone, lambda e: e.update(names=e["names"][:1])),
                   "a final observation at C+4 s": (good, lambda e: note(e, "read", "observer").update(at=e["cutoff"] + 4.0)), "an issued stage its custodian never released": (good, lambda e: e["trace"].insert(e["trace"].index(note(e, "seal", "keeper")), dict(event="stage", role="keeper" if runner.WINDOWS else "namespace", at=note(e, "seal", "keeper")["at"], reply=dict(path=str(Path(e["stage_in"], *[f"packet-loop-{'0' * 32}"] * runner.WINDOWS, "stage")), identity=oid("00", runner.WINDOWS))))), "a recovery through a handoff that was never acknowledged": (undone, lambda e: note(e, "adopt", "recovery")["reply"].update(id=oid("00", runner.WINDOWS))), "a disposition asked before publisher and verifier were seen gone": (undone, lambda e: note(e, "revoke", "recovery").update(at=note(e, "stopped", "publisher")["at"] - 0.01)),
                   "another deadline than the one fixed at admission": (good, lambda e: e.update(deadline=e["deadline"] + 1.0)), "a lost observation: a gap in the numbering": (good, lambda e: e["trace"].remove(note(e, "give", "keeper"))), "an inserted observation: a numbering that repeats": (good, lambda e: e["trace"].insert(1, dict(note(e, "give", "keeper")))), "observations whose numbering is out of order": (good, lambda e: e["trace"].reverse()), "a handoff acknowledged by another process than the proven receiver": (good, lambda e: note(e, "adopt", "publisher")["reply"].update(pid=-1)), "a handoff to a role whose receiver was never proven": (good, lambda e: e["receivers"].pop("recovery")), "a keeper whose close was never answered": (good, lambda e: note(e, "close", "keeper").update(reply=None)), "a keeper reference whose close failed": (undone, lambda e: note(e, "close", "keeper")["reply"]["closed"].append(False))})
    place, stg = str(Path(good["stage_in"], *[f"packet-loop-{'0' * 32}"] * runner.WINDOWS, "stage")), oid("5A", runner.WINDOWS)
    issued = [dict(event=event, role=role, reply=dict(reply, seq=1)) for event, role, reply in (("stage", "keeper", dict(path=place, identity=stg)), ("seal-stage", "keeper", dict(custody="sealed", identity=stg, members=3, inventory=D64)), ("release", "keeper", dict(custody="gone", identity=stg, inventory=D64)), ("absent", "observer", dict(path=place, absent=True, note="vắng")))]
    def staged(*records, more=()):  # Where the controller makes them: the custody records before the payload is sealed, the lookup after the observer's read.
        old, new = bytes.fromhex(good["hex"]), payload(R1)
        whole = json.loads(json.dumps(good).replace(old.hex(), new.hex()).replace(runner.digest(old), runner.digest(new)))
        trace, seal, read = whole["trace"], whole["trace"].index(note(whole, "seal", "keeper")), whole["trace"].index(note(whole, "read", "observer")) + 1
        early, late = [[dict(entry, at=trace[place]["at"]) for entry in records if (entry["event"] == "absent") is seen] for place, seen in ((seal, False), (read, True))]
        return level(whole, [*trace[:seal], *early, *trace[seal:read], *late, *trace[read:], *more])
    check("unconfirmed: an issued stage without exactly one seal, one release and one observed absence, or reported retained; with all three it is published", lambda: staged(*issued) == "published" and {staged(*issued[:index], *issued[index + 1:]) for index in (1, 2, 3)} | {staged(*issued, again) for again in (*issued, dict(event="retained"))} | {staged(*issued, more=[dict(again, at=0.0)]) for again in issued} == {"unconfirmed"})
    proof = tried(bound, first, good)
    check("unconfirmed: a cutoff beyond the deadline fixed at admission; the same records at that deadline are published", lambda: [runner.judge(dict(proof, deadline=proof["cutoff"] - shift)) for shift in (0.0, 0.01)] == ["published", "unconfirmed"])
    check("provisional: the complete in-window records of a timely confirmed run settle no further than `settling`", lambda: settled(first, proof) == "settling", proof)
    check("refused: a new run while the last verdict is only provisional", lambda: "chưa chứng nhận" in str(admit(launch, state)))
    check("blocked: a confirmation that names another run writes nothing", lambda: not returned(first, state, proof, run="0" * 32) and last_role(state) == "settling")
    check("healthy reuse: the complete in-window records of a timely confirmed run leave the profile available", lambda: returned(first, state, proof) and completed(first, state, proof))  # Only through the caller's chain: `available`, `chot`, `xac` with `xong`, and `ket`, each before that run's cutoff; then admission from disk.
    again = admit(launch, state)  # Admitted again, then a run that never settles, as after a crash.
    check("refused: restart after inflight", lambda: isinstance(again, Admitted) and "inflight" in str(admit(launch, state)), again)
    last = {}
    def row(name, base, breach):  # One breach in otherwise complete evidence. Bound to this row's own run, the unbroken records must first be healthy by the predicate itself: a row is never counted as refused merely because its base evidence already was.
        launch, state, admitted = last["site"] = site(name.replace(" ", "-").replace(":", ""))
        if not isinstance(admitted, Admitted):  # A lab that could not be made, or an admission that was refused, is this row's own failure and is reported as it was, not as whatever the steps below would raise on it.
            raise ValueError(f"precondition: no admitted run on this row's lab; no breach was measured: {type(admitted).__name__}: {admitted}")
        evidence = bound(admitted, base)
        if base["outcome"] not in runner.HEALTHY or runner.judge(evidence) != base["outcome"]:
            raise ValueError(f"precondition: the unbroken evidence is {base['outcome']} and judged {runner.judge(evidence)}; no breach was measured")
        breach(evidence)
        if "numbering" not in name:  # Whatever a breach removed, copied or added is numbered afresh, so that each row is refused for its own reason and never for a gap it left.
            evidence["trace"] = [dict(entry, n=index) for index, entry in enumerate(evidence["trace"], 1)]
        verdict = settled(admitted, evidence)
        return verdict == "suspended" and "HONG" in str(admit(launch, state))
    for name, (base, breach) in broken.items():  # Each breaks one thing in otherwise complete evidence: the ledger must not admit a new run on any of them.
        check(f"suspended: {name}; the old pin with a fresh run stays refused", lambda: row(name, base, breach))
    launch, state, admitted = last["site"]  # The lab of the last suspension: its ledger ends with `suspended`.
    fresh_pin = tried(state.candidate)
    check("refused: an approval citing the recorded incident while the registry is still suspended", lambda: (state.approve(fresh_pin), isinstance(admit(launch, state), str))[1])  # The owner approved a new generation; the operator has not installed it: nothing is admitted.
    stale = tried(lambda: [str(tried(state.ledger().cap_ban, (state.approve(candidate), candidate)[1])) for candidate in (state.candidate(incident=0), state.candidate(the_he=7), state.candidate(so_id="DIR-9"))])  # Approvals whose generation, incident or ledger identity are not the ones measured under the lock.
    check("refused: a restored registry and an approval that do not carry the same recorded incident", lambda: all("lech;" in seen for seen in stale) and isinstance(admit(launch, state), str), stale)
    def requalified():
        candidate = state.candidate()
        state.approve(candidate)
        state.ledger().cap_ban(candidate)
        fresh = admit(launch, state)
        proof = bound(fresh, undone)
        return isinstance(fresh, Admitted) and settled(fresh, proof) == "settling" and returned(fresh, state, proof) and completed(fresh, state, proof)
    check("requalified: registry restored with the marker under a new owner-approved digest that cites it; a new run is admitted and settles healthy", requalified)  # Healthy only once that run's chain is complete, under the generation the new approval installed.
    launch, state, late = site("late-settlement")  # The same complete records, proven complete by the predicate first; but the decision itself falls 4 s behind the cutoff.
    check("blocked: a settlement decided after the cutoff never returns the profile, and a fresh run stays refused", lambda: runner.judge(proof := bound(late, good)) == "published" and settled(late, proof, late=5.0) != "settling" and isinstance(admit(launch, state), str), late)
    launch, state, slow = site("late-confirmation")  # Settled in time, but the caller sees the launcher gone only at the cutoff itself.
    check("blocked: a confirmation at the run's cutoff writes nothing, and a fresh run stays refused until requalification", lambda: settled(slow, proof := bound(slow, good)) == "settling" and not returned(slow, state, proof, late=0.15) and last_role(state) == "muon" and isinstance(admit(launch, state), str), slow)
    launch, state, stuck = site("stalled-confirmation")  # Asked in time, but the clock stands past the cutoff from the moment the entry is flushed: its write came back too late.
    check("blocked: a confirmation whose last write completes only after the run's cutoff is taken back to a suspension, and a fresh run stays refused", lambda: settled(stuck, proof := bound(stuck, good)) == "settling" and not returned(stuck, state, proof, hook=lambda fs, name: setattr(state.clock, "t", proof["cutoff"] + 2.0)) and last_role(state) == "muon" and isinstance(admit(launch, state), str), stuck)
    def spoken():  # A real pipe or socket of this host. The peer sends two requests and is gone without reading anything.
        name = f"{time.time_ns():032x}"
        with contextlib.nullcontext() if runner.WINDOWS or EUID() == 0 else patched(runner.os, "chown", lambda p, u, g: CHOWN(p, u, -1)):
            channel = runner.Channel(root / "kenh", name, None if runner.WINDOWS else EUID())
        lines = b'{"op": "hello"}\n{"op": "abandon"}\n'
        if runner.WINDOWS:
            from multiprocessing.connection import Listener
            with Listener(rf"\\.\pipe\{channel.name}", family="AF_PIPE") as server, server.accept() as link:
                link.send_bytes(lines)
        else:
            with runner.socket.socket(runner.socket.AF_UNIX) as link:
                link.connect(channel.name)
                link.sendall(lines)
        end = time.monotonic() + 20
        while not channel.ended and time.monotonic() < end:
            time.sleep(0.01)
        return channel.ended, [channel.lines.get_nowait()["op"] for _ in range(channel.lines.qsize())]
    heard_all = tried(spoken)
    check("channel: once the peer is gone, every request it sent is in the queue and the reading thread says so", heard_all == ("whole", ["hello", "abandon"]), heard_all)
    fresh = dict(nonce="n", expires=runner.now() + 60, claims=0)
    claims = [runner.claim(fresh, "n", 1, 1), runner.claim(fresh, "n", 1, 1), runner.claim(dict(fresh, claims=0), "x", 1, 1), runner.claim(dict(fresh, claims=0), "n", 2, 1), runner.claim(dict(fresh, claims=0, expires=0), "n", 1, 1)]
    check("grant: one claim by the expected peer before expiry; replay, other nonce, other peer and expiry are refused", claims == [True, False, False, False, False], claims)
    if runner.WINDOWS:  # Native keeper custody on inert files. (On WSL2 the custodian is the provisioner's mount, which only `run` reaches.)
        stranger = lambda stage: (stage / "stranger").write_bytes(b"nobody's")
        kept = lambda sealed, released, left, held: "retained" in released.get("error", "") and left == held  # The release refused, and the stage holds exactly what it held before.
        unsealed = lambda sealed, *rest: "retained" in sealed.get("error", "") and kept(sealed, *rest)
        def twin(stage):  # Equal bytes under another object at the member's own name. The recorded member is first moved out of the stage, and the copy then takes a name that is free: nothing is renamed over an existing file, which Windows refuses for as long as anything else still has that file open (a scanner that has just seen it written is enough, and that refusal is what this setup used to meet now and then). Then the setup shows what it made, on the stage itself: the same bytes, and another object ID than the one the writer recorded. A setup that cannot show both fails as itself.
            recorded = writer.member_id((stage / "member").stat())
            (stage / "copy").write_bytes(b"member")
            (stage / "member").replace(stage.parent / "member-recorded")
            (stage / "copy").replace(stage / "member")
            if (stage / "member").read_bytes() != b"member" or writer.member_id((stage / "member").stat()) == recorded:
                raise OSError("setup: the member's name does not hold equal bytes under another object ID")
        rounds = {"sealed and removed: the keeper finds exactly what the writer recorded, answers typed for three members, then removes those and the root": ({}, lambda sealed, released, left, held: (sealed.get("custody"), sealed.get("members"), released, left) == ("sealed", 3, dict(custody="gone", identity=sealed.get("identity"), inventory=sealed.get("inventory")), None)), "retained: a stranger present before the seal": (dict(before=stranger), unsealed), "retained: a nested member whose bytes changed under the same object": (dict(before=lambda stage: (stage / "nested" / "inner").write_bytes(b"other")), unsealed), "retained: equal bytes under another object ID": (dict(before=twin), unsealed),
                  "retained: a nested directory replaced by another object around the same member object and bytes": (dict(before=lambda stage: ((stage / "nested" / "inner").replace(stage / "inner"), (stage / "nested").rmdir(), (stage / "nested").mkdir(), (stage / "inner").replace(stage / "nested" / "inner"))), unsealed), "retained: a member first seen after the seal": (dict(after=stranger), lambda sealed, *rest: sealed.get("custody") == "sealed" and kept(sealed, *rest)), "undone: a failed writer's partial stage, released on its ledger without a seal": (dict(seal=False), lambda sealed, released, left, held: (released.get("custody"), released.get("inventory"), left) == ("gone", None, None)), "retained: members with neither seal nor ledger are nobody's to remove": (dict(seal=False, ledger=False), kept)}
        for index, (name, (how, fine)) in enumerate(rounds.items()):
            seen = tried(custody, root / f"custody-{index}", **how)
            check(f"custody {name}", lambda: fine(*seen), seen)
        rights = tried(lambda: [note(good, "ready", role)["reply"] for role in (*runner.READERS, "worker")])  # What the three lowered roles of the timely publication above answered, each asked by the OS of its own token.
        check("rights, measured natively: the lowered worker probe wrote in its labelled region, and the OS denied it and both lowered readers each write right on the publication directory", lambda: good["zone"] is True and rights[2]["wrote"] is True and [reply["denied"] for reply in rights] == [[True] * len(runner.WRITES) * cells for cells in (2, 2, 1)], rights)  # A reader has two cells here, the publication directory and the worker's own region: what the worker may write, a reader may not.
        tried((root / "unlabelled").mkdir)  # Two negative controls of that measurement, each held to its own cause and not to the label `not_ready` alone: a region the launcher did not label, where only the worker's write fails; and a guarded directory that is the labelled region itself, where the worker is not denied while a reader still is.
        bare = tried(runner.fixture, root / "rights-region", worker=dict(region=str(root / "unlabelled")))
        check("not ready: a worker region that is not labelled for the lowered worker", lambda: bare["outcome"] == "not_ready" and (answer := note(bare, "ready", "worker")["reply"])["wrote"] is not True and answer["denied"] == [True] * len(runner.WRITES), bare)
        loose = tried(runner.fixture, root / "rights-guard", worker=dict(region=str(root / "rights-guard-work"), guard=[str(root / "rights-guard-work")]))
        check("not ready: a guarded directory a lowered role can write", lambda: loose["outcome"] == "not_ready" and (answer := note(loose, "ready", "worker")["reply"]["denied"])[:len(runner.WRITES)] == [True] * len(runner.WRITES) and not all(answer[len(runner.WRITES):]) and note(loose, "ready", "verifier")["reply"]["denied"] == [True] * len(runner.WRITES) * 3, loose)
    with native_id():
        check("native lifecycle matrix (raw case logs above)", lambda: runner.qualify(root / "lifecycle") == 0)
    print(f"{len(red)} red {red}; reached {reached[0]} cases")
    ledger = chon(MANIFEST)  # The health ledger cases too, after the inherited ones; `runner.qualify` is not needed again.
    return 1 if red or ledger else 0
def p5_queue(path, idle_timeout=60.0):
    """Serve one simulated health ledger over a JSONL queue file, replying one JSON line per command on stdout."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    qpath, pos, lab, run_ref = Path(path), 0, Lab(C=100.0, D=5.0, H=60.0), [None]
    last_role_p5 = lambda: "" if lab.max_seq() <= lab.pin()["incident"] else f"{runner.role_of(json.loads(bytes(en.raw)) if en.raw.startswith(b'{') else {}) or 'muc'}(rach)" if (en := lab.last()).torn else runner.role_of(en.data)
    def apply(req):
        op, eff, tam = req.get("op"), req.get("effect") or [], req.get("tam") or "ok"
        if op in ("close", "init"):
            _ = op == "init" and (setattr(lab, "C", float(req.get("C", 100.0))), setattr(lab, "D", float(req.get("D", 5.0))), setattr(lab, "H", float(req.get("H", 60.0))))
            return {"closed": True} if op == "close" else {"ok": True}
        if op == "status":
            ben = [lab.entry(seq).data for seq in range(1, lab.max_seq() + 1) if lab.entry(seq).data and lab.entry(seq).data.get("kind") == "ben"]
            return {"argv": getattr(lab, "argv", []), "moc": ben[-1]["moc_truoc_chot"] if ben else "", "last": last_role_p5(), "admission": "khoe" if lab.verdict() == "khoe" else "chan"}
        if op == "that":
            _ = req["args"][0] == "run" and run_ref.__setitem__(0, req["args"][req["args"].index("--run") + 1])
            rc, lines, end = that(lab, req["args"], float(req["t"]), req["ca"])
            return {"rc": rc, "lines": lines, "t": end}
        if op == "tam-dung":
            given, (values, extra) = req.get("args") or [], runner.options((req.get("args") or [])[1:], runner.COMMANDS["tam-dung"])
            if given[:1] != ["tam-dung"] or values is None or extra or set(values) != {"--run"}:
                return {"tam": "doi-so-la"}
            asked, last = values["--run"], lab.last() if lab.max_seq() > lab.pin()["incident"] else None
            if not last or last.torn or runner.role_of(last.data) in ("suspended", "muon"):
                return {"tam": "da-chan" if (last and (last.torn or runner.role_of(last.data) in ("suspended", "muon"))) else "khong-them"}
            if tam in ("loi-truoc", "loi-sau"):
                _ = tam == "loi-sau" and lab.forge("suspended", asked, marked=False, ly_do="tam-dung")
                return {"tam": tam}
            return {"tam": lab.ledger().tam_dung(asked)[0]}
        run = req.get("run") or run_ref[0] or R1
        run_ref[0] = run
        rt_t = min(33.0, lab.H - 3.0)
        eff_fn = {"inflight": lambda: lab.admit(run, t=10.0), "settling": lambda: lab.settle(run, t=min(30.0, lab.H - 10.0)), "available": lambda: lab.confirm(run, t=min(31.0, lab.H - 5.0)), "ben": lambda: lab.chot(run, t=min(32.0, lab.H - 4.0), tick=min(30.5, lab.H - 9.0)), "xac": lambda: lab.xac(run, t=min(40.0, lab.H - 2.0), slip=lab.slip(run, ticks=(rt_t, rt_t + 0.5, rt_t + 1.0, rt_t + 2.0))), "ket": lambda: lab.ket(run, t=min(45.0, lab.H - 1.0)), "ket(rach)": lambda: lab.forge("ket", run, marked=False, muc=(xg := lab.last()).seq, muc_sha256=runner.digest(xg.raw), muc_id=xg.id, bien_nhan_cuoi=lab.slip_end(run))}
        _ = [eff_fn[it]() if it in eff_fn else lab.forge(it, run, ly_do="gia-lap") for it in eff if it in eff_fn or it in ("muon", "suspended")]
        return {"ok": True, "last": last_role_p5()}
    buf, last_cmd = b"", time.monotonic()
    while True:
        if qpath.is_file():
            with open(qpath, "rb") as stream:
                stream.seek(pos)
                chunk = stream.read()
                pos += len(chunk)
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                if not line.strip():
                    continue
                last_cmd = time.monotonic()
                req = json.loads(line.decode("utf-8"))
                try:
                    reply = dict(seq=req.get("seq"), **apply(req))
                except Exception as exc:
                    reply = dict(seq=req.get("seq"), error=f"{type(exc).__name__}: {exc}")
                print(json.dumps(reply, ensure_ascii=False), flush=True)
                if req.get("op") == "close":
                    return 0
        if time.monotonic() - last_cmd >= idle_timeout:
            print(f"p5-queue idle timeout ({idle_timeout}s) without command", file=sys.stderr, flush=True)
            return 1
        time.sleep(0.005)
if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("--p5-queue", "--chon"):
        raise SystemExit(p5_queue(sys.argv[2]) if sys.argv[1] == "--p5-queue" else chon([n for n in sys.argv[2].split(",") if n]))
    raise SystemExit((print(f"đối số lạ: {sys.argv[1:]}", flush=True) or 2) if len(sys.argv) > 1 else main())
