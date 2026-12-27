# Báo cáo review mã độc lập `ma-2` — Packet `wp1923` r3 (`g2`)

## 1. Định danh lượt review và mỏ neo Git

- **Packet:** `wp1923` (revision `3`, thế hệ kế nhiệm `g2`, Issue `#1923`, Draft PR `#2010`, lease `wp1923-r3-g2-claude`, Mission `#1814` Pha B2b-2a)
- **Loại / lượt:** `ma-2`
- **Kết luận (`KET_LUAN`):** **`approve`** (`0` P0, `0` P1, `0` P2, `0` P3 mở; đóng thật `F01` từ `ma-1`)
- **Thời điểm UTC:** `2026-12-27T01:42:30Z`
- **Kho chỉ đọc đã kiểm:** `C:\Users\ThangHD\tl-work\wp1897-review`
  - **Reviewed candidate (`HEAD`):** `245394140faf81b0d72ca880a32b3db7c9c54afc`
  - **Tree (`HEAD^{tree}`):** `ec871b72b26e6e57951b7668969e1baf488fa425`
  - **Immutable acceptance baseline / parent (`HEAD~1`):** `804d56e31001339f8f05387c4b0ce3245a1978d9`
  - **Commit lượt trước `ma-1`:** `b3bd52e8b185aa060be6f55383adccaba5a622be` (đã đối chiếu trực tiếp qua `git diff b3bd52e8..24539414`)
- **Đặc tả đóng băng đối chiếu:** `C:\Users\ThangHD\tl-work\wp1923-bundle-m2\wp1923-r3.md` (đã đọc toàn văn 203 dòng qua công cụ đọc tệp; neo `spec_sha256` do prompt cấp: `84d2014cf19dd7305f3fc2e3b3201d3c67a9510bfdd41d688e30638f366c1ecd` — xem mục 8.4 về giới hạn sandbox khi chạy shell hash ngoài workspace)
- **Hồ sơ lượt trước `ma-1` đối chiếu:**
  - Verdict JSON: `C:\Users\ThangHD\tl-work\wp1923-bundle-m2\ma_1_ket_qua.json` (bản sao đối chứng trong scratch đạt đúng `862` byte, `sha256: 49d3e75b360ce2efb4a92f5cca3504524c35e6e57ce2408b2a8531b3b901dc16`)
  - Báo cáo: `C:\Users\ThangHD\tl-work\wp1923-bundle-m2\ma_1_report.md`
- **Danh tính Reviewer thực tế (`docs/PROTOCOL_DA_PHIEN.md` §8.1):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `model` (khai từ cấu hình phiên): `Gemini Neon (XHigh)`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - `sandbox_mode`: chạy trong sandbox chuẩn Windows, đối xử checkout `C:\Users\ThangHD\tl-work\wp1897-review` hoàn toàn chỉ đọc (mọi script phản chứng và bản sao kiểm định đặt tại thư mục scratch ngoài repo, luôn chạy Python với `-B`, không chạy `scripts/tl.py --selftest`). Ảnh chụp đầu/cuối xác nhận `HEAD`, `tree`, `git status --porcelain --untracked-files=all == ""`, `0` tệp `.pyc`, `0` thư mục `__pycache__` (ghi nhận giới hạn theo §8.2: ảnh chụp đầu/cuối chỉ chứng minh delta quan sát được ở hai mốc).
- **Bản ghi JSON `verdict_lop.v1`:** `C:\Users\ThangHD\tl-work\wp1923-runs-m2\b0aa5d9a\ket-qua.json` (`1811` byte, `sha256: acbd83dd963bf5cb5f107647dca0b6b91aaf9d4fd6c4dc40621ed1d042652b71` đo trên bản sao byte-identical trong scratch; đã qua kiểm `python -B .claude/dev/packet_loop.py kiem-verdict <ket-qua.json> --truoc <ma_1_ket_qua.json>` trả `rc=0`, `kiem-verdict HỢP LỆ: wp1923 ma-2 ket_luan=approve`).
  - *Ghi chú vận hành về `{KET_QUA_FILE}`:* `prompt.snapshot` giữ nguyên chỗ giữ `{KET_QUA_FILE}` vì `launcher.py` chỉ thay `{KET_QUA_FILE}` trong danh sách đối số lệnh (`a.lenh`), không thay bên trong nội dung tệp `--prompt-file` (và `run.json` của lượt `b0aa5d9a` không ghi `ket_qua_tep`). Tệp verdict JSON đã được ghi tại đường dẫn chuẩn của thư mục lượt theo `launcher.py` (`_TEN_KET_QUA = "ket-qua.json"`): `C:\Users\ThangHD\tl-work\wp1923-runs-m2\b0aa5d9a\ket-qua.json`.

---

## 2. Phân loại Review Class, Windows (`ADR-0060` M3) và `full_mutant_audit` (`ADR-0060` M9)

- **Review Class (đo máy bằng `ops/lease_publish.py::_tinh_lop_tu_write_set`):** **`sensitive`** (khớp khai báo `review_class: sensitive` trong đặc tả `wp1923-r3.md`).
- **Windows (`ADR-0060` M3 — xét đúng thứ tự, dừng ở bước đầu tiên khớp; đồng thời đo máy trực tiếp bằng `.claude/dev/packet_loop.py::_phan_loai_windows`):**
  1. Bước 1 (PR làn lưu trữ M8): không khớp.
  2. Bước 2 (`required` khi diff chạm `*.ps1`, `*.cmd`, `*.bat`, `*.sh`, `scripts/deploy-*`, `.claude/dev/**`, `.github/workflows/**`, hoặc thêm/sửa dòng chứa `pathlib`, `encoding=`, `subprocess`, ...): **KHỚP** — diff sửa `ops/vm/cap-nhat-cong-cu.ps1`, `ops/vm/cap-nhat-cong-cu_test.ps1` và tạo mới `ops/tool_manager/test_dong_bo_ghim.py` có `from pathlib import Path` và `encoding="utf-8"`.
  ⇒ **Chốt:** **`windows: required`** (`_phan_loai_windows` trả `'required'`; dừng tại bước 2; cần lượt đo ghép cặp `base` vs `candidate` trên Desktop & ASUS theo `ADR-0060` M3/M4/K6).
- **`full_mutant_audit` (`ADR-0060` M9 / `K7` — đo máy trực tiếp bằng `.claude/dev/packet_loop.py::_cham_m9`):** **`full_mutant_audit: required`** (`_cham_m9` trả `True` vì diff tạo mới `ops/tool_manager/test_dong_bo_ghim.py` thuộc `ops/**/*.py`).

---

## 3. Xác minh phạm vi `A1`, trần `ADR-0053` và định dạng

| Hạng mục | Yêu cầu (`wp1923-r3.md` A1 / `ADR-0053`) | Kết quả đo trực tiếp trên `24539414` | Trạng thái |
|---|---|---|---|
| Tập tệp diff (`804d56e3..HEAD`) | Đúng 3 tệp `write_set` | `ops/tool_manager/test_dong_bo_ghim.py`, `ops/vm/cap-nhat-cong-cu.ps1`, `ops/vm/cap-nhat-cong-cu_test.ps1` (`3 <= 6`) | ĐẠT |
| Kích thước (`git diff --numstat`) | `<= 450` dòng thêm (`ADR-0053@8ab10079...`) | `249/0` + `58/1` + `90/4` = **`+397/-5`** (`397 <= 450`, không cần `nang_tran`) | ĐẠT |
| OID land trần `ADR-0053` & `ADR-0055` | Có mặt tại OID, vắng ở `^1`, thuộc tổ tiên `HEAD` | `ADR-0053@8ab10079`: `at_oid_rc=0`, `p1_rc=128`, `is_ancestor_HEAD_rc=0`; `ADR-0055@d2e3052d`: `at_oid_rc=0`, `p1_rc=128`, `is_ancestor_HEAD_rc=0` | ĐẠT |
| Tệp lease trên nhánh mã | `0` tệp lease trong diff | `git diff --name-only 804d56e3..HEAD -- ops/leases/` trả rỗng | ĐẠT |
| `git diff --check` | `rc=0` | `rc=0`, stdout rỗng | ĐẠT |
| Mã hóa / EOL / BOM (3 tệp) | UTF-8 strict, LF, không BOM | Cả 3 tệp: `utf8=True`, `bom=False`, `cr=False`, `ends_lf=True` (`56134B/780L`, `84628B/1220L`, `15218B/249L`) | ĐẠT |

---

## 4. ĐỐI CHIẾU LƯỢT TRƯỚC (`ma-1` -> `ma-2`, `docs/PROTOCOL_DA_PHIEN.md` §8 & §8.3, `ADR-0068` Q1)

Delta thực tế giữa `ma-1` (`b3bd52e8b185aa060be6f55383adccaba5a622be`) và `ma-2` (`245394140faf81b0d72ca880a32b3db7c9c54afc`) chỉ chạm duy nhất tệp `ops/tool_manager/test_dong_bo_ghim.py` (`+23/-4` dòng, nâng tệp từ `230` lên `249` dòng `<= 255`); hai tệp PowerShell (`ops/vm/cap-nhat-cong-cu.ps1` và `ops/vm/cap-nhat-cong-cu_test.ps1`) giữ nguyên từng byte so với `ma-1` (và vẫn được kiểm chứng độc lập lại trong lượt này).

| `finding_id_truoc` | `class_slug` | Nguồn lượt / SHA | Nhãn đối chiếu (`PROTOCOL` §8) | Bằng chứng đo độc lập trên `245394140faf81b0d72ca880a32b3db7c9c54afc` |
|---|---|---|---|---|
| `F01` | `bo-dem-duong-gia-khi-doc-tep-loi` | `ma-1` / `b3bd52e8b185aa060be6f55383adccaba5a622be` | **`ĐÃ VÁ THẬT`** | 1. **Sửa đúng cơ chế tại `ops/tool_manager/test_dong_bo_ghim.py:145-148`:** thay `except HONG as e: loi_tep, dat = [str(e)], san` bằng `loi.append(f"{tep}: {e}")`, `dem.update({f"{tep}:{ten}": 0 for ten in san})`, `continue`.<br>2. **Đo trực tiếp toàn bộ 8/8 tệp `SAN_TEP` bị xóa trên `TemporaryDirectory()` (`probe_m3.py` `rc=0` và ca mới `A4` `L231-238`):** cả 8 tệp (`ops/cong_cu.yaml`, `ops/cai_cong_cu.sh`, `ops/codex_cloud_setup.sh`, `.claude/dev/chay-cong-windows.ps1`, `ops/environment/update-linux.sh`, `ops/environment/update-windows.ps1`, `.claude/dev/launcher.py`, `ops/vm/cap-nhat-cong-cu.ps1`) đều trả `len(loi) == 1`, mở đầu đúng `f"{tep}: "`, mọi bộ đếm của tệp bị xóa bằng đúng `0`, và toàn bộ bộ đếm của các tệp khác giữ nguyên giá trị nền.<br>3. **Đo trực tiếp đột biến `(17)` và `(18)` trên `ops/environment/update-linux.sh` (`probe_m3.py` và `A4` `L229`):** 0 dòng mốc (`0 dòng mốc`) và 2 dòng mốc (`2 dòng mốc`) đều trả `len(loi) == 1`, neo đúng `ops/environment/update-linux.sh: `, và `dem["ops/environment/update-linux.sh:PyYAML"] == 0` (trước đây ở `ma-1` trả dương giả `2`).<br>4. **Đo phản chứng đầu vào hỏng khác (`probe_m3.py`):** YAML hỏng kiểu ở `ops/cong_cu.yaml` (`jsonschema.cai.lenh: 123` sau khi `PyYAML.cai.lenh` hợp lệ) trả `len(loi) == 1` và `dem` cả 2 khóa `(PyYAML, jsonschema) == (0, 0)`; tệp có UTF-8 BOM ở `ops/cai_cong_cu.sh` trả `len(loi) == 1` (`có BOM`) và `dem["ops/cai_cong_cu.sh:PyYAML"] == 0`.<br>5. **Quét toàn lớp trên cả 3 tệp `write_set`:** xác nhận không còn bất kỳ nhánh ngoại lệ/lỗi nào gán bộ đếm dương giả trong `cap-nhat-cong-cu.ps1`, `cap-nhat-cong-cu_test.ps1`, hay `test_dong_bo_ghim.py` (`doc_khoa` `L118` trả `{0}`, `WF.iterdir()` `L120` giữ `0`, nhánh lỗi YAML workflow không gán giả số sàn).<br>6. **Suite đầy đủ:** `python -B -m unittest discover -s ops/tool_manager -v` đạt `53/53 OK` (`0` failed, `0` skipped). |

---

## 5. Thẩm định bổ sung trên `245394140faf81b0d72ca880a32b3db7c9c54afc` (chống drift A4 và hồi quy M1–M3)

### 5.1 Bản vá chống drift cho đột biến `(5)` trong `A4` (`ops/tool_manager/test_dong_bo_ghim.py:240-249`) — **0 finding**

- Mã tại `L240-249` xóa `ops-don-rac-lich.yml`, gọi `kiem_dong_bo(goc)`, sau đó chỉ xóa tiếp các tệp workflow khớp `"PyYAML" in van_ban and "jsonschema" not in van_ban and "ruff" not in van_ban` chừng nào chưa đạt đồng thời `dem["wf_files_PyYAML"] < 11` và `dem["wf_lines_PyYAML"] < 18`.
- Đã kiểm chứng thực thi trực tiếp trên 4 kịch bản độc lập (`probe_m3.py`, `rc=0`):
  1. **Nền `base 804d56e3` (`11` tệp / `18` dòng):** xóa đúng 1 tệp `ops-don-rac-lich.yml` → `files=10`, `lines=17`; vòng lặp `break` ngay ở vòng đầu (`0` tệp xóa thêm); `loi == ['.github/workflows/: wf_files_PyYAML = 10 < 11', '.github/workflows/: wf_lines_PyYAML = 17 < 18']`.
  2. **Bản sao mô phỏng `master` thêm 1 workflow `PyYAML==6.0.3` mới (`12` tệp / `19` dòng):** xóa `ops-don-rac-lich.yml` rồi `ops-danh-gia-gate.yml` → `files=10`, `lines=17`; `loi` giữ đúng 2 lỗi `wf_files_PyYAML` và `wf_lines_PyYAML`, `0` lỗi rò sang `jsonschema`/`ruff`/8 tệp/`khoa_cong_cu.json`.
  3. **Bản sao mô phỏng thêm 1 workflow `PyYAML==6.0.3` có `2` dòng `run:` (`12` tệp / `20` dòng):** xóa 3 tệp PyYAML-only → `files=9`, `lines=17`; `loi` vẫn khớp chính xác 2 lỗi ngưỡng PyYAML.
  4. **Chạy trọn lớp `A4.test_dot_bien_tren_ban_sao` trực tiếp trên `GOC` giả lập có +1 workflow `PyYAML==6.0.3` mới:** `testsRun=1, failures=0, errors=0`.
- Lưu ý quan sát phụ (không phải lỗi): `ops-don-ref.yml` có nhắc chuỗi `PyYAML` trong dòng chú thích `L102` nhưng không có `pip install` và không chứa `jsonschema`/`ruff`; nếu vòng lặp gặp tệp này thì việc xóa không ảnh hưởng bộ đếm nào và vòng lặp đi tiếp bình thường tới workflow `PyYAML` kế tiếp.

### 5.2 Dọn biến không dùng và vệ sinh tĩnh M3 (`ops/tool_manager/test_dong_bo_ghim.py`) — **0 finding**

- Đã xóa biến không dùng `A` tại `bang_dot_bien` (`L187`: `Y, J, R = (f"{t}=={khoa[t]}" for t in GOI)`).
- Kiểm tĩnh Python (`probe_m3.py`, `rc=0`): `ast.parse` + `compile` hợp lệ (`AST_OK=True`), `tokenize` `3722` token không lỗi, `0` lỗi whitespace (`W191`/`W291`/`W292`/`W293`/`W391`), `0` `F541`, `0` import không dùng (`UNUSED_IMPORTS={}`), `0` biến cục bộ không dùng (`UNUSED_LOCALS=[]`).
- Đếm thực tế trên kho thật: `loi == []`; `wf_files=(11, 6, 2)`, `wf_lines=(18, 13, 3)`; đủ `12` bộ đếm tệp ngoài workflow đạt sàn (`update-linux.sh:PyYAML=2`, `cap-nhat-cong-cu.ps1:PyYAML=2`, 10 khóa còn lại đều `1`).

### 5.3 Kiểm chứng không hồi quy trên M1 (`cap-nhat-cong-cu.ps1`) và M2 (`cap-nhat-cong-cu_test.ps1`) — **0 finding**

- **M1 (`ops/vm/cap-nhat-cong-cu.ps1`, `+58/-1` dòng):** không đổi byte so với `ma-1`; AST PowerShell `7.6.11` `0` lỗi (`6726` token); `11/11` probe phản chứng độc lập (`probe_m1_m2.ps1`: `spaces_plus_tab`, `double_bom`, `trailing_dot`, `triple_eq`, `nested_sibling`, `case_dup_pins`, `escaped_bs_dq`, `bs_in_sq`, `empty_sq_comment`, `inline_hash_no_space`, đối khớp `ops/cong_cu.yaml` thật `'6.0.3' == Read-BanGhim`) đều đạt (`PROBE_M1_ALL_OK=True`).
- **M2 (`ops/vm/cap-nhat-cong-cu_test.ps1`, `+90/-4` dòng):** không đổi byte so với `ma-1`; AST PowerShell `7.6.11` `0` lỗi (`12925` token); trọn bộ **`7/7` ca đa nền mới (`L101–166`) đạt `QUA`** trực tiếp trên Windows `pwsh 7.6.11`; nhánh Linux `if (-not $IsWindows)` giữ đủ `4` ca `nd_bootstrap_*` (`L484–496`) và bộ lọc `$shim` `'/Tools/Python312/' in sys.argv[0] and ten == 'python.exe'` cùng dọn `Env:CNCC_PY_LOG` trong `finally`.

---

## 6. Danh sách Finding mở (`P0–P3`)

- **Không có finding mở (`0` P0, `0` P1, `0` P2, `0` P3).**

---

## 7. Bảng lớp (`ADR-0068` Q1 / `docs/PROTOCOL_DA_PHIEN.md` §8.3)

- **Tổng hợp lượt `ma-2`:** `1` lớp (`0` mở, `1` đóng) · `0` biểu hiện còn mở (`0` P0, `0` P1, `0` P2, `0` P3).
- **Hội tụ theo lớp (`ma-1` -> `ma-2`):** đóng `1/1` lớp (`100%`), không phát sinh lớp mới.

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Nguồn lượt / SHA | Cách vá chung đã áp | Phép kiểm đóng lớp đã đo |
|---|---|---|---|---|---|---|
| `bo-dem-duong-gia-khi-doc-tep-loi` | `[]` | `dong` | `null` | `ma-1` (`b3bd52e8...`) → đóng tại `ma-2` (`245394140faf81b0d72ca880a32b3db7c9c54afc`) | Trong nhánh `except HONG as e:` (`ops/tool_manager/test_dong_bo_ghim.py:145-148`), ghi `loi.append(f"{tep}: {e}")`, đặt `dem[f"{tep}:{ten}"] = 0` cho mọi khóa của tệp lỗi rồi `continue` (không gán `dat = san`). | `probe_m3.py` (`rc=0`) và `A4` (`unittest`): xóa lần lượt `8/8` tệp `SAN_TEP`, đột biến `(17)`/`(18)` (`update-linux.sh` 0/2 mốc), YAML hỏng `ops/cong_cu.yaml`, BOM `ops/cai_cong_cu.sh` đều trả `len(loi) == 1` neo đúng tệp và `dem == 0` cho các khóa của tệp lỗi; quét toàn lớp 3 tệp `write_set` sạch; `unittest discover -s ops/tool_manager -v` đạt `53/53 OK`. |

---

## 8. Nhật ký kiểm chứng và phần chưa đo được (`AGENTS.md` §5, `PROTOCOL_DA_PHIEN.md` §8.2)

### 8.1 `passed` (đo trực tiếp trên exact `HEAD=245394140faf81b0d72ca880a32b3db7c9c54afc`, `tree=ec871b72b26e6e57951b7668969e1baf488fa425`)

1. **Git preflight, phạm vi `A1`, kích thước `ADR-0053`, OID trần và phân loại cổng:**
   - Lệnh: `git status --porcelain --untracked-files=all && git rev-parse HEAD && git rev-parse "HEAD^{tree}" && git rev-parse "HEAD~1" && git diff --name-only 804d56e31001339f8f05387c4b0ce3245a1978d9..HEAD && git diff --numstat 804d56e31001339f8f05387c4b0ce3245a1978d9..HEAD && git diff --check 804d56e31001339f8f05387c4b0ce3245a1978d9..HEAD && git diff --name-only 804d56e31001339f8f05387c4b0ce3245a1978d9..HEAD -- ops/leases/` và kiểm `packet_loop._phan_loai_windows`, `packet_loop._cham_m9`, `lease_publish._tinh_lop_tu_write_set`, `git cat-file -e` / `git merge-base --is-ancestor` cho `ADR-0053@8ab10079...` & `ADR-0055@d2e3052d...`.
   - Kết quả: `rc=0`; đúng 3 tệp `write_set`; `+397/-5` dòng (`249/0`, `58/1`, `90/4`); `0` tệp lease; `diff --check` sạch; `REVIEW_CLASS=sensitive`, `WINDOWS_CLASS=required`, `CHAM_M9=True`; cả 2 OID ADR có tại OID (`rc=0`), vắng ở `^1` (`rc=128`), là tổ tiên `HEAD` (`rc=0`).
2. **PowerShell AST (`PowerShell 7.6.11`, Windows) + 7 ca đa nền M2 + 11 probe phản chứng M1:**
   - Lệnh: `pwsh -NoProfile -Command '$env:PSModulePath = "$PSHOME\Modules"; Import-Module Microsoft.PowerShell.Utility, Microsoft.PowerShell.Management; & "<scratch>\probe_m1_m2.ps1"'`
   - Kết quả: `rc=0`; `PWSH_VERSION=7.6.11`; `ops/vm/cap-nhat-cong-cu.ps1`: `tokens=6726, errors=0`; `ops/vm/cap-nhat-cong-cu_test.ps1`: `tokens=12925, errors=0`; **`M2_NEW_CROSS_PLATFORM: 7/7 QUA`**; **`PROBE_M1_ALL_OK=True`** (`11/11` probe).
3. **Toàn bộ bộ kiểm `ops/tool_manager` (`unittest discover`):**
   - Lệnh: `python -B -m unittest discover -s ops/tool_manager -v` (Python `3.12` tại `C:\Program Files\Python312\python.exe`)
   - Kết quả: `rc=0`; **`Ran 53 tests in 107.089s — OK`** (`53` passed, `0` failed, `0` skipped; gồm `test_danh_muc_khoa`, `test_doi_chieu`, `test_dong_bo_ghim` A1–A4, và `test_khoa_thuc_te` cùng 60 đột biến).
4. **Chạy riêng từng lớp `A1`–`A4` và chạy lẻ `A2` của `test_dong_bo_ghim`:**
   - Lệnh: `python -B -m unittest ops.tool_manager.test_dong_bo_ghim.A1 ops.tool_manager.test_dong_bo_ghim.A2 ops.tool_manager.test_dong_bo_ghim.A3 ops.tool_manager.test_dong_bo_ghim.A4 -v; python -B -m unittest ops.tool_manager.test_dong_bo_ghim.A2 -v`
   - Kết quả: `rc=0`; **`Ran 4 tests in 12.119s — OK`** và **`Ran 1 test in 0.000s — OK`**.
5. **Kiểm định trực tiếp đóng `F01`, bản vá chống drift đột biến `(5)`, định dạng UTF-8/LF/BOM và kiểm tĩnh Python (`probe_m3.py`):**
   - Lệnh: `python -B <scratch>\probe_m3.py`
   - Kết quả: `rc=0`; `3/3` tệp UTF-8 strict LF không BOM; `AST_OK=True`, `TOKENS=3722`, `W_ISSUES=[]`, `F541=[]`, `UNUSED_IMPORTS={}`, `UNUSED_LOCALS=[]`; `8/8` xóa tệp `SAN_TEP` + đột biến `(17)`/`(18)` + YAML hỏng `ops/cong_cu.yaml` + BOM `ops/cai_cong_cu.sh` đều `len(loi)==1` neo đúng tệp và `dem==0`; đột biến `(5)` đạt trên cả nền `base 804d56e3`, bản sao +1 workflow `1` dòng, bản sao +1 workflow `2` dòng, và chạy trọn `A4.test_dot_bien_tren_ban_sao` trên `GOC` giả lập có +1 workflow `PyYAML==6.0.3` mới (`testsRun=1, failures=0, errors=0`).
6. **Xác thực JSON verdict `verdict_lop.v1` với tiền nhiệm `ma-1`:**
   - Lệnh: `python -B .claude/dev/packet_loop.py kiem-verdict <scratch>\ket-qua.json --truoc <scratch>\ma_1_ket_qua.json` (với `<scratch>\ma_1_ket_qua.json` khớp nguyên `862` byte / `sha256: 49d3e75b360ce2efb4a92f5cca3504524c35e6e57ce2408b2a8531b3b901dc16` của `ma_1_ket_qua.json`, và `<scratch>\ket-qua.json` khớp nguyên `1811` byte / `sha256: acbd83dd963bf5cb5f107647dca0b6b91aaf9d4fd6c4dc40621ed1d042652b71` của `C:\Users\ThangHD\tl-work\wp1923-runs-m2\b0aa5d9a\ket-qua.json`).
   - Kết quả: `rc=0`; **`kiem-verdict HỢP LỆ: wp1923 ma-2 ket_luan=approve`**.
7. **Kiểm sạch checkout sau mọi phép đo:**
   - `HEAD=245394140faf81b0d72ca880a32b3db7c9c54afc`, `tree=ec871b72b26e6e57951b7668969e1baf488fa425`, `git status --porcelain --untracked-files=all == ""`, `PYC=[]`, `PYCACHE=[]`.

### 8.2 `failed`

- `0` phép kiểm thuộc phạm vi thay đổi của packet bị `failed`.

### 8.3 `skipped`

- `0` ca bị `skipped` trong `python -B -m unittest discover -s ops/tool_manager -v` (`53/53`).

### 8.4 `not_measured` (thiếu công cụ hoặc bị giới hạn sandbox)

- **Bare Ruff lint (`ruff check --select F,W ops/tool_manager/test_dong_bo_ghim.py`):** `not_measured` — trong môi trường Windows sandbox này `shutil.which('ruff') == None` và `python -B -m ruff --version` trả `rc=1` (`No module named ruff`). Đã kiểm tĩnh bằng `ast`/`compile`/`tokenize`/phân tích biến và import không dùng/whitespace (`0` dấu hiệu `F`/`W`), nhưng phép kiểm này **không thay thế** việc chạy `ruff 0.17.8` thật trên runner Linux theo A2.
- **Trọn bộ `pwsh -NoProfile -File ops/vm/cap-nhat-cong-cu_test.ps1` trên Windows trong sandbox:** `not_measured` cho các ca nền có sẵn đòi tạo NTFS Junction (`reparse_trong_cay_bi_phat_hien`, `assert_khong_reparse_nem_khi_co_lien_ket`, `reparse_o_to_tien_bi_phat_hien`, `Invoke-DangKyGia`) và các ca sinh tiến trình con `pwsh` tự nạp module (bị sandbox chặn `Access is denied` vào `New-Item -ItemType Junction` và `OneDrive\Documents\PowerShell`). Toàn bộ **7/7 ca đa nền mới của M2** đã được đo dương trực tiếp trên Windows `pwsh 7.6.11`; lượt đo ghép cặp `base` vs `candidate` đầy đủ cần thực hiện ngoài sandbox trên Desktop & ASUS theo `ADR-0060` M3/M4/K6.
- **Tự tính `sha256` trực tiếp bằng lệnh shell trên tệp ngoài workspace (`wp1923-bundle-m2\wp1923-r3.md`, `wp1923-bundle-m2\ma_1_ket_qua.json`, `wp1923-runs-m2\b0aa5d9a\prompt.snapshot`):** `not_measured` — lệnh `python` trong sandbox bị `PermissionError [Errno 13]` khi mở đường dẫn ngoài workspace; cả 3 tệp đã được đọc toàn văn qua công cụ đọc tệp và bản sao `ma_1_ket_qua.json` dựng lại trong scratch trùng khớp chính xác `862` byte và `sha256: 49d3e75b360ce2efb4a92f5cca3504524c35e6e57ce2408b2a8531b3b901dc16`.

### 8.5 `not_run`

- **Nhánh Linux `if (-not $IsWindows)` của `ops/vm/cap-nhat-cong-cu_test.ps1`** (31 ca `nd_*`, gồm 4 ca `nd_bootstrap_*` trên Linux `pwsh 7.7.1`): `not_run` do phiên review chạy trên máy chủ Windows (`IsWindows=True`); đã thẩm định tĩnh đường thực thi và xác nhận không thay đổi so với `ma-1`.
- **Cổng CI PR GitHub (`ci.yml`, `lease-pr.yml`) và `ci-dot-bien-du.yml` (`K7` / M9):** `not_run` (ngoài phạm vi review mã offline cục bộ).
- **`scripts/tl.py --selftest`:** `not_run` theo yêu cầu giữ checkout sạch tuyệt đối của prompt.

---

`KET_LUAN: approve`
