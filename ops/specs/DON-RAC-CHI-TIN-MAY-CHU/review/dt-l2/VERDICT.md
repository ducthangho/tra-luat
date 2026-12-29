VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/253be2c1/ket-qua.json). Lệnh `packet_loop.py kiem-verdict … --truoc …/dac_ta-1.json` trả **rc=0, HỢP LỆ**.

Review đặc tả r2 tại HEAD `151401a4db754afe833ecc6937aed7dbc2ed6dda`, tree `77ff068c50ea281c17bfb177e20fbed02cbe4543`; băm đặc tả khớp yêu cầu. Reviewer: `codex / openai / codex_service / machine`, run `253be2c1`. Phép đo chạy trên Linux, Python 3.13.18, Git 2.43.0.

**Bảng lớp**

“Số chỗ” đếm các mục hợp đồng, hàm và nhóm ca được liệt kê trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding hiện tại | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `neo-nguon-ref-may-chu` | Bằng chứng và thao tác phải thuộc đúng kho máy chủ. | 27 | C04 | Mở | P2 |
| `neo-hop-dong-doi-tuong` | Phân biệt đúng đối tượng, kiểu và tên ref. | 10 | — | Sạch khi nguồn đúng | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Thước chấm đúng chốt và không che phần chưa đo. | 17 | C02, C05 | Mở | P2 |
| `kho-khong-doc-duoc-va-bien-nhan` | Kho không đọc được được giữ và ghi nhận đúng. | 8 | — | Sạch trong phép đo | — |
| `tuong-thich-kho-hop-le` | Các đường dùng hợp lệ tiếp tục hoạt động. | 10 | — | Các dạng Linux đã đo đạt; xác thực thật chưa đo | — |
| `pham-vi-tham-quyen-ke-thua` | Phạm vi, authority và lịch sử lớp đúng luật. | 9 | — | Sạch về hợp đồng | — |

**Windows:** M3 bước 1 không khớp vì không thuộc làn lưu trữ. Bước 2 khớp vì [đặc tả khai `windows: required`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r2.md:11). Dừng tại bước 2: **required**. T4/T5 Windows chưa chạy.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| C01 | **ĐÃ VÁ THẬT** | Bốn dạng gương đều giữ nhánh có lease bằng `D5.4`, vẫn xoá nhánh đối chứng. `GIT_DIR` được bỏ cả khi thành công, `Chan` và ngoại lệ khác. [Sáu phép đo](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/lease-check.jsonl:1); đột biến `lease_tu_tim_kho` bị `GIET`. |
| C02 | **VÁ SINH LỖI MỚI** | Bảng mới chấp nhận đúng các chốt đứng trước neo, nhưng phép kiểm HEAD mới tại T5 đọc nhầm kho cha. [Phản chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/t5-r2.jsonl:5). |
| C03 | **ĐÃ VÁ THẬT** | Đột biến `hong_ghi_giu` bị bắt đúng bởi `m13n5`, với tín hiệu trạng thái sai `giu/D8.neo`. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/focused.jsonl:20). |

Đóng biểu hiện C01 chưa đóng lớp nguồn máy chủ, vì C04 là biểu hiện mới của cùng lớp.

**C02 — P2 — `oracle-dot-bien-dung-nguyen-nhan`: T5 dùng phép đối chiếu HEAD có thể đọc kho cha**

Chỗ trong đặc tả: [bảng T5, dòng 137](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r2.md:137).

Dựng clone có commit riêng, nằm trong một kho khác, rồi làm mất `.git/HEAD`:

- Công cụ trả `khong_do_duoc/D8.neo`, giữ clone và tiếp tục xử lý clone đối chứng — đúng H5.
- `git rev-parse HEAD` chạy tay tại clone trả **rc=0**, nhưng HEAD thuộc kho cha.
- Lệnh ghim đúng gitdir của clone trả **rc=128**.

Do đó bảng T5 chấm sai hành vi đúng. Đã tái hiện cả khi `core.worktree` của kho cha trỏ vào clone. Script `t5_r2.py` trả **rc=0**, xác nhận hai phản chứng.

**Đề xuất:** sửa chung phép đo độc lập của T5 để ghim gitdir/worktree và môi trường tương ứng với kho được xét; tách lỗi đo khỏi kết luận về đối tượng riêng. Ca cần có kho hỏng nằm dưới kho cha và kho bình thường. Đột biến bỏ ghim phải làm ca đỏ; đột biến bỏ kiểm neo vẫn phải bị bác khi clone có commit riêng nhưng trả `se_lam` — [đã đo](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/h5-packet.jsonl:3). Không lấy chính kết luận của công cụ làm oracle.

**C04 — P2 — `neo-nguon-ref-may-chu`: H1/H2 chưa ràng buộc nguồn và đích Git qua cấu hình đổi URL**

Chỗ trong đặc tả: [H1, đặc biệt hàng `ls-remote`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r2.md:37), [H2–H3](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r2.md:49).

`ls-remote` vẫn đọc cấu hình Git dù nhận URL tường minh. `fetch`/`push` chạy trong gương, còn `ls-remote` chạy ở thư mục hiện hành. Một cấu hình `includeIf gitdir` hợp lệ có thể làm chúng dùng các địa chỉ khác nhau.

Phản chứng dùng hai máy chủ bare **cục bộ**, A là đích được truyền; cấu hình thử được đưa qua `GIT_CONFIG_GLOBAL`, không sửa object/ref của gương:

| Cấu hình | Kết quả trên r2 |
|---|---|
| `insteadOf` đổi nguồn fetch thành B; A/B có cùng heads, chỉ B giữ tag của commit riêng | So heads vẫn đạt; clone bị gỡ, **rc=0**, dù A không có commit ấy. |
| `pushInsteadOf` đổi đích ghi thành B | Nhánh ở B bị xoá; nhánh ở A còn nguyên. Đọc lại A báo lỗi **rc=4**, sau khi đã xoá nhầm B. |

Các đường liên quan nằm tại [đồng bộ gương](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:146) và [push/readback](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:421). [Ma trận 12 tổ hợp](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/transport-matrix.jsonl:1) trả **rc=0**: tái hiện được lỗi và các đối chứng.

Đây là **lỗi nền còn tồn tại**, không phải hồi quy mới của r2. Tuy nhiên, §4 chưa khai nó ngoài phạm vi, và làm đúng đặc tả vẫn có thể dùng bằng chứng hoặc xoá ref của kho khác.

**Đề xuất vá cả lớp:** đặt một ràng buộc chung cho mọi truy cập máy chủ, xác minh đích đọc và đích push thuộc cùng kho đã cấp trước thao tác phá huỷ. Không mặc định URL đầu vào chứng minh điều đó. Bổ sung ca `insteadOf`, `pushInsteadOf`, cấu hình có điều kiện và đối chứng bình thường. Probe từ chối cấu hình đổi đích đã ngăn cả hai kết quả sai; bỏ probe tái hiện lỗi. Khi thiết kế bản vá thật cần giữ các cấu hình xác thực và đổi giao thức hợp lệ; probe này chưa chứng minh phần tương thích đó.

**C05 — P3 — `oracle-dot-bien-dung-nguyen-nhan`: `m13n10` xanh dù bỏ biến thể symlink bắt buộc**

[Đặc tả yêu cầu biến thể symlink](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU-r2.md:101), nhưng [bản thử bắt `OSError` rồi `continue`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-TIN-MAY-CHU/ban-thu-r2.patch:371).

Mô phỏng lỗi quyền tạo symlink trên fixture thật: `m13n10` vẫn trả **rc=0**, không thông báo phần chưa đo. Thay handler bằng lỗi dựng ca rõ ràng cho **rc=4 / `TIN_DUNG_GIA`**; bỏ handler ấy lại xanh. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/symlink-oracle.jsonl:1).

**Đề xuất:** phản ánh biến thể không dựng được thành chưa đo/lỗi setup, khiến tiêu chí bắt buộc không được tính đạt. Giữ ca mô phỏng từ chối symlink và đột biến nuốt lỗi; không chuyển lỗi setup thành tín hiệu giết đột biến. Đây là lỗi bản thử nên xếp P3.

**Đã kiểm và sạch**

- **105/105 ca**, từng rc=0; **21/21 đột biến mới** bị giết và **25/25 tự kiểm** đúng hạng. [Ca](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/cases.jsonl:1), [đột biến](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/focused.jsonl:1).
- T7 giữ **48/48**; T8 **13/13**, cả hai rc=0.
- H5 theo packet giữ kho hỏng, tiếp tục dọn clone thuộc packet; consumer D5 chấp nhận mục ấy trong bộ biên nhận hợp lệ.
- Diff-check, Ruff F không cache, doctrine-scan và adr-song đều **rc=0**. Classifier `sensitive`; patch đúng hai tệp, **302 dòng thêm**. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1-data/gates.jsonl:1).
- HEAD/tree/băm đặc tả và các trường snapshot đầu–cuối khớp.

Hai lớp mở hiện xuất hiện lần **4** theo số đếm kế thừa. ADR-0069 Q4 yêu cầu mục sổ `xet_lai_cach_lam` mới cho lượt này trước khi vá tiếp; chưa chạm lần thứ năm.

**Không đo được**

- **Failed:** tiêu chí T5 tại C02, ràng buộc nguồn/đích tại C04; test xanh giả tại C05.
- **Not_run:** 246 đột biến còn lại, T3 kho thật, Windows T4/T5, CI, Ruff pin/probe, xác thực thật và commit-graph hỏng.
- **Skipped:** không có trong tập ca Linux đã chạy; C05 đo riêng việc bỏ biến thể âm thầm.
- Model/effort phục vụ chưa đo độc lập. Snapshot không băm nội dung ignored và không chứng minh mọi thao tác giữa hai mốc.

KET_LUAN: changes_requested
