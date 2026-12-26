Đang chờ phép đo cục bộ danh sách ref/blob lease (read-only) hoàn tất để đối chiếu F06 trước khi xuất verdict lượt 2.
# VERDICT — #1985 · REVIEW ĐẶC TẢ r1 · lượt 2

**Đề nghị sửa đặc tả trước khi đóng băng.** Lượt 2 đã vá đúng phần lớn lỗi nặng của lượt 1 (không còn P0 hay P1), nhưng còn **4 P2 và 3 P3 mở** thuộc 5 lớp nguyên nhân (`|F|/|U| = 0/5` lớp đóng hẳn). Chưa đạt ngưỡng approval của ADR-0060 M1 (`0` P0/P1/P2 mở).

## 1. Định danh và phạm vi

| Trường | Giá trị tự đo |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `e8ce1a747098e16bcb255c7dc319420faa3c58c3` |
| Tree | `86af8978e068962a4cd1f2e20d6e6901c033719d` |
| Cha trực tiếp (lượt 1) | `77f762cf368c160c6a97263ad1357a79e1dd4f27` |
| Commit hồ sơ lượt 1 (không review) | `4e977e88a78a338936ea524dad5123645e3fa9d0` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Đối tượng | [kiem-dong-wp-spec-ref-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/ops/specs/kiem-dong-wp-spec-ref-r1.md), r1, `nhap`, chưa có mã triển khai |
| `spec_sha256` / kích thước / EOL | `0f0ccfffa69b0240390a134858134d82f1e1390add677ef8fc336abb179a0a9f` / `10540` byte / LF thuần |
| Diff `77f762c..e8ce1a7` | `53	21	ops/specs/kiem-dong-wp-spec-ref-r1.md` |
| Diff `208b803..e8ce1a7` | `117	0	ops/specs/kiem-dong-wp-spec-ref-r1.md` |
| Provider / surface / transport | `google_antigravity` / `antigravity_cli` / `machine/local` |
| Model / họ model | Gemini Helium (XHigh) / họ `gemini` |
| Môi trường | Windows, `pwsh`, Python/Git sandbox read-only (không sửa tệp nào trong repo) |

`git status --porcelain=v1 --untracked-files=all --ignored=matching` sạch trước và sau; `git diff --check 208b803 e8ce1a7` rc 0, không lỗi khoảng trắng.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC (lượt 1: `77f762c`, Codex)

| ID lượt 1 | class_slug | Mức lượt 1 | Trạng thái | Mức còn mở | Bằng chứng tự đo tại `e8ce1a7` |
|---|---|---|---|---|---|
| F01 | `spec-ref-source-semantics` | P1 | **VÁ HỜ** | **P2** | Q1.5 (dòng 53–56) đã chốt đủ: nguồn duy nhất là OID ghim, cấm fallback, `git cat-file -t <OID>` phải là `commit`, `git --literal-pathspecs ls-tree -z <OID> -- <spec_path>` đúng 1 mục `100644`/`100755` kiểu `blob`, lệch băm ⇒ `spec_hash_lech`. Tuy nhiên khác với Q1.3 (có nêu rõ `rc 1 ⇒ sai; rc khác ⇒ KHÔNG ĐO ĐƯỢC`), Q1.5 **chưa nêu** `rc != 0` của `git ls-tree` và đặc biệt `git cat-file blob` phải ⇒ `KHÔNG ĐO ĐƯỢC`. Trong [packet_loop.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/.claude/dev/packet_loop.py#L2614-L2624), `_git_do` trả `(rc, stdout)` chứ không ném ngoại lệ (khác `git()` mặc định `nhan=(0,)` ở [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/ops/kiem_dong_wp_gate.py#L136-L147)); nếu cài đặt quên kiểm `rc`, lỗi/timeout của `cat-file blob` sẽ băm `b""` và trả `spec_hash_lech` thay vì `KHÔNG ĐO ĐƯỢC`. (Ghi chú nhỏ: ngoặc ví dụ `(symlink 120000, thư mục, vắng)` chưa nhắc riêng gitlink `160000`, nhưng mệnh đề `100644` hoặc `100755` kiểu `blob` đã phủ.) |
| F02 | `spec-ref-source-semantics` | P2 | **ĐÃ VÁ THẬT** | — (xem F08 P3) | Q1 (dòng 42–58) đã đóng băng đúng thứ tự 1→2→3→4→5 sau nhánh vắng `spec_ref`, ghi rõ ngoại lệ legacy có chủ ý, đủ vị từ `_duong_sach` + `duong == duong.strip()`, kiểu chuỗi của `spec_ref`, và `spec_sha256_required` vắng đạt / `null` ⇒ `spec_hash_lech`. Đã đối chứng trực tiếp trên `KD.doc_dac_ta`: mọi nhánh thứ tự và kiểu khớp nhau. Một điểm lỏng chữ mới soi ở Q1.1 (`khớp` thay vì `fullmatch` + `type is str`) tách thành `F08` (P3). |
| F03 | `spec-ref-acceptance-coverage` | P2 | **VÁ HỜ** | **P2** | Đã thêm `N2b` (`refs/heads/a..b@<OID>` qua regex, `check-ref-format` rc 1), `N2c` (`spec_ref: null`), `N3` (HEAD khác OID), `N4a–N4c` (băm blob, `spec_sha256_required` lệch và `null`), `N5a–N5c` (OID vắng khi HEAD đúng, `tree`, symlink `120000`). Còn thiếu các ca giết đột biến cho: (i) **thứ tự** bước 1→2→3→4→5 (mọi ca chỉ hỏng một vế nên đảo thứ tự vẫn xanh); (ii) `strip()`, ký tự điều khiển `\x00–\x1f`/`\x7f–\x9f`, `""` (`a//b`), `"."`; (iii) `check-ref-format` rc khác `0`/`1` ⇒ `KHÔNG ĐO ĐƯỢC`; (iv) mode `100755` dương (bỏ `100755` vẫn xanh), thư mục `040000`/gitlink `160000`; (v) `ls-tree`/`cat-file blob` rc≠0 ⇒ `KHÔNG ĐO ĐƯỢC`; (vi) tên nhánh không tồn tại trên OID hợp lệ (chặn kiểm tra nhánh sống); (vii) **đồng thời** `D4 lease:` và `D4 spec_ref:` cùng hỏng (Q2 đòi độc lập "cả hai lỗi cùng in được", không ca nào bắt `elif`). Phần lỗi riêng mới ở `N5d` tách thành `F07` (P2). |
| F04 | `acceptance-observation` | P2 | **VÁ HỜ** | **P3** | Đã sửa phần chính: quy ước nền `_d1106_kho` + lease đủ trường (`spec_hash`, `spec_path`, `spec_ref`), gộp khoảng trắng liên tiếp (`THIẾU  D4`), đòi `rc` + kết luận cuối + đúng 1 dòng `D4 spec_ref:` + cấm chết trước D4; `N1`, `N3`, `N6`, `N7` không còn dùng N/N hay phụ thuộc `goi_cong`. Phần còn thiếu (P3): (i) dòng 82–84 chưa tách kênh **stdout** (`ĐÓNG ĐƯỢC WP …`) vs **stderr** (`THIẾU`/`MIỄN`/`CHƯA ĐÓNG ĐƯỢC WP …`); (ii) nhánh âm của `N6` (dòng 101) chỉ ghi `rc 12`, chưa chốt phải có `THIẾU D4 spec_ref:`/`spec_ref_sai` và không có `MIỄN D4`; (iii) `N7` (dòng 102) chưa khai `lease_oid` và `master` cho `doc_dac_ta(root, ls, lease_oid, h, master)`; (iv) `N8` (dòng 103) ghi `(mã, tên)` mơ hồ — JSON Ruff 0.17.x trả `code`, `filename`, `location`, `message` (không có trường `name`; nếu hiểu `tên` = tên tệp thì thêm `F841` ở `packet_loop.py` hay `F401` ở `packet_loop_test.py` không đổi tập `(code, filename)`). |
| F05 | `windows-m3-evidence` | P2 | **VÁ HỜ** | **P2** | `N9` (dòng 104) đã ràng buộc một lệnh trên một máy Windows thật chạy cả `continuation_base` lẫn ứng viên, giữ kết quả từng ID hai SHA, liệt kê riêng `BỎ QUA`/`not_run`, tập đỏ ứng viên ⊆ nền, ca đỏ trong write set ⇒ dừng chủ kho quyết. Tuy nhiên vẫn hở so với nguyên văn ADR-0060 M3(a)–(c): (i) thu hẹp cấm `BỎ QUA`/`not_run` về chỉ "các ca N1–N7" thay vì **mọi test bắt buộc** theo M3(a) (cần phân biệt ca bắt buộc với ca POSIX-only hợp lệ sẵn có trên Windows); (ii) không nêu tường minh "thiếu lượt, thiếu báo cáo, lỗi setup, ứng viên chạy 0 test ⇒ không xanh"; (iii) chưa ghi cách ngăn lấy dòng tóm tắt `N/N` của harness ([packet_loop_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/.claude/dev/packet_loop_test.py#L12726) vẫn tính `tong = len(ket) - len(bo_qua)`); (iv) chưa nhắc "cộng thêm vào Windows CI, không thay" (và giao bundle theo M4). |
| F06 | `baseline-population-evidence` | P3 | **VÁ HỜ** | **P3** | Mục 1 (dòng 33–38) đã tách hai snapshot, gọi đúng là **thống kê blob lịch sử**, và đặt số packet thực bị chặn = `KHÔNG ĐO ĐƯỢC`. Đo lại cục bộ trên clone hiện tại (1.639 ref, 1.558 blob lease phân biệt): bộ đọc regex dòng `^spec_ref:` cho `853` có ref / `425` sai regex / `100` issue (cao nhất `#1720`); bộ đọc `KD.doc_yaml` (bộ đọc thật của bộ thu) cho `ok=1468, bad=90, has_ref=878, bad_ref_regex=429, issues=102` (cao nhất `#1720`). Còn thiếu: (i) mục 1 chưa ghi rõ biểu thức regex/lệnh chính xác và số blob bỏ qua/không đọc được (`doc_yaml` ra `bad=90` và tìm thấy hơn 25 blob có `spec_ref`, 4 blob sai dạng so với regex); (ii) **Q4 dòng 64** vẫn viết trần `425 blob cũ không được sửa` mà không neo snapshot/bộ đọc. |

**Tín hiệu hội tụ lượt 1 → 2 (`ADR-0068` Q1.6, `PROTOCOL §12`):** `U = 5` lớp mở ở lượt 1, `F = 0` lớp được đóng hẳn ⇒ **`|F|/|U| = 0/5 (0%)`**. Đây là chuyển tiếp đầu tiên (chưa phải hai chuyển tiếp liên tiếp `<50%`). Cả 5 lớp hiện ở **lần xuất hiện 2/3** — chưa chạm mốc `xet_lai_cach_lam` (3 lượt), nhưng bất kỳ lớp nào còn lặp lại ở lượt 3 sẽ chạm checkpoint.

## 3. Bảng finding mới phát sinh ở lượt 2

Số dòng thuộc [kiem-dong-wp-spec-ref-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/ops/specs/kiem-dong-wp-spec-ref-r1.md) tại `e8ce1a7`.

| ID | class_slug | Mức | Chỗ | Bằng chứng tự đo | Đề xuất sửa |
|---|---|---|---|---|---|
| F07 | `spec-ref-acceptance-coverage` | **P2** | dòng 100 (`N5d`) | `N5d` ghi `spec_path bẩn (ops/../x.md, có \), và spec_hash không phải 64 hex \| rc 12, KHÔNG ĐO ĐƯỢC (hai ca)`. Hai lỗi: (1) liệt kê **3** đầu vào nhưng ghi `(hai ca)`; (2) đo trực tiếp `git --literal-pathspecs ls-tree -z <commit> -- ops/../x.md` và `a\b.md` trên Windows Git đều trả `rc=0 out=b''` ⇒ đột biến bỏ kiểm `_duong_sach` vẫn rơi xuống bước 5 không thấy blob và trả `rc 12, KHÔNG ĐO ĐƯỢC` (**đột biến SỐNG**). Ngược lại, đo trên cùng repo: `ops/../ops/specs/s.md`, `ops/specs/./s.md`, `ops/specs//s.md`, và trên Windows `ops\specs\s.md` đều trả `100644 blob ...` ⇒ đột biến bỏ kiểm bị GIẾT; với `' s.md'` và `'x\x7fy.md'`, `mktree -z` dựng được commit chứa đúng tên literal (đo OK) để giết đột biến bỏ `strip()`/control char mà không cần mã con. | Đổi `ops/../x.md` thành đường dẫn trỏ blob có thật (vd. `ops/../ops/specs/s.md`), dùng đường dẫn trỏ blob có thật cho `\` (`ops\specs\s.md` trên Windows; trên POSIX dựng entry literal bằng `mktree -z`), thêm ca cho `.`, `""`, `strip()`, ký tự điều khiển (`mktree -z`), và sửa nhãn số ca `(hai ca)` khớp số ca thật. |
| F08 | `spec-ref-source-semantics` | **P3** | dòng 46 (`Q1.1`) | Q1.1 viết `` `spec_hash` là chuỗi khớp `[0-9a-f]{64}` `` nhưng không ghi tường minh `type(v) is str` và `fullmatch` (trong khi `doc_dac_ta` gọi `_khop` dòng 69–70 dùng `type(v) is str and re.fullmatch(mau, v) is not None`, và chính Q1.3 dòng 49 đã ghi `fullmatch`). Nếu cài đặt dùng `re.match`, đầu vào 64 hex kèm `\n` hoặc ký tự thừa sẽ lọt qua bước 1 rồi thành `spec_hash_lech` ở bước 5 thay vì `KHÔNG ĐO ĐƯỢC`. | Ghi rõ `type(v) is str` và `fullmatch` `[0-9a-f]{64}` tại Q1.1 (và bổ sung ca ranh giới `spec_hash` 64 hex + `\n` / chữ hoa trên blob hợp lệ ở `N5d`). |

*(Tổng mở sau lượt 2: **0 P0, 0 P1, 4 P2** [`F01`, `F03`, `F05`, `F07`], **3 P3** [`F04`, `F06`, `F08`].)*

## 4. Trả lời trực tiếp 6 điểm kiểm

### 1. Đối chiếu Q1 với `doc_dac_ta`, `doc_blob`, `_duong_sach` tại `e8ce1a7`
- **Thứ tự:** ĐÚNG `doc_dac_ta` ([kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/ops/kiem_dong_wp_gate.py#L371-L395)): ngoại lệ vắng khoá `spec_ref` → bước 1 `spec_hash` → bước 2 `spec_path` → bước 3 `spec_ref` + `check-ref-format` → bước 4 `spec_sha256_required` → bước 5 `doc_blob` ([kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/ops/kiem_dong_wp_gate.py#L338-L347)) và so SHA-256.
- **Không có vế thừa.** Đã xác nhận `refs/heads/does-not-exist@<OID hợp lệ>` vẫn trả `OK` trên `KD.doc_dac_ta`.
- **Còn thiếu 2 chi tiết hợp đồng:** `rc != 0` của `ls-tree` / `cat-file blob` ⇒ `KHÔNG ĐO ĐƯỢC` (`F01`, P2) và `type(v) is str` + `fullmatch` ở bước 1 (`F08`, P3). Ngoài ra ngoặc ví dụ ở bước 5 chưa nhắc riêng gitlink `160000` (đã bị phủ bởi quy tắc `100644`/`100755` `blob`).
- Đã kiểm chứng trực tiếp bằng `KD.doc_dac_ta` trên kho tạm: `valid_100644` OK, `valid_100755` OK, `tag_oid`/`tree_oid`/`blob_oid`/`dir_mode_040000`/`symlink_120000`/`absent_path` ⇒ `KHONG_DO_DUOC`, `dotdot_path`/`trailing_slash_path`/`backslash_path_in_tree`/`space_path_in_tree`/`ctl_path_in_tree`/`spec_path_unicode_ws_strip` ⇒ `KHONG_DO_DUOC`, `order_hash_bad_and_ref_bad` ⇒ `KHONG_DO_DUOC`, `order_path_bad_and_ref_bad` ⇒ `KHONG_DO_DUOC`, `order_ref_bad_and_req_bad` ⇒ `DO/spec_ref_sai`, `order_req_bad_and_oid_missing` ⇒ `DO/spec_hash_lech`, `order_cat_file_vs_req` ⇒ `DO/spec_hash_lech`, `spec_ref_null`/`check-ref-format` fail/`trailing_nl`/`unicode_ws` ⇒ `DO/spec_ref_sai`, `spec_req_null` ⇒ `DO/spec_hash_lech`, `spec_req_absent` ⇒ OK.
- Lưu ý đối chứng thực tế: blob lease `#1554` (`2378c1aedc14d83732b4f0bf93712fe7b63152b5`) có mặt trong kho đúng giá trị `spec_ref: 'ops/wp1554-spec @ 3c6b4b7d7cebb25998d7fcd8f6b70e6c4ce6f4b2, blob 841b7a7a248ac6ec31d06d9f81a4a66d8c3022a3'`.

### 2. Bảng nghiệm thu mục 5 (`N1–N9`) và tính độc lập của `N7`
- **Từng ca một vế hỏng:** Đạt ở `N1`, `N2a–N2c`, `N3`, `N4a–N4c`, `N5a–N5c`, `N6`. Vỡ ở `N5d` (`F07`) và chưa phủ hết nhánh Q1/Q2 (`F03`).
- **`N7` có gọi độc lập hai bên không?** **Có.** Thiết kế gọi trực tiếp `doc_dac_ta` và `_kiem_spec_ref` trên cùng `root` và từng lease `N1–N5` (tách khỏi `goi_cong`). Điểm thiếu nhỏ: chưa ghi `lease_oid` và `master` cho chữ ký 5 tham số `doc_dac_ta(root, ls, lease_oid, h, master)` (`F04`, P3) — không ảnh hưởng hàng có `spec_ref` hay hàng `N1` (vì `N1` trượt sớm ở `spec_hash`), nhưng nên ghi rõ tránh mơ hồ nếu bổ sung hàng legacy có `spec_hash`/`spec_path`.
- **Ca có thể xanh/đỏ vì lý do khác:**
  - `N5d` (`ops/../x.md`, `a\b.md`): xanh giả khi đột biến bỏ `_duong_sach` (đã đo ở `F07`).
  - `N6` nhánh âm: chỉ ghi `rc 12`, có thể đỏ vì lý do khác nếu không đòi `THIẾU D4 spec_ref:`/`spec_ref_sai` và vắng `MIỄN D4` (`F04`).
  - `N8`: `(mã, tên)` mơ hồ với đầu ra JSON Ruff (`F04`).
  - `N1–N6`: quy ước dòng 82–85 đã chặn chết trước D4 và đòi đúng 1 dòng `D4 spec_ref:`, nhưng chưa ghi kênh stdout/stderr (`F04`).

### 3. Q2 đặt vào D4, fixture hiện có, `mien_cong` D4 và chuỗi `D1 → D4`
- Đã quét toàn bộ [packet_loop_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/.claude/dev/packet_loop_test.py) tại `e8ce1a7`: **0** fixture `kiem-dong-wp` mang `spec_ref` (`_d1106_kho` dòng 9466–9495, `cong_c_d4_khong_nhay` dòng 9589, `_mdw_ca` dòng 21195–21218). Các điểm móc dòng `c1106_d4_bo_han` (`:9637`), `def cmd_kiem_dong_wp` (`:9997`, `:21263`) không vỡ nếu không đổi dòng tiêu đề hàm và dòng `het = datetime.strptime`.
- Probe trực tiếp `PL._ap_mien` tại `e8ce1a7`:
  - `D4 lease:` và `D4 spec_ref:` cùng hỏng, không miễn ⇒ giữ cả hai dòng (dòng kết luận cuối in `D4; D4`, `KD.ket_luan` vẫn xử lý thành `Do("cong_do")`).
  - `D4 lease:` và `D4 spec_ref:` cùng hỏng, miễn `D4` ⇒ in cả hai dòng `MIỄN`, `dung = ['D4']` duy nhất, không `MIỄN-THỪA`.
  - Chỉ `D4 spec_ref:` hỏng, miễn `D4` ⇒ in 1 dòng `MIỄN`, `dung = ['D4']`.
  - `D1` hỏng, miễn chỉ `D1` ⇒ vẫn còn `D4: không chạy vì D1 không đạt` (giữ nguyên chuỗi `D1 → D4`).
- Hồi quy thực thi chưa chạy được vì chưa có mã (`not_run`).

### 4. Trần 450 dòng thêm (ADR-0053), `review_class` và `write_set`
- **Hợp ADR-0053.** Dòng 2 `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` xuất hiện đúng 1 lần; clone `is-shallow-repository = false` (1.377 commit first-parent trên `origin/master`); đủ cả 3 phép đo: `at_oid_rc=0`, `at_parent_rc=128`, `in_fp_origin_master=True`. (Tương tự cũng đã xác minh ADR-0055 `d2e3052` và ADR-0060 `36d7c5d` đều 1 dòng, qua cả 3 phép đo.)
- `write_set` 2 tệp (`≤ 6`), trần `≤ 450` dòng thêm (`≤ 450`) ⇒ không cần `nang_tran`. Số dòng thực của bản vá chưa đo (`not_run`).
- `review_class: sensitive` **ĐÚNG** — đo trực tiếp `LP._tinh_lop_tu_write_set` ([lease_publish.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/ops/lease_publish.py#L427)) cho từng tệp và cả tập đều trả `sensitive`.
- `write_set` 2 tệp **ĐỦ** — `N7` nạp/gọi trực tiếp `ops/kiem_dong_wp_gate.py` không sửa; `Q3` giữ nguyên bộ thu và workflow. (`full_mutant_audit` theo M9 bắt buộc trước merge vì chạm `.claude/dev/**`.)

### 5. `N9` vs ADR-0060 M3(a)–(c) và phân loại Windows theo đúng thứ tự M3
- **`N9` chưa buộc đủ tường minh M3(a)–(c)** — chi tiết ở `F05` (`VÁ HỜ`, P2).
- **Phân loại Windows theo đúng thứ tự ADR-0060 M3:**
  1. Bước 1 (làn lưu trữ M8): **không khớp** (packet là mã/test `.claude/dev/**`, đặc tả `ops/specs/**`).
  2. Bước 2 (`required`): **KHỚP — dừng tại đây.** Đặc tả khai `windows: required` (dòng 13) và diff triển khai dự kiến chạm `.claude/dev/**`. Đo trực tiếp `PL._phan_loai_windows` ([packet_loop.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/.claude/dev/packet_loop.py#L3466)) trên cả `208b803..e8ce1a7` (chỉ có `.md`) lẫn diff giả lập chạm `.claude/dev/packet_loop.py` với đặc tả rỗng đều trả `required`.
  3. Không xét bước 3 (miễn tài liệu) hay bước 4 (`unknown`).
  **Chốt: Windows = `required`.**

### 6. H1
- **ĐẠT.** Dòng 17 đúng mẫu `# <packet_id> r<N> — <tên>`: ``# kiem-dong-wp-spec-ref r1 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP``, `packet_id: kiem-dong-wp-spec-ref`, `revision: 1`, LF thuần. Gọi trực tiếp `PL._spec_merge` trên `e8ce1a7` trả `bytes match: True` (10.540 byte).

## 5. Bảng lớp — ADR-0068 Q1, PROTOCOL §8.3

Nguồn lượt 1: `77f762cf368c160c6a97263ad1357a79e1dd4f27` (`ops/reviews/kiem-dong-wp-spec-ref-spec-review-1-codex/VERDICT.md`). Nguồn lượt 2: `e8ce1a747098e16bcb255c7dc319420faa3c58c3`.

| class_slug | Finding IDs | Lượt xuất hiện | Trạng thái | Mức cao nhất mở | Phạm vi quét, cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `spec-ref-source-semantics` | F01 (`VÁ HỜ`), F02 (`ĐÃ VÁ THẬT`), F08 (mới) | 2/3 | Mở | **P2** | Đã đối chiếu toàn bộ Q1–Q4 với `doc_dac_ta`, `doc_blob`, `_duong_sach`, `_khop`, `_git_do` và `_spec_merge`. Vá chung: ghi nốt `rc != 0 ⇒ KHÔNG ĐO ĐƯỢC` cho `ls-tree` / `cat-file blob` và `type(v) is str` + `fullmatch` ở Q1.1. Đóng khi mọi nhánh của `doc_dac_ta`/`doc_blob` có quy tắc thất bại rõ ràng khớp hành vi `_git_do`. |
| `spec-ref-acceptance-coverage` | F03 (`VÁ HỜ`), F07 (mới) | 2/3 | Mở | **P2** | Đã quét toàn bộ N1–N7 và thử nghiệm thực tế `ls-tree`/`mktree`/`check-ref-format` trên Windows. Vá chung: thay các đường dẫn không tồn tại ở `N5d` bằng entry/blob có thật + sửa nhãn số ca, bổ sung ca kiểm thứ tự bước 1→5, `strip`/ký tự điều khiển/`""`/`.`, `check-ref-format` rc≠0/1, `100755`, `040000`/`160000`, `ls-tree`/`cat-file blob` rc≠0, nhánh không tồn tại, và `D4 lease:` + `D4 spec_ref:` cùng hỏng. Đóng khi bỏ từng chốt Q1/Q2 đều có ca đích đỏ. |
| `acceptance-observation` | F04 (`VÁ HỜ`) | 2/3 | Mở | **P3** | Đã quét quy ước dòng 81–85, N1–N8 và đầu ra JSON của Ruff. Vá chung: nêu rõ kênh stdout/stderr, chi tiết âm của `N6`, 5 tham số gọi `doc_dac_ta` ở `N7`, và khóa so sánh cụ thể cho `N8` thay `(mã, tên)`. Đóng khi mọi ca quan sát đủ để không đạt vì nguyên nhân khác. |
| `windows-m3-evidence` | F05 (`VÁ HỜ`) | 2/3 | Mở | **P2** | Đã đối chiếu `N9`, classifier Windows, M3(a)–(c) và harness `packet_loop_test.py:12726`. Vá chung: buộc đủ M3(a) cho mọi test bắt buộc (tách rõ ca POSIX-only hợp lệ trên Windows nếu có), nêu rõ thiếu lượt/báo cáo/lỗi setup/0 test ⇒ không xanh, cấm lấy dòng `N/N` che `BoQua`, và nhắc "cộng thêm vào Windows CI, không thay". Đóng khi tiêu chí `N9` không hở so với M3(a)–(c). |
| `baseline-population-evidence` | F06 (`VÁ HỜ`) | 2/3 | Mở | **P3** | Đã tái đo ref/blob cục bộ bằng cả regex và `KD.doc_yaml` (1.639 ref / 1.558 blob), xác minh blob `#1554`. Vá chung: ghi lệnh/regex và số blob bị bỏ qua/không đọc được (`doc_yaml` `bad=90`, 878/429/102) tại mục 1, đồng thời neo con số `425` ở Q4 dòng 64 vào snapshot/bộ đọc tương ứng. Đóng khi số liệu tái lập được và không còn con số trần thiếu phạm vi. |

**Tổng kết lớp:** 5 lớp mở (0 lớp đóng), `|F|/|U| = 0/5 (0%)`. 2 finding mới (`F07` P2, `F08` P3).

## 6. Biên bản phép đo và giới hạn

| Trạng thái | Lệnh / phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git show --no-patch`, `git diff --numstat`, `git diff --check`, `git status --porcelain=v1 --untracked-files=all --ignored=matching` | 0; đúng SHA/tree/parent; `53/21` (r1→r2), `117/0` (base→r2); cây sạch |
| `passed` | Băm SHA-256 [kiem-dong-wp-spec-ref-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-2/w/ops/specs/kiem-dong-wp-spec-ref-r1.md) tại `e8ce1a7` | 0; `10540` byte, LF, `0f0ccfffa69b0240390a134858134d82f1e1390add677ef8fc336abb179a0a9f` |
| `passed` | Kiểm kích hoạt first-parent ADR-0053 / ADR-0055 / ADR-0060 | 0; clone không shallow (1.377 commit), mỗi dòng khai đúng 1 lần, `at_oid_rc=0`, `at_parent_rc=128`, `in_fp_origin_master=True` |
| `passed` | `probe.py` (nạp từ `git show e8ce1a7:...`, chạy trong thư mục tạm ngoài repo) | 0; xác nhận `sensitive`, `_phan_loai_windows = required`, `_spec_merge` khớp byte, ma trận `KD.doc_dac_ta`, `_ap_mien` |
| `passed` | `probe2.py` (`ls-tree` pathspec Windows, `check-ref-format`, regex `spec_ref`, đếm dòng frontmatter) | 0; chứng minh `ops/../x.md` và `a\b.md` trả `out=b''` (đột biến sống), còn `ops/../ops/specs/s.md`, `ops/specs/./s.md`, `ops/specs//s.md`, `ops\specs\s.md` trả blob thật |
| `passed` | `probe_refs.py` (quét ref cục bộ bằng `KD._quet`, `KD.doc_yaml` và regex) | 0; 1.639 ref, 1.558 blob; `doc_yaml`: `ok=1468, bad=90, has_ref=878, bad_ref_regex=429, issues=102, max=1720`; regex: `has_ref=853, bad_ref_regex=425, issues=100, max=1720`; blob `#1554` khớp |
| `failed` | `python -B -m ruff check --no-cache --select F .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py --statistics` và `--output-format json` | 1; 16 lỗi nền (`8 F401, 3 F811, 3 F841, 2 F541`); JSON không có trường `name` |
| `skipped` | Không có phép đo nào được tính đạt từ skip | — |
| `not_run` | Hồi quy `packet_loop_test.py`, mutant audit của bản vá, `numstat` triển khai, Windows M3 thực tế, CI | Chưa có mã triển khai |
| `not_measured` | Hành vi `git ls-tree` với `\` trên POSIX/Linux, 2 workflow run lịch sử và comment miễn của `#1554` | Môi trường Windows sandbox không có Linux/mạng |

**Chốt lượt 2:** Không sửa tệp nào. Đã vá nhiều phần đúng hướng nhưng còn **4 P2** (`F01`, `F03`, `F05`, `F07`) và **3 P3** (`F04`, `F06`, `F08`).

KET_LUAN: request_changes
