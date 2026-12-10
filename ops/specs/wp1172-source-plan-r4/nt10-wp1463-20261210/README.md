# NT10 wp1463 — đo quần thể sau merge (2026-12-10 ~09:30Z)

Định nghĩa: SPEC r17 `ops/specs/wp1463-r1/SPEC.md` @ `63aac4b` (sha256 `2848e163…81d8`), Nghiệm thu 10.
Merge PR2: `b1db69429d272cfde43681b4a9de1184c452c0f1` lúc 2026-11-26T15:30:37Z. Cửa sổ 14 ngày đóng 2026-12-10T15:30:37Z;
phép đo lấy run `ci.yml` tạo tới 2026-12-10T08:14:17Z (run cuối có trong cửa sổ lúc đo).

Cách đo (chạy lại được): `lay_jobs.py` (REST runs `ci.yml` created>=merge, jobs `filter=latest` ⇒ attempt cuối, job `gate-registry*` nhãn `ubuntu-latest`)
→ hậu duệ bằng `git merge-base --is-ancestor b1db694 <head>` (sau khi fetch `refs/heads/*` + `refs/pull/*/head`) →
`lay_log.py` (steps REST + log job) → `tinh.py`. Kết quả từng job ở `bang.json`.

- Run `ci.yml` trong cửa sổ: 195. Job `gate-registry (ubuntu-latest)`: 168 (137 success, 29 cancelled, 2 failure). Hậu duệ của M: 141. Quần thể (success ∧ hậu duệ): **121**.
- 42 job trong quần thể đi đường nhanh (`DUONG_NHANH`, diff chỉ gồm `ops/{land,leases,reviews,specs}/**`): bước `test registry` **skipped**, 0 s, không có bản ghi `CI_DANG_KY_THOI_GIAN`. 1 job bước `success` 2 s mà không có bản ghi cho bộ. 78 job có bản ghi cho `ops/ci_provenance_test.py`.
- (a) lượt nhẹ đầu tiên: run 45863291856, job 140066502873, `push` head `695916e`, 2026-11-26T16:56:13Z — `CI_DANG_KY_KE_HOACH ops/ci_provenance_test.py: nhe — diff không chạm vùng đột biến`, khối nhẹ (`CA: 86/86 dat` · `DOT BIEN: 524 muc CHE DO NHE — do khi diff cham vung` · `TU KIEM PHAN HANG: DAT (2 dot bien)`), `KET_CUC_A3` `che_do nhe` `ket_luan_tong xanh`, `CI_DANG_KY ops/ci_provenance_test.py: ĐẠT rc=0` ⇒ **dat**.
- (b) tỷ lệ `day_du`: 35/78 = **44,9 %** > 30 % ⇒ **do_khong_dat** (≥ 30 mẫu). Không lật được trong phần cửa sổ còn lại: cần ≥ 39 lượt `nhe` nữa trước 15:30Z.
- (c) trung vị thời gian bước `test registry` (REST `steps[]`): trên cả 121 job = **1326 s**; chỉ trên 78 job bước chạy thật = 1834,5 s (nhe 1392 s, day_du 2714 s) ⇒ cả hai cách đọc > 600 s ⇒ **do_khong_dat** (≥ 30 mẫu).
- Đặc tả không nói job đường nhanh (bước skipped) có tính vào (c) hay không; hai cách đọc cho cùng kết luận nên không cần quyết.
