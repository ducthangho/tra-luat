# Review đặc tả wp2180 r1 — lượt 1

**Yêu cầu sửa.** Có 5 finding mở thuộc 2 lớp, gồm 1 P1, 3 P2 và 1 P3. Bản vá vẫn để lọt tên đăng ký trùng qua bộ lọc nền. Cả hai ca mới đều có đột biến làm đổi hành vi mà chúng không phát hiện.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv80/runs/b4af3581/ket-qua.json). Lệnh `python3 .claude/dev/packet_loop.py kiem-verdict` trả **HỢP LỆ**, rc 0.

## A. Bảng finding

Quy ước `Spec` là `ops/specs/wp2180-r1.md`, `Đo` là `ops/specs/wp2180/do.py`, `Test` và `Mảnh` là `packet_loop_test.py` và `packet_loop_test_manh.py` trên cây T.

| ID | Mức | class_slug | Tệp:dòng | Sai gì, phép đo tái hiện và cách vá |
|---|---|---|---|---|
| F01 | P1 | `acceptance-observation` | Spec:65–73 · Test:16324–16336 · Mảnh:36–52 | `ca_dang_ky` chỉ thấy `CASES` sau khi `main()` lọc nền. Trên Linux, thêm một bản `wp1174_windows_claim_rejected` hoặc hai bản `wp1174_x` đều cho sổ 2114 tên y nguyên, `gom` trả `[]`, mảnh tập trung trả rc 0. Gọi trực tiếp `chay_suite` trên sổ gốc lại nhận `TIN_DUNG_GIA`. Kiểm trùng trên sổ đăng ký gốc trước khi lọc nền, giữ nguyên phép lọc dùng để chọn ca thực chạy. |
| F02 | P2 | `acceptance-observation` | Test:9302–9307,23253–23266 · Spec:92,128 | `trung2180_chay_suite` vẫn xanh khi chỉ bắt nhóm trùng đầu tiên, bỏ họ `cong_d2b_` khỏi danh sách đếm hoặc đưa chốt trùng lên trước bộ lọc. Đã đo được tên trùng thứ hai thành `SONG` và tên ngoài bộ lọc xuất hiện trong kết quả. Thêm sổ có nhiều nhóm trùng đồng thời, bộ lọc loại toàn bộ hoặc một phần nhóm trùng và đối chứng cho các họ còn thiếu. |
| F03 | P2 | `acceptance-observation` | Test:23271–23298 · Mảnh:49–51 · Spec:93 | `trung2180_ca_dang_ky` vẫn xanh khi thay `for t in ten` bằng `for t in ten[2:]` trong phép dựng `trung`. Sổ `['a','a']` được trả về bình thường. Đổi thông báo thành `{trung[:2]}` cũng xanh dù sổ `abcabc` chỉ báo hai trong ba tên. Thêm cặp trùng đứng riêng, nhiều nhóm trùng và phép kiểm qua `main()` thật có lọc nền. |
| F04 | P2 | `nghiem-thu-ket-qua-chay` | Đo:10–19,33–35,47–56 · Spec:96–99,129 | Công cụ ghim tiền tố và số lượng, chưa ghim tập tên. Thay `r1187_failure_oldguard` bằng `r1187_failure_khac` có thân rỗng và `t2180_dung_hai` bằng `t2180_khac` lặp đột biến bỏ chốt. A2 thực chạy vẫn trả rc 0, 74/74 và 21/21. Ghim tập ID đầy đủ, đối chiếu hai chiều trước khi chạy, trả rc 2 nếu thiếu hoặc thừa. |
| F05 | P3 | `nghiem-thu-ket-qua-chay` | Spec:97–98 · Đo:10–17 · Test:178,9755–9776,22188 | Lý do chọn nhóm rộng hơn phép đo. Trong 72 ca cũ, chỉ 71 ca gọi `chay_suite` lồng. `cong_c_k4v_doc_mot_lan` chạy `kiem-merge` trong tiến trình. Trong 13 đột biến cũ, chỉ 12 sửa thân `chay_suite`. `t2114_bo_dau_mo` sửa `run` tại dòng 178. Ghi riêng hai đối chứng bổ sung và lý do giữ chúng, hoặc điều chỉnh nhóm cùng số đếm. |

### Phản chứng trên cây riêng

| Phép đo | T nguyên bản | T cài lỗi |
|---|---|---|
| Cặp trùng `cong_d2b_x`, bản hỏng đứng trước | `TIN_DUNG_GIA` | `SONG` |
| Ba nhóm trùng, chỉ nhận nhóm đầu | Cả ba `TIN_DUNG_GIA` | Nhóm sau thành `SONG` hoặc `BO_QUA` |
| Bộ lọc chỉ chọn `other` | Chỉ trả `other` | Trả thêm ba tên trùng ngoài bộ lọc |
| Sổ G2 gồm `a,a` | Thoát lỗi, nêu `a` | Trả danh sách `a,a` |
| Sổ G2 gồm `a,b,c,a,b,c` | Nêu đủ ba tên | Chỉ nêu `a,b` |
| A2 nguyên văn | 74/74, 21/21, rc 0 | 74/74, 21/21, rc 0 |

Lượt A2 cài lỗi kết hợp việc bỏ họ `cong_d2b_`, cắt thông báo G2 còn hai tên, đổi hai ID của F04 và thêm bản trùng `wp1174_windows_claim_rejected`. Các phản chứng từng ca ở F02–F03 được đo riêng.

A1 vẫn phát hiện thay đổi byte. Các phản chứng trên đánh giá khả năng phát hiện sai hành vi của A2.

Không yêu cầu thay cách chấm nhánh chung, nhóm `cong_c_k4v_`, xử lý ca vắng hoặc `BoQua` thuộc #2181.

## B. Bảng lớp

Nguồn lượt này là `wp2180/dac_ta-1`, SHA `299e9c6d6d6fd105713fd675d8d4657abf733d73`.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F01, F02, F03 | P1 | Mở | Kiểm sổ gốc và sổ sau lọc, nhiều nhóm trùng, bộ lọc loại nhóm, thông báo đầy đủ. Các phản chứng phải làm ca tương ứng đỏ và giữ đối chứng lành. |
| `nghiem-thu-ket-qua-chay` | F04, F05 | P2 | Mở | Thay tên cùng tiền tố phải bị bác. Đối chiếu chính xác tập ID và lý do chọn từng nhóm với đường chạy, vị trí thay thế thật. |

**Lịch sử kế thừa.** Hai lớp trên đã xuất hiện ở cả ba lượt wp2176. Theo ADR-0069 Q3, mỗi lớp mang sang hai lần. Lượt này là lần xuất hiện thứ ba của cả hai lớp tính theo luật kế nhiệm.

Trước lượt review tiếp theo, phiên điều phối cần xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` neo lượt này theo Q4–Q6. Chưa chạm dừng cứng lần thứ năm.

- `lien-ket-mission` được kế thừa đúng và không có finding mới.
- `pham-vi-mien-cua-chu-kho` chỉ xuất hiện một lần ở wp2176. Không phát hiện việc mở rộng phạm vi miễn trong r1.
- Đây là lượt đầu wp2180 nên `doi_chieu` rỗng, tỷ lệ hội tụ `N/A`. Đã dùng 1/2 lời gọi review đặc tả r1 theo chỉ thị lượt này.

## C. Đã đo và giới hạn

### Định danh và toàn vẹn

| Hạng mục | Kết quả |
|---|---|
| Reviewed SHA | `299e9c6d6d6fd105713fd675d8d4657abf733d73` |
| Reviewed tree | `ffed15b56b6404e637d4dd436d6320065a913583` |
| B | `60404e6a4815962d81a3a197362996f137bd251d` |
| Tree T trong scratch | `67ff059963bffeb179f820ca02bc82713c3e0850` |
| SHA-256 đặc tả | `8af08520b2a0ee1b2fce1ba2a4234dd5e0ea400c7da835b2d2bf86c254b7139b` |
| SHA-256 bản vá | `28969c83d2f39887e9120a4c2d6e2722abf013a63c7dbe5a54623d6b58e59345` |
| SHA-256 công cụ đo | `33f03f7bae75a627a6c33779e99b1550504af0d94379c7c5532f88884d59a8d4` |

Ba băm khớp cả checkout và Git blob. Snapshot đầu/cuối khớp HEAD, tree, index, diff và băm nội dung tệp. Không quan sát thấy thay đổi trong checkout được review.

### A1 và số đếm

| Chỉ số | B | T |
|---|---:|---:|
| Ca đăng ký | 2113 | 2115 |
| Tên riêng | 2113 | 2115 |
| Ca sau lọc Linux | 2112 | 2114 |
| Ca thuộc 16 mảnh bắt buộc | 2110 | 2112 |
| Tổng đột biến | 2392 | 2399 |
| Đột biến nhắm tệp kiểm thử | 103 | 110 |

`git apply --index` và `git diff --cached --check B` đều rc 0. Đúng hai tệp, +95/−1 và +4/−1, tổng **99 dòng thêm**.

| Tệp | Blob T |
|---|---|
| `packet_loop_test.py` | `17c2392037745ae3d0a93f7266caa51c18b7725c` |
| `packet_loop_test_manh.py` | `af39c90fddd02a3152467d4f7d655280f356bb0d` |

Cả hai khớp bảng đặc tả, mode `100644`.

### Bảng “Lỗi ở B”

Tiêm bản hỏng cùng tên `bien_nhan_sha256_root_xuong_dong_dem_MOT` đứng trước bản lành, cô lập lượt nền và giữ AC 18/19.

| Cửa | B | T |
|---|---|---|
| `_legacy_main` | rc 0, `1/1 đạt` | rc 1, `0/1 đạt`, nêu tên và `TRÙNG 2 lần` |
| `ca_dang_ky` | Trả một tên | Thoát lỗi, nêu tên |

Bảng này đúng cho tên đã chọn. F01 cho thấy giới hạn khi tên bị lọc theo nền.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Kết quả |
|---|---|---|
| `passed` | `TMPDIR=…/tmpdia …/v312/bin/python -B ops/specs/wp2180/do.py /dev/shm/w80r/1/T` | rc 0, 74/74 ca, bỏ qua 0, 21/21 đột biến `ok`. |
| `passed` | B chỉ thêm hai ca mới | Cả hai đỏ bằng `Chot2180` đúng dự kiến. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100–t103 | Bốn lần rc 0. |
| `passed` | `idiom_py_test.py` | rc 0, `TỔNG: ĐẠT`. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | `do.py` trên B, cây không tồn tại, thiếu đối số | Đều rc 2. |
| `passed` | Phản chứng công cụ đo | Thiếu tên hoặc thiếu dòng nền trả rc 2. Bỏ qua, thiếu/lặp `ok`, nền 0/0 và rc bộ chia mảnh khác 0 đều bị bác. |
| `failed` | F01–F04 | Các đường báo đạt sai đã tái hiện. |
| `failed` | `k2g2156_bo_loc_event`, `k2g2156_bo_schema_prs` | Ba lượt mỗi bên B và T, đều rc 1 cùng chữ ký `VẪN XANH`. Xác nhận lỗi nền #2177 nằm ngoài A2. |
| `skipped` | A2 nguyên bản | 0 ca. |
| `not_run` | Trọn sổ ca, trọn bảng đột biến, launcher_test, selftest, Windows, full mutant audit, CI | Đúng phạm vi lượt review và lời miễn. |
| `not_measured` | GitHub trực tuyến, PR mở, CI thực tế, miễn neo SHA ứng viên/merge thật | Review offline, chưa có ứng viên mã và merge commit thật. |

`git diff --check HEAD^ HEAD` trên nhánh đặc tả trả rc 2 vì bốn dòng ngữ cảnh trống của tệp patch. Dùng cấu hình whitespace của `ci_duong_nhanh.py` trả rc 0. Diff mã B–T sạch.

### Quy trình và lời miễn

- H1 qua `_spec_merge`. YAML có `mission_issue` kiểu số nguyên 2180, revision 1, generation 1. Tiền lệ wp2159 r1 và lease g2 cùng dùng `mission_issue: 2159`, băm khớp.
- Classifier trả `sensitive`. Hai OID ADR-0053 và ADR-0055 qua kiểm introduction, parent và first-parent trên mirror không shallow. Dòng ADR-0069 đúng mẫu.
- `ai-dang-giu` trên cây thử dựng 574 nhánh từ refs được cấp trả rc 0 và 0 người giữ cho cả hai đường dẫn.
- `luat_dung`, `pham_vi_e` khai E5 và `hinh_dang_ke_thua` phù hợp. Phạm vi CI PR loại đúng hai `CA_DAI` sau lọc nền.
- Lời miễn bao gồm CI Windows, đo trên máy Windows, full mutant audit và CI hậu merge. K6 và K7 nhận đúng hai dòng neo H qua bộ đọc comment. D2 dùng neo M.
- Cô lập D2 với fixture cho CI master `failure`, không miễn hoặc miễn neo H đều trả rc 12. Miễn neo M trả rc 0. Khi đổi thêm `landed=False`, cổng vẫn trả rc 0 với miễn D2. Vì vậy điều kiện kiểm riêng ba thành phần còn lại tại Spec:47 là cần thiết và phải giữ. Đây là phép thử cổng bằng fixture, chưa phải biên nhận đóng WP.

Môi trường Linux x86_64, Git 2.43.0, Python đo ca 3.12.3, Python validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `b4af3581dbdf4dd2aa0874f45a00b393`. Model và effort phục vụ thực tế `KHONG_DO_DUOC` từ receipt hiện có. Sandbox `workspace-write`, hai cây thử ngoài checkout được review.

## D. Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` vì diff mã chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier thật trả `required` và M9 trả `True` trên cả commit đặc tả và cây T. Chủ kho đã miễn CI Windows, đo tại máy Windows và full mutant audit theo chỉ thị. Ghi `owner_waived` khi có đúng neo, giữ nguyên nghĩa vụ xử lý CI hậu merge đỏ.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE** vì còn P1/P2 mở và chưa có phê duyệt theo E5.

KET_LUAN: changes_requested
