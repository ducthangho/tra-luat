## ĐỐI CHIẾU LƯỢT TRƯỚC

**Yêu cầu sửa.** Đã xác nhận 5/7 finding cũ được vá thật. Còn 2 finding cũ và 3 finding mới, gồm 2 P1, 2 P2, 1 P3.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv76/runs/2b49f5b7/ket-qua.json). Kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2176/review/verdict_lop/dac_ta-1.json` cho **HỢP LỆ**, rc 0.

Nguồn đối chiếu là lượt 1 tại `4244950d685ef8267fbc0c54c00da9d6c1d90ce0`.

| ID | Phân loại | Bằng chứng tự đo trên bản vá mới |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | Đăng ký trùng ca root, ném `CliSapDo` và `RuntimeError` đều thành tín dụng giả. Tổng 3 lỗi, rc 1. Đột biến `BoQua` trần thật vẫn bị giết. |
| F02 | ĐÃ VÁ THẬT | `t2114_doi_chung_ve_cli` và phản chứng thay `return DOI_CHUNG_KHONG_CLI` bằng `return ()` đều chạy đủ ba đối chứng gốc, rc 0. |
| F03 | ĐÃ VÁ THẬT | Linux trả `BoQua`, `__cause__ = None`, `BO_QUA` cho ca Windows. G3 đã khai rõ ngoại lệ. Ma trận sáu họ × bảy kiểu ném đạt. |
| F04 | ĐÃ VÁ THẬT | Ba đột biến cũ `== 2`, chỉ kiểm bộ lọc một tên và cho phép `not ex.__suppress_context__` đều bị bắt đúng bằng `Chot2176`. |
| F05 | ĐÃ VÁ THẬT | Chạy riêng 13 tên cũ vẫn rc 1 sau 13 dòng `ok`. Lệnh A2–A3 mới có đối chứng sản phẩm, đạt 6/6 và đủ 22 dòng đột biến `ok`, rc 0. |
| F06 | VÁ HỜ | Phân biệt được ba chữ ký lỗi cũ. Tuy nhiên, phép so vẫn bỏ qua rc cuối mảnh và bằng chứng chạy `CA_DAI`. Phản chứng bên dưới. |
| F07 | VÁ HỜ | YAML đã có trường `mission_issue`, nhưng giá trị là `None`. §3.2 yêu cầu số. Chưa có căn cứ ngoại lệ riêng cho wp2176 trong hồ sơ được giao. |

## A. Bảng finding

`Spec` là `ops/specs/wp2176-r1.md`, `Đo` là `ops/specs/wp2176/do.py`. Dòng `Test` và `Mảnh` tính trên hai tệp `.claude/dev/packet_loop_test*.py` của cây T đã áp bản vá.

| ID | Mức | class_slug | Tệp:dòng | Sai gì, phép đo tái hiện và cách vá |
|---|---|---|---|---|
| F06 | P1 | `nghiem-thu-ket-qua-chay` | Đo:32–44, Spec:119–121, Mảnh:111–114,175–176 | Bỏ hai `CA_DAI` trong phép chạy tập trung cho `TỔNG: ĐẠT`, tiếp theo là `ĐỎ`, `0/2 ca`, `rc=1`. Log nhỏ cùng dạng và log cắt ngay sau `TỔNG` đều được `so` nhận rc 0. Sau khi sửa riêng regex F08 trong bộ nhớ, bộ log giả đủ 2392/2410 tên cũng cho rc 0. Phải kiểm dòng kết thúc `MẢNH`, rc thực, phân hoạch j/m, đủ ca dài ở mảnh 0 và tính toàn vẹn từng lượt. |
| F07 | P2 | `lien-ket-mission` | Spec:11,32 · Protocol:229 | `yaml.safe_load` trả `mission_issue=None`. Có tiền lệ wp1978 dùng null với hồ sơ duyệt riêng. Chưa thấy căn cứ tương ứng của wp2176. Bổ sung số Mission có thẩm quyền hoặc dẫn quyết định cho phép packet độc lập trước đóng băng. |
| F08 | P1 | `nghiem-thu-ket-qua-chay` | Đo:35,44 · Test:7852–7853 | Regex `[A-Za-z0-9_]+` bỏ sót bốn tên thật có dấu gạch nối. Chạy riêng cả bốn đạt rc 0. `do.py so` trên log giả đủ toàn bộ tên lại trả rc 2, báo mỗi tên có 0 dòng ở cả B và T. Cần đọc ID theo định dạng đầu ra thật, đối chiếu trực tiếp tập `MUTANTS` và bổ sung phép thử với toàn bộ tên hiện hành. |
| F09 | P2 | `acceptance-observation` | Test:12886–12898,23360–23389 | Sáu ca mới vẫn xanh khi thêm `if len(phai_chet)>1: vang=[]`. Phản chứng hai đích thiếu một cho `ok … giết 2 ca đích`, rc 0. Đổi hai hàm đối chứng bổ sung sang `suite._controls1187` và `suite._controls1174` cũng sống sót, dù làm mất lần lượt năm và hai đối chứng. Mở rộng `_cham_mot2176` cho nhiều đích, hai họ đối chứng và kiểm tập `chi_chay` thực nhận. |
| F10 | P3 | `nghiem-thu-ket-qua-chay` | Đo:18–23 | `ca T cham2176_ten_trung,khong_co_ca_2176` trả rc 0 dù tiền tố thứ hai không khớp. Chạy riêng `luong_canonical_chay_that` trên Linux cũng rc 0 với 0/0 đạt, bỏ qua 1. Kiểm từng tiền tố và báo riêng trạng thái không đo được. A2 hiện có điều kiện 6/6 và bỏ qua 0 nên vẫn phát hiện thiếu ca. |

Bốn ID của F08 đã chạy thật và đều in `ok`:

- `pl_f01_bo_bo-dem`
- `pl_f01_bo_loi-goi`
- `pl_f01_bo_dem-goi`
- `pl_f01_bo_dem-vong`

F09 là thiếu sót về độ phủ kiểm thử. Mã T nguyên bản đã bác đúng cả ba phản chứng nhiều đích và đối chứng bổ sung. Không yêu cầu thay cách chấm nhánh chung hay `cong_c_k4v_`.

## B. Bảng lớp

Nguồn lượt này là `dac_ta-2`, SHA `d29c08165956af8790dd0cc4b8ace6866d68599a`.

| class_slug | Finding mở | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F09 | P2 | Mở | Bắt được đột biến nhiều đích, đối chứng bổ sung và giữ các phản chứng F01, F02, F04. |
| `boqua-thieu-nguon` | — | — | Đóng | Đã phân biệt bỏ qua theo nền, nguyên nhân tường minh, ngữ cảnh ngầm và cú sập. |
| `nghiem-thu-ket-qua-chay` | F06, F08, F10 | P1 | Mở | Đọc đủ tên thật, kiểm từng mảnh và rc, từ chối log thiếu bằng chứng, kiểm đủ tiền tố. |
| `lien-ket-mission` | F07 | P2 | Mở | Đối chiếu nguồn Mission hoặc ngoại lệ được duyệt. |

**Hội tụ 1/4 lớp, tức 25%.** Không có slug mới. Ba lớp còn mở xuất hiện lần thứ hai. Đây là chuyển tiếp đầu tiên dưới 50%.

## C. Đã đo và giới hạn

### Định danh

| Hạng mục | Kết quả |
|---|---|
| Reviewed SHA | `d29c08165956af8790dd0cc4b8ace6866d68599a` |
| Reviewed tree | `d53d06f5dfaed62a5504b48798d15ddb0b882f86` |
| B | `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` |
| Tree T trong scratch | `06c2f93d63c7985b7eca114f5b47596555efe13e` |
| SHA-256 đặc tả | `44911ec56cb16a0c04644c6164f7977592f7bec82b871c25416293faa493ea49` |
| SHA-256 bản vá | `189ec5660bf7833b377ba7199d8bdc5f5cf60e5a3be90ccfcba769a6f1826ee9` |
| SHA-256 công cụ đo | `8a348190ab5c943eddedff711d5bfff4de55c50c0cd553675e3554f582e07830` |

Cả ba băm khớp Git blob và checkout. Snapshot đầu/cuối khớp HEAD, tree, diff, index, nội dung tracked và ignored. Không quan sát thấy thay đổi kho được review.

### Danh sách đổi màu

Đã chạy lại nhóm đột biến liên quan trên B, B cộng riêng G1–G3 và T.

| Đột biến | B | B cộng G1–G3 | T |
|---|---|---|---|
| `bien_nhan_root_xuong_dong_tha_vo_dieu_kien` | ok | Tín dụng giả | ok |
| `t822_m6_boqua_rua_sap` | ok | Vẫn xanh | ok |
| `t2114_bo_boqua` | ok | Mất mỏ neo | ok |

Xác nhận đủ ba chuyển màu được nêu tên. Chưa xác nhận độc lập tính đầy đủ trên toàn bảng. Các thư mục log `/dev/shm/w76b/{B,T,nen,dai}` không hiện diện trong môi trường review. Không tính việc thiếu log đang chạy hoặc thiếu `so-do-r1.md` thành finding.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Bằng chứng |
|---|---|---|
| `passed` | `git apply --check`, `git apply --index`, `git diff --cached --check` | rc 0. Đúng hai blob, mode 100644, +218/−16. |
| `passed` | Lệnh `do.py ca` nguyên văn A2–A3 | rc 0, 6/6, bỏ qua 0, 22 đột biến `ok`, gồm 18 `t2176_*`. |
| `passed` | B chỉ thêm sáu ca | Năm ca đỏ đúng dự kiến, một ca xanh. |
| `passed` | Phản chứng `--manh`, `--gom` | Cả hai phát hiện và nêu đủ hai tên trùng. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` t100–t103 | Bốn lệnh rc 0. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | Log giả mất dòng, thiếu tệp, thiếu `TỔNG`, đĩa đầy, ca nền đỏ | rc 2. Đổi chữ ký hoặc tên mới đỏ cho rc 1. Nợ đỏ cùng chữ ký cho rc 3 trên bảng nhỏ. |
| `failed` | `do.py so` với tập tên đầy đủ | rc 2 vì F08. |
| `failed` | Phản chứng log thiếu kết thúc và ca dài | Báo đạt giả sau khi cô lập F08. |
| `failed` | Hai đột biến `k2g2156_*` của #2177 | Ba lượt mỗi bên B và T đều rc 1, cùng chữ ký `VẪN XANH`. |
| `skipped` | `luong_canonical_chay_that_dao_os_name` | Bỏ qua trên Linux, không tính giết. |
| `not_run` | Trọn sổ, trọn bảng, launcher, selftest, toàn bộ `ci_duong_nhanh_test.py`, Windows thật, `full_mutant_audit` | Theo phạm vi review và ADR-0072. |

`git diff --check B HEAD` trên nhánh đặc tả trả rc 2 ở năm dòng ngữ cảnh trống trong tệp patch. Với cấu hình whitespace của `ci_duong_nhanh.py`, rc 0. Diff mã B–T sạch.

### Nghiệm thu và quy trình

- **A1–A3** có bằng chứng dương và âm. Sổ Linux đúng 2112 → 2118 ca, bảng đột biến đúng 2392 → 2410 tên.
- **A4a** chưa dùng được vì F06 và F08. **A4b** vẫn chặn. Hai lỗi #2177 đã tái hiện cùng chữ ký ba lần mỗi bên theo ADR-0072 Q3. Giữ kết quả đỏ. Nếu #2177 land và đổi blob thì phải đo lại, ra revision mới. Miễn của chủ kho phải đúng bước, đúng SHA và có căn cứ theo ADR-0060. Miễn thủ tục A4 không tự miễn required check hoặc K7.
- **A5** chạy được các phép tập trung. Phần nặng để sau approve.
- **H1 và trần** qua `_spec_merge`. Hai OID khai ADR-0053, ADR-0055 đều qua ba phép kiểm introduction, parent và first-parent trên mirror không shallow. Classifier trả `sensitive`. Đếm lại 54 blob lease có write set liên quan, không thấy lease còn hạn trong 575 ref `origin` cục bộ.
- **`luat_dung`, `pham_vi_e`, `chua_do_duoc`** khai E5 thận trọng phù hợp. ADR-0069 áp trần thấp hơn. Đã dùng **2/2 lời gọi Codex review đặc tả r1**. Không gọi lượt thứ ba trên r1. Nếu cần vượt trần này, áp Q3 của ADR-0069 và giữ lịch sử lớp.
- **Giới hạn** chưa xác minh trực tuyến #1726, #2177 hoặc authority cấp lease. `origin/master` cục bộ tại `9dbca2751c5aef61d3ad2f127313a064a1f289ab` chỉ đổi hai tệp `ops/don_rac*.py` so với B.

Môi trường Linux x86_64, Git 2.43.0, Python đo ca 3.12.3, Python validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `2b49f5b7fb954828ad88e6df4d7c0cf8`. Model phục vụ và effort chưa đo được từ receipt. Sandbox `workspace-write`, hai cây thử nằm ngoài checkout được review.

## D. Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` do đặc tả khai `windows: required` và diff mã chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier thật trả `required` trên cả nhánh đặc tả và tree T. M9 trả `True` cho cả hai phạm vi. Chưa có bằng chứng Windows thật hoặc `full_mutant_audit`.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE:** còn finding P1/P2, A4 chưa đạt, thiếu Windows, M9 và phê duyệt theo E5.

KET_LUAN: changes_requested
