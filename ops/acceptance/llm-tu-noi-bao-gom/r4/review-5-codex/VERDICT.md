VERDICT: REQUEST_CHANGES
Reviewed commit: b646a56c6daabde5fc8b5dc7becd2bf081711a5d

# Review offline Packet #1604 · r4/g1 · lượt review 4, lời gọi 5/10

- Kho `ducthangho/tra-luat`, checkout reviewer detached, tree `4024fe27928139bf107d61e4800a5a0e6020325f`. Base nghiệm thu và base lease đều là `24d624aa0e043119f8998031c6e70a76e8274b28`, là tổ tiên của HEAD. Cả 23 đường dẫn diff thuộc write set đã cấp. SHA-256 write set `649c9416b45ccfcaf7606ed18d4a4610a6463edfb432f1594610237f9079691d` khớp lease. Review Class `sensitive`.
- Đặc tả `ops/specs/llm-tu-noi-bao-gom-r4.md` tại reviewed SHA có blob `18b816931f21598f46fc6cc76a1753292fcff508`. SHA-256 bản local và blob là `da6563fb2415a904d6177e66c17738d3fa30c7f4a61eaac4de2bd835105720b2`, khớp lease r4/g1. SHA-256 prompt `7e8f72f8e36c86bd17d8210a442d01c57809e9ed5f241261376a96ba1336f568` khớp checkpoint.
- Run `de379ca878f54acc9a234ea08dcafe01`. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, Codex CLI 0.172.0. Model và effort phục vụ `KHONG_DO_DUOC` từ hồ sơ phiên đang chạy. Executor theo lease là `claude / claude_code / machine/local`, họ `claude`. Sandbox `workspace-write`, Linux x86-64, Python 3.13.18, Unicode 15.1.0, Git 2.43.0 và `core.abbrev=7`.
- Các phản chứng dùng văn bản tổng hợp và stub ở biên gọi model. Đường số hiệu đi qua `lay_dieu_qua_extract`, `cmd_extract`, bộ lọc markup và bộ chọn Điều thật, với resolver và tải DOCX lấy dữ liệu mẫu cục bộ. Phản chứng và cổng bổ sung chạy dưới chốt syscall kết nối và gửi mạng. Các phép sửa đột biến và cổng cần bản sao ghi được chạy ngoài checkout review.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là verdict lượt 3 tại `f8f0ad6eea97a2decdfdd1ad662962f447c48846` và diff từ commit đó tới HEAD. Số lần gọi bên dưới đếm lần stub nhận prompt. `rc` là mã trả về của handler CLI.

| Finding lượt 3 | Kết quả trên HEAD |
|---|---|
| F1 · `ranh-gioi-tu-noi` | **ĐÃ VÁ THẬT.** Chạy lại đúng các thân khoản trong bảng F1 và các phản hồi tách sai. Ca viết tắt `Công ty A.`, ca dấu chấm phẩy nội bộ và ca `không gồm: Là` đều rc 2, 0 lần gọi trên TXT và DOCX. Ca U+037E thay chấm phẩy cũng rc 2, 0 lần gọi trên cả ba nguồn. Hai biến thể `: Là` và `,là` từ F5 cùng bị chặn. |
| F2 · `so-dieu-truoc-nfc` | **CHƯA VÁ.** Chạy lại đúng DOCX export có Điều 3 NFD và Điều 3 NFC ở phụ lục. Bộ chọn vẫn xuất phần phụ lục, HEAD trả rc 0, 1 lần gọi, `[]` với phản hồi `bản sao.`. Dùng cùng fixture với từ nối `là` và phản hồi schema cũ thì cả base lẫn HEAD đều trả rc 0, 1 lần gọi, `[]`. Khi chuyển riêng đầu đề đích sang NFC, cả hai trả rc 5, 1 lần gọi, `[1]`. Không thấy hồi quy ở bộ chọn dùng chung. Giữ ghi nhận nợ theo quyết định §3 r4 cho packet riêng. |
| F3 · `ranh-gioi-khoan-tho` | **ĐÃ VÁ THẬT.** `Nhóm hồ sơ là: a. Hồ sơ là tài liệu.` và ba biến thể `a -`, `a –`, `a —` đều cho `_mo_dau_nhieu_ve=True`, `tach_khoan=None`, CLI rc 2 và 0 lần gọi. Đối chứng `Nhóm hồ sơ là: tài liệu.` cho rc 0, 1 lần gọi, `[]`. |
| F4 · `tien-kiem-tu-noi-thieu-ve` | **VÁ SINH LỖI MỚI.** Nhãn `a)` cộng thân chỉ có `.`, `:` hoặc `?` đều bị chặn rc 2, 0 lần gọi. Đối chứng `a) tài liệu.` đạt rc 0. Vẫn có nhãn Word được bộ đọc nhận nhưng lọt chốt. Với nhãn chuẩn, regex mới còn nuốt cả giá trị `1.5.` hợp lệ và chặn oan. Xem F1. |
| F5 · `dot-bien-khong-do-dung-chot` | **VÁ HỜ.** Hai biến thể bỏ `: Là` hoặc `,là` khỏi phép đếm mới đều phát đúng `TinHieuChotCa`. Hai đột biến thứ tự chốt `:` và bỏ chốt `:` dùng hai phép thay khác nhau. Tách riêng việc bỏ mỗi nhánh trả rc 2 CLI hoặc dời NFC sau đọc metadata TXT đều làm ca CLI trả `False`, nhưng vẫn thiếu `TinHieuChotCa` ở lớp tích hợp. Đột biến bỏ NFC sau extract còn sống trong ca CLI. Xem F2. |

Đóng 2/5 lớp qua chuyển tiếp r3 → r4. Lớp bộ chọn Điều vẫn có trong lịch sử, với quyết định chuyển phạm vi ghi ở bảng. Hai lớp còn mở trong phạm vi r4.

## F1 · P2 · `tien-kiem-tu-noi-thieu-ve`

`scripts/tl_core/llm_route.py:1693`, `:1965`. Bộ đọc DOCX đã tách chính xác nhãn Word `nhan` và chữ đoạn `chu`, sau đó chỉ truyền chuỗi ghép. `_hai_ve` suy ngược ranh giới bằng `_RE_DIEM`. Có nhãn hợp lệ regex bỏ sót, và regex có thể nuốt cả nội dung ngay sau nhãn.

Tái hiện bằng fixture của `scripts/tl_core/llm_route_test.py`. Mỗi dòng trong bảng tạo một DOCX gồm Điều 3, khoản cấp 0 và một điểm cùng danh sách cấp 1. Đưa fixture qua `doc_dieu_cau_truc` rồi qua handler `llm-khai-niem --tep in.docx --dieu 3 --json` với stub trả đủ ba trường, thuật ngữ `Hồ sơ`, từ nối `bao gồm` và định nghĩa đúng dòng cuối đã dựng.

```python
from llm_route_test import lam_docx, p_docx, numbering, _lvl

def fixture(lvl_text, child, lead="Hồ sơ bao gồm:"):
    nums = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", lvl_text))
    return lam_docx(p_docx("Điều 3."), p_docx(lead, 1), p_docx(child, 1, 1),
                    numbering=nums)
```

| `lvlText` | Chữ thật của điểm | Dòng dựng và phần regex lấy làm nhãn | Quan sát trên HEAD |
|---|---|---|---|
| `%2` | `?` | `a ?`, không match | `khoan_khong_tu_noi=[]`, rc 0, 1 lần gọi, `lech=[]` dù vế phải chỉ có dấu câu sau khi bỏ nhãn. |
| `%1%2)` | `?` | `1a) ?`, không match | Cùng lỗi, rc 0, 1 lần gọi, `lech=[]`. |
| `%2)` | `1.5.` | `a) 1.5.`, match cả dòng | `khoan_khong_tu_noi=[1]`, rc 2, 0 lần gọi. Giá trị số là toàn bộ nội dung hợp lệ của điểm. |
| `%2)` | `?` | `a) ?`, match `a) ` | Đối chứng chặn đúng, rc 2, 0 lần gọi. |
| `%2)` | `1,5.` | `a) 1,5.`, match `a) ` | Đối chứng đạt, rc 0, 1 lần gọi, `lech=[]`. |

Lỗi có cả với phần đầu khoản `Hồ sơ là`. Giữ nguyên điểm `a) 1.5.` và phản hồi bỏ trường `tu_noi`, base cho rc 0, 1 lần gọi, `lech=[]`; HEAD cho rc 2, 0 lần gọi.

**Đề xuất sửa.** Truyền chữ điểm đã đọc từ cấu trúc DOCX cho phép kiểm hai vế, dùng chuỗi có nhãn cho prompt và đối chiếu nguyên văn. Giữ quyết định đủ hai vế dùng chung giữa tiền kiểm và phép so. Khóa cả nhãn sinh không dấu, nhãn ghép cấp, điểm toàn dấu câu và điểm chỉ có giá trị số. Với dữ liệu thiếu thông tin cấu trúc, chốt theo đúng phạm vi nhãn gõ tay được đặc tả.

## F2 · P3 · `dot-bien-khong-do-dung-chot`

`scripts/tl_core/ops_misc.py:3107`, `:3135`, `scripts/tl_selftest.py:32287`, `scripts/tl_core/llm_route_test.py:3097`. §2.5 yêu cầu NFC trên mọi nguồn. Hai đường tệp có NFC riêng, nên các ca tệp vẫn xanh khi mất toàn bộ NFC của đường số hiệu. Runner `TinHieuChotCa` chỉ thay nội dung `llm_route.py`. Ca tích hợp của Packet chỉ cấp tệp TXT.

Tái hiện bằng cách bỏ riêng dòng `van_ban = lr.chuan_nfc(van_ban)` tại `ops_misc.py:3107` trong bản sao của handler. Cho extract trả `"Điều 3. Giải thích từ ngữ\n1. " + normalize("NFD", "Hồ sơ là tài liệu.")`. Stub model trả `("Hồ sơ", "là", "tài liệu.")`. Trên mã gốc, CLI số hiệu trả rc 0, 1 lần gọi, `lech=[]`. Đột biến trả rc 2, 0 lần gọi, báo U+0302 ngoài danh sách. Ca selftest đích vẫn trả `True`. Thay đổi nằm ngoài nguồn được runner chuyên biệt đột biến, nên cả 342 đột biến đã đăng ký không đo thay đổi này. Đo riêng hai nhánh trả rc 2 và thứ tự NFC trước khi đọc Điều ở TXT cho thấy ca CLI hiện bắt được cả ba, dưới dạng kết quả boolean.

**Đề xuất sửa.** Thêm ca CLI số hiệu với thân NFD và tiêu đề NFC, đối chiếu cùng chuỗi ở prompt và phép so. Gắn đột biến vào đúng chỗ bỏ NFC của đường này. Bổ sung tín hiệu thất bại từ đúng ca tích hợp cho mỗi nhánh tiền kiểm CLI và thứ tự NFC/metadata theo §4.

## Bằng chứng thực thi

Mã trong checkout review dùng cho bộ `llm_route_test` và phản chứng HEAD. Gate bổ sung và so base chạy ở hai bản sao cục bộ theo exact OID. Các script và log nằm ở `/tmp/wp1604-r4-review.CJjKEu/`. Các script `replay.py`, `independent.py`, `selection.py`, `mutations.py` và `baseline_ab.py` đều rc 0. Có thể chạy lại từ checkout phù hợp bằng `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$scratch:$PWD/scripts:$PWD/scripts/tl_core" TMPDIR="$scratch" python -B "$scratch/offline.py" python -B "$scratch/independent.py"`, với `scratch` là thư mục trên. Dùng checkout base cho `baseline_ab.py`.

| Trạng thái | Lệnh | Rc và bằng chứng |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, 67/67 ca, 342/342 đột biến. Chạy độc lập lại cả 47 đột biến `wp1604_*` cho đúng `TinHieuChotCa` ở ca đích, trong đó đủ 7 biến thể bổ sung ở r4. |
| `passed` | `git diff --check 24d624aa0e043119f8998031c6e70a76e8274b28 HEAD` | 0, không báo lỗi whitespace. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B` gọi `loi_ruff_ci()` từ `.claude/dev/ci_dang_ky_test.py` | 0, `RUFF_CONTRACT 3 []`. |
| `failed` bare lint, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | Ruff 0.15.15. Rc 1 ở cả hai OID, cùng 12 finding sau khi chuẩn hoá đường dẫn. Delta 0. |
| `failed` | `python scripts/tl.py --selftest` | Head rc 1, 1775/1791. Base rc 1, 1774/1790. Ca `r1604_llm_khai_niem_tu_noi_va_chot_truoc_model` đạt. So danh sách 16 dòng `[FAIL]` giữa hai OID bằng `diff -u` cho rc 0. Các lỗi giống nhau gồm nhóm bootstrap/credential và hai ca L2 `r226`, `r268`. |
| `skipped` | Các phép đo đã hoàn tất ở trên | 0 phép đo được báo bỏ qua. |
| `not_run` | GitHub CI, Windows native, nguồn LIVE, model thật | Phạm vi review offline trên Linux. |
| `not_measured` | Biên nhận terminal của launcher | Lượt review đang thực thi tại thời điểm ghi verdict. |

SHA-256 của diff và log.

- Diff từ base `ef02d5467b0953cf8faa85f0e4d6e92f4a3813379bb600ae844a01e66d1fe4f2`
- Diff từ lượt 3 `271a4ec59ed06caa1eb049d1239f2bed728f79dd63b2bc394cf1183349b7b99e`
- Suite chính `eb9d8628fd9ae6490f8d1a399d644f2025b62966e11b43aa0c16cf17270440f1`
- Phản chứng độc lập `84aaf79579c3b8bb7910f3dbfbae670e398678a33aa05ccfd524c2898fa9de0a`
- Đột biến `474af67a7765ed8fb658f9caa431286279c7ea7944e2fd1efd27884b53b0cc35`
- Đối chứng base `a3e1f75be487e3f98306e9e807980afc480b27381d1d1df2d14f002c82056390`
- Selftest HEAD `33a47e36c53873e578608ef68bf7d2532b75d53f1466a8a861d34fd46ec3b036`
- Selftest base `690f29e766c090f9a4eebcec1ace131550e3bf7e9b5be25e20ae14d1a7c9197a`

Readback checkout có cùng HEAD/tree như đầu lượt. Diff tracked và index rỗng. Thư mục ignored `.codex/` rỗng đã có từ đầu. Sau khi ghi verdict, thay đổi quan sát được trong checkout chỉ gồm `.review/VERDICT.md`. Phép kiểm checkout so sánh ở hai mốc đầu và cuối.

## Tổng kết finding

| Mức | Số finding | Lớp mở |
|---|---:|---|
| P0 | 0 | |
| P1 | 0 | |
| P2 | 1 | `tien-kiem-tu-noi-thieu-ve` |
| P3 | 1 | `dot-bien-khong-do-dung-chot` |
| **Tổng** | **2** | **2 lớp** |

## Các trọng tâm đã kiểm và chưa thấy lỗi trong đối chứng

- Quy tắc token duy nhất bắt token thứ hai ở dấu chấm, chấm phẩy, hai chấm, phẩy, xuống dòng, mọi hoa thường đã thử, và sau NFC của chữ NFD. Đo cả `bao gồm` có NBSP, `GồM`, `LÀ`, `làm` và nháy lửng U+2019 giữa chữ cái. Token trong ngoặc và ngoặc kép không tham gia đếm. Đối chứng có `là` đứng trước `bao gồm` vẫn nhận `là`. Phản chứng r3 F1 và F3 đóng như bảng.
- `_thuat_ngu_nhan` nhận đúng dạng nguyên nguồn và dạng tháo một cặp ngoặc kép thẳng hoặc cong bọc trọn. Dò ruột trắng, hai cụm, nháy khác kiểu, nháy kép trong ruột, chữ ngoài cặp và ngoặc tròn giữ trong ruột.
- TXT và DOCX đầu đề NFD đọc đúng Điều 3. Xin Điều 4 trả rc 2 trước stub. Thân NFD được chuẩn hoá trên cả ba đường, và hook kiểm đúng chuỗi đưa vào prompt trùng với chuỗi chuyển cho phép so. Quét Unicode 15.1.0 cho năm ánh xạ NFC đơn từ ngoài bảng vào bảng `U+037E → ;`, `U+0387 → ·`, `U+1FEF → U+0060`, `U+212A → K`, `U+212B → Å`. Không có ánh xạ đơn thành ngoặc, hai chấm, phẩy, chữ số hoặc dấu kết khoản thô. Các dạng tương thích và dấu tổ hợp không ghép được đã thử bị chặn trước stub. U+037E trở thành dấu chấm phẩy nhưng không che token thứ hai.
- Tiền kiểm chặn nguồn thô không rõ khoản, khoản thiếu vế và DOCX có từ nối chỉ ở điểm, đều rc 2, 0 lần gọi. Nháy lửng ở giữa hai chữ qua được, nháy đứng rời bị chặn. Trường `tu_noi` vắng tiếp tục mặc định `là`, còn chuỗi rỗng hoặc chỉ khoảng trắng cho `[1]`. Bộ chuyên biệt có ba kết quả cũ của Điều 3 Luật 134/2025/QH15 đạt 8/8.
