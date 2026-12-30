## ĐỐI CHIẾU LƯỢT TRƯỚC

**Yêu cầu sửa.** Đã xác nhận 4/5 finding cũ được vá thật. Còn 6 finding mở thuộc 3 lớp, gồm 1 P1, 3 P2 và 2 P3.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv76/runs/4484d352/ket-qua.json). Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict` với `--truoc` bản ghi lượt 2 cho **HỢP LỆ**, rc 0.

Nguồn đối chiếu là lượt 2 tại `d29c08165956af8790dd0cc4b8ace6866d68599a`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F06 | **VÁ HỜ** | Ép thiếu hai `CA_DAI` cho `TỔNG: ĐẠT` rồi 0/2 ca. `do.py` nay trả rc 1, kể cả khi cắt đầu ra sau `TỔNG` nhưng giữ rc thật. Mất hoặc lặp dòng `ok` cũng bị bác. Tuy nhiên, chỉ số mảnh sai vẫn có đường trả rc 0. |
| F07 | ĐÃ VÁ THẬT | PyYAML đọc `mission_issue` là số nguyên 2176. Đối chiếu đặc tả và lease g2 của wp2159 thấy cùng dùng 2159 và cùng băm đặc tả. H1 của r2 qua `_spec_merge`. Việc đóng băng vẫn chờ chủ kho theo E5. |
| F08 | ĐÃ VÁ THẬT | Bốn ID có dấu gạch nối chạy thật đạt 5/5 kể cả KEM, rc 0. Đầu ra mô phỏng đủ 2413 tên được nhận. Bỏ riêng `pl_f01_bo_bo-dem` cho rc 1 và nêu đúng tên. |
| F09 | ĐÃ VÁ THẬT | Cả ba phản chứng cũ đều làm `cham2176_ca_vang` ném `Chot2176`. Đã bắt được việc bỏ kiểm khi có nhiều đích, mất năm đối chứng 1187, mất hai đối chứng 1174 và chỉ truyền tập ca đích vào `chi_chay`. F11 ghi hai biểu hiện khác cùng lớp. |
| F10 | ĐÃ VÁ THẬT | Tiền tố hụt đứng sau tiền tố hợp lệ cho rc 2 ở cả ca và đột biến. `luong_canonical_chay_that` trên Linux trả rc 3 với 0/0 đạt, bỏ qua 1. Đột biến tương ứng cũng trả rc 3. |

## A. Bảng finding

Quy ước `Spec` là `ops/specs/wp2176-r2.md`, `Đo` là `ops/specs/wp2176/do.py`, `Test` và `Mảnh` là hai tệp kiểm thử trên cây T đã áp bản vá.

| ID | Mức | class_slug | Tệp:dòng | Sai gì, phép đo tái hiện và cách vá |
|---|---|---|---|---|
| F12 | P1 | `pham-vi-mien-cua-chu-kho` | Spec:40–49,148,177 · ADR-0060:43–56 | Lời chủ kho nêu **CI Windows**, nhưng đặc tả miễn luôn phép đo Windows tại máy của M3. M3 quy định hai lượt kiểm này độc lập. K6 tại `packet_loop.py:4201–4209` cũng kiểm bằng chứng Windows riêng. Phải tách hai phạm vi, giữ nghĩa vụ M3 tại máy cho tới khi có căn cứ miễn đúng bước. Không yêu cầu chạy Windows trong lượt review này. |
| F06 | P2 | `nghiem-thu-ket-qua-chay` | Đo:42–46 · Spec:128,134 | `- @nham -1/124` và `- @nham 123/123` cùng chọn đột biến cuối như `123/124`, đều rc 0. `cham2176_ten_trung t2176_ 21/21` trả rc 0 với **0/0 đột biến**. Kiểm `m > 0`, `0 <= j < m`, từ chối mảnh đột biến rỗng khi có yêu cầu đo, trả rc 2 cho cú pháp sai. Giữ kiểm hợp đủ 124 tên và kiểm riêng mảnh hợp lệ. |
| F11 | P2 | `acceptance-observation` | Test:9308–9313,12886–12893,23360–23400 | Hai lỗi tự dựng cùng sống sót qua **6/6 ca và 25/25 đột biến**, rc 0. Một là đưa `WINDOWS_ONLY` lên trước chốt trùng, khiến ca Windows trùng trên Linux thành `BO_QUA`. Hai là chỉ tính `vang` khi `not dot_bien_test`, khiến đột biến thật xóa đối chứng vẫn báo giết đúng ca. Bổ sung phép thử thứ tự hai chốt và đường nạp module kiểm thử thật, giữ đối chứng Windows đơn và module đủ ca. |
| F13 | P2 | `pham-vi-mien-cua-chu-kho` | Spec:46,49 · `packet_loop.py:4606–4608,4625–4634` | Quy trình ghi miễn trước `kiem-merge` chưa đủ để thực hiện lời miễn CI hậu merge. Tôi cô lập D2 bằng fixture, giữ các điều kiện độc lập đạt. CI master `failure` với miễn K6,K7 neo H cho rc 12. Miễn D2 neo H cũng rc 12. Miễn D2 neo merge commit M mới cho rc 0. Phải ghi riêng bước hậu merge, đúng neo M và căn cứ chủ kho, đồng thời kiểm các thành phần D2 khác để tránh miễn lan. |
| F14 | P3 | `nghiem-thu-ket-qua-chay` | Spec:136,179–180 · Mảnh:51–60 | A5 và `chua_do_duoc` khai CI PR chạy trọn sổ. Đo `chia(ten,16)` được 2116/2118 tên Linux, thiếu chính xác hai `CA_DAI`. Sửa cả hai câu thành tập ca bắt buộc sau khi loại `CA_DAI`. Giữ nguyên lời miễn và workflow đêm. |
| F15 | P3 | `nghiem-thu-ket-qua-chay` | Đo:24–29,40–41 | Dấu phẩy cuối tạo tiền tố rỗng, khiến `startswith("")` chọn mọi tên. Trên sổ thu nhỏ, `cham2176_ten_trung,` chạy 2/2 thay vì 1/1, rc 0. Trên bảng thật, `chon(["t2176_", ""])` chọn 2413 tên. Từ chối mục rỗng trước khi lọc để tránh vô tình chạy trọn bộ. Giữ `-` và `@nham` theo hợp đồng hiện tại. |

### Phản chứng F11

Hai thay đổi thử nghiệm được thực hiện trong scratch.

- Đảo thứ tự nhánh `if ten in WINDOWS_ONLY ...` và nhánh `if so_ten.count(ten) > 1`.
- Thay phép tính `vang` bằng `sorted((set(phai_chet) | set(doi_chung)) - set(ket_mut)) if not dot_bien_test else []`.

| Phép đo | T nguyên bản | T cài lỗi |
|---|---|---|
| Hai ca cùng tên `luong_canonical_chay_that` trên Linux | `TIN_DUNG_GIA`, nêu trùng hai lần | `BO_QUA` |
| Đột biến sửa tệp kiểm thử, bỏ `doctrine_scan_sach_xanh` khỏi `CASES` | rc 1, nêu tên vắng | rc 0, in `3 đối chứng khác họ còn sống` |
| A2–A3 nguyên văn | 6/6, 25/25, rc 0 | 6/6, 25/25, rc 0 |

Nguyên nhân của biểu hiện thứ hai là cả ba tên đột biến giả trong `_cham_mot2176` đều nằm ngoài `MUTANTS_NHAM_TEST`. Thay `sys.modules` bằng module giả chưa kiểm được nhánh `dot_bien_test=True`.

Mã T nguyên bản xử lý đúng hai phản chứng. F11 là thiếu sót về độ phủ nghiệm thu. A1 vẫn phát hiện thay đổi byte. Không đề nghị đổi cách chấm nhánh chung hoặc nhóm `cong_c_k4v_`.

## B. Bảng lớp

Nguồn lượt này là `dac_ta-3`, SHA `29f7f584d413b03d52695b712a73e673da4e40c1`.

| class_slug | Finding mở | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F11 | P2 | Mở | Bắt cả hai phản chứng mới, giữ các phản chứng F09 và đối chứng lành. |
| `nghiem-thu-ket-qua-chay` | F06, F14, F15 | P2 | Mở | Bác mảnh sai, mục rỗng, kiểm đủ tập tên thực chạy và khai đúng phạm vi CI. |
| `lien-ket-mission` | — | — | Đóng | Đã kiểm kiểu số, nguồn giao việc và tiền lệ lease. |
| `pham-vi-mien-cua-chu-kho` | F12, F13 | P1 | Mở, lớp mới | Tách Windows CI với M3 tại máy, miễn tiền merge với hậu merge, kiểm đúng neo và phạm vi từng quyết định. |

**Hội tụ 1/3 lớp, tức 33,33%.** Chuyển tiếp trước là 1/4, tức 25%.

Đây là hai chuyển tiếp liên tiếp dưới 50%. Theo ADR-0069 Q4.4, **đã chạm dừng cứng**, xử lý theo Q3.2. Hai lớp `acceptance-observation` và `nghiem-thu-ket-qua-chay` cũng đã xuất hiện ở ba lượt khác nhau. Giữ lịch sử lớp khi tách và ghi sổ theo ADR-0067, ADR-0069.

## C. Đã đo và giới hạn

### Định danh

| Hạng mục | Kết quả |
|---|---|
| Reviewed SHA | `29f7f584d413b03d52695b712a73e673da4e40c1` |
| Reviewed tree | `f3d5d1a2639ded0ecc08bcf83a33deed453c279b` |
| Nền B | `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` |
| Tree T trong scratch | `f79866b873b39a8443f875e1451460f1f02b5e47` |
| SHA-256 đặc tả | `980028e336ffa6eccb06462a30ca2fe694aa5bcf48bc5544c60b3a7424e30d7d` |
| SHA-256 bản vá | `f2972161cf179f91982c52c9c286e5c0078eb8560ead172c488102106906d50d` |
| SHA-256 công cụ đo | `9e8fa4226a43b6356d6beab835a70acf117ded6c3b6ac448d78805e623e373e2` |

Ba băm khớp cả Git blob và checkout. Snapshot đầu/cuối khớp HEAD, tree, index, diff và băm tệp ignored hiện có. Không quan sát thấy thay đổi trong kho được review.

### Bản vá và A4

Đối chiếu với bản vá lượt 2 xác nhận phần thay đổi chỉ gồm `_cham_mot2176`, `cham2176_ca_vang` và ba đột biến mới.

| Chỉ số | B | T |
|---|---:|---:|
| Ca đăng ký trước lọc nền | 2113 | 2119 |
| Ca sau lọc Linux | 2112 | 2118 |
| Tổng đột biến | 2392 | 2413 |
| Đột biến nhắm tệp kiểm thử | 103 | 124 |
| Đột biến `t2176_*` | 0 | 21 |
| Đột biến nhắm sản phẩm | 2289 | 2289 |

**Lập luận A4 đúng cho phần đổi nguồn đối chứng và phân hạng.** `_legacy_main` khởi tạo `suite = sys.modules[__name__]`, chỉ thay module khi `dot_bien_test` đúng. Đối với đột biến sản phẩm, hai nguồn trùng nhau. Cả 124 tên nhắm kiểm thử đều có trong bảng, thứ tự ổn định qua năm giá trị `PYTHONHASHSEED` đã thử.

Con số 25 của A3 cũng đúng, gồm 21 tên mới, ba tên đổi màu và một đối chứng sản phẩm.

### Đột biến đổi màu

Đã chạy lại ba tên trên B, B cộng riêng G1–G3 và T.

| Đột biến | B | B + G1–G3 | T |
|---|---|---|---|
| `bien_nhan_root_xuong_dong_tha_vo_dieu_kien` | ok | Tín dụng giả | ok |
| `t822_m6_boqua_rua_sap` | ok | Vẫn xanh | ok |
| `t2114_bo_boqua` | ok | Mất mỏ neo | ok |

Xác nhận cả ba chuyển màu. Chưa kiểm độc lập tính đầy đủ trên toàn bảng.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Bằng chứng |
|---|---|---|
| `passed` | `git apply --check`, `git apply --index`, `git diff --cached --check` | rc 0, đúng hai blob, mode 100644, +232/−16. |
| `passed` | `do.py` nguyên văn A2–A3 | rc 0, 6/6 ca, 25/25 đột biến, bỏ qua 0. |
| `passed` | B chỉ thêm sáu ca | Năm ca đỏ, một ca xanh đúng dự kiến. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` t100–t103 | Bốn lệnh rc 0. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | Phản chứng `do.py` | Ca nền đỏ, thiếu ca, thiếu hoặc lặp `ok`, rc bộ chia mảnh khác 0 đều bị bác. Thiếu dòng nền trả rc 2. |
| `failed` | Phản chứng F06, F11, F15 | Các đường báo đạt sai đã tái hiện ở bảng finding. |
| `failed` | Hai đột biến `k2g2156_*` của #2177 | Ba lượt mỗi bên B và T đều rc 1, cùng chữ ký `VẪN XANH`. |
| `skipped` | `luong_canonical_chay_that_dao_os_name` | Linux, rc 3, ghi đúng một ID bỏ qua. |
| `not_run` | Trọn A4, trọn sổ ca, trọn bảng đột biến, launcher_test, selftest, Windows và full mutant audit | Theo phạm vi được giao. |
| `not_measured` | GitHub trực tuyến, PR #1726, quyết định miễn neo ứng viên thật, CI thực tế | Review offline, chưa có commit ứng viên mã. |

`git diff --check B HEAD` của nhánh đặc tả trả rc 2 do năm dòng ngữ cảnh trống trong tệp patch. Với cấu hình whitespace của `ci_duong_nhanh.py`, rc 0. Diff mã B–T sạch.

### Quy trình

- H1 và classifier đạt. Review Class là `sensitive`. Hai OID ADR-0053 và ADR-0055 qua kiểm introduction, parent và first-parent trên mirror không shallow.
- Đếm 575 ref `origin` cục bộ, 54 blob lease có write set liên quan. Hạn gần nhất là `2026-12-30T01:34:25Z`, đã qua.
- `luat_dung` dẫn đúng ADR-0069. `pham_vi_e` khai E5 thận trọng phù hợp. `hinh_dang_ke_thua` giữ lịch sử hai lượt trước. Trần review đặc tả r2 đã dùng 1/2, nhưng điều kiện dừng cứng độc lập đã chạm.
- Phép thử D2 dùng fixture cô lập, thay các phép kiểm độc lập bằng đối chứng đạt. Đây là bằng chứng về cách cổng xử lý miễn, không phải biên nhận đóng WP thật.

Môi trường Linux x86_64, Git 2.43.0, Python đo ca 3.12.3, Python validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `4484d3525b7942a7a3568e665ef19760`. Model phục vụ và effort chưa đo được từ receipt. Sandbox `workspace-write`, hai cây thử nằm ngoài checkout được review.

## D. Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` vì diff mã chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier thật trả `required` trên cả nhánh đặc tả và tree T. M9 trả `True` cho cả hai. Lời miễn CI Windows và full mutant audit đã được ghi nhận theo chỉ thị. Phạm vi Windows tại máy còn vướng F12.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE:** còn P1/P2 mở, chạm dừng cứng ADR-0069 và chưa có phê duyệt theo E5.

KET_LUAN: changes_requested
