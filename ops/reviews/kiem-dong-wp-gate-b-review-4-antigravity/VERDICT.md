Đang chờ tác vụ nền `task-44` ([probe_r4.py](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch/probe_r4.py)) hoàn tất để thu kết quả kiểm chứng `F03`, đột biến ngược dòng `361` và 19/19 CA dưới env đối kháng trên Windows. (Các kiểm tĩnh `HEAD`/`tree`/`diff`/`numstat`/`EOL`/`spec_sha256`, `actionlint`, `shellcheck 0.11.0`, `kiem_b ten` và `kiem_b windows --tu-kiem` đều đã xong.)
Đang chạy lại tác vụ `task-72` ([probe_r4.py](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch/probe_r4.py)) ngoài sandbox vì trong sandbox `git clone` cục bộ bị chặn (`fatal: Could not read from remote repository`, giống lượt 3; riêng `rbmo_lint`, `rbmo_dang_ky` và `gate_test_rkdw_lay_under_fake_secrets` đã đạt trong sandbox). Chờ `task-72` xong rồi mới chạy tuần tự `python ops/kiem_dong_wp_mo_lai_test.py` để tránh tranh chấp RAM/đĩa.
`task-72` ([probe_r4.py](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch/probe_r4.py)) đã hoàn tất (rc `0`, `4m26s`): `H4` đạt cả `9/9` cấu hình `rbmo_doi_so` qua `chay_con`, `3/3` lượt gọi trực tiếp `rbmo_doi_so` (kèm `GH_TOKEN` giả), `7/7` đột biến `rbmo_doi_so` `GIET` dưới env đối kháng, `19/19` CA `mo_lai_test.py` `DAT` dưới env đối kháng (không ghi ra `github_output`/`github_step_summary`); đột biến ngược dòng `361` về `H3` bị `GIET` khi có `SO_ISSUE=999` hoặc `GH_TOKEN` giả. Đang chờ `task-77` (`python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet`) hoàn tất.
## Biên bản Review MÃ — Lượt 4 (`kiem-dong-wp-gate-b`, Issue `#1911`)

### 0. Preflight, định danh & phân loại Windows

- **Vai trò:** Reviewer MÃ lượt 4, chỉ đọc (`git status --short` sạch trước và sau; mọi bản sao đột biến ngược và script kiểm chứng đặt ngoài kho tại [scratch](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch)). Không gọi API ghi GitHub; không tự soạn nội dung dựng đường dẫn thoát cây.
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, model cấu hình phiên: Gemini Helium (XHigh), `serving_model`/`serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, Windows (`Python 3.12.10`, `actionlint`, `shellcheck 0.11.0`).
- **Exact `reviewed_sha` (H4):** `803fe8844733749a0fc522d424f701e0cabfb206`
- **Exact `HEAD^{tree}`:** `814d43d393cc78c2eda41fb4b92640c504b8c069`
- **Phả hệ:** cha trực tiếp duy nhất `H3` `36f73196162841266ab9ffb0def78b47b88be174` → `base` `022f86a62b2acb295945f662e24c4520b10073ef` (`git rev-list --parents -n 1` và hai phép `merge-base --is-ancestor` đều rc `0`).
- **Diff `H3..H4`:** đúng **1 dòng** trong [kiem_dong_wp_mo_lai_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_mo_lai_test.py#L361) (`1 file changed, 1 insertion(+), 1 deletion(-)`): lọc bỏ `("SO_ISSUE", "GH_TOKEN", "AP_DUNG", "VIEC")` khỏi `os.environ` trước khi dựng `env` cho `subprocess.run` trong `rbmo_doi_so`.
- **`numstat` `base..H4`:** **`1.500` thêm / `12` xóa** (`.claude/dev/ci_dang_ky_test.py` `+1/-0`, `.github/workflows/ops-kiem-dong-wp.yml` `+75/-0`, `docs/PROTOCOL_DA_PHIEN.md` `+3/-3`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` `+22/-9`, `ops/kiem_dong_wp_mo_lai.py` `+452/-0`, `ops/kiem_dong_wp_mo_lai_test.py` `+947/-0`). Cả 6 tệp LF thuần (`crlf=False, cr=False`).
- **Đặc tả & `kiem_b.py`:** `28ce505db2c8a0b769cde2a24a92059724d6b8fd:ops/specs/kiem-dong-wp-gate-b-r3.md` có `sha256` = `888a217459d282adce04308c33b93f0563d79e55947c1bb0c6c909ca7caa4772`; `kiem_b.py` (`sha256` `395fc63ac4998fe5cda0539853d248f8cd07de7cbe1c665698202e3e9f3e0cc2`) chạy `ten` (`19 ca, 199 đột biến`, `DAT`) và `windows --tu-kiem` (`7 ca tự kiểm`, `DAT`).
- **An toàn token:** Shell chủ có sẵn tên biến bí mật (`GITHUB_PAT`, `ANTIGRAVITY_CSRF_TOKEN`, `CLAUDE_CODE_OAUTH_TOKEN`, `TL_ANTHROPIC_API_KEY`, `TL_TOKEN`, `GIT_CONFIG_PARAMETERS`, v.v. — chỉ đọc tên, không in giá trị). [probe_r4.py](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch/probe_r4.py) gỡ toàn bộ khoá khớp `BI_MAT` trước khi chạy (`host_secret_keys_stripped: true`); `chay_con` dòng `914` của [kiem_dong_wp_mo_lai_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_mo_lai_test.py#L914) và dòng `1138` của [kiem_dong_wp_gate_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_gate_test.py#L1138) lọc `BI_MAT`, và `ENV_PROBE` chặn mọi biến bí mật lọt xuống tiến trình con `--ca`.
- **Phân loại Windows (`ADR-0060` M3, xét đúng thứ tự):**
  1. Làn lưu trữ M8: **không khớp** (chạm mã, workflow, `.claude/dev/**`, tài liệu luật).
  2. **`required`**: **khớp và dừng ở bước 2** — diff `base..H4` chạm `.github/workflows/` ([ops-kiem-dong-wp.yml](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/.github/workflows/ops-kiem-dong-wp.yml)) và `.claude/dev/` ([ci_dang_ky_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/.claude/dev/ci_dang_ky_test.py)); thêm dòng chứa `subprocess`, `encoding=`, `pathlib` trong `.py`; đặc tả khai `windows: required`.
  - **Trạng thái M3:** `T2` ([kiem_dong_wp_mo_lai_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_mo_lai_test.py)) xanh trên Windows (`19/19`, `199/199`, `TU KIEM 9/9`, `TONG: DAT`); cặp `T1` (`ci_dang_ky_test.py` nền + ứng viên trên Windows của `N22`) là `not_run` trong phiên này.

---

### 1. ĐỐI CHIẾU LƯỢT TRƯỚC (`ADR-0068` Q1.4, `PROTOCOL §8`)

| Finding lượt 3 | Mức | `class_slug` | Nhãn | Bằng chứng tự đo tại `803fe884…` (Windows) |
|---|---|---|---|---|
| `F03` | `P3` | `ro-bien-moi-truong-may-chay-vao-gian-test` | **`ĐÃ VÁ THẬT`** | [probe_r4_results.json](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch/probe_r4_results.json) (`task-72`, rc `0`): `H4` `rbmo_doi_so` qua `chay_con` đạt **`9/9` cấu hình** (`clean`, `so_issue_999`, `so_issue_lowercase_win`, `so_issue_999_actions_true`, `ap_dung_true`, `viec_bad`, `gh_actions_repo_run_out_sum_ci_runner`, `pythonutf8_1`, `all_combined_no_token`), `out_exists: false`, `sum_exists: false`; gọi trực tiếp `rbmo_doi_so` (kèm `GH_TOKEN` giả `"gia-token-khong-that"`) đạt **`3/3` `DAT`** (`fake_gh_token_only`, `so_issue_999_only`, `all_four_plus_runner`); **`7/7` đột biến `rbmo_doi_so`** đều `GIET` dưới `all_combined_no_token`; **`19/19` CA `mo_lai_test.py`** đều `SONG` (`DAT`) dưới `all_combined_no_token`. |

*(Hai finding cũ đã đóng từ lượt trước: `F01` `P2` `gioi-han-env-windows-32k-viec` và `F02` `P3` `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` không bị chạm bởi diff 1 dòng `H3..H4`; `task-77` xác nhận `rbmo_than: DAT`, `M_bo_tran_dai: GIET`, `19/19`, `199/199`, `TONG: DAT`.)*

---

### 2. Quét cả lớp `ro-bien-moi-truong-may-chay-vao-gian-test`

Tập 9 biến `_env()` của [kiem_dong_wp_mo_lai.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_mo_lai.py) (xác nhận tự động qua regex `_env\("(\w+)"\)`): `AP_DUNG`, `GH_TOKEN`, `GITHUB_ACTIONS`, `GITHUB_OUTPUT`, `GITHUB_REPOSITORY`, `GITHUB_RUN_ID`, `GITHUB_STEP_SUMMARY`, `SO_ISSUE`, `VIEC`. Bộ thu [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_gate.py) chỉ đọc `BIEN_TOKEN = ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN")` (dòng `30`, `287`) và thêm `PYTHONUTF8="1"` khi gọi cổng (dòng `767`).

**Tệp test 1 — [kiem_dong_wp_mo_lai_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_mo_lai_test.py):**
- Dòng `198` (`BoiCanh.chay`): `patch.dict(os.environ, bo({**os.environ, **RUNNER, "GITHUB_OUTPUT": str(out), "GITHUB_STEP_SUMMARY": str(tt), **env}), clear=True)` — ghi đè `5/9` biến (`GITHUB_ACTIONS`, `GITHUB_REPOSITORY`, `GITHUB_RUN_ID`, `GITHUB_OUTPUT`, `GITHUB_STEP_SUMMARY`) và xoá thật khoá `BO`. Rà trọn 9 điểm gọi `s.chay` (`s.thu` dòng `221`, `s.ghi` dòng `228`, `rbmo_day_yaml` dòng `309`, `rbmo_doi_so` dòng `359`, `rbmo_tran` dòng `591`, `rbmo_viec` dòng `606`, `rbmo_bi_mat` dòng `650`, `651`, `672`): mọi điểm gọi đều truyền đủ biến mà nhánh lệnh đọc (`thu`: `GH_TOKEN`, `SO_ISSUE`, `AP_DUNG`; `ghi`: `GH_TOKEN`, `SO_ISSUE`, `VIEC`, còn `AP_DUNG` bị ngắt mạch ở dòng `420` `lenh == "ghi"`).
  - *Ghi chú nhỏ (không rò ở đường chạy hiện hành, không mở finding mới):* `BoiCanh.chay` không tự gỡ `GITHUB_PAT`/`GITHUB_TOKEN` (vốn do `rbmo_dau_cuoi` gọi `BO_THU` đọc); tuy nhiên `chay_con` dòng `914` đã lọc `BI_MAT` và `ENV_PROBE` trong `gate_test.py` dòng `1111` chặn mọi khoá bí mật, nên đường chạy test không bao giờ để lọt.
- Dòng `334` (`loi_lint`): gọi `actionlint` và `shellcheck` kế thừa `os.environ`; hai công cụ không đọc 9 biến đầu vào của mã (`rbmo_lint` đạt dưới `all_combined_no_token`).
- Dòng `361` (`rbmo_doi_so`): **đã vá** — lọc bỏ `SO_ISSUE`, `GH_TOKEN`, `AP_DUNG`, `VIEC`; ghi đè `GITHUB_ACTIONS`, `GITHUB_REPOSITORY`, `GITHUB_RUN_ID`, `PYTHONIOENCODING`. Hai biến chưa lọc (`GITHUB_OUTPUT`, `GITHUB_STEP_SUMMARY`) không được đọc/ghi ở đường thoát sớm `DauVaoSai` (rc `2`, trước `ket()`); phép đo xác nhận `out_exists: false`, `sum_exists: false`. Trên Windows `os.environ['so_issue']='999'` tự chuẩn hoá thành `['SO_ISSUE']` và bị lọc đúng.
- Dòng `546` (`rbmo_ghi`): `patch.dict(os.environ, {**RUNNER, "GH_TOKEN": TOKEN, "SO_ISSUE": str(N)})` (không `clear=True`) — ghi đè đủ 4 biến `Phien()` đọc + `GITHUB_RUN_ID`; `p.goi_ghi()` không đọc biến môi trường nào (`AP_DUNG`/`VIEC`/`GITHUB_OUTPUT`/`GITHUB_STEP_SUMMARY` không ảnh hưởng). `rbmo_ghi` đạt dưới `all_combined_no_token`.
- Dòng `641` (`rbmo_than`): vá hằng `RUNNER`, không vá `os.environ`. Dòng `683` (`rbmo_tap_ma`): vá `sys.modules`, không vá `os.environ`.
- Dòng `914` (`chay_con`): chỉ lọc `BI_MAT`, cố ý giữ biến khác xuống `--ca`; kiểm `chay_con_filters_fake_secrets` cho `rbmo_doi_so` và `rbmo_dau_cuoi` (khi cha có `SO_ISSUE=999` + token giả `GH_TOKEN`, `GITHUB_TOKEN`, `GITHUB_PAT`, `kdwg_token`) đều `SONG` (`DAT`).

**Tệp test 2 — [ci_dang_ky_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/.claude/dev/ci_dang_ky_test.py):**
- Diff của packet tại tệp này chỉ `+1/-0` (dòng `90`, thêm mẫu `MOI` cho `ops/kiem_dong_wp_mo_lai_test.py`), không thêm hay sửa subprocess/patch env nào.
- Các chỗ kế thừa `os.environ` có sẵn từ `master` (ngoài diff packet): `_chay_co_lap` dòng `1343` (truyền `os.environ` cộng `TMPDIR`/`TEMP`/`TMP`/`BIEN_MOC` xuống bộ test con — ống dẫn khiến CI đưa biến runner vào `mo_lai_test.py`, hiện đã được `mo_lai_test.py` cô lập đủ); dòng `2010`, `3063`, `3086`, `3115`, `3143`, `5080`, `5102`, `5113` (đã ghi đè `BIEN_MANH`/`BIEN_WORKERS` và thoát `2` trước `ke_hoach()`), và dòng `5186` (vá `FORCE_COLOR`/`PYTHON_COLORS`/`NO_COLOR`). Không điểm nào kế thừa biến đầu vào mới của `kiem_dong_wp_mo_lai.py` gây sai ca.

*(Quét phụ [kiem_dong_wp_gate_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-4/w/ops/kiem_dong_wp_gate_test.py): 0 lời gọi `patch.dict`; `chay_con` dòng `1138` lọc `BI_MAT`; `gate_test_rkdw_lay_under_fake_secrets` = `SONG` (`DAT`).)*

**Kết luận quét lớp:** **0 biểu hiện mở** → lớp `ro-bien-moi-truong-may-chay-vao-gian-test` chuyển sang **`dong`**.

---

### 3. Đột biến ngược dòng `361` (H4 → H3)

Trên bản sao tạm ngoài kho hoàn nguyên dòng `361` về `env = {**os.environ, **RUNNER, "GITHUB_ACTIONS": "x", "GITHUB_REPOSITORY": "x", "PYTHONIOENCODING": "ascii"}` ([probe_r4_results.json](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch/probe_r4_results.json)):
- `chay_con_clean`: `SONG` (`DAT`).
- `chay_con_so_issue_999`: **`GIET`** (`TIN_HIEU rbmo_doi_so`).
- `chay_con_so_issue_999_actions_true`: **`GIET`** (`TIN_HIEU rbmo_doi_so`).
- `chay_con_ap_dung_true` / `chay_con_viec_bad`: `SONG` (`DAT`) — vì `Phien()` thoát `2` trước khi đọc `AP_DUNG`/`VIEC`.
- Gọi trực tiếp `rbmo_doi_so`: `direct_fake_gh_token_only`, `direct_so_issue_999_only`, `direct_all_four` đều **`TIN_HIEU rbmo_doi_so`**.
- Đối chiếu stdout trực tiếp của `ops/kiem_dong_wp_mo_lai.py ghi`:
  - `H3_leaked` (`SO_ISSUE=999`, `GH_TOKEN=gia-tok`): rc `2`, `kdwg: đầu vào sai: GITHUB_ACTIONS, GITHUB_REPOSITORY`
  - `H3_SO_only` (`SO_ISSUE=999`): rc `2`, `kdwg: đầu vào sai: GITHUB_ACTIONS, GITHUB_REPOSITORY, GH_TOKEN`
  - `H4_filtered`: rc `2`, `kdwg: đầu vào sai: GITHUB_ACTIONS, GITHUB_REPOSITORY, GH_TOKEN, SO_ISSUE`

---

### 4. Bảng kết quả phép đo trên Windows

| nhóm | phép kiểm / lệnh | môi trường | rc | bằng chứng dương / chi tiết |
|---|---|---|---:|---|
| `passed` | Kiểm git (`HEAD`, `tree`, ancestry, `diff H3..H4`, `numstat base..H4`, EOL), `spec_sha256`, `kiem_b ten`, `kiem_b windows --tu-kiem` | Windows (sandbox) | `0` | Khớp `803fe884…` / `814d43d3…`; `1` dòng đổi; `1.500/12`; 6/6 LF thuần; `19 ca, 199 đột biến DAT`; `7 ca tự kiểm DAT`; worktree sạch trước và sau |
| `passed` | `actionlint -shellcheck= .github/workflows/ops-kiem-dong-wp.yml` và `shellcheck --version` | Windows (sandbox) | `0` | `ACTIONLINT_OK`; `ShellCheck 0.11.0` |
| `passed` | Kiểm trực tiếp stdout `H3_leaked` / `H3_SO_only` / `H4_filtered` trên `ops/kiem_dong_wp_mo_lai.py ghi` | Windows (sandbox) | `0` | Khớp từng chuỗi lỗi `DauVaoSai` nêu ở mục 3 |
| `passed` | [probe_r4.py](file:///C:/Users/ThangHD/.gemini/antigravity-cli/brain/abfba694-256e-4252-94bd-f21590a2d077/scratch/probe_r4.py) (`task-72`, `4m26s`) | Windows (ngoài sandbox, lọc `BI_MAT`) | `0` | `9/9` `rbmo_doi_so` `SONG`, `3/3` gọi trực tiếp `DAT`, `7/7` đột biến `rbmo_doi_so` `GIET`, `19/19` CA `SONG` dưới env đối kháng, đột biến ngược dòng `361` bị `GIET` khi có `SO_ISSUE=999` hoặc `GH_TOKEN` giả, `chay_con` lọc token giả đạt, `gate_test.chay_con('rkdw_lay')` đạt |
| `passed` | `python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` (`task-77`, `5m20s`) | Windows (ngoài sandbox, `chay_con` lọc `BI_MAT`) | `0` | **`CA: 19/19 dat`**, **`DOT BIEN: 199/199 bi giet dung ly do`**, **`TU KIEM PHAN HANG: DAT (9 dot bien)`**, **`TONG: DAT`** (dùng `-B` để không sinh `__pycache__` trong cây review; `--chi-tiet` chạy cùng mã nguồn và in đủ 19 + 199 ID kèm 4 dòng tổng kết) |
| `failed` (môi trường sandbox) | `probe_r4.py` lượt đầu trong sandbox (`task-44`, `1m47s`) | Windows (sandbox) | `0` | `rbmo_lint`, `rbmo_dang_ky`, `gate_test_rkdw_lay_under_fake_secrets` đạt trong sandbox; 17 CA cần `git clone` cục bộ bị chặn (`fatal: Could not read from remote repository`, giống lượt 1–3) |
| `skipped` | — | — | — | `0` |
| `not_run` | `ruff check --select F`; trọn bộ `ops/kiem_dong_wp_gate_test.py` ở lượt 4; cặp `T1` (`ci_dang_ky_test.py` nền + ứng viên trên Windows của `N22`); chạy trọn `199` đột biến `mo_lai_test.py` dưới env đối kháng | — | — | Máy này không cài `ruff` (`No module named ruff`, `where.exe ruff` không thấy); diff `H3..H4` không chạm `gate.py`/`gate_test.py` |
| `KHONG_DO_DUOC` | Kết quả đo trên Linux của phiên điều phối (`19/19`, `199/199`, `ruff F`), `N23`/`N25`/`N26`, `serving_model`/`serving_effort` (`ADR-0065`), API GitHub sống | — | — | Không truy cập mạng/API; máy review là Windows |

---

### 5. Bảng lớp (`ADR-0068`)

| `class_slug` | finding / biểu hiện | mức cao nhất còn mở | nguồn / SHA | trạng thái | cách vá chung | phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `ro-bien-moi-truong-may-chay-vao-gian-test` | `BoiCanh.chay()` dòng `198` (đã vá ở H3) + `F03`: `rbmo_doi_so` dòng `361` rò biến env cha | — | lượt 3 @ `36f73196…` → lượt 4 @ `803fe884…` | **`dong`** | `clear=True` + `**os.environ` ở dòng `198`; lọc `("SO_ISSUE", "GH_TOKEN", "AP_DUNG", "VIEC")` ở dòng `361` | `task-72`: `9/9` `rbmo_doi_so`, `3/3` trực tiếp, `7/7` đột biến `rbmo_doi_so` `GIET`, `19/19` CA đạt dưới env đối kháng; đột biến ngược dòng `361` `GIET` khi `SO_ISSUE=999` / `GH_TOKEN` giả; `task-77`: `19/19`, `199/199`, `TONG: DAT` |
| `gioi-han-env-windows-32k-viec` | `F01`: `VIEC` ASCII `> 32.767` vào `os.environ` Windows | — | lượt 1 → lượt 2 → lượt 3 → lượt 4 @ `803fe884…` | **`dong`** | `ensure_ascii=False` ở `BoiCanh.ghi`, giữ `dung_viec` ASCII, chốt `os.putenv = dat_env` | `task-77`: `rbmo_than: DAT`, `M_bo_tran_dai: GIET` |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F02`: 9 đột biến hẹp lượt 1 | — | kế thừa → lượt 1 → lượt 2 → lượt 3 (không đổi ở H4) | **`dong`** | Siết khẳng định ở lượt 2; H3..H4 chỉ đổi dòng `361` | Đã xác nhận `9/9` `GIET` ở lượt 3; `task-77`: `199/199 GIET` |
| `an-ninh-workflow-va-vong-lap-dong-mo` | — | — | kế thừa (`2`), r2 đã đóng; H1..H4 không đổi tệp 1–2 | `dong` | Giữ nguyên tệp 1–2 từ H1 | `task-77`: `rbmo_hinh_yaml`, `rbmo_day_yaml`, `rbmo_lint`, `rbmo_bi_mat`, `rbmo_tran`, `rbmo_ghi`, `rbmo_dau_cuoi` đều `DAT`; `actionlint` và `shellcheck 0.11.0` rc `0` |
| `so-do-nen-troi-va-sai-so-l1-l5` | — | — | kế thừa (`3`), r2 đã đóng | `dong` | Không đổi từ H2 | Đã đạt ở lượt 2; không chạm mã đo nền |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | — | — | kế thừa (`2`), r3 đã đóng | `dong` | Tệp 2 giữ nguyên từ H1 | `task-77`: `rbmo_doi_so`, `rbmo_doc_issue`, `rbmo_la_packet`, `rbmo_ap`, `rbmo_quyet`, `rbmo_ghi`, `rbmo_viec` đều `DAT` |
| `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` | — | — | kế thừa (`0`), r3 đã đóng | `dong` | Tài liệu không đổi từ H2 | Đã đạt ở lượt 2; không chạm tài liệu |
| `duong-dan-khong-tuong-thich-windows` | — | — | kế thừa (`1`, A1) | `dong` | `TEN_WIN`, `newline="\n"` | `task-77`: `19/19 CA` đạt trên Windows |
| `ro-token-env-tien-trinh-con-test` | — | — | kế thừa (`1`, A1) | `dong` | `ENV_PROBE` + lọc `BI_MAT` | `task-77`: `rbmo_bi_mat: DAT`; `task-72`: `chay_con_filters_fake_secrets` đạt cho cả `mo_lai_test.py` và `gate_test.py` |

---

### 6. Kết luận

- **0 finding P0, P1, P2, P3 mở** tại `803fe8844733749a0fc522d424f701e0cabfb206`; `F03` (`P3`) đã **`ĐÃ VÁ THẬT`** và lớp `ro-bien-moi-truong-may-chay-vao-gian-test` đã đóng.
- Lưu ý điều phối (`ADR-0060` M6): `CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu cặp T1 (ci_dang_ky_test.py) nền + ứng viên trên Windows của N22, lượt CI PR / N23 (full_mutant_audit) xanh trên đúng head H4, ruff F cục bộ trên Windows (chưa cài), connector review đúng head, human audit K4 và duyệt E5 của chủ kho.`

VERDICT: APPROVE
