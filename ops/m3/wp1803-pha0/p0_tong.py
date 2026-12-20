import glob, json, os, statistics as st, sys
sys.dont_write_bytecode = True
D = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\p0\ket-qua"
for f in sorted(glob.glob(D + r"\*.jsonl")):
    ten = os.path.basename(f)
    if ten == "chay.jsonl":
        continue
    rs = [json.loads(l) for l in open(f, encoding="utf-8")]
    if ten.startswith("t62"):
        rc = {}
        for r in rs:
            rc[r["rc"]] = rc.get(r["rc"], 0) + 1
        song5_dl = sum(1 for r in rs if r["moc"][-1]["doc_lap"] and r["moc"][-1]["doc_lap"].get("song"))
        song5_lt = sum(1 for r in rs if r["moc"][-1]["con_song_that"])
        lech = sum(1 for r in rs for m in r["moc"] if m["doc_lap"] and m["con_song_that"] != m["doc_lap"].get("song"))
        noi_doi = sum(1 for r in rs if r["rc"] == 124 and r["moc"][-1]["doc_lap"] and r["moc"][-1]["doc_lap"].get("song"))
        print(ten, "n", len(rs), "rc", rc, "chau_song_5s(doc_lap)", song5_dl, "con_song_that_5s", song5_lt,
              "lech_hai_phep", lech, "rc124_ma_chau_song", noi_doi, "ly_do", {r["run_json"].get("ly_do_dung") for r in rs})
    elif ten.startswith("r1252"):
        qua = sum(r["qua_ca"] for r in rs)
        gt = sum(1 for r in rs if r["ghi_truoc_han"])
        tre = [r["tre_ghi_so_voi_goi"] for r in rs if r["tre_ghi_so_voi_goi"]]
        sk = {}
        for r in rs:
            sk[r["snapshot_ket_qua"]] = sk.get(r["snapshot_ket_qua"], 0) + 1
        dongbo = sum(1 for r in rs if r["qua_ca"] == r["ghi_truoc_han"])
        print(ten, "n", len(rs), "qua", qua, "ghi_truoc_han", gt, "qua_ca==ghi_truoc_han", dongbo,
              "tre_ghi(s) min/med/max", (round(min(tre), 2), round(st.median(tre), 2), round(max(tre), 2)) if tre else None,
              "snapshot", sk, "trang_thai", {r["trang_thai"] for r in rs})
    elif ten.startswith("r927"):
        for r in rs:
            print(ten, r["lan"], "venv" if r["trong_venv"] else "he_thong", [(t["nhan"], t["rc"], t["song"]) for t in r["thu"]])
