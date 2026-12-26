VERDICT: REQUEST_CHANGES
Reviewed commit: 05c6f00de860b8d0a7850aa57c0042f3bc6f4620

# Review offline Packet #1604 · r2/g1 · lượt 2/10

- Kho `ducthangho/tra-luat`, checkout detached riêng. Base `24d624aa0e043119f8998031c6e70a76e8274b28`, tree của head `1915c4d3a2af9984d2206ee96a94cc6a6acfcfa8`. Hai commit base và lượt 1 là tổ tiên của head. Cả 13 path thay đổi nằm trong write set 69 path, SHA-256 `cfed34ce0ea8dcb072190ad3823136fbb650fd21926f4091dc9329dd23ecdc20`. Review Class `sensitive`.
- SHA-256 spec `353c9353ef2ebdca5d90a992463cdb9b17e52f5a43e9fbc1eba1dd8a9e0a9e90` khớp lease r2/g1. SHA-256 prompt `553fb3ad27d254c7e40c4e44133f5fe733a345e1b5df22b148aa542975683277` khớp hồ sơ launcher.
- Run `4e154530683b491b89ac741ab1bf6a24`. Reviewer `openai_codex / codex_cli / machine` theo launcher, Codex CLI 0.172.0, họ `openai`. Model và effort phục vụ `KHONG_DO_DUOC` từ hồ sơ đang chạy. Executor theo lease `claude / claude_code / machine/local`, họ `claude`. Sandbox `workspace-write`, Linux x86-64, Python 3.13.18, Unicode 15.1.0, Git `core.abbrev=7`.
- Phản chứng dùng nguồn tổng hợp, stub lời gọi model và I/O đọc nguồn. Phép đo đường số hiệu đi qua bộ đọc DOCX export và `cmd_extract` thật với fixture cục bộ. Các cổng bổ sung chạy trên bản sao cục bộ cùng OID, với syscall kết nối và gửi mạng bị chặn. GitHub CI, nguồn LIVE, model thật và Windows native ở ngoài phép đo.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là verdict lượt 1, SHA `dd40fa04aff7cb59e045c289c06d15746eee4a9a`. Các kết quả dưới đây được chạy lại trên head.

| Finding lượt 1 | Kết quả | Bằng chứng |
|---|---|---|
| F1 · `ranh-gioi-tu-noi` | **VÁ SINH LỖI MỚI** | Hai đầu vào gốc `Hồ sơ không {bao gồm,gồm} bản sao là hồ sơ gốc.` với bản tách sai đều trả rc 5, `[1]`, 1 lần gọi stub trên cả TXT và DOCX. Bản tách đúng được phép so trực tiếp chấp nhận. `Nhóm gồm a. Hồ sơ là tài liệu.` trả rc 2, 0 lần gọi trên đường thô và `_mo_dau_nhieu_ve=True`. Phạm vi mở còn F1 và F3 bên dưới. |
| F2 · `so-dieu-truoc-nfc` | **VÁ HỜ** | TXT đầu đề NFD tự lấy `dieu=3` với rc 0, `lech=[]`. `--dieu 4` bị chặn rc 2, 0 lần gọi cả trên TXT và DOCX NFD. Việc chọn và cắt Điều từ số hiệu vẫn diễn ra trước NFC. |
| F3 · `tu-noi-rong-thanh-mac-dinh` | **ĐÃ VÁ THẬT** | `tu_noi=""` và `" "` cho `[1]` khi so trực tiếp, rc 5 khi chạy CLI và giữ `tu_noi=""` ở JSON. Bỏ trường cho rc 0, `tu_noi="là"` và `[]`. |
| F4 · `tien-kiem-tu-noi-thieu-ve` | **VÁ HỜ** | TXT `là tài liệu.` và DOCX `Hồ sơ gồm:` hoặc `Hồ sơ gồm` đều rc 2, 0 lần gọi. DOCX `Hồ sơ bao gồm:` có điểm thật `a) tài liệu.` đạt rc 0, `[]`. F4 bên dưới đo các vế chỉ chứa dấu câu. |
| F5 · `dot-bien-khong-do-dung-chot` | **VÁ HỜ** | Đột biến ruột trắng chết tại assertion ruột trắng. Bỏ kiểm phía trái của U+2019, ưu tiên `là` và bỏ `.lower()` đều chết đúng assertion mới. Đột biến tích hợp bỏ từng chốt CLI và dời NFC ra sau đọc số Điều làm selftest đích trả `False`. Các biến thể dấu câu và kiểm ranh giới đầu-cuối vẫn có đột biến sống. |

Đóng 1/5 lớp từ lượt 1. F3 bên dưới tách biểu hiện nhãn thô khỏi lớp F1 cũ vì cần sửa ở bộ kiểm đầu dòng. F6 là lớp mới của bản vá r2.

## F1 · P1 · `ranh-gioi-tu-noi`

`scripts/tl_core/llm_route.py:469`, `:554`, `:1909`. Bộ quét dùng hậu tố chữ để đoán phạm vi phủ định. Cách này bỏ sót từ nối nằm trong thuật ngữ dài hơn và loại nhầm từ nối theo sau cụm danh từ kết thúc bằng `không`. Bộ so xác nhận chính ranh giới sai đó.

Dùng `cli(raw(body), item(*reply))` hoặc `cli(doc(body), item(*reply), dieu="3")` với hàm tái hiện ở dưới. Hai nguồn cho cùng kết quả.

| `body` | Bộ ba `reply=(thuật ngữ, từ nối, định nghĩa)` | Quan sát trên head |
|---|---|---|
| `Phương án bao gồm hoặc loại trừ khoản dự phòng là phương án dự toán.` | `("Phương án", "bao gồm", "hoặc loại trừ khoản dự phòng là phương án dự toán.")` | rc 0, 1 lần gọi, `[]`. Vế `bao gồm hoặc loại trừ khoản dự phòng` thuộc tên phương án. |
| `Hồ sơ không chỉ bao gồm bản sao là hồ sơ đầy đủ.` | `("Hồ sơ không chỉ", "bao gồm", "bản sao là hồ sơ đầy đủ.")` | rc 0, 1 lần gọi, `[]`. Base lấy `là`. |
| `Hồ sơ chưa từng gồm phụ lục là hồ sơ rút gọn.` | `("Hồ sơ chưa từng", "gồm", "phụ lục là hồ sơ rút gọn.")` | rc 0, 1 lần gọi, `[]`. |
| `Hồ sơ vận chuyển hàng không gồm giấy phép và vận đơn.` | `("Hồ sơ vận chuyển hàng không", "gồm", "giấy phép và vận đơn.")` | rc 2, 0 lần gọi. `không` thuộc `hàng không`. |
| `Hồ sơ vận chuyển hàng không bao gồm tài liệu là bản chính.` | `("Hồ sơ vận chuyển hàng không bao gồm tài liệu", "là", "bản chính.")` | rc 0, 1 lần gọi, `[]`. `bao gồm` là từ nối cấp khoản và `là` nằm trong vế phải. |
| `Cụm từ chưa bao gồm là cách diễn đạt trong văn bản.` | `("Cụm từ chưa bao gồm", "là", "cách diễn đạt trong văn bản.")` | rc 2, 0 lần gọi. Base tìm `là`. Khi head loại `bao gồm`, `finditer` đã ăn dấu cách cần cho ứng viên `là` kế tiếp. |

Đo thêm `Hồ sơ không, gồm bản sao là hồ sơ gốc.` chọn `là`, còn `Hồ sơ chưa: gồm bản sao là hồ sơ gốc.` dừng tại dấu hai chấm sau khi loại `gồm`. Dấu hai chấm không mở từ nối hợp lệ vẫn bị chặn theo §2.1. Các ca có dấu ngoặc thật quanh thuật ngữ hoặc phụ chú chọn được từ nối ngoài ngoặc.

**Đề xuất sửa.** Tách việc nhận diện ứng viên khỏi việc xác nhận vai trò từ nối tại `_tu_noi`. Giữ dấu phân cách khả dụng để xét ứng viên kế tiếp. Khi có hai cách phân vai hợp lý hoặc ứng viên nằm trong cụm phối hợp/phủ định, cần nhận diện được phạm vi cụm hoặc dừng trước model nếu ranh giới chưa chắc chắn. Đồng bộ hướng dẫn hệ thống với quy tắc dùng trong tiền kiểm, kể cả ngoặc kép và cụm phủ định. Khóa đủ hai chiều với bảng trên và đối chứng `Hồ sơ gồm tài liệu là bản chính.` chọn `gồm`, cùng `Hồ sơ không là tài liệu.` chọn `là`. Tránh mô hình chỉ nối thêm từ vào danh sách phủ định vì dễ loại nhầm danh từ và từ nối hợp lệ.

## F2 · P2 · `so-dieu-truoc-nfc`

`scripts/tl_core/ops_misc.py:3098`, `:3107`, `scripts/tl_core/extract_cache.py:339`, `:457`, `scripts/tl.py:458`. Đường số hiệu chuẩn hoá văn bản sau khi `tl extract` đã dùng regex NFC để chọn Điều đích và tìm tiêu đề tiếp theo. Vì vậy tiêu đề NFD có thể làm mất Điều đích hoặc khiến lát cắt kéo sang Điều kế tiếp.

```python
from unicodedata import normalize

h3 = "Điều 3. Giải thích từ ngữ"
h4 = "Điều 4. Thi hành"
def full(a, b):
    return f"{a}\n1. Hồ sơ gồm tài liệu.\n{b}\n1. Văn bản là dữ liệu."

for a, b in [(h3, h4), (normalize("NFD", h3), h4), (h3, normalize("NFD", h4))]:
    print(repr(tl.extract_dieu(full(a, b), 3)))
```

Phép đo tích hợp dùng DOCX export cục bộ có bốn đoạn lần lượt chứa `a`, `1. Hồ sơ gồm tài liệu.`, `b`, `1. Văn bản là dữ liệu.`. Thêm một run gạch bỏ tại khoản 1 để phép đọc `--markup-strict` có bằng chứng lọc. Trả fixture ở `_doc_text_fetch_binary`, stub resolver/cache và dùng `lay_dieu_qua_extract(..., chay=child)` với `child` chạy handler `tl.cmd_extract` thật trên fixture. Kết quả với `--dieu 3`, phản hồi `item("Hồ sơ", "gồm", "tài liệu.")`:

| Tiêu đề | `extract_dieu` / rc của extract | `llm-khai-niem` |
|---|---|---|
| NFC/NFC | Chỉ Điều 3, rc 0 | rc 0, 1 lần gọi, `[]` |
| NFD/NFC | `None`, rc 1 | rc 2, 0 lần gọi |
| NFC/NFD | Lẫn cả Điều 4, rc 0 | rc 2, 0 lần gọi vì văn bản có hai khối khoản |

**Đề xuất sửa.** Chọn cả đầu và cuối Điều trên cùng bản chiếu NFC ngay tại bộ chọn Điều. Giữ chính sách lưu byte cache gốc của `extract` và chốt markup. Thêm ca tích hợp đặt NFD riêng ở đầu và ở điểm dừng trước Điều kế, cùng đối chứng NFC. Thay đổi trên đường chọn Điều dùng chung cần write set được cấp cho bộ chọn và phép đo hồi quy các caller `extract`.

## F3 · P1 · `ranh-gioi-khoan-tho`

`scripts/tl_core/llm_route.py:625`, `:691`, `:1909`. Dạng dấu câu mới của `là` có thể cắt ngắn phép kiểm nhãn nhiều vế trên đường thô trước nhãn điểm. Bản vá giữ phép quét toàn dòng khi ứng viên là `gồm`, nhưng vẫn bỏ qua nhãn điểm khi ứng viên `là` chỉ có nhờ phần nới mới.

Với mỗi thân `Nhóm hồ sơ: Là a. Hồ sơ là tài liệu.`, `Nhóm hồ sơ: là a. Hồ sơ là tài liệu.` và `Nhóm hồ sơ,là a. Hồ sơ là tài liệu.`, base cho `_mo_dau_nhieu_ve=True` và `tach_khoan=None`. Head cho `False`, `dau_dong_cho_phep("1. " + body)==("so", 1, 3)` và nhận cả dòng là khoản 1. `cli(raw(body), item("Nhóm hồ sơ", "là", "a. Hồ sơ là tài liệu."))` trả rc 0, 1 lần gọi, `[]`. Ca gốc dùng `Nhóm gồm a. Hồ sơ là tài liệu.` và đối chứng `Nhóm hồ sơ: gồm a. Hồ sơ là tài liệu.` đều bị chặn trên đường thô.

**Đề xuất sửa.** Giữ chốt nhãn điểm nội dòng khi việc rút ngắn phần đầu phụ thuộc dạng từ nối mới. Thêm phép chạy CLI trên ba dạng trên với rc 2 và 0 lần gọi. Giữ ca đúng `Thu chế độ: Là thu của quỹ.` và đối chứng có nhãn con tự động qua DOCX, để tránh chặn dấu câu bình thường trong định nghĩa.

## F4 · P2 · `tien-kiem-tu-noi-thieu-ve`

`scripts/tl_core/llm_route.py:555`, `:1944`, `:1947`, `scripts/tl_core/ops_misc.py:3139`. `_hai_ve` dùng chung hai nơi nhưng kiểm tính có mặt bằng chuỗi khác rỗng. Dấu phân cách dư tự nó trở thành cả một vế. Trong các ca này tiền kiểm gọi stub và phép so trả đạt dù một trong hai vế thiếu nội dung.

| Ca tái hiện | `item` | Quan sát |
|---|---|---|
| `doc("Hồ sơ gồm :")` hoặc `doc("Hồ sơ gồm: :")` | `item("Hồ sơ", "gồm", ":")` | `khoan_khong_tu_noi=[]`, CLI rc 0, 1 lần gọi, `[]`. |
| `doc(", : gồm hồ sơ.")` | `item(",", "gồm", "hồ sơ.")` | Cùng kết quả, dấu phẩy là toàn bộ thuật ngữ. |
| `raw("Hồ sơ gồm: .")` hoặc `doc("Hồ sơ gồm: .")` | `item("Hồ sơ", "gồm", ".")` | Cùng kết quả, dấu chấm là toàn bộ định nghĩa. |

**Đề xuất sửa.** Tại `_hai_ve`, loại vế chỉ chứa dấu phân cách hoặc dấu kết câu theo ngữ pháp khoản. Kiểm chốt ở cả hai vế qua CLI và `lech_nguyen_van`. Giữ nguyên dấu câu trong định nghĩa có nội dung và kiểm dương `doc("Hồ sơ bao gồm:", child="tài liệu.")` để tránh chặn danh sách thật. Tránh một yêu cầu chữ cái bao quát vì số hoặc công thức có thể là nội dung hợp lệ.

## F5 · P3 · `dot-bien-khong-do-dung-chot`

`scripts/tl_core/llm_route_test.py:2538`, `:2594`, `:3078`, `scripts/tl_selftest.py:32332`. Trong ca phủ định, dữ liệu `sai` đặt `thuat_ngu="Hồ sơ"`. Mẫu cắt sai đúng theo matcher đột biến là `"Hồ sơ không"` hoặc `"Hồ sơ chưa"`. Assertion kiểm phép so có thể vẫn xanh dù bộ so xác nhận bản tách sai ở vị trí đã loại. Bộ chuyên biệt cũng chưa có `TinHieuChotCa` cho các đột biến bỏ hai chốt CLI và cho NFC ở bước đọc metadata. Selftest tích hợp có đo các chốt ấy qua boolean.

Đã chạy riêng 37 mục đột biến `wp1604_*` và thu được `TinHieuChotCa` từ đúng ca khai báo. Các phép thêm sau cho thấy phần còn thiếu:

| Đột biến | Quan sát |
|---|---|
| Xoá `,` hoặc `:` khỏi lớp ký tự `[\s,:]` trong `_RE_PHU_DINH` | Từng đột biến sống trên `ca_wp1604_luot1`. Với `Hồ sơ không, gồm bản sao là hồ sơ gốc.` và bản cắt `item("Hồ sơ không", "gồm", "bản sao là hồ sơ gốc.")`, head trả `[1]`, đột biến bỏ dấu phẩy trả `[]`. |
| Trong `lech_nguyen_van`, sau `hv = _hai_ve(khoan[i])`, ghi đè `hv` bằng hai vế tại match `gồm`/ `bao gồm` có tiền tố khớp `_RE_PHU_DINH`. Giữ nguyên `_tu_noi` và tiền kiểm. | `chay_ca(mutant, [ca_wp1604_luot1]) == (1, [])`. Với `Hồ sơ không bao gồm bản sao là hồ sơ gốc.` và `item("Hồ sơ không", "bao gồm", "bản sao là hồ sơ gốc.")`, head trả `[1]`, đột biến trả `[]`. |
| Bỏ lần lượt chốt ranh giới, chốt thiếu từ nối, NFC riêng của TXT trước đọc số Điều ở `cmd_llm_khai_niem`. Với đột biến ranh giới đưa `_khoan or []` vào chốt kế. | Hàm ca CLI gốc trả `True`. Từng bản đột biến trả `False` từ đúng hàm ca, chưa có chứng cứ `TinHieuChotCa` theo §4 cho ba biến thể CLI. |

**Đề xuất sửa.** Dựng kết quả sai từ chính vị trí cắt để kiểm cuối luồng, ghép từng ca bỏ qua dấu câu với đột biến riêng, và đưa các chốt CLI vào harness có tín hiệu của ca đích. Khẳng định cả rc, chẩn đoán và số lần gọi stub. Giữ tách biệt lỗi dựng fixture và lỗi thuộc tính cần đo. Bộ hiện có đếm hai mục giống hệt `bo_hai_ve_khac_rong` từ lịch sử, nên 332 là số lượt chạy, 331 là số ID phân biệt.

## F6 · P2 · `can-tai-nguyen-doc-nguon`

`scripts/tl_core/llm_route.py:1909`–`:1911`. Mỗi ứng viên mới sao chép rồi dò lại toàn bộ tiền tố để kiểm phủ định. Việc dựng bảng ứng viên làm vậy cho cả những ứng viên nằm rất xa từ nối hợp lệ đầu tiên. Tổng chi phí tăng bậc hai ngay dưới ngân sách 400.000 ký tự.

```python
from time import process_time

for n in (1000, 2000, 4000, 8000, 16000):
    body = "Hồ sơ gồm " + "tài liệu gồm " * n + "bản chính."
    start = process_time()
    lr._tu_noi(body)
    print(len(body), process_time() - start)
```

Trên Linux/Python của lượt này, phép dò head lần lượt mất khoảng 0,15 / 0,74 / 2,36 / 10,26 / 42,22 giây CPU. Cùng đầu vào 208.020 ký tự, base mất 0,042 giây, lượt 1 mất 0,008 giây. Chạy CLI TXT với `n=4000` và `item("Hồ sơ", "gồm", body[len("Hồ sơ gồm "):])` đạt rc 0, 1 lần gọi, `[]`, mất 11,1 giây CPU kể cả tiền kiểm và phép so.

**Đề xuất sửa.** Kiểm ngữ cảnh phủ định từ biên ứng viên trên cùng luồng quét và dừng sau ứng viên hợp lệ đầu tiên. Thử đầu vào dài có nhiều ứng viên hợp lệ, nhiều ứng viên bị loại và nhiều ứng viên trong ngoặc. Khóa số bước quét tăng tuyến tính và giữ các đối chứng dấu câu/ngoặc của F1. Tránh đổi thứ tự ứng viên hay tập dấu phân cách để đạt thời gian.

## Hàm tái hiện

Chạy từ gốc checkout với `PYTHONPATH=scripts:scripts/tl_core PYTHONDONTWRITEBYTECODE=1 python -B`.

```python
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import json
import tl
import llm_route_test as tests

lr = tl._tl_core_import("llm_route")

def item(term, connector, definition):
    return dict(stt=1, thuat_ngu=term, tu_noi=connector, dinh_nghia=definition)

def raw(body):
    return "Điều 3.\n1. " + body

def doc(body, header="Điều 3.", child=None):
    parts = [tests.p_docx(header), tests.p_docx(body, 1)]
    if child is not None:
        parts.append(tests.p_docx(child, 1, 1))
    return tests.lam_docx(*parts)

def cli(source, reply, dieu=None, sohieu=None, extract=None):
    calls, out, err = [], StringIO(), StringIO()
    def fake(_system, prompt, _schema, model, _env):
        calls.append(prompt)
        return dict(duong="sub", nguon_key=None, model=model,
                    data={"khai_niem": [dict(reply)]},
                    usage=dict(input=1, output=1, cache_doc=0, cache_ghi=0),
                    usd_uoc_tinh=0.0)
    def unexpected(*args, **kwargs):
        raise AssertionError("đường thật ngoài fixture")
    with TemporaryDirectory() as directory:
        p = Path(directory) / ("in.docx" if isinstance(source, bytes) else "in.txt")
        p.write_bytes(source if isinstance(source, bytes) else source.encode("utf-8"))
        a = SimpleNamespace(tep=None if sohieu else str(p), dieu=dieu, sohieu=sohieu,
                            thu_tu="sub", model="claude-haiku-5-5",
                            out=None, nhat_ky=None, json=True)
        with patch.object(lr, "duong_sub", fake), patch.object(lr, "duong_api", unexpected), \
             patch.object(lr, "lay_dieu_qua_extract", extract or unexpected), \
             redirect_stdout(out), redirect_stderr(err):
            rc = tl.cmd_llm_khai_niem(a)
    return rc, calls, json.loads(out.getvalue() or "{}"), err.getvalue()
```

## Bằng chứng cổng

| Trạng thái | Lệnh | RC và bằng chứng |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, 67/67 ca, 332/332 lượt đột biến. |
| `passed` | `git diff --check 24d624aa0e043119f8998031c6e70a76e8274b28 HEAD` | 0, không có báo lỗi whitespace. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 60 tác vụ. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, `layers_skipped={}`. |
| `passed` | `loi_ruff_ci()` từ `.claude/dev/ci_dang_ky_test.py` | 0, `RUFF_CONTRACT 3 []`. |
| `failed` bare lint, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py`, cùng phép lint qua stdin cho blob base với `--stdin-filename scripts/tl.py` | Ruff 0.15.15. Head rc 1, base rc 1, JSON 12 lỗi khớp byte. Delta 0. |
| `failed` | `python scripts/tl.py --selftest` | Head rc 1, 1775/1791. Ca `r1604_llm_khai_niem_tu_noi_va_chot_truoc_model` đạt. Base rc 1, 1774/1790. So 16 dòng FAIL bằng `diff -u` trả rc 0, danh sách trùng nhau. |
| `skipped` | Cổng địa phương trong bảng | Log không báo cổng nào bị bỏ qua. |
| `not_run` | GitHub CI, Windows native, nguồn LIVE, kết quả model thật | Review offline. |

Log và script thực thi ở `/tmp/wp1604-r2-review.MpkmEh/`. SHA-256 của bộ chuyên biệt `65946acf4161b040a1f75c7c51deea91db4fe1db231f22d9aa906785bccd13e3`. Diff base→head `0b82dc32171065172ea252d79288676c42ead6a3b5b552eb3b498340944e36c3`, diff lượt 1→head `b9c0c7ca5b6fa3423ecaa50fd6a7d5dc056e6e9ece1501f00ffaa352616a8fbb`. Kết quả probe chính ở `probe.log`, `extra.log`, `end_to_end.log`, `mutants.log` và `timing.log`.

SHA-256 selftest head `5f521bda14e8323c4ad104882dc9eeab3922188843549cb27650d06aa234bfb2` và base `0b317087058db76c37729c6f33f910ca93218207b3f2d68ea1208f61992a837a`. Các dòng FAIL gồm 8 ca `r973_bootstrap_*`, `r226_nguong_l2_troi_theo_abbrev_va_ci_ghim`, `r268_l2_trichotomy_theo_trang_thai_object`, 5 ca `wp433_*` và `wp727_tl_gws_refresh`.

Readback HEAD/tree khớp hai mốc. Diff tracked và index rỗng. `.codex/` là thư mục ignored rỗng có từ đầu. Tệp mới quan sát được là `.review/VERDICT.md`. Snapshot đo trạng thái tại hai mốc.

## Tổng kết finding

| Mức | Số finding | Lớp mở |
|---|---:|---|
| P0 | 0 | |
| P1 | 2 | `ranh-gioi-tu-noi`, `ranh-gioi-khoan-tho` |
| P2 | 3 | `so-dieu-truoc-nfc`, `tien-kiem-tu-noi-thieu-ve`, `can-tai-nguyen-doc-nguon` |
| P3 | 1 | `dot-bien-khong-do-dung-chot` |
| **Tổng** | **6** | **6 lớp** |

## Các trọng tâm đã kiểm và chưa thấy lỗi trong đối chứng

- `_thuat_ngu_nhan` tháo đúng một cặp ngoặc kép cong hoặc thẳng bọc trọn. Ca hai cụm, ngoặc lồng hoặc pha kiểu, tiền tố/hậu tố ngoài ngoặc, ngoặc thiếu và ruột trắng không thêm thuật ngữ khác.
- Từ nối trong ngoặc tròn hoặc ngoặc kép không tranh vị trí với từ nối cấp khoản. Đã chạy `“Hồ sơ bao gồm bản sao”: Là tài liệu.`, `"Hồ sơ gồm bản sao", gồm: tài liệu.`, `Hồ sơ (gồm: bản sao), gồm tài liệu.`. Dấu `:` không mở từ nối và `Là` thiếu dấu `:` bị chặn trước stub. Hai phía nháy lửng U+2019 đã có phép đo đột biến riêng.
- Trên cả ba đường, khi đã có văn bản Điều, hook tại bộ so ghi nhận đúng chuỗi NFC lấy từ prompt stub. Quét tất cả mã điểm Unicode 15.1.0 thấy năm ánh xạ một mã điểm từ ngoài vào bảng cho phép `U+037E → ;`, `U+0387 → ·`, `U+1FEF → U+0060`, `U+212A → K`, `U+212B → Å`. Không ánh xạ nào ở đây thành dấu ngoặc, dấu hai chấm, dấu phẩy, chữ số hoặc dấu kết khoản được bộ quét thô nhận. Các dạng tương thích `：，＂（１①` đã thử đều trả rc 2, 0 lần gọi.
- Khoản thô có dòng điểm, DOCX chỉ có từ nối ở điểm và nguồn số hiệu có khoản `được tính bằng` đều rc 2, 0 lần gọi. DOCX có vế phải từ điểm con tự động đạt rc 0. Ba kết quả đã lưu của Điều 3 Luật 134/2025/QH15 và ca tương thích `tu_noi` vắng đạt trong phép kiểm chuyên biệt.
