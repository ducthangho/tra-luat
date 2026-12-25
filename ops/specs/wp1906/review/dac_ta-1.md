Đã ghi và kiểm hợp lệ biên nhận `verdict_lop.v1` tại [ket-qua.json](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/runs/b45890dc/ket-qua.json) (`python -B .claude/dev/packet_loop.py kiem-verdict` ⇒ `rc=0`, `kiem-verdict HỢP LỆ: wp1906 dac_ta-1 ket_luan=changes_requested`).

- **HEAD đã review:** `a1547762e83c90438fb3842bd12735549e64fac3` · **tree:** `b55063e69fad1db509aa407a67df97e643be33bf` · `git status --short`: sạch (chỉ đọc).
- **Đặc tả:** [wp1906-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-r1.md) · **SHA-256:** `ddb53a5fb59e41df688ed6afd8deb1d8bbe3b88176d310fb74d2b23684b2f777`.
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`.

---

## Các Finding (lượt 1)

### F01
- **Lớp:** `go-nham-trust-nguoi-dung-do-so-chua-commit`
- **Mức:** `P1`
- **Đường lỗi:**
  - Đặc tả §3.2 bước 4–5 + §3.3 + §3.4 yêu cầu ghi `<id>.json` + `<id>.bak` **trước** `os.replace`, nhưng **không có trạng thái commit / phân biệt sổ chưa ghi được cấu hình với sổ đã ghi thật**, và không cấm chạy đường gỡ trust trên sổ chưa commit:
    1. **Từ chối ở bước 5 (không cần crash):** tiến trình ngoài (người dùng chấp nhận trust thật trong Claude Code) sửa `~/.claude.json` giữa lần đọc đầu và lần đọc lại bước 5 ⇒ bước 5 từ chối ghi (`rc=15`). Vì không có luật tách đường dọn sổ chưa commit khỏi đường gỡ trust, `nhap6.diff` (đã gán `self.giu` trong `truoc_ghi`) gọi `tam.go()` trong `except Chan` ⇒ **xoá mất trust người dùng vừa tự cấp** và ghi `tam_trust_da_them: false` kèm `tam_trust_da_go: true, tam_trust_preflight_sau: "entry_missing"` (**nháp lệch §3.5**, vốn đòi `null` khi không thêm).
    2. **Chết đột ngột giữa bước 4 (ghi `<id>.json`) và bước 5 (`os.replace`)**, hoặc **chết giữa `os.replace` gỡ trust và `unlink(<id>.json)`:** `<id>.json` mang PID đã chết còn nằm trong `~/.claude.json.tl-tam-trust/` dù `~/.claude.json` không còn trust tạm. Sau đó người dùng tự cấp trust lâu dài; lần chạy `don-trust-tam` hoặc `run --tam-trust-claude` kế tiếp (kể cả trên workspace khác) thấy PID chết ⇒ **gỡ nhầm trust người dùng tự cấp**.
    3. **Rò `<id>.bak` mồ côi:** nếu lỗi/chết giữa ghi `<id>.bak` và ghi `<id>.json`, bản sao nguyên văn `~/.claude.json` nằm lại vĩnh viễn (trái §7 "trong lúc lượt chạy") vì `_so_trust_tam` chỉ quét `*.json`.
- **Bằng chứng tự đo:**
  - Chạy trên bản sao [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py) áp [nhap6.diff](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/nhap6.diff) trong thư mục tạm với `HOME`/`USERPROFILE` giả:
    - `PROOF1_RACE`: người dùng ghi `{"projects": {ws: {"hasTrustDialogAccepted": true}}}` đúng lúc bước 5 ⇒ `rc=15`, `cfg_after={"projects": {}}` (trust người dùng bị xoá), `tam_trust_da_them=false`, `tam_trust_da_go=true`, `tam_trust_preflight_sau="entry_missing"`.
    - `PROOF2_CRASH_USER_TRUST_WIPED`: dựng sổ chết `co_muc=false` + người dùng đã cấp trust ⇒ `don-trust-tam` trả `rc=0`, `cfg_after={"projects": {}}`.
- **Cách chữa theo lớp:**
  - Trong §3.2/§3.4: dùng sổ hai pha (`pending` → `committed`) có ghi băm SHA-256 trước khi thay (`sha_truoc`) và băm sau khi thay (`sha_sau`). Nếu bước 5 từ chối trước `os.replace`, xoá trực tiếp `<id>.json`/`<id>.bak` **không chạm** `~/.claude.json` và giữ `tam_trust_da_go: null`, `tam_trust_preflight_sau: null`.
  - Khi phục hồi sổ `pending` của PID chết: nếu băm hiện tại bằng `sha_truoc` thì chỉ xoá sổ (không đụng `.claude.json`); nếu khác thì giữ/cảnh báo thay vì mù quáng gỡ trust có thể do người dùng cấp. Ghi `<id>.json` trước `<id>.bak` (hoặc cho `don-trust-tam` dọn `.bak` không có `.json` tương ứng), và khai rõ khe crash rất hẹp còn lại ở §7.

### F02
- **Lớp:** `dung-ke-trust-tam-do-kiem-tra-khong-nguyen-tu`
- **Mức:** `P1`
- **Đường lỗi:**
  - Toàn lớp kiểm tra "không dùng ké trust tạm" thiếu tính nguyên tử và fail-closed:
    1. **TOCTOU dùng ké trên lượt không cờ (§3.4 mục 3 + §3.6):** đặc tả đòi lượt không cờ dừng `rc=15` khi workspace có trust tạm hoặc sổ hỏng, nhưng không quy định thứ tự khoá/đọc nguyên tử. Trong `nhap6.diff` (`lenh_run`), lượt không cờ chạy `chay_cac_probe` (đọc `exact_entry` từ trust tạm của lượt A) rồi mới đọc `_so_trust_tam(Path.home())` ngoài khoá. Nếu lượt A kết thúc và xoá trust + sổ giữa hai bước đó, lượt không cờ thấy 0 sổ và **phóng Claude không cờ khi workspace không hề có trust**.
    2. **Mâu thuẫn bước 1 và bước 3 của §3.2 với `exact_entry`:** bước 1 viết "`exact_entry`: không ghi" đứng trước bước 2 (lấy khoá) và bước 3 (dọn trust tạm của launcher chết). Khi launcher cũ chết để lại trust tạm, bước 1 trả đúng `exact_entry` — thi công đúng chữ bước 1 sẽ bỏ qua bước 2–3, không dọn sổ chết và **dùng ké** trust tạm (chính `nhap6.diff` phải lệch chữ bước 1 bằng cách lấy khoá cho cả `exact_entry`).
    3. **Fail-open khi thư mục sổ lỗi và lệch chuẩn hoá đường dẫn Windows:** đặc tả không buộc fail-closed khi `~/.claude.json.tl-tam-trust` là symlink/tệp thường/không đọc được (`nhap6.diff` `_so_trust_tam` bắt `OSError` rồi trả `[]`), và không buộc so `goc` của sổ theo đúng phép gấp `\`→`/` trên Windows như `_doc_trust_claude` (`nhap6.diff` `_vuong_trust_tam` so `so["goc"] == goc` nguyên chuỗi).
- **Bằng chứng tự đo:**
  - `PROOF3_TOCTOU_PIGGYBACK`: lượt không cờ đọc `exact_entry` qua `chay_cac_probe`, lượt A gỡ trust + xoá sổ ngay sau đó ⇒ `rc=0`, `child_ran=true`, `cfg_now={"projects": {}}`.
  - `PROOF7_SO_TRUST_TAM_FAIL_OPEN`: `glob` ném `PermissionError` ⇒ `_so_trust_tam` trả `[]`.
  - `PROOF8_VUONG_SLASH_MISMATCH`: trên Windows, `_vuong_trust_tam([{"goc": "C:/.../ws"}], "C:\\...\\ws")` ⇒ `False`.
- **Cách chữa theo lớp:**
  - Sửa §3.2 bước 1–3: nêu rõ cả `entry_missing` lẫn `exact_entry` đều phải kiểm tra sổ trust tạm; chỉ khi không có sổ vướng (hoặc đã dọn sổ chết xong) mới quyết định thêm hay giữ nguyên không ghi.
  - Sửa §3.4 mục 3: quy định rõ chốt chống TOCTOU cho lượt không cờ — kiểm sự tồn tại/hợp lệ của `.claude.json.tl-tam-trust` (fail-closed với mọi `OSError`/symlink/phi-thư-mục); khi thư mục sổ tồn tại thì lấy khoá `.claude.json.lock` (hoặc kiểm trước VÀ sau `chay_cac_probe`, nếu xuất hiện ở bất kỳ lần nào thì xác minh lại trong khoá) ⇒ giữ nguyên 0 lần đọc trust thêm và 0 chi phí khoá khi không có thư mục sổ (§3.6).
  - Chuẩn hoá đường dẫn `goc` trong đối chiếu sổ bằng cùng phép gấp `/`–`\` của `_doc_trust_claude` trên Windows.

### F03
- **Lớp:** `xac-minh-song-chet-khong-an-toan-tren-nen`
- **Mức:** `P1`
- **Đường lỗi:**
  - Đặc tả §3.4 đòi chỉ gỡ hộ khi "**chứng minh được** tiến trình trong sổ đã chết trên chính máy này. Còn sống, máy khác, sổ hỏng hay không đo được thì giữ nguyên", nhưng không đối chiếu hợp đồng trả về thực tế của `_con_song_dung_khoa` và `_con_song` trong mã nền [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L800-L916):
    1. Trên POSIX (`launcher.py:808`), `_con_song_dung_khoa` viết `return _khoa_danh_tinh(pid) == khoa`. Khi tiến trình **còn sống** (`_con_song(pid) == True`) nhưng `_khoa_danh_tinh(pid)` không đo được và trả `None` (ví dụ `/proc/{pid}/stat` `EACCES`/`hidepid`, hoặc `ps` lỗi trên Darwin), hàm trả **`False`** thay vì **`None`**. Hệ quả: `_don_trust_tam` (như `nhap6.diff` gọi `... is False`) coi tiến trình đang sống/không đo được là **đã chết** và gỡ mất trust tạm ngay khi lượt khác đang chạy Claude.
    2. `_con_song` (`launcher.py:890, 908`) cũng trả `False` khi đọc `/proc/{pid}/stat` hoặc `os.kill(pid, 0)` gặp `OSError` khác `ESRCH`/`PermissionError`.
    3. §3.4 không ràng buộc tính hợp lệ của trường sổ: `pid > 0` (trên Windows `OpenProcess(..., 0)` trả `ERROR_INVALID_PARAMETER=87` ⇒ `_song_windows` trả `False`), `khoa` chuỗi khác rỗng (và `cap()` phải từ chối nếu `_khoa_danh_tinh(os.getpid())` trả `None`), `may` khác rỗng, `co_muc`/`co_projects` đúng kiểu `bool`.
- **Bằng chứng tự đo:**
  - Đọc mã nền [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L800-L808) và chạy `PROOF4_LINUX_UNKNOWN_IS_FALSE`: vá `platform.system="Linux"`, `_con_song=True`, `_khoa_danh_tinh=None` ⇒ `m._con_song_dung_khoa(12345, "linux:999")` trả `False`.
- **Cách chữa theo lớp:**
  - Ghi rõ trong §3.4 hợp đồng ba trạng thái `True` (đang sống đúng khoá) / `False` (chứng minh đã chết hoặc PID đã tái dùng với khoá khác khác rỗng) / `None` (không đo được ⇒ giữ nguyên), sửa `_con_song_dung_khoa` trên POSIX (hoặc dùng hàm riêng) để `hien is None` luôn trả `None`, và ràng buộc schema sổ (`pid > 0`, `khoa` và `may` chuỗi khác rỗng, `co_muc`/`co_projects` là `bool`; từ chối cấp trust nếu không lấy được `_khoa_danh_tinh` của chính launcher).

### F04
- **Lớp:** `khoa-claude-json-thieu-phuc-hoi-va-xung-dot-proper-lockfile`
- **Mức:** `P1`
- **Đường lỗi:**
  - Đặc tả §3.2 bước 2 dùng `mkdir`/`rmdir` trần trên `~/.claude.json.lock` với luật "**không bao giờ** phá khoá của tiến trình khác", gây hai lỗi đối lập với giao thức `proper-lockfile` của Claude Code (được chính §1 trích dẫn):
    1. **Kẹt khoá và kẹt trust tạm vĩnh viễn khi launcher bị giết trong khoá:** nếu launcher chết (`SIGKILL`/`TerminateProcess`/mất điện) giữa `mkdir(~/.claude.json.lock)` và `rmdir`, thư mục khoá còn nguyên. Cả `don-trust-tam` lẫn mọi lượt `run --tam-trust-claude` sau đó đều hết hạn 10s (`rc=18` / `rc=15`), khiến trust tạm bị kẹt vĩnh viễn và không gỡ được bằng lệnh của kho.
    2. **Xung đột mất khoá (`ECOMPROMISED`) khi giữ khoá lâu:** `proper-lockfile` coi thư mục `.lock` quá hạn `stale` (~10s) không cập nhật `mtime` là khoá cũ và tự chiếm lại. Launcher không giữ nhịp `mtime`, cũng không kiểm tra định danh thư mục khoá (`ino`/`mtime`) trước `os.replace` và trước `os.rmdir` — nên khi I/O Windows/AV chậm, ngủ máy hoặc dọn nhiều sổ chết trong một khoá, Claude Code có thể chiếm lại khoá rồi `finally: os.rmdir` của launcher **xoá nhầm khoá đang hoạt động của Claude Code**, mở đường ghi đè dữ liệu.
- **Bằng chứng tự đo:**
  - `PROOF6_STALE_LOCK_STUCK`: dựng `~/.claude.json.lock` + sổ chết + trust tạm ⇒ `don-trust-tam` trả `rc=18`, `trust_still_present=true`.
- **Cách chữa theo lớp:**
  - Sửa §3.2 bước 2 và §3.4: giữ vùng tới hạn tối thiểu dưới ngưỡng `stale`, xác minh thư mục khoá chưa bị tiến trình khác thay thế (so `stat`/`ino`/`mtime` trước khi `os.replace` và trước khi `os.rmdir`, tuyệt đối không `rmdir` khoá không còn là của mình), và quy định rõ cách phục hồi khoá mồ côi (ít nhất là cơ chế nhận diện khoá cũ/cảnh báo + hướng dẫn vận hành an toàn ở `don-trust-tam` và §7, thay vì để `don-trust-tam` bế tắc vĩnh viễn).

### F05
- **Lớp:** `sai-co-che-ci-windows-va-thieu-cap-nen-m3`
- **Mức:** `P1`
- **Đường lỗi:**
  - Mục 5 (A6, A7 và đoạn Windows dòng 108) chứa lỗi thực tế về workflow CI khiến A7 **không thể đạt đúng như viết**, đồng thời thu hẹp kiểm chứng Windows cục bộ dưới chuẩn `ADR-0060` M3(a):
    1. **Khai sai về `launcher-windows.yml` (dòng 108):** đặc tả viết *"Windows đo bằng `launcher-windows.yml` (tự chạy theo đường dẫn) và máy thật. Không gắn nhãn `windows`..."* nhưng đo trực tiếp tại [.github/workflows/launcher-windows.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml#L51-L54): job `launcher` có điều kiện `if: github.event_name != 'pull_request' || contains(github.event.pull_request.labels.*.name, 'windows')`. Không gắn nhãn `windows` thì PR **bỏ qua (`skipped`)** job `launcher` (0 lượt chạy Windows lẫn Ubuntu), không thể tự đạt `success` như A7 đòi.
    2. **A7 vi phạm `ADR-0060` M3(a) & M4:** dù YAML khai `windows: required`, A7 chỉ đòi chạy 8 ca (`r1906_*`, `r1757_cach_ly`, `r1884_*`, `r1885_*`) trên ứng viên trên máy thật, thiếu lượt **ghép cặp nền `022f86a` + ứng viên `H` trong cùng một lệnh trên cùng máy** chạy trọn tập test bắt buộc kèm danh sách test ID theo M3(a)–(c) và git bundle M4 (và không khai điểm thu hẹp này là ngoại lệ E3 cần chủ kho duyệt).
    3. **Thiếu gắn `R1906_DOT_BIEN` vào `DOT_BIEN` và xung đột đột biến symlink trên Windows:** [.github/workflows/launcher-windows.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml#L106) chạy `python .claude/dev/launcher_test.py --dot-bien` trên `windows-latest`. A7 cho phép bỏ vế symlink của `r1906_tu_choi` trên Windows, nhưng A6 không đòi nối `R1906_DOT_BIEN` vào `DOT_BIEN` (trên thực tế `nhap6.diff` quên nối `*R1906_DOT_BIEN` vào `DOT_BIEN` ⇒ `DOT_BIEN_HAS_R1906: False`) và không quy định gắn nhãn `("posix", ...)` cho đột biến symlink như `r1757_K3_3` (`launcher_test.py:9804`), nên khi nối vào `DOT_BIEN`, `M11` sẽ **sống sót và làm đỏ `launcher-windows.yml`**.
- **Bằng chứng tự đo:**
  - [.github/workflows/launcher-windows.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml#L51-L54): `if: github.event_name != 'pull_request' || contains(github.event.pull_request.labels.*.name, 'windows')`.
  - [0060-dieu-kien-merge-va-moc-ready.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#L60-L66): M3(a) đòi hai lượt nền+ứng viên cùng máy trong một lệnh.
  - `DOT_BIEN_HAS_R1906: False` trên `nhap6.diff`; [launcher_test.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher_test.py#L9804) dùng `("posix", ...)` cho đột biến chỉ có nghĩa POSIX.
- **Cách chữa theo lớp:**
  - Sửa A7 và dòng 108: nêu rõ khi không gắn nhãn `windows` (E3 cần chủ kho duyệt đặc tả), `launcher-windows.yml` phải được kích hoạt bằng **`workflow_dispatch`** trên nhánh/head `H` với `runner_set=windows-and-ubuntu` (và đối chiếu checkout SHA == `H`).
  - Đưa phép đo máy Windows thật trong A7 về đúng `ADR-0060` M3(a)–(c) + M4 (ghép cặp `022f86a` và `H` trong cùng một lệnh), hoặc khai tường minh phạm vi thu hẹp là điểm E3 xin chủ kho duyệt.
  - Bổ sung vào A6: `R1906_DOT_BIEN` bắt buộc nối vào `DOT_BIEN`, và đột biến vế symlink phải mang thẻ nền `("posix", ...)` (hoặc có ca Windows tương đương) để `launcher-windows.yml` `--dot-bien` xanh cả hai nền.

### F06
- **Lớp:** `xung-dot-hai-dang-khoa-windows-va-troi-env-khi-go`
- **Mức:** `P2`
- **Đường lỗi:**
  - Đặc tả §3.3 dùng nguyên `_probe_trust_claude` (gọi `_doc_trust_claude`) để kết luận `tam_trust_da_go`, nhưng không xử lý hai hành vi sẵn có của `_doc_trust_claude` trong nền:
    1. **Hai dạng khoá `/` và `\` trên Windows (`launcher.py:1860-1861`):** khi trước lượt có mục `\` sẵn (hoặc launcher tạo mục `/`), và trong lúc chạy Claude Code tự ghi thêm khoá dạng gạch chéo còn lại (chính §1 đã đo có 68 khoá `/` và 40 khoá `\` trên `ASUS-LAPTOP`), bước gỡ xoá `hasTrustDialogAccepted` để lại hai mục không có khoá trust ⇒ `_doc_trust_claude` dòng 1861 trả **`config_invalid`** (vì `len(nhom) > 1`) thay vì `entry_missing`. Kết quả: lượt đã gỡ trust xong vẫn báo `tam_trust_da_go: false`, `trang_thai: trust_tam_chua_go`, `rc=18`, và workspace bị kẹt `config_invalid` ở các lượt sau.
    2. **Trôi `CLAUDE_CONFIG_DIR` (F19, `launcher.py:1831`):** `_doc_trust_claude` kiểm `if "CLAUDE_CONFIG_DIR" in os.environ:` trước khi đọc tệp cấu hình. Khi F19 chặn vì `CLAUDE_CONFIG_DIR` xuất hiện, bước gỡ đã xoá trust và xoá `<id>.json` xong nhưng `_probe_trust_claude` trả `custom_profile` ⇒ `tam_trust_da_go: false` (in cảnh báo sai và trong `nhap6.diff` giữ `self.giu` khác `None` dù tệp sổ đã bị xoá). Đặc tả §3.3 và A4 ("sổ khai đúng") không chốt rõ hành vi mong đợi cho nhánh này.
- **Bằng chứng tự đo:**
  - `PROOF5_WIN_DUAL_SLASH`: mục sẵn `C:\...\ws` (`allowedTools`), con ghi thêm `C:/.../ws` (`lastCost`) ⇒ `rc=18`, `trang_thai="trust_tam_chua_go"`, `tam_trust_da_go=false`, `tam_trust_preflight_sau="config_invalid"`.
  - [nhap6.diff](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/nhap6.diff) dòng 10164 (`r1906_go_moi_duong` nhánh `troi`) kỳ vọng `[True, False, "custom_profile"]` dù trust đã được gỡ sạch.
- **Cách chữa theo lớp:**
  - Trong §3.3: quy định rõ cách xử lý khi trên Windows tồn tại đồng thời mục `/` và `\` sau khi gỡ (gỡ bỏ mục rỗng do chính lượt thêm; nêu rõ hoặc ghi nợ ở §7 nếu cả hai dạng đều mang dữ liệu con ghi khiến `_doc_trust_claude` trả `config_invalid`).
  - Trong §3.3 & A4: chốt tường minh kỳ vọng `tam_trust_da_go` và `tam_trust_preflight_sau` khi trôi `CLAUDE_CONFIG_DIR` (nếu chủ đích fail-closed `false`/`custom_profile` thì ghi rõ vào A4 và không xoá `<id>.json` trước khi xác minh đạt, tránh lệch trạng thái giữa sổ `run.json` và thư mục `.tl-tam-trust`).

### F07
- **Lớp:** `lo-hong-do-phu-nghiem-thu-chot-muc-3`
- **Mức:** `P2`
- **Đường lỗi:**
  - Nhiều chốt tường minh ở mục 3 không có tiêu chí nào trong A1–A7 đo (hoặc chỉ viết chung chung không có điều kiện đỏ cụ thể), nên mã bỏ qua các chốt ấy vẫn đạt đủ A1–A7:
    - **§3.1:** không có ca đo khi ba chốt `--expected-repo`, `--expected-root-commit`, `--require-clean` **thất bại** thì không chạm `~/.claude.json` (A3 chỉ đo *thiếu* cờ; `nhap6.diff` chỉ đo thêm cây bẩn, thiếu sai repo/root-commit).
    - **§3.2 bước 1–5:** A3 bỏ sót `config_missing` (không được tự tạo `~/.claude.json`), `config_unreadable`, kiểm tra thư mục khoá `.claude.json.lock` vẫn còn nguyên khi quá hạn, hỏi lại bộ đọc trust *trong khoá*, thứ tự ghi sổ phục hồi *trước* khi sửa cấu hình, quyền tệp/thư mục `0600`/`0700`, khoá JSON trùng/`NaN`/ghi lại lệch dữ liệu (đặc biệt trên đường gỡ), và hai dạng khoá `/`–`\` trên Windows.
    - **§3.3:** thiếu ca đo: giữ `projects` khi `co_projects=False` nhưng con thêm project khác; đủ cả ba giá trị `tam_trust_da_go: true` (`entry_missing`, `explicit_false`, `config_missing`); **lượt vốn đã hỏng (như con thoát 7 / `bi_ngat` / `ghi_workspace`) mà gỡ trust cũng thất bại thì giữ nguyên trạng thái và mã cũ + in cảnh báo**; câu *"sau khi cây tiến trình con đã chết"* ở §3.3 chưa khớp hoàn toàn với nền `_cho_cay_chet_truoc_bam` (có thể trả `False` khi quá 10s, `MA_GIET_HUT=125` hoặc Darwin).
    - **§3.4:** A5 thiếu ca **PID bị tái dùng** (PID còn sống nhưng khác `khoa` ⇒ phải nhận là chết và gỡ được), thiếu ca **không đo được sống/chết** (`None` ⇒ phải giữ), thiếu ca tạo/xoá `<id>.bak`, và thiếu ca hai workspace khác nhau (sổ sống của W1 không chặn W2).
    - **§3.5 & §3.6:** thiếu kiểm đủ cả 4 khoá `tam_trust_*` (gồm `null`) khi bị chặn ở probe; thiếu kiểm **không rò nội dung `.claude.json` trên các nhánh lỗi/ngoại lệ** (A2 chỉ kiểm nhánh thành công); thiếu kiểm số lần đọc trust không đổi trong `lenh_run` không cờ; thiếu kiểm phối hợp `--tam-trust-claude` + `--bo-qua-probe`.
- **Bằng chứng tự đo:**
  - Đối chiếu từng câu của §3.1–§3.6 với A1–A7 trong [wp1906-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-r1.md#L38-L109) và đối chiếu trực tiếp với 4 ca `r1906_*` + 12 mục `R1906_DOT_BIEN` trong [nhap6.diff](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/nhap6.diff).
- **Cách chữa theo lớp:**
  - Bổ sung bảng đối chiếu 1–1 từ mỗi chốt mục 3 sang ca đo cụ thể + điều kiện `*Đỏ khi:*` trong A2–A6 (đặc biệt: `config_missing`/`config_unreadable`, sai 3 chốt đầu vào, PID tái dùng, sống/chết `None`, lượt đã hỏng + gỡ hỏng, quyền `0600`/`0700`, không rò trên nhánh lỗi, Windows `/`–`\`, và `--tam-trust-claude` + `--bo-qua-probe`), đồng thời diễn đạt lại §3.3 mục 1 cho đúng mốc `_cho_cay_chet_truoc_bam` của mã nền.

---

## Bằng chứng tự đo từng mục 1 tới 7

1. **Mục 1 (Băm đặc tả & HEAD):**
   - `git rev-parse HEAD` ⇒ `a1547762e83c90438fb3842bd12735549e64fac3`; `HEAD^{tree}` ⇒ `b55063e69fad1db509aa407a67df97e643be33bf`.
   - `sha256(ops/specs/wp1906-r1.md)` ⇒ `ddb53a5fb59e41df688ed6afd8deb1d8bbe3b88176d310fb74d2b23684b2f777` (12.168 byte, 121 dòng, thuần LF, khớp đề bài).
   - `git diff --stat 022f86a62b2acb295945f662e24c4520b10073ef..HEAD` chỉ gồm `ops/specs/wp1906-r1.md` (+121).
   - Blobs tại nền `022f86a` và tại `HEAD` khớp §1: `.claude/dev/launcher.py` = `3bf1a8eb9e933ee15866503590ffd53fe80425f0`, `.claude/dev/launcher_test.py` = `2946294e447ffc7d36845215f3530d466752539c`. `git apply --numstat nhap6.diff`: `246/1` (`launcher.py`) + `139/0` (`launcher_test.py`) = 385 dòng thêm.
2. **Mục 2 (Đối chiếu §1 & §3 với mã nền `022f86a`):**
   - `lenh_run` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L3098-L3575)): `_quyet_dinh_agent` → `chay_cac_chot` → `dau_profile = _chup_bien_profile` → `chay_cac_probe` → `_trust_claude_dat` → kiểm `--attempt-state` → `_ghi_so` → prompt/snapshot → chốt F19 (`launcher.py:3307`) → `_phong` → `p.wait()` → `_cho_cay_chet_truoc_bam` → `_ghi_so` cuối.
   - `_CAP_TRUST_CLAUDE` & `_doc_trust_claude` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1780-L1865)): 9 cặp đóng, gấp `\`→`/` trên Windows, nhưng dòng 1861 trả `config_invalid` khi `len(nhom) > 1` và thiếu `hasTrustDialogAccepted` (**F06**); dòng 1831 luôn ưu tiên `CLAUDE_CONFIG_DIR` trong `os.environ` (**F06**).
   - `_con_song_dung_khoa` ([launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L800-L808)): trên POSIX trả `False` khi `_khoa_danh_tinh(pid)` là `None` (**F03**).
   - `r1757_cach_ly` ([launcher_test.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher_test.py#L9708-L9710)): kiểm `nguon.count("_doc_trust_claude") == 3` và `goi_doc == {"_probe_trust_claude", "_chay_preflight_claude"}` ⇒ §3.6 đúng khi cấm gọi trực tiếp (lưu ý cũng không được nhắc chuỗi này trong chú thích).
   - §3.2 bước 1 mâu thuẫn bước 3 với `exact_entry` (**F02**); §3.3 câu "sau khi cây tiến trình con đã chết" mạnh hơn bảo đảm thực tế của `_cho_cay_chet_truoc_bam` (**F07**).
3. **Mục 3 (Trust còn sót / dùng ké / gỡ nhầm trust người dùng):**
   - Gỡ nhầm trust người dùng tự cấp khi đua ở bước 5 (`PROOF1_RACE`) hoặc khi crash giữa bước 4 và bước 5 / giữa gỡ và xoá sổ (`PROOF2_CRASH_USER_TRUST_WIPED`) (**F01**).
   - Dùng ké trust tạm qua TOCTOU trên lượt không cờ (`PROOF3_TOCTOU_PIGGYBACK`), `OSError` fail-open (`PROOF7_SO_TRUST_TAM_FAIL_OPEN`), lệch `/`–`\` trong `_vuong_trust_tam` (`PROOF8_VUONG_SLASH_MISMATCH`), và mâu thuẫn §3.2 bước 1 (**F02**).
   - Gỡ nhầm trust của lượt đang sống trên POSIX khi `_khoa_danh_tinh` trả `None` (`PROOF4_LINUX_UNKNOWN_IS_FALSE`) (**F03**).
   - Trust tạm kẹt vĩnh viễn khi launcher bị giết trong `.claude.json.lock` (`PROOF6_STALE_LOCK_STUCK`) và xung đột `ECOMPROMISED` với `proper-lockfile` (**F04**).
   - Hai dạng khoá `/`–`\` trên Windows làm bước gỡ ra `config_invalid` + `rc=18` (`PROOF5_WIN_DUAL_SLASH`) (**F06**).
4. **Mục 4 (Mất dữ liệu và rò nội dung `~/.claude.json`):**
   - Mất dữ liệu: cửa sổ `proper-lockfile` chiếm lại khoá sau `stale` khiến launcher `rmdir` khoá của Claude Code hoặc ghi đè khi mất bảo vệ khoá (**F04**); khe giữa đọc lại bước 5 và `os.replace` đã được §7 thừa nhận; `doc(moi) != du` và `parse_constant=int` + `khong_trung` bảo vệ chống hỏng cấu trúc khi ghi.
   - Rò nội dung: `_LoiTrustTam` dùng `type(e).__name__` và `from None` (tốt), nhưng `<id>.bak` mồ côi khi chết trước lúc ghi `<id>.json` ở lại đĩa vĩnh viễn (**F01**), quyền `0700`/`0600` không được kiểm lại khi thư mục đã có sẵn hay trong A1–A7, và nhánh lỗi/ngoại lệ không có ca kiểm không rò nội dung trong A3/A4 (**F07**).
5. **Mục 5 (Độ phủ A1–A7 và chốt mục 3 chưa đo):**
   - A1, A2, A6 có `*Đỏ khi:*` rõ; A3, A4, A5, A7 thiếu điều kiện đỏ cụ thể ở nhiều vế (đặc biệt A4 "sổ khai đúng" mơ hồ với F19 `CLAUDE_CONFIG_DIR`).
   - Toàn bộ danh sách chốt mục 3 chưa có tiêu chí đo nằm ở **F07**; riêng `R1906_DOT_BIEN` chưa nối vào `DOT_BIEN` trong `nhap6.diff` và đột biến symlink `M11` sẽ làm đỏ `launcher-windows.yml` nằm ở **F05**.
6. **Mục 6 (ADR-0053, ADR-0055, Review Class, Windows M3, lý do không gắn nhãn `windows`):**
   - **ADR-0053 (`tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`):** đúng 1 dòng khớp regex nguyên byte (LF); `cat-file -e L:...` `rc=0`, `L^1:...` `rc=128`, `is-shallow=false`, `L` nằm trên `--first-parent origin/master` ⇒ **HỢP LỆ** (trần `sensitive`: ≤ 6 tệp / ≤ 450 dòng thêm).
   - **ADR-0055 (`tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`):** đúng 1 dòng khớp regex, 0 dòng `ADR-0052`; `cat-file -e L:...` `rc=0`, `L^1:...` `rc=128`, `L` nằm trên `--first-parent origin/master` ⇒ **HỢP LỆ**; tuy nhiên dòng 2 khai `tran_dung_som: ADR-0069` nên theo `ADR-0069` Q2 trần thấp hơn thắng (5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi Codex đặc tả/revision, 3 revision).
   - **Review Class:** đo bằng `ops/lease_publish.py` `_tinh_lop_tu_write_set` trên `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` ⇒ **`sensitive`**, khớp YAML `review_class: sensitive`.
   - **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
     1. Bước 1 (làn lưu trữ M8): không khớp (write set là mã `.claude/dev/**`).
     2. Bước 2 (`required`): **KHỚP VÀ DỪNG** — diff chạm `.claude/dev/**`, thêm `platform.system`/`encoding=`/`pathlib` trong `*.py`, và đặc tả khai `windows: required` ⇒ **`required`**.
   - **Lý do không gắn nhãn `windows` (dòng 108):**
     - Vế `ci.yml` **ĐÚNG về cơ chế:** `.claude/dev/launcher.py` thuộc `PHU_THUOC_PACKET_LOOP` ([ci_duong_nhanh.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/ci_duong_nhanh.py#L142)); gắn nhãn `windows` kéo `windows-latest` vào `gate-packet-loop-manh`, làm `needs.gate-packet-loop-manh.result` tổng hợp đỏ và kéo đỏ luôn check bắt buộc `gate-packet-loop (ubuntu-latest)` ([ci.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/ci.yml#L1200-L1234), [packet_loop_test_manh.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/packet_loop_test_manh.py#L145)).
     - Vế `launcher-windows.yml` **(tự chạy theo đường dẫn) SAI:** job `launcher` bị chặn bởi `if: github.event_name != 'pull_request' || contains(github.event.pull_request.labels.*.name, 'windows')` ([launcher-windows.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml#L51-L54)), nên không gắn nhãn `windows` thì phải gọi `workflow_dispatch` (`runner_set=windows-and-ubuntu`) (**F05**).
7. **Mục 7 (Cô lập `~/.claude.json` thật):**
   - Mọi phép thử đều chạy trong `tempfile.TemporaryDirectory()` ngoài workspace với `HOME`/`USERPROFILE`/`HOMEDRIVE`/`HOMEPATH` giả và `CLAUDE_CONFIG_DIR` đã xoá; không đọc, không in, không sửa `~/.claude.json` thật.

---

## Bảng lớp (ADR-0068)

| class_slug | finding_ids | trang_thai | muc_cao_nhat_con_mo |
|---|---|---|---|
| `go-nham-trust-nguoi-dung-do-so-chua-commit` | `F01` | `mo` | `P1` |
| `dung-ke-trust-tam-do-kiem-tra-khong-nguyen-tu` | `F02` | `mo` | `P1` |
| `xac-minh-song-chet-khong-an-toan-tren-nen` | `F03` | `mo` | `P1` |
| `khoa-claude-json-thieu-phuc-hoi-va-xung-dot-proper-lockfile` | `F04` | `mo` | `P1` |
| `sai-co-che-ci-windows-va-thieu-cap-nen-m3` | `F05` | `mo` | `P1` |
| `xung-dot-hai-dang-khoa-windows-va-troi-env-khi-go` | `F06` | `mo` | `P2` |
| `lo-hong-do-phu-nghiem-thu-chot-muc-3` | `F07` | `mo` | `P2` |

KET_LUAN: changes_requested
