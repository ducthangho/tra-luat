# Sổ bằng chứng ngân sách review #1458 và #1464

Packet wp1576 r4 g5, Mission #1574 r1. Git nền `26a6e2a0f7addcaa26cb6e01c3ad690dd9ec860f`, tree `246de9a45435e2c63c866a1b597e22965b0a81e7`. Mỗi PR có bằng chứng app báo hoàn tất code review trên exact head. Tổng số lượt đã chi, bộ đếm used và số dư lịch sử của từng PR vẫn unknown.

## Nguồn và cách tái lập

- Snapshot REST GET công khai do dispatcher ghim, lưu ngoài Git. Bản cấp cho phiên g5 đặt tại `../sources/` tính từ checkout được giao. Tệp `manifest.json` có SHA-256 `08856d63904f443df2c6ea9dbb28c3a72506a8b2079ff0e359ce2e77492c3906`. Đã khớp SHA-256 của cả 26 tệp theo manifest. Số `NN` trong bảng trỏ tới mục `file: NN.json` của manifest. Danh sách và khoảng số mở rộng theo cùng quy tắc. Endpoint dưới đây tương đối với `https://api.github.com/repos/ducthangho/tra-luat/`. HTTP 200 chỉ chứng minh snapshot có phản hồi cho truy vấn đã ghi.
- Tái lập hash và chọn trường theo ID. Với summary, đọc giá trị `code_review` trong marker `codex-review-state:v1` như dữ liệu; đối chiếu giờ cập nhật và cột trigger hiển thị. So `head_sha`, `app.slug` và `external_id` trên từng check run/suite nếu có. Với Git, dùng `git show <baseline>:<path>` và `git rev-parse <baseline>:<path>`.
- GET bổ sung bằng `curl -q -sS --max-time 8` tới `issues/comments/{id}` cho 7047848860, 7053593796 và 7243845652 đều rc 7, HTTP 000 (proxy không kết nối). Nội dung gốc ngoài snapshot giữ unknown. Phạm vi E2 dựa trên đối soát #1471. Khoản +2 cửa sổ errata được đặc tả r5 ghi lại.
- [Chỉ thị Mission #1574](https://github.com/ducthangho/tra-luat/issues/1574#issuecomment-7243811302) (`18.json`), [đối soát #1471](https://github.com/ducthangho/tra-luat/issues/1471#issuecomment-7243973375) (`16.json`) và [diagnostic #1575](https://github.com/ducthangho/tra-luat/issues/1575#issuecomment-7243845652) định vị phạm vi. Sổ này không lấy lời khai của đối soát thay cho biên nhận từng lượt.

Lưu đoạn sau thành `verify_snapshot.py` trong scratch và chạy `python verify_snapshot.py /duong/dan/toi/snapshot`, với đối số là thư mục chứa `manifest.json`.

```python
from hashlib import sha256
from pathlib import Path
import json
import sys

root = Path(sys.argv[1])
manifest = (root / "manifest.json").read_bytes()
assert sha256(manifest).hexdigest() == "08856d63904f443df2c6ea9dbb28c3a72506a8b2079ff0e359ce2e77492c3906"
for entry in json.loads(manifest):
    raw = (root / entry["file"]).read_bytes()
    assert sha256(raw).hexdigest() == entry["sha256"], entry["file"]
    print(entry["file"], entry["status"], entry["url"])
```

## Sổ sự kiện

| PR / ID REST | Exact head từ `pulls/{pr}` và commit list | Merge UTC / merge SHA từ events |
|---|---|---|
| #1458 / 5412465636 (`01,07`) | `1ee89b04e25c6787348010d506d10e38e41dcb64` (H1) | 2026-11-20 12:24:04Z, event 36767456589, `0f9aa2a2cc697129e1f5be72feddf60986286865` (`06`) |
| #1464 / 5416919754 (`08,14`) | `eebcd71cca93cf769943850bbd2b2c9ce6b56820` (H2) | 2026-11-20 17:15:15Z, event 36793973618, `48d372e14f190dae83a75ccbca8ee9a0b25635c5` (`13`) |

Ngày của mọi dòng sau là 2026-11-20 UTC. H1/H2 tham chiếu SHA đầy đủ ở trên. `connector` là actor `chatgpt-codex-connector[bot]`, app `chatgpt-codex-connector` ID 1144995. `claude` là app ID 1236702, có thể là app đăng thay actor `ducthangho`.

| PR | Loại | Endpoint / ID | Giờ UTC | SHA trên hiện vật | Actor/app và điều chứng minh được |
|---|---|---|---|---|---|
| #1458 | Trigger ready | `issues/1458/timeline`, `events` (`05,06`), 36767323371 | 12:22:25 | unknown, event thiếu SHA | ducthangho; yêu cầu tự động có thể phát sinh. Liên kết từng lượt unknown. |
| #1458 | Trigger yêu cầu | `issues/1458/comments` (`04`), [7039427987](https://github.com/ducthangho/tra-luat/pull/1458#issuecomment-7039427987) | 12:22:28 | prefix `1ee89b0` trong body, khớp H1 | ducthangho qua claude, `@codex review`. Liên kết từng lượt unknown. |
| #1458 | Projection summary | `04`, [7039430583](https://github.com/ducthangho/tra-luat/pull/1458#issuecomment-7039430583) | tạo 12:22:35, cập nhật 12:23:31, hoàn tất hiển thị 12:23:31.137212 | H1 | connector báo code review completed, không findings; hiển thị Manual request, không trỏ ID comment. Summary là bản chiếu trạng thái app. Tiếp nhận và bắt đầu đều unknown. Xem receipt và kết luận riêng ở dòng kế tiếp. |
| #1458 | Provider receipt công khai và kết luận | `04`, [7039449824](https://github.com/ducthangho/tra-luat/pull/1458#issuecomment-7039449824) | 12:23:29 | prefix `1ee89b04e2`, khớp H1 | connector, marker receipt v1 và kết luận không thấy vấn đề lớn. Chứng minh app công bố kết quả, có bằng chứng thực thi ở mức hoàn tất review; ID inference, tiếp nhận/bắt đầu và ghép với summary unknown. |
| #1458 | Verdict hồi tố và lời khai offline | `04`, [7048011072](https://github.com/ducthangho/tra-luat/pull/1458#issuecomment-7048011072) | 18:55:56 | H1 | ducthangho qua claude. `changes_requested`; khai launcher `1c622884`, rc 0, Codex `gpt-6.2-sol` xhigh và 3/3. Thiếu receipt launcher/runtime gốc. |
| #1464 | Trigger ready | `issues/1464/timeline`, `events` (`12,13`), 36790991118 | 16:42:22 | unknown, event thiếu SHA | ducthangho. Liên kết từng lượt unknown. |
| #1464 | Projection có trạng thái app | `issues/1464/comments` (`11`), [7045118143](https://github.com/ducthangho/tra-luat/pull/1464#issuecomment-7045118143) | tạo 16:42:35, cập nhật 16:43:17, hoàn tất hiển thị 16:43:16.209020 | H2 | connector báo code review completed, không findings; hiển thị Draft marked ready, không trỏ ID event. Chứng minh app báo hoàn tất; tiếp nhận/bắt đầu, ID inference và receipt rời unknown. |
| #1464 | Verdict hồi tố và lời khai offline | `11`, [7048011557](https://github.com/ducthangho/tra-luat/pull/1464#issuecomment-7048011557) | 18:55:57 | H2 | ducthangho qua claude. `changes_requested`; khai launcher `466640df`, rc 0, Codex `gpt-6.2-sol` xhigh và 2/2. Thiếu receipt launcher/runtime gốc. |

- `pulls/{pr}/reviews` và `pulls/{pr}/comments` (`02,03,09,10`) đều trả mảng rỗng. `commits/{head}/statuses` (`23,26`) cũng vậy. `check-runs` (`21,24`) mỗi head có 29 bản ghi, toàn `github-actions` ID 15368. `check-suites` (`22,25`) mỗi head có 7 bản ghi, chỉ Actions và claude; suite claude 121063038297 (H1 11:19:49Z) và 121196620015 (H2 16:42:07Z) đều queued, conclusion null. Chúng không neo lần gọi connector. #1464 không thấy yêu cầu thủ công hay receipt rời trong `11,12,13`.
- Cận dưới ở mức **review connector có kết quả** là 1 mỗi PR. Không có mỏ neo chung để gán summary và receipt #1458 vào cùng một ID lượt hoặc đếm chúng là hai lượt. Cột loại trigger chỉ mô tả loại app hiển thị. Cả ba trigger trong bảng chưa gán được lượt tính chi cụ thể.
- Offline là rổ riêng. Mỗi PR có một lượt offline **được khai** bằng ID launcher riêng sau merge. Số lượt offline xác minh từ receipt runtime và giờ chạy thật đều unknown. Không cộng các verdict vào tổng đã chi dựa trên tỷ lệ khai ở đầu comment.

## Trần, cấp thêm và bút toán

| Phạm vi | Trần và số đã khai | Grant và neo phạm vi | Reservation / used nội bộ / chi thực |
|---|---|---|---|
| #1458, #1457 r1, H1 | [#1471 đối soát](https://github.com/ducthangho/tra-luat/issues/1471#issuecomment-7243973375) ghi trước E2 khai 2/2. Verdict sau merge khai 3/3 gồm +1 E2. Authority độc lập cho trần gốc #1458 trước E2 là unknown. | +1 lời gọi Codex cho #1458 là quy thuộc thứ cấp từ comment đối soát [#1471, 7243973375](https://github.com/ducthangho/tra-luat/issues/1471#issuecomment-7243973375) trong `16.json`, actor `ducthangho` qua app `1144995` (`chatgpt-codex-connector`), 2026-11-28T18:40:45Z. Comment đối soát diễn giải lại [chỉ thị E2 ghi hộ #1457, 7047848860](https://github.com/ducthangho/tra-luat/issues/1457#issuecomment-7047848860), nội dung gốc chưa đọc. SHA được đối soát theo prefix `1ee89b04…` (khớp H1), cửa sổ bổ sung cho PR lịch sử. Class hồ sơ `sensitive` theo `ops/specs/px-gemini-500-r1.md` tại baseline (blob `ffcb5313fa015fbf0a1d23018d2d81d7222a97ce`, dòng 3). Grantor gốc, actor/app của chỉ thị gốc, class của grant gốc, giờ grant, hạn, generation và ràng buộc provider/lane gốc đều unknown. Lời khai verdict gắn E2 với đợt hồi tố offline, chưa có biên nhận nối E2 với lần gọi. | ID reservation, state used tại thời điểm lịch sử, chi gắn grant và số dư đều unknown. Có kết quả connector trên H1. |
| #1464, #1457 r2, H2 | Verdict sau merge khai 2/2. Trần có authority độc lập và used nội bộ unknown. | Không tìm thấy grant bổ sung đúng #1464/H2 trong tập nguồn. Class hồ sơ `sensitive` theo `ops/specs/px-gemini-500-r2.md` tại baseline (blob `d4ea693be0ae0552b50bb693179c5bf98579c19f`, dòng 3). Class của grant, grantor, hạn, generation và phạm vi grant unknown. E2 #1458 chỉ phạm vi #1458. | Reservation, state used, tổng chi và số dư unknown. Có kết quả connector trên H2. |
| Errata #1457 r5, cửa sổ riêng | +2 Codex là quy thuộc thứ cấp trong đặc tả r5 tại baseline. Spec dẫn đến [ghi hộ #1457](https://github.com/ducthangho/tra-luat/issues/1457#issuecomment-7053593796), nội dung gốc chưa đọc, grantor gốc và actor/app của comment `7053593796` đều unknown. | `ops/specs/px-gemini-500-r5.md` blob `6fe0a41b8935e9bfdb647f68b33b462d5d822f13`, dòng 1–5, 15–18 ghi chủ kho cấp thêm, Review Class `sensitive` của errata, 1 offline trước push và 1 connector khi draft. Class của grant gốc unknown. SHA ứng viên được cấp, PR, timestamp, hạn và generation của grant gốc unknown. Mốc hết hạn r4 trong spec là điều kiện cấp lease r5. | +2 là allowance ở cửa sổ errata. Nguồn này không chứng minh reservation, used hay chi của #1458/#1464. |

Hai lease operator `ops/leases/px-gemini-500-r1-g1-operator.yaml` (blob `872ba183b8b09fba5842a4335acfbbc244b8ddae`) và `ops/leases/px-gemini-500-r2-g1-operator.yaml` (blob `ed7999b71b9e4b73fd30f0d35094eca0121871ec`), dòng 9–12 và 35, khai `review_calls_limit: 0` cho lease operator và mô tả route connector. Trường đó khác trần Codex review của PR và không xác lập số chi. `packet_loop.py:65–75,678–697` có trần Codex mặc định 2 và chuyển state v1 sang bộ đếm cận dưới; giá trị mặc định không chứng minh cấu hình hay lịch sử của hai PR. Tỷ lệ 3/3, 2/2 là lời khai, không dùng để hoàn quota hoặc suy unknown thành 0.

## Trace mã tại baseline

`.claude/dev/packet_loop.py` blob `80e6f3e8d4520bec325df89e48acb8f94ceb9fdc`. Các kết luận sau là suy dẫn tĩnh.

| Vị trí | Hành vi và giới hạn |
|---|---|
| `cmd_transition` 1299–1337, `cmd_record_codex_call` 1343–1359, `_la_codex` 713–714, regex dòng 75 | Chỉ reviewer Codex họ OpenAI (state cũ mặc định họ OpenAI), state reviewing. SHA phải bằng `reviewing_head_sha` đã chốt dạng 40 hex. `run_id` dài 1–128, mở đầu chữ/số, sau đó chỉ chữ/số hoặc `._:-`; phải mới trong `codex_calls` của state. Sai SHA trả RC_TRACE 5, ID cũ/sai dạng RC_ARG 2 khi các điều kiện trước đã qua. |
| `cmd_record_codex_call`, `_vao_rescue` 717–722, `_save` 725–741 | Kiểm trần trước. Nếu còn chỗ, tăng `codex_review_calls_used`, append `{run_id, head, da_dung: false}`, lưu rồi báo. Nếu hết, ghi rescue và chặn lượt mới. Lệnh không dispatch provider. `da_dung: false` là reservation chưa neo verdict. |
| `cmd_record_review` 1184–1296 | Kiểm exact SHA đang review, tìm reservation theo `--codex-call`, so head và từ chối ID đã dùng. Sau validation đánh `da_dung: true`, tăng `review_rounds_used`, lưu verdict; không tăng lại `codex_review_calls_used`. `da_dung: true` chứng minh consume trong state, không tự xác minh provider đã thực thi. |
| `_save` 725–741, `_1174_pair` 5259–5270, scoped transaction 5680–5731, `_1174_postimage` 5786–5813, `_1174_review` 5875–5906 | Scoped lane đề xuất state rồi kiểm revision, allowance, postimage và state/witness trước ghi; đọc lại sau khi ghi state rồi witness mới báo `reserved_for_dispatch`. Advisory consume kiểm receipt ràng closed fields và reservation chưa dùng đúng SHA. Crash giữa hai lần ghi có thể làm cặp state/witness lệch và chặn retry. Không áp ngược lane này vào hai PR lịch sử. |
| Retry sau crash, suy từ các vị trí trên | Nếu reservation đã lưu nguyên vẹn nhưng chết trước dispatch, used vẫn tăng, provider unknown. Gọi lại `record-codex-call` với ID cũ trên cùng head bị từ chối; có verdict hợp lệ thì consume reservation cũ đúng một lần. ID mới còn trần có thể tăng used thêm ngay cả trên cùng SHA; cơ chế không biết đó là retry cùng tác vụ ngoài state. Nếu crash trước lưu và state cũ nguyên vẹn, ID còn mới. Legacy dùng `write_bytes`, crash giữa ghi có thể để state hỏng; không suy rollback hay tự hoàn quota. |

## Đối chứng

| Ca / phương pháp | Kỳ vọng | Kết quả từ nguồn hoặc mã |
|---|---|---|
| Đối chiếu summary và receipt / lịch sử #1458, `04.json` | Đếm theo mỏ neo lượt | Summary và receipt cùng app, head/prefix và kết luận, thiếu khóa nối. Giữ cả hai hiện vật, chỉ xác nhận cận dưới một kết quả. |
| Trigger thiếu receipt nối / lịch sử `04–06,11–13` | Mỗi trigger có ID gắn biên nhận trước khi gán lượt | Hai trigger sát nhau ở #1458, một ready ở #1464. Nhãn trigger trên summary thiếu ID. Gán lượt cho từng trigger unknown. |
| SHA mismatch / suy dẫn tĩnh | Chặn reserve head khác và chặn consume ID đặt trước cho head cũ dù state đã chuyển sang head mới | `cmd_record_codex_call:1349–1350`, `cmd_record_review:1214–1235` có cả so SHA đang review và so SHA trên reservation. Không chạy ca runtime. |
| Grant sai phạm vi / suy dẫn tĩnh và lịch sử | E2 #1458 không cấp cho H2, và URL hợp cú pháp không đủ xác minh ngân sách | Lịch sử: [đối soát #1471, comment 7243973375](https://github.com/ducthangho/tra-luat/issues/1471#issuecomment-7243973375) (`16.json`) chỉ neo E2 vào #1458 và prefix `1ee89b04…` khớp H1 (`01,07`). Authority cấp cho #1464/H2 vẫn unknown (`08,14` xác định H2). Suy dẫn tĩnh: `cmd_nang_tran:1362–1373` legacy kiểm allowlist tên, trần tăng và regex URL, không lấy nội dung comment, không đối chiếu PR/SHA/window/class/lane/grantor thật/hạn/generation. Scoped postimage 5804–5806 áp ceiling admission, không làm URL legacy thành chứng cứ. **Nợ #1471** về đối chiếu scope và nối grant, reservation, receipt. |
| Tách errata / baseline blob và lịch sử | Không đưa grant r5 vào ngân sách r1/r2 | Spec r5 ràng hai lượt vào offline và draft của errata. Hai verdict hồi tố tại H1/H2 không có mỏ neo thực thi vào grant r5. |

Không chạy test tổng hợp state hay phát trigger. Bằng chứng dương giới hạn ở nội dung Git/REST quan sát được và suy dẫn mã ghi rõ bên trên. Correlation ID, launcher receipt gốc, sổ reservation lịch sử, telemetry nhà cung cấp và authority chi tiết ngoài tập nguồn vẫn unknown.
