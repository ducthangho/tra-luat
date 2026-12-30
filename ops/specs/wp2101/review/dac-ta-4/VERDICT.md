verdict: changes_requested
reviewed_sha: 1f990bf9b09cf71bd6c7e94fb4805a0d8ec65fe4
spec_sha256: fee367ce092b63a2bb25613962535b208af4d21ef2032441d9062daf4e784cef

# wp2101 r4 · Review đặc tả lượt 4

HEAD của `cay-kho` khớp commit được giao. SHA-256 của tệp và của blob lấy trực tiếp từ commit đều khớp. B là `60404e6a4815962d81a3a197362996f137bd251d`. T mẫu là `65805a1f41e13868ee4f44c1d05b9577ca920532`, có cha trực tiếp là B.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding hoặc lớp từ bảng lượt 3 | Đối chiếu lượt 4 | Bằng chứng |
|---|---|---|
| F01 · `co-lap-moi-truong-git-bo-kiem` | **ĐÃ VÁ THẬT** | Tự chạy `x22`, `n07b`, `h9` và `r2162a` trên T, cả bốn rc 0. T:39–41 lọc toàn bộ `DON_RAC_TEST_*` trước khi tạo fixture. T:292–293 ghép `env_them` của từng ca sau lọc. Trong `doi-chung-x22.log`, CAS làm đổi byte kho đối chứng và ca con trả 3 khi bỏ vế này, còn giữ bộ lọc thì kho giữ nguyên và ca con trả 0. Ba nút mô phỏng còn lại cũng bị phát hiện khi bỏ vế. Ca `h9` vẫn chạy CAS chủ ý ở kho tạm. |
| `khoi-dong-khi-thieu-git` | Vẫn đóng | Tự chạy `ci1` bằng Python tuyệt đối với `PATH=/khong-co`, B và T đều rc 0. Đặc tả ghi đúng đây là kiểm hồi quy. |
| `khai-sai-lich-su-lop-ke-thua` | Vẫn đóng | So đặc tả với verdict wp2056 lượt 3, sổ tách, ba JSON nguồn và danh sách lớp đi vào wp2056. Đủ mười lớp từ hai lần trở lên. Mục lịch sử vẫn ghi riêng F02, F07 và F08 của wp2056. |
| `nghiem-thu-khong-phu-tung-chot` | Vẫn đóng | Chương trình có sẵn `db-a2.py` trích đúng 15 ID từ A2 r4 và lọc được 60 đột biến. Ba đột biến đích `r2162a` có trong log điều phối và đều `GIET`. Xem bảng đo cho lần chạy độc lập. |

## FINDING

### F01 · P2 · `mo-rong-pham-vi-khi-thu-hep`

Đặc tả r4:35 và `wp2101/so-thu-hep.yaml` khai không thêm mục tiêu theo ADR-0069 Q3 mục 1. r4 thực sự bỏ G7 và trả hai thân ca `m14f`, `m18g` về B. Tuy nhiên r3:15,58 chỉ cam kết cô lập biến Git thừa kế đối với kho ngoài. r4:15,50,60,66 bổ sung một điều kiện đạt độc lập cho lượt đầy đủ là các biến thừa kế không được đổi tệp đang kiểm. Ngoài ra, r4 buộc các nút mô phỏng làm lệch kết quả đọc hoặc trả lỗi giả phải bị vô hiệu hóa cả khi kho đối chứng giữ nguyên byte.

**Bố trí và hậu quả.** Đối chứng có sẵn bỏ riêng vế lọc biến trỏ mã. Cả chín lượt kiểm kho vẫn trả 0 và giữ nguyên byte, nhưng phép so `MA` với `GOC_MA` trả 1 và `x22` đỏ. T:39–46 và T:2361–2363 thực thi điều kiện bổ sung cho cả năm đích `don_rac`, `packet_loop`, `ci`, `wf`, `ps1`. Đối chứng bỏ vế mô phỏng cho thấy `PUSH_LOI`, `LS_DOI`, `LS_THEM` cũng làm ca con đỏ trong khi byte kho giữ nguyên. CAS là phần vá finding về tác dụng ghi của lượt 3 và đã được xác nhận đóng. Chấp nhận lời khai ở r4 sẽ cho qua revision thứ tư với tiêu chí nghiệm thu mới. Đây là lời khai sai về phạm vi theo điều (3) của ranh giới nghiệm thu.

**Quét theo lớp và cách xử lý.** So `objective`, toàn bộ G1–G7, A1–A3, mục loại trừ và sổ với r3. G1–G5 giữ mục đích. G7 được bỏ đúng. Phần mở rộng nằm ở G6 và các điều kiện chấm bổ sung của `x22`. Bản ghi sổ trỏ đúng SHA và băm r3, nhưng câu xác nhận phạm vi chưa phản ánh phần chấm thêm. Cùng quyết định thu hẹp, r4:46 vẫn chỉ dẫn ra revision mới khi blob hoặc mode nền lệch, trong khi r4 mục `luat_dung` và Q3 quy định r4 là revision cuối. Xử lý theo Q3 mục 2 nếu cần giữ các mục tiêu bổ sung hoặc thay nội dung đã đóng băng. Đưa chúng vào phạm vi được phê duyệt của packet kế nhiệm và thống nhất đường xử lý lệch nền giữa đặc tả, bản vá, A2 và sổ. Xác định phạm vi bằng diff tài liệu và đối chứng đã có.

## BẢNG LỚP

| `class_slug` | Finding lượt này | Trạng thái | Số lần trước → sau |
|---|---|---|---:|
| `khoi-dong-khi-thieu-git` | — | Đóng | 1 → 1 |
| `co-lap-moi-truong-git-bo-kiem` | — | Đóng | 2 → 2 |
| `khai-sai-lich-su-lop-ke-thua` | — | Đóng | 1 → 1 |
| `nghiem-thu-khong-phu-tung-chot` | — | Đóng | 3 → 3 |
| `mo-rong-pham-vi-khi-thu-hep` | F01 | Mở P2 | 0 → 1 |

Tổng mở **0 P0, 0 P1, 1 P2, 0 P3**. Lượt này đóng **1/1** lớp mở từ lượt 3 và có một lớp mới. F01 lượt này có lớp khác F01 lượt 3. Lần 3 của lớp nghiệm thu có sổ `wp2101/so-xet-lai-1.yaml` neo `dac_ta` lượt 2. Không có lớp mới chạm lần 3 hay lần 5. Đây là lời gọi đầu tiên có trong hồ sơ trên r4.

| Lớp đi từ wp2056 | Số lần tại wp2056, gồm kế thừa | Khi vào wp2101 → sau lượt 4 |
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

Cách đếm theo Q4 là một lần mỗi lớp có finding trong một verdict khác `approve`. Cộng hai lần đầu vào từ `wp2056-r4.md`, rồi đếm các bản ghi Q5 và đối chiếu `so-tach.yaml`.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Nội dung, mode, kích thước | A1 dựng cây T từ byte bản vá. B làm đối chứng âm. `numstat` đúng +211/−23. Cả hai blob và mode đúng bảng. T thay đúng một tệp bộ kiểm. |
| Lỗi ở B và G1 | B ghi stub bằng encoding mặc định. Tự mã hóa `GH_GIA` của B dưới cp1252 và cp1258 đều cho `UnicodeEncodeError` tại U+1ECD. B dùng `write_text` cho m16 và hai helper đặt giờ truyền `follow_symlinks=False` thẳng. T:3281–3283 chạy lại Windows với UTF-8, T:292–297 bỏ `PYTHONUTF8` cho công cụ trong `Kho.chay`. `z01` và các ca nạp trong tiến trình giữ chế độ của bộ kiểm. T:1114–1140 có ba nhánh đặt giờ đúng G1. T:1869 cố định LF. T:1020,1027 cũng cố định LF cho stub shell và đọc dấu UTF-8. m16, l02 rc 0. |
| G2 · Định tuyến lệnh và thiếu Git | B dựa vào shebang và `execv`. T:42 ghim Git tuyệt đối hoặc `None`. T:157–184 xử lý `runpy` và `chen` qua cùng một lớp đổi argv `gh`/ `git`, đợi Git thật trên Windows, trả 97 khi thiếu stub. T:298–299 đổi 97 thành lỗi của fixture. T:200–208 và T:2749–2751 khóa đường nạp trực tiếp của z01. z01 và ci1 đạt. |
| G3 · Tám tổ hợp thiếu stub | T:2299–2336 thử đủ hai tên, hai lần và hai kiểu nạp. Tự kiểm tên trần bằng tiến trình Python, so đường dẫn tuyệt đối và kiểm bốn dấu trên Linux trước khi xoá. Ca chấm lỗi đúng, số biên nhận và dấu vắng. Nhánh Windows dùng `hostname.exe` và hai chốt đã công bố. x20 rc 0 trên Linux. |
| G4 · Symlink và phân loại | B gọi thẳng `.symlink_to`. T:1105–1111 gom nó về một chỗ, dùng ở m12b, m14e sau giả WinDLL, rồi m18b trước khi tiêm `os.symlink`. T:3268–3303 phân biệt đúng rc 3, 4, 5 và chỉ đếm rc 0. x21 tự kiểm hai lỗi trên hai ca trong cả hai chế độ, với lượt tổng rút gọn. x21, m12b, m14e, m18b rc 0. |
| G5 · Gỡ clone và sao lưu | T:1630–1681 đọc ngoại lệ gỡ ngay khi bắt, phân loại bằng đường dẫn chuẩn hóa, `lstat`, kiểu tệp thường và bit ghi, mặc định `chỗ khác`, ghi đè rồi ném lại. Chốt biên nhận, byte hồi phục và manifest đi trước chốt rc/trạng thái/clone biến mất. B chưa ghi lỗi gỡ trực tiếp. m14 rc 0. Hai đột biến đích m14 trong mẫu đều `GIET`. |
| G6 · Cô lập môi trường Git và biến mô phỏng | T:39–46 chạy trước `g`, `g_ok`, `PopenGhim`, `Kho.chay`, D5 và con `--mot-ca`. `DON_RAC_GIT_THAT` được ghi bằng đường dẫn đã ghim. `ENV_GIT` và `env_them` ghép sau, bảo toàn CAS của h9, lỗi push mô phỏng, hai kiểu lệch ls-remote, K1 của r2162a. x22/n01/n07b/h9/r2162a/c22 rc 0. Đối chứng bỏ lọc phân biệt đúng các nhóm. |
| G6 · Đích mã và giới hạn `--mot-ca` | So năm tên trong bộ lọc với `MA`, `GOC_MA`, `BIEN_MA` và `chay_con`. Lượt đầy đủ lọc trước khi đọc `MA`, lượt từng ca vẫn nhận đúng biến dành cho đột biến. T:2361–2363 thử đồng thời cả năm biến thừa kế và đối chứng bỏ lọc xác nhận chốt đỏ. So mục tiêu với r3 và sổ cho thấy phạm vi bổ sung ghi ở F01. |
| Ca wp2167 và bảo toàn đăng ký | Tự nạp B/T bằng `runpy.run_path` không gọi `main`. Đủ 114 ID cũ theo thứ tự cũ, thêm x20/x21/x22. `DOT_BIEN` 326/326 và `TU_KIEM` 15/15 giống từng mục và đúng ca đích. `r2162b` gọi thẳng `Kho.chay`, tám ca còn lại tới đó qua `chay_may`, trực tiếp hay qua helper. Fixture gọi Git qua `g` đã lọc. r2162d đi cả nhánh khô và áp dụng, chấm clone thứ hai còn nguyên. Tự chạy đủ chín ID rc 0. |
| Bỏ G7 và các giới hạn đã biết | `r3-r4.diff` cho thấy đã bỏ hai hunk dành riêng cho m14f và m18g. So AST B/T xác nhận hai thân ca trùng nhau. Tự chạy hai ca trên Linux rc 0. m16 giữ đúng thay đổi G1. SHA sổ thu hẹp và băm r3 khớp commit lịch sử. Hồ sơ cục bộ không có log native gốc của wp2167 để kiểm chữ ký lỗi lịch sử của hai ca. Nếu cần xác minh lời dẫn này, đối chiếu kết quả từng ca của wp2167. **CHỜ ĐIỀU PHỐI ĐO**. |
| Mẫu đột biến, phân hạng và thẩm quyền | `db-a2.py` lấy 15 ca và 60 đột biến trực tiếp từ mục A2. Ba đích `r2162a` nằm trong tập đó. Mã chỉ đột biến năm đích đã khai. Bộ kiểm lớp của `packet_loop.py` đọc bản ghi Q5. Đã gọi trực tiếp phân loại M3 và M9 trên B/T với byte đặc tả. |

## BẢNG ĐO

| Phép | Kết quả |
|---|---|
| Băm bản vá | `08f6e3f8c400accd8cb5e01fd40b2fdc3b06a7984f71934d14fc1af43982bf6c`. |
| A1 · T | Chạy `bash a1.sh <cay-T> <B> <T> <bản vá>` với mọi đường dẫn tệp và thư mục là tuyệt đối. Rc 0, `A1 DAT 11a7ecd152c9c2af7f88f66e8ff7c7d37d5408d5`. Blob runtime `68743b33ec63eb858b1a2610f399cd0a042ebba1`. Blob bộ kiểm `299bdca430d9e87dd24393f1c5b7aca1bc40ab47` → `e2d51050cc9d7c173388650a43bf022f6fc88a85`. Mode hai tệp đều `100644`. |
| A1 · B | Chạy `bash a1.sh <cay-B> <B> <B> <bản vá>`. Rc 0, `A1 DO: T co cay 68163490f134bb6148801a5ebf30a27cc671e7f2, dung ra 11a7ecd152c9c2af7f88f66e8ff7c7d37d5408d5`. A1 chấm theo dòng in. |
| A2 · T | Tự chạy song song 14 ca với `python3 -B ops/don_rac_test.py --mot-ca`, tất cả rc 0. ID là `n01_so_tap_ten_va_sha`, `l02_workflow_mac_dinh_chay_kho`, `m12b_symlink_ra_ngoai`, `m14_sao_luu_phuc_hoi_du`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m16_thu_muc_thuong`, `m18b_loi_doi_ten_va_khoi_phuc`, `x20_lenh_gia_mat_thi_dung`, `x21_khong_do_duoc_khong_phai_dat`, `x22_bien_thua_ke_khong_doi_ket_qua`, `h9_cas_va_loi_khac`, `n07b_tag_tao_roi_xoa_lich`, `r2162a_bien_moi_truong_doi_kho`, `z01_guong_lech_thi_do_lai`. |
| A2 · Kiểm rẻ | `ci1_mau_dang_ky_duong_va_am` rc 0 trên cả B và T khi PATH thiếu Git. Ruff 0.17.8 đúng pin CI, `--no-cache --select F` đạt. `git diff --check B T` rc 0. |
| Ca bổ sung trên T | `r2162d_git_doc_dung_thu_muc` rc 0 trong đợt song song đầu. Bảy ca r2162b/c/e/f/g/h/i, m14f, m18g và `c22_cong_goi_d5` đều rc 0. |
| Kích thước và neo | Diff đúng một tệp +211/−23. OID ADR-0053 chứa ADR, cha thứ nhất thiếu tệp, OID có trên first-parent của `origin/master` cục bộ và clone không shallow. Không fetch theo yêu cầu. Số đo nằm dưới cả ngưỡng 6 tệp/450 dòng thêm và ngưỡng dự phòng 3 tệp/300 dòng thêm. |
| Số điều phối | `ca.log` ghi 117/117 ca và 326 đột biến đăng ký. `dot-bien.log` ghi 60/60 đột biến đích A2 bị giết đúng lý do, 15/15 tự kiểm. Bốn ca A2 không có đột biến đích là n07b, x20, x21, x22. Còn 266 đột biến chính ngoài mẫu. |
| Đối chứng x22 · log điều phối | Giữ lọc thì chín cấu hình giữ byte và rc 0. Bỏ vế `GIT_*`: index, dir, objects và trace đổi byte với rc 3/4/4/0, còn cặp dir/work-tree giữ byte và rc 4. Bỏ vế mô phỏng: CAS đổi byte với rc 3, ba nút còn lại giữ byte với rc 3. Bỏ vế biến trỏ mã: chín ca con vẫn đạt, so `MA` với `GOC_MA` trả 1, x22 trả 3. Hai khối giữa của log in từng đối chứng và bỏ qua chốt khiến rc tổng của khối là 0, nên đọc chốt theo từng dòng. |
| Tự chạy mẫu đột biến A2 | Chạy `python3 -B db-a2.py <đặc tả r4>` từ T với đường dẫn tuyệt đối tới chương trình và đặc tả. Rc 0, 60/60 đột biến bị giết đúng lý do, 15/15 tự kiểm. `cmp` xác nhận log khớp từng byte với `do-san/dot-bien.log`. |
| A3 | `not_run`. Trọn bộ, selftest `scripts/tl.py` và CI Linux đợi approve trên SHA ứng viên theo ADR-0072. |

## CHỐT WINDOWS

1. **M3 bước 1.** Diff thay mã bộ kiểm thuộc làn thường.
2. **M3 bước 2.** Hunk Python thêm hoặc sửa dòng chứa `os.name`, `subprocess`, `encoding=` và `os.sep`. Đặc tả khai `windows: required`. Tự gọi `_phan_loai_windows(B,T,spec)` cho `required`. Dừng phân loại ở bước 2.
3. **M3(a), (b), (c).** Chưa đo cặp native B/T cùng máy theo (a), chưa lập tập ID đỏ theo (b), chưa chốt ca đỏ trong write set theo (c). Chủ kho miễn đo Windows và CI Windows ở cấp kế hoạch. Trạng thái Windows là **được miễn đo, chưa đo**. [Quyết định miễn](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511).
4. **M9, M10 và sổ.** `_cham_m9` trả true, do diff chạm tệp Python trong `ops/`. Hồ sơ miễn cũng gồm full mutant audit và CI hậu merge. Hiệu lực M10 đòi dòng `dieu_kien_merge: ADR-0060@<oid>`; đặc tả r4 thiếu dòng này và áp nhánh luật cũ của M10. Phân loại M3 ở đây là phép đo giao việc. Khi ghi nhận miễn hoặc chạy cổng của phiên merge cần đúng bước hoặc mã, đúng neo thực và ghi vào sổ, gồm K6/K7 khi áp dụng.

## NGOÀI RANH GIỚI

- #2133 có thể gom việc tăng khả năng quan sát các thao tác chỉ ghi bên trong fixture trước lúc x20 gặp stub bị thiếu, hoặc bổ sung dấu lệnh lạ trên Windows. `x20` hiện kiểm đúng hai chốt Windows đã công bố.
- #2133 có thể đối chiếu chẩn đoán của m14 với ngoại lệ thiếu `filename` hoặc có đường dẫn tương đối trên các hệ tệp Windows. **CHỜ ĐIỀU PHỐI ĐO**.

## GHI NHẬN

- Đọc `ISSUE-2101.md` như dữ liệu. Review chỉ đọc ba checkout. [Ranh giới nghiệm thu](https://github.com/ducthangho/tra-luat/issues/2101#issuecomment-8223552689).
- Write set bộ kiểm nằm ngoài E4/E5. ADR-0067 QĐ2, QĐ4, QĐ5 đặt điều kiện riêng cho đóng băng, cấp lease và tự merge. Hồ sơ cục bộ chưa xác nhận `plan_hash` đã duyệt của Mission #1506, ủy quyền lease còn hạn, audit uỷ quyền hoặc neo H thực. Câu ở r4:113 về việc cần chủ kho chỉ có thể áp theo điều kiện thẩm quyền thực tế. Lượt này xác nhận byte được giao và các phép đo ở T mẫu.
- Linux 6.18.44-fc-v5796, Python 3.13.18, Git 2.43.0. Đặt `TMPDIR=$PWD/tmp` từ gốc sandbox. Lệnh A1 có sẵn tự làm sạch môi trường bằng `env -i` nên dùng vùng tạm mặc định. Dung lượng sandbox khoảng 60 MB, dưới 1 GB. Ba checkout sạch.
- Bảng Markdown đối chiếu đủ các lớp trong verdict lượt 3. `doi_chieu` trong JSON theo đúng ADR-0069 Q5 và `kiem-verdict`: một dòng cho mỗi finding của lượt 3, tức F01. Các lớp đã đóng trong bảng Markdown lượt 3 được đối chiếu ở bảng trên.

KET_LUAN: changes_requested
