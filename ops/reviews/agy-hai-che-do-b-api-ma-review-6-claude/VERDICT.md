# Verdict review mã lượt 6: PR #1849 (`agy-hai-che-do-b-api`)

Kết luận là `approve`: không còn P0, P1 hay P2 mở. F12 và F13 đã vá thật. F4 hết kịch bản cũ, nhưng bản vá làm hỏng một dạng đường dẫn khác trên Windows (P3).

## Định danh và mỏ neo

- **HEAD:** `c763ed4b979d128a4fd7d823ad75ca185dafa2c1`, tree `8fa0aba4996fce40b07d2b386e0989d5dd15e926`. HEAD không đổi và cây sạch ở cả đầu và cuối lượt.
- **Nền:** `79714f4311b04cc885468dead4b4c70dec325dde`, cũng là merge-base. Toàn PR có 20 tệp, `git diff --check` không báo gì.
- **Bản vá sau lượt 5:** 1 commit, 5 tệp, +32/−12, đều trong `.claude/dev/`. Không tệp nào trong số này nằm trong gói phát hành.
- **Mức assurance:** đặc tả khai `review_class: sensitive`. Reviewer và người viết bản vá cùng họ Claude, nên lượt này không phải `cross_approved` cho phần bản vá. Muốn merge vẫn cần mức assurance mà PROTOCOL §8 đòi.

## Bằng chứng tự đo (Windows 11, Python 3.12.10)

| Lệnh | Kết quả |
|---|---|
| `launcher_agy_api_test.py`, 2 lượt trọn bộ | cả hai 9/9 ca, 22/22 đột biến |
| `launcher_agy_run_test.py` | 8/8 ca, 32/32 đột biến |
| `launcher_agy_test.py` | 18/18 ca, 74/74 đột biến |
| `agy_route_test.py` | 20/20 ca, 62/62 đột biến; 2 đột biến chỉ POSIX bị bỏ qua |
| Lặp t06, t08 với `agy --version` ngủ 1 s | 6/6 và 6/6 |
| Lặp t06, t08 khi 8 tiến trình chiếm 8 lõi | 6/6 và 6/6 |
| Lặp t06, t08 khi 40 tiến trình chiếm 8 lõi | 6/6 và 6/6; wrapper ghi pid chậm nhất 0,22 s, trên hạn 2,5 s |
| Lặp t06, t08 lúc máy bình thường | 8/8 và 8/8; wrapper ghi pid chậm nhất 0,06 s |
| `thu-agy-api` với `agy --version` treo 20 s, hạn 2 s | trả về sau 2,14 s, mã 124, 0 wrapper, tiến trình con đã chết |
| `agy_route.py exec` thật, `agy` giả, env có surrogate | HEAD rc 2 ở cả 4 giá trị; `bbe94e33` ném `UnicodeEncodeError` ở 3/4 |
| Doctor giả với env có surrogate | rc 0, JSON dài bằng lượt sạch |
| `launcher_test.py --lap-ca` cho t117, t146, t148, `r1335_ma_tran`, `r1335_khop`, `r1774_shim`, `r1757_cach_ly` | mỗi ca 1/1 |
| `release-verify --strict` | `ok=true`, 188/188, `package_hash` khớp |
| `test-fragments-check` | `status: current` |

## Đối chiếu lượt trước

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F12 | ĐÃ VÁ THẬT | t06, t08 xanh ở mọi mức tải đã thử, kể cả khi bước kiểm trước chậm 1 s |
| F4 | VÁ SINH LỖI MỚI | `//bin/agy`, `//bin/claude`, `//opt/codex`, `//bin/bash` nay cho đúng tên; nhưng `agy.exe\.` bị chặn ở `bbe94e33` lại lọt ở HEAD |
| F13 | ĐÃ VÁ THẬT | Cả hai hàm băm không ném; có ca và đột biến riêng cho launcher và router |

**Chi tiết F12:**
- **Wrapper đã chạy trước khi xét kết quả.** Khi ép wrapper khởi động chậm 6 s, t06 đỏ với thông điệp "wrapper chua kip chay". t08 vẫn xanh vì vòng dọn cây chờ thêm vài giây. Điều đó không sai, vì t08 chỉ đo việc dọn cây báo lỗi.
- **Đột biến chết đúng chỗ.** `che_loi_don_cay` bị giết ở phép so mã 125, không phải do hết giờ như lượt trước.
- **Không mất phủ của bước kiểm trước.** Tôi chạy cùng 6 đột biến không thuộc phần dọn cây trên bản trước và sau vá, kết quả giống nhau. t09 vẫn giết đột biến bỏ kiểm lại binary.
- **Khoảng trống có từ trước, không tính là finding.** Chưa ca nào đo phần trừ giờ của bước kiểm trước: bỏ `han=`, bỏ chốt `remaining_ms < 1`, hay đổi mã 124 thành 2 thì bộ test vẫn xanh. Hành vi hiện tại đúng theo phép đo treo 20 s ở trên. Nên thêm một ca như vậy khi có dịp.

## Finding

### F4 · P3 · `ten-lenh-tach-theo-nen-chay` · `.claude/dev/launcher.py:226`

- **Nguyên nhân:** `re.split` không bỏ thành phần `.` như `pathlib`. Hàm cũng không tính việc Windows tự cắt dấu chấm và khoảng trắng ở cuối tên tệp.
- **Kịch bản hỏng trên Windows:** tôi chạy thật `launcher.py run -- <đường dẫn>` với một exe vô hại đổi tên thành `agy.exe`.

| Dạng gọi | HEAD | `bbe94e33` |
|---|---|---|
| `…\agy.exe` | chặn, rc 2 | chặn |
| `…\agy.exe\.` | **chạy, rc 0**, `run.json` ghi `local_process` | chặn (chốt đo trực tiếp) |
| `…\agy.exe ` (khoảng trắng cuối) | **chạy, rc 0** | cũng lọt |
| `…\agy.exe.` | **chạy, rc 0** | cũng lọt |

- **Hậu quả:**
  - `agy` chạy với nguyên env của cha, không qua lọc khoá hay kiểm nguồn. Câu "từ chối fail-closed" trong mục hợp đồng `launcher run` của `docs/GOI_AGENT_DA_NEN.md` vì thế sai với các dạng này.
  - `claude.exe\.` bị suy là `khong`, nên mất probe `claude_trust` và mất kiểm `ANTHROPIC_BASE_URL`. Ở nền, dạng này được nhận đúng.
- **Vì sao P3:** các dạng này hiếm, cùng mức với `//bin/agy` ở lượt 5. Dạng khoảng trắng cuối có nguồn tự nhiên: `set AGY=…\agy.exe && …` trong `cmd` để lại đúng khoảng trắng ấy (đã đo).
- **Hint (cả lớp):** sau khi tách, bỏ các thành phần rỗng và `.`, rồi cắt dấu chấm và khoảng trắng cuối tên trước khi bỏ đuôi shim. Thêm ba dạng trên cho `agy.exe` vào t03, kèm một đột biến gỡ phần cắt này.

## Bảng lớp

| Lớp | Finding | Trạng thái | Mức cao nhất còn mở | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `ten-lenh-tach-theo-nen-chay` | F4 | mở | P3 | Mọi dạng tên mà Windows vẫn chạy được đều cho đúng tên với agy, claude, codex, bash |
| `han-ca-test-khong-tru-buoc-kiem-truoc` | không còn | đóng | | Lặp t06, t08 khi bước kiểm trước chậm 1 s và khi CPU quá tải |
| `bam-env-nem-voi-surrogate` | không còn | đóng | | Doctor, `exec`, `thu-agy-api` với env có surrogate |

Tôi đã quét các chỗ khác cùng lớp với F13 trong phần mã PR thêm và không thấy phép băm nào còn mã hoá env theo kiểu chặt.

## Windows M3

1. Bước 1 không khớp, vì PR không thuộc làn lưu trữ.
2. Bước 2 khớp, nên phân loại là **`required`**. Diff chạm `.claude/dev/**` và `.claude/hooks/session-start.sh`, và đặc tả khai `windows: required`. Dừng ở đây.

Theo M9, `full_mutant_audit` cũng bắt buộc. Các phép đo Windows của tôi không thay lượt cặp nền và ứng viên mà M3(a) đòi.

## Chưa đo

- **POSIX thật:** các đột biến chỉ POSIX bị bỏ qua. Dạng `//a/b` tôi so với `PurePosixPath` chứ không chạy trên Linux.
- **Ruff:** lệnh bị từ chối.
- **`ci_dang_ky_test.py`:** không chạy, vì lượt 5 quá hạn và bản vá này không chạm hai dòng đăng ký.
- **Trọn bộ:** `launcher_test.py`, `ops/bien_nhan_v2_test.py` và selftest không chạy trọn theo giới hạn được giao. `golden-test`, `determinism-audit` và `ops/cloud_agent_creds_test.py` không chạy lại, vì bản vá không chạm phần chúng đo.
- **Hành vi `agy` thật và N12:** không gọi `agy`, Drive hay API Gemini.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "agy-hai-che-do-b-api",
  "loai": "ma",
  "luot": 6,
  "doi_tuong": "c763ed4b979d128a4fd7d823ad75ca185dafa2c1",
  "luc": "2026-12-23T15:00:16Z",
  "reviewer": {"provider": "anthropic_claude", "model_family": "claude"},
  "nguon": "stdout phiên review",
  "ket_luan": "approve",
  "findings": [
    {"id": "F4", "class_slug": "ten-lenh-tach-theo-nen-chay", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "ten-lenh-tach-theo-nen-chay", "finding_ids": ["F4"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "han-ca-test-khong-tru-buoc-kiem-truoc", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "bam-env-nem-voi-surrogate", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "F4", "class_slug": "ten-lenh-tach-theo-nen-chay", "nhan": "VÁ SINH LỖI MỚI", "bang_chung": "//bin/agy, //bin/claude, //opt/codex, //bin/bash nay cho đúng tên; nhưng trên Windows agy.exe\\. bị chặn ở bbe94e33 lại qua chốt ở HEAD và launcher run chạy thật rc 0, run.json ghi local_process; claude.exe\\. bị suy là khong trong khi nền nhận đúng"},
    {"finding_id_truoc": "F12", "class_slug": "han-ca-test-khong-tru-buoc-kiem-truoc", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "t06 và t08 đạt 6/6 khi agy --version chậm 1 s, 6/6 khi 8 rồi 40 tiến trình chiếm 8 lõi; wrapper ghi pid tối đa 0,22 s trên hạn 2,5 s; trọn bộ 2/2 lượt xanh; đột biến của bước kiểm trước cho kết quả như bản trước vá"},
    {"finding_id_truoc": "F13", "class_slug": "bam-env-nem-voi-surrogate", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "agy_route.py exec với 4 giá trị có surrogate đều rc 2 ở HEAD, bbe94e33 ném UnicodeEncodeError ở 3/4; doctor giả rc 0; thu-agy-api giả rc 0; hai đột biến bỏ surrogatepass đều bị giết"}
  ]
}
```

KET_LUAN: approve