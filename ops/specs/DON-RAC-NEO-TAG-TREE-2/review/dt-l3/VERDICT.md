VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/b5240a0d/ket-qua.json). Lệnh `packet_loop.py kiem-verdict … --truoc …/dac_ta-2.json` trả **rc=0, HỢP LỆ**.

Review r3 trên HEAD `7ce60c4ac526a4278cb3bbb819fb895807e8c565`, tree `ca13b597a6c0eeb50bbe86fbcf43fb285b8a007e`; SHA-256 đặc tả khớp chỉ dẫn. Reviewer: `codex / openai / codex_service / machine`, run `b5240a0d`. Môi trường: Linux, Python 3.13.18, Git 2.43.0. Kho nguồn không đổi.

**Bảng lớp**

“Số chỗ” đếm từng mục hợp đồng, hàm hoặc nhóm ca được liệt kê trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/pham-vi.md:10).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `neo-hop-dong-doi-tuong` | Phân biệt OID, kiểu và tên ref theo B1–B3. | 9 | — | Sạch khi đọc đúng kho | — |
| `neo-nguon-ref-may-chu` | Chọn đúng kho và lịch sử thật, không mở thêm đường gỡ sai. | 17 | C01 | Mở | P2 |
| `oracle-dot-bien-dung-nguyen-nhan` | Lượt dừng và chốt khác không tính là giết. | 13 | — | Sạch | — |
| `neo-thu-thap-head-ref` | Giữ phạm vi thu thập và khai đúng nợ nền. | 7 | — | Không tăng nợ ngoài C01 | — |
| `tag-khong-commit-khong-dung` | Tag hợp lệ không làm dừng lượt; giữ hành vi lỗi lịch sử. | 6 | — | Sạch trong phạm vi kiểm | — |
| `b1-guong-va-kho-hong` | Khai đúng hậu quả bỏ đọc object cục bộ đã neo. | 5 | — | Sạch trong phép đo | — |
| `tham-quyen-ke-thua-va-nen` | Phạm vi, nghiệm thu, authority và kế thừa đúng luật. | 9 | — | Sạch về hợp đồng | — |

**Windows:** M3 bước 1 không khớp vì không thuộc làn lưu trữ. Bước 2 khớp vì [đặc tả khai `windows: required`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2-r3.md:11). Dừng ở bước 2: **required**.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

**C01 — VÁ SINH LỖI MỚI.** Các vector cũ được sửa: m13n4/m13n5 đạt; phép quét môi trường giữ **48/48** clone riêng, từng lượt rc=0. Tuy nhiên, B0 mới làm mất các thiết lập bảo vệ lịch sử ở những consumer ngoài `neo_may_chu`. Phép nhận diện kho bằng gốc cây cũng còn thiếu. Bằng chứng dưới đây đều được tự chạy trên kho Git nhỏ.

**C01 — P2 — `neo-nguon-ref-may-chu`**

Chỗ trong đặc tả: [B0, dòng 40–41](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2-r3.md:40), [B1 và B3](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2-r3.md:43), [ngoại phạm vi #2146](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2-r3.md:66).

**Biểu hiện 1: B0 tái bật lịch sử thay thế.**

Danh sách cho phép bỏ `GIT_NO_REPLACE_OBJECTS=1`, `GIT_GRAFT_FILE=/dev/null` và `GIT_REPLACE_REF_BASE=refs/unused/`. Trong fixture, các thiết lập này đang ngăn Git dùng replacement/graft còn lưu. R3 xoá chúng ở `main`, trong khi B3 chỉ bảo vệ riêng truy vấn của `neo_may_chu`.

Với mỗi thiết lập, commit nhánh riêng thực sự **chưa thuộc master**:

| Đường chạy | Mã nền | R3 |
|---|---|---|
| Lịch `nhanh` | Tạo tag lưu trữ trước khi xoá nhánh | Xoá nhánh, không tạo tag lưu trữ |
| `pr` | Giữ PR mở | Đóng PR chưa gộp |
| `may`, nhánh cục bộ | Giữ nhánh riêng | Xoá nhánh riêng |

Cả chín lượt r3 trả rc=0. Đây là hồi quy do B0, nên không thể loại khỏi packet chỉ vì các hàm tiêu thụ lịch sử đã có lỗi nền. [Bằng chứng A/B](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/preserve-history.jsonl:1), [các kết quả r3](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/preserve-history.jsonl:10).

**Biểu hiện 2: gốc cây khớp chưa chứng minh đọc đúng kho.**

Dựng clone có blob riêng, làm hỏng `.git/HEAD`, và đặt `core.worktree` của kho cha trỏ vào clone ấy. Git báo đúng `--show-toplevel`, nhưng `--absolute-git-dir` thuộc kho cha. Phép so tại [bản thử dòng 24](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-2/ban-thu-r3.patch:24) vẫn cho qua.

Khi có tag cây máy chủ:

- Mã nền giữ clone với `D8.neo`.
- R3 gỡ clone, rc=0, không sao lưu.
- Blob riêng vắng ở máy chủ, gương và kho cha; object cục bộ bị xoá cùng clone.

[Đối chiếu nền](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/provenance-repro.jsonl:4), [r3](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/provenance-repro.jsonl:8). Phản chứng cũng tái hiện với commit riêng.

**Đề xuất vá cả lớp:** sửa hợp đồng B0 và tập trung việc chọn kho/lịch sử tại biên gọi Git dùng chung. Xác minh gitdir được giải từ `.git` của ứng viên với gitdir thực tế; cố định lịch sử thật cho mọi consumer bị B0 tác động. Chỉ so `show-toplevel`, hoặc chỉ bảo vệ hàm neo, chưa đủ.

Ca và đột biến đã thử:

- Chốt nhận diện gitdir giữ **4/4** trường hợp riêng; bỏ chốt làm gỡ sai **4/4**. Bốn đối chứng thường, Unicode, separate gitdir và linked worktree vẫn được gỡ đúng.
- Khôi phục các thiết lập bảo vệ lịch sử giữ đúng **9/9** hành vi nền; bỏ phần bảo vệ tái hiện **9/9** kết cục sai.

Đây là bằng chứng định hướng trong scratch. Khi triển khai cần tránh giữ nhầm cấu hình Git hợp lệ và đo lại Windows, đặc biệt gitfile/path và `os.devnull`.

Lớp này xuất hiện lần **5** theo số đếm kế thừa. **ADR-0069 Q4 yêu cầu dừng cứng và tách theo Q3.2**, không mở thêm vòng vá cho packet hiện tại.

**Đã kiểm và sạch**

- `focused.py`: **rc=0, 54/54** kỳ vọng khớp — 15 ca, 14 đột biến, 20 đối chứng và 5 màu nền. [Log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/focused.jsonl:1).
- `quet_env_2.py`: **rc=0, giữ 48/48**; chỉ giảm số worker từ 5 xuống 2. [Log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/quet-env.log:1).
- `object_edges.py`: **rc=0, 10/10** — blob riêng ở nhiều namespace, tag lồng, tag xoá/dời và thiếu object tag cục bộ đã neo. [Log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/object-edges.jsonl:1).
- Hai script phản chứng đạt **20/20** và **27/27** kỳ vọng A/B; rc=0 nghĩa là tái hiện được lỗi, không phải sản phẩm đạt.
- Diff-check, Ruff F, doctrine-scan và adr-song đều **rc=0**. Classifier trả `sensitive`; patch đúng hai tệp, 177 dòng thêm. [Lệnh và output](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/gates.jsonl:1).
- §8 E4/E5 và §9 số đếm kế thừa phù hợp. T3/T5 có điều kiện làm đỏ rõ.
- [Snapshot đầu/cuối khớp](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/snapshot-compare.json): HEAD/tree, diff/index, trạng thái untracked/ignored và bytecode có sẵn.

**Không đo được**

- **Failed:** yêu cầu bảo toàn nguồn bằng chứng của C01.
- **Not_run:** trọn T2; T3 trên snapshot đầy đủ của phép đo kho thật; Windows T4/T5; CI; Ruff pin/probe contract.
- **Skipped:** không có trong tập đã chạy.
- Chưa đo hỏng byte commit-graph, xác thực/proxy thực và model/effort phục vụ. Hai lỗi dựng harness ban đầu được lưu riêng, sửa rồi đo lại; không tính là pass. Snapshot chỉ chứng minh không có delta giữa hai mốc.

KET_LUAN: changes_requested
