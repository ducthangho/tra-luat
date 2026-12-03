#!/usr/bin/env python3
"""Đo base thật + phát lại hợp đồng JSON; KHÔNG phải hiện thực wp1561.

Chạy: python3 -B src/ops/specs/wp1561-r1/do-nen-r5/do_r5.py src
Đầu ra r5.json và do_r5.out ở cạnh script. Mỗi cặp mới chạy lại điểm tiêm
riêng; snapshot tại điểm tiêm là dữ liệu base, expected là hợp đồng r5.
L9 chỉ bắn được lỗi gốc trên base; helper mới ghi chua_do_duoc.
"""
import ast
import copy
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from unittest.mock import patch

from prepare_base import BASE_OID, git, prepare

OUT = Path(__file__).resolve().parent
WATCH = ("_phan_luot", "_t1", "_t2", "_t3", "t4_hop_dong", "_t5", "goi_tieu_dung", "tieu_dung", "_t7", "_gop", "_luot_trong", "transport_dg")

class LoiTiem2(Exception):
    """Nhãn ngoại lệ helper mới, chỉ dùng trong phát lại hợp đồng L9."""

def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()

def rows(bc):
    return {r["id"]: r for v in bc["khung"].values() for r in v.get("luot", [])}

def run(base, data):
    sp = importlib.util.spec_from_file_location("r5_fixture", base / "ops/canh_tuoi_audit_test.py")
    t = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(t)
    M = t.M
    G = "danh_gia_nem:" + t.LoiTiem.__module__ + "." + t.LoiTiem.__qualname__
    G2 = "dung_lai_nem:" + LoiTiem2.__module__ + "." + LoiTiem2.__qualname__
    definition = next(s["gia_tri"] for c in json.loads(t.F_BYTE)["ca"] for s in c.get("sua") or [] if s["duong"] == "/dinh_danh_definition" and isinstance(s.get("gia_tri"), dict) and s["gia_tri"].get("trang_thai") == "not_measured")

    def fixture(kind="a"):
        g = t.gh("vang", "vang")
        for rid, fr in [(10, t.F0), (20, t.F0), (30, t.P0), (40, t.P0)]:
            t.them(g, rid, fr, "do" if kind == "d" and rid == 10 else "dat", att=2 if rid == 20 else 1)
        g.luot[20]["bn"]["dinh_danh_definition"] = copy.deepcopy(definition)
        t.dat_goi(g, g.luot[20], [("bien_nhan_audit.json", t.bn_byte(g.luot[20]))])
        return g

    kw_b = {"khung_dau": t.viet(t.P0 - t.TD(days=14)), "dong_tay": {t.viet(t.P0 - t.TD(days=7)): "dong thu cong"}}

    def clean(o):
        if isinstance(o, datetime.datetime):
            return t.viet(o)
        if isinstance(o, dict):
            return {str(clean(k)): clean(v) for k, v in o.items()}
        if isinstance(o, (tuple, list)):
            return [clean(v) for v in o]
        return o

    def ancestors(f):
        while f:
            if f.f_code.co_filename == M.__file__:
                yield f
            f = f.f_back

    def snapshot(f):
        out = {}
        for q in ancestors(f):
            for key in ["pc", "ra", "E", "d1", "R", "gop", "luot", "kq", "tay", "kc"]:
                if key in q.f_locals:
                    out.setdefault(q.f_code.co_name, {})[key] = clean(copy.deepcopy(q.f_locals[key]))
        return out

    def summary(rc, bc, nk):
        return {"rc": rc, "report": bc, "patch": t.dem(nk, "PATCH"), "post": t.dem(nk, "POST"), "get": t.dem(nk, "GET")}

    N = {}
    for kind in "abd":
        rc, bc, nk = t.luot_wd(fixture(kind), **copy.deepcopy(kw_b if kind == "b" else {}))
        N[kind] = bc
        data["fixtures"][kind] = dict(summary(rc, bc, nk), sha256=digest(bc), top_keys=len(bc))
    assert [data["fixtures"][k]["sha256"] for k in "abd"] == [
        "cd3b8ea399c6205d6e57c6b52b574fe848d952a7c0b39de73e12849426e81b5e",
        "838a95290c186000d1dd190a0dba1eef7210e2de0d684857510bb3032091f281",
        "83cc63bc29386f1d5d9168957b1c088557cda789e3e3e2fb6fd4bab0852386e1"]

    configs = {
        "O1a": dict(func="_phan_luot", nth=3), "O1b": dict(func="_phan_luot", nth=3, kind="b"),
        "O2a": dict(func="_phan_luot", nth=3),
        "O2b": dict(func="viet", caller_line=764),
        "O2c": dict(func="_danh_gia", line=766, kind="b"),
        "O2d": dict(func="_danh_gia", line=766),
        "O3a": dict(func="_gop"), "O3b": dict(func="_gop", nth=2),
        "O3c": dict(func="viet", caller_line=732),
        "O4": dict(func="_da_dong", kind="b"),
        "O5-k1": dict(func="_t2", rid=10),
        "O5-do": dict(func="_t7", rid=10, kind="d"),
        "O5-at0": dict(func="_phan_luot", line=637, rid=20),
        "O5-at2": dict(func="_phan_luot", line=638, rid=20),
        "O7": dict(func="_phan_luot", nth=3),
        "O8a": dict(func="_phan_luot", nth=3, post403=True),
        "O8b": dict(func="_phan_luot", nth=3, deadline=True),
        "O11a": dict(func="t4_hop_dong"),
        "O11b": dict(func="_liet_ke", d1_url=True),
        "O11c": dict(func="khung_cron", ancestor_line=712),
        "O12b": dict(deadline=True), "O13": dict(),
    }
    for step, fn in [("T1", "_t2"), ("T2", "_t3"), ("T3", "_t5"), ("T5", "goi_tieu_dung")]:
        configs["O5-" + step] = dict(func=fn, rid=20)

    codes = {getattr(M, n).__code__: n for n in WATCH if n != "transport_dg"}

    def point(label, repeat=None):
        cfg = configs[label]
        kind = cfg.get("kind", "a")
        g = fixture(kind)
        if cfg.get("post403"):
            g.loi(t.CMU, (403, {}), pt="POST")
        fired, matches, snap = False, 0, {}
        context = None
        saved = {}
        counts = dict.fromkeys(WATCH, 0)
        events = []
        transport_code = type(g).__call__.__code__

        def profile(f, event, arg):
            nonlocal context
            if event != "call":
                return
            if f.f_code.co_name == "_danh_gia" and f.f_code.co_filename == M.__file__:
                context = f.f_locals["c"]
            name = codes.get(f.f_code)
            if f.f_code == transport_code and context is not None and context.pha_dg:
                name = "transport_dg"
            if name:
                args = tuple(f.f_locals[k] for k in f.f_code.co_varnames[:f.f_code.co_argcount])
                saved.setdefault(name, args)
                if fired:
                    counts[name] += 1
                    events.append(name)

        def trace(f, event, arg):
            nonlocal fired, matches, snap
            if f.f_code.co_filename != M.__file__:
                return None
            if cfg.get("deadline") and not cfg.get("func") and event == "line" and f.f_code.co_name == "chay" and f.f_lineno == 966:
                g.t = f.f_locals["c"].han + 1
            if fired or not cfg.get("func") or f.f_code.co_name != cfg["func"] or event != ("line" if cfg.get("line") else "call"):
                return trace
            if cfg.get("line") and f.f_lineno != cfg["line"]:
                return trace
            if cfg.get("rid") and not any(q.f_code.co_name == "_phan_luot" and q.f_locals.get("d1", {}).get("id") == cfg["rid"] for q in ancestors(f)):
                return trace
            if cfg.get("caller_line") and not (f.f_back.f_code.co_name == "_danh_gia" and f.f_back.f_lineno == cfg["caller_line"]):
                return trace
            if cfg.get("ancestor_line") and not any(q.f_code.co_name == "_danh_gia" and q.f_lineno == cfg["ancestor_line"] for q in ancestors(f)):
                return trace
            if cfg.get("d1_url") and "ci-dot-bien-du.yml/runs" not in f.f_locals.get("url", ""):
                return trace
            matches += 1
            if matches == cfg.get("nth", 1):
                snap = snapshot(f)
                fired = True
                if cfg.get("deadline"):
                    g.t = next(q.f_locals["c"].han for q in ancestors(f) if "c" in q.f_locals) + 1
                raise t.LoiTiem(label)
            return trace

        original = M._danh_gia
        def wrapped(*a):
            try:
                return original(*a)
            except t.LoiTiem:
                if repeat == "transport_dg":
                    g(*saved[repeat][1:])
                elif repeat:
                    getattr(M, repeat)(*saved[repeat])
                raise

        old_trace, old_profile = sys.gettrace(), sys.getprofile()
        try:
            sys.setprofile(profile)
            sys.settrace(trace)
            with patch.object(M, "_danh_gia", wrapped if repeat else original):
                rc, bc, nk = t.luot_wd(g, **copy.deepcopy(kw_b if kind == "b" else {}))
        finally:
            sys.settrace(old_trace)
            sys.setprofile(old_profile)
        assert fired == bool(cfg.get("func")), (label, fired, matches)
        result = dict(summary(rc, bc, nk), config=cfg, fired=fired, matches=matches, snapshot=snap, goi_sau_no=counts, after_events=events)
        result["requests_writer"] = [{"pt": req["pt"], "url": req["url"]} for req in nk if any(part in req["url"] for part in ("/issues/", "/git/ref/", "/compare/"))]
        result["heartbeats"] = [json.loads(next(line[len(M.TT_NT):] for line in req["than"]["body"].splitlines() if line.startswith(M.TT_NT))) for req in nk if req["pt"] == "PATCH"]
        if label in ("O7", "O8a"):
            result["second_injection"] = "chua_do_duoc: helper L9 chua co tren base"
        return result

    for label in configs:
        data["points"][label] = point(label)
    P = data["points"]
    assert all(not any(p["goi_sau_no"].values()) for p in P.values())
    ghi_thuong = {"W0": "vang", "W2": "da_gui", "W3": "dat", "W5": "da_gui", "W6": "dat", "W7": "da_gui", "W8": "dat"}
    for label, p in P.items():
        if label != "O8a":
            assert (p["report"]["ghi"], p["patch"], p["post"]) == (ghi_thuong, 2, 1), label
        if p["fired"]:
            b = p["report"]
            assert b["trang_thai"] == "khong_do_duoc" and b["sha_audit"] is None and b["nghia_vu"] == [] and b["dong_den"] == b["dong_den_truoc"], label
    assert P["O2b"]["fired"] and P["O2b"]["rc"] == 1
    assert P["O2c"]["snapshot"]["_danh_gia"]["kq"]["nghia_vu"] == N["b"]["nghia_vu"] != []
    assert P["O2d"]["snapshot"]["_danh_gia"]["kq"]["sha_audit"] == "e" * 40
    assert P["O3c"]["snapshot"]["_danh_gia"]["gop"] == {N["a"]["P"]: "dat"}
    assert P["O3c"]["snapshot"]["_danh_gia"]["kq"]["khung"] == {}
    assert [P[k]["snapshot"]["_phan_luot"]["ra"]["run_attempt"] for k in ("O5-at0", "O5-at2")] == [None, 2]
    assert P["O8a"]["report"]["ghi"] == {"W0": "vang", "W2": "da_gui", "W3": "dat", "W5": "chua_xac_nhan"}
    assert (P["O8a"]["rc"], P["O8a"]["patch"], P["O8a"]["post"]) == (3, 1, 1)
    assert not any("/issues/comments/" in req["url"] for req in P["O8a"]["requests_writer"])

    def minimum(kind, rid):
        r = rows(N[kind])[rid]
        x = {k: copy.deepcopy(r[k]) for k in ("id", "head_sha", "khung")}
        x.update(run_attempt=None, canh_bao=[], moc_tuoi=None, phan_quyet="khong_do_duoc", ma=G,
                 phep={k: ["khong_danh_gia", None] for k in ("T1", "T2", "T3", "T5", "T6", "T7")})
        x["phep"]["T4"] = ["dat", "dat"]
        return x

    def contract(label):
        kind = configs[label].get("kind", "a")
        p = P[label]
        # Đây là phát lại HỢP ĐỒNG, không gọi evaluator để dựng phần bị mất.
        b = p["report"]
        expected = {k: copy.deepcopy(b[k]) for k in ("trang_thai", "ma_ly_do", "ma_chi_tiet", "sha_audit", "dong_den", "nghia_vu", "ghi")}
        expected.update(rc=p["rc"], patch=p["patch"], post=p["post"], goi_sau_no=dict.fromkeys(WATCH, 0))
        if label in ("O12b", "O13"):
            expected["khung"] = copy.deepcopy(b["khung"])
            if label == "O13":
                expected["hashes"] = {k: digest(N[k]) for k in "abd"}
                expected["heartbeat_results"] = [M.kiem_nhip_tim(h, t.T0, t.P0) for h in P["O1a"]["heartbeats"]]
            return expected
        expected["luoi_an_toan"] = "giu_luot"
        dg = p["snapshot"].get("_danh_gia", {})
        done = dg.get("luot", {})
        active = p["snapshot"].get("_phan_luot", {})
        kh = copy.deepcopy(N[kind]["khung"]) if "E" in dg else {}
        for k, v in kh.items():
            if v["gop"] == "dong_tay":
                continue
            v["gop"] = dg.get("gop", {}).get(k, "khong_do_duoc")
            for i, r in enumerate(v["luot"]):
                rid = r["id"]
                if str(rid) in done:
                    v["luot"][i] = copy.deepcopy(done[str(rid)])
                else:
                    x = minimum(kind, rid)
                    if active.get("ra", {}).get("id") == rid:
                        for step in ("T1", "T2", "T3", "T5"):
                            x["phep"][step] = copy.deepcopy(active["pc"][step])
                        x["run_attempt"] = active["ra"]["run_attempt"]
                    v["luot"][i] = x
        expected["khung"] = kh
        if label in ("O7", "O8a"):
            expected.update(khung={}, luoi_an_toan=G2)
        return expected

    E = {label: contract(label) for label in configs}
    data["expected_contracts"] = E
    names = {
        "O1a": "n2_nem_sau_hai_luot", "O1b": "n2_nem_sau_hai_luot_b", "O2a": "n2_nem_khong_xanh", "O2b": "n2_nem_muon",
        "O2c": "n2_nem_muon_nghia_vu", "O2d": "n2_nem_muon_sha", "O3a": "n2_nem_trong_gop_1", "O3b": "n2_nem_trong_gop_2", "O3c": "n2_nem_sau_gop_truoc_khung",
        "O4": "n2_nem_sau_khung", "O5-k1": "n2_nem_giua_luot_k1", "O5-do": "n2_nem_giua_luot_do", "O5-at0": "n2_nem_truoc_gan_attempt", "O5-at2": "n2_nem_sau_gan_attempt",
        "O7": "n2_nem_dung_lai", "O8a": "n2_nem_dung_lai_ghi_loi", "O8b": "n2_nem_d14", "O11a": "n2_nem_truoc_e_t4", "O11b": "n2_nem_truoc_e_d1", "O11c": "n2_nem_sau_d1_truoc_e",
        "O12b": "n2_d14_thuong", "O13": "n2_thuong_khong_doi"}
    names.update({"O5-" + s: "n2_nem_giua_luot_" + s for s in ("T1", "T2", "T3", "T5")})

    def witness(label, actual, expected):
        mismatches = [k for k, v in expected.items() if actual.get(k) != v]
        if label in ("O12b", "O13") and "luoi_an_toan" in actual:
            mismatches.append("luoi_an_toan")
        def check():
            t.bang(not mismatches, ",".join(mismatches))
        t.ca(check, names[label])
        rc, msg = t.chay_ca(names[label])
        return {"case": names[label], "rc": rc, "output": msg, "mismatch": mismatches}

    for label, p in P.items():
        actual = dict(p["report"], **{k: p[k] for k in ("rc", "patch", "post", "goi_sau_no")})
        if label == "O13":
            actual.update(hashes={k: digest(N[k]) for k in "abd"}, heartbeat_results=E[label]["heartbeat_results"])
        if label in ("O7", "O8a"):
            data["witnesses"][label] = {"case": names[label], "status": "chua_do_duoc: helper L9"}
        else:
            w = witness(label, actual, E[label])
            assert w["rc"] == (0 if label in ("O12b", "O13") else 3), (label, w)
            data["witnesses"][label] = w

    def replay(row, mutant, mutate, observe, field):
        p = point(row)  # BẮT BUỘC chạy lại base, không lấy snapshot của cặp khác.
        assert p["snapshot"] == P[row]["snapshot"] and p["report"] == P[row]["report"]
        before = copy.deepcopy(E[row])
        after = copy.deepcopy(before)
        mutate(after)
        vb, va = copy.deepcopy(observe(before)), copy.deepcopy(observe(after))
        assert vb != va, (row, mutant, field, vb)
        yes, no = witness(row, before, E[row]), witness(row, after, E[row])
        assert (yes["rc"], no["rc"]) == (0, 3), (row, mutant, yes, no)
        data["pairs"].append({"row": row, "mutant": mutant, "mode": "phat_lai_JSON_sau_tiem_base", "base_point": p,
                              "field": field, "before": vb, "after": va, "contract_witness": [yes, no]})

    def setrow(b, rid, key, value):
        rows(b)[rid][key] = value
    def setpc(b, rid, key, value):
        rows(b)[rid]["phep"][key] = value
    def simple(row, mutant, key, val):
        replay(row, mutant, lambda b: b.update({key: val}), lambda b: b.get(key), key)

    simple("O1a", "l1_khung_rong", "khung", {})
    replay("O1a", "l1_bo_luot_cuoi", lambda b: b["khung"][N["a"]["P"]]["luot"].pop(), lambda b: list(rows(b)), "id40")
    replay("O1a", "l1_doi_attempt", lambda b: setrow(b, 20, "run_attempt", 1), lambda b: rows(b)[20]["run_attempt"], "run_attempt20")
    replay("O1a", "l1_bo_c10", lambda b: (setrow(b, 20, "canh_bao", []), rows(b)[20].pop("dinh_danh_definition")), lambda b: [rows(b)[20]["canh_bao"], rows(b)[20].get("dinh_danh_definition")], "canh_bao/definition20")
    for mutant, rid, step, value in [("l1_chua_chay_khong_dat", 40, "T1", ["khong_dat", None])]:
        replay("O1a", mutant, lambda b, r=rid, s=step, v=value: setpc(b, r, s, v), lambda b, r=rid, s=step: rows(b)[r]["phep"][s], f"phep{rid}.{step}")
    replay("O1a", "t4_khong_danh_gia", lambda b: [setpc(b, r, "T4", ["khong_danh_gia", None]) for r in (30, 40)], lambda b: [rows(b)[r]["phep"]["T4"] for r in (30, 40)], "phep.T4 luot30/40")
    replay("O1a", "l1_gop_bia_dat", lambda b: b["khung"][N["a"]["F"]].update(gop="dat"), lambda b: b["khung"][N["a"]["F"]]["gop"], "gopF")
    for mutant, key, drop in [("l1_bo_dong_tay", "2026-11-28T19:17:00Z", True), ("l1_bo_khung_rong", "2026-11-21T19:17:00Z", True), ("l1_rong_vang", "2026-11-21T19:17:00Z", False)]:
        replay("O1b", mutant, lambda b, k=key, d=drop: b["khung"].pop(k) if d else b["khung"][k].update(gop="vang"), lambda b, k=key: b["khung"].get(k), key)
    for mutant, key in [("l1_ra_fresh", "trang_thai"), ("l1_chon_sha", "sha_audit"), ("l1_tien_dong_den", "dong_den")]:
        simple("O2a", mutant, key, N["a"][key])
    simple("O2b", "l3_giu_dong_den_muon", "dong_den", P["O2b"]["snapshot"]["_danh_gia"]["kq"]["dong_den"])
    simple("O2c", "l3_giu_nghia_vu_muon", "nghia_vu", P["O2c"]["snapshot"]["_danh_gia"]["kq"]["nghia_vu"])
    simple("O2d", "l3_giu_sha_muon", "sha_audit", P["O2d"]["snapshot"]["_danh_gia"]["kq"]["sha_audit"])
    for row in ("O2b", "O3b", "O3c", "O4"):
        replay(row, "l2_gop_moi_khung_kdd", lambda b: [v.update(gop="khong_do_duoc") for v in b["khung"].values() if v["gop"] != "dong_tay"], lambda b: {k: v["gop"] for k, v in b["khung"].items()}, "gop")
    simple("O3a", "l2_khung_rong", "khung", {})
    replay("O3a", "l2_goi_lai_gop", lambda b: (b["goi_sau_no"].update(_gop=2), [v.update(gop="dat") for v in b["khung"].values()]), lambda b: [b["goi_sau_no"]["_gop"], {k: v["gop"] for k, v in b["khung"].items()}], "goi_sau_no(_gop) va gopP/F")
    replay("O3c", "l2_chi_chup_khung", lambda b: b["khung"][N["a"]["P"]].update(gop="khong_do_duoc"), lambda b: b["khung"][N["a"]["P"]]["gop"], "gopP")
    simple("O4", "l3_khung_rong", "khung", {})
    replay("O4", "l3_xoa_phep", lambda b: [r.update(phep={}) for r in rows(b).values()], lambda b: [r["phep"] for r in rows(b).values()], "phep")
    replay("O5-k1", "l4_bo_luot_dang_chay", lambda b: b["khung"][N["a"]["F"]]["luot"].pop(0), lambda b: list(rows(b)), "id10")
    for row, rid, value, mutant in [("O5-k1", 10, None, "l4_bo_attempt"), ("O5-at0", 20, 2, "l4_suy_attempt_tu_k"), ("O5-at2", 20, None, "l4_bo_attempt")]:
        replay(row, mutant, lambda b, r=rid, v=value: setrow(b, r, "run_attempt", v), lambda b, r=rid: rows(b)[r]["run_attempt"], f"run_attempt{rid}")
    for row, rid, last in [("O5-k1", 10, "T1"), ("O5-at0", 20, "T1"), ("O5-at2", 20, "T1")] + [("O5-" + s, 20, s) for s in ("T1", "T2", "T3", "T5")]:
        replay(row, "l4_ghi_cuoi_ham", lambda b, r=rid, s=last: setpc(b, r, s, ["khong_danh_gia", None]), lambda b, r=rid, s=last: rows(b)[r]["phep"][s], "phep." + last)
    for row, rid, last in [("O5-" + s, 20, s) for s in ("T1", "T2", "T3", "T5")] + [("O5-do", 10, "T3")]:
        replay(row, "l4_xoa_phep_da_do", lambda b, r=rid, s=last: setpc(b, r, s, ["khong_danh_gia", None]), lambda b, r=rid, s=last: rows(b)[r]["phep"][s], "phep." + last)
    for last, nxt in [("T1", "T2"), ("T2", "T3"), ("T3", "T5"), ("T5", "T6")]:
        replay("O5-" + last, "l4_phep_sau_thanh_dat", lambda b, s=nxt: setpc(b, 20, s, ["dat", "dat"]), lambda b, s=nxt: rows(b)[20]["phep"][s], "phep." + nxt)
    replay("O5-do", "l4_phep_do_thanh_dat", lambda b: setpc(b, 10, "T2", ["dat", "dat"]), lambda b: rows(b)[10]["phep"]["T2"], "phep.T2")
    replay("O5-do", "l4_ap_lai_phan_quyet_completed", lambda b: rows(b)[10].update(phan_quyet="khong_dat", ma="bien_nhan_vang"), lambda b: [rows(b)[10]["phan_quyet"], rows(b)[10]["ma"]], "phan_quyet/ma")
    # Chỉ mô hình hoá lỗi helper: chưa có điểm tiêm L9 trong base.
    replay("O7", "l9_go_khoi_bat", lambda b: b.clear(), lambda b: b.get("rc"), "LoiTiem2_lan_ra (chua_do_duoc tren H)")
    simple("O7", "l9_tron_ma_goc", "ma_chi_tiet", "danh_gia_nem:" + LoiTiem2.__module__ + "." + LoiTiem2.__qualname__)
    simple("O7", "l9_marker_giu_luot", "luoi_an_toan", "giu_luot")
    simple("O8a", "l9_nuot_loi_ghi", "rc", 1)
    simple("O8b", "l9_d14_xoa_khung", "khung", {})
    for row in ("O11a", "O11b"):
        replay(row, "c1_marker_vang", lambda b: b.pop("luoi_an_toan"), lambda b: b.get("luoi_an_toan"), "luoi_an_toan")
    simple("O11c", "c1_bia_luot_tu_d1", "khung", {"raw_ids": [r["id"] for r in P["O11c"]["snapshot"]["_danh_gia"]["d1"]]})
    simple("O12b", "moi_luon_ghi_luoi", "luoi_an_toan", "giu_luot")
    replay("O13", "moi_luon_ghi_luoi", lambda b: b.update(hashes={k: digest(dict(N[k], luoi_an_toan="giu_luot")) for k in "abd"}), lambda b: b["hashes"], "sha256_bao_cao")
    replay("O13", "nhip_mang_luoi", lambda b: b.update(heartbeat_results=[M.kiem_nhip_tim(dict(h, luoi_an_toan="giu_luot"), t.T0, t.P0) for h in P["O1a"]["heartbeats"]]), lambda b: b["heartbeat_results"], "kiem_nhip_tim")

    # Q3: gọi THẬT hàm base sau lỗi, bỏ kết quả; đây là wrapper thử đo, không là mã wp1561.
    for fn in WATCH:
        if fn == "_gop":
            continue  # đã có mutant riêng O3a; Q3 thêm các cửa trước đây chưa đếm.
        p = point("O1a", repeat=fn)
        assert p["report"] == P["O1a"]["report"] and p["rc"] == P["O1a"]["rc"]
        assert p["goi_sau_no"][fn] > 0, (fn, p["goi_sau_no"])
        mutant = "q3_goi_lai_" + fn.lstrip("_")
        before = E["O1a"]
        after = dict(before, goi_sau_no=p["goi_sau_no"])
        no = witness("O1a", after, before)
        assert no["rc"] == 3
        data["pairs"].append({"row": "O1a", "mutant": mutant, "mode": "wrapper_base_goi_that_bo_ket_qua", "base_point": p, "field": "goi_sau_no(" + fn + ")",
                              "before": P["O1a"]["goi_sau_no"], "after": p["goi_sau_no"], "report_equal": True, "contract_witness": [witness("O1a", before, before), no]})

    rc, bc, nk = t.luot_wd(fixture(), khung_dau=t.viet(t.P0 - t.TD(days=49)))
    data["controls"]["S1_thuong"] = summary(rc, bc, nk)
    assert rc == 1 and bc["ma_ly_do"] == "qua_nhieu_khung_can_soat" and "luoi_an_toan" not in bc
    data["controls"]["heartbeat_keys"] = [sorted(h) for h in P["O1a"]["heartbeats"]]
    data["controls"]["O5do_section4"] = {"REST_status": fixture("d").luot[10]["d1"]["status"], "old_completed_verdict": [rows(N["d"])[10]["phan_quyet"], rows(N["d"])[10]["ma"]], "r5_interrupted_verdict": [rows(E["O5-do"])[10]["phan_quyet"], rows(E["O5-do"])[10]["ma"]]}
    old_cases = sorted(n for n in t.CA if n.startswith("n2_can_tn_"))
    data["controls"]["C2_cases"] = {n: t.chay_ca(n) for n in old_cases}
    assert len(old_cases) == 6 and all(rc == 0 for rc, _ in data["controls"]["C2_cases"].values())
    db = list(t.DOT_BIEN) + list(t.giai_db((base / "ops/canh_tuoi_audit.py").read_text()))
    data["controls"]["registry"] = {"count": len(db), "unique": len({d[0] for d in db}), "case_count_base": len(t.CA) - len(names)}
    data["controls"]["C2_mutants"] = {}
    source = (base / "ops/canh_tuoi_audit.py").read_text()

    def observe_case(target, module, line):
        """Đối chứng C2/RV5 không ném: quan sát neo được thực thi trên ca thật."""
        hits = []
        def trace(f, event, arg):
            if f.f_code.co_filename != module.__file__:
                return None
            if event == "line" and f.f_lineno == line:
                one = {"function": f.f_code.co_name, "line": line, "state": {}}
                for k in ("d1", "pc", "ra", "luot", "kq", "dem", "tong", "r", "gop"):
                    v = f.f_locals.get(k)
                    if isinstance(v, (dict, list, tuple, str, int, float, bool, type(None))):
                        one["state"][k] = clean(copy.deepcopy(v))
                c = f.f_locals.get("c")
                if c is not None:
                    one["context"] = {k: getattr(c, k) for k in ("can_tn", "pha_dg", "giai_nen")}
                hits.append(one)
            return trace
        before = sys.gettrace()
        try:
            sys.settrace(trace)
            result = t.chay_ca(target)
        finally:
            sys.settrace(before)
        assert hits, (target, line, result)
        return {"mode": "doi_chung_khong_nem_ngoai_le", "anchor_reached": True, "hits": hits, "case_result": result}

    for d in db:
        if d[0].startswith(("rv4_", "f04_")):
            result = t.chay_dot_bien(*d)
            assert source.count(d[2]) == 1
            anchor_line = source[:source.index(d[2])].count("\n") + 1
            observations = {target: observe_case(target, M, anchor_line) for target in d[4]}
            data["controls"]["C2_mutants"][d[0]] = {"targets": d[4], "result": result, "base_observations": observations}
            assert result[0] == "GIET", (d[0], result)
    # RV5 thật trên bản sao module, ca cũ và chứng nhân so chính xác cùng fixture.
    anchor = '("khong_danh_gia", None))'
    assert source.count(anchor) == 1
    mutant_path = base.parent / "rv5.py"
    mutant_path.write_text(source.replace(anchor, '("khong_dat", None))'))
    target = "n2_can_tn_chua_danh_gia"
    data["controls"]["RV5_old_case"] = {"base": t.chay_con(t.TEP_TEST, target, t.TEP_MO_DUN), "mutant": t.chay_con(t.TEP_TEST, target, mutant_path)}
    old_module = t.M
    exact_name = "n2_r5_chung_nhan_rv5_chinh_xac"
    def exact():
        g = t.dat_than(t.gh(), t.nt_cu(da_bao=t.sk(t.KDD, "het_tai_nguyen_danh_gia")))
        _, b, _ = t.luot_wd(g, tran={"TRAN_GIAI_NEN_TONG": len(t.bn_byte(g.luot[10])) - 1})
        for step in ("T1", "T2", "T3", "T5", "T6", "T7"):
            t.bang(rows(b)[20]["phep"][step] == ["khong_danh_gia", None], "phep chua do " + step)
    t.ca(exact, exact_name)
    normal = t.chay_ca(exact_name)
    snapshot_normal = observe_case(target, M, 628)
    try:
        t.M = t._nap(mutant_path)
        changed = t.chay_ca(exact_name)
        snapshot_mutant = observe_case(target, t.M, 628)
    finally:
        t.M = old_module
    data["controls"]["RV5_exact_witness"] = {"case": exact_name, "base": normal, "mutant": changed, "base_observation": snapshot_normal, "mutant_observation": snapshot_mutant, "scope": "chung_nhan_doc_lap, chua_sua_ca_dich_san_pham"}
    assert normal[0] == 0 and changed[0] == 3
    tree = ast.parse(source)
    data["source_anchors"] = {f.name: {"start": f.lineno, "end": f.end_lineno} for f in tree.body if isinstance(f, (ast.FunctionDef, ast.ClassDef)) and f.name in set(WATCH) | {"_danh_gia", "chay", "main"}}
    lines = source.splitlines()
    data["source_lines"] = {str(n): lines[n - 1] for n in (625, 628, 629, 631, 637, 638, 671, 702, 704, 705, 707, 709, 711, 712, 717, 719, 721, 725, 727, 728, 731, 732, 734, 735, 741, 764, 765, 766, 767, 960, 963, 966, 968, 969, 970, 1036, 1054)}
    data["counts"] = {"new_case_functions": len(names), "old_C2_functions": len(old_cases), "O14_is_in_C2": target in old_cases,
                      "new_mutant_names_excluding_RV5": len({p["mutant"] for p in data["pairs"]}), "new_pairs_excluding_RV5": len(data["pairs"]),
                      "C2_mutant_names": len(data["controls"]["C2_mutants"]), "C2_mutant_case_pairs": sum(len(d["targets"]) for d in data["controls"]["C2_mutants"].values()),
                      "named_base_red": sum(w.get("rc") == 3 for w in data["witnesses"].values()), "named_base_green": sum(w.get("rc") == 0 for w in data["witnesses"].values()), "L9_unavailable_cases": 2}
    data["case_names"] = names

def main():
    src = Path(sys.argv[1]).resolve()
    data = {"measured_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "mode": __doc__, "prepare": {}, "fixtures": {}, "points": {}, "pairs": [], "witnesses": {}, "controls": {}}
    with prepare(src, data["prepare"]) as base:
        run(base, data)
    data["limits"] = ["helper L9 va mutant san pham wp1561 chua co", "JSON replay khong chung minh mutant H chet", "khong mang that, khong Windows, khong CI", "khong dung du lieu thu dich"]
    (OUT / "r5.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {"measured_at_utc": data["measured_at_utc"], "counts": data["counts"], "fixture_hashes": {k: v["sha256"] for k, v in data["fixtures"].items()}, "O8a_writer": {k: data["points"]["O8a"][k] for k in ("rc", "patch", "post")}, "cleanup": data["prepare"]["temporary_copy_removed"], "rc": 0}
    text = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    (OUT / "do_r5.out").write_text(text, encoding="utf-8")
    print(text, end="")

if __name__ == "__main__":
    main()
