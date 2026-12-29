## 1. Xác minh đối tượng
- `git rev-parse HEAD` cho `b020476bfe72da70f3248519411c956835ce6dc2`, khớp với SHA được giao.
- `sha256sum ops/specs/wp2159-r1.md` cho `4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`, khớp.
- Diff `4028c81..b020476` chỉ sửa đúng một tệp `ops/specs/wp2159-r1.md`: thêm 51 dòng, xoá 28 dòng.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

| Mã | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F10 | `du-phong-tu-do-khoa-sau-thu-hoi-pid` (P2) | **ĐÃ VÁ THẬT** | (1) M2.2 có thêm một quy tắc chung cho B1 và B2: chỉ tự đo khoá khi `khoa is None` và `ctx["p"] is not None and ctx["p"].returncode is None`. Nếu con đã bị thu hồi thì truyền `khoa = None`. (2) Đối chiếu mã: `_giet_cay` ở `launcher.py:1559-1560` trả `KetGiet(False, False, "tu choi giet: khong co khoa danh tinh", tu_choi=True)` khi `khoa is None`. Chuỗi này trùng từng ký tự với chuỗi mà ca A2(4) đòi. Docstring của `_khoa_danh_tinh` (`:494-497`) đúng bất biến "không có khoá thì không giết". (3) B1 nay lấy `ctx["khoa"]` trước rồi mới tính chuyện tự đo, có điều kiện. B2 ưu tiên `ctx["khoa"]`, sau đó đến `so.get("khoa_danh_tinh")`, cuối cùng mới tự đo có điều kiện. Ca `ctx["p"] is None` mà sổ có `pid` (B2) không bao giờ tự đo, vì vế `ctx["p"] is not None` chặn lại. Ca này đúng là PID không còn tay cầm `Popen` nên không chứng minh được quyền sở hữu, chặn là đúng. (4) Điều kiện `returncode is None` đủ chứng minh PID còn thuộc về ta: chỉ `Popen.poll/wait` thu hồi con, nên con chưa bị thu hồi thì dù đã thành zombie vẫn giữ PID. (5) A2 có ca (4) cho cả B1 lẫn B2, kèm đột biến "bỏ điều kiện `returncode is None`". Ca 1 và ca 3 của A2 đã được siết thành "con chưa thu hồi", nên không mâu thuẫn với ca 4. Không sinh lỗi mới. |
| F11 | `giao-dien-helper-moi-chua-khai` (P3) | **ĐÃ VÁ THẬT** | (1) M1.1 khai `_la_posix() -> bool` là hàm mức mô-đun. `grep` trên HEAD cho 0 lần xuất hiện trong `launcher.py` và `launcher_test.py`, tức đây đúng là hàm mới, không đụng tên có sẵn. A4 dùng `patch.object(m, "_la_posix", ...)`, khớp với cách khai. (2) Đường truyền ngữ cảnh khớp mã thật. `_TrustTam` (`:2059`) không có `__slots__`, nên gắn thêm `a.trust_tam._tin_hieu` được. `a.trust_tam = _TrustTam(...)` nằm ở `_voi_trust_tam`, khoảng dòng 2129-2130. `chot()` nằm khoảng dòng 2115-2118 và có `_ghi_so(self.luot[0], {**so, **self.so}, ...)`. `getattr(self, "_tin_hieu", None)` an toàn cả khi `_voi_trust_tam` trả sớm ở nhánh `ly_do is None`. Còn một điểm câu chữ nhỏ, ghi ở N10 bên dưới. |
| Ghi chú `:3727-3749` | (ngoài phạm vi) | Đã ghi nhận | Mã ở `:3727-3729` chỉ giết con khi `platform.system() == "Windows"`. Câu thêm vào `chua_do_duoc` mô tả đúng chuyện đó. |

Quét nhanh hồi quy trên các mục đã đóng (N1–N9, F1–F9): diff lượt này chỉ đụng M1.1, câu chữ của M1.5, M2.1, M2.2 B1/B2, A2, A4, con số ước lượng (350 lên 355 dòng) và `chua_do_duoc`. Các tham chiếu dòng `:3591` (`_ghi_so` đầu tiên) và `:3716` (`_phong`) vẫn đúng trên HEAD. Câu chữ mới của M1.5 vẫn giữ hợp đồng `else`/`except` cũ. Không thấy hồi quy.

## 3. Finding mới
- **N10** (`ghi-bu-tam-chot-dict-tam-thoi`, **P3**): M2.1 viết `_gan_truong_tin_hieu({**so, **self.so}, ...)` "trước `_ghi_so`". Đọc theo nghĩa đen thì helper sửa một dict tạm, còn `_ghi_so` lại nhận một dict mới dựng, nên các trường `tin_hieu_*` có thể mất ở đường ghi bù. Câu nên nói rõ: dựng `ban_ghi = {**so, **self.so}` một lần, gọi helper trên chính dict đó, rồi truyền đúng dict ấy vào `_ghi_so`. Không chặn approve: A3(2) đòi `tin_hieu_lap == 1` qua đường `tam.chot()` và có đột biến "bỏ ghi `tin_hieu_lap`", nên cách cài sai sẽ đỏ ngay.
- Ghi chú, không tính là finding: theo F10, ở B1, con đã bị thu hồi mà vẫn thiếu khoá thì `_giet_cay` từ chối. Khi đó cháu cùng nhóm tiến trình có thể còn sống. Đây là đánh đổi an toàn đúng với doctrine "giết nhầm tệ hơn để sống thừa", và giống hệt hành vi sẵn có khi `khoa_thieu_ly_do = "con da thoat truoc khi lay duoc khoa"` (`:3758-3762`).

## 4. Bảng tổng hợp lớp lỗi

| Mã | class_slug | Mức | Trạng thái |
|---|---|---|---|
| N1–N5 | (lượt 1) | — | đóng (lượt 2) |
| N6–N9 | (lượt 2) | — | đóng (lượt 3) |
| F10 | `du-phong-tu-do-khoa-sau-thu-hoi-pid` | P2 | **đóng** |
| F11 | `giao-dien-helper-moi-chua-khai` | P3 | **đóng** |
| N10 | `ghi-bu-tam-chot-dict-tam-thoi` | P3 | mở, không chặn |

Đếm lớp còn mở: P0 = 0, P1 = 0, P2 = 0, P3 = 1.

## 5. Phân loại Windows theo ADR-0060 M3
Xét theo đúng thứ tự, dừng ở bước đầu tiên khớp.
- **Commit đặc tả này** (diff chỉ có `ops/specs/wp2159-r1.md`):
  - Bước 1: không phải làn lưu trữ, không khớp.
  - Bước 2: diff không chạm `.claude/dev/**`, không có script hay workflow nào. Dòng `platform`/`os.name` chỉ nằm trong `*.md`, mà bước 2 không xét `*.md`. Đặc tả không khai `windows: required` cho chính nó. Không khớp.
  - Bước 3: mọi tệp đều là `*.md` dưới `ops/specs/**`, nên kết luận là **`not_required`**.
- **Packet thi công sau này** (sẽ sửa `.claude/dev/launcher.py` và `launcher_test.py`): bước 2 khớp `.claude/dev/**`, nên là **`required`**. Đặc tả đã ghi đúng: chủ kho miễn đo Windows nên ghi `owner_waived`, không ghi `not_required`.

**Tóm lại:** F10 và F11 đều đã vá thật, không sinh lỗi mới. Còn mở đúng một P3 (N10), không chặn approve.

KET_LUAN: approve
