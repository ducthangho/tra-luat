verdict: changes_requested
reviewed_sha: 6969083a31ecb468e2b23edb2a66f3b357fe2ae8
spec_sha256: 16b37522c4ea032a84db0bb4608675831ebb116f6a3779c926d6fb63a5ad9c74

# Review đặc tả wp1929 r4, lượt 4

Đối tượng là [wp1929-r4.md](cay-kho/ops/specs/wp1929-r4.md), tree của HEAD `f7e69c7d728c22e90f9bc5e75978ed8d251ab32c`. Reviewer độc lập OpenAI Codex, GPT-6, Codex API có shell cục bộ, transport máy, chạy offline. Bản sao rời neo nền lịch sử `93ada135f6b702c21e6f30efd1395b044def4b2a`. Bản thử áp từ `ban-thu-r4.patch`, tree `969f3241e0b7b196d35a74ccac50741bfcd3e41a`, chỉ dùng làm bằng chứng. Trong báo cáo, **B thử** là nền lịch sử, **bản thử** là cây đã áp patch. B lúc cấp lease và ứng viên T thuộc mốc thi công. Thao tác thật trong phép dựng chỉ dùng kho Git bare cục bộ và API giả.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đọc [lượt 1](cay-kho/ops/specs/wp1929/review/dac-ta-1/VERDICT.md), [lượt 2](cay-kho/ops/specs/wp1929/review/dac-ta-2/VERDICT.md) và [lượt 3](cay-kho/ops/specs/wp1929/review/dac-ta-3/VERDICT.md). Các lệnh dựng chạy từ gốc sandbox, với `GIT_ALLOW_PROTOCOL=file` và `TMPDIR` đặt vào thư mục con riêng dưới `review-r4/tmp/`.

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | **ĐÃ VÁ THẬT** | `python3 -B review-r4/mutants.py` cho S3 sai đuôi SHA cùng 7 ký tự đầu chết ở y01, y03, y04 với `[kho]`, `[hong '']`, `[sha]`. Đột biến đọc tuổi theo ref chết ở y04 với `[sha] … ('da_lam', None, False)`. y04 gốc rc 0 trên bản thử, mã nền rc 3. Dòng 54 neo ngày vào SHA mà lượt dùng, dòng 74 đòi so đủ 40 ký tự. Cửa sổ H1 đứng riêng ở đối chiếu F10. |
| F04 | **VÁ HỜ** | `python3 -B review-r4/mutants.py` cho `DAU 24 / 24`; đột biến rc 3 vẫn sinh biên nhận chết ở `[ca lenh] rc=3 biên nhận=True`. N7 chỉ bỏ thứ tự theo tuổi khi chạy khô có trần vẫn `SONG_SOT` ở cả y01 và H4. |
| F05 | **VÁ SINH LỖI MỚI** | `python3 -B review-r4/evidence.py` cho N5 `THIEU MAU`, N6 nhánh ngày 0 bị xoá và tag mới thiếu mục nhánh đều `DO`. R4 cũng cho S6 `DAT` nếu bỏ một mục mới (còn 139) hoặc thêm tên nhánh không có thật (thành 141). Phép kiểm hai chiều của r3 từng cho hai phản chứng này ĐỎ. R4 đã gỡ yêu cầu so trạng thái D5 giữa hai lượt có thể lệch đầu vào. |
| F10 | **ĐÃ VÁ THẬT** | `python3 -B review-r4/meta.py` xác nhận đúng byte của `dung_guong`, `TienDo`, `lenh_pr`, `lenh_may` giữa B thử và patch. `python3 -B review-r4/probe.py drift pr may failure` cho cả hai bản `H1 … 4 loi True True True` (SHA mục và tag là SHA cũ, remote còn SHA mới), N1 PR vẫn `open`, N2 clone ngoài packet còn, N3 `pr/may` rc 0 có biên nhận. Do đó xử lý F10 bằng đường thu hẹp của Q3 có căn cứ. |

## BẢNG LỚP

| class_slug | Finding IDs | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| `tuoi-khong-neo-sha` | F01 (lượt 1–3) | đóng | — | Đọc ngày theo SHA đã dùng cho nhánh, so toàn bộ OID trong chốt giữ. | S3 đổi hậu tố ở y01/y03/y04; y04 dịch ref sau `TienDo`. Kiểm ràng buộc chứng cứ R ở lớp F05. |
| `nghiem-thu-khong-phu-tung-chot` | F04 | mở | P2 | Chốt thứ tự, trạng thái và hậu điều kiện trên mỗi đường có nghĩa vụ riêng. | 24 đột biến khai báo đúng dấu, N7 còn sống. Ca nhắm đích chạy trên bản thử. |
| `chay-kho-khong-co-bien-ghi-ro` | F05 | mở | P2 | Neo bằng chứng vào đầu vào đúng lượt, so đủ nhánh/tag và đọc đúng artifact của từng lần chạy. | S6, S7, N5/N6, M3–M6, M8. Dùng biên nhận thật lưu sẵn và biên nhận sửa trong bộ nhớ. A5 thật chưa đo. |
| `anh-chup-h1-doi-nghia-lenh-dung-chung` | F10 (lượt 3) | đóng | — | Giới hạn thay đổi vào đường tuổi của `nhanh` và chuyển cửa sổ H1 sang packet kế nhiệm. | So byte, tái hiện H1 và N1–N3 với máy chủ bare. Chưa đo tần suất cửa sổ H1 trên lịch thật. |
| `ngay-hong-lam-sap-xep-dung-ca-luot` | F11 | mở | P2 | Xử lý ngày xếp thứ tự rỗng ở đường có trần, vẫn giữ khoá xếp của nhánh có ngày hợp lệ. | M1 thiếu hẳn dòng committer, cả chạy khô và làm thật có trần. Fixture Git 2.43.0, chưa biết kho thật có dạng đối tượng này hay không. |

Còn **3 P2**, 0 P0, P1, P3. Đóng 2/4 lớp cũ; chuỗi hội tụ ghi được là 3/8, 3/6, 2/4. Hai lớp F04 và F05 xuất hiện lần thứ tư trong chuỗi đặc tả. ADR-0069 Q4/Q6 đòi một mục sổ mới cho từng lớp, neo đúng lượt 4 nếu tiếp tục. Mục sổ lượt 3 đã được người soạn viện dẫn. Lần thứ năm là dừng cứng và tách; tổng số lần xuyên mọi loại review chưa xác minh offline.

## FINDING chi tiết

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

Sửa G5 và G6 dòng 56–57, hàng `[kho tran]` dòng 79 và A1 dòng 92. G5 giữ thứ tự duyệt. Hàng `[kho tran]` chỉ đòi kết quả giữ và đột biến bỏ chốt tuổi. Đột biến N7 thêm `tuoi.clear()` trước vòng sắp xếp riêng khi `--toi-da` và chạy khô. Nó giữ nguyên byte của dòng sắp xếp, sống ở y01 lẫn H4, và lọt vế 0 dòng xoá của A4. Phép dựng `python3 -B review-r4/probe.py order` cho bản thử và đột biến cùng rc 0. Bản thử ghi `['ops/z-som', 'ops/a-muon']`; đột biến ghi `['ops/a-muon', 'ops/z-som']`. Biên nhận khô liệt kê ứng viên cũ theo thứ tự khác với thứ tự lịch làm thật cho cùng đầu vào. Người vận hành có thể dùng biên nhận khô để duyệt sai thứ tự xử lý.

Trong ca có trần, buộc ít nhất hai nhánh cũ có thứ tự theo tên ngược thứ tự ngày, kiểm thứ tự các mục `nhanh` trong biên nhận, giết đột biến bỏ khoá tuổi riêng ở đường khô. So thứ tự xếp theo tên khi không trần và theo ngày khi có trần trong các ca ứng với từng chế độ. H4 tiếp tục đo nhánh thực sự được xoá. Giữ y05 và phép thử vắng tệp biên nhận, N9 tiếp tục canh tag chỉ xuất hiện trong biên nhận.

### F05 · P2 · `chay-kho-khong-co-bien-ghi-ro`

Sửa luật R và A3 dòng 94–99, A5 dòng 108–112. R chỉ phân loại mục có mặt và đọc ngày của giá trị do chính biên nhận ghi. R xanh dù bỏ hẳn một nhánh trẻ khỏi biên nhận, dù thêm một tên giả cùng SHA hợp lệ, hoặc dù biên nhận có `luu-tru/<nhánh trẻ>` trỏ vào SHA cũ. Dòng 99 giới hạn kết luận về D5, nhưng vẫn cho phép gọi A3 đạt với biên nhận không bao phủ lượt quét. Một đường lỗi bỏ mục nhánh và mục tag sau thao tác có thể làm bằng chứng A5 xanh dù nhánh trẻ đã bị xoá hoặc tag đã sinh. R cũng nhận được ngày từ OID viết tắt nếu Git phân giải duy nhất. Ghi `da_lam` cho một nhánh cũ và giữ đúng một nhánh trẻ khác đã đủ cho hai vế A5 khi nhánh bị bỏ vắng cả hai loại mục.

Dòng 109 xếp bước thất bại theo nguyên nhân của bước ghép `nhanh` và `pr`. Nếu `nhanh` có biên nhận chứa vi phạm đã đo được nhưng `pr` sau đó thất bại vì lỗi khác, nhánh xử lý này có thể bỏ kết quả R ĐỎ mà dòng 111 yêu cầu báo. M8 dựng hai attempt cùng run ID và SHA; workflow đặt `run_attempt` ngay trong tên artifact, còn báo cáo A5 chỉ đòi run ID và SHA. Báo cáo có thể thiếu bằng chứng để truy lại đúng attempt.

Lấy tập tên và SHA đầy đủ tại điểm đường `nhanh` dùng trước khi ra quyết định, làm bằng chứng riêng cùng lượt. Giữ phạm vi bao phủ đúng các nhánh ứng viên và ghi rõ cách biểu diễn nhánh có lỗi tag. Kiểm tập tên/SHA và số mục cho từng nhánh, SHA đủ độ dài, và cấm mọi tag theo tên nhánh được bảo vệ đồng thời giữ phép so ngày độc lập của mục tag. Có thể dùng log hoặc chứng cứ chạy kèm hiện có trong ba đường dẫn khai báo; đặc tả cần chọn cơ chế đủ dùng được với artifact lịch. Xếp thiếu đầu vào hoặc thiếu object là chưa đo được khi chưa có vi phạm xác định. Với A5, lưu `run_id`, `run_attempt` và định danh artifact cùng attempt với log, áp R lên biên nhận cùng lượt khi có và giữ kết quả ĐỎ đã chứng minh ngay cả khi bước ghép thất bại. Phân loại riêng lỗi thực thi và thiếu bằng chứng. Giữ nguyên quy tắc hai mẫu mới/cũ và việc chỉ so D5 khi có bằng chứng đầu vào tương đương. Thử lại S6, N5/N6, M3–M6 và M8. Báo vi phạm đã xác minh cùng bằng chứng của lần chạy cụ thể.

### F11 · P2 · `ngay-hong-lam-sap-xep-dung-ca-luot`

Sửa G4–G5 dòng 55–56, vế A4 dòng 103 và bổ sung hàng G4/G5 trong A1. G4 đòi rằng ngày rỗng chỉ giữ nhánh đó và các nhánh khác vẫn xét. G5 giữ đoạn xếp thứ tự hiện có, trong đó đường có trần ép `int(t)` từ `for-each-ref --format=%(committerdate:unix)` trước khi gọi chốt mới. Commit thiếu hẳn dòng `committer` push được vào remote bare của fixture. Cùng SHA ấy cho `rev-list --timestamp → 0` và `for-each-ref → rỗng`. Chạy khô không trần ghi `khong_do_duoc/D6.tuoi` cho nhánh hỏng và `se_lam` cho nhánh cũ. Có trần, cả khô và thật đều rc 1, `ValueError: invalid literal for int() with base 10: ''`, thiếu biên nhận, nhánh cũ chưa tới lượt. Chạy thật theo workflow Ubuntu luôn có `--toi-da`. Việc bê nguyên cách đọc thứ tự từ nền dẫn thẳng tới kết quả trái G4.

Giữ khoá thứ tự ngày rồi tên với ngày hợp lệ. Cho phép chuẩn hoá đầu vào ngày xếp lịch bị rỗng hoặc hỏng và quy định vị trí ổn định của mục không đo được. Vế cấm sửa dòng cần nói rõ khoản được phép trong `lenh_nhanh` nếu cách cài đặt đòi sửa dòng hiện có. Dựng commit thật thiếu dòng, chạy cả khô và thật có trần, kiểm nhánh lỗi giữ đúng mã/SHA, nhánh cũ vẫn xử lý và tag đúng phạm vi. Đột biến quay lại ép `int('')` phải chết ở chốt dành riêng. Phân biệt dữ liệu ngày của một commit với lỗi toàn lệnh đọc ngày của S4.

## ĐỐI CHIẾU MỤC TIÊU VÀ LUẬT

| Mục | Phép quét và kết quả |
|---|---|
| G1, ADR-0070 | G1 sửa đúng D6(a) và nối lại D6(b). Blob cố định kiểm trọn tệp; đối chứng B, đổi 8 ngày, đổi dẫn D7 đều đỏ. D3/D4 theo packet được y02 đo khô/thật, D7 `pr` và D8 `may` giữ đúng byte với nền. |
| G2 | y01 đo ngưỡng 1 giây, đúng mốc, author khác committer, nhánh gộp, tương lai, khô/thật có và không có trần. y04 dịch ref sau lúc đọc tên/SHA. Dùng đúng SHA và không tag trong ca giữ đã đo. H1 từ trước G2 được khoanh trong phần ngoài phạm vi. |
| G4 | y03 đo ngày 0, rỗng, chữ, không tag và đi tiếp. y05 đo lỗi cả lệnh đọc ngày, rc 3 và vắng biên nhận ở cả hai chế độ. Đường đọc ngày xếp thứ tự trước chốt chưa phủ trường hợp thiếu cả dòng committer, F11. |
| G5 | y01, y03 và H4 kiểm chốt trước trần, nhánh giữ không chiếm lượt, nhánh cũ được làm. N7 đổi thứ tự riêng ở đường khô có trần vẫn sống, F04. |
| G6 | AST giữ nguyên 84 đột biến chính và 2 tự kiểm cũ; chỉ H4 thay trong 68 thân ca cũ. Helper ghi đè ngày committer/author và fixture mới ghim `luc_utc`. Hai môi trường chạy đủ. Điểm hở ca và đột biến ghi ở F04/F11. |
| A1 | Tổng 73 ca, 108 đột biến chính và 2 tự kiểm đều đạt. 24/24 đột biến mới ra đúng dấu đích. N7 chứng minh vế thứ tự khô chưa có răng. |
| A2 | y02 xanh trên nền, y01/y03/y04/y05 rc 3 đúng thứ tự dấu `[kho]`, `[hong`, `[sha]`, `[ca lenh]`. Đối chứng không có lỗi dựng kho rc 4. H4 xanh hai phía. |
| A3/R | Biên nhận đã lưu cho bản thử ĐẠT và B thử ĐỎ. Mốc lấy theo từng `luc_utc`; cần chứng cứ đầu vào và danh tính đích để ngăn xanh giả, F05. Thiếu mẫu cũ, ngày 0 và mục tag riêng đã có quy tắc. |
| A4 | Đúng ba đường dẫn, 0 dòng xoá ở mã và blob ADR khớp. Kiểm thân ca/đột biến cũ, hai môi trường, `adr-song`, `doctrine-scan` và Ruff đều đo được trên bản thử. Selftest cục bộ ghi ở bảng đo. CI, exact T và full audit ở mốc thi công. |
| A5 | Người đo, thời điểm, workflow, blob, mode và bước thành công đã ghi. Khô hay thiếu một lần xoá thật là chưa đo. Mô hình bằng chứng còn cần đúng attempt, độ phủ và ưu tiên vi phạm đã biết, F05. A5 thực thuộc sau land. |

- **L1/L5.** Số nhánh ngoài mặc định, số mục `se_lam`, số ca và số đột biến có đơn vị. Hai biên nhận cùng `luc_utc=2026-12-26T08:07:29Z`; từng số hạng đã kiểm lại riêng. Số người giữ và PR lúc 07:07Z cần đọc lại ở mốc cấp lease. Kích thước có mốc đo và neo diff.
- **L2.** G1 chiếu vào ADR-0070, G2/G4/G5 vào `ops/don_rac.py`, G6 vào `ops/don_rac_test.py`. Lỗ hổng chứng cứ ở A3/A5 cần đặc tả rõ nơi lấy bằng chứng hiện hành hoặc cách lấy từ hai tệp Python đã khai. Các ca và sửa cách đọc dữ liệu ngày nằm trong write set. Tách G3 tránh phải đổi giao ước dùng chung của D7/D8.
- **L3/L6.** A1 có vế dương và đối chứng đích; A2 cho màu cần thiết với nền. A4 so toàn blob ADR, không phụ thuộc khớp tiền tố hay cách nối dòng. Quy tắc đếm chuỗi gộp và số viết bằng chữ không áp vào phép so OID, trạng thái và đếm fixture. Dấu chốt là tiền tố có chủ đích, đối chiếu từng đột biến. Các phản chứng F04/F05/F11 cho thấy lớp điều kiện còn thiếu. A5 đã giao người đo và readback sau land.
- **L4, ADR-0068/0069.** Mục `hinh_dang_ke_thua` hợp với dữ kiện packet này chưa tách từ packet bị dừng; số lần xuất hiện của các lớp trong chính wp1929 nằm ở biên nhận Q5. Dòng khai Q1 khớp. So danh sách G ở r3/r4 xác nhận bỏ một mục và không đưa thêm mục. Q3 không mở revision 5. Nếu còn lượt hợp lệ của revision 4, áp đủ Q2–Q4 và §12 trước lượt tiếp; nếu hết trục cần dùng hoặc có dừng cứng, tách theo Q3. Phần H1 đã bỏ thuộc packet kế nhiệm.
- **L7, ADR-0067.** Mục `luat_dung` dẫn điểm dừng đang có, không đặt ngân sách mềm. Điều kiện E4/E5 phù hợp D9 trong phạm vi thao tác D5. B thử có allowlist `("ducthangho",)` cho cấp lease và K6 còn đòi dòng owner neo H khi ra `unknown`; cổng được đọc lại đúng lúc. Dòng 111 là thông báo sự cố và chưa khai mã E dù câu chữ L7 cũng bao gồm thông báo. Khi xử lý lại A5, dẫn E3 nếu có bằng chứng trái chỉ đạo của chủ kho, ghi bằng chứng ở Issue theo thủ tục hiện hành trong các tình huống còn lại. Hai mục sổ và căn cứ quyền ở Mission là dữ kiện ngoài phép đo offline.

## BẢNG SĂN

Các script nằm trong `review-r4/`. `probe.py` dùng Git thật và API giả; `evidence.py` áp từng vế R độc lập với script người soạn rồi dựng phản chứng từ biên nhận. M1, M3–M5, M7–M9 là các hướng mới tách khỏi phản chứng đã có. Các dòng S/N giữ số của lượt 3.

| Hướng | Giả thuyết | Lệnh | Output thật cắt gọn | Kết luận |
|---|---|---|---|---|
| S3 | Biên nhận giữ có SHA sai từ ký tự thứ 8 vẫn qua. | `python3 -B review-r4/mutants.py` | y01 `GIET [kho] … False`; y03 `GIET [hong ''] … False`; y04 `GIET [sha] … False`. | **KHÔNG PHẢI LỖI** trên chốt mới. |
| S4 | Lỗi cả lệnh vẫn sinh tệp biên nhận. | `python3 -B review-r4/probe.py failure`; `python3 -B review-r4/mutants.py` | B thử `nhanh 0 True`; bản thử `nhanh 3 False True True True`; đột biến bị giết `[ca lenh] rc=3 biên nhận=True`. | **KHÔNG PHẢI LỖI** trên chốt mới. |
| S6 | R nhận nhầm tập mục thiếu/thừa hoặc trôi lý do D5. | `python3 -B review-r4/evidence.py` | `omit one young DAT`, `extra nonexistent name same young sha DAT`, `old PR drift DAT`. | **LỖI** độ phủ F05. Trôi PR riêng không đổi kết quả của tiêu chí giữ theo tuổi. |
| S7 | Bước ghép thất bại vẫn có thể được ghi đạt. | `python3 -B review-r4/probe.py workflow` | `S7 4 calls ['nhanh'] A5 chua_do/DO no_dat`. | **KHÔNG PHẢI LỖI** đối với việc chặn đạt khi bước thất bại. M8 đánh giá trường hợp có vi phạm xác định. |
| N1 | PR vừa tiến tới SHA chưa hợp nhất bị đóng khi trang liệt kê trả SHA cũ. | `python3 -B review-r4/probe.py pr` | B thử và bản thử `0 ('khong_do_duoc', None) open`, một commit chưa gộp. | **KHÔNG PHẢI LỖI** r4. |
| N2 | Clone ngoài packet lọt do SHA chung với ảnh H1 cũ. | `python3 -B review-r4/probe.py may` | B thử và bản thử `0 None True`. | **KHÔNG PHẢI LỖI** r4. |
| N3 | Truy vấn ngày lỗi dừng `pr/may`. | `python3 -B review-r4/probe.py failure` | B thử và bản thử `pr 0 True False …`, `may 0 True False …`. Chỉ `nhanh` bản thử nhận lỗi tiêm. | **KHÔNG PHẢI LỖI** r4. |
| N5 | R đạt khi nhóm cũ rỗng. | `python3 -B review-r4/evidence.py` | `no old THIEU MAU` với một nhánh mới. | **KHÔNG PHẢI LỖI**. |
| N6 | R cho qua mục xoá ngày 0 hoặc tag mới thiếu mục nhánh. | `python3 -B review-r4/evidence.py` | `git_date 0`; `undecodable branch deleted DO`; `undecodable tag no branch DO`; `young tag no branch item DO`; `undecodable branch protected DAT`. | **KHÔNG PHẢI LỖI** với dữ liệu ngày đã biết và cặp tên/SHA đúng. M3 đổi riêng quan hệ tên đích/SHA. |
| N7 | Bỏ thứ tự khi khô có trần qua được các chốt. | `python3 -B review-r4/mutants.py` | `N7 y01 SONG_SOT`, `N7 h4 SONG_SOT`. `probe.py order` cho thứ tự hai mục cũ đảo, rc 0 hai bản. | **LỖI** F04. |
| N9 | Tag giả chỉ ghi ở biên nhận của nhánh ngày hỏng lọt chốt. | `python3 -B review-r4/mutants.py` | `N9 y03 GIET … [tag] ops/a-hong`. | **KHÔNG PHẢI LỖI**. |
| M1 · Thiếu hẳn committer | Hai lệnh Git biểu diễn ngày hỏng khác nhau, chốt tuổi không kịp chạy. | `python3 -B review-r4/probe.py dates` | `dates None rev 0 fmt [] rc 1 ValueError … cu_con True`; `no-cap rc 0 … old ('se_lam', None)`; `dry-cap rc 1`. | **LỖI** F11. |
| M3 · Đích tag và SHA khác nhóm | Tên tag của nhánh trẻ vẫn được chấp nhận nếu SHA đích cũ. | `python3 -B review-r4/evidence.py` | `young target tag old SHA DAT`, một nhánh mới, một nhánh cũ, một tag cũ theo SHA. | **LỖI** F05. |
| M4 · Thiếu object cùng lúc với vi phạm xác định | Phép đọc theo lô làm mất màu ĐỎ khi một mục khác thiếu object. | `python3 -B review-r4/evidence.py` | R theo câu chữ `DO`; script người soạn rc 1 `AssertionError: fatal: bad object eeee…`. | **LỖI** ở script minh chứng. Câu chữ R cho ĐỎ trước thiếu mẫu. Hai biên nhận gốc không có object thiếu. |
| M5 · OID viết tắt | R có thể tính tuổi được dù mục không có OID đầy đủ. | `python3 -B review-r4/evidence.py` | `abbreviated oid 7 DAT`, Git phân giải duy nhất trong clone. | **LỖI** độ tin cậy chứng cứ F05. |
| M6 · Bỏ toàn bộ biên nhận của một thao tác | A5 dùng mẫu đủ hai nhóm nên không thấy một nhánh trẻ thứ hai mất khỏi tất cả mục. | `python3 -B review-r4/evidence.py` | `A5 omit second young from all records DAT`; giữ đúng một nhánh mới và có một `da_lam` cũ. | **LỖI** F05, mô hình canary offline. |
| M7 · Hai nhánh trỏ cùng SHA | Đọc ngày theo lô làm mất một trong hai nhánh dùng chung SHA. | `python3 -B review-r4/probe.py shared` | rc 0, cả `ops/tre-a` và `ops/tre-b` `giu/D6.tuoi` và còn, chỉ tag `luu-tru/ops/cu`. | **KHÔNG PHẢI LỖI** trên bản thử. |
| M8 · Attempt và lỗi bước ghép | Cùng run ID/SHA, một lần chạy thất bại có R ĐỎ và lần chạy lại có R ĐẠT. | `python3 -B review-r4/evidence.py`; `rg -n 'run_attempt|python3 ops/don_rac.py pr' review-r4/T/.github/workflows/ops-don-rac-lich.yml` | `…-a1 failure R DO A5 CHUA DO …`; `…-a2 success R DAT A5 DAT`. Workflow đặt `github.run_attempt` trong tên artifact. | **LỖI** F05; dữ kiện mô phỏng, chưa có lượt lịch thật. |
| M9 · Từ khoá Windows nằm trong đột biến | Một dòng test có thể kích hoạt bước 2 M3 dù sản xuất chạy trên Ubuntu. | `python3 -B review-r4/meta.py`; `git -C review-r4/T diff -U0 -- ops/don_rac_test.py` | `keyword_lines 1 classifier required`; dòng đột biến tạo biên nhận khi lỗi có `encoding=`. | **KHÔNG PHẢI LỖI** của quy tắc điều kiện trong đặc tả. Bản thử thuộc `required`. |
| Dữ kiện GitHub | Mission và mục sổ có đúng nội dung, neo và hiệu lực như đã viện dẫn. | Đối chiếu tập tệp cung cấp và ba bản ghi `verdict_lop.v1` cục bộ. | Có verdict 1–3. Thiếu readback comment plan và hai mục sổ. | **KHÔNG ĐO ĐƯỢC** offline. |

## BẢNG ĐO

Đo lại 26-12-2026 trên Linux, Git 2.43.0, Python 3.13.18. Biên nhận T/B cung cấp đều ghi `2026-12-26T08:07:29Z`.

| Phép đo / lệnh | Kết quả |
|---|---|
| `sha256sum cay-kho/ops/specs/wp1929-r4.md`; `git -C cay-kho rev-parse HEAD 'HEAD^{tree}'`; `git -C cay-kho status --porcelain` | SHA-256, HEAD và tree như trên. Worktree nguồn sạch. |
| `git clone --shared --no-checkout --local cay-kho review-r4/T`; checkout rời đúng nền; `git -C review-r4/T apply ../../cay-kho/ops/specs/wp1929/ban-thu-r4.patch`; `git -C review-r4/T diff --check` | rc 0 khi áp và khi kiểm diff. |
| `git -C review-r4/T diff --numstat`; `python3 -B review-r4/meta.py` | ADR +4/−1, `ops/don_rac.py` +15/**−0**, test +153/−16. Tổng 3 tệp, +172/−17. Dưới trần 6 tệp/+450 và ngưỡng dự phòng 3 tệp/+300. |
| `python3 -B review-r4/meta.py` | Blob B thử theo thứ tự ADR, mã, test là `de3fb16e64fdd288ef9faa79e26f7ae082d5627c`, `d33606731bb91fcec93b75ae3a55c96edc055c96`, `967d90888dfeb2b25578809bf69a34a589447255`. ADR bản thử `ff98d71d796cc38055e95bbb673d7d20eddf47ef`. |
| AST, `python3 -B review-r4/meta.py` | 68 → 73 ca, 84 → 108 đột biến chính, 2 → 2 tự kiểm. Không rơi ID, không sửa đột biến cũ, trong thân ca cũ chỉ H4 đổi cách truyền và ba ngày. |
| Tại `review-r4/T`, `env -u GIT_COMMITTER_DATE python3 -B ops/don_rac_test.py`; lặp với `GIT_COMMITTER_DATE` bằng UTC lúc mở lượt | Cả hai rc 0. `CA: 73/73 dat`, `DOT BIEN: 108/108 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`. [Log bỏ biến](review-r4/logs/full-clean.log), [log đặt biến](review-r4/logs/full-env.log), [giá trị UTC](review-r4/logs/full-env.date). |
| `python3 -B review-r4/mutants.py` | rc 0, `DAU 24 / 24`. [Mỗi dòng DO và dấu đích](review-r4/logs/mutants.log). |
| `python3 -B bang-chung/luatR.py bang-chung/T.json cay-kho`; lặp B; `python3 -B review-r4/evidence.py` | Biên nhận rc gốc 0/0. Cả hai phép đo đọc được đủ object. Mỗi bên **533** nhánh ngoài master trong biên nhận. B có **485** `se_lam`, trong đó **129** mới. B thử R ĐỎ, có 103 mục tag nhóm mới. Bản thử R ĐẠT, **140** mục nhánh mới, **393** cũ, 0 ngày lỗi, **372** mục tag cũ. **393/393** cặp tên/SHA cũ cùng trạng thái và mã, 0 cặp tên/SHA riêng mỗi bên. Bản thử có **356** `se_lam`. [Log phép đọc độc lập](review-r4/logs/evidence.log). |
| Tại bản thử, `python3 -B .claude/dev/packet_loop.py adr-song --root .`, `doctrine-scan --root .`, `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` | rc 0 từng lệnh. 70 ADR/70 dòng, doctrine 20 tệp/0 vi phạm, Ruff 0.17.8 đúng bản ghim và sạch. |
| Hai checkout, `python3 -B scripts/tl.py --selftest` | Cả hai rc 1, `1778/1794`, đúng cùng 16 ID đỏ, sai khác rỗng. Mốc selftest Executor trên đúng T chưa đo. [Log nền](review-r4/logs/selftest-B.log), [log bản thử](review-r4/logs/selftest-T.log). |
| Thẩm quyền và mốc từ xa | Plan revision 2 Mission #1506, `plan_hash 4e408ab9…`, comment `7130496088`, chỉ DON-RAC-A/B/C, và hai mục sổ Issue #1929 (`xet_lai_cach_lam` neo lượt 3 cho ba lớp, `khac` về thu hẹp) là dữ kiện người soạn đọc, **không đo được offline**. Số 0 người giữ/PR lúc 07:07Z, quyền hiện hành, B cấp lease, ứng viên T, CI, connector, audit K4, `full_mutant_audit` và A5 thực cũng chưa đo. |

Lệnh từng ca tại `review-r4/T` là `python3 -B ops/don_rac_test.py --mot-ca <ca>`. Lượt đối chứng đặt `DON_RAC_MA` trỏ tuyệt đối vào `review-r4/B/don_rac.py`, cạnh `lease_publish.py` của nền. [Log từng lệnh và mã thoát](review-r4/logs/a2.log).

| Ca | Bản thử | B thử |
|---|---|---|
| `y01_bien_7_ngay_moi_che_do` | rc 0 | rc 3 `[kho] ops/moi-1s: [('se_lam', None, True)]` |
| `y02_hai_dot_cua_packet_khong_xet_tuoi` | rc 0 | rc 0 |
| `y03_mot_ngay_hong_thi_giu_rieng_nhanh_ay` | rc 0 | rc 3 `[hong ''] ops/a-hong: [('se_lam', None, True)]` |
| `y04_ngay_cua_dung_sha` | rc 0 | rc 3 `[sha] ops/moi: [('da_lam', None, False)]` |
| `y05_ca_lenh_doc_ngay_hong_thi_dung` | rc 0 | rc 3 `[ca lenh] rc=0 biên nhận=True còn=True` |
| `h4_toi_da_cu_nhat_truoc` | rc 0 | rc 0 |

## CHỐT WINDOWS

1. **M3 bước 1.** Làn lưu trữ không khớp. Diff chạm ADR và mã dưới `ops/`.
2. **M3 bước 2.** Khớp. `git diff -U0` có một dòng thêm ở `ops/don_rac_test.py` chứa `encoding=` trong thân đột biến `tuoi_loi_lenh_van_ghi_bien_nhan`. `python3 -B review-r4/meta.py` cho `keyword_lines 1 classifier required`. M3 tính trên dòng mã, gồm cả literal của đột biến trong tệp Python. **Chốt `required` trên diff bản thử.** Dừng ở bước 2, theo đúng thứ tự M3. Reviewer mã đo lại trên B..T thực. Bước Windows cục bộ theo ADR-0057/0058/0059 chưa chạy trong review đặc tả. Classifier M9 đo `True`, nên `full_mutant_audit` là cổng bắt buộc cho diff này.

Bản ghi Q5 ở [dac_ta-4.json](dac_ta-4.json). Chạy `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-4.json --truoc cay-kho/ops/specs/wp1929/review/verdict_lop/dac_ta-3.json`, rc 0, `kiem-verdict HỢP LỆ: wp1929 dac_ta-4 ket_luan=changes_requested`.

KET_LUAN: changes_requested
