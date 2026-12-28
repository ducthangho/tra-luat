## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã chạy lại phản chứng của `wp2030-eloop3` r3, SHA `c5e07300286815be6c84feece3ccbcc67d6a4ab8`, trên bản vá mới đặt lên B.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| f05 | ĐÃ VÁ THẬT | Thêm lời gọi chốt với `self=kho`, bắt `TypeError`. `t2030c` rc 3, nhật ký ghi được lần gọi thừa. |
| f10 | ĐÃ VÁ THẬT | Chỉ đọc `getattr(m, "kiem_loai_tep", None)` thì `t20zn` và `t2030c` cùng rc 0. Gọi hàm thật theo E50 thì rc 3. |
| f11 | ĐÃ VÁ THẬT | Đổi `errno` thành `float` khi thiếu `filename` và trên ngoại lệ chốt. `t2030a`, `t2030c` đều rc 3. |
| f12 | ĐÃ VÁ THẬT | Chủ kho neo H được K2/K6/K7, không được D. Agent neo H không được miễn. Chủ kho neo M được D1. |

Lệnh `PYTHONPATH=ops:.claude/dev python3 -B ../probe.py` rc 0, chạy từ `/tmp/tmp.IPh8RwulxM/T`.

## 1. Findings

**Còn 2 P2 thuộc 1 lớp.** Không phát hiện P0 hoặc P1.

### f13 — P2 — `do-phu-mau`

**Bảng đối chiếu khai phủ từng yêu cầu nhưng còn thiếu và gán sai đột biến.**

Vị trí `ops/specs/wp2030-eloop4-r1.md:59–62,79–91,167–168,247`.

Đã đối chiếu cả 57 phép biến đổi với bảng A2 và chạy riêng các trường hợp nghi vấn bằng `PYTHONPATH=ops python3 -B ../extra.py`, rc 0.

| Yêu cầu hoặc đột biến | Kết quả tự đo |
|---|---|
| Không nghỉ giữa các lần gọi | Không có đột biến A2 tương ứng. |
| E29 | `is_dir` trả về `PermissionError` ở lần đầu, errno 1, đường `d02`. `t2030a` rc 3. |
| E30 | `close` làm mất filename ngay lần đầu. `t2030a` rc 3. |
| E50 | Gọi thêm `kiem_yaml`, vẫn giữ số lần gọi chốt. `t2030c` rc 3. |

E29 và E30 đang được xếp dưới yêu cầu “Hết lần thì ném nguyên ngoại lệ”, dù chúng không kiểm tra tình huống hết lượt. E50 kiểm việc gọi hàm khác của module.

Phản chứng bổ sung chèn `sleep(0.001)` trước lần gọi thứ năm ở đường `d00` có 41 mắt. Cả năm ca được giao đều rc 0.

Đột biến ngoài danh sách sống phù hợp với quyết định của chủ kho. **P2 nằm ở lời khai độ phủ sai** tại dòng 79 và 247.

**Đề nghị sửa:** Phân biệt yêu cầu có đột biến A2 với yêu cầu được bảo đảm bằng A3/A4. Chuyển E29, E30, E50 sang đúng hành vi. Có thể giữ nguyên danh sách 57 đột biến.

### f14 — P2 — `do-phu-mau`

**Docstring trong bản vá ghim vẫn khẳng định phạm vi rộng hơn lời hứa mới.**

Vị trí `ops/specs/wp2030-eloop4/ban-va.patch:78–80,99–101,219–222`.

Dòng 219–222 vẫn ghi `Moi thu t20zn lam ghi vao MOT nhat ky` và khẳng định `t20zn` không thể bắt lỗi để giấu một lần gọi. Docstring `_anh_loi` và `t2030a` cũng khai kiểm mọi trường dữ liệu ngoại lệ.

Lệnh `PYTHONPATH=ops python3 -B ../doc.py` rc 0.

| Phản chứng ngoài A2 | Kết quả |
|---|---|
| Thêm `os.stat` trên đường không tồn tại rồi bắt `OSError` | `t20zn` rc 0, `t2030c` rc 0 |
| Thêm lời gọi `boc_os()` mà không vào khối | `t2030c` rc 0 |
| Thêm `e.add_note("x")` trước khi ném lại | `t2030a` rc 0 |

Các phản chứng trên không làm thất bại lời hứa A2. Tuy nhiên, docstring được ghim vào cây nghiệm thu vẫn mô tả sai khả năng quan sát thực tế, trái với phạm vi đã thu hẹp tại đặc tả dòng 73–77.

**Đề nghị sửa:** Nêu chính xác các sự kiện nhật ký và sáu thành phần ngoại lệ được so. Cập nhật băm bản vá, băm dòng đổi và số liệu dẫn xuất. Không cần mở rộng bộ đột biến.

## 2. Bản vá và nghiệm thu

Đã so từng byte của sáu định nghĩa giữa hai cây thử r3 và r1 trên cùng B bằng `PYTHONPATH=ops python3 -B ../verify.py <thư_mục_đặc_tả>`, rc 0.

`goi_lai_khi_eloop_oan`, `_Muc`, `_LuotQuet`, `boc_os`, `t20zn` và `t2030b` đều giữ nguyên. Tái dùng kết quả review hành vi trước, đồng thời chạy lại ca đích.

| Phép kiểm | Kết quả |
|---|---|
| `t2030a` | rc 0, 1.127.376 ô |
| `t2030b` | rc 0, 461 vị trí × 3 chuỗi lỗi |
| `t2030c` | rc 0, 227 ô, 23 dòng lỗi thật |
| `t20zn` | rc 0 |
| `t98b` | rc 0 |
| Năm ca trên Python 3.11, 3.12, 3.13 | 15/15 đạt |
| Đột biến ghim | 57/57 bị giết đúng ca |
| Phân bố `t2030a/b/c` | 30/1/26 |
| Kiểm kê ca | 148 → 151 |
| Kiểm kê đột biến | 688 → 745 |

Lệnh chạy ca là `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên_đầy_đủ>`.

Bộ chạy đột biến trong `../run.py` đối chiếu tên và ca đích với A2, rồi gọi `chay_tap_dot_bien`. Kết quả `(57, [])`, rc 0. Các ca nền đều xanh.

Đo độc lập cây nhỏ của `t2030c` cho đúng 15 lời gọi qua hàm thử lại, 9 lần đọc và 4 lần đóng. Tổng 28 lời gọi.

Không phát hiện đỏ oan hoặc xanh giả trên bản vá ghim trong phạm vi A2. A4 vẫn bảo vệ chính xác nội dung cây.

## 3. Băm, cây và số liệu

| Hiện vật | Giá trị xác minh |
|---|---|
| `reviewed_sha` | `7b6cdbae72172cd740385bce035075a4d8c08bfd` |
| Tree đặc tả | `4431c5b10d6f60d776434518196a2c8dd1e91fc5` |
| Revision / generation | 1 / 1 |
| B | `0880408e1f24dc91027d0df2446ce6c5e166eb26` |
| Tree kỳ vọng trên B | `a6834b12d7acd6b7e13ac06c3a198821ef3da54c` |
| Tree trên nền cũ | `dae8870d32b382351eac0f4ec0ed2393f0d9c279` |
| Review Class | `sensitive` |
| Write set | `ops/ci_duong_nhanh_test.py` |

Các SHA-256 đều khớp đặc tả.

- Đặc tả `96529fcdb41defd01712f8fe28db16c5b51d478f22efe226b64b6f5dd62a76f0`
- Bản vá `adead776fbb30e83aa10716f5ef0f56c20fa2559c34efbee29fc4a212beae414`
- Dòng đổi trên cả hai nền `b4d726aeeaea5290200a5778fcbc405baa963c876e8cc37b5a63d959800539ea`

Blob B, băm r3 và hai OID LAND của ADR-0053/0055 khớp. Đã kiểm ba điều kiện Git của từng ADR trên ref được cấp, không fetch.

| Lệnh | Kết quả |
|---|---|
| `git apply --3way --index` trên hai nền | rc 0, không xung đột |
| `git diff --cached --numstat` | +364/-1, đúng một tệp |
| `git diff --cached --check` | rc 0 |
| `wc -l` | 6.567 → 6.930 |
| `python3 -m ruff check --no-cache --select F` | rc 0 trên B và bản thử, Ruff 0.17.8 |
| `loi_ruff_ci()` | `([], 3)` |
| `python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` | rc 0, sạch 21 tệp |

### Số liệu lịch sử

- Đọc 104 tệp `o.mnt*` xác nhận 104 lượt đỏ, phân bố 69/60/69, 54 lượt mất errno, đường lỗi 21–40 mắt.
- Nhật ký mount bản mốc xác nhận 10/10 đỏ, 8 lượt ghi ELOOP trực tiếp, 2 lượt chỉ mất errno, tối thiểu 181 mount.
- Nhật ký bản thử xác nhận 30/30 đạt, tối thiểu 340 mount.
- `ca.txt` có đúng 151 tên ca, toàn bộ rc 0, khớp kiểm kê.
- Hai nhật ký `phu46a.txt`, `phu46b.txt` ghi 49 + 49 đột biến bổ sung bị giết và `next_lai` sống. Chưa chạy lại độc lập toàn bộ 99 đột biến này.

Đo lại chín lượt xen kẽ cho trung vị 0,804/0,816 giây. `strace -f -c` cho 65.822/65.854 lời gọi hệ thống. Số liệu lịch sử 65.825/65.845 khớp nhật ký được lưu. Chênh lệch khi đo lại không ảnh hưởng tiêu chí nghiệm thu.

## 4. Lời miễn và Windows

Mục *Lời miễn* ghi đúng nội dung chủ kho đã cấp và đã sửa điều kiện tác giả, neo H/M của f12. Chưa có comment miễn hợp lệ cho SHA ứng viên tương lai.

Phân loại Windows theo đúng thứ tự ADR-0060 M3:

1. Packet không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`, diff thêm `os.sep` và `sys.platform`.

**Chốt `required` tại bước 2.** `full_mutant_audit` cũng `required` theo M9.

Lời miễn giữ nguyên phân loại. CI Ubuntu của PR vẫn cần đạt. CI hậu merge vẫn chạy, lưu kết quả và xử lý khi đỏ.

## 5. ADR-0069 và bảng lớp

Đã đối chiếu 12 JSON verdict của bốn packet trước và bản chép `so11.md`. Nội dung tách phù hợp Q3.2, Q4.3 và Q4.4. Chưa xác minh timestamp hay trạng thái bị bác trên GitHub do giới hạn ngoại tuyến.

| `class_slug` | Packet trước | Kế thừa | Sau lượt này | Finding mở | Mức |
|---|---:|---:|---:|---|---|
| `do-phu-mau` | 5 | 2 | **3** | f13, f14 | P2 |
| `chung-cu-tai-hien` | 2 | 2 | 2 | — | — |
| `giao-dien-bo-bao` | 2 | 2 | 2 | — | — |
| `bat-bien-treo` | 2 | 2 | 2 | — | — |
| `neo-mien-cong` | 1 | 0 | 0 | — | — |

Năm lớp xuất hiện một lần ở `wp2030-do-lai` khớp dòng 254.

**Tổng cộng 1 lớp mở, 2 biểu hiện.** Cách vá chung là đồng bộ lời khai với phạm vi phép đo thực tế. Phép kiểm đóng lớp cần đối chiếu lại bảng, docstring, 57 phép biến đổi và băm A4.

`do-phu-mau` đạt lần xuất hiện thứ ba sau kế thừa. Theo Q4.2, cần mục sổ `xet_lai_cach_lam` mới neo `dac_ta`, lượt 1 trước khi tiếp tục. Chưa chạm dừng cứng.

## 6. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, cây, kiểm kê, năm ca đích, 57 đột biến, Ruff, doctrine-scan, validator verdict |
| `failed` | f13, f14 |
| `skipped` | Không có phép đo skipped được tính đạt |
| `not_run` | Full suite, full audit, Windows, mount/umount, selftest toàn kho, CI, LIVE và nghiệm thu T có lease |

Môi trường Linux `6.18.44-fc-v5796`, Python 3.11.18/3.12.3/3.13.18. Reviewer GPT-6, `openai_codex / codex_cli / machine`, theo metadata run `98784138c1c24c8eab00d658d54c283a`. Effort phục vụ `KHONG_DO_DUOC`.

Sandbox `workspace-write`. Phép đo `strace` được cấp quyền riêng sau khi sandbox chặn ptrace. Các cây thử nằm trong bản sao Git tại thư mục tạm. Checkout gốc sạch tại hai mốc quan sát, HEAD và tree giữ nguyên. Không commit, ghi GitHub hoặc gọi mạng.

## 7. Bản ghi verdict

Đã xuất hai tệp:

- `/tmp/tmp.IPh8RwulxM/dac_ta-1.json`
- `/tmp/tmp.IPh8RwulxM/dac-ta-luot-1.md`

SHA-256 của JSON là `d4b7adc85ace5a18174a8c57b4590da015017a52d93f3997e76e751e4591f4bd`.

`python3 -B .claude/dev/packet_loop.py kiem-verdict ../dac_ta-1.json` rc 0.

```text
kiem-verdict HỢP LỆ: wp2030-eloop4 dac_ta-1 ket_luan=changes_requested
```

Chưa đủ điều kiện trình chủ kho duyệt băm r1. Hai finding có thể xử lý mà vẫn giữ phạm vi 57 đột biến đã quyết định.

KET_LUAN: changes_requested
