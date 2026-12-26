verdict: changes_requested
reviewed_sha: b4509cfe3c9e8fbbd3533ea008e90a5a4011b056
spec_sha256: 3b3f33fa3190f8bcf91977a22ced09673a5311e60f8fa3e6cec7d83e8b17a31c

# Review đặc tả wp1929 r1, lượt 1

Đối tượng là `cay-kho/ops/specs/wp1929-r1.md` ở HEAD nêu trên. Bản thử được áp vào clone rời tại `93ada135f6b702c21e6f30efd1395b044def4b2a`. Các kết quả của bản thử là phản chứng hoặc đối chứng cho đặc tả. B tại thời điểm cấp lease và T vẫn chưa có. Phép thử dùng Git cục bộ và API giả trong bộ ca. Số liệu kho thật được đối chiếu từ bộ chứng cứ có sẵn.

## BẢNG LỚP

| class_slug | Finding IDs | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|
| `tuoi-khong-neo-sha` | F01 | P1 | Buộc số đo tuổi đi cùng SHA đã xác minh, dùng cùng cặp tên/SHA để ghi và xoá | S1, S7. Tái hiện giao nhau của hai lần đọc trên remote bare cục bộ. |
| `moc-tuoi-khong-dong-nhat` | F02 | P2 | Một mốc UTC có trong chứng cứ và một quy tắc biên cho D6a, mã, A3, A5 | S2. Đồng hồ điều khiển được, chưa có mẫu workflow thật. |
| `ngay-khong-do-duoc-khong-co-doi-chung` | F03 | P2 | Định nghĩa kết quả cho ngày lỗi từng nhánh và lỗi cả lệnh, đo riêng khỏi nhóm cũ | S3–S4. Git 2.43.0, remote và lệnh lỗi cục bộ. |
| `nghiem-thu-khong-phu-tung-chot` | F04 | P2 | Ma trận theo chốt và chế độ, đột biến gắn với đúng assertion | S5, S6, S9. Thử đường chạy cục bộ trên các ca chỉ định. |
| `chay-kho-khong-co-bien-ghi-ro` | F05 | P2 | Chứng minh phạm vi quan sát và có đối chứng khả dụng trước khi kết luận | S8 và đối chiếu artifact/JSON. Chưa có artifact sau land. |
| `fixture-phu-thuoc-moi-truong-may` | F06 | P2 | Kiểm soát giờ tham chiếu và ngày của từng fixture, kể cả ca cũ | S10. Có đối chứng môi trường sạch và môi trường đặt ngày committer. |
| `kiem-pham-vi-adr-thieu-ve-am` | F07 | P2 | Cho phép thêm quy tắc tại D6a, kiểm byte phần còn lại và thử thay đổi nội dung | S11. Phản chứng trên văn bản cục bộ. |
| `sai-diem-hoi-chu-kho` | F08 | P2 | Phân loại và dẫn đúng điều kiện thẩm quyền đang có hiệu lực cho từng bước | ADR-0067 QĐ2–5, chuyển tiếp và kiểm mã nền. Chưa đọc được comment Issue hay uỷ quyền thực tế. |

Chốt theo ADR-0060 M1 và ADR-0068 Q1. Lượt 1 có 1 P1, 7 P2, 0 P0, 0 P3. Đây là packet kế nhiệm theo thứ tự công việc. Hồ sơ cung cấp không ghi đây là packet tách theo ADR-0069 Q3, nên các lớp tiền nhiệm dùng để soi và số đếm lượt của wp1929 bắt đầu ở đây.

## FINDING chi tiết

### F01 · P1 · `tuoi-khong-neo-sha`

**Sửa G2–G4, hàng G2/G3 trong nghiệm thu và A3 (dòng 46–48, 64–67, 71).** `TienDo` giữ bảng tên → SHA sau khi `dung_guong` đối chiếu với remote. Bản thử truy vấn ngày lần nữa theo tên. Gương có thể đổi giữa hai lần đọc. Trong S1, gương đọc ngày của SHA cũ cho nhánh mới một giờ, còn biên nhận và lệnh CAS dùng SHA mới đã chụp. CAS thành công vì remote vẫn trỏ SHA mới. Kết quả là tag và xoá chính nhánh cần giữ. CAS chỉ xử lý biến động SHA phía remote như S7.

Quy định tuổi phải đọc từ đúng đối tượng commit của cặp tên/SHA đã xác minh, kể cả phép đọc độc lập ở A3. Có thể đo theo OID hoặc đọc ngày kèm OID rồi chỉ dùng dòng có OID khớp. Thiếu hoặc lệch chứng cứ tuổi phải giữ nhánh và không tạo tag. Thêm ca và đột biến làm gương đổi giữa hai lần đọc, với remote đứng yên. Xác nhận cả SHA trong biên nhận lẫn nhánh và tag thực tế trên remote.

### F02 · P2 · `moc-tuoi-khong-dong-nhat`

**Sửa G1–G2 và A3/A5 (dòng 45–46, 71–75, 82).** `luc_utc` được ghi trước khi vào `TienDo`. G2 lấy mốc sau khi dựng gương. S2 cho thấy lệch 12 giây đủ để nhánh còn thiếu 6 giây mới tròn 7 ngày ở `luc_utc` bị xoá đúng theo mốc G2 rồi bị A5 đánh đỏ oan. Lệch 11 phút vượt cả vùng đệm A3. G1 cũng chỉ nói “trong 7 ngày trước lượt chạy”, trong khi G2 giữ cả ngày tương lai.

Dùng một mốc UTC đã chốt sau khi xác minh gương, ghi vào biên nhận và dùng trực tiếp ở A3/A5. Quy định rõ độ phân giải và phép so. Theo chữ “dưới 7 ngày” của G2, giữ khi `committer_ts > moc_ts - 604800`, gồm ngày ở tương lai, và cho xét D5 khi vừa đúng 7 ngày. Đồng bộ lời ADR và bổ sung ca đồng hồ cố định cho ba điểm sát biên, có đột biến đổi dấu so và dùng mốc lúc khởi tạo biên nhận.

### F03 · P2 · `ngay-khong-do-duoc-khong-co-doi-chung`

**Sửa G3, hàng G3 và A3 (dòng 47, 66, 71–75).** A3 chia hai nhóm ngày hợp lệ. Nếu dùng giá trị `0` như một epoch hợp lệ thì nhánh hỏng rơi vào nhóm cũ, nơi A3 đòi T giữ trạng thái như B. S3 cho đúng phản ví dụ `B=se_lam`, `T=khong_do_duoc/D6.tuoi`. Giá trị trống hoặc không phải số còn có thể làm phép so dừng khi đọc. Đặc tả cũng để hở lỗi của cả lệnh lấy ngày. S4 cho thấy bản thử trả rc 3 và không có biên nhận, kéo theo workflow bỏ qua bước dọn PR vì `set -e`. G3 đã yêu cầu tiếp tục khi lỗi chỉ thuộc một dòng.

Tách ba nhóm ở phép so A3. Chỉ so ngang B cho nhánh thực sự cũ đã đo được. Nhánh không đo được phải có kết quả G3 và vắng tag. Định rõ lỗi cả lệnh sẽ giữ nhánh theo từng mục hay dừng an toàn có chẩn đoán, rc và chứng cứ phù hợp. Chốt cách nhận diện `0` theo G3 vì Git báo cùng giá trị cho fixture epoch và dòng hỏng. Thử cả giá trị trống, chữ, `0`, lỗi lệnh và một nhánh cũ hợp lệ sau mục lỗi để chứng minh lượt thực sự đi tiếp khi lỗi chỉ thuộc một nhánh.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

**Sửa bảng ca G2–G4, A1 và A2 (dòng 62–70).** Hàng `--packet` có thể xanh khi chỉ kiểm đợt 1. Hàng làm thật có thể xanh khi chỉ kiểm với trần. Hàng G3 có thể xanh khi fixture chỉ có một nhánh hỏng. S9 đo bốn sai lệch còn sống trên ba ca mới, H4 và ca mã thoát. Trong đó bật chốt tuổi ở riêng đợt 2 chặn nhánh packet và tắt chốt ở chế độ áp dụng không trần xoá nhánh mới. Cũng trong S9, đột biến chỉ đổi rc toàn lệnh được bộ phân hạng nhận là `GIET` tại y01 vì `rc=4 mong 0`, dù nó chưa chứng minh assertion về tuổi đã đổi màu.

Lập ma trận theo chế độ chạy khô, làm thật có trần, làm thật không trần, đợt 1/đợt 2 của packet, mốc chính xác và lỗi một dòng. Dùng ca và đột biến đúng từng chốt. A1 phải kiểm assertion đích ngoài tên ca và lớp ngoại lệ. A2 phải ghi sai khác mong đợi trên đúng B, tách lỗi dựng fixture/lỗi chạy khỏi sai khác hành vi, và yêu cầu hai chế độ packet xanh trên B. Giữ điều kiện H4 cho nhánh cũ, kiểm kết quả remote đối với cả nhánh và tag.

### F05 · P2 · `chay-kho-khong-co-bien-ghi-ro`

**Sửa A3 và A5 (dòng 71–75, 82).** A5 có thể xanh dù workflow chạy khô, vì workflow mặc định chạy khô và điều kiện “không có nhánh `da_lam` dưới 7 ngày” khi ấy rỗng. Khi kho chỉ có nhánh cũ, A5 lại đòi phải có `D6.tuoi` dù lượt chạy đúng. Mã này cũng có thể đến từ một dòng ngày hỏng, nên sự có mặt của mã chưa chứng minh đã giữ nhánh mới. S8 tái hiện hai trường hợp chạy khô và chỉ có nhánh cũ. Artifact hiện hành không tự ghi mã thoát từng lệnh hay ngày committer. A3 chỉ lấy giao hai biên nhận, nên chỉ cần một nhân chứng mới đủ điều kiện là phép so có thể xanh dù các nhánh mới khác bị bỏ khỏi biên nhận T. Hai JSON gửi kèm không có rc làm căn cứ cho vế rc 0.

A3 cần danh sách độc lập các cặp tên/SHA từ hai gương, loại trừ nhánh mặc định có ghi rõ, kiểm đủ đúng một mục biên nhận cho từng cặp, ghi lý do và số nhánh đổi SHA, lưu rc riêng. A5 cần ghi ID lượt, checkout SHA và blob liên quan, chế độ, trạng thái bước và bằng chứng ngày theo đúng SHA. Đo kết quả giữ với mẫu dương từ lượt chạy thật đã được bật theo cấu hình được phép. Lượt chạy khô hoặc lượt thiếu nhánh trẻ đủ điều kiện được ghi “chưa đo” cho vế làm thật, với mốc đo lại rõ. Nếu muốn nghiệm thu riêng chế độ khô, nói rõ vế nào được chứng minh. Thử lượt chỉ có nhánh cũ, lượt chạy khô có nhánh mới và biên nhận bỏ sót một nhánh đang có trong gương.

### F06 · P2 · `fixture-phu-thuoc-moi-truong-may`

**Sửa G5, A1 và vế ca cũ của A4 (dòng 49, 69, 79).** Trong S10, bản thử xanh với môi trường sạch. Đặt `GIT_COMMITTER_DATE` từ môi trường cha thành thời điểm chạy làm ca cũ `n07b` đỏ vì nhánh fixture bị giữ bởi `D6.tuoi`. Fixture H4 cũng phụ thuộc cách này để đưa vào ba ngày khác nhau, nên chỉ đảo thứ tự ghi đè env sẽ phá H4. Ngày lịch cố định còn phụ thuộc đồng hồ máy chạy có nằm sau mốc đó ít nhất 7 ngày.

Chốt giờ tham chiếu của fixture, truyền ngày mặc định cũ và override tường minh vào helper dựng commit. Cô lập giá trị môi trường thừa kế cho ca thường. Cho phép đổi khâu dựng ngày của H4 nếu cần theo A4, giữ nguyên ID, ca đích và các điều kiện chốt. Chạy đối chứng môi trường sạch/đặt `GIT_COMMITTER_DATE`, và kiểm H4 tạo đúng ba timestamp rồi xoá nhánh cũ nhất.

### F07 · P2 · `kiem-pham-vi-adr-thieu-ve-am`

**Sửa G1 và vế ADR của A4 (dòng 45, 78).** G1 yêu cầu D5 và mọi mục khác giữ nguyên chữ, nhưng A4 chỉ buộc D5 cùng byte và kiểm có đủ ý trong D6. S11 thay câu giới hạn đóng PR trong D7, làm đổi luật ngoài phạm vi. Hai phần A4 đo D5 và D6 vẫn y nguyên, và tên tệp sửa vẫn hợp lệ. Cặp cổng `adr-song`/`doctrine-scan` của A4 đo chỉ mục và luật bị khoá, không thay phép đối chiếu nội dung ADR này.

Giới hạn phép khác biệt vào phần chèn đúng địa chỉ trong D6(a), kiểm byte phần còn lại gồm D6(b), D7 và các mục khác. Với phần chèn, khai phép kiểm theo trọn lời khẳng định trong từng đoạn, hoặc ghi explicit kiểm ngữ nghĩa thủ công với checklist và các điều kiện đỏ. Thử ngắt dòng giữ nghĩa, đổi hậu tố làm sai quy tắc, và sửa một mục ngoài D6(a). Đây là các đối chứng tương ứng L3/L6.

### F08 · P2 · `sai-diem-hoi-chu-kho`

**Sửa `nguon_cap_viec`, `luat_dung` và `chua_do_duoc` (dòng 33, 90–95, 109).** Dòng E2 đòi chủ kho duyệt băm vì sửa ADR đã duyệt, trong khi dòng kế tiếp khai không đảo chỉ đạo, không E4/E5. ADR-0067 QĐ2 và L7 cho phép người soạn đóng băng sau review độc lập approve nếu đúng revision Mission đã được duyệt hướng. Đặc tả thiếu đường dẫn đến quyết định Mission/biên nhận để xác minh điều kiện ấy. Gom cả cấp lease, miễn nghĩa vụ và merge vào một lý do E2 làm mất điều kiện riêng của từng cổng. Dòng “vế nào không đạt thì trình lời miễn” cũng thiếu điều kiện áp dụng quyền miễn. ADR-0069 Q3 đã đổi đường xử lý khi chạm các trần vòng/lời gọi/revision của Q2.

Dẫn nguồn kế hoạch hoặc biên nhận Mission và phân biệt từng thẩm quyền. Với đóng băng, nêu điều kiện QĐ2 và sổ `dong_bang_dac_ta`, hoặc dẫn E3/E4/E5 khi có căn cứ. Với lease, audit, merge và miễn cổng, đọc hiệu lực từng hàng chuyển tiếp trên first-parent và dẫn đúng cổng, quyền còn thiếu, cùng dữ kiện phải mang theo khi hỏi E2. Mã nền còn có đường `human_audited`. Phép đo offline chưa xác nhận đủ điều kiện uỷ quyền cho packet này. Dùng Q3 của ADR-0069 cho các trục của Q2 và giữ thẩm quyền miễn M9 riêng. Thử lại các trường hợp Mission đã duyệt và chưa có bằng chứng duyệt, cổng đã và chưa chuyển tiếp, trần đã chạm và nghĩa vụ có quyền miễn trên đúng SHA.

## Đối chiếu G1–G5, A1–A5 và luật soạn

| Mục | Chiếu vào write_set | Tiêu chí đỏ và đột biến |
|---|---|---|
| G1 | `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` | A4 đòi năm ý và giữ byte D5. Thiếu phép thử đổi nghĩa, giữ phần còn lại của ADR và câu cùng mốc với G2. F02, F07. |
| G2 | `ops/don_rac.py` | A1–A3 có ca 6 ngày 23 giờ, đã gộp, tương lai, 7 ngày 1 giờ và đợt 1. Thiếu SHA, mốc dùng chung, biên đúng 7 ngày, áp dụng không trần và đợt 2. F01, F02, F04. |
| G3 | `ops/don_rac.py` | A1–A2 bắt lỗi coi `0` là cũ. Tiêu chí chưa đo đi tiếp, lượng dữ liệu lỗi và hỏng cả lệnh. A3 cần nhóm thứ ba. F03, F04. |
| G4 | `ops/don_rac.py` | A1 có đột biến vẫn tạo tag và xét sau trần. S6 xác nhận thứ tự trên bản thử. Chốt chỉ an toàn khi ngày thuộc đúng SHA, và A5 cần chứng cứ thật. F01, F05. |
| G5 | `ops/don_rac_test.py` | A1, A2, A4 kiểm tổng, đối chứng và bảo toàn ca cũ. Thiếu kiểm môi trường, mốc và assertion đích. F04, F06. |

Cả năm mục tiêu chiếu được vào đường dẫn cụ thể theo L2. L1 cần đọc “530 nhánh” là 530 mục `nhanh` ngoài nhánh mặc định và tách số đột biến chính khỏi hai tự kiểm. L3/L6 còn các lỗ hổng màu ở F02–F07. L4 và ADR-0069 Q3 phân biệt lớp để tham khảo với lớp mang số đếm khi tách packet. Các số lịch sử cần dẫn biên nhận gốc để xác minh. L5 áp dụng lại lúc công bố băm, cấp lease và merge. Ba blob là bất biến của r1, số quét người giữ và PR mở là ảnh chụp theo thời điểm. L7 vướng F08. Không thấy ngân sách mềm hay trần độc lập do r1 đặt thêm. Dòng khai ADR-0069 đúng mẫu. ADR-0070 D5 và hai đợt D3/D4 đi đúng phạm vi ở bản thử. Phép đo còn thiếu phần kiểm chứng của đặc tả như F04, F07.

## BẢNG SĂN

Các lệnh trong bảng chạy từ gốc sandbox. `san.py` đặt Git ở chế độ chỉ dùng giao thức `file`, dùng bare repo tạm và API giả của bộ ca. Output dưới đây trích từ [san.log](review-wp1929/logs/san.log), [phu.log](review-wp1929/logs/phu.log) và [pham-vi.log](review-wp1929/logs/pham-vi.log).

| Hướng | Giả thuyết | Lệnh | Output thật cắt gọn | Kết luận |
|---|---|---|---|---|
| S1 · SHA của ngày | Gương đổi ref sau khi đọc SHA. Ngày cũ có thể làm xoá nhầm nhánh remote mới. | `python3 -B review-wp1929/san.py snapshot` | `age_snapshot 0 … ('tag','luu-tru/ops/moi','da_lam',None) … remote_moi_con False bien_nhan_sha_la_sha_moi True` | **LỖI** ở phản chứng của G2–G4, F01. |
| S2 · Mốc thời gian | Khoảng dựng gương làm mã và A3/A5 phân loại khác nhau. | `python3 -B review-wp1929/san.py clock` | `delay_s 12 age_at_receipt_minus_7d_s -6 … ap_dung … da_lam`; `delay_s 660 … -615 … chay_kho … se_lam`; đúng 7 ngày thì `da_lam`. | **LỖI** ở hợp đồng nghiệm thu, F02. Đúng 7 ngày phù hợp chữ “dưới”. |
| S3 · Lỗi dữ liệu từng nhánh | Lỗi một ngày có thể bị xem là rất cũ hoặc làm ngừng nhánh cũ hợp lệ. | `python3 -B review-wp1929/san.py unknown` | Git in `ops/hong 0` và `ops/epoch 0`. B ghi `se_lam`, bản thử giữ cả hai `khong_do_duoc/D6.tuoi` và vẫn xoá `ops/cu`, rc 0. | **LỖI** A3 nếu xếp giá trị này vào nhóm cũ, F03. Bản thử xử lý từng dòng đúng G3. |
| S4 · Hỏng lệnh đọc ngày | Một lỗi cả truy vấn có thể làm vỡ lượt khô và luồng workflow. | `python3 -B review-wp1929/san.py command_failure` | `nen 0 receipt True`; `thu 3 receipt False remote_cu_con True … date read unavailable (fixture)`. | **LỖI** đặc tả thiếu hành vi ở mức cả lệnh, F03. Giữ remote là hành vi an toàn. |
| S5 · Ranh giới đợt 2 | Chốt tuổi có thể tràn sang D4. | `python3 -B review-wp1929/san.py modes coverage` | B và bản thử `new_dot2 … rc 0 … ops/wp7-lease se_lam`. Đột biến sống ở năm ca nhắm đích và cho `ops/wp7-lease giu D6.tuoi`. | **LỖI** ma trận đặc tả, F04. Bản thử giữ đúng ngoại lệ đợt 2. |
| S6 · Trần và tag | Sau một lần xoá đủ trần, nhánh mới có thể bị gán H4 hoặc sinh tag. | `python3 -B review-wp1929/san.py modes` | `cap1 0 … ops/cu da_lam … ops/cu-pr chuyen_lich H4.toi_da … ops/z-moi giu D6.tuoi … new_same_sha True`. Tag duy nhất là `luu-tru/ops/cu`. | **KHÔNG PHẢI LỖI** trong đường có trần đã thử. |
| S7 · Remote tiến SHA | Nhánh cũ đổi sang commit mới ngay trước CAS. | `python3 -B review-wp1929/san.py cas` | `cas_remote_changes 4 … ops/c loi … remote_changed_and_kept True`. Tag ghi SHA cũ, nhánh remote giữ SHA mới. | **KHÔNG PHẢI LỖI** của chốt xoá. |
| S8 · Nhân chứng sau land | A5 xanh khi chỉ chạy khô hoặc đỏ khi chỉ có nhánh cũ. | `python3 -B review-wp1929/san.py witness` | `A5_dry_only 0 chay_kho … D6.tuoi … passes True`; `A5_only_old 0 … any_D6 False`. | **LỖI** của tiêu chí, F05. Lượt thật sau land chưa đo được. |
| S9 · Chốt sống và tín hiệu sai | Các nhánh chạy tay, biên đúng 7 ngày và tiếp tục sau lỗi nằm ngoài các chốt được thử. | `python3 -B review-wp1929/san.py coverage` | Các đột biến tắt giữ khi làm thật không trần, đổi dấu biên, ngừng sau ngày hỏng đều cho `[0, 0, 0, 0, 0]`. Đường thật của đột biến không trần ghi `ops/moi da_lam`. Đổi rc toàn lệnh cho `GIET DO:y01…:rc=4 mong 0`. | **LỖI** ma trận và cách nhận diện chốt, F04. |
| S10 · Ngày fixture bị thừa kế | Biến ngày committer của tiến trình cha có thể biến ca cũ thành nhánh mới. | `python3 -B review-wp1929/san.py env_fixture` | `fixture_env 3 DO:n07b_tag_tao_roi_xoa_lich … ops/y giu D6.tuoi`; môi trường sạch thuộc lượt 71/71. | **LỖI** của hợp đồng fixture, F06. |
| S11 · Ranh giới ADR | Có thể sửa luật đóng PR D7 mà hai phép kiểm ADR ở A4 vẫn xanh. | `python3 -B review-wp1929/pham_vi.py` | `A4 doi D7 D5= True D6= True D7= False`. Bản thử thật giữ byte D1–D5 và D7–D13. | **LỖI** của tiêu chí phạm vi, F07. |
| S12 · Biên nhận bỏ sót mục | Lấy giao hai biên nhận có thể che nhánh trẻ mất khỏi kết quả. | `python3 -B review-wp1929/do.py` | Bỏ một mục của bản thử trong bộ nhớ làm giao `530 -> 529`, nhóm mới còn `137`, đối chứng B còn `128`. Các vế so giao vẫn `DAT` khi giả định rc 0/0. | **LỖI** độ phủ A3, F05. |
| S13 · Ngày tương lai rất xa | Một nhánh đề ngày năm 2099 có thể chiếm trần và làm nhánh cũ bị hoãn. | `python3 -B review-wp1929/san.py future` | `future_outlier 0 … ops/xa giu D6.tuoi … future_con True old_con False`. Nhánh cũ vẫn được xoá với trần 1. | **KHÔNG PHẢI LỖI** theo G2. Nhánh đó bị giữ cho tới khi tuổi theo committer chạm ngưỡng hoặc SHA đổi. |

## BẢNG ĐO

Đo offline ngày 26-12-2026, Git 2.43.0 và Python 3.13.18. Với biên nhận lịch sử, lệnh `python3 -B review-wp1929/do.py` đối chiếu tên và SHA trước khi phân loại bằng ngày committer, bỏ vùng dưới 10 phút quanh mốc như A3. Biên nhận B và bản thử đều ghi `2026-12-26T07:07:02Z`. Bảng ngày có 531 ref gồm `master`. Nhánh sát mốc nhất cách 612 giây. Số dòng ngày 0 và số nhánh trong vùng loại đều bằng 0. 129 nhánh mới B ghi `se_lam`. Chín nhánh mới còn lại ở B gồm bốn `D5.3`, bốn `D5.4` và một `D5.8`. Nguồn số và lệnh dựng lại ở [do.log](review-wp1929/logs/do.log).

| Khẳng định | Đặc tả khai | Đo được | Khớp? |
|---|---|---|---|
| HEAD và băm đặc tả | HEAD và SHA-256 được giao | `git rev-parse HEAD` và `sha256sum` ra đúng hai giá trị đầu tệp | Có |
| Blob ADR ở `93ada135` | `de3fb16e64fdd288ef9faa79e26f7ae082d5627c` | Cùng OID từ `git rev-parse 93ada135:<tệp>` | Có |
| Blob `ops/don_rac.py` ở mốc | `d33606731bb91fcec93b75ae3a55c96edc055c96` | Cùng OID | Có |
| Blob `ops/don_rac_test.py` ở mốc | `967d90888dfeb2b25578809bf69a34a589447255` | Cùng OID | Có |
| B có bao nhiêu mục nhánh | 530 | 530 `nhanh`, chưa tính `master` | Có |
| B dự kiến xoá | 484 | 484 `nhanh/se_lam` | Có |
| B dự kiến xoá nhánh mới | 129 | 129 `nhanh/se_lam` trong nhóm mới | Có |
| Tập chung B và bản thử | 530 | 530 tên với cùng SHA; cả 530 SHA khớp bảng ngày | Có |
| Nhánh mới giữ ở bản thử | 138 | 138 `giu/D6.tuoi`, 0 tag theo tên trong nhóm | Có |
| Nhánh cũ khớp trạng thái và mã | 392 | 392 khớp, 0 lệch | Có |
| Bản thử dự kiến xoá | 355 | 355 `nhanh/se_lam` | Có |
| Kích thước bản thử | ADR +3/−1; mã +17/−6; test +75/−3; 3 tệp, 95 dòng thêm | `git diff --numstat` cho đúng từng cặp và tổng. `git diff --check` rc 0 | Có |
| Trần bản thử | Trong ADR-0053 | 3 tệp / 95 dòng thêm dưới 6 / 450; cũng nằm trong ngưỡng dự phòng 3 / 300. OID khai ADR-0053 và ADR-0055 có trên first-parent của `origin/master` trong clone hiện có. Tệp ADR xuất hiện ở hai commit đó (rc 0) và vắng ở cha đầu của từng commit (rc 128) | Có đối với kích thước; không fetch để xác minh độ mới ref |
| Bộ ca | 71/71, thêm 3 | AST 68 → 71; `CA: 71/71 dat`, rc 0 lượt trọn bộ | Có |
| Đột biến | 94/94, thêm 10 | AST 84 → 94; `DOT BIEN: 94/94 bi giet dung ly do`; `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT` | Có |
| Ca yêu cầu ở bản thử | y01, y02, y03 và H4 | `python3 -B ops/don_rac_test.py --mot-ca <tên đầy đủ>` cho cả bốn rc 0 | Có |
| Ca mới đối chứng mã nền | Hai đỏ, ca packet xanh | `DON_RAC_MA=<…/nen/ops/don_rac.py>` với `lease_publish.py` cùng thư mục. y01 rc 3 `DO:…ops/moi`; y02 rc 0; y03 rc 3 `DO:…ops/hong…da_lam` | Có |
| Phạm vi và cổng cục bộ A4 | Đúng 3 tệp; D5 giữ byte; cổng sạch; Ruff ghim | 3 tên khớp; D5 cùng byte; `adr-song` 70/70, `doctrine-scan` 20 tệp và 0 vi phạm, Ruff 0.17.8 `All checks passed!`, cả ba rc 0. Định nghĩa 68 ca, 84 đột biến chính và 2 tự kiểm cũ không đổi ở bản thử. | Có trên bản thử |
| `tl.py --selftest` | T phải N/N | Bản thử và nền đều `1778/1794`, rc 1, cùng tập 16 ID đỏ. [Bản thử](review-wp1929/logs/selftest.log), [nền](review-wp1929/logs/selftest-nen.log). | Chưa đạt N/N trong sandbox. Sai khác nền–bản thử là 0 ID. Lượt bản thử với Git ceiling riêng cũng lặp lại đúng tập đỏ. [Lượt lặp](review-wp1929/logs/selftest-git-ceiling.log). |
| Nhánh tiếp theo wp1901 r1 | Chung hai blob ops, patch đổi cả hai | `git rev-parse 97eed970:<tệp>` cho đúng hai blob chung; `git hash-object` của bản thử cho `dbde2e3c…`, `39010925…` | Có với bản thử; còn phụ thuộc diff T thực tế |
| Trần lịch và tham số | 100 nhánh mỗi đêm, tuổi 7 ngày | Workflow đặt `TOI_DA: "100"` chỉ khi làm thật; bản thử `TUOI_NHANH = timedelta(days=7)`. Cron `37 18 * * *`, Ubuntu | Có |
| Mốc cấp lease, người giữ và PR | B sẽ ghi trong lease; ảnh chụp 07:07Z có 0 người giữ và 0 PR mở chạm các tệp | Gói offline không có bản quét lease/PR, Issue hoặc dữ liệu quyền. B khi cấp lease chưa có | Không đo được |
| Dữ kiện lớp tiền nhiệm | 3, 3 và CI đỏ #1509 | Có nhãn lớp trong wp1509 r2/r3 và có mốc các packet ở lịch sử Git. Chưa có đủ biên nhận review/CI gốc để đếm số lượt hay xác minh CI đỏ | Không đo đủ |
| rc của hai lượt kho thật, CI, full mutant audit, audit/connector và A5 | Mới có số liệu bản thử; T chưa nghiệm thu | Hai JSON không ghi rc ngoài các mục. Lượt test và audit đột biến cục bộ không thay CI, full mutant audit được yêu cầu trên T và chứng cứ sau land | Không đo được |

## CHỐT WINDOWS

1. **M3 bước 1.** Cả write_set và bản thử thuộc làn thường. Write_set có hai tệp Python sản xuất và kiểm thử.
2. **M3 bước 2.** Ba đường dẫn nằm ngoài nhóm bắt buộc. Đặc tả khai `windows: unknown`. Với bản thử, `git diff -U0` cho hai tệp Python có 0 dòng thêm/sửa chứa `os.name`, `sys.platform`, `platform.system`, `subprocess`, `encoding=`, `os.sep`, `pathlib`. Chữ `subprocess` trong hunk nằm ở dòng ngữ cảnh cũ. Máy phân loại từ tree của bản thử trả `unknown`. Bước này của write_set là dự kiến vì chưa có diff T.
3. **M3 bước 3.** Hai tệp `ops/*.py` loại cả write_set lẫn bản thử khỏi diện miễn tài liệu.
4. **M3 bước 4.** Chốt **`not_required`** cho write_set theo thay đổi mô tả và **`not_required`** cho bản thử đã đo. Nhánh quét toàn kho mới dùng số epoch UTC và một dạng lệnh Git đã có ở H4. Workflow quét chạy trên Ubuntu. Task Windows gọi `may`. CLI cho phép người dùng gọi tay `nhanh`, nên cơ sở chốt là đường chạy có thay đổi và tính di động của phần mã đã xem. Đo lại từ bước 1 trên diff B..T. Bất kỳ dấu hiệu M3 bước 2 nào ở T sẽ cho `required`.

**Theo M9**, Hai tệp `ops/*.py` khiến `full_mutant_audit` bắt buộc. Hàm cổng trả `True` cho tree thử. CI PR và CI master sau merge vẫn cần theo M9. Xem [log phạm vi và cổng](review-wp1929/logs/pham-vi.log).
