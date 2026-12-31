Bạn là REVIEWER độc lập (read-only) cho ĐẶC TẢ packet ops/specs/agy-hai-che-do-a-r3.md (commit aa8f46cd703c6aea80665f3ba286084022375ec4, thư mục hiện tại). Không sửa tệp nào.
Luật soạn: .claude/skills/soan-spec/SKILL.md (L1–L7). Protocol: docs/PROTOCOL_DA_PHIEN.md. Áp ADR-0068: mỗi finding một class_slug; luôn kèm bảng lớp.
Bản r2 (ops/specs/agy-hai-che-do-a-r2.md) đã được approve; r3 chỉ đổi nơi đặt ca test (mục 13). Tập trung:
1. Cơ chế đăng ký test mới có đúng như đặc tả không: đọc .claude/dev/ci_dang_ky_test.py (MOI, DA_NOI, cách nó so với ci.yml), ops/ci_duong_nhanh_test.py, bước "codex credential selftest" trong .github/workflows/ci.yml. Có tệp nào khác phải sửa mà write_set thiếu không? Chạy thử python .claude/dev/ci_dang_ky_test.py và python ops/ci_duong_nhanh_test.py trên nền để biết chúng đo gì.
2. Biểu thức bằng chứng ở mục tiêu 8 có khớp đúng dòng tổng ở mục tiêu 6 không (kiểm bằng python re).
3. N13–N17 có phép đo làm ĐỎ thật không.
4. Mâu thuẫn nội tại do r3 sinh ra (mục nào còn nhắc launcher_test.py như nơi viết ca).
5. Đối chiếu lượt trước: mục 12 liệt kê finding lượt 1; xác nhận r3 không làm hỏng các xử lý ấy.
Đầu ra: finding P0–P3 kèm class_slug, vị trí, bằng chứng (lệnh + kết quả), đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES
