VERDICT: approve

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/e361c576/ket-qua.json). Lệnh `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>` trả **rc=0, HỢP LỆ**. Không có P0/P1/P2 mở; còn **C01 P3** về diễn đạt.

Review đặc tả tại HEAD `6b1dd9a6819684bfcea110149dc25a3cdc1b74a9`, tree `1bdf92e2a3245d631dc74ac442cda5cd2de1bc9c`. Băm đặc tả khớp yêu cầu. Reviewer: `codex / openai / codex_service / machine`. Checkout nguồn không có thay đổi quan sát được.

**Bảng lớp**

“Số chỗ” là số mục kiểm được liệt kê cùng vị trí nguồn trong [phạm vi review](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e361c576/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `don-dieu-quyen-don-toan-luot` | Cùng quan sát ⇒ cùng chuỗi việc hoặc đoạn đầu của chuỗi ấy. | 11 | C01 | Mở về diễn đạt | P3 |
| `neo-nguon-ref-may-chu` | Các chốt kiểm đúng nguồn Git trong phạm vi khai. | 8 | — | Sạch trong phạm vi kiểm | — |
| `neo-hop-dong-doi-tuong` | Neo đúng đối tượng, kiểu và namespace ref. | 7 | — | Sạch | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Phân biệt lỗi chốt, lỗi vô can và không chạy. | 14 | — | Sạch trong phạm vi kiểm | — |
| `tuong-thich-kho-hop-le` | Dạng kho hợp lệ ngoài hệ quả chủ ý giữ hành vi nền. | 9 | — | Linux sạch; Windows chưa đo | — |
| `kho-khong-doc-duoc-va-bien-nhan` | Chốt mới dừng toàn lượt, giữ đường xử lý lỗi gỡ clone. | 6 | — | Sạch | — |
| `pham-vi-tham-quyen-ke-thua` | Phạm vi, quyền và lịch sử lớp theo luật nguồn. | 8 | — | Sạch | — |

**Windows:** ADR-0060 M3 bước 1 không khớp vì không thuộc làn lưu trữ. Bước 2 khớp do đặc tả khai `windows: required`. Dừng tại bước 2: **required**; T5/T6 chưa đo.

**C01 — P3 — `don-dieu-quyen-don-toan-luot`**

[Đặc tả:29](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG-r1.md:29) đưa chốt 7 ngày vào nhóm có thể qua ngưỡng do các kiểm tra mới làm chậm.

Thực tế, `BienNhan` lấy giờ trước K1; chốt 7 ngày dùng lại `bn.d["luc_utc"]`, không đọc giờ hiện tại tại lúc xét nhánh. Xem [mốc biên nhận](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:116) và [chốt D6](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:401).

Đã dựng kho Git thật: biên nhận ở T, đầu nhánh còn thiếu một giây để đủ bảy ngày; sau tiền kiểm đồng hồ đã tới T+2 giây. Nền và ứng viên đều **giữ `D6.tuoi`, rc=0**. Đột biến đổi chốt sang đọc giờ hiện tại thì xoá nhánh. [Script](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e361c576/do_bien_7_ngay.py:8), [kết quả 3/3](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e361c576/bien-7-ngay.jsonl:1).

Đề xuất sửa tại §2: bỏ chốt 7 ngày khỏi danh sách đọc giờ muộn, nói rõ nó dùng mốc biên nhận lấy trước K1. Giữ nguyên runtime; đổi runtime để khớp câu hiện tại sẽ làm sai cách tính D6. Đây là sai lệch lời giải thích, không phải phản chứng đối với P đã thu hẹp.

**Đã kiểm và sạch**

- P với cùng giá trị quan sát: chưa tìm thấy phản chứng. Thu hẹp này được khai rõ; các ngưỡng ADR-0070 vẫn giữ nguyên.
- T4 tái lập đúng số công bố: **107 ca**, 179 lời gọi giống nhau, 28 dừng sớm, 93 lượt áp dụng thật, 299 quan sát xoá; **rc=0**, không vi phạm hoặc ca không đo được.
- T4a **9/9**, T4b **8/8**, đều **rc=0**.
- T1 nền: tám ca đỏ đúng tín hiệu chốt, `r2162i` xanh. **21/21 đột biến mới** bị giết đúng lý do; **8/8 tự kiểm mới** ra `TIN_DUNG_GIA`.
- Bảy dạng kho hợp lệ chạy cặp nền/ứng viên và 24 biến thể ref riêng của worktree đều đạt.
- Diff đúng hai tệp, **+281/−1**; riêng mã công cụ **+60/−0**. Classifier trả `sensitive`.
- `diff --check`, Ruff F không cache, `doctrine-scan`, `adr-song`: **rc=0**.
- §8 và số đếm kế thừa §9 phù hợp ADR-0067, ADR-0069 Q3/Q4. Kiểm tra mới nằm ngoài khối bắt lỗi gỡ clone của #2161.

Lệnh, mã thoát, môi trường và bằng chứng dương được ghi trong [bảng bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/e361c576/bang-chung.json:1).

**Không đo được**

- **Not_run:** 268 đột biến cũ, bảy tự kiểm cũ, T2 đầy đủ riêng, Windows T5/T6, CI và Ruff pin/probe.
- **Skipped:** không chủ động bỏ ca; harness không xuất bảng skipped đầy đủ.
- **Failed ngoài đột biến chủ ý:** không có.
- Chưa đo UNC/`subst`, authority GitHub và model phục vụ bằng chứng độc lập.
- T4 so trạng thái bằng tập và biên nhận chiếu bốn trường; thứ tự/prefix được kiểm thêm qua diff và luồng điều khiển, không suy chỉ từ tổng T4.

KET_LUAN: approve
