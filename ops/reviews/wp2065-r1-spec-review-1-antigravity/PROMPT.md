Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Bạn là reviewer độc lập (họ gemini) của ĐẶC TẢ wp2065 r1, lượt 1. Người viết đặc tả và bản vá là họ claude.

ĐỐI TƯỢNG
- Thư mục gốc GOC = F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065
- GOC\kho: clone tại commit be9e16dc668bdd343e31421550a9f2e7a2a1d2c0. Đặc tả: ops/specs/wp2065-r1.md, sha256 9685658f0d8596caa06b4f989afbbdcfb0d6755c03e2489af4899da33eaebfd1. Kiểm hai giá trị này trước; lệch thì ket_luan blocked.
- GOC\cay-H: cây c2bd2a89 đã áp ops/specs/wp2065/noi-dung-r1.patch, chưa commit. Dùng để chạy.
- GOC\rv1: nơi DUY NHẤT bạn được ghi. Không sửa kho, không sửa cay-H; muốn đột biến thì chép tệp vào rv1.
- Không gọi mạng, không push, không gọi agy hay codex, không dừng tiến trình nào không do bạn mở, không đụng KHOA.txt.

BỐI CẢNH
Giàn chấm đột biến cấp điểm GIET cho ca sr1985_ đỏ vì sự cố hạ tầng. Bảy lượt review trước tìm ra cùng một lớp acceptance-observation, mỗi
lần vá một đường lại hở đường khác. Đặc tả này chọn chạy kẹp: đột biến, gốc, đột biến. Hồ sơ cũ: git show 964b57ca:ops/specs/kiem-dong-wp-spec-ref-7-r3.md
và các VERDICT.md ở 964b57ca:ops/reviews/kiem-dong-wp-spec-ref-7-spec-review-1-codex (và -2-, -3-).

VIỆC PHẢI LÀM. Tự đo, không tin lời khai của đặc tả.
1. Đọc đặc tả, bản vá và mã quanh _chay_mot_luot, _gd_kep, chay_suite, _gd_tiem, _gd_kep_mgm, _sr_cham_ha_tang trong cay-H.
2. Tìm một sự cố đơn (đúng định nghĩa ở mục "Điều được hứa") vẫn ra GIET. Tìm cả trường hợp lời hứa sai về câu chữ. L1 và L2 đã khai là giới hạn:
   chỉ là finding nếu đặc tả nói sai về chúng hoặc chúng dễ xảy ra hơn mức đặc tả nói.
3. Tìm đột biến thật bị từ chối điểm một cách hệ thống (dấu hiệu đỏ không ổn định giữa hai lượt).
4. Chạy trên Windows, PYTHONPATH trỏ cay-H\.claude\dev, PYTHONUTF8=1, PYTHONDONTWRITEBYTECODE=1, dùng python -W ignore:
   - kho\ops\specs\wp2065\bon_duong.py <GOC\cay-H>  (A2)
   - kho\ops\specs\wp2065\rang.py k 4 với k = 0,1,2,3  (A3)
   - kho\ops\specs\wp2065\dot_bien.py <vài tên gd2065_>  (A4, ít nhất ba tên)
   - chay_suite cho gd2065_kep_mgm và sr1985_cham_ha_tang  (một phần A5)
   Chạy TỪNG lệnh một, không song song: phiên khác đang dùng máy và máy ít RAM. Mỗi phép ghi lệnh, rc và dòng ra thật. Không chạy được thì ghi KHÔNG ĐO ĐƯỢC kèm lỗi thật.
5. Kiểm nghiệm thu A1 tới A8: phép nào không đỏ được, sai số đếm, hay sai thứ tự theo ADR-0072. Kiểm số đếm ở do_nen, G2, A3, A5.
6. Kiểm pham_vi_e (ADR-0067), trần (ADR-0053, 0055, 0069), hinh_dang_ke_thua, luat_dung, việc của Executor, so sánh phương án.
7. Chốt Windows theo thứ tự M3 cho PR mã tương lai.

Lớp đã có tên trong hinh_dang_ke_thua thì dùng đúng slug ấy, chỉ khi đúng là cùng lớp. Finding P2 trở lên phải có hậu quả cụ thể và cách
tái hiện chạy được. Chỗ chỉ là cách diễn đạt thì P3.

ĐẦU RA trong GOC\rv1, ghi UTF-8:
- VERDICT.md: tạo ngay từ đầu với dòng KET_LUAN: blocked, ghi dần. Khi xong gồm: đối tượng (SHA, sha256), model đã chạy, bảng đo (lệnh, rc, đầu ra),
  finding, bảng lớp, bảng hướng săn (ít nhất 6 hướng), chốt Windows, phần chưa đo.
- dac_ta-1.json: bản ghi verdict_lop.v1 theo docs/adr/0069-dung-som-vong-va.md Q5, packet_id wp2065, loai dac_ta, luot 1, doi_tuong là sha256 đặc tả,
  reviewer {provider: google_antigravity, model_family: gemini}, nguon ops/reviews/wp2065-r1-spec-review-1-antigravity/VERDICT.md, doi_chieu [].
  Kiểm bằng: python kho\.claude\dev\packet_loop.py kiem-verdict rv1\dac_ta-1.json
Dòng không rỗng cuối cùng của VERDICT.md đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
