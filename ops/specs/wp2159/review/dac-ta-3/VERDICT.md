## 1. Xác minh đối tượng

| Mục | Giá trị đo |
|---|---|
| `git rev-parse HEAD` | `4028c8154f628e2b6d88bcc6411da3f73304bb9b` (khớp) |
| SHA-256 tệp trên đĩa và `git show HEAD:` | `5084170468f99cf786a277c41755a20433b7fed95275e692126e301f438f3df9` (khớp cả hai) |
| Cây làm việc | sạch |
| `git diff 95a70ab 4028c81 --stat` | chỉ `ops/specs/wp2159-r1.md` (+80/−52) |
| `.claude/dev/` so với base `dca610b` | không đổi, nên số dòng đặc tả trích dẫn đối chiếu được trên HEAD |

Các mốc dòng tôi đã kiểm trên `launcher.py`, đều đúng: `:3565`, `:3591`, `:3605`, `:3681`, `:3694`, `:3713`, `:3716`, `:3727–3749`, `:3759`, `:3769`, `:3870`, `:3967`. Có 0 lời gọi `signal.signal`. Có 4 khối `except KeyboardInterrupt` trong `lenh_run` (3667, 3797, 3837, 3864) và 1 khối trong `tam.go` (2109).

## 2. Đối chiếu lượt trước

| # | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| N6 | `m2-hop-dong-du-phong-mo-ho` | **ĐÃ VÁ THẬT** | M2.1 giờ tạo `ctx` rỗng và gắn `a._tin_hieu` trên MỌI nền trước `return ham(a)`. Mọi chỗ `lenh_run` đọc hay ghi `ctx` (pha `hoan_phat_lai` với `else` kiểm `tin_hieu_cho`=None, `try/finally hoan`, `da_ghi_dang_chay`) đều chạy được với `ctx` rỗng. `_gan_truong_tin_hieu` nhận `None` hoặc rỗng mà không ghi gì. Không có ca nào gọi `lenh_run.__wrapped__` (grep ra 0), nên không có đường nào bỏ qua decorator. A4 có ca vá `_la_posix` và có đột biến "bỏ gắn `ctx` trên nhánh non-POSIX". |
| N7 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | **VÁ SINH LỖI MỚI** | Lỗi được báo đã được vá: B1 giờ gọi `_giet_cay` khi `ctx["p"] is not None`, A2(3) đòi con đã chết, có đột biến "bỏ `_giet_cay` ở nhánh `so is None`". Nhưng bản vá chép sang B1 bước "tự đo `khoa = _khoa_danh_tinh(pid)` nếu `ctx["khoa"] is None`" mà không có điều kiện chặn. Thành ra B1 thừa hưởng lỗ danh tính PID ở F10 dưới đây, vốn đã có ở B2. |
| N8 | `m2-hop-dong-du-phong-mo-ho` | **ĐÃ VÁ THẬT** | Pha phát lại giờ kết thúc sau `_ghi_so` `:3769`. Đọc mã thì `:3754` gỡ `void_reason`, `:3757` gán `failure_class`, `:3760` gán `pid` và `khoa_danh_tinh`, `:3769` ghi xuống đĩa. Vì vậy khi `KeyboardInterrupt` phát lại tới decorator, B2 đọc được sổ `dang_chay` đầy đủ các trường. A2 pha sinh con (1) đòi đủ các trường và đòi không còn `void_reason`. |
| N9 | `m2-hop-dong-du-phong-mo-ho` | **ĐÃ VÁ THẬT** | M1.5 giờ dùng `try/except/else/finally`: chỉ phát lại ở nhánh `else`, nhánh `except` chuyển `tin_hieu_cho` thành `tin_hieu_lap` rồi để ngoại lệ gốc tiếp tục lan. Đường `:3727–3749` (ghi `hong` rồi `raise Chan`) vẫn giữ `Chan(MA_THAM_SO)`. A2 pha sinh con (2) có ca này và có đột biến "phát lại cả khi `_phong` ném `Chan`". |

## 3. Finding mới và còn mở

### F10 — P2 — `du-phong-tu-do-khoa-sau-thu-hoi-pid` (B1 và B2 tự đo khoá danh tính trên một PID có thể đã bị tái dùng)

- **Vị trí:** đặc tả M2.2 B1 (dòng 168–170) và B2 (dòng 174–176). A2 decorator (1) cùng đột biến "bỏ tự đo `_khoa_danh_tinh(pid)` trong decorator khi `khoa` là `None`" (dòng 237) **bắt buộc** hành vi này.
- **Cơ chế, đo trên mã HEAD:**
  - `ctx["khoa"]` vẫn có thể là `None` một cách hợp lệ sau `:3759`, khi `_khoa_danh_tinh(p.pid)` trả `None`.
  - Nếu con đã thoát, lời gọi `p.poll()` ở `:3767` **thu hồi** nó (waitpid). Trên đường `finally:` của `p.wait`, `p.wait()` cũng đã thu hồi. Kể từ lúc đó PID được giải phóng và kernel có thể cấp lại cho một tiến trình khác.
  - Một `KeyboardInterrupt` sau đó lọt tới decorator, ví dụ trong `sandbox.ket_thuc(5)` hoặc `bo_loc.ket_thuc(10)` ở `:3803–3807`, hoặc ở `:3770–3777`. B2 tính `so.get("khoa_danh_tinh")`, ra `None`, rồi tự đo `_khoa_danh_tinh(pid)` ngay **lúc này**. Nếu PID đã bị tái dùng, khoá đo được là khoá của tiến trình lạ, và `_giet_cay` (dòng 1561, so `hien` với `khoa`) sẽ khớp và **giết cây của tiến trình vô can**. B1 cũng vậy.
- **Trái với bất biến hiện có:**
  - Docstring `_khoa_danh_tinh` (`:494–497`) ghi: *"Không có khoá thì tuyệt đối không giết … giết nhầm một tiến trình vô can là hỏng nặng hơn nhiều"*.
  - `_giet_cay` (`:1559`) từ chối khi `khoa is None`.
  - Chính nhánh trong `:3798` truyền `khoa` `None` vào và nhận lại lời từ chối.
  - Kết quả là nhánh dự phòng **kém an toàn hơn** nhánh nó dự phòng cho.
- **Hướng vá (cả lớp, áp cho cả B1 lẫn B2):** chỉ tự đo khi con **chưa bị thu hồi**, tức `ctx["p"] is not None and ctx["p"].returncode is None`. Lúc đó PID vẫn thuộc về ta, kể cả khi con đang là zombie. Khi đã thu hồi, hoặc khi chỉ có `so["pid"]` mà không có đối tượng `Popen`, thì không tự đo: truyền `khoa` `None` vào `_giet_cay` để nó từ chối, và ghi đúng lời từ chối vào `ly_do_dung` hoặc cảnh báo. A2 cần thêm ca "con đã bị thu hồi, `khoa` `None`: KHÔNG tự đo, `_giet_cay` từ chối", kèm đột biến bỏ điều kiện `returncode is None`. Ca "phòng vệ sâu" hiện có (con còn sống) vẫn giữ được, và đột biến cũ vẫn làm nó đỏ.
- **Quét lớp:** đã kiểm mọi chỗ trong đặc tả dùng `_khoa_danh_tinh` hoặc `_giet_cay`. Chỉ có B1 và B2 tự đo; nhánh A và B3 không giết. Phạm vi là hai chỗ.

### F11 — P3 — `giao-dien-helper-moi-chua-khai`

- `_la_posix()` **chưa có** trong `launcher.py` (grep ra 0), trong khi M1.1 và A4 dùng nó như thể đã có sẵn. Đặc tả nên nói rõ đây là hàm mới ở mức mô-đun, để ca A4 vá được qua `patch.object(m, "_la_posix")`.
- M2.3 yêu cầu `tam.chot()` gọi `_gan_truong_tin_hieu(..., ctx)`, nhưng `_TrustTam` (`:2059–2118`) không có tham chiếu nào tới `a` hay `ctx`. Đặc tả chưa nói `ctx` tới `chot()` bằng đường nào, ví dụ `_voi_trust_tam` truyền `getattr(a, "_tin_hieu", None)`, hoặc gán `tam.ctx`.

Hai điểm này không chặn approve.

### Ghi chú (không phải finding: trước đó đã có và ngoài phạm vi)

Ở nhánh `except` `:3727–3749` trên POSIX, nếu `bo_loc.bat_dau()` hoặc `sandbox.bat_dau()` ném `RuntimeError` sau khi `Popen` đã sinh con, con **không bị giết**: `:3728` chỉ giết trên Windows. N9 làm đúng khi không phát lại ở đường này, nhưng câu *"không thể sót con mồ côi"* trong đặc tả chỉ đúng cho nhánh `else`. Nên ghi điều này vào `chua_do_duoc`.

## 4. Bảng lớp

| Mã | class_slug | Mức | Trạng thái |
|---|---|---|---|
| F01 (kế thừa) | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | đóng ở tầng đặc tả |
| N7 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P2 | lỗi báo đã đóng; sinh F10 |
| N6, N8, N9 | `m2-hop-dong-du-phong-mo-ho` | P2/P3/P3 | **đóng** |
| F10 | `du-phong-tu-do-khoa-sau-thu-hoi-pid` | **P2** | **mở** |
| F11 | `giao-dien-helper-moi-chua-khai` | P3 | mở (không chặn) |

**Lưu ý về ADR-0068 Q1 mục 7 (luật ba lượt):** F10 nằm trong hợp đồng dự phòng M2.2, cùng họ với `m2-hop-dong-du-phong-mo-ho`. Tôi không đọc được bảng lớp của lượt 1 (run `65b2c10b`; trong kho không có hồ sơ nào). Nếu phiên điều phối xếp F10 vào `m2-hop-dong-du-phong-mo-ho`, và lớp ấy đã có mặt ở lượt 1, thì đây là lượt thứ ba: phải DỪNG vá và ghi sổ `xet_lai_cach_lam`. Tôi dùng slug mới vì cơ chế khác (an toàn danh tính, không phải hợp đồng mơ hồ). Người điều phối cần đối chiếu lại với verdict lượt 1.

## 5. Phân loại Windows theo ADR-0060 M3, đúng thứ tự

- **Diff của commit đặc tả này** (chỉ có `ops/specs/wp2159-r1.md`):
  - bước 1: không phải làn lưu trữ, không khớp;
  - bước 2: không chạm `.claude/dev/**`, script hay workflow, chỉ có `*.md`, đặc tả không khai `windows: required`, không khớp;
  - bước 3: mọi tệp là `*.md` trong `ops/specs/**`, khớp, nên **`not_required`**.
- **Packet mã tương lai** (write set `.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`):
  - bước 1: không khớp;
  - bước 2: khớp `.claude/dev/**`, nên **`required`**. Ghi `owner_waived` theo chỉ thị miễn K6/K7, không ghi `not_required`. Đặc tả dòng 310–311 ghi đúng như vậy.

KET_LUAN: changes_requested
