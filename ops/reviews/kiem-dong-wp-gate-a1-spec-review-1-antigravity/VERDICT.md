## Biên bản Review ĐẶC TẢ — Lượt 1 (`kiem-dong-wp-gate-a1` r1, Issue `#1878`)

### 0. Preflight, định danh & bằng chứng tự đo (chỉ đọc)

- **Đối tượng review:** [kiem-dong-wp-gate-a1-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/ops/specs/kiem-dong-wp-gate-a1-r1.md) (456 dòng, 57.602 byte, LF thuần, `has_CR=False`, `ends_with_LF=True`) — packet kế nhiệm `KIEM-DONG-WP-GATE-A1` (`kiem-dong-wp-gate-a1`, `revision: 1`, Issue `#1878`), tách từ `kiem-dong-wp-gate` (`#1864`) theo `ADR-0069` Q3 mục 2.
- **Exact `reviewed_sha`:** `214813ac311d2ec96d2613df3657edc59889f782`
- **Exact `HEAD^{tree}`:** `74f44f924401f1a22854fe1b5713e7b95fc74e85`
- **SHA-256 tệp đặc tả:** `a7db553209394bc6f3aad0f45a469d11945831b1862c5c3d87d85809e0190add`
- **Worktree đầu/cuối:** sạch (`## HEAD (no branch)`, không tạo/sửa tệp trong repo; toàn bộ script dò đặt trong thư mục scratch ngoài repo).
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, `model` (cấu hình phiên): `Gemini Helium (XHigh)`, `serving_model` / `serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, `sandbox`: Standard Sandbox Mode (không truy cập mạng GitHub).
- **Phân loại Windows (`ADR-0060` M3, đúng thứ tự):** (1) không phải PR làn lưu trữ M8 → xét tiếp; (2) write set chạm `.claude/dev/ci_dang_ky_test.py` (`.claude/dev/**`), thêm mã Python dùng `subprocess`/`pathlib`/`encoding=`, và đặc tả khai `windows: required` ⇒ **`required`** (khớp N29).

**Tách biệt kết quả kiểm (`passed` / `failed` / `skipped` / `not_run` / `KHONG_DO_DUOC`):**

| nhóm | phép kiểm / lệnh | rc | bằng chứng dương / kết luận |
|---|---|---:|---|
| `passed` | `python -B .claude/dev/packet_loop.py adr-song --root .` | `0` | `sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])` |
| `passed` | `python -B .claude/dev/packet_loop.py doctrine-scan --root .` | `0` | `sạch — đã quét 19 tệp, 0 chỗ chép doctrine` |
| `passed` | `python -B scripts/tl.py doc-claims-check --strict --json` | `0` | `ok: true`, `files_scanned: 136`, `flags: []`, `advisory_count: 393` |
| `passed` | `python -B .claude/dev/packet_loop.py kiem-verdict` trên 3 tệp `ops/specs/kiem-dong-wp-gate/review/verdict_lop/dac_ta-{1,2,3}.json` | `0` | cả 3 `HỢP LỆ` (`changes_requested`); số lần xuất hiện ở `#1864`: `tim-lease-…` 3, `trich-m8-…` 3, `tieu-chi-…` 3, `sai-luat-…` 2, `write-set-…` 2, `so-do-nen-…` 2, `an-ninh-…` 1, `hop-dong-cli-…` 1 |
| `passed` | Grammar `_spec_merge` + `_che_khong_render` trên [kiem-dong-wp-gate-a1-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/ops/specs/kiem-dong-wp-gate-a1-r1.md) | `0` | `errors: []`, `bad_decl/inline/h1: []`, `packet_id=['kiem-dong-wp-gate-a1']`, `revision=['1']`; khớp Regex `ADR-0069` Q5; đủ 12 mục `soan-spec` §4; ánh xạ 4↔4 giữa §3 và §5; 0 `CHUA_CO`/`TODO`/`TBD`/`FIXME`/`feedback_chay_cong_tu_master` |
| `passed` | Đối chiếu §1 (trên OID cục bộ `H0=894c130f`, `M0=bbe8290e`, `S=d6177c91`) | `0` | Blob `packet_loop.py` (`115a47f6`), `launcher.py` (`29fc7836`), `ci_dang_ky_test.py` (`260a949c`) trùng giữa `H0` và `S`; root commit `394e9346…`; 13/13 dòng hàm trong [packet_loop.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/.claude/dev/packet_loop.py) khớp; 3 OID đầu tệp (`ADR-0055`, `0053`, `0060`) `at_oid=0`, `p1=commit`, `at_p1=128`, `in_fp_M0=True`, `is-shallow=false`; `ADR-0063` land tại `6fc9f6d9` (`2026-11-05`, tổ tiên `M0` `rc=0`); `ops/specs/*.md` mức đỉnh: `M0` `44/555`, `H0` `49/560`, `S` `44/555` (`HEAD` `50/561`); `tu_merge\|delegated_audited\|uy_quyen_thuong_truc` `0` dòng; `_tinh_lop_tu_write_set` trả `sensitive` (cả 4 và từng tệp); `60/60` tệp M8 ở `H0` đủ 3 khoá, `0` tệp thiếu `lease_cuoi`; AST `packet_loop.py` chỉ import cục bộ `['launcher']`; `len(MOI)+len(DA_NOI) = 26+15 = 41`; 4 PR numstat (`#1859` 2/+386/19, `#930` 5/+727, `#1589` 3/+939/30, `#1670` 4/+989/122) khớp; mẫu `MOI` khớp nguyên văn `ops/canh_do_lien_tiep_test.py` (`2/2` xanh, `13/13` đỏ, đột biến `^…$` lọt `[0, 1, 2]`); 4 ca `_doc_mien_cong` khớp; cả 7 chuỗi thông điệp `cmd_kiem_dong_wp`/`_d5_don_rac` và 5 tên của `ci_dang_ky_test.py` (`bo_qua_dot_bien_1460`, `KHONG_KHE_1460`…) có mặt đúng nguyên văn; `N1–N31` đủ và **161** tên đột biến duy nhất ở N1–N25, N27 (0 trùng); 17 mã `ma_ly_do` chủ động khớp 1–1 §2 ↔ §2.1 |
| `passed` | Kiểm `continuation_base` & `diff M0..H0` | `0` | `is-ancestor H0 M0` `rc=1`, `is-ancestor H0 S` `rc=1`, `merge-base(H0, S)=bbe8290`, `diff --name-only M0 H0` = 17 tệp đều trong `ops/` (khớp đúng cảnh báo §1 & §8 của đặc tả) |
| `passed` | Kiểm số học `nang_tran` (`ADR-0053`) | `0` | Dự toán tệp 1–3: `390+790+1=1.181` đến `430+890+1=1.321`; `tran_moi`: `1.450 + 460 = 1.910` (dư `129` dòng = `9,77%` cho tệp 1–3; tệp 4 hiện **456** dòng / trần `460`); đủ 4 trường `ADR-0053`, đánh dấu rõ `# CHƯA DUYỆT`, không mang sang trần `1.650` của `#1864` |
| `failed` | Kiểm logic `Q4.4` (M8) với `packet: ""` và `packet: "   "` | `0` (probe đọc logic) | Mâu thuẫn giữa hai câu liền kề trong `Q4.4` (`lines 178–180`): câu trước bắt `packet` là chuỗi khác `lease.packet_id` ⇒ bỏ với `canh_bao` trước câu sau quy định `packet` không phải chuỗi khác rỗng ⇒ `Hỏng` (`khoi_hong`) |
| `skipped` | — | — | `0` |
| `not_run` | `ops/kiem_dong_wp_gate_test.py` (N1–N27), N28–N30; chạy trọn `ci_dang_ky_test.py` trên nền | — | Tệp mã/test chưa tồn tại ở lượt review đặc tả; T1 nền ghi `KHONG_DO_DUOC` trong §1 |
| `KHONG_DO_DUOC` | Mọi dữ kiện cần mạng GitHub: `git ls-remote origin` (`HTTP 403` do policy sandbox); nội dung Issue `#1878`, `#1879` và các comment trên `#1864` (`8024265232` mục sổ tách, `8020087743` G2, `8020088319` G4, `8020115394` G5); log CI `gate-registry` job `159185326973` / run `51508557035`; 886 comment REST 17–24/12, 29 khối M8, 37 khối `don_rac.v1`, khối hỏng `7867554039` (`#1790`), 8 comment `mien_cong:`, 15 Issue chạy cổng trên S; lease của `#1779 #1780 #1788 #1800 #1807` (không nằm trên `S:ops/leases`); `ai-dang-giu` sống; T1/T2 trên Windows và `KHONG_KHE_1460` của ASUS; `serving_model`/`serving_effort` | — | Sandbox không gọi được GitHub và không truy cập máy ASUS (`5/9` lease mẫu `#1758 #1769 #1790 #1806 #1852` đọc được trong ODB cục bộ đều khớp `spec_hash` và `0` dòng `dieu_kien_merge:`) |

---

### 1. Kiểm riêng bốn câu hỏi bắt buộc của lượt review

1. **Biểu hiện còn mở của `F03`, `F06` và ghi chú P3 của `F01`, `F05`, `F08` ở [VERDICT.md lượt 3](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/ops/reviews/kiem-dong-wp-gate-spec-review-3-antigravity/VERDICT.md) thuộc phạm vi A1:**
   - **`F03` (`trich-m8-don-rac-va-mien-cong-khong-kha-thi`):**
     - Lý do `K7` chứa `M` che `D5` → **ĐÃ VÁ** (`Q4.6` lấy đúng từ ngay sau `mien_cong:`; `N17(b)`, `Q4_mien_khop_chuoi_con_ly_do`).
     - Thiếu guard `merge_commit` 40-hex → **ĐÃ VÁ** (`Q4.6`; `N17(f)`, `Q4_mien_bo_kiem_hex`).
     - Rào thiếu luật backtick info string, `\v`/`\f`/U+0085/U+2028, nhãn `yml`/hoa-thường/từ sau → **ĐÃ VÁ** (`Q4.2`, `Q4.4`, `Q4.6`; `N12`, `N13`, `N17(h),(k)`).
     - Mốc so `don_rac.v1` `khoi_hong` với 2 đợt → **ĐÃ VÁ** (`Q4.5` đợt của `B` + `C[d]`; `N16(a)–(e)`).
     - Chặn `NaN`/`Infinity`/khoá trùng → **ĐÃ VÁ** (`Q1.3`, `Q4.5`; `N16(f),(g)`).
     - Giới hạn `_doc_mien_cong` khi 1 comment có cả dòng thật lẫn mẫu sai trong rào → **ĐÃ GHI** ở §11 dòng 403–405.
     - **Lỗi mới/sót tự quét thấy trong `Q4.4`:** **`packet: ""` và `"   "` bị câu trước ("chuỗi khác `lease.packet_id`") nuốt thành bỏ qua + `canh_bao` thay vì `khoi_hong`** (chi tiết mục 2 — **P2**).
   - **`F06` (`tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6`):**
     - `N11` thiếu `don_rac.v1` `khoi_hong` → **ĐÃ VÁ** (`N16`, 11 đột biến).
     - `N13` thiếu kiểm trường comment → **ĐÃ VÁ** (`N19`, 7 đột biến).
     - `N15` thiếu 2 dòng dương `ĐÓNG ĐƯỢC WP` → **ĐÃ VÁ** (`N22`, `Q5_nhan_hai_dong_duong`).
     - `N12` `K7` lý do chứa `M` & `N5` `R` vắng `master` → **ĐÃ VÁ** (`N17(b)` & `N7` `QR_bo_kiem_master`).
     - `#1547` & dòng "thời gian quét Windows đo ở N21" → **ĐÃ CHUYỂN A2** (§4).
     - Bổ sung kiểm `BO_QUA` theo `CI_DANG_KY_SU_KIEN`/`CI_DANG_KY_GOC` ở §6.2 khớp [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/.claude/dev/ci_dang_ky_test.py#L1960) và `KHONG_KHE_1460` (`line 1915`).
   - **Ghi chú P3 của `F01`:** `check-ref-format` (`Q2.3`, `N5`), `spec_sha256_required` (`Q2.3`/`Q2.4`, `N5`/`N6`), `_adr0063_landed` và grammar định danh (`Q2.6`, loại trừ có lý do), `spec_hash` thường `[0-9a-f]{64}` và `spec_path` cấm `""`/`.`/`//`/khoảng trắng (`Q2.1`, `N4`), `head_da_review` chỉ thử khi 40-hex (`Q2.4`, `N6`) → **đủ hết**.
   - **Ghi chú P3 của `F05`:** nhắc chép `nang_tran` vào lease (`§0`, `N31`), `--effort high` cho G4 (`§0`), nới biên dự toán tệp 1–3 lên `1.450` (dư `129` dòng ≈ `9,8%`) → **đủ hết** (lưu ý mới P3 về biên `4` dòng của tệp 4 và dòng `luat_dung` `continuation_base` ở mục 2).
   - **Ghi chú P3 của `F08`:** `--repo` (`Q1.1`, `N20`), `<dir>` rỗng Windows (`Q1.6`, `N21`), stdout `--lay` rỗng (`Q1.6`, `N21`), `user` vắng vs `user: null` (`Q1.5`, `N19`), tên tệp `comments_p[0-9]{3}\.json` (`Q1.2`, `N18`), `NaN`/trùng khoá readback (`Q1.3`, `N18`), nhóm tiến trình + ghi tệp thay ống trước khi xoá tạm (`Q5.1`/`Q5.2`, `N24`) → **đủ hết** (vài ghi chú P3 nhỏ mới ở mục 2).

2. **Phần chuyển sang A2 (`#1879`) ở `§4 ngoai_pham_vi`:**
   - Đã ghi đủ 5 hạng mục từ verdict lượt 3 (`#1547`, YAML anchor/alias ở 88 blob toàn kho, `R` rỗng `master` ở tập ref quét lease, `ma_ly_do` vai khác ở `#1446`, thời gian quét toàn kho trên Windows) kèm slug gốc, cộng phần lát B (`an-ninh-workflow-va-vong-lap-dong-mo`), không sửa `packet_loop.py`/`lease_publish.py`, và không chữa `#1840`/`#1837`.
   - Ghi chú P3: nên nêu đích danh luôn `#1578` (`478c6b2c`, vẫn bị `packet_loop._yaml_cay` trả `RC_ARG=2` kể cả sau khi A2 nới anchor khi quét) và `#1695` (từng nằm trong `N20` r3) để chuỗi bàn giao sang `#1879` không rơi dữ kiện.

3. **`hinh_dang_ke_thua` (`§10`) theo `ADR-0069` Q3:**
   - **ĐÚNG** đối chiếu trực tiếp `dac_ta-{1,2,3}.json`: năm lớp ở `#1864` có `≥ 2` lần thuộc phạm vi A1 (`trich-m8-…` 3, `tieu-chi-…` 3, `sai-luat-…` 2, `write-set-…` 2, `so-do-nen-…` 2) đều ghi đúng `2` trong bảng; `hop-dong-cli-…` (1 lần) ghi đúng chưa tới ngưỡng, giữ slug; `tim-lease-va-ref-mu-sau-don-rac-d4` (3 lần) được liệt kê ngay dưới bảng với ghi chú chuyển sang A2 nhưng **vẫn tính từ `2` nếu xuất hiện ở A1**. Số học `ADR-0069` Q4 khớp (lần 1 ở A1 = 3 cần sổ `xet_lai_cach_lam`, lần 2 = 4 cần sổ mới, lần 3 = 5 dừng cứng).
   - `ADR-0069` Q3 cho phép tách thành `packet_id` mới (`kiem-dong-wp-gate-a1`, `revision: 1`, Issue `#1878`, trần Q2 mới); mục sổ tách `8024265232`: `KHONG_DO_DUOC` nội dung trong sandbox.

4. **Trần `ADR-0053` & `continuation_base`:**
   - Khối `nang_tran` (`§7`) có đủ 4 trường bắt buộc, ghi rõ `# CHƯA DUYỆT` và **không** mang sang trần `1.650` (`8020115394`) của `#1864`; nói đúng rằng `ADR-0069` Q3 không bỏ `nang_tran` cho trục kích thước; nhắc chép khối vào lease (`§0`, `N31`). Không cấp lease trước khi chủ kho duyệt băm kèm đúng khối này (E2).
   - `continuation_base` (`894c130f…`) **chưa là tổ tiên của `master`** (`rc=1` với cả `M0` lẫn `S`), và đặc tả đã chặn đúng việc cấp lease (`§1`, `§0`, `§8`) cho tới khi phép đo *tổ tiên* trả `rc=0`.

---

### 2. Finding chi tiết (quét cả lớp; 0 P0 · 0 P1 · 1 P2 · các ghi chú P3)

#### F03 — `trich-m8-don-rac-va-mien-cong-khong-kha-thi` — **P2** *(tái xuất hiện trên lớp kế thừa: `2` ở `#1864` → lần **`3/5`** ở A1; cần mục sổ `xet_lai_cach_lam` neo `loai=dac_ta luot=1` theo `ADR-0069` Q4 mục 2)*

- **Vị trí:** [kiem-dong-wp-gate-a1-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/ops/specs/kiem-dong-wp-gate-a1-r1.md#L178-L180) (`Q4.4`) và [L290](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/ops/specs/kiem-dong-wp-gate-a1-r1.md#L290) (`N14`).
- **Quét cả lớp:** Đã rà soát toàn bộ `Q4.1–Q4.6`, `Q1.3` và `QL.3` về xử lý chuỗi rỗng/chỉ-khoảng-trắng, thứ tự rẽ nhánh, `packet`, `dot`, `merge_commit`: `Q4.5` (`don_rac.v1`) **không** mắc lỗi này (bước 2 chỉ bỏ khi `type(packet) is int and packet != N`, nên `packet: ""` rơi đúng vào bước 4 `hỏng`); `QL.3` không có nhánh skip; `Q4.6` có xử lý `merge_commit` sai dạng; **duy nhất `Q4.4` bị mâu thuẫn thứ tự nhánh**.
- **Nguyên nhân & tác động:** Hai câu liền kề trong `Q4.4` viết:
  > *"Đọc được và `packet` là chuỗi khác `lease.packet_id` ⇒ bỏ, ghi `canh_bao`. Hỏng khi không đọc được, `packet` không phải chuỗi khác rỗng, hay thiếu khoá `merge_commit`."*
  - Vì `lease.packet_id` là chuỗi khác rỗng (`QL.3`), cả `packet: ""` lẫn `packet: "   "` đều là `str` khác `lease.packet_id`. Cài đúng thứ tự văn bản thì câu trước **nuốt** hai giá trị này thành bỏ qua + `canh_bao` (kể cả khi khối ấy đồng thời thiếu `merge_commit`), làm vế *"khác rỗng"* trong định nghĩa *Hỏng* thành chữ chết.
  - Trên Issue có hai bản M8 (đo ở §1: 6/23 Issue), một bản M8 mới hơn bị lỗi chính tả `packet: ""` hoặc `"   "` sẽ bị bỏ qua im lặng (chỉ `canh_bao`) và **lùi về bản M8 cũ hơn** thay vì trả `khoi_hong` (fail-closed).
- **Gợi ý vá (4 phần theo `PROTOCOL §7`):**
  1. *Vá ở đâu:* `Q4.4` (`lines 178–180`) và `N14` (`line 290`) của [kiem-dong-wp-gate-a1-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-spec-1/w/ops/specs/kiem-dong-wp-gate-a1-r1.md).
  2. *Vá thế nào:* Đổi thứ tự xét trong `Q4.4` thành: (1) không đọc được ⇒ **hỏng**; (2) `packet` không phải `str` hoặc `not packet.strip()` ⇒ **hỏng**; (3) `packet != lease.packet_id` ⇒ bỏ, ghi `canh_bao`; (4) thiếu khoá `merge_commit` ⇒ **hỏng**; (5) còn lại ⇒ hợp lệ.
  3. *Ca test khoá nó + đột biến phải chết:* Thêm `packet: ""` và `packet: "   "` (kể cả khi thiếu `merge_commit`) vào `N14` (`rkdw_m8_hong`), kỳ vọng `khoi_hong` khi mới hơn M8 hợp lệ. Đột biến phải chết: `Q4_packet_rong_bo_qua` (đưa nhánh `packet != lease.packet_id` lên trước kiểm `packet.strip()`).
  4. *Bản vá này có thể đẻ ra gì:* Một khối YAML trích dẫn M8 giả có `packet: ""` cùng `lease_cuoi:` ở cột 0 sẽ làm `khoi_hong` thay vì bỏ qua — đúng tinh thần fail-closed (nếu `packet` là mã packet khác thật như `"wp1234"` thì vẫn qua bước (2) và được bỏ qua ở bước (3)).

#### Ghi chú **P3** (không chặn, nên dọn cùng lượt sửa `F03` — lưu ý `tệp 4` hiện `456/460` dòng nên cần cập nhật `tran_moi` của tệp 4 nếu thêm ≥ 5 dòng)

- `F03` (`Q4.6`, lines 191–195): Làm rõ dòng `"mien_cong:"` không có từ nào sau dấu hai chấm (rỗng/`split() == []`) đi vào nhánh `canh_bao` (tránh `IndexError`); ghi nhận biên hẹp `<!-- x --> mien_cong: <M> D5 — ok` (Q4.2 che HTML thành khoảng trắng nên `Q4.6` chọn comment, nhưng `_dong_chu_kho` bỏ qua ⇒ vẫn fail-closed `DO`, chỉ lệch `mien_url`).
- `F05` (`§7`, `§8`, `§4`, `§10`):
  - `§8` (lines 373–374) viết *"`continuation_base` chưa là tổ tiên của `master` thì phiên điều phối tự xử, không hỏi: land nhánh đang giữ H0 (17 tệp, chỉ trong `ops/`)"*: vì 17 tệp gồm `ops/agy/` và `ops/specs/` (không thuộc làn lưu trữ M8) và `tu_merge` chưa có cổng (`0` dòng ở §1), ghi rõ phải đi qua quy trình merge hiện hành (cần E2 M7 nếu chưa có `tu_merge`) để tránh hiểu nhầm được tự merge không hỏi.
  - `§7`: `tệp 4 ≤ 460` chỉ còn dư 4 dòng so với 456 dòng hiện tại — nhớ nâng nếu r2 thêm ≥ 5 dòng (khối chưa duyệt nên sửa sạch).
  - `§4`: bổ sung nêu tên `#1578` (`478c6b2c`, vẫn dính `RC_ARG=2` tại `packet_loop._yaml_cay` dù A2 cho qua anchor) và `#1695` từ `N20` r3.
  - `§10`: đưa `tim-lease-va-ref-mu-sau-don-rac-d4` thành một hàng riêng trong bảng (ghi rõ *"chuyển A2; nếu gặp ở A1 vẫn tính 2"*) cho dễ quét bằng mắt/máy.
- `F06` (`N18`, `N19`, `N21`, `N31`): Bổ sung vế `html_url` thiếu/sai kiểu & `issue.json` không phải object ở `N18`; `id: 0` ở `N19`; `<dir>` là symlink ở `N21` (nêu mock nếu Windows thiếu quyền tạo symlink); và vế đỏ *"sửa/bỏ khối `nang_tran` trong lease"* ở cột cuối của `N31`.
- `F08` (`Q1.6`, `QR.1`, `QL.3`, `QL.4`, `Q5.1`, `Q5.3`): Chốt rõ khi `--lay` gặp `issue.json` có `pull_request` thì trả rc 10 (không ghi `<dir>`) hay vẫn ghi `<dir>` để chế độ quyết định phát `la_pr`; ở `QR.1` tách `rc != 0` (`git_loi`) với `rc == 0` và stdout ≠ `false` (`kho_nong`); ở `QL.3` làm rõ `lease_id`/`packet_id` chỉ chứa khoảng trắng (`strip()`); ở `QL.4` ghi rõ giá trị truyền `nha_lease` khi đợt 2 thiếu khoá/không phải 40-hex; ở `Q5.1` viết rõ `--lease <tệp chứa byte gốc của lease>`; ở `Q5.3` làm rõ so `X` sau khi bỏ tiền tố `"  THIẾU  "` (và `thieu` có giữ hay bỏ tiền tố này).

---

### 3. Bảng lớp (`ADR-0068` Q1 / `PROTOCOL §8.3`)

- **Tổng số lớp mở ở A1:** **1 lớp** (**0 P0 · 0 P1 · 1 P2 · 0 P3**; kèm các ghi chú P3 rời không mở lại lớp chặn).
- **Tổng số biểu hiện mở:** **1 biểu hiện** (mâu thuẫn thứ tự `packet: ""` / `"   "` trong `Q4.4` + thiếu vế ở `N14`).

| `class_slug` | `finding_ids` / biểu hiện | mức cao nhất còn mở | lượt / SHA | lần xuất hiện (`ADR-0069`) | trạng thái | hướng vá chung | phép kiểm đóng lớp |
|---|---|---|---:|---:|---|---|---|
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | `F03` (1 biểu hiện mở: `Q4.4` `packet: ""`/`"   "` bị câu trước bỏ qua kèm `canh_bao` thay vì `khoi_hong` + `N14` thiếu vế; kèm 1 ghi chú P3 ở `Q4.6`) | **P2** | `dac_ta-1` @ `214813ac` | **3/5** *(kế thừa `2` từ `#1864` + 1 ở A1; cần sổ `xet_lai_cach_lam`)* | `mo` | Đưa kiểm `packet` là `str` khác rỗng (`strip()`) lên trước nhánh `packet != lease.packet_id` trong `Q4.4` | `N14` có ca `packet: ""` và `"   "` (kể cả thiếu `merge_commit`) + đột biến `Q4_packet_rong_bo_qua` |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | *(0 finding chặn; ghi chú P3 nhỏ ở `N18`/`N19`/`N21`/`N31`)* | `null` | `dac_ta-1` @ `214813ac` | `2` *(kế thừa từ `#1864`, không tăng ở lượt này)* | `dong` | Mọi mục mở `F06` ở lượt 3 thuộc A1 đã có ca + đột biến (`161` tên duy nhất) | `N1–N31`, `N26` kiểm đủ 161 tên |
| `sai-luat-hieu-luc-adr0062` | *(0 finding chặn; toàn bộ P3 lượt 3 đã vá)* | `null` | `dac_ta-1` @ `214813ac` | `2` *(kế thừa từ `#1864`, không tăng)* | `dong` | `Q2.1–Q2.6` đủ `check-ref-format`, `spec_sha256_required`, `head_da_review` 40-hex, loại trừ K1 có lý do | `N1–N6` (23 đột biến) |
| `write-set-tran-adr0053-va-tham-quyen-e5` | *(0 finding chặn; ghi chú P3 `§8`/`§7`/`§4`/`§10`)* | `null` | `dac_ta-1` @ `214813ac` | `2` *(kế thừa từ `#1864`, không tăng)* | `dong` | `nang_tran` đủ 4 trường + `# CHƯA DUYỆT`, không mang `1.650`, 4↔4, `--effort high`, chép vào lease | `N31` + đo numstat + duyệt E2 chủ kho |
| `so-do-nen-troi-va-sai-so-l1-l5` | *(0 finding chặn)* | `null` | `dac_ta-1` @ `214813ac` | `2` *(kế thừa từ `#1864`, không tăng)* | `dong` | Toàn bộ số đo §1 kiểm được cục bộ đều khớp 100% đúng OID (`M0`, `H0`, `S`) | Tái chạy lệnh §1 khớp nguyên văn |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | *(0 finding chặn; ghi chú P3 `Q1.6`/`QR.1`/`QL.3`/`QL.4`/`Q5.1`/`Q5.3`)* | `null` | `dac_ta-1` @ `214813ac` | `0` *(<2 ở `#1864`, giữ slug)* | `dong` | Toàn bộ P3 lượt 3 đã vá; 17 mã `ma_ly_do` khớp 1–1 | `N7–N10`, `N18–N25` |
| `tim-lease-va-ref-mu-sau-don-rac-d4` | *(đã chuyển sang A2 `#1879`; 0 biểu hiện mở trong A1)* | `null` | `dac_ta-1` @ `214813ac` | `2` *(kế thừa nếu gặp ở A1; đang ở A2)* | `dong` *(chuyển A2)* | `QR` + `QL` chốt mốc `master`, `mode`, `lease_id`, `1852.0`/`1_852`; phần quét/đồng hạng sang A2 | `§4 ngoai_pham_vi`, `N7–N9` |

*(Ghi chú: `an-ninh-workflow-va-vong-lap-dong-mo` ở `#1864` mới 1 lần, đã chuyển sang lát B — ghi nhận ở `§4`.)*

---

### 4. Phần chưa đo được (`KHONG_DO_DUOC`)

- `git ls-remote origin` (`HTTP 403` do sandbox không cho truy cập GitHub).
- Nội dung Issue `#1878`, `#1879` và các comment trên `#1864`: `8024265232` (mục sổ tách *"Split A1 and A2"*), `8020087743` (G2), `8020088319` (G4), `8020115394` (G5 không mang sang).
- Log CI `gate-registry` (job `159185326973`, run `51508557035` trên `S`), toàn bộ số liệu REST `issues/comments` 17–24/12, khối hỏng `7867554039` (`#1790`), 8 comment `mien_cong:`, 15 Issue chạy cổng trên `S`, và lease của `#1779 #1780 #1788 #1800 #1807` (không nằm trên `S:ops/leases`).
- `ai-dang-giu` sống trên remote, kết quả trọn `ci_dang_ky_test.py` trên nền `H0`, thời gian T1/T2 và `KHONG_KHE_1460` trên máy Windows ASUS, model G4 trên đường subscription.
- `serving_model` / `serving_effort` (`ADR-0065`).

---

Bản đặc tả A1 r1 chất lượng rất tốt — đã vá trọn các biểu hiện `F03`/`F06` và ghi chú P3 `F01`/`F05`/`F08` từ lượt 3, ghi nhận trung thực `nang_tran` chưa duyệt và `continuation_base` chưa là tổ tiên `master`, khớp `ADR-0069` Q3 — nhưng còn **1 finding P2** (`F03`, mâu thuẫn thứ tự nhánh `packet: ""`/`"   "` trong `Q4.4` + thiếu vế ở `N14`). Vì điều kiện approve đòi 0 P0, P1, P2 mở:

VERDICT: REQUEST_CHANGES
