verdict: changes_requested
reviewed_sha: 6ab85079f5661fbaf307f08853791fc6ce03e147
spec_sha256: 522e075e4a5a76a673e8b3010bc39573c839ffe6fb4aa5fb46ecd32cc2eeec4f

# Review đặc tả wp1929 r2, lượt 2

Đối tượng là [đặc tả r2](cay-kho/ops/specs/wp1929-r2.md). Băm và HEAD khớp yêu cầu. Hai bản sao rời `review-r2/nen` và `review-r2/thu` cùng ở `93ada135f6b702c21e6f30efd1395b044def4b2a`. Chỉ bản sao `thu` nhận `ban-thu-r2.patch`. Bản thử dùng để kiểm hợp đồng trong đặc tả. B lúc cấp lease và ứng viên T chưa có. Các ca dùng Git cục bộ và API giả. Số liệu kho thật đọc từ bộ biên nhận được giao.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn F01–F08 là [verdict r1](cay-kho/ops/specs/wp1929/review/dac-ta-1/VERDICT.md) ở `b4509cfe3c9e8fbbd3533ea008e90a5a4011b056`. Các lệnh dưới đây chạy từ gốc sandbox.

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | `python3 -B review-r2/san.py snapshots`: đổi ref **sau** TienDo, nền trả `da_lam`, mất nhánh trẻ và tag trỏ SHA trẻ. Bản thử trả `0 khong_do_duoc D6.tuoi`, biên nhận đúng SHA, nhánh còn, không tag. Đổi ref **sau H1 và trước khi TienDo đọc ref**, bản thử vẫn trả `4 loi`, ghi SHA cũ chưa đối chiếu, tạo tag trỏ SHA cũ. CAS giữ nhánh trẻ trên máy chủ. |
| F02 | **ĐÃ VÁ THẬT** | `python3 -B review-r2/san.py clock`: sau bước dựng gương đồng hồ tiến 12 giây ở làm thật và 660 giây ở chạy khô. Cả hai biên nhận giữ `luc_utc=2020-01-08T00:00:00Z`, nhánh mới hơn mốc 6 giây đều `giu/D6.tuoi`. Nhánh đúng mốc là `da_lam` và `se_lam` tương ứng. Bảng đột biến bắt đổi mốc và đổi dấu so. |
| F03 | **ĐÃ VÁ THẬT** | `python3 -B review-r2/san.py unknown`: ngày commit hỏng và epoch thật đều cho `0`; bản thử ghi cả hai `khong_do_duoc/D6.tuoi`, xoá riêng nhánh cũ, chỉ tag cho nhánh cũ. Lệnh đọc ngày bị tiêm rc 77 cho `rc 3 receipt False remote_cu_con True tags []`. y03 kiểm thêm chuỗi rỗng và chữ. Lỗ hổng assertion không biên nhận thuộc F04. |
| F04 | **VÁ HỜ** | `python3 -B review-r2/dot_bien.py` cho `message prefixes: 18/18`. `python3 -B review-r2/san.py untested` vẫn cho `SONG_SOT` khi tạo biên nhận dù lỗi đọc ngày, chỉ sắp theo tuổi khi có trần, hoặc chỉ áp tuổi cho packet khi làm thật. |
| F05 | **VÁ HỜ** | `python3 -B review-r2/do.py`: bỏ mục nhánh trẻ nay cho `do 2`, thêm mục cùng tên với SHA ngoài gương cho `do 0`. `python3 -B review-r2/san.py evidence`: A3 đỏ khi có PR mở giữa hai lượt dù cùng SHA và đối chứng nhánh trẻ hợp lệ. A5 đủ cả hai điều kiện hành vi đang ghi dù lệnh nhánh rc 4 và lệnh PR bị bỏ qua. |
| F06 | **ĐÃ VÁ THẬT** | Hai lượt `python3 -B ops/don_rac_test.py`, bỏ biến ngày và đặt `GIT_COMMITTER_DATE` bằng UTC lúc chạy, cùng rc 0 và `73/73`. H4 xanh ở cả bản thử và mã nền với fixture mới. y01–y05 ghim `luc_utc`. |
| F07 | **VÁ SINH LỖI MỚI** | `python3 -B review-r2/do.py`: `ban_thu True; ngat_dong True; 8_ngay False; D7 False`. Cách gộp khoảng trắng mới còn cho `khoi_ma_Markdown True` khi toàn bộ đoạn luật chèn thành khối mã vì thêm dòng trắng và thụt bốn dấu cách. |
| F08 | **VÁ HỜ** | `rg -n '^NGUOI_CO_THAM_QUYEN' review-r2/nen/ops/lease_publish.py` chỉ ra `("ducthangho",)`. Đọc K6 trong `packet_loop.py` thấy máy phân loại `unknown` vẫn cần dòng chốt neo H từ chủ kho. Dòng 121 chỉ xét mốc chuyển tiếp, thiếu điều kiện QĐ5 nếu cổng lease đổi trước lúc thực thi. Plan Mission #1506 là dữ kiện người soạn đọc, **không đo được offline**. |

## BẢNG LỚP

| class_slug | Finding IDs | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| `tuoi-khong-neo-sha` | F01 | mở | P1 | Dùng chính tập tên/SHA H1 đã đối chiếu cho tuổi, biên nhận, tag và CAS. | Đổi ref ở hai thời điểm, kiểm SHA và ref/tag thật trên máy chủ bare. Chưa đo trên T. |
| `moc-tuoi-khong-dong-nhat` | F02 | đóng | — | Dùng cùng `luc_utc` và phép so giây xuyên ADR, mã, A3, A5. | Mô phỏng tiến đồng hồ, kiểm đúng mốc và chạy đột biến. A5 thực chưa có. |
| `ngay-khong-do-duoc-khong-co-doi-chung` | F03 | đóng | — | Tách lỗi một ngày ra khỏi lỗi cả lệnh và nhóm ngày cũ. | Git 2.43.0, ngày hỏng thật, epoch 0, rỗng, chữ, và lệnh lỗi cục bộ. |
| `nghiem-thu-khong-phu-tung-chot` | F04 | mở | P2 | Kiểm từng hậu điều kiện và từng chế độ bằng chốt đích. | y01–y05, H4, 18 đột biến khai báo và đột biến bổ sung. Chưa kiểm bộ test của T. |
| `chay-kho-khong-co-bien-ghi-ro` | F05 | mở | P2 | Đối chiếu hai chiều giữa gương và biên nhận, kiểm đầu vào D5 và xác minh kết quả lượt lịch. | Biên nhận kho thật đã lưu, ca PR đổi và lệnh lỗi cục bộ. Chưa có lượt lịch A5. |
| `fixture-phu-thuoc-moi-truong-may` | F06 | đóng | — | Ghim ngày fixture, ưu tiên ngày tường minh, ghim giờ của ca mới. | Hai lượt toàn bộ khác biến môi trường, Linux. |
| `kiem-pham-vi-adr-thieu-ve-am` | F07 | mở | P2 | So khớp cả cấu trúc đoạn Markdown và giữ nguyên byte ngoài vùng chèn. | Đổi ngày, D7, ngắt dòng và chuyển khối; chưa có blob T. |
| `sai-diem-hoi-chu-kho` | F08 | mở | P2 | Xét cả mốc hiệu lực, điều kiện uỷ quyền còn hiệu lực và readback của từng cổng. | Đọc ADR và cổng tại mốc 93ada135; chưa xác minh Issue/plan hoặc uỷ quyền đang còn hạn. |
| `duong-ra-khi-cham-tran` | F09 | mở | P2 | Áp đúng nhánh thu hẹp/tách của Q3 khi B mất hợp lệ hay hết một trục. | Đối chiếu văn bản Q2–Q4 với hai tình huống hết trần; chưa có state cấp lease của packet. |

Còn mở 1 P1 và 5 P2 trong 6 lớp, 0 P0 và 0 P3. Đóng 3/8 lớp từ lượt trước, tỷ lệ 37,5% cho chuyển tiếp r1 → r2. Chưa có hai chuyển tiếp liên tiếp dưới 50% theo Q4. Kết quả từng cổng state tại thời điểm đóng băng hoặc cấp lease cần đọc từ state thực tế.

## FINDING chi tiết

### F01 · P1 · `tuoi-khong-neo-sha`

**Sửa G3, hàng G3 và chốt kiểm danh tính của A3.** Câu “Ngày tra theo SHA mà lượt đã đối chiếu với máy chủ” nêu đúng bất biến, nhưng ca quy định chỉ đổi ref sau khi TienDo đã tự chép lại bảng ref. Bản thử so gương với máy chủ trong `dung_guong`, trả đường dẫn gương, rồi sau các lượt đọc API lại dựng `td.nhanh` từ ref. Phản chứng S2 đổi ref ở khoảng giữa đó. Khi máy chủ vẫn trỏ commit trẻ đã đối chiếu, bản thử vẫn dùng SHA cũ để tạo tag `luu-tru/ops/moi`, sau đó CAS mới từ chối xoá. Dấu [sha] của ca hiện hành cũng xanh nếu nhánh giữ được nhưng mục biên nhận mang SHA khác.

Quy định dữ liệu tên/SHA từ **chính lần so tập H1** phải đi thẳng đến TienDo và là nguồn duy nhất cho tuổi, mục biên nhận, tag và CAS. Ca đổi ref ở cả hai khoảng thời gian phải so đúng SHA máy chủ, nhánh còn nguyên và không sinh tag. Dùng đột biến đọc lại ref sau H1 và đột biến ghi SHA khác vào mục giữ để đóng cả lớp. Tag tạo nhầm còn tồn tại sau CAS và việc sửa hoặc xoá tag thuộc E4 theo D9.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

**Sửa G6, bảng nghiệm thu và A1–A2.** Cả 18 đột biến khớp dấu đã khai. Bảng vẫn thiếu đối chứng cho ba hậu điều kiện đã hứa. Hàng G4 lỗi cả lệnh kiểm rc 3, nhánh và tag, nhưng bỏ vế “không có biên nhận”. Hàng G5 chỉ buộc thứ tự ở H4 có trần, trong khi G5 yêu cầu cũ trước ở cả chạy khô và làm thật không trần. Hai hàng packet chỉ nhìn `se_lam` nên một chốt tuổi chỉ áp nhầm ở làm thật vẫn qua. Với các hàng G2 sát mốc, mô tả hiện chốt trạng thái trong biên nhận; cần kiểm thêm tác động remote của nhánh cũ và nhánh đúng mốc khi làm thật để tránh ca xanh khi biên nhận nói đã xoá còn ref vẫn tồn tại.

Thêm hàng kiểm biên nhận vắng và đột biến ghi biên nhận rồi vẫn rc 3. Với thứ tự, dùng tên ngược thứ tự ngày, kiểm dãy mục `nhanh` ở chạy khô và thứ tự thao tác hoặc dãy mục khi làm thật không trần, giữ H4 cho đường có trần. Thử riêng hai đợt packet làm thật trên fixture đáp ứng D3/D4, gồm tag cần có của đợt 2. Ghi trước các cặp ca/dấu mong đợi đối với B, và ghim `GIT_AUTHOR_DATE` khác ngày committer tại chính fixture đối chứng trường ngày. Ca SHA sai ở S3 dùng để đóng F01.

### F05 · P2 · `chay-kho-khong-co-bien-ghi-ro`

**Sửa A3 ở dòng 85–91 và A5 ở dòng 99–102.** A3 chỉ kiểm mỗi cặp trong gương có một mục; một mục `se_lam` thứ hai cùng tên nhưng SHA ngoài gương vẫn qua. Ngược lại, cùng SHA chưa có nghĩa các đầu vào D5 giống nhau. Trong S6, cả hai rc 0 và nhánh trẻ có đối chứng hợp lệ; riêng việc mở PR khiến nhánh cũ từ `se_lam` chuyển thành `giu/D5.3`, làm phép so A3 đỏ oan. A5 yêu cầu ghi kết quả bước nhưng không nói điều gì xảy ra nếu lỗi. S7 cho một lượt làm thật có cả `da_lam` và `giu/D6.tuoi` đúng ngày, vẫn rc 4 và bỏ dọn PR. A5 cũng thiếu điều kiện đọc đúng blob khi các lượt đo lại chạy sau một thay đổi khác và thiếu kiểm mục tag cho nhánh mới, mặc dù đây là một nửa mục tiêu.

Đòi biên nhận và gương khớp hai chiều cả tên/SHA lẫn số lần xuất hiện, suy nhóm từ chứng cứ cùng ảnh chụp với lượt, khai cách đếm theo tên khác SHA và tên chỉ có một bên. Chỉ kết luận hồi quy của nhánh cũ trên đầu vào D5 tương đương. Ghi riêng các khác biệt về nhánh mặc định, PR, lease, tag hoặc lỗi đo và thử lại nếu còn thiếu mẫu so sánh. A5 cần xác minh blob thực thi theo log và checkout, trạng thái thành công của bước dọn và lượt lịch, và lỗi/tag của nhóm phải giữ. Ghi riêng thất bại thực thi và thiếu mẫu. Dùng các đối chứng biên nhận thiếu/thừa, PR đổi, lượt khô, lượt làm thật thiếu mẫu, lượt rc 4 và mẫu tag sai để chốt đủ lớp.

### F07 · P2 · `kiem-pham-vi-adr-thieu-ve-am`

**Sửa G1 và vế ADR của A4.** A4 kiểm byte ngoài D6 và bắt được đổi nội dung D7. Tuy nhiên “gộp mọi chuỗi khoảng trắng” xoá ranh giới đoạn và thụt dòng trong D6. S8 biến câu mới thành khối mã Markdown và vẫn đạt A4. L6(b) yêu cầu gộp trong từng đoạn, giữ ranh giới giữa đoạn và mục. G1 cũng chỉ cho chèn và ngắt dòng quanh chỗ chèn, còn A4 hiện cho thay khoảng trắng cả D6(b).

So phần ngoài vùng chèn hẹp với byte của B, xác định đoạn văn chứa D6(a) theo Markdown, rồi chỉ gộp các lần xuống dòng mềm trong đoạn được phép. Giữ đối chứng đổi 7 thành 8, đổi D7 và ngắt dòng mềm. Bổ sung đối chứng đưa câu mới vào khối mã hoặc tách sai thành đoạn khác.

### F08 · P2 · `sai-diem-hoi-chu-kho`

**Sửa bảng thẩm quyền dòng 114–123, gắn với `nguon_cap_viec` và `chua_do_duoc`.** Dẫn revision Mission làm căn cứ đúng hướng. Nếu dữ kiện người soạn về Plan revision 2 đúng, packet chưa tham gia Mission đã duyệt hướng và phải xin duyệt băm E2. Nhưng câu “Hàng nào … đã chuyển tiếp … thì theo cách làm mới … và không hỏi” bỏ điều kiện QĐ5 khi chuyển tiếp cấp lease, gồm packet nằm trong Mission đã duyệt hướng, comment uỷ quyền còn hạn và quét toàn kho không có người giữ. Ở mốc đã đo, K6 vẫn cần `windows: <H> not_required` trong comment readback chủ kho khi máy cho `unknown`. Chốt reviewer ở đặc tả chỉ đáp ứng bước phân loại của M3.

Ghi từng cổng và dữ kiện phải đọc lại ở đúng thời điểm. Với băm, đọc đúng comment chấp nhận plan_hash của revision đang chạy và tư cách thành viên của packet, sổ `dong_bang_dac_ta` chỉ khi đủ QĐ2. Với lease, ghi cả điều kiện uỷ quyền QĐ5 và đường duyệt E2 khi cổng vẫn đòi chủ kho. Bổ sung E2 cho K6 nếu cổng vẫn đòi comment, ghi SHA H và verdict phân loại. Với merge, kiểm QĐ3–4 và mốc chuyển tiếp hoặc giữ M7. Với quyền miễn, phân biệt comment miễn cổng neo H/merge commit và miễn bước neo SHA hoặc Issue theo #1788. Không tính dữ kiện Mission hay uỷ quyền là đã kiểm trong lượt offline này.

### F09 · P2 · `duong-ra-khi-cham-tran`

**Sửa dòng 36 và dòng 110.** Dòng 36 yêu cầu phát hành revision mới mỗi khi ba blob B lệch. Dòng 110 tóm Q3 thành “tách hay thu hẹp” cho cả vòng, lời gọi và revision. Q3 chỉ cho thu hẹp trên trục revision đặc tả đã qua review, qua revision thứ tư bỏ ít nhất một G và không thêm G. Khi hết lời gọi Codex, hoặc gặp dừng cứng Q4, đường ra là tách. Nếu đã dùng hết trần revision mà B mới làm r2 mất hợp lệ, đọc dòng 36 theo nghĩa đen sẽ phát hành thêm một revision đầy đủ trái Q3.

Ghi “dừng cấp lease khi B lệch; việc soạn lại tuân trần và đường ra ADR-0069 Q2–Q4” rồi dẫn nguyên mục Q3. Kiểm bảng quyết định với hai ca: chỉ hết lời gọi Codex và hết trần revision nhưng cần soạn lại do B lệch. Ca đầu chỉ có đường tách. Ca sau chỉ dùng revision thứ tư khi thật sự thu hẹp theo Q3, hoặc tách. Cả hai cần ghi quyết định theo Q3.

## Đối chiếu G1–G6, A1–A5 và các luật

| Mục | Phạm vi đã quét | Kết quả |
|---|---|---|
| G1 | ADR-0070 D6(a), vị trí nối D6(b), D3–D5, D7–D13, A4 | Bản thử chèn đúng câu và giữ byte ngoài D6. Tiêu chí gộp toàn tệp quá rộng, F07. |
| G2 | Tuổi theo `luc_utc`, ngày committer và dấu biên, ba chế độ quét, D3/D4 | Đối chứng thời gian và biên đạt. Hai đường packet có chốt chạy khô; còn thiếu làm thật và kiểm ref cũ ở A1, F04. |
| G3 | H1, hai lần đọc gương của TienDo, bảng ngày theo SHA, biên nhận/tag/CAS, A3 | Cửa sổ sau H1 vẫn lọt, F01. |
| G4 | Ngày 0/rỗng/chữ/thiếu, đi tiếp, lỗi cả lệnh, biên nhận | Hành vi bản thử khớp phản chứng F03. A1 chưa buộc vắng biên nhận, F04. |
| G5 | Tuổi trước tag và trần, thứ tự khi có/không trần, nhánh cũ sát mốc | H4 và 18 đột biến khai báo đạt, còn thiếu răng cho thứ tự khi không trần, F04. |
| G6 | Helper ghi ngày, ghi đè môi trường, giờ ghim, bảo toàn H4 và ca cũ | Hai lượt toàn bộ đạt, F06 đóng. Phạm vi ma trận còn các điểm F04. |
| A1 | Đếm ca, tổng chính và tự kiểm, dấu assertion, ma trận mục tiêu | 18/18 dấu khớp. Đột biến bổ sung còn sống, F04. |
| A2 | Mã nền kèm lease_publish, kết quả y01–y05 và H4, rc và dấu | Nền đúng màu trong cả sáu lượt. Nên ghi rõ dấu chờ của từng ca trong đặc tả để xác định lỗi dựng ca, F04. |
| A3 | Hai biên nhận, rc riêng, tên/SHA, cửa sổ ghi gương, mẫu nhánh trẻ đủ điều kiện, đầu vào D5 | Ảnh chụp thật đã lưu khớp số. Có xanh giả vì mục thừa và đỏ oan khi PR đổi, F05. |
| A4 | Kích thước và đường dẫn, ADR, AST ca cũ và ID đột biến, hai môi trường, doctrine, Ruff, selftest/CI | Các vế local chạy được khớp trừ đối chứng Markdown F07. Cổng exact T chưa đo. |
| A5 | Workflow Ubuntu, chế độ lịch/khô, artifact, mã thoát và blob | Hợp đồng còn có thể đạt khi lệnh lỗi, F05. Lượt lịch sau land chưa đo. |

L1. Phân biệt 530 nhánh ngoài mặc định, 484 và 356 mục nhánh `se_lam`, 102 đột biến chính và hai tự kiểm.

L2. G1 chiếu vào ADR-0070, G2–G5 vào `ops/don_rac.py`, G6 vào `ops/don_rac_test.py`. Phép đo vận hành A5 có thể lấy từ bước và artifact hiện có.

L3 và L6. Các đối chứng cho từng hậu điều kiện còn thiếu ở F01, F04, F05, F07. Với vế chuỗi của A4, L6(a) có đối chứng B đỏ/T xanh và L6(b) hở ranh giới đoạn. L6(c)–(e) không phát sinh ở phép so toàn đoạn neo vị trí, không đếm số chỗ, không dựa regex cho số viết bằng chữ và không tuyên bố thiếu cổng cưỡng chế.

L4. Mục dòng 128 tách tám lớp của chính wp1929 khỏi ba ghi chú lịch sử wp1509. Hai số lần và claim CI đỏ thiếu biên nhận gốc trong gói. Chưa thấy bằng chứng wp1929 là packet tách theo Q3 nên không cộng số đó vào bộ đếm. Có thể ghi rõ `khong_ap_dung` cho kế thừa Q3 và dẫn riêng hồ sơ wp1509 nếu giữ ghi chú.

L5. Giữ ba OID blob làm bất biến của B. Các số môi trường và hai lượt kho thật là ảnh chụp theo thời điểm. Quét người giữ, PR mở và hiệu lực uỷ quyền cần đo lại theo bước công bố, F08.

L7. Không thấy ngân sách mềm. Các điều kiện thẩm quyền và đường ra chạm trần còn hở ở F08, F09. Dòng khai `tran_dung_som: ADR-0069` khớp mẫu Q1.

## BẢNG SĂN

Lệnh Python dưới đây đặt `GIT_ALLOW_PROTOCOL=file` và thư mục tạm trong `review-r2/tmp` khi dùng Git. Nguồn output gồm [đo A3/A4](review-r2/logs/do.log), [ca độc lập](review-r2/logs/san-refined.log), [A3/A5](review-r2/logs/san-a3-a5.log) và [đột biến bổ sung](review-r2/logs/san-dot-bien-bo-sung.log). S1 dựng lại ba phản chứng cũ. S2–S10 là các hướng mới của lượt này.

| Hướng | Giả thuyết | Lệnh từ gốc sandbox | Output thật cắt gọn | Kết luận |
|---|---|---|---|---|
| S1 · Tái dựng F01–F03 | Sau lúc chụp SHA, đồng hồ tiến hoặc một phép đo ngày hỏng sẽ làm nhánh trẻ mất an toàn. | `python3 -B review-r2/san.py snapshots clock unknown` | `thu sau_TienDo rc 0 khong_do_duoc … receipt_SHA moi … tag_moi khong`; `delay 12/660 … moi+6 ('giu', 'D6.tuoi')`; `bad_command thu rc 3 receipt False … tags []` | **KHÔNG PHẢI LỖI** ở ba phản chứng cũ đã tái dựng. |
| S2 · Khoảng giữa H1 và TienDo | Khoảng giữa so ref với máy chủ và chép lại ref vẫn cho SHA chưa đối chiếu đi vào tag. | `python3 -B review-r2/san.py snapshots` | `thu sau_H1_truoc_TienDo rc 4 loi … receipt_SHA cu remote_moi_con True tag_moi cu` | **LỖI**, F01. |
| S3 · SHA sai trong biên nhận giữ | Ca y04 có thể xanh khi trạng thái đúng nhưng SHA mục giữ bị tráo. | `python3 -B review-r2/san.py untested` | `extra_mutant ghi_sai_SHA_khi_giu SONG_SOT` | **LỖI**, F01. |
| S4 · Hậu điều kiện sau lỗi lệnh | Trả rc 3 và giữ remote vẫn có thể sinh biên nhận trái G4. | `python3 -B review-r2/san.py untested` | `extra_mutant receipt_bat_chap_Dung3 SONG_SOT` | **LỖI**, F04. |
| S5 · Phạm vi sắp xếp và chạy thật theo packet | Chỉ sắp khi có trần, hoặc áp nhầm tuổi ở hai đợt packet làm thật, đều lọt qua các ca đích. | `python3 -B review-r2/san.py untested` | `sap_xep_chi_khi_co_tran SONG_SOT` ở y01 và H4; `ap_tuoi_packet_chi_lam_that SONG_SOT` ở y02 | **LỖI**, F04. |
| S6 · Hai chiều và đầu vào D5 của A3 | Thêm mục cùng tên khác SHA lọt, còn một PR mới có thể gây báo hồi quy nhánh cũ. | `python3 -B review-r2/do.py`, `python3 -B review-r2/san.py evidence` | `bien_nhan_ngoai_ref {'B': 0, 'T': 1} do 0`; `A3 PR drift 0 0 same_SHA True ('se_lam', None) ('giu', 'D5.3') witness_moi ('se_lam', None) ('giu', 'D6.tuoi')` | **LỖI**, F05. |
| S7 · A5 có lỗi thành phần | Một lượt làm thật có một xoá thành công và một nhánh trẻ giữ đúng vẫn có thể bỏ dọn PR vì một ca xoá khác thất bại. | `python3 -B review-r2/san.py evidence` | `rc 4 … ('ops/cu_loi', 'loi', None) … ve_giu True ve_that True PR_step skipped by set -e` | **LỖI** ở điều kiện A5, F05. |
| S8 · Cấu trúc Markdown | Gộp trắng toàn ADR cho phép biến đoạn định luật mới thành khối mã. | `python3 -B review-r2/do.py` | `ngat_dong True; 8_ngay False; D7 False; khoi_ma_Markdown True` | **LỖI**, F07. |
| S9 · Hiệu lực của chốt reviewer | Máy K6 đã tự chấp nhận phân loại `not_required` của reviewer khi hàm phân loại ra `unknown`. | `rg -n -A5 'def k6\(' review-r2/nen/.claude/dev/packet_loop.py` | `if loai == "unknown" and f"windows: {h} not_required" not in dong:`; thông báo yêu cầu chủ kho chốt | **LỖI** vì r2 thiếu đường E2 của K6 tại mốc nền, F08. |
| S10 · Đường ra khi B đổi và hết trần | Dòng 36 cho phép ra revision đầy đủ tiếp theo khi đã hết trần, hoặc dòng 110 cho thu hẹp khi hết lời gọi Codex. | `rg -n 'Lệch thì|Chạm trần vòng' cay-kho/ops/specs/wp1929-r2.md`; `rg -n '\*\*thu hẹp\*\*|\*\*tách\*\*' cay-kho/docs/adr/0069-*.md` | Spec `36: … phát hành revision mới`, `110: … tách hay thu hẹp`; ADR `52: … chỉ cho trục thứ tư`, `54: … mọi trục và mọi dừng cứng` | **LỖI**, F09. |
| S11 · Thành viên Mission | Plan revision 2, comment 7130496088, có chỉ DON-RAC-A, B, C. | `git -C cay-kho ls-files 'ops/specs/*1506*'` | Lệnh không in đường dẫn khớp. Hồ sơ cung cấp không có readback comment được nêu. | **KHÔNG ĐO ĐƯỢC** offline. |

## BẢNG ĐO

Đo offline ngày 26-12-2026 với Git 2.43.0 và Python 3.13.18. Hai lượt lịch sử đọc được từ `.ref`, `.rc` và `.json` mang cùng `luc_utc=2026-12-26T07:29:56Z`. “T” trong tên các tệp chứng cứ là bản thử của người soạn.

| Phép đo / lệnh | Kết quả |
|---|---|
| `git -C cay-kho rev-parse HEAD`, `sha256sum cay-kho/ops/specs/wp1929-r2.md` | Khớp hai giá trị đầu verdict. Cả hai bản sao rời ở đúng mốc `93ada135`. |
| `python3 -B review-r2/do.py` đọc blob bằng `git rev-parse HEAD:<đường dẫn>` ở nền | ADR `de3fb16e64fdd288ef9faa79e26f7ae082d5627c`, mã `d33606731bb91fcec93b75ae3a55c96edc055c96`, test `967d90888dfeb2b25578809bf69a34a589447255`. |
| Cùng lệnh, hai lượt thật đã lưu | B/thu rc 0/0, 530/530 nhánh ngoài `master`. B `se_lam` 484, trong đó 128 nhánh trẻ; bản thử `se_lam` 356. Có 137 trẻ, 393 cũ, 0 không đo, 0 tên lệch SHA, 0 tên riêng một bên, không thiếu/thừa mục nhánh hay vi phạm phân loại. |
| `git -C review-r2/thu diff --numstat` và `diff --check` | ADR +4/−1, mã +21/−7, test +136/−17, tổng 3 tệp, +161/−25, `diff --check` rc 0. Vừa trần 6 tệp/+450 và cả trần dự phòng 3 tệp/+300 theo ADR-0053. |
| AST từ `python3 -B review-r2/do.py` | 68 → 73 ca, 84 → 102 đột biến chính, 2 tự kiểm giữ nguyên. Thêm 5 ca và 18 đột biến. Trong phần cũ chỉ thân H4 và neo `toi_da_theo_ten` có đổi, đúng ngoại lệ A4. |
| Từ `review-r2/thu`, `python3 -B ops/don_rac_test.py --mot-ca <ID>` với mã bản thử và `DON_RAC_MA=<sandbox>/review-r2/nen/ops/don_rac.py` | Kết quả chi tiết ngay dưới bảng. `lease_publish.py` có cạnh mã nền. |
| `python3 -B review-r2/dot_bien.py` | 18/18 `tuoi_*` bị giết ở ca đích, đúng dấu bảng. Có từng dòng `DO:<ca>:<thông điệp>` trong [log đột biến](review-r2/logs/dot-bien.log). |
| `python3 -B ops/don_rac_test.py` cả hai môi trường tại bản thử | [Không đặt biến](review-r2/logs/full-clean.log) và [đặt ngày hiện tại](review-r2/logs/full-env.log) đều rc 0, `CA: 73/73 dat`, `DOT BIEN: 102/102 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`. |
| `packet_loop.py adr-song --root .`, `doctrine-scan --root .`, `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` | Tại bản thử: ADR 70/70, doctrine 20 tệp/0 vi phạm, Ruff 0.17.8 khớp bản ghim CI và sạch. Cả ba rc 0. |
| Vế ADR của A4, `python3 -B review-r2/do.py` | Nền đỏ, bản thử và ngắt dòng mềm xanh, đổi 8 ngày và sửa D7 đỏ. Đột biến khối mã xanh sai, F07. |
| `scripts/tl.py --selftest` | [Nền](review-r2/logs/selftest-nen.log) và [bản thử](review-r2/logs/selftest-thu.log) cùng rc 1, 1778/1794, cùng 16 ID đỏ, tập sai khác rỗng. Điều kiện A4 vẫn cần lượt Executor trên T. |
| Mission và lease/PR | Plan revision 2 Mission #1506, plan_hash `4e408ab9…`, comment 7130496088, chỉ DON-RAC-A, B, C là dữ kiện người soạn đọc từ GitHub, **không đo được offline**. Không có chứng cứ offline cho quét 0 người giữ và 0 PR mở lúc 07:07Z, hoặc uỷ quyền còn hạn lúc cấp lease. |
| CI, full audit, connector và sau land | B cấp lease, T, CI PR/master, `full_mutant_audit`, connector, assurance K4 và A5 trên lượt lịch thật đều chưa đo. Local 102/102 chỉ kiểm bộ đột biến chính của bản thử. |

| ID truyền vào `--mot-ca` | Bản thử | Mã nền |
|---|---|---|
| `y01_bien_7_ngay_ba_che_do` | rc 0 | rc 3, `[kho] ops/moi-1s: ('se_lam', None)` |
| `y02_hai_dot_cua_packet_khong_xet_tuoi` | rc 0 | rc 0 |
| `y03_mot_ngay_hong_thi_giu_rieng_nhanh_ay` | rc 0 | rc 3, `[hong ''] ops/a-hong: ('se_lam', None)` |
| `y04_ngay_neo_theo_sha` | rc 0 | rc 3, `[sha] ops/moi: ('da_lam', None)` |
| `y05_ca_lenh_doc_ngay_hong_thi_dung` | rc 0 | rc 3, `[ca lenh] rc=0` |
| `h4_toi_da_cu_nhat_truoc` | rc 0 | rc 0 |

## CHỐT WINDOWS

1. **M3 bước 1.** Làn lưu trữ không khớp vì write set có hai tệp mã Python sản xuất/kiểm thử ngoài các đường dẫn lưu trữ.
2. **M3 bước 2.** Không đường dẫn bắt buộc trong ba đường dẫn đã khai. Đặc tả khai `unknown`. Phép đo `git diff -U0` của bản thử cho 0 dòng mã thêm/sửa chứa các chuỗi M3. Chạy `_phan_loai_windows` trên tree bản thử cho `unknown`, đối chứng khai `windows: required` cho `required`. Cần đo lại trên B..T thật.
3. **M3 bước 3.** Không miễn theo đường tài liệu vì hai tệp `ops/*.py`.
4. **M3 bước 4.** Reviewer chốt **`not_required`** cho phạm vi đã khai và bản thử đã đo. Thay đổi chạy trong đường `nhanh` của workflow Ubuntu, dùng giây UTC và lệnh Git đã có ở H4. Task Windows theo lịch gọi `may`, CLI vẫn cho gọi tay `nhanh`. Reviewer mã đo lại theo đúng thứ tự trên B..T. Tại mốc nền K6 vẫn yêu cầu chốt neo H của chủ kho nếu phân loại tự động ở `unknown`, F08.

M9 bắt buộc `full_mutant_audit` do hai tệp Python trong `ops/`. Hàm `_cham_m9` trả `True` trên tree thử.

Bản ghi Q5 [dac_ta-2.json](ops/specs/wp1929/review/verdict_lop/dac_ta-2.json) đã qua `packet_loop.py kiem-verdict … --truoc …/dac_ta-1.json` (rc 0).

KET_LUAN: changes_requested
