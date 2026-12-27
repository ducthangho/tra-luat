verdict: changes_requested
reviewed_sha: 0b15a24ffe7db43a79d5f5ac9001ba558feaff65
spec_sha256: feb6fb6daa88a4eaeab97488c721b1fd69a76d268e8a62051238f5ededa14479

# Review đặc tả wp1929 r3, lượt 3

Đối tượng là [wp1929-r3.md](cay-kho/ops/specs/wp1929-r3.md), tree của HEAD `bd5b7c7f1971a34790e117de965196ab87a0f1d3`. Reviewer độc lập OpenAI Codex, GPT-6, phiên Codex API có shell cục bộ, offline. Hai checkout rời cùng ở `93ada135f6b702c21e6f30efd1395b044def4b2a`. `ban-sao/` nhận bản vá thử, tree `dbcdebf642ad2e416222ab4111e9de94fc9db6dc`. `nen/` cung cấp mã đối chứng. B lúc cấp lease và ứng viên T còn chưa có. Các thử nghiệm làm thật dùng máy chủ Git bare trong sandbox và API giả. `cay-kho/` sạch qua `git status --porcelain`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu [lượt 2](cay-kho/ops/specs/wp1929/review/dac-ta-2/VERDICT.md), SHA `6ab85079f5661fbaf307f08853791fc6ce03e147`, và [lượt 1](cay-kho/ops/specs/wp1929/review/dac-ta-1/VERDICT.md), SHA `b4509cfe3c9e8fbbd3533ea008e90a5a4011b056`. Lệnh `san.py`, `dot_bien.py` và các ca Git chạy từ gốc sandbox với `GIT_ALLOW_PROTOCOL=file` và `TMPDIR="$PWD/review-r3/tmp"`.

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | `python3 -B review-r3/san.py S2 mutants`. Đổi ref ở hai thời điểm cho `thu H1 rc 0` và `thu TienDo rc 0`, nhánh mới `giu/D6.tuoi`, đúng SHA, còn ở remote, không tag, tag nhánh cũ đúng SHA H1. Đột biến đổi ký tự thứ 8 của SHA mục giữ sống qua y01, y03, y04, cả ba rc 0. |
| F04 | **VÁ HỜ** | `python3 -B review-r3/dot_bien.py` cho `DUNG_DAU 23 / 23`. `python3 -B review-r3/san.py mutants S4` cho đột biến sai thứ tự tên rc 3 `[thu tu]`, áp tuổi khi làm thật theo packet rc 3 `[dot1 that]`. Đột biến ghi biên nhận rồi vẫn trả rc 3 sống qua các ca đã thử. Đột biến bỏ thứ tự tuổi riêng ở chạy khô có trần cũng sống qua y01 và H4. |
| F05 | **VÁ HỜ** | `python3 -B review-r3/do.py` và `python3 -B review-r3/san.py S6S7`. Mục thừa và mục thiếu đều ĐỎ. PR đổi cho một cặp `CHAY_LAI`. Cùng khác biệt D5.3 ở cả ba cặp vẫn bị buộc ĐỎ. Ca S7 rc 4 bị xếp `LUOT_HONG` hoặc `DO`, tùy nguyên nhân. A3 vẫn `DAT` với 0 nhánh cũ đối chứng, A5 có thể đạt cả hai vế khi đã xoá nhánh ngày 0. |
| F07 | **ĐÃ VÁ THẬT** | `python3 -B review-r3/do.py`. Vế A4 nhận đúng blob `ff98d71d796cc38055e95bbb673d7d20eddf47ef`; nền, đổi 8 ngày, đổi D7, ngắt dòng tùy ý và biến câu luật thành khối mã đều đỏ. |
| F08 | **ĐÃ VÁ THẬT** | `rg -n '^NGUOI_CO_THAM_QUYEN|if loai == "unknown" and' nen/ops/lease_publish.py nen/.claude/dev/packet_loop.py` cho `("ducthangho",)` và K6 đòi dòng neo H. Dòng 122 và 133 của r3 gắn E2 với cổng còn đòi quyền chủ kho và giữ đủ điều kiện quyết định của từng hàng sau chuyển tiếp. Đã đối chiếu QĐ2–5 và bảng hiệu lực ADR-0067. Dữ kiện plan và uỷ quyền thực tế vẫn cần đọc lại khi đến cổng. |
| F09 | **ĐÃ VÁ THẬT** | `rg -n 'Lệch thì|Hết trần lời gọi' cay-kho/ops/specs/wp1929-r3.md` và `rg -n '^1\. \*\*thu hẹp|^2\. \*\*tách' cay-kho/docs/adr/0069-*.md`. Dòng 36 dừng cấp lease khi B lệch. Dòng 120 dẫn Q2–Q4 và giới hạn thu hẹp vào revision thứ tư bỏ G, không thêm G. Khi cần thêm lượt trên trục lời gọi đã hết hoặc chạm Q4 thì chỉ tách. Không có đường thêm revision đầy đủ hay hỏi nâng trần. |

## BẢNG LỚP

| class_slug | Finding IDs | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| `tuoi-khong-neo-sha` | F01 (lượt 1–3) | mở | P2 | Buộc đối chiếu toàn bộ SHA mà H1 đã chốt. | S2 ở hai thời điểm, đột biến đổi đầu và cuối SHA, kiểm tag/CAS. Bản thử sửa đường chạy chính, phép thử SHA còn lỗ hổng. |
| `nghiem-thu-khong-phu-tung-chot` | F04 (lượt 1–3) | mở | P2 | Đòi đủ hậu điều kiện theo từng chế độ và dấu riêng. | y01–y04, H4, 23 đột biến khai báo, đột biến biên nhận lỗi lệnh và thứ tự khô có trần. Chưa có test trên T. |
| `chay-kho-khong-co-bien-ghi-ro` | F05 (lượt 1–3) | mở | P2 | Dùng ảnh chụp đúng lượt, so đầu vào tương đương và kiểm đủ nhánh/tag ở A3/A5. | Biên nhận thật lưu sẵn, thay đổi trong fixture, mô phỏng điều kiện lịch. Chưa có lượt lịch của T. |
| `kiem-pham-vi-adr-thieu-ve-am` | F07 (lượt 1–2) | đóng | — | Neo blob ADR đúng byte. | Đối chứng nền, sửa ngày, D7 và cấu trúc Markdown tại bản thử. |
| `sai-diem-hoi-chu-kho` | F08 (lượt 1–2) | đóng | — | Đọc cổng và từng điều kiện uỷ quyền tại lúc làm. | Đối chiếu ADR và hai cổng trên mốc nền. Plan, quyền và người giữ thực tế chưa đo offline. |
| `duong-ra-khi-cham-tran` | F09 (lượt 2) | đóng | — | Áp đường Q3 theo trục chạm và dừng cứng Q4. | Kiểm văn bản với B lệch, cần thêm lời gọi và revision thu hẹp. Chưa có state cấp lease thật. |
| `anh-chup-h1-doi-nghia-lenh-dung-chung` | F10 (lượt 3) | mở | P1 | Giới hạn ảnh chụp tuổi vào đường cần dùng hoặc quy định tường minh hợp đồng riêng cho PR và lọc theo packet của máy. | Chạy PR và máy với ref dịch sau H1, làm thật trên fixture. Tiêm lỗi ở trường ngày. Chưa đo dịch vụ và task Windows thật. |

Còn **1 P1, 3 P2** thuộc 4 lớp, 0 P0, 0 P3. Lượt r2 → r3 đóng 3/6 lớp cũ, đúng 50%. Lượt r1 → r2 đóng 3/8. Chưa có hai chuyển tiếp liên tiếp dưới 50%. Lớp mới F10 đứng riêng. F01, F04 và F05 xuất hiện lần thứ ba, mỗi lớp cần mục sổ `xet_lai_cach_lam` mới neo lượt 3 theo ADR-0069 Q4/Q6 trước lượt kế tiếp. Việc ghi sổ trên Issue nằm ngoài phép đo offline này.

## FINDING chi tiết

### F01 · P2 · `tuoi-khong-neo-sha`

Sửa hàng G3 dòng 84–85 và chốt đích A1. Dòng 72 yêu cầu SHA của mục bằng SHA trên máy chủ. Bảng đòi đột biến đọc lại ref, SHA và ngày, nhưng thiếu đối chứng ghi SHA sai ở mục biên nhận mà tuổi, trạng thái, tag và CAS vẫn đúng. Bản thử cụ thể hoá chốt bằng `m["sha"][:7]`; S3 cho mã thoát 0 khi đột biến ghi SHA 40 ký tự sai ở vị trí thứ 8. Đột biến đầu SHA chết đúng `[sha]`. Nghiệm thu theo tập đột biến hiện ghi có thể ký nhận một phép so chỉ dùng 7 ký tự. Hậu quả là biên nhận làm thật có thể chỉ tới sai đối tượng Git, đồng thời kết quả canary đọc ngày theo SHA sai hoặc không đọc được. Mức P2 phản ánh lỗ hổng nghiệm thu đã đo. Phản chứng tạo tag sai sau H1 của lượt 2 đã được chặn ở bản thử r3.

Yêu cầu chốt so SHA đầy đủ cho cả ba ca dùng helper giữ nhánh, và so SHA mục cùng với SHA CAS và tag cho nhánh cũ đổi ref. Dùng đột biến ghi một SHA khác cùng tiền tố 7 ký tự trong riêng mục giữ, và một đột biến tráo SHA mục làm thật khi tag/CAS vẫn đúng. Chạy trong cả hai cửa sổ G3. Các đột biến đọc lại ref hiện hành tiếp tục kiểm nguồn dữ liệu.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

Sửa G6, các hàng G4/G5 và A2 dòng 86–92. G4 dòng 57 hứa cả lệnh đọc gương lỗi thì `Dung(3)` và không có biên nhận. r3 bỏ ca y05 của r2. y03 chỉ tiêm ngày sai từng dòng. Cả ba ca lỗi cũ `n01`, `n03`, `x19` chỉ chốt rc trong đường lỗi được thử. Đột biến ghi biên nhận trước khi trả lỗi vẫn xanh ở ba ca ấy, toàn bộ y01–y04 và H4. Biên nhận rỗng với rc 3 có thể bị dùng như dữ liệu đầu vào của người vận hành và gây màu khác với lỗi không có biên nhận ở A3. G5 quy định thứ tự cũ nhất trước hễ có `--toi-da`, trong khi hai ca có trần đều làm thật. Đột biến chỉ sắp theo tên khi chạy khô có trần qua y01/H4. Khi dùng chạy khô có trần để xem thứ tự xử lý, kết quả có thể khác lịch thật.

Bổ sung ca H1 lỗi đúng truy vấn gương, chốt rc 3, không sinh biên nhận, không đổi nhánh/tag và đột biến viết biên nhận trước khi trả lỗi. Kiểm riêng chạy khô có trần bằng tên ngược thứ tự ngày và một đột biến theo chế độ. Giữ đối chứng B đúng màu của các phép đã có. Với giới hạn A4, thêm ca mới hoặc cập nhật danh sách ngoại lệ một cách tường minh. Hai đợt packet làm thật, vắng tag ở nhánh giữ, tiếp tục sau ngày hỏng và thứ tự theo tên khi không trần đều đã có chốt đích trên bản thử.

### F05 · P2 · `chay-kho-khong-co-bien-ghi-ro`

Sửa A3 dòng 93–98. G3 neo kết quả vào H1, A3 lại đọc gương bằng lệnh khác sau lượt. Nếu ref đổi sau H1, A3 đánh đỏ đúng biên nhận G3. S2 đã tạo khác biệt này trên Git cục bộ, và đổi riêng SHA trong ảnh sau lượt ở `do.py` cho `DO tap T`. Khi H1 thất bại, có rc 3 và không biên nhận như G4 quy định. A3 chưa chỉ ra cách ưu tiên rc trước phép so hai tập trong tình huống tập biên nhận không tồn tại. Nếu dùng tập rỗng, phép so ĐỎ ngay, khác với đường chạy lại và ngưỡng ba cặp. Đối với D5, S6 một lần cho chạy lại đúng hướng, nhưng ba cặp cùng khác biệt do PR vẫn bị đánh đỏ mà không cần đầu vào D5 tương đương. Ngược lại, có 129 mẫu mới và 0 nhánh cũ chung vẫn ĐẠT, do thiếu mẫu cũ không là điều kiện chạy lại.

Sửa A5 dòng 106–111. Lượt S7 lỗi thành phần hiện đã bị loại. Vế ĐỎ chỉ đòi nhánh có ngày lớn hơn mốc. Một lượt có một nhánh mới giữ đúng, một nhánh cũ xoá được và một nhánh ngày 0 bị xoá vẫn đủ hai vế ĐẠT trong mô hình câu chữ. Mục tag mới thiếu mục nhánh tương ứng cũng có thể thoát phép kiểm dựa trên mục nhánh. Đây là xanh giả cho G4 và phần cấm tạo tag của G1–G3.

Với A3, thu bằng chứng từ đúng lần đọc H1, lưu tên nhánh mặc định mà lượt sử dụng, và xếp rc hoặc thiếu chứng cứ trước khi so tập. Nếu dùng hậu kiểm gương để phát hiện lệch thời điểm, xếp cặp lệch vào chưa đo được. So nhánh cũ khi đầu vào D5 tương đương có chứng cứ, yêu cầu ít nhất một mẫu cũ nếu định kết luận về giữ nguyên hành vi D5, và tách drift lặp khỏi hồi quy đã đối chứng. Với A5, kiểm từng mục nhánh và từng mục tag độc lập theo SHA và bằng chứng đầu vào của lượt, bao gồm ngày không đọc được, và chỉ chấp nhận lượt đúng blob, đúng lần chạy, bước dọn thành công. Chốt một lần bằng các đối chứng dương/âm trong bảng săn.

### F10 · P1 · `anh-chup-h1-doi-nghia-lenh-dung-chung`

Sửa dòng 66 và phạm vi ảnh chụp ở G3 dòng 56, thêm phép nghiệm thu cho cả hai lệnh dùng chung. Dòng 66 yêu cầu `pr` và `may` dùng ảnh chụp G3, đồng thời hứa kết quả khác được giữ nguyên. Bản thử cho thấy hai vế xung đột khi ref dịch trong khoảng từ H1 tới đọc API. Với `pr`, ref trong gương đã tiến và API trả trang cũ, bản thử dùng SHA hợp nhất lúc H1 để đóng PR hiện trỏ commit chưa vào master. Mã nền bỏ qua vì SHA không khớp. Với `may --packet 7`, tên nhánh cục bộ của clone là `claude/khac`. Khi nhánh packet đã tiến nhưng H1 còn ảnh SHA cũ, phép so HEAD làm clone nhánh khác lọt phạm vi packet. D8.neo vẫn xanh vì SHA cũ còn neo trên máy chủ. Bản thử gỡ clone, nền giữ. Riêng lỗi truy vấn trường ngày mới có thể dừng cả `pr` và `may` với rc 3 dù đường đọc của nền hoàn tất.

Giới hạn snapshot tuổi vào `nhanh`, giữ nguồn dữ liệu và đường lỗi của `pr` và `may` theo hợp đồng nền. Nếu chọn chuyển hai lệnh sang snapshot có ngữ nghĩa mới, đặc tả phải định nghĩa lúc cập nhật hoặc từ chối bằng chứng đã cũ cho từng tác vụ. Đối chứng tối thiểu gồm PR head đã tiến với danh sách PR trả SHA cũ, clone ngoài packet trùng SHA đầu nhánh cũ và lỗi toàn lệnh do trường ngày mới. Ba ca phải kiểm trạng thái thật sau thao tác trên fixture, thêm ca dương chứng minh PR đủ điều kiện vẫn được đóng và clone đúng packet vẫn được dọn. Việc gỡ clone ngoài packet và đóng PR đang có commit chưa gộp là hậu quả của việc bắt hai lệnh dùng ảnh H1 trong trường hợp đã đo, trái phạm vi D3/D7 và lời hứa dòng 66.

## ĐỐI CHIẾU MỤC TIÊU VÀ LUẬT

| Mục | Phạm vi đã quét | Kết quả |
|---|---|---|
| G1 | ADR-0070 D3–D7, D9, ranh giới D6(a)/(b), byte ngoài dòng thay | Đúng blob và đúng phạm vi. A4 đủ vế dương/âm. |
| G2 | Committer so với author, mốc giây từ `luc_utc`, tương lai, nhánh đã gộp, chạy khô, làm thật có/không trần và D3/D4 | y01, y02 và các đột biến đích cho đúng dấu. Hành vi xuống trần không lấn ngoại lệ packet. |
| G3 | H1, tên/SHA/ngày, mục nhánh, tag, CAS, các chỗ đọc ref D5 và hai lệnh dùng chung | Hai cửa sổ đổi ref của `nhanh` đạt ở bản thử, chốt SHA còn hở F01. Hợp đồng dùng chung vướng F10. |
| G4 | Git in 0, rỗng, chữ, nhánh cũ sau nhánh lỗi, lỗi toàn lệnh | y03 và lỗi thật của lệnh trên bản thử đúng hành vi. Thiếu chốt âm cho đường lỗi toàn lệnh và thiếu canary ngày hỏng, F04/F05. |
| G5 | Thứ tự theo tên và theo ngày, chốt tuổi trước trần, thứ tự có trần trong hai chế độ | y01/H4 kiểm tốt trần thật. Ca khô có trần còn hở F04. |
| G6 | Ngày author/committer tường minh cho `Kho.nhanh`, giờ ca mới, môi trường thừa kế và ca cũ | Hai môi trường cùng xanh. Răng theo G3/G4/G5 còn F01/F04. Ca cũ chưa đo được bất biến của lệnh dùng chung dưới drift, F10. |
| A1 | Bốn dòng tổng, kiểm màu và lý do chết từng đột biến mới | 23/23 đúng tiền tố; các đột biến ngoài ma trận còn sống, F01/F04. |
| A2 | Mã đối chứng B kèm `lease_publish.py`, tín hiệu chốt thay vì lỗi dựng kho | y01/y03/y04 đỏ đúng dấu, y02 và H4 xanh. Ca H1 lỗi toàn lệnh cần bổ sung, F04. |
| A3 | Rc, hai tập nhiều phần tử, lấy ngày theo mốc T, nhánh mặc định, đầu vào D5, mẫu mới và cũ, ngưỡng thử lại | Ảnh lưu 07:48Z đạt theo cả script tác giả và bộ đo độc lập. Vẫn có đỏ oan và thiếu đối chứng, F05. |
| A4 | Write set, byte ADR, AST ca/đột biến cũ, hai môi trường, scanner, Ruff, selftest và CI | Các phép đo cục bộ của bản thử đúng trừ selftest có cùng 16 ID đỏ với nền. CI và audit đúng T thuộc mốc trước merge, selftest Executor thuộc mốc trước push theo M5/M12. |
| A5 | Danh tính lượt, blob, chế độ, bước dọn, lỗi thành phần, nhánh/tag | S7 và tag mới có mục nhánh đã bị loại. Mẫu giả ngày 0 và tag thiếu mục nhánh còn qua, F05. Lượt lịch thật chưa đo. |

L1/L5. Các số đã kiểm phân biệt số nhánh ngoài mặc định, số mục `se_lam`, số mẫu B xoá được, số ca, đột biến chính và tự kiểm. Các số kho thật neo vào thời gian của biên nhận và các OID neo vào nền. Bảng đo ghi riêng phép đọc lại offline. Các số PR mở và người giữ lúc cấp lease vẫn cần phép đo trực tiếp ở mốc cấp lease.

L2. G1 chiếu vào ADR, G2–G5 vào `ops/don_rac.py`, G6 vào `ops/don_rac_test.py`. Giải pháp chốt H1 có thể ở helper trong hai tệp Python đã khai. A5 dùng workflow và artifact hiện có. Giới hạn ghi biên nhận `don_rac.v1` cần được giữ khi chọn cách thu bằng chứng phụ của A3.

L3/L6. Bảng có điều kiện đỏ, nhưng các phản chứng F01/F04/F05/F10 cho thấy chỗ còn thiếu phép đo hoặc phép đo ra sai màu. A4 so blob toàn tệp đúng vị trí nên vế dương trên r3, âm trên B và các sửa Markdown đều xác định. Dấu đột biến gắn từng đột biến và ca đích, được đo riêng đủ 23 dòng. Không có phép đếm số chỗ khớp gộp, regex cho số lượng viết bằng chữ hay lời khai vắng cổng cần đối chứng theo L6(c)–(e).

L4. `hinh_dang_ke_thua` khai `khong_ap_dung` cho packet tách theo Q3, đồng thời trỏ số lần xuất hiện trong chính wp1929. Đối chiếu hai bản ghi Q5 cũ cho năm lớp xuất hiện hai lần trước lượt này. Lượt này có ba lớp trong số ấy xuất hiện lại.

L7. Dòng khai Q1 đúng dạng. Áp Q2–Q4 theo thứ tự điểm dừng, không có ngân sách mềm. Đọc dòng 133 cùng điều kiện dòng 122 và ADR-0067, xung đột người giữ phải xử theo bất biến chống lease chồng lấn của Protocol §1. Khi cổng đổi, hỏi E2 khi thiếu quyền thực sự để qua cổng. Dữ kiện thành viên Mission và quyền hiện hành còn cần readback. Q4 không tự tạo điểm hỏi chủ kho.

## BẢNG SĂN

Lệnh trong bảng chạy từ gốc sandbox. `san.py` đặt API giả theo từng fixture, còn `do.py` đọc bản sao bằng chứng và tính màu theo câu chữ r3. Log đầy đủ ở [san.log](review-r3/logs/san.log) và [do.log](review-r3/logs/do.log).

| Hướng | Giả thuyết | Lệnh | Output thật cắt gọn | Kết luận |
|---|---|---|---|---|
| S2 · Ref dịch sau H1 hoặc TienDo | SHA và tag của `nhanh` đổi theo gương sau H1. | `python3 -B review-r3/san.py S2` | `nen H1 rc 4 … SHA_moi False … tag_moi cu`; `thu H1 rc 0 … SHA_moi True moi_con True … cu_con False tag_cu_dung True`; `thu TienDo rc 0` với cùng hậu điều kiện. | **KHÔNG PHẢI LỖI** của bản thử trên đường `nhanh` đã chạy. |
| S3 · SHA biên nhận tráo | SHA sai vẫn qua chốt giữ. | `python3 -B review-r3/san.py mutants` | `S3_sha_khac_hau_to y01/y03/y04 rc 0`; `S3_sha_khac_tien_to y04 rc 3 … [sha]`. | **LỖI**, F01. |
| S4 · Ghi biên nhận dù H1 lỗi | Chốt hiện có bỏ sót biên nhận ngoài hợp đồng. | `python3 -B review-r3/san.py S4 mutants` | `nhanh thu rc 3 bien_nhan False … loi77 True`; `S4_bien_nhan_du_rc3` rc 0 qua n01, n03, x19, y01–y04, H4. | **LỖI** độ phủ, F04. |
| S5 · Thứ tự tên và tuổi khi packet làm thật | Hai họ đột biến làm thật của lượt trước vẫn sống. | `python3 -B review-r3/san.py mutants`, `python3 -B review-r3/dot_bien.py` | `S5_sap_nguoc_khi_khong_tran y01 rc 3 … [thu tu]`; `S5_packet_chi_lam_that y02 rc 3 … [dot1 that]`; riêng từng đợt đều bị giết đúng dấu. | **KHÔNG PHẢI LỖI** ở hai phản chứng cũ đã tái dựng. |
| S6 · Mục thừa và PR mở giữa hai lượt | Thiếu/thừa mục hoặc đổi PR vẫn ra màu sai. | `python3 -B review-r3/san.py S6S7`; `python3 -B review-r3/do.py` | `S6 PR doi 0 0 SHA giong True cu ('se_lam', None) ('giu', 'D5.3')`; `S6_thua DO`, `S6_thieu DO`, `S6_PR_doi CHAY_LAI`; ba cặp cùng khác biệt thành `DO` theo dòng 98. | **LỖI** khi suy hồi quy ở cả ba cặp, F05. Hai phép kiểm mục thừa/thiếu đã sửa. |
| S7 · Lượt có lỗi giữa chừng | Có một mục xoá và một mục giữ đúng nên rc 4 vẫn xanh. | `python3 -B review-r3/san.py S6S7`; `python3 -B review-r3/do.py` | `S7 rc 4 set -e bo pr True`; A5 cho `LUOT_HONG False False` với lỗi ngoài packet, `DO False False` với lỗi của packet. | **KHÔNG PHẢI LỖI** đối với tình huống lỗi bước đã đo. |
| S8 · Chèn khối mã vào ADR | Phép kiểm ADR nhận nhầm luật hiển thị dưới dạng khối mã. | `python3 -B review-r3/do.py` | `A4 thu ff98d71d… True`; `A4 S8_Markdown b56de3fd… False`. | **KHÔNG PHẢI LỖI**. |
| N1 · PR thay head và danh sách PR trả SHA cũ | Ảnh H1 dùng chung có thể làm `pr` đóng PR vừa tiến tới commit chưa gộp. | `python3 -B review-r3/san.py PR` | `PR stale nen … khong_do_duoc … state open`; `PR stale thu … da_lam … state closed head_new True new_merged False`. Với API trả SHA mới, cả hai đều giữ PR, bản thử ghi thêm `khong_do_duoc`. | **LỖI**, F10. |
| N2 · Lọc clone theo HEAD cũ | Clone có tên nhánh khác lọt `may --packet` khi SHA của nhánh packet đã tiến. | `python3 -B review-r3/san.py MAY` | `MAY nen rc 0 muc None clone_con True`; `MAY thu rc 0 muc ('da_lam', None) clone_con False`. | **LỖI**, F10. |
| N3 · H1 phụ thuộc thêm truy vấn ngày trong `pr`/`may` | Lỗi truy vấn mới dừng lệnh dùng chung dù chúng không dùng tuổi. | `python3 -B review-r3/san.py S4` | `pr nen rc 0 bien_nhan True`, `may nen rc 0 bien_nhan True`; bản thử cả hai `rc 3 bien_nhan False … loi77 True`. | **LỖI**, F10. Fixture tiêm lỗi lệnh, không đo tần suất trên hệ thống thật. |
| N4 · Ảnh hậu kiểm gương và lỗi H1 | A3 nhầm drift sau H1 là hồi quy và không có đường đánh giá cặp thiếu biên nhận. | `python3 -B review-r3/san.py S2 S4`; `python3 -B review-r3/do.py` | Bản thử ghi đúng SHA H1 khi gương đã đổi; `N_mirror_doi_sau_H1 DO … tap T`; `N_rc3_khong_bien_nhan THIEU_BIEN_NHAN`, thay bằng tập rỗng cho `DO`. | **LỖI**, F05. |
| N5 · Đối chứng nhóm cũ rỗng | A3 đạt dù không so được bất kỳ nhánh cũ nào. | `python3 -B review-r3/do.py` | `N_khong_co_giao_nhanh_cu DAT`, 129 mẫu mới, 0 mẫu cũ chung, 393 cặp riêng mỗi bên. | **LỖI**, F05. |
| N6 · A5 với ngày không đọc được và tag thiếu mục nhánh | Hai vế A5 xanh khi có nhánh ngày 0 bị xoá hoặc tag mới thiếu mục nhánh. | `python3 -B review-r3/do.py` | `N_xoa_ngay_khong_doc_duoc ('XET_VE', True, True)`; `N_tag_moi_thieu_muc_nhanh ('XET_VE', True, True)`; tag mới có mục nhánh cho `DO`. | **LỖI**, F05. |
| N7 · Thứ tự khi vừa chạy khô vừa có trần | H4 chỉ phát hiện đổi thứ tự ở làm thật, y01 bỏ qua đường khô có trần. | `python3 -B review-r3/san.py mutants` | `N_bo_thu_tu_rieng_o_kho_co_tran y01 rc 0`; `h4_ rc 0`. | **LỖI**, F04. |
| N8 · Xác định nhánh mặc định của A3 | Có thể suy tên nhánh mặc định mà lượt dùng từ symbolic HEAD gương hoặc biên nhận. | `python3 -B review-r3/san.py default` | `remote_HEAD refs/heads/trunk mirror_HEAD refs/heads/master receipt_default_field False receipt_nhanh ['master']`. | **LỖI** nếu đọc từ HEAD của gương hoặc script đo hardcode master. Cần lưu tên mà lượt dùng, F05. |
| N9 · Chốt tag ở nhánh không đọc được ngày | G4 chỉ kiểm tag thật, bỏ tag giả chỉ xuất hiện trong biên nhận. | `python3 -B review-r3/san.py mutants` | `N_tag_chi_bien_nhan_nhanh_hong y03 rc 3 … [tag] ops/a-hong`. | **KHÔNG PHẢI LỖI** của y03 ở phản chứng này. |
| N10 · Hiệu lực thực tế của plan | Plan revision 2 và readback chấp nhận hướng chỉ gồm DON-RAC-A/B/C. | `git -C cay-kho ls-files 'ops/specs/*1506*'` | Không có tên tệp khớp. Gói chứng cứ không kèm nội dung comment 7130496088. | **KHÔNG ĐO ĐƯỢC**. |

## BẢNG ĐO

Đo lại offline ngày 26-12-2026, khoảng 07:53–07:59Z, Git 2.43.0, Python 3.13.18. Hai lượt kho thật trong chứng cứ cùng `luc_utc=2026-12-26T07:48:08Z`; nhãn T của chứng cứ là bản thử của người soạn.

| Phép đo / lệnh | Kết quả |
|---|---|
| `sha256sum cay-kho/ops/specs/wp1929-r3.md`; `git -C cay-kho rev-parse HEAD` | Khớp hai giá trị đầu verdict. Clone rời đúng nền; `git apply --check` và `git apply` rc 0. |
| `python3 -B review-r3/do.py`, blob tại B | ADR `de3fb16e64fdd288ef9faa79e26f7ae082d5627c`, mã `d33606731bb91fcec93b75ae3a55c96edc055c96`, test `967d90888dfeb2b25578809bf69a34a589447255`. |
| `python3 -B bang-chung/a3.py bang-chung` và phép đo độc lập `python3 -B review-r3/do.py` đọc .ref/.rc/.json | B/T rc 0/0. Mỗi bên 532 nhánh ngoài master. B có 485 mục `se_lam`, trong đó 129 là nhánh mới theo mốc T. 139 nhánh mới, 393 cũ, 0 không đo được, T có 356 `se_lam`. Có 393 nhánh cũ chung và 0 cặp tên/SHA riêng mỗi bên. Cả hai phép đo cho cặp gốc ĐẠT. |
| `git -C ban-sao diff --numstat`; `git -C ban-sao diff --check` | ADR +4/−1, mã +20/−21, test +150/−19. Tổng 3 tệp, +174/−41. `diff --check` rc 0. Dưới cả trần 6 tệp/+450 và ngưỡng dự phòng 3 tệp/+300 của ADR-0053. |
| AST từ `python3 -B review-r3/do.py` | 68 → 72 ca, thêm 4; 84 → 107 đột biến chính, thêm 23; 2 tự kiểm giữ nguyên số. Ca cũ chỉ đổi H4. Neo cũ đổi `tag_cu_rev_parse`, `toi_da_theo_ten`, `vo_can_KeyError` trong ngoại lệ A4. Không mất ID. |
| `python3 -B review-r3/dot_bien.py` | rc 0, 23/23 đột biến `tuoi_*` bị giết đúng ca và đúng dấu. [Mỗi đột biến và dòng DO](review-r3/logs/dot-bien.log). |
| Tại `ban-sao/`, `env -u GIT_COMMITTER_DATE python3 -B ops/don_rac_test.py`; lặp có `GIT_COMMITTER_DATE` bằng UTC hiện tại | Cả hai rc 0, `CA: 72/72 dat`, `DOT BIEN: 107/107 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`. [Lượt bỏ biến](review-r3/logs/full-clean.log), [lượt đặt biến](review-r3/logs/full-env.log). |
| Tại `ban-sao/`, `python3 -B .claude/dev/packet_loop.py adr-song --root .`, lặp với `doctrine-scan`; `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` | Cả ba rc 0. 70 ADR/70 dòng, doctrine 20 tệp/0 vi phạm, Ruff 0.17.8 đúng bản ghim và sạch. |
| `python3 -B scripts/tl.py --selftest` trên hai checkout | Cả hai rc 1, 1778/1794, cùng 16 ID fail, tập sai khác rỗng. [Nền](review-r3/logs/selftest-nen.log), [bản thử](review-r3/logs/selftest-thu.log). Vế selftest của Executor chưa đo trên T. |
| Thẩm quyền và cổng từ xa | Plan revision 2 Mission #1506, plan_hash `4e408ab9…`, comment 7130496088, chỉ DON-RAC-A, B, C là dữ kiện người soạn đọc từ GitHub, **không đo được offline**. Số 0 người giữ/PR lúc 07:07Z và quyền đang hiệu lực chưa đo lại được. B cấp lease, T, connector, audit K4, CI PR/master, `full_mutant_audit` và A5 thật đều chưa đo. |

Các lệnh đối chứng là `python3 -B ops/don_rac_test.py --mot-ca <ca>` tại `ban-sao/`. Mỗi ca chạy một lần bằng mã bản thử và một lần với `DON_RAC_MA` trỏ tuyệt đối tới `nen/ops/don_rac.py`, cạnh `lease_publish.py`. [Log mã thoát và dòng chốt](review-r3/logs/a2.log).

| Ca | Mã thử | Mã nền |
|---|---|---|
| `y01_bien_7_ngay_ba_che_do` | rc 0 | rc 3, `[kho] ops/moi-1s: [('se_lam', None, …)]` |
| `y02_hai_dot_cua_packet_khong_xet_tuoi` | rc 0 | rc 0 |
| `y03_mot_ngay_hong_thi_giu_rieng_nhanh_ay` | rc 0 | rc 3, `[hong ''] ops/a-hong: [('se_lam', None, …)]` |
| `y04_mot_anh_chup_da_doi_chieu` | rc 0 | rc 3, `[sha] dung_guong ops/moi: [('loi', None, …)]` |
| `h4_toi_da_cu_nhat_truoc` | rc 0 | rc 0 |

## CHỐT WINDOWS

1. **M3 bước 1.** Làn lưu trữ không khớp vì diff có mã sản xuất và kiểm thử dưới `ops/`.
2. **M3 bước 2.** Ba đường dẫn nằm ngoài danh sách bắt buộc và đặc tả khai `windows: unknown`. `python3 -B review-r3/windows.py` chạy bộ phân loại trên tree thử, `keyword_lines 0 classifier unknown counter_required required`. Vế `required` không khớp trên diff đã đo. [Log Windows và M9](review-r3/logs/windows.log).
3. **M3 bước 3.** Miễn theo tài liệu không khớp vì diff chứa hai tệp `ops/*.py`.
4. **M3 bước 4.** Chốt **`not_required`** cho phạm vi đặc tả và diff thử hiện đo. Workflow `nhanh` chạy trên Ubuntu. Đường dùng chung với task `may` Windows thay dữ liệu thu từ Git và cách chuyển tên/SHA, không phụ thuộc cách xử lý đường dẫn, encoding hoặc tiến trình riêng của hệ điều hành. F10 tái hiện trên Linux và liên quan thời điểm đọc ref/API. Reviewer mã phải phân loại lại B..T sau khi sửa. Nếu máy vẫn cho `unknown` và K6 chưa chuyển tiếp, áp dòng neo H của chủ kho tại cổng.

M9 bắt buộc `full_mutant_audit`; phép đo tree thử cho `M9 True`.

Bản ghi [dac_ta-3.json](dac_ta-3.json) qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp1929/review/verdict_lop/dac_ta-2.json`, rc 0, `HỢP LỆ: wp1929 dac_ta-3 ket_luan=changes_requested`.

KET_LUAN: changes_requested
