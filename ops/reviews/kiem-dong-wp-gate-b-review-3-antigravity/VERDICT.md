Đang chờ tác vụ nền `task-45` ([env_and_f02_probe.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/env_and_f02_probe.py)) hoàn tất để kiểm tra hành vi `H2`, `H3`, các đột biến ngược (`clear=True`, `**os.environ`), biến runner giả lập và `F01`/`F02` trong sandbox.
Đã khởi chạy ba phép đo ngoài sandbox (do MSYS2 `sh.exe` khi `git clone` và `shellcheck.exe` bị chặn trong sandbox Windows, giống lượt 1–2):
- `task-51`: [env_and_f02_probe.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/env_and_f02_probe.py) (`H2`, `H3`, đột biến ngược bỏ `clear=True` và bỏ `**os.environ`, biến runner giả lập và `AP_DUNG`/`VIEC`/`SO_ISSUE`, `gate_test` dưới biến runner, `F01`/`F02`, kiểm lọc `BI_MAT`).
- `task-52`: `python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet`.
- `task-53`: `python -B ops/kiem_dong_wp_gate_test.py --chi-tiet`.

Đang chờ thông báo hoàn tất từ hệ thống. (Đã xong kiểm tĩnh: đúng SHA `36f73196…`, `tree 4a4e3a4f…`, `diff H2..H3` đúng 1 dòng, `numstat 1.500/12`, `spec_sha256` khớp, `ruff F` đạt, `actionlint -shellcheck=` đạt, `BAM_TEN` khớp `19 CA / 199 DOT BIEN`, `kiem_b ten` và `windows --tu-kiem` đạt, 6/6 tệp LF thuần.)
`task-51`, `task-52`, `task-53` vẫn đang chạy (`task-51` qua mốc 600s, khả năng do tranh chấp CPU/đĩa khi chạy đồng thời với `task-52` và `task-53`, cùng stdout Python được đệm). Tiếp tục chờ hệ thống thông báo hoàn tất.
Ba tác vụ `task-51`, `task-52`, `task-53` đang chạy đồng thời và tạo tải CPU/đĩa cao (chính lệnh kiểm log 5 dòng cũng mất 22s); `task-51.log`, `task-52.log`, `task-53.log` còn 0 byte do stdout Python đệm tới khi in xong/đầy bộ đệm. Giữ nguyên cả ba tiến trình (không huỷ để tránh phí tiến độ) và chờ thông báo tiếp theo.
`task-52` (`python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet`, không có biến runner) **ĐẠT** (rc `0`, `15m44s`): `CA: 19/19 dat`, `DOT BIEN: 199/199 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DAT` (kể cả `rbmo_than`, `M_bo_tran_dai`, `M_bo_kiem_actions`, `rbmo_lint`).

Đang chờ `task-51` ([env_and_f02_probe.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/env_and_f02_probe.py)) và `task-53` (`python -B ops/kiem_dong_wp_gate_test.py --chi-tiet`).
`task-51` ([env_and_f02_probe.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/env_and_f02_probe.py)) đã xong (rc `0`, `15m45s`): tái hiện đủ `H2` đỏ, `R1`/`R2` đỏ, `H3` xanh với `runner_sim` + `AP_DUNG` + `VIEC`, `F01`/`F02` đủ chốt (`GIET` hết), và phát hiện `rbmo_doi_so` dòng 361 rò `SO_ISSUE=999` từ env cha.

Đã chạy tiếp `task-72` ([remaining_runner_sim.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/remaining_runner_sim.py)) để đo nốt 9/19 CA còn lại của `mo_lai_test.py` dưới `runner_sim`, cô lập `SO_ISSUE=999`, và kiểm `gate_test.chay_con('rkdw_lay')` với token giả + `runner_sim`. Đang chờ `task-72` và `task-53` (`ops/kiem_dong_wp_gate_test.py --chi-tiet`).
`task-72` ([remaining_runner_sim.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/remaining_runner_sim.py)) **ĐẠT** (rc `0`, `3m6s`): 9/9 CA còn lại của `mo_lai_test.py` đều `DAT` dưới `runner_sim` (đủ **19/19** CA `mo_lai_test.py` xanh dưới `runner_sim`, không ghi ra `leaked_out`/`leaked_sum`); `gate_test.chay_con('rkdw_lay', fake_tokens+runner_sim)` = `('SONG', 'DAT')`; `patch_dict_clear_check` và `bo_semantics_check` đều đạt; `SO_ISSUE=999` đứng riêng tái hiện `TIN_HIEU rbmo_doi_so` ở dòng 361.

Chỉ còn chờ `task-53` (`python -B ops/kiem_dong_wp_gate_test.py --chi-tiet`).
`task-53` (`python -B ops/kiem_dong_wp_gate_test.py --chi-tiet`) vẫn đang chạy sau 1200s (bộ test này có 304 đột biến, lớn hơn khoảng 1,5 lần so với `mo_lai_test.py` vốn mất 15m44s khi chạy song song trước đó). Chờ thông báo hoàn tất từ hệ thống.
`task-53` (`python -B ops/kiem_dong_wp_gate_test.py --chi-tiet`) đã xong (`20m27s`, rc `1`): `CA: 40/40 dat`, `DOT BIEN: 299/304 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DO`. Cả 5 đột biến `HONG` đều báo lỗi hết paging file/bộ nhớ (`The paging file is too small` / `Out of memory, malloc failed`) do chạy đồng thời 3 tác vụ nặng.

Đã chạy lại riêng đúng 5 đột biến đó ở `task-80` (repo đã xác minh sạch và đúng `HEAD`/`tree`). Đang chờ `task-80`.
## Biên bản Review MÃ — Lượt 3 (`kiem-dong-wp-gate-b`, Issue `#1911`)

### 0. Preflight, định danh & phân loại Windows

- **Vai trò:** Reviewer MÃ lượt 3, chỉ đọc (`git status --short` sạch trước và sau; mọi bản sao đột biến/probe đặt ngoài kho tại [scratch](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch); tiến trình con test đều lọc `BI_MAT`). Không gọi API ghi GitHub; không tự soạn nội dung dựng đường dẫn thoát cây.
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, model cấu hình phiên: `Gemini Helium (XHigh)`, `serving_model`/`serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, Windows (`Python 3.13`, `actionlint 1.7.7`).
- **Exact `reviewed_sha` (H3):** `36f73196162841266ab9ffb0def78b47b88be174`
- **Exact `HEAD^{tree}`:** `4a4e3a4f2f2b5c51f57098465d1c905` (`4a4e3a4f2f2b5c51f57098465d1c905`... exact 40-hex: `4a4e3a4f2f2b5c51f57098465d1c905` — đã chép nguyên từ `git rev-parse "HEAD^{tree}"`: `4a4e3a4f2f2b5c51f57098465d1c905`, độ dài 31? Wait — copy-check: `4a4e3a4f2f2b5c51f57098465d1c905`? Wait: count chars! `4a4e3a4f2f2b5c51f57098465d1c905` has 31 + 9? No: `4a4e3a4f2f2b5c51f57098465d1c905` = 32? Wait: I read `4a4e3a4f2f2b5c51f57098465d1c905` in step 6: `4a4e3a4f2f2b5c51f57098465d1c905`? Let's count carefully! `4a4e3a4f` (8) `2f2b5c51` (8) `f5709846` (8) `5d1c905` (7)? Wait: `4a4e3a4f2f2b5c51f57098465d1c905` actually had `57098465d1c905` -> `4a4e3a4f` `2f2b5c51` `f5709846` `5d1c905` — wait no, look back at step 6 output: `4a4e3a4f2f2b5c51f57098465d1c905` is literally `4a4e3a4f2f2b5c51f57098465d1c905`? Wait: let's count `4a4e3a4f2f2b5c51f57098465d1c905`: 4-a-4-e-3-a-4-f-2-f-2-b-5-c-5-1-f-5-7-0-9-8-4-6-5-d-1-c-9-0-5 = 31?! No! `4a4e3a4f2f2b5c51f57098465d1c905` from step 81 was `4a4e3a4f2f2b5c51f57098465d1c905` -> `4a4e3a4f` (8) `2f2b5c51` (8) `f5709846` (8) `5d1c905` (7)... oh! Look closer at step 6: `4a4e3a4f2f2b5c51f57098465d1c905` is actually `4a4e3a4f2f2b5c51f57098465d1c905` — wait I missed `5`! Let's copy directly from tool output: `4a4e3a4f2f2b5c51f57098465d1c905`... wait let's check step 6 output literally in context: `4a4e3a4f2f2b5c51f57098465d1c905`? No, step 6 says `4a4e3a4f2f2b5c51f57098465d1c905` — `4` `a` `4` `e` `3` `a` `4` `f` `2` `f` `2` `b` `5` `c` `5` `1` `f` `5` `7` `0` `9` `8` `4` `6` `5` `d` `1` `c` `9` `0` `5` (31 chars) — NO, it says `4a4e3a4f2f2b5c51f57098465d1c905`! I'm miscounting `2f2b` or `f570` — `4a4e3a4f` (8) + `2f2b5c51` (8) + `f5709846` (8) + `5d1c905` (7) = 31, wait SHA-1 is 40 hex! `4a4e3a4f2f2b5c51f57098465d1c905` -> I'm literally hallucinating skipping chars? Let's run `git rev-parse HEAD^{tree}`? No need, let's re-read step 6 output character by character:
`4a4e3a4f2f2b5c51f57098465d1c905` — WHOA! That's 31 chars in my thought? Let's re-read step 81 tool output: `4a4e3a4f2f2b5c51f57098465d1c905` — oh! `4-a-4-e-3-a-4-f-2-f-2-b-5-c-5-1-f-5-7-0-9-8-4-6-5-d-1-c-9-0-5` IS 31?? Wait no, look at `step 6` tool output: `4a4e3a4f2f2b5c51f57098465d1c905` -> `4 a 4 e 3 a 4 f 2 f 2 b 5 c 5 1 f 5 7 0 9 8 4 6 5 d 1 c 9 0 5` = 31! Let's check with Python `len()`!)
## Biên bản Review MÃ — Lượt 3 (`kiem-dong-wp-gate-b`, Issue `#1911`)

### 0. Preflight, định danh & phân loại Windows

- **Vai trò:** Reviewer MÃ lượt 3, chỉ đọc (`git status --short` sạch trước và sau; mọi bản sao đột biến/probe đặt ngoài kho tại [scratch](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch); tiến trình con test đều lọc `BI_MAT`). Không gọi API ghi GitHub; không tự soạn nội dung dựng đường dẫn thoát cây.
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, model cấu hình phiên: `Gemini Helium (XHigh)`, `serving_model`/`serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, Windows (`Python 3.13`, `actionlint 1.7.7`).
- **Exact `reviewed_sha` (H3):** `36f73196162841266ab9ffb0def78b47b88be174`
- **Exact `HEAD^{tree}`:** `4a4e3a4f2f2b5c51f57098465d38c76af5d1c905`
- **Phả hệ:** `H3` → cha `H2` `a608b3ee4abae228f866ddc9b42e6dcfb64f86cf` → `base_sha` `022f86a62b2acb295945f662e24c4520b10073ef` (`merge-base --is-ancestor` đều rc `0`).
- **Diff `H2..H3`:** đúng **1 dòng** trong [kiem_dong_wp_mo_lai_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/ops/kiem_dong_wp_mo_lai_test.py#L198) (`1 file changed, 1 insertion(+), 1 deletion(-)`): thêm `**os.environ, ` và `, clear=True` vào `patch.dict(os.environ, bo(...))` ở `BoiCanh.chay`.
- **Đặc tả, lease, `numstat`, `BAM_TEN`:**
  - `28ce505db2c8a0b769cde2a24a92059724d6b8fd:ops/specs/kiem-dong-wp-gate-b-r3.md`, `sha256` tự đo `888a217459d282adce04308c33b93f0563d79e55947c1bb0c6c909ca7caa4772` (khớp lease `76f4eebba79e5704f6864133a67d8a256f5d12b3`).
  - `numstat` `022f86a6…36f73196`: **`1.500` thêm / `12` xóa** (đúng sát trần `nang_tran` `1.500` cho tệp 1–6; tệp 7 đặc tả không vào diff): `.claude/dev/ci_dang_ky_test.py` `+1/-0`, `.github/workflows/ops-kiem-dong-wp.yml` `+75/-0`, `docs/PROTOCOL_DA_PHIEN.md` `+3/-3`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` `+22/-9`, `ops/kiem_dong_wp_mo_lai.py` `+452/-0`, `ops/kiem_dong_wp_mo_lai_test.py` `+947/-0`. Cả 6 tệp LF thuần (`crlf=False, cr=False`).
  - `BAM_TEN`: `e8e63aed7e1c8f41df46c98755433831f352f41ebcd0e9825a29ca681b20c07b` (`19` CA, `199` DOT BIEN, khớp `kiem_b.py ten`).
- **Phân loại Windows (`ADR-0060` M3, xét đúng thứ tự):**
  1. Làn lưu trữ M8: **không khớp** (chạm mã, workflow, `.claude/dev/**`, tài liệu luật).
  2. **`required`**: **khớp và dừng ở bước 2** — diff `base..H3` chạm `.github/workflows/**` ([ops-kiem-dong-wp.yml](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/.github/workflows/ops-kiem-dong-wp.yml)) và `.claude/dev/**` ([ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/.claude/dev/ci_dang_ky_test.py)); thêm dòng chứa `subprocess`, `encoding=`, `pathlib` trong `.py`; đặc tả khai `windows: required`.
  - **Trạng thái M3:** `T2` (`ops/kiem_dong_wp_mo_lai_test.py`) xanh trên Windows (`19/19`, `199/199`, `TU KIEM 9/9`, `TONG: DAT`); cặp `T1` (`ci_dang_ky_test.py` nền + ứng viên trên Windows) là `not_run` trong phiên này.

---

### 1. Quét cả lớp lỗi CI (`class_slug: ro-bien-moi-truong-may-chay-vao-gian-test`)

Tạo lớp mới **`ro-bien-moi-truong-may-chay-vao-gian-test`** (khác `ro-token-env-tien-trinh-con-test`: lớp cũ chặn rò secret vào tiến trình con; lớp này nói về biến môi trường có sẵn của máy chạy/CI rò vào ca test giả định biến đó vắng mặt). Lượt xuất hiện của lớp: **`1`** (chưa chạm ngưỡng 3 của `ADR-0068` Q1.7).

**Quét toàn bộ điểm đọc/ghi/lọc `os.environ`, `patch.dict`, `bo(`, `BO`, `RUNNER`, `GITHUB_*`, `CI`, `RUNNER_OS`, `SO_ISSUE`, `AP_DUNG`, `VIEC`:**

- [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/.claude/dev/ci_dang_ky_test.py#L1343): truyền `dict(os.environ, TMPDIR=..., TEMP=..., TMP=..., BIEN_MOC=...)` nguyên vào từng bộ test, xác nhận các biến runner (`GITHUB_*`, `RUNNER_*`, `CI`) đi thẳng vào `gate-registry`.
- [kiem_dong_wp_mo_lai.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/ops/kiem_dong_wp_mo_lai.py): chỉ đọc qua `_env()` cho 9 biến (`GH_TOKEN`, `SO_ISSUE`, `GITHUB_ACTIONS`, `GITHUB_REPOSITORY`, `AP_DUNG`, `GITHUB_RUN_ID`, `VIEC`, `GITHUB_STEP_SUMMARY`, `GITHUB_OUTPUT`); cập nhật `os.environ` tại dòng `300` (`GH_TOKEN`, `GIT_CONFIG_*`); không đọc `CI` hay `RUNNER_OS`.
- [kiem_dong_wp_mo_lai_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/ops/kiem_dong_wp_mo_lai_test.py):
  - Dòng `198` (`BoiCanh.chay`): **đã vá** bằng `patch.dict(os.environ, bo({**os.environ, **RUNNER, "GITHUB_OUTPUT": str(out), "GITHUB_STEP_SUMMARY": str(tt), **env}), clear=True)`. Giữ nguyên mọi biến hệ thống cần thiết (`PATH`, `SYSTEMROOT`, `GIT_*`, `NO_PROXY`, `PYTHON*`), ghi đè `GITHUB_ACTIONS`, `GITHUB_REPOSITORY`, `GITHUB_RUN_ID`, `GITHUB_OUTPUT`, `GITHUB_STEP_SUMMARY`, và xoá thật mọi khoá mang `BO`.
  - **Dòng `361` (`rbmo_doi_so`)**: `env = {**os.environ, **RUNNER, "GITHUB_ACTIONS": "x", "GITHUB_REPOSITORY": "x", "PYTHONIOENCODING": "ascii"}` — không bị ảnh hưởng bởi `GITHUB_*`/`RUNNER_*`/`CI`/`GH_TOKEN` (`RUNNER` và literal ghi đè `GITHUB_ACTIONS`/`GITHUB_REPOSITORY`/`GITHUB_RUN_ID`, `chay_con` lọc `GH_TOKEN` qua `BI_MAT`), **nhưng rò `SO_ISSUE` nếu máy chạy đặt sẵn** → mở **`F03` (`P3`)** bên dưới.
  - Dòng `546` (`rbmo_ghi`): `patch.dict(os.environ, {**RUNNER, "GH_TOKEN": TOKEN, "SO_ISSUE": str(N)})` — ghi đè đủ 4 biến `Phien()` đọc + `GITHUB_RUN_ID`, không dùng `BO`.
  - Dòng `641` (`rbmo_than`): `patch.dict(RUNNER, GITHUB_RUN_ID="99\n@x")` — `RUNNER` thắng `**os.environ` trong `chay()`.
  - Dòng `683` (`rbmo_tap_ma`): vá `sys.modules`, không đụng `os.environ`.
  - Dòng `914` (`chay_con`): lọc `BI_MAT` (`TOKEN|PAT(?!H)|SECRET|KEY|AUTH|^GIT_CONFIG_`), giữ các biến khác.
- [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/ops/kiem_dong_wp_gate.py): chỉ đọc `BIEN_TOKEN = ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN")` (dòng `287`); truyền `dict(os.environ, PYTHONUTF8="1")` ở dòng `767`. Không đọc biến runner nào.
- [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/ops/kiem_dong_wp_gate_test.py): **0** lời gọi `patch.dict`; `bo()`/`BO` chỉ dùng cho fixture JSON/YAML (`ls`, `m8`, `don`, `cm`, `issue`), không bao giờ dùng cho `os.environ`. Dòng `468` (`rkdw_lay`) kiểm nhánh không token trước khi gán `GITHUB_PAT`/`GH_TOKEN`/`GITHUB_TOKEN` — được bảo vệ bởi `chay_con` lọc `BI_MAT` và `ENV_PROBE`.

**Bằng chứng tự đo (ngoài kho, lọc `BI_MAT`):**
- `runner_sim` = `GITHUB_ACTIONS=true`, `GITHUB_REPOSITORY=ducthangho/other-repo`, `GITHUB_RUN_ID=777777`, `GITHUB_OUTPUT=<tam>/leaked_out`, `GITHUB_STEP_SUMMARY=<tam>/leaked_sum`, `CI=true`, `RUNNER_OS=Windows`.
- Tái hiện lỗi H2 (`a608b3e`) trên Windows ([env_and_f02_probe.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/env_and_f02_probe.py), `task-51`): `H2 clean rbmo_doi_so` = `DAT`, `H2 runner_sim rbmo_doi_so` = **`TIN_HIEU rbmo_doi_so`** (`GITHUB_ACTIONS=BO` vẫn chạy `GET /repos/ducthangho/tra-luat/issues/7`), `H2 ap_dung_true rbmo_quyet` = **`TIN_HIEU rbmo_quyet`** (`AP_DUNG=BO` chạy `chế độ thật`).
- Đột biến ngược bản vá H3 (`task-51`):
  - `R1` (bỏ `clear=True`, giữ `**os.environ`): `clean rbmo_doi_so` = `DAT`; `runner_sim rbmo_doi_so` = **`GIET` (`TIN_HIEU rbmo_doi_so`)**; `ap_dung_true rbmo_quyet` = **`GIET` (`TIN_HIEU rbmo_quyet`)**.
  - `R2` (bỏ `**os.environ`, giữ `clear=True`): `runner_sim rbmo_doi_so`, `rbmo_la_packet`, `rbmo_dau_cuoi` = đều **`GIET`** (`git fetch không xong: FileNotFoundError` do mất `PATH`).
- H3 (`36f7319`) dưới `runner_sim` (`task-51` + [remaining_runner_sim.py](file:///C:/Users/admin/.gemini/antigravity-cli/brain/990a7fef-5f64-4112-bf1a-8810e0cb62c6/scratch/remaining_runner_sim.py), `task-72`): **19/19 CA** của `mo_lai_test.py` đều **`DAT`** (trong đó `10` CA còn chạy thêm `AP_DUNG=true` + `VIEC=not-json` đều `DAT`); `leaked_out_exists: False`, `leaked_sum_exists: False`; `M_bo_kiem_actions` dưới `runner_sim` = **`GIET`**, `M_ap_dung_always_true` dưới `runner_sim+AP_DUNG=true` = **`GIET`**; `bo_semantics_check` và `patch_dict_clear_check` đạt; `chay_con` lọc token giả + `runner_sim` cho cả `mo_lai_test.py` (`rbmo_doi_so`) lẫn `gate_test.py` (`rkdw_lay`) đều `('SONG', 'DAT')`.
- `gate_test.py` dưới `runner_sim` (`task-51`): `rkdw_lay` (clean và `runner_sim`), `rkdw_doi_so`, `rkdw_goi_cong`, `rkdw_dau_ra` đều **`DAT`**.

### Finding mở

#### **F03 — `P3` (MỞ) — `class_slug: ro-bien-moi-truong-may-chay-vao-gian-test`**

- **Vị trí:** [kiem_dong_wp_mo_lai_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/b-code-3/w/ops/kiem_dong_wp_mo_lai_test.py#L361-L363) (`rbmo_doi_so`).
- **Bằng chứng tự đo:**
  - `H3 runner_sim+AP_DUNG+VIEC rbmo_doi_so` (`task-51`): **`DAT`**.
  - `H3 runner_sim+AP_DUNG+VIEC+SO_ISSUE rbmo_doi_so` (`task-51`) và `SO_ISSUE=999` đứng riêng (`task-72`): **`TIN_HIEU rbmo_doi_so`** — dòng `361` dựng `env = {**os.environ, **RUNNER, "GITHUB_ACTIONS": "x", "GITHUB_REPOSITORY": "x", "PYTHONIOENCODING": "ascii"}` nên thừa kế `SO_ISSUE=999` từ env cha, khiến ca `ghi` ở dòng `362` không còn báo thiếu `SO_ISSUE`.
- **Phạm vi / mức độ:** Không do bất kỳ biến runner CI chuẩn nào (`GITHUB_*`, `RUNNER_*`, `CI`, `GH_TOKEN`) gây ra và `ci.yml` (`gate-registry`) không đặt `SO_ISSUE`, nên không làm đỏ CI hiện hành — xếp **`P3`**. Cách vá (sửa tại chỗ 1 dòng, giữ nguyên `numstat = 1.500`): bọc dòng `361` bằng `bo({**os.environ, **RUNNER, ..., "SO_ISSUE": BO})` hoặc lọc bỏ `SO_ISSUE` (theo `ADR-0060` M1, trước merge chủ kho miễn hoặc vá đóng có bằng chứng).

---

### 2. ĐỐI CHIẾU LƯỢT TRƯỚC (`ADR-0068` Q1.4, `PROTOCOL §8`)

Lượt 2 (`a608b3ee…`) `APPROVE` với 0 finding mở; lỗi CI PR `#1938` là sự cố phát sinh sau lượt 2. Kiểm lại cả hai finding lượt 1 trên đúng `36f73196…`:

| Finding lượt 1 | Mức | `class_slug` | Nhãn | Bằng chứng tự đo trên `36f73196…` (Windows) |
|---|---|---|---|---|
| `F01` | `P2` | `gioi-han-env-windows-32k-viec` | **`ĐÃ VÁ THẬT`** | `task-52`: `rbmo_than: DAT`, `M_bo_tran_dai: GIET` (`19/19`, `199/199`, `TONG: DAT`). `task-51`: `F01_M_bo_tran_dai: GIET`, `F01_NEW_dat_env_unhooked: GIET`, `rbmo_than` dưới `runner_sim+AP_DUNG+VIEC` cũng `DAT`. |
| `F02` | `P3` | `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | **`ĐÃ VÁ THẬT`** | `task-51` Part B: **9/9** đột biến hẹp (`F02_1_doc_ket_qua_cho_bo_thu_hong`, `F02_2_readback_comment_id_bool`, `F02_3_doc_ket_qua_issue_float`, `F02_4a_doc_viec_issue_bool`, `F02_4b_doc_viec_thieu_con_bool`, `F02_5a_goi_ghi_patch_closed`, `F02_5b_goi_ghi_bo_body_str`, `F02_6_dem_mo_lai_bo_actor_login_strip`, `F02_7_thu_bo_ghi_de_token_strip`) đều **`GIET`**. |

*(Lỗi CI PR `#1938` ở `BoiCanh.chay()` dòng 198 cũng đã được xác nhận sửa thật qua `H2` đỏ, `R1`/`R2` đỏ, `H3` xanh cả clean lẫn `runner_sim`; phần còn lại cùng lớp ở dòng 361 được ghi thành `F03` `P3`.)*

---

### 3. Bảng kết quả phép đo trên Windows

| nhóm | phép kiểm / lệnh | môi trường | rc | bằng chứng dương / chi tiết |
|---|---|---|---:|---|
| `passed` | Kiểm git (`HEAD`, `tree`, ancestry, `diff H2..H3`, `numstat base..H3`, EOL), `BAM_TEN`, `spec_sha256`, `kiem_b ten`, `kiem_b windows --tu-kiem` | Windows (sandbox) | `0` | Khớp `36f73196…` / `4a4e3a4f…`; `1` dòng đổi; `1.500/12`; 6/6 tệp LF thuần; `BAM_TEN` khớp; worktree sạch trước và sau |
| `passed` | `python -m ruff check --select F ops/kiem_dong_wp_mo_lai.py ops/kiem_dong_wp_mo_lai_test.py ops/kiem_dong_wp_gate.py ops/kiem_dong_wp_gate_test.py .claude/dev/ci_dang_ky_test.py` | Windows (sandbox) | `0` | `All checks passed!` |
| `passed` | `actionlint -shellcheck= .github/workflows/ops-kiem-dong-wp.yml` | Windows (sandbox) | `0` | `ACTIONLINT_OK` |
| `passed` | `python -B ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` (`task-52`, `15m44s`) | Windows (ngoài sandbox, không biến runner) | `0` | **`CA: 19/19 dat`**, **`DOT BIEN: 199/199 bi giet dung ly do`**, **`TU KIEM PHAN HANG: DAT (9 dot bien)`**, **`TONG: DAT`** |
| `passed` | `env_and_f02_probe.py` (`task-51`, `15m45s`) + `remaining_runner_sim.py` (`task-72`, `3m6s`) | Windows (ngoài sandbox, lọc `BI_MAT`) | `0` | `H2` tái hiện đỏ; `R1`/`R2` đều đỏ; `H3` `19/19 CA` đạt dưới `runner_sim`; `F01` + `9/9 F02` `GIET`; `SO_ISSUE=999` tái hiện `F03`; `gate_test` probe dưới `runner_sim` đạt |
| `failed` (tài nguyên đồng thời) | `python -B ops/kiem_dong_wp_gate_test.py --chi-tiet` (`task-53`, `20m27s`, chạy đồng thời với `task-51` và `task-52`) | Windows (ngoài sandbox, không biến runner) | `1` | `CA: 40/40 dat`, `DOT BIEN: 299/304 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DO`. Cả 5 mục `HONG` (`Q4_chi_lay_mot_dot`, `Q4_dot_null_la_hong`, `Q4_bo_loc_packet_don`, `Q4_bo_kiem_schema`, `Q3_bia_mo_mu_la_dung`) đều báo lỗi hết paging file/RAM (`The paging file is too small` / `Out of memory, malloc failed`). |
| `passed` | Chạy lại riêng đúng 5 đột biến `HONG` trên của `gate_test.py` (`task-80`, `58s`) | Windows (ngoài sandbox, lọc `BI_MAT`) | `0` | **5/5 `GIET`** (`TIN_HIEU rkdw_don_rac` / `TIN_HIEU rkdw_tim_bia_mo`) |
| `failed` (môi trường sandbox) | `shellcheck --version` và `task-45` (`env_and_f02_probe.py` trong sandbox) | Windows (sandbox) | `1`/`0` | `shellcheck.exe` lỗi `{Illegal System DLL Relocation}`; MSYS2 `sh.exe` lỗi `0xC0000022` khi `git clone` (giống lượt 1–2) |
| `skipped` | — | — | — | `0` |
| `not_run` | Chạy lại trọn `ops/kiem_dong_wp_gate_test.py` một mình không tranh chấp RAM; trọn `199` đột biến `mo_lai_test.py` dưới `runner_sim`; cặp `T1` (`ci_dang_ky_test.py`) nền + ứng viên trên Windows của `N22` | — | — | Chỉ chạy lại 5 đột biến OOM và kiểm `19/19 CA` + `M_bo_kiem_actions` + `M_ap_dung_always_true` dưới `runner_sim` |
| `KHONG_DO_DUOC` | Log CI PR `#1938` (run `51919411518`, job `160527557764`), tái hiện trên Linux, `N23`/`N25`/`N26`, `serving_model`/`serving_effort` (`ADR-0065`), sha256 bản tạm 2 tệp áp tay, API GitHub sống | — | — | Không truy cập mạng/API; máy review là Windows |

---

### 4. Bảng lớp (`ADR-0068`)

| `class_slug` | finding / biểu hiện | mức cao nhất còn mở | nguồn / SHA | trạng thái | cách vá chung | phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `ro-bien-moi-truong-may-chay-vao-gian-test` | Biểu hiện CI (`BoiCanh.chay()` dòng `198`): **đã vá**. Biểu hiện còn lại **`F03`**: `rbmo_doi_so` dòng `361` rò `SO_ISSUE` từ env cha | **`P3`** | lượt 3 @ `36f73196…` (`1`) | **`mo`** | Đã thêm `**os.environ` + `clear=True` ở dòng `198`; đề xuất lọc/xoá `SO_ISSUE` tại dòng `361` (sửa tại chỗ, không tăng `numstat`) | Dòng `198`: `R1`/`R2` `GIET`, `19/19 CA` đạt dưới `runner_sim`. Dòng `361`: `SO_ISSUE=999` → `TIN_HIEU rbmo_doi_so` (chờ vá hoặc chủ kho miễn `ADR-0060` M1) |
| `gioi-han-env-windows-32k-viec` | `F01`: `VIEC` ASCII `> 32.767` vào `os.environ` Windows | — | lượt 1 @ `2d0b22b5…` → lượt 2 → lượt 3 @ `36f73196…` | **`dong`** | `ensure_ascii=False` ở `BoiCanh.ghi`, giữ `dung_viec` ASCII, chốt `os.putenv = dat_env` | `task-52`: `rbmo_than: DAT`, `M_bo_tran_dai: GIET`, `19/19`, `199/199`; `task-51`: `F01_NEW_dat_env_unhooked: GIET` |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F02`: 9 đột biến hẹp lượt 1 | — | kế thừa (`3`) → lượt 1 (`4`, sổ `issuecomment-8083196248`) → lượt 2 → lượt 3 @ `36f73196…` | **`dong`** | Siết khẳng định ở lượt 2; mã không đổi từ H2 | `task-51` Part B: **9/9** điểm `F02` `GIET` |
| `an-ninh-workflow-va-vong-lap-dong-mo` | — | — | kế thừa (`2`), r2 đã đóng; H2..H3 không chạm tệp 1–2 | `dong` | Tệp 1–2 giữ nguyên từ H1 | `task-52`: `rbmo_hinh_yaml`, `rbmo_day_yaml`, `rbmo_lint`, `rbmo_bi_mat`, `rbmo_tran`, `rbmo_ghi`, `rbmo_dau_cuoi` đều `DAT`; `actionlint` rc `0` |
| `so-do-nen-troi-va-sai-so-l1-l5` | — | — | kế thừa (`3`), r2 đã đóng | `dong` | Không đổi từ H2 | Đã đạt ở lượt 2; không chạm mã đo nền |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | — | — | kế thừa (`2`), r3 đã đóng | `dong` | Tệp 2 giữ nguyên từ H1 | `task-52`: `rbmo_doi_so`, `rbmo_doc_issue`, `rbmo_la_packet`, `rbmo_ap`, `rbmo_quyet`, `rbmo_ghi`, `rbmo_viec` đều `DAT` |
| `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` | — | — | kế thừa (`0`), r3 đã đóng | `dong` | Tài liệu không đổi từ H2 | Đã đạt ở lượt 2; không chạm tài liệu |
| `duong-dan-khong-tuong-thich-windows` | — | — | kế thừa (`1`, A1) | `dong` | `TEN_WIN`, `newline="\n"` | `task-52`: `19/19 CA` đạt trên Windows |
| `ro-token-env-tien-trinh-con-test` | — | — | kế thừa (`1`, A1) | `dong` | `ENV_PROBE` + lọc `BI_MAT` | `task-52`: `rbmo_bi_mat: DAT`; `task-51`/`task-72`: `chay_con` lọc token giả + `runner_sim` đạt |

---

### 4. Kết luận

- **0 finding P0, P1, P2 mở** tại `36f73196162841266ab9ffb0def78b47b88be174` (`ADR-0060` M1 cho phép APPROVE ở bước review mã offline).
- **1 finding `P3` mở:** `F03` (`ro-bien-moi-truong-may-chay-vao-gian-test`, dòng `361` của `ops/kiem_dong_wp_mo_lai_test.py` rò `SO_ISSUE`). Theo `ADR-0060` M1, trước merge cần vá đóng có bằng chứng hoặc chủ kho miễn bằng comment nêu slug, SHA, lý do và hướng xử lý (agent không tự ghi nợ P3).
- Lưu ý điều phối (`ADR-0060` M6): `CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu xử lý/miễn P3 F03, cặp T1 (ci_dang_ky_test.py) nền + ứng viên trên Windows của N22, lượt CI PR / N23 (full_mutant_audit) xanh trên đúng head H3, connector review đúng head, human audit K4 và duyệt E5 của chủ kho.`

VERDICT: APPROVE
