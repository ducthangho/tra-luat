verdict: changes_requested
reviewed_sha: 5228f088581ebb937d99d727de51ddf3447bb153
spec_sha256: a626b6170edde9c8a20ec8ef1ee98ff7f37519e4af56f4507cfc84613c496e94

# wp2101 r3 · Review đặc tả lượt 3

HEAD của `cay-kho`, SHA-256 tệp đặc tả và SHA-256 blob lấy từ commit đều khớp định danh giao việc. B là `60404e6a4815962d81a3a197362996f137bd251d`. T mẫu là `f4dd9fd1816e9a5676769ef07d245227a8cca2e0`, có cha trực tiếp là B.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding hoặc lớp từ bảng lượt 2 | Trạng thái lượt 3 | Bằng chứng |
|---|---|---|
| F04 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | Tự chạy `db-a2.py` trên T, đọc trực tiếp đặc tả r3, thu được 15 ca, 64/64 đột biến bị giết đúng lý do, 15/15 tự kiểm và đúng ba ca x20/x21/x22 không có đích. Ba ID `r2162_bo_kiem_moi_truong`, `r2162_bo_namespace`, `r2162_cam_ca_cau_hinh` đều `GIET` với đích `r2162a`. Log tự chạy khớp từng byte log điều phối. `r2162a` tự chạy riêng rc 0. Số 262 ngoài mẫu bằng 326−64. |
| `khoi-dong-khi-thieu-git` · đã đóng ở lượt 2 | Vẫn đóng | Tự chạy `ci1` bằng Python tuyệt đối và PATH chỉ chứa thư mục rỗng. B và T đều rc 0. Mục Lỗi ở B và A2 mô tả đúng tính chất hồi quy. |
| `co-lap-moi-truong-git-bo-kiem` · đã đóng ở lượt 2 | Mở lại với F01 lượt này | `x22` và `r2162a` tự chạy đều rc 0. Lọc `GIT_*` vẫn chặn năm cấu hình đối chứng. Đọc đường truyền cấu hình mô phỏng CAS thấy một đích ghi bên ngoài fixture qua biến thuộc namespace của bộ kiểm. |
| `khai-sai-lich-su-lop-ke-thua` · đã đóng ở lượt 2 | Vẫn đóng | Tự đếm từ ba JSON của wp2056 và tập lớp đi vào wp2056, đối chiếu đủ mười lớp. F02 nguồn là junction khi đếm tệp trong runtime, F07 nguồn là thẩm quyền máy đo, F08 nguồn là mô tả sao lưu clone. Đặc tả r3 xử lý riêng từng mục. |

## FINDING

### F01 · P2 · `co-lap-moi-truong-git-bo-kiem`

`Kho.chay` ghép toàn bộ `os.environ` vào môi trường con ở T:289–294. Bộ lọc ở T:37–38 chỉ gỡ tên bắt đầu bằng `GIT_`. Do đó biến mô phỏng CAS `DON_RAC_TEST_CAS` của shell vẫn tới `GIT_GIA` trong các ca không đặt biến này. Nhánh push xóa ref của stub đọc cả tên nhánh và đường dẫn clone từ biến ấy ở T:146–153 rồi dùng Git thật tạo commit ở clone đó và, nếu commit thành công, đẩy lên `origin` của clone đó. Stub không kiểm tra clone đích có thuộc fixture.

Bố trí từ mã có sẵn là một phiên shell còn giữ giá trị mô phỏng CAS trỏ đến một clone ghi được ngoài vùng tạm, rồi chạy một ca áp dụng bình thường như `n07b_tag_tao_roi_xoa_lich` (T:635–641). Ca này dựng riêng nhánh đủ điều kiện xóa, không đặt `env_them` và thực sự đi tới push xóa ref của runtime (T runtime:480). Với clone bên ngoài hợp lệ, commit thay đổi HEAD hoặc nhánh đang checkout ở đó. Nếu `origin` nhận push, ref bên đó cũng có thể đổi. Sau nhánh mô phỏng, stub vẫn hoàn tất lệnh xóa trong fixture. Các chốt biên nhận và ref của `n07b` chỉ quan sát fixture nên ca vẫn có thể báo đạt. Đường này tồn tại ở B và T, thuộc điều (2) của ranh giới nghiệm thu. `n07b` và ca mô phỏng chính thức `h9_cas_va_loi_khac` đều tự chạy rc 0 với môi trường sạch. Hậu quả trên clone ngoài được xác định bằng đường gọi trong mã.

**Quét theo lớp.** `g`, `g_ok`, `PopenGhim`, tiến trình D5 và con `--mot-ca` dùng môi trường đã bỏ `GIT_*`. Riêng phần dựng môi trường `Kho.chay` vẫn nhận bốn nút mô phỏng `DON_RAC_TEST_*` từ cha. Hai nút `LS_THEM` và `LS_DOI` sửa kết quả đọc, `PUSH_LOI` trả lỗi giả, còn `CAS` có đường ghi clone ngoài. `DON_RAC_GIT_THAT` được gán lại ở `Kho.chay`. `x22` kiểm năm cấu hình `GIT_*`, qua một ca đọc, nên không đi tới nhánh này. Slug giữ từ F02 lượt 1 vì nguồn chung vẫn là dữ liệu kế thừa từ shell có thể đổi đích ghi của Git thật.

**Cách vá theo lớp.** Dựng môi trường con của fixture với namespace mô phỏng sạch, sau đó chỉ ghép các nút mà ca đã đặt trong `env_them`. Giữ khả năng đưa biến cố ý của `r2162a` và nút CAS của `h9` vào đúng ca. Với nút có thao tác ghi, ghim clone và đích push vào phạm vi fixture trước lời gọi Git thật. Đo đối chứng bằng bộ ghi lời gọi Git hoặc kho dùng một lần trong sandbox, xác nhận ca thường không dùng cấu hình CAS thừa kế và `h9` vẫn mô phỏng được cuộc đua nội bộ. **CHỜ ĐIỀU PHỐI ĐO**.

## BẢNG LỚP

| `class_slug` | Finding lượt này | Trạng thái | Số lần trước → sau lượt này |
|---|---|---|---:|
| `khoi-dong-khi-thieu-git` | — | Đóng | 1 → 1 |
| `co-lap-moi-truong-git-bo-kiem` | F01 | Mở P2 | 1 → 2 |
| `khai-sai-lich-su-lop-ke-thua` | — | Đóng | 1 → 1 |
| `nghiem-thu-khong-phu-tung-chot` | — | Đóng | 3 → 3 |

Tổng mở **0 P0, 0 P1, 1 P2, 0 P3**. Chuyển tiếp lượt 2 → 3 đóng **1/1** lớp mở từ lượt 2. F01 thuộc lớp đã xuất hiện một lần ở lượt 1, nên hiện là lần 2. Sổ `wp2101/so-xet-lai-1.yaml` neo lần 3 của lớp nghiệm thu ở lượt 2 bằng `lop=nghiem-thu-khong-phu-tung-chot loai=dac_ta luot=2`. Lượt 3 không có lần xuất hiện mới của lớp này. Không có lớp chạm lần 5.

| Lớp đi từ wp2056 | Số lần tại wp2056, gồm kế thừa | Khi vào wp2101 → sau lượt 3 |
|---|---:|---:|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 5 | 2 → 2 |
| `phan-giai-lenh-gia` | 5 | 2 → 2 |
| `nghiem-thu-khong-phu-tung-chot` | 4 | 2 → 3 |
| `xoa-tac-dong-dich-lien-ket` | 3 | 2 → 2 |
| `nhan-dang-loi-windows-m14` | 2 | 2 → 2 |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 | 2 → 2 |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 | 2 → 2 |
| `chay-kho-khong-co-bien-ghi-ro` | 2 | 2 → 2 |
| `neo-commit-bi-xoa-cung-clone` | 2 | 2 → 2 |
| `pham-vi-chot-giu-thu-muc` | 2 | 2 → 2 |

Đã dùng `wp2056-r4.md`, `wp2056/so-tach.yaml` và ba bản ghi Q5 nguồn, đếm một lần mỗi lớp có finding trong mỗi verdict khác approve. Tập mười slug khớp đặc tả r3. Đây là lời gọi review thứ nhất thấy trong hồ sơ trên r3, revision thứ ba đã review. Nếu xử lý finding đòi revision thứ tư, áp ADR-0069 Q3 về thu hẹp hoặc tách, theo điều kiện tương ứng.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Cây, phạm vi, mode | A1 dựng đúng cây T từ B và bản vá. B làm ứng viên cho dòng `A1 DO`. Hai blob/mode khớp bảng. Chỉ `ops/don_rac_test.py` trong write set. |
| Lỗi ở B và G1 | Blob runtime chung có `go_clone`, `xoa_chi_doc`, mốc đổi tên chờ và các chốt wp2167. Tự mã hóa `GH_GIA` B với cp1252 và cp1258 đều gặp `UnicodeEncodeError` tại ký tự U+1ECD. B dùng encoding mặc định khi ghi stub, `write_text` cho mẫu m16 và gọi `utime(..., follow_symlinks=False)` trong hai helper đặt giờ. T:3275–3276 chạy lại bộ kiểm trên Windows khi UTF-8 tắt, T:291–292 bỏ `PYTHONUTF8` trước khi phóng công cụ. `z01` và các ca nạp trực tiếp giữ mode của bộ kiểm. T:1111–1137 dùng `dat_gio` đúng ba nhánh đã khai. T:1869 ghi đúng LF. `l02` cũng ghi stub bằng bytes và đọc dấu UTF-8. `l02`, `m16` đều rc 0. |
| G2 · định tuyến lệnh | B viết stub không đuôi với shebang, dùng `execv` để chuyển sang Git thật. T:39 ghim Git khi có, vẫn trả `None` khi thiếu. T:154–181 đổi argv `gh`/ `git` dạng list/tuple trong cả đường `runpy` và `chen`, chạy stub theo đường dẫn tuyệt đối, đợi Git thật trên Windows, dùng mã 97 khi thiếu stub. T:295–296 đổi mã đó thành `RuntimeError`. `z01` dùng `PopenGhim` để ghim Git và cấm gh trần. `z01` và đối chứng `ci1` đạt. |
| G3 · mất bản giả và giới hạn đã biết | T:2299–2336 duyệt đủ 8 tổ hợp, kiểm lệnh lạ bằng tên trần và đường dẫn tuyệt đối. Linux kiểm 4 dấu ban đầu, xóa dấu, sau đó chấm đúng lỗi, số biên nhận và dấu vắng. Nhánh Windows chép `hostname.exe` và chấm hai vế sau khi mất stub. `x20` rc 0 trên Linux. Phạm vi lời hứa là mất bản giả, đúng giới hạn đã khai. |
| G4 · thiếu quyền symlink | B gọi trực tiếp `.symlink_to`. T:1102–1108 là điểm gọi duy nhất, dùng trong m12b, sau mock WinDLL ở m14e và trước mô phỏng symlink của m18b. T:3264–3297 ánh xạ 1314 thành rc 5 và lượt tổng chỉ đếm rc 0. `x21` mô phỏng 1314 và winerror 5 ở hai ca, cả chế độ từng ca và `main([])` rút gọn. `x21`, m12b, m14e, m18b đều rc 0. |
| G5 · chẩn đoán gỡ và giữ chốt sao lưu | B chưa bọc `rmtree` trong m14. T:1628–1678 chụp `winerror`, xác minh bằng `realpath(strict=True)`, tiền tố cây `.git/objects/`, `lstat`, kiểu tệp thường và bit ghi. Trạng thái mặc định là `chỗ khác`. Bộ bọc ghi đè `loi_go` và ném lại. Ca chấm biên nhận, manifest và byte sau phục hồi trước chốt gỡ, rồi kèm chẩn đoán nếu chốt gỡ đỏ. m14 rc 0. Hai đột biến đích m14 trong log đều `GIET`. |
| G6 · lọc môi trường Git, giữ dữ liệu cố ý của ca | Đọc T:37–38 và lần từ fixture tới `g`, `g_ok`, `PopenGhim`, `Kho.chay`/stub, D5 và `chay_con`. `ENV_GIT` và `env_them` ghép sau lọc. `x22` chấm byte và rc, `r2162a` chấm đúng K1. Cả hai rc 0. Log bỏ lọc khớp cả năm cấu hình. Đường ghi qua biến mô phỏng ngoài họ `GIT_*` ghi ở F01. |
| G7 · ba ca nền Windows | `m16` cố định LF. Hunk `m14f` ở T:1792–1800 giới hạn rmtree giả, bỏ xử lý chỉ đọc và số đếm giả vào c1. c2 dùng lại helper thật. T:2218 dùng `bo.as_posix()` trong phép thay dòng `worktree`, khớp hướng sửa dấu phân cách. Hai hunk mới khớp `r2-r3.diff`. Cả ba rc 0 trên Linux. Hồ sơ giao việc chưa có log native gốc của wp2167 để quy ba lỗi Windows của B về đúng máy và chữ ký lỗi. **CHỜ ĐIỀU PHỐI ĐO** nếu cần xác minh lịch sử native. |
| Ca wp2167 và bảo toàn đăng ký | So B/T bằng `runpy.run_path` không gọi `main`. Đủ 114 ID cũ theo thứ tự cũ, thêm x20/x21/x22. `DOT_BIEN` 326/326 và `TU_KIEM` 15/15 giống từng mục, ID duy nhất trong từng bảng, mọi đích tồn tại. `r2162b` đi trực tiếp vào `Kho.chay`. Tám ca còn lại tới `Kho.chay` qua `chay_may`, trực tiếp hoặc qua helper. Đường fixture dùng `g` đã lọc. `r2162d` chạy cả khô và áp dụng, kiểm clone sau còn. Tự chạy riêng cả chín ID đều rc 0. |
| Phạm vi đột biến và phân hạng | Tự lấy mẫu bằng `db-a2.py --dem` rồi chạy lại đúng mẫu. `DOT_BIEN` và `BIEN_MA` trỏ đúng năm tệp đích. `chay_con` gọi bộ kiểm trực tiếp, nên đối chứng bỏ lọc x22 nằm ngoài bảng. `cmp` xác nhận log tự chạy khớp từng byte với `dot-bien.log`. |

## BẢNG ĐO

| Phép | Kết quả |
|---|---|
| Băm bản vá | `9fa726185bc464456428606693b7607eb902a2f14e66db47d204b9a9636bc3de`. |
| A1 · T | Chạy `bash a1.sh <cay-T> <B> <T> <bản vá>` với đường dẫn tuyệt đối. Rc 0, `A1 DAT f8f26f6a86a72691ffb962f85dd77956009c0390`. Blob runtime `68743b33ec63eb858b1a2610f399cd0a042ebba1`. Blob bộ kiểm `299bdca430d9e87dd24393f1c5b7aca1bc40ab47` → `59b4ac41db6055ef7a0d4a86569a96b2314385ae`. Mode cả hai tệp là `100644`. |
| A1 · B | Chạy `bash a1.sh <cay-B> <B> <B> <bản vá>` với đường dẫn tuyệt đối. Rc 0 và dòng kết quả âm `A1 DO: T co cay 68163490f134bb6148801a5ebf30a27cc671e7f2, dung ra f8f26f6a86a72691ffb962f85dd77956009c0390`. A1 quy định dùng dòng kết quả để chấm. |
| A2 · T, chạy song song từng ca | Tất cả 14 ca thông thường rc 0. ID là `n01_so_tap_ten_va_sha`, `l02_workflow_mac_dinh_chay_kho`, `m12b_symlink_ra_ngoai`, `m14_sao_luu_phuc_hoi_du`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m14f_chi_clone_di_qua_go_clone`, `m16_thu_muc_thuong`, `m18b_loi_doi_ten_va_khoi_phuc`, `m18g_thuong_khong_cho_va_nhanh_wt_cho`, `x20_lenh_gia_mat_thi_dung`, `x21_khong_do_duoc_khong_phai_dat`, `x22_bien_git_thua_ke_khong_cham_kho_ngoai`, `r2162a_bien_moi_truong_doi_kho`, `z01_guong_lech_thi_do_lai`. |
| A2 · PATH và kiểm rẻ | `ci1_mau_dang_ky_duong_va_am` rc 0 trên B và T khi PATH không có Git. Ruff 0.17.8 đúng pin CI, `--no-cache --select F` đạt. `git diff --check B T` rc 0. |
| Ca bổ sung | `r2162d_git_doc_dung_thu_muc` và bảy ca r2162b/c/e/f/g/h/i rc 0. `m14f` và `m18g` đã nằm trong lần chạy A2. `n07b_tag_tao_roi_xoa_lich`, `h9_cas_va_loi_khac` và `c22_cong_goi_d5` bình thường đều rc 0. |
| Kích thước | `git diff --numstat B T` cho đúng 1 tệp, +206/−25. OID ADR-0053 chứa ADR, cha thứ nhất không chứa, OID nằm trên first-parent của `origin/master` cục bộ của clone không shallow. Không fetch theo phạm vi giao việc. Số đo dưới cả trần 6 tệp/450 dòng thêm và trần dự phòng 3 tệp/300 dòng thêm. |
| Số điều phối | `ca.log`: 117/117 ca và 326 mục đột biến đã đăng ký. `dot-bien.log`: 64/64 đột biến thuộc A2 bị giết, 15/15 tự kiểm phân hạng. Còn 262 đột biến chính ngoài mẫu. |
| Tự chạy mẫu đột biến | `python3 -B <db-a2.py> <wp2101-r3.md>` từ T, rc 0. `TONG 64 / 64 tren 326`, `TU KIEM 15 / 15`. Có đủ dòng `GIET` của cả ba đột biến đích `r2162a`. |
| Đối chứng bỏ lọc G6 | `GIT_INDEX_FILE`, `GIT_DIR`, `GIT_OBJECT_DIRECTORY`, `GIT_TRACE` làm đổi byte kho đối chứng, rc lần lượt 3, 4, 4 và 0. Cặp `GIT_DIR` + `GIT_WORK_TREE` giữ byte, rc 4. Với hai vế chấm của x22, cả năm cấu hình đều đỏ. |
| A3 | `not_run` trong lượt này. Theo ADR-0072, trọn bộ Linux, `scripts/tl.py --selftest` và CI Linux phải đo trên SHA ứng viên tương ứng sau approve. |

## CHỐT WINDOWS

1. **M3 bước 1.** Diff là mã bộ kiểm, nằm ngoài làn lưu trữ M8.
2. **M3 bước 2 khớp.** Các hunk sửa dòng có `os.name`, `subprocess`, `encoding=`, `os.sep`. Đặc tả khai `windows: required`. Gọi trực tiếp `_phan_loai_windows` trên B, T và byte đặc tả cho `required`. Dừng phân loại ở bước 2.
3. **M3(a), (b), (c).** Chưa có cặp native B/T cùng máy cho (a), do đó chưa có tập ID cho (b) và chưa có ca đỏ thuộc write set để chốt theo (c). Hồ sơ giao việc xác nhận chủ kho miễn phép đo Windows và CI Windows ở cấp kế hoạch. Trạng thái là **được miễn đo**, kết quả native là **chưa đo**. [Quyết định miễn](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511).
4. **Thẩm quyền cổng.** `_cham_m9` trả true vì diff chạm mã Python trong `ops/`. Hồ sơ giao cũng miễn full mutant audit và CI hậu merge ở cấp kế hoạch. Các miễn cần hiện diện đúng bước/cổng, neo H thực khi áp dụng, và ghi vào sổ M8. Blob đặc tả thiếu dòng kích hoạt ADR-0060 theo M10, nên dẫn M7 trong văn xuôi chưa tự chứng minh chế độ M10. Phân loại M3 ở đây được đo theo yêu cầu review. Cổng `kiem-merge` có bước K6/K7 riêng.

## NGOÀI RANH GIỚI

- #2133 có thể theo dõi giới hạn quan sát của x20 đối với thao tác thừa chỉ ghi vào fixture trước lần gọi thiếu bản giả. Cơ chế này nằm trong giới hạn đã công bố của x20.
- #2133 có thể theo dõi ca m14 với ngoại lệ có tên tương đối hoặc thiếu tên và trên các kiểu hệ tệp Windows khác nhau. Đo đối chiếu tên ngoại lệ với đầu ra `loi_go` nếu cần mở rộng phạm vi. **CHỜ ĐIỀU PHỐI ĐO**.

## GHI NHẬN

- Đã đọc dữ liệu `ISSUE-2101.md`, dùng quyết định phạm vi #2101 và quyết định miễn #2100 từ hồ sơ giao việc. Review chỉ đọc ba checkout. [Ranh giới nghiệm thu](https://github.com/ducthangho/tra-luat/issues/2101#issuecomment-8223552689).
- Write set dự kiến thuộc bộ kiểm, ngoài E4/E5. F01 là tác dụng phụ khi chạy bộ kiểm cần vá theo ranh giới (2). ADR-0067 QĐ2, QĐ4 và QĐ5 có các điều kiện riêng cho đóng băng, tự merge và cấp lease. Hồ sơ cục bộ chưa xác nhận phê duyệt `plan_hash` của Mission #1506, lease hay xét duyệt neo H thực. Review này xác nhận đúng băm được giao và kết quả kiểm ở T mẫu.
- Linux `6.18.44-fc-v5796`, Python `3.13.18`, Git `2.43.0`. Các ca chạy với `TMPDIR=$PWD/tmp` tính từ gốc sandbox. Khối `env -i` của A1 gốc đặt clone trong vùng tạm mặc định. Dung lượng sandbox cuối lượt khoảng 48 MB, dưới 1 GB. Cả ba checkout sạch.
- Bảng đối chiếu ở trên ghi đủ bốn lớp của lượt 2. Theo ADR-0069 Q5 và mã `kiem-verdict`, danh sách `doi_chieu` trong JSON chỉ nhận finding còn có trong `findings` của lượt ngay trước, tức F04. Lớp đóng của lượt 2 được ghi trong Markdown, với lớp mở lại xuất hiện trong `bang_lop` của JSON.

KET_LUAN: changes_requested
