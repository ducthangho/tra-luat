Đang chờ hai tác vụ nền hoàn tất: bộ test đầy đủ `ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` trên Windows (`task-36`) và loạt đột biến thủ công ngoài bảng trong thư mục tạm ngoài kho (`task-73`).

Đã xong các phép kiểm tĩnh và đối chiếu đặc tả sơ bộ (khớp `HEAD`, `tree`, `ancestry`, `write_set`, `numstat` 1.432/1.500, `spec_sha256`, `Y`, `khu`, `BAM_TEN`, `SC_LOAI_TRU`, `ruff F`, `actionlint -shellcheck=`, và N27). Ghi nhận sớm: `D:\chocolatey\lib\shellcheck\content\shellcheck.exe` (bản `0.9.0`, PE x64 `ASLR=False`) lỗi `{Illegal System DLL Relocation}` khi khởi chạy trong sandbox này nên `N19` (`rbmo_lint`) không đo được `shellcheck` ở đây. Sẽ tổng hợp đầy đủ sau khi hai tác vụ nền trả kết quả.
Đang chờ `task-80` (đột biến thủ công in chi tiết lỗi `RuntimeError`) và `task-36` (`ops/kiem_dong_wp_mo_lai_test.py --chi-tiet`).
Đang chờ `task-90` (`ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` chạy ngoài sandbox để tránh lỗi `0xC0000022` của MSYS2 `sh.exe` khi `git clone` kho tạm cục bộ) và `task-92` (`TRICH do_nen_b.py .`). Worktree vẫn sạch.
`TRICH do_nen_b.py .` đạt (rc 0, 1.597 ref, cả 4 bất biến giữ nguyên: 10 Issue đổi khi chỉ đọc `leased_at_utc`, 0 `khong_ro_moc`, 0 `role` lạ, `#355 #484 #972` đều `khong_ap`). Đang chờ `task-90` (bộ test đầy đủ) và `task-97` (13 đột biến thủ công ngoài bảng) hoàn tất.
Hai tác vụ nền `task-90` và `task-97` vẫn đang chạy (có thể còn đang chờ duyệt chạy ngoài sandbox hoặc đang thực thi tuần tự/4 luồng trên Windows). Tôi sẽ chờ thông báo hoàn tất từ hệ thống.
`task-97` (13 đột biến thủ công chạy ngoài sandbox) đã hoàn tất (rc 0, `4m40s`): `4` GIET (`P_readback_comment_user_bot`, `P_viet_than_bo_dong_trong`, `P_workflow_bo_chot_ref_if`, `P_doc_issue_bo_open_check_state_reason`) và `9` SONG — trong cả `9` ca này mã sản xuất `ops/kiem_dong_wp_mo_lai.py` đều có chốt đúng, chỉ là các phép khẳng định của test chưa nhắm riêng biến thể hẹp đó (hoặc tương đương ở `N=7` / `len(thieu)=1`).

`task-90` (bộ test đầy đủ `ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` chạy ngoài sandbox) vẫn đang chạy; chờ `task-108` và `task-90` báo về.
`task-108` bị từ chối quyền CIM trong sandbox (không ảnh hưởng). Đang chờ `task-90` (`ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` ngoài sandbox) kết thúc và trả báo cáo đầy đủ.
## Biên bản Review MÃ — Lượt 1 (`kiem-dong-wp-gate-b`, Issue `#1911`)

### 0. Preflight, định danh & phân loại Windows

- **Vai trò:** Reviewer MÃ lượt 1, chỉ đọc (worktree sạch trước và sau; toàn bộ tệp phụ/đột biến thủ công đặt ngoài kho tại `C:\Users\admin\.gemini\antigravity-cli\brain\9f603950-5c15-4cc0-af56-b1a8081894d5\scratch\`).
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, model cấu hình phiên: `Gemini Helium (XHigh)`, `serving_model`/`serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, Windows.
- **Exact `reviewed_sha` (H):** `2d0b22b5925a28b378229e71c068a06deacb0885`
- **Exact `HEAD^{tree}`:** `9ff1957573444e60fa06760122b1c686e89f38da`
- **Phả hệ:** `H` → cha `bb569f26dabab6ac11a3518cfc0f68d9944fc433` (4 tệp executor) → ông `022f86a62b2acb295945f662e24c4520b10073ef` (`base_sha` = `continuation_base`). `H` chỉ thêm 2 tệp áp tay (`.github/workflows/ops-kiem-dong-wp.yml`, `.claude/dev/ci_dang_ky_test.py`, `+76`).
- **Đặc tả đóng băng:** `28ce505db2c8a0b769cde2a24a92059724d6b8fd:ops/specs/kiem-dong-wp-gate-b-r3.md`, `sha256` tự đo `888a217459d282adce04308c33b93f0563d79e55947c1bb0c6c909ca7caa4772` (khớp `spec_hash` lease `76f4eebba79e5704f6864133a67d8a256f5d12b3`). `write_set_hash` khớp (`e8297e16…5e3c`); cả 6 tệp trong diff thuộc `effective_write_set`, tệp 7 (đặc tả) không nằm trong diff.
- **SHA-256 & EOL hai tệp áp tay (tự đo, LF thuần cả 6 tệp):**
  - [ops-kiem-dong-wp.yml](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/.github/workflows/ops-kiem-dong-wp.yml): `3.028` byte, `0b6dda63af8569d76384a68e0632a1f4ab26215ac304538b5edfa90abf2c154f`
  - [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/.claude/dev/ci_dang_ky_test.py): `415.736` byte, `b71829114539bbbe0494c91d2772c6df5dabc84c37a9f8feb8adb340d3304ee`
- **Numstat `022f86a62b2acb295945f662e24c4520b10073ef..HEAD`:** `1.432` dòng thêm / `12` dòng xóa (`≤ 1.500` theo `nang_tran`):
  - `.claude/dev/ci_dang_ky_test.py`: `+1/-0`
  - `.github/workflows/ops-kiem-dong-wp.yml`: `+75/-0`
  - `docs/PROTOCOL_DA_PHIEN.md`: `+3/-3`
  - `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`: `+22/-9`
  - `ops/kiem_dong_wp_mo_lai.py`: `+452/-0`
  - `ops/kiem_dong_wp_mo_lai_test.py`: `+879/-0`
- **Phân loại Windows (`ADR-0060` M3, xét đúng thứ tự):**
  1. Làn lưu trữ M8: **không khớp** (chạm mã, workflow, `.claude/dev/**`, tài liệu luật).
  2. **`required`**: **khớp và dừng ở bước 2** — chạm `.github/workflows/**` ([ops-kiem-dong-wp.yml](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/.github/workflows/ops-kiem-dong-wp.yml)) và `.claude/dev/**` ([ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/.claude/dev/ci_dang_ky_test.py)); thêm dòng chứa `subprocess`, `encoding=`, `pathlib` trong tệp `.py`; đặc tả khai `windows: required`.
  - **Kết luận M3:** **`required` — hiện CHƯA XANH** (`T2` đỏ trên Windows: `CA: 18/19 dat`, `DOT BIEN: 198/199 bi giet dung ly do`, `TONG: DO`; lỗi thuộc write set).
- **Áp dụng ghi chú từ verdict đặc tả lượt 3 (`2cbfda55…`):**
  - `type(r.get("id")) is int and r["id"] == c["id"]` tại [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai.py#L408): **đã áp**.
  - `newline="\n"` trong `_noi` tại [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai.py#L68): **đã áp**.
  - Chuỗi `p1` ở `PROTOCOL §20`: khớp nguyên văn `SUA` của đặc tả đóng băng.

---

### 1. Bảng kết quả phép đo trên Windows

| nhóm | phép kiểm / lệnh | môi trường | rc | bằng chứng dương / chi tiết |
|---|---|---|---:|---|
| `passed` | `git rev-parse HEAD`, `HEAD^{tree}`, `git status --short`, `git diff --numstat 022f86a6… HEAD` | Windows | `0` | Khớp H/tree/phả hệ; worktree sạch; `+1432/-12` (`1432/1500`); 6/6 tệp trong `effective_write_set`, LF thuần |
| `passed` | `python -m ruff check --select F ops/kiem_dong_wp_mo_lai.py ops/kiem_dong_wp_mo_lai_test.py .claude/dev/ci_dang_ky_test.py` | Windows (`ruff 0.15.15`, `Python 3.13.1`) | `0` | `All checks passed!` |
| `passed` | `actionlint -shellcheck= .github/workflows/ops-kiem-dong-wp.yml` | Windows (`actionlint 1.7.7`) | `0` | `actionlint_rc=0`, đầu ra rỗng |
| `passed` | `TRICH kiem_b.py ten` | Windows | `0` | `19 ca, 199 đột biến`, `DAT`; `kiem_b_sha256: 395fc63a…0cc2` |
| `passed` | `TRICH kiem_b.py khung` | Windows | `0` | `34 đột biến YAML, 4 uses ghim SHA40, 11 biểu thức, 4 thân run`, `DAT` |
| `passed` | `TRICH kiem_b.py khu` | Windows | `0` | `20007 đầu vào, 5 vế; 6 đột biến bị giết`, `DAT` |
| `passed` | `TRICH kiem_b.py tai-lieu . --dot-bien` | Windows | `0` | `20 đột biến`, `TAI LIEU: DAT` |
| `passed` | `TRICH kiem_b.py windows --tu-kiem` | Windows | `0` | `7 ca tự kiểm`, `DAT` |
| `passed` | `TRICH kiem_b.py spec . 28ce505db2c8a0b769cde2a24a92059724d6b8fd` | Windows | `0` | `sha256 888a2174…4772, 982 dòng, 7 đường dẫn`, `DAT` |
| `passed` | `TRICH do_nen_b.py .` (`02:56:03Z`) | Windows | `0` | `do_nen_b_sha256: 34238e2c…ba7c`; `1597 = 533 nhánh + 1064 tag`, `32f4a2f0…c180`, `origin/master: 61bb087c…`; cả 4 bất biến giữ nguyên (`10` Issue đổi khi chỉ đọc `leased_at_utc`, `{'ap': 206, 'khong_ap': 191}`, `0` `khong_ro_moc`, `0` `role` lạ, `#355 #484 #972` đều `khong_ap`) |
| `passed` | N27: `lease_publish_test.py --chi-ca=t31_`, `packet_loop.py adr-song --root .`, `doctrine-scan --root .`, `tl.py doc-claims-check --strict --json` | Windows | `0` | `1/1 đạt` (`bỏ qua=0`); `69 ADR / 69 §20`; `20 tệp, 0 chỗ chép`; `"ok": true, files_scanned: 136, flags: []` |
| `passed` | Đối chiếu máy (`verify_parity.py` ngoài kho) | Windows | `0` | `Y_exact_match: True` (`34/34`), `khung_match: True`, `CHO_PHEP_exact: True`, `def_khu_exact: True`, `SC_LOAI_TRU` khớp `t137`, `ADR_gop_exact: True`, `PROTOCOL_gop_exact: True`, `BAM_TEN_match: True`, `MOI_entry_matches_gate_test: True`, đếm `ADR-0060\|dieu_kien_merge` = `packet_loop.py:10`, `ops-kiem-dong-wp.yml:1`, `ops/kiem_dong_wp_mo_lai.py:7` (5 tệp kia `0`), mã ADR trong tệp 1–2 chỉ `{0060, 0062}`, `wf_comment_expr: []`, `workflow_expr_count: 11`, `ADR0062_TIME` = `2026-11-04T08:36:24Z`, `shell=True: False` |
| `passed` | 13 đột biến thủ công ngoài bảng (`mut_probe.py` ngoài kho, đã lọc `BI_MAT`) | Windows (ngoài sandbox) | `0` | `4` `GIET` (`P_readback_comment_user_bot`, `P_viet_than_bo_dong_trong`, `P_workflow_bo_chot_ref_if`, `P_doc_issue_bo_open_check_state_reason`); `9` `SONG` — xem F02 |
| `failed` | `python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` | Windows (trong sandbox) | `1` | `CA: 2/19 dat`, `DOT BIEN: 40/199 bi giet dung ly do`, `TU KIEM PHAN HANG: DO`, `TONG: DO` — **lỗi môi trường sandbox**: MSYS2 `sh.exe` lỗi `NtCreateDirectoryObject(\BaseNamedObjects\msys-2.0S5-...): 0xC0000022` khi `git clone` cục bộ, và `D:\chocolatey\lib\shellcheck\content\shellcheck.exe` (0.9.0, PE x64 `ASLR=False`) lỗi `{Illegal System DLL Relocation}` |
| **`failed`** | **`python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet`** (`11m30s`) | **Windows (ngoài sandbox)** | **`1`** | **`CA: 18/19 dat`, `DOT BIEN: 198/199 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DO`**. `rbmo_lint` (cả `shellcheck` và canary) **DAT** và 5/5 đột biến `rbmo_lint` **GIET**. **Đỏ duy nhất:** `CA rbmo_than: DO` và `DOT BIEN M_bo_tran_dai: HONG` — cả hai ném `ValueError('the environment variable is longer than 32767 characters')` (**F01**) |
| `skipped` | — | — | — | `0` |
| `not_run` | `T1` (`ci_dang_ky_test.py`) cặp nền + ứng viên trên Windows của N22 | — | — | Chưa chạy trong phiên review này |
| `KHONG_DO_DUOC` | Đối chiếu sha256 hai tệp áp tay với bản trong bản sao tạm của executor; `git ls-remote` hai tag action; GitHub API sống, `N23`, `N25`, `N26`; `serving_model`/`serving_effort` | — | — | Không có biên nhận bản tạm executor trong kho; không gọi API/mạng |

*Lưu ý tái hiện lệnh trích:* lệnh trong mục 0 dùng `python3` và mở tệp trên đĩa; trên máy Windows này dùng `python` và đọc đặc tả từ `git show 28ce505d…:ops/specs/kiem-dong-wp-gate-b-r3.md` (giữ nguyên nội dung `kiem_b.py` và `do_nen_b.py`, đã xác minh sha256).

---

### 2. Soi an ninh workflow & mã sản xuất

- **Quyền & cách ly job ([ops-kiem-dong-wp.yml](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/.github/workflows/ops-kiem-dong-wp.yml)):** `permissions: {}` mức tệp; `thu` chỉ có `contents: read`, `issues: read` (không có quyền ghi); `ghi` có `contents: read`, `issues: write`, chỉ sinh khi `thu` thành công và `needs.thu.outputs.can_ghi == 'true'`. `if: github.repository == 'ducthangho/tra-luat'`; bước chốt `github.ref != format('refs/heads/{0}', github.event.repository.default_branch)` đứng trước `checkout` ở `thu`.
- **Ghim SHA & môi trường:** 4/4 `uses:` ghim 40 hex (`actions/checkout@11bd7190…`, `actions/setup-python@a26af69b…`), `persist-credentials: false`, cùng `python-version: "3.12"`, `PyYAML==6.0.3` chỉ cài ở `thu` (`ghi` nạp chạy được khi không có `yaml`, `rbmo_tap_ma` `DAT`).
- **Biểu thức & chống chèn:** đúng `11` `${{ … }}` (0 trong `run:`, 0 trong chú thích, 0 đọc tiêu đề/thân/nhãn/người gửi); `SO_ISSUE` đi qua `env` và kiểm `re.fullmatch(r"[1-9][0-9]{0,8}", so)` (chữ số ASCII). `log()` qua `khu()`, tiền tố `kdwg: `; chỉ `::add-mask::<base64>` (trước tiến trình con đầu tiên, chỉ ở `thu`) và `::error::kiem-dong-wp <hằng>`.
- **Vòng lặp đóng/mở:** chỉ nghe `issues: types: [closed]` (không nghe `reopened`); `concurrency` theo số Issue, `cancel-in-progress: false`; `dem_mo_lai` đếm sự kiện `reopened` của `github-actions[bot]` trong 24 giờ qua (fail-closed khi hỏng, bỏ trùng `id`, chấp nhận `actor: null`, bác `id` bool), trần `3/24h`; `goi_ghi` chỉ nhận đúng 2 cặp `PATCH /repos/ducthangho/tra-luat/issues/N {"state": "open"}` và `POST …/issues/N/comments {"body": str}`.
- **Công tắc ghi thật:** `AP_DUNG` = `(github.event_name == 'issues' && vars.KIEM_DONG_WP_AP_DUNG == '1') || (github.event_name == 'workflow_dispatch' && inputs.ap_dung)`, `default: false`; trong mã so đúng `== "true"`.
- **Bí mật & `bo_thu_hong`:** token `.strip()`, cấm `\r`/`\n`; xác thực git qua `GIT_CONFIG_*` trong env tiến trình con; `GITHUB_OUTPUT` ghi cuối cùng sau tóm tắt (`newline="\n"`); `bo_thu_hong` thoát mã `1` ở mọi nhánh của `ghi` và chạy khô `thu`.

---

### 3. Finding mở

#### **F01 — `P2` (MỞ) — `class_slug: gioi-han-env-windows-32k-viec`**

*(Lớp mới, tách khỏi `duong-dan-khong-tuong-thich-windows` vì nguyên nhân không phải tên/ký tự đường dẫn Windows mà là trần độ dài 32.767 ký tự cho mỗi biến môi trường Win32 kết hợp với `json.dumps(ensure_ascii=True)`.)*

- **Hiện tượng tự đo (`task-90`, Windows ngoài sandbox):**
  - `CA rbmo_than: DO` — `LOI ValueError('the environment variable is longer than 32767 characters')`.
  - `DOT BIEN M_bo_tran_dai: HONG` — cùng `ValueError` thay vì `TIN_HIEU rbmo_than`.
  - Tổng bộ test: `CA: 18/19 dat`, `DOT BIEN: 198/199 bi giet dung ly do`, `TONG: DO` ⇒ **`N22` / `ADR-0060` M3 (`windows: required`) KHÔNG XANH**.
- **Gốc rễ & phép đo kích thước:**
  - [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai.py#L294) gọi `json.dumps({k: v[k] for k in KHOA_VIEC})` (mặc định `ensure_ascii=True`, đúng yêu cầu B6 *"một dòng JSON ASCII"*).
  - [kiem_dong_wp_mo_lai_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai_test.py#L577) gọi `than(["é" * 400] * 25, lease_id="y" * 400)`: `khu()` cắt còn `20 × 300` chữ `"é"`, nhưng `ensure_ascii=True` nở mỗi `"é"` thành `\u00e9` (6 ký tự ASCII) ⇒ `len(viec) = 36.609` ký tự (vượt trần Win32 `32.767` đúng **`3.842`** ký tự; dưới `M_bo_tran_dai` là `48.609` ký tự).
  - [kiem_dong_wp_mo_lai_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai_test.py#L198-L200) đưa chuỗi `VIEC` ấy qua `os.environ` bằng `patch.dict(os.environ, ...)`, nên CPython Windows ném `ValueError`.
- **Quét cả lớp:**
  - Trên toàn bộ `ops/kiem_dong_wp_mo_lai_test.py`, đã rà mọi dòng có `VIEC` và chuỗi dài (`* 400`, `* 300`, `* 90`, `* 40`, `* 25`, `* 21`): dòng `577` là điểm duy nhất đẩy biến env vượt `32.767` ký tự trên Windows.
  - Ở mã sản xuất (`ubuntu-latest`): biên trên với ký tự chữ/số ngoài BMP (ví dụ `U+1D400`, category `Lu`, `khu()` giữ nguyên; `ensure_ascii=True` ra `\uXXXX\uYYYY` = 12 byte) là **`75.909`** byte (`< 131.072` `MAX_ARG_STRLEN` của Linux) nên workflow trên `ubuntu-latest` không chạm trần Linux — vì vậy xếp `P2`, không phải `P0`/`P1`. (Tuy nhiên lệnh `ghi` không chạy được trực tiếp trên Windows nếu `VIEC` ASCII vượt `32.767` ký tự.)
- **Hướng vá cả lớp (giữ nguyên B6 `ensure_ascii=True` ở `dung_viec`):**
  - Không đổi `dung_viec` sang `ensure_ascii=False` để tránh lệch hợp đồng B6 (*JSON ASCII*).
  - Trong `ops/kiem_dong_wp_mo_lai_test.py`: (a) truyền `VIEC` trong `rbmo_than` / `BoiCanh.ghi` với `json.dumps(..., ensure_ascii=False)` (`6.609` ký tự / `12.609` byte UTF-8; `8.609` ký tự dưới `M_bo_tran_dai`; `doc_viec` giải mã UTF-8 hợp lệ, giữ nguyên kiểm cắt 300 ký tự `"é"` và `len(b) <= 8000` mà vẫn không bỏ `M_output_khong_json` ở `thu()`), **hoặc** (b) trong `BoiCanh.chay`, khi `os.name == "nt"` và `len(env["VIEC"]) > 32767`, cung cấp `VIEC` qua `patch.object(M, "_env", ...)` để `ghi` kiểm đúng nguyên byte ASCII từ `dung_viec`.

#### **F02 — `P3` (MỞ) — `class_slug: tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6`**

*(Kế thừa từ mục 10 đặc tả — lưu ý lịch sử lớp này đã ở **`3`**, có mục sổ `xet_lai_cach_lam` tại `#1911 issuecomment-8056989695`; theo `ADR-0068` Q1.7 và `ADR-0069` Q3/Q4, lượt `REQUEST_CHANGES` này đưa đếm của lớp lên **`4`**, phiên điều phối cần ghi mục sổ mới trước vòng vá tiếp.)*

- **Hiện tượng tự đo (`task-97`, 13 đột biến thủ công ngoài bảng `DOT_BIEN`):**
  - Đều là chốt **đã có đúng** trong mã sản xuất [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai.py), nhưng biến thể đột biến hẹp sống qua bộ test:
    1. `P_doc_ket_qua_cho_bo_thu_hong` (`SONG` ở `rbmo_bo_thu`, [kiem_dong_wp_mo_lai_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai_test.py#L398)): bỏ `ma != BO_THU_HONG` ở [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai.py#L209) vẫn lọt vì `do(HONG_, L(HONG_))` chỉ kiểm `v["ma"] == HONG_`, chưa truyền `thieu=["..."]` để khẳng định kết quả đã bị thay bằng `_kd(BO_THU_HONG)`.
    2. `P_readback_comment_id_bool` (`SONG` ở `rbmo_ghi`): [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai.py#L408) đã dùng `type(r.get("id")) is int`, nhưng test chỉ bơm `id: true` ở bước POST 201 và mock `c["id"] = 500` (khác `1`).
    3. `P_doc_ket_qua_issue_float` (`SONG` ở `rbmo_bo_thu`): chưa thử `issue=7.0`.
    4. `P_doc_viec_issue_bool` và `P_doc_viec_thieu_con_bool` (`SONG` ở `rbmo_viec`, [kiem_dong_wp_mo_lai_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai_test.py#L544-L545)): tương đương cục bộ ở `N=7` (`True == 7` là `False`) và `len(thieu) == 1` (`True` bị bác bởi `len(thieu) == 20`), nên `type(...) is int` ở [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-1b/w/ops/kiem_dong_wp_mo_lai.py#L330-L336) chưa được cô lập đo riêng.
    5. `P_goi_ghi_patch_closed`, `P_goi_ghi_bo_body_str` (`SONG` ở `rbmo_ghi`): các lần gọi thẳng `goi_ghi` chưa thử `PATCH {"state": "closed"}` và `POST {"body": 123}`.
    6. `P_dem_mo_lai_bo_actor_login_strip` (`SONG` ở `rbmo_tran`): chưa thử `actor: {"login": "   "}`.
    7. `P_thu_bo_ghi_de_token_strip` (`SONG` ở `rbmo_doi_so`): chưa khẳng định `GH_TOKEN` trong `env` tiến trình con đã được `.strip()`.
- **Ghi chú:** tất cả 9 điểm đều không phải lỗi hành vi của mã sản xuất và ngoài 199 đột biến bắt buộc của đặc tả r3; riêng (1) gắn trực tiếp với điều khoản `ma != BO_THU_HONG` của B4 nên xếp `P3` để siết cùng lúc khi vá `F01`. (Đề xuất siết khẳng định cho `rbmo_bo_thu`, và bổ sung biến thể tương ứng nếu giữ `rbmo_*` trong cùng lượt vá — không làm lệch `BAM_TEN` nếu giữ nguyên bảng 199 tên `DOT_BIEN`.)

---

### 4. Bảng lớp (`ADR-0068`)

| `class_slug` | finding / biểu hiện | mức cao nhất còn mở | nguồn / SHA | trạng thái | cách vá chung | phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `gioi-han-env-windows-32k-viec` | `F01`: `rbmo_than` và `M_bo_tran_dai` ném `ValueError` (> 32.767 ký tự) trên Windows | **`P2`** | review mã lượt 1 @ `2d0b22b5…` (lớp mới) | **`mo`** | Sửa `ops/kiem_dong_wp_mo_lai_test.py` (`rbmo_than` / `BoiCanh.ghi` tránh đẩy `VIEC` ASCII > 32.767 vào `os.environ` Windows, giữ nguyên B6 `ensure_ascii=True` ở `dung_viec`) | `python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` trên Windows ra `CA: 19/19 dat`, `DOT BIEN: 199/199`, `TONG: DAT` (`N22`) |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F02`: 9 đột biến thủ công hẹp ngoài bảng `DOT_BIEN` sống (nổi bật `ma != BO_THU_HONG` ở `rbmo_bo_thu`; mã sản xuất đủ chốt) | **`P3`** | kế thừa `#1864` / B đặc tả (`3`) → review mã lượt 1 @ `2d0b22b5…` (nay **`4`** — cần mục sổ `xet_lai_cach_lam` mới) | **`mo`** | Siết khẳng định ở `rbmo_bo_thu` (`L(HONG_, thieu=["..."])`) và cân nhắc các biến thể (2)–(7) mà không làm lệch `BAM_TEN` | Chạy lại `mut_probe.py` hoặc test tương đương cho `GIET` (hoặc chủ kho miễn theo `ADR-0060` M1) |
| `an-ninh-workflow-va-vong-lap-dong-mo` | — | — | kế thừa (`2`), r2 đã đóng; kiểm lại trên `2d0b22b5…` | `dong` | Đã kiểm quyền, SHA40, 11 biểu thức, `::add-mask::`, `khu`, `goi_ghi`, trần 3/24h, `bo_thu_hong` | `rbmo_hinh_yaml`, `rbmo_day_yaml`, `rbmo_lint` (cả `shellcheck`), `rbmo_bi_mat`, `rbmo_tran`, `rbmo_ghi`, `rbmo_dau_cuoi` đều `DAT` |
| `so-do-nen-troi-va-sai-so-l1-l5` | — | — | kế thừa (`3`), r2 đã đóng; kiểm lại `02:56:03Z` | `dong` | `do_nen_b.py` giữ đủ 4 bất biến | `TRICH do_nen_b.py .` rc `0` |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | — | — | kế thừa (`2`), r3 đã đóng; kiểm lại mã tại `2d0b22b5…` | `dong` | Đủ kiểm `state`/`closed_at`, POST 201 + GET comment `id` không bool, token `.strip()`/CR/LF, `GITHUB_OUTPUT`, đếm `hong` | `rbmo_doi_so`, `rbmo_doc_issue`, `rbmo_la_packet`, `rbmo_ap`, `rbmo_quyet`, `rbmo_ghi`, `rbmo_viec` đều `DAT` |
| `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` | — | — | kế thừa (`0`), r3 đã đóng; kiểm lại tại `2d0b22b5…` | `dong` | Khớp nguyên văn `SUA` mục 5.1 ở `ADR-0060` và `PROTOCOL §20` | `TRICH kiem_b.py tai-lieu . --dot-bien` rc `0` |
| `duong-dan-khong-tuong-thich-windows` | — | — | kế thừa (`1`, A1); kiểm lại trên `2d0b22b5…` | `dong` | Dùng `TEN_WIN`, `newline="\n"`, không tạo đường dẫn cấm Windows | 18/19 CA chạy thật trên Windows không gặp lỗi đường dẫn |
| `ro-token-env-tien-trinh-con-test` | — | — | kế thừa (`1`, A1); kiểm lại trên `2d0b22b5…` | `dong` | Kế thừa `ENV_PROBE` + lọc `BI_MAT` trong `chay_con` | `rbmo_bi_mat` `DAT` (`9/9` đột biến `GIET`), `mut_probe.py` lọc `BI_MAT` |

---

### 5. Điều kiện trước khi phê duyệt

- Còn **`1` P2 mở** (`F01`, `gioi-han-env-windows-32k-viec`) làm đỏ `N22` / `ADR-0060` M3 (`windows: required`) trên Windows và **`1` P3 mở** (`F02`, `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6`).
- Theo `ADR-0060` M1 (`0` P0, P1, P2 mở), **chưa thể APPROVE** tại `2d0b22b5925a28b378229e71c068a06deacb0885`. Lưu ý thêm cho phiên điều phối: lớp `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` đạt lần xuất hiện thứ `4` (`ADR-0068` Q1.7 / `ADR-0069` Q3–Q4), và `T1` (`ci_dang_ky_test.py`) cặp nền + ứng viên trên Windows của `N22` cùng đối chiếu sha256 bản tạm executor chưa được đo trong lượt này.

VERDICT: REQUEST_CHANGES
