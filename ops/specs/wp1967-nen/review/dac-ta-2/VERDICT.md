# Review đặc tả `wp1967-nen` r1/g1 — lượt 2/2

**Đề nghị sửa đặc tả.** Còn hai finding P2. F05 đã đạt cả năm phép thử được giao nhưng vẫn thiếu kiểm chứng liên kết runtime của ba wrapper. F10 và F11 đã đóng.

## 1. Định danh và phạm vi

| Trường | Kết quả |
|---|---|
| `reviewed_sha` | `9c016330f46e5aedd8843501be549dd29c0cd67f` |
| Tree | `e7c2933bd05abb31828fbac6268f2811c71df2e8` |
| Base B | `8aec4bc87e43cac11123010365650a0eeca369c4` |
| Nhánh | `ops/wp1967-nen-r1-spec`, detached HEAD đúng SHA |
| `spec_sha256` | `f23dbe7ddef803f917dd2f7c7ce4c6aa4584f7e48584beadc22264078fa07197` |
| Review Class | `sensitive`, khớp classifier |
| Write set thi công | `ops/ci_duong_nhanh_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `42f1f1835c604e7b96561340f10afcaf` |
| Môi trường | Windows, Python 3.12.10, Git 2.56.0.windows.4, sandbox `workspace-write` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ `run.json` tại thời điểm review |

Review độc lập, chỉ đọc, không gọi mạng.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `a2583605322c4295a965f085f5d93bfb5bfe45bd`.

| ID | Mức cũ | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| F05 | P2 | **VÁ HỜ** | Đã duyệt 255/255 hàm và đối chiếu 249/249 hàm ngoài vùng sửa. Cả năm đối chứng đạt. Còn thiếu kiểm liên kết giữa closure thực thi của wrapper và `__wrapped__`. |
| F10 | P2 | **ĐÃ VÁ THẬT** | `rg -n 'E[25]\|mien_\|miễn\|skipped\|failed'` và đối chiếu protocol, `rc=0`. Dòng 139–145 phân biệt đúng E2/E5. |
| F11 | P3 | **ĐÃ VÁ THẬT** | `python -B ops/specs/wp1967-nen/so.py --help`, `rc=0`, in `Kiểm A3a/A3b của wp1967-nen r1`. |

### F05 — kết quả phản chứng bắt buộc

Chạy `python -B -X utf8 -`, dựng P trong bộ nhớ từ B và `ban-thu.patch`, kiểm blob bằng `git hash-object --stdin`. Blob P là `78fef33b591ae0d9e817ba1c1b52584a804a3279`.

| Đầu vào `kiem_rang_buoc_runtime` | Mong đợi | Thực đo |
|---|---|---|
| P nguyên bản | `True` | `True` |
| `test_bo_patch_dict_o_helper_fixture` | `False` | `False`, lệch bytecode `lease_that_het_han_hop_le` |
| `test_callee_mac_dinh_bo_nen` | `False` | `False`, lệch tham số mặc định |
| `test_runner_khong_goi_ca` | `False` | `False`, lệch bytecode runner |
| B thiếu hai helper mới | `False` | `False`, thiếu `ly_do_nen_hong` |

Lệnh đo hoàn tất `rc=0`. Kiểm kê bằng `ast` và `sys.setprofile` cho kết quả:

- B có 252 hàm, P có 255 hàm cấp mô-đun.
- `_khop_ham` được gọi 265 lần, bao phủ 255 tên khác nhau.
- Đủ 249 hàm ngoài vùng sửa được so với B.
- Tám hàm lõi và hai helper bắt buộc đều được kiểm lại.
- Ba lần chạy `PYTHONHASHSEED=1,42,1234` đều `rc=0`, cho cùng SHA-256 chữ ký code `bc17bc1c2a98fb9a53be3d1e7832b646dfee1a6a18938c3cf0419c832cb75442`.

### F10 — bảng quyết định đã kiểm

| Trạng thái | Mã | Kết quả |
|---|---|---|
| `not_run` | E2 | Đúng |
| `not_measured` | E2 | Đúng |
| `skipped` | E2 | Đúng, giữ trạng thái gốc |
| Required check `failed`, xin `mien_cong:` có K2 | E5 | Đúng, giữ kết quả `failed` |

Đã đối chiếu `docs/PROTOCOL_DA_PHIEN.md:1150–1154,1169–1175,1213–1222` và `ops/specs/wp1967-nen-r1.md:121,126,139–145`. Không còn câu đưa miễn required check đã failed vào E2.

## 3. Findings còn mở

### F05 · P2 · `so-khong-bao-toan-hieu-luc`

**A3a chưa kiểm liên kết giữa hàm thực thi của wrapper và hàm được đối chiếu với AST.**

- `ops/specs/wp1967-nen-r1.md:108,152`
- `ops/specs/wp1967-nen/so.py:405–408,426–442`
- `ops/ci_duong_nhanh_test.py:426–427,2070–2071,4222–4223`

Dòng 432 kiểm identity của code object wrapper. Dòng 434 chuyển biến `ham` sang `__wrapped__`. Phép kiểm `__closure__` ở dòng 437 vì thế áp dụng cho hàm bên trong.

Trong Python 3.12.10, wrapper thực thi lấy `func` từ closure bằng `LOAD_DEREF`. Code object của wrapper và thuộc tính `__wrapped__` chưa chứng minh rằng `func` trỏ đúng hàm đã kiểm.

**Bằng chứng tự đo.** Chạy `python -B -X utf8 -` với `dis.get_instructions`, `inspect.getclosurevars` và `sys.settrace` trên P nguyên bản, `rc=0`.

| Phép đo | Kết quả |
|---|---|
| Wrapper khác nhau | 3 |
| Code object wrapper khác nhau | 1 |
| Hàm thực thi trong closure khác nhau | 3 |
| Opcode lấy hàm thực thi | `LOAD_DEREF func` |
| Đối tượng tại dòng 432, 434 | Wrapper, 3/3 |
| Đối tượng tại dòng 437, 439 | Hàm bên trong, 3/3 |
| Phép kiểm đối chiếu closure wrapper với `__wrapped__` | 0 |

Cả `kho_that`, `_cay_tam`, `kho_bong` trên P hiện đều có liên kết đúng. Khoảng trống nằm ở khả năng A3a xác nhận liên kết đó trên T. Đây là cùng cơ chế thiếu bảo toàn runtime của F05.

**Đề nghị sửa**

- Tại `_khop_ham`, giữ lại wrapper để xác minh hàm thực thi trong closure trùng đối tượng `__wrapped__` trước khi kiểm chữ ký hàm bên trong.
- Khóa bằng đối chứng P xanh và một ca kiểm liên kết wrapper không còn đồng nhất với hàm được đối chiếu AST.
- Phân biệt closure hợp lệ của wrapper với yêu cầu `__closure__ is None` của hàm bên trong, tránh làm đỏ giả cả ba context manager.
- Cập nhật băm `so.py` và phạm vi cam kết A3a tương ứng.

Tôi chỉ đo cấu trúc runtime hiện có, không tự tạo biến thể phá liên kết.

### F12 · P2 · `a5-thieu-context-va-provenance`

**A5 khai sai nguồn thực thi của bộ test đường nhanh.**

- `ops/specs/wp1967-nen-r1.md:123–124`
- `.github/workflows/ci.yml:774–780`
- `.claude/dev/chay-cong-windows.ps1:52–55,155,683–684`

Dòng 123 khai cả `ci.yml` và `chay-cong-windows.ps1` chạy `ops/ci_duong_nhanh_test.py` trên Linux.

**Bằng chứng tự đo.**

`rg -n 'ci_duong_nhanh_test|ci-duong-nhanh selftest|chay-cong-windows'` trên đặc tả và hai nguồn thực thi, `rc=0`. Đọc thêm cấu trúc workflow bằng Python/PyYAML, `rc=0`.

| Nguồn | Thực đo |
|---|---|
| `ci.yml` | Job `gate-ops`, điều kiện `runner.os == 'Linux'`, lệnh `python ops/ci_duong_nhanh_test.py` |
| `chay-cong-windows.ps1` | 0 lần xuất hiện đường dẫn tệp test |
| Script Windows dòng 684 | In rõ `KHÔNG CHẠY` cho `ci-duong-nhanh selftest` |

Đây là lời khai sai về nguồn bằng chứng nghiệm thu. Nếu dùng script Windows để chứng minh bộ test này đã thực thi, A5 sẽ ghi nhận sai phạm vi đo.

**Đề nghị sửa**

- Tại A5 dòng 123, ghi rõ workflow Linux thực thi bộ test và script Windows khai bỏ bước đó.
- Giữ nguyên nghĩa vụ Windows local M3, Windows CI và provenance Linux riêng biệt.
- Kiểm đóng bằng đối chiếu ba nguồn trên, xác nhận không lấy kết quả script Windows làm bằng chứng chạy bộ test đường nhanh.
- Tránh phát sinh yêu cầu sửa script Windows hoặc workflow ngoài write set.

## 4. Bảng lớp

| `class_slug` | ID | Nguồn | Trạng thái | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `so-khong-bao-toan-hieu-luc` | F05 | Kế thừa, lượt 1 `a258360`, lượt 2 `9c01633` | `mo` | P2 | Kiểm đủ chữ ký và liên kết thực thi của cả ba wrapper |
| `mien-k2-failed-sai-ma-e` | F10 | Lượt 1 `a258360` | `dong` | — | Bảng bốn trạng thái khớp §10.2.3 |
| `so-help-sai-packet-revision` | F11 | Lượt 1 `a258360` | `dong` | — | CLI đúng packet/revision, băm công cụ khớp |
| `a5-thieu-context-va-provenance` | F12 | Kế thừa, tái mở lượt 2 `9c01633` | `mo` | P2 | Đối chiếu nguồn thực thi Linux và phạm vi Windows |

- Ba lớp mở lượt trước, hai lớp đã đóng thật. Tỷ lệ `|F|/|U| = 2/3 = 66,67%`.
- Một lớp kế thừa tái mở, không tính vào tử số.
- **Hai lớp mở, hai finding mở. P0 = 0, P1 = 0, P2 = 2, P3 = 0.**

## 5. Kiểm toàn vẹn và bằng chứng

| Trạng thái | Lệnh hoặc phép đo | Kết quả |
|---|---|---|
| Passed | `git rev-parse HEAD 'HEAD^{tree}' ops/wp1967-nen-r1-spec` | `rc=0`, đúng cả ba OID |
| Passed | `git diff --name-status a2583605 9c016330` | `rc=0`, đúng bốn tệp |
| Passed | `git diff --check` và hai khoảng `a2583605..9c016330`, `8aec4bc8..9c016330` | Đều `rc=0` |
| Passed | `Get-FileHash` và `hashlib.sha256` trên Git blob | 5/5 khớp |
| Passed | `git apply --check ops/specs/wp1967-nen/ban-thu.patch` | `rc=0` |
| Passed | `git apply --numstat` | `rc=0`, một tệp `+192/-24` |
| Passed | `python -B .claude/dev/packet_loop.py kiem-verdict ops/specs/wp1967-nen/review/verdict_lop/dac_ta-1.json` | `rc=0`, `HỢP LỆ` |
| Passed | `python -B ops/specs/wp1967-nen/so.py --help` | `rc=0`, đúng định danh |
| Passed | Kiểm kê B | 146 ca, 657 đột biến, 677 lượt đích, 140 đích, 103 đích lặp |
| Passed | Kiểm kê P | 147 ca, 665 đột biến, 141 đích |
| Passed | Kiểm AST, runtime và năm đối chứng bắt buộc | `rc=0`, đúng kết quả từng đối chứng |
| Passed | `kiem_dot_bien_tren_t`, `kiem_tu_kiem`, kiểm kê độc lập trên P trong bộ nhớ | `rc=0`, đều đạt |
| Passed | `so.py a3b ... --ra-log .` | `rc=2`, từ chối đúng đường log trong kho |
| Passed | `loi_ruff_ci()` | `rc=0`, ba điểm kiểm, không lỗi |
| Failed | Đối chiếu liên kết runtime wrapper F05 | Công cụ chưa kiểm liên kết thực thi |
| Failed | Đối chiếu nguồn thực thi A5 | Lời khai dòng 123 không khớp script |
| Skipped | Không có phép đo bỏ qua được tính đạt | — |
| Not run | Full suite, A3b đầy đủ, A1/A2 thực thi lại, `do_nen.py`, `do_cay.py` toàn tập, Windows M3, M9 | Theo phạm vi review đặc tả |
| Not measured | Bare Ruff lint | `python -B -m ruff --version` trả `rc=1`, thiếu module |
| Not measured | GitHub, lease hiện hành, mục sổ Q6 và provenance CI thật | Không gọi mạng |

Diff lượt 1 → 2 gồm đúng hai tệp sửa và hai tệp thêm:

```text
M ops/specs/wp1967-nen-r1.md
A ops/specs/wp1967-nen/review/dac-ta-1/VERDICT.md
A ops/specs/wp1967-nen/review/verdict_lop/dac_ta-1.json
M ops/specs/wp1967-nen/so.py
```

Ba tệp `ban-thu.patch`, `do_cay.py`, `do_nen.py` giữ nguyên byte. SHA-256 `so.py` là `2a7f4ba0744b947892e2f43088b981e3da8c86501196b2e5939dbf53545661a0`.

Phép đo P sử dụng nội dung trong bộ nhớ. Các hàm kiểm đột biến và tự kiểm đọc qua ánh xạ đường dẫn B/P trong bộ nhớ. Chưa chứng nhận nguyên trạng CLI A3a trên commit T thực.

## 6. ADR và điều kiện dừng

- **M3 Windows — `required`.** Bước 1 không khớp làn lưu trữ M8. Bước 2 khớp `windows: required`, bản thử cũng thêm dòng `encoding=` trong Python. Dừng tại bước 2. Classifier trả `required`.
- **M9 — `full_mutant_audit: required`.** Diff chạm `ops/**/*.py`. `_cham_m9` trả `True` trên cả khoảng B → lượt 2 và lượt 1 → lượt 2.
- **ADR-0067.** Giữ E5 đối với duyệt băm, cấp lease, audit và duyệt merge. F10 đã đóng.
- **ADR-0068/0069.** F05 là lần xuất hiện thứ tư theo đếm kế thừa. Lớp A5 tái mở là lần thứ ba theo cùng cách đếm. Cần bảo toàn lịch sử và ghi nhận nghĩa vụ `xet_lai_cach_lam` tương ứng.
- **ADR-0069 Q2–Q3.** Đã sử dụng lượt Codex review đặc tả thứ hai của r1 mà vẫn cần sửa và review tiếp. Chạm trần lời gọi trên revision này, áp đường tách Q3 mục 2. Không xin nâng trần, không mở lượt thứ ba cho r1.

Snapshot đầu và cuối giữ nguyên HEAD/tree. Kiểm tra working tree, index, untracked và ignored đều `rc=0`, đầu ra rỗng. Không sửa tệp, không commit, không ghi GitHub.

KET_LUAN: changes_requested
