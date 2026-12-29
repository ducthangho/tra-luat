VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/1c89ae1b/ket-qua.json). Lệnh `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>` trả **rc=0, HỢP LỆ**. Có **2 finding P2**.

Review đặc tả r1 tại HEAD `c7fe5f39877fd87f024f6a6ab22ddd8d7f90c093`, tree `633f52a5390d671d0d6f1b685526e43877b8f5bc`; SHA-256 đặc tả khớp yêu cầu. Reviewer: `codex / openai / codex_service / machine`. Môi trường đo: Linux, Python 3.13.18, Git 2.43.0. Bản thử được áp trong một clone riêng; không sửa kho nguồn.

**Bảng lớp**

“Số chỗ” đếm các mục hợp đồng, hàm và nhóm ca được liệt kê trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `don-dieu-quyen-don-toan-luot` | Thao tác của ứng viên là tập con của nền, kể cả khi nền dừng cả lượt. | 15 | C01 | Mở | P2 |
| `neo-nguon-ref-may-chu` | Các kiểm nguồn K1–K8 đọc đúng nguồn đã khai. | 12 | — | Sạch trong phạm vi đóng | — |
| `neo-hop-dong-doi-tuong` | Phân biệt đúng kiểu, đối tượng và namespace ref. | 9 | — | Không finding mới | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Bỏ đo hoặc lỗi vô can không trở thành chứng cứ đạt. | 18 | C02 | Mở | P2 |
| `kho-khong-doc-duoc-va-bien-nhan` | Kho không đọc được được ghi nhận đúng K4/K5. | 7 | — | Không finding riêng ngoài C01 | — |
| `tuong-thich-kho-hop-le` | Đường hợp lệ ngoài hệ quả chủ ý vẫn chạy như nền. | 9 | — | Linux sạch; Windows chưa đo | — |
| `pham-vi-tham-quyen-ke-thua` | Phạm vi, thẩm quyền và lịch sử lớp đúng luật nguồn. | 8 | — | Phù hợp; áp Q4 cho C02 | — |

**Windows:** ADR-0060 M3 bước 1 không khớp vì không thuộc làn lưu trữ. Bước 2 khớp vì đặc tả khai `windows: required`. Dừng tại bước 2: **required**. T5/T6 chưa chạy trên Windows.

**C01 — P2 — `don-dieu-quyen-don-toan-luot`: giữ một thư mục rồi tiếp tục làm vỡ P**

Chỗ đặc tả: [P:25](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r1.md:25), [K5:35](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r1.md:35), [hệ quả:48](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r1.md:48).

K5/K6 trả về sớm, bỏ qua lệnh vốn khiến nền ném `Dung(3)`. Vòng [lenh_may:675](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:675) vì vậy tiếp tục tới thư mục sau, xoá nhánh cục bộ và dọn sao lưu. Việc chỉ thêm dòng không bảo toàn hành vi dừng toàn cục.

[Phản chứng đã chạy](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/phan_chung.py:1), **rc=0**, dựng kho Git thật với ba trạng thái ở `c1`: tag có chú thích trỏ tree, gitfile hỏng, hoặc `core.bare=true`.

| Kết quả trên cùng các ref ban đầu | Nền | Bản thử |
|---|---|---|
| Mã thoát | 3 | 0 |
| Clone kế tiếp `c2` | Còn | Bị gỡ |
| Nhánh cục bộ đã gộp | Còn | Bị xoá |
| Thư mục sao lưu cũ | Còn | Bị xoá |

[Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/phan_chung.jsonl:1).

Biến thể `c2` chứa dữ liệu chỉ trong index còn chứng minh hậu quả cụ thể: nền giữ dữ liệu; bản thử gỡ clone, trong khi bản sao lưu có diff rỗng và tar rỗng. Object ấy không có trên máy chủ. [Log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/index-only.jsonl:1). Vì vậy câu [§4:59](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r1.md:59) “nhờ bất biến P không làm chúng nguy hơn” chưa đúng; đây không chỉ là báo lại lỗi index có sẵn.

**Vá cả lớp:** quy định một điểm xử lý tại vòng `lenh_may`: kiểm mới làm bỏ qua chuỗi chốt nền thì phải ngăn các thao tác phá huỷ tiếp theo, trừ khi đã chứng minh nền cho phép tiếp tục. Sửa đồng bộ K5–K7, hệ quả chủ ý và nghiệm thu.

**Ca và đột biến:** dùng ma trận trên, kiểm cả thư mục kế tiếp, nhánh và sao lưu; đối chứng không có lỗi vẫn dọn được. Đột biến đổi “dừng toàn cục” thành “giữ cục bộ rồi tiếp tục” phải làm ca đỏ. Rủi ro của hướng vá bảo thủ là giữ nhiều hơn; cần khai rõ trong đặc tả.

**C02 — P2 — `oracle-dot-bien-dung-nguyen-nhan`: T4 bỏ qua đúng cặp làm vỡ P**

Chỗ đặc tả: [T4:94](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r1.md:94).

[do_don_dieu.py:36](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/do_don_dieu.py:36) chỉ tăng `nen_dung` khi nền không xuất biên nhận. [Dòng 49](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/do_don_dieu.py:49) nuốt cả lỗi dựng ca. Chỉ cần một cặp khác so được và có một mục thì chương trình trả rc=0.

[Phép thử thước T4](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/thu_t4.py:1) cho kết quả:

| Đầu vào | rc thực |
|---|---:|
| Một đối chứng hợp lệ + phản chứng C01 bằng kho Git thật | **0** |
| Một đối chứng hợp lệ + lỗi dựng ca trước lời gọi công cụ | **0** |
| Không gọi công cụ lần nào | **4**, đúng |
| Thêm probe bác thao tác khi thiếu kết quả nền | **3** |

[Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/thu_t4.jsonl:1). Bỏ probe lại trả rc=0.

Chạy lại T4 đầy đủ cũng tái lập **147 lần so, 196 mục, `nen_dung=1`, rc=0**. Đây là tái lập số đo, không phải chứng minh P đạt.

**Vá cả lớp:** T4 phải phân biệt so được, dừng mong đợi và không đo được; thiếu kết quả nền khi ứng viên có thao tác không được bỏ qua. Ghi độ phủ từng ca/lời gọi để lỗi trước lời gọi không biến mất. Cặp không đủ bằng chứng phải làm nghiệm thu đỏ.

**Ca và đột biến:** giữ bốn phép thử trên; đột biến bỏ xử lý nền dừng hoặc nuốt lỗi dựng ca phải bị phát hiện. Cần phân loại riêng ca âm có mã thoát khác 0 đúng dự kiến để tránh báo lỗi vô can thành vi phạm P.

**Đã kiểm và sạch**

- T1: tám ca mới trên nền đều đỏ đúng tín hiệu chốt; trên bản thử đều xanh.
- **103/103** lời gọi `--mot-ca` trả rc=0; **18/18** đột biến mới bị giết đúng lý do; **8/8** đối chứng trả `TIN_DUNG_GIA`. [Log, lệnh tổng rc=0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/do_ca_va_db.log:1).
- Sáu dạng kho Linux khớp nền: thường, tên có dấu, git-dir tách rời, worktree liên kết, `.git` symlink, clone nông. [Log, rc=0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/hop_le.jsonl:1).
- `git diff --check`, Ruff F không cache, `doctrine-scan`, `adr-song`: **rc=0**. [Log gate](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-1c89ae1b/gates.jsonl:1).
- Classifier trả `sensitive`; bản thử đúng hai tệp, **229 dòng thêm**. §8 khai E4/E5 phù hợp.

C02 làm lớp kế thừa `oracle-dot-bien-dung-nguyen-nhan` đạt **lần xuất hiện thứ ba**: cần mục sổ `xet_lai_cach_lam` mới neo lượt này theo ADR-0069 Q4. C01 là lớp mới về luồng điều khiển; giữ nguyên ba slug kế thừa.

**Không đo được**

- **Failed:** bất biến P và khả năng phát hiện vi phạm của T4.
- **Not_run:** 246 đột biến cũ và 7 tự kiểm cũ; Windows T5/T6; CI; xác thực thật; Ruff pin/probe.
- **Skipped:** không chủ động bỏ ca; harness không xuất trạng thái skipped riêng.
- Chưa đo `samefile` trên mạng/ổ `subst`, thay đổi trạng thái đồng thời, model/effort phục vụ bằng chứng độc lập.
- HEAD/tree và tracked/index của kho nguồn không đổi. Có cache ignored mang timestamp trước phiên; không có snapshot băm đầu phiên để chứng minh toàn bộ nội dung ignored.

KET_LUAN: changes_requested
