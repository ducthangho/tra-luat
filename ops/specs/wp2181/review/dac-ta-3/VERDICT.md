## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `3e48295188354f4b02e973fda14b868f36340a63`.

| Finding | Phân loại | Bằng chứng tự đo trên r3 |
|---|---|---|
| F02 · P2 · `nghiem-thu-ket-qua-chay` | **ĐÃ VÁ THẬT** | Chạy lại phản chứng `_Pha.items()` giữ tên nhưng tráo hai cặp thân đột biến. A3 báo `LỆCH · 11 dòng · rc 1`. Phát lại log thật, không cách nào trong 110 phép tráo trên T và 12 phép tráo trên B lọt. Xóa hoặc lặp từng dòng cũng đều bị bác. |

**Duyệt đặc tả wp2181 r3.** Không còn finding P0–P3 mở.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv81/runs/fd3602e9/ket-qua.json). Lệnh `python3 .claude/dev/packet_loop.py kiem-verdict` với `--truoc ops/specs/wp2181/review/verdict_lop/dac_ta-2.json` trả **HỢP LỆ**, rc 0.

## A. Bảng finding

| ID | Mức | class_slug | Tệp và dòng | Sai gì, phép đo và cách vá |
|---|---|---|---|---|
| — | — | — | — | Không phát hiện finding mới. |

## B. Bảng lớp

| class_slug | Finding mở | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `nghiem-thu-ket-qua-chay` | — | — | Đóng | A2 bác 3.080 cách lặp ID thay ID khác. A3 bác đủ 122 phép tráo kết quả giữ tên. |

Hội tụ **1/1 lớp, tức 100%**. Không có lớp mới hay tái mở.

Đã nối lịch sử wp2176 tại `27a5c7ac3bf3a6b91d76968452ca9ef0dde08229`. Bốn phản chứng F01 của wp2181 lượt 1 vẫn cho ba `VẪN XANH`, một `TÍN DỤNG GIẢ`, không lần nào được tính giết.

Theo ADR-0069 Q4, lượt approve này không tăng số lần xuất hiện của lớp. Không chạm dừng cứng lần thứ năm.

## C. Đã đo và giới hạn

### Định danh

| Đối tượng | Git OID |
|---|---|
| Reviewed SHA | `e268dd9e899dec67a2d90d663dbd51371dd1e15c` |
| Reviewed tree | `687b4108ec8317bcfc3d587ac42b732a894b888d` |
| B | `6504f7156defc7ff10f3270a222bd521b6aab081` |
| T trong scratch | `30bad675912b1cce9f2eaaf6043ebb39607ce052` |
| T tree | `e48389df762947de25072600805b3a008a07d512` |

Hai SHA-256 khớp cả Git blob và bản tại checkout.

- Đặc tả `3685e1973a692b26f2c8d38be6eff15bd7b1e82b66441ea0e2be465a5d9f3e6b`
- Bản vá `8da9361f6b186cbc883f34ac1a11b82d6df20a3868aeecb5e31dc14e30dfb221`

### Kết quả kiểm

| Trạng thái | Phép kiểm | Bằng chứng |
|---|---|---|
| `passed` | `git apply --index`, `git diff --check B T` | rc 0, đúng một tệp, +277/−32, đúng hai blob đặc tả khai. |
| `passed` | A2 nguyên văn | rc 0, 87/87 ca, bỏ qua 0, đủ 56 ID đột biến, gồm 17 ID mới. |
| `passed` | A3 nguyên văn trên B và T | Shell rc 0, đúng 4 và 11 dòng, bộ chia mảnh rc 1 như dự kiến. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100–t103 | Cả bốn lệnh rc 0. |
| `passed` | `.claude/dev/idiom_py_test.py` | rc 0, `TỔNG: ĐẠT`. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | Kiểm cấu trúc bảng đột biến | 2.418 mục, nạp được 129 module nhắm test, không thiếu tên đích hay đối chứng. |
| `failed` | Hai đột biến #2177 | `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs` cùng `VẪN XANH`, rc 1, ba lượt mỗi bên B và T, log giống nhau. |
| `skipped` | Ca root trên nền giả từ chối tên chứa xuống dòng | `BO_QUA` có `PermissionError`, ca tự kiểm vẫn xanh. |
| `not_run` | Windows thật, full mutant audit, trọn sổ ca, trọn bảng đột biến, launcher_test, selftest | Theo phạm vi giao việc. |
| `not_measured` | CI PR, CI hậu merge, GitHub trực tuyến và lời miễn neo SHA thật | Review offline trước thi công. |

Lượt chạy đồng thời ban đầu của A2 và A3 trên T bị dừng với rc 137. Chạy lại lần lượt, nguyên văn hai khối, đều đạt. A2 mất 5 phút 6 giây.

`git diff --check B HEAD` trên nhánh đặc tả trả rc 2 tại bốn dòng ngữ cảnh trống của patch, dòng 43, 44, 113 và 128. Với cấu hình whitespace của `ci_duong_nhanh.py`, rc 0.

### G1, G2 và năm ca mới

Không tìm thấy đường cấp tín dụng sai trong phạm vi G1 và G2 trên T.

- Thử 13.846 kết quả giả lập thiếu tên. Tất cả báo đúng danh sách và số lỗi.
- Thử thân ca giả ném `BoQua` trần với 2.120 tên đăng ký. Linux cho 2.119 tín dụng giả và đúng một ngoại lệ `WINDOWS_ONLY`. Windows giả cho 2.120 tín dụng giả.
- `cham2181_boqua` thực hiện 432 lượt quan sát, `cham2181_cham` thực hiện 14.736 phép so, `cham2181_dau_cuoi` chấm đủ chín đột biến.

Trong chín đột biến tự dựng, bảy bị bắt. Hai cách hỏng còn sống đều đã được khai trong mục *Giới hạn* của đặc tả.

| Cách hỏng | Vị trí | Kết quả |
|---|---|---|
| Hàm phụ trả rỗng khi có trên hai ca đích | `_doi_chung_khac_ho` | Cả năm ca xanh, số đối chứng của `adr_dem_moi_dong_giong_hang_bang` giảm từ 3 xuống 0. Thuộc giới hạn dòng 120. |
| Bỏ qua rc của `_legacy_main` | `main()` | Cả năm ca xanh, ép rc 1 ở tầng trong cho rc 0 ở tầng ngoài. Thuộc giới hạn dòng 123. |

Không mở finding cho hai trường hợp này.

### Ba đột biến đổi màu

Dựng cây trung gian chỉ áp G1 và G2. Cả ba tên đều đạt trên B, đỏ trên cây trung gian và đạt lại trên T.

| Đột biến | Cây trung gian | Bằng chứng giữ ý định trên T |
|---|---|---|
| `bien_nhan_root_xuong_dong_tha_vo_dieu_kien` | Tín dụng giả | `Chot2181` bắt đúng ca root tự tha. |
| `t822_m6_boqua_rua_sap` | `VẪN XANH` | `skip_oserror` phát hiện crash bị rửa thành `BO_QUA`. |
| `t2114_bo_boqua` | Mất mỏ neo | `ChotDs` bắt sai hạng từ `TIN_DUNG_GIA` thành `GIET`. |

Chưa kiểm chứng bằng thực thi toàn bảng rằng chỉ ba tên này đổi màu.

### Quy trình và lời miễn

- Classifier trả `sensitive`. YAML đúng `mission_issue: 2181`, revision 3, generation 1. `_spec_merge` qua với metadata thử nghiệm.
- Hai OID ADR-0053 và ADR-0055 qua kiểm introduction, parent và first-parent trên snapshot không shallow. Dòng ADR-0069 hợp lệ. Đây là lượt 1/2 của r3.
- K6 và K7 trả rc 12 khi miễn sai SHA, rc 0 khi cùng neo đúng H.
- D2 với CI master thất bại trả rc 12 khi chỉ miễn K6/K7 hoặc miễn D2 neo H. Miễn D2 neo M trả rc 0.
- Phạm vi lời miễn phù hợp chỉ thị. Khi ghi miễn thật vẫn cần lý do, phạm vi, hạn và điều kiện thay thế theo §10.2.3.
- `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua` và `chua_do_duoc` phù hợp phạm vi review. Khai E5 giữ quyền duyệt băm, lease và merge của chủ kho.

Môi trường Linux x86_64, Git 2.43.0, Python chạy ca 3.12.3, validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `fd3602e90cea4a93900b614feb4305fb`, sandbox `workspace-write`. Model phục vụ và effort chưa đo được từ receipt hiện có.

Checkout gốc giữ nguyên HEAD, tree, index và nội dung tracked, untracked, ignored tại hai mốc quan sát. Commit T thử nghiệm được tạo trong scratch, không ký. Không đẩy ref ra ngoài, không cấp lease.

## D. Windows theo ADR-0060 M3

1. Packet không thuộc làn lưu trữ M8.
2. Diff mã B–T chạm `.claude/dev/**`, nên **Windows `required`**. Dừng tại bước này.

Classifier trên diff mã trả `required`, M9 trả `True`. Riêng diff nhánh đặc tả trả `not_required`, M9 trả `False`.

Chủ kho miễn CI Windows, phép đo trên máy Windows và full mutant audit. Chưa có SHA ứng viên thật để lập dòng miễn.

Verdict này duyệt đặc tả r3. Việc đóng băng vẫn cần chủ kho duyệt băm theo E5.

KET_LUAN: approve
