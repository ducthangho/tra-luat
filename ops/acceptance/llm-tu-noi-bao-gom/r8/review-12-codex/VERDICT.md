VERDICT: REQUEST_CHANGES
Reviewed commit: 95b463e3e7d285a59f4433056d82b42104c058be

# Packet #1604 r8/g1 · lượt 11 · lời gọi 12/12

- Kho `ducthangho/tra-luat`, checkout detached, tree `e979400482e8e333b563636f6de8ce28ad0762ad`. Nền `24d624aa0e043119f8998031c6e70a76e8274b28`, tree `23a2ac6ad30e16acd36058367738ada9244782b5`, là tổ tiên của head. Diff vá đối chiếu với `d679de4fabf7b0b5e10be8a687a09a34128fa953`.
- SHA-256 đặc tả r8 `e4af07713f6b5ca69cf07e4640bbf55af29c5993c8fc964afdb86c28d1beb3af` khớp lease r8/g1, hạn `2026-12-04T06:55:00Z`. Cả 55 đường dẫn thay đổi nằm trong 159 đường dẫn được cấp, băm write set `8dc54949179072c3f48a4d1348fcd89544aae25089e2a09b546f7725a3dea107`. Review Class `sensitive`.
- Reviewer `openai_codex / codex_cli / machine` theo launcher run `e859824b12a44100a2080e012076d7ce`. SHA-256 prompt `9d3f5838d308dca85628e0f95bb3dbeae81af4ed4fa460774c1d078a50dbf8ec` khớp run. Executor `claude / claude_code / machine/local` theo lease. Linux 6.18.44, Python 3.13.18, Unicode 15.1.0, Git 2.43.0, Codex CLI 0.172.0, sandbox `workspace-write`. Model và effort phục vụ `KHONG_DO_DUOC` trong metadata quan sát được.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 10 tại `d679de4fabf7b0b5e10be8a687a09a34128fa953` | Kết quả tự đo trên r8 |
|---|---|
| F1 · `tien-kiem-tu-noi-thieu-ve` | **VÁ HỜ.** DOCX cấp khoản với `(1.1.2)`, `(1.2.3.4)`, `(-1.1.2)` qua cả ba từ nối đổi từ rc 0, một lượt stub, `[]` sang rc 2, không gọi stub. Mười đối chứng số vẫn đạt trên DOCX qua cả ba từ nối. Đường TXT và số hiệu giữ nguyên giới hạn đầu dòng của đường thô, chặn trước stub cả hai nhóm. Ngoại lệ số r8 đã thu hẹp đúng một dấu thập phân. Nhãn nhiều cấp thiếu dấu kết vẫn lọt ở bước nhận diện nhãn, xem F1 lượt này. |
| F2 · `ranh-gioi-tu-noi` | **VÁ SINH LỖI MỚI.** Chín phép đo tách sai của lượt trước với `)bao gồm`, `;bao gồm`, `”bao gồm` đổi từ rc 0, một lượt stub, `[]` sang rc 2, không gọi stub. `,bao gồm`, `:bao gồm`, `(mẫu bao) gồm` và `bao, gồm` đều vẫn rc 0, `[]` trên cả ba đường. Điều kiện mới chặn nhầm một `gồm` độc lập khi ngay trước đó là tên kết bằng `O’bao` hoặc `Bao`, xem F2 lượt này. |
| F3 · `dot-bien-khong-do-dung-chot` | **ĐÃ VÁ THẬT.** `wp1604_l10_phay_lien` phát `TinHieuChotCa` tại `ca_wp1604_luot9` với thông báo `',bao gom' viet lien phai la tu noi ghep`. Với `Dữ liệu số,bao gồm: tài liệu.`, head cho cặp `([], [1])` khi so bản khai đúng và bản tách sai. Mutant cho `([1], [1])` vì chốt hậu tố còn hoạt động. Qua từng handler, head trả rc 0 cho bản đúng và rc 5 cho bản sai. Mutant trả rc 2 trước stub cho cả hai. |

## F1 · P2 · `tien-kiem-tu-noi-thieu-ve` · nhãn nhiều cấp thiếu dấu kết vẫn được tính là thuật ngữ DOCX

Với `1.1.2`, `_RE_GIA_TRI_SO` đã trả về không khớp theo §2.9, nhưng `_RE_DIEM` chỉ khớp tiền tố `1.1.`. `_chi_nhan` bỏ match chưa phủ hết vế trái, sau đó `_hai_ve` dùng chữ số của nhãn làm bằng chứng có nội dung. `1.1.2` là nhãn mà chính `_nhan` sinh được từ `%1.%2.%3`; `1.2.3.4` và `1-1-2` lặp lại kết quả. Mẫu nằm ở vế trái của **khoản**, với vế phải có chữ, nên nằm trong §2.7 và §2.9. Vị trí nợ §3 là chữ của điểm con tự động chỉ có thêm dấu câu. [Ngữ pháp nhãn](../scripts/tl_core/llm_route.py#L538) · [Bộ sinh nhãn](../scripts/tl_core/llm_route.py#L1163) · [`_chi_nhan` và `_hai_ve`](../scripts/tl_core/llm_route.py#L1964)

Chạy `PYTHONPATH=scripts/tl_core python -B` từ gốc checkout với đoạn sau.

```python
from llm_route import _chi_nhan, _nhan, doc_dieu_cau_truc, lech_nguyen_van, van_ban_truoc_model
from llm_route_test import lam_docx, p_docx

muc = {0: ("decimal", "%1.", 1), 1: ("decimal", "%1.%2.", 1),
       2: ("decimal", "%1.%2.%3", 1)}
nhan = _nhan(muc, 2, [1, 1, 2])
for tu in ("là", "gồm", "bao gồm"):
    vb, khoan = doc_dieu_cau_truc(
        lam_docx(p_docx("Điều 3."), p_docx(f"{nhan} {tu} tài liệu.", 1)), 3)
    kn = [dict(stt=1, thuat_ngu=nhan, tu_noi=tu, dinh_nghia="tài liệu.")]
    print(nhan, _chi_nhan(nhan), van_ban_truoc_model(vb, khoan)[1], lech_nguyen_van(kn, vb, khoan))
```

Kết quả `1.1.2 False None []` ba lần. Handler DOCX trả rc 0, gọi stub một lần và ghi `--out` cho mỗi từ nối. Nền nhận với `là`, nhưng trả rc 5, `[1]` với hai từ nối mới trên cả ba dạng nhãn. Hai đường thô trên head trả rc 2 trước stub vì đầu dòng số nằm ngoài miền cho phép. Đối chứng DOCX dùng `1.1.2.` hoặc `(1.1.2)` trả rc 2, 0 lượt stub. `1.5` và `(-1.5)` vẫn đạt.

**Đề xuất sửa.** Sau ngoại lệ giá trị số, nhận diện toàn span của nhãn nhiều cấp có dấu phân cấp và thiếu dấu kết ở vế trái. Áp ở `_chi_nhan` để giữ nguyên bộ phân đoạn thô. Bản thử trong bộ nhớ chặn `1.1.2`, `1.2.3.4`, `1-1-2`, `(1.1.2)` trước stub và vẫn nhận cả mười đối chứng số qua ba từ nối. Khóa bằng ca DOCX cấp khoản, kiểm rc, số lượt stub và việc ghi `--out`.

## F2 · P2 · `ranh-gioi-tu-noi` · chốt hậu tố chặn nhầm `gồm` đứng sau tên kết bằng `O’bao` hoặc `Bao`

`_RE_LA` chỉ nhận cụm `bao gồm` viết thường. §2.6 và §2.9 coi U+2019 giữa hai chữ là một phần của từ, như `O’Là`. Tuy nhiên chốt mới dùng `(?<!\w)bao\s+$` với `IGNORECASE`. Nó xem nháy lửng trong `O’bao` là biên từ và xem `Bao` viết hoa như chữ `bao` của cụm. Ở cả hai trường hợp `_RE_LA` chỉ có ứng viên `gồm`, `_dem_ung_vien` trả 1, nhưng `_tu_noi` loại ứng viên đó. [`_RE_LA`](../scripts/tl_core/llm_route.py#L550) · [Chốt hậu tố](../scripts/tl_core/llm_route.py#L1923) · [Phép đếm token](../scripts/tl_core/llm_route.py#L1934)

Chạy `PYTHONPATH=scripts/tl_core python -B` từ gốc checkout với đoạn sau.

```python
from llm_route import _dem_ung_vien, _tu_noi, lech_nguyen_van, van_ban_truoc_model

for ten in ("Danh mục O’bao", "Danh mục Ánh Bao"):
    than = f"{ten} gồm tài liệu."
    vb = f"Điều 3.\n1. {than}"
    kn = [dict(stt=1, thuat_ngu=ten, tu_noi="gồm", dinh_nghia="tài liệu.")]
    print(_dem_ung_vien(than), _tu_noi(than), bool(van_ban_truoc_model(vb)[1]),
          lech_nguyen_van(kn, vb))
```

Head in `1 None True [1]` cho cả hai. TXT, DOCX và số hiệu dùng lát trích xuất giả đều trả rc 2, 0 lượt stub và không ghi `--out`. Cùng đầu vào và phản hồi trên lượt 10 trả rc 0, một lượt stub, `[]`. `D’bao` và `O’Bao` tái hiện hồi quy. Đối chứng `Danh mục xbao gồm tài liệu.` vẫn tách ở `gồm`. Với `Danh mục bao gồm tài liệu.` head tách đúng ở `bao gồm` theo quy tắc từ nối sớm nhất.

**Đề xuất sửa.** Dùng cùng quy tắc chữ hoa và biên từ cho `bao` ở ứng viên ghép và ở chốt hậu tố. Kiểm `_nhay_lung` tại dấu liền trước `bao` để giữ nguyên một từ như `O’bao`. Bản thử chỉ thêm phép kiểm biên này và bỏ `IGNORECASE` ở chốt hậu tố. Qua cả ba handler, bốn tên trên trở lại rc 0, `[]`, ba mẫu cụm dính sau dấu ngoài danh sách vẫn rc 2 trước stub, và bốn đối chứng tách đúng của lượt trước tiếp tục đạt.

## Bảng lớp

| Lớp | Mức cao nhất còn mở và finding | Nguồn | Phép kiểm đóng lớp |
|---|---|---|---|
| `tien-kiem-tu-noi-thieu-ve` | P2 · F1 · nhãn nhiều cấp thiếu dấu kết ở vế trái | Lượt 8 F2 `3a8d0ce1`, lượt 9 F1 `936c94ce`, lượt 10 F1 `d679de4f` | DOCX cấp khoản với nhãn sinh được trong ngữ pháp hỗ trợ, ba từ nối và đối chứng số. Đo tiền kiểm, `lech`, số lượt stub và `--out`. |
| `ranh-gioi-tu-noi` | P2 · F2 · hậu tố nhận nhầm một phần tên hoặc sai kiểu chữ | Lượt 9 F2 `936c94ce`, lượt 10 F2 `d679de4f` | Kiểm biên trước `bao` của cụm ghép và của tên trên ba đường, giữ đối chứng nháy lửng và dấu hợp lệ. |
| `dot-bien-khong-do-dung-chot` | Biểu hiện dấu phẩy viết liền đã đóng | Lượt 10 F3 `d679de4f` | `wp1604_l10_phay_lien` phát `TinHieuChotCa` ở `ca_wp1604_luot9`. |

Có hai lớp mở. Một trong ba lớp mở của lượt trước đã đóng trên head. Lời gọi xác nhận đã dùng đủ 12/12.

## Bằng chứng thực thi

Hiện vật kiểm thử nằm tại `/tmp/wp1604-r11-review.EgIHXV/`. Gate tổng thể chạy trong bản sao scratch ở đúng commit. Các lệnh `tl.py` chạy với `core.abbrev=7` theo cấu hình phiên, và qua `netguard.py` khoá socket IP kế thừa qua tiến trình con. Phép thử handler thay đường model bằng stub và thay lát trích xuất cho số hiệu bằng fixture cục bộ. Bytecode Python được tắt.

| Trạng thái | Lệnh và phạm vi | Rc và bằng chứng dương |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` trên checkout được giao | 0 · **69/69 ca, 366/366 đột biến**. Có ca chạy Điều 3 tám khoản và ba kết quả đã lưu. |
| `passed` | `python -B <scratch>/check.py <checkout> head` và `python -B <scratch>/check.py <checkout_lượt_10> previous` | 0 mỗi cây · `HANDLER_MATRIX_OK`, 268 phép gọi mỗi cây. Ghi rc, số lượt stub, `lech_nguyen_van` và việc ghi `--out`. |
| `passed` | `python -B <scratch>/edge.py <checkout>` và `python -B <scratch>/baseline-probe.py <checkout_nền>` | 0 cả hai · `WORD_LABEL 1.1.2`, `F1_LABEL_PROTOTYPE_OK`, `F2_SUFFIX_PROTOTYPE_OK`, `F3_COMMA_STUB_MATRIX_OK`, `BASELINE_LABEL_MATRIX_OK 9`. Các giá trị trên là kết quả phép đo. Hai phản chứng trên candidate vẫn mở. |
| `passed` | `PYTHONPATH=scripts/tl_core python -B <scratch>/mutants.py` | 0 · 71/71 mutant `wp1604_*` phát `TinHieuChotCa` tại đúng ca đăng ký, gồm cả ba mutant mới của r8. |
| `passed` | `git diff --check <base> HEAD` và `git diff --check <lượt_10> HEAD` | 0 cả hai, đầu ra rỗng. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0 · `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0 · `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` | 0 · `ok=true`, 20/20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0 · `ok=true`, 15/15 kiểm tra. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0 · `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B` nạp `.claude/dev/ci_dang_ky_test.py` bằng `runpy.run_path`, gọi `loi_ruff_ci()` | 0 · `RUFF_CONTRACT 3 []`. |
| `failed` lint gốc, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json` trên `scripts/tl.py` và bốn tệp Python đổi, trên head và nền | Ruff 0.15.15, rc 1 mỗi cây, 4.816 chẩn đoán mỗi cây. `llm_route.py` và `llm_route_test.py` đều 0. So đa tập theo tệp, mã và thông điệp cho delta 0. |
| `failed` | `python scripts/tl.py --selftest` trên head và nền | Rc 1 mỗi cây · head **1776/1792**, nền **1774/1790**. Hai ca `r1604_*` đều `[OK]`. `diff -u` của danh sách 16 dòng `[FAIL]` mỗi cây trả rc 0 và đầu ra rỗng. Tiêu chí N/N còn đỏ trong môi trường này. |
| `skipped` | Gate cục bộ trong bảng | Các phép kiểm trên đều đã chạy. |
| `not_run` | GitHub CI, Windows native, LIVE, model thật, quét lại kho 558 văn bản | Phạm vi review ngoại tuyến với fixture. |
| `not_measured` | Head trên remote sau freeze, model và effort phục vụ, rc cuối và SHA-256 stdout của launcher | Metadata launcher còn `dang_chay` khi lập verdict. |

| Hiện vật | SHA-256 |
|---|---|
| `baseline.diff` | `c6860798d3151762a295f8aa202f180d3127dc6211025e332b3c886380998454` |
| `remediation.diff` | `0ad364540dc7abacd2b3248e422287d33f7022b0f049b457e656402042811dfb` |
| `llm-route.log` | `277aaddd1847ca7f30bc4eb9041a38ecfa693381066219960a3b28e274ca2bf6` |
| `check-head.log` | `ea06a4f312ea181c628d45404046d47216d33d84f46da52aa7929e90d02c3def` |
| `check-previous.log` | `17db754677448329f365f8879a18e4c7d77cd841acb83ca69f858b971827499a` |
| `edge.log` | `2e0daada2a72da6a5ad0a0dc846d3ac2edffe1f0b6f0c3acc1a4cf8c718711b3` |
| `baseline-probe.log` | `d282747a8dda8504157448e38bb71aae9cae629b08061439a202e76cf0531870` |
| `mutants.log` | `59828a5661425ab95fdece94fb72e3dac46f871c2b448f4ed8e9b9bfbd9a898c` |
| `head-selftest.log` | `6a383c3f5d276c15842904688d7fdad83d2cef9e7d715e658325a154b35832b4` |
| `base-selftest.log` | `690f29e766c090f9a4eebcec1ace131550e3bf7e9b5be25e20ae14d1a7c9197a` |

Snapshot đầu/cuối kiểm HEAD/tree, diff tracked, diff index và path untracked/ignored. Thư mục ignored `.codex/` rỗng đã có sẵn. Delta checkout quan sát được là `.review/VERDICT.md`. Các bản sao scratch do selftest tạo thêm dữ liệu ignored của fixture và trạng thái CLI. Hai snapshot phản ánh delta tại thời điểm quan sát.

## Tổng kết finding

| Mức | Số finding |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 2 |
| P3 | 0 |
| **Tổng** | **2** |

## Trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Các ca từ nối thật bị đặt trong ngoặc tròn hoặc ngoặc kép giữ nguyên ranh giới ngoài nhóm. Bản tách bên trong ngoặc kép trả rc 5, `[1]`. Hai token thật ngoài nhóm bị chặn trước stub. Các dạng `: Là`, `,là`, `là:`, `:bao gồm`, `,bao gồm`, tab và NBSP giữa `bao` và `gồm` tách đúng trên ba đường khi đầu vào đủ vế. Đường thô tiếp tục chặn các mẫu nhãn nhiều vế nội dòng sau từ nối mới.
- Một cặp nháy cong hoặc thẳng bọc trọn thuật ngữ nhận đúng ruột. Đổi chữ, bỏ nửa cặp, cắt dấu của hai cụm riêng, hoặc dùng cặp mở/đóng khác kiểu đều không tạo thêm thuật ngữ được nhận.
- Thân NFD và tiêu đề NFD của TXT/DOCX được đưa cho stub ở NFC. Phép so đạt với cùng thân NFC ở cả ba đường và giữ Điều 3. Quét toàn bộ code point trong Unicode 15.1.0 cho đúng năm ánh xạ NFC từ ngoài vào danh sách cho phép gồm U+037E → `;`, U+0387 → `·`, U+1FEF → U+0060, U+212A → `K`, U+212B → `Å`. Chúng không sinh ký tự mở/đóng ngoặc, dấu `:`, dấu `,`, chữ số, xuống dòng hay dấu kết khoản thô. U+037E thành `;` nhất quán trong prompt và phép so. Dấu ghép không tiêu được U+034F vẫn bị chặn.
- Tiền kiểm chặn khoản chỉ có dấu câu ở vế phải và điểm DOCX có thân chỉ chứa `?`. Điểm có chữ vẫn đạt. Mutant bỏ riêng ngân sách bị giết tại lý do vượt trần trên đầu vào toàn ký tự được phép. Hai hình dạng nợ đã được chủ kho phê duyệt ở §3 không tính vào verdict này.
