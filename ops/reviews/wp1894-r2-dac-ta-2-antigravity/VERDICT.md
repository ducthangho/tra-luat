# Báo cáo Review Đặc tả Độc lập — `wp1894` (`revision: 2`, Lượt `dac_ta-2`)

## 1. Thông tin định danh, phạm vi đo và kết luận

- **Kết luận (`ket_luan`):** `changes_requested` (**0** P0 · **2** P1 · **2** P2 · **0** P3; **2** lớp đã đóng `ĐÃ VÁ THẬT`, **4** lớp còn mở với **14** biểu hiện cụ thể).
- **Đối tượng review (EXACT):**
  - Tệp đặc tả: `C:\Users\ThangHD\tl-work\wp1894-bundle-d2\wp1894-r2.md`
  - `spec_sha256` đo trực tiếp: `2018944d7ae6f2c307db315145d1ae22b87adfa8210cd335f992d1058cbbc443` (khớp exact)
  - Kho chỉ-đọc: `C:\Users\ThangHD\tl-work\wp1894-review`
  - `base_sha` (`HEAD`) đo trực tiếp: `c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` (khớp exact)
  - `tree` (`HEAD^{tree}`) đo trực tiếp: `9d34437d4184bd8c4f23d4f3023f82962e9efd57` (khớp exact)
  - Verdict lượt 1 đối chiếu (`--truoc`): `C:\Users\ThangHD\tl-work\wp1894-bundle-d2\dac_ta_1_ket_qua.json` (`sha256: 6a0ff5442d04e726714045e5e86ec4fad5e73b95c97476a4aa128588eb9fda43`, khớp exact)
- **Danh tính Reviewer:**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Phiên mới độc lập, chỉ-đọc hoàn toàn trên `C:\Users\ThangHD\tl-work\wp1894-review`, không gọi mạng LIVE, không chạy `scripts/tl.py --selftest`, mọi script đối chứng đặt ngoài kho tại `C:\Users\ThangHD\tl-work\wp1894-bundle-d2\` và chạy với `PYTHONDONTWRITEBYTECODE=1` + `"C:\Program Files\Python312\python.exe" -B`.
- **Thời điểm verdict (UTC):** `2026-12-24T18:10:00Z` (lớn hơn ngặt `2026-12-24T17:34:31Z` của `dac_ta-1`)
- **Tệp verdict máy đọc (`verdict_lop.v1`):** `C:\Users\ThangHD\tl-work\wp1894-runs-d2\71ad9065\ket-qua.json`

> **Lưu ý tác động `ADR-0069` Q2/Q3/Q4/Q6:**
> 1. **Hai lớp kế thừa từ `#1882`** (`bo-tach-pip-fail-open-duong-dan-va-cu-phap` và `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`, khởi điểm `2` → mốc `3` tại `dac_ta-1`) đều còn mở ở `dac_ta-2`, nâng tổng số lần xuất hiện mỗi lớp lên **`4`**. Theo `ADR-0069` Q4 mục 2–3, mốc **`4`** **CHƯA phải dừng cứng** (dừng cứng ở lần thứ **`5`**), nhưng **BẮT BUỘC ghi một mục sổ `xet_lai_cach_lam` MỚI neo đúng `(dac_ta, 2)` theo Q6** (có thể gộp cả hai lớp trong cùng một mục sổ với 2 phần tử `phep_do`: `lop=bo-tach-pip-fail-open-duong-dan-va-cu-phap loai=dac_ta luot=2` và `lop=gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi loai=dac_ta luot=2`).
> 2. **Tín hiệu hội tụ (`ADR-0069` Q4 mục 4):** chuyển tiếp `dac_ta-1 → dac_ta-2` đóng `2/6` lớp (`|F|/|U| = 33,3% < 50%`). Đây là chuyển tiếp thứ **1** dưới `50%` trong `loai=dac_ta` (dừng cứng đòi **2 chuyển tiếp liên tiếp** dưới `50%`).
> 3. **Trần revision (`ADR-0069` Q2):** `r3` là revision thứ **3/3** trong trần thường. Toàn bộ 4 finding còn mở đều là các chỉnh sửa hẹp, rõ ràng có bằng chứng chạy được và số dòng đo chính xác bên dưới, nên `r3` có đủ thông tin để đóng sạch `4/4` lớp trong một lượt trước khi cấp `E5`/lease và viết mã.
> 4. **Giới hạn đo bình luận GitHub:** Mục sổ `xet_lai_cach_lam` của `dac_ta-1` tại `https://github.com/ducthangho/tra-luat/issues/1894#issuecomment-8041685829` là `not_measured` (ràng buộc không gọi mạng LIVE).

---

## 2. Preflight & Kiểm tra tuân thủ `ADR-0053` / `ADR-0055` / `ADR-0068` / `ADR-0069`

| Hạng mục | Kết quả | Bằng chứng đo trực tiếp |
|---|---|---|
| Exact `HEAD` / `tree` / `spec_sha256` / `--truoc` | `passed` | `HEAD=c5e52890c1f0d0080e0e196d69d43f436c9c7c2f`, `tree=9d34437d4184bd8c4f23d4f3023f82962e9efd57`, `wp1894-r2.md` `sha256=2018944d7ae6f2c307db315145d1ae22b87adfa8210cd335f992d1058cbbc443`, `dac_ta_1_ket_qua.json` `sha256=6a0ff5442d04e726714045e5e86ec4fad5e73b95c97476a4aa128588eb9fda43` |
| Dòng khai `ADR-0055` (`d2e3052d479d140b7e7b91df41ec4914fab7d544`) | `passed` (điều kiện 1–2 & `is-ancestor`) · `not_measured` (điều kiện 3 do shallow clone) | `cat-file -e <L>:docs/adr/0055-...` `rc=0`; `<L>^1:...` `rc=128`; `merge-base --is-ancestor <L> HEAD` `rc=0`. `--is-shallow-repository = true` nên điều kiện 3 (`--first-parent` trên clone không shallow) là `not_measured`. |
| Dòng khai `ADR-0053` (`8ab100793df9831505f495543a74044b91c2c9ab`) | `passed` (điều kiện 1–2 & `is-ancestor`) · `not_measured` (điều kiện 3 do shallow clone) | `cat-file -e <L>:docs/adr/0053-...` `rc=0`; `<L>^1:...` `rc=128`; `merge-base --is-ancestor <L> HEAD` `rc=0`. Điều kiện 3 `not_measured` do cùng giới hạn shallow clone. |
| Dòng khai `tran_dung_som: ADR-0069` & mục `## Chặn` | `passed` | Đóng sạch `wp1894-r1-d1-f05`: khớp từng chữ `ADR-0069` Q3/Q4/Q6 (đếm chung mọi `loai`, mốc 3 & 4 ghi sổ `xet_lai_cach_lam` mới, mốc 5 hoặc 2 chuyển tiếp `< 50%` dừng cứng & tự quyết tách ghi sổ `khac`, không hỏi chủ kho trừ E1/E3/E4/E5). |
| Tách Stable Slice `B2a-2a` & trần `<= 450` dòng (`ADR-0053`) | `passed` (khả thi, biên hẹp) | Đóng sạch `wp1894-r1-d1-f04`: bỏ hẳn `lex_ps`/nhánh PowerShell sang `B2a-2b`; ước lượng thực tế cho `test_ghim_sh.py` khoảng `415–445` dòng theo phong cách nén sạch của `ops/tool_manager/test_khoa_thuc_te.py` (`349` dòng). Cần theo dõi `git diff --numstat` khi thi công, không cắt `lex_sh` hoặc đột biến A4. |
| Phân loại `review_class: sensitive`, `windows: required` | `passed` | Khớp `PROTOCOL_DA_PHIEN.md` §8 và `ADR-0060` M3 (bộ test chạy trên CI Linux + Windows và gác 15 workflow CI). |

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`dac_ta-1 → dac_ta-2`, 6/6 finding)

| Finding ID lượt trước | `class_slug` | Nhãn đối chiếu (`PROTOCOL` §8) | Mức `dac_ta-2` | Bằng chứng tự đo của Reviewer |
|---|---|---|---|---|
| `wp1894-r1-d1-f01` | `bo-tach-pip-fail-open-duong-dan-va-cu-phap` | **`VÁ SINH LỖI MỚI`** | `P1` | Đã vá 5/5 điểm cũ (đệ quy `$(...)`/`` `...` ``/`(...)`/`{...}`/`<<EOF`, không giới hạn cờ Python, `-mpip`/`pip.__main__`/`uv pip`/wrapper/`eval`/`bash -c`, `ops/cong_cu.yaml` `cai.<os>.lenh`, thu hẹp tiểu lệnh chỉ-đọc), **NHƯNG**: (1) luật fallback §3 L62 `basename pip*` trúng **`pipefail`** trong **`set -euo pipefail`** tại **21 vị trí sạch trên kho thật** (**6/6** script `.sh` + **15** bước workflow — đo bằng `probe_semantics.py`), làm `A2` báo động giả tức thì; (2) thiếu đệ quy process substitution `<(...)`/`>(...)` (`cat <(python -m pip install requests==1)`, `> >(pip install requests==1)`) và `bash`/`sh -c` bỏ lọt cờ gộp (`bash -ec`, `sh -lc`) & đường dẫn (`/bin/bash -c`, `dash -c`) vốn chứa chuỗi có dấu cách nên lọt luôn fallback; (3) loại trừ #3 `-c 'import pip' (không chứa pip install / -m pip / -mpip)` để hở `python -c "import pip._internal.cli.main as m; m.main(['install', ...])"` (đã chạy thật với `--version` → `rc=0`, `pip 25.0.1` trong `probe_py_cli.py`). |
| `wp1894-r1-d1-f02` | `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` | **`VÁ HỜ`** | `P2` | Đã tách nhánh PowerShell sang `B2a-2b` và đóng 6/6 đường gán Bash lớn từ `dac_ta-1` (`${AL_VER:=}`/`${AL_VER=}`, `AL_VER[...]=`/`AL_VER=(...)`, `for`/`read`/`printf -v`/`mapfile`/`readarray`/`unset`/`declare -n`/`(( ))`/`let`, cờ xen giữa `declare`/`local`/`export`/`env`, `FOO=1 AL_VER=...`, `ops/cong_cu.yaml` `cai.lenh`/`cai.<os>.lenh`, cấm `:-` ở `dung_goi_review.sh`). **Còn hở 2 nhóm khe cùng cơ chế:** (1) §4 Nhóm 2 L93 chỉ kiểm khóa `moi_truong.AL_VER` đúng chữ hoa ở nhánh nền `cai.<os>.moi_truong`, bỏ sót khóa khác hoa/thường `k.upper() == "AL_VER"` (vd `cai.windows.moi_truong: {al_ver: "1.7.12"}` bị Windows gộp thành `AL_VER`, xem tiền lệ `test_khoa_thuc_te.py:160`) và bỏ sót `cai.moi_truong` trực tiếp trên các công cụ khác `actionlint` (vốn ngoài phạm vi `test_khoa_thuc_te.py`); (2) §3 mục 2 bỏ sót cờ dính `printf -vAL_VER '1.7.12'`, nameref qua `local -n`/`typeset -n`/cờ gộp `declare -gn`, vòng `select AL_VER`, `bash -ec`/`sh -lc`/`/bin/bash -c` gán `AL_VER`, và phép tăng/giảm `(( AL_VER++ ))`/`(( ++AL_VER ))`/`(( AL_VER-- ))`. |
| `wp1894-r1-d1-f03` | `dac-ta-lexer-xung-dot-cu-phap-kho-that` | **`VÁ SINH LỖI MỚI`** | `P1` | Đã bổ sung `$(( << ))`, `<<<`, heredoc trong `"$(...)"`, phân biệt `<<'EOF'` vs `<<EOF`, nháy kép lồng, `$'...'`, chuỗi nhiều dòng, `case pat)`, chuyển hướng I/O và `step.if` cho `ci.yml::gate-ops[13]`. **NHƯNG đo trực tiếp trên 165 đích POSIX kho thật (`probe_lex_sh.py` & `probe_semantics.py`) lộ 3 xung đột thực tế:** (1) **vỡ ngay trên `ops/dung_goi_review.sh:186-221`**: §2 yêu cầu quét `<<EOF` mở rộng nhưng KHÔNG quy định luật escape `\` trong heredoc (`\\`, `\$`, `` \` ``, `\<newline>`; `\"` không escape) → 22 dấu `` \` `` thoát trong `ops/dung_goi_review.sh:189-219` làm lexer theo đặc tả ném **`LexErr('unclosed backtick in heredoc')`**; đồng thời bỏ qua `\` đơn giản sẽ fail-open với `\\` + `` `pip install ...` `` / `\\$(pip install ...)` và cần quét cả `$(( ... ))` trong `<<EOF`; (2) **bỏ sót process substitution `<(...)`/`>(...)`** có mặt tại **5 vị trí trên 3/6 script đích** (`ops/cai_cong_cu.sh:109,136`, `ops/codex_cloud_setup.sh:60`, `ops/environment/update-linux.sh:314,408`) — đo thực tế làm `done < <(...)` thành cặp chuyển hướng hỏng `['done', '<', '<']` và chặt đôi `grep -vxF -f <(...) "$f"`; (3) **bỏ sót cân bằng ngoặc cho lệnh số học độc lập `(( ... ))`** có mặt tại `ops/cai_actionlint.sh:72` (`(( 10#$MT_CHUAN < 1 || 10#$MT_CHUAN > 1800 ))`) và **15 dòng** `ops/environment/update-linux.sh` (`248,259,433,445,450,474,482,490,511,527,531,556,579,587,593`) — làm `< 1`/`> 1800` bị nhận nhầm thành chuyển hướng I/O và `(( a << 1 ))` bị nhận nhầm thành heredoc. Kèm chi tiết nhỏ ở §4 Nhóm 1 (`step.if` chứa `||` như `runner.os == 'Windows' || runner.os == 'Linux'` không được xem là khóa Windows; chuẩn hóa basename token đầu cho `bash -e {0}`/`sh`) và `A1(d)` (`uv) python -m pip install uv ;;` cần ngữ cảnh ngoại lệ `update-linux.sh`). |
| `wp1894-r1-d1-f04` | `vuot-tran-kich-thuoc-adr0053-khong-kha-thi` | **`ĐÃ VÁ THẬT`** | — (`dong`) | Đã tách thành Stable Slice `B2a-2a` thuần Bash/POSIX (`1` tệp `ops/tool_manager/test_ghim_sh.py <= 450` dòng), đẩy trọn nhánh PowerShell sang packet kế nhiệm `B2a-2b` (`ops/tool_manager/test_ghim_ps.py <= 450` dòng). Đối chiếu thực tế với `ops/tool_manager/test_khoa_thuc_te.py` (`349` dòng) và prototype `probe_lex_sh.py`: tổng thực thi ~`415–445` dòng (khả thi dưới trần `450` dòng của `ADR-0053` mà không phải cắt lexer đệ quy hay bảng đột biến A4, dù biên khá hẹp). |
| `wp1894-r1-d1-f05` | `lech-luat-dung-cung-adr0069-trong-dac-ta` | **`ĐÃ VÁ THẬT`** | — (`dong`) | Đối chiếu từng câu mục `## Chặn` (dòng 138 `wp1894-r2.md`) với `docs/adr/0069-dung-som-vong-va.md` Q3/Q4/Q6: khớp 100% về trục đếm chung mọi `loai`, nghĩa vụ ghi mục sổ `xet_lai_cach_lam` mới ở mốc `3` và `4`, ngưỡng dừng cứng ở lần `5` hoặc 2 chuyển tiếp hội tụ `< 50%` trong cùng `loai`, và thẩm quyền tự quyết tách ghi sổ `uy_quyen_quyet_dinh.v1` loại `khac` theo `ADR-0067` (không hỏi chủ kho trừ `E1`, `E3`, `E4`, `E5`). |
| `wp1894-r1-d1-f06` | `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech` | **`VÁ SINH LỖI MỚI`** | `P2` | Đã sửa `.claude/dev/launcher.py:3766` (khớp exact), liệt kê minh bạch `scripts/tl_fetch.sh:104,151` (khớp exact) và `ops/vm/cap-nhat-cong-cu.ps1` (khớp exact L403/419/437/489), bỏ tuyên bố nói quá và làm rõ mỏ neo fixture A4 cùng đích tiêm `doi_chieu.py`/`test_ghim_sh.py`. **NHƯNG phát sinh 8 con trỏ `file:line` mới sai lệch so với kho thật `master@c5e52890` (đo bằng `verify_citations.py`):** `ops/cong_cu.py:322` (thật `320`), `ops/dung_goi_review.sh:187` (thật `186`), `ops/cai_cong_cu.sh:106-109` (chuỗi nhiều dòng thật `109-112` & `49-51`), `.claude/hooks/session-start.sh:102-108` (thật `99-104`) & `:560,574` (`<<<` thật `563,580`), `ops/environment/update-linux.sh:11-252` (`UPDATER_SELFTEST` đóng ở `243`, không phải `252`) & `:262,545` (`<<<` thật `264,554`), `.github/workflows/ops-don-ref.yml:194,326,357,362` (`<<<` thật `207,369,395,400`), `.github/workflows/ci.yml:899-922` (nháy kép lồng thật `906,907,928`), và `ops/vm/cap-nhat-cong-cu.ps1:465` (`$ghim.actionlint` thật `473`). |

---

## 4. Bảng lớp (`bang_lop` — `ADR-0068` Q1 / `PROTOCOL_DA_PHIEN.md` §8.3)

Tổng lượt `dac_ta-2`: **6 lớp** (**2** `dong`, **4** `mo`), **4 finding ID mang sang**, **14 biểu hiện** cụ thể (không có lớp mới phát sinh ngoài 6 lớp của `dac_ta-1`).

| `class_slug` | Số lần xuất hiện (gồm kế thừa `#1882`) | Finding IDs lượt này | Số biểu hiện | Mức cao nhất còn mở | Trạng thái | Cách vá chung theo lớp cho `r3` | Phép kiểm đóng lớp |
|---|---:|---|---:|---|---|---|---|
| `bo-tach-pip-fail-open-duong-dan-va-cu-phap` | `4` (`2→3→4`) | `wp1894-r1-d1-f01` | 3 | `P1` | `mo` | (1) Thu hẹp mẫu fallback §3 từ `basename pip*` thành regex chính xác `^pip(?:[0-9]+(?:\.[0-9]+)*\|x)?(?:\.exe)?$` và `^-mpip(?:[0-9.]*\|\..+)?$` (không trúng `pipefail`); (2) đệ quy tách lệnh trong `<(...)`/`>(...)` và mở rộng `bash`/`sh -c` sang basename `{bash,sh,dash,zsh,ksh,ash}` + cờ ngắn gộp có `c` (`-ec`, `-lc`); (3) siết loại trừ #3 thành khớp nguyên văn `code.strip() == "import pip"` và chặn fail-closed mọi `-c` khác của Python chứa `\bpip\b`. | Chạy `lex_sh` + `kiem_lenh_pip_sh` qua đủ 165 đích POSIX kho thật đạt `0` báo giả trên 21 dòng `set -euo pipefail`, đồng thời `A4` chặn `cat <(python -m pip install requests==1)`, `bash -ec "pip install requests==1"`, và `python -c "import pip._internal.cli.main as m; m.main(['install','requests==1'])"`. |
| `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` | `4` (`2→3→4`) | `wp1894-r1-d1-f02` | 2 | `P2` | `mo` | (1) Trong `ops/cong_cu.yaml` (Nhóm 2), kiểm `k.upper() == "AL_VER"` (đòi đúng chữ hoa `"AL_VER"`, `type is str`, `== pin_al`) trên **cả** `cai.moi_truong` (mọi công cụ) **lẫn** `cai.{linux,macos,windows}.moi_truong`; (2) trong `kiem_gan_al_ver_sh`, phủ cờ dính `printf -vAL_VER`, nameref qua `local`/`typeset`/`declare` với bất kỳ cụm cờ chứa `n` (`local -n`, `declare -gn`), `select AL_VER`, `bash -ec`/`sh -lc`/`/bin/bash -c`, và `AL_VER++`/`++AL_VER`/`AL_VER--`/`--AL_VER` trong `(( ))`/`$(( ))`. | Đặc tả §3 & §4 Nhóm 2 đóng kín đủ 2 nhóm khe; `A4(2)` bổ sung đột biến `cai.windows.moi_truong: {al_ver: "1.7.12"}`, `printf -vAL_VER '1.7.12'`, `local -n r=AL_VER`, `(( AL_VER++ ))`. |
| `dac-ta-lexer-xung-dot-cu-phap-kho-that` | `2` (`1→2`) | `wp1894-r1-d1-f03` | 4 | `P1` | `mo` | Bổ sung đủ 3 luật ngữ pháp vào `lex_sh` (§2): (1) vòng quét escape tuần tự trong heredoc mở rộng `<<EOF` xử lý `\\`, `\$`, `` \` ``, `\<newline>` (KHÔNG escape `\"`) và quét cả `$(( ... ))` (đồng thời bắt `\\$(...)` và `\\` + `` `...` ``); (2) process substitution `<(...)` và `>(...)` đệ quy tách lệnh con như token từ; (3) lệnh số học độc lập `(( ... ))` cân bằng ngoặc (không nhầm `<`/`>`/`<<` bên trong thành chuyển hướng/heredoc). Kèm chốt `step.if` từ chối phép `\|\|` khi kiểm khóa Windows, chuẩn hóa basename cho `shell: bash -e {0}`, và ghi rõ ngữ cảnh ngoại lệ `update-linux.sh` ở `A1(d)`. | Chạy `lex_sh` qua đủ 165 đích POSIX kho thật (gồm `ops/dung_goi_review.sh:186-221`, 5 vị trí `<(...)`, 16 vị trí `(( ... ))`) đạt `0` lỗi; `A1(d)` thêm ca dương `<<EOF` chứa `` \`foo\` ``, `<(...)`, `(( 10#$X < 1 ))`, `set -euo pipefail`; `A4` thêm `cat <<EOF\n\\$(pip install requests==1)\nEOF`. |
| `vuot-tran-kich-thuoc-adr0053-khong-kha-thi` | `1` (đã đóng) | — | 0 | `null` | `dong` | Đã đóng hoàn toàn bằng tách Stable Slice `B2a-2a` (`ops/tool_manager/test_ghim_sh.py <= 450` dòng) và chuyển nhánh PS sang `B2a-2b`. | Giữ nguyên ranh giới 1 tệp `<= 450` dòng ở `r3` và kiểm `git diff --numstat` khi thi công. |
| `lech-luat-dung-cung-adr0069-trong-dac-ta` | `1` (đã đóng) | — | 0 | `null` | `dong` | Đã đóng hoàn toàn: mục `## Chặn` khớp nguyên văn `ADR-0069` Q3/Q4/Q6. | Giữ nguyên mục `## Chặn` ở `r3`, chỉ cập nhật mốc `dac_ta-2` (lên lần 4 + liên kết mục sổ `xet_lai_cach_lam` mới neo `dac_ta-2`). |
| `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech` | `2` (`1→2`) | `wp1894-r1-d1-f06` | 5 | `P2` | `mo` | Chuẩn hóa toàn bộ 8 con trỏ `file:line` về đúng số dòng đo trực tiếp trên `master@c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` (bảng mục 5.4 bên dưới). | Đối chiếu tự động từng con trỏ `file:line` trong `wp1894-r3.md` với kho `c5e52890` đạt `100%` khớp exact. |

---

## 5. Chi tiết bằng chứng chạy được & phương án đóng gọn cho `r3`

### 5.1 `wp1894-r1-d1-f01` (`P1`, `VÁ SINH LỖI MỚI`) — `bo-tach-pip-fail-open-duong-dan-va-cu-phap`

1. **Xung đột trực tiếp của fallback `basename pip*` với `set -euo pipefail` (21 vị trí trên kho thật):**
   - `wp1894-r2.md` §3 dòng 62 ghi: *"mọi câu lệnh còn lại (ngoài 3 loại trừ hẹp trên) mà chứa bất kỳ token nào khớp `pip` (basename `pip*`, `-mpip*`, `pip.*`, hoặc `uv` đi kèm `pip`) đều ném `ChotDo` ngay lập tức."*
   - Đo bằng `probe_semantics.py` trên đủ **165 đích POSIX** của `master@c5e52890`: lệnh `set -euo pipefail` (không thuộc 3 loại trừ hẹp) có token `pipefail` khớp `basename pip*` ở **21 vị trí sạch**:
     - **6/6 script `.sh` đích:** `ops/cai_actionlint.sh:40`, `ops/cai_cong_cu.sh:7`, `.claude/hooks/session-start.sh:34`, `ops/codex_cloud_setup.sh:11`, `ops/environment/update-linux.sh:7`, `ops/dung_goi_review.sh:43`.
     - **15 bước workflow:** `ci.yml::gate[21,31]`, `ci.yml::gate-ops[7,10,13]`, `launcher-windows.yml::launcher[5]`, `ops-don-rac-lich.yml::don-rac[2]`, `ops-don-ref.yml::don[1,2,3]`, `ops-open-pr.yml::mo[1]`, `ops-publish-lease.yml::dang[3,5,6]`, `ops-thu-hoi-admission.yml::thu-hoi[2]`.
   - **Cách sửa:** thay mẫu `basename pip*` thành `^pip(?:[0-9]+(?:\.[0-9]+)*|x)?(?:\.exe)?$` (khớp `pip`, `pip3`, `pip3.12`, `pipx`, `/usr/bin/pip3.12`, không bao giờ khớp `pipefail` hay `PIPESTATUS`), và `-mpip*` thành `^-mpip(?:[0-9.]*|\..+)?$`. (Tương tự dòng 60 cho đường dẫn `.../pip*`.)
2. **Hai đường vượt rào chưa khóa ở §2/§3:**
   - **Process substitution `<(...)` / `>(...)`:** Bash thực thi lệnh bên trong `cat <(python -m pip install requests==1)` và `echo x > >(pip install requests==1)`. §2 chỉ đòi đệ quy `$(...)`, `` `...` ``, `(...)`, `{...}`, `"..."`, `<<EOF` (và nên nêu rõ đệ quy `$(...)`/`` `...` `` bên trong cả `${...}` và `$((...))` như `${X:-$(pip install ...)}`).
   - **`bash`/`sh -c` với cờ gộp hoặc đường dẫn đầy đủ:** §3 dòng 53 ghi `bash/sh có -c <arg>`. Với `bash -ec "pip install requests==1"`, `sh -lc "pip install requests==1"`, `/bin/bash -c "pip install requests==1"`, hoặc `dash -c "pip install requests==1"`, đối số lệnh là **một token chuỗi chứa khoảng trắng** nên không khớp `basename == pip` ở fallback. Cần đối chiếu basename lệnh thuộc `{bash, sh, dash, zsh, ksh, ash}` và mọi cụm cờ ngắn chứa `c` (`re.fullmatch(r"-[A-Za-z]*c[A-Za-z]*", tok)`).
3. **Loại trừ #3 (`python -c 'import pip'`) quá rộng — có bằng chứng chạy thật:**
   - §3 dòng 57 ghi `interpreter Python với -c 'import pip' (không chứa pip install / -m pip / -mpip)`.
   - Chạy thật bằng `"C:\Program Files\Python312\python.exe" -B` (`probe_py_cli.py`):
     `python -B -c "import pip._internal.cli.main as m; raise SystemExit(m.main(['--version']))"` → **`rc=0`, `pip 25.0.1`**!
     Tương tự `python -c 'import pip._internal.cli.main as m; m.main(["install", "requests==1"])'` chứa `import pip` và không chứa bất kỳ chuỗi con cấm nào trong 3 chuỗi của dòng 57.
   - Quét đủ 165 đích POSIX kho thật: chỉ có đúng 2 dòng `python -c` nhắc `\bpip\b` là `ops/cai_cong_cu.sh:87,90` (`"${PY[@]}" -c 'import pip'`). Do đó siết loại trừ #3 thành **khớp nguyên văn `code.strip() == "import pip"`** và chặn fail-closed mọi `-c` khác của Python nhắc `\bpip\b` (hoặc động có nhắc `pip`) là chặt tuyệt đối và có `0` báo giả.

### 5.2 `wp1894-r1-d1-f02` (`P2`, `VÁ HỜ`) — `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`

1. **`ops/cong_cu.yaml` (`moi_truong`) bỏ sót `al_ver` khác hoa/thường và `cai.moi_truong` ngoài `actionlint`:**
   - §4 Nhóm 2 dòng 93 chỉ ghi: *"Trên mỗi nhánh nền có `moi_truong.AL_VER`: khẳng định `type(v) is str and v == pin_al`."*
   - Đối chiếu `ops/tool_manager/test_khoa_thuc_te.py:156-162`: bộ test `B2a-1` chỉ kiểm `cong_cu.actionlint.cai.moi_truong` (nơi nó đã đặt luật chuẩn kho `[k for k in moi_truong if k.upper() == "AL_VER"] == ["AL_VER"]` vì Windows gộp `al_ver` với `AL_VER`).
   - Do đó cả `cai.windows.moi_truong: {al_ver: "1.7.12"}` lẫn `cai.moi_truong: {al_ver: "1.7.12"}` (hoặc `{AL_VER: "1.7.12"}`) trên bất kỳ công cụ nào khác `actionlint` đều lọt qua cả `B2a-1` lẫn `wp1894-r2.md`!
   - **Cách sửa:** áp luật kiểm `[k for k in moi_truong if k.upper() == "AL_VER"]`: nếu khác rỗng thì PHẢI bằng `["AL_VER"]` và `type(moi_truong["AL_VER"]) is str and moi_truong["AL_VER"] == pin_al`, cho **mọi** khối `moi_truong` (cả `cai.moi_truong` trực tiếp lẫn `cai.{linux,macos,windows}.moi_truong`) của mọi công cụ.
2. **Các đường gán Bash hẹp còn hở trong `kiem_gan_al_ver_sh` (§3 mục 2):**
   - `printf -vAL_VER '1.7.12'` (cờ `-v` dính tên biến, hợp lệ theo `internal_getopt("v:")` của Bash `printf`), và `printf -v AL_VER[0] ...`.
   - `local -n r=AL_VER`, `typeset -n r=AL_VER`, và cờ gộp `declare -gn r=AL_VER` / `declare -rn r=AL_VER` (cùng `declare_internal` trong Bash).
   - `select AL_VER in 1.7.12; do ...` (cùng ngữ pháp gán biến lặp như `for AL_VER`).
   - Phép tăng/giảm không dùng `=`: `(( AL_VER++ ))`, `(( ++AL_VER ))`, `(( AL_VER-- ))`, `(( --AL_VER ))` (cả trong `$(( ... ))` và `let`).
   - `bash -ec "AL_VER=1.7.12"` / `sh -lc "AL_VER=1.7.12"` / `/bin/bash -c "AL_VER=1.7.12"` và `<(AL_VER=1.7.12 bash ops/cai_actionlint.sh)`.

### 5.3 `wp1894-r1-d1-f03` (`P1`, `VÁ SINH LỖI MỚI`) — `dac-ta-lexer-xung-dot-cu-phap-kho-that`

1. **Crash thật trên `ops/dung_goi_review.sh:186-221` do thiếu luật escape trong heredoc mở rộng `<<EOF`:**
   - Đo bằng `probe_lex_sh.py` trên đúng `master@c5e52890`: chế độ bám sát §2 (`handle_heredoc_esc=False`) báo lỗi **`ERR ops/dung_goi_review.sh: LexErr('unclosed backtick in heredoc')`**!
   - Nguyên nhân: `ops/dung_goi_review.sh:189-219` chứa **22 dấu `` \` ``** (11 cặp, ví dụ dòng 189 `` Sinh boi \`ops/dung_goi_review.sh\` luc \`$GIO\`. `` và dòng 199 `` \`<cong-cu> --version\` ``). Nếu không xử lý escape của heredoc mở rộng, dấu `` ` `` đầu sau `\` mở nhầm chế độ command substitution `` `...` ``, và trong chế độ đó mọi `` \` `` phía sau bị xem là backtick lồng đã escape → không bao giờ đóng được cho tới cuối heredoc!
   - Ngược lại, bỏ qua `` ` `` khi có `\` đứng trước mà không đếm chuỗi `\` tuần tự sẽ bị **fail-open** trước `\\` + `` `pip install requests==1` `` hoặc `\\$(pip install requests==1)` (trong Bash, `\\` là một dấu `\` literal nên `$(...)`/`` `...` `` kế tiếp vẫn thực thi!).
   - **Cách sửa:** nêu rõ trong §2: thân heredoc mở rộng phải được quét tuần tự với luật escape Bash (`\\`, `\$`, `` \` ``, `\<newline>` — lưu ý `\"` **không** phải escape trong heredoc) và đệ quy kiểm đủ cả 4 dạng `$(...)`, `` `...` ``, `${...}`, `$((...))`. Bật `handle_heredoc_esc=True` trong `probe_lex_sh.py` → `ops/dung_goi_review.sh` qua sạch `0` lỗi!
2. **Thiếu process substitution `<(...)` và `>(...)` — hiện diện tại 5 vị trí trên 3/6 script đích:**
   - Đo trên kho thật: `ops/cai_cong_cu.sh:109` (`done < <("${PY[@]}" -c '...')`), `ops/cai_cong_cu.sh:136` (`done < <(printf ...)`), `ops/codex_cloud_setup.sh:60` (`grep -vxF -f <(printf ...) "$f" >> "$tam"`), `ops/environment/update-linux.sh:314,408` (`read ... < <(printf ...)`).
   - `probe_semantics.py` đo với `handle_procsub=False`: `done < <(...)` bị tách thành `['done', '<', '<']` (chuyển hướng rỗng liên tiếp), và `grep -vxF -f <(...) "$f" >> "$tam"` bị chẻ thành 3 câu lệnh rời. Bổ sung `<(...)` / `>(...)` vào `lex_sh` giải quyết cả tương thích kho thật lẫn đường vượt rào `cat <(pip install ...)`.
3. **Thiếu cân bằng ngoặc cho lệnh số học độc lập `(( ... ))` — hiện diện tại 16 dòng trên 2 script đích:**
   - `ops/cai_actionlint.sh:72`: `if [ "${#MT_CHUAN}" -gt 4 ] || (( 10#$MT_CHUAN < 1 || 10#$MT_CHUAN > 1800 )); then`
   - `ops/environment/update-linux.sh`: 15 dòng (`248, 259, 433, 445, 450, 474, 482, 490, 511, 527, 531, 556, 579, 587, 593`), đáng chú ý dòng 259 `if (( (latest || persist_path) && ! apply )); then` (ngoặc lồng).
   - §2 mục 3 mới chỉ nêu cân bằng ngoặc cho `$(( ... ))`. Cần bổ sung nhận diện cân bằng ngoặc cho cả lệnh số học độc lập `(( ... ))` để `<`/`>`/`<<` bên trong không bị hiểu nhầm thành chuyển hướng I/O hoặc heredoc.
4. **Điểm tinh chỉnh ở Nhóm 1 (`step.if`, `shell`) và `A1(d)`:**
   - Trong §4 Nhóm 1: xác định bước khóa rõ Windows qua `step.if` phải loại trừ điều kiện có `||` (vd `runner.os == 'Windows' || runner.os == 'Linux'` vẫn chạy trên Linux, không được bỏ qua ở `B2a-2a`), và chuẩn hóa `shell` theo basename token đầu cho cả `bash`/`sh` (vd `bash -e {0}`), tương xứng với `pwsh`/`powershell` kèm tham số.
   - Trong `A1(d)`: ca dương `uv) python -m pip install uv ;;` cần ghi rõ chạy với tập ngoại lệ của `update-linux.sh` (hoặc đổi gói sang `PyYAML==6.0.3` cho ca tổng quát), tránh mâu thuẫn với luật không ngoại lệ `uv` ở mặc định.

### 5.4 `wp1894-r1-d1-f06` (`P2`, `VÁ SINH LỖI MỚI`) — `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech`

Đo trực tiếp từng con trỏ `file:line` trong `wp1894-r2.md` trên `master@c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` (`verify_citations.py`):

| Vị trí trong `wp1894-r2.md` | Con trỏ ghi trong `r2` | Nội dung thật tại dòng `r2` trỏ | Số dòng ĐÚNG trên `master@c5e52890` |
|---|---|---|---|
| Dòng 32 | `ops/cong_cu.py:322` | `print(ct["lenh"])` | **`:320`** (`ct = cai if "lenh" in cai else cai.get(nen)`) |
| Dòng 34, 46, 100 | `ops/dung_goi_review.sh:187` | `# EVIDENCE — goi hien vat cho reviewer` | **`:186`** (`cat > "$R/EVIDENCE.md" <<EOF`) |
| Dòng 34, 43 | `ops/cai_cong_cu.sh:106-109` | L106–108 là vòng `while` | **`:109-112`** (và **`:49-51`**) mới là chuỗi nhiều dòng |
| Dòng 34, 43, 44 | `.claude/hooks/session-start.sh:102-108` và `:560,574` | L108 là comment; L560, L574 là `echo` | Chuỗi nhiều dòng **`:99-104`** (cùng `120-134`, `291-298`, `545-555`); `<<<` tại **`:563,580`** |
| Dòng 34, 44, 99 | `ops/environment/update-linux.sh:11-252` và `:262,545` | L252 là `--latest)`; L262 `[[ -n "$repo" ]]`; L545 `bash ops/cai_cong_cu.sh` | `<<'UPDATER_SELFTEST'` là **`:11-243`**; `<<<` tại **`:264,554`** |
| Dòng 34, 44 | `.github/workflows/ops-don-ref.yml:194,326,357,362` | L194 là `if`; L326, L357 là comment; L362 là `echo` | `<<<` tại **`:207,369,395,400`** |
| Dòng 34, 43 | `.github/workflows/ci.yml:899-922` | L899–900 là comment; L922 là `echo $$ > ...` | Nháy kép lồng trong `gate-ops[13]` tại **`:906,907,928`** |
| Dòng 36, 105 | `ops/vm/cap-nhat-cong-cu.ps1:465` | `# So PHÂN BIỆT hoa/thường (-cne)...` | `$ghim.actionlint` tại **`:473`** (L403, 419, 437, 489 đã đúng) |

*(Mọi con trỏ còn lại trong `r2` đã kiểm khớp 100%: `.claude/dev/launcher.py:3766`, `scripts/tl_fetch.sh:104,151`, `ops/do_sigpipe.sh:127`, `.claude/dev/chay-cong-windows.ps1:172-184`, `ops/cai_actionlint.sh:70,241`, `ops/cai_cong_cu.sh:8,99,203,221`, `.claude/hooks/session-start.sh:71,218,501,601`, `ops/codex_cloud_setup.sh:74,75`, `ops/environment/update-linux.sh:308,375,402,489,491,492,500,505,516,615`, `ops/dung_goi_review.sh:95,123-125,141,164`.)*

---

## 6. Bảng lệnh kiểm chứng, vệ sinh workspace & giới hạn phép đo

| Phép đo | Lệnh / công cụ | Mã thoát | Kết quả |
|---|---|---:|---|
| Exact `HEAD`, `tree`, `shallow` | `git -C C:\Users\ThangHD\tl-work\wp1894-review rev-parse HEAD "HEAD^{tree}" --is-shallow-repository` | `0` | `passed`: `c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` / `9d34437d4184bd8c4f23d4f3023f82962e9efd57` / `shallow=true` |
| Băm đặc tả & verdict lượt 1 | `hashlib.sha256` trên `wp1894-r2.md` và `dac_ta_1_ket_qua.json` | `0` | `passed`: `2018944d7ae6f2c3...cbbc443` và `6a0ff5442d04e726...eb9fda43` |
| Kiểm chứng OID `ADR-0053` & `ADR-0055` | `git cat-file -e <L>:...`, `<L>^1:...`, `merge-base --is-ancestor <L> HEAD` | `0` / `128` / `0` | `passed` (điều kiện 1–2 & ancestor); điều kiện 3 (`--first-parent` non-shallow) là `not_measured` |
| Quét 100% 15 workflow + `cong_cu.yaml` + 6 script `.sh` | `audit_d2.py`, `audit_d2_focus.py`, `audit_syntax_all.py`, `verify_citations.py` (`python -B`) | `0` | `passed`: xác minh toàn bộ 165 đích POSIX, mọi con trỏ dòng (phát hiện 8 con trỏ lệch) và mọi cấu trúc Bash |
| Chạy prototype `lex_sh` & kiểm ngữ nghĩa trên 165 đích thật | `probe_lex_sh.py`, `probe_semantics.py`, `list_pip_cmds.py` (`python -B`) | `0` | `passed` về phép đo: phát hiện crash `LexErr('unclosed backtick in heredoc')` trên `ops/dung_goi_review.sh`, `21` báo giả `pipefail` trên `basename pip*`, `5` vị trí `<(...)` và `16` dòng `(( ... ))`; bật đủ 3 cơ chế → `165/165` đích qua với `0` lỗi |
| Đối chứng Python `-c` `pip._internal` | `probe_py_cli.py` (`"C:\Program Files\Python312\python.exe" -B`) | `0` | `passed`: `python -B -c "import pip._internal.cli.main as m; raise SystemExit(m.main(['--version']))"` → `rc=0`, `pip 25.0.1` |
| Đọc comment sổ `#issuecomment-8041685829` trên GitHub | Không gọi mạng LIVE theo ràng buộc phiên | — | `not_measured` |
| Xác thực `verdict_lop.v1` (`--truoc`) | `"C:\Program Files\Python312\python.exe" -B C:\Users\ThangHD\tl-work\wp1894-review\.claude\dev\packet_loop.py kiem-verdict --truoc C:\Users\ThangHD\tl-work\wp1894-bundle-d2\dac_ta_1_ket_qua.json C:\Users\ThangHD\tl-work\wp1894-runs-d2\71ad9065\ket-qua.json` | `0` | `passed`: `kiem-verdict HỢP LỆ: wp1894 dac_ta-2 ket_luan=changes_requested` (`sha256=e8d422b78eef3720481a037fdf886bd026b7053fc85c11aa516fd569472f367a`, `6475` byte, UTF-8 LF, không BOM) |
| Vệ sinh checkout chỉ-đọc | `git -C C:\Users\ThangHD\tl-work\wp1894-review status --porcelain --ignored` | `0` | `passed`: `0` dòng (`snapshot_ket_qua=sach`, `tep_doi_tong=0`, `HEAD`/`tree` bất biến) |

**Giới hạn phép đo (`PROTOCOL_DA_PHIEN.md` §8.2):** Ảnh chụp `git status --porcelain --ignored` và `HEAD`/`tree` ở đầu/cuối phiên xác nhận không có khác biệt quan sát được tại hai mốc (tự nó không phải chứng minh hình thức về lịch sử syscall trung gian). Điều kiện 3 của `ADR-0053`/`ADR-0055` (`--first-parent` trên clone không shallow) và nội dung comment GitHub `#issuecomment-8041685829` là `not_measured` do kho chỉ-đọc là shallow clone và phiên không gọi mạng LIVE. Toàn bộ tập lệnh đối chứng tạm nằm ngoài kho tại `C:\Users\ThangHD\tl-work\wp1894-bundle-d2\`.
