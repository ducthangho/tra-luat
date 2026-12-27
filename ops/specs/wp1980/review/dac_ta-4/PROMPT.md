Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Đây là review ĐẶC TẢ (chưa có mã): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
KHÔNG tự soạn dữ liệu phá hay mã khai thác: hướng thử mới thì mô tả bằng lời. Không sửa tệp, không commit, không ghi GitHub, không gọi mạng.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: 591353015e610bea1524aca12f5bbdbb79366a70. Đặc tả: `ops/specs/wp1980-r2.md` (Issue #1980), revision 2, lượt review đặc tả 4 của packet, lượt 2 của revision này.
Lượt 3: `1ccbd68102d6b315607380352f019f20ceaa0575`, verdict ở `ops/specs/wp1980/review/dac_ta-3/stdout.log`: F02 và F03, đều P2.
Sandbox cho ghi thư mục tạm. KHÔNG được sửa, thêm hay xoá tệp nào trong checkout, không commit.
Bản thử để tham khảo (không phải ứng viên): `/tmp/claude-0/s/589887527048/scratchpad/tac/thu4/ops/`.
Dữ kiện ngoài kho do người soạn đọc qua REST lúc 01:50Z 27-12-2026 (`rules/branches/master`, loại `required_status_checks`): `gate (ubuntu-latest)`, `gate-packet-loop (ubuntu-latest)`, `gate-ops (ubuntu-latest)`, `kiem-lease-pr`, `gate-registry (ubuntu-latest)`, `gate-cong-cu-gop (ubuntu-latest)`. Bạn không gọi mạng nên ghi nó là dữ kiện được cấp.
Chủ kho nhắn trong phiên ngày 27-12-2026: "Miễn CI Windows Full Mutant Audit CI hậu merge, chỉ chạy các test tập trung. Vẫn cho chạy CI hậu merge nhưng chỉ để lưu kết quả. Các bước khác thì thực hiện theo đúng quy trình."; đã ghi ở #1980 comment 8109024561, chưa có lời miễn neo SHA.

Làm theo thứ tự:
1. `git diff 1ccbd68102d6b315607380352f019f20ceaa0575 591353015e610bea1524aca12f5bbdbb79366a70 -- ops/specs/wp1980-r2.md ops/specs/wp1980/do/`. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F02, F03, đủ mọi biểu hiện, bằng chứng tự đo trên các object có sẵn trong kho.
2. Bản vá có sinh lỗi mới không: `moc_ham.py` còn đường nào ra rc 0 hay rc 1 khi chưa nhận hai commit; đoạn `pham_vi_e` có đúng từng check với `ci.yml`, `lease-pr.yml`, `packet_loop.py`; câu về lời miễn ở A8 có khớp ADR-0060 mục *Quyền miễn của chủ kho* không.
3. Phần không đổi đã được rà ở lượt 3; chỉ nêu thêm P2 trở lên khi có hậu quả cụ thể và bằng chứng đo, còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ.
