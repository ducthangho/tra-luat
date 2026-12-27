## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt trước là `ops/specs/wp1963/review/dac-ta-1/VERDICT.md`, SHA `21261f41fd0bdba42c2f30c78d9b36ba97239be2`.

| ID | Nhãn | Bằng chứng tự đo |
|---|---|---|
| G01 | **VÁ SINH LỖI MỚI** | G làm hai cây cùng chạy WP1460 khi đọc được object. Tuy nhiên, bản sao Git chỉ nhận lịch sử ứng viên thiếu G khiến cả hai cùng trả `None` và cùng chuyển sang chế độ đầy đủ. A1 chưa loại trường hợp này. |
| G02 | **ĐÃ VÁ THẬT** | Đọc lại `a2_chay.txt` và `a2_rc.txt` thấy rc 1, hai bộ đỏ, thiếu 36 dòng ca. Điều kiện nhận mẫu mới tại dòng 157–160 loại đúng lượt này. |
| G03 | **ĐÃ VÁ THẬT** | `git show ad05d3c:ops/specs/wp1963-p3-r1.md` có 0 dòng khai ADR-0069. R2 có một dòng. `kiem-verdict` trên `dac_ta-1.json` trả rc 0, đúng Q1 và điều khoản không hồi tố. |
| G04 | **ĐÃ VÁ THẬT** | Đối chiếu toàn bộ 68 dòng r1 với bảng dòng 34–48 và định nghĩa B/T dòng 50. Các thay đổi chính về phạm vi, cô lập, xử lý lỗi, số mẫu và môi trường đã được khai. Đã bỏ lời khẳng định r1 bắt buộc ba packet. |
| G05 | **ĐÃ VÁ THẬT** | Chạy 10 tổ hợp CLI trên a4, gồm cả hai thứ tự với `--help`, `-h`, `--chay`, cờ lặp, `--mutant`, viết tắt và gán giá trị. Cả 10 trả rc 2, không in tổng hay phản chứng. |
| G06 | **ĐÃ VÁ THẬT** | Tự dựng tập kỳ vọng từ `ca_wp1963`, `dot_bien_wp1963` và bốn tên CLI. Đủ 44 tên, khớp chính xác phần bổ sung của log a4. Giới hạn bộ nhận đã được khai tại dòng 198. |
| G07 | **CHƯA VÁ** | `_chay_co_lap` vẫn tạo nhóm và dấu `BIEN_MOC` mới ở mỗi tầng. Dòng 197 đã khai giới hạn chính xác. Chưa có bằng chứng thu hồi đầy đủ khi tầng ngoài bị dừng. Giữ P3. |

**Kết quả lượt này có 2 P2 và 1 P3 còn mở.** Tỷ lệ đóng lớp cũ là 5/7, tương đương 71,4%.

## 1. Định danh

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `b166ef4497b2f43acaa7404729b58b3b62983035` |
| Tree | `3d0f138793024ed80c515a9ac37dbbc7eabbf7c4` |
| Spec SHA-256 | `ac13884f29e2a3e6186a788a671b00c85c8050079cb9de0becf7dfa7c3124648` |
| Mốc soạn | `9446129966eefc534a5d2bf8ffb9f84b328a0524` |
| Revision / generation dự kiến | 2 / 1, chưa cấp lease |
| Review Class | `sensitive`, classifier xác nhận |
| Lượt | `dac_ta-2` theo ADR-0069 |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` |
| Run | `b91f1beffebc455eaa7f75668484e15f` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux x86_64, Python 3.13.18, Ruff 0.17.8, sandbox `workspace-write`, thao tác review chỉ đọc |

Băm blob Git và tệp checkout khớp nhau. Write set thi công gồm đúng `.claude/dev/ci_dang_ky_test.py`.

## 2. Findings

### G01 · P2 · `sample-group-classification`

**Vị trí:** `ops/specs/wp1963-r2.md:47,94,122–127,156–160,184`

A1 có thể nhận một cặp chạy sai nhóm khi hai cây cùng thiếu object G. Đây là trường hợp đặc biệt đáng lưu ý vì G được tạo cục bộ bằng `commit-tree`, không đẩy lên remote và không có ref giữ nó trong kho a4 được giao.

Tôi tính lại OID theo `mkg.sh` mà không tạo commit, rồi kiểm object đã có sẵn trong a4.

| Đối tượng | OID |
|---|---|
| B | `9446129966eefc534a5d2bf8ffb9f84b328a0524` |
| G | `7b4479fd43d235614f28aa6a3c14d1b2d49c0701` |
| T thử | `eac4ee7046d8ed08f01de9402dd54383fcf2b8c3` |

`git merge-base G T` trả B. `git diff --numstat B G` trả đúng một dòng thêm trong tệp registry. `git for-each-ref --contains G` trả 0 ref.

Tự đo bằng `python3 -B`, gọi `bo_qua_dot_bien_1460(..., loi=...)`, `doc_diff` và `ke_hoach` trên hai cây. Sau đó dùng bản sao scratch tạo bằng `git clone --bare --single-branch --no-local` từ đường dẫn a4 cục bộ, chỉ cho phép transport file. Lệnh đo tổng rc 0.

| Phép đo | B và T đọc được G | B và T dùng bản sao chỉ có lịch sử T |
|---|---|---|
| `git cat-file -e B^{commit}` | 0 | 0 |
| `git cat-file -e T^{commit}` | 0 | 0 |
| `git cat-file -e G^{commit}` | 0 | 128 |
| `bo_qua_dot_bien_1460` | `None` | `None` |
| Danh sách ngoại lệ | Rỗng | `OSError: git cat-file: mã thoát 128` |
| `doc_diff` | Đúng một tệp registry | `None` |
| Vector khi có mảnh | nhẹ, nhẹ, nhẹ, đủ | nhẹ, đủ, đủ, đủ |
| Vector khi không có mảnh | nhẹ, nhẹ, nhẹ, đủ | đủ, đủ, đủ, đủ |

Đã kiểm năm đầu vào WP1460 trên mỗi cây khớp byte của chính B và T thử.

Nguyên nhân nằm tại `.claude/dev/ci_dang_ky_test.py:900–918,929–941,1963–1999`. Lỗi đọc Git và khác byte đều có thể dẫn đến kết quả `None` của WP1460. Khi `doc_diff` thất bại, bộ chọn chuyển sang chạy đủ.

A1 chỉ so chế độ giữa hai bên và kiểm `None`. Cả hai cùng rơi vào fallback vẫn có thể thỏa các phép so đó. Dòng 127 chỉ so tập tên phản chứng với CI thật, cũng không phát hiện sai vector.

Đối chứng bổ sung từ log thật cho thấy lượt `52035540931` có cùng 2277 tên phản chứng cũ và cùng 29 dòng kết quả bộ với a4, dù vector chế độ khác nhau. Vì thế hai loại marker này không chứng minh nhóm thực thi.

**Đề nghị sửa**

- Yêu cầu mỗi lượt chứng minh B, G, T đều đọc được trong chính object store dùng để đo.
- Kiểm `merge-base(G,T) == B`, `doc_diff() == {".claude/dev/ci_dang_ky_test.py"}` và danh sách lỗi WP1460 rỗng.
- Khóa vector kỳ vọng theo từng đường dẫn và đối chiếu với JSON thực tế ở cả bốn lượt. Ghi rõ biến mảnh và kết quả gom.
- Loại mọi lượt fallback khỏi A5, kể cả khi hai bên cùng fallback và cùng xanh.

Các phép kiểm này thực hiện được ngoài checkout bằng lệnh nghiệm thu, không cần mở rộng write set.

### G07 · P3 · `nested-process-cleanup`

**Vị trí:** `ops/specs/wp1963-r2.md:43,104,197`

Tự đo bằng `rg -n 'BIEN_MOC|start_new_session|_pid_song|_chay_co_lap' .claude/dev/ci_dang_ky_test.py`, rc 0.

- Dòng 1323–1335 tìm tiến trình theo nhóm hoặc dấu môi trường.
- Dòng 1343–1352 tạo dấu ngẫu nhiên và session mới.
- Dòng 4466–4490 và 4689 có lời gọi cách ly lồng trong phản chứng.

Khi tầng trong đổi cả hai dấu nhận dạng, tầng ngoài không bảo đảm tìm hết hậu duệ sau sự cố. Dòng 197 đã mô tả đúng giới hạn. Không có bằng chứng cho thấy sự cố xảy ra trong lượt a4.

Theo §8.3, khai phần chưa đo được chưa đủ để đóng lớp kỹ thuật. Giữ P3 theo phạm vi đã công bố.

**Đề nghị sửa:** Bổ sung phép kiểm nhắm đích về thu hồi qua hai tầng, kiểm cả tiến trình bên cạnh. Nếu giữ giới hạn này, ghi disposition P3 theo ADR-0060 và ADR-0067 trước merge.

### G08 · P2 · `packet-mission-issue-type`

**Vị trí:** `ops/specs/wp1963-r2.md:8–14`

`docs/PROTOCOL_DA_PHIEN.md:222–237` quy định schema tối thiểu của Work Packet có `mission_issue: <number>`. R2 khai `mission_issue: khong_co`.

Tự đo bằng `python3 -B` với `yaml.safe_load` trên khối YAML của đặc tả, rc 0.

| Trường | Giá trị | Kiểu |
|---|---|---|
| `packet_issue` | 1963 | `int` |
| `mission_issue` | `khong_co` | `str` |
| `revision` | 2 | `int` |
| `generation` | 1 | `int` |

Quét `mission_issue` trong protocol, ADR và đặc tả hiện có cho thấy wp1888 và wp1891 cũng dùng `khong_co`. Tôi không tìm thấy điều khoản protocol cho phép kiểu chuỗi này. Hai tiền lệ packet đứng riêng tại `ops/specs/wp766.md:13` và `ops/specs/wp802.md:14` dùng chính số Issue packet.

Đây là sai khác schema cần giải quyết trước khi đóng băng. Chưa có bằng chứng rằng validator hiện hành tự động từ chối trường này.

**Đề nghị sửa:** Xác định số Mission Issue có thẩm quyền cho #1963. Nếu là packet đứng riêng và áp dụng quy ước như wp766/wp802, khai số nguyên `1963` và ghi rõ căn cứ. Nếu có ngoại lệ được duyệt, dẫn nguồn ngoại lệ ngay tại trường này.

## 3. Bảng lớp

Nguồn L1 là `21261f41fd0bdba42c2f30c78d9b36ba97239be2`. Nguồn L2 là `b166ef4497b2f43acaa7404729b58b3b62983035`.

| `class_slug` | ID lượt này | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `sample-group-classification` | G01 | P2 | r1, L1, L2 | Khóa object, diff và vector kỳ vọng. Đo lại cả trường hợp bản sao thiếu G. |
| `result-collection-on-failure` | — | Đóng | r1, L1 | Điều kiện nhận mẫu áp từng lượt. Log a2 bị loại đúng. |
| `verdict-predecessor-gap` | — | Đóng | L1 | Áp Q1 không hồi tố. `kiem-verdict` nhận bản ghi đầu r2. |
| `scope-delta-incomplete` | — | Đóng | L1 | Đối chiếu nghĩa vụ r1 với bảng và mốc B/T mới. |
| `cli-exclusive-flag` | — | Đóng | L1 | Xét cờ trước argparse. Mười phép thử CLI đều đúng. |
| `child-case-inventory` | — | Đóng | L1 | Đối chiếu tập tên độc lập. Đủ 44 tên bổ sung. |
| `nested-process-cleanup` | G07 | P3 | L1, L2 | Kiểm thu hồi hai tầng. Hiện mới xác nhận giới hạn. |
| `packet-mission-issue-type` | G08 | P2 | L2 | Đối chiếu kiểu YAML với §3.2 và nguồn authority của Mission. |

Tổng cộng **8 lớp được đối chiếu, 3 lớp mở, 3 finding mở**. Một lớp mới là G08. Không gộp hay đổi slug cũ.

Theo cách đếm kế thừa đã khai tại dòng 180, G01 đã xuất hiện lần thứ ba. Cần checkpoint `xet_lai_cach_lam` theo §12 và ADR-0068, bảo toàn lịch sử khi quyết định hướng tiếp theo.

Đây cũng là lượt Codex review đặc tả thứ hai của revision 2. Không tự cấp lượt thứ ba cho cùng revision.

## 4. Kết quả đo độc lập

### Số đo

`python3 -B ops/specs/wp1963/do/uoc_luong.py` trả rc 0. Băm script và JSON đều khớp dòng 61. Đọc lại bảy log gốc, đối chiếu toàn bộ trường trích xuất, không có sai khác.

| Run | Trước bộ đầu | Chuỗi bộ | Cộng | Cận trên | Chiếm suất |
|---|---:|---:|---:|---:|---:|
| 51927446990 | 18,6 | 21,2 | 39,8 | 18,6 | 9,3 |
| 51931139992 | 19,8 | 22,9 | 42,7 | 19,8 | 10,0 |
| 51935722430 | 22,1 | 34,7 | 56,8 | 22,1 | 10,6 |
| 52013394838 | 30,3 | 40,8 | 71,1 | 30,3 | 14,9 |
| 52035467304 | 18,4 | 27,2 | 45,6 | 18,4 | 9,5 |
| 52035540931 | 37,0 | 73,9 | 110,8 | 37,0 | 18,6 |
| 52046080900 | 21,8 | 32,4 | 54,2 | 21,8 | 10,9 |

Đơn vị phút. Trung vị 21,8. Hai khoảng làm tròn 9–19 và 18–37 đúng theo mô phỏng. Năm PR, hai push, N=2 và bốn CPU logic đều khớp.

Năm lượt có 2276 ca, hai lượt có 2277 ca. Chênh lệch chính xác là `wp1460-hop-dong-lenh-kiem-dot-bien`.

### Bản thử a4 và A2–A4

Bản thử có tree `afb71aeaa09401873faabaeb57a83d110c178459`. Chỉ dùng làm bằng chứng tham khảo.

| Phép đo | Kết quả |
|---|---|
| `git -C tac/a4 diff --numstat 9446129 HEAD` | 1 tệp, +167/-9 |
| `git diff --check 9446129 HEAD` trên a4 | rc 0 |
| `ca_wp1963` | 24/24 |
| `dot_bien_wp1963` | Nền xanh, 15/15 đúng tập ca đỏ |
| Đối chiếu tập đích từng dòng A3 | Khớp 15/15 |
| Thời gian hai hàm | 6,013 giây |
| Ruff `--no-cache --select F` trên tệp a4 | rc 0, không cảnh báo |
| `loi_ruff_ci()` | 3 chốt, 0 lỗi trên cả hai cây |
| `loi_workflow_dot_bien_du()` | `[]` trên cả hai cây |
| `bam_gate_registry()` | Khớp ghim trên cả hai cây |
| `c80`, `a130`, `k01`, `k02`, `k03` | 5/5 trên mỗi cây, rc 0 |

Đọc log a4 có sẵn xác nhận rc 0, tổng 2265 giây, phản chứng 1256,048 giây, chuỗi bộ 2264,696 giây. Hai phía bắt đầu cách nhau 4 mili giây. Đủ 29 bộ rc 0 và 2321 tên ca duy nhất, gồm 2277 tên cũ và 44 tên mới.

RAM cao nhất trong 453 mẫu là 4768 MiB, khoảng 4,7 GiB. Không mẫu nào ghi nhận swap.

### Cơ chế, log và audit

- **Trạng thái ghi:** Quét registry và 29 bộ không phát hiện đường ghi chung trực tiếp giữa hai phía vào checkout, Git index, HOME hoặc cổng cố định. Hai HTTP server tìm thấy dùng cổng 0. Các fixture Git của phản chứng nằm trong thư mục tạm. `os.environ`, `DA_NOI`, `stdout` và `_NHO_1460` được tách theo tiến trình.
- **Thời gian:** Các ca tại `ci_dang_ky_test.py:4455–4490`, `doc_receipt_thu_hoi_test.py:1210–1230` và `launcher_agy_api_test.py:187–197` có ngưỡng phụ thuộc tải. Chưa quan sát lỗi do chạy chồng từ log được giao. Một lượt xanh chưa chứng minh độ ổn định.
- **Bộ nhận:** Phát lại bảy log cũ qua `nhan_phan_chung` đều được nhận. Log a2 bị từ chối vì thiếu dòng. Log a4 được nhận. Kết quả phù hợp giới hạn tự nhất quán tại dòng 198.
- **Consumer:** `ops/danh_gia_gate.py:41,94–100` nhận đúng log a4 và bác log a2. `ops/ci_provenance.py:185–190,363–384` dùng `MOI` và `bang_chung_xanh`. `ops/specs/wp1434-r3/do/thu_thap.py:234–258` đọc bản ghi thời gian cuối. Không phát hiện consumer đang hoạt động buộc thứ tự phản chứng cũ.
- **Băm:** Registry có ghi băm chính tệp vào biên nhận audit tại dòng 1846 và tính lại tại dòng 2780. Đây là băm động. Không phát hiện chốt ghim toàn tệp cần sửa ngoài write set.
- **Audit:** Job `dot-bien-du` có hạn 150 phút. Tiến trình phản chứng dự kiến có hạn 5400 giây. `ke_hoach(None, manh=BO_MANH)` cho nhẹ, đủ, đủ, đủ. Không thấy thay đổi hợp đồng tám mảnh, gom hoặc thu biên nhận. Chưa chạy audit trọn để xác nhận thời gian thực.

### Quản trị và tính khả thi

- **B:** Bốn đường dẫn bảo vệ không đổi giữa mốc soạn và SHA review. `origin/master` cục bộ ở `5fd2701a19aa134b11f5b60f22bce6251d84d320`, cũ hơn mốc soạn. Chưa xác minh được B tương lai, lượt CI gần nhất hoặc tình trạng lease trực tuyến.
- **E5:** Phân loại thận trọng phù hợp ADR-0067. Cần chủ kho duyệt băm, cấp lease, audit và duyệt merge theo authority áp dụng.
- **Windows:** `required` theo M3 bước 2 vì chạm `.claude/dev/**`. `doc_so_worker(..., 'nt')` trả 1. Cần đủ hai lượt B/T, danh sách ID và kết quả trên Windows thật theo M3, cùng Windows CI.
- **`full_mutant_audit`:** `required` theo M9. Phải có bằng chứng trên đúng T hoặc lời miễn hợp lệ, ghi riêng.
- **Kích thước:** Bản thử dưới cả trần sensitive cũ và mới. Hai OID ADR-0053/0055 đúng mốc thêm tệp và thuộc first-parent của ref cục bộ. Chưa kiểm điều kiện ref vừa fetch vì review ngoại tuyến.
- **Write set:** Cơ chế, 24 ca và 15 đột biến đã được chứng minh khả thi trong một tệp qua a4. G01 cần sửa hợp đồng nghiệm thu. G08 cần sửa metadata đặc tả.

## 5. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, bảy số đo, đối chiếu log gốc, kiểm bản ghi Q5, 24 ca, nền và 15 đột biến, 10 CLI, năm ca consumer, Ruff nhắm đích, ghim workflow |
| `failed` | Tính phân biệt nhóm của A1 khi thiếu G, kiểu `mission_issue` theo §3.2 |
| `skipped` | Không ghi nhận ca bị bỏ trong các phép thử nhắm đích đã gọi |
| `not_run` | Trọn `phan_chung()`, trọn `--chay`, selftest, doctrine-scan, A5, Windows thật, CI và audit trọn |
| `not_measured` | Authority trực tuyến, B lúc cấp lease, CPU toàn cây, độ ổn định dưới tải, thu hồi đầy đủ qua các tầng |

Không sửa checkout, không commit, không gọi mạng. Snapshot đầu và cuối giữ nguyên HEAD, tree, băm index và băm đặc tả. `git diff` và `git diff --cached` đều rc 0. Không có tệp untracked hoặc ignored mới quan sát được.

**Chưa đủ điều kiện đóng băng r2.** Hai điểm chặn là G01 và G08.

KET_LUAN: changes_requested
