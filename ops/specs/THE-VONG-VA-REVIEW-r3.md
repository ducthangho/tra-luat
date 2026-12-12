# THE-VONG-VA-REVIEW r3 — thẻ một trang chỉ dẫn đọc cho vòng vá và review
packet_id: THE-VONG-VA-REVIEW
revision: 3
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

Trạng thái: `proposed`, chưa đóng băng, chưa có Issue, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4).
Soạn 12-12-2026 theo skill `soan-spec` trên `origin/master` `a9b3c3d5a4806c40d0deb7fce4f5d8eb37c4d701`. Mọi số đo dưới đây
đo ngày 12-12-2026 (UTC) trên base ấy, trừ chỗ ghi khác. Phải đo lại trước mỗi bước công bố.

Revision 2 thay r1 (sha256 `f4767402…0135`, chưa từng đóng băng, chủ kho chưa duyệt băm) sau review đặc tả Codex lượt 1,
kết luận `changes_requested`, 14 finding. Mục 13 ghi cách xử lý từng lớp.
Revision 3 thay r2 (sha256 `20f809be…4b8c`) sau review lượt 2: 11 trên 14 lớp đã vá thật, còn F10 (nhãn vai ở thẻ dòng 15)
và F14 (độ phủ N5); r3 chỉ vá hai chỗ ấy.

## 0. Phạm vi cam kết, đọc trước

Packet này CHỈ thêm chỉ dẫn đọc. Nó cam kết ba điều đo được: thẻ tồn tại và không chép luật; `CLAUDE.md` nhập thẻ bằng
cú pháp `@`; `AGENTS.md` trỏ tới thẻ trước danh sách đọc. Nó KHÔNG cam kết agent tuân thủ, KHÔNG thêm cổng nào, và
KHÔNG đóng nợ `INV-12-CONG-VERDICT-THEO-LOP` của `ADR-0068`. Cổng đọc verdict theo lớp là việc của Issue #1470.

## 1. `packet_id` · `packet_issue`

`THE-VONG-VA-REVIEW`. `packet_issue`: CHƯA CÓ. Người có thẩm quyền mở Issue rồi ghi số vào lease.

Đặc tả nằm ở `ops/specs/THE-VONG-VA-REVIEW-r3.md` trên nhánh sổ sách (chỉ chứa `ops/specs/**` và `ops/leases/**`,
không tính là lần push code theo `ADR-0062` N4). Lease khai `spec_ref` ghim OID và `spec_path` đúng đường dẫn ấy, nên
ứng viên không chứa đặc tả và diff của ứng viên đúng ba tệp. Ba dòng đầu tệp này viết theo ngữ pháp định danh mà
`kiem-merge` K1 đọc khi lease có `spec_ref` (`.claude/dev/packet_loop.py`, hàm đọc spec của K1). `packet_id` trong
lease phải đúng chuỗi trên.

## 2. `nguon_cap_viec`

- Chỉ thị của chủ kho ngày 12-12-2026, nói trong phiên làm việc: làm thẻ quy trình, chỉ đổi hướng dẫn, không động mã,
  bớt bước thừa. Chỉ thị chưa nằm trên GitHub. Khi mở Issue, nó được ghi lại bằng comment ghi hộ theo mục *Comment ghi
  hộ* của `ADR-0067`, kèm nguyên văn.
- Căn cứ trong kho: `docs/adr/0068-bat-bien-protocol-va-review-theo-lop.md` mục *Bối cảnh* (gốc chung của 23 điểm
  lệch là phiên không nạp adapter, nghĩa vụ review chỉ sống bằng kỷ luật đọc) và mục *Nợ*, dòng
  `INV-12-CONG-VERDICT-THEO-LOP`.
- Không có dòng kế hoạch `tệp:dòng` và không có biên nhận hay packet cha. Đây không phải packet khắc phục.

Số đo nền: `git show a9b3c3d5a:CLAUDE.md | grep -c 'ADR-0060\|ADR-0068'` ra 0; cùng lệnh trên `AGENTS.md` ra 0;
`CLAUDE.md` dài 1.156 dòng (đơn vị: dòng của `wc -l`).

## 3. `review_class`

`sensitive`. Đo bằng `_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set: cả ba đường dẫn ra
`sensitive`, vì bảng cho phép của classifier không có đường nào trong ba đường này và đường không biết rơi về mức chặt
nhất. Protocol §8 lấy mức cao hơn giữa lời khai và classifier. r1 khai `routine` theo đuôi tệp là sai.

Hệ quả theo protocol §8: lượt review mã phải đạt `cross_approved` (Codex, chỉ đọc, trên đúng SHA) hoặc `human_audited`.

## 4. `write_set`

Ba tệp, không dùng ký tự đại diện:

1. `docs/THE_VONG_VA_REVIEW.md`: tệp MỚI, 60 dòng.
2. `CLAUDE.md`: thêm đúng 3 dòng, không xoá dòng nào. Dòng 3 là `@docs/THE_VONG_VA_REVIEW.md`, dòng 4 trống; một câu
   con trỏ ngay dưới tiêu đề mục "Protocol đa phiên".
3. `AGENTS.md`: thêm đúng 2 dòng (một câu và một dòng trống) giữa tiêu đề §1 và dòng "Theo thứ tự:". Không chạm §4,
   không chạm khối mã có rào.

Kích thước đo trên bản thử, `git diff --numstat`: 3 tệp, 65 dòng thêm, 0 dòng xoá (60 + 3 + 2).

## 5. `ngoai_pham_vi`

- Mọi tệp mã, hook, `.claude/settings.json`, `.claude/skills/**`, `.github/**`, `ops/**`: packet chỉ đổi hướng dẫn.
- `docs/PROTOCOL_DA_PHIEN.md` và mọi ADR: thẻ trỏ tới luật, không sửa luật. Sửa đơn vị khoá còn kéo theo mã cổng.
- Validator verdict theo lớp (finding F11 của review đặc tả): thuộc Issue #1470, chạm `.claude/dev/**`, là packet mã
  riêng có Windows và `full_mutant_audit`.
- Bảng đánh giá 67 ADR: là báo cáo gửi chủ kho, không vào kho. Bảng định tuyến duy nhất vẫn là protocol §20.
- Ô trạng thái của `ADR-0016` ở §20: lệch đã biết (`adr-song` đang tha), không sửa ở đây.

## 6. `muc_tieu`

- M1 (`docs/THE_VONG_VA_REVIEW.md`): một trang không quá 60 dòng, liệt kê các ADR dễ quên và các bước của vòng đặc tả,
  review offline, push, merge; mỗi bước trỏ mục nguồn; không chép con số trần; có khối dán vào lời gọi Codex review.
- M2 (`CLAUDE.md`): tệp nhập thẻ bằng một dòng `@docs/THE_VONG_VA_REVIEW.md` đứng riêng, ngoài khối mã, ở đầu tệp.
  Cam kết dừng ở chỗ dòng nhập có mặt và đích tồn tại.
- M3 (`AGENTS.md`): một câu trỏ tới thẻ, đứng sau tiêu đề §1 và trước dòng "Theo thứ tự:".

## 7. `nghiem_thu`

`B` là base của lease, `H` là ứng viên. Mọi lệnh chạy ở gốc kho tại `H`. Màu trên nền đo ở `a9b3c3d5a`.

| # | mục tiêu | phép đo và điều kiện ĐẠT | trên nền | đột biến làm nó ĐỎ |
|---|---|---|---|---|
| N1 | M1, M2, M3 | `git diff --numstat B H` có đúng ba dòng: `60 0 docs/THE_VONG_VA_REVIEW.md`, `3 0 CLAUDE.md`, `2 0 AGENTS.md` | đỏ (0 dòng) | thêm một tệp thứ tư, hay xoá một dòng cũ của `CLAUDE.md` |
| N2 | M1 | `wc -l < docs/THE_VONG_VA_REVIEW.md` ra số không quá 60 | đỏ (không có tệp) | thêm một dòng vào thẻ |
| N3 | M1 | `python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0 và cùng lệnh thêm `--path docs/THE_VONG_VA_REVIEW.md` rc=0, và dòng kết quả của lệnh sau ghi nhiều hơn lệnh đầu đúng một tệp (trên bản thử: 12 và 13) | lệnh đầu xanh sẵn (bất biến); lệnh sau không đọc được tệp | chép dòng 855 tới 857 của protocol vào cuối thẻ: đã đo, rc=6, nhãn `chep-protocol` |
| N4 | M1 | con trỏ sống: mỗi số ADR trong thẻ (dạng `ADR-NNNN` và số bốn chữ số bắt đầu bằng `00`) khớp đúng một tệp `docs/adr/NNNN-*.md`; mỗi đường dẫn trong backtick bắt đầu bằng `docs/`, `ops/` hay `.claude/` tồn tại ở `H` | đỏ (không có tệp) | đổi `ADR-0060` thành `ADR-0990` |
| N5 | M1 | vế âm: thẻ có 0 chỗ khớp `[0-9][0-9.]* *(tệp\|dòng\|lời gọi\|phút\|giờ\|lần push)\|(một\|hai\|ba\|bốn\|năm\|sáu\|bảy\|tám\|chín\|mười\|trăm\|mươi) (tệp\|dòng\|lời gọi\|phút\|giờ\|lần push)`. Vế dương, đếm TỪNG chuỗi bằng `grep -cF`: `ADR-0044`, `ADR-0052`, `ADR-0053`, `ADR-0055` mỗi chuỗi ít nhất 1 dòng | đỏ (không có tệp) | thêm cụm "6 tệp", "mười lời gọi", "ba tệp", "ba trăm dòng thêm" hay "sáu giờ"; xoá dòng `ADR-0053` |
| N6 | M1 | đếm TỪNG chuỗi bằng `grep -cF`, mỗi chuỗi ít nhất 1 dòng: `ADR-0060`, `ADR-0068`, `ADR-0067`, `class_slug`, `ĐỐI CHIẾU LƯỢT TRƯỚC`, `xet_lai_cach_lam`, `CHƯA ĐỦ ĐIỀU KIỆN MERGE`, `kiem-merge`, `kiem-dong-wp` | đỏ | xoá bước 11 của thẻ (`xet_lai_cach_lam` về 0) |
| N7 | M2 | `grep -nxF '@docs/THE_VONG_VA_REVIEW.md' CLAUDE.md` ra đúng một dòng, là `3:@docs/THE_VONG_VA_REVIEW.md`; dòng rào khối mã đầu tiên của `CLAUDE.md` đứng sau dòng 3 (trên nền là dòng 1042); `test -f docs/THE_VONG_VA_REVIEW.md` rc=0 | đỏ (0 dòng) | bọc dòng nhập trong backtick, hay thụt nó vào (khớp nguyên dòng `-x` không còn) |
| N8 | M2 | `grep -n -A1 '^## Protocol đa phiên' CLAUDE.md \| grep -c 'docs/THE_VONG_VA_REVIEW.md'` ra 1 | đỏ (0) | dời câu xuống dưới hai dòng |
| N9 | M3 | `grep -cF 'docs/THE_VONG_VA_REVIEW.md' AGENTS.md` ra 1, và số dòng thoả: dòng `## 1. Đọc trước khi làm việc` nhỏ hơn dòng chứa đường dẫn thẻ, nhỏ hơn dòng `Theo thứ tự:` | đỏ (0) | dời câu xuống dưới danh sách đọc |
| N10 | M3 | `python3 ops/bien_nhan_v2_test.py` in `TỔNG: ĐẠT` (`AGENTS.md` là nguồn luật của `bien_nhan_v2`) | xanh sẵn (bất biến) | răng đến từ đột biến sẵn có của bộ ca ấy; sửa khối mã có rào ở `AGENTS.md` §4 |
| N11 | chung | `python .claude/dev/packet_loop.py adr-song --root .` rc=0; `git diff --check B H` rc=0 | xanh sẵn (bất biến) | thêm khoảng trắng cuối dòng vào thẻ |
| N12 | chung | check bắt buộc của CI `success` trên đúng head của PR | `chưa đo được` cho tới sau push | executor đo sau push bằng check-runs của head, ghi vào handoff |
| N13 | M1 | review, KHÔNG phải phép đo máy: reviewer đối chiếu từng bước của thẻ với mục nguồn nó trỏ; ĐẠT khi verdict không còn finding mở nào về bước lệch nguồn. Mức do reviewer xếp | chưa có cách đo bằng máy | không áp dụng |

Về L6: N5 và N6 có cả vế dương; chuỗi được chọn không vắt dòng trong thẻ và phép đo chạy trên blob của `H`. N5 phủ
số viết bằng chữ số và số đếm viết bằng chữ đứng ngay trước đơn vị trần. Giới hạn đã biết: regex không bắt được mọi
cách diễn đạt (ví dụ số đặt sau đơn vị); phần nghĩa ấy giao cho N13. Câu "ba lượt review" và "bốn nhãn" ở thẻ không
khớp N5 vì "lượt" và "nhãn" không là đơn vị trần.

## 8. `tran_*` và kích thước

- Trần lời gọi Codex: theo dòng khai `ADR-0055` ở đầu tệp. Ba phép đo của mục *Hiệu lực* đã chạy trên base: rc lần lượt
  0, khác 0, 0. Ước lượng một tới hai lời gọi cho review mã; đây là ước lượng, không phải trần hay điểm dừng.
- Trần kích thước: theo dòng khai `ADR-0053` ở đầu tệp. Ba phép đo đã chạy: rc lần lượt 0, khác 0, 0. Số đo 3 tệp, 65
  dòng thêm nằm dưới cả hai cặp số mà `ADR-0053` nêu, nên dòng khai không đổi kết quả của packet này. Vẫn khai, vì
  `soan-spec` mục 3 đòi packet `sensitive` khai dòng ấy.
- Windows: `not_required`, theo bước 3 của `ADR-0060` M3 (mọi tệp của diff là `*.md`; không tệp nào khớp bước 2).
  Reviewer được nâng mức. `full_mutant_audit`: không bắt buộc theo M9.

## 9. `luat_dung`

- Điểm dừng theo protocol §12 (điều kiện dừng, các trần độc lập, checkpoint xét lại cách làm) và `ADR-0068` Q1.
- Điều kiện merge theo `ADR-0060`, mặc định theo `ADR-0062` N1; mục *Thay những gì* của `ADR-0067`.
- Đóng băng: packet không thuộc Mission nào đã duyệt hướng, nên chủ kho duyệt băm đặc tả (E2: việc protocol giao chủ
  kho). Câu hỏi mang theo sha256 của tệp này và verdict review đặc tả.
- Duyệt merge: chủ kho duyệt một lần neo SHA theo `ADR-0060` M7 (E2), vì hàng *Duyệt merge* của bảng chuyển tiếp
  `ADR-0067` chỉ có hiệu lực từ land packet đổi cổng. Đo trên base: `grep -c delegated_audited .claude/dev/packet_loop.py`
  ra 0. Câu hỏi mang theo H, kết quả `kiem-merge`, và điều còn thiếu.
- Chạm trần lời gọi Codex: E2, mang theo mức đã dùng, phần còn thiếu, mục đích.

## 10. `pham_vi_e`

Không chạm E4: không có thao tác ra ngoài kho, không deploy, không secrets, không đổi ruleset.
Không chạm E5: không sửa danh sách E1 tới E5, không sửa `NGUOI_CO_THAM_QUYEN`, không sửa mã cổng cấp lease hay cổng
merge, không sửa ADR nào. `AGENTS.md` là nguồn luật của `bien_nhan_v2`, nhưng packet không chạm §4 và N10 canh điều đó.

## 11. `hinh_dang_ke_thua`

`khong_ap_dung`. Packet không khắc phục packet tiền nhiệm nào và không nhận lớp finding từ biên nhận nào. r1 tự gọi
mình là "khắc phục" là dùng sai từ của L4. Lịch sử lớp của chính đặc tả này ở mục 13.

## 12. `chua_do_duoc`

- Việc Claude Code nạp lại tệp được nhập bằng `@` sau khi nén ngữ cảnh: chưa đo trong kho. Cơ chế dựa vào là
  `CLAUDE.md` được đọc lại từ đĩa sau nén. Đo sau land: phiên điều phối đầu tiên chạy Claude Code trên master đã có
  thẻ, dùng lệnh `/memory` để liệt kê tệp đã nạp, trước và sau một lần `/compact`, rồi ghi kết quả thành một comment
  trên Issue của packet. Chưa đo thì KHÔNG phải đạt.
- Agent có bớt quên hay không: không đo được bằng packet này và packet không hứa điều đó.
- Chỉ thị gốc của chủ kho chưa có URL bền; có sau khi comment ghi hộ được đăng và đọc ngược lại.
- CI trên PR: chưa đo được trước push (N12).

## 13. Lịch sử lớp của đặc tả này (review đặc tả lượt 1, Codex, 12-12-2026)

| lớp (slug giữ nguyên) | cách xử lý ở r2 |
|---|---|
| `thieu-neo-va-tach-vai` (F01) | thẻ bước 2 và bước 6, mỗi bước một dòng con trỏ |
| `thieu-chot-push-ready` (F02) | thẻ bước 12 và 13 trỏ bất biến (a), (b) của §12 và M6; không chép danh sách |
| `thieu-stop-condition` (F03) | thẻ bước 10 trỏ §12 và `ADR-0052`; không chép ngưỡng |
| `bo-sot-tai-dung-evidence` (F04) | thẻ bước 9, nửa dòng trỏ §10.1 |
| `so-sach-chua-co-diem-cuoi` (F05) | thẻ bước 17 và 18 |
| `windows-mat-thu-tu-phan-loai` (F06) | thẻ bước 15: theo đúng thứ tự của M3, không liệt kê đuôi tệp |
| `nguong-mat-dieu-kien-hieu-luc` (F07) | thẻ bỏ mọi con số trần; N5 canh |
| `nhac-ten-khong-phai-cuong-che`, `loai-bo-phan-con-hieu-luc`, `gan-sai-vai-ap-dung` (F08 tới F10) | sửa ở bảng báo cáo ngoài kho; thẻ thêm ba dòng tra theo vai, trỏ §20 |
| `nhac-doc-chua-thanh-gate` (F11) | nhận là đúng; r2 chỉ cam kết chỉ dẫn đọc (mục 0); cổng ở Issue #1470 |
| `spec-thieu-hop-dong-va-ke-thua` (F12) | định danh theo ngữ pháp K1, `spec_ref` (mục 1); mục 2, 9, 10, 11 |
| `review-class-suy-tu-duoi-tep` (F13) | mục 3 và hai dòng khai đầu tệp |
| `nghiem-thu-khong-khoa-muc-tieu` (F14) | mục 7: mỗi mục tiêu có phép đo đỏ và đột biến; bỏ mức áp đặt; M2 hạ cam kết |
