"""Fixture cases for the parser runner: admission and health on a synthetic lab with mocked OS observations, the grant, and the native lifecycle matrix.
Run `python -B packet_loop_parser_runner_test.py`: one line per case, raw lifecycle logs, exit 0 only when every case holds. Everything lives in one temporary
directory; no protected lab location, real profile, service or checkout file is read or written, and nothing printed here is an admission."""
import json
import tempfile
import time
from pathlib import Path

import packet_loop_markdown_stage as writer
import packet_loop_parser_runner as runner
runner.admin_only = lambda target, extra=(): "loose" not in str(target)  # Mocked defensive observation: only paths named "loose" are writable by others.
if not runner.WINDOWS:
    runner.os.geteuid = lambda: 0  # Mocked: the synthetic lab is "run" by the administrative identity. No privileged call is reached here.
MOCK = dict(platform="Windows-amd64", filesystem="NTFS:00000000:3") if runner.WINDOWS else dict(platform="Linux-x86_64", release="6.6.87.2-microsoft-standard-WSL2", filesystem="ext4:0000000000000000", checkout="uid:1000")  # Mocked observation of a supported host, so that these cases do not depend on where they run. A lab's own "observed" entry replaces parts of it for that lab only.
MOCK["source"] = ["c" * 40, "d" * 40]  # Mocked too: a readable commit and tree without uncommitted changes, whatever the state of the checkout these cases run from.
observe, runner.profile = runner.profile, lambda config, pinned: {**observe(config, pinned), **MOCK, **config.get("observed", {})}
REFUSED = {  # case: (what differs from the approved lab or from the supported host, text the refusal must carry)
    "wrong record hash": (dict(digest="0" * 64), "owner-confirmed digest"), "fixture-only output": (dict(record=dict(kind="fixture")), "fixture output"),
    "no audited receipts": (dict(record=dict(receipts=[])), "audited receipts"), "expired approval": (dict(record=dict(not_after=0)), "expired"),
    "other helper build": (dict(build={}), "['build']"), "other OS release": (dict(release="other"), "['release']"), "other filesystem": (dict(filesystem="other"), "['filesystem']"),
    "other provisioner rights": (dict(provisioner="other"), "['provisioner']"), "loose authority": ({}, "administrator-only"), "missing pin": (dict(unpin=True), "record.json"),
    "unreadable registry": (dict(state="{"), "unreadable"), "suspended registry": (dict(state='{"state": "suspended"}'), "suspended"), "other architecture, approved as observed": (dict(observed=dict(platform=MOCK["platform"].split("-")[0] + "-arm64")), "unsupported profile"),
    **({"removable exFAT volume, approved as observed": (dict(observed=dict(filesystem="exFAT:00000000:2")), "unsupported profile")} if runner.WINDOWS else {"kernel that is not WSL2": (dict(observed=dict(release="6.8.0-generic")), "unsupported profile"), "store on 9p": (dict(observed=dict(filesystem="9p")), "unsupported profile"), "one identity for both roles": (dict(uids=[1000, 1000]), "unsupported profile"), "root as a run identity": (dict(uids=[0, 1000]), "unsupported profile")}),
    "missing build member, approved as observed": (dict(observed=dict(build=dict.fromkeys(runner.BUILD))), "lacks a pinned build member"),
    "uncommitted change in the checkout, approved as observed": (dict(observed=dict(source=[])), "unsupported profile"),
    **({} if runner.WINDOWS else {"checkout owned by another identity, approved as observed": (dict(observed=dict(checkout="uid:0")), "unsupported profile")}),
}
def lab(root, record=None, digest=None, state=None, unpin=False, marker=None, uids=(1000, 1001), observed=None, **profile):
    """A synthetic approved profile as an operator would place it. Keywords change what the owner approved, what the registry holds, the two run identities or what the host is observed to be; `marker` is the incident an operator-restored registry carries."""
    approved, config = root / ("wp1663-approved" if runner.WINDOWS else "approved"), dict(lab=str(root), store=str(root), uids=list(uids), pwsh="pwsh", observed=observed or {})
    approved.mkdir(parents=True, exist_ok=True)
    seen = runner.profile(config, None)
    data = json.dumps(dict(dict(kind="approved", receipts=["audit"], not_after=time.time() + 600, profile=dict(seen, **profile)), **(record or {}))).encode()
    pinned = digest or runner.digest(data)
    health = state or json.dumps(dict(profile=runner.digest(dict(seen, approval=pinned)), approval=pinned, state="available", incident=marker))
    for path, text in ((root / "launch.json", json.dumps(config).encode()), (approved / "record.json", None if unpin else data), (approved / "digest", pinned.encode()), (approved / "state.json", health.encode())):
        path.unlink(missing_ok=True) if text is None else path.write_bytes(text)  # `unpin`: the approved record is missing.
    return root / "launch.json", approved / "state.json"
def admit(launch, state):
    """The `run` admission path up to the durable marker, on the synthetic lab. Returns the arbiter, or the refusal text."""
    try:
        config, seen, pinned, approved, incident = runner.qualified(launch)
        arbiter = runner.Arbiter(state, runner.digest(seen), pinned, incident)
        arbiter.admit(runner.now() + 600)
        return arbiter
    except Exception as exc:
        return f"{type(exc).__name__}: {exc}"
def bound(arbiter, base):
    """Mocked binding of real fixture records to an arbiter's run: its run ID, profile and admission deadline, an exit inside the cutoff, and a wrapper that is a declared holder and was seen stopped under the next observation number. Only a supervised lab run produces these for real."""
    evidence = json.loads(json.dumps(base))
    evidence["trace"].append(dict(event="stopped", role="wrapper", n=len(evidence["trace"]) + 1, at=evidence["cutoff"] - 0.4, reply=dict(gone=True, running=0, holding=[], released=[])))
    evidence["holders"].append("wrapper")
    evidence.update(run_id=arbiter.run_id, profile=arbiter.key, deadline=arbiter.deadline, exit_at=evidence["cutoff"] - 0.5, wrapper="wrapper")
    return evidence
def settled(arbiter, evidence, late=0.0, confirm=None):
    """Settle (or, for the run ID `confirm`, confirm) on a mocked clock 1 s before the evidence's own cutoff, or `late` seconds later (a callable is asked at every reading): the records were stamped by an earlier lifecycle, and the arbiter holds its decision against that same cutoff."""
    real, runner.now = runner.now, lambda: (evidence.get("cutoff") or 0.0) - 1.0 + (late() if callable(late) else late)
    try:
        return arbiter.confirm(confirm) if confirm else arbiter.settle(evidence)
    finally:
        runner.now = real
def returned(arbiter, state, evidence, late=0.0, run=None):
    """The caller's step, on the same mocked clock: once the launcher has let go of the registry, another arbiter under the same profile and approval takes the lock and confirms that run, or `run` instead."""
    arbiter.file.close()
    other = runner.Arbiter(state, arbiter.key, arbiter.pinned, arbiter.incident)
    with other.file:
        return settled(other, evidence, late, run or arbiter.run_id)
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
    check("admitted: the inflight marker is durable before any permit", lambda: isinstance(first, runner.Arbiter) and json.loads(state.read_text())["state"] == "inflight", first)
    check("refused: a racing run under the profile lock", lambda: "another run" in str(admit(launch, state)))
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
        "a lost wrapper stop record": (good, lambda e: e["trace"].remove(note(e, "stopped", "wrapper"))),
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
    tried(lambda: first.file.close())
    check("refused: a new run while the last verdict is only provisional", lambda: "settling" in str(admit(launch, state)))
    check("blocked: a confirmation that names another run writes nothing", lambda: not returned(first, state, proof, run="0" * 32) and json.loads(state.read_text())["state"] == "settling")
    check("healthy reuse: the complete in-window records of a timely confirmed run leave the profile available", lambda: returned(first, state, proof) and json.loads(state.read_text())["state"] == "available")  # Only through the caller's confirmation: from outside the launcher, under the registry lock and before that run's cutoff.
    again = admit(launch, state)  # Admitted again, then a run that never settles, as after a crash.
    tried(lambda: again.file.close())
    check("refused: restart after inflight", lambda: isinstance(again, runner.Arbiter) and "inflight" in str(admit(launch, state)), again)
    last = {}
    def row(name, base, breach):  # One breach in otherwise complete evidence. Bound to this row's own run, the unbroken records must first be healthy by the predicate itself: a row is never counted as refused merely because its base evidence already was.
        launch, state, arbiter = last["site"] = site(name.replace(" ", "-").replace(":", ""))
        if not isinstance(arbiter, runner.Arbiter):  # A lab that could not be made, or an admission that was refused, is this row's own failure and is reported as it was, not as whatever the steps below would raise on it.
            raise ValueError(f"precondition: no admitted run on this row's lab; no breach was measured: {type(arbiter).__name__}: {arbiter}")
        evidence = bound(arbiter, base)
        if base["outcome"] not in runner.HEALTHY or runner.judge(evidence) != base["outcome"]:
            raise ValueError(f"precondition: the unbroken evidence is {base['outcome']} and judged {runner.judge(evidence)}; no breach was measured")
        breach(evidence)
        if "numbering" not in name:  # Whatever a breach removed, copied or added is numbered afresh, so that each row is refused for its own reason and never for a gap it left.
            evidence["trace"] = [dict(entry, n=index) for index, entry in enumerate(evidence["trace"], 1)]
        verdict = settled(arbiter, evidence)
        arbiter.file.close()
        return verdict == "suspended" and "suspended" in str(admit(launch, state))
    for name, (base, breach) in broken.items():  # Each breaks one thing in otherwise complete evidence: the arbiter must not return the profile to available on any of them.
        check(f"suspended: {name}; the old pin with a fresh run stays refused", lambda: row(name, base, breach))
    launch, state, arbiter = last["site"]  # The lab of the last suspension. Its marker is what the arbiter itself recorded: the blocking run ID.
    marker, cited = tried(lambda: json.loads(state.read_text())["incident"]), lambda **how: admit(*lab(state.parent.parent, **how))
    check("refused: an approval citing the recorded incident while the registry is still suspended", lambda: marker == arbiter.run_id and "suspended" in str(cited(record=dict(incident=marker), state=state.read_text())))
    stale = tried(lambda: [str(cited(**how)) for how in (dict(marker=marker), dict(marker=marker, record=dict(incident="another run")), dict(record=dict(incident=marker)))])  # Restored registry under an approval citing nothing or another incident; a citation the registry does not carry.
    check("refused: a restored registry and an approval that do not carry the same recorded incident", lambda: all("is available" in seen and "incident marker" in seen for seen in stale), stale)
    check("requalified: registry restored with the marker under a new owner-approved digest that cites it; a new run is admitted and settles healthy", lambda: isinstance(fresh := cited(marker=marker, record=dict(incident=marker)), runner.Arbiter) and fresh.pinned != arbiter.pinned and settled(fresh, proof := bound(fresh, undone)) == "settling" and returned(fresh, state, proof) and json.loads(state.read_text())["incident"] == marker)  # Healthy only once that run is also confirmed by its caller, under the marker the new approval cites.
    launch, state, late = site("late-settlement")  # The same complete records, proven complete by the predicate first; but the decision itself falls 4 s behind the cutoff.
    check("blocked: a settlement decided after the cutoff never returns the profile, and a fresh run stays refused", lambda: runner.judge(proof := bound(late, good)) == "published" and settled(late, proof, late=5.0) in ("suspended", "inflight") and isinstance(admit(launch, state), str), late)
    launch, state, slow = site("late-confirmation")  # Settled in time, but the caller sees the launcher gone only at the cutoff itself.
    check("blocked: a confirmation at the run's cutoff writes nothing, and a fresh run stays refused until requalification", lambda: settled(slow, proof := bound(slow, good)) == "settling" and not returned(slow, state, proof, late=1.0) and "settling" in str(admit(launch, state)), slow)
    launch, state, stuck = site("stalled-confirmation")  # Asked in time, but the clock stands past the cutoff from the moment the registry holds the final record: its write came back too late.
    check("blocked: a confirmation whose last write completes only after the run's cutoff is taken back to a suspension, and a fresh run stays refused", lambda: settled(stuck, proof := bound(stuck, good)) == "settling" and not returned(stuck, state, proof, late=lambda: 2.0 * (b'"state": "available"' in state.read_bytes())) and "suspended" in str(admit(launch, state)), stuck)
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
    return 1 if red else 0
if __name__ == "__main__":
    raise SystemExit(main())
