verdict: changes_requested
reviewed_sha: 7d83f3ba1fdf8387e33d36dc56fb40cfdfd337ce
spec_sha256: b8ef00eb0d324c0c97d093d5d6dd980256c4d77b2efb83e164ac9bfa552f9160

## Neo và môi trường

HEAD của đặc tả và SHA-256 trên đĩa cũng như trong commit đều khớp. B dựng là `84daf61ad3a63289f396e25d1ec5cfbceb4947ba`, cây `144d204a77e242a84d12efe27d63fdb7c39e8f44`. T dựng là `8bc387dd845ee15b53d4f1ca504f2e6aa3f41f78`, cây `e54721e00740121be43bd340d474f559ea37da04`. Review độc lập bằng OpenAI Codex (họ GPT), Codex CLI, transport machine, Linux. Thử nghiệm cục bộ trong `review-wp2002/`, với `TMPDIR` trong sandbox và Git giới hạn giao thức `file`.

## Kết luận tạm trước bộ đầy đủ

Hai ca mới đạt trên T (rc 0), đỏ đúng tiền tố trên B (rc 3). Bốn mảnh mới giết 32/32 đột biến theo ca đích. A1 đúng cây đạt, sai cây và sai mode đều đỏ. A3 cho kết quả giống nhau trên B và T, hai đối chứng bọc đều đỏ. F02 đã sửa cách mô tả trần, đo được ba tag nhưng chỉ một lượt xoá trên cả B và T. Classifier Windows trả `unknown`; chốt tạm `not_required` ở bước 4 M3. Đang đo thêm F01 ở đường đọc chế độ ngoài namespace và đường sửa namespace tại chỗ. A4 trên fixture phân biệt được lỗi từng lệnh và thiếu biên nhận. Trạng thái đầu tệp giữ `blocked` trong lúc đo đủ bốn mảnh.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 P2 | **VÁ HỜ** | Các biểu hiện được nêu ở lượt 1 đã có ca đích: đúng cả dòng tín hiệu, `--toi-da 100`, packet chạy khô và PR đổi SHA khi làm thật. 32/32 đột biến mới bị giết. Hai ca vẫn cùng rc 0 với ba biến thể bổ sung. Phép thử độc lập cho thấy một biến thể đóng PR từ gương lệch, một biến thể bỏ đo lại, và một biến thể tiếp tục sau lỗi Git rồi xoá nhánh. |
| F02 P3 | **ĐÃ VÁ THẬT** | Bảng phạm vi r2 ghi rõ trần đếm lượt thử xoá nhánh. `probe.py tag_limit` chạy `nhanh --ap-dung --toi-da 1` trên B và T: cả hai tạo ba tag, giữ hai nhánh vì PR mở (D5.3), rồi xoá một nhánh. |
| F03 P3 | **ĐÃ VÁ THẬT** | G3 phân biệt lời tự soạn với nội dung Git chép vào. `probe.py may` trên B và T: lỗi thường dừng sau một lần; lỗi có stderr chứa `gương lệch` cho một lần nếu gọi trực tiếp, ba lần qua bọc, đều rc 3, không biên nhận và không gọi GitHub. Ngoại lệ đã ghi ở `ngoai_pham_vi`, giao #1997 cùng thay bộ bọc. |

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Phạm vi quét |
|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 | Mở · P2 | Đọc và truyền đối số tại parser, `TienDo` và `dung_guong`; cả ba lệnh, cờ chế độ, loại và thứ tự lệch; fetch/prune/tag, lỗi Git, tín hiệu và hậu quả trên ref/PR/biên nhận. Đã đối chứng cả số lần đo lẫn điều kiện chấp nhận gương. |
| `pham-vi-tham-quyen-xoa` | F02 | Đóng | So B/T và D3–D9 cho lịch và dọn sau merge, đối chiếu CAS, điều kiện đóng PR, đếm trần và tác động của tag, cổng chủ kho. |
| `phan-biet-loi-git-voi-guong-lech` | F03 | Đóng | `git_ra`, `Dung`, thông điệp chạy trực tiếp, dấu hiệu chuỗi con và REST dự phòng của bộ bọc. |

Các lớp kế thừa về trạng thái ứng viên, giữ đối tượng, thao tác thư mục, sao lưu, biên nhận chạy khô và neo clone đã được rà theo đường gọi. Mã thay đổi chỉ ở phép đo gương, và `may` đi qua đúng một phép đo trong lõi như B. Các giới hạn cũ của B nằm ở mục đối chiếu bên dưới.

Theo ADR-0069 Q3–Q4, lớp F01 tính hai lần kế thừa và hai lượt đã báo ở wp2002, thành lần thứ tư. Lượt này cần mục sổ `xet_lai_cach_lam` riêng neo đúng `dac_ta` lượt 2 theo Q6. Việc mục sổ có trên Issue **KHÔNG ĐO ĐƯỢC** offline. Chốt lặp cùng finding và các trần dừng độc lập vẫn áp dụng. Hai lớp F02 và F03 đóng ở lượt này.

## FINDING

### F01 · P2 · `nghiem-thu-khong-phu-tung-chot` · Phép chứng minh G1–G2 và A2

[`THEO_DOI`](cay-T/ops/don_rac_test.py#L1484) bắt đọc trực tiếp thuộc tính ngoài danh sách, kể cả `vars(a)`, và bắt thay đối tượng sau khi vào `TienDo`. Nó lưu tham chiếu, nên phép so `is` vẫn qua nếu caller sửa giá trị trên cùng đối tượng. Mốc quan sát ở `TienDo.__init__` cũng nằm sau parser và nơi dispatch. Ngoài đối số, đặc tả đã giới hạn lời bảo đảm vào mười chế độ z02 và giao phần còn lại cho review. Ngay trong mười chế độ ấy, z02 chỉ cho phép thứ tự lệch cố định, bắt đầu bằng nhánh mới, không thử lỗi Git. z01 có đủ lỗi và các loại lệch nhưng gọi `main([...])` trong tiến trình test, không đưa cờ chế độ vào `sys.argv`. Vì vậy hai ca cùng xanh trên các biến thể có hậu quả sau, chỉ trên kho cục bộ và GitHub giả:

- `python3 -B probe.py stale_pr`: trong lần đo đầu của `pr --ap-dung`, biến thể đọc `sys.argv` rồi chấp nhận khớp tên dù SHA sai. Đổi ngay SHA duy nhất của head PR #5 sau fetch sang một commit chưa gộp, để GitHub giả còn báo SHA cũ. B dừng rc 3 trước API. T đo lại, ghi `khong_do_duoc`, giữ PR mở. Biến thể rc 0, gửi `PATCH repos/o/r/pulls/5`, ghi `da_lam` và đóng PR. z02 đã có đổi SHA ở lần lệch thứ hai, nên nhánh điều kiện sai ở lần đầu lọt qua.
- `python3 -B probe.py retry_error_apply`: cho lần gọi `ls-remote` đầu trả 128 ở `nhanh --ap-dung --toi-da 100`. B và T dừng rc 3, không API, giữ `x`. Biến thể dùng `sys.argv` để bỏ lỗi khi có `--ap-dung`, tiếp tục tới lần khớp, hỏi GitHub năm lần và xoá `x` với rc 0.
- `python3 -B probe.py cap_one`: ngay ở caller, đổi tạm `a.lenh` thành `may` khi `--toi-da 1`, rồi khôi phục sau phép đo. Đối tượng giữ nguyên danh tính. Với `nhanh --ap-dung --toi-da 1` và lệch một lần, T thử lại, rc 0 và xoá `x` đã gộp. Biến thể dừng rc 3, không biên nhận, giống B. Đây là một đường qua đối số mà câu “qua đối số, phép đo không phụ thuộc … cờ nào khác” hiện chưa chứng minh.

Ba biến thể trên không có trong blob T. Mức P2 áp cho chốt nghiệm thu bỏ lọt một đường đóng PR theo SHA cũ và một đường tiếp tục xoá sau lỗi Git. Câu mô tả chứng minh qua đối số cũng cần thu hẹp theo phép đo thực tế.

**Vá theo lớp.** Neo các giá trị đầu vào ở parser rồi đối chiếu cả giá trị lẫn identity tại chỗ gọi. Trong z02, cho tiêm từng loại lệch ngay lần đầu và lỗi F/L/R vào các chế độ của đường làm thật, kiểm toàn bộ hậu quả. Đưa ba phản chứng mới vào ma trận đột biến, ưu tiên giao cắt giữa chế độ và trạng thái gương thay vì số lượng cờ riêng lẻ. Giữ bước rà mã cho phụ thuộc môi trường và mọi đường bỏ qua so sánh. Chốt tối thiểu ở hai ô phân biệt:

```python
# pr --ap-dung, đổi duy nhất head của #5 trong lần đo đầu
bang(rc == 0 and tt(bn, "pr", "#5") == ("khong_do_duoc", None)
     and state["pulls"]["5"]["state"] == "open"
     and not any(call.startswith("PATCH") for call in state["log"]), "gương cũ")
# nhanh --ap-dung, ls-remote lỗi
bang(rc == 3 and bn is None and all_refs == refs_before
     and state["log"] == [], "tiếp tục sau lỗi Git")
```

## ĐỐI CHIẾU G1–G3 VỚI BLOB ĐÓNG BĂNG

| Điều | Mã và bằng chứng |
|---|---|
| G1 · thứ tự, số lần và cách gọi | [`dung_guong`](cay-T/ops/don_rac.py#L136) chạy fetch có prune/force cho heads và tags, `ls-remote --heads`, rồi đọc heads gương. `nhanh` và `pr` đều qua cùng một chỗ gọi (dòng 165), ba lần đo tổng cộng, trả ngay khi bằng nhau, không chờ. Không có nhánh kiểm toàn kho, packet, chạy khô hay `--ap-dung` trong đường này. |
| G1 · lệch hết | Cùng biểu thức `Dung(3)` như B, lấy thiếu/thừa của lần cuối, sắp xếp rồi cắt mỗi bên ở năm mục. `main` trả rc 3 trước khi ghi biên nhận mới. z01 so từng bước, cả dòng lỗi và tập ref, z02 so hậu quả với lượt khớp ngay và với trạng thái máy chủ sau ba lần lệch. |
| G2 · khớp hai chiều | Phép bằng nhau trên tập `(tên, SHA)` phát hiện cả thiếu, thừa, đổi SHA. B và T đều bác ảnh gương lệch. Trên phép đổi PR độc lập, B dừng còn T dùng ảnh khớp mới, PR vẫn mở. Tag được fetch lại, còn tập xác minh qua `ls-remote` là heads, đúng phạm vi của G1 và ngoại lệ tag đã nêu. |
| G2 · lỗi Git | Cả ba bước dùng `git_ra`. Bất kỳ bước nào thoát khác 0 thì `Dung(3)` thoát khỏi hàm trước lời gọi GitHub trong `TienDo`; không có nhánh nuốt lỗi. z01 thử cả F/L/R ở mọi vòng hợp lệ. Phép đo độc lập lỗi `ls-remote` khi làm thật xác nhận không API và nhánh được giữ. |
| G3 · gọi trực tiếp | B và T đều đo một lần, cùng dòng báo lệch, cùng dừng rc 3 với lỗi Git và với lỗi `gh` sau khi gương khớp. Không có REST dự phòng trong mã lõi. |
| G3 · qua bộ bọc | A3 cho cùng số lần đo 1, 2, 3, 3 và cùng rc/biên nhận trên B và T. `probe.py may` còn xác nhận B/T dùng REST giả như nhau khi `gh` hỏng, và xử lý cùng cách khi stderr Git vô tình chứa cụm báo lệch. |

**Hành vi có sẵn ở B.** Sau lúc heads khớp, nhánh vẫn có thể đổi. Xoá nhánh có CAS neo SHA. Đóng PR gửi PATCH theo số PR. Đường toàn kho so `head.sha` với gương trước khi quyết định, còn đường packet dựa vào kho, nhánh và bằng chứng đã land. Tag đổi sau fetch không có lần đối chiếu độc lập. Mức độ phản ánh thay đổi của ref trong GitHub thật **KHÔNG ĐO ĐƯỢC** offline. Kho hỏng với object/ref thiếu hoặc hiện diện một phần **KHÔNG ĐO ĐƯỢC** trong lượt này. Hướng kiểm là tạo kho lỗi riêng gây thất bại lúc mở object hoặc liệt kê ref ở lần đo thứ hai, rồi quan sát rc, biên nhận và số lời gọi API. Đã đo được lỗi Git giả ở cùng ranh giới qua z01 và phép thử G2 bổ sung.

## BẢNG SĂN

Các lệnh sau chạy từ `review-wp2002/`. `TMPDIR` là `review-wp2002/tmp` và remote Git thử là kho cục bộ. Output trích từ `review-wp2002/logs/`.

| Hướng độc lập | Lệnh | Output thực |
|---|---|---|
| Đo lại phải thực sự phân biệt B/T | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <z01 hoặc z02>`, lặp với `DON_RAC_MA="$PWD/../cay-kho/ops/don_rac.py"` | T rc 0 ở cả hai. B rc 3 ở cả hai, lần lượt `DO:z01_guong_lech_thi_do_lai:nhanh them lệch 1 hỏng '': rc=3, ('FLR', '')` và `DO:z02_moi_che_do_do_lai_nhu_nhau:nhanh {'them': ('--toi-da', '100')} khô: lệch 2 khác lượt khớp ngay: rc=3`. Không dòng `HONG:`. |
| Chốt đột biến đã khai | `python3 -B ../manh.py cay-T <i> 4 z`, i = 0–3 song song | `XONG 0 {'ca': [1, 1], 'db': [8, 8], 'tk': [0, 0]}`; mảnh 1 giống mảnh 0; mảnh 2 và 3 mỗi mảnh ca 0/0, db 8/8, tk 0/0. Bốn rc 0. |
| Dùng SHA cũ và đóng PR thật trong fixture | `python3 -B probe.py stale_pr` | Hai z cùng rc 0 trên biến thể. B rc 3, `#5=open, PATCH=[]`. T rc 0, `#5=open, PATCH=[] muc=('khong_do_duoc', None)`. Biến thể rc 0, `#5=closed, PATCH=['PATCH repos/o/r/pulls/5']`. |
| Phụ thuộc cờ qua đối tượng giữ nguyên identity | `python3 -B probe.py cap_one` | Hai z cùng rc 0 trên biến thể. T `rc=0, bien_nhan=True, còn x=False`. B và biến thể `rc=3, bien_nhan=False, còn x=True`. |
| Lỗi Git phải dừng trước API và trước xoá | `python3 -B probe.py retry_error_apply` | Hai z cùng rc 0 trên biến thể. B và T `rc=3, bien_nhan=False, GH=0, còn x=True`; biến thể `rc=0, bien_nhan=True, GH=5, còn x=False`. |
| Cây toàn kho, mode và nội dung bị đổi | `bash gates.sh` | Ba lần A1 đều rc 0. Cây đúng `A1 DAT e54721e00740121be43bd340d474f559ea37da04`. Cây thêm tệp `A1 DO: T co cay a5e6e4aaad9b825013dc9c39be322cc0af3314cd, dung ra e54721e00740121be43bd340d474f559ea37da04`. Bật bit chạy `A1 DO: mode sai o 51d0ccde3ec3db72bcb2c2d346a0abe71a5af153: 100644`, rồi dòng `100755`. |
| Bọc không được nhân số lần đo hay mất dấu hiệu | `python3 -B a3.py ../boc.py <T, B, may_three, no_signal>/don_rac.py` (T ở `cay-T/ops`) | T và B `A3 DAT [(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. Biến thể `may_three` có `(0, True, 4)` ở ô cuối. `no_signal` có `(3, False, 1)` ở ba ô lệch. Cả hai in `A3 DO`, rc 0. |
| Dấu hiệu trùng stderr và GH dự phòng | `python3 -B probe.py may` | B và T cho cùng kết quả. Lỗi Git thường trực tiếp và qua bọc `rc=3, bn=False, {'L': 1, 'GH': 0, 'REST': 0}, dấu=False`. Có dấu trùng, qua bọc `L=3`, trực tiếp `L=1`. `gh` hỏng trực tiếp `rc=3, GH=1, REST=0`, qua bọc `rc=0, bn=True, L=1, GH=2, REST=2` với API giả. |
| `may --ap-dung` khi thay ref giữa phép đo | `python3 -B may_apply.py` | B và T trực tiếp đều `[(0, True, 1), (3, False, 1), (3, False, 1), (3, False, 1)]`. Qua bộ bọc đều `[(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. Bốn rc 0 của runner. |
| CAS và hai phạm vi đóng PR trên B/T | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ca>` với mã B rồi T, cho `h9_cas_va_loi_khac`, `p10_dong_pr_cu_cua_packet` và `p11_lich_dong_pr_da_gop_va_fork` | Sáu rc 0. |
| Thử trần xoá khi đã đặt tag cho nhánh cần giữ | `python3 -B probe.py tag_limit` | Cả B và T rc 0, ba tag `da_lam`. `heads còn=[('x', True), ('y', True), ('z', False)]`. `x` và `y` ghi `giu/D5.3`, `z` ghi `da_lam`. |
| A4 phát hiện thất bại từng CLI và thiếu biên nhận | `python3 -B probe.py a4` | `ok: rc=0, gọi=['nhanh', 'pr'], biên nhận=['nhanh.json', 'pr.json'], A4=DAT`. `nhanh-do: rc=3, gọi=['nhanh'], biên nhận=[], A4=DO`. `pr-do: rc=3, gọi=['nhanh', 'pr'], biên nhận=['nhanh.json'], A4=DO`. `pr-thieu: rc=0, gọi=['nhanh', 'pr'], biên nhận=['nhanh.json'], A4=DO`. |
| Windows và thẩm quyền K6 | `bash gates.sh`; `python3 -B -W ignore::SyntaxWarning authority.py` | `Windows: unknown`, `Windows if spec requires: required`, `M9: True`. K6 với fixture Python: thiếu comment rc 12 (`Windows unknown chưa được chủ kho chốt`), comment chủ kho đúng SHA rc 0, khác SHA rc 12. |

## BẢNG ĐO

| Mục | Kết quả |
|---|---|
| A1 · nội dung | **Đạt trên cây dựng.** SHA-256 patch `7d5905613e265bc4d6db0cb6ed8d4d68e911e3c029c0ff27c696b5792afcd4f3`. So nguyên văn khối trong đặc tả với `a1-02b.sh` sau khi điền bốn đối số. B có blob `c0f3a3952c790909ae5fadfff800106139cf9e22`, `0a61eeceb4f87e0ffcba16b5e59b0044034b761e`; T có `d9227af2f4515cf577c3d3460a8b0667c038b1ca`, `49d9e1b4f1f09dd485251dd9810c1c82f55baaed`. Bốn mode đều `100644`. Phép A1 so cây đầy đủ và đỏ riêng với mode sai. Dùng shim `mktemp` chỉ để thư mục tạm của khối `env -i` vẫn nằm trong sandbox. |
| A2 · hai ca, đột biến mới và đối chứng | **Đạt các số đo đã khai.** B đỏ đúng hai tiền tố, T xanh 2/2, đột biến khai 32/32. Lỗ hổng của phép chứng minh theo chế độ còn mở ở F01 dù các số này đạt. |
| A2 · bộ đầy đủ | **Đạt trên bản sao T.** Chạy `python3 -B ../manh.py cay-T <i> 4` bốn mảnh song song sau khi ghi kết luận tạm. Mảnh 0 đạt 20/20 ca, 44/44 đột biến, 2/2 tự kiểm. Mảnh 1 và 2 mỗi mảnh đạt 19/19, 45/45, 2/2. Mảnh 3 đạt 19/19, 45/45, 1/1. Tổng **77/77 ca, 179/179 đột biến, 7/7 tự kiểm**, bốn rc 0, không mục `HONG`. |
| A2 · lint, diff, CI | Ruff `0.17.8` khớp bản CI ghim, `python3 -B -m ruff check --no-cache --select F …` in `All checks passed!`. `git -C cay-T diff --check HEAD^ HEAD` rc 0. `scripts/tl.py --selftest` bỏ theo chỉ thị lượt này. CI PR, connector, audit người và `full_mutant_audit` K7 trên H thật **KHÔNG ĐO ĐƯỢC** offline. |
| A3 · bộ bọc | **Đạt.** Chạy nguyên khối Python cho T và đối chứng B. Sửa cả số lần đo lẫn dấu hiệu theo hai biến thể riêng đều làm A3 đỏ. |
| A4 · sau land | **KHÔNG ĐO ĐƯỢC sau land.** Workflow checkout `github.sha` trên Ubuntu; hai lệnh chung một bước `set -euo pipefail`; upload `out/` với `if: always()`. Dùng đúng thân bước trong phép thử, thay URL bằng remote cục bộ, chạy khô với GitHub giả và ghi vết lệnh. A4 đỏ với từng lệnh rc 3 hoặc mất một biên nhận dù bước rc 0. Phép thử chỉ kiểm độ phân biệt của tiêu chí. A4 chưa đến mốc đo và không chặn merge. |
| Kích thước | **Đạt.** `git -C cay-T diff --numstat HEAD^ HEAD`: `13 12 ops/don_rac.py`, `165 1 ops/don_rac_test.py` (hai tệp, 178 dòng thêm). Neo ADR-0053 `8ab100793df9831505f495543a74044b91c2c9ab`: có tệp rc 0, cha thứ nhất chưa có rc 128, nằm trên first-parent của snapshot `origin/master`, clone không shallow. Áp 6 tệp/450 dòng thêm. Độ mới của ref từ xa **KHÔNG ĐO ĐƯỢC** offline. |
| `pham_vi_e` | B/T giữ cùng việc làm thật và cùng chốt, với điều kiện gương khớp trước khi bắt đầu. D5.4 giữ điều kiện gương, D5.5 neo CAS, D7 phân biệt hai đường PR. D9 miễn E4 cho xoá theo D5 và tạo tag theo D4. Lịch có phạm vi gắn tag rộng hơn nhánh hồ sơ của D4, đã có ở DON-RAC-C: đặc tả `wp1793-r2.md` tại `663f9fd5538d9cbbf3831c0233b3cc27e567f869` nêu kế hoạch tạo 613 tag và Q1 về bật làm thật, merge `01c8fdab071802e04f86d05b03970ca6ace7c759`. Bản vá không thêm phạm vi ngoài hành vi lịch ấy, không cấp quyền đổi/xoá tag, không sửa thẩm quyền. |
| Bảng việc cần chủ kho | QĐ2 của ADR-0067 chỉ tự đóng băng khi có plan Mission đã duyệt bao trùm và đủ các điều kiện ở QĐ2. Nội dung plan #1506 hiện hành, comment quyền và trạng thái lịch thật **KHÔNG ĐO ĐƯỢC** offline. `NGUOI_CO_THAM_QUYEN` của `lease_publish.py` chỉ có `ducthangho`, cổng kiểm cả `granted_by` và actor khi có. Audit người là một đường K4 khi dùng. K6 đang cần dòng của chủ kho neo đúng H ở nhánh `unknown`, đã thử với fixture. M7 neo đúng H và bao trùm dọn sau merge. Miễn cổng cần bằng chứng chủ kho, đúng mã, neo và lý do. |

## CHỐT WINDOWS

`windows: not_required` theo ADR-0060 M3 bước 4, trên diff B..T.

1. Bước 1 không khớp vì là hai tệp mã ngoài làn lưu trữ.
2. Bước 2 không khớp. Không tệp thuộc nhóm đường dẫn bắt buộc, không dòng thêm hoặc sửa có từ khóa M3, đặc tả khai `unknown`.
3. Bước 3 không khớp vì hai tệp là mã Python dưới `ops/`.
4. Classifier thực trả `unknown`. Các đường thực thi được đổi là lịch Ubuntu và shell hậu merge, vòng lặp dùng lại các lệnh Git đã có. `may` gọi từ Windows có kết quả B/T giống nhau cả trực tiếp và qua bọc trên Linux. Nhật ký ASUS kèm đặc tả xác nhận mã T đúng blob, hai ca đạt 2/2 trên T và đỏ 2/2 trên B, nhưng dùng blob kiểm thử `452586fcc8b26f3cdd40dbfcca113ecff30919af` trước bản đóng băng. Lượt này chưa đo bản kiểm thử đóng băng trên Windows. K6 vẫn cần chủ kho chốt `windows: <H> not_required` trên H thật.

## Kết luận

`changes_requested` theo M1, với 0 P0, 0 P1, 1 P2, 0 P3 mở. Bộ đầy đủ đạt trên T, hai checkout gốc sạch. `kiem-verdict --truoc … dac_ta-2.json` trả rc 0 và in `kiem-verdict HỢP LỆ: wp2002 dac_ta-2 ket_luan=changes_requested`. Bản `ket-qua.json` ở đường dẫn được giao trùng byte với `dac_ta-2.json`.

KET_LUAN: changes_requested
