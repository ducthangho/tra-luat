## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Đã kiểm độc lập hai finding mở của lượt 4 trên đặc tả r3.

| Finding | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F10 · P2 | `bang-chung-nguyen-nhan-dot-bien` | **ĐÃ VÁ THẬT** | Kiểm 56 log. Cả 49 đột biến bị bắt đúng ca. Lỗi mở cổng, lỗi biên dịch, máy gọi chậm và sai nhánh đều ra `KHONG_DO_DUOC`. Đối chứng mã đúng ra `SONG`. |
| F06 · P3 | `loi-khai-vuot-phep-do` | **ĐÃ VÁ THẬT** | Bản vá dòng 39–40 đã bỏ khẳng định Windows làm mất phản hồi. Đo lại trên Linux xác nhận `Broken pipe` giảm từ 40/40 xuống 0/40 ở cả hai mức trễ. Mọi yêu cầu vẫn nhận được 401. |

Tỷ lệ hội tụ lượt 4 → 5 là **2/2 lớp, đạt 100%**.

## 2. Định danh review

| Trường | Giá trị |
|---|---|
| Packet | `dkmt-tu-choi-doc-than`, #2249, r3 |
| Lượt | 5 |
| `reviewed_sha` | `f74544b94080925c29ea763bf949691c8b24a713` |
| Tree | `e5f1b1a2eef87dcefb80f9e5814ab15fbccd45e1` |
| Nền nghiệm thu | `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` |
| Review Class | `sensitive`, xác nhận bằng classifier |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `06786a0baf804ea0b5eee36e125860fa` |

Băm đặc tả, bản vá và nguồn sau khi áp đều khớp.

| Đối tượng | SHA-256 |
|---|---|
| Đặc tả r3 | `4d14667398f058e03a0e52037a807b3d4cdebc025c570ad64e86644cc0340936` |
| Bản vá bắt buộc | `d244416539769eee815b4df5cbebe8ec6cf80af1348e056f2f7bafcb7e44a863` |
| `http_server.rs` sau khi áp, A7 | `43248337eeca97a5de08ccc43ed9cf2fa992a5c178a58f30c43282c48b04a357` |

## 3. Bảng finding

**Không có finding mở.**

| ID | Mức | class_slug | Tệp và dòng | Sai gì | Phép đo tái hiện | Cách vá |
|---|---|---|---|---|---|---|
| — | — | — | — | Không phát hiện lỗi mới thuộc phạm vi | — | — |

## 4. Bảng lớp

| class_slug | Finding nguồn | Trạng thái | Cao nhất còn mở | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `bang-chung-nguyen-nhan-dot-bien` | F10, lượt 4 | Đóng | — | 49 đột biến, 5 đối chứng, kiểm độc lập 56 log |
| `loi-khai-vuot-phep-do` | F06, lượt 4 | Đóng | — | Đối chiếu chú thích, số đo socket, băm và giới hạn đã khai |

Không mở lại các lớp đã đóng ở lượt trước. Không phát sinh lớp mới.

## 5. Phạm vi và thiết kế

- **C1–C5 đầy đủ.** Đối chiếu nguồn nền tại dòng 553, 557, 562, 575 và 610. Không phát hiện nhánh C6. Ba đường đã dùng `drain_briefly` có cơ sở loại khỏi phạm vi.
- Bản vá giữ thứ tự xét và nội dung phản hồi. Phép so trực tiếp trên hai binary cho kết quả giống nhau về trạng thái, header và thân của cả năm nhánh.
- `refused_body_len` thực hiện đúng bốn dòng của bảng mục 3, kể cả `Transfer-Encoding` rỗng và trường hợp có cả hai header.
- `drain_refused` sử dụng một deadline chung, đặt sau bước trả lời. `reader.take` giới hạn lượng byte tiêu thụ và tính cả dữ liệu đã nằm trong bộ đệm.
- Khi giữ một kết nối C3 chưa gửi thân, `/health`, `/mcp` và `/shutdown` đều trả 200. Bản vá đóng C3 sau **1,014 giây** và thoát tiến trình sau **1,021 giây**, dưới `LEAVE_LIMIT` 2 giây.

Giới hạn giữ thêm chỗ kết nối khi thân chưa đủ đã được đặc tả công khai.

### Độ phủ nghiệm thu

| Mục tiêu | Ca và đối chứng | Kết quả |
|---|---|---|
| M1 — phản hồi, thứ tự xét | A1, A2, D1, D5, A7 | Đạt |
| M2 — hạn chung | A2, D3, A7 | Đạt trong giới hạn phép đo |
| M3 — đóng ngay | A1, A2, D4 | Đạt |
| Bảng số byte mục 3 | A1, A6, D2, A7 | Đạt |
| M4 — ca hồi quy | A1, A2, A6, A3 | Linux đạt, Windows chưa đo |
| M5 — binary khớp nguồn | A5 | Chưa chạy, đúng giai đoạn |

Hai biến thể sống về số byte của lượt 4 nay bị bắt. Giới hạn về deadline đặt trước khi gửi phản hồi đã được khai tại dòng 159. Bản vá bắt buộc đặt deadline đúng vị trí và A7 ngăn đưa biến thể ấy vào kho trên nền đã đo.

## 6. Bằng chứng thực thi

Môi trường Linux x86_64, Rust 1.83.0, Python 3.13.18, 4 nhân, loopback, sandbox `workspace-write`.

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `sha256sum`, `git apply --unidiff-zero`, `diff -qr` | 0 | Hai băm, A7 và toàn bộ cây Rust khớp |
| `cargo +1.83.0 test --locked --offline --config profile.dev.debug=false refusal` | 0 | 3/3 đạt, 2,71 giây |
| `python3 dot_bien.py …` lần 1 | 1 | Hai tiến trình thử bị `SIGKILL` |
| `python3 dot_bien.py …` lần 2 | 1 | 37 kết luận sai, có `SIGKILL` khi biên dịch |
| `python3 dot_bien.py …` lần 3 | 0 | 49 đột biến, 5 đối chứng, 0 kết luận sai |
| `python3 r5audit.py …` | 0 | Kiểm độc lập đủ 56 log |
| `python3 do_rst.py hostd-nen` và `hostd-ban-va` | 0 | Mỗi mức trễ 5 và 50 ms đều từ 40/40 xuống 0/40 |
| `python3 r5valid.py` | 0 | C1–C5 khớp, ba đường hợp lệ trả 200 |
| `test_dkmt.py --only hostd:an_emptied_secret_is_replaced` | 1 rồi 0 | Tên binary của bộ đo gặp timeout 65 giây. Cùng binary đặt đúng tên và đường dẫn A4 đạt 1/1 |
| `python3 r5meta.py`, `sha256sum -c SHA256SUMS`, `git diff --check` | 0 | Định danh, classifier, OID, lease cục bộ, ba binary nền và khoảng trắng đạt |
| `packet_loop.py kiem-verdict … --truoc …` | 0 | `HỢP LỆ` |

Ở lần A3 cuối, tôi giới hạn hai lệnh Cargo chạy đồng thời để giảm áp lực bộ nhớ. Mã công cụ, bản vá, đột biến và đối chứng giữ nguyên. Hai lần trước vẫn được ghi nhận là thất bại.

| Nhóm | Số đột biến bị bắt |
|---|---:|
| D1 — chỗ gọi | 8/8 |
| D2 — số byte | 19/19 |
| D3 — thời gian | 9/9 |
| D4 — chờ thừa | 5/5 |
| D5 — phản hồi | 8/8 |

[Bằng chứng A3]( /dev/shm/dk/rv/6/r5paired.log) · [Kiểm độc lập log]( /dev/shm/dk/rv/6/r5audit.log) · [Phép đo kết nối hợp lệ]( /dev/shm/dk/rv/6/r5valid.log)

## 7. Quy trình và giới hạn

- H1, revision, hai OID land ADR-0053/0055 và khai báo ADR-0069 đạt đối chiếu cục bộ.
- `write_set` gồm đúng năm đường dẫn. Diff Rust +254/−17. Băm toàn nguồn Rust thay đổi, phù hợp nghĩa vụ dựng lại hai router.
- Kiểm 319 blob lease YAML phân biệt từ 18 ref cục bộ. Tất cả đã hết hạn tại mốc 04:52Z.
- `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua` và trình tự nghiệm thu phù hợp phạm vi được giao.
- Đây là lời gọi cuối của r3. Theo ADR-0069 Q3, approve ở lượt cuối không tự phát sinh nghĩa vụ tách packet.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Các phép kiểm dương nêu trên |
| `failed` | Hai lượt A3 gặp `SIGKILL` và lần chạy ca đích bằng tên binary của bộ đo |
| `skipped` | Không có ca nào bị bỏ qua trong ba ca Rust được chọn |
| `not_run` | Windows native, CI PR, Docker, A4 trọn bộ, A5, selftest, launcher_test, Ruff |
| `not_measured` | Độ tươi remote, mục sổ `xet_lai_cach_lam` neo `dac_ta-4`, nguyên nhân chính xác của WinError 10053, cờ TCP RST, model và effort phục vụ từng request |

Không xác nhận lại độc lập lời khai chạy tải 64/64 hoặc toàn bộ 2167 ca Python. Các kết quả này vẫn thuộc hồ sơ của người soạn.

Checkout đầu và cuối giữ nguyên HEAD, tree, index và trạng thái các đường dẫn quan sát được. Không sửa kho, không push.

## 8. Chốt Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. **Khớp `required`** vì đặc tả dòng 4 khai `windows: required`. Diff cũng chứa `dot_bien.py` dùng `subprocess` và `pathlib`.

Dừng tại bước 2.

Hai lượt nền và ứng viên trên máy Windows của chủ kho vẫn bắt buộc trước merge, độc lập với CI Windows của A4.

## 9. Bản ghi verdict

Đã ghi [ket-qua.json](/dev/shm/dk/rv/runs/06786a0b/ket-qua.json) đúng đường dẫn được giao, UTF-8, schema `verdict_lop.v1`.

- Thời điểm `2027-01-01T05:34:47Z`
- SHA-256 `07baf030c596efc0fd156d896c88ebe2044ac7ca3db83b76f0a6cc7e02312d24`

```text
kiem-verdict HỢP LỆ: dkmt-tu-choi-doc-than dac_ta-5 ket_luan=approve
```

**Approve đặc tả r3 trên đúng băm đã kiểm.** Bước tiếp theo thuộc thẩm quyền chủ kho duyệt băm theo E2. Chưa cấp lease, chưa thi công.

KET_LUAN: approve
