verdict: approve
reviewed_sha: 06cc85ab324a6752bdba2467fb2cee4ec64f2c79
base_sha: c2bd2a89bdcf2641c8a816a8fa221de77752a7d9
spec_sha256: e52f70d61d649546c11199bc66f214e2426c44251a638fab355e9b17409cfde8

# Review mã wp2165 r2 g1 · ma/2

Cây của ứng viên T khớp với phép hợp nhất bản đã duyệt ở ma/1 và master B. Bản vá đóng băng áp lên B cũng cho đúng cây T. Các thay đổi từ master giữ đường chạy và hợp đồng kết quả của bộ kiểm dọn rác. Tổng mở **0 P0, 0 P1, 0 P2, 1 P3**.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Lớp | Mức | Nhãn | Bằng chứng trên T |
|---|---|---|---|---|
| F02 | `phan-loai-loi-va-trang-thai-tung-ung-vien` | P3 | **CHƯA VÁ** | Hai tệp giữ nguyên so với ma/1. `ops/don_rac.py:935–939` vẫn hoãn prune khi còn worktree mang dấu chờ thiếu `.git`, kể cả khi đăng ký đã khoá. `QUYET-DINH.md` ghi chủ kho duyệt đưa F02 vào nợ #2133. |

## FINDING

**F02 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien`** — Điều kiện hoãn prune vẫn rộng hơn lời khai G3 và `pham_vi_e`. Quét nhánh xử lý tên hỏng và còn hạn, đường xác thực lại khi đủ hạn, ảnh đăng ký đầu lượt giữ nhánh, và lần đọc cuối tại `ops/don_rac.py:698–732, 816–855, 917–939`. Chốt cuối chỉ xét dấu chờ và việc thiếu `.git`. Nó áp cho tên còn hạn, đủ hạn và hỏng. Worktree đã được gỡ thành công không còn trong danh sách đọc lại.

Trong kho tạm, tạo hai worktree mang tên chờ rồi dời gitfile của cả hai, sau khi khoá một worktree. `git worktree prune --dry-run --verbose --expire now` chỉ báo sẽ dọn đăng ký của worktree không khoá. Đăng ký đã khoá vẫn khiến script hoãn prune toàn kho, kéo theo việc hoãn dọn cả đăng ký đủ điều kiện. F02 giữ mức P3 theo quyết định ghi nợ #2133. Không có finding mới.

## BẢNG LỚP

| `class_slug` | Trạng thái ma/2 | Số xuất hiện Q3/Q4 | Bằng chứng quét |
|---|---|---|---|
| `moc-cho-tinh-tu-doi-ten` | F01 đóng từ lượt trước | 3 → 3 | Logic mốc và biên giống ma/1, m18a và m18c đạt trên T. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02 P3 mở | 3 → 3 | Quét nhánh chờ, tên hỏng, đủ hạn và lần đọc lại worktree, thêm phép đo prune ở trên. |
| `pham-vi-chot-giu-thu-muc` | Qua kiểm | 2 → 2 | Chốt D8 và danh sách giữ giống ma/1, m18d đạt. |
| `nghiem-thu-khong-phu-tung-chot` | Qua kiểm | 2 → 2 | Bản vá đóng băng dựng đúng cây T, bốn ca yêu cầu đạt, cả 15 điểm neo đột biến trên `packet_loop.py` còn khớp. |
| `xoa-tac-dong-dich-lien-ket` | Qua kiểm trong phạm vi | 2 → 2 | Đường kiểm đích và đường gỡ giống ma/1, giữ chứng cứ m18b lượt trước cho đích đã tồn tại và symlink gãy. |
| `ban-sao-luu-khong-phuc-hoi-du` | Qua kiểm | 2 → 2 | Đường tạo và đọc lại gói giống ma/1, m18e đạt trên T. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Qua kiểm trong phạm vi | 2 → 2 | Cửa neo giống ma/1, m18a kiểm dời và đọc lại dữ liệu. |
| `khoi-phuc-ten-tam-khi-do-kho-muon` | Qua kiểm trong phạm vi | 2 → 2 | Đường dời clone và worktree giống ma/1, m18a đạt. |
| `mo-ta-pham-vi-bo-kiem-trong-issue` | Qua kiểm | 2 → 2 | G6/G7, đăng ký ca và phạm vi bản vá giữ nguyên. |
| `mo-ta-ngoai-le-bo-boc` | Qua kiểm trong phạm vi | 2 → 2 | Điểm vào `may` giữ nguyên từ ma/1, áp ràng buộc kiểm script bọc của đặc tả. |
| `phan-giai-lenh-gia` | Qua kiểm | 2 → 2 | Bộ dựng Git cục bộ, gh giả và mẫu registry giống ma/1, bốn ca gọi riêng đạt. |
| `nhan-dang-loi-windows-m14` | Qua kiểm trong phạm vi Linux | 2 → 2 | Đường gỡ và các ca nền giữ nguyên từ ma/1. Chốt M3 bên dưới. |
| `chay-kho-khong-co-bien-ghi-ro` | Qua kiểm | 2 → 2 | m18a đối chiếu ảnh trạng thái và biên nhận trên T. |
| `neo-commit-bi-xoa-cung-clone` | Qua kiểm trong phạm vi | 2 → 2 | Cửa neo giống ma/1, m18d kiểm giữ commit mới chưa neo. |

Số xuất hiện kế thừa theo ADR-0069 Q3/Q4 và hồ sơ ma/1. Lượt approve giữ nguyên các số đếm. Bảng lớp JSON theo Q5 có dòng mở của F02.

## BẢNG ĐO

| Phép đo | Kết quả |
|---|---|
| HEAD và cha của T | HEAD đúng `06cc85ab324a6752bdba2467fb2cee4ec64f2c79`. Cha 1 đúng `49e5232635fa86d906b336bd465ecdf54fdd6260`. Cha 2 đúng `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`. |
| SHA-256 và lease | SHA-256 của `wp2165-r2.md` khớp đầu báo cáo, ma/1 và `spec_hash` của lease. `LEASE.yaml` đọc được có SHA-256 `f38196ce034a5d81530ad79aabd9c9b151706660467e522435783058a90d91b8`, lease `wp2165-r2-g1-antigravity`, đúng write set hai tệp và nền cấp lease `5cba795b41b7d0503b3f068064308a2226194e4a`. |
| Diff ma/1 → T trên hai tệp mã | Rỗng, mã thoát 0. |
| Diff B..T | Đúng `ops/don_rac.py` (+74/−15) và `ops/don_rac_test.py` (+370/−13). |
| Patch-ID ổn định | Cả `5cba795..49e5232` và `c2bd2a8..06cc85a` cho `e793dba96d3c28e6d44b9d9b36f5d7ea43f1535f`. |
| Cây hợp nhất | `git merge-tree --write-tree` với hai cha, mã thoát 0, cây `791f4b4319e5387ff853f9ae931c5d1d8ae85957` bằng cây của T. Ghi đối tượng Git vào thư mục tạm ngoài checkout. |
| A1, áp bản vá lên B | Bản vá có SHA-256 `f15643d0dfe1bb37c667539106428b7a5d02a460cf467099d8aea1b6d2b97f5b`. Mode và blob của cả hai tệp tại B/T khớp đặc tả. Dựng lại bằng index và kho đối tượng tạm cho `A1 DAT 791f4b4319e5387ff853f9ae931c5d1d8ae85957`. |
| `m18a_doi_ten_cho_va_chay_kho` | Mã thoát 0. |
| `m18c_bien_15_ngay_va_ten_cho_hong` | Mã thoát 0. |
| `m18d_sua_luc_cho_do_lai_d8` | Mã thoát 0. |
| `m18e_xoa_sau_cho_va_sao_luu_90_ngay` | Mã thoát 0. |
| Ruff F | `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` đạt bằng 0.17.8, đúng bản CI ghim. |
| Khoảng trắng | `git diff --check B T` mã thoát 0. |
| A3 và selftest trọn bộ | `not_run` ở ma/2. Điều phối chạy trên đúng SHA được duyệt theo ADR-0072. |

Bốn ca chạy đồng thời bằng `python3 -B ops/don_rac_test.py --mot-ca <tên>` trong `cay-kho`, Linux, Python 3.13.18 và Git 2.43.0. Checkout sạch sau kiểm.

### Tương tác với master mới

- Diff từ `5cba795b` đến B gồm `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`, `.github/workflows/ci.yml`, `ops/ci_duong_nhanh.py` và `ops/ci_duong_nhanh_test.py`. Mã dọn nạp `ops/lease_publish.py`, có cùng blob ở hai nền. Bộ test nạp `packet_loop.py` cho D5 và gọi `kiem-dong-wp` trong c22. So AST trên hai nền xác nhận năm hàm `_d5_*` và `cmd_kiem_dong_wp` giống nhau. Điểm vào CLI `kiem-dong-wp` giữ nguyên. Cả 15 chuỗi đích đột biến của bộ dọn trên `packet_loop.py` vẫn xuất hiện đúng một lần trên mỗi nền. Mã đăng ký ca, workflow lịch dọn và script lịch Windows cũng có cùng blob.
- So cấu trúc YAML, workflow chỉ sửa `chuan-bi` và `gate`. Phân loại cục bộ theo hai đường dẫn B..T, với PR vào master mặc định, trả `che_do=day_du`, `packet_loop=bo_qua` và `launcher=bo_qua`. Hai bước Python 3.11 cuối `gate` dành cho launcher sẽ nghỉ trên PR này. Bộ `don_rac_test.py` vẫn thuộc `MOI` và chạy đủ qua `gate-registry` với Python 3.12. Kiểm cấu hình Ruff của registry đạt trên cả hai phiên bản workflow.
- `kiem-merge` nay cần `--pr-lich-su`. K2 và K2b xét run `pull_request` của đúng PR/head/nhánh đích và K2 kiểm phiên bản workflow tại tip đích. T đã chứa B, blob `ci.yml` giống B và danh sách thay đổi workflow trong T..B rỗng. Đây là kiểm tại máy. Kết quả CI của PR trên T còn `not_run` trong lượt này.

## CHỐT WINDOWS

1. M3 bước 1 xét làn lưu trữ M8. B..T là thay đổi mã trong hai tệp Python, nên xét bước 2.
2. M3 bước 2 chốt **`required`**. Đặc tả khai `windows: required` và B..T thêm dòng gọi `subprocess.run` tại `ops/don_rac_test.py:1625`. Dừng phân loại ở bước 2.
3. Phép đo bản địa và CI Windows ở trạng thái `not_run`. Chưa có cặp B/T để đánh giá M3(a), rồi M3(b) và (c). Lease ghi chủ kho đã miễn đo Windows, CI Windows, `full_mutant_audit` và CI hậu merge cho kế hoạch này. Điều phối ghi lại miễn đúng SHA T theo K6. Giữ lịch dọn hai máy tắt cho tới sau merge và kiểm script bọc theo đặc tả.

## NGOÀI RANH GIỚI

- Tên có ký tự tách dòng hoặc byte ngoài UTF-8, đường giữ có khoảng trắng ở biên, các gốc quét chồng nhau và checkout lồng trong ứng viên cha thuộc phạm vi nợ #2133 đã nêu ở ma/1.
- Dời tay giữa hai lượt, gián đoạn giữa lúc Git dời worktree và ghi đăng ký, hoặc lỗi đọc danh sách worktree cuối lượt thuộc các bố trí hiếm của #2133.
- Đồng hồ máy nhảy, thao tác dời kéo dài quá 24 giờ và sửa hoặc thay thư mục đồng thời nằm ngoài giả định nghiệm thu. Kho ghim đường dẫn theo tên cũ và dữ liệu chỉ còn trong gitdir sau khi gỡ thuộc các giới hạn đã duyệt.

KET_LUAN: approve
