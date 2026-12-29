VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/0340943d/ket-qua.json). Lệnh `python3 -B .claude/dev/packet_loop.py kiem-verdict <tệp>` trả **rc=0, HỢP LỆ**.

Review đặc tả r1 trên HEAD `3105d29adecffe5e6e7c6125830b5acc7319f1cd`, tree `51b797d535c2b4fe969cbeaef410de297f008363`; SHA-256 đặc tả khớp chỉ dẫn. Reviewer: `codex / openai / codex_service / machine`, run `0340943d`. Môi trường Linux, Python 3.13.18, Git 2.43.0.

**Bảng lớp**

“Số chỗ” đếm các mục hợp đồng, hàm hoặc nhóm ca được liệt kê trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `neo-nguon-ref-may-chu` | Mọi consumer đọc cùng kho và lịch sử thật. | 23 | C01 | Mở | P2 |
| `neo-hop-dong-doi-tuong` | Phân biệt đối tượng, kiểu và tên ref. | 10 | — | Sạch trong phạm vi kiểm | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Thước chấm phân biệt đúng chốt, trạng thái và lỗi vô can. | 16 | C02, C03 | Mở | P2 |
| `kho-khong-doc-duoc-va-bien-nhan` | Kho không đọc được được giữ và ghi nhận đúng. | 8 | — | Hành vi sạch; thiếu test tại C03 | — |
| `tuong-thich-kho-hop-le` | Giữ các đường dùng hợp lệ. | 9 | — | Sạch trong phép đo Linux | — |
| `pham-vi-tham-quyen-ke-thua` | Phạm vi, authority và số đếm kế thừa đúng luật. | 9 | — | Sạch về hợp đồng | — |

**Windows:** M3 bước 1 không khớp vì không thuộc làn lưu trữ. Bước 2 khớp vì [đặc tả khai `windows: required`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r1.md:11). Dừng ở bước 2: **required**.

**C01 — P2 — `neo-nguon-ref-may-chu`: H1 chưa bao phủ đường đọc lease**

Chỗ trong đặc tả: [lời khẳng định mọi Git đi qua hàm chung và H1–H2](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r1.md:31).

Bản thử ghim `--git-dir` cho đồng bộ gương, nhưng [bước quét lease](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:177) vẫn gọi `lease_publish`, nơi [Git tự tìm kho từ `cwd`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/lease_publish.py:89). H2 làm sạch môi trường không loại được khác biệt này.

Phản chứng dùng máy chủ bare cục bộ: nhánh `active` còn lease hiệu lực nằm trên nhánh `ops/holder`. Khi gương chứa thêm `.git`, đồng bộ đọc gương ngoài, còn quét lease đọc kho trong.

| Trạng thái `.git` trong gương | Mã nền | Bản thử |
|---|---|---|
| Thư mục Git | Giữ `active`, `D5.4` | Xoá `active`, rc=0 |
| Gitfile trỏ kho khác | Giữ `active`, `D5.4` | Xoá `active`, rc=0 |
| Symlink trỏ kho khác | Giữ `active`, `D5.4` | Xoá `active`, rc=0 |

Đây là hồi quy vi phạm D5.4, không cần tác nhân thay đổi dữ liệu trong lúc chạy. [Ma trận 12 tổ hợp](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/lease-matrix.jsonl:1), chạy bằng `lease_matrix.py`, **rc=0** xác nhận phản chứng.

**Đề xuất vá cả lớp:** sửa H1 để mọi đường đọc Git, kể cả adapter lease, dùng cùng định danh kho đã ghim; hoặc từ chối gương có định danh khác giữa các đường gọi ngay tại cửa chung. Không chỉ sửa `neo_may_chu`.

**Ca và đột biến:** giữ ba dạng trên cùng đối chứng gương thường. Probe từ chối lệch định danh giữ nhánh ở cả ba dạng; bỏ probe tái hiện xoá sai cả ba. Khi triển khai cần giữ hỗ trợ gitfile/separate gitdir hợp lệ, tránh từ chối chúng chỉ vì hình dạng đường dẫn.

**C02 — P2 — `oracle-dot-bien-dung-nguyen-nhan`: T5 mâu thuẫn thứ tự chốt được giữ nguyên**

[T5](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r1.md:111) coi mọi clone có đối tượng riêng nhưng không mang `D8.neo` là lỗi. Trong khi [§2 giữ nguyên thứ tự chốt](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r1.md:53), nên các chốt trước `D8.neo` được phép giữ clone trước khi xét neo.

Đã dựng bốn clone có commit riêng, xác minh OID vắng trên máy chủ:

- Clone thường: `giu / D8.neo`.
- Clone trong danh sách giữ: `giu / D8.giu`.
- Clone giữ worktree liên kết: `giu / D8.worktree`.
- Clone thuộc đường app: `giu / D8.app`.

Ba kết quả cuối đúng hành vi bảo vệ nhưng đều làm T5 đỏ theo câu hiện tại. [Bằng chứng năm tổ hợp, gồm đột biến](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/t5-oracle.jsonl:1); `t5_oracle.py` **rc=0**.

**Đề xuất vá cả lớp:** định nghĩa bảng chấm theo chốt ứng viên thực sự đi tới. Chỉ đối chiếu `D8.neo` sau các chốt đứng trước; kho không đọc được cần trạng thái riêng.

**Ca và đột biến:** ba trường hợp giữ hợp lệ phải không bị quy thành lỗi neo. Đột biến bỏ kiểm neo ở clone thường cho `se_lam` dù còn commit riêng và phải bị bắt; phép đo đã xác nhận điều này. Tránh sửa thước chấm thành “cứ giữ là đạt”, vì sẽ che giữ nhầm.

**C03 — P3 — `oracle-dot-bien-dung-nguyen-nhan`: ca H5 chưa khoá trạng thái**

[H5 và hàng nghiệm thu tương ứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r1.md:51) đã yêu cầu đúng `khong_do_duoc`. Tuy nhiên, [_qua_neo trong bản thử](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d/ops/don_rac_test.py:1348) gộp `giu` và `khong_do_duoc` thành cùng giá trị Boolean.

Đổi riêng trạng thái H5 từ `khong_do_duoc` thành `giu` vẫn qua `m13n5`: đột biến **`SONG_SOT`**. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/h5-mutant.json:1); `h5_probe.py` **rc=0**. Đây là lỗi bản thử, nên xếp P3.

**Đề xuất:** kiểm chính xác `(khong_do_duoc, D8.neo)` ở các biến thể HEAD hỏng của `m13n5`, thêm đột biến đổi trạng thái vào `DOT_BIEN`; giữ kiểm clone đối chứng vẫn được xử lý. Không đổi mọi trường hợp `D8.neo` thành `khong_do_duoc`.

Hai lớp mở đều kế thừa số đếm 2, nên lượt này là lần xuất hiện thứ **3**. ADR-0069 Q4 yêu cầu mục sổ `xet_lai_cach_lam` mới cho từng lớp trước khi vá tiếp; chưa chạm lần thứ năm.

**Đã kiểm và sạch**

- `ops/don_rac_test.py --mot-ca <ID>`: **104/104 ca, từng rc=0**, chạy hai worker. [Log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/cases.log:1).
- `focused.py`: **19/19 đột biến mới**, **18/18 đối chứng lỗi vô can**, rc=0. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/focused.jsonl:1).
- T7: **giữ 48/48**; T8: **13/13**, cả hai rc=0 và đã kiểm từng dòng kết quả. [Lệnh đo](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/compatibility.json:1).
- Diff-check, Ruff F trên hai tệp, doctrine-scan và adr-song: **rc=0**. Classifier: `sensitive`; patch đúng hai tệp, **271 dòng thêm**. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/gates.jsonl:1).
- HEAD/tree/spec không đổi; tracked và untracked sạch. [Snapshot cuối](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/source-final-snapshot.json:1).

**Không đo được**

- **Failed:** bất biến nguồn đọc tại C01, tiêu chí T5 tại C02; đột biến bổ sung H5 sống sót tại C03.
- **Not_run:** toàn bộ 265 đột biến và bảy tự kiểm cũ; T3 kho thật; Windows T4/T5; CI; Ruff pin/probe; xác thực thật và commit-graph hỏng.
- **Skipped:** không có trong tập đã chạy.
- Model/effort phục vụ chưa đo độc lập. Snapshot đầu chưa ghi ignored, nên không khẳng định đối chiếu ignored đầu–cuối. Phép đo T5 trên Linux chỉ kiểm logic tiêu chí, không thay nghiệm thu Windows.

KET_LUAN: changes_requested
