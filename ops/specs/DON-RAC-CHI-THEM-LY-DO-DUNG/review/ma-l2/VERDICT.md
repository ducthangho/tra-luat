VERDICT: approve

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/960c6327/ket-qua.json). `packet_loop.py kiem-verdict`, kèm `--truoc` trỏ bản ghi mã lượt 1, trả **rc=0 — HỢP LỆ**.

- SHA đã review: `4f0016ba2ea4aaa8d56bbdb3e829f5ac1bdb782c`
- Tree: `0dc4509ee8e60a1258ab3c3181270e18da81cc82`
- Nền diff: `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`
- Đặc tả r1/g1: băm khớp `9ceb0129528de083a06b0b3a1a73a9f8849400c33aff03fc8de74f1f927e9b8a`.
- Reviewer: `codex`, họ `openai`; runtime khai `openai_codex / codex_cli / machine`. Linux, Python 3.13.18, Git 2.43.0; model/effort thực phục vụ không đo độc lập.

**Windows — required.** Theo thứ tự ADR-0060 M3: bước 1 không khớp vì đây không phải làn lưu trữ; bước 2 khớp vì đặc tả khai `windows: required`, đồng thời diff thêm dòng mã chứa `encoding=`. Dừng phân loại tại bước 2. Không kết luận T5/T6 đã đạt.

**Bảng lớp**

“Số chỗ” tính theo chốt, vị trí gọi hoặc nhóm ca được nêu; trạng thái sạch giới hạn trong phạm vi đã kiểm.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `moi-truong-git` | K1 chặn đúng tập biến trước xử lý lệnh | 1 vị trí gọi, 1 helper | — | Sạch | — |
| `neo-thu-muc-git` | K2/K4/K5 xác minh đúng gitdir và gốc cây | 3 chốt, 2 helper | — | Sạch trên Linux | — |
| `neo-nguon-ref-may-chu` | K3 kiểm namespace/HEAD/grafts; K8 hỏi gương | 4 điều kiện | — | Sạch | — |
| `neo-hop-dong-doi-tuong` | K6/K7 kiểm đúng đối tượng và lịch sử | 2 nhánh xử lý, 3 namespace riêng, 4 kiểu đối tượng | — | Sạch | — |
| `don-dieu-quyen-don-toan-luot` | Chốt mới chỉ cho tiếp tục hoặc dừng toàn lượt | 5 vị trí tích hợp | — | Sạch trong phạm vi P | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Phân biệt lỗi chốt và lỗi vô can | 9 ca mới, 21 đột biến, 8 tự kiểm, 9 phép thử T4a | — | Sạch trong phạm vi đo | — |
| `kiem-tra-chi-doc-va-loi-dung` | Phép đọc mới không ghi index/ref; lỗi không tiếp tục dọn | 5 helper và K8 | — | Sạch | — |
| `duong-dan-da-nen` | So danh tính bằng `samefile` | 2 vị trí gọi | — | Linux đạt; Windows chưa đo | — |
| `tuong-tac-merge-master` | Merge giữ nguyên packet và các điểm nối còn hoạt động | 5 tệp master, 3 điểm nối CI/cổng | — | Sạch trong phạm vi kiểm | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

[Bản ghi mã lượt 1](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/19e4768b/ket-qua.json) là `approve`, không có finding. Đã tự xác nhận hai blob trùng giữa lượt 1 và SHA mới:

- `ops/don_rac.py`: `7cbd4ec5c3f86a0b09cadeaab5bf99d24dd98279`
- `ops/don_rac_test.py`: `2d1fea8f9590c8451eb3c6dfaada5162e1411e43`

**C01 — CHƯA VÁ tại blob đặc tả đóng băng; không lặp lại trong mã/test được review.** Chính xác, C01 nói về chốt **bảy ngày của nhánh**: nó dùng `bn.d["luc_utc"]` lấy trước K1, không đọc lại đồng hồ khi xét nhánh. Xem [don_rac.py:151](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:151), [don_rac.py:439](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:439). Thư mục thường dùng ngưỡng **24 giờ** tại [don_rac.py:564](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:564). Phần sửa `y04` chỉ dọn ref thay thế của lượt trước tại [don_rac_test.py:881](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac_test.py:881). Không phát sinh finding mã từ C01.

**Findings:** Không ghi nhận finding mã P0–P3.

**Đã kiểm và sạch**

Diff so với master đúng hai tệp, **+281/−1**; riêng runtime **+60/−0**. Năm tệp mang từ master trùng nguyên byte với nền được giao. Các chốt nằm đúng thứ tự, trước sao lưu/gỡ, và ngoài khối bắt lỗi gỡ thư mục: [don_rac.py:803](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:803), [don_rac.py:930](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:930).

| Lệnh/phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `run_targeted.py KHO` | 0 | 23/23 ca, gồm chín ca mới; 21/21 đột biến; 8/8 tự kiểm |
| `do_don_dieu.py OPS MA_NEN REGEX` | 0 | 32 ca; 58 lời gọi giống nền, 28 dừng sớm; 33 lượt áp dụng; 0 vi phạm, 0 không đo được |
| `do_don_dieu_thu.py OPS MA_NEN` | 0 | T4a đạt 9/9 |
| `do_bien_gio.py OPS MA_NEN` | 0 | T4b đạt 8/8 |
| `probes.py KHO` | 0 | 30/30 phép thử độc lập |
| `check_integration.py KHO` | 0 | 31/31 kiểm tra, gồm 18 ca D5/CI và ba ca CI mới |
| Phép thử độc lập K2 | 0 | Ba dạng gương; hai dạng `.git` thực sự ghi nhầm ref khi bỏ K2, được ứng viên chặn |
| `git diff --check`; Ruff F; `doctrine-scan`; `adr-song` | 0 | Sạch; Ruff 0.17.8; 21 tệp doctrine; 72 ADR khớp bảng |

Với tip master cố định từ assignment, chốt phiên bản workflow nhận SHA mới (**rc=0**) và bác SHA cũ (**rc=12**) đúng lý do. Định tuyến CI cho diff thực tế vẫn là `day_du`.

Đã đo index/ref không đổi sau các phép kiểm mới. Khi tiêm `OSError` hoặc `UnicodeDecodeError` tại chốt, tiến trình thoát **rc=1**, không ghi biên nhận và giữ các thư mục chưa xử lý; phù hợp nhánh tự sập đã khai trong đặc tả.

Lệnh đầy đủ, mã thoát và log ở [evidence.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-960c6327/evidence.json). Có một lần probe ban đầu **failed** do fixture tự fetch thêm tag; đã sửa fixture bằng `--no-tags`, lưu log lỗi và chạy lại đạt. Không sửa mã trong checkout. HEAD/tree, index và trạng thái Git đầu/cuối khớp.

**Không đo được**

- **not_run:** Windows native, chữ hoa/thường, tên 8.3, junction, UNC/`subst`; CI từ xa trên SHA mới.
- **not_run:** selftest và toàn bộ suite nặng trên SHA mới. Số đo lượt trước không được ghi thành kết quả chạy mới.
- **skipped:** không có ca nào trong các nhóm đã chọn.
- Không kiểm nội dung thư mục ignored `.codex` có sẵn; snapshot đầu/cuối không chứng minh mọi thao tác trung gian.

KET_LUAN: approve
