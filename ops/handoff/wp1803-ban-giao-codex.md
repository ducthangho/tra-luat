# Bàn giao wp1803 sang Codex (executor Codex, reviewer Antigravity)

Lập lúc 2026-12-20T06:4xZ, bởi phiên Dispatcher Claude Code `session_015GtxrYExCsKSeTKZXdryuH`. Chủ kho ra lệnh: "Đóng gói và cho tôi prompt để chuyển chạy sang codex. Codex executor, agy reviewer".
Mọi con số dưới đây có kèm mốc đo; phải đo lại trước khi dựa vào.

## 1. Định danh

| Mục | Giá trị |
|---|---|
| Packet | wp1803 · Issue https://github.com/ducthangho/tra-luat/issues/1803 · độc lập, không thuộc Mission nào |
| Đặc tả đóng băng | `ops/specs/wp1803-r2.md` SHA-256 `9513ae26712a6e879fa2baf6b8df73f03bbfb930ab9bced19e98327d57c69508` (nhánh `ops/spec-wp-flaky-win` = `6e1215f5`; đóng băng ở comment 7878181414) |
| Pha 0 (đo nhân quả) | tag `luu-tru/wp1803-pha0-niemphong` = `b4f19921`, `SHA256SUMS` `e51a1a27…`; biên bản 7878633748 |
| Lease hiện hành | `wp1803-r2-g1-claude` (executor **claude**), nhánh `ops/wp1803-r2-g1-lease` = `41e4dfdb`, base `deda408b`, hạn **2026-12-21T05:10:57Z**; bản chiếu 7881076911 |
| Ứng viên T | **`ef610814824aa5e574755b7fe6b3eeb2964da6fb`** (cha `deda408b`, tree như commit), nhánh `ops/wp1803-ungvien-ef610814`, tag `luu-tru/wp1803-ungvien-ef610814`. Diff 2 tệp +288/−16 |
| Nền B | `origin/master` `deda408bd3a2056063ca2eacb62d7a9d11852971` (đo 05:09Z 20-12) |
| Review mã | Antigravity `ma/1` **approve**, 0 finding, trên đúng `ef610814` (comment 7881810955) |
| Biên nhận Executor | comment 7881645838 (Claude Code, API key, 2 lượt, 5,11 USD / trần 15 USD) |

## 2. Đã xong
- Đặc tả r1, review `dac_ta/1` changes_requested (5 finding), r2, review `dac_ta/2` approve, chủ kho duyệt băm r2.
- Pha 0 trên DESKTOP-T9R33P2: r1252 đua hạn chót; t62 lỗi sản phẩm dưới Python venv (cháu sống 19/20 mà trả 124); r927 fixture thiếu `pyvenv.cfg`.
- Pha 1: commit `ef610814` (t62: CREATE_SUSPENDED → gán Job Object → NtResumeProcess + phòng thủ 125; r1252 chờ con ghi trước lần wait đầu, hạn 8 s; r927 chép `pyvenv.cfg` của venv; ca mới `r1803_windows_khong_tra_124_khi_con_hau_due`, `r1803_bin_python_gia_chep_cfg_cua_venv_tren_windows`; đột biến `r1803_bo_gan_job`, `r1803_tra_124_khi_con_hau_due`, `r1803_bo_treo`, `r1803_go_cfg_venv_windows`). Linux: `launcher_test` 482/482, ruff F delta 0.
- Review mã `ma/1` approve.

## 3. Việc còn lại (theo thứ tự)
1. **Đổi executor sang Codex — đi đúng protocol.** PROTOCOL §3.2: đổi executor ⇒ revision mới, lease cũ mất hiệu lực. Soạn đặc tả **r3** chỉ đổi `executor: codex` (+ dòng `doi_chieu_r2` nêu lý do: lệnh chủ kho 20-12), xin chủ kho duyệt băm r3; cấp lease **`wp1803-r3-g2-codex`** khai `thay_the_cho: wp1803-r2-g1-claude` và ghi `da_bi_thay_the` vào lease cũ (lease cũ còn hạn ⇒ bia mộ hai chiều đúng; xem CLAUDE.md mục "LEASE KHÔNG TỰ CHẾT"). Trần lời gọi Codex theo dòng `tran_loi_goi_codex: ADR-0055@d2e3052d…` của đặc tả; đếm TRƯỚC mỗi lời gọi.
   Ứng viên `ef610814` vẫn là ứng viên; review `ma/1` neo đúng SHA ấy nên vẫn dùng được nếu Codex không đổi mã.
2. **Đo nghiệm thu Windows (đặc tả r2 mục 5)** — Dispatcher, DESKTOP-T9R33P2, khoá máy, không AI:
   - (1) r1252, t62, r927 mỗi ca 20 lần × hai môi trường (H = môi trường con harness r7e, Python venv; F = PATH đầy đủ, Python hệ thống) trên T;
   - (2) đột biến `effort_phuc_vu ["xhigh"]→["low"]` làm r927 ĐỎ trên Windows ở cả hai môi trường;
   - (3) phần Windows: `r1803_bo_gan_job` làm t62 ĐỎ; gỡ bản vá fixture làm r927 ĐỎ `spawn=DO` dưới H (đo tay — bảng harness không giới hạn theo nền);
   - (4) `launcher_test` toàn bộ trên Windows (F): tập đỏ T ⊆ tập đỏ B;
   - (5) M3 (ADR-0060 M3, `required`): B `deda408b` / T `ef610814` trong MỘT lệnh, cùng máy.
   Niêm phong lên nhánh `ops/**` + tag `luu-tru/*`, đọc lại khớp ba nơi.
3. **Push + PR draft** chỉ khi (2) đạt và bất biến (a) PROTOCOL §12 đạt trên đúng SHA: push nhánh lease khai (`agent/wp1803-…`), PR draft, theo dõi CI (`gate`, `gate-cong-cu-gop`, `kiem-lease-pr`). Bỏ draft theo ADR-0060 M6; `kiem-merge` từ `origin/master` trước merge; merge do chủ kho duyệt neo SHA (M7). Sau merge: bản ghi M8 lên Issue, nhả lease.
4. Nếu Windows ĐỎ: Codex vá (lease g2), review lại bằng Antigravity (`ma/2` nối `ma/1`, có ĐỐI CHIẾU LƯỢT TRƯỚC), đo lại.

## 4. Máy Windows và cách làm đã đo (DESKTOP-T9R33P2, Desktop Commander id `a5f7076e-a491-4f84-829b-8d1fbcc1c767`)
- Khoá `C:\tl-win\KHOA.txt` (ADR-0057/0058/0059): đọc trống mới ghi dòng 5 trường `sid⇥UTC bắt đầu⇥UTC hạn≤2h⇥việc⇥UTC nhịp tim`; nhịp tim ≤ 600 s; nhả bằng ghi 0 byte; mỗi lượt thêm một dòng `C:\tl-win\do-luong.csv`.
- PowerShell của Desktop Commander làm rơi `$` ⇒ ghi script ra tệp rồi chạy; phóng tiến trình dài bằng `Start-Process … -WindowStyle Hidden -PassThru`.
- Mọi bộ điều phối tự chạy lại trong `CREATE_NEW_PROCESS_GROUP` (trên Windows `os.kill(pid,0)` = gửi Ctrl+C cho nhóm console).
- **Không import gì từ thư mục harness mà không `-B`/`sys.dont_write_bytecode=True`** — một `__pycache__` thừa đã làm hỏng một suất M3 (wp1748 suất -4).
- Harness r7e và hai venv: `C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e\{harness,venv}`; Python hệ thống `C:\Program Files\Python312\python.exe`. Môi trường H dựng bằng `runner.build_env(cfg, OUT, "windows", py=<venv python>)` với `runner.SCR` đặt dưới `%LOCALAPPDATA%\Temp`.
- Script pha 0 dùng lại được: `C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\p0\p0_do.py`, `p0_chay.py`, `p0_tong.py`, `p0_seal.py` (bản trong niêm phong pha 0). Checkout master cũ ở `…\p0\m` (a47f405c) — cần checkout mới cho B/T.
- Mạng GitHub từ máy đôi lúc trả "Empty reply from server" — thử lại một lần.

## 5. Bẫy đã trả giá trong phiên này
- `claude -p --dangerously-skip-permissions` bị từ chối khi chạy bằng root; `acceptEdits` thì Claude Code chặn ghi `.claude/**` (tệp nhạy cảm). Codex không có hai giới hạn này nhưng phải chạy trên bản sao, không trên checkout nguồn.
- `ai-dang-giu` quét `refs/heads/*`: dùng bản sao bare có đủ `refs/heads` (`git fetch --prune origin '+refs/heads/*:refs/heads/*'`), so tập tên với `ls-remote` trước khi tin.
- Lease không tự nhả khi packet land (K4 #1695 land rồi vẫn giữ lease vài giờ).
- Workflow `ops-publish-lease` có bước tự kiểm cổng ~4 phút; đo lượt chạy thật, đừng suy từ push thành công.
- Bước đăng comment qua `gh api` có thể tự thêm chân trang "Generated by Claude Code"; đọc lại thì so prefix.

## 6. Ngân sách
- Executor Claude: 5,11 USD đã chi trên trần 15 USD (chỉ áp cho Claude API key). Codex: theo gói, đếm lời gọi theo trần đặc tả.
- Antigravity: trần 0,5 USD mỗi lượt; đã dùng 3 lượt cho wp1803 (`dac_ta/1`, `dac_ta/2`, `ma/1`), chi phí USD chưa đo được (agy chỉ báo token).
