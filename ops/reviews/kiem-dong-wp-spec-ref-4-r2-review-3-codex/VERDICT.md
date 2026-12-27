# Review mã lượt 3 · kiem-dong-wp-spec-ref-4 · r2 · #1985

## Đối tượng và phạm vi

- H3, `reviewed_sha` = `1c43b0b0223992cee2753667ef19204732d37815`, detached, tree `5d207af65ba09d46fc14f45428ee26af3687bd1b`. H2 = `6b586aa169e96dfdcc5c8af93111ebac1f991da3`. H1 = `16771de3aa0cc7fce72bf54e229d0a98b8db7f94`.
- Nền B = `5ffa0ac99a422550e68fe8f741a25913b918bb5d`, cha H1 và merge-base của B với H3. C = `208b803df8d413d38f8573ee4e435879140b2f1f` (continuation_base), tổ tiên B. Ref động `origin/master` tại phiên này là `fa8ba864155daa9a50d843db01b4c79cdffbd78e`. Đo theo B đã ghim trong yêu cầu và miễn N4. `git -C clone rev-parse HEAD HEAD^{tree} HEAD^ HEAD^^ HEAD^^^ origin/master`, `git merge-base 5ffa0ac HEAD`, `git merge-base --is-ancestor 208b803 5ffa0ac` và `sha256sum spec.md` đều rc 0. Băm khớp `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51`.
- Reviewer Codex GPT-6 theo phiên, provider `openai_codex`, model_family `openai`, execution_surface `codex_cli`, transport `machine`, run `27760bb5379b47cc8d8a8ea544d65d28` theo run.json. Model và effort thực phục vụ từng request, identity executor và generation ngoài hồ sơ offline đều KHONG_DO_DUOC. Không xác nhận assurance hay trạng thái GitHub. Sandbox workspace-write, giữ clone chỉ đọc trong thao tác. Tắt bytecode, cache Ruff và ghi tùy chọn của Git. Scratch và mọi bản sao đột biến bên ngoài clone.
- Linux, Git 2.43.0, core.abbrev=7, Python 3.13.18. Gọi P = `.claude/dev/packet_loop.py`, T = `.claude/dev/packet_loop_test.py`, G = `ops/kiem_dong_wp_gate.py`. Dòng theo H3. `git diff --stat 5ffa0ac..HEAD` chỉ P +38 và T +313. `git diff --stat HEAD^..HEAD` chỉ T +130/−58. `git diff --numstat 208b803..HEAD` giới hạn P,T cho +56/−7 và +349/−0, tổng 405 ≤ 450. `ops.lease_publish._tinh_lop_tu_write_set` trên cặp đường dẫn trả `sensitive`. Các lệnh trên rc 0.

## M3 · N5

**Windows required, dừng ở bước 2.** Bước 1 không khớp vì thay mã và test, ngoài làn lưu trữ M8. Bước 2 khớp cả hai đường dẫn `.claude/dev/**`, các dòng thêm có `subprocess`, `encoding=` và khai báo `windows: required`. Lượt Windows local và Windows CI đều **not_run** tại đây. M4 yêu cầu clone nền riêng, nhập bundle, đối chiếu commit, tree và cha trước khi chạy. M3(a) chạy nền và ứng viên cùng máy trong cùng một lệnh, đủ ID và kết quả mọi test bắt buộc kể cả các ca mới trên ứng viên, không lỗi setup, thiếu, bỏ qua hay chạy 0 ca. Sau đó (b) tập ID đỏ ứng viên phải nằm trong tập đỏ nền, (c) ca đỏ thuộc write set do chủ kho quyết. Ngoại lệ #1748 không áp dụng.

N3 nghĩa vụ 2 **not_run**. Diff chạm M9, cần `full_mutant_audit` theo K7 trước merge trên đúng SHA hoặc miễn hợp lệ. Bảng N3 trong review này chỉ đo nghĩa vụ 1.

Đối chiếu tự động bằng `P._phan_loai_windows(root, B, H3, spec_bytes)` ở P:3466 trả `required`, rc trình đo 0.

## N4 · F05 đã đóng ở lượt 2

Chạy `python3 -m ruff --version` (rc 0, 0.17.8) và `RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py`. Lần lượt trích bằng `git show SHA:tệp` lên cùng hai đường dẫn tạm, so nguyên đa tập (code, filename, message). Chạy thêm trên đúng clone H3, kết quả khớp bản trích theo đường dẫn tương đối, mã, thông báo, dòng, cột. Trình so rc 0.

| Mốc | rc lint | P · F841 | T · F401 / F541 / F811 | Tổng | H3 thêm / mất |
|---|---:|---:|---:|---:|---:|
| C | 1 | 3 | 8 / 2 / 3 | 16 | 3 / 3 |
| B | 1 | 3 | 8 / 2 / 3 | 16 | 0 / 0 |
| H3 | 1 | 3 | 8 / 2 / 3 | 16 | 0 / 0 |

Lint tuyệt đối **failed**, tiêu chí delta N4 **đạt theo miễn** của chủ kho #1985 issuecomment-8109977596. Chỉ so C mới lệch ba thông báo F811 về `lock_fd` do số dòng gốc 13131 → 13167, 13607 → 13643, 13755 → 13791, cả ba đã có ở B. Giữ F05 · `ruff-baseline-drift` đóng. Pin/probe trong workflow **not_run**. F05 không thuộc tập đối chiếu H2 → H3 theo ADR-0069 Q5.

## Review toàn diff · Q1–Q4

Đã xem `git diff 5ffa0ac..HEAD` và `git diff HEAD^..HEAD`, so P với G ở C. `git diff --exit-code 208b803..HEAD -- ops/kiem_dong_wp_gate.py` rc 0. KĐĐ viết tắt cho `KHÔNG ĐO ĐƯỢC`. Trên H3 nguyên vẹn, chưa thấy khác biệt chức năng trái đặc tả trong các phép đo bên dưới.

| Quyết định | Dòng P · G | Kết quả đối chiếu |
|---|---|---|
| Vắng khóa | P 4368–4370 · G 372–387 | P trả None, không chạy Git, cả khi required khác. G dò nguồn khác và trả KhongDoDuoc ở kho thử. Đây là ngoại lệ được Q1 chỉ định. |
| Q1.1 | P 4371–4372 · G 68–69, 373–374 | Cùng đòi đúng str và fullmatch 64 ký tự hex thường ASCII. Thiếu, sai kiểu, thừa LF hoặc sai dạng dừng ở hash. |
| Q1.2 | P 4373–4375 · G 72–73, 375–376 | Kiểm str, strip hai mép, dấu chéo ngược, C0, DEL, C1 và các thành phần cấm. Trên str, đổi thứ tự strip và các phép kiểm nội dung thuần trong cùng bước giữ nguyên kết quả. |
| Q1.3 | P 4376–4381 · G 377–380, 134–148 | Đòi đúng namespace, phần nhánh không rỗng, OID40 hex thường, đúng toàn chuỗi. Không khớp dừng trước Git. Khớp thì check-ref-format, rc 0 đi tiếp, 1 cho spec_ref_sai, rc khác cho KĐĐ. Không buộc ref tồn tại. |
| Q1.4 | P 4382–4383 · G 381–382 | So giá trị, vắng lấy mặc định bằng hash. Null hoặc chuỗi khác dừng với spec_hash_lech. Bằng nhưng khác đối tượng vẫn đi tiếp. |
| Q1.5 | P 4384–4397 · G 338–347, 383, 388–395 | Chỉ đọc ở OID ghim. Đòi commit, ls-tree literal -z đúng một blob mode 100644 hoặc 100755, đọc thành công mới băm byte. P tách stdout ls-tree trước xét rc nhưng không dùng mục khi rc sai. Sai loại, mode, số mục hay lỗi lệnh đều KĐĐ. Lệch băm cho spec_hash_lech. |
| Q2 | P 4417–4457, 3528–3544 | D1 đạt mới vào khối ở 4422. Điều kiện lease cũ và lời gọi ở 4435 độc lập. Lý do khác None thêm một dòng D4 spec_ref. Hai lỗi cùng mã đi qua cơ chế miễn D4 hiện hữu. |
| Q3–Q4 | B..H3, G 811–820 | Chỉ P và T thay đổi. Bộ thu vẫn đọc đặc tả trước cổng. Không sửa workflow, lease cũ, mã miễn, kiem-merge, ADR hay tài liệu. Miễn D4 tại CLI và miễn bước mở lại WP của workflow vẫn riêng. |

Đọc thêm P:2614–2624, 3413 và G:134–148, 166. Ghi YAML rồi nạp bằng cả hai bộ đọc, lần lượt đổi từng trường hash, path, ref, required thành null, bool, int, float, hai list, hai dict, bytes và set. Cả 40 cặp mapping giống nhau, P không ném. Từng nhóm mười mẫu lần lượt cho KĐĐ, KĐĐ, spec_ref_sai, spec_hash_lech, khớp G. Tiêm ValueError, OSError, TimeoutExpired ở `subprocess.run` theo từng vị trí trong bốn lệnh của hàng nhận. Cả 12 phép thử dừng ở đúng lệnh, rc −1, KĐĐ, không băm. Hàm mới không bắt rộng. Phép tiêm kiểm xử lý lỗi, chưa đo thời gian chờ thực hay vét cạn mọi mapping.

## N1 · chạy nguyên bản và kiểm đầu ra

Trong clone, chạy `PYTHONDONTWRITEBYTECODE=1 python3`, nhập T từ `.claude/dev` và gọi `T.chay_suite(T.CANONICAL, tmp, {n for n, _ in T.CASES if n.startswith("sr1985")})`. Rc trình chạy 0, 12,63 giây ở lượt đầu, 21/21 None, 0 failed, 0 skipped. Cảnh báo SyntaxWarning ở T:3851 nằm ngoài diff. Bản sao nguyên vẹn 21/21. Chạy lại bản sao với `GIT_DEFAULT_HASH=sha1`, đảo thứ tự cả CASES lẫn _SR_BANG trong tiến trình và bọc T.run chuyển tiếp CLI thật để ghi rc, stdout, stderr. Cả 21/21 vẫn đạt, rc trình đo 0.

T:21497–21540, 21580–21605 dùng kho Git thật, YAML và comment ở tệp tạm. Đối chiếu đủ dòng có THIẾU, MIỄN, ĐÓNG ĐƯỢC hoặc D4 từ hai luồng, gộp khoảng trắng, thay OID merge bằng M. 4 ca rc 0 có kết luận đóng trên stdout, 14 ca rc 12 có kết luận chưa đóng và danh sách thiếu trên stderr. Các ca tối thiểu không thiếu mốc nào khác. D1 và D2 hỏng là hai đối chứng thêm. Mỗi hậu tố sau `sr1985_n1_` trong bảng là một ID đã đạt.

| Hậu tố | rc | Kết quả quan sát |
|---|---:|---|
| khong_khoa | 0 | Vắng khóa, không có dòng D4 |
| dung, head_khac | 0 | Hợp lệ. Đọc lại bằng git show trong head_khac, HEAD là bản khác, OID ghim là byte đặc tả đúng |
| 1554, null | 12 | THIẾU D4 spec_ref, spec_ref_sai. Giá trị #1554 trong YAML khớp chính xác git show tại `9269ce305e607f6ab9e14ea39c57375c12532914:ops/leases/wp1554-r5-g1-claude.yaml` |
| hash_vang, path_sai | 12 | KĐĐ lần lượt do hash và path |
| req_null, req_khac | 12 | spec_hash_lech trước đọc nguồn |
| kdd | 12 | KĐĐ do commit vắng, rc Git 128 |
| bam_lech | 12 | spec_hash_lech ở byte blob |
| kep | 12 | Hai THIẾU D4, lease rồi spec_ref, kết luận liệt kê D4 hai lần |
| chi_lease | 12 | Chỉ thiếu lease, đối chứng đơn cùng 1554 |
| mien_kep | 0 | Hai MIỄN D4, kết luận có một mã D4 |
| mien_sai_neo, mien_sai_tac_gia | 12 | Hai THIẾU D4, không MIỄN |
| d1_sai | 12 | Chỉ thiếu D1 do mất revision |
| d2_sai | 12 | Thiếu D2 rồi D4, landed=false |

Ba ID còn lại là `sr1985_goi_d4` ở T:21544–21566, `sr1985_n2_dong_nhat_bo_thu` và `sr1985_tiem_loi_git`. Khi đếm trong tiến trình, hàm bọc chuyển tiếp hàm thật, hoàn nguyên trong finally. Đối chứng D1 hỏng/đạt cho (rc, số lần gọi) lần lượt (12, 0) và (0, 1).

## N2 · nguồn độc lập và điểm dừng

Kiểm lại riêng 76 hàng của T:21410–21448. Dựng kho với `T._sr_kho_nho`, gọi G.doc_dac_ta và P._kiem_spec_ref trên hai bản sao mapping cùng kho. Trong phép đo riêng, bọc G.git, P._git_do và P.hashlib để chuyển tiếp tới hàm thật và ghi đối số. Lấy kết luận từ G, so trực tiếp với mã của P. Kiểm OID trong bảng bằng `git rev-parse OID:path`, byte nhận bằng `git show OID:path`, byte thật truyền vào sha256 bằng `git cat-file blob`. Sau đó mới so với `T._sr_doi`. Rc trình đo 0.

| Điểm dừng | Hàng | Lệnh Git / băm mỗi hàng | Dấu hiệu |
|---|---:|---|---|
| Vắng khóa | 2 | 0 / 0 | P trả None kể cả khi có required khác |
| 1 | 10 | 0 / 0 | Kiểu, độ dài, ký tự, hai mép và o12 |
| 2 | 15 | 0 / 0 | Kiểu, strip, dải ký tự, thành phần và o23 |
| 3 trước Git | 17 | 0 / 0 | Kiểu, namespace, nhánh, OID, tiền/hậu tố và o34 |
| 3 tại Git | 4 | 1 / 0 | lock, format, x01 trả 1 và NUL trả −1 ở P |
| 4 | 5 | 1 / 0 | null, khác, viết hoa, dư khoảng trắng và o45 |
| 5 loại nguồn | 5 | 2 / 0 | Hai OID vắng rc 128, tree/blob/tag rc 0 |
| 5 mục tệp | 9 | 3 / 0 | Sai hoa thường, vắng, thư mục, symlink, gitlink và bốn đường dẫn qua bước 2 |
| 5 băm lệch | 2 | 4 / 1 | khac.md, so CRLF với hash của LF |
| Nhận | 7 | 4 / 1 | nhan, nhan_req_bang, nhan_100755, nhan_ref_dai, nhan_ref_dau, nhan_ref_hoa, nhan_hoa_crlf |

- **74/74 có khóa** cùng kết luận sau ánh xạ N2 và cùng chuỗi argv. G trả byte đúng 7 lần, Do(spec_ref_sai) 20, Do(spec_hash_lech) 7, KhongDoDuoc 39 và ValueError 1. Cặp b3_nul/b3_x01 chỉ khác một ký tự, OID `04b533838da24401023bdf1265e53028b5d8d795` cùng các trường trước giống nhau. NUL ở G cho ValueError, P cho KĐĐ. x01 cho spec_ref_sai ở cả hai. Hai hàng không khóa được đo riêng cho ngoại lệ của Q1.
- **Kiểm kỳ vọng.** T:21460–21473 khởi tạo `thu = ma` nhưng gán lại từ G hoặc nhánh ngoại lệ trên mọi hàng có khóa. P được gọi riêng. Không có hàng có khóa nào tự đạt do so một giá trị với chính nó. Cả 76 bộ (lý do, argv, số lần băm) khớp T:21366–21378. Bảng BL theo đường dẫn khớp cả sáu mục thật. Hai mode thường 100644 và 100755 có cùng blob `d89aebd68e60d2d9553a7ef7c9ab7085a2a660be`. Case.md là `d82425f7fa08230799d1a0259f27fb2487f14cb3`, giữ CRLF. Hai chuỗi hash bằng ở nhan_req_bang khác đối tượng. Chỉ kiểm được bộ nhãn bước hiện có.
- **Đo thử bộ so.** Thay tạm G để ném RuntimeError ở hàng nhận nhan cho _TinDungGia qua CliSapDo. Ở b3_nul và b1_hoa ca vẫn xanh vì ngoại lệ khác quy về KĐĐ theo N2. Ở b3_1554 ca đỏ do đòi spec_ref_sai. Do vậy lấy loại ngoại lệ thực từ phép gọi độc lập. T:21345–21356 thêm thư mục script vào sys.path mỗi lần nạp, số bản ghi cùng thư mục tăng 3 → 6 sau ba lần. Đã đảo thứ tự mà chưa thấy sai lệch kết quả. Đo đột biến dùng bản sao riêng và phục hồi sys.path giữa các lượt trong tiến trình đo.
- **Tiêm ngoài ma trận.** Ghi lại từng lần gọi T:21381–21403 từ T:21478–21494. Cả 12/12 tình huống khớp đúng một tiền tố lệnh, đếm tiêm 1 và hoàn nguyên P._git_do cùng P.hashlib. Hai lỗi ref dừng sau 1 lệnh, hai lỗi loại sau 2, bốn lỗi ls-tree sau 3, ba lỗi blob sau 4. Cả 11 trả KĐĐ, băm 0. Đối chứng loai_khong_xd trả commit không LF, nhận sau 4 lệnh, băm 1 lần. Tách riêng các phép đo mới của reviewer ở N3.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `luot2/ma-2.json` và `luot2/VERDICT.md`, lượt mã 2 H2 → lượt mã 3 H3. Đối chiếu phạm vi nguyên nhân của từng ID. Mỗi hàng X dưới đây dùng ca trên bản sao H3. Các phép đo † của reviewer dùng cùng đầu vào cho mã gốc và từng bản sao, tách khỏi điểm của test có sẵn.

| ID | class_slug | Nhãn | Đo lại trên H3 |
|---|---|---|---|
| F01 | spec-ref-acceptance-coverage | **VÁ HỜ** | X01–04, X13 đỏ đúng hàng b1_65, b2_khoang_dau, nhan_ref_dau, b4_hoa, nhan_ref_hoa. Y01–03 vẫn xanh 21/21 từng bản. Đổi riêng hoa thường ở namespace làm Y03 nhận sai một ref mà G và H3 bác trước Git. |
| F02 | spec-ref-acceptance-coverage | **VÁ HỜ** | X05, X09 đỏ khi đo số lần băm và rc blob. X10–11 đỏ ở nhan_hoa_crlf. Y05, Y06 và Y08 vẫn xanh 21/21 từng bản. Hai lệnh đầu bước 5 chưa phân biệt rc 1 có stdout hợp lệ. Blob rỗng đọc thành công chưa có đối chứng nhận. |
| F03 | spec-ref-acceptance-coverage | **VÁ HỜ** | X06–08 đỏ ở req_khac, hash_vang và goi_d4. Y09–12 vẫn xanh 21/21 từng bản. Khi thiếu path, Y09 trả 0 thay vì 12. Trên ba lỗi định danh lease, Y10–12 làm mất dòng D4 spec_ref của lỗi kép. |
| F04 | acceptance-observation | **VÁ SINH LỖI MỚI** | Hai lỗi _g cũ được loại 21/21 mỗi lượt, kho SHA-256 không được điểm. Nhưng ca goi_d4 mới ở H3 biến rc 2 hoặc 1 với 0 lời gọi thành str được chấm GIET. N2 và tiêm còn chấm nhầm lỗi tạo thư mục. |

### Đo lại các phản chứng của H2

| Bản sao | Đầu vào † | H3 | Bản sao |
|---|---|---|---|
| X01 | Hash 65 hex | KĐĐ, 0 lệnh | spec_hash_lech, 4 lệnh |
| X02 | Dư khoảng trắng đầu path | KĐĐ, 0 lệnh | KĐĐ, 3 lệnh |
| X03 | Nhánh đúng có dấu | Nhận, 4 lệnh | spec_ref_sai, 0 lệnh |
| X04 | Required viết hoa | spec_hash_lech, 1 lệnh | Nhận, 4 lệnh |
| X13 | Nhánh Test.LOCK | Nhận, 4 lệnh | spec_ref_sai, 1 lệnh |
| X05 | Blob rc −1 byte đúng, 1 byte sai, 128 rỗng | KĐĐ, băm 0 mỗi lần | KĐĐ, băm 1 mỗi lần |
| X09 | Ba tình huống blob trên | KĐĐ, băm 0 mỗi lần | Hai lần đầu như H3, lần cuối spec_hash_lech và băm 1 |
| X05, X09 | Blob rc 0, byte đúng | Nhận, băm 1 | Cùng nhận, băm 1 |
| X10, X11 | Case.md CRLF, hash đúng | G trả byte, P nhận | X10 KĐĐ sau 3 lệnh, X11 spec_hash_lech sau 4 |
| X06 | CLI b4_khac | rc 12, spec_hash_lech | rc 0, đóng |
| X07 | CLI b1_vang | rc 12, KĐĐ | rc 0, đóng |
| X08 | Thiếu revision rồi đủ, ref đúng | (rc, lần gọi) = (12, 0), (0, 1) | (12, 1), (0, 1) |

Đo bổ sung trên các bản sao lượt 1. B02 với cat-file -t rc −1 và 128, B27 với rc 128, B28 với ls-tree rc −1 đều nhận sai khi giữ stdout đúng và chỉ tiêm một lần. H3 dừng lần lượt ở lệnh 2 hay 3. B31 với blob rc 1 byte sai trả spec_hash_lech và băm một lần, H3 trả KĐĐ và không băm. Đặt byte đúng tại HEAD cho b5_tep_vang, giữ đường dẫn ấy vắng ở commit ghim. B30 nhận sau 5 lệnh, H3 KĐĐ sau 3. Qua CLI, D02 với b3_x01 khi thiếu revision thêm D4 sau D1. D13 với landed=false bỏ mất D4 sau D2. D06, D07, D11 lần lượt nhận sai b3_nul, b4_null, b3_null với rc 0 thay vì 12. D15 vẫn rc 12 nhưng biến KĐĐ của b3_nul thành spec_ref_sai. Các phép đo † này rc trình đo 0.

## Findings mở

### F01 · P2 · spec-ref-acceptance-coverage · Tập ký tự của hash, OID và namespace

T:21410–21448, P:4371, 4376. Y01 và Y02 thay riêng `[0-9a-f]` bằng `[\da-f]` trong regex tương ứng. Dùng hàng nhan, thay ký tự cuối hash hoặc OID bằng chữ số 0 toàn chiều rộng U+FF10, giữ độ dài, ghi rồi đọc qua cả hai bộ YAML. Với hash, G và H3 dừng ở bước 1, Y01 chạy đủ bốn lệnh và báo lệch hash. Với OID, G và H3 bác ref ngay, Y02 chạy hai lệnh rồi KĐĐ. Y03 chỉ cho phép so không phân biệt hoa thường ở tiền tố. Đổi `refs/heads/` thành `refs/Heads/`, giữ đúng OID. G và H3 báo spec_ref_sai trước Git, Y03 nhận sau bốn lệnh. Hàng nhan_ref_hoa hiện chỉ đổi phần tên nhánh, nơi chữ hoa hợp lệ.

Khắc phục trong packet kế nhiệm bằng các cặp giữ nguyên độ dài với chữ số ASCII và ngoài ASCII, giữ nguyên tên nhánh và chỉ đổi namespace. Đòi cả kết luận lẫn thời điểm dừng. Giữ đối chứng nhánh có dấu và chữ hoa hợp lệ để bắt cả việc thu hẹp quá mức.

### F02 · P2 · spec-ref-acceptance-coverage · Rc 1 của nguồn ghim và blob rỗng

T:21312–21331, 21410–21448, 21478–21494. P:4385, 4389, 4393. Chỉ check-ref-format phân biệt rc 1 theo Q1.3. Y05 và Y06 nhận cả 0 lẫn 1 ở từng lệnh đọc loại và liệt kê mục. Bọc _git_do, giữ stdout của lệnh thật và đổi rc thành 1 tại đúng một lệnh. H3 trả KĐĐ sau 2 và 3 lệnh, băm 0. Hai bản sao đều đi 4 lệnh, băm 1 và trả None. Đối chứng Y07 áp cùng thay đổi ở lệnh blob thì hàng blob_1_lech đã phát hiện.

Y08 gộp byte rỗng vào lỗi rc. Dùng chính đường dẫn của nhan trong commit thử `a207071148cc0887bf76c526d9d869683dd02290`, mode 100644, blob `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` có kích thước 0 theo git cat-file -s. Đặt spec_hash bằng SHA-256 của byte rỗng. G trả byte rỗng, H3 nhận sau một lần băm, Y08 trả KĐĐ và không băm. Đây là kiểm byte ở Q1.5, không kết luận nội dung đặc tả rỗng qua được các bước sau của workflow.

Khắc phục bằng đối chứng rc 1 với stdout đúng cho từng lệnh Q1.5, kèm rc 0 cùng dữ liệu. Thêm vào kho N2 một blob rỗng thật, phân biệt với blob_128_rong. Kiểm cả số lần băm và kết luận.

### F03 · P2 · spec-ref-acceptance-coverage · Điều kiện gọi D4 ở CLI

P:4432–4436, T:21544–21605. Giữ kho, biên bản và mapping như nhau giữa hai lần gọi `T._d1106_chay`. Chỉ thay điều kiện vào lời gọi ở bản sao. N2 gọi trực tiếp helper nên không thấy các điều kiện của bên gọi.

| Biến thể | Đầu vào † | H3 | Bản sao |
|---|---|---|---|
| Y09 | b2_vang, có ref, thiếu spec_path | rc 12, một THIẾU D4 spec_ref, KĐĐ do path | rc 0, ĐÓNG ĐƯỢC WP |
| Y10 | #1554 và lease_id là l2 | rc 12, hai THIẾU D4 | rc 12, chỉ lease |
| Y11 | #1554 và packet_id là Q | rc 12, hai THIẾU D4 | rc 12, chỉ lease |
| Y12 | #1554 và generation là 2 | rc 12, hai THIẾU D4 | rc 12, chỉ lease |

Với đúng ba sai lệch định danh trên nhưng ref hợp lệ, cả hai phía đều chỉ thiếu lease. Việc ghép ref sai với lease chưa hết hạn trong kep bắt được Y14, chưa kiểm được ba điều kiện định danh. Tương tự, path_sai có chuỗi không rỗng nên Y09 vẫn kiểm. Phép thử này cho thấy nguy cơ hồi quy đóng nhầm nếu thêm điều kiện vào CLI, chưa thấy H3 nguyên bản đóng nhầm.

Khắc phục bằng bảng CLI ghép từng khóa vắng với ref hiện diện và ghép lần lượt từng điều kiện của D4 cũ với ref đúng/sai. Đòi đủ dòng và mã ngay cả khi hai bản cùng rc 12. Tiếp tục đếm lời gọi thật khi D1 hỏng và đạt.

### F04 · P2 · acceptance-observation · Điểm giết khi lệnh hoặc fixture hỏng

**Phần phát sinh ở H3.** T:21544–21566 bắt SystemExit rồi so trực tiếp cặp (rc, số lần gọi), thiếu kiểm miền rc như T:21531. T:9294–9307 trả str cho AssertionError thường, T:5575–5577 xếp GIET. Chèn riêng `raise SystemExit(2)` (Y15) hoặc `return 1` (Y16) ngay trước P:4435 trên hai bản sao. Trường hợp d1_dat chưa gọi helper, ca goi_d4 báo `đòi rc 0/1 lời gọi, được 2/0` hoặc `1/0`. Mỗi lượt có đúng một str đó, 17 _TinDungGia và 3 None. Không có assertion hành vi được tính theo N3. Thay bằng RuntimeError (Y17) thì cả 18 ca bị ảnh hưởng đều _TinDungGia. Đối chứng X08 giữ rc 12 và thực sự gọi thừa khi D1 hỏng, nên assertion của goi_d4 ở X08 hợp lệ.

**Phần còn hở khi dựng kho.** T:21335 gọi mkdtemp trước try. Hai khối ở T:21312–21342 chỉ chuyển OSError và CalledProcessError bên trong thành CliSapDo. Trên bản sao nguyên vẹn, tiêm từng lỗi một, kiểm loại của giá trị và gọi `T._phan_loai_giet`. Bốn hàng đầu đều có 21 lần tiêm vào điểm chỉ định và 0 lần chạy CLI. Các số GIET dưới đây đều bị loại khỏi N3.

| Đối chứng hạ tầng | ID | None | _TinDungGia | GIET sai |
|---|---:|---:|---:|---:|
| T._g ném OSError | 21 | 0 | 21 | 0 |
| T._g ném CalledProcessError(128) | 21 | 0 | 21 | 0 |
| T._g ném UnicodeDecodeError | 21 | 0 | 19 | 2 |
| tempfile.mkdtemp ném OSError(28) khi dựng fixture | 21 | 0 | 19 | 2 |
| Nạp module lỗi, N2, tiêm, goi_d4 | 3 | 0 | 3 | 0 |
| Ghi YAML lỗi, goi_d4 và n1_dung | 2 | 0 | 2 | 0 |
| T.run ném OSError, n1_1554 | 1 | 0 | 1 | 0 |
| GIT_DEFAULT_HASH=sha256 | 21 | 2 | 19 | 0 |
| GIT_DEFAULT_HASH=sha1, đảo thứ tự | 21 | 21 | 0 | 0 |

Hai ID bị chấm sai trong mỗi hàng lỗi thư mục hay giải mã là N2 và tiêm. Chúng trả str mang tên lỗi hạ tầng trước phép so. Ở nền SHA-256, hai ID này chủ động tạo kho SHA-1, 19 ID còn lại loại kho OID64 qua CliSapDo. Không nâng 19 kết quả này thành passed.

**Đối chứng cấu hình.** Đặt core.autocrlf=true bằng GIT_CONFIG_COUNT trước import, T:93–115 dọn cấu hình lệnh, cả 21 ID đạt. Tiêm lại cấu hình trong tiến trình sau import để thử lỗi hạ tầng trên N2, tiêm, goi_d4, n1_1554 và n1_head_khac. Với core.ignorecase=true riêng, 5/5 đạt. Khi áp core.autocrlf=true riêng hoặc cùng ignorecase, N2 và tiêm đạt. Hai CLI loại rc 8 do D2b báo byte bản bung khác OID, còn goi_d4 trả str cho (8, 1). Đây là phép tiêm sau lớp cô lập trên Linux. Không suy ra cấu hình mặc định hay kết quả trên Windows.

**Cách đóng F04.** Dùng cùng một bước kiểm rc cho hai cách gọi cmd, chuyển rc ngoài {0, 12} thành CliSapDo trước khi so. Bao trọn việc tạo thư mục, dựng kho và đọc kết quả Git của fixture bằng ranh giới xử lý riêng. Giữ assertion hành vi ở ngoài, kể cả hợp đồng không ném của helper. Chạy lại các hàng lỗi, yêu cầu 0 điểm hạ tầng và giữ nguyên tín hiệu của X08, Q06, D14, D16, D17. Y17 là đối chứng loại đúng, giữ để kiểm hồi quy. Không xin miễn các lỗi chấm sai.

**C01–C05** kiểm thay đổi trung tính. So nguyên văn là lựa chọn đã ghi ở #1985 issuecomment-8109848175 và 8110298130. Đổi chữ ở C01, C02, C05 làm đỏ lần lượt 2, 8, 3 ID. C03 và C04 vẫn xanh. Không tính vào điểm đột biến hay findings.

## N3 · nghĩa vụ 1 · phép đo đột biến

**Phạm vi.** Dùng đủ 114 đột biến A/H/P/R/Q/B/O/D của H1 và X01–16 của H2. Đối chiếu các cặp nguyên bản và biến thể của hai báo cáo trước, giữ ý nghĩa và ID. Đo thêm Y01–14, Y18–20 theo các điều kiện con Q1–Q2. Tách ba đối chứng dừng trước lời gọi Y15–17 và năm đối chứng trung tính C01–05. Các nhóm bao gồm tập giá trị, thứ tự, điểm dừng, đối số, rc, byte, băm, vị trí gọi và kết quả D4. Phép đo có phạm vi hữu hạn.

**Cách chạy.** Kiểm P và T trùng từng byte với `git show HEAD:tệp`. Mỗi biến thể chép cả `.claude/dev` vào thư mục tạm riêng, chỉ sửa P trong bản sao, giữ T và G của H3. Gọi `T.chay_suite(script_ban_sao, tmp, tap_21_ID)` từ clone bằng Python 3, tắt bytecode. Đối chứng H3 trực tiếp và bản sao nguyên vẹn. Chỉ dùng các mẫu đường dẫn bất thường có sẵn trong T. Mỗi lượt kiểm tập ID, loại và nội dung kết quả. Điểm giết đòi ít nhất một assertion đúng tính chất của ca có tên. Không dùng rc tổng của trình chạy để chấm.

**Cách đọc bảng.** N2 là `sr1985_n2_dong_nhat_bo_thu`, I là `sr1985_tiem_loi_git`, Gọi là `sr1985_goi_d4`. Các hậu tố CLI ghép sau `sr1985_n1_`. Mỗi hàng giết nêu một ca phân biệt. “Cùng ID đạt” nghĩa là chính ID đó trả None ở cả hai đối chứng. Dấu † chỉ phép đo bổ sung của reviewer cho biến thể qua hết 21 ID, không cộng điểm giết. Số sau dấu / trong kết luận † là số lệnh Git. Cột cuối X / A / L lần lượt đếm ID xanh, assertion đỏ và kết quả bị loại. Ở nhóm C, A chỉ đo độ nhạy câu chữ.

T:21400–21403 bắt riêng ngoại lệ từ chính helper và phát AssertionError theo yêu cầu N2 không ném ra D4. Đã chạy riêng, ghi tên hàng thật khi bắt ngoại lệ của A01, A06, H01, P01, R01, Y20 và B12. B12 còn bị bắt bởi assertion độc lập ls_hai. Các lần CLI sập cùng biến thể đều bị loại. Tái đo trực tiếp bằng `T._phan_loai_giet` cho goi_d4, X08, Y15, Y16 đều ghi GIET, nhưng chỉ X08 có rc hợp lệ. Đã chuyển hai str của Y15–16 sang cột L theo N3. Y17 ghi TIN_DUNG_GIA ngay từ đầu.

### Tổng hợp các lần chạy

| Phạm vi | Biến thể | Giết | Sống | Cặp biến thể–ID | X | A | L |
|---|---:|---:|---:|---:|---:|---:|---:|
| H1 · 114 biến thể | 114 | 114 | 0 | 2394 | 2076 | 315 | 3 |
| H2 · X01–X16 | 16 | 16 | 0 | 336 | 308 | 28 | 0 |
| H3 · hành vi bổ sung | 17 | 7 | 10 | 357 | 334 | 16 | 7 |
| **Hành vi Q1–Q2** | **147** | **137** | **10** | **3087** | **2718** | **359** | **10** |
| H3 · dừng trước lời gọi | 3 | — | — | 63 | 9 | 0 | 54 |
| H2 · đối chứng trung tính | 5 | — | — | 105 | 92 | 13 | 0 |

Đã chạy 155 biến thể và đối chứng × 21 ID = 3.255 cặp, không có lượt thiếu hoặc skipped. Các trình đo hoàn tất rc 0. Cả 130 biến thể hành vi kế thừa đều bị giết. Trong 17 biến thể hành vi mới, 7 bị giết và 10 sống. Không có biến thể hành vi chỉ nhận tín dụng giả hay chưa đo được. Đã loại các lần CLI rc 1 ở A01, H01, R01 và Y20, những hàng này có assertion N2 độc lập. Trong ba đối chứng dừng trước lời gọi, có hai tín dụng giả và một lần loại đúng. Mọi trường hợp cần xử lý đều quy về F01–F04.

### H1 · 114 biến thể


#### Khóa spec_ref

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| A01 · 4368 | `vắng spec_ref → None` | bỏ | N2 · vang_khoa · bắt KeyError | giết · loại CLI rc 1 | cùng ID đạt | 19 / 1 / 1 |
| A02 · 4368 | `"spec_ref" not in ls` | `not ls.get("spec_ref")` | N2 · b3_null | giết | cùng ID đạt | 19 / 2 / 0 |
| A03 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_hash" not in ls` | N2 · b1_vang | giết | cùng ID đạt | 19 / 2 / 0 |
| A04 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_path" not in ls` | N2 · b2_vang | giết | cùng ID đạt | 20 / 1 / 0 |
| A05 · 4369 | `return None` | `return "KHÔNG ĐO ĐƯỢC"` | khong_khoa · rc 12 | giết | cùng ID đạt | 19 / 2 / 0 |
| A06 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls and "spec_sha256_required" not in ls` | N2 · vang_khoa_co_req · bắt KeyError | giết | cùng ID đạt | 20 / 1 / 0 |

#### Hash

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| H01 · 4371 | `type(bam) is str and` | bỏ vế | N2 · b1_so · bắt TypeError | giết · loại CLI rc 1 | cùng ID đạt | 19 / 1 / 1 |
| H02 · 4371 | `and re.fullmatch(r"[0-9a-f]{64}", bam)` | bỏ vế | N2 · b1_hoa | giết | cùng ID đạt | 20 / 1 / 0 |
| H03 · 4371 | `re.fullmatch` | `re.match` | N2 · b1_xuong_dong | giết | cùng ID đạt | 20 / 1 / 0 |
| H04 · 4371 | `0-9a-f` | `0-9A-Fa-f` | N2 · b1_hoa | giết | cùng ID đạt | 20 / 1 / 0 |
| H05 · 4371 | `{64}` | `{63,65}` | N2 · b1_63 | giết | cùng ID đạt | 20 / 1 / 0 |
| H06 · 4371 | `[0-9a-f]` | `[a-z0-9]` | N2 · b1_g | giết | cùng ID đạt | 20 / 1 / 0 |
| H07 · 4372 | `KĐĐ · hash` | `return None` | N2 · b1_hoa | giết | cùng ID đạt | 19 / 2 / 0 |
| H08 · 4371 | `kiểu bam sai → bác` | `kiểu sai → None` | N2 · b1_so | giết | cùng ID đạt | 19 / 2 / 0 |

#### Đường dẫn

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| P01 · 4373 | `type(duong) is str and` | bỏ vế | N2 · b2_so · bắt AttributeError | giết | cùng ID đạt | 20 / 1 / 0 |
| P02 · 4373 | `duong == duong.strip() and` | bỏ vế | N2 · b2_khoang | giết | cùng ID đạt | 20 / 1 / 0 |
| P03 · 4373 | `"\\" not in duong and` | bỏ vế | N2 · b2_cheo | giết | cùng ID đạt | 20 / 1 / 0 |
| P04 · 4373 | `and not re.search(r"[\x00-\x1f\x7f-\x9f]", duong)` | bỏ vế | N2 · b2_00 | giết | cùng ID đạt | 20 / 1 / 0 |
| P05 · 4373 | `\x00-\x1f` | bỏ vế | N2 · b2_00 | giết | cùng ID đạt | 20 / 1 / 0 |
| P06 · 4373 | `\x7f-\x9f` | bỏ vế | N2 · b2_7f | giết | cùng ID đạt | 20 / 1 / 0 |
| P07 · 4373 | `\x7f-\x9f` | `\x80-\x9f` | N2 · b2_7f | giết | cùng ID đạt | 20 / 1 / 0 |
| P08 · 4373 | `\x7f-\x9f` | `\x7f` | N2 · b2_c1 | giết | cùng ID đạt | 20 / 1 / 0 |
| P09 · 4374 | `tập thành phần cấm` | `bỏ ""` | N2 · b2_rong | giết | cùng ID đạt | 20 / 1 / 0 |
| P10 · 4374 | `tập thành phần cấm` | `bỏ "."` | N2 · b2_cham | giết | cùng ID đạt | 20 / 1 / 0 |
| P11 · 4374 | `tập thành phần cấm` | `bỏ ".."` | N2 · b2_cham_cham | giết | cùng ID đạt | 19 / 2 / 0 |
| P12 · 4374 | `kiểm đủ tập thành phần cấm` | bỏ | N2 · b2_cham_cham | giết | cùng ID đạt | 19 / 2 / 0 |
| P13 · 4375 | `KĐĐ · path` | `return None` | N2 · b2_cham_cham | giết | cùng ID đạt | 19 / 2 / 0 |
| P14 · 4373 | `kiểu duong sai → bác` | `kiểu sai → None` | N2 · b2_so | giết | cùng ID đạt | 20 / 1 / 0 |

#### Ref và định dạng Git

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| R01 · 4376 | `if type(ref) is str else None` | bỏ vế | N2 · b3_null · bắt TypeError | giết · loại CLI rc 1 | cùng ID đạt | 19 / 1 / 1 |
| R02 · 4376 | `regex Q1.3` | `re.fullmatch(r"(.+)@(.+)", ref)` | N2 · b3_1554 | giết | cùng ID đạt | 20 / 1 / 0 |
| R03 · 4376 | `refs/heads/` | `refs/[^/]+/` | N2 · b3_khong_heads | giết | cùng ID đạt | 20 / 1 / 0 |
| R04 · 4376 | `cấm \s trong regex` | bỏ vế | N2 · b3_cach | giết | cùng ID đạt | 20 / 1 / 0 |
| R05 · 4376 | `cấm @ trong phần nhánh` | bỏ vế | N2 · b3_a_cong | giết | cùng ID đạt | 20 / 1 / 0 |
| R06 · 4376 | `cấm dấu hai chấm trong regex` | bỏ vế | N2 · b3_hai_cham | giết | cùng ID đạt | 20 / 1 / 0 |
| R07 · 4376 | `cấm dấu chéo ngược trong regex` | bỏ vế | N2 · b3_cheo | giết | cùng ID đạt | 20 / 1 / 0 |
| R08 · 4376 | `{40}` | `{39,40}` | N2 · b3_oid_ngan | giết | cùng ID đạt | 20 / 1 / 0 |
| R09 · 4376 | `[0-9a-f]` | `[0-9a-fA-F]` | N2 · b3_oid_hoa | giết | cùng ID đạt | 20 / 1 / 0 |
| R10 · 4376 | `re.fullmatch` | `re.match` | N2 · b3_hau_to | giết | cùng ID đạt | 20 / 1 / 0 |
| R11 · 4377 | `_git_do(root, "check-ref-format", m[1])[0]` | `0` | N2 · nhan | giết | cùng ID đạt | 19 / 2 / 0 |
| R12 · 4378 | `(0, 1)` | `(0,)` | N2 · b3_lock | giết | cùng ID đạt | 13 / 8 / 0 |
| R13 · 4378 | `(0, 1)` | `(0, 1, 128)` | I · ref_128 | giết | cùng ID đạt | 20 / 1 / 0 |
| R14 · 4378 | `(0, 1)` | `(0, 1, -1)` | N2 · b3_nul | giết | cùng ID đạt | 19 / 2 / 0 |
| R15 · 4378 | `rc ngoài (0,1) → KĐĐ` | bỏ | N2 · b3_nul | giết | cùng ID đạt | 19 / 2 / 0 |
| R16 · 4379 | `KĐĐ · rc ref` | `return None` | N2 · b3_nul | giết | cùng ID đạt | 19 / 2 / 0 |
| R17 · 4381 | `spec_ref_sai` | `spec_hash_lech` | N2 · b3_lock | giết | cùng ID đạt | 13 / 8 / 0 |
| R18 · 4376 | `[^\s@:\\]+` | `[a-zA-Z0-9_./-]+` | N2 · nhan_ref_dau | giết | cùng ID đạt | 20 / 1 / 0 |
| R19 · 4376 | `[0-9a-f]` | `[a-z0-9]` | N2 · b3_oid_g | giết | cùng ID đạt | 20 / 1 / 0 |
| R20 · 4376 | `re.fullmatch` | `re.search` | N2 · b3_hau_to | giết | cùng ID đạt | 20 / 1 / 0 |
| R21 · 4380 | `if rc:` | `if not m:` | N2 · b3_lock | giết | cùng ID đạt | 20 / 1 / 0 |
| R22 · 4376 | `kiểu ref sai → bác` | `kiểu sai → None` | N2 · b3_null | giết | cùng ID đạt | 19 / 2 / 0 |

#### Required

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| Q01 · 4382 | `ls.get("spec_sha256_required", bam)` | `ls.get("spec_sha256_required")` | N2 · nhan | giết | cùng ID đạt | 13 / 8 / 0 |
| Q02 · 4382 | `ls.get("spec_sha256_required", bam)` | `(ls.get("spec_sha256_required") or bam)` | N2 · b4_null | giết | cùng ID đạt | 19 / 2 / 0 |
| Q03 · 4382 | `kiểm required` | bỏ | N2 · b4_null | giết | cùng ID đạt | 18 / 3 / 0 |
| Q04 · 4383 | `spec_hash_lech` | `spec_ref_sai` | N2 · b4_null | giết | cùng ID đạt | 18 / 3 / 0 |
| Q05 · 4382 | `!=` | `is not` | N2 · nhan_req_bang | giết | cùng ID đạt | 20 / 1 / 0 |
| Q06 · 4383 | `spec_hash_lech` | `spec_hash_lech_khac` | N2 · b4_null | giết | cùng ID đạt | 18 / 3 / 0 |
| Q07 · 4383 | `required bằng → Q1.5` | `required bằng → None` | N2 · b5_req_vang | giết | cùng ID đạt | 20 / 1 / 0 |

#### Nguồn ghim, loại, mode, rc và byte

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| B01 · 4384 | `cat-file -t và kiểm kết quả` | bỏ | N2 · nhan | giết | cùng ID đạt | 18 / 3 / 0 |
| B02 · 4385 | `rc != 0 or` | bỏ vế | I · loai_am | giết | cùng ID đạt | 20 / 1 / 0 |
| B03 · 4385 | `or loai.strip() != b"commit"` | bỏ vế | N2 · b5_tree | giết | cùng ID đạt | 20 / 1 / 0 |
| B04 · 4385 | `!= b"commit"` | `not in (b"commit", b"tag")` | N2 · b5_tag | giết | cùng ID đạt | 20 / 1 / 0 |
| B05 · 4385 | `!= b"commit"` | `not in (b"commit", b"tree")` | N2 · b5_tree | giết | cùng ID đạt | 20 / 1 / 0 |
| B06 · 4385 | `!= b"commit"` | `not in (b"commit", b"blob")` | N2 · b5_blob | giết | cùng ID đạt | 20 / 1 / 0 |
| B07 · 4387 | `"--literal-pathspecs",` | bỏ vế | N2 · nhan | giết | cùng ID đạt | 19 / 2 / 0 |
| B08 · 4387 | `"-z",` | bỏ vế | N2 · nhan | giết | cùng ID đạt | 14 / 7 / 0 |
| B09 · 4387 | `m[2]` | `"HEAD"` | N2 · nhan | giết | cùng ID đạt | 14 / 7 / 0 |
| B10 · 4389 | `rc == 0 and` | bỏ vế | I · ls_am | giết | cùng ID đạt | 20 / 1 / 0 |
| B11 · 4389 | `len(muc) == 1` | `len(muc) >= 1` | I · ls_hai | giết | cùng ID đạt | 20 / 1 / 0 |
| B12 · 4389 | `and len(muc) == 1` | bỏ vế | I · ls_hai | giết | cùng ID đạt | 19 / 2 / 0 |
| B13 · 4389 | `100644\|100755` | `100644` | N2 · nhan_100755 | giết | cùng ID đạt | 20 / 1 / 0 |
| B14 · 4389 | `100644\|100755` | `100755` | N2 · nhan | giết | cùng ID đạt | 14 / 7 / 0 |
| B15 · 4389 | `100644\|100755` | `[0-9]{6}` | N2 · b5_symlink | giết | cùng ID đạt | 20 / 1 / 0 |
| B16 · 4389 | `100644\|100755` | `100644\|100755\|120000` | N2 · b5_symlink | giết | cùng ID đạt | 20 / 1 / 0 |
| B17 · 4389 | `blob` | `[a-z]+` | I · ls_kieu | giết | cùng ID đạt | 20 / 1 / 0 |
| B18 · 4389 | `(?:100644\|100755) blob` | `[0-9]{6} [a-z]+` | N2 · b5_thu_muc | giết | cùng ID đạt | 19 / 2 / 0 |
| B19 · 4393 | `kiểm rc cat-file blob` | bỏ | I · blob_am_khop | giết | cùng ID đạt | 20 / 1 / 0 |
| B20 · 4393 | `!= 0` | `< 0` | I · blob_1_lech | giết | cùng ID đạt | 20 / 1 / 0 |
| B21 · 4393 | `!= 0` | `> 0` | I · blob_am_khop | giết | cùng ID đạt | 20 / 1 / 0 |
| B22 · 4395 | `so sha256 blob` | bỏ | N2 · b5_bam_lech | giết | cùng ID đạt | 18 / 3 / 0 |
| B23 · 4396 | `spec_hash_lech` | `spec_ref_sai` | N2 · b5_crlf_lf | giết | cùng ID đạt | 19 / 2 / 0 |
| B24 · 4386 | `KĐĐ · commit` | `return None` | N2 · b5_vang | giết | cùng ID đạt | 18 / 3 / 0 |
| B25 · 4391 | `KĐĐ · ls-tree` | `return None` | N2 · b5_hoa_thuong | giết | cùng ID đạt | 19 / 2 / 0 |
| B26 · 4394 | `KĐĐ · rc blob` | `return None` | I · blob_am_khop | giết | cùng ID đạt | 20 / 1 / 0 |
| B27 · 4385 | `rc != 0` | `rc < 0` | I · loai_128 | giết | cùng ID đạt | 20 / 1 / 0 |
| B28 · 4389 | `rc == 0` | `rc <= 0` | I · ls_am | giết | cùng ID đạt | 20 / 1 / 0 |
| B29 · 4387 | `m[2]` | `"refs/heads/master"` | N2 · nhan | giết | cùng ID đạt | 14 / 7 / 0 |
| B30 · 4387 | `ls-tree OID ghim` | `thử thêm HEAD khi stdout rỗng` | N2 · b5_tep_vang | giết | cùng ID đạt | 20 / 1 / 0 |
| B31 · 4393 | `rc blob rồi so băm` | `so băm rồi rc` | I · blob_1_lech | giết | cùng ID đạt | 20 / 1 / 0 |
| B32 · 4384 | `m[2]` | `"HEAD"` | N2 · nhan | giết | cùng ID đạt | 18 / 3 / 0 |
| B33 · 4395 | `hashlib.sha256(b)` | `hashlib.sha256(b.rstrip())` | N2 · nhan | giết | cùng ID đạt | 15 / 6 / 0 |
| B34 · 4387 | `"--",` | bỏ vế | N2 · nhan | giết | cùng ID đạt | 19 / 2 / 0 |
| B35 · 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|040000) (?:blob\|tree)` | N2 · b5_thu_muc | giết | cùng ID đạt | 19 / 2 / 0 |
| B36 · 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|160000) (?:blob\|commit)` | N2 · b5_gitlink | giết | cùng ID đạt | 20 / 1 / 0 |

#### Thứ tự các bước

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| O01 · 4371 | `Q1.1 → Q1.2` | `Q1.2 → Q1.1` | N2 · o12 | giết | cùng ID đạt | 20 / 1 / 0 |
| O02 · 4373 | `Q1.2 → Q1.3` | `Q1.3 → Q1.2` | N2 · o23 | giết | cùng ID đạt | 20 / 1 / 0 |
| O03 · 4376 | `Q1.3 → Q1.4` | `Q1.4 → Q1.3` | N2 · o34 | giết | cùng ID đạt | 20 / 1 / 0 |
| O04 · 4382 | `Q1.4 → Q1.5` | `Q1.5 → Q1.4` | N2 · o45 | giết | cùng ID đạt | 20 / 1 / 0 |

#### Gọi hàm và ghi D4

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| D01 · 4435 | `gọi và ghi D4 spec_ref` | bỏ | 1554 · rc 0 | giết | cùng ID đạt | 7 / 14 / 0 |
| D02 · 4435 | `gọi trong if not sai` | `đưa cả 2 dòng ra sau khối` | d1_sai · lệch dòng | giết | cùng ID đạt | 19 / 2 / 0 |
| D03 · 4435 | `if (ly_do` | `elif (ly_do` | kep · lệch dòng | giết | cùng ID đạt | 17 / 4 / 0 |
| D04 · 4436 | `D4 spec_ref:` | `D3 spec_ref:` | 1554 · lệch dòng | giết | cùng ID đạt | 8 / 13 / 0 |
| D05 · 4436 | `D4 spec_ref:` | `D4 ref:` | 1554 · lệch dòng | giết | cùng ID đạt | 8 / 13 / 0 |
| D06 · 4435 | `is not None:` | `is not None and not ly_do.startswith("KHÔNG ĐO ĐƯỢC"):` | kdd · rc 0 | giết | cùng ID đạt | 18 / 3 / 0 |
| D07 · 4435 | `is not None:` | `is not None and "spec_sha256_required" not in ls:` | req_null · rc 0 | giết | cùng ID đạt | 19 / 2 / 0 |
| D08 · 4435 | `if (ly_do` | `if not thieu and (ly_do` | kep · lệch dòng | giết | cùng ID đạt | 16 / 5 / 0 |
| D09 · 4436 | `{ly_do}` | `luôn in spec_ref_sai` | 1554 · lệch dòng | giết | cùng ID đạt | 8 / 13 / 0 |
| D10 · 4436 | `{ly_do}` | `{ly_do}\nD4 thêm` | mien_kep · lệch dòng | giết | cùng ID đạt | 8 / 13 / 0 |
| D11 · 4435 | `is not None:` | `is not None and ls.get("spec_ref") is not None:` | null · rc 0 | giết | cùng ID đạt | 20 / 1 / 0 |
| D12 · 4436 | `1 dòng D4 spec_ref` | `lặp 2 lần` | 1554 · lệch dòng | giết | cùng ID đạt | 8 / 13 / 0 |
| D13 · 4435 | `if (ly_do` | `if bb["landed"] and (ly_do` | d2_sai · lệch dòng | giết | cùng ID đạt | 20 / 1 / 0 |
| D14 · 4436 | `spec_ref_sai` | `spec_ref_sai_v2` | 1554 · lệch dòng | giết | cùng ID đạt | 14 / 7 / 0 |
| D15 · 4436 | `giữ KĐĐ tại D4` | `D4 KĐĐ → spec_ref_sai` | kdd · lệch dòng | giết | cùng ID đạt | 18 / 3 / 0 |
| D16 · 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stderr` | 1554 · lệch dòng | giết | cùng ID đạt | 8 / 13 / 0 |
| D17 · 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stdout` | 1554 · lệch dòng | giết | cùng ID đạt | 8 / 13 / 0 |

### H2 · X01–X16

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| X01 · 4371 | `{64}` | `{64,65}` | N2 · b1_65 | giết | cùng ID đạt | 20 / 1 / 0 |
| X02 · 4373 | `strip()` | `rstrip()` | N2 · b2_khoang_dau | giết | cùng ID đạt | 20 / 1 / 0 |
| X03 · 4376 | `str và regex` | `thêm ref.isascii()` | N2 · nhan_ref_dau | giết | cùng ID đạt | 20 / 1 / 0 |
| X04 · 4382 | `so required trực tiếp` | so sau str(value).lower() | N2 · b4_hoa | giết | cùng ID đạt | 20 / 1 / 0 |
| X05 · 4393 | `tính băm sau rc` | `tính digest trước rc, so sau` | I · blob_am_khop | giết | cùng ID đạt | 20 / 1 / 0 |
| X06 · 4435 | `gọi không phụ thuộc required` | `chỉ gọi nếu get(required) is None` | req_khac · rc 0 | giết | cùng ID đạt | 20 / 1 / 0 |
| X07 · 4435 | `gọi khi D1 đạt` | `thêm điều kiện ls.get("spec_hash")` | hash_vang · rc 0 | giết | cùng ID đạt | 20 / 1 / 0 |
| X08 · 4422 | `gọi trong if not sai` | `gọi trước if, ghi lỗi vẫn bên trong` | Gọi · d1_hong · đòi rc 12/0 lời gọi, được 12/1 | giết | cùng ID đạt | 20 / 1 / 0 |
| X09 · 4393 | `rc != 0` | `rc != 0 and b` | I · blob_128_rong | giết | cùng ID đạt | 20 / 1 / 0 |
| X10 · 4387 | `duong` | `duong.lower()` | N2 · nhan_hoa_crlf | giết | cùng ID đạt | 20 / 1 / 0 |
| X11 · 4395 | `băm byte gốc` | `đổi CRLF thành LF trước băm` | N2 · nhan_hoa_crlf | giết | cùng ID đạt | 20 / 1 / 0 |
| X12 · 4384 | `m[2]` | `m[2][:12]` | N2 · nhan | giết | cùng ID đạt | 19 / 2 / 0 |
| X13 · 4377 | `m[1]` | `m[1].lower()` | N2 · nhan_ref_hoa | giết | cùng ID đạt | 20 / 1 / 0 |
| X14 · 4387 | `duong` | `luôn ops/specs/s.md` | N2 · nhan_100755 | giết | cùng ID đạt | 19 / 2 / 0 |
| X15 · 4392 | `OID blob đủ` | `OID blob rút còn 12 ký tự` | N2 · nhan | giết | cùng ID đạt | 19 / 2 / 0 |
| X16 · 4382 | `!= bam` | `== bam` | N2 · nhan | giết | cùng ID đạt | 11 / 10 / 0 |

### H3 · hành vi bổ sung

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| Y01 · 4371 | `hash [0-9a-f]` | `hash [\da-f]` | † hash kết thúc U+FF10 → spec_hash_lech/4 | sống · vá F01 | KĐĐ/0 | 21 / 0 / 0 |
| Y02 · 4376 | `OID [0-9a-f]` | `OID [\da-f]` | † OID kết thúc U+FF10 → KĐĐ/2 | sống · vá F01 | spec_ref_sai/0 | 21 / 0 / 0 |
| Y03 · 4376 | `refs/heads/` | `(?i:refs/heads/)` | † refs/Heads/ → nhận/4 | sống · vá F01 | spec_ref_sai/0 | 21 / 0 / 0 |
| Y04 · 4376 | `nhánh dùng +` | `nhánh dùng *` | N2 · b3_nhanh_rong | giết | cùng ID đạt | 20 / 1 / 0 |
| Y05 · 4385 | `rc != 0` | `rc not in (0, 1)` | † loại rc 1, stdout commit → nhận/4 | sống · vá F02 | KĐĐ/2 | 21 / 0 / 0 |
| Y06 · 4389 | `rc == 0` | `rc in (0, 1)` | † ls-tree rc 1, stdout đúng → nhận/4 | sống · vá F02 | KĐĐ/3 | 21 / 0 / 0 |
| Y07 · 4393 | `rc != 0` | `rc not in (0, 1)` | I · blob_1_lech | giết | cùng ID đạt | 20 / 1 / 0 |
| Y08 · 4393 | `rc != 0` | `rc != 0 or not b` | † blob 0 byte, hash đúng → KĐĐ, băm 0 | sống · vá F02 | nhận, băm 1 | 21 / 0 / 0 |
| Y09 · 4435 | `if (ly_do` | `if ls.get("spec_path") and (ly_do` | † CLI b2_vang → rc 0 | sống · vá F03 | rc 12, KĐĐ | 21 / 0 / 0 |
| Y10 · 4435 | `if (ly_do` | `if ls.get("lease_id") == bb["lease_cuoi"] and (ly_do` | † #1554 + sai lease_id → chỉ lease | sống · vá F03 | 2 THIẾU D4 | 21 / 0 / 0 |
| Y11 · 4435 | `if (ly_do` | `if ls.get("packet_id") == bb["packet"] and (ly_do` | † #1554 + sai packet_id → chỉ lease | sống · vá F03 | 2 THIẾU D4 | 21 / 0 / 0 |
| Y12 · 4435 | `if (ly_do` | `if ls.get("generation") == bb["generation"] and (ly_do` | † #1554 + sai generation → chỉ lease | sống · vá F03 | 2 THIẾU D4 | 21 / 0 / 0 |
| Y13 · 4435 | `if (ly_do` | `if ls.get("spec_ref") and (ly_do` | null · rc 0 | giết | cùng ID đạt | 20 / 1 / 0 |
| Y14 · 4435 | `if (ly_do` | `if het and (ly_do` | kep · lệch dòng | giết | cùng ID đạt | 17 / 4 / 0 |
| Y18 · 4387 | `ls-tree m[2]` | `ls-tree m[1]` | N2 · nhan | giết | cùng ID đạt | 14 / 7 / 0 |
| Y19 · 4385 | `loai.strip() != b"commit"` | `loai != b"commit\n"` | I · loai_khong_xd | giết | cùng ID đạt | 20 / 1 / 0 |
| Y20 · 4377 | `if m else 1` | `if m else 0` | N2 · b3_null · bắt TypeError | giết · loại CLI rc 1 | cùng ID đạt | 13 / 1 / 7 |

### H3 · dừng trước lời gọi

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| Y15 · 4435 | `Gọi helper` | `Chèn raise SystemExit(2) trước gọi` | Gọi · d1_dat · đòi rc 0/1 lời gọi, được 2/0 | tín dụng giả · vá F04 | Gọi · rc 0/1 lần | 3 / 0 / 18 |
| Y16 · 4435 | `Gọi helper` | `Chèn return 1 trước gọi` | Gọi · d1_dat · đòi rc 0/1 lời gọi, được 1/0 | tín dụng giả · vá F04 | Gọi · rc 0/1 lần | 3 / 0 / 18 |
| Y17 · 4435 | `Gọi helper` | `Chèn raise RuntimeError trước gọi` | Gọi · CliSapDo và 17 CLI sập | loại đúng · giữ F04 | Gọi · rc 0/1 lần | 3 / 0 / 18 |

### H2 · đối chứng trung tính

| ID · dòng P | Nguyên bản | Biến thể | Ca phân biệt · dấu hiệu | Kết quả | Đối chứng H3 | X / A / L |
|---|---|---|---|---|---|---:|
| C01 · 4372 | của lease | trong lease ở lý do hash | N2 · b1_hoa | trung tính · 2 ID đỏ | 21/21 đạt | 19 / 2 / 0 |
| C02 · 4381 | của lease | trong lease ở lý do ref | N2 · b3_lock | trung tính · 8 ID đỏ | 21/21 đạt | 13 / 8 / 0 |
| C03 · 4436 | khoảng trắng đơn | tăng khoảng trắng giữa các từ | Không có ID đỏ | trung tính · 0 ID đỏ | 21/21 đạt | 21 / 0 / 0 |
| C04 · 4385 | rc != 0 | rc với rc nguyên | Không có ID đỏ | trung tính · 0 ID đỏ | 21/21 đạt | 21 / 0 / 0 |
| C05 · 4386 | in đủ OID | chỉ in 12 ký tự đầu trong lý do KĐĐ | N2 · b5_vang | trung tính · 3 ID đỏ | 21/21 đạt | 18 / 3 / 0 |

## Bảng lớp · ADR-0068 Q1, PROTOCOL §8.3, ADR-0060 M1–M2

Nguồn là các lượt mã H1 → H2 → H3 theo OID ở đầu báo cáo, đối chiếu trực tiếp H2 → H3. Bốn finding thuộc hai lớp đang mở. Mười đột biến sống là biểu hiện của F01–F03. Các sai lệch chấm điểm thuộc F04. Không thêm hoặc tái mở lớp. F05 đã đóng từ H2 và được kiểm lại ở mục N4.

| class_slug | ID · phạm vi đã quét | Trạng thái · mức cao nhất | Cách vá chung và kiểm đóng lớp trong packet kế nhiệm |
|---|---|---|---|
| spec-ref-acceptance-coverage | F01, F02, F03 · vắng khóa, Q1.1–5, thứ tự, nguồn, rc, byte và Q2 ở CLI | mo · P2 | Dùng cặp nhận/bác cho từng điều kiện, kể cả chữ số Unicode và namespace, rc 1 và blob rỗng, path vắng cùng từng sai lệch định danh. Đo argv, băm và đầu ra CLI. Cần hai tầng vì gọi trực tiếp helper không kiểm được điều kiện của bên gọi. Giữ nguyên các ca đã bắt và đòi assertion hợp lệ cho cả mười biến thể sống hoặc miễn cụ thể. |
| acceptance-observation | F04 · hai luồng, rc, D1, G, lỗi fixture, môi trường, đối chứng trung tính | mo · P2 | Phân loại lỗi thiết lập và miền rc trước khi đối chiếu kết quả. Cả CLI và trong tiến trình phải loại Y15–17 cùng các sự cố fixture, đồng thời vẫn bắt X08, mã sai, dòng D4 thừa và vi phạm hợp đồng không ném. |

### Hội tụ và dừng

- Theo §5b và các mục sổ #1985 issuecomment-8109848175, 8110298130 trong hồ sơ giao, mỗi lớp trên có hai lần kế thừa, hai lần ở lượt mã 1 và 2. Lượt mã 3 có findings và kết luận khác approve, nên **mỗi lớp đạt lần tính 5**. Đếm một lần mỗi lớp trong lượt dù có nhiều biểu hiện.
- H1 → H2 đóng 1/3 lớp (chỉ F05). H2 → H3 có U gồm hai lớp mở của H2, F rỗng, đóng 0/2 = 0%. Hai chuyển tiếp cùng loại liên tiếp dưới 50%. Cả Q4 mục 3 và mục 4 của ADR-0069 đều dẫn đến **dừng cứng, tách packet theo Q3 mục 2**. Không mở lượt review mới hay merge packet này, không dùng mục sổ xét lại cách làm để đi tiếp. Phần còn lại chuyển sang packet mới, mang lịch sử lớp theo Q3.
- Chốt lặp finding_id trên đường state ở P:3364–3372 vẫn độc lập và thắng khi chạm trước. Các ID F01–F04 lặp qua các verdict. Không suy ra số đếm của state thật hoặc ngân sách đã tiêu từ tệp offline. Không thay đổi state, ghi sổ Issue hay mở packet trong phiên này.

## Kết luận

**changes_requested** trên H3. Mở 0 P0, 0 P1, 4 P2, 0 P3. Các finding nằm ở độ phủ và cách chấm của test. N1 có đủ tình huống tối thiểu. N2 đồng nhất trên các hàng có khóa đã đo. N3 nghĩa vụ 1 đã đo và còn đột biến sống cùng tín dụng giả. N4 đạt theo miễn trên B, lint tuyệt đối còn đỏ. Toàn bộ suite ngoài nhóm sr1985, cổng trước push, Windows và CI đều not_run.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu đóng hai lớp P2, approval đúng SHA và assurance, bằng chứng Windows M3/M4, M9/K7 hoặc miễn hợp lệ, CI, connector và duyệt merge đúng SHA. Dừng cứng đã áp dụng độc lập với các điều kiện này.

## Kiểm tra cuối

- `python3 clone/.claude/dev/packet_loop.py kiem-verdict runs/27760bb5/ket-qua.json --truoc luot2/ma-2.json` rc 0, HỢP LỆ. Đối chiếu thêm 4 ID và nhãn, 2 slug, các hàng N3 và dữ liệu từng ca.
- Hai mốc đầu và cuối cùng HEAD, tree, cha và băm đặc tả. `git status --porcelain --ignored --untracked-files=all`, `git diff --exit-code`, `git diff --cached --exit-code`, `git diff --check 5ffa0ac..HEAD` sạch, rc 0. SHA-256 đầu ra `git ls-files -s` ở cả hai mốc bằng `980ae913d74608d6fe64bbfd2d7870394de7950664a8f8f51ac9181b388d53fc`. Sắp xếp theo byte các đường dẫn từ `git ls-files --cached --others -z`, băm chuỗi đường dẫn, NUL và digest SHA-256 nhị phân của nội dung từng tệp hoặc đích liên kết. Cả hai lần cùng 20.567 mục và `fa8b2ee194e3adacf52c12e449abc99e4229dceb00d315c89ab313c70a309dc2`. So hai mốc chỉ xác nhận không có thay đổi quan sát được ở hai đầu. Không đẩy nhánh hay gọi mạng ngoài. Remote của fixture là kho tạm trên máy.

KET_LUAN: changes_requested
