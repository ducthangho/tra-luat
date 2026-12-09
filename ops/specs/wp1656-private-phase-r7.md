# WP1656 r7 — Sửa và review theo lớp đến khi đóng toàn bộ finding

packet_id: wp1656
revision: 7
windows: required
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

Định danh lâu dài là issue #1656. Bí danh lịch sử WP1634-B của các manifest cũ được nối 1:1 vào issue này; mọi call, lớp, source SHA và biên nhận được kế thừa.
Hồ sơ lịch sử của Packet #1656: đặc tả revision 5 ở `d78b36b571391e303461172e0da241970b542cb0:ops/specs/wp1656-readiness-r5.md`, SHA-256 `3b9363e510ab79e54eabbaa0f05dfc818c7c96a90994dad09bbe2c8a3923baf8`. Kế thừa mọi tiêu chí sản phẩm áp dụng, lịch sử, nguồn review, số lượt đã dùng. Mục tiêu bổ sung là 0 P0/P1/P2/P3 mở; chủ kho không chọn miễn P3.

Mốc nguồn `db545b3aabf472bb7ae007cba7119c2a9b0f05ff`, tree `49ef131713bf37403d68311fa3d8bd6f74b4d6fb`, nền sản phẩm tại lúc lập hồ sơ `12b315d2b0737e9bd7bf13226096f56e007d11c2`. Pha riêng bắt đầu từ generation 6; lease sinh sau khi kiểm lại holder/base. SHA kế nhiệm được ghi tại các handoff hữu danh, kèm cả cây, cha, nhánh và source bundle. Lịch sử gốc vẫn đọc được. [Verdict đầu vào](https://github.com/ducthangho/tra-luat/issues/1656#issuecomment-7523145394)

Revision 7 kế thừa bytes đặc tả kỹ thuật revision 6 tại `8f9a4604da008eff5672907ac1560d761fb7bf67:ops/specs/wp1656-close-classes-r6.md`, SHA-256 `e3ad4839eb7e1fbfe54f3ff7df26ec305e25f1b48f5dd79dea46b1b56c1cc030`. Thay đổi có chủ đích là điều kiện mở phiên vá kỹ thuật riêng. Đồ thị tích hợp công khai giữ thứ tự A → B → C.

## Phạm vi sửa

- `ops/ci_provenance_test.py`
- `ops/registry_journal.py`
- `ops/cloud_agent_creds_test.py`

Bổ sung duy nhất producer `ops/cloud_agent_creds_test.py` vào phạm vi tương đối với hồ sơ trước, để ghi bằng chứng về đột biến BO_QUA bị loại khỏi mẫu số bởi CHI_NEN ngay cả khi các ca gốc đều đạt. Chỉ sửa phần báo cáo kết quả test. Không sửa xác thực, credential hoặc code sản phẩm cloud. Nếu holder có giao thì chờ release/điều phối hợp lệ mới cấp quyền tệp này.

## Bảng nguồn cho từng finding

| Slug nguồn trong sổ M1/M2 | Mức | Nhóm thao tác |
|---|---|---|
| `identity-git-config-get-unset-aborts` | P2 | `dinh-danh-moi-truong` |
| `cloud-defer-prefix-allowlist-chi-nen-blind` | P3 | `phan-loai-do-phu` |
| `gate-output-chi-posix-word-only-names` | P3 | `phan-loai-do-phu` |
| `deferred-marker-eol-anchor-crlf` | P3 | `phan-loai-do-phu` |
| `baseline-skip-scans-returned-output` | P3 | `phan-loai-do-phu` |
| `journal-docstring-overstates-digest-only` | P3 | `hop-dong-du-lieu` |

Slug nguồn không đổi. Nhóm thao tác là cách phối hợp bản vá, không tự gộp các lớp để đổi mẫu số. Nếu reviewer chứng minh cùng một lớp gốc, bắt buộc bảng nối hai chiều, lý do và đối chiếu trên nguyên tập finding theo §8.3.

## Nghiệm thu

B nhận mã A `d3a998af428cd7c6355eeb4c0013f0ef63aae132` đã được AGY duyệt và mã B lịch sử `db545b3aabf472bb7ae007cba7119c2a9b0f05ff`. Điểm xuất phát riêng `697eb7e2920b6b9400ac0392ad6bb0810ec89ee9`, tree `ebe7faa8168db4731759ae612f6045e456eb14de` có hai cha theo đúng thứ tự A rồi B cũ. Chỉ chấp nhận candidate chứa đủ lịch sử cha. Xác minh không có chênh ngoài write set từ tiền nhiệm đã ghim đến candidate, kể cả mã B/C lịch sử. Chạy trên worktree/nhánh riêng, cấp một lease writer rồi một lease reviewer chỉ đọc trên SHA kết quả. Chỉ tiếp tục khi có quyền rõ ràng cả hai đầu. Source chỉ ra khỏi worktree riêng qua bàn giao đã cấp phép. Cổng tích hợp công khai theo §5 tiếp tục đòi tiền nhiệm thực sự integrated. Mọi tích hợp, đổi base, push product hoặc merge nằm ngoài pha này.


- **phan-loai-do-phu**. Nguồn tín hiệu hoãn hoặc skip, phạm vi suite và mẫu số. Đo PO/Windows, LF/CRLF, tên chứa dấu gạch nối/chấm, nhãn cloud tương lai, BO_QUA của mutation theo CHI_NEN khi mọi ca gốc đạt, summary được rút gọn khác raw stdout. Đối chứng âm gồm cùng chuỗi ở suite khác và dòng log tường thuật. Không cấp lại receipt thiếu coverage.
- **dinh-danh-moi-truong**. Khóa cấu hình Git không đặt là dữ liệu đầu vào hợp lệ trên đường fresh. Giữ hai phép N1 đã ghi. Cây sửa: mỗi khóa riêng không có trả kết quả xác định, chạy fresh và tắt reuse; lỗi Git khác rc1 phải giữ fail-closed. Ba khóa đủ vẫn nhận đúng giá trị; kiểm trong máy Linux và Windows.
- **hop-dong-du-lieu**. Các thuộc tính thực tế trong payload phải khớp mô tả và giới hạn. Đối chiếu producer / consumer, nguyên bytes sidecar đã xác thực và digests, kiểu dữ liệu và giới hạn, không mô tả chỉ gửi digest khi payload có kèm native.

Mỗi ca nêu source SHA, argv, rc, stdout băm, trước/sau cùng đầu vào, đối chứng dương và âm, OS và phần chưa đo. Test riêng có thể đặt trong gói fixture bất biến ngoài checkout. Ưu tiên regression lâu dài trong các tệp đã được cấp. Giữ trần 6 tệp và +450 mỗi packet trên đúng diff sản phẩm; không chia lịch sử, chọn nền giả hay nén mã để qua cổng. Nếu không đạt mà không có thiết kế đo được trong trần, dừng để báo số thực và phần E2 cần quyết.

Theo ADR-0060 M1/M2, ADR-0068 Q1 và protocol §8.3: mỗi finding có đúng một class_slug, kiểm các chỗ tương tự trên toàn cây; bảng lớp bắt buộc cả khi approve. Từ lượt 2, phân từng finding nguồn bằng đúng ĐÃ VÁ THẬT / VÁ HỜ / VÁ SINH LỖI MỚI / CHƯA VÁ; ghi cả finding mới, cấp độ, nguyên nhân, kết quả test và |F|/|U| xuyên revision. Với lớp xuất hiện ở ba lượt, trước khi vá tiếp phải lập checkpoint xet_lai_cach_lam theo ADR-0067. Không gọi reviewer trên SHA cũ nếu đang chuẩn bị SHA mới. Approval phải neo đúng SHA cuối và bảng xác nhận mọi lớp đã đóng.

Áp quy trình M3, M5, M6, E5 và nghiêm ngặt K0–K7/K2b theo loại thay đổi; chỉ phát AGY Claude sau khi Codex có SHA bản vá. Pha hiện tại dừng tra Usage và giữ các vị trí GitHub Code Review chưa dùng. K3 công khai vẫn là điều kiện riêng. Rà cả thực tế nền PR và nhánh tích hợp. Chưa đủ cổng thì giữ draft. Không merge, land hoặc bật cờ; phép đo trước rollout là cổng độc lập.
