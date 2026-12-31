# ADR-0069 — Dừng sớm vòng vá: trần năm vòng, năm lời gọi, ba bản đặc tả; lớp lặp từ lần ba phải xét lại mỗi lượt, lần năm thì tách

- **Trạng thái:** Accepted (2026-12-12, chủ kho `ducthangho` duyệt `spec_hash` `2e2e526de279765a9cb76c92257913869d86f6c91a646a20e53d2d4ba50c8aa8` của
  đặc tả `KN-1A0` r3 trên Issue #1677: https://github.com/ducthangho/tra-luat/issues/1677#issuecomment-7651716308)

## Bối cảnh

Đo trên `origin/master` `a9b3c3d5a4806c40d0deb7fce4f5d8eb37c4d701` lúc 07:53Z ngày 12-12-2026:

- Trục VÒNG là mười (`ADR-0048`); trục LỜI GỌI là mười khi đặc tả khai `ADR-0055`. wp1627 dùng mười lời gọi Codex mà
  vẫn trong trần đã khai. Trần cao hợp lệ, nên packet không hội tụ vẫn đi tới lượt mười mà đúng luật.
- Đuôi dài của đặc tả: đếm theo tên tệp `ops/specs/*-rN.md`, ít nhất 18 packet có từ sáu bản đặc tả trở lên, cao nhất
  51 và 43. Đây là cận dưới, vì 76 đặc tả sửa tại chỗ không hiện qua tên tệp.
- Luật lớp ba lượt của §12 (`ADR-0068` Q1 mục 7) chỉ đòi xét lại và ghi sổ. wp1466 đã ghi mục `xet_lai_cach_lam` sau
  lượt ba và ghi thêm hai lần nữa, mà vẫn đi tới revision 11, tỷ lệ hội tụ 0/1 hai lần. Ghi sổ không tự dừng vòng vá.
- Chốt cứng duy nhất hiện có là `finding_id` lặp hai lần của `packet_loop.py record-review` (`blocked_same_failure`),
  chỉ chạy trên đường state tuỳ chọn.

Ngày 12-12-2026 chủ kho chọn: trần năm vòng review mã và năm lời gọi Codex; ba bản đặc tả rồi thu hẹp hay tách; lớp từ
lần thứ ba phải xét lại mỗi lần, lần thứ năm thì dừng hẳn; giữ chốt `finding_id` lặp hai lần.

## Quyết định

**Q1 — Dòng khai.** Dòng khai của ADR này là dòng có đúng chữ `tran_dung_som: ADR-0069`, đứng riêng một dòng ở đầu
đặc tả. ADR này chỉ hạ trần, nên dòng khai không mang OID: không có gì cần chống ghi lùi ngày. Đặc tả có dòng nào bắt
đầu bằng `tran_dung_som: ADR-0069` (đúng mẫu hay sai mẫu, một hay nhiều dòng) thì chịu mọi luật của ADR này. Đặc tả
không có dòng ấy giữ nguyên luật cũ; ADR này không hồi tố. Từ land ADR này, mọi đặc tả mới có dòng khai này (skill
`soan-spec` mục 3).

**Q2 — Trần.** Với đặc tả có dòng khai, đơn vị đếm là `packet_id`, qua mọi revision và mọi PR của nó:

| trục | trần | đếm gì |
|---|---:|---|
| VÒNG review mã (`ADR-0048`) | 5 | verdict review mã có biên nhận hợp lệ, mọi reviewer |
| LỜI GỌI Codex review mã (`ADR-0052`, `ADR-0055`) | 5 | lời gọi Codex review mã, đếm như `ADR-0052` |
| LỜI GỌI Codex review đặc tả, mỗi revision | 2 | lời gọi Codex trên một revision đặc tả |
| revision đặc tả đã qua review | 3 | revision có ít nhất một lượt review đặc tả; revision thứ tư theo Q3 mục 1 |

Trong kho, con số trần và ngưỡng lớp lặp chỉ ở tệp này (bảng Q2 và Q4). Dòng §20 và skill `soan-spec` trỏ tới Q2–Q4,
không chép con số (như `ADR-0048`).

Trần của bảng là trần trên: luật khác cho trần thấp hơn trên cùng trục thì trần thấp hơn thắng (`ADR-0043`). Dòng khai
`ADR-0055` hay `ADR-0052` không nâng trần nào của bảng này.

**Q3 — Chạm trần hay dừng cứng thì tách; không `nang_tran`, không hỏi.** Với đặc tả có dòng khai, ADR này thay đường
nâng trần bằng khối `nang_tran` của `ADR-0048`, `ADR-0052`, `ADR-0053` và `ADR-0055` trên bốn trục của Q2, và thay câu
của protocol §12 rằng chạm trần mà cần thêm lời gọi hay vòng là E2. Chạm trần, hay gặp dừng cứng của Q4, không phải câu
hỏi chủ kho. *Chạm trần* nghĩa là trần của một trục đã dùng hết VÀ packet còn cần thêm một vòng, một lời gọi hay
một revision trên trục ấy. Lượt cuối cùng được phép mà `approve`, các điều kiện khác của packet đều đạt, thì packet hoàn
tất bình thường, không tách. Dừng cứng của Q4 độc lập với trần: gặp là tách, dù trần còn. Phiên đi một trong hai đường:

1. **thu hẹp** — chỉ cho trục thứ tư: revision thứ tư bỏ ít nhất một mục `muc_tieu` so với revision thứ ba, không thêm
   mục nào; nó có tối đa hai lời gọi Codex review đặc tả và không có revision thứ năm. Phần bỏ ra thành packet kế nhiệm.
2. **tách** — mọi trục và mọi dừng cứng: `packet_id` cũ dừng (không review mới, không merge); việc còn lại đi sang một
   hay nhiều packet kế nhiệm có `packet_id` mới, đặc tả mới với trần mới của Q2.

Chọn đường và chia việc là quyết định của phiên, ghi một mục sổ `uy_quyen_quyet_dinh.v1` loại `khac` theo `ADR-0067`.
Phiên hỏi chủ kho chỉ khi rơi vào E1, E3, E4 hay E5 của `ADR-0067`; thiếu quyền mở Issue cho packet kế nhiệm là E2.

Packet kế nhiệm không bắt đầu lại từ không với lớp đã gây dừng. Đây là ngoại lệ có giới hạn của `ADR-0068` Q1 mục 6 cho
đặc tả có dòng khai: mỗi lớp mà packet cũ đã có từ hai lần xuất hiện trở lên được tính là đã có đúng hai lần xuất hiện
trong packet kế nhiệm. Đặc tả kế nhiệm liệt kê các lớp ấy ở mục `hinh_dang_ke_thua`. Vì vậy mỗi lần lớp ấy xuất hiện ở
packet kế nhiệm đều cần mục sổ mới, và lần thứ ba ở đó là lần thứ năm theo Q4.

**Q4 — Lớp lặp.** Giữ nguyên chốt `finding_id` lặp hai lần: trên đường state nó chạm trước và thắng (`ADR-0043`). Thêm,
cho mọi lượt review của đặc tả có dòng khai (mã, đặc tả, kế hoạch):

1. Một lớp *xuất hiện* ở một lượt khi lượt ấy có `ket_luan` khác `approve` và có ít nhất một finding của lớp. Lượt là
   cặp (`loai`, `luot`) của bản ghi ở Q5. Nhiều finding cùng lớp trong một lượt là một lần xuất hiện. Đếm chung mọi
   `loai` của packet; revision không reset đếm. Thứ tự đếm là thứ tự các bản ghi xếp theo bộ (`luc`, `loai`, `luot`),
   so byte từng thành phần (`luot` so như số); hai bản ghi khác `loai` được trùng `luc`.
2. Từ lần xuất hiện thứ ba, MỖI lần xuất hiện cần một mục sổ `xet_lai_cach_lam` MỚI neo đúng lượt ấy theo Q6. Mục sổ
   của một lượt không thay cho lượt khác.
3. Lần xuất hiện thứ năm là dừng cứng: phiên tách theo Q3 mục 2, không ghi sổ để đi tiếp.
4. Tín hiệu hội tụ |F|/|U| của §12 tính trên chuỗi lượt cùng `loai`; hai chuyển tiếp liên tiếp dưới 50% là dừng cứng
   như mục 3. Tách là lối ra Stable Slice của Review Rescue Checkpoint.

**Q5 — Bản ghi verdict theo lớp `verdict_lop.v1`.** Đây là dạng bản ghi mà `ADR-0068` mục *Hiệu lực* giao cho packet
của Issue #1470. Mỗi lượt review của packet có dòng khai đi kèm một tệp JSON, đặt ở
`ops/specs/<packet_id>/review/verdict_lop/<loai>-<luot>.json`, do reviewer xuất ra hay do phiên điều phối chép từ
verdict, với khoá `nguon` trỏ về verdict gốc. Với review kế hoạch, `packet_id` là ID của Mission. JSON chuẩn: không
khoá trùng, không `NaN`, không `Infinity`; tập khoá mỗi object đúng như bảng, không thừa không thiếu.

| khoá | kiểu | luật |
|---|---|---|
| `schema` | chuỗi | đúng `verdict_lop.v1` |
| `packet_id` | chuỗi | khớp `^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$` |
| `loai` | chuỗi | `ma`, `dac_ta` hay `ke_hoach` |
| `luot` | số nguyên ≥ 1 | thứ tự trong chuỗi lượt cùng `loai` của packet, liên tục từ 1, không reset theo revision |
| `doi_tuong` | chuỗi | 40 hex thường (SHA commit) khi `loai` là `ma`; 64 hex thường (sha256 tệp) khi khác |
| `luc` | chuỗi | UTC dạng `YYYY-MM-DDTHH:MM:SSZ`; tăng ngặt theo `luot` trong cùng `loai` |
| `reviewer` | object | `provider`, `model_family`: chuỗi khác rỗng |
| `nguon` | chuỗi | khác rỗng; chỉ chỗ verdict gốc của lượt (URL comment, đường dẫn tệp verdict hay ID phiên review) |
| `ket_luan` | chuỗi | `approve`, `changes_requested` hay `blocked` |
| `findings` | danh sách | mỗi phần tử `id` (chuỗi khác rỗng, không trùng trong bản ghi; finding mang sang từ lượt trước giữ `id` cũ), `class_slug` (mẫu slug của `packet_loop.py`), `muc` (`P0`–`P3`) |
| `bang_lop` | danh sách | mỗi phần tử `class_slug` (không trùng), `finding_ids` (đúng tập `id` của finding lượt này thuộc lớp), `trang_thai` (`mo` hay `dong`), `muc_cao_nhat_con_mo` (`P0`–`P3` khi `mo`, `null` khi `dong`) |
| `doi_chieu` | danh sách | rỗng ở `luot` 1; từ `luot` 2, mỗi finding của lượt liền trước cùng `loai` đúng một lần: `finding_id_truoc`, `class_slug` (bằng slug của finding ấy), `nhan` (đúng một trong `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, so byte ở dạng NFC), `bang_chung` (chuỗi khác rỗng) |

Ràng buộc chéo:

1. Một finding của lượt trước mang nhãn khác `ĐÃ VÁ THẬT` thì lượt này có finding cùng `id`, cùng `class_slug`
   (finding mang sang); mức của nó do reviewer lượt này định.
2. Một dòng `bang_lop` là `mo` khi và chỉ khi lớp có ít nhất một finding ở lượt này; khi ấy `muc_cao_nhat_con_mo` là mức
   cao nhất (`P0` cao nhất) trong các finding ấy.
3. Mọi lớp `mo` ở lượt liền trước cùng `loai` có dòng trong `bang_lop` lượt này. Ngoài các dòng ấy và các lớp có
   finding, `bang_lop` không có dòng nào khác; nó rỗng khi cả hai tập rỗng.
4. `approve` thì không dòng `mo` nào có mức `P0`, `P1` hay `P2`. `changes_requested` thì có ít nhất một dòng `mo`.
   `blocked` không có ràng buộc mức.

**Q6 — Neo mục sổ vào lượt.** Không đổi lược đồ `uy_quyen_quyet_dinh.v1`. Mục sổ là comment trên Issue của packet có
thân là một mapping YAML `uy_quyen_quyet_dinh.v1`, viết trần hay trong đúng một khối rào `yaml`, đọc theo `ADR-0067` mục
*Chữ ký tự nối*. Một mục sổ neo lượt
(`loai`, `luot`) của lớp `<slug>` khi đủ mọi vế:

1. mapping qua đủ luật kiểu của bảng sổ `ADR-0067`, không chỉ tập khoá: đúng mười hai khoá (không có sáu khoá riêng
   của `tu_merge`); `schema` đúng chuỗi; `loai` là `xet_lai_cach_lam`; `packet` bằng `packet_id`; `revision` số
   nguyên (không phải bool); `sha` 40 hex hay `null`; `spec_sha256` 64 hex hay `null`; `sha` và `spec_sha256` khác `null`
   viết trong nháy kép, đo trên node YAML trước khi dựng giá trị; `can_cu` danh sách ít nhất một mapping đúng khoá `vai`
   (một trong bảy giá trị của `ADR-0067`) và `url` (chuỗi là URL tuyệt đối scheme `http` hay `https`, host khác rỗng,
   không khoảng trắng), có phần tử vai
   `review`; `phep_do` danh sách ít nhất một mapping đúng khoá `lenh` (chuỗi), `rc` (số nguyên, không bool),
   `ket_qua` (chuỗi); `nguoi_quyet` mapping đúng khoá `provider`, `model_family`, `session_id`, mỗi khoá chuỗi khác
   rỗng; `hoan_tac` chuỗi khác rỗng; `luc` UTC dạng `YYYY-MM-DDTHH:MM:SSZ`;
2. `kiem_e` có đủ năm khoá `E1`–`E5`; mỗi khoá `khong`, hoặc có khoá `co` và `can_cu` có thêm phần tử vai `uy_quyen` là
   câu trả lời của chủ kho;
3. mọi phần tử `phep_do` có `ket_qua` khớp `lop=<slug> loai=<loai> luot=<luot>` cùng chỉ một cặp (`loai`, `luot`); có
   một phần tử mang đúng `<slug>` này. Một mục sổ neo được nhiều lớp của cùng một lượt, không neo hai lượt;
4. `created_at` của comment không sớm hơn `luc` của bản ghi lượt ấy và sớm hơn hẳn `luc` của bản ghi kế tiếp, nếu có.
   Bản ghi kế tiếp là bản ghi có `luc` nhỏ nhất trong các bản ghi của packet (mọi `loai`) có `luc` lớn hơn hẳn `luc`
   của lượt ấy; bản ghi khác `loai` trùng `luc` không phải bản ghi kế tiếp. `updated_at` bằng `created_at`;
5. mục sổ chưa bị bác: không comment nào trên Issue có dòng đầu đúng `bac: <html_url của comment mục sổ>` (`ADR-0067`).
   Mục sổ bị bác không neo lượt nào, dù đủ bốn vế trên. Ai được viết dòng `bac:` là nợ `INV-19`; trong lúc chưa trả,
   kiểm theo hướng an toàn: mọi dòng `bac:` đúng mẫu đều làm mất hiệu lực.

Lệnh đếm in sẵn dòng `ket_qua` cần ghi cho mỗi lần xuất hiện còn thiếu sổ. Trước khi lệnh ấy land, phiên đếm tay và
ghi đúng dạng ấy.

## Hiệu lực và chuyển tiếp

ADR này có hiệu lực từ commit land của nó trên first-parent master, chỉ cho đặc tả có dòng khai, và không hồi tố.

| cơ chế | cổng | hiệu lực |
|---|---|---|
| Q1–Q3, trần và đường ra | chưa có, kỷ luật; trên đường state, người khởi tạo truyền `init --review-rounds-limit 5 --codex-review-calls-limit 5` | từ land ADR này |
| Q4 mục 1–3 và Q6, lớp lặp và neo sổ | chưa có, kỷ luật | từ land ADR này; máy đọc sổ (Q6 vế 1, vế 5) từ land packet thêm lệnh `doc-so`; máy đếm từ land packet thêm lệnh `kiem-lop` |
| Q4 mục 4, hội tụ | chưa có, kỷ luật | từ land ADR này; máy tính từ land packet thêm luật hội tụ vào `kiem-lop` |
| Q5, bản ghi `verdict_lop.v1` | chưa có, kỷ luật | từ land ADR này; máy kiểm từ land packet thêm lệnh `kiem-verdict` |
| chặn trên đường mặc định (`kiem-merge`, trước lời gọi Codex) | chưa có | từ land packet nối các lệnh trên vào đường mặc định (phần còn lại của Issue #1470) |

## Cưỡng chế

Đo trên `origin/master` `a9b3c3d` lúc 08:11Z, một dòng cho từng vị trí cổng §20 liệt kê, bằng
`grep -cE 'ADR-0069|tran_dung_som|verdict_lop' <tệp>`:

- `ops/lease_publish.py`: 0 dòng.
- `.claude/dev/packet_loop.py`: 0 dòng.
- `.claude/dev/launcher.py`: 0 dòng.
- `.claude/dev/gate_lifecycle.py`: 0 dòng.
- `.github/workflows/ci.yml`: 0 dòng.
- `.github/workflows/ops-publish-lease.yml`: 0 dòng.

Packet land ADR này không sửa tệp nào trong sáu tệp ấy. Lúc land, mọi cơ chế là kỷ luật của executor, reviewer và phiên
điều phối.

## Nợ

- `ADR-0069-TRAN-0-CONG`: không gì đọc dòng khai `tran_dung_som`; trần trong state do người khởi tạo tự truyền.
- `ADR-0069-THU-HEP-0-CONG`: không gì so `muc_tieu` của hai revision để xác nhận revision thứ tư là thu hẹp.
- `ADR-0069-KE-THUA-0-CONG`: không gì mang số lần xuất hiện của lớp từ packet cũ sang packet kế nhiệm.
- `ADR-0069-VERDICT-CHEP-TAY`: bản ghi `verdict_lop.v1` do phiên điều phối chép thì không có gì chứng minh nó khớp
  verdict gốc; `nguon`, `bang_chung` và `luc` là lời khai.
- `ADR-0069-LUOT-BO-SOT`: không gì so số bản ghi với số lượt review có thật (biên nhận ở `ops/reviews/`); bỏ một tệp
  lượt thì máy không thấy.
- `ADR-0069-DOI-SLUG`: đổi `class_slug` của cùng một gốc lỗi qua các lượt thì đếm bắt đầu lại; §8.3 cấm việc ấy bằng kỷ
  luật.
- `ADR-0069-CAU-CU-TRONG-PROTOCOL`: câu E2 khi chạm trần ở §12 và các câu về `nang_tran` ở §8, §12 vẫn đọc như cũ; với
  đặc tả có dòng khai, Q3 thắng. Sửa các câu ấy khi packet nào sửa đơn vị khoá của §12.
