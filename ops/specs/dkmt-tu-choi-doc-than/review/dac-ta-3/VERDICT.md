## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là verdict lượt 2 trên SHA `580a9a87a387ec75f21c1273a9b0c60fecc35668`. Đã chạy lại toàn bộ đột biến từng sống sót ở lượt ấy.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `kiem-so-byte-doc-bo` | **VÁ HỜ** | Đã bắt cả bốn đột biến cũ. Hai cách đọc sai khác vẫn xanh, gồm bỏ đọc khi có `Connection: close` và đọc quá trần ở khối cuối. |
| F03 | `kiem-han-doc-bo` | **VÁ HỜ** | Đã bắt hạn 1.200 ms, hạn riêng 400 ms và chờ thừa 250 ms. Đặt hạn trước khi đọc header vẫn xanh dù thực tế chỉ chờ 652–683 ms sau phản hồi. |
| F04 | `kiem-nguyen-ven-phan-hoi` | **ĐÃ VÁ THẬT** | Cả bốn đột biến D5 làm hai ca panic, rc=101. Gửi thêm một byte sau khoảng 1,052 giây cũng bị A2 bắt. |
| F05 | `tinh-thoi-gian-giu-ket-noi` | **ĐÃ VÁ THẬT** | Hoãn hai lần 5,8 giây. Bản thử trả 401 ở 11,601 giây, EOF ở 12,606 giây. Mục 3 đã mô tả đúng hai khoảng chờ header và phần tăng thêm. |
| F06 | `loi-khai-vuot-phep-do` | **ĐÃ VÁ THẬT** | Xác nhận +202/−6, bảng `SO_ERROR`, 64/64 lượt lặp dưới tải và các mốc đo đã bổ sung. |
| F09 | `dung-dung-ban-hostd-cho-a4` | **ĐÃ VÁ THẬT** | Dựng lại trên target có binary nền và target sạch cho cùng SHA-256 binary mới. A4 đã bổ sung đúng bước build. |

**Tỷ lệ đóng lớp cũ là 4/6 = 66,67%.** Không phát hiện lớp mới.

## 2. Kết luận review đặc tả r2

**Đề nghị sửa trước khi duyệt băm.** Còn hai finding thuộc hai lớp, gồm một P1 và một P2. Cả hai đều có phản chứng chạy được trên Linux.

| Thuộc tính | Kết quả |
|---|---|
| Packet | `dkmt-tu-choi-doc-than` r2, Issue #2249 |
| Lượt | 3, lượt đầu của r2 |
| Reviewed SHA | `b7ea5eae8204c0709c034c21608ab0bf708bde69` |
| Tree | `161a93a0a75be4d5a7c300e691b0b407c6f54000` |
| Nền | `260a1affbd1b7ebf631ed6cd26ee55b7b07c5e74` |
| Review Class | `sensitive`, đã xác nhận bằng classifier |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `265427d32cdf4aed9f9ee19fd0e464d0` |

Hai băm đặc tả và bản thử khớp prompt, blob Git và checkout. Nguồn Rust trong bộ đo khớp kết quả áp patch lên nền.

## 3. Bảng finding

Quy ước đường dẫn

- **S** — `ops/specs/dkmt-tu-choi-doc-than-r2.md`
- **H** — `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
- **T** — `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`

| ID | Mức | class_slug | Vị trí | Sai gì |
|---|---|---|---|---|
| F01 | **P1** | `kiem-so-byte-doc-bo` | S:52–55, 64–71, 81–119, 126–127 | Ma trận cho phép bỏ đọc trên chính dạng yêu cầu của ca CI đang cần sửa. Đồng thời chưa phân biệt đọc đúng trần với đọc quá trần. |
| F03 | **P2** | `kiem-han-doc-bo` | S:53, 71, 105–109, 118, 128 | Cận dưới A2 tính từ lúc bắt đầu gửi yêu cầu, trong khi M2 quy định tính từ lúc trả lời xong. |

### F01 — Bỏ đọc khi máy gọi yêu cầu đóng kết nối

H:541 đã có biến `wants_close`. Thử cho cả năm chỗ từ chối trả về ngay khi biến này đúng, trước khi đọc bỏ thân.

| Phép kiểm | Kết quả |
|---|---|
| A1 và A2 nguyên bản | **2/2 đạt** |
| A3 trên bản sai | **40/40 đột biến bị bắt**, từng Cargo con rc=101 |
| Thêm `Connection: close` vào yêu cầu đối chứng đúng | 2/2 đạt |
| Thêm cùng header vào bản sai | Cả hai ca đỏ, rc=101 |
| C3, thân đến sau 50 ms trên bản sai | 40/40 `Broken pipe` |
| C3, cùng độ trễ trên bản thử | 0/40 lỗi socket |

Đã đo trực tiếp yêu cầu do `urllib` tạo theo T:1114–1121, 1259. Nó gửi `Connection: close` và `Content-Length: 9`.

Đây là khả năng triển khai thực tế vì H:612 đã dùng `wants_close` để quyết định đóng kết nối. Nếu tái sử dụng điều kiện ấy sai vị trí, lỗi gốc có thể còn nguyên dù toàn bộ nghiệm thu đột biến đạt. Điều này trái M1 và bảng mục 3.

**Biểu hiện thứ hai cùng lớp.** Đọc cả khối vào bộ đệm rồi dùng phép trừ bão hòa vẫn xanh 2/2. Phép đối chứng đặt một byte đánh dấu ngay sau L cho T4, T5, T7, T8 cho kết quả sau.

| Bản | Số trường hợp giữ nguyên byte L+1 |
|---|---:|
| Bản thử | 4/4 |
| Bản đọc quá trần | 0/4 |

Đây là cách viết vòng đọc thông thường nếu quên giới hạn lát đệm ở lần đọc cuối. Nó trái số byte quy định tại S:64–69.

**Cách vá theo lớp.** Bổ sung cả hai trạng thái của `Connection` vào nghiệm thu, đặc biệt C3 với thân đến sau header. Đo lượng byte mà hàm đọc bỏ thực sự tiêu thụ bằng byte đánh dấu hoặc bộ đọc có đếm. Phân biệt byte được `BufReader` đọc trước với byte mà hàm đã tiêu thụ để tránh đỏ oan.

### F03 — Hạn có thể bắt đầu quá sớm

Thử đặt deadline một giây trước `read_head`, giữ nguyên cách đọc bỏ và ngưỡng của hai ca. Sau đó tách phần đầu yêu cầu thành hai đợt cách nhau 350 ms.

Đã đo đủ 40 tổ hợp im lặng C1–C5 × T3–T10.

| Bản | Thời gian từ phản hồi tới EOF | A1/A2 hiện tại |
|---|---:|---|
| Đối chứng đúng | 1.004,72–1.021,20 ms | Đạt |
| Đặt hạn trước `read_head` | **652,09–682,86 ms** | **Đạt** |

Riêng C3/T3, bản sai đóng sau phản hồi 678,99 ms. Tổng thời gian từ khi gửi vẫn là 1.032,15 ms nên A2 chấp nhận.

Sai lệch vượt rõ cận dưới 1.000 ms của M2. Khả năng xảy ra thực tế là executor đặt một deadline chung ở đầu vòng xử lý yêu cầu để tránh gia hạn theo từng lần đọc.

**Cách vá theo lớp.** Neo hạn vào thời điểm hoàn tất phản hồi, kiểm cả hai cận của M2, thêm đối chứng header đến chậm. Phép thử sửa cận dưới theo thời điểm phản hồi đã cho bản đúng rc=0 và bản sai rc=101. Khi triển khai cần xử lý sai số quan sát giữa hai đầu socket để tránh đỏ oan trên Windows.

## 4. Bảng lớp

| class_slug | Finding mở | Trạng thái | Cao nhất | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `kiem-so-byte-doc-bo` | F01 | Mở | P1 | Kiểm `Connection: close`, lượng byte tiêu thụ và biên L+1. |
| `kiem-han-doc-bo` | F03 | Mở | P2 | Tách thời gian đọc header khỏi hạn sau phản hồi. |
| `kiem-nguyen-ven-phan-hoi` | — | Đóng | — | D5 và byte thừa đều bị bắt. |
| `tinh-thoi-gian-giu-ket-noi` | — | Đóng | — | Hai khoảng chờ header và phần đọc bỏ đã được đối chiếu. |
| `loi-khai-vuot-phep-do` | — | Đóng | — | Các số đo cục bộ và giới hạn suy luận đã được kiểm lại. |
| `dung-dung-ban-hostd-cho-a4` | — | Đóng | — | Dựng lại trên target sạch và target có binary cũ. |

### Điều kiện dừng

F01 và F03 đều xuất hiện ở ba lượt review khác nhau. Theo ADR-0068 và ADR-0069 Q4, Q6, phiên điều phối phải dừng vá để xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` mới neo lượt `dac_ta-3`.

Hai tỷ lệ hội tụ liên tiếp là 37,5% và 66,67%. Chưa chạm điều kiện dừng cứng do hai chuyển tiếp dưới 50%.

Đây là lần gọi thứ nhất của r2. Không tự cấp thêm lượt, lease hoặc quyền thi công.

## 5. Phạm vi, thiết kế và quy trình

- C1–C5 đầy đủ tại H:553, 557, 562, 575, 610. Không phát hiện C6.
- Ba đường đã dùng `drain_briefly` tại H:587, 596, 670 có cơ sở để loại khỏi packet.
- Chi phí giữ `Slot` thêm một giây đã được thừa nhận. `LEAVE_LIMIT` là hai giây. Chưa đo tác động khi nhiều kết nối đồng thời hoặc khi host thực sự tắt.
- Năm đường dẫn trong write set phù hợp cơ chế dựng binary. Băm nguồn nền khớp `SHA256SUMS`. Ba binary nền đều qua `sha256sum -c`.
- Đã quét 319 blob lease YAML phân biệt từ 18 ref cục bộ. Tất cả hết hạn tại mốc 04:00Z.
- H1, revision, hai OID land ADR-0053/0055 và khai báo ADR-0069 đạt kiểm tra cục bộ. `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua` phù hợp phạm vi được giao.

## 6. Đã đo và chưa đo

Môi trường Linux x86_64, Rust 1.83.0, 4 nhân, loopback, ngày 01-01-2027.

| Phép đo | rc | Bằng chứng |
|---|---:|---|
| `sha256sum`, `git apply --unidiff-zero`, `diff -qr` | 0 | Hai băm và cây Rust khớp |
| `git apply --numstat --unidiff-zero` | 0 | +202/−6 |
| `cargo +1.83.0 test --locked --offline --config profile.dev.debug=false refusal` | 0 | 2/2 trước và sau đột biến |
| `python3 run.py` và `verdict_check.py` | 0 | 40/40 đột biến panic đúng ca |
| `python3 repeat.py` | 0 | 64/64 lượt đạt dưới tải |
| `python3 combo.py` và `check_combo.py` | 0 | Xác nhận phản chứng F01 vượt A3 |
| `python3 more.py`, `check_edges.py`, `final_controls.py` | 0 | Đối chứng F01 và F03, các ca âm rc=101 |
| `python3 elapsed.py`, `do_rst.py` | 0 | Đối chiếu thời gian và `SO_ERROR` |
| `cargo +1.83.0 build --locked --offline` | 0 | Binary mới khớp giữa hai cách dựng |
| `python3 meta.py`, `git diff --check` | 0 | Định danh, OID, lease và khoảng trắng |
| `packet_loop.py kiem-verdict … --truoc …` | 0 | `HỢP LỆ` |

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Các phép kiểm cục bộ và đối chứng dương nêu trên |
| `failed` | Hai yêu cầu nghiệm thu F01 và F03 qua phản chứng |
| `skipped` | Không có ca bị bỏ qua trong hai ca Rust được chọn |
| `not_run` | Windows native, CI PR, Docker, A4 trọn bộ, A5, selftest, launcher_test, Ruff |
| `not_measured` | Độ tươi remote, nguyên nhân chính xác WinError 10053, tải kết nối đồng thời, model và effort phục vụ từng request |

Sandbox thực tế là `workspace-write`. HEAD, tree, index, tracked, untracked và ignored không có delta quan sát được giữa hai mốc kiểm. Không sửa kho, không push.

## 7. Chốt Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. **Khớp `required`** vì S:4 khai `windows: required`.

Dừng tại bước 2. Windows local trên máy chủ kho vẫn cần hai lượt nền và ứng viên trước merge, độc lập với CI Windows của A4. Hiện cả hai đều `not_run`.

## 8. Bản ghi verdict

Đã ghi đúng [ket-qua.json](/dev/shm/dk/rv/runs/265427d3/ket-qua.json), UTF-8, schema `verdict_lop.v1`.

- Thời điểm `2027-01-01T04:45:18Z`
- SHA-256 `c6a3e747a33f9dff6baace6b9e794ee5119b6e55edb51f89663b325f5f21166b`
- Đã kiểm với `--truoc` là bản ghi lượt 2, rc=0.

```text
kiem-verdict HỢP LỆ: dkmt-tu-choi-doc-than dac_ta-3 ket_luan=changes_requested
```

KET_LUAN: changes_requested
