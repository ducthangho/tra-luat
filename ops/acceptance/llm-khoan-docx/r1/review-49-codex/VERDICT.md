# Verdict packet #1525 r50 lượt 49 (lời gọi 50) — Codex

reviewed_sha: 52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51
tree_sha: bd98b811b8480852f56d37d74b8c152f07721659
base_sha: 64b7f2c14776d5d0e1d34a6be4725490956f5bec

- Reviewer độc lập `openai_codex / codex_cli / machine`, run `7fb5e3e0e62a4c888704f08cd96a2b89` theo `run.json` của assignment. Executor theo lease `claude / claude_code / machine/local`, review class `sensitive`, revision 50, generation 1.
- Checkout detached của `ducthangho/tra-luat`. Mốc giới hạn phạm vi lượt này là `32cf3ad5b10f32eff31c10ce64a13e89cb4fd99d` và cha master của merge là `f40e2f4885c5f3425504470fcc3355bb1be33ca4`.
- SHA-256 bytes của spec r50 tại exact HEAD và tệp local đều là `4b41537340340540596a60344abb5daf2f4252532918f93fea417b3e0eea0bd8`, khớp lease.

## Đối chiếu lượt 46–48 và đặc tả r50

| Mục | Trạng thái | Bằng chứng |
| --- | --- | --- |
| `dong-bo-tran-review` [P3], lượt 48 trên `b21a652` | **ĐÃ VÁ THẬT** | §2.49 ghi mốc r47 từ bản đầu 46/46 đến trần 47 ở `db917ee`. §2.50 ghi lời gọi 47/47 của r47 và trần r48 là 48. §2.51 ghi lời gọi 48/48 của r48 và trần r49 là 49. §2.52 ghi lời gọi 49/49 của r49 và trần r50 là 50. §5 mở bằng trần hiện hành 50, khớp lease r50 dòng 300–303. |
| `dong-bo-tran-review` [P3], lượt 46 trên `db917ee` | **ĐÃ VÁ THẬT ở r48. Tái mở ở r49. Đóng ở r50.** | Spec r48 §2.49 ghi r47 theo lịch sử. §2.50 và §5 ghi trần 48, đã dùng 47 trước r48, khớp lease r48 dòng 288–291. SHA-256 spec r48 khớp lease `33b8699dcfbd6125ee62c3003915a9d7a3612fd88cd54cebc96473073a58cc4e`. Spec r49 §5 vẫn mở bằng trần 48, còn lease r49 ghi 49. |
| `huong-dan-docx` [P3], lượt 46 trên `db917ee` | **VÁ MỘT PHẦN ở r48. ĐÃ VÁ THẬT từ r49.** | Chú thích `llm_route.py:575–582` và hướng dẫn `docs/GOI_AGENT_DA_NEN.md:418–422` ghi đúng cả hai nhánh, với đệm ngang và `isalnum()` sau từ đầu. `llm_route.py:645–671` lấy từ bằng `isalpha()`, nhận chữ ngoài ASCII trong bảng ký tự nguồn `750–763` (gồm chữ Việt dựng sẵn và chữ Latin-1 được phép), còn nhánh ASCII đòi ≥ 2 chữ và loại từ lặp một chữ. Dấu `‘` qua bước đầu dòng và bị chặn cùng `’` ở bước kiểm ngoặc/trích dẫn. r48 bỏ câu khái quát về không bỏ nội dung, r49 bổ sung các nhánh bỏ qua có chủ đích. |
| `huong-dan-docx` [P3], lượt 47 trên `558e6c0` | **ĐÃ VÁ THẬT** | Đối chiếu từng nhánh bên dưới. r50 giữ nguyên mã và hướng dẫn so với `b21a652`. |
| Lease r50 và write set | **KHỚP** | Spec blob `8dcba800e45d26e0d4f16e83951fe159554c35c5`. Write set 261 đường dẫn, SHA-256 LF sau sắp xếp `3b2b9201018ab65cf0c7f66d1530305f03101cee93068ff7d915a386f54ab6a9`, bao phủ **32/32** tệp packet. Đối chiếu `comm -23 packet.paths lease.paths` cho tập rỗng. Lease r50 trỏ r49 qua `thay_the_cho`, r49 trỏ r50 qua `da_bi_thay_the`. Các cặp r45↔r46, r47↔r48 và r48↔r49 giữ hai chiều. r47 khai `thay_the_cho: []` vì lease r46 đã hết hạn, theo §2.49 và hồ sơ r47. |
| Phạm vi merge `23e24c2` | **KHỚP** | Diff `32cf3ad..HEAD` có 161 đường dẫn. Giao với `23e24c2^2..HEAD` (307 đường dẫn, gồm lịch sử PR) cho 32 đường dẫn packet. 129 đường dẫn còn lại đúng tập `23e24c2^1..23e24c2` qua `cmp` rc 0, và giữ nguyên byte từ parent 2 sang HEAD qua `git diff --exit-code` rc 0. Diff parent 1→merge rỗng trên các tệp packet đã có, gồm runtime, test, hướng dẫn, golden và manifest. |
| Hành vi runtime từ `db917ee` | **KHỚP** | `git diff db917ee HEAD` chỉ đổi một tệp Python. Diff trong `llm_route.py` chỉ đổi chú thích đầu dòng, chú thích `_KHOI_BO_QUA` và `__doc__` của `_doan_trong`. Các biểu thức và thân hàm giữ nguyên. r50 chỉ đổi spec, lease, hồ sơ, CHANGELOG và manifest. |
| `can-tai-nguyen-doc-nguon` [P2], lượt 45 trên `32cf3ad` | **MIỄN TRỪ CHỦ KHO** | Issue #1525 comment 7210498899 theo prompt và lease, chuyển sang #1571. Diff sau `32cf3ad` giữ nguyên `_chay_gioi_han`, `_thu_hoi`, `_cho_ket_qua`, đường gọi `tl extract` và test runner. |
| Liên kết và neo hồ sơ lượt 44–48 | **KHỚP** | Hồ sơ lượt 44–47 giữ nguyên byte từ `b21a652`, gồm 43/43 đích đã đọc lại ở lượt 46 cho lượt 44. Lượt 45–48 không có liên kết Markdown ngoài khối mã. Bốn SHA-256 của `PROMPT.md` khớp `prompt_sha256` tương ứng. Hồ sơ lượt 48 neo `b21a652e2cb52b1db2190f099cf3cb8637709029`, tree `48fcfd2c0069db93c97d2742d0a84902c8870096`, verdict REQUEST_CHANGES, đúng với ghi chú và Git. |

### Đếm lời gọi

r1–r33 dùng 33, r34 dùng 2, r35–r45 dùng 11 (gồm lời gọi bị ngắt của r35), r46 dùng 0, r47–r49 dùng 3. Tổng trước r50 là **33 + 2 + 11 + 0 + 3 = 49**, khớp `review_calls_used_truoc`. Lời gọi hiện tại là **50/50**. Các mốc cũ thuộc các revision ghi trong §2.49–§2.52 và phần lịch sử của §5. Cụm “quyết định chủ kho 3” tại §5 dẫn quyết định số 3 ở §2.41, khi r39 nâng trần lên 45 với 39 lời gọi đã dùng.

### Đối chiếu từng nhánh duyệt DOCX

| Nhánh | Đối chiếu docstring với mã |
| --- | --- |
| Cha, thứ tự và namespace | `_doan_trong` duyệt trực tiếp `for el in cha`. Điểm vào ở body và hai điểm đệ quy là `w:sdtContent` và các con `w:customXml`. Dòng 1183–1185 kiểm namespace Word trước khi phân nhánh tên. Các tên cục bộ trùng nhau ngoài namespace phát `la`. |
| `w:p`, `w:tbl` | Dòng 1186–1190 phát lần lượt `p` và `bang`. Chỉ `p` được đưa vào `_phan_tich_doan` ở dòng 1541–1546. Nhánh `tbl` không đệ quy vào ô, phù hợp chú thích bộ đếm dòng 1536–1537. |
| `w:sdt` | `_kiem_don_tri` kiểm số lần xuất hiện của từng `w:sdtPr`, `w:sdtEndPr`, `w:sdtContent` trước khi duyệt (`_DON_TRI_DOCUMENT` dòng 817–820 và lời gọi dòng 1514). Dòng 1194 tìm `w:sdtContent`. `_sdt_hop_le` dòng 1205–1207 chỉ cho phép ba QName trong docstring. Dòng 1195–1198 phát `la` khi thiếu nội dung hoặc có con sai hình dạng, và chỉ đệ quy vào `w:sdtContent` khi hợp lệ. Đường `w:sdt` nội dòng dùng cùng vị từ tại dòng 1366–1371. |
| `w:customXml` và metadata | Dòng 1199–1200 áp dụng cùng bộ duyệt cho con `w:customXml`. Dòng 1201–1202 chỉ phát `la` khi tên nằm ngoài `_KHOI_BO_QUA`. Danh sách tên trong docstring khớp tập dòng 801–803. Các mục metadata không phát sự kiện và không được duyệt ruột ở tầng khối. |
| Chặn ở bên gọi | Dòng 1541–1545 giữ sự kiện `bang`/`la`. Dòng 1573–1574 từ chối cả tệp nếu gặp sự kiện ấy. §2.9 đã thay các quy tắc lịch sử về đếm đoạn trong bảng. §2.16 N3, §2.25 Y2, §2.51 và hướng dẫn hiện hành khớp phạm vi kiểm QName, đơn trị và khối lạ. |

## Findings THEO LỚP

### `dinh-dang-ho-so-review` [P3] — hồ sơ mới làm đỏ `git diff --check`

- **Bất biến.** Các tệp packet được thêm vào exact head phải qua `git diff --check` trước push theo protocol §12(a), kể cả Markdown lưu bằng chứng.
- **Miền và bằng chứng.** Ba biểu hiện chung một lớp tại `ops/acceptance/llm-khoan-docx/r1/review-48-codex/VERDICT.md:3–5`. Các dòng `reviewed_sha`, `reviewed_tree` và `base_sha` đều kết thúc bằng hai dấu cách để ngắt dòng Markdown. `.editorconfig` giữ cú pháp này khi lưu, và thuộc tính Git `whitespace` của tệp là `unspecified`. `git diff --check b21a652 HEAD` và `git diff --check 23e24c2^2 HEAD` đều trả rc 2, cùng ba chẩn đoán `trailing whitespace`. `git diff --check 23e24c2^2 b21a652` trả rc 0. Đây là toàn bộ chẩn đoán của cổng trong phần packet được giao.
- **Hint patch.** Áp dụng một cách trình bày thống nhất cho khối ba trường SHA của bản Markdown lưu kho, chẳng hạn xuống dòng bằng dòng trống, giữ nguyên giá trị trường và nội dung verdict. Nếu bản gốc có biên nhận neo byte, giữ bản gốc nguyên byte và ghi rõ phép chuyển đổi của bản trình bày.
- **Hint test.** Chạy lại `git diff --check 23e24c2^2 <head>` trên candidate đã đóng băng, đòi rc 0. Đối chiếu lại ba SHA và kết luận với hồ sơ review lượt 48. Một lớp mới, ba biểu hiện. Hai lớp P3 mang sang lượt này đã đóng.

## Kết quả test

Linux x86_64, Python 3.13.18, Git 2.43.0, Codex CLI 0.172.0, Ruff 0.15.15, `core.abbrev=7`, sandbox `workspace-write` và mạng hạn chế. Đo trên exact HEAD nêu đầu verdict. Bản base đối chứng là checkout riêng `64b7f2c14776d5d0e1d34a6be4725490956f5bec`, tree `0cc14e79cecd2ce44bc4dc6cff92cadb31fd7ee4`, cùng cấu hình Git và môi trường. Cả hai checkout đều shallow.

| Lệnh | Trạng thái và rc | Bằng chứng dương hoặc chẩn đoán |
| --- | --- | --- |
| `python scripts/tl.py --deterministic workflow-audit --strict --json` | `passed`, rc 0 | `ok=true`, **201/201** lệnh đã kiểm, 26 card, 11 nhóm, 60 task, 194 lệnh khả dụng, 0 lỗi và 0 cảnh báo. |
| `python scripts/tl.py --deterministic golden-test --json` | `passed`, rc 0 | `ok=true`, **20/20** ca đạt và **20/20** projection ổn định. Raw **19/20**, `hygiene_sweep_fixture` có `projection_stable=true` và `diff={}`. |
| `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | `passed`, rc 0 | `ok=true`, **187/187** tệp, 0 lỗi, 0 tệp thừa, package hash khớp `d097e260d9220ca7bf29d35cb7db7af7d7ab6afb4ae240dc31b0ecb29252823b`. |
| `python ops/lease_publish.py check --root . ops/leases/llm-khoan-docx-r50-g1-claude.yaml` | `passed` cục bộ, rc 0 | “ĐĂNG ĐƯỢC”, Issue #1525, neo `64b7f2c14776`, hạn `2026-12-03T15:45:00Z`. Hai phép GitHub được công cụ báo bỏ qua. |
| `python scripts/tl.py --deterministic determinism-audit --strict --json` | `passed`, rc 0 | `ok=true`, **15/15** kiểm tra. |
| `python scripts/tl.py doc-claims-check --strict --json` | `failed`, rc 2 trên head và base | Cùng 1 lỗi cứng L2 `SHA_NOT_A_COMMIT` cho `9941d8af52aeede1c78ea4e232fbe9a8d5272033`, 410 advisory mỗi bên. HEAD quét 133 tệp, base 131. `git cat-file -t` rc 128 trên cả hai checkout. |
| `loi_ruff_ci()` theo lệnh `python -B -c` của adapter | `passed`, rc 0 | `RUFF_CONTRACT 3 []`. |
| `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | `failed` bare lint, rc 1 trên head và base | Cùng 12 F821 và 0 F401. `cmp` báo rc 0 sau khi bỏ đường dẫn tuyệt đối. Tiêu chí Ruff F delta 0 đạt. |
| `python -m ruff check --no-cache --select F scripts/tl_core/llm_route.py scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | 0 chẩn đoán trên hai tệp. |
| `git diff --check 23e24c2^2 HEAD` | `failed`, rc 2 | 3 lỗi dấu cách cuối dòng trong cùng một tệp mới, xem finding. Phép đối chứng trên `b21a652` rc 0. |
| `python scripts/tl_core/llm_route_test.py` | `passed`, rc 0 | **64/64** ca đạt và **295/295** đột biến bị giết. |
| `python scripts/tl.py --selftest` | `failed`, head và base đều rc 1 | Head **1774/1790**, base **1773/1789**, transport **12/12** ở cả hai. Head thêm đúng một ca đạt `r1525_llm_khai_niem_tep_docx_cau_truc`. |

`cmp` hai tập ID selftest đỏ trả rc 0. Cùng **16** ID có SHA-256 `6c344d8f8a71b854460d8d4badd425904bdd116177ea8b3e14bd2387a2a14505`. Sai khác số ca đỏ bằng 0. Có 8 ca `r973_bootstrap_*`, 5 ca `wp433_*` và `wp727_tl_gws_refresh` thuộc nhóm môi trường `/tmp/.git` rỗng. Hai ca còn lại là `r226_nguong_l2_troi_theo_abbrev_va_ci_ghim` và `r268_l2_trichotomy_theo_trang_thai_object`. Selftest N/N và doc-claims strict vẫn đỏ trong môi trường này.

## Không đo được

- `skipped` trong `lease_publish.py check` cho đối chiếu Issue/PR và dò comment. `not_run` cho GitHub, CI, trạng thái remote và Windows native. Lớp vận hành runner giữ miễn trừ của chủ kho.
- `not_run` cho model thật, `claude -p`, Claude/Anthropic API và LIVE. `not_run` cho thử nghiệm mới về biên Latin-1, mẫu DOCX mới hoặc vòng đời runner. Đối chiếu nhánh dùng mã và bộ kiểm sẵn có.
- Model và effort phục vụ `KHONG_DO_DUOC` từ metadata launcher đang chạy. Mã thoát tiến trình review và SHA-256 stdout cuối chờ launcher ghi khi tiến trình kết thúc.

## Nhật ký và đối chiếu cuối lượt

- Prompt snapshot SHA-256 `e14b1427991654356735b554359163913fca55d687e1a84d1c6e758800e1e16d`, khớp run metadata và exact head.
- Log và mã thoát riêng từng lệnh nằm tại `/tmp/wp1525-r50-review.jUvww2p1/`. SHA-256 của log selftest head là `fd07160a1a228144df5fa7a03a5b2a368b960bcde39c282a839f49b203f8eebd`, base là `fa4a58e285bb4e87f17ecf1a7d584e6fa839c6e26fcb2490776aaa2c8fb2854e`.
- HEAD/tree đầu và cuối khớp. Diff tracked và index rỗng, rc 0. Đã chuyển hai thư mục ignored do test sinh ra ngoài checkout. Snapshot cuối chỉ thấy `.review/VERDICT.md` mới và `.codex/` ignored đã có lúc bàn giao. Đối chiếu này đo trạng thái ở hai thời điểm.

P0_mo: 0
P1_mo: 0
P2_mo: 0
P3_mo: 1
VERDICT: REQUEST_CHANGES
