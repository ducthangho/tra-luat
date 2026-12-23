# Verdict review mã lượt 7: PR #1849 (`agy-hai-che-do-b-api`)

Kết luận là `approve`: không còn P0, P1 hay P2 mở. Còn bốn finding P3. Tôi không tìm thấy đường nào để prompt của `exec` đi bằng API key trong các phép thử với `agy` giả.

## Định danh và mỏ neo

- **HEAD:** `3462ce95e8c94bdcb75cf1bd4c635df985a0e4b9`, tree `8cac21ef64fcfb2c8410e98295fc48570e17db69`. HEAD không đổi, cây sạch ở đầu và cuối lượt.
- **Nền:** `79714f4311b04cc885468dead4b4c70dec325dde`. Toàn PR có 20 tệp; `git diff --check` không báo gì.
- **Bản vá sau lượt 6:** 1 commit, 8 tệp, +72/−29.
- **Sự cố cuối lượt:** kho đối tượng phụ mà clone này mượn (`C:\tl-win\wp1808-exec\repo-1a`) biến mất, không do lệnh nào của tôi. Từ đó commit nền không đọc được nữa. Mọi phép so với nền đã xong trước lúc ấy; HEAD, `c763ed4b` và cây làm việc vẫn đọc được.
- **Mức assurance:** đặc tả khai `review_class: sensitive`. Reviewer và người viết bản vá cùng họ Claude, nên lượt này không phải `cross_approved` cho phần bản vá.

## Bằng chứng tự đo (Windows 11, Python 3.12)

| Lệnh | Kết quả |
|---|---|
| `agy_route_test.py` | rc 0, 20/20 ca, 68/68 đột biến; 2 đột biến chỉ POSIX bị bỏ qua |
| `launcher_agy_run_test.py` | 8/8 ca, 33/33 đột biến |
| `launcher_agy_api_test.py` | 9/9 ca, 22/22 đột biến |
| `launcher_agy_test.py`, 3 lượt trọn bộ | lượt 1 rc 1 do CLI giả quá hạn 15 s (lỗi hạ tầng); **lượt 2 đỏ ở `rlagy_treo`** (F16); lượt 3 đạt 18/18 ca, 76/76 đột biến |
| `ops/cloud_agent_creds_test.py` | trọn bộ quá hạn, bị dừng. Chạy riêng: 58/58 ca, 11 ca POSIX bị bỏ qua. 30/157 đột biến (nhóm cài `agy` và lọc env): 24 bị giết, 6 bỏ qua |
| `launcher_test.py --lap-ca` cho t117, `r1774_shim`, `r1335_ma_tran`, `r1335_khop`, `r1757_cach_ly` | mỗi ca 1/1 |
| `release-verify --strict` | `ok=true`, 188/188, `package_hash` khớp |
| `test-fragments-check`; `doc-claims-check --strict` trên `GOI_AGENT_DA_NEN.md` | `current`; 0 cờ |

**Đường đi của prompt, đo bằng `agy` giả có giữ trạng thái:**
- `models`, `/usage` và prompt đều mang `--settings {"modelProvider":""}` ở đầu, và đều đi đường đăng nhập Google.
- 13 biến khoá hoặc lái hướng, ở ba kiểu hoa thường, không lọt vào `agy`.
- `settings.json` ép `gemini` có sẵn thì rc 2 với 0 lời gọi. Tệp bị đổi sang `gemini` ngay giữa `models` hoặc `/usage` thì prompt vẫn đi Google.
- `/usage` hỏng thì lượt đi tiếp bằng `sub`, đúng tài liệu. Người gọi tự đưa `--settings` ở mọi dạng đã thử đều bị chặn rc 2.
- `-p x -- -settings {}` lọt qua phần sau `--`, nhưng env không còn khoá nên không mở được đường API.
- `thu-agy-api` không dính cờ O1. `doctor --kiem-song` dùng cờ O1; khi `agy` từ chối cờ thì nó báo `KHONG_DO_DUOC`.
- Bỏ hằng O1 mà P0 còn thì `exec` dừng rc 2 trước prompt.

**Độ răng của ca mới:**
- Năm đột biến riêng của tôi trên O1 và bộ lọc env đều chết đúng chốt.
- `tao_ban` vẫn tạo đúng ba trạng thái: O1, O2 và chưa duyệt.
- Đổi điều kiện `O2_CHAP_NHAN == …` thành `True` thì bộ test vẫn xanh. Khoảng trống này có từ trước, và nhánh O2 hiện không tới được vì O1 đã đặt, nên tôi không tính là finding.

## Đối chiếu lượt trước

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F4 | VÁ HỜ | Mọi kịch bản của lượt 6 đã đóng; còn hai dạng hiếm vẫn chạy được `agy.exe` |

- **Đã đóng:** 12 dạng gồm `agy.exe\.`, `agy.exe/.`, `agy.exe ` (khoảng trắng cuối), `agy.exe.`, `agy.exe...` đều cho tên `agy`. Chạy thật qua `launcher.py run` đều rc 2. `claude.exe`, `codex.cmd`, `bash.exe` cùng các dạng ấy cũng được nhận đúng.
- **Không sinh lỗi mới:** `git log -- .agy`, `agy.md`, `agy-x.exe`, `agy.exe.bak` và prompt có nhắc `agy` không bị chặn nhầm. Token đúng bằng `agy.` hoặc `agy ` nay bị chặn thêm, cùng loại với giới hạn đã khai ở `GOI_AGENT_DA_NEN.md:570`.
- **Vì sao chưa ghi ĐÃ VÁ THẬT:** lượt 6 đặt tiêu chí đóng lớp là mọi dạng tên mà Windows chạy được đều cho đúng tên. Hai dạng còn lại chưa đạt tiêu chí ấy.

## Finding

### F4 · P3 · `ten-lenh-tach-theo-nen-chay` · `.claude/dev/launcher.py:227`

- **Kịch bản hỏng (Windows):** `launcher.py run -- …\agy.exe\x\..` và `…\agy.exe::$DATA` chạy thật, rc 0, `run.json` ghi `local_process`.
- **Hậu quả:** `agy` chạy với nguyên env của cha, không qua lọc khoá hay kiểm nguồn.
- **Vì sao P3:** hai dạng này lọt cả ở nền và ở `c763ed4b`, nên không phải hồi quy. Tôi không thấy nguồn tự nhiên nào sinh ra chúng.
- **Hint (cả lớp):** lớp này đã có mặt ở lượt 4, 5, 6 và 7, nên theo `ADR-0068` Q1 mục 7 hãy dừng vá từng dạng. Có hai lối:
  - từ chối khi thành phần cuối là `..` hoặc còn dấu `:` sau ổ đĩa;
  - khai hai dạng này vào mục **Giới hạn** ở `GOI_AGENT_DA_NEN.md:570`.

### F14 · P3 · `tu-choi-co-tang-cuong-ra-rc3` · `.claude/dev/agy_route.py:431-434`; `.claude/dev/agy_route_test.py:48-49`

- **Nguyên nhân:** phương án 9 mục B6 đòi "CLI từ chối cờ thì rc 2". Mã chỉ coi là từ chối cờ khi `agy` trả rc 2, trong khi biên bản P0 đo `agy` thật từ chối giá trị lạ bằng rc 1.
- **Kịch bản hỏng:** một bản `agy` tự cập nhật không còn nhận `modelProvider` rỗng và trả rc 1.
- **Hậu quả:** `exec` trả rc 3 kèm lời "chua dang nhap / settings ep khoa". Người dùng sẽ đi đăng nhập lại vô ích. Không prompt nào được gửi, nên đây không phải lỗ an toàn.
- **Ca test không thấy:** `agy` giả từ chối bằng `sys.exit(2)`, khác `agy` thật.
- **Hint (cả lớp):** cho `agy` giả từ chối bằng rc 1 kèm stderr thật. Sau đó nhận diện "unrecognized value" trong stderr để trả rc 2, hoặc thêm khả năng "agy từ chối cờ tăng cường" vào thông điệp.

### F15 · P3 · `tai-lieu-agy-lech-ma` · `docs/GOI_AGENT_DA_NEN.md:499-502, 523-524`

- **Biên bản P0 nói rộng hơn bằng chứng:** tài liệu ghi "Hai bản cho cùng kết quả" và `agy` "chỉ đi đường API key khi" có `modelProvider` là `gemini` (trong tệp hoặc qua `--settings`) và có `GEMINI_API_KEY`. Trong `bang-chung-7.md`, bản Windows 1.6.3 chưa đo hai trường hợp: `gemini` mà không có khoá, và `--settings` chọn `gemini`. `GOOGLE_API_KEY` chưa đo ở bản nào.
- **Câu về doctor dễ hiểu sai:** dòng 523-524 ghi doctor, kể cả `--kiem-song`, "không chạy `agy` với `--settings`". Câu này nói về đường API, nhưng `agy-han-muc` nay chạy đúng `agy --settings {"modelProvider":""}` cho cả `models` và `/usage`.
- **Hậu quả:** biên bản này là căn cứ mở đường gửi prompt. Người nâng sàn phiên bản sau này sẽ tưởng 1.6.3 đã được đo đủ. Phần cốt lõi, tức cờ rỗng thắng tệp settings, thì đã đo ở cả hai bản.
- **Hint (cả lớp):** ghi rõ bản nào đo trường hợp nào, thêm hai trường hợp trên và `GOOGLE_API_KEY` vào mục "Chưa đo". Sửa câu doctor thành "không chạy `agy` với `--settings` chọn `gemini`".

### F16 · P3 · `ca-don-cay-chap-chon-windows` · `.claude/dev/launcher_agy_test.py:704`

- **Kịch bản hỏng:** `rlagy_treo` đỏ ở điểm `don` dù mã không đổi. Ca này do chính PR thêm vào.

| Đợt đo | HEAD | `c763ed4b` |
|---|---|---|
| Lặp riêng ca, lúc máy chậm | 6/8 | 7/8 |
| Lặp riêng ca, lúc rảnh, khi tải CPU, khi tải đĩa | 37/37 | 37/37 |

- **Hậu quả:**
  - Bộ này có thể đỏ giả trong lượt Windows bắt buộc của M3, buộc phải chạy lại.
  - Đột biến ở dòng 769 cũng lấy `don` làm đích, nên một lượt đỏ giả có thể được tính là giết.
- **Đã biết về nguyên nhân:** khi đỏ, các tiến trình con có trong nhật ký đều đã chết, nhưng `b.p.poll()` của tiến trình gốc còn là `None`. Con được chờ 1 s, còn gốc không được chờ thêm. Có thể gốc thoát chậm hơn hạn dọn 3 s; tôi chưa chứng minh được.
- **Vì sao P3:** không phải hồi quy của bản vá, không ảnh hưởng người dùng, và không tái hiện được dưới tải có kiểm soát.
- **Hint (cả lớp):** thay `b.p.poll()` bằng một lần chờ gốc có hạn vài giây, và in tiến trình nào còn sống khi đỏ.

## Bảng lớp

| Lớp | Finding | Trạng thái | Mức cao nhất còn mở | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `ten-lenh-tach-theo-nen-chay` | F4 | mở | P3 | Hai dạng còn lại bị từ chối, hoặc được khai là giới hạn |
| `tu-choi-co-tang-cuong-ra-rc3` | F14 | mở | P3 | `agy` giả từ chối cờ bằng rc 1 thì `exec` trả rc 2 hoặc nêu đúng nguyên nhân |
| `tai-lieu-agy-lech-ma` | F15 | mở | P3 | Mỗi câu của biên bản P0 có dòng tương ứng cho đúng bản trong `bang-chung-7.md` |
| `ca-don-cay-chap-chon-windows` | F16 | mở | P3 | Lặp `rlagy_treo` nhiều lượt lúc máy chậm mà không đỏ |

## Windows M3

1. Bước 1 không khớp, vì PR không thuộc làn lưu trữ.
2. Bước 2 khớp, nên phân loại là **`required`**. Diff chạm `.claude/dev/**` và `.claude/hooks/session-start.sh`, và đặc tả khai `windows: required`. Dừng ở đây.

Theo M9, `full_mutant_audit` cũng bắt buộc. Các phép đo của tôi không thay lượt cặp nền và ứng viên mà M3(a) đòi. Khi chạy lượt ấy, hãy lưu ý F16.

## Chưa đo

- **`agy` thật, Drive, API Gemini:** không gọi, theo ràng buộc. Các kết luận về `agy` thật dựa trên `bang-chung-7.md`.
- **Biến môi trường khác mà `agy` có thể đọc:** tôi không quét được nhị phân `agy` vì thư mục ngoài phạm vi. Các tên như `AGY_API_KEY`, `ANTIGRAVITY_API_KEY`, `GEMINI_BASE_URL`, `CODE_ASSIST_ENDPOINT` vẫn qua bộ lọc; chưa biết `agy` có dùng không.
- **Cấu hình ngoài tầm kiểm nguồn:** `/etc/antigravity/admin_settings.json` và model tự khai trong `settings.json`, như tài liệu đã khai.
- **POSIX thật:** các ca và đột biến chỉ POSIX bị bỏ qua.
- **Không chạy hoặc chưa xong:** 127 đột biến còn lại của `cloud_agent_creds_test.py`; ca t146 và t148 của `launcher_test.py`; ruff; `ci_dang_ky_test.py`; `golden-test`; `determinism-audit`; trọn bộ `launcher_test.py`, `bien_nhan_v2_test.py` và selftest.
- **Còn sót trong scratch:** thư mục `C:\tl-win\rv1849\scratch\l7_treo_ban` do tôi tạo, vì lệnh xoá bị từ chối. Các script `l7_*.py` cũng ở đó.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "agy-hai-che-do-b-api",
  "loai": "ma",
  "luot": 7,
  "doi_tuong": "3462ce95e8c94bdcb75cf1bd4c635df985a0e4b9",
  "luc": "2026-12-23T17:50:30Z",
  "reviewer": {"provider": "anthropic_claude", "model_family": "claude"},
  "nguon": "stdout phiên review",
  "ket_luan": "approve",
  "findings": [
    {"id": "F4", "class_slug": "ten-lenh-tach-theo-nen-chay", "muc": "P3"},
    {"id": "F14", "class_slug": "tu-choi-co-tang-cuong-ra-rc3", "muc": "P3"},
    {"id": "F15", "class_slug": "tai-lieu-agy-lech-ma", "muc": "P3"},
    {"id": "F16", "class_slug": "ca-don-cay-chap-chon-windows", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "ten-lenh-tach-theo-nen-chay", "finding_ids": ["F4"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "tu-choi-co-tang-cuong-ra-rc3", "finding_ids": ["F14"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "tai-lieu-agy-lech-ma", "finding_ids": ["F15"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "ca-don-cay-chap-chon-windows", "finding_ids": ["F16"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "F4", "class_slug": "ten-lenh-tach-theo-nen-chay", "nhan": "VÁ HỜ", "bang_chung": "12 dạng gồm agy.exe\\., agy.exe/., agy.exe kèm khoảng trắng cuối, agy.exe. và agy.exe... nay cho tên agy, launcher run chạy thật đều rc 2; claude, codex, bash cùng dạng nhận đúng; không chặn nhầm lệnh thường. Còn agy.exe\\x\\.. và agy.exe::$DATA vẫn chạy thật rc 0, run.json ghi local_process; hai dạng này lọt cả ở nền và c763ed4b nên không phải hồi quy"}
  ]
}
```

KET_LUAN: approve