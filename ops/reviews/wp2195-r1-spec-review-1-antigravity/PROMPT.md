Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2195 r1, lượt 1. Người viết đặc tả và bản vá là họ claude.
wp2195 là packet kế nhiệm của wp2065 (đã dừng cứng). Đây là packet mới nên không có mục ĐỐI CHIẾU LƯỢT TRƯỚC trong verdict_lop,
nhưng VERDICT.md phải có mục riêng nói F02 và F07 của wp2065 lượt 3 đã được giải quyết thật chưa, kèm phép đo.

ĐỐI TƯỢNG. Gốc GOC = F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195
- GOC\kho: clone tại commit cb288ebb3f0c9dec5184ee37c01a492e73a33dda. Đặc tả: ops/specs/wp2195-r1.md, sha256 3e048974c4fe5ac07d141943b369ff07d9a4f273d0c1b9df7fbaa7a6e18f13b9. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay-H: cây 6504f715 đã áp ops/specs/wp2195/noi-dung-r1.patch, chưa commit. Dùng để chạy. GOC\cay-B: cây 6504f715 sạch.
- GOC\do1: log Windows do người soạn chạy NGOÀI hộp cát và script chay.ps1 đã dùng. Chỉ đọc. Đây là lời khai: đối chiếu với phần bạn tự chạy, đừng chép làm số của mình.
- GOC\rv1: nơi DUY NHẤT bạn được ghi. Muốn đột biến thì chép tệp vào đó.
- Verdict cũ: ops/reviews/wp2065-r3-spec-review-3-antigravity/VERDICT.md trong kho.
- Không gọi mạng, không push ra ngoài, không gọi agy hay codex, không dừng tiến trình không do bạn mở, không đụng KHOA.txt.

VIỆC PHẢI LÀM. Tự đo, không tin lời khai. Tạo VERDICT.md khung ngay từ đầu và ghi dần; giữ 10 phút cuối để viết kết luận.
1. F02 cũ: phá nhánh kẹp của ca canh trong chay_suite theo cách của bạn (ít nhất ba cách, có cách khác với NT phan_chung), chạy nghiem_thu.py gian trên vài hàng:
   phép nào vẫn in ok là finding. Tìm chỗ khác trong nghiem_thu.py in ok hay trả rc 0 mà không đo gì.
2. Ca gd2065_kep_canh và bốn đột biến gd2065_t_canh_*: ca có đo thật không, đột biến có chết đúng lý do không, còn cách sửa nào của nhánh kẹp cấp điểm giả mà cả bộ test lẫn NT đều không thấy.
3. Đọc trọn bản vá: đường nào cho đột biến được điểm vì giàn hỏng, đường nào làm mất điểm một lần giết thật; đối chiếu mục "Điều được hứa", L1, L2.
4. F07 cũ: tính độ dài đường dẫn của lượt nền, lượt đột biến và hai lượt kẹp trên Windows (LongPathsEnabled = 0).
5. Tương thích với #2188 (doi_ten_rieng, ca trung2188_*) và phần giao nhau đã khai với #2181.
6. Chạy trên Windows với PYTHONPATH trỏ cay-H\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, python -W ignore, TỪNG lệnh một: nghiem_thu.py bien 0 4, một phần duong và phan_chung.
   Trong hộp cát của bạn git push cục bộ hỏng nên ca goi_d4 và n1_* sẽ LECH: ghi KHÔNG ĐO ĐƯỢC cho hành vi thật. Lệnh nào quá 15 phút thì dừng; giữ tổng lượt dưới 60 phút.
7. Kiểm A1 tới A8, số đếm, hinh_dang_ke_thua (sáu lớp, mỗi lớp 2), trần, pham_vi_e, việc của Executor.
8. Chốt Windows theo thứ tự M3 cho PR mã tương lai.

Finding P2 trở lên phải có hậu quả cụ thể và cách tái hiện chạy được. Diễn đạt thì P3. Finding đánh số từ F01.

ĐẦU RA trong GOC\rv1, UTF-8:
- VERDICT.md gồm: đối tượng, model đã chạy, mục F02/F07 cũ, bảng đo (lệnh, rc, đầu ra), finding, bảng lớp, bảng hướng săn (ít nhất 6), chốt Windows, phần chưa đo.
- dac_ta-1.json: verdict_lop.v1 (ADR-0069 Q5), packet_id wp2195, loai dac_ta, luot 1, doi_tuong là sha256 đặc tả r1, luc là giờ UTC thật,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2195-r1-spec-review-1-antigravity/VERDICT.md.
  Kiểm: python kho\.claude\dev\packet_loop.py kiem-verdict rv1\dac_ta-1.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
