# wp1803 r3/g3 · Review mã trước khi đo lại

Lease [7883665161](https://github.com/ducthangho/tra-luat/issues/1803#issuecomment-7883665161) ở cce24938241e32a51de8ab10f0a68f2e3b114474. Dispatcher và Executor Codex Cloud (codex_service, machine, họ openai). Reviewer độc lập google_antigravity (antigravity, machine/local, họ gemini theo model CLI đã chọn). Ba lượt dùng agy 1.6.1 trên DESKTOP-T9R33P2, phiên mới với các cờ `--no-server --mode plan --sandbox --model gemini-4-neon-high --output-format json`. Không dùng API key trong lệnh. Model và effort thực phục vụ từng request, chi phí USD là KHONG_DO_DUOC. Bằng chứng họ model dựa trên CLI, không có đo độc lập trên từng request.

B là deda408bd3a2056063ca2eacb62d7a9d11852971. [ma/1](https://github.com/ducthangho/tra-luat/issues/1803#issuecomment-7881810955) trên ef610814824aa5e574755b7fe6b3eeb2964da6fb do Claude Code thực hiện. Pha Windows g2 tại bc4857551fbe6052324668790e0a1932ee33fe08 ghi lỗi 125. G2 bị rút hạn giữa phép đo. Chủ kho không miễn lỗi, yêu cầu vá tiếp trên g3.

| Lượt | SHA | Tree | Kết quả |
|---|---|---|---|
| [ma/2](ma-2.md) | 6741589c0d9b28518819867409890105a2a7c2e6 | 10381dac0aaff303b0d03aaa654c63b008b6ce89 | changes_requested, 5 finding trên 3 lớp |
| [ma/3](ma-3.md) | 99d94c30a0368866418bd070d96f2932018a6e1b | 318cfbce70880949605521abcfbe20aa3a62ff4f | approve, đóng F-01 đến F-05, mở F-06 và F-07 mức P3 |
| [ma/4](ma-4.md) | b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32 | fc2fd3bab0de79119fa42ccff9d7810acb9b552d | approve, đóng F-06 và F-07, 0 finding mở |

Review tĩnh từng gói có toàn bộ diff B..T, phần thay đổi gần nhất, đặc tả, lease, verdict trước, kết quả g2, trích đoạn nguồn và checkout riêng tại đúng SHA. Kiểm trước/sau bằng Git HEAD, tree, status gồm tệp ignored, diff và băm các tệp gói. Không có delta quan sát được. Từng verdict ghi giới hạn, không thay kiểm thử động. Tệp JSON là stdout CLI gốc có conversation_id và usage, tệp Markdown là trường response. Cả ba lượt hợp lệ đều rc=0, status SUCCESS, không có launcher run.json cho lệnh trực tiếp. Hai lần chuẩn bị không tạo verdict gồm một lần bị từ chối Bash trước ma/2 và một lần không nạp được stdin trước ma/3. Tính riêng các lần gọi đó, không cộng vào vòng có verdict. Không gọi Codex review. Bản ghi lớp ở ops/specs/wp1803/review/verdict_lop. Mốc ma/1 dùng giờ đăng biên nhận.

Diff cuối gồm 2 tệp, +441/-39. Ruff F có cùng 5 F841 ở launcher_test.py trên B và T. Kết quả 12 đột biến nhắm đích ở linux-mutants.log, chỉ chạy các nhóm được chọn trong linux-mutants.py.txt. Tách riêng kết quả Windows. Chưa duyệt merge.

## Linux tại chỗ

Bản sao B và T chạy nối tiếp trong một lệnh với Python 3.12.14, Claude CLI 2.1.353, TMPDIR riêng ngoài kho, `python -B -u .claude/dev/launcher_test.py --nhat-ky <tệp>`. [Danh sách kết quả](linux.json) lưu ID và băm nhật ký. B có 478 qua, 2 bỏ qua, 2 đỏ (r1757_cach_ly, r927). T có 483 qua, 2 bỏ qua, 1 đỏ (r927). Cả hai rc=1. Lỗi r927 ở phần sandbox trên Linux. Chưa chạy CI Ubuntu. Lượt ban đầu trong sandbox trên B và 6741589c có 18 ca đỏ mỗi bên, bị giới hạn ghi /var/tmp và ảnh hưởng bởi thư mục tạm nằm trong kho. Tách riêng lượt đó.

Hai lần gọi không có verdict (trước ma/2 và ma/3) có stdout riêng trong denied.json và missing-input.json. Thông tin các lượt hợp lệ trong tệp ma-N.json. Chỉ thị rà soát không cho sửa checkout, không cho chạy lệnh shell ở lượt đọc gói. Nhận dạng model chi tiết theo thông tin phiên yêu cầu, không suy từ người đăng.
