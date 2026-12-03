# Verdict packet #1525 r48 lượt 47 (lời gọi 48) — Codex

reviewed_sha: 558e6c080075c863961f56293c02c9a3ba8a28b0
reviewed_tree: 4f2c77cd05d9de566343f9fbe629cc60990295fa
base_sha: 64b7f2c14776d5d0e1d34a6be4725490956f5bec
base_tree: 0cc14e79cecd2ce44bc4dc6cff92cadb31fd7ee4

PR #1517, packet `llm-khoan-docx`, revision 48, generation 1, Review Class `sensitive`. Reviewer `openai_codex / codex_cli / machine`, run `97dda34520ae4fbeb3436cad90378d96` theo hồ sơ launcher. Executor `claude / claude_code / machine/local`, phiên `session_015GtxrZQYT3Vt8PJdXrjEKg` theo lease. SHA-256 prompt `6e92d86b6a2073499dfb7377a176589df811b280984abce00f0ef0ff0691c7ed` khớp hồ sơ launcher. Cây review rời ở detached HEAD, `origin` trỏ `ducthangho/tra-luat`, `core.abbrev=7`. Sandbox `workspace-write`, Linux x86_64, Python 3.13.18, Git 2.43.0, Codex CLI 0.172.0 và Ruff 0.15.15. Bộ test chạy trên các bản sao Git cục bộ ở hai SHA nêu trên, với `PYTHONDONTWRITEBYTECODE=1`.

## Đối chiếu lượt 46 và đặc tả r48

| Mục | Trạng thái | Bằng chứng |
| --- | --- | --- |
| `huong-dan-docx` [P3], lượt 46 trên `db917ee`, §2.50 | **VÁ MỘT PHẦN** | Chú thích `llm_route.py:575–580` và hướng dẫn `docs/GOI_AGENT_DA_NEN.md:418–422` đã khớp `dau_dong_cho_phep` ở `llm_route.py:645–671`: sau từ đầu phải có đệm ngang rồi một chữ cái hoặc chữ số (`isalnum`), cả hai nhánh đều áp dụng. Từ đầu có chữ ngoài ASCII, gồm chữ Việt dựng sẵn và Latin-1 trong bảng ở dòng 750–763, đi qua tiêu chí ký tự ở dòng 666. Từ toàn ASCII phải dài ít nhất hai chữ cái và không lặp một chữ. Câu mới về việc không bỏ qua khối trong docstring `_doan_trong` vẫn mâu thuẫn với nhánh bỏ qua metadata đã cho phép. |
| `dong-bo-tran-review` [P3], lượt 46 trên `db917ee`, §2.49, §2.50 và §5 | **ĐÃ VÁ THẬT** | §2.49 phân biệt bản đầu r47 (`15826b0`, 46/46) với lần nâng trần ở `db917ee` (lời gọi 47, lượt 46). §2.50 và §5 ghi trần 48 với một lời gọi cuối trên head dự kiến land. Lease r48 dòng 288–289 ghi `review_calls_limit: 48` và `review_calls_used_truoc: 47`. Sổ §5 cộng 33 + 11 + 2 + 1 = 47 lời gọi trước r48. |
| Lease, spec hash và write set r48 | **KHỚP** | `sha256sum` của đặc tả checkout và blob HEAD đều cho `33b8699dcfbd6125ee62c3003915a9d7a3612fd88cd54cebc96473073a58cc4e`, trùng `spec_hash`. Write set 249 đường dẫn có hash LF sau sắp xếp `0b33f947d9d51d2691e4126da91b3fed719fe2dffff674a56577e94b23163280`. `comm -23` cho 0 đường dẫn thiếu, đủ **20/20** tệp packet. `thay_the_cho` của r48 trỏ r47 và `da_bi_thay_the` của r47 trỏ r48. Lease r48 từ 06:27 đến 14:27 UTC ngày 03-12-2026. |
| Phạm vi merge `23e24c2` | **KHỚP** | `git diff --name-only 32cf3ad HEAD` có 149 đường dẫn. Giao với `git diff --name-only 23e24c2^2 HEAD` cho 20 đường dẫn của packet. 129 đường dẫn còn lại khớp chính xác tập đi vào qua merge (`cmp`, rc 0), và cả 129 khớp parent 2 `f40e2f4885c5f3425504470fcc3355bb1be33ca4` tại head (`git diff --exit-code`, rc 0). So các tệp runtime, test, golden liên quan, hướng dẫn và manifest qua chính mốc merge cũng rc 0. |
| Hành vi runtime r48 | **KHỚP** | `git diff db917ee HEAD` có 12 tệp. Thay đổi duy nhất trong mã Python là chú thích đầu dòng và giá trị `_doan_trong.__doc__`. Thân hàm, luồng điều khiển và đường vào CLI giữ nguyên theo diff. Manifest chỉ cập nhật số byte và hash để phản ánh nội dung mới của CHANGELOG và `llm_route.py`. `git diff --check` cho diff r48 và diff toàn PR so với parent 2 đều rc 0. |
| `can-tai-nguyen-doc-nguon` [P2], lượt 45, §2.48 | **MIỄN TRỪ CHỦ KHO** | Prompt và lease dẫn quyết định tại Issue #1525, comment 7210498899, chuyển sang Issue #1571. Diff từ `32cf3ad` giữ nguyên `_chay_gioi_han`, `_thu_hoi`, `_cho_ket_qua`, tuyến `tl extract` và các ca runner. |
| Hồ sơ lượt 44–46 | **KHỚP** | Bản r48 giữ nguyên hồ sơ lượt 44 sau khi lượt 46 đã kiểm 43/43 đích. Verdict lưu trong `review-46-codex` và `run.json` cùng neo `db917eeac207602b28a7de6424e765f5ed40c685`. Hash `PROMPT.md` khớp `prompt_sha256` trong hồ sơ run. Hai verdict lượt 45 và 46 không dùng cú pháp liên kết Markdown. `GHI_CHU.md` giải thích tiêu đề dùng số lời gọi 47. |

## Findings THEO LỚP

### `huong-dan-docx` [P3] — docstring vẫn nói quá phạm vi duyệt khối DOCX

- **Bất biến.** Mô tả bộ duyệt phải phân biệt đoạn văn được phát, khối bảng hoặc khối lạ được báo để chặn tệp, và metadata được bỏ qua có chủ đích.
- **Miền và bằng chứng.** `scripts/tl_core/llm_route.py:1171` mới ghi “Không khối nào bị bỏ IM LẶNG”. Ở dòng 1192–1193, khối Word có tên trong `_KHOI_BO_QUA` đi hết vòng lặp mà không phát bản ghi, như `w:sectPr`, mốc bookmark và `w:customXmlPr` (dòng 799–802). Khi `w:sdt` hợp lệ, bộ duyệt chỉ đệ quy vào `w:sdtContent`, nên `w:sdtPr` và `w:sdtEndPr` cũng được bỏ qua (dòng 1182–1189). Quy tắc áp dụng từ body lẫn khi đi qua wrapper. Bên đọc từ chối các dấu `bang` và `la` ở dòng 1564–1565. §2.5 B6 của đặc tả đã ghi thuộc tính wrapper được bỏ qua. Biểu hiện này thuộc cùng lớp mô tả đã ghi ở lượt 45 và 46. Hành vi runtime giữ nguyên qua bản vá.
- **Gợi ý vá.** Sửa câu khái quát trong docstring `_doan_trong`. Nêu rằng bộ duyệt bỏ qua metadata được phép, chỉ đi vào phần nội dung của `w:sdt` hợp lệ, và phát dấu `bang` hoặc `la` để bên đọc chặn bảng hoặc khối không hỗ trợ.
- **Gợi ý test.** Đối chiếu docstring với ba đường có sẵn trong `llm_route_test.py`: `ca_cau_truc_docx_dat` chấp nhận `w:customXmlPr` (dòng 1394–1396), `ca_cau_truc_docx_bang` từ chối bảng, và `ca_cau_truc_docx_chan` làm chết đột biến bỏ qua khối lạ. Kiểm docstring theo chính điều kiện lọc QName và danh sách metadata trong mã.
- **Rủi ro khi vá.** Nếu mô tả chung rằng bỏ qua mọi thuộc tính hoặc mọi phần tử ngoài đoạn văn, người đọc có thể hiểu nhầm rằng phần tử ngoài namespace Word được bỏ qua. Chỉ mô tả danh sách và wrapper mà mã đã xét.

## Kết quả test

| Lệnh | Trạng thái và mã thoát | Bằng chứng |
| --- | --- | --- |
| `python scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | **64/64** ca đạt, **295/295** đột biến bị giết, stderr rỗng. |
| `python scripts/tl.py --deterministic workflow-audit --strict --json` | `passed`, rc 0 | `ok=true`, **201/201** lệnh leaf có đăng ký, 26 card, 11 nhóm, 60 task, 194 lệnh khả dụng, 0 lỗi và 0 cảnh báo. |
| `python scripts/tl.py --deterministic golden-test --json` | `passed`, rc 0 | `ok=true`, **20/20** ca ổn định ở cả raw và projection. |
| `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | `passed`, rc 0 | `ok=true`, **187/187** tệp kiểm, 0 tệp thừa, 0 lỗi, hash khớp `8970fa3ca0dd5b229779178e74f2806c7b0a9533e2e48f79a97fed304f3ad447`. |
| `python ops/lease_publish.py check --root . ops/leases/llm-khoan-docx-r48-g1-claude.yaml` | `passed` cục bộ, rc 0 | Báo “ĐĂNG ĐƯỢC”, Issue #1525, neo `64b7f2c14776`, hạn 14:27 UTC. Hai lớp GitHub được báo bỏ qua. |
| `python scripts/tl.py --selftest` | `failed`, head và base rc 1 | Head **1774/1790**, base **1773/1789**. Cùng 16 ca đỏ, `cmp` rc 0. Transport **12/12** ở mỗi SHA. Ca mới `r1525_llm_khai_niem_tep_docx_cau_truc` đạt trên head. |
| `python scripts/tl.py --deterministic determinism-audit --strict --json` | `passed`, rc 0 | `ok=true`, **15/15** phép ở chế độ strict. |
| `python scripts/tl.py doc-claims-check --strict --json` | `failed`, head và base rc 2 | Head quét 133 tệp, base 131. Cả hai cùng có 410 advisory và một lỗi cứng L2 `SHA_NOT_A_COMMIT` cho OID `9941d8af52aeede1c78ea4e232fbe9a8d5272033`. `git cat-file -t` rc 128 trong kho nông được cấp. |
| `loi_ruff_ci()` chạy theo lệnh trong adapter cross-review | `passed`, rc 0 | Pin/probe contract báo `RUFF_CONTRACT 3 []`. |
| `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | `failed` bare lint, head và base rc 1 | Hai bên có 12 F821 và 0 F401. So JSON sau khi bỏ cột đường dẫn tuyệt đối cho rc 0, đạt tiêu chí delta bằng 0. |
| `python -m ruff check --no-cache --select F scripts/tl_core/llm_route.py scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | 0 chẩn đoán. |

Danh sách ID selftest đỏ sắp xếp có SHA-256 `6c344d8f8a71b854460d8d4badd425904bdd116177ea8b3e14bd2387a2a14505` ở cả hai SHA. Tám ca `r973_bootstrap_*`, năm ca `wp433_*` và `wp727_tl_gws_refresh` trùng nhóm báo trước liên quan đến `/tmp/.git` rỗng. Hai ID còn lại là `r226_nguong_l2_troi_theo_abbrev_va_ci_ghim` và `r268_l2_trichotomy_theo_trang_thai_object`, cùng đỏ trên base. Kết quả selftest N/N và doc-claims strict vẫn đỏ trong môi trường này. So với base, không thấy ca đỏ phát sinh.

Lệnh Ruff pin/probe của adapter chạy từ bản sao head.

```bash
python -B -c 'import pathlib,runpy,sys; m=runpy.run_path(str(pathlib.Path(sys.argv[1])/".claude/dev/ci_dang_ky_test.py")); errors,count=m["loi_ruff_ci"](); print("RUFF_CONTRACT",count,errors); sys.exit(bool(errors) or count == 0)' .
```

## Không đo được

- `skipped` cho đối chiếu Issue/PR và dò comment theo đầu ra `lease_publish.py check`. `not_run` cho GitHub, CI và Windows native trên exact head. Phần runner subprocess trong diff toàn PR vẫn thuộc phạm vi kiểm Windows theo ADR-0060 M3.
- `not_run` cho API Claude/Anthropic, model thật và LIVE. Biên Latin-1 ở từ đầu được đối chiếu theo mã và bảng ký tự. Những biến thể DOCX mới ngoài fixture hiện có, phép đo riêng cho các metadata khác trong `_KHOI_BO_QUA` và ca thu hồi mới nằm ngoài bộ test được giao.
- `KHONG_DO_DUOC` cho model và effort phục vụ, vì metadata của run `97dda34520ae4fbeb3436cad90378d96` còn ở `dang_chay` lúc đọc và chưa có hai trường này. Mã thoát cuối của launcher, hash stdout cuối và delivery receipt thuộc lần đọc sau khi writer kết thúc. Cây nguồn Executor nằm ngoài phạm vi quan sát.

## Nhật ký và đối chiếu cuối lượt

- Log stdout, stderr, mã thoát từng lệnh, danh sách phạm vi diff, write set và hai danh sách selftest đỏ nằm ở `/tmp/wp1525-r48-review.88x7mEPv/`. Thư mục ignored mà các phép đo sinh ra nằm trong hai bản sao scratch.
- HEAD và tree trên checkout review khớp đầu và cuối. `git diff --exit-code` và `git diff --cached --exit-code` đều rc 0. `git status --porcelain=v1 --untracked-files=all --ignored=matching` chỉ thêm `.review/VERDICT.md` so với mốc đầu có `.codex/` ignored. Đây là đối chiếu tại hai mốc.
- Lời gọi 48/48 đã dùng và còn một lớp P3 mở. Đây là điểm dừng theo trần lease r48.

P0_mo: 0
P1_mo: 0
P2_mo: 0
P3_mo: 1
VERDICT: REQUEST_CHANGES
