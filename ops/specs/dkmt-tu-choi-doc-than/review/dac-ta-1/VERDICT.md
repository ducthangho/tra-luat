# Review đặc tả `dkmt-tu-choi-doc-than` r1 — lượt 1

**Đề nghị sửa đặc tả trước khi duyệt băm.** Có 8 finding thuộc 8 lớp, gồm 1 P1, 6 P2 và 1 P3.

Phát hiện quan trọng nhất là một triển khai đọc sai thân yêu cầu vẫn vượt qua cả A1, A2 và toàn bộ 14 đột biến của A3. Tôi đã tái hiện độc lập trên Linux.

Đã ghi [ket-qua.json](./../rv/runs/9c3b36d6/ket-qua.json) đúng đường dẫn được giao. Trình kiểm tra trả về `HỢP LỆ`, rc=0.

## 1. Đối tượng và phạm vi review

| Thuộc tính | Kết quả |
|---|---|
| Issue | #2249 |
| Revision | 1, chưa cấp lease hoặc generation thi công |
| Reviewed SHA | `ddb369561b2c2d6d9999721049ab6f50038c6e5e` |
| Tree | `65e9c2eea94a250687278e5bb5434be6d88dca9e` |
| Nền | `260a1affbd1b7ebf631ed6cd26ee55b7b07c5e74` |
| SHA-256 đặc tả | `9654d4430f39a400a48900c7aafc3817e6b7fdab2dd23a661e14291a296463d4` |
| SHA-256 bản thử | `a0e1f51ba64b04283163b018b13c470292cdb80ffaaeef946dc6b165e377d769` |
| Review Class | `sensitive`, xác nhận bằng classifier của kho |
| Reviewer | `openai_codex / codex_cli / machine`, họ `openai` |
| Run | `9c3b36d6113f4b97801bb90d6809d0c7` |

Hai băm khớp cả blob Git lẫn tệp checkout. Nguồn Rust trong bộ đo khớp kết quả áp bản thử lên nền. HEAD, tree, index, diff, untracked và ignored không có thay đổi quan sát được giữa hai mốc kiểm tra.

## 2. Bảng finding

Quy ước **S** là `ops/specs/dkmt-tu-choi-doc-than-r1.md`, **H** là `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`.

| ID | Mức | class_slug | Vị trí | Sai gì và bằng chứng tự đo |
|---|---|---|---|---|
| F01 | **P1** | `kiem-so-byte-doc-bo` | S:45–48, 53–61, 78–80 | A1–A3 chưa chứng minh đọc đủ số byte. Đột biến chỉ đọc một lần vẫn xanh, nhưng phép thử gửi 1/9 byte nhận ngay EOF. Đột biến đọc thẳng socket vẫn xanh cả hai ca và giết đủ 14 đột biến A3, trong khi phép thử riêng thấy còn nguyên 9 byte trong `BufReader` sau 1,020 giây. |
| F02 | P2 | `quy-tac-do-dai-chong-lan` | S:47, 55–61 | Hai dòng quy tắc cùng áp dụng khi có cả `Transfer-Encoding` và `Content-Length` dạng số. Với độ dài 0 kèm chunked, bản thử đóng sau 1.024 ms theo nghĩa **1.024 mili giây tính theo cách viết số Việt Nam**, tức khoảng 1,024 giây. Đột biến ưu tiên độ dài số vẫn xanh A1 và A2. |
| F03 | P2 | `kiem-han-doc-bo` | S:46–48, 61, 78–80 | Hạn thực tế tăng lên 1.500 ms vẫn xanh. Bỏ dừng khi EOF, chờ thêm 600 ms riêng C5 và đợi khi `Content-Length: 0` cũng đều xanh. A2 chỉ đo C3 và cho phép khoảng thời gian rộng hơn M2. |
| F04 | P2 | `kiem-nguyen-ven-phan-hoi` | S:45, 78–80 | M1 đòi giữ nguyên header và thân. A1 chỉ đòi đúng mã và `executed: false`. Đổi thông báo 404 từ `Not found` thành `Missing`, hoặc đổi `Connection: close` thành `keep-alive` riêng C5, cả hai ca vẫn xanh. |
| F05 | P2 | `tinh-thoi-gian-giu-ket-noi` | S:63–66, H:460–465, 687–697, 765–782 | Lập luận rằng 1 giây không làm tăng thời gian giữ chỗ là sai. Hai khoảng chờ nối tiếp nhau. Khi hoàn tất header sau 200 ms và chưa gửi thân, nền trả lời và đóng ở 200,33 ms. Bản thử trả lời ở 200,33 ms nhưng đóng ở 1.219,82 ms. |
| F06 | P2 | `loi-khai-vuot-phep-do` | S:20, 32–39, 84–94, 104–106 | `do_rst.py:10–19` gắn nhãn RST cho mọi `SO_ERROR` khác 0. Kết quả thực tế là `Broken pipe`, chưa đo trực tiếp cờ TCP RST. Bảng 40/40 thiếu thời điểm ngay cạnh phép đo. Hai ca `hostd:` được thử lại cũng chưa đủ để kết luận về toàn bộ nhóm. |
| F07 | P2 | `thoi-diem-va-nen-nghiem-thu` | S:72–93 | A1–A5 thiếu khai báo đầy đủ thời điểm chạy và nghĩa vụ chạy nền theo `soan-spec` §2 L6 và ADR-0072. A4 đã chỉ rõ CI PR, nhưng chưa phân định trọn vẹn các cổng tại máy, trước review, sau approve và xử lý ca đỏ. |
| F08 | P3 | `ma-e-cho-quyen-chu-kho` | S:11, 14, 114, 116–119 | Quyền duyệt băm của chủ kho là đúng vì packet ngoài Mission. Câu chờ duyệt băm và chốt cấp lease thiếu mã E2 theo L7. Câu cài máy thật đã có E4. |

## 3. Bảng lớp và cách vá

Nguồn của cả tám lớp là lượt `dac_ta-1`, đúng reviewed SHA ở mục 1. Tất cả đang mở.

| class_slug | Finding | Cao nhất | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|
| `kiem-so-byte-doc-bo` | F01 | P1 | Bổ sung tình huống thân chia nhiều đợt, thân đã nằm trong bộ đệm, biên trần byte và độ dài không xác định vào hai ca. Buộc các đột biến đọc một lần, bỏ qua bộ đệm, thiếu một byte và bỏ trần ở nhánh không rõ độ dài phải đỏ. Tránh phụ thuộc vào việc hệ điều hành tình cờ gộp các gói. |
| `quy-tac-do-dai-chong-lan` | F02 | P2 | Viết bảng thành các trường hợp loại trừ nhau, nêu rõ thứ tự ưu tiên và đơn vị byte được tính. Kiểm riêng tổ hợp hai header. Giữ nguyên cách xử lý yêu cầu hợp lệ hiện hành. |
| `kiem-han-doc-bo` | F03 | P2 | Kiểm giá trị hạn độc lập với biến sản phẩm, đo hành vi im lặng, nhỏ giọt, EOF và đủ thân. Dùng mốc thời gian xác định, có dung sai lập lịch. Đột biến 1.500 ms và chờ thừa phải đỏ mà bản đúng vẫn xanh khi máy bận. |
| `kiem-nguyen-ven-phan-hoi` | F04 | P2 | So sánh đầy đủ phản hồi mong đợi theo từng C1–C5, gồm JSON, header bắt buộc và độ dài payload. Tách giá trị động để tránh đỏ oan do hostname hoặc proof. |
| `tinh-thoi-gian-giu-ket-noi` | F05 | P2 | Sửa lập luận về tổng thời gian chiếm `Slot`, ghi rõ mức tăng chủ ý, giới hạn và quan hệ với shutdown. Kiểm thời điểm trả lời riêng với thời điểm đóng. Tránh thay đổi đường xử lý yêu cầu hợp lệ. |
| `loi-khai-vuot-phep-do` | F06 | P2 | Ghi chính xác đại lượng socket quan sát được, thời điểm và phạm vi mẫu. Tách suy luận về RST và Windows khỏi kết quả thực đo. Nêu tên các ca đỏ đã thử và giới hạn tái lập. |
| `thoi-diem-va-nen-nghiem-thu` | F07 | P2 | Thêm cột thời điểm và yêu cầu nền cho từng A1–A5, dẫn ADR-0072 Q1–Q3, giữ nghĩa vụ Windows M3 riêng. Tránh biến CI hậu push thành điều kiện phải có trước push. |
| `ma-e-cho-quyen-chu-kho` | F08 | P3 | Gắn E2 vào các quyết định cần quyền chủ kho và kiểm lại toàn bộ câu hỏi trong đặc tả. Giữ nguyên luật dừng ADR-0069, không sinh thêm checkpoint. |

Lượt đầu nên `doi_chieu=[]`. Chưa có tỷ lệ hội tụ hay lớp lặp để xét.

## 4. Bằng chứng thực nghiệm

### Các phép đo đã chạy

Môi trường Linux, Rust 1.83.0, 4 nhân, loopback, khoảng 04:17–04:20 UTC ngày 01-01-2027.

| Phép đo | rc | Kết quả |
|---|---:|---|
| `sha256sum` và kiểm blob Git | 0 | Khớp cả hai băm |
| `git apply --numstat` | 0 | +118/−6 ở đúng một tệp Rust |
| `cargo +1.83.0 test --locked --offline --config profile.dev.debug=false refusal` | 0 | 2/2 đạt trước và sau đột biến |
| Chạy binary test 80 lượt, 8 tiến trình song song | 0 | 80/80 đạt |
| `python3 dot_bien.py` | 0 | 14/14 đột biến bị bắt, từng Cargo con rc=101 |
| `python3 extra.py` | 0 | Xác nhận 14 ca có `panicked`, đồng thời phát hiện 11 đột biến bổ sung vẫn xanh |
| `python3 checkA3.py` | 0 | Bản đọc bỏ qua bộ đệm vẫn vượt bộ kiểm A3 |
| `python3 probe.py` | 0 | Đối chứng đúng 2/2. Hai triển khai sai đều bị phép đo tương ứng bắt, rc=101 |
| `python3 do_rst.py hostd-nen` và `hostd-ban-thu` | 0 | Tái lập bảng số lỗi socket |
| `python3 elapsed.py` | 0 | Đo riêng thời điểm phản hồi và đóng |
| `packet_loop._spec_merge` với dữ liệu định danh thử | 0 | H1 và revision hợp lệ |
| `python3 .claude/dev/packet_loop.py kiem-verdict …/ket-qua.json` | 0 | `HỢP LỆ` |

### Đối chứng C3

| Độ trễ gửi thân | Nền có `SO_ERROR` | Bản thử có `SO_ERROR` |
|---|---:|---:|
| Gửi liền | 0/40 | 0/40 |
| 5 ms | 40/40 | 0/40 |
| 50 ms | 40/40 | 0/40 |

Cả hai binary nhận đúng 401 ở 200/200 yêu cầu `http.client` sai khóa. Các mẫu đúng khóa trong phép đo đều nhận 200.

### Đột biến bổ sung

Cả 11 đột biến sau đều vượt hai ca Rust với rc=0.

| Nhóm | Đột biến sống |
|---|---|
| Số byte | `one_read`, `bypass_buffer`, `limit_minus_one`, `limit_unknown` |
| Quy tắc độ dài | `cl_zero`, `te_and_cl` |
| Thời gian và EOF | `deadline_1500`, `wait_c5`, `no_eof_stop` |
| Phản hồi | `different_body`, `different_header` |

Script và log tái hiện được giữ trong `/dev/shm/dk/rv/runs/9c3b36d6/`, ngoài checkout.

## 5. Những phần đã kiểm đúng

- **Phạm vi C1–C5 đầy đủ** đối với các nhánh trả lời sớm chưa có thao tác đọc bỏ thân. Các vị trí nền tương ứng là H:553, 557, 562, 575 và 610.
- Ba đường đã gọi `drain_briefly` tại H:587, 596 và 670 có cơ sở để tách khỏi thay đổi này. Hàm hiện tại có hạn thời gian 400 ms, chưa có trần byte tổng cộng. Không nên suy M2 mới bao phủ ba đường ấy.
- Các lỗi sau khi đọc thân, `GET /health` hợp lệ và trường hợp đóng kết nối không trả lời không làm phát sinh thêm nhánh C6.
- `write_set` năm tệp phù hợp với `build-release.sh`. Băm nguồn nền khớp `bin/SHA256SUMS`. Hai router thực sự phụ thuộc mã bản dựng của toàn bộ nguồn Rust.
- Ba dòng khai trần đúng dạng. Hai OID ADR-0053 và ADR-0055 đều đạt kiểm tra hiện diện ở commit land, vắng ở cha đầu tiên và có trên first-parent `origin/master` cục bộ.
- H1, `packet_id`, revision, `hinh_dang_ke_thua` và việc không tự đóng băng đặc tả phù hợp.
- `pham_vi_e` không chạm E4/E5 trong phạm vi thi công đã mô tả là hợp lý.
- Quét 319 bản ghi lease trên 18 ref cục bộ không thấy lease còn hạn giao năm đường dẫn tại 04:00Z và lúc đo lại. Chưa xác minh độ tươi của cache với máy chủ.

## 6. Ghi chú riêng về bản thử và phần chưa đo

**Lỗi riêng của bản thử, không tính thêm finding đặc tả**

- `ban-thu-r1.patch:146` dùng mọi lỗi đọc để kết luận kết nối còn mở. Nên phân biệt timeout với lỗi kết nối.
- Dòng 171–177 đo thời gian từ phía client và dùng lỗi ghi để suy thời điểm đóng. Tôi giữ nguyên sản phẩm, mô phỏng client bị hoãn 200 ms trước khi bắt đầu đo im lặng. A2 đỏ với 806,87 ms, rc=101. Đây là phản chứng về độ bền phép đo khi lập lịch bị trễ.
- `git diff --check <nền> HEAD` trả rc=2 do năm dòng context rỗng có dấu cách trong tệp patch, tại dòng 13, 17, 50, 69 và 96. Riêng đặc tả Markdown và diff working tree trả rc=0.

**Trạng thái gate**

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Xác minh băm, định danh, classifier, hai ca Rust, 80 lượt lặp, 14 đột biến gốc, validator verdict |
| `failed` | Các phản chứng F01–F04 cho thấy tiêu chí chưa đủ. `git diff --check` trên toàn diff nhánh đặc tả cũng đỏ |
| `skipped` | Không có ca bị bỏ qua trong hai ca Rust được chọn |
| `not_run` | Windows native, CI PR, Docker, dựng lại `bin/`, toàn bộ hai crate, trọn `test_dkmt.py`, selftest, launcher_test, Ruff |

Chưa xác minh trực tiếp hai run GitHub, PR #2212/#2214, ref máy chủ hiện hành, nguyên nhân chính xác của `WinError 10053` hay mức chậm dưới tải đồng thời. Model và effort phục vụ từng request là `KHONG_DO_DUOC`. Sandbox thực tế là `workspace-write`, giới hạn chỉ đọc checkout được tuân thủ trong phiên.

## 7. Chốt Windows theo ADR-0060 M3

**Diff đặc tả đang review**

1. Không thuộc làn lưu trữ M8.
2. Không chạm đường dẫn kích hoạt `required`, không có khai báo `windows: required`.
3. Cả hai tệp đều nằm dưới `ops/specs/**`, gồm `.md` và `.patch`.

Chốt **`not_required` tại bước 3** cho chính SHA đặc tả này.

**Diff thi công dự kiến**

1. Không thuộc M8.
2. Năm đường dẫn dự kiến chưa kích hoạt tự động bước 2.
3. Có Rust và binary nên không thuộc diện miễn bước 3.
4. Chốt **`required`** vì thay đổi hành vi đóng TCP trên lỗi phát sinh ở Windows, đồng thời M4 đòi tính tương thích của hai ca mới trên Windows.

Reviewer mã cần xác nhận lại trên diff thật. Windows local theo M3 và Windows CI của A4 là hai nghĩa vụ riêng.

## 8. Bản ghi verdict

- Tệp `/dev/shm/dk/rv/runs/9c3b36d6/ket-qua.json`
- SHA-256 `f0821110ccac3b5a309be3b3c87b87fa64bde27d042038543961539ecb0a52a1`
- Thời điểm `2027-01-01T04:20:24Z`

```text
kiem-verdict HỢP LỆ: dkmt-tu-choi-doc-than dac_ta-1 ket_luan=changes_requested
```

Không sửa kho, không push, không cấp lease và không thi công.

KET_LUAN: changes_requested
