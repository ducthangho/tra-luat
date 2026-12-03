# ADR-0068 — Bất biến protocol có ID và ô cổng; review theo lớp là bất biến cho mọi lượt review

- **Trạng thái:** Accepted (2026-11-27, chủ kho `ducthangho` duyệt `spec_hash` `9a41aa6c9d25f3bf884bc293284e3aa2f05613232c7cce8b6b2640c942dbd910` của đặc tả `wp1466` r11 trên Issue #1466: https://github.com/ducthangho/tra-luat/issues/1466#issuecomment-7206141143)

## Bối cảnh

Audit ngày 20-11-2026 trên phiên điều phối Mission #1172 ghi 23 điểm lệch protocol. Gốc chung theo audit: phiên đọc
protocol lần đầu lúc 17:17Z và không nạp adapter nào, trong khi các nghĩa vụ review chỉ sống bằng kỷ luật đọc. Đo cùng
ngày trên `origin/master` `48d372e14f190dae83a75ccbca8ee9a0b25635c5`:

- §8.3 tự ghi các nghĩa vụ bảng lớp là *kỷ luật review*. `bang_lop` có 7 dòng trong `.claude/dev/packet_loop.py`, không
  dòng nào thuộc điều kiện K4 của `kiem-merge`, đường mặc định theo `ADR-0062`; K4 chỉ đọc dòng `KET_LUAN`. `class_slug`
  có 0 dòng trên cả sáu vị trí cổng của §20; 0 trong 352 biên nhận `ops/reviews/**/*.receipt.yaml` có khoá `bang_lop`.
- Review đặc tả và review kế hoạch không đi qua `kiem-merge`; không vị trí cổng nào tiêu thụ verdict của chúng.
- Bảng §20 định tuyến theo ADR, không theo nguyên tắc: một nguyên tắc của §1 không có chỗ nào khai cổng máy đọc nó.

Ngày 20-11-2026 chủ kho quyết: những nguyên tắc quan trọng nhất của protocol phải thành bất biến có ID, mỗi bất biến
khai cổng của nó, bắt đầu từ §8.3.

## Quyết định

**Q1 — Review theo lớp là bất biến `INV-12`, áp cho mọi lượt review: mã, đặc tả và kế hoạch.** Luật chi tiết ở protocol
§8, §8.3 và §12; ADR này đổi phạm vi và mức ràng buộc của chúng, không chép chúng:

1. mỗi finding mang đúng một `class_slug` ổn định qua các lượt;
2. reviewer khái quát mỗi biểu hiện thành lớp và quét mọi biểu hiện cùng lớp trên candidate trước khi báo;
3. lượt nào cũng có bảng lớp, kể cả lượt approve;
4. từ lượt hai, verdict đối chiếu TỪNG finding của lượt liền trước bằng đúng bốn nhãn của §8, rồi mới kết luận theo lớp;
5. bản vá đi theo lớp; vá riêng từng biểu hiện chỉ khi verdict ghi lý do cơ chế;
6. tín hiệu hội tụ |F|/|U| của §12 tính theo lớp; revision hay cắt phạm vi không reset lịch sử lớp;
7. một lớp xuất hiện ở ba lượt review khác nhau là checkpoint do phiên đang giữ việc tự quyết: phiên dừng vá, xét lại
   cách làm và ghi một mục sổ `uy_quyen_quyet_dinh.v1` với `loai: xet_lai_cach_lam` theo `ADR-0067`. Đây không phải điểm
   hỏi chủ kho; phiên chỉ hỏi khi rơi vào E1 hay E3 của `ADR-0067`.

**Q2 — Mỗi bất biến của protocol có một ID và khai cổng của nó.** Protocol §1.1 giữ bảng bất biến: mỗi dòng có ID ổn định
`INV-NN`, một câu phát biểu, mục nguồn và ô cổng mang đúng một trong ba giá trị: cổng máy kèm ca phản chứng; nhãn *kỷ
luật, 0 cổng* kèm một nợ có tên; hoặc *chưa đo*. Bảng ấy là chỗ ở duy nhất của danh sách; ADR này không chép nó. Một bất
biến chỉ được ghi *có cổng* khi cổng ấy đọc đúng điều bất biến nói. Chưa cổng nào được chứng minh là đọc trọn bất biến
của nó, nên ô dạng cổng LUÔN mang ít nhất một `còn nợ: <TÊN-NỢ>`; bỏ một `còn nợ` là sửa bảng. Mọi nợ được trỏ là một mục
của mục *Nợ* dưới đây.

**Q3 — Cổng canh luật.** `packet_loop.py doctrine-scan` canh bảy ĐƠN VỊ KHOÁ của protocol: trọn tiểu mục §1.1 (cả bảng),
khối danh sách bất biến của §1, trọn tiểu mục §8.3, đoạn *đối chiếu lượt trước* của §8, và ba đoạn về hội tụ theo lớp
của §12. Mỗi đơn vị có một ĐỊA CHỈ: đường tiêu đề đầy đủ của mục chứa nó và thứ tự của nó trong mục ấy. Cổng đọc BYTE
THÔ của tệp; biên của mục và của khối chỉ là dòng rỗng, tức dòng không có byte nào. Cổng đỏ khi mục ấy không có đúng một
lần, khi đơn vị ở địa chỉ ấy lệch băm byte ghi trong mã hay có dòng nằm trong vùng không render, và khi còn một bản hiển
thị khác mang cùng những byte ấy đứng thành đơn vị cùng loại (trọn mục, hay khối). Bản sao không đứng thành đơn vị cùng
loại không bị đếm (nợ `INV-KHOA-BAN-SAO-DINH-CHU`). Cổng không chọn câu đại diện và không nhận dạng viết tương đương: đổi, thêm hay bớt một
byte trong khoảng dòng của một đơn vị là đỏ. Nó cũng đỏ khi một ID bất biến, so trên dạng hiển thị của dòng, đứng trên
một dòng bảng ngoài tiểu mục §1.1. Sửa một đơn vị khoá vì thế luôn đi qua một packet có review sửa mã cổng. Không đọc
được nguồn, hay nguồn có vùng mà cổng không phân tích được, là không đo được, và làm cổng đỏ.

## Hiệu lực và chuyển tiếp

ADR này có hiệu lực từ commit land của nó trên first-parent master và không hồi tố: lượt review bắt đầu trước mốc ấy không
bị xét lại. Cơ chế cần cổng mã chỉ có hiệu lực từ commit land của packet đổi cổng; trước đó nó là kỷ luật.

| cơ chế | cổng | hiệu lực |
|---|---|---|
| Q1, luật review theo lớp cho mọi lượt review | chưa có, kỷ luật | từ land ADR này |
| Q2 và Q3, bảng bất biến và các đơn vị khoá | `packet_loop.py doctrine-scan` | từ land ADR này (cùng packet) |
| đối chiếu ngữ nghĩa ô cổng: tệp cổng, ca và nợ được trỏ còn tồn tại | chưa có | từ land packet đổi cổng (Issue #1469) |
| verdict máy đọc theo lớp cho review mã, đặc tả và kế hoạch | chưa có | từ land packet đổi cổng (Issue #1470); packet ấy định hình dạng bản ghi và vị từ chuyển tiếp |

Bộ kiểm tạm `kiem_verdict_lop.py` của phiên điều phối Mission #1172 không phải cổng của kho. Từ land ADR này nó phải
dùng đúng bốn nhãn của §8, đúng chữ.

## Cưỡng chế

Đo trên commit ứng viên của packet thi hành, một dòng cho từng vị trí cổng mà §20 của protocol liệt kê, bằng
`git show <H>:<tệp> | grep -cE 'ADR-0068|INV_|_inv_'`:

- `ops/lease_publish.py`: 0 dòng.
- `.claude/dev/packet_loop.py`: 11 dòng.
- `.claude/dev/launcher.py`: 0 dòng.
- `.claude/dev/gate_lifecycle.py`: 0 dòng.
- `.github/workflows/ci.yml`: 0 dòng.
- `.github/workflows/ops-publish-lease.yml`: 0 dòng.

Cổng nằm trong `doctrine-scan`. Bộ ca của nó ở `.claude/dev/packet_loop_test.py`, tức trong check bắt buộc
`gate-packet-loop`, và có ca chạy trên cây thật. Ngoài cổng ấy, lúc land ADR này là kỷ luật executor và reviewer.

## Nợ

- `CONG-TREN-DUONG-STATE-KHONG-BAT-BUOC`: `record-lease`, `init`, `record-codex-call` chỉ chạy khi phiên dùng state máy;
  `kiem-merge`, đường mặc định theo `ADR-0062`, không đọc state.
- `INV-02-NHANH-WORKTREE-RIENG`: I2(Đ) đọc giao write set; không cổng nào đòi mỗi lần chạy có branch và worktree riêng.
- `INV-02-TIEN-KIEM-CAP-LEASE-KHONG-CLOSURE`: trước khi cấp lease chỉ có `ai-dang-giu`, so chuỗi đường dẫn bằng nhau; I2(Đ)
  chỉ chạy trên lease ĐÃ đăng; kho chưa có phép tính closure nào của §5.
- `INV-04-UY-QUYEN-LAND-VA-DEPLOY`: K0 chỉ đọc quan hệ tổ tiên của base và head hiện hành của PR; không đọc uỷ quyền land,
  không kiểm deploy.
- `INV-06-PHIEN-VA-VAI`: `init` chỉ so nhãn provider của executor và reviewer; không đọc ID phiên, không chặn một phiên
  đổi vai; K4 không so danh tính reviewer với executor.
- `INV-09-DIFF-NGOAI-WRITE-SET`: không vị trí cổng nào so diff của ứng viên với effective write set.
- `INV-10-HANDOFF-KHONG-CO-CONG`: không vị trí cổng nào đọc handoff hay `tested_sha`.
- `INV-11-K4-KHONG-DOC-HO-MODEL`: chốt tách họ model đọc biên nhận trong `ops/reviews/`; K4 không đọc họ model hay mức
  assurance của lượt review.
- `INV-12-CONG-VERDICT-THEO-LOP`: chưa cổng nào đọc bảng lớp hay bảng đối chiếu của verdict; K3 và K5 chỉ đọc finding
  của connector và danh sách P3 do người gọi đưa vào. Giao cho Issue #1470.
- `INV-13-LEASE-SCHEMA-CU`: `_kiem_lop_review` chỉ cảnh báo với lease `schema_version` nhỏ hơn 2.
- `INV-14-CHUP-WORKSPACE-TUY-CHON`: cờ `--chup-workspace` là tuỳ chọn; ảnh chụp đầu cuối không thấy thao tác ghi rồi
  hoàn nguyên.
- `INV-15-D2-DOC-NHAN-KHONG-DOC-NGUON`: D2 đọc bốn nhãn của `moc_10_2_2`; không xác minh nguồn provenance của từng mốc.
- `INV-16-BO-DEM-NGOAI-TRUC-LOI-GOI`: `record-codex-call` chỉ đếm lời gọi được ghi vào state; không gì đọc dòng khai
  trần của đặc tả, và không ca nào đo việc đổi phiên hay thư mục state.
- `INV-17-DANH-SACH-DONG-0-CONG`: không cổng nào đọc mã E hay sổ `uy_quyen_quyet_dinh.v1` (`ADR-0067` tự ghi 0 cổng).
- `INV-18-DUONG-GHI-REGISTRY-0-CONG`: luật ở `CLAUDE.md`, ngoài sáu vị trí cổng; không cổng nào canh.
- `INV-19-TEN-KHAI-KHONG-PHAI-DANH-TINH`: cổng so TÊN ghi ở `granted_by` với danh sách cho phép; phiên agent chạy bằng
  credential của chủ kho nên tên khai không chứng minh ai quyết (`ADR-0067`, mục *Giới hạn*).
- `INV-20-CHI-DO-CHEP-NGUYEN-VAN`: `doctrine-scan` bắt cụm cấm và chuỗi chép nguyên văn từ 10 từ liền; diễn đạt lại khác
  chữ thì không thấy (protocol §8.3 giữ nợ `phep-do-doctrine-khong-du-rang`).
- `INV-22-AUTHORITY-CHUYEN-STATE`: `kiem-merge` chỉ nhận dòng miễn từ comment của chủ kho; ngoài chỗ ấy không cổng nào
  buộc một bước chuyển state dựa trên durable fact, và reconciler của §3.3 chưa có.
- `INV-23-NGUON-SU-THAT`: không cổng nào từ chối một quyết định chỉ có trong chat, label, assignee hay board.
- `INV-24-CONG-TAI-CHO-TRUOC-PUSH`: hook `pre-push` chỉ chạy selftest cho lần đẩy vào `refs/heads/master`, ở clone đã bật
  `core.hooksPath`; lần đẩy ứng viên lên nhánh packet không qua cổng tại chỗ nào, và CI chạy sau khi đã đẩy.
- `INV-25-PUSH-THEM`: K0 đến K7 và K2b không đếm số lần push và không phân biệt bản vá CI với bản vá finding.
- `INV-26-NHANH-SO-SACH`: không cổng nào phân loại nhánh sổ sách với nhánh có tệp thuộc write set code.
- `INV-27-HAI-WRITER`: không cổng nào đếm số Executor writer đang chạy.
- `INV-28-TRAN-KICH-THUOC`: `ADR-0044` và `ADR-0053` tự ghi 0 cổng; không gì đọc `git diff --numstat` hay khối `nang_tran`.
- `INV-BANG-DOI-CHIEU-NGU-NGHIA`: băm bảng không cho biết tệp cổng, ca hay nợ mà một ô trỏ tới còn tồn tại; đổi tên một
  ca ở tệp khác không làm cổng đỏ. Giao cho Issue #1469.
- `INV-KHOA-BAN-SAO-DINH-CHU`: phép đếm bản sao của `doctrine-scan` chỉ thấy bản sao đứng thành trọn mục hay trọn khối; bản sao nguyên
  byte dính chữ trên hay dưới, cách bằng dòng chỉ có khoảng trắng, trọn mục kèm đoạn nối, hay thẻ HTML giữa dòng, không
  bị đếm. Giao cho Issue #1469.
- `INV-DO-PHU-CA-CHUA-REVIEW-RIENG`: với ô chỉ mang nợ này, chưa có khoảng hở cụ thể nào được đo; nhưng ca phản chứng được
  trỏ mới được chứng minh là CÓ MẶT, chưa được review riêng là đo đủ mọi vế của bất biến.
- `COT-CONG-20-CHUA-CO-CONG`: ô cổng của bảng §20 (theo ADR) chưa được máy kiểm; nhóm B của §20 không có cột cổng.

## Giới hạn

- Băm chứng minh một đơn vị khoá không đổi kể từ lần sửa có review gần nhất; nó không chứng minh một ca đo đúng bất biến.
- Cổng không chặn một câu ở NGOÀI các đơn vị khoá nói ngược một câu ở trong; phần còn lại của §7, §8 và §12 không bị khoá.
- Địa chỉ dùng thứ tự khối: thêm hay bớt một đoạn ĐỨNG TRƯỚC một đơn vị khoá trong cùng mục cũng làm cổng đỏ, và
  phải sửa địa chỉ trong mã cổng ở cùng PR.
- Số dòng rỗng không thuộc đơn vị nào: thêm hay bớt một dòng rỗng giữa hai khối, hay ở cuối một mục, không đổi đơn vị
  nào và không đổi thứ tự khối, nên cổng xanh. Một dòng chỉ có dấu cách, tab hay CR không phải dòng rỗng.
- Cột *nguồn* và phần *chốt* của ô cổng là chữ; máy không đối chiếu chúng với mục hay hàm được nêu.
- `INV-03` ở *chưa đo*: ruleset `20856202` của kho buộc nhánh mặc định đi qua PR và các check bắt buộc (đo 20-11-2026),
  nhưng không có ca phản chứng trong kho, và phiên agent chạy bằng credential của chủ kho.

## Phương án bị loại

- Một lệnh riêng cho các đơn vị khoá, không nối vào `doctrine-scan`: `doctrine-scan --root .` là lệnh mà bốn adapter và bước
  đường nhanh của `ci.yml` gọi; đo trên cây thử, xoá trọn §8.3 thì nó vẫn trả `sạch`.
- Tìm đơn vị theo băm ở bất kỳ đâu trong tệp: dời một đơn vị khỏi mục của nó, hay nhân đôi nó, vẫn qua.
- Chuẩn hoá khoảng trắng trước khi băm: một khối thụt bằng tab thành khối mã mà băm không đổi.
- Đọc tệp qua lớp văn bản rồi cắt khoảng trắng cuối mục: lớp ấy đổi CR LF thành LF và bỏ dấu cách cuối dòng, nên bảy
  biến thể CR LF và hai biến thể dấu cách cuối qua được cổng (review đặc tả lượt 4).
- Chọn một số câu làm neo: hai lượt review đặc tả liên tiếp đều tìm ra câu luật bị sót; khoá trọn đơn vị thì không còn
  phép chọn nào để sót.
- Liệt kê ID trong mã thay cho băm cả bảng: sửa hay để trống một ô mà giữ ID thì không đỏ.
- Một packet cho cả luật, băm bảng, đối chiếu ngữ nghĩa ô cổng và cổng verdict: vượt trần kích thước của `ADR-0053`.
