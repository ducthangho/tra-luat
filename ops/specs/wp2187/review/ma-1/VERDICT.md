verdict: approve
reviewed_sha: 321c672a9b6c192824a4003c4493e38d000a00ad
base_sha: 60404e6a4815962d81a3a197362996f137bd251d
spec_sha256: 711edf085f6d1f31b34f5720ad230753c4bea059bbec80274a0bfe9e54f0089e

# wp2187 r2 g1 · Review mã lượt 1

Cây T đúng bằng cây B sau khi áp bản vá đóng băng. Diff `B..T` chỉ sửa `ops/don_rac_test.py`. A2 đạt 17/17 trên Linux.

## FINDING

Không có finding mở thuộc ranh giới nghiệm thu. P0 = 0, P1 = 0, P2 = 0, P3 = 0. F01 của lượt đặc tả thuộc lớp `nghiem-thu-khong-phu-tung-chot`, đã đóng tại lượt đặc tả 2. Lượt mã 1 có `doi_chieu: []` theo ADR-0069 Q5.

## BẢNG LỚP

| `class_slug` | Số lượt xuất hiện tích lũy theo hồ sơ đặc tả và lượt mã 1 | Finding mở |
|---|---:|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 | — |
| `phan-giai-lenh-gia` | 2 | — |
| `nghiem-thu-khong-phu-tung-chot` | 3 | — (F01 đặc tả đã đóng) |
| `xoa-tac-dong-dich-lien-ket` | 2 | — |
| `nhan-dang-loi-windows-m14` | 2 | — |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 | — |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 | — |
| `chay-kho-khong-co-bien-ghi-ro` | 2 | — |
| `neo-commit-bi-xoa-cung-clone` | 2 | — |
| `pham-vi-chot-giu-thu-muc` | 2 | — |
| `co-lap-moi-truong-git-bo-kiem` | 2 | — |
| `khoi-dong-khi-thieu-git` | 0 | — |
| `khai-sai-lich-su-lop-ke-thua` | 0 | — |
| `mo-rong-pham-vi-khi-thu-hep` | 0 | — |

Các số đếm kế thừa lấy từ mục `hinh_dang_ke_thua` và hai verdict đặc tả. Lượt mã này không tăng số đếm. Bảng lớp trong JSON rỗng theo Q5 vì đây là lượt mã đầu tiên và không có finding.

## BẢNG SĂN

Mốc `T:<dòng>` dẫn tới `ops/don_rac_test.py` ở T.

| Hướng | Bằng chứng |
|---|---|
| G1 · Bảng mã, xuống dòng và mtime | T:3284 tự gọi lại trên Windows với `PYTHONUTF8=1` khi chưa bật UTF-8. T:294 bỏ biến ở tiến trình chạy mã dọn, riêng `z01` và các ca nạp mã tại chỗ dùng tiến trình bộ kiểm. T:1020 và T:1872 ghi LF bằng byte cho stub shell và mẫu `m16`. T:1114 giữ phép đặt giờ không theo symlink trên nền hỗ trợ. Nhánh dự phòng từ chối symlink trước khi đặt giờ. `l02` và `m16` đạt trên Linux. |
| G2 · Phân giải lệnh và đường chạy tại chỗ | T:157–184 chuyển danh sách/tuple có đầu `gh` hoặc `git` sang Python và đường dẫn stub tuyệt đối trước cả nhánh chạy thẳng lẫn nhánh tiêm mã. Mã thiếu stub 97 trở thành `RuntimeError` ở T:298. T:200–208 và T:2752–2754 ghim Git thật cho `z01`, ghép `ENV_GIT`, cấm `gh` trần và bỏ Git khỏi PATH của ca. Đã dò hai đầu gọi `git` và `gh` trong mã dọn, cả hai tạo danh sách lệnh phù hợp lớp bọc. `z01` đạt. `ci1` đạt ở cả B và T khi PATH thiếu Git. |
| G3 · Mất stub trước và sau lần chạy | T:2303–2341 phủ tám tổ hợp tên lệnh, số lần chạy trước khi xóa và có hoặc không tiêm mã. Ca kiểm probe PATH trước, rồi chấm thông báo thiếu đúng tên, số biên nhận và dấu gọi lệnh lạ trên Linux. `x20` đạt. |
| G4 · Lỗi quyền symlink và phân hạng | T:1105 gom ba vị trí tạo link fixture của `m12b`, `m14e`, `m18b`. T:2023 dò quyền trước khối tiêm `os.symlink`. T:3271–3305 tách 1314 thành mã 5, lỗi thường thành mã 4 và chỉ đếm rc 0 là đạt. `x21` chạy mô phỏng cả hai lỗi qua đường ca riêng và phép tổng hợp với bảng giả. `m12b`, `m14e`, `m18b`, `x21` đều đạt trên Linux. |
| G5 · Lỗi gỡ và khả năng phục hồi | T:1631–1649 bắt `OSError` tại `rmtree`, đọc `winerror` và dùng `realpath(strict=True)` cùng `lstat` để nhận diện tệp thường chỉ đọc dưới `.git/objects/`. T:1662–1681 đòi biên nhận duy nhất, phục hồi bằng bản vá và gói tệp, so nội dung và manifest, rồi đòi rc 0, trạng thái `da_lam` và clone đã biến mất. `m14` đạt, hai đột biến đích vẫn có trong bảng và log mẫu ghi cả hai `GIET`. |
| G6 · Đường gọi Git và biến tiêm có chủ đích | T:39–51 lọc ba nhóm trước khi tra Git và dựng `MA`. Đã lần các đường `g`, `g_ok`, `PopenGhim`, `Kho.chay` → `GIT_GIA`, D5 tại T:2650, và `chay_con` tại T:3234. Git thật nhận `ENV_GIT`, và các kho đích của những thao tác ghi trong ca nằm dưới thư mục tạm. `env_them` được ghép sau bộ lọc để `r2162a`, `h9` và các ca mô phỏng đọc ref tiếp tục kiểm các nhánh tương ứng. |
| G6 · Chống báo đạt sai trong đối chứng | T:2345–2366 đòi đồng thời kho đối chứng giữ byte và ca con trả 0. Ca kiểm thêm `MA == GOC_MA` với cả năm biến trỏ mã. So đủ 9 cấu hình và cả ba lần của mỗi vế trong `doi-chung-x22.log` với bảng r2. `GIT_TRACE` chứng minh cần vế so byte, còn `GIT_OBJECT_DIRECTORY` và bốn cấu hình khác chứng minh cần vế rc. `x22`, `n01`, `n07b`, `h9` và `r2162a` đạt ở T. |
| G7 · Gỡ hai clone và định dạng đường worktree | T:1790–1806 giới hạn giả `rmtree`, `dem_tep` và `xoa_chi_doc` vào `c1`. `c2` vẫn đi qua các hàm thật và phải mất khỏi đĩa. T:2218–2225 dùng `bo.as_posix()` để thay đúng đường do Git in rồi kiểm các mục chờ và danh sách worktree. `m14f` và `m18g` đạt trên Linux. |
| Bảo toàn ca và đột biến Linux | Nạp bảng của B và T bằng `runpy` để đối chiếu. `CA` 114 → 117, giữ thứ tự toàn bộ ca cũ, thêm `x20`, `x22`, `x21`. `DOT_BIEN` 326 → 326 và `TU_KIEM` 15 → 15 giống từng tuple, ID duy nhất và mọi ca đích đều có trong `CA`. Ghép 65 cặp ID/ca đích trích từ danh sách A2 với 65 hàng `GIET` trong log mẫu. |
| Neo nội dung và phạm vi lease | HEAD T có duy nhất cha B, HEAD của `cay-B` đúng B. Hai băm SHA-256 đúng và blob đặc tả trùng lease. A1 so toàn cây và mode hai tệp, kèm đối chứng âm B. `git diff --numstat` ghi +216/−25 ở đúng tệp của lease, và băm write set tính lại khớp. |

## BẢNG ĐO

| Phép đo | Kết quả và nguồn |
|---|---|
| A1 trên T | Tái chạy bằng `a1.sh` với đường dẫn tuyệt đối, rc 0, `A1 DAT b0a6232f02a1959faa47d1189ec99b7054f90649`. |
| A1 đối chứng âm | Cùng lệnh thay T bằng B, rc 0, `A1 DO`. Cây B `68163490f134bb6148801a5ebf30a27cc671e7f2`. Đọc theo dòng kết quả A1. |
| Cây của phép đo mẫu | T có cây `b0a6232f02a1959faa47d1189ec99b7054f90649`, trùng OID cây đã giao cho mẫu `356f859a9515f7f5ef5d27def2f47af557630c7e` và A1 trong hai verdict đặc tả. Đối tượng commit mẫu vắng ở cả hai checkout, nên đối chiếu mẫu dựa vào OID cây trong hồ sơ. |
| A2 song song trên T | Tất cả rc 0: `n01_so_tap_ten_va_sha`, `l02_workflow_mac_dinh_chay_kho`, `m12b_symlink_ra_ngoai`, `m14_sao_luu_phuc_hoi_du`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m16_thu_muc_thuong`, `m18b_loi_doi_ten_va_khoi_phuc`, `m18g_thuong_khong_cho_va_nhanh_wt_cho`, `x20_lenh_gia_mat_thi_dung`, `x21_khong_do_duoc_khong_phai_dat`, `x22_bien_thua_ke_khong_doi_ket_qua`, `h9_cas_va_loi_khac`, `n07b_tag_tao_roi_xoa_lich`, `r2162a_bien_moi_truong_doi_kho`, `z01_guong_lech_thi_do_lai`. |
| A2 thiếu Git | Python tuyệt đối, PATH chỉ có thư mục log tạm và không có Git. `ci1_mau_dang_ky_duong_va_am` rc 0 trên T và trên B. Tổng A2 trên T 17/17. |
| Kiểm tĩnh trên T | Ruff 0.17.8 đúng bản CI ghim, `--no-cache --select F` trên hai tệp Python, rc 0. `git diff --check B T` rc 0. Hai checkout sạch trước và sau khi đo. |
| Log điều phối | `do-san/a1.log` trên T khớp lần chạy lại. `ca.log` trên cây mẫu ghi 117/117 ca. `dot-bien.log` ghi 65/65 đột biến đích A2 bị giết đúng lý do và 15/15 tự kiểm. `n07b`, `x20`, `x21`, `x22` không có đột biến đích. `doi-chung-x22.log` và bảng r2 khớp cả hai vế của chín cấu hình. |
| A3 | `not_run` ở lượt ma/1. ADR-0072 và đặc tả đặt lượt tổng Linux, `scripts/tl.py --selftest` và CI Linux đúng T sau approve. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1. Diff chỉ sửa bộ kiểm Python trong `ops/`, thuộc làn thường.
2. Bước 2 khớp và dừng tại đây. Diff thêm hoặc sửa dòng có `os.name`, `subprocess`, `encoding=`, `os.sep`. Đặc tả và lease khai `windows: required`. `_phan_loai_windows` chạy cục bộ trên `B..T` trả `required`.
3. Windows cục bộ và CI Windows của T là `not_run`, được chủ kho miễn ở cấp kế hoạch cùng `full_mutant_audit` và CI hậu merge. Số Windows đã ghi trong r2 dùng hạ tầng khác của wp2167. Lease yêu cầu dẫn lại quyết định miễn neo đúng H khi chốt K6 và merge.

## NGOÀI RANH GIỚI

- `x20` trên Windows xác nhận probe lệnh lạ và kiểm thông báo cùng số biên nhận sau khi mất stub. Dấu ghi từng lần gọi chỉ có trên Linux, đúng giới hạn G3.
- Nếu cần xác minh chẩn đoán `m14` trong trường hợp Windows trả `e.filename` tương đối hoặc thiếu tên, thu `e.filename`, `winerror` và `loi_go` trên fixture tạm. **CHỜ ĐIỀU PHỐI ĐO**.

## GHI NHẬN

- ADR-0067 áp theo băm đặc tả và lease đã giao. Phạm vi review chỉ đọc, ngoài E4/E5. ADR-0068 và ADR-0069 áp qua bảng lớp và bản ghi ma/1. ADR-0070 là hợp đồng cho các ca dọn, với setup và thao tác trên fixture tạm cho cả nhánh, gương, worktree và sao lưu. Lượt này không thực hiện các bước hậu merge.
- Python 3.13.18, Git 2.43.0. Đặt `TMPDIR=$PWD/tmp` ở gốc sandbox. Riêng `a1.sh` nguyên bản dùng `env -i`, nên clone chia sẻ đối tượng của A1 nằm ở thư mục tạm mặc định do `mktemp` chọn. Sandbox khoảng 470 MiB. Không sửa checkout và không gọi mạng.

KET_LUAN: approve
