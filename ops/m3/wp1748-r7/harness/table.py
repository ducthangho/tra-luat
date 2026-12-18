#!/usr/bin/env python3
"""table.py - sinh bang TAT DINH tu log cua bon luot. Khong ket luan xanh/do: nguoi xac nhan la chu kho (r6 muc 7).

dung: table.py --harness H --out D
Doc D/<key>-<nen>/{results.jsonl, ids.json, sc/*.json, runner.jsonl}. Ghi:
  table.tsv          sha, key, nen, loai, id, nhan, nhan_goc, cap_cheo (nen kia:ket qua goc), ly_do (nguyen van, xuong dong thay bang \\n)
  obligations.json   trang thai nghia vu M3(a.1) cho (SHA, ID, nen) cua ba ID, tach khoi ket qua goc, kem tung dieu kien
  summary.json       dem nhan tung luot; tap do/skipped/not_run; T_do ngoai B_do theo nen (M3(b), de chu kho xac nhan);
                     cap thieu/lap; tien trinh con sot; luot thieu
Khong co dau thoi gian trong ba tep tren: cung log => cung byte."""
import json, os, sys

LABELS = ("passed", "failed", "skipped", "not_run", "not_applicable")
ID1, ID2, ID3 = "r812_nguoi_giu_dau_cheo_nguoc", "r812_r6_receipt_native", "bien_nhan_sha256_root_xuong_dong_dem_MOT"
SKIP = {ID1: "BoQua: đột biến bỏ thay dấu chéo ngược tương đương trên Windows",
        ID2: "BoQua: tên tệp byte native (surrogateescape) chỉ có trên POSIX",
        ID3: "BoQua: nền từ chối tên thư mục có xuống dòng"}


def jl(p):
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def jf(p):
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def oblig(plat, goc, sc):
    """Tra (dat: bool, dieu_kien: list[(ten, bool, bang_chung)]). Thieu chung cu => False."""
    def s(step):
        return sc.get(step) or {}

    def ok(step):
        return s(step).get("outcome") == "passed"

    def skip_ok(row, i, prefix=False):
        r = (row or {}).get("reason") or ""
        return (row or {}).get("raw_label") == "skipped" and (row or {}).get("cause") == "OSError" and \
            (r.startswith(SKIP[i]) if prefix else r == SKIP[i])
    i = goc["__id"]
    row = goc.get("row")
    passed = (row or {}).get("raw_label") == "passed"
    c = [("goc_co_mat", row is not None, (row or {}).get("raw_label"))]
    if plat == "windows":
        if i == ID1:
            c += [("goc_dat_hoac_skip_dung_ly_do", passed or skip_ok(row, i), (row or {}).get("reason")),
                  ("lease_7_dung_chot_cheo_nguoc", ok("id1_cheo_nguoc_cung_dich"), s("id1_cheo_nguoc_cung_dich").get("reason")),
                  ("lease_7_cheo_xuoi_cung_dich", ok("id1_cheo_xuoi_cung_dich"), s("id1_cheo_xuoi_cung_dich").get("reason")),
                  ("dich_khac_lease_0", ok("id1_dich_khac"), s("id1_dich_khac").get("reason"))]
        elif i == ID2:
            nat = s("id2_goc_nhanh_native")
            c += [("goc_dat_hoac_skip_dung_ly_do", passed or skip_ok(row, i), (row or {}).get("reason")),
                  ("review_0_khoi_phuc_state", ok("id2_khoi_phuc_state"), s("id2_khoi_phuc_state").get("reason")),
                  ("vao_dung_nhanh_native", passed or (nat.get("outcome") == "skipped" and nat.get("reason") == SKIP[ID2]
                                                       and nat.get("cause") == "OSError"), nat.get("reason")),
                  ("doi_chung_nul_11_state_giu", ok("id2_doi_chung_nul"), s("id2_doi_chung_nul").get("reason"))]
        else:
            mk = s("id3_mkdir_lf")
            win123 = mk.get("outcome") == "failed" and (mk.get("extra") or {}).get("winerror") == 123
            if mk.get("outcome") == "passed":
                c += [("tao_duoc_lf_thi_goc_dat", passed, (row or {}).get("reason"))]
            else:
                c += [("winerror_123_tai_mkdir", win123, mk.get("reason")),
                      ("goc_skip_dung_ly_do", skip_ok(row, i, prefix=True), (row or {}).get("reason")),
                      ("dem_mot_tren_duong_dan_hop_le_cung_cha", ok("id3_dem_mot_hop_le"), s("id3_dem_mot_hop_le").get("reason"))]
    else:
        def killed(m, frag=None):
            x = s("mut:" + m)
            why = json.dumps((x.get("extra") or {}).get("ly_do_dich"), ensure_ascii=False)
            return x.get("outcome") == "passed" and (frag is None or frag in why), x.get("reason") or why[:300]
        c += [("goc_dat", passed, (row or {}).get("reason"))]
        if i == ID1:
            c += [("bat_dot_bien_bo_chuan_hoa_cheo_sai_ket_qua_lease",) + killed("r812_bo_dau_cheo_nguoc", "đòi rc=7")]
        elif i == ID2:
            c += [("ten_byte_0x80_that", ok("id2_ten_byte_0x80"), s("id2_ten_byte_0x80").get("reason")),
                  ("bat_dot_bien_ghi_truoc_ma_hoa",) + killed("r812_r6_encode_after_truncate")]
        else:
            c += [("thu_muc_lf_that", ok("id3_mkdir_lf"), s("id3_mkdir_lf").get("reason")),
                  ("bat_dot_bien_tach_dong_sai",) + killed("bien_nhan_root_xuong_dong_tach_tu_trai"),
                  ("bat_dot_bien_tha_vo_dieu_kien",) + killed("bien_nhan_root_xuong_dong_tha_vo_dieu_kien")]
    return all(x[1] for x in c), [dict(dieu_kien=n, dat=bool(v), bang_chung=e) for n, v, e in c]


def cap_cheo(loaded, nghia_vu=None, ba_id=()):
    """Quyet dinh wp1748-r6-skip-nen-tang muc 1c: ca skip khop danh sach niem phong (runner da xet 1a, 1b) chi thanh
    `not_applicable` khi CUNG SHA, CUNG ID, tren nen KIA co ket qua goc `passed` hoac `failed`. Thieu luot nen kia, hoac nen
    kia khong chay that => giu `skipped`. Ghi bang chung vao dong."""
    for (key, plat), rows in loaded.items():
        if rows is None:
            continue
        kia = "posix" if plat == "windows" else "windows"
        other = {(r["kind"], r["id"]): r for r in (loaded.get((key, kia)) or [])}
        for r in rows:
            if not r.get("skip_list_match"):
                continue
            o = other.get((r["kind"], r["id"]))
            raw = o.get("raw_label") if o else None
            r["cap_cheo"] = dict(nen_kia=kia, ket_qua_goc_nen_kia=raw)
            them = True
            if r["id"] in ba_id:  # quyet dinh r7 muc 3: them dieu kien nghia vu `dat` tren CA HAI nen cua cung SHA
                nv = (nghia_vu or {})
                them = nv.get((key, "windows", r["id"])) is True and nv.get((key, "posix", r["id"])) is True
                r["cap_cheo"]["nghia_vu_hai_nen"] = them
            if r["label"] == "skipped" and raw in ("passed", "failed") and them:
                r["label"] = "not_applicable"


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or set(d) != {"--harness", "--out"}:
        raise SystemExit(2)
    with open(os.path.join(d["--harness"], "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    out = d["--out"]
    tsv, obl, summ = [], [], dict(legs={}, missing_legs=[], m3b={})
    reds = {}
    loaded = {(k, p): jl(os.path.join(out, f"{k}-{p}", "results.jsonl")) for k, p in cfg["order"]}
    nghia_vu = {}
    for k, p in cfg["order"]:  # tinh nghia vu (bang M3(a.1) lam tieu chi) TRUOC cap cheo
        rows0 = loaded.get((k, p))
        if rows0 is None:
            continue
        leg0 = os.path.join(out, f"{k}-{p}")
        sc0 = {}
        for f in sorted(os.listdir(os.path.join(leg0, "sc"))) if os.path.isdir(os.path.join(leg0, "sc")) else []:
            x = jf(os.path.join(leg0, "sc", f))
            sc0[x["step"]] = x
        by0 = {r["id"]: r for r in rows0 if r["kind"] == "pl"}
        for i in cfg["m3a1_ids"]:
            nghia_vu[(k, p, i)] = oblig(p, dict(__id=i, row=by0.get(i)), sc0)[0]
    cap_cheo(loaded, nghia_vu, tuple(cfg["m3a1_ids"]))
    for key, plat in cfg["order"]:
        leg = os.path.join(out, f"{key}-{plat}")
        rows = loaded[(key, plat)]
        ids = jf(os.path.join(leg, "ids.json"))
        if rows is None or ids is None:
            summ["missing_legs"].append(f"{key}-{plat}")
            continue
        want = [("pl", i) for i in ids["packet_loop"]["registry"]] + [("lt", i) for i in ids["launcher"]]
        have = [(r["kind"], r["id"]) for r in rows]
        bad_label = sorted({r["label"] for r in rows} - set(LABELS))
        cnt = {lab: sum(r["label"] == lab for r in rows) for lab in LABELS}
        na_bad = sorted(r["id"] for r in rows if "na_diagnostic_ok" in r and not r["na_diagnostic_ok"])
        rl = jl(os.path.join(leg, "runner.jsonl")) or []
        end = [x for x in rl if x.get("ev") == "leg_end"]
        units = [x for x in rl if x.get("ev") == "unit_end"]
        summ["legs"][f"{key}-{plat}"] = dict(
            sha=cfg[key], counts=cnt, unknown_labels=bad_label,
            missing_pairs=sorted(f"{k}:{i}" for k, i in set(want) - set(have)),
            duplicate_pairs=sorted(f"{k}:{i}" for k, i in {x for x in have if have.count(x) > 1}),
            extra_pairs=sorted(f"{k}:{i}" for k, i in set(have) - set(want)),
            failed=sorted(f"{r['kind']}:{r['id']}" for r in rows if r["label"] == "failed"),
            skipped=sorted(f"{r['kind']}:{r['id']}" for r in rows if r["label"] == "skipped"),
            not_run=sorted(f"{r['kind']}:{r['id']}" for r in rows if r["label"] == "not_run"),
            not_applicable=sorted(f"{r['kind']}:{r['id']}" for r in rows if r["label"] == "not_applicable"),
            na_diagnostic_mismatch=na_bad,
            skip_list_khong_khop=sorted(f"{r['kind']}:{r['id']}" for r in rows if r.get("skip_list_match") is False),
            skip_list_khong_co_cap_cheo=sorted(f"{r['kind']}:{r['id']}" for r in rows
                                               if r.get("skip_list_match") and r["label"] == "skipped"),
            units_timed_out=sorted(u["unit"] for u in units if (u.get("report") or {}).get("timed_out")),
            units_leftover_killed=sorted(u["unit"] for u in units if (u.get("report") or {}).get("leftover_killed")),
            units_remaining_processes=sorted(u["unit"] for u in units if (u.get("report") or {}).get("remaining_after_kill")),
            leg_end_present=bool(end),
            checkout_clean_after=end[0].get("checkout_clean_after") if end else None)
        reds[(key, plat)] = {f"{r['kind']}:{r['id']}" for r in rows if r["label"] == "failed"}
        for r in sorted(rows, key=lambda r: (r["kind"], r["id"])):
            cc = r.get("cap_cheo")
            tsv.append("\t".join([cfg[key], key, plat, r["kind"], r["id"], r["label"], r["raw_label"],
                                  f'{cc["nen_kia"]}:{cc["ket_qua_goc_nen_kia"]}' if cc else "",
                                  (r.get("reason") or "").replace("\\", "\\\\").replace("\n", "\\n").replace("\t", "\\t")]))
        sc = {}
        for f in sorted(os.listdir(os.path.join(leg, "sc"))) if os.path.isdir(os.path.join(leg, "sc")) else []:
            x = jf(os.path.join(leg, "sc", f))
            sc[x["step"]] = x
        byid = {r["id"]: r for r in rows if r["kind"] == "pl"}
        for i in cfg["m3a1_ids"]:
            ok, cond = oblig(plat, dict(__id=i, row=byid.get(i)), sc)
            goc = byid.get(i) or {}
            obl.append(dict(sha=cfg[key], key=key, platform=plat, id=i, ket_qua_goc=goc.get("raw_label"),
                            ly_do_goc=goc.get("reason"), cause_goc=goc.get("cause"), nghia_vu="dat" if ok else "khong_dat",
                            dieu_kien=cond, buoc=sorted(s for s in sc if s in cfg["scen_steps"][i]),
                            buoc_thieu=sorted(set(cfg["scen_steps"][i]) - set(sc))))
    for plat in ("windows", "posix"):
        if ("B", plat) in reds and ("T", plat) in reds:
            summ["m3b"][plat] = dict(t_red_not_in_b_red=sorted(reds[("T", plat)] - reds[("B", plat)]),
                                     b_red=len(reds[("B", plat)]), t_red=len(reds[("T", plat)]))
    ctl = jl(os.path.join(out, "controller.jsonl")) or []
    summ["legs_end"] = [dict(key=x["key"], platform=x["platform"], reap_rc=x.get("reap_rc"),
                             timed_out=(x.get("report") or {}).get("timed_out"),
                             remaining=(x.get("report") or {}).get("remaining_after_kill"),
                             wsl_remaining=x.get("wsl_remaining")) for x in ctl if x.get("ev") == "leg_end"]
    with open(os.path.join(out, "table.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("sha\tkey\tnen\tloai\tid\tnhan\tnhan_goc\tcap_cheo\tly_do\n" + "".join(x + "\n" for x in tsv))
    for name, obj in (("obligations.json", obl), ("summary.json", summ)):
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
