# Bàn giao wp1813 r2/g2 cho phiên Claude Code mới

Soạn 24-12-2026 15:10 giờ Việt Nam. Mọi dòng dưới đây là ghi nhận lúc soạn: đọc lại Issue #1813, head nhánh và khoá máy trước khi làm.

## Đang ở đâu
- Ứng viên T `fc1425011968a810058e96feb43af25a45d3cbce`, B `72a409fc6b83d89cae023f547bcf449ad2facd66`, C `3dd15c054cdddb586c47f106dfdb55b3ed4eb391`. Nhánh `agent/wp1813-r2-g2-claude`, PR nháp #1880.
- Đặc tả: `ops/specs/wp1813-r2.md` ở `ops/wp1813-r2-spec`, sha256 `5e79e8ea0267b8811ded71218a3b6b920610a94468e9dddae4e41471d1e54aca`.
- Lease `wp1813-r2-g2-claude` ở `ops/wp1813-r2-g2-lease`, hạn 2026-12-25T07:12:24Z, nhịp tim mỗi 360 phút (mốc đầu 2026-12-24T07:12:24Z). Không để tự hết hạn; land xong thì rút ngay.
- Đã xong: A4 Linux, A8, A9, selftest 1793/1793, review mã lượt 3 approve (2 P3 để mở, không vá để giữ SHA). Hồ sơ ở `ma-3/`.
- CI trên T: `gate` run 51539092678, `đột biến đủ` run 51539192338. `thu-hoi` lỗi khởi động trên mọi PR gần đây, không do PR này.

## Đo Windows trên DESKTOP-T9R33P2 (chưa có số)
- Bộ chờ `cho.py` (PID 17272 lúc 15:02) đang chạy nền ở `C:\tl-win\session_015Gtxra8Yo8jUsUzWA15qEK\`. Nó tự chờ khoá `C:\tl-win\KHOA.txt` rỗng, commit trống từ 4 GB liên tục 5 phút, C và F từ 5 GB, rồi chạy lần lượt `a123` (A1, A2, A3, A6, A7), `timing`, `a5`. Đừng chạy thêm bản thứ hai.
- `a5` là cặp A5 **duy nhất** chủ kho đã duyệt. Cặp thứ hai phải xin.
- Kết quả: `cho.log`, `{a123,timing,a5}-N.log/.err`, `out/run.jsonl`, `out/measure.csv`, `out/tai-nguyen.csv`, nhật ký `out/full-B.journal`, `out/full-T.journal`, `out/bo-*.log`. Muốn dừng trước bước kế: tạo tệp `DUNG` cạnh `cho.py`. Sau 10:00 ngày 25/12 (giờ Việt Nam) nó không bắt đầu bước mới.
- Bộ đo dựng bằng `F:\tl-win\session_015Gtxra8Yo8jUsUzWA15qEK\dung_do.py` từ bộ r1 và bộ khung r7e (manifest `ad428641…`).
- Lúc 15:04 commit trống 2,78 GB. Chủ kho đã cho đóng ChatGPT và Antigravity (đã đóng). Chrome chiếm khoảng 1 GB: chủ kho CHƯA cho đóng, em đã hỏi lại, chưa có lời.

## Lời chủ kho đã nói cho gói này (24-12-2026, giờ Việt Nam)
- 02:02 "Soạn đặc tả".
- 14:05 "Duyệt băm 5e79e8ea, trần 560" (gồm đúng một cặp A5 trên DESKTOP).
- 14:11 "Cấp lease r2/g2" (gồm ghép mã, bộ kiểm Linux, đẩy nhánh, gọi Antigravity review).
- 14:59 "Chưa đóng" (về đóng Chrome, ChatGPT, Antigravity). 15:00 "Đóng gpt, antigravity trên Desktop".
- 15:04 "Cứ làm đi." Lời này không nêu Chrome, nên vẫn coi Chrome là chưa được tắt cho tới khi chủ kho nói rõ.
- 15:04 "cho tôi phiên ở trên claude code làm việc này. Tôi sẽ theo dõi trên Claude Code."

## Tiếp quản
- Phiên mới comment trên Issue #1813 rằng đã nhận gói. Tới lúc đó phiên cũ (`session_015Gtxra8Yo8jUsUzWA15qEK`) vẫn giữ gói; thấy comment thì phiên cũ ngừng ghi và bỏ theo dõi PR #1880.
- Khoá máy do `cho.py` ghi mang tên phiên cũ. Đó là lượt đo của gói này, phiên mới đọc kết quả, không coi là khoá bỏ rơi.

## Việc còn lại
1. Có số đo: lập bảng từng ID (B, T, lý do bỏ qua, kết quả Linux trên T), ghi hồ sơ và Issue #1813. A5 đỏ ca mới thì dừng, trình E2.
2. CI và đột biến đủ xanh trên đúng T.
3. Hỏi chủ kho miễn K3 và K6 trên đúng SHA (đặc tả đã nói K6 không thể xanh vì 111 ID bỏ qua). Rồi mới hỏi merge. Hai việc hỏi riêng, chưa được duyệt.
4. Sau land: sổ land, rút lease ngay, xoá nhánh, dọn `F:\tl-win\session_015Gtxra8Yo8jUsUzWA15qEK`, `F:\tl-win\w13h`, `F:\tl-win\w13f`, `F:\tl-win\w13v` và `C:\tl-win\session_015Gtxra8Yo8jUsUzWA15qEK`.

## Giới hạn chủ kho đã đặt
- Không tắt hay xoá gì trên máy của chủ kho khi chưa hỏi. Không dừng tiến trình của phiên khác.
- Hỏi từng việc một, kèm link. Tự chạy, không bắt chủ kho chạy.
