# wp1561 — lượt Windows tập trung trên H3 (ADR-0060 M3)

Quyết định của chủ kho (E2, chuyển qua phiên điều phối Mission, khoảng 09:00Z, 09:25Z và 16:3xZ ngày 2026-12-03): chạy các test Windows tập trung trên H3, trên Windows thật, KHÔNG bật UTF-8 mode, dùng máy `tra-luat-win`.

- Thiết bị: `tra-luat-win`, Desktop Commander ID `f7281f27-f79f-40a2-a2f5-b454b58a166a`. Hệ điều hành Windows Server 2022 (10.0.20348), Python 3.12.10.
- Thư mục làm việc: `C:\tl-win`. Máy không có ổ `D:`; ADR-0058 mục 2 cho dùng `C:\tl-win\` trong trường hợp này.
- Khoá `C:\tl-win\KHOA.txt`:
  - trước khi ghi: rỗng;
  - phiên `session_015Gtxrc7FyN7pfoD4bfrbsW` ghi khoá 16:30Z–18:30Z cho lượt H3, ghi lại khoá 17:25Z–19:25Z cho lượt đo nền B;
  - nhịp tim mỗi 5 phút;
  - nhả trong `finally`; sau mỗi lượt đã đọc lại thấy khoá trống.
- Script chạy trên máy: `C:/tl-win/wp1561-m3-h3.py`, sha256 `ac9f17dff4667e02cefd05a5b949d4cd00224def8126b26206ecb5bca7f1a967`. Script đo nền registry trên B: `C:/tl-win/wp1561-m3-b-reg.py`.

## Lượt H3 (16:31:56Z → 17:19:08Z)

Biên nhận: `H3-bien-nhan.json`, sha256 `0238b19d…`.

- Máy fetch `f40e2f4` và commit bằng chứng `5977110`, lấy `H3-tu-B.diff` từ commit ấy. sha256 của diff là `d7f8d6bb…`, khớp với diff đã review.
- `git apply` rồi `git write-tree` ra `38b1d1524c3ce3027e6299f31b3e180d9178496f`, đúng tree của H3 `13e928640ed67a62c38ce8fabd185108a419d76f`.
- Đo ngay trong lượt, trước và sau suite, trong tiến trình con có môi trường đã gỡ `PYTHONUTF8` và `PYTHONIOENCODING`:
  - `utf8_mode=0`, `getencoding=cp1252`, `preferred=cp1252`, `stdout_pipe=cp1252`;
  - `chcp`: 437.

  Tiến trình cha cũng không đặt hai biến ấy.
- `python -B ops/canh_tuoi_audit_test.py`: rc 0, 1342 giây. Log `H3-suite.log`, sha256 `3d1b869a…`:
  `CA: 514/514 dat` · `DOT BIEN: 352/352 bi giet dung ly do` · `TU KIEM PHAN HANG: DAT (5 dot bien)` · `TONG: DAT`.
- Ba rủi ro riêng Windows mà review mã lượt 3 nêu:
  - mã hoá pipe/console ANSI: suite đạt dưới cp1252 và console 437; trong log suite không có dòng UnicodeDecode, UnicodeEncode hay charmap;
  - khoá tệp tạm khi `TemporaryDirectory` dọn: 0 dòng WinError 32 hay PermissionError;
  - CRLF: máy đặt `core.autocrlf=true`, nhưng `ls-files --eol` cho cả hai tệp là `i/lf w/lf attr/text=auto eol=lf`.

## Registry `.claude/dev/ci_dang_ky_test.py`: ĐỎ SẴN, delta 0

- Trên H3: rc 1, log `H3-registry.log`, sha256 `b112f626…`.
  - Các nhóm đầu đạt: ĐĂNG KÝ 34/34, LAUNCHER WINDOWS 4/4, RUFF CI 3/3, ĐỘT BIẾN wp1460 111/111.
  - Sau đó script sập ở `phan_chung`, ca `p661-M4-main-do-truoc-khi-chay` (dòng 4226). Ca này gọi tiến trình con ở chế độ văn bản mà không đặt `encoding`. Luồng đọc gặp `UnicodeDecodeError 'charmap' … 0x90`, nên `_r.stdout` là None và phép `in` ném `TypeError`.
- Trên B `f40e2f4`: cùng máy, cùng môi trường (`utf8_mode=0`, cp1252). Tree là `b4b2e0e8…`, status sạch. Kết quả rc 1. Log `B-registry.log` **trùng từng byte** với log H3 (cùng sha256 `b112f626…`), tức cùng tập ca chạy trước điểm sập, cùng ca sập, cùng lỗi. Biên nhận: `B-bien-nhan-registry.json`, sha256 `08860c98…`.
- Kết luận: lỗi có sẵn từ trước. Tệp này nằm ngoài write set của wp1561, H3 không đổi nó, và CI chạy registry với `PYTHONUTF8=1`. Không vá trong #1561; mở nợ riêng `NO-CI-DANG-KY-SUBPROCESS-ENCODING` theo chỉ thị điều phối.

## KHÔNG ĐO ĐƯỢC

- Console tương tác thật: tiến trình chạy qua Desktop Commander, nên stdout là pipe chứ không phải console.
- Python 3.13 hay 3.15 trên Windows: máy chỉ có 3.12.10.
- Các bản Windows khác Windows Server 2022.
