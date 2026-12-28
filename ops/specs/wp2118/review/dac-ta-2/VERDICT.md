Thông tin lượt review:
- Vai trò: Reviewer độc lập, phiên mới chỉ đọc (review ĐẶC TẢ `wp2118` r1 lượt 2 — không phải review mã, không đòi có mã thi công).
- Danh tính: `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`.
- Tác giả đặc tả: `openai` (Codex).
- `base_sha`: `70b62c38b9b7f78fd896bdbb399b8a793f141885`
- `reviewed_sha`: `404cb3350f7790b28f0ecdd353288613b9879e86`
- `tree`: `ad1ff32276071013198c8a582d35e147ce95e479`
- `spec_sha256`: `d888b93fad56d090830801690b48997388a34b8d4e603e16711ce8d056d06f92`
- `review_class`: `sensitive` (khớp `_BANG_LOP` trong `ops/lease_publish.py` cho `.claude/dev/launcher.py`).

## Phân loại Windows theo đúng thứ tự ADR-0060 M3
1. Nhánh đặc tả hiện tại (`ops/specs/wp2118-r1.md`, `ops/specs/wp2118/review/dac-ta-1/VERDICT.md`, `ops/specs/wp2118/review/verdict_lop/dac_ta-1.json`; +389/-0):
   - Bước 1 (làn lưu trữ M8): không khớp (`ops/specs/**` không thuộc làn lưu trữ).
   - Bước 2 (`required`): không khớp (không chạm vùng mã/workflow, không sửa tệp mã chứa từ khóa nền tảng, không khai `windows: required`).
   - Bước 3 (`not_required`): khớp (mọi tệp nằm dưới `ops/specs/**`, không phải `*.py`, `*.ps1`, `*.sh`, `*.cmd`, `*.bat`) ⇒ **`not_required`** (dừng tại bước 3).
2. Packet mã dự kiến (`.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`):
   - Bước 1 (làn lưu trữ M8): không khớp.
   - Bước 2 (`required`): khớp (chạm `.claude/dev/**`) ⇒ **`required`** (dừng tại bước 2; `M9` `full_mutant_audit` cũng bắt buộc trước miễn).

## Đã tự đo vs chưa đo được
- **Đã tự đo (read-only trên clone review)**:
  - `HEAD` (`404cb3350f7790b28f0ecdd353288613b9879e86`), `HEAD^{tree}` (`ad1ff32276071013198c8a582d35e147ce95e479`), worktree sạch, `git diff --check B HEAD` (`rc=0`), `git diff --stat B HEAD` (3 tệp, +389), `git diff --name-status bdacac1abe447b03322401d3142bf3817a8c3102 HEAD` (`M ops/specs/wp2118-r1.md`, `A ops/specs/wp2118/review/dac-ta-1/VERDICT.md`, `A ops/specs/wp2118/review/verdict_lop/dac_ta-1.json`).
  - SHA-256 của `ops/specs/wp2118-r1.md` và `spec.md` đều bằng `d888b93fad56d090830801690b48997388a34b8d4e603e16711ce8d056d06f92` (20.743 byte, 0 CR, 247 LF).
  - Ba phép đo OID trên clone không shallow (`false`): `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (`cur=0`, `p1=128`, first-parent của `B`) và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` (`cur=0`, `p1=128`, first-parent của `B`); `tran_dung_som: ADR-0069` khớp Q1.
  - `packet_loop.py kiem-verdict ops/specs/wp2118/review/verdict_lop/dac_ta-1.json` (`rc=0`, hợp lệ).
  - Kiểm Python: tập ký tự `str.splitlines()` khớp đúng danh sách `U+000A`, `U+000B`, `U+000C`, `U+000D`, `U+001C–001E`, `U+0085`, `U+2028`, `U+2029`; hai mẫu `mien_cong:` đều khớp `_MIEN_RE` (U+2014 `—`); quét `ops/specs/wp2118-r1.md` không thấy đường dẫn Windows/home hay ký tự điều khiển/xuống dòng ngoài LF.
  - Đối chiếu mã nguồn tại `B`: `.claude/dev/agy_route.py` (tất cả `print("agy_route: ...")`, dòng 35/90/94/96/97/470/474/477/516–517/529/538), `.claude/dev/launcher.py` (`ky_ban_ghi_luot`, `_ghi_so`, `lenh_run`, `lenh_status`, `_kiem_lenh_agy_run`), `.claude/dev/packet_loop.py` (`_dong_chu_kho`, `_MIEN_RE`, `_ap_mien`, `k6`, `k7`, `k2b`), `ops/lease_publish.py` (`_BANG_LOP`).
- **Không tự đo (chỉ đọc hồ sơ hoặc ngoài khả năng phiên offline)**:
  - `adr-song`, `doctrine-scan`, 5 ca nền trong `evidence.txt` và tóm tắt trường `f85c31a9`/`face3432`: chỉ đọc, không chạy lại và không đọc log riêng.
  - Nội dung trực tiếp Issue `#2118`, comment `#1967#issuecomment-8143879438` và phép quét 375 nhánh `ai-dang-giu`: chưa xác minh vì không có mạng.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | `class_slug` | nhãn | bằng chứng tự đo |
|---|---|---|---|
| F1 | `spec-agy-route-whitespace-ambiguity` | ĐÃ VÁ THẬT | `ops/specs/wp2118-r1.md` dòng 117–124 tách rõ *non-blank* (`v != ""`, `v == v.strip()`, chỉ cho U+0020 nội bộ) cho `nhom`, `nguon` hai mẫu và phần sau `het han muc: `, và *token đơn* không `str.isspace()` cho `han_muc` (giữ được cả dạng số lẫn `KHONG_DO_DUOC` ở `agy_route.py:470`); khóa dấu cách khung = một U+0020, cấm lặp/va chạm token ` han_muc=` và ` nguon_thu_tu=`, giữ nguyên phần dư khi tách để kiểm biên; khớp đủ chuỗi in thật của `agy_route.py:474,516–517,529,538`. `A2` (dòng 176–182) đã bắt buộc fixture dương `Gemini Models`, đủ 4 nguồn (`mac dinh`, `co --thu-tu`, `bien TL_AGY_ORDER`, `tep thu muc gia/order.json`), `han_muc=0.0571802`, ca âm và đột biến tương ứng. |
| F2 | `spec-json-and-line-boundary-precision` | ĐÃ VÁ THẬT | Dòng 114–116, 125–126, 132–133 chốt tách dòng vật lý chỉ ở LF bỏ đúng một CR sát trước LF (chặn cả `\r\r\n`), liệt kê đủ tập ký tự `str.splitlines()` (tự kiểm Python khớp 10/10 mã U+000A..U+2029) và áp cùng tập + NUL cho `short_error` sau giải mã JSON (kể cả escaped). Cấm đệm ngoài `{...}` sau `AGY_ERROR: `, cho khoảng trắng JSON hợp lệ bên trong trên cùng dòng; `A2` có ca âm và đột biến phủ cả hai vế. |
| F3 | `spec-signed-output-diff-wording` | ĐÃ VÁ THẬT | §4 (dòng 153–156) và `A3` (dòng 187–189) thống nhất delta trên `run.json`, stdout JSON và `status` theo ID là `{ly_do_dung}` khi không ký và `{ly_do_dung, chu_ky}` khi có `khoa_ky` (ký lại qua `_ghi_so` trên giá trị mới; ngoài miền mục 1 không đổi), khớp `launcher.py:2485–2486,3845–3862,3873–3879`. `A3` khóa thêm đột biến đổi thêm trường, không ký lại và chữ ký giả khi không khóa. |
| F4 | `spec-waiver-line-coverage` | ĐÃ VÁ THẬT | Mục *Miễn cổng* (dòng 238–244) nêu rõ dùng cơ chế `mien_cong:` cho `K6,K7` (pre-merge) và `D2` (post-merge), cả hai mẫu tự kiểm Python khớp `_MIEN_RE`; giải thích đúng việc không kèm `windows: <HEAD40> mien` hoặc `full_mutant_audit: <HEAD40> mien` trong cùng comment (đối chiếu `packet_loop.py:4012,4024,3518–3531`: kèm vào sẽ làm `k6`/`k7` vào `dat` và in `MIỄN-THỪA` thay vì `MIỄN`). |

Không phát sinh finding mới trên toàn bộ các lớp sau khi quét lại diff lượt 2 (kể cả câu nhắc `verdict_lop.v1` theo `ADR-0069` Q5 tại dòng 225 và tách dòng thường/điều khiển trong mẫu DNS tại dòng 109–110).

## Bảng lớp

| Nhóm kiểm | `class_slug` | Số finding mở | Mức cao nhất mở | Trạng thái | Ghi chú |
|---|---|---:|---|---|---|
| Định danh | `spec-identity-ok` | 0 | — | sach | Khớp `B`, `T`, `tree`, `spec_sha256`, 3 phép đo OID `ADR-0053`/`0055`, `ADR-0069`, `sensitive`. |
| Tính khả thi / Ca phản chứng | `spec-agy-route-whitespace-ambiguity` | 0 | — | dong | F1 đã vá thật; không còn mơ hồ `"không trắng"` hoặc thiếu fixture `A2`. |
| Dữ liệu hỏng / Tính khả thi | `spec-json-and-line-boundary-precision` | 0 | — | dong | F2 đã vá thật; luật biên JSON và tập ký tự cấm dòng khớp Python 3.12. |
| Luồng băm và ký / Tương thích consumer | `spec-signed-output-diff-wording` | 0 | — | dong | F3 đã vá thật; delta `{ly_do_dung}` / `{ly_do_dung, chu_ky}` thống nhất §4 và `A3`. |
| Ưu tiên trạng thái | `spec-state-precedence-ok` | 0 | — | sach | Không đổi; khớp các nhánh thoát của `lenh_run` và thứ tự nhãn mục 2. |
| Rò dữ liệu | `spec-data-leak-ok` | 0 | — | sach | Nhãn đóng ASCII, không nối log/JSON thô, không lộ đường dẫn riêng. |
| Tương thích consumer | `spec-consumer-compat-ok` | 0 | — | sach | Khớp `lenh_status`, `_ghi_so`, `ky_ban_ghi_luot`, `K4`, `packet_loop.py`. |
| Cổng và trần | `spec-waiver-line-coverage` | 0 | — | dong | F4 đã vá thật; mẫu `mien_cong:` khớp `_MIEN_RE`, lý do bỏ dòng cũ đúng mã cổng. |

Tổng finding mở: **0 P0, 0 P1, 0 P2, 0 P3**. Lưu ý điều phối ghi `ops/specs/wp2118/review/verdict_lop/dac_ta-2.json` theo `ADR-0069` Q5.

KET_LUAN: approve
