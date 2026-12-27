# Review đặc tả lượt 1 · kiem-dong-wp-spec-ref-7 r1 · #1985

**changes_requested** · 0 P0, 0 P1, 3 P2, 0 P3. Bản thử chặn cả hai lỗi đã biết của -6. Cần sửa điều kiện nhận bằng chứng executor, phạm vi chấm các quyết định mới và cách đo hồi quy ngoài nhóm.

## Đối tượng và phạm vi

Đọc offline trên HEAD tách rời `ec08e15eca7317a382bf6bcfab69f16a63066a98`. Đã kiểm SHA-256 của PROMPT.md trước khi đọc. Đặc tả `ops/specs/kiem-dong-wp-spec-ref-7-r1.md`, blob `81a931888aa096e65e65361842e1bcab15a6ee5c`, SHA-256 `7b10b230c5b1c2bc9fdd60e6d75c620f5af082538824d2cce23a21925a70b673`. Dòng dưới đây tính trên đặc tả này. Chỉ dựng và sửa thử trong scratch. Không gọi agy, không chạy Windows, không xác minh CI hay thông tin Issue trực tuyến. Đây là review đặc tả sensitive, chưa có SHA ứng viên -7 để review mã.

## Finding

| ID | class_slug | Mức | Vị trí | Phản chứng | Đề xuất |
|---|---|---|---|---|---|
| F01 | executor-identity-evidence | P2 | 15–20, 70–88, cả hai lượt P0 | Điều kiện đạt kiểm provider và surface nhưng bỏ qua họ model thực phục vụ. Cùng khuôn launcher cho phép họ trống hoặc Claude trong khi đặc tả giao Gemini. Hai trường đang xét vẫn giống nhau. PROTOCOL phần đầu và §3.2 buộc từng lượt ghi đủ danh tính và dừng khi thiếu. | Đối chiếu từng lượt với lease và bốn trường đã giao, ghi nguồn bằng chứng họ model theo §8. Dừng nếu thiếu, lệch hoặc chỉ suy từ tên ứng dụng. |
| F02 | review-scope-invariant | P2 | 151–168, 177–205, 769–771 | Q7.3 và câu loại trừ chỉ liệt kê Q1–Q6 và Q8. Thay chốt Q9 bằng `raise CliSapDo("x") from None` vẫn ra đúng phân loại HT nhưng mất tên hàng, loại và cause. Q7 không có căn cứ trực tiếp để chấm riêng vi phạm Q9 này. | Giữ bảng hữu hạn và quy tắc Q7, cập nhật cả hai danh sách quyết định áp dụng cho -7 gồm Q9–Q11 và ghi Q11 thay Q6 khi dựng. |
| F03 | acceptance-observation | P2 | 186–191, 638–650 | Q10 đòi hai tập đỏ và hai tập BO_QUA ngoài tiền tố bằng nhau. N6 cho phép tập đỏ thu nhỏ và không đòi ghi hay so BO_QUA. Cùng số ID, một ca thường từ đạt sang bỏ qua vẫn qua phép so N6. | Ghi riêng hai tập mỗi vế sau lọc nền tảng, so bằng nhau trên ID cũ ngoài tiền tố. Tách ID bị main loại khỏi ID thực chạy trả BoQua. Giữ phép kiểm số lượng và kết quả ca mới. |

## Bảng lớp

| class_slug | finding_ids | trạng thái | mức cao nhất còn mở | lần tính |
|---|---|---|---|---|
| executor-identity-evidence | F01 | mo | P2 | 1 |
| review-scope-invariant | F02 | mo | P2 | 1 |
| acceptance-observation | F03 | mo | P2 | 3 |

ADR-0060 M1–M2, ADR-0068 Q1, ADR-0069 Q3–Q5. Lượt đầu của packet, `doi_chieu=[]`, chưa có tỷ lệ đóng giữa hai lượt. Đã đọc các verdict và đối chiếu bản ghi -6 tại 58ee368 và 125de79. Chỉ acceptance-observation có finding, lần lượt F01, F02, không có (approve), F01 và F02 cùng một lượt mã. Tính 2 + 1 + 1 + 0 + 1 = 5. Mục 5b đúng khi mang sang 2 cho lớp này cùng bốn lớp spec-ref-acceptance-coverage, baseline-population-evidence, windows-m3-evidence, spec-ref-source-semantics (mỗi lớp 2 kế thừa, 0 mới ở -6). review-scope-invariant chỉ có một lần ở -5, không kế thừa. **F03 đưa lớp lên lần tính 3**, phải dừng vá để xét lại cách làm và ghi mục sổ mới `xet_lai_cach_lam` neo đúng lượt theo Q4/Q6. Chưa chạm lần 5. Không ghi sổ ngoài trong phiên này.

## Kiểm theo lớp

**F01.** Gọi riêng hai hàm phân tích đối số, không phóng tiến trình agy. Với a là danh sách đối số sau dấu phân cách, chạy `agy_route._kiem_doi_so_exec(a)` và `launcher._kiem_lenh_agy_run(["python",".claude/dev/agy_route.py","exec","--",*a])`. Với `["-p","P0"]`, được nguồn khong_co và họ None. Thêm `--model claude-sonnet-4` ở đầu được khai_bao_cli và claude. Đây là kiểm cú pháp, chưa chứng minh model đó khả dụng. Launcher 3356–3364, 3386–3389, 3463 gắn cùng google_antigravity, antigravity, machine/local cho cả hai. Nhóm hạn mức mặc định trong chon_nhom không xác nhận họ đã phục vụ. Cần ghi cả mức bằng chứng, phân biệt khai báo CLI với đo máy. Áp cùng quy tắc cho P0.1, P0.2 và thi công, giữ Codex độc lập.

Khuôn exec, đường sub, cờ mode và sandbox phù hợp với agy_route.py. Đã đo cờ dangerously-skip-permissions bị từ chối. Các vế file, rc, thời lượng và dừng khi lỗi có thể kiểm. Khi thực hiện nên lưu stdout của lệnh cùng băm ba tệp và kiểm đúng dict `{"sr1985_n1_dung": None}` trên đầu cherry-pick. Tôi thử bỏ các ID mới, suite trả dict rỗng, dùng get vẫn ra None. Không dùng get đơn lẻ làm chứng cứ. Không cần thay executor hay thêm điểm hỏi chủ kho.

**F02.** Trên bản thử, thay riêng lệnh raise của nhánh bắt Do/KhongDoDuoc rồi chạy lại phản chứng G._chay của -6, đo được `TIN_DUNG_GIA CliSapDo: x`. Q8, phân loại HT và số lần tiêm không phân biệt hai cách raise. Không cần thêm hàng độ phủ để reviewer kiểm trực tiếp cause. Cùng lỗ hổng dẫn chiếu áp cho ràng buộc riêng của Q10 và thứ tự nhập Q11. Mục 5b là mô tả kế thừa, không mở rộng danh sách ở Q7.

**F03.** Tại packet_loop_test.py của đầu nhập, 12760–12775 tách BoQua khỏi đỏ và khỏi mẫu số đạt, chỉ cộng riêng bỏ qua wp1174_. Ví dụ một ID thường có hai kết quả None và BoQua từ OSError. Đỏ hai bên đều rỗng, BO_QUA từ rỗng thành một ID. Thêm 29 ca đạt vẫn đúng số N6. Ngược lại một đỏ cũ thành đạt cũng qua quan hệ tập con. Tập bị main loại không giải quyết hai trường hợp này.

Kiểm độc lập vị trí Q10. Ruff 0.16.9 có sẵn tại đây, khác 0.17.8 ghi ở mục 1. Chạy cùng phiên bản với --no-cache --select F --output-format json trên nền, đầu nhập và bản thử. Cả ba rc 1, cùng 16 thông báo, hiệu đa tập chuẩn hoá hai chiều rỗng. Ba F811 lock_fd có cặp dòng khai trước → báo lỗi 13169→13179, 13645→13655, 13793→13802. N4 bắt được dịch đồng loạt do thêm dòng trong chay_suite. Riêng message chỉ ghi dòng khai trước. Thử dịch riêng dòng with đầu tiên xuống 13180 trên bản sao, message giữ nguyên. Nên ghi cả location.row khi kiểm vị trí. Thay đổi nhân tạo này nằm ngoài hunk Q11(c), không phải finding riêng.

## Dựng và tái hiện

SHA-256 bản -6 r3 tại d3f97cc là `ab4d50460633a1de93dfbc398672d642ff1315089d5c761f281622ca42e4b039`. Verdict mã khớp `1cf10e3e…a71176`. Hai script khớp `93116366…ff96d`, hai bundle khớp `5e49b046…1204be930`. Bundle verify rc 0, tiền đề 00e522e, đích 49300f3. Nền cc8e782 đúng origin/master, hơn 00e522e chín commit. Bốn blob P, T, bộ thu, bộ chia mảnh trùng giữa 2278d5f, 00e522e và cc8e782.

Git tự ký commit qua dịch vụ cục bộ không khả dụng. Đã hủy lần nhập dở trong scratch rồi cherry-pick --no-gpg-sign 00e522e..49300f3 trên cc8e782. Đầu nhập `8eaa9f333f3b222573cecd61d86145b942d4d3aa`, diff hai tệp với 49300f3 rỗng. Patch-id stable gộp dưới .claude/dev ở cả hai vế bằng `6671605153a7ef568a726b0937b1965643779461`.

| OID nguồn theo thứ tự | patch-id stable trùng trước và sau nhập |
|---|---|
| 3f5f8ecea62a8867d91294d7ee2266fdaac4daf4 | b9a210db124eacab870b7431d221a9371797c2f8 |
| 12b07926a9ed32ea35854ea0520c8aaef49ca0fe | fabd5efded59867d5afa91637ea46e8fa2e84c47 |
| 4a0d62847b816d87452dcb4633cf3a1d6e6ee208 | f190aef43fa3b98819a67312d16d7edca62aa6aa |
| 49300f36a886db1bcf9fb63d1fcc3dde2ca51c62 | 70ff39e602f96e061be484dc3889e61d74ab3218 |

Python 3.13.18 Linux. Bản nhập +44/−2 và +374/−6. Bản thử thêm chốt trước ánh xạ Do/KhongDoDuoc, giữ nhánh Exception khác, thêm kiểm tiền tố tại chỗ và tám hàng HT với hoàn nguyên bộ nạp, đếm lần tiêm. Tổng +44/−2 và +393/−7, **437/450**, hai tệp đúng write set, git diff --check sạch. Bản thử độc lập nhiều hơn số khai 430 bảy dòng, còn dư 13. Không sửa sản phẩm sau nhập.

Chạy nguyên đoạn tái hiện của verdict -6. Lỗi OSError đầu tiên ở bộ thu cho N2 TIN_DUNG_GIA với CliSapDo nêu nhan và KhongDoDuoc. BoQua tại _g cho N2 và I cùng TIN_DUNG_GIA. **29/29 ID đạt**, gồm 25 N1, N2 80 hàng, I 15, G hai hàng và HT 19 hàng. Kết quả này xác nhận cơ chế đề xuất đóng hai biểu hiện cũ trên bản thử.

| Biến thể | Tập đỏ thực tế của HT, rút gọn tiền tố ht_ | Giao với cột cấm |
|---|---|---|
| D5 | bo_thu_os1…4, bo_thu_rc128, bo_thu_rc1 · N2 | rỗng |
| D6 | boqua, boqua_os · N2 và I | rỗng |
| D7 | boqua_os · N2 và I | rỗng |
| D8 | bo_thu_rc1 · N2 | rỗng |
| D9 | bo_thu_os1…4, bo_thu_rc128 · N2 | rỗng |
| D10 | boqua · N2 và I | rỗng |
| D11 | bo_thu_os1 · N2, tiêm 0 lần và SONG | rỗng |

Cả bảy bản sao đều trả GIET bằng ChotSr1985 của sr1985_cham_ha_tang. Đã tách cặp hàng và ID từ thông điệp, so đúng tên, tránh nhầm rc1 với rc128. Tiêm lần lượt OSError, BoQua, UnicodeError, AssertionError tại _g trên toàn bộ 28 ID con, mỗi đợt 28 TIN_DUNG_GIA. Quét chay_suite, _sr_n2, _sr_tiem, _sr_pl_do, _sr_goi_d4, _sr_n1 và fixture. Không thấy đường thứ ba trái Q8 trong phạm vi đã đo. Lỗi bộ thu hàng từ chối vẫn theo mục 5, sai băm byte là lệch, ngoại lệ chính helper thuộc assertion theo hợp đồng. G kiểm rc trước khi so, N1 bọc lỗi chạy CLI. Lỗi tạo thư mục trước try của runner có thể ngắt phép đo, không tự cấp GIET.

So nhánh runner trước/sau Q10 bằng thân ca thay thế trên 2.050 ID cũ, giữ lọc nền tảng. Sáu đợt gồm đạt, BoQua không cause, cause OSError, cause CliSapDo, AssertionError và ValueError. Không khác kiểu, chuỗi hay phân loại ở bất kỳ ID nào. Đây là phép cô lập Q10. Chưa chạy toàn suite hai nền hoặc 150 đột biến, các phép này thuộc N6 và N3 khi review mã.

## Quét phần còn lại

Diff -U0 với r3 có 21 khối đúng các vùng khai ở 57–68, gồm ghi kết quả chạy lại ở cuối 5c. Phần lịch sử đầu tệp đã rút gọn. Dẫn chiếu “blob ở trên” của Q1–Q4 tại 129 phải lần qua -6 r3 để tìm nguồn -4. Bốn dòng khai, frontmatter, nền tạm, giới hạn ADR-0053, luật dừng và phạm vi E phù hợp hướng giao. Q1–Q4 giữ bước kiểm và vị trí D4, Q5/N7 giữ một regex và các mốc, Q11 thay Q6. Không thấy thay đổi ngoài phạm vi ở các bảng cũ, G, N3 (147 hành vi, 3 đối chứng, 5 trung tính) hay N5. Script 5c trên -7 rc 0, N2 76+4, I 12+3, N1 18+7, DB 155 ID riêng đều lệch 0. --tu-kiem rc 0, đạt 38 bản làm méo. HT kiểm riêng như trên.

**Windows M3** bước 1 không khớp M8 vì có ops/specs và thi công sửa mã. Bước 2 khớp windows: required, write set cũng thuộc .claude/dev/**. Dừng tại bước 2, **required**. Áp M3(a)–(c), M4 và đủ ca mới khi có ứng viên. P0 và N6 không thay thế lượt này.

Giữ các mục chưa đo ở mục 7. Sau #1992 phải đo lại nền, Q11 và N4, review lại khi đổi băm. Chưa đủ điều kiện đóng băng hay merge. Đã kiểm lại HEAD, băm và trạng thái clone sạch kể cả tệp bị bỏ qua.

KET_LUAN: changes_requested
