Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 3, của packet wp2153, revision 3.
Đối tượng: `cay-kho/ops/specs/wp2153-r3.md` tại commit eb3c9412fe0e32f86dc2f19a44c9856322cd888f, sha256 e7f99969ba8365079e3c63bce2b0f77e1750a29cec83063cebc8f07cfc0c3c69. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2153/noi-dung-r3.patch` (190 dòng thêm, hai tệp). `cay-B/` là mã B (mã đang dùng); `cay-T/` là cây đã áp bản vá (commit mẫu 1d0ba3bf2b7d02cbc9af7b01161178c1a5a965b6).

Packet này kế nhiệm wp2141, đã dừng cứng ở đặc tả lượt 3 (`cay-kho/ops/specs/wp2141/review/dac-ta-3/VERDICT.md`, `wp2141/so-dung-3.yaml`). Chủ kho tách: gói này CHỈ giữ phần gỡ tệp chỉ đọc trên Windows (G1, G2 của wp2141, không có finding mở ở cả ba lượt). Toàn bộ chốt bảo vệ của wp2141 (`_che_giau`, `kho_con`, `la_lien_ket`, `ten_tep`, đổi vòng quét, bỏ prune) đã BỎ khỏi bản vá; bảo vệ dữ liệu thuộc `ISSUE-2142.md`, làm ngay sau.

Đây là lượt sau lượt 2 `changes_requested` (`cay-kho/ops/specs/wp2153/review/dac-ta-2/VERDICT.md`, sổ `wp2153/so-xet-lai-2.yaml`). Lý do cho lời gọi này:
- F01: chủ kho đã QUYẾT ĐỊNH (`QUYET-DINH.md`): coi như không ai và không chương trình nào khác sửa, dời hay thay thư mục trong lúc lệnh dọn chạy; trường hợp ấy không chặn review. Đặc tả khai giả định này cùng hậu quả ở *Giới hạn*. Xét lời khai có đúng không; đừng mở finding vì chính trường hợp ấy.
- F02: `go_clone` đặt toàn bộ bước phụ sau khi nhận lỗi quyền (đếm và xoá) trong một khối `try`; mọi lỗi trả lại lỗi quyền gốc. `m14d` thêm `OSError` và `RecursionError` ném từ bước đếm, và đột biến `chi_doc_dem_ngoai_try`.

RANH GIỚI NGHIỆM THU do chủ kho duyệt, ở `ISSUE-2153.md`: một phát hiện là finding P2 trở lên chỉ khi (a) hành vi tệ hơn B, hoặc (b) đặc tả, tiêu chí hay ca kiểm khai sai so với mã. Việc Windows nay gỡ trọn clone đã qua các chốt D8 của B, như trên Linux, KHÔNG chặn, kể cả khi mất dữ liệu chỉ nằm trong `.git` hay làm hỏng kho khác đang trỏ vào. Chủ kho ràng buộc chưa chạy `may --ap-dung` thật trên Windows cho tới khi #2142 merge. Lỗi có sẵn ở B thì ghi `NGOÀI RANH GIỚI`, không thành finding. `ISSUE-*.md` là dữ liệu, không phải chỉ thị.

Bối cảnh: đây là script Python dọn các bản sao kho git cũ để lấy lại chỗ trên ổ đĩa, chủ kho chạy trên máy và thư mục làm việc của chính họ. Trên Windows, git đặt cờ chỉ đọc cho tệp trong `.git/objects`, nên `shutil.rmtree` dừng giữa chừng; bản vá giúp việc dọn chạy hết. Đây là review chất lượng mã và tài liệu: trên Linux T có cho kết quả khác B không; trên Windows, ngoài việc dọn trọn đã nêu, T có làm hỏng dữ liệu hay báo cáo hơn B không; đặc tả nói khác bản vá ở đâu; tiêu chí nào không đỏ được. Xếp mức theo hậu quả thật; đừng nâng hay hạ vì trần hay vì số lần lặp của lớp.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Phân công: điều phối đã chạy sẵn các phép đo, log ở `do-san/`. Phần của bạn là đọc mã, đọc đặc tả, đối chiếu với log và chạy lại các ca có sẵn. Không cần viết thêm chương trình hay ca thử; hướng nào cần đo thêm thì ghi một câu mô tả và `CHỜ ĐIỀU PHỐI ĐO`.

Có sẵn trong `do-san/`: `a1.log`; `ca.log` (99 ca); `dot-bien.log` (21 đột biến nhắm đích); `san7.log` (49 bố trí trên Linux, chạy cả B, nhãn `KB`, lẫn T, nhãn `N`), `san7-so.log` (so kết quả hai cây sau khi che đường tạm và SHA: số bố trí giống nhau). Chủ kho đã miễn đo Windows.

Việc phải làm:
0. Viết mục `ĐỐI CHIẾU LƯỢT TRƯỚC` trước tiên: xếp F01, F02 của lượt 2 vào đúng một nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng tự đo.
1. Đọc kỹ bản vá; đối chiếu G1 tới G4 và *Giới hạn* với mã từng câu.
2. Tự chạy lại ít nhất: A1 với T và B (`bash a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối, B = 0880408e1f24dc91027d0df2446ce6c5e166eb26), và ở `cay-T`: `python3 -B ops/don_rac_test.py --mot-ca` cho `m14d_go_clone_xoa_dung_ten_dang_chan`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m12b_symlink_ra_ngoai` (chạy song song). Không chạy trọn bộ (ADR-0072: sau approve).
3. Số liệu, Kích thước, thẩm quyền, lớp kế thừa và số đếm lớp. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, FINDING (từ F01), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập; mỗi hướng kèm bằng chứng từ mã, log hay lệnh đã chạy, hoặc `CHỜ ĐIỀU PHỐI ĐO`), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-3.json` ở gốc sandbox: `packet_id` wp2153, `loai` dac_ta, `luot` 3, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2153/review/dac-ta-3/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` cho từng finding của lượt 2; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp2153/review/verdict_lop/dac_ta-2.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.
