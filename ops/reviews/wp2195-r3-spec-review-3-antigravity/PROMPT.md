Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2195 r3, lượt 3. Người viết đặc tả và bản vá là họ claude.

ĐỐI TƯỢNG. Gốc GOC = F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195
- GOC\kho: clone tại commit 7f15a069c505fd0480e16d8c496abe7e18268ecf. Đặc tả: ops/specs/wp2195-r3.md, sha256 40726daab4f25819e21cfe6cd3500f850cc32873bdf2c360d44b1aa1ba740d33. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay-H4: cây 93db604e (tree trùng với continuation_base f2745ad6) đã áp ops/specs/wp2195/noi-dung-r3.patch, chưa commit. Dùng để chạy. GOC\cay-B3: cây 93db604e sạch.
- GOC\do3: log Windows của r2 (KHÔNG phải r3). r3 chưa đo Windows vì chủ kho miễn CI Windows, full mutant audit và CI hậu merge cho #2195 (nguyên văn ở mục nghiem_thu).
  Lời miễn là quyết định của chủ kho, không phải finding; chỉ xét đặc tả có ghi nó đúng và trung thực không.
- GOC\rv3: nơi DUY NHẤT bạn được ghi. Muốn đột biến thì chép tệp vào đó.
- Lượt trước: ops/reviews/wp2195-r2-spec-review-2-antigravity/VERDICT.md và ops/specs/wp2195/review/verdict_lop/dac_ta-2.json trong kho.
- Không gọi mạng, không push ra ngoài, không gọi agy hay codex, không dừng tiến trình không do bạn mở, không đụng KHOA.txt.

VIỆC PHẢI LÀM. Tự đo, không tin lời khai. Tạo VERDICT.md khung ngay từ đầu và ghi dần; giữ 10 phút cuối để viết kết luận.
1. ĐỐI CHIẾU LƯỢT TRƯỚC: F02 và F05, mỗi finding đúng một nhãn, kèm phép đo. F02: chạy lại N1 tới N14 và S1 tới S7 của bạn trên cây r3, ghi gd2065_kep_canh và cham2181_khoa đỏ hay xanh.
2. Cách sửa nào của chốt kẹp vẫn cấp điểm giả mà cả gd2065_kep_canh, cham2181_khoa, đột biến trong MUTANTS lẫn NT đều không thấy? Phân biệt rõ: sửa cả hàm lẫn băm trong cùng một thay đổi là việc
   của người review mã, không phải của ca khoá.
3. Ca cham2181_khoa khoá 14 hàm: kiểm băm đúng, kiểm ba điều ca ấy đòi soát còn đúng, kiểm khoá không làm hỏng đột biến nào đang có.
4. Đọc trọn bản vá và r3/nghiem_thu.py: chỗ nào in ok hay trả rc 0 mà không đo gì; đường nào làm mất điểm một lần giết thật; đối chiếu "Điều được hứa", L1, L2.
5. Chạy trên Windows với PYTHONPATH trỏ cay-H4\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, python -W ignore, TỪNG lệnh một: r3/nghiem_thu.py bien 0 4, một phần duong, dot_bien trên mảnh nhỏ.
   Trong hộp cát của bạn git push cục bộ hỏng nên ca goi_d4 và n1_* sẽ LECH: ghi KHÔNG ĐO ĐƯỢC cho hành vi thật. Lệnh nào quá 15 phút thì dừng; giữ tổng lượt dưới 60 phút.
6. Kiểm A1 tới A8, số đếm, hinh_dang_ke_thua, thay_doi_so_voi_r2, trần, pham_vi_e, việc của Executor. So diff r2 với r3: có đổi gì chưa khai không.
7. Chốt Windows theo thứ tự M3 cho PR mã tương lai.

Finding P2 trở lên phải có hậu quả cụ thể và cách tái hiện chạy được. Diễn đạt thì P3. Finding mới đánh số từ F06; finding mang sang giữ ID cũ.

ĐẦU RA trong GOC\rv3, UTF-8:
- VERDICT.md gồm: đối tượng, model đã chạy, ĐỐI CHIẾU LƯỢT TRƯỚC, bảng đo (lệnh, rc, đầu ra), finding, bảng lớp, bảng hướng săn (ít nhất 6), chốt Windows, phần chưa đo.
- dac_ta-3.json: verdict_lop.v1 (ADR-0069 Q5), packet_id wp2195, loai dac_ta, luot 3, doi_tuong là sha256 đặc tả r3, luc là giờ UTC thật,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2195-r3-spec-review-3-antigravity/VERDICT.md, doi_chieu đủ F02 và F05.
  Kiểm: python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2195\review\verdict_lop\dac_ta-2.json rv3\dac_ta-3.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
