verdict: changes_requested
reviewed_sha: 67ede2c01f5a840f11cf4d6f0a1963bec555c7ae
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: e0159e0deb997451235493595f324ce14641466fa95833c7404873f6ed065a19
patch_sha256: d8cd90fbf0c5f20682c07119825511e0772702dd1e2d3ab62549cc38c47a4b75
tree_sha: 6096a463d7ce1bddaa0610d0e19cff6edf3d2a78
packet: wp2244-p2g r3 g1 · ma/3

Hai SHA-256 và blob đặc tả khớp lease. T có đúng một cha B. A1 dựng đúng cây T, mode và hai blob trong đặc tả. Đối chứng thay T bằng B in `A1 DO`. Đặc tả, bản vá, A1, ma trận và hồ sơ review ma/2 trùng từng byte với blob tương ứng ở commit cấp đặc tả `85b4f3210bf9988308e30955d2343e6c211218b9`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn PROTOCOL §8 | Bằng chứng tự đo |
|---|---|---|
| F11 · chốt lỗi mở và lỗi đọc tiếp | **ĐÃ VÁ THẬT** | Chạy đúng blob ca của ma/2 (`9d8c856b35606edc326f7b2ee8475ac6147489cd`) với hai bọc có sẵn: `boc-nuot-loi-mo.py` và `boc-nuot-loi-doc-tiep.py` đều rc 0. Ca T với cùng bọc lần lượt rc 3 tại `mo` và `sau`. Bọc nuốt lỗi đọc tiếp vẫn trả `d/noi/.git` ở cây có mục phải giữ, nhưng trả rỗng ở bốn lời gọi cây sạch. Ca T với bọc thật rc 0 trên hai Python. |

F09 và F10 đã được đóng ở ma/2. Bọc r3 nguyên từng byte so với ma/2. Ca r3 chênh +23/−17 và giữ phép so cây dựng lại của F09. Chốt F10 vẫn chạy ở thư mục con. Đối chiếu diff phát hiện ca r3 mất chốt F10 ở thư mục gốc, xem F12. `ho-so/so-xet-lai-3.yaml` neo đúng ma/2, SHA cũ, băm r2 và lớp F11. Hai nhánh `mo` và `doc` tách lỗi đồng bộ khỏi lỗi trên iterator. Fixture sạch có một tệp thường trước lỗi `sau`. Chốt dùng bốn đối tượng lỗi riêng và so chính đối tượng đã ném.

## FINDING

### F12 · P2 · `nghiem-thu-khong-phu-tung-chot` · điều nghiệm thu (4)

**Ca g bỏ mất đối chứng đọc tiếp ở gốc sau một mục phải giữ.** Dòng 254 của đặc tả yêu cầu trả đúng đường của mục phải giữ khi lỗi đọc đến sau mục ấy. Ma/2 ném lỗi đọc tiếp ở mọi thư mục, và gọi `ben_trong(cay, None)` để đo việc trả `.git` ở gốc trước lỗi. R3 chỉ ném lỗi đọc tiếp khi thư mục đang đọc tên `noi` (`ops/don_rac_test.py:3227–3233`). Lời gọi có lỗi ở gốc là trên cây sạch `sach/noi`. Lời gọi có mục phải giữ và có lỗi là trên cây `cay`, nơi mục phải giữ nằm ở `d/noi/.git`. Lời gọi đo `.git` gốc ở dòng 3206 đứng ngoài mock.

Một bọc đệm hết iterator ở gốc rồi mới xét, trong khi vẫn xét từng mục ở thư mục con, sẽ để lỗi đọc tiếp ở gốc che mất mục cần giữ. Ca g r3 vẫn cho bọc đó qua. Gốc sạch ném đúng lỗi như kỳ vọng, còn mẫu có lỗi và mục phải giữ ở thư mục con vẫn trả đúng đường. Bọc giả hiện có `trong_doc_het_truoc` đệm iterator ở mọi tầng, nên đỏ ở mẫu thư mục con và không chứng minh chốt ở gốc còn được giữ. Hai biểu hiện F11 đã được vá. Phần thiếu ở đây là hồi quy của phép đối chứng F10 khi đổi mock.

**CHỜ ĐIỀU PHỐI ĐO** — Chạy ca g ma/2 và ma/3 với bọc chỉ đệm iterator ở gốc, rồi đo đối chứng khi gốc có mục phải giữ trước lỗi đọc tiếp.

**Ca f lọc cả index của clone con khỏi ảnh cây.** Ca `r2244f` có thể báo đạt khi bọc sửa byte index của clone nằm bên trong ứng viên được giữ. Dòng 253 của đặc tả yêu cầu ảnh cây của ứng viên chứa clone con giữ nguyên sau cả hai lượt. Dòng 247 định nghĩa ảnh từ thư mục gốc và loại đường dẫn `.git/index` khỏi ảnh. Index của clone con nằm ở đường dẫn tương đối `trong/.git/index`.

`ops/don_rac_test.py:2899` loại theo hai thành phần cuối của đường dẫn, nên loại cả index ở gốc lẫn index bên dưới. Ca f đưa một clone thật vào `c/trong` ở dòng 3172 rồi so ảnh của `c` ở dòng 3190. Phép so index riêng ở dòng 3188 chỉ đọc index của worktree `wt`. Lõi liệt kê các thư mục con trực tiếp của gốc clone và các worktree đăng ký, nên clone `c/trong` cũng vắng khỏi các ứng viên được kiểm riêng.

Một bọc vẫn ghi `giu/may.ben_trong` nhưng đặt cờ assume-unchanged cho tệp `a` trong index của `c/trong` ở lượt áp dụng sẽ đổi byte đúng ở đường dẫn bị lọc. Biên nhận, mọi mục trong ảnh còn lại và byte index của `wt` đều có thể giữ nguyên. Ca f vì thế thiếu phép so cho hành vi sai này. Đây là kết luận từ đường chạy và phép chiếu ảnh của ca. T thật không có thao tác ghi đó ở chốt P1.

**CHỜ ĐIỀU PHỐI ĐO** — Chạy ca f với bọc giữ nguyên biên nhận và chỉ đổi cờ index của clone `trong` ở lượt áp dụng, rồi đo đối chứng khi ảnh chỉ miễn `.git/index` tương đối với gốc hoặc khi ca có phép so byte riêng cho index của clone con.

## BẢNG LỚP

| Lớp | Nguồn, biểu hiện và mức mở | Phép kiểm đóng |
|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F09 ma/1 và cả hai biểu hiện của F11 ma/2 đã đóng. F12 ma/3 mở **P2** với hai biểu hiện: đối chứng đọc tiếp ở gốc trong ca g và index của clone con trong ca f. Hai lần kế thừa cộng ma/1, ma/2 và ma/3 là **5 lần**. | Giữ đối chứng lỗi đọc tiếp ở gốc có mục phải giữ và đối chiếu index của clone con trong ảnh. Đo với hai bọc chỉ vi phạm từng vế. Chạm dừng cứng ADR-0069 Q4, chuyển theo Q3 mục 2. |
| `pham-vi-chot-giu-thu-muc` | F10 ma/1 đã đóng, 3 lần tính cả kế thừa. | Bọc thật vẫn xét từng mục trước lần đọc tiếp ở mọi tầng. Ca g và bọc đọc hết trước kiểm được thư mục con. Chốt ca g ở gốc được ghi vào lớp nghiệm thu của F12. |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 lần kế thừa. Qua đối chiếu P2, h/i/j và các bọc gói sai, lượt này không có finding của lớp. | So phần chỉ còn trong index, phần bị che và hậu kiểm dựng cây sau sao lưu. |

Tỷ lệ đóng lớp từ ma/2 sang ma/3 là 0/1 do lớp nghiệm thu còn F12, dù F11 đã đóng. Bảy lớp kế thừa còn lại giữ số đếm 2: `phan-loai-loi-va-trang-thai-tung-ung-vien`, `xoa-tac-dong-dich-lien-ket`, `kho-muon-doi-tuong-khong-duoc-giu`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-tham-quyen-xoa` và `lich-thu-lai-khong-bao-trum-loi-tai`. Năm lớp khai mang vào với số đếm 0 giữ số đếm đó.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Đóng băng và phạm vi hai tệp | OID, cha duy nhất, băm hai tệp đóng băng, blob trong lease và cả cây A1 khớp. Lõi `ops/don_rac.py` vẫn là `2583802d1ca5891f94890b302071bc61483c93ee`. |
| P0 và ưu tiên của bọc | `ops/don_rac_may_boc.py:257–269` giữ ưu tiên liên kết ra ngoài và nguồn đối tượng dùng chung trước phần sót. So nhánh `a.hong` của B với danh sách lỗi riêng của lõi. Ca b/e đỏ với bọc B và đạt với T. |
| P1 và thời điểm chạy | Bọc dòng 234–255 gọi chốt lõi trước P1/P2 cho clone hay worktree thật sự đến lượt xoá. Nhánh thư mục thường mượn `con_moi` sau khi lõi xét dấu, packet, Issue và danh sách giữ, rồi trả hàm cũ trong `finally`. Ca f so biên nhận packet 7 và đối chứng xoá. |
| P1 và đường lỗi | Bọc dòng 55–71 miễn đúng `.git` gốc của chính ứng viên, xét tên trước khi hỏi loại, tránh đi qua symlink và junction. Ca g kiểm cả hai cờ gọi, lỗi mở, lỗi đọc đầu và đọc tiếp ở gốc và thư mục con, lỗi stat ở thư mục con, và trả mục giữ trước lỗi đọc tiếp ở thư mục con. Thiếu đối chứng trả mục giữ ở gốc như ma/2, xem F12. Hai bọc F11 cho kết quả ma/2 và ma/3 khác nhau tại đúng chốt. |
| P2 và bảo toàn index thật | Bọc dòng 212–232 dùng đường dẫn NUL, kiểm gitlink, so hai index dựng riêng với bản chép và lấy giao staged/đĩa. Soi10/11 kiểm thêm split index, sparse, tên byte lạ và index xung đột. |
| Vật thế chỗ và phục hồi gói | Ca h/i dùng `git apply` và so cây bung, ca j so loại, byte và đích của vật thế chỗ. Soi12/13 đối chiếu B/T cho mẫu chưa add và đã add. Bọc chỉ đổi tên và năm bọc gói sai đều đỏ ở đúng ca tương ứng. |
| Tính đầy đủ của ảnh và chốt từng mẫu | Đọc bộ lọc ảnh và mọi lời gọi trong b/e/f/h/i/j. h/i/j có so byte index riêng ở các mẫu đặc tả yêu cầu. Ca f đo index ngoài cây của worktree nhưng bỏ sót index nằm sâu dưới ứng viên `c`, xem F12. |
| Bảng đăng ký | So ID, tuple và thứ tự ID chung của B/T. CA 125→130, thêm f–j. DOT_BIEN 362→385, thêm 25, bỏ đúng hai đột biến của nhánh xoá phần sót và đổi đúng neo `r2244_nuot_loi_thu_muc`. TU_KIEM giữ nguyên 15 mục. |
| Delta đặc tả r2→r3 | Rà phần lịch sử F11, hai blob, chốt g, A1/A2, kích thước và số lần lớp. Đối chiếu cả báo lỗi khi bung gói và các mục ma trận lượt trước ghi còn thiếu. Các lưu ý về mức cô lập của phép đo ghi bên dưới. |

## BẢNG ĐO

| Lệnh hoặc phạm vi | Kết quả |
|---|---|
| `git rev-list --parents -n 1 HEAD` và `sha256sum wp2244-p2g-r3.md noi-dung-r3.patch` | rc 0. T, duy nhất cha B, băm đặc tả và bản vá đúng. Blob đặc tả `6c900e36eba87b1821675e5c42fef23ddd6703f1` đúng lease. |
| `bash a1-r3.sh <cay-kho tuyệt đối> B T <bản vá tuyệt đối>` và đối chứng T=B | rc 0 cả hai theo giao diện script. T in `A1 DAT 6096a463d7ce1bddaa0610d0e19cff6edf3d2a78`. B in `A1 DO` với cây `e3a7042475d7b72687480f7fbb84d30f308b4bde`. |
| `{python3,/usr/bin/python3.11} -B ops/don_rac_test.py --mot-ca <ca>` trong `cay-kho` | Chạy song song. Python 3.13.18 đạt 10/10 và Python 3.11.18 đạt 10/10, mọi ca rc 0. |
| `DON_RAC_BOC=<đường tuyệt đối>/do-san/boc-M.py` với b/e/f/g/h/i/j ở T | `cmp` với bọc B rc 0. b/e/f/h/i/j rc 3 tại chốt của ca. g rc 4 vì B chưa có `ben_trong`, đúng ngoại lệ A2. |
| Hai bọc F11 ở `do-san/` với ca g ma/2 và T | Cả hai rc 0 ở ma/2 và rc 3 ở T tại các chốt `mo` và `sau`. |
| Bọc chỉ đổi tên ở i/j và năm bọc gói sai ở j | Cả bảy phép rc 3. Hai phép chỉ đổi tên đỏ tại kiểm tra đã xoá hết ở lượt áp dụng. Năm bọc hard link, sai đích, thiếu tệp, sai byte và tệp thay liên kết đỏ tại kiểm tra ảnh bung. |
| `python3 -B ../do-san/soi{10,11,12,13}.py` ở T và soi12/13 với bọc B | Sáu lệnh rc 0. Soi10 giữ các mẫu split index đã add, sparse đã add rồi trả bản cũ và tên byte lạ, cùng byte index. Soi11 giữ cả hai mẫu có index ba stage. Soi12/T xoá ba mẫu không staged, gói có `a/note.txt`, giữ mẫu staged. Soi13/B và T đều xoá và lấy vật thế chỗ đã add qua `diff.patch`. |
| `git diff --check B T`, `git diff --numstat B T`, so write set | rc 0. Bọc +81/−23, ca kiểm +291/−9. Hai tệp, +372 dòng trong trần sensitive 6 tệp/+450 dòng của ADR-0053. Băm write set chuẩn hoá `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c` đúng lease. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` | rc 0, `43 / 43`, không có dòng `XAU`. |
| `PY311=/usr/bin/python3.11 python3 -I -B ops/bien_dich_py311.py` | rc 0, `bien_dich_py311: 112/112`. |
| `python3 -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` | Ruff 0.17.8, rc 0, `All checks passed!`. |
| `python3 ../ma-tran-r3.py "$PWD"` trong `cay-kho` | rc 0. Đủ 218 dòng OK, mỗi bọc giả rc 3, không dòng `***`. Dòng cuối `XONG 218`. Log `tmp/ma-3-logs/ma-tran.log`. |
| A3, trọn bộ, `scripts/tl.py --selftest` và CI Linux | `not_run`, theo thứ tự của ADR-0072 và đặc tả. |
| Windows, Windows CI, full mutant audit và CI hậu merge | `not_run`, có miễn theo kế hoạch. |

## CHỐT WINDOWS

Bước 1 của ADR-0060 M3 xét làn lưu trữ M8. Hai tệp Python thuộc write set mã nên đi tiếp. Bước 2 khớp `windows: required` trong đặc tả và lease. Diff cũng thêm dòng chứa `os.name`. Chốt **`required`** ở bước 2. Trạng thái đo **`not_run`**. Ca junction dùng đồ giả trên Linux. Mẫu `core.filemode=false` chạy với cấu hình Git trên Linux. Miễn theo kế hoạch được ghi ở Issue #2100 comment `8148417511` và LEASE M-3. Neo miễn đúng SHA qua K6/K7 là mốc sau khi có ứng viên được approve.

## NGOÀI RANH GIỚI

- G2 về gốc clone mặc định, G3 về quyền tệp dùng chung inode và G4 về dọn gói sao lưu mang tên sót là nợ #2133. Gốc clone nằm trong vùng sao lưu và các đường `xoa_cay` có sẵn cũng được đặc tả đặt ngoài phạm vi.
- Kho trần bên trong cây, nội dung trong `.git` gốc của chính ứng viên, mục sinh sau chốt và lượt đổi tên thuộc các giới hạn đã khai. Với phần sót mang hậu tố chờ, lõi còn phân loại trước khi giao ứng viên cho bọc. **CHỜ ĐIỀU PHỐI ĐO** — Đo biên nhận phần sót có hậu tố chờ khi lõi đã gặp lỗi đọc.
- Đường sao lưu của B thiếu `--` ở `git diff --binary HEAD` cho clone bẩn có tệp tên `HEAD`. Soi10 cũng ghi `loi` ở bước dựng lại gói cho `sparse-sua` khi áp dụng. Clone còn và byte index giữ trong lần đo này. Chốt P2 chạy trước đường sao lưu đó.
- Chép script lên máy, đổi lịch, junction thực thế chỗ tệp theo dõi và số đo ASUS thuộc các mốc chưa có ở lượt này.

## GHI NHẬN

- Reviewer Codex, provider `openai_codex`, họ GPT, execution surface `codex_cli`, transport `machine/local`. Linux x86_64, Git 2.43.0. Executor trong lease là Antigravity/Gemini. Packet chạm E4 theo lease, quyền merge neo SHA thuộc chủ kho theo ADR-0067 và ADR-0070.
- Các vế ma/2 ghi thiếu phép riêng có bọc đích danh ở r3. Ca e có hai bọc chỉ đổi tên theo từng clone. Ca h có bọc ghi index ở lượt khô và bọc sai gói của mẫu tắt `core.filemode`. Ca f có bọc sai packet/rc, bọc theo từng đối chứng xoá và bọc tên byte thô. Ca j có gói rỗng và gói thêm mục bên dưới vật thế chỗ cho cả bốn cặp cờ/bố trí xoá.
- Ma trận r3 có bọc `show_mat_chi_ap` chỉ phá ở lượt áp dụng, giữ byte index nhưng xoá một object. Ca i đỏ ở ảnh cây trước khi tới lệnh `git show`. Bọc chứng minh ca bắt được mất object. Phép đo đó chưa cô lập chốt `git show`. Hai bố trí Windows thay `.GIT` bằng phần sót có chốt trong ca f và vắng phép thử riêng trên Windows.
- Ca j chuyển lỗi bộ lọc khi bung thành tín hiệu chốt. Việc mở tar nằm ngoài chốt `TarError` ở h/i/j, nên gói không mở được vẫn làm ca lỗi rc 4. Phân biệt giới hạn phân hạng này với một bọc sai được ca cho qua.
- Hai chứng minh đường chạy F12 dùng đọc mã và đối chiếu ca ở B/T và ma/2. Hai phép đo bọc mới được để lại cho điều phối theo phân công.

Hai checkout sạch ở lần đọc cuối, kể cả tệp untracked và ignored. Kết quả này xác nhận trạng thái quan sát được ở mốc kiểm. HEAD và cây T/B vẫn khớp các OID đã ghi. Phép đo dùng fixture ngoài checkout, trong sandbox workspace-write, và log đặt ở `tmp/ma-3-logs`.

Bản ghi `verdict_lop.v1` lúc `2027-01-02T01:56:45Z` qua `kiem-verdict ma-3.json --truoc ho-so/p2g-review/verdict_lop/ma-2.json` với rc 0.

KET_LUAN: changes_requested
