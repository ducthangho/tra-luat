tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-GATE
packet_id: kiem-dong-wp-gate
revision: 2
thay_the_revision: 1   # sha256 3e075bd1dd0971075c9a62e34f14a870d2d38b24777e4d9c127cb10e934368cb (agy spec lượt 1 REQUEST_CHANGES, 7 lớp)
packet_issue: 1864
trang_thai: nhap              # NHÁP — E2: chủ kho duyệt băm (ADR-0067 QĐ2: không thuộc Mission có plan_hash duyệt hướng).
---

# `kiem-dong-wp-gate` — lát A: bộ thu thập đầu vào và quyết định cho `kiem-dong-wp` (chạy tay, chưa có workflow) — **r2**

> Chủ kho, phiên `session_015Gtxrcf3umP9p6Gtbm8ooN`: "Thực hiện đầy đủ quy trình đến đóng việc đi"; "Q1-Q8 theo khuyến
> nghị"; 24-12-2026 "Split into A and B" (sau review đặc tả lượt 1: 7 tệp vượt trần `ADR-0053`, sửa ADR là E5).
> **Lát A** (packet này): bộ thu thập + quyết định, CLI chạy tay, không gọi API ghi. **Lát B** (packet kế nhiệm, Issue
> mở khi lát A land): workflow `issues: closed`, quyền ghi Issue, sửa `ADR-0060` M11 và PROTOCOL §20 — chạm **E5**.

## 0. Cách chạy

- **Executor** `claude`, `claude-opus-5-6`, subscription. Trước lượt, trong đúng env:
  `claude --setting-sources "" auth status --json` ⇒ `loggedIn: true`, `authMethod` ∈ {`claude.ai`, `oauth_token`},
  `apiProvider: "firstParty"`. Lệnh: `python3 .claude/dev/launcher.py run --workspace <clone> --expected-repo
  ducthangho/tra-luat --expected-root-commit 394e93468fc8d84ec20938e6df8fb7ab72b2cc37 --expected-head <base>
  --prompt-file <p> --expected-prompt-sha256 <h> --run-root <r> --name <n> --agent claude --json -- env -u ANTHROPIC_API_KEY
  -u ANTHROPIC_AUTH_TOKEN -u TL_ANTHROPIC_API_KEY -u TL_MASTER_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY -u TL_GEMINI_API_KEY
  claude -p <prompt> --model claude-opus-5-6 --permission-mode acceptEdits --output-format json`. Trust Folder (Q6): ghi
  tạm `hasTrustDialogAccepted` cho đúng thư mục clone, gỡ ngay sau lượt. `acceptEdits` chặn ghi `.claude/**` ⇒ dòng `MOI`
  trong `.claude/dev/ci_dang_ky_test.py` do executor ghi ra tệp vá ngoài cây, phiên điều phối áp tay.
- **Reviewer** `google_antigravity`, `gemini-4-neon-xhigh`, đường `sub` trên ASUS (`dkmt-router`, giữ `D:\tl-win\KHOA.txt`):
  `python .claude/dev/launcher.py run … --json -- python .claude/dev/agy_route.py exec --thu-tu sub -- -p <prompt> --model
  gemini-4-neon-xhigh --output-format json`. Biên nhận khai `provider: google_antigravity`, `model_family: gemini`,
  `execution_surface: antigravity`, `transport: machine/local` kèm `run.json`; `verdict_lop.v1` chỉ `reviewer: {provider,
  model_family}`. Sandbox của agy không gọi được GitHub ⇒ phiên điều phối đưa sẵn readback JSON thô (mục 1) vào prompt.
- **Nhánh thi công** rẽ từ `continuation_base`; lease ở nhánh `ops/` riêng (#1852 `LEASE_VAO_MAC_DINH`).

## 1. Phép đo nền (đo 2026-12-24T02:45–02:55Z, `origin/master` `bbe8290`, đã fetch `refs/heads/*` và `refs/tags/luu-tru/*`)

| đo cái gì | nơi / lệnh | kết quả |
|---|---|---|
| cổng | `.claude/dev/packet_loop.py` `cmd_kiem_dong_wp` (dòng 4320); D5 `_d5_ap` (4200) áp khi commit mang dấu cổng D5 là tổ tiên `merge_commit^1`; dòng miễn qua `_dong_chu_kho` (3454): đọc ĐÚNG MỘT comment readback JSON, đòi `user.login == "ducthangho"` | lát A gọi lệnh này của `origin/master`, không sửa |
| luật hiệu lực | `ADR-0062` N1: đặc tả **không có** dòng `dieu_kien_merge` vẫn áp mặc định; có ĐÚNG MỘT dòng thì kiểm OID land; hai dòng hoặc sai mẫu ⇒ fail-closed | Q2 r2 theo đúng luật này (sửa lớp `sai-luat-hieu-luc-adr0062`) |
| văn phạm M8 thật | readback `GET /repos/ducthangho/tra-luat/issues/1852/comments` (đo 02:48Z) | comment `8006555849` và `8008351875` (`ducthangho`): khối rào ` ```yaml ` chứa khoá `packet`, `merge_commit`, `lease_cuoi` (và các khoá M8 khác) |
| văn phạm `don_rac.v1` thật | cùng readback | comment `8007006216` (`ducthangho`): HAI khối ` ```json ` mỗi khối có `"schema": "don_rac.v1"` |
| Issue không theo văn phạm | readback `#1840`, `#1837` | biên nhận viết dạng văn xuôi Markdown, không có khối rào ⇒ lát A phải báo `KHONG_DO_DUOC`, không đoán |
| bộ quét lease | `ops/lease_publish.py`: `_cac_ref_cuc_bo` (582), `_quet_lease_toan_kho` (764), `lenh_ai_dang_giu` (2781) | dùng lại qua import; không sửa tệp |
| phạm vi | `rg -l '^dieu_kien_merge: ADR-0060@' ops/specs/*.md \| wc -l` | **47** tệp đặc tả trên **558** tệp `ops/specs/*.md` |
| workflow nghe `issues` | `rg -n 'issues' .github/workflows/*.yml` | **5** tệp có chữ, **0** tệp có sự kiện `issues:` (chỉ liên quan lát B) |
| lease | `ops/lease_publish.py ai-dang-giu --root .` cho đủ 4 đường dẫn write set | đo lại lúc cấp lease (L5) |
| lớp review | `ops/lease_publish.py::_tinh_lop_tu_write_set` trên 4 đường dẫn | đo lại lúc cấp lease; dự kiến `sensitive` (`ops/**/*.py`, `.claude/dev/**`) |
| kích thước | ước lượng | ~300–420 dòng thêm, **4** tệp (3 mã + spec) — dưới cặp trần `ADR-0053` (6 tệp / 450 dòng thêm); đo `git diff --numstat` thật trước review mã, vượt thì dừng |

## 2. Quyết định

| mã | quyết định |
|---|---|
| Q1 | Lát A KHÔNG có workflow, KHÔNG gọi API ghi. CLI `python ops/kiem_dong_wp_gate.py --issue N --readback <thư mục> [--root .]` đọc readback JSON thô đã lưu (Issue + mọi trang comment) rồi in quyết định JSON. Chế độ `--lay` (chỉ GET, phân trang `per_page=100&page=k` tới trang rỗng) lưu readback; không có cờ ghi. |
| Q2 | **Áp ADR-0060** theo `ADR-0062` N1: tìm đặc tả qua `spec_path`/`spec_hash` của lease; sha256 blob ≠ `spec_hash` ⇒ `DO`. Đếm dòng `^dieu_kien_merge: ADR-0060@[0-9a-f]{40}$`: 0 dòng ⇒ ÁP; 1 dòng ⇒ OID phải nằm trên `--first-parent origin/master` (ba phép đo như `ADR-0053` *Hiệu lực*) ⇒ ÁP, OID sai ⇒ `DO`; ≥2 dòng hoặc dòng bắt đầu `dieu_kien_merge:` sai mẫu ⇒ `DO`. Không có nhánh `KHONG_AP`. |
| Q3 | **Tìm lease:** quét blob `ops/leases/*.yaml` trên `refs/remotes/origin/*` (mọi nhánh) và `refs/tags/luu-tru/*`, dùng `_quet_lease_toan_kho` của `ops/lease_publish.py`. Trước quét: so TẬP cặp `(ref, oid)` của `git ls-remote origin 'refs/heads/*' 'refs/tags/luu-tru/*'` (bỏ `^{}`) với `git for-each-ref` cục bộ cùng phạm vi; thiếu cặp hoặc lệch oid ⇒ `KHONG_DO_DUOC`; kho nông ⇒ `KHONG_DO_DUOC`. Chọn lease có `packet_issue == N` và `role` vắng hoặc `executor`; xếp theo `(revision, generation)` lớn nhất; nhiều blob KHÁC NHAU cùng khoá lớn nhất ⇒ `KHONG_DO_DUOC`; lease YAML hỏng của Issue khác bị bỏ qua, của chính Issue N ⇒ `KHONG_DO_DUOC`. Không thấy ⇒ `KHONG_DO_DUOC`. |
| Q4 | **Văn phạm M8:** khối rào ` ```yaml ` … ` ``` ` trong comment của `ducthangho` hoặc `github-actions[bot]`, YAML là mapping có đủ khoá `packet`, `merge_commit`, `lease_cuoi` và `packet == lease.packet_id`; nhiều khối hợp lệ ⇒ lấy khối của comment `created_at` mới nhất (cùng thời điểm ⇒ `id` lớn hơn); không khối nào ⇒ `KHONG_DO_DUOC`. **`don_rac.v1`:** mọi khối ` ```json ` có `"schema": "don_rac.v1"` trong comment của hai tác giả ấy; chọn bản mới nhất cho MỖI `dot` ∈ {1, 2} có `che_do == "ap_dung"`; loại `dot` khác. D5 cần thì cổng tự đòi; lát A chỉ truyền cả hai khi có. **Miễn:** comment mới nhất của `ducthangho` có dòng bắt đầu `mien_cong:`; truyền NGUYÊN readback JSON của đúng comment ấy (đối tượng `{user, body, …}` như API trả) vào `--chu-kho-comment`. |
| Q5 | **Gọi cổng:** `git show origin/master:.claude/dev/packet_loop.py` ra thư mục tạm cùng các tệp nó import (theo cách `feedback_chay_cong_tu_master`), chạy `kiem-dong-wp --root <kho> --bien-ban <tệp M8> --lease <tệp lease> [--bien-nhan-don …]* [--chu-kho-comment …]`, trần 300 s. Quyết định: rc=0 VÀ stdout có dòng bắt đầu `ĐÓNG ĐƯỢC WP` ⇒ `DAT`; rc=12 (`RC_GATE`) VÀ stderr có dòng `CHƯA ĐÓNG ĐƯỢC WP` ⇒ `DO` kèm các dòng `THIẾU`; mọi trường hợp khác (rc khác, rc=0 mà thiếu dòng dương, timeout, ngoại lệ) ⇒ `KHONG_DO_DUOC`. |
| Q6 | Trust Folder như mục 0. |

## 3. `write_set`

- `ops/kiem_dong_wp_gate.py` (mới)
- `ops/kiem_dong_wp_gate_test.py` (mới — ca `rkdw_*`, bảng đột biến `TinHieuChotCa`, dòng tổng `kiem_dong_wp_gate tests: N/N ca QUA · M/M dot bien GIET`)
- `.claude/dev/ci_dang_ky_test.py` (một mục `MOI`)
- `ops/specs/kiem-dong-wp-gate-r2.md` (tệp này)

## 4. `ngoai_pham_vi`

- Lát B: `.github/workflows/ops-kiem-dong-wp.yml`, quyền `issues: write`, mở lại Issue, comment bot, khử `@mention`,
  `concurrency`/`timeout`/`persist-credentials`, sửa `ADR-0060` M11 và `docs/PROTOCOL_DA_PHIEN.md` §20.
  Lớp `an-ninh-workflow-va-vong-lap-dong-mo` của review lượt 1 chuyển nguyên sang đặc tả lát B (ghi ở `hinh_dang_ke_thua` của nó).
- `.claude/dev/packet_loop.py`, `ops/lease_publish.py` — chỉ import/gọi, không sửa.
- Chữa các Issue cũ viết biên nhận dạng văn xuôi (`#1840`, `#1837`): lát A báo `KHONG_DO_DUOC`.

## 5. `muc_tieu`

1. `ops/kiem_dong_wp_gate.py` — `so_ref()`, `tim_lease()`, `ap_adr0060()`, `thu_m8()`, `thu_don_rac()`, `thu_mien()`, `goi_cong()`, `quyet_dinh()`; CLI `--lay` / `--issue`.
2. `ops/kiem_dong_wp_gate_test.py` — một ca cho mỗi nhánh của Q2–Q5, đồ giả `git`/cổng GIỮ TRẠNG THÁI, readback giả có ≥2 trang.
3. `.claude/dev/ci_dang_ky_test.py` — dòng `MOI`, regex `^kiem_dong_wp_gate tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$`.

## 6. `nghiem_thu` (ca trong `ops/kiem_dong_wp_gate_test.py`; mỗi ca kèm đột biến có tên trong bảng)

| # | tiêu chí | đỏ khi (đột biến) |
|---|---|---|
| N1 | `rkdw_ap_0_dong`: đặc tả 0 dòng `dieu_kien_merge` ⇒ ÁP (gọi cổng) | `Q2_0_dong_la_khong_ap` |
| N2 | `rkdw_ap_2_dong_va_sai_mau`: 2 dòng / dòng sai mẫu ⇒ `DO`, không gọi cổng | `Q2_lay_dong_dau` · `Q2_bo_kiem_mau` |
| N3 | `rkdw_ap_oid_gia`: OID không trên first-parent master ⇒ `DO` | `Q2_bo_kiem_oid` |
| N4 | `rkdw_spec_hash_lech`: blob đặc tả ≠ `spec_hash` ⇒ `DO` | `Q2_bo_kiem_spec_hash` |
| N5 | `rkdw_ref_lech`: `ls-remote` có cặp mà cục bộ thiếu; cùng tên khác oid; kho nông ⇒ `KHONG_DO_DUOC` | `Q3_so_ten_khong_so_oid` · `Q3_bo_kiem_nong` |
| N6 | `rkdw_lease_chi_con_trong_tag`: lease chỉ có ở `refs/tags/luu-tru/*` ⇒ tìm thấy | `Q3_bo_quet_tag` |
| N7 | `rkdw_lease_chon`: hai `(revision, generation)` ⇒ chọn lớn nhất; hai blob khác nhau cùng khoá ⇒ `KHONG_DO_DUOC`; `role: reviewer` bị bỏ | `Q3_lay_ban_dau` · `Q3_bo_kiem_trung` · `Q3_bo_loc_role` |
| N8 | `rkdw_m8_tac_gia_va_moi_nhat`: M8 của tác giả khác bị bỏ; hai M8 ⇒ bản mới nhất; `packet` lệch lease ⇒ bỏ; không có ⇒ `KHONG_DO_DUOC` | `Q4_bo_loc_tac_gia` · `Q4_lay_cu` · `Q4_bo_kiem_packet` |
| N9 | `rkdw_don_rac_hai_dot`: chọn mới nhất của dot 1 VÀ dot 2 (`ap_dung`), loại `chay_kho` | `Q4_chi_lay_mot_dot` · `Q4_nhan_chay_kho` |
| N10 | `rkdw_mien_readback_tho`: truyền đúng đối tượng comment (có `user.login`) của `ducthangho`; comment `mien_cong:` của người khác bị bỏ | `Q4_truyen_body_tho` · `Q4_mien_bo_loc_tac_gia` |
| N11 | `rkdw_phan_trang`: readback 2 trang, M8 ở trang 2 ⇒ tìm thấy; `--lay` dừng ở trang rỗng | `Q1_chi_trang_1` |
| N12 | `rkdw_quyet_dinh`: rc=0+`ĐÓNG ĐƯỢC WP` ⇒ `DAT`; rc=12+`CHƯA ĐÓNG ĐƯỢC WP` ⇒ `DO` kèm dòng `THIẾU`; rc=0 không dòng dương, rc=2, rc=8, timeout ⇒ `KHONG_DO_DUOC` | `Q5_tin_rc0` · `Q5_rc_khac_la_do` |
| N13 | `rkdw_khong_ghi`: đồ giả đếm 0 lời gọi phương thức ghi (POST/PATCH/PUT/DELETE) ở mọi chế độ | `Q1_goi_ghi` |
| N14 | `rkdw_goi_cong_tu_master`: lệnh cổng chạy bản `git show origin/master:…`, không bản trên cây | `Q5_dung_ban_cay` |
| N15 | `python ops/kiem_dong_wp_gate_test.py` (`python` hoặc `python3`) xanh trọn, dòng tổng khớp regex N16, bảng đột biến giết hết (`TinHieuChotCa`, không HONG, không tín dụng giả), không tiến trình con sống sót | ca đỏ / đột biến sống |
| N16 | `python .claude/dev/ci_dang_ky_test.py` xanh với dòng `MOI` mới | regex sai / tệp không in dòng tổng |
| N17 | Đo thật trên `#1852` (đã đóng, có M8 + `don_rac.v1` dạng rào): `--lay` rồi `--issue 1852` ⇒ quyết định khớp lần chạy tay `kiem-dong-wp` bằng cùng đầu vào; và `#1840` ⇒ `KHONG_DO_DUOC` | lệch |
| N18 | Windows M3 `required` (`ops/**/*.py`, `.claude/dev/**`): ASUS, hai lượt nền/ứng viên dựng trong cùng một lệnh, mỗi lượt chạy N15, N16, danh sách test ID kèm kết quả, 0 `skipped`/`not_run` (ca POSIX-only khai rõ), >0 ca; đỏ ứng viên ⊆ đỏ nền; ca đỏ thuộc write set ⇒ E2 | thiếu vế (a)/(b)/(c) |
| N19 | `full_mutant_audit` (`ADR-0060` M9/K7): `ci-dot-bien-du.yml` `success` đúng head, MỌI job `success` | run/job đỏ |

**Chạy thử trên nền `bbe8290`:** N1–N16 là tệp mới ⇒ "chưa làm"; N17 đo sau khi có mã (tay: `kiem-dong-wp` trên đầu vào
#1852 phải chạy được bằng tay trước — phiên điều phối đo lúc cấp lease).

## 7. `nang_tran` — RỖNG (ADR-0069 Q3).

## 8. `luat_dung`

- PROTOCOL §12, `ADR-0069` Q2–Q4, `ADR-0060`.
- **E2** duyệt băm đặc tả (mang theo: băm, verdict approve).
- **E2** Windows ASUS offline > 15 phút theo `ADR-0060` M3, hoặc ca đỏ trong write set (mang theo: log hai lượt, tập ID đỏ).
- **E2** không chạy được `full_mutant_audit` (mang theo: run id, lỗi).
- **E2** thiếu quyền mở Issue lát B / kế nhiệm khi tách (mang theo: trục, mức đã dùng, phần còn lại).
- **E1** bế tắc sau `xet_lai_cach_lam` (mang theo: gốc rễ, phương án đã thử, đề xuất).

## 9. `pham_vi_e` — Không chạm E4/E5 (lát A không sửa ADR/PROTOCOL).

## 10. `hinh_dang_ke_thua` — `khong_ap_dung` (cùng packet_id; đếm lớp tiếp tục qua revision theo `ADR-0069` Q4).

## 11. `chua_do_duoc` — N17 cần mạng GitHub (phiên điều phối đo); sandbox reviewer không gọi được GitHub.

## 12. Review đặc tả lượt 1 (agy `gemini-4-neon-xhigh`, sub, ASUS, r1 `3de162b`) — REQUEST_CHANGES, xử lý ở r2

| class_slug | mức | xử lý |
|---|---|---|
| `sai-luat-hieu-luc-adr0062` | P1 | Q2 theo `ADR-0062` N1; N1–N4 |
| `tim-lease-va-ref-mu-sau-don-rac-d4` | P1 | Q3: quét `origin/*` + `luu-tru/*`, so cặp `(ref, oid)`, kho nông, tie-break, `role`; N5–N7 |
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | P1 | Q4 chốt văn phạm đo từ #1852; hai đợt; miễn truyền readback JSON; phân trang; N8–N11, N17 |
| `an-ninh-workflow-va-vong-lap-dong-mo` | P1 | chuyển sang lát B (mục 4) |
| `write-set-tran-adr0053-va-tham-quyen-e5` | P1 | tách lát: 4 tệp; `revision: 2`; E5 sang lát B |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | P2 | mỗi nhánh một đột biến có tên; N13–N19 |
| `so-do-nen-troi-va-sai-so-l1-l5` | P2 | đo lại trên `bbe8290` 02:45–02:55Z |
