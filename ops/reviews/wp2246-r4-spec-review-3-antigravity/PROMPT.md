Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp, kể cả khi rỗng. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2246 r4, lượt 3 của trục dac_ta. Người viết đặc tả và bản vá là họ claude.
Lượt 2 (r3) đã approve, 0 finding. r4 khai là chỉ đổi nền, một giá trị băm trong bản vá, và hai dòng nghiệm thu (A1 bỏ patch-id, A8c ghi rõ). Việc chính của bạn là kiểm lời khai ấy.

ĐỐI TƯỢNG. Gốc GOC = D:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246
- GOC\ws: clone tại commit 7c92a2a13ee30b7f90e87081cc444845d68e564f. Đặc tả: ops/specs/wp2246-r4.md, sha256 b8a47605d957bccb70de5c0c2ea3ee760b51c0d21245d2a1bb6f8f676e98fe35. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay: cây 5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef (head PR #2253, chưa vào master) đã áp ops/specs/wp2246/noi-dung-r4.patch, chưa commit. Dùng để chạy.
- GOC\rv4: nơi DUY NHẤT bạn được ghi. Muốn đột biến thì chép tệp vào đó.
- Lượt trước: ops/reviews/wp2246-r3-spec-review-2-antigravity/ (VERDICT.md, GHI-CHU.md) và ops/specs/wp2246/review/verdict_lop/dac_ta-2.json trong ws.
- Lời miễn của chủ kho (CI Windows, full_mutant_audit, CI hậu merge) là quyết định của chủ kho, không phải finding; chỉ xét đặc tả có ghi nó đúng không.
- Không gọi mạng, không push ra ngoài, không gọi agy hay codex, không dừng tiến trình không do bạn mở, không đụng KHOA.txt.

VIỆC PHẢI LÀM. Tự đo, không tin lời khai. Tạo VERDICT.md khung ngay từ đầu và ghi dần.
1. So diff hai bản vá noi-dung-r3.patch và noi-dung-r4.patch, và hai đặc tả r3, r4: liệt kê MỌI khác biệt; có khác biệt nào chưa khai không.
2. Kiểm giá trị băm mới của _legacy_main đúng với mã trong cay, và cham2181_khoa còn bắt được một sửa đổi ở _legacy_main.
3. Tương tác với thay đổi của wp2192 trong 5e472a8f (git diff của commit ấy so với b890a24b26be7a3602904ea2f1eb4107c1aed50e trên packet_loop.py và packet_loop_test.py): có làm sai chốt kẹp, hai ca canh, mỏ neo đột biến hay nghiệm thu không.
4. A1 không còn patch-id: phép blob có đủ không. Điều kiện cấp lease ở mục thay_doi_so_voi_r3 có chặt không.
5. Chạy trên Windows với PYTHONPATH trỏ cay\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, TEMP và TMP trỏ rv4, "C:\Python313\python.exe" -W ignore, TỪNG lệnh một: r4/nghiem_thu.py bien 2 25, các ca cham2181_, trung2188_, moc_, gd2065_kep_canh, và các cách phá ngắn của r4/pha_nghiem_thu.py.
   Hộp cát của bạn có thể làm hỏng git push cục bộ: khi đó ghi KHÔNG ĐO ĐƯỢC. Máy ít RAM. Lệnh nào quá 10 phút thì dừng; giữ tổng lượt dưới 30 phút.
6. Kiểm băm trong bảng tệp, r4/ket-qua-linux.txt, r4/ke_thua/dem_lop.py, và cách đếm revision theo ADR-0069 Q2 (r2 không có bản ghi verdict).

Finding P2 trở lên phải có hậu quả cụ thể với objective và cách tái hiện chạy được. Diễn đạt thì P3. Finding mới đánh số từ F10.

ĐẦU RA trong GOC\rv4, UTF-8:
- VERDICT.md gồm: đối tượng, model đã chạy, ĐỐI CHIẾU LƯỢT TRƯỚC (lượt trước 0 finding), bảng khác biệt r3 so r4, bảng đo (lệnh, rc, đầu ra), finding, bảng lớp, bảng hướng săn (ít nhất 4), chốt Windows, phần chưa đo.
- dac_ta-3.json: verdict_lop.v1 (ADR-0069 Q5), packet_id wp2246, loai dac_ta, luot 3, doi_tuong là sha256 đặc tả r4, luc là giờ UTC thật,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2246-r4-spec-review-3-antigravity/VERDICT.md.
  Kiểm: python ws\.claude\dev\packet_loop.py kiem-verdict --truoc ws\ops\specs\wp2246\review\verdict_lop\dac_ta-2.json rv4\dac_ta-3.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
