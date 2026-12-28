"""Offline, one merge per receipt. Trusted snapshots cover all fields at UTC epoch seconds.
Caller pins normalized evidence and isolates source from actual until receipt publication.
"""
import hashlib
import json
import re
import sys
from copy import deepcopy
from pathlib import Path

REPO, WF = "ducthangho/tra-luat", ".github/workflows/ci.yml"
URL = "https://github.com/" + REPO
NA, OK = "not_measured", "screenable"
SOURCE, ACTUAL = "p6_source.v1", "p6_actual.v1"

def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, allow_nan=False).encode()).hexdigest()

class Refused(ValueError):
    """A declared reason, distinct from malformed input."""

def need(test, reason):
    if not test:
        raise Refused(reason)

def fields(x, names):
    need(isinstance(x, dict) and set(x) == set(names.split()), "schema")

def oid(x, n=40):
    return isinstance(x, str) and re.fullmatch("[0-9a-f]{%d}" % n, x)

def unpack(p, pin, schema):
    fields(p, "schema repo workflow start end observed api pages reader access records hashes")
    need(pin == digest(p) and p["hashes"] == {k: digest(v) for k, v in p["records"].items()}, "hash")
    need((p["schema"], p["repo"], p["workflow"]) == (schema, REPO, WF), "source")
    need(p["api"] == "github+git" and p["pages"] is True and p["reader"] and p["access"] == schema, "pages")
    need(all(type(p[k]) is int for k in ("start", "end", "observed")) and p["start"] < p["end"], "window")
    return p["records"]

def unique(rows, keys):
    seen = {}
    for r in rows:
        key = tuple(r[k] for k in keys.split())
        original = seen.setdefault(key, r)
        need(digest(original) == digest(r), "conflict")
    return list(seen.values())

def rank(rows, m, push, out):
    t = m["time"]
    pool = []
    for r in rows:
        need(all(type(r[k]) is int and r[k] > 0 for k in ("run", "attempt", "created", "started"))
             and type(r["finished"]) in (int, type(None)) and r["started"] >= r["created"], "clock")
        if (r["repo"], r["workflow"], r["head"], r["pr"]) != (
                REPO, WF, m["M"] if push else m["H"], None if push else m["pr"]):
            continue
        if push or r["created"] < t:
            pool.append(r)
    need(pool, "no_ci" if push else "no_source")
    unique([dict(run=r["run"], created=r["created"]) for r in pool], "run")
    created = (min if push else max)(r["created"] for r in pool)
    runs = [r for r in pool if r["created"] == created]
    need(len({r["run"] for r in runs}) == 1, "run_tie")
    out["run"] = runs[0]["run"]
    attempts = [r for r in runs if push or r["started"] < t]
    need(attempts, "no_attempt")
    start = (min if push else max)(r["started"] for r in attempts)
    chosen = [r for r in attempts if r["started"] == start]
    need(len(chosen) == 1, "attempt_tie")
    r, out["attempt"] = chosen[0], chosen[0]["attempt"]
    expected = ("push", "refs/heads/master", m["B"]) if push else ("pull_request", f"refs/pull/{m['pr']}/merge", m["base"])
    need((r["event"], r["ref"], r["base"]) == expected, "run_identity")
    need(not push or (r["attempt"] == 1 and r["created"] >= t and start > m["decision"]), "push_time")
    need(r["finished"] is not None and (push or r["finished"] < t), "unfinished")
    need(r["finished"] >= start, "clock")
    need(r["state"] == "success" or (push and r["state"] == "failed"),
         r["state"] if r["state"] in ("failed", "skipped", "cancelled", "not_run", "owner_waived") else NA)
    return r

def check_jobs(r, m, plan, push, out):
    jobs = r["jobs"]
    for key in ("check", "job"):
        unique(jobs, key)
    need(sorted(digest(j["logic"]) for j in jobs) == sorted(map(digest, plan)), "partial")
    def evidence(j, stage, obj, suffix):
        link = f"{URL}/actions/runs/{r['run']}/attempts/{r['attempt']}/job/{j['job']}"
        url, at, sha = j["evidence"][stage]
        need(url == link + suffix and r["finished"] <= at and sha == digest(obj), stage)
    for j in jobs:
        fields(j["evidence"], "run checkout definition gate")
        need((j["run"], j["attempt"]) == (r["run"], r["attempt"]), "mixed")
        need(all(type(j[k]) is int and j[k] > 0 for k in ("job", "check", "run", "attempt")), "id")
        evidence(j, "run", {k: v for k, v in r.items() if k != "jobs"}, "")
    for j in jobs:
        evidence(j, "checkout", j["checkout"], "#checkout")
        need(oid(m["workspace"], 64), "environment")
        c, parents, tree, workspace = j["checkout"]
        need(oid(c) and tree == m["mt"] and workspace == m["workspace"], "checkout")
        if push:
            need(c == m["M"] and parents == m["parents"], "push_checkout")
        elif c == m["H"]:
            need(tree == m["ht"] and parents == m["hp"], "head_checkout")
        else:
            need(parents == [m["base"], m["H"]] and c not in (m["base"], m["B"])
                 and (c != m["M"] or parents == m["parents"]), "parents")
        out["commits"][digest(j["logic"])] = c
    for j in jobs:
        evidence(j, "definition", j["definition"], "#definition")
        url, commit, blob, content, checksum, closure = m["definition"]
        raw = content.encode()
        need(j["definition"] == m["definition"] and oid(commit) and url == f"{URL}/blob/{commit}/{WF}"
             and raw and oid(closure, 64) and hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == blob
             and hashlib.sha256(raw).hexdigest() == checksum, "workflow")
    for j in jobs:
        evidence(j, "gate", j["gate"], "#gate")
        env, artifact = m["env"], m["artifact"]
        need(isinstance(env, list) and len(env) == 6 and all(isinstance(v, str) and v for v in env), "environment")
        if artifact is not None:
            need(isinstance(artifact, list) and len(artifact) == 2 and type(artifact[0]) in (str, int)
                 and artifact[0] and oid(artifact[1], 64), "environment")
        producer, check, env, rc, marker, artifact = j["gate"]
        need(producer == j["logic"]["producer"] and check == j["check"] and env == m["env"]
             and type(rc) is int and artifact == m["artifact"] and ((rc == 0 and marker == "passed")
             or (push and r["state"] == "failed" and rc != 0 and marker == "failed")), "gate")

def evaluate(p, pin, receipt=None, receipt_pin=None):
    push = receipt is not None
    policy = dict(policy="giu_ci_master", allow=[], authorized=0, transfer=False, benefit=NA)
    out = dict(policy, exact=False, commits={}, run=None, attempt=None, pin=pin)
    try:
        data = unpack(p, pin, ACTUAL if push else SOURCE)
        out["observations"] = data["runs"]
        if push:
            fields(data, "receipt M runs m8")
            need(receipt_pin == digest(receipt) == data["receipt"] and receipt["reason"] == OK
                 and receipt["phase"] == SOURCE and digest({k: receipt[k] for k in policy}) == digest(policy), "receipt")
            m, plan = receipt["merge"], receipt["plan"]
            need(data["M"] == m["M"] and data["m8"] in (None, [m["H"], m["M"]]), "m8")
            need(p["start"] <= m["time"] < p["end"] and p["observed"] >= m["decision"], "window")
        else:
            fields(data, "merge plan runs")
            m, plan = data["merge"], data["plan"]
            fields(m, "kind pr prs H B M ht mt hp parents api approved before after base ancestors diff time decision "
                      "workspace definition env artifact")
            out.update(M=m["M"], phase=SOURCE)
            need(all(not isinstance(row, dict) or row.get("event") != "push" for row in data["runs"]), "source")
            need(m["kind"] == "merge", m["kind"] if m["kind"] in
                 ("squash", "rebase", "queue", "multi", "dispatch") else "ambiguous")
            b, h, sha = m["B"], m["H"], m["M"]
            need(p["start"] <= m["time"] < p["end"] and m["time"] <= p["observed"] <= m["decision"], "time")
            need(type(m["pr"]) is int and m["pr"] > 0 and m["prs"] == [m["pr"]], "ambiguous")
            need(all(oid(x) for x in [b, h, sha, m["ht"], m["mt"], m["base"], *m["hp"]])
                 and len({b, h, sha}) == 3 and m["parents"] == [b, h] and m["api"] == [sha, b, h]
                 and (m["before"], m["after"], m["approved"]) == (b, sha, h), "git")
            need(isinstance(m["ancestors"], list) and (m["base"] == b or m["base"] in m["ancestors"]), "ancestry")
            need(m["diff"] == b and (m["base"] == b or all(not l["uses_diff"] for l in plan)), "diff")
            need(plan and len(unique(plan, "yaml matrix")) == len(plan), "plan")
            for l in plan:
                fields(l, "yaml matrix context producer needs uses_diff")
                need(l["yaml"] and l["context"] and l["producer"] and type(l["uses_diff"]) is bool
                     and isinstance(json.loads(l["matrix"]), dict) and isinstance(l["needs"], list), "logic")
            out.update(merge=m, plan=plan)
        out.update(M=m["M"], phase=p["schema"])
        rows = out["observations"] = deepcopy(unique(data["runs"], "repo workflow run attempt"))
        for row in rows:
            fields(row, "repo workflow run attempt event ref head pr base created started finished state jobs")
            row["jobs"] = unique(row["jobs"], "run attempt job check")
            need(max(row["created"], row["started"], row["finished"] or 0) <= p["observed"], "future")
            for job in row["jobs"]:
                fields(job, "run attempt job check logic evidence checkout definition gate seconds")
                need(all(e[1] <= p["observed"] for e in job["evidence"].values()), "future")
        r = rank(rows, m, push, out)
        check_jobs(r, m, plan, push, out)
        for row in rows:
            for job in row["jobs"]:
                need(type(job["seconds"]) is int and job["seconds"] >= 0, "cost")
        out.update(reason=OK if r["state"] == "success" else "failed", exact=push and out["commits"] == receipt["commits"])
    except Refused as e:
        out["reason"] = str(e)
    except (ValueError, KeyError, TypeError, AttributeError, IndexError):
        out["reason"] = "schema"
    return deepcopy(out)

def selftest():
    need(__debug__, "assertions required")
    b, h, sha, tree, c, d, other = [v * 40 for v in "abcdef1"]
    definition = [f"{URL}/blob/{d}/{WF}", d, hashlib.sha1(b"blob 1\0x").hexdigest(),
                  "x", hashlib.sha256(b"x").hexdigest(), digest("closure")]
    m = dict(kind="merge", pr=1, prs=[1], H=h, B=b, M=sha, ht=other, mt=tree, hp=[b], parents=[b, h],
             api=[sha, b, h], approved=h, before=b, after=sha, base=b, ancestors=[], diff=b, time=1000,
             decision=1001, workspace=digest("submodules/lfs/eol/generated/clean"), definition=definition,
             env=["runner", "1", "x64", "linux", "py", "test"], artifact=None)
    logic = dict(yaml="gate", matrix='{"os":"linux"}', context="gate", producer="actions", needs=[], uses_diff=True)

    def package(schema, **records):
        return dict(schema=schema, repo=REPO, workflow=WF, start=100, end=2000, observed=1001 if schema == SOURCE
                    else 3000, api="github+git", pages=True, reader="fixture", access=schema, records=records,
                    hashes={k: digest(v) for k, v in records.items()})

    def run(i, a, created, started, end, state="success", checkout=c, push=False, base=b, job_logic=logic):
        r = dict(repo=REPO, workflow=WF, run=i, attempt=a, event="push" if push else "pull_request",
                 ref="refs/heads/master" if push else "refs/pull/1/merge", head=sha if push else h, pr=None if push
                 else 1, base=base, created=created, started=started, finished=end, state=state)
        link = f"{URL}/actions/runs/{i}/attempts/{a}/job/3"
        at = 3000 if push else 1001
        j = dict(run=i, attempt=a, job=3, check=4, logic=deepcopy(job_logic), definition=deepcopy(definition), seconds=5,
                 checkout=[sha if push else checkout, [b] if checkout == h else [b, h], tree, m["workspace"]],
                 gate=["actions", 4, m["env"], int(state == "failed"), "failed" if state == "failed" else "passed", None],
                 evidence=dict(run=[link, at, digest(r)]))
        for k in ("checkout", "definition", "gate"):
            j["evidence"][k] = [link + "#" + k, at, digest(j[k])]
        return dict(r, jobs=[j])

    old, first, last = run(1, 1, 520, 530, 990), run(2, 1, 700, 760, 950), run(2, 2, 700, 880, 940)
    def source(r=last, merge=m, extra=(), plan=logic):
        p = package(SOURCE, merge=merge, plan=[plan], runs=[old, first, r, *extra])
        return evaluate(p, digest(p))
    def after(receipt, *runs, pin=None, m8=(h, sha)):
        p = package(ACTUAL, receipt=digest(receipt), M=sha, m8=list(m8), runs=runs)
        return evaluate(p, digest(p), receipt, pin or digest(receipt))

    green, rerun = run(3, 1, 1002, 1010, 1080, push=True), run(3, 2, 1002, 1200, 1280, push=True)
    receipt = source()
    head = run(2, 2, 700, 880, 940, checkout=h)
    for changes, reason in [({}, "head_checkout"), (dict(ht=tree, hp=[]), "head_checkout"), (dict(ht=tree), OK)]:
        assert source(head, dict(m, **changes))["reason"] == reason
    exact = after(source(run(2, 2, 700, 880, 940, checkout=sha)), green)
    different = after(receipt, green)
    assert exact["exact"] and not different["exact"]
    for x in (exact, different):
        assert [x[k] for k in "reason policy allow authorized transfer benefit".split()] == [OK, "giu_ci_master", [], 0, False, NA]
    frozen = digest(receipt)
    later = run(5, 1, 1100, 1110, 1190, push=True)
    failed = after(receipt, run(3, 1, 1002, 1010, 1080, "failed", push=True), rerun, later)
    assert frozen == digest(source()) and failed["reason"] == "failed" and failed["attempt"] == 1
    assert sum(r["jobs"][0]["seconds"] for r in failed["observations"]) == 15
    assert after(receipt, dict(green, base=other), later)["reason"] == "run_identity"
    assert after(receipt, green, m8=[b, sha])["reason"] == "m8"
    wrong = dict(reason=NA, phase=ACTUAL, policy="skip", authorized=1, allow=["gate"], transfer=True, benefit=0)
    assert after(receipt, green, pin="bad")["reason"] == "receipt"
    for k, v in wrong.items():
        assert after(dict(receipt, **{k: v}), green)["reason"] == "receipt"
    for state in ("success", "failed"):
        for offset in (0, 120):
            late = run(4, 1, 1000 + offset, 1010 + offset, 1050 + offset, state)
            obs = [old, first, last, late, run(2, 3, 700, 1060, 1100), run(2, 4, 700, 1000, 1010)]
            source_late = package(SOURCE, merge=dict(m, decision=1200), plan=[logic], runs=obs)
            source_late["observed"] = 1200
            result = evaluate(source_late, digest(source_late))
            assert (result["run"], result["attempt"], result["reason"]) == (2, 2, OK)
            assert [(x["run"], x["attempt"]) for x in result["observations"]] == [
                (1, 1), (2, 1), (2, 2), (4, 1), (2, 3), (2, 4)]
    assert source(dict(last, started=1060))["reason"] == "future"
    expect_extra = [(dict(kind="squash"), "squash"), (dict(time=50), "time"), (dict(before=h), "git")]
    for failure, why in expect_extra:
        for bad in (dict(last, state="failed"), dict(last, invalid=True), None):
            assert source(extra=[bad], merge=dict(m, **failure))["reason"] == why
    assert source(extra=[dict(old, run=7, finished=1010)])["reason"] == "future"
    assert source(extra=[run(4, 1, 700, 760, 800)])["reason"] == "run_tie"
    for changes, reason in [(dict(ref="head"), "run_identity"), (dict(base=d), "run_identity"),
                            (dict(event="dispatch"), "run_identity"), (dict(finished=None), "unfinished"), (dict(finished=1000), "unfinished"),
                            (dict(jobs=[]), "partial"), *((dict(state=k), k) for k in
                            ("failed", "skipped", "cancelled", "not_run", "owner_waived")), (dict(state="other"), NA)]:
        result = source(dict(last, **changes))
        assert (result["run"], result["attempt"], result["reason"]) == (2, 2, reason)
    for kind in ("squash", "rebase", "queue", "multi", "dispatch", "unknown"):
        assert source(merge=dict(m, kind=kind))["reason"] == ("ambiguous" if kind == "unknown" else kind)
    for field, value in dict(before=h, after=b, parents=[h, b], diff=h, prs=[1, 2]).items():
        assert source(merge=dict(m, **{field: value}))["reason"] == dict(diff="diff", prs="ambiguous").get(field, "git")
    for field, value in dict(repo="fork", head=b, workflow="other", pr=2).items():
        p = package(SOURCE, merge=m, plan=[logic], runs=[dict(last, **{field: value})])
        assert evaluate(p, digest(p))["reason"] == "no_source"
    def alter(r, key, index, value):
        changed = deepcopy(r)
        j = changed["jobs"][0]
        j[key][index] = value
        if key in j["evidence"]:
            j["evidence"][key][2] = digest(j[key])
        return changed
    for key, index, value, reason in [
        ("checkout", 0, b, "parents"), ("checkout", 1, [h, b], "parents"), ("checkout", 2, other, "checkout"),
        ("checkout", 3, "dirty", "checkout"), ("definition", 0, "master", "workflow"),
        *(("logic", k, v, "partial") for k, v in dict(needs=["build"], producer="fork", matrix="{}").items()),
        *(("gate", i, v, "gate") for i, v in enumerate(["fork", 5, [], 1, "", "bad"]))]:
        assert source(alter(last, key, index, value), dict(m, ht=tree))["reason"] == reason
    for i in (2, 4):
        changed = alter(last, "definition", i, "0" * len(definition[i]))
        assert source(changed, dict(m, definition=changed["jobs"][0]["definition"]))["reason"] == "workflow"
    stale = dict(m, base=d, ancestors=[d])
    assert source(merge=dict(stale, ancestors=[]))["reason"] == "ancestry"
    assert source(merge=stale)["reason"] == "diff"
    plain = dict(logic, uses_diff=False)
    stale_run = run(2, 2, 700, 880, 940, base=d, job_logic=plain)
    for commit in (sha, b, d, c):
        changed = alter(stale_run, "checkout", 1, [d, h])
        assert source(alter(changed, "checkout", 0, commit), stale, plan=plain)["reason"] == (OK if commit == c else "parents")
    assert source(extra=[dict(last, state="failed")])["reason"] == "conflict"
    assert len(source(extra=[last])["observations"]) == 3
    assert source(dict(last, future="secret"))["reason"] == "schema"
    assert source(alter(last, "evidence", "gate", ["url", 1002, "hash"]))["reason"] == "future"
    assert after(receipt, alter(green, "checkout", 0, c))["reason"] == "push_checkout"
    assert after(receipt)["reason"] == "no_ci"
    # Reject each bad input at the intended stage, not at a later checksum.
    def expect(obj, why, actual=False):
        args = (receipt, frozen) if actual else ()
        result = evaluate(obj, digest(obj), *args)
        assert result["reason"] == why, (obj, why, result)
    good = package(SOURCE, merge=m, plan=[logic], runs=[last])
    assert evaluate(good, "bad")["reason"] == "hash"
    for field, value, reason in [
        ("repo", "fork", "source"), ("schema", ACTUAL, "source"), ("workflow", "master", "source"),
        ("api", "", "pages"), ("reader", "", "pages"), ("access", ACTUAL, "pages"),
        ("pages", False, "pages"), ("start", 2000, "window"), ("end", 2000.0, "window"), ("observed", 999, "time"),
        ("end", 1000, "time"), ("start", 1001, "time"), ("observed", 1002, "time"),
        ("hashes", {}, "hash"), ("future", True, "schema")]:
        expect(dict(good, **{field: value}), reason)
    assert source(merge=dict(m, M=h, after=h, api=[h, b, h]))["reason"] == "git"
    for changes in (dict(hp=None), dict(definition=[])):
        assert source(merge=dict(m, **changes))["reason"] == "schema"
    for field, value in dict(approved=b, api=[], M=d, ht="?", hp=[3]).items():
        assert source(merge=dict(m, **{field: value}))["reason"] == "git"
    token = digest("ok")
    for changes in [dict(env=v) for v in ([], "abcdef", [""] * 6, [1] * 6)] + [dict(workspace="?")] + [
            dict(artifact=v) for v in (["id", "?"], ["", token], [True, token], ["id", token, 1], ["id"], {0: "id", 1: token})]:
        invalid = dict(m, **changes)
        assert source(merge=invalid)["reason"] == "environment"
        expect(package(SOURCE, merge=invalid, plan=[logic], runs=[]), "no_source")
    for plan in ([], [logic, logic]):
        expect(package(SOURCE, merge=m, plan=plan, runs=[last]), "plan")
    for key, value in dict(yaml="", context="", producer="", uses_diff=1, matrix="[]", needs={}).items():
        assert source(plan=dict(logic, **{key: value}))["reason"] == "logic"
    for created in (650, 800):
        assert source(extra=[dict(last, run=8, event="push", created=created)])["reason"] == "source"
    assert source(extra=[dict(last, attempt=3)])["reason"] == "attempt_tie"
    for change, reason in [(dict(started=1000, finished=None), "no_attempt"), (dict(finished=879), "clock"),
                           (dict(started=699), "clock"), (dict(run=0), "clock"), (dict(attempt=1.5), "clock")]:
        expect(package(SOURCE, merge=m, plan=[logic], runs=[dict(last, **change)]), reason)
    assert after(receipt, rerun)["reason"] == "push_time"
    assert after(receipt, dict(green, created=1000, started=1001))["reason"] == "push_time"
    assert after(receipt, dict(green, created=999))["reason"] == "push_time"
    assert after(receipt, dict(green, state="cancelled"))["reason"] == "cancelled"
    assert after(receipt, alter(green, "checkout", 1, []))["reason"] == "push_checkout"
    for key, value in dict(head=h, workflow="x", pr=1, repo="x").items():
        assert after(receipt, dict(green, **{key: value}))["reason"] == "no_ci"
    actual = dict(receipt=frozen, M=sha, m8=None, runs=[green])
    for changes, reason in [(dict(receipt="bad"), "receipt"), (dict(M=c), "m8"), (dict(future=1), "schema")]:
        expect(package(ACTUAL, **dict(actual, **changes)), reason, True)
    for bounds in [dict(end=900), dict(start=1001), dict(observed=500)]:
        expect(dict(package(ACTUAL, **actual), **bounds), "window", True)
    for stage in ("run", "checkout", "definition", "gate"):
        for i, value in enumerate(("bad-url", 939, digest("wrong"))):
            bad = deepcopy(last)
            bad["jobs"][0]["evidence"][stage][i] = value
            assert source(bad)["reason"] == stage
    for changes, reason in [(dict(attempt=1), "mixed"), (dict(check=5), "gate"), (dict(evidence={}), "schema"),
                            (dict(job=0), "id"), (dict(check=0.5), "id"), (dict(seconds=-1), "cost"),
                            (dict(seconds=True), "cost"), (dict(future=1), "schema"), (dict(run=1), "mixed")]:
        assert source(dict(last, jobs=[dict(last["jobs"][0], **changes)]))["reason"] == reason
    assert source(alter(last, "checkout", 0, "bad"))["reason"] == "checkout"
    assert source(alter(last, "gate", 3, False))["reason"] == "gate"
    for i, value in [(0, "master"), (5, "bad")]:
        changed = alter(last, "definition", i, value)
        assert source(changed, dict(m, definition=changed["jobs"][0]["definition"]))["reason"] == "workflow"
    for i, value in [(3, 0), (4, "passed")]:
        red = run(3, 1, 1002, 1010, 1080, "failed", push=True)
        assert after(receipt, alter(red, "gate", i, value))["reason"] == "gate"
    for row in (last, green):
        changed = alter(alter(row, "gate", 3, 1), "gate", 4, "failed")
        result = source(changed) if row is last else after(receipt, changed)
        assert result["reason"] == "gate"
    assert source(extra=[dict(last, attempt=3, created=701)])["reason"] == "conflict"
    assert source(extra=[dict(old, repo="fork", finished=True)])["reason"] == "clock"
    for changes in [dict(pr=0, prs=[0]), dict(pr=True), dict(pr=1.0), dict(prs=[])]:
        assert source(merge=dict(m, **changes))["reason"] == "ambiguous"
    assert source(merge=dict(m, ancestors={}))["reason"] == "ancestry"
    expect(package(SOURCE, merge=dict(m, extra=1), plan=[logic], runs=[last]), "schema")
    assert source(plan=dict(logic, extra=1))["reason"] == "schema"
    expect(package(SOURCE, merge=m, plan=[logic], runs=[last], extra=1), "schema")
    job = last["jobs"][0]
    for changes in (dict(check=6), dict(job=8), dict(seconds=8)):
        assert source(dict(last, jobs=[job, dict(job, **changes)]))["reason"] == "conflict"
    assert len(source(dict(last, jobs=[job, job]))["observations"][-1]["jobs"]) == 1
    assert source(dict(last, jobs=[dict(job, evidence=dict(job["evidence"], extra=[0, 0]))]))["reason"] == "schema"
    for url, commit, raw in [(f"{URL}/blob/X/{WF}", "X", "x"), (definition[0], d, "")]:
        blob = hashlib.sha1(f"blob {len(raw)}\0{raw}".encode()).hexdigest()
        wf = [url, commit, blob, raw, hashlib.sha256(raw.encode()).hexdigest(), definition[5]]
        bad = deepcopy(last)
        bad["jobs"][0]["definition"] = wf
        bad["jobs"][0]["evidence"]["definition"][2] = digest(wf)
        assert source(bad, dict(m, definition=wf))["reason"] == "workflow"
    from tempfile import TemporaryDirectory
    from io import StringIO
    from unittest import TestCase
    with TestCase().assertRaisesRegex(ValueError, "^schema$"):
        fields(["one"], "one")
    with TestCase().assertRaisesRegex(ValueError, "^gate$"):
        check_jobs(run(2, 2, 700, 880, 940, "failed"), m, [logic], False, {"commits": {}})
    with TemporaryDirectory() as folder, TemporaryDirectory() as other_folder:
        Path(other_folder, frozen).write_text("{}")
        Path(folder, "x").write_text("{}")
        def invoke(obj, *keys, root=folder):
            return offline(obj["schema"], digest(obj), root, *keys, stream=StringIO(json.dumps(obj)))
        src = package(SOURCE, merge=m, plan=[logic], runs=[old, first, last])
        for obj, args in [(dict(src, schema="other"), ()), (src, ("x",)), (package(ACTUAL), ())]:
            with TestCase().assertRaisesRegex(ValueError, "^mode$"):
                invoke(obj, *args)
        with TestCase().assertRaisesRegex(ValueError, "^output$"):
            invoke(src, root=Path(__file__).parent)
        Path(folder, digest(None)).write_text("null")
        with TestCase().assertRaisesRegex(ValueError, "^receipt$"):
            invoke(package(ACTUAL), digest(None))
        path, passed = invoke(src)
        assert passed and path.name == frozen and not path.stat().st_mode & 0o222
        with TestCase().assertRaises(FileExistsError):
            invoke(src)
        assert invoke(dict(src, pages=False))[1] is False
        post, passed = invoke(package(ACTUAL, receipt=frozen, M=sha, m8=None, runs=[green]), frozen)
        assert passed and json.loads(post.read_text())["reason"] == OK
        for key, reason in [("x", "pin"), (frozen, "receipt")]:
            with TestCase().assertRaisesRegex(ValueError, "^" + reason + "$"):
                invoke(package(ACTUAL), key, root=folder if key == "x" else other_folder)
    print("PASS r01_p2004 r03_p2004 r04_p2004 r05_p2004 r06_xep_hang r07_thieu r08_nguon")

def offline(mode, pin, directory, *args, stream=sys.stdin):
    folder = Path(directory).resolve(strict=True)
    need(not folder.is_relative_to(Path(__file__).resolve().parents[1]), "output")
    need(mode in (SOURCE, ACTUAL) and len(args) == int(mode == ACTUAL), "mode")
    receipt = None
    if args:
        key = args[0]
        need(oid(key, 64), "pin")
        receipt = json.loads((folder / key).read_text("utf-8"))
        need(digest(receipt) == key and isinstance(receipt, dict), "receipt")
    p = json.load(stream)
    report = evaluate(p, pin, receipt, *args)
    path = folder / digest(report)
    with path.open("x", encoding="utf-8") as f:
        json.dump(report, f, sort_keys=True)
    path.chmod(0o400)
    return path, report["reason"] == OK

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) >= 4:
        path, passed = offline(*sys.argv[1:])
        print(path.name)
        sys.exit(int(not passed))
    else:
        sys.exit("--selftest | SCHEMA PIN OUTSIDE_DIR [RECEIPT_PIN] < package.json")
