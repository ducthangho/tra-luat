# ADR-0073 — Lease Executor 24 giờ, thời gian chờ và nhả sớm

- **Trạng thái:** Accepted (áp dụng theo mục 1 khi land).
- **Căn cứ:** [đặc tả wp2096 r1](https://github.com/ducthangho/tra-luat/blob/1d2b4561ac9248ee524efd5fc6d63b9610070e62/ops/specs/wp2096-r1.md), [chủ kho duyệt băm](https://github.com/ducthangho/tra-luat/issues/2096#issuecomment-8145325979) và [quyết định thi công](https://github.com/ducthangho/tra-luat/issues/2096#issuecomment-8145361043).

## 1. Hiệu lực

Cấp lại lease giữa các vòng vá làm gián đoạn công việc. Giữ quá lâu khi chỉ còn chờ duyệt lại có thể
chặn packet khác. Quyết định này phân biệt hạn tuyệt đối, thời gian không tiến triển và quyền ghi.

- Áp cho lease Executor cấp sau commit land B (#2096) trên nhánh mặc định. Lease đã cấp giữ nguyên luật
  và các mốc đã ghi. Lease Reviewer không thuộc phạm vi này.
- Riêng nhả tự nguyện trước merge (mục 4 và 5) chỉ dành cho lease cấp sau **cả hai** commit land B và
  phần làm rõ INV-01 tại §1 và §1.1 của C (#2097). Mốc là commit muộn hơn trên first-parent của
  `master`. Thiếu một mốc hoặc chưa xác minh được nội dung sửa bất biến thì không nhả sớm.
  Giữ lease theo đường thường ở mục 6, kể cả với lease cấp giữa hai mốc.
- Dispatcher ghi lại hai SHA land cùng thời điểm có hiệu lực trên Issue #2096 để truy vết.
  Thời điểm đăng comment không thay đổi mốc hiệu lực.

## 2. Cấp và giữ quyền ghi

Soạn đặc tả không cần lease mã. Ngay trước khi viết mã, Dispatcher đọc lại quyền cấp, đặc tả đã đóng băng,
băm byte, revision, generation và nền. Lấy đủ ref máy chủ, tính lại effective write set theo §5 và loại
trừ mọi giao nhau trên toàn kho. Thiếu quyền, thiếu dữ liệu hoặc có xung đột thì dừng trước khi cấp.

Ghi `leased_at_utc` đúng thời điểm cấp trong quyết định bền. Lúc cấp, `lease_until` và
`lease_expires_at_utc` cùng bằng `leased_at_utc` cộng đúng 24 giờ. Cả ba trường và mốc rút hạn dùng
UTC dạng `YYYY-MM-DDTHH:MM:SSZ`. Thiếu, lệch, sai dạng hoặc mơ hồ thì dừng ghi. Push lại, heartbeat
và thời gian treo không dời hạn.

Một lease giữ liên tục qua vá, review, selftest, push, CI, Windows, chờ duyệt và tới bước nhả sau merge.
Lease không cấp quyền merge. Tại hạn tuyệt đối, ngừng ghi ngay cả khi đang treo. Muốn tiếp tục sửa,
phải có quyền cấp riêng và lease kế nhiệm, tăng generation, kiểm lại toàn bộ điều kiện cấp. Không nối hạn
tại chỗ. Khi thay lease còn sống, phải ghi và đọc lại đủ bia mộ hai chiều trước khi giao quyền mới.

Hết hạn thật hoặc thu hồi thì xử lý theo ADR-0028. Dispatcher tăng generation, giữ SHA cuối trong
projection và journal, đánh dấu nhánh và PR cũ `stale`, ngăn heartbeat, push và handoff của thế hệ cũ.
Không tự merge hoặc tự cherry-pick. Sau merge chỉ tiếp tục các thao tác nằm trong land authority còn hạn
theo §4 và §13.1. Hết quyền thì bàn giao phần còn lại.

## 3. Tính 360 phút không tiến triển

Dispatcher độc lập với Executor xác nhận trên Issue từng mốc UTC và đọc lại bằng chứng. Tính từ khi
cấp hoặc từ lần tiến triển gần nhất, trừ thời lượng **hợp** các khoảng treo có chứng cứ trong đoạn đang
xét. Hai khoảng từ phút 0 tới 20 và từ phút 10 tới 30 chỉ trừ 30 phút. Đủ 360 phút hoạt động thì
Dispatcher thực hiện thủ tục thu hồi theo thẩm quyền hiện hành. Không tự đặt lại đồng hồ lúc vào hoặc
ra hàng đợi.

Chỉ ba sự kiện sau được đặt lại đồng hồ, mỗi sự kiện tính một lần tại thời điểm phát sinh, phải có
bằng chứng được Dispatcher xác nhận và đọc lại. Heartbeat trống, đăng lại cùng kết quả hoặc tự khai
không được tính.

1. Commit mới trong write set hoàn thành một mục đặc tả hoặc khắc phục finding, có SHA và đối chiếu.
2. Kết quả mới của phép kiểm bắt buộc trên đúng head, có lệnh hoặc run, kết luận và SHA.
3. Handoff hợp lệ cho vòng review mới theo §7, có định danh vòng và head.

Giữ nguyên chế độ `review_sla` của §4 khi đang review. Timestamp tuyệt đối mặc định bằng lúc vào
`reviewing` cộng hai giờ khi đo được. Thiếu, sai hoặc mơ hồ thì không treo theo review. Quá SLA thì
tính tiếp. Sau `changes_requested`, Executor phải heartbeat trong 15 phút, nếu không thì thu hồi
theo quy định đó dù đồng hồ chưa đủ 360 phút.

Ngoài SLA, chỉ treo khi PR đúng head không còn việc Executor và chỉ chờ chủ kho duyệt hoặc chỉ chờ
máy Windows. Dispatcher ghi trên Issue mốc vào và ra, head, URL PR, kết quả từng gate, lý do, người
xác nhận và nguồn đối chiếu. Trong khi chờ, xác minh lại điều kiện tới thời điểm đo. Không chấp nhận
Executor tự xác nhận. Khoảng nào không chứng minh được vẫn tính. Máy Windows đang kiểm, gate đang chạy,
phải vá, head đổi, hết chờ hoặc mất chứng cứ thì không được trừ theo diện này. Tính tiếp số phút đã
tích lũy nếu không có sự kiện tiến triển mới. Hạn 24 giờ vẫn chạy.

## 4. Nhả tự nguyện khi chỉ còn chờ duyệt

Áp dụng mốc kép ở mục 1. Executor phải đồng ý dừng ghi và xác nhận mọi tiến trình ghi đã ngừng.
Dispatcher đo lại **đồng thời** ba điều kiện ngay trước công bố.

1. Packet khác đã `ready`, có băm đóng băng và đủ quyền cần thiết.
2. Trên đủ ref mới và closure cả hai bên, chỉ phần giao với lease này chặn packet đó.
   Ghi rõ từng tệp giao và kết quả `ai-dang-giu`. Thiếu bằng chứng về nguyên nhân chặn thì giữ lease.
3. PR chỉ còn chờ chủ kho duyệt liên tục **quá 30 phút**, đủ kết luận bắt buộc, không gate nào
   đang chạy hoặc xếp hàng. Tính từ mốc muộn nhất trong ba mốc: gate cuối kết thúc, đủ M6 và đã bỏ
   draft, Dispatcher xác nhận vào chờ. Gián đoạn thì tính lại khi đủ cả ba. Đúng 30 phút vẫn giữ.
   Chỉ chờ Windows không cho phép nhả sớm.

Chỉ chủ kho được quyết định riêng bằng comment trực tiếp trên Issue của bên nhả. Không nhận ghi hộ.
Quyết định phải neo lease ID, revision, generation, head PR, nhánh lease và đầu nhánh, hai packet,
bằng chứng ba điều kiện. Chỉ chủ kho hoặc Dispatcher được chỉ đích danh trong quyết định thực hiện
đúng lần ấy. Quyền `cap_lease` không bao gồm nhả sớm. Không dùng bản ghi agent tự khai `thu_hoi_boi`.
Có thay đổi thì đo lại, sai neo thì dừng và không dùng lại quyết định cũ.

### Công bố

1. Xác minh lease còn sống và đã có dấu bot đăng thành công đúng lease. Thiếu dấu thì dừng trước
   push vì đăng một lease đã hết hạn lần đầu có thể trả rc 8.
2. Trên chính nhánh lease, tạo commit chỉ rút **cả hai** trường hạn về cùng một thời điểm UTC đã tới,
   đúng dạng mục 2. Hạn mới phải nhỏ hơn hạn cũ, không muộn hơn giờ commit và không muộn hơn lúc đo.
   Áp quy tắc này kể cả khi cổng D5 dung sai tới 20 phút sau giờ commit. Giữ nguyên `leased_at_utc`.
3. Đọc lại đầu cũ, chỉ push fast-forward từ đúng đầu đã kiểm. Không bỏ CI. Đọc lại SHA và hai hạn
   trên máy chủ. Kiểm workflow `ops-publish-lease.yml` đúng commit thành công, `kiem-github` nhận ra
   dấu đã đăng (rc 9, giữ comment bot cũ). Không coi rc 8 hay thiếu kết luận là thành công.
4. Chỉ lưu lý do nhả, URL quyết định và giờ UTC nhả trong biên nhận trên Issue, kèm định danh hai bên,
   SHA trước và sau, hai hạn, bằng chứng kiểm và URL run. Đăng rồi đọc lại khớp. Giữ nhánh lease tới
   đợt 2. Quét lại đầy đủ ref và xác nhận người giữ cũ đã hết quyền trước khi xét cấp cho bên chờ.

Nếu công bố hoặc đọc lại dở dang, dừng cả hai bên. Chỉ tiếp tục sau đối soát đủ mọi bằng chứng trên.
Nếu xác minh được chưa công bố và lease cũ còn nguyên hiệu lực thì chỉ bên cũ được tiếp tục.
Không tự khôi phục hạn đã rút hoặc dùng comment bot cũ làm bằng chứng lease còn sống.

## 5. PR đã nhả sớm

Nhả hợp lệ chấm dứt quyền ghi. Từ chối heartbeat, push và handoff theo lease đã nhả kể cả khi chưa
tăng generation. Riêng việc nhả này không tăng generation ngay, không làm PR `stale`. Cần sửa tiếp,
kể cả để giải quyết conflict, phải cấp lease thế hệ mới theo mục 2 trước khi ghi. Head thay đổi
thì dừng merge, đối soát, review lại, chạy CI lại và duyệt lại. Bằng chứng cũ không còn hiệu lực.

Nếu chỉ merge head nguyên vẹn, không cần cấp lại quyền ghi mã. Land Operator kiểm lại thẩm quyền
riêng, hạn, toàn bộ gate và fence trước merge. Nếu lease khác còn sống giao effective write set thì
hoãn merge, không ép nhả. Khi hết giao, đọc lại đủ ref và xét lại cả sáu kích hoạt ở §5.1. Bên kia
đã merge tệp giao write set thì trúng kích hoạt 2, kể cả khi Git merge sạch. Khi có kích hoạt,
chạy lại gate sau merge theo §5.1. Không mở rộng quyền sang nền mới hoặc miễn bất kỳ cổng nào vì đã nhả.

## 6. Hậu merge và phạm vi thay thế

Đường thường theo ADR-0070 D1. Sau bằng chứng hậu merge và bản ghi M8 đọc lại khớp, Land Operator
dọn đợt 1 hoặc ghi `chuyen_lich` kèm lý do rồi nhả ngay, không chờ đóng Issue. Nếu rút hạn thì dùng
cùng quy tắc hai hạn và kiểm công bố ở mục 4, dẫn quyền hậu merge M7 thay cho quyết định nhả sớm.
Khi lease cuối đã nhả sớm, tại bước nhả chỉ kiểm lại biên nhận và commit đó. Nếu đã cấp lại, xử lý
**lease cuối cùng**, không dùng lần nhả trước thay thế. Cả hai đường đều dọn đợt 2, giữ điều kiện
tạo tag và xóa ref, đăng và đọc lại D10 rồi `kiem-dong-wp` trước khi đóng.

| Nguồn | Phần thay đổi cho lease thuộc phạm vi áp dụng |
|---|---|
| ADR-0028, đoạn đầu | Chỉ tách nhả tự nguyện hợp lệ khỏi việc tăng generation ngay và đánh stale. Cả nhả sớm, thu hồi và hết hạn thật đều chặn heartbeat, push, handoff cũ. |
| ADR-0056 | Giữ ngưỡng 360 phút, SLA và heartbeat. Trừ khoảng chờ theo mục 3, không đổi hạn tuyệt đối khi treo. |
| ADR-0060 M7, M8 | Cho phép land head nguyên vẹn theo mục 5. M7 không cấp ngược quyền nhả trước merge. M8 ghi lease cuối và dẫn biên nhận sớm nếu có. |
| ADR-0067 | Giữ giới hạn người thu hồi và quyền cap_lease. Trong hau_merge, bước nha_lease xác minh lần nhả sớm nếu đúng lease cuối. Không đổi danh sách hay thêm quyền thường trực. |
| ADR-0070 D1, D10 | Giữ thứ tự, thay thao tác nhả bằng xác minh nếu đã nhả sớm. D10 dẫn đúng commit rút hạn hoặc bia mộ của lease cuối đọc lại từ máy chủ. |

Giữ nguyên thẩm quyền miễn và điều kiện đóng. Miễn sai SHA không có hiệu lực. Nếu chỉ miễn CI hậu merge
qua D2 thì vẫn phải kiểm tay `landed` đúng true, đủ bốn mốc `moc_10_2_2` và `nghiem_thu` của M8.
Thiếu bất kỳ vế nào vẫn chặn đóng. Các điều khoản khác của ADR cũ giữ nguyên.

## 7. Kiểm và xem lại

Dispatcher kiểm tay các mốc, bằng chứng chờ, quyền nhả và giao tệp. Land Operator kiểm tay điều kiện
merge và biên nhận. Công cụ hiện hành chỉ kiểm từng phần nêu ở §4 và §20. Nếu cổng từ chối thì giữ
chặn, ghi bằng chứng và tách việc, không bỏ qua cổng.

Từ khi B land, ghi trên Issue từng lần chặn theo cặp packet, mốc bắt đầu, hết chặn, tệp giao và lý do
cấp lại theo packet và revision. Sau 28 ngày từ mốc kép, Dispatcher so 28 ngày kể từ mốc đó với 28 ngày
ngay trước B. Báo số lần cấp lại vì hết hạn hoặc nhả tự nguyện, số cặp bị chặn, trung vị và P90 thời gian
chờ, số lần nhả sai và số lần hai lease sống giao nhau. Nêu cỡ mẫu, khoảng chờ chưa kết thúc và phần
chưa đo được. Không coi dữ liệu thiếu là số không. Xét lại nếu số lần cấp lại không giảm, thời gian chờ
tăng hoặc có bất kỳ lần nhả sai hay giao lease nào.
