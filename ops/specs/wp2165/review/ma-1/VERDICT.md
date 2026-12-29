verdict: approve
reviewed_sha: 49e5232635fa86d906b336bd465ecdf54fdd6260
base_sha: 5cba795b41b7d0503b3f068064308a2226194e4a
spec_sha256: e52f70d61d649546c11199bc66f214e2426c44251a638fab355e9b17409cfde8

# Review mã wp2165 r2 g1, lượt ma/1

Cây T đúng bằng cây B cộng bản vá đã duyệt. Tổng mở **0 P0, 0 P1, 0 P2, 1 P3**. Chủ kho đã duyệt ghi nợ F02 vào #2133 trong `QUYET-DINH.md`.

## FINDING

### F02 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Lời khai về điều kiện bỏ prune còn rộng hơn hành vi của Git

`ops/don_rac.py:917–939` giữ nhánh bằng ảnh đăng ký đầu lượt và đọc lại danh sách worktree trước prune. Lần đọc lại loại đúng worktree vừa được gỡ. Chốt xét tên có dấu chờ và thiếu `.git` ở cả ba trạng thái tên, bất kể đăng ký có khoá. Một worktree chờ được khoá rồi mất gitfile giữa hai lượt vẫn khiến T hoãn prune toàn kho, dù Git giữ đăng ký đã khoá khi prune. G3 nói Git sẽ xoá index, reflog và ref riêng trong tình huống này, còn `pham_vi_e` nói chỉ bỏ prune khi lệnh sẽ làm mất sổ. Hậu quả ở ví dụ này là hoãn dọn các đăng ký tồn đọng khác trong cùng kho. `m18g` kiểm giữ index khi thiếu gitfile, rồi kiểm prune chạy trở lại sau khi phục hồi gitfile và gỡ mục đủ hạn. Đột biến `cho_prune_theo_dau_luot` bị chính ca này phát hiện.

Giữ nguyên mức và lớp của verdict đặc tả lượt 2. Nội dung ghi nợ vào #2133 là mô tả điều kiện bảo thủ theo dấu chờ và sự thiếu `.git` trong danh sách đăng ký mới. CHỜ ĐIỀU PHỐI ĐO · Thêm khoá vào bố trí thiếu gitfile của `m18g` và đối chiếu với một đăng ký tồn đọng đủ điều kiện prune.

## BẢNG LỚP

| `class_slug` | Kết quả ma/1 | Số xuất hiện Q3/Q4 | Bằng chứng quét lớp |
|---|---|---|---|
| `moc-cho-tinh-tu-doi-ten` | F01 đóng | 3 → 3 | Cùng ngưỡng cho clone và worktree. `m18a`, `m18c`, `cho_bo_bu_1_giay` và phép tính biên dưới đây. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 P3 mở | 3 → 3 | `m18b` kiểm lỗi từng mục, `m18c` kiểm tên hỏng, `m18g` kiểm nhánh và sổ, `m14f` kiểm đường gỡ tách theo loại. |
| `pham-vi-chot-giu-thu-muc` | Qua kiểm | 2 → 2 | Thứ tự D8 đối chiếu B tại `816–855`, gồm giữ đường gốc, đường chờ và lọc packet. |
| `nghiem-thu-khong-phu-tung-chot` | Qua kiểm | 2 → 2 | A1 dương/âm, 9 ca đích và đủ 37 đột biến `cho_*` tự chạy. |
| `xoa-tac-dong-dich-lien-ket` | Qua kiểm | 2 → 2 | `710–713, 791–813, 861–867`. `m18b` thử đích là thư mục rỗng và symlink gãy. |
| `ban-sao-luu-khong-phuc-hoi-du` | Qua kiểm | 2 → 2 | `604–634`, `m14`, `m18e` và log `m14c` kiểm tạo gói, dựng lại và giữ khi đọc lại lệch. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Qua kiểm trong phạm vi | 2 → 2 | `544–564` giữ cửa neo của B. Đổi lại tên được kiểm trong `m18a`. Phụ thuộc ghim theo tên cũ thuộc giới hạn đã duyệt. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Qua kiểm | 2 → 2 | `m18a/m18b` kiểm dời lại bằng Git và đổi lại tên clone, gồm lần chạy kế tiếp. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | Qua kiểm | 2 → 2 | G6, G7 và các ID của A2/A3 khớp đăng ký và diff. |
| `mo-ta-ngoai-le-bo-boc` | Qua kiểm trong phạm vi | 2 → 2 | Điểm vào trực tiếp `may`, write set và yêu cầu kiểm wrapper trên hai máy trước khi bật lịch. |
| `phan-giai-lenh-gia` | Qua kiểm | 2 → 2 | `ci1` chạy bằng Python tuyệt đối với PATH thiếu Git. Các ca Git dùng máy chủ bare cục bộ và `gh` giả. |
| `nhan-dang-loi-windows-m14` | Qua kiểm Linux | 2 → 2 | `m14f`, 22 đột biến `chi_doc_*` trong log và phân loại M3 bên dưới. |
| `chay-kho-khong-co-bien-ghi-ro` | Qua kiểm | 2 → 2 | `m18a` đối chiếu ảnh trạng thái và biên nhận. Kỳ vọng `k03` khớp lượt đổi tên. |
| `neo-commit-bi-xoa-cung-clone` | Qua kiểm trong phạm vi | 2 → 2 | `neo_may_chu`, `m18d` giữ commit mới chưa neo và `m18a` đọc lại dữ liệu riêng. |

ADR-0069 Q3/Q4 áp số xuất hiện kế thừa cùng hồ sơ `so-xet-lai-1.yaml`. Kết luận approve giữ nguyên số đếm. Đây là lượt mã đầu tiên nên `doi_chieu` rỗng và bảng lớp Q5 chứa đúng lớp của F02.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và kết quả |
|---|---|
| Mốc chờ và biên 14 ngày (G1) | `663–681, 717`; `m18a/m18c` và 14 đột biến đích `m18c`. Với mốc thật `t` và mốc ghi `s = floor(t)`, hạn `s + 15 ngày + 1 giây > t + 15 ngày`. Khi thao tác xong trong 24 giờ tính từ mốc, khoảng chờ sau dời vẫn lớn hơn 14 ngày. Giờ xét đầu lượt làm tròn xuống nên có thể kéo dài khoảng chờ. |
| Không ghi đè và giữ dữ liệu lúc dời (G2) | `652–665, 854–871`: clone dùng `os.rename`, worktree dùng Git move, cả hai kiểm `lexists`. `m18a` đọc lại tệp bẩn, stash, reflog, ref riêng, commit kho con và submodule. `m18b` kiểm đích đã có, lỗi quyền, worktree khoá và submodule. |
| Định dạng tên và tách khỏi đường thư mục thường (G1/G3) | `668–681, 719–732`: bác dấu lặp, phần gốc rỗng/chấm, ngày sai, mốc tương lai, hex hoa và LF. `m18c/m18f` kiểm mục còn hạn có mã `D8.cho_xoa`, SHA rỗng và không gọi Git trên ứng viên kể cả với lọc packet. |
| Đăng ký worktree và nhánh đang gắn (G3) | `698–706, 917–939`, `m18g` và ba đột biến prune. Ảnh đầu lượt giữ nhánh đã checkout. Đọc lại sau xử lý bảo vệ sổ worktree chờ thiếu gitfile và cho prune trở lại khi mục gây giữ đã được gỡ. Giới hạn mô tả ở F02. |
| Đúng danh tính cây và đo lại D8 (G4) | `684–689, 816–855`, `m18d`: giữ khi mất/hỏng gitfile, bare hoặc gitdir tách ghim gốc cũ. Gitdir tách mặc định vẫn qua kiểm. Commit mới chưa neo, tệp mới sửa và tệp ignored vượt ngưỡng kích hoạt đúng các chốt D8. |
| Danh sách giữ và quyền sở hữu packet (G5) | `737–742, 820–843`, `m18f` và hai đột biến tên giữ. Giữ theo tên gốc lẫn tên chờ của clone/worktree, tiếp tục xét tên nhánh và HEAD. Mục hết hạn của packet khác được lọc trước khi gỡ. |
| Sao lưu, đọc lại và gỡ (G4) | `604–634, 652–660, 861–871`, `m14/m14f/m18e`: lưu cả tệp có trước và tệp sửa trong thời gian chờ, dựng lại trước khi gỡ, clone qua `go_clone`, worktree qua `git worktree remove --force`. |
| Vòng đời thư mục thường và gói cũ | `874–914, 942–961`, `m18g/m18e`: thư mục thường không dấu vẫn dọn khi qua điều kiện của B. Gói mới giữ lại và gói quá 90 ngày dọn như B. |
| Độ phủ của ca và phạm vi diff (G6/G7) | 7 ca mới và 11 ca nền cập nhật khớp các hunk. 37 ID đột biến khớp đặc tả và log, mỗi mẫu thay xuất hiện đúng một lần, mỗi đột biến có đúng một ca m18 đích. |

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| OID và cây nền | HEAD T và cha trực tiếp B khớp hai OID trên. HEAD `cay-B` là B. Cây B và cây `1f9b97d1c87dc2db53c1c3f6824d27cb1a6f83ad` cùng OID `7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d`. |
| SHA-256 | Đặc tả khớp đầu báo cáo. Bản vá khớp `f15643d0dfe1bb37c667539106428b7a5d02a460cf467099d8aea1b6d2b97f5b`. |
| A1 trên T | `A1 DAT f2a89c8207f240b8afea469e923e04a27306d166`. Áp bản vá vào index của bản sao tạm từ B rồi so toàn cây và hai cặp mode/blob đã đóng băng. |
| A1 đối chứng B | `A1 DO: T co cay 7c249feefe1acc7c94f9c7f59b37ee1015eb3d0d, dung ra f2a89c8207f240b8afea469e923e04a27306d166`. Đọc kết quả qua stdout theo giao diện A1. |
| Chín ca tự chạy song song | `m18a` đến `m18g`, `m14_sao_luu_phuc_hoi_du`, `m14f_chi_clone_di_qua_go_clone`: 9/9 mã 0. Python 3.13.18 và Git 2.43.0 trên Linux. |
| Đăng ký ca và log đo sẵn | AST có 105 ca, 305 đột biến chính và 7 tự kiểm. `do-san/ca.log` có 106/106 mã 0, gồm 105 ID đủ và một lượt `ci1` với PATH thiếu Git. Tự chạy lại lượt `ci1` ấy bằng Python tuyệt đối, mã 0. |
| Đột biến nhắm đích | `db7.py` chạy lại 37/37 `cho_*` trên bản sao tạm, đều `GIET` theo ca đích. Số đột biến theo `m18a` đến `m18g` lần lượt 8, 3, 14, 5, 2, 2, 3. `do-san/dot-bien.log` ghi 59/59 `GIET`, gồm 22 `chi_doc_*` bổ sung. |
| Kiểm tĩnh và lease | `python3 -B -m ruff check --no-cache --select F` trên hai tệp đạt, bản CI ghim 0.17.8. `git diff --check B T` mã 0. Write set đúng `ops/don_rac.py` (+74/−15) và `ops/don_rac_test.py` (+370/−13). |
| San7 đo sẵn | `do-san/san7.log` có 49 bố trí mỗi phía. Nhãn B có 32 dòng gỡ. Nhãn T có 36 dòng `da_lam/D8.doi_ten` và 0 dòng gỡ trong lượt đầu. Đặc tả ghi 35 lượt đổi tên ở đợt trước khi đóng băng. Số 36 ở đây lấy theo biên nhận từng dòng của log được cấp. Cột `con` dò tên cũ và `mat` phần lớn dò dữ liệu qua gói sao lưu theo `san7_wp2141.py:69–76`. |
| A3 | `not_run`. ADR-0072 đặt trọn bộ ca, đột biến, tự kiểm và `scripts/tl.py --selftest` sau approve trên đúng H. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 xét làn lưu trữ M8. B..T sửa hai tệp mã nên đi tiếp bước 2.
2. Bước 2 khớp khai báo `windows: required` của đặc tả và dòng mới chứa `subprocess` tại `ops/don_rac_test.py:1625`. Chốt **`required`** và dừng phân loại ở đây.
3. Phép đo Windows ở trạng thái `not_run` theo miễn của chủ kho ghi trong lease và đặc tả. M3(a) chưa có cặp B/T cùng máy nên chưa có tập ID cho (b) hoặc ca đỏ thuộc write set cho (c). Miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge cần ghi neo đúng T theo K6 và lease. Ràng buộc vận hành giữ tắt lịch hai máy đến sau merge và kiểm script bọc.

## NGOÀI RANH GIỚI

- Tên chứa ký tự tách dòng hoặc byte ngoài UTF-8, hay đường giữ có khoảng trắng ở biên, thuộc #2133. `git_ra`, `doc_giu` và hai lượt đọc worktree dùng decode thay byte lỗi, `splitlines()` hoặc `strip()`. CHỜ ĐIỀU PHỐI ĐO · So đường Git đăng ký và mục danh sách giữ ở mỗi dạng tên với một tên thông dụng.
- Các bố trí hiếm có gốc quét chồng nhau hoặc checkout nằm trong một ứng viên cha được gỡ theo đường độc lập của B thuộc #2133. CHỜ ĐIỀU PHỐI ĐO · Đo tách bố trí lồng trong thư mục thường, worktree cha và gói sao lưu cũ so với bố trí đồng cấp.
- Dời tay giữa hai lượt có thể để đăng ký trỏ về đường cũ. Bố trí `doi-cho-wt` trong San7 dừng khi Git đọc HEAD. Các gián đoạn hạ tầng khi Git đã dời nhưng chưa ghi lại đăng ký, hoặc lỗi đọc danh sách lần hai, cũng thuộc #2133. CHỜ ĐIỀU PHỐI ĐO · Đọc lại cả đường trên đĩa, đăng ký và biên nhận trong từng thời điểm lỗi.
- Đồng hồ máy nhảy, thao tác dời kéo dài quá 24 giờ và sửa hoặc thay thư mục đồng thời nằm ngoài các giả định nghiệm thu. Các đường phụ thuộc ghim theo tên cũ và dữ liệu chỉ còn trong gitdir sau khi gỡ thuộc các giới hạn đã duyệt của đặc tả.

## GHI NHẬN

ADR-0070 D8 đối chiếu trên đường gọi trực tiếp `may`: neo máy chủ, tuổi tệp, phiên app, danh sách giữ, ngưỡng 30 MB, sao lưu đọc lại khi bẩn và hạn gói 90 ngày. Theo ADR-0067, diff giữ phạm vi thao tác đã giao, không có thao tác E4 hay E5 mới. `QUYET-DINH.md` ghi quyết định của chủ kho về F02. Kết luận này neo đúng SHA T cho review mã trước push.

Các phép đo Python dùng `TMPDIR` trong sandbox. A1 dùng vị trí tạm mặc định vì môi trường sạch của `a1.sh`. Cả hai checkout sạch sau kiểm tra. Phiên làm việc ngoại tuyến.

KET_LUAN: approve
