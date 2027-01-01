Reviewed head: 3199af67222d55d6c57221cabbfb4052eb7faa93

**Yêu cầu sửa đặc tả r1.** Có 9 finding thuộc 9 lớp, gồm 2 P1, 6 P2 và 1 P3.

Tree `ad0546b12f7606b589c94d71d804a5e32aca0251`. SHA-256 đặc tả và bản vá khớp. Worktree sạch.

## A. Bảng finding

| ID | Mức | class_slug | Tệp:dòng | Phản chứng và hướng vá |
|---|---|---|---|---|
| F01 | P1 | `goc-diff` | `ops/cong_cu_chon.py:45`, `ci.yml:685,744` | Dựng Git thật, base sự kiện có `dich.py=y`, base tiến rồi hoàn tác thành `x`, PR đưa lại `y` và sửa tài liệu. Diff từ SHA sự kiện chỉ thấy tài liệu, cho nghỉ rc 0. Diff từ cha thứ nhất thấy `dich.py`, gọi đủ. `ngu_canh_merge` xác nhận cặp cha hợp lệ. Dùng cha thứ nhất đã kiểm cho PR, kiểm quan hệ tổ tiên cho push. |
| F02 | P2 | `phu-thuoc-thuc` | `cong_cu_chon.py:33–50`, `cong_cu_test.py:94,328` | Thêm `ops/lease_publish_test/__init__.py` rỗng, bộ chọn cho nghỉ. Đo riêng `t5_thoat_som` chuyển từ `giet_that` sang `tin_dung_gia` do Python nạp package khác. Ca nền cũng bắt được trường hợp này. Đích symlink đổi gián tiếp cũng lọt kho mẫu. Kiểm nguồn module thực và loại tệp, khai giới hạn tại §7. |
| F03 | P1 | `nguon-phieu` | `cong_cu_chon.py:53–61,76–86`, `ci.yml:705–738` | Tám phiếu run 142/attempt 1 được gom rc 0 với 142/2 và 143/1. Gom nhận cả symlink tới phiếu cũ. Điều kiện job không xét kết luận mảnh. Neo run/attempt, từ chối symlink, kiểm kết quả job nguồn và quy định chạy lại đồng bộ. |
| F04 | P2 | `che-do-nghi` | `cong_cu_chon.py:75–98` | Đủ phiếu vẫn rc 0 với `duong_nhanh`, chế độ lạ hoặc rỗng. Mảnh nghỉ nhận đồng thời `BAN_KINH=manh` và `MANH=3/8`, trái `_doc_che_do` dòng 8473. Bảng rỗng cũng ghi phiếu nghỉ 0. Kiểm tổ hợp cấu hình trước khi cấp hoặc nhận phiếu. |
| F05 | P2 | `doi-chieu-log` | `ops/danh_gia_gate.py:26–30,124–140` | Job Ubuntu 0 nhận `MẢNH NGHỈ 7/8`, job Windows nhận dòng nghỉ, gom nhận 1 đột biến, đều `passed`. Đối chiếu OS, chỉ số mảnh và tổng với bằng chứng cùng lượt. |
| F06 | P2 | `phu-bang-tuan` | `packet-loop-dot-bien.yml:49–92`, `cong_cu_chon_test.py:218–222` | Giả lập không tạo được symlink cho bảng 496 thay vì 499. Ghép mảnh 0 bảng này với bảy mảnh thường thiếu hai tên. Đổi cron thành hằng năm và bỏ dispatch, c09 vẫn đạt. Ghim lịch, trigger và kiểm tổng cùng định danh bảng ở từng mảnh. |
| F07 | P2 | `ngoai-le-gate` | Đặc tả:112–116, `packet_loop.py:4289–4296` | K2b đúng như mô tả nhưng `du` trả về trước cả `--siet-g5-du`. §7 cũng thiếu ngoại lệ fallback full cho đường dẫn lạ, workflow, EOL và điều kiện shadow của protocol §10.1. Ghi rõ để chủ kho duyệt hoặc giữ các chốt này. |
| F08 | P2 | `goi-tay-day-du` | Đặc tả:44,131, `ci.yml:79–85,630` | Dispatch mặc định trên nhánh chỉ sửa `ops/specs/example.md` cho `duong_nhanh`, bỏ tám mảnh. `windows-only` cũng không đo bán kính. Hướng dẫn gọi `day_du` cùng `windows-and-ubuntu`. |
| F09 | P3 | `mau-lich-su` | Đặc tả:36,106 | Đo lại 138 merge bằng `phan_loai` cho push được 9 nhanh, 129 đầy đủ, 14 chạm vùng. Công bố cách đếm 13/125 hoặc sửa dự báo thành 115/129. |

## B. Bảng lớp

Nguồn chung là lượt `dac_ta/1` trên SHA đầu báo cáo. Mỗi lớp áp dụng cách vá cùng dòng ở bảng A.

| class_slug | Finding | Trạng thái | Cao nhất mở |
|---|---|---|---|
| goc-diff | F01 | mo | P1 |
| phu-thuoc-thuc | F02 | mo | P2 |
| nguon-phieu | F03 | mo | P1 |
| che-do-nghi | F04 | mo | P2 |
| doi-chieu-log | F05 | mo | P2 |
| phu-bang-tuan | F06 | mo | P2 |
| ngoai-le-gate | F07 | mo | P2 |
| goi-tay-day-du | F08 | mo | P2 |
| mau-lich-su | F09 | mo | P3 |

## C. Bằng chứng

**Passed**, Linux, Python 3.13.18, rc 0:

- `python3 ops/cong_cu_chon_test.py` đạt 9/9, 40/40.
- `python3 ops/danh_gia_gate_test.py` đạt 29/29, 34/34.
- `python3 ops/ci_duong_nhanh_test.py --mot-ca …` đạt y04, y13, t114.
- Bảng thật 61 ca, 499 đột biến, 11 tệp. Phân hoạch 3×63 + 5×62. Tiêm một bản ghi sống vào từng mảnh đều sinh lỗi và không ghi phiếu.

**Failed:** các phản chứng trên. Ba đột biến bỏ `goc`, cố định băm vùng, đổi `so_manh` thành 7 đều sống qua chín ca.

Biểu thức gốc lần lượt trả `base.sha`, rỗng, `before`, rỗng cho PR mặc định, PR nhánh khác, push, dispatch. Đổi tên và gitlink thay trực tiếp tệp vùng kích hoạt chạy đủ.

**Skipped:** không có phép thử đã gọi bị bỏ. **Not_run:** ba bộ toàn phần bị giới hạn, Actions thật, Windows. Chưa đo vận chuyển artifact xuyên attempt trên GitHub.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`.

## D. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`, chốt **required**. Miễn theo đặc tả là quyết định riêng.

Đã ghi đúng `ket-qua.json`. `python3 .claude/dev/packet_loop.py kiem-verdict` trả **HỢP LỆ**, rc 0.

KET_LUAN: changes_requested
