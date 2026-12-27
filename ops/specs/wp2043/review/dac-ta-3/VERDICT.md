## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `ops/specs/wp2043/review/dac-ta-2/VERDICT.md`, SHA `cbe78603463c86b258c619f43f3ec7b0f7df6981`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | `git diff HEAD^ HEAD` xác nhận đã bỏ bộ phân loại nguồn CI. Tuy nhiên, chạy lại phản chứng có sẵn `HONG[0]` của wp1963 trên cặp thử cho thấy cả hai log cùng giảm từ 344 xuống 2 đột biến vẫn đạt 7/7 dòng và 18/18 tự kiểm của r2. |
| F04 | **VÁ HỜ** | `ghim()` đọc đúng PyYAML 6.0.3 trên nền thử và 6.0.5 trên mốc soạn. Tự kiểm sai bản Ruff đạt đúng đích. Đối chiếu toàn bộ nghĩa vụ r3 vẫn thấy thiếu khai báo về các điều kiện và phản chứng bị bỏ. |
| F06 | **ĐÃ VÁ THẬT** | Gọi `bo_qua_dot_bien_1460()` trên hai cây thử cho `(5, B)` và `None`, không ngoại lệ. `dung_ca()` nhận B1/T1, từ chối phần phản chứng của log CI có GỐC `783301a` khi yêu cầu GỐC `9446129`. Hai tự kiểm WP1460 đều đánh trượt đúng `phan_chung`. |
| F07 | **ĐÃ VÁ THẬT** | `git diff HEAD^ HEAD` và tìm toàn bộ `chạy lại` trong r2 xác nhận đã bỏ chỉ dẫn chạy lại job CI xanh. Dòng 176 chỉ cho chạy lại cặp tại máy khi nguyên nhân thuộc máy đo. |
| F08 | **ĐÃ VÁ THẬT** | Đọc lại A5, mục `chua_do_duoc` và bảy kết quả của `cham()`. Chỉ còn kết luận tốc độ tại máy. `2371,062 / 3055,602 = 0,775972`. Không còn tuyên bố đo được tốc độ trên runner GitHub. |

**Đề nghị sửa. Còn 2 finding P2 thuộc 2 lớp.** Lớp `sample-group-classification` đã chạm điều kiện dừng cứng của ADR-0069 Q4.

## 1. Định danh và phạm vi

| Trường | Kết quả |
|---|---|
| `reviewed_sha` | `6e6a7246b10cc8c335d60e8f79cb5d0bf72739c9` |
| Tree | `e85e1382570cc3ab4ce2b53ae895a70eadd12c26` |
| Spec blob | `18f0bdbf0d797d8293002b301d76def0f9157e8e` |
| Spec SHA-256 | `2ae45e196d9c766c99e8e7aa1253ae43539c2f2196e61993d78144497d8e7843` |
| Packet | wp2043, revision 2, generation dự kiến 1, `dac_ta` 3 |
| Mốc soạn | `00e522e5defaf43051eb945a68da48f20251bb0f` |
| Review Class | `sensitive`, đã đo bằng `_tinh_lop_tu_write_set()` |
| Write set thi công | `.claude/dev/ci_dang_ky_test.py` |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` |
| Run | `5ab5556884db4471b3d8821792180a70` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, sandbox `workspace-write`, review chỉ đọc |

`git show HEAD:ops/specs/wp2043-r2.md | sha256sum` và băm tệp checkout khớp nhau. Bốn tệp công cụ và dữ liệu đều khớp băm công bố. Diff bốn tệp bảo vệ từ mốc soạn tới SHA review rỗng.

## 2. Findings

### F01 · P2 · `sample-group-classification`

**Phép đo lịch sử chưa đóng được trường hợp hai lượt nghiệm thu cùng chạy thiếu như dòng 89 khẳng định.**

Vị trí `ops/specs/wp2043-r2.md:85–98,141,175,197,214`, `ops/specs/wp2043/do/so_nguyen_van.py:74–89,108–126`.

Việc bỏ tiêu chí so log CI đã được khai rõ. Tôi không yêu cầu khôi phục tiêu chí ấy. Vấn đề còn lại là lời khẳng định về độ phủ của phép đo thay thế.

#### Phản chứng có sẵn

Tôi dùng `python3 -B`, `runpy.run_path()` để gọi nguyên các phép làm hỏng trong `ops/specs/wp1963/do/so_log.py:65–81`, rồi gọi `cham()` và kiểm các mục `HONG` của r2 trên cặp thử được giao. Không tự soạn dữ liệu phá. Lệnh đo rc 0.

| Đối chứng | Bộ chấm r3 | Bộ chấm r2 |
|---|---|---|
| Cặp nguyên vẹn | Có đối chiếu CI của B | 7/7 `DAT` |
| Chế độ con nhẹ chỉ ở T | Trượt `khoi_luong` | Trượt `bo` |
| Chế độ con nhẹ ở cả B và T | Trượt `khoi_luong_ci` | **7/7 `DAT`** |
| T mất một ca cũ | Trượt điều kiện giữ ca | Trượt `phan_chung` |
| Một bộ nhẹ thành đủ ở cả hai | Trượt `che_do` | Trượt `ke_hoach` |

Trong phản chứng thứ ba, cả hai dòng của `doc_receipt_thu_hoi_test.py` đều còn `296/296 ca QUA`, nhưng số đột biến trở thành `2/2` thay cho `344/344`. Tôi kiểm riêng cả 18 phép tự kiểm r2 trên cặp ấy, kết quả vẫn **18/18 đúng tập đích**.

Đây là phản chứng đã có trong kho. Trạng thái chạy nhẹ thật cũng có tiền lệ ở `ops/specs/wp1963/review/dac-ta-3/VERDICT.md:72–94`, với 295 ca và 2 đột biến. Mã hiện tại vẫn chứa chế độ đó tại `.claude/dev/doc_receipt_thu_hoi_test.py:584,1640–1655,1877,1896`.

**Giới hạn của phản chứng:** `env -i` tại `do.sh:12–13,27` loại được hai biến DRTH kế thừa. Tôi không xác nhận hai lượt thực tế đã chạy nhẹ, cũng chưa chứng minh hai biến ấy lọt qua bản `do.sh` hiện hành. Phép đo chứng minh bộ chấm chấp nhận sai khối lượng chung và tự kiểm không phát hiện được trường hợp có tiền lệ này.

#### Phép đo làm sẵn không chuyển được nguyên vẹn sang B lúc cấp lease

Tôi chạy `git diff --stat 9446129 00e522e` giới hạn trên danh sách 29 bộ lấy từ `doc()`, rc 0.

Có **6/29 tệp test đã đổi**, tổng cộng +646/-40 dòng.

| Tệp | Số dòng thay đổi |
|---|---:|
| `.claude/dev/agy_route_test.py` | 53 |
| `ops/canh_tuoi_audit_test.py` | 4 |
| `ops/ci_provenance_test.py` | 4 |
| `ops/don_rac_test.py` | 519 |
| `ops/kiem_dong_wp_mo_lai_test.py` | 6 |
| `ops/kiem_ho_so_land_test.py` | 100 |

Điều kiện B tại dòng 49 không khóa sáu tệp này. Ngay mốc soạn đã có khối lượng cần đo lại. Dòng 98 giới hạn đúng phạm vi của phép đo lịch sử, nhưng dòng 89 lại tuyên bố đã đóng chỗ hở của cặp nghiệm thu.

#### Quét cùng lớp về nguồn và môi trường

- `do.sh:6–18` nhận riêng SHA checkout, B và T. Hai `dau.txt` đều không lưu giá trị sáu biến `CI_DANG_KY_*`.
- Tôi gọi `doc_diff()` và `ke_hoach()` trên ba commit thật `eac4ee7`, `c5560ac`, `5d0ddb6`, với nền tương ứng. Cả ba cho cùng bốn dòng kế hoạch và cùng vector `nhe, nhe, nhe, day_du`. Kế hoạch không xác nhận độc lập được SHA của biến `CI_DANG_KY_DAU`.
- `doc_dau()` so phần mô tả máy và công cụ, nhưng không kiểm điều kiện đúng bốn nhân, thứ tự thời gian hay việc khác chạy đồng thời. Chính cặp thử đạt bảy dòng dù dòng 110 đã khai có khoảng bảy phút chạy chung việc khác. Cặp thử đã được loại khỏi nghiệm thu nên không tính riêng biểu hiện này là P2.
- Trên dữ liệu được giao, cả hai checkout, tree, 29 bộ, bốn dòng kế hoạch và 46 tên mới đều đúng. Không phát hiện sai nguồn thực tế ở B1/T1.

**Đề nghị sửa chung:** Trong đặc tả kế nhiệm, xác định rõ bằng chứng độc lập về khối lượng bắt buộc của B tại thời điểm đo. Có thể dùng danh sách và các marker nghiệp vụ có nguồn trên B, cùng biên nhận ghi đủ đầu vào của `do.sh`. Nếu chủ kho chọn chỉ đo sự đồng nhất B/T, cần ghi rõ giới hạn đó và bỏ khẳng định đã đóng trường hợp cùng chạy thiếu. Giữ hai phản chứng DRTH có sẵn làm đối chứng riêng. Tránh ghim cứng số đếm của `9446129` vì có thể gây đỏ giả khi các bộ thay đổi hợp lệ.

### F04 · P2 · `scope-delta-incomplete`

**Bảng thay đổi chưa phản ánh đầy đủ những nghĩa vụ nghiệm thu r3 đã bị gỡ.**

Vị trí `ops/specs/wp2043-r2.md:33–48,141,172–177,206`, `ops/specs/wp1963-r3.md:93–99,143–151,180–183`, `ops/specs/wp1963/do/so_log.py:41–81`.

Tôi đối chiếu bằng `nl -ba`, `git diff HEAD^ HEAD` và `python3 -B` đọc hai bảng `HONG`, rc 0.

| Nghĩa vụ wp1963 r3 | Kết quả ở r2 |
|---|---|
| Công cụ đo khóa băm, ngoài write set | Giữ |
| Clone mới, SHA, tree, tệp lạ | Giữ và tăng kiểm tra tree |
| Môi trường theo danh sách cho phép | Giữ |
| Bỏ qua WP1460 ở B, chạy ở T | Giữ và thêm kiểm GỐC |
| Cùng công cụ, đúng bản ghim | Đã khôi phục và khai rõ |
| Đối chiếu chế độ, thứ tự, kết luận và số đếm | Đổi sang so từng dòng, đã khai |
| Đối chiếu CI của B, CI PR của T | Bỏ, đã khai |
| Bốn dòng kế hoạch bắt buộc | **Bỏ kiểm số lượng bốn dòng, chưa khai** |
| Không ca `LỌT` trên cả hai log | **Bỏ kiểm trực tiếp của bộ chấm, chưa khai** |
| Tự kiểm chế độ con nhẹ ở cả hai cây và chỉ ở T | **Bỏ hai đối chứng cụ thể, chưa khai** |
| Lấy độc lập tập tên ca mới | Giữ, đổi tiền tố |
| Hai cặp đảo chiều, cùng máy bốn nhân | Đổi số cặp và thứ tự, đã khai |
| Ngưỡng thời gian, CPU, RAM, swap | Giữ thời gian, bỏ các nghĩa vụ còn lại, đã khai |
| Loại mẫu lỗi, lưu lý do, giới hạn chạy lại | Giữ |
| Hai lượt cùng chạy thiếu không chứng minh gì | Bỏ khỏi A5, chuyển sang lập luận tại dòng 89 |

Hai điều kiện đầu bị gỡ có thể kiểm ngay từ mã.

- `so_log.py:53` có `len(B["kh"]) == 4`. `so_nguyen_van.py:86` chỉ kiểm `B["kh"] == T["kh"]`.
- `so_log.py:51` có kiểm trực tiếp `not x["lot"]`. `so_nguyen_van.py:84` kiểm dòng tổng và mã bộ. `dung_ca()` chỉ đếm dòng `ĐỎ đúng` và so phần còn lại giữa hai phía.

Trên nền hiện tại, `main` và `phan_chung()` còn bảo vệ các tính chất này. Tôi không khẳng định một lượt B hợp lệ hiện đã có `LỌT` mà vẫn xanh. Tuy nhiên, nghĩa vụ kiểm độc lập của bộ chấm đã thay đổi.

Riêng đối chứng chạy nhẹ ở cả hai cây có kết quả khác thật giữa hai đời bộ chấm, như F01. Việc tăng từ 10 lên 18 cách làm hỏng không bảo toàn toàn bộ nghĩa vụ cũ.

**Đề nghị sửa:** Lập bảng nối từng điều kiện của r3 với điều kiện r2, gồm cả tự kiểm, ghi rõ giữ, thay thế hoặc bỏ. Khôi phục các điều kiện còn muốn bảo toàn, hoặc nêu rõ phần chuyển sang tin vào producer. Kiểm lại bằng toàn bộ 10 đối chứng cũ và 18 đối chứng mới. Khi làm vậy cần phân biệt điều kiện đã chủ động loại khỏi phạm vi với điều kiện vô tình mất trong lúc đổi bộ chấm.

## 3. Đo độc lập cặp thử và bảng CI

### Cặp thử

Đã chạy hai lệnh trong assignment với đầy đủ đường dẫn và SHA.

```bash
python3 -B ops/specs/wp2043/do/so_nguyen_van.py "$K" "$M/B1" "$M/T1" "$B" "$T"
python3 -B ops/specs/wp2043/do/so_nguyen_van.py --tu-kiem "$K" "$M/B1" "$M/T1" "$B" "$T"
```

| Phép đo | rc | Kết quả |
|---|---:|---|
| Chấm cặp | 0 | 7/7 `DAT` |
| Tự kiểm | 0 | Nền và 18/18 `DAT` |
| Khối lượng bộ | 0 | 29 bộ, 340 dòng mỗi phía |
| Phản chứng | 0 | B 2276, T 2323, thêm WP1460 và 46 tên mới |
| Thời gian | 0 | B 3055,602 giây, T 2371,062 giây |
| CPU Bash | 0 | B 6293,575 giây, T 6845,445 giây, chỉ tham khảo |

### Bốn dòng tại mục *Vì sao không so với log CI*

Dùng `python3 -B`, đọc `doc()` bằng `runpy.run_path()`, bỏ đúng 29 ký tự đầu từng dòng log CI. Lệnh đo rc 0.

| Mục | Kết quả tự đo |
|---|---|
| 27/29 bộ | Đúng 282 dòng trùng nhau sau `CHE` |
| `mcp_gh_test.py` | 49 dòng mỗi bên, lệch đúng một dòng ở `b7_bo_cam_ghi`. B1 có thêm `B7-xoa`. Cả hai 42/42 ca và 65/65 tập giết |
| `ci_provenance_test.py` | B1 `day_du`, 644/644 đột biến. CI `nhe`. Đọc lại diff push và gọi `ke_hoach()` cho đúng kế hoạch trong log |
| Tiền kiểm và phản chứng | 2342 dòng mỗi bên, 2303 dòng trùng, 38 dòng khác phiên bản Python, một dòng khác GỐC. Cùng 2276 ca |

Tôi chạy thêm đúng mutant `b7_bo_cam_ghi` có sẵn trên bản sao tạm ngoài checkout, rc 0. `B7-xoa` đạt khi `dont_write_bytecode=True`, đỏ dòng 319 khi `False`. Nền không đột biến đạt ở cả hai trạng thái. Nguyên nhân được khai tại dòng 94 là đúng.

**Bốn dòng số liệu đều tái lập được.** Phép đo chứng minh sự tương ứng trên commit `9446129` với các khác biệt đã liệt kê. Giới hạn khi dùng phép đo đó để kết luận cho B mới nằm ở F01.

### Công cụ, WP1460 và khả năng đỏ giả

`ghim()` đọc đúng các phiên bản sau.

| Công cụ | Nền thử `9446129` | Mốc `00e522e` |
|---|---|---|
| PyYAML | 6.0.3 | 6.0.5 |
| jsonschema | 4.26.0 | 4.26.0 |
| Ruff | 0.17.8 | 0.17.8 |
| actionlint | 1.7.7 | 1.7.7 |

Venv cặp thử không phù hợp với mốc mới. Đặc tả đã khai đúng điều này.

`bo_qua_dot_bien_1460()` trên cây review và a5 đã dời lên mốc cho kết quả tương ứng `(5, 00e522e…)` và `None`, không ngoại lệ. `loi_json_thoi_gian()` trên cả ba log trả danh sách rỗng.

Có hai giới hạn cần lưu ý khi triển khai.

- Tự kiểm mang tên `B cũng chạy ca WP1460` tại dòng 118 thực tế chỉ bỏ dòng khai `BỎ QUA`. Tôi đo lại kết quả vẫn còn 2276 ca và dòng tổng phụ `bỏ qua 1`. Điều kiện nhận mẫu thật tại dòng 63 đã loại B chạy ca ấy. Phản chứng hiện có chưa tái hiện đầy đủ trạng thái đó.
- `CHE` chỉ che đường dẫn dưới `/tmp/` và `/home/runner/` theo mẫu hiện có. B1 dòng 2630 và T1 dòng 292 đều thực sự in đường dẫn checkout trong cảnh báo `extractall`. `ops/don_rac_test.py:1388` vẫn gọi phép này trên mốc mới. Thư mục đo khác vùng được che có nguy cơ gây đỏ giả. Nên quy định đường dẫn đầu ra tương thích với `CHE` khi giao phép đo.

Chưa có cặp nghiệm thu thật trên B lúc cấp lease để xác nhận đỏ giả thực tế ở các trường hợp trên.

## 4. Bảng lớp

L1 là `2cae841f23041fec7fd3294449150100f4d526b3`, L2 là `cbe78603463c86b258c619f43f3ec7b0f7df6981`, L3 là `6e6a7246b10cc8c335d60e8f79cb5d0bf72739c9`.

| `class_slug` | Finding mở | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng |
|---|---|---|---|---|
| `sample-group-classification` | F01 | P2 | wp1963 r1, L1–L4 và wp2043 L1–L3 | Xác định nguồn và giới hạn bằng chứng khối lượng chung. Kiểm hai phản chứng DRTH, định danh đầu vào, WP1460 và điều kiện máy. F06 đóng riêng |
| `scope-delta-incomplete` | F04 | P2 | wp1963 L1 và wp2043 L1–L3 | Nối đủ nghĩa vụ r3 với r2, kiểm từng điều kiện và đối chứng cũ |
| `ci-rerun-authority` | — | Đóng | wp2043 L2–L3 | Đã loại chỉ dẫn tự chạy lại CI xanh, không còn đường tương đương |
| `performance-evidence-scope` | — | Đóng | wp2043 L2–L3 | Chỉ kết luận tốc độ tại máy, đã kiểm lại phạm vi thời gian |

**2 lớp mở, 2 finding mở.** Không có lớp mới. Tỷ lệ đóng lớp cũ là **2/4 = 50%**. Chuyển tiếp này không thấp hơn 50%.

### Điều kiện dừng

`sample-group-classification` có hai lần kế thừa và ba lần xuất hiện tại wp2043. Tổng bằng năm theo ADR-0069 Q3–Q4.

**Dừng cứng wp2043.** Theo Q3 mục 2 và Q4 mục 3, không tiếp tục review hoặc merge packet này. Phần còn lại chuyển sang packet kế nhiệm với ID mới. Không dùng mục sổ xét lại cách làm để kéo dài packet hiện tại.

`scope-delta-incomplete` cũng đã xuất hiện ba lần tại wp2043. Phải bảo toàn lịch sử lớp khi tách.

## 5. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | SHA/tree, băm đặc tả và công cụ, cặp thử nguyên vẹn, 18 tự kiểm, bốn dòng bảng CI, phép đo B7, WP1460, bản ghim, JSON thời gian, `git diff --check` |
| `failed` | Khẳng định đóng trường hợp cùng chạy thiếu và tính đầy đủ của bảng nghĩa vụ theo F01, F04 |
| `skipped` | Không ghi nhận trong các phép nhắm đích đã gọi |
| `not_run` | Trọn `phan_chung()`, `--chay`, selftest đầy đủ, Windows, CI mới, `full_mutant_audit`, connector |
| `not_measured` | B lúc cấp lease, cặp nghiệm thu thật, authority và sổ trực tuyến, hiệu năng runner thật, CPU toàn cây, RAM đỉnh |

Windows `required` theo ADR-0060 M3 bước 2. `full_mutant_audit` `required` theo M9. Bản thử dời lên mốc có diff một tệp +189/-9, `git diff --check` rc 0.

Snapshot cuối giữ nguyên HEAD, tree, diff, index và danh sách tệp ngoài Git. `.codex/` là thư mục ignored rỗng có từ đầu. Băm nội dung ignored của a5 và năm tệp dữ liệu đo không đổi. Đây là quan sát ở hai thời điểm, không chứng minh toàn bộ lịch sử ghi.

Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
