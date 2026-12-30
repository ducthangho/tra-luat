verdict: changes_requested
reviewed_sha: cf8fc56781ff1f25e349774b9523ae6448897960
spec_sha256: 4064a29a83c021c9b3508ba7b9ffa211cd7c217e6e1c0a630b303c50964e4ec9

# wp2101 r1 · Review đặc tả lượt 1

Reviewer độc lập OpenAI Codex, họ GPT, Codex CLI, chạy lệnh cục bộ. Linux 6.18.44, Python 3.13.18, Git 2.43.0. SHA của checkout đặc tả khớp SHA được giao. SHA-256 của tệp và của blob ở commit cùng khớp băm trên. Đối tượng review là đặc tả và bản vá đóng băng, trên T mẫu `caafc215bfe3cd454edd213ce34bfb5589952808`, cây `f2b4a742b784d893c52cf35a1c7fa70028422130`, cha là B `60404e6a4815962d81a3a197362996f137bd251d`.

## FINDING

### F01 · P2 · `khoi-dong-khi-thieu-git`

Mục “Lỗi ở B” dòng 48 khai rằng thiếu Git trên `PATH` thì B không nạp được bộ kiểm. B dùng `GIT_THAT = shutil.which("git")` tại `ops/don_rac_test.py:34`, chấp nhận `None`. Tôi đặt `PATH` tới thư mục tạm không có Git và gọi Python bằng đường dẫn tuyệt đối với `-B ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am`. B và T đều trả 0. Ca `ci1` chỉ nạp và kiểm logic mẫu CI. Các đường dựng `Kho`, `g` và `z01` mới thực sự cần Git.

**Hậu quả và cách vá.** A2 đang xác nhận một hành vi có sẵn, nên phép đo này sẽ báo đạt cả khi dùng bộ kiểm B. Sửa đồng bộ mục “Lỗi ở B”, G2 và diễn giải A2 để ghi đây là kiểm hồi quy khi Git vắng mặt. Thay đổi thực tế là T tuyệt đối hóa đường dẫn khi tìm thấy Git và dùng đường dẫn tuyệt đối đó khi chuyển tiếp. Giữ đối chứng thiếu Git cho ca tĩnh. Dùng lại tên lớp từ `wp1962` F10, nơi cùng phép đối chứng đã xác nhận tính chất này. Lớp đó xuất hiện một lần ở lịch sử nguồn và không thuộc mười lớp kế thừa vào wp2101.

### F02 · P2 · `co-lap-moi-truong-git-bo-kiem`

Việc ghim đường dẫn thực thi vẫn để Git thật nhận biến môi trường chọn vị trí dữ liệu. `g()` ở T:186–189 kế thừa `os.environ`. `ENV_GIT` ở T:206–207 chỉ ghi đè danh tính và cấu hình global/system. `Kho.__init__` gọi Git thật để `add -A` ngay khi dựng fixture (T:217–221), trước `CHAY_MA` và trước chốt môi trường của `don_rac.py`. Nếu shell gọi ca `n01_so_tap_ten_va_sha` với `GIT_INDEX_FILE` là đường dẫn tuyệt đối đến index của một kho ngoài thư mục tạm và tiến trình có quyền ghi, Git sẽ dùng index đó cho `add -A` của cây mẫu. Hậu quả là vùng staging ngoài fixture có thể bị ghi lại ngay cả khi ca sau đó đỏ. `git rev-parse --local-env-vars` liệt kê `GIT_INDEX_FILE`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY` và họ cấu hình. Phân tích này dựa vào đường gọi và biến chọn dữ liệu, không thực thi lệnh ghi lên kho ngoài fixture.

**Quét lớp và cách vá.** `g_ok` (T:1911–1913), `PopenGhim` ở `z01` (T:195–203), môi trường `Kho.chay` chuyển đến `GIT_GIA` (T:287–292) và tiến trình cổng D5 (T:2617–2621) đều có đường kế thừa môi trường Git của phiên. Biến chọn index, kho, cây làm việc, kho đối tượng, nguồn template và cấu hình chèn từ môi trường cần được lọc tập trung ở các đường thực thi Git của bộ kiểm. Dựng môi trường Git cho fixture từ đầu hoặc lọc theo nguyên tắc của `lease_publish._env_rong` và `packet_loop._1174_git_env`. Sau khi lọc mới ghép các biến do từng fixture chủ ý đưa vào, như `r2162a`, để vẫn đo đúng chốt của công cụ. Hành vi đã có trên B và còn trên T, thuộc điều (2) của ranh giới nghiệm thu. Lớp này liên quan đích dữ liệu của Git đã ghim, khác cơ chế rơi sang executable lạ của lớp `phan-giai-lenh-gia`.

**CHỜ ĐIỀU PHỐI ĐO** — chạy lại ca sẵn có với index đối chứng đặt bên ngoài thư mục ca nhưng vẫn nằm trong vùng tạm cách ly, so byte index trước và sau, rồi kiểm lại `r2162a` để xác nhận biến môi trường mô phỏng vẫn tới công cụ.

### F03 · P3 · `khai-sai-lich-su-lop-ke-thua`

Dòng 113 nói ba finding còn lại của lượt 3 wp2056 đều là runtime và đều đi theo #2161/#2165. Bản ghi `wp2056/review/verdict_lop/dac_ta-3.json` và verdict nguồn cho thấy F02 là vấn đề runtime về duyệt junction. F07 là điều kiện thẩm quyền đổi máy đo ASUS sang DESKTOP. F08 là lời mô tả sai về clone sạch và điều kiện sao lưu. Gộp cả ba thành runtime khiến người đọc không đối chiếu được việc xử lý F07 bằng quyết định miễn đo của chủ kho, hoặc F08 bằng mô tả đúng điều kiện sao lưu. Ghi hướng xử lý riêng của từng finding theo verdict nguồn và thẩm quyền kèm theo. Danh sách mười slug kế thừa và hai lần đầu mỗi lớp ở dòng 111 khớp nguồn, không cần đổi số đếm.

## BẢNG LỚP

| `class_slug` | Finding lượt này | Trạng thái | Kế thừa → tổng |
|---|---|---|---:|
| `khoi-dong-khi-thieu-git` | F01 | Mở P2 | 0 → 1 |
| `co-lap-moi-truong-git-bo-kiem` | F02 | Mở P2 | 0 → 1 |
| `khai-sai-lich-su-lop-ke-thua` | F03 | Mở P3 | 0 → 1 |

Ba lớp mở gồm 0 P0, 0 P1, 2 P2 và 1 P3. Đây là lượt đầu của wp2101, nên `doi_chieu` rỗng. Bảng kế thừa dưới đây là lịch sử để tính ngưỡng Q3–Q4, không phải các dòng mở hay đóng của bản ghi Q5 lượt này.

| Lớp từ wp2056 | Nguồn số đếm ở wp2056 | Vào wp2101 → sau lượt này |
|---|---|---:|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 kế thừa + lượt 1, 2, 3 | 2 → 2 |
| `phan-giai-lenh-gia` | 2 kế thừa + lượt 1, 2, 3 | 2 → 2 |
| `nghiem-thu-khong-phu-tung-chot` | 2 kế thừa + lượt 1, 2 | 2 → 2 |
| `xoa-tac-dong-dich-lien-ket` | 2 kế thừa + lượt 1 | 2 → 2 |
| `nhan-dang-loi-windows-m14` | 2 kế thừa | 2 → 2 |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 kế thừa | 2 → 2 |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 kế thừa | 2 → 2 |
| `chay-kho-khong-co-bien-ghi-ro` | 2 kế thừa | 2 → 2 |
| `neo-commit-bi-xoa-cung-clone` | 2 kế thừa | 2 → 2 |
| `pham-vi-chot-giu-thu-muc` | 2 kế thừa | 2 → 2 |

Nguồn là `wp2056-r4.md` mục `hinh_dang_ke_thua`, sổ tách `wp2056/so-tach.yaml` và ba bản ghi Q5. Không cộng lớp chỉ có trong dòng đóng của lượt sau. Lượt này dùng 1/2 lời gọi Codex review đặc tả của r1 và 1/3 revision đã review. Chưa có lớp chạm lần 3 tại wp2101. Nếu lớp kế thừa xuất hiện ở lượt khác, lần 3 và 4 cần mục sổ mới theo Q6, lần 5 dừng cứng. Không có chuyển tiếp lượt để tính hội tụ.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Khóa đúng nội dung và mode | A1 dựng lại cây từ B, ra đúng cây T cùng hai blob mode `100644`. A1 với B làm ứng viên ra `A1 DO`. Bản vá chỉ chạm bộ kiểm. |
| Lỗi ở B và G1 · bảng mã, newline, giờ | B ghi hai stub có chữ tiếng Việt bằng `write_text` mặc định trong `Kho.__init__`. T:3252–3253 tự gọi lại khi cờ UTF-8 tắt trên Windows, T:289–290 bỏ `PYTHONUTF8` trước khi chạy công cụ. `z01` và các ca nạp mô-đun nội tiến trình dùng môi trường bộ kiểm. `m16` ghi `b"quy\n"`. `dat_gio` giữ `follow_symlinks=False` khi có hỗ trợ, từ chối symlink nếu thiếu hỗ trợ, dùng `utime` thường cho tệp/thư mục. Thân bước workflow của `l02` cũng nhận stub LF, đọc nhật ký UTF-8. `l02` và `m16` trả 0 trên Linux. |
| G2 · nạp bộ kiểm không có Git | Spelling `shutil.which("git")` ở B trả `None` khi không có Git. `ci1` ở B/T đều trả 0 với Python tuyệt đối và `PATH` không Git. Ghi F01. |
| G2 · định tuyến executable | `don_rac.py:62–68,94,113–119` gọi `subprocess` bằng danh sách. T:160–180 đổi argv tên trần trong cả đường `runpy` lẫn `chen`, chạy stub qua Python, chặn thiếu stub bằng fd 2 và mã 97. `GIT_GIA` chuyển tiếp tới Git thật đã ghim, Windows chờ mã thoát, POSIX dùng `execv`. `z01` vá `Popen` trong tiến trình, gh tự dựng, Git ghim với `ENV_GIT`; ca trả 0 kể cả khi `PATH` nội tiến trình không có Git. |
| Môi trường và đích của Git thật | Quét `g`, `g_ok`, `PopenGhim`, `GIT_GIA`, tiến trình D5 và các đối số repo của `Kho.chay`. Việc định tuyến executable và bảo vệ môi trường chọn đích là hai chốt riêng. `g` dùng môi trường cha trước chốt K1. Ghi F02. |
| G3 · mất giả trước và sau làm nóng | T:2294–2333 kiểm đủ tám tổ hợp. Mỗi vòng so đầu ra tên trần với đường dẫn bản vô hại tuyệt đối. Trên Linux xác nhận chính xác bốn dấu, xóa dấu, rồi kiểm lỗi đúng văn bản, số biên nhận giữ nguyên, dấu không tái xuất hiện. Trên Windows dùng bản chép `hostname.exe`, chỉ đo thông điệp và số biên nhận khi thiếu bản giả. `x20` trả 0 trên Linux. |
| G4 · phân hạng symlink và xung đột đổi tên | T:1100–1107, 1355, 1829, 2015–2017 và 3241–3277. `m12b`, `m14e` và thăm dò ở `m18b` dùng cùng helper. `m14e` tạo mẫu sau phần WinDLL giả và đổi tên mẫu `con` thành `tep` ở nhánh Windows. `m18b` tiêm `os.symlink` có đích tương đối cùng thư mục. `x21` kiểm một chỗ gọi `.symlink_to(` và tách mã hệ điều hành 1314/5 thành mã ca 5/4, với CLI từng ca và bộ rút gọn mô phỏng lượt đầy đủ đỏ. Bốn ca trả 0. Các đột biến ghi đè, dùng `exists` thay `lexists` và nuốt lỗi `worktree move` vẫn bị giết đúng ca. |
| G5 · chẩn đoán và phục hồi m14 | T:1625–1676 lấy ngoại lệ do `rmtree` ném, kiểm `realpath(strict=True)`, kiểu tệp và bit chỉ đọc từ `lstat`, so tiền tố chuẩn hóa có dấu phân cách và dùng “chỗ khác” khi không phân loại được. Ghi `loi_go` bằng UTF-8 rồi ném lại. Sau khi kiểm biên nhận, ca phục hồi và đối chiếu byte cùng manifest trước khi chốt mã thoát, trạng thái và việc clone đã biến mất. `m14` trả 0, hai đột biến hỏng nội dung sao lưu đều `GIET` trong log. |
| Ca kế tiếp wp2167 | Chín ID `r2162[a-i]` giữ nguyên từ B. `r2162b` đi thẳng qua `Kho.chay`; tám ca còn lại gọi `chay_may` trực tiếp hoặc qua `_dung_2162`/`_cham_2162`, cuối cùng đều vào `Kho.chay` và `CHAY_MA`. Các lệnh dựng fixture dùng `g`, không qua shim của công cụ. `r2162a` giữ nguyên truyền biến có chủ ý để kiểm chốt K1. Tất cả chín ca trả 0 khi chạy riêng. T:1498–1505 kiểm hỏng `.git` ở cả lượt khô và áp dụng, rồi kiểm clone sau còn nguyên. |
| Giới hạn đã biết · m14f, m16, m18g | Chỉ `m16` có hunk sửa thân ca. `m14f` và `m18g` đều đi qua đổi giờ/định tuyến chung, không có hunk riêng. Ba ca trả 0 trên Linux. Bộ log giao kèm không có hồ sơ Windows của wp2167. Đối chiếu phát biểu về ba ID đỏ ở B với nhật ký gốc của wp2167 nếu cần trích kết quả theo máy. **CHỜ ĐIỀU PHỐI ĐO**. |
| Tính đầy đủ của bảng và số đếm đột biến | So các đăng ký `@ca` theo thứ tự và toàn khối `DOT_BIEN`/`TU_KIEM` ở B/T, rồi nạp bảng để đếm. T giữ 114 ID cũ và thêm đúng hai ID. Hai bảng đột biến giống nhau, mọi ID đích có trong `CA`. 55 cặp ID đột biến/ca trong log khớp tập đích được log đo, không trùng. |
| Lớp, thẩm quyền và mốc Windows | Đối chiếu ba bản ghi Q5 của wp2056 với sổ tách và mục kế thừa. Ghi F03 cho nhầm mô tả ba finding. Gọi phân loại M3 trên diff thật cho kết quả `required`. Đối chiếu quyền miễn của kế hoạch với yêu cầu neo lại ở cổng trên H thực. |

## BẢNG ĐO

| Phép | Nguồn | Kết quả |
|---|---|---|
| Mỏ neo đặc tả và bản vá | `git rev-parse HEAD`, `git show <reviewed_sha>:ops/specs/wp2101-r1.md`, `sha256sum`, A1 kiểm SHA-256 bản vá | Commit và băm đặc tả khớp đầu giao việc. SHA-256 bản vá `9bc9ba1ed4c08480f80b3533f72afcca19a4475ae77753f0708b9caa9465b8c2`. |
| A1 · dương T | `bash <sandbox>/a1.sh <sandbox>/cay-T <B> <T> <đường dẫn tuyệt đối bản vá>` | rc 0, `A1 DAT f2b4a742b784d893c52cf35a1c7fa70028422130`, khớp `do-san/a1.log`. `don_rac.py` cùng blob `68743b33ec63eb858b1a2610f399cd0a042ebba1` ở B và T. `don_rac_test.py` từ `299bdca430d9e87dd24393f1c5b7aca1bc40ab47` sang `df3d0520fdc887edbb4270bbf6f790e1baac8fe5`. |
| A1 · âm B làm ứng viên | Cùng lệnh, thay đối số ứng viên T bằng B | rc 0 của phép kiểm, dòng `A1 DO: T co cay 68163490f134bb6148801a5ebf30a27cc671e7f2, dung ra f2b4a742b784d893c52cf35a1c7fa70028422130`. Theo hợp đồng A1, dòng `DO` là đối chứng âm đúng. |
| A2 · T, chạy song song theo ca | `python3 -B ops/don_rac_test.py --mot-ca <ca>` | Mỗi ca rc 0: `n01_so_tap_ten_va_sha`, `l02_workflow_mac_dinh_chay_kho`, `m12b_symlink_ra_ngoai`, `m14_sao_luu_phuc_hoi_du`, `m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, `m16_thu_muc_thuong`, `m18b_loi_doi_ten_va_khoi_phuc`, `x20_lenh_gia_mat_thi_dung`, `x21_khong_do_duoc_khong_phai_dat`, `z01_guong_lech_thi_do_lai`. |
| T · ba ca bổ sung yêu cầu | Cùng lệnh từng ca, song song | `r2162d_git_doc_dung_thu_muc`, `m14f_chi_clone_di_qua_go_clone`, `m18g_thuong_khong_cho_va_nhanh_wt_cho` đều rc 0. |
| T · tám ca wp2167 còn lại | Cùng lệnh từng ca, song song | `r2162a`, `r2162b`, `r2162c`, `r2162e`, `r2162f`, `r2162g`, `r2162h`, `r2162i` đều rc 0. |
| A2 · `ci1` thiếu Git | `PATH` trỏ vùng tạm, Python tuyệt đối, `-B ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am` | T rc 0 như log. B rc 0 trong đối chứng mục “Lỗi ở B”. |
| A2 · lint và diff | `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py`, `git diff --check B T` | Ruff 0.17.8 đúng pin của CI, `All checks passed!`; diff rc 0. |
| Kích thước và write set | `git diff --numstat B T` | Một tệp `ops/don_rac_test.py`, +181/−23. Dưới trần 6 tệp, 450 dòng thêm của ADR-0053 và cả trần dự phòng cũ 3 tệp, 300 dòng thêm. OID land khai có mặt trong first-parent của `origin/master` cục bộ, ADR có tại OID đó và vắng ở cha thứ nhất. Không fetch trong phiên offline. |
| Đăng ký | So ID `CA` và toàn khối bảng, kiểm số phần tử khi nạp | B 114/326/15; T 116/326/15 theo thứ tự CA/đột biến/tự kiểm. Hai ca mới là `x20`, `x21`. Không mất dòng đột biến hay tự kiểm. |
| Số đo điều phối trên Linux | `do-san/ca.log`, `do-san/dot-bien.log` | `116/116` ca; 55/55 đột biến chính có đích được chọn trên 326, `271` chưa đo trong log; 15/15 tự kiểm theo tổng log. Trong 55 đột biến có 37 z01, 6 m14e, 3 l02, 3 m18b, 2 n01, 2 m14, 1 m12b, 1 m16. `DOT_BIEN` chỉ định năm tệp đích và `chay_con` luôn chạy chính bộ kiểm, nên hai đột biến nhắm bộ kiểm cho `x20` không được đưa vào bảng. |
| A3 · nghiệm thu trên SHA ứng viên sau approve | ADR-0072 và đặc tả | `not_run` trong phiên này. Log giao kèm là phép đo trước đóng băng, chưa thay được A3 trên SHA thực. Trọn bộ và selftest chạy sau approve, CI Linux của PR gắn đúng SHA. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp. Xét diff mã B..T đóng băng, một tệp Python ngoài làn lưu trữ.
2. M3 bước 2 khớp. Diff bổ sung hoặc sửa các dòng chứa `os.name`, `subprocess` và `encoding=`, và đặc tả khai `windows: required`. `_phan_loai_windows` chạy offline trên hai commit mẫu trả đúng `required`. Dừng phân loại tại bước 2.
3. Thứ tự đọc kết quả Windows dừng tại M3(a). Không có cặp Windows B/T cùng máy, một lệnh và danh sách ca/kết quả. Ghi `not_run / MIỄN theo kế hoạch`, không ghi xanh. M3(b) và (c) chưa có dữ liệu để xét. Nhánh mô phỏng 1314 trong x21 trên Linux không thay phép đo native.
4. Chấp nhận quyết định miễn như đầu giao việc xác nhận và đặc tả dẫn tại `#2100 issuecomment-8148417511`, gồm đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge. M3 và M9 vẫn phân loại các cổng theo diff. Khi có H thực, điều phối cần biên nhận đúng neo và mã/bước theo ADR-0060 M7–M9 và quyền miễn. Phiên offline chưa kiểm comment neo H. A3 Linux tại máy và CI Linux trên PR vẫn thuộc tiêu chí.

## NGOÀI RANH GIỚI

- Chuyển #2133 khả năng `x20` không phân biệt được một lệnh thừa chỉ sửa fixture trước điểm phát hiện mất bản giả. Verdict wp2056 lượt 3 F03 đã có ví dụ trong gương tạm. G3 r1 thu hẹp cam kết đúng phần này. Đường sửa dữ liệu ngoài vùng tạm được xử lý riêng ở F02.
- Chuyển #2133 việc bổ sung bằng chứng native cho `m14f` và `m18g` và phân loại lỗi gỡ khi nền chỉ đưa tên tương đối/thiếu tên. Cả hai ca Linux đã qua. Phần định danh Win32 và lỗi trên hệ tệp khác NTFS chưa được đo. **CHỜ ĐIỀU PHỐI ĐO** nếu khôi phục các phép đo ngoài phạm vi được miễn.

## GHI NHẬN

- `wp2167` đã có ở B qua merge #2171. `wp2165` đã có qua merge #2174. `ops/don_rac.py` có các chốt của wp2167, `go_clone`/`xoa_chi_doc` và mốc chờ của wp2165 trên cả B/T. Scope dự kiến chỉ sửa bộ kiểm, không đổi quyền hay cổng cấp lease/merge (E5). Việc tách môi trường Git ở F02 là điều kiện để giữ hoạt động của bộ kiểm trong fixture, phù hợp với khai báo không chạm E4.
- Duyệt băm, cấp lease và duyệt merge trên H là các mốc riêng. Bản ghi này là verdict review đặc tả. QĐ2 của ADR-0067 chỉ cho tự đóng băng khi có bằng chứng Mission đã duyệt đúng hướng và đủ điều kiện. Cổng lease hiện giữ chốt người cấp có thẩm quyền và chưa có căn cứ dùng làn tự merge theo bảng chuyển tiếp. Lượt này dùng các quyết định kế hoạch được giao, chưa có lease/H thật để kiểm duyệt hoặc miễn ở cổng.
- Kho nguồn, B và T giữ nguyên. A1 dùng clone tạm do script cung cấp. Lệnh chạy ca đặt `TMPDIR` ở `tmp` của sandbox. Không liên hệ GitHub. Không chạy trọn bộ hay đột biến mới.

