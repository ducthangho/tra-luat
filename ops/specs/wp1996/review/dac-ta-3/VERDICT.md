verdict: changes_requested
reviewed_sha: b1bfb48d23b6ccd0533dfa7b2eedb13d970424e5
spec_sha256: a28b7cc6fb10f29c3c4d38ba9e94234ca574e8da9f15a210ca8305b74424a208
reviewer: openai_codex / gpt
execution_surface: Codex API, shell Linux trong sandbox
transport: tệp cục bộ
base_sha: a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43
sample_sha: acdd729891525e59f730ce571664fb091bc9596e
sample_tree: 8cee2d63e7a8ec688574408c53bffeaf757849a2
spec_tree: f633c1cc9e0de298568ee88ec85e49ddb0686673

# wp1996 r3 · review đặc tả lượt 3

HEAD của cây đặc tả, SHA-256 tệp trên đĩa và SHA-256 blob tại HEAD đều khớp. A1 tự chạy mã 0, in `A1 DAT 8cee2d63e7a8ec688574408c53bffeaf757849a2`. A2 tự chạy 15/15 ca mã 0. Phép đo kiểu mượn có 12 BAT, một đối chứng SOT và 13 lần trả tên khớp trạng thái ban đầu.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID và lớp | Nhãn | Bằng chứng tự đo và đối chiếu |
|---|---|---|
| F01 · `kho-muon-doi-tuong-khong-duoc-giu` | VÁ HỜ | `r1996a/b/c` đạt. Script kiểu mượn có 12 BAT và một đối chứng SOT. R3 thu hẹp hợp đồng, nhưng một giới hạn vẫn suy sai trạng thái của kho đang đọc được từ tên chờ. Hai biến thể trong chính `r1996b` bác suy luận ấy. Xem F01. |
| F02 · `pham-vi-chot-giu-thu-muc` | VÁ HỜ | `r1996e` và `m12d` đạt. Trong `dung_chung --ap-dung`, B đổi tên a rồi giữ m bằng `D8.neo`, T giữ a rồi đổi tên m. R3 đã mô tả việc mở lại đường xoá. Đối chiếu các chốt cho thấy đường ấy có thể làm mất dữ liệu riêng của clone mượn ở pha đủ hạn. Xem F02 và bố trí cần đo. |
| F05 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | ĐÃ VÁ THẬT | `r1996f` đạt với mã nghiệp vụ 4 và biên nhận ghi tên còn lại trước lỗi dài. `m18c` và `r1997a` đạt. R3 đã phân biệt mã Git, lỗi Python, việc trả tên trong `finally`, lỗi trả tên thắng lỗi trước, và điều kiện biên nhận của B. Đo `head_hong --ap-dung` trên cả B lẫn T cho mã 3 với biên nhận sau rename. |

## FINDING

### F01 · P2 · `kho-muon-doi-tuong-khong-duoc-giu` · Mô tả phép hỏi và trạng thái kho mượn sau phép thử

- Dòng 116 nói giữ nguồn dưới tên chờ thì “kho mượn vẫn hỏng tới khi có người trả tên”. T:755–766 trả về đúng tên đang có, T:986–990 giữ nếu hai quan sát khác nhau theo **một trong hai chiều**. Chính `r1996b` tại T:1722–1739 của tệp ca đo ba biến thể. Kho cần tên gốc đã hỏng trước bước thử và vẫn hỏng khi nguồn trở lại tên chờ. Hai bố trí kho dùng tên chờ, với tên gốc trống hoặc bị chiếm, đọc được trước phép thử và nguồn vẫn ở tên ấy khi kết thúc. Diễn giải hiện tại có thể khiến người dọn trả tên gốc cho một nguồn đang được dùng qua tên chờ và làm kho mượn mất đường đọc. Câu đúng là “T giữ tên chờ đang có. Kho cần tên gốc vẫn không lấy lại đường đọc. Kho đang đọc qua tên chờ lấy lại đường dẫn đó sau khi phép thử hoàn tên.”
- Dòng 92 nói lấy từng khoá rồi hỏi đúng remote tương ứng. T:749–751 giải mã thay byte lỗi, dùng `splitlines()` rồi cắt ở dấu cách ASCII và cắt tiền/hậu tố theo độ dài. Ví dụ remote mang U+2028 hợp lệ trong tên ref tracking (đã kiểm `git check-ref-format` mã 0). Khoá chứa ký tự ấy bị cắt giữa tên, và cả hai mảnh được đưa qua phép cắt như hai dòng riêng. Tên bắt đầu bằng dấu gạch cũng cần ranh giới đối số để Git nhận là tên, vì lệnh hiện tại không truyền `--`. Giá trị cấu hình có xuống dòng là một biến thể cùng lớp, do dạng đầu ra này không tách record một cách an toàn. Partial clone có tên remote hợp lệ nhưng bị tách có thể cho cùng hai câu trả lời lỗi khi nguồn có mặt và khi nguồn vắng. Phản chứng đầy đủ đang chờ đo. Dòng 43 cũng gọi bảng đếm là danh sách “mọi kho đối tượng git đã đi tới” và gán thay đổi thành phụ thuộc thật. T:744–752 lấy bảng thống kê và các dòng alternate mà Git in, rồi lấy mã và stdout của một dãy lời gọi. Dãy không lưu tên remote làm khoá. Chính dòng 94 và 111 cho thấy thay đổi chỉ là tín hiệu, có thể giữ oan.
- Câu đúng cho cách hiện tại là “T so mã thoát và stdout của count-objects và của dãy ls-remote được tạo bằng cách tách đầu ra văn bản cấu hình. Đường cắt có thể bỏ hoặc hỏi sai tên remote. Chênh lệch chỉ làm T giữ bảo thủ.” Nếu giữ lời khai hỏi đúng từng remote, dùng định dạng Git có ranh giới record NUL, tách tên khỏi giá trị theo định dạng đó, giữ tên với từng quan sát, và chốt hết tuỳ chọn trước đối số tên. Quét lớp gồm alternates trực tiếp/bắc cầu, gitfile, bare, symlink, partial trực tiếp/gián tiếp, khoá cũ, giá trị false, kho hỏng như nhau và cả hai tên tại G2.
- Điều kiện (3). Việc bỏ sót thêm của phép dò, nếu chỉ khiến T xoá nguồn trong bố trí mà B cũng xoá, ghi tại NGOÀI RANH GIỚI.

### F02 · P2 · `pham-vi-chot-giu-thu-muc` · Giữ nguồn làm một mục khác đủ điều kiện xoá mất dữ liệu riêng

- Ở phép đo `dung_chung --ap-dung`, B đổi tên a và ghi `giu/D8.neo` cho m. T giữ a bằng `D8.nguon_chung` rồi đổi tên m. Phép đo này kiểm tên cũ của m, nơi `rev-parse HEAD` là 128 trên T vì m đã được đổi tên. Đây là số đo cho pha đổi tên.
- Bố trí đủ hạn của cùng đường mã đang **CHỜ ĐIỀU PHỐI ĐO**. Dùng a là clone thường đã quá tuổi giữ và m là clone `--shared` của a đang mang tên chờ hợp lệ quá 15 ngày. Cả hai ở gốc clone. Trong m, tạo một commit ở HEAD rời rồi quay về nhánh đã có trên máy chủ. Chọn commit riêng còn trong reflog của m, chưa hết hạn reflog và có đối tượng nằm trong chính m. Giữ cây m sạch, mọi ref đang tồn tại đều neo được. B đổi tên a rồi thiếu đối tượng của HEAD công khai khi kiểm m, dẫn đến `D8.neo` (B:585–605, 914–916). T thấy m khi thử a và giữ a (T:744–751, 986–990). Sau đó m qua kiểm ref/HEAD (T:585–605, 917–927, 958–970). Không có nguồn nào m đang cho mượn, G2 không thấy chênh lệch. Status sạch nên T:976,991–993 không sao lưu trước khi xoá m. Lịch sử riêng và object của commit đó biến mất cùng m. A2 b chứng minh nhánh xoá clone chờ sạch, A2 d có đối chứng xoá khi có sao lưu. Cả hai ca đều chưa dựng reflog riêng ở clone đang mượn.
- Hai đường cùng lớp cần đo. Thứ nhất, nếu m có gitfile với gitdir đặt trong a (Git hỗ trợ `--separate-git-dir`), B đổi tên a rồi lỗi đọc m và giữ mục z đủ hạn nằm sau m. T giữ a, đọc được m và có thể xoá z, kể cả một clone sạch có commit còn riêng trong reflog, hoặc thư mục thường có dấu mà B sẽ giữ vì `hong`. Sao lưu thư mục thường duyệt cả tệp trong Git dir lồng sâu. Bộ duyệt chỉ loại `.git` ở cấp đầu (T:561–566,694–706), nên không suy mất kho con từ riêng việc z thuộc nhánh thư mục thường. Thứ hai, sau G6, một worktree sạch ngoài gốc clone, tên U+2028, đã chuyển sang tên chờ bằng Git và còn reflog HEAD rời, được T nhận và có thể remove ở hạn 15 ngày. B cắt tên, nên dùng một đường dẫn khác (L5). Cần kiểm riêng dữ liệu reflog, index, nhánh và điều kiện prune khi có thêm worktree mất đường dẫn. T:787–792, 949–959 và 1047–1072 dùng danh mục ấy ở ba quyết định khác nhau. Bố trí tổ hợp chưa chạy.
- Dòng 123 đã liệt kê ba nguyên nhân dẫn đến khác biệt. Câu “Từng mục vẫn phải qua đủ các chốt của B và của T” chỉ đúng nếu giới hạn chốt vào loại mục và trạng thái T vừa tính. Chẳng hạn T:952–959 không dùng chốt đếm worktree dành cho clone và chuyển sang xét HEAD/nhánh worktree ở T:588–591 khi danh mục NUL đổi phân loại. Câu đúng là “T áp các chốt tương ứng với loại ứng viên và trạng thái lượt do T xác định. Việc giữ nguồn hoặc đọc đúng danh mục worktree có thể mở đường xoá mà B không thực hiện.”
- Vá theo lớp bằng kiểm dữ liệu có thể mất ở **mọi** đường xoá thật được mở lại, kể cả khi status sạch. Giữ hoặc sao lưu kiểm chứng được đối tượng/ref chỉ còn trong reflog, metadata riêng của worktree và Git dir lồng trong thư mục thường. Có thể giữ bảo thủ các mục đạt điều kiện xoá nhờ một nguồn vừa được bảo vệ cho đến khi kiểm được các dữ liệu ấy. Cần kiểm riêng tác động ở mục sau, ref và prune với cùng trạng thái. Điều kiện (1) theo yêu cầu kiểm tổn thất dữ liệu trong bố trí Git bình thường, và (3) đối với câu ở dòng 123.

### F03 · P3 · `ban-sao-luu-khong-phuc-hoi-du` · Giới hạn G4 nói quá rộng về xuống dòng

- Dòng 127 ghi “Không thấy: đổi kiểu xuống dòng”. T:626–639 dùng phép so của Git, không lọc kiểu xuống dòng riêng. Khi cấu hình/attribute giữ nguyên byte (ví dụ đánh dấu `-text`), HEAD chứa LF, tệp theo dõi trên đĩa đổi sang CRLF, và chỉ mục thật che thay đổi bằng `assume-unchanged`, status của chỉ mục mới có thể báo sửa và T giữ `D8.sua_ngam`. Khi Git chuẩn hoá cả hai về cùng nội dung mới có đường bỏ sót đã khai. Câu đúng là “G4 không thấy đổi xuống dòng nếu Git chuẩn hoá hai nội dung về cùng giá trị.” Sai lệch làm người đọc dự đoán sai lý do giữ. A2 d tự đo sửa ẩn, quyền chạy, mục untracked đồng thời và tệp vắng. Biến thể LF/CRLF đang chờ đo. Điều kiện (3) áp cho câu mô tả này. Ca phục hồi của lượt 1 đã đóng ở lượt 2.

## BẢNG LỚP

| class_slug | Trạng thái | Số lần trước → sau | Phạm vi quét |
|---|---|---:|---|
| `kho-muon-doi-tuong-khong-duoc-giu` | Mở · F01 P2 | 4 → 5 | Dò nguồn trực tiếp, bắc cầu, alias, bare, gitfile, worktree, promisor, và cả hai tên ở G2. |
| `pham-vi-chot-giu-thu-muc` | Mở · F02 P2 | 4 → 5 | Trình tự ứng viên và `hong`, HEAD/ref đang được neo, reflog, bản sao lưu, ba bộ đọc worktree, nhánh và prune. |
| `ban-sao-luu-khong-phuc-hoi-du` | Tái mở phần mô tả · F03 P3 | 3 → 4 | Chỉ mục mới/thật, status theo đường dẫn, mode, staged, tệp vắng, text/EOL, clean filter, kho con và bản sao lưu. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Đóng · F05 lượt 2 | 4 → 4 | Git rc/stdout, ngoại lệ chạy lệnh, hai lần đổi tên, lỗi chồng, ngắt và biên nhận. |
| `doi-ten-thu-co-the-ghi-de` | Đóng theo ranh giới | 1 → 1 | Đích G1, đích G2 gốc hoặc dự phòng, đích G3, chiều trả và thời điểm cạnh tranh. |
| `don-ban-sao-luu-do-khong-an-toan` | Đóng theo ranh giới | 1 → 1 | Gốc bản sao, manifest, verify, bản dở, dọn hết hạn. |
| `xoa-tac-dong-dich-lien-ket` | Không tái xuất | 2 → 2 | Symlink trực tiếp trong gốc, alias trong dò và đường xoá. |
| `nghiem-thu-khong-phu-tung-chot` | Không tái xuất | 2 → 2 | Blob/trees, đăng ký ca, đột biến mới và bằng chứng giao. |
| `chay-kho-khong-co-bien-ghi-ro` | Không tái xuất | 2 → 2 | Chạy khô, `se_lam`, G4/G5 và biên nhận. |
| `neo-commit-bi-xoa-cung-clone` | Không tái xuất độc lập | 2 → 2 | Các ref và HEAD phải neo như ở B. Dữ liệu riêng ngoài ref ở mục dọn thêm được tính trong F02. |

0 P0, 0 P1, 2 P2, 1 P3. Đóng 1/3 lớp đang mở từ lượt 2, tái mở 1 lớp và không có lớp mới. Lượt 1 → 2 đóng 3/6, nên chưa có hai chuyển tiếp liền nhau dưới 1/2. Hai lớp lên lần thứ 5 làm dừng cứng và tách theo ADR-0069 Q3/Q4, độc lập với tỷ lệ hội tụ và trần 3 revision đã review. Bảy mục sổ có mặt, 1–4 neo lượt 1 và 5–7 neo lượt 2. F03 là lần thứ 4 của lớp, cần bảo toàn số đếm và neo lượt này khi xử lý ở bước kế nhiệm. Hai lớp lên lần thứ 5 dùng đường tách của Q4 mục 3.

## BẢNG SĂN

| Hướng | Chứng cứ và bố trí cần đo |
|---|---|
| 1. Mượn trực tiếp, bắc cầu, alias | `do-kieu-muon.sh` bắt 12 kiểu và quay lại câu trả lời cũ 13/13. A2 a/c là đo tích hợp cho clone và thư mục thường có nguồn bare. **CHỜ ĐIỀU PHỐI ĐO** Git dir đặt trong ứng viên nguồn qua gitfile với phụ thuộc cả lượt. |
| 2. Hai tên khi xoá | A2 b qua ba biến thể. **CHỜ ĐIỀU PHỐI ĐO** kho cần tên chờ đọc trước và sau khi giữ, kho chỉ cần tên gốc bị chiếm, cùng đối chứng không phụ thuộc. Ghi mã đọc object thay vì chỉ đếm thư mục còn lại. |
| 3. Partial và phân tích config | A2 a có partial bare file:// với blob thiếu và đối chứng clone độc lập. `git check-ref-format` cho tên tracking chứa U+2028 trả 0. **CHỜ ĐIỀU PHỐI ĐO** remote có U+2028, tên bắt đầu bằng dấu gạch, giá trị nhiều dòng, false, khoá cũ và remote trung gian có thể quảng bá ref khi nguồn của blob vắng. Ghi tên từng lệnh, mã và stdout. |
| 4. Xoá mục đang mượn và lan qua vòng | Tự chạy wp1997 trên B/T, `dung_chung --ap-dung` xác nhận đổi tên ở T, `head_hong --ap-dung` xác nhận chốt dừng có biên nhận. **CHỜ ĐIỀU PHỐI ĐO** F02 với m đã đủ hạn và một commit HEAD rời còn riêng trong reflog, cùng nhánh gitfile của m làm z đủ hạn được xét. Lưu khả năng đọc object riêng, biên nhận và bản sao lưu. |
| 5. Chỉ mục và byte tệp | A2 d và m14c đạt. **CHỜ ĐIỀU PHỐI ĐO** CRLF dưới `-text` so với `text` có chuẩn hoá, clean filter, sparse checkout, một đường dẫn có thay đổi staged đồng thời với thay đổi bị che, và thư mục thay cho tệp theo dõi. Ghi status của hai chỉ mục G4 và status quyết định sao lưu. |
| 6. Kho con, Git dir và sao lưu | A2 d và m18b giữ kho con chuẩn, kể cả deinit. m14, m14c và m16 qua. **CHỜ ĐIỀU PHỐI ĐO** kho con kiểu cũ, kho lồng không phải submodule và metadata dưới Git dir chung của worktree. So khôi phục nội dung tệp với khả năng mở lại repo. |
| 7. Worktree, ref và prune | A2 e và m12d đạt, G6 chuyển đủ ba chỗ. **CHỜ ĐIỀU PHỐI ĐO** worktree đủ hạn có U+2028 và reflog HEAD rời, tên được Git quote trong porcelain cũ, đường dẫn byte ngoài UTF-8 cạnh U+FFFD thật, nhánh tên U+2028 và nhánh tiền tố, prune với worktree mất đường dẫn có reflog riêng. Đo tên trước/sau parse và nội dung metadata. |
| 8. Biên nhận và hoàn tên | A2 f, m18c, r1997a và `head_hong --ap-dung` cho kết quả như đặc tả. **CHỜ ĐIỀU PHỐI ĐO** một lần hỏi lỗi thực thi trước/sau rename, hai lỗi chồng nhau, cấp tên thử va chạm đích, gián đoạn lúc hoàn tên và lỗi ghi biên nhận. Kiểm ở mục đầu và sau mục đã đổi tên. |
| 9. Môi trường và thời gian vắng | Git 2.43.0 Linux. A2 m18a xác nhận chạy khô không làm bước đổi tên thử. So mã thấy không có timeout cho lệnh hỏi. **CHỜ ĐIỀU PHỐI ĐO** tiến trình chỉ đọc trong cửa sổ G2/G3, kể cả lượt sau đó giữ hoặc không sao lưu được. |

## BẢNG ĐO

| Phép đo | Kết quả và nguồn |
|---|---|
| Danh tính | HEAD đặc tả và SHA-256 trên đĩa lẫn blob khớp. B và T đúng commit giao. File vá SHA-256 `c77472d5bcde54d0e5b8386878b160666ada289ec08469dce0bddaccf5101f9c`, không đổi từ commit r2. A1 tự chạy với bốn đường/ID được chỉ định, mã 0 và `A1 DAT 8cee2d63e7a8ec688574408c53bffeaf757849a2`. |
| Linux tại T | Linux x86_64, Git 2.43.0, Python 3.13.18. `python3 -B ops/don_rac_test.py --mot-ca <ca>` chạy song song đủ sáu ca r1996 và chín ca cũ của A2. Cả 15 ca mã 0. `python3 -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` và `git diff --check B T` mã 0. |
| Đột biến A2 | Tự chạy script giao `python3 -B <do-san/db96.py> '^r1996_' '^$a' 2 <0 hoặc 1>` từ T. Hai mảnh `9 / 9` và `8 / 8`, mỗi lệnh mã 0, không dòng XAU. Giới hạn đúng 17 đột biến A2. |
| Đo kiểu mượn | `bash cay-kho/ops/specs/wp1996/do-kieu-muon.sh` mã 0. 12 BAT, đối chứng SOT, hoàn tên như cũ 13/13. `chi-lich-su-cu-la-muon` và `reference` vẫn đọc log lúc vắng nguồn, mã 0. |
| Đo wp1997 | `python3 -B cay-kho/ops/specs/wp1997/do-goc-va-boc.py <ops/don_rac.py B hoặc T>` mã script 0 trên hai cây, 12 bố trí/cây. `dung_chung --ap-dung` ở B giữ m tại tên cũ và probe HEAD mã 0. T đổi tên m và probe tại tên cũ mã 128. `head_hong --ap-dung` ở cả hai cho mã nghiệp vụ 3 và biên nhận chứa hai lần đổi tên. |
| CA / DOT_BIEN / TU_KIEM | Đọc bảng đăng ký B/T bằng Python, không mục mất hoặc trùng. CA 120 → 126, thêm sáu ca r1996. DOT_BIEN 342 → 359, thêm 17 mục r1996. Ba đột biến cũ cập nhật chuỗi và giữ ca đích là `may_bo_chot_worktree`, `may_dem_theo_chuoi_con`, `cho_xoa_ngay_khong_doi_ten`. TU_KIEM 15 → 15, tuple bằng nhau. Hai thay đổi kỳ vọng trong ca cũ là m18b giữ worktree có modules và m18c cho phép lệnh hỏi ở ca kiểm pha chờ. |
| Log giao | `ca.log` đủ 126 tên khớp T và toàn bộ mã 0. `ca-moi-tren-B.log` ghi sáu ca mới đều đỏ trên B. `dot-bien.log` ghi 5×60 + 59 = 359/359 theo sáu tổng mảnh. Số 15/15 tự kiểm, thời gian 1,6 giây với 60 kho và 3,4 giây cho G4 là số khai của đặc tả, chưa tự đo. `do-B.log`, `do-T.log` có bản tự chạy nói trên để đối chiếu. |
| Kích thước | `git diff --numstat B T` cho `ops/don_rac.py +66/−8`, `ops/don_rac_test.py +178/−5`, đúng hai tệp write set, tổng +244/−13. `lease_publish.py` phân loại `sensitive`. Bản ADR-0053 có ở OID khai, cha thứ nhất chưa có, OID có trên first-parent của `origin/master` cục bộ trong clone không shallow. Chưa làm mới ref vì offline. Hai tệp và +244 dưới cả trần 6/+450 lẫn trần dự phòng 3/+300. |
| Cổng sau review | A3 trên T, selftest của tl.py, CI Linux của PR và các số đo trên ứng viên thực có lease là `not_run` theo ADR-0072 và chỉ thị giao. Hai bản log toàn bộ giao sẵn chỉ là bằng chứng có trước. |

Scratch khoảng 32 MiB sau đo. Shell export `TMPDIR="$PWD/tmp"`. A1 dùng `env -i` theo nguyên bản nên `mktemp` của A1 dùng tạm hệ thống. `git --no-optional-locks status --porcelain` ở cả cây đặc tả, B và T rỗng.

## CHỐT WINDOWS

1. M3 bước 1 không khớp. Lane được xét là bản vá Python có hiệu lực dọn xoá.
2. M3 bước 2 khớp cả khai `windows: required` và dòng test mới có `os.name`. Dừng phân loại tại bước 2 với **required**. ADR-0062 N1 áp mặc định ADR-0060 trong trường hợp thiếu dòng khai neo.
3. M3(a) là `not_run` theo miễn cấp kế hoạch. Không có hai lượt cùng máy và tập ID Windows. Do đó (b) tập ID đỏ T so với B và (c) quyết ca đỏ trong write set đều không đánh giá được. Trạng thái Windows chưa xanh.
4. CI Windows, full mutant audit (M9 với Python trong `ops/`) và CI hậu merge là `not_run` theo miễn của chủ kho được hồ sơ trỏ tới. Việc neo miễn đúng SHA cho ứng viên thực thuộc cổng sau. A3 Linux giữ mốc riêng.

## NGOÀI RANH GIỚI

- G1/G2/G3 có thể bỏ sót kho lồng sâu ngoài tầm hỏi, nguồn qua worktree, kho đã hỏng như nhau ở cả hai lần, cấu hình partial kiểu cũ, promisor trung gian còn quảng bá ref, nguồn chỉ còn được gọi qua tên gốc đã bị chiếm, hoặc bảng quan sát không đổi vì tên remote bị tách như F01. Trước khi được packet bảo vệ những bố trí này có thể mất nguồn như ở B. Chỗ mô tả sai cách hỏi được xử lý riêng trong F01.
- Va chạm với thư mục rỗng có sẵn dưới tên thử dự phòng ở G2 hoặc G3, và cạnh tranh ở hai chiều thử hay đích thật. G1 kiểm `lexists` trước đổi tên, G2 kiểm tên gốc, hai nhánh tạo tên dự phòng ở G2/G3 không kiểm đích tạm trước thử. Trên Linux, rename có thể thay thế một thư mục đích rỗng. Giữ nợ #2133 trong các bố trí hiếm đã khoanh.
- Thư mục tên ngoài UTF-8, dữ liệu bị Git chuẩn hoá bằng clean filter, fileMode tắt, dữ liệu index khi một đường dẫn đã được status thật nêu và kho con kiểu cũ ngoài modules. G6 vẫn giải mã với thay byte. Tên hợp lệ U+2028 ở F02 là tình huống khác. Mất dữ liệu vì các đường chung ở cả B/T được ghi làm nợ.
- Ngắt tiến trình đúng cửa sổ thử có thể để tên thử còn lại và không có biên nhận. Đích biên nhận không ghi được và bản sao lưu dở là đường đã có ở B. G3 bị ngắt có thể để thư mục ở tên chờ mà lượt sau xét như tên chờ, kể cả chưa thấy marker Git khi đủ hạn. Lỗi gương, GitHub, đường dẫn dài, bộ bọc, đo theo lô, stdout và tự trả tên cũ đã được phân công ngoài packet.

## GHI NHẬN

| Câu/mục | Đối chiếu từng bước |
|---|---|
| Hợp đồng, dòng 88 | Phạm vi kết quả giới hạn ở bố trí A2 và các ca đã xác nhận. Chênh lệch kết quả theo mục được khai. Các câu mô tả thuật toán và khác biệt gây mất dữ liệu vẫn phải qua điều kiện nghiệm thu, xem F01–F03. |
| Kho được hỏi, dòng 90 | T:784–793 giữ tập worktree đọc khi vào lượt. T:741–752 lấy `--kho`, các khoá của tập đó, và con trực tiếp của từng gốc hiện là thư mục, rồi trừ đúng hai giá trị Path. `lexists(.git)` được ưu tiên (kể cả symlink gãy), nếu không thì thử `HEAD.is_file()` với gitdir `.`. Symlink ở danh sách hỏi có thể được theo, dù vòng dọn giữ symlink. Marker là điều kiện hỏi, kho vẫn có thể trả lỗi. |
| Câu hỏi, dòng 92 | T:747–751 so tuple mã/byte stdout của count-objects và dãy ls-remote, bỏ stderr. Config dùng stdout ngay cả khi mã khác 0 và không đưa trực tiếp mã vào tuple. `GIT_ALLOW_PROTOCOL=file` chỉ đặt ở lượt ls-remote. Đường file trên ổ mạng và tiến trình file transport có thể phải chờ do T:64–67 không timeout. Giới hạn cách lấy key và so dãy xem F01. |
| Phép thử, dòng 94 | T:755–766 hỏi trước rename, hỏi lần hai trong try, hoàn tên trong finally, so hợp hai tập đường dẫn sau khi hoàn tên. Quan sát xuất hiện ở một vế và khác mã hoặc stdout đều gây giữ. Một tên chỉ được giữ vì tín hiệu ấy chưa chứng minh phụ thuộc vật lý. |
| G1, dòng 96 | T:944–995 giữ trình tự chốt cũ trong nhánh clone, kiểm `lexists` tên chờ, rồi thử đúng đích sắp dùng. Tối đa năm đường dẫn trong `ghi_chu`. Nếu không phát hiện chênh lệch, làm lần đổi tên thật bằng tuyến B. Cùng chốt có thể nhận đầu vào phân loại khác do G6. |
| G2 và G3, dòng 97–98 | T:968–995 chạy G4/G5 trước G2, lấy tên gốc nếu chưa có mục nào ở đó, kể cả symlink. Nếu tên gốc đã có thì sinh tên chờ khác. T:1000–1044 chạy G3 sau chốt dấu, Issue đóng, tuổi, danh sách giữ, kích thước. Cả hai nhánh ghi `giu/D8.nguon_chung` và chưa tạo sao lưu khi có chênh lệch. Khả năng đọc ở tên đang chờ xem F01. |
| G4, dòng 99 | T:626–639,968–975 dựng index từ HEAD trong thư mục tạm, so hai status NUL, tắt rename, bỏ untracked, ép `--ignore-submodules=none` và loại mã ` D` ở index mới. So theo tập đường dẫn. Khi đường dẫn có trong status thật của G4, bước G4 không giữ dựa vào đường dẫn đó. Quyết định sao lưu vẫn theo status cũ của B, nên có thể không có bản sao khi cấu hình bỏ qua gitlink. Bộ lọc, mode và eol phụ thuộc quy tắc Git, xem F03. |
| G5, dòng 100 | T:88–92,968–975 kiểm `modules.exists()` ở Git dir Git phân giải, hoặc dưới `.git` nếu không phân giải được. G5 chạy trước G4. Metadata còn sau deinit nên có thể giữ đúng kho con, cả khi worktree con không còn trong cây. Git dir kiểu cũ trong cây không được chốt này tìm. |
| G6, dòng 101 và 129 | T:787,952,1070 dùng `--porcelain -z` và tách NUL. Hai nơi ở B dùng `splitlines()`, nơi đếm dùng `split("\n")`. Chuỗi byte ngoài UTF-8 vẫn qua decode thay thế ở T:74–78. Mốc 2.36 là mốc tài liệu khai. Lượt này có Git 2.43.0 và chưa có binary cũ để đối chứng mốc tối thiểu. Git không nhận `-z` sẽ dừng ở lần đọc đầu bằng `git_ra` trước khi dọn ứng viên. |
| Lỗi trong phép thử, dòng 103 | T:747–751 chứa mã Git trong kết quả hoặc bỏ mã config. Hai chiều rename và `finally` ở T:755–765. `OSError` trong phép thử được ghi theo từng mục ở T:994–995 hoặc 1041–1042. Lỗi hoàn tên che lỗi trước nếu có. Câu ghi nêu tên trước lỗi OS rồi giới hạn 300 ký tự. Main T:1164–1186 giữ quy tắc B khi dừng vì exception bắt được và ghi khi danh sách `muc` đã có mục, gồm cả mục giữ, và còn phụ thuộc đầu ra ghi được. KeyboardInterrupt/kill có đường không qua nhánh exception này. |
| Giới hạn phép thử, dòng 109–119 | Kho ngoài tập, câu trả lời đứng yên, remote còn ref, config false, ghi cùng lúc và alias được hỏi khớp đường dữ liệu. Mục có thể xét lại khi lượt sau còn đủ điều kiện. Tên gốc chiếm và nguồn đi theo worktree giữ giới hạn B. Chạy khô trả trước thử, G4/G5 vẫn có thể giữ hoặc dừng. G2/G3 thêm cửa sổ nguồn vắng trước xoá kể cả kết quả là giữ. Rename Linux và ngắt ở đúng cửa sổ có hệ quả như đã khai. Có thể để đường dẫn tên thử cho lượt sau phân loại. Dòng 116 sai ở nhánh kho đọc được từ tên chờ, xem F01. |
| Giới hạn cả lượt và ranh giới | Mã xác nhận ba đường đổi quyết định ở dòng 123 gồm kho mượn vẫn đọc được, `hong` không bật, và danh mục worktree đổi. Ranh giới nhắc đến các đường đã biết nhưng có thể che hậu quả nặng của bố trí Git bình thường. Một clone sạch đang chờ vẫn có thể chứa commit riêng trong reflog dù các ref đều neo. Nếu T mở lại quyền xoá clone ấy thì mất cả bản object riêng và reflog, xem F02. Cửa sổ đọc lỗi tạm thời ở G2/G3 cũng có thể xuất hiện trong một lượt cuối cùng giữ nguồn. |
| L1, L2 ở B | B đổi tên hoặc gọi go_clone và xoá thư mục có dấu mà không hỏi kho khác. L2 phụ thuộc dấu hợp lệ, trạng thái Issue, tuổi, kích thước, giữ và trạng thái `hong`. Thư mục thường đủ điều kiện được sao lưu rồi xoá cùng lượt. Bản sao lưu giữ nội dung được bộ duyệt chọn. |
| L3, L4 ở B | Status thật là cửa vào sao lưu Git. B không dựng index riêng và không chốt `modules`. Dữ liệu bị cờ index che và commit còn riêng sau submodule deinit có thể mất khi ứng viên đủ hạn. Ca d giao đỏ trên B và đã tự chạy xanh trên T. |
| L5 ở B | Bộ đọc đầu lượt và prune dùng `splitlines()`. Khi cắt tên U+2028, worktree thực nằm trực tiếp trong gốc clone có thể được xếp như clone nếu có `.git`. Log ca e giao cho thấy B đọc đường dẫn bị cắt. T nhận đúng worktree và Git từ chối đổi tên worktree đã khóa. |
| Thẩm quyền và thời điểm | E4 đúng vì sửa đường quyết định dọn xoá của D8, E5 không phát sinh. D9 dành cho ref theo quy tắc riêng. Chỉ thị phân công độc lập và hồ sơ miễn cấp kế hoạch đủ để review offline. Theo ADR-0067, chủ kho duyệt băm đặc tả, cấp lease và duyệt merge neo SHA cho thay đổi E4. Lượt này không có xác nhận các neo ấy ở ứng viên thật. Kết luận áp cho đặc tả r3 và cây mẫu A1. |

Bản ghi `verdict_lop.v1` đã qua kiểm cặp lượt 3 → 2 và 2 → 1, mỗi lệnh mã 0. Lệnh gộp hai cờ `--truoc` được yêu cầu trả 12 vì bộ phân tích chỉ giữ giá trị cuối, tức lượt 1, và kiểm đây là tiền nhiệm của lượt 3. Hai bản JSON giống nhau từng byte.

KET_LUAN: changes_requested
