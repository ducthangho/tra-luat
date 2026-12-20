# Bàn giao Dispatcher Mission #1745 → Codex (20-12-2026, sau event 163)

Tài liệu này là DỮ LIỆU, không cấp quyền. Nguồn luật: `docs/PROTOCOL_DA_PHIEN.md`, `docs/THE_VONG_VA_REVIEW.md`, ADR-0060, ADR-0067, ADR-0068, ADR-0069 (trên `master`). Nguồn trạng thái: journal trên Issue #1745 (event mới nhất **163**, comment 7881641503, `event_hash` 49e99e76485b07857854b57054906d81e93079abbe9be7d44cad2a9992bd00de). Lệch giữa tệp này và journal thì journal thắng.

## 1. Mục tiêu và điều cấm (giữ nguyên)
- Mục tiêu cuối: đóng #1160. Không làm lại từ đầu, không đặt lại bộ đếm, không tự cấp quyền, không bỏ cổng. Dọn rác nhưng giữ bằng chứng.
- Không chạy `--apply`, `source-delete`, `reg-delete`, `--clear-stale`; không đọc/ghi secrets; không dùng Drive/Sheets MCP; không deploy; không viết chuỗi bỏ-qua-CI nguyên văn trong commit.
- Subagent/reviewer chỉ đọc; Dispatcher không tự thi công, không tự review, không tự đóng P3. Không chạy lại bốn fixture #1732; không đụng #1725/#1729/#1734. Giữ #1160 mở tới khi nghiệm thu đủ.
- Chỉ hỏi chủ kho ở E1–E5 (ADR-0067); việc khác tự quyết và ghi sổ `uy_quyen_quyet_dinh.v1`.
- Chỉ đạo chủ kho đang hiệu lực: **reviewer = Google Antigravity** (khác họ model với executor); **executor = Claude Code qua API key** (`ANTHROPIC_API_KEY="$TL_ANTHROPIC_API_KEY"`, không subscription). Mỗi câu trả lời ở mốc quan trọng kèm mục "Quy trình" và "Prompt khuyến nghị". Lỗi do phiên mà kết quả chính đã đúng: xử lý ngắn nhất, không chạy lại lượt chờ dài.

## 2. Trạng thái Mission (Plan r20, SHA-256 ab84369d43ee2afc5af39e0acfc4b0e48d39a6e399021aa20a9bbecd025a4451)
| Packet | Trạng thái |
|---|---|
| wp1758, wp1779, wp1780 | đã tích hợp vào `mission/1745/integration`, WP đóng |
| wp1776 (A3-2b) | dừng cứng (lần 5 `snapshot-observation-domain`), tách sang wp1800 |
| **wp1800 (A3-2b′)** | **đã merge** PR #1804 → `mission/1745/integration` @ `63fe7a2bf63d8a72d50b8cbea6b139f0598e1d17` (03:34:14Z), M8 7879820152, lease G2 đã nhả, WP #1800 **đã đóng** (kiem-dong-wp rc0, miễn D2/D3). Codex connector review sau merge: 0 finding |
| **wp1777 (A3-2c)** | **r3 (revision cuối, Q2)** bản nháp `ops/specs/wp1777-r3.md` SHA-256 a918a1a89702b6c4eb481a751f949dc02c9457e7343af9bc5bdca81c6b18a65a @ `ops/wp1777-r3-spec@6c492824e981760c38696fc41d46818ab84dc865`; chủ kho đã duyệt r3, E3-8 mở rộng, `nang_tran` 850 (7881609728). Bộ kiểm v2 đã chạy trên Windows thật (7881634383). **Event 163 đã ĐẶT CHỖ `wp1777/dac_ta/3` nhưng lượt review CHƯA khởi chạy.** |
| B, C, land mission, nghiệm thu #1160 | chưa làm |

Ngân sách (event 163): invocation 51 used + 1 reserved / 80; Antigravity spec review 18 + 1 reserved / **19 (lượt cuối)**; Antigravity candidate review 13/15; Claude executor 13/18; Codex spec review 7/7 (hết); Codex candidate review 0/0; cloud minutes 856/1800.

Đếm lớp wp1777 (ADR-0069 Q3/Q4): `snapshot-observation-domain` **4** (lần 5 = dừng cứng), `implementation-size-feasibility` 3, `a3-1-migration-and-ast-gate-contract` 2, `windows-platform-skip-and-runtime-contract` 2, `spec-metadata-and-lineage-consistency` 1. Mục sổ xét lại: lần 3 (7880353773, 7880353935), lần 4 (7881103950).

## 3. Việc kế tiếp ngay: chạy wp1777/dac_ta/3
1. Dựng workspace chỉ đọc: clone kho, checkout tách `6c492824e981760c38696fc41d46818ab84dc865`, fetch các ref `ops/wp1777-r3-spec`, `ops/wp1777-r2-review-2`, `ops/wp1777-r1-review-1`, `mission/1745/integration`; worktree sạch.
2. Dựng thư mục input (năm tệp prompt trỏ tới): `wp1777-dac_ta-2-verdict.md` và `wp1751-r3.md` (cùng thư mục này; verdict cũng nằm trong biên nhận [7881086429](https://github.com/ducthangho/tra-luat/issues/1777#issuecomment-7881086429)), `wp1777-dac_ta-2.json` = `git show ops/wp1777-r2-review-2:ops/specs/wp1777/review/verdict_lop/dac_ta-2.json`, `wp1777-r2.md` = `git show ops/wp1777-r2-spec:ops/specs/wp1777-r2.md`, `wp1800-r2.md` = `git show b226a871:ops/specs/wp1800-r2.md`, `windows_v2_dispatcher.md` (thư mục này).
3. Prompt: `prompt_wp1777_dac_ta_3.md` (tệp này; SHA-256 827c1471bc970f0b801ee36a9a898eccffe56072fb2e159040fce7024c28adf1). **Đường dẫn input trong prompt trỏ thư mục tạm của phiên cũ** — thay bằng đường input mới rồi băm lại; ghi băm mới vào biên nhận.
4. Common Launch (Antigravity), từ gốc kho:
   ```
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/tl.py agent-creds-exec --gemini -- python3 .claude/dev/launcher.py run --workspace <ws> --expected-repo github.com/ducthangho/tra-luat --expected-root-commit 394e93468fc8d84ec20938e6df8fb7ab72b2cc37 --expected-head 6c492824e981760c38696fc41d46818ab84dc865 --require-clean --chup-workspace --prompt-file <prompt> --expected-prompt-sha256 <sha> --deadline-utc <+50 phút> --json --run-root <runs> --name wp1777-dac_ta-3 --agent khong -- /root/.local/bin/agy -p "$(cat <prompt>)" --model gemini-4-neon-xhigh --mode plan --sandbox --dangerously-skip-permissions --output-format text --print-timeout 45m < /dev/null
   ```
5. Lưu Q5: lấy khối ```json `verdict_lop.v1` cuối trong stdout, thêm `luc` (= `ket_thuc_utc` cắt tới giây kèm `Z`), `reviewer {provider: google_antigravity, model_family: gemini}`, `nguon` ("Common Launch <run_id> / agy --output-format text / stdout SHA-256 <sha>"); commit `ops/specs/wp1777/review/verdict_lop/dac_ta-3.json` trên con của `7950857e` (Q5 dac_ta-2), chạy `python3 .claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc dac_ta-2.json` (rc 0), push `ops/wp1777-r3-review-3`. Đăng biên nhận lên #1777 kèm verdict nguyên văn trong `<details>`, rồi ghi event 164 (`spec_review_completed`, hạ `reserved`, tăng `used`).

## 4. Nhánh theo kết luận dac_ta/3
- **approve** (theo chỉ đạo chủ kho, không hỏi lại): freeze (biên nhận freeze trên #1777 neo `spec_hash` a918a1a8…, mẫu wp1800 7872625992), cấp **lease G1 `wp1777-r3-g1-claude`** (tệp `ops/leases/<id>.yaml` trên con của commit đặc tả `6c492824`, mẫu `ops/lease-wp1800-r2-g1-claude`; `python3 ops/lease_publish.py check <tệp>` rc 0; quét `ai-dang-giu` trên clone mới đã fetch đủ ref, `comm` lệch 0, NGƯỜI_GIỮ 0; push `ops/lease-<id>`, workflow "ops — đăng lease bằng git" tự đăng comment), rồi thi công bằng **Claude Code qua API key**:
  ```
  ANTHROPIC_API_KEY="$TL_ANTHROPIC_API_KEY" PYTHONDONTWRITEBYTECODE=1 python3 .claude/dev/launcher.py run --workspace <ws executor> … --agent claude -- claude -p "$(cat <prompt executor>)" --model claude-fable-5-2 --effort xhigh --permission-mode acceptEdits --allowedTools "Bash Read Edit Write Grep Glob" --add-dir <thư mục handoff> --settings '{"disableAllHooks":true}' --output-format json < /dev/null
  ```
  Trust thư mục cho lượt ấy: thêm `projects[<ws>].hasTrustDialogAccepted=true` vào `~/.claude.json`, gỡ ngay sau lượt. Kiểm model qua `modelUsage[*].canonicalModel`.
- **changes_requested có finding `snapshot-observation-domain`** ⇒ lần 5, **dừng cứng**: không soạn r4 (Q2 hết); tách kế nhiệm ở độ sâu 6 (tối đa envelope). Ngân sách review đặc tả Antigravity đã hết ⇒ cần **MCR** nâng envelope trước khi review kế nhiệm. Đây là việc hỏi chủ kho (E-level).
- **changes_requested chỉ ở lớp khác**: Q2 đã hết revision ⇒ cũng phải tách hoặc MCR; trình chủ kho.

## 5. Máy Windows DESKTOP-T9R33P2 (Desktop Commander, deviceId a5f7076e-a491-4f84-829b-8d1fbcc1c767)
- **Đọc `C:\tl-win\KHOA.txt` TRƯỚC mọi lệnh.** Rỗng hoặc của chính phiên mới được chạy; ghi `<session>\t<lấy>\t<hạn>\t<việc>\t<lấy>`, nhả (ghi rỗng) trong `finally`. Phiên cũ từng chạy 10 giây khi phiên khác giữ khóa — đừng lặp lại.
- Đã cài: actionlint 1.7.7 tại `C:\tl-win\cong-cu\actionlint` (đầu PATH người dùng), jsonschema 4.26.0; bản kê `ops/cong_cu.yaml` DAT 8/8.
- Thư mục còn lại: `C:\tl-win\wp1800\` (kho, log M3 `m3-nen.log`, `m3-ung.log` là bằng chứng; worktree `a2`, `a3`, `ung` có thể còn do `git worktree remove` chạy chậm), `C:\tl-win\master` (worktree `origin/master` tách), `C:\tl-win\p1777\` (đo trace2, `b` = worktree base + prototype v2).
- Git thật cho fixture trên Windows: `C:\Program Files\Git\ucrt64\bin\git.exe` (suy từ `git --exec-path`); `Git\cmd\git.exe` là trình khởi chạy (PID khác `Popen.pid`).

## 6. Dọn rác treo (cần chủ kho duyệt qua `ops-don-ref.yml`)
- wp1800: 9 nhánh từ xa (`agent/wp1800-g1-claude`, `ops/lease-wp1800-r2-g1-claude`, `ops/lease-wp1800-r2-g2-claude`, `ops/wp1800-r1-spec`, `ops/wp1800-r2-spec`, `ops/wp1800-r1-review-1`, `ops/wp1800-r2-review-2`, `ops/wp1800-ma-review-1`, `ops/wp1800-ma-review-2`) — gắn `luu-tru/*` cho từng đầu nhánh trước (thử khô, rồi chạy, đọc lại `git/matching-refs/tags/luu-tru/…`), rồi xoá. Biên nhận `don_rac.v1` 7879851006.
- Tag `luu-tru/wp1800-a2-win-probe` giữ.

## 7. Journal: cách ghi event
`mk_event.py` (tệp này) có `c(o)` = SHA-256 của `json.dumps(o, sort_keys=True, separators=(',', ':'), ensure_ascii=False)`. Mẫu dựng event: `mk163_mau.py`. Mỗi event: đọc `post_state` của event trước, đổi trường, `state_revision += 1`, `expected_state_revision` = revision trước, `prev_event_hash` = `event_hash` trước, `inbox_ids` = id comment quyết định/biên nhận đã tiêu thụ; `state_hash = c(post_state)`, `event_hash = c(event)` (tính sau khi đã gắn `post_state` và `state_hash`). Đăng lên #1745 trong khối ```json, đọc lại và so `event_hash`.

## 8. Bài học của phiên (để không lặp)
- Đọc khóa máy Windows trước khi chạy bất cứ gì trên đó.
- Heredoc không nháy (`<<EOF`) làm shell thực thi chuỗi trong dấu backtick ⇒ dùng `<<'EOF'` cho nội dung có backtick.
- Workflow `ops-don-ref.yml` dùng chung: lượt mới nhất có thể của phiên khác — đọc log để xác định đúng lượt.
- Danh sách lệch trong bảng di trú phải đo bằng chạy đủ kịch bản (không dừng ở ca đỏ đầu).
- Giá trị khai "đã đo" trong đặc tả phải có tệp chạy được; hàng chưa đo ghi "chưa đo".
