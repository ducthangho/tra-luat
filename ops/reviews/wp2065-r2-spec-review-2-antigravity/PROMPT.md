Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2065 r2, lượt 2. Người viết đặc tả và bản vá là họ claude.

ĐỐI TƯỢNG. Gốc GOC = F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065
- GOC\kho: clone tại commit bebe1437e051707f5726c98fe1d550da644c8a06. Đặc tả: ops/specs/wp2065-r2.md, sha256 fbac063933b004624e7b4878f8ffcb857a82d919d9f7838afa71ec570ca6ed11. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay-H2: cây c2bd2a89 đã áp ops/specs/wp2065/noi-dung-r2.patch, chưa commit. Dùng để chạy.
- GOC\do2: log Windows do người soạn chạy NGOÀI hộp cát (nen.log, duong.log, bien.log, dotbien.log, kq.txt) và script chay.ps1 đã dùng. Chỉ đọc.
  Đây là lời khai của người soạn: đối chiếu với phần bạn tự chạy được, đừng chép lại làm số của mình.
- GOC\rv2: nơi DUY NHẤT bạn được ghi. Muốn đột biến thì chép tệp vào đó.
- Lượt trước: ops/reviews/wp2065-r1-spec-review-1-antigravity/VERDICT.md và ops/specs/wp2065/review/verdict_lop/dac_ta-1.json trong kho.
- Không gọi mạng, không push ra ngoài, không gọi agy hay codex, không dừng tiến trình không do bạn mở, không đụng KHOA.txt.

VIỆC PHẢI LÀM. Tự đo, không tin lời khai.
1. ĐỐI CHIẾU LƯỢT TRƯỚC: F01 tới F05, mỗi finding đúng một nhãn, kèm phép đo. Chạy lại M-PATH, M-SHORT-OID, M-UPPER-OID; BoQua ở lượt 1 và 3;
   xoá hàng canh git_keo_dai và doc_tep_keo_dai rồi chấm gd2065_t_bo_goc; phá ruột _gd_kep rồi chạy nghiem_thu.py duong.
2. Xét việc bỏ phép so dấu hiệu đỏ có mở lỗ mới nào trái với mục "Điều được hứa" không. L1 và L2 đã khai là giới hạn: chỉ là finding nếu đặc tả
   nói sai về chúng.
3. Đọc bản vá r2 và nghiem_thu.py: tìm chỗ in ok hay trả rc 0 mà không đo gì; chỗ ca canh cho đột biến điểm vì giàn hỏng.
4. Chạy trên Windows với PYTHONPATH trỏ cay-H2\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, python -W ignore, TỪNG lệnh một:
   nghiem_thu.py bien 0 4, và một phần nghiem_thu.py duong. Trong hộp cát của bạn git push cục bộ hỏng nên ca goi_d4 và n1_* sẽ ra HONG: đúng thiết kế,
   ghi KHÔNG ĐO ĐƯỢC cho hành vi thật. Lệnh nào quá 15 phút thì dừng và ghi rõ; giữ tổng lượt dưới 60 phút.
5. Kiểm A1 tới A8, số đếm, mục hinh_dang_ke_thua, thay_doi_so_voi_r1, pham_vi_e, trần, việc của Executor. So diff r1 với r2: có đổi gì chưa khai không.
6. Chốt Windows theo thứ tự M3 cho PR mã tương lai.

Finding P2 trở lên phải có hậu quả cụ thể và cách tái hiện chạy được. Diễn đạt thì P3. Finding mới đánh số từ F06; finding mang sang giữ ID cũ.

ĐẦU RA trong GOC\rv2, UTF-8:
- VERDICT.md: tạo ngay từ đầu với dòng KET_LUAN: blocked, ghi dần. Khi xong gồm: đối tượng, model đã chạy, ĐỐI CHIẾU LƯỢT TRƯỚC, bảng đo (lệnh, rc, đầu ra),
  finding, bảng lớp, bảng hướng săn (ít nhất 6), chốt Windows, phần chưa đo.
- dac_ta-2.json: verdict_lop.v1 (ADR-0069 Q5), packet_id wp2065, loai dac_ta, luot 2, doi_tuong là sha256 đặc tả r2, luc là giờ UTC thật,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2065-r2-spec-review-2-antigravity/VERDICT.md, doi_chieu đủ F01 tới F05.
  Kiểm: python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2065\review\verdict_lop\dac_ta-1.json rv2\dac_ta-2.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
