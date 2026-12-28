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

HISTORY = "r6.v1"
RULE = "run/complete-green-pr/same-tree/all-attempts/job-seconds/sum-div60"
TARGET = (158, 62, 40983, 19585)
EXCLUDED = "excluded"
INCOMPLETE = "missing not_measured pages schema hash unfinished partial".split()
REJECTED = ("source window conflict clock no_source no_ci run_tie no_attempt attempt_tie run_identity "
            "push_time skipped cancelled not_run owner_waived mixed id run checkout definition gate push_checkout "
            "head_checkout parents workflow cost receipt m8 ambiguous squash rebase queue multi dispatch time "
            "git ancestry diff plan logic environment future").split()


def classify(mid, screens):
    """Join pinned P6a1 results, never infer the outcome from the ledger."""
    try:
        matches = [s for s in screens if isinstance(s, dict) and s.get("M") == mid]
        phases = {s["phase"]: s for s in unique(matches, "phase")}
        need(phases.keys() <= {SOURCE, ACTUAL}, "schema")
        for phase in (SOURCE, ACTUAL):
            s = phases.get(phase)
            if s is None:
                continue
            reason = s["reason"]
            if reason in INCOMPLETE:
                return NA, reason
            if reason in REJECTED:
                return EXCLUDED, reason
            need(reason in (OK, "failed"), "schema")
            if phase == ACTUAL:
                return OK, reason
            if reason == "failed":
                return EXCLUDED, reason
        return NA, "missing"
    except (ValueError, KeyError, TypeError, AttributeError):
        return NA, "schema"


def confirms(rows, red, selected):
    return (all(r["status"] == "match" and not r["differences"] and r["original_complete"] for r in rows)
            and len(red) == 1 and red[0]["run"] in selected and bool(red[0]["resolution"]))


def reconcile(p, pin, screens=()):
    """Rebuild the original R6 series before looking at any P6 decisions."""
    rows = [dict(source=n, measured=None, delta=None, status=NA, evidence=pin, ids=[]) for n in TARGET]
    refs = {}
    result = dict(confirmed=False, groups={OK: [], EXCLUDED: [], NA: []}, rows=rows)
    try:
        need("end" in p, "end")
        data = unpack(p, pin, HISTORY)
        fields(data, "rule merges jobs inventory original")
        need(isinstance(data["original"], list) and len(data["original"]) == 4
             and all(isinstance(x, list) for x in data["original"]), "original")
        rule, start, end, proof = data["rule"]
        need(rule == RULE and [start, end] == [p["start"], p["end"]] and oid(proof, 64)
             and p["observed"] >= end, "rule")
        merges = unique(data["merges"], "M")
        refs = {x["M"]: x for x in merges}
        keys = "run attempt job check"
        jobs = unique(data["jobs"], keys)
        result["duplicates"] = len(data["jobs"]) - len(jobs)
        need(sorted([[j[k] for k in keys.split()] for j in jobs]) == sorted(data["inventory"]), "inventory")
        runs = unique([dict(run=j["run"], M=j["M"], created=j["created"]) for j in jobs], "run")
        selected, red, costs = set(), [], {}
        result.update(red=red, reruns=[], merges=len(merges), runs=len(runs),
                      attempts=len({(j["run"], j["attempt"]) for j in jobs}))
        for j in jobs:
            fields(j, keys + " M created state resolution" + (" seconds" if "seconds" in j else ""))
            need(j["M"] in refs, "M")
            x = refs[j["M"]]
            need(p["start"] <= j["created"] < p["end"] and type(j["created"]) is int
                 and all(type(j[k]) is int and j[k] > 0 for k in keys.split())
                 and oid(x["M"]) and type(x["pr"]) is int and x["pr"] > 0, "boundary")
            costs.setdefault(j["run"], []).append(j.get("seconds"))
            if j["attempt"] > 1:
                result["reruns"].append(j)
            need(j["state"] in ("success", "failed", "skipped", "cancelled", "not_run"), "state")
            if j["state"] == "failed":
                red.append(dict(j, pr=x["pr"]))
        for i in (0, 2, 1, 3):
            row = rows[i]
            if i == 1:
                for run in runs:
                    x = refs[run["M"]]
                    need(oid(x["pr_tree"]) and oid(x["tree"]) and type(x["green"]) is bool
                         and type(x["complete"]) is bool, "subset")
                    if x["complete"] and x["green"] and x["tree"] == x["pr_tree"]:
                        selected.add(run["run"])
            ids = sorted(selected if i % 2 else costs)
            row["ids"] = ids
            if i >= 2 and not all(type(d) is int and d >= 0 for k in ids for d in costs[k]):
                row["missing"] = "seconds"
                continue
            source = {item["run"]: item["value"] for item in unique(data["original"][i], "run")}
            measured = {rid: sum(costs[rid]) / 60 if i >= 2 else 1 for rid in ids}
            value = sum(sum(costs[k]) for k in ids) / 60 if i >= 2 else len(ids)
            delta = value - row["source"]
            row["differences"] = {str(k): [source.get(k), measured.get(k)] for k in set(source) | set(measured)
                                  if source.get(k) != measured.get(k)}
            row["original_complete"] = sum(source.values()) == row["source"]
            row.update(measured=value, delta=delta, status="different" if delta else "match")
        result["confirmed"] = confirms(rows, red, selected)
    except (KeyError, ValueError, IndexError, TypeError, AttributeError) as e:
        for row in rows:
            if row["status"] == NA and "missing" not in row:
                row["missing"] = str(e).strip("'") if isinstance(e, (KeyError, Refused)) else "schema"
    if not isinstance(screens, (list, tuple)):
        screens = ()
    result["unlinked_screens"] = sum(not isinstance(s, dict) or "M" not in s for s in screens)
    for mid in refs:
        group, reason = classify(mid, screens)
        result["groups"][group].append([mid, reason])
    return result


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
    # r02_p2004. The two historical runs include one resolved failure and its rerun.
    red = dict(M=sha, run=1, attempt=1, job=1, check=1, created=1100, state="failed", seconds=60, resolution="fixed")
    retry = dict(red, job=2, check=2, attempt=2, seconds=120, state="success")
    second = dict(red, M=d, job=3, check=3, run=2, seconds=180, state="success")
    x = dict(M=sha, pr=1, tree=tree, pr_tree=tree, green=True, complete=True)
    y = dict(x, M=d, green=False)
    jobs = [red, retry, second]
    def inventory(items):
        return [[j[k] for k in "run attempt job check".split()] for j in items]
    original = [[dict(run=i, value=v) for i in ids] for ids, v in [([1, 2], 1), ([1], 1), ([1, 2], 3), ([1], 3)]]
    rule = [RULE, 100, 2000, digest("fixture")]
    records = dict(rule=rule, merges=[x, y], jobs=[red, red, retry, second], inventory=inventory(jobs), original=original)
    def history(**changes):
        return package(HISTORY, **dict(records, **changes))
    def ledger(obj):
        return reconcile(obj, digest(obj))
    p = history()
    report = ledger(p)
    assert [r["measured"] for r in report["rows"]] == [2, 1, 6, 3] and report["duplicates"] == 1
    assert [r["delta"] for r in report["rows"]] == [-156, -61, -40977, -19582]
    assert all(r["status"] == "different" and not r["original_complete"] for r in report["rows"])
    assert [report[k] for k in ("merges", "runs", "attempts")] == [2, 2, 3]
    assert report["red"] == [dict(red, pr=1)] and report["reruns"] == [retry]
    assert not report["confirmed"]

    def blocked(obj, why, indices=(0, 1, 2, 3), pin=None):
        trial = reconcile(obj, pin or digest(obj))
        assert not trial["confirmed"], why
        for i, row in enumerate(trial["rows"]):
            if i in indices:
                assert row["status"] == NA and row.get("missing") == why, (i, why, row)
                assert row["delta"] is None and row["measured"] is None
            else:
                assert row["status"] == "match" and "missing" not in row, (i, row)

    def replace_second(**changes):
        items = [red, retry, dict(second, **changes)]
        return history(jobs=items, inventory=inventory(items))
    from unittest.mock import patch
    with patch.dict(globals(), TARGET=(2, 1, 6, 3)):
        positive = ledger(p)
        assert positive["confirmed"]
        assert confirms(positive["rows"], [red], {1})
        for changes in [dict(status=NA), dict(differences={"1": [1, None]}), dict(original_complete=False)]:
            altered = deepcopy(positive["rows"])
            altered[2].update(changes)
            assert not confirms(altered, [red], {1}), changes
        assert all(r["status"] == "match" and r["delta"] == 0 for r in positive["rows"])
        for key, value, why in [
                ("start", 2000, "window"), ("end", 2000.0, "window"), ("observed", 1999, "rule"),
                ("api", "", "pages"), ("reader", "", "pages"), ("access", ACTUAL, "pages"), ("pages", False, "pages"),
                ("schema", SOURCE, "source"), ("repo", "x", "source"), ("workflow", "x", "source"),
                ("hashes", {}, "hash"), ("extra", 1, "schema")]:
            blocked(dict(p, **{key: value}), why)
        blocked(p, "hash", pin="bad")
        blocked({k: v for k, v in p.items() if k != "end"}, "end")
        blocked(history(extra=1), "schema")
        blocked(history(rule=["?", *rule[1:]]), "rule")
        for i, value in [(1, 99), (2, 1999), (3, "?"), (3, "X"*64)]:
            changed = rule.copy()
            changed[i] = value
            blocked(history(rule=changed), "rule")
        for bad in [original + [[]], [*original[:3], {}], {}, tuple(original)]:
            blocked(history(original=bad), "original")
        blocked(history(inventory=[]), "inventory")
        conflict = [*original[0], dict(run=1, value=3)]
        blocked(history(original=[conflict, *original[1:]]), "conflict")
        blocked(history(jobs=[{k: v for k, v in red.items() if k != "resolution"}, retry, second]), "schema")
        for key in ("inventory", "rule"):
            blocked(package(HISTORY, **{k: v for k, v in records.items() if k != key}), "schema")
        for change in (dict(created=1101), dict(M=d)):
            blocked(history(jobs=[red, dict(retry, **change), second]), "conflict")
        blocked(history(jobs=[*jobs, dict(second, seconds=4)]), "conflict")
        blocked(history(merges=[x, y, dict(x, green=False)]), "conflict")
        blocked(replace_second(created=2000), "boundary")
        blocked(replace_second(created=99), "boundary")
        blocked(replace_second(created=100.0), "boundary")
        blocked(replace_second(state="?"), "state")
        blocked(replace_second(M=h), "M")
        blocked(replace_second(extra=1), "schema")
        for k in ("run", "attempt", "job", "check"):
            for v in (0, 4.0):
                blocked(replace_second(**{k: v}), "boundary")
        for key, value in [("pr", True), ("pr", 0)]:
            blocked(history(merges=[x, dict(y, **{key: value})]), "boundary")
        for bad in ("?", "Z"*40):
            blocked(history(merges=[x, dict(y, M=bad)], jobs=[red, retry, dict(second, M=bad)]), "boundary")
        for key, value in [("tree", "?"), ("pr_tree", "?"), ("green", 1), ("complete", 1)]:
            blocked(history(merges=[dict(x, **{key: value}), y]), "subset", (1, 3))
        for changes in (dict(complete=False), dict(green=False), dict(pr_tree=other)):
            changed = ledger(history(merges=[dict(x, **changes), y]))
            assert [r["measured"] for r in changed["rows"]] == [2, 0, 6, 0], changes
            assert changed["rows"][1]["differences"] == {"1": [1, None]}
            assert not changed["confirmed"]
        no_seconds = {k: v for k, v in second.items() if k != "seconds"}
        blocked(history(jobs=[red, retry, no_seconds]), "seconds", (2,))
        dual = ledger(history(jobs=[red, retry, no_seconds], merges=[dict(x, tree="?"), y]))
        assert [row.get("missing") for row in dual["rows"]] == [None, "subset", "seconds", "subset"]
        for v in (-1, True):
            blocked(replace_second(seconds=v), "seconds", (2,))
        blocked(history(jobs=[dict(red, seconds=None), retry, second]), "seconds", (2, 3))
        for changes in [dict(resolution=""), dict(state="success"), dict(seconds=61)]:
            assert not ledger(history(jobs=[dict(red, **changes), retry, second]))["confirmed"]
        assert not ledger(history(jobs=[dict(red, state="success"), retry, dict(second, state="failed")]))["confirmed"]
        assert not ledger(replace_second(state="failed"))["confirmed"]
        wrong_ids = [[dict(run=9, value=2)], *original[1:]]
        assert not ledger(history(original=wrong_ids))["confirmed"]
        assert not ledger(history(original=[[]]*4))["confirmed"]

    # The oracle is independent of both the implementation and the historical result.
    unavailable = "missing not_measured pages schema hash unfinished partial".split()
    excluded = ("source window conflict clock no_source no_ci run_tie no_attempt attempt_tie run_identity push_time "
                "skipped cancelled not_run owner_waived mixed id run checkout definition gate push_checkout "
                "head_checkout parents workflow cost receipt m8 ambiguous squash rebase queue multi dispatch time git "
                "ancestry diff plan logic environment future").split()
    assert sorted(REJECTED) == sorted(excluded) and sorted(INCOMPLETE) == sorted(unavailable)
    def grouping(screens, expected, reason):
        grouped = reconcile(p, digest(p), screens)
        assert grouped["rows"] == report["rows"] and not grouped["confirmed"]
        groups = {"screenable": [], "excluded": [], "not_measured": []}
        groups[expected].append([sha, reason])
        groups["not_measured"].append([d, "missing"])
        assert grouped["groups"] == groups, (screens, groups, grouped["groups"])
    for reason in [*unavailable, *excluded, "failed", "screenable"]:
        src_result = dict(M=sha, phase=SOURCE, reason=reason)
        actual_result = dict(M=sha, phase=ACTUAL, reason=reason)
        base_group = "not_measured" if reason in unavailable else "excluded"
        grouping([src_result], "not_measured" if reason == OK else base_group, "missing" if reason == OK else reason)
        grouping([receipt, actual_result], "screenable" if reason in ("screenable", "failed") else base_group, reason)
        if reason != OK:
            grouping([different, src_result], base_group, reason)
    grouping([receipt, failed], OK, "failed")
    grouping([failed], OK, "failed")
    grouping([dict(failed, phase=SOURCE), different], "excluded", "failed")
    grouping([dict(different, reason="no_ci")], EXCLUDED, "no_ci")
    grouping([receipt, receipt, different, different], OK, OK)
    for bad in [[dict(M=sha)], [dict(M=sha, phase=SOURCE)], [dict(receipt, reason="?")],
                [dict(receipt, phase="other")], [receipt, dict(receipt, reason="failed")], [failed, different]]:
        grouping(bad, NA, "schema")
    for bad, count in [({"M": sha}, 0), (["M"], 1), ([{}], 1), ([None], 1), (None, 0)]:
        grouped = reconcile(p, digest(p), bad)
        assert grouped["unlinked_screens"] == count and grouped["rows"] == report["rows"], bad
    for bad in (None, [], [{}], [None], [dict(M=h)]):
        grouping(bad, NA, "missing")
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
        # Prove exclusive creation independently of the filesystem write-protection bit.
        path.chmod(0o600)
        with TestCase().assertRaises(FileExistsError):
            invoke(src)
        (Path(folder) / frozen).chmod(0o400)
        assert invoke(dict(src, pages=False))[1] is False
        post, passed = invoke(package(ACTUAL, receipt=frozen, M=sha, m8=None, runs=[green]), frozen)
        assert passed and json.loads(post.read_text())["reason"] == OK
        for key, reason in [("x", "pin"), (frozen, "receipt")]:
            with TestCase().assertRaisesRegex(ValueError, "^" + reason + "$"):
                invoke(package(ACTUAL), key, root=folder if key == "x" else other_folder)
        # Exercise the real entry point separately. Bad evidence must never erase R6 rows.
        import subprocess
        def cli(root, key, *screens):
            cmd = [sys.executable, "-B", __file__, HISTORY, key, root, *screens]
            proc = subprocess.run(cmd, input=json.dumps(p), text=True, capture_output=True, check=False)
            assert proc.returncode == 1 and not proc.stderr, proc
            out_file = Path(root, proc.stdout.strip())
            data = json.loads(out_file.read_text("utf-8"))
            assert out_file.name == digest(data) and not out_file.stat().st_mode & 0o222
            return data
        assert cli(folder, digest(p)).get("rows") == report["rows"]
        broken = cli(other_folder, digest(p), "?", frozen)
        assert broken["rows"] == report["rows"] and broken["unlinked_screens"] == 2
        assert all(r["missing"] == "hash" for r in cli(folder, "bad")["rows"])
        assert cli(folder, digest(p), frozen, post.name)["groups"][OK] == [[sha, OK]]
        hist, passed = invoke(p, frozen, post.name, "bad")
        assert not passed and json.loads(hist.read_text())["rows"] == report["rows"]
        with patch.dict(globals(), TARGET=(2, 1, 6, 3)):
            assert invoke(p)[1] is True
            assert invoke(p, "unreadable")[1] is False
    print("PASS r01_p2004 r02_p2004 r03_p2004 r04_p2004 r05_p2004 r06_xep_hang r07_thieu r08_nguon")

def offline(mode, pin, directory, *args, stream=sys.stdin):
    folder = Path(directory).resolve(strict=True)
    need(not folder.is_relative_to(Path(__file__).resolve().parents[1]), "output")
    need(mode == HISTORY or (mode in (SOURCE, ACTUAL) and len(args) == int(mode == ACTUAL)), "mode")
    def read(key):
        need(oid(key, 64), "pin")
        item = json.loads((folder / key).read_text("utf-8"))
        need(digest(item) == key and isinstance(item, dict), "receipt")
        return item
    if mode == HISTORY:
        screens = []
        for key in args:
            try:
                screens.append(read(key))
            except (OSError, ValueError):
                screens.append(None)
        report = reconcile(json.load(stream), pin, screens)
    else:
        receipt = read(args[0]) if mode == ACTUAL else None
        report = evaluate(json.load(stream), pin, receipt, *args)
    path = folder / digest(report)
    with path.open("x", encoding="utf-8") as f:
        json.dump(report, f, sort_keys=True)
    path.chmod(0o400)
    return path, report.get("confirmed", report.get("reason") == OK) and not report.get("unlinked_screens")

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) >= 4:
        path, passed = offline(*sys.argv[1:])
        print(path.name)
        sys.exit(int(not passed))
    else:
        sys.exit("--selftest | SCHEMA PIN OUTSIDE_DIR [RECEIPT_PIN ...] < package.json")
