verdict: approve
reviewed_sha: ec4e3f8249374e3fd29aad70e6ef76d24dc6b732
T: d1ad7078040efb2830e48a557e5af4282d2bd50b
base_sha: 29fca3371366f1aa76cbd8a33228b6721a3329fc
master_sha: 3718d1d6d093b62e6dcca506a921bacb8dc0e3a8
spec_sha256: 9c532911aa3abd40c4737d12ec3fbe3d9ae1961eece98313be5b52b020f196ef
patch_sha256: 99c4fbc31d0908d3ac53b25512f62947663ea01c21b7f1f4dc977434976a7fba

# wp1997 r4 g1 · review mã ma/1

OpenAI Codex, họ model GPT, Codex CLI tại máy, transport local. Executor Antigravity, điều phối Claude. Review class `sensitive` theo lease và classifier. Phạm vi duyệt là bản vá `B..T` và phần đưa vào `master..H`.

## FINDING

0 finding mở ở P0, P1, P2 và P3. Ba điều nghiệm thu đã duyệt gồm mất dữ liệu so với B khi dọn clone/worktree dùng bình thường, mất biên nhận sau tác động và dừng, hoặc lời khai sai trong đặc tả. Đối chiếu mã và phép đo trong ranh giới này cho kết quả ở các bảng dưới.

## BẢNG LỚP

| `class_slug` | Kết quả ma/1 và bằng chứng | Số lần đã xuất hiện trước → sau ma/1 |
|---|---|---:|
| `kho-muon-doi-tuong-khong-duoc-giu` | Mục chờ sau G1 được giữ. Đổi tên kho cho mượn là giới hạn đã ghi của #1996. | 2 → 2 |
| `xoa-tac-dong-dich-lien-ket` | Bộ lập ứng viên ghi `D8.symlink` cho liên kết dưới gốc clone. Đường gỡ sau G1 bị chặn. | 2 → 2 |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 đã đóng ở đặc tả. Phạm vi bắt ngoại lệ khớp G1/G3 và ma trận lỗi H. | 4 → 4 |
| `nghiem-thu-khong-phu-tung-chot` | A1 đối chứng âm, bảng đăng ký, các ca A2 và phép đo đột biến nhắm đích. | 2 → 2 |
| `ban-sao-luu-khong-phuc-hoi-du` | Đường gỡ có thay đổi vẫn đọc lại bản sao trước khi gỡ. Hậu G1 chỉ gọi đường dời cho clone/worktree hợp lệ. | 2 → 2 |
| `chay-kho-khong-co-bien-ghi-ro` | `r1997a` kiểm cả chạy khô và áp dụng, gồm mục chốt, mục được giữ và lý do dừng. | 2 → 2 |
| `neo-commit-bi-xoa-cung-clone` | Kiểm neo máy chủ và chốt riêng trước gỡ nằm cùng đường với B. `m18d`, `r2162i` và ma trận G1 phủ các nhánh liên quan. | 2 → 2 |
| `pham-vi-chot-giu-thu-muc` | F02 đã đóng ở đặc tả. Thứ tự tới chốt giữ nguyên. Sau chốt, gác mục chờ và thư mục thường, rồi gác nhánh, prune và gói cũ. | 3 → 3 |
| `bien-nhan-lan-voi-chan-doan` | F03 đã đóng ở đặc tả. `r1997c` và 18 bố trí luồng H kiểm thứ tự xuất, fd 2 đóng/gộp và hai đích. | 1 → 1 |
| `ma-thoat-khi-ghi-luong-loi` | F04 đã đóng ở đặc tả. Phép đo H phân biệt mã tiến trình khi ghi lỗi với `dung.ma`. | 1 → 1 |

Nguồn lịch sử là mục `hinh_dang_ke_thua` và các verdict đặc tả trong [ho-so](ho-so). ADR-0068 và ADR-0069 Q2–Q5 áp dụng xuyên suốt các lượt. Ma/1 có 0 lớp tái xuất, 0 lớp mới và 0 lớp mở. Chưa có chuyển tiếp giữa hai lượt review mã để tính tỷ lệ đóng lớp. JSON Q5 dùng `findings: []`, `bang_lop: []` và `doi_chieu: []` cho lượt mã đầu tiên.

## BẢNG SĂN

| Hướng | Đối chiếu và bằng chứng |
|---|---|
| 1. Cây đóng băng và hai cha của H | H có hai cha theo thứ tự T, master. T có đúng một cha B. A1 dựng cây từ B cộng bản vá và khớp toàn cây T cùng hai blob/mode. Đưa B vào chỗ T cho `A1 DO`. |
| 2. Tác động trước và sau G1 | `lenh_may` giữ thứ tự worktree rồi các thư mục được sắp tên trong từng gốc clone. Trước chốt gọi các hàm như B. Sau chốt, mục chờ đủ hạn và thư mục thường ghi `giu/D8.doc_loi`. Lời gọi tiếp cho clone/worktree chưa chờ có `p_goc=None`, chỉ tới `git worktree move` hoặc `os.rename` sau các chốt cũ. Lệnh dừng cuối vòng chặn `update-ref -d`, `worktree prune` và dọn gói. `r1997a` kiểm clone đủ hạn đứng trước, clone dời được, và mục chờ, thư mục thường, nhánh, gói đứng sau. [Mã](cay-kho/ops/don_rac.py#L733) |
| 3. Biên của G1/G3 | Chỉ bọc lời gọi `xu_ly_git` cho clone/worktree chưa chờ, bắt `Dung`, `OSError`, `UnicodeError` và ném lại khi có `--packet`. Lý do giới hạn 300 ký tự, cuối lượt có số lượng và tối đa 5 đường dẫn. Lỗi đọc HEAD lộ trước `--giu`, còn lỗi index/tag trong bố trí đo lộ sau. Các đường tự trả `D8.neo`, `D8.dau`, `D8.cho_xoa` và lỗi dời worktree vẫn đi tiếp như B. `m12f`, `m13b` và ma trận 12 hàng xác nhận. [Ma trận H](tmp/do-chot-g1-H-tu-chay.log) |
| 4. Tác động và lúc ghi biên nhận | Gỡ/dời thành công thêm mục ngay sau thao tác, các đường xử lý lỗi thao tác dự kiến thêm mục `loi`. Khi `kiem_moi_truong` hoặc `lenh_may` ném `Exception`, `main` ghi `dung` và xuất biên nhận nếu lệnh là `may` và đã có mục. `r1997c` kiểm `Dung` và `ValueError` sau tác động, `m12f` kiểm dừng sớm chưa có mục. [Mã](cay-kho/ops/don_rac.py#L1095) |
| 5. Luồng, mã và hai lệnh còn lại | `_utf8` cấp luồng bỏ đi khi fd 2 đóng. Tệp biên nhận được đóng hoặc stdout được xả trước traceback và dòng dừng. `nhanh/pr` trả mã `Dung` như B và ném tiếp ngoại lệ khác. Parse ở trước khối G4. Đích tốt với fd 2 mở/đóng/gộp trả 3 khi dừng trong ma trận. `/dev/full` cho mã 120 mặc định và 1 khi không đệm như đoạn *Mã thoát*. [Luồng H](tmp/do-luong-H-tu-chay.log) |
| 6. Nội dung bản gộp | `git diff --unified=0` cho cùng chuỗi dòng thêm/bớt theo từng tệp giữa hai dải. `git diff --exit-code` loại đúng hai tệp cho rc 0 trên `master..H`. Blob mã sản phẩm của H trùng T `2583802d1ca5891f94890b302071bc61483c93ee`. Bảng `CA`, `DOT_BIEN`, `TU_KIEM` của H giữ nội dung và thứ tự tương đối của cả T lẫn master. Chỗ gộp ở cuối `DOT_BIEN` giữ hai mục `r2209_*` và 14 mục r1997. |
| 7. Tác động của #2222 lên G6 | `GIT_CONFIG_PARAMETERS` trong `ENV_GIT` tác động vào các lệnh Git của bộ kiểm. `chay_dot_bien` rẽ nhánh mới riêng cho mã đích `don_rac_test`. Cả 14 mục của wp1997 vẫn đi đường đích `don_rac` cũ. Hai ca `r1997*` và `m12f` đạt trên H. Hai đột biến `r2209_*` bị `x23` giết do thiếu đúng cấu hình dự kiến. [Bộ kiểm](cay-kho/ops/don_rac_test.py#L3360) |
| 8. Hai nơi đọc biên nhận theo ADR-0070 D10 | `thu_don_rac` bỏ biên nhận JSON của `may` có `dot=null` ở bước 3. `_d5_don_rac` kiểm đúng tập khóa và đòi đợt 1, 2. Biên nhận dừng của `may` phục vụ chẩn đoán tại máy. [Bộ thu](cay-kho/ops/kiem_dong_wp_gate.py#L486) · [Cổng D5](cay-kho/.claude/dev/packet_loop.py#L4506) |

## BẢNG ĐO

| Phép đo | Kết quả và neo |
|---|---|
| Định danh local | Cây H `92e33cc13bbe2926e6bc5645528f0a079448d9b5`, T `8e95cfa4a41627421c02d36bc5aab1546b772dda`, master `55edba56572695a804b65c0402c8ce9dcc883668`, B `9c7fe48aeb90b43d87f4d3b590429a1c68508364`. Cây commit mẫu `f0127377600ca6ecbcd066376e80f1b6dd38b618` trùng cây T. SHA-256 tệp đặc tả và blob trong lease trùng nhau. Băm bản vá khớp đặc tả. |
| A1 | `bash a1.sh <cay-T tuyệt đối> <B> <T> <bản vá tuyệt đối>` rc 0, `A1 DAT 8e95cfa4a41627421c02d36bc5aab1546b772dda`. Đối chứng dùng B thay T rc 0, `A1 DO` với cây có là cây B và cây mong đợi là cây T. [Log A1 giao trước](do-san/a1.log) |
| A2 từng ca trên H | `python3 -B ops/don_rac_test.py --mot-ca <ca>`, song song tối đa 4 tiến trình. Cả 15 ID trong A2 và `x23_tat_auto_maintenance_va_gc_trong_env_git` trả rc 0, tổng 16/16. |
| A2 đột biến trên H | `python3 -B ../db-a2.py <đặc tả tuyệt đối>` rc 0. 85/85 đột biến có ca đích bị phân hạng `GIET` trên tổng 342, gồm 14/14 đột biến wp1997. 15/15 tự kiểm phân hạng đạt. Log tự chạy khớp từng byte với log điều phối. [Tự chạy trên H](tmp/dot-bien-H-tu-chay.log) · [Log giao](do-san/dot-bien-H.log) |
| Đột biến #2222 trên H | Gọi `chay_dot_bien` cho hai mục `r2209_*`, rc 0 của phép kiểm. Cả hai phân hạng `GIET` với `DO:x23_tat_auto_maintenance_va_gc_trong_env_git`, báo `maintenance.auto` phải là `false` hoặc `gc.auto` phải là `0` tương ứng. |
| Log điều phối và đăng ký | Các bộ đếm `CA / DOT_BIEN / TU_KIEM` của B, T, master, H lần lượt là 117/326/15, 119/340/15, 118/328/15, 120/342/15. Cả 355 neo T và 357 neo H xuất hiện đúng một lần và có ca đích. Log giao có đúng 119 ID T và 120 ID H, tất cả rc 0. Log đột biến T báo 85/85 trên 340 và 15/15 tự kiểm. [Ca T](do-san/ca-T.log) · [Ca H](do-san/ca-H.log) · [Đột biến T](do-san/dot-bien-T.log) |
| G1 và luồng trên H | Chạy `ho-so/do-chot-g1.py` và `ho-so/do-luong.py` bằng `python3 -B`, trỏ mã H, cả hai rc 0. Tương ứng 12 và 18 hàng khớp từng byte với log H giao trước và log T cạnh đặc tả. [G1](tmp/do-chot-g1-H-tu-chay.log) · [Luồng](tmp/do-luong-H-tu-chay.log) |
| Ruff và kiểm diff | `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` trả rc 0 và `All checks passed!` trên H, T. `git diff --check` trên `master..H`, `B..T` đều rc 0. |
| Write set và ADR-0053 | Hai dải đều đúng hai đường dẫn trong lease. `ops/don_rac.py` +37/−6 và `ops/don_rac_test.py` +74/−0. Băm write set khớp lease. Số đo 2 tệp, 111 dòng thêm đạt cả trần cũ 3/300 và trần ADR-0053 6/450. OID land của ADR hiện diện trên first-parent của master cục bộ. |
| A3, selftest và CI Linux | `not_run` trong lượt review theo ADR-0072. Log ca chạy trước do điều phối giao là bằng chứng của các lần chạy riêng đã nêu. |

## CHỐT WINDOWS

`windows: ec4e3f8249374e3fd29aad70e6ef76d24dc6b732 required`

Ở bước 1 của ADR-0060 M3, H thuộc nhánh mã. Bước 2 khớp do dòng mới có `encoding=` trong tệp Python và đặc tả khai `windows: required`. Dừng phân loại tại bước 2.

Đo trên máy Windows, CI Windows và full mutant audit có miễn của chủ kho, trạng thái `owner_waived` và `not_run` tại H. Miễn CI hậu merge cũng được ghi trong đặc tả và lease. Neo H trong verdict này là ghi nhận phạm vi review cục bộ. [Chỉ thị miễn trong hồ sơ](wp1997-r4.md#nguon_cap_viec-và-mốc)

## NGOÀI RANH GIỚI

- Đổi tên kho cấp đối tượng có thể làm hỏng đường dẫn alternates của kho mượn. Đây là giới hạn đặc tả, thuộc #1996.
- Đích biên nhận hỏng, fallback sang stdout, ngắt ngoài `Exception` và prune không tạo mục là các giới hạn đã ghi. Hai bố trí tệp hỏng và stdout `/dev/full` có bằng chứng trong log H.
- #2133 — **CHỜ ĐIỀU PHỐI ĐO** nếu cần định lượng bố trí hiếm: so biên nhận tệp và stdout khi một đường dẫn chứa byte ngoài UTF-8, và đối chiếu với đường dẫn UTF-8 bình thường.

## GHI NHẬN

- Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8. Snapshot cuối của bốn checkout giữ đúng HEAD/cây, status không có thay đổi tracked hoặc untracked thường. Snapshot có cả ignored phát hiện một `.pyc` đã có ở H từ trước lượt này. So với bản biên dịch từ nguồn H vào vùng tạm, cache khớp từng byte. Snapshot chỉ kiểm trạng thái quan sát được.
- Thao tác review cục bộ chỉ đọc các checkout trong sandbox ở chế độ workspace-write. Phép đo dùng gương Git và phản hồi Issue giả tại máy. Phạm vi quyền E4 và hồ sơ miễn theo ADR-0067 được ghi tại lease. Cổng hậu merge của ADR-0070 nằm ngoài lượt ma/1.
- `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json` trả rc 0 và in `kiem-verdict HỢP LỆ: wp1997 ma-1 ket_luan=approve`. Bản JSON tại đường dẫn kết quả khớp từng byte với `ma-1.json`.
