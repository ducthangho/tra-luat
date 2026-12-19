VERDICT: approve

# Review mã lượt 2 — `CLAUDE-BASE-URL-DANH-TINH` r1 (Issue #1774)

## 1. Định danh & tiền kiểm

| Trường | Giá trị đo được |
|---|---|
| `packet_id` · `revision` · `generation` | `CLAUDE-BASE-URL-DANH-TINH` · `r1` · `g2` (`lease_id: claude-base-url-danh-tinh-r1-g2-claude`) |
| `reviewed_sha` (ứng viên lượt 2) | `4f550a8e6e729d9aa4e272d83154ab366d9757ad` |
| `tree_sha` | `87413e431201024ae257c094fea87b272aac2f81` |
| `base_sha` (`that/master`) | `1d6cf71f577d93a03d966ab93b2e7e6edc1de80d` |
| Ứng viên lượt 1 (`9b3c461`) | `9b3c461ec297fe6d1f05930a56267a9d3c267187` |
| `spec_sha256` (`SPEC.md`) | `dc2819243e63806831e20761800c3e6cfb69d90fd64d212305619fee547b100d` (khớp `LEASE.yaml`) |
| `write_set_hash` | `5f7acf4a5c9e6dd38c9983721aa28aaa678e5736a8e29fb6d76c3cb163f53efb` (khớp `LEASE.yaml`) |
| `review_class` (`_tinh_lop_tu_write_set`) | `sensitive` (khớp `SPEC.md` §4 và `LEASE.yaml`) |
| `git diff --numstat` (`that/master..HEAD`) | 3 tệp, `+227 / -1` (`.claude/dev/launcher.py` +14/−1; `.claude/dev/launcher_test.py` +206/−0; `docs/GOI_AGENT_DA_NEN.md` +7/−0); khớp từng byte với `diff.patch`; trong trần ADR-0053 (6 tệp / 450 dòng thêm) |
| `git diff --numstat` (`9b3c461..HEAD`) | 1 tệp, `+43 / -17` (chỉ `.claude/dev/launcher_test.py`) |
| Checkout read-only (đầu & cuối lượt) | `cay-kho/` detached tại `4f550a8e…`, `core.abbrev=7`; đầu lượt `git status --short --ignored` sạch; cuối lượt `HEAD` (`4f550a8e…`), `HEAD^{tree}` (`87413e43…`), `git status --short` và `git diff --stat` không đổi; phát sinh 1 mục ignored `!! .claude/.packet_state/session-start.ran` (28B, tác dụng phụ của ca hook sẵn có khi chạy trọn `launcher_test.py`, reviewer không ghi hay xoá trong `cay-kho/`); chạy Python với `PYTHONDONTWRITEBYTECODE=1 python3 -B` và Ruff `--no-cache` |
| Reviewer identity | `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`, `independent_from_executor_session: true` (executor: Claude); `model_served: KHONG_DO_DUOC` (chỉ có model client chọn; chưa có bằng chứng máy theo ADR-0065 / SPEC §9) |
| Môi trường đo | Linux, Python `3.13.18`, ruff `0.15.15` |

## 2. Phân loại Windows (`ADR-0060` M3 — xét đúng thứ tự, dừng ở bước đầu tiên khớp)

1. **Bước 1** (PR thuộc làn lưu trữ M8?): **Không** — diff chạm `.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`, `docs/GOI_AGENT_DA_NEN.md`.
2. **Bước 2** (`required` khi diff chạm `.claude/dev/**`, hoặc thêm/sửa dòng chứa `encoding=` trong `*.py`, hoặc đặc tả khai `windows: required`): **KHỚP CẢ BA VẾ** (chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py`; `.claude/dev/launcher_test.py:15856` chứa `encoding="utf-8"`; `SPEC.md:6` và `LEASE.yaml:69` khai `windows: required`).
3. **Chốt M3:** **`windows: required`** (dừng tại bước 2; không xét bước 3 miễn tài liệu). Lượt Windows local trên máy chủ kho **chưa chạy** (`not_run` trên phiên Linux này) và bắt buộc phải chạy đủ cặp nền–ứng viên theo M3(a)–(c) trước khi bỏ draft / merge.

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (nguồn: `VERDICT_MA_1.md` / `ma-1.json`, SHA `9b3c461ec297fe6d1f05930a56267a9d3c267187`)

| Finding lượt 1 | `class_slug` | Nhãn đối chiếu | Bằng chứng tự đo trên `4f550a8e` |
|---|---|---|---|
| `R1-01` (`P2`) | `ca-khong-do-dau-ra-hop-dong` | **`ĐÃ VÁ THẬT`** | `_r1774_chay` (`.claude/dev/launcher_test.py:15852-15857`) bọc `m.main(argv)` bằng `contextlib.redirect_stdout`/`redirect_stderr` và trả thêm `(stdout, stderr)` thật; `r1774_thong_bao_dung_chuoi` (`:15904-15914`) chạy qua đường A1 (`_r1774_chay`) cho cả nhánh `N` và `K` với cả hai giá trị (`https://user:SECRET-1774@api.anthropic.com` và `https://api.deepseek.com/anthropic`), khẳng định `rc == 2`, dòng `CHAN [2]: {_R1774_THONG_BAO}` trong `stderr` và `"SECRET-1774" not in stdout + stderr`. Đột biến mới `r1774_main_ro_gia_tri` và `r1774_main_nuot_thong_diep` đều bị `r1774_thong_bao_dung_chuoi` giết bằng `TinHieuChotCa` (hạng `giet`); phản chứng làm yếu về bản lượt 1 trên bản sao tạm ngoài `cay-kho/` làm cả hai đột biến sống sót (`hong=2`); các đột biến bổ sung của reviewer (`rev_main_ro_ra_stdout`, `rev_main_ro_dong_thu_hai`, `rev_tb_chi_ro_nhanh_K`, `rev_tb_chi_ro_nhanh_N`) đều chết `TinHieuChotCa`. |
| `R1-02` (`P2`) | `dot-bien-thieu-hoac-lech-dac-ta` | **`ĐÃ VÁ THẬT`** | `DOT_BIEN` bổ sung `r1774_bo_chot_nhanh_suy_ten` (`:17006-17008`: đổi điều kiện thành `suy_ra == "claude" and agent is not None and "ANTHROPIC_BASE_URL" in env`) nhắm `["r1774_chan_base_url_sai_dang", "r1774_shim_va_vo_shell"]`. Đo trực tiếp: giết `r1774_chan_base_url_sai_dang` (nhánh `N`, `rc=0`) và giết `r1774_shim_va_vo_shell` ngay tại `['CLAUDE.EXE'] agent=None: phai bi chan ma 2, duoc QUA` (`TinHieuChotCa`). Phản chứng làm yếu (bản sao tạm ngoài `cay-kho/` xoá đủ 4 mục shim `CLAUDE.EXE`/`claude.cmd`/`claude.bat`/`claude.ps1` khỏi `r1774_shim_va_vo_shell`): `r1774_bo_chot_nhanh_suy_ten` lập tức báo `SAI giet 1/2` (`hong=1`). Đột biến riêng gỡ từng đuôi `.exe`/`.cmd`/`.bat`/`.ps1` khỏi `HAU_TO_SHIM` đều bị `r1774_shim_va_vo_shell` giết đúng từng shim. |
| `R1-03` (`P2`) | `dot-bien-thieu-hoac-lech-dac-ta` | **`ĐÃ VÁ THẬT`** | `r1774_chot_o_moi_noi_goi` (`:15934-15952`) gom đủ cả hai vế `kq["dinh_danh"]` và `kq["probe"]` trước khi khẳng định `kq == {"dinh_danh": MA_THAM_SO, "probe": MA_THAM_SO} and goi == []`. `DOT_BIEN` bổ sung đúng đột biến đa cặp §8 A6 `r1774_chot_dat_o_lenh_run` (`:17009-17016`, dời chốt từ `_quyet_dinh_agent` sang `lenh_run`) và `r1774_probe_spawn_truoc_qd` (`:17017-17019`, gọi `_probe_spawn` trước `_quyet_dinh_agent` trong `chay_cac_probe`). Đo đối chứng: trên `r1774_chot_dat_o_lenh_run`, A1 (`r1774_chan_base_url_sai_dang`) **vẫn QUA**, còn A6 (`r1774_chot_o_moi_noi_goi`) chết `TinHieuChotCa` (`{'dinh_danh': 'QUA', 'probe': 15}, goi=1`); trên `r1774_probe_spawn_truoc_qd`, A6 chết `TinHieuChotCa` (`{'dinh_danh': 2, 'probe': 2}, goi=1`). Phản chứng làm yếu A6 trên bản sao tạm (xoá vế `probe` hoặc xoá `and goi == []`): `r1774_probe_spawn_truoc_qd` báo `SAI giet 0/1` (`hong=1`). Đột biến bổ sung `rev_dinh_danh_bo_chot` và `rev_probe_bo_chot` đều bị A6 giết bằng `TinHieuChotCa`. |

## 4. Bảng lớp (`ADR-0068` Q1)

| `class_slug` | mức | số biểu hiện | trạng thái | `finding_ids` | ghi chú |
|---|---:|---:|---|---|---|
| `ca-khong-do-dau-ra-hop-dong` | — | 0 | `dong` | `[]` | Đóng ở lượt 2 (`R1-01`: `ĐÃ VÁ THẬT`) |
| `dot-bien-thieu-hoac-lech-dac-ta` | — | 0 | `dong` | `[]` | Đóng ở lượt 2 (`R1-02`, `R1-03`: `ĐÃ VÁ THẬT`) |

Tổng kết: **0 P0 · 0 P1 · 0 P2 · 0 P3 mở** ⇒ `VERDICT: approve` (điều kiện dừng của vòng review mã trên exact SHA `4f550a8e6e729d9aa4e272d83154ab366d9757ad`; không phải merge authorization — vẫn cần Windows local M3, CI PR, `full_mutant_audit` M9 và đường bằng chứng model theo `SPEC.md` §9 [E2]).

## 5. Chi tiết các finding

Không có finding mở (`0 P0 · 0 P1 · 0 P2 · 0 P3`).

## 6. Đối chiếu từng mục §7 và từng tiêu chí A1…A8

| Mục / Tiêu chí | Đối chiếu với ứng viên `4f550a8e` | Trạng thái |
|---|---|---|
| §7.1 (chữ ký `_quyet_dinh_agent`, mặc định `os.environ`) | `def _quyet_dinh_agent(lenh: list[str], agent: str \| None = None, env=None) -> dict`; `env = os.environ if env is None else env` (không đổi so lượt 1; xử lý đúng `env={}`) | Đạt |
| §7.1a (chốt chỉ áp khi `suy_ra == "claude"`) | Đúng mọi nhánh: `--agent claude` (cả vỏ shell và lệnh bất kỳ), suy tên `claude` (cả `.exe/.cmd/.bat/.ps1`, mọi hoa thường); không áp khi `suy_ra` là `codex` hay `khong` (kể cả `claude` + `--agent khong`, `agy`, `llm`); mọi đường ra `provider == "anthropic_claude"` đều đòi `suy_ra == "claude"` | Đạt |
| §7.1b (regex nguyên văn + `re.IGNORECASE \| re.ASCII`, không `strip`, không URL parser) | `_DANG_BASE_URL_ANTHROPIC = re.compile(r"https://api\.anthropic\.com(?::443)?/?", re.IGNORECASE \| re.ASCII)`, `.fullmatch(env["ANTHROPIC_BASE_URL"])`; quét vét cạn toàn bộ mã điểm Unicode `0x80..0x10FFFF` cho 0 khớp, kiểm `surrogateescape` (`\udc80`) và 15 chuỗi biên đều trả `None` (fail-closed) | Đạt |
| §7.1c (chuỗi chặn ASCII nguyên văn, không in giá trị) | `_CHAN_BASE_URL` dài 248 ký tự ASCII, khớp từng byte với §7.1c; không nội suy giá trị biến; `main()` in đúng `CHAN [2]: {e.thong_diep}\n` ra `stderr` và `stdout=''` | Đạt |
| §7.1d (vị trí chốt & thứ tự chạy) | Nằm trong `_quyet_dinh_agent`: `lenh_run` gọi ở dòng 2754 (trước `chay_cac_chot`, `_kiem_checkpoint`, `_dinh_danh_van_chuyen`, `chuan_bi_xac_thuc`, `chay_cac_probe`, `_cap_id`, `_phong`; `--bo-qua-probe` không ảnh hưởng); `_dinh_danh_van_chuyen` gọi ở dòng 352; `chay_cac_probe` gọi ở dòng 1672 khi `qd is None`. Quét toàn kho `.py`: không có caller nào khác ngoài `launcher.py` | Đạt |
| §7.2a (`os.environ.pop("ANTHROPIC_BASE_URL", None)`) | Đặt tại `.claude/dev/launcher_test.py:51` ngay cạnh `CODEX_AUTH_JSON` | Đạt |
| §7.2b (ca `r1774_*`, `@ca`, `DOT_BIEN`) | 6 ca đăng ký `@ca` (`t116` đạt), 22 đột biến `r1774_` (`t117` đạt), mọi ca hành vi gọi `main(["run", …])` trong tiến trình, đếm `_probe_spawn`/`_phong`, kiểm tệp đánh dấu con và `run-root` | Đạt |
| §7.3 (`docs/GOI_AGENT_DA_NEN.md`) | Đúng 1 đoạn trong `### \`--agent\`` (dòng 493–498, cách bằng dòng trống trên/dưới), gộp khoảng trắng khớp từng byte nguyên văn §7.3 (116 từ); toàn tệp 0 chỗ nhắc `deepseek` (không phân biệt hoa thường); không câu cũ nào mâu thuẫn | Đạt |
| A1 (`r1774_chan_base_url_sai_dang`) | Đủ 17 giá trị (khớp từng byte §8 A1), đủ 2 nhánh `N`/`K` + `--bo-qua-probe`, đo `rc=2`, `spawn=0`, `phong=0`, `con=False`, `thu_muc=False`; 8/8 đột biến §8 A1 (`r1774_bo_chot`, `r1774_ten_thay_suy_ra`, `r1774_rong_la_vang`, `r1774_bo_ascii`, `r1774_duong_dan_bat_ky`, `r1774_cho_http`, `r1774_cong_bat_ky`, `r1774_dung_urlsplit`) cộng `r1774_bo_chot_nhanh_suy_ten` đều giết đúng ca (`TinHieuChotCa`) | Đạt |
| A2 (`r1774_cho_qua_dang_dung`) | Đủ 5 giá trị (`None` + 4 URL hợp lệ, khớp từng byte §8 A2) × 2 nhánh `N`/`K`, kiểm `rc=0`, con chạy, `run.json` ghi `("anthropic_claude", "claude_code", "machine/local")`; 2/2 đột biến §8 A2 (`r1774_phan_biet_hoa_thuong`, `r1774_chan_moi_khoa`) + 3 đột biến bổ sung (chặn khoá vắng, từ chối `:443`, từ chối `/` cuối) đều bị giết (`TinHieuChotCa`) | Đạt |
| A3 (`r1774_shim_va_vo_shell`) | Đủ 4 shim Windows (`CLAUDE.EXE`, `claude.cmd`, `claude.bat`, `claude.ps1`, `agent=None`) + 3 vỏ shell (`bash`, `cmd.exe`, `pwsh.exe`, `agent="claude"`); cả 2 đột biến §8 A3 (`r1774_ten_thay_suy_ra` chết ở `bash`, `r1774_bo_chot_nhanh_suy_ten` chết ở `CLAUDE.EXE`) đều giết đúng ca (`TinHieuChotCa`); `R1-02` đã vá thật | Đạt |
| A4 (`r1774_thong_bao_dung_chuoi`) | Chạy qua đường A1 (`main run`, cả hai nhánh `N` và `K`) với cả hai URL (`SECRET-1774` và DeepSeek), kiểm `rc=2`, dòng `CHAN [2]: {_R1774_THONG_BAO}` trong `stderr` và `"SECRET-1774" not in stdout + stderr`; đủ 4/4 đột biến §8 A4 + 2 đột biến tầng `main` (`r1774_main_ro_gia_tri`, `r1774_main_nuot_thong_diep`) đều bị giết (`TinHieuChotCa`); `R1-01` đã vá thật | Đạt |
| A5 (`r1774_khong_va_codex_khong_bi_chot`) | Đủ `--agent khong` với `tao_claude_gia` + DeepSeek qua `main run` (`rc=0`, con chạy, `run.json` `local_process`) và `_quyet_dinh_agent` cho `codex`/`--agent codex`/`agy`/`llm` (`QUA`); 2/2 đột biến §8 A5 + đột biến bổ sung `rev_a5_chot_ca_agy` đều bị giết (`TinHieuChotCa`) | Đạt |
| A6 (`r1774_chot_o_moi_noi_goi`) | Gom đủ hai vế `_dinh_danh_van_chuyen(["claude"])` và `chay_cac_probe(ws, ["claude"], None)` + `goi == []`; `r1774_chot_dat_o_lenh_run` giữ A1 xanh và chỉ giết A6; `r1774_probe_spawn_truoc_qd` và `r1774_chi_chot_khi_truyen_env` đều giết A6 (`TinHieuChotCa`); `R1-03` đã vá thật | Đạt |
| A7 (cách ly biến môi trường ngoài) | Cả hai vế đều đạt: (1) chạy trọn `launcher_test.py` khi `ANTHROPIC_BASE_URL` vắng và khi `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` cùng ra `475/475 ca DA CHAY QUA (tong 477, bo qua 2, hong 0)`, `rc=0`; (2) gỡ dòng `pop` trên bản sao tạm ⇒ `r1335_ma_tran_agent_khai_bao` và `r1499_phan_loai_agy_theo_argv0` đều đỏ (`rc=1`, `0/1 qua, 1 hong`) dưới `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` | Đạt |
| A8 (`docs/GOI_AGENT_DA_NEN.md` & `a8_kiem_tai_lieu.py`) | Nội dung `docs/GOI_AGENT_DA_NEN.md` khớp nguyên văn §7.3 (116 từ, 1 đoạn duy nhất trong `### \`--agent\``, 0 chỗ nhắc `deepseek`); `a8_kiem_tai_lieu.py` trả `rc=0` (vế chính ĐẠT và 4/4 đột biến đúng màu). Vẫn ghi nhận 4 giới hạn của script đo ngoài kho `a8_kiem_tai_lieu.py` (không thuộc diff): (1) `doan_chuan` quét `   > ` tới cuối đặc tả thay vì dừng hết §7.3; (2) `kiem` không loại rào mã ` ``` ` khi có dòng trống bao quanh đoạn bên trong; (3) kiểm `--agent deepseek` so chuỗi thô 1 dấu cách phân biệt hoa thường (`--agent  deepseek` và `--agent DEEPSEEK` trả `True`); (4) `dot_bien` chỉ chạy `doi_mot_tu` (reviewer tự đo bổ sung thêm/bỏ 1 từ đều cho `False`) | Tài liệu Đạt |

## 7. Đã kiểm và sạch

### 7.1 Mã sản phẩm `.claude/dev/launcher.py` và tài liệu `docs/GOI_AGENT_DA_NEN.md`
- Không đổi giữa lượt 1 (`9b3c461e`) và lượt 2 (`4f550a8e`), đã tự kiểm lại toàn bộ đường điều khiển trên `4f550a8e`:
  - Mọi đường ghi `provider == "anthropic_claude"` đều đi qua `_quyet_dinh_agent` và đòi `suy_ra == "claude"`.
  - Trong `lenh_run`, với lượt `claude` (`_la_codex(qd)` là `False`), không có chỗ nào sửa `os.environ["ANTHROPIC_BASE_URL"]` hay truyền `env` riêng cho `_phong` (`os.environ` chỉ `pop("CODEX_AUTH_JSON")` ở dòng 2748); tiến trình con thừa kế đúng `os.environ` đã được kiểm.
  - `_DANG_BASE_URL_ANTHROPIC` khớp nguyên văn §7.1b (`r"https://api\.anthropic\.com(?::443)?/?"`, `re.IGNORECASE | re.ASCII`), 0 khớp trên toàn bộ `U+0080..U+10FFFF`, từ chối `surrogateescape` và 15 chuỗi biên (`//`, `:443//`, `:0443`, `:`, `?a=1`, `#f`, `\n`, `\r`, `\x00`, khoảng trắng đầu/cuối, dấu chấm cuối, `_`).
  - `_CHAN_BASE_URL` khớp từng byte §7.1c (248 ký tự ASCII); kiểm đo trực tiếp trên `4f550a8e` cho cả nhánh `N` và `K`: `rc=2`, `stdout=''`, `stderr == f"CHAN [2]: {_R1774_THONG_BAO}\n"`.
  - `docs/GOI_AGENT_DA_NEN.md:493-498` khớp từng byte nguyên văn §7.3 sau khi gộp khoảng trắng, 0 chỗ nhắc `deepseek` trên toàn tệp, không mâu thuẫn mục cũ (dòng 345 nói về đường `sub` của `tl llm-khai-niem`).

### 7.2 Bảng kết quả đo độc lập trên SHA `4f550a8e6e729d9aa4e272d83154ab366d9757ad`

| Phép đo | Lệnh (tóm lược) | Mã thoát | Kết quả dương (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| 6 ca `r1774_*` + `t116` + `t117` | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/launcher_test.py --lap-ca <ten> --lan 1` | `0` (8/8) | `passed=8, failed=0, skipped=0, not_run=0` (`1/1 qua, 0 bo qua, 0 hong` từng ca) |
| Trọn bộ `launcher_test.py` (biến vắng) | `env -u ANTHROPIC_BASE_URL PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/launcher_test.py` | `0` | `passed=475, failed=0, skipped=2, not_run=0` (`475/475 ca DA CHAY QUA (tong 477, bo qua 2, hong 0)`) |
| Trọn bộ `launcher_test.py` (biến DeepSeek) | `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/launcher_test.py` | `0` | `passed=475, failed=0, skipped=2, not_run=0` (`475/475 ca DA CHAY QUA (tong 477, bo qua 2, hong 0)`) — xác nhận lời khai executor & A7 vế 1 |
| Phản chứng A7 (bản sao tạm gỡ dòng `pop`) | `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic python3 -B <tam>/lt_no_pop.py --lap-ca <ca> --lan 1` | `1` (2/2) | `r1335_ma_tran_agent_khai_bao` và `r1499_phan_loai_agy_theo_argv0` đều `0/1 qua, 1 hong` (đỏ đúng) |
| 22 đột biến `r1774_*` qua `chay_dot_bien()` | nạp `launcher_test.py`, thu hẹp `DOT_BIEN` về `r1774_`, `DOT_BIEN_HOOK = []`, `DOT_BIEN_HARNESS = []`, gọi `chay_dot_bien()` | `(0, 0)` | `22/22 OK`, `hong=0, khong_do=0`; kiểm từng thông báo chết xác nhận 22/22 giết bằng `TinHieuChotCa` đúng ca đích và đúng lý do |
| Đối chứng `r1774_chot_dat_o_lenh_run` (A1 vs A6) | chạy đột biến lên cả `r1774_chan_base_url_sai_dang` lẫn `r1774_chot_o_moi_noi_goi` | `0` | A1: `QUA`; A6: `GIET_TinHieuChotCa` (`{'dinh_danh': 'QUA', 'probe': 15}, goi=1`) — xác nhận lời khai executor |
| Phản chứng làm yếu R1-01, R1-02, R1-03 | bản sao tạm ngoài `cay-kho/` (hồi quy A4 về lượt 1; xoá 4 shim A3; xoá nhánh `probe` A6; xoá `goi == []` A6) | `0` | Cả 4 bản làm yếu đều làm đột biến đích báo `SAI` (`hong=2`, `hong=1`, `hong=1`, `hong=1`) |
| Đột biến tự dựng của reviewer (nhóm bảo mật & hành vi) | 18 đột biến độc lập trên bản sao tạm ngoài `cay-kho/` (`rev_main_ro_ra_stdout`, `rev_main_ro_dong_thu_hai`, `rev_tb_chi_ro_nhanh_K`, `rev_tb_chi_ro_nhanh_N`, `rev_bo_shim_{exe,cmd,bat,ps1}`, `rev_dinh_danh_bo_chot`, `rev_probe_bo_chot`, `rev_strip_gia_tri`, `rev_bo_qua_probe_bypass_both`, `rev_chot_sau_probe_lenh_run`, `rev_a2_chan_khoa_vang`, `rev_a2_tu_choi_443`, `rev_a2_tu_choi_slash`, `rev_a5_chot_ca_agy`, `rev_urlsplit_strict_safe`) | `0` | `18/18` đều bị giết bằng `TinHieuChotCa` đúng ca đích |
| Tài liệu A8 | `PYTHONDONTWRITEBYTECODE=1 python3 -B a8_kiem_tai_lieu.py SPEC.md cay-kho/docs/GOI_AGENT_DA_NEN.md` | `0` | `VE CHINH: DAT`, 4/4 đột biến đúng màu, 116 từ |
| Doctrine scan | `PYTHONDONTWRITEBYTECODE=1 python3 -B cay-kho/.claude/dev/packet_loop.py doctrine-scan --root cay-kho` | `0` | `sạch — đã quét 12 tệp, 0 chỗ chép doctrine` |
| Đăng ký CI & phản chứng | `(cd cay-kho && PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/dev/ci_dang_ky_test.py)` | `0` | `ĐĂNG KÝ: 37/37`, `TRẠNG THÁI: chan=37 cach_ly=0`, `LAUNCHER WINDOWS: 4/4`, `RUFF CI: 3/3`, `PHẢN CHỨNG: 2277/2277 đỏ đúng`, `TỔNG: ĐẠT` |
| Bare Ruff lint (`--select F`, delta so `that/master`) | `python3 -m ruff check --no-cache --select F cay-kho/.claude/dev/launcher.py cay-kho/.claude/dev/launcher_test.py` (so `git show that/master:…`) | `launcher.py`: `0` (nền `0`); `launcher_test.py`: `1` (nền `1`) | `launcher.py`: 0 lỗi (nền 0); `launcher_test.py`: 5 `F841` cũ y hệt nền (`goc_open`, `rc`, `PENDING`, `goc_run`, `p`) ⇒ **ruff F delta = 0** |

### 7.3 Ghi nhận phụ (không phải finding)
- Trong `r1774_thong_bao_dung_chuoi` (`.claude/dev/launcher_test.py:15912-15914`), phép khẳng định dùng `dong = [x.strip() for x in kq[7].splitlines() if x.strip()]` và `f"CHAN [{MA_THAM_SO}]: {_R1774_THONG_BAO}" in dong` kèm `"SECRET-1774" not in kq[6] + kq[7]`. Cách viết này chống nhiễu nếu Python phát cảnh báo độc lập ra `stderr`, đồng thời bắt được mọi rò rỉ `SECRET-1774` trên cả `stdout` lẫn bất kỳ dòng nào của `stderr` và giết đủ 6/6 đột biến A4 + `main`; chỉ riêng các đột biến thêm khoảng trắng cuối dòng hoặc thêm dòng không chứa bí mật (`_CHAN_BASE_URL + " "`, `_CHAN_BASE_URL + "\nEXTRA_LINE"`) thì không bị giết. Trên mã sản phẩm `4f550a8e`, đã đo trực tiếp `stdout == ''` và `stderr == f"CHAN [2]: {_R1774_THONG_BAO}\n"` khớp từng byte ở cả hai nhánh `N` và `K`.

## 8. Không đo được & giới hạn

- **Windows local (`windows: required`, `ADR-0060` M3):** `not_run` trên phiên Linux này (gồm 2 ca chỉ chạy Windows bị bỏ qua trong `launcher_test.py`: `t62_qua_han_ma_khong_giet_het_cay_phai_tra_125`, `r484_g4_windows_sid_alias_identity`, và hành vi thật của `os.environ` / shim `.exe/.cmd/.bat/.ps1` trên Windows).
- **Trọn bảng `launcher_test.py --dot-bien` trên `4f550a8e`:** `not_run` trong lượt review này (đã đo đủ 22/22 đột biến `r1774_` + 18 đột biến tự dựng + 4 phản chứng làm yếu theo phạm vi prompt; số `864/864` executor khai thuộc ứng viên lượt 1 `9b3c461e`, không tái dùng cho `4f550a8e`).
- **CI GitHub Actions (`gate`, `gate-ops`, `gate-cong-cu-gop`, `kiem-lease-pr`, `ci-dot-bien-du.yml` theo M9) và `ci_dang_ky_test.py --chay`:** `not_run` (review offline cục bộ trước push; đã chạy `ci_dang_ky_test.py` không `--chay` cho `2277/2277` đỏ đúng, `rc=0`).
- **Giới hạn ngoài phạm vi đặc tả (§6, §12):** chốt chỉ đọc biến `ANTHROPIC_BASE_URL` trong môi trường tiến trình của launcher; không đọc tệp settings của Claude Code, không đọc các biến định tuyến khác (`CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX`, …), và không phân tích chuỗi đối số bên trong vỏ shell khi người gọi tự đặt biến trong lệnh con. Tài liệu §7.3 đã khai rõ giới hạn này.
- **Model phục vụ của reviewer (`model_served`):** `KHONG_DO_DUOC` (`ADR-0065` / `SPEC.md` §9 — biên nhận review mã cần đi đường `khai_co_audit` có chủ kho audit hoặc `human_audited` [E2]).
- **Giới hạn snapshot read-only (`PROTOCOL` §8.2):** snapshot đầu/cuối chứng minh không có delta trên `HEAD`/tree/tracked/untracked (và chỉ phát sinh 1 mục ignored `!! .claude/.packet_state/session-start.ran` 28B do ca hook sẵn có khi chạy trọn `launcher_test.py`), không chứng minh toàn lịch sử ghi-rồi-hoàn-nguyên; chạy theo chỉ thị read-only trên checkout.

## 9. Phụ lục — Bản ghi `verdict_lop.v1` (`ADR-0069` Q5)

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "CLAUDE-BASE-URL-DANH-TINH",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "4f550a8e6e729d9aa4e272d83154ab366d9757ad",
  "luc": "2026-12-19T09:05:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [
    {
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "dot-bien-thieu-hoac-lech-dac-ta",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "R1-01",
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "_r1774_chay bọc m.main(argv) bằng redirect_stdout/redirect_stderr và r1774_thong_bao_dung_chuoi đo trực tiếp đường A1 (cả hai nhánh N/K, cả SECRET-1774 và DeepSeek); r1774_main_ro_gia_tri và r1774_main_nuot_thong_diep chết TinHieuChotCa (hồi quy về lượt 1 làm cả hai sống sót, hong=2); 4 đột biến tự dựng rò stdout/dòng 2/từng nhánh đều chết TinHieuChotCa."
    },
    {
      "finding_id_truoc": "R1-02",
      "class_slug": "dot-bien-thieu-hoac-lech-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "DOT_BIEN thêm r1774_bo_chot_nhanh_suy_ten giết r1774_chan_base_url_sai_dang (nhánh N) và r1774_shim_va_vo_shell ngay tại ['CLAUDE.EXE'] agent=None (TinHieuChotCa); bản sao tạm làm yếu bỏ 4 shim Windows khỏi A3 khiến r1774_bo_chot_nhanh_suy_ten báo SAI giet 1/2 (hong=1); gỡ riêng từng đuôi .exe/.cmd/.bat/.ps1 khỏi HAU_TO_SHIM đều bị A3 giết."
    },
    {
      "finding_id_truoc": "R1-03",
      "class_slug": "dot-bien-thieu-hoac-lech-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r1774_chot_o_moi_noi_goi gom đủ dinh_danh và probe trước khi khẳng định kèm goi == []; DOT_BIEN thêm r1774_chot_dat_o_lenh_run (đối chứng: A1 vẫn QUA, A6 chết TinHieuChotCa {'dinh_danh': 'QUA', 'probe': 15}, goi=1) và r1774_probe_spawn_truoc_qd (A6 chết TinHieuChotCa {'dinh_danh': 2, 'probe': 2}, goi=1); bản sao tạm làm yếu bỏ nhánh probe hoặc bỏ goi == [] làm r1774_probe_spawn_truoc_qd báo SAI giet 0/1 (hong=1)."
    }
  ]
}
```
