verdict: changes_requested
reviewed_sha: 4bc0a5e9dc5064219f7cb3b3cb504b39e910e2e9
spec_sha256: 1707386274c50e42236a6324ef81f04e9bcc17b944c551e507b6adc06d7f1520

Đã đối chiếu commit đặc tả, SHA-256 tệp và SHA-256 blob tại commit. Cả ba khớp. Patch và cây T mẫu cũng khớp A1. Bảng blob ở đặc tả dòng 59 lại ghi một giá trị khác blob wrapper thật mà A1 kiểm. Đây là sai khác nội dung đặc tả, ghi thành finding F08.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Điểm | Nhãn | Bằng chứng |
|---|---|---|
| F01 | **VÁ SINH LỖI MỚI** | P5 240–245 mô tả đúng thứ tự ở wrapper 206–228 và ca f kiểm tên/cha/gốc lồng. Việc mở gốc mặc định cũng mở đường xét đích ngoài gốc vật lý qua junction và so tên theo hoa thường trên Windows. B mặc định giữ ứng viên đó. Xem F01. |
| F02 | **VÁ HỜ** | T 174–182 giữ hai mẫu đã stage có cờ và gitlink hiện diện, h đạt. Chốt 223–228 giữ riêng ứng viên nhưng không ràng buộc đường gỡ một thư mục thường đang chứa worktree vừa được ghi giữ. Xem F02. |
| F03 | **ĐÃ VÁ THẬT** | T 32–44, 51–54 gọi helper theo đúng loại callback. Không còn nhánh ghi marker hay đổi thuộc tính thư mục. Lõi 808–829 đặt disposition trên handle; i đo cờ và byte của hardlink ngoài cây với helper giả. |
| F04 | **ĐÃ VÁ THẬT** | Bỏ yêu cầu xử lý lại gói H17: đặc tả 265 và lõi 1017–1036 nhất quán về phạm vi. T bỏ đường marker và chốt phân loại H17 của r2. |
| F05 | **VÁ HỜ** | f 3093 và h 3137 kiểm cả tên cũ lẫn tên tạm. i 3153 kiểm bằng `lexists`, nhưng 3169 chỉ loại tên kết thúc bằng `cay`, yếu hơn “cây không còn ở tên nào”. Dòng 302 cũng gộp các mẫu đo máy thật có độ phủ khác nhau. |
| F06 | **ĐÃ VÁ THẬT** | Không mở lại. Hai lớp chỉ có một lần trong chuỗi tiền nhiệm vẫn vào 0. `dem-lop-ke-thua` xuất hiện một lần ở r1 và đã đóng ở r2. |
| F07 | **ĐÃ VÁ THẬT** | T 184–204 giữ thứ tự và cả hai phần tử của danh sách gốc cho phép quét Gitfile, alternates kho thường và bare. Không còn phép gộp hai gốc trước khi quét. a/j đạt. |
| G1 | **VÁ HỜ** | Chốt trực tiếp ở T 223–228, trước cả clone và worktree thật. Nó không bảo toàn một worktree được giữ nếu lần sau trong cùng lượt gỡ thư mục thường chứa worktree. |
| G2 | **VÁ SINH LỖI MỚI** | j xác nhận mặc định là alias và gốc vắng. Đường mặc định mới trong T 184–192 và 211 dùng cùng phép so thành viên theo tên, có thể cho qua đích junction ở gốc khác chỉ khác hoa thường. |
| G3 | **ĐÃ VÁ THẬT** | `xoa_cay` không có đường `chmod`; chỉ lỗi quyền của `os.unlink` trên Windows gọi helper, các lỗi callback khác được ném lại. i đạt trên Linux 3.11–3.13 với nhánh Windows giả. |
| Đưa G4 ra ngoài phạm vi | **ĐÃ VÁ THẬT** | Đã trả nợ về #2133 ở dòng 265. H17 vẫn lọc theo tên/manifest như B và gói đã mang tiền tố tạm không được tìm lại. Mức duyệt phạm vi cuối cùng thuộc chủ kho khi duyệt băm. |

## FINDING

### F01 · P2 · `pham-vi-chot-giu-thu-muc` · Ranh giới (1), (2), (4)

**Câu 238 và 241, phạm vi của chốt liên kết.** Lõi 740–756 duyệt entry dưới gốc, loại symlink bằng `is_symlink()`, nhưng junction thư mục qua được `is_dir()`. Nó chuyển cho wrapper đường đã `resolve`. T 211–213 dùng `p.parent not in a.goc_that`, một phép so `WindowsPath` gộp hoa thường. Tôi xác nhận với `PureWindowsPath` rằng hai tên chỉ khác hoa thường bằng nhau. Trong thư mục cha NTFS bật phân biệt hoa thường, hai tên có thể là hai thư mục khác nhau. B 195–199 dùng danh sách gốc rỗng trong cách gọi mặc định và giữ mọi ứng viên không phải worktree tại bước này.

**Bố trí và hậu quả.** Không truyền `--goc-clone`. Bên cạnh `<kho>\work` tạo thư mục vật lý `<kho>\Work`; trong `work` có junction tới clone đủ hạn trong `Work`. Giả sử clone sạch, ref đã neo, không nguồn mượn hay lý do giữ khác. T nhận `Work` như cha được phép, đạt đến gỡ clone ngoài gốc. Cùng cơ chế áp cho thư mục thường ngoài gốc có dấu Issue đóng và đủ điều kiện sao lưu/gỡ. B giữ hai loại ứng viên trong cách gọi mặc định này. Đây là suy luận từ mã và phép so đường dẫn, chưa đo trên NTFS.

**Câu đúng và vá theo lớp.** Hai chỗ dùng gốc mặc định lấy đường đã phân giải, nhưng chốt liên kết và chốt bằng/chứa gốc ở T 211–215 so tên, chưa so danh tính thư mục vật lý. Kiểm junction/reparse ngay ở entry và dùng danh tính hệ thống tệp để xác nhận cha thuộc đúng gốc và quan hệ tổ tiên. Giữ đối chứng gốc liên kết hợp lệ, tên ngắn 8.3 và hai cách viết cùng một thư mục. Với hai gốc vật lý lồng nhau thật, T 214–215 giữ ứng viên bằng hay chứa gốc khác dù gốc tổ tiên xuất hiện trước hoặc sau trong argv. Ca f đạt trên thứ tự ngoài→trong; chiều kia và bố trí NTFS ở BẢNG SĂN.

### F02 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Ranh giới (2), (4)

**Câu 227 hứa giữ nguyên clone hoặc worktree có sửa bị che.** Với ứng viên Git đến hạn, lõi 763–779 chỉ gọi đường gỡ Git ở 774 với `p_goc`. T 223–228 chặn trước `chot_them`, status/sao lưu và mọi đường gỡ trực tiếp của ứng viên ở lõi 924–943. `doi_ten_hay_go` 693–701 dùng `git worktree remove --force` hoặc `go_clone`. Luồng thư mục thường ở 779/946–986 gọi cùng wrapper với một đối số sau `p` ít hơn, không kiểm trạng thái các checkout nằm trong nó.

**Bố trí và hậu quả.** Một worktree đăng ký, trong tên chờ đã đủ 15 ngày, nằm dưới `work/nhom/tang/wt.don-rac-cho-…`. Nhóm là con trực tiếp của gốc, có dấu Issue đã đóng, đủ cũ và đủ nhỏ. `tang` không có `.git` nên phép tìm gốc phụ chỉ nhìn con trực tiếp cũng không tự thêm `nhom`. Không truyền thêm gốc nào nằm trong nhóm. Lõi 741–756 xếp worktree trước nhóm. Nếu một tệp của worktree có cờ `assume-unchanged` và byte đã sửa, T ghi `giu/may.sua_bi_che` ở lượt thật. Sau đó nhóm vẫn qua T 211–225, được sao lưu theo H16 và bị gỡ ở lõi 979–986. H16 có thể giữ byte trong tar, nhưng worktree được ghi giữ đã biến mất khỏi vị trí cũ. Bước prune ở 1010–1014 còn có thể dọn đăng ký/index/ref riêng khi worktree mất và không còn tên chờ bị thiếu `.git` làm chốt. Việc prune tùy trạng thái danh sách sau khi gỡ. Giữ P2 cho lời hứa giữ bị phá, chưa có phép đo chứng minh mất byte. Nếu thư mục cha cũng là gốc khai báo hoặc chứa một gốc khai báo, T 214–215 bảo vệ nó. Bố trí trên không có quan hệ đó.

**Câu đúng và vá theo lớp.** Chốt chỉ chặn lời gọi xử lý trực tiếp checkout. Cần bảo toàn checkout đã được giữ qua mọi đường gỡ bao cây, chẳng hạn giữ ứng viên chứa worktree đã đăng ký hoặc chưa được phân loại sao lưu đủ, rồi đo trên chính entry point `may`. Không cần đổi đường `worktree remove` để ngăn gỡ qua thư mục cha.

**Quét phần còn lại của G1.** T 174–176 chặn trường hợp hai cờ che ở tên đã xuất hiện trong diff và giữ gitlink trong index, kể cả gitlink sạch hoặc chưa checkout mà không mang ngoại lệ skip/vắng. Sáu mẫu h có cờ hoặc mốc giờ và hai mẫu staged/đổi mode đều đạt. Theo 230, 233, hiệu tập tên không xét phần sửa riêng ở tên không mang cờ mà diff thật đã kể. Điều này cũng giới hạn trường hợp fsmonitor và tên đã có thay đổi staged; phần giới hạn đó đã khai. Cờ skip ở tệp vắng được bỏ sau khi lập tập. Git mặc định trải mục sparse-index thành tên tệp cho `ls-files` khi không có `--sparse`; nhánh index tạm tắt sparse checkout và phép trừ `vang` loại các tên cố ý bỏ khỏi cây. h đo skip vắng thủ công, add và rename, chưa đo sparse-index thật. Cả hai diff tắt rename detection để dùng tên nguồn/đích nhất quán. `read-tree` chỉ ghi vào index tạm, các lệnh đọc dùng `--no-optional-locks`. Lỗi Git có rc khác 0 khi dò được đưa ra `Dung(3)`; lỗi của `cay_git_dung` lọt về lõi, lõi trả `D8.cho_xoa` nếu không nhận checkout. Gitlink sạch là trường hợp giữ lâu đã khai. Các đối chứng thường còn lại không cho thấy việc giữ mới trên mẫu đã đo.

### F05 · P2 · `nghiem-thu-khong-phu-tung-chot` · Ranh giới (4), (5)

| Câu trong bảng / hồ sơ | Tín hiệu đo và giới hạn |
|---|---|
| f, dòng 252 | 3065–3075 móc lỗi sau khi thật sự mất tệp `a`, đòi biên nhận lỗi và `.git` còn dưới tên tạm. 3076–3091 đo đủ năm mã giữ và ảnh ba cây. 3093 đòi cả tên gốc lẫn tên có chứa tên cũ không còn sau gỡ. 3094–3096 đối chiếu trạng thái, tên clone thứ hai với biên nhận và ảnh. Nhánh khô kiểm trực tiếp, không chỉ rc. |
| h, dòng 253 | 3105–3132 dựng chín mẫu giữ và ba đối chứng, xác nhận tiền điều kiện status/diff. 3133–3139 đo hai chế độ, ảnh và vắng tên sau gỡ; 3140–3141 đọc hai dấu của thay đổi staged trong patch sao lưu. 3121 dựng gitlink staged và thư mục trống đúng tối thiểu cho chốt gitlink. Vì ảnh ở 2894 so byte/kiểu/đích, nó không đo mode sau lượt. Hai fixture đổi mode Linux chỉ có bằng chứng Git không liệt kê đổi mode ở 3119. Một checkout submodule sạch có index riêng, hoặc ảnh có mode, cần phép đo riêng. |
| i, dòng 254 | 3152–3156 kiểm lỗi rename, đích vắng bằng `lexists` và cây đích đã có không đổi. 3157–3170 phân biệt hai lỗi, kiểm helper nhận tên `chi-doc`, byte và cờ ngoài cây. **3169 chỉ cấm tên kết thúc bằng `cay`.** Nếu lần thử lại đã gỡ hardlink đúng cách nhưng để cây ở `.dang-xoa-cay-2` rồi trả thành công, cả 3169 lẫn 3170 có thể xanh. Tên này chứa tên cũ, nên phép đo cũng yếu hơn quy ước dòng 248. Nhánh lỗi đĩa chấp nhận mọi `OSError`, chưa ràng buộc lỗi nhận được với errno lỗi đĩa đã tiêm. |
| j, dòng 255 | 3178–3191 xác nhận alias có clone được dự báo đổi tên và nguồn alternates được giữ, worktree ngoài gốc được dự báo đổi tên ở cả hai lượt. Lượt thứ hai chạy sau unlink và vẫn đòi biên nhận worktree. Cả hai nhánh có tín hiệu ngoài rc. |
| Dòng 302, số liệu máy thật | Hồ sơ đếm cờ/gitlink ở 41 clone nhưng chỉ so hai index ở 25, và nói rõ bỏ chín clone skip vắng khỏi phép so. Không thể lấy kết quả skip vắng để suy ra không còn tên khác bị che bởi stat cache hoặc fsmonitor trên cùng clone. Kết luận đủ ba vế P1 chỉ được hỗ trợ ở 25 clone, nếu chúng thuộc tập đã đếm cờ như mô tả. |

**Câu đúng và vá theo lớp.** i chứng minh nguồn và tên tạm chính xác mất trong bố trí đang dùng và không còn entry có hậu tố `cay`. Dùng cùng điều kiện vắng tên như f/h, hoặc kiểm trực tiếp tất cả tên có thể giữ lại cây, đồng thời kiểm đúng lỗi đã tiêm. Đổi câu tổng hợp số đo máy thành kết quả riêng từng phép và chỉ kết luận cho tập có cả hai phép. Đo ảnh có mode khi muốn chứng minh mode của h được giữ. Các bố trí phản chứng chưa có ca sẵn ghi ở BẢNG SĂN.

### F08 · P2 · `pham-vi-tham-quyen-xoa` · Ranh giới (4)

**Bảng dòng 59 và câu A1 dòng 276 mâu thuẫn.** Bảng cho blob wrapper ở T là `8d24771036da09e4b0dddaccfb72a00ffee9deea`. Git tree T, dòng 66, `khac-boc.diff`, patch và `a1.sh` 11 cùng cho `60310b843652bbaa1c291b4e9575fab52ad704f7`. Tôi đo A1 in `DAT` với T dù blob lệch bảng. Executor tuân bảng sẽ bác cây đúng patch; dựa riêng trên A1 sẽ cho qua một ứng viên khác bảng nội dung mà chủ kho được yêu cầu duyệt bằng băm. Đây là cùng lớp ràng buộc nội dung thực thi với nguồn đã duyệt ở wp2244-p2 F08.

**Câu đúng và vá theo lớp.** Với bản vá này, blob wrapper T là `60310b843652bbaa1c291b4e9575fab52ad704f7`, `100644`. Bảng còn lại, hash patch, diff nhúng, blob test và blob lõi trên B/T mẫu đều khớp. Dùng một nguồn blob để sinh bảng, patch và giá trị A1, hoặc đối chiếu tự động ba bản chép trước khi đóng băng. Nếu dùng B mới hơn theo dòng 48, kiểm thêm blob lõi theo điều kiện chọn B, vì A1 hiện chỉ neo hai tệp của write set rồi kiểm toàn cây tái tạo tương đối với B đã cung cấp.

### F09 · P3 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · Ranh giới (4)

- **Dòng 242, “chạy một lần ở ứng viên đầu tiên”.** T 208–210 chỉ đánh dấu khi quét thành công. Với một Gitfile hoặc alternates không đọc được và hai clone chưa tới hạn gỡ, lỗi ở clone thứ nhất được lõi 781–787 bắt, ghi `D8.doc_loi` và tiếp tục. Clone thứ hai đi tới cùng phép quét. B 194–196 có cùng tính chất. **Câu đúng:** lần quét thành công đầu tiên được dùng lại, còn lỗi gặp ở nhánh lõi bắt lỗi có thể khiến phép quét được thử lại ở ứng viên Git kế tiếp. Hậu quả là đọc lại và lặp chẩn đoán theo ứng viên, chưa thấy mất dữ liệu từ việc thử lại.
- **Dòng 239, “mọi lỗi khác đi ra ngoài … phần còn lại nằm ở `.dang-xoa-*`”.** T 34–44 ném lại lỗi callback ngoài nhánh dành riêng cho helper. Lỗi kiểm đích hoặc rename xảy ra trước giai đoạn này nên nguồn vẫn mang tên cũ, như dòng 244 và ca i. CPython 3.13 bỏ qua một số `FileNotFoundError` ở entry con trong rmtree nên callback không nhận chúng. Cờ trên thư mục chỉ dẫn đến gỡ dở nếu một thao tác thực sự bị từ chối sau rename. **Câu đúng:** phân biệt lỗi trước khi đổi tên, lỗi do rmtree báo sau khi đổi tên, và mục đã biến mất mà rmtree bỏ qua theo phiên bản.
- **Vá theo lớp.** Mô tả trạng thái theo pha và theo nơi nhận chẩn đoán. Nếu muốn quét đúng một lần kể cả khi lỗi, giữ kết quả lỗi hoặc dừng toàn bộ ngay tại lần lỗi đầu tiên, rồi kiểm biên nhận và những ứng viên tiếp theo. G4/H17 vẫn để ngoài gói; F09 không yêu cầu khôi phục đường riêng đã bỏ.

## BẢNG LỚP

Lần đếm từ kế thừa → sau lượt 1 → sau lượt 2 → sau lượt 3. Tôi kiểm lại các bản ghi của wp1901, wp1995, wp1996, wp1997, wp2244, wp2244-p2 và hai lượt trước của wp2244-p2a. Các lớp được mang vào hai lần có bằng chứng ít nhất hai lượt trong chuỗi, kể cả số đã kế thừa trong wp2244-p2.

| `class_slug` | Finding và trạng thái | Lần đếm | Phạm vi đã quét |
|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | F01 · P2 mở | 2 → 3 → 4 → 5 | Gốc mặc định, gốc lồng hai chiều, chốt trên tên đã resolve, junction và tên hoa thường. |
| `ban-sao-luu-khong-phuc-hoi-du` | F02 · P2 mở | 2 → 3 → 4 → 5 | Clone, worktree đăng ký, gỡ qua cha, hai index, add/rename, sparse và gitlink. |
| `xoa-tac-dong-dich-lien-ket` | F03 · đóng | 2 → 3 → 4 → 4 | Callback, hardlink, symlink/junction, không còn marker hay đổi quyền thư mục. Phạm vi ứng viên trước khi vào rmtree ở F01. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F04 đóng; F09 · P3 mở | 2 → 3 → 4 → 5 | H17 ngoài mục tiêu, lỗi trước/sau rename, khô/thật, thử lại phép quét. |
| `nghiem-thu-khong-phu-tung-chot` | F05 · P2 mở | 2 → 3 → 4 → 5 | Tín hiệu f/h/i/j, cảnh khô và thật, đột biến và số đo chỉ đọc. |
| `dem-lop-ke-thua` | F06 · đóng từ lượt 2 | 0 → 1 → 1 → 1 | Đếm lịch sử một lần đúng quy tắc chuyển tiếp. |
| `kho-muon-doi-tuong-khong-duoc-giu` | F07 · đóng | 2 → 2 → 3 → 3 | Giữ đủ đầu vào danh sách cho Gitfile, alternates thường và bare. |
| `pham-vi-tham-quyen-xoa` | F08 · P2 mở, mới ở lượt này | 2 → 2 → 2 → 3 | Hash đặc tả/patch, blob của hai tệp, lõi B thay thế, A1, nội dung yêu cầu owner duyệt. |
| `chay-kho-khong-co-bien-ghi-ro` | Đã quét | 2 → 2 → 2 → 2 | f/h/j kiểm mã biên nhận; những lệch theo ứng viên ở F02/F09. |
| `neo-commit-bi-xoa-cung-clone` | Đã quét | 2 → 2 → 2 → 2 | Blob lõi, kiểm ref theo lô, ca d, thứ tự gọi `chot_them`. |
| `lich-thu-lai-khong-bao-trum-loi-tai` | Đã quét phần liên quan | 2 → 2 → 2 → 2 | Ca c đạt, thử lại gương nằm ngoài diff. Lịch ở gói 2b. |
| `lich-so-ban-chep-khong-chinh-xac` | Ngoài write set | 0 → 0 → 0 → 0 | Chức năng so bản chép nằm ở lịch. |
| `so-dem-thay-doi-bang-ca` | Đã quét | 0 → 0 → 0 → 0 | B/T khớp các mẫu số P6/A3. |

Sổ `so-xet-lai-2.yaml` neo đúng SHA/băm của lượt 2, có đủ sáu slug của lượt đó và mục `review` ở `can_cu`. Việc sổ đã đăng trước lượt này là thông tin giao việc. Tỷ lệ đóng lớp 2/6, khoảng 33,3%. F04 đóng riêng biểu hiện cũ, lớp còn F09. Lượt trước 1/6, nên đây là chuyển tiếp thứ hai liên tiếp dưới 50%. Bốn lớp đạt lần thứ năm. Cả hai điều kiện dẫn tới **dừng cứng** theo ADR-0069 Q4 và tách theo Q3. Khi điều phối thực hiện quyết định tách, sổ neo lượt trước không thay cho bản ghi quyết định mới. Không dùng đường r4 thu hẹp để vượt dừng cứng.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng tự đọc hoặc tự đo | Bố trí chưa đo |
|---|---|---|
| 1. Bản vá đã đóng băng | SHA đặc tả, patch, hai cây và từng blob. A1 đạt trên T, đỏ trên B. Phép đọc bảng phát hiện F08. | **CHỜ ĐIỀU PHỐI ĐO** trên T có lease và trên B thay thế, nếu dùng, gồm blob lõi. |
| 2. Các đường gỡ của G1 | Lõi 693–701, 763–789, 924–943, 946–986; T 223–228. h đạt chín mẫu, đối chứng B đỏ. | **CHỜ ĐIỀU PHỐI ĐO** worktree đã đăng ký với sửa che, bên trong nhóm đủ điều kiện H16. Đo biên nhận cả worktree và nhóm, cây/đăng ký/index sau lượt thật. |
| 3. Đối chứng index | T 167–182, h 3105–3141. Đối chứng sạch, sparse thủ công, add/mv đã stage; 35 đột biến đạt phân hạng. | **CHỜ ĐIỀU PHỐI ĐO** sparse-index Git thật, fsmonitor, submodule sạch/không checkout/lồng, mode sau lượt, tên byte/LF và filter. |
| 4. Gốc và phần sót | T 206–228 và lõi 749–779. f kiểm vừa bằng gốc vừa chứa gốc, clone dưới tên cha mang tiền tố, phần sót được tạo bởi lỗi. | **CHỜ ĐIỀU PHỐI ĐO** đảo thứ tự gốc và worktree tổ tiên, đích va chạm chứa tên chờ, mục sót dưới nhóm mất cấu hình gốc qua hai lượt. |
| 5. Gốc mặc định, alias và ranh Windows | j kiểm alias và vắng; T 184–215. `PureWindowsPath` xác nhận phép so bỏ hoa thường. | **CHỜ ĐIỀU PHỐI ĐO** mặc định `work` và thư mục chị em `Work` khác danh tính với junction nối hai bên, lặp với thứ tự và hoa thường đảo; alias 8.3 của cùng gốc. |
| 6. Kho mượn | T 188–204 với danh sách gốc, B 168–184, a và j đạt. | **CHỜ ĐIỀU PHỐI ĐO** hai gốc phân biệt hoa thường, chiều mượn đảo, Gitfile/alternates/bare và lỗi đọc ở hai ứng viên liên tiếp. |
| 7. Callback và H17 | T 32–54, lõi 808–829, 1017–1036; i đạt ba đời Python Linux, m14e đạt nhánh khả dụng Linux. | **CHỜ ĐIỀU PHỐI ĐO** hardlink read-only native, junction gốc/con, lỗi scan/rmdir, tên UNC dài, H17 dở sau mất manifest. Windows đã được miễn trong kế hoạch. |
| 8. Bằng chứng thử nghiệm | f/h/i/j có tín hiệu ở cả các nhánh đã nêu. f/h kiểm đủ mẫu tên, i dùng hậu tố yếu hơn. Đọc bảng CA/DOT_BIEN B/T. | **CHỜ ĐIỀU PHỐI ĐO** đối chứng i có phần sót thêm hậu tố và lỗi đĩa khác lỗi tiêm. Trên máy thật đọc cả hai index ở chín clone skip vắng và bảy clone chưa đo so. |
| 9. Quyền và kích thước | Git numstat, classifier local, CI selector, lớp trước và sổ lượt 2. | **CHỜ ĐIỀU PHỐI ĐO** xác nhận comment owner, hiệu lực lease #2251, sổ quyết định tách và neo miễn trên ứng viên đúng mốc. |

## BẢNG ĐO

Linux x86_64, Git 2.43.0, Python mặc định 3.13.18. Đặt `TMPDIR="$PWD/tmp"` trước khi chạy và dùng đường dẫn tuyệt đối cho A1. A1 tự xoá biến môi trường khi vào `env -i`, nên hai clone dùng chung object nó tạo nằm dưới `/tmp`, khoảng 3,1 MiB mỗi clone. Dữ liệu tạo trong lượt dưới 1 GB.

| Phép đo | Kết quả |
|---|---|
| Commit đặc tả và hai SHA-256 | Khớp hai neo ở đầu verdict. Cây đặc tả `179e8ff264ae1c6c8f03e2634bbbcbd4980d2395`. |
| B/T và patch | B `2e5ea7466308d8ad7d2eed9e034ec473a4ffcf54`, cây `4023de20b6aec8e422f36bfe6e06a1eaeb8e351d`. T mẫu `ebc5fc15163826f9fd89fff7771034b2a403f6a1` là con trực tiếp. SHA-256 patch `7bdfddd1db77df05532621bfd8818a709eeca96a504bb9c9687810dd863c22be`. Ba bản diff wrapper giống từng byte. Blob lõi ở B/T là `2583802d1ca5891f94890b302071bc61483c93ee`, mode `100644`. Sai một ô bảng blob ở dòng 59, xem F08. |
| A1 gốc và đột biến thay T bằng B | `A1 DAT fa07571c5c56cfdcfdd61b887e7ca93d13b8afe4`, rc 0. Đối chứng `A1 DO: T co cay 4023de20b6aec8e422f36bfe6e06a1eaeb8e351d, dung ra fa07571c5c56cfdcfdd61b887e7ca93d13b8afe4`, rc 0 theo thiết kế. Tín hiệu lấy từ dòng in. |
| A2 chín ca song song | rc 0 từng ca: `r2244a_giu_kho_dang_cho_dung_chung`, `r2244b_thu_muc_hong_va_lien_ket_ra_ngoai`, `r2244c_doc_github_va_guong`, `r2244d_cung_quyet_dinh_voi_cong_cu`, `r2244e_sao_luu_va_go`, `r2244f_phan_sot_thi_giu`, `r2244h_khong_mat_phan_sua_bi_che`, `r2244i_go_khong_dung_ngoai_cay`, `r2244j_goc_clone_mac_dinh`. |
| A2 đối chứng `DON_RAC_BOC=do-san/boc-B.py` (đường dẫn tuyệt đối) | Tệp đối chứng trùng byte với wrapper B. f rc 3 ở lượt khô, h rc 3 ở mẫu assume-unchanged, i rc 4 `TypeError` chữ ký, j rc 3 ở gốc mặc định là liên kết. Khớp `do-san/a2.log`. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` từ T | rc 0, in `35 / 35`, không có `XAU`. `chay_dot_bien` 3722–3750 xác nhận ca đích trên gốc trước. `phan_hang` 3710–3715 yêu cầu rc 3 kèm đúng `DO:<ca>:`. |
| Ruff và `git diff --check B T` | Cả hai rc 0. Ruff `All checks passed!`. |
| CA, DOT_BIEN, TU_KIEM đọc từ B/T | CA 125→129, thêm f/h/i/j và giữ thứ tự cũ. DOT_BIEN 362→377, riêng `r2244_` 20→35. Đúng 17 tên mới, bỏ `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong`, chỉ thay tuple `r2244_go_khong_doi_ten` và chỉ dời `r2244_sua_khong_luu`. 35 neo xuất hiện đúng một lần. TU_KIEM 15→15, các tuple khớp. r2244b đổi đúng mã và r2244e thay đúng fixture phạm vi P6. |
| Ca bổ sung có sẵn | i rc 0 với Linux Python 3.11.18 và 3.12.3, cùng A2 trên 3.13.18. m14e rc 0 trên Linux mặc định, chạy phần giả ctypes và các xác nhận phù hợp Linux. |
| A3, Windows, CI Windows, full mutant audit và CI hậu merge | `not_run`. A3 thuộc sau approve trên SHA thật theo đặc tả. Windows/audit/CI hậu merge thuộc miễn của kế hoạch. |

## CHỐT WINDOWS

1. ADR-0060 M3 bước 1 không khớp: đây là packet viết mã dọn, không thuộc làn lưu trữ M8.
2. Bước 2 khớp cả `windows: required` và dòng mã sửa có `os.name` hoặc `encoding=`. Phân loại **required**, dừng ở bước 2. Classifier trả `required`, M9 trả `True` vì có tệp Python trong `ops/`.
3. M3(a) **not_run, miễn cấp kế hoạch**. Không có hai lượt cùng máy/cùng tập ID, nên không có tập đỏ để xét (b) và (c). CI Windows, full mutant audit và CI hậu merge cũng `not_run`; hồ sơ dòng 50 ghi việc neo miễn đúng SHA/mốc của ứng viên thật. Đây là phân loại theo tiêu chí M3 được giao; đặc tả không có dòng neo M10 `dieu_kien_merge: ADR-0060@…`, nên không suy nhận kích hoạt cổng merge mới từ tên ADR.
4. CPython 3.11 gọi `onerror` với tuple `exc_info`; 3.12/3.13 gọi `onexc` với exception. T 34–44 nhận cả hai và chỉ chuyển `PermissionError` từ `os.unlink` trên Windows sang helper. Đã đọc nhánh `shutil.rmtree` Windows: từ chối symlink/junction ở tên gốc, không đi xuống junction con. 3.11 kiểm reparse tag, 3.12 dùng `entry.is_junction()`, 3.13 đi qua `os.walk` ở chế độ coi symlink/junction là tệp và có đường bỏ qua `FileNotFoundError` mục con. Quy tắc này của rmtree xảy ra sau khi lõi đã chọn tên vật lý để đưa vào wrapper, không sửa được F01.
5. `Path.resolve` dùng `ntpath.realpath`/`_getfinalpathname`: tên tồn tại thường được mở rộng từ 8.3 và đi qua tên thật. Chế độ non-strict có thể giữ nguyên phần đuôi chưa mở được. Cùng một thư mục khác cách viết hoa thường cần được công nhận, còn hai thư mục vật lý khác nhau có thể bị `WindowsPath` coi bằng nhau. Helper lõi so tên handle ở 818–826 qua `normcase` và bỏ tiền tố dài, không mở rộng độc lập tên 8.3 trong đối số. `dai` ở T 27–29 chỉ thêm tiền tố cho đường ổ đĩa, còn UNC có sẵn hai dấu gạch ngược. i thay `dai` và helper, nên phép chạy trên Linux chỉ xác nhận phối hợp callback, chưa đo I/O native.

## NGOÀI RANH GIỚI

- G4/H17 và gốc clone trong thư mục sao lưu theo đặc tả 265–266: gói đã mang tên `.dang-xoa-*` không được H17 tìm lại, kể cả khi manifest vẫn còn. Việc bỏ marker gỡ bỏ phần rủi ro r2. Đường H17 dùng cùng `xoa_cay` chung với P3/P5 nên vẫn hưởng quy tắc callback và kiểm đích mới.
- Ghi nợ #2133 cho các giới hạn nền: quét nguồn chỉ ở con trực tiếp của gốc, bỏ trường hợp `p == n`, giải mã Gitfile/alternates UTF-8 thay thế, tập tên đích có thể gộp case, và borrower là worktree ở ngoài mọi gốc. F07 chỉ xét việc gộp danh sách gốc trước khi quét.
- Ghi nợ #2133 cho dữ liệu chỉ có trong index/reflog, mode không được `so_cay` đối chiếu, ảnh hưởng filter/EOL/filemode, đường dài UNC ở helper nền, và tranh chấp chung giữa kiểm tra và gỡ. P5 244 khai rõ khoảng giữa `lexists` và rename. Chốt clone/worktree của F02 xét lời hứa giữ ứng viên, không mở lại yêu cầu duyệt mọi biến thể sao lưu của B.
- Script lịch 2b, chép lên máy và chuyển lịch phần 3, đăng ký phụ thuộc CI và cơ chế gỡ trực tiếp bằng Git ngoài write set. Mẫu lịch tiền nhiệm 62–75 tự thêm nhóm theo dấu `.git` ở con trực tiếp; khi nhóm còn trong cấu hình gốc chính thì vẫn được truyền dù không còn clone con.

## GHI NHẬN

- Ranh giới (3) có hậu quả trong cách dùng bình thường. Sau một lần gỡ dở, một nhóm trước đây được lịch thêm làm gốc có thể chỉ còn cây sót. Nếu không còn dấu `.git` ở con trực tiếp, lịch ngừng phát hiện nhóm như gốc phụ. Khi nhóm có dấu Issue đóng và đủ điều kiện, P5 245 cho phép nó đi cùng phần sót nằm sâu. Lõi H16 bỏ thư mục rỗng và không kiểm metadata cấp thư mục, nên bản phục hồi có thể mất cấu trúc. Ghi nợ #2133 theo đúng ranh giới đã khai, trừ khi phần sót vẫn là con trực tiếp của một gốc đang truyền.
- Kích thước khớp: wrapper +54/−41, test +162/−17, tổng hai tệp +216/−58. Classifier trả `sensitive`. Dòng neo ADR-0053 có đúng một lần, blob ADR có ở OID khai, vắng ở cha thứ nhất, OID nằm trên first-parent `origin/master` cục bộ không shallow. Vì offline không xác minh ref vừa fetch, áp trần bảo thủ 3 tệp/+300. Ứng viên nằm dưới cả trần cũ và trần mới. CI selector chọn bộ do diff có `ops/don_rac_test.py`.
- E4 phù hợp với hậu quả xóa trên máy đã nêu. D9 của ADR-0070 chỉ miễn thao tác ref/tag trong D4/D5. Write set không đổi thẩm quyền E5. Duyệt băm, cấp lease E4 và duyệt merge neo SHA thuộc chủ kho. B là commit merge PR #2256 theo lịch sử Git. Thông tin thời điểm cấp quyền, mốc lịch 16-01 và lease #2251, miễn đã đăng, số đo trên hai máy đến từ hồ sơ cục bộ và lời giao việc. Không có readback Issue, CI hay log hai máy để kiểm độc lập.
- Số đo thực tế khớp các mẫu số P6/A3. B, T và kho đặc tả đều sạch sau các phép chạy. Các bố trí mang nhãn **CHỜ ĐIỀU PHỐI ĐO** là suy luận từ mã hoặc trường hợp chưa có ca sẵn, chưa chạy.

Bản ghi `verdict_lop.v1` hợp lệ theo `packet_loop.py kiem-verdict dac_ta-3.json --truoc .../dac_ta-2.json`, rc 0. Hai bản JSON trùng từng byte qua `cmp`, rc 0.

KET_LUAN: changes_requested
