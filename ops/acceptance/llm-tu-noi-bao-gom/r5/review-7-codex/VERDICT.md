VERDICT: REQUEST_CHANGES
Reviewed commit: 3c09bbd89dd53b4c08d4270f4119863eb38a07c0

# Packet #1604 r5/g1 · lượt review 6 · lời gọi 7/10

- Checkout độc lập, detached, của `ducthangho/tra-luat`. Tree `4107c4b9fab4c46b2c0dadda3c8ac5ebd8636e95`. Base `24d624aa0e043119f8998031c6e70a76e8274b28` và head lượt 5 `8d3c5757202d79f0ac7ac686df7815f8c18465ec` đều là tổ tiên của head, `git merge-base --is-ancestor` rc 0. Cả 34 đường dẫn trong diff nghiệm thu thuộc 135 mục write set. SHA-256 write set `3ac34a2992b2c80562346da31f2efbe85136e6d1a22164509e400dea712e4011` khớp lease.
- Spec `ops/specs/llm-tu-noi-bao-gom-r5.md`, blob `bfd84c6b7e3eb75d6a19d385fb14fb674157faa7`. Bản local và blob cùng SHA-256 `19d35e50c89b0768f728e96f94b21135495d4b51cfdf3897f5791e961655fe68`, khớp lease r5/g1. Lease r4 ghi đã được r5 thay thế. Review Class `sensitive`. Prompt SHA-256 `c1ad22fa547bc42ff373b480ce6d958f5a7bedd3a4f2ceedf83a3c65fcb043e0` khớp `run.json` và checkpoint.
- Run `65cc5df576f54b3cb204f51bc40d5fa3`. Reviewer `openai_codex / codex_cli / machine`, Codex CLI 0.172.0. Executor theo lease `claude / claude_code / machine/local`. Linux x86-64, Python 3.13.18, Unicode 15.1.0, Git 2.43.0, `core.abbrev=7`, sandbox `workspace-write`. Model và effort phục vụ của reviewer chưa đo được từ metadata run.

## Đối chiếu lượt trước

| Finding lượt 5, head `8d3c5757` | Kết quả trên candidate |
|---|---|
| F1 · `tien-kiem-tu-noi-thieu-ve` | **Chuyển ra ngoài phạm vi** theo quyết định §3 r5 đối với nhãn gõ tay dạng chữ trong điểm đánh số tự động. `a. ?` và `(a) ?` vẫn tái hiện. Nhãn Word đứng riêng được chặn với các mẫu `%2`, `%2)` và `%1%2)`. Nhãn số gõ tay nhiều cấp vẫn lọt, xem F2 lượt này. |
| F2 · `dot-bien-khong-do-dung-chot` | **Đã đo hai biểu hiện trước**. Bỏ NFC và đếm thêm token trong trích dẫn đều phát `TinHieuChotCa` ngay tại `ca_wp1604_luot5`. Bỏ kiểm rỗng, bỏ kiểm ký tự, áp sai kiểm ký tự lên đường cấu trúc, bỏ `chot_truoc_model` và bỏ NFC tiêu đề cũng phát đúng tín hiệu. **Lớp còn mở** vì bỏ riêng ngân sách trong hàm mới sống qua cả bốn ca §4, xem F3 lượt này. |

| Slug | Finding · mức còn mở | Nguồn lịch sử | Phép kiểm đóng lớp |
|---|---|---|---|
| `so-dieu-truoc-nfc` | F1 · P1 | Lượt 3 F2, `f8f0ad6`. Lượt này đo delta chấp nhận `gồm` so với base. | Thử hai tiêu đề trùng số và đối chứng tiêu đề đích duy nhất trên cùng snapshot. |
| `tien-kiem-tu-noi-thieu-ve` | F2 · P2 | Lượt 1 F4, lượt 3 F4, lượt 4 F1, lượt 5 F1. | Chặn điểm chỉ còn nhãn số nhiều cấp và dấu câu. Giữ đối chứng số thập phân và nhãn Word. |
| `dot-bien-khong-do-dung-chot` | F3 · P3 | Lượt 1 F5, lượt 3 F5, lượt 5 F2. | Đột biến bỏ đúng ngân sách trong hàm mới phải phát `TinHieuChotCa` tại ca đích. |

Có 0/2 lớp còn mở từ lượt 5 đáp ứng tiêu chí **ĐÃ VÁ THẬT** của §8.3. Một lớp có biểu hiện chuyển ngoài phạm vi và còn ca nhãn số. Một lớp đã đo được hai thiếu sót trước nhưng còn đột biến sống. `so-dieu-truoc-nfc` tái xuất hiện dưới dạng thay đổi kết quả chấp nhận so với base. Giữ cả ba slug trong lịch sử Review Rescue Checkpoint.

## F1 · P1 · `so-dieu-truoc-nfc` · đường số hiệu mới xác nhận sai Điều với `gồm`

`scripts/tl_core/ops_misc.py:3097`, `scripts/tl_core/llm_route.py:1919`, `scripts/tl_core/extract_cache.py:457`.

Bộ chọn Điều vẫn lấy đoạn NFC cùng số ở phụ lục khi tiêu đề đích dạng NFD. Hiện tượng chọn nhầm với `là` tái hiện như nhau trên base và HEAD, thuộc nợ §3. Delta của #1604 nằm ở kết quả cuối cho `gồm`. Cùng một đoạn phụ lục bị chọn sai, base trả rc 5 và `[1]`, còn HEAD trả rc 0 và `[]` dưới danh tính Điều 3 của số hiệu yêu cầu. Kết quả đã đạt có thể đi qua điều kiện ghi `--out`.

Tạo DOCX export tổng hợp gồm các đoạn dưới đây, rồi gọi `llm-khai-niem 00/2026/TEST --dieu 3 --json`. Phản hồi giả khai `Hồ sơ` và `bản sao.`, kèm `tu_noi="gồm"` trên candidate. Base dùng schema cũ, cùng thuật ngữ và định nghĩa. Harness `actual_extract.py` dùng `lay_dieu_qua_extract` và `cmd_extract` thật, với biên resolve và tải DOCX thay bằng fixture cục bộ. Gắn một run xóa vào đoạn thứ hai và xác nhận nó đã được lọc trong lần `--markup-strict`.

```python
from unicodedata import normalize
from llm_route import lech_nguyen_van
from tl import extract_dieu

heading = "Điều 3. Giải thích từ ngữ"
paragraphs = [
    normalize("NFD", heading), "1. Hồ sơ gồm tài liệu gốc.",
    "Điều 4. Thi hành", "1. Văn bản là dữ liệu.",
    "PHỤ LỤC", heading, "1. Hồ sơ gồm bản sao.",
]
selected = extract_dieu("\n".join(paragraphs), 3)
reply = dict(stt=1, thuat_ngu="Hồ sơ", tu_noi="gồm", dinh_nghia="bản sao.")
print(selected, lech_nguyen_van([reply], selected))
```

| Tiêu đề Điều đích và từ nối | Chữ đến prompt | Base `24d624a` | Lượt 5 `8d3c5757` | HEAD |
|---|---|---|---|---|
| NFD, `gồm` | `bản sao.` | rc 5 · 1 gọi · `[1]` | rc 0 · 1 gọi · `[]` | rc 0 · 1 gọi · `[]` |
| NFC, `gồm` | `tài liệu gốc.` | rc 5 · 1 gọi · `[1]` | rc 5 · 1 gọi · `[1]` | rc 5 · 1 gọi · `[1]` |
| NFD, `là` | `bản sao.` | rc 0 · 1 gọi · `[]` | rc 0 · 1 gọi · `[]` | rc 0 · 1 gọi · `[]` |

**Đề xuất sửa.** Chốt danh tính khối trên cùng snapshot ở biên chọn Điều của đường số hiệu, trước khi cho phép xác nhận bằng từ nối mới. Nếu cần đổi hợp đồng `extract`, thực hiện phần đó theo Packet được cấp phạm vi. Dùng bản chiếu NFC để phát hiện tiêu đề cạnh tranh và giữ lát văn bản gốc để lọc, cắt và so. Ca hồi quy cần chặn xác nhận dựa vào phụ lục ngay cả khi stub chép đúng phụ lục, đồng thời cho Điều có một tiêu đề NFC hoặc NFD duy nhất và định nghĩa `gồm` đi qua. Đột biến bỏ kiểm trùng tiêu đề phải bị ca phụ lục bắt. Giữ kiểm soát các dòng dẫn chiếu Điều trong thân để tránh chặn nhầm do nhận diện tiêu đề quá rộng.

## F2 · P2 · `tien-kiem-tu-noi-thieu-ve` · nhãn số nhiều cấp được tính là vế phải

`scripts/tl_core/llm_route.py:834`, `:1688`, `:1699`, `:1972`.

Khi điểm có đánh số Word, `_hai_ve` đo ký tự chữ và số trong chữ điểm. Chốt nhãn số gõ tay ở bộ đọc bỏ sót `1.1.2. ?` và `(1.1.2) ?`, dù cả hai tiền tố thuộc ngữ pháp nhãn `_RE_DIEM`. Chữ số của nhãn nhiều cấp làm vế chỉ còn dấu hỏi qua tiền kiểm và phép so. Ngoại lệ §3 r5 quy định cho nhãn gõ tay dạng chữ. Hình dạng `1.1.2.` có ba thành phần số nên phân biệt được với đối chứng thập phân `1.5.`.

Chạy đoạn sau từ checkout review với `PYTHONPATH=scripts:scripts/tl_core`.

```python
from llm_route import chot_truoc_model, doc_dieu_cau_truc, lech_nguyen_van
from llm_route_test import _lvl, lam_docx, numbering, p_docx

child = "1.1.2. ?"
nums = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2)"))
docx = lam_docx(p_docx("Điều 3."), p_docx("Hồ sơ bao gồm:", 1),
                p_docx(child, 1, 1), numbering=nums)
vb, ks = doc_dieu_cau_truc(docx, 3)
reply = [dict(stt=1, thuat_ngu="Hồ sơ", tu_noi="bao gồm", dinh_nghia="a) " + child)]
print(ks[0], chot_truoc_model(vb, ks), lech_nguyen_van(reply, vb, ks))
```

HEAD dựng `(1, 'Hồ sơ bao gồm:\na) 1.1.2. ?', 'Hồ sơ bao gồm:', ('1.1.2. ?',))`, chốt trả `None`, phép so trả `[]`. Handler DOCX với stub trả rc 0, 1 lần gọi và `[]`, kể cả khi thay tiền tố bằng `(1.1.2)` hoặc đổi từ nối sang `là`. Module lượt 4 `b646a56c6daabde5fc8b5dc7becd2bf081711a5d` chặn riêng `1.1.2. ?` ở khoản `[1]`, phép so trả `[1]`. HEAD chặn `?` không nhãn và `1. ?`, giữ rc 0 với `1.5.`, `1,5.` và `tài liệu.`.

**Đề xuất sửa.** Tại bước kiểm xung đột nhãn trong `_doc_dieu_docx_goi`, nhận diện các tiền tố nhãn số nhiều cấp có hình dạng rõ ràng và phần còn lại chỉ gồm dấu câu, rồi trả lỗi trước model. Giữ chữ điểm và nhãn Word tách riêng khi dựng khoản. Thêm fixture cho hai tiền tố trên, nhiều điểm chỉ có dấu câu, điểm thật có chữ và các giá trị `1.5.` / `1,5.`. Đột biến bỏ nhánh nhận diện nhãn số nhiều cấp phải phá fixture âm. Tránh áp toàn bộ `_RE_DIEM` lên chữ điểm vì có thể nuốt lại giá trị thập phân.

## F3 · P3 · `dot-bien-khong-do-dung-chot` · thiếu đột biến ngân sách trong hàm mới

`scripts/tl_core/llm_route.py:2007`, `scripts/tl_core/llm_route_test.py:2623`, `:3121`.

§2.7 r5 chuyển ngân sách đường thô vào `van_ban_truoc_model` và §4 yêu cầu từng chốt bị giết đúng ca. Runner có đột biến bỏ kiểm ký tự nhưng chưa có đột biến bỏ riêng lần kiểm ngân sách tại đây. Trên bản sao `llm_route.py` trong thư mục tạm, thay duy nhất dòng dưới.

```diff
-        la = vuot_ngan_sach(vb) or ky_tu_ngoai_danh_sach(vb)
+        la = ky_tu_ngoai_danh_sach(vb)
```

`chay_ca(mutant, [f for f in CA if f.__name__.startswith("ca_wp1604_")])` trả `(4, [])`. Dùng `"Điều 3.\n1. Hồ sơ là " + "t" * 400_000 + "."`. Bản gốc trả lý do `400021 ky tu vuot tran 400000`. Mutant vẫn chặn vì `tach_khoan` kiểm ngân sách lần nữa, nhưng đổi sang lý do `khong xac dinh duoc ranh gioi khoan`. Rc 2 hoặc chỉ kiểm có lý do chặn sẽ bỏ sót đột biến.

**Đề xuất sửa.** Thêm ca quá ngân sách với toàn ký tự được phép vào `ca_wp1604_luot5`. Kiểm lý do vượt trần, rồi đăng ký đột biến trên nhánh ngân sách mới. Assertion đề xuất đã đo trên bản gốc và mutant, lần lượt trả `(1, [])` và một `TinHieuChotCa`. Giữ ca ký tự lạ riêng để ngân sách và danh sách ký tự đo được độc lập.

## Bằng chứng thực thi

Các script, log, diff và bản sao chạy gate ở `/tmp/wp1604-r5-review7.FRAuLdqc/`. Chạy các script phản chứng từ đúng checkout với `PYTHONPATH=$PWD/scripts:$PWD/scripts/tl_core`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR=<scratch>/tmp` và `python -B <scratch>/offline.py python -B <scratch>/<script> <lane>`. Bộ chặn socket IP trả `EPERM` trên cả IPv4 và IPv6. Biên model dùng stub. Các lần chạy gate có thể sinh tệp chỉ chạy trên bản sao riêng ngoài checkout review.

| Trạng thái | Lệnh | Rc và bằng chứng |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, **68/68 ca, 352/352 đột biến**. |
| `passed` | `python -B <scratch>/mutations.py` | 0. **57/57** đột biến đăng ký `wp1604_*` phát `TinHieuChotCa` tại đúng ca, gồm cả bảy đột biến nhắm `ca_wp1604_luot5`. Đột biến bổ sung của F3 sống qua bốn ca §4 và chết với assertion đề xuất. |
| `passed` | `python -B <scratch>/probe.py head`, `probe.py luot5`, `ab.py head`, `actual_extract.py {head,luot5,base}` | 0 cho từng lần. Đo CLI với stub, phép so trực tiếp, fixture DOCX và đối chứng base cho F1–F2. |
| `passed` | `git diff --check <base> HEAD`, `git diff --check <head-lượt-5> HEAD` | 0 cho từng diff. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20/20 ca với `core.abbrev=7`. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15/15 phép kiểm với `core.abbrev=7`. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B` gọi `loi_ruff_ci()` từ `.claude/dev/ci_dang_ky_test.py` | 0, `RUFF_CONTRACT 3 []`. |
| `passed` | `python -m ruff check --no-cache --select F scripts/tl_core/llm_route.py scripts/tl_core/llm_route_test.py` | 0, không có chẩn đoán. |
| `failed` lint gốc, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | Ruff 0.15.15. Base và HEAD đều rc 1 với cùng 12 chẩn đoán sau khi bỏ tiền tố đường dẫn, delta 0. |
| `failed` | `python scripts/tl.py --selftest` | HEAD rc 1, 1776/1792. Base rc 1, 1774/1790. Cả hai ca `r1604_*` đạt. Đối chiếu bằng `diff -u` trả rc 0 cho 16 dòng FAIL giống nhau, thuộc các nhóm bootstrap, credential và hai ca L2 r226/r268. |
| `skipped` | Các phép đo địa phương ở bảng | 0 phép đo báo bỏ qua. |
| `not_run` | GitHub CI, Windows native, LIVE, model thật, quét lại kho nền 558 văn bản | Phạm vi review offline. |
| `not_measured` | Trạng thái remote sau freeze, rc và hash stdout cuối của launcher, model/effort phục vụ | Run còn thực thi khi đọc metadata. |

Lượt chạy đầu của golden-test và determinism-audit trên bản sao thiếu `core.abbrev=7` trả rc 2 vì fixture `doc_claims_check_fixture` phân loại `fec6c125` khác checkout review. Đã đặt `core.abbrev=7` trên các bản sao thử và chạy lại. Selftest ban đầu rc 1 trên cả hai cây, HEAD 1775/1792 và base 1773/1790, cùng 17 dòng FAIL, gồm ca L2 do cùng sai khác cấu hình. Kết quả selftest ở bảng dùng lần chạy lại.

SHA-256 của diff và các log chính.

- `from-base.diff` · `3602bde7c75662539f21abb709d830f609a698fb0f1d8489414f6fbad9f84833`
- `from-luot5.diff` · `a9bc8672c44780a4a8fe9e1b1e7b3f5396156e903207942a541242a18eca115f`
- `head-suite.log` · `154af88f902219a140ef73f4ac35bd1dc4fd08a2fceee5546994fa00828a5b55`
- `head-mutations.log` · `f5232cd257a4d17d6585424a5054a746e3298dcf8f7e4c04436d2bf0156fbcea`
- `head-probe.log` · `16211a0ef423654ffe86de2716bab1ad1f02d6ef8488119907ed5cf918458f60`
- `luot5-probe.log` · `29c4d3ea017a2be808dec8f77f84c78b9610b2f21da7c4dc1ca149d2631f5f08`
- `head-ab.log` · `c36afd198d7f72607a8cd869e41d3a8c188d4eb12d0eb138715584b35730eb59`
- `head-actual-extract.log` · `a1b983f9b4bdc24d95abe0b897d81463467564ccdb4d13668c8f933f632a5fea`
- `base-actual-extract.log` · `48b113cc807a5ca14f3fce4bf2bb05023237b977038c0ad9ea47a7ca1c6dbd2d`
- `luot5-actual-extract.log` · `4cb0dc8aa0fc20abba50dc83fa48e43c7840afbbf01e81db908a69a1671d8706`
- `head-legacy-8.log` · `8a3acb2bc6b0d85dc7ef3e6289a82122ed54788d6cfac4f50e8276bdbd815e89`
- `head-selftest-configured.log` · `566dd2eefebc2db0e6a74bd378f5442db8d09a77bb1e478bfe6c61945b589070`
- `base-selftest-configured.log` · `a4650b270cdb1c4811de454a8703f85f352cb2b347b42fdf2caea95e534aab86`

Đã so HEAD/tree, tracked diff, index và danh sách untracked/ignored trước và sau. `.codex/` đã hiện diện từ đầu, thư mục rỗng tại hai mốc. Thay đổi quan sát được trong checkout review chỉ có `.review/VERDICT.md`. Bằng chứng read-only giới hạn ở hai mốc snapshot.

## Tổng kết finding

| Mức | Số finding |
|---|---:|
| P0 | 0 |
| P1 | 1 |
| P2 | 1 |
| P3 | 1 |
| **Tổng** | **3** |

## Trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Đếm đúng token thứ hai ngoài ngoặc và cụm trích dẫn trên các mẫu hoa/thường, NFD sau NFC, NBSP, xuống dòng ở bộ dò, phẩy, hai chấm và chấm phẩy. Các token trong ngoặc và trong nháy cong/thẳng được bỏ qua. `làm` không tăng số đếm. Từ nối thật sau thuật ngữ có `gồm` trong ngoặc vẫn được chọn.
- `: là`, `: Là`, `,là`, `là:` và `bao gồm` có NBSP đạt trên mẫu hợp lệ. Các đối chứng đường thô có nhãn `a.` sau từ nối vẫn bị chặn. Nhãn tự động `%2`, `%2)`, `%1%2)` với chữ điểm chỉ là dấu câu bị chặn trước stub. Cả ba kiểu nhãn giữ được giá trị `1.5.`.
- `_thuat_ngu_nhan` chỉ thêm ruột của một cặp nháy kép cong hoặc thẳng bọc trọn trên các mẫu đã thử. Đối chứng gồm ruột trắng, hai cụm liền nhau, nháy trộn kiểu, nháy kép trong ruột và chữ ngoài cặp.
- Quét Unicode 15.1.0 cho năm ánh xạ đơn vào danh sách cho phép qua NFC: `U+037E → ;`, `U+0387 → ·`, `U+1FEF → U+0060`, `U+212A → K`, `U+212B → Å`. Không thấy ánh xạ đơn thành ngoặc, dấu hai chấm, dấu phẩy, chữ số hoặc dấu kết khoản thô. U+037E giữa hai token vẫn bị chốt đếm từ chối. Dấu tổ hợp còn dư và U+200B bị chặn. U+2019 giữa hai chữ cái như `Investigator’s` qua được.
- So với lượt 5, TXT và DOCX đọc đúng Điều 3 với tiêu đề NFD và chặn yêu cầu Điều 4. Thân NFD trên cả ba đường đến prompt dạng NFC và so đạt bằng stub dạng NFC. Ca đồng thời có nguồn thiếu từ nối và `--out` là thư mục vẫn rc 2, 0 lần gọi, với chẩn đoán nguồn được ưu tiên ở r5. Trong các fixture đo, đây là thay đổi thứ tự chẩn đoán duy nhất so với lượt 5.
- Cả ba kết quả đã lưu cho fixture Điều 3 Luật 134/2025/QH15, `kn_tl`, `kn_sub` và `kn_api`, đạt 8/8 với trường `tu_noi` mặc định.
