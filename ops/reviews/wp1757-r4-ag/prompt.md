Bạn là Executor soạn đặc tả R4 cho wp1757 (#1757, Mission #1759). Tiếng Việt. Trần revision được chủ kho nâng lên 4 chỉ cho đúng một R4: https://github.com/ducthangho/tra-luat/issues/1757#issuecomment-7827974161 .

PHẠM VI GHI: chỉ tạo `ops/specs/wp1757-r4.md` trong workspace. Không sửa tệp khác, không commit, không gọi mạng hay model khác.

ĐẦU VÀO (chỉ đọc) ở /tmp/claude-0/s/601810711607/scratchpad/r4in/:
- `ops/specs/wp1757-r3.md` trong workspace (commit 5203df58…, SHA-256 c7b579b8…, Claude Code approve): bản gốc.
- verdict-3.md, dac_ta-3.json: review R3 (approve; §5 nêu nghĩa vụ biên nhận trước review và trần 3/3).
- tools.sha256 (5 công cụ, có thêm bienhan.py), bienhan.sha256, chot.utc (2026-12-18T02:22:13Z, chốt trước lượt soạn này).
- bienhan/*.json + .stdout: biên nhận đo nguồn có argv, cwd, rc, UTC đầu/cuối, băm:
  policy-B0 và policy-master: `git ls-tree` hai đường change-impact tại B0 72800e38 và master 0f784131 ⇒ rỗng, rc 0; object-*.json: cả hai là `commit` (đọc được, không phải thiếu object).
  classifier.json: `_tinh_lop_tu_write_set` của ops/lease_publish.py trên hai đường ⇒ `sensitive`.
  ruleset.json: ruleset 20856202 `bao-ve-cong-dang-lease` active, required status checks: gate (ubuntu-latest), gate-packet-loop (ubuntu-latest), gate-ops (ubuntu-latest), kiem-lease-pr, gate-registry (ubuntu-latest), gate-cong-cu-gop (ubuntu-latest).
  q2-runs.json: 10 run.json thật.

VIỆC (chỉ sửa đúng các chỗ sau; giữ nguyên mọi phần khác của R3, kể cả §1.4 và các lời khai giới hạn):
1. Đổi định danh sang r4 nhất quán (H1 `# WP1757 r4 — …`, YAML revision 4), ghi căn cứ nâng trần.
2. Bảng §1.3.2: thay `chan` bằng giá trị có nguồn (trỏ đúng tệp biên nhận + SHA-256 của nó lấy từ bienhan.sha256):
   - change_policy_sha: `null` với trạng thái `vang_tren_canonical` — policy và schema change-impact không có tại B0 và master (biên nhận), theo tiền lệ lease wp929 (`change_policy_sha: null`, `effective_write_set_nguon: khai_bao_trong_spec`). Ghi rõ null ở đây là kết quả đo vắng, không phải thiếu giá trị; khi policy xuất hiện trên canonical thì dừng và tạo revision/generation mới (PROTOCOL §5).
   - quyết định change-impact riêng: không cần khi dùng đường khai báo theo tiền lệ; nếu reviewer hay chủ kho bác tiền lệ thì chặn.
   - effective_write_set: đúng hai đường `.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`, nguồn `khai_bao_trong_spec`; kiểm giao do Dispatcher làm khi cấp lease.
   - effective_review_class: `sensitive` (max của khai báo và classifier; biên nhận classifier).
   - required_checks: sáu check của ruleset 20856202 (biên nhận) + nghĩa vụ Windows native §8.3.
   - land_obligations: dẫn từ §8.4–§8.5 hiện có (liệt kê ngắn), cộng human audit đúng H và M7.
   - spec_hash: không nằm trong tệp; là SHA-256 blob R4 cuối, ghi ở lease và biên nhận khi đóng băng (vì tệp không thể chứa băm của chính nó).
3. Q2 (§1.3.2): dẫn từ q2-runs.json, 10 run; revision đã qua review 3/4 trước lượt review R4; trần mới 4; các trục khác giữ.
4. Nghĩa vụ biên nhận trước review: ghi rằng mọi phép kiểm trước review R4 (K1 v3, N1, sha256sum -c tools.sha256) phải chạy qua bienhan.py và nộp biên nhận JSON cho reviewer; R3 thiếu biên nhận ấy được ghi là lịch sử, không hồi tố.
5. Bảng chín lớp: hai lớp đã đóng ở lần 4 (R3), bảy lớp ở 2.

Kết thúc bằng tóm tắt ngắn: chỗ đã đổi và mọi `chan`/`chua_do` còn lại.
