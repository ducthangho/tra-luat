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
    runner.os.geteuid = lambda: 0  # Mocked: the synthetic lab is "run" by the administrative identity. No privileged call is reached here.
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
    """Mocked binding of real fixture records to an admitted run: its run ID, ledger key and run deadline C − D, an exit inside the cutoff, and the wrapper role of this platform as a declared holder seen stopped under the next observation number. Only a supervised lab run produces these for real."""
    text = json.dumps(base)
    if base.get("outcome") == "published":  # The receipt names its run inside the sealed bytes: the fixture's own payload is replaced by one that names this run, with its digest, everywhere at once.
        data = json.dumps(dict(run_id=admitted.run_id)).encode()
        text = text.replace(base["hex"], data.hex()).replace(base["sealed"]["sha256"], runner.digest(data))
    evidence = json.loads(text)
    role = "wrapper" if runner.WINDOWS else "namespace"
    evidence["trace"].append(dict(event="stopped", role=role, n=len(evidence["trace"]) + 1, at=round(evidence["cutoff"] - 0.4, 4), reply=dict(gone=True, running=0, holding=[], released=[])))
    evidence["holders"].append(role)
    evidence.update(run_id=admitted.run_id, profile=admitted.key, deadline=admitted.deadline, exit_at=float(round(evidence["cutoff"] - 0.5, 4)), wrapper=role)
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
    def evidence(self, run, luc=10.0, cutoff=None, wrapper=None):
        """A synthetic idle evidence E the one predicate `judge` accepts, bound to this run: every observation after admission, the exit after them, the cutoff H."""
        role = wrapper or ("wrapper" if self.fs.platform == "windows" else "namespace")
        names, holders = ["/sim/receipt.json", "/sim/receipt.tmp"], sorted({*runner.ROLES, role})
        notes = [dict(event="ready", role=who, reply=dict(role=who)) for who in runner.ROLES]
        notes.append(dict(event="ready", fine=True, owned=True, readers="same principal: fixture only"))
        notes.append(dict(event="close", role="keeper", reply=dict(closed=[])))
        notes += [dict(event="stopped", role=who, reply=dict(gone=True, running=0, holding=[], released=[])) for who in holders]
        notes += [dict(event="absent", role="observer", reply=dict(path=name, absent=True)) for name in names]
        notes.append(dict(event="released", closed=[True]))
        trace = [dict(note, n=index, at=round(luc + 0.5 + 0.1 * index, 4)) for index, note in enumerate(notes, 1)]
        return dict(trace=trace, cutoff=self.H if cutoff is None else cutoff, sealed={}, expected=None, names=names, holders=holders, receivers={}, roots={}, exit_at=float(round(trace[-1]["at"] + 0.1, 4)), run_id=run, profile=KEY, deadline=self.C - self.D, wrapper=role, outcome="idle")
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
    """Twelve evidences that `judge` holds healthy (or that only a hand-made ledger can carry), each wrong in exactly one row of table E."""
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
        "mốc quan sát ngoài": (edit(at(summary, 100.5)), None),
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
        if row in ("E.wrapper", "E.exit_at", "mốc quan sát ngoài"):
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
    cycle.names, cycle.publish_started, cycle.common = ["/sim/receipt.json", "/sim/receipt.tmp"], False, dict(dir_id="D1")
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
REF, CHA = "0A" * 24, "0C" * 24
def payload(run):
    return json.dumps(dict(cleanup=True, run_id=run)).encode()
def published(lab, run, change=None):
    """The synthetic idle evidence turned into one complete publication; `change` edits it before it is numbered."""
    E, data = lab.evidence(run), payload(run)
    sealed, kinds = dict(id=REF, sha256=runner.digest(data)), lambda event: [entry for entry in E["trace"] if entry["event"] == event]
    E.update(trace=[*kinds("ready"), dict(event="seal", role="keeper", reply=dict(sealed, dir=CHA)), *(dict(event="adopt", role=who, reply=dict(id=REF, pid=pid)) for who, pid in (("recovery", 1), ("publisher", 2))), dict(event="permit"), dict(event="install", role="publisher", reply=dict(installed=True)), dict(event="read", role="verifier", reply=dict(sealed)), dict(event="held", role="keeper", reply=dict(id=REF)),
        dict(event="read", role="observer", reply=dict(sealed, hex=data.hex())), dict(event="close", role="keeper", reply=dict(closed=[True, True])), *kinds("stopped"), *kinds("released")], sealed=sealed, expected=sealed["sha256"], receivers=dict(recovery=1, publisher=2), hex=data.hex(), dir_id=CHA, outcome="published")
    if change:
        change(E)
    E["trace"] = [dict(entry, n=index, at=round(10.5 + 0.05 * index, 4)) for index, entry in enumerate(E["trace"], 1)]
    E["exit_at"] = float(round(E["trace"][-1]["at"] + 0.1, 4))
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
            ("seal.id", lambda E: of(E, "seal", "keeper")["reply"].update(id="0B" * 24), {"giao.id"}), ("seal.dir", lambda E: of(E, "seal", "keeper")["reply"].update(dir="0B" * 24), {"giao.parent"}),
            ("seal.sha256", lambda E: of(E, "seal", "keeper")["reply"].update(sha256="e" * 64), {"giao.sha256"}), ("E.hex", lambda E: E.update(hex=other), {"giao.bytes", "giao.hex"}),
            ("observer.id", lambda E: of(E, "read", "observer")["reply"].update(id="0B" * 24), {"settling.id"}), ("observer.hex", lambda E: of(E, "read", "observer")["reply"].update(hex=other), {"settling.bytes", "settling.sha256"}),
            ("dir_id", lambda E: E.update(dir_id="0B" * 24), {"settling.parent"}), ("observer.sha256", lambda E: of(E, "read", "observer")["reply"].update(sha256="e" * 64), set()),
            ("verifier", lambda E: of(E, "read", "verifier")["reply"].update(id="0B" * 24, sha256="e" * 64), set()), ("sealed", lambda E: E["sealed"].update(id="0B" * 24, sha256="e" * 64), set()), ("expected", lambda E: E.update(expected="e" * 64), set())):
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
    only("observer đọc định danh khác", lambda E: of(E, "read", "observer")["reply"].update(id="0B" * 24))
    only("observer báo SHA-256 khác", lambda E: of(E, "read", "observer")["reply"].update(sha256="e" * 64))
@case("tc-bg-sai-cha")
def _():
    only("keeper niêm ở thư mục khác", lambda E: E.update(dir_id="0D" * 24))
    only("không ai nêu thư mục", lambda E: (E.update(dir_id=None), of(E, "seal", "keeper")["reply"].update(dir=None)))
    only("vai khác trả lời seal", lambda E: of(E, "seal", "keeper").update(role="publisher"))  # The answer of another role is not the keeper's.
    only("keeper trả lời seal hai lần", lambda E: E["trace"].insert(E["trace"].index(of(E, "seal", "keeper")) + 1, json.loads(json.dumps(of(E, "seal", "keeper")).replace(CHA, "0D" * 24))))  # Two answers to one seal: which directory it was is unknown.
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
    """`os` as the POSIX branch of the runner sees it, on either host: the calls that would need another identity, a process or a descriptor answer from here, everything else is the real module."""
    def __init__(self, uids):
        self.uids = uids
    def __getattr__(self, name):
        return getattr(os_real, name)
    def urandom(self, count):
        return b"\0" * count
    def stat(self, path, **more):
        return type("St", (), dict(st_uid=self.uids[int(str(path).split("/")[2])])) if str(path).startswith("/proc/") else os_real.stat(path, **more)
    chown = killpg = kill = lambda self, *_: None
    dup = lambda self, fd: 9
os_real = runner.os
REF16, CHA16 = "0A" * 16, "0C" * 16  # The width of an ID on the POSIX branch simulated here.
class World:
    """The simulated host of one run: one publication directory object, one receipt object, one channel script."""
    def __init__(self, tmp, run, how):
        self.tmp, self.run, self.how, self.made, self.starts, self.data, self.shown, self.ids, self.argv, self.replies, self.trace, self.asked = tmp, run, how, [], [], None, False, {}, None, [], [], None
    def created(self, path, *_):
        os_real.makedirs(path)
        handle = 100 + len(self.made)
        self.made.append(Path(path).name)
        self.ids[handle] = CHA16 if len(self.made) == 1 else "0E" * 16
        return handle
    def actor(self, role, argv=None, **options):
        world, pid = self, 50 + len(self.starts)
        self.starts.append(role)
        class Fake:
            job, late, signs, kin = 1, [], dict(exit=0), []
            process = type("P", (), dict(pid=pid, returncode=0, poll=lambda self: None, kill=lambda self: None))()
            left, family, member = (lambda self: 0), (lambda self: ([], True)), (lambda self, asked: asked)
            def ask(self, limit, op, **more):
                return world.answer(role, pid, op, more)
        runner.os.uids[pid] = (options.get("user") or 0)
        return Fake()
    def answer(self, role, pid, op, more):
        sha = self.data and runner.digest(self.data)
        self.argv = more.get("argv") or self.argv
        if op == "seal":
            self.data = bytes.fromhex(more["data"])
            return dict(id=REF16, sha256=runner.digest(self.data), dir=more["dir_id"])
        if op == "ready":
            return dict(role=role, pid=pid, wrote=role == "worker" or None, denied=[True] * len(runner.WRITES) * len(runner.cells(role, more)) if role in runner.LOWERED else None)
        if op == "install":
            self.shown = True
        return {"loaded": dict(pid=pid), "enter": dict(pid=77, principal="p"), "give": dict(handle=7, to=more.get("pid")), "adopt": dict(id=REF16, pid=pid), "held": dict(id=REF16, pid=pid), "install": dict(installed=True), "read": dict(id=REF16, sha256=sha, **(dict(hex=self.data.hex()) if more.get("whole") else {})) if self.data else None,
                "close": dict(closed=[True, True] if self.data else []), "absent": dict(path=more.get("path"), absent=True)}.get(op)
    def channel(self, *_):
        lines, hello = runner.queue.Queue(), dict(op="hello", nonce="00" * 16)
        publish = dict(op="publish", data=payload(R3 if self.how == "run-khac" else self.run).hex(), cutoff=60.0)
        for line in (hello, dict(op="abandon", cutoff=60.0) if self.how == "idle" else publish):
            lines.put(line)
        return type("Kenh", (), dict(lines=lines, name="kenh", peer=(77, 1000), write=lambda _, data: self.replies.append(json.loads(data))))()
@contextlib.contextmanager
def host(lab, run, how="published"):
    """`runner.run` on this lab's ledger and clock, with everything below the OS boundary replaced. Every reading of the counter moves it by 0.1 ms."""
    def now():
        lab.clock.t += 0.0001
        return lab.clock.t
    with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
        world, lab.fs.path = World(tmp, run, how), "/sim/so"
        def judge(evidence, final=True, real=runner.judge):  # The real predicate; only the trace it was last asked about is kept, for the message of a red case.
            seen = real(evidence, final)
            if not final and world.asked is None:  # At the first question only: would the one missing observation, the observer's own read, have settled it?
                read = dict(event="read", role="observer", n=len(evidence["trace"]) + 1, at=evidence["trace"][-1]["at"], reply=dict(evidence["sealed"], hex=world.data.hex()))
                world.trace, world.asked = list(evidence["trace"]), real(dict(evidence, trace=[*evidence["trace"], read], hex=world.data.hex()), final)
            return seen
        config = dict(du_tru_giay=lab.D, run_seconds=1000, store=tmp, uids=[1000, 1001], pwsh="pwsh")
        dead = set()
        def shut(handle):
            dead.add(handle)
            return True
        def identity(handle):
            if handle in dead:
                raise OSError(errno.EBADF, "handle đã đóng")
            return world.ids[handle]
        for name, value in dict(WINDOWS=False, judge=judge, os=FakeOs({}), now=now, created=world.created, Actor=world.actor, NativeFs=lambda *_: lab.fs, Channel=world.channel, shut=shut, identity=identity, qualified=lambda launch=None: (config, PROFILE, lab.pinned(), Path(tmp), None, lab.fs.pin[0])).items():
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
def through(how, C="100.000000"):
    lab = Lab(C=100.0, D=5.0, H=60.0)
    with host(lab, R1, how) as world:
        rc, out = heard(runner.main, "run", "--C", C, "--run", R1, "-HanGiay", "100")  # As W starts it.
    need(len(world.replies) == 2 and "region" in world.replies[0], f"chưa tới điểm đo: launcher trả lời {world.replies}; rc {rc}: {out}")
    return lab, world, rc, out
@case("tc-noi-published")
def _():
    lab, world, rc, out = through("published")
    lines, E = out.splitlines(), lab.last().data.get("E") or {}
    need(world.argv[-2:] == ["-HanGiay", "100"], f"đối số của W không tới wrapper: {world.argv[-2:]}")
    steps = [f"{note['event']}:{note.get('role')}" for note in world.trace if note["event"] in ("seal", "adopt", "permit", "install", "read", "held")]
    need("error" not in world.replies[1], f"publish bị từ chối: {world.replies[1].get('error')}; các bước đã có {steps}; thêm lượt đọc của observer thì {world.asked}")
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
@case("tc-loader-thu-muc-khac")
def _():
    need(Path(runner.__file__).resolve().parent == HERE, f"runner nạp từ {runner.__file__}")
    elsewhere = tempfile.mkdtemp(prefix="wp1685-loader-")
    done = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--chon", "tc-cap-dau"], cwd=elsewhere, capture_output=True, text=True, timeout=300, check=False)
    need(done.returncode == 0 and "ok  tc-cap-dau" in done.stdout, f"rc {done.returncode}: {done.stdout[-400:]} {done.stderr[-400:]}")
MANIFEST = """tc-ghi-ngan-roi-du tc-ghi-ngan-roi-0 tc-ghi-ngan-roi-loi tc-chet-giua-vong tc-fsync-tep-loi tc-fsync-thu-muc-loi
tc-fsync-ben-loi tc-dau-tren-handle-tao tc-dau-dat-muon-windows tc-dau-dong-som tc-dau-thu-tu
tc-dau-qua-cua-truoc-dau tc-dau-chet-truoc-dau tc-doc-lai-lech tc-ben-dau-sau-cua tc-ben-khong-xac
tc-operator-khong-xac tc-xac-sai-muc tc-admission-giua-ben-va-xac tc-xac-loi-rach tc-xac-loi-cua-truoc
tc-xac-loi-khong-xong tc-xac-loi-tam-dung-dat tc-xac-loi-khong-ket tc-xac-loi-suspended-rach tc-W-chet-truoc-ket
tc-ket-thieu-dau tc-ket-co-dau tc-ket-W-khong-ro tc-ket-treo tc-ket-sai tc-ket-lich-su-sai tc-ket-hai-lan
tc-xac-sau-dau-qua-H tc-xong-ghi-sau-H tc-xong-sai tc-xac-hai-lan tc-xac-lich-su-sai tc-bien-nhan
tc-bien-nhan-dung tc-xac-sai-run tc-ben-xac-operator tc-khoi-xac-W tc-run-trung tc-E-binding tc-E-binding-pha
tc-pha-settle-hien-hanh tc-pha-confirm-hien-hanh tc-pha-chot-hien-hanh tc-pha-xac-hien-hanh tc-pha-ket-hien-hanh
tc-pha-lich-su-thieu-xac tc-pha-sai-do-dai tc-tam-dung-da-chan tc-tam-dung-khong-them tc-tam-dung-run-cu-hop-le
tc-tam-dung-sau-xong tc-tam-dung-sau-ben tc-quyet-luc-lich-su tc-quyet-luc-qua-cutoff tc-seq-cap-trong-khoa
tc-incident-bo-vat-thu tc-chi-sai-prev tc-chi-sai-prev-id tc-goc-chuoi tc-prefix-1-2-ban-sao tc-prefix-1-7-ban-sao
tc-prefix-1-8-ban-sao tc-cat-duoi-co-bao-ve tc-cat-duoi-thieu-bao-ve tc-khoi-phuc-thu-muc-khac
tc-mat-so-sau-cap-dau tc-so-quay-lui tc-sao-luu-the-he-cu tc-cap-dau tc-phuc-hoi-so-trong tc-phuc-hoi-sau-muc-rach
tc-phuc-hoi-trong-khoa tc-record-cai-nguyen-van tc-record-giu-byte tc-record-lech-duoi-khoa tc-operator-chet-giua
tc-run-tron-chuoi tc-operator-khong-lien-incident tc-cap-do tc-cap-tiep tc-cap-tiep-so-quay-lui tc-so-key-on-dinh
tc-luoc-do-operator tc-cap-tiep-sau-run tc-cap-digest-lech tc-cap-the-he-sai tc-cap-incident-sai tc-cap-so-id-lech
tc-cap-profile-lech tc-xac-operator-khong-cua-H tc-muc-mo-ghi-duoc tc-muc-mo-xoa-duoc tc-muc-mo-ea-duoc
tc-thu-muc-doi-dacl-duoc tc-thu-muc-xoa-con-duoc tc-thu-muc-chi-them tc-thu-muc-them-con-duoc tc-thieu-co-a
tc-muc-thieu-co-i tc-vat-thu-unlink-duoc tc-vat-thu-rename-duoc tc-vat-thu-ghi-duoc tc-vat-thu-eacces
tc-rename-noreplace tc-vat-thu-con-lai tc-ten-la tc-dat-i-loi tc-khong-doi-ten tc-khoa-on-dinh tc-dua-admission
tc-settling-digest-sai tc-settling-judge-khac tc-profile-khac-pin tc-approval-khac-pin tc-run-khac tc-C-khac
tc-C-da-qua tc-C-qua-xa tc-D-thieu tc-run-sai-dang tc-D-tu-launch tc-qualified-truoc-D tc-cua-runner-C-tru-D
tc-H-theo-cutoff tc-cutoff-runner-min tc-cutoff-khong-request tc-khong-khoe-suspended tc-han-run-wrapper
tc-chot-sai-muc-cuoi tc-chot-qua-cua tc-chot-qua-cua-sau-fsync tc-xac-qua-cua-sau-fsync tc-xac-C-cong-4
tc-boot-id-khac tc-dong-ho-dung tc-dong-ho-nhay tc-cha-khong-dat tc-thieu-launch tc-thieu-record tc-sai-head
tc-sai-tree tc-sai-build
tc-bg-dong tc-bg-cung-do-dai-sai-byte tc-bg-hex-khac-luot-doc tc-bg-sai-id tc-bg-sai-cha tc-bg-run-trong-byte
tc-noi-published tc-noi-run-khac tc-loader-thu-muc-khac""".split()
MANIFEST_SHA256 = "af4ca53c9ee9912ec04a5149127400e7b3f8dd557a40f07d9915b89b171fe80b"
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
    good, undone = tried(runner.fixture, root / "evidence-published"), tried(runner.fixture, root / "evidence-recovered", tamper="id")  # Real records of one timely publication and one affirmed recovery, as the native lifecycle stamped them. `bound` copies them under an arbiter's own run. Neither is taken as that evidence on its label: the two cases below hold each against the predicate and against the files themselves, and every later case that builds on one repeats the predicate on its own copy.
    note = lambda e, event, role: next(n for n in e["trace"] if (n["event"], n.get("role")) == (event, role))  # Finds one record; the controller's own summary of readiness has no role.
    check("evidence: the timely fixture is a publication with positive proof — the roles answered ready, the predicate itself says `published`, the record shown names the sealed object, and the published name holds exactly those bytes", lambda: good["outcome"] == runner.judge(good) == "published" and note(good, "ready", None)["fine"] is True and good["shown"] == dict(path=good["names"][0], **good["sealed"]) and runner.digest(Path(good["names"][0]).read_bytes()) == good["sealed"]["sha256"] == good["expected"], good)
    check("evidence: the tampered fixture is an affirmed recovery — the predicate itself says `recovered`, nothing was shown, the mocked observation is labelled, and neither name exists", lambda: undone["outcome"] == runner.judge(undone) == "recovered" and undone["shown"] is None and undone["mocked"] == ["tamper"] and not any(Path(name).exists() for name in undone["names"]), undone)
    print("  handoff receivers:", tried(lambda: dict(interpreter=runner.sys.executable, roots=good["roots"], receivers=good["receivers"])), flush=True)  # For the reader of the log only: where a launcher stood between (a virtual environment's redirector on Windows), a role's root is not the process that answered as it.
    check("handoff: each copy was given to, and acknowledged by, the very process that answered ready as that role and that the OS showed inside that role's own owned group", lambda: [give["reply"]["to"] for give in good["trace"] if give["event"] == "give"] == [good["receivers"][role] for role in ("recovery", "publisher")] and all(isinstance(good["receivers"][role], int) and good["receivers"][role] == note(good, "ready", role)["reply"]["pid"] == note(good, "adopt", role)["reply"]["pid"] for role in ("recovery", "publisher")), good)
    astray = tried(runner.fixture, root / "handoff-astray", stray="observer")  # Mocked misdirection, refused natively: the controller is made to name another role's proven process as the receiver of both handoffs.
    check("refused: a handoff addressed to a process outside the receiving role's own group — the OS's answer refuses it before the keeper gives any copy, no permit follows, and the keeper revokes the sealed object through the original", lambda: astray["outcome"] == runner.judge(astray) == "recovered" and len(astray["sealed"]) == 2 and astray["mocked"] == ["stray"] and not {"give", "adopt", "permit", "install"} & {entry["event"] for entry in astray["trace"]} and note(astray, "handoff", "recovery")["refused"] == astray["receivers"]["observer"] != astray["receivers"]["recovery"] and note(astray, "revoke", "keeper")["reply"].get("revoked") is True and not any(Path(name).exists() for name in astray["names"]), astray)
    timed, lost = runner.CASES["compound-800"], lambda **seen: runner.premise(timed[0], timed[1], dict(dict(sealed=dict(id="i", sha256="s"), trace=[dict(event="permit")], held=["publisher.ack"]), **seen))  # Synthetic records, no lifecycle: only the rule that names the phase. The matrix below applies it to every native case.
    check("precondition (synthetic records): a timing case counts only with its seal, its permit and its hold observed; with one of them missing its label is refused under the phase that was lost", lambda: [lost(), lost(sealed={}), lost(trace=[]), lost(held=[])] == [None, "seal", "handoff", "hold"] and lost(held=[], trace=[dict(event="permit"), dict(event="holding", n=2, role="witness", reply=None)]).startswith("hold, the witness gave no answer in time at observations [2]") and [runner.unfinished(dict(trace=[dict(event="close", n=1, role="keeper", reply=None), *rest])) for rest in ([], [dict(event="stopped", n=2, role="keeper", reply=dict(gone=False))], [dict(event="stopped", n=2, role="keeper", reply=dict(gone=True)), dict(event="close", n=3, role="keeper", reply=None), dict(event="released", n=4, closed=[True, None])])] == [None, "stopped (keeper), observation 2", "released (None), observation 4"])  # wp1685 r2 g3, still synthetic: a hold the witness never answered for is named as that and stays lost; and the reader's pointer names the first step left unfinished once the stops began (an unanswered request before them, or to a role already stopped, is none).
    broken = {"a healthy label without records": (good, lambda e: e.update(trace=[])), "a missing confirmation": (good, lambda e: e["trace"].remove(note(e, "read", "verifier"))), "a duplicate record": (good, lambda e: e["trace"].append(note(e, "held", "keeper"))), "a confirmation of another identity": (good, lambda e: note(e, "read", "verifier")["reply"].update(id="00")), "a confirmation received at C-1 s": (good, lambda e: note(e, "read", "verifier").update(at=e["cutoff"] - runner.CONFIRM)), "an exit after the cutoff": (good, lambda e: e.update(exit_at=e["cutoff"] + 0.01)), "no observed exit": (good, lambda e: e.pop("exit_at")), "another run ID": (good, lambda e: e.update(run_id="another-run")), "another profile": (good, lambda e: e.update(profile="other")),
              "a recovery no contender affirmed": (undone, lambda e: note(e, "revoke", "recovery")["reply"].update(revoked=False)), "a recovery both contenders affirm": (undone, lambda e: e["trace"].append(dict(note(e, "revoke", "recovery"), role="keeper"))), "an absence observed at C-0.25 s": (undone, lambda e: note(e, "absent", "observer").update(at=e["cutoff"] - runner.TAIL)), "a stop that left a process": (undone, lambda e: note(e, "stopped", "keeper")["reply"].update(gone=False))}
    broken.update({  # r23: evidence the terminal predicate or the arbiter used to accept.
        "a launcher reference whose close failed": (good, lambda e: note(e, "released", None).update(closed=[False])),
        "a lost wrapper stop record": (good, lambda e: e["trace"].remove(note(e, "stopped", e["wrapper"]))),
        "a wrapper that is not among the declared holders": (good, lambda e: e.update(wrapper="another")),
        "no cutoff": (good, lambda e: e.update(cutoff=None)),
        "only one name of the publication directory": (undone, lambda e: e.update(names=e["names"][:1])),
        "a final observation at C+4 s": (good, lambda e: note(e, "read", "observer").update(at=e["cutoff"] + 4.0)),
        "an issued stage its custodian never released": (good, lambda e: e["trace"].append(dict(event="stage", role="keeper", at=e["cutoff"] - 3.5, reply=dict(identity="00")))),
        "a recovery through a handoff that was never acknowledged": (undone, lambda e: note(e, "adopt", "recovery")["reply"].update(id="00")),
        "a disposition asked before publisher and verifier were seen gone": (undone, lambda e: note(e, "revoke", "recovery").update(at=note(e, "stopped", "publisher")["at"] - 0.01)),
        "another deadline than the one fixed at admission": (good, lambda e: e.update(deadline=e["deadline"] + 1.0)),  # wp1685: the run record, then the numbering of observations.
        "a lost observation: a gap in the numbering": (good, lambda e: e["trace"].remove(note(e, "give", "keeper"))),  # Nothing below removes, copies or moves a record the predicate itself requires: only the numbering can refuse these three.
        "an inserted observation: a numbering that repeats": (good, lambda e: e["trace"].insert(1, dict(note(e, "give", "keeper")))),
        "observations whose numbering is out of order": (good, lambda e: e["trace"].reverse()),
        "a handoff acknowledged by another process than the proven receiver": (good, lambda e: note(e, "adopt", "publisher")["reply"].update(pid=-1)),  # wp1685 r2: the receiver of a handoff is a proven process, never a name.
        "a handoff to a role whose receiver was never proven": (good, lambda e: e["receivers"].pop("recovery")),
        "a keeper whose close was never answered": (good, lambda e: note(e, "close", "keeper").update(reply=None)),  # wp1685 r2 g3: a postcondition is its own completed record, not the stop that follows it.
        "a keeper reference whose close failed": (undone, lambda e: note(e, "close", "keeper")["reply"]["closed"].append(False)),
    })
    issued = [dict(event=event, role=role, reply=reply) for event, role, reply in (("stage", "keeper", dict(path="s", identity="i")), ("seal-stage", "keeper", dict(custody="sealed", identity="i", inventory="d")), ("release", "keeper", dict(custody="gone", inventory="d")), ("absent", "observer", dict(path="s", absent=True)))]  # Synthetic custody records of one stage, added to the real publication above inside C-3 s.
    staged = lambda *records: runner.judge(dict(good, trace=[dict(entry, n=index) for index, entry in enumerate([*good["trace"], *(dict(record, at=good["cutoff"] - runner.START - 0.5) for record in records)], 1)]))
    check("unconfirmed: an issued stage without exactly one seal, one release and one observed absence, or reported retained; with all three it is published", lambda: staged(*issued) == "published" and {staged(*issued[:index], *issued[index + 1:]) for index in (1, 2, 3)} | {staged(*issued, again) for again in (*issued, dict(event="retained"))} == {"unconfirmed"})
    check("unconfirmed: a cutoff beyond the deadline fixed at admission; the same records at that deadline are published", lambda: [runner.judge(dict(good, deadline=good["cutoff"] - shift)) for shift in (0.0, 0.01)] == ["published", "unconfirmed"])
    proof = tried(bound, first, good)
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
        rounds = {
            "sealed and removed: the keeper finds exactly what the writer recorded, answers typed for three members, then removes those and the root": ({}, lambda sealed, released, left, held: (sealed.get("custody"), sealed.get("members"), released, left) == ("sealed", 3, dict(custody="gone", inventory=sealed.get("inventory")), None)),
            "retained: a stranger present before the seal": (dict(before=stranger), unsealed),
            "retained: a nested member whose bytes changed under the same object": (dict(before=lambda stage: (stage / "nested" / "inner").write_bytes(b"other")), unsealed),
            "retained: equal bytes under another object ID": (dict(before=twin), unsealed),
            "retained: a nested directory replaced by another object around the same member object and bytes": (dict(before=lambda stage: ((stage / "nested" / "inner").replace(stage / "inner"), (stage / "nested").rmdir(), (stage / "nested").mkdir(), (stage / "inner").replace(stage / "nested" / "inner"))), unsealed),
            "retained: a member first seen after the seal": (dict(after=stranger), lambda sealed, *rest: sealed.get("custody") == "sealed" and kept(sealed, *rest)),
            "undone: a failed writer's partial stage, released on its ledger without a seal": (dict(seal=False), lambda sealed, released, left, held: (released, left) == (dict(custody="gone", inventory=None), None)),
            "retained: members with neither seal nor ledger are nobody's to remove": (dict(seal=False, ledger=False), kept),
        }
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
    check("native lifecycle matrix (raw case logs above)", lambda: runner.qualify(root / "lifecycle") == 0)
    print(f"{len(red)} red {red}; reached {reached[0]} cases")
    ledger = chon(MANIFEST)  # The health ledger cases too, after the inherited ones; `runner.qualify` is not needed again.
    return 1 if red or ledger else 0
def p5_queue(path, idle_timeout=60.0):
    """Serve one simulated health ledger over a JSONL queue file, replying one JSON line per command on stdout."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    qpath, pos, lab, run_ref = Path(path), 0, Lab(C=100.0, D=5.0, H=60.0), [None]
    def last_role_p5():
        if lab.max_seq() <= lab.pin()["incident"]:
            return ""
        entry = lab.last()
        if entry.torn:
            data = json.loads(bytes(entry.raw)) if entry.raw.startswith(b"{") else {}
            return f"{runner.role_of(data) or 'muc'}(rach)"
        return runner.role_of(entry.data)
    def apply(req):
        op, eff, tam = req.get("op"), req.get("effect") or [], req.get("tam") or "ok"
        if op == "close":
            return {"closed": True}
        if op == "init":
            h = float(req.get("H", 60.0))
            lab.C, lab.D, lab.H = float(req.get("C", 100.0)), float(req.get("D", 5.0)), h
            return {"ok": True}
        if op == "status":
            ben = [lab.entry(seq).data for seq in range(1, lab.max_seq() + 1) if lab.entry(seq).data and lab.entry(seq).data.get("kind") == "ben"]
            return {"argv": getattr(lab, "argv", []), "moc": ben[-1]["moc_truoc_chot"] if ben else "", "last": last_role_p5(), "admission": "khoe" if lab.verdict() == "khoe" else "chan"}
        if op == "that":
            if req["args"][0] == "run":
                run_ref[0] = req["args"][req["args"].index("--run") + 1]
            rc, lines, end = that(lab, req["args"], float(req["t"]), req["ca"])
            return {"rc": rc, "lines": lines, "t": end}
        if op == "tam-dung":
            given = req.get("args") or []
            values, extra = runner.options(given[1:], runner.COMMANDS["tam-dung"])
            if given[:1] != ["tam-dung"] or values is None or extra or set(values) != {"--run"}:
                return {"tam": "doi-so-la"}  # As `main` would: nothing is written.
            asked = values["--run"]
            last = lab.last() if lab.max_seq() > lab.pin()["incident"] else None
            if not last or last.torn or runner.role_of(last.data) in ("suspended", "muon"):
                return {"tam": "da-chan" if (last and (last.torn or runner.role_of(last.data) in ("suspended", "muon"))) else "khong-them"}
            if tam == "loi-truoc":
                return {"tam": "loi-truoc"}
            if tam == "loi-sau":
                lab.forge("suspended", asked, marked=False, ly_do="tam-dung")
                return {"tam": "loi-sau"}
            state, _ = lab.ledger().tam_dung(asked)
            return {"tam": state}
        run = req.get("run") or run_ref[0] or R1
        run_ref[0] = run
        for item in eff:
            if item == "inflight":
                lab.admit(run, t=10.0)
            elif item == "settling":
                lab.settle(run, t=min(30.0, lab.H - 10.0))
            elif item == "available":
                lab.confirm(run, t=min(31.0, lab.H - 5.0))
            elif item == "ben":
                lab.chot(run, t=min(32.0, lab.H - 4.0), tick=min(30.5, lab.H - 9.0))
            elif item == "xac":
                read_t = min(33.0, lab.H - 3.0)
                lab.xac(run, t=min(40.0, lab.H - 2.0), slip=lab.slip(run, ticks=(read_t, read_t + 0.5, read_t + 1.0, read_t + 2.0)))
            elif item == "ket":
                lab.ket(run, t=min(45.0, lab.H - 1.0))
            elif item == "ket(rach)":
                xong = lab.last()
                lab.forge("ket", run, marked=False, muc=xong.seq, muc_sha256=runner.digest(xong.raw), muc_id=xong.id, bien_nhan_cuoi=lab.slip_end(run))
            elif item in ("muon", "suspended"):
                lab.forge(item, run, ly_do="gia-lap")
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
    if len(sys.argv) == 3 and sys.argv[1] == "--p5-queue":
        raise SystemExit(p5_queue(sys.argv[2]))
    if len(sys.argv) == 3 and sys.argv[1] == "--chon":
        raise SystemExit(chon([name for name in sys.argv[2].split(",") if name]))
    if len(sys.argv) > 1:
        print(f"đối số lạ: {sys.argv[1:]}", flush=True)
        raise SystemExit(2)
    raise SystemExit(main())
