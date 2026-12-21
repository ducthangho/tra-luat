## #1813 r1/g1 · Bàn giao ứng viên ma/1

[Lease](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7905502255) · [E2](https://github.com/ducthangho/tra-luat/issues/1813#issuecomment-7905309568). Đã xác minh 21/21 tệp, T0 16083133e28994987b0b1c70b96fc0744bfb3700 và chuỗi cha. F-08 kiểm cạnh mới ở bảng thứ hai, giữ các nút cũ để dò cả nhánh đã mất. F-09 loại ảnh khi khóa mẹ lệch, giữ handle đã đối chiếu trong suốt đường dừng không job. Các kết quả bên dưới do Executor đo. Chờ kết luận độc lập của Antigravity về cả hai finding.

B..T +509/−43, T0..T +59/−1. git merge-tree --write-tree T 30866b08 trả f6c6f2db848051aa1041f16eb8f15eb0632b2f7d, không xung đột văn bản. SHA-256 bundle cục bộ từ B là 8236be24af42b3bba65451388d11d249d779588bab64b65729bf660afb9f7c1e. Đã đối chiếu SHA, tree, cha và diff ở bản review riêng. Tại thời điểm bàn giao chưa chạy A1–A5 chính thức. Giữ nguyên 18/20 t62 F của #1803. Chưa đẩy mã, chưa PR, chưa CI.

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
session_id: wp1813-g1-194c830-cloud
base_sha: deda408bd3a2056063ca2eacb62d7a9d11852971
head_sha: 194c83029f33e704d779cf5f98b08e0cba2cbfa1
tree: 7cc5c72d46b0f4ef6c7673e13cb035a532a856cc
status: needs_followup
summary: "Ứng viên cho F-08 và F-09, chờ review ma/1."
changed_paths: [.claude/dev/launcher.py, .claude/dev/launcher_test.py]
tests:
  - {name: diff_check, status: passed, evidence: "git diff --check deda408b HEAD rc=0"}
  - {name: focused, status: passed, evidence: "10 ca gọi trực tiếp rc=0 trên nội dung trước commit, không thay bộ đầy đủ"}
  - {name: mutations, status: passed, evidence: "17/17 đột biến nhắm đích rc=0, gồm hai đột biến r1813, không thay M9"}
  - {name: timing, status: passed, evidence: "DESKTOP-T9R33P2 timing.py rc=0, 3 between 124, 3 held 124, 3 masked 125"}
  - {name: M3, status: not_run, evidence: "Chờ review"}
test_selection:
  gate_tier: T2
  selector_policy_sha: 30866b0807c382ffc6df4141e51f3938b1680bb0
  tested_sha: 194c83029f33e704d779cf5f98b08e0cba2cbfa1
  selected_groups: [launcher_test, selftest, wp1813, windows_control]
  full_fallback_reason: sensitive
remaining_work: ["Review, đối chiếu lớp cha, nghiệm thu A1–A7, kiểm cổng trước push, CI, M9, chủ kho duyệt riêng"]
next_role: reviewer
manual_next_action: "Đối chiếu ma/5 của #1803, review B..T, T0..T và drift."
copyable_prompt: "Review độc lập wp1813 r1/g1 ma/1 theo đặc tả và ADR-0068/0069, ghi verdict trên đúng SHA ứng viên."
```
