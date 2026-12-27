## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `a4587802d58a8c11ff8d195fe8213d0ef047cd3f`. Tôi đã đối chiếu lại cả sáu finding trên `ebc969dd3ddcd77167c7c1369387ceb835c12c81`.

| ID | `class_slug` | Kết quả | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `mien-tru-theo-duong-dan-che-loi-moi` | **ĐÃ VÁ THẬT** | `sha256sum` hai hồ sơ và đối chiếu bằng Python cho hai băm khớp đồng thời đặc tả, `kiem_b.py` và bản thử. Chạy riêng `ca_b2_mien_tru_hang`, `ca_wp1535_dot_bien` trên bản thử, rc 0. |
| F02 | `mien-tru-thua-lech-hai-duong-ci` | **ĐÃ VÁ THẬT** | `git -C <b35> diff 9446129 HEAD` xác nhận kiểm miễn trừ thừa nằm trong công cụ chung. Hai ca trên và `ca_wp1535_cay_that` đạt. A3 đã ghi rc 3 cho cả `DAT` và `BO_QUA`. |
| F03 | `base-hop-le-thieu-bat-bien-phu-thuoc` | **VÁ HỜ** | `kiem_b.py` nhận mốc, từ chối bản thử đúng dự kiến. Tuy nhiên phép kiểm workflow ở dòng 69 vẫn nhận ba đột biến có sẵn mà `y08` hoặc `y10` bác. Còn thiếu tiền đề trạng thái `pr672` của A3. |
| F04 | `loi-khai-trang-thai-pr672` | **ĐÃ VÁ THẬT** | CLI hiện hành trả `BO_QUA`; `_menh_de_truot` trả đúng hai khóa thiếu. `git log --oneline -- ops/land/pr672*` xác nhận `d42713c`. |
| F05 | `moc-thoi-gian-lich-su-ho-so` | **ĐÃ VÁ THẬT** | `git log --first-parent 6927936..9446129 -- 'ops/land/*-land-evidence.yaml'` rỗng, rc 0. Commit cuối thêm `pr1618` lúc 10:54:57 UTC+7 ngày 04-12. |
| F06 | `nghiem-thu-chua-chung-minh-dung-duong-chay` | **VÁ SINH LỖI MỚI** | A2 đã khóa `1 loi`, `t58` khóa ánh xạ, A3 khóa lý do đỏ và đăng ký `CA`. Nhưng DO7 mới phụ thuộc trạng thái hồ sơ sống trên mọi PR. Đối chiếu lịch sử `pr679` xác nhận có dạng đính chính hợp lệ làm mất tác dụng của phép dò này. |

**Kết quả lượt 2 có 3 finding P2 mở, gồm F03, F06 và F07 mới.** Chưa đủ điều kiện đóng băng đặc tả.

## Findings

### F03 · P2 · `base-hop-le-thieu-bat-bien-phu-thuoc`

**Vị trí** `ops/specs/wp1535-r1.md:36-41,97,114` và `ops/specs/wp1535/do/kiem_b.py:48-76`.

Phép kiểm B đã bổ sung nhiều tiền đề cần thiết, nhưng vẫn có thể cấp kết quả hợp lệ cho B không đáp ứng nghiệm thu.

- A3 yêu cầu thêm lại miễn trừ `pr672` phải báo nguyên nhân `BO_QUA`. Script không kiểm trạng thái riêng của hồ sơ này. Nếu hồ sơ được sửa đủ khóa và trở lại `DAT`, các điều kiện đếm hiện tại vẫn có thể đạt. A3 khi ấy đỏ vì lý do khác, trong khi Executor không được sửa hồ sơ.
- Hai biểu thức chính quy kiểm workflow chỉ xác nhận sự xuất hiện của dòng lệnh. Chúng không xác minh điều kiện chạy hay việc truyền lỗi lên job.
- Phép đếm chuỗi trong tệp test xác nhận tên định nghĩa, chưa xác nhận các ca còn được đăng ký chạy.

**Bằng chứng tự đo**

Chạy `python3 -B` với `runpy`, `ast` và các đột biến nguyên bản trong `DOT_BIEN`, đánh giá trực tiếp biểu thức tại `kiem_b.py:69` trong bộ nhớ. Lệnh đo rc 0.

| Đột biến có sẵn | Hai dòng lệnh vẫn khớp | Ca kiểm cấu trúc |
|---|---|---|
| `yml_kiem_re_nuot_loi` | Có | `y08` đỏ |
| `yml_nuot_loi_job_gate_registry` | Có | `y10` đỏ |
| `yml_buoc_kiem_re_luon_chay` | Có | `y08` đỏ |
| `yml_kiem_re_comment_kiem_re` | Không | `y08` đỏ |

Trên workflow nguyên bản, `y08` và `y10` đều đạt. Đây là phép đo riêng vị từ workflow của script, chưa chạy toàn bộ `kiem_b.py` trên commit đột biến.

**Đề nghị sửa** Kiểm `pr672` thực sự ở trạng thái `BO_QUA`. Tái sử dụng kiểm cấu trúc workflow hiện có và kiểm tập ca đăng ký thực tế trên B. Dùng các đột biến trên làm đối chứng. Tránh ghim nguyên blob workflow nếu thay đổi không liên quan vẫn thỏa hợp đồng.

### F06 · P2 · `nghiem-thu-chua-chung-minh-dung-duong-chay`

**Vị trí** `ops/specs/wp1535-r1.md:39,90,95`, `ops/ci_duong_nhanh_test.py:2534-2590` và `.github/workflows/ci.yml:776-780`.

DO7 mới yêu cầu cắt neo của chính `pr1618` trên cây đang kiểm. `t56` dựng worktree từ `HEAD` và chạy cả khi PR đi đường đầy đủ.

Vì vậy, một đính chính hợp lệ hạ `landed` của `pr1618` xuống `False` sẽ khiến DO7 không tạo được lỗi L-6 mong đợi. Đổi tên hồ sơ hoặc chuyển sang một loại neo khác mà L-6 cho phép cũng có thể làm ca đỏ. Điều kiện B chỉ bảo đảm mẫu còn dùng được lúc cấp lease WP1535.

**Bằng chứng tự đo**

- `git show d42713c^:ops/land/pr679-wp678-land-evidence.yaml` và cùng lệnh tại `d42713c` cho thấy hồ sơ chuyển `true` sang `false`, giữ nguyên SHA và URL có neo comment.
- `python3 -B` gọi `_xet_mot_tep` trên cây hiện hành cho `pr679` là `BO_QUA`, dù biểu thức nhận neo DO7 vẫn khớp đúng một lần. `pr1618` hiện là `DAT`, khớp một lần. Các phép đo rc 0.
- `git show --numstat d42713c` xác nhận tiền lệ đính chính 15 hồ sơ.
- Đọc `ops/kiem_ho_so_land.py:104-108` xác nhận hồ sơ không còn landed được loại khỏi kiểm URL.

Đây là nguy cơ đỏ giả do mẫu dò mới. Tôi chưa tạo dữ liệu phản chứng mới hoặc chạy DO7 trên hồ sơ đã sửa.

**Đề nghị sửa** Tách dữ liệu mẫu DO7 khỏi trạng thái sống của `pr1618`, giữ đối chứng NEN trên cây thật. Trong worktree tạm, dùng mẫu có nguồn và nội dung cố định, chứng minh mẫu nguyên vẹn đạt cả hai validator rồi mới đo DO7. Vẫn bắt buộc đỏ khi không dựng được mẫu hoặc không có đúng dấu lỗi. Kiểm thêm tình huống hồ sơ nguồn được đính chính hay đổi tên hợp lệ. Cần kiểm soát việc mẫu cố định bị lệch hợp đồng validator nguồn sau này.

### F07 · P2 · `kiem-b-nham-loi-moi-truong-voi-base-sai`

**Vị trí** `ops/specs/wp1535-r1.md:36,43` và `ops/specs/wp1535/do/kiem_b.py:19-20,40-66,77-80`.

Đặc tả quy định rc 1 buộc phát hành revision mới, rc 2 dành cho lỗi không đo được. Script hiện trả rc 1 khi máy đo thiếu PyYAML.

**Bằng chứng tự đo**

Đặt `M=9446129966eefc534a5d2bf8ffb9f84b328a0524`, `S=ops/specs/wp1535/do/kiem_b.py`.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 -B "$S" . "$M" "$M"` | 0 | `BASE: HOP LE` |
| `/opt/google-cloud-sdk/platform/bundledpythonunix/bin/python3 -B ops/kiem_ho_so_land.py --root . --json` | 3 | `loi: thiếu PyYAML` |
| `/opt/google-cloud-sdk/platform/bundledpythonunix/bin/python3 -B "$S" . "$M" "$M"` | 1 | `BASE: KHONG HOP LE`, kèm `ModuleNotFoundError: No module named 'yaml'` |

Cùng hai OID, cùng nội dung Git. Máy đo thứ hai thiếu dependency. Làm đúng hướng dẫn hiện tại sẽ tiêu tốn revision đặc tả vì lỗi môi trường.

Ngoài ra, `subprocess.TimeoutExpired` và lỗi đọc hoặc giải nén chưa có đường chuyển thành rc 2 rõ ràng.

**Đề nghị sửa** Phân loại riêng lỗi hạ tầng trước khi xét bất biến nội dung. Khóa bằng ba đối chứng gồm mốc hợp lệ, bản thử không hợp lệ và môi trường thiếu PyYAML. Giữ rc 1 cho sai khác nội dung đã đo được. Tránh chuyển mọi lỗi YAML của dữ liệu thành rc 2.

## Bảng lớp

L1 và L2 lần lượt là hai SHA đã ghi trong mục đối chiếu.

| `class_slug` | ID | Nguồn | Mức mở | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|---|
| `mien-tru-theo-duong-dan-che-loi-moi` | F01 | L1–L2 | Đóng | Ghim hai băm, kiểm A3b |
| `mien-tru-thua-lech-hai-duong-ci` | F02 | L1–L2 | Đóng | Kiểm trạng thái thừa ở CLI chung, A3 và A3b |
| `base-hop-le-thieu-bat-bien-phu-thuoc` | F03 | L1–L2 | P2 | Kiểm trạng thái `pr672`, đăng ký ca và hợp đồng workflow thực |
| `loi-khai-trang-thai-pr672` | F04 | L1–L2 | Đóng | CLI, YAML và lịch sử khớp nhau |
| `moc-thoi-gian-lich-su-ho-so` | F05 | L1–L2 | Đóng | Kiểm khoảng commit first-parent |
| `nghiem-thu-chua-chung-minh-dung-duong-chay` | F06 | L1–L2 | P2 | Cô lập mẫu DO7, kiểm cả lỗi thật và đính chính hợp lệ |
| `kiem-b-nham-loi-moi-truong-voi-base-sai` | F07 | L2 | P2 | Phân biệt rc 0/1/2 bằng đối chứng cùng OID |

Tổng 7 lớp trong bảng, 3 finding mở với 5 biểu hiện chính. Tỷ lệ đóng lớp kế thừa là **4/6 = 66,67%**. F07 là lớp mới. Không có lớp nào xuất hiện lần thứ ba.

## Các hướng kiểm còn lại

| Phạm vi | Kết quả |
|---|---|
| Số đo L-6 | `python3 -B ops/kiem_ho_so_land.py --root .` rc 1, 108 `DAT`, 76 `BO_QUA`, 2 `TRUOT`, 0 miễn trừ, 1,690 giây. Hai lỗi đều chỉ ở `authorization_url`. |
| Validator nguồn | `python3 -B ops/land_evidence_nguon.py --root .` rc 0, 186 hồ sơ, 0 vi phạm, 0 không đo được. Đây là luật khác L-6 của #752. |
| PR chỉ sửa hồ sơ | `phan_loai_tu_diff` trả `duong_nhanh`. `gate-ops` gọi `kiem-re`. |
| PR chạm mã và hồ sơ | Trả `day_du`. Registry có bộ L-6 trong `MOI`, ngoài `NHE`, `CACH_LY` và `MOI_WINDOWS`. Chưa thấy đường lọt hồ sơ đúng glob nếu giữ hợp đồng hai cổng như thiết kế. |
| Đổi tên và phạm vi glob | Tên mới còn khớp glob vẫn được quét. Đổi đuôi hoặc chuyển xuống thư mục con nằm ngoài luật có sẵn của #752. `ca_b2b_pham_vi` đạt trên bản thử. |
| Cây tạm thiếu hồ sơ | `git grep` không phát hiện nơi khác chạy trọn bộ L-6 trên cây tối thiểu. `dung_cay_tam` tạo tệp giữ chỗ cho registry. Đột biến wp981 gọi hàm riêng. |
| A1, A4 | Khả thi trong write set. Đối chiếu 422 neo chuỗi của nền và 428 neo tương ứng trên bản thử, từng neo xuất hiện đúng một lần. |
| A3, A3b, A5 | Bản thử chạy CLI rc 0, 108/110 và đúng hai miễn trừ. Ba ca liên quan đã chạy riêng đạt. Chưa xác minh trọn các phản chứng A3 trên T. |
| A6 | Đọc danh sách đăng ký trên nền và bản thử cho 143→144 ca, 627→633 đột biến đường nhanh, 11→13 ca L-6. Không mất ID cũ. Đây là kiểm danh sách đăng ký, chưa chứng minh toàn bộ ID đã chạy. |
| #752 và wp981 | Dòng 35 đã tuyên bố thay quyết định về hằng miễn trừ. Đọc wp981 r2 tại `cba4675`, SHA-256 `3d026415193d3f3b1ceef005cdc99fcc73871b0c7539697f82b4b0198f578079`, xác nhận M3 giữ hằng cũ. Cần quyết định E5 mới để thay thế. |
| Lý do miễn trừ | Readback trong kho khớp dữ kiện được giao. Ba comment chủ kho của #1510 đều sau merge. #1614 chỉ có comment connector. Comment `7396359983` nhận `d4dca55`, chưa duyệt merge head `47929a7`. `merged_by` chỉ chứng minh tài khoản thực hiện. |
| E5 | Khai E5 đúng. Hai job có trong `CHECK_BAT_BUOC` tại `.claude/dev/packet_loop.py:2591`. Cần chủ kho duyệt băm, cấp lease, audit và duyệt merge neo SHA. |
| Windows | **`required`** theo ADR-0060 M3. Bước 1 không khớp làn lưu trữ, bước 2 khớp khai báo đặc tả. |
| `full_mutant_audit` | **`required`** theo M9 vì thay đổi mã Python trong `ops/`. |
| Kích thước | `git -C <b35> diff --numstat 9446129 HEAD` khớp cả bốn tệp, tổng +136/-25. Nằm dưới trần ADR-0053 nếu OID được xác minh lại trên ref mới. |

### Cảnh báo riêng về bản thử

`python3 -B <b35>/ops/ci_duong_nhanh_test.py --mot-ca t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo` trả **rc 3**, trong khi cùng ca trên nền trả rc 0.

Docstring mới tại `ops/ci_duong_nhanh_test.py:2277` của bản thử chứa số đo `rc 1/2/3`, `rc 0` thiếu neo theo quy tắc của `t98b`. Executor cần tránh mang nguyên docstring này sang T. A6 hiện đã đủ để bắt lỗi ấy, nên tôi không tính thêm finding đặc tả.

## Neo review và giới hạn đo

| Thuộc tính | Giá trị |
|---|---|
| `reviewed_sha` | `ebc969dd3ddcd77167c7c1369387ceb835c12c81` |
| Tree | `029d61942e322bc0a731e393be88aebc7997e701` |
| SHA-256 đặc tả | `3c29bdc2695b9c650255544848ebc1016ea57eb2698a72eac5358b4fc0175b54` |
| SHA-256 `kiem_b.py` | `af3c12a9b6fe1bb69ed19c6e4240716402de1fb7f82a3d1ba26cdbd41ad4551c` |
| Revision / generation | 1 / 1, chưa cấp lease |
| Review Class | `sensitive`, khớp classifier |
| Bản thử tham khảo | `8a50fa694ba9a1db88f8ab3a2a7c84f1fddde45f` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `e22990f179224dc98c9d0be214a18d04` |
| Môi trường | Linux x86_64, Python 3.13.18, PyYAML 6.0.3, Git 2.43.0, Ruff 0.17.8, Codex CLI 0.180.0 |
| Model phục vụ / effort | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, reviewer áp dụng chỉ đọc checkout |

| Trạng thái | Bằng chứng |
|---|---|
| `passed` | `git diff --check HEAD^ HEAD` rc 0. `loi_ruff_ci()` trả 3 hợp đồng, 0 lỗi. Ruff `--no-cache --select F` trên bốn tệp nền và bản thử đều rc 0. |
| `passed` | Các ca nhắm đích `t01`, `t02`, `y03`, `y04`, `y08`, `y09`, `y10`, `y12`, `k01`, `t58` trên nền đều rc 0. |
| `failed` | L-6 nền rc 1 với đúng hai lỗi đã biết. `t98b` bản thử rc 3. Phân loại lỗi môi trường của `kiem_b.py` sai như F07. |
| `skipped` | Không có ca nhắm đích đã gọi nào báo bỏ qua. |
| `not_run` | Hai suite đầy đủ, selftest, toàn bộ đột biến, CI, Windows, connector và nghiệm thu trên T. |
| `not_run` | Fetch, `ls-remote`, `ai-dang-giu` và kiểm GitHub trực tiếp theo giới hạn offline. |

Hai OID ADR-0053/0055 đều qua kiểm tra lịch sử cục bộ. `origin/master` được cấp chậm hơn mốc soạn 71 commit, nên chưa xác nhận điều kiện ref vừa fetch.

HEAD, tree, diff và index đầu/cuối phiên khớp nhau. Không phát hiện delta tracked, untracked hoặc ignored tại hai mốc quan sát. Không sửa checkout, không commit, không gọi mạng.

**Đây là lượt 2/2 của revision 1.** Dừng review r1 theo ADR-0069 Q2–Q4. Giữ lịch sử lớp khi xử lý bước kế tiếp, không tự cấp thêm lượt.

KET_LUAN: changes_requested
