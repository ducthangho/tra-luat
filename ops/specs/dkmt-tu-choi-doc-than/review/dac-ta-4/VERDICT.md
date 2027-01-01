## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là verdict lượt 3 trên SHA `b7ea5eae8204c0709c034c21608ab0bf708bde69`. Đã chạy lại toàn bộ ba đột biến sống sót của lượt ấy.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `kiem-so-byte-doc-bo` | **ĐÃ VÁ THẬT** | Bỏ đọc khi `Connection: close` làm A1 và A2 panic, rc=101. Đọc quá trần ở khối cuối làm A6 panic vì mất `next` sau 9 byte, rc=101. Cả 16 đột biến D2 đều bị bắt. |
| F03 | `kiem-han-doc-bo` | **ĐÃ VÁ THẬT** | Đặt hạn trước `read_head` làm A2 panic, rc=101. Đo 80 tổ hợp im lặng, thời gian từ phản hồi đến EOF chỉ còn 714,12–732,63 ms. Cả 9 đột biến D3 đều bị bắt. |

**Tỷ lệ đóng lớp cũ là 2/2 = 100%.** Có một lớp mới và một lớp tái mở.

## 2. Kết luận review đặc tả r2

**Đề nghị sửa trước khi duyệt băm.** Còn một P2 về bằng chứng nghiệm thu A3 và một P3 về lời khai vượt phép đo. Không phát hiện lỗi hành vi trong phần mã xử lý yêu cầu của bản vá bắt buộc.

| Thuộc tính | Kết quả |
|---|---|
| Packet | `dkmt-tu-choi-doc-than` r2, Issue #2249 |
| Lượt | 4, lượt thứ hai của r2 |
| Reviewed SHA | `e53956a3973c89ffb9bd8c9ea919f3a328680cf2` |
| Tree | `6f08b882a9b65ec71ef564a0cf92156c43d47475` |
| Nền nghiệm thu | `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` |
| Review Class | `sensitive`, xác nhận bằng classifier |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `a2b210a27a8c49398d9d3eff6b6bebe7` |

Băm đặc tả và bản vá khớp cả prompt, blob Git và checkout. Sau khi áp bản vá lên nền, băm `http_server.rs` khớp chính xác A7.

## 3. Bảng finding

Quy ước đường dẫn

- **S** — `ops/specs/dkmt-tu-choi-doc-than-r2.md`
- **P** — `ops/specs/dkmt-tu-choi-doc-than/ban-va-r2.patch`
- **D** — `ops/specs/dkmt-tu-choi-doc-than/dot_bien.py`
- **H** — `rust/dkmt-hostd/src/http_server.rs` trong cây đã áp bản vá.

| ID | Mức | class_slug | Tệp và dòng | Sai gì |
|---|---|---|---|---|
| F10 | **P2** | `bang-chung-nguyen-nhan-dot-bien` | S:135, D:64–71 | Công cụ A3 loại bỏ thông tin cần thiết để phân biệt panic do bắt đúng đột biến với panic do lỗi thiết lập. |
| F06 | **P3** | `loi-khai-vuot-phep-do` | P:39–40, S:50,157–158 | Chú thích trong bản vá khẳng định Windows bỏ câu trả lời, trong khi đặc tả xác nhận cơ chế ấy chưa được đo. |

### F10 — A3 có thể công nhận sai nguyên nhân làm ca đỏ

S:135 đòi từng đột biến gây `panicked` trong đúng ca và loại trường hợp chết vì lý do khác.

D:65–67 thu stdout và stderr của Cargo, nhưng chỉ trả tên ca `FAILED` và tối đa ba dòng qua bộ lọc. Bộ lọc bỏ dòng `panicked at`, vị trí assertion và phần lớn thông báo lỗi thực tế.

Tôi đã chạy đối chứng với cùng bộ lọc trên hai trường hợp.

| Trường hợp | rc Cargo | Ca FAILED | Thông báo công cụ giữ lại |
|---|---:|---|---|
| D3 đặt hạn trước header | 101 | A2 | `error: test failed, to rerun pass …` |
| Mã xử lý đúng, mô phỏng lỗi mở cổng trong A2 | 101 | A2 | `error: test failed, to rerun pass …` |

Hai đầu ra giống nhau ngoài tên đột biến. Log đầy đủ cho thấy trường hợp thứ nhất đóng quá sớm, trường hợp thứ hai gặp `AddrInUse` rồi `a scoped thread panicked`.

Đây là khả năng thực tế. Trong phép chạy lặp dưới tải đầu tiên, bản vá nguyên vẹn đạt 56/64 lượt. Tám lượt còn lại gặp `AddrInUse` tại H:913 hoặc H:1050. Phép chạy tách riêng tiếp theo đạt 64/64.

A7 không loại được vấn đề này vì A7 kiểm nội dung nguồn Rust, còn lỗi nằm ở cách A3 thu và phân loại bằng chứng.

**Cách vá theo lớp.** Giữ log đầy đủ theo từng đột biến, kiểm tên ca và nguyên nhân panic, phân biệt lỗi thiết lập với assertion hành vi. Kiểm riêng bản nguyên vẹn trước và sau. Công cụ phải báo thất bại hoặc chưa đo được nếu thiếu bằng chứng cần thiết.

Bằng chứng tái hiện nằm trong [control.py](./../rv/4/control.py), [control.log](./../rv/4/control.log), [log lỗi thiết lập](./../rv/4/m/test_setup.log) và [log đột biến thật](./../rv/4/m/D3_han_truoc_phan_dau.log).

### F06 — Khẳng định Windows vượt bằng chứng

P:39–40 viết rằng đóng khi còn dữ liệu chưa đọc làm reset kết nối và Windows sau đó bỏ câu trả lời.

S:50 và S:157–158 đã phân biệt đúng phần suy luận với phần đo được. Phép đo độc lập của tôi cũng chỉ cho thấy `SO_ERROR` khác 0 trên Linux. Máy gọi vẫn nhận được 401.

**Cách vá theo lớp.** Diễn đạt chú thích theo khả năng xảy ra, giữ thống nhất với `chua_do_duoc`. Vì bản vá là bắt buộc, khi sửa chú thích phải tính lại băm bản vá và A7.

## 4. Đột biến bổ sung và hiệu lực của A7

Tôi đã tự tạo thêm sáu biến thể sai và một đối chứng có độ trễ khi trả lời. Ba biến thể sai vẫn qua cả ba ca Rust.

| Đột biến sống | Quy tắc bị vi phạm | Kết quả tự đo | Qua A7 |
|---|---|---|---|
| Bỏ qua `Transfer-Encoding` rỗng | S:68, bất kỳ giá trị nào | 0 thay vì 100.000 byte | Không |
| Thêm trần 1 MiB cho độ dài không xác định | S:68,70,74 | 1.048.576 thay vì 16.777.216 byte | Không |
| Đặt hạn trước khi ghi phản hồi, mô phỏng ghi chậm 300 ms | M2, S:57,76 | 706,89–712,56 ms sau phản hồi, dưới 1.000 ms | Không |

Các đối chứng mở rộng bắt được cả ba, rc=101. Với cùng độ trễ ghi 300 ms, bản đặt hạn đúng đóng sau phản hồi 1.013,47 ms.

Ba biến thể khác gồm chờ thừa 250 ms, giảm trần mặc định một byte và xử lý sai độ dài 0 đều bị ca hiện hành bắt.

**Không mở lại F01 và F03.** Bản vá bắt buộc thực hiện đúng các quy tắc này. Cả ba biến thể sống đều có băm khác A7 và không được phép đưa vào kho theo S:87. Chúng cho thấy giới hạn của bộ ca hồi quy nếu sau này bỏ ràng buộc bản vá.

[Bằng chứng đột biến bổ sung](./../rv/4/extra.log) · [Băm từng biến thể](./../rv/4/hashes) · [Phép đo đối chứng](./../rv/4/observe.log)

## 5. Bảng lớp

| class_slug | Finding | Trạng thái | Cao nhất còn mở | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `kiem-so-byte-doc-bo` | F01 lượt 3 | Đóng | — | A1, A6, đủ 16 D2 và A7 |
| `kiem-han-doc-bo` | F03 lượt 3 | Đóng | — | A2, đủ 9 D3 và A7 |
| `bang-chung-nguyen-nhan-dot-bien` | F10 | Mở, lớp mới | P2 | Phân biệt lỗi thiết lập với panic đúng hành vi bằng log từng đột biến |
| `loi-khai-vuot-phep-do` | F06 | Mở lại | P3 | Đối chiếu toàn bộ lời khai Windows với bằng chứng thực tế |

### Điều kiện dừng

- Hai tỷ lệ hội tụ liên tiếp là 66,67% và 100%.
- `loi-khai-vuot-phep-do` xuất hiện ở lượt 1, 2 và 4. ADR-0069 Q4 đòi một mục sổ `xet_lai_cach_lam` mới neo `dac_ta-4`.
- Đây là lần gọi Codex thứ hai của r2. Không gọi thêm trên r2. Phiên điều phối áp dụng Q2–Q4 cho bước tiếp theo.
- Không đo được mục sổ neo `dac_ta-3` đã khai trên GitHub.

## 6. Phạm vi, thiết kế và quy trình

- **C1–C5 đầy đủ.** Đã đối chiếu các nhánh nền tại dòng 553, 557, 562, 575, 610. Không phát hiện C6. Ba đường đã dùng `drain_briefly` có cơ sở loại khỏi packet.
- `early_refusal` giữ nguyên thứ tự xét. Đối chiếu trực tiếp cả năm phản hồi cho thấy mã trạng thái, header và thân giống bản nền.
- `refused_body_len` tuân thủ thứ tự bảng mục 3. `reader.take` giới hạn lượng byte tiêu thụ, kể cả dữ liệu có sẵn trong `BufReader`.
- Khi giữ một C3 chưa gửi thân, `/health`, `/mcp`, `/shutdown` vẫn trả 200. Bản vá đóng kết nối C3 sau 1,016 giây và thoát tiến trình sau 1,024 giây, dưới `LEAVE_LIMIT`.
- Năm đường dẫn trong `write_set` phù hợp cơ chế dựng binary. Diff Rust +248/−17. Ba binary nền khớp `SHA256SUMS`.
- Quét 319 blob lease YAML phân biệt từ 18 ref cục bộ, tất cả đã hết hạn tại mốc 04:00Z.
- H1, revision, hai OID land ADR-0053/0055, khai báo ADR-0069, `luat_dung` và `pham_vi_e` đạt đối chiếu cục bộ.

## 7. Đã đo và chưa đo

Môi trường Linux x86_64, Rust 1.83.0, 4 nhân, loopback, ngày 01-01-2027 UTC.

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `sha256sum`, `git apply --unidiff-zero`, `diff -qr` | 0 | Hai băm, A7 và cây Rust khớp |
| `cargo +1.83.0 test --locked --offline --config profile.dev.debug=false refusal` | 0 | 3/3 trước và sau đột biến |
| `python3 do.py …` và `python3 check.py` | 0 | 42/42 đột biến quy định và một ca bổ sung panic đúng ca, Cargo con rc=101 |
| `python3 extra.py …`, `python3 observe.py` | 0 | Ba đột biến sống, đều trượt A7 |
| `python3 do_rst.py` trên hai binary | 0 | C3 trễ 5 và 50 ms, mỗi mức nền 40/40 `Broken pipe`, bản vá 0/40 |
| `python3 valid2.py` | 0 | C1–C5 khớp, ba đường hợp lệ trả 200, tắt host thành công |
| `python3 repeat.py` | 1 | 56/64, tám lượt lỗi mở cổng |
| `python3 repeat2.py` | 0 | 64/64 trong đợt tách riêng |
| `cargo … test … a_move_replaces_what_was_compared` | 0 | Chạy riêng đạt 3/3 trên mỗi bên |
| `python3 meta.py`, `git diff --check` | 0 | Định danh, classifier, OID, lease cục bộ và khoảng trắng |
| `packet_loop.py kiem-verdict … --truoc …` | 0 | `HỢP LỆ` |

Các script đo được chạy trên bản sao ngoài kho. Tôi đã điều chỉnh đường dẫn cũ của `do_rst.py` và bổ sung lưu log cho bản sao script đột biến.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Các phép kiểm dương nêu trên |
| `failed` | Khả năng phân biệt nguyên nhân thất bại của A3 và đợt chạy tải đầu tiên |
| `skipped` | Không có ca bị bỏ qua trong ba ca Rust được chọn |
| `not_run` | Windows native, CI PR, Docker, A4 trọn bộ, A5, selftest, launcher_test, Ruff |
| `not_measured` | Độ tươi remote, nội dung sổ GitHub, nguyên nhân chính xác WinError 10053, model và effort phục vụ từng request |

Không tái hiện được ca Rust đỏ đã ghi ở S:152 khi chạy riêng. Kết quả riêng này chưa xác nhận trạng thái khi chạy toàn bộ suite.

Sandbox thực tế là `workspace-write`. Snapshot đầu và cuối cho thấy HEAD, tree, index, tracked, untracked và ignored không có delta quan sát được. Không sửa kho, không push.

## 8. Chốt Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. **Khớp `required`** vì S:4 khai `windows: required`. Diff cũng có `dot_bien.py` dùng `subprocess` và `pathlib`.

Dừng tại bước 2. Windows trên máy chủ kho vẫn cần hai lượt nền và ứng viên trước merge, độc lập với CI Windows của A4. Hiện cả hai đều `not_run`.

## 9. Bản ghi verdict

Đã ghi [ket-qua.json](/dev/shm/dk/rv/runs/a2b210a2/ket-qua.json) đúng đường dẫn được giao, UTF-8, schema `verdict_lop.v1`.

- Thời điểm `2027-01-01T05:04:33Z`
- SHA-256 `a56c5f71cbbb5726ac1ba1e7303b81248bba45819e82f68ea3718cf3753d7217`
- Đã kiểm với `--truoc` là bản ghi lượt 3, rc=0.

```text
kiem-verdict HỢP LỆ: dkmt-tu-choi-doc-than dac_ta-4 ket_luan=changes_requested
```

KET_LUAN: changes_requested
