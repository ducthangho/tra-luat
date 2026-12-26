verdict: changes_requested
reviewed_sha: 727cbfc3d40667104aba30aeb61accb69f9010a3
spec_sha256: c3fdb6bff494f96d720305ad57226741ded56561c5686d376b7e6d7030db885f

# wp1901 r4 · review đặc tả lượt 3

OID và SHA-256 đặc tả trùng yêu cầu. Cây review `746356c53168cfa1df21bc0e333a7122f1529e86`. Provider `openai_codex`, model family `gpt`, execution surface `codex_cli`, transport `machine`. Kiểm tại sandbox Linux, offline.

## Kết luận tạm trước bộ đầy đủ

`changes_requested`. T đo được gỡ kho nguồn dù kho còn sống trỏ qua symlink bên trong nguồn. Hai đối chứng Git thật (alternates qua `objects` và gitfile worktree qua `.git`) cho `cat-file` đổi 0 → 128 trong khi kho đối tượng thật vẫn tồn tại. T cũng xử một worktree đã khoá có U+2028 trong tên như clone và gỡ được nó, trong khi `git worktree remove --force` từ chối. G1 còn để mode hardlink bên ngoài từ 0444 thành 0600 khi lần gọi lại ném ValueError. Các probe cũ đã chạy lại trước bộ đầy đủ. F01/F14/F15 hết hồi quy đường sao lưu nhẹ; F02 và F05 còn mở.

Cây thử T `c1ad6e099b9d3ba6d1f9ece3ff938a9f698d933d`, tree `353819fcf9564620b24260cd7416ef1c829d68bb`, cha thử B `eb0e86127d1c7d4182f176ad1babaa4adfbb726e` có tree trùng commit review. SHA-256 bản vá `fce6a91c0890bb0edf33538487bac282ec2bb5abdb6441d66f6604780048f655`. A1 xác minh bốn blob và mode 100644 ở hai phía. Đây là cây kiểm nội dung, chưa phải cặp được cấp lease. Linux, Python 3.13.18, Git 2.43.0. Kho thử dùng Git thật với remote cục bộ, giả phản hồi GitHub trong tiến trình. `TMPDIR=$PWD/.rv4/tmp` ở gốc sandbox.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 `620345de39396ab8d01dd928600413afb8b342c3`, đặc tả `0d925a32c9044bdbcb0d67e6e900e072183c39cfc960e45f6b076f88a15a99b7`. Đã đọc ghi chú về việc lượt 2 bị cắt sau phần findings. Lệnh và đầu ra ở BẢNG SĂN và BẢNG ĐO.

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | `cache` có cờ H, diff 0 byte và chỉ untracked trong status. B và T đều rc 4, báo cây dựng lại lệch, giữ clone. `eol` cũng giữ; `submodule` giữ `may.kho_long`. |
| F02 | VÁ HỜ | `alt_unicode`, `worktree_unicode`, gitfile và bắc cầu tương đối giữ nguồn, `cat-file` rc 0. Ba bố trí symlink hợp lệ mới cho T gỡ nguồn hoặc mắt xích cần thiết, `cat-file` 0 → 128. |
| F05 | VÁ HỜ | `retry_other_error` EIO chỉ gọi một lần, mode còn 0444. `old_link` giữ đích và mode. `chmod_second_error` thử lại rồi ném ValueError, tên hardlink còn ngoài cây đổi 0444 → 0600. |
| F07 | ĐÃ VÁ THẬT | `cleanup_secondary` giữ lỗi rename gốc, `giu/may.dang_dung`, đường backup và lỗi ValueError thứ hai. Clone b sau đó gỡ được. `backup_status` rc 4, còn clone, đã dọn backup. Lỗi cấp thư mục gốc trước khi gắn trạng thái xem F20. |
| F08 | ĐÃ VÁ THẬT | `discover` rc 3 và ứng viên sau còn nguyên. G5 nêu rõ đây là phép đo chung và dừng trước khi gỡ là an toàn. `ordinary` giữ `D8.dau` khi Issue ném Dung; MemoryError tiền đo rc 3, chưa gỡ. `error_after_only_partial` có biên nhận. |
| F09 | ĐÃ VÁ THẬT | `refs` và `refs_blob`: tag chú thích đích tree hoặc blob làm B dừng, T giữ `D8.neo`; văn bản ghi cả hai. Tag commit lồng, stash riêng, HEAD rời và HEAD worktree cho cùng kết quả B/T. |
| F11 | ĐÃ VÁ THẬT | `a5` chứng minh rc 3 với biên nhận chỉ có mục thành công lọt điều kiện cũ, bị chốt r4 bác. Có đối chứng dương/âm A5 trên POSIX; chuyển lịch trên máy thật KHÔNG ĐO ĐƯỢC. |
| F12 | ĐÃ VÁ THẬT | Linux từng ID: T 14/14 rc 0; B w14 rc 0, 13 ca còn lại rc 3, stdout bắt đầu `DO:<ID>:`, zero HONG. Gỡ lỗi setup của w05, w06, w15 và điều kiện A3 đã nêu đích danh HONG. Windows KHÔNG ĐO ĐƯỢC. |
| F14 | ĐÃ VÁ THẬT | `names` vẫn quan sát va chạm khi decode tên, nhưng B và T đều báo cây dựng lại lệch, rc 4, hai tệp còn nguyên chỗ. Hồi quy gỡ của r3 đã đóng, hạn chế hỗ trợ tên byte lạ có sẵn ở B. |
| F15 | ĐÃ VÁ THẬT | `links`: hai tên untracked cùng inode được lưu qua tar; B và T đều rc 0, `da_lam` có backup. T không còn loại tar member hardlink của đường nhẹ. |
| F16 | ĐÃ VÁ THẬT | `phase_after_rename` ghi đúng tên mới với ValueError; `error_after_only_partial` rc 3 sau lỗi hậu kỳ, vẫn có biên nhận chỉ gồm mục `loi`, tên mới và backup. Lỗi đích xuất biên nhận xem F21. |
| F17 | ĐÃ VÁ THẬT | `marked_remainder` hai chiều: mất .git, không dấu giữ `D8.dau`; dấu hợp lệ của Issue đã đóng thì lượt hai sao lưu rồi gỡ. G3 và A5 nay cùng một luật. G3 an toàn trong dữ liệu thử vì phần sót qua lại các chốt thư mục thường; `ledger` giữ phần sót mới và `leftover` giữ nguồn đang mượn. F02 vẫn chặn bảo đảm dùng chung tổng quát. |
| F18 | ĐÃ VÁ THẬT | A1 đúng cây in `DAT`; cây B thay T và mode 100755 ở B hoặc T đều in `DO` dù cả bốn chạy rc 0. Điều kiện đọc stdout phân biệt được ba trường hợp. |

## BẢNG LỚP

| class_slug | Findings còn mở | Mức | Quét lớp và điều kiện đóng |
|---|---|---|---|
| `ban-sao-luu-khong-phuc-hoi-du` | — | đóng | Lượt 2 F01/F14/F15. Kiểm diff rỗng, index cache, EOL, gitlink, tên byte lạ, hardlink, cây sao lưu đầy đủ và phép kiểm trước khi gỡ. Hồi quy đường nhẹ đã đóng. |
| `kho-muon-doi-tuong-khong-duoc-giu` | F02 | P1 | Lượt 2 F02. Quét gitfile, commondir, worktree còn sống, objects, bắc cầu, symlink đích và mọi tên trung gian, gồm nguồn ở thư mục thường. Sau mỗi lượt kho mượn phải đọc được HEAD. |
| `chay-kho-khong-co-bien-ghi-ro` | — | đóng | Lượt 2 F17. Quét phần sót còn/mất .git, có/không marker, có/không sổ cũ, tuổi và phụ thuộc đã biết. Luật G3 đã nhất quán. |
| `xoa-tac-dong-dich-lien-ket` | F05 | P2 | Lượt 2 F05. Cùng phép gỡ ở clone/thư mục thường, backup cũ và backup vừa tạo. Chỉ thử lại lỗi quyền đúng mục, trả mode khi lần thử lại hỏng, kiểm type và inode dùng chung. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F20, F21 | P2 | Lượt 2 F07/F08/F16. Quét khởi tạo backup, lỗi đọc, rename, gỡ, cleanup, lỗi worktree, gỡ backup cũ và đích biên nhận. Cần chốt khi nào tạo dấu vết và hợp đồng rc từng pha. |
| `neo-commit-bi-xoa-cung-clone` | — | đóng | Lượt 2 F09. Tag tree/blob đã ghi đúng cùng phép đo HEAD/ref/stash/worktree. |
| `nghiem-thu-khong-phu-tung-chot` | F23 | P2 | Lượt 2 F11/F12/F18. Đã kiểm A1–A5, cặp B/T, đối chứng lỗi hậu kỳ, số đo soạn và đột biến bổ sung. Cần giữ cổng Windows CI và đo trực tiếp các chốt được khai. |
| `pham-vi-chot-giu-thu-muc` | F19 | P2 | Tái mở slug F13 lượt 1. Quét worktree thuộc kho chính trong/ngoài gốc, clone có worktree, worktree tên Unicode và trạng thái khoá. Loại ứng viên phải khớp danh mục Git và các bước gỡ phải tôn trọng khoá. |
| `loi-doc-github-khong-duoc-xu-ly` | F22 | P2 | Lớp mới. Quét gh thành công/thất bại, REST GET, lỗi kết nối, body ngắn, nhánh mặc định và Issue. Chuẩn hoá lỗi giao vận ở một chỗ, áp chốt đúng pha và kiểm biên nhận. |

Hai lớp đã đóng ở lượt 2 vẫn qua đối chứng trong sandbox: `chuyen-doi-duong-dan-xoa-dai` (tên 245 byte, UNC mô phỏng) và `phep-do-tuoi-khac-loai-tep` (FIFO, symlink, .git gốc và lồng). Hai lớp này không có finding lượt 2 hoặc lượt 3 nên không đưa vào `bang_lop` JSON theo Q5.

Theo PROTOCOL §12 và ADR-0069 Q4, hai chuyển tiếp liên tiếp là 3/10 và 3/7 lớp đóng, lần lượt 30% và 42,9%. Q4(4) chạm dừng cứng. ADR-0069 Q3(2) đặt phần còn lại vào packet kế nhiệm, mang theo lịch sử lớp. Các lớp nguồn chung, tác động liên kết, phân loại pha và nghiệm thu đều xuất hiện ở cả ba lượt. Bản ghi này cung cấp căn cứ cho checkpoint của phiên điều phối.

## FINDING

### F02 · P1 · `kho-muon-doi-tuong-khong-duoc-giu` · G7

`nguon_chung` (T 700–724) giữ đích đã resolve, làm mất tên symlink mà Git thực sự tra cứu. Với `git clone --shared`, Git ghi alternates tới `a/.git/objects`; khi `objects` trỏ ra kho đối tượng riêng, T chỉ ghi nhận đích cuối rồi gỡ a. Biến thể Git thật thứ hai dùng worktree của a có gitfile trỏ qua `a/.git` là symlink. Cả hai biên nhận ghi a `da_lam`, kho đối tượng vẫn còn, kho mượn đọc HEAD từ rc 0 xuống 128. Biến thể thứ ba đặt một mắt xích ở thư mục thường có marker. T gỡ cả nguồn lẫn mắt xích, cho cùng rc 128. Việc sót nguồn dùng chung có sẵn ở B và G7 khai đã chữa.

Thu thập mọi tên được dùng để mở đường, cả thư mục giữ symlink trung gian, đồng thời dùng một tập visited riêng cho kho đối tượng đã duyệt bắc cầu. Áp cùng cách cho gitfile, commondir, objects và liên kết worktree, dừng tiền đo khi không chứng minh được tính toàn vẹn của các cạnh. Dạng chốt `nguon.update({duong_goc, *cac_lien_ket_da_di_qua, dich_that})` giữ cả tên và đích. Bản thử giữ tên gốc và đích cuối qua hai ca đầu nhưng vẫn làm hỏng biến thể trung gian. Bản thử thứ hai giữ cả tên trung gian, ba ca giữ nguồn và đều giữ `cat-file` rc 0. Cần thử tiếp junction/reparse thật trên Windows.

### F05 · P2 · `xoa-tac-dong-dich-lien-ket` · G1

`go_cay` (T 535–548) chỉ hoàn quyền khi lần thử lại ném `OSError`. Probe dùng hardlink thật trên Linux, giả lần unlink đầu ném PermissionError và lần sau ném ValueError thuộc nhóm G5. T báo lỗi, mục chưa gỡ, nhưng tên ngoài cây đổi mode 0444 → 0600. G1 chỉ chấp nhận đổi cờ hardlink ngoài cây sau khi gỡ **thành công**. EIO và PermissionError trên mục vốn ghi được đã có đối chứng; chốt bỏ reparse sống sót trên bộ Linux, kết quả Windows thật chưa đo.

Giữ mode cũ và hoàn trả trên mọi đường thất bại sau chmod. Nếu hoàn trả cũng lỗi, bảo toàn lỗi gỡ và ghi cả lỗi hoàn quyền. Bản thử bắt lỗi quanh đúng lần thử lại và hoàn quyền trước khi ném lại ValueError, mode ngoài cây về 0444. Chấp nhận giới hạn cờ read-only khi unlink thành công như G1 mô tả cho đối tượng Git. Với hardlink tới tệp khác, hậu quả vẫn là mất cờ bảo vệ tên còn sống, vì vậy phạm vi của đánh đổi là mọi inode dùng chung đi qua nhánh retry.

### F19 · P2 · `pham-vi-chot-giu-thu-muc` · G5/G7, worktree

`lenh_may` (T 749) gọi `git worktree list --porcelain` rồi tách bằng `splitlines()`. U+2028 là ký tự hợp lệ trong tên thực tế nhưng bị cắt thành đường giả. Đường giả mất được T bỏ qua, worktree thật trong gốc được xử như clone. `managed_worktree_unicode` dựng bằng Git và khoá bằng `git worktree lock`. B dừng rc 3 trước khi gỡ, `git worktree remove --force` từ chối rc 128, còn T trả rc 0 và xoá worktree. Đây là tác động mới của việc tiếp tục vòng ứng viên trên lỗi parser có sẵn ở B. G7 dùng đúng đơn vị phân cách của Git ở tiền đo nguồn nhưng đường phân loại ứng viên chính chưa dùng cùng nguyên tắc.

Dùng dữ liệu byte từ `git worktree list --porcelain -z`, tách bằng NUL và giải mã đường dẫn với `os.fsdecode`, xử lý cả trường `locked` nếu dự đoán kết quả lượt khô. Thử trên bản sao bằng vòng `for dong in os.fsdecode(raw).split("\0"):` đã giữ worktree, rc 4 với thông báo khoá từ Git. Lượt khô của bản thử vẫn ghi `se_lam`, nên chưa kiểm chốt khoá ở bước lập kế hoạch.

### F20 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G4

`thu_muc_sao_luu` (T 633–638) chỉ gán `a.ban_moi` sau `d.mkdir(parents=True)`. Nếu đã tạo gốc timestamp nhưng tạo thư mục con lỗi, `hong` không biết đường để dọn hoặc ghi. Probe trả rc 4, clone còn nguyên, gốc rỗng ở lại và không thuộc bộ lọc backup cũ vì thiếu manifest. Việc để gốc rỗng có sẵn ở B, G4 khai bỏ backup mới khi lỗi trước rename. Bản thử tạo gốc riêng, đăng ký `a.ban_moi = goc` sau khi đã chiếm gốc thành công rồi mới tạo thư mục con. Ca lỗi trả rc 4 và hết gốc thừa.

### F21 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G5

Pha sau vòng ứng viên có hai hợp đồng khác nhau. Với cùng một backup quá 90 ngày, lỗi OSError khi gỡ được T 930–951 ghi vào mục `loi`, backup sau vẫn bị gỡ và rc 4. ValueError thì dừng ở mục đầu, rc 3. G5 đặt lỗi cả hai loại ở phần hậu kỳ vào rc 3. Do đó một lần lỗi I/O hậu kỳ có thể được bước chuyển 3 chấp nhận như rc 4 đã hiểu, dù G5 hứa dừng pha. Ở chỗ xuất biên nhận (T 1022–1027), đường `--bien-nhan` thiếu thư mục cha làm `FileNotFoundError` thoát thẳng sau khi clone đã gỡ và backup đã tạo. Lỗi ghi đầu ra có sẵn ở B; G5 khai lượt làm thật có mục vẫn xuất biên nhận. Tên gốc biến mất nhưng không có JSON để biết kết quả và đường backup.

Xác định rõ việc gỡ backup cũ là ứng viên riêng hay pha chung, áp cùng nhóm lỗi và rc cho chính sách đó. Nếu theo câu r4, ghi lỗi mục rồi `raise` về main. Bản thử OSError chuyển sang rc 3, còn backup thứ hai và có biên nhận cả mục lỗi. Mở đích tạm cạnh biên nhận trước khi gỡ, ghi và thay thế nguyên tử khi kết thúc. Với lỗi ghi sau khi có tác động, in bản JSON qua stdout, ghi cảnh báo qua stderr và trả 3. Bản thử fallback có JSON stdout ghi `da_lam` và đường backup khi file đích không thể tạo, trả rc 3.

### F22 · P2 · `loi-doc-github-khong-duoc-xu-ly` · G6/G5

Khi gh lỗi, `gh_doc` (T 94–105) chỉ đổi OSError/ValueError thành Dung. `http.client.IncompleteRead` có thể phát sinh lúc đọc body bị ngắt, thoát qua cả `xu_ly_thuong` và `main`. Probe dùng phản hồi giả ném đúng ngoại lệ thư viện chuẩn ở `read()`. Khi đọc nhánh mặc định, ngoại lệ thoát thay vì rc 3. Khi đọc Issue của thư mục thường b sau khi đã gỡ clone a, ngoại lệ làm mất toàn bộ biên nhận dù a đã biến mất. Đây là lỗi trên đường REST mới.

Chuẩn hoá lỗi giao vận ở adapter REST, ví dụ `except (OSError, ValueError, http.client.HTTPException) as ex:` giữ lỗi gh và lỗi REST trong Dung(3). Bản thử trả rc 3 trước khi gỡ ở pha nhánh mặc định, còn ở pha Issue ghi `khong_do_duoc/D8.dau`, giữ thư mục thường và ghi được mục `da_lam` của a.

### F23 · P2 · `nghiem-thu-khong-phu-tung-chot` · A2/A3

A3 ghi “không cần lượt CI Windows”. ADR-0060 M3 và ADR-0057 yêu cầu lượt máy chủ kho bổ sung cho Windows CI. Đọc tĩnh `.github/workflows/ci.yml` 80–85 cho thấy PR thường không có nhãn `windows` chọn Ubuntu cho matrix cấu hình ở đó; `workflow_dispatch` hoặc nhãn `windows` kích hoạt Windows. Do đó người thi hành có thể làm đúng A3 mà thiếu bằng chứng Windows CI của matrix áp dụng. Đây là mâu thuẫn cổng, chưa có lượt CI trên exact T để kiểm ở sandbox.

Ba đột biến bổ sung qua cả 14 ca Linux: quay lại đọc cả archive vào RAM, bỏ riêng chốt nguồn chung cho thư mục thường, bỏ chốt reparse của callback. Với đột biến thư mục thường, probe độc lập dùng kho bare trong thư mục có marker làm nguồn cho clone `--shared`; T giữ `may.nguon_chung`, còn mutant làm kho mượn mất HEAD. Bộ hiện tại chưa canh ba thuộc tính này dù chúng thuộc G1/G7/G9.

Giữ nguyên cổng Windows CI áp dụng bên cạnh cặp DESKTOP, ghi riêng danh sách ID, SHA, stdout/stderr, rc và trạng thái setup. Bổ sung ca cho thư mục thường làm nguồn, symlink trung gian, worktree khóa/unicode, reparse ở callback và kiểm lệnh `git archive` thật sự nhận `-o` lúc dựng cây. Không dùng số tổng để thay đối chứng các chốt.

### Đối chiếu G1–G9 và các đường gỡ

| Mục | Đường mã và kết quả |
|---|---|
| G1 | Clone và thư mục thường dùng cùng `xoa_cay` đổi tên 18 ký tự rồi `go_cay`. Backup quá hạn và backup thừa gọi trực tiếp `go_cay`. Backup gốc symlink được bỏ qua. EIO và tên dài đúng với phép đo; hoàn quyền còn lỗi F05. UNC/extended chỉ mô phỏng. |
| G2 | `os.rename` ném PermissionError trước đổi tên; `hong` ghi `giu/may.dang_dung`, clone còn nguyên và rc 0. Lỗi cleanup phụ vẫn giữ trạng thái, lỗi gốc và đường backup. |
| G3 | Sau rename đã bỏ cờ dọn backup mới; ngoại lệ G5 kèm tên mới. Lượt sau duyệt tên tạm như clone hoặc thư mục thường. Có/không .git, có/không dấu và tuổi đã thử. F02 vẫn áp cho quan hệ dùng chung trên phần sót. |
| G4 | Clone và thư mục thường dọn backup mới khi lỗi trước rename. Worktree đặt lại cờ trước `git worktree remove`, lỗi giữ backup. `w14` giữ backup trên cả B và T. Lỗi xảy ra giữa lúc tạo gốc và thư mục con xem F20. |
| G5 | Ứng viên đọc lỗi vẫn giữ và xét tiếp; đã mất thì bỏ qua; tiền đo không chắc thì dừng rc 3. `main` có biên nhận nếu hậu kỳ ném lỗi đã liệt kê và trước đó có mục. F19 phân loại nhầm trước vòng, F21 lỗi hậu kỳ/ghi, F22 lỗi REST thoát lớp bắt. |
| G6 | `may` không lấy PR, GET ẩn danh không Authorization, `nhanh` và `pr` không fallback. Lỗi OSError cả hai cửa đi đúng pha. Body ngắn đi sai pha, F22. |
| G7 | `giu_may` áp cả clone, thư mục thường có dấu, worktree thì miễn chốt ngoài gốc. `khong_thay` giữ cờ theo byte; kho lồng và submodule giữ. Quote alternates dừng rc 3 theo `w10`. Mất mắt xích symlink F02 và sai phân loại worktree F19. |
| G8 | `dung_guong` dùng chung ba lệnh; bằng nhau thì trả gương, ba lần lệch thì rc 3. `w07` đo lần khớp thứ ba và lệch đủ ba. |
| G9 | T hỏi commit theo lô, bỏ .git gốc khi tính tuổi, giữ FIFO mới, dựng lại từ `git archive -o` trong thư mục tạm rồi áp diff và so cây. `w08` không tăng số lần gọi từ 1 lên 9 tag; `w12` và các probe EOL/cache/tên byte lạ giữ khi dựng lệch. Phép đo bộ nhớ đỉnh khi dọn clone lớn trên Windows KHÔNG ĐO ĐƯỢC. |

### Có sẵn ở B

- Status hoàn toàn rỗng vì cache hoặc đã stage rồi sửa working tree trở về HEAD vẫn có thể đi đường không backup. Đặc tả nêu ngoài phạm vi. Ca cache ở F01 khác ở chỗ có untracked nên buộc đi qua bước dựng lại.
- Decode tên untracked với ký tự thay thế có thể làm bản dựng lại thất bại và giữ clone, đo được cùng rc 4 ở B/T. Thay đổi metadata, như mode ngoài phần Git nắm, chưa có phép kiểm phục hồi tổng quát ở hai bản.
- Parser worktree dùng `splitlines()` có sẵn ở B; hồi quy F19 là T từ dừng trước khi gỡ chuyển thành xoá worktree đã khoá. Các lỗi đích ghi biên nhận và tạo gốc backup có sẵn ở B được báo vì r4 hứa bảo toàn dấu vết và dọn backup.
- Reload tag máy chủ sau khi fetch chưa có ở B/T, đã ngoài phạm vi. #1962 `m16` đỏ B/T theo số đo soạn. Windows thật KHÔNG ĐO ĐƯỢC.

## BẢNG SĂN

Các lệnh chạy ở gốc sandbox, trừ khi ghi `cd .rv4`. File log giữ output gốc. Các ca dùng `--ap-dung` chỉ với Git repo dùng một lần dưới TMPDIR. Những tình huống ACL, UNC thật, reparse thật và cạn bộ nhớ toàn hệ thống Windows chưa được dựng.

| Hướng | Lệnh | Output thực rút gọn |
|---|---|---|
| Lệch byte tracked, status và tên untracked | `cd .rv4 && python3 -B prior/hunt_r3.py cache names links` | rc 0 harness. `cache` status chỉ `?? untracked`, diff 0 byte, B/T rc 4, exists True. `names` raw `…efbfbd` và `…ff`, B/T giữ. `links` same inode True, B/T `da_lam` và backup True. |
| Phân cách đúng, gitfile, commondir và alternates bắc cầu | `cd .rv4 && python3 -B prior/hunt_r3.py alt_unicode worktree_unicode alternate_relative` | rc 0. Hai tên có U+2028 được giữ, `source exists True after rc 0`. Ca bắc cầu giữ a và b, `worktree rc 0`. `common_only` trong log A5 cũng rc 0. |
| Bảo toàn đường đi qua symlink | `python3 -B .rv4/prior/hunt_r4.py borrowed_objects_symlink borrowed_gitdir_symlink intermediate_symlink` | rc 0 harness. Cả ba `before: 0` và dòng `after` có kho đối tượng tồn tại nhưng rc 128. Bản thử cuối cả ba `after` có nguồn tồn tại và rc 0. |
| Khoá và phân loại worktree Git thật | `python3 -B .rv4/prior/hunt_r4.py managed_worktree_unicode` | rc 0 harness. B rc 3, force remove rc 128, T `da_lam` rc 0 và `worktree exists: False`. Thử parser NUL giữ worktree, rc 4. |
| Gỡ dở khi mất .git và lỗi kép | `cd .rv4 && python3 -B prior/hunt_r3.py marked_remainder error_after_only_partial cleanup_secondary phase_after_rename` | rc 0 harness. Không marker `D8.dau`, có marker `da_lam` và backup. Lỗi kép giữ `may.dang_dung` và gỡ b. Lỗi hậu kỳ sau chỉ gỡ dở trả rc 3, `receipt True`, tên mới hiện trong mục lỗi. |
| Loại lỗi thử lại, mode và backup cũ là liên kết | `cd .rv4 && python3 -B prior/hunt_r3.py retry_other_error` và `python3 -B .rv4/prior/hunt_r4.py chmod_second_error` từ gốc sandbox | Cả hai harness rc 0. EIO `attempts 1 external mode 0o444`; ValueError lần retry `tries: 2 outside mode: 0o600 inside remains: True`. `old_link` trong log probes giữ link và mode đích 0755. |
| Lỗi cấp backup, lỗi đích biên nhận và lỗi hậu kỳ | `python3 -B .rv4/prior/hunt_r4.py backup_mkdir receipt_write backup_old_errors` | rc 0 harness. Lỗi mkdir: rc 4, `left backups` có một gốc. Lỗi ghi: `FileNotFoundError`, clone False, receipt False, backup count 1. Backup cũ: OSError rc 4 gỡ tiếp, ValueError rc 3 dừng. |
| Fallback có lỗi giữa HTTP body | `python3 -B .rv4/prior/hunt_r4.py incomplete_rest` | rc 0 harness. Hai nhánh đều ném `IncompleteRead(8 bytes read, 9 more expected)`; ca Issue đã gỡ a, receipt False. Bản thử adapter cho metadata rc 3, Issue rc 0 với D8.dau và receipt True. |
| Tuổi, refs và dạng đường dài | `cd .rv4 && python3 -B prior/probes_r3.py refs age unc long_name` và `python3 -B prior/accept_r3.py paths` | rc 0. FIFO mới B False/T True, .git gốc B/T False; tag tree chú thích B Dung(3)/T False; tên dài 245 thành tên tạm 18, rc 0. Bốn dạng đường Windows đã mô phỏng. |
| Thư mục thường là nguồn đang mượn | `python3 -B .rv4/prior/hunt_r4.py ordinary_source` và chạy lại với `PATCHED_DON_RAC=$PWD/.rv4/mutant-ordinary/don_rac.py` | Cả hai harness rc 0. T `giu/may.nguon_chung`, `after: True 0`; mutant `da_lam`, `after: False 128`. |

Dòng lệnh nhóm và kết quả đầy đủ lưu ở `.rv4/log/hunt-prior.txt`, `.rv4/log/probes-prior.txt`, `.rv4/log/accept-prior.txt`, `.rv4/log/hunt-r4.txt`, `.rv4/log/hunt-r4-more.txt`, `.rv4/log/patch-trial*.txt` và `.rv4/log/mutant-ordinary.txt`.

## BẢNG ĐO

| Đo | Lệnh / căn cứ | Kết quả |
|---|---|---|
| A1 | `bash .rv4/a1_measure.sh`, so byte văn bản và script rồi chạy script trong clone rời | Khớp ngoài bốn chỗ điền. Cây đúng `A1 DAT 353819fcf9564620b24260cd7416ef1c829d68bb`; T=B `A1 DO: T co cay …`; mode sai ở T và B đều `A1 DO: mode sai…`. Cả bốn rc 0 đúng hợp đồng stdout. Vì script xoá TMPDIR bằng `env -i`, PATH dùng một shim mktemp chỉ đổi thư mục đặt cây thử sang sandbox. |
| A2 đối chứng từng ID | `python3 -B .rv4/pair.py`, chạy từng `python3 -B ops/don_rac_test.py --mot-ca <ID>` từ `cay-T`, tách stdout/stderr và lần B đặt `DON_RAC_MA` tuyệt đối | Harness rc 0. T 14/14 rc 0; B đúng w14 rc 0, 13 rc 3 với stdout `DO:<ID>:`, 0 HONG. `.rv4/log/pair-separate.txt`. |
| A2 mảnh w | `python3 -B manh.py cay-T <i> 4 w` cho i=0,1,2,3 song song | Cả bốn rc 0, số ca 4/4, 4/4, 3/3, 3/3. Đột biến đầu `w`: 12/12, 11/11, 12/12, 12/12. Tổng 14/14 ca và 47/47 đột biến. |
| A2 bộ đầy đủ | `python3 -B manh.py cay-T <i> 4` cho i=0,1,2,3 song song | Cả bốn rc 0. Ca 23/23, 22/22, 22/22, 22/22. Đột biến 47/47 mỗi mảnh. Tự kiểm 1/1, 2/2, 2/2, 2/2. Tổng 89/89, 188/188, 7/7, zero HONG. Đo đủ theo mảnh. |
| A2 lint và diff | `python3 -m ruff --version`; `python3 -m ruff check --no-cache --select F cay-T/ops/{don_rac.py,don_rac_test.py}`; `git -C cay-T diff --check HEAD^ HEAD` | Ruff 0.17.8 đúng pin CI, `All checks passed!`, rc 0. Diff check rc 0. `scripts/tl.py --selftest` không chạy theo yêu cầu. PR CI và full mutant audit chính thức chưa chạy trong review offline. |
| Đột biến độc lập | `python3 -B .rv4/mutations.py` | rc 0. Ba biến thể `archive_in_memory`, `ordinary_skips_shared_source`, `omit_reparse_gate` đều 14/14 ca mới qua. Probe thư mục thường bắt được đột biến thứ hai bằng `cat-file`. Phép đo reparse của dòng này chỉ nói về suite Linux. |
| A3 và Thứ tự #1962 | Đọc `cay-kho/ops/specs/wp1901/windows-desktop-20261227-r4.txt` | Bản ghi soạn ghi ba blob đúng, DESKTOP 26-12 19:28:17Z–19:30:05Z, LongPaths=0. Ca mới T 14/14, B 1/14 (w14). Ca cũ T 13/14 (m16), B 12/14 (m14/m16). Trùng đặc tả, ủng hộ làm #1901 trước #1962 để sửa hành vi m14. Cả hai cùng sửa tệp test; #1977 cũng chạm cùng hai tệp theo đặc tả, packet đi sau cần nền mới. Các nguyên nhân Windows, lệnh và báo cáo chính thức A3 KHÔNG ĐO ĐƯỢC tại đây. |
| A4 | `python3 -B boc.py cay-T/ops/don_rac.py may --help` và lệnh tương ứng `cay-kho` | T rc 1, `thiếu con_moi; bộ bọc không khớp công cụ, không xoá gì`. B rc 0, in usage. |
| A5 | `cd .rv4 && python3 -B prior/accept_r3.py a5` | Hai lượt khô rc 0, `moi` giữ, `sach/them` se_lam. T thật rc 0, chỉ `moi` còn, tar của `them` có payload `local data to preserve`. Đối chứng so biên nhận: B giữ/T gỡ False; B gỡ/T giữ không lý do cho phép False; T lỗi đọc mới False; thêm lý do G7 cho phép True. Đây là sandbox POSIX với Git cục bộ, cả hai phần A5 trên hai máy thật KHÔNG ĐO ĐƯỢC. |
| Kích thước | `git -C cay-T diff --numstat HEAD^ HEAD` | rc 0. `don_rac.py` +220/-55; `don_rac_test.py` +369/-4. Đúng 2 tệp, 589 thêm; 369 dòng ở test, 62,6%. Vượt 450, dưới 600 đề nghị; duyệt nâng trần thuộc chủ kho. |
| Chuyển hai máy | Đọc bước 1–4, A4 và đối chứng rc 3 trong `prior/accept_r3.py a5` | A4 chứng minh lớp bọc từ chối T. Điều kiện bước 3 bác biên nhận có rc 3. Bước xóa đối số, giữ khoá, chạy khô, quan sát đúng lượt lịch đầu tiên, xử lý offline và rollback có trình tự thi hành. Việc chạy lịch thực tế, sổ khoá và đường rollback trên hai máy KHÔNG ĐO ĐƯỢC. Áp điều kiện nhận dạng biên nhận cùng lượt cả cho rc 0 và rc 4. |

## CHỐT WINDOWS

`windows: required` theo ADR-0060 M3. Bước 1 không khớp vì packet đóng băng diff mã cho chức năng dọn máy. Bước 2 khớp vì đặc tả tự khai `windows: required` và diff mã có `os.name`, `encoding=` và `subprocess`. Dừng phân loại ở bước 2.

- M3(a) **KHÔNG ĐO ĐƯỢC**. Log DESKTOP khi soạn xác nhận số tổng theo blob và các ID liệt kê, hiện chưa có cặp nghiệm thu cùng máy/cùng lệnh trên exact B/T đã cấp lease. Cần giữ chứng cứ của Windows CI áp dụng như M3 và F23.
- M3(b) **KHÔNG ĐO ĐƯỢC** trên cặp nghiệm thu. Trên số đo soạn nhóm w, tập đỏ T rỗng và tập đỏ B có 13 ID. Con số này không thay cặp chính thức.
- M3(c) chưa có căn cứ áp trên cặp nghiệm thu. Nếu cặp hợp lệ có ca đỏ thuộc write set thì chủ kho quyết. Dấu m16 đỏ sẵn ở B trong tập so thứ tự #1962 được ghi riêng.

0 P0, 1 P1, 5 P2, 1 P3 còn mở. ADR-0060 M1 cho kết luận `changes_requested`. Hai checkout sạch sau phép đo.

Bộ kiểm ADR-0069 Q5 trả rc 0 và in `kiem-verdict HỢP LỆ: wp1901 dac_ta-3 ket_luan=changes_requested` khi đối chiếu với `dac_ta-2.json`. File `ket-qua.json` tại đường người gọi cấp trùng byte với `dac_ta-3.json`.
