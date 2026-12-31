verdict: changes_requested
reviewed_sha: df8f061a826522115da593ffa35ed2634b1d3d0d
spec_sha256: 6e89b046e0d5496f166f090cccba2577b43cbb882a20f87ff6b314ca8a3538ed

Đã xác minh commit đặc tả, blob đặc tả và SHA-256 của tệp tại chỗ. A1 trả `A1 DAT 5f7350429d9db9c56f7f3712b9c6cfa4c7a3199f`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F01 · ĐÃ VÁ THẬT** (`phan-loai-loi-va-trang-thai-tung-ung-vien`). R3 dòng 15, 60–69 và 93–94 dùng chốt theo ngoại lệ thoát khỏi đúng handler, thay cho lời hứa giữ theo tình trạng thư mục. Tự chạy `do-chot-g1.py` trên B/T, khớp từng dòng với hai log đã ghim (12/12 mỗi cây). HEAD hỏng có và không có `--giu`, index và tag chú thích trỏ tree khi thiếu `--giu` đều chạm chốt. Thêm `--giu` cho index/tag thì cả hai cây trả 0, `D8.giu` và xoá mục chờ kế tiếp. Ref thiếu đối tượng, dấu Issue hỏng, mục chờ mất `.git` và worktree khoá đều giữ đúng trạng thái của handler và không chặn xoá mục kế tiếp. `guong-loi` tự đo lại vẫn giữ clone bằng `D8.neo` và xoá gói cũ ở cả B/T. [B](tmp/do-chot-g1-B-r3.log) · [T](tmp/do-chot-g1-T-r3.log)

## FINDING

F01 của lượt trước đã đóng theo phần đối chiếu. F02 đã đóng ở lượt 2. Finding mới dùng số chưa từng cấp.

### F03 · P2 · `bien-nhan-lan-voi-chan-doan` · Điều (2) và (3)

G4 dòng 70 hứa xuất biên nhận trước chẩn đoán và G5 dòng 71 hứa đưa chẩn đoán vào stderr khi chuyển biên nhận sang stdout. Giới hạn dòng 97 hứa còn biên nhận khi stderr hỏng. Có hai đường qua cùng lớp lỗi xuất biên nhận:

- **Stderr đóng ngay khi gọi CLI.** Bố trí như `b-truoc-loi`: xoá clone chờ đủ hạn, rồi gặp clone HEAD hỏng. Gọi thẳng T với `--ap-dung`, bỏ `--bien-nhan` để dùng stdout theo mặc định, lưu stdout vào tệp và đóng fd 2 bằng `2>&-`. CPython đặt `sys.stderr=None` trong bố trí này. `_utf8` bỏ qua luồng ấy. `ghi_bien_nhan` viết JSON ra stdout, rồi `print(..., file=sys.stderr)` với `file=None` cũng viết `DỪNG` vào stdout. Kết quả là tệp biên nhận còn byte nhưng trình đọc JSON nguyên tài liệu báo thừa dữ liệu, nên mất biên nhận dùng được sau khi đã xoá. G5 có cùng đường lẫn dữ liệu ở cả ba lệnh khi đích tệp là thư mục và phải fallback. Nếu ghi được tệp biên nhận thì tệp vẫn đọc được, còn mã thoát có thể giữ 3 dù stderr đã đóng. Ca `dung-stderr` đã giao dùng `/dev/full` và một tệp biên nhận riêng, nên đi qua đường khác.
- **Stdout được đệm.** Bố trí trên với fd 2 mở, stdout đi vào pipe hoặc `>nhat-ky 2>&1`. Dòng 1130 viết vào bộ đệm, trong khi dòng 1132 chỉ flush khi có `--bien-nhan` bị lỗi. Với biên nhận ngắn mặc định, chẩn đoán thoát ra trước JSON. Khi trình nhận stderr dừng đọc, lệnh có thể kẹt ở chẩn đoán trong lúc biên nhận vẫn nằm trong bộ đệm stdout. Nhánh `Dung` đi qua `print`. Ngoại lệ loại khác còn đi qua `traceback.print_exc()`. Fallback G5 đã flush trước cảnh báo, nhưng vẫn chịu biến thể stderr đóng ở trên. Đường ghi thẳng vào tệp kết thúc `write_text` trước khi chẩn đoán.

Đọc mã ở `ops/don_rac.py:54–59,1093–1134`. Kiểm riêng trên CPython 3.13.18 với đúng thiết lập mã hoá và thứ tự gọi luồng cho thấy `2>&-` trộn dòng `DỪNG` vào sau JSON, còn `>nhat-ky 2>&1` cho dòng `DỪNG` xuất hiện trước JSON. Hai phép kiểm xác nhận hành vi của luồng. Bố trí CLI trọn lượt được đánh dấu chờ đo ở BẢNG SĂN. [Stderr đóng](tmp/io-r3-dong-stderr.log) · [Thứ tự](tmp/io-r3-thu-tu.log)

**Vá theo lớp.** Giữ stdout riêng cho JSON trên mọi đường xuất và flush khi chọn stdout trước khi phát chẩn đoán. Chuyển cảnh báo, dòng dừng và traceback qua cùng cơ chế ghi stderr có xử lý stderr vắng hoặc ghi lỗi. Khớp lại G4, G5 và giới hạn về mã thoát với hợp đồng thống nhất. Đo đối chứng với fd 2 mở, bị đóng và trỏ `/dev/full`, cả stdout mặc định, tệp thành công và fallback. Kiểm JSON nguyên tài liệu, thứ tự nhìn từ đầu nhận và mã thoát sau một tác động thật.

## BẢNG LỚP

| `class_slug` | Lượt 3 | Kế thừa + L1 + L2 + L3 | Căn cứ |
|---|---|---:|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 đóng | 2 + 1 + 1 + 0 = 4 | R3 và ma trận 12 bố trí trên mỗi cây |
| `pham-vi-chot-giu-thu-muc` | F02 đã đóng ở lượt 2 | 2 + 1 + 0 + 0 = 3 | Gọi tại chỗ, `b-truoc-loi`, `b-sau-loi`, `thu-tu` |
| `kho-muon-doi-tuong-khong-duoc-giu` | Đã quét | 2 + 0 + 0 + 0 = 2 | `dung_chung --ap-dung`, giới hạn #1996 |
| `xoa-tac-dong-dich-lien-ket` | Đã quét | 2 + 0 + 0 + 0 = 2 | `lk`, kiểm đường dẫn và nhánh skip symlink |
| `nghiem-thu-khong-phu-tung-chot` | Đã quét | 2 + 0 + 0 + 0 = 2 | A1/A2, đích đột biến, khoảng trống đo G4 ghi cùng F03 |
| `ban-sao-luu-khong-phuc-hoi-du` | Đã quét | 2 + 0 + 0 + 0 = 2 | `m18d/e`, sao lưu và đọc lại trước gỡ |
| `chay-kho-khong-co-bien-ghi-ro` | Đã quét | 2 + 0 + 0 + 0 = 2 | G1/G2 chạy khô với tệp biên nhận. F03 là lỗi tuyến xuất, cùng xảy ra với lượt áp dụng và fallback của ba lệnh |
| `neo-commit-bi-xoa-cung-clone` | Đã quét | 2 + 0 + 0 + 0 = 2 | `thu-tu` và đối chứng giữ clone và commit riêng |
| `bien-nhan-lan-voi-chan-doan` | F03 · P2 mở | 0 + 0 + 0 + 1 = 1 | Quy ước stdout/stderr trên đường xuất G4/G5 |

0 P0, 0 P1, 1 P2, 0 P3. Một lớp mới, 0 lớp tái mở, đóng 1/1 lớp mở ở lượt 2 (100%). Chuyển tiếp lượt 1→2 là 1/2 (50%). Q4 chưa chạm năm lần xuất hiện hoặc hai chuyển tiếp dưới 50%. Biên nhận Q5 chỉ liệt kê lớp mở từ lượt trước và lớp có finding ở lượt này.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| G1 và G3, điều kiện vào chốt | `lenh_may:761–787` bắt đúng ba loại ngoại lệ ở lời gọi `xu_ly_git` không có `p_goc`, ném lại nếu có packet. Dòng 784 cắt 300 ký tự. Handler cho mục chờ đủ hạn và thư mục thường nằm ngoài try và chỉ chạy khi chưa có chốt. `r2162i` và `m12f` đạt. Nhánh `--giu` ở 902–905 sau HEAD/ref, trước neo/tuổi/index/status. Ma trận 12 bố trí xác nhận các trạng thái tự ghi và khác biệt HEAD/index/tag khi thêm `--giu`. |
| G2, xét tiếp và xoá | Tiền đo, thứ tự worktree rồi gốc/clone, và lời gọi trước chốt như B. Sau chốt, mục chờ đủ hạn và thư mục thường chỉ ghi `giu/D8.doc_loi`. Mục tên chờ hỏng hoặc chưa đủ hạn vẫn ghi `D8.cho_xoa`. Clone/worktree chưa chờ đi vào nhánh `p_goc=None`, không sao lưu trước xoá và chỉ dùng rename hoặc `git worktree move` ở 691–699, 923–941. Cuối vòng ném trước dọn nhánh, `prune` và gói cũ. `r1997a` đo khô và thật. `b-truoc-loi/b-sau-loi` xác nhận mục đủ hạn trước lỗi bị xoá ở cả hai cây, mục sau lỗi còn ở cả hai. **CHỜ ĐIỀU PHỐI ĐO** hơn năm mục chạm chốt, xen worktree và clone, để kiểm số đếm và trần đường dẫn. |
| G4, dừng sau tác động và ngoại lệ trước dispatch | `main:1093–1118` để phân tích đối số và tạo `BienNhan` trước handler. Biên nhận đã có mục thì nhánh `may` thêm `dung`, `Dung` giữ mã, ngoại lệ khác in traceback và mã 3 với kênh ghi tốt. `r1997c`, `dung-stderr/-doi-chung` xác nhận tệp biên nhận còn sau tác động, `thu-tu` dừng trước khi ghi mục. `nhanh/pr` giữ hành vi dừng ở handler và dùng chung đường xuất lúc hoàn tất. F03 chỉ ra sai lệch ở kênh stdout. |
| G5, đích tệp lỗi và ưu tiên mã | `ghi_bien_nhan:1121–1134` fallback khi `OSError/UnicodeError`. Lượt hoàn tất trả 3 nếu fallback, cả khi có `loi` như `khoá + tệp biên nhận hỏng` (đối chứng không lỗi tệp trả 4). `HEAD + tệp biên nhận hỏng` giữ mã dừng 3. `tep-loi-stderr` đồng thời lỗi tệp và stderr nhưng có JSON stdout với rc 1. **CHỜ ĐIỀU PHỐI ĐO** `Dung(2)` sau khi đã ghi ít nhất một mục, với đích tệp lỗi và stderr còn tốt, để chốt ưu tiên mã khác 3. |
| Thứ tự phát biên nhận và stderr vắng | F03. **CHỜ ĐIỀU PHỐI ĐO** dùng bố trí `b-truoc-loi` với stdout mặc định, thay fd 2 bằng `2>&-`, fd mở riêng và `2>&1`. Lặp với đích tệp lỗi. Ghi mã thoát và byte trên từng luồng, parse nguyên JSON và quan sát thứ tự xuất hiện. Đối chứng giữ một lần có tệp biên nhận tốt và stderr `/dev/full`. |
| Tác động trước dòng biên nhận | Rename và xoá ứng viên, xoá nhánh và gói cũ đều có ghi dòng ngay sau thao tác ở 932–941, 977–985, 1006–1007 và 1030–1034. Phép đo 11 bố trí giữ cùng trạng thái còn/mất của ba đường dẫn, và có sáu bố trí T xuất JSON trong khi B vắng. `worktree prune` vốn không ghi từng mục, là giới hạn đã nêu. **CHỜ ĐIỀU PHỐI ĐO** worktree đăng ký hỏng để Git prune metadata khi sổ còn rỗng, tiếp đó gói cũ có tên đúng regex nhưng sai ngày để kiểm tình huống dừng ngoài vòng ứng viên. |
| G6, tính toàn vẹn bộ kiểm | `CA` 117→119, `DOT_BIEN` 326→340, `TU_KIEM` 15→15. Không mất, đổi hay đảo thứ tự mục cũ. Neo xuất hiện đúng một lần, phép thay đổi chữ, ca đích tồn tại. 14 đột biến mới đều trong A2, đúng hai nhắm `m12f`. |
| Bộ đọc `don_rac.v1` | `thu_don_rac` ở `ops/kiem_dong_wp_gate.py:518–529` bỏ `dot:null` khi `packet` null hoặc khớp, và bỏ packet khác ngay trước đó. D5 ở `.claude/dev/packet_loop.py:4527–4532` bác khoá thêm theo schema chính xác, chỉ nhận đợt 1/2. Tự chạy `doc-bien-nhan.py`: hai biên nhận `may` có `dung` đi qua đúng các chốt. Đối chứng đợt 1 vẫn được bộ thu chọn. Đường sinh biên nhận hai đợt của `nhanh` theo ADR-0070 D10 giữ dãy khoá. |
| Lỗi ở B và giới hạn bọc | Tự chạy phép đo không bọc: ba lỗi HEAD, gitfile, kho rỗng ở B rc 3, không xét `z`, không biên nhận. HEAD với `--ap-dung` đã đổi tên `a`. Log wrapper đã giao khớp 12/12 cặp sau bỏ thời lượng, gồm hai lượt áp dụng. **CHỜ ĐIỀU PHỐI ĐO** wrapper gốc với mục chờ đủ hạn sau HEAD lỗi để kiểm trực tiếp nhận định đi tiếp đến xoá thật. |
| Bất biến xoá trong một lượt | Trên đường dọn ứng viên, nhánh, gói cũ, T có cùng đường xoá như B tới trước chốt, và giữ các mục sau chốt như G2. Tiền đo có `fetch --prune` ở cả B/T, trước vòng. Đường ghi biên nhận khi dừng là tác động mới trên đích I/O do người gọi chỉ định. Ghi đè dữ liệu qua alias được tách ở NGOÀI RANH GIỚI. |

## BẢNG ĐO

Reviewer `openai_codex`, GPT-6, Codex API với shell cục bộ và transport sandbox/API. Linux `6.18.44-fc-v5796`, Python `3.13.18`, Git `2.43.0`. Đo trên kho giả với remote Git cục bộ và gh giả. Ba cây Git sạch khi đối chiếu. `TMPDIR=$PWD/tmp` và dung lượng scratch dưới 1 GB. A1 dùng `env -i` theo đặc tả nên `mktemp` của A1 dùng thư mục mặc định hệ thống.

| Kiểm | Lệnh, neo và kết quả |
|---|---|
| Đặc tả | `rev-parse HEAD` và `log -1 -- ops/specs/wp1997-r3.md` cùng là `df8f061a826522115da593ffa35ed2634b1d3d0d`. Tree `a0b5ee128feec314cd10342e5aca4bd5b9124966`. SHA-256 tệp và blob ở commit đều khớp đầu verdict. |
| A1 | `bash a1.sh <cay-T> <B> <T> <bản vá>` dùng các đường dẫn tuyệt đối, rc 0, `A1 DAT 5f7350429d9db9c56f7f3712b9c6cfa4c7a3199f`. B `29fca3371366f1aa76cbd8a33228b6721a3329fc`, tree `9c7fe48aeb90b43d87f4d3b590429a1c68508364`. T mẫu `72a91f0ac8c57c64e6265b9cccdfa0cc0503721f`, một cha B. Băm patch `e8adea3a651c3da054c8c0096e865fb2967389bf5f00a3f2482d968f0024f831`. Hai cặp blob và mode đều đúng bảng dòng 42–45. [Log](tmp/a1-r3.log) |
| A2 · 15 ca | Tại T, đọc ID trực tiếp từ A2 bằng `db-a2.py --dem`, chạy `python3 -B ops/don_rac_test.py --mot-ca <ID>` với 4 tiến trình song song. 15/15 mã 0. [Log](tmp/a2-r3.log) |
| A2 · đột biến đích | `python3 -B ../db-a2.py ../cay-kho/ops/specs/wp1997-r3.md` tại T, rc 0. 85/85 bị giết đúng lý do, gồm 14/14 mới, và 15/15 tự kiểm đúng phân hạng. Log chạy lại khớp byte với log giao. [Log](tmp/dot-bien-r3.log) |
| A2 · lint/diff | `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` rc 0, `All checks passed!`. `git diff --check B T` rc 0. |
| Sổ kiểm G6 | So thân AST từng ca cũ, tuple và thứ tự đăng ký, neo trên đúng tệp và ca đích cả hai cây. 119/340/15 mục ở T. [Log](tmp/registry-r3.log) |
| Ma trận G1 | `python3 -B cay-kho/ops/specs/wp1997/do-chot-g1.py <đường dẫn don_rac.py>` rc 0 mỗi cây. `cmp` khớp byte với cả hai log đã ghim và số liệu khớp từng hàng đặc tả. Năm bố trí chạm G1 trên T gồm HEAD, HEAD + giữ, index, tag chú thích và HEAD + tệp biên nhận lỗi. Trạng thái còn/mất của `b` giống B trong 12/12 bố trí. [B](tmp/do-chot-g1-B-r3.log) · [T](tmp/do-chot-g1-T-r3.log) |
| Bố trí và phép đo gốc | `do-bo-tri.py` và `do-goc-va-boc.py` không truyền bộ bọc, rc 0 ở cả B và T khi tắt ký commit/tag chỉ trong môi trường phép đo. Lần đầu hai script dừng ở bước tạo commit giả do cấu hình ký, trước khi có số liệu. 11/11 bố trí có cùng trạng thái a/b/z, sáu bố trí thêm biên nhận ở T. [Bố trí B](tmp/do-bo-tri-B-r3.log) · [Bố trí T](tmp/do-bo-tri-T-r3.log) · [Gốc B](tmp/do-goc-va-boc-B-r3.log) · [Gốc T](tmp/do-goc-va-boc-T-r3.log) |
| Bộ bọc | Hai log được giao khớp 12/12 sau khi bỏ thời lượng. Chạy lại bộ bọc `not_run` vì đầu vào chỉ giao log và SHA-256 bộ bọc. [B](do-san/do-B-boc.log) · [T](do-san/do-T-boc.log) |
| Bộ đọc và Windows | `python3 -B doc-bien-nhan.py` rc 0, phân loại `Windows M3 required M9 True` và đủ bốn kết quả bộ đọc. [Log](tmp/doc-bien-nhan-r3.log) |
| Kích thước | `git diff --numstat B T` cho `ops/don_rac.py` +46/−9 và `ops/don_rac_test.py` +72/−0. Hai tệp khớp write set, 118 dòng thêm. Token ADR-0053 có đúng một dòng, OID có tệp ADR và cha đầu chưa có, nằm trên first-parent của `origin/master` cục bộ trong kho không shallow. Độ mới của ref chưa đo do offline. Kích thước đạt cả 6 tệp/450 dòng của ADR-0053 và 3 tệp/300 dòng dự phòng. |
| A3 | `not_run` trong lượt review theo ADR-0072. Log đã giao có 119 dòng rc 0. Đặc tả yêu cầu trọn bộ, selftest và CI Linux trên SHA ứng viên sau approve. [Log giao](do-san/ca.log) |

## CHỐT WINDOWS

1. M3 bước 1. Diff B→T sửa hai tệp Python vận hành dưới `ops/`, ngoài làn lưu trữ M8.
2. M3 bước 2. `windows: required` trong đặc tả và dòng mã thêm có `encoding=` đều khớp. Dừng phân loại ở **required**. ADR-0062 N1 áp ADR-0060 mặc định cho packet chưa merge.
3. M9 khớp `ops/**/*.py` nên cần full mutant audit theo phân loại thông thường. Đo Windows, CI Windows, full mutant audit và CI hậu merge đều `not_run`, thuộc miễn trừ kế hoạch do chủ kho cấp theo đầu vào. Biên nhận miễn theo SHA ứng viên thật chưa có. Khi có ứng viên, hồ sơ phải neo từng bước/cổng được miễn theo ADR-0060. K6/K7 tương ứng với đo Windows và full mutant audit. Hồ sơ hiện trỏ #2100, comment 8148417511.

## NGOÀI RANH GIỚI

- Chuyển #2133 tên Git/đường dẫn byte bất thường, tên phải quote trong porcelain, gốc clone lặp hoặc nhiều alias cùng resolve về một đường dẫn. Alias có thể khiến một mục chạm chốt bị đếm nhiều lần. Đường dẫn byte không biểu diễn UTF-8 có thể làm fallback mất biểu diễn tên nguyên dạng vì luồng CLI dùng `errors=replace`. **CHỜ ĐIỀU PHỐI ĐO** hai gốc alias của cùng clone lỗi và đối chứng hai clone riêng, cùng một tên byte lỗi khi ghi tệp biên nhận.
- Chuyển #2133 trường hợp đích tệp biên nhận trỏ nhầm tệp dữ liệu qua đường trực tiếp, symlink hoặc hardlink. T có thể mở để ghi đè đích ấy sau khi dừng ở chỗ B chưa ghi biên nhận. **CHỜ ĐIỀU PHỐI ĐO** đặt đích trùng dữ liệu của clone đứng sau mục HEAD hỏng, đo byte trước/sau cùng đối chứng đích biên nhận riêng.
- Theo phần giới hạn đã biết, mất cả tệp lẫn stdout làm mất kênh xuất, ngắt ngoài `Exception` có thể dừng trước khi ghi và `worktree prune` không có dòng riêng. Phép đo `stdout-full` trên cả hai cây thất bại ở kênh stdout. Đường dẫn dài và gỡ dở Windows, chuyển lịch bỏ wrapper và giữ kho cho mượn có phần việc riêng.

## GHI NHẬN

- Giới hạn #1996 có thể che gián đoạn đáng kể khi dùng Git bình thường. Nếu `z` cho một clone ở ngoài gốc dọn mượn đối tượng qua `git clone --shared` và đứng sau clone chạm chốt, T có thể đổi tên `z` nơi B đã dừng. Clone đi mượn không đọc được đối tượng từ đường cũ cho tới khi tên được khôi phục. Phép đo `dung_chung --ap-dung` không bọc chứng minh cơ chế đổi tên làm clone đi mượn mất khả năng đọc. **CHỜ ĐIỀU PHỐI ĐO** bố trí thêm clone HEAD hỏng trước kho cho mượn để so trực tiếp B/T.
- Nhận định an toàn về xoá ở dòng 62 đúng cho các đường dọn đã xét với bố trí thông thường. Sau G1, đường xoá ứng viên, nhánh và gói cũ bị chặn. F03 vẫn cho phép mất biên nhận đọc được sau tác động đúng phạm vi khi stdout bị trộn chẩn đoán. Ranh giới về kênh ghi ở dòng 97 chưa bao quát điều kiện stdout còn ghi được nhưng bị ghi lẫn.
- Bản vá thuộc E4 vì thay đổi đường quyết định của lệnh dọn cục bộ có thể xoá thật. E5 không chạm. Theo ADR-0067 QĐ2/4/5, chỉ thị bắt đầu #1997 và chưa đẩy khác với duyệt băm, thẩm quyền cấp lease và duyệt merge neo SHA. Đây là review độc lập trên hồ sơ cục bộ, chưa kiểm được comment hoặc lease ngoài kho.
- `so-xet-lai-1/2/3.yaml` có nội dung xét lại cho ba lần cần sổ trước lượt này. `so-xet-lai-3.yaml` khớp F01 lượt 2, neo r2 và tập 12 bố trí. `can_cu.url` trong ba tệp là đường tương đối, nên chúng chỉ chứng minh nội dung, chưa chứng minh biên nhận comment đạt Q6. Metadata comment và khả năng có dòng bác không đo được offline.
- Trần Q2 theo hồ sơ giao: r1 dùng 2/2 lời gọi gồm lần đứt, r2 dùng 1/2, r3 dùng 1/2. Cả 3/3 revision đã được review, chưa có lượt review mã. Lý do gọi r3 là đối chiếu đặc tả sửa sau F01 của r2. Nếu cần revision thứ tư, áp ADR-0069 Q3: bỏ ít nhất một mục tiêu và giao phần bỏ ra cho packet kế nhiệm, hoặc tách packet. Số lớp và tỷ lệ lượt này chưa kích hoạt dừng cứng Q4.

Biên nhận `verdict_lop.v1` qua `kiem-verdict dac_ta-3.json --truoc <dac_ta-2.json>`, rc 0. Tệp giao và bản sao ở gốc sandbox khớp từng byte.
