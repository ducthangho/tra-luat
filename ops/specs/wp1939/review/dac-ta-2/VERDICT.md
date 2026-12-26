verdict: changes_requested
reviewed_sha: 1ab56eb213806304a49c02e7b7631d6a1f733a6d
spec_sha256: 58878b11408fa07b958e8ab2d99f5138a4c00bbf51eefd7b0cd0086cf9956af9

# Review độc lập đặc tả wp1939 r3, lượt 2

Codex của OpenAI, GPT-6, qua API, trong sandbox Linux offline. Tree của đối tượng review là `2f0db48d4604a0d8cf4be4068246ff6ae465d012`. Bản thử được áp trên checkout rời của `93ada135f6b702c21e6f30efd1395b044def4b2a` để đo khả năng nghiệm thu của đặc tả.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F04 | **VÁ HỜ** | `python3 -Bu review-evidence/probes.py` cho H1 `rc=3 [tron kho tran]` và H2 `rc=3 [tron kho]`. `python3 -B review-evidence/tie-live.py` xác nhận rằng với hai nhánh cùng giây và trần 1, bản thử xoá `ops/a`, đột biến xoá `ops/z`. N1 và N3 vẫn cho biên nhận sai mà lọt chốt, N2 ra đúng tiền tố vì lỗi vô can. |
| F05 | **VÁ SINH LỖI MỚI** | `probes.py tiep` cho H3 `rc=0 CHUA DO DUOC`. H4 cho `DAT` với biên nhận đúng và `DO` với biên nhận xoá nhánh mới dù kho kiểm chứng có replace ref. Cùng một tag `loi` kèm mục nhánh trùng tên/SHA, chạy `python3 -I` với từng luật cho `r2 DO ['trung muc']`, `r3 DAT`. Các đường đọc có bằng chứng lỗi khác ở N4–N6. |
| F12 | **ĐÃ VÁ THẬT** | `probes.py` cho đủ bốn chế độ `3 receipt False refs_equal True stamp_equal True`, dòng dấu đứng trước `DỪNG [3]: đọc ngày commit rc=1: gia`. Đột biến đưa dấu xuống sau truy vấn bị y05 giết ở `[dau vao] kho`. |

## BẢNG LỚP

| Slug | Finding IDs | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F04 | Mở | P2 | Dùng oracle độc lập cho tên mặc định, ngày nguyên dạng, toàn bộ mục, ref và dấu. Phân biệt sai hành vi với lỗi vô can. | H1, H2 đã chết. N1–N3 cho ca lọt hoặc tín hiệu sai nguyên nhân. Trường ngày có khoảng trắng được tiêm. |
| `chay-kho-khong-co-bien-ghi-ro` | F05 | Mở | P2 | Kiểm kiểu biên nhận, mode và trạng thái, xử lý phần bằng chứng vắng độc lập, bảo toàn ĐỎ đã biết. | H3/H4 đạt. N4–N7 và so luật cũ/mới kiểm lớp này, A5 thật chưa đo. |
| `thoi-diem-ghi-dau-dau-vao` | F12 của lượt 1 | Đóng | — | Phát dấu trước truy vấn ngày khi đã có bảng TienDo. | H5 đủ bốn chế độ và đột biến đổi thứ tự chết ở chốt dấu. |
| `dot-bien-tuong-duong-lam-do-oan` | F13 | Mở | P2 | Chỉ yêu cầu giết đột biến có hiệu ứng phân biệt được, khớp chính xác phép đổi và tín hiệu. | N8 chạy phép tách tại dấu cách đầu tiên, so với phép tách mọi dấu cách của bản thử. |

**Còn mở 0 P0, 0 P1, 3 P2, 0 P3.** Hội tụ theo §12 là **1/3 lớp** giữa hai verdict đặc tả của wp1939. F13 là lớp mới. Có một chuyển tiếp dưới 50%.

Theo ADR-0069 Q3/Q4, hai lớp F04 và F05 đã có hai lần kế thừa, cộng lượt 1 và lượt 2 thành **lần xuất hiện thứ tư** của từng lớp. Q6 đòi mục sổ mới neo lượt 2 cho mỗi lớp trước khi tiếp tục đường vá, có thể dùng một mục sổ đủ cả hai lớp. Mục sổ trên Issue #1939 neo lượt 1 là dữ kiện của người soạn, chưa xác minh offline. Một lần xuất hiện tiếp theo của một trong hai lớp chạm dừng cứng Q4. R1 dùng một lời gọi theo ghi chép trong đặc tả và không có verdict để tăng số lần xuất hiện lớp. Giữ ID F04/F05 trong Q5. Chốt cùng finding ID của `record-review` áp ở đường state phù hợp, và phiên này không ghi vào state review mã. Đối chiếu trần revision với Q2–Q3 và hồ sơ lời gọi trước khi chọn đường tiếp theo.

## FINDING

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

Sửa các dòng 80–97 và A1. Phép so trọn bắt phản chứng đảo khoá tên với `3 [tron kho tran]` và phản chứng coi ngày 0 là cũ riêng khi khô không trần với `3 [tron kho]`. Tuy vậy, dấu `[tron ...]` hiện cũng biến lỗi không liên quan thành bằng chứng giết đột biến. Trong `python3 -Bu review-evidence/probes.py`, chỉ thêm `KeyError("lỗi vô can")` trước chốt tuổi, cả y01, y03 và y04 đều trả rc 3 với đúng tiền tố A1 và dòng `[1]`. Từ rc và tiền tố ghi vào handoff, reviewer có thể ghi đủ bằng chứng A1 dù chốt chưa kiểm được mục đang xét. Cần tách khác biệt về danh sách khỏi lỗi tiến trình. Hai phản chứng parser ở S2 và phép ép kiểu cũ ở S1 cần tự kiểm đúng loại lỗi và vị trí tạo lỗi. Mọi ngoại lệ vô can phải ra tín hiệu khác.

Điền thêm hai biên của chính G3 và G5. Các dòng `N1-mac-dinh` cho sáu ca xanh khi cả bộ lọc lẫn dấu thay nhánh mặc định bằng hằng `master`. Đổi nhánh mặc định của kho thử thành `main`, biên nhận chuẩn có `master, ops/cu, ops/moi` và đột biến xuất `main, ops/cu, ops/moi`. Trong đột biến, dấu và biên nhận cùng bỏ sót `master` nên R vẫn `DAT`, giống đối chứng. Một triển khai như vậy có thể bỏ hẳn nhánh cần xét và vẫn qua A1 và A3. Dòng `N3-trim` cho hai ca y01/y03 xanh dù chuẩn hoá khoảng trắng quanh số. Tiêm trường ngày ` 1` cho nhánh có committer hỏng, nhánh đổi từ `khong_do_duoc/D6.tuoi` sang `se_lam` ở chạy khô. Đo thêm nhánh mặc định khác `master` với `master` là nhánh thường, dùng tập ref thật làm oracle cho cả biên nhận và dấu. Thêm giá trị số dương có khoảng trắng vào S2 và đột biến cắt khoảng trắng. Phép tiêm N3 kiểm hợp đồng của đặc tả về đầu ra Git. Chưa quan sát Git thật in số như vậy. [probes.log](review-evidence/probes.log)

### F05 · P2 · `chay-kho-khong-co-bien-ghi-ro`

Sửa luật R dòng 101–105, cụ thể là xử lý lỗi vào và phép dựng tập cặp từ các mục. Hai phản chứng cũ đổi màu đúng. Log có hai dấu cùng dòng trả `CHUA DO DUOC`. Kho có replace ref trả `DAT` với biên nhận đúng và `DO` nếu đổi nhánh mới thành `da_lam`. Các phản chứng cùng lớp mới có hai hậu quả. Thứ nhất, R thoát 1 vì thiếu tệp log hoặc một mục thiếu khoá `sha`, dù mục khác ghi xoá nhánh mới. Cùng biên nhận với log rỗng trả `DO`. Theo lệnh đã đóng băng và quy tắc về mã thoát, A5 có thể ghi chưa đo được thay vì mở packet sửa cho vi phạm thấy rõ. Thứ hai, kiểm hồi quy trên một biên nhận của bản thử cho thấy màu thay đổi khi chuyển tag cũ sang `loi` và giữ cả mục nhánh cùng tên và cùng SHA. R mẫu của r2 trả `DO … ['trung muc']`, R đóng băng của r3 trả `DAT`. [tag-loi-song-song.log](review-evidence/tag-loi-song-song.log)

Ngoại lệ khôi phục tên nhánh từ `tag loi` nhận cả biên nhận chạy khô. Bỏ mục nhánh cũ, đổi tag tương ứng sang `loi`, giữ nguyên dấu, rc đầu vào 0: R vẫn `DAT`, trong khi mã nền cấm ghi trạng thái `loi` khi khô. R cũng trả `DAT` khi các trường đầu biên nhận ghi `schema=khac.v1, lenh=pr, packet=1939, dot=2` nhưng danh sách mục giữ nguyên. Kết quả nằm ở các dòng `N4`–`N6` trong [probes.log](review-evidence/probes.log).

Chốt rõ miền đầu vào của R, kiểm định danh và trạng thái hợp lệ theo chế độ, đọc từng mục độc lập để giữ mọi vi phạm đã xác định khi một chứng cứ khác thiếu. Chỉ cho `tag loi` thay mục nhánh trên biên nhận làm thật của lượt thất bại. Đưa mode và kết quả bước/lệnh từ bằng chứng cùng attempt vào quy tắc tương ứng. Bộ kiểm R cần có đối chứng dương cho ngoại lệ hợp lệ và âm cho biên nhận chạy khô, bước `success`, tệp log vắng, trường SHA vắng và loại biên nhận sai.

### F13 · P2 · `dot-bien-tuong-duong-lam-do-oan`

Sửa hàng S2 dòng 90 và ràng buộc dấu A1 dòng 99. Hàng S2 yêu cầu giết cách **tách tại dấu cách đầu tiên**. Đổi từ `d.rsplit(" ", 1)` sang đúng `d.split(" ", 1)` cho rc 0 ở cả y01–y05 và H4 (`N8-tach-dau-tien` trong [probes.log](review-evidence/probes.log)). Với dòng hợp lệ, hai phép tách như nhau. Với `hai tu <SHA>`, phép tách đầu tiên cho `hai`, không phải số. Với trường ngày `1 abc`, phần nhận làm SHA còn kèm `abc `, nên không trùng SHA dùng để tra cứu. Kết quả cả hai trường hợp vẫn giữ đúng nhánh vì ngày không đo được. Đột biến trong bản thử chết vì dùng `d.split(" ")` *không có giới hạn*, gây lỗi bung tuple, và không thực thi phép đổi ở hàng S2. Một Executor dùng parser của bản thử và tạo đúng đột biến đã nêu sẽ bị A1 đánh đỏ dù không làm đổi hành vi theo G3.

Đổi hàng S2 thành phép đột biến thực sự làm đổi hành vi, chẳng hạn bung dòng thành đúng hai biến bằng cách tách mọi dấu cách, hoặc dùng trường cuối làm SHA và cắt khoảng trắng quanh ngày trước khi kiểm số. Ghi rõ đầu vào và hiện tượng mong đợi ở từng trường hợp. Duyệt cả các đột biến gắn dấu `[tron` theo hiệu ứng quan sát được để không đánh đồng đột biến tương đương, lỗi parser dự kiến và lỗi vô can.

## BẢNG SĂN

Các hướng N1–N8 là phép săn lượt 2. H1–H6 dùng lại tên trong verdict lượt 1. Mọi kho trong bảng đều là fixture cục bộ. Các lệnh `probes.py` và `probes.py tiep` dùng Python với `-Bu`. [probes.log](review-evidence/probes.log)

| Hướng | Giả thuyết | Lệnh và output rút gọn | Kết luận |
|---|---|---|---|
| H1 · khoá tên khi cùng giây | Đảo thứ tự tên lọt chốt, đổi nhánh thật sự bị xoá. | `probes.py` → `3 [tron kho tran]`. `python3 -B review-evidence/tie-live.py` → gốc `ops/a da_lam`, đảo khoá `ops/z da_lam`. | **KHÔNG PHẢI LỖI** của chốt mới trước phản chứng cũ |
| H2 · số 0 nguyên dạng | Bỏ riêng bảo vệ 0 khi khô không trần lọt chốt. | `probes.py` → `3 [tron kho] … se_lam`, `probes.py tiep` → Git in `0 <SHA>` với commit thiếu committer. | **KHÔNG PHẢI LỖI** của chốt mới trước phản chứng cũ |
| H3 · hai dấu cùng dòng | R nhận dấu đúng nằm cuối thông điệp sai. | `probes.py tiep` → `CHUA DO DUOC`. Một mốc giờ GitHub đúng khuôn với một dấu → `DAT`. | **KHÔNG PHẢI LỖI** |
| H4 · replace ref ở kho đo | Replace ref đảo nhóm ngày và màu. | `probes.py tiep` → Git in `978307200 1578355200` với/không replace. R cho biên nhận đúng `DAT`, biên nhận xoá nhánh mới `DO`. | **KHÔNG PHẢI LỖI** |
| H5 · truy vấn ngày lỗi | Dấu chưa được phát khi truy vấn ngày trả lỗi. | `probes.py` → cả bốn chế độ `3 … refs_equal True stamp_equal True`, có lỗi gốc, không có tệp JSON. | **KHÔNG PHẢI LỖI** |
| H6 · ngày nhiều từ | Parser làm sập cả lượt khi nhận `bad date <SHA>`. | `probes.py tiep` → `0`, nhánh hỏng `khong_do_duoc/D6.tuoi`, nhánh kế `se_lam`. | **KHÔNG PHẢI LỖI** với đầu ra tiêm |
| N1 · bỏ nhầm nhánh mặc định ở cả hai nguồn | Cả danh sách và dấu đều cứng hoá `master`, R xác thực nhầm cùng tập. | `probes.py` → 6 rc 0. `probes.py tiep` → biên nhận chuẩn có `master`, bản sai có `main`, cả hai R `DAT`. | **LỖI** F04 |
| N2 · lỗi vô can có đúng dấu | Một ngoại lệ vô can được tính là chốt so kết quả. | `probes.py` → `KeyError` tiêm trước chốt, y01/y03/y04 `3 [tron kho] … [1]`. | **LỖI** F04 |
| N3 · số dương đệm khoảng trắng | Trim trước kiểm số biến ngày không đo được thành ngày cũ. | `probes.py` → y01/y03 rc 0. `probes.py tiep` → chuẩn `khong_do_duoc/D6.tuoi`, trim `se_lam`. | **LỖI** F04 với đầu ra tiêm |
| N4 · mất màu ĐỎ | Thiếu log hoặc khoá của một mục che vi phạm ở mục khác. | `probes.py tiep` → `1 FileNotFoundError` hoặc `1 KeyError: 'sha'`. Cùng vi phạm với log rỗng và mục đủ khoá → `0 DO`. | **LỖI** F05 |
| N5 · sai loại biên nhận | R bỏ qua schema, lệnh và packet ở đầu biên nhận. | `probes.py tiep` → `N5-sai-loai-bien-nhan 0 DAT` với `lenh=pr`, `packet=1939`. | **LỖI** F05 |
| N6 · lỗi tag trong biên nhận khô | `tag loi` thay được mục nhánh hoặc xuất hiện song song với mục nhánh dù lượt khai chạy khô. | `probes.py tiep` → `0 DAT` khi bỏ mục nhánh. `python3 -I` với hai script trên [ca song song](review-evidence/tag-loi-song-song.json) → r2 `DO`, r3 `DAT`. | **LỖI** F05 |
| N7 · cùng đích ở hai namespace | R đòi mọi tên đích khác nhau xuyên cả nhánh và tag, đánh đỏ trường hợp hợp lệ. | `probes.py tiep` → `0 DAT` cho nhánh và tag cùng tên, từng namespace có một mục. | **KHÔNG PHẢI LỖI**. Bản tóm tắt dòng 103 có thể ghi rõ đếm theo cặp (loại, đích). Script là chuẩn. |
| N8 · tách ở dấu cách đầu tiên | Đột biến được nêu giữ nguyên hành vi nên bị A1 đánh đỏ oan. | `probes.py tiep` → `N8-tach-dau-tien` có 6 rc 0. `signs.py` → đột biến khác `tuoi_ngay_hai_tu_lam_sap` rc 3 với `[tron kho] 'hai tu' [1]`. | **LỖI** F13 |

## KIỂM MỤC TIÊU, NGHIỆM THU VÀ LUẬT

| Mục | Kết quả review |
|---|---|
| G1, ADR-0070 | Bản thử đổi đúng D6(a) và đúng blob G1. D5 tiếp tục điều chỉnh nhánh cũ, D3/D4 đo y02, D7/D8 được canh qua giới hạn mã và ca cũ. G2/G3 nói rõ cả hai hậu điều kiện giữ nhánh và không tạo tag. D9 về phạm vi E4 phù hợp thao tác dự kiến. |
| G2, G3, G4 | Bốn đường chạy, mốc 7 ngày, biên bằng giây, ngày hiện tại giả, committer khác author, nhánh đã gộp, tương lai, truy vấn theo SHA và replace ref được thử. B chỉ dùng giới hạn số xoá khi làm thật. Chạy khô có `--toi-da` được xếp thứ tự nhưng không cắt, theo G2 xét tiếp như B. So trọn bắt thứ tự, danh sách và ref. F04 và F13 ghi phần còn hụt. |
| G5, G6 | Dấu quan sát trước lỗi truy vấn ngày, lấy từ TienDo và so mẫu độc lập. Độ phủ tên nhánh mặc định còn hụt ở F04. Fixture đặt ngày author và committer cho nhánh, ca mới dùng mốc ghim. |
| A1 | 73 ca xanh, 134 đột biến được harness xếp giết, 50 mới đều in tiền tố đúng hàng, H4 cũ và hai phép tự kiểm đúng hạng. F04 cho thấy cùng tiền tố vẫn có thể là lỗi vô can. F13 cho thấy hàng S2 mô tả một phép đổi khác bản thử. |
| A2 | Đủ năm ca đúng rc và tiền tố trên mã nền. H4 xanh trên cả hai. |
| A3, R | Biên nhận lưu sẵn cho đúng màu dương/âm. R chỉ đối chiếu tuổi và tính nhất quán của biên nhận với dấu, phép giữ D5 cho nhánh cũ có đối chứng riêng. Các lối đo xanh giả và mất ĐỎ ở F05. |
| A4 | Diff ba đường dẫn, dấu cách, blob ADR, AST gồm cả decorator, tên ca/đột biến cũ và ngoại lệ H4, môi trường ngày và các cổng offline đã đo ở bảng dưới. CI, audit và selftest trên checkout Executor vẫn cần đúng T. |
| A5 | Workflow Ubuntu chạy `nhanh` trước `pr` trong cùng bước, dùng `set -euo pipefail`, tải artifact cả khi bước lỗi và gắn `run_id` cùng `run_attempt`. Quy tắc phải giữ ĐỎ của attempt cũ đã rõ. F05 còn làm mất ĐỎ trước khi áp quy tắc. Kết quả và mode của attempt lịch thật chưa đo được. |
| L1, L2 | Các số 7 ngày, trần 1 trong fixture, số ca và số đột biến có đơn vị. G1 vào ADR, G2–G5 vào `ops/don_rac.py`, G6 vào `ops/don_rac_test.py`. A5 dùng artifact đã có. |
| L3, L6 | G1/A4 dùng toàn blob với đối chứng B khác blob. A2 có vế âm trên nền, R có vế dương/âm và thử mốc giờ GitHub. Lỗi đo theo tiền tố, độ phủ và đột biến tương đương ở F04/F05/F13. |
| L4, L5 | Bốn bản ghi wp1929 qua Q5. Tổng các lớp kế thừa khớp, số khô và kích thước đều được đo lại offline. Thời điểm phép đo gốc có trong đặc tả. Số lease/PR tại 07:07Z thuộc dữ kiện trực tuyến và cổng sẽ đo lại tại thời điểm cấp lease. |
| L7, ADR-0067 | Mục phạm vi khai E4/E5, các câu hỏi quyền thuộc chủ kho có E2. Rà QĐ2/QĐ5 và cổng K6 hiện có. Claim về phạm vi Mission #1506 và comment Issue #1939 chưa đo được offline, không suy quyền tự duyệt băm hay tự cấp lease từ claim này. |
| ADR-0069 | Có dòng khai Q1, có lịch sử kế thừa và dẫn Q2–Q4. Xử lý lượt lặp theo phần BẢNG LỚP, với dữ kiện sổ online vẫn chưa kiểm. Rà đường thu hẹp theo Q3 mục 1 khi hết trục revision và đường tách theo Q3 mục 2. |

## BẢNG ĐO

Linux, Python 3.13.18, Git 2.43.0. Phép đo thực hiện ngày 26-12-2026. Các kết quả dưới đây thuộc bản thử hoặc biên nhận lưu sẵn, còn T và base lease chưa có.

| Hạng mục | Lệnh | Kết quả |
|---|---|---|
| Neo spec/HEAD | `sha256sum cay-kho/ops/specs/wp1939-r3.md`, `git -C cay-kho rev-parse HEAD HEAD^{tree}` | Khớp đúng hai neo ở đầu verdict và tree. Băm r2 và wp1929 r4 cũng khớp đặc tả. |
| Nền bản thử | `git -C review-r3 ls-tree HEAD <ba tệp>` và `git -C cay-kho merge-base --is-ancestor 93ada13 refs/remotes/origin/master` | Ba blob đúng dòng 38. Nền là tổ tiên của `origin/master` cục bộ `6ec7a668c2a098c23e52c28b4259efe579f83f30`, rc 0. Nhánh từ xa hiện tại chưa xác minh. |
| Phạm vi/kích thước G1/A4 | `git -C review-r3 diff --numstat`, `diff --check`, `hash-object docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` | 3 tệp đúng write set, +261/-25. Theo thứ tự tệp là +4/-1, +21/-7, +236/-17. Whitespace rc 0. Blob ADR `ff98d71d796cc38055e95bbb673d7d20eddf47ef`. Dưới 6 tệp/450 dòng thêm của ADR-0053 và cả ngưỡng cũ 3/300. |
| Dòng khai trần | `git cat-file -e <L>:<ADR>`, lặp trên `<L>^1`, và so với `git rev-list --first-parent refs/remotes/origin/master` | Cả 0053, 0055 có blob ở OID land, rc 0. Cha thứ nhất không có, rc 128. Cả hai thấy trên first-parent của ref cục bộ ở kho không shallow. Chưa đo ref vừa fetch. |
| AST và ca cũ | `python3 -B review-evidence/meta.py` | 39 hàm/lớp cũ, chỉ đổi `lenh_nhanh`, thêm `ngay_theo_sha` và hằng `TUOI_NHANH`. 68 ca cũ chỉ đổi H4, 84 đột biến cũ chỉ đổi neo `toi_da_theo_ten`, giữ 2 tự kiểm. [meta.log](review-evidence/meta.log) |
| A1, A2 và biến môi trường | `python3 -B review-evidence/matrix.py` điều phối bốn tiến trình `python3 -B ops/don_rac_test.py --mot-ca <ca>`, mã B qua `DON_RAC_MA`. `signs.py` tổng hợp kết quả | 73/73 mỗi lượt, ngày đặt là `2026-12-26T09:22:07Z`. y01–y05, H4 của bản thử đều rc 0. Với B, thứ tự y01…y05, H4 là `3 [tron kho]`, `0`, `3 [tron kho]`, `3 [tron kho]`, `3 [ca lenh]`, `0`. [signs.log](review-evidence/signs.log) |
| Đột biến | Cùng ma trận. Mỗi bản đột biến có `lease_publish.py` bên cạnh khi cần và dùng ca đích. | 134/134 `GIET`, 50/50 đột biến `tuoi_*` khớp tiền tố, H4 cũ `rc=3` đúng chốt nhánh cũ nhất. Hai đối chứng vô can và sống sót lần lượt rc 4 và 0, đúng hạng. Tổng hợp `TONG: DAT`. Chi tiết xem F04/F13. [matrix.jsonl](review-evidence/matrix.jsonl) |
| R và bộ phản chứng | `sha256sum cay-kho/ops/specs/wp1939/luat_r*.txt`, `python3 -I cay-kho/ops/specs/wp1939/luat_r_kiem.py.txt` | Hai băm khớp dòng 101, 27/27 màu và `KIEM R: DAT`, rc 0. [kiem-r.log](review-evidence/kiem-r.log) |
| A3 lưu sẵn | `python3 -I cay-kho/ops/specs/wp1939/luat_r.py.txt bang-chung/<T hoặc B>.json cay-kho bang-chung/<T hoặc B>.log`, `meta.py` | Cả hai lần đo nguồn rc 0 tại 09:11:16Z và cả hai lần chạy R rc 0. **B:** 531 nhánh, 484 `se_lam`, 128 trong đó mới, 101 tag mới, R `DO`. **Bản thử:** R `DAT`, dấu 531 nhánh, 138 mới, 393 cũ, 0 hỏng, 372 tag cũ, 356 nhánh `se_lam`. Đủ 523/523 đối tượng commit phân biệt. Cùng trạng thái và mã cho 393/393 nhánh cũ. |
| ADR, doctrine và Ruff A4 | Trong bản sao rời, `python3 -B .claude/dev/packet_loop.py adr-song --root .`, `doctrine-scan --root .`, `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` | Cả ba rc 0. ADR 70/70, doctrine 20 tệp/0 vi phạm, Ruff 0.17.8 đúng CI và `All checks passed!`. |
| Selftest cục bộ | `python3 -B scripts/tl.py --selftest` ở hai checkout rời nền và bản thử, so tập dòng `[FAIL]` | Cả hai rc 1, 1778/1794, trùng đúng 16 ID đỏ. Vế selftest của A4 cần kết quả trên checkout Executor. [Nền](review-evidence/selftest-B.log) [Bản thử](review-evidence/selftest-trial.log) |
| Tổ tiên lớp và trần | `kiem-verdict` trên chuỗi bốn bản ghi wp1929, `meta.py` đếm tập lớp mỗi verdict | Cả 4 hợp lệ. Năm lớp kế thừa có 4, 4, 3, 2, 2 lần đúng thứ tự đặc tả. Sáu lớp còn lại mỗi lớp 1 lần. |
| Online và exact T | Chưa chạy | Không đo được offline: Mission #1506 revision 2, mục sổ `xet_lai_cach_lam` trên Issue #1939, kết quả quét lease/PR trực tuyến, exact B của lease, exact T, CI, audit, Windows CI và A5 trên attempt lịch thật. |

Ma trận giữ hiện vật trong sandbox. Harness của lần đo ma trận đã dùng `TMPDIR=/tmp` cho thư mục Git fixture tạm và tự dọn chúng. Tôi đã đặt `TMPDIR` về `review-evidence/tmp` cho các phép đo tiếp theo và cho script tái lập. Bản clone `cay-kho/` được giữ ở chế độ đọc và không push.

## CHỐT WINDOWS

Áp ADR-0060 M3 trên ba đường dẫn và diff của bản thử, theo đúng thứ tự.

1. Làn M8 không khớp vì diff có mã thực thi.
2. Không có đường dẫn thuộc danh sách M3.2. Chạy `git -C review-r3 diff --unified=0 -- '*.py' '*.ps1' '*.sh' '*.yml'` rồi lọc dòng thêm/sửa theo các chuỗi M3.2, được 0 dòng, `rg` rc 1. Đặc tả khai `windows: unknown`.
3. Làn chỉ tài liệu không khớp vì có hai tệp Python.
4. **Reviewer chốt `not_required` cho phạm vi đo được.** Workflow chạy `nhanh` trên `ubuntu-latest` và Task Windows gọi `may`. AST xác nhận `lenh_may`, parser, `dung_guong` và `TienDo` giữ nguyên văn bản. Reviewer mã áp lại từ bước 1 trên `B..T`. Khi bộ phân loại cổng K6 còn trả `unknown`, cổng hiện hành vẫn đòi dòng chốt của chủ kho neo exact head theo E2. CI Windows trên T là vế riêng của A4.

## KIỂM BẢN GHI Q5

`python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp1939/review/verdict_lop/dac_ta-1.json` → `HỢP LỆ: wp1939 dac_ta-2 ket_luan=changes_requested`, rc 0.
