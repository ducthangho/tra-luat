Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2195 r2, lượt 2. Người viết đặc tả và bản vá là họ claude.

ĐỐI TƯỢNG. Gốc GOC = F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195
- GOC\kho: clone tại commit 9b963649673f8ce0f64501def6bbe8016a45b9a1. Đặc tả: ops/specs/wp2195-r2.md, sha256 b67fe1181ecf6c986d63613907d5ee8d62ab94cfea0d325cf3386729a47ca7fe. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay-H3: cây 93db604e (tree trùng với continuation_base f2745ad6) đã áp ops/specs/wp2195/noi-dung-r2.patch, chưa commit. Dùng để chạy. GOC\cay-B3: cây 93db604e sạch.
- GOC\do3: log Windows do người soạn chạy NGOÀI hộp cát và script chay2.ps1 đã dùng. Chỉ đọc. Đây là lời khai: đối chiếu với phần bạn tự chạy, đừng chép làm số của mình.
- GOC\rv2: nơi DUY NHẤT bạn được ghi. Muốn đột biến thì chép tệp vào đó.
- Lượt trước: ops/reviews/wp2195-r1-spec-review-1-antigravity/VERDICT.md và ops/specs/wp2195/review/verdict_lop/dac_ta-1.json trong kho.
- Không gọi mạng, không push ra ngoài, không gọi agy hay codex, không dừng tiến trình không do bạn mở, không đụng KHOA.txt.

VIỆC PHẢI LÀM. Tự đo, không tin lời khai. Tạo VERDICT.md khung ngay từ đầu và ghi dần; giữ 10 phút cuối để viết kết luận.
1. ĐỐI CHIẾU LƯỢT TRƯỚC: F01 tới F04, mỗi finding đúng một nhãn, kèm phép đo. F01: r2 bỏ gian và phan_chung; xét việc bỏ ấy có để hở điều gì mà đặc tả vẫn hứa không.
   F02: chạy lại S1 tới S7 của bạn trên cây r2, xem gd2065_kep_canh có đỏ không, và đột biến mới có chết đúng lý do không.
2. gd2065_kep_canh khai là vét cạn: kiểm lời khai rằng một lượt _chay_mot_luot chỉ có bảy kết cục cho hai nhóm ca, và kiểm luật GIET. Tìm cách sửa _gd_kep, _gd_ban_sp, _gd_ban_test,
   _gd_doi hay chay_suite cấp điểm giả mà cả bộ test lẫn NT không thấy.
3. Ca cham2181_khoa: bản vá sửa băm của chay_suite và khoá thêm hai hàm; kiểm ba điều ca ấy đòi soát có còn đúng không.
4. Đọc trọn bản vá và r2/nghiem_thu.py: chỗ nào in ok hay trả rc 0 mà không đo gì; đường nào làm mất điểm một lần giết thật; đối chiếu "Điều được hứa", L1, L2.
5. Chạy trên Windows với PYTHONPATH trỏ cay-H3\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, python -W ignore, TỪNG lệnh một: r2/nghiem_thu.py bien 0 4, một phần duong, dot_bien trên mảnh nhỏ.
   Trong hộp cát của bạn git push cục bộ hỏng nên ca goi_d4 và n1_* sẽ LECH: ghi KHÔNG ĐO ĐƯỢC cho hành vi thật. Lệnh nào quá 15 phút thì dừng; giữ tổng lượt dưới 60 phút.
6. Kiểm A1 tới A8, số đếm, hinh_dang_ke_thua, thay_doi_so_voi_r1, trần, pham_vi_e, việc của Executor. So diff r1 với r2: có đổi gì chưa khai không.
7. Chốt Windows theo thứ tự M3 cho PR mã tương lai.

Finding P2 trở lên phải có hậu quả cụ thể và cách tái hiện chạy được. Diễn đạt thì P3. Finding mới đánh số từ F05; finding mang sang giữ ID cũ.

ĐẦU RA trong GOC\rv2, UTF-8:
- VERDICT.md gồm: đối tượng, model đã chạy, ĐỐI CHIẾU LƯỢT TRƯỚC, bảng đo (lệnh, rc, đầu ra), finding, bảng lớp, bảng hướng săn (ít nhất 6), chốt Windows, phần chưa đo.
- dac_ta-2.json: verdict_lop.v1 (ADR-0069 Q5), packet_id wp2195, loai dac_ta, luot 2, doi_tuong là sha256 đặc tả r2, luc là giờ UTC thật,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2195-r2-spec-review-2-antigravity/VERDICT.md, doi_chieu đủ F01 tới F04.
  Kiểm: python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2195\review\verdict_lop\dac_ta-1.json rv2\dac_ta-2.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
