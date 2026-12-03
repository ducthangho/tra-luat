# Test tập trung trên Windows local — wp1553 r3 g1, ứng viên `7991e83` (đặc tả mục 6 bước 8; ADR-0057)

Chạy bởi phiên executor `session_015GtxrYYtiiFiyR9Hfmo4QE` qua Desktop Commander, theo chỉ thị trực tiếp của chủ kho trong phiên
("Chạy test tập trung trên máy Windows nào đó đi, trên desktop đi"). Đây là số đo **local**, không phải check run của CI và không
thay M3 của điều phối.

**Tệp này là bản CHÉP TAY** từ đầu ra Desktop Commander mà executor đọc được, không phải bytes gốc. Log gốc nằm trên máy, kèm băm để ai
có quyền vào máy đối chiếu: `C:\tl-win\session_015GtxrYYtiiFiyR9Hfmo4QE\log\` và `…\gom_log.json` (sha256
`41eaedfad26b406d7549ddd218eb93e932449f143ac0fe6c2627eeb01b7aa971`, 26104 byte, gói mọi log dưới dạng văn bản).

| | |
|---|---|
| Máy | `DESKTOP-T9R33P2`, `Windows-11-10.0.26300-SP0`, 8 nhân logic, `git version 2.56.0.windows.4`, Developer Mode bật (tạo được symlink) |
| Khoá `C:\tl-win\KHOA.txt` | giữ `2026-12-03T17:26:54Z` (trước đó rỗng), nhả `2026-12-03T22:54:17Z`. Test xong lúc `18:33:03Z`; khoá bị giữ thừa hơn 4 giờ vì phiên executor bị gián đoạn từ khoảng 18:36Z tới 22:52Z |
| Tải lạ | PID 22864 `python.exe .githooks/eol_policy.py --all --json` (có từ 12:08Z, không phải của phiên này, không dừng) |
| Thư mục | `C:\tl-win\session_015GtxrYYtiiFiyR9Hfmo4QE\`: `nguon` (clone GitHub), `nen` = `f40e2f4`, `l1` = `4ff8491`, `uv` = `7991e83`; ba clone dựng trong một lệnh (`chuan_bi.ps1`), `core.abbrev 7`, `core.symlinks true`, `core.autocrlf true`, cây sạch |
| Ứng viên | nhập từ bundle lấy ở nhánh sổ sách `claude/handoff-wp1553-r3-7991e83` @ `a077360`; sha256 bundle đo trên máy `907e1a1f406c5a476b299f97a8b872768c81ab8879109d00b2bf5548f9adc9ed`; `uv` HEAD `7991e8301d847dd0c472f154c8ef1af3988244f4`, tree `aba3039d0f299504cd2ced6fea7e982f5ee7b3ea` |
| Python | `venv312`: CPython 3.12.10 (chưa vá `tarfile.data_filter`), `venv313`: CPython 3.13.17; cả hai PyYAML 6.0.3. Hai bản chạy song song, mỗi bản một luồng tuần tự |
| Môi trường | `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`; `python -u -B` |

## Kết quả (giống nhau trên hai bản trừ thời gian)

| Phép đo | Lệnh (từ gốc `uv`) | 3.12.10 | 3.13.17 |
|---|---|---|---|
| Probe cặp bí danh THẬT trên NTFS | `probe_bi_danh_ntfs.py <uv> <l1>` | exit 0, 3 s | exit 0, 3 s |
| Tập `cong_d2b_*` | `chay_tap.py . ca cong_d2b_` | rc 0, `TAP: 20/20 dat (yeu cau 20)`, 457 s | rc 0, `TAP: 20/20 dat (yeu cau 20)`, 448 s |
| Bước 1 | `ops/gate_output_doi_chieu_test.py` | rc 0, 2329 s | rc 0, 2333 s |
| Bước 2 | `ops/land_evidence_nguon_test.py` | rc 0, 751 s | rc 0, 756 s |

Bước 1, toàn bộ 8 dòng log của mỗi bản (không có dòng `BO QUA`, `DO`, `HONG` nào):

```
MOC_GATE_OUTPUT: passed (11/11 job co dau hieu duong)
WAVE C: ID 14 · CA 14/14 · DOT BIEN 15/15
TONG: DAT
CA: 75/75 dat
DOT BIEN: 203/203 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
rc=0 giay=2329 sha=7991e8301d847dd0c472f154c8ef1af3988244f4 ban=venv312 lenh=ops/gate_output_doi_chieu_test.py
```

Bước 2, năm dòng cuối của mỗi bản: `TONG: DAT` · `CA: 40/40 dat` · `DOT BIEN: 145/145 bi giet dung ly do` · `TU KIEM PHAN HANG: DAT (2 dot bien)` · `TONG: DAT`.

Tập `cong_d2b_*`: 20 dòng `<tên ca>  DAT` ở mỗi bản, gồm `cong_d2b_c4_symlink`, `cong_d2b_h2_doc_lap_voi_module`,
`cong_d2b_n4_bo_bung_windows`, `cong_d2b_x1_hai_tang_windows`.

## Probe cặp bí danh thật (giống nhau trên hai bản; số định danh dưới đây là của lượt 3.13.17)

Các cặp tạo bằng tiền tố `\\?\`; `liet_ke_co_ca_hai` = `true` cho cả năm cặp.

| Tên | `os.lstat` theo tên thường (st_dev, st_ino) | `os.lstat` theo đường dẫn nguyên văn |
|---|---|---|
| `x` | 15309021048596426316, 1688849861585590 | |
| `x.` | 15309021048596426316, **1688849861585590** (cùng mục với `x`) | 15309021048596426316, 1970324838296249 (mục riêng) |
| `y` | …, 1688849861585596 | |
| `y ` (khoảng trắng cuối) | …, **1688849861585596** (cùng mục với `y`) | …, 1688849861585599 (mục riêng) |
| `pr9001-thu-provenance` | …, 2814749768427843 | |
| `pr9001-thu-provenance.` | …, **2814749768427843** (cùng mục) | …, 1688849861585602 (mục riêng) |

`nen_coi_la_bi_danh` = `true` cho `x.`, `y `, `<prov>.`, `t.txt.`.

| Phép đo | `7991e83` (ứng viên) | `4ff8491` (lượt 1) |
|---|---|---|
| `_ten(prov) ∩ {x, x., y, 'y '}` | `[]` | `["x", "x.", "y", "y "]` |
| `_ten(cha) ∩ {prov, prov.}` | `[]` | cả hai |
| `_tep_trong` qua `x.`, `x`, `y `, `y` | `null` cả bốn | trả đường dẫn cả bốn |
| `kiem_ho_so`, thành phần `x.` | `tep_danh_gia_khong_hop_le:x./…` | **`[]`** (FAIL_OPEN) |
| `kiem_v4`, thành phần `x.` | `bo_sinh_cu_sau_cutover:x./…` | **`[]`** (FAIL_OPEN) |
| `kiem_ho_so`, thư mục `<prov>.` | `tep_danh_gia_khong_hop_le:…` | **`[]`** (FAIL_OPEN) |
| `kiem_v4`, thư mục `<prov>.` | `bo_sinh_cu_sau_cutover:…` | **`[]`** (FAIL_OPEN) |
| `kiem_ho_so` / `kiem_v4`, thành phần `x` và thư mục `<prov>` (tên THẬT) | bị từ chối như trên (hệ quả ĐỐI XỨNG đã khai ở L8) | `[]` |
| V: `kiem_tep`, link → `t.txt.` (thư mục) | `["not_measured", ["OSError"]]` | `["not_measured", ["NotADirectoryError"]]` |
| readback (tên khớp mẫu đúng, bản có dấu chấm cuối sai) | `["readback"]` (hệ quả đối xứng) | `[]` (đọc đúng tệp khớp mẫu; không phải W01) |
| `tao_symlink` | `ok` | `ok` |
| `os.readlink` của link tạo với đích `sub/t.txt` | `"sub/t.txt"` | `"sub/t.txt"` |
| `MODULE_SEP` | `"\\"` | `"\\"` |

Dòng tổng kết của probe: `TAI_HIEN_W01 trên gốc thứ hai: có · khoá fail-open: [kiem_ho_so thanh phan 'x.', kiem_v4 thanh phan 'x.',
kiem_ho_so thu muc <prov>., kiem_v4 thu muc <prov>.]` và `KET_QUA: DAT — dưới bí danh, mọi phép đo trên ứng viên fail-closed (exit 0)`.

## Điều đo được trên Windows thật mà trước đó chỉ là dự đoán từ Linux

- Vế `u.` của `w01` với kỳ vọng `["symlink"]` trên Win32: ca `w01` đạt.
- `w20` (bơm lỗi `lstat`, đếm lần gọi) và `w22` (`os.stat_result` với `st_ino` 0): đạt; hai đột biến của `w20` và hai đột biến của `w22` bị giết.
- `w13`–`w19`, `w21` với cặp tên thường qua seam: đạt; 9 lượt đột biến bỏ ràng buộc bị giết trên Windows.
- 203/203 đột biến chạy trên Windows: `CHI_POSIX` rỗng, không đột biến nào bị bỏ.

## Chưa đo trong lượt này

- Base `f40e2f4` trên Windows (clone `nen` đã dựng, chưa chạy): không có số nền local cho bước 1 và bước 2, nên không nêu delta local.
- 79 đột biến `d2b_*` trên Windows (`chay_tap.py . db d2b_`).
- `packet_loop_test` trọn bộ, selftest: đặc tả bước 8 không đòi.
- Windows CI (`ci.yml` workflow_dispatch) và M9: lease cấm executor dispatch.

## Băm log gốc trên máy (do `gom_log.py` in ra)

```
chuan_bi.log 8a8430d31dd634d196ed2a3a7df1970d3ea1fa88f311e55a6e6aa958d8725160 905
chuan_bi.ps1 bdf98e083df260228ca9f895b9065bc86cc5155d839002d14ad0878d5983a4fd 3054
chay.ps1 13ff1d5fe74dff6cccb9b9022b3f68eb8b015cdf1ddde02c6dcd823a0452d66c 1933
b1-module-uv-venv312.log 9479bc7044971e1316e0418c41fa6d9b8da4d9d9ee338e76b77b68ea01baee3e 324
b1-module-uv-venv313.log d70219e6a793323a317f10108b89c9b8d4be93b590e957a930a4508fe486e035 324
b2-land-evidence-uv-venv312.log 4e4a0b2984aa1b974aae7ec1b1f238bf14ada1101894ffa4b790a3b5fe9c143a 266
b2-land-evidence-uv-venv313.log 9c56263495acdff758fabf9f781fb289b7e6f9fa3c80167f2d02f1cd31917290 266
d2b-ca-uv-venv312.log 086ca31796bb8b7f1400268338ac0e239cca831e5b343bfb1ac4020fb3a031a0 1029
d2b-ca-uv-venv313.log 48122b92896a9baeff0be8509a6abd6c058d36e5a282bb7ffc7a1d6d2dfac066 1029
probe-venv312.log fffbd0108fffc9590e56a5c73283bc3e9a4ce6af738a307b0f9694998110a46d 6451
probe-venv313.log c90b2719b8b6a01946d943a873f50b4cbc3713148bb6df5230f1cbe5f417585b 6451
tien-do.txt 0887449da6bba89368d8308c30cf683fb054f9b66b0a7d19176c7c9b9c82ede5 517
```

Sổ đo `C:\tl-win\do-luong.csv`: bốn dòng mang `session_015GtxrYYtiiFiyR9Hfmo4QE` và SHA `7991e83…`, ghi lúc nhả khoá.
