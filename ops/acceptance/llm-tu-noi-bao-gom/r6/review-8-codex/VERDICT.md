VERDICT: REQUEST_CHANGES
Reviewed commit: 82e49fec3ff33c96b474b65212e62cf7cbd4dbce

# Packet #1604 r6/g1 · lượt review 7 · lời gọi 8/10

- Checkout detached của `ducthangho/tra-luat`, tree `b26f882c516811fe3f8c2a99160952e45d61bf90`. Base `24d624aa0e043119f8998031c6e70a76e8274b28` là tổ tiên của HEAD. Cả 39 đường dẫn trong diff thuộc 147 mục được lease cho phép. SHA-256 của danh sách đường dẫn `aebc49fc50e51f59f85efd14c5760fcad281e7d5f1bb9bc5bcb378be91aacda8` khớp lease.
- Spec `ops/specs/llm-tu-noi-bao-gom-r6.md`, blob `4714f4fa146b61ba07996a164137a534156fd356`. Bản local và blob có cùng SHA-256 `f5c25d6dceb8707c941983d1c9f769a08e7fa68b8d940bd3016011142daa92bc`, khớp lease r6/g1. Lease r5 ghi r6 thay thế. Review Class `sensitive`.
- Reviewer `openai_codex / codex_cli / machine` theo launcher run `b01d8f91f37940ce899a77d23306656c`, Codex CLI 0.172.0. Prompt SHA-256 `1f5637c540be3526fb1c74559afe366c77c98a74eb52b6b7c2c61be6c234cb8a` khớp run và checkpoint. Executor `claude / claude_code / machine/local` theo lease. Môi trường Linux x86-64, Python 3.13.18, Unicode 15.1.0, Git 2.43.0, `core.abbrev=7`, sandbox `workspace-write`. Model và effort phục vụ chưa có phép đo trong metadata của lượt này.

## Đối chiếu lượt trước

| Finding lượt 6 trên `3c09bbd89dd53b4c08d4270f4119863eb38a07c0` | Kết quả đo trên r6 |
|---|---|
| F1 · `so-dieu-truoc-nfc` | **CHƯA VÁ, chuyển ngoài phạm vi theo §3 r6.** Chạy `tl.extract_dieu` thật trên văn bản cục bộ, rồi đưa lát cắt vào handler với stub. Điều đích NFD khiến selector lấy `bản sao.` từ phụ lục. Với `gồm` hoặc `bao gồm`, base trả rc 5, `[1]`, HEAD trả rc 0, `[]`. Với `là`, cả hai trả rc 0, `[]`. Đổi tiêu đề đích sang NFC, stub chép phụ lục bị cả hai trả rc 5, `[1]`, với cả ba từ nối. |
| F2 · `tien-kiem-tu-noi-thieu-ve` | **CHƯA VÁ, chuyển ngoài phạm vi theo §3 r6.** DOCX có nhãn Word `a)` và chữ điểm `a. ?`, `(a) ?`, `1.1.2. ?` hoặc `(1.1.2) ?` đều rc 0, một lượt stub, `[]`. Chữ điểm chỉ có `?` bị chặn rc 2, không vào stub. Hai giá trị `1.5.` và `1,5.` vẫn đạt. |
| F3 · `dot-bien-khong-do-dung-chot` | **ĐÃ VÁ THẬT cho phép đo ngân sách.** Thay duy nhất `la = vuot_ngan_sach(vb) or ky_tu_ngoai_danh_sach(vb)` bằng `la = ky_tu_ngoai_danh_sach(vb)` trong bản sao tạm. Với đầu vào toàn ký tự được phép, bản gốc phát lý do `400021 ky tu vuot tran 400000`. Mutant vẫn bị tầng sau chặn, nhưng `ca_wp1604_luot5` phát đúng `TinHieuChotCa` vì lý do đổi thành `khong xac dinh duoc ranh gioi khoan`. F3 bên dưới ghi một biểu hiện khác của cùng lớp độ phủ. |

## F1 · P2 · `ranh-gioi-tu-noi` · prompt tính từ nối nằm trong thuật ngữ trích dẫn

`scripts/tl_core/llm_route.py:468`, `:1894`, `:1914`.

`HE_THONG_KHAI_NIEM` yêu cầu lấy từ nối đầu tiên ngoài ngoặc tròn. Bộ so loại thêm từ nối bên trong cụm trích dẫn. Khi thuật ngữ bọc ngoặc kép chứa `gồm` hoặc `bao gồm`, prompt mới chỉ một ranh giới khác với ranh giới mà mã chấp nhận. Đây là đầu vào hợp lệ của §2.1 và §2.3.

```python
from llm_route import lech_nguyen_van, van_ban_truoc_model

vb = "Điều 3.\n1. “Danh mục gồm bản sao” là bộ hồ sơ."
theo_prompt = dict(stt=1, thuat_ngu="“Danh mục", tu_noi="gồm",
                   dinh_nghia="bản sao” là bộ hồ sơ.")
theo_nguon = dict(stt=1, thuat_ngu="Danh mục gồm bản sao", tu_noi="là",
                  dinh_nghia="bộ hồ sơ.")
print(van_ban_truoc_model(vb)[1])
print(lech_nguyen_van([theo_prompt], vb), lech_nguyen_van([theo_nguon], vb))
```

Kết quả `None`, `[1]` và `[]`. Chạy qua handler bằng stub trên TXT, DOCX đánh số tự động và đường số hiệu có fixture trích xuất. Phản hồi theo ranh giới prompt cho rc 5, một lượt stub, `[1]`. Phản hồi theo ranh giới nguồn cho rc 0, một lượt stub, `[]`. Thay `gồm` bằng `bao gồm` và đổi nháy cong sang nháy thẳng cho cùng kết quả.

**Đề xuất sửa.** Nêu rõ trong prompt phải bỏ qua token trong cả ngoặc tròn và cụm trích dẫn khi chọn từ nối. Thêm ca tích hợp có từ nối mới nằm trong thuật ngữ trích dẫn, đối chiếu ranh giới mà prompt yêu cầu với ranh giới verifier chấp nhận.

## F2 · P2 · `cat-nham-tu-dau-dinh-nghia` · mất chữ có thật ở đầu định nghĩa

`scripts/tl_core/llm_route.py:492`, `:503`, `:2286`.

`chuan_hoa_khai_niem` cắt mọi tiền tố khớp `tu_noi` không phân biệt hoa thường trước khi so nguồn. Quy tắc dùng để bỏ từ nối lặp cũng cắt chữ đầu của một định nghĩa được chép đúng.

```python
from llm_route import chuan_hoa_khai_niem, lech_nguyen_van

vb = "Điều 3.\n1. Tên tiết mục là Là ai?"
exact = dict(stt=1, thuat_ngu="Tên tiết mục", dinh_nghia="Là ai?")
normalized = chuan_hoa_khai_niem([dict(exact)])
print(lech_nguyen_van([exact], vb), normalized[0]["dinh_nghia"],
      lech_nguyen_van(normalized, vb))
```

Kết quả `[]`, `ai?`, `[1]`. Cùng ba đường CLI với stub trả bản chép đúng, base rc 0 và `[]`, còn HEAD rc 5 và `[1]`. Mỗi lần đều vào stub một lượt. Đối chứng stub trả `là Là ai?` đạt trên cả hai cây do bỏ đúng tiền tố dư và giữ lại tên tiết mục.

**Đề xuất sửa.** Thử so định nghĩa đã gộp khoảng trắng với vế phải nguồn trước. Chỉ dùng ứng viên bỏ tiền tố cùng từ nối khi bản nguyên vẹn lệch và ứng viên đã bỏ khớp nguồn. Khóa bằng cặp bản chép đúng và bản dính từ nối thừa.

## F3 · P3 · `dot-bien-khong-do-dung-chot` · bộ test để lọt đột biến thu hẹp khoảng trắng của `bao gồm`

`scripts/tl_core/llm_route.py:555`, `scripts/tl_core/llm_route_test.py:2425`, `:2673`.

§2.1 cho phép khoảng trắng bất kỳ giữa hai tiếng. Đột biến đang đăng ký đổi `bao\s+gồm` thành `bao gồm` và bị ca NBSP bắt. Đột biến hẹp hơn dưới đây giữ cả dấu cách và NBSP, nhưng làm bộ so chuyển sang `gồm` khi gặp tab. Toàn bộ 68 ca gốc, gồm 4 ca WP1604, vẫn qua trên mutant.

```diff
-|bao\s+gồm|gồm)
+|bao[ \u00a0]+gồm|gồm)
```

Với `"Điều 3.\n1. Hồ sơ bao\tgồm tài liệu."`, tiền kiểm qua trên cả hai bản. Bảng ghi kết quả phép so.

| Khai `thuat_ngu` · `tu_noi` · `dinh_nghia` | HEAD | Mutant |
|---|---|---|
| `Hồ sơ` · `bao gồm` · `tài liệu.` | `[]` | `[1]` |
| `Hồ sơ bao` · `gồm` · `tài liệu.` | `[1]` | `[]` |

**Đề xuất sửa.** Thêm cặp đối chứng tab vào `ca_wp1604_tu_noi` và đăng ký đột biến giữ NBSP nhưng bỏ tab. Assertion yêu cầu bộ kết quả `([], [1])` đã qua trên HEAD và phát `TinHieuChotCa` với `([1], [])` trên mutant.

## Lịch sử lớp còn mở

| Lớp | Mức cao nhất · biểu hiện | Nguồn | Phép đo để đóng |
|---|---|---|---|
| `ranh-gioi-tu-noi` | P2 · F1 | Lượt 1 F1, `dd40fa0` và lượt 3 F1, `f8f0ad6`. Biểu hiện lần này nằm ở prompt. | Cùng đầu vào trích dẫn, lấy nhất quán ranh giới trong prompt và verifier. |
| `cat-nham-tu-dau-dinh-nghia` | P2 · F2 | Lượt này. | Bản chép đúng và bản lặp từ nối đều giữ nguyên nội dung thật. |
| `dot-bien-khong-do-dung-chot` | P3 · F3 | Lượt 1 F5, `dd40fa0` và lượt 6 F3, `3c09bbd`. Phép đo ngân sách đã đóng. | Ca tab phân biệt cách tách đúng và sai, mutant phát đúng `TinHieuChotCa`. |

## Bằng chứng thực thi

Scratch `/tmp/wp1604-review.4LOO1cBg/` chứa script, log, diff và hai bản sao chạy gate. Bộ kiểm offline của scratch xác nhận socket IPv4 và IPv6 trả `EPERM`, sau đó thực thi các probe và gate. Biên suy luận dùng stub. Ca selector phụ lục chạy `tl.extract_dieu` trên fixture địa phương. Ba đường CLI được đo ở handler thật với TXT, DOCX tạo trong scratch và lát văn bản cấp cho đường số hiệu.

| Trạng thái | Lệnh | Rc và bằng chứng dương |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, **68/68 ca**, **353/353 đột biến**. |
| `passed` | `python -B <scratch>/mutations.py` | 0, **58/58** đột biến tên `wp1604_*` phát đúng `TinHieuChotCa` tại ca đích. Mutant tab riêng sống qua 68/68 ca và đảo cặp kết quả của F3. |
| `passed` | `python -B <scratch>/probe.py <scratch>/probe-head head`, lặp trên base với `<scratch>/probe-base base` | 0 từng lần. Stub của handler cho kết quả đã ghi ở F1–F2 và bảng đối chiếu. |
| `passed` | `python -B <scratch>/isolated-selftests.py` | 0, 2/2 hàm test gốc `r1604_*` trả `True` khi gọi riêng. |
| `passed` | `git diff --check <base> HEAD` và `git diff --check <head-lượt-6> HEAD` | 0 từng lần. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20/20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B` gọi `loi_ruff_ci()` bằng `runpy.run_path(".claude/dev/ci_dang_ky_test.py")` | 0, `RUFF_CONTRACT 3 []`. |
| `passed` | `python -m ruff check --no-cache --select F scripts/tl_core/llm_route.py scripts/tl_core/llm_route_test.py` | 0, Ruff 0.15.15, không chẩn đoán. |
| `failed` lint gốc, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | Rc 1 trên cả base và HEAD, cùng 12 chẩn đoán sau khi bỏ tiền tố đường dẫn, delta 0. |
| `failed` | `python scripts/tl.py --selftest` | HEAD rc 1, **1776/1792**, base rc 1, **1774/1790**. Đối chiếu 16 dòng `[FAIL]` bằng `diff -u` trả rc 0, tên ca lỗi giống nhau. Log HEAD ghi cả hai ca `r1604_*` đạt. |
| `skipped` | Gate địa phương trong bảng | 0 gate báo bỏ qua. |
| `not_run` | GitHub CI, Windows native, LIVE, model thật, quét lại 558 văn bản nền | Review offline. |
| `not_measured` | Remote head sau freeze, rc cuối và băm stdout của launcher, model và effort phục vụ | Metadata launcher còn ở trạng thái đang chạy khi đọc. |

Chạy lại probe từ checkout tương ứng với `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH="$PWD/scripts:$PWD/scripts/tl_core"`, `TMPDIR=<scratch>/tmp` và tiền tố `python -B <scratch>/offline.py`. Bộ selftest đầy đủ và các gate khác chạy trên bản sao scratch có cấu hình `core.abbrev=7`. Tree bản sao HEAD khớp checkout review. Tree base là `23a2ac6ad30e16acd36058367738ada9244782b5`.

Bảng ghi băm SHA-256 của các hiện vật chính.

| Tệp trong scratch | SHA-256 |
|---|---|
| `from-base.diff` | `1cf030e0fdbe51c3f24cf03c438d4a8419781982ea8e66daee6fa936341d3fa9` |
| `from-luot6.diff` | `0fa1ed1aa2d7b3faef528349fe8ad9f0d96ed2d284a9a4f0a3d8dbf90b5e9a74` |
| `llm_route_test.log` | `10525c7ad523a5582b0ca4d4ba0e14dfe52edc7520c8ef4a3a4c1b22409f470a` |
| `mutations.log` | `7669271055181d6a9758946141773cffd4b3a41785b88b1a3b6476fb136e1ef7` |
| `head-probe.log` | `053a8f87f88623d0876b2009cf87d59a15be8e02e2f3ad9d3f55631c55926c17` |
| `base-probe.log` | `fc00c41105bf643909ff2bc3ada426bd315a45356fa0990479e7705e530f9b81` |
| `head-selftest.log` | `579b73842207d8b958af73d91a7eb38964e94bbe817979b9619960065a95d87c` |
| `base-selftest.log` | `ebf3e2f59db643e9a8b75bdfa3ee59ea30ca9569628365c08638aec1e878b93c` |

HEAD, tree, tracked diff, index và danh sách untracked/ignored được đối chiếu ở đầu và cuối. Thư mục ignored `.codex/` có sẵn và không có tệp ở hai mốc. Delta quan sát được của checkout là `.review/VERDICT.md`. Đối chiếu này giới hạn ở hai mốc chụp.

## Tổng kết finding

| Mức | Số finding |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 2 |
| P3 | 1 |
| **Tổng** | **3** |

## Trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Bộ so và tiền kiểm chặn hai token ngoài ngoặc trên các mẫu `gồm … là`, `gồm …: Là` và `bao gồm …,là`. Token trong ngoặc tròn hoặc cụm trích dẫn được bỏ qua theo §2.1. Dạng `,gồm:`, `: Là` và `bao\tgồm` đạt với phản hồi đúng trên HEAD. Dạng `Là` hoa thiếu dấu hai chấm bị chặn. Đường thô vẫn chặn nhãn `a.` nội dòng sau từ nối mới hoặc sau `là:`.
- `_thuat_ngu_nhan` chỉ thêm ruột cho các mẫu một cặp nháy thẳng hoặc cong bọc trọn thuật ngữ. Mẫu nhiều cụm, cặp trộn kiểu, ruột trắng, ruột có nháy kép và mẫu có chữ ngoài cặp đều chỉ nhận nguyên thuật ngữ.
- Thân NFD đi tới prompt dưới dạng NFC và phép so đạt với phản hồi NFC trên TXT, DOCX và đường số hiệu dùng lát trích xuất giả. Quét Unicode 15.1.0 cho năm ánh xạ một ký tự vào danh sách cho phép, gồm U+037E → `;`, U+0387 → `·`, U+1FEF → U+0060, U+212A → `K` và U+212B → `Å`. Không thấy ánh xạ một ký tự thành ngoặc, hai chấm, phẩy, chữ số hoặc dấu kết khoản thô. Với U+037E, NFC đưa dấu chấm phẩy giống nhau vào prompt và phép so. Ca có hai token quanh dấu ấy vẫn bị chặn.
- Chốt trước model chặn vế chỉ có dấu câu, dấu tổ hợp không ghép được và nháy U+2019 đứng rời. Nháy U+2019 nằm giữa hai chữ trong thân và chữ điểm là giá trị thập phân vẫn qua. Đột biến bỏ riêng ngân sách bị ca đích bắt bằng lý do chặn đã thay đổi.
