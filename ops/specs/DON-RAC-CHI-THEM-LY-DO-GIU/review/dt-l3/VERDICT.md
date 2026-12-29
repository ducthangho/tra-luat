VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/84fc538a/ket-qua.json). `kiem-verdict … --truoc …/dac_ta-2.json` trả **rc=0, HỢP LỆ**. Còn **C01 P2**; C02 đã đóng.

Review tại HEAD `355ad9af759bc0a6d122da1393f33f06e11e202e`, tree `1bd81437d06ff6f2f84b74ffc8f7775557eda08e`. Băm đặc tả khớp yêu cầu. Reviewer: `codex / openai / codex_service / machine`; Linux, Python 3.13.18, Git 2.43.0. Kho nguồn sạch và không đổi HEAD/tree.

**Bảng lớp**

“Số chỗ” đếm các vị trí hợp đồng, hàm và nhóm ca được liệt kê trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `don-dieu-quyen-don-toan-luot` | Việc r3 làm là đoạn đầu của việc nền làm. | 16 | C01 | Mở | P2 |
| `neo-nguon-ref-may-chu` | K1–K8 kiểm đúng nguồn trong phạm vi khai báo. | 12 | — | Sạch trong phạm vi kiểm | — |
| `neo-hop-dong-doi-tuong` | Phân biệt đúng đối tượng, kiểu và namespace ref. | 9 | — | Sạch trong phạm vi kiểm | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Phép đo phân biệt vi phạm, dừng và lỗi vô can. | 21 | — | C02 đóng | — |
| `kho-khong-doc-duoc-va-bien-nhan` | Lỗi kho và dừng toàn lượt có kết cục đúng hợp đồng. | 7 | — | Sạch trong phạm vi kiểm | — |
| `tuong-thich-kho-hop-le` | Các đường hợp lệ ngoài hệ quả chủ ý giữ hành vi nền. | 9 | — | Linux sạch; Windows chưa đo | — |
| `pham-vi-tham-quyen-ke-thua` | Phạm vi, quyền và lịch sử lớp theo luật nguồn. | 8 | — | Không finding riêng | — |

**Windows:** ADR-0060 M3 bước 1 không khớp vì không thuộc làn lưu trữ. Bước 2 khớp do đặc tả khai `windows: required`. Dừng tại bước 2: **required**. T5/T6 chưa đo.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| C01 | **VÁ HỜ** | Các ca gốc lặp, alias, gitdir phụ thuộc và nhánh `origin/master` che tracking nay đều dừng r3, giữ các mục sau; đối chứng dọn hết. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/do_doc_lap.jsonl:1). Tuy nhiên, các chốt đọc giờ hiện tại vẫn làm vỡ P như dưới đây. |
| C02 | **ĐÃ VÁ THẬT** | T4 đo áp dụng thật; [T4a đạt 9/9, rc=0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/t4a.log:1). Khi đưa phản chứng thời gian của C01 vào thước, T4 trả **rc=3**, phát hiện xoá thêm và không có lỗi không đo được. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/t4-clock.log:1). |

**C01 — P2 — `don-dieu-quyen-don-toan-luot`: phép kiểm chỉ đọc vẫn làm thay đổi quyết định dựa trên thời gian**

Chỗ đặc tả: [P và ba điều bảo đảm, dòng 27–33](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r3.md:27).

Thêm phép kiểm tốn thời gian. Mã nền đọc lại giờ hiện tại tại [chốt 24 giờ](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:525), [dọn sao lưu 90 ngày](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:822) và [phân loại hạn lease](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/lease_publish.py:900). Vì vậy, không sửa dòng cũ và không ghi dữ liệu chưa đủ để các chốt cũ quan sát cùng giá trị.

Đã dựng kho Git thật, phục hồi cùng trạng thái trước mỗi bản:

| Trạng thái sát ngưỡng | Nền | r3 |
|---|---|---|
| Clone sắp đủ 24 giờ | Giữ `D8.tuoi` | Gỡ clone |
| Thư mục thường sắp đủ 24 giờ | Giữ `D8.tuoi` | Sao lưu rồi gỡ |
| Sao lưu sắp quá 90 ngày | Giữ | Xoá |
| Lease sắp hết hạn | Giữ nhánh `D5.4` | Xoá nhánh |

**Cả hai bản đều rc=0** trong các trường hợp trên.

Với clone, đồng hồ được đặt cùng mốc đầu rồi tiến theo **thời gian chạy thực**, không thêm ngủ: nền tới chốt sau khoảng **0,422–0,444 giây**, r3 sau **0,523–0,551 giây**; biên đặt tại **0,483 giây**. Tái hiện **3/3 lần**. [Script](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/do_thoi_gian_that.py:5), [kết quả, rc=0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/thoi-gian-that.jsonl:2).

Ba biểu hiện còn lại dùng đồng hồ kiểm thử tiến đều theo lời gọi. Khi ghim giờ hoặc đặt xa ngưỡng, hai bản cho cùng quyết định. [Ma trận đối chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/bien-thoi-gian.jsonl:1).

Không có tác nhân sửa ref hay tệp trong lúc chạy. Đây là vi phạm lời bảo đảm P, không phải bằng chứng rằng các ngưỡng ADR-0070 bị vượt sai.

**Đề xuất xử lý cả lớp:** chốt mô hình thời gian ngay tại §2. Muốn suy P từ việc chỉ thêm kiểm, phải yêu cầu các chốt cũ nhận cùng giá trị quan sát, gồm thời gian. Nếu thu hẹp P theo giả thiết đó, phải khai rõ là thu hẹp hợp đồng. Nếu giữ cam kết theo đồng hồ thực, cần thiết kế lại quyết định dọn; vá riêng từng `datetime.now()` chưa chứng minh được P.

**Ca và đột biến:** bổ sung ma trận bốn biên trên cùng các ca phụ thuộc giữa mục của lượt trước. Đột biến cần bắt là bỏ mốc giờ đã chụp, trở lại đọc giờ tiến tại từng chốt. Đối chứng đã chạy cho ba biên: ghim giờ thì xanh, thả giờ thì xuất hiện xoá thêm. Rủi ro cần kiểm là việc giữ thêm một mục lại làm thay đổi quyết định của mục sau.

**Đã kiểm và sạch**

- T1: nền có tám ca đỏ đúng tín hiệu chốt, `r2162i` xanh; r3 **9/9 xanh**.
- **21/21 đột biến mới** bị giết đúng lý do; **8/8 tự kiểm mới** ra `TIN_DUNG_GIA`.
- T4 tái lập đúng số công bố: **104 ca**, 177 lời gọi giống nhau, 28 dừng sớm, 91 lượt áp dụng, 284 thứ xoá; **rc=0** trên tập ca hiện có.
- Sáu dạng kho hợp lệ trên Linux và chín tổ hợp private ref/kiểu đối tượng đạt.
- Diff đúng hai tệp, **+281/−1**; riêng sản phẩm **+60/−0**. Classifier trả `sensitive`.
- `diff --check`, Ruff F không cache, `doctrine-scan`, `adr-song`: **rc=0**.

Lệnh, mã thoát và bằng chứng dương ở [bảng bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-84fc538a/bang-chung.json:1).

§8 và số đếm §9 phù hợp luật nguồn. C01 xuất hiện lần thứ ba, cần mục sổ mới theo Q4. Nếu cần revision thứ tư, áp đường thu hẹp/tách của ADR-0069 Q3.

**Không đo được**

- **Failed:** P theo đồng hồ tiến, qua các phản chứng trên.
- **Not_run:** 246 đột biến cũ, bảy tự kiểm cũ, T2 đầy đủ riêng, Windows T5/T6, CI và Ruff pin/probe.
- **Skipped:** không chủ động bỏ ca; harness không xuất trạng thái skipped riêng.
- Chưa đo mạng/ổ `subst`, authority GitHub, generation/lease thi công, model/effort phục vụ bằng chứng độc lập và snapshot băm ignored đầu phiên.

JSON giữ dòng C02 ở trạng thái đóng theo Q5 và yêu cầu của `kiem-verdict`; `findings` chỉ còn C01.

KET_LUAN: changes_requested
