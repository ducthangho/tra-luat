VERDICT: REQUEST_CHANGES
Reviewed commit: d679de4fabf7b0b5e10be8a687a09a34128fa953

# Packet #1604 r7/g1 · lượt review 10 · lời gọi 11/11

- Kho `ducthangho/tra-luat`, checkout detached, tree `bad2688d22460b1fad66e30f4a037d49a6f4778c`. Nền nghiệm thu `24d624aa0e043119f8998031c6e70a76e8274b28`, tree `23a2ac6ad30e16acd36058367738ada9244782b5`, là tổ tiên của head. Diff vá đối chiếu với `936c94ced0ab1c1d104d345606be639fc5de21ff`.
- SHA-256 đặc tả `ops/specs/llm-tu-noi-bao-gom-r7.md` là `0a952f10f94d1045aa0d07785fd0dbac58482a617ae793becc8b8ca6162c4bc0`, khớp lease r7/g1. Lease có hạn đến `2026-12-04T01:41:00Z` khi kiểm cục bộ, chuỗi thay thế r4 → r5 → r6 → r7 có trong các lease. Cả 50 đường dẫn thay đổi đều thuộc 153 đường dẫn của write set, băm `a6ffa7afb65472fc2b87966d554a9114728063d0b76309d601acf9eba3de5375`. Review Class `sensitive`.
- Reviewer độc lập `openai_codex / codex_cli / machine` theo launcher run `0f964cdb001c4089b03d8de07fdeb619`. SHA-256 của prompt `e8d6e985dca6120e60a75dcbaac6c908307916824bea996aac3082c54cf4a3b4` khớp metadata launcher. Executor `claude / claude_code / machine/local` theo lease. Linux x86-64, Codex CLI 0.172.0, Python 3.13.18, Unicode 15.1.0, Git 2.43.0, sandbox `workspace-write`. Model và effort phục vụ `KHONG_DO_DUOC` từ metadata quan sát được.

## Đối chiếu lượt 9

| Finding tại `936c94ced0ab1c1d104d345606be639fc5de21ff` | Kết quả tự đo tại head |
|---|---|
| F1 · `tien-kiem-tu-noi-thieu-ve` | **VÁ SINH LỖI MỚI.** Hai mẫu gốc `-3 là mức nhiệt âm ba độ C.` và `(1.5) là số hiệu của công thức thứ năm.` trên DOCX đổi từ rc 2, 0 lượt stub ở lượt 9 sang rc 0, 1 lượt stub, `[]` ở r7, khớp nền. Trên TXT và lát trích xuất giả của đường số hiệu, cả hai vẫn nằm ngoài danh sách cho phép đầu dòng thô, rc 2, 0 lượt stub ở cả lượt 9 và r7. Nền gọi stub rồi trả rc 5, `[0]`. Các giá trị số đã thử trên DOCX đạt qua cả ba từ nối. Nhãn nhiều cấp trong ngoặc lọt qua ngoại lệ mới, xem F1 lượt này. |
| F2 · `ranh-gioi-tu-noi` | **ĐÃ VÁ THẬT cho phép đếm nháy lửng.** `O’Là` và `G’Gồm` đổi từ 2 token, rc 2, 0 lượt stub thành 1 token, rc 0, 1 lượt stub, `[]` trên cả ba đường. Các đối chứng `O’Le` và `G’Le` vẫn đạt. Offset nhóm `tu` khớp vị trí trong chuỗi nguồn và prompt giữ nguyên tên. Hai token thật, dấu nháy rời, nháy kề một chữ và một chữ số đều còn được đếm thành hai token và bị chặn trước stub. Cùng lớp ranh giới còn một biểu hiện khác trong diff của packet, xem F2 lượt này. |

## F1 · P2 · `tien-kiem-tu-noi-thieu-ve` · nhãn nhiều cấp được tính là giá trị số ở vế trái khoản DOCX

`scripts/tl_core/llm_route.py:1957`, `:1960`, `:1978`.

Ở nhánh số trong ngoặc, `(?:[.,]\d+)+` nhận cả chuỗi có nhiều dấu chấm. `_RE_DIEM` khớp toàn bộ nhãn `(1.1.2)`, nhưng `_chi_nhan` đã trả `False` theo ngoại lệ số. §2.9 ưu tiên số thập phân trong ngoặc. Khoản cấp 0 bên dưới có vế trái chỉ là nhãn và vế phải có chữ. Ngoại lệ §3 về chữ của điểm con đánh số tự động có nhãn gõ tay và dấu câu không áp dụng cho ca này.

Chạy với `PYTHONPATH=scripts/tl_core python -B` từ gốc checkout.

```python
from llm_route import doc_dieu_cau_truc, lech_nguyen_van, van_ban_truoc_model
from llm_route_test import lam_docx, p_docx

for tu in ("là", "gồm", "bao gồm"):
    doc = lam_docx(p_docx("Điều 3."), p_docx(f"(1.1.2) {tu} tài liệu.", 1))
    vb, khoan = doc_dieu_cau_truc(doc, 3)
    kn = [dict(stt=1, thuat_ngu="(1.1.2)", tu_noi=tu, dinh_nghia="tài liệu.")]
    print(van_ban_truoc_model(vb, khoan)[1], lech_nguyen_van(kn, vb, khoan))
```

Head in `None []` cả ba lần. Lượt 9 báo khoản `[1]` thiếu vế và trả `[1]` khi so. Handler DOCX ở head cho rc 0, 1 lượt stub, `[]` và ghi `--out`. Lượt 9 cho rc 2, 0 lượt stub, không ghi tệp. `(1.2.3.4)` và `(-1.1.2)` lặp lại kết quả này. `1.1.2.`, `(1)`, `1.`, `1)` và `-3.` vẫn bị chặn. Nhãn số trùng cấu trúc DOCX bị kiểm ở bước đọc nguồn hoặc ở `_hai_ve`.

**Đề xuất sửa.** Giới hạn ngoại lệ ở ngữ pháp số §2.9 trước khi xét nhãn. Bản thử trong bộ nhớ cho phép một dấu thập phân giữa hai dãy chữ số và giữ số nguyên có dấu. Cả ba nhãn nhiều cấp bị chặn trước stub qua cả ba từ nối. Mười đối chứng số, gồm `-3`, `(1.5)`, `(1,5)` và `(-1.5)`, vẫn đạt. Thêm DOCX cấp 0 có nhãn nhiều cấp vào ca đích và dùng đột biến cho phép lặp dấu phân cách để kiểm trực tiếp trường hợp trùng hình dạng này.

## F2 · P2 · `ranh-gioi-tu-noi` · mất chữ `bao` khi từ nối ghép dính dấu ngoài danh sách

`scripts/tl_core/llm_route.py:550`, `:1909–1924`.

§2.1 chỉ cho phép đứng trước từ nối ở đầu chuỗi, sau khoảng trắng, `:` hoặc `,`. Khi `bao gồm` dính ngay sau `;`, `)` hoặc `”`, biểu thức bỏ ứng viên ghép vì dấu trước `bao` không hợp lệ. Sau đó nó tìm được `gồm` nhờ khoảng trắng giữa hai chữ. Bộ đếm vẫn trả đúng một token `gồm`, nên chốt tính duy nhất cho phép tách ngay giữa cụm và chuyển chữ `bao` sang thuật ngữ. Việc chặn này thuộc ranh giới của **từ nối ghép** đã khai.

```python
from llm_route import _tu_noi, lech_nguyen_van, van_ban_truoc_model

than = "Hồ sơ (mẫu A)bao gồm: tài liệu."
vb = "Điều 3.\n1. " + than
kn = [dict(stt=1, thuat_ngu="Hồ sơ (mẫu A)bao", tu_noi="gồm", dinh_nghia="tài liệu.")]
print(_tu_noi(than).group("tu"))          # gồm
print(van_ban_truoc_model(vb)[1])        # None
print(lech_nguyen_van(kn, vb))           # []
```

Với cả ba dấu trên, head cho bản tách sai rc 0, 1 lượt stub, `[]` và ghi `--out` trên TXT, DOCX và đường số hiệu với lát trích xuất giả. Bản khai `tu_noi="bao gồm"` và vế trái đã bỏ chữ `bao` trả rc 5, `[1]`. Nền trả rc 5, `[1]` cho cả chín ca tách sai. Mẫu có một khoảng trắng sau ngoặc đóng, hoặc có `,` hay `:` ngay trước `bao`, nhận đúng từ nối ghép.

**Đề xuất sửa.** Xét `bao gồm` như một ứng viên nguyên cụm, rồi kiểm ký tự đứng trước `bao` theo danh sách §2.1. Khi vị trí ấy không hợp lệ, từ chối khoản thay vì xét lại hậu tố `gồm`. Bản thử trong bộ nhớ bỏ match `gồm` khi ngay trước nó còn từ `bao` và một dải khoảng trắng. Chín ca sai chuyển sang rc 2 trước stub. Các đối chứng `,bao gồm`, `:bao gồm`, `(mẫu bao) gồm` và `bao, gồm` vẫn đạt cả ba đường.

## F3 · P3 · `dot-bien-khong-do-dung-chot` · ca dấu phẩy chỉ khóa dạng có khoảng trắng

`scripts/tl_core/llm_route_test.py:2471`, `:2565`, `:2775`.

Đột biến hiện có xóa cả nhánh dấu phẩy và chết ở mẫu có dấu cách. Ca có `,là` đứng liền chỉ đòi đường thô chặn đầu điểm sau từ nối. Nó vẫn đạt nếu không nhận được `,là`. Đổi một ký tự `*` thành `+` trong riêng nhánh dấu phẩy làm `,bao gồm` mất cách tách đúng mà cả 69 ca vẫn đạt.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
import llm_route_test as t

goc = t.NGUON.read_text(encoding="utf-8")
cu, moi = r"|,[^\S\n]*|^|\s)", r"|,[^\S\n]+|^|\s)"
assert goc.count(cu) == 1
with TemporaryDirectory(dir="/tmp") as d:
    p = Path(d) / "llm_route_tmp.py"
    p.write_text(goc.replace(cu, moi), encoding="utf-8")
    m = t.nap(p)
    print(t.chay_ca(m, t.CA))  # (69, [])
    vb = "Điều 3.\n1. Dữ liệu số,bao gồm: tài liệu."
    dung = [dict(stt=1, thuat_ngu="Dữ liệu số", tu_noi="bao gồm", dinh_nghia="tài liệu.")]
    sai = [dict(dung[0], thuat_ngu="Dữ liệu số,bao", tu_noi="gồm")]
    print(m.lech_nguyen_van(dung, vb), m.lech_nguyen_van(sai, vb))  # [1] []
```

Trên head cặp kết quả là `[] [1]`. Thử cùng đột biến trong bộ nhớ qua các handler TXT, DOCX và số hiệu cho đúng cặp đảo ngược: bản chép đúng từ rc 0 xuống rc 5, bản sai từ rc 5 lên rc 0. Mọi lượt gọi đều dùng stub.

**Đề xuất sửa.** Thêm ca dương `Dữ liệu số,bao gồm: tài liệu.` cùng bản khai sai `Dữ liệu số,bao | gồm`. Ca phải kiểm cả trường `tu_noi` và ranh giới thuật ngữ. Đăng ký đột biến hẹp trên và đòi `TinHieuChotCa` tại chính ca mới.

## Bảng lớp

| Lớp | Biểu hiện và mức cao nhất còn mở | Nguồn | Phép kiểm đóng lớp |
|---|---|---|---|
| `tien-kiem-tu-noi-thieu-ve` | F1 · P2 · nhãn nhiều cấp ở vế trái được tính là số | Lượt 8 F2 `3a8d0ce1`, lượt 9 F1 `936c94ce`, lượt này | Ma trận DOCX cấp 0 cho nhãn và giá trị số, cả ba từ nối, rc/số lượt stub và `--out`. |
| `ranh-gioi-tu-noi` | F2 · P2 · tách ở hậu tố của từ nối ghép | Lượt 1 F1 `dd40fa0`, lượt 3 F1 `f8f0ad6`, lượt 7 F1 `82e49fe`, lượt 9 F2 `936c94ce`, lượt này | Kiểm `bao gồm` nguyên cụm tại dấu được phép và dấu ngoài danh sách, trên cả ba đường. Giữ ma trận nháy lửng đã đạt. |
| `dot-bien-khong-do-dung-chot` | F3 · P3 · biến thể dấu phẩy viết liền thiếu ca đích | Lượt 6 F3 `3c09bbd`, lượt 7 F3 `82e49fe`, lượt 8 F3 `3a8d0ce1`, lượt này | Đột biến chỉ bắt buộc một khoảng trắng sau dấu phẩy phải phát `TinHieuChotCa` ở phép so ranh giới. |

Có 3 lớp mở với 3 biểu hiện. Lời gọi xác nhận đã dùng đủ trần 11/11 của r7.

## Bằng chứng thực thi

Scratch ngoài checkout tại `/tmp/wp1604-r10-review.bcsGcWQ8/`. Các phép đo CLI chạy trên clone cùng SHA/tree hoặc trên checkout detached. `netguard.py` khóa socket IP bằng seccomp kế thừa qua tiến trình con và kiểm `EPERM` trên IPv4/IPv6. Handler dùng model stub và lát trích xuất giả cho đường số hiệu. Bản thử và mutant chạy trên tệp tạm hoặc trong bộ nhớ. Cache bytecode tắt.

| Trạng thái | Lệnh và phạm vi | Rc thực tế và bằng chứng |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, **69/69 ca và 363/363 đột biến**. Có ca 8 khoản Điều 3 và ba kết quả lưu. Lần chạy cùng tệp qua `runpy` cũng rc 0 với cùng tổng. |
| `passed` | `python -B <scratch>/matrix.py <tree>` qua netguard | 0 trên head, lượt 9 và nền. 258, 123 và 6 phép gọi handler tương ứng. Log ghi rc handler, số lượt stub, `lech_nguyen_van` và có/không ghi `--out`. `NARROW_NUMERIC_PROTOTYPE_OK` ở head. |
| `passed` | `python -B <scratch>/boundary_proof.py <tree>` và `python -B <scratch>/controls.py <head>` qua netguard | 0. `BOUNDARY_FRAGMENT_AND_PROTOTYPE_OK`, `BASE_REJECTS_ALL_PARTIAL_SPLITS`, `COMMA_HANDLER_AND_QUOTE_CONTROLS_OK`. |
| `passed` cho mutant đăng ký, `failed` cho độ phủ F3 | `PYTHONPATH=scripts/tl_core python -B <scratch>/mutation_probe.py` qua netguard | Rc 0 của bộ đo. Cả 68 đột biến `wp1604_*` phát `TinHieuChotCa` từ đúng ca đã đăng ký. Đột biến hẹp của F3 sống qua 69/69 ca. |
| `passed` | `git diff --check 24d624a HEAD` và `git diff --check 936c94c HEAD` | 0 cả hai, đầu ra rỗng. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` với `core.abbrev=7` | 0, `ok=true`, 20/20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` với `core.abbrev=7` | 0, `ok=true`, 15/15 kiểm tra. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B` nạp `.claude/dev/ci_dang_ky_test.py` bằng `runpy.run_path`, gọi `loi_ruff_ci()` | 0, `RUFF_CONTRACT 3 []`. |
| `failed` lint gốc, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json` trên `scripts/tl.py` và bốn tệp Python đổi, trên head và nền | Ruff 0.15.15, rc 1 mỗi cây. 4.816 chẩn đoán mỗi cây, gồm 12 ở `tl.py`. `llm_route.py` và `llm_route_test.py` đều 0. So đa tập theo tệp, mã, thông điệp, delta 0. |
| `failed` | `python scripts/tl.py --selftest` qua netguard, head và nền, `core.abbrev=7` | Rc 1 mỗi cây. Head **1776/1792**, nền **1774/1790**. Hai ca `r1604_*` đều `[OK]`. So 16 dòng `[FAIL]` của hai cây bằng `diff -u` cho rc 0 và đầu ra rỗng. Gate N/N còn đỏ. |
| `skipped` | Các gate cục bộ được báo cáo | Không gate nào trong bảng báo skipped. |
| `not_run` | GitHub CI, Windows native, LIVE, model thật, quét lại kho 558 văn bản | Phạm vi review ngoại tuyến và fixture. |
| `not_measured` | Head trên remote sau freeze, model và effort phục vụ, rc cuối và SHA-256 stdout launcher | Metadata còn `dang_chay` trong phiên. |

Lần đầu clone scratch chưa ghim `core.abbrev=7`, `golden-test` và `determinism-audit` trả rc 2 ở ca `doc_claims_check_fixture`. Với pin repo yêu cầu, chạy lại cả hai đều đạt. Selftest chưa ghim của head và nền cùng có 18 lỗi. Sau khi ghim, hai lỗi doc-claims bổ sung biến mất trên cả hai cây.

Hai đột biến cũ được kiểm riêng. `wp1604_l3_dem_trong_ngoac` phát `TinHieuChotCa` trong `ca_wp1604_luot1` với `Hệ thống gồm công trình (sau đây gọi là công trình).` và đổi số token ngoài ngoặc từ 1 sang 2. `wp1604_l5_dem_trong_trich` phát tín hiệu trong `ca_wp1604_luot5` ở tên có `“là bản chính”`. Đối chứng trực tiếp đổi 1 → 2 với cả nháy cong và thẳng, còn token trong ngoặc tròn vẫn bị bỏ qua.

SHA-256 của các hiện vật chính.

| Tệp | SHA-256 |
|---|---|
| `baseline.diff` | `2e2ae6376d16fd7672c68fb14239cc6e4937c22bfc9b0a63bc5fd96341a06c15` |
| `remediation.diff` | `8b936b4817de83c754d6d7a4a622d06fb06016f8632eec6c85f25cba87286fb7` |
| `llm-route-exact.log` | `d2422f3b3be670b2af165177e526b587b7f8cacd9c0f954f62576d0644895c44` |
| `head-selftest-fixed.log` | `6a383c3f5d276c15842904688d7fdad83d2cef9e7d715e658325a154b35832b4` |
| `base-selftest-fixed.log` | `690f29e766c090f9a4eebcec1ace131550e3bf7e9b5be25e20ae14d1a7c9197a` |
| `head-selftest-fixed-failures.txt` | `017f0c94148e1084568fab6af349b3fd3f8d4b91a57d813eefb1811f5b75367f` |
| `matrix-head.log` | `1334fb8f74489271ba86664599d014552b5c7d95580d314d1b1c6966a0209650` |
| `matrix-previous.log` | `b157d17e4ff414cb2a185a11245ef1c6d968c764f3cb8c49c3bd32d3f466b19e` |
| `matrix-base.log` | `b2532048a1898b59d31bb045025e6b37f47655f02d5d0c74fcaf9d46a4331ce2` |
| `boundary-head.log` | `a0cb20bc4f52fb4bf85f27a1d41eabd4116c868a07065806d275be31d778d722` |
| `boundary-base.log` | `c75922be6cb9ed1814dcbc5f94af7e47680febfd8d3a3b146bf86c65742de186` |
| `controls.log` | `6bb9f33521d7bd3da46afa6bd7f8c5883325015b405137ac1e3bb8d6a2a3f529` |
| `mutation_probe.log` | `29e3ff08fb5b2fec1ebff8b898102f5595918d0988024f36d45d3deb6ef9d0dd` |

Snapshot đầu/cuối ghi nhận cùng HEAD/tree, diff tracked và diff index đều rỗng, `.codex/` là thư mục ignored rỗng có sẵn. Delta checkout quan sát được là `.review/VERDICT.md`. Hai ảnh chụp chỉ chứng minh delta ở hai thời điểm quan sát.

## Tổng kết finding

| Mức | Số finding |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 2 |
| P3 | 1 |
| **Tổng** | **3** |

## Trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Hai token thật ngoài ngoặc, kể cả `gồm …,là`, bị chặn trước stub. Từ nối nằm trong thuật ngữ bọc nháy hoặc ngoặc tròn được bỏ qua. Các dạng `: là`, `: Là`, `,bao gồm:`, `bao<TAB>gồm` và NBSP đạt khi tách đúng. Đường thô vẫn chặn nhãn nội dòng theo sau các dạng nối mới. Hai cách tách sai ở F2 và F3 có bằng chứng riêng bên trên.
- Một cặp nháy thẳng hoặc cong bọc trọn thuật ngữ được giữ hoặc bỏ khi ruột khớp. Đổi chữ, bỏ nửa cặp hoặc bỏ hai dấu ngoài của hai cụm riêng đều cho rc 5, `[1]`.
- Thân NFD đưa vào prompt ở NFC và so đạt trên cả ba đường. Tiêu đề NFD lấy đúng số Điều trên TXT và DOCX. Quét từng code point Unicode 15.1.0 thấy năm ánh xạ từ ngoài vào danh sách qua NFC: U+037E → `;`, U+0387 → `·`, U+1FEF → U+0060, U+212A → `K`, U+212B → `Å`. Chúng không sinh ngoặc, dấu hai chấm, dấu phẩy, chữ số hay dấu kết khoản thô. Mẫu U+037E được chuẩn hóa thành `;` nhất quán ở prompt và phép so. U+034F còn ngoài danh sách và bị chặn.
- Tiền kiểm chặn nguồn thô mơ hồ, khoản thiếu từ nối hoặc chỉ có dấu câu ở vế phải và điểm DOCX chỉ có dấu câu. Điểm DOCX có chữ vẫn đạt. Ca vượt ngân sách với toàn ký tự cho phép phát đúng tín hiệu vượt trần. Hai mẫu nợ §3 của chủ kho được loại khỏi số finding.
