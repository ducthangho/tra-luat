verdict: approve
reviewed_sha: 2fd66cc19d5e4482d8d3d4474d55b76319e1a3d1
spec_sha256: 9c532911aa3abd40c4737d12ec3fbe3d9ae1961eece98313be5b52b020f196ef

## ĐỐI CHIẾU LƯỢT TRƯỚC

**F04 · ĐÃ VÁ THẬT** (`ma-thoat-khi-ghi-luong-loi`). Đã khớp commit, SHA-256 tệp trên đĩa và blob tại commit trước khi đo. Tự chạy `do-luong.py` trên B và T, mỗi cây 18 tổ hợp, rc của script 0 và cả hai log khớp từng byte với log cạnh đặc tả. Khi fd 2 trỏ `/dev/full` và đích tốt, mã tiến trình B/T là 120 mặc định và 1 khi không đệm. T giữ JSON với `dung.ma=3` ở cả stdout lẫn tệp. Khi stdout trỏ `/dev/full`, B không ghi khi dừng và trả 3/3, T thử ghi và trả 120/1. Đối chứng fd 2 mở riêng, đóng và gộp đều trả 3/3. Đoạn *Mã thoát* áp điều kiện ghi được cho G1–G4 và bảng, phân biệt mã tiến trình với mã trong biên nhận. [B](tmp/do-luong-B-l5.log) · [T](tmp/do-luong-T-l5.log)

## FINDING

Không có finding P0, P1 hay P2 trong ba điều nghiệm thu. F04 đã đóng. Các giới hạn ảnh hưởng đến việc đọc kho và các bố trí chưa đo được ghi bên dưới.

## BẢNG LỚP

| `class_slug` | Kết quả lượt 5 | Kế thừa + L1 + L2 + L3 + L4 + L5 |
|---|---|---|
| `kho-muon-doi-tuong-khong-duoc-giu` | Giữ mục chờ sau G1. Việc đổi tên kho cấp vẫn có thể làm gãy đường alternates, thuộc giới hạn #1996. | 2 + 0 + 0 + 0 + 0 + 0 = 2 |
| `xoa-tac-dong-dich-lien-ket` | Loại symlink ở bước lập ứng viên, không vào đường gỡ sau G1. Đích biên nhận bị trỏ nhầm ghi ở ngoài ranh giới. | 2 + 0 + 0 + 0 + 0 + 0 = 2 |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 đã đóng ở L3. Định nghĩa G1 và mười hàng lỗi/chốt khớp mã và phép đo. | 2 + 1 + 1 + 0 + 0 + 0 = 4 |
| `nghiem-thu-khong-phu-tung-chot` | Đối chiếu cây, CA, đích đột biến, mốc chạy A3 và log bằng chứng. | 2 + 0 + 0 + 0 + 0 + 0 = 2 |
| `ban-sao-luu-khong-phuc-hoi-du` | Đường xoá vẫn đọc lại bản sao trước khi gỡ. Sau G1 còn đường đổi tên giữ nguyên nội dung, không tạo hay dọn gói. | 2 + 0 + 0 + 0 + 0 + 0 = 2 |
| `chay-kho-khong-co-bien-ghi-ro` | `r1997a` phủ chạy khô và thật. Biên nhận dừng có mục chốt và lý do. | 2 + 0 + 0 + 0 + 0 + 0 = 2 |
| `neo-commit-bi-xoa-cung-clone` | Đối chứng `thu-tu`, `thu-tu-doi-chung`, `ref-thieu`; neo trước đường đổi tên và chốt riêng trước đường gỡ. | 2 + 0 + 0 + 0 + 0 + 0 = 2 |
| `pham-vi-chot-giu-thu-muc` | F02 đã đóng ở L2. Xoá đúng điểm xét trước G1, rồi chặn gỡ mục chờ, thư mục thường, nhánh, metadata worktree và gói cũ. | 2 + 1 + 0 + 0 + 0 + 0 = 3 |
| `bien-nhan-lan-voi-chan-doan` | F03 đã đóng ở L4. Kiểm fd 2 đóng, gộp, hỏng, cả hai đích và cả hai chế độ đệm. | 0 + 0 + 0 + 1 + 0 + 0 = 1 |
| `ma-thoat-khi-ghi-luong-loi` | F04 đóng ở L5. Phân biệt mã của Python và `dung.ma`, đối chiếu các đường lỗi ghi/xả. | 0 + 0 + 0 + 0 + 1 + 0 = 1 |

Tổng 10 lớp theo dõi, 8 lớp kế thừa, 0 lớp xuất hiện ở L5, 0 finding mở ở cả bốn mức. Tỷ lệ đóng lớp lần lượt 1/2, 1/1, 1/1, 1/1 qua bốn chuyển tiếp. Q4 không chạm ngưỡng năm lần của một lớp hoặc hai chuyển tiếp liên tiếp dưới 50%. Bảng JSON Q5 chỉ có dòng đóng cho lớp F04, lớp mở ở L4.

## BẢNG SĂN

| Hướng | Đối chiếu và kết quả |
|---|---|
| 1. Tiền tố trước G1 và đường gỡ sau G1 | `lenh_may` lập cùng danh sách: worktree trước, rồi các con đã sắp tên trong từng gốc clone. Vẫn gọi cùng hàm ở cùng vị trí tới chốt đầu tiên. B dừng ở ngoại lệ; ở T, mục chờ đủ hạn và thư mục thường đi vào nhánh ghi `giu/D8.doc_loi`. Mục chờ non hạn hay sai tên tiếp tục nhận `D8.cho_xoa`. Lời gọi còn lại không có `p_goc`; `xu_ly_git` chọn đích dời có tên mới, kiểm trùng đích, rồi `git worktree move` hoặc `os.rename`. Gác cuối vòng chặn `update-ref -d`, `worktree prune` và gỡ gói sao lưu. `r1997a` kiểm a0 trước chốt, d0/t0/nhánh/gói sau chốt và c1 vẫn dời khi làm thật. Không thấy thêm đường xoá mục nào so với B trong một lượt đối chứng. |
| 2. Biên phân loại G1/G3 và danh sách giữ | Chỉ nhánh clone/worktree chưa mang dấu chờ bọc `xu_ly_git` trong ba kiểu ngoại lệ. Có `--packet` thì ném lại. Nhánh đủ hạn và thư mục thường ở ngoài `try`. `HEAD` và danh sách nhánh cục bộ đọc trước `--giu`; kiểm index và tag diễn ra sau. `D8.neo`, `D8.dau`, `D8.cho_xoa`, `D8.giu` và `loi` do hàm tự ghi rồi trả về. Ma trận chạy lại khớp 10 hàng đặc tả và hai hàng đích tệp hỏng. Worktree khoá cho 4, vẫn xoá b ở cả hai cây. |
| 3. Vị trí tác động và biên nhận khi dừng | Trên T, cả nhánh `Dung` và `Exception` khác trong `kiem_moi_truong/lenh_may` đều qua điều kiện `may` + `muc` có phần tử. Đổi tên và xoá thành công ghi ngay mục tương ứng; đường gỡ dở bắt `OSError` và ghi `loi`. `b-truoc-loi` và `b-sau-loi` xác nhận phạm vi tác động theo thứ tự, thêm JSON có `dung.ma=3` trên T. Ngoại lệ ngoài `Dung` có đối chứng ở `r1997c`. Chưa thấy đường mất biên nhận sau tác động ngoài các ngoại lệ đã ghi, gồm prune không có mục, đích hỏng và ngắt ngoài `Exception`. |
| 4. Mã thoát và thứ tự luồng | `ghi_bien_nhan` ghi tệp hoặc ghi/xả stdout trước `traceback.print_exc()` và `DỪNG`. `_utf8` xử lý fd 2 đóng trước parse, riêng `nhanh/pr` vẫn ném lại ngoại lệ ngoài `Dung`. Khi hai luồng gộp, `Dung` đặt dòng dừng ngay sau JSON. Với ngoại lệ khác, traceback thuộc phần chẩn đoán sau JSON và đứng trước dòng dừng theo G4. Đối chiếu F04 bằng 18 tổ hợp mỗi cây và `do-bo-tri` ở cả hai chế độ. |
| 5. Lỗi ở B và công cụ bọc | B đo lại cả HEAD hỏng, gitfile hỏng và kho chưa commit: mã 3, vắng z trong kết quả xét, không JSON. Với HEAD hỏng và làm thật, a đã dời trên B, z vẫn tên cũ. T ghi cả ba mục và dời z ở ca làm thật. Log có bọc của B/T cho cùng mã, thứ tự và trạng thái ở 12/12 bố trí. Kết quả có bọc là từ log giao. |
| 6. Hai bên đọc `don_rac.v1` | `thu_don_rac` bỏ `may` có `dot=null` dù có hay không `packet`. Không lấn biên nhận đợt 1 hợp lệ trong đối chứng. `_d5_don_rac` bác bản mang khoá `dung` vì không đúng tập khoá và không có đợt 1/2. Đúng vai trò D10 của ADR-0070. `doc-bien-nhan.py` chạy lại khớp log giao. |
| 7. G6 và độ phủ A2 | Hai ca mới, 14 đột biến mới, trong đó hai đột biến nhắm `m12f`. So cả nội dung và thứ tự phần giữ lại của ba bảng B/T; 355 neo ở T đều duy nhất, mọi ca đích tồn tại. A2 chạy đủ 15 ca riêng, tất cả rc 0. |
| 8. Kho cho mượn ở ngoài gốc dọn | Probe `dung_chung --ap-dung` xác nhận việc dời nguồn làm mục mượn đổi kết luận khi xét. Probe chỉ dùng `rev-parse HEAD`, không chứng minh đối tượng còn đọc được. **CHỜ ĐIỀU PHỐI ĐO** đặt một clone hỏng trước clone nguồn, giữ clone mượn tạo bằng `git clone --shared` ngoài gốc dọn và so `git cat-file` B/T trước/sau. Giới hạn đã ghi thuộc #1996. |
| 9. Các bố trí hiếm của đường ra | **CHỜ ĐIỀU PHỐI ĐO** đích `--bien-nhan` trùng tệp có dữ liệu trực tiếp hoặc qua liên kết, so byte trước/sau với đích tách riêng. Với tên file chứa byte không mã hoá UTF-8, đối chiếu tệp biên nhận và stdout. Với gốc lặp sau `resolve`, so số mục chốt và số đường dẫn chẩn đoán với hai gốc độc lập. |

## BẢNG ĐO

| Đo | Lệnh, kết quả và neo bằng chứng |
|---|---|
| Danh tính | `git rev-parse HEAD`, `sha256sum` trên tệp và trên blob từ `git show`. Cây đặc tả `48a96acb947b6f0d1a86f6fd7ccc669dc41bf51f`; B `29fca3371366f1aa76cbd8a33228b6721a3329fc`, cây `9c7fe48aeb90b43d87f4d3b590429a1c68508364`; T mẫu `f0127377600ca6ecbcd066376e80f1b6dd38b618`, cha là B. SHA-256 bản vá `99c4fbc31d0908d3ac53b25512f62947663ea01c21b7f1f4dc977434976a7fba`. |
| A1 | `bash a1.sh <đường dẫn tuyệt đối cay-T> <B> <T> <đường dẫn tuyệt đối bản vá>` rc 0, `A1 DAT 8e95cfa4a41627421c02d36bc5aab1546b772dda`. Khớp `do-san/a1.log` từng byte. A1 dựng lại toàn cây và xác minh hai blob/mode đúng bảng. [Log](tmp/a1-l5.log) |
| A2 ca riêng | Từ T, chạy song song `python3 -B ops/don_rac_test.py --mot-ca <ca>` cho đúng 15 ID trích từ A2, 15/15 rc 0. `python3 -m ruff check --no-cache --select F` trên hai tệp T và `git diff --check B T` đều rc 0. [Ca](tmp/a2-l5.log) |
| A2 đột biến và tự kiểm | Từ T chạy `python3 -B <đường dẫn db-a2.py> <đường dẫn đặc tả>`, trích ID từ A2. Rc 0, 85/85 đột biến có ca đích bị giết đúng lý do, gồm 14/14 đột biến mới, và 15/15 tự kiểm phân hạng. Cả 15 ca có đột biến đích. Log khớp bản giao từng byte. [Log](tmp/dot-bien-l5.log) |
| Bảng đăng ký và log 119 ca | `runpy.run_path` đọc bảng từ B/T, rồi đối chiếu phần giữ lại theo thứ tự. `CA` 117 → 119, `DOT_BIEN` 326 → 340, `TU_KIEM` 15 → 15, mất 0 mục; cả 355 neo duy nhất. 119 ID và 119 mã 0 của log giao khớp đúng tập `CA` T. [Đăng ký](tmp/registry-l5.log) · [Log giao](do-san/ca.log) |
| Ma trận G1 | `python3 -B cay-kho/ops/specs/wp1997/do-chot-g1.py <don_rac.py>` rc 0 trên mỗi cây. Cả 12 hàng mỗi cây khớp log ghim từng byte. Không đổi trạng thái còn/mất của b giữa hai cây. [B](tmp/do-chot-g1-B-l5.log) · [T](tmp/do-chot-g1-T-l5.log) |
| Luồng và mã | `python3 -B cay-kho/ops/specs/wp1997/do-luong.py <don_rac.py>` rc 0 trên mỗi cây. 18/18 hàng mỗi cây khớp log ghim từng byte, gồm stdout hỏng và hai chế độ đệm. [B](tmp/do-luong-B-l5.log) · [T](tmp/do-luong-T-l5.log) |
| Bố trí | `python3 -B cay-kho/ops/specs/wp1997/do-bo-tri.py <don_rac.py>` rc 0 trên B/T, có và không có `PYTHONUNBUFFERED`. a/b/z, khả năng đọc commit riêng và trạng thái gói cũ giống giữa hai cây trong 11/11 bố trí. T có thêm JSON ở b-truoc-loi, b-sau-loi, dung-stderr và dung-stderr-doi-chung. `stdout-full`, `dung-stderr` và `tep-loi-stderr` đổi 1 sang 120 khi dùng đệm mặc định. [B](tmp/do-bo-tri-B-l5.log) · [T](tmp/do-bo-tri-T-l5.log) · [B mặc định](tmp/do-bo-tri-B-l5-dem.log) · [T mặc định](tmp/do-bo-tri-T-l5-dem.log) |
| CLI gốc và bộ bọc | `python3 -B cay-kho/ops/specs/wp1997/do-goc-va-boc.py <don_rac.py>` không bọc, rc 0 trên B/T. Từng cây khớp 12/12 kết quả log giao sau chuẩn hoá thời lượng, tên tạm và dòng rút gọn chẩn đoán. Log giao có bọc khớp B/T ở 12/12, gồm 10 lượt khô, 2 lượt thật. Chạy lại với bộ bọc là `not_run`, không có tệp bộ bọc trong đầu vào. [Gốc B](tmp/do-goc-va-boc-B-l5.log) · [Gốc T](tmp/do-goc-va-boc-T-l5.log) · [Bọc B](do-san/do-B-boc.log) · [Bọc T](do-san/do-T-boc.log) · [Đối chiếu](tmp/doi-chieu-log-l5.log) |
| Hai bộ đọc và phân loại | `python3 -B doc-bien-nhan.py` rc 0. Cả bốn quan sát collector/D5 và phân loại Windows M3/M9 khớp log giao từng byte. [Log](tmp/doc-bien-nhan-l5.log) |
| Kích thước | `git diff --numstat B T` cho `ops/don_rac.py` +37/−6 và `ops/don_rac_test.py` +74/−0. Hai tệp đúng write set, 111 dòng thêm. Một token ADR-0053. OID `8ab100793df9831505f495543a74044b91c2c9ab` có tệp ADR, cha đầu thiếu, OID nằm trên first-parent của ref `origin/master` cục bộ trong checkout không shallow. Độ mới của ref từ fetch là `not_run` do offline, nên lấy trần dự phòng 3 tệp/300 dòng. Diff cũng dưới trần 6 tệp/450 dòng. |
| A3 | `not_run` theo ADR-0072 và đặc tả. Trọn bộ 119/340/15, `tl.py --selftest` và CI Linux thuộc đợt sau approve trên chính SHA ứng viên thật. |

## CHỐT WINDOWS

1. M3 bước 1. Hai tệp Python vận hành trong `ops/`, ngoài làn lưu trữ M8.
2. M3 bước 2. Đặc tả khai `windows: required`, diff cũng thêm dòng mã chứa `encoding=`. Dừng ở bước này với **required**. Máy phân loại trả cùng kết quả.
3. M9 độc lập, áp vì diff chạm `ops/**/*.py`. Đo Windows, CI Windows, full mutant audit và CI hậu merge đều `not_run` theo miễn ở cấp kế hoạch trong hồ sơ giao, #2100 comment 8148417511. Hồ sơ còn mốc neo lại từng miễn trừ đúng bước/mã cổng và đúng SHA ứng viên thật, gồm K6/K7 khi áp. Miễn ở cấp kế hoạch giữ nguyên phân loại M3/M9. ADR-0062 N1 áp mặc định cho packet chưa merge, đặc tả không cần lặp token của M10.

## NGOÀI RANH GIỚI

- #2133 nhận bố trí hiếm về gốc clone lặp hoặc alias, đường dẫn worktree của porcelain cần quote, tên có byte ngoài UTF-8 và đích biên nhận trỏ nhầm tệp đang chứa dữ liệu. Các bố trí có đối chứng chưa đo được ghi ở BẢNG SĂN.
- Fallback tệp biên nhận hỏng sang stdout, đọc GitHub khi thiếu `gh`, đo theo lô, đường dài/gỡ dở Windows và tháo bộ bọc thuộc phần việc kế tiếp. Giữ kho cấp đối tượng thuộc #1996. `KeyboardInterrupt`, bị giết và phần metadata riêng của `worktree prune` thuộc Giới hạn đã biết.

## GHI NHẬN

- Ranh giới có loại trừ một hậu quả đáng kể với cách dùng Git bình thường. Clone tạo bằng `git clone --shared` có thể mất khả năng đọc đối tượng khi T dời clone cấp ở sau một chốt G1. B đã dừng trước khi dời. Có thể cần đổi tên lại hay sửa alternates mới đọc được commit. Đây là việc ở #1996, đã nêu trong Giới hạn đã biết. Bố trí đo trực tiếp đối tượng đang chờ ở BẢNG SĂN.
- E4 phù hợp vì packet thay quyết định của lệnh có thể xoá thật trên máy. Diff không thay thẩm quyền E5. Đồng ý bắt đầu #1997 và giữ tại máy khác mốc duyệt băm, cấp lease và duyệt merge neo SHA theo ADR-0067 QĐ2/4/5. Dữ liệu offline không xác minh readback của chủ kho hay miễn theo SHA ứng viên.
- ADR-0069 Q2/Q3. Hồ sơ giao đếm r1 2/2 lời gọi kể cả lần đứt, r2 và r3 mỗi revision 1/2, r4 hiện 2/2 theo đường thu hẹp. Chưa có vòng review mã. Sổ `so-thu-hep.yaml` ghi bỏ fallback G5, sửa biên nhận trong G4 và giao G5 sang packet kế nhiệm. Lượt cuối approve không cần revision mới. Ba sổ xét lại và bốn bản ghi trước có trong cây giao. Các sổ cục bộ dùng đường dẫn tương đối, chưa có readback để xác nhận neo comment theo Q6.
- Codex, họ GPT, phiên review độc lập qua shell cục bộ trên Linux x86_64, CPython 3.13.18, Git 2.43.0. Hai phép đo dựng kho ban đầu gặp cấu hình ký commit toàn cục; chạy lại với `commit.gpgsign=false` riêng cho các kho giả lập. A1 tự làm sạch môi trường và dùng thư mục tạm mặc định bên trong `env -i`. Các phép đo còn lại đặt `TMPDIR` ở sandbox. 
- Diff từ SHA lượt 4 tới SHA lượt 5 giữ nguyên blob bản vá. Đổi phần mã thoát, phép đo luồng và lịch sử lớp. Điểm đối chiếu chính trong mã T là `ops/don_rac.py:733–791` (vòng xét), `:886–943` (đổi tên/gỡ clone hoặc worktree), `:946–1036` (thư mục thường, nhánh, prune, gói cũ), `:1095–1128` (đường dừng và đích biên nhận).
- Bản ghi `dac_ta-5.json` qua `kiem-verdict` với `--truoc` trỏ bản ghi lượt 4, rc 0. Cả ba cây sạch sau phép đo, thư mục tạm của sandbox còn 28 MiB.
