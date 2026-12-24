# Báo cáo Review Đặc tả Độc lập — `wp1894` (`revision: 3`, Lượt `dac_ta-3`)

## 1. Thông tin định danh, phạm vi đo và kết luận

- **Kết luận (`ket_luan`):** `changes_requested` (**0** P0 · **1** P1 · **1** P2 · **1** P3; đóng thêm **1/4** lớp mở từ `dac_ta-2` là `f03` `ĐÃ VÁ THẬT`, còn **3** lớp mở `f01`/`f02`/`f06` mang nhãn `VÁ HỜ` với **7** biểu hiện cụ thể; xác nhận **2** lớp đã đóng từ `dac_ta-2` là `f04`/`f05` không hồi quy).
- **Đối tượng review (EXACT):**
  - Tệp đặc tả: `C:\Users\ThangHD\tl-work\wp1894-bundle-d3\wp1894-r3.md`
  - `spec_sha256` đo trực tiếp: `b6a4cbd8eaa8976239e6e891c8c8006e8a935d77e51be5ab4f283fd000d77b84` (khớp exact)
  - Kho chỉ-đọc: `C:\Users\ThangHD\tl-work\wp1894-review`
  - `base_sha` (`HEAD`) đo trực tiếp: `c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` (khớp exact)
  - `tree` (`HEAD^{tree}`) đo trực tiếp: `9d34437d4184bd8c4f23d4f3023f82962e9efd57` (khớp exact)
  - Verdict lượt 2 đối chiếu (`--truoc`): `C:\Users\ThangHD\tl-work\wp1894-bundle-d3\dac_ta_2_ket_qua.json` (`sha256: e8d422b78eef3720481a037fdf886bd026b7053fc85c11aa516fd569472f367a`, khớp exact)
- **Danh tính Reviewer:**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Phiên mới độc lập, chỉ-đọc hoàn toàn trên `C:\Users\ThangHD\tl-work\wp1894-review`, không gọi mạng LIVE, không chạy `scripts/tl.py --selftest`, mọi tập lệnh đối chứng đặt ngoài kho tại `C:\Users\ThangHD\tl-work\wp1894-bundle-d3\` và chạy bằng `"C:\Program Files\Python312\python.exe" -B` với `PYTHONDONTWRITEBYTECODE=1`.
- **Thời điểm verdict (UTC):** `2026-12-24T18:50:15Z` (lớn hơn ngặt `2026-12-24T18:10:00Z` của `dac_ta-2`)
- **Tệp verdict máy đọc (`verdict_lop.v1`):** `C:\Users\ThangHD\tl-work\wp1894-runs-d3\65579880\ket-qua.json`

> **Lưu ý tác động `ADR-0069` Q2 / Q3 / Q4 (ghi nhận thực đo cho phiên điều phối):**
> 1. **Dừng cứng theo `ADR-0069` Q4 mục 3 (lần xuất hiện thứ `5`):** Cả hai lớp kế thừa từ `#1882` — `bo-tach-pip-fail-open-duong-dan-va-cu-phap` (`wp1894-r1-d1-f01`, `P1`) và `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` (`wp1894-r1-d1-f02`, `P2`) — đều đi từ khởi điểm `2` (`#1882`) → `3` (`dac_ta-1`) → `4` (`dac_ta-2`) → **`5` (`dac_ta-3`)**. Theo `ADR-0069` Q4 mục 3, chạm mốc **`5`** là **dừng cứng** (không ghi sổ `xet_lai_cach_lam` để vá tiếp trên `wp1894`).
> 2. **Dừng cứng theo `ADR-0069` Q4 mục 4 (hội tụ `|F|/|U| < 50%` hai chuyển tiếp liên tiếp trong `loai=dac_ta`):**
>    - Chuyển tiếp `dac_ta-1 → dac_ta-2`: đóng `2/6` lớp (`33,3% < 50%`) — lần 1.
>    - Chuyển tiếp `dac_ta-2 → dac_ta-3`: đóng `1/4` lớp (`25,0% < 50%`) — lần 2 liên tiếp.
> 3. **Trần revision (`ADR-0069` Q2):** `wp1894` đã đi qua đủ `3/3` revision đặc tả; cùng với dừng cứng Q4 mục 3–4, theo `ADR-0069` Q3 mục 2, `wp1894` dừng và phiên điều phối tự quyết tách/tái thiết kế sang packet kế nhiệm (ghi mục sổ `uy_quyen_quyet_dinh.v1` loại `khac` theo `ADR-0067`; không hỏi chủ kho trừ `E1`, `E3`, `E4`, `E5`).
> 4. **Gốc cấu trúc vì sao 2 lớp kế thừa lặp đến lần 5:** Thay vì liệt kê danh sách mẫu cấm (`^-mpip...$`, `-c <code>` rời, `c_idx + 1`, tiền lọc chuỗi con `pip`/`AL_VER`, một dòng `declare -n r=AL_VER`), bản kế nhiệm chỉ cần thay bằng **4 nguyên tắc cấu trúc đóng** ở Mục 5.4 bên dưới (bộ phân tích cờ ngắn CPython ~15 dòng, đệ quy vô điều kiện trên literal tĩnh của `eval`/shell `-c` theo vị trí đối số sau `--`/cờ, cấm toàn bộ `declare`/`local`/`typeset` có cờ `n`, và giữ kiểm expansion trên đích chuyển hướng I/O) — đã kiểm chứng `0` báo giả trên `165/165` đích POSIX kho thật.
> 5. **Giới hạn đo ngoài kho:** Các bình luận mục sổ `xet_lai_cach_lam` trên GitHub (`#issuecomment-8041685829`, `#issuecomment-8042683589`) là `not_measured` (ràng buộc không gọi mạng LIVE).

---

## 2. Preflight, xác nhận không hồi quy `f04`/`f05` & tuân thủ ADR

| Hạng mục | Trạng thái | Bằng chứng đo trực tiếp |
|---|---|---|
| Exact `HEAD` / `tree` / `spec_sha256` / `--truoc` | `passed` | `HEAD=c5e52890c1f0d0080e0e196d69d43f436c9c7c2f`, `tree=9d34437d4184bd8c4f23d4f3023f82962e9efd57`, `wp1894-r3.md` `sha256=b6a4cbd8eaa8976239e6e891c8c8006e8a935d77e51be5ab4f283fd000d77b84`, `dac_ta_2_ket_qua.json` `sha256=e8d422b78eef3720481a037fdf886bd026b7053fc85c11aa516fd569472f367a` |
| Dòng khai `ADR-0055` (`d2e3052d479d140b7e7b91df41ec4914fab7d544`) | `passed` (điều kiện 1–2 & ancestor) · `not_measured` (điều kiện 3) | `cat-file -e <L>:docs/adr/0055-tran-loi-goi-codex-len-muoi.md` `rc=0`; `<L>^1:...` `rc=128`; `merge-base --is-ancestor <L> HEAD` `rc=0`. `--is-shallow-repository = true` nên điều kiện 3 (`--first-parent` trên clone không shallow) là `not_measured`. |
| Dòng khai `ADR-0053` (`8ab100793df9831505f495543a74044b91c2c9ab`) | `passed` (điều kiện 1–2 & ancestor) · `not_measured` (điều kiện 3) | `cat-file -e <L>:docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md` `rc=0`; `<L>^1:...` `rc=128`; `merge-base --is-ancestor <L> HEAD` `rc=0`. Điều kiện 3 `not_measured` do shallow clone. |
| Không hồi quy `f04` (`vuot-tran-kich-thuoc-adr0053-khong-kha-thi`, đã đóng ở `dac_ta-2`) | `passed` (không hồi quy, biên hẹp) | `wp1894-r3.md` giữ nguyên Stable Slice `B2a-2a` thuần Bash/POSIX (`1` tệp duy nhất `ops/tool_manager/test_ghim_sh.py <= 450` dòng), nhánh PowerShell vẫn chuyển trọn sang `B2a-2b`. Các bổ sung của `r3` (escape `<<EOF`, `<(...)`, `(( ))`, `printf -vAL_VER`/`select`/`AL_VER++`) thêm ước tính ~20–25 dòng so với `r2`; vẫn khả thi dưới trần `450` dòng nếu viết gọn theo phong cách `ops/tool_manager/test_khoa_thuc_te.py` (`349` dòng), dù biên rất sát (`~430–448` dòng — khi tách sang packet kế nhiệm theo `ADR-0069`, có thể cân nhắc giữ trần hoặc tách helper `lex_sh` riêng để đỡ chật). |
| Không hồi quy `f05` (`lech-luat-dung-cung-adr0069-trong-dac-ta`, đã đóng ở `dac_ta-2`) | `passed` (không hồi quy) | Đối chiếu từng câu `## Nguồn và thẩm quyền` (`hinh_dang_ke_thua` L21–23 cập nhật đúng mốc `4` tại `dac_ta-2`) và `## Chặn` (L142) với `docs/adr/0069-dung-som-vong-va.md` Q2/Q3/Q4/Q6: khớp 100%, không mâu thuẫn mới. |
| Phân loại `review_class: sensitive`, `windows: required` | `passed` | Khớp `PROTOCOL_DA_PHIEN.md` §8 và `ADR-0060` M3. |

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`dac_ta-2 → dac_ta-3`, 4/4 finding còn mở)

| Finding ID lượt trước | `class_slug` | Nhãn đối chiếu (`PROTOCOL` §8) | Mức `dac_ta-3` | Bằng chứng tự đo của Reviewer |
|---|---|---|---|---|
| `wp1894-r1-d1-f01` | `bo-tach-pip-fail-open-duong-dan-va-cu-phap` | **`VÁ HỜ`** | `P1` | Đã vá tốt cả 3 biểu hiện nêu đích danh ở `dac_ta-2`: (i) `MAU_TEN_PIP`/`MAU_MPIP`/`MAU_MOD_PIP` cho `0` báo giả trên `21` vị trí `set -euo pipefail` và khớp đủ `33/33` lệnh `pip install` thật trên `165/165` đích POSIX (`audit_r3_proto.py`); (ii) đã thêm `<(...)`/`>(...)`, `${...}`/`$((...))`, `bash -ec`/`sh -lc`/`/bin/bash -c`/`dash -c`; (iii) đã siết loại trừ #3 thành `code.strip() == "import pip"`. **NHƯNG cơ chế cùng lớp vẫn hở nghiêm trọng (đã chạy thật trên Python 3.12 + mô phỏng sát đặc tả `audit_r3_adversarial.py`):** (1) `MAU_MPIP = r"^-mpip(?:[0-9.]*\|\..+)?$"` (L60) và luật Python (L70/L72) **bỏ lọt mọi cờ ngắn CPython gộp với `-m`**: chạy thật `"C:\Program Files\Python312\python.exe"` với `-Bmpip --version`, `-Ompip --version`, `-Bumpip --version`, `-Impip --version`, `-Empip --version`, `-Bmpip.__main__ --version` đều trả **`rc=0`, `pip 25.0.1`**, nhưng cả 6 lọt sạch qua `MAU_MPIP` lẫn fallback; (2) luật `-c <code>` ở L67 chỉ khớp cờ `-c` tách rời, **bỏ lọt cờ ngắn gộp `-Bc` và mã dính `-c"..."` / `-Bc"..."`**: chạy thật Python 3.12 cả 3 lệnh `python -Bc "import pip._internal.cli.main as m; ..."`, `python -c"import pip._internal..."`, `python -Bc"import pip._internal..."` đều trả **`rc=0`, `pip 25.0.1`** và lọt sạch qua cả L67 lẫn fallback; (3) luật `shell -c` ở L63 đòi *"đối số chuỗi lệnh tiếp theo"* + tiền lọc chuỗi con *"nhắc `pip` hoặc `AL_VER`"* nên lọt `bash -c -- "pip install requests==1"`, `bash -c -e "pip install requests==1"`, `bash -c 'p"i"p install requests==1'` và `bash -c 'p\ip install requests==1'`. |
| `wp1894-r1-d1-f02` | `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` | **`VÁ HỜ`** | `P2` | Đã vá sạch nhóm `ops/cong_cu.yaml` (`k.upper() == "AL_VER"` trên cả `cai.moi_truong` lẫn `cai.{linux,macos,windows}.moi_truong`, L107) và các biểu hiện `printf -vAL_VER`, `printf -v AL_VER[...]`, `local -n`/`typeset -n`/`declare -gn`/`-rn`, `select AL_VER`, `bash -ec`/`sh -lc`/`dash -c`, `<(...)`, `AL_VER++`/`--` (L83). **NHƯNG còn hở 3 đường cùng cơ chế trong đặc tả `r3`:** (1) dùng chung bộ điều phối `eval`/shell `-c` ở L63 & L83 (*"đối số chuỗi lệnh tiếp theo"* + tiền lọc chuỗi con *"nhắc `AL_VER`"*), nên `bash -c -- "true; AL_VER=1.7.12"`, `bash -c -e "true; AL_VER=1.7.12"`, `bash -c 'AL_V"E"R=1.7.12'` và `eval 'AL_V"E"R=1.7.12'` lọt sạch qua `kiem_gan_al_ver_sh` (`audit_r3_adversarial.py`); (2) kiểm nameref L83 chỉ bắt gán một bước `declare -n r=AL_VER`, để hở nameref hai bước `declare -n r; r=AL_VER; r=1.7.12` (trong khi quét `165/165` đích POSIX kho thật cho thấy **`0`** lệnh `declare`/`local`/`typeset` nào dùng cờ `n` → cấm toàn bộ cờ `n` là `0` báo giả); (3) §2 L53 yêu cầu tách đối số đích chuyển hướng I/O (`>`, `>>`, `<`, `<<<`) ra khỏi câu lệnh mà không chốt giữ lại phần `expansions` cho `kiem_gan_al_ver_sh` (L82), nên khi tách theo đúng L53 thì `echo hi > "${AL_VER:=1.7.12}"` và `cat <<< "${AL_VER:=1.7.12}"` dễ bị vứt mất trước khi kiểm (thực tế đã lọt trong nguyên mẫu bám sát L53). |
| `wp1894-r1-d1-f03` | `dac-ta-lexer-xung-dot-cu-phap-kho-that` | **`ĐÃ VÁ THẬT`** | — (`dong`) | Đo độc lập bằng `audit_r3_proto.py` và `audit_r3_adversarial.py` trên trọn **165/165 đích POSIX** của `master@c5e52890` (`141` bước workflow POSIX + `18` lệnh `ops/cong_cu.yaml` + `6` script `.sh`, cộng `1` bước `shell: cmd` sạch): **`0` lỗi lex, `0` báo giả, `A2` đạt 100%** (`ci_pip_pkgs = {'jsonschema', 'pyyaml', 'ruff'}`, `cc_pip_pkgs = {'jsonschema', 'pyyaml'}`, `bam_ghim()` đúng 3 nhánh `1.7.7`). Toàn bộ 4 điểm của `dac_ta-2` đã đóng sạch: (a) luật escape tuần tự heredoc mở rộng `<<EOF` (`\\`, `\$`, `` \` ``, `\<newline>`; `\"` không escape; quét đủ 4 dạng) cho `ops/dung_goi_review.sh:186-221` qua `0` lỗi đồng thời chặn `\\$(pip install ...)`, `\\` + `` `pip install ...` ``, `\"$(pip install ...)\"`; (b) `<(...)`/`>(...)` phủ sạch 5/5 vị trí kho thật và chặn `cat <(python -m pip install ...)`; (c) `(( ... ))` cân bằng ngoặc phủ `ops/cai_actionlint.sh:72` và toàn bộ các dòng `(( ... ))` trong `update-linux.sh`, đồng thời fail-closed trên `((pip install ...); (true))`; (d) `step.if` từ chối `||`, chuẩn hóa basename token đầu của `shell` (`bash -e {0}`), và làm rõ ngữ cảnh ngoại lệ `update-linux.sh` ở `A1(d)`. |
| `wp1894-r1-d1-f06` | `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech` | **`VÁ HỜ`** | `P3` | Đã đối chiếu trực tiếp toàn bộ **33/33 con trỏ `file:line` duy nhất** (`45` lần xuất hiện) và mọi số dòng trong ngoặc của `wp1894-r3.md` trên `master@c5e52890` (`verify_r3_citations.py`, `verify_r3_claims.py`): **100% con trỏ `file:line` (kể cả 8 nhóm con trỏ sai từ `r2`) đã khớp chính xác từng dòng**, và các số đếm chính (`15` workflow, `165` đích POSIX, `21` `pipefail`, `5` `<(...)`, `5` `<<'PY'`, `3` nhánh `bam_ghim`) đều đúng. **NHƯNG còn 2 con số đếm định lượng trong văn xuôi chép lại từ báo cáo `dac_ta-2` bị lệch so với kho thật `master@c5e52890` (hạ mức từ `P2` xuống `P3` vì không ảnh hưởng neo test hay hợp đồng mã):** (1) `wp1894-r3.md` L29, L50, L115 ghi `22 dấu \` ` tại `ops/dung_goi_review.sh:189-219`, nhưng đo trực tiếp có **`42` dấu `` \` `` (`21` cặp)** trên 12 dòng (`L189–199`: `22` dấu, `L213–219`: `20` dấu); (2) `wp1894-r3.md` L29, L45, L114 ghi `15 dòng` `(( ... ))` ở `ops/environment/update-linux.sh`, nhưng đo trực tiếp ngoài `<<'UPDATER_SELFTEST'` (`> L243`) có **`16` dòng** (thiếu dòng `362`: `if (( ! apply )); then`). |

---

## 4. Bảng lớp (`bang_lop` — `ADR-0068` Q1 / `ADR-0069` Q5 / `PROTOCOL_DA_PHIEN.md` §8.3)

Theo `ADR-0069` Q5 ràng buộc chéo #3, `bang_lop` lượt `dac_ta-3` gồm đúng **4 lớp** (4 lớp `mo` ở lượt liền trước `dac_ta-2`, không phát sinh lớp mới; 2 lớp `f04`/`f05` đã `dong` từ `dac_ta-2` đã kiểm không hồi quy ở Mục 2): **1** `dong` (`f03`), **3** `mo` (`f01` `P1`, `f02` `P2`, `f06` `P3`), tổng **7 biểu hiện** cụ thể.

| `class_slug` | Số lần xuất hiện (gồm kế thừa `#1882`) | Finding IDs lượt này | Số biểu hiện | Mức cao nhất còn mở | Trạng thái | Cách vá cấu trúc chung theo lớp (cho packet kế nhiệm) | Phép kiểm đóng lớp |
|---|---:|---|---:|---|---|---|---|
| `bo-tach-pip-fail-open-duong-dan-va-cu-phap` | `5` (`2→3→4→5`, **dừng cứng Q4#3**) | `wp1894-r1-d1-f01` | 3 | `P1` | `mo` | (1) Thay regex cứng `^-mpip...$` và kiểm `-c` rời bằng **bộ phân tích cờ ngắn CPython** (duyệt từng ký tự sau `-`: cờ không đối số `BbdEiIOPqSsuv` + chữ số của `py -3`, `W`/`X` ăn phần còn lại hoặc token kế, `m` ăn phần còn lại hoặc token kế làm tên module khớp `MAU_MOD_PIP`, `c` ăn phần còn lại hoặc token kế làm mã Python — đóng trọn `-Bmpip`, `-Ompip`, `-Bumpip`, `-Bc`, `-c"..."`, `-Bc"..."`), kèm nâng fallback `MAU_MPIP` lên `^-[A-Za-z]*mpip(?:[0-9.]*\|\..+)?$`; (2) trong `eval`/shell `-c`, đọc đúng đối số lệnh đầu tiên sau mọi tùy chọn và `--` (không cứng `c_idx + 1`), và **đệ quy vô điều kiện** mọi chuỗi literal tĩnh vào `lex_sh` + cả hai bộ kiểm (chỉ giữ điều kiện lọc `pip`/`AL_VER` cho chuỗi động). | Đạt `0` báo giả trên `165/165` đích POSIX thật (đã đo bằng `probe_extra_checks.py`), đồng thời `A4(1)` chặn sạch `python -Bmpip install requests==1`, `python -Bc "import pip._internal..."`, `python -c"import pip._internal..."`, `bash -c -- "pip install requests==1"`, `bash -c -e "pip install requests==1"`, `bash -c 'p"i"p install requests==1'`. |
| `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` | `5` (`2→3→4→5`, **dừng cứng Q4#3**) | `wp1894-r1-d1-f02` | 3 | `P2` | `mo` | (1) Dùng chung bộ xử lý `eval`/shell `-c` đã sửa ở trên (sau `--`/cờ + đệ quy vô điều kiện trên literal tĩnh) để chặn `bash -c -- "true; AL_VER=1.7.12"`, `bash -c -e ...`, `bash -c 'AL_V"E"R=1.7.12'`; (2) cấm **toàn bộ** `declare`/`local`/`typeset` có cụm cờ ngắn chứa `n` (nameref, `0/165` đích kho thật dùng) thay vì chỉ bắt `=AL_VER` trên cùng dòng; (3) chốt rõ `lex_sh` giữ/quét mọi token đích chuyển hướng (`>`, `>>`, `<`, `<<<`) cho `${AL_VER:=...}`/`${AL_VER=...}` trước khi tách khỏi đối số lệnh (cùng các toán tử `<<=`/`>>=`/`&=`/`^=`/`|=` trong số học). | Đạt `0` báo giả trên `165/165` đích POSIX thật, đồng thời `A4(2)` chặn `bash -c -- "true; AL_VER=1.7.12"`, `bash -c 'AL_V"E"R=1.7.12'`, `declare -n r; r=AL_VER; r=1.7.12`, `echo hi > "${AL_VER:=1.7.12}"`, `cat <<< "${AL_VER:=1.7.12}"`. |
| `dac-ta-lexer-xung-dot-cu-phap-kho-that` | `2` (`1→2`, đã đóng) | — | 0 | `null` | `dong` | Đã đóng hoàn toàn ở `r3`: `lex_sh` phủ đủ escape `<<EOF`, `<(...)`/`>(...)`, `(( ... ))` cân bằng ngoặc, `step.if` cấm `||`, chuẩn hóa basename `shell`, ngữ cảnh `update-linux.sh` ở `A1(d)`. | Đã đo bằng `audit_r3_proto.py` trên `165/165` đích POSIX thật (`0` lỗi lex, `0` báo giả) và `audit_r3_adversarial.py`. |
| `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech` | `3` (`1→2→3`) | `wp1894-r1-d1-f06` | 1 (2 con số đếm) | `P3` | `mo` | Sửa 2 con số mô tả trong văn xuôi chép từ báo cáo `dac_ta-2` cho khớp phép đo trực tiếp trên `master@c5e52890`: `22` → `42` dấu `` \` `` (`21` cặp) tại `ops/dung_goi_review.sh:189-219`, và `15` → `16` dòng `(( ... ))` runtime (`248,259,362,433,...`) tại `ops/environment/update-linux.sh`. | Kiểm tự động 100% con trỏ `file:line` và con số định lượng trên kho thật khớp tuyệt đối. |

---

## 5. Chi tiết bằng chứng chạy được & khuyến nghị cấu trúc cho packet kế nhiệm

### 5.1 `wp1894-r1-d1-f01` (`P1`, `VÁ HỜ`) — `bo-tach-pip-fail-open-duong-dan-va-cu-phap`

1. **Bằng chứng chạy thật trên Python 3.12 (`probe_bypasses_and_proto.py`) — cờ ngắn gộp `-m` và `-c` / mã dính `-c`:**
   Chạy trực tiếp `"C:\Program Files\Python312\python.exe"`:
   - `python -Bmpip --version` → **`rc=0`**, `pip 25.0.1 from C:\Program Files\Python312\Lib\site-packages\pip (python 3.12)`
   - `python -Ompip --version` → **`rc=0`**, `pip 25.0.1 ...`
   - `python -Bumpip --version` → **`rc=0`**, `pip 25.0.1 ...`
   - `python -Impip --version` → **`rc=0`**, `pip 25.0.1 ...`
   - `python -Empip --version` → **`rc=0`**, `pip 25.0.1 ...`
   - `python -Bmpip.__main__ --version` → **`rc=0`**, `pip 25.0.1 ...`
   - `python -Bc "import pip._internal.cli.main as m; raise SystemExit(m.main(['--version']))"` → **`rc=0`**, `pip 25.0.1 ...`
   - `python -c"import pip._internal.cli.main as m; raise SystemExit(m.main(['--version']))"` → **`rc=0`**, `pip 25.0.1 ...`
   - `python -Bc"import pip._internal.cli.main as m; raise SystemExit(m.main(['--version']))"` → **`rc=0`**, `pip 25.0.1 ...`

   Khi chạy nguyên mẫu bám sát từng chữ `wp1894-r3.md` L60 (`MAU_MPIP = r"^-mpip(?:[0-9.]*|\..+)?$"`), L67 (`-c <code>`), L70 và L72 (`audit_r3_adversarial.py`), **cả 7 biến thể `install requests==1` tương ứng đều LỌT HOÀN TOÀN (`ESCAPED`)** vì không khớp `MAU_MPIP`, không khớp `-c` rời, và không có token nào khớp `MAU_TEN_PIP`/`MAU_MOD_PIP` ở fallback.

2. **Khe hở trong đặc tả `eval` / `shell -c` tại `wp1894-r3.md` L63 (`audit_r3_adversarial.py`):**
   - L63 quy định: *"...kèm bất kỳ cụm cờ ngắn nào khớp `-[A-Za-z]*c[A-Za-z]*` ... và **đối số chuỗi lệnh tiếp theo**: với chuỗi literal tĩnh **nhắc `pip` (không phân biệt hoa thường) hoặc `AL_VER`**, đệ quy chạy `lex_sh`..."*
   - Kết quả đo trên nguyên mẫu bám sát L63:
     - `bash -c -- "pip install requests==1"` → **`ESCAPED`** (token ngay sau `-c` là `--`, không phải chuỗi lệnh).
     - `bash -c -e "pip install requests==1"` → **`ESCAPED`** (token ngay sau `-c` là `-e`, không phải chuỗi lệnh).
     - `bash -c 'p"i"p install requests==1'` và `bash -c 'p\ip install requests==1'` → **`ESCAPED`** (chuỗi literal thô không chứa chuỗi con `pip` trước khi `lex_sh` lột nháy/escape).
   - Phép đo kho thật (`probe_extra_checks.py`): trong toàn bộ `165` đích POSIX chỉ có duy nhất **`1`** lệnh `shell -c` literal tĩnh (`ops/environment/update-linux.sh` `bash -c`), và đệ quy vô điều kiện vào `lex_sh` cho kết quả `3 cmds, 1 ariths → 0 lỗi, 0 báo giả`. Do đó không có lý do kỹ thuật nào để tiền lọc chuỗi literal tĩnh theo chuỗi con `pip`/`AL_VER`.

### 5.2 `wp1894-r1-d1-f02` (`P2`, `VÁ HỜ`) — `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`

1. **Lọt qua `shell -c` / `eval` (cùng khe L63 & L83):**
   - `bash -c -- "true; AL_VER=1.7.12"`, `bash -c -e "true; AL_VER=1.7.12"`, `bash -c 'AL_V"E"R=1.7.12'`, `eval 'AL_V"E"R=1.7.12'` đều **`ESCAPED`** dưới đặc tả L63 + L83.
2. **Nameref hai bước (`declare -n r; r=AL_VER; r=1.7.12`):**
   - Đặc tả L83 chỉ bắt `declare`/`local`/`typeset` có cờ `n` khi gán thẳng `=AL_VER` trên cùng câu lệnh (`local -n r=AL_VER`). Nameref hai bước (`declare -n r; r=AL_VER; r=1.7.12`) tách thuộc tính `-n` khỏi câu lệnh gán `r=AL_VER`, nên **`ESCAPED`** trong `audit_r3_adversarial.py`.
   - Phép đo kho thật (`probe_extra_checks.py`): trên toàn bộ `165/165` đích POSIX có **`0`** câu lệnh `declare`/`local`/`typeset` dùng cụm cờ ngắn chứa `n`. Cấm tuyệt đối mọi khai báo nameref `-n` vừa ngắn gọn hơn, vừa đóng vĩnh viễn cả nameref 1 bước lẫn nhiều bước với `0` báo giả.
3. **Mất `expansions` của đích chuyển hướng I/O giữa §2 L53 và §3 L82:**
   - §2 L53 yêu cầu tách toán tử chuyển hướng và đối số tệp liền sau khỏi danh sách đối số lệnh, nhưng không nêu rõ phải giữ lại token đích chuyển hướng (gồm cả `<<<`) để `kiem_gan_al_ver_sh` kiểm `${AL_VER:=...}`/`${AL_VER=...}`. Khi triển khai thẳng theo L53 (`audit_r3_adversarial.py`), cả `echo hi > "${AL_VER:=1.7.12}"` lẫn `cat <<< "${AL_VER:=1.7.12}"` đều **`ESCAPED`**.

### 5.3 `wp1894-r1-d1-f06` (`P3`, `VÁ HỜ`) — `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech`

- **Toàn bộ `33/33` con trỏ `file:line` duy nhất (`45` lần xuất hiện) và mọi số dòng trong ngoặc đều KHỚP 100%** trên `master@c5e52890` (`verify_r3_citations.py`). Cả 8 nhóm con trỏ sai từ `r2` đã sửa chính xác.
- **2 con số đếm mô tả trong văn xuôi chép lại từ báo cáo `dac_ta-2` bị lệch** (`verify_r3_claims.py`, `verify_all_numbers_and_a4.py`):
  1. `ops/dung_goi_review.sh:189-219`: `r3` (L29, L50, L115) ghi **`22` dấu `` \` ``**; thực tế đo trên `master@c5e52890` là **`42` dấu `` \` `` (`21` cặp)** rải trên 12 dòng (`L189–199` có `22` dấu, `L213–219` có thêm `20` dấu).
  2. `ops/environment/update-linux.sh`: `r3` (L29, L45, L114) ghi **`15` dòng** `(( ... ))`; thực tế đo trên `master@c5e52890` (phần runtime sau `L243`, ngoài `<<'UPDATER_SELFTEST'`) là **`16` dòng** (`248, 259, 362, 433, 445, 450, 474, 482, 490, 511, 527, 531, 556, 579, 587, 593` — thiếu `L362: if (( ! apply )); then`).
- Đánh giá mức **`P3`** (hạ từ `P2`) vì đây chỉ là số đếm diễn giải trong văn xuôi, không sai số dòng neo và không ảnh hưởng trực tiếp tới khẳng định của `A1`–`A4`.

### 5.4 Khuyến nghị cấu trúc đóng lớp vĩnh viễn cho packet kế nhiệm (sau dừng cứng `ADR-0069`)

Đã kiểm chứng bằng `verify_all_numbers_and_a4.py` và `probe_extra_checks.py` (`0` báo giả trên `165/165` đích POSIX):
1. **Dùng bộ phân tích cờ ngắn CPython (~15 dòng)** cho mọi lời gọi interpreter Python (cờ không đối số `BbdEiIOPqSsuv` + chữ số của `py -3`; cờ `W`/`X` ăn phần còn lại hoặc token kế; cờ `m` ăn phần còn lại hoặc token kế làm tên module; cờ `c` ăn phần còn lại hoặc token kế làm mã Python; cờ lạ → fail-closed nếu nhắc `pip`), kết hợp `MAU_MPIP = r"^-[A-Za-z]*mpip(?:[0-9.]*|\..+)?$"`.
2. **Trong `eval` / `shell -c`:** bỏ qua mọi cờ tùy chọn (kể cả `-o <opt>`/`+o <opt>`) và `--` để lấy đúng đối số lệnh đầu tiên; **đệ quy vô điều kiện** mọi chuỗi literal tĩnh vào `lex_sh` + cả hai bộ kiểm (không tiền lọc chuỗi con `pip`/`AL_VER`).
3. **Với nameref:** cấm toàn bộ `declare`/`local`/`typeset` có cụm cờ ngắn chứa `n` (`0/165` đích thật).
4. **Với đích chuyển hướng I/O (`>`, `>>`, `<`, `<<<`, ...):** chốt rõ trong `lex_sh` giữ danh sách token chuyển hướng (hoặc quét `expansions` trên mọi token kể cả đích chuyển hướng) cho `kiem_gan_al_ver_sh`.

---

## 6. Bảng lệnh kiểm chứng, vệ sinh workspace & giới hạn phép đo

| Phép đo | Lệnh / tập lệnh | Mã thoát | Trạng thái & kết quả |
|---|---|---:|---|
| Exact `HEAD`, `tree`, `shallow` | `git -C C:\Users\ThangHD\tl-work\wp1894-review rev-parse HEAD "HEAD^{tree}" --is-shallow-repository` | `0` | `passed`: `c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` / `9d34437d4184bd8c4f23d4f3023f82962e9efd57` / `shallow=true` |
| Băm đặc tả `r3` & verdict `dac_ta-2` | `hashlib.sha256` trên `wp1894-r3.md` và `dac_ta_2_ket_qua.json` | `0` | `passed`: `b6a4cbd8...0d77b84` và `e8d422b7...472f367a` |
| Kiểm chứng OID `ADR-0053` & `ADR-0055` | `git cat-file -e <L>:...`, `<L>^1:...`, `merge-base --is-ancestor <L> HEAD` | `0` / `128` / `0` | `passed` (điều kiện 1–2 & ancestor); điều kiện 3 (`--first-parent` non-shallow) là `not_measured` |
| Đối chiếu `33/33` con trỏ `file:line` & con số định lượng | `verify_r3_citations.py`, `verify_r3_claims.py`, `verify_all_numbers_and_a4.py` (`python -B`) | `0` | `passed` (phép đo): `33/33` con trỏ `file:line` (`45` lần xuất hiện) khớp exact; phát hiện 2 con số mô tả lệch (`22→42` `` \` ``, `15→16` dòng `(( ))`) |
| Nguyên mẫu `lex_sh` + `A2` trên `165/165` đích POSIX thật | `audit_r3_proto.py`, `audit_r3_adversarial.py`, `probe_extra_checks.py` (`python -B`) | `0` | `passed` trên `165/165` đích (`0` lỗi lex, `0` báo giả trên 21 `pipefail`, `33/33` `pip install`, `ci_pip_pkgs={'jsonschema','pyyaml','ruff'}`, `cc_pip_pkgs={'jsonschema','pyyaml'}`); đối chứng tấn công phát hiện `15` mẫu lọt trên đặc tả `r3` |
| Thực thi thật CPython 3.12 cờ gộp/dính `-m`/`-c` | `probe_bypasses_and_proto.py` (`"C:\Program Files\Python312\python.exe" -B`) | `0` | `passed` (bằng chứng dương tấn công): `-Bmpip`, `-Ompip`, `-Bumpip`, `-Impip`, `-Empip`, `-Bmpip.__main__`, `-Bc`, `-c<dính>`, `-Bc<dính>` đều trả `rc=0`, `pip 25.0.1` |
| Thực thi thật Bash (`bash.exe`) trong sandbox Windows | `probe_bash.py` (`C:\Program Files\Git\bin\bash.exe`) | `3221225794` | `not_measured`: sandbox Windows chặn `NtCreateDirectoryObject(\BaseNamedObjects)` của MSYS2/WSL `bash.exe` (không bypass sandbox); hành vi Bash được phân tích tĩnh theo đặc tả POSIX/Bash |
| Đọc bình luận GitHub `#issuecomment-8041685829`, `#8042683589` | Không gọi mạng LIVE theo ràng buộc phiên | — | `not_measured` |
| Chạy `scripts/tl.py --selftest` trong kho chỉ-đọc | Cấm chạy theo ràng buộc mục 2.3 | — | `not_run` |
| Xác thực `verdict_lop.v1` (`--truoc`) | `"C:\Program Files\Python312\python.exe" -B C:\Users\ThangHD\tl-work\wp1894-review\.claude\dev\packet_loop.py kiem-verdict --truoc C:\Users\ThangHD\tl-work\wp1894-bundle-d3\dac_ta_2_ket_qua.json C:\Users\ThangHD\tl-work\wp1894-runs-d3\65579880\ket-qua.json` | `0` | `passed`: `kiem-verdict HỢP LỆ: wp1894 dac_ta-3 ket_luan=changes_requested` |
| Vệ sinh checkout chỉ-đọc | `git -C C:\Users\ThangHD\tl-work\wp1894-review status --porcelain --ignored` | `0` | `passed`: `0` dòng (`snapshot_ket_qua=sach`, `tep_doi_tong=0`, `HEAD`/`tree` bất biến) |

**Giới hạn phép đo (`PROTOCOL_DA_PHIEN.md` §8.2):** Ảnh chụp `git status --porcelain --ignored` và `HEAD`/`tree` ở đầu và cuối phiên xác nhận không có khác biệt quan sát được giữa hai mốc (tự nó không phải chứng minh hình thức về lịch sử syscall trung gian). Điều kiện 3 của `ADR-0053`/`ADR-0055` (`--first-parent` non-shallow), nội dung bình luận GitHub `#issuecomment-8041685829`/`#8042683589`, và chạy trực tiếp binary `bash.exe` là `not_measured` (do shallow clone, ràng buộc không mạng LIVE và giới hạn AppContainer của sandbox Windows với MSYS2/WSL). Toàn bộ tập lệnh kiểm chứng đặt ngoài kho tại `C:\Users\ThangHD\tl-work\wp1894-bundle-d3\`.
