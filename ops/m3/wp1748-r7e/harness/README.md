# Harness M3 cho wp1748 r7 (giai đoạn A)

Harness này do Dispatcher viết theo mục 5 của đặc tả `wp1748-r7.md` (SHA-256 `8b107bc3…d9e1`), sửa từ harness r6
(`MANIFEST.sha256` `183337de…86bc7`, tag `luu-tru/wp1748-r6-m3-nguon`). Quyết định nhãn: `wp1748-r7-not-applicable` (`293ec443…f1bb`). Nó nằm ngoài kho,
chỉ dùng thư viện chuẩn của Python, không gọi model, không gọi mạng. Thứ định danh harness là băm của
`MANIFEST.sha256`; chủ kho duyệt đúng băm ấy.

## Thay đổi r7 so với r6

| Nhóm | Thay đổi | Ca tự kiểm |
|---|---|---|
| A (mạng/venv) | Môi trường con đặt `PIP_NO_INDEX=1`, `PIP_FIND_LINKS=<harness>/wheels/<nền>`; bánh xe niêm phong trong `wheels/` (băm ở `config.wheels`). Lệnh M3 vẫn không mạng. Đo khảo sát trên T/Linux: `r345`, `r347`, `r348` qua khi pip chỉ dùng bánh xe cục bộ. | T16 |
| D (gói) | `runner.py --python <venv> --wheels <dir>`: mọi đơn vị chạy bằng python của venv riêng (PyYAML 6.0.3, jsonschema 4.26.0 như CI, cộng requirements của SHA). Venv dựng ở bước chuẩn bị. Runner kiểm `import yaml, jsonschema` trước, hỏng thì dừng mã 7. Bỏ `PYTHONUSERBASE`. | T27 |
| C (danh sách) | `skip_c.py`: từ bảng r6 niêm phong (`r6_table.tsv`, băm khớp `SHA256SUMS` r6), truy ngược lý do skip về `return` trong hàm `@ca` hoặc hàm nó gọi trực tiếp; 12/12 ID truy được ở cả B và T. `skip_build.py` gộp AST (139) + đo r6 (12) + ba ID cũ (3) = 154 dòng mỗi SHA. | T31, T21 |
| B (ACL) | `probe_acl.py`: chạy dưới khoá trước lệnh M3, không đụng B/T; cho biết fixture ACL có cần quyền admin. Controller ghi `nang_quyen` vào log. | (Windows, không đo được ở container) |
| Race | Đơn vị chứa họ `wp1174_` chạy một mình, trước khi mở pool. | T28 |
| Bánh xe (sửa sau lần chuẩn bị hỏng 18-12 20:2xZ) | Bộ Windows thiếu `typing-extensions` (cần cho Python < 3.13); `pip download` trong container xét điều kiện theo Python của container. Thêm `typing_extensions-4.16.0`, và `wheels_check.py` kiểm bao đóng phụ thuộc theo đúng môi trường máy đích (Windows 3.12.10, WSL 3.14.4) cùng thẻ nền của từng bánh xe. | T32 |
| Ba ID cũ | Vào danh sách cặp chéo Windows; ca `bien_nhan` so khớp lý do bằng khuôn `tiền tố + repr(<thư mục đơn vị> + hậu tố)`. Chỉ thành `not_applicable` khi nghĩa vụ (bảng M3(a.1) làm tiêu chí) `dat` trên cả hai nền. | T29, T30 |

Lưu ý cho chủ kho khi audit nhóm C: ba ID `r1252_*` skip theo NĂNG LỰC hệ điều hành (`os.supports_dir_fd`/`O_NOFOLLOW`,
`_CO_DIR_FD`, Windows từ chối đổi tên thư mục đang mở), không theo tên nền tảng; điều kiện nguyên văn ở `skip/<key>.json`.

## Tệp

| Tệp | Vai trò |
|---|---|
| `controller.py` | Lệnh M3 duy nhất trên Windows. Kiểm khoá ngay khi khởi động (không phải của phiên này thì dừng mã 32), rồi băm lại harness, bundle và manifest ID trước khi chạy B. Chạy bốn lượt theo thứ tự B-windows, B-posix, T-windows, T-posix. Giữ nhịp tim khoá (600 s). Sinh bảng và `SHA256SUMS`. |
| `runner.py` | Một lượt (một SHA, một nền): kiểm checkout, dựng môi trường con, sinh và so manifest ID, chạy các đơn vị song song, ghi kết quả từng ID. |
| `reap.py` | Chạy một lệnh con trong vùng chứa cả cây: Job object trên Windows, subreaper trên POSIX. Dừng cả cây và báo số hậu duệ còn lại (phải bằng 0). |
| `ids_gen.py` | Sinh manifest ID tất định: sổ ca packet_loop qua `ca_dang_ky` của chính SHA, 16 mảnh qua `chia(…, 16)`, nhóm `CA_DAI` thành nhóm thứ 17, cùng danh sách ca `launcher_test.CA`. |
| `pl_group.py` | Chạy một nhóm packet_loop, gọi `chay_suite(CANONICAL, tmp, chi_chay={id})` cho từng ID theo thứ tự nhóm. Ghi JSONL từng dòng. |
| `scen.py` | Kịch bản cho ba ID của M3(a.1): các bước dùng helper của chính SHA, và các đột biến chạy trên bản sao tạm theo đúng cơ chế của `_legacy_main`. |
| `wsl_leg.py` | Lượt POSIX: chép harness và nguồn đã kiểm vào thư mục mới trên ext4 của WSL2, kiểm lại băm, chạy runner, chép log về (không chép cây tạm). |
| `table.py` | Bảng tất định: `table.tsv`, `obligations.json` (nghĩa vụ M3(a.1)), `summary.json`. Không kết luận xanh hay đỏ. |
| `config.json` | B, T, thứ tự, số tiến trình song song (4), hạn từng đơn vị, ngân sách, WSL, băm bốn manifest ID niêm phong, băm bundle, danh sách `not_applicable`, các bước kịch bản, danh sách cho phép của môi trường. |
| `ids/*.json` | Bốn manifest ID niêm phong (B/T × Windows/Linux), sinh trong container bằng `ids_gen.py`. Bản Windows sinh bằng `--simulate-platform Windows`. |
| `skip_gen.py`, `skip/B.json`, `skip/T.json` | Danh sách niêm phong các ca skip theo nhánh nền tảng (quyết định `wp1748-r6-skip-nen-tang`, SHA-256 `f6f340f9…cfab0`, [#1748 comment 7841762613](https://github.com/ducthangho/tra-luat/issues/1748#issuecomment-7841762613)). Sinh từ mã của chính B và T: Windows 99 ca launcher; POSIX 38 ca packet_loop (37 `wp1342_native_*`, `luong_canonical_chay_that`) và 2 ca launcher. B và T trùng khớp (trừ số dòng). |
| `selftest.py`, `fixture/` | Bộ tự kiểm: tiến trình giả, repo giả. Có bảng đột biến của chính harness. |

## Nhãn

Mỗi cặp (SHA, nền, ID) có đúng một nhãn: `passed` · `failed` · `skipped` (lý do nguyên văn) · `not_run` · `not_applicable`.
- packet_loop: `None` thì passed; `BoQua` có cause `OSError` thì skipped; mọi giá trị khác (kể cả chuỗi
  "BỎ QUA không có OSError", `_TinDungGia`) thì failed. Cách đếm này giống `_legacy_main`.
- launcher: dòng `LAP <id>: q/1 qua, b bo qua, h hong` phải khớp mã thoát. Không có dòng ấy, có hai dòng, hoặc hết giờ thì failed.
- ID đang chạy khi đơn vị chết thì failed. ID chưa được chạy thì not_run.
- `not_applicable`: chỉ cho 13 ID trong `config.na_list`, chỉ trên Windows, chỉ ở SHA B, và chỉ khi lần gọi gốc trả đúng
  chẩn đoán `unsupported native operating system`. Lệch chẩn đoán thì giữ failed và ghi `na_diagnostic_ok: false`.
  Trên T, 13 ID này không có trong sổ ca Windows: `main()` của T loại chúng (`packet_loop_test.py:18387`).
- Ca skip theo nhánh nền tảng (quyết định `wp1748-r6-skip-nen-tang`): `runner.py` đánh dấu `skip_list_match` khi ID thuộc
  danh sách niêm phong của nền ấy và lý do khớp nguyên văn (cùng cause). `table.py` chỉ đổi sang `not_applicable` khi cùng
  SHA, cùng ID, trên nền kia có kết quả gốc `passed` hoặc `failed`; không thì giữ `skipped`. Cột `cap_cheo` ghi bằng chứng;
  `summary.json` liệt kê ID trong danh sách mà lý do lệch, và ID khớp mà thiếu cặp chéo. Ba ID của M3(a.1) không nằm trong
  danh sách.
- `table.tsv` giữ cả nhãn sau ánh xạ lẫn nhãn gốc.

## Kịch bản ba ID (`config.scen_steps`)

| ID | Bước | Đo gì |
|---|---|---|
| `r812_nguoi_giu_dau_cheo_nguoc` | `id1_cheo_nguoc_cung_dich` | Lease khác ghi `x\a.py`, cùng đích: rc 7 đúng chốt "lease khác còn hiệu lực giao write set" |
| | `id1_cheo_xuoi_cung_dich` | Lease khác ghi `x/a.py`, cùng đích: rc 7, chốt `I2(Đ)` (đo 18-12 trên T/Linux: chốt `ai-dang-giu` chặn trước) |
| | `id1_dich_khac` | Lease khác ghi `y\b.py`, đích khác: rc 0, state `leased` |
| | `mut:r812_bo_dau_cheo_nguoc` | Đột biến của kho, chạy trên bản sao tạm |
| `r812_r6_receipt_native` | `id2_goc_nhanh_native` | Gọi thẳng `_r812_r6_bad_receipt_path(native=True)` |
| | `id2_khoi_phuc_state` | Review nền trả 0, ghi lại state, đọc lại khớp từng byte |
| | `id2_doi_chung_nul` | Đối chứng NUL: rc 11, state không đổi |
| | `id2_ten_byte_0x80` | Tên tệp chứa byte 0x80 thật qua `os.fsencode` |
| | `mut:r812_r6_encode_after_truncate` | Đột biến của kho |
| `bien_nhan_sha256_root_xuong_dong_dem_MOT` | `id3_mkdir_lf` | Tạo thư mục tên có LF; ghi errno và winerror |
| | `id3_dem_mot_hop_le` | Kho giả tên hợp lệ cùng cha, biên nhận 64/40, `bien-nhan` rc 0, đếm một |
| | `mut:bien_nhan_root_xuong_dong_tach_tu_trai`, `mut:…_tha_vo_dieu_kien` | Hai đột biến của kho |

`table.py` chấm nghĩa vụ theo bảng M3(a.1), tách khỏi kết quả gốc. Mỗi điều kiện có bằng chứng riêng trong `obligations.json`.
Điều kiện chung của mục Kết luận (đủ cặp, không timeout, cách ly, hậu duệ) nằm ở `summary.json`. Chủ kho xác nhận.

## Cách ly

- Môi trường con dựng từ đầu theo `config.env`: proxy HTTP/HTTPS/ALL trỏ `127.0.0.1:9`, `HOME`/`USERPROFILE`/`APPDATA` giả,
  `GIT_CONFIG_NOSYSTEM=1`, gitconfig riêng (`core.abbrev 7`). Trên Windows, `PYTHONUSERBASE` trỏ user base thật vì PyYAML
  của máy nằm ở `%APPDATA%\Python\Python312\site-packages`. Thư mục ấy chỉ chứa gói Python.
- Không biến nào của môi trường cha lọt vào ca test, trừ các biến hệ thống liệt kê trong `windows_copy`.
- Mỗi đơn vị chạy trong `reap.py`. Báo cáo của đơn vị ghi `remaining_after_kill`; giá trị này phải bằng 0.
- Lượt POSIX: sau lượt, controller chạy `pkill -f <thư mục lượt>` rồi `ps` và ghi danh sách còn sót (phải rỗng).
  Cuối lệnh, controller chạy `Get-CimInstance Win32_Process` lọc theo tên lượt.

## Ngân sách

Đồng hồ tính từ `--clock-start`, tức lúc bắt đầu chờ khoá. Cảnh báo ở +14400 s. Ở +17400 s không mở đơn vị mới, và đơn
vị đang chạy bị dừng cả cây. Lượt bị cắt ở +17700 s. Bảng và `SHA256SUMS` dùng 300 s cuối, trước +18000 s.

## Lệnh M3 (giai đoạn B, chưa chạy)

Chuẩn bị dưới khoá, theo r6 mục 6.3: clone B mới từ GitHub; clone B mới thứ hai rồi nhập bundle, checkout `--detach` T;
chép harness và bundle; kiểm băm. Sau đó chạy đúng một lệnh, tách khỏi phiên Desktop Commander (`Start-Process`):

```
python -u <H>\controller.py --harness <H> --manifest-sha256 <băm MANIFEST.sha256> --b-repo <B> --t-repo <T>
  --win-python <venv Windows>\Scripts\python.exe --wsl-python <venv WSL>/bin/python
  --bundle <thư mục>\wp1748-T.bundle --out <thư mục>\run1 --scratch C:\tl-win\m1748 --clock-start <epoch>
  --lock C:\tl-win\KHOA.txt --session session_015GtxrYExCsKSeTKZXdryuH --token-file <thư mục>\token.txt
```

## Chống Ctrl+C (r7d)

M3 r7 (token `gh1642-wp1748-r7-m3-01`) chết giữa B-windows vì một ca test của B gọi `os.kill(pid, 0)`. Trên Windows lời gọi
ấy là `GenerateConsoleCtrlEvent(CTRL_C_EVENT, pid)`, và Ctrl+C tới mọi tiến trình chung console; phép đo trên máy đích ghi ở
#1748 comment 7863977543. Từ r7d, lần gọi đầu `main()` tự chạy lại `controller.py` bằng `chay_trong_nhom_rieng`
(`CREATE_NEW_PROCESS_GROUP`, dấu `WP1748_CTL_NHOM=1`), rồi chờ con và trả đúng mã thoát của con; tiến trình gốc lờ SIGINT.
Trong nhóm mới Ctrl+C bị tắt và `reap.py`, `wsl.exe`, runner thừa kế. Lần chạy trong nhóm gỡ dấu trước khi sinh con.
Dispatcher phóng thẳng `controller.py` bằng `Start-Process`, không bọc thêm tiến trình Python nào ở ngoài.

- T34 (POSIX): `main()` đi qua `chay_trong_nhom_rieng` với cờ `0x200`, lờ SIGINT, trả mã của con; lần trong nhóm vào `Ctl`
  và gỡ dấu. Bốn đột biến `ctl_*` mới đều làm T34 đỏ.
- T33 (CHỈ Windows): dựng lại cây tiến trình của M3 trong một console riêng ẩn (`CREATE_NEW_CONSOLE`), gọi `os.kill(Y, 0)`
  từ một tiến trình như ca test. Đạt khi tiến trình đối chứng cùng console bị ngắt (Ctrl+C có phát thật) mà tiến trình sinh
  qua `chay_trong_nhom_rieng` sống. Trên POSIX in `KHONG_DO_DUOC`, không tính đạt. Chạy trên máy đích bằng
  `selftest.py --harness <H> --only T33` ở bước chuẩn bị, dưới khoá, nếu chủ kho cho phép; chưa đo.

## Scratch có quyền đặt OWNER (r7e)

M3 suất -2 (harness r7d) không xanh vì 5 ca `pl:wp1342_native_seed_*` bị `skipped`: fixture `_acl1342` của B/T đặt OWNER bằng
`SetNamedSecurityInfoW` trong thư mục tạm, mà runner đặt `TEMP`/`TMP` vào scratch dưới `C:\tl-win`. Ở đó `Authenticated Users` chỉ có
Modify (không có `WRITE_OWNER`) và token không nâng quyền, nên đặt OWNER trả mã 5; trong `%TEMP%` của người dùng thì đặt được. Đo ở
#1748 comment 7867982763. `probe_acl.py` r7/r7d đo ở `%TEMP%` nên báo đạt giả.

- `probe_acl.py --dir THU_MUC`: đo đúng thư mục chỉ định, thêm phép "chỉ OWNER", mã thoát 0 chỉ khi mọi phép đạt, còn lại 3.
- `controller.py` (Windows): sau kiểm token, gọi `kiem_acl(H, --scratch)`; không đạt thì ghi `stop acl_scratch` và dừng mã **34**
  trước khi băm harness hay chạy lượt nào. Dispatcher phải chạy cùng phép đo này ở bước chuẩn bị, trên đúng đường dẫn `--scratch`.
- `--scratch` của lệnh M3 đặt dưới thư mục người dùng có Full, ví dụ `%LOCALAPPDATA%\Temp\wp1748-m3-<suất>`; không đặt dưới `C:\tl-win`.
- T35 (POSIX): `kiem_acl` chỉ đạt khi rc 0, JSON `dat=true` và mọi mã 0; `Ctl.run` giả Windows dừng 34 trước `hashes`, gọi probe
  đúng thư mục scratch; trên POSIX không gọi probe. Bốn đột biến `ctl_bo_kiem_acl`, `acl_bo_kiem_tung_ma`, `acl_bo_kiem_rc`,
  `acl_scratch_sai_cho` đều làm T35 đỏ đúng lý do. Nhánh Windows của `probe_acl.py` (lời gọi Win32) không đo được ở đây; chỉ đo trên
  máy đích ở bước chuẩn bị.

## Những gì bộ tự kiểm KHÔNG đo

- Nhánh Windows của `reap.py` (Job object, khởi tạo treo, `NtResumeProcess`) và phần lớn `controller.py`; chỉ `lock_beat` và
  bước kiểm khoá đầu tiên của `run()` (dừng mã 32 trước mọi việc khác) được đo.
  Container không có Windows, và r6 cấm chạy bộ tự kiểm trên máy đích. Lỗi ở các nhánh này chỉ lộ ra trong lần M3 duy nhất.
- Manifest ID Windows được sinh bằng cách giả lập `platform.system()`. Nếu máy thật cho sổ ca khác, lệnh dừng trước B
  (mã 5), và theo r6 suất vẫn coi là đã tiêu.
