verdict: approve
reviewed_sha: 334ef0913b73d3e61a2f7abd5e77c5d6280132c7
base_sha: b890a24b26be7a3602904ea2f1eb4107c1aed50e
spec_sha256: b2ada46a22a1ba4c3d1f5db0fbfcc9af7a0d9ee939c4b1267c9b9a05b9fcc992
tree: cac001b7fe60dae61378c822b4c975dbfed80b5f
patch_sha256: c56119712d560b0627acc5a68679aa1815219602b839891573e08a40761e86de
luc: 2027-01-01T06:18:30Z

Packet wp2244 r4/g1 · review mã lượt ma/1 · Codex GPT-6, OpenAI, API với shell cục bộ.

T có đúng một cha B. Hai worktree sạch khi bắt đầu và sau phép đo. Băm đặc tả và bản vá khớp lời gọi. Bản đặc tả trên đĩa trùng từng byte với blob `bc7ff8b82fb889f6691bc32f36b15aaa8a88f1fe` ở commit đặc tả trong lease. M khớp SHA-256 `548c62e8365bb517e0205ef739d535c9bd87755338a4cbd7c99553ab1e991f51`. Lease là wp2244 r4/g1, khớp B, đặc tả, vai trò và hai đường dẫn được phép sửa.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt mã đầu tiên. `doi_chieu` của JSON là `[]` theo ADR-0069 Q5. Hai finding từ đặc tả lượt 4 vẫn mở trên T và giữ ID, slug, mức P3 trong biên nhận để K5 thấy đúng hai mục cần miễn.

| Finding | Nhãn | Kiểm độc lập trên T |
|---|---|---|
| F01 · `pham-vi-chon-bo-ci` · P3 | **CHƯA VÁ** | Registry ở B và T cùng blob `4571135e100e840d6424f5bc32faefcfdea8e910`. Gọi `doc_diff_chon` và `chon_bo` với diff chỉ có script bọc. PR đích `master` bỏ qua bộ, đích khác chọn bộ. Diff rỗng hoặc không đọc được cũng chọn bộ. Diff thật có tệp test nên bộ được chọn. Câu mô tả tổng quát ở đặc tả vẫn thiếu điều kiện. |
| F02 · `nghiem-thu-khong-phu-tung-chot` · P3 | **CHƯA VÁ** | `ops/don_rac_test.py:2936–2940` tạo thư mục rỗng ngoài gốc rồi gọi thẳng handler với loại `clone`. Ca chạy đạt, xác nhận `giu/may.lien_ket` và handler gốc không được gọi. Mô tả fixture trong đặc tả vẫn gọi đó là một clone. |

Hai mục giữ phạm vi đã chốt. Điều phối sẽ xin miễn neo SHA T theo ADR-0060 M1/K5.

## FINDING

**0 P0, 0 P1, 0 P2, 2 P3 còn mở từ đặc tả.** Lượt mã không phát sinh finding mới. A1 và A2 đạt theo phép đo trên T.

Với G1, `ops/don_rac_may_boc.py:186–215` đặt `a.hong` trước khi ném lại `Dung`, `OSError` hay `UnicodeError`. Khi vòng lịch bắt lỗi ở clone/worktree chưa có dấu chờ, danh sách `hong` của công cụ giữ mục chờ đủ hạn và thư mục thường trước handler. Chốt của wrapper giữ phần sót vẫn tới handler. Clone/worktree chưa chờ chỉ có thể đổi tên qua `doi_ten_hay_go`. Khi `hong` có mục, lượt dừng trước xoá nhánh, prune và gỡ sao lưu quá hạn. Lỗi thoát ra ở mục đủ hạn, thư mục thường, chế độ `--packet` hoặc ngoài ba loại được bắt ở vòng ứng viên sẽ kết thúc lượt. Xem `ops/don_rac.py:693–701, 749–793, 928–985, 989–1036, 1095–1119`. Theo G1, điểm bắt đầu của bất biến là lỗi bị ném lại. Lỗi đã được handler ghi rồi trả và mọi thao tác trước điểm ném nằm ngoài bất biến này.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Số lần xuất hiện Q4 | Phạm vi quét |
|---|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | — | Đóng từ đặc tả r2 | 3 | Clone, worktree, mục đủ hạn, thư mục thường, phần sót và thao tác sau vòng. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | — | Đóng từ đặc tả r3 | 4 | Lỗi thoát khỏi tiền kiểm/handler, lỗi đã xử lý, biên nhận và mã thoát M/T. |
| `nghiem-thu-khong-phu-tung-chot` | F02 | Mở P3 | 4 | Năm ca, đột biến mới và ba bảng đăng ký. Chênh lệch còn lại ở mô tả fixture ngoài gốc. |
| `xoa-tac-dong-dich-lien-ket` | — | Đã quét | 2 | Bộ liệt kê symlink, gốc phân giải, ngoại lệ worktree và callback gỡ. |
| `kho-muon-doi-tuong-khong-duoc-giu` | — | Đã quét | 2 | Alternates, gitfile, gốc được quét và đối chứng kho riêng. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Đã quét | 2 | Hai tuyến sao lưu, áp patch, byte tar, gói lệch và gỡ sau đổi tên. |
| `chay-kho-khong-co-bien-ghi-ro` | — | Đã quét | 2 | Mục biên nhận chạy khô, phần sót, biên nhận lúc dừng. |
| `neo-commit-bi-xoa-cung-clone` | — | Đã quét | 2 | HEAD, ref, stash, tag, blob, commit mồ côi và chốt trước gỡ. |
| `pham-vi-tham-quyen-xoa` | — | Đã quét | 2 | Write set, E4, điều kiện duyệt SHA và mốc chuyển lịch. |
| `pham-vi-chon-bo-ci` | F01 | Mở P3 | 0 | Diff thật, diff chỉ bọc, đích PR khác, diff rỗng và lỗi đọc. |

Số đếm lấy từ lịch sử kế thừa, các verdict đặc tả và hai mục sổ xét lại. Lượt mã này approve nên ADR-0069 Q4 không tăng số lần xuất hiện. Không có lớp tới lần thứ năm.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| 1. Cây và quyền thay đổi | Dựng cây bằng patch từ B. A1 in `DAT` với T và `DO` với B. Mode và blob hai tệp khớp đặc tả. Blob công cụ gốc ở B và T là `2583802d1ca5891f94890b302071bc61483c93ee`. |
| 2. Hậu quả của lỗi theo vị trí | `do-m-t.py` khớp log: clone hỏng cho M=0, T=3, T giữ clone đủ hạn phía sau, thư mục thường và phần sót. Mục đủ hạn mang tag riêng giữ ở cả hai (3/3). Lỗi quét thư mục thường cho M=0, T=3, T dừng trước clone và phần sót. Đã rà lịch, `--packet`, worktree và các nhánh sau vòng. **CHỜ ĐIỀU PHỐI ĐO** · Đặt thêm clone có thể đổi tên sau mục chờ có tag riêng và so tên cùng byte giữa M và T. |
| 3. Nguồn dùng chung | `r2244a` dựng kho mượn bằng `--shared`, kho đặt gitdir vào clone khác bằng `--separate-git-dir`, kiểm hai kho nguồn còn tại chỗ và đúng mã giữ. Clone đối chứng đổi tên và giữ đủ đường dẫn tệp/byte. Ba đột biến bỏ chốt nguồn, alternates hoặc gitfile bị giết. |
| 4. Gốc thật, nạp công cụ | `r2244b` đi qua CLI lịch cho clone không commit và phần sót có `.git`, gọi riêng guard ngoài gốc và kiểm chẩn đoán thiếu từng tên trong 12 tên. Ca đỏ với M đúng ở mã thoát của lượt lịch. **CHỜ ĐIỀU PHỐI ĐO** · Đo symlink và junction qua bộ liệt kê thật, kèm một worktree hợp lệ ngoài gốc clone. |
| 5. Yêu cầu REST và dựng gương | `r2244c` xác nhận đúng một GET với hai header, thân rỗng, POST/PATCH không gọi REST, lỗi REST chứa hai lý do, và ba tổ hợp kết quả/số lượt dựng gương. `urlopen` là giả lập. |
| 6. Neo Git, tuổi và biên nhận khô | `r2244d` đối chiếu hai danh sách `(trang_thai, ma)` của từng clone, yêu cầu đúng một mục và trạng thái kỳ vọng, hai mã thoát toàn lượt đều 3. Kiểm vật thể commit mồ côi còn trong gương và không ref nào chứa nó. |
| 7. Khôi phục và lỗi khi gỡ | `r2244e` kiểm byte `moi.txt` trong hai tar, áp `diff.patch` vào bản sạch, xác nhận tệp gói lệch và giữ byte ngoài index, phần sót qua khô/thật và byte khi rename ném lỗi. |
| 8. Độ phủ và lựa chọn CI | So từng ID, AST ca cũ, nội dung từng tuple đột biến và tự kiểm. Bộ phân loại test chọn bộ với diff thật. `loi_phu_thuoc()` trả danh sách rỗng. |
| 9. Biên nhận khi dừng | `r1997a` xác nhận lượt khô và lượt thật ghi `dung`, chốt giữ và mã 3 với công cụ gốc. `r2244b` đi đường bọc và kiểm trạng thái tới cả gốc clone thứ hai. Bố trí `thuong_hong` của script đo dừng trước mục đầu tiên nên không có biên nhận, đúng điều kiện `main` ở dòng 1110. |
| 10. Dòng nguồn của A2 và gộp thử | Tự chạy lại 20 đột biến bằng helper có sẵn. `gop-2245.log` do điều phối cung cấp ghi `merge-tree` rc 0 cho head #2251 `2e217797656bb60eed943e4274ee9897f30a28b0` và cây gộp `abc75f738f426988222809fbfc5ed4df202c7e41`. Kết quả gộp thử chỉ áp cho cặp được ghi trong log. |

## BẢNG ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8. Phiên xuất `TMPDIR="$PWD/tmp"`. A1 tự đặt lại môi trường bằng `env -i`, dùng `mktemp` mặc định và clone chia sẻ object. Quan sát được 25 MiB trong thư mục tạm lúc đo và 52 KiB lúc xong.

| Kiểm | Lệnh hoặc đầu vào | Kết quả tự đo |
|---|---|---|
| A1 dương | `bash a1.sh <cay-kho tuyệt đối> <B> <T> <patch tuyệt đối>` | **passed**, rc 0, `A1 DAT cac001b7fe60dae61378c822b4c975dbfed80b5f`. |
| A1 đối chứng | Cùng lệnh, thay T bằng B | **passed**, rc 0, `A1 DO`, cây nền `505e3e6bc915ff01df7fd21033c590ad5ad44200`. A1 phân biệt kết quả qua dòng in. |
| A2 diff M–T | `diff -u --label M --label T`, rồi `cmp` với diff giao và khối diff trong đặc tả | Diff rc 1 vì có thay đổi, hai phép `cmp` rc 0. |
| A2 phép đo M/T | `python3 -B ho-so/do-m-t.py <cay-kho/ops tuyệt đối> <M tuyệt đối>` | **passed**, rc 0, `cmp` với `ho-so/do-m-t.log` rc 0. |
| A2 ca riêng | `python3 -B ops/don_rac_test.py --mot-ca <ID>` tại T, sáu lệnh song song | **passed**, rc 0 cho `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244c_doc_github_va_guong`, `r2244d_cung_quyet_dinh_voi_cong_cu`, `r2244e_sao_luu_va_go` và `r1997a_gap_thu_muc_hong_thi_chi_doi_ten`. |
| A2 đối chứng với M | Ca `r2244b`, `DON_RAC_BOC=<M tuyệt đối>` | **failed theo kỳ vọng**, rc 3, `DO:r2244b_thu_muc_hong_va_lien_ket_ra_ngoai:rc=0 mong 3:`. |
| A2 đột biến | `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại T | **passed**, rc 0, `20 / 20` hạng `GIET`, không có dòng `XAU`. |
| Bảng đăng ký | Nạp hai tệp kiểm bằng `runpy`, so khoá, AST và các tuple | **passed**, rc 0. `CA` 120→125, `DOT_BIEN` 342→362, `TU_KIEM` 15→15. Không mất hay đổi mục cũ. |
| Ruff F | `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` | **passed**, rc 0, `All checks passed!`. |
| Write set | `git diff --check B T`, `git diff --name-only B T`, `git diff --numstat B T` | **passed**, rc 0. Hai tệp đúng lease, +228/−0 và +221/−4. Băm write set `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c`. |
| A3 | Bộ `ops/don_rac_test.py` đầy đủ, `scripts/tl.py --selftest`, CI Linux | **not_run** trong lượt review. Đây là các cổng sau approve theo đặc tả và ADR-0072. |

Classifier trả `sensitive`. Hai tệp, 449 dòng thêm nằm trong trần 6 tệp/450 dòng của ADR-0053. Neo land ADR-0053 và ADR-0055 có đúng tệp ở commit khai, vắng ở cha thứ nhất và nằm trên first-parent của B cùng `origin/master` cục bộ `08475d3f101e549b0a155354539a46307f27a98f`. Repo đầy đủ lịch sử. Độ mới từ xa của ref nằm ngoài phép đo offline.

## CHỐT WINDOWS

1. Bước 1 M3 không khớp vì diff là mã và ca kiểm.
2. Bước 2 khớp. Đặc tả khai `windows: required`, diff Python có dòng thêm chứa `os.name`, `pathlib` và `encoding=`. Dừng ở bước 2 với **`required`**. Hàm `_phan_loai_windows` trong `packet_loop.py` trả cùng kết quả.
3. M3(a) cặp B/T, M3(b) tập ID đỏ, M3(c) xử lý ca đỏ trong write set và CI Windows đều **not_run**, có miễn cấp kế hoạch. `full_mutant_audit` thuộc diện **required** theo M9 vì diff Python trong `ops/`, và **not_run** theo miễn cấp kế hoạch. Lease cũng ghi miễn CI hậu merge. Bằng chứng miễn cấp kế hoạch nằm ở đặc tả và lease, dẫn Issue #2100 comment 8148417511. Còn chờ ghi nhận các miễn tương ứng neo T. Sáu ca và 20 đột biến đo trong lượt này chạy trên Linux.

## NGOÀI RANH GIỚI

- Cả M và T nhận diện phần sót bằng tiền tố `.dang-xoa-`. Trong lượt áp dụng bình thường, một thư mục tên như vậy dưới gốc clone có thể bị gỡ dù thiếu bằng chứng sao lưu. Theo `ho-so/PHAN-2.md`, chủ kho đã chốt sửa ở phần 2 trước khi chuyển lịch sang T. Đây là hành vi chung của hai bản.
- Nợ #2133 gồm quét phụ thuộc dùng chung chỉ trong tập gốc được truyền, lỗi khi quét nguồn, đường dài, cờ chỉ đọc và callback `os.chmod`. Các lỗi đã được ghi rồi trả, kể cả ở nhánh gỡ phần sót, có thể để lượt tiếp tục ở cả hai bản.
- Việc đăng ký wrapper vào bảng phụ thuộc CI và đưa `chay-may.ps1` vào kho thuộc phần 2. Thao tác chuyển lịch của hai máy thuộc phần 3.

## GHI NHẬN

- Đọc mã cho thấy `r2244e` ghi fixture bằng `write_text` với xuống dòng mặc định rồi so byte LF trong tar. Ca có thể đỏ trên Windows do CRLF. **CHỜ ĐIỀU PHỐI ĐO** · Khi có lượt Windows, chạy riêng `r2244e` và đối chiếu byte fixture với byte trong tar.
- Phần mã dự kiến chạy xoá thật thuộc E4 theo lease. Diff giữ đúng hai tệp nghiệp vụ và ca kiểm, không chạm E5. Review neo T chỉ hoàn tất M-1. A3, các kiểm Linux trên head cuối, miễn neo SHA cho F01/F02 và các cổng tương ứng, cùng lần duyệt merge của chủ kho vẫn thuộc các bước kế tiếp.
