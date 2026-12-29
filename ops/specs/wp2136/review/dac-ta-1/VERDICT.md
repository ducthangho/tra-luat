## Thông tin review (lượt 1 — đặc tả sơ bộ tại máy, chưa đóng băng)

- **Vai trò:** Reviewer độc lập, phiên mới, chỉ đọc (không sửa clone, không mạng, không gọi agent, không đọc bí mật, không chạy selftest/bộ nặng).
- **Identity:** `provider: google_antigravity` · model: Gemini (họ `gemini`, bản Gemini Helium (High)) · `execution_surface: antigravity` · `transport: machine/local`.
- **Đối tượng:** review thiết kế sơ bộ packet D (`ci-d-gate-sha` r1 — ID tạm, chưa số Issue, chưa lease, không coi là hợp đồng sẵn sàng cấp lease). Không phải review mã.
- **Mốc Git (tự đo):**
  - `base`: `0880408e1f24dc91027d0df2446ce6c5e166eb26`
  - `reviewed_sha`: `d024527e6ff37e3333fc07aafa8e8b6dd3da5f72`
  - `tree`: `9c8dc9038ef54c4f56f6171decf75648d5fabaa1`
  - `diff --stat`: `ops/specs/ci-d-gate-sha-r1.md` (+158 dòng, mode `100644`, blob `42388ea26a479abef2ad5a4a0862f49a72d8976e`, 0 CRLF, 158 LF, kết thúc bằng LF).
  - `spec_sha256` (tự đo): `f65ee5f26cc1b6067cd011b34862e88dd850116f906e24aeacee8c8087cf7f6f` (khớp yêu cầu).
  - `worktree`: sạch trước và sau kiểm tra.
- **Lượt đối chiếu:** lượt 1, chưa có finding lượt trước.

## Phân loại Windows theo đúng thứ tự `ADR-0060` M3

Áp cho **diff hiện tại** (`ops/specs/ci-d-gate-sha-r1.md`, chỉ 1 tệp `.md`):
1. Làn lưu trữ (M8): **không khớp** (M8 không gồm `ops/specs/**`).
2. `required`: **không khớp** (không chạm `*.ps1`/`*.cmd`/`*.bat`/`*.sh`/`scripts/deploy-`/`.claude/dev/**`/`.github/workflows/**`; `*.md` không quét từ khoá; đặc tả không khai `windows: required`).
3. `not_required`: **khớp — dừng ở bước 3** (toàn bộ tệp diff là `*.md`, nằm trong `ops/specs/**`, không phải tệp mã).
- **Chốt Windows cho diff đặc tả này:** `not_required`.

Lưu ý riêng cho **packet mã D tương lai** (write set `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`): theo đúng thứ tự M3, bước 1 không khớp, **bước 2 khớp** (chạm `.claude/dev/**`) ⇒ `required` (nếu miễn phải có dòng miễn neo đúng SHA head theo `ADR-0060`).

## Tách nguồn bằng chứng: tự đo vs đọc log vs chưa đo được

- **Tự đo (lệnh chỉ đọc trên clone review):**
  - Xác minh `HEAD`, `tree`, `status`, `diff --stat`, `diff --check` (`rc=0`), `ls-tree` (`100644`), EOL (LF), `spec_sha256` khớp.
  - Kiểm 3 phép đo OID của `ADR-0055` (`d2e3052d479d140b7e7b91df41ec4914fab7d544`) và `ADR-0053` (`8ab100793df9831505f495543a74044b91c2c9ab`) trên nền `0880408e1f24dc91027d0df2446ce6c5e166eb26`: cả hai đều `at=0`, `parent=128`, `first_parent=True` ⇒ hợp lệ.
  - Dòng khai `tran_dung_som: ADR-0069` đứng riêng đầu tệp ⇒ hợp lệ theo `ADR-0069` Q1; không có dòng `dieu_kien_merge:` ⇒ hợp lệ theo `ADR-0062` N1.
  - `packet_loop.py doc-gate --head b9152e287672a1326e71cbe0cb0d5675f25283bb --event pull_request --workflow-runs nonexistent.json` ⇒ `rc=2`, `stderr` chứa `invalid choice`.
  - `packet_loop.py adr-song --root .` ⇒ `rc=0` (71/71 khớp).
  - `packet_loop.py doctrine-scan --root .` ⇒ `rc=0` (21 tệp, 0 vi phạm).
  - Đọc trực tiếp và rà soát toàn lớp trên `ops/specs/ci-d-gate-sha-r1.md`, `AGENTS.md`, `CONTEXT.md`, `CLAUDE.md`, `docs/THE_VONG_VA_REVIEW.md`, `docs/PROTOCOL_DA_PHIEN.md` (§3.2, §10.2.3, §12), `docs/adr/0053`, `0055`, `0060`, `0062`, `0067`, `0068`, `0069`, `0072`, `.claude/skills/soan-spec/SKILL.md`, `.github/workflows/ci.yml` (dòng 1–120), `ops/ci_duong_nhanh.py`, `.claude/dev/ci_dang_ky_test.py`, `.claude/dev/packet_loop.py` (`_doc_json`, `_trang_du`, `_doc_check_runs`, `cmd_kiem_gate`, `_kiem_ci`, `_phan_loai_windows`, `cmd_kiem_merge`, `kiem-verdict`, `build_parser`, `main`, `_1174_MUTATORS`, `_cung_hoa_stdout`, `SHA_RE`), `.claude/dev/packet_loop_test.py` (`_lenh_con_tu_parser`, `_kich_ban_in`, `LENH_KHONG_CO_STDOUT`, `LENH_STDOUT_JSON_ASCII`).
- **Đọc log (`log.txt` đi kèm prompt):**
  - Môi trường soạn khai Python 3.12.14 Linux, `git diff --check HEAD^ HEAD rc=0`, mode `100644`, `adr-song rc=0 71/71`, `doctrine-scan rc=0 21 files`, `doc-gate` trên nền trả `rc=2 invalid choice`, không chạy selftest.
- **Chưa đo được (do offline, không mạng, chưa có C/T):**
  - Nội dung Issue `#1967` (`issuecomment-8143879438`), PR `#2104`, run `52280595081`, phụ thuộc `wp2097` (C) và mọi thay đổi của C trên hai tệp cùng write set.
  - Ảnh thật `actions/runs` từ GitHub API cho cả `pull_request` lẫn `push` (kể cả xác nhận đủ trường thực tế trên mọi run không thuộc `ci.yml`).
  - Mã triển khai T, số dòng thực, đột biến, `ruff`, `selftest`, CI.
  - `not_run`: `scripts/tl.py --selftest`, `packet_loop_test.py`, `ruff` (không thuộc phạm vi lượt review đặc tả này).

## Findings (quét cả lớp)

### F1 — Thiếu nghĩa vụ đăng ký `doc-gate` vào ma trận codepage tự động
- **`class_slug`:** `codepage-matrix-coverage`
- **Mức:** `P2`
- **Cơ chế:** `packet_loop_test.py` có chốt phủ động `_lenh_con_tu_parser()` lấy trực tiếp danh sách lệnh con từ `build_parser()` rồi kiểm trong `_kich_ban_in()` (`case_stdout_cp1252` và `case_stdout_cp1258`). Mọi lệnh con mới chưa nằm trong `da_phu`, `LENH_KHONG_CO_STDOUT` hoặc `LENH_STDOUT_JSON_ASCII` sẽ làm cả hai ca codepage đỏ ngay khi thêm `doc-gate` (giống `kiem-verdict` #1687 đã phải thêm vào `buoc`). Quét toàn bộ `.claude/dev/*.py` và `ops/*.py` tìm `build_parser`, `sub.choices`, `_lenh_con_tu_parser`, `LENH_KHONG_CO_STDOUT`: `ops/ci_duong_nhanh.py` và `.claude/dev/ci_dang_ky_test.py` không liệt kê subcommand của `packet_loop.py`; chỉ `_kich_ban_in()` là chốt phủ động.
- **Vị trí:** `ops/specs/ci-d-gate-sha-r1.md` dòng 45, 119–123 (`muc_tieu`, `nghiem_thu`), đối chiếu `.claude/dev/packet_loop_test.py` dòng 1769–1802, 1829–1832, 1870, 1944–1955.
- **Cách vá cả lớp:** Bổ sung thẳng vào `muc_tieu` và `A4` nghĩa vụ thêm `doc-gate` vào `buoc` của `_kich_ban_in()` bằng fixture snapshot hợp lệ (kiểm đường stdout JSON UTF-8 ở cả `cp1252` và `cp1258`, và nên kiểm thêm đường stderr tiếng Việt `VẮNG`/`KHÔNG ĐO ĐƯỢC` không vỡ mã hoá); đồng thời cấm đưa `doc-gate` vào `LENH_KHONG_CO_STDOUT`, `LENH_STDOUT_JSON_ASCII` (dành cho lệnh WP1174 ASCII) hoặc `_1174_MUTATORS`.

### F2 — Hợp đồng `doc-gate` còn khe hở ở `head_branch`, ánh xạ lỗi/đầu ra và ranh giới parser
- **`class_slug`:** `spec-contract-ambiguity`
- **Mức:** `P2`
- **Cơ chế:** Quét toàn mục `Hợp đồng đề nghị` (dòng 50–111) đối chiếu `_doc_json`, `_trang_du`, `_kiem_ci`, `SHA_RE`, `build_parser` và bài học workflow lỗi cú pháp trong `CLAUDE.md` phát hiện ba khe hở cùng lớp:
  1. **`head_branch` khi `--event push` có nguy cơ lùi về run cũ (dòng 77–84):** `head_branch` không nằm trong danh sách trường định danh bắt buộc của mọi bản ghi (dòng 77–79), chỉ xuất hiện ở câu *"Với push còn yêu cầu head_branch bằng master trên ứng viên"* (dòng 82). Nếu có run cũ `id=1` (`head_branch="master"`, `success`) và run mới `id=2` (khớp `head_sha`, `event="push"`, `path=".github/workflows/ci.yml"`, `name="gate"`, nhưng `head_branch` thiếu/`null`/khác `str`/rỗng trắng), việc lọc `head_branch == "master"` trước khi kiểm định danh/chọn `max(id)` sẽ lặng lẽ lùi về run cũ — trái luật *"Không lùi về run cũ trong bất kỳ lỗi nào"*. Đặc tả cũng chưa chốt khi gặp đúng một run `push` hỏng `head_branch` thì trả `VẮNG` hay `KHÔNG ĐO ĐƯỢC`, và chưa chốt thứ tự kiểm mơ hồ `path`/`name` so với `head_branch != "master"`.
  2. **Thiếu ánh xạ rõ cho lỗi mơ hồ `path`/`name` và hợp đồng `stderr`/định dạng digest (dòng 83, 95–110):** Bảng đầu ra chưa có dòng hoặc yêu cầu `stderr` cho ca trùng một trong hai `path`/`name` mà lệch phần còn lại (thực tế còn bắt đúng chữ ký run lỗi định nghĩa workflow của GitHub khi `name == ".github/workflows/ci.yml"`, như `CLAUDE.md` đã ghi nhận). Bảng cũng chưa nói rõ `stderr` khi `success`/`pending`/`non_success` phải rỗng hay được phép có tóm tắt, và chưa ghi rõ `snapshot_sha256` là 64 hex thường ASCII.
  3. **Ranh giới `rc=2` cho đường dẫn và phạm vi `allow_abbrev=False` (dòng 70–72):** Câu *"Đường dẫn không rỗng, không phải stdin"* chưa chốt phải trả `rc=2` **trước** khi gọi `_doc_json` (nếu để `_doc_json` đọc, `Path("")` ném `IsADirectoryError` → `rc=12`, còn `Path("-")` trả `rc=12` hoặc mở nhầm tệp tên `-` nếu tồn tại). Ngoài ra `build_parser()` gốc (dòng 7826) không đặt `allow_abbrev=False`; để không đổi parser lệnh cũ thì phải nói rõ `allow_abbrev=False` chỉ áp cho subparser `doc-gate` (không chặn viết tắt tùy chọn gốc `--state-dir`), và bắt lặp cờ bằng `action="append"` (hoặc tương đương) vì mặc định `argparse` ghi đè im lặng.
  - Ghi nhận đã quét sạch phần dùng lại helper: `_trang_du` (dòng 3000–3011) đã chặn `total_count` âm/bool, `id` bool, danh sách trang rỗng `[]`, lệch `total_count` giữa các trang và trùng `id` khác nội dung (`json.dumps(..., sort_keys=True)` phân biệt `run_attempt`, `1` vs `1.0`, `1` vs `true`); chỉ còn `id <= 0` được đặc tả chặn đúng sau `_trang_du`. `_doc_json` (dòng 2991–2997) đã chặn khóa JSON trùng, `NaN`/`Infinity`, UTF-8 lỗi.
- **Vị trí:** `ops/specs/ci-d-gate-sha-r1.md` dòng 70–110; đối chiếu `.claude/dev/packet_loop.py` dòng 254, 2991–3011, 7825–7840.
- **Cách vá cả lớp:** Chốt dứt điểm trong bảng hợp đồng: (a) quy tắc và thứ tự xét `head_branch` cho `push` (mọi run khớp `head_sha` + `event=="push"` + ít nhất một trong `path`/`name` phải có `head_branch` là `str` không trắng, sai thì `KHÔNG ĐO ĐƯỢC` rc=12; không lọc `head_branch` trước khi phát hiện run hỏng/mới hơn; nêu rõ thứ tự kiểm mơ hồ `path`/`name` so với nhánh hợp lệ khác `master`); (b) bổ sung dòng bảng cho ca mơ hồ `path`/`name` (kèm ghi chú run lỗi cú pháp workflow), hợp đồng `stderr` cho từng trạng thái và định dạng `snapshot_sha256` 64 hex thường; (c) chốt `rc=2` cho đường dẫn rỗng/trắng/`"-"` trước `_doc_json`, phạm vi `allow_abbrev=False` trên subparser `doc-gate` và cơ chế đếm lặp cờ trộn `=` với tách token.

### F3 — `A1` đòi "ảnh thật đã lưu" nhưng `write_set` không có đường dẫn fixture
- **`class_slug`:** `spec-write-set-fixture-gap`
- **Mức:** `P2`
- **Cơ chế:** `A1` yêu cầu *"Một ảnh thật đã lưu và fixture tổng hợp cho từng event"*, trong khi `write_set` chỉ có `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py` (vi phạm `soan-spec` L2: mọi mục phải chiếu được vào một đường dẫn trong `write_set`). Nếu nhúng nguyên văn phản hồi thật từ GitHub API vào `packet_loop_test.py` mà không cắt gọn trường thừa, kích thước diff rất dễ vượt ước lượng 240 dòng test và chạm trần `ADR-0053`.
- **Vị trí:** `ops/specs/ci-d-gate-sha-r1.md` dòng 20–22 (`write_set`), dòng 125 (`A1`), dòng 156 (ước lượng dòng).
- **Cách vá cả lớp:** Chọn rõ một trong hai: (i) khai trong `A1` rằng ảnh thật đã lưu là bản rút gọn/khử nhạy cảm nhúng trực tiếp thành hằng trong `.claude/dev/packet_loop_test.py` (nêu rõ tập trường giữ lại và tính vào ước lượng dòng `ADR-0053`), hoặc (ii) thêm đường dẫn chính xác dưới `.claude/dev/fixtures/` vào `write_set` (`ops/ci_duong_nhanh.py` dòng 141 đã bao phủ `.claude/dev/fixtures/` trong `PHU_THUOC_PACKET_LOOP`).

### F4 — `A1`, `A3`, `A4` thiếu một số ca phản chứng và cách đo đột biến cho chốt đã nêu
- **`class_slug`:** `acceptance-criteria-coverage-gap`
- **Mức:** `P2`
- **Cơ chế:** Đối chiếu 1–1 từng mệnh đề ở `Hợp đồng đề nghị` (dòng 66–111) với `nghiem_thu` (dòng 119–140) theo `soan-spec` L3/L6:
  - **`A1`:** thiếu ca chống lùi khi `--event push` có run cũ `head_branch="master"` xanh và run mới `head_branch` thiếu/`null`/sai kiểu/rỗng; thiếu ca va chạm một phần (`path` khớp `ci.yml` nhưng `name != "gate"`, kể cả `name == ".github/workflows/ci.yml"`, và ngược lại `name == "gate"` nhưng `path != ci.yml`) đòi `rc=12` + `KHÔNG ĐO ĐƯỢC` kể cả khi đồng thời có run hợp lệ `success`; thiếu ca `push` hợp lệ với `head_branch="other"`.
  - **`A3`:** thiếu ca đường dẫn rỗng `""`, toàn khoảng trắng, `"-"`, thư mục; thiếu ca `head`/`head_sha` hex HOA và có ký tự xuống dòng cuối (`\n`, bắt lỗi regex `$` thay vì `\Z`); thiếu ca `--event` sai (`workflow_dispatch`, `PULL_REQUEST`, có khoảng trắng); thiếu ca cờ lặp trộn `--head=A --head B`; thiếu ca run ngoài tập chọn có `id <= 0`, `run_attempt <= 0`, float `1.0`, chuỗi `"1"`; thiếu ca trùng `id` giống nội dung nhưng khác thứ tự khóa JSON (phải đạt) đối lập trùng `id` với `1` vs `1.0` hoặc `true` vs `1` (phải đỏ).
  - **`A4`:** chưa nêu cơ chế chứng minh *"không chạy gh/git, không gọi mạng"* khi chạy CLI bằng tiến trình con (ví dụ đặt shim `gh`/`git` hỏng trên `PATH` và/hoặc bọc script con chặn `subprocess`/`socket` trước `main()`, kèm kiểm kê trước/sau cả `--state-dir` lẫn `cwd`); chưa nêu cách kiểm đột biến *"nối kết luận doc-gate thay K2"* mà vẫn giữ nguyên ràng buộc không thêm đường gọi vào K2 (kiểm tĩnh + giữ ca K2 cũ).
  - Đã quét `A2`: ma trận `status`/`conclusion`, thiếu khóa khác `null`, hoa/thường, `completed`+`null`, đang chạy+`success`, kết luận lạ và đột biến đã đầy đủ.
- **Vị trí:** `ops/specs/ci-d-gate-sha-r1.md` dòng 119–140.
- **Cách vá cả lớp:** Bổ sung từng ca dương/âm và đột biến tương ứng vào `A1`, `A3`, `A4` để mỗi mệnh đề hợp đồng đều có ít nhất một phép đo làm đỏ trực tiếp khi bị bỏ chốt.

### F5 — Cách diễn đạt miễn `K6`/`K7`/`D2`, ví dụ caller bash và lặp số trần `ADR-0053`
- **`class_slug`:** `waiver-and-example-hygiene`
- **Mức:** `P3`
- **Cơ chế:**
  1. `pham_vi_e` (dòng 150–153) viết *"Windows, đo Windows, full mutant audit và điều kiện CI hậu merge được miễn"* ở thì hiện tại trước khi D có head SHA. Theo `ADR-0060` (*Quyền miễn của chủ kho*), miễn máy kiểm (`K6`, `K7`, `D2`) chỉ có hiệu lực khi neo đúng SHA 40 hex của PR/merge; câu cuối của đoạn đã ghi đúng điều này, nhưng câu trước dễ gây hiểu nhầm rằng comment `#1967` tự thay được comment miễn neo exact SHA cho D.
  2. Ví dụ caller bash (dòng 55–58) bật `set -eu` nên khi `doc-gate` trả `rc=12` (kết quả bình thường với `pending`, `non_success`, `VẮNG`, `KHÔNG ĐO ĐƯỢC`), shell thoát ngay, không dọn tệp `mktemp` (`$F`) và bỏ qua bước kiểm lại head đích ở dòng 62.
  3. Dòng 156 nhắc lại chữ số *"6 tệp và 450 dòng thêm"* của `ADR-0053` thay vì chỉ trỏ về `ADR-0053` (lưu ý vệ sinh nhỏ theo mục *Con số chỉ có MỘT chỗ ở* của `ADR-0053`; giá trị hiện khớp).
- **Vị trí:** `ops/specs/ci-d-gate-sha-r1.md` dòng 55–58, 150–153, 156.
- **Cách vá cả lớp:** Chỉnh `pham_vi_e` sang dạng điều kiện (comment `#1967` là định hướng chủ trương; từng mốc `K6`/`K7`/`D2` chỉ miễn khi có dòng miễn hợp lệ neo đúng SHA của H/M); thêm `trap 'rm -f "$F"' EXIT` và bắt mã thoát `rc=0; python ... || rc=$?` trong ví dụ caller bash; có thể bỏ lặp con số trần của `ADR-0053` (chỉ giữ ước lượng của packet và con trỏ tới `ADR-0053`).

## Bảng lớp (`ADR-0068` Q1)

| `class_slug` | Finding ID | Mức cao nhất | Trạng thái | Tóm tắt lớp |
|---|---|---:|---|---|
| `codepage-matrix-coverage` | F1 | P2 | `mo` | Thiếu đăng ký subcommand mới trong chốt phủ động `_kich_ban_in()` (`cp1252`/`cp1258`) |
| `spec-contract-ambiguity` | F2 | P2 | `mo` | Khe hở hợp đồng ở `head_branch` (`push`), ánh xạ `stderr`/mơ hồ `path`/`name`, và ranh giới `rc=2`/parser |
| `spec-write-set-fixture-gap` | F3 | P2 | `mo` | Nguồn dữ liệu nghiệm thu ("ảnh thật đã lưu") chưa chiếu rõ vào `write_set` |
| `acceptance-criteria-coverage-gap` | F4 | P2 | `mo` | Mệnh đề hợp đồng ở `A1`/`A3`/`A4` thiếu ca phản chứng/đột biến và cơ chế đo offline |
| `waiver-and-example-hygiene` | F5 | P3 | `mo` | Diễn đạt miễn trước khi có SHA neo, dọn `mktemp`/`rc=12` trong ví dụ bash, lặp số `ADR-0053` |

## Tổng kết mức độ mở

- `P0`: 0 · `P1`: 0 · `P2`: 4 · `P3`: 1.
- Vì còn 4 finding `P2` mở (chưa đạt điều kiện 0 P0–P2 mở theo `ADR-0060` M1), kết luận là yêu cầu sửa trước khi đóng băng bản đặc tả thật sau khi C merge và đo lại nền.

KET_LUAN: changes_requested
