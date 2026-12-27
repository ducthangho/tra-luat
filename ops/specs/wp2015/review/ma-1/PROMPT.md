Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review MÃ, lượt mã 1.
P2 trở lên phải là thứ khiến hành vi sai, nghiệm thu xanh giả/đỏ giả, vi phạm đặc tả hay luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ: một lượt trọn bộ đang chạy riêng trên bản sao khác, kết quả do phiên thi công báo. Chạy từng ca nhắm đích bằng `--mot-ca` và đột biến nhắm đích trên bản sao tạm. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
Base B: 9446129966eefc534a5d2bf8ffb9f84b328a0524. Ứng viên T: a35439086564492c8d1afb37d86c2bf1fc9bf71f (một commit trên B). Diff: `git diff 9446129966eefc534a5d2bf8ffb9f84b328a0524 a35439086564492c8d1afb37d86c2bf1fc9bf71f`.
Đặc tả đã đóng băng: `git show origin/ops/wp2015-r3-spec:ops/specs/wp2015-r3.md`, SHA-256 a6def441889f98dc67d28a8288c44de4ecbf9dd5470a0945adf8d2bdef6300d6, revision 3.
Lease: `git show origin/ops/wp2015-r3-g1-lease:ops/leases/wp2015-r3-g1-claude.yaml`, generation 1.
Năm verdict đặc tả: `git show origin/ops/wp2015-r3-spec:ops/specs/wp2015/review/dac_ta-<1..5>/stdout.log`.

Làm theo thứ tự:
1. Kiểm băm đặc tả, revision, generation, write set và base so với lease; diff chỉ chạm đúng hai tệp.
2. A4: blob `ops/ci_duong_nhanh.py` ở T có đúng OID ghim không. Đọc cả hàm `kiem_symlink_treo_ca_cay` để chắc điều kiện đỏ/xanh không đổi.
3. A1: ca `t144` có đủ mười sáu tổ hợp đơn lỗi, lượt mười hai lỗi với các cặp trùng mà đặc tả đòi, kỳ vọng ghi bằng chữ; vế đỏ khi đặt cạnh mã của B.
4. A2: mười hai đột biến mới khớp bảng N1 đến N12 và bị giết đúng lý do; `vong_danh_tinh_nuot_loi` giữ nguyên ý nghĩa và ca đích. Không ca hay đột biến nào của B bị xoá, đổi tên hay đổi kỳ vọng.
5. Chốt Windows `required` hay `not_required` và `full_mutant_audit` theo M3, M9, kèm lý do. Kèm bảng lớp, rồi kết luận.
