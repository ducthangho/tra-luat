verdict: approve
reviewed_sha: 12758a8456e0b411d050fb1365fc30b7dd231c99
spec_sha256: 229457865742e3ba5af2889a0dffdcbb6f7b0b164f05b1a1c49cef7156b0cee6
packet: wp2244 · dac_ta · lượt 3
reviewer: Codex (GPT-6), OpenAI, phiên API với shell cục bộ
B: b890a24b26be7a3602904ea2f1eb4107c1aed50e
T_mau: 3ca992be4aef23d8a78b7714650bba0300042807
tree_T_mau: 734c58e94c6fe5570bf8efcd74506234240e8cd6

Đã xác minh HEAD, SHA-256 của tệp và cùng SHA-256 khi đọc blob đặc tả từ commit được giao. B và T khớp hai HEAD được giao.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 2 | Nhãn | Bằng chứng tự đo ở r3 |
|---|---|---|
| F02 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | **ĐÃ VÁ THẬT** | Diff M–T tự dựng khớp từng byte với tệp delta và phần diff trong đặc tả. `do-m-t.py` rc 0, stdout trùng log cho cả ba bố trí. Clone chưa có commit: M 0/T 3, T giữ ba mục sau khi lỗi. Mục đủ hạn có tag riêng: cả hai 3, T ghi mục giữ còn M đã dừng. Lỗi quét tuổi ở thư mục thường: M 0/T 3, T dừng trước clone và phần sót. Đã kiểm lại điều kiện G1 theo luồng mã, kể cả tiền kiểm, kiểu ngoại lệ, mục chờ và `--packet`. |
| F03 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | Tự chạy năm ca a–e đều rc 0, đối chứng b trên M rc 3 với lỗi mong đợi, 20/20 đột biến mới hạng GIET. c lấy `header_items()`, đo thân/phương thức và đòi cả hai lý do ở đường lỗi. d kiểm toàn bộ mục của từng clone, hai rc và đối tượng/ref trong gương. e so byte sau apply, byte từng tệp của clone lệch trừ index, và mẫu sau lỗi rename. a và b đo các bố trí nêu trong bảng G2. |

Mục sổ `so-xet-lai-2.yaml` ghi đúng hai lớp đang mở và hướng thay đổi quan sát được trong r3. Băm patch r2 là `b485ec6295301d87041842f3c4d76f6391b273eee35300cce1b5523fbf4fddea`, r3 là `7873724c96706e50572a4631a4fa9e4b011f5f304c273e8ad0ea336248c2af0c`. Bản YAML cục bộ dùng đường dẫn tương đối ở `can_cu.url`, nên bản này riêng lẻ không đạt dạng URL của Q6. Chưa có readback comment trong bundle để xác minh mục sổ đăng thật, thời điểm và trạng thái bác. Đây là điểm đối chiếu hồ sơ, ghi thêm ở GHI NHẬN.

## FINDING

**0 P0, 0 P1, 0 P2, 0 P3.** Chín lớp đã được rà theo bốn điều nghiệm thu. Hai finding còn mở ở lượt 2 đã đóng. Không có finding mới để đánh số.

### G1 · Tập đường gỡ và đường ngoại lệ

| Tuyến | Điều xảy ra sau khi `chay` ném ra |
|---|---|
| Lịch, clone hoặc worktree chưa có dấu chờ, `Dung`/`OSError`/`UnicodeError` | Wrapper đặt `a.hong` rồi ném. Công cụ bắt, ghi `D8.doc_loi` và thêm vào `hong`. Dấu chờ hỏng/chưa đủ hạn chỉ ghi mục. Mục chờ đủ hạn và thư mục thường được giữ trước khi gọi handler. Clone/worktree chưa chờ có thể đi tiếp, chỉ báo dự kiến hoặc đổi tên, và phần sót có tiền tố được giữ trong wrapper nếu đi qua được hai chốt tiền kiểm. Cuối vòng dừng trước gỡ sao lưu cũ, xoá nhánh và prune. |
| Mục có dấu chờ đủ hạn hoặc thư mục thường, bất kỳ chế độ `may` | Lời gọi handler nằm ngoài khối bắt của vòng ứng viên. Ngoại lệ thoát làm lượt dừng ở `main`. Biên nhận dừng chỉ được ghi khi đã có mục. |
| `--packet`, clone/worktree chưa chờ | Cùng ba loại ngoại lệ được ném lại ngay ở công cụ. Không xét ứng viên sau. |
| Loại ngoại lệ khác | Wrapper và khối bắt của vòng Git đều không nuốt. `main` chốt lỗi `Exception` cho lệnh `may`. Ngoại lệ ngoài `Exception` cũng tháo ngăn xếp, không có nhánh dọn tiếp. |
| Lỗi/giữ đã xử tại chỗ | Dấu chờ không hợp lệ, `cay_git_dung` trả sai, đọc dấu/Issue lỗi, hoặc lỗi sao lưu/gỡ được ghi rồi trả theo từng đường. Đây là các đường không ném ra khỏi `chay`. Lỗi lập danh sách ứng viên, dựng gương hay xác thực trước vòng cũng không phải lỗi ném từ `chay`. |

Đã quét wrapper T dòng 37–55 và 168–219, công cụ dòng 693–702, 733–791, 873–1036 và 1095–1119. Chạy khô đi qua các nhánh ghi biên nhận mà không gỡ ứng viên. Trước điểm phân kỳ hai bản dùng cùng các đường gỡ. Nếu M nuốt lỗi từ hàm gốc, T bắt đầu giữ hoặc dừng sớm hơn. Nếu M ném từ tiền kiểm hoặc từ mục chờ, T cũng dừng, hoặc tiếp tục theo tuyến chỉ đổi tên của lịch. Chốt `a.hong` gác đường gỡ phần sót tắt qua công cụ, còn `hong` gác các đường gỡ thật của công cụ. Qua các đường đã quét và ba bố trí tự đo, không thấy T gỡ thêm thư mục hay mất byte so với M. Mục cũ có thể đã bị gỡ trước điểm ném. Một mục còn nguyên byte sau đổi tên vẫn đổi đường dẫn.

### G2 · Từng lời khai của bảng ca

| Ca, dòng đặc tả | Đối chiếu phép đo |
|---|---|
| a · 132 | Test 2907–2922 tạo cả alternates và gitfile chia sẻ, đòi hai nguồn còn vị trí và có `giu/may.nguon_chung`. Clone riêng phải biến mất ở đường cũ, có `D8.doi_ten`, và đúng một cây đích có cùng tập tệp và byte. Snapshot có tệp thật. |
| b · 133 | Test 1609–1625 và 2929–2942 tạo clone không có commit, chạy lịch áp dụng và đòi rc 3. Đo đường còn lại của clone đủ hạn, thư mục thường và phần sót có `.git`, đồng thời đọc tệp mẫu trong phần sót. Lời gọi handler ngoài gốc có bộ ghi và bộ đếm gọi hàm gốc riêng. Vòng thiếu tên thử đủ 12 tên gồm `Dung`, và đòi tên cụ thể ở từng lỗi. |
| c · 134 | Test 2954–2964 kiểm đúng một lời gọi có phương thức, URL, tập header đã hợp nhất và thân rỗng. Cả POST và PATCH ném `Dung` mà số gọi không tăng. Nhánh lỗi đòi rc ngoại lệ 3 và cả chuỗi lỗi `gh` lẫn lỗi giả của REST. Dòng 2965–2975 đếm lượt gọi gương và phân biệt trả kết quả ở lần ba, dừng vì lệch lặp ở lần ba và dừng vì lỗi khác ở lần đầu. |
| d · 135 | Test 2983–3014 tạo 11 clone. `k.muc` ở 311–312 lấy **mọi** mục đúng loại và đích. Dòng 3013–3014 so cả hai danh sách cặp rồi ép danh sách trạng thái có đúng một phần tử kỳ vọng. Vì vậy từng clone có đúng một cặp (trạng thái, mã) giống hệt, và cả hai mã thoát toàn lượt được ép bằng 3 ở 3008–3009 và 307–309. Dòng 3011 xác minh commit mồ côi còn trong gương và không ref nào chứa nó. |
| e · 136 | Test 3023–3061 đo hai clone bị gỡ, byte của `moi.txt` trong từng tar, và byte tệp theo dõi sau apply patch lên clone sạch. Clone bị can thiệp phải ghi đúng lỗi/tệp và giữ bản đồ byte với đúng ngoại lệ index. Phần sót không `.git` phải còn ở dry-run và mất ở lượt thật. Rename bị chặn bằng `PermissionError`, cây mẫu còn đúng byte. |

Trong năm ca, mỗi nhánh nêu trong bảng G2 có kiểm dương trên dữ liệu đã dựng, số lần gọi hoặc kết quả thu được. Các biên ngoài lời khai, như junction Windows qua bộ liệt kê và kiểu xuống dòng trong cây thật, nằm trong BẢNG SĂN.

### G3 · Đăng ký phụ thuộc

`ci_dang_ky_test.py:969` thêm đúng một đường vào bộ `ops/don_rac_test.py`. Tự gọi `chon_bo` và `lap_lich` với tập diff chỉ có `ops/don_rac_may_boc.py`: trên B bộ không được chọn, trên T bộ được chọn và có mặt trong lịch, với lý do chạm chính đường đó. `loi_phu_thuoc()` trả danh sách rỗng ở mỗi cây.

## BẢNG LỚP

| class_slug | Finding lượt trước | Tình trạng sau lượt 3 | Kế thừa + r1 + r2 + r3 | Phạm vi rà |
|---|---|---|---|---|
| `pham-vi-chot-giu-thu-muc` | F01 r1, đã đóng ở r2 | Đóng, kiểm lại | 2 + 1 + 0 + 0 = 3 | Các đường gỡ ứng viên, phần sót, sao lưu cũ và prune |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 | Đóng | 2 + 1 + 1 + 0 = 4 | Nguồn lỗi, loại ngoại lệ, lịch/packet và biên nhận |
| `nghiem-thu-khong-phu-tung-chot` | F03 | Đóng | 2 + 1 + 1 + 0 = 4 | Bảng G2, A1–A3, bảng ca và đăng ký |
| `xoa-tac-dong-dich-lien-ket` | — | Đã quét | 2 + 0 + 0 + 0 = 2 | Liệt kê, gốc thật, worktree, callback chỉ đọc |
| `kho-muon-doi-tuong-khong-duoc-giu` | — | Đã quét | 2 + 0 + 0 + 0 = 2 | Alternates, gitfile và phạm vi gốc quét |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Đã quét | 2 + 0 + 0 + 0 = 2 | Hai đường sao lưu, đối chiếu tar và apply patch |
| `chay-kho-khong-co-bien-ghi-ro` | — | Đã quét | 2 + 0 + 0 + 0 = 2 | Chạy khô và hiệu ứng từng loại ứng viên |
| `neo-commit-bi-xoa-cung-clone` | — | Đã quét | 2 + 0 + 0 + 0 = 2 | HEAD, stash, nhánh, tag, blob, đối tượng mồ côi |
| `pham-vi-tham-quyen-xoa` | — | Đã quét | 2 + 0 + 0 + 0 = 2 | E4/E5, lease, thẩm quyền merge và chuyển lịch |

Tám lớp có ít nhất hai lượt xuất hiện ở wp1901. `pham-vi-tham-quyen-xoa` có ba ở wp1995. Các lần ghi nhận tiếp ở wp1995, wp1996 và wp1997 đã đối chiếu từ danh sách finding theo từng bản ghi. Theo Q3, wp2244 nhập đúng hai lần cho mỗi lớp đã khai. Không cộng gộp các lần xuất hiện vật lý qua các packet cũ. Bản ghi Q5 chỉ chứa hai lớp mở ở lượt 2, nay cùng đóng.

Chuyển tiếp `dac_ta` 1 → 2 đóng 1/3 lớp, 2 → 3 đóng 2/2 lớp (100%), không có lớp mới hay tái mở. Không có hai chuyển tiếp liên tiếp dưới 50%, cũng không lớp nào chạm lần thứ năm. Đã dùng 3/3 revision đặc tả, một lời gọi Codex có trong hồ sơ cho mỗi revision, r3 dùng 1/2. Lượt cuối được approve nên điều kiện phải thêm revision ở Q3 không phát sinh. Hồ sơ wp2244 chưa có lượt review mã. Trần Q2 trên hai trục mã là 5. Chốt lặp ID của ADR-0043 đã được lưu ý ở lượt 2 cho đường state, không dùng lượt này để cấp thêm vòng vá.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả | Bố trí chưa đo |
|---|---|---|
| 1. Băm, blob, mode và cây | A1 tái lập cây T đầy đủ từ đúng B và patch. Diff nhãn M/T trùng cả tệp delta lẫn khối nhúng. `ops/don_rac.py` mode `100644`, cùng blob B/T `2583802d1ca5891f94890b302071bc61483c93ee`. | — |
| 2. Kiểm trường hợp cũ F01 | Bố trí `dung_som` từ `do-m-t.py`: M dừng ở tag riêng, T gác mục đủ hạn; cả hai giữ phần sót. Bố trí `clone_hong` đo việc khác biệt trước/sau clone hỏng, a0 đã gỡ và c1 đã đổi tên ở cả hai. | **CHỜ ĐIỀU PHỐI ĐO** · Đặt thêm clone đủ điều kiện đổi tên sau mục chờ có tag riêng để ghi byte và đường đích trong trường hợp M dừng còn T có thể đổi tên. Thử phần sót là worktree hoặc có dấu chờ. |
| 3. Ma trận đường lỗi | `thuong_hong` tự đo M 0/T 3, T không có mục biên nhận và chưa đổi tên c1. Rà core 763–791, 1095–1119 cho chế độ `--packet`, nhóm ngoại lệ và nhánh xử lỗi tại chỗ. | **CHỜ ĐIỀU PHỐI ĐO** · Ném `UnicodeError` ở clone/worktree chưa chờ trong lịch và `--packet`; thử lỗi lần quét nguồn đầu tiên và lỗi từ mục chờ ngoài khối bắt sau khi đã có biên nhận. |
| 4. Nguồn dùng chung và đổi tên | a đạt, các đột biến bỏ chốt nguồn, alternates và gitfile bị giết. Cả bản đồ đường dẫn và byte cây riêng được so. | **CHỜ ĐIỀU PHỐI ĐO** · Đặt kho mượn ngoài gốc quét và đối chiếu khả năng đọc đối tượng sau lượt, thuộc #2133. |
| 5. Sai gốc và tương thích | b đạt ở hai phép gọi riêng cho clone ngoài gốc và 12 tên thiếu. Kiểm đối chứng M đỏ đúng ở nhánh mã thoát lịch, không có bằng chứng đầu cuối về junction từ phép gọi handler. | **CHỜ ĐIỀU PHỐI ĐO** · Symlink và junction qua bộ liệt kê thực, kèm worktree hợp lệ nằm ngoài gốc clone. |
| 6. Lùi về REST và thử lại gương | c đạt. Phép so dùng `header_items()` và thân rỗng, đòi hai lý do khi REST lỗi, có đối chứng POST/PATCH. Số lần gọi và giá trị trả kiểm trực tiếp; ba đột biến liên quan bị giết. | — |
| 7. Biên nhận chạy khô và trạng thái Git | d đạt, đo 11 cặp độc lập và hai mã tiến trình. Với `mo_coi`, kiểm `cat-file` và `for-each-ref --contains`. Năm đột biến neo/tuổi bị giết. | — |
| 8. Khôi phục byte, gói lệch và đổi tên trước gỡ | e đạt, kiểm tar của cả hai clone, áp patch thật, giữ byte clone lệch trừ index, dry/apply phần sót và lỗi rename. | **CHỜ ĐIỀU PHỐI ĐO** · Cờ chỉ đọc và đường dài trên Windows, gồm phần sót đã gỡ dở. |
| 9. Bộ kiểm cũ và cách chọn bộ | Nạp ba bảng ở B/T và so ID cùng nội dung. `CA` giữ 120 mục, `DOT_BIEN` giữ 342, `TU_KIEM` giữ đủ 15. Phép gọi lịch chỉ chạm wrapper chọn bộ đúng trên T. | — |

## BẢNG ĐO

Môi trường Linux x86_64, Python 3.13.18 và Git 2.43.0. A1 nhận đường dẫn tuyệt đối. Chạy các ca A2 đồng thời trong `cay-T`. `TMPDIR` trỏ vào `tmp/` dưới sandbox, với 17 MiB quan sát khi các phép đo đang chạy và 40 KiB khi xong. Tiến trình A1 xóa môi trường qua `env -i`, dùng thư mục mặc định của `mktemp` và clone chia sẻ object.

| Kiểm | Lệnh hoặc đầu vào | Kết quả |
|---|---|---|
| A1 | `bash a1.sh <cay-T tuyệt đối> <B> <T> <patch tuyệt đối>` | **passed**, rc 0 và `A1 DAT 734c58e94c6fe5570bf8efcd74506234240e8cd6`, khớp log có sẵn |
| A2 · M–T | `python3 -B cay-kho/ops/specs/wp2244/do-m-t.py <cay-T>/ops <may-20270101.py>` | **passed**, rc 0, `diff -u` rc 0 với log đóng băng |
| A2 · delta | `diff -u --label M --label T <M> <T>/ops/don_rac_may_boc.py` | rc 1 xác nhận có diff, rồi hai phép `cmp` rc 0 với tệp delta và diff nhúng ở dòng 53–111 |
| A2 · ca tập trung | Mỗi ca dùng `python3 -B ops/don_rac_test.py --mot-ca <ID>` tại T | **passed**, a=0, b=0, c=0, d=0, e=0, `r1997a_gap_thu_muc_hong_thi_chi_doi_ten`=0 |
| A2 · đối chứng ca b | Cùng lệnh với `DON_RAC_BOC` trỏ tới M | **failed theo kỳ vọng**, ca rc 3 và báo lượt dọn M trả 0 thay vì 3, log khớp `ca-moi-voi-M.log` |
| A2 · đột biến mới | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại T | **passed**, rc 0, 20/20 GIET. Helper đếm theo hạng, không theo rc trần |
| A2 · kiểm rẻ | `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` và `git diff --check B T` | **passed**, rc 0 và rc 0 |
| Bảng B → T | Nạp `CA`, `DOT_BIEN` và `TU_KIEM` từ hai cây, so ID và nội dung mục | **passed**, 120→125, 342→362, 15→15. Không mất hay đổi mục cũ |
| A3 · số liệu sẵn | `do-san/ca.log`, `do-san/dot-bien.log` | 125 ID duy nhất đúng tập T, tất cả rc 0. Sáu mảnh 61+61+60+60+60+60 = 362/362 và 15/15 tự kiểm. Số liệu do điều phối cung cấp |
| A3 · chạy lại đầy đủ, `tl.py --selftest` và CI Linux | Cổng sau approve trên SHA ứng viên thật | **not_run** trong lượt này theo ADR-0072, A3 còn chờ |
| Windows thật, CI Windows và `full_mutant_audit` | Miễn theo kế hoạch được giao | **not_run · MIỄN** trong lượt này. Số đo Linux không thay các phép kiểm được miễn |

Kích thước tự đo bằng `git diff --numstat B T`: wrapper +228/−0, bộ kiểm +221/−4, đăng ký +1/−1. Tổng +450/−5 trên ba tệp chính xác như write set. Classifier của `lease_publish.py` trả `sensitive`, khớp lớp khai. Trần ADR-0053 là 6 tệp/450 dòng thêm. Hai OID khai của ADR-0053/0055 lần lượt có tệp ở land, không có ở cha thứ nhất (rc 0/128), và xuất hiện trên first-parent của ref `origin/master` trong bundle lẫn B. Clone đầy đủ. Ref trong bundle cũ hơn B và không kiểm độ mới từ xa trong phiên offline. Commit B và mẫu T dùng đúng hai OID được giao. Nếu điều phối dùng B muộn theo điều kiện ở dòng 34, cần kiểm lại blob công cụ tại B ấy. A1 dựng cây và kiểm ba blob trong write set, điều kiện blob công cụ là phần tiền kiểm riêng.

## CHỐT WINDOWS

1. M3 bước 1 không áp. Diff nội dung B–T là mã thực thi, ca kiểm và bảng CI.
2. M3 bước 2 áp. Diff chạm `.claude/dev/**`, có dòng `os.name`, `pathlib` và `encoding=`, và đặc tả khai `windows: required`. **Chốt `required` và dừng phân loại tại bước 2.**
3. Nghĩa vụ M3(a), (b), (c) và CI Windows được ghi **MIỄN cho kế hoạch này** theo quyền miễn cung cấp trong lời gọi và mục nguồn ở dòng 36. M9 phân loại `full_mutant_audit: required` theo đường dẫn, cũng được miễn. Khi có ứng viên thật được approve, điều phối phải neo lại miễn đúng SHA theo M3/M9 và M11. Hồ sơ hiện tại không có số đo Windows hay readback miễn trên SHA ứng viên thật.

## NGOÀI RANH GIỚI

Chuyển #2133 theo phân công, các giới hạn này có sẵn ở M.

- Quét nguồn dùng chung chỉ xét mục ngay dưới các gốc clone được truyền. Lỗi quyền khi đọc hoặc phân giải nguồn có thể thoát. Kho mượn bên ngoài tập gốc và thay đổi quan hệ dùng chung trong lúc chạy không được chốt quét một lần bảo đảm. Nếu nguồn bị đổi tên, kho mượn ngoài diện quét có thể mất truy cập ở đường cũ, trong khi byte ở cây đã đổi tên còn nguyên.
- Callback gỡ tệp chỉ đọc gọi `os.chmod` rồi thử lại. Hành vi đối với tệp đang mở, reparse point, đường dẫn dài và cách hạ ưu tiên tiến trình cần số đo Windows để xác nhận.
- Tên bắt đầu bằng `.dang-xoa-` được dùng làm dấu phần sót mà không có chứng cứ thư mục ấy từng qua sao lưu. Lỗi được xử tại chỗ và ghi biên nhận có thể để lượt đi tiếp, kể cả sau lần gỡ dở. Chốt G1 chỉ bắt đầu từ lỗi thoát được ném lại.

## GHI NHẬN

- Trong cách chạy lịch bình thường, thư mục dữ liệu có thật mang tên `.dang-xoa-*` dưới gốc clone có thể bị gỡ trực tiếp ở đầu lượt hoặc trước lỗi đầu tiên. Nếu chứa bản duy nhất, dữ liệu có thể mất vĩnh viễn dù D8 thường đòi các chốt giữ và sao lưu. Ranh giới của phần 1 loại cơ chế có sẵn này khỏi điều kiện chặn. Đây là quyết định an toàn còn phải xử lý trước khi chuyển lịch ở phần 3.
- Phạm vi thẩm quyền là E4 theo khai báo và tác động của mã gỡ trên máy, không sửa danh sách quyền hay cổng cấp lease/merge của E5. Việc duyệt băm, cấp lease và duyệt merge neo SHA thuộc chủ kho. Quyết định cho soạn đặc tả và miễn theo kế hoạch không phải bằng chứng đã cấp lease hay duyệt merge. `ISSUE-2244.md` được đọc như hồ sơ nguồn. Căn cứ miễn trong đặc tả và lời gọi đủ để phân biệt miễn với đạt cho lượt này. Comment readback, mục sổ Q6 đã đăng, lease và lần neo miễn theo SHA thật vẫn cần xác nhận ở đúng mốc.
- Đặc tả đã tách phần 1 với launcher, tải công cụ và đổi lịch trên hai máy. Kết luận chỉ áp cho chính băm đặc tả và nội dung bản vá mẫu đã đo. Không thay đổi ba cây Git. Windows, CI và A3 trên ứng viên thật có trạng thái ghi tại BẢNG ĐO.

KET_LUAN: approve
