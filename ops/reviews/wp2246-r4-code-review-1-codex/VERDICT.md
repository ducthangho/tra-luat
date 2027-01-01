# Verdict wp2246 r4 — `approve`

**0 P0, 0 P1, 0 P2, 1 P3 mở.** Ba phản chứng M01, M02 và F01 đều đã được khắc phục. Tôi phát hiện thêm một trường hợp rò tệp tạm, chưa thấy ảnh hưởng đến kết quả chấm đột biến.

Đã ghi [ket-qua.json](F:/tl-win/session_015Gtxrc8QRTPAKLNxuzaxUG/wp2246/runs/9ae68bcd/ket-qua.json) đúng 12 khóa của `verdict_lop.v1`.

- `kiem-verdict` trả **rc 0 — HỢP LỆ**.
- SHA-256 của JSON là `14fd64aba787d2eb2f085ba85eb94b39ff68cdcfaec6dd7b15c9842e0f32b535`.

## 1. Đối tượng review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Packet | `wp2246`, revision 4, generation 1 |
| Review Class | `sensitive` |
| Reviewed SHA | `711721be90375a481189d1df3c73f02c9d2927ea` |
| Tree | `6bdbfe044bcdb68c378f2256c05d44f046dd8690` |
| Base | `5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef` |
| Blob | `3407cbe02b41a0337756682dd8d98c431e7ba43e` |
| Write set | `.claude/dev/packet_loop_test.py`, +379/−12 |
| Spec SHA-256 | `b8a47605d957bccb70de5c0c2ea3ee760b51c0d21245d2a1bb6f8f676e98fe35` |

Đã đọc toàn bộ diff, các hàm được giao và bảng đột biến liên quan. HEAD, tree, index và trạng thái checkout đầu/cuối khớp, không có thay đổi quan sát được.

## 2. Đối chiếu M01, M02, F01

| Finding | Kết luận | Bằng chứng tự đo trên Windows |
|---|---|---|
| M01 | **ĐÃ VÁ THẬT** | Làm rỗng `launcher.py` ở G hoặc M₂ đều ra `TIN_DUNG_GIA`. B02 sạch vẫn `GIET`. |
| M02 | **ĐÃ VÁ THẬT** | Giữ dấu nhưng thay `raise OSError` bằng kết quả giả. CLI vẫn trả 12, nhưng `gd2065_kep_mgm` bắt đúng hậu quả bị thiếu ở `git_con_mot_lan`, `doc_tep_mot_lan` và `doc_tep_keo_dai`. |
| F01 | **ĐÃ VÁ THẬT** | Hàng sạch trả đúng khóa với `None` được nhận. Bỏ khóa hoặc thêm khóa đều bị `ChotB4` bác. |

Riêng M01, kích thước `launcher.py` quan sát được ở hai lượt đối chứng là `454465/454465` khi sạch, `0` khi hỏng tại G và `454465/0` khi hỏng tại M₂.

## 3. Finding mới

### M05 — P3 — Rò `doctor.json` sau lượt chạy bộ gốc

**Class slug** `guard-temporary-file-leak`

**Vị trí** [packet_loop_test.py](F:/tl-win/session_015Gtxrc8QRTPAKLNxuzaxUG/wp2246/ma2/.claude/dev/packet_loop_test.py), dòng 136–148, 9396–9408 và 21870–21910.

**Vấn đề.** `_gd_nap_goc()` tạo module mới với `_ANH_SACH` riêng. Khi lượt G cần gọi CLI, `anh_doctor()` tạo thư mục `tl-doctor-*` trực tiếp dưới `TEMP`. Thư mục này nằm ngoài phạm vi tự dọn của `_gd_ban_test`.

**Tái hiện đã chạy** bằng [guard.py](F:/tl-win/session_015Gtxrc8QRTPAKLNxuzaxUG/wp2246/rvm46/guard.py) trên bản sao đúng blob.

1. Tạo ảnh doctor của module ban đầu.
2. Nạp bộ gốc bằng `_gd_nap_goc()`.
3. Chạy `_gd_ban_test(o, True, T.CANONICAL, "gd2065_kep_mgm")`.
4. Thu hồi module, chạy `gc.collect()` rồi kiểm lại thư mục tạm.

Kết quả trọn 14 hàng xanh, `rc=0`, trả `None`. Sau khi tiến trình kết thúc vẫn còn hai tệp.

| Tệp | Kích thước |
|---|---:|
| `tl-doctor-1nxbxrt5/doctor.json` — ảnh ban đầu | 70 byte |
| `tl-doctor-l0hpi_cy/doctor.json` — ảnh mới của G | 70 byte |

Các thư mục `k-*`, `h-*` thuộc lượt đo đã được dọn. `sys.path` và môi trường được hoàn nguyên. Hiện tượng cũng tái hiện khi cô lập hai hàng cuối.

**Gợi ý vá.** Quản lý vòng đời ảnh doctor do module mới tạo trong phạm vi `_gd_ban_test`, hoặc cấp cho nó thư mục tạm thuộc lượt chạy. Dọn trong `finally`, giữ nguyên ảnh đã tồn tại của bên gọi.

**Phép kiểm đóng.** So danh sách và nội dung `tl-doctor-*` trước/sau hai lượt G liên tiếp, cả khi xanh và khi ném ngoại lệ. Không được phát sinh thư mục tồn dư hoặc xóa nhầm ảnh của module ngoài. Cần giữ nguyên cơ chế làm mới ảnh hết tuổi.

Xếp P3 vì đã chứng minh rò tệp, chưa chứng minh sai kết quả `GIET`.

## 4. Bảng lớp

Nguồn lượt mã `ma-1`, SHA `711721be90375a481189d1df3c73f02c9d2927ea`.

| Class slug | Finding | Mức mở | Trạng thái | Phép kiểm |
|---|---|---|---|---|
| `clamp-companion-copy-integrity` | M01 | — | Đóng đối chiếu | Sai byte tại G/M₂ và B02 sạch |
| `guard-clamp-test-coverage` | M02, F01 | — | Đóng đối chiếu | Giữ dấu bỏ lỗi, thiếu/thừa khóa |
| `guard-temporary-file-leak` | M05 | P3 | Mở | Kiểm vòng đời ảnh doctor của bộ mới nạp |

Tổng cộng **1 lớp mở, 1 biểu hiện mở**. JSON chỉ ghi lớp mở của lượt mã đầu tiên và giữ `doi_chieu: []` theo ADR-0069 Q5.

## 5. Bằng chứng tự đo

Môi trường Windows, Python 3.12.10, Git 2.56.0.windows.4, `-B`, `PYTHONUTF8=1`, `TEMP` và `TMP` trong `rvm46`. Các lệnh chạy tuần tự.

| Phép đo | RC | Kết quả |
|---|---:|---|
| `git diff --check HEAD^ HEAD` | 0 | Đạt |
| `nghiem_thu.py blob` | 0 | Blob và tree dựng độc lập khớp H |
| A2, `duong.py` chia năm phần từ NT | 0 từng phần | **44/44** |
| A3, `ntwrap.py bien k 5`, k từ 0 đến 4 | 0 từng phần | **25/25 GIET** |
| `products.py` qua `packet_loop_test_manh.chay` | 0 | **4/4** đột biến sản phẩm, mỗi đột biến giữ ba đối chứng xanh |
| `sweep.py` và `guard.py` | 0 | 39 ca qua `chay_suite`, ca `gd2065_kep_mgm` còn lại xanh đủ 14 hàng qua bộ gốc |
| Kiểm mỏ neo | 0 | 2.508 cặp thay thế của 2.459 đột biến khớp đúng một chỗ |
| `pha_thu.py` E1 và phản chứng F01 | 0 | Bắt được sai lệch |
| `pha_nghiem_thu.py` với `neo_trung`, `dich_sai`, `ca_trao` | 0 | Cả ba làm phép nghiệm thu bên trong đỏ đúng chỗ |
| Ruff 0.17.8 `check --no-cache --select F` | 1/1 | B và H cùng 13 lỗi nền |
| So đa tập Ruff sau khi bỏ số dòng | 0 | Không thêm hoặc bớt lỗi |
| `packet_loop.py kiem-verdict ket-qua.json` | 0 | HỢP LỆ |

Đối chiếu thân `_chay_mot_luot` với `chay_suite` cũ cũng xác nhận không có thay đổi ngoài ba chỉnh sửa dự kiến.

## 6. Giới hạn và phần chưa đo

- **KHÔNG ĐO ĐƯỢC** toàn bộ A4 trên Windows. `NT dot_bien 0 30` bị ngắt ở ngưỡng thời gian 262 giây trong lượt nền, rc 1. Đã chạy riêng bốn đột biến sản phẩm. Chưa chạy đủ 26 đột biến giàn.
- **KHÔNG ĐO ĐƯỢC** kết quả `NT ca` nguyên khối. Đã đo đủ 40 tên ca theo các lượt tách nêu trên.
- Các lần thử đầu thiếu dữ liệu fixture hoặc chọn nhầm hàm đăng ký đã được chạy lại đúng cách và loại khỏi bằng chứng đạt.
- Đã kiểm băm báo cáo Linux và xác nhận báo cáo chứa đủ 30 tên đột biến riêng biệt. Đây là bằng chứng được cung cấp, không phải phép tự chạy Linux.
- `not_run` gồm toàn bộ 80 biến thể `pha_thu.py`, `full_mutant_audit`, CI và phép đo hậu merge. Không truy cập mạng.
- F10 ngoài phạm vi lượt này theo assignment. Không xác minh lại lease qua GitHub. Git từ chối kiểm tra trạng thái repo `ws` do khác chủ sở hữu, nhưng tệp đặc tả được đọc trực tiếp và khớp băm đã giao.
- Reviewer thực tế là `openai_codex / codex_cli / machine`, họ `openai`, run `9ae68bcd58e541e0a96bd7edbb5bb95b`, sandbox `workspace-write`. Model và effort phục vụ theo receipt terminal **KHÔNG ĐO ĐƯỢC** khi phiên còn chạy.

## 7. Chốt Windows và kết luận

Theo ADR-0060 M3, bước 1 không khớp vì đây là thay đổi mã. Bước 2 khớp cả đường dẫn `.claude/dev/**` và khai báo `windows: required` trong đặc tả. Dừng tại bước 2.

**Windows = `required`.** Lời miễn của chủ kho không thay đổi phân loại này.

Đủ điều kiện `approve` về severity của lượt review mã. M05 vẫn mở và cần xử lý theo quy định P3 trước merge. Verdict này không cấp quyền merge hoặc land.

KET_LUAN: approve
