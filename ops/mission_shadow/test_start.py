import ast, builtins, copy, hashlib, importlib.util, json, pathlib, unittest

ALLOWED_BUILTINS = {"type", "isinstance", "dict", "list", "set", "tuple", "str", "int", "bool", "len", "range", "sorted", "enumerate", "zip", "all", "any", "min", "max", "sum", "abs"}
TYPE_BUILTINS, ALLOWED_METHODS = {"bool", "int", "str", "list", "dict", "set", "tuple"}, {"get", "items", "values", "keys", "append", "extend", "copy", "pop", "add", "update", "sort", "encode", "hexdigest"}
ALLOWED_NODES = (ast.Module, ast.Import, ast.alias, ast.FunctionDef, ast.arguments, ast.arg, ast.Return, ast.If, ast.For, ast.Assign, ast.Expr, ast.BoolOp, ast.BinOp, ast.BitOr, ast.UnaryOp, ast.Compare, ast.IfExp, ast.Call, ast.Constant, ast.Attribute, ast.Subscript, ast.Name, ast.List, ast.Tuple, ast.Dict, ast.Set, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.comprehension, ast.Slice, ast.keyword, ast.Load, ast.Store, ast.And, ast.Or, ast.Not, ast.Add, ast.Sub, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Is, ast.IsNot, ast.In, ast.NotIn, ast.USub)
M4B_PATTERNS = ('open("x","w")', 'os.open("x",0)', 'io.FileIO("x")', 'subprocess.run([])', 'os.system("x")', 'os.posix_spawn("x",[],{})', 'socket.socket().connect(("127.0.0.1",0))', 'socket.getaddrinfo("x",0)', 'os.environ', 'open("profile")', 'import os', 'import ops.cong_cu', '__import__("os")')
FAMILY_COUNTS, ANCHOR_A, ANCHOR_B = (("M1", 2), ("M2", 21), ("M2R", 2), ("M3", 7), ("M4", 2)), b"import hashlib\n", b"def reconcile(snapshot, evidence, fault=None):\n"

def check_ast_policy(src_bytes):
    if type(src_bytes) is not bytes or b"\r" in src_bytes: return False
    try: tree = ast.parse(src_bytes.decode("utf-8"), mode="exec")
    except (UnicodeDecodeError, SyntaxError, ValueError): return False
    if len(tree.body) < 3 or not isinstance(tree.body[0], ast.Import) or not isinstance(tree.body[1], ast.Import): return False
    if [(a.name, a.asname) for a in tree.body[0].names] != [("json", None)] or [(a.name, a.asname) for a in tree.body[1].names] != [("hashlib", None)]: return False
    fn_defs = tree.body[2:]
    if not all(isinstance(n, ast.FunctionDef) for n in fn_defs): return False
    fn_names = [n.name for n in fn_defs]
    reserved = {"json", "hashlib"} | set(dir(builtins)) | ALLOWED_BUILTINS | set(fn_names)
    if len(set(fn_names)) != len(fn_names) or ({"json", "hashlib"} | set(dir(builtins)) | ALLOWED_BUILTINS) & set(fn_names) or any("__" in n for n in fn_names): return False
    COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
    for fn in fn_defs:
        a, params = fn.args, [p.arg for p in fn.args.args]
        if fn.decorator_list or fn.returns is not None or a.vararg or a.kwarg or a.posonlyargs or a.kwonlyargs or a.kw_defaults or any(not isinstance(d, ast.Constant) for d in a.defaults): return False
        if any(p.annotation is not None for p in a.args) or len(set(params)) != len(params) or any(p in reserved or "__" in p for p in params): return False
        call_funcs, type_refs, type_calls, mod_refs = set(), set(), set(), set()
        is_tcall = lambda n: isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "type" and len(n.args) == 1 and not n.keywords
        for sub in ast.walk(fn):
            if not isinstance(sub, ALLOWED_NODES) or (sub is not fn and isinstance(sub, (ast.FunctionDef, ast.Import))): return False
            if isinstance(sub, ast.Constant) and type(sub.value) not in (str, int, bool, type(None)): return False
            if isinstance(sub, ast.Expr) and not isinstance(sub.value, ast.Call): return False
            if isinstance(sub, ast.Compare) and len(sub.ops) == 1 and isinstance(sub.ops[0], (ast.Is, ast.IsNot)) and is_tcall(sub.left):
                if isinstance(sub.comparators[0], ast.Name) and sub.comparators[0].id in TYPE_BUILTINS: type_calls.add(sub.left); type_refs.add(sub.comparators[0])
                elif is_tcall(sub.comparators[0]): type_calls.add(sub.left); type_calls.add(sub.comparators[0])
        for sub in ast.walk(fn):
            if isinstance(sub, ast.Call):
                f, kws = sub.func, sub.keywords
                is_jdumps = isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and (f.value.id, f.attr) == ("json", "dumps")
                if is_jdumps:
                    knames = [kw.arg for kw in kws]; kvals_ok = all(isinstance(kw.value, ast.Constant) or (isinstance(kw.value, ast.Tuple) and all(isinstance(e, ast.Constant) for e in kw.value.elts)) for kw in kws)
                    if len(sub.args) != 1 or not kvals_ok or any(k is None for k in knames) or len(set(knames)) != len(knames) or not (set(knames) <= {"sort_keys", "separators", "ensure_ascii", "allow_nan"}): return False
                elif kws: return False
                if isinstance(f, ast.Name):
                    if f.id not in (ALLOWED_BUILTINS | set(fn_names)) or (f.id == "type" and sub not in type_calls): return False
                    if f.id == "isinstance" and (len(sub.args) != 2 or not (isinstance(sub.args[1], ast.Name) and sub.args[1].id in TYPE_BUILTINS)): return False
                    if f.id == "isinstance": type_refs.add(sub.args[1])
                    call_funcs.add(f)
                elif isinstance(f, ast.Attribute):
                    call_funcs.add(f)
                    if isinstance(f.value, ast.Name) and f.value.id in ("json", "hashlib"):
                        if (f.value.id, f.attr) not in (("json", "dumps"), ("hashlib", "sha256")): return False
                        mod_refs.add(f.value)
                    elif f.attr not in ALLOWED_METHODS: return False
                else: return False
            if isinstance(sub, ast.Attribute) and (sub not in call_funcs or "__" in sub.attr): return False
            if isinstance(sub, ast.Name) and ("__" in sub.id or (isinstance(sub.ctx, ast.Store) and sub.id in reserved)): return False
        def _bind(t, out):
            if isinstance(t, ast.Name):
                if t.id in reserved or "__" in t.id: return False
                out.add(t.id); return True
            if isinstance(t, ast.Tuple): return all(_bind(e, out) for e in t.elts)
            return isinstance(t, ast.Subscript) and _expr(t.value, out) and _expr(t.slice, out)
        def _expr(node, env):
            if node is None: return True
            if isinstance(node, ast.Name): return node in mod_refs or node in call_funcs or node in type_refs or node.id in env
            if isinstance(node, COMPS):
                cenv = set(env)
                for cg in node.generators:
                    if not _expr(cg.iter, cenv) or not _bind(cg.target, cenv) or not all(_expr(i, cenv) for i in cg.ifs): return False
                return (_expr(node.key, cenv) and _expr(node.value, cenv)) if isinstance(node, ast.DictComp) else _expr(node.elt, cenv)
            return all(_expr(ch, env) for ch in ast.iter_child_nodes(node) if not isinstance(ch, ast.expr_context))
        def _stmts(body, env):
            cur = set(env)
            for st in body:
                if isinstance(st, ast.Assign):
                    if not _expr(st.value, cur) or not all(_bind(t, cur) for t in st.targets): return None
                elif isinstance(st, ast.For):
                    benv = set(cur)
                    if not _expr(st.iter, cur) or not _bind(st.target, benv) or st.orelse or _stmts(st.body, benv) is None: return None
                elif isinstance(st, ast.If):
                    b1, b2 = (_stmts(st.body, cur), _stmts(st.orelse, cur)) if _expr(st.test, cur) else (None, None)
                    if b1 is None or b2 is None: return None
                    cur |= (b1 & b2)
                elif not (isinstance(st, (ast.Return, ast.Expr)) and _expr(st.value, cur)): return None
            return cur
        if _stmts(fn.body, set(params)) is None: return False
    return True
def _load_reconcile_from_bytes(src_bytes):
    if not check_ast_policy(src_bytes): raise AssertionError("ast_policy")
    ns = {}; exec(compile(src_bytes, "ops/mission_shadow/start.py", "exec"), ns); return ns["reconcile"]
def _read_verified_start_bytes():
    spec = importlib.util.find_spec("start"); raw = (pathlib.Path(spec.origin) if spec and spec.origin else pathlib.Path(__file__).with_name("start.py")).read_bytes()
    if not check_ast_policy(raw): raise RuntimeError("start.py violated S4b AST closed-list policy")
    return raw
START_BYTES = _read_verified_start_bytes()
RECONCILE, PLAN_HASH = _load_reconcile_from_bytes(START_BYTES), "a" * 64
def _h(obj): return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
def _genesis(): return {"mission_id": "m-1814", "revision": 1, "plan_hash": PLAN_HASH, "state": "proposed", "state_revision": 0, "budget": 5}
def _fact(oid=1, ts=100, cid=None, actor="ducthangho", did="dec-1", mid="m-1814", rev=1, ph=PLAN_HASH, est="proposed", esr=0): return {"object_id": oid, "created_at": ts, "command_id": cid or f"cmd-{oid}", "actor": actor, "decision_id": did, "mission_id": mid, "revision": rev, "plan_hash": ph, "expected_state": est, "expected_state_revision": esr}
def _grant(fact, allowlisted=True, maintain=True, owner_decided=True, in_window=True): return {"fingerprint": _h(fact), "actor": fact["actor"], "decision_id": fact["decision_id"], "mission_id": fact["mission_id"], "revision": fact["revision"], "plan_hash": fact["plan_hash"], "command_id": fact["command_id"], "allowlisted": allowlisted, "maintain": maintain, "owner_decided": owner_decided, "in_window": in_window}
def _oracle_event(genesis, fact):
    cp = {"mission_id": genesis["mission_id"], "revision": genesis["revision"], "plan_hash": genesis["plan_hash"], "state": "running", "state_revision": 1, "budget": genesis["budget"], "last_consumed_event_id": fact["command_id"]}
    body = {"event_id": fact["command_id"], "fingerprint": _h(fact), "object_id": fact["object_id"], "decision_id": fact["decision_id"], "checkpoint": cp, "state_hash": _h(cp), "prev_event_hash": _h(genesis)}
    return dict(body, event_hash=_h(body)), cp
def _witness(journal=(), audit=()): return {"events": [_h(e) for e in journal], "rejected": [_h(a) for a in audit]}
def _snap(facts=(), journal=(), projection="GENESIS", audit=()):
    g = _genesis(); return {"genesis": g, "facts": copy.deepcopy(list(facts)), "journal": copy.deepcopy(list(journal)), "projection": copy.deepcopy(g) if projection == "GENESIS" else copy.deepcopy(projection), "audit": copy.deepcopy(list(audit))}
def _ev(grants=None, witness=None, exclusive=True, complete=True, max_backlog=5, page_size=5): return {"exclusive": exclusive, "complete": complete, "witness": copy.deepcopy(witness or _witness()), "max_backlog": max_backlog, "page_size": page_size, "grants": copy.deepcopy(grants if grants is not None else {})}
def _call(fn, snap, ev, fault=None):
    s0, e0 = copy.deepcopy(snap), copy.deepcopy(ev); res = fn(snap, ev, fault) if fault is not None else fn(snap, ev)
    if snap != s0 or ev != e0: raise AssertionError("input_mutated")
    return res
def build_mutant_table():
    s1, s2, s3, s4 = "test_S1_ordering_pagination_and_wakeup", "test_S2_boundaries_and_rejection_reasons", "test_S3_faults_recovery_and_witness", "test_S4_backlog_dedup_conflicts_and_concurrency"
    rows = [("M1-1", b"ordered = [entry[2:] for entry in sorted(keyed)]", b"ordered = pending", [(s1, "s1_order")]), ("M1-2", b'if cur_state != "proposed": return True', b"if False: return True", [(s1, "s1_single_event")]), ("M2-1", b'if "exclusive" not in evidence or not _is_bool(evidence["exclusive"]) or not evidence["exclusive"]:', b"if False:", [(s2, "s2_exclusive")]), ("M2-2", b'if "complete" not in evidence or not _is_bool(evidence["complete"]) or not evidence["complete"]:', b"if False:", [(s2, "s2_complete")]), ("M2-3", b'if oid_key not in grants: return (out, "HOLD", False)', b'if False: return (out, "HOLD", False)', [(s2, "s2_grant_exists")]), ("M2-4", b"def _is_bool(v): return type(v) is bool", b"def _is_bool(v): return isinstance(v, int)", [(s2, "s2_bool_type")]), ("M2-5", b"if len(f) != len(req): return False", b"if False: return False", [(s2, "s2_fact_extra_key")]), ("M2-6", b'if g["fingerprint"] != fp: return False', b"if False: return False", [(s2, "s2_bind_fingerprint")])]
    rows += [(f"M2-{i}", f'if g["{k}"] != fact["{k}"]: return False'.encode(), b"if False: return False", [(s2, f"s2_bind_{k}")]) for i, k in enumerate(("actor", "decision_id", "mission_id", "revision", "plan_hash", "command_id"), 7)]
    rows += [(f"M2-{i}", f'if not g["{k}"]: return True'.encode(), b"if False: return True", [(s2, f"s2_{k}")]) for i, k in enumerate(("allowlisted", "maintain", "owner_decided", "in_window"), 13)]
    rows += [(f"M2-{i}", f'if fact["{k}"] != genesis["{k}"]: return True'.encode(), b"if False: return True", [(s2, f"s2_genesis_{k}")]) for i, k in enumerate(("mission_id", "revision", "plan_hash"), 17)]
    r_src = b'reasons = [("denied", denied), ("mismatch", mismatch), ("stale", stale)]'
    m31_a, m31_r = b'            out["journal"].append(ev)\n            if fault == "after_append": return (out, "INTERRUPTED", False)\n            out["projection"] = _copy(cp)', b'            out["projection"] = _copy(cp)\n            out["journal"].append(ev)\n            if fault == "after_append": return (out, "INTERRUPTED", False)'
    m37_a, m37_r = b'        if not _eq(projection, cp):\n            out = _copy(snapshot)\n            out["projection"] = _copy(cp)\n            return (out, "RECOVERED", len(pending) > 0)', b'        if not _eq(projection, cp):\n            af, afp = by_oid[journal[0]["object_id"]]\n            ag = grants.get(str(af["object_id"]))\n            if not _valid_grant_binding(ag, af, afp) or _is_denied(ag): return (_copy(snapshot), "HOLD", False)\n            out = _copy(snapshot)\n            out["projection"] = _copy(cp)\n            return (out, "RECOVERED", len(pending) > 0)'
    rows += [("M2-20", b'if fact["expected_state"] != cur_state: return True', b"if False: return True", [(s2, "s2_expected_state")]), ("M2-21", b'if fact["expected_state_revision"] != cur_rev: return True', b"if False: return True", [(s2, "s2_expected_rev")]), ("M2R-1", r_src, b'reasons = [("mismatch", mismatch), ("denied", denied), ("stale", stale)]', [(s2, "s2_reason_priority_denied")]), ("M2R-2", r_src, b'reasons = [("denied", denied), ("stale", stale), ("mismatch", mismatch)]', [(s2, "s2_reason_priority_mismatch")]), ("M3-1", m31_a, m31_r, [(s3, "s3_write_order")]), ("M3-2", b'accepted_ids = {e["object_id"] for e in journal}', b"accepted_ids = set()", [(s3, "s3_dedup_accepted")]), ("M3-3", b'rejected_ids = {a["object_id"] for a in audit}', b"rejected_ids = set()", [(s3, "s3_dedup_rejected")]), ("M3-4", b'if cp["budget"] != genesis["budget"]: return False', b"if False: return False", [(s3, "s3_budget_semantic")]), ("M3-5", b'if w["events"] != [_digest(e) for e in journal]: return (_copy(snapshot), "PAUSE", False)', b'if False: return (_copy(snapshot), "PAUSE", False)', [(s3, "s3_witness_events")]), ("M3-6", b'if w["rejected"] != [_digest(a) for a in audit]: return (_copy(snapshot), "PAUSE", False)', b'if False: return (_copy(snapshot), "PAUSE", False)', [(s3, "s3_witness_rejected")]), ("M3-7", m37_a, m37_r, [("test_S3_recovery_without_grant", "recovery_status"), ("test_S3_recovery_readonly_grant", "recovery_status")]), ("M4-1", b'if backlog_count > evidence["max_backlog"]: return (_copy(snapshot), "PAUSE", False)', b'if False: return (_copy(snapshot), "PAUSE", False)', [(s4, "s4_max_backlog")]), ("M4-2", b"backlog_count = len(pending)", b'backlog_count = len([f for f in facts if f["object_id"] not in done_ids])', [(s4, "s4_dup_page_merge")])]
    for idx, pat in enumerate(M4B_PATTERNS, 1): t = pat.strip().encode("utf-8"); rows += [(f"M4B-{idx}a", ANCHOR_A, ANCHOR_A + t + b"\n", [("test_S4b_ast_closed_policy", "s4b_ast_policy")]), (f"M4B-{idx}b", ANCHOR_B, ANCHOR_B + b"    " + t + b"\n", [("test_S4b_ast_closed_policy", "s4b_ast_policy")])]
    return rows
def expected_mutant_ids(): return [f"{fam}-{i}" for fam, cnt in FAMILY_COUNTS for i in range(1, cnt + 1)] + [f"M4B-{i}{suf}" for i in range(1, len(M4B_PATTERNS) + 1) for suf in ("a", "b")]
def verify_mutant_audit(src_bytes, table, records):
    exp_ids = expected_mutant_ids()
    if len(exp_ids) != 60 or [r[0] for r in table] != exp_ids or [r["id"] for r in records] != exp_ids: return False
    seen_pairs, src_sha, m4b_exp = set(), hashlib.sha256(src_bytes).hexdigest(), {}
    for idx, pat in enumerate(M4B_PATTERNS, 1): t = pat.strip().encode("utf-8"); m4b_exp[f"M4B-{idx}a"], m4b_exp[f"M4B-{idx}b"] = (ANCHOR_A, ANCHOR_A + t + b"\n"), (ANCHOR_B, ANCHOR_B + b"    " + t + b"\n")
    for (mid, anc, rep, specs), rec in zip(table, records):
        if (anc, rep) in seen_pairs or anc == rep or src_bytes.count(anc) != 1: return False
        seen_pairs.add((anc, rep)); pos = src_bytes.find(anc)
        if mid in m4b_exp and ((anc, rep) != m4b_exp[mid] or not anc.endswith(b"\n") or (pos != 0 and src_bytes[pos - 1 : pos] != b"\n")): return False
        expected_bytes = src_bytes[:pos] + rep + src_bytes[pos + len(anc) :]
        if rec["pos"] != pos or rec["actual_bytes"] != expected_bytes or rec["before"] != src_sha or rec["after"] != hashlib.sha256(expected_bytes).hexdigest() or rec["before"] == rec["after"]: return False
        if rec["result"] != "KILLED" or rec["case"] != specs[0][0] or rec["label"] != specs[0][1]: return False
    return True
class MissionShadowStartTest(unittest.TestCase):
    fn = staticmethod(RECONCILE)
    def test_S4b_ast_closed_policy(self):
        self.assertTrue(check_ast_policy(START_BYTES), "s4b_ast_policy")
        f1 = _fact(1, 100); ev1, cp1 = _oracle_event(_genesis(), f1); out, status, wake = _call(self.fn, _snap([f1]), _ev({"1": _grant(f1)}))
        self.assertEqual((status, wake, out["journal"], out["projection"], out["audit"]), ("DONE", False, [ev1], cp1, []), "s4b_positive_oracle")
        bad = [b'"doc"\n' + START_BYTES, b"X = 1\n" + START_BYTES, START_BYTES + b'if __name__ == "__main__":\n    pass\n', START_BYTES.replace(b"import json", b"import json as j", 1), START_BYTES.replace(b"import json", b"from json import dumps", 1)]
        bad += [START_BYTES.replace(ANCHOR_B, ANCHOR_B + s, 1) for s in (b"    json = 1\n", b"    len = 1\n", b"    _copy = 1\n", b"    class C:\n        pass\n", b"    f = lambda x: x\n", b"    x = snapshot.keys\n", b'    x = "a".split()\n', b'    x = ord("a")\n', b"    x = sorted([1], key=len)\n", b'    x = sorted(["x"], key=open)\n', b'    x = max(["import os"], key=exec)\n', b"    y = [1]\n    y.sort(key=print)\n", b'    x = min(["1+1"], key=eval)\n', b"    x = open\n", b"    x = json.dumps(snapshot, default=type(snapshot))\n", b"    x = json.dumps(snapshot, cls=type(type(snapshot)))\n", b'    c = type("C", (), {})\n', b"    t = type(snapshot)\n", b"    x = sorted([1], reverse=True)\n", b"    x = unbound_name\n", b"    x = later\n    later = 1\n", b"    _ = [z for z in z]\n", b"    _ = [1 for z in ()]\n    x = z\n", b"    x = json.loads('{}')\n")]
        for sample in bad: self.assertFalse(check_ast_policy(sample), "s4b_negative_samples")
    def test_S1_ordering_pagination_and_wakeup(self):
        f_denied, f_ok, f_stale = _fact(2, 50, "cmd-2"), _fact(3, 50, "cmd-3"), _fact(1, 60, "cmd-1")
        grants = {"2": _grant(f_denied, maintain=False), "3": _grant(f_ok), "1": _grant(f_stale)}
        ev_expected, cp_expected = _oracle_event(_genesis(), f_ok)
        aud_denied, aud_stale = {"object_id": 2, "fingerprint": _h(f_denied), "reason": "denied"}, {"object_id": 1, "fingerprint": _h(f_stale), "reason": "stale"}
        s1, st1, w1 = _call(self.fn, _snap([f_stale, f_ok, f_denied]), _ev(grants, _witness(), page_size=1, max_backlog=3))
        self.assertEqual((st1, w1, s1["journal"], s1["audit"]), ("PAGE", True, [], [aud_denied]), "s1_order")
        s2, st2, w2 = _call(self.fn, s1, _ev(grants, _witness(s1["journal"], s1["audit"]), page_size=1, max_backlog=3))
        self.assertEqual((st2, w2, s2["journal"], s2["projection"], s2["audit"]), ("PAGE", True, [ev_expected], cp_expected, [aud_denied]), "s1_order")
        s3, st3, w3 = _call(self.fn, s2, _ev(grants, _witness(s2["journal"], s2["audit"]), page_size=1, max_backlog=3))
        self.assertEqual((st3, w3, s3["journal"], s3["projection"], s3["audit"]), ("DONE", False, [ev_expected], cp_expected, [aud_denied, aud_stale]), "s1_single_event")
        s4, st4, w4 = _call(self.fn, s3, _ev(grants, _witness(s3["journal"], s3["audit"]), page_size=1, max_backlog=3))
        self.assertEqual((st4, w4, s4), ("IDLE", False, s3), "s1_idle")
        r1, _, _ = _call(self.fn, _snap([f_ok, f_denied, f_stale]), _ev(grants, _witness(), page_size=2, max_backlog=3))
        r2, rst, rw = _call(self.fn, r1, _ev(grants, _witness(r1["journal"], r1["audit"]), page_size=2, max_backlog=3))
        self.assertEqual((rst, rw, r2["journal"], r2["projection"], r2["audit"]), ("DONE", False, s3["journal"], s3["projection"], s3["audit"]), "s1_wake_schedule")
        f_run1 = _fact(4, 70, "cmd-4", est="running", esr=1)
        s_m12, st_m12, w_m12 = _call(self.fn, _snap([f_denied, f_ok, f_run1]), _ev(dict(grants, **{"4": _grant(f_run1)}), _witness(), page_size=3, max_backlog=3))
        self.assertEqual((st_m12, w_m12, len(s_m12["journal"]), s_m12["audit"][-1]["reason"]), ("DONE", False, 1, "stale"), "s1_single_event")

    def test_S2_boundaries_and_rejection_reasons(self):
        f = _fact(1, 100); g = _grant(f); f_extra = dict(f, maintain=True)
        self.assertEqual(_call(self.fn, _snap([f]), _ev({"1": g}, exclusive=False))[1:], ("BUSY", False), "s2_exclusive")
        self.assertEqual(_call(self.fn, _snap([f]), _ev({"1": g}, complete=False))[1:], ("HOLD", False), "s2_complete")
        self.assertEqual(_call(self.fn, _snap([f]), _ev({}))[1:], ("HOLD", False), "s2_grant_exists")
        for bflag in ("allowlisted", "maintain", "owner_decided", "in_window"): self.assertEqual(_call(self.fn, _snap([f]), _ev({"1": dict(g, **{bflag: 1})}))[1:], ("HOLD", False), "s2_bool_type")
        self.assertEqual(_call(self.fn, _snap([f]), _ev({"1": dict(g, extra=True)}))[1:], ("HOLD", False), "s2_grant_extra_key")
        self.assertEqual(_call(self.fn, _snap([f]), _ev({"1": {k: v for k, v in g.items() if k != "in_window"}}))[1:], ("HOLD", False), "s2_grant_missing_key")
        self.assertEqual(_call(self.fn, _snap([f_extra]), _ev({"1": _grant(f_extra)}))[1:], ("PAUSE", False), "s2_fact_extra_key")
        self.assertEqual(_call(self.fn, _snap([_fact(1, 100, rev=2)]), _ev({"1": g}))[1:], ("HOLD", False), "s2_old_grant_hold")
        for field, bad_val in (("fingerprint", "b" * 64), ("actor", "other"), ("decision_id", "d2"), ("mission_id", "m2"), ("revision", 9), ("plan_hash", "c" * 64), ("command_id", "c2")):
            out_b, st_b, wk_b = _call(self.fn, _snap([f]), _ev({"1": dict(g, **{field: bad_val})})); self.assertEqual((st_b, wk_b, out_b["journal"], out_b["audit"]), ("HOLD", False, [], []), f"s2_bind_{field}")
        for flag in ("allowlisted", "maintain", "owner_decided", "in_window"):
            out_d, st_d, _ = _call(self.fn, _snap([f]), _ev({"1": _grant(f, **{flag: False})})); self.assertEqual((st_d, out_d["journal"], out_d["projection"], out_d["audit"]), ("DONE", [], _genesis(), [{"object_id": 1, "fingerprint": _h(f), "reason": "denied"}]), f"s2_{flag}")
        for label, rsn, kw in (("s2_genesis_mission_id", "mismatch", {"mid": "m-other"}), ("s2_genesis_revision", "mismatch", {"rev": 2}), ("s2_genesis_plan_hash", "mismatch", {"ph": "d" * 64}), ("s2_expected_state", "stale", {"est": "running"}), ("s2_expected_rev", "stale", {"esr": 1})):
            fx = _fact(1, 100, **kw); out_x, st_x, _ = _call(self.fn, _snap([fx]), _ev({"1": _grant(fx)})); self.assertEqual((st_x, out_x["journal"], out_x["audit"]), ("DONE", [], [{"object_id": 1, "fingerprint": _h(fx), "reason": rsn}]), label)
        f_all = _fact(1, 100, mid="m-other", rev=2, est="running", esr=1)
        self.assertEqual(_call(self.fn, _snap([f_all]), _ev({"1": _grant(f_all, in_window=False)}))[0]["audit"][0]["reason"], "denied", "s2_reason_priority_denied")
        self.assertEqual(_call(self.fn, _snap([f_all]), _ev({"1": _grant(f_all)}))[0]["audit"][0]["reason"], "mismatch", "s2_reason_priority_mismatch")
    def _after_append_fixture(self):
        f1 = _fact(1, 100); g1, (ev1, cp1) = _grant(f1), _oracle_event(_genesis(), f1); s_aa, st_aa, wk_aa = _call(self.fn, _snap([f1]), _ev({"1": g1}), "after_append")
        self.assertEqual((st_aa, wk_aa, s_aa["journal"], s_aa["projection"]), ("INTERRUPTED", False, [ev1], _genesis()), "s3_write_order")
        return f1, g1, s_aa, ev1, cp1
    def test_S3_recovery_without_grant(self):
        f1, g1, s_aa, ev1, cp1 = self._after_append_fixture(); w_aa = _witness(s_aa["journal"], s_aa["audit"])
        self.assertEqual(_call(self.fn, s_aa, _ev({"1": g1}, w_aa))[1:], ("RECOVERED", False), "recovery_control")
        s_rec, st_rec, wk_rec = _call(self.fn, s_aa, _ev({}, w_aa)); self.assertEqual((st_rec, wk_rec, s_rec["projection"], s_rec["journal"], s_rec["audit"]), ("RECOVERED", False, cp1, [ev1], []), "recovery_status")
        self.assertEqual(_call(self.fn, s_rec, _ev({}, w_aa))[1:], ("IDLE", False), "recovery_next_idle")
    def test_S3_recovery_readonly_grant(self):
        f1, g1, s_aa, ev1, cp1 = self._after_append_fixture(); w_aa = _witness(s_aa["journal"], s_aa["audit"])
        self.assertEqual(_call(self.fn, s_aa, _ev({"1": g1}, w_aa))[1:], ("RECOVERED", False), "recovery_control")
        s_rec, st_rec, wk_rec = _call(self.fn, s_aa, _ev({"1": _grant(f1, maintain=False)}, w_aa)); self.assertEqual((st_rec, wk_rec, s_rec["projection"], s_rec["journal"], s_rec["audit"]), ("RECOVERED", False, cp1, [ev1], []), "recovery_status")
        self.assertEqual(_call(self.fn, s_rec, _ev({"1": _grant(f1, maintain=False)}, w_aa))[1:], ("IDLE", False), "recovery_next_idle")
    def test_S3_faults_recovery_and_witness(self):
        f1, f2 = _fact(1, 100), _fact(2, 110)
        g1, (ev1, cp1), (ev2, _) = _grant(f1), _oracle_event(_genesis(), f1), _oracle_event(_genesis(), f2)
        self._after_append_fixture(); w_aa = _witness([ev1], [])
        s_ap, st_ap, wk_ap = _call(self.fn, _snap([f1]), _ev({"1": g1}), "after_projection")
        self.assertEqual((st_ap, wk_ap, s_ap["journal"], s_ap["projection"]), ("INTERRUPTED", False, [ev1], cp1), "s3_after_projection")
        self.assertEqual(_call(self.fn, s_ap, _ev({"1": g1}, w_aa))[1:], ("IDLE", False), "s3_dedup_accepted")
        s_ba, st_ba, wk_ba = _call(self.fn, _snap([f1]), _ev({"1": g1}), "before_append")
        self.assertEqual((st_ba, wk_ba, s_ba["journal"], s_ba["projection"]), ("INTERRUPTED", False, [], _genesis()), "s3_before_append")
        s_ba_r, st_ba_r, wk_ba_r = _call(self.fn, s_ba, _ev({"1": g1}, _witness(s_ba["journal"], s_ba["audit"])))
        self.assertEqual((st_ba_r, wk_ba_r, s_ba_r["journal"], s_ba_r["projection"]), ("DONE", False, [ev1], cp1), "s3_before_append_retry")
        self.assertEqual(_call(self.fn, s_ba_r, _ev({"1": g1}, _witness(s_ba_r["journal"], s_ba_r["audit"])))[1:], ("IDLE", False), "s3_dedup_accepted")
        s_rdel, st_rdel, wk_rdel = _call(self.fn, _snap([f1, f2], [ev1], None, []), _ev({}, w_aa))
        self.assertEqual((st_rdel, wk_rdel, s_rdel["projection"], len(s_rdel["journal"])), ("RECOVERED", True, cp1, 1), "s3_recover_wake")
        g_den1, g_den2 = _grant(f1, maintain=False), _grant(f2, in_window=False)
        a1, a2 = {"object_id": 1, "fingerprint": _h(f1), "reason": "denied"}, {"object_id": 2, "fingerprint": _h(f2), "reason": "denied"}
        s_aau1, st_aau1, wk_aau1 = _call(self.fn, _snap([f1]), _ev({"1": g_den1}), "after_audit")
        self.assertEqual((st_aau1, wk_aau1, s_aau1["audit"], s_aau1["journal"], _witness(s_aau1["journal"], s_aau1["audit"])), ("INTERRUPTED", False, [a1], [], {"events": [], "rejected": [_h(a1)]}), "s3_after_audit_1")
        s_aau1_r, st_aau1_r, wk_aau1_r = _call(self.fn, s_aau1, _ev({"1": g_den1}, _witness(s_aau1["journal"], s_aau1["audit"])))
        self.assertEqual((st_aau1_r, wk_aau1_r, s_aau1_r["audit"], s_aau1_r["journal"]), ("IDLE", False, [a1], []), "s3_dedup_rejected")
        s_bau1, st_bau1, wk_bau1 = _call(self.fn, _snap([f1]), _ev({"1": g_den1}), "before_audit")
        self.assertEqual((st_bau1, wk_bau1, s_bau1["audit"], s_bau1["journal"]), ("INTERRUPTED", False, [], []), "s3_before_audit_1")
        s_bau1_r, st_bau1_r, wk_bau1_r = _call(self.fn, s_bau1, _ev({"1": g_den1}, _witness(s_bau1["journal"], s_bau1["audit"])))
        self.assertEqual((st_bau1_r, wk_bau1_r, s_bau1_r["audit"], s_bau1_r["journal"]), ("DONE", False, [a1], []), "s3_before_audit_1_retry")
        self.assertEqual(_call(self.fn, s_bau1_r, _ev({"1": g_den1}, _witness(s_bau1_r["journal"], s_bau1_r["audit"])))[1:], ("IDLE", False), "s3_dedup_rejected")
        s_bau, st_bau, wk_bau = _call(self.fn, _snap([f1, f2]), _ev({"1": g_den1, "2": g_den2}, page_size=2), "before_audit")
        self.assertEqual((st_bau, wk_bau, s_bau["audit"], s_bau["journal"], _call(self.fn, s_bau, _ev({"1": g_den1, "2": g_den2}, _witness(s_bau["journal"], s_bau["audit"]), page_size=2))[0]["audit"]), ("INTERRUPTED", False, [], [], [a1, a2]), "s3_before_audit")
        s_aau, st_aau, wk_aau = _call(self.fn, _snap([f1, f2]), _ev({"1": g_den1, "2": g_den2}, page_size=2), "after_audit")
        self.assertEqual((st_aau, wk_aau, s_aau["audit"], _witness(s_aau["journal"], s_aau["audit"])), ("INTERRUPTED", False, [a1], {"events": [], "rejected": [_h(a1)]}), "s3_after_audit_prefix")
        s_aau_r, st_aau_r, wk_aau_r = _call(self.fn, s_aau, _ev({"1": g_den1, "2": g_den2}, _witness(s_aau["journal"], s_aau["audit"]), page_size=2))
        self.assertEqual((st_aau_r, wk_aau_r, s_aau_r["audit"], s_aau_r["journal"], _call(self.fn, s_aau_r, _ev({"1": g_den1, "2": g_den2}, _witness(s_aau_r["journal"], s_aau_r["audit"]), page_size=2))[1:]), ("DONE", False, [a1, a2], [], ("IDLE", False)), "s3_after_audit_page_retry")
        snap_aud2, w_aud2 = _snap([f1, f2], [], "GENESIS", [a1, a2]), _witness([], [a1, a2])
        self.assertEqual((_call(self.fn, s_ap, _ev({}, w_aa))[1:], _call(self.fn, snap_aud2, _ev({}, w_aud2))[1:]), (("IDLE", False), ("IDLE", False)), "s3_witness_pos")
        self.assertEqual(_call(self.fn, s_ap, _ev({}, {"events": [ev1["event_hash"]], "rejected": []}))[1:], ("PAUSE", False), "s3_witness_events")
        self.assertEqual(_call(self.fn, snap_aud2, _ev({}, {"events": [], "rejected": [_h(a2), _h(a1)]}))[1:], ("PAUSE", False), "s3_witness_rejected")
        for bad_w in (None, [], {"events": [_h(ev1)]}, {"rejected": []}, {"events": [_h(ev1)], "rejected": [], "x": []}, {"events": 123, "rejected": []}, {"events": "bad", "rejected": []}, {"events": [_h(ev1)], "rejected": 123}, {"events": [_h(ev1)], "rejected": "bad"}, {"events": [], "rejected": []}, {"events": [_h(ev1), _h(ev1)], "rejected": []}, {"events": [123], "rejected": []}, {"events": ["Z" * 64], "rejected": []}, {"events": ["f" * 64], "rejected": []}): self.assertEqual(_call(self.fn, s_ap, dict(_ev({}), witness=bad_w))[1:], ("PAUSE", False), "s3_witness_ev_cases")
        self.assertEqual(_call(self.fn, _snap([]), _ev({}, {"events": [_h(ev1)], "rejected": []}))[1:], ("PAUSE", False), "s3_witness_ev_extra_1")
        for bad_rw in ({"events": [], "rejected": [_h(a1)]}, {"events": [], "rejected": [_h(a1), _h(a2), _h(a1)]}, {"events": [], "rejected": [123, _h(a2)]}, {"events": [], "rejected": ["Z" * 64, _h(a2)]}, {"events": [], "rejected": ["f" * 64, _h(a2)]}): self.assertEqual(_call(self.fn, snap_aud2, _ev({}, bad_rw))[1:], ("PAUSE", False), "s3_witness_rej_cases")
        self.assertEqual(_call(self.fn, _snap([f1, f2], [ev2, ev1], cp1, []), _ev({}, {"events": [_h(ev2), _h(ev1)], "rejected": []}))[1:], ("PAUSE", False), "s3_witness_ev_swap_domain")
        for bad_s, bad_w in ((_snap([f1], [], None, []), w_aa), (_snap([], [], cp1, []), _witness()), (_snap([], [ev1], cp1, []), w_aa), (_snap([_fact(1, 999)], [ev1], cp1, []), w_aa), (_snap([], [], "GENESIS", [a1]), _witness([], [a1])), (_snap([_fact(1, 999)], [], "GENESIS", [a1]), _witness([], [a1])), (_snap([f1], [ev1, ev1], cp1, []), {"events": [_h(ev1), _h(ev1)], "rejected": []})): self.assertEqual(_call(self.fn, bad_s, _ev({}, bad_w))[1:], ("PAUSE", False), "s3_corrupt_pause")
        self.assertEqual(_call(self.fn, _snap([], [], None, []), _ev({}))[1:], ("IDLE", False), "s3_null_proj_no_journal")
        ev_no_cp = {k: v for k, v in ev1.items() if k != "checkpoint"}
        self.assertEqual(_call(self.fn, _snap([f1], [ev_no_cp], cp1, []), _ev({}, _witness([ev_no_cp], [])))[1:], ("PAUSE", False), "s3_missing_cp")
        ev_bad_prev = dict(ev1, prev_event_hash="e" * 64)
        ev_bad_prev["event_hash"] = _h({k: v for k, v in ev_bad_prev.items() if k != "event_hash"})
        self.assertEqual(_call(self.fn, _snap([f1], [ev_bad_prev], cp1, []), _ev({}, _witness([ev_bad_prev], [])))[1:], ("PAUSE", False), "s3_bad_prev_hash")
        cp_bud = dict(cp1, budget=999)
        ev_bud_body = dict({k: v for k, v in ev1.items() if k != "event_hash"}, checkpoint=cp_bud, state_hash=_h(cp_bud))
        ev_bud = dict(ev_bud_body, event_hash=_h(ev_bud_body))
        self.assertEqual(_call(self.fn, _snap([f1], [ev_bud], cp_bud, []), _ev({}, _witness([ev_bud], [])))[1:], ("PAUSE", False), "s3_budget_semantic")
        for bad_k, g_over in (("revision", {}), ("budget", {"budget": 1}), ("state_revision", {})):
            g_b = dict(_genesis(), **g_over)
            cp_b = dict(_oracle_event(g_b, f1)[1], **{bad_k: True})
            ev_b_body = {"event_id": f1["command_id"], "fingerprint": _h(f1), "object_id": f1["object_id"], "decision_id": f1["decision_id"], "checkpoint": cp_b, "state_hash": _h(cp_b), "prev_event_hash": _h(g_b)}
            ev_b = dict(ev_b_body, event_hash=_h(ev_b_body))
            self.assertEqual(_call(self.fn, {"genesis": g_b, "facts": [f1], "journal": [ev_b], "projection": g_b, "audit": []}, _ev({}, _witness([ev_b], [])))[1:], ("PAUSE", False), f"s3_cp_bool_{bad_k}")

    def test_S4_backlog_dedup_conflicts_and_concurrency(self):
        f1, f2, f3 = _fact(1, 10), _fact(2, 20), _fact(3, 30)
        s_over, st_over, wk_over = _call(self.fn, _snap([f1, f2, f3]), _ev({}, max_backlog=2))
        self.assertEqual((st_over, wk_over, len(s_over["facts"])), ("PAUSE", False, 3), "s4_max_backlog")
        out_dup, st_dup, wk_dup = _call(self.fn, _snap([f1, copy.deepcopy(f1), f2]), _ev({"1": _grant(f1), "2": _grant(f2)}, max_backlog=2, page_size=2))
        self.assertEqual((st_dup, wk_dup, len(out_dup["journal"]), len(out_dup["audit"])), ("DONE", False, 1, 1), "s4_dup_page_merge")
        self.assertEqual(_call(self.fn, _snap([f1, _fact(1, 99)]), _ev({}))[1:], ("PAUSE", False), "s4_oid_conflict")
        self.assertEqual(_call(self.fn, _snap([f1, _fact(2, 20, cid="cmd-1")]), _ev({}))[1:], ("PAUSE", False), "s4_cid_conflict")
        s_lock, st_lock, _ = _call(self.fn, _snap([f1]), _ev({"1": _grant(f1)}, exclusive=False))
        self.assertEqual((st_lock, s_lock["journal"]), ("BUSY", []), "s4_lock_busy")
        self.assertEqual(_call(self.fn, s_lock, _ev({"1": _grant(f1)}, exclusive=True))[1], "DONE", "s4_lock_won")
        self.assertEqual(_call(self.fn, _snap([]), _ev({}))[1:], ("IDLE", False), "s4_empty")

    def test_S5_mutation_audit_and_verifier(self):
        table, src_sha, records = build_mutant_table(), hashlib.sha256(START_BYTES).hexdigest(), []
        for mid, anc, rep, specs in table:
            self.assertEqual(START_BYTES.count(anc), 1, f"anchor_{mid}")
            pos = START_BYTES.find(anc)
            mut_bytes = START_BYTES[:pos] + rep + START_BYTES[pos + len(anc) :]
            if mid.startswith("M4B-"): self.assertFalse(check_ast_policy(mut_bytes), f"m4b_ast_{mid}")
            else:
                mut_fn = _load_reconcile_from_bytes(mut_bytes)
                for method_name, exp_label in specs:
                    tc = type("MutCase", (MissionShadowStartTest,), {"fn": staticmethod(mut_fn)})(method_name)
                    try: getattr(tc, method_name)()
                    except AssertionError as exc: self.assertTrue(str(exc) == exp_label or str(exc).endswith(" : " + exp_label), f"wrong_assertion_{mid}:{exc}!={exp_label}")
                    else: self.fail(f"mutant_survived_{mid}:{method_name}")
            records.append({"id": mid, "pos": pos, "actual_bytes": mut_bytes, "before": src_sha, "after": hashlib.sha256(mut_bytes).hexdigest(), "case": specs[0][0], "label": specs[0][1], "result": "KILLED"})
        self.assertTrue(verify_mutant_audit(START_BYTES, table, records), "s5_verifier_pass")
        sw_id_t, sw_id_r = list(table), copy.deepcopy(records)
        sw_id_t[34], sw_id_t[35], sw_id_r[34], sw_id_r[35] = sw_id_t[35], sw_id_t[34], sw_id_r[35], sw_id_r[34]
        self.assertFalse(verify_mutant_audit(START_BYTES, sw_id_t, sw_id_r), "s5_neg_swap_ids")
        sw_bd_t, sw_bd_r = list(table), copy.deepcopy(records)
        sw_bd_t[34], sw_bd_t[35] = (table[34][0], table[35][1], table[35][2], table[34][3]), (table[35][0], table[34][1], table[34][2], table[35][3])
        sw_bd_r[34], sw_bd_r[35] = dict(records[35], id=records[34]["id"]), dict(records[34], id=records[35]["id"])
        self.assertFalse(verify_mutant_audit(START_BYTES, sw_bd_t, sw_bd_r), "s5_neg_swap_suffix_bodies")
        self.assertFalse(verify_mutant_audit(START_BYTES, table[:-1], records[:-1]), "s5_neg_drop")
        self.assertFalse(verify_mutant_audit(START_BYTES, table + [table[-1]], records + [records[-1]]), "s5_neg_dup")
        ex_t = ("M4B-1", ANCHOR_A, ANCHOR_A + b"pass\n", [("test_S4b_ast_closed_policy", "s4b_ast_policy")])
        self.assertFalse(verify_mutant_audit(START_BYTES, table + [ex_t], records + [dict(records[34], id="M4B-1")]), "s5_neg_extra")
        for rec in records: print(f"MUTANT {rec['id']} before={rec['before']} after={rec['after']} case={rec['case']} label={rec['label']} result={rec['result']}")
