# wp1553 r3 g1 lượt 3 — Windows local trên `b866b42` (số đo của EXECUTOR, bản TẠM lúc 01:15Z ngày 04-12)

Máy `DESKTOP-T9R33P2` (Windows 11 10.0.26300), qua Desktop Commander, theo ADR-0057. Thư mục phiên:
`C:\tl-win\session_015GtxrYYtiiFiyR9Hfmo4QE\`. Hai luồng song song: CPython 3.12.10 (`venv312`) và 3.13.17 (`venv313`), PyYAML 6.0.3.

Đây là bản CHÉP TAY từ đầu ra Desktop Commander; log gốc nằm trên máy ở `log3\`. Khi hai luồng xong, executor gom log gốc kèm sha256
vào `handoff-bo-sung`. Không thay M3 của điều phối, không phải check run của CI.

## Khoá và rig

- Khoá `C:\tl-win\KHOA.txt`: dài 0 byte lúc 00:42Z (dòng `do-luong.csv` cuối của điều phối: 00:14:02Z). Executor ghi khoá lúc `2026-12-04T00:45:57Z`.
  Tin của điều phối "tôi tự đo M3, bạn không cần đụng máy" (gửi 00:34Z) tới phiên executor lúc 00:56Z, sau khi đã lấy khoá; executor đã báo lại.
- Tiến trình python lạ lúc lấy khoá: pid 22864, `.githooks/eol_policy.py --all --json`, có từ 03-12 19:08 giờ máy (không thuộc phiên này, không đụng).
- Clone `uv3`: clone thường từ `nguon`, nhập bundle của nhánh sổ sách (commit `c19fb87`), `checkout --detach b866b426e8b8ac4b5c2c6bbe13460263377e29ea`,
  `core.abbrev 7`, cây sạch. Bundle trên máy: sha256 `728e6e4ea2f2dbb546c294e59f7034c4724f69a6bfaa62fec356763f4b0c85ab`, 30824 byte.
  tree `da301747ee95dba46c98d81f56a8c94606464143`. sha256 bốn tệp write set trên máy KHỚP Linux:
  `365bd587…fb32c` (module) · `9b7407a2…5d6a` (test module) · `3e762218…0d76` · `99a19ae5…0acae`.
- Clone `uv` (7991e83, lượt 2) giữ nguyên, dùng làm gốc thứ hai của probe.
- Lần khởi chạy đầu (00:47:06Z) không chạy việc nào: `powershell -File … -Viec probe,d2b,b1,b2` không tách mảng. Phát hiện vì dòng
  `LUONG_XONG` xuất hiện sau 0 giây và không có log; chạy lại bằng `-Command` lúc 00:47:2xZ.

## Kết quả đã có

| việc | 3.12.10 | 3.13.17 |
|---|---|---|
| probe NTFS (bản đầu, 3 khoá W04), 00:47:28Z | rc 0 | rc 0 |
| probe NTFS (bản 6 biến thể, sha256 `19b63fbb…daf30`, commit sổ sách `0639990`), 01:12Z | rc 0, `KET_QUA: DAT` | rc 0, `KET_QUA: DAT` |
| `cong_d2b_*` (`chay_tap.py . ca cong_d2b_`) | rc 0, `TAP: 20/20 dat (yeu cau 20)`, 416 s, 0 dòng BO QUA/DO/HONG | rc 0, `TAP: 20/20 dat (yeu cau 20)`, 394 s, 0 dòng |
| bước 1 `ops/gate_output_doi_chieu_test.py` | đang chạy (từ 00:54Z) | đang chạy |
| bước 2 `ops/land_evidence_nguon_test.py` | chưa chạy | chưa chạy |

## Probe NTFS — W04 trên Windows thật (giống nhau trên hai bản Python)

Hai readback khớp mẫu cùng có mặt; readback thứ hai được làm cho "chưa gắn" bằng năm cách chạy được trên Windows thật. Tên có dấu chấm
hoặc khoảng trắng cuối tạo bằng tiền tố `\\?\`; liệt kê thấy CẢ HAI tên (`liet_ke_co_ca_hai = true`).

| biến thể | `7991e83` (lượt 2) | `b866b42` (ứng viên) |
|---|---|---|
| đối chứng: hai readback đều gắn được | `["readback"]` | `["readback"]` |
| bí danh dấu chấm — `kiem_mien` | `[]` FAIL_OPEN | `["readback"]` |
| bí danh dấu chấm — `kiem_ho_so` | `[]` FAIL_OPEN | `["$.moc_gate_output: waiver_khong_co_can_cu:readback"]` |
| bí danh khoảng trắng — `kiem_mien` | `[]` FAIL_OPEN | `["readback"]` |
| bí danh khoảng trắng — `kiem_ho_so` | `[]` FAIL_OPEN | `["$.moc_gate_output: waiver_khong_co_can_cu:readback"]` |
| `lstat` ném PermissionError (bơm tại đúng tên ấy) — `kiem_mien` | `[]` FAIL_OPEN | `["readback"]` |
| `st_ino` 0 (bơm tại đúng tên ấy) — `kiem_mien` | `[]` FAIL_OPEN | `["readback"]` |
| hardlink thật (`os.link`, không seam) — `kiem_mien` | `[]` FAIL_OPEN | `["readback"]` |
| hardlink thật — `kiem_ho_so` | `[]` FAIL_OPEN | `["$.moc_gate_output: waiver_khong_co_can_cu:readback"]` |
| bí danh tên thường (seam `tro`) | KHONG_AP_DUNG: chỉ dựng được dưới `--mo-hinh` | KHONG_AP_DUNG |

Dòng tổng của probe: `TAI_HIEN fail-open (W01/W04) trên gốc thứ hai: có` (8 khoá) · `KET_QUA: DAT — dưới bí danh, mọi phép đo trên ứng viên
fail-closed (exit 0)`.

Các phép đo W01 của probe (lượt 2) trên `b866b42`, không đổi kết luận: `nen_coi_la_bi_danh` = true cho `x.`, `y `, `<prov>.`, `t.txt.`
(lstat theo tên ra cùng `st_dev`, `st_ino`); `_ten(prov) ∩ {x, x., y, 'y '}` = `[]`; `_ten(cha) ∩ {prov, prov.}` = `[]`;
`readlink(lk2 → 'sub/t.txt')` = `"sub/t.txt"`; `MODULE_SEP` = `"\\"`.

## Chưa đo trên Windows (lượt này)

Bước 1 và bước 2 (đang chạy); base `f40e2f4` (điều phối đo vế nền); 79 đột biến `d2b_*`; Windows CI; M9.
