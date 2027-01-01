"""wp2243 r3: A8 thêm đích q_cha_thu_nhat; wp2232 r1: tệp kỳ vọng rỗng thì ghi 0 byte (nền sau wp2208 không còn dòng ĐỎ); wp2211 r1: không đổi mã; wp2210 r3 (A13 thêm vào đích của giu_bien_git, bo_sach; r2: thêm danh_sach_cu, bo_sach_tip, ca giu_van_chuyen_chi_so_0; r1: nền wp2206 r3, thêm giu_git_namespace, giu_git_shallow_file, bo_sach_merge_base, chi_giu_mot_chu_so; từ wp2200 r3, đổi tiền tố và bảng đột biến của A9, A10, A11, A14, A15; thêm A18, A19): dựng ba tệp kỳ vọng từ bảng ca/đột biến và tt_manh_nen.log, rồi đo ba diff của mục 5 trên chính log nền; in giờ UTC lúc xong."""
import re, subprocess, sys, time
from pathlib import Path
D = Path(__file__).resolve().parent
L = (D / "tt_manh_nen.log").read_text(encoding="utf-8").splitlines()
P = "k2g2210_"
CA = {"gop_master_vao_nhanh_phu": ["bo_ancestry"], "ours_nhanh_re_tu_b": ["chi_hai_dau"], "ff_toi_ours": ["bo_commit_gop"],
      "ours_nhanh_re_truoc_b": ["bo_ancestry"], "doi_mode": ["chi_blob"], "xoa_roi_them_lai": ["tha_vang"], "bo_sot_qua_v": ["quay_lai_lenh_gop"],
      "loai_to_tien_h": ["chi_P", "q_cha_thu_nhat"], "graft": ["bo_graft_file", "uu_tien_graft_thua_ke", "bo_sach"],
      "replace": ["bo_no_replace", "bo_sach_ban", "bo_sach_p", "bo_sach_q", "bo_sach"],
      "bien_thua_ke": ["giu_bien_git", "giu_git_shallow_file", "bo_sach_nong", "bo_sach_merge_base", "bo_sach"],
      "bien_chon_kho": ["bo_sach_ls_remote", "giu_bien_git", "giu_git_dir", "giu_git_namespace", "bo_sach"], "giu_van_chuyen": ["bo_giu_van_chuyen", "chi_giu_chi_so_0", "chi_giu_mot_chu_so"], "giu_van_chuyen_chi_so_0": ["bo_giu_van_chuyen"],
      "wf_vang_tai_b": ["bo_kiem_goc"], "thu_muc_con": ["bo_full_tree", "danh_sach_cu", "bo_sach_tip", "giu_bien_git", "bo_sach"], "b_khac_h_m_giu_b": ["so_voi_h", "goc_khong_sach"], "b_khac_h_m_ve_h": ["so_voi_h", "goc_khong_sach"],
      "thu_muc_con_sach": ["bo_full_tree_tip"]}
dot = {}
for c, ms in CA.items():
    for m in ms: dot.setdefault(P + m, []).append(P + c)
dot[P + "bo_cau_chan"] = ["k2g2156_a3_wf_doi_tren_master"]
BO = {"k2g2156_bo_full_history", "k2g2156_bo_rev_list_wf"}
dc = next(l for l in L if l.startswith("KE_DOI_CHUNG ")).split(" -> ")[1]
ca = sorted([l for l in L if l.startswith("KE_CA ")] + ["KE_CA " + P + c for c in CA])
db = sorted([l for l in L if l.startswith("KE_DOT_BIEN ") and l.split()[1] not in BO] + [f"KE_DOT_BIEN {k} -> {','.join(sorted(v))}" for k, v in dot.items()])
dd = sorted([l for l in L if l.startswith("KE_DOI_CHUNG ") and l.split()[1] not in BO] + [f"KE_DOI_CHUNG {k} -> {dc}" for k in dot])
(D / "ky_vong_ke.txt").write_text("\n".join(ca + db + dd) + "\n", encoding="utf-8")
(D / "ky_vong_do.txt").write_text("".join(l + "\n" for l in L if l.startswith("  ĐỎ  ")), encoding="utf-8")
ok = sorted([m.group(1) for l in L if (m := re.match(r"^  ok  (k2g2156_\S+) →", l)) and m.group(1) not in BO] + list(dot))
(D / "ky_vong_ok.txt").write_text("\n".join(ok) + "\n", encoding="utf-8")
def lech(nen, tep):
    r = subprocess.run(["diff", "-", str(D / tep)], input="".join(x + "\n" for x in nen), capture_output=True, text=True)
    return sum(1 for x in r.stdout.splitlines() if x[:1] in "<>"), r.returncode
ke_nen = [l for l in L if re.match(r"^(KE_CA|KE_DOT_BIEN|KE_DOI_CHUNG|KE_DOI_CHUNG_VANG) ", l)]
do_nen = [l for l in L if l.startswith("  ĐỎ  ")]
ok_nen = sorted(m.group(1) for l in L if (m := re.match(r"^  ok  (k2g2(?:156|210)_\S+)", l)))
print(f"KE_CA={len(ca)} KE_DOT_BIEN={len(db)} KE_DOI_CHUNG={len(dd)} OK={len(ok)} k2g2210_dot_bien={len(dot)}")
for ten, nen, tep in (("ke", ke_nen, "ky_vong_ke.txt"), ("do", do_nen, "ky_vong_do.txt"), ("ok", ok_nen, "ky_vong_ok.txt")):
    n, rc = lech(nen, tep); print(f"NEN_LECH {ten} dong={n} rc={rc}")
print("xong_utc=" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
