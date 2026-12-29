VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/2ffac31b/ket-qua.json). Lệnh `packet_loop.py kiem-verdict … --truoc …/dac_ta-2.json` trả **rc=0, HỢP LỆ**.

Review đặc tả tại HEAD `3cbedd5030032b84db1c73aa0d8b47e8c9d67045`, tree `5864eeb3bbfc50b425bd082bd7f80aa21214145f`; băm đặc tả khớp yêu cầu. Reviewer: `codex / openai / codex_service / machine`, run `2ffac31b`. Kho nguồn không có thay đổi quan sát được.

**Bảng lớp**

“Số chỗ” đếm các mục hợp đồng, hàm và nhóm ca trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/scope.md:1); các lớp có thể giao nhau.

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `neo-nguon-ref-may-chu` | Đọc bằng chứng và thao tác trên đúng nguồn máy chủ. | 30 | C04, C06 | Mở | P2 |
| `neo-hop-dong-doi-tuong` | Phân biệt đối tượng, kiểu và tên ref khi nguồn đúng. | 12 | — | Sạch trong phạm vi đo | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Thước chấm đúng và không tính phần chưa đo là đạt. | 23 | C02, C05, C07 | Mở | P2 |
| `kho-khong-doc-duoc-va-bien-nhan` | Giữ kho không đọc được và ghi nhận đúng. | 8 | — | Sạch | — |
| `tuong-thich-kho-hop-le` | Các dạng kho hợp lệ tiếp tục hoạt động. | 11 | — | Các dạng Linux đạt; cấu hình thuộc C04 | — |
| `pham-vi-tham-quyen-ke-thua` | Giữ đúng phạm vi, thẩm quyền và lịch sử lớp. | 10 | — | Phải áp dụng dừng cứng | — |

**Windows:** M3 bước 1 không khớp vì không thuộc làn lưu trữ. Bước 2 khớp vì đặc tả khai `windows: required`. Dừng tại bước 2: **required**. Chưa chạy T4/T5 trên Windows.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| C02 | **VÁ SINH LỖI MỚI** | T5a bắt được biểu hiện đọc nhầm kho cha cũ, nhưng T5 mới bỏ chấm worktree mất `.git`, vẫn chấp nhận kết cục sai. [Phản chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/t5-extended.jsonl:4). |
| C04 | **VÁ HỜ** | §4 mô tả đúng các lỗi nền cũ, nhưng chưa khai hồi quy do ghim gitdir làm đổi lựa chọn `includeIf`. Nền xoá đúng A; bản thử xoá nhầm B. [Đối chiếu](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/includeif.jsonl:5). |
| C05 | **VÁ HỜ** | Biến thể symlink bị xoá, nên mô phỏng lỗi tạo symlink cho rc=0 với **0 lần thử**. Khôi phục biến thể: Linux đạt; lỗi dựng ca trả rc=4. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/harness.jsonl:1). Cắt acceptance không được tính là vá thật theo protocol §8.3. |

**C02 — P2 — `oracle-dot-bien-dung-nguyen-nhan`: T5 đạt dù bỏ chấm worktree hỏng**

[Đặc tả:138](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r3.md:138) dùng chương trình T5 làm tiêu chí nghiệm thu, nhưng [do_t5.py:44](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU/do_t5.py:44) miễn chấm mọi mục không còn `.git`.

Dựng worktree đã đăng ký rồi xoá tệp `.git`: công cụ đúng ghi `khong_do_duoc/D8.neo`. Đột biến công cụ thành `se_lam` vẫn được T5 chấm **rc=0**, vì hai clone đối chứng đã đủ hai cột. Probe buộc đo worktree này trả **rc=3**; bỏ probe lại rc=0. [Script đã chạy](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/repro_t5.py:1), rc=0.

**Vá chung:** phân biệt thư mục thường với clone/worktree bằng inventory độc lập; không suy “ngoài phạm vi” chỉ từ việc thiếu `.git`. Thêm ca mất `.git`, thư mục thường và hai clone đối chứng; đột biến miễn chấm phải làm tiêu chí đỏ. Tránh sửa thành cách chấm khiến thư mục thường hợp lệ bị báo sai.

**C04 — P2 — `neo-nguon-ref-may-chu`: ghim gitdir làm đổi cấu hình và xoá nhầm máy chủ**

Chỗ đặc tả: [H1:51](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r3.md:51), [ranh giới tin cậy:88](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r3.md:88).

Trên Git 2.43, `includeIf "gitdir:<gương>/"` khớp khi mã nền tự nhận diện kho bare, nhưng không khớp khi bản thử truyền `--git-dir=<gương>`. Cùng cấu hình và hai máy chủ bare cục bộ:

- Nền xoá đúng nhánh ở A, giữ B, **rc=0**.
- Bản thử bỏ cấu hình điều kiện, xoá nhánh ở B rồi mới báo đọc lại A lỗi, **rc=4**.
- Nhánh ở B chưa gộp và không có tag lưu trữ: không đạt D5(1).

[Ma trận 12 tổ hợp](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/includeif.jsonl:1) còn đo được cấu hình cho phép fetch hợp lệ chuyển từ rc=0 sang rc=128. Đây là hồi quy so với nền; lời khai §4 hiện chưa đủ.

**Vá chung:** bảo toàn ngữ cảnh chọn cấu hình khi ghim kho, dùng chung cho `git()` và quét lease. Probe thêm `/.` vào gitdir bare khôi phục cả hai hành vi trên Linux; bỏ probe tái hiện lỗi. Cần ca cấu hình điều kiện, đối chứng bình thường và đột biến bỏ bảo toàn ngữ cảnh. Probe chưa chứng minh tương thích Windows; không cần cấm toàn bộ cấu hình đổi URL.

**C05 — P3 — `oracle-dot-bien-dung-nguyen-nhan`: bỏ biến thể chưa đóng finding**

[Đặc tả:114](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r3.md:114) bỏ symlink khỏi acceptance. Phép đo xác nhận ca hiện tại không thử biến thể đó. Đây là thu hẹp phép đo, không phải bằng chứng đóng theo [protocol:1026](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/docs/PROTOCOL_DA_PHIEN.md:1026).

**Vá:** khôi phục biến thể, báo lỗi dựng ca rõ ràng và giữ phần Windows chưa đo. Đối chứng từ chối tạo symlink phải ra `TIN_DUNG_GIA`; đột biến nuốt lỗi phải bị phát hiện, không được tính lỗi setup là giết đột biến.

**C06 — P3 — `neo-nguon-ref-may-chu`: bản thử lẫn ref gốc với namespace**

[H3:60](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r3.md:60) viết đúng `refs/tags/*`, nhưng [bản thử:89](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU/ban-thu-r3.patch:89) hỏi tiền tố `refs/tags`, nhận cả ref tên đúng `refs/tags`.

Ref dư này tồn tại qua fetch/prune; khi trỏ commit riêng, clone bị gỡ với **rc=0** dù máy chủ không giữ commit. [Phản chứng và đối chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/namespace.jsonl:4). Cùng cơ chế khiến ba ref gốc `refs/worktree`, `refs/bisect`, `refs/rewritten` dùng chung làm giữ thừa worktree. [Sáu phép đo](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/worktree-namespace.jsonl:1).

**Vá chung:** dùng ranh giới namespace có dấu `/` cuối; thêm ca ref gốc, ref con hợp lệ và commit tổ tiên. Probe đạt; bỏ dấu `/` tái hiện. Xếp P3 vì H3 đã nói đúng, lỗi nằm ở bản thử.

**C07 — P3 — `oracle-dot-bien-dung-nguyen-nhan`: m13n9 bỏ mã thoát**

[Đặc tả:128](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r3.md:128) yêu cầu lượt dừng là lỗi vô can, nhưng [bản thử:347](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU/ban-thu-r3.patch:347) bỏ `rc`.

Đột biến công cụ trả rc=3 sau khi ghi biên nhận khiến ca vẫn xanh, hạng `SONG_SOT`. Kiểm rc trước khi chấm biên nhận cho **rc=4**; bỏ kiểm lại rc=0. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/harness-guard.jsonl:1).

**Vá chung:** kiểm trạng thái lượt chạy trước mọi phép chấm; thêm tự kiểm lỗi sau khi đã xuất biên nhận. Kỳ vọng `TIN_DUNG_GIA`, không phải `GIET`. Đây cũng chỉ là lỗi bản thử.

**Đã kiểm và sạch**

- `--mot-ca`: **105/105 ca**, từng rc=0; **21/21 đột biến mới**, **25/25 tự kiểm** đúng hạng.
- T5a **7/7**, T7 **48/48**, T8 **13/13**.
- H5 theo packet giữ kho hỏng, vẫn dọn clone đúng packet; consumer D5 nhận biên nhận hợp lệ.
- `git diff --check`, Ruff F không cache, `doctrine-scan`, `adr-song`: **rc=0**. Classifier: `sensitive`; đúng hai tệp, **297 dòng thêm**. [Log gate](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2ffac31b/gates.jsonl:1).

§8 khai E4/E5 phù hợp. Hai lớp mở đã tới lần xuất hiện **5** theo lịch sử kế thừa: **dừng cứng, tách theo ADR-0069 Q3/Q4; không tiếp tục vá trong packet cũ**.

**Không đo được**

- **Failed:** C02/C04; các sai lệch bản thử C06/C07 đã tái hiện.
- **Not_run:** 246 đột biến còn lại, T3 kho thật, Windows T4/T5, CI, xác thực thật, Ruff pin/probe.
- **Skipped:** không có trong 105 ca Linux; biến thể C05 đã bị loại khỏi tập ca.
- Model/effort phục vụ chưa đo độc lập. Snapshot không đọc nội dung `.codex` và không chứng minh mọi thao tác giữa hai mốc. Tag lịch sử #2140 không có trong clone; phần đếm mang sang dùng hồ sơ đặc tả đã giao.

KET_LUAN: changes_requested
