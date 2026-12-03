**M8 (bản 2) — sổ hoàn tất Packet #1463 (ADR-0060).** Thay cho bản 1 https://github.com/ducthangho/tra-luat/issues/1463#issuecomment-7198340040; khác bản 1 duy nhất ở Nghiệm thu 10: nay nằm trong `nghiem_thu` với `owner_waived` theo miễn của chủ kho (7198701339), trường `theo_doi_sau_land_nghiem_thu_10` bỏ, thay bằng `nghiem_thu_mien`. Đã kiểm bằng `packet_loop.py kiem-dong-wp` (clone đầy đủ): rc 0 — `ĐÓNG ĐƯỢC WP wp1463 — merge b1db69429d272cfde43681b4a9de1184c452c0f1`. Nhắc lại: **M1 CHƯA ĐẠT lúc merge** (kiem-merge thiếu `--p3-offline`, PR2-S13 P3 mở); chủ kho miễn hậu merge (7197978309, 7198259251); kiem-merge đo lại hậu merge rc 0.

```yaml
schema: wp_hoan_tat.v1
thay_the_cho: https://github.com/ducthangho/tra-luat/issues/1463#issuecomment-7198340040
packet: wp1463
issue: 1463
revision: 17
generation: 5
spec_path: ops/specs/wp1463-r1/SPEC.md
spec_ref: refs/heads/ops/wp1463-r1@63aac4b07977e39874aa46375f3196399f0f10e5
spec_hash: 2848e163bed43cdc825eaa1fa8add2f2820ddc011cb4e95f258b5e0649ec81d8
lease: wp1463-r17-g5-claude
lich_su_lease: "r11-g1 (dung §12) -> r14-g2 -> r15-g3 -> r16-g4 c8e37f4 -> r17-g5 1cf7677 (Mission r126); bia mo hai chieu moi buoc; rut han g5 tai 9b8515c"
lich_su_dac_ta: "r1..r13 qua 13 luot review dac ta Codex (luot 7 approve r6; luot 13 blocked 1 P3 S13); r14..r17 chu kho duyet bam truc tiep; r17 TACH PR2 (quyet dinh chu kho 7190564163, Mission r125 7b7d21d, cai r17 o r126 d279552)"
pr: 1551
H: d84f45c1b4a346d6c9c17da0ba9579a7d0fcc7c5
tree_H: 22b64e981758e5c7fb2e5cbd4ecfcb8be31d53b0
base: 1260fa0cba89353911e2f97188b2c04dab8139d7
numstat: "4 tep, +1150/-78 so base 1260fa0 (tran 6/2100, va < +1905 cua luot 4)"
merge:
  M: b1db69429d272cfde43681b4a9de1184c452c0f1
  parents: [4160d07f747dbdd4f5e96d7d3eb862f1e6bff2d7, d84f45c1b4a346d6c9c17da0ba9579a7d0fcc7c5]
  parents_nguon: "git cat-file -p b1db694 (khong dung base.sha cua PR)"
  tree_M: 26b74d4ea67f7a205c69f315d712516c95d569a6
  merged_at: "2026-11-26T15:30:37Z"
  merged_by: ducthangho
  ci_master: "run 45849804620 ci.yml push success 39/39 (ubuntu-latest)"
review:
  executor: "Claude Fable 5.2 (claude -p qua launcher.py run, duong API), 5 luot: 1 dung §12; 2 d0e08eb; 3 9333dd9; 4 02ebcea; 5 d84f45c (go vung + bo quan sat theo r17)"
  source_reviews: "Codex gpt-6-astra xhigh qua launcher.py run, 4 luot: 9cb47b6b blocked (C01-C04); 9f8ca052 changes_requested (C05, C06); d6f2e141 changes_requested (C07, C08); b2d53b0f approve cross_approved 0 finding tren d84f45c (verdict sha256 9e3e351c7c0f9ea0beef631b0fb38238454113fac8e1a03dc20edc626bd3ca04)"
  findings: "C01 measurement-liveness-oracle-crosses-scope va C02 b4-predicate-mutation-proof: DA VA THAT. C03-C08 (lop zone-audit-open-coverage-incomplete lap 6 lan, observation-timeout-leaves-process-running lap 3 lan): CHUYEN NO-PR2-DO-CAP-HDH theo quyet dinh TACH cua chu kho (r125), KHONG ghi da va"
  p3: "Moi P3 cua 13 luot review dac ta DA VA THAT tru PR2-S13 (P3 luot 13, khong co verdict dong): chu kho MIEN HAU MERGE (7197978309, gop 7198259251)"
  connector: "luot 1/2 Failed (het han muc); luot 2/2 sach tren d84f45c (7195195913); 1 luot tu dong khi bo draft tren cung SHA sach (ngoai ngan sach, chi doi chieu). Thu lo K3: readback chi co Failed => rc 12"
ci_pr: "H d84f45c: ci.yml 45839078965 success (23 + 1 skipped), lease-pr success, thu-hoi success; Nghiem thu 8: log gate-registry co CI_DANG_KY_KE_HOACH ... day_du va CI_DANG_KY ... DAT rc=0"
k7_m9: "ci-dot-bien-du 45839316331 tren H: success 11/11 (8 manh + gop + dot-bien-du + bien-nhan-audit); job registry in day_du"
windows:
  chu_kho: "windows: d84f45c1b4a346d6c9c17da0ba9579a7d0fcc7c5 mien (7194140359; lap lai trong 7198259251)"
  ci_windows: "khong chay (lease Windows_CI 0)"
duyet_chu_kho_chi_tiet:
  audit: "human_exact_head_audit.v1 https://github.com/ducthangho/tra-luat/issues/1551#issuecomment-7194108415 (updated 13:59:55Z < lan day H 14:26:29Z, luot CI dau 14:26:44Z)"
  kiem_merge_luc_merge: "rc 0 — DU DIEU KIEN MERGE tren d84f45c, NHUNG chay THIEU --p3-offline: M1 CHUA DAT luc merge (PR2-S13 P3 mo)"
  kiem_merge_hau_merge: "rc 0 — DU DIEU KIEN MERGE tren d84f45c voi --p3-offline PR2-S13 va --chu-kho-comment 7198259251 (windows + mien_p3), clone day du"
  merge: "chu kho bam merge"
moc_10_2_2_tren_M_chi_tiet:
  run: "passed — run 45849804620 event push head b1db694 attempt 1"
  checkout: "passed 39/39"
  workflow_definition: "passed — ops-do-workflow-definition.yml run 45856578218 (wd-run)"
  gate_output: "passed 39/39 (danh_gia_gate.py v3 sha256 0ea9a5e9); phan chung 3/3 not_measured"
head_da_review: d84f45c1b4a346d6c9c17da0ba9579a7d0fcc7c5
tree_h: 22b64e981758e5c7fb2e5cbd4ecfcb8be31d53b0
merge_commit: b1db69429d272cfde43681b4a9de1184c452c0f1
tree_m: 26b74d4ea67f7a205c69f315d712516c95d569a6
ci_master:
  run_id: 45849804620
  conclusion: success
  jobs: "39/39 success, ubuntu-latest"
lease_cuoi: wp1463-r17-g5-claude
moc_10_2_2:
  run: passed
  checkout: passed
  workflow_definition: passed
  gate_output: passed
nghiem_thu:
  "1 (bo xanh hai che do tren H: day du 86/86 + 524/524, nhe 86/86)": passed
  "2 (A/B base va H mot lenh: KET_LUAN_AB DAT 9/9, RC 0/0/0)": passed
  "3 (registry that: KET_LUAN_REGISTRY DAT)": passed
  "4 (go sach vung + bo quan sat, r17: grep 0 dong, vung rc 2)": passed
  "5 (thoi gian, bao cao)": passed
  "6 (ca va dot bien K1-K6, K8; T8/T18/T19 DO:c66, T47/T48 DO:c82)": passed
  "7 (bang fixture vung chep dung, ca K6)": passed
  "8 (cong kho 1677/1677; CI PR Ubuntu; K7)": passed
  "9 (KET_QUA.md)": passed
  "10 (sau merge, quan the 14 ngay; khong chan merge)": owner_waived
duyet_chu_kho: https://github.com/ducthangho/tra-luat/issues/1551#issuecomment-7194108415
mien_hau_merge: "https://github.com/ducthangho/tra-luat/pull/1551#issuecomment-7197978309 (mien_p3 PR2-S13) va #issuecomment-7198259251 (gop windows + mien_p3)"
ho_so_land: "khong PR land rieng (ADR-0060 M8, chi thi chu kho 26-11); readback tho o scratch phien dieu phoi, di PR luu tru hang tuan"
nha_lease: "rut han wp1463-r17-g5-claude ve 2026-11-26T15:50:00Z (thu_hoi_bang_rut_han, 9b8515c); ai-dang-giu 16:14:31Z (374 heads, thieu 0) NGUOI_GIU 0 tren 4/4 duong dan"
nghiem_thu_mien: "NT10 owner_waived — mien cua chu kho https://github.com/ducthangho/tra-luat/issues/1463#issuecomment-7198701339 (17:14:27Z); do quan the 14 ngay sau merge b1db694: (a) luot nhe dau tien, (b) ty le day_du <= 30 %, (c) trung vi buoc test registry <= 600 s; dieu phoi Mission giu lich, do lai khoang 2026-12-10 va ghi ban M8 bo sung"
no_mang_theo:
  - "NO-PR2-DO-CAP-HDH (goi ke nhiem, quyet dinh chu kho r125): C03-C08, PR2-S13, du ca zone/quan sat cay tien trinh, multiprocessing spawn/forkserver, preexec_fn, nen khong phai Linux"
  - "ab/registry chay bo bang chay_bo: KHONG bao dam don tien trinh con khi bi ngat/het gio (r17 Nghiem thu 4 (b))"
landed: true
```

---
_Generated by [Claude Code](https://claude.ai/code)_