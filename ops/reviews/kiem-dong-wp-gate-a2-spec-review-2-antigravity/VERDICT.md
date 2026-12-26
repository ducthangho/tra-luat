Đang chờ script kiểm chứng chỉ đọc (`verify_a2_r2.py`) quét xong tập ref đầy đủ của kho (1.545 ref tương ứng R\* và 1.548 ref hiện hành) cùng bảng ablation mục 1.1.
Đang chờ `verify_a2_r2.py` (`task-74`) hoàn tất bước phân tích YAML và chạy bảng ablation trên đủ 1.545 ref (phần quét cây và blob đã xong trong 4,93 giây, khớp toàn bộ hàng `ops/leases` của R\*).
Đang chờ `verify_a2_r2.py` (`task-88`, đã chuyển sang `CSafeLoader` và gộp `git log` một lần cho 54 đường dẫn) hoàn tất phân tích 1.524 blob và bảng ablation mục 1.1.
Đang chờ `check_diffs.py` (`task-93`) đối chiếu điểm lệch giữa r1 (`345/21`), r2 (`346/20`), hàng Q3.5 (`#1287`) và 2 bản ghi `D` trên 53 đường dẫn nhiều phiên bản.
Đang chờ `check_more.py` (`task-108`) kiểm tra 4 blob có `<<`, 13 blob `_yaml_cay` lỗi không phải anchor, 29 đích bia mộ xuyên Issue và `#538`/`#540`.
## Biên bản Review ĐẶC TẢ — Lượt 2 ([kiem-dong-wp-gate-a2-r2.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-2/w/ops/specs/kiem-dong-wp-gate-a2-r2.md))

### 0. Preflight, định danh & bằng chứng tự đo (chỉ đọc)

- **Đối tượng review:** [kiem-dong-wp-gate-a2-r2.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-2/w/ops/specs/kiem-dong-wp-gate-a2-r2.md) (488 dòng, 64.172 byte, LF thuần, `crlf=False`) — packet `KIEM-DONG-WP-GATE-A2` (`kiem-dong-wp-gate-a2`, `revision: 2`, `thay_the_revision: 1`, Issue `#1879`).
- **Exact `reviewed_sha`:** `580c07139ba6c7da0c55a438bc1289af7313dec7`
- **Exact `HEAD^{tree}`:** `19c250445b111873903d6ac911510349477569bd`
- **SHA-256 đặc tả:** `8c06f7ccc44c3976762513f691bbbec097c972fa3f9496115ddcb65a4e0b725a` (đặc tả r1 tại `f6792f29`: `293909b8a673ed1775e46ecfe79d216102930433147c04a9692d0c2da5a38bdc`; đặc tả A1 r2 tại `e6971a85`: `2bbfde35f8fbde7b5b6b59734c2b5511dee0729516efb6ff3552b1ef0c1dcd19` — khớp trích dẫn).
- **`continuation_base`:** `679d621a0f2a48bc47a15afc313e052aace76070` (khớp `refs/heads/master` và `refs/remotes/origin/master` cục bộ; là tổ tiên của `HEAD`, `rc=0`).
- **Worktree đầu/cuối:** sạch (`## HEAD (no branch)`, HEAD/tree không đổi; mọi script kiểm chứng chỉ nằm ngoài repo).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `model`: Gemini Helium (XHigh), `serving_model` / `serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`.
- **Phân loại Windows (`ADR-0060` M3, đúng thứ tự):** (1) không phải PR làn lưu trữ M8 → xét tiếp; (2) đặc tả khai `windows: required` (và mã dự kiến chạm `ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_gate_test.py` dùng `subprocess`/`os.name`) ⇒ **`required`**.
- **Trạng thái `nang_tran` (`ADR-0053`):** khối mục 7 (**3 tệp / 1.060 dòng thêm**, tệp 1–2 ≤ 560, tệp 3 ≤ 500; thực tế tệp 3 = **488 dòng**) **CHƯA DUYỆT** — là cổng E2 trước khi cấp lease, không phải lỗi đặc tả. Đủ 4 trường (`ai_nang`, `can_cu`, `tran_cu`, `tran_moi`), ghi rõ khối r1 (3/890) hết hiệu lực.

| nhóm | phép kiểm / lệnh | rc | bằng chứng dương / kết quả |
|---|---|---:|---|
| `passed` | `python -B .claude/dev/packet_loop.py adr-song --root .` | `0` | `adr-song: sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])` |
| `passed` | `python -B .claude/dev/packet_loop.py doctrine-scan --root .` | `0` | `doctrine-scan: sạch — đã quét 20 tệp, 0 chỗ chép doctrine` |
| `passed` | `packet_loop._spec_merge` + `_che_khong_render` trên `580c0713` | `0` | `_spec_merge: PASS, len= 64172`, `che_khong_render errs: []` |
| `passed` | `lease_publish._tinh_lop_tu_write_set` trên 3 đường dẫn mục 3 | `0` | `sensitive` (cả bộ và từng tệp) |
| `passed` | Ba OID đầu tệp (`ADR-0055`, `0053`, `0060`) + `--is-shallow-repository` + `merge-base --is-ancestor` | `0` | cả ba `at_oid=0`, `at_p1=128`, `in_fp_679d621=True`; `is_shallow=false`; `679d621` là tổ tiên `HEAD` (`rc=0`) |
| `passed` | Đối chiếu A1 (`679d621`), [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-2/w/.claude/dev/ci_dang_ky_test.py), [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-2/w/ops/kiem_dong_wp_gate_test.py) và đếm đột biến `N1–N12` | `0` | `numstat` A1: `1/0`, `654/0`, `894/0`; `MOI` dòng 89; `28` `rkdw_*`, `SO_DOT_BIEN = 205`, `QL_thieu_lease_la_10` dòng 628; `N1–N12` có **100** tên `Q3_*` duy nhất (`0` trùng), `205 - 1 + 100 = 304`, `28 + 12 = 40`, `40 + 304 = 344` ID (nền `233` ID khớp N17); r1→r2 bỏ 4 (`Q3_quet_khi_vang_master`, `Q3_quet_ref_chua_prune`, đổi tên `Q3_ep_so_rev`→`Q3_ep_so_khoa`, `Q3_nhan_bool_rev`→`Q3_nhan_bool_khoa`), thêm 27 (25 mới + 2 đổi tên) |
| `passed` | Probe biên PyYAML (`test_yaml_edges.py`, 27 ca) + lệnh `git log --stdin` của Q3.4 trên `#1547` | `0` | `"<<"` tag `str`, `<<` và `!!merge "<<"` tag `merge`; alias key `*k` phân giải về `ScalarNode(str)`; alias vòng/tag lạ ở khoá ngoài vô hại khi bỏ dựng; `spec_path: &a [*a]` → `SequenceNode` (`SAI_KIEU`); `!!int x` → lỗi dựng (`SAI_KIEU`); `!!timestamp` → tag khác 5 tag; 2 tài liệu → `ComposerError`; deep nest → `RecursionError`; `git log --stdin --no-merges --full-history --raw -z ...` trả đúng 3 `M` + 1 `A` của `#1547` |
| `passed` | `soan-spec` L1–L7 & `ADR-0067`/`0069`/`0060` | `0` | §3↔§5 khớp 1–1 (3 đường dẫn); không ngân sách mềm, mọi câu hỏi chủ kho mang mã `E1`/`E2` (grep `'chủ kho'`: dòng 353, 368; `'ngân sách'`, `'liên tiếp'`, `'chưa approve'`: 0 dòng); §10 giữ đúng 3 lớp kế thừa (3/5) + mục sổ `8047081965` |
| `passed` | Quét đầy đủ **1.545** ref (`R_1545`: loại 3 nhánh mới `ops/dkmt-may-tat` `9c6bece4`, `claude/optimistic-clarke-xx75ij` `3cc76208`, `ops/kiem-dong-wp-gate-a2-spec-r1` `580c0713`) + kiểm delta trên **1.548** ref (`R_full`) | `0` | Xem chi tiết đối chiếu mục 1 và bảng 1.1 ngay dưới (`verify_a2_r2.py`, `check_diffs.py`, `check_more.py`; thời gian quét cây+blob trên Windows sandbox: **4,72–4,93 s**; `git log` 53 đường dẫn: **1,26 s**) |
| `failed` | — | — | `0` |
| `skipped` | — | — | `0` |
| `not_run` | `python ops/kiem_dong_wp_gate_test.py` (nền A1) và `ci_dang_ky_test.py` | — | Không chạy lại trong lượt review đặc tả chỉ đọc (mục 1 r2 ghi `28/28`, `205/205`, `9`) |
| `KHONG_DO_DUOC` | `git fetch`/`ls-remote` sống tới GitHub và băm `R*` `d65cec29…` (`R_1545` cục bộ cho `9e358384…`, khác `R*` nên chưa xác minh tập ref sống); tập comment `G` (6.000 comment), đối chiếu `M8` (`63/5/5/6/0`), nửa `nha_lease` (`2`) cần `G`, kết quả `A1 thật`; nội dung `#1879` (`issuecomment-8047081965`) và `#1864` (`8024265232`, `8020087743`, `8020088319`); `ai-dang-giu` sống; thời gian và cặp lượt Windows trên ASUS (`N16`, `N17`); model G4 trên subscription; `serving_model`/`serving_effort` | — | Sandbox không có mạng GitHub và không truy cập máy ASUS |

---

### 1. Kết quả tự đo trên tập ref đầy đủ của máy này (1.545 ref & 1.548 ref)

1. **Các hàng mục 1 khớp hoàn toàn với `R_1545` (516 nhánh + 1.029 tag `luu-tru/*` = 1.545 ref):**
   - `34` tag chú thích; `ops/leases`: `1.498` cây, `47` vắng, `0` loại khác, `718` cây duy nhất; mode `100644` tất cả, `0` symlink, `0` thư mục con, đuôi `.yaml`/`.nhap` (`0` `.yml`), `1.524` blob `.yaml` (`10.995.965` byte), `0` blob ở ≥ 2 đường dẫn.
   - `_yaml_cay` bác **89** = **76** anchor/alias + **13** khoá trùng/không chuỗi; `18` Issue có blob mang neo (`10` cuối: `#463 #1170 #1187 #1239 #1578 #1643 #1674 #1832 #1840 #1882`; `8` chỉ cũ: `#1174 #1178 #1296 #1582 #1595 #1640 #1663 #1707`).
   - `packet_issue`: `1.523` `int`, `1` vắng (`411191c2`, nhắc số Issue `[355, 484, 972]`), `107` kiểu JSON.
   - `role`: `executor` `1.321` · `reviewer` `156` (`68` thiếu `revision`/`generation`) · `operator` `39` · `executor_dispatcher` `5` · `operator_dispatcher` `1` · vắng `2`.
   - Trường giờ: `1.475` / `937` / `1.524`.
   - `#1547`: `bdfada88` chỉ ở `refs/heads/ops/wp1547-r2-spec` (`62ef68df`, tổ tiên `H`), `9ad253b1` ở `493` ref, chuỗi sửa không merge xoá `bdfada88`.
   - `12` blob được chọn mà `_yaml_cay` bác: `#334 #463 #1170 #1187 #1239 #1578 #1643 #1674 #1830 #1832 #1840 #1882`.
   - Ba cách nhận đích bia mộ (`29` cặp sau Q3.9): YAML **`27` đích / `30` blob** (chỉ `#1466`, `#1595` trượt) · regex phẳng **`26` / `29`** (trượt `#1674` JSON `4effd8f7`) · chuỗi con **`27` / `115`** (`85` blob nhiễu).
   - So phạm vi đích `all_A` vs `selected_only`: `0` khác biệt trên `383` Issue.
   - `0` blob không đọc được bởi bộ đọc nới, `0` trường không vô hướng trong 14 trường, `0` tag lạ trong 14 trường, `0` khoá đỉnh không chuỗi, `0` khoá `<<` thật (`4` blob nhắc `<<` trong chuỗi: `07cd7a49`, `58f4e1da`, `b3c7c425`, `be3146f9`).
   - Toàn bộ Issue mốc mục 6.1 khớp (`#1547` `9ad253b1`, `#1578` `478c6b2c`, `#1695` `S=[56a095fd, 99c6a3f3]`, `#1788` `S=[a5ac037b, cf983205]`, `#1446` `3713b4bf` `px-ask-r5-g1-operator`, `#1852` `9141476f` `wp1852-r3-g1-claude`, `#1236`/`#1473` `lease_mo_ho` Q3.8 giờ cấp, `#1462` `lease_mo_ho` Q3.9 danh tính, `#1466` `lease_mo_ho` Q3.7.2b, `#1674` `5d0c3fdf` đích JSON `#1729` `4effd8f7`, `#1819` `khong_thay_lease`).
   - Delta trên **`R_full` (1.548 ref = `519` nhánh + `1.029` tag):** thêm đúng `1` blob (`111d47ba`, Issue `#1895`, `role: executor` → `CHON`), không làm đổi kết quả của bất kỳ Issue nào trong 383 Issue còn lại (`384` Issue: **`347` · `20` · `14` · `3`**; `101` Issue `>= 1500`: **`100` · `1`**).

2. **Bảng 1.1 (tắt từng luật trên đủ `1.545` ref):** khớp **từng con số và từng danh sách Issue** ở cả 7 hàng đo được không cần `G`:
   - `Q3.4` tắt: **7** (`1` đổi trạng thái: `#1547` → `lease_mo_ho`) — `[643, 651, 1401, 1507, 1509, 1547, 1802]`.
   - `Q3.5` (`operator` thành vai bị bỏ): **9** (`8` đổi trạng thái, trừ `#1446`) — `[1319, 1405, 1409, 1410, 1413, 1416, 1446, 1457, 1562]`.
   - `Q3.7` mục 1 tắt (giữ mục 2): **10** (`10`) — `[368, 391, 421, 538, 541, 782, 1578, 1655, 1656, 1657]`.
   - `Q3.7` mục 2 tắt (giữ mục 1): **2** (`2`) — `[1466, 1595]`.
   - cả `Q3.7` tắt: **12** (`12`).
   - `Q3.8` giờ cấp tắt: **5** (`5`) — `[238, 297, 324, 1236, 1473]`.
   - `Q3.8` `packet_id` tắt: **3** (`3`) — `[305, 593, 1319]`.
   - `Q3.9` mục 1 (`nha_lease`): `KHONG_DO_DUOC` (thiếu `G`); nửa không cần `G` khớp (`#1695` không `nha` chọn `99c6a3f3`, `#1788` không `nha` chọn `a5ac037b`).

3. **Chênh lệch ghi nhận giữa `B′` (1.357 ref) / `P` (r1) và `R_1545` (1.545 ref):**
   - **Kết quả 383 Issue trên `R_1545`:** **`346` `CHON` · `20` `lease_mo_ho` · `14` `lease_hong` · `3` `khong_thay_lease`** (`>=1500`: `99` · `1`) — **trùng hệt `P2` trên `B′`**, khác `P` của r1 (`345` · `21` · `14` · `3`) và khác bản chạy lượt 1 (`346/21` trên `384` Issue). Vậy khoảng lệch 1 Issue dưới `#1500` **không** do `B′` thiếu ref (trừ khả năng `R_1545` `9e358384…` khác `R*` `d65cec29…` ở đúng nhánh ấy — `KHONG_DO_DUOC` do không fetch được GitHub); nhiều khả năng do khác biệt giữa hai bản mẫu `P` và `P2` (không lưu trong kho).
   - **Hai hàng chỉ đo trên `B′` lệch nhẹ với `R_1545`:**
     - *cách viết `lease_id`*: `B′` ghi `1.421` YAML không nháy / `107` JSON (`1.528` blob); `R_1545` ra **`1.417` YAML không nháy / `107` JSON** (`1.524` blob, `0` khác, `0` không phải chuỗi).
     - *lịch sử đường dẫn nhiều bản*: `B′` ghi `54` đường dẫn / `40` Issue / `M` `118`, `A` `58`, `0` `D`, `0` `T` / dài nhất `2.510` ký tự (`#55`); `R_1545` ra **`53` đường dẫn / `40` Issue / `M` `117`, `A` `56`, `D` `2`, `0` `T` / dài nhất `2.462` ký tự (`#55`)**. Hai bản ghi `D` thật là `ops/leases/wp538-r2-g2-codex-windows.yaml` (commit `feba7161`) và `ops/leases/wp540-r1-g1-codex-windows.yaml` (commit `6f087f8a`) — cả hai đã được luật bỏ `D` ở Q3.4 xử đúng.

---

### 2. `ĐỐI CHIẾU LƯỢT TRƯỚC` (verdict lượt 1 @ `3cc76208`)

| finding / `class_slug` | nhãn đối chiếu | bằng chứng tự đo |
|---|---|---|
| `F02` — `tim-lease-va-ref-mu-sau-don-rac-d4` (P2) | **`ĐÃ VÁ THẬT`** | **(1)** Q3.7 mục 2 đã bỏ hẳn khớp regex phẳng, so `lease_id` qua chính bộ đọc nới (xác minh trên `R_1545`: `27/29` khớp, `#1674` → `#1729` JSON `4effd8f7` qua đúng, văn xuôi `#770`/`#775`/`#484` bị loại, `0` dương giả); chốt rõ miền `(a)` (gồm blob đường nhanh và bản đã sửa tiếp, loại *blob không rõ chủ*), `(b)` (loại mọi blob của N kể cả bản bị Q3.4/Q3.5 bỏ, và *blob hỏng của N* chứa D), và phạm vi đích (mọi blob còn lại của A). **(2)** Q3.3 lập bảng xử lý đơn nhất + sentinel `SAI_KIEU` băm được; Q3.5 bỏ vai trước Q3.6 nên `reviewer` có `spec_hash: []` không gây `lease_hong`; Q3.6 chặn đủ 12 trường `SAI_KIEU` trước Q3.7–Q3.9 nên không ném `TypeError`; tách dòng chỉ ở `b"\n"`; bỏ dựng hoàn toàn khoá ngoài 14 trường (kể cả khoá không chuỗi, alias vòng); nhận khoá gộp theo `tag == "tag:yaml.org,2002:merge"` (đã test `quoted_merge`, `real_merge`, `explicit_merge_quoted`, `alias_key`, `alias_cycle_other`, `alias_cycle_14`, `bad_int_tag`, `deep_nest`, `two_docs`, `undef_alias`). **(3)** Q3.9 (1) dùng `doc_blob` (loại symlink); Q3.4 chỉ dựng cạnh `M` có `old != new`, đều ≠ `0{40}`, đầu vào commit đã lột tag; Q3.10 dùng chung hàm chọn nguồn nhỏ nhất theo byte cho cả `lease_mo_ho` và `lease_hong`. Không sinh lỗi P0–P2 mới. |
| `F06` — `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` (P2) | **`ĐÃ VÁ THẬT`** | Kiểm khớp 1–1 toàn bộ `N1–N12` (100 tên đột biến `Q3_*` duy nhất) và 3 luật dựng vế đầu mục 6 (*QL.3 không che*, *gọi thẳng*, *không trùng neo*): `N2` bỏ 2 đột biến trùng neo `QR_bo_kiem_master`/`QR_bo_ref_thua` và thêm `Q3_quet_ngoai_R`; `N4` thêm `1_852` (`Q3_do_vet_truoc_khi_doc`), `N=2` cho `packet_issue: true`, `\f` (`Q3_tach_dong_rong`), chuỗi nhiều dòng (`Q3_dong_dau_la_chu`), `Q3_issue_so_bang_khong_kieu`; `N5` thêm 6 đột biến giá trị méo/khoá lạ (`Q3_sai_kieu_la_khong_doc_duoc`, `Q3_tag_hong_la_khong_doc_duoc`, `Q3_ung_vien_nhan_sai_kieu`, `Q3_khoa_khong_chuoi_la_hong`, `Q3_dung_ca_tai_lieu`, `Q3_khoa_gop_theo_chu`); `N8` phủ đủ cả `revision` lẫn `generation` (`Q3_chi_kiem_revision`, `Q3_nhan_bool_khoa`, `Q3_ep_so_khoa`); `N10` thêm JSON, nháy đơn/kép, chú thích, mồi, tầng trong, tiền tố, miền, 8 đột biến mới; `N12` thêm `ly_do` của `lease_hong` (2 và 7 ứng viên, blob ở 2 ref); `N13` khớp `40/40`, `304/304`, `344` ID (`N17` nền `233` ID); mục 6.1 có `#1674`; mục 6.3 đòi cả nền `0 skipped, 0 not_run`. Kiểm [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-2/w/ops/kiem_dong_wp_gate_test.py): không ca A1 nào ngoài 4 chỗ ở mục 5.2 bị vỡ (`rkdw_doi_so` chỉ thử `--lay` + `--lease`, `rkdw_moi_noi_a2` truyền `--lease` hoặc `tim=`, `rkdw_dang_ky` dùng `[1-9]\d*`). |
| `F07` — `so-do-nen-troi-va-sai-so-l1-l5` (P3) | **`ĐÃ VÁ THẬT`** | Bảng 1.1 đã định nghĩa rõ *đổi kết quả*, nêu đúng luật tắt và danh sách Issue từng hàng, bỏ hẳn hai số không rõ định nghĩa (`8` và `9`) của r1; cả 7 hàng đo được trùng 100% số và danh sách Issue trên `R_1545` (mục 1 trên). Mục 1 đã tách nhãn nguồn `R*` khỏi `B′` và mục 11 ghi rõ `B′` không phải `R*`. *(Ghi chú dọn kèm lúc chạy lại trên ref sống — không chặn:* cập nhật 2 hàng `B′` nêu ở mục 1.3 trên — `1.417` thay `1.421`; `53 / 117 M / 56 A / 2 D / 2.462` thay `54 / 118 M / 58 A / 0 D / 2.510` — và ghi chú rằng `R_1545` cũng cho `346/20` chứ không chỉ `B′`.) |

**Ghi chú nhỏ khi thi công (không phải finding mở):**
- Trong [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-2/w/ops/kiem_dong_wp_gate.py#L113), `_chay()` đang đặt cứng `stdin=subprocess.DEVNULL`; khi mở rộng `git()` nhận đầu vào bằng tệp tạm (mục 5.1) cần truyền thêm tham số `stdin` vào `_chay()` (cùng tệp trong write set).
- Ở `N5`, cụm *"lease cũ lặp `revision` (9 rồi 1)"* hiểu là ứng viên tệp khác (không phải bản cũ Q3.4 của cùng tệp).

---

### 3. Bảng lớp (`ADR-0068` Q1 / `PROTOCOL §8.3`)

- **Tổng số finding mở:** **0 P0 · 0 P1 · 0 P2 · 0 P3** (`F02`, `F06`, `F07` đều **`ĐÃ VÁ THẬT`**; không phát sinh finding mới P0–P3).
- **Hiệu lực đếm `ADR-0069` Q4 mục 1:** lượt này `ket_luan` là `approve` nên **không** lớp nào tăng số lần xuất hiện (giữ nguyên mốc 3/5 từ `dac_ta-1`).
- **Lưu ý cổng E2 ngoài review đặc tả:** khối `nang_tran` mục 7 (**3 tệp / 1.060 dòng thêm**, tệp 1–2 ≤ 560, tệp 3 ≤ 500) vẫn **`CHƯA DUYỆT`**; phải được chủ kho duyệt băm r2 kèm khối `nang_tran` trước khi cấp lease.

| `class_slug` | `finding_ids` / biểu hiện | mức cao nhất còn mở | lượt / SHA | lần xuất hiện (`ADR-0069`) | trạng thái | hướng vá chung | phép kiểm đóng lớp |
|---|---|---|---:|---:|---|---|---|
| `tim-lease-va-ref-mu-sau-don-rac-d4` | `F02` *(lượt 1 — `ĐÃ VÁ THẬT`)* | `null` | `dac_ta-2` @ `580c0713` | 3/5 *(không tăng vì `approve`)* | `dong` | Q3.7 mục 2 qua bộ đọc nới + bảng `SAI_KIEU` Q3.3–Q3.6 + `doc_blob` Q3.9 + `M` Q3.4 + nguồn chung Q3.10 | `N4`–`N6`, `N10`–`N12`, `N15`; probe `R_1545` + PyYAML 27 ca |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F06` *(lượt 1 — `ĐÃ VÁ THẬT`)* | `null` | `dac_ta-2` @ `580c0713` | 3/5 *(không tăng vì `approve`)* | `dong` | Khép 1–1 Q3.1–Q3.10 với 100 đột biến duy nhất không trùng neo, `QL.3 không che` | `N1`–`N14`, `N17`, `SO_DOT_BIEN = 304` (`344` ID / nền `233` ID) |
| `so-do-nen-troi-va-sai-so-l1-l5` | `F07` *(lượt 1 — `ĐÃ VÁ THẬT`)* | `null` | `dac_ta-2` @ `580c0713` | 3/5 *(không tăng vì `approve`)* | `dong` | Bảng 1.1 rõ định nghĩa/luật/danh sách; tách `R*` vs `B′`; mục 11 khai minh bạch | Khớp 7/7 hàng đo được của bảng 1.1 trên `R_1545`; làm mới 2 hàng `B′` khi fetch `R*` sống |
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | — *(phần A1)* | `null` | `dac_ta-2` @ `580c0713` | 2/5 *(không tăng)* | `dong` *(ngoài phạm vi)* | A2 không đọc M8/miễn | §4 |
| `sai-luat-hieu-luc-adr0062` | — *(phần A1)* | `null` | `dac_ta-2` @ `580c0713` | 2/5 *(không tăng)* | `dong` *(ngoài phạm vi)* | A2 không sửa Q2 | §4 |
| `write-set-tran-adr0053-va-tham-quyen-e5` | — *(`nang_tran` 3/1.060 `CHƯA DUYỆT` là cổng E2)* | `null` | `dac_ta-2` @ `580c0713` | 2/5 *(không tăng)* | `dong` *(chờ E2)* | Đủ 4 trường `ADR-0053`, 3↔3, `soan-spec` L7 | Chủ kho duyệt băm r2 kèm `nang_tran` trước cấp lease |
| `duong-dan-khong-tuong-thich-windows` | — *(chốt `TEN_WIN` vẫn áp ở §5.2)* | `null` | `dac_ta-2` @ `580c0713` | 1/5 *(không tăng)* | `dong` | Giữ `TEN_WIN` cho kho giả A2 | `nap()` |
| `ro-token-env-tien-trinh-con-test` | — *(chốt `ENV_PROBE` vẫn áp ở §10)* | `null` | `dac_ta-2` @ `580c0713` | 1/5 *(không tăng)* | `dong` | Giữ `ENV_PROBE` | `chay_mot_ca()` |

---

### 4. Phần chưa đo được (`KHONG_DO_DUOC`)

- Tập ref sống trên GitHub (`git fetch` / `ls-remote`) và băm `R*` `d65cec29fc8df4921a0629208bad0edee878b8bd59ede9a7acaf7e44f8c2ac94` (mọi phép đo mục 1 chạy trên mirror cục bộ `R_1545` = `9e358384…` và `R_full` = `1.548` ref).
- Tập comment REST `G` (6.000 comment), đối chiếu `M8` (`63/5/5/6/0`), ablation `Q3.9 nha_lease` (`2`), và kết quả `A1 thật` ở mục 1.
- Nội dung GitHub của Issue `#1879` (`issuecomment-8047081965`) và `#1864` (`8024265232`, `8020087743`, `8020088319`).
- `ai-dang-giu` sống; thời gian quét và cặp lượt Windows trên ASUS (`N16`, `N17`); sự có mặt của model G4 trên subscription; `serving_model` / `serving_effort` (`ADR-0065`).

---

Cả 3 finding lượt 1 (`F02`, `F06`, `F07`) đều **`ĐÃ VÁ THẬT`**, 0 P0/P1/P2 mở (lưu ý: khối `nang_tran` 3 tệp / 1.060 dòng thêm vẫn `CHƯA DUYỆT`, cần E2 trước khi cấp lease; các mục cần GitHub ghi `KHONG_DO_DUOC`).

VERDICT: APPROVE
