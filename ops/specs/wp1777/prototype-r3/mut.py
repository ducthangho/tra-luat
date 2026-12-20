import os, sys, subprocess, re
L = "/tmp/claude-0/s/032647733717/scratchpad/b1777/ops/lease_publish.py"
goc = open(L, encoding="utf-8").read()
DB = [
 ("H1", "    if len(su) != len(mau) or any(type(d) is not dict or d.get(\"event\") != m[1] for d, m in zip(su, mau)):", "    if False:", "RT-H1_atexit_thua_cuoi"),
 ("H2", "        if set(d) != chung | rieng[loai] or", "        if False and set(d) != chung | rieng[loai] or", "RT-H2_khoa_thua_version"),
 ("H3_pid", "    if not mg or int(mg.group(1), 16) != p.pid or", "    if not mg or", "B2_nhom_goc_giu_ma_pid_gia"),
 ("H3_ma", "    mg = re.fullmatch(re.escape(ma) + \"/\" + sid_re, g) if type(g) is str else None", "    mg = re.fullmatch(r\"[^/]*/\" + sid_re, g) if type(g) is str else None", "DKC1_iii_ca_nhom_sid_ma_khac"),
 ("H3_cap", "    if any(d[\"sid\"] != (g if v == \"g\" else c) for d, (v, _l) in zip(su, mau)):", "    if False:", "DKC1_ii_pid_up_chi_trong_start"),
 ("H4_don_dieu", "    if any(b < a for a, b in zip(tg, tg[1:])) or tg[0] < p.t0 or tg[-1] > p.t1:", "    if tg[0] < p.t0 or tg[-1] > p.t1:", "RT-L04d_time_chuoi_19Z_gt_1Z"),
 ("H4_t0", "    if any(b < a for a, b in zip(tg, tg[1:])) or tg[0] < p.t0 or tg[-1] > p.t1:", "    if any(b < a for a, b in zip(tg, tg[1:])) or tg[-1] > p.t1:", "RT-L05_phat_lai_local_cu_doi_ma_pid"),
 ("H4_t1", "    if any(b < a for a, b in zip(tg, tg[1:])) or tg[0] < p.t0 or tg[-1] > p.t1:", "    if any(b < a for a, b in zip(tg, tg[1:])) or tg[0] < p.t0:", "C5_doi_thoi_gian_10s"),
 ("H5_argv", "    sai += [\"argv gốc\"] if bg[\"argv\"] != p.lenh or", "    sai += [\"argv gốc\"] if", "RT-L03b_trace_lenh_that_tren_Rp"),
 ("H5_exit", "        if k[1] in (\"exit\", \"atexit\") and any(not so_nguyen(d[\"code\"]) or d[\"code\"] != 0 or", "        if k[1] in (\"exit\", \"atexit\") and any(", "B5_up_exit_128"),
 ("H5_child_start", "                                   or cs[\"child_class\"] != \"transport/file\" or not so_nguyen(cs[\"child_id\"])\n                                   or cs[\"child_id\"] != 0 or cs[\"use_shell\"] is not True) else []",
  "                                   or cs[\"child_class\"] != \"transport/file\" or not so_nguyen(cs[\"child_id\"])\n                                   or cs[\"child_id\"] != 0) else []", "C10_gia_khong_shell"),
 ("H5_child_exit", "                                  or not so_nguyen(ce[\"pid\"]) or ce[\"pid\"] <= 0 or ce[\"pid\"] == p.pid", "                                  or not so_nguyen(ce[\"pid\"]) or ce[\"pid\"] <= 0", "RT-L04a_child_exit_pid_bang_pid_cha"),
 ("H5_code_kieu", "        if k[1] in (\"exit\", \"atexit\") and any(not so_nguyen(d[\"code\"]) or", "        if k[1] in (\"exit\", \"atexit\") and any(", "RT-L04c2_exit_goc_code_false"),
]
for ten, cu, moi, ca in DB:
    assert goc.count(cu) == 1, ten
    tep = f"/tmp/claude-0/s/032647733717/scratchpad/p1777/mut_{ten}.py"
    open(tep, "w", encoding="utf-8").write(goc.replace(cu, moi))
    ra = subprocess.run([sys.executable, "-B", "run6.py", ca], capture_output=True, text=True, env=dict(os.environ, LP=tep)).stdout.strip().splitlines()
    dong = [x for x in ra if x.startswith(ca)]
    print(f"{ten:16s} {ca:42s} -> {dong[0][len(ca):].strip()[:70] if dong else ra[-1:]}")
