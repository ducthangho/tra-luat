verdict: changes_requested
reviewed_sha: decd118d0c2722c5c060b45608b711b9be26e436
spec_sha256: b0b157780fdc99729f6660f5c3a70814dd479e2310d6ce9f7e3cb168a7f0e3ac
reviewed_tree: 7c4a7b30160aad28c749e29583e862064a6cb85c
provider: openai_codex
model: GPT-6
execution_surface: codex_api
transport: local_sandbox

# Review đặc tả wp1939 r4, lượt 3

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F04 | **VÁ HỜ** | `python3 -B review-evidence/probes.py`: H1 ra `3 [tron kho tran]`; H2 ra `3 [tron kho]`; N1 ra `3 [tron kho]` ở y06; N3 ra `3 [tron kho]` ở y03. N2 với `KeyError` chuyển thành `3 [sap kho] KeyError`, nhưng lỗi cấu hình `ValueError` tiêm trước `TienDo` cho `3 [sap kho] ValueError: vo can: config` ở đúng y03. Đó là dấu trùng hàng S2 dù chưa đọc ngày. [Log](review-evidence/probes.log) |
| F05 | **ĐÃ VÁ THẬT** | `rg -n 'dau_vao:|luat_r.py|canary|A5' ops/specs/wp1939-r4.md` và đối chiếu các mục G/A r3–r4 tại `cay-kho/`: chỉ còn đoạn ghi phạm vi chuyển giao dòng 73, không còn đầu ra `dau_vao`, tiêu chí R hay lượt lịch sau land. Ma trận đo hành vi G2–G4 trực tiếp trên Git bare; không có bộ phân loại màu R để các phản chứng F05 đi qua. Nghĩa vụ hậu merge của repo vẫn được áp dụng theo mục kiểm phạm vi dưới đây. |
| F13 | **ĐÃ VÁ THẬT** | `python3 -B review-evidence/probes.py N8`: `d.split(" ", 1)` vẫn rc 0 ở y01–y06 và H4. Dòng 92 nay yêu cầu tách ở **mọi** dấu cách và gán hai biến. Đột biến tương ứng `tuoi_ngay_hai_tu_lam_sap` ra `3 [sap kho] ValueError: too many values to unpack (expected 2)`; `tuoi_ngay_chu_lam_sap` ra `3 [sap kho] ValueError: invalid literal for int() with base 10: 'abc'`. [Ma trận](review-evidence/mutants.jsonl) |

## BẢNG LỚP

| Slug | Finding IDs | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F04 | Mở | P2 | Dùng chuẩn độc lập cho biên nhận và ref, phân biệt ngoại lệ vô can bằng nguyên nhân, thử thời điểm không ở nửa đêm và trần khác 1. | H1/H2/N1/N3 bị bắt. N2 cùng kiểu còn trùng dấu. M1, M3, M4 và M8 đo thêm các vế còn lọt. M3 dùng đầu ra Git tiêm. |
| `chay-kho-khong-co-bien-ghi-ro` | F05 | Đóng theo phạm vi thu hẹp | — | Bỏ mục dấu và luật R cùng tiêu chí dùng chúng, đo trực tiếp G2–G4. | Đối chiếu G/A ở hai revision và kho bare. Chưa xác minh sổ và lịch thật của GitHub. |
| `dot-bien-tuong-duong-lam-do-oan` | F13 | Đóng | — | Nêu chính xác phép thay parser và lỗi quan sát được. | N8 sống đúng kỳ vọng. Hai phép đổi thật sự làm hỏng parser chết đúng dấu. Rà hết các dấu đột biến mới trong ma trận. |
| `nguon-ngay-git-chua-neo` | F14 | Mở | P2 | Chốt một phép chiếu Git và quy tắc về số biên, đo bằng đối tượng commit bất thường thật. | Hai phép chiếu cho kết quả khác nhau với Git 2.43.0. Chưa xác minh phiên bản Git của runner lịch. |
| `kiem-pham-vi-them-lenh-ngoai-muc-tieu` | F15 | Mở | P2 | Chặn phần chèn ngoài phạm vi và so các trường định danh của biên nhận. | M2 giữ nguyên bảy dòng xóa và cả tập mục/ref, nhưng đổi chế độ được khai. Chỉ sửa trong bản sao thử. |

## FINDING

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

**VÁ HỜ.** Sửa các dòng 81–84, bảng S1–S4/L1 và A1. H1/H2/N1/N3 đã bị chốt kết quả bắt, và N2 dạng `KeyError` đã chuyển sang `[sap]`. Tuy vậy, dấu yêu cầu cho hai đột biến S2 chỉ phân biệt đến tên lớp ngoại lệ. `python3 -B review-evidence/probes.py N2-ValueError` chèn một `raise ValueError("vo can: config")` ngay đầu `lenh_nhanh`, trước cả việc dựng `TienDo`. y03 ra rc 3, `DO:y03_ngay_khong_phai_so_thi_giu_rieng_nhanh_ay:[sap kho] ValueError: vo can: config`. Tín hiệu đầu dòng giống hệt hàng S2, nhưng không chứng minh parser đã đọc ngày hoặc chạm phép ép kiểu cần phá. A1 nói phải loại lỗi khác, song dữ liệu bắt buộc trong handoff không chỉ ra nơi phát sinh lỗi, nên một phép đo làm chết sớm vì lỗi cùng loại vẫn cho bằng chứng bề mặt đúng dấu.

S1 còn bỏ sót trường hợp **làm thật còn chỗ trong trần**. Đột biến `tuoi_moi_thi_xoa_khi_that_tran` có dấu đúng, nhưng mục sai đầu tiên là `ops/moi-1s chuyen_lich/H4.toi_da`: nhánh cũ đã lấp trần. `python3 -B review-evidence/extra.py cap_with_room` bỏ giữ nhánh mới chỉ khi số đã xử lý còn dưới trần. y01–y06 và H4 vẫn 7/7 rc 0. Với đúng một nhánh mới và `--ap-dung --toi-da 1`, bản thử giữ nhánh (`giu/D6.tuoi`, không tag), còn biến thể xóa nhánh và tạo tag (`da_lam`, rc 0). Một lỗi xóa nhánh mới vì còn chỗ trong trần có thể lọt các ca bắt buộc của r4. [Log](review-evidence/cap-room.log)

Chốt theo nguyên nhân: với `[sap]`, buộc đo exception type, thao tác/vị trí và đầu vào đã tới đúng thao tác. Thêm đối chứng vô can cùng loại ngoại lệ, yêu cầu đối chứng ấy không được xếp giết đúng lý do. Với `[tron]` và `[may chu]`, giữ so trọn kết quả độc lập và dùng biên thời gian khác nửa đêm cùng ít nhất một trần lớn hơn 1. Dựng thêm lượt làm thật mà trần còn chỗ khi gặp nhánh mới, và buộc đột biến sai ở vế cấm xóa/tạo tag. Kiểm cả điều kiện G3 lỗi chung trước mọi thay đổi ref bằng dấu nguyên nhân và quan sát các thao tác ghi trong ca lỗi. Các phép săn bên dưới ghi phạm vi của từng đối chứng.

### F14 · P2 · `nguon-ngay-git-chua-neo`

Sửa G3 dòng 59 và ca S2. G3 quy định giá trị là chuỗi số Git in, nhưng không định danh phép chiếu lấy chuỗi đó. `python3 -B review-evidence/probes.py git` đo Git 2.43.0 trên commit thật. Với trường committer `1578355200 X`, `rev-list --timestamp` in `1578355200` nhưng `log --format=%ct` in rỗng. Với `0001 +0000`, hai phép in lần lượt `1` và `0001`. Với `-1 +0000`, hai phép in `18446744073709551615` và rỗng. Cùng một đầu nhánh, chọn phép chiếu thứ nhất có thể đưa nhánh cũ vào D5, còn phép thứ hai ghi `khong_do_duoc/D6.tuoi` và giữ nhánh. Hai kết quả đều đi qua đúng regex đã khai trên đầu ra tương ứng. Chạy `python3 -B review-evidence/extra.py measure_git` với commit cũ có múi giờ `X`: `rev-list` cho rc 0, nhánh `da_lam`, nhánh mất và tag lưu trữ xuất hiện; `log --format=%ct %H` cho rc 0, nhánh `khong_do_duoc/D6.tuoi`, nhánh còn và không có tag. Việc chỉ ghi ví dụ Git in 0 không định nghĩa được phép chiếu, và S2 hiện thay chuỗi sau phép đọc nên không khóa được khác biệt từ đối tượng commit gốc.

Neo phép chiếu bằng chế độ Git cụ thể, chẳng hạn trường timestamp của `git -c core.useReplaceRefs=false rev-list --no-walk=unsorted --timestamp --stdin`, hoặc định nghĩa ngữ nghĩa tương đương với phép chiếu đó. Ghi rõ xử lý 0, ngày âm mà Git biểu diễn thành số dương lớn, và commit có ngày số nhưng múi giờ hỏng. Thêm đối chứng bằng đối tượng commit thật với ngày dương cũ và múi giờ hỏng, so cả biên nhận lẫn ref trên máy chủ.

### F15 · P2 · `kiem-pham-vi-them-lenh-ngoai-muc-tieu`

Sửa dòng 106 của A3 và hợp đồng so trọn dòng 81–84. Ràng buộc bảy dòng kiểm số dòng B biến mất và thứ tự các dòng B còn lại. Nó vẫn cho chèn lệnh độc lập vào `lenh_nhanh`. `python3 -B review-evidence/probes.py M2-them-tieu-de` chỉ thêm hai dòng vào bản thử, ngay trước phép đọc ngày: khi quét toàn kho, gán `bn.d["che_do"] = "chay_kho"`. y01–y06 và H4 đều rc 0. Chạy 67 ca cũ còn lại bằng `python3 -B review-evidence/extra.py strip_header_old_tests` cũng cho 67/67 xanh. Trong lượt làm thật ngoài ca, kho bare mất `ops/a` và `ops/z` với hai mục `da_lam`, nhưng đầu biên nhận đổi từ `ap_dung` sang `chay_kho`. Phép so trọn của r4 bỏ qua trường ấy. Tập dòng bị xóa của B, các hàm/lớp cũ còn lại, danh sách mục và ref vẫn đạt các vế tương ứng. Hậu quả là A3 có thể cho qua thay đổi trái phạm vi `don_rac.v1` và người đọc biên nhận nhận sai chế độ đã xóa nhánh.

Giới hạn **cả phần chèn** trong `lenh_nhanh` vào phép đọc ngày, tính mốc, khóa xếp và nhánh giữ theo G2–G4, với điểm chèn xác định trước. Trong bốn chế độ, so các trường định danh ở đầu biên nhận với tham số ca và thời điểm đã ghim. Đặt đối chứng âm đổi `che_do` mà giữ nguyên `muc` và ref. Phép đó chạy được hoàn toàn trên fixture trước land.

## BẢNG SĂN

Mọi lệnh ở đây chạy từ gốc sandbox, trên kho Git bare cục bộ. H1 dưới đây là kiểm thứ tự đồng giây của lượt 1. Cửa sổ ảnh chụp H1 của wp1929 thuộc mục ngoài phạm vi của r4.

| Hướng | Giả thuyết | Lệnh và output rút gọn | Kết luận |
|---|---|---|---|
| H1 · đồng giây | Đảo khoá phụ đổi nhánh bị xoá và lọt chốt. | `python3 -B review-evidence/probes.py H1` → làm thật trần 1: chuẩn xoá `ops/a`, đột biến xoá `ops/z`; y01 của đột biến `3 [tron kho tran]`. | **KHÔNG PHẢI LỖI** của chốt r4 trước phản chứng này |
| H2 · Git in 0 | Bỏ riêng chốt 0 ở chạy khô không trần có thể lọt. | `python3 -B review-evidence/probes.py H2` → Git in `0`; chuẩn `khong_do_duoc/D6.tuoi`, bản coi 0 cũ `se_lam`. Phép đổi đúng riêng chế độ khô không trần: `python3 -B review-evidence/extra.py exact_h2` → y01 `3 [tron kho]`. [Log](review-evidence/h2-exact.log) | **KHÔNG PHẢI LỖI** của chốt r4 trước phản chứng này |
| H6 · ngày nhiều từ | `bad date <SHA>` làm sập cả lượt. | `python3 -B review-evidence/probes.py H6` → rc 0, nhánh hỏng `khong_do_duoc/D6.tuoi`, nhánh kế `se_lam`. | **KHÔNG PHẢI LỖI** với đầu ra tiêm |
| N1 · mặc định khác master | Cứng hoá `master` bỏ nhầm một nhánh vẫn xanh. | `python3 -B review-evidence/probes.py N1` → y06 rc 3, `[tron kho] [('main', 'giu', 'D6.tuoi')]`. Phần phản chứng về dấu đầu vào đã ra khỏi phạm vi. | **KHÔNG PHẢI LỖI** của chốt r4 trước phản chứng này |
| N2 · lỗi vô can | `KeyError` trước chốt có thể giả dấu sai mục. | `python3 -B review-evidence/probes.py N2-KeyError` → y01/y03/y04 rc 3, `[sap kho] KeyError`, thay cho `[tron kho]` ở r3. | **KHÔNG PHẢI LỖI** với chính `KeyError`; xem M0 về ngoại lệ cùng loại |
| N3 · ngày có đệm | Cắt đệm giữ xanh nhưng đổi trạng thái nhánh. | `python3 -B review-evidence/probes.py N3` → tiêm ` 1`: chuẩn `khong_do_duoc/D6.tuoi`, bản trim `se_lam`; y03 rc 3 `[tron kho]`. | **KHÔNG PHẢI LỖI** của chốt r4 trước phản chứng này |
| N8 · tách dấu đầu | Cách tách tương đương từng bị bắt phải chết. | `python3 -B review-evidence/probes.py N8` → 7/7 rc 0. `mutants.jsonl`: cách tách mọi dấu cách rc 3 `[sap kho] ValueError: too many values to unpack (expected 2)`. | **KHÔNG PHẢI LỖI** của hàng S2 mới |
| M0 · mới, dấu `[sap]` cùng kiểu | `ValueError` từ cấu hình trước khi đọc ngày có thể mang đúng tiền tố S2. | `python3 -B review-evidence/probes.py N2-ValueError` → y03 rc 3 `[sap kho] ValueError: vo can: config`. | **LỖI** F04 |
| M1 · mới, chính xác tới giây | Làm tròn mốc xuống nửa đêm vẫn qua ca mới vì cùng dùng mốc UTC lúc 00:00. | `python3 -B review-evidence/probes.py M1-midnight` → 7/7 ca rc 0 ở biến thể. Biên nhận 12:23:45Z và nhánh đúng 7 ngày: chuẩn `da_lam`, mất nhánh; biến thể `giu/D6.tuoi`, còn nhánh. | **LỖI** F04 |
| M2 · mới, chèn ngoài bảy dòng | Chèn lệnh đổi đầu biên nhận vượt qua so trọn và vế bảy dòng. | `python3 -B review-evidence/probes.py M2-them-tieu-de` → 7/7 rc 0, hai nhánh thực sự mất song `che_do=chay_kho`. `python3 -B review-evidence/meta.py` → cùng 39 hàm/lớp cũ và 7 dòng B bị bỏ trong cả hai bản. | **LỖI** F15 |
| M3 · mới, số bắt đầu bằng 0 | Mở regex nhận `01` trái G3 mà S2 không phát hiện. | `python3 -B review-evidence/probes.py M3-so-0-dau` → y01/y03 rc 0; với `01 <SHA>` tiêm, chuẩn `khong_do_duoc/D6.tuoi`, biến thể `se_lam`. Git thật với commit `0001 +0000` in `1` ở `rev-list` và `0001` ở `log %ct`. | **LỖI** F04 với hợp đồng đầu ra tiêm, liên hệ F14 về phép chiếu |
| M4 · mới, trần khác 1 | Dùng trần cố định 1 vẫn qua các ca. | `python3 -B review-evidence/probes.py M4-tran-co-dinh` → 7/7 rc 0. Làm thật với trần 2: chuẩn `ops/a` và `ops/z` `da_lam`; biến thể `ops/z chuyen_lich/H4.toi_da`. Workflow lịch dùng 100. | **LỖI** F04 |
| M5 · mới, nguyên nhân rc 3 | L1 chấp nhận mã 3 ngay cả khi mất lý do lệnh đọc ngày hỏng. | `python3 -B review-evidence/probes.py M5-loi-chung-den-muon` → y05 rc 0 ở cả hai cách. Khi tiêm lỗi thật ở đầu đo, bản thử in `DỪNG [3]: đọc ngày commit rc=1: DOC NGAY GIA`; biến thể in `DỪNG [3]: loi vo can, chu khong phai lenh doc ngay`. | **KHÔNG PHẢI LỖI** đối với hậu điều kiện L1 đã khai. Phản chứng giới hạn phép quy nguồn lỗi của y05. |
| M6 · mới, phép chiếu ngày | Cùng đối tượng commit, hai lệnh Git thay đổi điều G3 quyết định. | `python3 -B review-evidence/probes.py git` → `1578355200 X`: `rev-list` in `1578355200`, `%ct` rỗng; `+1` ra 0 với `rev-list`; `-1` ra `18446744073709551615`. | **LỖI** F14 |
| M7 · mới, đổi nhánh mặc định trên lịch thật | Đối chiếu đúng target và mode của lượt lịch đầu sau land. | Đọc `.github/workflows/ops-don-rac-lich.yml` tại chỗ xác định job Ubuntu và lệnh `nhanh`. Attempt, quyền và dữ kiện máy chủ không có trong snapshot. | **KHÔNG ĐO ĐƯỢC** offline. Điều này là dữ kiện vận hành. |
| M8 · mới, trần còn chỗ | Bỏ chốt tuổi lúc còn chỗ trong trần lọt các ca đủ bốn chế độ. | `python3 -B review-evidence/extra.py cap_with_room` → 7/7 rc 0. Một nhánh mới, làm thật trần 1: chuẩn `giu`, nhánh còn và không tag; biến thể `da_lam`, nhánh mất và có tag. | **LỖI** F04 |

## KIỂM MỤC TIÊU, NGHIỆM THU VÀ PHẠM VI THU HẸP

| Mục | Kết quả |
|---|---|
| G1 và ADR-0070 | Sửa đúng D6(a), bốn dòng đổi một dòng, đúng blob. D3/D4 vẫn dọn theo packet, P1 có cả khô và thật. D5 tiếp tục xét nhánh đủ tuổi. D6(b), D7–D10 và mã chung giữ nguyên trong bản thử. Việc giữ thêm nhánh thuộc phạm vi D9 của ADR-0070. |
| G2 và G4 | S1 đo hai phía và đúng biên một giây, hai nhánh đồng giây, ngày author tách khỏi committer, nhánh đã gộp và ngày tương lai. S3 đo ref gương đổi và replace ref, S4 đo nhánh mặc định khác `master`. Có trần ở cả hai chế độ để xếp ngày. Khô có trần vẫn chỉ xếp, không giới hạn số nhánh xét, đúng B. Các lỗ hổng đo giờ trong ngày và trần khác 1 ở F04. |
| G3 | S1 dùng hai đối tượng committer hỏng/thiếu; S2 đo nguyên dạng đã tiêm; L1 tiêm mã lỗi chung, kiểm rc 3, biên nhận vắng và ref giữ nguyên. F04 ghi vấn đề về dấu nguyên nhân. F14 ghi quyết định Executor còn phải tự chọn khi đọc ngày từ commit thật. |
| G5 và A1 | Ca mới ghim giờ, fixture gán ngày author và committer. Ma trận 134 đột biến chính và hai ca tự kiểm đạt cách phân hạng của harness. 50 dấu mới khớp bảng. Phạm vi nhận bằng chứng của `[sap]` và phần đầu biên nhận còn hở theo F04/F15. |
| A2 | Trên mã B, P1 và H4 rc 0. S1–S4 rc 3 `[tron kho]`, L1 rc 3 `[ca lenh]`. Có cả đối chứng dương và âm trên đúng ca. |
| A3 | Đường dẫn, whitespace, blob, AST, bảy dòng, tên ca/đột biến và hai lượt môi trường đo được offline. F15 là trường hợp ràng buộc phần xóa đạt mà phần chèn vượt phạm vi. Cổng trên đúng T chỉ có thể đo khi có T. |
| L1–L2 | Đơn vị là giây/ngày, nhánh, ca và đột biến; G1, G2–G4, G5 lần lượt vào ba đường dẫn đã khai. Kho không cần thêm workflow hay script nghiệm thu R cho phạm vi này. |
| L3, L6 | A2 đo hai màu từ nguồn đúng và G1/A3 dùng blob toàn văn. Các số và tên có đối chứng theo vị trí hoặc theo ca. Phần dấu chuỗi và phạm vi A3 cần vế âm có nguyên nhân theo F04/F15. G3 cần phép chiếu Git duy nhất để đối chứng có một kết quả theo F14. |
| L4, L5 | Năm lớp kế thừa có số lần khớp bốn verdict wp1929. Số lượng ca, đột biến và diff của bản thử khớp. Số động trên GitHub có mốc giờ trong đặc tả. Snapshot cục bộ có tập ref khác mốc đó, nên đo lại tại bước công bố/cấp lease/merge như L5. |
| L7, ADR-0067 | Điều kiện QĐ2/QĐ5 gắn hướng Mission đã duyệt. E2 gắn các điểm còn do chủ kho quyết, và r4 khai E4/E5. Không có căn cứ offline để biến lời khai về Mission thành quyền tự đóng băng hoặc tự cấp lease. |
| ADR-0069 | r3 có G5 về dấu đầu vào và G6 về bộ kiểm. r4 bỏ G5 cũ, đánh lại số bộ kiểm và sửa tiêu chí hiện có. Có mục tiêu thật sự bị cắt, các G còn lại vẫn là cùng đường dọn nhánh. Sổ Q3/Q6 trên Issue chưa đo được offline. |
| G2–G4 trước land | Có thể kiểm từng vế bằng Git thật tại chỗ và CLI của T: mốc/đồng hồ, ảnh SHA/replace, vô hiệu hóa tuổi ở hai đợt, ngày ra ngoài miền, lỗi chung, thứ tự, ngân sách trần, trạng thái cuối cùng và không thao tác ghi. Điều còn thiếu là răng và định nghĩa nêu ở ba finding, đều bổ sung trước land được. L6 yêu cầu khai cách đo **nếu** có vế chỉ đo được sau land. PROTOCOL §10.2.4, §13.1 và ADR-0060 M8 giữ nghĩa vụ hậu merge chung. ADR-0070 D1/D2/D10 giữ biên nhận dọn hai đợt, và D6 quy định lịch dự phòng. Không điều khoản nào trong số này buộc wp1939 có tiêu chí riêng phải chờ attempt lịch đầu tiên. |

## BẢNG ĐO

Môi trường Ubuntu 24.04.5 LTS, Python 3.13.18, Git 2.43.0. Phép đo ngày 26-12-2026 UTC. Kết quả sau khi áp patch thuộc bản thử r4; B của lease và T chưa xuất hiện.

| Hạng mục | Lệnh | Kết quả |
|---|---|---|
| Exact SHA, băm và nền | `sha256sum cay-kho/ops/specs/wp1939-r4.md`, `git -C cay-kho rev-parse HEAD HEAD^{tree}`, `python3 -B review-evidence/meta.py` | HEAD/tree và băm khớp đầu verdict. Băm r1–r3 và wp1929 r4 đều khớp. Nền bản thử `93ada135f6b702c21e6f30efd1395b044def4b2a`; đúng cả ba blob đã khai. [Log](review-evidence/meta.log) |
| Bản sao rời và kích thước | `git clone --shared cay-kho review-r4`, checkout detached tại nền, `git -C review-r4 apply --check ../cay-kho/ops/specs/wp1939/ban-thu-r4.patch`, áp patch, `git -C review-r4 diff --numstat`, `diff --check` | Ba tệp đúng write set, +266/-25. Lần lượt +4/-1, +17/-7, +245/-17. Whitespace rc 0. Dưới trần ADR-0053 6 tệp/+450. |
| G1 và cấu trúc A3 | `python3 -B review-evidence/meta.py` | Blob ADR `ff98d71d796cc38055e95bbb673d7d20eddf47ef`. 39 hàm/lớp cũ, chỉ `lenh_nhanh` đổi. Xóa bảy dòng từ `tuoi = {}` đến vòng `for ten in sorted`. Thêm `TUOI_NHANH` và `ngay_theo_sha`. Có 68 ca cũ, chỉ đổi H4, và 84 đột biến cũ, chỉ đổi neo `toi_da_theo_ten`. Hai tự kiểm cũ giữ nguyên. |
| y01–y06 và H4, hai mã | `python3 -B review-evidence/matrix.py cases` gọi `python3 -B ops/don_rac_test.py --mot-ca <ca>`. Lượt B đặt `DON_RAC_MA` tới mã nền có `lease_publish.py` cạnh. | Bản thử rc 0 cả bảy. B theo thứ tự y01…y06, H4: `3 [tron kho]`, `0`, `3 [tron kho]`, `3 [tron kho]`, `3 [ca lenh]`, `3 [tron kho]`, `0`. [Log từng ca](review-evidence/cases.jsonl) |
| Môi trường ngày và tổng A1 | Cùng ma trận ca, bỏ `GIT_COMMITTER_DATE` ở một lượt và đặt `2026-12-26T10:46:08Z` ở lượt kia. `python3 -B review-evidence/signs.py` tổng hợp log đã có. | Cả hai lượt 74/74 rc 0, thêm 6 ca so với B. Kết quả tổng hợp `TONG: DAT`. Đây là phép tổng hợp kết quả từng tiến trình `--mot-ca`, có lưu mã thoát; không chạy lặp qua entry point mặc định. [Dấu](review-evidence/signs.log) |
| Đột biến và tự kiểm | `python3 -B review-evidence/matrix.py mutants`; dùng phép đổi trong `DOT_BIEN`, `TU_KIEM` và ca đích. `signs.py` đối chiếu dấu S1–S4/P1/L1. | 134/134 đột biến chính `GIET`, 50/50 `tuoi_*` đúng dấu. Phân bố 39 `[tron`, 1 `[may chu`, 3 `[ca lenh]`, 3 `[sap] ValueError`, 4 `[dot…]`. Đột biến cũ H4 rc 3, “nhánh cũ nhất chưa xoá”. Hai tự kiểm: rc 4 `TIN_DUNG_GIA`, rc 0 `SONG_SOT`. [Log](review-evidence/mutants.jsonl) |
| Quy tắc và lint | Từ `review-r4/`, `python3 -B .claude/dev/packet_loop.py adr-song --root .`, `doctrine-scan --root .`, `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py`. | Cả ba rc 0. 70 ADR/70 dòng, doctrine 20 tệp/0 vi phạm. `python3 -m ruff --version` là **0.17.8** đúng bản CI ghim; `All checks passed!`. |
| Selftest | `python3 -B scripts/tl.py --selftest` song song trong nền và bản thử. So ID ở các dòng `[FAIL]`. | Cả hai rc 1, 1778/1794, trùng đúng 16 ID đỏ. Theo A3, checkout reviewer này không xác nhận vế selftest của Executor. [B](review-evidence/selftest-base.log), [bản thử](review-evidence/selftest-trial.log) |
| Ref lịch sử và lớp kế thừa | `git -C cay-kho merge-base --is-ancestor 93ada135 origin/master`, `meta.py`, `packet_loop.py kiem-verdict` trên chuỗi wp1929 và cặp lượt 1–2 wp1939. | Tổ tiên rc 0 trên ref lưu cục bộ `6ec7a668c2a098c23e52c28b4259efe579f83f30`. Kho không shallow. Hai OID land 0053/0055 nằm trên first-parent của ref ấy. Bốn bản ghi wp1929 và bản ghi nối wp1939 đều hợp lệ. Năm lớp kế thừa có 4, 4, 3, 2, 2 lần như khai; sáu lớp khác mỗi lớp một lần. |
| Số nhánh có thể đếm offline | `python3 -B review-evidence/meta.py`: lọc `refs/remotes/origin/`, bỏ HEAD tượng trưng và `master`, đối chiếu `rev-list --timestamp` với committer từ `cat-file --batch` tại mốc 09:36Z được nêu. | Snapshot có 535 remote-tracking ref kể cả HEAD và master, 533 nhánh ứng viên, 525 commit khác nhau, 140 nhánh mới, 393 cũ, 0 ngày hỏng, hai phép đọc khớp 525/525. Số lịch sử 531/137/394 và `se_lam` 484→357 cần đúng ảnh ref, PR, lease và chỉ mục Issue của lần chạy thật, nên **không đo được offline**. |
| GitHub và nghiệm thu T | Đọc hồ sơ trong clone, không gọi mạng. | **Không đo được offline**: Mission #1506 plan revision 2 chỉ có DON-RAC-A/B/C; hai lượt sổ `xet_lai_cach_lam` cho F04 và F05 và mục `khac` về thu hẹp trên Issue #1939; màn quét trực tuyến 07:07Z và số lease/PR; exact B/T của lease, CI và audit trên T, connector, `human_audited`, trạng thái attempt lịch thật. Các mục cần T ở trạng thái chưa chạy. |

## CHỐT WINDOWS

Áp ADR-0060 M3 theo thứ tự lên diff nền → bản thử.

1. **M8** không khớp. Diff có hai tệp Python thực thi và một ADR.
2. **`required`** không khớp. Không có đường dẫn thuộc nhóm bắt buộc, và đặc tả khai `windows: unknown`. Lọc các dòng thêm/sửa từ `git diff -U0 -- '*.py' '*.ps1' '*.sh' '*.yml'` theo bảy chuỗi M3.2 được 0 dòng, `rg` rc 1.
3. **Miễn do chỉ là tài liệu/lưu trữ** không khớp vì `ops/don_rac.py` và `ops/don_rac_test.py`.
4. **Reviewer chốt `not_required` cho phạm vi bản thử.** Bộ phân loại cổng `_phan_loai_windows` trả `unknown` trên tree thử `921920178be6b8b511c1d7a4b71349be3c391119` được tạo bằng index tạm. Job lịch gọi `nhanh` trên `ubuntu-latest`, Task Windows gọi `may`, các hàm/lớp dùng chung và `lenh_may` giữ nguyên văn bản. Reviewer mã áp lại M3 từ bước 1 trên `B..T`. Nếu K6 vẫn nhận `unknown`, mã cổng hiện tại đòi dòng của chủ kho neo exact H. CI Windows là vế riêng của A3 và `_cham_m9` trả `True` cho audit đầy đủ.

## KIỂM BẢN GHI Q5 VÀ ĐIỂM DỪNG

`python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp1939/review/verdict_lop/dac_ta-2.json` → `kiem-verdict HỢP LỆ: wp1939 dac_ta-3 ket_luan=changes_requested`, rc 0.

Ba P2 còn mở, không có P0/P1. Ở lớp của F04, hai lần kế thừa từ wp1929 cộng ba lượt wp1939 có finding là lần thứ năm theo ADR-0069 Q3–Q4. r4 cũng là revision thu hẹp cuối. Điểm dừng của wp1939 đã chạm, và phần còn lại đi theo đường tách ở Q3 mục 2. Không tính F05 hay F13 đã đóng vào số lớp còn mở. Bản clone gốc sạch theo `git -C cay-kho status --porcelain=v1`.
