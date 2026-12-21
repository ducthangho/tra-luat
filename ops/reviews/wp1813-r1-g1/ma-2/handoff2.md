## #1813 r1/g1 · Bàn giao ứng viên ma/2

[Lease](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7905502255) · [E2](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7905309568). [Ma/1](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7906094646) và [hồ sơ niêm phong](https://github.com/ducthangho/tra-luat/tree/623d07268a7baf229474e729b655f7ca42b981e5/ops/reviews/wp1813-r1-g1/ma-1). Ma/1 đóng tĩnh F-08, yêu cầu xử lý F-09 P2 và F-10 P3. Ứng viên ma/2 giữ handle đúng danh tính kể cả khi thiếu ảnh, chỉ xử lý hậu duệ đã có khóa khi mẹ mất. Kiểm thử đường ghim, tái sử dụng, mất mẹ, mất quyền, đổi cạnh và giữ ID lớp. Chưa kết luận thay reviewer.
B..T +510/−43. Git merge-tree với master 30866b08 không xung đột văn bản, tree a13feb6af96942813c66987f63d620ca59f4feaa. SHA-256 bundle cục bộ từ B c4aaf5923d25052a03b883fba0a76b5d78c0065e12893898fd2e64bd11d4510e. Chưa chạy A1–A5 chính thức trên bản mới. Giữ nguyên t62 F 18/20 của cha. Không có PR hoặc CI mã.

```yaml
schema_version: 1
packet_id: wp1813
generation: 1
revision: 1
spec_hash: 97d50eac966a551c1e98dead7e8f9ed72e76bb674090e166f109529819e8f78b
provider: codex
model_family: openai
execution_surface: codex_service
transport: machine
role: executor
session_id: wp1813-g1-d3b1779-cloud
base_sha: deda408bd3a2056063ca2eacb62d7a9d11852971
head_sha: d3b17797fe53044ea2363dec975d209c6c8a64bf
tree: 51d37ee6e1f325dc69f266da47cfaf8495ef275f
status: needs_followup
summary: "Ứng viên cho F-09 và F-10, chờ review ma/2."
changed_paths: [.claude/dev/launcher.py, .claude/dev/launcher_test.py]
tests:
  - {name: diff_check, status: passed, evidence: "git diff --check deda408b HEAD rc=0"}
  - {name: focused, status: passed, evidence: "10 ca gọi trực tiếp rc=0 trên nội dung trước commit, không thay bộ đầy đủ"}
  - {name: mutations, status: passed, evidence: "18/18 đột biến nhắm đích rc=0, gồm ba đột biến r1813, không thay M9"}
  - {name: timing, status: passed, evidence: "DESKTOP-T9R33P2 timing.py rc=0, 3 between 124, 3 held 124, 3 masked 125"}
  - {name: M3, status: not_run, evidence: "Chờ review"}
test_selection:
  gate_tier: T2
  selector_policy_sha: 30866b0807c382ffc6df4141e51f3938b1680bb0
  tested_sha: d3b17797fe53044ea2363dec975d209c6c8a64bf
  selected_groups: [launcher_test, selftest, wp1813, windows_control]
  full_fallback_reason: sensitive
remaining_work: ["Review, đối chiếu lớp cha, nghiệm thu A1–A7, kiểm cổng trước push, CI, M9, chủ kho duyệt riêng"]
next_role: reviewer
manual_next_action: "Đối chiếu ma/1 của #1813, review B..T, T0..T và drift."
copyable_prompt: "Review độc lập wp1813 r1/g1 ma/2 theo đặc tả và ADR-0068/0069, ghi verdict trên đúng SHA ứng viên."
```
