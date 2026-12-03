# Verdict packet #1525 r49 lượt 48 (lời gọi 49) — Codex

reviewed_sha: b21a652e2cb52b1db2190f099cf3cb8637709029  
reviewed_tree: 48fcfd2c0069db93c97d2742d0a84902c8870096  
base_sha: 64b7f2c14776d5d0e1d34a6be4725490956f5bec  
base_tree: 0cc14e79cecd2ce44bc4dc6cff92cadb31fd7ee4

PR #1517, packet `llm-khoan-docx`, revision 49, generation 1, Review Class `sensitive`. Reviewer `openai_codex / codex_cli / machine`, run `273297abdde9446cb434bc53a69778d0` theo launcher. Executor `claude / claude_code / machine/local`, phiên `session_015GtxrZQYT3Vt8PJdXrjEKg` theo lease. SHA-256 của prompt snapshot khớp metadata launcher: `c9a128a997391f65f6d36f9bc5e0885dd9ba3304676ce66036cb002dbefffea3`. Checkout độc lập ở detached HEAD, origin cục bộ ghi `ducthangho/tra-luat`, `core.abbrev=7`. Sandbox `workspace-write`, mạng hạn chế, Linux x86_64, Git 2.43.0, Codex CLI 0.172.0, Python 3.13.18, PyYAML 6.0.3 và Ruff 0.15.15.

## Đối chiếu lượt 46–47 và đặc tả r49

| Mục | Trạng thái | Bằng chứng |
| --- | --- | --- |
| `huong-dan-docx` [P3], lượt 47 trên `558e6c0` | **ĐÃ VÁ THẬT** | Docstring đã nêu rõ metadata được bỏ qua và thuộc tính `w:sdtPr`/`w:sdtEndPr` nằm ngoài phần đệ quy. Từng nhánh, phạm vi và điểm chặn được đối chiếu bên dưới. |
| `huong-dan-docx` [P3], lượt 46 trên `db917ee` | **ĐÃ VÁ THẬT** | Ngay tại r48, ký tự sau từ đầu và miền chữ ngoài ASCII đã được sửa. r49 đóng biểu hiện còn lại ở bộ duyệt khối. `dau_dong_cho_phep` dùng `isalpha()` để lấy từ, buộc đệm ngang rồi `isalnum()` cho cả hai nhánh. Nhánh ngoài ASCII xét trên bảng ký tự nguồn tại dòng 744–763, gồm chữ Việt dựng sẵn và các chữ Latin-1 được phép. Nhánh toàn ASCII đòi ít nhất hai chữ và loại trường hợp lặp một chữ. Chú thích dòng 575–582 và hướng dẫn dòng 418–422 khớp các điều kiện này, cùng các giới hạn về nhãn đã chốt. |
| `dong-bo-tran-review` [P3], lượt 46 trên `db917ee` | **ĐÃ VÁ THẬT ở r48. Tái mở ở r49** | Spec r48 §2.49–2.50 và §5 cùng ghi trần 48 với 47 lời gọi đã dùng, khớp lease r48 dòng 288–289 và SHA-256 `33b8699dcfbd6125ee62c3003915a9d7a3612fd88cd54cebc96473073a58cc4e`. r49 cập nhật sổ lời gọi và lease, còn sót con số cũ tại §5. |
| Spec và lease r49 | **KHỚP định danh, băm và phạm vi ghi** | Blob spec tại reviewed SHA là `00d742b66e274c2824561b2d845eae80640f5f7b`. SHA-256 của blob lẫn bản checkout là `03f1558caa762ab12691bfa75e60c39a37686b12d979ab709b987493486271c3`, khớp lease. Lease r49 ghi hạn 14:50 UTC ngày 03-12-2026 và neo đúng base. Hai chiều r47↔r48 và r48↔r49 khớp bằng `thay_the_cho` ở bản mới và `da_bi_thay_the` ở bản cũ. Write set có 255 đường dẫn, hash LF sau sắp xếp `7396f8eefbc3022f20c10ac931fb825f0c2fd27741c41e43b1c056c19754bc86`, phủ **26/26** tệp packet trong phạm vi giao, `comm -23` rỗng. |
| Phạm vi và merge `23e24c2` | **KHỚP** | `git diff --name-only 32cf3ad HEAD` có 155 đường dẫn. Giao với `git diff --name-only 23e24c2^2 HEAD` (301 đường dẫn tính cả lịch sử PR) cho 26 đường dẫn của packet. 129 đường dẫn còn lại đúng tập đưa vào qua merge (`cmp`, rc 0). Cả 129 giữ nguyên byte từ parent 2 `f40e2f4885c5f3425504470fcc3355bb1be33ca4` đến head, rc 0. Diff giữa parent 1 và commit merge rỗng ở các tệp runtime/test/golden và tài liệu/hồ sơ packet đã có, rc 0. |
| Hành vi r48–r49 | **KHỚP** | Diff `db917ee..b21a652` có 18 tệp. Thay đổi Python chỉ gồm chú thích và giá trị `_doan_trong.__doc__`, thuộc tính này không có người đọc trong tuyến CLI. Các câu lệnh, luồng điều khiển, đầu vào và đầu ra CLI giữ nguyên theo diff. Manifest cập nhật hash của CHANGELOG và `llm_route.py`. `git diff --check` rc 0 cho ba phạm vi từ `32cf3ad`, `db917ee` và `23e24c2^2` đến head. |
| `can-tai-nguyen-doc-nguon` [P2], lượt 45 | **MIỄN TRỪ CHỦ KHO** | Quyết định #1525 comment 7210498899 theo prompt và lease, chuyển sang #1571. Diff từ `32cf3ad` giữ nguyên `_chay_gioi_han`, `_thu_hoi`, `_cho_ket_qua`, tuyến `tl extract` và test runner. |
| Hồ sơ lượt 44–47 | **KHỚP** | Hồ sơ lượt 44 giữ nguyên từ `db917ee` (diff rc 0), kế thừa readback 43/43 của lượt 46. Verdict lượt 45–47 không có liên kết Markdown ngoài các khối mã. `PROMPT.md` từng lượt băm khớp `prompt_sha256` của `run.json`. Verdict và metadata các lượt 46, 47 cùng neo lần lượt `db917ee` và `558e6c0`. |

### Đối chiếu từng nhánh duyệt DOCX

| Miền | Mô tả đã đối chiếu với mã |
| --- | --- |
| Điểm vào và QName | `_doc_dieu_docx_goi` tìm `w:body` tại dòng 1533 và gọi `_doan_trong(body)` ở dòng 1541. Bộ duyệt so namespace Word trước khi xét tên cục bộ. Phần tử ngoài namespace phát `la` kể cả khi trùng tên metadata hoặc khối được hỗ trợ (dòng 1181–1185). |
| `w:p` và `w:tbl` | `p` phát bộ ba `("p", el, trong_bang)` và được phân tích ở dòng 1546. `tbl` phát `bang` và không đệ quy vào ô (dòng 1186–1190). Chú thích bộ đếm dòng 1536–1537 và hướng dẫn chặn bảng ở dòng 408 khớp hành vi này. |
| `w:sdt` | `_DON_TRI_DOCUMENT` và `_kiem_don_tri` chặn trực tiếp trường lặp `sdtPr`, `sdtEndPr` hoặc `sdtContent` trước khi bắt đầu duyệt (dòng 815–833, 1514). Khi đến bộ duyệt, thiếu `w:sdtContent` hoặc có con ngoài ba QName chính xác làm phát `la`. Trường hợp hợp lệ chỉ đi vào `w:sdtContent` (dòng 1191–1207). |
| `w:customXml` và metadata | `customXml` duyệt con bằng cùng bộ luật. Nội dung đặt trong các phần tử Word thuộc `_KHOI_BO_QUA` không được đi vào và các phần tử ấy không phát bản ghi. Danh sách ở dòng 801–803 khớp các nhóm trong docstring, phạm vi là các khối con trực tiếp gặp ở `body`, `sdtContent` và `customXml` (dòng 1198–1202). |
| Khối khác và điểm chặn | Khối còn lại phát `la` (dòng 1201–1202). Bên gọi giữ dấu `bang`/`la` ở dòng 1541–1545 và từ chối cả tệp tại dòng 1573–1574. Kiểm đơn trị và kiểm mốc move là các chốt riêng trước bước duyệt. §2.9 đã thay mô tả lịch sử đếm đoạn trong bảng, §2.16 N3 và §2.25 Y2 quy định QName và đơn trị. §2.51 mô tả đúng bộ duyệt sau các tiền kiểm này. |

## Findings THEO LỚP

| Lớp | Biểu hiện mở | Hạng | Nguồn và phép kiểm đóng lớp |
| --- | --- | --- | --- |
| `dong-bo-tran-review` | Trần hiện hành tại r49 §5 vẫn ghi 48 | P3 | Lớp từ lượt 46 trên `db917ee`, đã đóng ở r48, tái mở ở `b21a652`. Đối chiếu trần, số đã dùng và số còn lại giữa §2.51, §5 và lease r49, rồi đọc lại spec theo băm. |

### `dong-bo-tran-review` [P3] — mục nghiệm thu r49 vẫn ghi trần 48

- **Bất biến.** Trần lời gọi đang có hiệu lực phải thống nhất giữa dòng nghiệm thu của spec hiện hành, lịch sử nâng trần trong chính spec và lease cùng revision.
- **Miền và bằng chứng.** `ops/specs/llm-khoan-docx-r49.md:674` mở mục nghiệm thu bằng “trần 48 lời gọi TÍNH CHUNG”, rồi ngay trong cùng dòng ghi đã nâng đến 49 và dành một lời gọi cuối cho r49. §2.51 dòng 649 ghi quyết định nâng lên 49 sau khi đã dùng 48. Lease r49 dòng 294–295 cũng ghi `review_calls_limit: 49` và `review_calls_used_truoc: 48`. Tại r48, con số 48 ở §5 là đúng. Khi hiểu §5 của r49 theo đúng dòng nghiệm thu, lời gọi được chủ kho dành cho lượt này sẽ bị tính vượt trần.
- **Gợi ý vá.** Sửa trần hiện hành trong §5 của bản đặc tả r49 và đồng bộ `spec_hash` bằng quy trình quản lý đặc tả/lease. Giữ nguyên các mốc lịch sử 47/47 và 48/48.
- **Gợi ý kiểm.** Đọc lại §2.51, §5 và hai trường ngân sách của lease. Trước lượt này, tổng là `33 + 11 + 2 + 1 + 1 = 48` trên trần 49, còn đúng một lời gọi. Sau lượt này đã dùng 49/49. Băm byte spec và chạy lại `lease_publish.py check` hiện có. Gate này kiểm cấu trúc lease, nên đối chiếu văn xuôi vẫn cần thiết.
- **Rủi ro khi vá.** Thay mọi số 48 sẽ làm sai lịch sử r48. Sửa nội dung đặc tả làm đổi hash và có thể làm stale bằng chứng gắn với head hiện tại. Lần review này đã dùng hết trần được cấp.

## Kết quả test

Mọi lệnh Python chạy với `PYTHONDONTWRITEBYTECODE=1`. Các bản sao đo và log nằm ngoài checkout được review. Gate offline được đo trên đúng `reviewed_sha`. Các dòng có đối chứng base ghi rõ phạm vi và mã thoát từng bên.

| Lệnh | Trạng thái và mã thoát | Bằng chứng |
| --- | --- | --- |
| `python scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | **64/64** ca đạt, **295/295** đột biến bị giết, stderr rỗng. Suite có ca nhận `customXmlPr`, kiểm `sdt` thiếu nội dung, con lạ và thuộc tính lặp, khối ngoại namespace và bảng. |
| `python scripts/tl.py --deterministic workflow-audit --strict --json` | `passed`, rc 0 | `ok=true`, **201/201** lệnh leaf có đăng ký, 26 card, 11 nhóm, 60 task, 194 lệnh khả dụng, 0 lỗi và 0 cảnh báo. |
| `python scripts/tl.py --deterministic golden-test --json` | `passed`, rc 0 ở cả hai lần | `ok=true`, **20/20** ca và projection ổn định. Stdout thô ổn định **19/20**. Cả hai lần `hygiene_sweep_fixture` chỉ lệch `snapshot_age_s`, khóa biến động đã khai được runner quy đúng, không có khóa lệch ngoài khai báo. |
| `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | `passed`, rc 0 | `ok=true`, **187/187** tệp đã kiểm, 0 tệp thừa, 0 lỗi. Package hash khớp `947376361e3272f6b6441d4f6def01637c98b96a3743ec6535d4422d5bb16572`. |
| `python ops/lease_publish.py check --root . ops/leases/llm-khoan-docx-r49-g1-claude.yaml` | `passed` cục bộ, rc 0 | In “ĐĂNG ĐƯỢC” cho Issue #1525, neo `64b7f2c14776`, hết hạn 14:50 UTC. Hai phép đọc GitHub được báo bỏ qua. |
| `python scripts/tl.py --deterministic determinism-audit --strict --json` | `passed` trên bản sao ghim `core.abbrev=7`, rc 0 | `ok=true`, **15/15** phép. Lần đầu trên bản sao chưa ghim `core.abbrev` cho **14/15**, rc 2 vì golden con `doc_claims_check_fixture` phân loại mã hex khác. Bản sao ghim 7 tái lập cấu hình của checkout đã cấp và golden con đạt **20/20**. |
| `python scripts/tl.py doc-claims-check --strict --json` | `failed`, head và base cùng rc 2 | Head quét 133 tệp, base 131. Cùng 410 advisory và cùng một lỗi cứng L2 `SHA_NOT_A_COMMIT` cho `9941d8af52aeede1c78ea4e232fbe9a8d5272033`. `git cat-file -t` rc 128 trong clone nông được cấp. Lỗi ở dòng 1724 trên head, 1680 trên base sau dịch dòng từ master. |
| `loi_ruff_ci()` trong `.claude/dev/ci_dang_ky_test.py` theo adapter cross-review | `passed`, rc 0 | Pin/probe contract trả `RUFF_CONTRACT 3 []`. |
| `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | `failed` bare lint, head và base cùng rc 1 | Mỗi SHA có 12 F821, 0 F401. So kết quả sau khi bỏ đường dẫn tuyệt đối cho rc 0, đạt yêu cầu delta 0. |
| `python -m ruff check --no-cache --select F scripts/tl_core/llm_route.py scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | 0 chẩn đoán trên hai tệp. |
| `python scripts/tl.py --selftest` | `failed`, head và base cùng rc 1 | Lần đối chứng với thư mục tạm và journal riêng, `core.abbrev=7`: head **1774/1790**, base **1773/1789**, transport **12/12** mỗi bên. Cùng 16 ID đỏ (`cmp`, rc 0). Head có thêm ca `r1525_llm_khai_niem_tep_docx_cau_truc` và ca này đạt. |

Danh sách 16 ID đỏ sau sắp xếp có cùng SHA-256 `6c344d8f8a71b854460d8d4badd425904bdd116177ea8b3e14bd2387a2a14505`. Mười bốn ca thuộc các nhóm prompt đã ghi nhận với `/tmp/.git` rỗng: 8 ca `r973_bootstrap_*`, 5 ca `wp433_*` và `wp727_tl_gws_refresh`. Hai ca còn lại là `r226_nguong_l2_troi_theo_abbrev_va_ci_ghim` và `r268_l2_trichotomy_theo_trang_thai_object`, cùng đỏ ở base. Lần đầu chạy song song dùng chung thư mục tạm, head 1771/1790 và base 1771/1789, cùng có thêm hai ca L2 phụ thuộc cấu hình chưa ghim và riêng head đỏ `r3_config_write_journaled`. Ca này dùng tên tệp tạm cố định và đạt ở cả hai SHA khi chạy cô lập. Bằng chứng đối chứng không cho thấy ca đỏ phát sinh từ packet. Selftest N/N và doc-claims strict vẫn đỏ trong môi trường này.

## Không đo được

- `skipped` đối với hai phép đọc Issue/PR và dò comment của `lease_publish.py check`. `not_run` đối với GitHub/CI, xác nhận remote hiện hành và Windows native. Phạm vi kiểm liên kết và thẩm quyền là hồ sơ offline đã cấp.
- `not_run` đối với API Claude/Anthropic thật, model thật, LIVE và ca mới. Đối chiếu từng phần tử trong danh sách bỏ qua và biên chữ Latin-1 dựa vào đọc mã và ca hiện hữu. Chưa đo thực nghiệm từng biến thể DOCX ngoài bộ ca đã có.
- `KHONG_DO_DUOC` đối với model và effort phục vụ. Metadata launcher còn `dang_chay` lúc đọc. Mã thoát cuối của lượt review, hash stdout cuối và delivery receipt thuộc lần đọc sau khi writer kết thúc. Cây nguồn Executor nằm ngoài phạm vi quan sát.

## Nhật ký và đối chiếu cuối lượt

- Log lệnh, mã thoát, danh sách tệp, hai danh sách ID selftest đỏ và `stdout-SHA256SUMS` ở `/tmp/wp1525-r49-evidence.bORFyFTg/`. Với r48, dùng `558e6c0` theo Git và hồ sơ lượt 47. Mục r48 trong prompt ghi lại SHA của r49, trong khi parent trực tiếp của head là đúng commit r48 `558e6c080075c863961f56293c02c9a3ba8a28b0`.
- Head và tree khớp ở đầu và cuối. Diff tracked và diff index rỗng, rc 0. Fixture ignored do golden sinh trên checkout đã chuyển ra scratch. Snapshot cuối chỉ thêm `.review/VERDICT.md` so với mốc đầu có `.codex/` ignored. Phép so phản ánh hai mốc quan sát.
- Tổng còn mở 1 lớp P3, 1 biểu hiện. Lời gọi 49/49 đã dùng.

P0_mo: 0
P1_mo: 0
P2_mo: 0
P3_mo: 1
VERDICT: REQUEST_CHANGES
