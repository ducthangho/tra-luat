# Review mã lượt 1 · kiem-dong-wp-spec-ref-6 · r3 · #1985

## Đối tượng và nguồn đo

Review offline, lớp `sensitive`, theo ADR-0060 M1–M3, ADR-0068 Q1 và Q7 của đặc tả. Đã kiểm HEAD tách rời bằng `49300f36a886db1bcf9fb63d1fcc3dde2ca51c62` (H), tree `b0de9f2a758fd91d0e8df99dff2575221ae88e92`. Nền thực B là `origin/master` tại `00e522e5defaf43051eb945a68da48f20251bb0f`. B và `2278d5f22ea790f456366485956441d1ad76b5ce` có diff rỗng trên hai tệp được sửa và bộ thu. Linux, Python 3.13.18, Git 2.43.0, ruff 0.17.8. Tắt ghi bytecode.

- SHA-256 của `spec.md` khớp `ab4d50460633a1de93dfbc398672d642ff1315089d5c761f281622ca42e4b039`.
- SHA-256 của `luot3-cua-4/VERDICT.md` khớp `c23aeb203e72797666f3fb292bc0c31880f17dcd20bbabba37ec5304f1cf0a7a`. Đây là nguồn đối chiếu DB của packet -4. Lượt này là lượt mã đầu tiên của -6.
- Q6(a,b) · Trích bundle từ `39d2de0`, `git bundle verify` trả 0, tiền đề `5ffa0ac`, đích `1c43b0b`. Chuỗi nhập trên B là `3f5f8ecea62a8867d91294d7ee2266fdaac4daf4`, `12b07926a9ed32ea35854ea0520c8aaef49ca0fe`, `4a0d62847b816d87452dcb4633cf3a1d6e6ee208`. Cả hai diff `5ffa0ac..1c43b0b` và `B..H~1` dưới `.claude/dev` cho cùng patch-id ổn định `3932cd8b0fe79d22126d018e5418bfad6869eb4f`.
- Q3 và trần ADR-0053 · `git diff --numstat B..H` chỉ có `.claude/dev/packet_loop.py` +44/−2 và `.claude/dev/packet_loop_test.py` +374/−6. Tổng 2/6 tệp và 418/450 dòng thêm. Bộ thu giữ nguyên.

## N5 · Windows

M3 bước 1 không khớp vì diff chứa mã ngoài làn lưu trữ M8. Bước 2 khớp cả đường dẫn `.claude/dev/**` và khai báo `windows: required`. Dừng tại bước 2, **required**. Lượt Windows riêng sau review phải áp M4, M3(a)–(c), gồm mọi ca mới. Chưa đo Windows ở lượt này.
## Q1–Q6 · Đọc toàn diff

Dưới đây P là `packet_loop.py`, T là `packet_loop_test.py` và Gốc là `ops/kiem_dong_wp_gate.py`. Các dòng đều tính trên H. Đối chiếu Q1–Q4 theo phần dẫn lại ở mục 2, mục 5, bộ thu thật và nguồn -4 lượt 3. Clone không có commit `9d3414b` để đọc riêng tệp đặc tả -4 r2. Đã kiểm thêm bản ở `d3f97cc` có cùng SHA-256 với `spec.md`.

| Quyết định | Vị trí | Kết quả |
|---|---|---|
| Q1 vắng khóa | P 4362–4364 | Trả None trước mọi thao tác Git, kể cả khi có required khác. Không dò HEAD hay master. |
| Q1.1–2 | P 4365–4369, Gốc 68–73, 372–376 | Kiểm đúng str, hex thường ASCII dài 64, rồi đường dẫn sạch, strip, ký tự điều khiển và từng thành phần. Dừng với lý do tương ứng. |
| Q1.3–4 | P 4370–4377, Gốc 377–383 | Fullmatch trên ref kiểu str. Định dạng sai dừng trước Git. Khi khớp, kiểm tên nhánh bằng nhóm 1. Rc 1 báo sai ref, ngoài 0/1 báo không đo được. Required vắng mặc định bằng hash, có thì so giá trị. |
| Q1.5 | P 4378–4391, Gốc 338–347, 388–395 | Chỉ dùng OID nhóm 2. Kiểm commit, đúng một mục blob thường 100644 hoặc 100755, đọc blob thành công rồi mới băm byte. Kiểm rc ở từng lệnh. |
| Q2–4 | P 4411–4437 | D1 đạt mới vào `if not sai`. Hai `if` độc lập ở 4426 và 4429, ghi lỗi lease trước lỗi `D4 spec_ref:`. D2 hỏng vẫn kiểm. Không đổi quy tắc miễn, bộ thu, lease cũ hay điều kiện chuyển tiếp. |
| Q5 | P 3562, 3579, 3582, 4370 | Hai nhóm ref và OID. Trong `_spec_merge` chỉ đổi đối số regex và `blob(m[2])`. Phần tên nhánh vẫn kiểm như B. |
| Q6 | `H~1..H` | Patch-id từng cặp commit nhập cũng trùng, diff gộp áp thử bằng `git apply --check` trên B thành công. Các hunk sau nhập thuộc Q5, Q8, N1, N2, I, G hoặc HT, gồm tệp rỗng trong fixture. Script mục 5c trích từ `d3f97cc` có SHA-256 `9311636622b375f7704f29e59d2ed2fd3c9a3323f937f03d930d80cda08ff96d`, rc 0, khớp 155/155 dòng DB với nguồn. |

## N4 · Ruff

Chạy `RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json` trên hai tệp ở mỗi checkout. Chuẩn hóa tên theo đường dẫn tương đối. B và H cùng rc 1, cùng 3 F841 ở P và 8 F401, 2 F541, 3 F811 ở T. Hiệu đa tập `(code, filename, message)` rỗng cả hai chiều trên 16 thông báo. N4 đạt.

## N6 · Đối chiếu và chạy lại trên Linux

Dựng hai checkout tạm trong một lệnh, cùng máy, cùng lịch sử nông, cùng `refs/remotes/origin/master` trỏ B. Kiểm lại SHA từng checkout, dùng `chay_suite` với toàn bộ `r1187_*`, `sr1985_*` hiện có và hai ca mốc. Gọi thêm `ca_dang_ky` qua `main()` và `chia(...,16)` của `packet_loop_test_manh.py` để đếm riêng các tập.

| Vế | CASES | Áp dụng Linux | 16 mảnh | CA_DAI | Tự chạy lại | Đạt | Đỏ |
|---|---:|---:|---:|---:|---:|---:|---|
| B | 2050 | 2049 | 2047 | 2 | 224 | 223 | `r1187_actual_milestone` |
| H | 2079 | 2078 | 2076 | 2 | 253 | 252 | `r1187_actual_milestone` |

- Cả hai chỉ loại `wp1174_windows_claim_rejected`. Hai ID chạy riêng là `wp1303_target_human_chain` và `wp1303_target_supported_pairs`. Các số 2047/2076 của handoff khớp phần 16 mảnh, cộng hai ID dài mỗi vế mới là tổng theo N6. H giữ toàn bộ ID nền, thêm đúng 29 ID mới. Chạy riêng theo lệnh của prompt trên H cũng cho 29/29 `None`.
- `moc_dot_bien_phai_khop_DUNG_MOT_CHO`, `moc_kiem_TU_NO_co_rang` và 221/222 `r1187_*` đạt ở mỗi vế. Cả hai đều thiếu commit `1f0941e9bba1d1d517eda4174167b81963c06bd5` mà T 10851–10859 đọc, `git cat-file -e` trả 128 từng vế. Đủ bằng chứng coi ca này đỏ sẵn trong rig đang dùng. Không có ca cũ nào chuyển từ đạt sang đỏ trong nhóm tự chạy.
- Theo handoff, tập đỏ H gồm `wp1174_durability_legacy_tombstone` và `wp1342_additive_byte_preserved`. B có thêm `legacy_state_khong_co_lease_bi_chan` và `r1187_actual_milestone`. Hai ca dài được báo đạt cả hai vế. Clone không có `77b64b8`, nên chưa kiểm trực tiếp log và rc từng mảnh của lượt executor. Kết quả tự đo ở trên chỉ áp dụng cho nhóm review bắt buộc. Chênh lệch màu giữa hai rig tại milestone không được dùng để suy ra hồi quy.

## N7 và đối chứng Q5

`grep -cF` theo N7 cho 1 ở H, 2 ở H~1. AST chỉ ra đúng một gán cấp module ở P 3562, mẫu có hai nhóm. Mỗi hàm có một lần đọc hằng, không có literal `refs/heads/` trong lời gọi `re.*` bên trong hai hàm. Lời gọi trực tiếp duy nhất với literal đó trong tệp thuộc wp1174 tại P 4907. Ở H~1, ca mốc đỏ vì hai mốc abbreviated và uppercase khớp hai chỗ. Chép lại literal của H vào `_kiem_spec_ref` trên bản sao cho số đếm 2 và ca mốc đỏ ở cả abbreviated, uppercase, tags.

Lấy từng bộ từ `MUTANTS` của H, kiểm mốc khớp đúng một chỗ, rồi áp `replace(mốc, thay, 1)` trên bốn bản sao riêng. Danh sách đích giữ nguyên từ B.

| Mốc Q5 | Kết quả | Ca đích |
|---|---|---|
| `r1187_ref_abbreviated` | GIET | `r1187_ref_short` |
| `r1187_ref_uppercase` | GIET | `r1187_ref_upper` |
| `r1187_ref_tags` | GIET | `r1187_ref_tag` |
| `r1187_fallback_metadata` | GIET | `r1187_spec_missing_object` |

## N3 · Nghĩa vụ 1 · Bảng DB

Đã chạy đủ 150/150 biến thể, mỗi ID dùng tiến trình Python riêng với `-B` và `PYTHONDONTWRITEBYTECODE=1`. Trong từng thư mục tạm, các mục cấp đỉnh ngoài `.claude` liên kết tới clone. Chép riêng `.claude/dev`, thay vị trí cùng nghĩa trên H, nạp T từ chính bản sao và gọi `chay_suite(T.CANONICAL, ..., {ca_đích})`. Kiểm `T.ROOT` trước khi gọi. Các dòng H3 trong bảng DB ở vùng helper và D4 lệch 6 dòng so với H. Biến thể sửa mẫu ref đặt tại P 3562, biến thể sửa phép gọi hoặc điều kiện vẫn đặt ở helper. Ví dụ B09 đổi OID lệnh ls-tree ở P 4381, B32 đổi OID lệnh cat-file ở P 4378.

- 147/147 hàng hành vi `GIET`, gồm 101 N2, 19 I, 26 CLI và X08 ở G. Kiểm cả `_phan_loai_giet`, kiểu `str`, tên `ChotSr1985`, tên ca trong args và hàng lệch của N2/I trong chi tiết. Bộ ba N2 gồm lý do, danh sách argv, số lần băm. I kiểm thêm số lần tiêm.
- Y20 ném ở `b3_oid_ff10` trước khi tới `b3_null`. Đây là hàng N2 thực sự lệch hợp lệ theo N3. Y15–Y17 ra `_TinDungGia` qua `CliSapDo`, đúng yêu cầu. C01–C05 trung tính, không chấm. Không tính các phép tiêm riêng khi kiểm Q8 vào số giết DB.
- Các kết quả đo nhanh của executor khớp khi chạy lại. Nghĩa vụ 2 `full_mutant_audit` theo M9/K7 vẫn là bước riêng trước merge.

| ID | Kết quả | Ca đo | Hàng và dấu hiệu |
|---|---|---|---|
| A01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `vang_khoa` · ném KeyError |
| A02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_null` · lệch bộ ba |
| A03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_vang` · lệch bộ ba |
| A04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_vang` · lệch bộ ba |
| A05 | GIET | `sr1985_n1_khong_khoa` | `khong_khoa` · rc 0 → 12 |
| A06 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `vang_khoa_co_req` · ném KeyError |
| H01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_so` · ném TypeError |
| H02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_hoa` · lệch bộ ba |
| H03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_xuong_dong` · lệch bộ ba |
| H04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_hoa` · lệch bộ ba |
| H05 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_63` · lệch bộ ba |
| H06 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_g` · lệch bộ ba |
| H07 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_hoa` · lệch bộ ba |
| H08 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_so` · lệch bộ ba |
| P01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_so` · ném AttributeError |
| P02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_khoang` · lệch bộ ba |
| P03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_cheo` · lệch bộ ba |
| P04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_00` · lệch bộ ba |
| P05 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_00` · lệch bộ ba |
| P06 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_7f` · lệch bộ ba |
| P07 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_7f` · lệch bộ ba |
| P08 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_c1` · lệch bộ ba |
| P09 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_rong` · lệch bộ ba |
| P10 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_cham` · lệch bộ ba |
| P11 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_cham_cham` · lệch bộ ba |
| P12 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_cham_cham` · lệch bộ ba |
| P13 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_cham_cham` · lệch bộ ba |
| P14 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_so` · lệch bộ ba |
| R01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_null` · ném TypeError |
| R02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_1554` · lệch bộ ba |
| R03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_khong_heads` · lệch bộ ba |
| R04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_cach` · lệch bộ ba |
| R05 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_a_cong` · lệch bộ ba |
| R06 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_hai_cham` · lệch bộ ba |
| R07 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_cheo` · lệch bộ ba |
| R08 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_oid_ngan` · lệch bộ ba |
| R09 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_oid_hoa` · lệch bộ ba |
| R10 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_hau_to` · lệch bộ ba |
| R11 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| R12 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_lock` · lệch bộ ba |
| R13 | GIET | `sr1985_tiem_loi_git` | `ref_128` · lệch phép đo |
| R14 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_nul` · lệch bộ ba |
| R15 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_nul` · lệch bộ ba |
| R16 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_nul` · lệch bộ ba |
| R17 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_lock` · lệch bộ ba |
| R18 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_ref_dau` · lệch bộ ba |
| R19 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_oid_g` · lệch bộ ba |
| R20 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_hau_to` · lệch bộ ba |
| R21 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_lock` · lệch bộ ba |
| R22 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_null` · lệch bộ ba |
| Q01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| Q02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b4_null` · lệch bộ ba |
| Q03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b4_null` · lệch bộ ba |
| Q04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b4_null` · lệch bộ ba |
| Q05 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_req_bang` · lệch bộ ba |
| Q06 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b4_null` · lệch bộ ba |
| Q07 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_req_vang` · lệch bộ ba |
| B01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B02 | GIET | `sr1985_tiem_loi_git` | `loai_am` · lệch phép đo |
| B03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_tree` · lệch bộ ba |
| B04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_tag` · lệch bộ ba |
| B05 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_tree` · lệch bộ ba |
| B06 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_blob` · lệch bộ ba |
| B07 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B08 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B09 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B10 | GIET | `sr1985_tiem_loi_git` | `ls_am` · lệch phép đo |
| B11 | GIET | `sr1985_tiem_loi_git` | `ls_hai` · lệch phép đo |
| B12 | GIET | `sr1985_tiem_loi_git` | `ls_hai` · lệch phép đo |
| B13 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_100755` · lệch bộ ba |
| B14 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B15 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_symlink` · lệch bộ ba |
| B16 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_symlink` · lệch bộ ba |
| B17 | GIET | `sr1985_tiem_loi_git` | `ls_kieu` · lệch phép đo |
| B18 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_thu_muc` · lệch bộ ba |
| B19 | GIET | `sr1985_tiem_loi_git` | `blob_am_khop` · lệch phép đo |
| B20 | GIET | `sr1985_tiem_loi_git` | `blob_1_lech` · lệch phép đo |
| B21 | GIET | `sr1985_tiem_loi_git` | `blob_am_khop` · lệch phép đo |
| B22 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_bam_lech` · lệch bộ ba |
| B23 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_crlf_lf` · lệch bộ ba |
| B24 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_vang` · lệch bộ ba |
| B25 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_hoa_thuong` · lệch bộ ba |
| B26 | GIET | `sr1985_tiem_loi_git` | `blob_am_khop` · lệch phép đo |
| B27 | GIET | `sr1985_tiem_loi_git` | `loai_128` · lệch phép đo |
| B28 | GIET | `sr1985_tiem_loi_git` | `ls_am` · lệch phép đo |
| B29 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B30 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_tep_vang` · lệch bộ ba |
| B31 | GIET | `sr1985_tiem_loi_git` | `blob_1_lech` · lệch phép đo |
| B32 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B33 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B34 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| B35 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_thu_muc` · lệch bộ ba |
| B36 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b5_gitlink` · lệch bộ ba |
| O01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `o12` · lệch bộ ba |
| O02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `o23` · lệch bộ ba |
| O03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `o34` · lệch bộ ba |
| O04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `o45` · lệch bộ ba |
| D01 | GIET | `sr1985_n1_1554` | `1554` · rc 12 → 0 |
| D02 | GIET | `sr1985_n1_d1_sai` | `d1_sai` · danh sách dòng |
| D03 | GIET | `sr1985_n1_kep` | `kep` · danh sách dòng |
| D04 | GIET | `sr1985_n1_1554` | `1554` · danh sách dòng |
| D05 | GIET | `sr1985_n1_1554` | `1554` · danh sách dòng |
| D06 | GIET | `sr1985_n1_kdd` | `kdd` · rc 12 → 0 |
| D07 | GIET | `sr1985_n1_req_null` | `req_null` · rc 12 → 0 |
| D08 | GIET | `sr1985_n1_kep` | `kep` · danh sách dòng |
| D09 | GIET | `sr1985_n1_1554` | `1554` · danh sách dòng |
| D10 | GIET | `sr1985_n1_mien_kep` | `mien_kep` · danh sách dòng |
| D11 | GIET | `sr1985_n1_null` | `null` · rc 12 → 0 |
| D12 | GIET | `sr1985_n1_1554` | `1554` · danh sách dòng |
| D13 | GIET | `sr1985_n1_d2_sai` | `d2_sai` · danh sách dòng |
| D14 | GIET | `sr1985_n1_1554` | `1554` · danh sách dòng |
| D15 | GIET | `sr1985_n1_kdd` | `kdd` · danh sách dòng |
| D16 | GIET | `sr1985_n1_1554` | `1554` · danh sách dòng |
| D17 | GIET | `sr1985_n1_1554` | `1554` · danh sách dòng |
| X01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_65` · lệch bộ ba |
| X02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b2_khoang_dau` · lệch bộ ba |
| X03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_ref_dau` · lệch bộ ba |
| X04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b4_hoa` · lệch bộ ba |
| X05 | GIET | `sr1985_tiem_loi_git` | `blob_am_khop` · lệch phép đo |
| X06 | GIET | `sr1985_n1_req_khac` | `req_khac` · rc 12 → 0 |
| X07 | GIET | `sr1985_n1_hash_vang` | `hash_vang` · rc 12 → 0 |
| X08 | GIET | `sr1985_goi_d4` | `d1_hong` · rc 12, gọi 1 thay vì 0 |
| X09 | GIET | `sr1985_tiem_loi_git` | `blob_128_rong` · lệch phép đo |
| X10 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_hoa_crlf` · lệch bộ ba |
| X11 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_hoa_crlf` · lệch bộ ba |
| X12 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| X13 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_ref_hoa` · lệch bộ ba |
| X14 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_100755` · lệch bộ ba |
| X15 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| X16 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| Y01 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b1_ff10` · lệch bộ ba |
| Y02 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_oid_ff10` · lệch bộ ba |
| Y03 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_ns_hoa` · lệch bộ ba |
| Y04 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_nhanh_rong` · lệch bộ ba |
| Y05 | GIET | `sr1985_tiem_loi_git` | `loai_1_dung` · lệch phép đo |
| Y06 | GIET | `sr1985_tiem_loi_git` | `ls_1_dung` · lệch phép đo |
| Y07 | GIET | `sr1985_tiem_loi_git` | `blob_1_lech` · lệch phép đo |
| Y08 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan_rong` · lệch bộ ba |
| Y09 | GIET | `sr1985_n1_path_vang` | `path_vang` · rc 12 → 0 |
| Y10 | GIET | `sr1985_n1_kep_lease_id` | `kep_lease_id` · danh sách dòng |
| Y11 | GIET | `sr1985_n1_kep_packet_id` | `kep_packet_id` · danh sách dòng |
| Y12 | GIET | `sr1985_n1_kep_generation` | `kep_generation` · danh sách dòng |
| Y13 | GIET | `sr1985_n1_null` | `null` · rc 12 → 0 |
| Y14 | GIET | `sr1985_n1_kep` | `kep` · danh sách dòng |
| Y18 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `nhan` · lệch bộ ba |
| Y19 | GIET | `sr1985_tiem_loi_git` | `loai_khong_xd` · lệch phép đo |
| Y20 | GIET | `sr1985_n2_dong_nhat_bo_thu` | `b3_oid_ff10` · ném TypeError |
| Y15 | TIN_DUNG_GIA | `sr1985_goi_d4` | `d1_dat` · rc 2 |
| Y16 | TIN_DUNG_GIA | `sr1985_goi_d4` | `d1_dat` · rc 1 |
| Y17 | TIN_DUNG_GIA | `sr1985_goi_d4` | `d1_dat` · RuntimeError |

## N1, N2, I, G và HT · Đối chiếu ca khóa

Tổng 133 hàng trong năm bảng. Đã đối chiếu tên, đầu vào và kỳ vọng với mục 5, chạy ca trên H và ghi thêm các phép đo dưới đây. Đối chiếu AST với H3 cho cùng 76 bộ dữ liệu N2, 12 bộ tiêm và 18 lời gọi tạo ca CLI sau khi tách hậu tố sang đối số mới. G giữ cả hai hàng và kết quả cũ. Tạo thêm 4 hàng N2, 3 hàng I và 7 ca N1. Cả 29 ID mới đều có mặt đúng một lần.

### N1 · 25/25

Kiểm từng closure của `_sr_n1`, chạy lại từng ca với hàm bọc chuyển tiếp `run`, đọc YAML của fixture và so rc. T 21537–21559 đòi đúng kết luận theo luồng và so danh sách đã chuẩn hóa của stderr rồi stdout, giữ thứ tự và số lần. Đối chiếu dòng mong đợi ở T 21589–21629. Mỗi tên dưới đây có tiền tố `sr1985_n1_`.

| Hậu tố | Rc | Dòng theo thứ tự, ký hiệu N1 |
|---|---:|---|
| `khong_khoa`, `dung`, `head_khac` | 0 | OK |
| `1554`, `null` | 12 | D4S(3), C4 |
| `hash_vang` | 12 | D4S(1), C4 |
| `path_sai`, `path_vang` | 12 | D4S(2), C4 |
| `req_null`, `req_khac` | 12 | D4S(4), C4 |
| `kdd`, `bam_lech` | 12 | Lần lượt D4S(5t:128) với OID 40 số 0 hoặc D4S(5h), rồi C4 |
| `kep`, `kep_lease_id`, `kep_packet_id`, `kep_generation` | 12 | D4L, D4S(3), C44 |
| `chi_lease`, `chi_lease_id`, `chi_packet_id`, `chi_generation` | 12 | D4L, C4 |
| `d1_sai` | 12 | Thiếu revision, tổng kết D1 |
| `d2_sai` | 12 | Chưa land D2, D4S(3), tổng kết D2 rồi D4 |
| `mien_kep` | 0 | MIỄN lease, MIỄN spec_ref, đóng có miễn D4 |
| `mien_sai_neo`, `mien_sai_tac_gia` | 12 | D4L, D4S(3), C44 |

### N2 · 80/80 khi chạy bình thường

So từng tên và mã bước với `_SR_BANG`. Gọi hai hàm trên hai bản sao lease cùng kho, bọc `Gốc.git` để ghi argv rồi so với vết `P._git_do`. Đối chiếu OID từng mục fixture bằng `git rev-parse`, kiểm tệp rỗng mode 100644 và byte nhận bằng `git show`. Cả 78 hàng có khóa cùng argv và kết luận sau ánh xạ. Gốc trả byte 8 lần, `spec_ref_sai` 22, `spec_hash_lech` 7, `KhongDoDuoc` 40 và `ValueError` 1 ở `b3_nul`. Hai hàng vắng khóa chỉ đo P. T 21377–21414 và 21466–21489 đòi nguyên văn lý do, argv và số lần băm. F01 bên dưới xét riêng trường hợp bộ thu gặp sự cố.

| Bước | Số hàng | Lệnh Git / lần băm mỗi hàng |
|---|---:|---|
| Vắng khóa, 1, 2, 3 trước Git | 2 + 11 + 15 + 19 | 0 / 0 |
| 3g, 3:-1, 4 | 3 + 1 + 5 | 1 / 0 |
| 5t:128, 5t:0 | 2 + 3 | 2 / 0 |
| 5l:0 | 9 | 3 / 0 |
| 5h, nhận | 2 + 8 | 4 / 1 |

### I · 15/15 và G · 2/2

Ở T 21492–21509, từng hàng có đúng một lệnh trúng tiền tố, số lần tiêm đúng 1. Đã kiểm hoàn nguyên `_git_do` và `hashlib` sau mỗi lần. 14 hàng lỗi đều trả lý do không đo được, không băm.

| Hàng I | Lệnh Git / băm |
|---|---|
| `ref_128`, `ref_am` | 1 / 0 |
| `loai_am`, `loai_128`, `loai_1_dung` | 2 / 0 |
| `ls_am`, `ls_128`, `ls_1_dung`, `ls_hai`, `ls_kieu` | 3 / 0 |
| `blob_am_khop`, `blob_1_lech`, `blob_1_khop`, `blob_128_rong` | 4 / 0 |
| `loai_khong_xd` | 4 / 1, nhận |

Bọc chuyển tiếp thêm ở G, đo `d1_hong` = (12, 0), `d1_dat` = (0, 1) theo (rc, số lời gọi). T 21562–21586 phục hồi hàm trong `finally` và loại rc sai miền hoặc sai kiểu trước khi so. X08 phân biệt gọi thừa với ba lỗi dừng trước lời gọi Y15–Y17.

### HT · 11/11 và bốn đối chứng

Ghi 38 kết quả lồng của `chay_suite` trong T 21632–21662. D là `sr1985_n1_dung`. Đã kiểm phục hồi `_g`, `run`, `mkdtemp`, `Path.write_text` và `GIT_DEFAULT_HASH` sau ca.

| Hàng HT | ID | Kết quả đo |
|---|---|---|
| `ht_g_os`, `ht_g_cpe`, `ht_g_unicode`, `ht_mkdtemp` | N2, I, G, D | 16 TIN_DUNG_GIA |
| `ht_nap` | N2, I, G | 3 TIN_DUNG_GIA |
| `ht_ghi_yaml` | G, D | 2 TIN_DUNG_GIA |
| `ht_run` | `sr1985_n1_1554` | 1 TIN_DUNG_GIA |
| `ht_sha256` | N2, I, G, D | N2 và I SONG, G và D TIN_DUNG_GIA |
| `ht_assert_thuong`, `ht_chot_ca_khac`, `ht_chot_tu_sap` | N2, I, G, D | 12 TIN_DUNG_GIA |

Mỗi đối chứng dưới đây dùng bản sao riêng. Cả bốn đều đỏ bằng `ChotSr1985` với tên ca `sr1985_cham_ha_tang` của chính nó.

| ID | Kết quả | Hàng lệch trong thông điệp HT |
|---|---|---|
| HT-D1 | GIET | `ht_assert_thuong`, `ht_chot_ca_khac`, `ht_g_unicode`, `ht_mkdtemp` ở N2 và I |
| HT-D2 | GIET | `ht_chot_ca_khac` ở N2 và I |
| HT-D3 | GIET | `ht_chot_tu_sap` ở N2 và I |
| HT-D4 | GIET | `ht_g_os` và `ht_g_cpe` ở N2 |

## Findings · Q8

T 21309 định nghĩa `ChotSr1985(AssertionError)` trong tệp test. Các assertion hành vi truyền tên ca và chi tiết. Nhánh mới dùng chung dòng với `cong_b4_` ở T 9303–9304. Khi đã vào nhánh, nó kiểm đúng kiểu, tên và `_co_sap_do`. Quét thêm các đường đi trước nhánh đó và trước lúc tạo assertion cho thấy hai sai lệch có thể tái hiện trên H nguyên vẹn.

### F01 · acceptance-observation · P2 · Q7(3) · N2 tính lỗi Git của bộ thu thành lỗi hành vi

**Vị trí.** T 21475–21489, liên quan `git` ở Gốc 134–148. Q8 và đoạn ngay trước bảng N1 yêu cầu lỗi bộ thu ở hàng dự kiến nhận đi qua `CliSapDo`. Ở đây `except (G.Do, G.KhongDoDuoc)` lấy mã kết luận trước khi kiểm `buoc is None`. Nhánh kiểm hàng nhận chỉ nằm trong `except Exception` kế tiếp. Khi bộ thu đã đổi một lỗi chạy Git thành `KhongDoDuoc("git_loi", ...)`, T ghi nó vào danh sách lệch rồi ném `ChotSr1985` mới. Lỗi hạ tầng mất khỏi chuỗi nguyên nhân.

**Phản chứng.** Cho đúng lệnh đầu của `G._chay` ném `OSError` ở `nhan`. Bộ thu thật ném `KhongDoDuoc` mã `git_loi`. P vẫn trả None, gọi 4 lệnh và băm 1 lần đúng yêu cầu. N2 trả `str` với `ChotSr1985` mang đúng tên, chi tiết ghi `nhan` và kết quả `GIET`. Chỉ một sự cố ở nguồn so sánh đã tạo điểm giết trên mã sản phẩm nguyên vẹn. Cùng vị trí nếu ném `RuntimeError` thì T cho `CliSapDo` và `TIN_DUNG_GIA` đúng như yêu cầu.

**Quét lớp.** Lặp theo vị trí 1–4 của bộ thu trên tám hàng nhận `nhan`, `nhan_req_bang`, `nhan_100755`, `nhan_ref_dai`, `nhan_ref_dau`, `nhan_ref_hoa`, `nhan_rong`, `nhan_hoa_crlf`. Mỗi lượt tiêm một lỗi ở cùng vị trí cho từng hàng nhận. Cả 4 lượt N2 ra `GIET`, mỗi lượt liệt kê đủ 8 hàng. Cả 32 lần P trả None, 32 lỗi ở bộ thu có mã `git_loi`. Riêng lệnh đầu của `nhan` trả rc 128 hoặc 1 cũng cho `GIET` qua hai loại ngoại lệ đã bắt. I, G và N1 không gọi `doc_dac_ta` để so kết quả. Lỗi nạp module trong HT được loại đúng.

**Cách vá đề xuất.** Trong `_sr_n2`, xử lý ngoại lệ ở hàng nhận trước khi ánh xạ theo loại. Ném `CliSapDo` kèm tên hàng và giữ nguyên nguyên nhân. Chỉ áp dụng ánh xạ ngoại lệ của bảng cho hàng dự kiến bác. Giữ riêng assertion ghi ngoại lệ của P để A01, A06, H01, P01, R01, Y20 vẫn bị giết.

### F02 · acceptance-observation · P2 · Q7(3) · Nhánh BoQua bỏ qua điều kiện của Q8

**Vị trí.** T 9299–9304, 5575–5577, 21345–21353. `except BoQua` chạy trước nhánh mới. Nếu ngoại lệ này không có `OSError` làm nguyên nhân và chuỗi không chứa `CliSapDo`, T trả chuỗi thường. `_phan_loai_giet` chấm `GIET` dù không có `ChotSr1985`. Điều đó vi phạm trực tiếp điều kiện cần của Q8.

**Phản chứng và quét lớp.** Tiêm `T.BoQua("audit")` tại `T._g` của fixture, cùng điểm tiêm với HT. Đã chạy cả 28 ID mà HT giám sát trực tiếp hoặc cùng dùng fixture, mỗi ID gặp lỗi ngay lần gọi đầu. N2 và I cho `GIET` với chuỗi `BỎ QUA không có OSError đo được: audit`, chưa tới kiểm hàm sản phẩm. 25 CLI và G cho `TIN_DUNG_GIA` nhờ `_sr_n1_kho` bọc lỗi dựng kho. Với nguyên nhân `OSError`, N2 và I ra `BO_QUA`. Với nguyên nhân `CliSapDo` hoặc khi tiêm `AssertionError` thường, cả 28 đều ra `TIN_DUNG_GIA`. HT là ca tự chấm thứ 29, đã kiểm riêng bằng bốn đối chứng. Các đường `BoQua` của nhóm khác nằm ngoài thay đổi được đề xuất.

**Cách vá đề xuất.** Đưa mọi lỗi của `sr1985_` qua cùng điều kiện Q8, kể cả `BoQua`. Có thể thêm kiểm tiền tố ngay trong nhánh `except BoQua` để trả `_TinDungGia` cho nhóm này, giữ nguyên số dòng phía trước các thông báo F811. Chuyển lỗi dựng kho nhỏ của N2 và I thành `CliSapDo` nhất quán, kể cả lỗi tạo thư mục và giải mã. Kiểm lại HT-D1–D4 để bảo đảm các đối chứng vẫn phân biệt được lỗi tại đúng điểm tiêm.

### Tái hiện tối giản F01 và F02

Đã chạy đoạn này bằng `python3 -B` từ `clone`. Cả ba dòng in ra đều là `GIET` trên H. Kết quả cần có theo Q8 là `TIN_DUNG_GIA`. Phép tiêm chỉ tác động trong tiến trình kiểm thử.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
sys.path.insert(0, ".claude/dev")
import packet_loop_test as T

n2 = "sr1985_n2_dong_nhat_bo_thu"
inj = "sr1985_tiem_loi_git"
nap = T._sr_nap

def loi_bo_thu(c):
    G, P = nap(c)
    goc = G._chay
    def mot_lan(*a, **kw):
        G._chay = goc
        raise OSError("audit")
    G._chay = mot_lan
    return G, P

def do(ids):
    with TemporaryDirectory() as tmp:
        for k, v in T.chay_suite(T.CANONICAL, Path(tmp), ids).items():
            print(k, T._phan_loai_giet(v), str(v)[:90])

with patch.object(T, "_sr_nap", loi_bo_thu):
    do({n2})
with patch.object(T, "_g", side_effect=T.BoQua("audit")):
    do({n2, inj})
```

## Bảng lớp · ADR-0060 M1–M2, ADR-0068 Q1, PROTOCOL §8.3

| class_slug | ID · nguồn | Trạng thái | Mức cao nhất còn mở | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F01, F02 · mã lượt 1, `49300f36a886db1bcf9fb63d1fcc3dde2ca51c62` | mo | P2 | Phân biệt sự cố hạ tầng với sai hành vi trước khi cấp điểm. F01 cần giữ nguồn lỗi ở bộ so N2. F02 cần chặn đường trả chuỗi sớm của bộ chạy. Kiểm lại hai phản chứng, 8 hàng nhận ở 4 lệnh, các loại lỗi fixture, 11 HT, 4 HT-D, toàn DB và delta ruff. |

Một lớp mở, hai finding. Cùng cơ chế chấm nhầm đã được theo dõi ở F04 của -4 lượt mã 3. Các biểu hiện cũ Y15–Y17, lỗi giải mã và tạo thư mục đều đã cho đúng phân loại HT trên H. Hai phản chứng hiện tại đo hành vi chấm thật của T theo Q8, độc lập với độ phủ hữu hạn. Chưa kiểm bản vá cho hai phản chứng. Lượt mã 1 chưa có lượt mã trước của packet này, `doi_chieu = []` và chưa có tỷ lệ đóng lớp giữa hai lượt mã.

## Quan sát ngoài phạm vi chấm

T 21356–21368 thêm thư mục script vào `sys.path` mỗi lần nạp. Chưa thấy chênh lệch kết quả do việc này trong các phép chạy. Các biến thể DB được cách ly bằng tiến trình riêng. Không mở thêm yêu cầu độ phủ ngoài bảng.

## Kết luận

**changes_requested** trên `49300f36a886db1bcf9fb63d1fcc3dde2ca51c62`. Mở 0 P0, 0 P1, 2 P2, 0 P3. Chưa thấy sai hành vi sản phẩm Q1–Q5 trong phạm vi đo. Hai sai lệch Q8 ở mã test chặn approve theo Q7(3) và ADR-0060 M1 dù đủ 150 hàng DB đạt kết quả yêu cầu.

Theo mục 5b và ADR-0069 Q4, `acceptance-observation` có 2 lần kế thừa, cộng `dac_ta-1` và `dac_ta-2` mỗi lượt 1 lần. Đã đọc ba bản ghi đặc tả trên `58ee368`. Lượt 3 đặc tả approve nên không cộng. Lượt mã này có hai finding cùng lớp, tính thêm đúng một lần, tổng **5**. Áp dụng **dừng cứng và tách packet theo Q3 mục 2**. Không mở lượt review tiếp hay merge packet hiện tại. Đề xuất vá dành cho phần việc kế nhiệm. Phiên review offline không thay đổi state hoặc ghi sổ bên ngoài.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: còn hai P2, thiếu approval đúng SHA, Windows M3/M4, M9/K7 hoặc miễn hợp lệ, CI, connector và duyệt merge của chủ kho. Điều kiện dừng cứng áp dụng độc lập.

## Kiểm tra cuối

- Đã kiểm thứ tự và tính duy nhất của 150 ID DB, so từng tên ca và kết quả trong báo cáo với kết quả chạy tương ứng, đếm đủ bốn HT-D và bốn mốc Q5.
- `python3 clone/.claude/dev/packet_loop.py kiem-verdict run/5c077102/ket-qua.json` trả 0, `HỢP LỆ`. Hai ID và một lớp trong JSON khớp báo cáo.
- HEAD và băm đặc tả giữ nguyên. `git diff --check 00e522e..HEAD`, diff cây làm việc, diff index và status kể cả tệp bị bỏ qua đều sạch. Không sửa clone, không đẩy nhánh hay dùng mạng ngoài.

KET_LUAN: changes_requested
