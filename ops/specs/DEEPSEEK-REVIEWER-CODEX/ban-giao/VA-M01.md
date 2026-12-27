# Phần vá M01 còn lại (executor, g2)

Chỉ sửa `.claude/dev/packet_loop_test.py`.

## Hai cơ chế còn hở
1. Codex: `case_ds1899_nc_ho` nhận mọi TypeError có chữ `unhashable` làm giá trị sai hợp đồng, ở MỌI hàng. Đổi phép tra trong `_nc_hop_le` thành tra dict thì họ `claude` hợp lệ ném `unhashable type: 'dict'` và vẫn ra GIET.
2. Phiên điều phối đo thêm: nhiều chỗ trong packet_loop.py bắt `except Exception` (hay bắt TypeError, KeyError...) rồi trả mã thoát hợp lệ kèm tên kiểu ngoại lệ trong thông báo. Ví dụ KeyError trong `_bieu_dien_duong` thành rc 7 với `I2(Đ): KHÔNG_XÁC_ĐỊNH khi quét lease toàn kho: KeyError: 'cai'`, và bốn ca ds1899 ra GIET. Chốt hiện có chỉ bắt dạng `state hỏng (`.

## Vá
A. `_ds_kiem_ket_qua`: thay luật riêng cho `state hỏng (` bằng một luật chung. Dựng tập tên một lần từ module `builtins`: mọi lớp con của Exception, trừ chính `Exception`, trừ ValueError và các lớp con của nó, trừ các lớp Warning. Nếu stdout hay stderr chứa một tên trong tập ấy như một từ trọn vẹn thì ném `CliSapDo`. ValueError giữ nguyên là đường từ chối có chủ đích. Bỏ `_DS_LOI_VALUE` nếu nó thành thừa.
B. `case_ds1899_nc_ho`: chỉ hàng `['gemini']` được nhận TypeError, và chỉ khi thông báo đúng bằng `unhashable type: 'list'`; mọi hàng khác để ngoại lệ ném tiếp. Đột biến `ds_nc_bam_ho` vẫn phải ra GIET.
C. `case_ds1899_tu_kiem_sap`: thêm probe thật trên bản sao, đòi TIN_DUNG_GIA kèm thông báo đúng của lỗi đã cài:
   - `_nc_hop_le` ném `TypeError` với thông báo `unhashable type: 'dict'`, và một bản ném `unhashable type: 'list'`, chạy `case_ds1899_nc_ho`;
   - `_bieu_dien_duong` ném KeyError, chạy `case_ds1899_begin`.
   Giữ các probe cũ. Nếu probe cũ thay được bằng probe mới mà không mất đường nào thì gộp cho gọn.
D. Đột biến `t1992_*`: cập nhật mỏ neo theo mã mới; phải có đột biến gỡ luật chung ở A, đột biến thu luật A về chỉ `state hỏng (`, và đột biến bỏ giới hạn hàng ở B. Mỗi cái làm `ds1899_tu_kiem_sap` đỏ bằng `ChotDs`. Mỏ neo ghép bằng dấu cộng, khớp đúng một chỗ.
E. Rà mọi `except` còn lại trong vùng DeepSeek của tệp test (từ khoảng dòng 21330 tới cuối): chỗ nào biến ngoại lệ thành `ChotDs` mà không phải khẳng định của test thì sửa.

Đo đã có trên `437146f`: cài lỗi vào 63 hàm mà ca ds1899 chạm tới (`cham.txt`), mỗi hàm KeyError và TypeError `unhashable type: 'dict'`, 126 lượt. 9 lượt ra GIET sai: `_bieu_dien_duong`, `_chuan_duong`, `_dich_trong_cay`, `_ds_duong` (cả hai kiểu, cơ chế 2) và `_nc_hop_le` (kiểu UH, cơ chế 1). Mọi đột biến ds* và t1992_* vẫn phải giữ nguyên tác dụng.

Giới hạn: tăng ròng không quá 30 dòng; packet đang thêm 397 dòng, trần 450. Không đổi hành vi ca ngoài họ ds1899, không bớt đích, không xoá đột biến ds*, không nới chốt.
