# Review đặc tả `wp1967-nen` r1/g1 — lượt 1

**Đề nghị sửa đặc tả.** Còn 2 finding P2 và 1 finding P3. Phản chứng đổi tham số mặc định đã đạt, nhưng F05 vẫn còn một biểu hiện cùng lớp chưa được xử lý.

## 1. Định danh và phạm vi

| Trường | Kết quả |
|---|---|
| `reviewed_sha` | `a2583605322c4295a965f085f5d93bfb5bfe45bd` |
| Tree | `ac08c2c301d4c70b736a77cbaedf13dd8f9880d6` |
| Base B | `8aec4bc87e43cac11123010365650a0eeca369c4` |
| Nhánh | `ops/wp1967-nen-r1-spec`, checkout detached đúng SHA |
| `spec_sha256` | `d72d986480cefc651581d3629232abf746c230dd4dff522546eb47f509968658` |
| Review Class | `sensitive`, khớp classifier |
| Write set thi công | `ops/ci_duong_nhanh_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `11a5dc8bdcdb44919bcfbf80c45a5636` |
| Môi trường | Windows, Python 3.12.10, Git 2.56.0, sandbox `workspace-write` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ `run.json` tại thời điểm review |

## 2. Findings

### F05 · P2 · `so-khong-bao-toan-hieu-luc`

**A3a khai đối chiếu runtime rộng hơn phạm vi công cụ thực sự kiểm.**

- `ops/specs/wp1967-nen-r1.md:108`
- `ops/specs/wp1967-nen/so.py:388–448`
- `ops/ci_duong_nhanh_test.py:839–854,5388`

Đặc tả khai đối chiếu bytecode, bảng ngoại lệ và tham số mặc định với AST nguồn B cho mọi hàm ngoài vùng sửa. Tuy nhiên, `_khop_ham` chỉ được gọi cho `CA`, tám hàm lõi và hai helper mới nếu tồn tại.

**Bằng chứng tự đo.** Chạy `python -B -X utf8 -` trong scratch, kiểm kê `ast.FunctionDef` cấp mô-đun và chạy `kiem_rang_buoc_runtime` với các đột biến có sẵn, giữ nguyên nguồn P khi đối chiếu.

| Phép đo | Kết quả |
|---|---:|
| Hàm cấp mô-đun của B | 252 |
| Hàm ngoài vùng sửa | 249 |
| Hàm thực sự được so runtime với B | 151 |
| Hàm ngoài phạm vi kiểm runtime | **98** |
| Runtime P nguyên bản | `True` |
| `test_callee_mac_dinh_bo_nen` | `False` — đúng |
| `test_runner_khong_goi_ca` | `False` — đúng |
| `test_bo_patch_dict_o_helper_fixture` | **`True` — lọt** |

Với đột biến cuối, chữ ký code của `lease_that_het_han_hop_le` khác B. Các phép kiểm AST nguồn P, runtime, đột biến, tự kiểm phân hạng và kiểm kê vẫn cùng trả xanh khi dùng runtime đột biến với nguồn P nguyên bản.

Kiểm AST bắt được nếu sửa trực tiếp nguồn helper. Khoảng trống nằm ở lời khai bảo toàn **runtime**.

Ngoài ra, `so.py:443–447` dùng `hasattr` nên thiếu helper sẽ bỏ qua chính phép kiểm runtime ấy. Đo trực tiếp trên B, cả hai helper đều vắng nhưng hàm kiểm runtime trả `True`.

**Đề nghị sửa:** Đồng bộ phạm vi A3a với công cụ. Nếu giữ cam kết hiện tại, duyệt đủ các hàm ngoài vùng sửa, kiểm riêng các trường hợp có decorator và bắt buộc hai helper mới trên T. Khóa bằng phản chứng helper có sẵn cùng đối chứng P xanh. Tránh so dòng tuyệt đối giữa B và T gây đỏ giả khi chèn mã hợp lệ.

### F10 · P2 · `mien-k2-failed-sai-ma-e`

**Phạm vi E2 chưa loại trừ trường hợp xin miễn required check đã `failed`.**

- `ops/specs/wp1967-nen-r1.md:126,139–140`
- `docs/PROTOCOL_DA_PHIEN.md:1169–1175,1213–1222`

**Bằng chứng tự đo.** `rg -n 'miễn|mien_|E5' docs/PROTOCOL_DA_PHIEN.md` và đối chiếu toàn bộ các dòng E2/E5 trong đặc tả, `rc=0`.

Protocol phân biệt hai trường hợp:

- Mục chưa chạy hoặc chưa đo được, xin miễn theo đường E thuộc E2.
- Required check đã `failed`, xin `mien_cong:` có K2 thuộc **E5** theo dòng 1220–1221.

Dòng 139 đưa việc xin dòng miễn cổng ADR-0060 vào E2 mà thiếu ngoại lệ trên. Dòng 140 cũng không nêu trường hợp này. Executor có thể chọn sai mã thẩm quyền khi CI đã đỏ.

**Đề nghị sửa:** Tách rõ hai trường hợp tại `pham_vi_e`, dẫn chiếu §10.2.3. Kiểm đóng bằng bảng quyết định cho `not_run`, `not_measured`, `skipped` và `failed`. Giữ nguyên kết quả gốc và yêu cầu miễn đúng cổng, đúng SHA.

Đây là lỗi phân loại quyền miễn CI, tách biệt với lớp cũ về xin nâng trần vòng vá.

### F11 · P3 · `so-help-sai-packet-revision`

- `ops/specs/wp1967-nen/so.py:556`

**Bằng chứng tự đo:**

`python -B ops/specs/wp1967-nen/so.py --help` trả `rc=0` và in:

```text
Kiểm A3a/A3b của wp1967 r3
```

Định danh đã cũ, khác `wp1967-nen r1` ở dòng 1.

**Đề nghị sửa:** Đồng bộ mô tả CLI với định danh hiện hành, kiểm lại `--help` và cập nhật SHA-256 công cụ trong đặc tả. Không thay đổi logic nghiệm thu.

## 3. Kiểm các lớp kế thừa

| Lớp | Kết quả độc lập |
|---|---|
| `so-khong-bao-toan-hieu-luc` | **Còn mở F05.** Đã sửa đúng tham số mặc định và bảng ngoại lệ, còn thiếu độ phủ runtime như trên. |
| `a5-thieu-context-va-provenance` | Đạt ở phạm vi đặc tả. A5 tách đúng K2 và closure bổ sung, dẫn đúng I7. |
| `log-a3b-khong-neo-lan-chay` | Không phát hiện hồi quy qua đọc mã và kiểm đường từ chối log trong kho. Chưa chạy trọn bộ. |
| `e2-trai-tran-dung-som` | Không phát hiện hồi quy về trần. Dòng 135–138 phân biệt đúng Q2, Q3 và Q4. |

Đối với **F07**, đã đối chiếu `.claude/dev/packet_loop.py:2589,2776,3097–3142,4062` và các ca `r834` được dẫn. Năm context khớp. Quy tắc chọn run, attempt, job, app, suite, check-run mới nhất trên T và từ chối dữ liệu thiếu đã được thể hiện đầy đủ.

Đối với neo vị trí A3a, kiểm kê 139 đột biến cũ trên chính tệp test cho kết quả 133 trường hợp ngoài vùng sửa, 4 trường hợp trong hàm được sửa và 2 ánh xạ dịch chuyển. Lời khai về hai mức ngữ cảnh khớp công cụ.

Đây là lượt 1 của packet kế nhiệm nên `doi_chieu` chính thức rỗng theo ADR-0069 Q5.

## 4. Bảng lớp

| `class_slug` | ID | Mức mở | Nguồn | Cách đóng |
|---|---|---|---|---|
| `so-khong-bao-toan-hieu-luc` | F05 | P2 | Kế thừa, lượt 1 `a258360` | Kiểm đủ phạm vi runtime đã cam kết, phản chứng helper phải đỏ |
| `mien-k2-failed-sai-ma-e` | F10 | P2 | Lượt 1 `a258360` | Phân biệt E2/E5 theo trạng thái check |
| `so-help-sai-packet-revision` | F11 | P3 | Lượt 1 `a258360` | `--help` đúng packet và revision |

**Tổng cộng:** 3 lớp mở, 3 findings. P0 = 0, P1 = 0, P2 = 2, P3 = 1.

F05 đã mang hai lần xuất hiện nền. Theo ADR-0069 Q3–Q4, lượt này là lần xuất hiện thứ ba theo cách đếm kế thừa. Phiên điều phối cần ghi mục sổ `xet_lai_cach_lam` mới neo `lop=so-khong-bao-toan-hieu-luc loai=dac_ta luot=1` trước lượt tiếp theo.

## 5. Bảng đo và giới hạn

| Trạng thái | Phép đo | Kết quả |
|---|---|---|
| Passed | SHA-256 năm tệp bằng `hashlib.sha256` trên Git blob và checkout | 5/5 khớp |
| Passed | `git diff --check 8aec4bc87 HEAD` | `rc=0` |
| Passed | `git apply --check` trên bản sao B ngoài kho | `rc=0` |
| Passed | `git diff --numstat B P` | 1 tệp, `+192/-24` |
| Passed | Kiểm kê B bằng Python | 146 ca, 657 đột biến, 677 lượt đích, 140 đích khác nhau |
| Passed | `so.py a3a` với `T == B` | `rc=1`, `KET QUA: TRUOT` đúng kỳ vọng |
| Passed có giới hạn | `so.main(['a3a', …])` trên tree P | `rc=0`, 8/8 mục đạt, 147 ca và 665 đột biến |
| Passed | `do_cay.py` với tên lạ | `rc=2` |
| Passed có giới hạn | `do_cay.py` trên B với `t02`, `t94a`, `t146` sau khi khởi tạo `platform.system()` trước | `rc=0`, 3 ca xanh, không đổi cây |
| Passed | `chay_tap_dot_bien` trên tám đột biến mới | `(8, [])` |
| Passed | Biên nhận riêng `t1967` và `t97` | Baseline `rc=0`, cả 9 đột biến `rc=3`, đúng dấu `DO`, kênh hết hạn rỗng |
| Passed | `so.py a3b` với đường log trong kho | `rc=2`, từ chối đúng |
| Passed | `loi_ruff_ci()` | `rc=0`, 3 điểm kiểm, 0 lỗi |
| Failed | Phản chứng runtime helper F05 | Trả `True` dù chữ ký khác |
| Failed | Lần chạy trực tiếp `do_cay.py` trên Windows | `RecursionError`, đã dừng tiến trình, `rc=4294967295` |
| Skipped | Không có ca được tính đạt từ trạng thái bỏ qua | — |
| Not run | Full suite, A3b đầy đủ, `do_nen.py`, toàn bộ 140 ca `do_cay.py`, Windows M3 và M9 | Theo phạm vi review |
| Not measured | Bare Ruff lint | `python -B -m ruff --version` trả `rc=1`, thiếu module |
| Not measured | GitHub, lease hiện hành, provenance CI thật và remote mới nhất | Không gọi mạng |

**Giới hạn phép đo P:** Để tuân thủ yêu cầu không commit, tôi dựng P bằng index và object store tạm ngoài checkout. Tree P là `508290a7f21931dbb24a9622c17da370a2efd5cc`. Phép đo dương A3a dùng bộ chuyển đối số trong bộ nhớ để nhận tree thay cho commit ở bước phân giải P. Archive cũng được thu gọn do dung lượng đĩa, giữ đủ các tệp đột biến sử dụng. Kết quả này chưa chứng nhận nguyên trạng CLI trên một commit T thực.

## 6. Đối chiếu ADR và kết luận

- **ADR-0053, ADR-0055:** Hai OID khai báo khớp lịch sử first-parent cục bộ, phép kiểm tồn tại tại commit và cha lần lượt trả `0/128`. Chưa xác nhận ref vừa fetch. Bản thử vẫn nằm trong cả trần kích thước bảo thủ.
- **ADR-0060 M3:** Bước 1 không khớp làn lưu trữ. Bước 2 khớp `windows: required` và dòng mã liên quan. Chốt **`required`**, dừng tại bước 2.
- **ADR-0060 M9:** **`full_mutant_audit: required`**. Đã gọi trực tiếp classifier trên cả diff đặc tả và P, đều trả `True`.
- **ADR-0067:** Giữ E5 đối với duyệt băm, cấp lease, audit và duyệt merge. Cần sửa F10.
- **ADR-0068, ADR-0069:** Bốn slug kế thừa và hai lần nền khớp Q3 theo lịch sử được giao. Không được đặt lại bộ đếm F05.

Snapshot đầu và cuối giữ nguyên HEAD/tree. `git status`, diff working tree, diff index, danh sách untracked và ignored đều trả `rc=0`, đầu ra rỗng. Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
