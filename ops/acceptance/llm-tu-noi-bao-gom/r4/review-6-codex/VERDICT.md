VERDICT: REQUEST_CHANGES
Reviewed commit: 8d3c5757202d79f0ac7ac686df7815f8c18465ec

# Review offline Packet #1604 · r4/g1 · lượt 5, lời gọi 6/10

- Kho `ducthangho/tra-luat`, checkout detached, tree `5a363e08a5c3dacdf27aad950175005058c21865`. Base nghiệm thu và base lease `24d624aa0e043119f8998031c6e70a76e8274b28`. Head lượt trước `b646a56c6daabde5fc8b5dc7becd2bf081711a5d`. Cả hai phép kiểm ancestry rc 0. Cả 29 đường dẫn trong diff nghiệm thu thuộc 120 mục write set. SHA-256 write set `649c9416b45ccfcaf7606ed18d4a4610a6463edfb432f1594610237f9079691d` khớp lease. Review Class `sensitive`.
- Đặc tả `ops/specs/llm-tu-noi-bao-gom-r4.md`, blob `18b816931f21598f46fc6cc76a1753292fcff508` tại commit công bố r4 `b646a56c6daabde5fc8b5dc7becd2bf081711a5d` và tại HEAD. Byte blob và bản local cùng SHA-256 `da6563fb2415a904d6177e66c17738d3fa30c7f4a61eaac4de2bd835105720b2`, khớp `spec_hash` trong lease r4/g1. Prompt SHA-256 `d7078caf7e77e5944b32d143cc5ae504f755436beedb3ecfedd5dd2dc3cadc84` khớp `run.json`.
- Run `2f396a7388124a90b67e245413b49bfd`. Reviewer `openai_codex / codex_cli / machine`, họ `openai` theo provider, Codex CLI 0.172.0. Model và effort phục vụ `KHONG_DO_DUOC` từ metadata của lượt đang chạy. Executor theo lease `claude / claude_code / machine/local`, họ `claude`. Sandbox `workspace-write`, Linux x86-64, Python 3.13.18, Unicode 15.1.0, Git 2.43.0, `core.abbrev=7`. Các phản chứng dùng stub tại biên model. Kiểm tra đường số hiệu dùng bộ chọn Điều thật với dữ liệu DOCX cục bộ và stub ở biên tải nguồn.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `ops/acceptance/llm-tu-noi-bao-gom/r4/review-5-codex/VERDICT.md` tại head lượt 4. Mỗi bộ ba dưới đây ghi mã thoát handler, số lần stub nhận prompt và danh sách lệch. Dấu `—` nghĩa là handler dừng trước khi có JSON.

| Finding lượt 4 | Kết quả trên HEAD |
|---|---|
| F1 · `tien-kiem-tu-noi-thieu-ve` | **VÁ SINH LỖI MỚI.** Chạy lại đúng năm ca DOCX của lượt 4, với cả hai phần đầu khoản `Hồ sơ bao gồm:` và `Hồ sơ là`. Nhãn `%2` và `%1%2)` cộng thân `?` đổi từ `(0, 1, [])` sang `(2, 0, —)`. `%2)` cộng `1.5.` đổi từ `(2, 0, —)` sang `(0, 1, [])`. Đối chứng `?` và `1,5.` giữ đúng kết quả. Thêm nhãn gõ tay `a.` vào chữ điểm lại đổi từ chặn sang nhận dù vế phải vẫn thiếu. Xem F1. |
| F2 · `dot-bien-khong-do-dung-chot` | **VÁ HỜ.** Ca số hiệu mới đạt trên HEAD và trả `False` khi chỉ bỏ NFC sau extract. Ca TXT cũ vẫn đạt dưới đột biến này. Phép chạy riêng đã xác nhận ca mới đo đúng hành vi. Runner đột biến theo §4 vẫn thiếu phép áp chốt CLI này và tín hiệu `TinHieuChotCa` từ ca đích. Đột biến chỉ đếm token trong cụm trích dẫn cũng sống qua cả ba ca §4. Xem F2. |

Đóng hoàn toàn 0/2 lớp từ lượt 4 sang lượt 5. Cả hai slug đã xuất hiện từ lượt 1. Giữ lịch sử lớp và chuyển bằng chứng lặp sang Review Rescue Checkpoint theo §12.

## BẢNG LỚP

| Slug | Finding và biểu hiện | Mức còn mở | Nguồn | Cách sửa và phép kiểm đóng lớp |
|---|---|---|---|---|
| `tien-kiem-tu-noi-thieu-ve` | F1 · nhãn gõ tay trong đoạn điểm tự đánh số được tính là nội dung | P2 | Lượt 4 F1, `b646a56c6daabde5fc8b5dc7becd2bf081711a5d` | Đo nội dung sau nhãn thật. Chạy cả nhãn Word, nhãn gõ tay và giá trị số trên CLI với stub. |
| `dot-bien-khong-do-dung-chot` | F2 · runner thiếu phép đo NFC ở CLI số hiệu và bỏ sót đột biến chỉ đếm token trong trích dẫn | P3 | Lượt 4 F2, cùng SHA | Đưa cả hai đột biến vào runner. Từng ca gốc phải xanh và từng đột biến báo `TinHieuChotCa` tại đúng assertion. |

## F1 · P2 · `tien-kiem-tu-noi-thieu-ve`

`scripts/tl_core/llm_route.py:1687`, `:1698`, `:1971`. §2.7 quy định nhãn điểm gõ tay và nhãn Word đều không làm vế phải có nội dung. Bộ đọc giữ chữ đoạn `chu` sau khi tách nhãn tự động. Chốt số gõ tay ở bộ đọc chỉ bắt nhãn số. Khi khoản có phần tử thứ tư, `_hai_ve` đếm ký tự chữ và số trên toàn bộ `chu`, kể cả nhãn chữ gõ tay còn nằm ở đầu đoạn.

Fixture dưới tái hiện qua bộ đọc DOCX và tiền kiểm. Chạy với `PYTHONPATH=scripts:scripts/tl_core` từ gốc checkout.

```python
from llm_route import chot_truoc_model, doc_dieu_cau_truc, lech_nguyen_van
from llm_route_test import _lvl, lam_docx, numbering, p_docx

nums = numbering(_lvl(0, "decimal", "%1.") + _lvl(1, "lowerLetter", "%2)"))
src = lam_docx(p_docx("Điều 3."), p_docx("Hồ sơ bao gồm:", 1),
               p_docx("a. ?", 1, 1), numbering=nums)
vb, khoan = doc_dieu_cau_truc(src, 3)
reply = [{"stt": 1, "thuat_ngu": "Hồ sơ", "tu_noi": "bao gồm",
          "dinh_nghia": "a) a. ?"}]
print(khoan[0], chot_truoc_model(vb, khoan), lech_nguyen_van(reply, vb, khoan))
```

HEAD dựng khoản `(1, 'Hồ sơ bao gồm:\na) a. ?', 'Hồ sơ bao gồm:', ('a. ?',))`. Tiền kiểm trả `None` và phép so trả `[]`. Handler `llm-khai-niem --tep in.docx --dieu 3 --json` với đúng phản hồi trên ghi nhận `(0, 1, [])`. Commit lượt 4 trả `(2, 0, —)` và chỉ rõ khoản `[1]`. Cùng kết quả A/B với nhãn gõ tay `B.` và khi từ nối là `là`. Dạng `(a) ?` trong chữ điểm vẫn lọt ở cả hai commit. Các đối chứng `a. tài liệu.` và một điểm thứ hai có nội dung đều trả `(0, 1, [])`. Đưa `a) a. ?` thành dòng điểm của TXT trả rc 2 trước stub trên cả hai commit.

**Đề xuất sửa.** Giữ phần chữ điểm và nhãn Word tách riêng. Khi đo nội dung, nhận diện nhãn gõ tay ở đầu chữ điểm theo cú pháp hẹp. Chặn hình dạng mơ hồ trước model. Giữ nguyên văn bản hiển thị cho prompt và phép so. Cho ca hồi quy kiểm `a. ?`, `(a) ?`, `B.`, vế có chữ thật và các giá trị `1.5.` / `1,5.` để khóa cả hai chiều.

## F2 · P3 · `dot-bien-khong-do-dung-chot`

`scripts/tl_core/ops_misc.py:3107`, `scripts/tl_selftest.py:32340`, `scripts/tl_core/llm_route.py:1934`, `scripts/tl_core/llm_route_test.py:3128`. §4 yêu cầu đột biến chết với `TinHieuChotCa` tại ca đo chốt tương ứng.

1. Bỏ đúng dòng `van_ban = lr.chuan_nfc(van_ban)` trong một bản sao handler. Chạy lại ca số hiệu mới và ca TXT trước đó. Trả NFD của `Hồ sơ là tài liệu.` từ bộ extract, với tiêu đề NFC `Điều 3. Giải thích từ ngữ` và stub trả `Hồ sơ` / `tài liệu.`. Handler gốc trả `(0, 1, [])`, handler đột biến trả `(2, 0, —)` với U+0302. Ca số hiệu đổi `True → False`, ca TXT giữ `True`. Runner `chay_dot_bien` chỉ lấy byte nguồn từ `llm_route.py`; phép bỏ NFC ở đây chưa được đăng ký. Tương tự, bỏ riêng mỗi nhánh tiền kiểm CLI hoặc dời NFC của TXT ra sau khi đọc Điều đều bị ca tích hợp TXT bắt bằng boolean.
2. Đổi riêng biểu thức tạo `ngoai` trong `_dem_ung_vien` thành dòng dưới. Đột biến này vẫn bỏ token trong ngoặc tròn và giữ token trong cụm trích dẫn. Ba ca `ca_wp1604_tu_noi`, `ca_wp1604_lop_quet`, `ca_wp1604_luot1` đều xanh dưới đột biến, `chay_ca` trả `(3, [])`. Với TXT `Điều 3.\n1. Hồ sơ gồm mục mang tên “là bản chính”.`, bộ đếm đổi từ 1 sang 2 và `lech_nguyen_van` đổi từ `[]` sang `[1]` cho bộ ba đúng `Hồ sơ` / `gồm` / `mục mang tên “là bản chính”.`. Ngoặc kép thẳng cho cùng kết quả.

```python
ngoai = "".join(c if not sau else " " for _, c, sau, _, _ in _quet_trang_thai(dau) if c is not None)
```

**Đề xuất sửa.** Đăng ký đột biến trên bản sao handler của từng chốt CLI với assertion riêng, và đăng ký đột biến đếm trong trích dẫn với đối chứng giữ đúng một token ngoài ngoặc. Giữ ca đếm trong ngoặc tròn hiện có để đo riêng hai điều kiện.

## Bằng chứng thực thi

Phản chứng và log tại `/tmp/wp1604-review6.wl0sz18I/`. Chạy `focused.py`, `replay.py`, `selection.py` hoặc `nfc-baseline.py` từ checkout exact SHA với `PYTHONPATH="$scratch:$PWD/scripts:$PWD/scripts/tl_core"`, `TMPDIR="$scratch/tmp"`, `PYTHONDONTWRITEBYTECODE=1` và `python -B "$scratch/offline.py" python -B "$scratch/<script>"`. Wrapper chặn syscall kết nối và gửi mạng cho phản chứng và các cổng bổ sung. Phép chạy đột biến, các clone đối chứng và thư mục tạm nằm ngoài checkout review.

| Trạng thái | Lệnh | Rc và bằng chứng |
|---|---|---|
| `passed` | `python -B scripts/tl_core/llm_route_test.py` | 0, 67/67 ca, 345/345 đột biến. |
| `passed` | `focused.py` trên HEAD và head lượt 4 | 0 ở cả hai. Chạy lại 50 đột biến `wp1604_*` trên HEAD, cả 50 phát `TinHieuChotCa` tại ca đích. Script cũng assert các kết quả âm và phần thiếu độ phủ của F1/F2. |
| `passed` | `replay.py`, `selection.py`, `nfc-baseline.py` | 0. Kiểm dấu câu, đếm token, ngoặc kép, NFC ba đường, A/B bộ chọn Điều trên base và HEAD. |
| `passed` | `git diff --check <base> HEAD`, `git diff --check <head-lượt-4> HEAD` | 0 ở cả hai. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B` gọi `loi_ruff_ci()` từ `.claude/dev/ci_dang_ky_test.py` | 0, `RUFF_CONTRACT 3 []`. |
| `failed` bare lint, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | Ruff 0.15.15. Rc 1 trên base và HEAD, cùng 12 finding sau khi bỏ đường dẫn tuyệt đối. Delta 0. |
| `failed` | `python scripts/tl.py --selftest` | HEAD rc 1, 1776/1792. Base rc 1, 1774/1790. Cả hai ca r1604 đạt trên HEAD. So danh sách 16 dòng `[FAIL]` trên hai commit bằng `diff -u` cho rc 0. Các lỗi cùng nằm ở nhóm bootstrap/credential và hai ca L2 r226, r268. |
| `skipped` | Các phép đo trong bảng | 0 phép đo báo bỏ qua. |
| `not_run` | GitHub CI, Windows native, LIVE, model thật, quét lại 558 văn bản kho nền | Phạm vi review offline. |
| `not_measured` | Rc terminal, hash stdout từ launcher, trạng thái remote sau freeze | Launcher đang thực thi. Các mốc Git được kiểm tại bản sao giao offline. |

SHA-256 của diff và log.

- Diff nghiệm thu `5eae70cd135cc6687ed6de6922a3f6ce05d6122b72e7d28c8b12e5a3f6b80162`
- Diff từ lượt 4 `d4b3442b5446ebd721569192ea61438db55b45c4a02cd209d520d739fe754aea`
- Suite chính `e058daa7b61b49f0bed6443bd1feda7bed2119c0bb598af275ce6b34bc70af50`
- `focused.py` trên HEAD `a911e982a6672fd405dab246d7d495bc19dc57f4d38e31227f93151537e9d103` và lượt 4 `8a053e8d2d39598095e431dd3bee559340c9fd4bd352f53fcc4fce4e8e0491b1`
- `replay.py` `34224fcddc9ca782c30045213fea94b4f672f7216a5895460908374517f970c4`, `selection.py` `e92e7f211d416cac447b1fe34d836bcdb0a6887aeb2247e23f8a3d8a4070e4ec`
- `nfc-baseline.py` trên base và HEAD có cùng hash log `7c18d2ee067fa4d871b02b0af80152439b7f7f801ed2605cf92eda7edcd452f3`
- Selftest HEAD `6a383c3f5d276c15842904688d7fdad83d2cef9e7d715e658325a154b35832b4` và base `690f29e766c090f9a4eebcec1ace131550e3bf7e9b5be25e20ae14d1a7c9197a`

Snapshot đầu/cuối của checkout review so HEAD/tree, diff tracked, index, tệp untracked và ignored. Thư mục ignored `.codex/` đã có từ đầu và rỗng. Sau khi ghi verdict, thay đổi quan sát được chỉ là `.review/VERDICT.md`. Kết luận read-only giới hạn ở hai mốc snapshot.

## Tổng kết finding

| Mức | Số finding |
|---|---|
| P0 | 0 |
| P1 | 0 |
| P2 | 1 |
| P3 | 1 |
| **Tổng** | **2** |

## Trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Quy tắc một token bắt token thứ hai ngoài ngoặc và trích dẫn trong các mẫu dùng hoa/thường, NFD sau NFC, NBSP, xuống dòng, và cạnh dấu chấm, chấm phẩy, hai chấm, phẩy. `làm` không làm tăng số đếm. `gồm`/`bao gồm` nằm trong thuật ngữ bọc ngoặc trước từ nối thật không chiếm ranh giới. Dạng `là` cũ vẫn được ưu tiên nếu xuất hiện trước `bao gồm`. Dạng `: là`, `: Là`, `,là`, `là:` trên đường thô vẫn từ chối các đối chứng chứa nhãn `a.` và các biến thể gạch đã thử. Ca `Nhóm hồ sơ là: tài liệu.` đạt.
- `_thuat_ngu_nhan` chỉ thêm ruột của một cặp ngoặc kép cong hoặc thẳng bọc trọn. Đã thử ruột trắng, hai cụm, nháy lệch kiểu, nháy kép trong ruột, chữ ngoài cặp và ngoặc tròn nằm trong ruột.
- TXT và DOCX với tiêu đề NFD đọc đúng Điều 3. Yêu cầu Điều 4 trả rc 2, 0 lần gọi stub. Thân NFD trên cả ba nguồn đến prompt và phép so dưới cùng chuỗi NFC. Quét Unicode 15.1.0 thấy năm ánh xạ đơn từ ngoài vào danh sách (`U+037E → ;`, `U+0387 → ·`, `U+1FEF → U+0060`, `U+212A → K`, `U+212B → Å`). Không có ánh xạ đơn thành ngoặc, hai chấm, phẩy, chữ số hoặc dấu kết khoản thô `.` / `!` / `?`. U+037E ở giữa vế không che được token thứ hai. Các dấu hình thức tương thích và dấu tổ hợp rời đã thử đều bị chặn.
- Tiêu đề Điều NFD trên đường số hiệu tái lập cùng lỗi chọn Điều phụ lục ở base và HEAD với phản hồi dùng schema cũ. Khi chỉ đổi tiêu đề đích sang NFC, cả hai chọn đúng Điều đích và trả rc 5 cho phản hồi chép phụ lục. Kết quả phù hợp phạm vi §3 r4.
- Tiền kiểm chặn các đối chứng ranh giới TXT mơ hồ, vế chỉ có dấu câu, từ nối chỉ có ở điểm DOCX và nháy lửng đứng rời. Nháy lửng giữa hai chữ cái vẫn qua. `tu_noi` vắng giữ mặc định `là`, chuỗi rỗng và chuỗi toàn khoảng trắng cho `[1]`. Ba phản hồi cũ của Điều 3 Luật 134/2025/QH15 đạt 8/8 trong bộ chuyên biệt.
