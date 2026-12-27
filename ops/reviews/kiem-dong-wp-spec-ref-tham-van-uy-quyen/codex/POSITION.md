# Tham vấn thiết kế cho Issue #1985 · `kiem-dong-wp-spec-ref-6`

## 1. Kết luận

**Chọn uỷ quyền cho `doc_dac_ta` trong tiến trình, với kho tin cậy và hợp đồng hẹp.** D4 cần phản ánh kết quả đọc đặc tả **trước miễn**, khi D1 qua, lease có khoá và hai phía dùng cùng byte lease, cùng bộ thu, cùng góc nhìn Git. Đừng hứa dự báo kết quả đóng Issue. Workflow đọc đặc tả trước khi xét miễn, còn cổng tay gom lỗi rồi mới miễn. Mã bộ thu của job cũng có thể khác bản ở đầu master sau fetch [S]. Đổi kiến trúc loại phần chép luật, vẫn cần chứng minh chỗ nối bằng ca CLI và dấu vết gọi độc lập [B, H, T]. Giới hạn N3 bằng danh sách phép biến đổi cụ thể, giữ quyền báo sai hành vi có phản chứng. Không cấp lại việc cho `-6` vì biên nhận trong clone cho thấy packet này đã dừng cứng [L, N, V].

Mỗi mã trong ngoặc vuông dẫn tới lệnh, rc, trích kết quả và mốc UTC ở §6. Mốc ấy áp dụng cho mọi số đo cùng mã, kể cả trong bảng. Số issue, tên ca, mốc, mã thoát kỳ vọng và nhãn ADR là định danh hoặc điều kiện đề xuất. Đây là tham vấn trước đặc tả, không phải verdict.

## 2. Đánh giá Q1–Q10

| Mục | Ý kiến | Lý do và phép đo |
|---|---|---|
| Q1 | **Đồng ý (a)** | Gọi đúng một lần `doc_dac_ta(root, ls, None, None, None)` trong nhánh có khoá. Giữ nguyên mapping. Không tự kiểm trước hash, đường dẫn, kiểu, regex hay Git. Với chuỗi #1554 trên fixture, nền cho qua, nguyên mẫu và bộ thu cùng bác `spec_ref_sai` [W, Y]. Khi OID vắng, kể cả đưa nguồn phụ có bản đúng, bộ thu chỉ thử OID ghim [G]. |
| Q2 | **Sửa** | Nạp blob cố định về đường dẫn, chỉ từ kho đã tin cậy. Dùng `git --no-replace-objects … cat-file blob`, kiểm rc và byte, không dự phòng bằng cây làm việc. Đây là bản của **master cục bộ tại lúc đọc**. Job chạy bộ thu ở `github.sha`, rồi gọi cổng ở master đã đối chiếu. Dùng bản trượt có thể cho `cong_do` thay vì mã gốc [S, E, U, W]. |
| Q3 | **Sửa** | Hạn chế dòng mới chưa giới hạn kiểu đột biến. Chốt phép biến đổi và quan sát trong §5. Reviewer vẫn tự đo trên SHA ứng viên và được báo vi phạm thực chứng. Hai biến đổi có cùng rc và cùng cả hai luồng với bản đúng, chỉ khác dấu vết [M, J, E]. |
| Q4 | **Đồng ý** | Dựng mới từ `cc8e782`, giữ ý định N1, đổi fixture, lý do và cách chấm. `5663d06` đã ở trong nền, cả hai tệp khác nền H3. H3 trùng mốc regex, nguyên mẫu qua cả hai ca mốc [A, F]. Không đưa thước đếm lệnh Git và số lần băm bên trong thuật toán cũ sang N3 [D, G, H]. |
| Q5 | **Sửa phần định danh** | Trong tình huống giả định sau `-5`, Issue #1985, write set `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`, `sensitive`, `windows: required` đều hợp lý. Classifier trả `sensitive`, M3 bước mã áp dụng [A, S]. Trong clone thật, **không tái dùng `-6`**. Đã có lease, biên nhận dừng và cả ref đặc tả `-7` [L, N, V]. |
| Q6 | **Sửa** | Giữ việc chủ kho duyệt đúng băm nếu đã chọn hoặc thuộc diện bắt buộc. Đừng tự thêm điểm chờ. ADR-0067 QĐ2 cho phép người soạn đóng băng ở Mission đủ điều kiện sau approve độc lập và ghi `dong_bang_dac_ta`. E3/E4/E5 vẫn cần chủ kho. Sửa riêng D4 đóng WP chưa đủ căn cứ suy ra đổi quyền merge. `-5` đã sửa F08 vì lý do này [S, D, E]. Tư cách Mission và uỷ quyền hiện tại **KHÔNG ĐO ĐƯỢC** từ clone ngoại tuyến. |
| Q7 | **Đồng ý, làm rõ** | Bắt hai lớp của chính namespace vừa nạp. `Do` giữ `ma: ly_do`, `KhongDoDuoc` thêm `KHÔNG ĐO ĐƯỢC: `. Ngoại lệ `Exception` khác chỉ để `loi_bat_ngo: <kiểu>`. Đây là cùng phân loại, khác câu chữ và mã thoát. `quyet_dinh` thực thêm “ngoại lệ bất ngờ” và CLI bộ thu có rc 10, cổng tay dùng rc 12 khi còn thiếu [W, C, S]. |
| Q8 | **Đồng ý, làm rõ** | Tách lỗi nạp khỏi lỗi gọi. Kiểm đủ hàm gọi được và lớp ngoại lệ hợp lệ trước khi gọi. Trả một mục thô `D4 spec_ref: KHÔNG ĐO ĐƯỢC: không nạp được bộ thu (<kiểu>)`. Không gọi `_die` trong helper. Ca thiếu blob, thiếu từng tên, cú pháp hỏng, không callable, `SystemExit` lúc nạp và miễn đúng đã thử [C]. |
| Q9 | **Sửa câu chữ** | Vắng khoá thì phần mới không đọc **blob bộ thu**, không gọi hàm, trả `None`. `null` vẫn là có khoá [C, Y]. D3, D2b và D5 còn đọc master [U, S]. Khi vắng khoá, bộ thu vẫn thử nguồn khác và có thể đỏ [W]. |
| Q10 | **Sửa** | Giữ các ca đề bài, thêm `null`, thứ tự lỗi, D2/D3 đỏ, lỗi bất ngờ, dấu vết đối số và đối chứng chấm. So riêng hai luồng, giữ thứ tự và số lần, kiểm cả dòng kết luận. Tách ca sập và lỗi đo khỏi tín dụng giết [C, M, J, U]. Giữ M3, M9, ruff và thử lại hồi quy [F, S, D]. |

**Cách đọc lịch sử.** Trong phạm vi giả định của đề, ở `-4` cả hai lớp xuất hiện trong cả ba lượt mã. Ở `-5`, `spec-ref-acceptance-coverage` xuất hiện ở hai lượt đặc tả đầu, `acceptance-observation` ở cả ba. Chỉ lớp sau chạm lần tính thứ năm tại lượt cuối của `-5` [H, S]. Đưa cả hai vào `hinh_dang_ke_thua` với mức hai. Đối chiếu cả `baseline-population-evidence`, `windows-m3-evidence`, `spec-ref-source-semantics` theo bảng lịch sử của `-5`, ghi riêng số thật và số kế thừa [H, L]. Không cộng số finding trong một lượt thành số lần. Dùng dòng khai `tran_dung_som: ADR-0069`, ghi sổ mới khi chạm mức xét lại, tách khi dừng cứng và kiểm cả điều kiện hội tụ độc lập [S]. Việc lớp quay lại ở `-6` được ghi riêng theo metadata [V]. Không dùng mã hay đặc tả của nhánh đó để dựng nguyên mẫu.

## 3. Phương án thay thế đã xét

| Phương án | Khả năng hội tụ và chi phí kiểm | Kích thước, rủi ro và bằng chứng |
|---|---|---|
| **Gọi trực tiếp hàm trong blob tin cậy** | Ưu tiên vì chỉ còn chứng minh điều kiện gọi, nguồn, dữ liệu và đầu ra. Đã phân biệt được các đột biến chỗ nối [M, J]. | +30 dòng sản phẩm, không xoá dòng [B]. Cùng tiến trình nên tin cậy mã và môi trường là tiền đề [I, U]. |
| Chép luật theo H3 hoặc nối dài `-5` | Tái lập cả nghĩa của từng bước và phép chấm. Verdict H3 còn lỗi biên lẫn lỗi quan sát. F09 ở `-5` chuyển sang chính parser của bảng [H]. | H3 +38 dòng sản phẩm, +313 dòng test, còn trùng mốc [A, F]. Script đối chiếu `-5` dài 201 dòng [H]. Chênh lệch dòng sản phẩm nhỏ. Lợi ích chính của uỷ quyền là bỏ bản luật thứ hai. |
| Gọi nguyên CLI bộ thu | Không phù hợp làm hàm con D4. CLI cần Issue và readback, so ref với origin, nhận lease theo OID và đường dẫn, rồi trên đường đạt lại gọi `kiem-dong-wp`. Nếu nối thẳng có chu trình gọi [S, E, W]. | Chỉ đưa đối số tệp cục bộ thì rc 2. Đường đầy đủ cần readback và kho tạm có origin ngay cả khi truyền `--lease` [T, W]. Kích thước tích hợp **KHÔNG ĐO ĐƯỢC** vì chưa dựng cơ chế cắt chu trình. |
| Tiến trình con chỉ gọi hàm | Có thể tách trạng thái interpreter và áp hạn ngoài. Cần thêm hợp đồng truyền dữ liệu, giải mã kết quả, xử lý chết giữa chừng. JSON trực tiếp không chở được giá trị YAML binary trong ca thử [U]. | Bản thử `-I -B` dùng YAML, phần con 23 dòng và phần gọi 5 dòng, chưa ghép D4, chưa đủ xử lý lỗi. Trung vị 107,3 ms so với 26,0 ms ở helper cùng máy, khác số lượt và có tính cả mã hoá YAML trong phép đo tiến trình con [P, G]. Con vẫn đọc kho do bên gọi chọn. Chưa có phép đo chứng minh cách ly quyền hệ điều hành. |
| Tách thư viện chung hay thêm chế độ chỉ đọc đặc tả | Phù hợp nếu cần API ổn định hoặc ràng buộc phiên bản rõ hơn. Phải đổi cả bộ thu hoặc cách cung cấp thư viện. Hiện `goi_cong` chỉ chép cổng và launcher vào thư mục tạm [E]. | Vượt write set đã đề xuất [A, E]. Kích thước và chi phí test **KHÔNG ĐO ĐƯỢC** vì chưa dựng bản thay đổi liên thành phần. |
| Chỉ soi cú pháp hoặc giữ miễn | Soi cú pháp bỏ lọt ca đúng dạng nhưng lệch băm hay mất OID. Miễn tay cũng không đổi bước đọc đặc tả ở bộ thu [C, W]. | Giữ nguyên mã cho qua ca #1554 trên fixture [W]. Chưa dựng phương án chỉ soi cú pháp nên kích thước **KHÔNG ĐO ĐƯỢC**. |

Đây là xếp hạng thiết kế. **KHÔNG ĐO ĐƯỢC** xác suất hội tụ hay số lượt review tương lai từ phép thử cục bộ. Lịch sử chỉ ủng hộ một phần giả thuyết gốc. Chép luật giải thích các đột biến regex và Git, còn lỗi chấm nhầm vẫn có thể tồn tại dù đã uỷ quyền [H, M, F].

## 4. Rủi ro còn lại

### Mã nào thực sự chạy

- **Kho tạm.** Trình dựng fixture ghi được ref cục bộ. Khi chỉ ref theo dõi trỏ tới bản đánh dấu, HEAD và tệp trên đĩa vẫn đúng bản gốc, nguyên mẫu cho `ma_thu` còn bộ thu độc lập trả `ref_lech` [U]. Đây là bằng chứng chọn nguồn và cũng là lý do không xem tên ref như chứng thực. Ghi OID master và OID blob đã dùng vào bằng chứng chạy. Không lấy tên tệp hay ref chứa mã Python từ lease.
- **Máy người dùng.** Cổng nhận `--root`. Bất kỳ tiến trình nào có quyền cập nhật ref của clone như trình dựng ở [U] đều có thể thay bản mà cổng nạp. **KHÔNG ĐO ĐƯỢC** tài khoản, ACL, nguồn origin và độ mới trên máy chủ kho vì không có máy ấy trong thí nghiệm. Chỉ áp dụng cách này trong clone, Python, Git và môi trường được tin cậy, sau khi kiểm tra nguồn và cập nhật master theo quy trình của kho. Nếu cần nhận kho không tin cậy, không bật thực thi trực tiếp từ ref ấy. Khi đó cần nguồn mã được xác thực độc lập, ví dụ đóng gói thư viện đã duyệt cùng cổng và kiểm đồng nhất phiên bản. Việc đó đổi cả Q2 lẫn kỳ vọng thử `ma_thu`.
- **CI.** Job `thu` chặn ref khác nhánh mặc định, checkout `github.sha`, `fetch-depth: 0`, `persist-credentials: false`, quyền contents/issues đọc. Nó cấp token vào môi trường và gọi chương trình có fetch cập nhật ref cục bộ. `so_ref` so hai chiều với origin. Job `ghi` riêng có quyền ghi Issue [S, E]. Quyền token trên dịch vụ không xác thực riêng từng byte thực thi trong checkout. **KHÔNG ĐO ĐƯỢC** người có quyền đẩy master, ruleset hay ACL runner thật vì chỉ có clone. Không chạy workflow hoặc đọc bí mật.
- **Tiền lệ trong repo.** `_canon` chép các đường dẫn cố định từ master vào thư mục tạm, kiểm rc và nội dung, có thể dựng snapshot lease, dọn khi thoát. `_nap` dùng importlib, kiểm thêm giao diện riêng cho `bien_nhan_v2` và gọi `_die` khi lỗi. Chính một số **bên gọi** mới fetch, so remote, thậm chí kiểm endpoint và danh tính repo ở `_1174_resolve_snapshot`. `_verify_lease_ref` so ref lease. D2b đã nạp một module khác từ master có điều kiện [S, E]. Nên giữ cách cố định nguồn và kiểm giao diện. Không dùng nguyên `_canon` vì phụ thuộc các tệp khác và đường lỗi không đi qua miễn. D3 không phải điều kiện cấp quyền nạp, do ngay cả D3 đỏ D4 vẫn chạy [U].
- **Khi hai bản khác nhau.** Trên fixture có master khác code bộ thu bên ngoài nhưng ref khớp origin, kiểm ngoài qua, cổng bên trong đọc lại và báo `ma_thu`, kết quả ngoài là `DO/cong_do` [W]. Đừng cache toàn tiến trình theo tên nhánh. Nếu cần khẳng định cùng phiên bản, đối chiếu danh tính blob, cùng lease và cùng dữ liệu Git. Không suy ra master ở lúc fetch trùng SHA sự kiện [S, W].

### Nạp module, Git và thời hạn

Ở blob `38e8fe0…` [A], import mức module đều thuộc stdlib. Hai import PyYAML nằm trong hàm. Khi nạp với tên riêng, không cần `__file__`, không chạy nhánh CLI. Hook audit chỉ thấy mở đọc, không thấy mở ghi, đổi môi trường, tạo subprocess hay kết nối trong các sự kiện đã gắn. stdout/stderr rỗng, cwd, env và `sys.path` giữ nguyên [I]. Đây là quan sát trên blob hiện tại. Namespace riêng tránh ghi đè tên trong cổng, không hạn chế quyền của mã. Nguyên mẫu dùng `compile(..., dont_inherit=True)`, không bắt chung `BaseException` [Z]. Trường hợp module tuỳ ý tự in, treo hoặc thay đổi hợp đồng `.ma/.ly_do` **KHÔNG ĐO ĐƯỢC** cho mọi phiên bản tương lai. Chỉ cam kết với giao diện hiện hành và tập lỗi nạp dưới đây.

Trên Linux, nhánh thành công thêm một lần đọc module và bốn tiến trình Git của bộ thu, dùng tám lượt tạo tệp tạm. Git con của bộ thu mở session riêng. Cổng đóng WP không được trang trí `_1174_scoped`. Thử bọc riêng helper làm đổi môi trường của `_git_do`, không truyền cơ chế này sang `gate.git`. Cờ tắt replace của nguyên mẫu chỉ áp cho Git đọc **mã**. Git đọc **dữ liệu** vẫn nhận môi trường như bộ thu [G, S]. Không đổi hàm Git chung hoặc sửa toàn cục `os.environ` để tạo ấn tượng hai bên cách ly như nhau. Đặt điều kiện so sánh là không có biến chọn kho hoặc thay thế đối tượng làm lệch hai góc nhìn. Không thêm fetch trong D4.

Mỗi Git bộ thu có hạn 120 giây. Riêng bốn lần chờ đã có tổng ngân sách danh nghĩa 480 giây, vượt hạn 300 giây của `goi_cong`. Git nạp module qua `_git_do` mặc định có hạn riêng 300 giây. Bên ngoài còn `HAN_QUYET` 420 giây [G, I, S, E]. Không cộng các số này thành thời gian chạy thực. Mô phỏng một timeout trả `git_loi` [G]. Windows dùng `CREATE_NEW_PROCESS_GROUP` và `taskkill /T /F`, POSIX dùng session riêng và `killpg` [D, E]. Khi cổng cha bị hết giờ, không suy ra mọi hậu duệ thuộc nhóm của cha. **KHÔNG ĐO ĐƯỢC** việc dọn cây khi hết hạn lồng nhau, xung đột trên Windows và thời gian trên CI thật. Điều kiện xác minh là chạy M3 và kiểm tra còn tiến trình con sau thử timeout có kiểm soát.

### Dữ liệu và miễn

- [Y] so theo loại và giá trị đệ quy trên từng blob YAML phân biệt của cây `ops/leases` mà `_quet` đọc ở đầu ref. Có 1.495 mapping trùng nhau giữa hai bộ đọc và 99 blob cả hai bác. Đây không phải 1.495 lease hợp lệ. Hai nhóm ref có thể cùng chứa một blob. YAML lồng sâu tổng hợp cho `RecursionError` ở `_yaml_cay` nhưng `ValueError` ở `doc_yaml`. Cổng còn xử lý lỗi đọc trước D1 và bộ thu kiểm thêm Issue, revision, generation [Y, S, E]. Không mở rộng packet sang sửa parser. Môi trường đo khác phiên bản Python/PyYAML khai ở job [A, S].
- [W] cùng lease có lỗi kép và miễn đúng, cổng tay rc 0 kèm miễn, bộ thu rc 12 với `spec_ref_sai`, chưa gọi cổng. Với D1 hỏng, cả hai có thể rc 12 vì **khác lý do**. Workflow còn xét `mien_buoc: #N mo_lai_wp — …` và chế độ áp dụng riêng [D, S]. Giữ miễn D4 theo đề bài và nói rõ trong hướng dẫn rằng nó không miễn bước đọc đặc tả của workflow.

## 5. Tiêu chí nghiệm thu đề xuất

### N1 · Chốt đầu ra CLI

Kho Git tạm thật, Git SHA-1, D2b đọc module và provenance thật, M8 hợp lệ trừ thay đổi đã nêu. Dựng HEAD có **cùng đường dẫn, byte khác** so với commit ghim. Băm theo byte tại nguồn ghim. Không lấy lý do kỳ vọng bằng cách chạy chính helper ứng viên. Ghi các giá trị kỳ vọng một lần ở mã test. Không sinh thêm parser đối chiếu Markdown. Các ca và chuỗi cụ thể nằm ở `scratch/cases.py` trong `inputs`, `expected` và `check` [C, T].

| Nhóm | Đỏ khi quan sát khác kỳ vọng |
|---|---|
| Vắng / có khoá | `absent` và `pin` phải rc 0, đúng câu thành công với SHA và không có D4. `null` và chuỗi #1554 phải rc 12, đúng một lỗi `spec_ref_sai`. Vắng khoá vẫn đạt nếu thiếu cả blob bộ thu [C, X]. |
| Đối chiếu thật | `hash` và `required` cùng rc 12, cùng `spec_hash_lech` nhưng khác nguyên văn lý do. `oid` phải `KHÔNG ĐO ĐƯỢC: khong_doc_duoc_dac_ta`. `order` thiếu hash kèm ref sai phải báo hash trước. Mỗi ca chỉ một mục thiếu [C]. |
| Vị trí | `D1` chỉ lỗi D1. `D2`, `D3` vẫn báo D4 sau lỗi kia. `onlylease` chỉ D4 cũ. `double` in D4 lease rồi D4 spec_ref và kết luận `thiếu D4; D4`, rc 12 [C, X]. |
| Miễn | `owner` rc 0, hai dòng MIỄN theo thứ tự trên stderr, stdout chỉ liệt kê D4 một lần trong câu thành công. `anchor` và `author` giữ nguyên kết quả lỗi kép. `loadwaive` phải miễn được lỗi nạp [C]. |
| Nguồn và ngoại lệ | `source` bắt đúng `Do("ma_thu","tu blob")`, `kdd` đúng `test_kdd: detail`, `boom` chỉ nêu `loi_bat_ngo: RuntimeError`, không in thông điệp gốc. Đổi riêng ref theo dõi khi cả HEAD lẫn đĩa giữ bản thật cũng phải thấy `ma_thu` [C, U]. |
| Thiếu giao diện | `missing`, `syntax`, `exit`, `noncall` và bỏ lần lượt `Do`, `KhongDoDuoc`, `doc_dac_ta` đều rc 12, đúng một mục thiếu Q8. Chốt loại lỗi theo fixture. Không được âm thầm dùng cây làm việc [C]. |

So cặp danh sách stdout và stderr riêng, so toàn dòng gồm khoảng trắng, thứ tự, số lần. Nếu lọc thì giữ **mọi** dòng chứa D4 ở bất kỳ vị trí nào, cả dòng kết luận và cả dòng miễn thừa. Kiểm độc lập dòng kết luận duy nhất kể cả khi không có D4. Chỉ quy đổi kết thúc dòng nền. Bản thử so toàn bộ hai luồng trên Linux. Đối chứng lặp riêng dòng in MIỄN hay đảo hai dòng, giữ nguyên kết luận, cùng tập nhưng khác danh sách [X]. Không dùng tổng rc làm kết quả không điều kiện.

### N2 · Chốt chỗ nối

1. Chạy một lượt với bộ thu ghi dấu khi nạp và khi gọi, một lượt bọc hàm thật ghi dấu rồi chuyển tiếp. Đỏ nếu vắng khoá hoặc D1 sai vẫn đọc blob, nạp hay gọi. Ca còn lại đã nạp thành công phải gọi đúng một lần kể cả khi D2/D3, lease đỏ hoặc đã có miễn. Với lỗi nạp, không được gọi. Ca thành công có dấu dương để phát hiện giàn đo bị tắt [U, X].
2. Ghi sự kiện đọc đúng blob bằng trace Git có đối chứng dương, hoặc quan sát `_git_do` ở biên nạp. Ghi riêng tham số thật ở hàm thử. Đỏ khi sai root, bỏ trường phụ, sai kiểu giá trị, truyền nguồn phụ khác `None`, hay gọi trùng. Đối chiếu mapping theo kiểu và giá trị, không chỉ theo phép so xem hai giá trị có bằng nhau. Mẫu [C] dùng JSON cho fixture đơn giản, không dùng JSON để vận chuyển mọi lease trong sản phẩm [U].
3. Đọc diff để xác nhận uỷ quyền trực tiếp. Đỏ nếu có luật bản sao, nạp mã khác, tự tìm spec dự phòng, đổi bộ thu, `_spec_merge`, miễn hay hành vi D2b/D5. Đã đối chiếu các thân hàm ngoài mục tiêu [X]. Không yêu cầu D4 tái hiện từng lệnh, số lần băm hay ranh giới regex bên trong bộ thu.

### N3 · Phép thử đột biến hữu hạn

Đề xuất chốt **các phép dưới đây**, không sinh tích Descartes với từng giá trị lease. Reviewer tự áp dụng từng phép trên một bản sạch của cùng SHA ứng viên, chỉ tác động phần sản phẩm mới trong `packet_loop.py`. Mỗi phép có một ca đích và một chênh lệch cần thấy. Mỗi dòng là kết quả đã thử riêng ở [M, J], không phải ma trận mọi ca với mọi đột biến.

| ID | Thay đổi | Ca đích | Kết quả phân biệt [M, J] |
|---|---|---|---|
| M1 | Kiểm truthiness thay sự hiện diện | `null` | 12 → 0, mất lỗi |
| M2 | Dời kiểm vắng khoá sau đọc blob | `absent` | 0 → 0, chỉ số lần đọc tăng từ 0 lên 1 |
| M3 | Nạp từ tệp working tree | `source` | 12 → 0, mất dấu gọi và mã thử |
| M4 | Truyền chuỗi vào `h` | `source` | 12 → 12, chỉ khác đối số ghi được |
| M5 | Chỉ kiểm khi danh sách thiếu đang rỗng | `double` | 12 → 12, mất lỗi thứ hai |
| M6 | Thêm hai lần cùng mục thiếu | `owner` | 0 → 0, thừa dòng miễn trên stderr |
| M7 | Bỏ lý do của `Do` | `1554` | 12 → 12, sai stderr |
| M8 | Bỏ nhãn không đo được của `KhongDoDuoc` | `oid` | 12 → 12, sai stderr |
| M9 | In thông điệp ngoại lệ thay tên kiểu | `boom` | 12 → 12, sai stderr |
| M10 | Nuốt lỗi nạp, trả `None` | `missing` | 12 → 0, mất lỗi |

**Chấm từng phép.** Nền của đột biến là bản ứng viên nguyên vẹn phải xanh đúng ca. Mốc thay thế khớp đúng một chỗ, kiểm diff rồi chạy lại chính ID đó. Thiếu mốc, mất ca, lỗi dựng, bỏ qua, thiếu trace do giàn hỏng hay không khởi động được thì không đạt phép đo. rc ngoài `{0,12}` là CLI sập. Không tính các trường hợp này là giết. Chỉ nhận `GIET` khi chênh lệch hành vi dự kiến làm chính chốt của ca ném đúng kiểu và đúng ID, không có `CliSapDo` trong chuỗi nguyên nhân. Đỏ nếu đột biến sống hoặc chỉ có tín dụng giả. Nếu cấu trúc mã khác, chỉ đổi vị trí thực hiện phép cùng nghĩa và lưu diff. Không thể thực hiện thì ghi **KHÔNG ĐO ĐƯỢC** và lý do, không tính xanh.

**Đối chứng chấm.** Mở rộng nhánh `ChotB4` có sẵn cho tiền tố riêng. Cả lỗi dựng, `AttributeError` bọc thành assertion thường, tín hiệu sai ID, tín hiệu đúng ID nhưng có `CliSapDo` ẩn, rc 1 và rc 2 phải là `TIN_DUNG_GIA`. Đỏ nếu một ca được tính giết hoặc ca hành vi dương M7 không được tính. Bản sao harness đã phân biệt được các trường hợp này [J]. Nhánh mặc định có thể chấm assertion thường là `GIET` [D, F]. Không bao lỗi chung thành tín hiệu hành vi.

**Ranh giới review.** N3 chỉ ấn định nghĩa vụ tối thiểu về đột biến. Không đột biến bộ thu, mã cũ, thư viện Git/YAML hay parser của một bảng phụ trong N3. Một biến thể tự nghĩ thêm sống khi ứng viên vẫn đúng hợp đồng là quan sát ngoài bảng. Vẫn báo mọi phản chứng chạy được cho thấy chính ứng viên vi phạm hợp đồng, hồi quy, chấm sai, thiếu bằng chứng hoặc trái protocol, rồi quét cả lớp theo §8.3. Không lấy danh mục của executor làm trần review [E, D]. Cách này giới hạn cuộc tìm ranh giới thuần tuý mà không tuyên bố loại bỏ mọi finding tương lai.

### Hồi quy và điều kiện bàn giao

- So danh sách ID trước/sau, chạy đầy đủ suite nền và ứng viên trên cùng môi trường, gồm ca mới và hai ca mốc. Đỏ nếu mất ID cũ, không chạy ca mới, thêm ca đỏ hay mốc không còn duy nhất. Ruff F cùng phiên bản so đa tập `(code, tên tệp tương đối, message)` cả hai chiều. Đỏ nếu đa tập khác. Chốt đầu SHA mới nếu chuyển nền [E, F].
- Đối chiếu write set và numstat toàn diff, kể cả test. Theo ADR-0053, chỉ áp trần nâng khi dòng khai và mốc land đủ điều kiện. Không suy kích thước packet từ riêng helper [S, Z].
- M3 áp nhánh `required` ở thay đổi này. Cần Windows thật của chủ kho theo ADR, cùng lệnh dựng nền và ứng viên, đầy đủ ID, ca bắt buộc không skip, tập đỏ ứng viên là tập con tập đỏ nền. Ca đỏ trong write set để chủ kho quyết. Giữ Windows CI. M9 cần bằng chứng `full_mutant_audit` đúng SHA và các job thành công. Thiếu bằng chứng thì chưa đạt. N3 cục bộ không thay các phép này [S, D].

## 6. Nhật ký phép đo

Mọi giờ trong các bảng dưới đây thuộc **ngày 2026-12-27, UTC**. Dùng giờ kết thúc của mỗi phép đo làm mốc cho các số liệu dẫn cùng mã. Khoảng bắt đầu và kết thúc, lệnh đầy đủ, rc và output nằm ở `scratch/logs/<mã>.txt`. Trừ QA có lệnh riêng, lệnh chạy lại một phép là `python scratch/replay.py <mã>` từ thư mục chứa `w`. Lệnh con đúng như đã đo nằm ở `scratch/commands.json`. Dòng `rc` bên dưới là của lệnh con, kể cả khi lệnh chạy bộ thử trả 0 còn ca âm bên trong trả khác 0.

```bash
python scratch/replay.py > scratch/replay.log 2>&1
# Hoặc chỉ dựng và đo nhóm nguyên mẫu
python scratch/replay.py Y B C W U M J
```

`Y` lấy chuỗi #1554 từ lease thật. `B` sinh `scratch/bin/packet_loop.py` và chép launcher nền. `M` sinh các bản đổi đơn để `J` chấm lại. Trình chạy đặt `TMPDIR` và cache ruff trong scratch, tắt ghi pyc và Git optional locks. `fixture.py` tạo kho tạm bằng các đối tượng Git cục bộ, origin là chính kho tạm, không đi mạng. Các thử CLI dùng `--root`, `--bien-ban`, `--lease` và khi cần `--chu-kho-comment`. Phía bộ thu dùng readback tổng hợp hợp lệ, `--issue 1` và `--lease <OID>:ops/leases/l.yaml`, vì thế **không** đo chọn lease tự động hoặc thao tác mở lại Issue [T, W, E].

### Nền, lịch sử và luật

| Mã · UTC | Lệnh con hoặc thành phần chính | rc | Trích output |
|---|---|---:|---|
| A · 14:49:15 | `git -C w rev-parse HEAD HEAD^{tree} refs/remotes/origin/master`, `git -C w merge-base --is-ancestor 5663d06 cc8e782`, `git -C w diff --numstat 5ffa0ac 1c43b0b`, classifier | 0 | HEAD = master = `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`, tree `47ce347ce53ed3d2a2427c45a4c2bc23b5f40dc2`. `ancestor`. Nền H3 → master `2 12`, `108 51` ở hai tệp. H3 `38 0`, `313 0`. Gate `38e8fe04735b4d03a7ede7bdee63bb26f1ea89e8`. Python 3.13.18, Git 2.43.0, ruff 0.16.9, `linux 6.0.3 sensitive` (PyYAML). |
| R · 14:49:32 | `git -C w for-each-ref`, `git -C w branch -r --merged cc8e782` lọc `-6` | 0 | `9d33f29…`, `125de79…`, `58ee368…`, `none merged` (không đầu ref nào trong nhóm là tổ tiên của nền). |
| H · 14:50:15 | `python scratch/history.py` đọc verdict, JSON, đặc tả, script từ ref `-4`, `-5` | 0 | `appearances` hai lớp theo thứ tự độ phủ, quan sát là `3, 3` và `2, 3`. `N1 18`, `parser lines 201`. F01 “Tập ký tự của hash, OID và namespace”, F04 “Điểm giết khi lệnh hoặc fixture hỏng”, F09 “Script chỉ áp …”. |
| S · 14:50:15 | `python scratch/source.py` trích dòng có số ở cổng, bộ thu, workflow, ADR | 0 | `nguon = [m[2]]`, `dac_ta = doc_dac_ta…` trước `mien = thu_mien…`. `ref: ${{ github.sha }}`, `contents: read`, `issues: read`, job ghi `issues: write`. Python 3.12, PyYAML 6.0.5. M3 “required khi diff chạm … .claude/dev/**”, M9 “full_mutant_audit bắt buộc”. ADR-0069 “Lần xuất hiện thứ năm là dừng cứng”. |
| E · 14:54:23 | `python scratch/extra.py` | 0 | `_1174_scoped`, `canonical endpoint`, `current canonical ref`, `with _canon(root)`. Bộ thu `(CONG, LAUNCHER)`, `CREATE_NEW_PROCESS_GROUP`, `start_new_session`. §8.3 “không lấy danh sách Executor làm trần”. `-5` F08 “bỏ câu chờ chủ kho”. |
| D · 14:56:11 | `sed -n '476,480p' w/CLAUDE.md`, trích runner, hai ADR, bộ thu và `git -C w show` H3, `-5` | 0 | “neo cả **TÊN CA**”, `type(ex) is ChotB4`, `not _co_sap_do(ex)`. “E4 và E5 định nghĩa theo hậu quả”, `taskkill`, `mien_buoc: #N mo_lai_wp`, H3 `4376: m = re.fullmatch…`. |
| L · 14:56:34 | `git -C w log -1 --format='%h %s' refs/remotes/origin/ops/kiem-dong-wp-spec-ref-6-r3-g1-lease` và bảng kế thừa `-5` | 0 | `9d33f29 ops: rút hạn lease … (#1985 dừng cứng, chủ kho chọn A)`. `baseline-population-evidence` kế thừa 2, sau lượt đầu 3. |
| N · 14:56:40 | `git -C w show` lease `-6`, `git -C w for-each-ref`, tiêu đề commit review | 0 | `packet_issue: 1985`, `revision: 3`, `generation: 1`, `lease_until: '2026-12-27T13:32:00Z'`. `125de79 … dung cung lop acceptance-observation`. Có `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-7-spec-r1`. |
| V · 14:56:47 | Đếm theo cặp loại và lượt trong JSON `verdict_lop` của hai ref `-6` bằng `python scratch/replay.py V` | 0 | `dac_ta-1`, `dac_ta-2` yêu cầu sửa, `dac_ta-3 approve []`, `ma-1` yêu cầu sửa. `Counter({'acceptance-observation': 3})`. Cộng mức kế thừa từ [H, S] thành 5. |

### Đọc lease, nạp và thực thi

| Mã · UTC | Lệnh | rc | Trích output |
|---|---|---:|---|
| Y · 14:49:43 | `python scratch/leases.py` | 0 | `refs 1723 trees with leases 1676 blobs 1594`. `ref: 902, no_ref: 593, err-err: 99`, không có `diff` hay lỗi một phía. Origin 575 blob riêng, tag 1349. Ví dụ origin `056f1890…`, tag `00093851…`. Tag `luu-tru/ops/wp1554-spec`, blob `2378c1aedc14d83732b4f0bf93712fe7b63152b5` → `DO spec_ref_sai`. `deep ('err', 'RecursionError') ('err', 'ValueError')`. |
| I · 14:54:23 | `python -I -B scratch/load.py` | 0 | `bytes 46195`, `nonstd set()`, `nested imports [(168, 'yaml'), (633, 'yaml')]`, `no __file__ OK, ms 39.1`, `audit Counter({'open_read': 98})`, `stdout/err '' '' same cwd/env/path True True True yaml imported False`. |
| G · 14:54:47 | `python scratch/runtime.py` | 0 | `plain False cmd decorated False`. Đọc mã `noreplace True`. `check-ref-format`, `cat-file -t`, `ls-tree`, `cat-file blob` đều `noreplace False newsession True env_set False`. `tmp 8`. Cả hai bộ đối số phụ cho cùng lời gọi blob, OID vắng không thử lại, ref sai `calls []`. `mock timeout KHONG_DO_DUOC git_loi`. |
| P · 14:56:27 | `python scratch/child.py` | 0 | `partial lines 23 worker + 5 wrapper`, `['ok']`, `['do', 'spec_ref_sai', …]`, `ms median over 7 107.3`. |
| U · 14:56:01 | `python scratch/edges.py` | 0 | `fixture ref rc=0`, HEAD và đĩa `38e8fe0…`, ref `f90030b…`. `D4 12 … ma_thu: tu blob events 2`, `collector 10 ref_lech`. `absent git 12 … gate_reads 0`, `pin git 17 … gate_reads 1`, `D1 git 0`. `json transfer binary TypeError`. |

Trung vị ở [G], UTC 14:54:47, đơn vị ms trên kho nhỏ, đo tuần tự bằng `perf_counter`. Hàm trực tiếp 12,5 và helper 26,0 trên 9 lượt mỗi loại. CLI tay nền 376,7 và nguyên mẫu 406,2 trên 5 lượt mỗi loại. CLI bộ thu gọi cả cổng mới 555,8 trên 3 lượt. Chưa ngoại suy sang kho thật hay Windows.

### Nguyên mẫu, kết quả và đối chứng

| Mã · UTC | Lệnh | rc | Trích output |
|---|---|---:|---|
| B · 14:50:52 | `python scratch/build.py && git diff --no-index --numstat w/.claude/dev/packet_loop.py scratch/bin/packet_loop.py` | 1 | Dựng thành công `built helper + call 28 2`, diff `30 0 …/packet_loop.py`. rc 1 của `--no-index` báo có khác biệt. |
| T · 14:51:28 | `python scratch/fixture.py` | 0 | `HEAD d611c82… pin fe848c4…`, `D2b ĐẠT …`, `ĐÓNG ĐƯỢC WP P`, `quyet_dinh: DAT`, `gate_rc: 0`. |
| C · 14:52:40 | `python scratch/cases.py` | 0 | `cases 27`, tất cả `ok`. `absent 0`, `null 12`, `pin 0`, `1554 12`, `double 12 … thiếu D4; D4`, `owner 0`, `anchor 12`, `author 12`, `source 12 … ma_thu: tu blob`, `boom 12 … loi_bat_ngo: RuntimeError`, `loadwaive 0`. |
| W · 14:53:06 | `python scratch/compare.py` | 0 | `cc8e782 1554 0 ĐÓNG ĐƯỢC WP P`. `inject RuntimeError 1 KHONG_DO_DUOC loi_bat_ngo ngoại lệ bất ngờ: RuntimeError`, `inject KhongDoDuoc 1 KHONG_DO_DUOC test_kdd detail`, `inject Do 1 DO ma_thu tu blob`. `CLI only local args 2 đối số sai: thiếu cờ --issue --readback`. Bảng đối chiếu bên dưới. |
| M · 14:53:38 | `python scratch/mutate.py` | 0 | `targeted only 10 killed 2 crash controls`. Mỗi phép `anchor 1`. `M2 … delta ['reads']`, `M4 … delta ['events']`, `RC2 … NO CREDIT`, `RC1 … NO CREDIT`. Chi tiết §5. |
| F · 14:53:46 | `python scratch/regress.py` | 0 | H3 `r1187_ref_abbreviated: mốc khớp 2 chỗ (đòi 1)`. Nền và nguyên mẫu `pass` cả hai ca mốc. `ruff rc 1 total 16` mỗi bên, `delta Counter() Counter()`. `AssertionError GIET`, `CliSapDo TIN_DUNG_GIA`. |
| J · 14:55:37 | `python scratch/grade.py` | 0 | `setup`, `wrap`, `wrong`, `chain`, `RC1`, `RC2` đều `TIN_DUNG_GIA`. Mỗi ca đích xanh trước sửa, cả 10 kết quả sau sửa `GIET` bằng `ChotB4` đúng ID. `anchor check` trả `None` ở cả hai ID. |
| X · 14:58:29 | `python scratch/controls.py` | 0 | `missing absent 0`, `missing D1 12`. `dup` và `rev` đều `same set True same list False`. Các thân hàm so sánh `unchanged True`. `exec 12 … (RuntimeError)`, `wrong_class 12 … (TypeError)`. `pass-through absent 0 0`, `D1 12 0`, `pin 0 1`, `owner 0 1` (rc rồi số lần gọi). |
| Z · 14:59:46 | `git -C w status --porcelain=v1`, `git -C w diff --exit-code` trên write set, `sha256sum scratch/bin/packet_loop{,_test}.py`, numstat bản sửa runner | 0 | Status và diff rỗng, HEAD/tree như [A]. SHA-256 bản sản phẩm thử `54cf18e60ed2b84e2c8c5f8806649d51f87d9dbe8d7e8b59ae36a20a1c373c36`. Runner `1 1`, chỉ đổi nhận diện tiền tố, test được đăng ký từ script ngoài. |
| QA · 15:03:06 | `TMPDIR="$PWD/scratch/tmp" GIT_OPTIONAL_LOCKS=0 python -B scratch/verify.py` sau lần chạy lại lưu ở `scratch/replay.log` | 0 | `D5 fixture False`, `OK sections 1-7, Q1-Q10, M1-M10, tables, UTC/rc, replay 23 commands, hash, w clean`. |

**Đối chiếu cùng dữ liệu [W], 14:53:06 UTC.** Cột cuối là rc cổng tay do bộ thu gọi lại. Dấu “—” nghĩa là chưa tới bước gọi. `source` là ca cố ý để bộ thu ngoài giữ bản thật và master trong kho thử mang bản đánh dấu.

| Ca | rc tay | rc bộ thu | Kết luận bộ thu và mã lý do | rc cổng bên trong |
|---|---:|---:|---|---:|
| `1554` | 12 | 12 | DO · spec_ref_sai | — |
| `pin` | 0 | 0 | DAT | 0 |
| `oid` | 12 | 10 | KHONG_DO_DUOC · khong_doc_duoc_dac_ta | — |
| `hash` | 12 | 12 | DO · spec_hash_lech | — |
| `owner` | 0 | 12 | DO · spec_ref_sai | — |
| `absent` | 0 | 12 | DO · spec_hash_lech | — |
| `D1` | 12 | 12 | DO · spec_ref_sai | — |
| `source` | 12 | 12 | DO · cong_do, bên trong có `D4 spec_ref: ma_thu: tu blob` | 12 |

**Giới hạn.** Chỉ thay chuỗi ref #1554 trên fixture cho so sánh CLI. Phép [Y] mới đọc nguyên lease lưu trữ. D5 ở fixture đi theo nhánh chưa áp dụng, không kiểm biên nhận dọn rác [QA]. F đo ruff trên helper với tệp test nền, J thử riêng nhánh runner. Các log nhập harness có `SyntaxWarning` sẵn ở `packet_loop_test.py` dòng 3851 [F, J]. Không suy ra kích thước hay ruff của bản tích hợp đầy đủ từ các phép trên. **KHÔNG ĐO ĐƯỢC** M3, M9, toàn suite trên cặp SHA nền và ứng viên hay CI từ thí nghiệm này vì không có SHA sản phẩm mới, máy Windows và run CI được giao. Đây là các việc chưa chạy, không đánh dấu đạt.

## 7. Câu hỏi mở cần chủ kho quyết

Không có câu hỏi bắt buộc để kết thúc tham vấn. Theo Q7–Q9 của đề, tôi chọn so **kết quả đọc đặc tả trước miễn**. Có một quyết định về phạm vi nếu chủ kho thực sự yêu cầu dự báo kết quả cuối của workflow.

**Có bắt buộc cổng tay vẫn chặn đóng WP khi chủ kho đã miễn D4 nhưng `doc_dac_ta` bác lease không?** Khuyến nghị giữ miễn tay ở packet này và ghi rõ giới hạn. Ca `owner` ở [W] cho thấy không thể vừa hứa đồng nhất kết quả cuối vừa giữ nguyên hai hành vi miễn. Đổi hiệu lực miễn hoặc thứ tự ở workflow cần quyết định về thẩm quyền và phạm vi, vượt lựa chọn kỹ thuật trong write set. Chỉ đặt vấn đề này nếu phải đổi mục tiêu, theo E3/E5 của [S, D].

Phiên điều phối cần đối chiếu tình trạng Issue và packet kế nhiệm trước khi giao việc thật. Không mở lại `-6`, không tự gán việc cho `-7` chỉ từ tên ref [L, N, V]. Trạng thái hiện hành trên máy chủ **KHÔNG ĐO ĐƯỢC** do giới hạn ngoại tuyến.
