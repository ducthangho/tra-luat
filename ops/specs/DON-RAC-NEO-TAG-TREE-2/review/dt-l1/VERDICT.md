VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/0abd6c46/ket-qua.json). Lệnh `python3 .claude/dev/packet_loop.py kiem-verdict <tệp>` trả **rc=0, HỢP LỆ**. Còn **một finding P2**, với ba biểu hiện cùng cơ chế.

Review neo tại:

- HEAD: `9799681c1e6c6d4684b6bdd829b794feddbc1e3b`
- Tree: `d875569bcee75f362d19d0dc139b7f6b73e79001`
- SHA-256 đặc tả: `b740ad2d04c1fb6ed55ad477a9e0b1223a764a30a6d3da95fa59ca96feb48e33`
- Reviewer: `codex`, họ `openai`, `execution_surface=codex_service`, `transport=machine`, run `0abd6c46`.
- Môi trường: Linux, Python 3.13.18, Git 2.43.0. Model/effort phục vụ không đo độc lập.

**Bảng lớp**

“Số chỗ” đếm đoạn hợp đồng, hàm hoặc nhóm ca; [danh sách từng chỗ và kết quả kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2145-r1/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| `neo-hop-dong-doi-tuong` | Bảo toàn đối tượng theo B1–B3, phân biệt với tên ref. | 7 | — | Sạch trong phạm vi đo | — |
| `neo-nguon-ref-may-chu` | B1 không làm gỡ thêm clone vì bằng chứng sai từ gương. | 10 | C01 | Mở | P2 |
| `oracle-dot-bien-dung-nguyen-nhan` | Lượt dừng và chốt khác không được tính là giết. | 13 | — | Sạch | — |
| `neo-thu-thap-head-ref` | Phần thu thập giữ nguyên; khai đúng nợ worktree. | 8 | — | Nợ nền, không tăng trong phép đo | — |
| `tag-khong-commit-khong-dung` | Tag tree/blob hợp lệ không làm dừng cả lượt. | 7 | — | Sạch | — |
| `b1-guong-va-kho-hong` | Khai đúng hệ quả B1 và lỗi ở chốt sau. | 5 | — | Sạch trong phạm vi đo | — |
| `tham-quyen-ke-thua-va-nen` | Phạm vi, kế thừa, E4/E5 và Windows đúng luật. | 10 | — | Sạch về hợp đồng | — |

**Windows:** M3 bước 1 không khớp vì đây không phải làn lưu trữ M8. Bước 2 khớp bởi đặc tả khai `windows: required` tại dòng 11. Dừng ở bước 2: **required**.

**C01 — P2 — `neo-nguon-ref-may-chu`: B1 làm nặng thêm lỗi nguồn gương đã chuyển sang #2146.**

Chỗ trong đặc tả: [§4, dòng 57](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2-r1.md:57), cùng B1/B3 tại dòng 34 và 38.

B1 bỏ việc giữ clone vì tag trỏ cây đã ở máy chủ. Nhưng B3 vẫn dùng `--not --all`, trong khi [dung_guong:146](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:146) không loại ref dư hoặc metadata thay thế lịch sử. Vì vậy lỗi nền trước đây bị chặn bởi tag cây nay có thể dẫn tới gỡ clone.

Đã dựng kho Git thật, tạo hai clone tương đương và chạy `may --ap-dung` bằng nền/bản thử:

| Trạng thái gương, clone có tag cây máy chủ | Mã nền | Bản thử |
|---|---|---|
| Còn remote-tracking ref sau một lần fetch thông thường | Giữ `D8.neo` | Gỡ clone |
| Còn `refs/replace` | Giữ `D8.neo` | Gỡ clone |
| Còn `info/grafts` | Giữ `D8.neo` | Gỡ clone |

Cả ba trường hợp: máy chủ **không còn object commit riêng**, bản thử trả **rc=0**, clone biến mất và không tạo sao lưu. Object vẫn còn trong gương tại thời điểm đo; không kết luận đã mất khỏi mọi bản sao.

[Bằng chứng ba biểu hiện: dòng 2, 4, 6](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2145-r1/mirror-matrix.jsonl:2). Lệnh `python3 mirror_matrix.py` trả **rc=0**. Các đối chứng không có tag cây tái hiện lỗi cũ ở cả hai bản; gương sạch giữ clone có commit riêng đúng cách.

Đây là lỗi đặc tả: thực hiện đúng B1 và yêu cầu giữ nguyên B3 vẫn sinh hồi quy, trái lời khai “không làm chúng nặng thêm”.

**Đề xuất vá cả lớp:** sửa §2/§4 để kiểm tính hợp lệ của gương tại một cửa chung, `dung_guong`, trước khi cho phép B1 mở đường gỡ clone. Nếu giữ nguyên phạm vi hiện tại, cần đặt phần khắc phục tương ứng của #2146 làm điều kiện tiên quyết.

Ca khóa cần giữ đủ ba biến thể trên, tag cây máy chủ và đối chứng gương sạch. Đột biến bỏ chốt kiểm gương phải tái hiện việc gỡ sai. Đã chạy A/B với chốt thử: cả ba dạng gương bị từ chối **rc=3**, clone còn; gương sạch vẫn gỡ clone không có gì riêng. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2145-r1/mirror-guard.jsonl:1). Rủi ro của cách chặn này là giữ cả lượt khi gương còn metadata phụ; cần khai rõ hành vi đó.

Lớp này mang số đếm kế thừa **2**; finding hiện tại làm nó xuất hiện thêm một lần. Theo ADR-0069 Q4, cần mục sổ `xet_lai_cach_lam` mới trước lượt tiếp.

**Đã kiểm và sạch**

- `run_checks.py`, **rc=0**: **13/13 ca**, **8/8 đột biến neo**, **12/12 đối chứng lỗi vô can** đạt. Ba ca mới trên nền trả lần lượt **rc=3, 4, 0**, đúng T1. [Tổng kết](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2145-r1/checks-summary.json).
- `edge_probes.py`, **rc=0**, **15 cấu hình**: tag chú thích bị xoá/dời được giữ; tag nhẹ trỏ commit đã neo được gỡ; blob riêng trong bốn namespace được giữ; tag lồng trỏ cây không làm dừng lượt. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2145-r1/edges.jsonl:1).
- Ref riêng của worktree bị bỏ sót ở cả nền và ứng viên: giữ là nợ #2146, không báo thành hồi quy mới.
- Thiếu object tag đã neo: B1 cho qua. Thiếu object HEAD: chốt sau dừng **rc=3**, clone còn.
- `git diff --check`, Ruff F, `doctrine-scan`, `adr-song`: **passed, rc=0**. Classifier trả `sensitive`; patch đúng hai tệp, **86 dòng thêm**. [Log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2145-r1/gates.json:1).
- E4/E5 và số đếm kế thừa phù hợp. T3 có kết quả boolean cần đối chiếu; T5 phải kiểm từng clone, tổng số clone không đủ làm bằng chứng.

**Không đo được**

- **Failed:** cam kết không làm nặng thêm tại §4, theo C01.
- **Skipped:** không có trong tập đã chạy.
- **Not_run:** trọn T2; T3 với đầy đủ ref kho thật; Windows T4/T5; CI. Log được cung cấp không được coi là phép đo độc lập.
- HEAD/tree/băm đặc tả cuối vẫn khớp, worktree nguồn sạch. Không có snapshot byte đầu/cuối cho toàn bộ tệp ignored.

KET_LUAN: changes_requested
