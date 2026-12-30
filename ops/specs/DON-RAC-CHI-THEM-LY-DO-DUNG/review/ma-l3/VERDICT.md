VERDICT: approve

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/e8bdc01f/ket-qua.json). Bộ kiểm `packet_loop.py kiem-verdict … --truoc …/ma-2.json` trả **rc=0, HỢP LỆ**. Không có finding P0–P3 mở.

SHA đã review: `287fb35560af55962bd53a344800e33770422dfb`  
Tree: `2dd9be803ffdd86dee580ca05d32c10f1bd5721c`  
Nền: `9dbca2751c5aef61d3ad2f127313a064a1f289ab`

Đặc tả r2 khớp băm `9eef2794ff736b0759a6de0a6992fa35304f059a658c554d1839b04b86c5c05f`. Reviewer: `codex / openai / codex_service / machine`; môi trường Linux, Python 3.13.18, Git 2.43.0.

**Windows theo ADR-0060 M3:** bước 1 không khớp vì đây là thay đổi mã; bước 2 khớp vì đặc tả khai `windows: required`. Dừng ở bước 2: **required**. Windows chưa chạy, không được coi là xanh.

**Bảng lớp**

“Số chỗ” đếm các mục kiểm liệt kê trong [phạm vi review](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e8bdc01f/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `don-dieu-quyen-don-toan-luot` | Cùng quan sát ⇒ cùng chuỗi việc hoặc đoạn đầu | 12 | — | Sạch trong phạm vi P | — |
| `neo-nguon-ref-may-chu` | K1–K5, K8 hỏi đúng nguồn Git | 8 | — | Sạch | — |
| `neo-hop-dong-doi-tuong` | Kiểm đúng SHA, kiểu và namespace ref | 7 | — | Sạch | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Đột biến chết vì vi phạm cần đo | 14 | C02 đã đóng | Sạch | — |
| `tuong-thich-kho-hop-le` | Nhận diện đúng các dạng kho | 8 | — | Linux đạt; Windows chưa đo | — |
| `kho-khong-doc-duoc-va-bien-nhan` | Lỗi chốt dừng lượt, không tiếp tục dọn | 7 | — | Sạch theo hợp đồng | — |
| `pham-vi-tham-quyen-ke-thua` | Đúng SHA, spec, phạm vi và lịch sử | 6 | — | Khớp assignment; giới hạn bên dưới | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

Hai lượt review mã trước đều approve, không có finding. Vì vậy `doi_chieu` trong JSON là `[]`.

**C02 của lượt đặc tả 2 — ĐÃ VÁ THẬT.** Tại [ops/don_rac_test.py:1387](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac_test.py:1387), kiểm thông báo đã được chuyển sau các fixture và bỏ phụ thuộc câu lỗi nguyên văn:

- Đột biến bỏ K2 chết tại fixture `thu_muc` vì **fetch ghi vào ref của kho khác**.
- Đối chứng chỉ đổi cách diễn đạt thông báo K2 vẫn xanh.
- Ba fixture, kiểm rc, tên gương và hướng dựng lại đều còn.

Ba ca cùng lớp cũng đạt đúng nguyên nhân: bỏ K1 chết tại `GIT_INDEX_FILE` vì lượt không dừng; giữ nhánh rồi đi tiếp chết tại tình huống `che`; bỏ K4 chết vì xoá nhánh của kho chứa `--kho`. Bằng chứng ở [targeted.log:18](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e8bdc01f/targeted.log:18) và [probes.log:44](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e8bdc01f/probes.log:44).

**Đã kiểm và sạch**

- K5–K7 chỉ chạy khi `p_goc` có giá trị tại [ops/don_rac.py:908](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:908). Hai đường gỡ clone/worktree đều qua điểm này; xoá thư mục thường và sao lưu cũ thuộc ngoại lệ đã khai.
- Mã công cụ **+59/−0**; không sửa lời gọi cũ. Các lệnh Git mới không ghi hoặc làm mới index trong các phép đo đã chạy.
- **17/17 ca chọn lọc**, gồm chín ca `r2162*`, bảy ca `m18*` và `y04`; **21/21 đột biến** đúng hạng; **8/8 đối chứng** trả `TIN_DUNG_GIA`. Runner **rc=0**.
- **52/52 phép kiểm độc lập** đạt: đường dẫn Unicode, gitdir tách rời, worktree, symlink Linux, tag/tree/blob, ba namespace ref riêng, commit tổ tiên và lỗi I/O.
- T4 chọn lọc **3/3 ca**: **12 lời gọi giống nhau, 2 dừng sớm**, 9 lượt áp dụng thật; không vi phạm hoặc ca không đo được. Runner **rc=0**. [Chi tiết](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e8bdc01f/t4-selected.json:1).
- `diff --check`, Ruff F, `doctrine-scan`, `adr-song` đều **rc=0**. [Lệnh và kết quả riêng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e8bdc01f/checks.json:1).
- HEAD/tree, diff và danh sách trạng thái đầu/cuối không có delta quan sát được.

Lỗi `samefile`, đọc HEAD, giải mã và thư mục biến mất được tiêm đều cho **rc=1**, không biên nhận, hai thư mục còn nguyên. Đây là đường tự sập mà đặc tả §2 chấp nhận; không coi rc=1 là `Dung(3)`.

**Không đo được**

- **Not_run:** bộ ca đầy đủ, selftest đầy đủ, 305 đột biến cũ, bảy tự kiểm cũ, T4 đầy đủ, T4a/T4b, Windows T5/T6, CI và Ruff pin/probe. Theo ADR-0072, các mục này chưa chạy không phải finding tại lượt review.
- Chưa đo Windows native: hoa/thường, dấu phân cách, 8.3, junction, đường dài, UNC/`subst`.
- Chưa xác minh độc lập lease/authority live hoặc model/effort phục vụ. Snapshot không chứng minh mọi thời điểm giữa hai lần đo.
- **Failed ngoài dự kiến: 0. Skipped chủ động: 0.**

KET_LUAN: approve
