VERDICT: changes_requested
reviewed_spec_sha256: 32c0fd59a169c190dfd514eed1257162fccb6250c796349f8e58c77910d890c9
reviewed_commit: 29a9ce373e0e72b1270cea5f05e3e306542434f0

product_base: f40e2f4885c5f3425504470fcc3355bb1be33ca4
reviewed_tree: b75066bfeb920b0482c34825388491bc00ad5e0e

**Lượt 3/3: còn 3 finding P2 và 1 finding P3, thuộc 4 lớp; không approve.** Không phát hiện P0/P1. Đây là review đặc tả, chưa có mã wp1561. Bảng oracle đã sửa nhiều biểu hiện cũ, nhưng chưa đóng lớp: một số đột biến không đổi quan sát trên chính fixture được giao; chốt ngoài còn bỏ bằng chứng; `DANG` chưa có nghĩa nhất quán ở mọi biên.

**Điểm dừng cứng r133:** giao kết quả này cho điều phối Mission để xử lý theo quyết định chủ kho. Không có lượt 4 trong uỷ quyền hiện tại; verdict không cấp quyền sửa mã, cấp lease hay mở thêm review.

Reviewer: OpenAI Codex qua API, công cụ shell Linux; Python 3.13.18, Git 2.43.0. Model/effort phục vụ và session/run ID độc lập: `KHONG_DO_DUOC`; không coi tên model trong yêu cầu là biên nhận runtime. Sandbox thực tế là `workspace-write`, không phải cơ chế cưỡng chế read-only riêng cho `src/`. Tôi tuân thủ phạm vi chỉ đọc nguồn, ghi probe/kết quả trong `out/` và bản sao tạm ngoài `src/`; không commit, push, GitHub write hay dispatch.

Đã đo băm SPEC trước khi đọc và xác nhận HEAD. Các dòng SPEC dưới đây thuộc đúng băm ở đầu; dòng mã thuộc base `f40e2f4`. Đã đọc các nguồn bắt buộc: `CLAUDE.md`, `AGENTS.md`, ba skill `soan-spec`/`work-packet`/`cross-review`, protocol §3.2/4/7/8/8.3/12, ADR-0053/0055/0060 (M1–M12)/0067; đối chiếu thêm ADR-0062/0063, wp1494 r5 và bảng đột biến, review tiền nhiệm, r132/r133/r96 và hai comment chủ kho chỉ qua công cụ GET.

## 1. Finding theo lớp

Lệnh trong bảng chạy từ thư mục có `src/`. Trước khi tái chạy probe cần dựng base bằng `python3 -B out/evidence/prepare_base.py`. Hướng sửa dưới đây là đề xuất kỹ thuật cho điều phối, **không phải yêu cầu mở lượt 4**.

| id | severity | slug lớp | vị trí SPEC | mô tả và tác động | bằng chứng chạy được, output | gợi ý sửa: chỗ / cách / kiểm / rủi ro |
|---|---|---|---|---|---|---|
| SP3-F01 | P2 | `mutant-oracles-non-discriminating` | Quy ước 165–167; O1b/O2b 204/206; O5 211; O7 213–215; O10e 229; O11 230–231; luật chung 236 | Đòi mọi mutant đổi trường trên ca đích nhưng có mutant không thể đổi: giữ `nghia_vu` ở O1b/O2b vẫn là `[]`; O5 sau T7 không còn phép sau; O11a/b chưa có D1 để dùng. Còn thiếu quan sát dừng tầng, điểm tiêm nguyên tử tầng 1/3 và phân biệt việc gọi bộ làm sạch với đầu ra giống hệt. Bảng so chính xác không chữa được fixture không kích hoạt sai khác. | `python3 -B out/evidence/probe_r3.py`: hai `mutant_after_equals_expected=true`; O5/T7 `later_steps=[]`, `mutant_pass=true`; O11a/b `raw_d1_present=false`. `probe_boundaries_r3.py`: điểm tiêm O5 đều tồn tại, T7 thực sự `dat`. `replay_checks_r3.py`: O10e identity cleanup `true→true`. [R3](evidence/r3.json), [biên](evidence/boundaries-r3.json), [replay](evidence/replay-r3.json). Đây là **chạy base + phát lại hợp đồng**, không phải chạy mutant wp1561. | Sửa toàn bảng theo cặp fixture–điểm tiêm–quan sát: dùng F4b **muộn sau tính nghĩa vụ** cho mutant giữ nghĩa vụ; giới hạn mutant “phép sau” ở T1…T6; thêm biên D1 đã về/chưa E; đo số lời gọi tầng và chọn tiêm sau thay đổi đầu tiên; xác định mutant O10e làm đổi kết quả hay đo lời gọi. Kiểm mỗi cặp gốc đạt → mutant ĐỎ đúng tên, không tính no-op/rc 4. Giữ các oracle đã đúng, không hạ yêu cầu để làm bộ đếm xanh. |
| SP3-F02 | P2 | `evaluation-report-evidence-dropped` | Q4/Q5 100–101; mục tiêu 5, đặc biệt 143; mục tiêu 6 mức 2, 149; O9-w2/w5/w7; O10c | Luật `su_kien=khong_do_duoc` ở **mọi** chặng trước `bao_cao` xoá cả sự kiện đã xác minh xong. Tại trước W7, W6 đã `dat`, `da_giao` có `comment_id=5001`, `dang_cho=null`; không còn lý do “đang dở” cho bản ghi này. Ngoài ra đổi khoá X6 theo chỉ số chưa chống va chạm với khoá chuỗi vốn có, nên không bảo đảm giữ mọi dữ liệu tốt. | `python3 -B out/evidence/probe_r3.py`: `event_W7_before_call_summary`: W6=`dat`, sự kiện đầy đủ, 1 PATCH/1 POST; áp mục tiêu 5 ⇒ `goal5_su_kien="khong_do_duoc"`. [JSON](evidence/r3.json). Va chạm X6 là **phản chứng tĩnh bằng lời**, không dựng đầu vào thù địch: khoá chuỗi có sẵn bằng tên thay thế của một khoá không phải chuỗi ⇒ hai giá trị về cùng khoá. | Ở mục tiêu 5 giữ ảnh sự kiện đã xác minh, cập nhật nguyên tử/từng trường; phần chưa biết khai riêng, không xoá cả object. Ở mức 2 chọn ánh xạ khoá không va chạm và khai đường thay chính xác. Kiểm lỗi sau W6/trước hoặc sau W7 vẫn giữ sự kiện đã giao; phần chưa xác minh không được bịa là đã giao. Cơ chế này chỉ giữ báo cáo, không sửa giao thức, gửi lại hay thêm I/O. |
| SP3-F03 | P2 | `report-contract-inconsistent` | Bảng thay thế 39–47; Q1 97; mục tiêu 1–2 110–121; `DANG` 165; O5 211 | `DANG` chỉ chép metadata khi k≥T6, trong khi Q1/mục tiêu 2 yêu cầu giữ ngay từng trường. Có biên ba trường T6 đã ghi nhưng trạng thái T6 chưa ghi: chọn k=T5 mất dữ liệu, chọn k=T6 bịa trạng thái. Sau T7, cùng khoảng tiêm cho phép phán quyết lượt đã là `dat`, nhưng `DANG` luôn đặt KDD/G. wp1494 §4 còn đòi `dat` khi cả bảy phép `dat`; bảng thay thế chỉ sửa §3/5/6/9, không khai ngoại lệ §4. Không có một kết quả thoả mọi câu. | `python3 -B out/evidence/probe_r3.py`: `_phan_luot:656`, T6=`[khong_danh_gia,null]` nhưng C10/mốc/definition có thật; `all_measured_fields_preserved=false`. Tại 670, `computed={phan_quyet:dat,ma:dat}`, `DANG={phan_quyet:khong_do_duoc,ma:G}`. [R3](evidence/r3.json). `sed -n '150,158p' out/evidence/wp1494-r5-SPEC.md`: luật §4. | Định nghĩa snapshot theo **từng trường đã ghi**, không suy mọi trường từ một chỉ số k; xác định riêng lúc hoàn tất verdict lượt. Đồng bộ Q1, mục tiêu, oracle và bảng thay thế §4 nếu cần ngoại lệ lượt bị ngắt. Kiểm biên sau metadata/trước T6, sau T7/trước verdict, sau verdict/trước gắn `phep`, cùng fixture có phép đã đo không phải `dat`. Giữ S1/SHA null/watermark cũ độc lập; không “vá” bằng xoá quan sát hay biến S tổng thành fresh. |
| SP3-F04 | P3 | `measured-claims-not-reproducible` | Mục tiêu 1:119; Fixture F4b:184; O2b:206; Kích thước:254; thay đổi r2→r3:360 | “37 ca” không đếm toàn bảng: 32 hàng vật lý, mở rộng sáu O5, bốn O10a, ba O10e thành **42 đơn vị ca tối thiểu**, hoặc 41 nếu loại ca cũ O14. 37 là tổng tới hết O10e. `R` của F4b thực tế có **ba** khung 11-21, 11-28, 12-05, không phải hai khung được liệt kê. Dẫn T4 tới 696–698/652 sai chỗ; gán watermark mới ở 741, không phải 738. Băm báo cáo vẫn khớp; các sai số này chưa phải bằng chứng vượt trần kích thước. | `python3 -B out/evidence/probe_r3.py`: `physical_rows=32`, `expanded_minimum=42`, `before_O11=37`. `probe_boundaries_r3.py`: `F4b_R_before_E.snapshot.R` có đủ ba ngày. `measure_sources_r3.py`: các dòng base 628/702/738/741 và tổng ước lượng +440…620. [R3](evidence/r3.json), [biên](evidence/boundaries-r3.json), [nguồn](evidence/sources-r3.json). | Sinh danh mục ca với đơn vị rõ: hàng, tên ca, tham số hay tình huống con; sửa cả hai chỗ 37, tập R và con trỏ dòng. Kiểm cả tổng và số hạng trên blob ghim. Không đổi “ước lượng” thành kích thước đã đo, không xin nâng trần trước khi có numstat thật vượt 450. |

### Phạm vi phản chứng SP3-F01

`nghia_vu` tại O1b vẫn là giá trị khởi tạo của `kq`: chưa chạy phần tính O ở 735/741. Việc **N_b cuối cùng** có một nghĩa vụ không làm cho nghĩa vụ ấy tồn tại tại lần `_phan_luot` thứ 3. O2b chọn F4a fresh nên nghĩa vụ cuối cùng cũng rỗng. Bỏ reset `nghia_vu=[]` trong hai ca này giữ nguyên đầu ra. Probe đối chứng F4b tại 766 thu được `[{"khung":"2026-11-21T19:17:00Z","gop":"vang"}]`; đó là một fixture phân biệt được, không cần thêm dữ liệu thù địch.

O11a tiêm trước T4 trả; O11b tiêm lúc vào D1. Cả hai đều `raw_d1_present=false`, trong khi tại 708 có bốn phần tử D1 và chưa có E. Mutant có điều kiện “nếu có D1 thì dựng lượt” sẽ không tác động trên hai ca được giao. Nếu truy cập D1 vô điều kiện làm NameError thì đó không phải quan sát “khung đổi” đã cam kết. Cần ca **sau D1 về nhưng trước chấp nhận E**.

Q7 đúng về nguyên tắc nguyên tử/thứ tự; O7-t2 đã chỉ rõ tiêm sau khi thêm lượt 30 nên đo được nguyên tử tầng 2. O7-t1/t3 chưa chỉ rõ tiêm sau một thay đổi vào bản sao; tiêm ngay đầu hàm không phân biệt ghi dở với rollback đúng. Đặc biệt Q7 cấm chạy tầng 3 khi tầng 2 lỗi nhưng không có ca/counter riêng cho biên này. Phát lại với gốc O1a cho thấy tập gộp đã hoàn tất rỗng: chạy sai tầng 3 có thể không đổi khung. **Không tuyên bố mutant được ghi cho O7-t2 đã sống**; đây là biên Q7 chưa được nghiệm thu.

O10e chỉ phân biệt `x6_luon_lam_sach` nếu mutant thêm `xuat_nem` hoặc đổi byte. Một lời gọi bộ làm sạch trả bản sao đồng nhất vẫn qua byte equality. Nếu chỉ quan tâm đầu ra thì mutant ấy không mang sai khác quan sát được và không nên được tính; nếu cấm lời gọi thì phải có counter. Cùng lý do, dữ liệu hoàn tất của O1/O5 đều xanh chưa kiểm được việc giữ một phép **đã đo đỏ/KDD** ở lượt đang chạy. Không lấy số mutant để bù những biên này.

## 2. BẢNG ĐỐI CHIẾU SP1/SP2 → r3 (§8.3)

Nguồn lượt 1: r1 `5fb738394b796356057ca6d871593c853ed3c16b`, SPEC `d1cb785a…`; lượt 2: r2 `5b01037545c83b693547ccbfb835b37b993a33b9`, SPEC `51afcabd…`. Đã đọc verdict trong `review-1/`, `review-2/` và đối chiếu bản committed trong `src/ops/specs/wp1561-r1/reviews/`. Mỗi finding nhận đúng một nhãn, xét toàn lớp trong phạm vi độc lập đã kiểm.

| finding | nhãn | phép đo, phần đã sửa và phần còn mở |
|---|---|---|
| SP1-F01 | **VÁ SINH LỖI MỚI** | Bỏ quyền miễn L4 theo “refactor quá mức”; X0–X6 có trong scope; X6 không còn mặc định dòng năm khoá. Rerun `paths`/`more-paths` xác nhận các đường base. Nhưng luật mới mục tiêu 5 xoá sự kiện đã xác minh; mức 2 X6 chưa bảo toàn khi va khoá. SP3-F02. |
| SP1-F02 | **VÁ SINH LỖI MỚI** | Mười phản chứng JSON r3 cho mất khung/lượt 40/attempt/C10/T4/phép/S/SHA/watermark đều true→false; `G` so cả chuỗi, rc 4 không được tính. Có fixture 4 lượt đúng. Nhưng các cặp oracle mới O1b/O2b/O5/O11 không phân biệt; SP3-F01. |
| SP1-F03 | **VÁ SINH LỖI MỚI** | Ngoại lệ gộp §5, khung đóng tay, trước E/L9 và X6 mức 3 nay khai rõ. T4 đúng trong `TOI_THIEU`. `DANG` mới không biểu diễn snapshot dở T6, phán quyết sau T7 chưa đồng bộ §4; SP3-F03. |
| SP1-F04 | **ĐÃ VÁ THẬT** | Mục tiêu 7/O14 bắt buộc sửa RV5 và quét cùng dạng. Comment 7198022915 được đọc lại, đúng hướng giao việc. Mutant RV5 base 0→0, phép so độc lập chính xác 0→3 đúng tên. Đồng thời bảng ngân sách r3 sửa biểu hiện `precedent-over-rule` do điều phối ghi ở r2: r132/r133 thắng trần chung r96; không còn tự kéo 2→6. |
| SP1-F05 | **ĐÃ VÁ THẬT** | Quét Trạng thái/nguồn/Ngân sách/Quy trình/`luat_dung`/lịch sử/`xet_lai_cach_lam`: các trần có đơn vị và nguồn; lặp chỉ kích hoạt tự xét lại, hỏi khi có E thật; quyết định băm và điểm dừng 3 có r133. Không còn checkpoint tự đặt được tìm thấy. |
| SP1-F06 | **VÁ SINH LỖI MỚI** | Giờ giữ chỗ cũ đã bỏ; AST đúng 4 return trước E và 1 sau; ba khai ADR đều 0/128/1. R3 thêm “37 ca” sai phạm vi đếm và con trỏ dòng sai; SP3-F04. Không phủ nhận các băm đo lại khớp. |
| SP2-F01 | **VÁ SINH LỖI MỚI** | F4a fresh rc 0, F4b stale rc 1 đã tách và đo byte/hash; O9 có trạng thái ghi/I/O; O10 phân mã 0/1/2/3, replay 3→1 nay false. Sáu O5 và metadata sau T6/T7 rõ hơn. Nhưng các no-op và biên thiếu ở SP3-F01 vẫn thuộc cùng lớp. |
| SP2-F02 | **VÁ SINH LỖI MỚI** | Mức 2 X6 yêu cầu giữ báo cáo, mức 3 là ngoại lệ khai đủ và giữ `ghi` khi biểu diễn được; O10a/d phân biệt mất khung/ghi. Quy tắc mới sự kiện trước `bao_cao` lại bỏ bằng chứng chắc chắn; ánh xạ khoá có thể mất giá trị. SP3-F02; không gọi chỉ thêm ba mức là đóng lớp. |
| SP2-F03 | **VÁ SINH LỖI MỚI** | Sáu phép KDG + T4=`[dat,dat]` đã thống nhất mục tiêu 1/`TOI_THIEU`/O1a; mutant T4 replay true→false. Có mâu thuẫn mới giữa tiến độ từng trường, `DANG`, O5 và §4 cũ; SP3-F03. |
| SP2-F04 | **VÁ SINH LỖI MỚI** | Nguồn Windows ghi đúng r96 chỉ B3; socket sửa đúng 1 ca+4 mutant; RV5 dẫn mục tiêu 7. Đo lại đều đúng. Lớp lời khai còn mở do số ca/tập R/con trỏ mới; SP3-F04. |
| SP2-F05 | **ĐÃ VÁ THẬT** | Câu “lặp ⇒ E1” đã bỏ khỏi luật hiệu lực. Chỗ còn trích nó ở lịch sử/thay đổi là mô tả câu bị xoá, không tạo quyền hỏi. §12 và ADR-0067 nay được chép đúng điều kiện; r133 là thẩm quyền độc lập cho hard stop 3. |

Tỷ lệ theo **verdict lượt 2**: U có 5 slug đang mở, F có 1 (`ad-hoc-owner-checkpoint`), **1/5=20%**. Lượt 1→2 đã ghi 1/6≈16,7%; đây là hai chuyển tiếp liên tiếp dưới 50%. Nếu cộng lớp `precedent-over-rule` mà điều phối phát hiện thêm ở r2 (r133), tập mở mở rộng là 6 và đóng được 2, **2/6≈33,3%**; vẫn dưới 50%, không giấu lớp tái mở để làm đẹp tỷ lệ. Bốn lớp còn mở không đổi slug; không có lớp mới hoàn toàn ở lượt 3. `mutant-oracles-non-discriminating` có sáu lần tiền nhiệm, lượt này là lần thứ 7 trong chuỗi đã ghi. Kết quả này củng cố điểm dừng r133; không tự thành yêu cầu E1 hay quyền mở thêm review.

## 3. BẢNG LỚP — quét toàn đặc tả

| slug | finding / các biểu hiện đã quét | severity cao nhất còn mở | phép kiểm đóng lớp |
|---|---|---|---|
| `mutant-oracles-non-discriminating` | SP3-F01; O1–O14, chỉ số `DANG`, nghĩa vụ, gộp, metadata, thứ tự/nguyên tử tầng, ghi trước/sau gửi, mã thoát, serialize, D1/E, RV5, MOI; nguồn 4 finding wp1494 + SP1-F02/SP2-F01 | P2 | Với từng cặp mutant–ca, ghi trạng thái thật tại điểm tiêm và quan sát thực sự khác; đòi gốc xanh và mutant rc 3 đúng tên khi có mã. Với lời gọi không đổi JSON dùng counter. Loại no-op khỏi tín dụng. Không dùng regex/tiền tố/ký hiệu chung thay giá trị đóng. |
| `evaluation-report-evidence-dropped` | SP3-F02; L1–L4, X0, L9, X1–X6; `su_kien` sau W6, trước/sau W7; mức 2/3 X6; Q7/Q8; các đối chứng C1–C4; nguồn RV4-F01/OOS-01/SP1-F01/SP2-F02 | P2 | Một cơ chế snapshot giữ từng phần đã xác minh, thử lỗi ở từng biên; không gọi lại việc đánh giá/ghi. X6 chỉ thay vị trí không biểu diễn được bằng ánh xạ không mất khoá; nguyên tử nhận tầng; ngoại lệ tối giản chỉ khi chính phục hồi hỏng và phải khai mất gì. |
| `report-contract-inconsistent` | SP3-F03; toàn bảng thay thế, §4 gốc, Q1–Q8, mục tiêu 1–6, `TOI_THIEU`/`DANG`, đủ oracle; nguồn SP1-F03/SP2-F03 | P2 | Với mỗi snapshot, mọi phần đặc tả suy ra cùng một object. Tách dữ kiện từng trường khỏi trạng thái toàn phép/lượt/pha; khai đúng mọi ngoại lệ của §3/4/5/6/9, giữ §7 nhịp tim đóng. |
| `measured-claims-not-reproducible` | SP3-F04; SHA/giờ/ADR, fixture/log/tập R, số khoá 20/13, ca 37, ~60 mutant, dòng mã, số return, ngân sách, RV4 numstat, Windows/socket, lịch sử; nguồn SP1-F06/SP2-F04 | P3 | Danh mục đếm có đơn vị/phạm vi; tổng sinh từ số hạng; hash từ blob ghim; ghi riêng lịch sử, đo hiện tại và ước lượng. Mọi con trỏ dòng kiểm trên base. |
| `precedent-over-rule` | SP1-F04; sửa RV5 bắt buộc, miễn cũ đúng SHA; M8/M1; r132/r133 so r96/ADR-0055; M3/M5/M6/M8/M9/M12 | Không còn finding trong phạm vi | Quyết định cụ thể mới nhất được dẫn, không mở rộng waiver/cấp lượt từ tiền lệ. R3 qua phép kiểm này; không phải đã kiểm gate trên H chưa tồn tại. |
| `ad-hoc-owner-checkpoint` | SP1-F05/SP2-F05; mọi câu hỏi/dừng trong trạng thái, ngân sách, luật dừng, lịch sử và phần chưa đo | Không còn finding trong phạm vi | Trần có nguồn/đơn vị; kỹ thuật do tác giả tự quyết; tái diễn chỉ dừng tự xét lại; chỉ hỏi khi E thực sự phát sinh. Giữ hard stop của r133. |
| `gate-input-under-declared` | Tiêu chí 21, M1/M9; nguồn điều phối wp1494 | Không mở finding mới | `--p3-offline` cho mọi P3 và M1 xét toàn P0–P2 được viết rõ; chưa có H/receipt để kiểm thi hành. |
| `bounded-evaluation-order-dependent` | E theo id, cạn tổng C2/X0, Q3 không gọi lại, O9 I/O sau lỗi 0 | Không mở finding mới | Base và fixture xác nhận thứ tự 10/20/30/40; việc hiện thực mới không được thêm I/O hay đổi lịch đánh giá. Bảng oracle là sàn; không chứng minh toàn bộ code mới bằng văn bản. |

Cách sửa chung của ba lớp kỹ thuật là mô hình **tiến độ/snapshot có ranh giới rõ**, từ đó sinh kỳ vọng và cặp mutant–ca. Ba finding giữ riêng vì lần lượt lỗi ở thước đo, nghĩa vụ giữ bằng chứng và tính nhất quán hợp đồng; không chia thành finding theo từng câu. Riêng số đếm/con trỏ là lớp kiểm chứng tài liệu, sửa bằng danh mục sinh được và phép đo blob.

## 4. Soát từng hàng oracle O1a…O14

Ký hiệu: **B** = chạy mã base thật với fixture thường/ngoại lệ có nhãn; **R** = phát lại phép so trên JSON hoặc trạng thái đã đo, **không** chạy mã wp1561; **T** = đọc hợp đồng/điểm tiêm chưa có mã. “Phân biệt” ở cột cuối là đặc tính của quan sát được viết, không phải biên nhận mutant mới đã chết.

Nguồn chung: [r3.json](evidence/r3.json), [boundaries-r3.json](evidence/boundaries-r3.json), [replay-r3.json](evidence/replay-r3.json), [named-r3.json](evidence/named-r3.json). Probe tên ca bổ sung chỉ là **chứng nhân ĐỎ có tên** cho một bất biến bắt buộc, không tự nhận đã hiện thực đủ mọi assertion của ca tương lai. Nó bắt hẹp `LoiTiem`, chuyển thành `TinHieuChotCa`, không nhận rc 4 làm đúng.

| hàng | kỳ vọng, điểm tiêm, base | mutant / kết luận |
|---|---|---|
| O1a | **B/R:** F4a fresh đo được. Tiêm trước lượt 30 tồn tại. Ca đúng tên `n2_nem_sau_hai_luot` cho rc 3, `DO:…:O1a exact khung`; base trả rc 1 nhưng khung rỗng. Dict kỳ vọng đủ 4 lượt, thứ tự, T4, metadata, gộp, mã và ghi là đóng. | Bảy mutant được ghi đều đổi quan sát; replay bỏ khung/lượt 40/attempt/C10, đổi phép chưa chạy/T4/gộp F đều true→false. Đã sửa khe r1. Không tính nhãn `GIET` của classifier trên **base ĐỎ** thành mutant mới đã giết. |
| O1b | **B/R:** khung rỗng/đóng tay đúng N_b; marker/ghi kế thừa O1a. Base trước lượt 30 `kq.nghia_vu=[]`; chứng nhân đúng tên ĐỎ do thiếu 4 lượt. | Ba mutant khung phân biệt. `l1_giu_nghia_vu` giữ giá trị đang có là[] ⇒ **SỐNG theo replay**, SP3-F01. |
| O2a | **B/R:** ba trường có giá trị đóng. Base đã fail-closed đúng và chứng nhân `n2_nem_khong_xanh` **rc 0**, hợp lý vì đây là chốt hồi quy. | Chọn SHA/tăng watermark/ra fresh thực sự sẽ khác ba giá trị được so. Mỗi mutant phải thực hiện đúng thay đổi mô tả; chỉ bỏ reset trên dữ liệu chưa đổi không được tính. |
| O2b | **B/R:** điểm sau cập nhật có thật, đo tại 766; watermark mới 12-05 trước tiêm, khung đủ 4 lượt. Base mất khung nên chứng nhân ĐỎ đúng tên. Con trỏ738 sai, gán ở 741. | `l3_giu_dong_den_muon` đổi11-28→12-05, phân biệt. `l3_giu_nghia_vu_muon` []→[] ⇒ **SỐNG theo replay**. F4b muộn mới có nghĩa vụ để phân biệt. |
| O3a | **B/R:** `_gop` lần 1=P; cả4 lượt đã xong, hai gộp KDD là luật mới đã khai. Base khung rỗng; chứng nhân ĐỎ đúng tên. | `l2_khung_rong` đổi dict; gọi lại `_gop` được counter0→1 bắt dù L9 có bắt ngoại lệ tiếp. Đã sửa lỗi suy từ “gọi lại ⇒ lan” ở r1. |
| O3b | **B/R:** trước lần 2 đã gộp P=`dat`; snapshot base có 1 gộp hoàn tất. F chưa gộp ⇒ KDD. | `l2_gop_moi_khung_kdd` đổi P, replay false; `l2_goi_lai_gop` counter phân biệt. Không còn fixture toàn KDD làm mutant này vô hiệu. |
| O4 | **B/R:** F4b tới `_da_dong` lần 1 sau khi dựng đủ khung; N_b khung đo đúng hash840ca421…; base mất khung. | Ba mutant mất khung/xoá phép/gộp KDD đều khác, kể cả khung 11-21=`vang`. Kỳ vọng trên fixture này đóng. |
| O5-k1 | **B/R:** vào `_t2` lượt 10, T1 đã dat, attempt1. Base không báo lượt 10; chứng nhân ĐỎ đúng tên. | Bỏ lượt hoặc attempt đổi quan sát. Chỉ đo biên sau T1 của lượt đầu; chưa đại diện mọi trạng thái T1 có thể có. |
| O5-T1 | **B/R:** vào `_t2` lượt 20; T1/T4 dat, attempt2, metadata còn tối thiểu. Chứng nhân ĐỎ đúng tên. | Ghi cuối hàm, xoá T1, bịa phép sau đều phân biệt; ca này không dùng mutant C10/T7 theo phạm vi cột phải. |
| O5-T2 | **B/R:** vào `_t3`, T1/T2/T4 dat; còn T3/T5/T6/T7 KDG. Chứng nhân ĐỎ đúng tên. | Ghi cuối/xoá T2/bịa phép sau phân biệt. |
| O5-T3 | **B/R:** vào `_t5`, T3 đã dat; còn T5/T6/T7 KDG. Chứng nhân ĐỎ đúng tên. | Ghi cuối/xoá T3/bịa phép sau phân biệt. |
| O5-T5 | **B/R:** vào `goi_tieu_dung`, T5 đã dat; chưa có metadata T6. Chứng nhân ĐỎ đúng tên. | Ba mutant chung phân biệt tại **đầu** T6. Nhưng ca không đo biên bên trong T6 sau gán metadata mà trước pc[T6]; SP3-F03. |
| O5-T6 | **B/R:** vào `_t7`, metadata C10/mốc/definition đã đủ, T6 dat, T7 KDG. Chứng nhân ĐỎ đúng tên. | Bốn mutant áp dụng (ghi cuối/xoá T6/bịa T7/bỏ C10) có quan sát khác. |
| O5-T7 | **B/R:** tại 659, pc[T7] đã dat trước gắn `phep`; tại 670 verdict đã dat. Cả hai thuộc khoảng cho phép. Chứng nhân điểm659 ĐỎ đúng tên do mất lượt. | `l4_mat_t7`, xoá T7, mất metadata/ghi cuối phân biệt. **`l4_phep_sau_thanh_dat` không có phép sau ⇒ true→true**. `DANG` cùng interval không giải quyết verdict đã tính và §4; SP3-F01/F03. |
| O6 | **B/R:** cap tổng 14431 tạo N_c đúng điều kiện; `_luot_trong` của30 có thật sau dừng ở 20. Base khung rỗng, rc 1, writer vẫn chạy. | Mất khung, gọi `_luot_trong` lại (counter), giữ mã cạn ở 30 thay G đều đổi quan sát. Đã có nền cụ thể để executor tái tạo. |
| O7-t1 | **T:** helper tầng 1 chưa có trên base, được spec yêu cầu thêm; đây không phải điểm tiêm bị khai nhầm là đã tồn tại. Khung{}, G, lỗi 2 riêng, ghi và rc 1 đã đóng trên giấy. | `l9_go_khoi_bat` cần catch hẹp để ĐỎ đúng tên; `l9_tron_ma_goc` so chính xác bắt được. `l9_chay_tang_sau ⇒ khung khác{}` phụ thuộc cách tầng sau xử lý khung thiếu; cần counter thay suy đoán. Tiêm ngay đầu tầng cũng không chứng minh nguyên tử tầng 1. |
| O7-t2 | **R/T:** gốc O1a, tầng 1 có 2 lượt F; tiêm sau thêm 30 ở tầng 2 được ghi rõ; nguyên tử đúng phải giữ P rỗng. | `l9_sai_tang` đổi marker; `l9_tang_khong_nguyen_tu` đổi P, replay false. Q7 còn thiếu phép kiểm **không gọi tầng 3**: trên gốc O1a, tầng 3 có thể chạy vô ích và giữ JSON. Không gán khe đó cho mutant nguyên tử vốn đã phân biệt. |
| O7-t3 | **R/T:** gốc O3b có P đã dat; hai tầng trước chứa4 lượt/gộp KDD; marker3 đóng. | `l9_sai_tang` phân biệt. `l9_tang3_mot_phan` chỉ phân biệt nếu tiêm **sau** ghi P vào bản sao; bảng chưa ấn định thời điểm ấy. Replay có P dat so với KDD cho false, nhưng tiêm đầu tầng không chứng minh rollback. |
| O8a | **B/R/T:** cấp tầng 2 chưa có mã; đối chứng base L1+POST403 cho rc 3/W5=`chua_xac_nhan`, 1 PATCH/1 POST. Kỳ vọng kế thừa O7-t2 rõ. | `l9_nuot_loi_ghi` rc 3→1 bị phép== bắt. Không coi đối chứng base đơn lỗi là đã chạy kết hợp hai lỗi L9+ghi của ứng viên. |
| O8b | **R/T:** d14 được quyền đổi `ma_chi_tiet`, Q8 giữ G riêng. Probe d14 cũ xác nhận base giữ khung bình thường; đường L1 base vẫn mất khung. | Xoá khung và xoá/ghi đè `ma_goc` đổi đúng trường; Q8 vá được mất nguyên nhân gốc r2. Chưa có code mới để chạy kết hợp đồng hồ+L9. |
| O9-ht | **B/R:** điểm d99 tại 966 và hạn ghi 971 tồn tại; base ngoại lệ thoát, không có báo cáo, I/O sau lỗi 0. Chứng nhân d99 ĐỎ đúng tên. Kỳ vọng S ép KDD/rc 3/khungNa/ghi W0 rõ. | Gỡ chốt, giữ fresh/SHA, hạ rc 3 đều có quan sát. Cần ghim điểm cụ thể đúng trước d99/d14 hoàn tất để khớp định nghĩa chặng; không dùng chung tên “hoàn tất” để bỏ kiểm ranh giới. |
| O9-tt | **B/R:** vào D8 ở 973, S/khung đã quyết; base thoát. Chứng nhân ĐỎ đúng tên. | Đổi S hoặc xoá W0, rc 3→1 phân biệt. D9 sau khi đã biết sha_master cũng thuộc lớp nhưng chưa có ca riêng trong bảng. |
| O9-cb | **B/R:** `cau_master` tại 980 sau D8/D9; base thoát, chứng nhân ĐỎ đúng tên. | Bịa `cau_master` thay KDD đổi trường; các điều kế thừa O9-tt vẫn rõ. Chưa có ca cho sự kiện đã dựng trước W2. |
| O9-w2 | **B/R:** sau `_buoc_ghi` PATCH1 trả, server đã đổi, ghi W2 chưa ghi. Probe xác nhận1 PATCH/0 POST/I/O sau lỗi 0 và body server bằng body gửi. | `chua_gui`, bỏ khoá W2, gửi lại đều khác oracle. `khong_biet` đúng về gửi; **`su_kien=KDD` vẫn xoá sự kiện pending đã dựng**, SP3-F02. |
| O9-w5 | **B/R:** sau POST trả trước ghi W5, server có 1 comment;1 PATCH/1 POST, I/O sau lỗi 0. | Đoán chưa gửi/gửi lại bị bắt. Hàng này chỉ ghi phần ghi/server; mục tiêu 5 cung cấp nghĩa vụ các trường khác, trong đó quy tắc bỏ `su_kien` vẫn chưa đúng. |
| O9-w7 | **B/R:** sau PATCH2 trả trước ghi W7, đã có W6 dat và sự kiện giao có comment_id;2 PATCH/1 POST/I/O sau lỗi 0. | `chua_gui` hoặc xoá `ghi` phân biệt. **Chính luật kỳ vọng mất sự kiện đã xác minh**, không thể lấy ca xanh theo luật ấy làm bằng chứng đóng lớp. |
| O9-bc | **B/R:** lời gọi trong1032–1036 có thật; probe tại 1032/1034 và trước return1037. Base mất báo cáo sau 2 PATCH/1 POST. Chứng nhân tại 1032 ĐỎ đúng tên. | Toàn object=N_a+1 khoá bắt báo cáo tối giản. Đầu ra đóng cho fixture này; chưa kiểm lỗi của chính đường cứu báo cáo mới. |
| O10a | **R/T:** bốn mã 0/1/2/3 cho1/1/2/3; object mong đợi đầy đủ N_a, chỉ thay trường lỗi và thêm đường. Không dựng object lạ trong lượt này; đã phát lại **JSON đầu ra mong đợi** thông thường. | Gỡcatch/0 dòng, mã 0, nuốt 3, nhảy tối giản, bỏ đường đều có quan sát phân biệt ở các tham số tương ứng. Không đòi mutant chỉ tác động m=0 phải đổi m=1/2/3; cột phải đã nêu điều kiện đó. Đây là cải thiện thực so≥1 ởr2. |
| O10b | **R/T:** đầu ra giữ `su_kien.da_giao`, chỉ thay `dang_cho`; đường/loại lỗi đóng. Không dựng vòng tham chiếu. | Replay thay cả nhánh làm mất `da_giao`, false. Chưa đo thực thi walker, phân biệt vòng thật với alias chung hoặc thoát khi walker lỗi. |
| O10c | **R/T:** ghi có 7 khoá W nên chỉ số khoá thêm là 7; đầu ra mong đợi có 8 mục và một đường. Không dựng đầu vào khoá lạ. | `x6_bo_khoa` khác, replay false. **Biên va tên thay thế** chưa được định nghĩa; mô tả bằng lời ở SP3-F02. Một ca chỉ số 7 không chứng minh ánh xạ bảo toàn mọi dict. |
| O10d | **R/T:** 20 khoá nguồn; giữ schema+6 trường=7, bỏ 13 đúng danh sách; thêm `ma_thoat_goc`/`xuat_nem`; rc 3. Helper mới chưa tồn tại. | Bỏghi và rc 3→1 khác, replay false. Việc bỏ 13 trường khi **chính cleaner lỗi** được khai là ngoại lệ, không tự mở finding chỉ vì ngoại lệ ấy mất dữ liệu. Còn biên một trong6 trường giữ cũng không biểu diễn được chưa có ca. |
| O10e | **R/T:** bytes JSON thường, m=0/1/3, không marker; rõ đầu ra. Mã2 thường chưa có đối chứng ở hàng này. | Thêmmarker bị bắt; **cleaner trả bản sao đồng nhất ⇒ bytes giống, mutant gọi luôn có thể sống**. Không suy “gọi” luôn tạo chẩn đoán; SP3-F01. |
| O11a | **B/R:** T4 tồn tại trước D1/E; base khung {} nhưng chưa có marker mới; chứng nhân ĐỎ đúng tên ở marker. | `c1_bia_luot_tu_d1` không có raw D1 để dựng ⇒ **no-op hoặc sai lý do**, SP3-F01. |
| O11b | **B/R:** `_liet_ke` đầu phaDG, raw D1 chưa trả; cùng kết quả/marker như a; chứng nhân ĐỎ đúng tên. | Cùng mutant vẫn không có D1. Cần điểm708/719 trước E được chấp nhận, không phải thêm lần tiêm trước dữ liệu. |
| O12 | **B/R:** N_c đã đo và có hash; d99 thường là đối chứngC3. Quy tắc không thêm khoá/giữ khung đóng. Một hàng chứa hai tình huống; không được đếm nó thành “tất cả ca cũ”. | `moi_luon_ghi_luoi` thêm khoá bị bắt. Suite cũ 480/481,289/293; socket không tính đạt. Chưa có H để chứng minh tất cả tên mutant cũ vẫn còn sau sửa. |
| O13 | **B/R/T:** N_a đúng 20 khoá; S1 không qua lưới và nhịp tim phải không có 3 khoá mới. §7 đóng được giữ. | `moi_luon_ghi_luoi` và `nhip_mang_luoi` có quan sát khác. Phần nhịp tim của **O1a sau bản vá** chưa chạy vì chưa có mã; không suy từ JSON report. |
| O14 | **B:** mutant thật trên bản sao base: ca committed `n2_can_tn_chua_danh_gia`0→0; ca độc lập exact0→3 `DO:review_placeholder_exact:…`. Vị trí cùng dạng `.get(v[0],"-")` đo tại 927. | Việc sửa bắt buộc và có phương pháp đo hữu hiệu. Base mutant còn sống là đúng nền nợ, không phải bằng chứng r3 đã viết xong test. Chưa đo ca đích sau bản vá. |

Tổng replay bổ sung: **47 phép so, 46 có đổi true→false, 1 giữ true→true** (identity cleanup). Các no-op nghĩa vụ/O5/C1 được ghi riêng ở `r3.json`; không cộng “46” thành số mutant đã giết, không gộp phép so với tên mutant hay ca test.

### Những biên của lớp chưa được bảng oracle đóng

- Tiến độ theo trường: sau ghi `run_attempt`/metadata nhưng trước hoàn tất phép; sau T7 và sau verdict; phép đã đo là `khong_dat`/KDD ở lượt đang dở. Không thể lấy sáu biên trả hàm xanh thay toàn bộ những điểm này.
- Phục hồi: tầng 1 sau khi đã dựng một phần, tầng 3 sau khi đã ghi gộp P, và cấm tầng 3 chạy sau tầng 2 lỗi; đường lưới đánh giá rồi chốt ngoài cùng lỗi để giữ **cả hai marker**. Q7/Q8 có luật nhưng chưa đủ chứng nhân cho mọi nhánh.
- Chốt ngoài: D9 sau khi D8 đã cho bằng chứng; W1 đối soát, W3/W6/W8 đọc lại; lỗi trước gửi nhưng sau mở bước; sự kiện đã nhận sau W1 hoặc W6. O9 chỉ đo3 bước gửi sau side effect, chưa đo mọi bước mở/đã xác nhận. Mốc “mở” cần được gắn vào thao tác cụ thể để `khong_biet` không phụ thuộc cách cài.
- X6: va tên khoá thay thế; đối tượng được nhiều nhánh trỏ tới nhưng không tạo vòng; đường phải escape theo quy ước đã viện dẫn; cleaner lỗi sau một phần; trường ưu tiên mức 3 cũng không xuất được; report vốn có `luoi_an_toan`/`luoi_sau_danh_gia`; mã 2 ở đường xuất thường. Các đầu vào bất thường này **chỉ nêu bằng lời**, không dựng payload.

Các biên này nằm trong lớp và trong nghĩa vụ đã viết, không phải đề nghị mở rộng sang gửi lại, transport thật, stdout hỏng vật lý hay summary.

## 5. Danh sách đường của lớp — tự quét base, không lấy bảng làm trần

Đã đọc toàn bộ `ops/canh_tuoi_audit.py` tại base. Các helper bắt lỗi I/O thành kết quả KDD là đường trả kết quả bình thường; ngoại lệ lập trình lọt ra sau khi có dữ kiện được gom vào lớp dưới đây, không tạo slug theo tên helper.

| đường thực tế (base) | so với bảng SPEC | phép đo / kết luận |
|---|---|---|
| `_danh_gia` trước E:702,705,708–719 | C1 có tên các pha nhưng O11 chỉ tiêm **trước D1 về** | Trước T4/D1 chưa có lượt; tại 708 raw D1=4,E chưa có; tại 719 chưa chấp nhận E. Khung{} đúng. Sau 719 tại 720 đã có E; từ đây phải phân biệt bằng chứng đã chấp nhận. |
| `_phan_luot` lầnk ở 721–724 | L1 | Probe r1/r3: lượt 10/20 đã trả; ngoại lệ tại 30 làm base khung {}. CảF4a/F4b rc 1, ghi tiếp2 PATCH/1 POST. |
| `_phan_luot`631–671, các phép con | L4 quá gộp để thấy mọi thời điểm trường | Đo sáu biên trả phép và k=1; thêm 656 metadata có trước T6,659 T7 đủ,670 verdict có trước gắn `phep`. SP3-F03 nằm ở các biên bên trong L4, không chỉ câu cũ. |
| Bù lượt chưa chạy725–727 | X0 | Vớicap 14431, 10/20 có kết quả, `_luot_trong(30)` nổ ⇒ base mất khung. Việc khôi phục không được gọi helper đang hỏng lần nữa. |
| `_gop` và ghi `kq.khung`728–732 | L2 | Trước lần 2 có P dat; thêm biên **sau `_gop` trả nhưng trước ghi vào `kq.khung`** tại 732. Tiến độ phải giữ gộp đã tính, không chỉ gộp đã copy vào report. |
| `_da_dong`, O/watermark/S/SHA735–767 | L3 | F4b `_da_dong` đầu đã có đủ khung; F4a766 watermarkmới, nghĩa vụrỗng; F4b742/766 nghĩa vụkhôngrỗng. Các điểm “muộn” không có cùng dữ liệu. |
| Catch960–963, gọi lại `khung_cron` khi phục hồi | L9 mới + Q3 | Base còn gọi tínhF lại trong fallback. Q3 yêu cầu chuẩn bịF/P/S1 trước và cấm gọi lại evaluator/gộp/S/SHA/transport/helper; đúng hướng. Không có mã L9 ba tầng để xác nhận catch mới không ném tiếp. |
| d99/d14/đổi pha/hạn ghi 966–971 | X1 | Ngoại lệ trước d99 và tại 971 **sau** `pha_dg=False` đều thoát base, không report. Bảng r3 bao gồm nhưng O9-ht chỉ một điểm cụ thể; ranh giới chặng phải được ghim. |
| D8/D9 và gán thông tin973–979 | X2 | Cả973 và 977 tiêm được. D9 có sha_master đã đo, khác D8. Không có PATCH; base thoát, không córeport. |
| `cau_master`, C, nhip, dựng/đối chiếu sự kiện980–1010 | X3, một phần rẽ sang X4/W1 | Đo980/1010; dữ kiệnC/pending/delivered không cùng thời điểm. Một số phần đã là dữ liệu JSON tốt trước writer; bỏ cảsu_kien không bảo toàn. |
| W1:993–1002, đối soát/readback | Nằm trong X4 nhưng chưa oracle riêng | Có bước xác minh sự kiện và cập nhật `da_bao1` trước W2; cần snapshot an toàn. Đọc mã, chưa dựng riêng F4 cópending trước để chạyW1. Không khai đã đo nhánh này. |
| `_ghi_than`:906–924; W2/W3 và W7/W8 | X4 | Các biênvalidate/serialize/gửi/ghi nhận/readback khác nhau. Đo trước W2 và sau PATCH1/2: server có side effect trướcghi; mấtreport ởbase. `khong_biet` cho bước mở chưa xong là đúng, không suy chưa gửi. |
| W4 dựng comment, W5 POST, W6 GET:1014–1029 | X4 | Đo trước W5/6, sau POST. Tại 1030 W6 dat và sự kiện đã giao có comment_id=5001; mục tiêu 5 vẫn bỏ. Không thể gộp “biến có thể dở” với dữ kiện đã hoàn tất. |
| Dựng report1032–1036 và sau dựng/trước return1037 | X5 | Probe `more-paths`: cả đang dựng và đã có bc đều thoát base, sau 2 PATCH/1 POST. O9-bc chỉ mô tả trong lúc dựng, mục tiêu 5 rộng hơn đến trả bc. |
| `main` json.dumps tại 1054; cleaner/mức 3 tương lai | X6 | Probe cũ xác nhận serialize lỗi cho 0 dòng. R3 phân mức 2/mức 3, phải giữ phần hợp lệ. Chưa chạy serializer mới; va khoá là khe tĩnh. |
| Cạn tổng bình thường tại 660–670/723–727/734 | C2 | N_c giữ 10, phần đo 20, dựng tối thiểu 30/40. Trần 14431 và lân cận đã đo. RV5 so chính xác vẫn cần sửa; không đổi sản phẩm cạn tổng để phục vụ test. |
| d14 bình thường tại 968–969 | C3 | Probe cũ: khung giữ nguyên, chỉ trạng thái/SHA/watermark/nghĩa vụ bị chặn đúng thiết kế. Không phải đường xóa bằng chứng hiện hữu. |
| Ghi summary tại 1055–1058 | C4 | FileNotFoundError sau khi 1 dòng JSON đầy đủ đã ra; không thuộc mất bằng chứng stdout. Không tuyên bố process vẫn giữ mã `chay` khi exception summary lan. |
| Env/context/cấu hình/W0 trước pha đánh giá; thiết bị stdout | Ngoài phạm vi lớp lượt đã đo hoặc `chua_do_duoc` | Trước E chưa có lượt để giữ; chưa đo stdout hỏng vật lý. Không giả định một catch có thể đảm bảo xuất vào thiết bị đã hỏng. |

### Q7, Q8, X6 và luật điền trường

Q7 đã bỏ sự mơ hồ r2 về việc có chạy tầng sau hay không: tầng sau chỉ được nhận khi tầng trước xong, nhận nguyên tử. Q8 giữ nguyên nhân `G` trong `ma_goc`, tách khỏi lỗi dựng lại và khỏi d14; O8b so đúng object là cải thiện thực. Thiếu còn lại nằm ở biên snapshot/counter và phép tiêm nguyên tử, không ở việc dùng object thay chuỗi.

X6 mức 2 đúng hướng giữ các trường không liên quan; O10a/b/c có đầu ra đầy đủ. Mức 3 được khai rõ ngoại lệ khi **chính cleaner ném**, nên số 13 trường bị bỏ không tự thành lỗi mới. Tuy nhiên mức 2 vẫn phải chứng minh phép đổi khoá không nhập hai dữ kiện vào một khoá, và “cleaner chạy luôn” không tự đổi byte. Không dựng chương trình phục hồi giả rồi gọi nó là ứng viên đã đạt.

`ghi` giữ giá trị đã ghi nhận; bước mở mà chưa ghi nhận phải `khong_biet`, kể cả đã tới server. Đây là luật hợp lý, các oracle W2/5/7 có side effect giả thật để phân biệt với `chua_gui`. Điều chưa đúng là dùng tính nguyên tử của **sự kiện** làm lý do xoá dữ kiện ở mọi thời điểm: snapshot sau W6 đã hoàn tất và xác minh; trước W7 vẫn giữ được mà không suy đoán trạng thái PATCH7.

## 6. Nhất quán với wp1494 r5

| điều / hợp đồng | kết quả đối chiếu |
|---|---|
| §3 lưới, S1, watermark, pha ghi | Giữ luật tổng; tiến độ chung bổ sung được. Chốt ngoài là hành vi mới được khai riêng. Lỗi đánh giá vẫn đi writer, lỗi ở writer không được gửi lại. |
| §4 phán lượt và mọi mã phép con | **Chưa đồng bộ**: `dat` khi T1–T7 đều dat, nhưng DANG sau T7 đặt KDD/G. Với verdict đã tính ở 670 còn trái Q1. Bảng thay thế bỏ sót §4; SP3-F03. |
| §5 gộp, khung rỗng/đóng tay | Đã khai ngoại lệ đường lưới: giữ gộp đã tính, chưa gộp KDD kể cả rỗng, đóng tay giữ riêng. N_a/N_b và O3/O4 nhất quán trên các fixture ấy. |
| §6 report, tập khoá | §6 gốc không đóng tập khoá, thêm marker là được. Ba ngoại lệ C1/L9/X6 mức 3 được khai. Nhưng câu “GIỮ” không bao hàm quyền bỏ mọi sự kiện trước `bao_cao`; dữ kiện tốt bị bỏ ở mục tiêu 5 chưa được biện minh/khép lại; SP3-F02. |
| §7 heartbeat/giao thức | Không đổi tập khoá, nghĩa vụ readback hay giới hạn gửi. O13 đúng hướng chặn marker lọt vào heartbeat. Chưa có ứng viên để kiểm thực thi. |
| §9 rc | 0/1/2/3 đường cũ giữ; chốt ngoài 3 và X6 max(m,1) đã khai. O10 đã bỏ ≥1; rc 3→1 bị bắt. Mã của summary/thiết bị stdout ngoài scope không được suy là đã sửa. |
| `TOI_THIEU` | Đóng 9 khoá, sáu KDG/T4 dat, không definition; khớp dạng base cho chưa đánh giá. SP2-F03 đã được sửa ở biểu hiện cũ. |
| `DANG` | Đóng được **một số biên trả phép xanh**; không biểu diễn snapshot giữa các lệnh ghi metadata, không nhất quán về verdict. Một chỉ số k không thay trạng thái từng trường; SP3-F03. |
| Chốt ngoài + lưới + X6 | Mục tiêu 5 cho cả hai marker khi cả hai đường đã xảy ra; X6 mức 2 phải giữ chúng nếu biểu diễn được. Bảng chưa có fixture kết hợp; không suy từ các case đơn lỗi là đã khép tổ hợp. |

## 7. Bảng đo lại lời khai và nền fixture

Thời điểm đo hiện tại có trong từng JSON: lấy nguồn lúc `2026-12-03T04:02:40.765177Z`; chạy lại script tác giả hoàn tất `04:04:33.827092Z`; đo ADR/lịch sử mã `04:04:48.688890Z`; suite nền hoàn tất `04:07:07.254875Z`; các probe r3 và kiểm nguồn cuối có timestamp riêng. Các giờ `03:09:48Z`, `03:56:22Z`, `01:30:09Z` trong SPEC là **giờ lịch sử được tác giả khai**: tái lập kết quả không xác thực được đồng hồ hay lần chạy lịch sử.

| lời khai / đối tượng | phép đo | kết quả |
|---|---|---|
| SPEC và HEAD được giao | Băm trước đọc; `measure_claims.py`; `check_final_state.py` | SHA256 `32c0fd59a169c190dfd514eed1257162fccb6250c796349f8e58c77910d890c9`; HEAD `29a9ce373e0e72b1270cea5f05e3e306542434f0`, tree `b75066bfeb920b0482c34825388491bc00ad5e0e`. Khớp. |
| Base, lịch sử đầy đủ | `git -C src rev-parse origin/master`; `--is-shallow-repository` | `f40e2f4885c5f3425504470fcc3355bb1be33ca4`, `false`. Không fetch thêm; không chứng minh server chưa đổi sau snapshot người dùng cấp. |
| Product base | SHA256 byte blob | `14b5bea083d239fc94fcb3dcac61d419675421eef77b639dec736e238cd5e264`. |
| Test base | SHA256 byte blob | `b76093710feeeffb8f2853304980d9cc5c6870cb4a945af35cae6d74ed3f48bb`. |
| Hai tệp so với 695916e | So byte từng blob, `claims.json` | Cả hai giống hệt; số mutant cũ 293 có thể đối chiếu trên base này. Registry tổng thể có +1 dòng, riêng regex MOI không đổi; không nói toàn registry giống nhau. |
| Đặc tả gốc wp1494 r5 | `git show a819291bb08af5e72cdd833b86544ea48d97b1fd:ops/specs/wp1494-r1/SPEC.md` rồi băm | `345520e199ba7072c2bea92b876a3db1877cabce7969f82a379bb078d1dc2e4d`. Đã đọc §3/4/5/6/7/9 và bảng đột biến. |
| r1/r2 của wp1561 | `measure_sources_r3.py` đọc đúng commit | r1 `d1cb785a7b85e23751bbdeb74a184bb903e394c0dcb5001521240d987f52eda6`; r2 `51afcabd66b9edf642dc036104153464f4868bbd9d2e6f2640c20cb30acadb90`. |
| Ba khai ADR có đúng một dòng/OID40 | `measure_claims.py`, fullmatch từng dòng | 1/1/1 khai; không có dòng khai 0052 song song 0055. |
| ADR-0053 tại 8ab100793df9831505f495543a74044b91c2c9ab | `cat-file -e OID:path`, `OID^:path`, đếm trong `rev-list --first-parent origin/master` | **rc 0 / rc128 / đúng 1 lần**. |
| ADR-0055 tại d2e3052d479d140b7e7b91df41ec4914fab7d544 | Cùng ba phép | **0 /128 /1**. Trần lời gọi PR theo khai này khác đơn vị review spec của Mission. |
| ADR-0060 tại 36d7c5dcdcbbb27176b75135125b9009f9fe0587 | Cùng ba phép | **0 /128 /1**. Không suy từ việc có tên ADR trong SPEC là đã hợp lệ. |
| Script tác giả dựng đúng F4a/F4b | Đọc cả `do_sha.py`, `do_luoi.py`; chạy trên clone base ngoài nguồn, `.git` thư mục, abbrev7 | Đúng `gh(vang,vang)`, id10/20 ởF,30/40 ởP, attempt20=2, repack receipt chứa definition `not_measured`; F4b đổi khung đầu và đóng tay như SPEC. Không nhập tệp đích ở HEAD khác băm. |
| Output script tác giả | Chạy `do_sha.py <base>`, `do_luoi.py <base>` rồi so bytes với `*.out` | Cả hai rc 0, stderr rỗng, **byte-identical**. SHA256 stdout lần lượt `55eea77b4a72917f9e16bd8c0dba5da863df5c42157678c9281f27b50171526a`, `e2446ae23632d03b4200cdff81e8c440e53d5ada0e0dd2bab0f5562d6e00912c`. |
| “Hai lần cùng kết quả” | `do_sha.py` lặp hai lượt; probe độc lập dựng lại cùng fixture | Hai lần trong script và lần độc lập cùng hash/report. `do_luoi.py` không tự lặp toàn bộ hai lần trong một invocation; việc reviewer chạy lại và khớp output lưu xác nhận kết quả lặp hiện tại, không xác thực số lần tác giả chạy ở 03:56. |
| N_a tổng | `probe_r3.py`, `F4a.json` | rc 0; S=`fresh/khung_xanh`; `ma_chi_tiet=khung_xanh`; SHA audit=e×40; trước 11-28, mới 12-05; nghĩa vụ[]. |
| N_a khung | Canonical JSON hash | `8d7da5cecad3cfb0aad4990fc80006bf11ec69c4247111b398f34ba6938fb299`: P dat với30/40, F dat với10/20. |
| N_a(20) | So toàn dict/receipt | attempt2, head_sha=a×40, C10, mốc F 12-12, definition gồm `trang_thai=not_measured`, `workflow_sha=null`, `ly_do=github.workflow_sha vang`; cả7 phép `[dat,dat]`. |
| N_a thông tin còn lại | So `F4a.json` | sha_master=a×40; so_sanh=`{status:ahead,ahead_by:0,behind_by:0}`; nhip_tim_truoc=`{trang_thai:vang,ma:vang}`; kenh_giao_tin=`chua_do`; thong_bao_hoan=null. Các trường T/F/P/câu/sự kiện được khoá bằng hash toàn báo cáo. |
| N_a đủ 20 khoá | `sorted(N_a)` | `F P T cau_master dong_den dong_den_truoc ghi kenh_giao_tin khung ma_chi_tiet ma_ly_do nghia_vu nhip_tim_truoc schema sha_audit sha_master so_sanh su_kien thong_bao_hoan trang_thai`. Đúng tập và số 20. |
| N_a hash toàn bộ | `json.dumps(...,sort_keys=True,ensure_ascii=True,separators=(",",":"))` | `cd3b8ea399c6205d6e57c6b52b574fe848d952a7c0b39de73e12849426e81b5e`. |
| N_b tổng/khung | `F4b.json`, cùng phép băm | rc 1; S=`stale_or_missing/slot_cu_chua_dong`; SHA null; trước=mới 11-14; một nghĩa vụ khung 11-21/gộp vang. 11-28 đóng tay với lý do đúng; P/F bằng N_a. Khung hash `840ca421cb0d47023322ac226ea9e889b3be9dc8dbffdb7a6413a89483ac0d14`. |
| R của F4b (SPEC dòng 184) | Trace base trước E tại 719, `boundaries-r3.json` | **Sai lời khai**: thực tế `[2026-11-21T19:17:00Z, 2026-11-28T19:17:00Z, 2026-12-05T19:17:00Z]`; SPEC bỏ P=12-05. Băm N_b vẫn khớp vì script để base tự tính R. SP3-F04. |
| N_b hash toàn bộ | Canonical JSON | `838a95290c186000d1dd190a0dba1eef7210e2de0d684857510bb3032091f281`. |
| `ghi` N_a/N_b | So toàn dict và log vật lý | Đúng 7 khoá: W0vang,W2da_gui,W3dat,W5da_gui,W6 dat,W7da_gui,W8dat;2 PATCH/1 POST. N_a có 8 lời gọi pha ghi kể từ GETref: GETref,GETcompare,PATCH,GETissue,POST,GETcomment,PATCH,GETissue. N_b bỏ GETcompare vì SHA audit null, còn 7. Không suy số log chỉ từ số PATCH/POST. |
| Lưới base trên F4a/F4b | `do_luoi.py`, độc lập O1 | Cả hai rc 1/S1 G/khung {}, ghi như N_a,2 PATCH/1 POST. Đây là nền lỗi cần sửa, không phải sản phẩm mới đạt. |
| F4a-cạn và N_c | Chỉ đổi `TRAN_GIAI_NEN_TONG`; `probe_r3.py` | Tổng sau 10=14431,sau 20=28731,sau 30=43162,sau 40=57593 byte. Cap 14430 làm 10 khác N_a;14431 giữ 10 và cạn trong 20;14432 cùng kết quả. Tối thiểu **trên trục tổng giải nén, các trần khác giữ nguyên** là 14431. |
| N_c hash/giá trị | So base chạycap 14431 | `381e40110c9dcb77f5d44ffa9a27f1430d99a74254cefb67c23e493eea0c01d5`; rc 1/S1 het_tai_nguyen_danh_gia;10 nguyên N_a,20 KDD/mã cạn;30/40 đúng TOI_THIEU với mã cạn. Bổ sung được phần tác giả để executor đo, không sửa SPEC. |
| O10d13 khoá bỏ | Hiệu tập20 trừ7 khoá nguồn giữ | Đúng 13: F,P,T,cau_master,dong_den_truoc,kenh_giao_tin,khung,nghia_vu,nhip_tim_truoc,sha_master,so_sanh,su_kien,thong_bao_hoan. |
| Số ca r3 “37” | Đếm hàng, mở rộng các số ca được ghi tường minh | 32 hàng; +5 do O5, +3 do O10a, +2 do O10e ⇒42. 37 là subtotal trước O11. Loại O14 cũ vẫn41. O12/O13 còn có tình huống con; chưa cộng thêm vào cận dưới này. SP3-F04. |
| “~60 đột biến” | Quét tên mutant trong cột phải, loại tên trường/trạng thái | **64 tên phân biệt**; dấu~ phù hợp ước lượng. Không phải 64 mutant đã có mã hoặc đã giết; một tên nhiều hàng chỉ đếm1. `sources-r3.json` giữ danh mục. |
| Dòng và số return | AST/đọc blob, `claims.json`/`sources-r3.json` | `_phan_luot`631–671, `_danh_gia`694–767; return S1 trước E tại 704/707/711/717, sau E734. Lưới960–963, X0/1/2/5/6 khớp vùng đã trích. T4 gọi702, mẫu T4 dat628; ghi watermark741. Con trỏ119/206 sai như SP3-F04. |
| RV4 kích thước tham chiếu | `git diff --numstat dac537e 6ffb936 -- <2 tệp>` | Product+16/−5, test+30/0. Khớp. |
| Ước lượng r3 và trần | Cộng hai khoảng đã ghi | +110…170 cộng+330…450 ⇒ **+440…620**. Là SUY; chưa có H để đo numstat. Trần sensitive6 tệp/450 dòng thêm đúng ADR0053, write set2 tệp; không xin nâng chỉ vì đầu trên620. |
| Suite cũ và 293 mutant | `python3 -B ops/canh_tuoi_audit_test.py` tại clonebase | rc 1; **480/481 ca**, **289/293 mutant**, tự kiểm phân hạngDAT(5), TONGDO. Một ca `n16_socket_that` PermissionError;4 `f02_nen_han`, `f02_nen_han_bien`, `f02_nen_socket`, `f02_nen_loi` không có nền đạt. Không cấp tín dụng cho5 phép này. |
| MOI | Rerun `probe_oracles.py`, đọc đúng item registry | Cũ481/481+293/293 và số mới500/500+310/310 đều khớp;499/500 hoặc309/310 không khớp. Regex không cần sửa vì tăng số; tổng đạt không thay danh mục tên mutant. |
| RV5 / phép ánh xạ nuốt trạng thái | Mutant thật trên bản sao và strict witness | Ca committed0→0 SỐNG; strict0→3 đúng tên. Quét biểu thức `.get(v[0],"-")` chỉ thấy927; nghĩa vụ quét mọi cách so tương đương vẫn giữ, không coi mẫu từ khoá là chứng minh hết toàn lớp. |
| Ruff | `python3 -m ruff --version`; đọc pin CI | 0.15.15; pin tại 196/1098. Đây là **đo pin/version**, không phải barelint đạt. Barelint/delta trên H chưa có: not_run. |
| Mục tiêu/write set/N2 | `measure_sources_r3.py` | 8/8 mục tiêu có 1 đường:1–6product,7–8test. SPEC N2 hash `6a7ff139ad6b2987ab982c9731ea43d291dbd10d6124944c08a9c5125e937efd`: giao nộp registry và file đo tuỳ chọn, không giao2 tệp wp1561. |
| Nguồn OOS-01 | Blob review mã lượt 5 | Hash `ce0e534b00c628037fd7071ca7da945ec5ea5fe28f14075feec6b6967666d034`; OOS-01 P2 có điều kiện khi lỗi lập trình thoát; không tuyên bố đã tìm đầu vào thường tự gây lỗi. |
| Lịch sử các lớp trọng tâm | Hàngfinding review wp1494 1–5 + SP1/SP2 | Oracle: F03 lượt 1,F03 lượt 2,RV3-F03,RV5-F01 =4, cộng2 review spec=6 tiền nhiệm. Bằng chứng: RV4-F01/OOS-01=2 mã, cộngSP1/SP2=2 spec. Khớp các danh tính, không đếm lần nhắc trong bảng đối chiếu là finding mới. |
| Lịch sử điều phối / giới hạn số lần | Comment M8 và các bảng nguồn | `precedent-over-rule` có **2 biểu hiện trong cùng comment M8**, `gate-input-under-declared` cũng2 biểu hiện; không chứng minh2 lượt review độc lập. Số 3 của `bounded-evaluation-order-dependent` chưa tái lập theo cùng đơn vị “finding mới”: thấyF02 ở mã lượt 1/2, các lượt 3/4 giữ nhãnVÁHỜ. Không dùng số 3 ấy để tính tỷ lệ hay cấp lượt. |

[Kết quả script tác giả](evidence/author-rerun.json), [đo khai báo](evidence/claims.json), [đo nguồn](evidence/sources-r3.json), [suite nền](evidence/baseline-tests.log) lưu đầy đủ phép đo. Script `measure_sources.py` lượt 2 được **điều chỉnh nhãn r2→r3** thành `measure_sources_r3.py`; không chạy nguyên bản rồi giả vờ các mẫu cũ còn đúng.

## 8. Ngân sách, E và điểm dừng

Nguồn [r132](evidence/MCR-1172-r132.md) hash `487218c7…`, [r133](evidence/MCR-1172-r133.md) hash `11698d86…`; cả hai đọc từ commit `409198ce7a877caacd7134e9ae7332969d3bc4c4`. r96 hash `2d9a60a5eda9537475d7bb0901e882fef2d97d96a2ad4a4aa0d97c76862e73a9` chỉ là nguồn mặc định/phạm vi Windows, không thắng quyết định cụ thể mới hơn.

| trục / điểm hỏi | đối chiếu | kết luận |
|---|---|---|
| Soạn/review đặc tả | r132 review 2; r133 cấp tác giả 3 và review 3, hard stop; SPEC dùng đã 2 trước lượt này | Đúng. Lượt hiện tại kết thúc làm review 3/3; không được lấy r96 review 6 làm phần dư. |
| Executor 3, review mã 3, connector 2, CI PR 3/rerun 1, full_m9 1 | r132 ghi đủ đúng các mức tại dòng ngân sách | Đúng nguồn/đơn vị, đều là điểm dừng. Các số đã dùng 0 là trạng thái tác giả khai trước mã, không kiểm được tổng tiêu dùng ở phiên khác. |
| Lời gọi Codex mỗi PR | Dòng ADR-0055 hợp lệ, bảng ADR độc lập với số review/attempt | Không trộn lời gọi và lượt review, không dùng một trần để vô hiệu trần kia. |
| Windows | r132 “theo M3”; r96 `windows_ci_runs=0`, `windows_local_runs="B3 only: owner desktop first, then VM"` | R3 ghi đúng chỉ B3; nếu H required phải có lượt cấp cho #1561 hoặc miễn đúng H, E2. Không tự dùng budget B3. |
| Duyệt băm sau approve | r133 chủ kho chọn duyệt băm rồi Mission ghi revision/cấp lease | Có quyết định cụ thể, E2 đã nêu; không phải checkpoint tự bịa từ ADR-0067. Vì verdict này chặn, chưa đến bước ấy. |
| Kích thước | r133 chỉ hỏi khi numstat thật>450 | R3 đúng. Không yêu cầu nâng trần ở lượt review này do ước lượng 620. |
| Lớp lặp / tỷ lệ không hội tụ | §12 tự dừng/xét lại; chỉ hỏi nếu E1/E3 thực sự | R3 đã bỏ suy diễn “lặp⇒E1”. Tái diễn 7 lần và hai chuyển tiếp<50% đủ để dừng vòng; đồng thời hard stop r133 có hiệu lực độc lập. |
| Nền fixture lệch | R3 cho executor dừng/báo điều phối; E3 chỉ khi mâu thuẫn quyết định chủ kho | Đúng phân biệt báo số đo với hỏi thẩm quyền. Nền F4a/F4b lần này không lệch. |
| P3/M9/nâng trần | Miễn P3 còn theo cổng hiện hành; miễn M9/nâng trần là quyền chủ kho | E2 phù hợp. Không được miễn P2 bởi comment P3 hay rc K5. |
| M5/M6/M8/M12 | Executor commit cục bộ, review offline trước push, draft/connector đúng H, audit trước push, làn lưu trữ | Không thấy tái diễn hai biểu hiện tiền lệ M8. Đây là kiểm hợp đồng tương lai, không phải chứng nhận đã chạy gate. |

[M8 đính chính](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7196507884) phân biệt P2 OOS-01 phải vá với RV5 P3; [miễn RV5 đầy đủ](https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7198022915) giao rõ việc siết oracle vào packet này. Hai raw comment đọc lại nằm trong [bằng chứng](evidence/github-comments-current.json). Không dùng tên actor làm bằng chứng độc lập về danh tính người quyết; căn cứ giao việc cũng được người dùng chỉ rõ trong yêu cầu này.

L1–L7 của `soan-spec`: L1/L5 còn lỗi số đếm/dòng (SP3-F04); L2 đạt 8/8 đường; L3/L6 còn no-op/thiếu quan sát (SP3-F01); L4 đã mang lịch sử cũ, không reset (cần giữ phân biệt lần/biểu hiện như bảng đo); L7 không còn finding mở về checkpoint. Mục 4 và protocol §8.3 yêu cầu review toàn lớp đã được áp vào cả câu cũ, bảng mới và các biên ngoài danh sách tác giả.

## 9. KHÔNG ĐO ĐƯỢC / giới hạn tín dụng

- **Chưa có mã wp1561**: không chạy được ba tầng L9/cleaner/chốt ngoài mới hay mutant mới trên ứng viên. Các phép R là hợp đồng quan sát, không phải kết quả code. Không cấp assurance merge/lease/land từ review này.
- **Một ca socket và bốn mutant phụ thuộc** bị sandbox từ chối. Giữ kết quả 480/481 và 289/293, không ghi 481/481 hoặc 293/293. Không suy lỗi PermissionError thành regression sản phẩm.
- **Windows, GitHub schedule/transport thật, CI PR, full_m9, M3/M9 exact H, numstat sau sửa** chưa đo. Không dispatch hay ghi GitHub để đo chúng.
- **Giờ lịch sử và ngân sách tiêu dùng ở phiên khác** không có runtime receipt độc lập tại lượt này. Kết quả hiện tại khớp không xác thực thời điểm 03:09/03:56/01:30. Số 3 lịch sử `bounded-evaluation-order-dependent` chưa tái lập cùng đơn vị, như đã ghi ở bảng đo.
- **Model/effort phục vụ và session/run ID độc lập** không có metadata để chứng thực; không tự nhận đã xác minh tên model/mức suy luận người dùng yêu cầu.
- **Thiết bị stdout hỏng vật lý** không đo; summary ngoài scope. Các đầu vào bất thường/đối kháng ở X6 chỉ nêu bằng lời. Không dựng object lạ, vòng tham chiếu hay payload va khoá mới để chạy trong lượt này; chỉ phát lại JSON đầu ra bình thường và đọc mã/quy tắc.
- Snapshot đầu có HEAD/tree/status và các băm trọng yếu; **không có inventory ignored kèm hash toàn bộ ngay từ đầu**. Kiểm cuối bổ sung tracked/index/untracked/ignored; không suy snapshot thành chứng minh không có bất kỳ ghi rồi hoàn nguyên trong toàn lịch sử run. Các hành động thực hiện ở lượt này không sửa nguồn; bản sao test nằm ngoài `src/`.

## 10. Tái chạy và phạm vi bằng chứng

Các lệnh sau chỉ tạo bản sao tạm ngoài nguồn và ghi `out/evidence/`. Chạy `prepare_base.py` một lần; nó ghi đường bản sao vào `scratch-path.txt`. Các probe mặc định đọc đường ấy. Đừng dùng đường tạm cũ sau khi lượt review đã dọn.

```bash
python3 -B out/evidence/prepare_base.py
python3 -B out/evidence/measure_claims.py
python3 -B out/evidence/measure_sources_r3.py
python3 -B out/evidence/probe_paths.py
python3 -B out/evidence/probe_more_paths.py
python3 -B out/evidence/probe_oracles.py
python3 -B out/evidence/probe_r2.py
python3 -B out/evidence/probe_r3.py
python3 -B out/evidence/probe_boundaries_r3.py
python3 -B out/evidence/probe_named_r3.py
python3 -B out/evidence/replay_checks_r3.py
python3 -B out/evidence/check_final_state.py
```

`probe_oracles.py`/`probe_r2.py` giữ các phép so **r1/r2** để tái lập finding cũ; không lấy các dòng true→true của chúng làm kết luận r3 còn đúng cùng biểu hiện. R3 được xét bằng probe mới và bảng đối chiếu ở trên. `probe_named_r3.py`:18 chứng nhân,17 ĐỎ đúng tên và 1 xanh (O2a); không thay danh mục 41/42 ca tương lai. O1a exact được chạy riêng trong `probe_r3.py`.

Tái chạy hai script tác giả và suite tại base vừa dựng:

```bash
python3 -B - <<'PY'
from pathlib import Path
import subprocess, sys
root = Path.cwd()
ev = root / 'out/evidence'
base = Path((ev / 'scratch-path.txt').read_text().strip()) / 'base'
for name in ('do_sha', 'do_luoi'):
    script = root / 'src/ops/specs/wp1561-r1/do-nen-r3' / (name + '.py')
    result = subprocess.run([sys.executable, '-B', str(script), str(base)], capture_output=True)
    expected = script.with_suffix('.out').read_bytes()
    print(name, 'rc=', result.returncode, 'same_bytes=', result.stdout == expected)
result = subprocess.run([sys.executable, '-B', 'ops/canh_tuoi_audit_test.py'], cwd=base,
                        capture_output=True, text=True)
print('suite_rc=', result.returncode)
print('\n'.join(result.stdout.splitlines()[-10:]))
PY
```

Trong quá trình soạn probe có lỗi chẩn đoán riêng (JSON hoá khoá datetime, chọn line-event cho hàm `_da_dong` một dòng); đã sửa probe và chạy lại rc 0. Không tính các lỗi của probe ấy là finding sản phẩm hay mutant chết đúng lý do. Các artifact cuối là lần chạy hoàn tất; suite nền chỉ chạy một lần trọn, không có mã sản phẩm bị sửa giữa các phép đo.


## 11. Kiểm tra kết thúc

Đo nguồn cuối lúc `2026-12-03T04:39:45.206025+00:00`: HEAD/tree và băm SPEC vẫn đúng định danh đầu báo cáo; hai tệp đích bằng blob HEAD/base. `status`, `diff --binary`, `diff --cached --binary`, danh sách untracked và ignored đều **0 byte**. Verdict lượt1/lượt2 người dùng cung cấp bằng từng byte bản committed. [Biên nhận kiểm cuối](evidence/final-state.json).

Đã dọn bản sao tạm riêng lúc `2026-12-03T04:39:53.841808+00:00`; không đụng các thư mục `review-1/`, `review-2/` được cấp. Giữ toàn bộ verdict, script, log và JSON bằng chứng trong `out/`; [biên nhận dọn](evidence/cleanup.json). Băm/size hiện vật bàn giao ở [manifest](evidence/artifact-manifest.json).

Kết luận tại điểm dừng: **changes_requested — 3 P2 + 1 P3; không mở lượt 4, không triển khai mã trong lượt này.**
