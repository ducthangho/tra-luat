import json
import hashlib
def _is_bool(v): return type(v) is bool
def _is_str(v): return type(v) is str and not any("\ud800" <= c <= "\udfff" for c in v)
def _is_ne_str(v): return _is_str(v) and len(v) > 0
def _is_pos_int(v): return type(v) is int and v > 0
def _is_nonneg_int(v): return type(v) is int and v >= 0
def _is_hex64(v): return type(v) is str and len(v) == 64 and all("0" <= c <= "9" or "a" <= c <= "f" for c in v)
def _is_json(v):
    if v is None or type(v) is bool or type(v) is int: return True
    if type(v) is str: return _is_str(v)
    if type(v) is list: return all(_is_json(x) for x in v)
    if type(v) is dict: return all(_is_str(k) and _is_json(val) for k, val in v.items())
    return False
def _copy(v):
    if type(v) is dict: return {k: _copy(val) for k, val in v.items()}
    if type(v) is list: return [_copy(x) for x in v]
    return v
def _digest(v):
    raw = json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
def _eq(a, b):
    if type(a) is not type(b): return False
    if type(a) is dict: return set(a.keys()) == set(b.keys()) and all(_eq(a[k], b[k]) for k in a.keys())
    if type(a) is list: return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    return a == b
def _valid_genesis(g):
    keys = {"mission_id", "revision", "plan_hash", "state", "state_revision", "budget"}
    if type(g) is not dict or set(g.keys()) != keys: return False
    return _is_ne_str(g["mission_id"]) and _is_pos_int(g["revision"]) and _is_hex64(g["plan_hash"]) and g["state"] == "proposed" and type(g["state_revision"]) is int and g["state_revision"] == 0 and _is_nonneg_int(g["budget"])
def _valid_fact(f):
    req = ("object_id", "created_at", "command_id", "actor", "decision_id", "mission_id", "revision", "plan_hash", "expected_state", "expected_state_revision")
    if type(f) is not dict or not all(k in f for k in req): return False
    if len(f) != len(req): return False
    return _is_pos_int(f["object_id"]) and _is_nonneg_int(f["created_at"]) and _is_ne_str(f["command_id"]) and _is_ne_str(f["actor"]) and _is_ne_str(f["decision_id"]) and _is_ne_str(f["mission_id"]) and _is_pos_int(f["revision"]) and _is_hex64(f["plan_hash"]) and _is_ne_str(f["expected_state"]) and _is_nonneg_int(f["expected_state_revision"])
def _valid_event(ev, genesis, by_oid):
    ekeys = {"event_id", "fingerprint", "object_id", "decision_id", "checkpoint", "state_hash", "prev_event_hash", "event_hash"}
    ckeys = {"mission_id", "revision", "plan_hash", "state", "state_revision", "budget", "last_consumed_event_id"}
    if type(ev) is not dict or set(ev.keys()) != ekeys or type(ev["checkpoint"]) is not dict or set(ev["checkpoint"].keys()) != ckeys: return False
    cp = ev["checkpoint"]
    if not (_is_ne_str(ev["event_id"]) and _is_hex64(ev["fingerprint"]) and _is_pos_int(ev["object_id"]) and _is_ne_str(ev["decision_id"]) and _is_hex64(ev["state_hash"]) and _is_hex64(ev["prev_event_hash"]) and _is_hex64(ev["event_hash"])): return False
    if not (_is_ne_str(cp["mission_id"]) and _is_pos_int(cp["revision"]) and _is_hex64(cp["plan_hash"]) and cp["state"] == "running" and type(cp["state_revision"]) is int and cp["state_revision"] == 1 and _is_nonneg_int(cp["budget"]) and _is_ne_str(cp["last_consumed_event_id"])): return False
    if cp["mission_id"] != genesis["mission_id"] or cp["revision"] != genesis["revision"] or cp["plan_hash"] != genesis["plan_hash"] or cp["last_consumed_event_id"] != ev["event_id"]: return False
    if cp["budget"] != genesis["budget"]: return False
    body = {k: val for k, val in ev.items() if k != "event_hash"}
    if ev["state_hash"] != _digest(cp) or ev["prev_event_hash"] != _digest(genesis) or ev["event_hash"] != _digest(body) or ev["object_id"] not in by_oid: return False
    fact, fp = by_oid[ev["object_id"]]
    return fp == ev["fingerprint"] and fact["command_id"] == ev["event_id"] and fact["decision_id"] == ev["decision_id"] and fact["mission_id"] == genesis["mission_id"] and fact["revision"] == genesis["revision"] and fact["plan_hash"] == genesis["plan_hash"] and fact["expected_state"] == "proposed" and fact["expected_state_revision"] == 0
def _valid_grant_binding(g, fact, fp):
    gkeys = {"fingerprint", "actor", "decision_id", "mission_id", "revision", "plan_hash", "command_id", "allowlisted", "maintain", "owner_decided", "in_window"}
    if type(g) is not dict or set(g.keys()) != gkeys or not _is_json(g): return False
    if not (_is_bool(g["allowlisted"]) and _is_bool(g["maintain"]) and _is_bool(g["owner_decided"]) and _is_bool(g["in_window"])): return False
    if not (_is_hex64(g["fingerprint"]) and _is_ne_str(g["actor"]) and _is_ne_str(g["decision_id"]) and _is_ne_str(g["mission_id"]) and _is_pos_int(g["revision"]) and _is_hex64(g["plan_hash"]) and _is_ne_str(g["command_id"])): return False
    if g["fingerprint"] != fp: return False
    if g["actor"] != fact["actor"]: return False
    if g["decision_id"] != fact["decision_id"]: return False
    if g["mission_id"] != fact["mission_id"]: return False
    if g["revision"] != fact["revision"]: return False
    if g["plan_hash"] != fact["plan_hash"]: return False
    if g["command_id"] != fact["command_id"]: return False
    return True
def _is_denied(g):
    if not g["allowlisted"]: return True
    if not g["maintain"]: return True
    if not g["owner_decided"]: return True
    if not g["in_window"]: return True
    return False
def _is_mismatch(fact, genesis):
    if fact["mission_id"] != genesis["mission_id"]: return True
    if fact["revision"] != genesis["revision"]: return True
    if fact["plan_hash"] != genesis["plan_hash"]: return True
    return False
def _is_stale(fact, cur_state, cur_rev):
    if fact["expected_state"] != cur_state: return True
    if fact["expected_state_revision"] != cur_rev: return True
    if cur_state != "proposed": return True
    return False
def reconcile(snapshot, evidence, fault=None):
    if type(evidence) is not dict: return (_copy(snapshot), "BUSY", False)
    if "exclusive" not in evidence or not _is_bool(evidence["exclusive"]) or not evidence["exclusive"]: return (_copy(snapshot), "BUSY", False)
    if "complete" not in evidence or not _is_bool(evidence["complete"]) or not evidence["complete"]: return (_copy(snapshot), "HOLD", False)
    if fault is not None and (type(fault) is not str or fault not in ("before_append", "after_append", "after_projection", "before_audit", "after_audit")): return (_copy(snapshot), "PAUSE", False)
    if set(evidence.keys()) != {"exclusive", "complete", "witness", "max_backlog", "page_size", "grants"} or not _is_pos_int(evidence["max_backlog"]) or not _is_pos_int(evidence["page_size"]) or type(evidence["grants"]) is not dict or not all(_is_str(k) for k in evidence["grants"].keys()): return (_copy(snapshot), "PAUSE", False)
    w = evidence["witness"]
    if type(w) is not dict or set(w.keys()) != {"events", "rejected"} or type(w["events"]) is not list or type(w["rejected"]) is not list or len(w["events"]) > 1 or not all(_is_hex64(x) for x in w["events"]) or not all(_is_hex64(x) for x in w["rejected"]): return (_copy(snapshot), "PAUSE", False)
    if type(snapshot) is not dict or set(snapshot.keys()) != {"genesis", "facts", "journal", "projection", "audit"} or not _is_json(snapshot): return (_copy(snapshot), "PAUSE", False)
    genesis, facts, journal, projection, audit = snapshot["genesis"], snapshot["facts"], snapshot["journal"], snapshot["projection"], snapshot["audit"]
    if not _valid_genesis(genesis) or type(facts) is not list or type(journal) is not list or len(journal) > 1 or type(audit) is not list: return (_copy(snapshot), "PAUSE", False)
    by_oid, cmd_to_oid, deduped = {}, {}, []
    for f in facts:
        if not _valid_fact(f): return (_copy(snapshot), "PAUSE", False)
        fp, oid, cid = _digest(f), f["object_id"], f["command_id"]
        if oid in by_oid:
            if by_oid[oid][1] != fp or not _eq(by_oid[oid][0], f): return (_copy(snapshot), "PAUSE", False)
        else:
            if cid in cmd_to_oid: return (_copy(snapshot), "PAUSE", False)
            by_oid[oid], cmd_to_oid[cid] = (f, fp), oid
            deduped.append((f, fp))
    if len(journal) == 1 and not _valid_event(journal[0], genesis, by_oid): return (_copy(snapshot), "PAUSE", False)
    seen_audit = set()
    for a in audit:
        if type(a) is not dict or set(a.keys()) != {"object_id", "fingerprint", "reason"} or not _is_pos_int(a["object_id"]) or not _is_hex64(a["fingerprint"]) or a["reason"] not in ("denied", "mismatch", "stale") or a["object_id"] in seen_audit or a["object_id"] not in by_oid or by_oid[a["object_id"]][1] != a["fingerprint"]: return (_copy(snapshot), "PAUSE", False)
        if len(journal) == 1 and (a["object_id"] == journal[0]["object_id"] or a["fingerprint"] == journal[0]["fingerprint"]): return (_copy(snapshot), "PAUSE", False)
        seen_audit.add(a["object_id"])
    if w["events"] != [_digest(e) for e in journal]: return (_copy(snapshot), "PAUSE", False)
    if w["rejected"] != [_digest(a) for a in audit]: return (_copy(snapshot), "PAUSE", False)
    accepted_ids = {e["object_id"] for e in journal}
    rejected_ids = {a["object_id"] for a in audit}
    done_ids = accepted_ids | rejected_ids
    pending, grants = [item for item in deduped if item[0]["object_id"] not in done_ids], evidence["grants"]
    if len(journal) == 1:
        cp = journal[0]["checkpoint"]
        if not _eq(projection, cp):
            out = _copy(snapshot)
            out["projection"] = _copy(cp)
            return (out, "RECOVERED", len(pending) > 0)
    elif projection is not None and not _eq(projection, genesis): return (_copy(snapshot), "PAUSE", False)
    backlog_count = len(pending)
    if backlog_count > evidence["max_backlog"]: return (_copy(snapshot), "PAUSE", False)
    if len(pending) == 0: return (_copy(snapshot), "IDLE", False)
    keyed = [(item[0]["created_at"], item[0]["object_id"], item[0], item[1]) for item in pending]
    ordered = [entry[2:] for entry in sorted(keyed)]
    page_size, out = evidence["page_size"], _copy(snapshot)
    for fact, fp in ordered[:page_size]:
        oid_key = str(fact["object_id"])
        if oid_key not in grants: return (out, "HOLD", False)
        denied = False
        if oid_key in grants:
            g = grants[oid_key]
            if not _valid_grant_binding(g, fact, fp): return (out, "HOLD", False)
            denied = _is_denied(g)
        cur = genesis if out["projection"] is None else out["projection"]
        mismatch, stale = _is_mismatch(fact, genesis), _is_stale(fact, cur["state"], cur["state_revision"])
        reasons = [("denied", denied), ("mismatch", mismatch), ("stale", stale)]
        chosen = [name for name, hit in reasons if hit]
        if len(chosen) > 0:
            if fault == "before_audit": return (out, "INTERRUPTED", False)
            out["audit"].append({"object_id": fact["object_id"], "fingerprint": fp, "reason": chosen[0]})
            if fault == "after_audit": return (out, "INTERRUPTED", False)
        else:
            cp = {"mission_id": genesis["mission_id"], "revision": genesis["revision"], "plan_hash": genesis["plan_hash"], "state": "running", "state_revision": 1, "budget": genesis["budget"], "last_consumed_event_id": fact["command_id"]}
            ev_body = {"event_id": fact["command_id"], "fingerprint": fp, "object_id": fact["object_id"], "decision_id": fact["decision_id"], "checkpoint": cp, "state_hash": _digest(cp), "prev_event_hash": _digest(genesis)}
            ev = _copy(ev_body)
            ev["event_hash"] = _digest(ev_body)
            if fault == "before_append": return (out, "INTERRUPTED", False)
            out["journal"].append(ev)
            if fault == "after_append": return (out, "INTERRUPTED", False)
            out["projection"] = _copy(cp)
            if fault == "after_projection": return (out, "INTERRUPTED", False)
    if len(ordered) > page_size: return (out, "PAGE", True)
    return (out, "DONE", False)
