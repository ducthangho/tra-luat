VERDICT: request_changes

# Review mã lượt 1 — `CLAUDE-BASE-URL-DANH-TINH` r1 (Issue #1774)

## 1. Định danh & tiền kiểm

| Trường | Giá trị đo được |
|---|---|
| `packet_id` · `revision` · `generation` | `CLAUDE-BASE-URL-DANH-TINH` · `r1` · `g2` (`lease_id: claude-base-url-danh-tinh-r1-g2-claude`) |
| `reviewed_sha` (ứng viên) | `9b3c461ec297fe6d1f05930a56267a9d3c267187` |
| `tree_sha` | `a53f8ca285ed494e094a3fd0680928da9cb8ade4` |
| `base_sha` (`that/master`) | `1d6cf71f577d93a03d966ab93b2e7e6edc1de80d` |
| `spec_sha256` (`SPEC.md`) | `dc2819243e63806831e20761800c3e6cfb69d90fd64d212305619fee547b100d` (khớp `LEASE.yaml`) |
| `write_set_hash` | `5f7acf4a5c9e6dd38c9983721aa28aaa678e5736a8e29fb6d76c3cb163f53efb` (khớp `LEASE.yaml`) |
| `review_class` (`_tinh_lop_tu_write_set`) | `sensitive` (khớp `SPEC.md` §4 và `LEASE.yaml`) |
| `git diff --numstat` (`that/master..HEAD`) | 3 tệp, `+201 / -1` (`.claude/dev/launcher.py` +14/−1; `.claude/dev/launcher_test.py` +180/−0; `docs/GOI_AGENT_DA_NEN.md` +7/−0); khớp từng byte với `diff.patch`; trong trần ADR-0053 (6 tệp / 450 dòng thêm) |
| Checkout read-only | `cay-kho/` detached tại `9b3c461e…`, đầu lượt `git status --short --ignored` sạch; cuối lượt HEAD/tree/tracked/untracked không đổi (`git status --short` và `git diff --stat` rỗng), phát sinh 1 mục ignored `!! .claude/.packet_state/session-start.ran` (28B, tác dụng phụ của ca hook sẵn có khi chạy trọn `launcher_test.py`, reviewer không chạm hay xoá trong `cay-kho/`); chạy Python với `PYTHONDONTWRITEBYTECODE=1 python3 -B` và Ruff `--no-cache` |
| Reviewer identity | `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`, `independent_from_executor_session: true` (executor: Claude); `model_served: KHONG_DO_DUOC` (chỉ có model client chọn; chưa có bằng chứng máy theo ADR-0065 / SPEC §9) |
| Môi trường đo | Linux, Python `3.13.18`, ruff `0.15.15` |

## 2. Phân loại Windows (`ADR-0060` M3 — xét đúng thứ tự, dừng ở bước đầu tiên khớp)

1. **Bước 1** (PR thuộc làn lưu trữ M8?): **Không** — diff chạm `.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`, `docs/GOI_AGENT_DA_NEN.md`.
2. **Bước 2** (`required` khi diff chạm `.claude/dev/**`, hoặc thêm/sửa dòng chứa `encoding=` trong `*.py`, hoặc đặc tả khai `windows: required`): **KHỚP CẢ BA VẾ** (chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py`; dòng `.claude/dev/launcher_test.py:15854` chứa `encoding="utf-8"`; `SPEC.md:6` và `LEASE.yaml:69` khai `windows: required`).
3. **Chốt M3:** **`windows: required`** (dừng tại bước 2; không xét bước 3 miễn tài liệu). Lượt Windows local trên máy chủ kho **chưa chạy** (`not_run` trên phiên Linux này) và bắt buộc phải chạy đủ cặp nền–ứng viên theo M3(a)–(c) trước khi bỏ draft / merge.

## 3. Bảng lớp (`ADR-0068` Q1)

| `class_slug` | mức | số biểu hiện | trạng thái | `finding_ids` | ghi chú kế thừa (`ADR-0069`) |
|---|---:|---:|---|---|---|
| `ca-khong-do-dau-ra-hop-dong` | `P2` | 1 | `mo` | `R1-01` | Kế thừa 2 lần từ `#1771` (`SPEC.md` §11) ⇒ lượt này là **lần xuất hiện thứ 3** (cần mục sổ `xet_lai_cach_lam` mới neo `lop=ca-khong-do-dau-ra-hop-dong loai=ma luot=1` theo ADR-0069 Q4 mục 2 & Q6) |
| `dot-bien-thieu-hoac-lech-dac-ta` | `P2` | 2 | `mo` | `R1-02`, `R1-03` | Lớp mới, lần xuất hiện thứ 1 |

Tổng kết: **0 P0 · 0 P1 · 3 P2 (2 lớp) · 0 P3 mở** ⇒ `VERDICT: request_changes` (mã sản phẩm `.claude/dev/launcher.py` và tài liệu `docs/GOI_AGENT_DA_NEN.md` **sạch**; cả ba finding nằm trong bộ ca/đột biến `.claude/dev/launcher_test.py`).

## 4. Chi tiết các finding

### `R1-01` (`P2`) — `ca-khong-do-dau-ra-hop-dong`

- **Vị trí:** `.claude/dev/launcher_test.py:15902-15911` (`r1774_thong_bao_dung_chuoi`) và `.claude/dev/launcher_test.py:15819-15855` (`_r1774_chay`).
- **Cơ chế:**
  - Đặc tả §8 tiêu chí **A4** đòi: *"thông báo **của A1** bằng ĐÚNG chuỗi §7.1c, và không chứa chuỗi đánh dấu đặt trong giá trị thử (`https://user:SECRET-1774@api.anthropic.com`)"* (và §7.2b: *"Ca hành vi gọi `main(["run", …])` trong tiến trình"*).
  - Trong ứng viên, `r1774_thong_bao_dung_chuoi` **không** gọi `main(["run", …])` và không đọc `stderr`/`stdout` của A1 — nó chỉ gọi trực tiếp `m._quyet_dinh_agent(["claude"], None, env=...)` và kiểm `e.thong_diep`. Đồng thời `_r1774_chay` (dùng cho A1 `r1774_chan_base_url_sai_dang`) cũng không thu bắt hay kiểm `stderr`/`stdout` của `m.main(argv)` (để 36 dòng `CHAN [2]: …` trôi thẳng ra stderr mà không khẳng định byte nào).
  - Hệ quả: bất kỳ lỗi rò rỉ giá trị `ANTHROPIC_BASE_URL` (chứa `SECRET-1774`) hoặc nuốt/méo thông báo chặn tại tầng CLI (`main()` / `lenh_run()`) đều **vượt qua 100%** các ca `r1774_*`. Đây là tái phát đúng lớp kế thừa `ca-khong-do-dau-ra-hop-dong` (ca chỉ đo thuộc tính ngoại lệ nội bộ thay vì đo đầu ra hợp đồng của đường gọi A1).
- **Phép đo (bằng chứng chạy được trên bản sao tạm ngoài `cay-kho/`):**
  - Đột biến `rev_main_ro_gia_tri_ra_stderr`: đổi `.claude/dev/launcher.py:6459` từ `print(f"CHAN [{e.ma}]: {e.thong_diep}", file=sys.stderr)` sang `print(f"CHAN [{e.ma}]: {e.thong_diep} {os.environ.get('ANTHROPIC_BASE_URL', '')}", file=sys.stderr)` (làm `main run` **rò nguyên `SECRET-1774`** ra stderr).
  - Đột biến `rev_main_nuot_thong_diep`: đổi `.claude/dev/launcher.py:6459` sang `print(f"CHAN [{e.ma}]: blocked", file=sys.stderr)` (mất sạch chuỗi hướng dẫn §7.1c trên đầu ra A1).
  - Lệnh: nạp `.claude/dev/launcher_test.py` bằng `PYTHONDONTWRITEBYTECODE=1 python3 -B`, trỏ `LAUNCHER_DANG_DUNG` vào từng bản sao đột biến trong `/tmp/rev_mut_*`, gọi `cham_mot_ca` cho `r1774_chan_base_url_sai_dang` và `r1774_thong_bao_dung_chuoi`.
  - Kết quả (`rc=0`):
    - `rev_main_ro_gia_tri_ra_stderr` → `r1774_chan_base_url_sai_dang`: `('qua', …)`; `r1774_thong_bao_dung_chuoi`: `('qua', …)` (**SỐNG SÓT cả hai ca**).
    - `rev_main_nuot_thong_diep` → `r1774_chan_base_url_sai_dang`: `('qua', …)`; `r1774_thong_bao_dung_chuoi`: `('qua', …)` (**SỐNG SÓT cả hai ca**).
- **Đề xuất vá theo lớp:**
  1. **Vá ở đâu:** `.claude/dev/launcher_test.py` — trong `_r1774_chay` và `r1774_thong_bao_dung_chuoi` (không cần sửa `launcher.py` vì `main()` ở dòng 6459 hiện đã in đúng `CHAN [2]: {e.thong_diep}` và không rò giá trị). Tại sao ở đây: A4 đặc tả đo đầu ra của đường A1 (`main run`), và bọc `redirect_stdout`/`redirect_stderr` tại `_r1774_chay` đồng thời dập tiếng ồn 36 dòng `CHAN [2]` tràn log test.
  2. **Vá thế nào (đặc tả phản chứng ở tệp test):**
     - Trong `_r1774_chay`, bọc lời gọi `m.main(argv)` bằng `contextlib.redirect_stdout(out)` và `contextlib.redirect_stderr(err)` (với `io.StringIO()`), trả thêm `(out.getvalue(), err.getvalue())` (hoặc truyền ra cho A4/A1).
     - Trong `r1774_thong_bao_dung_chuoi`, gọi qua đường A1 (`_r1774_chay` với `nhanh` `"N"` và `"K"`) cho cả `"https://user:SECRET-1774@api.anthropic.com"` và `"https://api.deepseek.com/anthropic"`, khẳng định:
       - `rc == MA_THAM_SO`
       - `err.strip() == f"CHAN [2]: {_R1774_THONG_BAO}"`
       - `"SECRET-1774" not in (out + err)`
       - (có thể giữ thêm kiểm `e.thong_diep == _R1774_THONG_BAO` ở `_quyet_dinh_agent` nếu muốn đo cả hai tầng).
  3. **Ca test & đột biến khoá nó:** Ngoài 4 đột biến A4 sẵn có (`r1774_tb_bo_go_sua`, `r1774_tb_bo_agent_khong`, `r1774_tb_bo_dang_cho_phep`, `r1774_tb_in_gia_tri`), hai đột biến `rev_main_ro_gia_tri_ra_stderr` và `rev_main_nuot_thong_diep` (nêu ở phần phép đo) đều phải chết `TinHieuChotCa` bởi `r1774_thong_bao_dung_chuoi`.
  4. **Bản vá này có thể đẻ ra gì:** `m.main(argv)` gọi `_cung_hoa_dau_ra()` (`.claude/dev/launcher.py:6438`), hàm này gọi `luong.reconfigure(...)` trên `sys.stdout`/`sys.stderr` trong `try ... except (AttributeError, ValueError, OSError): pass` — `io.StringIO` không có `reconfigure` nên rơi vào `AttributeError` an toàn; tuy nhiên cần giữ nguyên `rc`, không để `redirect_stderr` che lỗi bất ngờ khác khi debug (in kèm `out`/`err` trong chuỗi lỗi của `bang(...)`).

---

### `R1-02` (`P2`) — `dot-bien-thieu-hoac-lech-dac-ta`

- **Vị trí:** `.claude/dev/launcher_test.py:16963-16993` (bảng `DOT_BIEN`, cụm `#1774` ứng với A3 `r1774_shim_va_vo_shell`).
- **Cơ chế:**
  - Đặc tả §8 tiêu chí **A3** cột *"đỏ khi"* yêu cầu HAI đột biến: `bỏ chốt khỏi nhánh suy tên; điều kiện ten == "claude"`.
  - Trong `DOT_BIEN`, chỉ có `r1774_ten_thay_suy_ra` (`if ten == "claude" and "ANTHROPIC_BASE_URL" in env`) nhắm `r1774_shim_va_vo_shell`, và **thiếu hoàn toàn** đột biến *"bỏ chốt khỏi nhánh suy tên"* (bỏ chốt khi `agent is None`, chỉ giữ khi khai tường minh `--agent claude`).
  - Vì `_ten_lenh_chuan("CLAUDE.EXE")` (và `.cmd`, `.bat`, `.ps1`) đều trả `"claude"`, đột biến `r1774_ten_thay_suy_ra` vẫn chặn đủ cả 4 shim Windows và chỉ làm `r1774_shim_va_vo_shell` chết tại `['bash', '-c', 'x'] agent=claude`. Kết quả: cả 4 mục shim Windows (`CLAUDE.EXE`, `claude.cmd`, `claude.bat`, `claude.ps1`) trong A3 có **0 răng đột biến** — xoá sạch cả 4 mục ấy khỏi `r1774_shim_va_vo_shell` mà toàn bộ 17 đột biến `r1774_*` vẫn đạt 17/17.
- **Phép đo (bằng chứng chạy được trên bản sao tạm ngoài `cay-kho/`):**
  - Chi tiết chết thật của `r1774_ten_thay_suy_ra` trên ứng viên gốc:
    `r1774_ten_thay_suy_ra [r1774_shim_va_vo_shell]: TinHieuChotCa: ['bash', '-c', 'x'] agent=claude: phai bi chan ma 2, duoc QUA` (không chạm nhánh shim).
  - Phản chứng làm yếu A3 (bản sao tạm `launcher_test_weak.py`, xoá toàn bộ 4 mục `CLAUDE.EXE`/`claude.cmd`/`claude.bat`/`claude.ps1` khỏi `r1774_shim_va_vo_shell`, chạy `chay_dot_bien()` trên cả 17 đột biến `r1774_*`):
    `hong=0, khong_do=0` — **17/17 đột biến vẫn báo OK**.
  - Phản chứng đột biến bổ sung `rev_bo_chot_nhanh_suy_ten` (`if suy_ra == "claude" and "ANTHROPIC_BASE_URL" in env` → `if suy_ra == "claude" and agent is not None and "ANTHROPIC_BASE_URL" in env`):
    - `r1774_chan_base_url_sai_dang`: `('giet', 'r1774_chan_base_url_sai_dang')`
    - `r1774_shim_va_vo_shell`: `('giet', 'r1774_shim_va_vo_shell')` (chết ngay tại `['CLAUDE.EXE'] agent=None`).
- **Đề xuất vá theo lớp:**
  1. **Vá ở đâu:** `.claude/dev/launcher_test.py` trong `DOT_BIEN` (ngay sau `r1774_ten_thay_suy_ra`).
  2. **Vá thế nào (đặc tả đột biến):** Thêm mục đột biến cho vế *"bỏ chốt khỏi nhánh suy tên"* của A3 (và có thể thêm đột biến tắt `HAU_TO_SHIM` nếu muốn khoá riêng đuôi shim):
     ```python
     ("r1774_bo_chot_nhanh_suy_ten",
      ('    if suy_ra == "claude" and "ANTHROPIC_BASE_URL" in env',
       '    if suy_ra == "claude" and agent is not None and "ANTHROPIC_BASE_URL" in env'),
      ["r1774_chan_base_url_sai_dang", "r1774_shim_va_vo_shell"]),
     ```
  3. **Ca test & đột biến khoá nó:** Chạy `chay_dot_bien()` với cụm `r1774_` và `t117_moi_mau_dot_bien_phai_khop_DUNG_MOT_cho` (`rc=0`); xác minh đột biến mới cho hạng `giet` (`TinHieuChotCa`) trên cả `r1774_chan_base_url_sai_dang` (nhánh N) và `r1774_shim_va_vo_shell` (tại `CLAUDE.EXE`, không phải `bash`).
  4. **Bản vá này có thể đẻ ra gì:** Tăng thêm 1 mục trong `DOT_BIEN` (tốn thêm <1s khi chạy `--dot-bien`); kiểm `t117` để bảo đảm mẫu neo vẫn khớp đúng 1 chỗ trong `launcher.py`.

---

### `R1-03` (`P2`) — `dot-bien-thieu-hoac-lech-dac-ta`

- **Vị trí:** `.claude/dev/launcher_test.py:16991-16992` (`DOT_BIEN` mục `r1774_chi_chot_khi_truyen_env`) và `.claude/dev/launcher_test.py:15931-15948` (`r1774_chot_o_moi_noi_goi`).
- **Cơ chế:**
  - Đặc tả §8 tiêu chí **A6** cột *"đỏ khi"* yêu cầu: `chốt đặt ở lenh_run thay vì trong _quyet_dinh_agent`. Lý do tồn tại của A6 là chứng minh chốt nằm ở `_quyet_dinh_agent` chứ không chỉ ở `lenh_run` — nghĩa là khi dời chốt sang `lenh_run`, A1 (`main run`) vẫn xanh còn A6 phải đỏ.
  - Thay vì làm đúng đột biến ấy (dù `chay_dot_bien()` ở dòng 19726–19735 đã hỗ trợ danh sách nhiều cặp `(cũ, mới)` cho một đột biến!), `DOT_BIEN` lại viết `r1774_chi_chot_khi_truyen_env` (`env = os.environ if env is None else env` → `env = {} if env is None else env`). Đột biến này phá luôn cả `lenh_run` (giết cả A1 `r1774_chan_base_url_sai_dang`), tức chỉ đo việc quên mặc định `os.environ`, **không** đo vế *"chốt đặt ở `lenh_run` thay vì trong `_quyet_dinh_agent`"*.
  - Đồng thời, trong `r1774_chot_o_moi_noi_goi`, vòng `for` dừng ngay tại lần lặp đầu (`dinh_danh`) khi đột biến tắt chốt trong `_quyet_dinh_agent`, nên **không đột biến nào trong 17 mục `r1774_*` từng chạy tới vế `chay_cac_probe` hay dòng khẳng định `bang(goi == [], ...)` (`0 lần gọi _probe_spawn`)**. Xoá cả vế `probe` lẫn `bang(goi == [], ...)` khỏi `r1774_chot_o_moi_noi_goi` mà 17/17 đột biến vẫn báo OK.
- **Phép đo (bằng chứng chạy được trên bản sao tạm ngoài `cay-kho/`):**
  - Chạy đột biến hiện hành `r1774_chi_chot_khi_truyen_env` lên cả A1 lẫn A6 (`rev_exec_a6_vs_a1`):
    - `r1774_chan_base_url_sai_dang`: `('giet', …)` (A1 cũng chết — không tách biệt được A6 với A1).
    - `r1774_chot_o_moi_noi_goi`: `('giet', …)` (chết ở `dinh_danh: phai bi chan ma 2, duoc QUA`, chưa chạy tới `probe`).
  - Chạy đột biến đúng đặc tả §8 A6 (`rev_chot_dat_o_lenh_run`, 2 cặp thay: bỏ chốt khỏi `_quyet_dinh_agent`, đặt vào `lenh_run` ngay sau dòng `qd = _quyet_dinh_agent(a.lenh, agent)`):
    - `r1774_chan_base_url_sai_dang`: `('qua', …)` (**A1 vẫn XANH**).
    - `r1774_chot_o_moi_noi_goi`: `('giet', …)` (**chỉ A6 ĐỎ** — đúng mục đích của A6).
  - Phản chứng làm yếu A6 (bản sao tạm `launcher_test_weak.py`, xoá hoàn toàn `("probe", ...)` và thay `bang(goi == [], ...)` bằng `pass`, chạy cả 17 đột biến `r1774_*`):
    `hong=0, khong_do=0` — **17/17 đột biến vẫn báo OK**.
  - Chạy thêm hai đột biến nhắm riêng vế `chay_cac_probe` của A6:
    - `rev_probe_spawn_truoc_qd` (đảo `_probe_spawn` lên trước `qd = _quyet_dinh_agent(lenh)` trong `chay_cac_probe`): `r1774_chot_o_moi_noi_goi` → `('giet', …)`.
    - `rev_probe_bo_chot_rieng` (truyền `env={}` vào `_quyet_dinh_agent` trong `chay_cac_probe` trong khi `_dinh_danh_van_chuyen` vẫn chặn): `r1774_chot_o_moi_noi_goi` → `('giet', …)`.
- **Đề xuất vá theo lớp:**
  1. **Vá ở đâu:** `.claude/dev/launcher_test.py` trong `DOT_BIEN` (thay hoặc bổ sung cho `r1774_chi_chot_khi_truyen_env`).
  2. **Vá thế nào (đặc tả đột biến):**
     - Dùng khả năng đa cặp của `DOT_BIEN` để thay bằng (hoặc bổ sung) đột biến đúng nguyên văn §8 A6 (*"chốt đặt ở `lenh_run` thay vì trong `_quyet_dinh_agent`"*):
       ```python
       ("r1774_chot_dat_o_lenh_run",
        [('    if suy_ra == "claude" and "ANTHROPIC_BASE_URL" in env and not _DANG_BASE_URL_ANTHROPIC.fullmatch(\n'
          '            env["ANTHROPIC_BASE_URL"]):\n'
          '        raise Chan(MA_THAM_SO, _CHAN_BASE_URL)\n',
          ''),
         ('    qd = _quyet_dinh_agent(a.lenh, agent)   # vỏ shell không khai ⇒ chặn TRƯỚC mọi chốt\n',
          '    qd = _quyet_dinh_agent(a.lenh, agent)   # vỏ shell không khai ⇒ chặn TRƯỚC mọi chốt\n'
          '    if qd["agent_suy_ra"] == "claude" and "ANTHROPIC_BASE_URL" in os.environ and not _DANG_BASE_URL_ANTHROPIC.fullmatch(os.environ["ANTHROPIC_BASE_URL"]):\n'
          '        raise Chan(MA_THAM_SO, _CHAN_BASE_URL)\n')],
        ["r1774_chot_o_moi_noi_goi"]),
       ```
     - Bổ sung một đột biến riêng khoá vế `chay_cac_probe` + `0 lần gọi _probe_spawn` (ví dụ đảo thứ tự `_probe_spawn` lên trước `qd = _quyet_dinh_agent(lenh) if qd is None else qd` trong `chay_cac_probe`), và nếu muốn đo cả hai vế trong một lần chết thì gom lỗi cả `dinh_danh` lẫn `probe` trước khi gọi `bang(...)`.
  3. **Ca test & đột biến khoá nó:** Chạy `r1774_chot_o_moi_noi_goi`, `t117_moi_mau_dot_bien_phai_khop_DUNG_MOT_cho`, và `chay_dot_bien()` cho nhóm `r1774_`; xác minh `r1774_chot_dat_o_lenh_run` giữ `r1774_chan_base_url_sai_dang` xanh và giết `r1774_chot_o_moi_noi_goi` với `TinHieuChotCa`, đồng thời đột biến đảo `_probe_spawn` giết `r1774_chot_o_moi_noi_goi` nhờ `goi == []`.
  4. **Bản vá này có thể đẻ ra gì:** Đột biến hai cặp phụ thuộc cả hai neo đều khớp đúng 1 lần trong `launcher.py` (được `t117` canh ngay); nếu sau này `lenh_run` sửa chú thích dòng `qd = _quyet_dinh_agent(...)`, neo thứ hai phải cập nhật theo (có thể neo không kèm chú thích nếu vẫn duy nhất — kiểm bằng `t117`).

## 5. Đối chiếu từng mục §7 và từng tiêu chí A1…A8

| Mục / Tiêu chí | Đối chiếu với ứng viên `9b3c461e` | Trạng thái |
|---|---|---|
| §7.1 (chữ ký `_quyet_dinh_agent`, mặc định `os.environ`) | `def _quyet_dinh_agent(lenh, agent=None, env=None)`; `env = os.environ if env is None else env` (xử lý đúng `env={}`) | Đạt |
| §7.1a (chốt chỉ áp khi `suy_ra == "claude"`) | Đúng mọi nhánh: `--agent claude` (cả vỏ shell), suy tên `claude` (cả `.exe/.cmd/.bat/.ps1`, hoa thường); không áp cho `codex`/`khong` (kể cả `claude` + `--agent khong`, `agy`, `llm`); mọi đường ra `provider == "anthropic_claude"` đều có `suy_ra == "claude"` | Đạt |
| §7.1b (regex nguyên văn + `re.IGNORECASE \| re.ASCII`, không `strip`, không URL parser) | `_DANG_BASE_URL_ANTHROPIC = re.compile(r"https://api\.anthropic\.com(?::443)?/?", re.IGNORECASE \| re.ASCII)`, `.fullmatch(env["ANTHROPIC_BASE_URL"])`; quét trọn 1.114.112 mã điểm Unicode (0 mã ngoài ASCII khớp) + surrogateescape (trả `None`, fail-closed) | Đạt |
| §7.1c (chuỗi chặn ASCII nguyên văn, không in giá trị) | `_CHAN_BASE_URL` dài 248 ký tự ASCII, khớp từng byte với §7.1c; không nội suy giá trị biến | Đạt |
| §7.1d (vị trí chốt & thứ tự chạy) | Nằm trong `_quyet_dinh_agent`: `lenh_run` gọi ở dòng 2754 (trước `chay_cac_chot`, `_kiem_checkpoint`, `_dinh_danh_van_chuyen`, `chuan_bi_xac_thuc`, `chay_cac_probe`, `_cap_id`, `_phong`; `--bo-qua-probe` không ảnh hưởng); `_dinh_danh_van_chuyen` gọi ở dòng 352; `chay_cac_probe` gọi ở dòng 1672 khi `qd is None` | Đạt |
| §7.2a (`os.environ.pop("ANTHROPIC_BASE_URL", None)`) | Đặt tại `.claude/dev/launcher_test.py:51` ngay cạnh `CODEX_AUTH_JSON` | Đạt |
| §7.2b (ca `r1774_*`, `@ca`, `DOT_BIEN`) | 6 ca đăng ký `@ca` (`t116` đạt), 17 đột biến `r1774_` (`t117` đạt), nhưng còn 3 finding P2 (`R1-01`, `R1-02`, `R1-03`) | **Chưa đạt** (`R1-01`, `R1-02`, `R1-03`) |
| §7.3 (`docs/GOI_AGENT_DA_NEN.md`) | Đúng 1 đoạn trong `### \`--agent\`` (dòng 493–498, cách bằng dòng trống trên/dưới), gộp khoảng trắng khớp từng byte nguyên văn §7.3 (116 từ); toàn tệp 0 chỗ nhắc `deepseek` (không phân biệt hoa thường); không câu cũ nào mâu thuẫn | Đạt |
| A1 (`r1774_chan_base_url_sai_dang`) | Đủ 17 giá trị (khớp từng byte), đủ 2 nhánh N/K + `--bo-qua-probe`, đo `rc=2`, `spawn=0`, `phong=0`, `con=False`, `thu_muc=False`; 8/8 đột biến §8 A1 có mặt và giết đúng ca (`TinHieuChotCa`). Ghi chú phụ: `r1774_dung_urlsplit` làm đúng chữ `urlsplit(...).hostname` của §8 A1 nên chết sớm tại `http://api.anthropic.com` (trùng giá trị với `r1774_cho_http`); đo bổ sung với hai biến thể `urlsplit` chặt hơn (kiểm `scheme`+`port`+`path`, và cả `username/password is None`) xác nhận A1 vẫn giết (`https://user:pass@api.anthropic.com` và `https://api.anthropic.com\t`) | Đạt |
| A2 (`r1774_cho_qua_dang_dung`) | Đủ 5 giá trị × 2 nhánh N/K, kiểm `rc=0`, con chạy, `run.json` ghi `("anthropic_claude", "claude_code", "machine/local")`; 2/2 đột biến §8 A2 giết đúng ca; 3 đột biến bổ sung (chặn khoá vắng, bỏ `:443`, bỏ `/` cuối) đều bị giết | Đạt |
| A3 (`r1774_shim_va_vo_shell`) | Ca đủ 4 shim Windows + 3 vỏ shell, nhưng `DOT_BIEN` **thiếu đột biến "bỏ chốt khỏi nhánh suy tên"** | **Chưa đạt (`R1-02`)** |
| A4 (`r1774_thong_bao_dung_chuoi`) | Ca chỉ gọi `_quyet_dinh_agent` trực tiếp, **không đo thông báo đầu ra của A1 (`main run`)** | **Chưa đạt (`R1-01`)** |
| A5 (`r1774_khong_va_codex_khong_bi_chot`) | Đủ nhánh `--agent khong` qua `main run` (`local_process`, con chạy) và `_quyet_dinh_agent` cho `codex`/`--agent codex`/`agy`/`llm`; 2/2 đột biến §8 A5 + đột biến bổ sung chặn `agy` đều bị giết | Đạt |
| A6 (`r1774_chot_o_moi_noi_goi`) | Ca đủ `_dinh_danh_van_chuyen` và `chay_cac_probe` (`goi == []`), nhưng đột biến trong `DOT_BIEN` **không đặt chốt sang `lenh_run`** mà đổi `env={}` và không đột biến nào chạm tới vế `chay_cac_probe`/`_probe_spawn` | **Chưa đạt (`R1-03`)** |
| A7 (cách ly biến môi trường ngoài) | Cả hai vế đều đạt: (1) chạy trọn `launcher_test.py` với `ANTHROPIC_BASE_URL` vắng và với `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` cùng ra `475/475 ca DA CHAY QUA (tong 477, bo qua 2, hong 0)`, `rc=0`; (2) gỡ dòng `pop` trên bản sao tạm ⇒ `r1335_ma_tran_agent_khai_bao` và `r1499_phan_loai_agy_theo_argv0` đều đỏ (`rc=1`, `0/1 qua, 1 hong`) dưới `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` | Đạt |
| A8 (`docs/GOI_AGENT_DA_NEN.md` & `a8_kiem_tai_lieu.py`) | Nội dung `docs/GOI_AGENT_DA_NEN.md` đạt nguyên văn §7.3 và `a8_kiem_tai_lieu.py` trả `rc=0` (đủ 4 đột biến đúng màu). Phản biện `a8_kiem_tai_lieu.py` (script ngoài kho, không thuộc diff): (1) `doan_chuan` đọc mọi dòng `   > ` tới cuối tệp thay vì dừng hết §7.3 (chỉ đúng nhờ §8–§12 không có `   > `); (2) `kiem` không loại khối mã rào ` ``` ` khi tách đoạn (đo: đặt đoạn khớp vào trong rào mã trong `### \`--agent\`` vẫn trả `True`); (3) kiểm `--agent deepseek` so chuỗi thô phân biệt hoa thường và đúng 1 dấu cách (đo: `--agent  deepseek`, `--agent\ndeepseek`, `--agent DEEPSEEK` đều trả `True`); (4) `dot_bien` chỉ chạy `doi_mot_tu`, chưa chạy thêm `them_mot_tu`/`bo_mot_tu` (đo bổ sung: `kiem` đều trả `False`) | Tài liệu Đạt (ghi nhận 4 giới hạn của script đo ngoài giàn) |

## 6. Đã kiểm và sạch

- **Mã sản phẩm `.claude/dev/launcher.py` (toàn bộ 14 dòng thêm / 1 dòng sửa + các hàm gọi `lenh_run`, `chay_cac_probe`, `_dinh_danh_van_chuyen`, `_phong`):**
  - Mọi đường tạo `provider == "anthropic_claude"` trong `launcher.py` đều đi qua `_quyet_dinh_agent` và đòi `suy_ra == "claude"` (`_PROVIDER_AGENT.values()` bị loại khỏi nhánh fallback `theo_lenh[ten]` khi `suy_ra == "khong"`).
  - Trong `lenh_run`, với lượt `claude` (`_la_codex(qd)` là `False`), không có chỗ nào sửa `os.environ["ANTHROPIC_BASE_URL"]` hay truyền `env` khác cho `_phong`; tiến trình con thừa kế đúng `os.environ` đã được kiểm.
  - Biểu thức `_DANG_BASE_URL_ANTHROPIC.fullmatch(...)` đã được quét vét cạn trên toàn bộ `U+0080..U+10FFFF` (0 mã điểm ngoài ASCII khớp tại bất kỳ vị trí nào), kiểm `surrogateescape` (`\udc80` → `None`, fail-closed), và kiểm 14 chuỗi biên bổ sung (`//`, `:443//`, `:0443`, `:`, `?a=1`, `#frag`, khoảng trắng đầu/cuối, `\r`, `\x00`, dấu chấm cuối, gạch dưới) — tất cả đều đúng.
  - Chuỗi `_CHAN_BASE_URL` khớp từng byte §7.1c và không rò giá trị `ANTHROPIC_BASE_URL`; `lenh_run` chặn trước `_cap_id` và trước khối `except Chan` ghi sổ probe nên không tạo thư mục lượt hay `run.json`.
  - Chốt không chặn nhầm lượt `claude` hợp lệ (khoá vắng, hoa thường `api.anthropic.com`, `:443`, một `/` cuối), lượt `claude` khai `--agent khong` (`local_process`), hay các agent `codex`, `agy`, `llm`.
  - `env = os.environ if env is None else env` xử lý đúng `env={}` (lưu ý phụ: không có đột biến nào trong bộ 17 mục chết nếu đổi thành `env or os.environ`, vì `launcher_test.py` đã gỡ biến ở đầu tệp — mã sản phẩm viết đúng).
- **Chạy đo cụ thể đã hoàn tất (xanh):**
  - `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` → `rc=0` (`sạch — đã quét 12 tệp, 0 chỗ chép doctrine`).
  - `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/dev/ci_dang_ky_test.py` → `rc=0` (`ĐĂNG KÝ: 37/37`, `TRẠNG THÁI: chan=37 cach_ly=0`, `LAUNCHER WINDOWS: 4/4 hợp đồng`, `RUFF CI: 3/3 hợp đồng`, `PHẢN CHỨNG: 2277/2277 đỏ đúng`, `TỔNG: ĐẠT`).
  - `python3 -m ruff check --no-cache --select F .claude/dev/launcher.py .claude/dev/launcher_test.py` so nền `that/master`: `launcher.py` 0 lỗi (nền 0), `launcher_test.py` 5 F841 cũ (nền 5 F841 y hệt) ⇒ **ruff F delta = 0**.
  - `env -u ANTHROPIC_BASE_URL PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/dev/launcher_test.py` → `rc=0`, `passed=475`, `failed=0`, `skipped=2` (2 ca chỉ chạy Windows), `not_run=0` (`475/475 ca DA CHAY QUA (tong 477, bo qua 2, hong 0)`).
  - `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/dev/launcher_test.py` → `rc=0`, `passed=475`, `failed=0`, `skipped=2` (2 ca chỉ chạy Windows), `not_run=0` (`475/475 ca DA CHAY QUA (tong 477, bo qua 2, hong 0)` — xác nhận lời khai executor và vế 1 của A7).
  - `--lap-ca <ten> --lan 1` cho đủ 6 ca `r1774_*` + `t116_moi_ham_ca_phai_duoc_DANG_KY_bang_decorator` + `t117_moi_mau_dot_bien_phai_khop_DUNG_MOT_cho`: **8/8 đạt (`1/1 qua, 0 bo qua, 0 hong`, `rc=0`)**.
  - `chay_dot_bien()` thu hẹp về 17 đột biến `r1774_` (`DOT_BIEN_HOOK = []`, `DOT_BIEN_HARNESS = []`): **17/17 OK (`hong=0, khong_do=0`)**, mọi đột biến giết bằng `TinHieuChotCa` (hạng `giet`).
  - `a8_kiem_tai_lieu.py SPEC.md cay-kho/docs/GOI_AGENT_DA_NEN.md`: **`rc=0`**, vế chính ĐẠT và 4/4 đột biến đúng màu.
  - Đột biến tự thêm kiểm tra răng thực tế của A1/A2/A5/A6 đều bị giết: `rev_strip_gia_tri`, `rev_bo_qua_probe_lath_chot`, `rev_chot_sau_probe_lenh_run`, `rev_a2_chan_khoa_vang`, `rev_a2_tu_choi_443`, `rev_a2_tu_choi_slash`, `rev_a5_chot_ca_agy`, `rev_probe_spawn_truoc_qd`, `rev_probe_bo_chot_rieng`, `urlsplit_scheme_host_port_path`, `urlsplit_also_no_userinfo`.
- **Tài liệu `docs/GOI_AGENT_DA_NEN.md`:** khớp từng byte §7.3, không có `--agent deepseek`, không mâu thuẫn đoạn cũ (dòng 345 nói về tuyến `sub` của `tl llm-khai-niem`, không phải `launcher.py`).

## 7. Không đo được & giới hạn

- **Windows local (`windows: required`, ADR-0060 M3):** `not_run` trên phiên Linux hiện hành (bao gồm 2 ca chỉ chạy Windows của `launcher_test.py` và hành vi thực tế của `os.environ` / shim `.exe/.cmd/.bat/.ps1` trên Windows thật).
- **Trọn bảng `launcher_test.py --dot-bien` (831+ đột biến):** `not_run` trong lượt review này (đã chạy trọn 17/17 đột biến `r1774_` cùng 18 đột biến tự dựng theo đúng phạm vi prompt); lời khai 831/831 của executor trên ứng viên trước rebase (`b3c1367`) không được coi là bằng chứng cho SHA `9b3c461e`.
- **CI GitHub Actions (`gate`, `gate-ops`, `gate-cong-cu-gop`, `kiem-lease-pr`, `ci-dot-bien-du.yml`) và `ci_dang_ky_test.py --chay`:** `not_run` (review offline cục bộ trước push; đã chạy `ci_dang_ky_test.py` không `--chay` cho `2277/2277` đỏ đúng, `rc=0`).
- **Giới hạn kiến trúc ngoài phạm vi đặc tả (§6, §12):** `launcher.py` không đọc chuỗi đối số bên trong vỏ shell (ví dụ nếu người gọi chủ ý truyền `--agent claude -- env` hoặc vỏ shell tự gán `ANTHROPIC_BASE_URL` bên trong lệnh con khi biến môi trường của launcher đang vắng), không đọc tệp settings của Claude Code hay các biến định tuyến khác (`CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX`, …). Tài liệu §7.3 đã khai tường minh giới hạn này.
- **Model phục vụ của reviewer:** `KHONG_DO_DUOC` (chỉ có model client chọn; theo `SPEC.md` §9, biên nhận review mã cần đi đường `khai_co_audit` có chủ kho audit hoặc `human_audited` [E2]).

## 8. Phụ lục — Bản ghi `verdict_lop.v1` (`ADR-0069` Q5)

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "CLAUDE-BASE-URL-DANH-TINH",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "9b3c461ec297fe6d1f05930a56267a9d3c267187",
  "luc": "2026-12-19T06:32:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "R1-01",
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "muc": "P2"
    },
    {
      "id": "R1-02",
      "class_slug": "dot-bien-thieu-hoac-lech-dac-ta",
      "muc": "P2"
    },
    {
      "id": "R1-03",
      "class_slug": "dot-bien-thieu-hoac-lech-dac-ta",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "finding_ids": [
        "R1-01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "dot-bien-thieu-hoac-lech-dac-ta",
      "finding_ids": [
        "R1-02",
        "R1-03"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```
