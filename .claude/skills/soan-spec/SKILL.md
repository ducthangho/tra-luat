---
name: soan-spec
description: Chất vấn người giữ kho tới khi hết chỗ giả định, rồi xuất ra ĐẶC TẢ PACKET đóng băng ở ops/specs/<packet-id>.md kèm sha256 để lease neo vào. Dùng khi sắp mở một packet mới, khi một packet bị chặn vì đặc tả tự mâu thuẫn, hoặc khi người dùng nói "soạn spec", "chốt đặc tả", "grill trước khi code".
---

Cơ chế hỏi ở mục 1 mượn từ skill `grilling` của `mattpocock/skills` (MIT) — đã vendor nguyên
văn tại `.claude/skills/grilling/`. Mục 2–5 là phần của kho này; đừng trộn hai phần khi sửa.

Skill này KHÔNG nhắc lại luật của protocol. Luật ở `docs/PROTOCOL_DA_PHIEN.md`; từ vựng ở
`CONTEXT.md`. Chỗ nào skill này lệch protocol thì SKILL NÀY sai.

## 1. Cách hỏi — theo vòng, theo biên giới

Dựng cây quyết định: mỗi quyết định rẽ ra những quyết định treo vào nó. **Biên giới** là mọi
quyết định đã đủ tiền đề — tức những câu hỏi được ngay bây giờ mà không phải đoán câu trả lời
chưa nghe. Hỏi TRỌN biên giới trong một vòng, đánh số, mỗi câu kèm một câu trả lời khuyến nghị.
Rồi ĐỢI.

```
❓ **Q1** — **<tiêu đề>**: <thân câu hỏi, có thể nhiều đoạn, có thể kèm lựa chọn>

➡️ <câu trả lời tôi khuyến nghị>
```

Câu nào phụ thuộc một câu **đang mở trong cùng vòng** thì thuộc vòng SAU, không phải vòng này.

**Tra dữ kiện là việc của tôi, không bao giờ là việc của người dùng.** Câu hỏi nào cần một
sự thật của môi trường (tệp, lịch sử git, số đo CI, trạng thái PR) thì tôi đi đo hoặc phái
subagent đi đo. Không chặn cả vòng vì nó: một phép đo đang chạy là một tiền đề chưa xong, nên
chỉ các câu nằm dưới nó phải đợi — phần còn lại của biên giới hỏi ngay. **Quyết định** thì
luôn là của người dùng.

Xong khi biên giới RỖNG: mọi nhánh đã đi qua, không còn gì được giả định trong im lặng.
**Không hành động cho tới khi người dùng xác nhận đã hiểu giống nhau.**

## 2. Bảy luật riêng của kho — chúng sinh ra từ những lần đã trả giá

**L1 — Mọi con số "N thứ phải xử" phải khai N ĐẾM GÌ.** Một đặc tả từng viết một con số mà
người viết đếm phản chứng còn người đọc đếm finding; lượt thi hành đốt hơn 170 nghìn token và
54 lượt gọi để cho ra 0 dòng mã, rồi dừng vì đặc tả tự mâu thuẫn. Con số nào cũng phải đi kèm
đơn vị của nó.

**L2 — Mỗi mục phải chiếu được vào MỘT đường dẫn trong write set.** Mục nào cần sửa một tệp
ngoài write set thì đó là phát hiện của lượt soạn spec, phải xử NGAY tại đây — mở rộng write
set, hay cắt mục đó ra — chứ không để phiên thi hành gặp rồi tự xoay. Đặc tả hứa thứ mà write
set không kham được là lỗi của đặc tả.

**L3 — Mỗi tiêu chí nghiệm thu phải nói được phép đo nào làm nó ĐỎ.** "Có ca test" không phải
tiêu chí; "ca `rXX_` này, và đột biến ĐỔI MÀU nó" mới là. Tiêu chí không thể đỏ thì không phải
tiêu chí — ghi thẳng là chưa có cách đo, đừng làm tròn thành đã có.

**L4 — Packet khắc phục phải chép số đếm HÌNH DẠNG LỖI từ hồ sơ tiền nhiệm.** Bộ đếm ấy sống
trong biên nhận của packet trước; packet mới bắt đầu từ 0 nếu không ai chép sang, và chốt "lặp
ba lần thì hỏi có nên làm nữa không" mất tác dụng đúng lúc cần nhất.

**L5 — Mọi con số phải kèm THỜI ĐIỂM ĐO, và phải ĐO LẠI trước mỗi bước công bố.** Con số đúng
lúc viết vẫn sai lúc người khác đọc. Đo trên đợt #250: **bốn** con số trong hai đặc tả đã trôi
giữa lúc viết và lúc review — `117 cặp / 100 đường dẫn` → `120 / 110`, `37` biên nhận → `39`,
`3/90` → `3/100`, `4/120` blob → `5/121`. Không con nào là đoán bừa; tất cả **từng được đo đúng**.

Ba hệ quả bắt buộc:

- **Ghi thời điểm ngay cạnh con số** (`đo 17:38Z 22-08`), không ghi trống. Thiếu nó thì người đọc
  không biết con số ấy bao nhiêu tuổi.
- **Neo quyết định vào BẤT BIẾN, không vào con số.** *"`PLAT-X8` đang giữ hai đường dẫn"* không
  trôi; *"13 lease"* trôi từng giờ. Con số chỉ để đối chiếu.
- **Đo lại trước MỖI bước công bố** — đăng băm, cấp lease, merge. Rẻ, và nó là thứ duy nhất bắt
  được trôi số.

Cạm bẫy đắt nhất của luật này, vì nó làm lời khai **trông như đã kiểm**: một BẤT BIẾN còn đúng
KHÔNG chứng minh các SỐ HẠNG còn đúng. Dòng `117 / 100` khai *"chênh 10"*; đo lại ra `120 / 110`
— **chênh vẫn đúng 10**. Ba lượt cross-review đọc qua và không ai dừng lại, vì soi tính nhất quán
nội tại thì dòng ấy sạch hoàn toàn. **Câu nào vừa nêu số hạng vừa nêu quan hệ giữa chúng thì kiểm
SỐ HẠNG** — quan hệ là thứ sống sót qua trôi số.

Một ca nữa, hình dạng KHÁC và đắt hơn — trôi số thành lời khai sai về THẨM QUYỀN. `PLAT-X8` để
cùng hai con số trôi **bốn** lần trong một packet: `265 → 313 → 328` dòng thêm và `82/82 → 85/85 →
87/87` ca test. Ba lần đầu vô hại. Lần thứ tư không: ô *"trần `ADR-0044`"* trong thân PR khai một
cổng **ĐẠT** trong khi số thật đã vượt trần và cần **ngoại lệ người giữ kho** — tức nó không sai
một chữ số, nó khai sai rằng một thẩm quyền đã có. Phân biệt để biết đâu là trôi số phải chữa
NGAY: hỏi *"con số này có đang chống đỡ một câu về THẨM QUYỀN không"* — nếu có thì nó không còn là
số, nó là một lời khai.

**L6 — Tiêu chí khớp chuỗi là một thước đo, và thước đo phải được kiểm như mã.** Hai packet liền
đốt hơn mười revision/lượt review vào CÙNG một lớp lỗi: tiêu chí trông chặt mà mù.
Mỗi tiêu chí dùng `rg`/regex/đếm chuỗi phải qua đủ năm vế dưới đây; vế nào không áp dụng thì ghi
thẳng vì sao trong tiêu chí.

- **(a) Có vế dương trên nội dung MỚI và vế âm trên nội dung CŨ.** Chỉ có vế âm ("không còn câu
  X") thì xoá trắng tệp cũng ĐẠT. Bằng chứng: wp782 r3 — A3 chỉ có phép âm (`rg … ⇒ 0
  dòng` trên protocol), không phép nào đòi ADR mang ngưỡng mới
  (`ops/specs/TRAN-CODEX-VA-SENSITIVE-r3.md` mục A3); wp784 r2 — nợ
  `WP784-R2-TIEU-CHI-THIEU-VE-DUONG`.
- **(b) Đo trên văn bản đã nối dòng, hoặc chọn cụm không bị xuống dòng — chỉ trong biên hẹp dưới
  đây.** Markdown được ngắt cột tuỳ người viết, mà `rg` khớp TỪNG dòng: cụm đầy đủ vắt sang dòng sau
  thì `rg -F` không khớp gì (tiêu chí dương đỏ oan); rút mẫu xuống phần đầu cho khỏi vướng chỗ ngắt
  thì một hậu tố sai vẫn khớp (tiêu chí xanh giả). Cả hai đều đổi màu theo chỗ ngắt chứ không theo
  nội dung. Mặc định là nối dòng: gộp khoảng trắng trong phạm vi TỪNG đoạn (không nối qua dòng trống
  hay sang mục khác, kẻo khớp nhầm hai câu không liên quan) rồi khớp TOÀN BỘ lời khẳng định. Khớp
  cụm trên một dòng chỉ được dùng khi cả hai điều sau cùng đúng: cụm ấy là toàn bộ lời khẳng định
  (không phải tiền tố của nó), và phép đo chạy trên một blob đã neo băm nên không bị ngắt dòng lại.
  Đột biến kèm theo: với cách nối dòng, ngắt dòng lại mà giữ nghĩa thì vẫn xanh và đổi hậu tố thì
  đỏ; với cụm cùng dòng chỉ đột biến đổi hậu tố áp dụng — ngắt dòng lại sinh blob MỚI, phải neo băm
  và đo lại, đừng coi phép khớp cùng dòng là đã chịu được ngắt dòng. Bằng chứng: lớp
  "khớp tiền tố cụm bị cắt" của #782, chép ở `ops/specs/PUSH-MOT-LAN-VA-DUNG-VA-r2.md` mục
  `hinh_dang_ke_thua`.
- **(c) Tiêu chí nói "N chỗ" thì đếm theo từng vị trí, không đếm gộp.** Một tổng `≥ N` trên nhiều
  tệp vẫn ĐẠT khi một chỗ có thừa còn chỗ khác vắng hẳn; khớp chuỗi con thay vì nguyên từ còn đếm
  cả thứ không liên quan. Bằng chứng: wp782 r1 A6 đếm chuỗi con trên mọi `*.py` (P1 comment
  4300256160), sửa thành đếm nguyên từ, từng trường, từng tệp; wp784 r2 — nợ `WP784-R2-A7-DO-PHU`.
- **(d) Regex phủ cả dạng chữ lẫn dạng chữ số.** "tám lời gọi" và "8 lời gọi" là cùng một lời
  khai; tiêu chí âm chỉ bắt dạng chữ thì dạng chữ số lọt qua. Bằng chứng: wp782 r5 A2 phải thêm
  `[0-9]+ lời gọi Codex` (P2 comment 4300560293).
- **(e) Lời khai "không cổng nào cưỡng chế" phải đo đủ danh sách vị trí cổng của §20 protocol.**
  Dẫn hai tệp rồi kết luận cho cả kho là lời khai rộng hơn phép đo. Ghi lệnh và kết quả cho TỪNG
  vị trí cổng mà `docs/PROTOCOL_DA_PHIEN.md` §20 liệt kê. Bằng chứng: wp784 g2 — `ADR-0054` mục
  Cưỡng chế ban đầu chỉ dẫn hai tệp, phải đo lại trên đủ sáu vị trí (commit `1182060`, P2 connector
  4302037482 trên PR #785).

Mỗi tiêu chí ghi nó chạy trước review hay sau approve, và có cần chạy mã nền không, theo `ADR-0072` Q1 tới Q3. Tiêu chí thuộc loại
chạy sau approve thì không chạy thử trên nền lúc soạn; màu nền của nó đọc từ CI master.

Trước khi đóng băng, chạy thử trên nền mọi tiêu chí còn lại ĐO ĐƯỢC lúc ấy. Tiêu chí đo hành vi MỚI phải ra
đúng màu "chưa làm"; tiêu chí canh bất biến (`doctrine-scan`, selftest, `release-verify`…) xanh sẵn trên
nền là đúng, và răng của nó đến từ đột biến. Tiêu chí chỉ đo được sau land (canary trên PR đầu tiên sau
land, gate master, receipt LIVE) thì khai điều kiện đo, thời điểm, ai đo và bằng chứng phải đọc lại; nó ở
trạng thái `chưa đo được` cho tới khi đo thật — chưa chạy KHÔNG phải đạt, và đừng thay canary bằng một phép
đo khác. Mỗi tiêu chí kèm một đột biến làm nó đổi màu — nối với L3.

**L7 — Đặc tả không tự đặt điểm hỏi chủ kho.** Một mẫu đã lan từ đặc tả này sang đặc tả khác mà
không ADR, protocol hay skill nào đặt ra: "ngân sách mềm N lời gọi; hai lượt liên tiếp chưa approve ⇒
Review Rescue Checkpoint". Đo 08-11-2026 trên `origin/master` `e3c639b`, đếm tệp trong 581 tệp của
`ops/specs/`: 26 tệp có cụm "liên tiếp chưa approve", 173 tệp có cụm "hỏi chủ kho" (kể cả câu phủ
định). Mỗi điểm hỏi tự đặt là một lần chủ kho phải dừng việc để trả lời. Danh sách những lần được
hỏi nằm ở `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md`; skill này không chép định nghĩa.

- **Không khai ngân sách mềm** dưới trần của dòng khai, và không đặt luật kiểu "N lượt liên tiếp chưa
  approve thì dừng hay hỏi chủ kho". Mức dành sẵn của `ADR-0041` là ngân sách giữ trước, không phải
  trần hay điểm dừng. Lượt thứ hai trở đi theo điều kiện của `ADR-0052` và không cần hỏi ai.
- **Mục `luat_dung` chỉ có hai loại dòng.** (i) Điểm dừng mà protocol hay một ADR đang hiệu lực đã
  đặt: dẫn bằng tên mục hay ADR, không chép lại, không hạ ngưỡng. (ii) Mã E1, E2 hay E3 của danh sách
  đóng, kèm thứ ADR ấy bắt mang theo khi hỏi.
- **Câu nào trong đặc tả nói tới việc hỏi, báo hay chờ chủ kho thì phải mang một mã E.** Điểm dừng
  loại (i) chỉ dừng phiên; khi nó cần chủ kho quyết thì câu hỏi ấy cũng mang mã, thường là E2 vì quyền
  quyết thuộc chủ kho (chạm trần cứng, việc protocol giao chủ kho duyệt). Không gắn được mã nào thì đó
  không phải điểm hỏi: phiên đang giữ việc tự quyết, rồi ghi gốc rễ, phương án chọn và phép đo chống đỡ
  vào revision kế tiếp hay handoff.
- **Mục `pham_vi_e` khai đặc tả có chạm E4, E5 không**, theo định nghĩa của ADR ấy; không rõ thì khai là
  chạm. Đặc tả của packet thuộc Mission chủ kho đã duyệt hướng, không chạm E4, E5 và không đảo quyết
  định nào của chủ kho, được người soạn đóng băng khi một review độc lập approve; đặc tả khác chờ chủ
  kho duyệt băm. Với packet như thế, vòng hỏi ở mục 1 lấy câu trả lời từ các quyết định Mission đã ghi;
  câu không trả lời được từ đó mà cũng không thuộc mã E nào thì người soạn tự quyết và ghi vào sổ quyết
  định uỷ quyền. Cho đúng loại packet ấy, luật này thắng hai câu của mục 1, "Quyết định thì luôn là của
  người dùng" và "Không hành động cho tới khi người dùng xác nhận đã hiểu giống nhau": thứ thay cho lần
  xác nhận là review độc lập approve.

## 3. Đo trước khi hỏi

Trước vòng 1, tự đo và ĐƯA SỐ vào câu hỏi, đừng bắt người dùng nhớ hộ:

- kích thước dự kiến (`git diff --numstat` trên phạm vi tương đương gần nhất) — đối chiếu
  ngưỡng thường ở `docs/adr/0044-nguong-kich-thuoc-packet-theo-do-luong.md`; packet `sensitive`
  đối chiếu cặp số ở `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`; số lời gọi Codex
  review dự kiến đối chiếu trần ở `docs/adr/0055-tran-loi-goi-codex-len-muoi.md`. Skill này
  không chép ngưỡng; đặc tả ghi số đo, trần hay khối vượt trần (`nang_tran`) theo đúng dạng ADR
  tương ứng quy định;
- dòng khai trần: **mọi đặc tả mới đều có dòng khai của `ADR-0055`**, đứng riêng một dòng ở đầu tệp:
  `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`
  OID ấy là commit land `ADR-0055` trên nhánh mặc định (merge PR #926). Trước khi đóng băng, chạy lại
  ba phép đo ở mục *Hiệu lực* của `ADR-0055`. Trần lời gọi do bảng ở mục ấy chọn theo các dòng khai
  của đặc tả: thiếu dòng này thì `ADR-0055` không áp và trần theo luật của `ADR-0052`, thấp hơn trần
  của `ADR-0055`, nên trần chạm sớm hơn và mỗi lần chạm là một lần hỏi chủ kho. Đừng thêm dòng
  `ADR-0052` cạnh dòng `ADR-0055`: bảng ấy chọn trần thấp hơn khi có cả hai. Skill này không chép con
  số của bảng. Packet `sensitive` khai thêm dòng của `ADR-0053`:
  `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`
  Giá trị sau `@` luôn là OID 40 ký tự của commit LAND ADR trên nhánh mặc định, không phải một commit
  bất kỳ có chứa ADR (base của packet chứa ADR mà không phải commit land). ADR nào đang hiệu lực thì
  hỏi bảng định tuyến ADR của `docs/PROTOCOL_DA_PHIEN.md`;
- dòng khai dừng sớm: **mọi đặc tả mới có thêm dòng** `tran_dung_som: ADR-0069`, đứng riêng một dòng ở
  đầu tệp, dưới các dòng khai trần khác. Dòng này chỉ hạ trần nên không mang OID. Trần, đường ra và luật
  lớp lặp ở `docs/adr/0069-dung-som-vong-va.md`; skill này không chép con số;
- write set dự kiến có giao với packet nào đang mở không;
- base dự kiến có phải tổ tiên của nhánh mặc định không;
- lớp review theo đường dẫn bị chạm (`docs/PROTOCOL_DA_PHIEN.md` §8), fail-closed khi không rõ.

Một câu hỏi mang sẵn số đo tốn của người dùng một chữ; cùng câu hỏi ấy không có số đo tốn họ
một buổi.

## 4. Thứ phải xuất ra

`ops/specs/<packet-id>.md`, các mục dưới đây đủ cả, mục nào rỗng thì ghi rõ **RỖNG VÌ SAO**:

| mục | nội dung |
|---|---|
| `packet_id` · `packet_issue` | định danh |
| `nguon_cap_viec` | trỏ một dòng kế hoạch `tệp:dòng`, HOẶC biên nhận/packet cha nếu là khắc phục |
| `review_class` | theo đường dẫn bị chạm; không rõ ⇒ mức chặt nhất |
| `write_set` | liệt kê từng đường dẫn, không dùng ký tự đại diện |
| `ngoai_pham_vi` | thứ CỐ Ý không làm, kèm lý do |
| `muc_tieu` | mỗi mục một dòng, đánh số, mỗi dòng chiếu vào một đường dẫn ở `write_set` (L2) |
| `nghiem_thu` | mỗi mục tiêu ≥1 tiêu chí, mỗi tiêu chí nêu phép đo làm nó ĐỎ (L3) |
| `tran_*` | dòng khai trần ở đầu tệp theo mục 3; mặc định có dòng của `ADR-0055` và dòng của `ADR-0069` |
| `luat_dung` | điểm dừng của protocol hay ADR dẫn bằng tên, và mã E1–E3 theo L7; không có ngân sách mềm |
| `pham_vi_e` | chạm E4, chạm E5 hay không chạm, theo L7; không rõ thì khai là chạm |
| `hinh_dang_ke_thua` | chép từ biên nhận tiền nhiệm; không phải packet khắc phục thì ghi `khong_ap_dung` (L4) |
| `chua_do_duoc` | thứ không kiểm được từ phiên này — ghi thẳng, đừng giấu sau chữ "có thể" |

Review và đẩy đặc tả lúc nào: `ADR-0072` Q4.

Xong thì in băm để đưa vào lease:

```
sha256sum ops/specs/<packet-id>.md
```

Băm ấy là giá trị của `spec_sha256` trong lease. Đặc tả sống trong kho và có băm thì nó diff
được, review được, và không đổi sau lưng ai — khác hẳn một đặc tả nằm trong thân Issue.

## 5. Skill này KHÔNG làm gì

Nó **không** cấp việc. Đặc tả không phải lease, và một cây quyết định đã chốt cũng không phải
lease. Sau khi đóng băng vẫn phải có Issue và lease còn hiệu lực theo `docs/PROTOCOL_DA_PHIEN.md`
§3.2 và §4 thì mới được bắt tay. Phiên nào đọc spec rồi tự làm là tự cấp việc cho mình.

Nó cũng **không** tự sửa đặc tả đã đóng băng. Đặc tả đã có băm mà cần đổi thì đi qua bản sửa
đổi mới; sửa đè là làm băm trong lease trỏ vào một thứ không còn tồn tại.
