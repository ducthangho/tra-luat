## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| f13 · P2 · `do-phu-mau` | **ĐÃ VÁ THẬT** | `check.py` rc 0. Bảng dòng 89–101 đủ E1–E57, mỗi mã xuất hiện đúng một lần. E29, E30, E50 đã được xếp đúng hành vi. Dòng 85 khai rõ giới hạn ngoài A2. |
| f14 · P2 · `do-phu-mau` | **ĐÃ VÁ THẬT** | `check.py` và `extra.py` rc 0. Bốn docstring đã thu hẹp đúng phạm vi quan sát. Bốn phản chứng ngoài A2 vẫn sống đúng như đặc tả khai. |

**Không còn finding P0, P1, P2 hoặc P3 mở.**

## 1. Định danh và phạm vi

| Thuộc tính | Giá trị |
|---|---|
| Packet | `wp2030-eloop4` |
| Revision / generation | 2 / 1 |
| `reviewed_sha` | `393276757138034b90f43f44f33f19f118ee249f` |
| Tree đặc tả | `183f4ae2d6081ed2521af4e8449761522aaa7cf2` |
| B | `0880408e1f24dc91027d0df2446ce6c5e166eb26` |
| Tree kỳ vọng trên B | `8b5851921d9c0f15ec4a42c7bcb9e75ce1222dc0` |
| Review Class | `sensitive`, khớp classifier |
| Write set | `ops/ci_duong_nhanh_test.py` |
| Provider / surface / transport | `openai_codex / codex_cli / machine` |

Checkout được giao vẫn sạch, HEAD và tree không đổi. Toàn bộ phép thử được thực hiện trên bản sao và worktree riêng trong thư mục tạm.

## 2. Bản vá và phạm vi lời hứa

So sánh hai bản vá trên cùng B bằng `git diff` và `python3 -B /tmp/tmp.m2DpwjMPc5/check.py`, rc 0.

Chỉ bốn docstring thay đổi tại `_anh_loi`, `t2030a`, `t2030b`, `t2030c`. Cây cú pháp sau khi bỏ docstring đồng nhất. Tái sử dụng kết quả review hành vi r1, đồng thời chạy lại các phép kiểm bắt buộc.

Đã rà toàn bộ docstring, chú thích, bảng phân loại và 57 phép biến đổi. Không phát hiện lời hứa độ phủ vượt phạm vi chủ kho đã chọn tại A2.

| Phản chứng ngoài A2 | Kết quả tự đo |
|---|---|
| Nghỉ 0,001 giây trước lần gọi thứ năm | Sống, cả năm ca rc 0 |
| Gọi thêm `os.stat` rồi bắt lỗi | Sống, `t20zn` và `t2030c` rc 0 |
| Gọi thêm `boc_os()` không vào khối | Sống, `t2030c` rc 0 |
| Gắn `add_note` vào ngoại lệ | Sống, `t2030a` rc 0 |
| Gọi lại khi đóng thư mục | Bị `t2030a` và `t2030b` giết |
| Nuốt `KeyError` trong khối | Bị `t2030a` giết |

Bốn trường hợp sống đã được nêu tại dòng 85. Chúng nằm ngoài lời hứa A2 và chịu kiểm soát đồng nhất cây của A4.

## 3. Kết quả chạy nhắm đích

Môi trường Linux `6.18.44-fc-v5796`, Python 3.13.18.

Lệnh `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên_đầy_đủ>`.

| Ca | rc | Kết quả |
|---|---:|---|
| `t2030a` | 0 | passed |
| `t2030b` | 0 | passed |
| `t2030c` | 0 | passed |
| `t20zn` | 0 | passed |
| `t98b` | 0 | passed |

Ba ca mới cũng đạt trên Python 3.11 và 3.12.

Bộ chạy `/tmp/tmp.m2DpwjMPc5/run.py` đối chiếu tên và ca đích với A2, chạy nền rồi gọi `chay_mot_dot_bien` cho từng biến thể. Rc tổng 0.

| Ca đích | Bị giết | Sống |
|---|---:|---:|
| `t2030a` | 30 | 0 |
| `t2030b` | 1 | 0 |
| `t2030c` | 26 | 0 |
| **Tổng** | **57** | **0** |

Các đột biến trả rc 3 đúng ca đích. Không phát hiện đỏ oan hoặc xanh giả trên bản vá ghim trong phạm vi nghiệm thu.

Đo riêng cây nhỏ bằng `small.py` xác nhận 15 lời gọi qua hàm thử lại, 9 lần đọc và 4 lần đóng, tổng 28. Lưới `t2030a` có 1.127.376 ô trên máy đo.

## 4. Băm, cây và số liệu

Các SHA-256 khớp đặc tả.

| Hiện vật | SHA-256 |
|---|---|
| Đặc tả r2 | `c0dcccc20e281d85061924a5b9dc0aed614e341d8548836a04d258356e0de2d6` |
| Bản vá | `5fe520b80493e2ba8778210047a1c1835b56deb84726c1441273865b7489110e` |
| Dòng đổi | `f61a2b7b145640f2d981b1fe85e0fad869c7992efae8f804853abdc945b14923` |

| Phép kiểm | Kết quả |
|---|---|
| `git apply --3way --index` trên hai nền | rc 0, không xung đột, cùng băm dòng đổi |
| Tree trên nền `2856e874…` | `f90489b86afbd00a7847c0be05892a7bd6d278f1` |
| `git diff --cached --numstat` | +364/-1, đúng một tệp |
| `git diff --cached --check` | rc 0 |
| `python3 -m ruff check --no-cache --select F` | rc 0 trên B và bản thử |
| `loi_ruff_ci()` | `([], 3)` |
| `doctrine-scan --root .` | rc 0, sạch 21 tệp |
| Số dòng | 6.567 → 6.930 |
| Kiểm kê ca | 148 → 151 |
| Kiểm kê đột biến | 688 → 745 |

Blob B, băm r1, băm `wp2030-eloop3` r3 và OID LAND của ADR-0053/0055 đều khớp dữ liệu Git được cấp.

**Đối chiếu nhật ký lịch sử**

- 104 lượt đỏ, phân bố 69/60/69 dòng, 54 lượt mất errno, đường lỗi 21–40 mắt.
- Bản mốc đỏ 10/10, tám lượt ghi ELOOP trực tiếp, tối thiểu 181 mount.
- Bản thử đạt 30/30, tối thiểu 340 mount.
- `ca.txt` đủ 151 tên ca, toàn bộ rc 0.
- Nhật ký bổ sung ghi 98 đột biến bị giết và `next_lai` sống.
- Các số 0,81/0,83 giây và 65.825/65.845 lời gọi hệ thống khớp hiện vật lưu.

Không chạy lại mount, umount, toàn bộ 151 ca hay toàn bộ 745 đột biến. Các số liệu thời gian lịch sử không được coi là phép đo mới của lượt này.

## 5. Lời miễn và Windows

Mục *Lời miễn* tại dòng 210–218 phù hợp chỉ thị được cấp và ADR-0060.

Phân loại theo đúng thứ tự M3:

1. Không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`, diff có thêm `os.sep` và `sys.platform`.

**Chốt `required` tại bước 2.** `full_mutant_audit` cũng `required` theo M9.

Lời miễn giữ nguyên phân loại. Chưa có H và `merge_commit` để xác lập miễn cổng tương ứng. CI Ubuntu của PR vẫn bắt buộc. CI hậu merge vẫn chạy, lưu kết quả và xử lý khi đỏ.

## 6. ADR-0069 và bảng lớp

Đã tính lại từ 13 bản ghi verdict của năm packet và đối chiếu hai bản chép sổ được cấp.

Việc tách `wp2030-eloop3` phù hợp Q3.2, Q4.3 và Q4.4. Sổ `so12.md` có đúng neo `lop=do-phu-mau loai=dac_ta luot=1`.

| `class_slug` | Packet trước | Kế thừa | Sau lượt 1 | Sau lượt 2 |
|---|---:|---:|---:|---:|
| `do-phu-mau` | 5 | 2 | 3 | 3 |
| `chung-cu-tai-hien` | 2 | 2 | 2 | 2 |
| `giao-dien-bo-bao` | 2 | 2 | 2 | 2 |
| `bat-bien-treo` | 2 | 2 | 2 | 2 |

`neo-mien-cong` xuất hiện một lần ở packet trước nên không kế thừa.

### Bảng lớp verdict lượt 2

| `class_slug` | Nguồn | Biểu hiện | Trạng thái | Mức mở cao nhất | Phép kiểm đóng |
|---|---|---|---|---|---|
| `do-phu-mau` | Lượt 1, `7b6cdbae…` | f13, f14 | ĐÃ VÁ THẬT | Không | Đối chiếu bảng A2, AST, docstring, 57 đột biến và phản chứng ngoài bảng |

- Lớp mở 0, biểu hiện mở 0.
- Hội tụ 1/1 lớp, tương ứng 100%.
- Lượt approve không tăng số lần xuất hiện lớp.

## 7. Evidence và giới hạn

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Năm ca đích, 57 đột biến, AST, băm, phạm vi, Ruff, doctrine, kiểm kê và đối chiếu lịch sử |
| `failed` | Không |
| `skipped` | Không có ca được giao bị skip |
| `not_run` | Full suite, full mutant audit, Windows, CI, LIVE, mount/umount, selftest toàn hệ thống |

Không xác minh trực tuyến `created_at`, `updated_at` hoặc tình trạng bị bác của các comment sổ. Không gọi mạng theo chỉ thị. Model/effort thực phục vụ chưa được xác minh qua receipt launcher.

Đã xuất và đọc lại `verdict_lop.v1` tại:

`/tmp/tmp.m2DpwjMPc5/dac_ta-2.json`

**Đề nghị trình chủ kho duyệt băm r2.** Verdict này chỉ áp dụng cho đặc tả trên SHA đã giao, chưa cấp lease hoặc quyền thi công.

KET_LUAN: approve
