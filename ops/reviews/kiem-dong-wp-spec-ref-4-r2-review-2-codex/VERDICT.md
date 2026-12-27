# Review mã lượt 2 · kiem-dong-wp-spec-ref-4 · revision 2 · #1985

## Mốc kiểm và phạm vi

- `reviewed_sha` H2 = `6b586aa169e96dfdcc5c8af93111ebac1f991da3`, detached, tree `26fd158b10ad83e860493014b4b268961e78f932`. H1 = `16771de3aa0cc7fce72bf54e229d0a98b8db7f94`. B = `5ffa0ac99a422550e68fe8f741a25913b918bb5d`. C = `208b803df8d413d38f8573ee4e435879140b2f1f` (continuation_base).
- `git -C clone rev-parse HEAD HEAD^{tree} HEAD^ HEAD^^`, `git -C clone merge-base 5ffa0ac HEAD`, `git -C clone merge-base --is-ancestor 208b803 5ffa0ac` và `sha256sum spec.md` đều rc 0. B đúng là cha H1 và merge-base. Ref động `origin/master` trong bản sao hiện trỏ `480476a4794608dc1f0587b2ee2004a294f90d15`. Dùng OID B đã ghim cho diff và miễn N4. Băm đặc tả khớp `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51`.
- Reviewer độc lập GPT-6, provider `openai_codex`, model_family `openai`, execution_surface `codex_cli`, transport `machine`, run `6b46003d1a5f4a1b8ada3bc969a16e32`. Linux x86_64, Python 3.13.18, Git 2.43.0, core.abbrev=7. Sandbox workspace-write, chỉ đọc checkout. Kho thử và dữ liệu tạm bên ngoài. Phạm vi là review mã offline, không xác minh lease/generation hay trạng thái trực tuyến.
- Ký hiệu P = `.claude/dev/packet_loop.py`, T = `.claude/dev/packet_loop_test.py`, G = `ops/kiem_dong_wp_gate.py`. Dòng theo H2. `git diff --numstat 5ffa0ac..HEAD` chỉ P +38 và T +241. `git diff --numstat HEAD^..HEAD` chỉ T +144/−94. So C trên hai tệp, P +56/−7, T +277/−0, tổng thêm 333 ≤ 450 (sensitive). Q3–Q4 đúng phạm vi, G không có diff từ C. Không sửa workflow, lease cũ, quy tắc miễn, nguồn ngoài write set hoặc hồi tố.

## M3 · N5

**Windows required.** Theo ADR-0060 M3, bước 1 không khớp vì đây là packet mã, ngoài làn lưu trữ M8. Bước 2 khớp cả hai đường dẫn `.claude/dev/**`, có dòng mới chứa `subprocess`, `encoding=` và đặc tả khai `windows: required`. Dừng tại bước 2. Windows local, Windows CI đều **not_run** trong lượt này. Lượt riêng theo M4 phải clone nền riêng, nhập bundle và đối chiếu commit, tree, cha. M3(a) chạy nền và ứng viên cùng máy trong một lệnh, đủ ID và kết quả, mọi ca mới bắt buộc trên ứng viên, không thiếu, bỏ qua, lỗi setup hay chạy 0 ca. Sau đó (b) tập ID đỏ ứng viên phải nằm trong tập đỏ nền, (c) đỏ thuộc write set do chủ kho quyết. Ngoại lệ #1748 không áp dụng.

N3 nghĩa vụ 2 **not_run**. Diff chạm M9, cần `full_mutant_audit` theo K7 trên đúng ứng viên trước merge hoặc miễn riêng. Bảng N3 dưới đây chỉ đo nghĩa vụ 1.

## N4 · F05

Chạy `python3 -m ruff --version` (0, 0.17.8), rồi `RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py`. Trích bằng `git show SHA:tệp` lần lượt vào cùng cặp đường dẫn tạm. So trực tiếp Counter của (code, filename, message), giữ cả số dòng bên trong message. Chạy lại trong clone trên H2 và so theo tên tệp, mã, thông báo, dòng, cột cũng khớp bản trích H2. Trình so rc 0.

| Mốc | rc lint | F841 ở P | F401, F541, F811 ở T | Tổng | H2 thêm / mất |
|---|---:|---:|---:|---:|---:|
| C · 208b803 | 1 | 3 | 8, 2, 3 | 16 | 3 / 3 |
| B · 5ffa0ac | 1 | 3 | 8, 2, 3 | 16 | 0 / 0 |
| H2 · 6b586aa | 1 | 3 | 8, 2, 3 | 16 | 0 / 0 |

**N4 đạt theo miễn** #1985 issuecomment-8109977596, áp đúng phạm vi B. Lint tuyệt đối vẫn failed trên cả ba. So C chỉ lệch F811 về `lock_fd`, số dòng khai báo trong thông báo lần lượt 13131 → 13167, 13607 → 13643, 13755 → 13791, đã có trên B. Không xóa cảnh báo. Hợp đồng pin/probe workflow **not_run**. Bộ phân lớp `ops.lease_publish._tinh_lop_tu_write_set` trên cả hai đường dẫn trả `sensitive` (rc 0).

## Review toàn diff · Q1–Q4

Đã so các khối thêm của B..H2 và bản vá H1..H2 với G tại C. KĐĐ là `KHÔNG ĐO ĐƯỢC`. Không phát hiện sai hành vi của mã sản phẩm H2 ở các nhánh đo được. Phần còn mở bên dưới thuộc phép kiểm.

| Quyết định | P tại H2 | Đối chiếu với G và kết quả đo |
|---|---|---|
| Không có khóa | 4368–4370 | P trả None, 0 lệnh, kể cả khi có required khác. G:372–387 có thể dò nguồn và trên kho này báo KhongDoDuoc. Ngoại lệ chủ đích của Q1. |
| Q1.1 | 4371–4372 | Như G:68–69, 373–374, đúng str, fullmatch 64 hex thường. Chữ hoa, LF cuối, 63 ký tự, chữ ngoài hex, số, vắng đều dừng trước Git. |
| Q1.2 | 4373–4375 | Như G:72–73, 375–376, kiểm str, hai mép, dấu chéo ngược, C0, DEL, C1 và ba thành phần cấm. Đổi thứ tự hai phép thuần trên str trong cùng bước không làm đổi kết luận. |
| Q1.3 | 4376–4381 | Cùng fullmatch namespace, phần nhánh và OID 40 hex thường như G:377–380. Không khớp thì không gọi Git. Khi khớp chỉ kiểm định dạng nhánh. rc 0 đi tiếp, 1 trả spec_ref_sai, ngoài tập trả KĐĐ. Nhánh không cần tồn tại. |
| Q1.4 | 4382–4383 | Như G:381–382, vắng lấy mặc định bằng hash, có thì so giá trị, null cũng là lệch. Khi lệch, trả spec_hash_lech trước khi đọc nguồn. |
| Q1.5 | 4384–4397 | Như G:338–347, 383, 388–395, chỉ OID ghim. Đòi commit, ls-tree literal -z đúng một blob mode 100644 hoặc 100755, đọc blob thành công mới băm byte gốc. P tách stdout ls-tree trước kiểm rc nhưng chỉ dùng mục khi rc 0. Lỗi git hoặc sai loại trả KĐĐ, băm lệch trả spec_hash_lech. Không đọc dự phòng. |
| Q2 | 4405–4409, 4417–4457 | D1 cho phép mới vào khối 4422. Hai if độc lập ở 4432 và 4435. Lý do khác None thêm một dòng D4 spec_ref. P:3528–3544 miễn theo mã D4 chung. N1 đo cả thiếu, miễn và không đủ thẩm quyền. |
| Q3–Q4 | Diff B..H2 | Không thêm mã miễn, không sửa G hoặc dữ liệu lịch sử. G vẫn tự đọc đặc tả trước cổng. Miễn D4 ở cổng và đường miễn bước workflow vẫn riêng. |

**Giới hạn vận chuyển.** P:2614–2624 bắt OSError, SubprocessError, ValueError và trả rc −1. P không thêm catch-all. G:134–148 có thể để ValueError tới tầng quyết định. Tiêm riêng ValueError, OSError, TimeoutExpired từ subprocess.run tại từng lệnh trong bốn lệnh của hàng nhận cho P dừng đúng lệnh, rc −1 và KĐĐ cả 12/12. P và G có thời hạn mặc định khác nhau (300 s và 120 s), nên kết quả này chỉ xác nhận xử lý lỗi, không đo thời gian chờ thật. Thử qua P._yaml_cay và G.doc_yaml, mỗi trường hash, path, ref, required nhận lần lượt null, bool, int, float, hai list, hai dict, bytes và set. Cả 40 cặp mapping cùng giá trị và kết luận, lần lượt 10 KĐĐ, 10 KĐĐ, 10 spec_ref_sai, 10 spec_hash_lech. Không có ngoại lệ từ P trên các mẫu ấy. Chưa vét cạn mọi mapping hay môi trường.

## Đối chứng tại H2 · N1

Từ clone, `PYTHONDONTWRITEBYTECODE=1 python3`, nhập T từ `.claude/dev`, chạy `T.chay_suite(T.CANONICAL, tmp, {n for n, _ in T.CASES if n.startswith("sr1985")})`. Trình chạy rc 0, 8,675 giây trên máy này. Kiểm kết quả từng ID, 17/17 None, 0 failed, 0 skipped. Bản sao H2 nguyên vẹn cũng 17/17. Có SyntaxWarning escape ở T:3851 ngoài diff. Đếm và ghi rc thực thêm một lượt trên bản sao bằng cách bọc T.run rồi chuyển tiếp nguyên lệnh. Mỗi ID dưới đây **passed**.

| ID | rc CLI | Quan sát |
|---|---:|---|
| sr1985_n1_khong_khoa | 0 | Không có spec_ref, không D4 |
| sr1985_n1_dung | 0 | Bản ghim hợp lệ |
| sr1985_n1_head_khac | 0 | Đã đọc lại bằng git show, HEAD là byte khác, OID ghim đúng byte |
| sr1985_n1_1554 | 12 | Một THIẾU D4 spec_ref, spec_ref_sai. So YAML thật tại `9269ce305e607f6ab9e14ea39c57375c12532914:ops/leases/wp1554-r5-g1-claude.yaml` bằng chính xác T._SR_1554 |
| sr1985_n1_null | 12 | Khóa ref có giá trị null, spec_ref_sai |
| sr1985_n1_req_null | 12 | required null, spec_hash_lech |
| sr1985_n1_kdd | 12 | OID vắng, KĐĐ, cat-file -t rc 128 |
| sr1985_n1_bam_lech | 12 | Blob khác, spec_hash_lech |
| sr1985_n1_kep | 12 | Hai THIẾU D4, lease rồi spec_ref, kết luận liệt kê D4 hai lần |
| sr1985_n1_chi_lease | 12 | Chỉ thiếu lease, đối chứng đơn cùng 1554 |
| sr1985_n1_mien_kep | 0 | Hai MIỄN D4, kết luận ghi một mã D4 |
| sr1985_n1_mien_sai_neo | 12 | Hai THIẾU D4, không MIỄN |
| sr1985_n1_mien_sai_tac_gia | 12 | Hai THIẾU D4, không MIỄN |
| sr1985_n1_d1_sai | 12 | Chỉ thiếu D1, thiếu revision |
| sr1985_n1_d2_sai | 12 | Thiếu D2 rồi D4, landed=false |
| sr1985_n2_dong_nhat_bo_thu | — | 54 hàng, chi tiết bên dưới |
| sr1985_tiem_loi_git | — | 10 tình huống, đúng một lần tiêm mỗi tình huống |

T:21471–21535 dùng kho thật, YAML và CLI thật. Các ca tối thiểu giữ mốc khác D4 đạt. Hai ca D1, D2 là đối chứng bổ sung. Mỗi lần rc 0 có kết luận đóng trên stdout, rc 12 có kết luận thiếu trên stderr. T:21490–21498 kiểm rc trước, sau đó so cả danh sách dòng chứa THIẾU, MIỄN, ĐÓNG ĐƯỢC hoặc D4 từ hai luồng sau chuẩn hóa khoảng trắng và OID merge. Đạt tình huống tối thiểu N1. Chỉ quan sát đầu ra không xác định hết hàm nào đã được gọi.

## N2 · phép so độc lập

T:21307–21371 dựng kho, đối tượng Git và kỳ vọng. T:21427–21450 khởi tạo `thu = ma`, nhưng với từng hàng có khóa đều gán lại thu từ G.doc_dac_ta hoặc ngoại lệ, đồng thời gọi P trên bản sao mapping riêng. Hai hàng không khóa chỉ đòi P theo ngoại lệ Q1. T:21373–21391 ghi argv thật của P và hoàn nguyên hàm trong finally. Không thấy hàng tự đạt do so kỳ vọng với chính nó.

Đo lại tách khỏi T._sr_doi, gọi G và P trên cùng kho, bọc P._git_do chuyển tiếp Git thật, so argv với lease, dùng `git rev-parse OID:path` kiểm OID blob, băm trực tiếp byte đã đọc, rồi mới đối chiếu kỳ vọng T. OID commit trong lượt này `c9da4607ef81ed53dc731b658224187d61b35bd2`. Hai mode thường cùng blob `d89aebd68e60d2d9553a7ef7c9ab7085a2a660be`, khac.md là `817d304a0975f9da89faa49a93dfb67851fbbef2`. Cách T chọn blob theo đuôi khac.md đúng với tập hiện tại, nếu bổ sung blob khác cần đổi bảng theo đường dẫn thật. Đảo thứ tự 54 hàng rồi chạy lại ID N2 cũng trả None.

| Điểm dừng | Số hàng | Dấu vết P |
|---|---:|---|
| Vắng khóa | 2 | Không lệnh, None |
| Bước 1 | 7 | 0 lệnh, gồm o12 |
| Bước 2 | 11 | 0 lệnh, gồm o23 |
| Bước 3 trước Git | 14 | 0 lệnh, gồm o34 |
| Bước 3 tại Git | 3 | 1 lệnh, b3_format và b3_x01 rc 1, b3_nul rc −1 |
| Bước 4 | 3 | 1 lệnh, gồm o45 |
| Bước 5 loại nguồn | 5 | 2 lệnh, hai OID vắng rc 128, tree/blob/tag rc 0 |
| Bước 5 mục tệp | 4 | 3 lệnh, vắng/thư mục/symlink/gitlink |
| Bước 5 lệch byte | 1 | 4 lệnh, spec_hash_lech |
| Nhận | 4 | 4 lệnh, nhan, nhan_req_bang, nhan_100755, nhan_ref_dai |

52/52 hàng có khóa đồng nhất theo N2. G cho 4 byte đúng, 16 Do(spec_ref_sai), 4 Do(spec_hash_lech), 27 KhongDoDuoc và 1 ValueError. Cặp b3_nul và b3_x01 cùng OID, chỉ khác ký tự giữa a và b. G lần lượt ném ValueError và Do(spec_ref_sai), P cho KĐĐ và spec_ref_sai. Hai chuỗi bằng trong nhan_req_bang khác đối tượng. Đã thử RuntimeError của G ở hàng nhận, T trả _TinDungGia qua CliSapDo. Tại b3_nul lỗi bất ngờ của G được quy về KĐĐ, ca vẫn xanh theo luật tầng quyết định. Bởi vậy có ghi riêng loại ngoại lệ thật ở trên.

T:21453–21468 tách tiêm lỗi khỏi ma trận Git thật. Tự đếm số lần tiêm lần lượt bằng 1 cả 10 hàng, số lệnh tương ứng 1, 1, 2, 2, 3, 3, 3, 3, 4, 4. Có rc âm/dương, hai mục, sai kiểu, stdout khớp và lệch. Mọi hàng cho KĐĐ. Các trình đo bổ sung rc 0.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `luot1/VERDICT.md` và `luot1/ma-1.json`, lượt mã 1 H1 → lượt mã 2 H2. Mỗi hàng xét cả cơ chế đã nêu trong finding cũ. Cả 49 biến thể cần xử lý ở H1 nay đều có assertion phân biệt hợp lệ tại H2. Các hàng X bên dưới thử các phía còn lại của chính những điều kiện ấy. Chúng không thay kết quả chạy lại 114 hàng cũ.

| ID | class_slug | Nhãn | Bằng chứng tự đo tại H2 |
|---|---|---|---|
| F01 | spec-ref-acceptance-coverage | **VÁ HỜ** | Đã bắt 28/28 biến thể cũ còn sống, gồm A06, H05–06, P02–12, R04–07, R09–10, R19–20, Q05, Q07, O01–04. Bốn cặp o12–o45 đều phân biệt được. Vẫn lọt X01–04, X13 ở cùng các bước 1–4. X04 nhận sai required viết hoa. |
| F02 | spec-ref-acceptance-coverage | **VÁ HỜ** | Đã bắt 11/11 gồm B02, B06–07, B17, B27–28, B30–31, B34–36. Mỗi lần tiêm chỉ trúng một lệnh. X05 vẫn băm stdout lỗi ngay cả khi lý do và argv đúng. X09–11 lọt ở rc blob, đối số và byte nguồn. |
| F03 | spec-ref-acceptance-coverage | **VÁ HỜ** | D02, D06–07, D11, D13, D15 đều đỏ đúng ca. X06–08 vẫn xanh. Với b4_khac hoặc b1_vang, hai bản sao X06, X07 trả 0 thay cho 12. X08 gọi hàm khi D1 hỏng nhưng không in lỗi. |
| F04 | acceptance-observation | **VÁ HỜ** | Q06, D16, D17 đỏ. A01 bị N2 bắt KeyError, CLI rc 1 đã loại. Còn lỗi dựng kho trước D4 bị tính GIET ở cả 15 ca N1. Hai kiểu lỗi độc lập cùng cho 15 str và 2 _TinDungGia. Đối chứng C01–05 đo riêng độ nhạy câu chữ. |
| F05 | ruff-baseline-drift | **ĐÃ VÁ THẬT** | Đóng theo miễn N4 đã cấp cho B, 16 = 16 theo đa tập, 0 thêm, 0 mất. Chênh ba thông báo so C vẫn tồn tại và đã ghi ở trên. |

## Findings mở và hướng vá

### F01 · P2 · spec-ref-acceptance-coverage · Ranh giới bước 1–4

T:21397–21424, 21427–21450. H05 bị giết bởi 63 ký tự, nên chưa chứng minh cận trên. Dùng chính hash đúng nối thêm một chữ số hex, X01 đi bốn lệnh rồi báo lệch băm, H2 dừng tại bước 1. Chuyển khoảng trắng cuối của b2_khoang ra đầu, X02 đi ba lệnh, H2 dừng ở bước 2. Ở bước 3, tất cả ref được nhận trong bảng đều ASCII chữ thường. Trên kho thật, `refs/heads/đúng` và `refs/heads/Test.LOCK` đều qua Git, G trả byte và P nhận. X03 loại nhánh có dấu. X13 đổi nhánh thứ hai thành chữ thường, Git trả 1 thay vì 0. Ở bước 4, X04 nhận required là bản viết hoa của hash, G và H2 báo spec_hash_lech. Đây là cùng lỗi thiếu giá trị phân biệt tại ranh giới, dù đã so được điểm dừng khi có hàng.

**Đề nghị** bổ sung cặp nhận/bác ở hai phía của độ dài và khoảng trắng, ref hợp lệ có dấu và chữ hoa, required chỉ khác hoa/thường. Đòi đúng bước, argv, so giá trị và giữ bốn ca nhiều lỗi. Đóng khi X01–04, X13 đỏ đúng nguyên nhân, đồng thời giữ nhan_req_bang và các ref hợp lệ xanh. Tránh vô tình thu hẹp tập tên nhánh hợp lệ theo môi trường hay thay đổi luật của P.

### F02 · P2 · spec-ref-acceptance-coverage · Chưa quan sát việc băm stdout lỗi và tính nguyên vẹn nguồn

T:21307–21324, 21357–21391, 21453–21468. Đối chứng nguồn ngược bằng Git thật, đường dẫn của b5_tep_vang chỉ có byte đúng tại HEAD. H2 dừng KĐĐ sau ba lệnh, B30 nhận sau năm lệnh. Test ở H2 giết B30 nhờ thấy lệnh thừa ngay cả khi HEAD không có tệp. Tiêm riêng cat-file -t rc −1 hoặc 128 với stdout commit thì H2 dừng sau hai lệnh, B02 nhận cả hai, B27 nhận rc 128. ls-tree rc −1 có mục đúng thì H2 dừng sau ba lệnh, B28 nhận. Blob rc 1 kèm byte sai thì H2 KĐĐ, B31 báo spec_hash_lech. Đó là các cải thiện đo được.

Phép so hiện tại chưa chứng minh điều cấm băm stdout lệnh hỏng trong Q1.5. X05 đưa phép tính digest lên trước kiểm rc nhưng vẫn so sau kiểm rc. Bọc sha256 chuyển tiếp hàm thật chỉ trong lúc gọi P, lấy cùng lease hợp lệ và thay duy nhất kết quả lệnh thứ tư. Ghi cặp số lần băm và kết quả.

| rc và stdout blob | H2 | X05 | X09 |
|---|---|---|---|
| −1, byte đúng | 0, KĐĐ | 1, KĐĐ | 0, KĐĐ |
| 1, byte sai | 0, KĐĐ | 1, KĐĐ | 0, KĐĐ |
| 128, rỗng | 0, KĐĐ | 1, KĐĐ | 1, spec_hash_lech |
| 0, byte đúng | 1, None | 1, None | 1, None |

X10, X11 liên quan cùng đường đọc. Dựng commit có `ops/specs/Case.md` với byte CRLF, kiểm lại byte bằng git show và dùng hash đúng của blob. G trả byte, P nhận. X10 viết thường đối số nên không tìm được mục. X11 chuẩn hóa CRLF trước khi băm nên báo lệch. Cả hai vẫn qua 17 ID vì đường dẫn nhận hiện chỉ có chữ thường và byte chỉ có LF.

**Đề nghị** thêm kiểm đếm băm có giới hạn trong lời gọi P, kèm đối chứng băm đúng một lần trên thành công. Bao phủ stdout rỗng và không rỗng khi lỗi. Dựng thêm blob phân biệt hoa/thường và CRLF qua index Git, tra OID thực theo đường dẫn trong kỳ vọng. Đòi X05, X09–11 đỏ đúng nguyên nhân. Không để hàm bọc đếm cả phép băm của fixture hoặc G, luôn hoàn nguyên. Đừng để cấu hình chuyển dòng của máy thử tự đổi byte.

### F03 · P2 · spec-ref-acceptance-coverage · CLI chưa phân biệt điều kiện gọi D4

T:21471–21532, P:4422, 4435–4436. Những hàng N2 trực tiếp không đi qua quyết định gọi hàm ở CLI. Ca req_null không thể tách khóa vắng khỏi khóa có chuỗi sai khi bản sao kiểm bằng `get(...) is None`. Ca kdd chỉ có OID vắng, vẫn có hash hợp lệ. Thử cùng kho và lease trên H2 và từng bản sao qua T._d1106_chay.

| Đầu vào | H2 | Bản sao |
|---|---|---|
| b4_khac, required là chuỗi khác hash | rc 12, THIẾU D4 spec_hash_lech | X06 rc 0, ĐÓNG ĐƯỢC WP |
| b1_vang, có ref nhưng thiếu spec_hash của lease | rc 12, THIẾU D4 KĐĐ | X07 rc 0, ĐÓNG ĐƯỢC WP |
| Thiếu revision, ref hợp lệ, bọc hàm thật trong cmd_kiem_dong_wp | rc 12, D1, 0 lần gọi | X08 rc 12, D1, 1 lần gọi |
| D1 hợp lệ, cùng ref | rc 0, 1 lần gọi | X08 rc 0, 1 lần gọi |

**Đề nghị** chạy CLI với b4_khac và b1_vang, kiểm đúng lý do, luồng, số dòng. Bổ sung ca gọi cmd trong tiến trình, đếm qua hàm chuyển tiếp P thật trên cặp D1 hỏng/đạt. Giữ D2 hỏng và lease kép. Đóng khi X06–08 đều bị phát hiện. Tránh thay cả hàm bằng đáp án cố định làm mất quan sát đọc Git thật.

### F04 · P2 · acceptance-observation · Lỗi dựng kho vẫn được chấm như assertion

T:21474–21492 gọi _d1106_kho và chuẩn bị tệp trước khi phân loại rc. T:9466 trở đi dùng _g ở T:7871, có thể ném khi Git không khởi động hoặc trả lỗi. T:9294–9307 chuyển lỗi thường thành str, T:5575–5577 xếp GIET. Trước khi gọi CLI, tiêm lần lượt OSError và CalledProcessError(128) ngay tại T._g cho bản sao H2 nguyên vẹn. Mỗi lượt N1 có 15/15 str, đều được _phan_loai_giet ghi GIET. Không có assertion nào về D4. N2 và ca tiêm dùng _sr_kho_nho, cả hai trả _TinDungGia đúng. Đã loại cả 30 tín dụng giả của phép thử hạ tầng khỏi điểm N3.

Đối chứng nền bằng `GIT_DEFAULT_HASH=sha256` trên bản sao nguyên vẹn tạo kho Git OID 64. Bốn ID N2, tiêm, n1_dung, n1_1554 đều bị xếp GIET. Hai ca CLI rc 12 chỉ thiếu D1 vì bốn OID M8 sai độ dài, tiêm không tới lệnh. Với `GIT_DEFAULT_HASH=sha1` cả bốn trả None. Đây là giới hạn fixture cho hợp đồng OID40. Không đề xuất mở rộng định dạng OID trong sản phẩm.

**Đề nghị** tách sự cố chuẩn bị khỏi assertion hành vi ngay tại nhóm ca #1985. Ghim định dạng SHA-1 trong phạm vi kho thử hoặc xác nhận đúng OID40 trước khi chấm. Chuyển lỗi dựng kho, ghi tệp và khởi chạy thành CliSapDo có nguyên nhân. Chạy lại cả hai lỗi _g và đối chứng nền, đòi không có tín dụng trước D4. Giữ A05, D14, D16–17 và assertion không ném của N2 có tác dụng. Không bắt rộng quanh cả phần so dẫn đến che lỗi thật.

**Độ nhạy mới của phép so.** C01, C02, C05 ở bảng dưới giữ nguyên mã, nhóm, bước và argv nhưng thay chi tiết lời giải thích, lần lượt làm 1, 8, 3 ID đỏ. C03 và C04 vẫn xanh. So nguyên văn là lựa chọn đã ghi tại issuecomment-8109848175, chặt hơn hợp đồng về lời văn. Đây là chi phí bảo trì, không coi ba thay đổi trung tính là ba lỗi Q1 hay cộng điểm giết. Nếu tách lời văn khỏi hành vi, vẫn cần so nguyên mã, phân biệt hash với path khi cùng KĐĐ và không nới thành startswith cho hai mã Do.

## N3 · nghĩa vụ 1 · cách chấm

**130 biến thể hành vi, 118 giết, 12 sống, 0 chỉ có tín dụng giả, 0 chưa đo được.** Phạm vi gồm điều kiện, thứ tự, điểm dừng, nguồn, lệnh Git, phép băm, kết nối và dòng D4. Tách 5 đối chứng trung tính. Đây là tập đo cụ thể, không khẳng định vét cạn.

| Nhóm | Biến thể | Giết | Sống | Cặp biến thể–ID | Xanh | Assertion đỏ | _TinDungGia loại |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tất cả ID biến thể của lượt 1 | 114 | 114 | 0 | 1938 | 1669 | 267 | 2 |
| X01–16 | 16 | 4 | 12 | 272 | 258 | 14 | 0 |
| Tổng hành vi | 130 | 118 | 12 | 2210 | 1927 | 281 | 2 |
| C01–05, tách riêng | 5 | — | — | 85 | 73 | 12 | 0 |

- Đã xác minh byte P và T trùng `git show HEAD:tệp`. Mỗi biến thể dùng thư mục tạm riêng, chép cả `.claude/dev`, chỉ sửa P bản sao, giữ T tại H2 và G của clone. Dùng `T.chay_suite(script_ban_sao, tmp, tap_17_ID)` như đối chứng. Tắt bytecode. Trình đo bằng Python 3 cho cả ba nhóm rc 0. Đã so tập ID và loại kết quả, không lấy rc trình đo làm điểm. Chỉ dùng đường dẫn bất thường có sẵn trong bảng, đối chứng khoảng trắng chuyển vị trí khoảng trắng của b2_khoang.
- Chỉ chấm str có AssertionError đúng tính chất. N2 ở T:21373–21391 chủ động bắt ngoại lệ của chính P để kiểm hợp đồng không ném. A01, A06, H01, P01, R01 có điểm từ assertion này. 113 biến thể khác có assertion sai giá trị hoặc dấu vết. B12 lấy ls_hai. Hai _TinDungGia là CLI khong_khoa của A01 và null của R01 đều rc 1, đã loại, không cần miễn vì có assertion N2 độc lập. Kiểm soát lỗi fixture nêu ở F04 tách khỏi 2210 cặp.
- Đọc cột ca theo quy ước N2 = `sr1985_n2_dong_nhat_bo_thu`, I = `sr1985_tiem_loi_git`, các hậu tố khác ghép sau `sr1985_n1_`. Ghi một ca phân biệt cho mỗi biến thể bị giết. Cùng ID đạt nghĩa là chính ca đó trả None trên H2 và bản sao không sửa. Đối với hàng sống, quyết định là vá theo ID ghi trong hàng, chưa có miễn N3.

### N3.1 · 114 biến thể kế thừa


#### Có và vắng khóa

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| A01 · 4368 | `vắng spec_ref → None` | bỏ | N2 · vang_khoa · bắt KeyError | giết · loại CLI rc 1 | cùng ID đạt |
| A02 · 4368 | `"spec_ref" not in ls` | `not ls.get("spec_ref")` | N2 · b3_null | giết | cùng ID đạt |
| A03 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_hash" not in ls` | N2 · b1_vang | giết | cùng ID đạt |
| A04 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_path" not in ls` | N2 · b2_vang | giết | cùng ID đạt |
| A05 · 4369 | `return None` | `return "KHÔNG ĐO ĐƯỢC"` | khong_khoa · rc 12 | giết | cùng ID đạt |
| A06 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls and "spec_sha256_required" not in ls` | N2 · vang_khoa_co_req · bắt KeyError | giết | cùng ID đạt |

#### Hash

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| H01 · 4371 | `type(bam) is str and` | bỏ vế | N2 · b1_so · bắt TypeError | giết | cùng ID đạt |
| H02 · 4371 | `and re.fullmatch(r"[0-9a-f]{64}", bam)` | bỏ vế | N2 · b1_hoa | giết | cùng ID đạt |
| H03 · 4371 | `re.fullmatch` | `re.match` | N2 · b1_xuong_dong | giết | cùng ID đạt |
| H04 · 4371 | `0-9a-f` | `0-9A-Fa-f` | N2 · b1_hoa | giết | cùng ID đạt |
| H05 · 4371 | `{64}` | `{63,65}` | N2 · b1_63 | giết | cùng ID đạt |
| H06 · 4371 | `[0-9a-f]` | `[a-z0-9]` | N2 · b1_g | giết | cùng ID đạt |
| H07 · 4372 | `KĐĐ · hash` | `return None` | N2 · b1_hoa | giết | cùng ID đạt |
| H08 · 4371 | `kiểu bam sai → bác` | `kiểu sai → None` | N2 · b1_so | giết | cùng ID đạt |

#### Đường dẫn

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| P01 · 4373 | `type(duong) is str and` | bỏ vế | N2 · b2_so · bắt AttributeError | giết | cùng ID đạt |
| P02 · 4373 | `duong == duong.strip() and` | bỏ vế | N2 · b2_khoang | giết | cùng ID đạt |
| P03 · 4373 | `"\\" not in duong and` | bỏ vế | N2 · b2_cheo | giết | cùng ID đạt |
| P04 · 4373 | `and not re.search(r"[\x00-\x1f\x7f-\x9f]", duong)` | bỏ vế | N2 · b2_c0 | giết | cùng ID đạt |
| P05 · 4373 | `\x00-\x1f` | bỏ vế | N2 · b2_c0 | giết | cùng ID đạt |
| P06 · 4373 | `\x7f-\x9f` | bỏ vế | N2 · b2_7f | giết | cùng ID đạt |
| P07 · 4373 | `\x7f-\x9f` | `\x80-\x9f` | N2 · b2_7f | giết | cùng ID đạt |
| P08 · 4373 | `\x7f-\x9f` | `\x7f` | N2 · b2_c1 | giết | cùng ID đạt |
| P09 · 4374 | `tập thành phần cấm` | `bỏ ""` | N2 · b2_rong | giết | cùng ID đạt |
| P10 · 4374 | `tập thành phần cấm` | `bỏ "."` | N2 · b2_cham | giết | cùng ID đạt |
| P11 · 4374 | `tập thành phần cấm` | `bỏ ".."` | N2 · b2_cham_cham | giết | cùng ID đạt |
| P12 · 4374 | `kiểm đủ tập thành phần cấm` | bỏ | N2 · b2_cham_cham | giết | cùng ID đạt |
| P13 · 4375 | `KĐĐ · path` | `return None` | N2 · b2_cham_cham | giết | cùng ID đạt |
| P14 · 4373 | `kiểu duong sai → bác` | `kiểu sai → None` | N2 · b2_so | giết | cùng ID đạt |

#### Ref và check-ref-format

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| R01 · 4376 | `if type(ref) is str else None` | bỏ vế | N2 · b3_null · bắt TypeError | giết · loại CLI rc 1 | cùng ID đạt |
| R02 · 4376 | `regex Q1.3` | `re.fullmatch(r"(.+)@(.+)", ref)` | N2 · b3_1554 | giết | cùng ID đạt |
| R03 · 4376 | `refs/heads/` | `refs/[^/]+/` | N2 · b3_khong_heads | giết | cùng ID đạt |
| R04 · 4376 | `cấm \s trong regex` | bỏ vế | N2 · b3_nbsp | giết | cùng ID đạt |
| R05 · 4376 | `cấm @ trong phần nhánh` | bỏ vế | N2 · b3_a_cong | giết | cùng ID đạt |
| R06 · 4376 | `cấm dấu hai chấm trong regex` | bỏ vế | N2 · b3_hai_cham | giết | cùng ID đạt |
| R07 · 4376 | `cấm dấu chéo ngược trong regex` | bỏ vế | N2 · b3_cheo | giết | cùng ID đạt |
| R08 · 4376 | `{40}` | `{39,40}` | N2 · b3_oid_ngan | giết | cùng ID đạt |
| R09 · 4376 | `[0-9a-f]` | `[0-9a-fA-F]` | N2 · b3_oid_hoa | giết | cùng ID đạt |
| R10 · 4376 | `re.fullmatch` | `re.match` | N2 · b3_hau_to | giết | cùng ID đạt |
| R11 · 4377 | `_git_do(root, "check-ref-format", m[1])[0]` | `0` | N2 · nhan | giết | cùng ID đạt |
| R12 · 4378 | `(0, 1)` | `(0,)` | N2 · b3_null | giết | cùng ID đạt |
| R13 · 4378 | `(0, 1)` | `(0, 1, 128)` | I · ref_128 | giết | cùng ID đạt |
| R14 · 4378 | `(0, 1)` | `(0, 1, -1)` | N2 · b3_nul | giết | cùng ID đạt |
| R15 · 4378 | `rc ngoài (0,1) → KĐĐ` | bỏ | N2 · b3_nul | giết | cùng ID đạt |
| R16 · 4379 | `KĐĐ · rc ref` | `return None` | N2 · b3_nul | giết | cùng ID đạt |
| R17 · 4381 | `spec_ref_sai` | `spec_hash_lech` | N2 · b3_null | giết | cùng ID đạt |
| R18 · 4376 | `[^\s@:\\]+` | `[a-zA-Z0-9_./-]+` | N2 · b3_x01 | giết | cùng ID đạt |
| R19 · 4376 | `[0-9a-f]` | `[a-z0-9]` | N2 · b3_oid_g | giết | cùng ID đạt |
| R20 · 4376 | `re.fullmatch` | `re.search` | N2 · b3_tien_to | giết | cùng ID đạt |
| R21 · 4380 | `if rc:` | `if not m:` | N2 · b3_format | giết | cùng ID đạt |
| R22 · 4376 | `kiểu ref sai → bác` | `kiểu sai → None` | N2 · b3_null | giết | cùng ID đạt |

#### Hash bắt buộc

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| Q01 · 4382 | `ls.get("spec_sha256_required", bam)` | `ls.get("spec_sha256_required")` | N2 · nhan | giết | cùng ID đạt |
| Q02 · 4382 | `ls.get("spec_sha256_required", bam)` | `(ls.get("spec_sha256_required") or bam)` | N2 · b4_null | giết | cùng ID đạt |
| Q03 · 4382 | `kiểm required` | bỏ | N2 · b4_null | giết | cùng ID đạt |
| Q04 · 4383 | `spec_hash_lech` | `spec_ref_sai` | N2 · b4_null | giết | cùng ID đạt |
| Q05 · 4382 | `!=` | `is not` | N2 · nhan_req_bang | giết | cùng ID đạt |
| Q06 · 4383 | `spec_hash_lech` | `spec_hash_lech_khac` | N2 · b4_null | giết | cùng ID đạt |
| Q07 · 4383 | `required bằng → Q1.5` | `required bằng → None` | N2 · b5_req_vang | giết | cùng ID đạt |

#### Nguồn, loại, mode, rc và byte

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| B01 · 4384 | `cat-file -t và kiểm kết quả` | bỏ | N2 · nhan | giết | cùng ID đạt |
| B02 · 4385 | `rc != 0 or` | bỏ vế | I · loai_am | giết | cùng ID đạt |
| B03 · 4385 | `or loai.strip() != b"commit"` | bỏ vế | N2 · b5_tree | giết | cùng ID đạt |
| B04 · 4385 | `!= b"commit"` | `not in (b"commit", b"tag")` | N2 · b5_tag | giết | cùng ID đạt |
| B05 · 4385 | `!= b"commit"` | `not in (b"commit", b"tree")` | N2 · b5_tree | giết | cùng ID đạt |
| B06 · 4385 | `!= b"commit"` | `not in (b"commit", b"blob")` | N2 · b5_blob | giết | cùng ID đạt |
| B07 · 4387 | `"--literal-pathspecs",` | bỏ vế | N2 · nhan | giết | cùng ID đạt |
| B08 · 4387 | `"-z",` | bỏ vế | N2 · nhan | giết | cùng ID đạt |
| B09 · 4387 | `m[2]` | `"HEAD"` | N2 · nhan | giết | cùng ID đạt |
| B10 · 4389 | `rc == 0 and` | bỏ vế | I · ls_am | giết | cùng ID đạt |
| B11 · 4389 | `len(muc) == 1` | `len(muc) >= 1` | I · ls_hai | giết | cùng ID đạt |
| B12 · 4389 | `and len(muc) == 1` | bỏ vế | I · ls_hai | giết | cùng ID đạt |
| B13 · 4389 | `100644\|100755` | `100644` | N2 · nhan_100755 | giết | cùng ID đạt |
| B14 · 4389 | `100644\|100755` | `100755` | N2 · nhan | giết | cùng ID đạt |
| B15 · 4389 | `100644\|100755` | `[0-9]{6}` | N2 · b5_symlink | giết | cùng ID đạt |
| B16 · 4389 | `100644\|100755` | `100644\|100755\|120000` | N2 · b5_symlink | giết | cùng ID đạt |
| B17 · 4389 | `blob` | `[a-z]+` | I · ls_kieu | giết | cùng ID đạt |
| B18 · 4389 | `(?:100644\|100755) blob` | `[0-9]{6} [a-z]+` | N2 · b5_thu_muc | giết | cùng ID đạt |
| B19 · 4393 | `kiểm rc cat-file blob` | bỏ | I · blob_am_khop | giết | cùng ID đạt |
| B20 · 4393 | `!= 0` | `< 0` | I · blob_1_lech | giết | cùng ID đạt |
| B21 · 4393 | `!= 0` | `> 0` | I · blob_am_khop | giết | cùng ID đạt |
| B22 · 4395 | `so sha256 blob` | bỏ | N2 · b5_bam_lech | giết | cùng ID đạt |
| B23 · 4396 | `spec_hash_lech` | `spec_ref_sai` | N2 · b5_bam_lech | giết | cùng ID đạt |
| B24 · 4386 | `KĐĐ · commit` | `return None` | N2 · b5_vang | giết | cùng ID đạt |
| B25 · 4391 | `KĐĐ · ls-tree` | `return None` | N2 · b5_tep_vang | giết | cùng ID đạt |
| B26 · 4394 | `KĐĐ · rc blob` | `return None` | I · blob_am_khop | giết | cùng ID đạt |
| B27 · 4385 | `rc != 0` | `rc < 0` | I · loai_128 | giết | cùng ID đạt |
| B28 · 4389 | `rc == 0` | `rc <= 0` | I · ls_am | giết | cùng ID đạt |
| B29 · 4387 | `m[2]` | `"refs/heads/master"` | N2 · nhan | giết | cùng ID đạt |
| B30 · 4387 | `ls-tree OID ghim` | `thử thêm HEAD khi stdout rỗng` | N2 · b5_tep_vang | giết | cùng ID đạt |
| B31 · 4393 | `rc blob rồi so băm` | `so băm rồi rc` | I · blob_1_lech | giết | cùng ID đạt |
| B32 · 4384 | `m[2]` | `"HEAD"` | N2 · nhan | giết | cùng ID đạt |
| B33 · 4395 | `hashlib.sha256(b)` | `hashlib.sha256(b.rstrip())` | N2 · nhan | giết | cùng ID đạt |
| B34 · 4387 | `"--",` | bỏ vế | N2 · nhan | giết | cùng ID đạt |
| B35 · 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|040000) (?:blob\|tree)` | N2 · b5_thu_muc | giết | cùng ID đạt |
| B36 · 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|160000) (?:blob\|commit)` | N2 · b5_gitlink | giết | cùng ID đạt |

#### Đổi chỗ hai bước kề nhau

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| O01 · 4371 | `Q1.1 → Q1.2` | `Q1.2 → Q1.1` | N2 · o12 | giết | cùng ID đạt |
| O02 · 4373 | `Q1.2 → Q1.3` | `Q1.3 → Q1.2` | N2 · o23 | giết | cùng ID đạt |
| O03 · 4376 | `Q1.3 → Q1.4` | `Q1.4 → Q1.3` | N2 · o34 | giết | cùng ID đạt |
| O04 · 4382 | `Q1.4 → Q1.5` | `Q1.5 → Q1.4` | N2 · o45 | giết | cùng ID đạt |

#### Vị trí gọi và kết quả D4

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| D01 · 4435 | `gọi và ghi D4 spec_ref` | bỏ | 1554 · rc 0 | giết | cùng ID đạt |
| D02 · 4435 | `gọi trong if not sai` | `đưa cả 2 dòng ra sau khối` | d1_sai · lệch dòng | giết | cùng ID đạt |
| D03 · 4435 | `if (ly_do` | `elif (ly_do` | kep · lệch dòng | giết | cùng ID đạt |
| D04 · 4436 | `D4 spec_ref:` | `D3 spec_ref:` | 1554 · lệch dòng | giết | cùng ID đạt |
| D05 · 4436 | `D4 spec_ref:` | `D4 ref:` | 1554 · lệch dòng | giết | cùng ID đạt |
| D06 · 4435 | `is not None:` | `is not None and not ly_do.startswith("KHÔNG ĐO ĐƯỢC"):` | kdd · rc 0 | giết | cùng ID đạt |
| D07 · 4435 | `is not None:` | `is not None and "spec_sha256_required" not in ls:` | req_null · rc 0 | giết | cùng ID đạt |
| D08 · 4435 | `if (ly_do` | `if not thieu and (ly_do` | kep · lệch dòng | giết | cùng ID đạt |
| D09 · 4436 | `{ly_do}` | `luôn in spec_ref_sai` | 1554 · lệch dòng | giết | cùng ID đạt |
| D10 · 4436 | `{ly_do}` | `{ly_do}\nD4 thêm` | mien_kep · lệch dòng | giết | cùng ID đạt |
| D11 · 4435 | `is not None:` | `is not None and ls.get("spec_ref") is not None:` | null · rc 0 | giết | cùng ID đạt |
| D12 · 4436 | `1 dòng D4 spec_ref` | `lặp 2 lần` | 1554 · lệch dòng | giết | cùng ID đạt |
| D13 · 4435 | `if (ly_do` | `if bb["landed"] and (ly_do` | d2_sai · lệch dòng | giết | cùng ID đạt |
| D14 · 4436 | `spec_ref_sai` | `spec_ref_sai_v2` | 1554 · lệch dòng | giết | cùng ID đạt |
| D15 · 4436 | `giữ KĐĐ tại D4` | `D4 KĐĐ → spec_ref_sai` | kdd · lệch dòng | giết | cùng ID đạt |
| D16 · 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stderr` | 1554 · lệch dòng | giết | cùng ID đạt |
| D17 · 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stdout` | 1554 · lệch dòng | giết | cùng ID đạt |

### N3.1 · 16 biến thể bổ sung

Cột ca của biến thể sống ghi phép đo bổ sung của reviewer (ký hiệu †). Cả 17 ID chính thức đều xanh trên từng biến thể sống. Phép đo † chứng minh khác biệt nhưng không cộng điểm giết. Số sau dấu / là số lệnh Git do hàm gọi.

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| X01 · 4371 | `{64}` | `{64,65}` | † hash 65 hex → spec_hash_lech/4 | sống · vá F01 | KĐĐ/0 |
| X02 · 4373 | `strip()` | `rstrip()` | † khoảng trắng đầu → KĐĐ/3 | sống · vá F01 | KĐĐ/0 |
| X03 · 4376 | `str và regex` | `thêm ref.isascii()` | † nhánh đúng có dấu → spec_ref_sai/0 | sống · vá F01 | None/4 |
| X04 · 4382 | `so required trực tiếp` | `str(required).lower() trước so` | † required viết hoa → None/4 | sống · vá F01 | spec_hash_lech/1 |
| X05 · 4393 | `tính băm sau rc` | `tính digest trước rc, so sau` | † đếm sha256 khi rc −1, 1, 128 → 1 mỗi lần | sống · vá F02 | 0 mỗi lần |
| X06 · 4435 | `gọi không phụ thuộc required` | `chỉ gọi nếu get(required) is None` | † CLI b4_khac → rc 0 | sống · vá F03 | rc 12, lệch hash |
| X07 · 4435 | `gọi khi D1 đạt` | `thêm điều kiện ls.get("spec_hash")` | † CLI b1_vang → rc 0 | sống · vá F03 | rc 12, KĐĐ |
| X08 · 4422 | `gọi trong if not sai` | `gọi trước if, ghi lỗi vẫn bên trong` | † đếm gọi khi thiếu revision → 1, rc 12 | sống · vá F03 | 0, rc 12 |
| X09 · 4393 | `rc != 0` | `rc != 0 and b` | † blob rc 128, stdout rỗng → băm 1, spec_hash_lech | sống · vá F02 | băm 0, KĐĐ |
| X10 · 4387 | `duong` | `duong.lower()` | † Case.md → KĐĐ/3 | sống · vá F02 | None/4 |
| X11 · 4395 | `băm byte gốc` | `đổi CRLF thành LF trước băm` | † blob CRLF, băm đúng → spec_hash_lech/4 | sống · vá F02 | None/4 |
| X12 · 4384 | `m[2]` | `m[2][:12]` | N2 · nhan | giết | cùng ID đạt |
| X13 · 4377 | `m[1]` | `m[1].lower()` | † refs/heads/Test.LOCK → spec_ref_sai/1 | sống · vá F01 | None/4 |
| X14 · 4387 | `duong` | `luôn ops/specs/s.md` | N2 · nhan_100755 | giết | cùng ID đạt |
| X15 · 4392 | `OID blob đủ` | `OID blob rút còn 12 ký tự` | N2 · nhan | giết | cùng ID đạt |
| X16 · 4382 | `!= bam` | `== bam` | N2 · nhan | giết | cùng ID đạt |

### Đối chứng trung tính về ngữ nghĩa Q1–Q2

Chạy riêng các phép đổi tương đương với hợp đồng. Không đưa chúng vào tử hoặc mẫu đột biến sai hành vi. Màu đỏ ở đây đo độ nhạy của phép so.

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H2 |
|---|---|---|---|---|---|
| C01 · 4372 | của lease | trong lease ở lý do hash | N2 · b1_hoa | 1 ID đỏ | 17/17 đạt |
| C02 · 4381 | của lease | trong lease ở lý do ref | N2 · b3_null | 8 ID đỏ | 17/17 đạt |
| C03 · 4436 | khoảng trắng đơn | tăng khoảng trắng giữa các từ | 17/17 đạt | tương đương, xanh | 17/17 đạt |
| C04 · 4385 | rc != 0 | rc với rc nguyên | 17/17 đạt | tương đương, xanh | 17/17 đạt |
| C05 · 4386 | in đủ OID | chỉ in 12 ký tự đầu trong lý do KĐĐ | N2 · b5_vang | 3 ID đỏ | 17/17 đạt |

## Bảng lớp · ADR-0068 Q1, ADR-0060 M1–M2

Nguồn mỗi hàng là H1 (ma, 1) → H2 (ma, 2), theo OID đầy đủ ở đầu báo cáo. 5 ID đối chiếu, 4 finding mở thuộc 2 lớp. 12 đột biến sống là các biểu hiện của F01–F03. Lỗi chấm điểm hạ tầng thuộc F04. Giữ các slug cũ, không có lớp mới hoặc tái mở.

| class_slug | ID lượt này · phạm vi quét | Trạng thái · mức cao nhất | Hướng chung và phép kiểm đóng lớp |
|---|---|---|---|
| spec-ref-acceptance-coverage | F01, F02, F03 · toàn bộ Q1.1–5, vắng khóa, thứ tự, Git, CLI D4 | mo · P2 | Bổ sung các cặp đầu vào phân biệt hai phía của điều kiện, đo cả thao tác băm và gọi hàm. Q1 cần kiểm trực tiếp, Q2 cần chạy qua CLI vì bộ gọi có thể bỏ qua hàm. Giữ 114 ca đột biến cũ và bắt đủ X01–16 bằng assertion đúng nguyên nhân, hoặc có miễn cụ thể. |
| acceptance-observation | F04 · cả hai luồng, mã, rc, lỗi dựng kho và nền, đối chứng trung tính | mo · P2 | Tách lỗi chuẩn bị khỏi assertion của chính ca. Đòi không ghi nhận giết khi _g lỗi hoặc fixture sai định dạng, vẫn phân biệt đầy đủ dòng D4, mã sai và CLI sập. |
| ruff-baseline-drift | Không có ID mở, trước là F05 · cả 16 chẩn đoán | dong · — | Áp miễn đúng B, giữ so đa tập nguyên thông báo. Đã đóng bằng số đo N4. |

**Hội tụ và dừng.** U gồm 3 lớp mở của lượt 1, F chỉ có ruff-baseline-drift. Tỷ lệ đóng lớp 1/3 = 33,33%. Mới có một chuyển tiếp cùng loại dưới 50%. Theo §5b, sổ issuecomment-8109848175 và ADR-0069 Q4, mỗi lớp còn mở tăng một lần từ 3 lên **4**, chưa tới lần 5. Cần mục sổ `xet_lai_cach_lam` mới neo chính lượt này cho cả hai lớp, có thể ghi chung theo Q6. Các dòng kết quả tương ứng là

- `lop=spec-ref-acceptance-coverage loai=ma luot=2`
- `lop=acceptance-observation loai=ma luot=2`

F01–F04 giữ ID và đã xuất hiện ở cả hai verdict. Trên đường state, chốt độc lập `same_failure_limit` của `record-review` thắng khi đếm cùng ID đến 2, khi đó phải dừng và bàn giao theo Q4 và P:3364–3372. Không suy trạng thái máy từ hai tệp verdict. Mục sổ lớp không miễn chốt này. Lượt offline không ghi sổ lên Issue, không chuyển state.

## Kết luận

**changes_requested** tại H2. Mở 0 P0, 0 P1, 4 P2 và 0 P3. N1 đủ tình huống tối thiểu, N2 đạt trên kho và môi trường đã đo, N3.1 còn 12 biến thể sống và lỗi chấm điểm fixture, N4 đạt theo miễn. Chưa phát hiện lỗi chức năng trên P nguyên bản qua các phép thử trên.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu đóng hai lớp P2 và approval, Windows required tại bước 2, M9/K7 hoặc miễn hợp lệ, các bằng chứng CI, connector và duyệt merge trên đúng SHA. Toàn suite ngoài nhóm sr1985, các cổng trước push, Windows và CI đều not_run ở đây.

## Kiểm tra cuối

- `python3 clone/.claude/dev/packet_loop.py kiem-verdict runs/6b46003d/ket-qua.json --truoc luot1/ma-1.json` trả rc 0, HỢP LỆ, ma-2 changes_requested. Đối chiếu lại 135 ID bảng đo với dữ liệu từng ca, đủ 114 cũ, 16 mới, 5 đối chứng. Bảng phân loại khớp 5 ID và slug trong JSON.
- Đầu và cuối, `git status --porcelain --ignored --untracked-files=all`, `git diff --exit-code`, `git diff --cached --exit-code` và `git diff --check 5ffa0ac..HEAD` sạch, rc 0. HEAD, tree, cha và băm đặc tả không đổi. SHA-256 danh sách index từ `git ls-files -s` là `d4f897a0307dbc98708149045e14112cfc69ae699d9b725f25ec25c6bb867a92`. Với `git ls-files --cached --others -z` sắp theo byte rồi băm nội dung từng tệp và băm danh sách, cả hai mốc cho `9a129b5a435a1790b3c582e0f242ffd915099f063cce623d72ed5b911d49af29`. So hai mốc chỉ xác nhận không có thay đổi quan sát được ở hai đầu. Không đẩy nhánh hay gọi dịch vụ ngoài. Các remote fixture là kho Git tạm trên máy.

KET_LUAN: changes_requested
