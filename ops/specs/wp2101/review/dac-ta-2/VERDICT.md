verdict: changes_requested
reviewed_sha: 21553edaba655213762c5dd738615c04885205de
spec_sha256: 7b58bdcaca8de84e3ef58321309a4cee5ad16201ce7275d90b15f3b3a1e6acf8

# wp2101 r2 · Review đặc tả lượt 2

Reviewer độc lập OpenAI Codex, họ GPT. Đã kiểm commit HEAD của `cay-kho`, SHA-256 tệp và SHA-256 nội dung lấy trực tiếp từ commit. Cả ba khớp định danh được giao. B là `60404e6a4815962d81a3a197362996f137bd251d`. T mẫu là `81d5092501dd8a628edff7cf977fdadcd30b7803`, cha trực tiếp là B.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Lớp | Nhãn | Bằng chứng tự kiểm |
|---|---|---|---|
| F01 · P2 | `khoi-dong-khi-thieu-git` | **ĐÃ VÁ THẬT** | Tự chạy `ci1_mau_dang_ky_duong_va_am` bằng Python tuyệt đối và `PATH` chỉ có thư mục tạm, trên cả B và T đều rc 0. B chấp nhận kết quả `None` từ `shutil.which`. Lỗi ở B, G2 và A2 của đặc tả r2 cùng ghi đây là hành vi có sẵn được kiểm hồi quy. |
| F02 · P2 | `co-lap-moi-truong-git-bo-kiem` | **ĐÃ VÁ THẬT** | Tự chạy `x22_bien_git_thua_ke_khong_cham_kho_ngoai` và `r2162a_bien_moi_truong_doi_kho`, cả hai rc 0. T:37–38 lọc từ lúc nạp, trước các lời gọi Git thật. `x22` giữ byte của kho đối chứng qua năm bộ biến. `r2162a` vẫn đưa biến chủ ý qua `Kho.chay` và nhận đúng chốt K1. Đọc đối chứng có sẵn cho thấy bốn bộ làm đổi byte khi bỏ lọc, bộ `GIT_DIR` kèm `GIT_WORK_TREE` làm ca con đỏ dù byte giữ nguyên. |
| F03 · P3 | `khai-sai-lich-su-lop-ke-thua` | **ĐÃ VÁ THẬT** | Đối chiếu trực tiếp verdict nguồn wp2056 lượt 3 với r2:115 và chạy phép kiểm đếm từ hồ sơ Q5 nguồn. F02 là junction trong phép đếm của runtime, được xử lý ở wp2161 qua `dem_tep`. F07 là thẩm quyền đổi máy đo, được giải quyết bằng quyết định miễn đo được giao. F08 là mô tả điều kiện sao lưu clone, đã bỏ phát biểu tổng quát đó. Danh sách mười slug kế thừa khớp tập tính lại. |

## FINDING

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot`

Phạm vi đột biến khai đã đo ở `wp2101-r2.md:127` chưa khớp phạm vi ca chạm phần sửa ở A2 và G6. Tự ghép từng ca đích A2 với `DOT_BIEN` trên T cho **58** ID. `do-san/dot-bien.log` có **55** cặp ID/ca đích duy nhất, tất cả `GIET`, khớp chính xác tập ca đích của A2 **r1**. A2 r2 bổ sung `r2162a` để kiểm rằng lọc trên bộ kiểm vẫn giữ biến ca chủ ý đưa vào công cụ. Ba đột biến đích của ca này có trong T:3069–3071 và vắng trong log.

- `r2162_bo_kiem_moi_truong`
- `r2162_bo_namespace`
- `r2162_cam_ca_cau_hinh`

Vì vậy, người đọc có thể dùng con số 55/55 ở r2 để xác nhận nhầm rằng đã có đối chứng cho cả ba biến thể của chốt K1. Ca gốc `r2162a` trả 0, nhưng kết quả đó chỉ xác nhận đường mã nguyên bản. Số 271 còn lại trong tổng 326 là đúng và gồm cả ba ID trên. Quét hết tập A2 cho thấy đúng ba thiếu hụt này. `x20`, `x21` và `x22` có 0 đích trong `DOT_BIEN`; đối chứng bỏ lọc của `x22` được ghi riêng. 15/15 tự kiểm có dòng tổng riêng. A3 là tiêu chí sau approve. Không có bằng chứng đột biến nào bị xóa khỏi bộ kiểm hoặc sống sót.

**Cách vá theo lớp.** Sửa mục số đo để gọi đúng 55 ID là mẫu đã chọn, ghi rõ ba đột biến đích của `r2162a` thuộc phần chưa đo, và giữ tách biệt phép chạy ca gốc, đối chứng x22, tự kiểm và A3. Nếu muốn giữ tuyên bố đã đo hết nhóm A2 của r2, chạy riêng ba đột biến hiện có ở trên, ghi ID/ca/phân hạng theo SHA và tính lại tổng. **CHỜ ĐIỀU PHỐI ĐO** cho ba ID nếu chọn phương án này. Đây là sai lệch mô tả phạm vi số đo theo điều (3) của ranh giới nghiệm thu.

## BẢNG LỚP

| `class_slug` | Finding lượt này | Trạng thái | Số lần trước → sau |
|---|---|---|---:|
| `khoi-dong-khi-thieu-git` | — | Đóng | 1 → 1 |
| `co-lap-moi-truong-git-bo-kiem` | — | Đóng | 1 → 1 |
| `khai-sai-lich-su-lop-ke-thua` | — | Đóng | 1 → 1 |
| `nghiem-thu-khong-phu-tung-chot` | F04 | Mở P2 | 2 → 3 |

Tổng mở **0 P0, 0 P1, 1 P2, 0 P3**. Tỷ lệ đóng lớp của chuyển tiếp lượt 1 → 2 là **3/3** theo §12. Lớp của F04 chạm lần 3, cần mục sổ `xet_lai_cach_lam` mới neo lượt `dac_ta` 2 theo ADR-0069 Q4/Q6. Chưa có lớp chạm lần 5.

| Lớp nguồn wp2056 | Lần ở wp2056, gồm kế thừa | Vào wp2101 → sau lượt 2 |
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

Nguồn đếm là mục `hinh_dang_ke_thua` ở `wp2056-r4.md`, `wp2056/so-tach.yaml` và ba bản ghi Q5 của wp2056. Mỗi lượt không approve được tính một lần cho mỗi lớp có finding. Lượt này là lời gọi review thứ nhất trên r2 và revision thứ hai đã review của wp2101. Trần Q2 tương ứng là 2 lời gọi mỗi revision và 3 revision.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Cây đóng băng | A1 dựng T từ B và bản vá, ra đúng cây T. Dùng B làm ứng viên cho dòng `A1 DO`. Cả hai blob/mode khớp bảng. `diff --numstat` và `diff --check` khớp log. |
| Lỗi ở B và G1 | B có `go_clone`, `xoa_chi_doc`, đổi tên chờ và chốt wp2167 trong blob runtime chung. Khi mã hóa trực tiếp chuỗi `GH_GIA` của B bằng cp1252 hoặc cp1258, cả hai báo `UnicodeEncodeError`. `Kho.__init__` ghi chuỗi này bằng encoding mặc định. `m16` ở B dùng `write_text`. T:1866 ghi LF bằng bytes. T:3272–3273 chạy lại khi UTF-8 tắt trên Windows và T:291–292 bỏ `PYTHONUTF8` ở tiến trình `Kho.chay`. z01 và ca nạp tại chỗ dùng tiến trình của bộ kiểm. `dat_gio` T:1111–1137 dùng `follow_symlinks=False` nếu hỗ trợ, từ chối symlink nếu thiếu hỗ trợ và dùng `utime` thường cho mục thường. `l02` cũng ghi stub LF, đọc nhật ký UTF-8. `l02` và `m16` rc 0. |
| G2 · định tuyến executable và Git vắng mặt | T:39 ghim Git tìm được, B và T vẫn khởi động được khi thiếu Git như đối chứng `ci1`. Các lệnh của runtime dùng argv danh sách. T:151–181 chạy stub tuyệt đối qua Python trong cả đường `runpy` và `chen`. Git giả đợi Git thật trên Windows, POSIX dùng `execv`. T:295–296 ném `RuntimeError` cho mã 97. `z01` dùng `PopenGhim`, loại Git khỏi PATH trong ca và đạt. |
| G3 · mất bản giả | T:2296–2336 lập đủ tám tổ hợp tên, lần chạy trước và `chen`. Tự kiểm đường lạ bằng đầu ra của tên trần và đường dẫn tuyệt đối. Linux kiểm bốn dấu rồi xóa, sau đó đòi đúng thông điệp, số biên nhận giữ nguyên và dấu vắng. Nhánh Windows dùng bản sao `hostname.exe` và kiểm hai vế sau khi mất stub như giới hạn đã khai. `x20` rc 0 trên Linux. |
| G4 · phân hạng symlink | T:1102–1108, 1357, 1831, 2017–2018 và 3263–3270. Helper là nơi duy nhất gọi `.symlink_to(`, gọi sau mock WinDLL của `m14e`, trước bước tiêm `os.symlink` của `m18b`. `x21` kiểm 1314 → rc 5 và lỗi 5 → rc 4 qua CLI từng ca và `main([])` rút gọn. Lượt rút gọn kiểm `CA: 1/2 dat`, `TONG: DO` và rc 1. Các ca `m12b`, `m14e`, `m18b`, `x21` đều rc 0. Cả ba đột biến đích `m18b` có `GIET`. |
| G5 · chẩn đoán gỡ và phục hồi | T:1627–1678 bọc `shutil.rmtree`, đọc `winerror` từ ngoại lệ, chuẩn hóa đường dẫn thật với `strict=True` và so tiền tố `.git/objects/`, kiểu tệp thường và bit ghi từ `lstat`. Ghi đè `loi_go` bằng UTF-8 rồi ném lại. Ca đòi biên nhận, phục hồi khớp từng byte và đủ tên manifest trước khi chấm rc, trạng thái, đường dẫn clone và lỗi gỡ. `m14` rc 0. `diff_loc_xoa` và `goi_bo_ignored` đều `GIET`. |
| G6 · đích Git được cách ly | T:37–38 lọc tiền tố `GIT_` trước khi dựng fixture. Đã lần cả `g`, `g_ok`, `PopenGhim`, `Kho.chay`/stub, con D5 và con `--mot-ca`. `ENV_GIT` và biến mô phỏng của ca ghép sau khi lọc. `x22` và `r2162a` tự chạy đều rc 0. Đối chứng trong `doi-chung-x22.log` phân biệt đúng cả năm bộ biến. |
| Các ca wp2167 | Cả chín ID giữ nguyên. `r2162b` vào thẳng `Kho.chay`, tám ca còn lại qua `chay_may` trực tiếp hoặc qua helper `_dung_2162`/`_cham_2162`, cuối cùng vào `CHAY_MA`. Lệnh dựng repo dùng `g` đã lọc môi trường. `r2162d` kiểm cả lượt khô và áp dụng, cùng việc clone sau còn tồn tại. Tự chạy cả chín ID trên T, đều rc 0. |
| Giới hạn đã biết | `m16` sửa thân ca. `m14f` và `m18g` hưởng hạ tầng chung, không có hunk riêng. Cả ba ca đạt trên Linux. Hồ sơ giao kèm thiếu nhật ký gốc Windows của wp2167 để đối chiếu ba ID đỏ ghi ở dòng 64. Đọc lại log gốc theo máy, SHA và ID nếu cần xác lập lịch sử bản địa. **CHỜ ĐIỀU PHỐI ĐO** nếu cần xác nhận ngoài hồ sơ hiện có. |
| Giữ đủ bảng và phạm vi số đo | Nạp hai module bằng `runpy.run_path`, không gọi `main`. CA giữ cả thứ tự tương đối của 114 ID cũ và thêm đúng x20, x21, x22. `DOT_BIEN` và `TU_KIEM` giống từng mục. Mọi đích có đăng ký, không trùng ID. Đã đối chiếu 55 dòng `GIET` với bảng và toàn bộ các ca đích A2, thấy sai lệch nêu ở F04. |
| Lớp và thẩm quyền | So hunk diff r1/r2 từ hai blob với `r1-r2.diff`, khớp. Đếm lại lớp từ dữ liệu nguồn và đọc riêng F02, F07, F08 của wp2056. Gọi classifier M3 trên B..T thật, ra `required`. |

## BẢNG ĐO

| Phép | Kết quả |
|---|---|
| Neo đặc tả và bản vá | HEAD và băm đặc tả khớp đầu verdict. SHA-256 bản vá `d417fe0a0f939ff0ba5fad6e63181b59d0a1e809c6f3b0d5eab1cb5653a68255`. |
| A1 T | `bash a1.sh <cay-T> <B> <T> <bản vá>` với các đường dẫn tuyệt đối, rc 0, `A1 DAT d660de4885e1b67403fa2fea0b09c0b60e70d4f1`. Runtime vẫn là blob `68743b33ec63eb858b1a2610f399cd0a042ebba1`, bộ kiểm đổi từ `299bdca430d9e87dd24393f1c5b7aca1bc40ab47` sang `e53a335949c33b9b9ce9affa4220be1a0b085d39`, mode đều `100644`. |
| A1 đối chứng B | `bash a1.sh <cay-B> <B> <B> <bản vá>`, rc 0 và dòng `A1 DO: T co cay 68163490f134bb6148801a5ebf30a27cc671e7f2, dung ra d660de4885e1b67403fa2fea0b09c0b60e70d4f1`. Hợp đồng A1 dùng dòng kết quả để xác định đối chứng âm. |
| A2 · T | Chạy song song `python3 -B ops/don_rac_test.py --mot-ca <ID>`. Rc 0 cho `n01_so_tap_ten_va_sha`, `l02_workflow_mac_dinh_chay_kho`, `m12b_symlink_ra_ngoai`, `m14_sao_luu_phuc_hoi_du`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m16_thu_muc_thuong`, `m18b_loi_doi_ten_va_khoi_phuc`, `x20_lenh_gia_mat_thi_dung`, `x21_khong_do_duoc_khong_phai_dat`, `x22_bien_git_thua_ke_khong_cham_kho_ngoai`, `r2162a_bien_moi_truong_doi_kho`, `z01_guong_lech_thi_do_lai`. |
| T · ca bổ sung | Cùng lệnh từng ca song song, rc 0 cho `r2162d_git_doc_dung_thu_muc`, `m14f_chi_clone_di_qua_go_clone`, `m18g_thuong_khong_cho_va_nhanh_wt_cho` và bảy ca wp2167 còn lại `r2162b/c/e/f/g/h/i`. |
| A2 · kiểm rẻ | `ci1_mau_dang_ky_duong_va_am` rc 0 trên B và T với Python tuyệt đối, PATH không có Git. Ruff 0.17.8 đúng pin CI, `--no-cache --select F` đạt. `git diff --check B T` rc 0. |
| Kích thước và write set | `git diff --numstat B T` đúng một tệp `ops/don_rac_test.py`, +201/−23. Dưới 6 tệp/450 dòng thêm của ADR-0053 và dưới cả trần dự phòng 3 tệp/300 dòng thêm. Kiểm OID ADR-0053 bằng blob tại land, vắng tại cha thứ nhất và hiện diện trên first-parent của `origin/master` cục bộ. |
| Ca và đột biến từ điều phối | `ca.log` báo tổng 117/117 ca, 326 mục đột biến. `dot-bien.log` có 55/55 dòng `GIET` trên mẫu 326, phân bố 37 z01, 6 m14e, 3 l02, 3 m18b, 2 n01, 2 m14, 1 m12b và 1 m16. Tổng tự kiểm 15/15. Còn 271 đột biến chính ngoài mẫu đã chạy. |
| Đối chứng G6 từ điều phối | Khi bỏ lọc, `GIT_INDEX_FILE`, `GIT_DIR`, `GIT_OBJECT_DIRECTORY` và `GIT_TRACE` đều làm kho đổi byte, với rc lần lượt là 3, 4, 4 và 0. Cặp `GIT_DIR` + `GIT_WORK_TREE` giữ byte, rc 4. `x22` chấm cả byte và rc, nên cả năm cấu hình đối chứng đều đỏ theo một trong hai vế. |
| A3 | Chưa chạy trong lượt này theo thứ tự ADR-0072. Trọn bộ, `scripts/tl.py --selftest` và CI Linux đi với SHA ứng viên thực được approve. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp. Diff B..T thay mã bộ kiểm, nên không thuộc làn lưu trữ M8.
2. M3 bước 2 khớp tại các dòng sửa có `os.name`, `subprocess` và `encoding=`, đồng thời đặc tả khai `windows: required`. Kết luận **required**, đúng kết quả gọi trực tiếp `_phan_loai_windows`. Dừng ở bước 2.
3. M3(a) chưa có hai lượt native cùng máy cho B/T. Vì thế M3(b) chưa có tập ID đỏ để đối chiếu và M3(c) chưa có kết quả ca đỏ trong write set để chủ kho quyết. Trạng thái kế hoạch là **được miễn đo**, chưa có kết quả xanh Windows. Xác nhận miễn đo Windows và Windows CI theo dữ liệu giao việc, dẫn tại quyết định chủ kho #2100, comment 8148417511.
4. M9 xếp `full_mutant_audit` vào diện bắt buộc do diff chạm `ops/*.py`. Quyết định được giao cũng miễn audit này và CI hậu merge ở cấp kế hoạch. Tại H thực, ghi lại miễn đúng neo và đúng cổng hoặc bước, gồm K6/K7 khi áp dụng, cùng sổ M8. Review offline chưa có comment chủ kho neo H thực. M3 được dùng để phân loại theo yêu cầu review. Đặc tả hiện thiếu dòng kích hoạt M10, nên không dựa vào lời dẫn M7 để khẳng định cả ADR-0060 đã được kích hoạt bằng băm. Mã K6/K7 vẫn được gọi trong `kiem-merge` hiện tại.

## NGOÀI RANH GIỚI

- #2133 có thể theo dõi các lỗi gỡ có tên tệp tương đối hoặc không có tên, và bố trí đường dẫn junction hoặc hệ tệp Windows khác NTFS. Nếu cần phân loại native, đo lại đúng đường dẫn ngoại lệ và đầu ra `loi_go` của `m14`. **CHỜ ĐIỀU PHỐI ĐO**.
- #2133 có thể theo dõi việc x20 quan sát một thao tác thừa chỉ ghi trong fixture trước lần gọi thiếu stub. Chủ kho đã chấp nhận giới hạn của x20, nên trường hợp này không mở lại lớp phân giải executable ở lượt này.
- Nếu cần kiểm chứng native sau đợt miễn, xem riêng `m14f`, `m18g` và tài khoản thiếu quyền symlink. Kết quả Linux và mock của `x21` đã được ghi ở trên.

## GHI NHẬN

- Đã đọc ranh giới do chủ kho duyệt và dùng ISSUE-2101.md làm dữ liệu nguồn. Review giới hạn ở đặc tả và bản vá đóng băng. Quyết định của chủ kho và lịch sử nguồn được đọc từ hồ sơ giao, không tra mạng.
- Write set là bộ kiểm, ngoài E4/E5 theo phạm vi được giao. ADR-0067 QĐ2 cho phép người soạn đóng băng sau review độc lập approve nếu có phê duyệt `plan_hash` của Mission. Hồ sơ hiện tại chưa đủ để tự xác nhận điều kiện đó. Cổng cấp lease vẫn kiểm người có thẩm quyền. Review này không phải giấy cấp lease, audit ủy quyền hay duyệt merge neo H.
- Linux `6.18.44-fc-v5796`, Python `3.13.18`, Git `2.43.0`. Đã đặt `TMPDIR` ở `tmp` của sandbox cho các ca. Khối `env -i` của A1 gốc bỏ biến này và dùng thư mục tạm mặc định cho các clone dùng một lần. Dung lượng kiểm được khoảng 57 MB kể cả ba checkout và `tmp`, dưới 1 GB. Cả ba checkout sạch.

KET_LUAN: changes_requested
