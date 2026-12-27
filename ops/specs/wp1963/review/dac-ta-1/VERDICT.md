# Review đặc tả #1963 r2 — changes_requested

**Có 5 finding P2 và 2 finding P3.** Điểm chặn chính là A1 có thể đỏ dù thi công đúng, vì B và T chạy khác tập phản chứng theo chính cơ chế WP1460 hiện hành.

## 1. Định danh và phạm vi

| Thuộc tính | Kết quả |
|---|---|
| `reviewed_sha` | `21261f41fd0bdba42c2f30c78d9b36ba97239be2` |
| Tree | `07365c6363ccb1d38e0b63ec975edac197e04720` |
| Mốc soạn | `9446129966eefc534a5d2bf8ffb9f84b328a0524` |
| Spec SHA-256 | `32dd668ac842facae53fdd6b2c998834eae2d7f4158e175fd6b29475729637fb` |
| Revision / generation dự kiến | 2 / 1, chưa cấp lease |
| Lượt | `dac_ta-3`, lượt đầu của r2 |
| Review Class | `sensitive`, classifier xác nhận |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` |
| Run | `414c37d7b2f54a30aa71d866a6909876` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux, Python 3.13.18, Ruff 0.17.8, sandbox `workspace-write`, thao tác review chỉ đọc |

Băm blob đặc tả và bản checkout khớp nhau. Write set thi công khai đúng một tệp `.claude/dev/ci_dang_ky_test.py`.

## 2. Findings

### G01 · P2 · `sample-group-classification`

**`ops/specs/wp1963-r2.md:47,107,133`**

A1 đòi tập ca T bằng tập B cộng đúng các tên `p1963-*`. Điều kiện này sai ngay trên mốc soạn và bản thử a3.

Tự đo bằng `python3 -B`, gọi `doc_diff`, `ke_hoach` và `bo_qua_dot_bien_1460` với GOC là mốc soạn, DAU là `942d5420e7b4618efda13f64936ad2118b104848`. Dùng kho a3 để đọc cả hai Git object. `git diff --exit-code HEAD^ HEAD` trên năm đầu vào WP1460 trả rc 0, xác nhận checkout review có cùng đầu vào với B.

| Phép đo | B | a3 |
|---|---|---|
| Diff | Một tệp registry | Một tệp registry |
| Vector chế độ | nhẹ, nhẹ, nhẹ, đủ | nhẹ, nhẹ, nhẹ, đủ |
| `bo_qua_dot_bien_1460` | `(5, B)` | `None` |
| Ca `wp1460-hop-dong-lenh-kiem-dot-bien` | Bỏ qua | Chạy |

Lệnh đo rc 0, không có ngoại lệ ở cả hai phép kiểm WP1460.

Nguyên nhân nằm tại `.claude/dev/ci_dang_ky_test.py:1921,1963–1999,2016–2037`. Chính tệp sắp sửa thuộc `V_CO_DINH_1460`. Tệp trên B trùng byte GOC, còn T thì khác.

Đối chiếu thêm `registry-7.json` bằng `rg -n '^"phan_chung"'` cho năm lượt 2276 và hai lượt 2277. Hai lượt 2277 là `51935722430` và `52035540931`. Đã kiểm lại tên ca chênh lệch từ log gốc. Do đó câu mô tả cố định 2276 ca trên CI ở dòng 47 cũng sai.

**Đề nghị sửa:** Tách phép đo tương đương với diff PR thật khỏi phép đo tốc độ cùng khối lượng. A1 cần kiểm quyết định bỏ qua WP1460 theo từng cây và giải thích chính xác chênh lệch hợp lệ. A5 cần khóa cùng tập việc thực chạy, kể cả WP1460. Có thể dùng một GOC đối chứng khiến cả hai chạy đủ WP1460. Tôi đã thử GOC `3bdd0ffd300c3249451ea3722e85651279fc3c19`, cả hai trả `None` và cùng vector nhẹ, đủ, đủ, đủ. Phải ghi rõ đây là nhóm đối chứng riêng.

### G02 · P2 · `result-collection-on-failure`

**`ops/specs/wp1963-r2.md:78–79,107,132–134`**

A5 chỉ đặt ngưỡng thời gian, CPU, RAM và swap. Chưa quy định điều kiện một lượt được nhận làm mẫu hiệu năng khi tiền kiểm, phản chứng, bộ test hoặc hạ tầng đỏ.

`cat a63/a2_rc.txt` và đọc JSON trong `a63/a2_chay.txt` cho kết quả:

- rc tổng 1, thời gian 2763 giây.
- Đủ 29 bộ, hai bộ rc 1.
- Phản chứng con rc 0 nhưng cha từ chối do thiếu 36 dòng ca.
- Dòng cuối `TỔNG: ĐỎ`.

Đây là lượt có thật, thu được thời gian và đủ báo cáo từng bộ dù kết quả đỏ. A1 còn cho phép hai bên cùng đỏ vì thiếu công cụ. A5 không loại những mẫu này, cũng không yêu cầu xác minh tương đương ở từng lượt trong bốn lượt đo.

Ở `.claude/dev/ci_dang_ky_test.py:5294–5303`, tiền kiểm đỏ cũng bỏ toàn bộ phản chứng và vẫn chạy các bộ. Khi ấy thời gian thu được không đại diện cho mục tiêu tối ưu.

**Đề nghị sửa:** Mỗi lượt A5 phải có rc tổng 0, tiền kiểm đạt, phản chứng đủ, từng bộ đạt và JSON hợp lệ, cùng nhóm thực thi theo G01. Lưu riêng mẫu lỗi và lý do loại. Không dùng hai lượt cùng đỏ để chứng minh hiệu năng. Giữ riêng phép đối chiếu lỗi môi trường của A1.

### G03 · P2 · `verdict-predecessor-gap`

**`ops/specs/wp1963-r2.md:149`**

Đặc tả dự kiến bắt đầu bản ghi `verdict_lop.v1` từ `dac_ta-3`, đồng thời khai không dựng lại được cả hai bản ghi trước.

Điều này không đáp ứng ADR-0069 Q5 dòng 78–97 và `.claude/dev/packet_loop.py:7759–7788`.

Tự đo trên một cặp biên nhận có sẵn trong kho:

```bash
p=ops/specs/wp1945/review/verdict_lop
python3 -B .claude/dev/packet_loop.py kiem-verdict "$p/dac_ta-3.json"
```

Rc 12, báo `luot 3 cần --truoc`.

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  "$p/dac_ta-3.json" --truoc "$p/dac_ta-2.json"
```

Rc 0, biên nhận hợp lệ.

`git ls-tree -r --name-only` trên cả SHA review và SHA r1 không trả tệp nào dưới `ops/specs/wp1963/review`.

**Đề nghị sửa:** Khôi phục biên nhận tiền nhiệm từ bằng chứng gốc đủ tin cậy, trước hết là lượt 2. Nếu thiếu dữ liệu bắt buộc, ghi rõ tình trạng chưa thể xác minh chuỗi Q5 và xử lý theo authority hiện hành trước khi đóng băng. Không tự đặt lại số lượt, dựng băm hoặc coi chuỗi bắt đầu từ 3 là hợp lệ.

### G04 · P2 · `scope-delta-incomplete`

**`ops/specs/wp1963-r2.md:32–41,85–100,133`**

Bảng thay đổi phạm vi chưa phản ánh đủ những cam kết r1 được bỏ, trong khi dòng 32 gắn việc duyệt băm với chính bảng thay đổi này.

Tự đo bằng:

```bash
git show ad05d3c41f1ea82bb2806dfd1c79c2930c2bc2d8:ops/specs/wp1963-p3-r1.md | nl -ba
```

Rc 0. SHA-256 r1 đúng `4ce987a46506d013787b0b423cb13a58d1733839f9cf21c8c2add3eb804b3a06`.

| Nghĩa vụ r1 | Thay đổi thực ở r2 |
|---|---|
| Dòng 25–29, cùng H, manifest và quota | So hai SHA, bỏ phần lớn điều kiện khóa môi trường |
| Dòng 34, checkout, Git dir, index, HOME và cache riêng | Dùng chung checkout, chỉ cách ly tiến trình và thư mục tạm |
| Dòng 36–39, thu hồi cây và phân loại sự cố | Không còn điều kiện nghiệm thu tương ứng |
| Dòng 43–53, giữ thứ tự log và kiểm nhiều nhánh lỗi | Đảo thứ tự log phản chứng, giảm ma trận đối chứng |
| Dòng 57–66, tối thiểu năm cặp mỗi nhóm, có audit | Hai cặp trên một cấu hình PR |
| Dòng 68, dự kiến local, tách khi vượt trần | Cloud, một tệp |

Ngoài ra, r1 dòng 68 chỉ đề xuất tách khi vượt trần. Câu “r1 tốn ba packet” ở r2 dòng 41 chưa có căn cứ trong văn bản r1 được giao.

**Đề nghị sửa:** Bổ sung bảng thay đổi theo từng nghĩa vụ, đặc biệt cô lập, điều kiện nhận mẫu và xử lý sự cố. Phân biệt quyết định thiết kế mới với điều r1 thực sự bắt buộc. Không nhất thiết khôi phục tất cả yêu cầu r1.

### G05 · P2 · `cli-exclusive-flag`

**`ops/specs/wp1963-r2.md:85,108–114`**

Mục tiêu 1 yêu cầu cờ mới đi kèm **bất kỳ** đối số khác đều trả 2. A2 chỉ kiểm một tổ hợp và để lọt trường hợp thực tế trên bản thử.

Tự đo trong `tac/a3`:

| Lệnh với `python3 -B .claude/dev/ci_dang_ky_test.py` | Rc |
|---|---:|
| `--chi-phan-chung --chay` | 2 |
| `--chi-phan-chung --help` | 0 |
| `--chi-phan-chung -h` | 0 |

Hai lệnh sau in trợ giúp. Nguyên nhân ở bản thử dòng 5382–5385, `argparse` xử lý trợ giúp trước khi đến nhánh kiểm tổ hợp.

Đây là ví dụ A2 có thể xanh trong khi mục tiêu 1 chưa đạt. Bản thử chỉ là bằng chứng về thiếu sót của phép nghiệm thu.

**Đề nghị sửa:** Bổ sung ca CLI thật cho họ cờ trợ giúp, cả hai thứ tự đối số, cờ lặp và các nhánh lệnh riêng. Chốt cách xử lý viết tắt. Nếu muốn giữ ngoại lệ trợ giúp thì ghi rõ trong mục tiêu 1.

### G06 · P3 · `child-case-inventory`

**`ops/specs/wp1963-r2.md:91,107–114`**

Bốn điều kiện nhận chứng minh log tự nhất quán. Chúng chưa chứng minh tiến trình con đã chạy đúng danh sách ca dự kiến của T.

Tôi đã phát lại phần phản chứng có sẵn trong bảy log gốc, bỏ tiền tố thời gian, qua `nhan_phan_chung` của a3. Lệnh Python rc 0. Cả bảy đều trả `[]`, dù mỗi log có 0 ca `p1963-*`. Log phản chứng a3 cũng được nhận, còn phần phản chứng a2 bị từ chối đúng lý do thiếu dòng.

Chưa quan sát trường hợp tiến trình con thật của a3 tự đánh mất đồng thời ca và số đếm. Vì vậy giữ P3.

**Đề nghị sửa:** Khai giới hạn của bộ nhận, kiểm độc lập danh sách 36 tên mới tại nghiệm thu và đối chiếu tập ca cũ theo trạng thái WP1460. Không ghim cứng một tổng N cho mọi môi trường.

### G07 · P3 · `nested-process-cleanup`

**`ops/specs/wp1963-r2.md:49,89–91,99–100`**

`_chay_co_lap` tạo session và `BIEN_MOC` mới trong mỗi lần gọi. Bản thân `phan_chung()` lại gọi `_chay_co_lap` lồng nhau.

`rg -n 'BIEN_MOC|start_new_session|_chay_co_lap|_pid_song' .claude/dev/ci_dang_ky_test.py` xác nhận:

- Dòng 1324–1371 tìm hậu duệ theo nhóm hoặc dấu môi trường.
- Dòng 1343–1352 thay dấu và tạo nhóm mới.
- Dòng 4466–4490, 4689 có các lần gọi lồng, gồm ca hậu duệ thoát nhóm.

Nếu tiến trình phản chứng ngoài bị dừng trong lúc lớp trong còn chạy, cơ chế ngoài không bảo đảm tìm lại mọi hậu duệ đã đổi cả nhóm và dấu. Chưa đo được sự cố thực trong lượt trọn được cung cấp.

**Đề nghị sửa:** Bổ sung đối chứng thu hồi khi lớp ngoài gặp lỗi trong lúc lớp trong đang chạy. Kiểm không còn hậu duệ và không ảnh hưởng bộ bên cạnh. Khai giới hạn nếu chưa chứng minh được.

## 3. Bảng lớp

Nguồn chung của lượt này là `dac_ta-3`, SHA `21261f41fd0bdba42c2f30c78d9b36ba97239be2`.

| `class_slug` | ID | Mức mở | Lịch sử | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `sample-group-classification` | G01 | P2 | Tái mở từ r1 | So tập ca, WP1460 và mode thực của từng cặp |
| `result-collection-on-failure` | G02 | P2 | Tái mở từ r1 | Mẫu lỗi không được tính hiệu năng |
| `verdict-predecessor-gap` | G03 | P2 | Mới | Kiểm chuỗi Q5 với tiền nhiệm hợp lệ |
| `scope-delta-incomplete` | G04 | P2 | Mới | Đối chiếu toàn bộ nghĩa vụ r1 với r2 |
| `cli-exclusive-flag` | G05 | P2 | Mới | Ma trận CLI thật khớp hợp đồng |
| `child-case-inventory` | G06 | P3 | Mới | Kiểm tập tên độc lập với tổng con |
| `nested-process-cleanup` | G07 | P3 | Mới | Thu hồi đầy đủ qua các lớp cách ly |

**Tổng 7 lớp, 7 finding.** Hai lớp kế thừa được nối theo tên tại mục `hinh_dang_ke_thua`. Mỗi lớp ấy hiện có hai lần xuất hiện theo lịch sử được cung cấp.

### ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt đầu của r2. Theo dòng 149, lượt liền trước của r1 đã đóng cả hai finding và không còn finding mở. Không có finding mở từ lượt ấy cần gán lại một trong bốn nhãn.

Không có biên nhận gốc để độc lập xác nhận từng ID và nhãn lịch sử. Tôi không dựng lại chúng. G01 và G02 là biểu hiện tái mở được tự đo trên r2. Tỷ lệ hội tụ với tập mở trước rỗng là `N/A`.

## 4. Kết quả đo độc lập

### Số đo

`python3 -B ops/specs/wp1963/do/uoc_luong.py` rc 0. Băm script và dữ liệu đều khớp đặc tả. Đọc lại bảy log gốc cho dữ liệu trích khớp cả bảy bản ghi JSON.

| Run | Trước bộ đầu | Chuỗi bộ | Cộng | Cận trên | Chiếm suất |
|---|---:|---:|---:|---:|---:|
| 51927446990 | 18,6 | 21,2 | 39,8 | 18,6 | 9,3 |
| 51931139992 | 19,8 | 22,9 | 42,7 | 19,8 | 10,0 |
| 51935722430 | 22,1 | 34,7 | 56,8 | 22,1 | 10,6 |
| 52013394838 | 30,3 | 40,8 | 71,1 | 30,3 | 14,9 |
| 52035467304 | 18,4 | 27,2 | 45,6 | 18,4 | 9,5 |
| 52035540931 | 37,0 | 73,9 | 110,8 | 37,0 | 18,6 |
| 52046080900 | 21,8 | 32,4 | 54,2 | 21,8 | 10,9 |

Trung vị 21,8 phút. Hai khoảng làm tròn 9–19 và 18–37 phút đúng theo mô phỏng. Năm PR, hai push, N=2, 4 nhân đều khớp. Số ca phản chứng thay đổi như G01.

### Bản thử và nghiệm thu

| Kiểm tra | Kết quả |
|---|---|
| `git -C tac/a3 diff --numstat HEAD~2 HEAD` | 1 tệp, +150/-9 |
| `git -C tac/a3 diff --check HEAD~2 HEAD` | rc 0 |
| `ca_wp1963` | 21/21 đạt |
| `dot_bien_wp1963` | Nền đạt, 13/13 đúng tập ca đỏ theo bảng |
| Thời gian hai hàm trên và đọc log a3 | 6,169 giây, rc 0 |
| `python3 -B -m ruff check --no-cache --select F` trên tệp a3 | rc 0, không cảnh báo |
| `loi_ruff_ci()` | 3 chốt, 0 lỗi ở cả hai cây |
| `loi_workflow_dot_bien_du()` | `[]` ở cả hai cây |
| `bam_gate_registry()` | Khớp ghim ở cả hai cây |
| Log a2 | 2763 giây, phản chứng 1331,765 giây, chuỗi bộ 2762,346 giây |
| RAM theo `ram.txt` | Đỉnh mẫu 5219 MiB, khoảng 5,1 GiB |
| Log a3 | 2313 tên duy nhất, 36 tên mới, 2277 tên cũ trùng hoàn toàn a2 |

Số 36 gồm 21 ca hàm, 13 đột biến, một bản sao nền và một ca CLI.

### Cơ chế, consumer và audit

- Không phát hiện đường ghi chung trực tiếp giữa hai phía vào checkout, Git index, HOME hay cổng cố định trong phạm vi mã đã rà. `os.environ`, `DA_NOI`, `stdout` và `_NHO_1460` được tách theo tiến trình. `nap_ban_sao` chia sẻ cache trong cùng tiến trình theo cơ chế hiện hành.
- Có các ca nhạy tải tại `ci_dang_ky_test.py:4455–4489`, `doc_receipt_thu_hoi_test.py:1210–1230`, `launcher_agy_api_test.py:187–197`. Log a2 chưa cho thấy chúng đỏ do chạy chồng. Chưa đủ số lượt để kết luận hết chập chờn.
- Audit có hạn job 150 phút, hạn tiến trình con 5400 giây. Đo `ke_hoach(None, manh=BO_MANH)` cho vector nhẹ, đủ, đủ, đủ. Chỉ `nhanh_don_duoc_test.py` được ép nhẹ vì phần đột biến đã chia mảnh. Không phát hiện thay đổi hợp đồng mảnh/gom.
- `ops/danh_gia_gate.py:41,94–100` đọc dòng tổng cuối và dòng registry đỏ. `ops/ci_provenance.py:185–190` import `MOI` và `bang_chung_xanh`. `ops/specs/wp1434-r3/do/thu_thap.py:234–258` đọc bản ghi thời gian cuối. Không phát hiện ghim băm toàn tệp hoặc consumer bắt thứ tự phản chứng cũ.
- Đã chạy riêng `c80`, `a130`, `k01`, `k02`, `k03` thuộc ba bộ A4. Cả năm đạt trên checkout review và a3, rc 0 ở mỗi cây.

### Điều kiện quản trị

- **B:** Kiểm một tệp như dòng 42 chưa chứng minh mọi đầu vào nghiệm thu giữ nguyên. Khi cấp lease cần đo lại workflow, chế độ, WP1460 và các bộ liên quan. `origin/master` cục bộ đang ở `5fd2701a19aa134b11f5b60f22bce6251d84d320`, cũ hơn mốc soạn. Không xác minh master trực tuyến.
- **E5:** Phân loại thận trọng phù hợp ADR-0067. Giữ yêu cầu chủ kho duyệt băm, cấp lease, audit và duyệt merge đúng SHA.
- **Windows:** `required` theo M3 bước 2. `doc_so_worker(..., 'nt')` trả 1. Phải có bằng chứng B/T và kết quả theo ID thật, ngoài Windows CI.
- **`full_mutant_audit`:** `required` theo M9 vì chạm `.claude/dev/**`. Cần đúng T và mọi job bắt buộc thành công, hoặc lời miễn hợp lệ của chủ kho. Miễn phải ghi riêng.
- **Ngân sách:** Cần bố trí A5 qua các run hợp lệ. Chỉ hai lượt có thời lượng như a2 đã cần 5526 giây, vượt profile 90 phút của một run. Không tự nâng trần.
- **Kích thước:** Bản thử nằm dưới cả trần sensitive cũ và mới. Các OID khai ADR-0053/0055 tồn tại đúng mốc thêm tệp và thuộc first-parent của ref cục bộ. Chưa xác minh lại bằng fetch mới.

## 5. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, script số đo, đối chiếu log gốc, 21 ca, nền và 13 đột biến, năm ca consumer, Ruff nhắm đích, ghim workflow |
| `failed` | Tương đương A1 theo phép đo WP1460, CLI kèm trợ giúp trên a3, đối chứng `kiem-verdict` thiếu tiền nhiệm rc 12 |
| `skipped` | Không ghi nhận ca bị bỏ trong các phép thử nhắm đích đã gọi |
| `not_run` | Trọn `phan_chung()`, trọn `--chay`, selftest, doctrine-scan, A5, Windows thật, CI, audit trọn |
| `not_measured` | Authority trực tuyến, lease, GitHub hiện hành, lịch sử receipt r1 đầy đủ, CPU toàn cây và độ ổn định dưới tải |

Không sửa tệp checkout, không commit, không gọi mạng. Snapshot đầu/cuối có cùng HEAD, tree, băm index và băm tổng nội dung checkout. `git diff` và `git diff --cached` đều rc 0, không có untracked hay ignored phát sinh. Phép đối chiếu này chứng minh không có delta quan sát được tại hai mốc.

**Chưa đủ điều kiện đóng băng r2.** Ưu tiên xử lý G01–G03 trước khi chi thêm thời gian chạy trọn.

KET_LUAN: changes_requested
