## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `81ef06ebfe6b213b0c702d277591a5bac809db85`.

| Finding | Phân loại | Bằng chứng tự đo trên r2 |
|---|---|---|
| F01 | **ĐÃ VÁ THẬT** | Chạy lại bốn phản chứng cũ, không còn lần nào được tính giết. Ba trường hợp sửa hoặc xóa ca thật cho `VẪN XANH`, trường hợp `_nem2181` sập cho `TÍN DỤNG GIẢ`. Bộ chia mảnh trả rc 1. Cả 17 đột biến mới đều bị giết trong A2. |
| F02 | **VÁ SINH LỖI MỚI** | A2 đã bác đúng phản chứng lặp ID thay ID thiếu, cả trong lượt chạy thu nhỏ và trên log thật. Tuy nhiên, A3 mới vẫn có thể báo đạt khi hai kiểu lỗi giàn không được thử. |

**Yêu cầu sửa.** Còn một finding P2 thuộc lớp `nghiem-thu-ket-qua-chay`.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv81/runs/165518c7/ket-qua.json). Validator `kiem-verdict` với `--truoc` trả **HỢP LỆ**, rc 0.

## A. Bảng finding

Quy ước `Spec` là `ops/specs/wp2181-r2.md`, `Test` là `.claude/dev/packet_loop_test.py` trên T.

| ID | Mức | class_slug | Tệp và dòng | Sai gì và cách vá |
|---|---|---|---|---|
| F02 | P2 | `nghiem-thu-ket-qua-chay` | Spec:105,188–203,213–216 · Test:12812,23570–23572 | A3 khẳng định kiểm đúng lý do của từng lỗi giàn nhưng chấp nhận hai cặp lý do thay thế nhau. Cần giữ dấu hiệu phân biệt nguyên nhân trong thông báo và kiểm dấu hiệu ấy theo từng ID. |

### Phản chứng F02

Tôi thay dữ liệu trả về của `_Pha.items()` ở lượt đầu trong bộ nhớ, giữ nguyên tên từng đột biến, giữ nguyên phép so của A3.

| ID được báo | Thân đột biến thực chạy thay thế |
|---|---|
| `thu_gian_sap` | `thu_gian_boqua` |
| `thu_gian_chi_dot_bien` | `thu_gian_khong_do` |

Kết quả thực tế vẫn là:

```text
A3: ĐẠT, đúng cột T · 11 dòng · rc 1
```

Khối shell trả rc 0. Chỉ **5/7 kiểu lỗi giàn** thực sự được thử.

Có hai nguyên nhân cụ thể:

- `thu_gian_boqua` và `thu_gian_sap` cùng được kiểm tới tiền tố `ca giả không cho kết cục đã khai:   ĐỎ  `. Ngay cả khi dòng của `thu_gian_sap` ghi rõ `BỎ QUA không có OSError`, A3 vẫn nhận.
- `thu_gian_khong_do` và `thu_gian_chi_dot_bien` cùng được kiểm tới `nền: 5/5 `. Giới hạn 200 ký tự của thông báo làm mất phần nguyên nhân nằm sau đó. Hai dòng thật giống nhau khi loại tên đột biến.

Tôi kiểm chéo toàn bộ 110 cách thay một dòng bằng kết quả của ID khác trên T, giữ tên dòng nhận. Có đúng bốn cách lọt, thuộc hai cặp trên. Xóa bất kỳ dòng nào đều bị bác.

**Cách đóng lớp:** đưa nguyên nhân riêng của lỗi lồng lên đầu thông báo trước khi cắt độ dài, rồi so nguyên nhân theo từng ID. Chạy lại A3 nguyên văn và các phản chứng tráo nguyên nhân. Cả bốn cách tráo phải bị bác.

Finding này thuộc phép nghiệm thu A3. Tôi không yêu cầu thay đổi cách chấm thuộc #2065.

## B. Bảng lớp

Nguồn lượt 2 là `3e48295188354f4b02e973fda14b868f36340a63`. Đã nối lịch sử với ba verdict wp2176 tại `27a5c7ac3bf3a6b91d76968452ca9ef0dde08229`.

| class_slug | Finding mở | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | — | — | Đóng | Bốn phản chứng F01 cũ hết cấp tín dụng sai, bảy lỗi giàn và 17 đột biến mới đạt kết quả dự kiến. |
| `nghiem-thu-ket-qua-chay` | F02 | P2 | Mở | A2 đã bác thiếu/lặp ID. A3 còn phải bác bốn cách tráo nguyên nhân. |

**Hội tụ 1/2 lớp, tức 50%.** Không có slug mới.

Theo ADR-0069 Q3–Q4, lớp `nghiem-thu-ket-qua-chay` xuất hiện lần thứ tư tính cả lịch sử kế thừa. Cần mục sổ `xet_lai_cach_lam` mới neo lượt này trước khi tiếp tục vá. Chưa chạm lần thứ năm.

## C. Đã đo và giới hạn

### Định danh

| Đối tượng | Git OID |
|---|---|
| Reviewed SHA | `3e48295188354f4b02e973fda14b868f36340a63` |
| Reviewed tree | `ceacf6c5cbcf250df7868f9c289a5f5184768753` |
| B | `6504f7156defc7ff10f3270a222bd521b6aab081` |
| T trong scratch | `a3fcab9d9e3736e38df3e548e623bf64c51c026f` |
| T tree | `8be35e9db7eee4b749ccf268e91ff4ad8925f2a2` |

Hai SHA-256 khớp cả blob Git và bản tại checkout.

- Spec `e1448cdca16d9a1b297a50b0552b0caedc4d81050e0e4cd3e77e15467edad935`
- Patch `04f6629be7444fbb3406720ba170f8d999c43d9e9bb4215c41c962e288c98bc3`

### Kết quả kiểm

| Trạng thái | Phép kiểm | Bằng chứng |
|---|---|---|
| `passed` | `git apply --index` và `git diff --check B T` | rc 0, đúng một tệp, +275/−32, đúng hai blob đã khai. |
| `passed` | A2 nguyên văn | rc 0, 87/87 ca, bỏ qua 0, đủ 56 ID đột biến, 5 phút 21 giây. |
| `passed` | A3 nguyên văn trên B và T | Hai khối shell rc 0, lần lượt 4 và 11 dòng đúng cột, bộ chia mảnh rc 1. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` t100–t103 | Cả bốn lệnh rc 0. |
| `passed` | `.claude/dev/idiom_py_test.py` | rc 0, `TỔNG: ĐẠT`. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | Kiểm cấu trúc bảng đột biến | 2.418 mục, gồm 129 module nhắm test nạp được. Không thiếu tên đích hay đối chứng. |
| `failed` | Phản chứng nghiệm thu A3 | Hai thân đột biến bị thay thế nhưng vẫn báo đạt. |
| `failed` | Hai đột biến #2177 | Cùng chữ ký `VẪN XANH`, rc 1 qua ba lượt mỗi bên B và T. |
| `skipped` | Ca root trên nền giả từ chối tên chứa xuống dòng | `BO_QUA` có `PermissionError`, ca tự kiểm vẫn xanh. |
| `not_run` | Windows thật, full mutant audit, trọn sổ ca, trọn bảng đột biến, launcher_test, selftest | Theo phạm vi giao việc. |
| `not_measured` | CI PR, CI hậu merge, GitHub trực tuyến và lời miễn neo SHA thật | Review offline trước thi công. |

`git diff --check B HEAD` trên nhánh đặc tả trả rc 2 tại bốn dòng ngữ cảnh trống của patch, dòng 43, 44, 113 và 128. Với cấu hình whitespace của `ci_duong_nhanh.py`, rc 0.

### G1, G2 và năm ca mới

Chưa tìm thấy đường cấp tín dụng sai trực tiếp trong phạm vi G1 và G2 trên T.

- `cham2181_cham` thực hiện 14.736 phép so.
- `cham2181_boqua` thực hiện 432 lượt quan sát trên hai nền giả, có và không có bộ lọc.
- Các đột biến tự dựng vào bốn hàm khóa, đường truyền `chi_chay` và nguồn đối chứng bổ sung đều bị bắt.

Hai cách hỏng sống sót qua cả năm ca là `main()` bỏ qua rc và `_doi_chung_khac_ho` trả rỗng khi có trên hai ca đích. Cả hai đã được khai trong mục Giới hạn. Không mở finding riêng.

### Ba đột biến đổi màu

Đã dựng cây trung gian chỉ áp G1 và G2. Ba tên đều đạt trên B, đỏ trên cây trung gian và đạt lại trên T.

| Đột biến | Cây trung gian | Bằng chứng giữ ý định trên T |
|---|---|---|
| `bien_nhan_root_xuong_dong_tha_vo_dieu_kien` | Tín dụng giả | `Chot2181` bắt đúng ca root tự tha. |
| `t822_m6_boqua_rua_sap` | `VẪN XANH` | `skip_oserror` bắt đúng việc rửa crash thành bỏ qua. |
| `t2114_bo_boqua` | Mất mỏ neo | `ChotDs` phát hiện sai hạng từ tín dụng giả thành giết. |

Cả ba giữ được ý định đo ban đầu. Chưa xác minh bằng thực thi toàn bảng rằng **chỉ** ba tên này đổi màu.

### Quy trình và lời miễn

- Classifier trả `sensitive`. YAML đọc đúng `mission_issue: 2181`, revision 2, generation 1. `_spec_merge` qua với metadata thử nghiệm.
- Hai OID ADR-0053 và ADR-0055 qua kiểm introduction, parent và first-parent trên snapshot không shallow. Dòng ADR-0069 hợp lệ. Đây là lượt 1/2 của r2.
- K6 và K7 trả rc 12 khi miễn sai SHA, rc 0 khi cùng neo đúng H.
- D2 với CI master thất bại trả rc 12 khi chỉ miễn K6/K7 hoặc miễn D2 neo H. Miễn D2 neo M mới trả rc 0.
- Phạm vi lời miễn phù hợp chỉ thị. Khi ghi miễn thật vẫn phải bổ sung lý do, phạm vi, hạn và điều kiện thay thế theo §10.2.3.
- Snapshot 579 ref còn lease wp2188 cũ. Dùng bản rút hạn tại `96e183d0cbacc0bc847e3f31032860eb851665e6` trong scratch cho `NGƯỜI_GIỮ 0`, rc 0. Cần đo lại trước cấp lease.

Môi trường Linux, Git 2.43.0, Python chạy ca 3.12.3, Python validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `165518c757cb4932934a3c0bbff2b762`, sandbox `workspace-write`. Model phục vụ và effort chưa đo được từ receipt hiện có.

Checkout gốc giữ nguyên HEAD, tree, index và nội dung tracked, untracked, ignored tại hai mốc quan sát. Không đẩy ref ra ngoài, không sửa kho gốc, không cấp lease.

## D. Windows theo ADR-0060 M3

1. Packet không thuộc làn lưu trữ M8.
2. Diff mã B–T chạm `.claude/dev/**`, nên **Windows `required`**. Dừng tại bước này.

Classifier trên diff mã trả `required`, M9 trả `True`. Riêng diff nhánh đặc tả trả `not_required` và M9 `False`.

Chủ kho miễn CI Windows, phép đo trên máy Windows và full mutant audit. Chưa có SHA ứng viên thật để lập dòng miễn.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE** vì còn F02 mức P2 mở và chưa có phê duyệt E5.

KET_LUAN: changes_requested
