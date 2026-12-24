# Báo cáo Review Đặc tả Độc lập — `wp1894` (`revision: 1`, Lượt `dac_ta-1`)

## 1. Thông tin định danh, phạm vi đo và kết luận

- **Kết luận (`ket_luan`):** `changes_requested` (**0** P0 · **4** P1 · **2** P2 · **0** P3; **6** lớp mở, **24** biểu hiện cụ thể).
- **Đối tượng review (EXACT):**
  - Tệp đặc tả: `C:\Users\ThangHD\tl-work\wp1894-bundle-d1\wp1894-r1.md`
  - `spec_sha256` đo trực tiếp: `200fa77b2729fc2c816882efe3521e58c9719dc4b748a571418dd62aa5d9ef98` (khớp exact)
  - Kho chỉ-đọc: `C:\Users\ThangHD\tl-work\wp1894-review`
  - `base_sha` (`HEAD`) đo trực tiếp: `c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` (khớp exact)
  - `tree` (`HEAD^{tree}`) đo trực tiếp: `9d34437d4184bd8c4f23d4f3023f82962e9efd57` (khớp exact)
- **Danh tính Reviewer:**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Phiên mới độc lập, chỉ-đọc hoàn toàn trên `C:\Users\ThangHD\tl-work\wp1894-review`, không gọi mạng LIVE, không chạy `scripts/tl.py --selftest`, mọi script đối chứng đặt tại `C:\Users\ThangHD\tl-work\wp1894-bundle-d1\` và chạy với `PYTHONDONTWRITEBYTECODE=1` + `"C:\Program Files\Python312\python.exe" -B`.
- **Thời điểm verdict (UTC):** `2026-12-24T17:34:31Z`
- **Tệp verdict máy đọc (`verdict_lop.v1`):** `C:\Users\ThangHD\tl-work\wp1894-runs-d1\f5736018\ket-qua.json`

> **Lưu ý tác động `ADR-0069` Q3/Q4:** Hai lớp kế thừa từ `#1882` (`bo-tach-pip-fail-open-duong-dan-va-cu-phap` và `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`, khởi điểm = 2 lần xuất hiện) đều tái xuất hiện ngay ở tầng thiết kế đặc tả tại `dac_ta-1` (`ket_luan = changes_requested`), nên tổng số lần xuất hiện của mỗi lớp này nâng lên **3** (tính chung mọi `loai` theo `ADR-0069` Q4 mục 1). Theo `ADR-0069` Q4 mục 2–3, mốc **lần 3** đòi **một mục sổ `xet_lai_cach_lam` mới neo `dac_ta-1`**, **chưa phải dừng cứng** (dừng cứng nằm ở **lần thứ 5**, tức lần thứ 3 trong `wp1894`). Xem thêm finding `wp1894-r1-d1-f05`.

---

## 2. Preflight & Kiểm tra tuân thủ `ADR-0069` / `ADR-0053` / `ADR-0055` / `ADR-0068`

| Hạng mục | Kết quả | Bằng chứng đo trực tiếp |
|---|---|---|
| Exact `HEAD` / `tree` / `spec_sha256` | `passed` | `HEAD=c5e52890c1f0d0080e0e196d69d43f436c9c7c2f`, `tree=9d34437d4184bd8c4f23d4f3023f82962e9efd57`, `spec_sha256=200fa77b2729fc2c816882efe3521e58c9719dc4b748a571418dd62aa5d9ef98` |
| Dòng khai `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` | `passed` (điều kiện 1–2) · `not_measured` (điều kiện 3 do shallow clone) | Đúng mẫu `^tran_loi_goi_codex: ADR-0055@([0-9a-f]{40})$`, 1 dòng duy nhất, không có dòng `ADR-0052`. `cat-file -e <L>:docs/adr/0055-...` `rc=0`; `<L>^1:...` `rc=128`; `merge-base --is-ancestor <L> HEAD` `rc=0` (merge commit PR #926). Điều kiện 3 (`rev-list --first-parent origin/master` trên clone **không shallow**) là `KHÔNG ĐO ĐƯỢC` vì `wp1894-review` có `--is-shallow-repository = true` (first-parent chỉ giữ 26 commit tới `bf13aaf3`, PR #1811). |
| Dòng khai `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` | `passed` (điều kiện 1–2) · `not_measured` (điều kiện 3 do shallow clone) | Đúng mẫu `^tran_kich_thuoc_sensitive: ADR-0053@([0-9a-f]{40})$`, 1 dòng duy nhất. `cat-file -e <L>:docs/adr/0053-...` `rc=0`; `<L>^1:...` `rc=128`; `merge-base --is-ancestor <L> HEAD` `rc=0` (merge commit PR #791). Điều kiện 3 `KHÔNG ĐO ĐƯỢC` do cùng giới hạn shallow clone. |
| Dòng khai `tran_dung_som: ADR-0069` | `passed` | Đúng mẫu `ADR-0069` Q1, đứng riêng 1 dòng đầu đặc tả. |
| Khai báo `hinh_dang_ke_thua` (`ADR-0069` Q3 đoạn 4) | `passed` | Khai đủ 2 lớp kế thừa từ `#1882` với số xuất hiện khởi điểm = 2: `bo-tach-pip-fail-open-duong-dan-va-cu-phap` và `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`. |
| Luật dừng cứng `## Chặn` đối chiếu `ADR-0069` Q3/Q4 | `failed` (`P2`, `wp1894-r1-d1-f05`) | Dòng 132 đặc tả ghi nhầm lần xuất hiện thứ 3 ở `ma-1` là "dừng cứng ngay theo `ADR-0069` Q3/Q4 và báo chủ kho" (trái Q3/Q4: lần 3 cần sổ `xet_lai_cach_lam`, dừng cứng ở lần 5, đếm chung mọi `loai`, không hỏi chủ kho). |
| Hợp lệ lát cắt `B2a-2` (không sửa tệp hiện hữu, không trùng `B2a-1`, `ci_dang_ky_test.py`) | `passed` về ranh giới tệp · `failed` về khả thi `<= 450` dòng (`P1`, `wp1894-r1-d1-f04`) | Chỉ thêm 1 tệp `ops/tool_manager/test_ghim_script.py` (không đụng `*_test.py` của `ci_dang_ky_test.py:143`, không trùng cấu trúc JSON/YAML/`requirements.txt` của `ops/tool_manager/test_khoa_thuc_te.py`), nhưng khối lượng thiết kế thực tế vượt trần `450` dòng của `ADR-0053` (+28% đến +89%). |
| Phân loại `review_class: sensitive`, `windows: required` | `passed` | Phù hợp mức chặt nhất theo `PROTOCOL_DA_PHIEN.md` §8 và `ADR-0060` M3 (tệp gác workflow CI & 2 script Windows `.ps1`). |

---

## 3. Bảng lớp (`bang_lop` — `ADR-0068` Q1 / `PROTOCOL_DA_PHIEN.md` §8.3)

Tổng lượt `dac_ta-1`: **6 lớp** (tất cả `mo`), **6 finding ID**, **24 biểu hiện** cụ thể. Không có `doi_chieu` (lượt 1).

| `class_slug` | Kế thừa (`#1882`) | Finding ID | Số biểu hiện | Mức cao nhất còn mở | Trạng thái | Nguồn lượt / đối tượng | Cách vá chung theo lớp | Phép kiểm đóng lớp |
|---|---|---|---:|---|---|---|---|---|
| `bo-tach-pip-fail-open-duong-dan-va-cu-phap` | Có (`2 → 3`) | `wp1894-r1-d1-f01` | 5 | `P1` | `mo` | `dac_ta-1` / `spec_sha256=200fa77b…` | Bắt buộc tách đệ quy mọi lệnh con (`$(...)`, `` `...` ``, `(...)`, `{...}`, `@"..."@`); bỏ giới hạn 1 cờ Python; phủ `-mpip`, `pip.__main__`, `uv pip`, `Run` mọi interpreter, `sudo`/`timeout`/`eval`; mở rộng Nhóm 2 quét cả `cai.<os>.lenh` trong `ops/cong_cu.yaml`; đổi fallback sang fail-closed với mọi câu lệnh nhắc `pip` ngoài allowlist loại trừ hẹp. | Bổ sung vào §2/§3/§4 + bảng đột biến A4 cho toàn bộ 5 đường vượt rào (`echo "$(pip install ...)"`, `python -B -u -m pip`, `python -mpip`, `python -m pip.__main__`, `uv pip`, `cong_cu.yaml` `cai.linux.lenh`). |
| `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` | Có (`2 → 3`) | `wp1894-r1-d1-f02` | 6 | `P1` | `mo` | `dac_ta-1` / `spec_sha256=200fa77b…` | Giải quyết mâu thuẫn giữa §3 và A1(d) về `$AlVer` ngoài `param(...)`; thêm `??=`, `[type]$AlVer`, cmdlet kèm tên module (`Microsoft.PowerShell.Management\Set-Item`), provider `Variable:AlVer`, `New-Variable`/`nv`/`Add-Content`/`ac`/`Clear-Variable`/`Remove-Variable`, ràng buộc `param(...)` top-level (depth 0) và nêu rõ ranh giới `chay-cong-windows.ps1:172-184`; trên Bash chặn `${AL_VER:=...}`/`${AL_VER=...}`, `AL_VER[0]=`/`AL_VER=(...)`, `for AL_VER`, cờ trong `declare`/`local`/`export`/`env`, `FOO=1 AL_VER=...`; chạy `kiem_gan_al_ver` trên `ops/cong_cu.yaml` (`cai.lenh` & `cai.<os>.lenh`). | Đặc tả §3 và A1(d) hết mâu thuẫn; bảng A4 có đủ đột biến `??=`, `Microsoft.PowerShell.Management\Set-Item`, `Variable:AlVer`, `: "${AL_VER:=1.7.12}"`, `AL_VER[0]=1.7.12`, `declare -x AL_VER=1.7.12`, `cong_cu.yaml` `AL_VER=1.7.12 bash ...`. |
| `dac-ta-lexer-xung-dot-cu-phap-kho-that` | Mới (`1`) | `wp1894-r1-d1-f03` | 7 | `P1` | `mo` | `dac_ta-1` / `spec_sha256=200fa77b…` | Bổ sung đầy đủ đặc tả ngữ pháp kho thật vào §2 (`lex_sh`: `$(( ... << ... ))`, `<<<`, heredoc lồng trong `"$(...)"`, phân biệt `<<EOF` mở rộng vs `<<'EOF'` literal, nháy kép lồng trong `"$(...)"`/`"${...}"`, ANSI-C `$'...'`, chuỗi nhiều dòng, từ khóa/mẫu `case pat)` và chuyển hướng `>/dev/null 2>&1`; `lex_ps`: `@{...}`, `$(...)` trong `"..."` và `@"..."@`) và xét `step.if` (`runner.os == 'Linux'` vs `'Windows'`) trong Nhóm 1 để không ép `lex_ps` lên bước thuần Linux (`ci.yml::gate-ops[13]`). | Đối chiếu 100% 15 workflow + 8 script kho thật ở `A1`/`A2` có ca dương cho `cai_cong_cu.sh:203,221`, `update-linux.sh:308,489,492,615`, `session-start.sh:218,501,560,601`, `cai_actionlint.sh:70,241`, `ci.yml::gate-ops[13]`. |
| `vuot-tran-kich-thuoc-adr0053-khong-kha-thi` | Mới (`1`) | `wp1894-r1-d1-f04` | 1 | `P1` | `mo` | `dac_ta-1` / `spec_sha256=200fa77b…` | Tách `B2a-2` thành 2 lát cắt tuần tự độc lập đều `<= 450` dòng theo `ADR-0053` (khuyến nghị: `B2a-2a` nhánh Bash/POSIX `test_ghim_sh.py` phủ workflow POSIX + `ops/cong_cu.yaml` + 6 script `.sh`; `B2a-2b` nhánh PowerShell `test_ghim_ps.py` phủ workflow `pwsh`/`matrix.os` + 2 script `.ps1`, mỗi lát có đủ A1–A4). | Bản đặc tả `r2` xác nhận dự toán từng khối nằm vững dưới trần `<= 450` dòng mà không cắt bỏ lexer trạng thái hay bảng đột biến A4. |
| `lech-luat-dung-cung-adr0069-trong-dac-ta` | Mới (`1`) | `wp1894-r1-d1-f05` | 2 | `P2` | `mo` | `dac_ta-1` / `spec_sha256=200fa77b…` | Sửa dòng 132 mục `## Chặn` đúng nguyên văn `ADR-0069` Q3/Q4: lần xuất hiện 3 & 4 (đếm chung mọi `loai`) đòi ghi sổ `xet_lai_cach_lam` mới theo Q6; lần xuất hiện **5** mới dừng cứng & tự quyết tách theo Q3 mục 2 (ghi sổ `khac`, không hỏi chủ kho trừ E1/E3/E4/E5 của `ADR-0067`). | Đối chiếu từng câu mục `## Chặn` với `docs/adr/0069-dung-som-vong-va.md` Q3/Q4 không còn lệch ngưỡng hay thẩm quyền. |
| `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech` | Mới (`1`) | `wp1894-r1-d1-f06` | 3 | `P2` | `mo` | `dac_ta-1` / `spec_sha256=200fa77b…` | Sửa con trỏ `.claude/dev/launcher.py:3621 → 3766`; bổ sung `ops/vm/cap-nhat-cong-cu.ps1` (có `PyYAML` trần dòng 403!) và `scripts/tl_fetch.sh` (dòng 104, 151) vào phạm vi kiểm hoặc danh sách loại trừ/nợ minh bạch (sửa câu "toàn bộ điểm ghim công cụ của kho" ở mục Liên kết); làm rõ neo `ci.yml pwsh` là fixture thu nhỏ của `A4` và chỉ định đích tiêm đột biến rò `sys.modules`/`bo_chan` ở A4(3). | Mọi con trỏ `file:line`, phạm vi loại trừ và mỏ neo A4 khớp 100% kho `master@c5e52890c1f0d0080e0e196d69d43f436c9c7c2f`. |

---

## 4. Kết quả đối chiếu 100% tệp mục tiêu trên kho thật `master@c5e52890c1f0d0080e0e196d69d43f436c9c7c2f`

Đã đọc và kiểm kê đầy đủ:
- **15/15 tệp `.github/workflows/*.yml`** (`canh-do-lien-tiep.yml`, `canh-tuoi-audit.yml`, `ci-dot-bien-du.yml`, `ci.yml`, `dkmt-bin.yml`, `launcher-windows.yml`, `lease-pr.yml`, `ops-danh-gia-gate.yml`, `ops-do-workflow-definition.yml`, `ops-don-rac-lich.yml`, `ops-don-ref.yml`, `ops-open-pr.yml`, `ops-publish-lease.yml`, `ops-thu-hoi-admission.yml`, `packet-loop-dot-bien.yml`):
  - Tìm thấy **21 lệnh `pip install`** trên **11 workflow**, tập gói chuẩn hóa chính xác là `{"pyyaml", "jsonschema", "ruff"}` (khớp `khoa_cong_cu.json`: `PyYAML==6.0.3`, `jsonschema==4.26.0`, `ruff==0.15.15`).
  - Tìm thấy **1 bước `shell: cmd`** (`launcher-windows.yml::launcher[12]`), không chứa chuỗi `pip`/`al_ver`/`alver`.
  - Tìm thấy **1 bước `shell: pwsh`** trong `ci.yml` (`gate-ops[12]`: `pwsh -NoProfile -File scripts/don-nhanh_test.ps1` — không có `pip`/`AL_VER`), và **4 bước `shell: pwsh`** trong `launcher-windows.yml` (trong đó bước 13 có here-string `@" ... "@`).
  - Phát hiện **`ci.yml::gate-ops[13]`** (`bo ca gate chay TRONG cgroup duoc uy quyen (Linux)`): `runs-on: ${{ matrix.os }}`, không khai `shell:`, nhưng mang `if: ${{ runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}`, chứa Bash `MOUNT="$(awk '...' ...)"` + heredoc `python - <<'PY' ... PY` → xung đột trực tiếp với luật chạy kép `lex_ps` của Nhóm 1.
  - Phát hiện **1 tệp dùng `workflow.defaults.run.shell: bash`** (`dkmt-bin.yml`).
- **`ops/cong_cu.yaml` (`8` công cụ) đối chiếu `ops/cong_cu.py:319-325` (`_cai_lenh`):**
  - 3 công cụ dùng `cai.lenh` chung (`PyYAML`, `actionlint`, `jsonschema`); **5 công cụ** dùng `cai.{linux,macos,windows}.lenh` (`git`, `python`, `shellcheck`, `rg`, `bash`).
  - Nhóm 2 hiện mù hoàn toàn với `cai.<os>.lenh` và không chạy `kiem_gan_al_ver` trên `cai.lenh` / `cai.<os>.lenh`.
- **8/8 script thực thi nhóm B** (kiểm chứng mọi số dòng đặc tả trích dẫn — cả 8 tệp khớp số dòng):
  - `ops/cai_actionlint.sh` (L44 `AL_VER="${AL_VER-}"`, L100–106 `bam_ghim()` đúng 3 nhánh `1.7.7`, L70 nháy kép lồng trong `${...}`, L241 ANSI-C `$'\n'`/`$'\r'`).
  - `ops/cai_cong_cu.sh` (L87/90 `-c 'import pip'`, L93–94 `sudo apt-get`/`apt-get install -y python3-pip`, L99 `"${PY[@]}" -m pip install --quiet PyYAML==6.0.3`, **L203 & L221 dịch bit `<<` trong `$(( ... ))`**, L8 nháy kép lồng 3 tầng trong `$(...)`, L107/130/133/261/265 ANSI-C `$'\r'`/`$'\n'`).
  - `.claude/hooks/session-start.sh` (L71 `AL_VER="1.7.7"`, L218 `if AL_VER="$AL_VER" AL_DICH="$AL_DICH" bash "$GOC/ops/cai_actionlint.sh" >/dev/null 2>&1; then`, L501 `if "$PY" -m pip install --quiet -r requirements.txt && ...`, L601 `ma=0; _cc_chay_tran "$con" "$PY" -m pip install --quiet "ruff==$ghim" >/dev/null 2>&1 || ma=$?`, L560/574 here-string `<<<`, chuỗi nhiều dòng L102–108/121–135/292–299/543–553).
  - `ops/codex_cloud_setup.sh` (L74 `-r requirements.txt`, L75 `jsonschema==4.26.0 ruff==0.15.15 shellcheck-py`).
  - `ops/environment/update-linux.sh` (L11–252 heredoc `<<'UPDATER_SELFTEST'` chứa L108 `pip install jsonschema==4.25.1`, **5 heredoc `<<'PY'` lồng trong `"$(...)"` tại L308/375/402/492/516**, L262/545 `<<<`, L489 `then python -m pip ... uv`, L491 & L505 `'PyYAML==6.0.3'`, L500 `"jsonschema==$jsonschema_pin" -r requirements.txt`, **L615 `uv) python -m pip ... uv ;;`**).
  - `ops/environment/update-windows.ps1` (L280 `if (...) { Run 'python' @('-m','pip','install','PyYAML==6.0.3') }`, L325 `& $venvPython -m pip ... uv`, L391 `& $managedPython -m pip ... "uv==$target"`, L393 `} else { Run 'python' @('-m','pip','install','--upgrade',"uv==$target") }` ở độ sâu 7 tầng `{...}`, L129/331/378 `@{...}`, L356 `$(...)` hợp lệ trong `@(...)` ngoài lệnh `pip`).
  - `ops/dung_goi_review.sh` (L125 `AL_VER="${AL_VER-1.7.7}"` kèm comment cấm `:-`, L141 `AL_VER="$AL_VER" AL_DICH="$AL_DICH" bash "$KHO/ops/cai_actionlint.sh" > ...`, L187 heredoc không bọc nháy `<<EOF`, L95/164 ANSI-C `$'\t'`/`$'\n'`/`$'\r'`).
  - `.claude/dev/chay-cong-windows.ps1` (L115 `[string]$AlVer = '1.7.7'` trong `param(...)` đầu tiên trong tổng số **8 khối `param(...)`**, **L172–184 vòng `foreach ($n in 'AL_VER', ...) { [Environment]::SetEnvironmentVariable($n, [NullString]::Value) }`**, L382 `& $PyTen @PyDau -m pip install --quiet PyYAML==6.0.3 jsonschema==4.26.0 ruff==0.15.15`, L385 & L423 `$env:AL_VER = $AlVer`, L250/297/353/409/411/513 `$(...)` lồng trong `"..."`, L581/662 nối dòng bằng `` ` ``).
- **Quét toàn kho ngoài 8 script nhóm B:**
  - `.claude/dev/launcher.py`: chuỗi gợi ý `PyYAML==6.0.3` nằm tại **L3766** (L3621 trong đặc tả là comment sai chỗ).
  - `ops/do_sigpipe.sh`: khớp L127 (`AL_VER=1.7.7` trong harness offline `$TMP/goi.tar.gz`).
  - **Phát hiện 2 script thực thi thật chạy `pip install` bị bỏ sót:** `ops/vm/cap-nhat-cong-cu.ps1` (L403 cài `PyYAML` **không ghim**, L419, L437, L489; L465 dùng `$ghim.actionlint`) và `scripts/tl_fetch.sh` (L104, L151 cài `uv` qua `pip install --user --upgrade uv`).

---

## 5. Phân tích chi tiết từng Finding & Bằng chứng chạy được

### 5.1 `wp1894-r1-d1-f01` (`P1`) — Lớp kế thừa `bo-tach-pip-fail-open-duong-dan-va-cu-phap`

1. **Cho phép "chỉ gắn cờ" thay vì đệ quy lệnh con tạo đường vượt rào toàn cục (§2 & §3):**
   - `wp1894-r1.md` §2 (`lex_sh`) viết *"đồng thời đệ quy **hoặc gắn cờ** với nhóm con `$(...)`, `` `...` ``, `( ... )`, `{ ...; }`"* và §3 loại trừ các lệnh in (`echo`, `printf`, `Write-Host`, `Write-Output`, `Canh`, `Noi`, `loi`).
   - Nếu bộ lex chỉ gắn cờ `has_cmdsub` trên token mà không tách đệ quy các câu lệnh bên trong, thì:
     - Bash: `echo "$(python -m pip install requests==1)"`, `x=$(pip install requests==1)`, `` x=`pip install requests==1` ``
     - PowerShell: `Write-Host "$(python -m pip install requests==1)"`, `$o = (& python -m pip install requests==1)`, `if (python -m pip install requests==1) { ... }`
     đều có lệnh ngoài không phải `pip` (là `echo`/`Write-Host`/gán biến/`if`), nên bị bỏ qua hoàn toàn (fail-open). Đồng thời trong PowerShell, `lex_ps` bắt buộc phải đệ quy vào thân `{...}` (vì `update-windows.ps1:391,393` nằm sâu 7 tầng `{...}`) và vào `$(...)` bên trong `@"..."@`.
2. **Các đường gọi `pip` thực thi hợp lệ bị hở khỏi quy tắc nhận diện (§3):**
   - **Bằng chứng chạy thật trên Python 3.12** (`"C:\Program Files\Python312\python.exe" -B`):
     - `python -mpip --version` → `rc=0`, `pip 25.0.1` (cờ `-m` dính module, không có token rời `-m` lẫn token basename `pip*`!).
     - `python -m pip.__main__ --version` → `rc=0`, `pip 25.0.1` (token sau `-m` là `pip.__main__`, không phải `pip`!).
     - `python -B -u -m pip --version` → `rc=0`, `pip 25.0.1` (2 cờ interpreter trước `-m`, vượt giới hạn *"tối đa 1 cờ interpreter"* của §3!).
   - `uv pip install requests==1` (kho đã dùng `uv` ở `update-linux.sh`/`update-windows.ps1`, và `.claude/dev/ci_dang_ky_test.py:4089,4165-4166` đã coi `uv pip` là bề mặt cài gói Python).
   - Wrapper/tiền tố ngoài danh sách hẹp: `sudo [-n] python -m pip ...`, `timeout [-k 5] 60 python -m pip ...`, `nohup`, `eval "pip install ..."`, `bash -c "pip install ..."`; trong PS: `Run 'python3' @('-m','pip',...)`, `Run $venvPython @('-m','pip',...)`, `Run 'pip' @('install',...)` (đặc tả chỉ nêu duy nhất `Run 'python' @('-m','pip',...)`).
   - Do câu fallback §3 giới hạn điều kiện *"mà rơi vào dạng động không phân giải được ở vị trí tiểu lệnh"*, mọi biến thể tĩnh ở trên có nguy cơ lọt im lặng. Cần siết nguyên tắc: mọi câu lệnh (ở mọi mức đệ quy) nhắc tới token `pip*`, `-mpip`, `pip.*`, `uv pip` mà không khớp bộ nhận diện chuẩn và không nằm trong tập loại trừ hẹp (`echo`/`printf`/`Write-Host`/`Write-Output`/`Canh`/`Noi`/`loi` với `has_cmdsub=False`, `apt`/`apt-get install ... python3-pip`, `python -c 'import pip'`) đều ném `ChotDo`.
3. **`ops/cong_cu.yaml` (Nhóm 2) bỏ sót nhánh theo nền `cai.{linux,macos,windows}.lenh`:**
   - Bằng chứng mã nguồn: `ops/cong_cu.py:322`: `ct = cai if "lenh" in cai else cai.get(nen)`. Trên `ops/cong_cu.yaml` thật, 5/8 mục (`git`, `python`, `shellcheck`, `rg`, `bash`) dùng `cai.{linux,macos,windows}.lenh`. §4 Nhóm 2 chỉ duyệt `cai.lenh` nên bỏ lọt mọi `pip install` chèn vào công thức theo nền và không kiểm kiểu container `cai`/`cai.<os>`.
4. **Cờ toàn cục trước tiểu lệnh & tập chỉ-đọc (`config`/`cache`):**
   - `pip config set ...` không phải lệnh thuần chỉ-đọc (có thể đổi index URL); chỉ nên giữ tập chỉ-đọc thực sự (`--version`, `-V`, `show`, `list`, `freeze`, `index`, `check`) hoặc chỉ cho `cache info`/`cache dir`, `config list`/`config get`.

### 5.2 `wp1894-r1-d1-f02` (`P1`) — Lớp kế thừa `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`

1. **Tự mâu thuẫn trực tiếp giữa §3 (`kiem_gan_al_ver` PowerShell) và `A1(d)`:**
   - §3 (dòng 72–76 `wp1894-r1.md`) quy định với `=` đơn trong PowerShell chỉ chấp nhận (a) `[string]$AlVer = '<pin_al>'` **trong khối `param(...)` của `.claude/dev/chay-cong-windows.ps1`** và (b) `$env:AL_VER = <rhs>`; *"Mọi biến thể khác đều ném `ChotDo`."*
   - Trái ngược hoàn toàn, `A1(d)` (dòng 106) đòi `kiem_gan_al_ver` **PASS** đoạn `Noi a#b; $AlVer = "1.7.7" # ok` (không ở trong `param(...)`, không có `[string]`). Đặc tả phải chốt dứt khoát: ở tệp/đoạn PS tổng quát có cho phép `$AlVer = '<pin_al>'` literal hay không, và chỉ cấm ngoài `param(...)` riêng trong `chay-cong-windows.ps1` (hoặc đổi ca dương `A1(d)` thành `$env:AL_VER = "1.7.7"`).
2. **Đường gán PowerShell vượt rào — bằng chứng chạy thật trên `pwsh` (`_probe_bypasses.py`, `rc=0`):**
   - `$env:TL_TEST_AL ??= '1.7.12'` → **`qqeq=1.7.12`** (`??=` của PowerShell 7+ vắng khỏi danh sách toán tử `= += -= *= /= %=`, và cực kỳ nguy hiểm vì `chay-cong-windows.ps1:172-184` vừa xóa `$env:AL_VER` về null trước đó!).
   - `Microsoft.PowerShell.Management\Set-Item Env:TL_TEST_AL '1.7.13'` → **`modqual=1.7.13`** (cmdlet gọi kèm tên module — cùng cú pháp `Microsoft.PowerShell.Archive\Expand-Archive` kho đang dùng ở `ops/cai_actionlint.sh:198`!).
   - `Microsoft.PowerShell.Management\Set-Item Variable:AlVer '1.7.14'` → **`varprov=1.7.14`** (đường dẫn provider `Variable:AlVer` vắng khỏi đặc tả — §3 chỉ nêu `Env:AL_VER`!).
   - `[string]$AlVer = '1.7.16'` → **`typed=1.7.16`** (ép kiểu `[string]` ngoài `param(...)`!).
   - Bổ sung vào danh sách chặn: `New-Variable`/`nv`, `Add-Content`/`ac`, `Clear-Variable`/`clv`, `Remove-Variable`/`rv`, `[global::System.Environment]::SetEnvironmentVariable`, `Invoke-Expression`/`iex`, và các biến phạm vi `${script:AlVer}`/`${global:AlVer}`/`${local:AlVer}`/`${private:AlVer}`/`$variable:AlVer`/`${variable:AlVer}`/`$using:AlVer`.
3. **Phạm vi `param(...)` và tương tác với `chay-cong-windows.ps1:172-184`:**
   - `chay-cong-windows.ps1` có **8** khối `param(...)` (dòng 107 mức script; dòng 121–124, 446, 524, 527 trong hàm). Đặc tả phải khóa `[string]$AlVer = '<pin_al>'` ở `param(...)` **mức đỉnh (depth 0)** của script, không tính `param(...)` trong thân hàm.
   - `chay-cong-windows.ps1:172-184` gọi `[Environment]::SetEnvironmentVariable($n, [NullString]::Value)` trong vòng `foreach ($n in 'AL_VER', ...)`. Đặc tả cần nêu tường minh cơ chế chấp nhận dòng xóa về `[NullString]::Value` này (trong khi vẫn chặn mọi lời gọi `SetEnvironmentVariable` đặt giá trị khác `[NullString]::Value` hoặc nhắm trực tiếp `'AL_VER'`).
4. **Đường gán Bash & `ops/cong_cu.yaml` bị bỏ lọt:**
   - **Gán qua parameter expansion `${AL_VER:=1.7.12}` và `${AL_VER=1.7.12}`:** `: "${AL_VER:=1.7.12}"` hoặc `echo "${AL_VER:=1.7.12}"` gán trực tiếp `AL_VER` theo chuẩn POSIX/Bash (chính kho dùng `: "${r:=$a}"` ở `ops/do_sigpipe.sh:170`) mà không đi qua lệnh gán `AL_VER=`.
   - **Cờ xen giữa lệnh và biến:** `declare -x AL_VER=1.7.12`, `local -r AL_VER=1.7.12`, `export -n AL_VER=1.7.12`, `env -i AL_VER=1.7.12 ...`, `env -u PATH AL_VER=1.7.12 ...`, và tiền tố môi trường ở vị trí `> 0` (`FOO=1 AL_VER=1.7.12 bash ...`).
   - **Các dạng gán Bash khác:** `AL_VER[0]=1.7.12`, `AL_VER=(1.7.12)`, `for AL_VER in 1.7.12`, `mapfile -t AL_VER`, `readarray -t AL_VER`, `declare -n r=AL_VER`, `(( AL_VER = 0 ))` / `let AL_VER=0`. *(Ghi chú trung thực về môi trường đo: chạy thử `C:\Program Files\Git\bin\bash.exe` trong sandbox Windows bị chặn bởi lỗi MSYS2 `NtCreateDirectoryObject ... 0xC0000022`, nên các dạng Bash là đối chiếu chuẩn POSIX/Bash và mã kho thật, phần thực thi Bash trực tiếp ghi `not_measured`.)*
   - **`ops/cong_cu.yaml` (Nhóm 2) không chạy `kiem_gan_al_ver`:** sửa `ops/cong_cu.yaml:54` thành `cai: {lenh: "AL_VER=1.7.12 bash ops/cai_actionlint.sh", moi_truong: {AL_VER: "1.7.7"}}` ghi đè `AL_VER` tại runtime của `ops/cai_cong_cu.sh` (`eval "$LENH"`), lọt qua cả `test_khoa_thuc_te.py` lẫn `wp1894`. Đồng thời nên kiểm `cai.<os>.moi_truong.AL_VER` nếu có công thức theo nền.
   - **Điểm nhỏ cùng lớp:** `ops/dung_goi_review.sh:123-125` ghi chú cấm `${AL_VER:-...}` (vì nuốt chuỗi rỗng thành mặc định), nên chỉ cho phép `${AL_VER-<pin_al>}` thay vì mở cả `:-`.

### 5.3 `wp1894-r1-d1-f03` (`P1`) — Lớp mới `dac-ta-lexer-xung-dot-cu-phap-kho-that`

Đặc tả §2 (`lex_sh`, `lex_ps`) và §4 Nhóm 1 đối chiếu trực tiếp `master@c5e5289` bộc lộ **7 xung đột cú pháp thực tế** sẽ gây báo động giả `ChotDo` trên kho sạch nếu triển khai bám sát đặc tả:
1. **Dịch bit `<<` trong `$(( ... ))` và here-string `<<<` ở `lex_sh`:**
   - `ops/cai_cong_cu.sh:203` (`_tl1547_s=$(( _tl1547_cho << (_tl1547_k - 1) ))`) và `:221` (`_tl1479_s=$(( _tl1479_cho << (_tl1479_k - 1) ))`).
   - `.claude/hooks/session-start.sh:560,574`, `ops/environment/update-linux.sh:262,545`, `.github/workflows/ops-don-ref.yml:194,326,357,362` dùng `<<<`.
   - Đặc tả chỉ định nghĩa heredoc `<<[-]?['"]?DELIM['"]?` mà không loại trừ `<<<` và `$(( ... ))` → bắt nhầm thành heredoc thiếu dòng đóng (`ChotDo`).
2. **Heredoc lồng bên trong `"$( ... )"` (`5` vị trí trên kho thật):**
   - `ops/environment/update-linux.sh` dòng `308, 375, 402, 492, 516` đều viết `var="$("..." - <<'PY'\n...\nPY\n)"`. `lex_sh` phải duy trì hàng đợi heredoc theo dòng cho cả ngữ cảnh bên trong `$(...)`.
3. **Heredoc không bọc nháy `<<EOF` (`ops/dung_goi_review.sh:187`):**
   - Trong Bash, `<<EOF` (khác `<<'EOF'`) vẫn chạy command substitution `$(...)` / `` `...` `` trong thân. Bỏ qua mù thân heredoc không nháy là fail-open; cần phân biệt heredoc literal (delim có nháy/escape) với heredoc mở rộng (quét lệnh con `$(...)`/`` `...` ``).
4. **Nháy kép lồng trong `"$( ... )"` / `"${...}"` và ANSI-C `$'...'`:**
   - Có thật trên `ops/cai_actionlint.sh:70` (`MT_CHUAN="${AL_RETRY_MAX_TIME#"${AL_RETRY_MAX_TIME%%[!0]*}"}"`), `ops-don-ref.yml:196,359`, `ops/cai_cong_cu.sh:8` (lồng 3 tầng), `ci.yml:899,900,922`, cùng `$'\n'`/`$'\r'`/`$'\t'` ở `cai_actionlint.sh:241`, `cai_cong_cu.sh:107,130,133,261,265`, `dung_goi_review.sh:95,164`, `ops-don-ref.yml:391`. `lex_sh` bắt buộc dùng ngăn xếp trạng thái đệ quy cho `"..."`, `$(...)`, `${...}`, `$((...))`, `$'...'`.
5. **Từ khóa shell / mẫu `case` đứng đầu lệnh (`if`, `then`, `else`, `elif`, `do`, `!`, `uv)`) và chuyển hướng (`>/dev/null 2>&1`):**
   - Xuất hiện trực tiếp trên các dòng `pip`/`AL_VER` thật: `session-start.sh:218` (`if AL_VER="$AL_VER" ... >/dev/null 2>&1`), `session-start.sh:501` (`if "$PY" -m pip ...`), `session-start.sh:601` (`... "ruff==$ghim" >/dev/null 2>&1`), `update-linux.sh:489` (`then python -m pip ...`), `update-linux.sh:615` (`uv) python -m pip ... ;;`).
   - Đặc tả chưa quy định tách/lột chuyển hướng I/O và mẫu `case pat)` (dấu `)` đơn lẻ không có `(` tương ứng!) → vừa có nguy cơ báo động giả (`>/dev/null`, `2>&1` bị coi là tên gói), vừa có nguy cơ mất nhận diện `pip`/`AL_VER`.
6. **Diễn đạt "mở mà không đóng trên dòng/lệnh đang xét" mâu thuẫn chuỗi nhiều dòng hợp lệ:**
   - `ops/cai_cong_cu.sh:106-109`, `.claude/hooks/session-start.sh:102-108,121-135,292-299,543-553`, `update-linux.sh:349-353` đều có chuỗi `'...'`/`"..."` kéo dài nhiều dòng. Phải sửa thành *"không đóng trước khi kết thúc tệp/khối"*.
7. **Chạy kép `lex_ps` lên bước Linux-only của job `matrix.os` (`ci.yml::gate-ops[13]`) & cú pháp PS thực tế:**
   - `ci.yml:895-939` (`gate-ops[13]`) có `runs-on: ${{ matrix.os }}`, không khai `shell:`, nhưng mang `if: ${{ runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}`. Bước này chỉ chạy Bash trên Ubuntu, thân chứa `MOUNT="$(awk '... $i=="-" ...' ...)"` và heredoc Bash `python - <<'PY' ... PY`. Ép `lex_ps` chạy lên bước này mà không xét `step.if` sẽ vỡ nếu `lex_ps` không đệ quy `$(...)` trong `"..."` và tạo bom báo động giả lâu dài cho mọi sửa đổi hợp lệ trong heredoc Linux-only. Nên xét thêm điều kiện `step.if` rõ ràng (`runner.os == 'Linux'` → chỉ `lex_sh`; `runner.os == 'Windows'` → chỉ `lex_ps`; còn lại khi `runs-on` động/hỗn hợp → chạy cả hai). Đồng thời bổ sung hỗ trợ `@{...}` hashtable (`update-windows.ps1:129,331,378`, `chay-cong-windows.ps1:475`) và đệ quy `$(...)` trong `"..."` & `@"..."@` cho `lex_ps`.

### 5.4 `wp1894-r1-d1-f04` (`P1`) — Lớp mới `vuot-tran-kich-thuoc-adr0053-khong-kha-thi`

**Đánh giá định lượng trần `ADR-0053 <= 450` dòng thêm (nhiệm vụ bắt buộc #3):**
- **Mốc đo thực tế trên kho `master@c5e5289`:** tệp anh em `ops/tool_manager/test_khoa_thuc_te.py` (`B2a-1`, `wp1890 r2`, do cùng Executor soạn và đã nén rất gọn) có **0 lexer**, chỉ dùng 2 regex ngắn (`MAU_GOI`, `MAU_MENH_DE`), 1 fixture `CI_NHO` 13 dòng và ~58 đột biến mà đã chiếm **`349` dòng** (setup/nạp cách ly 65 dòng + helper 60 dòng + A1–A3 110 dòng + A4 115 dòng).
- **Dự toán thực tế cho `ops/tool_manager/test_ghim_script.py` theo `wp1894-r1.md` (không cắt phòng vệ, sạch `ruff check --select F,W`):**

| Khối chức năng bắt buộc | Tối thiểu (nén rất chặt) | Chuẩn rõ ràng, dễ bảo trì |
|---|---:|---:|
| Header, nạp cách ly `VET_DAU/SAU/CHAY`, `giai_ma`/`_nap_yaml`/`_nap_json`/`doc_khoa` | 50 | 60 |
| `lex_sh` đệ quy đủ cú pháp kho thật (heredoc trong `$(...)`, `$(( << ))`, `<<<`, `${...}`, `$'...'`, redirection, `case pat)`) | 90 | 140 |
| `lex_ps` đệ quy đủ cú pháp kho thật (`<# #>`, `#`, `@'/@"`, `"..."` có `$(...)`, `` ` ``, `(...)`/`@(...)`/`$(...)`/`{...}`/`@{...}`, `param(...)`) | 90 | 140 |
| `kiem_lenh_pip` (Bash + PS, fail-closed, đóng f01) | 55 | 85 |
| `kiem_gan_al_ver` (Bash + PS, fail-closed, đóng f02) | 55 | 85 |
| 3 nhóm đích (15 workflow + `cong_cu.yaml` + 8 script & `bam_ghim()`) + `A1` + `A2` + `A3` | 140 | 210 |
| `A4` (kho thu nhỏ 3 loại runner + 8 script + **~65 đột biến** tường minh + `ThreadPoolExecutor`) | 100 | 135 |
| **TỔNG DỰ TOÁN** | **~580 dòng** | **~855 dòng** |
| **So với trần `ADR-0053` (`450` dòng)** | **Vượt +130 dòng (+29%)** | **Vượt +405 dòng (+90%)** |

- **Kết luận khả thi:** **KHÔNG KHẢ THI** gói trọn trong 1 tệp `<= 450` dòng mà không phải cắt xén máy trạng thái về regex chắp vá (dẫn thẳng tới tái diễn f01/f02 ở `ma-1`) hoặc vi phạm trần `ADR-0053`.
- **Khuyến nghị kiến trúc (không cần `nang_tran`, tránh mọi vùng xám với `ADR-0069` Q3):** tách `B2a-2` thành **2 Stable Slice tuần tự**, mỗi slice `1` tệp `<= 450` dòng và tự chứng đầy đủ A1–A4:
  - **`B2a-2a` (`wp1894` thu hẹp):** `ops/tool_manager/test_ghim_sh.py` (`<= 450` dòng) — `lex_sh` + `kiem_lenh_pip_sh` + `kiem_gan_al_ver_sh` + workflow POSIX (cộng kiểm `ci_workflow` closedness & `shell` không hỗ trợ) + `ops/cong_cu.yaml` (cả `cai.lenh` và `cai.<os>.lenh`) + 6 script `.sh` + A1–A4 đầy đủ cho nhánh Bash/POSIX.
  - **`B2a-2b` (packet kế nhiệm):** `ops/tool_manager/test_ghim_ps.py` (`<= 450` dòng) — `lex_ps` + `kiem_lenh_pip_ps` + `kiem_gan_al_ver_ps` + workflow `pwsh`/`powershell`/`windows-*`/`matrix.os` (trừ bước có `if: runner.os == 'Linux'`) + 2 script `.ps1` (`update-windows.ps1`, `chay-cong-windows.ps1`) + A1–A4 đầy đủ cho nhánh PowerShell.

### 5.5 `wp1894-r1-d1-f05` (`P2`) — Lớp mới `lech-luat-dung-cung-adr0069-trong-dac-ta`

- Dòng 132 mục `## Chặn` của `wp1894-r1.md` viết:
  > *"Nếu bất kỳ lớp lỗi nào trong `hinh_dang_ke_thua` tái xuất hiện ở lần review mã đầu tiên (chạm lần xuất hiện thứ 3), dừng cứng ngay theo `ADR-0069` Q3/Q4 và báo chủ kho."*
- Sai 3 điểm so với `docs/adr/0069-dung-som-vong-va.md`:
  1. **Ngưỡng dừng cứng:** Q3 đoạn 4 + Q4 mục 2–3 quy định 2 lớp kế thừa bắt đầu ở 2 lần xuất hiện; **lần 3** và **lần 4** buộc ghi mục sổ `xet_lai_cach_lam` mới theo Q6; **lần 5** (lần thứ 3 trong packet kế nhiệm) mới là dừng cứng.
  2. **Trục đếm:** Q4 mục 1 đếm chung mọi `loai` (`dac_ta`, `ma`, `ke_hoach`), không chỉ xét riêng *"lần review mã đầu tiên"*.
  3. **Thẩm quyền:** Q3 quy định dừng cứng Q4 **không phải câu hỏi chủ kho** — phiên tự quyết tách theo Q3 mục 2 và ghi sổ `uy_quyen_quyet_dinh.v1` loại `khac` theo `ADR-0067` (chỉ hỏi chủ kho ở E1/E3/E4/E5).

### 5.6 `wp1894-r1-d1-f06` (`P2`) — Lớp mới `pham-vi-loai-tru-va-con-tro-kho-that-sai-lech`

1. **Con trỏ dòng sai:** `wp1894-r1.md` §4 ghi `.claude/dev/launcher.py:3621`; đo thật trên `master@c5e5289`, dòng `3621` là comment `# Bảng này KHÔNG cài gì cả...`, còn chuỗi gợi ý `python -m pip install PyYAML==6.0.3` nằm tại **dòng `3766`**.
2. **Bỏ sót 2 script thực thi thật cài gói qua `pip` và nói quá phạm vi phủ:**
   - `ops/vm/cap-nhat-cong-cu.ps1`: L403 (`& $py -m pip install --quiet --disable-pip-version-check PyYAML` — **PyYAML trần không ghim!**), L419 (`--upgrade $spec`), L437 (`-r $yeuCau "PyYAML==$($ghim.PyYAML)" "jsonschema==$($ghim.jsonschema)"`), L489 (`notebooklm-mcp-cli`), L465 (`actionlint` theo `$ghim.actionlint`).
   - `scripts/tl_fetch.sh`: L104 và L151 (`pip install --user --upgrade uv`).
   - Hai tệp này không nằm trong 8 script nhóm B cũng không nằm trong danh sách loại trừ minh bạch, trái với câu mục *Liên kết sau packet này* rằng *"toàn bộ điểm ghim công cụ của kho ... đều có bộ gác ngoại tuyến khóa chặt"*. Cần bổ sung rõ lý do loại trừ + ghi nợ/packet kế nhiệm (đặc biệt nợ `PyYAML` không ghim tại `ops/vm/cap-nhat-cong-cu.ps1:403`) hoặc đưa vào phạm vi kiểm.
3. **Mỏ neo `A4` dễ gây hiểu nhầm và thiếu đích tiêm đột biến cách ly:**
   - `A4` 1(c) và 2(b) ghi *"trong `ci.yml` pwsh"*, trong khi `.github/workflows/ci.yml` thật không có bước `shell: pwsh` nào chạy `pip` hay gán `$env:AL_VER` (chỉ có 1 bước `shell: pwsh` ở `gate-ops[12]` gọi `scripts/don-nhanh_test.ps1`). Cần nêu rõ đó là bước `shell: pwsh` trong fixture `ci.yml` thu nhỏ dựng trong `TemporaryDirectory`.
   - `A4` mục 3 yêu cầu đột biến rò `sys.modules`/`sys.path` và đột biến gọi ngoài trong `bo_chan`, nhưng khác `test_khoa_thuc_te.py`, tệp `test_ghim_script.py` không nạp `danh_muc_khoa.py` (chỉ nạp `doi_chieu.py` và `test_doi_chieu.py`). Cần nêu rõ tệp đích tiêm đột biến (`doi_chieu.py` / `test_ghim_script.py`) để đảm bảo mỏ neo xác định.

---

## 6. Bảng lệnh kiểm chứng, vệ sinh workspace & giới hạn phép đo

| Phép đo | Lệnh / công cụ | Mã thoát | Kết quả |
|---|---|---:|---|
| Exact `HEAD` / `tree` | `git -C C:\Users\ThangHD\tl-work\wp1894-review rev-parse HEAD "HEAD^{tree}"` | `0` | `passed`: `c5e52890c1f0d0080e0e196d69d43f436c9c7c2f` / `9d34437d4184bd8c4f23d4f3023f82962e9efd57` |
| Băm đặc tả | `hashlib.sha256(wp1894-r1.md)` | `0` | `passed`: `200fa77b2729fc2c816882efe3521e58c9719dc4b748a571418dd62aa5d9ef98` |
| Quét 100% kho + workflow + script | `_audit_wp1894.py`, `_audit_constructs.py`, `_probe_real_repo.py` (`python -B`, `PYTHONDONTWRITEBYTECODE=1`) | `0` | `passed`: đối chiếu đủ 15 workflow, `ops/cong_cu.yaml`, 8 script nhóm B, và toàn bộ `.sh`/`.ps1`/`.py` toàn kho |
| Đối chứng Python CLI `pip` | `python -B` chạy `-mpip --version`, `-m pip.__main__ --version`, `-B -u -m pip --version` | `0` | `passed`: cả 3 đường đều gọi được `pip 25.0.1` (`rc=0`) |
| Đối chứng PowerShell `AL_VER` | `_probe_bypasses.py` gọi `pwsh -NoProfile -Command ...` | `0` | `passed`: `??=`, `Microsoft.PowerShell.Management\Set-Item Env:...`, `Set-Item Variable:AlVer`, `[string]$AlVer = ...` đều gán thành công (`New-Variable` `not_measured` do giới hạn module autoload trong sandbox) |
| Đối chứng Bash runtime | `_probe_bypasses.py` gọi `C:\Program Files\Git\bin\bash.exe` | `3221225794` | `not_measured`: MSYS2 lỗi `NtCreateDirectoryObject 0xC0000022` trong sandbox Windows; các phát hiện Bash dựa trên chuẩn POSIX/Bash và mã kho thật |
| `ADR-0053`/`0055` điều kiện 3 (`--first-parent`) | `git rev-list --first-parent HEAD` | `0` | `not_measured`: `wp1894-review` là shallow clone (26 commit first-parent tới `bf13aaf3`); điều kiện 1, 2 và `is-ancestor` đều `passed` |
| Xác thực `verdict_lop.v1` | `"C:\Program Files\Python312\python.exe" -B C:\Users\ThangHD\tl-work\wp1894-review\.claude\dev\packet_loop.py kiem-verdict C:\Users\ThangHD\tl-work\wp1894-runs-d1\f5736018\ket-qua.json` | `0` | `passed`: `kiem-verdict HỢP LỆ: wp1894 dac_ta-1 ket_luan=changes_requested` (`sha256=6a0ff5442d04e726714045e5e86ec4fad5e73b95c97476a4aa128588eb9fda43`, 2552 byte, UTF-8 LF, không BOM) |
| Vệ sinh checkout chỉ-đọc | `git -C C:\Users\ThangHD\tl-work\wp1894-review status --porcelain --ignored` | `0` | `passed`: `0` dòng (`snapshot_ket_qua=sach`, `tep_doi_tong=0`, `HEAD`/`tree` bất biến) |

**Giới hạn phép đo (`PROTOCOL_DA_PHIEN.md` §8.2):** Ảnh chụp `git status --porcelain --ignored` và `HEAD`/`tree` ở đầu/cuối phiên xác nhận không có khác biệt quan sát được tại hai mốc (tự nó không phải chứng minh hình thức về lịch sử syscall trung gian). Các tệp kiểm chứng tạm nằm hoàn toàn ngoài kho tại `C:\Users\ThangHD\tl-work\wp1894-bundle-d1\`.
