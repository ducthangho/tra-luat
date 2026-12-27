VERDICT: REQUEST_CHANGES
Reviewed commit: f8f0ad6eea97a2decdfdd1ad662962f447c48846

# Review offline Packet #1604 · r3/g1 · lượt 3/10

- Kho `ducthangho/tra-luat`, checkout detached riêng, tree `49e9065a869922038acbe284888799a2f3706bca`. Base nghiệm thu và base lease là `24d624aa0e043119f8998031c6e70a76e8274b28`. Base và SHA lượt 2 đều là tổ tiên của head. Cả 18 path trong diff thuộc write set 96 path với SHA-256 `9e0068b66818bf25936d60266b9be1c5b271025276a98e148a19663986ee193f`. Review Class `sensitive`.
- Đặc tả `ops/specs/llm-tu-noi-bao-gom-r3.md` tại reviewed SHA có blob `e8c3f5d9efbda23d92cd2ac15dbe28fdd3116bf0`. Bản local khớp từng byte. SHA-256 `9a608e27757ba76153d08aa66f8318d636a680350411057d95440f70cf350a01` khớp lease r3/g1. Băm prompt `f2bdc8ee918e9566c686457ff5b369b08f1c21f7af21534bea05fe6ff7ce2689` khớp checkpoint.
- Run `686ebeed6a374b0ead163316e24f78b5`. Reviewer theo launcher là `openai_codex / codex_cli / machine`, họ `openai`, Codex CLI 0.172.0. Model và effort phục vụ `KHONG_DO_DUOC` từ hồ sơ đang chạy. Executor theo lease là `claude / claude_code / machine/local`, họ `claude`. Sandbox `workspace-write`, Linux x86-64, Python 3.13.18, Unicode 15.1.0, Git 2.43.0 và `core.abbrev=7`.
- Đo offline với dữ liệu tổng hợp và stub ở biên gọi model. Ca số hiệu đi qua `lay_dieu_qua_extract`, `cmd_extract`, bộ lọc markup DOCX và bộ chọn Điều thật. Resolver, cache và transport tải DOCX dùng fixture. Mạng và model thật có 0 lời gọi. Các cổng bổ sung chạy trên bản sao bên ngoài checkout với kết nối và gửi mạng bị chặn.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đọc verdict lượt 1 tại `dd40fa04aff7cb59e045c289c06d15746eee4a9a`, verdict lượt 2 tại `05c6f00de860b8d0a7850aa57c0042f3bc6f4620` và diff của lần vá. Bảng dưới dùng phản chứng của lượt 2 chạy lại trên head. Số lần gọi là số lần stub nhận prompt.

| Lượt 2 | Kết quả | Bằng chứng trên head |
|---|---|---|
| F1 · `ranh-gioi-tu-noi` | **VÁ SINH LỖI MỚI** | Cả sáu cặp đầu vào và phản hồi cũ đã chạy trên TXT và DOCX. `Hồ sơ vận chuyển hàng không gồm giấy phép và vận đơn.` đạt rc 0, 1 lần gọi, `[]`. Năm ca còn lại, kể cả `Cụm từ chưa bao gồm là cách diễn đạt trong văn bản.`, đều rc 2 và 0 lần gọi theo chốt mơ hồ mới. Hai ca bổ sung `không, gồm` và `chưa: gồm` cũng chặn. Phản chứng F1 bên dưới đi vòng qua chốt bằng dấu câu. |
| F2 · `so-dieu-truoc-nfc` | **CHƯA VÁ** | Fixture lượt 2 cho NFC/NFC rc 0 và `[]`, NFD/NFC rc 2 do extract không tìm thấy Điều, NFC/NFD rc 2 do lát cắt lẫn Điều kế. Hai ca NFD gọi stub 0 lần. F2 bên dưới đo được ca rc 0 gắn nhầm phần phụ lục, nên giới hạn ghi ở §3 chưa có tính fail-closed. |
| F3 · `ranh-gioi-khoan-tho` | **VÁ HỜ** | Cả ba dạng `: Là`, `: là`, `,là` trước `a.` và hai ca `gồm`, `: gồm` cho `_mo_dau_nhieu_ve=True`, `tach_khoan=None`, rc 2, 0 lần gọi. Đối chứng `Thu chế độ: Là thu của quỹ.` vẫn rc 0. Dạng `là:` còn lọt. |
| F4 · `tien-kiem-tu-noi-thieu-ve` | **VÁ HỜ** | Bốn thân gốc `Hồ sơ gồm :`, `Hồ sơ gồm: :`, `, : gồm hồ sơ.`, `Hồ sơ gồm: .` đều cho danh sách khoản thiếu `[1]` khi đo trực tiếp, CLI rc 2 và 0 lần gọi với DOCX. TXT cũng chặn trước stub. Đối chứng điểm con có nội dung đạt. F4 bên dưới đo được vế chỉ có nhãn sinh tự động và dấu câu. |
| F5 · `dot-bien-khong-do-dung-chot` | **VÁ HỜ** | Chạy độc lập 46 đột biến `wp1604_*`, mỗi đột biến đều phát `TinHieuChotCa` ở đúng ca đích. Các mục `DOT_BIEN` có 341 ID phân biệt, hết trùng ID cũ. Hai phản chứng bỏ dấu của danh sách phủ định không còn neo trong mã r3. Đột biến chỉ ghi đè phép so với ranh giới sai đã chết ở assertion so đúng bộ ba. Hai đột biến tương ứng ở chốt mơ hồ mới vẫn sống. Selftest CLI bắt riêng từng nhánh và thứ tự NFC bằng kết quả boolean. Chi tiết ở F5. |
| F6 · `can-tai-nguyen-doc-nguon` | **ĐÃ VÁ THẬT** | Chạy lại `"Hồ sơ gồm " + "tài liệu gồm " * n + "bản chính."` với n bằng 1.000, 2.000, 4.000, 8.000, 16.000. Head trả `None` trong khoảng 0,001–0,010 giây CPU. CLI TXT với n=4.000 chặn rc 2 và 0 lần gọi. Đo thêm ba dãy 1.000/4.000/16.000 ứng viên trong ngoặc, sau dấu kết câu và dãy không có ứng viên thứ hai. Trung vị ở đầu vào khoảng 208.000 ký tự là 0,043 / 0,009 / 0,047 giây CPU. |

Đóng 1/6 lớp trong lần chuyển tiếp r2 → r3. Tỷ lệ của chuyển tiếp r1 → r2 trong verdict trước là 1/5. Hai chuyển tiếp liên tiếp dưới 50% kích hoạt Review Rescue Checkpoint theo protocol §12. Ba lớp `ranh-gioi-tu-noi`, `so-dieu-truoc-nfc` và `dot-bien-khong-do-dung-chot` còn xuất hiện ở lượt thứ ba. Giữ nguyên lịch sử lớp khi xem lại phương án.

## F1 · P1 · `ranh-gioi-tu-noi`

`scripts/tl_core/llm_route.py:556`, `:1911`, `:1920`, `:1924`. Bộ quét nhận nhầm `gồm` hoặc `bao gồm` trong thuật ngữ khi dấu chấm viết tắt hoặc dấu chấm phẩy nội bộ làm kết thúc phép dò. Cùng lớp còn một đường khác. `finditer` tiêu thụ dấu hai chấm sau ứng viên đầu rồi không thể thấy ứng viên `Là` bắt đầu tại chính dấu ấy. Cả ba đường dùng cùng ranh giới cho tiền kiểm và phép so, do đó phản hồi cắt cụt vẫn được xác nhận.

| Thân khoản tổng hợp | Phản hồi stub `(thuat_ngu, tu_noi, dinh_nghia)` | Quan sát |
|---|---|---|
| `Hồ sơ không bao gồm bản sao do Công ty A. xác nhận là hồ sơ gốc.` | `("Hồ sơ không", "bao gồm", "bản sao do Công ty A. xác nhận là hồ sơ gốc.")` | DOCX rc 0, 1 lần gọi, `[]`. TXT rc 2 do chốt nhãn thô. Bộ dò r2 chọn `là` sau `xác nhận`. |
| `Phương án không bao gồm chi phí thẩm định; chỉ tính chi phí vận chuyển là phương án dự toán.` | `("Phương án không", "bao gồm", "chi phí thẩm định; chỉ tính chi phí vận chuyển là phương án dự toán.")` | TXT và DOCX rc 0, 1 lần gọi, `[]`. Bộ dò r2 chọn `là` sau `vận chuyển`. |
| `Hồ sơ không gồm: Là tài liệu.` | `("Hồ sơ không", "gồm", "Là tài liệu.")` | TXT và DOCX rc 0, 1 lần gọi, `[]`. Bộ dò r2 trả `None`. Đối chứng `Hồ sơ gồm tài liệu: Là bản chính.` chặn trên cả hai nguồn khi hai match dùng hai vị trí riêng. |

Thay dấu chấm phẩy ASCII ở ca thứ hai bằng `chr(0x037E)`. Đã đo fixture này trên TXT, DOCX trực tiếp và đường số hiệu. Nguồn thật của lần đo số hiệu giữ U+037E sau bước export DOCX, còn prompt và phép so cùng nhận `;` sau NFC. Cả ba lần CLI rc 0, 1 lần gọi, `[]` với phản hồi trong bảng. NFC đã đưa một ký tự ngoài danh sách thành dấu kết thúc phép dò ứng viên.

Đề xuất tách phép liệt kê ứng viên khỏi quyết định tiêu thụ dấu câu. Nhận diện ứng viên tại dấu phân cách dùng chung và giữ chốt mơ hồ khi dấu chấm hoặc chấm phẩy chưa chứng minh được ranh giới câu. Xét glyph gốc khi NFC tạo ký tự tham gia ngữ pháp. Khóa ba biến thể trong bảng cùng đối chứng hai câu riêng, dấu trong ngoặc và dạng `bao gồm:` có điểm con. Nếu cần thu hẹp dạng phân cách được nhận, ghi quyết định đó tại checkpoint.

## F2 · P1 · `so-dieu-truoc-nfc`

`scripts/tl_core/ops_misc.py:3098`, `:3107`, `scripts/tl_core/extract_cache.py:457`, `scripts/tl.py:458`. Vì bộ chọn tìm chuỗi NFC trước khi lệnh khái niệm chuẩn hoá, nó có thể bỏ qua tiêu đề Điều đích dạng NFD và chọn tiêu đề cùng số dạng NFC ở phụ lục. Sau khi cắt, metadata, prompt và phép so cùng neo vào phần phụ lục, cho kết quả đạt với số hiệu và số Điều đích.

Fixture export DOCX gồm bảy đoạn theo thứ tự dưới đây. Thêm một run gạch bỏ vào khoản đầu để đo được lọc markup của `--markup-strict`.

```python
from unicodedata import normalize

h3 = "Điều 3. Giải thích từ ngữ"
lines = [normalize("NFD", h3), "1. Hồ sơ gồm tài liệu gốc.",
         "Điều 4. Thi hành", "1. Văn bản là dữ liệu.",
         "PHỤ LỤC", h3, "1. Hồ sơ gồm bản sao."]
reply = item("Hồ sơ", "gồm", "bản sao.")
```

Với `<số hiệu> --dieu 3`, handler `extract` trả rc 0 và chỉ xuất đoạn có `bản sao.`. CLI gọi stub một lần, trả rc 0, `dieu="3"`, `lech_nguyen_van=[]`. Đổi riêng `lines[0]` thành `h3`, giữ đúng phản hồi ấy, cho rc 5 và `[1]`. Prompt khi đó chứa `tài liệu gốc.`. Có thể tái hiện riêng bộ chọn bằng `tl.extract_dieu("\n".join(lines), 3)`. Phép đo tích hợp dùng đúng khối `extract_fixture` trong `probe.py`.

Đề xuất kiểm tra ranh giới và danh tính Điều trước khi cắt trên cùng snapshot đã dùng để xác minh markup. Dùng bản chiếu NFC cho khâu chọn, giữ bản gốc để truy vết và dừng trước model khi không phân biệt được các ứng viên cùng số. Điều phối bổ sung quyền cho bộ chọn dùng chung hoặc thiết kế chốt ngay trên đường đọc số hiệu đã được cấp. Đóng lớp bằng đủ ca NFD đầu, NFD ở ranh giới cuối và Điều cùng số trong phụ lục.

## F3 · P1 · `ranh-gioi-khoan-tho`

`scripts/tl_core/llm_route.py:556`, `:630`, `:695`. Điều kiện coi match `là` là dạng cũ chỉ nhìn ký tự đầu của match. Dạng mới có hậu tố `:` vẫn cắt ngắn phép kiểm nhãn, nên nhãn điểm sau từ nối lọt qua danh sách đầu dòng.

Chạy `cli(raw("Nhóm hồ sơ là: a. Hồ sơ là tài liệu."), item("Nhóm hồ sơ", "là", "a. Hồ sơ là tài liệu."))`. Base cho `_mo_dau_nhieu_ve=True` và `tach_khoan=None`. Head cho `False`, `dau_dong_cho_phep == ("so", 1, 3)`, rc 0, 1 lần gọi, `[]`. Cùng kết quả với nhãn `a -`, `a –`, `a —` khi chép đúng nhãn vào định nghĩa stub. Hai commit r2 và r3 đều còn đường hậu tố này. `Nhóm hồ sơ là: tài liệu.` vẫn đạt như một đối chứng dương.

Đề xuất chỉ khép phần đầu khi cả hai biên của match thuộc dạng cũ. Dùng chung phép phân loại dấu quanh từ nối để giữ chốt thô trên tất cả các dạng được nới. Thêm ca hậu tố và các biến thể nhãn đã đo, cùng đối chứng hậu tố có định nghĩa bình thường.

## F4 · P2 · `tien-kiem-tu-noi-thieu-ve`

`scripts/tl_core/llm_route.py:1697`, `:1963`, `:1964`. `_hai_ve` tính cả chữ số hoặc chữ cái của nhãn điểm do Word sinh vào nội dung vế phải. Do đó dấu câu có thể là toàn bộ chữ nguồn của định nghĩa mà tiền kiểm vẫn gọi model.

Dùng `cli(doc("Hồ sơ bao gồm:", child="."), item("Hồ sơ", "bao gồm", "a) ."), dieu="3")`. `doc_dieu_cau_truc` dựng `[(1, "Hồ sơ bao gồm:\na) .", "Hồ sơ bao gồm:")]`. `chot_truoc_model` trả `None`. CLI rc 0, 1 lần gọi, `[]`. Thay dấu chấm bằng `:` hoặc `?` cho cùng kết quả. Đối chứng `child="tài liệu."` đạt như yêu cầu.

Đề xuất kiểm tra chữ nội dung của điểm từ cấu trúc DOCX, trước khi tính nhãn vào chuỗi so nguyên văn. Chia sẻ quyết định đủ hai vế giữa tiền kiểm và phép so. Giữ nhãn trong định nghĩa đầu ra và thêm đối chứng điểm có chữ, điểm có số thực và nhiều điểm chỉ chứa dấu câu.

## F5 · P3 · `dot-bien-khong-do-dung-chot`

`scripts/tl_core/llm_route_test.py:2527`, `:2624`, `scripts/tl_core/ops_misc.py:3073`, `:3135`, `scripts/tl_selftest.py:32287`. Các đột biến vi phạm từng vế của nhận diện ứng viên mơ hồ qua dấu câu vẫn sống. Bộ chuyên biệt đo được phần helper trước model, còn kiểm thứ tự NFC trước khi đọc metadata và việc CLI thực thi quyết định chặn dựa vào selftest boolean. `wp1604_chot_hai_cham_truoc_tu_noi` và `bo_chan_hai_cham` còn áp cùng một biến đổi xóa nhánh chặn dấu hai chấm thay vì đo hai thuộc tính khác nhau bằng hai mục.

Thay riêng `if i in vi_tri_la:` ngay trước nhánh `return None` trong khối `if dau_tien is not None` bằng một trong hai điều kiện dưới đây. Chạy `chay_ca(mutant, [ca_wp1604_luot1])`, cả hai cho `(1, [])`. Phép so trực tiếp dùng `raw(body)`, thuật ngữ `Hồ sơ`, từ nối `gồm` và định nghĩa là phần nguyên văn sau `gồm `.

| Điều kiện đột biến | `body` | `lech` head / mutant |
|---|---|---|
| `i in vi_tri_la and vi_tri_la[i].group("tu") != "Là"` | `Hồ sơ gồm tài liệu: Là bản chính.` | `[1]` / `[]` |
| `i in vi_tri_la and not vi_tri_la[i].group(0).startswith(",")` | `Hồ sơ gồm tài liệu,là bản chính.` | `[1]` / `[]` |

Chạy lại đúng hàm selftest CLI bằng AST của head trong namespace cô lập. Bản gốc trả `True`. Bỏ lần lượt việc trả rc 2 theo chốt ranh giới, theo chốt thiếu từ nối và dời NFC sau đọc số Điều đều trả `False`. Các bản này có bằng chứng hành vi ở selftest, chưa có `TinHieuChotCa` theo mức đo riêng §4. Đảo thứ tự thực sự giữa chốt dấu hai chấm và nhận ứng viên đầu thì ca `ca_wp1604_lop_quet` đã phát tín hiệu ở assertion `X: la / X: La`.

Đề xuất gắn đầu vào sống ở bảng vào ca đích và so với bộ ba tách sai đầy đủ. Đưa thứ tự NFC/metadata và việc CLI trả rc trước stub vào runner có tín hiệu riêng cho từng chốt. Dùng một đột biến đảo thứ tự ở dấu hai chấm và một đột biến bỏ chốt dấu hai chấm thường để đo độc lập.

## Tái hiện và bằng chứng cổng

Các hàm `raw`, `doc`, `item`, `cli` ở mục “Hàm tái hiện” của verdict lượt 2 dùng được cho F1, F3 và F4. Riêng F2 có thể kiểm ngắn bằng cách truyền `extract=lambda *_a, **_k: (tl.extract_dieu("\n".join(lines), 3), "")` và `dieu="3", sohieu="01/2026/QH15"` vào cùng helper. Phép đo tích hợp đã chạy dùng fixture DOCX và handler thật như mô tả ở trên.

Các script và log thực thi nằm tại `/tmp/wp1604-review.ZDbE1TSz/`, bên ngoài repo. Chạy từ checkout bằng `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/wp1604-review.ZDbE1TSz:scripts:scripts/tl_core TMPDIR=/tmp/wp1604-review.ZDbE1TSz python -B /tmp/wp1604-review.ZDbE1TSz/offline.py python -B /tmp/wp1604-review.ZDbE1TSz/probe.py`. Lặp lệnh với `extra.py` và `mutants.py`. Cả ba script trả rc 0, xác nhận harness chạy xong. Rc hành vi của từng ca được ghi riêng. Log `probe.log`, `extra.log`, `mutants.log` có SHA-256 lần lượt `dbc5bd38292a084099bc8243fc781ede50c2aac07c15d5e970662254059378d8`, `1bc2e17fafe3287f7e5ac561acbb7b76304556056beb8a31449f282c7a2ff845`, `d35bed814fd98edef925e869dd0dc6305d9e3fcb7ad96b70e096bb2c1620a2c4`.

| Trạng thái | Lệnh | Rc và bằng chứng |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, 67/67 ca và 341/341 đột biến. SHA-256 log `9799e826f786e73ec24e6e921b73b5d240c1250bf8eb1e10bba3758df5cc30e5`. |
| `passed` | `git diff --check 24d624aa0e043119f8998031c6e70a76e8274b28 HEAD` | 0, không có dấu cách lỗi. SHA-256 của `git diff --binary` từ base và từ lượt 2 lần lượt `3ced0b01c3a71aab038e5f26380b4b23672a16022b57af6ad7664bf38e310460` và `dbfeba36a291c53590d027baee9ee68db2282b78186aad150aa501ea997b02b3`. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 60 tác vụ. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20 ca. Có sai khác `snapshot_age_s` thuộc trường biến động đã khai. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python -B` gọi `loi_ruff_ci()` từ `.claude/dev/ci_dang_ky_test.py` | 0, `RUFF_CONTRACT 3 []`. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, `layers_skipped={}`. |
| `failed` bare lint, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` trên head và base | Ruff 0.15.15. Rc 1 trên mỗi cây và cùng 12 lỗi sau khi bỏ tiền tố đường dẫn. Delta 0. |
| `failed` | `python scripts/tl.py --selftest` | Head rc 1, 1777/1791, ca `r1604_llm_khai_niem_tu_noi_va_chot_truoc_model` đạt. Base rc 1, 1776/1790. Cùng 14 dòng FAIL, gồm 8 ca `r973_bootstrap_*`, 5 ca `wp433_*` và `wp727_tl_gws_refresh`. `diff -u fail-base.txt fail-head.txt` rc 0. |
| `skipped` | Các cổng địa phương đã liệt kê | Không có kết quả được đánh dấu bỏ qua. |
| `not_run` | GitHub CI, Windows native, nguồn LIVE và model thật | Phạm vi offline trên Linux. |
| `not_measured` | Receipt terminal của phiên reviewer | Launcher đang chạy tại thời điểm reviewer ghi tệp. |

SHA-256 log selftest head `77d0d5aa992f32400aa73dd996a33b7bfec43348ee9313b0ef2ef4496639204a` và base `eb2b44a2137fbe347465f925abbc31bf4ab3d2e7b5b836298f2a48b8b2f408b6`.

Readback HEAD/tree khớp hai mốc. Diff tracked và index rỗng. `.codex/` là thư mục ignored rỗng có từ đầu. Phạm vi kiểm tra trạng thái checkout là hai mốc đầu và cuối. Tệp mới quan sát được là `.review/VERDICT.md`.

## Tổng kết finding

| Mức | Số finding | Lớp mở |
|---|---:|---|
| P0 | 0 | |
| P1 | 3 | `ranh-gioi-tu-noi`, `so-dieu-truoc-nfc`, `ranh-gioi-khoan-tho` |
| P2 | 1 | `tien-kiem-tu-noi-thieu-ve` |
| P3 | 1 | `dot-bien-khong-do-dung-chot` |
| **Tổng** | **5** | **5 lớp** |

## Các trọng tâm đã kiểm và chưa thấy lỗi trong đối chứng

- `_thuat_ngu_nhan` tháo đúng một cặp ngoặc kép thẳng hoặc cong ôm trọn thuật ngữ. Ca hai cụm, ruột còn ngoặc kép, pha kiểu, thiếu ngoặc đóng, ruột trắng và chữ ngoài cặp không mở thêm dạng nhận. Ngoặc tròn trong ruột được giữ.
- Ứng viên nằm trong ngoặc tròn hoặc ngoặc kép không tranh với từ nối cấp khoản. Ca đầu bằng `là` vẫn nhận dù vế phải có `bao gồm`. Dấu `:` đứng riêng trước từ nối chặn như cũ, và `Là` thiếu dấu `:` cũng chặn. Dò trực tiếp trên dòng mới vẫn thấy ứng viên thứ hai khi chưa qua dấu kết câu, hoặc dừng ở dòng điểm. Ca DOCX có từ nối chỉ ở điểm chặn rc 2 và 0 lần gọi.
- TXT và DOCX có đầu đề NFD nhận đúng Điều 3. Yêu cầu Điều 4 đều chặn rc 2 trước stub. NFD ở thân được chuẩn hoá trên cả ba nguồn. Spy tại bộ so xác nhận chuỗi đưa vào prompt bằng chuỗi so sánh cho mọi lần gọi trong harness.
- Quét Unicode 15.1.0 tìm được năm ánh xạ đơn từ ngoài bảng vào bảng qua NFC. U+037E thành `;` có phản chứng F1, còn U+0387 thành `·`, U+1FEF thành U+0060, U+212A thành `K` và U+212B thành `Å`. Không có ánh xạ đơn thành ngoặc, dấu hai chấm, dấu phẩy, chữ số hoặc dấu kết khoản thô. Các dạng tương thích `：，＂（１①`, dấu tổ hợp đứng sau `b` không ghép được và U+2126 đều chặn trước stub trên TXT và DOCX.
- Nháy lửng U+2019 giữa hai chữ trong `Investigator’s` qua được trên hai đường. Nháy đứng rời bị chặn. Hai đột biến bỏ kiểm phía trái hoặc phía phải đều phát tín hiệu ở ca đích.
- `tu_noi=""` và `" "` cho rc 5 và `[1]`, còn bỏ trường cho rc 0 và `[]` trên khoản dùng `là`. Ba kết quả lưu của Điều 3 Luật 134/2025/QH15 đều đạt 8/8 trong bộ chuyên biệt.
