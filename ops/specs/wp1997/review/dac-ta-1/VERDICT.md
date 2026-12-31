verdict: changes_requested
reviewed_sha: 7794c855ee558132761e0e2084035978d12fb5de
spec_sha256: f5a535ca5b0015969aa985193cfb84692b935b733d97062dbe38173b899256ae

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt review đặc tả đầu tiên của wp1997. Lần gọi bị ngắt chưa có verdict.

Lời gọi bị ngắt review bản nháp commit `493d9ed32d22a128dfde99b06dc2994314e2d72c`, SHA-256 `b7d0678d277b5bedb838bf9c935d764b2f2a962eb4b862fe6ef20c73e29c2efe`. Hai biểu hiện đã vá ở bố trí gốc. Trong `thu-tu` và đối chứng, T chặn tag riêng ở đúng vị trí của B, trước khi đổi tên nguồn, cả ba mục và commit riêng của `b` còn đọc được. Trong `dung-stderr`, cả hai trả 1 khi stderr hỏng nhưng T có JSON với `dung.ma=3` và mục đã đổi tên. Ca `r1997c` đo thêm nhánh ngoại lệ khác `Dung`.

## FINDING

### F01 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Điều (3)

G1, giới hạn về thư mục hỏng, giới hạn về lỗi ở pha làm thật và câu cuối mục *hinh_dang_ke_thua* mô tả cùng một chốt dựa trên lỗi từng mục. T thực tế chặn theo **ngoại lệ thoát khỏi hàm xử lý** và danh sách `hong`, không theo kết quả từng mục.

- **Đã đo.** Trong `ref-thieu`, clone `a` có một nhánh cục bộ trỏ tới commit thiếu đối tượng. `rev-parse HEAD` qua được, nhưng `cat-file -t` thất bại. `neo_may_chu` đổi lỗi thành `giu/D8.neo`. Cả B và T xoá clone chờ đủ hạn `b`; T trả 0, không có `dung`. Trong đối chứng mất gương sau tiền đo (`guong-loi`), B và T giữ các clone bằng `D8.neo` nhưng vẫn xoá gói cũ. Phải phân biệt ref thực sự không có trên máy chủ với phép đọc kho hoặc gương bị lỗi.
- **Theo mã.** `cay_git_dung` gom lỗi đọc cây của mục chờ với trường hợp cây không còn đúng loại (`D8.cho_xoa`). `xu_ly_thuong` gom lỗi đọc dấu và lỗi hỏi Issue vào `D8.dau`. Hai nhánh đều có thể trả kết quả mà không báo chốt chặn. Khi đổi tên worktree hợp lệ nhưng đang bị khoá, Git từ chối, `xu_ly_git` ghi `loi` rồi trả về. `lenh_may` vẫn chạy hàng đợi xoá, dọn nhánh và gói cũ nếu không có `hong`. Trong hàng đợi, lỗi sao lưu, gỡ clone/worktree hoặc thư mục thường dạng `OSError` cũng ghi `loi` và tiếp tục, trái câu “Lỗi ở bước làm thật cuối lượt dừng ngay”. Lỗi không thoát khỏi hàm vẫn có thể khiến lượt trả 4, hoặc 0 với nhóm `giu`/`khong_do_duoc`. [Mã ứng viên, dòng 723, 753, 762, 782, 894–995](cay-T/ops/don_rac.py)
- **Biên nhận theo pha.** A đủ hạn đã qua xét khô nằm trong `xoa`, chưa vào `bn.d["muc"]`. Nếu B kế tiếp ném `Dung` vì tag chỉ có ở máy và chưa có mục nào khác, T dừng không có biên nhận. Bố trí đầu của `r1997d` đi đúng nhánh đó và chỉ chốt việc chưa xoá. G5 chi tiết đặt điều kiện là đã *ghi* mục, trong khi `objective` hứa theo mục đã *xét*. Trường hợp này chứng minh hai điều kiện khác nhau, dù lượt đó chưa đổi tên hay xoá. Cùng điểm rơi với `D8.lon` đang nằm trong hàng đợi. Giới hạn “mọi mục đều không đọc được thì mỗi mục một dòng `D8.doc_loi`” cũng chỉ áp được cho nhóm lỗi thực sự thoát vào `hong`.
- **Vá theo lớp.** Chốt một hợp đồng trạng thái cho từng pha: giữ hợp lệ, ngoài packet, không đo được, thao tác lỗi và dừng toàn lượt. Nối quyết định đi tiếp và cách ghi mục/rc vào cùng hợp đồng. Giữ rõ ngoại lệ G3 cho đường dẫn chủ kho nêu đích danh. Chốt thời điểm ghi mục đã xét vào biên nhận, kể cả khi hàng đợi bị huỷ. Đồng bộ objective, G1/G2/G4/G5, giới hạn và ca kiểm với chính sách đó. Đóng lớp khi các ca thiếu ref, mất gương, worktree bị khoá, lỗi I/O đầu pha làm thật và dừng với hàng đợi chưa chạy đều cho tác động, rc và biên nhận đúng hợp đồng.

### F02 · P2 · `pham-vi-chot-giu-thu-muc` · Điều (1) và (3)

G1 dời mọi thao tác gỡ tới sau vòng xét và phát lại các tuple `(ham, p, them)`. Tái chạy handler kiểm lại tuổi tệp, ref/Issue và các điều kiện thuộc **loại cũ** của mục, nhưng không xác minh quan hệ giữa các mục hoặc nhận diện mới tại đường dẫn. [Mã ứng viên, dòng 731–800, 894–904, 954–995](cay-T/ops/don_rac.py)

- **Xoá thêm ngoài G3.** Dùng ba gốc theo thứ tự `R`, `R/a`, `S`. `R/a` là thư mục thường có dấu Issue đóng, đủ tuổi. `R/a/z` là clone bình thường có một nhánh chưa đưa lên máy chủ. `S/b` là clone bình thường đã chờ đủ hạn và qua các chốt. Đặt sao lưu ngoài cả ba gốc, không dùng `--giu`. B sao lưu và gỡ `a`; danh sách ứng viên đã có `z` nên Git không vào được đường dẫn vừa mất và B dừng trước `b). T xếp `a` vào hàng đợi, đọc và ghi giữ `z` bằng `D8.neo`, rồi xếp `b`. Pha làm thật gỡ `a` rồi gỡ `b`, và biên nhận vẫn ghi giữ `z` dù `a` đã bị gỡ cả cây. Bố trí dùng các loại ứng viên và cờ gốc lặp do công cụ hỗ trợ. **CHỜ ĐIỀU PHỐI ĐO**.
- **Đổi loại giữa hai pha.** Một thư mục thường đã xếp hàng được thay bằng kho Git tại đúng tên, có dấu Issue và các tệp ngoài `.git` giữ mtime cũ. Handler `xu_ly_thuong` xác minh dấu và tuổi, bỏ qua `.git` khi sao lưu, rồi dùng `rmtree` trên toàn bộ đường dẫn. Lịch chạy có thể gỡ kho vừa tạo và bỏ mất lịch sử chỉ có ở máy. Đồng bộ việc tạo kho với lúc xử lý ứng viên đứng sau: B đã xử lý thư mục thường cũ, còn T vẫn giữ mục chờ kiểu cũ. **CHỜ ĐIỀU PHỐI ĐO**.
- **Vá theo lớp.** Xác minh alias và quan hệ cha–con trước khi cho phép lập kế hoạch xoá. Giữ khi thao tác trên một mục sẽ làm mục đã xét khác mất hiệu lực. Trước khi làm thật, đọc lại loại, căn cước và quan hệ worktree của đường dẫn, rồi chạy các chốt theo đúng loại; đổi đối tượng thì giữ và ghi dấu để xét lại. Đóng lớp bằng so sánh B/T trên các bố trí trên, đối chứng gốc rời nhau, clone/worktree chờ hợp lệ và `--packet`.

## BẢNG LỚP

Nguồn hiện tại là `dac_ta/1`, đặc tả commit `7794c855ee558132761e0e2084035978d12fb5de`, bản vá đã xác minh trên T. Số trước lượt lấy từ `wp1901/DUNG-VA-TACH.md` và `hinh_dang_ke_thua`, theo ADR-0069 Q3.

| class_slug | Finding, mức cao nhất | Kế thừa + lượt này | Cách đóng hoặc căn cứ |
|---|---|---:|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01, P2 mở | 2 + 1 = 3 | Hợp đồng trạng thái/rc/biên nhận từng pha; đo các biến thể ở F01 |
| `pham-vi-chot-giu-thu-muc` | F02, P2 mở | 2 + 1 = 3 | Xác minh căn cước, loại và quan hệ ứng viên; đo đối chứng bố trí F02 |
| `kho-muon-doi-tuong-khong-duoc-giu` | Không tái xuất trong verdict | 2 + 0 | Đóng lỗ của bố trí `thu-tu` đã đo; phụ thuộc tổng quát ghi nhận riêng |
| `xoa-tac-dong-dich-lien-ket` | Không tái xuất trong verdict | 2 + 0 | Mẫu symlink giữ như B, mã gỡ theo nền |
| `nghiem-thu-khong-phu-tung-chot` | Không tái xuất trong verdict | 2 + 0 | A1, A2; đề nghị thêm chốt hồi quy theo hai lớp mở |
| `ban-sao-luu-khong-phuc-hoi-du` | Không tái xuất trong verdict | 2 + 0 | Đường sao lưu/đọc lại không đổi; dùng sai handler thuộc F02 |
| `chay-kho-khong-co-bien-ghi-ro` | Không tái xuất trong verdict | 2 + 0 | Chạy khô đối chiếu các ca A2; thiếu dấu của hàng đợi ở lượt thật thuộc F01 |
| `neo-commit-bi-xoa-cung-clone` | Không tái xuất trong verdict | 2 + 0 | `thu-tu` giữ được commit riêng trên reflog của đối chứng |

2 finding, 2 lớp mở; 0 P0, 0 P1, 2 P2, 0 P3. Đây là verdict đầu nên tỷ lệ đóng lớp N/A. Hai lớp đạt lần thứ ba; ADR-0068 Q1.7 và ADR-0069 Q4/Q6 đòi xét lại cách làm và mục sổ mới neo `dac_ta/1` cho từng lớp trước khi vá tiếp. Ghi cách làm cũ đã xét lại trong đặc tả không thay mục sổ cho lượt này. Chưa tới dừng cứng lần năm.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Tính toàn vẹn và hai cây | Commit và SHA-256 của đặc tả khớp trước review; A1 dựng đúng cây và hai blob mode `100644`. Kích thước khớp từng tệp. So sánh danh sách B/T giữ mọi mục và thứ tự tương đối. |
| G1 · thứ tự xét và luật đủ hạn | `tach_cho` dùng UTC của biên nhận và ngưỡng 15 ngày của B. `m18c`, `m18d`, `m18e`, `m18g`, `r1997d` đạt; `thu-tu` và đối chứng giữ `b` cùng commit chỉ còn qua reflog. `ref-thieu` cho thấy thứ tự dòng biên nhận thay do dời mục làm thật tới cuối, đúng ca G7; không có dòng kép ở các gốc tách biệt đã đo. |
| G1 · danh tính, loại và quan hệ ứng viên | T kiểm lại các điều kiện bên trong handler, giữ nguyên loại, bảng worktree và tham số từ lúc liệt kê. Gốc chồng lấn và thay thư mục thường bằng kho Git giữa hai pha như F02. **CHỜ ĐIỀU PHỐI ĐO**. Gốc lặp/alias, dấu `.git` mọc lại và worktree đổi đăng ký là đối chứng cùng lớp. |
| G2 · phạm vi bắt lỗi | Ba kiểu hỏng HEAD trực tiếp đều cho `D8.doc_loi`, xét qua mục sau, mã 3. `r1997a` đo hai thứ tự, hai chế độ, bảo toàn thư mục chờ, thư mục thường, nhánh và gói cũ. `ref-thieu` / `guong-loi` ghi nhận hai nhánh đọc hỏng có đường khác. F01 còn bố trí worktree khoá, marker/Issue không đọc được và lỗi ứng viên lúc làm thật. **CHỜ ĐIỀU PHỐI ĐO** cho các biến thể chưa có số. |
| G3 · danh sách giữ | `r1997b` đạt với tệp UTF-8 lỗi và tệp đọc được chỉ đích danh. `m13b` đạt. Khi nhận ngoại lệ, tra đúng đường dẫn đã resolve, không dùng nhánh/SHA làm lối miễn lỗi. Đường dẫn kho mượn đối tượng đã biết ở mục Giới hạn. |
| G4 · packet và worktree | `m12f` và `r2162i` đạt. `if a.packet is not None: raise` giữ dừng với ngoại lệ; kiểm chủ sở hữu trong handler và lọc Issue của thư mục thường giữ nguyên. Với mục chờ, G1 áp cả packet và gọi lại các chốt trong handler. G4 chỉ dừng ở ngoại lệ thoát ra; biến thể ghi `loi` không ném thuộc F01. |
| G5 · dừng có biên nhận | `dung-stderr`/đối chứng và `r1997c` xác nhận `Dung`/ngoại lệ khác sau tác động xuất biên nhận trước stderr. `nhanh`, `pr` vẫn in và trả mã `Dung`, còn ngoại lệ loại khác truyền ra. Với `may` có mục, biên nhận chứa `dung.ma` và `dung.ly_do`; lỗi khác `Dung` in traceback và trả 3 khi stderr ghi được. Khác biệt giữa mục đã xét và đã ghi thuộc F01. |
| G6 · lỗi đích biên nhận | `tep-loi-doi-chung` cho JSON stdout + rc 3. `tep-loi-stderr` cho JSON stdout + rc 1 thuộc giới hạn stderr; `stdout-full` không có JSON đọc được, không chỉ định tệp. Đọc mã xác nhận cả ba lệnh dùng `ghi_bien_nhan`; ghi tệp thất bại với `OSError`/lỗi Unicode có fallback; ở nhánh đang dừng, `main` trả lại mã dừng sau fallback nếu stderr còn ghi được. Ca bổ sung theo lớp nếu cần: lỗi ghi tệp trong lượt đang dừng mã khác 3, kiểm stdout và rc gốc. **CHỜ ĐIỀU PHỐI ĐO**. |
| G7 · ca và đột biến | 4 ca mới và 17 đột biến mới đúng tên/số; đúng 2 đột biến mới dùng `m12f`. Điểm neo và đích hợp lệ trên mọi mục. A2 tập trung có 88 đột biến, bao phủ cả 17 ca A2. |
| Hai bộ đọc `don_rac.v1` | `doc-bien-nhan.py` chạy lại rc 0 cho `may` có/không có packet. Bộ thu bỏ `dot:null`; khi ghép đối chứng vẫn giữ biên nhận đợt 1 thật. D5 bác tệp `may` vì schema/packet/đợt; so khóa nghiêm, `dung` thừa cũng không qua. ADR-0070 D10 dùng biên nhận hai đợt; `nhanh` có `dot=1/2` là đường phát được kiểm theo D5, G5 chỉ thêm khóa ở `may`. |
| Bộ bọc và phụ thuộc | 12/12 bố trí có bọc B↔T cùng kết luận và thứ tự mục theo log có sẵn; nhóm HEAD hỏng vẫn mã 0 dưới bọc và mang `may.doc_loi`, không đi vào `hong` của T. Đối chứng không bọc cho thấy đổi tên kho nguồn có thể làm kho mượn rơi `D8.neo`. Bố trí có kho nguồn đứng sau mục hỏng ghi ở GHI NHẬN. |

## BẢNG ĐO

Môi trường Linux `6.18.44-fc-v5796`, Python `3.13.18`, Git `2.43.0`. Provider `openai_codex`, model GPT-6, execution surface Codex API, transport lời gọi sandbox/API. Review chỉ đọc đặc tả và mã, bằng shell cục bộ. Kết quả đo dùng thư mục tạm trong sandbox; A1 tự làm sạch môi trường bằng `env -i` nên `mktemp` bên trong chọn mặc định hệ thống.

| Kiểm | Neo và phương pháp | Trạng thái và bằng chứng |
|---|---|---|
| Đặc tả, B, bản vá, T | `git rev-parse`, `git log -1 -- <spec>`, `sha256sum` và A1 | `passed`. Cây đặc tả `a2b87effdc09529e41c39fef5fb156faf09e444b`. B `29fca3371366f1aa76cbd8a33228b6721a3329fc`, cây `9c7fe48aeb90b43d87f4d3b590429a1c68508364`. T `c992f962970950e520f653ddf351693c3e0d84d2`. Băm patch `b401a4001d1c5aad5807f477c8e050427fcc9bfe79c77345e77150d880a1cbcd` khớp. |
| A1 | `bash a1.sh <cay-T tuyệt đối> 29fca3371366f1aa76cbd8a33228b6721a3329fc c992f962970950e520f653ddf351693c3e0d84d2 <patch tuyệt đối>` | `passed`, rc 0, `A1 DAT 99480cabbbbf4a7f57da637dc3de9da894ab33c5`, cây bằng T. [Log](tmp/a1-review.log) |
| A2, ca riêng | Trong T, `db-a2.py <spec> --dem` lấy ID; `python3 -B ops/don_rac_test.py --mot-ca <id>` song song 4 | `passed`, rc 0 cho từng ID, 17/17. [Mã thoát từng ca](tmp/a2-review.log) |
| A2, đột biến đích | Trong T, `python3 -B ../db-a2.py ../cay-kho/ops/specs/wp1997-r1.md` | `passed`, rc 0, 88/88 đột biến đích bị giết đúng tín hiệu, gồm 17/17 mới; 15/15 tự kiểm phân hạng. [Log](tmp/dot-bien-review.log) |
| A2 kiểm rẻ | `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` tại T; `git diff --check B T` | Cả hai `passed`, rc 0; Ruff in `All checks passed!`. |
| Sổ ca/đột biến | Đọc registry qua `runpy` và so từng mục, thứ tự, tính duy nhất, số lần xuất hiện điểm neo và ca đích | `passed`, rc 0. CA 117→121; DOT_BIEN 326→343; TU_KIEM 15→15; 0 mất, 0 sai neo/đích, 0 tên trùng. |
| B/T không bọc | `python3 -B cay-kho/ops/specs/wp1997/do-goc-va-boc.py <mã B hoặc T>` | Rc script 0 cả hai; 12 bố trí mỗi cây. Xác minh *Lỗi ở B* (1) và (2); (3) đo qua hai bố trí `b-truoc-loi`/`b-sau-loi` bên dưới. [B](tmp/do-B-review.log), [T](tmp/do-T-review.log) |
| B/T 11 bố trí | `python3 -B cay-kho/ops/specs/wp1997/do-bo-tri.py <mã B hoặc T>` | Rc script 0, 11/11 bố trí mỗi cây. `b-truoc-loi`: B xoá b, T giữ b; `b-sau-loi`: cả hai giữ b. T có biên nhận mã 3 cả hai; B không có. Kết quả `ref-thieu` và `guong-loi` phản chứng F01. [B](tmp/do-doc-lap-B-review.log), [T](tmp/do-doc-lap-T-review.log) |
| Bọc B/T | Đối chiếu `do-san/do-B-boc.log` với `do-san/do-T-boc.log`, bỏ cột thời gian | 12/12 cùng rc, thứ tự mục và trạng thái còn lại theo log cung cấp. Chạy lại có bọc `not_run`; nguồn bọc được nêu bằng SHA-256 trong đặc tả, không có trong ba cây giao. |
| Đọc biên nhận, phân loại Windows | `python3 -B doc-bien-nhan.py` | `passed`, rc 0; 4 đối chứng đọc/loại JSON và `Windows M3 required M9 True`. |
| A3 | Trọn bộ `don_rac_test.py`, selftest `scripts/tl.py`, CI Linux exact SHA | `not_run` ở lượt review, theo ADR-0072. `do-san/ca.log` là số đo có sẵn 121/121; không coi A3 đạt từ log đó hoặc từ A2. |
| Kích thước | `git diff --numstat B T` | `+57/−10` và `+107/−0`, đúng hai tệp. 164 dòng thêm, dưới cả 6/450 của ADR-0053 và mức dự phòng 3/300. Token ADR-0053 xuất hiện một lần; OID có tệp, cha đầu chưa có, nằm trên first-parent B và `origin/master` cục bộ, kho không shallow. Lượt offline chưa fetch mới. |

Hai phép đo tùy chọn ban đầu dừng khi tạo commit thử do thiết lập ký commit toàn cục. Chạy lại với ký commit tắt trong riêng tiến trình đo và Git chỉ cho phép giao thức `file`; kho bare dùng làm remote giả đều nằm trong thư mục tạm.

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp: T là diff mã hai tệp Python dưới `ops/`, không thuộc làn lưu trữ M8.
2. Bước 2 khớp: đặc tả khai `windows: required`, và diff thêm `encoding=` vào mã Python. Chốt **required** tại đây. Mã phân loại chạy lại trả đúng kết quả.
3. M9 là chốt riêng, trả `True` vì diff chạm `ops/*.py`. Đo Windows thực, CI Windows, full mutant audit và CI hậu merge đều `not_run` trong lượt này. Đặc tả dẫn miễn của chủ kho #2100 / 8148417511 cho kế hoạch; miễn giữ nguyên phân loại và phải neo lại trên SHA ứng viên được approve. Cổng có dòng miễn exact SHA cho `windows` và `full_mutant_audit`. Lượt offline chỉ đối chiếu lời khai trong đặc tả và mã cổng.

## NGOÀI RANH GIỚI

- Chuyển #2133 các bố trí hiếm của tên/đường dẫn, root trùng hoặc biệt danh resolve thành cùng đường, và lỗi sâu ở đích xuất vượt các đường I/O đã chốt. Root trùng có thể cho hai lượt xét cùng đường ở cả B/T, khác với gốc cha–con làm T xoá thêm ở F02. **CHỜ ĐIỀU PHỐI ĐO** với root trùng/alias và tên worktree cần quote trong porcelain.
- Tổ hợp không có đích biên nhận ghi được và stdout hỏng, stderr hỏng, hoặc bị ngắt ngoài `Exception` thuộc Giới hạn đã biết. `stdout-full` và `tep-loi-stderr` khớp các giới hạn tương ứng. Thay bộ bọc và đo Windows/đường dẫn dài có packet riêng; giữ kho cấp đối tượng là #1996.
- Ở các đường đã đo, chưa thấy trường hợp T đã đổi tên hoặc xoá rồi dừng mà mất biên nhận ngoài giới hạn đầu ra. Quét mã: rename/gỡ clone/worktree và gỡ thư mục thường đều theo sau bởi `them`, kể cả khi bắt `OSError`; nhánh cục bộ và gói cũ cũng ghi mục. `worktree prune` dùng chung với B không ghi một dòng riêng và bỏ qua rc; phép đo có sẵn kiểm chốt worktree chờ mất `.git`, chưa bao phủ trường hợp prune đã có tác động mà lỗi ngoài dự kiến ngắt trước dòng mục kế tiếp. **CHỜ ĐIỀU PHỐI ĐO** nếu có bố trí Git bình thường cho nhánh đó.

## GHI NHẬN

- Chủ kho cho bắt đầu #1997, với chỉ thị chưa đẩy lên GitHub. Bản vá đụng E4 vì thay đổi đường xoá thật và trường hợp G3; không đụng cơ chế cấp thẩm quyền E5. Theo ADR-0067 QĐ2/4/5, chứng cứ cho bắt đầu tách khỏi duyệt băm đặc tả, cấp lease và duyệt merge neo SHA của chủ kho. Lượt này là review đặc tả chỉ đọc archive cục bộ. Bằng chứng #1997/#2100 đến từ lời khai và tài liệu được giao; trạng thái live của comment, lease và các miễn theo SHA chưa xác minh qua mạng.
- Dấu vết thẩm quyền ADR-0069: lời gọi bị ngắt vẫn tiêu một suất r1. Tính lượt này là 2/2 lời gọi Codex cho r1, 1 verdict đặc tả, 1/3 revision đã có review, chưa có lượt review mã trong hồ sơ được giao. Nhu cầu gọi thêm cho chính r1 phải xét đường ra Q3; việc đếm hai lớp lần thứ ba nêu ở BẢNG LỚP. Cách làm cần xét lại là chốt trạng thái thực tế theo pha và xác minh quan hệ ứng viên trước khi áp hàng đợi, kèm phép kiểm đối chứng chứ không chỉ đổi câu thông báo.
- Ranh giới “xoá hay làm mất dữ liệu” có thể bỏ lọt gián đoạn đáng kể của một thao tác đổi tên có thể đảo ngược. Đặt clone cấp đối tượng hợp lệ `z` sau một clone lỗi làm B dừng; một clone bình thường tạo bằng `git clone --shared` ngoài các gốc dọn vẫn mượn đối tượng từ `z`. T có thể đổi tên `z` trước khi trả 3, khiến kho mượn không đọc được đối tượng qua đường dẫn cũ. Đối chứng `dung_chung --ap-dung` đã quan sát tác động đổi tên lên `D8.neo`; bố trí thêm mục lỗi để tạo chênh B/T **CHỜ ĐIỀU PHỐI ĐO**. Đây là nguy cơ mất khả năng đọc ngay trong lượt, có thể khôi phục đường dẫn, chưa có bằng chứng T xoá các đối tượng trong bố trí này.
