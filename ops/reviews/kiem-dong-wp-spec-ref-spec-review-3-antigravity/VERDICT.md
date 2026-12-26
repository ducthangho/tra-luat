# VERDICT — #1985 · REVIEW ĐẶC TẢ r1 · lượt 3

**Đề nghị chưa đóng băng đặc tả.** Lượt 3 đã **đóng hẳn 2/5 lớp** (`spec-ref-source-semantics`, `baseline-population-evidence`), nhưng còn **2 P2 và 2 P3 mở** thuộc **3 lớp lặp lần 3/3** (`|F|/|U| = 2/5 = 40%`). Chưa đạt ngưỡng approve của `ADR-0060` M1 (`0` P0/P1/P2 mở). Đồng thời đã chạm checkpoint `xet_lai_cach_lam` (`ADR-0068` Q1.7, `ADR-0069` Q4.2) và điều kiện dừng cứng hai chuyển tiếp liên tiếp `< 50%` (`ADR-0069` Q4.4: `0%` → `40%`).

## 1. Định danh và phạm vi

| Trường | Giá trị tự đo |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `729a833f5a5ddc1f376b31df73af34a77c6ca402` |
| Tree | `2f14a7ab628f067c1c13484c5d84ab1b50635d92` |
| Cha trực tiếp (lượt 2) | `e8ce1a747098e16bcb255c7dc319420faa3c58c3` |
| Commit hồ sơ lượt 1–2 (không review) | `887b1a125d56676979f2014b506514b3b3357a61` (chỉ thêm 2 tệp `VERDICT.md`, 273 dòng) |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Đối tượng | [kiem-dong-wp-spec-ref-r1.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/specs/kiem-dong-wp-spec-ref-r1.md), r1, `nhap`, chưa có mã triển khai |
| `spec_sha256` / kích thước / EOL | `9a4e1afd70242ae48626a38ccc4dcf8930cecc0242a44e09b445bcc4416fa9fd` / `14684` byte / LF thuần (`crlf: 0, cr: 0`) |
| Diff `e8ce1a7..729a833` | `63	31	ops/specs/kiem-dong-wp-spec-ref-r1.md` |
| Diff `208b803..729a833` | `149	0	ops/specs/kiem-dong-wp-spec-ref-r1.md` |
| Provider / surface / transport | `google_antigravity` / `antigravity_cli` / `machine/local` |
| Model / họ model | Gemini Helium (XHigh) / họ `gemini` |
| Môi trường | Windows, `pwsh`, Python 3.12, `git version 2.56.0.windows.4`, sandbox read-only |

`git diff --check e8ce1a7 729a833` và `208b803 729a833` đều rc 0, không lỗi khoảng trắng; `git status --porcelain=v1 --untracked-files=all --ignored=matching` sạch trước và sau. Không sửa tệp nào trong kho (script phản chứng đặt trong thư mục scratch ngoài repo).

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC (lượt 2: `e8ce1a7`, Antigravity)

| ID lượt 2 | class_slug | Mức lượt 2 | Nhãn lượt 3 | Mức còn mở | Bằng chứng tự đo tại `729a833` |
|---|---|---|---|---|---|
| F01 | `spec-ref-source-semantics` | P2 | **ĐÃ VÁ THẬT** | — | Q1.5 (dòng 61–66) đã ghi đủ gitlink `160000`, `hơn một mục`, `git cat-file blob <oid blob>`, và câu in đậm: *"Mọi lệnh git ở bước 3 và 5 trả rc ngoài tập đã nêu (kể cả rc âm do timeout của `_git_do`) ⇒ `KHÔNG ĐO ĐƯỢC`; cấm băm `stdout` của một lệnh hỏng"*. Khớp [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L134) (`git()`), [:338](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L338) (`doc_blob`), [:370](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L370) (`doc_dac_ta`) và [packet_loop.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop.py#L2614) (`_git_do`). |
| F02 | `spec-ref-source-semantics` | — (`ĐÃ VÁ THẬT` từ lượt 2) | **ĐÃ VÁ THẬT** | — | Q1 (dòng 49–68) giữ đúng ngoại lệ vắng khoá `spec_ref`, thứ tự 1→2→3→4→5, `strip()` + `_duong_sach`, kiểu chuỗi `spec_ref`, `spec_sha256_required` vắng đạt / `null` ⇒ `spec_hash_lech`. Đã đối chứng trực tiếp toàn ma trận trên `KD.doc_dac_ta`. |
| F03 | `spec-ref-acceptance-coverage` | P2 | **VÁ HỜ** | **P3** | Đã bổ sung đủ 7 mục lượt 2 đòi (`N2d`, `N2e`, `N3b`, `N5e`, `N5f`, `N5g`, `N5i`, `N5j`), nhưng còn 2 kẽ hở nhỏ (riêng `\` của `N5g` giữ ở `F07`): (1) **`N5f`** (dòng 117) chỉ ghi `ls-tree trả rc 128` mà không đòi `stdout` chứa dòng mục `100644 blob` hợp lệ — nếu mock trả `(128, b"")`, đột biến quên kiểm `rc` của `ls-tree` vẫn rơi về `len(muc) == 0` ⇒ `KHÔNG ĐO ĐƯỢC` (**sống**); (2) **`N5i`** (dòng 120) ghi đột biến *"đảo bất kỳ hai bước liền kề"* nhưng cặp (1, 2) đều trả `KHÔNG ĐO ĐƯỢC` không phân biệt mã con nên không bắt được (chỉ bắt 2↔3, 3↔4, 4↔5). |
| F04 | `acceptance-observation` | P3 | **VÁ SINH LỖI MỚI** | **P3** | 4 điểm gốc của lượt 2 đã vá xong: tách kênh `stdout`/`stderr` (dòng 94–97), thêm `N6b` kiểm cả `THIẾU D4 spec_ref:` + `spec_ref_sai` + không `MIỄN D4` (dòng 122), ghi đủ 5 tham số `doc_dac_ta(root, ls, lease_oid, h, master)` ở `N7` (dòng 123), sửa `N8` thành đa tập `(code, filename, message)` (dòng 124). **Lỗi mới sinh từ bản vá `N7`:** mở rộng `N7` từ `N1–N5` sang `mọi lease của N1–N5j` kéo theo hai ca tiêm lỗi **`N2d`** (`check-ref-format` rc 128) và **`N5f`** (`ls-tree` rc 128, `cat-file blob` rc âm) vốn chỉ thay `packet_loop._git_do`, trong khi `doc_dac_ta` gọi [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L134) (`git()`). Không tiêm lỗi tương ứng vào `KD.git()` (hoặc loại `N2d`/`N5f` khỏi ma trận lease) thì giữ patch `_git_do` sẽ **đỏ oan** (`bytes` vs `KHÔNG ĐO ĐƯỢC`), còn bỏ patch thì `N2d`/`N5f` chỉ lặp `N3` và không đối chiếu nhánh lỗi git. |
| F05 | `windows-m3-evidence` | P2 | **VÁ HỜ** | **P2** | `N9 chi tiết` (dòng 129–134) đã nêu 1 lệnh/1 máy Windows, bảng từng ID (không lấy dòng `N/N`), thiếu lượt/bảng/lỗi dựng/0 ca ⇒ không xanh, tập đỏ ứng viên ⊆ nền, ca đỏ trong write set ⇒ dừng chủ kho quyết, cộng thêm vào Windows CI và hồ sơ theo M4. Tuy nhiên câu *"hay bất kỳ ca nào **được chạy trên Linux** mà trên Windows ở trạng thái `BỎ QUA`/`not_run` ở ứng viên nhưng không ở nền"* làm **lỏng** nguyên văn `ADR-0060` M3(a): (1) **bỏ lọt ca chỉ chạy Windows** (`WINDOWS_ONLY` `pwsh` tại [:9287](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop_test.py#L9287), `kernel32` tại [:19070](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop_test.py#L19070)); (2) **bỏ lọt ca bắt buộc bị `BỎ QUA`/`not_run` ở cả nền lẫn ứng viên**; (3) **làm hở ca mới `N1–N7`** (không tồn tại ở nền nên mệnh đề *"không ở nền"* mơ hồ — lượt 2 vốn còn cấm rõ `N1–N7` không được `BỎ QUA`/`not_run`). |
| F06 | `baseline-population-evidence` | P3 | **ĐÃ VÁ THẬT** | — | Mục 1 (dòng 33–45) đã ghi rõ tập ref, lệnh `git fetch`, glob blob, bộ đọc, bảng 3 snapshot khớp đúng số liệu lượt 1 (`1110/1205`, `598/361/80`, `46` lỗi đọc) và lượt 2 (`1639/1558`, regex `853/425/100`, `doc_yaml` `878/429/102`, `90` lỗi đọc), gọi đúng là thống kê blob lịch sử và đặt số packet bị chặn = `KHÔNG ĐO ĐƯỢC`. Q4 (dòng 74) đã bỏ con số trần `425`. (Phép đếm nền trên clone hiện tại: `1645` ref, `1560` blob lease phân biệt — biến thiên nhỏ do ref không đóng băng.) |
| F07 | `spec-ref-acceptance-coverage` | P2 | **VÁ HỜ** | **P2** | Đã sửa nhãn đếm `(bảy ca)` khớp 7 đầu vào liệt kê ở `N5g`. Tuy nhiên câu dòng 99–101 và 118 lại bắt dựng **`tên chứa \`** *"bằng `git mktree -z` (tên literal, kể cả `\`, ...)"* thay vì tách Windows/POSIX như đề xuất lượt 2. Tự đo trên Windows (`git version 2.56.0.windows.4`): `git mktree -z` dựng được commit `c_bs` chứa mục literal `a\b.md`, nhưng `git --literal-pathspecs ls-tree -z c_bs -- a\b.md` trả **`(0, b'')`** ⇒ bỏ chốt `"\\" not in p` vẫn rơi về `KHÔNG ĐO ĐƯỢC`, **đột biến SỐNG trên Windows** (đúng nền `windows: required`). Ngược lại, `ops\specs\s.md` trỏ cây `ops/specs/s.md` trả `(0, b'100644 blob 06b29d...\tops/specs/s.md\x00')` (giết được đột biến trên Windows). 6 ca còn lại của `N5g` (`ops/../ops/specs/s.md`, `ops/specs/./s.md`, `ops/specs//s.md`, `' s.md'`, `'a\x01b.md'`, `'a\x85b.md'`) đều trả blob thật trên Windows. |
| F08 | `spec-ref-source-semantics` | P3 | **ĐÃ VÁ THẬT** | — | Q1.1 (dòng 53–54) đã ghi rõ ``type(v) is str` và `re.fullmatch(r"[0-9a-f]{64}", v)` `` (khớp `_khop` tại [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L68)) và bổ sung `N5h` (dòng 119) cho chữ hoa và `\n` cuối. |

**Tín hiệu hội tụ (`ADR-0068` Q1.6, `ADR-0069` Q4.4, `PROTOCOL §12`):**
- Chuyển tiếp 1 (lượt 1 → 2): `|F|/|U| = 0/5 (0%)` `< 50%`.
- Chuyển tiếp 2 (lượt 2 → 3): `|F|/|U| = 2/5 (40%)` `< 50%` (đóng `spec-ref-source-semantics` và `baseline-population-evidence`; mở `spec-ref-acceptance-coverage`, `acceptance-observation`, `windows-m3-evidence`).

## 3. Bảng finding còn mở / lỗi mới do bản vá

Không sinh ID finding mới tách riêng (mọi finding mở đều giữ nguyên ID và `class_slug` theo `ADR-0068` Q1.1 và `ADR-0069` Q5; lỗi mới phát sinh ở `N7` nằm trên `F04` với nhãn `VÁ SINH LỖI MỚI`). Số dòng thuộc [kiem-dong-wp-spec-ref-r1.md](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/specs/kiem-dong-wp-spec-ref-r1.md) tại `729a833`.

| ID | class_slug | Mức | Chỗ | Bằng chứng tự đo | Đề xuất sửa |
|---|---|---|---|---|---|
| F07 | `spec-ref-acceptance-coverage` | **P2** | dòng 99–101, 118 (`N5g`) | Tự đo với `git version 2.56.0.windows.4`: `c_bs` tạo bằng `git mktree -z` chứa literal `a\b.md` ⇒ `git --literal-pathspecs ls-tree -z c_bs -- a\b.md` trả `(0, b'')` (**đột biến bỏ `"\\" not in p` SỐNG trên Windows**); `c_ok` chứa `ops/specs/s.md` ⇒ `ls-tree -z c_ok -- ops\specs\s.md` trả `(0, b'100644 blob 06b29dd69454ba25076e749d3b52592ca94ba484\tops/specs/s.md\x00')`. Ngoài ra 3 ca `ops/../ops/specs/s.md`, `ops/specs/./s.md`, `ops/specs//s.md` không tạo mục chứa `/` bằng `mktree -z` mà trỏ cây `ops/specs/s.md`. | Tách rõ ca `\`: trên Windows dùng `ops\specs\s.md` trỏ cây `ops/specs/s.md` (trên POSIX dùng `mktree -z` tạo literal `a\b.md`); tách ghi chú rằng `..`, `.`, `//` trỏ cây `ops/specs/s.md`, còn `' s.md'`, `\x01`, `\x85` (và `\` trên POSIX) mới dựng entry literal bằng `mktree -z`. |
| F05 | `windows-m3-evidence` | **P2** | dòng 129–134 (`N9 chi tiết`) | So nguyên văn với `ADR-0060` M3(a): cụm *"bất kỳ ca nào **được chạy trên Linux** mà trên Windows ở trạng thái `BỎ QUA`/`not_run` ở ứng viên nhưng không ở nền"* không bao trùm: (i) ca Windows-only bắt buộc (`pwsh` [:9287](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop_test.py#L9287), `kernel32` [:19070](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop_test.py#L19070)); (ii) ca bắt buộc `BỎ QUA`/`not_run` ở cả hai SHA; (iii) ca mới `N1–N7` (không có ở nền). Ngoài ra `_legacy_main()` ([:12727–12731](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop_test.py#L12727)) không in ID ca đạt, còn `WP1174_PLATFORM_REPORT_V1` ([:16265–16272](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop_test.py#L16265)) gộp `BoQua` thành `"failed: " + str(v)`. | Chốt đúng M3(a): mọi ca **bắt buộc** (tường minh gồm toàn bộ `N1–N7` và mọi ca trong tập bắt buộc Windows) bị `BỎ QUA`/`not_run` ⇒ **không xanh**, bất kể có chạy trên Linux hay nền có bị skip hay không (ngoại lệ skip nền tảng nếu có phải liệt kê ID kèm lý do/chủ kho miễn `windows_M3`, không nới M3(a)). Nêu rõ lệnh điều phối phải lấy bảng 4 trạng thái từ `ket` hoặc ghép `WP1174_PLATFORM_REPORT_V1` + dòng `BỎ QUA` (không chỉ đọc dòng `ĐỎ`/`BỎ QUA` stdout). |
| F03 | `spec-ref-acceptance-coverage` | **P3** | dòng 117 (`N5f`), 120 (`N5i`) | `N5f` không yêu cầu `stdout` của mock `ls-tree` rc 128 là dòng mục `100644 blob` hợp lệ (trả `(128, b"")` thì bỏ kiểm `rc` vẫn trả `KHÔNG ĐO ĐƯỢC`). `N5i` ghi *"đảo bất kỳ hai bước liền kề"*, nhưng đảo (1, 2) đều trả `KHÔNG ĐO ĐƯỢC` không phân biệt mã con (cặp 2↔3, 3↔4, 4↔5 bị giết thật, đã probe). | Ghi rõ mock `ls-tree` rc 128 ở `N5f` phải trả `stdout` chứa entry `100644 blob` hợp lệ; ở `N5i` đổi mô tả đột biến thành *"đảo các cặp (2, 3), (3, 4), (4, 5)"* (hoặc kiểm thông điệp phân biệt bước 1 vs 2 nếu muốn bắt cả 1↔2). |
| F04 | `acceptance-observation` | **P3** | dòng 123 (`N7`) | `N7` đòi chạy `doc_dac_ta` và `_kiem_spec_ref` trên *"mọi lease của `N1–N5j`"*. `N2d` và `N5f` là ca tiêm lỗi `_git_do` (lease nền của chúng hợp lệ); `doc_dac_ta` không dùng `_git_do` mà dùng `KD.git()` ([kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L134)). Thiếu quy định tiêm lỗi `KD.git()` (hoặc loại `N2d`/`N5f`) làm `N7` đỏ oan nếu giữ patch `_git_do`, hoặc lặp `N3` nếu bỏ patch. | Loại `N2d`/`N5f` khỏi tập gọi không patch của `N7`, hoặc đòi patch đồng thời `KD.git()` và `packet_loop._git_do` cho đúng 3 lệnh lỗi (`check-ref-format` rc 128, `ls-tree` rc 128 kèm stdout hợp lệ, `cat-file blob` rc âm). |

*(Ghi chú phụ không mở finding riêng: (a) dòng 82–83 ghi "không nâng ... vẫn vượt thì dừng trước review và xin khối `nang_tran`" hơi mâu thuẫn câu chữ — lưu ý `ADR-0069` Q3 chỉ bỏ `nang_tran` trên **4 trục của Q2**, không bỏ `nang_tran` kích thước của `ADR-0053`; (b) `N8` bỏ `--no-cache` và ghim `ruff==0.17.8` theo [ci.yml](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.github/workflows/ci.yml#L196); máy review hiện tại không cài `ruff` nên `N8` là `not_run`/`not_measured`.)*

## 4. Trả lời trực tiếp 6 điểm kiểm

### 1. Q1 vs `doc_dac_ta`, `doc_blob`, `_duong_sach` tại `729a833`
- **Đầy đủ, đúng thứ tự, không thừa, không thiếu.** Đã đối chiếu trực tiếp với [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L68) (`_khop`), [:72](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L72) (`_duong_sach`), [:338](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L338) (`doc_blob`), [:370](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/kiem_dong_wp_gate.py#L370) (`doc_dac_ta`): ngoại lệ vắng khoá `spec_ref` → (1) `spec_hash` (`type(v) is str` + `re.fullmatch(r"[0-9a-f]{64}", v)`) → (2) `spec_path` (`str`, `== strip()`, `_duong_sach`) → (3) `spec_ref` (`str`, `fullmatch` regex, `check-ref-format` rc 0/1/khác) → (4) `spec_sha256_required` (vắng đạt, `null` khác ⇒ `spec_hash_lech`) → (5) OID ghim duy nhất (`cat-file -t == commit`, `--literal-pathspecs ls-tree -z` đúng 1 mục `100644`/`100755` `blob`, `cat-file blob`, mọi rc ngoài tập/âm ⇒ `KHÔNG ĐO ĐƯỢC`, lệch sha256 ⇒ `spec_hash_lech`).
- Đã kiểm thêm trường hợp thư mục 1 tệp con `d1` (không có `/` cuối): `git --literal-pathspecs ls-tree -z c_dir1 -- d1` trả `040000 tree …` (không mở tệp con); có `/` cuối `d1/` mới mở `d1/s.md`, và `d1/` bị chặn ở bước 2 (`_duong_sach`). Gitlink `160000` trả `160000 commit …` ⇒ `('vang', None, None)` ⇒ `KhongDoDuoc`. Nhánh không tồn tại `N2e` ⇒ `OK`.
- Lớp `spec-ref-source-semantics`: **ĐÓNG**.

### 2. Bảng nghiệm thu mục 5 (`N1–N9`), tính độc lập của `N7`, và nguy cơ đỏ/xanh sai lý do
- **Hỏng một vế:** đạt ở `N1`, `N2a–N2e`, `N3`, `N3b`, `N4a–N4c`, `N5a–N5c`, `N5e`, `N5h`, `N6`, `N6b`. Chủ ý nhiều vế ở `N5i` (thứ tự) và `N5j` (hai lỗi D4 đồng thời).
- **Phản chứng còn hở / đột biến sống:** `N5g` ca `\` trên Windows (`F07`, P2); `N5f` `ls-tree` rc 128 nếu `stdout` rỗng và `N5i` cặp (1, 2) (`F03`, P3).
- **`N7` có gọi độc lập hai bên không?** **Có** — gọi trực tiếp `doc_dac_ta(root, ls, lease_oid, h, master)` và `_kiem_spec_ref(root, ls)`, không đi qua `goi_cong`. Tuy nhiên kéo `N2d`/`N5f` vào *"mọi lease của `N1–N5j`"* mà không nói cách tiêm lỗi `KD.git()` (`F04`, P3).
- **Khả năng đỏ/xanh vì lý do khác:** `N7` trên `N2d`/`N5f` có thể đỏ oan nếu `_git_do` còn đang bị patch (`F04`); `N5g` literal `a\b.md` xanh giả dưới đột biến trên Windows (`F07`); `N9` có thể bỏ sót `BỎ QUA` nếu chỉ dựa vào `WP1174_PLATFORM_REPORT_V1` hoặc mệnh đề *"được chạy trên Linux ... không ở nền"* (`F05`).

### 3. Q2 đặt vào D4, fixture `packet_loop_test.py`, `mien_cong` D4 và chuỗi `D1 → D4`
- Quét [packet_loop_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop_test.py) tại `729a833`: **0** fixture `kiem-dong-wp` mang `spec_ref` (`d1106_kho_spec_ref: 0`, `mdw_spec_ref: 0`, `cong_c_d_spec_ref: 0`, 0 dòng `spec_ref` trong cửa sổ ±10 dòng quanh mọi dòng `kiem-dong-wp`). Các điểm móc `c1106_d4_bo_han` (`:9637`), `def cmd_kiem_dong_wp` (`:9997`, `:21263`) giữ nguyên.
- Probe trực tiếp `PL._ap_mien` ([packet_loop.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop.py#L3528)) tại `729a833`:
  - `D4 lease:` + `D4 spec_ref:`, không miễn ⇒ giữ cả hai dòng;
  - miễn `D4` hợp lệ ⇒ in cả hai dòng `  MIỄN  ...`, `dung = ['D4']` duy nhất, `thieu = []`;
  - sai neo ⇒ không miễn dòng nào;
  - `D1` hỏng, miễn chỉ `D1` ⇒ vẫn còn `D2…D5: không chạy vì D1 không đạt` (giữ nguyên chuỗi `D1 → D4`).
- Hồi quy thực thi `packet_loop_test.py`: `not_run` (chưa có mã).

### 4. Trần 450 dòng thêm (`ADR-0053`), `review_class` và `write_set`
- **Hợp `ADR-0053`.** Clone không shallow (`false`, `1377` commit first-parent trên `origin/master`); cả 3 dòng khai có OID đều đúng 1 dòng và qua 3 phép đo (`at_oid=0, at_parent=128, in_fp=True`): `ADR-0055@d2e3052…`, `ADR-0053@8ab1007…`, `ADR-0060@36d7c5d…`. `tran_dung_som: ADR-0069` đứng riêng đúng 1 dòng. `write_set` 2 tệp (≤ 6), trần ≤ 450 dòng thêm (≤ 450). Chưa có diff triển khai để xác nhận số dòng thực (`not_run`).
- `review_class: sensitive` **ĐÚNG** (`LP._tinh_lop_tu_write_set` tại [lease_publish.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/ops/lease_publish.py#L427) trả `sensitive` cho từng tệp và cả tập).
- `write_set` 2 tệp (`.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`) **ĐỦ** (`N7` gọi read-only `ops/kiem_dong_wp_gate.py`). Bắt buộc `full_mutant_audit` theo `ADR-0060` M9 vì chạm `.claude/dev/**`.

### 5. `N9` vs `ADR-0060` M3(a)–(c) và phân loại Windows theo đúng thứ tự M3
- **`N9` chưa buộc đủ M3(a):** xem `F05` (`VÁ HỜ`, P2).
- **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
  1. Bước 1 (làn lưu trữ M8): **không khớp** (triển khai chạm `.claude/dev/**`, đặc tả `ops/specs/**`).
  2. Bước 2 (`required`): **KHỚP — dừng tại đây.** Đặc tả khai `windows: required` (dòng 13), và diff triển khai dự kiến chạm `.claude/dev/**`. Tự đo `PL._phan_loai_windows` ([packet_loop.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/sr-spec-3/w/.claude/dev/packet_loop.py#L3466)) trên `208b803..729a833` trả **`required`**.
  3. Không xét bước 3 (miễn tài liệu) hay bước 4 (`unknown`).
  - **Chốt: Windows = `required`.**

### 6. H1
- **ĐẠT.** Dòng 17 đúng mẫu `# <packet_id> r<N> — <tên>`: ``# kiem-dong-wp-spec-ref r1 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP`` (`packet_id: kiem-dong-wp-spec-ref`, `revision: 1`, LF thuần). `PL._spec_merge` trả khớp từng byte (`14684` byte).

## 5. Bảng lớp — `ADR-0068` Q1, `PROTOCOL §8.3`

Nguồn: lượt 1 `77f762cf368c160c6a97263ad1357a79e1dd4f27` (Codex), lượt 2 `e8ce1a747098e16bcb255c7dc319420faa3c58c3` (Antigravity), lượt 3 `729a833f5a5ddc1f376b31df73af34a77c6ca402` (Antigravity).

| class_slug | Finding IDs | Lượt xuất hiện | Trạng thái | Mức cao nhất mở | Phạm vi quét, cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `spec-ref-source-semantics` | F01 (`ĐÃ VÁ THẬT`), F02 (`ĐÃ VÁ THẬT`), F08 (`ĐÃ VÁ THẬT`) | 2 (đóng ở lượt 3) | **Đóng** | — | Đã đối chiếu toàn bộ Q1–Q4 với `_khop`, `_duong_sach`, `doc_blob`, `doc_dac_ta`, `_git_do`, `_spec_merge`, gồm thư mục 1 con `d1`, `d1/`, gitlink `160000`, `100755`. Không còn nhánh lệch hợp đồng. |
| `baseline-population-evidence` | F06 (`ĐÃ VÁ THẬT`) | 2 (đóng ở lượt 3) | **Đóng** | — | Bảng 3 snapshot mục 1 khớp đúng lượt 1 & 2, nêu rõ lệnh/tập ref/bộ đọc/lỗi đọc, Q4 bỏ số trần `425`, blob `#1554` (`2378c1ae…`) khớp. |
| `spec-ref-acceptance-coverage` | F07 (`VÁ HỜ`, P2), F03 (`VÁ HỜ`, P3) | **3/3** | **Mở** | **P2** | Đã quét toàn bộ N1–N6b và đo thực tế `mktree -z` / `ls-tree -z` trên Windows (`git 2.56.0.windows.4`). Vá chung: tách ca `\` Windows (`ops\specs\s.md`) vs POSIX (`a\b.md`), làm rõ `..`/`.`/`//` vs entry literal, đòi `stdout` hợp lệ cho mock `ls-tree` rc 128 ở `N5f`, sửa phạm vi cặp đảo bước ở `N5i`. Đóng khi mọi chốt Q1/Q2 có ca đích giết được đột biến trên cả Windows lẫn POSIX. |
| `acceptance-observation` | F04 (`VÁ SINH LỖI MỚI`, P3) | **3/3** | **Mở** | **P3** | Đã quét quy ước quan sát, `N1–N8`, kênh `stdout`/`stderr` (`_die` tại `:654`, `cmd_kiem_dong_wp` tại `:4353`), chữ ký `doc_dac_ta`. Vá chung: xử lý dứt điểm `N2d`/`N5f` trong `N7` (loại khỏi ma trận không patch hoặc patch đồng thời `KD.git()` và `_git_do`). Đóng khi `N7` không thể đỏ oan hay lặp ca vô nghĩa. |
| `windows-m3-evidence` | F05 (`VÁ HỜ`, P2) | **3/3** | **Mở** | **P2** | Đã đối chiếu `N9 chi tiết` với `ADR-0060` M3(a)–(c), M4 và `packet_loop_test.py:12726–12731, 16265–16272`. Vá chung: bỏ bộ lọc *"được chạy trên Linux ... không ở nền"*, buộc mọi ca bắt buộc (gồm `N1–N7` và Windows-only) không được `BỎ QUA`/`not_run`, nêu cách thu đủ 4 trạng thái từng ID. Đóng khi `N9` không hở so với M3(a)–(c). |

**Tổng kết lớp và tín hiệu dừng:**
- **Đóng (2/5):** `spec-ref-source-semantics`, `baseline-population-evidence`.
- **Còn mở lần 3/3 (3/5):** `spec-ref-acceptance-coverage` (P2), `windows-m3-evidence` (P2), `acceptance-observation` (P3).
- **`|F|/|U|`:** lượt 1→2 = `0/5 (0%)`, lượt 2→3 = `2/5 (40%)`.
- **Checkpoint `ADR-0068` Q1.7 & `ADR-0069` Q4.2 (`xet_lai_cach_lam`):** 3 lớp mở đều đã chạm **lần xuất hiện 3/3** ⇒ phiên giữ việc dừng vá, xét lại cách làm và ghi mục sổ `uy_quyen_quyet_dinh.v1` (`loai: xet_lai_cach_lam`) theo `ADR-0067`/`ADR-0069` Q6 (không hỏi chủ kho trừ E1/E3/E4/E5).
- **Tín hiệu dừng cứng `ADR-0069` Q4.4:** đặc tả có `tran_dung_som: ADR-0069` và hai chuyển tiếp liên tiếp đều `< 50%` (`0%` → `40%`) ⇒ báo hiệu **dừng cứng** theo Q4.4 / tách theo Q3.2 (lưu ý `ADR-0069` hiện 0 cổng máy; quyết định tách thuộc phiên giữ việc, reviewer chỉ ghi nhận số đo).

## 6. Biên bản phép đo và giới hạn

| Trạng thái | Lệnh / phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git show --no-patch`, `git rev-parse 'HEAD^{tree}'`, `git diff --numstat`, `git diff --check`, `git status --porcelain=v1 --untracked-files=all --ignored=matching` | 0; đúng SHA `729a833…` / tree `2f14a7ab…`; `63/31` (r2→r3), `149/0` (base→r3); cây sạch |
| `passed` | SHA-256 & EOL của `ops/specs/kiem-dong-wp-spec-ref-r1.md` | 0; `14684` byte, LF thuần, `9a4e1afd…6fa9fd` |
| `passed` | Kiểm first-parent `ADR-0053`/`0055`/`0060`, `LP._tinh_lop_tu_write_set`, `PL._phan_loai_windows`, `PL._spec_merge`, `PL._ap_mien` | 0; `is-shallow=false` (1377 commit), cả 3 ADR hợp lệ; `sensitive`; `required`; `_spec_merge` khớp byte; `_ap_mien` khớp |
| `passed` | `probe.py` (scratch ngoài repo) kiểm `KD.doc_dac_ta`, `KD.doc_blob`, `ls-tree -z`, `mktree -z`, `check-ref-format` trên Windows | 0; chứng minh `a\b.md` literal trả `(0, b'')`, `ops\specs\s.md` và 6 ca còn lại của `N5g` trả blob thật; `d1` trả `040000 tree`, `d1/` trả blob con (bị `_duong_sach` chặn), `gl` trả `160000 commit` |
| `passed` | Quét ref/blob cục bộ và blob `#1554` (`2378c1ae…`) | 0; `1645` ref, `1560` blob lease phân biệt; chuỗi `spec_ref` của `#1554` khớp |
| `passed` | Quét fixture `kiem-dong-wp` trong `packet_loop_test.py` | 0; 0 fixture có `spec_ref`; các điểm móc `:9637`, `:9997`, `:21263` giữ nguyên |
| `skipped` | Không có phép đo nào được tính đạt từ skip | — |
| `not_run` | Hồi quy `packet_loop_test.py`, `full_mutant_audit` (M9), `numstat` mã triển khai, Windows M3 thật, CI | Chưa có mã triển khai |
| `not_measured` | `ruff check --select F` (`N8`), hành vi `ls-tree -z` với `\` trên POSIX/Linux, 2 workflow run lịch sử và comment miễn `#1554` | Môi trường Windows sandbox không có `ruff`, Linux hay mạng |

KET_LUAN: request_changes
