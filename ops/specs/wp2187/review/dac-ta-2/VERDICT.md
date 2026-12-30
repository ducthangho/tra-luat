verdict: approve
reviewed_sha: 7a438cdbb60ad3b235d1cc3694884301f6d6f116
spec_sha256: 711edf085f6d1f31b34f5720ad230753c4bea059bbec80274a0bfe9e54f0089e

# wp2187 r2 — Review đặc tả lượt 2

HEAD của `cay-kho` đúng commit được giao. SHA-256 của tệp trong checkout và của byte lưu tại commit đều khớp. B là `60404e6a4815962d81a3a197362996f137bd251d`, cũng là cha duy nhất của T mẫu `356f859a9515f7f5ef5d27def2f47af557630c7e`. Blob của bản vá ở hai commit đặc tả đều là `21363c1e2fe2d883747cc7353e61184d2b9eaa8f`. Các log ca và đột biến do điều phối cung cấp áp cho cùng T.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng |
|---|---|---|
| F01 · P2 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | r2 dòng 50 bỏ lời khai `GIT_OBJECT_DIRECTORY` làm đổi kho đối chứng. Dòng 133 ghi giữ nguyên, mã 4 khi bỏ lọc và giữ nguyên, mã 0 khi giữ lọc. Đã so cả chín dòng với `doi-chung-x22.log`, mỗi ô khớp cả ba lượt. Mã đo tạo fixture mới cho từng lần chạy ở cả hai vế. `x22` trên T tự chạy lại rc 0, và T:2360–2363 kiểm cả byte lẫn rc. |

## FINDING

F01 của lượt 1 đã đóng. Tổng mở là **0 P0, 0 P1, 0 P2, 0 P3** trong ranh giới nghiệm thu.

## BẢNG LỚP

| Lớp | Lượt xuất hiện ở wp2101 khi tách | Vào wp2187 → hết lượt 2 | Trạng thái lượt 2 |
|---|---:|---:|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 | 2 → 2 | — |
| `phan-giai-lenh-gia` | 2 | 2 → 2 | — |
| `nghiem-thu-khong-phu-tung-chot` | 3 | 2 → 3 | F01 đóng |
| `xoa-tac-dong-dich-lien-ket` | 2 | 2 → 2 | — |
| `nhan-dang-loi-windows-m14` | 2 | 2 → 2 | — |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 | 2 → 2 | — |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 | 2 → 2 | — |
| `chay-kho-khong-co-bien-ghi-ro` | 2 | 2 → 2 | — |
| `neo-commit-bi-xoa-cung-clone` | 2 | 2 → 2 | — |
| `pham-vi-chot-giu-thu-muc` | 2 | 2 → 2 | — |
| `co-lap-moi-truong-git-bo-kiem` | 2 | 2 → 2 | — |
| `khoi-dong-khi-thieu-git` | 1 | 0 → 0 | — |
| `khai-sai-lich-su-lop-ke-thua` | 1 | 0 → 0 | — |
| `mo-rong-pham-vi-khi-thu-hep` | 1 | 0 → 0 | Biểu hiện cuối của wp2101 đã được xử lý trong phạm vi mới nêu ở G6. |

Đếm lại từ mười lớp mang vào wp2101 theo `wp2101-r1.md` và bốn JSON verdict của wp2101. `wp2101/so-tach.yaml` chuyển phần việc r4 sang #2187 theo Q3.2, gồm m14f và m18g. Q3.2 chuyển đúng 11 lớp với hai lần mỗi lớp. F01 ở wp2187 lượt 1 nâng lớp lên lần 3, có sổ `wp2187/so-xet-lai-1.yaml` ghi việc đổi cách đo. Lượt 2 đóng lớp, giữ số đếm 3 theo Q4. Không có lần xuất hiện mới hay lớp chạm lần 5. Hai revision đã review và mỗi revision có một lời gọi, trong trần Q2.

## BẢNG SĂN

Tham chiếu B/T trong bảng chỉ dòng của `ops/don_rac_test.py` ở checkout tương ứng. Hai blob `ops/don_rac.py` giống nhau. B đã có các merge #2164, #2174 và #2171 chứa lần lượt phần gỡ clone, đổi tên chờ và chốt kho.

| Hướng | Bằng chứng và đối chiếu |
|---|---|
| G1 · Bảng mã và dòng mẫu | B ghi stub bằng bảng mã mặc định. Chuỗi `GH_GIA` của B cho `UnicodeEncodeError` ở U+1ECD với cả cp1252 và cp1258. T:3284–3286 tự gọi lại bằng `PYTHONUTF8=1` khi cần. T:292–297 bỏ biến này ở tiến trình công cụ trên Windows. `z01` và các ca nạp mã tại chỗ dùng tiến trình bộ kiểm. T:1869 cố định LF cho m16, T:1020,1027 cố định LF cho stub shell và đọc UTF-8 tại l02. Hai ca đạt. |
| G1 · Đặt giờ fixture | B truyền trực tiếp `follow_symlinks=False` trong hai helper. T:1114–1140 dùng cờ khi nền hỗ trợ, dừng với symlink khi thiếu hỗ trợ, đặt giờ bình thường cho tệp và thư mục. Các ca m12b, m14, m16, m18b và r2162d đã chạy qua hạ tầng liên quan trên Linux. |
| G2 · Ghim lệnh và hạ tầng Git vắng | B dựa vào shebang cho hai bản giả và dùng `execv` trong Git giả. T:157–184 và 275–299 gọi stub tuyệt đối qua Python ở nhánh chạy thẳng và nhánh `chen`. `os.path.isfile` kiểm stub trước Popen, thiếu stub thì báo fd 2, thoát 97 và `Kho.chay` ném `RuntimeError`. Windows chờ Git thật qua `subprocess.run`. T:200–208 và 2752–2754 ghim Git thật với `ENV_GIT` và cấm gh trần trong z01. GIT_THAT giữ `None` khi thiếu Git. z01 đạt trên T, ci1 đạt trên B lẫn T với PATH không có Git. |
| G3 · Mất từng stub và chốt phát hiện fallback | T:2302–2341 có đủ tám tổ hợp tên, lần gọi trước khi xóa và có/không `chen`. Tiến trình dò xác nhận lệnh trần có cùng đầu ra như lệnh lạ tuyệt đối. Linux đòi bốn dòng dấu rồi xóa dấu. Khi mất stub, ca chấm thông báo, số biên nhận và dấu trên Linux. Windows dùng `hostname.exe` và chấm hai điều đầu như giới hạn đã khai. x20 đạt trên Linux. |
| G4 · Symlink và phân hạng | T:1105–1111 tập trung `.symlink_to(`, được gọi tại m12b, tại m14e sau mock WinDLL và tại m18b trước khi tiêm `os.symlink`. T:3271–3310 trả 5 với 1314, trả 4 với ngoại lệ vô can khác, đếm riêng rc 0 và trả 1 nếu tổng đỏ. x21 mô phỏng cả 1314 và 5, qua đường `--mot-ca` và `main([])` với bộ rút gọn. Ba ca symlink và x21 tự chạy đều đạt. |
| G5 · Ngoại lệ bước gỡ và phục hồi | B chưa có bọc `rmtree` ở m14. T:1630–1648 đọc `winerror` ngay lúc bắt, chuẩn hóa đường dẫn thật và dùng `lstat` kiểm tệp thường chỉ đọc dưới `.git/objects` của clone, mặc định `chỗ khác`, ghi đè dấu rồi ném lại. T:1662–1681 chấm biên nhận, byte phục hồi và manifest trước rc, trạng thái và clone còn hay mất. m14 đạt, `diff_loc_xoa` và `goi_bo_ignored` đều GIET trong log. |
| G6 · Đường gọi Git và biến mô phỏng | T:39–41 lọc tên không phân biệt hoa thường trước lời gọi Git và trước khi dựng MA. Đã lần `g`, `g_ok`, `PopenGhim`, `Kho.chay` → `GIT_GIA`, D5 và `chay_con`. `ENV_GIT` và `env_them` ghép sau để r2162a còn tiêm biến đến K1, h9 còn tiêm CAS/lỗi push, n01 còn đổi đầu ra ref. Các đích fixture ở vùng tạm, kể cả repo CAS do ca đặt. n01, n07b, h9, r2162a, c22 và x22 tự chạy đều đạt. |
| G6 · Hai chốt x22, nhóm đích mã | T:2346–2366 chấm byte và rc cho chín cấu hình. `GIT_TRACE` khi bỏ lọc đổi byte nhưng rc 0. Các cấu hình giữ byte nhưng rc khác 0 gồm `GIT_DIR + GIT_WORK_TREE`, `GIT_OBJECT_DIRECTORY`, `PUSH_LOI`, `LS_DOI`, `LS_THEM`. Năm tên lọc khớp MA/GOC_MA/BIEN_MA. T:3234–3268 truyền chủ ý biến đích cho tiến trình `--mot-ca` và giữ đúng giới hạn đã khai. Dòng 140 của đặc tả nói về mã thoát của cả x22. Tiến trình so bảng trả 1 khi hai bảng khác nhau, `bang()` đổi chứng cứ này thành rc 3 ở cấp ca. Log đối chứng mới chứa chín cấu hình Git/mô phỏng. Phần biến đích có kết quả ghi ở verdict lượt 1 và đường mã 2364–2366, 3271–3280. |
| G7 · m14f và m18g | Diff wp2101 r4 → wp2187 chỉ thêm hai thay đổi hành vi và đổi tên packet trong chú thích. T:1793–1804 giữ giả lập trên c1 và dùng rmtree, xoa_chi_doc, dem_tep thật cho c2. T:2221 dùng `bo.as_posix()` để thay đường dẫn do Git in. m14f, m16 và m18g đạt trên Linux. Số lịch sử Windows là phép đo với hạ tầng khác như r2 đã khai. |
| Đăng ký ca, đột biến và wp2167 | Nạp bảng qua `runpy.run_path`. CA có 114 → 117 ID, giữ thứ tự toàn bộ ID cũ, thêm x20, x22, x21. `DOT_BIEN` và `TU_KIEM` giống từng mục, không trùng ID, mọi đích còn đăng ký. Chín thân ca r2162 trùng AST. r2162b đi thẳng qua `Kho.chay`, các ca còn lại qua `chay_may` trực tiếp hoặc qua helper. r2162d chạy khô và áp dụng, giữ clone thứ hai. Cả chín ca tự chạy đều đạt. |
| Giới hạn của cổng đột biến | T:3234–3268 có đúng năm đích và luôn chạy chính bộ kiểm làm entry point, nên bảng này không đột biến thân x20/x22. `db-a2.py --dem` trích 17 ca và 65 đột biến. Đã so từng cặp ID/ca đích với 65 dòng GIET, cùng 15/15 tự kiểm trong log. |
| Nội dung, sổ tách và luật merge | A1 đo lại cây, mode và phạm vi diff. `wp2101/so-tach.yaml`, `ISSUE-2187.md` và diff kế nhiệm khớp phạm vi G1–G7. Bộ phân loại cục bộ trả M3 `required` và M9 `true`. M10 xác định luật merge từ dòng khai trong blob đặc tả, xem chốt dưới. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| Băm bản vá | `5ce53769a5815e156b5b1ce82455332dc3dbc70007cd1868499a05c2ad824edc` được A1 kiểm trước khi áp. |
| A1, T | `bash a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn cây và bản vá tuyệt đối. Rc 0, `A1 DAT b0a6232f02a1959faa47d1189ec99b7054f90649`. Cùng cây, cùng hai mode `100644` và đúng hai blob theo đặc tả. |
| A1, B đối chứng âm | `bash a1.sh <cay-B> <B> <B> <bản vá>`, rc 0, `A1 DO: T co cay 68163490f134bb6148801a5ebf30a27cc671e7f2, dung ra b0a6232f02a1959faa47d1189ec99b7054f90649`. A1 đọc trạng thái từ dòng kết quả. |
| A2, T | Song song tối đa bốn tiến trình, rc 0 cho n01, l02, m12b, m14, m14e, m14f, m16, m18b, m18g, x20, x21, x22, h9, n07b, r2162a và z01. Ca ci1 chạy riêng bằng Python tuyệt đối với `PATH=/khong-co`, rc 0 trên T và trên B. Kết quả A2 **17/17**. |
| Ca bổ sung, T | `r2162d_git_doc_dung_thu_muc` chạy trong đợt A2, rc 0. Sau đó chạy thêm r2162b/c/e/f/g/h/i và c22, đều rc 0. |
| Kiểm rẻ và kích thước | `git diff --check B T` rc 0, Ruff 0.17.8 đúng bản CI ghim, `--no-cache --select F` sạch. `git diff --numstat B T` là một tệp +216/−25. OID ADR-0053 có tệp tại land và thiếu ở cha, có trên first-parent `origin/master` cục bộ trong clone đầy đủ. Không fetch ở lượt offline. Kích thước dưới cả trần mới 6 tệp/450 dòng thêm và trần dự phòng 3 tệp/300 dòng thêm. |
| Ca, đột biến và tự kiểm do điều phối đo | `ca.log` ghi 117/117 ca và 326 đột biến đăng ký. `dot-bien.log` ghi 65/65 đột biến đích A2 GIET và 15/15 tự kiểm. n07b, x20, x21, x22 có 0 đột biến đích. Còn 261 đột biến ngoài mẫu. |
| Đối chứng x22 do điều phối đo | So chín dòng đặc tả với log, cả hai vế mỗi cấu hình và ba lượt một vế đều khớp. `GIT_INDEX_FILE`, `GIT_DIR`, `GIT_TRACE` và CAS đổi byte khi bỏ vế lọc tương ứng. Giữ lọc thì cả chín cấu hình giữ byte và ca con trả 0. |
| A3 | `not_run` trong lượt review này cho toàn bộ phép kiểm A3, gồm lượt tổng Linux với 326 đột biến, `scripts/tl.py --selftest` và CI Linux PR. ADR-0072 đặt A3 sau approve. |

## CHỐT WINDOWS

1. **M3 bước 1.** Diff bộ kiểm thuộc làn thường.
2. **M3 bước 2.** Diff Python thêm/sửa các dòng chứa `os.name`, `subprocess`, `encoding=` và `os.sep`. YAML đặc tả cũng khai `windows: required`. Bộ phân loại trả `required`, dừng ở bước 2.
3. **M3(a) → (b) → (c).** Thiếu cặp đo native B/T của packet, nên (a) chưa đo, (b) chưa có hai tập ID đỏ để so, (c) chưa có ca đỏ trong write set để quyết. Chốt **required, được miễn đo ở kế hoạch, kết quả native chưa đo**. Số lịch sử m14f/m16/m18g (3 → 0) là báo cáo của wp2167 với bản sửa riêng và stub khác. [Quyết định miễn cấp kế hoạch](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511)
4. **M9 và M10.** M9 nhận diff Python trong `ops/`. Kế hoạch miễn CI Windows, `full_mutant_audit` và CI hậu merge. Blob r2 thiếu dòng khai `dieu_kien_merge: ADR-0060@<oid>` nên M10 dẫn về luật cũ cho hiệu lực merge. Cổng cục bộ vẫn có K6/K7. Lời miễn cần neo theo cổng/thủ tục áp dụng tại H thực. Lượt tổng nội bộ Linux ở A3 có yêu cầu riêng với SHA ứng viên.

## NGOÀI RANH GIỚI

- #2133 · Có thể mở rộng x20 để ghi dấu gọi lệnh lạ trên Windows hoặc quan sát ghi chỉ trong fixture trước lúc gặp stub thiếu. Hai chốt Windows hiện có khớp giới hạn đã khai.
- #2133 · Khi cần mở rộng chẩn đoán m14 trên native Windows, thu `filename`, `winerror` và `loi_go` nếu `rmtree` trả tên tương đối hoặc thiếu tên. **CHỜ ĐIỀU PHỐI ĐO**.

## GHI NHẬN

- `ISSUE-2187.md` là dữ liệu về phạm vi chủ kho duyệt. Write set của ứng viên chỉ là bộ kiểm, nằm ngoài E4/E5. ADR-0067 QĐ2 cho phép người soạn đóng băng sau review độc lập nếu có căn cứ điều kiện Mission đã được duyệt `plan_hash` và không thuộc E3/E4/E5. QĐ4 và QĐ5 cùng bảng chuyển tiếp chi phối audit, merge và cấp lease. `ops/lease_publish.py` ở cây hiện tại còn kiểm `granted_by`. Đọc dòng 113 của đặc tả trong bối cảnh mốc cấp lease/merge và chốt thực tế. Hồ sơ giao lượt này xác lập phép miễn cấp kế hoạch, chưa xác lập comment `plan_hash`, lease hay audit neo H. Kết luận này áp cho đặc tả.
- Đặt `TMPDIR=$PWD/tmp` tại gốc sandbox. `a1.sh` dùng `env -i` và tự đặt vị trí clone ở thư mục tạm mặc định của hệ thống. Sandbox khoảng 48 MB. Ba checkout sạch. Dùng Python 3.13.18 và Git 2.43.0.

KET_LUAN: approve
