# Verdict packet #1525 r47 lượt 47 — Codex

reviewed_sha: db917eeac207602b28a7de6424e765f5ed40c685
reviewed_tree: 277cd227b3f8b62611dfeee5af6ee123f75e9ed8
base_sha: 64b7f2c14776d5d0e1d34a6be4725490956f5bec
base_tree: 0cc14e79cecd2ce44bc4dc6cff92cadb31fd7ee4

PR #1517, packet `llm-khoan-docx` revision 47, generation 1, Review Class `sensitive`. Reviewer `openai_codex / codex_cli / machine`, run `5d196086a9a04122b1cbac290a0c1f65` theo hồ sơ launcher. Executor `claude / claude_code / machine/local` theo lease, với session `session_015GtxrZQYT3Vt8PJdXrjEKg` ghi ở lease và commit. Checkout rời, detached tại đúng SHA, `origin` trỏ `ducthangho/tra-luat`, `core.abbrev=7`. Linux x86_64, Python 3.13.18, Git 2.43.0, Codex CLI 0.172.0, Ruff 0.15.15, sandbox `workspace-write` và mạng hạn chế.

## Đối chiếu lượt 45 và đặc tả r47

| Mục | Trạng thái | Bằng chứng |
| --- | --- | --- |
| `lien-ket-bang-chung-review` [P3], lượt 45, §2.48 | **ĐÃ VÁ THẬT** | Đọc lại **43/43** liên kết của lượt 44 từ vị trí archive. Kiểm 34 liên kết blob, 6 liên kết tương đối và 3 liên kết neo nội bộ, tính cả đích lặp. Khi thay mọi đích liên kết bằng cùng một placeholder rồi băm, bản lưu cũ và mới cho cùng SHA-256 `4405e6202e4b2de3d4b91de5c4731ecebad195bafe2a890fdc6ea472fc90ba45`. Lượt 45 có 0 liên kết Markdown. |
| `huong-dan-docx` [P3], lượt 45, §2.48 | **VÁ MỘT PHẦN** | Hướng dẫn đã nêu rõ `‘` qua chốt đầu nhưng `‘`/`’` làm nguồn thô bị chặn ở chốt phân cách. Điều kiện từ ASCII không lặp một chữ đã có. Docstring và chú thích bộ đếm đã nêu việc chặn bảng và bỏ qua ô. Các mô tả cùng lớp vẫn lệch ở điều kiện ký tự sau từ đầu, miền chữ ngoài ASCII và phạm vi duyệt nội dung. |
| `can-tai-nguyen-doc-nguon` [P2], lượt 45, §2.48 | **MIỄN TRỪ CHỦ KHO** | Issue #1525, comment `7210498899` theo prompt và lease r47, chuyển sang Issue #1571. Diff từ `32cf3ad` giữ nguyên `_chay_gioi_han`, `_thu_hoi`, `_cho_ket_qua`, tuyến `tl extract` và test runner. Không có biểu hiện xấu đi trong diff được giao. |
| Runtime và merge `23e24c2` | **KHỚP** | Toàn diff `32cf3ad..db917ee` có 143 đường dẫn, gồm 14 của packet và 129 từ master, hai tập không giao. Cả 129 đường dẫn lấy qua merge khớp parent 2 `f40e2f4885c5f3425504470fcc3355bb1be33ca4` theo `git diff --exit-code` trên tập đó, rc 0. Diff `23e24c2^2..db917ee` có 289 đường dẫn, bao gồm phần lịch sử của PR. Sáu tệp trọng yếu được yêu cầu giữ nguyên byte từ `aa789f8` tới head, rc 0. |
| Hành vi của phần packet sau lượt 45 | **KHỚP** | `git diff 32cf3ad HEAD -- scripts/` chỉ chạm `llm_route.py` ở docstring `_doan_trong` và chú thích bộ đếm. Giá trị `__doc__` thay đổi, điều khiển luồng, đầu vào và đầu ra CLI giữ nguyên theo diff. `llm_route_test.py`, `ops_misc.py`, `tl_selftest.py`, `command_registry.py` và golden `parser_surface.json` giữ nguyên byte. Hai commit sau merge chỉ chạm spec và lease r47. |
| Lease, spec hash và write set r47 | **KHỚP** | `sha256sum` của spec checkout và blob tại head đều cho `1c99afae5f9596a1badb7da76872108d67346b56d3eafb65f9e4f6dbf0f0ed27`, trùng lease. Write set 243 đường dẫn cho hash `785e3b710acd89078e1835e55d8f04ac1d56e23e4c0222cab107535c49a63690`. Đối chiếu bằng `comm -23` cho 0 đường dẫn ngoài lease, đủ **14/14** tệp packet (12 trước merge và 2 sau merge). Lease r47 từ `2026-12-03T04:59:00Z` tới `2026-12-03T12:59:00Z`. `thay_the_cho: []` có lý do ở `revision_ly_do` và §2.49 vì r46 đã hết hạn `2026-11-27T12:02:00Z`. §2.49 đã ghi sự cố push merge sau hạn r46. |
| Trần gọi Codex trong §2.49 và §5 | **CÒN LỆCH** | Lease và prompt thống nhất 46 lượt đã dùng trước đó và trần 47. Đặc tả r47 vẫn ghi không gọi (46/46) ở §2.49 và trần 46 ở §5. |

Sáu tệp so byte qua merge là `scripts/tl_core/llm_route.py`, `scripts/tl_core/llm_route_test.py`, `scripts/tl_core/ops_misc.py`, `scripts/tl_selftest.py`, `docs/GOI_AGENT_DA_NEN.md`, `RELEASE_MANIFEST.json`. `git diff --check` trên phần packet đổi sau lượt 45 và trên `23e24c2^2..HEAD` đều rc 0.

### Đích liên kết lượt 44 đã đọc lại

Tất cả 34 đích blob cùng ghim `cc7fac74fd99fa2ecc9a84017357657e2fff0d5f`, khớp `reviewed_sha` và `head` trong `run.json` của lượt 44. `git cat-file --batch-check` xác nhận sáu blob. `git show` và `sed -n` đọc được đúng các dòng sau.

| Đích blob | Dòng đã đọc | Số liên kết |
| --- | --- | --- |
| `scripts/tl_core/llm_route.py` | 587, 696, 800, 932, 1033, 1129, 1256, 1401, 1498, 1540, 1557, 1663, 1679, 1689, 1785, 1865 (hai lần), 1982, 2000, 2036, 2052, 2066, 2080 | 23 |
| `scripts/tl_core/llm_route_test.py` | 1920, 2151, 2377, 2789 | 4 |
| `scripts/tl_core/ops_misc.py` | 3037, 3140 | 2 |
| `docs/GOI_AGENT_DA_NEN.md` | 390 | 1 |
| `docs/PROTOCOL_DA_PHIEN.md` | 770, 812 | 2 |
| `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` | 32, 43 | 2 |

Từ `ops/acceptance/llm-khoan-docx/r1/review-44-codex/`, `realpath -e` mở đúng năm tệp đích tương đối. Đó là spec r44, lease r44 (hai liên kết), `LIEN_KET.md`, verdict lượt 43 (dòng 48 là lớp `can-tai-nguyen-doc-nguon`) và verdict lượt 10 của #1514 (dòng 35 là finding K1). Cả ba liên kết `#nhat-ky-scratch` trỏ `<a id="nhat-ky-scratch"></a>` tại dòng 115. `PROMPT.md` và `run.json` cùng thư mục, hash prompt `689a16bb5df74ca5152f53df95a0c3b0e45f7a1c71bac77d5528656fce8bc5b1` khớp hồ sơ run.

## Findings THEO LỚP

### `huong-dan-docx` [P3] — mô tả đầu dòng và phạm vi duyệt DOCX

- **Bất biến.** Chỉ dẫn và chú thích mô tả đúng tập đầu dòng qua các chốt văn bản thô và các khối bộ đếm DOCX thật sự duyệt.
- **Miền và bằng chứng.** Cả nguồn thô `--tep` và `<số hiệu>`, có số hay mất số, qua `tach_khoan` rồi `dau_dong_cho_phep`. Chú thích tại `scripts/tl_core/llm_route.py:578` vẫn ghi rằng sau đệm ngang phải là chữ cái. Mã tại dòng 658 dùng `isalnum()`, đúng với §2.40 và ca dương `Điều 3 của quy chế …` ở `llm_route_test.py:2009`. Câu vừa sửa ở `docs/GOI_AGENT_DA_NEN.md:419` ghi đúng phần chữ hoặc số nhưng thu hẹp nhánh từ đầu ngoài ASCII thành chữ mang dấu tiếng Việt. Mã tại `llm_route.py:664` nhận chữ cái ngoài bảng ASCII trong miền ký tự nguồn, gồm cả chữ Latin-1 được phép ở dòng 752. Với DOCX, docstring vừa sửa ở `llm_route.py:1167–1168` nói rõ bỏ qua ô nhưng vẫn kết bằng “không bỏ nội dung nào”. Nhánh bảng chỉ phát `bang` và khối ngoài miền đi tới lỗi tại dòng 1561–1562. Đây là sai khác mô tả, không có hồi quy hành vi đã đo.
- **Hint patch.** Chốt cách diễn đạt chung theo §2.40 và mã kiểm miền. Sau từ đầu là đệm ngang rồi chữ hoặc số. Nhánh từ ngoài ASCII áp cho chữ cái hợp lệ của toàn nguồn, như chữ Việt hoặc chữ Latin-1 được phép. Rút gọn docstring thành quy tắc phát dấu bảng/khối lạ và duyệt các đoạn ngoài bảng. Giữ nguyên các chốt thực thi.
- **Hint test.** Đối chiếu mô tả với các ca đã có về `Điều 3 của quy chế …`, từ lặp `aa`, hai tuyến thô và `ca_cau_truc_docx_bang`. Xác nhận mô tả và §2.40 thống nhất ở cả đầu vào qua và bị chặn. Biên chữ Latin-1 ở vị trí từ đầu được xác lập bằng đọc mã.
- **Rủi ro khi vá.** Sửa chữ mô tả có thể vô tình mở rộng danh sách ký tự của toàn nguồn hoặc biến điều kiện đầu dòng thành lời hứa đã qua mọi chốt. Giữ cách diễn đạt theo từng chốt và dùng ca âm đối chứng.

### `dong-bo-tran-review` [P3] — đặc tả r47 còn dùng trần trước khi nâng

- **Bất biến.** Đặc tả đóng băng và lease cùng revision phải nêu cùng trần có hiệu lực khi review exact head, với các con số cũ được ghi dưới mốc lịch sử tương ứng.
- **Miền và bằng chứng.** Commit `db917ee` đổi lease thành `review_calls_limit: 47`, `review_calls_used_truoc: 46` và nêu quyết định 03-12 cho đúng một lượt offline. Prompt khai lời gọi 47/47. `ops/specs/llm-khoan-docx-r47.md:633` vẫn nói r47 không gọi Codex (46/46) và dòng 652 vẫn ghi trần 46 ở điều kiện nghiệm thu hiện hành. Dòng 618 nói 46/46 theo mốc r46 và phù hợp lịch sử. Lệnh kiểm lease xanh vì hash spec đúng byte, còn hai chỗ diễn giải r47 mâu thuẫn với quyết định áp dụng cho lượt này.
- **Hint patch.** Cập nhật §2.49 và §5 theo cùng quyết định nâng trần đã ghi ở lease. Ghim trần 47, 46 lượt dùng trước r47 và một lượt cuối trên head sẽ land. Đồng bộ lại hash spec theo cơ chế cấp quyền hiện hành.
- **Hint test.** Đọc ba nguồn, spec, lease và prompt được ghim, để kiểm số đã dùng và số lượt còn lại. Chạy lại `lease_publish.py check` để xác nhận hash, rồi đối chiếu riêng nội dung §2.49 và §5 với lease.
- **Rủi ro khi vá.** Thay số 46 đồng loạt sẽ làm sai lịch sử r46 hoặc biến lượt 47 thành quyền gọi tiếp trên một head khác. Giữ giới hạn một lượt của quyết định đã cấp.

## Kết quả test

Sáu lệnh trong prompt chạy tại exact head với `PYTHONDONTWRITEBYTECODE=1`. Selftest đối chứng chạy cùng môi trường trên bản sao Git cục bộ tại exact base. Các phép bổ sung theo §5 r47 chạy ở bản sao Git cùng SHA tương ứng.

| Lệnh | Trạng thái và mã thoát | Bằng chứng |
| --- | --- | --- |
| `python scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | **64/64** ca và **295/295** đột biến bị giết. |
| `python scripts/tl.py --deterministic workflow-audit --strict --json` | `passed`, rc 0 | `ok=true`, **201/201** lệnh leaf có đăng ký, 26 card, 11 nhóm, 60 task, 194 lệnh khả dụng, 0 lỗi và 0 cảnh báo. |
| `python scripts/tl.py --deterministic golden-test --json` | `passed`, rc 0 | `ok=true`, **20/20** ca đạt và **20/20** projection ổn định. Raw **19/20**. `hygiene_sweep_fixture` có `raw_stable=false`, `projection_stable=true`, `diff={}`. |
| `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | `passed`, rc 0 | `ok=true`, **187/187** tệp kiểm, 0 tệp thừa, 0 lỗi. Package hash khớp `6f6c9bc5815f32f06e25b3d7c9ce3d85103560d9217b1eed4fc1f254c2bcf9d7`. |
| `python ops/lease_publish.py check --root . ops/leases/llm-khoan-docx-r47-g1-claude.yaml` | `passed` cục bộ, rc 0 | Lệnh báo “ĐĂNG ĐƯỢC”, Issue #1525, neo `64b7f2c14776`, hạn `2026-12-03T12:59:00Z`. Hai phép GitHub được lệnh báo `skipped`. |
| `python scripts/tl.py --selftest` | `failed`, head và base rc 1 | Head **1774/1790**, base **1773/1789**, transport **12/12** mỗi bên. Cùng 16 ID đỏ, `cmp` rc 0. Head đạt `r1525_llm_khai_niem_tep_docx_cau_truc`. |
| `python scripts/tl.py --deterministic determinism-audit --strict --json` | `passed`, rc 0 | `ok=true`, **15/15** phép. |
| `python scripts/tl.py doc-claims-check --strict --json` | `failed`, head và base rc 2 | Head quét 133 tệp, base 131. Mỗi bên có 410 advisory và cùng một lỗi cứng L2 `SHA_NOT_A_COMMIT` cho `9941d8af52aeede1c78ea4e232fbe9a8d5272033`. `git cat-file -t` rc 128 trong kho nông được cấp. Dòng nguồn dịch từ 1680 lên 1724 sau thay đổi tài liệu từ master. |
| `loi_ruff_ci()` từ `.claude/dev/ci_dang_ky_test.py`, qua `python -B -c` theo adapter | `passed`, rc 0 | Pin/probe contract cho `RUFF_CONTRACT 3 []`. |
| `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | `failed` bare lint, head và base rc 1 | Hai bên cùng 12 F821, 0 F401. Kết quả JSON khớp sau bỏ tên tệp tuyệt đối. Tiêu chí delta 0 đạt. |
| `python -m ruff check --no-cache --select F scripts/tl_core/llm_route.py scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | 0 chẩn đoán trên hai tệp. |

Tập 16 ID selftest đỏ đã sắp xếp có SHA-256 `6c344d8f8a71b854460d8d4badd425904bdd116177ea8b3e14bd2387a2a14505` ở cả hai SHA. Có 8 ca `r973_bootstrap_*`, 5 ca `wp433_*` và `wp727_tl_gws_refresh`, trùng nhóm môi trường `/tmp/.git` rỗng đã nêu trong prompt. Hai ca còn lại là `r226_nguong_l2_troi_theo_abbrev_va_ci_ghim` và `r268_l2_trichotomy_theo_trang_thai_object`, cùng đỏ ở base. Tập lỗi không tăng qua diff. Gate selftest N/N và doc-claims strict vẫn đỏ trong môi trường này.

## Không đo được

- `skipped` theo `lease_publish.py check` cho hai lớp đối chiếu Issue/PR và dò comment. `not_run` cho GitHub, trạng thái remote hiện hành, khả năng bấm liên kết qua giao diện GitHub, CI và Windows native trên exact head. Readback liên kết dùng Git object và tệp cục bộ. Diff toàn PR vẫn chứa runner subprocess thuộc diện Windows `required` theo ADR-0060 M3.
- `not_run` cho model thật, `claude -p`, Claude/Anthropic API và LIVE. `not_run` cho ca mới về biên chữ Latin-1 trong chốt từ đầu, mẫu xuất DOCX mới hoặc thử đua và thu hồi tài nguyên ngoài ca hiện có. Phép đọc mã và suite offline giữ phạm vi được giao.
- `KHONG_DO_DUOC` cho model và effort đã phục vụ. Launcher còn `dang_chay` lúc đọc, với SHA-256 prompt `a907ce90a77a027edef18ff9eab3fd7ce56ce31561193d4b120e4816ae2a6f1e` khớp file snapshot. Mã thoát terminal, hash stdout cuối và delivery receipt cần đọc sau khi launcher kết thúc. Cây nguồn của Executor nằm ngoài phạm vi quan sát.
- Log stdout/stderr, mã thoát và hai danh sách ID selftest ở `/tmp/wp1525-r47-review.ooP6uqzK/`. Hai thư mục ignored được test sinh trong checkout giao nhận (`references/golden/fixtures/`, `scripts/.tl_state/`) đã chuyển ra scratch sau khi đo. HEAD/tree đầu và cuối khớp. Diff tracked và index rỗng, rc 0. Snapshot cuối chỉ thêm `.review/VERDICT.md` và thấy `.codex/` ignored đã có từ đầu. Đây là đối chiếu tại hai thời điểm.

P0_mo: 0
P1_mo: 0
P2_mo: 0
P3_mo: 2
VERDICT: REQUEST_CHANGES
