## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đối chiếu hai verdict của revision 1 với đặc tả revision 2 trên đúng SHA được giao.

| ID | `class_slug` | Kết quả | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `mien-tru-theo-duong-dan-che-loi-moi` | **ĐÃ VÁ THẬT** | `sha256sum` và đối chiếu bằng Python xác nhận cả hai băm khớp đặc tả, script và bản thử. `ca_b2_mien_tru_hang`, `ca_wp1535_dot_bien` đạt. |
| F02 | `mien-tru-thua-lech-hai-duong-ci` | **ĐÃ VÁ THẬT** | `_b2_lo()` trên bản thử trả rc 3 với cả bốn trường hợp thay đổi. Kiểm tra nằm trong CLI chung. |
| F03 | `base-hop-le-thieu-bat-bien-phu-thuoc` | **VÁ HỜ** | Chín đối chứng `kb_dot.py` đạt kỳ vọng mặc định. Khi biến môi trường chỉ cây đo khác tồn tại, cả bốn đột biến workflow có sẵn lại được `kiem_b.py` nhận hợp lệ. |
| F04 | `loi-khai-trang-thai-pr672` | **ĐÃ VÁ THẬT** | `_xet_mot_tep` trả `BO_QUA`, `_menh_de_truot` xác nhận thiếu hai khóa. `git show d42713c` xác nhận thay đổi `landed`. |
| F05 | `moc-thoi-gian-lich-su-ho-so` | **ĐÃ VÁ THẬT** | `git log --first-parent 6927936..9446129 -- 'ops/land/*-land-evidence.yaml'` rỗng, rc 0. |
| F06 | `nghiem-thu-chua-chung-minh-dung-duong-chay` | **VÁ SINH LỖI MỚI** | `t56` bản thử đạt, đột biến bỏ L-6 bị giết. Tuy nhiên phép chọn mẫu mới chưa bảo đảm cắt URL gốc làm L-6 đỏ. Sáu hồ sơ kiểu b thực tế vẫn `DAT` sau phép cắt của bản thử. |
| F07 | `kiem-b-nham-loi-moi-truong-voi-base-sai` | **VÁ HỜ** | Thiếu PyYAML đã trả rc 2. Cùng OID hợp lệ, môi trường đầu ra ASCII gây `UnicodeEncodeError` và rc 1. |

**Còn ba finding P2 mở. Chưa đủ điều kiện đóng băng đặc tả.**

## Findings

### F03 · P2 · `base-hop-le-thieu-bat-bien-phu-thuoc`

**Vị trí** `ops/specs/wp1535-r2.md:36-43`, `ops/specs/wp1535/do/kiem_b.py:29-31,79-87`, `ops/ci_duong_nhanh_test.py:67,2121-2122,6023-6063`.

`kiem_b.py` clone B vào thư mục tạm nhưng truyền nguyên môi trường cho năm ca con. Bộ test đọc `CI_DUONG_NHANH_CAY` để xác định cây dưới đo. Nhánh `--mot-ca` trả về trước khi thực hiện kiểm tra cây trùng với kho chứa test.

Vì vậy, có thể chạy đúng tệp test của B nhưng đo workflow và mã của cây khác, dẫn tới kết luận B hợp lệ sai.

**Bằng chứng tự đo**

Dùng chính `kb_dot.py` được giao trong clone tạm riêng. Đặt `M=9446129966eefc534a5d2bf8ffb9f84b328a0524`, `S=ops/specs/wp1535/do/kiem_b.py`. Chạy `python3 -B "$S" <clone> "$M" <OID-đối-chứng>` với môi trường mặc định, rồi với biến cây đo trỏ về cây nguyên bản tại M.

| Đối chứng có sẵn | rc mặc định | rc khi cây đo khác B |
|---|---:|---:|
| `yml_kiem_re_nuot_loi` | 1 | **0** |
| `yml_nuot_loi_job_gate_registry` | 1 | **0** |
| `yml_buoc_kiem_re_luon_chay` | 1 | **0** |
| `yml_kiem_re_comment_kiem_re` | 1 | **0** |
| `bo_dang_ky_y08` | 1 | 1 |
| `reg_nuot_ma` | 1 | 1 |

Hai đối chứng cuối cho thấy sai lệch tập trung ở phần kiểm tra dùng cây từ môi trường. Ca `t95` bảo vệ đường chạy đầy đủ vẫn đạt trên bản thử.

Ngoài ra, danh sách `CA` tại `kiem_b.py:18-19` không còn kiểm tra sự tồn tại và đăng ký của `t56`, trong khi A2, A4 và A6 đều phụ thuộc ca này.

**Đề nghị sửa** Cô lập môi trường của tiến trình đo, xác định tường minh cây dưới đo là clone B và kiểm sự hiện diện của `t56` trong danh sách đăng ký thực. Chạy lại cùng các đối chứng trên với cả hai môi trường. Sửa script ở giai đoạn đặc tả và cập nhật băm trước khi đóng băng.

### F06 · P2 · `nghiem-thu-chua-chung-minh-dung-duong-chay`

**Vị trí** `ops/specs/wp1535-r2.md:90-95`, `ops/kiem_ho_so_land.py:104-116`, `ops/kiem_ho_so_land_test.py:267-301`.

A2 yêu cầu chọn hồ sơ `DAT` mà sau khi cắt neo URL gốc vẫn đạt validator nguồn. Hai điều kiện này chưa bảo đảm hồ sơ sẽ trượt L-6.

Theo wp981 M2, hồ sơ chỉ landed theo kiểu b được phép có URL gốc bất kỳ. Quyền duyệt được đọc từ `quyet_dinh_chu_kho.comment` trong khối landed. Cắt neo URL gốc của hồ sơ ấy không thay đổi kết quả L-6.

A3 cũng dùng cụm “cắt neo của một hồ sơ đang đạt” mà chưa giới hạn loại hồ sơ.

**Bằng chứng tự đo**

Quét bằng `python3 -B`, `yaml.safe_load` và `_xet_mot_tep`, rc 0.

| Nhóm trong 108 hồ sơ `DAT` | Số lượng |
|---|---:|
| Kiểu a, có neo phù hợp phép cắt của bản thử | 90 |
| Thuần kiểu b, có neo phù hợp | 6 |
| Thuần kiểu b, không có neo phù hợp | 12 |

Dùng nguyên helper `_cat_neo_uy_quyen` của bản thử trên bản sao tạm, quan sát L-6 tại thời điểm validator nguồn được gọi.

| Hồ sơ | L-6 sau khi cắt | Validator nguồn |
|---|---|---|
| `pr1042`, `pr1073`, `pr1100`, `pr1115`, `pr1137`, `pr1142` | `DAT`, rc 0 | rc 1 do L8 hoặc L8v4 |
| `pr1618`, `pr1605` | `TRUOT authorization_url`, rc 1 | rc 0 |

Sáu hồ sơ kiểu b hiện bị loại nhờ các lỗi độc lập của validator nguồn. Chưa đo được một hồ sơ kiểu b hiện hành đồng thời qua validator nguồn sau khi cắt. Tuy nhiên wp981 cho phép loại hồ sơ đó, và A2 chưa loại trừ nó. A3 có thể đỏ giả ngay khi chọn một trong sáu hồ sơ trên.

**Đề nghị sửa** Dùng chung điều kiện chọn mẫu cho A2 và A3. Mẫu phải thuộc kiểu a, có neo thực sự được L-6 kiểm tra. Sau khi cắt, xác nhận trực tiếp đúng hồ sơ chuyển từ `DAT` sang `TRUOT` chỉ ở `authorization_url`, đồng thời validator nguồn đạt. Khôi phục nguyên byte nếu mẫu không thỏa điều kiện. Giữ đối chứng `NEN` và yêu cầu `1 loi`.

### F07 · P2 · `kiem-b-nham-loi-moi-truong-voi-base-sai`

**Vị trí** `ops/specs/wp1535-r2.md:36,43`, `ops/specs/wp1535/do/kiem_b.py:92-107`.

Script đã xử lý thiếu PyYAML, lỗi Git và timeout. Tuy nhiên các lệnh in kết quả tiếng Việt vẫn phụ thuộc encoding đầu ra. Lỗi in có thể biến cả kết quả hợp lệ lẫn kết quả không đo được thành rc 1, dẫn đến phát hành revision sai lý do.

**Bằng chứng tự đo**

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 -B "$S" . "$M" "$M"` | 0 | `BASE: HỢP LỆ` |
| `python3 -SB "$S" . "$M" "$M"` | 2 | Thiếu PyYAML |
| `LC_ALL=C PYTHONUTF8=0 python3 -B "$S" . "$M" "$M"` | **1** | `UnicodeEncodeError` tại dòng 106 |
| `LC_ALL=C PYTHONUTF8=0 python3 -SB "$S" . "$M" "$M"` | **1** | `UnicodeEncodeError` tại dòng 102 |

Hai phép đo sau không thay đổi nội dung Git.

**Đề nghị sửa** Chuẩn hóa encoding đầu ra ngay khi khởi động, theo cách CLI L-6 hiện hành đã làm. Bổ sung đối chứng môi trường ASCII cho cả nhánh hợp lệ và nhánh thiếu dependency. Chỉ coi rc 1 có kết quả đo nội dung hoàn chỉnh là căn cứ phát hành revision.

## Bảng lớp

Nguồn lịch sử gồm ba lượt sau.

- L1 — `a4587802d58a8c11ff8d195fe8213d0ef047cd3f`
- L2 — `ebc969dd3ddcd77167c7c1369387ceb835c12c81`
- L3 — `4dada7b268a3249be2091e6c46fbeb759370b84f`

| `class_slug` | ID | Lượt có finding | Mức mở | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `mien-tru-theo-duong-dan-che-loi-moi` | F01 | L1 | Đóng | Ghim băm và kiểm A3b |
| `mien-tru-thua-lech-hai-duong-ci` | F02 | L1 | Đóng | CLI chung trả rc 3 cho miễn trừ thừa |
| `base-hop-le-thieu-bat-bien-phu-thuoc` | F03 | L1–L3 | P2 | Cô lập cây đo, kiểm đăng ký và chạy lại đối chứng workflow |
| `loi-khai-trang-thai-pr672` | F04 | L1 | Đóng | Đối chiếu CLI, YAML và lịch sử |
| `moc-thoi-gian-lich-su-ho-so` | F05 | L1 | Đóng | Đo khoảng commit first-parent |
| `nghiem-thu-chua-chung-minh-dung-duong-chay` | F06 | L1–L3 | P2 | Chọn mẫu theo điều kiện của cả hai validator, thử kiểu a và b |
| `kiem-b-nham-loi-moi-truong-voi-base-sai` | F07 | L2–L3 | P2 | Kiểm rc 0/1/2 qua các môi trường đầu ra và dependency |

Tổng cộng 7 lớp lịch sử, 3 lớp mở với 5 biểu hiện chính. Không có lớp mới hoặc lớp tái mở.

**Hội tụ L2 → L3 là 0/3 = 0%.** Chuyển tiếp trước đạt 4/6, nên chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.

F03 và F06 cùng xuất hiện lần thứ ba. Theo ADR-0068 Q1, ADR-0069 Q4 và PROTOCOL §12, phiên điều phối phải dừng vá, xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` mới neo lượt `dac_ta` số 3 trước khi tiếp tục. Chưa chạm điều kiện bắt buộc tách vì lớp xuất hiện lần thứ năm.

## Các hướng kiểm còn lại

| Phạm vi | Kết quả |
|---|---|
| Số đo L-6 | `python3 -B ops/kiem_ho_so_land.py --root .` rc 1, 108 `DAT`, 76 `BO_QUA`, 2 `TRUOT`, 0 miễn trừ. Cả hai lỗi chỉ ở `authorization_url`. |
| Validator nguồn | `python3 -B ops/land_evidence_nguon.py --root .` rc 0, 186 hồ sơ, 0 vi phạm, 0 không đo được. |
| Lịch sử | `6927936` thêm `pr1618` lúc 10:54:57 UTC+7 ngày 04-12. Sau đó có 8 commit first-parent chạm `ops/land/`, nhưng không commit nào chạm mẫu hồ sơ đang xét. |
| Đường nhanh | `phan_loai_tu_diff` trả `duong_nhanh` cho thay đổi chỉ gồm hồ sơ. `gate-ops` gọi `kiem-re` tại `.github/workflows/ci.yml:760-773`. |
| Đường đầy đủ | PR chạm mã và hồ sơ trả `day_du`. `gate-registry` chạy registry tại dòng 1132–1141. Bộ L-6 thuộc `MOI`, ngoài `NHE`, `CACH_LY`, `MOI_WINDOWS`. |
| Đổi tên, thư mục con, đuôi khác | Đổi sang tên vẫn khớp glob tiếp tục được quét. Thư mục con, đuôi khác và tên ngoài glob thuộc giới hạn có sẵn của #752. `ca_b2b_pham_vi` đạt. |
| Cây thiếu tệp | `git grep` không phát hiện nơi khác chạy trọn bộ L-6 trên cây tối thiểu. `dung_cay_tam` tạo tệp giữ chỗ. Ca đối chiếu của `gate_output_doi_chieu_test.py:684` gọi riêng `_xet_mot_tep`. |
| A1, A4 | `t1535`, `t142` đạt. Sáu đột biến mới đều bị giết đúng ca trên bản thử. Riêng đột biến qua `t56` có đối chứng rc 0, bản đột biến rc 3 và đúng dấu DO7. |
| A3, A3b, A5 | Bản thử trả 108/110, đúng hai miễn trừ, rc 0. `ca_wp1535_cay_that` đạt trên cây nguyên bản và đỏ đúng `pr1618` sau phép cắt có sẵn. Hai đột biến A3b đạt kỳ vọng. |
| A6 | Danh sách đăng ký đường nhanh 143→144 ca, 627→633 đột biến, L-6 11→13 ca. Không mất ID cũ. Chưa xác nhận toàn bộ ID thực chạy. |
| Kích thước | `git diff --numstat 9446129 HEAD` trên bản thử khớp cả bốn tệp, tổng +148/-25. |
| Write set | Bốn tệp dự kiến đủ để triển khai cơ chế tại mốc soạn. `_tinh_lop_tu_write_set` trả `sensitive`. Việc điều chỉnh `kiem_b.py` thuộc giai đoạn sửa đặc tả. |

Chưa phát hiện đường lọt hồ sơ đúng glob khiến cả hai cổng cùng im với workflow và cơ chế đề xuất hiện tại. L-6 vẫn chỉ kiểm hình thức SHA, URL và điều kiện landed theo #752/wp981. Nó không xác thực nội dung comment trên GitHub.

### Miễn trừ và thẩm quyền

- Hai băm hồ sơ đều khớp. `pr672` đang `BO_QUA`, nên gỡ miễn trừ là phù hợp.
- Dòng 35 đã tuyên bố thay quyết định về `MIEN_TRU` của #752 và wp981. Đã kiểm wp981 r2 tại `cba4675`, SHA-256 `3d026415193d3f3b1ceef005cdc99fcc73871b0c7539697f82b4b0198f578079`.
- Readback trong kho khớp dữ kiện được giao. Ba comment chủ kho của #1510 đều sau merge. #1614 chỉ có comment connector. Comment `7396359983` nhận `d4dca55`, không duyệt merge head `47929a7`. `merged_by` chứng minh tài khoản thực hiện merge.
- Riêng `pr1510` còn được miễn L8v4 theo băm tại `ops/land_evidence_nguon.py:457`. Gọi trực tiếp `kiem_v4` cho lỗi `bo_sinh_cu_sau_cutover`. Nếu sau này sửa hồ sơ này, cần xử lý cả điều kiện L8v4.
- Khai **E5** đúng. Hai job thuộc `CHECK_BAT_BUOC` tại `.claude/dev/packet_loop.py:2591`. Vẫn cần chủ kho duyệt băm, cấp lease, audit và duyệt merge neo SHA.
- **Windows `required`** theo M3. Bước 1 không khớp làn lưu trữ, bước 2 khớp khai báo đặc tả.
- **`full_mutant_audit` `required`** theo M9 vì sửa mã Python trong `ops/`.

## Neo review và giới hạn đo

| Thuộc tính | Giá trị |
|---|---|
| `reviewed_sha` | `4dada7b268a3249be2091e6c46fbeb759370b84f` |
| Tree | `df984e7b68bbb793df10e64c1506f70e645bf21c` |
| SHA-256 đặc tả | `65b0fd798313c395194ce71803d8a2df94febb7e812f350ad338470ee8389abb` |
| SHA-256 `kiem_b.py` | `ba96f0249415bf1eac342e0c8fd670ab913c15ffb6da3303dc5bb3b49cbf7dcc` |
| Revision / generation | 2 / 1, chưa cấp lease |
| Bản thử tham khảo | `7a4ad3b34fd13b6e859c88206651eb4868401364` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `1a48528f67c049c9b2cf8d74b2f46b9c` |
| Môi trường | Ubuntu 24.04, Python 3.13.18, PyYAML 6.0.3, Git 2.43.0, Ruff 0.17.8 |
| Model phục vụ / effort | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, áp dụng chỉ đọc checkout |

| Trạng thái | Bằng chứng |
|---|---|
| `passed` | `git diff --check HEAD^ HEAD` rc 0. `loi_ruff_ci()` trả 3 hợp đồng, 0 lỗi. Ruff `--no-cache --select F` trên bốn tệp nền và bản thử đều rc 0. |
| `passed` | Các ca nhắm đích về phân loại, đổi tên, workflow, registry, miễn trừ và tám đột biến mới trên bản thử. |
| `failed` | L-6 nền rc 1 với hai lỗi đã biết. Các phản chứng F03, F06, F07 nêu trên. |
| `skipped` | Không có ca nhắm đích đã gọi nào báo bỏ qua. |
| `not_run` | Hai suite đầy đủ, selftest, CI, Windows, kiểm toán đột biến đầy đủ, connector và nghiệm thu trên T. |

**Sai lệch thực thi cần công khai.** Tôi đã gọi `ai-dang-giu` cho bốn đường dẫn. Lệnh này gọi ngầm `git ls-remote --heads origin`, trái yêu cầu không gọi mạng. Cả bốn lần bị chặn tại proxy cục bộ, trả rc 12. Không xác nhận được trạng thái người giữ tệp. Không ghi GitHub.

Hai OID ADR-0053/0055 đạt các phép kiểm lịch sử cục bộ. `origin/master` được cấp chậm hơn mốc soạn 71 commit, nên chưa xác nhận điều kiện ref vừa fetch.

HEAD, tree, diff, index và trạng thái ignored đầu/cuối khớp nhau. Không phát hiện thay đổi checkout được giao. Các commit phục vụ phản chứng do script có sẵn tạo nằm trong clone tạm riêng.

Đây là lượt review đặc tả 1 của revision 2, lượt `dac_ta` thứ 3 của packet. Chưa cấp quyền thi công.

KET_LUAN: changes_requested
