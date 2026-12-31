Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2065 r3, lượt 3. Người viết đặc tả và bản vá là họ claude.

ĐỐI TƯỢNG. Gốc GOC = F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065
- GOC\kho: clone tại commit e11300e31d6fd60a6c61b745bc2a3f63fd4898e0. Đặc tả: ops/specs/wp2065-r3.md, sha256 cb0b4bfeefdd77c8c1e8ac742186ab4ea0a6d350ffd2a49800a75705dfaa643e. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay-H3b: cây c2bd2a89 đã áp ops/specs/wp2065/noi-dung-r3.patch, chưa commit. Dùng để chạy.
- GOC\do3b: log Windows do người soạn chạy NGOÀI hộp cát (duong.log, bien.log, gian.log, dotbien.log, kq.txt) và script chay.ps1 đã dùng. Chỉ đọc.
  GOC\do3: log của bản vá r3 nháp trước đó (dotbien đỏ 6/10), và nen.log. Chỉ đọc.
  Đây là lời khai của người soạn: đối chiếu với phần bạn tự chạy được, đừng chép lại làm số của mình.
- GOC\rv3: nơi DUY NHẤT bạn được ghi. Muốn đột biến thì chép tệp vào đó.
- Lượt trước: ops/reviews/wp2065-r1-spec-review-1-antigravity/VERDICT.md, ops/reviews/wp2065-r2-spec-review-2-antigravity/VERDICT.md
  và ops/specs/wp2065/review/verdict_lop/dac_ta-1.json, dac_ta-2.json trong kho.
- Không gọi mạng, không push ra ngoài, không gọi agy hay codex, không dừng tiến trình không do bạn mở, không đụng KHOA.txt.

VIỆC PHẢI LÀM. Tự đo, không tin lời khai.
1. ĐỐI CHIẾU LƯỢT TRƯỚC: F01 tới F06, mỗi finding đúng một nhãn, kèm phép đo. Trọng tâm F02 (chạy lại B1a tới B1f trên cây r3, tự tiêm bằng
   mã của bạn chứ không chỉ gọi nghiem_thu.py gian) và F06.
2. Xét phép kẹp của ca canh: bộ test gốc nạp mới từ HERE làm người chấm; `_gd_doi` đổi lớp ở biên hai module; thư mục tạm riêng tự dọn.
   Tìm đường cho đột biến gd2065_ hay sr1985_ được điểm vì giàn hỏng, và đường giết thật bị mất điểm.
3. Đọc bản vá r3 và r3/nghiem_thu.py: tìm chỗ in ok hay trả rc 0 mà không đo gì.
4. Độ dài đường dẫn trên Windows (LongPathsEnabled = 0): kiểm lời khai của đặc tả về giới hạn 260 ký tự.
5. Chạy trên Windows với PYTHONPATH trỏ cay-H3b\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, python -W ignore, TỪNG lệnh một:
   nghiem_thu.py bien 0 4, và một phần nghiem_thu.py duong. Trong hộp cát của bạn git push cục bộ hỏng nên ca goi_d4 và n1_* sẽ ra HONG: đúng thiết kế,
   ghi KHÔNG ĐO ĐƯỢC cho hành vi thật. Lệnh nào quá 15 phút thì dừng và ghi rõ; giữ tổng lượt dưới 60 phút.
6. Kiểm A1 tới A8, số đếm, mục hinh_dang_ke_thua, thay_doi_so_voi_r2, pham_vi_e, trần, việc của Executor. So diff r2 với r3: có đổi gì chưa khai không.
7. Chốt Windows theo thứ tự M3 cho PR mã tương lai.

Finding P2 trở lên phải có hậu quả cụ thể và cách tái hiện chạy được. Diễn đạt thì P3. Finding mới đánh số từ F07; finding mang sang giữ ID cũ.

ĐẦU RA trong GOC\rv3, UTF-8:
- VERDICT.md: tạo ngay từ đầu với dòng KET_LUAN: blocked, ghi dần. Khi xong gồm: đối tượng, model đã chạy, ĐỐI CHIẾU LƯỢT TRƯỚC, bảng đo (lệnh, rc, đầu ra),
  finding, bảng lớp, bảng hướng săn (ít nhất 6), chốt Windows, phần chưa đo.
- dac_ta-3.json: verdict_lop.v1 (ADR-0069 Q5), packet_id wp2065, loai dac_ta, luot 3, doi_tuong là sha256 đặc tả r3, luc là giờ UTC thật,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2065-r3-spec-review-3-antigravity/VERDICT.md, doi_chieu đủ F01 tới F06.
  Kiểm: python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2065\review\verdict_lop\dac_ta-2.json rv3\dac_ta-3.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
