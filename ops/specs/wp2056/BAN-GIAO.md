# Bàn giao wp2056 cho phiên Agy (27-12-2026, 23:25 giờ Việt Nam)

Vai: **Agy (Antigravity) là Executor, kiêm điều phối ở máy; Codex là Reviewer độc lập.** Agy không tự review, không tự duyệt, không merge khi chủ kho chưa duyệt đúng SHA.
Trả lời chủ kho bằng tiếng Việt, mọi mốc giờ theo giờ Việt Nam (UTC+7). Hiện vật trong kho ghi giờ UTC.

## Đang ở đâu

- Packet [#2056](https://github.com/ducthangho/tra-luat/issues/2056): bộ kiểm `ops/don_rac_test.py` chạy được trên Windows, và `ops/don_rac.py` gỡ được clone có tệp chỉ đọc. Gộp #1962 (dừng ở r4) và #2039. Write set đúng hai tệp ấy.
- Đặc tả r2: `ops/specs/wp2056-r2.md` (sha256 `67f17f2ab04f0ef63f8907d6e58db1d260d25949ea22298babc254ca4dff8050`), bản vá `ops/specs/wp2056/noi-dung-r2.patch` (+391 dòng). **Chưa được duyệt.** Chưa có lease, chưa sửa hai tệp mã trên nhánh, chưa có PR.
- Đo r2: ASUS 99/99 ca (`windows-asus-r2.txt`); Linux các ca liên quan, 11 đột biến mới và đo tay 17/17 đạt. Bộ đầy đủ Linux (99 ca, 257 đột biến) CHƯA chạy trên r2.
- Review: lượt 1 trên r1 `changes_requested` (`review/dac-ta-1/VERDICT.md`, F01 tới F05). Lời gọi Codex thứ nhất trên r2 bị bộ lọc nội dung cắt, không có verdict; [ghi chú trên Issue](https://github.com/ducthangho/tra-luat/issues/2056#issuecomment-8124932196), dữ liệu dở ở `review/dac-ta-2-do-dang/`.

## Việc phải làm ngay: r3

1. Sửa F03 trong `x20`: sự kiện `subprocess.Popen` mang cả `executable` (phần tử 0) và `args` (phần tử 1). Sổ `SO_PHONG` phải ghi cả hai; chốt trước dấu đòi CẢ HAI thuộc danh sách cho phép (`sys.executable`, `GIT_THAT`). Trên Windows `executable` có thể là `None`: khi ấy chỉ xét `args`. Phần tự kiểm tên trần của ca đang so `["subprocess.Popen", x]`, sửa cho khớp dạng sổ mới.
2. Thêm phép ấy vào `do-tay.py` (thành 18/18): chèn trước dấu thiếu một `subprocess.run([sys.executable, "-c", "pass"], executable=<lệnh la/gh của ca>)`; `x20` phải đỏ mã 3 ở `gọi lệnh ngoài danh sách`. Mẫu của Codex: `review/dac-ta-2-do-dang/x20-thu.py`.
3. Tạo `wp2056-r3.md` và `noi-dung-r3.patch` (nền B giữ hai blob ghi trong đặc tả); cập nhật G3, A1, A2, băm, số dòng, `hinh_dang_ke_thua`, `chua_do_duoc`. Đừng sửa r1, r2 và các tệp chứng cứ cũ. Trần kích thước `sensitive`: 450 dòng thêm.
4. Chạy: ruff bản CI ghim (`python3 -m ruff check --no-cache --select F`), `git diff --check`, `do-tay.py`, bộ kiểm đầy đủ trên Linux (chia mảnh bằng `manh.py` trong gói), rồi A3 trên ASUS (khuôn `do.ps1` và `kc.py` trong gói; sửa SID, thư mục, băm trước khi dùng).
5. Commit ở máy, rồi mới gọi Codex.

## Review bằng Codex

- Dùng `.claude/dev/launcher.py run`, cú pháp ở `.agents/skills/cross-review/SKILL.md`; phiên mới, chỉ đọc, đúng SHA. Prompt mẫu: `P56-2.md` trong gói (đổi r2 thành r3, lượt vẫn là `luot` 2 vì lời gọi bị cắt không thành lượt; `doi_chieu` với `verdict_lop/dac_ta-1.json`).
- Để không bị cắt lần nữa: giao reviewer CHẠY các phép có sẵn (`do-tay.py`, đột biến trong bộ kiểm) và đọc mã; hướng thử mới thì MÔ TẢ BẰNG LỜI, Executor viết thành phép đo. Yêu cầu ghi `VERDICT.md` sớm và ghi dần.
- Mỗi lượt có verdict: lưu `review/dac-ta-<n>/VERDICT.md` và `review/verdict_lop/dac_ta-<n>.json`, chạy `packet_loop.py kiem-verdict`, đăng bản chiếu lên #2056.

## Trần còn lại (ADR-0069)

- Đặc tả: r3 là revision thứ ba, bản cuối theo đường thường; r4 chỉ được thu hẹp mục tiêu; không có r5. Mỗi revision tối đa hai lời gọi Codex.
- Bốn lớp `phan-giai-lenh-gia`, `xoa-tac-dong-dich-lien-ket`, `phan-loai-loi-va-trang-thai-tung-ung-vien`, `nghiem-thu-khong-phu-tung-chot` đều đã xuất hiện ba lần, tính cả kế thừa. Mỗi lần xuất hiện nữa cần một mục sổ `xet_lai_cach_lam` mới trên #2056 trước lượt kế (khuôn `so-xet-lai-1.yaml`, mọi phần tử `phep_do` đều mang `lop=… loai=dac_ta luot=…`); **lần thứ năm thì dừng và tách packet.**
- Mã, sau này: tối đa năm vòng review và năm lời gọi Codex.

## Sau khi Codex approve đặc tả

1. Đóng #1962 và #2039 (chủ kho đã duyệt việc này), ghi link #2056.
2. Xin chủ kho duyệt băm đặc tả và cấp lease: hai việc riêng, mỗi việc một câu hỏi.
3. Áp bản vá lên hai tệp, đo lại, Codex review mã, rồi mới xin đẩy nhánh và mở PR. Đẩy nhánh `claude/**` hay `ops/**` tự mở PR và chạy CI, nên **chưa review xong thì chưa đẩy**.
4. Cổng Windows M3 sẽ không xanh vì mã nền hỏng 90/95 ca; xin chủ kho quyết hay miễn, neo đúng SHA. Duyệt merge là câu hỏi riêng, neo đúng SHA. Merge xong rút lease ngay, đăng bản ghi hoàn tất, dọn nhánh.

## Ràng buộc

- Không đọc `*.enc`, `tl_secrets*`, `.env`, `*cookie*`, `client_secret*`, `credentials*.json`. Không chạy `rm -rf`, `--apply`, `source-delete`, `reg-delete`, `--clear-stale` khi chủ kho chưa duyệt.
- Kho công khai: không đưa tên tài khoản máy, email, bí mật vào commit hay comment.
- Máy Windows: đọc `KHOA.txt` TRƯỚC, ở một lệnh riêng; có người giữ thì chờ. ASUS `D:\tl-win\KHOA.txt`, DESKTOP `C:\tl-win\KHOA.txt` (ADR-0059). Đo xong nhả ngay. Không dừng tiến trình, không xoá thư mục của phiên khác.
- Mọi lượt gọi `codex`, `agy`, `claude` đi qua `.claude/dev/launcher.py`. Trên ASUS, biến `CODEX_AUTH_JSON` sai định dạng: gỡ khỏi tiến trình trước khi gọi.

## Việc khác, không thuộc packet này

- #2003: lượt lịch dọn rác đêm nay (01:37 giờ VN 28-12) là phép đo cuối (A4). Phiên Claude cũ đã đặt nhắc 02:20 để đọc và đóng Issue; Agy không cần làm.
- Sau #2056: #1996, rồi phần còn lại của #1997.
