# Review đặc tả `dkmt-tu-choi-doc-than` r1 — lượt 2

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là verdict tại commit `ddb369561b2c2d6d9999721049ab6f50038c6e5e`. Đã chạy lại đủ 11 đột biến từng sống sót, xác nhận từng đột biến trùng nội dung với trường hợp tương ứng trong bộ đo mới.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `kiem-so-byte-doc-bo` | **VÁ HỜ** | Bốn đột biến cũ đều bị bắt. Tuy nhiên, giới hạn sai ở 64 KiB vẫn vượt A1, A2 và đủ 27 đột biến A3. |
| F02 | `quy-tac-do-dai-chong-lan` | **ĐÃ VÁ THẬT** | Bảng đã quy định thứ tự ưu tiên. `te_and_cl` làm A1 panic. Chunked kèm độ dài 0 đóng sau 1.023,69 ms, riêng độ dài 0 đóng sau 0,09 ms. |
| F03 | `kiem-han-doc-bo` | **VÁ HỜ** | `cl_zero`, `deadline_1500`, `wait_c5`, `no_eof_stop` đều bị bắt. Hạn 1.200 ms và hai biến thể chờ sai khác vẫn xanh. |
| F04 | `kiem-nguyen-ven-phan-hoi` | **VÁ HỜ** | Đổi thông báo và `Connection` đều bị bắt. Bỏ hai header quảng bá gzip riêng C5 vẫn xanh 2/2. |
| F05 | `tinh-thoi-gian-giu-ket-noi` | **VÁ HỜ** | Đã ghi nhận phần tăng thêm một giây. Tổng thời gian tối đa vẫn tính thiếu. Đo được 12.607,80 ms. |
| F06 | `loi-khai-vuot-phep-do` | **VÁ HỜ** | Đã sửa đúng đại lượng `SO_ERROR` và giới hạn suy luận Windows. Vẫn thiếu thời điểm ngay cạnh một số phép đếm theo L5. |
| F07 | `thoi-diem-va-nen-nghiem-thu` | **ĐÃ VÁ THẬT** | Đã phân định thời điểm A1–A5, dẫn Q3 cho ca đỏ và tách nghĩa vụ M3 khỏi CI. Phát hiện mới về binary A4 được ghi riêng tại F09. |
| F08 | `ma-e-cho-quyen-chu-kho` | **ĐÃ VÁ THẬT** | Đã đối chiếu E2 ở dòng 12, 15 và E4 ở dòng 155. Không có điểm hỏi tự đặt. |

**Tỷ lệ đóng lớp cũ là 3/8 = 37,5%.** Có một lớp mới F09. Đây là chuyển tiếp đầu tiên, chưa đủ hai chuyển tiếp liên tiếp dưới 50%.

## 2. Kết luận và đối tượng review

**Đề nghị sửa đặc tả trước khi duyệt băm.** Còn 6 finding thuộc 6 lớp, gồm 1 P1, 4 P2 và 1 P3.

| Thuộc tính | Kết quả |
|---|---|
| Issue | #2249 |
| Revision | 1, chưa đóng băng, chưa cấp lease hoặc generation thi công |
| Reviewed SHA | `580a9a87a387ec75f21c1273a9b0c60fecc35668` |
| Tree | `680ff930647f5fe2ceb7ac730760ceaff041e1a5` |
| Nền | `260a1affbd1b7ebf631ed6cd26ee55b7b07c5e74` |
| SHA-256 đặc tả | `c9b350e0a0ca601b0cfdf272e1e62b02daa20e8c7092099d27643bcb8f08c66f` |
| SHA-256 bản thử | `c95fc920e62327df11a668a04aed2f21519751d4c2fa5df290f2b7a2e5742a28` |
| Review Class | `sensitive`, xác nhận bằng classifier của kho |
| Reviewer | `openai_codex / codex_cli / machine`, họ `openai` |
| Run | `10ddfc76c03448b7a315266d12e20857` |

Hai băm khớp cả blob Git và checkout. Nguồn Rust trong bộ đo khớp kết quả áp bản thử lên nền bằng `git apply --unidiff-zero`.

## 3. Bảng finding

Quy ước đường dẫn dùng trong bảng

- **S** — `ops/specs/dkmt-tu-choi-doc-than-r1.md`
- **H** — `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
- **T** — `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`

| ID | Mức | class_slug | Vị trí | Sai gì và phép đo tái hiện |
|---|---|---|---|---|
| F01 | **P1** | `kiem-so-byte-doc-bo` | S:58–68, 78–99, 111–124 | Mọi ca dùng `max=100`. Thêm `left = left.min(64 * 1024)` vẫn xanh A1/A2 và bắt đủ 27/27 đột biến A3. Với `max=16 MiB`, khai 65.537 byte và gửi 65.536 byte, bản sai trả EOF ở cả năm chỗ. Bản đối chứng còn mở đúng yêu cầu. |
| F03 | P2 | `kiem-han-doc-bo` | S:68, 81–85, 101–107 | Hạn thực 1.200 ms, hạn riêng 400 ms khi độ dài hỏng, hoặc chờ thừa 250 ms khi không khai độ dài đều xanh 2/2. Ngược lại, chỉ hoãn client 420 ms trước `connect` làm A2 đỏ dù thời gian sau phản hồi khoảng 1,02 giây. |
| F04 | P2 | `kiem-nguyen-ven-phan-hoi` | S:50, 78–81, 124; H:125–130, 542–549 | Tắt `advertise_gzip` riêng C5 vẫn xanh 2/2. Bật `compression` trong phép đối chứng và kiểm hai header `Accept-Encoding`, `Vary` làm đúng đột biến ấy đỏ, rc=101. |
| F05 | P2 | `tinh-thoi-gian-giu-ket-noi` | S:70; H:460–465, 687–697 | `read_head` chờ dữ liệu đầu tiên rồi mới tạo deadline 10 giây khác. Thử chờ 5,8 giây trước dòng đầu và 5,8 giây trước phần header còn lại. Bản thử trả 401 ở 11.601,06 ms, đóng ở 12.607,80 ms. Mệnh đề tổng tối đa khoảng 11 giây sai. |
| F06 | P3 | `loi-khai-vuot-phep-do` | S:134, 145 | Đo lại đúng +182/−6. Dòng 145 thiếu thời điểm cạnh phép đếm, dòng 134 cũng thiếu mốc đo các ca đỏ. L5 đòi ghi ngay cạnh con số. |
| F09 | P2 | `dung-dung-ban-hostd-cho-a4` | S:114; T:7, 1914–1915; `.github/workflows/dkmt-bin.yml:48–51` | A4 tại máy thiếu bước dựng `dkmt-hostd` Linux. Trên target sạch, `cargo test` đạt nhưng không sinh `debug/dkmt-hostd`. Khi có binary nền, chạy test nguồn mới vẫn giữ nguyên băm binary nền. Chỉ `cargo build` mới đổi băm. A4 có thể đo nhầm bản hoặc đỏ do thiếu file. |

### Bằng chứng bổ sung cho F01

Ba đột biến khác cũng vượt hai ca hiện tại.

| Đột biến | A1/A2 | Phép đối chứng bổ sung |
|---|---|---|
| Chỉ xử lý `Transfer-Encoding` khi chứa `chunked` | Xanh | `Transfer-Encoding: gzip` làm ca bổ sung đỏ |
| Bỏ trần khi đồng thời có hai header độ dài | Xanh | Chunked kèm độ dài 9, gửi 99 rồi 1 byte, ca bổ sung đỏ |
| Dừng ở 16 byte khi có cả hai header | Xanh | Hai dòng hiện hành ở S:98–99 đều kết thúc bằng EOF phía gửi trước khi kiểm được trần 100 byte |

Điểm quan trọng nhất là **một triển khai sai có thể vượt toàn bộ bộ nghiệm thu đột biến bắt buộc**. Đã kiểm trực tiếp bằng `combo.py`, gồm đối chứng xanh trước và sau, 27 Cargo con rc=101 và `panicked` đúng ca tương ứng.

## 4. Bảng lớp và cách vá

Các lớp F01–F08 giữ slug từ lượt 1. F09 xuất hiện lần đầu tại SHA đang review.

| class_slug | ID | Trạng thái | Cao nhất | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `kiem-so-byte-doc-bo` | F01 | Mở | P1 | Thêm ma trận vượt kích thước bộ đệm, thay đổi `max`, kiểm đủ trần khi hai header cùng có mặt và kiểm `Transfer-Encoding` khác chunked. Buộc các đột biến mới đổi màu. |
| `quy-tac-do-dai-chong-lan` | — | Đóng | — | Giữ thứ tự ưu tiên và cách tính byte hiện tại. Đột biến ưu tiên sai đã đỏ. |
| `kiem-han-doc-bo` | F03 | Mở | P2 | Tách thời gian thiết lập kết nối khỏi hạn đọc bỏ. Kiểm deadline có hiệu lực bằng phép đo xác định kết hợp loopback, bao phủ độ dài hỏng và khoảng chờ thừa. |
| `kiem-nguyen-ven-phan-hoi` | F04 | Mở | P2 | Kiểm thêm cấu hình phản hồi có header động hoặc tùy chọn, dùng giá trị mong đợi độc lập. Bắt đột biến bỏ quảng bá gzip riêng C5. |
| `tinh-thoi-gian-giu-ket-noi` | F05 | Mở | P2 | Mô tả riêng thời gian đợi byte đầu, đọc header, gửi phản hồi và đọc bỏ. Giữ giới hạn một giây của phần mới. |
| `loi-khai-vuot-phep-do` | F06 | Mở | P3 | Bổ sung mốc UTC ngay cạnh các phép đếm còn thiếu, giữ phân biệt giữa số đo socket và suy luận Windows. |
| `thoi-diem-va-nen-nghiem-thu` | — | Đóng | — | Giữ bảng thời điểm và ngoại lệ M3 hiện tại. |
| `ma-e-cho-quyen-chu-kho` | — | Đóng | — | Giữ E2, E4 và phạm vi đã khai. |
| `dung-dung-ban-hostd-cho-a4` | F09 | Mở | P2 | Ghi bước `cargo +1.83.0 build --locked --manifest-path rust/dkmt-hostd/Cargo.toml` trên Linux và bảo đảm `test_dkmt.py` dùng đúng binary vừa dựng. Kiểm cả target sạch và target có bản cũ. |

## 5. Phạm vi, thiết kế và quy trình

### Phạm vi C1–C5

Đã quét các nhánh của `handle_http_connection` và đường xử lý quá tải.

- C1–C5 đầy đủ tại H:553, 557, 562, 575 và 610.
- Ba đường có `drain_briefly` tại H:587, 596 và 670 có cơ sở để tách khỏi packet.
- Các lỗi sau khi đọc thân, `GET /health` hợp lệ và đóng kết nối không trả lời do header hỏng thuộc phạm vi loại trừ hợp lý.
- Không phát hiện thêm C6.

Việc tăng thời gian giữ `Slot` có giới hạn riêng và đã được đặc tả thừa nhận. `LEAVE_LIMIT` vẫn là 2 giây. Chưa có bằng chứng thực nghiệm đủ để kết luận tác động lên yêu cầu hợp lệ khi nhiều kết nối đồng thời hoặc lúc host đang tắt.

### Write set và quyền

- Năm đường dẫn phù hợp với cách `build-release.sh` tạo ba binary và `SHA256SUMS`.
- Băm nguồn nền khớp `bin/SHA256SUMS`. Cả ba binary nền qua `sha256sum -c`.
- Quét 319 blob lease YAML phân biệt trên 18 ref cục bộ, không thấy lease còn hạn tại mốc 04:00Z. Chưa xác nhận độ tươi của remote.
- H1, `packet_id`, revision và hai OID land ADR-0053/0055 đạt kiểm tra cục bộ. Clone không shallow.
- `tran_dung_som`, `luat_dung`, `pham_vi_e` và `hinh_dang_ke_thua` phù hợp với nguồn quyền đã giao.

**Trần ADR-0069:** Đây là lời gọi review đặc tả thứ hai của r1. Vì còn finding cần review lại, không gọi lượt thứ ba trên r1. Áp Q2–Q4 theo đúng trục đã chạm, giữ lịch sử lớp và không tự nâng trần.

## 6. Đã đo và chưa đo

Môi trường Linux x86_64, Rust 1.83.0, 4 nhân, loopback, khoảng 04:28–04:33 UTC ngày 01-01-2027.

| Phép đo | rc | Bằng chứng |
|---|---:|---|
| `sha256sum`, kiểm blob Git và `git apply --unidiff-zero` | 0 | Hai băm khớp, cây Rust trùng bộ đo |
| `git apply --numstat --unidiff-zero` | 0 | +182/−6 |
| `cargo +1.83.0 test --locked --offline --config profile.dev.debug=false refusal` | 0 | 2/2 trước và sau đột biến |
| `python3 recheck.py` | 0 | 28/28 đột biến bị bắt, từng Cargo con rc=101 |
| `python3 repeat.py` | 0 | 64/64 lượt đạt, 8 tiến trình test và 4 tiến trình tải CPU |
| `python3 combo.py` và `python3 check.py` | 0 | Xác nhận phản chứng F01 vượt A3 |
| `python3 extra.py`, `probe2.py`, `advert.py`, `c5.py` | 0 | Tái hiện F01, F03, F04 và đối chứng |
| `python3 elapsed.py` | 0 | Tái hiện F05 |
| `python3 do_rst.py hostd-nen` và `hostd-ban-thu` | 0 | Tái lập bảng `SO_ERROR` |
| `git diff --check HEAD~2 HEAD` | 0 | Không còn lỗi khoảng trắng của lượt trước |
| `packet_loop.py kiem-verdict … --truoc …` | 0 | `HỢP LỆ` |

### Đối chứng C3

| Độ trễ gửi thân | Nền có `SO_ERROR` | Bản thử có `SO_ERROR` |
|---|---:|---:|
| Gửi liền | 0/40 | 0/40 |
| 5 ms | 40/40 | 0/40 |
| 50 ms | 40/40 | 0/40 |

Lỗi quan sát được là `Broken pipe`. Mọi mẫu sai khóa trong bảng đều đọc được 401. Hai binary cũng trả 401 cho 200/200 yêu cầu `http.client` sai khóa mỗi bên.

### Ghi chú riêng về bản thử

`ban-thu-r1.patch:141–146` bỏ kiểm kết quả đọc cuối đối với `Trickle`. Đột biến gửi thêm một byte phản hồi tại khoảng 1 giây rồi giữ kết nối thêm 800 ms vẫn xanh. Phép đối chứng thấy `Ok(1)` ở 1,002 giây và làm ca đỏ.

Đây là lỗi riêng của cách hiện thực phép đo trong bản thử. Đặc tả A2 đã yêu cầu đo tới lúc host đóng nên không tính thêm finding đặc tả.

### Trạng thái gate

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Kiểm định danh, classifier, hai ca Rust, 64 lượt lặp, 28 đột biến gốc, đối chứng socket, kiểm JSON |
| `failed` | Các phản chứng nghiệm thu F01, F03, F04, F05 và F09 |
| `skipped` | Không có ca bị bỏ qua trong hai ca Rust được chọn |
| `not_run` | Windows native, CI PR, Docker, dựng lại `bin/`, trọn hai crate, trọn `test_dkmt.py`, selftest, launcher_test, Ruff |

Chưa xác minh trực tiếp các run GitHub, PR #2212/#2214, nguyên nhân chính xác của `WinError 10053` và hành vi khi tải kết nối đồng thời. Model và effort phục vụ từng request là `KHONG_DO_DUOC`.

Sandbox thực tế là `workspace-write`. HEAD, tree, index, diff, untracked và ignored không có delta quan sát được giữa hai mốc kiểm. Không sửa kho, không push, không cấp lease.

## 7. Chốt Windows theo ADR-0060 M3

Áp cho đặc tả hiện tại và phạm vi thi công dự kiến.

1. Không thuộc làn lưu trữ M8.
2. **Khớp `required`** vì S:4 đã khai `windows: required`.

Dừng tại bước 2. Không áp miễn tài liệu của bước 3.

Windows local trên máy chủ kho vẫn cần hai lượt nền và ứng viên theo M3, độc lập với Windows CI của A4. Cả hai hiện là `not_run`.

## 8. Bản ghi verdict

Đã ghi đúng tệp [ket-qua.json](../rv/runs/10ddfc76/ket-qua.json).

- Đường dẫn `/dev/shm/dk/rv/runs/10ddfc76/ket-qua.json`
- SHA-256 `13ec3546ccec21726aa1894b9848037116a55e916726a36b7d666a990276a278`
- Thời điểm `2027-01-01T04:33:03Z`

Validator yêu cầu thêm `--truoc` từ lượt 2. Đã kiểm với bản ghi lượt 1 trong kho, rc=0.

```text
kiem-verdict HỢP LỆ: dkmt-tu-choi-doc-than dac_ta-2 ket_luan=changes_requested
```

KET_LUAN: changes_requested
