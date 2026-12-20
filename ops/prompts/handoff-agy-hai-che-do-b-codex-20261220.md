# Bàn giao: packet AGY-HAI-CHE-DO-B (#1807) → executor Codex

Bạn là executor Codex cho packet `agy-hai-che-do-b` (Issue #1807) của kho `ducthangho/tra-luat`.
Thứ định danh tệp là BĂM, không phải tên nhánh: tìm tệp trên `master` trước; chưa thấy thì fetch nhánh
`claude/optimistic-clarke-xx75ij` (commit chứa đặc tả: xem Issue #1807, comment 7881801263).

## Đọc trước, theo thứ tự
1. `CLAUDE.md` + `docs/THE_VONG_VA_REVIEW.md` (một trang vòng vá và review; ADR-0060, ADR-0068).
2. `docs/PROTOCOL_DA_PHIEN.md` §3.2, §4, §8, §12.
3. Đặc tả đóng băng `ops/specs/agy-hai-che-do-b-r2.md`, sha256
   `61895e576bbf724bc8b453709b589544f521daac05c73d27bbc69fab392eceff`. Kiểm băm; lệch thì DỪNG.
4. Packet cha A (#1802, đã land ở merge `119bb69`, PR #1801): `ops/specs/agy-hai-che-do-a-r8.md`,
   `.claude/dev/agy_route.py`, `.claude/dev/agy_route_test.py`.

## Trạng thái lúc bàn giao (20-12-2026 ~07:50Z)
- Đặc tả r2: Antigravity review lượt 2 APPROVE; chủ kho đã uỷ quyền "approve thì duyệt băm". Verdict ở
  `ops/reviews/agy-hai-che-do-b-spec-review-{1,2}-antigravity/`. Băm ghi trên Issue #1807 (comment 7881801263).
- **CHƯA có lease B, CHƯA có dòng code.**
- Lease của packet A `agy-hai-che-do-a-r8-g1-claude`: chủ kho lệnh bỏ (Issue #1802 comment 7882800248) nhưng sổ `ops/thu-hoi/` CHƯA kích hoạt (`SO_THU_HOI_KICH_HOAT=False`) nên không ghi được bản thu hồi; lease TỰ HẾT HẠN 2026-12-20T08:49:49Z
  . Nó chặn B tới lúc đó ở `ci_dang_ky_test.py` và `docs/GOI_AGENT_DA_NEN.md`.
- `.claude/dev/launcher.py` còn bị giữ (đo 07:45Z): `k4-verdict-co-bam-r4-g1-claude` (#1695, đã land, hết hạn
  2026-12-20T17:35:15Z) và `wp1803-r3-g2-codex` (#1803, **một phiên Codex khác đang làm**, kế nhiệm `wp1803-r2-g1-claude`).
  KHÔNG thu hồi lease #1803 để lấy chỗ — đó là việc đang chạy. Đo lại trước khi xin lease:
  `git fetch origin '+refs/heads/*:refs/remotes/origin/*'` rồi
  `python3 ops/lease_publish.py ai-dang-giu --root . .claude/dev/launcher.py` — phải ra `NGƯỜI_GIỮ 0`.
  Clone thiếu ref `origin/ops/*` sẽ báo 0 giả (reviewer lượt 1 đã mắc). Còn bị giữ ⇒ dừng theo E3, báo chủ kho tên lease và hạn.
- Đặc tả khai `executor: claude`. Đổi executor sang Codex là việc của lease (trường executor / model_family);
  reviewer phải khác họ model với executor — dùng Google Antigravity hoặc Claude, không dùng Codex.
  Nếu protocol đòi revision đặc tả cho việc đổi executor thì soạn r3 và xin duyệt băm lại; đừng tự sửa r2.

## Việc phải làm, khi lease đã cấp
Đúng mục 5 và 6 của đặc tả r2. Tóm tắt ràng buộc dễ sai:
- Giữ NGUYÊN từng ký tự dòng `KHA_NANG` của `antigravity` và mọi dòng mà bảng đột biến trong
  `.claude/dev/launcher_test.py` trích (quanh dòng 18884–18930). Gỡ khoá là dòng CHÈN THÊM sau
  `mt = _env_da_chuan(moi_truong)` trong `_do_antigravity`. KHÔNG sửa `launcher_test.py` (ngoài write set).
- Gỡ được ≥1 biến khoá ⇒ không đọc `_XAC_THUC_DA_DO`, chạy lại `agy models` trên env đã gỡ (N6b).
- Bốn mục `doctor`: `antigravity` (sub), `antigravity-api`, `agy-thu-tu`, `agy-han-muc` (chỉ gọi `/usage` khi `--kiem-song`).
- Không in, không đọc giá trị khoá; với `tl_agent_creds.enc` chỉ kiểm tệp tồn tại.
- Test ở tệp mới `.claude/dev/launcher_agy_test.py`, dòng tổng
  `launcher_agy tests: N/N ca QUA · M/M dot bien GIET`, đăng ký một dòng vào `MOI` của `.claude/dev/ci_dang_ky_test.py`.

## Bài học từ packet A (đừng lặp)
- Bộ test phải giết mọi tiến trình agy giả còn treo khi dọn ca: CI `gate-registry` đỏ "con cháu còn sống
  sau khi bộ thoát" (đã vá ở A bằng ghi PID vào nhật ký rồi kill khi `don()`).
- Prompt reviewer KHÔNG chứa chuỗi khớp tên tiến trình giả (vd tên tệp agy giả): reviewer chạy `pkill -f`
  đã tự giết chính nó ở lượt 10 của A.
- Trên Windows, tiến trình con `.cmd` giữ ống stdout ⇒ dùng tệp tạm thay vì `communicate()` khi có timeout.
- Gọi reviewer Antigravity: `python3 scripts/tl.py agent-creds-exec --gemini -- agy -p "<prompt>"
  --dangerously-skip-permissions --output-format json` trên một clone tạm ở đúng SHA; kết quả ở trường `response`.
- Chạy `kiem-merge` bằng `packet_loop.py` của `origin/master` (worktree tách), không bằng bản trên nhánh.
  `--workflow-jobs` là MỘT trang jobs của run `gate`; `--pr` là số.

## Việc của packet A đã khép
- Lượt M3 Windows trên ASUS đã DỪNG theo yêu cầu chủ kho (nền `deda408` ĐẠT; ứng viên chưa có kết quả; K6 đã miễn).
  Khoá `D:\tl-win\KHOA.txt` đã rỗng — máy ASUS rảnh. Ghi nhận ở Issue #1802 comment 7882562952.

## Điểm dừng
Theo `luat_dung` của đặc tả (§12 protocol, ADR-0069; E2 khi chạm trần kích thước/lời gọi; E3 khi lease
`launcher.py` còn bị giữ lúc sẵn sàng code). PR mở ở draft; merge cần chủ kho duyệt neo đúng SHA (M7).
