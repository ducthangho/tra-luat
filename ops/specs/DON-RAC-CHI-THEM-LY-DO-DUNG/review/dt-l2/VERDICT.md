VERDICT: approve

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/94433a84/ket-qua.json). Lệnh `packet_loop.py kiem-verdict … --truoc …/dac_ta-1.json` trả **rc=0, HỢP LỆ**. Không có P0/P1/P2 mở; còn **C02 P3 trong bản thử**.

Review tại HEAD `27cb69797e28a1b3a9539847156e35a90391acb3`, tree `3f7e09997b6501e526186782e63ae4b808ee790b`; mã nền đúng `9dbca2751c5aef61d3ad2f127313a064a1f289ab`. Băm đặc tả khớp yêu cầu. Reviewer: `codex / openai / codex_service / machine`. Không có thay đổi quan sát được trong checkout nguồn.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

**C01 — ĐÃ VÁ THẬT.** [Đặc tả:31](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG-r2.md:31) mô tả đúng: chốt 7 ngày và 15 ngày dùng giờ đầu lượt.

Đã tự dựng kho Git thật và đo **6/6**: nền và bản thử đều giữ khi giờ biên nhận chưa đủ hạn, dù đồng hồ sau tiền kiểm đã vượt ngưỡng; hai đột biến đọc giờ muộn đều xoá. [Script](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/94433a84/probe_clock.py:1), [kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/94433a84/clock.log:1).

**Bảng lớp**

“Số chỗ” đếm các mục kiểm có dẫn nguồn trong [phạm vi review](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/94433a84/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `don-dieu-quyen-don-toan-luot` | Cùng quan sát ⇒ cùng chuỗi việc hoặc đoạn đầu của nó. | 14 | C01 đã đóng | Sạch trong phạm vi P | — |
| `neo-nguon-ref-may-chu` | K1–K5, K8 kiểm đúng nguồn Git đã khai. | 9 | — | Sạch | — |
| `neo-hop-dong-doi-tuong` | Neo đúng đối tượng, kiểu và namespace ref. | 8 | — | Sạch | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Ca đỏ phải chứng minh đúng vi phạm được đo. | 14 | C02 | Mở ở bản thử | P3 |
| `tuong-thich-kho-hop-le` | Dạng kho hợp lệ giữ hành vi ngoài các hệ quả đã khai. | 8 | — | Linux sạch; Windows chưa đo | — |
| `kho-khong-doc-duoc-va-bien-nhan` | Chốt mới dừng toàn lượt, giữ ranh giới xử lý lỗi cũ. | 7 | — | Sạch | — |
| `pham-vi-tham-quyen-ke-thua` | Phạm vi, quyền và lịch sử lớp theo luật nguồn. | 9 | — | Sạch | — |

**Windows theo ADR-0060 M3:** bước 1 không khớp vì không thuộc làn lưu trữ; bước 2 khớp vì đặc tả khai `windows: required`. Dừng tại bước 2: **required**. Đã đọc giàn Windows; T5/T6 vẫn **chưa đo**, không được coi là xanh.

**C02 — P3 — `oracle-dot-bien-dung-nguyen-nhan`**

Vị trí hợp đồng: [đặc tả:96](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG-r2.md:96), dòng 104. Vị trí biểu hiện: [bản thử:172](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG/ban-thu-r2.patch:172), dòng 188.

`r2162b` thử gương mất HEAD trước và chấm bằng một câu lỗi nguyên văn. Khi bỏ K2, K3 vẫn dừng **rc=3**, ref kho khác còn nguyên, nhưng bộ chấm đã báo `GIET` vì câu lỗi khác; chưa tới hai tình huống thực sự làm `fetch` ghi nhầm kho. Đổi riêng cách diễn đạt thông báo, vẫn đúng hợp đồng, cũng làm ca đỏ. [Bằng chứng đã chạy](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/94433a84/k2-oracle.log:4).

Đề xuất sửa một điểm chấm trong `r2162b`: dựa vào rc và tính nguyên vẹn của ref; kiểm nội dung thông báo riêng, tránh phụ thuộc một câu nguyên văn. Giữ cả ba dạng fixture và thêm đối chứng chỉ đổi cách diễn đạt. Phép thử sửa trong scratch đã cho bản đúng và đối chứng xanh, đột biến bỏ K2 đỏ vì **ref kho khác bị ghi**. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/94433a84/k2-oracle.log:12). Khi sửa, cần giữ kiểm tên đích và hướng xử lý để không mất độ phủ thông báo.

Đây là lỗi phép đo của **bản thử**; đặc tả đã nêu đúng kết cục cần kiểm, nên xếp P3.

**Đã kiểm và sạch**

- Chưa tìm thấy phản chứng P trong phạm vi đã khai. Việc thu hẹp không đổi ngưỡng ADR-0070.
- K5–K7 chỉ chạy lúc xoá thật; chốt gốc cây của #2165 đã có trước đó. Các ca đổi tên, worktree, nhánh cục bộ, `prune`, đổi tên tay và sao lưu đều qua T4.
- T4 tái lập đúng: **114 ca**, 197 lời gọi giống nhau, 22 dừng sớm, 109 lượt áp dụng thật, 470 quan sát xoá/đổi tên/đóng; **rc=0**, không vi phạm hay ca không đo được.
- T4a **9/9**, T4b **12/12**; T1 bản thử **9/9**, nền tám ca đỏ đúng tín hiệu và `r2162i` xanh.
- Bộ chấm trả **21/21 `GIET`**, với giới hạn nguyên nhân ở C02; tám tự kiểm mới đều trả `TIN_DUNG_GIA`.
- **38 phép kiểm bổ sung** về ref, đối tượng, Unicode, worktree, git-dir tách rời, clone nông và tác động của phép đọc đều đạt.
- Diff đúng hai tệp, **+271/−1**; riêng mã công cụ **+59/−0**. Classifier trả `sensitive`. `diff --check`, Ruff F, `doctrine-scan`, `adr-song` đều **rc=0**.
- §8 và §9 phù hợp ADR-0067, ADR-0069 Q3/Q4.

**Không đo được**

- **Not_run:** 305 đột biến cũ, bảy tự kiểm cũ, T2 đầy đủ riêng, Windows T5/T6, CI và Ruff pin/probe.
- Chưa đo UNC/`subst`, trạng thái Desktop hiện hành, authority GitHub và model phục vụ bằng bằng chứng độc lập.
- T4 so tập trạng thái và bốn trường biên nhận; nó không tự chứng minh toàn bộ thứ tự hoặc mọi byte. Đã đối chiếu thêm diff và luồng điều khiển.
- Không chủ động skipped; các kết quả đỏ được nêu trên là đối chứng/đột biến chủ ý.

[Lệnh, mã thoát và bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/94433a84/bang-chung.json:1). JSON giữ dòng lớp C01 đã đóng theo ràng buộc chuyển tiếp bắt buộc của Q5.

KET_LUAN: approve
