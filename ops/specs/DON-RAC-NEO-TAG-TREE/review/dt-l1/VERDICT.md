VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/9a4b1931/ket-qua.json). Lệnh `python3 -B .claude/dev/packet_loop.py kiem-verdict <tệp>` trả **rc=0**, xác nhận `HỢP LỆ`.

Review đặc tả r1 trên:

- HEAD: `f296c335e27864beebeba5ab1d9b4ac4a28ff9ea`
- Tree: `9a59adac24a4928c5bd084ed99f31322344de7a3`
- SHA-256 đặc tả: `e8cf6d1a9ec7b59ba2434f1f2a30fe42e6d18989ecc47c4c579d5b01ba72fc85`
- Reviewer: `provider=codex`, `model_family=openai`, `execution_surface=codex_service`, `transport=machine`. Model phục vụ thực tế không đo độc lập.
- Kho được giao vẫn sạch; bản thử và phép đo nằm trong `nhap/review-2140`.

**Bảng lớp**

“Số chỗ” đếm mục hợp đồng, hàm hoặc nhóm kiểm đã quét; không phải số phản chứng.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất mở |
|---|---|---:|---|---|---|
| `neo-hop-dong-doi-tuong` | Tiêu chí xoá phải giữ đúng loại dữ liệu mà bất biến cam kết bảo toàn. | 6 | C01 | Mở | P2 |
| `neo-nguon-ref-may-chu` | Chỉ ref thực của máy chủ được dùng làm bằng chứng neo. | 6 | C02 | Mở | P3 |
| `oracle-dot-bien-dung-nguyen-nhan` | Lỗi không liên quan không được tính là giết đột biến đúng nguyên nhân. | 9 | C03 | Mở | P3 |
| `neo-thu-thap-head-ref` | HEAD và tập ref cần bảo vệ không bị bỏ sót. | 4 | — | Sạch trong phạm vi đo | — |
| `tag-khong-commit-khong-dung` | Tag hợp lệ trỏ tree/blob không làm dừng cả lượt. | 5 | — | Sạch | — |
| `b1-guong-va-kho-hong` | B1 dùng đúng tập heads/tags; hệ quả bỏ đọc đối tượng cục bộ được khai đúng. | 4 | — | Sạch trong phạm vi đo | — |
| `tham-quyen-ke-thua-va-nen` | E4/E5, kế thừa và Windows tuân theo ADR tương ứng. | 5 | — | Sạch về hợp đồng | — |

**Windows:** M3 bước 1 không khớp vì đây không phải làn lưu trữ M8. Bước 2 khớp vì đặc tả khai `windows: required` tại dòng 11. Dừng ở bước 2: **required**; không dùng bước miễn tài liệu. Chưa chạy Windows.

**C01 — P2 — `neo-hop-dong-doi-tuong`: B2 và ca m13n3 vi phạm chính bất biến “mọi đối tượng”.**

Chỗ trong đặc tả: [dòng 30](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-r1.md:30), dòng 34 và [dòng 71](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-r1.md:71).

Một annotated tag chứa đối tượng riêng: thông điệp, người tạo và có thể chữ ký. Bóc nó về commit rồi chỉ kiểm commit không chứng minh đối tượng tag đã được máy chủ giữ.

Phản chứng bằng kho Git thật: tạo tag chú thích cục bộ trỏ commit đã lên máy chủ; lặp với tag lồng hai lớp. Máy chủ thiếu các đối tượng tag, nhưng `neo=True`, `may --ap-dung` trả rc=0, xoá clone và không tạo sao lưu. Xem [probe.jsonl:7](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140/probe.jsonl:7). Hai ca kiểm nguyên văn bất biến đều đỏ bằng `TinHieuChotCa`, rc=3: [contract_repro.jsonl:1](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140/contract_repro.jsonl:1).

Đây là mâu thuẫn hợp đồng, không phải hồi quy mới của B1: làm đúng ca m13n3 vẫn làm mất dữ liệu mà dòng 30 tuyên bố bảo toàn.

Đề xuất sửa tập trung tại §2: chốt đơn vị bảo toàn. Nếu giữ “mọi đối tượng”, phải kiểm cả đối tượng annotated tag và sửa kỳ vọng m13n3. Nếu chủ ý chỉ bảo toàn commit sau bóc tag, phải khai rõ ngoại lệ mất annotation/tag object và đồng bộ bất biến, nghiệm thu với ngoại lệ đó. Không thể giữ đồng thời hai lời hứa hiện nay.

Ca khoá: tag chú thích một lớp và nhiều lớp, đối tượng tag chưa có trên máy chủ, cây làm việc sạch; kiểm trạng thái clone và sao lưu. Đột biến đề xuất: bỏ kiểm đối tượng tag, chỉ giữ kiểm commit sau bóc. Rủi ro khi vá là giữ nhầm tag đã thực sự được máy chủ neo qua một tag lồng khác; cần đối chứng đó.

**C02 — P3 — `neo-nguon-ref-may-chu`: bản thử còn tin ref ngoài tập máy chủ ở B2.**

Chỗ hợp đồng: §2 B1/B2 và §9. Chỗ mã: [don_rac.py:559](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:559), [don_rac.py:806](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:806).

`dung_guong` đồng bộ heads/tags nhưng không loại mọi namespace khác. B2 dùng `--not --all`, nên ref dư trong gương vẫn được tính là neo.

Đã dựng gương bằng công cụ, fetch thêm remote bình thường, rồi xoá nhánh trên máy chủ. Ref `refs/remotes/origin/old` còn trong gương; đồng bộ lại vẫn thành công; clone được xoá dù commit không còn được ref máy chủ nào giữ. [Bằng chứng: probe.jsonl:5](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140/probe.jsonl:5).

Quét cùng lớp còn thấy `xu_ly_nhanh_cuc_bo` tin `origin/master` trong kho cục bộ. Phản chứng cho thấy nhánh chứa commit máy chủ chưa có vẫn bị xoá khi tracking ref cục bộ trỏ tới commit ấy. [probe.jsonl:6](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140/probe.jsonl:6).

Xếp P3 theo yêu cầu review: B2 đã nói đúng “ref máy chủ”; đây là lỗi bản thử/mã nền, không tự nâng thành lỗi đặc tả. Đề xuất dùng chung phép kiểm reachability từ tập heads/tags đã đồng bộ; ghi nhận riêng phạm vi sửa nhánh cục bộ. Ca khoá cần gương có ref dư và đối chứng ref thật trên máy chủ; đột biến đổi tập nguồn trở lại `--all` phải làm đỏ. Không mở rộng quyền ghi của packet chỉ từ finding này.

**C03 — P3 — `oracle-dot-bien-dung-nguyen-nhan`: ba ca mới nhận lỗi dựng gương vô can là `GIET`.**

Chỗ hợp đồng: §6, đặc biệt T2. Chỗ mã: [don_rac_test.py:253](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac_test.py:253), `phan_hang`, `_m13n` trong bản thử.

Đã tiêm `Dung(3, "UNRELATED_SETUP_FAILURE")` ngay đầu `dung_guong`, trước khi xét tag. Cả ba ca m13n đều bị chấm `GIET`, vì mọi rc lệch kỳ vọng được chuyển thành `TinHieuChotCa`. [focused.jsonl:15](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140/focused.jsonl:15).

Bảy đột biến mới thực tế đều chết ở biểu hiện phù hợp; finding này không phủ nhận kết quả đó. Nó chứng minh bộ phân hạng chưa đủ để bảo đảm lời khai “đúng lý do”. Ngoài ra m13n3 bỏ qua kết quả clone thứ hai, dù §6 yêu cầu chứng minh lượt tiếp tục.

Đề xuất sửa tại helper chạy ca: phân biệt lỗi setup với lỗi tại chốt đang đo; thêm đối chứng lỗi vô can cho cả ba m13n, yêu cầu `TIN_DUNG_GIA`; kiểm kết quả clone thứ hai trong m13n3. Giữ riêng dấu hiệu cho đột biến cố ý ném `Dung` tại B3, tránh phân loại nhầm chính lỗi cần bắt thành lỗi hạ tầng.

**Đã kiểm và sạch**

- Năm ca đích đạt **5/5**; bảy đột biến mới và hai đột biến stash/tag cũ đạt **9/9**. Trên mã nền, m13n1/m13n2 đỏ, m13n3 xanh đúng số đo T1.
- HEAD rời, stash, nested tag trỏ commit riêng, tracking ref riêng, notes, replace, worktree liên kết và clone nông giữ đúng dữ liệu riêng trong các phản chứng.
- Tag tree/blob trên máy chủ không làm dừng B2 khi HEAD là tổ tiên không được ref trỏ trực tiếp; clone thứ hai vẫn được xử lý.
- Tag máy chủ bị xoá hoặc đổi trước lần đồng bộ được phản ánh đúng. Tag lồng trỏ tree trên máy chủ qua B1.
- §2 “Khác biệt nhỏ” được tái hiện: thiếu đối tượng tag cục bộ đã có trên máy chủ thì clone được gỡ; thiếu đối tượng HEAD thì chốt `status` sau đó dừng rc=3, clone còn nguyên.
- E4 khai chạm và E5 khai không chạm phù hợp ADR-0067. `khong_ap_dung` ở §9 phù hợp phạm vi kế thừa sau dừng cứng của ADR-0069 Q3; merge #1790 đã nằm trong ancestry được giao.
- T5 có điều kiện đỏ cụ thể tại dòng 80; phải so phân loại từng clone với dữ liệu riêng đã kiểm độc lập, không dùng rc=0 làm oracle.
- `git diff --check`, Ruff F, `doctrine-scan`, `adr-song`: **passed, rc=0**. Lệnh và đầu ra lưu tại [checks.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140/checks.jsonl).

**Không đo được**

Windows T4/T5, CI, phép đo T3 trên clone đầy đủ của kho thật và toàn bộ T2: **not_run trong phiên này**. Không coi log được cung cấp là phép đo độc lập của reviewer. Không có phép đo nào được nâng từ `skipped` thành `passed`. Các phản chứng thất bại hợp đồng và đối chứng lỗi phân hạng được giữ nguyên trong log.

KET_LUAN: changes_requested
