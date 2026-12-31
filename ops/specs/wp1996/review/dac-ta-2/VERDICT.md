verdict: changes_requested
reviewed_sha: 8443301505c283bf26ffd81795c6bdf7401837aa
spec_sha256: 1d10fc93fe0d21f69dc76ba9f4bb6d9014f7ff1a7a5df905e72992f8b6311f76
reviewer: openai_codex / gpt
execution_surface: Codex API, shell Linux trong sandbox
transport: tệp cục bộ
base_sha: a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43
sample_sha: acdd729891525e59f730ce571664fb091bc9596e
sample_tree: 8cee2d63e7a8ec688574408c53bffeaf757849a2

HEAD của đặc tả, SHA-256 tệp trên đĩa và SHA-256 blob tại commit đều khớp. A1 tự chạy trả 0 và in `A1 DAT 8cee2d63e7a8ec688574408c53bffeaf757849a2`. Phép đo kiểu mượn trả 0, có 12 BAT và một đối chứng SOT, cả 13 lần trả tên cho kết quả như cũ.

# wp1996 r2 · review đặc tả lượt 2

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID và lớp | Nhãn | Bằng chứng tự đo và kết luận về giới hạn |
|---|---|---|
| F01 · `kho-muon-doi-tuong-khong-duoc-giu` | VÁ HỜ | `r1996a/b/c` đạt, `do-kieu-muon.sh` phát hiện 12/12 và đối chứng không mượn giữ nguyên câu trả lời. Kiểu `mot_phan` của a là bare clone qua `file://`, còn thiếu blob. Khi tên gốc bị chiếm, b chỉ đo kho mượn **tên chờ** và T giữ được nó. Kho chỉ mượn tên gốc bị chiếm và nguồn nằm trong worktree đúng là bị bỏ qua như ở B ở cùng bố trí. Lời hứa bao quát về promisor/khả năng đọc trong tầm nhìn vẫn rộng hơn phép đo thực tế. |
| F02 · `pham-vi-chot-giu-thu-muc` | VÁ HỜ | `r1996e` đạt, nhận đúng worktree khoá có U+2028, `m12d` cũng đạt. `do-goc-va-boc.py` tự đo lại đúng ngoại lệ kho mượn có thể được đổi tên trên T. r2 ghi thêm ngoại lệ worktree, nhưng vẫn đếm thiếu đường T mở lại việc xoá các mục sau và mô tả hẹp đường xử lý cả lượt của B. |
| F03 · `ban-sao-luu-khong-phuc-hoi-du` | ĐÃ VÁ THẬT | `r1996d` đạt với hai cờ, đổi executable bit, đồng thời có mục untracked khác, tệp vắng và đối chứng sửa thường vẫn sao lưu rồi xoá. G4 giữ thẳng trước khi sao lưu. Giới hạn so theo Git và nhánh sao lưu khi đường dẫn đã xuất hiện trong status khớp phép so mới. Đo `m14/m14c` đạt và phần xác minh bản sao lưu giống B. Các mode/byte bị Git quy về cùng giá trị và metadata kho con kiểu cũ vẫn có rủi ro như B. |
| F04 · `doi-ten-thu-co-the-ghi-de` | ĐÃ VÁ THẬT | Đóng trong ranh giới r2. `r1996b` đạt ở tên gốc bị thư mục rỗng chiếm sẵn và `r1996f` đạt với lỗi trả tên. Hai chiều thử vẫn dùng `os.rename`, nên giới hạn về ghi/tạo đồng thời là đúng. Tệ hơn B khi có cuộc đua ở tên gốc G2 hoặc chiều trả tên G1–G3 vì các bước ấy chỉ có ở T. Va chạm với tên chờ đã tồn tại ở G2 nhánh dự phòng và G3 vẫn còn, xem NGOÀI RANH GIỚI. |
| F05 · `phan-loai-loi-va-trang-thai-tung-ung-vien` | VÁ HỜ | `r1996f` đạt, tên còn lại đứng trước lỗi dài, biên nhận có `loi/D8.doi_ten`, mã 4. `m18c` đạt cho pha tên chờ và `r1997a` đạt cho đường dừng có biên nhận sau thay đổi. Lời khai Ctrl+C và pha chờ của thư mục thường nay khớp. Lời khai về lỗi trả về từ Git vẫn sai và chưa phân biệt lỗi đọc chồng lỗi trả tên. |
| F06 · `don-ban-sao-luu-do-khong-an-toan` | ĐÃ VÁ THẬT | Đã bỏ L6/G6 cũ và ghi nợ #2133. Đối chiếu trực tiếp thân hàm B/T cho `thu_muc_sao_luu`, `sao_luu_git`, `sao_luu_thuong`, `so_cay` và dọn sao lưu cũ đều bằng nhau. `m14` và `m14c` đạt. Lỗi cấp thư mục, bản dở thiếu manifest và va chạm tên gốc vẫn mang hành vi B. Đường r1 có thể dọn cả gốc dùng chung sau lỗi đã bị bỏ. |

## FINDING

### F01 · P2 · `kho-muon-doi-tuong-khong-duoc-giu` · Phạm vi của lời hỏi Git

T:741–752 chỉ lấy mã thoát/stdout của `count-objects` và của `ls-remote` cho các dòng cấu hình khớp mẫu tên khoá. Không đọc kiểu boolean hay trạng thái cấu hình. Một remote có `remote.origin.promisor=false` vẫn được hỏi. Với clone đầy đủ trỏ origin vào một clone dọn được, việc origin tạm vắng đủ làm T ghi `D8.nguon_chung` dù clone đầy đủ đọc mọi object ở chính nó. Chiều ngược lại cần đo với cấu hình partial clone kiểu cũ mà Git còn hiểu qua `extensions.partialClone` khi thiếu khoá `remote.<tên>.promisor`. Git có thể đọc blob từ origin, còn T thiếu hẳn lượt hỏi. Ngay cả khi có hỏi, quảng bá ref thành công chỉ cho thấy upload-pack mở và có thể quảng bá ref. Ref vẫn có thể hiện trong cả hai lần trong khi kho để lấy blob phụ thuộc gián tiếp vào thư mục đang thử. Ví dụ kho remote bên ngoài gốc quét có ref riêng và một nguồn đối tượng cục bộ nằm trong ứng viên. Kho mượn đang chạy trong tầm nhìn có thể mất đường đọc blob chưa hydrate, kể cả khi không có thay đổi ở bảng đếm cục bộ của nó. Nếu bố trí ấy thuộc giới hạn nguồn trung gian ngoài tầm nhìn thì hậu quả mất nguồn cũng có ở B. Bằng chứng hiện có chỉ chứng minh thay đổi khả năng quảng bá ref của một remote cục bộ trực tiếp.

G1–G3 và dòng 104/108 phải ràng buộc lời giữ vào quan sát thật. Khi tên gốc bị chiếm, B/T cùng mù với kho chỉ dựa vào tên gốc. G1 đi qua phép thử chưa chứng minh mọi kho trong tầm nhìn đều độc lập, nên kết luận rằng chỉ còn nguồn do bản cũ đổi tên hoặc kho ngoài tầm nhìn là quá rộng. Dòng 106 cũng thiếu điều kiện có dấu hiệu Git trước hoặc sau phép thử. Symlink trực tiếp vào thư mục thường có dấu mà không có `.git` hay `HEAD` không thêm quan sát nào. Dòng 92 gán mọi chênh lệch thành phụ thuộc trong khi dòng 112 đã nêu một nguyên nhân giữ oan.

Vá theo lớp bằng hợp đồng quan sát có ba trạng thái: có chênh lệch, so được và không chênh lệch, không xác minh được. Nếu muốn bảo đảm phụ thuộc promisor, nhận diện remote đang hoạt động theo ngữ nghĩa cấu hình Git, xét nguồn trực tiếp và gián tiếp, và kiểm được khả năng đọc object thiếu mà không cho phép đi mạng hoặc hydrate kho thật. Nếu giữ cách hiện tại, khai rõ dữ liệu đo, trường hợp bỏ sót, giữ bảo thủ khi nguồn không xác minh được nếu cần bảo đảm giữ. Đo các biến thể chưa có ở BẢNG SĂN. Điều kiện (3). Giảm P1 xuống P2 vì ca nguồn trực tiếp đã đạt và các bố trí hụt đang nêu không có bằng chứng T xoá nguồn mà B giữ trong cùng trạng thái.

### F02 · P2 · `pham-vi-chot-giu-thu-muc` · Khác biệt cả lượt và ba bộ đọc worktree

Dòng 85–88 đếm hai chỗ và nói kho mượn ở B rơi vào `D8.neo`. Chạy lại `dung_chung --ap-dung` cho đúng nhánh ấy. Có nhánh khác từ cùng phép duyệt. Xếp clone `a` đủ điều kiện đổi tên, clone `m` có gitfile với gitdir cất trong `a` bằng `git clone --separate-git-dir`, rồi thư mục có dấu hợp lệ `z` hoặc clone sạch đủ hạn sau `m`. Để gốc clone ngoài kho chính. B đổi tên `a`, không đọc được Git của `m`, ghi `D8.doc_loi` và giữ `z` ở đường lịch. T thấy mã thoát hoặc stdout thay đổi khi thử `a`, trả tên, giữ `a`. T vẫn đọc được `m` và có thể sao lưu rồi xoá `z` trong cùng lượt. Mục được xoá thêm ở đây là `z`, riêng với thao tác đổi tên kho mượn ở ngoại lệ thứ nhất. `head_hong --ap-dung` đo nhánh chốt dừng khi có kho hỏng. Bố trí tổ hợp cần đo theo BẢNG SĂN.

G6 dùng NUL đúng cả ba nơi (T:784, 949, 1070). T:784 đổi dữ liệu đường dẫn lẫn trường nhánh gắn worktree. Chẳng hạn một worktree có nhánh chứa U+2028 có thể làm B điền tên nhánh bị cắt vào `gan`; T có thể xoá nhánh khác mang đúng tên rút ngắn nếu đã neo, trước khi bộ đọc ref dùng `splitlines()` ở T:1051 dừng ở tên nhánh đầy đủ. T:1070 còn đổi điều kiện cho phép chạy `prune` vì kiểm đường dẫn thô, trong khi B dùng đường dẫn có thể bị quote hoặc bị cắt; cần kiểm ảnh hưởng với những metadata thực sự được phép prune. Dòng 117 chỉ đúng ở tầng giải mã `git_ra`. B và T có thể đưa đường dẫn khác nhau vào `Path`, vì trước đây Git quote byte lạ và nay byte từ Git có thể thành U+FFFD. Điều này chưa chứng minh một đường xoá UTF-8 lỗi, nhưng câu về giải mã cần giới hạn cho đúng tầng.

Vá lời khai cho cả lượt, gồm việc mở lại xoá thư mục tới sau ứng viên lỗi và các chốt nhánh/prune chịu tác động từ danh sách worktree. Nêu đúng điều kiện của L5 và đối chiếu các nhánh giữ, gỡ, xoá ref và prune trên cùng bố trí. Khi cần hỗ trợ tên ngoài UTF-8, dùng biểu diễn giữ byte tên tệp xuyên cả ba phép đọc và phép so đường dẫn. Điều kiện (3).

### F05 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Phân biệt kết quả Git, lỗi chạy và lỗi hoàn tên

Dòng 92 và 110 hứa lỗi ở lần hỏi thứ hai được ném tiếp sau khi trả tên. T:747–751 không ném khi Git trả mã khác 0. `count-objects` và `ls-remote` đưa (mã, stdout) vào so sánh, bỏ stderr. `config --get-regexp` còn bỏ mã thoát, nên lỗi đọc cấu hình và không có khoá có thể cùng trông như danh sách rỗng. Việc repo/remote không đọc được vì tạm vắng là tín hiệu đúng trong ca `r1996a`, đồng thời bác nghĩa đọc rằng tất cả mã Git lỗi đều được ném. Nếu một lỗi đọc không liên quan đến việc vắng nguồn có cùng kết quả ở hai vế, phép thử có thể cho đổi tên hoặc xoá tiếp. Lời khai hiện tại khiến người đọc tưởng trường hợp đó sẽ dừng hoặc có dấu lỗi.

Lỗi Python ở lần đầu hoặc ở rename đầu xảy ra trước khi đã hoàn tất đổi tên thử. Sau khi vào `try`, lỗi Python lần hai chạy `finally`. Nếu trả tên thành công, `OSError` vào nhánh `loi` từng mục cho G1/G2/G3; lỗi khác đi ra vòng ngoài hoặc `main` tuỳ lớp lỗi và chế độ. Lỗi khi so/sắp thứ tự kết quả xảy ra sau khi trả tên. Nếu cả hai bước lỗi, lỗi trả tên `OSError` thắng ở tầng bắt lỗi thường, `ghi_chu` chỉ chứa một chuỗi tối đa 300 ký tự. `r1996f` chứng minh tên còn lại được ghi với `OSError` riêng lẻ, chưa ép cả hai lỗi. `KeyboardInterrupt` sau khi vào `try` thường vẫn chạy phần hoàn tên nhưng thoát khỏi `except Exception` của `main` nếu hoàn tên thành công. Nếu hoàn tên lại ném `OSError`, lỗi đó có thể biến lần ngắt thành mục `loi` và lượt có biên nhận. Giết tiến trình hoặc ngắt trong cửa hẹp trước `try` vẫn có thể để lại tên thử, thuộc giới hạn. Với lỗi bắt được, `main` chỉ xét danh sách mục, nên mục ứng viên đầu tiên vẫn có thể có biên nhận nếu khâu liệt kê đã ghi một mục symlink (`D8.symlink`). “Trên đĩa chưa có gì đổi” chỉ nên nói về tên của ứng viên đã hoàn tác. Gương có thể đã được cập nhật từ trước và các mục đã làm trong lượt vẫn còn hiệu lực.

Vá hợp đồng và chốt theo pha: phân loại mã Git quan sát được, cấu hình rỗng, lỗi chạy/đọc và lỗi trả tên. Khi không xác định được do lỗi thực thi, giữ hoặc dừng với bằng chứng chỉ đích danh ứng viên. Lưu tên cũ/tên đang mang và cả hai lỗi khi hoàn tên thất bại, rồi mô tả các trường hợp biên nhận theo pha và theo chế độ. Điều kiện (3). Chưa có số đo cho đường (2) ngoài các giới hạn khai, xem BẢNG SĂN.

## BẢNG LỚP

| class_slug | Trạng thái tại lượt 2 | Số lần trước → sau | Phạm vi đã quét |
|---|---|---:|---|
| `kho-muon-doi-tuong-khong-duoc-giu` | Mở · F01 P2 | 3 → 4 | Alternates, shared/reference, gitfile, commondir, bare, symlink, promisor, lỗi cấu hình và hai tên G2. |
| `pham-vi-chot-giu-thu-muc` | Mở · F02 P2 | 3 → 4 | Cả vòng ứng viên, chốt `hong`, danh mục worktree, đếm, nhánh cục bộ và prune. |
| `ban-sao-luu-khong-phuc-hoi-du` | Đóng | 3 → 3 | So status theo đường dẫn, staged và unstaged, mode, EOL/filter, tệp vắng và metadata kho con. |
| `doi-ten-thu-co-the-ghi-de` | Đóng theo ranh giới | 1 → 1 | Chọn hai tên, hai chiều thử, đích của lần làm thật, ghi đồng thời và va chạm hiếm. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Mở · F05 P2 | 3 → 4 | Mã Git, lỗi Python, lỗi hoàn tên, ngắt tiến trình, biên nhận đầu lượt và cuối lượt, nhận lại ở lượt sau. |
| `don-ban-sao-luu-do-khong-an-toan` | Đóng theo ranh giới | 1 → 1 | Cấp và sở hữu gốc, lỗi trước/sau manifest, đọc lại, dọn 90 ngày. |
| `xoa-tac-dong-dich-lien-ket` | Không tái xuất | 2 → 2 | Symlink trực tiếp giữ từ lúc liệt kê; đường xoá clone/thư mục thường của B giữ nguyên. |
| `nghiem-thu-khong-phu-tung-chot` | Không tái xuất | 2 → 2 | A1, A2, đăng ký ca và đột biến. Ca cần xác nhận thêm thuộc các lớp đang mở tương ứng. |
| `chay-kho-khong-co-bien-ghi-ro` | Không tái xuất | 2 → 2 | Không rename thử khi chạy khô; chốt G4/G5 cho mục đủ hạn vẫn chạy. |
| `neo-commit-bi-xoa-cung-clone` | Không tái xuất | 2 → 2 | Các chốt HEAD, ref, tuổi, app, danh sách giữ, kích thước và chốt thêm trước khi xoá vẫn đứng trước phép thử. |

0 P0, 0 P1, 3 P2, 0 P3. Đóng 3/6 lớp của lượt trước (=50%), không có lớp mới hay tái mở. Chuyển tiếp này không dưới ngưỡng hội tụ của ADR-0069. Ba lớp lên lần thứ tư: mỗi lớp cần mục sổ mới neo lượt 2 theo Q4/Q6 trước khi vá tiếp. Bốn tệp sổ r2 ghi quyết định sau lượt 1 và chỉ dùng cho lượt ấy. Lần xuất hiện thứ năm là dừng cứng và tách. Hồ sơ offline có hai revision đã review, mỗi revision một lượt đặc tả được ghi.

## BẢNG SĂN

| Hướng | Đã kiểm và bố trí còn thiếu |
|---|---|
| 1. Alternate, gitfile, symlink | Tự chạy `do-kieu-muon.sh` 12 dạng phát hiện, đối chứng SOT, hoàn tên cả 13. A2 a/c đạt ở clone và bare nằm trong thư mục thường có dấu. **CHỜ ĐIỀU PHỐI ĐO** symlink lồng trong thư mục có dấu, symlink trực tiếp tới thư mục thường không có marker Git. |
| 2. Ngữ nghĩa promisor và giới hạn transport | A2 a phát hiện trực tiếp clone bare partial qua file với blob thiếu. **CHỜ ĐIỀU PHỐI ĐO** cấu hình promisor=false, cấu hình extension cũ, file remote trung gian quảng bá ref khi nguồn blob vắng, ca đối chứng clone đầy đủ. Dùng người dùng giả lập và transport bị cấm để phân biệt mã thoát, stdout, stderr và phát hiện prompt mà không mở mạng. |
| 3. Hai tên ở G2, G3 | A2 b kiểm tên gốc trống, kho cần tên gốc hoặc tên chờ, và tên gốc bị chiếm với kho cần tên chờ. **CHỜ ĐIỀU PHỐI ĐO** tên gốc bị chiếm với kho chỉ cần tên gốc, kho nguồn lồng trong worktree, đích tạm rỗng đã tồn tại ở cả G2 dự phòng/G3 và cuộc đua hai chiều. Lưu inode, marker và trạng thái dữ liệu trước/sau. |
| 4. Tệp theo dõi | A2 d đạt hai cờ, quyền chạy, untracked khác, tệp vắng, sửa thường. **CHỜ ĐIỀU PHỐI ĐO** thay đổi staged và mode bị che trên cùng một đường dẫn, sparse checkout sạch, CRLF chuẩn, clean/smudge chuẩn và HEAD chứa byte lệch quy tắc hiện tại. Ghi ba status (thật của B, thật theo tùy chọn G4, index mới). |
| 5. Lỗi và dấu vết | A2 f tự đo lỗi trả tên `OSError` dài; `r1997a` và đo wp1997 kiểm dừng sau thay đổi có biên nhận. **CHỜ ĐIỀU PHỐI ĐO** lỗi quét lần đầu/lần hai, rc Git khác 0 với stderr đổi, hai lỗi chồng nhau, Ctrl+C trước/trong `finally`. Chạy tại ứng viên đầu với và không có mục symlink liệt kê sẵn, và sau một mục đã thực hiện. |
| 6. Worktree và ref | A2 e và m12d đạt. **CHỜ ĐIỀU PHỐI ĐO** worktree sạch mở khoá đủ hạn có U+2028, tên Git quote ở porcelain cũ, tên ngoài UTF-8 cạnh một thư mục có U+FFFD thật, nhánh có U+2028 cạnh nhánh mang tiền tố của nó, và chốt prune với dữ liệu worktree có thể thu hồi. |
| 7. Tác động lan qua trạng thái cả lượt | Tự chạy wp1997 trên B/T với 12 bố trí mỗi cây. `dung_chung --ap-dung` đo trường hợp đã được khai. `head_hong --ap-dung` giữ chốt dừng trên hai cây. **CHỜ ĐIỀU PHỐI ĐO** ghép nguồn a, gitfile của m trong a, z đủ điều kiện xoá và đối chứng z đứng trước m. Đo cả nhánh thường và clone đủ hạn, ref cục bộ và dọn sao lưu nếu lượt qua được vòng ứng viên. |
| 8. Sao lưu dở và kho con | A2 d giữ submodule deinit và m18b giữ worktree có `modules`; m14/m14c đạt verify. So thân hàm sao lưu giống B. **CHỜ ĐIỀU PHỐI ĐO** gitdir kiểu cũ, lỗi cấp thư mục con, manifest chưa ghi, và gốc sao lưu trùng tên. Đây là các nợ ngoài ranh giới đã nêu. |

## BẢNG ĐO

| Phép đo | Kết quả và nguồn |
|---|---|
| A1 | `bash a1.sh <cay-T tuyệt đối> a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43 acdd729891525e59f730ce571664fb091bc9596e <bản vá tuyệt đối>`. Mã 0, `A1 DAT 8cee2d63e7a8ec688574408c53bffeaf757849a2`. Đã xác nhận băm bản vá và các blob/mode đầu cuối bằng chính script A1. |
| A2 T | `python3 -B ops/don_rac_test.py --mot-ca <ca>` song song. `r1996a/b/c/d/e/f`, `m12d`, `m14`, `m14c`, `m16`, `m18a/b/c/e`, `r1997a`: từng ca mã 0, 15/15. Ruff `--no-cache --select F` trên hai tệp báo sạch. `git diff --check B T` mã 0. |
| A2 B | Dùng ca T với `DON_RAC_MA` trỏ tuyệt đối tới `cay-B/ops/don_rac.py`: sáu ca a–f từng ca mã 3, có `DO:<ca>`. Theo thứ tự: nguồn shared bị đổi tên, nguồn cũ bị xoá, thư mục thường bị xoá, mã trong fixture 4 thay cho 0, mã 3 thay cho 4 ở worktree khoá, mã 0 thay cho 4 ở lỗi hoàn tên. Khớp chữ ký nghiệp vụ của log giao. |
| A2 đột biến | `python3 -B ../do-san/db96.py '^r1996_' '^$a' 1 0` ở T, mã 0, 17/17 `GIET`. |
| Kiểu mượn | `bash ../cay-kho/ops/specs/wp1996/do-kieu-muon.sh` ở T, Git 2.43.0 Linux, mã 0, 12 BAT, 1 SOT. Tất cả 13 cho kết quả như cũ sau khi hoàn tên. Hai ca chỉ lịch sử cũ và reference còn đọc log mã 0 trong lúc nguồn vắng. |
| Đo wp1997 | `python3 -B cay-kho/ops/specs/wp1997/do-goc-va-boc.py <ops/don_rac.py B hoặc T>` với cấu hình Git người dùng cô lập. Mã 0 trên cả hai, 12 bố trí/cây. Ở `dung_chung --ap-dung`: B đổi a và giữ m bằng `D8.neo`; T giữ a bằng `D8.nguon_chung` rồi đổi m. Phép đọc m ở T mã 128 **tại tên cũ**. Ở `head_hong --ap-dung` cả hai nghiệp vụ mã 3 và giữ biên nhận. |
| Đăng ký B → T | `CA` 120 → 126, `DOT_BIEN` 342 → 359, `TU_KIEM` 15 → 15. Không mục mất hay trùng. 6 ca và 17 đột biến mới cùng nhóm r1996. Đúng ba đột biến cũ đổi chuỗi, giữ nguyên ca đích: `may_bo_chot_worktree`, `may_dem_theo_chuoi_con`, `cho_xoa_ngay_khong_doi_ten`. Toàn bộ 15 tuple `TU_KIEM` bằng nhau. Hai ca cũ đổi kỳ vọng đúng như khai là `m18b` và `m18c`. |
| Bằng chứng giao | `ca.log` đủ 126 tên trùng bản đăng ký T và đều mã 0. `dot-bien.log` có sáu tổng mảnh, 5×60 + 59 = 359/359; tệp giao chỉ có tổng theo mảnh. 15/15 tự kiểm phân hạng và thời gian 1,6 giây/60 kho, 3,4 giây G4 là số khai trong r2. |
| Kích thước / write set | `git diff --numstat B T`: `ops/don_rac.py +66/−8`, `ops/don_rac_test.py +178/−5`, tổng +244/−13, hai tệp đúng write set. Bộ phân loại của `lease_publish.py` trả `sensitive`. Dưới 6/+450 của ADR-0053 và dưới ngưỡng dự phòng 3/+300. OID quy định ADR-0053 có tệp ADR, cha thứ nhất chưa có, và OID nằm trên first-parent của `origin/master` cục bộ trong clone không shallow. |
| Sau approve | A3, `scripts/tl.py --selftest`, CI Linux và phép đo trên SHA ứng viên thực có lease đều `not_run` tại lượt này theo ADR-0072 và chỉ thị giao. Không suy từ log giao thành kết quả chạy A3 của reviewer. |

Scratch khoảng 32 MiB trong `tmp/`. Lời gọi A1 kế thừa `TMPDIR` từ shell và script đóng băng tự lọc biến bằng `env -i`. B, T và cây đặc tả đều sạch sau đo.

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp vì nội dung được đóng băng là bản vá mã.
2. Bước 2 khớp bởi `windows: required` và dòng mã test mới chứa `os.name`. Chốt **required** ở bước này. ADR-0062 N1 áp mặc định ADR-0060 dù r2 không có dòng `dieu_kien_merge`.
3. M3(a): `not_run` theo miễn cấp kế hoạch của chủ kho. Không có hai lượt cùng máy và danh sách ID Windows. Vì thiếu (a), không kết luận (b) về tập ca đỏ hoặc (c) về quyết định ca đỏ trong write set. Không ghi xanh.
4. CI Windows, full mutant audit và CI hậu merge `not_run` theo miễn cấp kế hoạch dẫn tại đặc tả. M9 áp với thay đổi Python trong `ops/`. Cần neo miễn đúng ứng viên thực khi có verdict approve và đúng cổng/thủ tục. A3 Linux vẫn là một mốc riêng.

## NGOÀI RANH GIỚI

- Kho mượn ngoài gốc, repo lồng sâu hoặc ở ổ chưa khai. Nguồn nằm trong worktree, kho chỉ mượn tên gốc đã bị chiếm, và Git dir submodule kiểu cũ không có `modules`. Có thể mất nguồn hoặc commit riêng như ở B cho cùng bố trí. Việc T nhìn thấy nguồn qua một kho khác chịu giới hạn quan sát ở F01.
- Đổi tên thử có thể thay thư mục rỗng nếu đích vừa được tạo, hoặc nếu đích ngẫu nhiên ở G2 dự phòng/G3 đã tồn tại từ trước. G1 kiểm `lexists` trước thử, G2 tên gốc có kiểm tương tự, G2 dự phòng/G3 không kiểm. Chiều trả tên cũng có thể thay thư mục rỗng ở tên cũ. B không có các chiều thử này và không đưa clone chờ trở lại tên gốc khi chuẩn bị xoá. Các biến thể cạnh tranh và va chạm đã ghi ở BẢNG SĂN cho #2133.
- Dừng cưỡng bức đúng cửa sổ đổi tên, thiếu biên nhận khi ngắt đã được khai. T có thêm cửa sổ ấy ở G2/G3 và có thể để ứng viên dưới tên thử. Sau một lần G3 bị dừng, tên chờ chưa đủ hạn đi qua `D8.cho_xoa`; đủ hạn mà không có cấu trúc Git thì đi qua `khong_do_duoc/D8.cho_xoa` hoặc bị chốt `hong` giữ nếu lượt đã có kho không đọc được.
- Bản sao lưu dở, khâu dọn và collision gốc sao lưu còn lại như B. Đường dẫn quá dài, đo theo lô, lịch, bọc, GitHub/gương lỗi và đích stdout do các packet hoặc nợ đã chỉ định theo dõi.

## GHI NHẬN

| Câu/mục của đặc tả | Đối chiếu |
|---|---|
| L1, L2 | B gọi đổi tên/gỡ clone và rmtree thư mục thường mà không hỏi kho khác. L2 áp sau chốt Issue đã đóng, danh sách giữ, tuổi, kích thước và tình trạng đọc của lượt. B sao lưu thư mục thường rồi xoá trong lượt đủ điều kiện, không có 15 ngày chờ trong nhánh ấy. |
| L3, L4 | B dựa vào status để quyết định sao lưu, không thử index mới và không nhìn `modules` riêng. Mất thay đổi bị che hoặc commit submodule là có thể khi đã qua chốt đủ hạn. A2 d đỏ ở B, xanh ở T. |
| L5, G6, phiên bản Git | B dùng `splitlines()` ở bộ đọc chính và prune; nhánh đếm dùng `split("\n")`. Cắt tên có thể tạo một mục Worktree sai, và đường dẫn thật được liệt kê ở gốc clone như clone nếu có `.git` và nằm trực tiếp ở gốc. T chuyển cả ba sang NUL. Git không nhận `-z` sẽ làm `git_ra` ném `Dung(3)` ở lần đọc đầu, trước thay đổi ứng viên. Chưa dùng binary cũ để đối chứng mốc 2.36. Dòng về byte ngoài UTF-8 xem F02. |
| Hai tệp và chốt ở `muc_tieu` | T sửa đúng hai tệp. Chốt B giữ thứ tự trước các chốt giữ mới ở nhánh đang xét. Phân loại worktree và tình trạng lỗi cả lượt có thể đổi kết quả sau đó, xem F02. |
| Tầm nhìn và phép thử | T:741–765 duyệt `--kho`, khóa của `wt` từ đầu lượt, con trực tiếp của các gốc là thư mục, rồi trừ hai đường dẫn `p` và `t` theo giá trị `Path`. Kiểm `lexists(.git)` hoặc `HEAD.is_file()` chỉ là tiêu chí gửi lệnh, cũng có thể gửi lệnh tới mục không phải kho đọc được. So mã và stdout của hai lệnh quan sát; config lấy stdout để lập danh sách. Không phân giải alias của hai tên trong tập loại trừ, nên alias Git còn quan sát được có thể giữ nguồn. |
| G1 | T:979–995 kiểm đích, thử đúng tên chờ sau các chốt, ghi tối đa năm đường dẫn và trả tên. Sau kết quả không đổi, lệnh đổi tên thật vẫn theo đường B. |
| G2 | T:968–993 chạy G4/G5 trước G2, chọn tên gốc bằng `lexists` hoặc tạo tên chờ mới. G2 diễn ra trước sao lưu/xoá. Hai chiều khôi phục hoặc mất quan sát cho alternate được đo ở b. Mọi lời bảo đảm rộng hơn dữ liệu quan sát xem F01. |
| G3 | T:1000–1044 thử tên chờ mới sau chốt dấu, Issue, tuổi, danh sách giữ, kích thước. “Kết quả như G2” đúng về giữ, mã và không sao lưu khi giữ. G3 chỉ thử làm vắng tên hiện có, không có nhánh phục hồi tên gốc. |
| G4 | T:626–639, 968–975. Dựng index bằng `read-tree HEAD` không có `-u`, dùng status NUL, tắt rename, bỏ untracked, dùng `--ignore-submodules=none` cho cả hai lần. Lấy hiệu tập khóa byte đường dẫn, loại ` D` ở index mới. Một đường dẫn có status thật do staged hoặc thay đổi khác cũng bị trừ dù trạng thái ở index mới khác. Đây là giới hạn đã khai, không có khẳng định phát hiện từng loại sửa trên cùng đường dẫn. Khác biệt bị Git chuẩn hoá, mode bị bỏ qua và EOL lệch cấu hình có thể bị sót hoặc giữ oan như r2 nêu. Với gitlink, cả hai lượt của G4 có thể thấy thay đổi do ép `--ignore-submodules=none` dù lượt status chọn sao lưu của B bỏ qua theo cấu hình. Hiệu đường dẫn sẽ rỗng trong trường hợp ấy; G5 là chốt riêng cho metadata trong `modules`. Với checkout chuẩn, clean/smudge ổn định và cặp status đều có cùng quy tắc, chưa thấy giữ oan theo phép so; checkout có bộ lọc riêng hoặc cấu hình/attribute thay đổi cần phép đo. |
| G5 | T:968–973 kiểm `modules.exists()` dưới gitdir mà Git phân giải hoặc đường dự phòng `.git`. Chốt có trước G4. Có thể giữ bảo thủ khi `modules` còn tồn tại sau khi đã gỡ kho con. Kiểu cũ lưu metadata trong cây không được kiểm đặc biệt, tương tự B. |
| Chạy khô, nguồn đã dời | Không thử rename khi khô. `se_lam` chỉ cho mục qua các chốt, vì G4/G5 ở nhánh đủ hạn có thể giữ hoặc lỗi cả khi chạy khô. Với nguồn dời từ trước và phát hiện có kho cần, T giữ tên chờ đang có thay vì phục hồi vĩnh viễn tên gốc. |
| Hỏi `ls-remote` | `GIT_ALLOW_PROTOCOL=file` cấm các transport Git mạng thông dụng trước khi kết nối hay hỏi mật khẩu. Nếu cách phân giải remote không thay đổi, Git từ chối trước sau như nhau về mã khác 0 và stdout rỗng; stderr bị bỏ. Với file transport chuẩn, lệnh chỉ quảng bá ref qua upload-pack, không fetch object, cập nhật refs/index hay hydrate clone. `chay` để stdin mặc định, không timeout. File transport có thể chờ vào/ra trên mount mạng, chẳng hạn NFS hoặc UNC, hoặc chờ tiến trình upload-pack. Allowlist không bảo đảm đường dẫn vật lý nằm trên máy. Không có phép đo Windows hay mạng ở lượt này. |
| Lỗi, quá trình ngắt và cạnh tranh | Câu hỏi Git với mã khác 0 và ngoại lệ tiến trình có đường khác nhau, xem F05. Giới hạn về ghi đồng thời vào kho khác là đúng nếu làm đổi phần thống kê/ref được hỏi. T còn có thể ảnh hưởng một tiến trình **chỉ đọc** nguồn lúc ứng viên tạm vắng, kể cả khi T cuối cùng giữ nguồn hoặc khâu sao lưu sẽ từ chối xoá. Kho được quét sau đó có thể bị gián đoạn khi đọc mà không sửa ứng viên nào. Ranh giới nên nói rõ cửa sổ này, nhất là G2/G3 vì B không có bước thử trước sao lưu. |
| Thẩm quyền | E4 hợp lý vì phạm vi sửa đường quyết định của dọn xoá thật theo ADR-0070 D8. D9 về ref theo quy tắc khác. Diff không đổi thẩm quyền E5. Chỉ thị giao và hồ sơ cho phép review offline và dẫn miễn kế hoạch; duyệt đúng băm đặc tả, cấp lease và duyệt merge neo đúng SHA thuộc chủ kho theo ADR-0067. Hồ sơ giao chưa xác nhận các neo ứng viên thật. |

Bản ghi `verdict_lop.v1`: lệnh kiểm một đối số trả 12 vì validator đòi tiền nhiệm từ lượt 2. Chạy lại `kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp1996/review/verdict_lop/dac_ta-1.json` trả 0, in `HỢP LỆ: wp1996 dac_ta-2 ket_luan=changes_requested`.
