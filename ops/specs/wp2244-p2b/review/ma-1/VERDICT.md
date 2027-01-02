verdict: changes_requested
reviewed_sha: 285350d6f0489436307793986e024f686fdeb84c
base_sha: ce07bc4bb89c2c0adb5b8fd2faa61aa8ee04cff1
spec_sha256: 4d25f7cdb34dba3f99ffcce1e2b89f851516bccdde79f979391e3cde1dc5802e
tree_sha: a80cfb86a047bcf630a14bead979d44b44c7c89c
packet: wp2244-p2b r1 g1 · ma/1
reviewer: OpenAI Codex · GPT-6 · Codex API với shell tại máy · phiên đọc độc lập
reviewed_at_utc: 2027-01-02T08:01:56Z

T có đúng một cha B. Cây T đúng bằng B cộng bản vá đóng băng và A1, A2 đều đạt trên Linux. Kết luận sửa lại vì T có đường làm mất dữ liệu mà M giữ và còn hai vế L1 chưa đạt. Có **0 P0, 2 P1, 2 P2, 2 P3**.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Các ID trong bảng này thuộc hồ sơ đặc tả `ho-so/p2-review/`. Bản ghi JSON hiện tại là lượt mã đầu của packet kế nhiệm và có `doi_chieu: []`.

| ID nguồn và lớp | Nhãn PROTOCOL §8 | Bằng chứng tự đo và giới hạn |
| --- | --- | --- |
| F04, `dac-ta-1..3`, `lich-thu-lai-khong-bao-trum-loi-tai` | **ĐÃ VÁ THẬT** | Trên T, chạy `r2244k_lich_chay_ban_trong_kho` bằng cả hai Python. Fixture xác nhận clone và reset lần ba thành công, fetch ba lần hỏng thì rc 1, không gọi wrapper và nhả khoá. T:7,58–74 ấn định 60 giây, kiểm rc của ba lệnh tải và HEAD. Fixture rút mỗi lần nghỉ còn 1 giây. Các vấn đề về vị trí Git và ý nghĩa của kiểm index thuộc lớp F08 nguồn. |
| F05, `dac-ta-1..3`, `lich-so-ban-chep-khong-chinh-xac` | **ĐÃ VÁ THẬT** | Cùng phép chạy xác nhận BOM/LF so với CRLF cho rc 0, Unicode dựng sẵn so với tổ hợp cho rc 5, mã lỗi wrapper và thiếu biên nhận thắng 5. T:77–81 dùng `ReadAllText`, bỏ CR và so Ordinal. Trường hợp tệp thật sự vắng khỏi index nhưng còn trên đĩa đã chạy qua. Chưa chạy ca lỗi I/O khi đọc tệp lịch, đường catch rc 1 ở T:78,102. Sai phân loại tên trong index thuộc F08 nguồn. |
| F08, `dac-ta-2..3`, `pham-vi-tham-quyen-xoa` | **VÁ HỜ** | Cả hai phép chạy `r2244k` tự xác nhận Gitfile hợp lệ và `.git` mất HEAD bị chặn, kho cha và metadata của ca Gitfile giữ nguyên. Gitfile đã khép. Truy vấn chỉ đọc trên Git thật cho thấy `--work-tree .` vẫn đổi cây đích và `--git-dir .git` vẫn cho phép vị trí chung ở ngoài. Cũng tự đo được `ls-files --error-unmatch` nhận thư mục qua tệp con. Xem F03, F04 của lượt này. Đọc byte hoặc kiểu qua snapshot commit, sparse checkout và thay đổi sau reset đã được nêu thành giới hạn, giữ dấu vết lịch sử của phần đó. |

## FINDING

### F01 · P1 · `kho-muon-doi-tuong-khong-duoc-giu` · Ranh giới (1)

**Bỏ gốc quét phần sót cũng bỏ các thông tin có thể giữ lại một kho khác.** So M:62–70 với T:82–95 và `ops/don_rac_may_boc.py:194–208,257–272`. Giữ cùng wrapper cho M và T. Với gốc `R`, thư mục `R/.dang-xoa-cu` không có `.git` ở ngay trong nó, nhưng có clone con `R/.dang-xoa-cu/muon`. M đưa cả `R` và `R/.dang-xoa-cu` vào danh sách. Wrapper giữ chính phần sót và vẫn thấy metadata của clone con. T chỉ đưa `R` vào. `nguon_chung` chỉ xem từng con trực tiếp của từng gốc, nên mất chốt này.

- Nếu clone con có alternate trỏ vào kho nguồn `R/nguon.don-rac-cho-<mốc>-<mã>` đã qua cửa sổ chờ, mọi chốt khác đạt, M giữ kho nguồn với `may.nguon_chung`. T có thể gỡ kho đó ngay trong lượt `-Go`, làm clone còn lại mất đối tượng mà nó mượn. Với kho nguồn chưa mang tên chờ, lần đổi tên đầu tiên cũng làm đường dẫn alternate cũ mất hiệu lực.
- Cùng lỗ hổng với cả hai đường alternate mà wrapper dò, `.git/objects/info/alternates` và `objects/info/alternates`, và với Gitfile của clone con trỏ đến Git directory riêng nằm trong kho nguồn. Trường hợp `--separate-git-dir` có thể làm mất cả HEAD, index và refs riêng của clone con. Chốt đếm worktree liên kết của kho nguồn không phát hiện một Git directory riêng được chứa trong `.git` của nó. `chot_ben_trong` bỏ qua chính `.git` ở gốc ứng viên.
- Việc bỏ gốc còn bỏ tín hiệu kho con hỏng. Nếu một kho con có thư mục `.git` nhưng không đọc được HEAD, M quét đến nó và bật chốt `D8.doc_loi`. Đặt clone đủ điều kiện xoá sau nó trong gốc cấu hình thứ hai. T có thể gỡ clone sau vì kho hỏng biến mất khỏi danh sách. Đường này còn cho T đi tới xoá refs cục bộ, prune metadata worktree và xoá bản sao lưu quá hạn, các bước M dừng trước đó. Các đường ra nằm ở `ops/don_rac.py:762–791,989–1036`.

Các ca sẵn `r2244a` và `r2244b` đều rc 0 trên T. Chúng xác nhận chốt của wrapper giữ nguồn alternate/Gitfile và dừng xoá sau kho hỏng khi clone ấy nằm trong tập quét. `r2244k` xác nhận T bỏ gốc phần sót ở bước lập đối số. Hệ quả ghép hai bước được suy từ mã trên Linux và Windows, với đường dẫn hợp lệ và quyền tương ứng. Khi tách phạm vi được dọn khỏi phạm vi cần quan sát, cần giữ được thông tin phụ thuộc và chặn xoá nếu thiếu thông tin cần cho quyết định giữ.

**CHỜ ĐIỀU PHỐI ĐO** — chạy M và T với cùng wrapper trên hai bản sao fixture cô lập, đo đường dẫn Gitfile, alternate và dữ liệu của ứng viên sau lượt thật, rồi lặp với một kho hỏng đứng trước ứng viên đủ tuổi xoá.

### F02 · P2 · `pham-vi-chot-giu-thu-muc` · Ranh giới (2), (3)

**Quy tắc chọn gốc phần sót nhận sai tên và có đường bỏ qua chốt.** T:82–89 có hai đường thêm gốc.

- T:86 dùng overload `StartsWith(string)` theo culture. Trên pwsh 7.4.6 ở máy review, tên `.dang<U+00AD>-xoa-cu` trả `True` với overload này và `False` với Ordinal. M vẫn mở thư mục thường tên đó nếu nó có clone con trực tiếp. T loại nó dù tên không có tiền tố ký tự `.dang-xoa-`. Quy tắc tên của wrapper dùng `str.startswith`.
- T:84 thêm mọi gốc khai trực tiếp. Nếu cấu hình liệt kê cả `R` và `R/.dang-xoa-cu`, lần duyệt con tại `R` bỏ qua phần sót, nhưng vòng ngoài vẫn truyền chính thư mục ấy làm `--goc-clone`. L1 không khai ngoại lệ khi cấu hình liệt kê cả cha và con.

Đo trực tiếp phép so tiền tố trên Linux. Đường khai cha lẫn con và ảnh hưởng locale Windows được đối chiếu từ mã. Tiêu chí đóng là kiểm cùng một quy tắc tên ở mọi điểm đưa gốc vào phạm vi dọn, đồng thời giữ dữ liệu quan sát mà F01 cần.

**CHỜ ĐIỀU PHỐI ĐO** — đo danh sách gốc trong biên nhận với tên giả có U+00AD và với cấu hình khai cả gốc cha lẫn thư mục con phần sót.

### F03 · P1 · `pham-vi-tham-quyen-xoa` · Ranh giới (1), (2), (3)

**Git directory và cây làm việc được chọn theo hai quy tắc khác nhau.** T:59–74 đổi từ `git -C "$Cc"` sang `--git-dir .git --work-tree .`.

- Cùng trạng thái đĩa và cùng môi trường có `GIT_WORK_TREE` trỏ đến một cây phụ, M reset cây phụ, T reset thẳng `cong-cu`. Ví dụ commit tải về bắt đầu theo dõi `x` trong khi `cong-cu/x` là tệp cục bộ chưa theo dõi. `reset --hard` của T ghi đè nó, M reset cây phụ và không đụng vào tệp ấy. Điều này xảy ra trước khi kiểm index hay gọi wrapper, kể cả lượt chạy khô. Với đúng dạng lệnh M và T, tự đo chỉ đọc bằng `rev-parse --show-toplevel`: M trả `cay-B`, T trả `cay-kho`, cả hai rc 0. Cấu hình `core.worktree` trong Git directory và kho được đánh dấu bare cũng cần xét khi ép cây làm việc. Probe dùng `-c core.worktree=…` trên cây hiện tại cho cùng đích ở hai cách gọi và chưa xác minh trường hợp cấu hình lưu trong kho.
- T:61 loại Gitfile, nhưng cho qua đường dẫn `.git` khi nó là symlink tới một thư mục. Probe PowerShell trên liên kết thư mục có sẵn trả `SymbolicLink` và `Test-Path … -PathType Container` trả `True`. Junction Windows và chính `cong-cu` là liên kết cũng cần được kiểm tại ranh giới vị trí. Một thư mục `.git` thật vẫn có thể dùng metadata chung ở ngoài qua `commondir` hoặc `GIT_COMMON_DIR`. Probe với `--git-dir .git --work-tree .` và `GIT_COMMON_DIR` trả ref dưới `cay-B/.git` dù Git directory được in là `.git`. Index và object directory riêng qua `GIT_INDEX_FILE` và `GIT_OBJECT_DIRECTORY` cũng được Git giữ nguyên, đã đo bằng `rev-parse --git-path`. Những vị trí này có thể nhận ghi từ fetch/reset hoặc cho `ls-files` đọc index ngoài. Đây là ranh giới vị trí trước reset, tách với giới hạn đã khai về việc đọc worktree sau reset.

Cần xác nhận chính kho và cây làm việc được lịch quản lý trước thao tác ghi. Các probe trên Git 2.43.0 chỉ đọc. Trường hợp mất tệp được suy từ ngữ nghĩa `reset --hard`. Trên Windows Git cũng nhận các đối số ấy, còn cách Git for Windows và NTFS giải quyết reparse point chưa được đo.

**CHỜ ĐIỀU PHỐI ĐO** — đo đích thực tế cùng byte/ref trước và sau M/T trên fixture có cây làm việc riêng và metadata ngoài, gồm symlink hoặc junction trên Windows nếu môi trường hỗ trợ.

### F04 · P2 · `pham-vi-tham-quyen-xoa` · Ranh giới (2), (3)

**Kiểm index nhận một tiền tố đường dẫn như một tệp có tên chính xác.** T:71–80 dùng ba pathspec với `git ls-files --error-unmatch`, rồi T:93–98 gọi Python. Truy vấn chỉ đọc bằng chính cờ đó trên `docs/adr` trả rc 0 và liệt kê các tệp con dù index không có mục tên `docs/adr`. Với index ổn định ngay sau reset, từng đường sau có thể là thư mục được biểu diễn bằng các tệp con trong index.

- `ops/don_rac_may_boc.py` và `ops/don_rac.py` đều có thể qua cổng khi thiếu đúng mục mang tên đó. T gọi Python dù L1 yêu cầu rc 1 trước Python. Nếu đường wrapper là thư mục có entry point Python, Python có thể chạy entry point ấy. Nếu đường lõi là thư mục, wrapper thật thất bại khi nạp nó sau khi Python đã được gọi.
- Với `ops/don_rac_chay_may.ps1`, index thiếu mục đúng tên nhưng có tệp con. T coi là có bản lịch rồi `ReadAllText` trên thư mục gây rc 1. Theo L1, vắng mục đúng tên phải cảnh báo và chạy tiếp, với rc 5 nếu wrapper thành công.
- T:75–76 cũng dùng mọi mã lỗi của truy vấn lịch như tín hiệu vắng tên. Một lỗi đọc index có thể đi cùng đường cảnh báo rồi tiếp tục. Cần phân biệt lỗi truy vấn với kết quả đã đọc được index và xác nhận không có đúng tên. Trường hợp lỗi phát sinh do thay đổi sau reset nằm trong giới hạn đã khai.

Vế đang mở là kiểm đúng tên trong index trên trạng thái ổn định. Vế xác thực byte hoặc kiểu từ commit vẫn theo giới hạn chủ kho duyệt. Ngữ nghĩa pathspec độc lập với PowerShell, và đường đọc thư mục áp dụng trên cả Linux lẫn Windows. **CHỜ ĐIỀU PHỐI ĐO** — dùng fixture mỗi lần thay một trong ba tệp bằng thư mục có mục con được theo dõi và kiểm quyết định gọi Python, cảnh báo cùng mã thoát theo L1.

### F05 · P3 · `nghiem-thu-khong-phu-tung-chot` · Nợ #2133

Ca mới dùng wrapper ghi đối số, không đo hậu quả của việc bỏ gốc lên chốt giữ của wrapper thật. Fixture chỉ có một gốc cấu hình và một tên phần sót ASCII. Nó cũng chỉ kiểm `.git` hỏng bằng cách bỏ HEAD, cùng Gitfile hợp lệ. Chưa thử cây hoặc metadata tách biệt, từng tên thiếu chính xác trong index, lõi vắng mà đĩa còn tệp, hay lỗi I/O khi đọc bản lịch.

Ở `ops/don_rac_test.py:3397–3403`, ca đếm lỗi Git thật cho fetch nhưng kiểm số lần bằng dòng log của lịch ở hai ca `.git` hỏng/Gitfile. Điều kiện `hong is giau or ...` bỏ so ảnh metadata công cụ riêng cho fetch hỏng, dù L2 kể kiểm đó cho cả ba tình huống. Ảnh cha chỉ so `.git` và một đường `ops` chưa tồn tại. Ở nhánh thiếu pwsh, có mười chuỗi ở vòng cuối cộng một chốt `$Nghi = 60` ở đầu. Ca tĩnh đếm sự hiện diện của chúng. A2 yêu cầu chạy có pwsh và tất cả phép đo yêu cầu đã đạt.

**CHỜ ĐIỀU PHỐI ĐO** — nối đối chứng với wrapper thật, từng tình huống index/vị trí và ảnh đầy đủ của cả ba đường tải hỏng khi trả nợ.

### F06 · P3 · `ca-lich-cho-vo-han` · Nợ #2133

`ops/don_rac_test.py:3374–3391` chờ log lần tải thứ N bằng `while` trước khi vào `communicate(timeout=40)` và khối `finally`. Nếu tiến trình còn sống mà không ghi log mong đợi, gọi riêng ca có thể kẹt ở đoạn chờ. Nếu thao tác khôi phục fixture ném lỗi, tiến trình cũng có thể thoát khỏi nhánh dọn hiện tại. Timeout ở ma trận và harness đột biến là lớp ngoài. T hiện tại đã chạy hết các lượt yêu cầu.

**CHỜ ĐIỀU PHỐI ĐO** — đo ca gọi riêng với tiến trình không phát tín hiệu và với lỗi khôi phục, kiểm hạn tổng và việc thu hồi tiến trình trong cả hai nhánh.

## BẢNG LỚP

| class_slug | Biểu hiện và mức cao nhất mở | Nguồn và số lần | Cách đóng lớp |
| --- | --- | --- | --- |
| `kho-muon-doi-tuong-khong-duoc-giu` | F01 · P1 · alternate ở hai vị trí, Gitfile và tín hiệu kho hỏng | Kế thừa 2 → 3, ma/1 T | Giữ quét phụ thuộc và lỗi của phần sót trong đường quan sát, kiểm ứng viên bị giữ qua lượt thật với cùng wrapper. |
| `pham-vi-chot-giu-thu-muc` | F02 · P2 · bỏ nhầm tên, giữ gốc con khai trực tiếp | Kế thừa 2 → 3, ma/1 T | So tiền tố theo ký tự và áp điều kiện cho mọi đường thêm gốc. Kiểm gốc thực với cả hai cấu hình. |
| `pham-vi-tham-quyen-xoa` | F03, F04 · P1 · đích reset, metadata, ba mục index và lỗi truy vấn | Kế thừa 2 → 3, F08 đặc tả nguồn và ma/1 T | Xác nhận vị trí trước ghi. Kiểm tên chính xác và lỗi đọc index sau reset. Hai chỗ kiểm phục vụ hai thời điểm và không thay được nhau. |
| `nghiem-thu-khong-phu-tung-chot` | F05 · P3 · các khoảng hở của fixture, tín hiệu Git và ảnh cây | Kế thừa 2 → 3, ma/1 T | Thêm tín hiệu trực tiếp cho từng thuộc tính khi trả nợ #2133. |
| `ca-lich-cho-vo-han` | F06 · P3 · hạn chờ và thu hồi tiến trình | Mới 0 → 1, ma/1 T | Dùng hạn xuyên suốt và dọn fixture/tiến trình qua mọi đường lỗi khi trả nợ #2133. |

Có 5 lớp mở với 6 ID. Bốn lớp kế thừa chạm lần thứ ba, cần checkpoint và mục sổ `xet_lai_cach_lam` mới neo lượt này theo ADR-0068 Q1 và ADR-0069 Q4/Q6. Lớp thứ ba trong bảng có hai finding nhưng chỉ tính một lần xuất hiện. Chưa lớp nào chạm lần thứ năm. Đây là lượt mã thứ nhất của packet, chưa có chuyển tiếp cùng loại để tính hội tụ.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng và kết quả |
| --- | --- |
| Cây sai bản vá hoặc phạm vi lease rộng hơn | OID, băm tệp và blob đóng băng khớp, A1 dương trên T và âm trên B. Write set đúng 3 tệp, 222 dòng thêm. |
| Thất bại của clone, fetch và reset ảnh hưởng tiếp tục hoặc khoá | Đọc T:21–75,102–108 và chạy `r2244k` trên hai Python, cộng đột biến tải và khoá. | 
| Khác nguồn hoặc đích ở bước tải | Đối chiếu M:54–61 với T:57–75, probe vị trí Git và kiểu liên kết PowerShell. F03. |
| Chọn tệp theo index, byte bản lịch và ưu tiên mã thoát | Probe pathspec thư mục và ca thật về BOM/CRLF, Unicode, mã Python và biên nhận. F04 ở cổng index. |
| Tập gốc dọn và dữ liệu mà wrapper dùng để giữ | Theo luồng đối số M:62–75 và T:82–96 sang `nguon_chung` và chốt `hong`. Chạy các ca `r2244a/b/e/g`. F01, F02. |
| Giữ nguyên hành vi còn lại của M | Diff toàn tệp. Đầu tệp đổi chú giải/BOM, T:7 tắt lỗi native như L1. Sau đó chỉ có hunk tải, kiểm HEAD/index, so bản chép, lọc gốc, đổi đường wrapper, thêm rc 5. Đọc các khối giữ nguyên về proxy HKCU, tên log và biên nhận, lấy/nhả khoá, `-Go`, tham số repo/remote/kho/gương/sao lưu/giữ và xoá log cuối lượt. |
| Mất mục bảng hoặc bỏ qua CI khi diff chỉ chạm script | So thứ tự và toàn bộ dữ liệu tuple của ba bảng B/T, kiểm hàm lập lịch với từng đường dẫn một và đường không liên quan. Không mất mục. L3 đạt. |
| Ca xanh do chỉ coi có log, hoặc bế tắc trong lúc chờ | Đọc oracle test, ma trận và harness phân hạng, kiểm 26 đối chứng và 11 đột biến đã định. F05, F06. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, pwsh 7.4.6, Python 3.13.18 và 3.11.18. A2 chạy từ `cay-kho` với `pwsh/bin` trên PATH. Kết quả dưới đây neo vào T hoặc đối chứng B ghi riêng.

| Phép đo | Nguồn, rc và bằng chứng | Trạng thái |
| --- | --- | --- |
| OID, băm và phạm vi | `git rev-list --parents -n 1 HEAD` cho T và một cha B. B ở `cay-B`. Băm spec và vá khớp với `sha256sum` và blob ở OID spec `3b0b619630783d15939f92b22add9cbaf27d656b`. Băm vá `b1442dd0668f37ee3c1add2775d82a00c4ae88f3a20a5236bdd36906c928cedd`, M `a63fe66358ceb4556d4582aef53909c32e9fa914384c06d5341c0b9a194f4efa`. `git ls-tree` khớp các blob/mode B/T, kể cả hai tệp công cụ. Write set đúng lease và băm `02a602436710b21f0a156a57f00a1c9c44daa203312e4c5021f43dccb1329a0b`. Numstat lần lượt +1/−1, +108/−0, +113/−4. ADR-0053 có neo ở first-parent master cục bộ, 3/6 tệp, 222/450 dòng thêm. | passed |
| A1 dương | `bash a1-r1.sh <cay-kho tuyệt đối> B T <noi-dung-r1.patch tuyệt đối>`, rc 0, `A1 DAT a80cfb86a047bcf630a14bead979d44b44c7c89c`. | passed |
| A1 âm | Cùng lệnh thay T bằng B, rc 0 theo hợp đồng đầu ra, `A1 DO`, cây thực `43c359bc9dbbff1fbbb4cd10e9036f363bfe164c`. Khớp `do-san/a1.log`. | passed |
| A2 hai ca, hai bản Python | `python3 -B ops/don_rac_test.py --mot-ca <ca>`, rồi `/usr/bin/python3.11 -B …`. Cả `r2244k_lich_chay_ban_trong_kho` và `l03_ps1_tinh_va_mac_dinh_in` rc 0 trên mỗi bản. | passed |
| A2 đột biến | `python3 -B ../do-san/db96.py '^r2244_lich' 'a^' 1 0`, rc 0, `11 / 11` theo bộ phân hạng `GIET`. | passed |
| A2 ma trận | `python3 ../ma-tran-r1.py "$PWD"`, rc 0, `XONG 26`, 26 dòng `OK` rc 3, 0 dòng `***`. | passed |
| A2 Ruff F | `python3 -m ruff check --no-cache --select F ops/don_rac_test.py`, Ruff 0.17.8, rc 0, `All checks passed!`. Phạm vi phép này là lint F của tệp test. | passed |
| A2 diff và Python 3.11 | `git diff --check HEAD^ HEAD`, rc 0. `PY311=/usr/bin/python3.11 python3 -I ops/bien_dich_py311.py`, rc 0, `bien_dich_py311: 113/113`. | passed |
| Bảng kiểm B → T | Nạp hai module bằng Python `-B` trong từng checkout và so dữ liệu theo thứ tự. `CA` 130 → 131, thêm đúng `r2244k`. `DOT_BIEN` 385 → 396, thêm đúng 11 tuple `r2244_lich_*`. `TU_KIEM` 15 → 15 y nguyên. | passed |
| L3 chọn bộ CI | `loi_phu_thuoc` trả `[]`. `chon_bo` và `lap_lich` chọn `ops/don_rac_test.py` cho diff đơn lẻ của từng script thêm tại dòng 971. Đối chứng chỉ chạm `ops/doc_snapshot.py` không chọn. rc 0. | passed |
| Chốt wrapper để đối chiếu M/T | `python3 -B ops/don_rac_test.py --mot-ca` riêng từng ca `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244e_sao_luu_va_go`, `r2244g_xem_ben_trong_dung_pham_vi_go`. Cả bốn rc 0. Ca g dùng mô phỏng cờ junction. Chưa có phép đo junction thật của Windows. | passed |
| Probe chỉ đọc cho findings | Git `rev-parse --show-toplevel`, `--git-common-dir`, `--git-path` và `ls-files --error-unmatch docs/adr` đều rc 0. So tiền tố và phân loại liên kết thư mục qua pwsh rc 0. Đầu ra chi tiết ở F02–F04. | measured |
| CI registry trọn bộ do điều phối giao | `do-san/ci_dang_ky.log` trên cây mà điều phối xác nhận bằng T, có `TỔNG: ĐẠT` và `PHẢN CHỨNG: 2381/2381 đỏ đúng`. Log không kèm rc độc lập, reviewer đọc lại bằng chứng dương. | passed theo log giao |
| A3 còn lại | Trọn `ops/don_rac_test.py`, `scripts/tl.py --selftest` và CI PR Linux đợi approve theo ADR-0072. | not_run |
| Windows và full mutant audit | Theo phép miễn nêu dưới đây. | owner_waived, not_run |

## CHỐT WINDOWS

M3 bước 1 không khớp vì đây là packet mã. Dừng ở **bước 2, `required`**. Diff thêm `.ps1`, sửa `.claude/dev/**`, và đặc tả/lease khai `windows: required`. Không đến nhánh miễn tài liệu hoặc `unknown`. Rà mã PowerShell, Git, I/O đường dẫn và NTFS ở các finding như đã ghi. Không có cặp kết quả local Windows B/T hoặc CI Windows để xét xanh theo M3(a)–(c).

Chủ kho đã miễn CI Windows, phép đo Windows, full mutant audit và CI hậu merge cho kế hoạch, theo Issue #2100 comment 8148417511 được đặc tả và lease dẫn chiếu. Ghi `owner_waived` và `not_run` cho các phép tương ứng. Lượt này chưa approve T và chưa có biên nhận K6 neo một SHA được approve.

## NGOÀI RANH GIỚI

- L1 đã khai tin worktree trên đĩa sau reset, kể cả sparse checkout, người khác sửa tệp, hoặc lượt lịch chạy chồng nhau. Hệ quả do thay đổi byte/kiểu sau reset và tính nhất quán giữa index với worktree thuộc giới hạn này. Giá trị đầu vào khi chạy và xác định vị trí trước reset vẫn là phần được review.
- M đã có khoảng cách hỏi–ghi khoá, tên chủ khoá dùng chung, khoá 75 phút không gia hạn, nhận diện biên nhận bằng sự hiện diện và tên theo giây. M cũng đọc JSON và lập nhật ký trước `try`, xử HKCU khi thiếu proxy môi trường, dọn log quá 90 ngày trong `finally`, và có thể bị dừng trước khi nhả khoá. Ghi các nợ nền vào danh mục #2133. Việc kéo dài thời gian khoá do các lần thử tải đã khai ở L1.
- Hậu quả do dùng phiên bản wrapper khác nhau giữa hai máy và trong kho thuộc các gói trước. Các ví dụ mất dữ liệu trong verdict giữ cùng một wrapper. Chuyển lịch trên máy, công cụ lõi, wrapper và launcher kiểu cũ thuộc phạm vi khác.
- Các khoảng hở của ca kiểm là nợ P3 ở F05/F06. Chưa đo clone bị dừng đột ngột, bản lịch checkout không đọc được hoặc khoá quá hạn do tải chậm. **CHỜ ĐIỀU PHỐI ĐO** — kiểm ba tình huống này nếu cần bằng chứng cho phần chuyển lịch.
- ADR-0070 D6b/D8 là ranh giới của lịch dự phòng. Không có thao tác áp dụng lên kho hay lịch của chủ máy trong lượt này. Đặc tả khai E4 theo ADR-0067, nên chốt chủ kho và neo SHA vẫn thuộc mốc land.

## GHI NHẬN

Review trước push, trên checkout detached đúng OID, ở chế độ sandbox workspace-write và với yêu cầu chỉ đọc hai cây. `TMPDIR` nằm ngoài hai checkout, dưới 1 GB. Dùng `-B` hoặc chế độ không cache cho các lệnh tương ứng. Kiểm trạng thái cuối gồm tracked, untracked và ignored, so lại HEAD/tree, diff và băm index. Hai ảnh chỉ chứng minh không thấy delta ở các mốc đã kiểm. Không gọi mạng hoặc GitHub, không push. Bản vá bị đóng băng, vì vậy sửa các đường P1/P2 cần đặc tả/bản vá được duyệt lại cùng ứng viên mới, đi qua checkpoint theo lớp.

Bản ghi `ma-1.json` đạt `kiem-verdict` rc 0. `cmp` rc 0 xác nhận bản giao `ket-qua.json` khớp từng byte.

KET_LUAN: changes_requested
