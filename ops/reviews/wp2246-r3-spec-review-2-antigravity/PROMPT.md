Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2246 r3, lượt 2 của trục dac_ta. Người viết đặc tả và bản vá là họ claude. Lượt 1 do Codex review trên r1.
r2 không có verdict: nhà cung cấp dừng lượt ấy giữa chừng. Chủ kho giao bạn kế thừa kết quả của Codex.

ĐỐI TƯỢNG. Gốc GOC = D:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246
- GOC\ws: clone tại commit 46c3cc84047ecffa046f1e9eeb650c1925e8c8df. Đặc tả: ops/specs/wp2246-r3.md, sha256 9339abe6f70bfb2ece7032d9a1739aefe4e29bdde662d3598e527f5dafc1bb90. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay: cây b890a24b26be7a3602904ea2f1eb4107c1aed50e đã áp ops/specs/wp2246/noi-dung-r3.patch, chưa commit. Dùng để chạy.
- GOC\rv3: nơi DUY NHẤT bạn được ghi. Muốn đột biến thì chép tệp vào đó.
- Lượt trước: ops/reviews/wp2246-r1-spec-review-1-codex/VERDICT.md và ops/specs/wp2246/review/verdict_lop/dac_ta-1.json trong ws.
- Lời miễn của chủ kho cho #2246 (CI Windows, full_mutant_audit, CI hậu merge; chỉ test tập trung; ca đỏ vẫn phải xử lý) là quyết định của chủ kho, không phải finding; chỉ xét đặc tả có ghi nó đúng không.
- Không gọi mạng, không push ra ngoài, không gọi agy hay codex, không dừng tiến trình không do bạn mở, không đụng KHOA.txt.

VIỆC PHẢI LÀM. Tự đo, không tin lời khai. Tạo VERDICT.md khung ngay từ đầu và ghi dần; giữ 10 phút cuối để viết kết luận.
1. ĐỐI CHIẾU LƯỢT TRƯỚC: đủ 11 finding M01, M02, F01 tới F09, mỗi finding đúng một nhãn, kèm phép đo. Chạy lại cách tái hiện của Codex trên cây r3.
2. Ba nhận xét kế thừa từ lượt bị dừng ở mục thay_doi_so_voi_r2: sửa đã đủ chưa? Biến thể "mã -1" có đúng là tương đương không?
3. Đọc phần bản vá khác r1: _gd_ban_sp, _gd_tiem, _gd_kep_mgm, _gd_kep_canh, MUTANTS, cham2181_khoa. Còn cách sửa nào của chốt kẹp cấp điểm giả mà cả hai ca canh, cham2181_khoa, MUTANTS lẫn NT đều không thấy?
   Sửa cả hàm lẫn băm trong cùng một thay đổi là việc của người review mã, không phải của ca khoá.
4. Đọc trọn r3/nghiem_thu.py và r3/pha_nghiem_thu.py: chỗ nào in ok hay trả rc 0 mà không đo gì; đường nào làm mất điểm một lần giết thật; đối chiếu "Điều được hứa", L1, L2.
5. Chạy trên Windows với PYTHONPATH trỏ cay\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, TEMP và TMP trỏ rv3, "C:\Python313\python.exe" -W ignore, TỪNG lệnh một: r3/nghiem_thu.py bien 0 5, một mảnh dot_bien, và các cách phá ngắn.
   Trong hộp cát của bạn git push cục bộ có thể hỏng nên ca goi_d4 và n1_* sẽ LECH: ghi KHÔNG ĐO ĐƯỢC cho hành vi thật. Máy ít RAM, python là 3.13. Lệnh nào quá 10 phút thì dừng; giữ tổng lượt dưới 55 phút.
6. Kiểm A1 tới A8c, số đếm, băm trong bảng tệp, hinh_dang_ke_thua (r3/ke_thua/dem_lop.py), trần, pham_vi_e, việc của Executor. So diff r1 với r3: có đổi gì chưa khai không.
7. Chốt Windows theo thứ tự M3 cho PR mã tương lai.

Finding P2 trở lên phải có hậu quả cụ thể với objective và cách tái hiện chạy được. Diễn đạt hay gợi ý làm chặt thêm thì P3. Finding mới đánh số từ F10; finding mang sang giữ ID cũ.

ĐẦU RA trong GOC\rv3, UTF-8:
- VERDICT.md gồm: đối tượng, model đã chạy, ĐỐI CHIẾU LƯỢT TRƯỚC, bảng đo (lệnh, rc, đầu ra), finding, bảng lớp, bảng hướng săn (ít nhất 6), chốt Windows, phần chưa đo.
- dac_ta-2.json: verdict_lop.v1 (ADR-0069 Q5), packet_id wp2246, loai dac_ta, luot 2, doi_tuong là sha256 đặc tả r3, luc là giờ UTC thật,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2246-r3-spec-review-2-antigravity/VERDICT.md, doi_chieu đủ 11 finding cũ. Khuôn: ws\ops\specs\wp2246\r3\ke_thua\wp2195-dac_ta-2.json.
  Kiểm: python ws\.claude\dev\packet_loop.py kiem-verdict --truoc ws\ops\specs\wp2246\review\verdict_lop\dac_ta-1.json rv3\dac_ta-2.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
