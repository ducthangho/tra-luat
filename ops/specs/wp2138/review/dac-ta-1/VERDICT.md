**Review đặc tả wp2138 r1, lượt 1. Kết luận: `changes_requested`, còn 2 finding P2 mở.** Tôi chỉ đọc, không sửa tệp nào, không gọi mạng, không chạy selftest hay bộ nặng.

## 1. Mốc tự đo

| Kiểm | Kết quả |
|---|---|
| `HEAD` | `d71004272c5849885561c8d202f76cf9886a5f23`, khớp T; cha duy nhất là `19a0f30…` = B |
| `tree` | `4d84394e26f59ca9af75cebaaf33d45079657cf5`, khớp |
| `git status --porcelain` | rỗng (sạch) |
| `git diff --check B T` | `rc=0` |
| Diff B→T | đúng 1 tệp thêm mới, `ops/specs/wp2138-r1.md`, +86 dòng, mode `100644` |
| EOL | 0 ký tự CR, chỉ có LF |
| `sha256` (đĩa và blob tại T) | `948118b2…4454`, cả hai khớp |
| `adr-song --root .` | `rc=0`, sạch: 72 ADR, 72 dòng §20 |
| `doctrine-scan --root .` | `rc=0`, sạch: 21 tệp, 0 chỗ chép doctrine |
| Tiêu đề H1 | `# wp2138 r1 — Thay assert trần…`, đạt |
| `ADR-0055@d2e3052…` | phép 1 `rc=0`; phép 2 `rc=128` (khác 0); phép 3 `rc=0`; clone không shallow. Cả ba đạt |
| `ADR-0053@8ab1007…` | phép 1 `rc=0`; phép 2 `rc=128`; phép 3 `rc=0`. Cả ba đạt |
| `tran_dung_som: ADR-0069` | có |
| `dieu_kien_merge:` | không có |
| Số trần `ADR-0053` | không chép lại; chỉ ghi ước lượng "1 tệp, +1/-1" |

Giới hạn: không được gọi mạng nên không fetch được. Phép 3 đo trên `origin/master` cục bộ, ref này đang bằng B, chưa phải "ref vừa fetch".

## 2. Đối chiếu với `.claude/dev/launcher_test.py` tại T

- `bang(dieu_kien, thong_diep)` nằm ở dòng 213, ném `TinHieuChotCa(AssertionError)` (dòng 208). Không có `def chot(`. Đặc tả nói đúng.
- `r1122_khong_assert_tran_trong_ca` nằm ở dòng 11834. Ca này quét AST, nhưng **chỉ quét thân các hàm có `@ca`**. Danh sách cho phép phải bằng đúng tập ca vi phạm.
- `r2118_run_bam` có `def` ở dòng **18725**. Dòng 18730 là `assert len(b) == size`, và đây là chỗ duy nhất chuỗi này xuất hiện trong tệp. Có đúng 6 ca `r2118_*`, khớp A1.2.
- `cham_mot_ca` (dòng 242) chỉ tính `TinHieuChotCa` là giết. Một `AssertionError` trần bị tính là `loi`, tức tín dụng giả.
- Theo AST: `_r2118_run` (dòng 18592–18692) là **hàm phụ trợ duy nhất không có `@ca` trong cả tệp mà vẫn chứa `assert` trần**. Có hai chỗ: dòng 18658 so byte log, dòng 18689 so `rc` của `status`. Hàm này cũng do #2118 đưa vào, và cả 6 ca `r2118_*` đều gọi nó.
- `launcher-windows.yml` có hai bước gate: dòng 103 chạy `launcher_test.py`, dòng 106 chạy `launcher_test.py --dot-bien`. Có 4 đột biến nhắm vào `run_bam` (dòng 18769–18772).

## 3. Bảng lớp (`ADR-0068` Q1)

| ID | class_slug | Mức | Số chỗ | Trạng thái |
|---|---|---|---|---|
| F1 | `lop-assert-tran-r2118-chua-quet-het` | P2 | 3 (18730, 18658, 18689) | mở |
| F2 | `nghiem-thu-thieu-buoc-dot-bien-workflow` | P2 | 1 (A1 so với workflow dòng 106) | mở |
| F3 | `vi-tri-dong-lech-def-va-assert` | P3 | 2 (đặc tả dòng 45 và 52) | mở |
| F4 | `m3-chua-khai-phan-loai-packet-ma` | P3 | 1 (mục `pham_vi_e`) | mở |

### F1 (P2): `lop-assert-tran-r2118-chua-quet-het`

**Vấn đề.** Lỗi gốc là #2118 dùng `assert` trần trong khi bộ chấm chỉ tính `TinHieuChotCa`. Lớp lỗi này có 3 chỗ: 18730 (trong ca) và 18658, 18689 (trong `_r2118_run`). Đặc tả chỉ vá chỗ mà `r1122` nhìn thấy. A1.3 còn cấm diff đụng tới chỗ nào khác, và đặc tả không ghi lý do cơ chế cho việc vá riêng một biểu hiện. Điều này trái `ADR-0068` Q1 mục 5.

**Hậu quả.** Đột biến nào chỉ bị bắt ở phép so byte log (dòng 18658) sẽ ra `AssertionError`. `cham_mot_ca` xếp nó vào `loi`, tức tín dụng giả, và bước `--dot-bien` có thể đỏ. Đột biến `dung_bam` (dòng 18771) cắt luồng ghi, nên có thể chết đúng ở chỗ đó. Tôi chưa chạy để kiểm.

**Cách sửa.** Chọn một trong hai:
- Đưa cả 3 chỗ vào mục tiêu. Khi đó chỉnh A1.3 và mức ước lượng thành +3/-3.
- Hoặc ghi lý do cơ chế vì sao 2 chỗ trong hàm phụ trợ không thuộc lớp, kèm phép đo chứng minh.

### F2 (P2): `nghiem-thu-thieu-buoc-dot-bien-workflow`

**Vấn đề.** `objective` khai "để … `launcher-windows.yml` đạt lại", nhưng workflow ấy có bước thứ hai `--dot-bien`. Trong run 52429116601, bước đầu đã đỏ, nên trạng thái của `--dot-bien` trên B chưa đo. A1 và A2 không đòi đo bước này, kể cả chỉ cho các đột biến `r2118_*`. `chua_do_duoc` cũng không liệt kê nó.

**Cách sửa.** Thêm vào A1 phép đo `--dot-bien` cho các đột biến `r2118_*` trên cả B và T. Nếu không đo được thì ghi nó vào `chua_do_duoc` và thu hẹp `objective` lại.

### F3 (P3): `vi-tri-dong-lech-def-va-assert`

Đặc tả viết "`def r2118_run_bam()` tại `:18730`". Thực tế `def` ở 18725, còn 18730 là dòng `assert`. Nên ghi rõ hai số này.

### F4 (P3): `m3-chua-khai-phan-loai-packet-ma`

Đặc tả chỉ ghi miễn `K6`, chưa ghi kết quả phân loại theo M3. Nên ghi thẳng "M3: `required` (bước 2), miễn theo K6 của mục 0" để lời miễn có đối tượng rõ ràng.

## 4. Phân loại Windows theo đúng thứ tự `ADR-0060` M3

- **Diff đặc tả (B→T):** bước 1 không khớp, vì đây không phải làn lưu trữ. Bước 2 không khớp: diff không chạm đường dẫn nào trong danh sách, và tệp `*.md` không bị xét theo từ khoá. Bước 3 khớp: tệp là `*.md` nằm trong `ops/specs/**`. Kết luận: **`not_required`**.
- **Packet mã tương lai:** bước 1 không khớp. Bước 2 khớp vì diff chạm `.claude/dev/**`. Kết luận: **`required`**. Lời miễn `K6` chỉ có hiệu lực khi đã được ghi và đọc lại, neo đúng SHA của PR. Reviewer không hạ mức này.

## 5. Tổng kết mức độ mở

P0: 0 · P1: 0 · **P2: 2 (F1, F2)** · P3: 2 (F3, F4). Vì còn P2 mở nên không approve.

KET_LUAN: changes_requested
