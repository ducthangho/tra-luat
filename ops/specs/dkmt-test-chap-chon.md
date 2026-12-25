tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required
---
kieu: dac_ta_packet
packet_id: dkmt-test-chap-chon
revision: 2
packet_issue: 1912
trang_thai: nhap   # đóng băng khi review độc lập approve VÀ chủ kho duyệt băm
---

# dkmt-test-chap-chon r2 — `test_dkmt.py` không còn đỏ vì máy chậm hay vì trùng cổng

- `executor`: `claude`, chính phiên Claude Code đang soạn đặc tả này.
- `reviewer_provider`: `google_antigravity`; `model_family: gemini`; `execution_surface: antigravity`;
  `transport: machine/local`; model yêu cầu `gemini-helium-high`.
- `nguon_cap_viec`: lời chủ kho trong phiên Claude Code ngày 25-12-2026 (UTC), chép nguyên văn ở Issue #1912. Không thuộc Mission nào.
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` ở `origin/master` `c423f99` trên ba đường dẫn ở mục 6, đo 02:44Z 25-12-2026).
- `immutable_baseline`: `e4e626012c7ea4af1cd2e88fef5d88cfe78e646c`, head của PR #1910 (#1900). Base thật là `master` sau khi PR ấy merge. Packet cần
  `until_gone`, đồ giả mà #1900 thêm vào `bridge.rs`.

Đường dẫn trong đặc tả tính từ `.agents/skills/dieu-khien-may-tinh/`, trừ `ops/`. Số dòng tính theo nền.

**Đổi so với r1** (review lượt 1, `changes_requested`, đặc tả sha256 `396a3956d71a56f5073ab29ee0aad61513de39ba342aaf55bedf7e014568963f`).

| finding | sửa ở r2 |
|---|---|
| F01 (P2) `dung-cong-da-nha` | S4: `closed_port` giữ cổng UDP cùng số tới hết lượt chạy, nên hai lượt chạy cùng lúc không bao giờ nhận cùng cổng. `va-cham.py` dựng thêm đúng ca ấy |
| F02 (P2) `test-phu-thuoc-toc-do-may` | S3, S5, S7: `only_one_drain_…`, `shutdown_needs_…`, `children_gone`, `limit`, `heard_for_25_s`, `lost_…` không còn đua giờ. `may-cham.sh` làm chậm thêm hai chỗ. Bảng chỗ giữ lại viết đủ |
| F03 (P2) `loi-cau-hinh-bao-sai` | S6: Python trả câu lỗi ở mức `pre_exec`, không ném ra ngoài, nên vẫn mã 20 và vẫn đi đường dự phòng như Node. Ca `py:wrong_setting` đi qua cả lệnh |
| F04 (P3) `ca-test-mat-rang` | mọi đột biến đòi câu lỗi riêng. Đột biến bỏ `dkmtStage` không ca nào thấy được, xem mục 4 |
| F05 (P3) `tuan-thu-trinh-bay-dac-ta` | băm đủ, giờ đo, công cụ `ten-ca.py` cho A5, ví dụ ở F03 của #1895 |

## 1. Lỗi và chữ ký lỗi

Hai ca đỏ trên CI ngày 25-12-2026, ở mã không ai sửa:

| ca | nơi đỏ | chữ ký |
|---|---|---|
| `hostd:late_command_reopens_the_gate` | Windows, `master` `5d0dbd4b`, run 51703113420, 2041/2042 | `{'exiting': True, 'ok': True}` thay cho 409 |
| `py:port_taken_by_other_bridge` | Linux, `e4e6260`, job 159847576008, 2063/2064 | `the fallback service was asked` |

Cả hai tái hiện được trên Linux bằng công cụ ở `ops/specs/dkmt-test-chap-chon/`, đúng chữ ký:

| công cụ | dựng ra cái gì | nền | bản vá thử |
|---|---|---|---|
| `may-cham.sh` | lệnh gửi ở luồng nền đi chậm 3 giây; ca đứng 3 giây sau khi thả lệnh đang giữ; `bridge` mở chậm 7 giây | 10/12: đỏ `late_command_…` và `shutdown_needs_the_secret` | 12/12 |
| `va-cham.py` | hệ điều hành cấp lại cổng của `dead_port` cho máy chủ giả của ca chạy cùng lúc; lượt chạy khác chỉ còn đúng cổng ấy để chọn | ĐỎ `the fallback service was asked` | XANH |

## 2. Nguyên nhân

Test sai; host và router đúng.

1. **Chờ theo giờ.** `in_background` (`test_dkmt.py:806`) mở một luồng rồi ngủ 0,5 giây, và bên gọi coi như lệnh đã tới host. Lệnh chưa tới thì host
   thấy mình rảnh nên tắt, đúng luật. Cùng lớp:
   - `late_command_…` còn cần host nhận yêu cầu tắt trong 4 giây, vì lệnh dài 34 giây so với hạn chờ 30 giây;
   - `force_stops_at_once` đo cả lúc lệnh chưa tới;
   - `answers_outlive_the_host` ngủ 1 giây, 0,5 giây rồi 3 giây;
   - `only_one_drain_…` phải kịp gửi yêu cầu tắt thứ hai trong 1,5 giây;
   - `late_answer_…` ngủ 0,5 giây để hai lệnh tới đúng thứ tự;
   - `shutdown_needs_the_secret` chỉ chờ host mở trong 5 giây; `children_gone` chỉ chờ 5 giây;
   - `limit` đếm kết nối trong khi mỗi câu trả lời chỉ giữ 0,5 giây; `lost_…` đặt hạn 2 giây cho cả lệnh phải thành công.
2. **Dùng cổng đã nhả.** `run_case(dead=True)` mở một máy chủ, lấy số cổng, đóng máy chủ, rồi để router gọi vào cổng ấy. Cổng nằm trong dải mà hệ
   điều hành tự cấp, nên máy chủ giả của ca khác có thể nhận đúng nó và thấy một yêu cầu lạ. Cùng lớp: `Rig.start` và `shutdown_needs_the_secret` lấy một
   cổng rảnh theo cách ấy rồi mới giao cho `dkmt-hostd`.

Nguyên nhân 1 của ca thứ nhất và nguyên nhân 2 đều đã tái hiện. Chưa chắc lần đỏ trên CI của ca thứ hai đúng là do nguyên nhân 2: log chỉ có câu báo
lỗi. Khả năng khác là máy chủ giả trả lời quá chậm, nên router chuyển kênh dự phòng đúng luật. S4 làm cho lần đỏ sau, nếu có, tự nói ra nguyên nhân.

Hai góp ý P3 còn nợ của #1895 (verdict lượt 4 ở `ops/specs/dkmt-may-tat/`):

- **F03.** Router Node nhận ra lỗi cấu hình bằng cách so câu lỗi với `/^Invalid /`. Lỗi có câu khác thì bị coi là máy đích tắt, và lỗi mạng bắt đầu
  bằng `Invalid ` thì bị coi là lỗi cấu hình. Lỗi thật đi qua đường này là `Invalid proxy credentials encoding`. Router Python chưa có nhánh tương ứng.
- **F05.** Chưa có ca cho router Node khi đi https thẳng và khi đi qua proxy, chưa có ca cho mốc 25 giây của `HEARD`; ca `limit` đòi đúng 8 kết nối;
  chọn ca bằng chữ `node` trong tên lệnh.

## 3. `muc_tieu`

| mã | mục tiêu | tệp |
|---|---|---|
| M1 | Ca nào cần "lệnh đã tới" thì chờ đúng điều ấy, không chờ theo giờ | `scripts/test_dkmt.py` |
| M2 | Không ca nào dùng một cổng mà ca khác có thể nhận | `scripts/test_dkmt.py` |
| M3 | Lỗi cấu hình mang kiểu lỗi riêng, không bị báo thành máy đích tắt | `scripts/dc-mcp-server.mjs`, `scripts/dc-router.py`; ca ở `scripts/test_dkmt.py` |
| M4 | Router Node có ca cho https thẳng, proxy, và mốc 25 giây | `scripts/test_dkmt.py` |

Bất biến: không ca nào bị xoá, bỏ qua hay mất răng.

## 4. Cách sửa

Bản vá thử `ops/specs/dkmt-test-chap-chon/ban-thu.patch` (sha256
`14b08e47b18a2aa008c5aea96b7aa715536e360977e1aebdf0045f47ea68c245`) đã chạy được; mã của packet dựng từ nó.

| mã | sửa |
|---|---|
| S1 | `wait_until(done, what)`: chờ một điều kiện, hạn 60 giây, tức hạn mà chỉ chương trình hỏng mới chạm tới. |
| S2 | `in_background` không ngủ nữa. `Rig.running(...)` gửi lệnh và chỉ trả về khi Desktop Commander giả đã ghi lệnh vào nhật ký của nó, tức lệnh đã vào cổng của host. Mọi ca cần một lệnh đang chạy đều dùng hàm này. |
| S3 | Lệnh phải còn chạy trong lúc đo thì kết thúc khi ca xoá một tệp (`until_gone`), không theo giờ: `late_command_…`, `only_one_drain_…`, `answers_outlive_…`. Ca cuối chờ tới khi tiến trình host hết, thay cho ngủ 3 giây. `only_one_drain_…`: trong lúc chờ lệnh, yêu cầu tắt thứ hai bị từ chối và đọc output vẫn được; sau đó Desktop Commander giả giữ câu trả lời về phiên tới khi ca xoá tệp `hold`. Host chỉ chờ câu ấy 5 giây rồi mở cổng lại, nên một luồng nền gửi lại yêu cầu tắt cho tới khi được nhận; ca hỏi tới khi thấy việc đọc bị từ chối, rồi mới xoá `hold`. Ca lỡ một lần 5 giây thì còn lần sau. |
| S4 | `closed_port()`: lấy cổng trong khoảng 20000 tới 31999, thấp hơn dải tự cấp mặc định của Linux (32768) và Windows (49152). Cổng UDP cùng số được giữ tới hết lượt chạy, nên không ca nào khác và không lượt chạy nào khác trên máy lấy lại nó; TCP vẫn trống cho `dkmt-hostd`. `dead_port`, `Rig.start`, `shutdown_needs_the_secret` dùng hàm này. Khi dịch vụ dự phòng bị gọi, câu báo lỗi in yêu cầu đã nhận (bỏ ba header mang khoá), router đã gửi gì cho relay, và output của router. |
| S5 | `late_answer_…` chờ hai lệnh tới rồi mới gửi lệnh thứ ba; câu trả lời muộn là 10 giây. `limit`: máy chủ giả giữ mọi câu trả lời, ca chờ đủ 8 lệnh cùng tới, đòi không có lệnh thứ chín, rồi mới thả. `force_stops_…` đòi dưới 25 giây, vì chờ lệnh mất 30 giây. `children_gone` và lúc chờ host mở ở `shutdown_needs_…` dùng `wait_until`. `lost_…` có hạn 6 giây. |
| S6 | Node: lớp `ConfigError`, luôn mang `dkmtStage: 'pre_exec'`, thay `Error` ở những chỗ kiểm địa chỉ và proxy; `sayHello` nhận nó bằng `instanceof`. Python: `_say_hello` trả nguyên câu của `IdentityConfigError`, không thêm "máy có thể đã tắt". |
| S7 | Ca mới cho Node: `far:https`, `far:https:silent`, `far:proxy`, `far:proxy:silent`, `far:proxy:bad_credentials`, `far:heard_for_25_s`. Một tệp nạp trước (`--require`) thay `tls.connect` bằng kết nối thường và cho đồng hồ `performance.now` đứng ở số mà ca ghi, nên không cần chứng thư, không chờ 25 giây thật và không trôi theo máy. Ca chọn theo đuôi `.mjs`. Python: `py:wrong_setting`, chạy trọn lệnh `call`, đòi mã 20. |

**Hành vi đổi ở hai router** là câu báo lỗi khi cấu hình sai: nói thẳng cấu hình sai thay vì đoán máy đích tắt. Mã thoát và đường dự phòng của lần hỏi
`/health` giữ nguyên ở cả hai (`pre_exec`). Riêng Node, lỗi địa chỉ hay proxy ném ra ngoài lần hỏi ấy trước đây không mang `dkmtStage`, nên có thể bị báo
`OUTCOME_UNKNOWN` dù chưa gửi gì; nay là `pre_exec`. Bình thường `handleRequest` đã kiểm cấu hình trước, nên đường này khó tới. Vì vậy không ca nào thấy được
đột biến bỏ `dkmtStage` khỏi `ConfigError` (đã thử: 3/3 vẫn xanh); trường ấy là lớp chặn thứ hai.

Không chọn: tăng 0,5 giây lên vài giây (máy chậm hơn vẫn đỏ, và mọi lượt đều chậm đi); chạy lại ca đỏ (giấu lỗi); chạy từng ca một (chậm nhiều lần, và
nguyên nhân 1 vẫn còn); đưa chứng thư thử vào kho (bộ quét bí mật chặn khối khoá riêng).

### Chỗ còn đo theo giờ, giữ có chủ ý

| chỗ | vì sao giữ |
|---|---|
| `port_service` dưới 5 giây; `one_call` dưới 12 giây | chính là điều phải đo: router có hạn. Bình thường 0,75 giây và 5 giây; đột biến ở hai ca mới vượt 30 giây |
| `force_stops_…` dưới 25 giây | phân biệt với hạn chờ lệnh 30 giây |
| `lost_…` hạn 6 giây | ca phải chờ hết hạn mới thấy mất câu trả lời; lệnh đầu còn dư gần 6 giây |
| `late_answer_…` trả lời sau 10 giây | phải đến sau lệnh bị cắt ở giây thứ nhất; dư 9 giây |
| `time.sleep` trong máy chủ giả | là độ trễ của đồ giả, không phải lúc chờ của ca |
| `limit` ngủ 0,5 giây; `tunnel_survives_…` 0,2 giây; `waits_for_…` với lệnh dài 2,5 giây | chờ xem có việc không được xảy ra; thiếu giờ thì ca chỉ yếu đi, không đỏ |
| các hạn từ 30 giây trở lên của tiến trình con và `wait_until` | chỉ chương trình hỏng mới chạm tới |

## 5. `nghiem_thu`

"Ứng viên" là head của PR mã. Công cụ ở `ops/specs/dkmt-test-chap-chon/`.

| mã | mục tiêu | phép đo | thứ làm nó đỏ |
|---|---|---|---|
| A1 | M1 | Linux, `may-cham.sh`: `test_dkmt: 12/12` | nền: 10/12 |
| A2 | M2 | Linux, `va-cham.py`: dòng cuối `XANH` | nền: `ĐỎ the fallback service was asked`; danh sách cổng chỉ giữ trong bộ nhớ của một lượt (r1): `ĐỎ lượt khác cũng nhận cổng` |
| A3 | M1 tới M4 | Linux, `dot-bien.py`: mười ba đột biến của host và hai router; mỗi cái làm đỏ đúng tập ca nêu tên, đúng câu nêu trong bảng; dòng cuối `ĐẠT 13 đột biến` | sửa test tới mức không còn bắt được lỗi, hoặc bắt vì lý do khác |
| A4 | M1 M2 | Linux: ba lượt trọn bộ chạy cùng lúc; Windows (ASUS hoặc Desktop): ba lượt trọn bộ liền nhau. Mọi lượt đủ `N/N` | một ca đỏ bất kỳ ở bất kỳ lượt nào |
| A5 | bất biến | `ten-ca.py` trên nền và ứng viên: tập của ứng viên chứa trọn tập của nền; phần thêm đúng bảy ca ở S7 | xoá hay đổi tên một ca |
| A6 | tất cả | CI của PR xanh trên Linux và Windows, không chạy lại | một ca đỏ |

Không có luật miễn: một lượt đỏ là chưa đạt; tìm nguyên nhân, vá, đo lại từ đầu trên head mới.

Đã đo trên bản vá thử, ngày 25-12-2026, Linux: A1 12/12 và A2 `XANH` (03:24Z), A3 13/13 (03:30Z), ba lượt chạy cùng lúc
mỗi lượt 2071/2071 (03:26Z tới 03:28Z). Nền: A1 10/12, A2 ĐỎ. A5 (03:24Z): 2064 tên ca ở nền, 2071 ở bản vá thử, thêm đúng bảy ca.
Windows chưa đo: lúc soạn, hai máy đang có phiên khác giữ khoá.

## 6. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`
2. `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs`
3. `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py`

Bản vá thử: 193 dòng thêm, 60 dòng bớt trong 3 tệp (`git diff --numstat`, 03:26Z 25-12-2026). Nằm trong trần của `ADR-0053`, không cần `nang_tran`. Không chạm `rust/`, nên `bin/` không đổi và không máy nào
phải cài lại. `ai-dang-giu` cho ba đường dẫn lúc 02:45Z 25-12-2026: `NGƯỜI_GIỮ 0`; đo lại trước khi cấp lease. Đặc tả, công cụ đo và lease ở nhánh
`ops/dkmt-test-chap-chon`, không nằm trong PR mã.

**Thứ tự.** Sau #1900, trước #1902 rồi #1907. #1902 không chạm ba tệp này; #1907 chạm `test_dkmt.py`, nên dựng trên kết quả của packet này.

## 7. `ngoai_pham_vi`

- **Mã Rust và `bin/`:** không đổi. Router Rust đã nhận lỗi cấu hình bằng cờ riêng.
- **Test Rust của `dkmt-hostd`:** thuộc #1900.
- **`dkmt-router` và gói đang cài trên hai máy:** không đổi.

## 8. `luat_dung`

- Trần và luật lớp lặp: `ADR-0069` Q2, Q3, Q4.
- Một ca đỏ mà nguyên nhân nằm ở mã Rust: dừng, vì ra ngoài phạm vi; mở Issue riêng.

## 9. `pham_vi_e`

Không chạm E4: không đọc hay ghi bí mật, không đẩy gì ra ngoài kho, không cài lên máy nào. Không chạm E5. Packet không thuộc Mission đã được duyệt
hướng nên không tự đóng băng: chủ kho duyệt băm theo luật L7 của skill `soan-spec`.

## 10. `hinh_dang_ke_thua`

Từ #1895: `lan-hoi-khac-dac-ta` (F03) và `ca-test-mat-rang` (F05), mỗi lớp còn một P3 mở sau bốn lượt review. Từ #1900: `test-phu-thuoc-toc-do-may`, đã
đóng ở test Rust; packet này đóng cùng lớp ấy ở `test_dkmt.py`.

## 11. `chua_do_duoc`

- **Nguyên nhân thật của lần đỏ `port_taken_…` trên CI:** log không đủ, xem mục 2.
- **Máy đổi dải cổng tự cấp xuống dưới 32000:** khi ấy va chạm lại có thể xảy ra. CI và hai máy của chủ kho dùng dải mặc định hay không: đo dải trên
  hai máy trước khi nghiệm thu A4; với CI thì chỉ biết là mặc định của hệ điều hành.
- **Windows:** bản vá thử chưa chạy ở máy nào; A4 và A6 đo trên ứng viên.
