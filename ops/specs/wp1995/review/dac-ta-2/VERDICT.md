verdict: changes_requested
reviewed_sha: 35702fa24695ed3a1a2b2f53394b0c104d8f8261
spec_sha256: f30a8739e2ec6eeda8c94f5c823ec9dc7172d4149543eab6b0bb309c94308464

## Mỏ neo và phạm vi

HEAD của checkout đặc tả và SHA-256 của bản làm việc đúng với hai giá trị trên. Bản vá có SHA-256 `1690e6e06fdcf051a8ded0cd2882d57bb468958a6d673700364fc90f37598138`; bốn blob B/T khớp bảng đặc tả. Tree của commit review và B dựng tại chỗ là `86f7c06a2ea322c5719743ab13276cc5ac3065f4`; B dựng `dcebb08608dbebbb71b0ea7fd80563a12f890cfd`, T dựng `b501f42191e2c7559c9d9291eb8f3219efc1873a`, tree T `7e6e3083db3c4ab74d268855517d634ff6b33db2`. Cặp này phục vụ review đặc tả trước lease. Reviewer độc lập `openai_codex`, GPT-6, họ `gpt`, `codex_cli` qua transport `machine`. Môi trường Linux, CPython 3.13.18. Thư mục phép đo và TMPDIR nằm dưới `review-scratch/`.

## Đối chứng ban đầu

`z01` trả rc 0 trên T. Trỏ `DON_RAC_MA` sang B cho rc 3 và `DO:z01_guong_lech_thi_do_lai:nhanh lệch 1 hỏng '': rc=3, ['fetch', 'ls-remote']`. Bốn mảnh tiền tố `z` ghi 1/1 ca và 9/9 đột biến, không có mục hỏng.

## Kết luận tạm trước khi chạy bộ đầy đủ

`changes_requested`. Gương của T chỉ được trả sau khi so khớp tập cặp tên/SHA, và `may` giữ số lần đo của B cả trực tiếp lẫn qua bộ bọc. F05 còn mở: bốn biến thể lỗi đi qua cả `z01` lẫn `n01`. Khi chỉ có ref dư hoặc khi riêng SHA của PR đổi, hai biến thể đi tiếp từ gương chưa khớp và bản chạy khô ghi `pr #5 se_lam`. Biến thể bỏ prune ở lần sau và biến thể bỏ qua lỗi Git ở lần sau cũng qua hai ca. T đóng băng xử lý đúng bốn đối chứng độc lập này. Kết quả toàn bộ mảnh sẽ được ghi ở BẢNG ĐO.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | §62 chuyển đường REST và lỗi định danh sang #1997. So AST chỉ thấy `dung_guong` đổi. Với `gh` lỗi, cả B và T trực tiếp rc 3, 0 REST, không biên nhận. Bộ bọc hiện hữu chấp nhận JSON sai số và có trường `pull_request` giống nhau ở B và T, cùng ghi `se_lam` trong ca chạy khô. |
| F02 | ĐÃ VÁ THẬT | Lệch mãi, B/T trực tiếp cùng 1 fetch và 1 `ls-remote`; B/T qua bộ bọc cùng 3/3 và rc 3, không biên nhận. Bọc khớp ở lần 2 và 3 dùng đúng số lần tương ứng. Git trả 128 dừng ở lệnh đó. `gh` lỗi ở cửa repo qua bộ bọc chỉ gọi 1 GET REST ở cả hai. §62 chuyển đo lại bên trong `may` sang #1997. |
| F03 | ĐÃ VÁ THẬT | §62 nêu cả F03 và F22 của wp1901. `gh` và đường xử lỗi tại vòng thư mục bằng B theo AST. Đối chứng `IncompleteRead` chỉ đi vào REST qua bộ bọc, nơi ngoại lệ thoát và không biên nhận ở cả B/T. B/T trực tiếp đều rc 3 khi `gh` hỏng, không gọi REST. |
| F04 | ĐÃ VÁ THẬT | §62–63 chuyển đường REST và việc chọn/gỡ thư mục ra ngoài. Với JSON Issue thiếu `state`, B/T có bộ bọc cùng ghi `giu/D8.dau`; B/T trực tiếp dừng ở lần `gh` lỗi đầu tiên, rc 3, 0 REST. `xu_ly_thuong` và `lenh_may` bằng B theo AST. |
| F05 | VÁ HỜ | `z_doi_lan_cuoi` đã bị giết, đối chứng B đỏ đúng tín hiệu và A2 có luật cộng mảnh. Bốn đột biến bổ sung đều sống qua `z01` và `n01`. Hai đột biến lọt gương lệch tới kế hoạch đóng PR. Xem F05. |
| F06 | VÁ HỜ | Đã loại tác động gỡ thư mục mới. Bảng tách duyệt băm, lease, audit, K6, M7 và miễn cổng. Phần hậu quả thực tế vẫn chỉ kể lượt lịch. Đo lại cả ba lệnh hậu merge có `--packet`: B đều rc 3, T đều rc 0 và có kế hoạch dọn khi gương khớp lần hai. Thiếu mô tả đường gọi này và giới hạn của chốt PR, mức P3. |

## Đối chiếu G1–G3

| Mục | Mã T và đối chứng |
|---|---|
| G1 | `dung_guong` dòng 136–157 giữ bước kiểm tra/chủ quyền gương và khởi tạo như B. `nhanh` và `pr` có đúng ba cơ hội trong vòng. Mỗi lần chạy fetch heads/tags với `--prune --force`, đọc `ls-remote --heads`, đọc refs cục bộ và dựng mới hai tập. Khớp thì trả ngay gương ở lần đó. Lệch thì lặp từ fetch, không có thao tác đợi. Ba lần lệch ném `Dung(3)` với cùng mẫu `gương lệch máy chủ: thiếu … thừa …` như B, số liệu của lần cuối. `main` trả 3 trước khi ghi biên nhận. B dừng ở lần lệch đầu. |
| G2 | Hai tập vẫn là các cặp (tên, SHA), so bằng nhau toàn bộ. Đối chứng độc lập kiểm nhánh thêm, nhánh mất và SHA đổi. T với nhánh PR đổi/mất lấy gương mới rồi ghi `khong_do_duoc` khi dữ liệu PR còn giữ SHA cũ. `git_ra` ném `Dung(3)` khi Git trả mã khác 0 và vòng không bắt để thử lại. Cả hai lệnh dừng đúng ở fetch, `ls-remote` hoặc `for-each-ref` hỏng tại lần đo thứ hai. |
| G3 | `a.lenh == "may"` cho một lần chạy, kể cả khi gọi với `--packet`. Qua `boc.py:73–83`, chỉ lỗi có cụm `gương lệch` được bọc thử lại tối đa ba lần. Đã đo lần khớp 1/2/3, lệch hết và lỗi Git với B/T cả có lẫn không có bộ bọc. Trực tiếp B/T có 1 lần. Qua bộ bọc B/T có tối đa 3 lần, cả hai đều không chuyển thành 9. |

## BẢNG LỚP

| class_slug | Finding mở | Mức cao nhất | Quét lớp và kết quả |
|---|---|---|---|
| `rest-khong-xac-minh-doi-tuong` | — | đóng | F01. So adapter, cửa repo/Issue, sai số và loại đối tượng. B/T cùng dùng đường REST của bộ bọc nếu bọc. Đóng cho packet này theo phạm vi #1997. |
| `long-vong-thu-lai` | — | đóng | F02. Quét giới hạn gương, lỗi Git, nhánh khớp sớm, lệch mãi, đếm GET khi `gh` lỗi. |
| `loi-doc-github-khong-duoc-xu-ly` | — | đóng | F03 và F22 wp1901. So mã adapter và xử lý lỗi pha tiền đo/vòng thư mục. Thử `gh` lỗi và `IncompleteRead` giả. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | — | đóng | F04. So mã vòng ứng viên, nhánh ghi biên nhận và phản hồi thiếu trạng thái. Đóng theo phạm vi #1997. |
| `nghiem-thu-khong-phu-tung-chot` | F05 | P2 | F23 wp1901, tiếp tục F05. Quét A1–A4, tám hướng kiểm gương, ma trận bộ bọc, tổng mảnh và đường cổng Windows/CI. Cần phản chứng bắt đủ chiều lệch và lỗi muộn. Đây là lần xuất hiện thứ tư theo ADR-0069 Q3–Q4, cần mục sổ `xet_lai_cach_lam` mới neo lượt này. |
| `pham-vi-tham-quyen-xoa` | F06 | P3 | Quét lịch, dọn theo packet, CAS, đóng PR, tag, đường Windows và sáu hàng việc cần chủ kho. Phạm vi E4/E5 của thay đổi đã thu hẹp, mô tả đường dọn hậu merge và giới hạn chốt còn thiếu. |

Đóng 4/6 lớp mở từ lượt 1. Lần lặp thứ tư của lớp nghiệm thu chưa chạm dừng cứng ở lần thứ năm. **KHÔNG ĐO ĐƯỢC** mục sổ trên Issue từ môi trường offline.

## FINDING

### F05 · P2 · `nghiem-thu-khong-phu-tung-chot` · G1/G2, A2

`z01` (`ops/don_rac_test.py:1483–1515`) chỉ làm máy chủ có thêm tên, và tiêm lỗi fetch hoặc `ls-remote` ngay lần một. `n01` (`269–279`) bắt lệch SHA dai dẳng riêng ở `nhanh`. Cặp ca không canh nhánh chỉ còn trong gương, SHA lệch riêng ở `pr`, lỗi Git ở lần đo lại, hay việc prune phải chạy ở lần hai. Tự thay từng vị trí trên bản sao rời bằng `python3 -B review-scratch/probe.py mutations`: cả bốn đột biến sau đều rc 0 `SONG_SOT` qua cả hai ca.

- Đổi `may_chu == cuc_bo` thành `may_chu <= cuc_bo`. Xoá ref `x` trên máy chủ giữa fetch và `ls-remote` đầu, giữ phản hồi PR #5 ở SHA cũ. Đột biến dùng gương còn ref `x`, rc 0, ghi `pr #5 se_lam`. T prune ở lần hai, khớp và ghi `khong_do_duoc`.
- Thêm nhánh so chỉ tên khi `a.lenh == 'pr'`. Dời ref `x` sang SHA chưa nằm trong master trong đúng khoảng trên, giữ phản hồi PR ở SHA cũ. Đột biến nhận gương lệch và ghi `se_lam`; T lấy SHA mới ở lần hai và ghi `khong_do_duoc`. Hai ca chạy khô chứng minh đường lệnh thật có thể tiến tới lời gọi đóng PR từ snapshot sai nếu một trong hai đột biến lọt.
- Bỏ `--prune` ở lần đo lại. Với ref `x` bị xoá trong khoảng trên, đột biến dừng rc 3 sau ba lần dù máy chủ đã ổn định. T khớp ở lần hai.
- Bắt lỗi `ls-remote` rồi tiếp tục từ lần hai. Cho lệch ở lần đầu và lỗi rc 128 ở lần hai, đột biến tiếp tục sang lần ba và có biên nhận rc 0. T dừng rc 3 ngay lần hai, không đọc `gh` và không ghi biên nhận.

Giữ một ma trận theo lớp gồm nhánh thêm, nhánh mất, SHA dời với cả `nhanh` và `pr`; mỗi hàng đo cả chốt dùng gương và kết quả với ứng viên có mặt. Thêm lỗi fetch, `ls-remote`, `for-each-ref` sau đúng một lần lệch, kiểm cả thứ tự và không tiến tới `gh`. Ví dụ tại lần `ls-remote` đầu, xoá `x` bằng `g(k.mc, "update-ref", "-d", "refs/heads/x")`; sau lệnh `pr`, kiểm `dem == ["fetch", "ls-remote"] * 2`, `ref(guong) == ref(k.mc)` và `tt(bien_nhan, "pr", "#5") == ("khong_do_duoc", None)` với PR giả còn mang SHA của `x` cũ. Đưa bốn đột biến trên vào bảng với tín hiệu `DO:<ca>` của từng chốt.

### F06 · P3 · `pham-vi-tham-quyen-xoa` · pham_vi_e và Windows

§111 kể hậu quả ở lịch, §123 nói hai lệnh chỉ được workflow Ubuntu gọi. `dung_guong` phân nhánh theo tên lệnh, nên hiệu lực cũng đến cả `nhanh --packet --dot 1/2` và `pr --packet --land-pr`. `.claude/skills/land-packets/SKILL.md:74–77` gọi đúng ba đường này khi dọn hậu merge. Phép đo chạy khô cho B dừng ở lệch đầu và T đi tiếp đến từng kế hoạch dọn. M7 và ADR-0070 D1/D3–D7 bao phủ các đường này trong lần duyệt hậu merge. Ghi rõ các chế độ, vai Land Operator, và rằng Ubuntu là runner của lượt lịch. Với lịch, tách tag lưu trữ theo hành vi đã có của DON-RAC-C #1793 khỏi mô tả hẹp của D4 cho nhánh hồ sơ packet: phép đo B/T đều lập kế hoạch đặt `luu-tru/x` cho nhánh thường có PR mở trước khi D5.3 giữ nhánh. Đây là điều chỉnh mô tả phạm vi và căn cứ, chưa có bằng chứng packet đổi quyền hoặc đổi chốt tác động.

### Có sẵn ở B

Sau khi gương đã khớp, CAS bảo vệ lệnh xoá nhánh khi đầu ref đổi. Đường PR so `head.sha` mà `gh` trả với gương; sau đó `dong_pr` gửi PATCH theo số, không truyền SHA như một điều kiện. Với đầu nhánh đổi sau phép so và phản hồi PR cũ, B/T chạy khô đều ghi `pr #5 se_lam`. §64 nên đọc theo chốt riêng của từng loại thao tác, không suy ra CAS cho PR. Tag đổi sau fetch không nằm trong phép so heads. Bộ bọc vẫn chấp nhận phản hồi Issue sai định danh hoặc thiếu trạng thái và có thể làm thoát `IncompleteRead`. Các phép đo dùng ref Git cục bộ và phản hồi giả. **KHÔNG ĐO ĐƯỢC** lịch thực tế của hai máy, tính nhất quán các API GitHub lúc có cập nhật đồng thời, lỗi dữ liệu hỏng sâu trong kho mạng, và điều kiện hệ thống tệp Windows.

## BẢNG SĂN

Lệnh chạy từ gốc sandbox với `TMPDIR=$PWD/review-scratch/tmp`. Các ngõ GitHub đều dùng fixture và không cần mạng. Trong log probe, F/L/R là fetch, `ls-remote --heads`, và phép đọc refs cục bộ. Chữ R cuối thêm ở một số ca là lần đọc downstream.

| Hướng | Lệnh | Kết quả thật, trích |
|---|---|---|
| Ngân sách đo với nhánh mới | `python3 -B cay-T/ops/don_rac_test.py --mot-ca z01_guong_lech_thi_do_lai`; đặt `DON_RAC_MA=$PWD/cay-kho/ops/don_rac.py` cho đối chứng | T rc 0; B rc 3, `DO:z01_guong_lech_thi_do_lai:nhanh lệch 1 hỏng '': rc=3, ['fetch', 'ls-remote']`. |
| Ref mất giữa hai lệnh | `python3 -B review-scratch/probe.py mirror` | `T pr delete rc=0 bn=True F/L/R=FLRFLR heads_match=True gh=2 REST=[] items=[('pr', '#5', 'khong_do_duoc', None)]`. B `rc=3 bn=False F/L/R=FLR heads_match=False`. |
| Tên giữ nguyên, SHA đổi | `python3 -B review-scratch/probe.py mirror` | `T pr move rc=0 bn=True F/L/R=FLRFLR heads_match=True gh=2 REST=[] items=[('pr', '#5', 'khong_do_duoc', None)]`. |
| Git lỗi sau một lần lệch | `python3 -B review-scratch/probe.py mirror` | `T pr late-fetch rc=3 bn=False F/L/R=FLRF`; `T pr late-ls rc=3 bn=False F/L/R=FLRFL`; `T pr late-refs rc=3 bn=False F/L/R=FLRFLR`; cả ba `gh=0`. |
| Lớp bọc và pha đọc GitHub | `python3 -B review-scratch/probe.py wrapper`; `python3 -B review-scratch/probe.py baseline` | `T+boc may permanent rc=3 bn=False F/L/R=FLRFLRFLR`, bằng B+boc. `T+boc may gh-fail rc=3 bn=False F/L/R=FLR heads_match=True gh=1 REST=['repos/o/r'] items=[]`, bằng B+boc. Sai định danh Issue: B/T trực tiếp rc 3, cả hai bản qua bọc ghi `('thu_muc', 'unknown', 'se_lam', None)`. |
| Đột biến bỏ chiều kiểm còn dư, và bỏ canh riêng PR | `python3 -B review-scratch/probe.py mutations` | `MUTANT ignore_mirror_extra z01_guong_lech_thi_do_lai rc=0 SONG_SOT`; `ignore_mirror_extra pr delete rc=0 bn=True F/L/R=FLR heads_match=False gh=2 REST=[] items=[('pr', '#5', 'se_lam', None)]`; bản `ignore_only_pr_sha` cũng có cùng kết quả ở ca `move`. |
| Va chạm sau lần đo đã khớp | `python3 -B review-scratch/probe.py baseline` | `B pr post-match-move rc=0 bn=True F/L/R=FLR heads_match=False gh=2 REST=[] items=[('pr', '#5', 'se_lam', None)]`, T cùng kết quả. |
| Cây đúng, sai nội dung, sai mode | `bash review-scratch/a1.sh` | `cmp A1 MATCH`; `dung rc=0 A1 DAT 7e6e3083db3c4ab74d268855517d634ff6b33db2`; `cay_sai rc=0 A1 DO: T co cay 7f8fc77b407640e12f7ebfefe719cdbabf674413, dung ra 7e6e3083db3c4ab74d268855517d634ff6b33db2`; `mode_sai rc=0 A1 DO: mode sai o 3f593d1c14fb5f1ded6e2dcd314b348d75c9cb8a: 100644`, dòng kế `100755`. |
| Hai lệnh trong bước lịch và hai biên nhận | `python3 -B review-scratch/a4.py` | `A4 ok step_rc=0 receipts=['nhanh.json', 'pr.json']`; `A4 mirror-both step_rc=3 receipts=[]`; `A4 mirror-pr step_rc=3 receipts=['nhanh.json']`; `A4 gh-pr step_rc=3 receipts=['nhanh.json']`. |
| Chế độ hậu merge theo packet | `python3 -B review-scratch/packet.py` | `PACKET T nhanh dot=1 land=None rc=0 bn=True items=[('nhanh', 'claude/wp7', 'se_lam')]`; `PACKET T nhanh dot=2 land=None rc=0 bn=True items=[('nhanh', 'claude/wp7', 'se_lam'), ('tag', 'luu-tru/ops/wp7-lease', 'se_lam'), ('nhanh', 'ops/wp7-lease', 'se_lam')]`; `PACKET T pr dot=None land=11 rc=0 bn=True items=[('pr', '#12', 'se_lam')]`. Ba lệnh B đều rc 3, không biên nhận. |
| Phân loại tự động và chốt thẩm quyền | `python3 -B review-scratch/static.py` | `AST B/T changed definitions: ['dung_guong']`; `M3 added lines, hits: 61 []`; `M3 classifier: unknown`; `M3 forced-required control: required`; `M9 classifier: True`; `lease allowlist: ("ducthangho",)`. |

## BẢNG ĐO

| Tiêu chí | Trạng thái và bằng chứng |
|---|---|
| A1 | **Đạt.** Khối trích từ đặc tả khớp byte với script khi thay đúng bốn chỗ điền cuối bằng `"$@"`. Chạy ở clone rời. Cây đúng cho DAT; cây thêm tệp, sai mode, thiếu tệp đều DO. Cả bốn rc 0 như hợp đồng đọc dòng. Do `env -i` xoá TMPDIR, shim `mktemp` trên PATH gọi binary hệ thống với TMPDIR trong sandbox. |
| A2 · ca mới và đột biến mới | **Đạt các điều kiện đã ghi.** Đối chứng B đỏ đúng rc và tiền tố stdout. Bốn tiến trình `python3 -B manh.py cay-T <i> 4 z` song song, tất cả rc 0. Cặp (ca, đột biến) theo mảnh là (1/1, 2/2), (0/0, 3/3), (0/0, 2/2), (0/0, 2/2). Tổng 1/1 ca và 9/9 đột biến. F05 ghi các đối chứng bổ sung mà bộ ca cho lọt. |
| A2 · toàn bộ | **Đạt trên cây dựng.** Sau khi ghi kết luận tạm, chạy bốn tiến trình `python3 -B manh.py cay-T <i> 4` song song. Hai số bằng nhau ở từng mục. Các bộ (ca, đột biến, tự kiểm) là (19/19, 39/39, 2/2) cho mảnh 0, 1, 2 và (19/19, 39/39, 1/1) cho mảnh 3. Tổng 76/76, 156/156, 7/7. Tất cả rc 0, không có `HONG`. Mảnh 0 tiền tố z chạy với `DON_RAC_MA` trỏ B vẫn rc 0 nhưng in `HONG ca z01_guong_lech_thi_do_lai DO:…` và `'ca': [0, 1]`, xác nhận cần dùng nội dung báo cáo theo A2. |
| A2 · lint và cổng khác | **Lint đạt.** Ruff 0.17.8 đúng bản CI ghim, `python3 -B -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py` in `All checks passed!`, rc 0. `git -C cay-T diff --check HEAD^ HEAD` im lặng và rc 0. `scripts/tl.py --selftest` không chạy theo chỉ thị lượt này. `_cham_m9` trả True. CI PR, run `full_mutant_audit` theo K7, connector và biên nhận audit trên head được cấp lease **KHÔNG ĐO ĐƯỢC**. |
| A3 | **Đạt.** `python3 -B boc.py "$PWD/cay-T/ops/don_rac.py" may --help` in `usage: don_rac.py may` và rc 0. Probe thực thi `boc.nap(...).main` canh thêm cả số lần đo và hành vi khi `gh` lỗi. |
| A4 | **KHÔNG ĐO ĐƯỢC sau land.** Đọc workflow xác nhận cùng một bước `set -euo pipefail` và artifact lấy hai JSON. Bản đo cục bộ trích bước đó và thay URL/xác thực bằng kho Git cục bộ, `gh` giả, chạy khô. Có đường xanh, đỏ do lệch ở bước đầu hoặc thứ hai, và đỏ ở bước thứ hai do `gh` lỗi. Lượt lịch thật phải xác minh đúng mã checkout và có cả hai biên nhận. |
| Kích thước | **Đạt.** `git diff --numstat` ra `13 12 ops/don_rac.py` và `48 1 ops/don_rac_test.py`, 2 tệp và 61 dòng thêm. Clone không shallow. OID ADR-0053 có tệp ADR (rc 0), cha thứ nhất không có (rc 128), OID khớp first-parent của snapshot `origin/master`. Độ mới của ref **KHÔNG ĐO ĐƯỢC** offline. Cả trần 6/450 lẫn trần cũ 3/300 đều đủ. |
| Thẩm quyền | Mã cổng quyền và write set không đổi thẩm quyền E5. Phần gỡ thư mục của r1 đã rời packet. D9 bao phủ xoá nhánh theo D5 và lưu tag theo D4. D7 cho đóng PR, có thể mở lại. F06 ghi phạm vi dọn theo packet và cách diễn đạt cho lịch. Đọc tĩnh xác nhận QĐ2 cho đóng băng trong phạm vi plan đã duyệt, `granted_by` hiện chỉ nhận chủ kho, K4 có đường audit người nếu chọn, K6 yêu cầu dòng owner neo H khi phân loại unknown, và M7 yêu cầu lần duyệt neo H. Miễn cổng là quyền chủ kho theo mã cổng + neo + lý do. Không có readback plan/Issue #1506, lease, audit hay ủy quyền thực tế, nên các biên nhận ấy **KHÔNG ĐO ĐƯỢC**. |

## CHỐT WINDOWS

`windows: not_required` theo ADR-0060 M3, bước 4.

1. Bước 1 không khớp. Đây là diff mã của hai tệp Python, ngoài làn lưu trữ.
2. Bước 2 không khớp. Hai đường dẫn không thuộc nhóm buộc Windows, 61 dòng thêm không chứa từ khoá của M3, và đặc tả khai `windows: unknown`.
3. Bước 3 không khớp vì cả hai tệp là mã Python.
4. Máy phân loại `unknown`. Lịch gọi `nhanh` và `pr` chạy trên Ubuntu, và tài liệu hậu merge gọi cùng lệnh qua shell. Đường Windows đã nhận diện gọi `may`, vốn có cùng lệnh Git, giới hạn, nhánh lỗi và hành vi bộ bọc ở B/T. Căn cứ là phạm vi thay đổi và phép đối chứng, không phải giả định rằng workflow là đường gọi duy nhất.

K6 vẫn đọc dòng `windows: <H> not_required` của chủ kho trên head nghiệm thu khi bộ phân loại còn `unknown`. Các cổng CI áp dụng vẫn giữ. Cặp B/T trên máy Windows, lịch thật và CI trên SHA đã cấp lease **KHÔNG ĐO ĐƯỢC** trong lượt này.

Hai checkout còn sạch sau phép đo. Kết luận theo M1 là `changes_requested`, với 0 P0, 0 P1, 1 P2 và 1 P3 mở.

`kiem-verdict --truoc cay-kho/ops/specs/wp1995/review/verdict_lop/dac_ta-1.json dac_ta-2.json` trả rc 0 và in `kiem-verdict HỢP LỆ: wp1995 dac_ta-2 ket_luan=changes_requested`. Tệp `ket-qua.json` đã được ghi tại đường dẫn người gọi cấp và trùng byte với `dac_ta-2.json`.
