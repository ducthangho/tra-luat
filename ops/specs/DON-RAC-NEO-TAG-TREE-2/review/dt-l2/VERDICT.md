VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/2ede0fc0/ket-qua.json). `kiem-verdict … --truoc …/dac_ta-1.json` trả **rc=0, HỢP LỆ**.

Review đặc tả r2 trên HEAD `0967ba7f4bf69c3d24e67b671295bd9b68dbadfa`, tree `b89a7554a2f5357884b50270cf7af56c6dc8dedd`; băm đặc tả khớp chỉ dẫn. Reviewer: `codex`, họ `openai`, `codex_service`, transport `machine`; Linux, Python 3.13.18, Git 2.43.0. Kho nguồn không được sửa.

**Bảng lớp**

“Số chỗ” đếm đoạn hợp đồng, hàm hoặc nhóm ca; từng vị trí được liệt kê trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/r2-review-2ede0fc0/pham-vi.md:5).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `neo-hop-dong-doi-tuong` | Phân biệt OID, kiểu đối tượng và tên ref theo B1–B3. | 9 | — | Sạch khi Git đọc đúng kho | — |
| `neo-nguon-ref-may-chu` | B1/B3 không mở thêm đường gỡ vì bằng chứng sai nguồn. | 12 | C01 | Mở | P2 |
| `oracle-dot-bien-dung-nguyen-nhan` | Lượt dừng và chốt khác không được tính là giết. | 13 | — | Sạch | — |
| `neo-thu-thap-head-ref` | Giữ phạm vi thu thập, khai đúng nợ nền. | 8 | — | Không tăng nợ ngoài C01 | — |
| `tag-khong-commit-khong-dung` | Tag tree/blob hợp lệ không dừng lượt; lỗi lịch sử vẫn dừng. | 7 | — | Sạch | — |
| `b1-guong-va-kho-hong` | Khai đúng hậu quả bỏ đọc object cục bộ đã neo. | 5 | — | Sạch trong phép đo | — |
| `tham-quyen-ke-thua-va-nen` | Phạm vi, kế thừa, nghiệm thu và authority đúng luật. | 10 | — | Sạch về hợp đồng | — |

**Windows:** M3 bước 1 không khớp: đây không phải làn lưu trữ M8. Bước 2 khớp vì [đặc tả khai `required`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2-r2.md:11). Dừng ở bước 2: **required**.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

**C01 — VÁ HỜ.** Bốn biểu hiện cũ đã được sửa: ma trận ref dư, HEAD rời, replace, grafts và đối chứng sạch, có/không tag cây, đạt **10/10**. Clone có commit riêng được giữ; clone đối chứng được gỡ, không dừng lượt. [Bằng chứng tự đo](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/r2-review-2ede0fc0/mirror-matrix.log:1).

Tuy nhiên, cùng lớp chọn sai nguồn bằng chứng còn gây hồi quy qua môi trường Git.

**C01 — P2 — `neo-nguon-ref-may-chu`: B1 mở đường gỡ nhầm khi Git đọc kho khác do biến môi trường.**

Chỗ trong đặc tả: [§2 dòng 35](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2-r2.md:35), B1 dòng 37, B3 dòng 41 và hệ quả dòng 47.

`GIT_DIR` có thể khiến `git -C <đường-dẫn>` đọc kho khác. Phần gom giữ nguyên và truy vấn gương cùng đọc kho ấy; B1 thấy các OID trùng nhau rồi cho qua. `--no-replace-objects` và `GIT_GRAFT_FILE` không ghim danh tính kho; [bản thử vẫn kế thừa môi trường](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2/ban-thu-r2.patch:19).

Đã chạy `may --ap-dung` trên kho Git thật nhỏ, bằng môi trường tự dựng:

| Clone có tag cây máy chủ và dữ liệu riêng | Mã nền | Bản r2 |
|---|---|---|
| Blob riêng; chỉ đặt `GIT_DIR` sang kho sạch khác | Giữ `D8.neo` | Gỡ, rc=0, không sao lưu |
| Blob riêng; đặt `GIT_DIR` và `GIT_WORK_TREE` | Giữ `D8.neo` | Gỡ, rc=0, không sao lưu |
| Commit riêng; đặt cả hai biến | Giữ `D8.neo` | Gỡ, rc=0, không sao lưu |

Blob riêng vắng trên máy chủ, gương và kho bị chọn nhầm. Đối chứng bỏ các biến giữ clone đúng cách. Khi không có tag cây, lỗi đã xuất hiện trên nền: phép so này xác nhận **B1 làm nặng thêm lỗi**, không chỉ phát hiện nợ cũ. [Ma trận blob: dòng 8 và 16](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/r2-review-2ede0fc0/environment-matrix.log:8), [commit: dòng 3 và 7](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/r2-review-2ede0fc0/environment.log:3).

Đây là thiếu sót của đặc tả: giữ nguyên cách gom như nền và chỉ đổi cách xét từng object vẫn cho phép hồi quy trên. Cần bổ sung tiền điều kiện về ngữ cảnh Git.

**Vá chung:** tại đầu `lenh_may`, trước `TienDo`, từ chối ngữ cảnh chọn kho chưa được kiểm chứng; ghi điều kiện và hành vi dừng này vào §2/§6. Ca khóa cần đủ dữ liệu riêng commit/blob, có/không tag cây và đối chứng môi trường sạch.

Chốt thử đã giữ **8/8** clone riêng, đối chứng sạch vẫn được gỡ. Đột biến bỏ chốt làm gỡ sai **4/8** trường hợp. [Script và đột biến](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/r2-review-2ede0fc0/environment_matrix.py:8), [kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/r2-review-2ede0fc0/environment-matrix.log:17). Rủi ro: chốt bảo thủ có thể dừng cả lượt với cấu hình vô hại; đặc tả phải khai rõ.

Lớp này hiện xuất hiện lần **4** theo số đếm kế thừa; ADR-0069 Q4 yêu cầu mục sổ mới neo lượt này.

**Đã kiểm và sạch**

- `focused_checks.py`: **rc=0, 47/47** — 15 ca, 12 đột biến, 16 đối chứng và 4 đối chiếu nền.
- Các phép đo bổ sung xác nhận giữ tag riêng/xoá/dời, blob ở nhiều namespace; xử lý đúng commit-graph hợp lệ, alternates và replace/grafts đã thử.
- `error_and_object_checks.py`: **rc=0, 8/8**; lỗi `cat-file` trả False, lỗi `rev-list` trả `Dung(3)` ở cả hai bản; hai ca thiếu object phù hợp §49.
- Các gate trong [gates.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/r2-review-2ede0fc0/gates.jsonl:1) đều **rc=0**: diff-check, Ruff F, doctrine-scan, adr-song. Classifier: `sensitive`; patch đúng hai tệp, **134 dòng thêm**.
- §8 E4/E5 và §9 số đếm kế thừa phù hợp. T3 có boolean mong đợi; T5 có đối chiếu từng clone để làm đỏ.

**Không đo được**

- **Not_run:** trọn T2; T3 đủ ref kho thật; Windows T4/T5, gồm hành vi `os.devnull` native; CI; Ruff pin/probe contract.
- **Skipped:** không có trong tập đã chạy.
- **Failed:** C01. Hai lượt thử ban đầu lỗi harness đã giữ log riêng và sửa, đo lại; không tính là pass.
- Shallow giữ thừa ở cả hai bản, không báo thành hồi quy mới. Không thử hỏng byte commit-graph; không có snapshot byte đầy đủ của ignored files hay phép đo độc lập model/effort phục vụ.

KET_LUAN: changes_requested
