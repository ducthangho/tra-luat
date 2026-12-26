Đã ghi và kiểm hợp lệ biên nhận `verdict_lop.v1` tại [ket-qua.json](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/runs/6a54facc/ket-qua.json) (`python -B .claude/dev/packet_loop.py kiem-verdict F:\tl-win\session_015GtxrcwtvqbW1WEeYUztCP\runs\6a54facc\ket-qua.json` ⇒ `rc=0`, `kiem-verdict HỢP LỆ: wp1906-pha2 dac_ta-1 ket_luan=changes_requested`).

- **HEAD đã review:** `5a0b727c8f171613cd0fd4227c04bca6a2a6897e` · **tree:** `b2714dd4b6d15170e7009c43eb30ed6568093941` · **cha (nền):** `61bb087cfd8093b0608a593950b44782b7f77bdc` · `git status --porcelain=v1 --untracked-files=all`: sạch (chỉ đọc).
- **Đặc tả:** [wp1906-pha2-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md) · **SHA-256:** `1bba71b8c02527a4f8eccb4279a92a9daa5155658d348353d0119174483a24a8`.
- **Bản vá đóng băng:** [tai-lieu.patch](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2/do/tai-lieu.patch) · **SHA-256:** `40a933afc0e2586ded51da06716aaeaece9ffec1061092a74967f057fd4c5b3b`.
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (Windows 11, Python 3.12, sandbox không mạng).

---

## Findings (lượt 1 — đã quét cả lớp)

### `F01` — Lớp `sai-co-che-trigger-nhan-windows` · Mức **P2**
- **Đường lỗi:** Cả [wp1906-pha2-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md#L54) (mục *Khác lời Issue ở một điểm*) lẫn bản vá [tai-lieu.patch](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2/do/tai-lieu.patch#L65-L67) (hunk `.claude/skills/work-packet/SKILL.md`, mục `PR chạm launcher, và dọn sau merge`) đều khẳng định sai rằng *"nhãn `windows` chỉ có tác dụng từ lần đẩy kế tiếp và kéo thêm nền Windows cho `ci.yml`"*.
- **Bằng chứng tự đo:**
  - [launcher-windows.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml#L32-L35) khai `pull_request: types: [opened, synchronize, reopened, labeled]`, `paths: ['.claude/dev/**']`, và [dòng 48–50](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/launcher-windows.yml#L48-L50) lọc `contains(github.event.pull_request.labels.*.name, 'windows')`. Vì có sự kiện `labeled`, gắn nhãn `windows` trên PR mở chạm `.claude/dev/**` **kích hoạt `launcher-windows.yml` ngay lập tức**, KHÔNG chờ "lần đẩy kế tiếp".
  - [ci.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/ci.yml#L11) khai `pull_request:` trần (mặc định chỉ `opened`, `synchronize`, `reopened`, không có `labeled`) và [dòng 83–88](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/ci.yml#L83-L88) dùng `contains(github.event.pull_request.labels.*.name, 'windows')` để thêm `windows-latest` vào `chuan-bi.outputs.os`. Do đó, chính `ci.yml` mới không nhận `labeled` mà chỉ kéo `windows-latest` từ `opened`/`synchronize`/`reopened` (xem lý do thật ở Pha 1 `7b44298:ops/specs/wp1906-r1.md`: kéo các mảnh `gate-packet-loop` đỏ sẵn trên Windows vào `ci.yml`).
- **Cách chữa theo lớp:** Sửa ĐỒNG THỜI cả mục 2 đặc tả và hunk `.claude/skills/work-packet/SKILL.md` trong bản vá (cập nhật lại SHA-256 bản vá): nói đúng cơ chế hai workflow (`labeled` kích hoạt `launcher-windows.yml` ngay; tránh gắn nhãn `windows` vì nhãn kéo thêm `windows-latest` vào `ci.yml` ở các lượt `opened`/`synchronize`/`reopened`, nên dùng `workflow_dispatch` trên `launcher-windows.yml` với `ref="$BRANCH"` và đối chiếu đúng head `H`).

### `F02` — Lớp `sai-thu-tu-hau-merge-adr0070` · Mức **P2**
- **Đường lỗi:** [wp1906-pha2-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md#L70) ghi: *"Sau merge: bản ghi M8, rút hạn lease, dọn hai đợt theo `ADR-0070`, biên nhận D10, rồi đóng Issue #1906."* — đảo ngược `nha_lease` lên **trước** `don_rac_dot_1` và bỏ sót bước `kiem-dong-wp` trước khi đóng Issue. (Quét cả bản vá: hunk `.claude/skills/work-packet/SKILL.md` chỉ trỏ `ADR-0070 (D1, D10)` và `land-packets`, không đảo thứ tự.)
- **Bằng chứng tự đo:** [0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md#L16-L18) (D1) quy định thứ tự bắt buộc: `bang_chung_hau_merge → ghi_so (bản ghi M8) → don_rac_dot_1 → nha_lease → don_rac_dot_2 → biên nhận D10 → kiem-dong-wp → dong_wp`; khớp [0060-dieu-kien-merge-va-moc-ready.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#L156-L159) (M7) và [land-packets/SKILL.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/skills/land-packets/SKILL.md#L72-L79).
- **Cách chữa theo lớp:** Viết lại đúng chuỗi hậu merge theo `ADR-0070` D1 trong đặc tả (`bản ghi M8 → dọn đợt 1 → rút hạn lease → dọn đợt 2 → biên nhận D10 → kiem-dong-wp → đóng Issue #1906`) và rà mọi câu nhắc hậu merge trong đặc tả/bản vá.

### `F03` — Lớp `lo-hong-cho-lease-va-phu-thuoc-wp1865` · Mức **P2**
- **Đường lỗi:** Luật chờ ở [wp1906-pha2-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md#L16) (`depends_on: [wp1906 r1, wp1865 r3]`) và [mục 1](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md#L37) (*"Chỉ cấp lease Pha 2 sau khi `ai-dang-giu` trả 0 người giữ cho cả ba tệp"*) **chưa đủ** để loại trừ hai người cùng ghi `docs/GOI_AGENT_DA_NEN.md` và tự mâu thuẫn với `depends_on`.
- **Bằng chứng tự đo:**
  1. Trong [ops/lease_publish.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/lease_publish.py#L2545-L2555) (`_ten_nhanh_may_chu` và `_quet_lease_toan_kho`), `ai-dang-giu` chỉ đối chiếu **tên nhánh** (`set[str]`) từ `ls-remote --heads origin`, KHÔNG đối chiếu SHA của `refs/remotes/origin/*`; nếu không `git fetch origin '+refs/heads/*:refs/remotes/origin/*'` (và cập nhật nhánh cục bộ — chạy thử trên repo này `ai-dang-giu` thoát `rc=12` vì `master` tụt sau `origin/master` 0/56) ngay trước khi quét thì có thể đọc blob lease cũ trên nhánh `ops/**` đã có sẵn.
  2. `wp1865-r3-g1-claude` (`8c77079:ops/leases/wp1865-r3-g1-claude.yaml`) giữ `docs/GOI_AGENT_DA_NEN.md` tới `2026-12-27T01:31:43Z`. `ai-dang-giu` cũng trả `0` khi lease hết hạn tự nhiên dù `wp1865 r3` chưa land/chưa đóng — trái với `depends_on: [wp1906 r1, wp1865 r3]` theo [PROTOCOL_DA_PHIEN.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/PROTOCOL_DA_PHIEN.md#L478) §5 (*"Packet có dependency chỉ chạy sau predecessor đã integrated"*).
  3. [ops/lease_publish.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/lease_publish.py#L1353) (`kiem`/`kiem_github`) và [ops-publish-lease.yml](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.github/workflows/ops-publish-lease.yml) không kiểm giao `write_set` toàn kho lúc đăng (`ADR-0068` nợ `INV-02-TIEN-KIEM-CAP-LEASE-KHONG-CLOSURE`), nên `ai-dang-giu == 0` trước khi đẩy một mình không đóng cửa sổ TOCTOU nếu hai bên đăng song song.
- **Cách chữa theo lớp:** Chốt rõ điều kiện tiền đề ở YAML + mục 1: (1) thống nhất `depends_on` (đòi `wp1865 r3` đã land/đóng + đã rút hạn lease, HOẶC bỏ `wp1865 r3` khỏi `depends_on` nếu chỉ chờ hết giữ lease vì bản vá áp sạch cả trước lẫn sau `wp1865 r3`), (2) bắt buộc `git fetch origin '+refs/heads/*:refs/remotes/origin/*'` và đồng bộ nhánh cục bộ ngay trước `ai-dang-giu` trên cả ba tệp, và (3) kiểm lại `ai-dang-giu` sau khi `ops-publish-lease.yml` đăng xong để xác nhận Pha 2 là người giữ duy nhất trước khi bắt đầu thi công.

### `F04` — Lớp `thieu-cach-ly-userprofile-va-rang-buoc-nghiem-thu` · Mức **P2**
- **Đường lỗi:** Tiêu chí **A3** ở [wp1906-pha2-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md#L66) chỉ nêu *"Với `HOME` giả, `claude` giả và clone sạch ... Mẫu PowerShell: đối chiếu từng cờ với mẫu Bash, và chạy thật nếu có `pwsh`. Đỏ khi: thiếu cờ hoặc còn trust."*
- **Bằng chứng tự đo:**
  - Đo trực tiếp trên Windows (Python 3.12): đặt `HOME=C:/fake_home_only` mà không ghi đè `USERPROFILE` ⇒ `Path.home()` **bỏ qua `HOME`** và vẫn trỏ về `%USERPROFILE%` thật (`uses_fake_home = False`).
  - Trong [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L1835), `_doc_trust_claude:1835`, `_co_so_trust:1966`, `_TrustTam.cap:2067` và `lenh_don_trust_tam:2133` đều gọi `Path.home()`. Thực thi đúng chữ A3 trên Windows có `pwsh` mà chỉ đặt `HOME` giả sẽ đọc/ghi trực tiếp `~/.claude.json` thật của người dùng.
  - Ngoài ra, vế `*Đỏ khi:*` của A3 bỏ sót `rc != 0` của `run`/`don-trust-tam`, `tam_trust_da_them`/`tam_trust_da_go != true`, `prompt_kin_hoan_toan != true`, và lỗi truyền `'--'`/`{PROMPT_FILE}`.
- **Cách chữa theo lớp:** Bắt buộc A3 cô lập **cả `HOME` lẫn `USERPROFILE`** (và gỡ `CLAUDE_CONFIG_DIR`/`ANTHROPIC_BASE_URL`, cấm đụng `~/.claude.json` thật) cho mọi phép đo Bash/PowerShell, đồng thời siết đủ điều kiện `*Đỏ khi:*` cho toàn bộ nhóm A3–A5.

### `F05` — Lớp `thieu-cach-ly-userprofile-va-rang-buoc-nghiem-thu` · Mức **P3**
- **Đường lỗi:** Tiêu chí **A4** và **A5** ở [wp1906-pha2-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md#L67-L68) còn mơ hồ cách khớp tên mục và thiếu mệnh đề `*Đỏ khi:*` tường minh ở A5 (`soan-spec` L3).
- **Bằng chứng tự đo:**
  - Đo trên bản sao sau `git apply tai-lieu.patch`: 4/5 tên mục mà bản vá trỏ là tiền tố rút gọn, không khớp nguyên văn tiêu đề (`exact=[]`, chỉ khớp tiền tố): `Bắt buộc: phóng agent qua launcher` (gốc: `Bắt buộc: phóng agent qua launcher (chủ kho, 24-12-2026, #1906)`), `Hợp đồng \`launcher run\`` (gốc: `Hợp đồng \`launcher run\` và kiểm kê caller (Đơn vị 3c)`), `Trust tạm cho Claude` (gốc: `Trust tạm cho Claude: \`--tam-trust-claude\` (#1906)`), `Dọn hậu merge` (gốc: `Dọn hậu merge (\`ADR-0070\` D1, D4, D10)`). Chỉ `PR chạm launcher, và dọn sau merge` khớp nguyên văn. Nếu A4 kiểm khớp nguyên văn sẽ đỏ oan trên chính bản vá.
  - A5 không có mục `*Đỏ khi:*` tường minh (khác A1–A4) và ghi tắt *"theo `ADR-0060` M3 bước 3"* mà không nêu bước 1 và bước 2 không khớp trước đó.
- **Cách chữa theo lớp:** Nói rõ trong A4 phép khớp tiền tố duy nhất (hoặc ghi tên mục đầy đủ), bổ sung `*Đỏ khi:*` cho A5 và nêu đủ thứ tự M3 bước 1 → 2 → 3.

### `F06` — Lớp `mo-ta-hoat-dong-launcher-rong-hon-ma` · Mức **P3**
- **Đường lỗi:** Ba câu trong hunk `docs/GOI_AGENT_DA_NEN.md` mục *Trust tạm cho Claude* của [tai-lieu.patch](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2/do/tai-lieu.patch#L120-L135) diễn đạt rộng hơn hoặc hơi vênh so với mã [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py) và ca `r1906_*` của [launcher_test.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher_test.py#L10111-L10220):
  1. Gạch đầu dòng 5: *"mọi lượt Claude trên workspace ấy bị chặn mã 15 cho tới khi dọn. Lượt có cờ kế tiếp tự dọn sổ của launcher đã chết ... (0 là sạch; 18 là còn, kèm đường dẫn từng sổ). Đừng xoá sổ hay sửa cấu hình bằng tay."*
  2. Gạch đầu dòng 1: *"lý do một dòng"* (chưa nêu *khác rỗng, in được*).
  3. Gạch đầu dòng 3: *"Lượt sạch là `tam_trust_da_go: true`, hoặc `tam_trust_da_them: false` khi trust có sẵn."*
- **Bằng chứng tự đo:**
  - Trong [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L2041-L2074): khi launcher chết để lại sổ hợp lệ, chỉ lượt Claude **không cờ** bị chặn `15` (`_chan_dung_ke_trust`); lượt **có cờ** kế tiếp tự dọn sổ chết rồi chạy `rc=0` (`r1906_phuc_hoi` ca `tiep`). Ngược lại, sổ **hỏng** (`so is None`) chặn lượt Claude trên **mọi** workspace (`_chan_neu_vuong:2042`), không chỉ *"workspace ấy"*.
  - [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py#L2136-L2138): khi `don-trust-tam` trả `18`, chính CLI in `CON SOT : <p> (...: tu xem roi xoa tep nay)`, và khi `~/.claude.json.tl-tam-trust` là tệp/symlink thì trả `18` với `so con lai: []` (`r1906_phuc_hoi:10217-10218`); câu *"Đừng xoá sổ hay sửa cấu hình bằng tay"* không phân biệt trường hợp `rc=18` cần người kiểm tra.
  - `_voi_trust_tam:2119` đòi `ly_do.strip()` và `ly_do.isprintable()` (chặn cả chuỗi toàn khoảng trắng và tab, `r1906_tu_choi`).
  - `tam_trust_da_them: false` cũng xuất hiện khi lượt bị chặn tại probe (`explicit_false`, `custom_profile`, `config_missing`… với `trang_thai: hong`, `rc=15` ở `r1906_tu_choi`).
- **Cách chữa theo lớp:** Chỉnh lại ba gạch đầu dòng trong hunk `docs/GOI_AGENT_DA_NEN.md` của `tai-lieu.patch` cho khớp khít hành vi `launcher.py` (nêu rõ lượt không cờ bị chặn 15 còn lượt có cờ tự dọn sổ chết, sổ hỏng chặn mọi workspace, `rc=18` cần người xem theo đường dẫn in ra; lý do khác rỗng, một dòng, in được; lượt sạch là `trang_thai: xong` kèm `tam_trust_da_go: true` hoặc `tam_trust_da_them: false` khi trust có sẵn).

### `F07` — Lớp `thieu-nhan-e3-cho-diem-lech-issue` · Mức **P3**
- **Đường lỗi:** Mục 2 (*Khác lời Issue ở một điểm*) của [wp1906-pha2-r1.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/ops/specs/wp1906-pha2-r1.md#L54) xin chủ kho duyệt biến điểm khác Issue #1906 thành hướng dẫn chung (*"duyệt đặc tả này là duyệt nó thành hướng dẫn chung"*) nhưng không gắn mã **E3** và không nêu hệ quả không được tự đóng băng theo `ADR-0067` QĐ2.
- **Bằng chứng tự đo:** [0067-danh-sach-dong-va-uy-quyen-thuong-truc.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md#L37-L39) (QĐ2) quy định đặc tả đảo quyết định chủ kho (E3) phải chờ chủ kho duyệt băm; [soan-spec/SKILL.md](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/skills/soan-spec/SKILL.md#L131) (L7) yêu cầu mọi câu hỏi/chờ chủ kho trong đặc tả mang mã E (so Pha 1 `7b44298:ops/specs/wp1906-r1.md:124` có ghi tường minh `(E3)`).
- **Cách chữa theo lớp:** Gắn nhãn **E3** trực tiếp cho điểm lệch Issue ở mục 2 và nối vào mục 5 `luat_dung`, nêu rõ đặc tả cần chủ kho duyệt băm trước khi đóng băng.

---

## Bằng chứng tự đo theo từng mục 1 tới 7 (và mục 8)

1. **Mục 1 (Băm, HEAD, toàn văn):**
   - `git rev-parse HEAD` = `5a0b727c8f171613cd0fd4227c04bca6a2a6897e`, `HEAD^{tree}` = `b2714dd4b6d15170e7009c43eb30ed6568093941`, `HEAD~1` = `61bb087cfd8093b0608a593950b44782b7f77bdc`.
   - `sha256(ops/specs/wp1906-pha2-r1.md)` = `1bba71b8c02527a4f8eccb4279a92a9daa5155658d348353d0119174483a24a8` (86 dòng — khớp).
   - `sha256(ops/specs/wp1906-pha2/do/tai-lieu.patch)` = `40a933afc0e2586ded51da06716aaeaece9ffec1061092a74967f057fd4c5b3b` (160 dòng — khớp).
   - Đã đọc toàn văn cả hai tệp.
2. **Mục 2 (Đối chiếu từng câu bản vá với [launcher.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher.py) và `r1906_*` trong [launcher_test.py](file:///F:/tl-win/session_015GtxrcwtvqbW1WEeYUztCP/repo/.claude/dev/launcher_test.py#L10111-L10234)):**
   - Khớp đúng mã: tên cờ (`--tam-trust-claude`, `don-trust-tam`, `--expected-repo`, `--expected-root-commit`, `--expected-head`, `--require-clean`, `--prompt-file`, `--expected-prompt-sha256`, `--bo-qua-probe`, `--agent khong`), mã thoát 13–18 (`MA_CHUA_XAC_THUC=13` tới `MA_TRUST_TAM_CHUA_GO=18`), đủ 8 giá trị `TRANG_THAI_KET_THUC`, bốn khoá `tam_trust_*`, thư mục sổ `~/.claude.json.tl-tam-trust/`, hành vi `--bo-qua-probe` không vượt được chốt trust (`lenh_run:3407-3410`), giữ trust người dùng đã đặt (`exact_entry`), mã 18 chỉ ghi đè khi `trang_thai == "xong"` và giữ `ma_thoat` của con (`lenh_run:3848-3849`), các trạng thái khác giữ mã cũ.
   - Ba điểm diễn đạt rộng/vênh so với mã ⇒ **`F06` (P3)**.
3. **Mục 3 (Áp bản vá vào bản sao tạm của nền `61bb087`, số dòng, `doctrine-scan`, liên kết & tên mục):**
   - Dựng bản sao tạm từ `git archive 61bb087` trong `tempfile.TemporaryDirectory()` ngoài workspace: `git apply --check` `rc=0`, `git apply` `rc=0`, `git diff --check` `rc=0`.
   - `git diff --numstat`: `.agents/skills/work-packet/SKILL.md` (`21/0`), `.claude/skills/work-packet/SKILL.md` (`30/0`), `docs/GOI_AGENT_DA_NEN.md` (`47/1`) ⇒ tổng **3 tệp, +98, -1** (khớp đặc tả).
   - Thử tương thích `wp1865 r3`: áp `29b1e2a5e7e2cde029586903579d9bdf5b8040ec:ops/specs/wp1865/do/tai-lieu.patch` lên `61bb087` (`rc=0`), rồi `git apply --check tai-lieu.patch` ⇒ `rc=0`.
   - `python -B .claude/dev/packet_loop.py doctrine-scan --root <bản sao>` ⇒ `rc=0` (`sạch — đã quét 19 tệp, 0 chỗ chép doctrine`, tự quét cả `.claude/skills/**/*.md` và `.agents/skills/**/*.md`).
   - Liên kết tương đối mới: cả 3 tệp đích đều tồn tại (`docs/GOI_AGENT_DA_NEN.md`, `.claude/skills/work-packet/SKILL.md`, `.claude/skills/land-packets/SKILL.md`). Tên mục: 1/5 khớp nguyên văn, 4/5 khớp tiền tố duy nhất ⇒ ghi ở **`F05` (P3)**.
4. **Mục 4 (Chạy thật mẫu PowerShell và tương đương Bash với `HOME`/`USERPROFILE` giả + `claude` giả; đối chiếu cờ):**
   - Chạy đúng mẫu PowerShell của `.agents/skills/work-packet/SKILL.md` trên Windows (`pwsh 7.6.11`, `HOME` + `USERPROFILE` giả, `claude.cmd` giả, gỡ `CLAUDE_CONFIG_DIR`/`ANTHROPIC_BASE_URL`): `run` `rc=0`, `trang_thai='xong'`, `ma_thoat=0`, `prompt_kin_hoan_toan=True`, `tam_trust_da_them=True`, `tam_trust_da_go=True`, `tam_trust_preflight_sau='entry_missing'`, `agent_suy_ra='claude'`; trong lúc chạy `claude` giả thấy `hasTrustDialogAccepted: true` cho clone và `{PROMPT_FILE}` đã thay bằng `prompt.snapshot`; sau lượt `.claude.json` giả bằng nguyên dữ liệu ban đầu, không còn `.claude.json.tl-tam-trust`, `don-trust-tam` `rc=0` (`KET LUAN : con 0 trust tam`).
   - Đo truyền `'--'` và `'{PROMPT_FILE}'` trong `@RunArgs`: cả `pwsh 7.6.11` lẫn `powershell 5.1.26100.9711` đều giữ nguyên `['run', '--workspace', 'C:\\tmp\\w', '--', 'claude', '-p', 'Doc tep {PROMPT_FILE} va thuc hien dung theo do.']` (`rc=0`).
   - Chạy tương đương mẫu Bash (có dấu tiếng Việt): `run` `rc=0`, `don-trust-tam` `rc=0`, kết quả `run.json` và khôi phục `.claude.json` giả giống hệt. Đối chiếu cờ PowerShell ↔ Bash: khớp 1-1 đủ 10 cờ, `--`, `claude -p`, `{PROMPT_FILE}` và `don-trust-tam`.
5. **Mục 5 (Đối chiếu Issue #1906, PROTOCOL, ADR-0060 M3/M9, ADR-0070 D1/D10, `land-packets/SKILL.md`):**
   - **Phần chưa đo được:** không đọc trực tiếp được nội dung Issue #1906 trên GitHub do sandbox không có mạng (`KHÔNG ĐO ĐƯỢC` trực tiếp từ API); đã đối chiếu gián tiếp qua đặc tả Pha 1 `7b44298:ops/specs/wp1906-r1.md` (ghi phạm vi Pha 2 gồm hai `work-packet/SKILL.md`, `docs/GOI_AGENT_DA_NEN.md`, bảng mã thoát và nhãn `windows`).
   - Mâu thuẫn thực tế CI về nhãn `windows` trên `launcher-windows.yml` vs `ci.yml` ⇒ **`F01` (P2)**.
   - Mâu thuẫn thứ tự hậu merge với `ADR-0070` D1 / `ADR-0060` M7 & M11 ⇒ **`F02` (P2)**.
   - Thiếu nhãn E3 cho điểm khác Issue #1906 ⇒ **`F07` (P3)**.
   - Không có câu chép doctrine (xác nhận bởi `doctrine-scan` `rc=0`).
6. **Mục 6 (A1–A5 và luật chờ lease `wp1865 r3`):**
   - A1, A2 có phép đo làm đỏ rõ ràng; A3 thiếu cô lập `USERPROFILE` trên Windows (nguy cơ sửa `~/.claude.json` thật) và thiếu vế đỏ ⇒ **`F04` (P2)**; A4/A5 còn lỏng phép khớp tên mục và thiếu `*Đỏ khi:*` tường minh ở A5 ⇒ **`F05` (P3)**.
   - Luật chờ lease `wp1865 r3` chưa đủ ngăn hai người ghi `docs/GOI_AGENT_DA_NEN.md` và vênh với `depends_on` ⇒ **`F03` (P2)**.
7. **Mục 7 (ADR-0053, ADR-0055, Review Class, Windows M3, M9):**
   - `is-shallow-repository = false`.
   - `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`: đúng 1 dòng, 0 dòng `ADR-0052`; `cat-file -e L:docs/adr/0055-...` `rc=0`, `L^1:...` `rc=128`, `L` thuộc `--first-parent origin/master` (trên ref cục bộ, chưa fetch mạng) ⇒ **HỢP LỆ**; đi cùng `tran_dung_som: ADR-0069` nên trần thấp hơn của `ADR-0069` Q2 thắng (5 vòng review mã, 5 lời gọi Codex mã, 2 lời gọi Codex đặc tả/revision, 3 revision).
   - `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: đúng 1 dòng; `cat-file -e L:docs/adr/0053-...` `rc=0`, `L^1:...` `rc=128`, `L` thuộc `--first-parent origin/master` ⇒ **HỢP LỆ** (trần ≤ 6 tệp / ≤ 450 dòng thêm; thực tế 3 tệp / +98 dòng thêm).
   - **Review Class:** đo bằng `ops/lease_publish.py` `_tinh_lop_tu_write_set(['.claude/skills/work-packet/SKILL.md', '.agents/skills/work-packet/SKILL.md', 'docs/GOI_AGENT_DA_NEN.md'])` ⇒ **`sensitive`** (khớp `review_class: sensitive`).
   - **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
     1. Bước 1 (làn lưu trữ M8): không khớp (3 tệp ngoài `ops/reviews/**`, `ops/land/**`).
     2. Bước 2 (`required`): không khớp (không chạm `*.ps1/*.cmd/*.bat/*.sh`, `scripts/deploy-*`, `.claude/dev/**`, `.github/workflows/**`; không sửa tệp mã; đặc tả khai `windows: not_required`).
     3. Bước 3 (`not_required`): **KHỚP VÀ DỪNG** — mọi tệp của diff đều là `*.md` ⇒ **`windows: not_required`**.
   - **M9 (`full_mutant_audit`):** không chạm `.claude/dev/**`, `ops/**/*.py`, `.github/workflows/**` ⇒ **`not_required`**.
8. **Mục 8 (Cô lập cấu hình thật & chỉ đọc):** Mọi phép thử đặt trong `tempfile.TemporaryDirectory()` ngoài workspace với `HOME`/`USERPROFILE` giả; không đọc, không in, không sửa `~/.claude.json` thật; workspace giữ nguyên sạch.

---

## Bảng lớp (ADR-0068)

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` |
|---|---|---|---|
| `sai-co-che-trigger-nhan-windows` | `["F01"]` | `mo` | `P2` |
| `sai-thu-tu-hau-merge-adr0070` | `["F02"]` | `mo` | `P2` |
| `lo-hong-cho-lease-va-phu-thuoc-wp1865` | `["F03"]` | `mo` | `P2` |
| `thieu-cach-ly-userprofile-va-rang-buoc-nghiem-thu` | `["F04", "F05"]` | `mo` | `P2` |
| `mo-ta-hoat-dong-launcher-rong-hon-ma` | `["F06"]` | `mo` | `P3` |
| `thieu-nhan-e3-cho-diem-lech-issue` | `["F07"]` | `mo` | `P3` |

KET_LUAN: changes_requested
