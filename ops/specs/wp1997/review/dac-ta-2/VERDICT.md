verdict: changes_requested
reviewed_sha: 2775cf5a02ac669e01bdcfacffc46009514280c7
spec_sha256: bf973f029c4f734535baf591a4520262267aa1dbfa58e7c890f8501052fdba2a

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F01 · VÁ HỜ.** Tự đo lại `ref-thieu` và `guong-loi` trên B/T. Hai nhánh giữ trạng thái của B như G3. Câu bao quát ở *Giới hạn đã biết* vẫn hứa chặn xoá theo tình trạng thư mục, kể cả khi lỗi chỉ thành `D8.neo`. Xem F01.
- **F02 · ĐÃ VÁ THẬT.** Mã bỏ hàng đợi và gọi handler tại đúng vị trí của B. Tự đo `b-truoc-loi`, `b-sau-loi`, `thu-tu` và đối chứng trên B/T. Cả hai xoá mục chờ đủ hạn đứng trước lỗi và giữ mục chờ đứng sau lỗi trong các bố trí tương ứng. Cả hai giữ mục có commit chỉ còn qua reflog trong hai bố trí `thu-tu`. Không còn pha phát lại tuple khiến loại hoặc quan hệ đã đo lỗi thời vì hàng đợi.

## FINDING

### F01 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Điều (3)

*Mục tiêu* nói “lỗi đầu tiên” và *Giới hạn đã biết* nói hễ còn thư mục hỏng thì các mục sau, nhánh cục bộ và gói cũ sẽ được giữ, đồng thời bảo `--giu` không gỡ được chốt. Mã chỉ bật chốt khi một trong ba loại ngoại lệ của G1 **thoát ra** từ handler của clone/worktree chưa mang tên chờ, trong lượt không có packet. G1–G3 chi tiết đã phân biệt đúng phần lớn các đường này. Lời cam kết ở các đoạn bao quát vẫn cho người vận hành căn cứ sai để dựa vào chốt trước khi chạy `--ap-dung`.

- **Lỗi thành trạng thái, đã đo.** `ref-thieu`: clone `a` có HEAD đọc được nhưng một nhánh trỏ tới đối tượng bị thiếu. Cả B và T ghi `giu/D8.neo`, xoá clone `b` đã chờ đủ hạn rồi trả 0. Trong `guong-loi`, gương mất sau tiền đo, các clone được giữ bằng `D8.neo` nhưng gói sao lưu cũ bị xoá ở cả hai cây. `dau_hong` ghi `khong_do_duoc/D8.dau` và tiếp tục. Cùng lớp có mục chờ mà `cay_git_dung` trả sai (`D8.cho_xoa`), lỗi đọc Issue chuyển thành `D8.dau`, và lỗi đổi tên/gỡ/sao lưu dạng `OSError` được ghi thành `loi`. Ví dụ worktree bị khóa khiến Git từ chối đổi tên, nhưng riêng dòng `loi` ấy không dừng vòng xét. Các handler này không đặt `hong`. Trong trường hợp không có ngoại lệ dừng khác, `loi` dẫn tới mã 4, còn các trạng thái giữ/không đo được có thể kết thúc mã 0. [Phép đo T](tmp/do-bo-tri-T-review.log) · [Mã neo đối tượng](cay-T/ops/don_rac.py#L583) · [Mã handler](cay-T/ops/don_rac.py#L884)
- **`--giu` chỉ không chặn được lỗi xảy ra trước khi tra danh sách.** `rev-parse HEAD` và `for-each-ref` ở trước chốt; đọc đối tượng, tuổi và `ls-files`/status ở sau chốt. **CHỜ ĐIỀU PHỐI ĐO**: đặt một clone HEAD/ref bình thường nhưng index hỏng trước một clone chờ đủ hạn. Dùng hai bản dựng giống nhau cho mỗi chế độ. Khi không có `--giu`, lỗi `ls-files` có thể tới G1 và T giữ clone chờ. Khi `--giu` trỏ tới tệp đọc được ghi đúng đường dẫn clone lỗi và không ghi clone chờ, handler trả `D8.giu` trước khi đọc index, nhờ đó cả B/T có thể xoá clone chờ. Dùng ca HEAD hỏng làm đối chứng âm. Đối chứng cùng lớp cho nhánh đọc muộn: một tag **có chú thích** trỏ tới tree làm `rev-parse <tag>^{commit}` ném `Dung` sau chốt giữ, khác với tag nhẹ trong `tagcay` đã đo.
- **Ranh giới theo pha.** T dừng ngay với ngoại lệ ngoài ba kiểu G1 hoặc có packet khi đọc clone/worktree chưa chờ. Mục chờ đủ hạn và thư mục thường cũng dừng ngay nếu handler được gọi và ném. Sau khi `hong` có phần tử, hai handler đó bị bỏ qua, nên `D8.doc_loi` thay cho các kết luận mà chúng có thể ghi khi chạy độc lập. Vì vậy “lỗi đầu tiên”, “chừng nào còn thư mục hỏng” và lời hứa giữ trạng thái phải ràng buộc đúng giai đoạn và đúng nhánh. Phần mã 3 của G4 cũng nên nói rõ ngoại lệ trong `kiem_moi_truong`/lệnh đã dispatch. Chuẩn bị đối số diễn ra trước handler đó. **CHỜ ĐIỀU PHỐI ĐO**: remote dạng đường dẫn cục bộ qua thư mục không có quyền duyệt với người dùng thường, để phân biệt lỗi lúc phân tích đối số với lỗi lúc lệnh chạy.
- **Vá theo lớp.** Dùng cùng một định nghĩa “chạm chốt G1” cho objective, nguyên tắc, G2–G4, giới hạn, và phần mô tả lớp kế thừa. Nêu các giá trị `giu/khong_do_duoc/loi` do handler tự ghi không chạm chốt, phần việc còn được phép sau mỗi trạng thái, và giới hạn chính xác của `--giu` theo thứ tự gọi. Thêm đối chứng có một mục đủ hạn hoặc gói cũ để chứng minh khác biệt giữa lỗi HEAD thoát ra, lỗi chỉ sinh trạng thái, lỗi xảy ra sau chốt giữ và mục bị bỏ qua sau khi `hong` bật. Có thể sửa hợp đồng văn bản theo cách làm r2 đã chọn.

## BẢNG LỚP

Số gốc là hai lần cho mỗi lớp theo mục `hinh_dang_ke_thua`. Bảng đếm cả các lớp đã quét. Bản ghi Q5 chứa đúng lớp mở ở lượt trước hoặc có finding lượt này.

| class_slug | Lượt 2 | Kế thừa + lượt 1 + lượt 2 | Căn cứ |
|---|---|---:|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 · P2 mở | 2 + 1 + 1 = 4 | Hợp đồng rộng hơn nhánh đặt chốt và thứ tự tra giữ |
| `pham-vi-chot-giu-thu-muc` | F02 lượt trước đã đóng | 2 + 1 + 0 = 3 | Hàng đợi đã bỏ, đối chứng thứ tự và commit riêng đạt |
| `kho-muon-doi-tuong-khong-duoc-giu` | Không có finding lượt này | 2 + 0 + 0 = 2 | Đối chứng `dung_chung`, giới hạn đã công bố và tác động ở GHI NHẬN |
| `xoa-tac-dong-dich-lien-ket` | Không có finding lượt này | 2 + 0 + 0 = 2 | Đối chứng `lk`, gốc resolve và nhánh bỏ qua symlink |
| `nghiem-thu-khong-phu-tung-chot` | Không có finding lượt này | 2 + 0 + 0 = 2 | A1; 15 ca và 85 đột biến đích của A2 |
| `ban-sao-luu-khong-phuc-hoi-du` | Không có finding lượt này | 2 + 0 + 0 = 2 | Handler và thứ tự sao lưu/đọc lại trước xoá; A2 `m18d`, `m18e` |
| `chay-kho-khong-co-bien-ghi-ro` | Không có finding lượt này | 2 + 0 + 0 = 2 | `r1997a` chạy khô và ba bố trí lỗi HEAD, gitfile, kho rỗng |
| `neo-commit-bi-xoa-cung-clone` | Không có finding lượt này | 2 + 0 + 0 = 2 | `thu-tu` và đối chứng giữ cả dữ liệu còn đọc được lẫn đường dẫn |

0 P0, 0 P1, 1 P2, 0 P3; 1 lớp mở. Đóng 1/2 lớp mở của lượt 1 (50%), 0 lớp mới, 0 lớp tái mở. F01 là lần xuất hiện thứ tư: ADR-0068 Q1.7 và ADR-0069 Q4/Q6 yêu cầu mục `xet_lai_cach_lam` mới cho `lop=phan-loai-loi-va-trang-thai-tung-ung-vien loai=dac_ta luot=2`. Chưa chạm dừng cứng lần thứ năm theo bộ đếm lớp. Trên đường state nếu áp dụng, chốt ID lặp hai lượt được xét trước.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Nguyên tắc xoá trong một lượt | `lenh_may` giữ tiền đo, duyệt worktree rồi duyệt gốc/clone đúng thứ tự B. Trước lỗi G1 các handler có cùng đối số và làm việc tại chỗ. Sau lỗi G1, mục chờ đủ hạn và thư mục thường không vào handler, và `raise` đi trước dọn nhánh, `worktree prune`, gói cũ. Handler của clone/worktree chưa mang dấu chờ nhận `p_goc=None`, không sao lưu trước xoá và chỉ có thao tác đổi tên nếu qua chốt. `r1997a` và `b-truoc-loi`/`b-sau-loi` xác nhận. Không thấy đường gỡ thêm trong phạm vi xử lý ứng viên. Việc ghi tệp biên nhận ở cuối lượt là tác động riêng. |
| G1 · phân loại theo lỗi thoát handler | `lenh_may` dòng 779–785 bắt đúng `Dung/OSError/UnicodeError`, ghi `khong_do_duoc/D8.doc_loi`, cắt lý do ở 300 ký tự. Ba dạng HEAD/gitfile/kho rỗng có cùng lỗi đọc và mã T=3, `z` tiếp tục được xét. `r1997a` kiểm cả khô và áp dụng. |
| G2 · nhánh bỏ qua và tổng kết | Dòng 763–787 phân biệt tên hỏng/chưa đủ hạn, giữ mục đủ hạn và mục thường sau `hong`, nêu kích thước danh sách và tối đa 5 phần tử. `r1997a` kiểm clone trước/sau, mục thường, nhánh và gói cũ. **CHỜ ĐIỀU PHỐI ĐO**: hơn năm đường dẫn lỗi khác nhau, xen worktree và clone để đối chiếu thứ tự, số dòng và lý do cuối lượt. |
| G3 · packet, danh sách giữ và trạng thái trả về | `m12f`, `m13b`, `r2162i`, `ref-thieu`, `guong-loi` và `dau_hong`; `--packet` ném lại, các mục chờ/thư mục thường được gọi ngoài `try` G1 khi chưa có `hong`. Chốt `--giu` của r1 đã bỏ cùng hàng đợi; thứ tự tra giữ của B vẫn có trước các lần đọc muộn. Xem F01 và các bố trí chờ đo tại đó. |
| G4 · dừng sau tác động | `r1997c` kiểm `Dung` và `ValueError` sau khi xoá/đổi tên, gồm lỗi stderr. `dung-stderr` có biên nhận T với `dung.ma=3` trước khi CLI thoát 1 và đối chứng stderr tốt thoát 3. `thu-tu` dừng chưa ghi mục, cả B/T không có biên nhận. `nhanh/pr` vẫn xử lý `Dung` và truyền ngoại lệ loại khác ra ngoài. |
| G5 · xuất biên nhận | `tep-loi-doi-chung` cho T mã 3 và 481 byte JSON stdout; `tep-loi-stderr` vẫn có JSON khi stderr hỏng, mã 1. Khi tệp lỗi, cả ba lệnh dùng chung `ghi_bien_nhan`, flush stdout trước stderr. Ở nhánh đang dừng, mã gốc được trả nếu fallback và stderr thành công. **CHỜ ĐIỀU PHỐI ĐO**: tệp không ghi được ở lượt đã ghi mục rồi `Dung(2)`, và lượt handler ghi `loi` cộng lỗi tệp để chốt mã ưu tiên 3 thay cho 4. |
| G6 · giữ nguyên sổ kiểm | `CA` 117→119, `DOT_BIEN` 326→340, `TU_KIEM` 15→15. 0 mục mất, 0 thứ tự cũ đảo, 0 neo hoặc ca đích sai. Đúng hai đột biến mới đích `m12f` và tất cả 14 đột biến mới nằm trong A2. |
| Bộ đọc `don_rac.v1` | `thu_don_rac` bỏ JSON `dot:null` của `may` có/không packet, giữ bản đợt 1 hợp lệ trong đối chứng. D5 yêu cầu khóa nghiêm và `dot` là 1/2, bỏ biên nhận `may` có `dung`; đường sản xuất biên nhận ADR-0070 D10 của `nhanh` vẫn có cùng danh sách khóa. Tự chạy `doc-bien-nhan.py` rc 0. |
| Lỗi ở B và bộ bọc | `do-goc-va-boc.py` không bọc xác nhận cả ba kiểu hỏng dừng ở B, không xét `z`, không biên nhận. HEAD hỏng khi áp dụng xác nhận `a` đã đổi tên. Log có bọc giao sẵn khớp B/T 12/12 khi bỏ thời lượng, gồm cả thứ tự mục; wrapper đánh dấu `may.doc_loi` và giữ rc 0 ở các đối chứng hỏng. Bộ bố trí có bọc chưa đo riêng một mục chờ đủ hạn sau lỗi. |
| Tác động trước khi ghi mục | Clone/worktree và thư mục thường ghi liền sau kết quả rename/gỡ, kể cả `OSError` được xử lý; nhánh và gói cũ cũng có dòng tương ứng. `worktree prune` ở cuối chỉ gọi Git và không tự ghi một mục. **CHỜ ĐIỀU PHỐI ĐO**: tạo worktree thật ở ngoài gốc clone, để sót thư mục đăng ký sau khi tệp `gitdir` của đăng ký biến mất, xác nhận `worktree list` bỏ mục nhưng `prune` nhận mục đó, không bố trí nhánh được dọn, rồi gặp gói có tên hợp regex nhưng ngày sai; kiểm liệu prune thực sự đã gỡ metadata trước khi lỗi ngày đến lúc biên nhận còn rỗng. |

## BẢNG ĐO

Linux `6.18.44-fc-v5796`, Python `3.13.18`, Git `2.43.0`. Reviewer `openai_codex`, GPT-6, bề mặt Codex API với shell cục bộ, transport qua sandbox/API. Các phép đo dùng kho giả, Git cục bộ và thư mục tạm; ba cây Git đều sạch khi kiểm. Dùng `TMPDIR=$PWD/tmp`; A1 tự gỡ biến môi trường qua `env -i` nên `mktemp` bên trong dùng mặc định hệ thống. Dung lượng thư mục đo dưới 1 GB.

| Kiểm | Lệnh, neo và kết quả |
|---|---|
| Đặc tả | `git rev-parse HEAD`, `git log -1 -- ops/specs/wp1997-r2.md` và SHA-256 trên tệp/cùng blob commit. Cả hai Git OID là `2775cf5a02ac669e01bdcfacffc46009514280c7`, tree `cf2db20e25399501edbd24ca7a7f955a63baff79`, băm đúng như đầu verdict. |
| A1 | `bash a1.sh <cay-T tuyệt đối> <B> <T> <bản vá tuyệt đối>` rc 0, `A1 DAT 5f7350429d9db9c56f7f3712b9c6cfa4c7a3199f`. B `29fca3371366f1aa76cbd8a33228b6721a3329fc` tree `9c7fe48aeb90b43d87f4d3b590429a1c68508364`. T mẫu `72a91f0ac8c57c64e6265b9cccdfa0cc0503721f`, cha B. Hai blob và mode khớp, băm patch `e8adea3a651c3da054c8c0096e865fb2967389bf5f00a3f2482d968f0024f831`. [Log A1](tmp/a1-review.log) |
| A2 · ca | Tại `cay-T`, lấy ID qua `python3 -B ../db-a2.py ../cay-kho/ops/specs/wp1997-r2.md --dem`; gọi `python3 -B ops/don_rac_test.py --mot-ca <ID>` song song 4. 15/15 ID rc 0. [Log](tmp/a2-review.log) |
| A2 · đột biến đích và tự kiểm | Đã giao `do-san/dot-bien.log`: 85/85 `GIET` trên tập đích (14/14 mới) và 15/15 tự kiểm. Chạy lại `python3 -B ../db-a2.py ../cay-kho/ops/specs/wp1997-r2.md` từ T. Tự đo rc 0, 85/85 `GIET`, 15/15 tự kiểm, khớp từng ID/ca đích trong log giao. [Log](tmp/dot-bien-review.log) |
| A2 · lint/diff | `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` rc 0, `All checks passed!`; `git diff --check B T` rc 0. |
| So sổ | Đọc đăng ký hai cây, so ID/thứ tự, AST thân ca cũ, tuple đột biến và điểm neo/ca đích. Rc 0, đúng 119/340/15 ở T. [Số đo](tmp/registry-review.log) |
| B/T không bọc | `python3 -B cay-kho/ops/specs/wp1997/do-goc-va-boc.py <mã cây>` và `python3 -B cay-kho/ops/specs/wp1997/do-bo-tri.py <mã cây>`; toàn bộ bốn lần gọi rc 0. Trong 11 bố trí, ba đường dẫn theo dõi có cùng kết quả còn/mất từng cặp; sáu bố trí T có biên nhận khi B không có. Hai bố trí `tep-loi-*` dùng JSON stdout. [Gốc B](tmp/do-goc-va-boc-B-review.log) · [Gốc T](tmp/do-goc-va-boc-T-review.log) · [Bố trí B](tmp/do-bo-tri-B-review.log) · [Bố trí T](tmp/do-bo-tri-T-review.log) |
| B/T có bọc | So `do-san/do-B-boc.log` và `do-san/do-T-boc.log` sau khi bỏ số đo thời lượng. 12/12 khớp. Chạy lại có bọc `not_run` vì chỉ được giao log của wrapper theo SHA-256 đã khai. |
| Bộ đọc/Windows | `python3 -B doc-bien-nhan.py`, rc 0; bốn kết quả nhận/bỏ đúng đối chứng, `Windows M3 required M9 True`. [Log](tmp/doc-bien-nhan-review.log) |
| A3 | `not_run` trong review, theo ADR-0072 và đặc tả. `do-san/ca.log` có 119 dòng ca rc 0; log giao sẵn không thay cổng A3 trên ứng viên thật. |
| Kích thước | `git diff --numstat B T`: `ops/don_rac.py` +46/−9 và `ops/don_rac_test.py` +72/−0. Hai tệp, 118 dòng thêm, dưới 6/450 và cả mức dự phòng 3/300. Token ADR-0053 đúng một dòng; OID có tệp ADR, cha đầu chưa có; OID nằm trên first-parent của `origin/master` cục bộ trong kho không shallow. Chưa fetch mới theo điều kiện offline. |

## CHỐT WINDOWS

1. M3 bước 1: diff B→T là mã hai tệp Python ở `ops/`, ngoài làn lưu trữ M8.
2. M3 bước 2: đặc tả khai `windows: required` và diff thêm `encoding=` vào mã Python. Chốt **required** ở bước này.
3. M9 độc lập, khớp với hai tệp Python dưới `ops/`. Đo máy Windows, CI Windows, full mutant audit và CI hậu merge đều `not_run`. Dùng miễn kế hoạch chủ kho đã cấp theo đầu vào review. Hồ sơ nêu #2100 / 8148417511 và yêu cầu neo lại trên SHA ứng viên được approve. Cổng K6/K7 có dòng miễn đúng SHA cho đo Windows/full mutant audit. Không có biên nhận miễn neo ứng viên thật trong hồ sơ giao. Riêng M10, blob r2 thiếu dòng `dieu_kien_merge: ADR-0060@…` nên không viện dẫn hiệu lực của nhánh mới qua token; phép phân loại M3 ở đây theo yêu cầu review và cổng phân loại cục bộ.

## NGOÀI RANH GIỚI

- Chuyển #2133 tên Git cần quote trong porcelain, tên byte không phải UTF-8 và nhiều gốc resolve về một đường dẫn. Một ứng viên lặp có thể tạo nhiều dòng và đếm lặp trong `hong`. **CHỜ ĐIỀU PHỐI ĐO** với hai gốc alias cùng trỏ vào clone lỗi và đối chứng hai gốc khác nhau.
- Các đích I/O hiếm như tệp biên nhận là liên kết trỏ vào dữ liệu của một clone đang được dọn. T có đường ghi trong lượt dừng mà B không có, và dùng `write_text` trên đích được chỉ định. Đây là khác biệt của việc ghi báo cáo khi cấu hình đích trùng dữ liệu, ngoài đường gỡ ứng viên. **CHỜ ĐIỀU PHỐI ĐO** cho đối chứng đích thường và đích alias.
- Mất mọi kênh ghi, stderr lỗi, và ngắt bên ngoài `Exception` thuộc giới hạn nêu trong đặc tả. `stdout-full` không có biên nhận khi chỉ có stdout và đích ấy hỏng. Hai phép đo stderr lỗi đều giữ biên nhận ở T. Đường dẫn dài, Windows gỡ dở và chuyển lịch bỏ wrapper có phần việc riêng của #1997. Giữ kho cấp đối tượng thuộc #1996.

## GHI NHẬN

- Ranh giới bỏ qua được một gián đoạn đáng kể ngay trong lượt: đặt clone cấp đối tượng `z` sau clone hỏng, một clone dùng bình thường tạo bằng `git clone --shared` ở ngoài gốc dọn mượn đối tượng của `z`. B dừng trước `z`. T có thể đổi tên `z` rồi trả 3, khiến kho mượn không truy cập được các đối tượng qua đường cũ cho đến khi khôi phục tên. Cơ chế đó có bằng chứng từ `dung_chung --ap-dung`; tổ hợp thêm lỗi trước kho cấp để so trực tiếp B/T **CHỜ ĐIỀU PHỐI ĐO**. Đây là giới hạn đặc tả đã nêu, và việc đổi tên vẫn có thể đảo ngược.
- Các phép đo đã có chưa cho thấy lượt T đã đổi tên hoặc xoá ứng viên rồi dừng mà không để lại biên nhận ngoài giới hạn đầu ra. Đường `worktree prune` có thể gỡ metadata mà không tự ghi dòng là điểm cần phép đo riêng ở BẢNG SĂN. Sau khi chạm G1, nhánh gọi `prune` bị chặn.
- Bản vá thay điều kiện vận hành đường xoá thật: E4 theo phạm vi đặc tả, E5 không chạm. ADR-0067 QĐ2/4/5 tách phép bắt đầu việc #1997 và chỉ thị chưa đẩy khỏi duyệt băm, lease và duyệt merge neo SHA của chủ kho. Review dùng hồ sơ cục bộ, chưa xác minh comment hay lease ngoài kho và không cấp quyền thực hiện thao tác.
- Hai YAML cục bộ cho thấy đã xét lại hai lớp lượt 1 và có `lop=… loai=dac_ta luot=1`. Trường `can_cu.url` trong các bản cục bộ là đường dẫn tương đối; ADR-0069 Q6 đòi URL HTTP(S) tuyệt đối và metadata comment Issue theo thời gian. Chúng chứng minh nội dung xét lại, còn neo sổ theo Q6 chưa xác minh từ đầu vào offline. Mục sổ cho F01 lượt 2 là một mục độc lập.
- Trần ADR-0069 Q2: r1 đã dùng 2/2 lời gọi gồm lần đứt; r2 dùng 1/2 theo hồ sơ giao. Hai revision đã qua review trong trần 3; hai verdict đặc tả, chưa có lượt review mã trong hồ sơ. Lý do mở lượt mới là bản vá bỏ hàng đợi và hợp đồng lỗi mới sau verdict r1.

Biên nhận `verdict_lop.v1` qua `kiem-verdict dac_ta-2.json --truoc <dac_ta-1.json>`, rc 0. Hai bản JSON khớp từng byte.
