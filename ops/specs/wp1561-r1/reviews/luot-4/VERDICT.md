VERDICT: changes_requested
reviewed_spec_sha256: 97f9d50fb674c9c7661b36f2c785d2161334a292d6553382d25f46bd9f60fd52
reviewed_commit: 9ce341590c255e576f8563084d5675eea6471a83
reviewed_tree: 7317596195716d89b7640439e84dc4b08af88ab7
product_base: f40e2f4885c5f3425504470fcc3355bb1be33ca4
review_round: 4/4 — ĐIỂM DỪNG cứng

Còn **2 finding P2 và 1 finding P3 trong lõi**. Không approve băm này. Đây là review đặc tả, không phải review một hiện thực wp1561. Phần đã tách không được tính là vá hoặc dùng làm lý do chặn lõi. Theo quyết định chủ kho, dừng chuỗi review ở đây và chuyển kết quả cho phiên điều phối Mission; báo cáo này không tự cấp lượt thứ năm, lease hay quyền cài.

Đã đo băm trước khi đọc; HEAD, tree và băm đặc tả khớp đầu vào. Ba script tác giả chạy lại rc 0, stdout khớp từng byte bản committed; ba băm fixture đều khớp. Điều đó không đóng được các lớp oracle/hợp đồng dưới đây.

## Finding của lõi

Vị trí là dòng của SPEC r4 đã băm ở trên. Lệnh dưới đây chạy từ thư mục chứa `src/` và `out/`, sau bước dựng base trong mục Tái chạy. Mỗi finding có đúng một slug; không nhân số finding theo số biểu hiện.

| id | severity | slug lớp | vị trí SPEC | mô tả | bằng chứng chạy được và output | gợi ý sửa |
|---|---|---|---|---|---|---|
| SP4-F01 | P2 | `mutant-oracles-non-discriminating` | Q3:100; mục tiêu 1–3:108–126; O2b/O3/O4:214–217; 236; 289–291; 326–327; 364 | Các cặp đã liệt kê có thể phân biệt theo trường, nhưng nghiệm thu vẫn bỏ sót những vi phạm lõi: (a) gọi lại evaluator/transport/`_luot_trong` rồi bỏ kết quả không đổi JSON hay số PATCH/POST; chỉ `_gop` có bộ đếm; (b) bỏ reset `nghia_vu` hoặc giữ SHA đã chọn không bị kích hoạt tại các điểm tiêm hiện có; (c) chưa thử lỗi sau `_gop` trả nhưng trước khi gắn khung. Việc bỏ mutant nghĩa vụ và khai “không có điểm tiêm” không vá SP3-F01: điểm tiêm muộn tồn tại. | `python3 -B out/evidence/probe_gaps_r4.py`: `report_equal=true`, rc `[1,1]`, PATCH `[2,2]`, POST `[1,1]`, GET `[98,142]`, số gọi evaluator thêm `[0,1]`; gọi lại `_luot_trong` cho `same_record=true`. Sáu trạng thái nghĩa vụ ở các ca sớm đều `[]`; tại `_danh_gia:766` F4b có nghĩa vụ 11-21, mutant chép nguyên không còn bằng `[]`. `probe_controls_r4.py`: F4a tại 766 có SHA e×40; tại lời gọi `viet` dòng 732, `gop[P]=dat` nhưng `kq.khung={}`. [gaps](evidence/gaps-r4.json), [biên](evidence/r4.json), [đối chứng](evidence/controls-r4.json). | Khóa Q3 bằng nhật ký/bộ đếm công việc đánh giá sau lỗi; tách I/O hợp lệ của writer khỏi transport đánh giá. Đặt ca muộn sau khi nghĩa vụ/SHA đã gán và ca giữa gộp–gắn khung; mỗi ca có mutant bỏ reset/bỏ tiến độ tương ứng. Đo gốc đạt rồi mutant đỏ đúng tên khi có mã. Không dùng việc cắt ca hoặc tổng 34 tên làm bằng chứng đóng lớp. |
| SP4-F02 | P2 | `report-contract-inconsistent` | 40–46; Q1:98; mục tiêu 2:120; `DANG`:147–152; mặc định writer:207; O5-do:220; O8a:222; lời khai 314/348 | Ba biểu hiện cùng lớp: (a) `k=T1` không phân biệt trước/sau gán attempt, nên yêu cầu giữ giá trị đã ghi và `DANG` lấy attempt nền không cho một kết quả duy nhất; (b) O5-do đặt verdict KDD/G nhưng vẫn tuyên bố §4 wp1494 không đổi, trong khi luật completed hai bậc cho `khong_dat/bien_nhan_vang`; (c) O8a chỉ đổi W5 nhưng kế thừa 2 PATCH và W6/W7/W8 của nền, trái writer §7 được đóng băng. | `probe_gaps_r4.py`: `attempt_boundary={before: null, after: 2, DANG: 2}`; `section4_O5do`: REST `completed`, luật cũ `[khong_dat,bien_nhan_vang]`, DANG `[khong_do_duoc,G]`. `probe_r4.py`, `O8a_writer_surrogate`: rc 3, PATCH 1, POST 1, `ghi={W0:vang,W2:da_gui,W3:dat,W5:chua_xac_nhan}`. [gaps](evidence/gaps-r4.json), [r4](evidence/r4.json), [§4 gốc](evidence/wp1494-r5-SPEC.md). | Biểu diễn attempt theo giá trị đã ghi, không suy từ k; hoặc khai rõ thay đổi thứ tự/giao dịch tiến độ và kiểm biên đó. Khai ngoại lệ §4 hẹp cho lượt bị ngắt, giữ S1 tổng độc lập. O8a phải ghi toàn bộ dict `ghi` và 1 PATCH/1 POST theo §7, không sửa writer để làm kỳ vọng sai thành đúng. |
| SP4-F03 | P3 | `measured-claims-not-reproducible` | 326; 349; đối chiếu với 233–234 và script `do-nen-r4/do_r4.py` | “21 hàm ca mới + 2 ca có sẵn” lẫn hai nhóm oracle với số hàm: O12a gồm sáu hàm có sẵn, O14 dùng lại một trong sáu. Lời khai dùng `do_r4.py` kiểm trạng thái thật của **mỗi cặp** không có đủ phép đo tương ứng: nhánh ghi O2b dùng predicate luôn false, thực tế không tiêm. Sai số này không phủ nhận 21 ca mới, 34 tên mutant mới hoặc các băm đúng. | `probe_gaps_r4.py`: `C2_case_functions=6`, `O14_target_in_C2=true`; sáu ca đều rc 0. `probe_controls_r4.py`: `new_case_functions=21`, `new_mutant_names=34`, `names_match_probe=true`. Chạy `do_r4.py`: `O2b_viet_d16 rc 0 ('fresh','khung_xanh')`; probe độc lập tiêm thật tại 764 cho rc 1/S1. [đếm](evidence/controls-r4.json), [log tác giả](evidence/do_r4.out). | Ghi “21 ca mới; 6 hàm có sẵn trong 2 nhóm oracle, O14 trùng một ca C2”. Gắn từng lời khai đo với điểm tiêm thực sự đã bắn và snapshot; ghi riêng replay, đo base và phần chưa thể chạy trên mã mới. |

SP4-F01 kế thừa đúng lớp có bảy biểu hiện lịch sử (§12 đã kích hoạt), không đổi tên để đặt lại bộ đếm. Lời khai “không có điểm tiêm nghĩa vụ” ở 236/364 là căn cứ sai dẫn tới lỗ nghiệm thu của SP4-F01; không đếm thêm finding P3 cho cùng biểu hiện đó.

Phép đo gọi lại evaluator là A/B trên **wrapper của base**: sau ngoại lệ, gọi lại `_phan_luot` của lượt 10 rồi bỏ kết quả và ném lại cùng lỗi. Đây là chứng minh quan sát JSON/PATCH/POST không đủ, không phải tuyên bố đã chạy một mutant của wp1561 chưa tồn tại. Việc gọi lại có thể tạo kết quả tiến độ y hệt trên fixture nhưng tốn thêm 44 GET. Không được thay yêu cầu Q3 bằng “báo cáo bằng nhau”.

Điểm tiêm nghĩa vụ dùng `sys.settrace` tại dòng 766, cùng phương pháp quan sát dòng của review 3; `LoiTiem` vẫn được catch 960 bắt, trả rc 1. Lý do “O khác rỗng không tới d16” chỉ loại điểm 764, không loại biên muộn chung 766. Không cần dữ liệu thù địch hay sửa mã base để đo điểm này.

Ở O8a, helper L9 chưa có trên base. Tôi đo riêng writer qua lưới hiện hữu với POST 403. Suy luận sang O8a dựa trên Q4 “S1 và pha ghi giữ nguyên” và §7 đóng băng; không giả vờ đã chạy helper mới. W5 lỗi thì không có W6/W7/W8 hoặc PATCH thứ hai. Mutant đổi rc 3→1 có sai khác, nhưng nếu ca gốc đã đỏ vì đòi 2 PATCH thì không được tính mutant chết đúng lý do.

## BẢNG ĐỐI CHIẾU SP1/SP2/SP3 → r4 (§8.3)

Mỗi hàng có đúng một nhãn cho phần lõi, hoặc `TÁCH ĐÚNG` khi toàn bộ finding nằm ngoài lõi. “ĐÃ VÁ THẬT” ở đây là sửa nghĩa vụ trong **đặc tả**, không xác nhận mã sản phẩm đã được vá. Ba verdict lịch sử tại `review-1/`, `review-2/`, `review-3/` khớp byte bản committed; nguồn băm lịch sử giữ nguyên, không đặt lại lớp khi thu hẹp.

| finding nguồn | nhãn r4 | phép đo độc lập / phần còn mở / phần tách |
|---|---|---|
| SP1-F01 | **VÁ HỜ** | Lõi đã bỏ quyền xoá phép con vì “refactor quá mức”, giữ nguyên N(10/20), bốn lượt và sáu phép KDG + T4. Tuy nhiên chưa chốt được biên attempt của L4 (null→2; SP4-F02), chưa đủ các phép kiểm lõi nêu ở SP4-F01; không nhận đóng toàn lớp. X0–X6 và T6/T7 được tách đúng theo quyết định mới, không tính là vá. |
| SP1-F02 | **VÁ HỜ** | So nguyên dict, bốn lượt, C10/definition/attempt, T4, G và rc chính xác đã sửa các phản chứng cũ; 49 replay của 34 tên mới đổi quan sát. Q3 vẫn cho vi phạm gọi lại lọt qua quan sát; ca reset muộn còn thiếu (SP4-F01). |
| SP1-F03 | **VÁ HỜ** | Ngoại lệ §5, trước E, khung đóng tay và L9 được khai. Nhưng `DANG`/§4 và mặc định writer vẫn mâu thuẫn; ba phản chứng SP4-F02. |
| SP1-F04 | **ĐÃ VÁ THẬT** | RV5 là mục tiêu 5/O14 bắt buộc, đúng 7198022915. Đột biến cũ trên ca đích 0→0 (SỐNG); phép so độc lập chính xác 0→3 đúng tên. Không dùng waiver SHA cũ để bỏ việc; r132/r133 và quyết định lượt 4 thắng trần chung r96. |
| SP1-F05 | **ĐÃ VÁ THẬT** | Mỗi trục ngân sách có nguồn/đơn vị; duyệt băm, miễn/nâng trần gắn E2; lặp chỉ buộc tự xét lại, không tự thành E1. Quyết định chủ kho trong đầu vào cấp đúng lượt 4/4. |
| SP1-F06 | **VÁ SINH LỖI MỚI** | Giờ giữ chỗ cũ bỏ; AST bốn return S1 trước E + một sau; ba khai ADR 0/128/1 đều đúng. R4 sinh lời khai sai số hàm có sẵn và phạm vi script kiểm cặp, SP4-F03. |
| SP2-F01 | **VÁ HỜ** | Ba fixture a/b/do có nền đúng, mã thoát so `==`; 3→1 trong O8a làm đổi rc. Nhưng O8a gốc có kỳ vọng writer không đạt; các lỗ Q3/reset muộn còn mở. Các phần TC9/TC10 thuộc X1–X6 đã tách đúng, không được tính sửa xong. |
| SP2-F02 | **TÁCH ĐÚNG** | Toàn bộ X6, đầu ra tối thiểu/tuần tự hoá, giữ ghi và va khoá đã được khai chuyển ở 77–85; không có nghĩa vụ xử lý X6 mới trong lõi r4. Không cấp tín dụng “đã vá”. |
| SP2-F03 | **VÁ HỜ** | Mâu thuẫn T4 cũ đã sửa thật: 628 gán T4 dat, 702–704 trả trước E nếu T4 hỏng; `t4_khong_danh_gia` đổi giá trị. Cùng lớp hợp đồng vẫn mở ở attempt, §4/O5-do và O8a (SP4-F02). |
| SP2-F04 | **VÁ SINH LỖI MỚI** | Windows r96 chỉ B3, 1 ca + 4 mutant socket, con trỏ RV5→mục tiêu 5 đều đúng hiện tại. R4 thêm sai đơn vị 2 ca và phạm vi đo script, SP4-F03. |
| SP2-F05 | **ĐÃ VÁ THẬT** | 295 chỉ hỏi E1 khi hết phương án có phép đo, E3 khi chứng minh mâu thuẫn quyết định chủ kho; không còn “lặp ⇒ E1” vô điều kiện. Ngân sách 4/4 có thẩm quyền riêng từ đầu vào. |
| SP3-F01 | **VÁ HỜ** | O11c nay có D1 thật 4 phần tử trước E; O5-do có T2 `khong_dat`, T3 đã dat. Nhưng bỏ mutant nghĩa vụ không đóng nghĩa vụ reset: điểm 766 tồn tại; Q3 và các biên muộn vẫn thiếu quan sát (SP4-F01). O5-T7, O7 theo tầng và O10e tách đúng, không tính là vá. |
| SP3-F02 | **TÁCH ĐÚNG** | `su_kien` sau W6/trước W7 thuộc X4; va khoá thuộc X6. Đều được khai ở 79–85, không lẫn với giao thức writer vốn giữ nguyên. |
| SP3-F03 | **VÁ HỜ** | Metadata/T6/T7 và phán quyết sau T7 đã tách đúng, ngoại lệ §6(c) khai đủ. Phần lõi vẫn còn chỉ số k không biểu diễn attempt; §4 vẫn chưa có ngoại lệ cho O5-do (không phải biên sau T7); SP4-F02. |
| SP3-F04 | **VÁ SINH LỖI MỚI** | 21 ca mới đếm đúng; F4b R có ba khung; dòng 628/637/702–704/741/764 đúng. Câu 349 lại gọi hai nhóm thành hai ca, câu 326 khai quá phạm vi phép đo; SP4-F03. |

## BẢNG LỚP

Ba lớp có finding mới, gồm **8 biểu hiện** đã gom: SP4-F01 có 3 nhóm thiếu quan sát/biên; SP4-F02 có 3 mâu thuẫn; SP4-F03 có 2 lời khai. Không cộng lại biểu hiện giữa các lớp. Bốn lớp còn mở ở lượt 3 chưa có lớp nào được xác nhận đóng **toàn phạm vi lịch sử**: ba lớp tiếp tục mở, lớp bảo toàn bằng chứng có phần tách và phần lõi còn phụ thuộc hợp đồng/kiểm chứng. Không dùng việc thu hẹp mẫu số để báo tỷ lệ vá tốt hơn.

| slug | biểu hiện đã quét / nguồn | severity cao nhất còn mở trong lõi | phép kiểm đóng lớp |
|---|---|---|---|
| `mutant-oracles-non-discriminating` | SP1-F02/SP2-F01/SP3-F01 + bốn biểu hiện wp1494; từng cặp O1a–O14, no-op, D1/E, phép đỏ, gộp, reset, Q3, L9, writer, rc, marker, RV5/MOI; SP4-F01 | P2 | Mỗi cặp có trạng thái tại điểm tiêm, trường thực sự đổi và gốc đạt→mutant rc 3 đúng tên. Quan sát gọi lại bằng bộ đếm; ca muộn kích hoạt reset nghĩa vụ/SHA và gộp đã trả. Không tính lỗi setup/rc 4 hay ca gốc đỏ. |
| `evaluation-report-evidence-dropped` | RV4-F01/OOS-01/SP1-F01/SP2-F02/SP3-F02; quét L1–L4/L9/C1–C3 và ranh giới §6(c)/Q1/Q4/O8b | Chưa đóng; phần lõi liên quan SP4-F01/F02, không mở thêm finding trùng | Giữ bản ghi đã xong nguyên dict, giữ từng kết quả thuộc lõi đã ghi; mọi mất bằng chứng được khai đúng. Kiểm đủ biên đã nêu; phần X/T6/T7 phải giữ nợ ở successor, không gọi là đã sửa. |
| `report-contract-inconsistent` | SP1-F03/SP2-F03/SP3-F03; bảng thay thế §3/4/5/6/7/9, mục tiêu 1–6, TOI_THIEU/DANG, mọi oracle; SP4-F02 | P2 | Mỗi snapshot và fixture chỉ suy ra một object/rc/nhật ký ghi. Ngoại lệ §4 cho interrupted row phải minh thị; attempt theo dữ liệu đã ghi; writer O8a theo §7. |
| `measured-claims-not-reproducible` | SP1-F06/SP2-F04/SP3-F04; hashes, nguồn/giờ, số ca/mutant/khoá, R, con trỏ, trạng thái điểm tiêm, budget, socket; SP4-F03 | P3 | Sinh danh mục có đơn vị, đối chiếu tổng và số hạng; lưu log điểm tiêm đã bắn; không gán tín dụng đo hiện tại cho timestamp lịch sử hoặc mã chưa có. |
| `precedent-over-rule` | SP1-F04 và biểu hiện r2 do Mission ghi; RV5/M8/M1, r132/r133/r96/ADR-0055, M3/M5/M6/M8/M9/M12 | Không mở finding | Giữ việc RV5 bắt buộc, miễn đúng SHA; quyền cấp lượt cụ thể thắng tiền lệ. Đã kiểm tài liệu, chưa kiểm thi hành trên H mới. |
| `ad-hoc-owner-checkpoint` | SP1-F05/SP2-F05; mọi chỗ dừng/hỏi ở Trạng thái, Ngân sách, luật dừng, lịch sử, chưa đo | Không mở finding | Mỗi trần có đơn vị/authority; kỹ thuật do tác giả quyết; chỉ hỏi khi có điều kiện E thật. Hard stop 4/4 là quyết định chủ kho, không phải checkpoint mới do reviewer đặt. |
| `bounded-evaluation-order-dependent` | E theo id, cạn tổng, d99/d14, I/O đánh giá sau lỗi, đối chứng writer | Không mở finding riêng | D14 giữ khung, fail-closed không dùng lượt xanh để hồi phục S/SHA/watermark; lỗ quan sát I/O đã tính ở SP4-F01. |
| `gate-input-under-declared` | Tiêu chí 21, M1/M9, P3 offline | Không mở finding | Khai đủ P3 khi có H, M1 xét mọi P0–P2; không dùng K5 rc0 thay toàn bộ điều kiện merge. |
| `agent-recorded-debt` | Quyền miễn và phần kế nhiệm | Không mở finding | Không tự ghi nợ/miễn P2. Phần tách có authority của chủ kho; không tạo lease hay ghi GitHub trong review này. |

## Đo lại lời khai và nền fixture

Script tác giả đã được đọc, không chỉ chạy: F4a bắt đầu từ `gh("vang","vang")`, thêm 10/20 vào F và 30/40 vào P, attempt của 20 bằng 2, thay definition bằng giá trị C10 `not_measured` rồi **đóng gói lại** biên nhận. F4b chỉ thêm gốc 11-21 và đóng tay 11-28. F4a-do đổi lượt 10 thành gói thiếu biên nhận; không thay cả fixture bằng một báo cáo tự viết. Mọi thao tác Git chuẩn bị base ở clone ngoài `src/`.

| lời khai / đối tượng | phép đo | kết quả |
|---|---|---|
| SPEC r4, HEAD, tree, không shallow | SHA-256 trước đọc; `git rev-parse`; đo lại trong `measure_claims.py` | Khớp header. `--is-shallow-repository=false`; `origin/master=f40e2f4885c5f3425504470fcc3355bb1be33ca4`. |
| Mã sản phẩm base | băm blob và tệp clone | `14b5bea083d239fc94fcb3dcac61d419675421eef77b639dec736e238cd5e264` |
| Test base | cùng phép đo | `b76093710feeeffb8f2853304980d9cc5c6870cb4a945af35cae6d74ed3f48bb` |
| Đặc tả wp1494 r5 tại a819291… | `git show` và SHA-256 | `345520e199ba7072c2bea92b876a3db1877cabce7969f82a379bb078d1dc2e4d` |
| Đặc tả r3 tại 29a9ce373e0e72b1270cea5f05e3e306542434f0 | `git show` và SHA-256 | `32c0fd59a169c190dfd514eed1257162fccb6250c796349f8e58c77910d890c9`; khớp tiền tố lịch sử. |
| r132 tại 18c6c3649c6d6b246f857cd35a45950af989c469 | so băm với nguồn origin đã fetch | `487218c7fd1c080a941eb82c83bfd8741738d415a76bb73e54a0946777557bd1`, bằng bản đọc từ ref Mission. |
| ADR-0053/0055/0060 ở ba dòng khai | tồn tại ở OID, vắng ở cha, số lần trong first-parent origin/master | Mỗi ADR **0 / 128 / 1**; mỗi khai xuất hiện đúng một lần; không khai ADR-0052 thay 0055. |
| `do_sha.py` | chạy trên clone base, so stdout committed | rc 0, stderr 0 byte, khớp byte; SHA stdout `55eea77b4a72917f9e16bd8c0dba5da863df5c42157678c9281f27b50171526a`. |
| `do_luoi.py` | như trên | rc 0, stderr 0, khớp byte; SHA stdout `e2446ae23632d03b4200cdff81e8c440e53d5ada0e0dd2bab0f5562d6e00912c`. |
| `do_r4.py` | như trên | rc 0, stderr 0, khớp byte; SHA stdout `71118861fd676b317acbc504daa19d785698a5114eaf7da9b9be34f07320a1aa`. O2b trong script **không tiêm**, không cấp tín dụng cho lời khai đo từng cặp. |
| Bốn điểm “nền ĐỎ” 192–198 | `_phan_luot` thứ 3 trên a/b; `khung_cron` sau D1; `_t7` đầu trên do | Cả bốn: rc 1, S=`(khong_do_duoc,danh_gia_nem)`, mã chi tiết G, `khung={}`, 2 PATCH/1 POST. Ca chứng nhân O1a/O1b/O11c/O5-do đều rc 3 `DO:<đúng tên>`. |
| Số ca/đột biến mới | mở rộng O5 thành bốn hàm; trích tên ở cột mutant | **21 hàm mới**, **34 tên mới + 1 RV5**; **49 cặp** cho 34 tên, thêm một cặp RV5. **23 đơn vị oracle** gồm 21 mới + 2 nhóm cũ; không phải 23 hàm độc lập. Sáu hàm cũ là hợp O12a/O14. Nếu chỉ thêm danh mục này, 481+21=502 ca và 293+35=328 mutant; đây là số suy ra, không phải kết quả chạy H. |
| R của F4b | snapshot trước E và báo cáo | Ba khung 11-21, 11-28, 12-05; P=12-05, F=12-12, gốc watermark=11-14. |
| Số khoá | đếm dict từ báo cáo thực và hợp đồng | Ba báo cáo nền đều 20 khoá đỉnh; bản ghi lượt 20 có 10 khoá, các lượt còn lại 9; `TOI_THIEU`/`DANG` 9; `phep` 7; nhịp tim **12** khoá, không được thêm marker. |
| T4, attempt, D1/E | blob base và trace | `_luot_trong` 625–629, T4=dat tại **628**; T1 trả rồi mới gán attempt tại **637**; T4 fail trả trước E tại **702–704**; D1 gọi 705; `kc` gọi `khung_cron` tại **712**; E được lập 719–720, vòng E tại 721. |
| Return và các đường muộn | AST + dòng base | Return S1 **704/707/711/717** trước E, **734** sau E; `_phan_luot` 631–671, `_danh_gia` 694–767. Gán `dong_den` và `nghia_vu` cùng dòng **741**; d16/viet tại **764**; SHA gán **765**; biên 766 có nghĩa vụ/SHA thật. Catch 960–963; d14 tại 968–969; main dumps 1054. |
| `695916e` so base | so byte hai tệp và MOI | Hai tệp đích bằng nhau; registry chỉ thêm 1 dòng ở phần khác, regex MOI cho test này bằng nhau. |
| Registry cũ | liệt kê tên thủ công + sinh từ d-tag | **293 tên, 293 phân biệt**, gồm 9 tên `rv4_*`/`f04_*`. C2 có 6 tên, đều rc 0. Không dùng 293 để chứng minh từng mutant mới. |
| Bộ nền đầy đủ | `python3 -B <base>/ops/canh_tuoi_audit_test.py` | rc 1, **480/481 ca**, **289/293 mutant**, tự kiểm phân hạng 5/5; một ca socket và bốn mutant phụ thuộc thiếu phép đo do PermissionError. Không báo 481/481 hay 293/293. |
| MOI | phát lại regex trên số bằng nhau và số lệch | Chấp nhận cả tổng cũ và tổng tăng khi tử=mẫu; từ chối ca lệch và mutant lệch. Không cần sửa registry để tăng tổng; bốn dòng cuối vẫn là hợp đồng. |
| RV4 numstat | diff dac537e…→6ffb936… | Mã +16/−5; test +30/−0. Không suy kích thước wp1561 từ số tiền nhiệm. |
| Ruff | probe version + pin workflow | 0.15.15; hai dòng pin 196/1098 đúng. Bare lint **not_run**; delta trên H chưa có **not_measured**. Không ghi “Ruff passed”. |
| Giờ đo lịch sử | đối chiếu câu và hiện vật; không có time travel | 03:09:48Z, 03:56:22Z, 04:59:45Z và message 04:57:52Z là lời khai lịch sử. Rerun hiện tại ghi **2026-12-03T05:07:36.636785Z**, bộ nền 05:09:21.696983Z, claims 05:13:31.346951Z. Không dùng rerun để xác thực độc lập giờ tác giả đã chạy. |
| Kích thước +60–110/+230–340 | phép cộng và loại số | Tổng dự kiến +290–450; tác giả đã ghi SUY. Chưa có mã H, chưa có numstat thực để kết luận vượt trần hay xin nâng trần. |

Băm nguồn Mission/r5/OOS-01 và commit của từng ref được lưu đầy đủ trong [sources.json](evidence/sources.json); các con trỏ mã và r3 ở [source-checks-r4.json](evidence/source-checks-r4.json). Kết quả hiện tại không thay thế mốc lịch sử tác giả tự khai.

| fixture | S / rc | SHA audit; watermark | nghĩa vụ, gộp và băm toàn báo cáo |
|---|---|---|---|
| F4a / N_a | fresh / khung_xanh; **0** | e×40; 11-28→12-05, lúc 19:17:00Z | O=[]; P,F đều dat, mỗi khung 2 lượt. SHA-256 **cd3b8ea399c6205d6e57c6b52b574fe848d952a7c0b39de73e12849426e81b5e**. |
| F4b / N_b | stale_or_missing / slot_cu_chua_dong; **1** | null; 11-14→11-14, lúc 19:17:00Z | O=[{khung:2026-11-21T19:17:00Z,gop:vang}]; 11-21 rỗng, 11-28 dong_tay, P/F dat. SHA-256 **838a95290c186000d1dd190a0dba1eef7210e2de0d684857510bb3032091f281**. |
| F4a-do / N_d | fresh / khung_xanh; **0** | a×40; 11-28→12-05, lúc 19:17:00Z | Lượt 10 T2=[khong_dat,bien_nhan_vang], T5/T6 KDG, T7 dat; verdict khong_dat. SHA-256 **83cc63bc29386f1d5d9168957b1c088557cda789e3e3e2fb6fd4bab0852386e1**. |

Cả ba nền có `ghi={W0:vang,W2:da_gui,W3:dat,W5:da_gui,W6:dat,W7:da_gui,W8:dat}`, 2 PATCH/1 POST. Lượt 20 giữ attempt 2, C10, definition đầy đủ; thứ tự E=10,20,30,40. Các ngày trong bảng rút gọn đều là năm 2026, tháng 11/12 như SPEC; đây là **thời gian fixture**, không phải lịch sử một lượt GitHub thật.

## Soát từng hàng oracle

**B** = chạy/trace trên base. **R** = phát lại đúng thay đổi quan sát trên hợp đồng JSON suy ra từ trạng thái B. R **không phải** chạy mutant sản phẩm mới. `ĐỎ đúng tên` dưới đây là ca chứng nhân độc lập dùng `TinHieuChotCa`, rc 3, có log `DO:<tên ca của SPEC>:`; không cấp tín dụng cho rc 4. Chi tiết từng snapshot, tên ca, mismatch và 49 cặp ở [r4.json](evidence/r4.json); danh mục gọn ở [oracle-pairs.tsv](evidence/oracle-pairs.tsv).

17 ca tiêm hiện hữu đo được đều đỏ trên base khi kiểm hợp đồng lõi đầy đủ. Hai ca đối chứng O12b/O13 phải xanh trên base và đã xanh. O7/O8a phụ thuộc helper mới nên không thể tuyên bố đã có nền đỏ đúng tên. Bảng dưới ghi riêng giới hạn đó.

| hàng | trạng thái thật / tồn tại điểm tiêm | đột biến và quan sát | tính đóng, nền đỏ và kết luận |
|---|---|---|---|
| O1a | B: vào `_phan_luot` lượt 30, đã có N(10/20), chưa có phép của 30; E đủ 4. | `l1_khung_rong`→khung; `l1_bo_luot_cuoi`→40; `l1_doi_attempt`→20.attempt; `l1_bo_c10`→C10/definition; `l1_chua_chay_khong_dat`→phep40; `t4_khong_danh_gia`→T4; `l1_gop_bia_dat`→F.gop. | 7 R true→false, trạng thái kích hoạt đúng. Dict/thứ tự đóng theo TOI_THIEU/N; ĐỎ đúng `n2_nem_sau_hai_luot`. Q3 vẫn thiếu quan sát riêng. |
| O1b | B: như O1a nhưng R ba khung, đóng tay 11-28; tại điểm tiêm nghĩa vụ **[]**. | `l1_bo_dong_tay`→11-28; `l1_bo_khung_rong`→11-21; `l1_rong_vang`→gop11-21. | 3 R true→false; ĐỎ đúng `n2_nem_sau_hai_luot_b`. Mutant nghĩa vụ cũ bị bỏ, không được tính đã vá; cần ca muộn. |
| O2a | B: cùng điểm O1a; base đã fail-closed S1/SHA null/watermark cũ. | `l1_ra_fresh`→S; `l1_chon_sha`→SHA e×40; `l1_tien_dong_den`→12-05. | 3 R true→false. Chỉ các trường riêng của hàng **đã xanh trên base**; chứng nhân đầy đủ đỏ `n2_nem_khong_xanh` nhờ yêu cầu khung/marker chung. Không lấy độ đỏ ấy làm bằng chứng riêng reset muộn. |
| O2b | B: `viet` tại caller 764; kq.dong_den=12-05; SHA vẫn null; nghĩa vụ []; P/F đã gộp dat. | `l3_giu_dong_den_muon`→12-05 thay 11-28; `l2_gop_moi_khung_kdd`→gộp P/F. | 2 R true→false; ĐỎ đúng `n2_nem_muon`. Điểm tồn tại và reviewer tiêm thật; script tác giả không tiêm điểm này. Không đo reset SHA đã có. |
| O3a | B: `_gop` đầu của P, bốn lượt xong, chưa có gộp. | `l2_khung_rong`→khung; `l2_goi_lai_gop`→counter 0→2 và gộp dat. | 2 R phân biệt; ĐỎ đúng `n2_nem_trong_gop_1`. Counter đã là quan sát cần thiết; chưa chạy counter mutant của helper mới. |
| O3b | B: `_gop` thứ hai của F; P đã gộp/gắn dat. | `l2_gop_moi_khung_kdd`→P.gop dat→KDD. | R phân biệt; ĐỎ đúng `n2_nem_trong_gop_2`. Dấu … được đóng bởi “lượt như O3a”. Chưa phủ biên gộp trả nhưng chưa gắn khung. |
| O4 | B: `_da_dong` đầu F4b; khung rỗng **đã gộp vang**, khung đóng tay giữ nguyên; nghĩa vụ vẫn []. | `l3_khung_rong`→khung; `l3_xoa_phep`→phep; `l2_gop_moi_khung_kdd`→11-21.gop vang→KDD. | 3 R phân biệt; ĐỎ đúng `n2_nem_sau_khung`. Ca này không đo reset nghĩa vụ khác rỗng. |
| O5-k1 | B: vào `_t2` của 10, T1 dat, attempt **1** đã gán. | `l4_bo_luot_dang_chay`→10; `l4_bo_attempt`→null; `l4_ghi_cuoi_ham`→T1 KDG. | 3 R phân biệt; ĐỎ đúng `n2_nem_giua_luot_k1`. Tại chính điểm này DANG đóng; không đại diện biên trước gán attempt. |
| O5-T1 | B: vào `_t2` của 20; T1 dat, attempt2, N10 xong. | `l4_ghi_cuoi_ham`, `l4_xoa_phep_da_do`→T1; `l4_phep_sau_thanh_dat`→T2. | 3 R phân biệt; ĐỎ đúng `n2_nem_giua_luot_T1`. Trạng thái T1 ở dòng637 là biên lõi khác chưa có ca. |
| O5-T2 | B: vào `_t3` của20; T2 dat. | Hai mutant mất phép→T2; `l4_phep_sau_thanh_dat`→T3. | 3 R phân biệt; ĐỎ đúng `n2_nem_giua_luot_T2`. |
| O5-T3 | B: vào `_t5` của20; T3 dat. | Hai mutant mất phép→T3; `l4_phep_sau_thanh_dat`→T5. | 3 R phân biệt; ĐỎ đúng `n2_nem_giua_luot_T3`. |
| O5-T5 | B: vào `goi_tieu_dung` của20; T5 dat, T6 KDG, chưa có C10 metadata. | Hai mutant mất phép→T5; `l4_phep_sau_thanh_dat`→T6. | 3 R phân biệt; ĐỎ đúng `n2_nem_giua_luot_T5`. Các biên dở T6/T7 đã tách có khai. |
| O5-do | B: vào `_t7` của10; T2 đỏ, T3 dat, T5 bỏ qua, T6 không chạy, T7 chưa trả. | `l4_xoa_phep_da_do`→T3; `l4_phep_do_thanh_dat`→T2 đỏ→dat. | 2 R phân biệt; ĐỎ đúng `n2_nem_giua_luot_do`. Tuy nhiên hợp đồng verdict toàn cục **không đóng** vì §4 không được khai thay, SP4-F02. Không đẩy mâu thuẫn này sang “sau T7”. |
| O7 | Helper khối dựng bằng chứng mức module **chưa có trên base**. | `l9_go_khoi_bat`→LoiTiem2 lan; `l9_tron_ma_goc`→G; `l9_marker_giu_luot`→marker. | Hai thay đổi giá trị R phân biệt; đường gỡ catch chỉ mô hình hoá, cần ca bắt hẹp thật trên H. Hợp đồng tối thiểu đóng nếu helper mới đúng; **chưa đo đỏ đúng tên**, không bịa điểm tiêm base. |
| O8a | Helper L9 chưa có; B đối chứng writer qua lưới + POST403 cho 1 PATCH/1 POST, rc3, ghi chỉ W0/W2/W3/W5. | `l9_nuot_loi_ghi`→rc3→1, R phân biệt. | **Không đóng**: mặc định2PATCH/W6–W8 trái base/§7. Ca đúng phải có gốc đạt trước khi ghi mutant chết. Chưa đo helper/đỏ đúng tên. SP4-F02. |
| O8b | B: wrapper lượt30 ném và đặt đồng hồ giả quá hạn trước d99; d14 đổi mã, writer vẫn chạy. | `l9_d14_xoa_khung`→khung. | R phân biệt; ĐỎ đúng `n2_nem_d14`. Marker string giữ; mất lớp ngoại lệ gốc đã khai ở82, thuộc phần tách. |
| O11a | B: T4 nổ, chưa D1/E. | `c1_marker_vang`→marker vắng. | R phân biệt; ĐỎ đúng `n2_nem_truoc_e_t4` **do marker**, khung{} đúng cả base. Không dùng mutant dựng từ D1 tại điểm chưa có D1. |
| O11b | B: `_liet_ke` D1 nổ, chưa dữ liệu D1 trả/E. | `c1_marker_vang`→marker. | R phân biệt; ĐỎ đúng `n2_nem_truoc_e_d1`, lý do như O11a. |
| O11c | B: đầu `kc` dòng712, D1 đã trả **4** phần tử, E chưa được chấp nhận. | `c1_bia_luot_tu_d1`→khung từ{} thành có lượt. | R phân biệt, không còn no-op SP3; ĐỎ đúng `n2_nem_sau_d1_truoc_e`. |
| O12a | B: 6 ca `n2_can_tn_*` có sẵn, tất cả rc0. | 9 tên `rv4_*`/`f04_*` trong293, probe riêng [c2-mutants.json](evidence/c2-mutants.json) ghi GIẾT đúng tên; RV5 là mutant bổ sung ởO14. | Đối chứng **xanh**, không phải ca mới cần đỏ trên base. Không cộng O14 thành hàm cũ thứ7. |
| O12b | B: không ném, đồng hồ qua hạn trước d99, khung=N_a, mã hết ngân sách, marker vắng. | `moi_luon_ghi_luoi`→marker có. | R phân biệt; chứng nhân `n2_d14_thuong` rc0 trên base. Đúng là ca hồi quy xanh. |
| O13 | B: ba hash đúng; S1 `qua_nhieu_khung_can_soat` không marker; hai PATCH của O1a có nhịp tim12khoá, validator trảNone. Thêm marker vào heartbeat khiến `nhip_tim_tap_khoa`. | `moi_luon_ghi_luoi`→hash; `nhip_mang_luoi`→heartbeat/tập khoá (bổ sung phép đo thật trong controls-r4). | Đối chứng xanh trên base; chứng nhân phần S1/heartbeat `n2_thuong_khong_doi` rc0. Trường hợp heartbeat bị validator chặn phải ghi đúng nguyên nhân, không gọi replay JSON là chạy mutant. |
| O14 | B: ca có sẵn `n2_can_tn_chua_danh_gia` ánh xạ KDG và khong_dat về cùng dấu. | `rv5_khong_danh_gia_thanh_khong_dat`: chạy mutant base thật **0→0, SONG**. Phép so độc lập chính xác cho **0→3**, `DO:review_placeholder_exact:unstarted T1 exact state/code`. | Nghĩa vụ siết oracle đúng và bắt buộc. Chưa có bản sửa ca đích chính thức trên H để xác nhận mutant chết đúng ca đó. Các replay TC của r1 còn trong file legacy là dữ liệu lịch sử, **không áp cho r4**. |

Không thấy no-op của 34 **tên được giữ** theo những thay đổi quan sát đã viết; kết luận này có giới hạn R, đặc biệt O7/O8a. Vấn đề còn chặn là những vi phạm không được quan sát ở SP4-F01 và ca gốc/luật không nhất quán ở SP4-F02. Không được suy “49 replay khác nhau” thành “34 mutant sản phẩm đã bị giết”. O6/O9/O10 và O5-T6/T7 không còn là hàng r4; xem phần tách.

## Quét đường lõi và ranh giới bảo toàn

| đường | phép kiểm độc lập trên base | kết luận về phạm vi / ca còn thiếu |
|---|---|---|
| L1 | lỗi trước lượt30 giữ hai lượt trong biến tiến độ, base xuất khung{}; a/b phân biệt khung rỗng/đóng tay; N20 có attempt2/C10/definition | Hợp đồng nguyên dict đã rõ; O1a/b kiểm đúng dữ kiện. Việc gọi lại evaluator nhưng bỏ kết quả còn lọt quan sát, SP4-F01. |
| L2 | gộp lần1/lần2; thêm biên `viet` caller732 khi gop[P]=dat mà kq.khung={} | O3a/b có ca cho lỗi trong `_gop`; chưa có ca đúng biên dựng khung **sau** `_gop` trả. Bản cài chỉ chụp kq sẽ mất gộp đã tính; vẫn thuộc lõi, không phải tầng nguyên tử L9 đã tách. |
| L3 | `_da_dong` đầu; d16/viet764; trace766 trên a/b | O4/O2b giữ khung và reset watermark. Không có ca nghĩa vụ đã khác rỗng hoặc SHA đã khác null; cần hai đối chứng muộn. SP4-F01, không được chuyển các reset này sang successor. |
| L4 | vào T2/T3/T5/T6 trên20; vàoT2 trên10; vàoT7 trên10 đỏ; trước/sau637 | Các điểm phép con trong bảng đều tồn tại; đã có trạng thái đỏ không bị chuẩn hoá thànhdat. Biên attempt null→2 còn mâu thuẫn và thiếu ca. Metadata/T6/T7 tách đúng; **attempt vẫn ở lõi**. |
| L9 | đọc hợp đồng fallback một khối; đo writer độc lập | Cho mất khung khi chính dựng bằng chứng nổ đã khai §6(b)/Q4. Không kéo lại ba tầng đã tách. Helper chưa có là giới hạn đo hợp lý; O8a writer sai kỳ vọng vẫn là lỗi lõi. |
| C1 | T4, D1, đầukc712; thêm HINH_D1 và trướcE719 | Trước E chưa có tập lượt được chấp nhận; khung{} được khai. O11c nay thực sự phân biệt dựng từ D1 đã về. T4/D1/HINH/R return sớm không phải đã đo lượt rồi mất. |
| C2 | sáu ca cạn tổng; từng mutant rv4/f04; RV5 phụ trợ | Giữ kiểm hồi quy cũ, sửa riêng oracle RV5; X0 ngoại lệ trong dựng bù đã được khai tách. Không bỏ C2 vì X0 tách. |
| C3 | d14 thường không marker; d14 sau lỗi có marker, đổi mã và phải giữ khung | O12b xanh base, O8b đỏ đúng tên. Mất lớp ngoại lệ gốc tại d14 được khai rõ ở82 và đã được chủ kho cho tách mô hình object. |

Không phát hiện thêm một cơ chế mất bằng chứng **không khai** ở ranh giới §6(c), Q1, Q4, O8b. Không đồng nghĩa đã xác nhận đóng lõi: ba khoảng biên/quan sát SP4-F01 và hợp đồng SP4-F02 vẫn phải giải quyết. Các phần không thể dựng trên base do mã mới chưa có được phân biệt với lời khai sai rằng base không có điểm tiêm.

## Ngân sách và điểm hỏi

Nguồn đã đọc: r132, r133 trên ref Mission được cung cấp; `mission-r96.json`; ADR-0053/0055/0060/0067; quyết định thu hẹp và lượt 4/4 trong yêu cầu **trực tiếp của chủ kho**. r132 cho #1561 song song N2; write set N2 hiện là `.claude/dev/ci_dang_ky_test.py` và các tệp đo KHE tùy chọn, không giao hai tệp của #1561.

| trục / điểm hỏi | thẩm quyền và kết quả đối chiếu |
|---|---|
| Soạn spec 4, review spec4 | r132 cấp2; r133 tăng thành3; chủ kho trong đầu vào cấp lần cuối4. Số “đã dùng3” là trước lượt này; sau bàn giao là **4/4**. Không dùng trần6 r96 để tự mở review. |
| Executor3; review mã3; connector2 | Khớp r132 dòng28, đơn vị độc lập. Không cộng các trục thành một trần khác. Số đã dùng0 là lời khai trạng thái packet, chưa phải audit toàn bộ lịch sử gọi dịch vụ. |
| Codex/PR | ADR-0055 khai đúng OID, trần10. Đây không thay quyền cấp review đặc tả4/4 hoặc connector2. |
| CI PR3, rerun1; full_m9=1 | Đúng r132; M9 yêu cầu đúngH hoặc miễn của chủ kho. Không dispatch để kiểm trong review spec. |
| Windows | r132 theoM3; r96 ghi local **B3 only**. R4 không mượn lượt B3 cho#1561. H cần Windows thì phải có lượt được cấp/miễn đúngH, E2. |
| Duyệt băm / cấp lease | r132/r133 và quyết định mới: chỉ sau approve, chủ kho duyệt băm E2 rồi Mission ghi revision cài. Hiện chưaapprove; không có cơ sở cấp lease. |
| Kích thước | ADR-0053: hai tệp nằm trong trần6tệp/450dòng thêm; ước lượng không tự kích hoạt nâng trần. Chỉ khi numstat thật vượt450 mới xin E2. |
| Tái diễn §12 | Dừng để tự xét lại cách làm; E1 chỉ khi không còn phương án có phép đo; E3 khi bằng chứng mâu thuẫn quyết định chủ kho. Không biến số lần lặp thành câu hỏi tự động. Các gợi ý sửa trong review vẫn có phép đo, không tuyên bố E1 mới. |
| Nền lệch; miễnP3/M9; hếtngân sách | Nền lệch trước hết báo điều phối, không tự gắn E3; miễn/nâng quyền là E2. M1 vẫn cấm merge khi cònP0–P2, không suy từK5. |

Chưa có revision Mission ghi quyết định thu hẹp trong các nguồn cung cấp. Tôi dùng quyết định trong prompt làm authority cho **review này**, không khẳng định đã có đăng ký successor/receipt cài trong kho. Cụm “Mission ghi revision tương ứng / Mission đăng ký” ở18/77 chưa được xác nhận là hành động đã hoàn tất; phải giữ trạng thái chưa đo, không lấy nó làm lease. Điều này không biến quyết định trực tiếp đã có thành một yêu cầu hỏi lại chủ kho.

Đã đọc nguồn OOS-01 và hai comment được yêu cầu bằng GitHub GET: [đính chính M8](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7196507884), [miễn RV5-F01 và hướng sửa](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7198022915). Nội dung xác nhận OOS-01 phải xử lý, và miễn RV5 trên SHA cũ không rút nghĩa vụ siết phép so ở packet này. Bản đọc lưu [github-comments-current.json](evidence/github-comments-current.json). Không gọi API ghi.

## Thuộc phần tách

Các mục sau **không tính vào verdict của lõi**, không được đổi nhãn thành đã vá. Authority là quyết định E1 thu hẹp trong đầu vào; destination `NO-1561-ANH-CHUP-TIEN-DO`, đăng ký Mission chưa được chứng thực trong kho.

| biểu hiện / finding nguồn | ranh giới r4 và phần phải giữ trong successor |
|---|---|
| X0 dựng bù sau cạn tổng nổ | 61/78 khai rõ. C2 đường cạn tổng bình thường vẫn ở lõi; tách exception ở `_luot_trong` không cho phép bỏ C2 hoặc gọi lại `_luot_trong` trong lưới. |
| X1–X5, SP3-F02 phần sự kiện | 62/79/84 khai rõ lỗi sau đánh giá, writer/dựngbc. Sự kiện đã xác minh sauW6 trướcW7 vẫn là phản chứng lịch sử chưa vá. O8a chỉ dùng lỗi HTTP bình thường của writer nên vẫn là đối chứng lõi. |
| X6, SP2-F02 và SP3-F02 phần va khoá | 63/80/84: serialise, các mức làm sạch và va khoá chuyển successor. Phản chứng va khoá chỉ mô tả bằng lời: tên thay thế có thể trùng khoá chuỗi vốn có và mất một giá trị. Không dựng đầu vào thù địch. |
| T6/T7 và metadata, SP3-F03 ngoài lõi | §6(c),81,Q1: `canh_bao`, `moc_tuoi`, `dinh_danh_definition`, trạng thái T6 dở và verdict sauT7 của lượt đang chạy đã khai giảm bảo toàn. Không dùng chúng mở finding lõi. **Lượt đã hoàn tất** vẫn phải giữ nguyên tất cả metadata; **run_attempt** và phép T1/T2/T3/T5 của lượt dở vẫn ở lõi. |
| Luoi object/ma_goc khi d14 thắng | 82 khai lớp ngoại lệ gốc không còn ởO8b. Mất này được owner cho tách, không chấm thêm P2 lõi; C3 giữkhung/fail-closed vẫn phải đạt. |
| Dựng nguyên tử theo tầng / SP3-F01 ngoài lõi | 83/85: O7-t1/t3, O5-T7, O10e chuyển; Q4 một khối có ngoại lệ mấtkhung rõ. Không yêu cầu r4 phục hồi thiết kế ba tầng. |

Không có hàng nào bị gán `TÁCH SAI` chỉ vì phạm vi đã nhỏ lại. Lời khai “không đo được reset nghĩa vụ” không thuộc danh mục được owner tách; nó được xử lý như lỗ lõi SP4-F01. Mâu thuẫn §4 của O5-do xảy ra **trước khi T7 trả**, nên phần tách “phán quyết sau T7” không che được SP4-F02.

## KHÔNG ĐO ĐƯỢC

- Mã wp1561/H chưa tồn tại: chưa chạy actual mutant mới, helper L9 O7/O8a, thử gỡ catch trên helper ấy, red→green sau vá, Ruff delta, registry gate trênH, numstat/commit-message gate, M3/M9/K5/K6/K7, Windows, lease hoặc merge. Tiêu chí tương lai không được đánh dấu đạt chỉ vì đặc tả có câu đó.
- Socket thật bị sandbox từ chối: `n16_socket_that`, `f02_nen_han`, `f02_nen_han_bien`, `f02_nen_socket`, `f02_nen_loi`. Giữ rc1 của bộ nền và output PermissionError; không xin hoặc tìm cách vượt sandbox.
- Hành vi tiêm lỗi trên GitHub schedule thật: không chạy; toàn bộ fixture dùng transport giả. Hai GitHub GET chỉ đọc nguồn quyết định.
- Giờ tác giả từng chạy và thời điểm message04:57:52Z không có biên nhận runtime độc lập trong review; rerun xác nhận nội dung/kết quả hiện tại, không chứng thực đồng hồ lịch sử.
- Revision Mission cho quyết định thu hẹp/đăng ký successor chưa có trong nguồn được giao. Authority trực tiếp cho phạm vi và lượt4 là yêu cầu chủ kho; không suy tồn tại receipt downstream.
- Danh tính thực tế: reviewer là OpenAI Codex trên API/tool surface của phiên này; shell Linux, Python3.13.18, Git2.43.0. `runs/475168e5/run.json` cho run_id `475168e53f4949c8993e99b0f9cd4700`; đó là hiện vật launcher cục bộ, không tự chứng minh model phục vụ. `model_phuc_vu=KHONG_DO_DUOC`, `effort_phuc_vu=KHONG_DO_DUOC`; yêu cầu “gpt-6-astra, suy luận cao nhất” không thay runtime receipt. Không giả danh cấu hình yêu cầu thành cấu hình đã đo. Executor của spec khai Claude/cloud; không có runtime executor mới để đo cặp thi hành.
- Sandbox thực tế `workspace-write`, approval `never`, network restricted. `src/` được giữ chỉ đọc bằng quy trình của phiên, không tuyên bố có mount read-only. Không có snapshot **nội dung mọi ignored file đầu phiên**, nên không thể chứng minh bất biến toàn bộ ignored theo hai mốc §8.2. Có băm SPEC, HEAD/tree, tracked/untracked sạch đầu/cuối và kiểm cuối riêng; giới hạn này không phải finding của đặc tả. Snapshot cũng không chứng minh lịch sử chưa từng ghi-rồi-hoàn-nguyên.
- Không dựng dữ liệu thù địch. Các phản chứng cấu trúc ngoài phạm vi chỉ mô tả bằng lời; dữ liệu chạy đều là fixture JSON thường.

## Tái chạy và phạm vi hiện vật

Các script reviewer và kết quả nằm trong `out/evidence/`. Clone tạm đã dùng ở ngoài `src/`; clone đó đã được dọn khi kết thúc (biên nhận ở `cleanup.json`). `scratch-path.txt` lưu đường lịch sử và được `prepare_base.py` cập nhật khi tái chạy. Những lệnh sau dựng môi trường mới rồi chạy các phép liên quan; không cần ghi `src/`:

```bash
python3 -B out/evidence/prepare_base.py
TASK_BASE="$(cat out/evidence/scratch-path.txt)/base"
python3 -B src/ops/specs/wp1561-r1/do-nen-r3/do_sha.py "$TASK_BASE"
python3 -B src/ops/specs/wp1561-r1/do-nen-r3/do_luoi.py "$TASK_BASE"
python3 -B src/ops/specs/wp1561-r1/do-nen-r4/do_r4.py "$TASK_BASE"
python3 -B out/evidence/probe_r4.py "$TASK_BASE"
python3 -B out/evidence/probe_gaps_r4.py
python3 -B out/evidence/probe_controls_r4.py "$TASK_BASE"
python3 -B out/evidence/probe_c2_mutants.py "$TASK_BASE"
python3 -B out/evidence/probe_oracles_legacy.py "$TASK_BASE"
python3 -B out/evidence/measure_claims.py
python3 -B "$TASK_BASE/ops/canh_tuoi_audit_test.py"
```

Lệnh bộ nền cuối có rc1 trong sandbox này vì socket. Các probe riêng phải rc0; rc0 của script probe chỉ nói nó hoàn tất phép đo, không phải đặc tả approve. Muốn kiểm một cặp cụ thể, xem `row`, `mutant`, `field`, `before`, `after` trong r4.json và đối chiếu snapshot cùng hàng; các ký hiệu ngoại lệ G được tính lúc chạy, không ghim tên module từ một lượt import khác.

Đã đọc các hướng dẫn bắt buộc: `AGENTS.md`, `CLAUDE.md`, ba skill `soan-spec`, `work-packet`, `cross-review`; protocol §3.2/§4/§7/§8/§8.3/§12; ADR0053/0055/0060/0067; wp1494r5 §3/4/5/6/7/9 và bảng mutant; ba review trước; nguồn Mission và OOS-01. Các chỉ dẫn không thay quyền chỉ đọc trong yêu cầu này. Báo cáo được ghi tăng dần trong quá trình review, không có commit/push/API ghi/dispatch.

Kiểm cuối tại 2026-12-03T05:32:20.168765+00:00: HEAD/tree/SPEC và hai tệp đích giữ nguyên; `git diff`, index, tracked/untracked và danh sách ignored cuối đều sạch. Clone tạm riêng đã xoá, giữ `out/`. Xem [kiểm chỉ đọc](evidence/final-readonly-check.json) và [biên nhận dọn nháp](evidence/cleanup.json). Không có commit, push, API ghi hoặc dispatch.
