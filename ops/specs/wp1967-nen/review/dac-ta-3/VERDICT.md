# Review đặc tả `wp1967-nen` r2/g1 — lượt 3

**Đề nghị approve đặc tả.** Cả hai finding P2 của lượt trước đã được vá thật. Không phát hiện finding mới trong phạm vi đã kiểm.

## 1. Định danh

| Trường | Kết quả |
|---|---|
| `reviewed_sha` | `0a3e7608828438e36382c159bfff79109b00f427` |
| Tree | `fc59d0710774c33faf9f5830bfe2ebe8746e2a16` |
| Base B | `8aec4bc87e43cac11123010365650a0eeca369c4` |
| Nhánh | `ops/wp1967-nen-r2-spec`, detached HEAD đúng SHA |
| `spec_sha256` | `67d4d26921e7ebbc3a9d3b3abbdaeb560fd1464991906126d8ed188d53680659` |
| Review Class | `sensitive`, khớp classifier |
| Write set thi công | `ops/ci_duong_nhanh_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `e3173844043a48418da8b56c91ec09de` |
| Môi trường | Windows, Python 3.12.10, Git 2.56.0.windows.4, sandbox `workspace-write` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ `run.json` tại thời điểm review |

Review độc lập, chỉ đọc, trên hai trục đặc tả và tiêu chuẩn/an toàn.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `9c016330f46e5aedd8843501be549dd29c0cd67f`.

| ID | Mức cũ | Phân loại | Kết quả tự đo |
|---|---|---|---|
| F05 | P2 | **ĐÃ VÁ THẬT** | Cả 3/3 wrapper được kiểm liên kết closure trước chữ ký hàm bên trong. Runtime P trả `True`. |
| F12 | P2 | **ĐÃ VÁ THẬT** | A5 phân biệt đúng nguồn thực thi Linux và bước Windows khai `KHÔNG CHẠY`. |

### F05 · `so-khong-bao-toan-hieu-luc`

**Vị trí**

- `ops/specs/wp1967-nen/so.py:406–447,453–475,477–495`
- `ops/specs/wp1967-nen-r2.md:108,152`

Chạy `python -B -X utf8 -`, dựng P nguyên bản trong bộ nhớ từ B và `ban-thu.patch`, xác minh bằng `git hash-object --stdin`. Blob P khớp `78fef33b591ae0d9e817ba1c1b52584a804a3279`.

Dùng `inspect.getclosurevars`, `dis.get_instructions` và `sys.settrace` kiểm trực tiếp đường thực thi `_khop_ham`. Lệnh đo hoàn tất `rc=0`.

| Phép kiểm | `kho_that` | `_cay_tam` | `kho_bong` |
|---|---|---|---|
| Code object đúng `_CM_WRAPPER_CODE` | Đạt | Đạt | Đạt |
| Tập khóa nonlocals đúng `{"func"}` | Đạt | Đạt | Đạt |
| `func is __wrapped__` | Đạt | Đạt | Đạt |
| Opcode thực thi `LOAD_DEREF func` | Có | Có | Có |
| Closure hàm bên trong là `None` | Đạt | Đạt | Đạt |
| Thực sự đi qua dòng 434, 437, 438 | Có | Có | Có |
| Kiểm tiếp chữ ký tại dòng 447, 453, 464 | Có | Có | Có |

Kết quả quét toàn lớp:

| Phép đo | Thực đo |
|---|---:|
| Hàm cấp mô-đun B | 252 |
| Hàm cấp mô-đun P | 255 |
| Số lần gọi `_khop_ham` | 265 |
| Tên hàm P được kiểm | 255/255 |
| Hàm ngoài vùng sửa được so với B | 249/249 |
| `kiem_ast_mo_dun(B, P)` | `True` |
| `kiem_rang_buoc_runtime(P, P, B)` | `True` |
| Đối chứng B thiếu helper mới | `False`, thiếu `ly_do_nen_hong` |

Dòng 433 giữ wrapper, dòng 434 kiểm code object, dòng 436–438 kiểm đúng liên kết thực thi rồi mới chuyển sang kiểm hàm bên trong. Lời khai A3a khớp công cụ.

Không tự tạo biến thể phá liên kết closure theo giới hạn của prompt.

### F12 · `a5-thieu-context-va-provenance`

**Vị trí**

- `ops/specs/wp1967-nen-r2.md:119–126,153`
- `.github/workflows/ci.yml:774–780`
- `.claude/dev/chay-cong-windows.ps1:683–684`
- `.claude/dev/packet_loop.py:2589,3097–3142,4062`

Chạy `rg -n 'ci_duong_nhanh_test|ci-duong-nhanh selftest|chay-cong-windows'` trên các nguồn liên quan và đọc cấu trúc workflow bằng Python/PyYAML, `rc=0`.

| Nguồn | Kết quả tự đo |
|---|---|
| `ci.yml` | Đúng một bước thực thi `python ops/ci_duong_nhanh_test.py` |
| Job | `gate-ops` |
| Điều kiện | `runner.os == 'Linux'` |
| Script Windows | 0 lần xuất hiện đường dẫn `ci_duong_nhanh_test.py` |
| Script Windows dòng 684 | Khai rõ `KHÔNG CHẠY` cho `ci-duong-nhanh selftest` |

Đã quét thêm các nghĩa vụ cùng lớp A5:

- Năm context Ubuntu khớp `CHECK_BAT_BUOC`.
- K2 tại dòng 4062 chỉ truyền danh sách canonical.
- Đặc tả yêu cầu đối chiếu độc lập closure bổ sung của lease theo I7.
- Bốn mốc provenance, Windows local, Windows CI và M9 được tách riêng.
- Không còn lời khai dùng kết quả script Windows để chứng minh bộ test đường nhanh đã chạy.

## 3. Bảng lớp

| `class_slug` | ID nguồn | Lịch sử | Trạng thái | Mức mở | Cách vá và phép kiểm đóng |
|---|---|---|---|---|---|
| `so-khong-bao-toan-hieu-luc` | F05 | Kế thừa, lượt 1 `a258360`, lượt 2 `9c01633` | `dong` | — | Khóa liên kết closure của wrapper, kiểm trực tiếp 3/3 wrapper và 255/255 hàm P |
| `a5-thieu-context-va-provenance` | F12 | Kế thừa, tái mở lượt 2 `9c01633` | `dong` | — | Sửa nguồn thực thi A5, đối chiếu workflow, script Windows và quy tắc I7 |

- Hai lớp mở lượt trước, hai lớp đã đóng thật.
- Tỷ lệ hội tụ `|F|/|U| = 2/2 = 100%`.
- Lớp mới mở = 0. Lớp tái mở = 0.
- **P0 = 0, P1 = 0, P2 = 0, P3 = 0.**

## 4. Kiểm toàn vẹn và bằng chứng

### Passed

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD 'HEAD^{tree}' refs/heads/ops/wp1967-nen-r2-spec` | 0 | Khớp cả ba OID |
| `git merge-base 8aec4bc8 HEAD` | 0 | Đúng B |
| `git diff --name-status 9c016330 0a3e7608` | 0 | Một rename, hai tệp thêm, một tệp sửa |
| `git diff --check` | 0 | Sạch |
| `git diff --check 9c016330 0a3e7608` | 0 | Sạch |
| `git diff --check 8aec4bc8 HEAD` | 0 | Sạch |
| `git diff --check --cached` | 0 | Sạch |
| `hashlib.sha256` trên Git blob và bản working tree | 0 | 5/5 khớp |
| `git apply --check ops/specs/wp1967-nen/ban-thu.patch` | 0 | Áp được |
| `git apply --numstat ops/specs/wp1967-nen/ban-thu.patch` | 0 | Một tệp, `+192/-24` |
| `python -B ops/specs/wp1967-nen/so.py --help` | 0 | `Kiểm A3a/A3b của wp1967-nen r2` |
| `python -B .claude/dev/packet_loop.py kiem-verdict ops/specs/wp1967-nen/review/verdict_lop/dac_ta-2.json --truoc ops/specs/wp1967-nen/review/verdict_lop/dac_ta-1.json` | 0 | `HỢP LỆ` |
| Kiểm AST và runtime P trong bộ nhớ | 0 | Đạt |
| `kiem_dot_bien_tren_t` và `kiem_tu_kiem` trên B/P trong bộ nhớ | 0 | `True`, `True` |
| Kiểm kê độc lập A3a | 0 | Khớp `dong_kiem_ke()` |
| `so.py a3b . 8aec4bc8 HEAD --ra-log .` | 2 | Từ chối đúng đường log trong kho |
| `loi_ruff_ci()` | 0 | Ba điểm kiểm contract, không lỗi |

**SHA-256 tự đo**

| Tệp | SHA-256 |
|---|---|
| `wp1967-nen-r2.md` | `67d4d26921e7ebbc3a9d3b3abbdaeb560fd1464991906126d8ed188d53680659` |
| `so.py` | `5a336afe713c1a246804ec9230111cd3f742448c480c043ec8a152f211420d27` |
| `ban-thu.patch` | `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6` |
| `do_cay.py` | `4c4904d06e13ec5a3466d7c907c12f90051969cc232a3440180bb89ac6632da9` |
| `do_nen.py` | `5b66150039f5c83b3de722ad43d3916d0806ea7fd7bc26139561c73470f8b8ed` |

Diff lượt 2 → 3:

```text
R085  ops/specs/wp1967-nen-r1.md → ops/specs/wp1967-nen-r2.md
A     ops/specs/wp1967-nen/review/dac-ta-2/VERDICT.md
A     ops/specs/wp1967-nen/review/verdict_lop/dac_ta-2.json
M     ops/specs/wp1967-nen/so.py
```

**Kiểm kê B và P**

| Chỉ số | B | P |
|---|---:|---:|
| Ca | 146 | 147 |
| Đột biến | 657 | 665 |
| Lượt đích | 677 | 685 |
| Đích khác nhau | 140 | 141 |
| Đích xuất hiện từ hai lần | 103 | 104 |

Chín đột biến A2 có đúng ca đích theo đặc tả và tạo chín kết quả biến đổi phân biệt trong tập A2. Bản thử nằm trong write set và trần kích thước.

### Failed

Không có phép kiểm nghiệm thu đặc tả nào thất bại sau khi hoàn tất phép đo.

### Skipped

Không có phép kiểm bị bỏ qua được tính đạt.

### Not run

- Full suite `ops/ci_duong_nhanh_test.py`.
- A1/A2 thực thi trên Linux, A3b trọn bộ, `do_cay.py` toàn tập và `do_nen.py`.
- `scripts/tl.py --selftest`.
- Windows local M3, Windows CI và full mutant audit M9.
- Các gate trên ứng viên thi công T tương lai.

### Not measured

- Bare Ruff lint. `python -B -m ruff --version` trả `rc=1` do thiếu module `ruff`.
- Lease hiện hành, GitHub CI, nguồn quyết định của chủ kho và tính hợp lệ thực tế của mục sổ Q6. Không gọi mạng.
- `origin/master` trong checkout đang ở `125fca1122cca342f62256484c9a2b18934fd5e0`, là tổ tiên của B. Đã xác minh trực tiếp B và blob được giao, chưa xác nhận trạng thái remote hiện hành.
- Không xác nhận lại thời gian chạy lịch sử hoặc mức tiết kiệm thực tế.
- Các kiểm tra B/P sử dụng nội dung trong bộ nhớ và ánh xạ đọc tệp. Chưa chứng nhận CLI A3a trên commit T thực.

## 5. ADR và điều kiện dừng

**Windows M3 — `required`.**

1. Bước 1 không khớp làn lưu trữ M8.
2. Bước 2 khớp `windows: required`. Bản thử cũng có năm dòng thêm chứa `encoding=` trong Python.
3. Dừng tại bước 2.

`_phan_loai_windows` trả `required` trên cả hai khoảng B → HEAD và lượt 2 → HEAD.

**M9 — `full_mutant_audit: required`.** Phạm vi thi công chạm `ops/**/*.py`. `_cham_m9` trả `True` trên cả hai khoảng đã đo.

**ADR-0069.** Đây là revision **2/3**, lời gọi review đặc tả **1/2 của r2**, lượt `dac_ta` thứ 3 liên tục. Đã đối chiếu lịch sử cục bộ của `wp2052` r1 → r2 và `wp2072` r1 → r2 → r3. Lượt này không mở thêm finding nên không tăng số lần xuất hiện theo Q4.

Giữ nguyên lịch sử kế thừa của F05 và F12. Mục sổ `#issuecomment-8136411308` được dẫn trong đặc tả, chưa kiểm readback GitHub.

**ADR-0067.** Giữ nguyên E5 đối với duyệt băm đặc tả, cấp lease, audit và duyệt merge. Verdict này chỉ xác nhận nội dung đặc tả trên SHA được giao.

## 6. Kết luận

Đặc tả r2 đủ nhất quán, đo được và khả thi trong write set một tệp. Hai lớp mở lượt trước đã đóng bằng phép đo độc lập.

Snapshot đầu và cuối giữ nguyên HEAD/tree. Working tree, index, untracked và ignored đều sạch tại các mốc quan sát. Không sửa tệp, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: approve
