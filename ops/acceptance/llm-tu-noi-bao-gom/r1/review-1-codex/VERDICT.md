VERDICT: REQUEST_CHANGES
Reviewed commit: dd40fa04aff7cb59e045c289c06d15746eee4a9a

# Review offline Packet #1604 · r1/g1 · lượt 1/10

- Base `24d624aa0e043119f8998031c6e70a76e8274b28`, tree `d0df79e7506d5c2fc221b3220ec5269eff91eb84`. Checkout detached của `ducthangho/tra-luat`. Cả 8 đường dẫn trong diff thuộc write set đã xác minh hash. Review Class `sensitive`.
- SHA-256 spec `cb05f5f44fd4d9d14243b3ee77d91ef98f81ad861d6ac7dd738a5a3d4990f5b8` khớp lease. SHA-256 prompt `e7cf38ffc7ef020bc03b575e58072cd7a198d8cbf100333618e8da3bd6433d41` khớp checkpoint.
- Run `95773f68933b4332935239bae0cb1f22`, `openai_codex / codex_cli / machine` theo hồ sơ launcher. Executor Claude Code theo lease. Codex CLI 0.172.0. Model và effort reviewer `KHONG_DO_DUOC` từ hồ sơ launcher đang chạy. Sandbox `workspace-write`, Linux x86-64, Python 3.13.18, Unicode 15.1.0, `core.abbrev=7`.
- Phản chứng dùng fixture tổng hợp và stub cục bộ cho model và extract. Checkout được kiểm HEAD, index, tracked, untracked và đường dẫn ignored ở đầu và cuối lượt. Phép kiểm ghi nhận trạng thái tại hai mốc.

## F1 · P1 · `ranh-gioi-tu-noi`

`scripts/tl_core/llm_route.py:1899`, `:1954`, `:617`. Bộ quét nhận `bao gồm` và `gồm` bên trong thuật ngữ chưa bọc ngoặc, kể cả khi chúng thuộc cụm phủ định `không bao gồm` hoặc `không gồm`. Phép so xác nhận luôn ranh giới bị cắt.

Với mỗi `t` trong `("bao gồm", "gồm")`, tạo `body = f"Hồ sơ không {t} bản sao là hồ sơ gốc."` và `reply = item("Hồ sơ không", t, "bản sao là hồ sơ gốc.")`. Hàm tái hiện bên dưới cho `cli("Điều 3.\n1. " + body, reply)` và `cli(doc(body), reply, dieu="3")` cùng trả `rc=0`, gọi stub một lần và có `lech_nguyen_van=[]`. Truyền thuật ngữ đầy đủ `f"Hồ sơ không {t} bản sao"` và định nghĩa `"hồ sơ gốc."` cho `lech_nguyen_van` trên cùng văn bản thô thì head trả `[1]`. Base trả `[1]` cho bản cắt cụt và `[]` cho thuật ngữ đầy đủ.

Với `body="Nhóm gồm a. Hồ sơ là tài liệu."`, `_mo_dau_nhieu_ve(body)` chuyển từ `True` ở base sang `False` ở head vì phép kiểm dừng tại `gồm`, trước dấu chấm trong `a.`. Base từ chối phân khoản. Head cho `rc=0` và `lech_nguyen_van=[]` với `cli("Điều 3.\n1. " + body, item("Nhóm", "gồm", "a. Hồ sơ là tài liệu."))`.

Đề xuất loại ứng viên thuộc cụm phủ định khi tìm từ nối định nghĩa và giữ chốt nhãn thô khi ranh giới đầu khoản còn mơ hồ. Đóng lớp bằng hai phản chứng trên, cùng đối chứng dương có `gồm` đứng trước một chữ `là` thuộc định nghĩa. Giữ thứ tự sớm nhất giữa các từ nối định nghĩa hợp lệ.

## F2 · P1 · `so-dieu-truoc-nfc`

`scripts/tl_core/ops_misc.py:3071`, `:3078`, `:3105`. Đường `.txt` đọc số Điều trên tiêu đề trước NFC. Bộ phân khoản nhận diện cùng tiêu đề sau NFC. JSON có thể gắn số Điều 4 cho nội dung Điều 3 đã qua phép so.

Dùng `s = unicodedata.normalize("NFD", "Điều 3. Giải thích từ ngữ\n1. Hồ sơ là tài liệu.")` và `reply = item("Hồ sơ", "là", "tài liệu.")`. `cli(s, reply, dieu="4")` trả `rc=0`, stub thấy `Điều 3` trong prompt, JSON ghi `dieu="4"` và `lech_nguyen_van=[]`. Bỏ `dieu` thì JSON ghi `dieu=null`. Cùng nội dung ở NFC trả `rc=2` khi khai `dieu="4"`, gọi stub 0 lần. DOCX có tiêu đề NFD cũng từ chối `dieu="4"` trước stub.

Đề xuất NFC sau khi giải mã và đo ngân sách nguồn thô, trước khi đọc metadata Điều. Dùng cùng chuỗi chuẩn hoá cho metadata, prompt và phép so. Bổ sung cả ca tự lấy số Điều và ca từ chối số Điều lệch.

## F3 · P2 · `tu-noi-rong-thanh-mac-dinh`

`scripts/tl_core/llm_route.py:493`, `:1959`. Cả chuẩn hoá và phép so dùng `get("tu_noi") or "là"`. Giá trị được khai tường minh là chuỗi rỗng qua schema rồi thành `"là"` dù §2 chỉ cấp mặc định khi trường vắng.

Dùng `s="Điều 3.\n1. Hồ sơ là tài liệu."` và `k=item("Hồ sơ", "", "tài liệu.")`. `lr.lech_nguyen_van([k], s)` trả `[]` và `cli(s, k)` trả `rc=0`, xuất `tu_noi="là"`. Đối chứng `tu_noi=" "` cho `[1]`. Xoá hẳn trường cho `[]` đúng theo quyết định tương thích.

Đề xuất chỉ áp dụng mặc định khi vắng khoá và dùng cùng quy tắc ở hai nơi. Đo riêng chuỗi rỗng và trường vắng trên cùng nguồn `là`.

## F4 · P2 · `tien-kiem-tu-noi-thieu-ve`

`scripts/tl_core/llm_route.py:1927`, `:1960` và `scripts/tl_core/ops_misc.py:3137`. Tiền kiểm chỉ cần một token khớp regex, kể cả khi token không nối được hai vế. Phép so có thể xác định khoản chắc chắn lệch vì một vế rỗng trước khi gọi model.

- `cli("Điều 3.\n1. là tài liệu.", item("", "là", "tài liệu."))` trả `rc=5`, `lech_nguyen_van=[1]` và gọi stub một lần.
- `cli(doc("Hồ sơ gồm:"), item("Hồ sơ", "gồm", "tài liệu."), dieu="3")` cho cùng kết quả. Bỏ dấu hai chấm cũng tái hiện. `khoan_khong_tu_noi([(1, body)])` trả `[]` với cả ba thân khoản trên.
- Đối chứng `cli(doc("Hồ sơ bao gồm:", child="tài liệu."), item("Hồ sơ", "bao gồm", "a) tài liệu."), dieu="3")` cho `rc=0` và `lech_nguyen_van=[]` vì điểm cung cấp vế phải.

Đề xuất dùng cùng phép xác định hai vế cho tiền kiểm và đối chiếu. Tìm match trong phần đầu, kiểm vế phải trên toàn văn khoản để giữ ca DOCX có điểm. Đo cả hai kiểu thiếu vế với `rc=2` và 0 lần gọi stub.

## F5 · P3 · `dot-bien-khong-do-dung-chot`

`scripts/tl_core/llm_route_test.py:2425`, `:2497`, `:2522`, `:2564`, `:2572`. Chạy riêng 29 đột biến #1604 đã đăng ký đều bắt được `TinHieuChotCa` từ ca đích. Một đột biến chết do điều kiện khác và các đột biến hẹp dưới đây còn sống.

| Phép đo trên bản tạm | Kết quả quan sát |
|---|---|
| Đột biến đăng ký `wp1604_ngoac_ruot_rong` bỏ `ruot.strip() and` | `TinHieuChotCa("hai cum trich dan khong duoc bo ngoac ngoai")`. Khi kiểu ngoặc ngoài đang thử không khớp, đột biến vẫn thêm chuỗi rỗng và chết ở kiểm hai cụm trước khi tới kiểm ruột rỗng. |
| Thay `if ruot.strip() and not any` bằng `if ruot and not any` | `ca_wp1604_lop_quet` vẫn đạt. Với `_thuat_ngu_nhan("“ ”")`, head trả `{"“ ”"}`, bản đột biến thêm `""`. |
| Chỉ giữ `ln[i + 1].isalpha()` trong cặp điều kiện của `_nhay_lung` | `ca_wp1604_lop_quet` vẫn đạt. Với `Điều 3.\n1. Hồ sơ là ’tài liệu.`, head trả `tach_khoan=None`, bản đột biến nhận khoản. Đột biến đăng ký hiện chỉ bỏ điều kiện bên phải. |
| Ưu tiên `là` ngoài ngoặc trước vòng quét thường, khi chưa có dấu hai chấm ngoài ngoặc phía trước | Cả 66 ca thường vẫn đạt. Với `Hồ sơ gồm tài liệu là bản chính.`, head chọn `gồm`, bản đột biến chọn `là`. |
| Bỏ `.lower()` ở biến `tu` trong `chuan_hoa_khai_niem` | Cả 66 ca thường vẫn đạt. Với phản hồi `tu_noi="BAO GỒM"`, head xuất `"bao gồm"`, bản đột biến giữ `"BAO GỒM"`. |

Tái hiện bằng cách thay đúng neo trong bản tạm của `llm_route.py`, nạp qua `llm_route_test.nap(path)` rồi gọi ca đích hoặc `chay_ca(m, CA)`. Với phép ưu tiên sai, chèn khối này sau dòng dựng `vi_tri_la` trong `_tu_noi`.

```python
ngoai = {i for i, _, trong in _quet(dau) if not trong}
for i, match in vi_tri_la.items():
    if i in ngoai and match.group("tu") in ("là", "Là") and not any(
        c == ":" and j in ngoai for j, c in enumerate(dau[:i])
    ):
        return match
```

Đề xuất neo đột biến ruột rỗng vào cặp ngoặc ngoài khớp thật và thêm assertion cho ruột toàn khoảng trắng. Đo hai phía của nháy lửng, thứ tự với từ nối mới đứng trước `là` ngoài ngoặc, và chuẩn hoá từ nối viết hoa do model khai.

Hai chốt CLI §2.7 đã có phép đo tích hợp. Chạy trực tiếp hàm ca `r1604_llm_khai_niem_tu_noi_va_chot_truoc_model` trên head trả `True`. Bỏ lần lượt từng chốt trong bản tạm thì đúng fixture đổi từ `rc=2` sang `rc=5` và ca trả `False`. Với đột biến ranh giới, truyền danh sách rỗng cho chốt kế để phép đo tới stub. Ca tích hợp báo boolean, chưa có đột biến CLI đăng ký trong harness để bắt `TinHieuChotCa` theo §4.

## Hàm tái hiện CLI cho F1–F4

Chạy từ gốc checkout bằng `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts:scripts/tl_core python -B`. Các fixture đi vào thư mục tạm.

```python
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import json
import unicodedata
import tl
import llm_route_test as tests

lr = tl._tl_core_import("llm_route")

def item(term, connector, definition):
    return dict(stt=1, thuat_ngu=term, tu_noi=connector, dinh_nghia=definition)

def doc(body, header="Điều 3.", child=None):
    parts = [tests.p_docx(header), tests.p_docx(body, 1)]
    if child is not None:
        parts.append(tests.p_docx(child, 1, 1))
    return tests.lam_docx(*parts)

def cli(source, reply, dieu=None):
    calls, out, err = [], StringIO(), StringIO()
    def fake(_system, prompt, _schema, model, _env):
        calls.append(prompt)
        return dict(duong="sub", nguon_key=None, model=model,
                    data={"khai_niem": [dict(reply)]},
                    usage=dict(input=1, output=1, cache_doc=0, cache_ghi=0),
                    usd_uoc_tinh=0.0)
    with TemporaryDirectory() as directory:
        path = Path(directory) / ("in.docx" if isinstance(source, bytes) else "in.txt")
        path.write_bytes(source if isinstance(source, bytes) else source.encode("utf-8"))
        ns = SimpleNamespace(tep=str(path), dieu=dieu, sohieu=None, thu_tu="sub",
                             model="claude-haiku-5-5", out=None, nhat_ky=None, json=True)
        with patch.object(lr, "duong_sub", fake), redirect_stdout(out), redirect_stderr(err):
            rc = tl.cmd_llm_khai_niem(ns)
    return rc, calls, json.loads(out.getvalue() or "{}"), err.getvalue()
```

## Bằng chứng cổng

Các cổng bằng `scripts/tl.py` chạy trên bản sao cục bộ neo cùng head/tree. Kết quả đột biến và log ghi ngoài checkout đang review.

| Trạng thái | Lệnh | RC và bằng chứng |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, 66/66 ca, 324/324 đột biến có tín hiệu từ ca đích. F5 ghi kết quả đo lý do. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp và `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 60 tác vụ. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, `layers_skipped={}`. |
| `passed` | `loi_ruff_ci()` từ `.claude/dev/ci_dang_ky_test.py` | 0, `RUFF_CONTRACT 3 []`. |
| `failed` bare lint, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` và cùng phép đo qua stdin với blob base và `--stdin-filename scripts/tl.py` | Ruff 0.15.15. Head 1, base 1. 12 lỗi F cùng mã, thông báo và vị trí. Delta 0. |
| `failed` | `python scripts/tl.py --selftest` | Head 1, 1775/1791 ca. Ca `r1604_llm_khai_niem_tu_noi_va_chot_truoc_model` đạt. Base 1, 1774/1790 ca. Danh sách 16 ca FAIL giống hệt giữa hai OID. |
| `not_run` | GitHub CI và Windows native | Review offline Linux. |

SHA-256 log bộ test chuyên biệt `d35bd362928e4c4541abe89be7cb317d691fe9f855e320876085e49526d0f9ea`. SHA-256 diff `dab52108d66a60fd256602fdf08b38ba09d5749eca3199e75183c05b41fdb1d6`.

Log selftest head SHA-256 `5419bbbe3425cfb6e86cf3c580ccb5406ed2cb937a9a09f794fef13bfc94bd87`. Log base SHA-256 `c298af48f0fec89965538977450b010aa22bded4ed16412c637dd639821dc285`. So hai danh sách dòng `[FAIL]` bằng `diff -u` trả 0. Chúng gồm tám ca `r973_bootstrap_*`, hai ca `r226_nguong_l2_troi_theo_abbrev_va_ci_ghim` và `r268_l2_trichotomy_theo_trang_thai_object`, năm ca `wp433_*` và ca `wp727_tl_gws_refresh`. Trạng thái `failed` của selftest giữ nguyên ở cả hai mốc. Các nhánh fixture chỉ chạy trên Windows được báo bỏ qua trong log Linux.

Log thô, script phản chứng và numstat nằm ngoài checkout tại `/tmp/wp1604-review.MA55Qb/`. Readback checkout cuối lượt chỉ thấy hiện vật mới `.review/VERDICT.md` và mục ignored `.codex/` đã có từ đầu. Diff và index của tệp tracked rỗng.

## Tổng kết finding

| Mức | Số finding | Lớp mở |
|---|---:|---|
| P0 | 0 | |
| P1 | 2 | `ranh-gioi-tu-noi`, `so-dieu-truoc-nfc` |
| P2 | 2 | `tu-noi-rong-thanh-mac-dinh`, `tien-kiem-tu-noi-thieu-ve` |
| P3 | 1 | `dot-bien-khong-do-dung-chot` |
| **Tổng** | **5** | **5 lớp** |

## Các trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Từ nối trong ngoặc tròn, ngoặc kép cong và ngoặc kép thẳng không tranh vị trí với từ nối cấp khoản. Đã đo `X: Là`, `X: bao gồm:`, `X, gồm:`, `X Là`, `X, Là` và dấu hai chấm không mở từ nối.
- Với thuật ngữ bọc trọn, ruột khác rỗng được nhận nguyên cụm. Hai cụm trích dẫn, ngoặc một nửa, ngoặc không bọc trọn và ruột rỗng giữ nguyên trên head.
- Văn bản NFC vào stub khớp văn bản so ở cả `.txt`, `.docx` và đường số hiệu với extract giả. DOCX có điểm giữ xuống dòng. Quét toàn bộ mã điểm đơn Unicode 15.1.0 thấy năm ánh xạ NFC từ ngoài vào danh sách: `U+037E → ;`, `U+0387 → ·`, `U+1FEF → U+0060`, `U+212A → K`, `U+212B → Å`. Không có ánh xạ đơn ký tự nào thành chữ số, ngoặc, dấu hai chấm hoặc dấu phẩy. Chữ số toàn chiều rộng, số khoanh tròn và các dấu câu tương thích đã thử vẫn bị chặn sau NFC.
- Nguồn thô có điểm, DOCX chỉ có từ nối ở điểm, và nguồn số hiệu có khoản `được tính bằng` trả `rc=2` với 0 lần gọi stub. Ca hồi quy ba kết quả đã lưu của Điều 3 Luật 134/2025/QH15 thuộc bộ test chuyên biệt đã đạt.
