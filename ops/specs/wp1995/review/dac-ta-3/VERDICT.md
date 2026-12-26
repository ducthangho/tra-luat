verdict: changes_requested
reviewed_sha: 0fcda3aa99baec53463b4d3e048b4ced07e83973
spec_sha256: 3dceda74f9530e6b5f714afab2fe25b3c9503f6e213f34975ad83cb85a06148d

# wp1995 r3 · Review đặc tả lượt 3

Reviewer OpenAI Codex, GPT-6, phiên API với shell cục bộ, không mạng. Đã đối chiếu Git HEAD và SHA-256 tệp trước khi review. SHA cây của HEAD là `2a1155f31b7bafaf6ed43857cb076e716b159169`. Cây dựng `cay-T` có B `8dc8f460d3fee257a6c498aaf541176b53af86b4`, cùng cây của HEAD, và T `b166bec328a85a16de5bc61aa870db5e583b5530`, cây `d8e8d44782d09b025fba2e1077ede0abbbeb7dc2`. SHA-256 bản vá và bốn blob với mode `100644` khớp đặc tả. Cây dựng được dùng để phản chứng, chưa phải SHA chạy dưới lease. Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0. Phần mã sản phẩm của hai patch r2/r3 có cùng SHA-256 `25019dd42aad00f7784f696a90931297ffa2d3f23b2360656b4a2a477aade9dd` khi tách trước diff tệp test.

Kết luận tạm, ghi trước bộ đầy đủ: `changes_requested`. Bộ ca bổ sung đã giết đủ bốn đột biến từ lượt 2, nhưng đột biến mất chuỗi báo lỗi mà bộ bọc nhận diện vẫn lọt và làm `may` qua bọc dừng sớm. Bộ phân loại của cổng trả `required` ngay ở bước 2 của M3 vì một dòng `encoding=` mới.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F05 | VÁ HỜ | `z01` xanh trên T, đỏ đúng tiền tố đã định trên B. Cả bốn phản chứng lượt 2 nay đều chết đúng chốt, và 19/19 đột biến mới đạt. Đổi tiền tố thông báo lệch vẫn sống qua `z01` và `n01`, làm `may` có bọc mất lần thử thứ hai. Đột biến chọn một lần đo ở đường làm thật cũng qua `z01`. |
| F06 | VÁ HỜ | §129–136 đã ghi cả lịch lẫn Land Operator, các chế độ hậu merge, và tách cách đặt tag lịch khỏi D4. Cả ba đường hậu merge đi tiếp trên T sau lần đo thứ hai, trong khi B dừng ở lần đầu. §64 vẫn mô tả so `head.sha` chung cho đóng PR, nhưng cả B và T qua `pr --packet` lên kế hoạch đóng #12 dù SHA trả về khác gương. |

F01–F04 không mở lại. B/T chỉ đổi AST của `dung_guong`. Cả hai bản `may` trực tiếp dừng khi `gh` lỗi. Cả hai bản qua bọc có cùng số lần đo, dùng cùng REST giả khi `gh` lỗi và cùng thoát `IncompleteRead` với phản hồi ngắn giả. Việc chọn và xử lý thư mục vẫn ra ngoài phạm vi này. Ranh giới F22 của wp1901 vẫn ở #1997. F23 của wp1901 thuộc lớp nghiệm thu đã theo dõi ở F05.

## BẢNG LỚP

| Lớp | Finding | Mức cao nhất mở | Quét cả lớp |
|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F05 | P2 | So probe đầu cuối với ma trận lệnh, thêm/mất/đổi SHA, cập nhật tag, veto khi lỗi ở bất kỳ vòng nào, rc, biên nhận, tập ứng viên, nhánh đã khớp, thông báo điều khiển retry của bộ bọc và chế độ packet/làm thật. A1–A4 được đối chứng riêng. |
| `pham-vi-tham-quyen-xoa` | F06 | P3 | So lịch và hậu merge, đối chiếu D1/D3–D9, điều kiện tạo tag, CAS xoá nhánh, hai đường đóng PR và bảng thẩm quyền. |
| `phan-loai-cong-windows-sai` | F07 | P2 | Kiểm mọi tệp và dòng thêm của B..T, keyword và bước M3, kết quả bộ phân loại, nhánh K6 với biên nhận thiếu/đỏ và với dòng `not_required` của chủ kho, cùng nghĩa vụ Windows CI. |

F01–F04 vẫn đóng ở các lớp `rest-khong-xac-minh-doi-tuong`, `long-vong-thu-lai`, `loi-doc-github-khong-duoc-xu-ly` và `phan-loai-loi-va-trang-thai-tung-ung-vien`. Sáu lớp thừa kế khác về kho mượn, liên kết, sao lưu, biên nhận chạy khô, neo commit và chốt giữ thư mục đều ngoài phần sửa. Bản ghi Q5 chứa đúng hợp của các lớp mở ở lượt trước và các lớp có finding lượt này.

## FINDING

### F05 · P2 · `nghiem-thu-khong-phu-tung-chot` · G1/G3, A2/A3

Mã T giữ đúng thông báo, nhưng `z01` chỉ so rc, sự tồn tại của biên nhận và vết đến GitHub khi thất bại ([ma trận](/tmp/claude-0/s/651939731145/scratchpad/rv1995c/sb/cay-T/ops/don_rac_test.py:1520)). Phần A3 dùng `--help`. Trong [bộ bọc](/tmp/claude-0/s/651939731145/scratchpad/rv1995c/sb/boc.py:74), chuỗi `gương lệch` quyết định thử tiếp. Đột biến đổi `gương lệch máy chủ: thiếu` thành `snapshot máy chủ: thiếu` đạt rc 0 qua `z01` và `n01`. Chạy `boc.nap(...).main` với đúng một lệch tạm, cùng máy chủ Git cục bộ, T đạt rc 0, có biên nhận sau hai fetch, còn đột biến dừng rc 3 sau một fetch, không có biên nhận. Cách tái hiện là `python3 -B review-r3/probe.py mutations`. Khi thông báo bị đổi, lịch Windows bỏ cả lượt dù lần hai đã có thể khớp.

Ở phép đo `pr --ap-dung`, T có rc 0 và fixture ghi POST/PATCH sau lần khớp thứ hai; đột biến rc 3 sau một vòng, không gọi GitHub giả. Kiểm gọi trực tiếp `dung_guong` với ba trường ở §85 chỉ chứng minh thân hàm không đọc cờ chế độ. `z01` không chạy đường làm thật hay theo packet. Đột biến tách ở chỗ `TienDo` gọi `dung_guong`, chọn một lần cho `--ap-dung`, vẫn xanh qua `z01`. Câu “đủ mọi tổ hợp” cũng cần thu hẹp cho đúng, vì các ô tiêm lỗi chỉ dùng kiểu đổi SHA. Các ô mất/thêm/đổi SHA không lỗi đã được đo riêng.

Vá theo lớp bằng cách giữ một phép đo tại mỗi chỗ dùng kết quả tiền đo. Kiểm thông báo hoặc mã lý do tại đường thật nhận thông báo, thêm cách gọi CLI có cờ đến điểm định tuyến, và kiểm thao tác bằng Git/REST giả cục bộ. Với giao thức chuỗi hiện tại, có thể dùng dạng sau ở hàng `may` lệch, rồi kiểm thêm cả bọc bằng ca lệch một lần:

```python
with contextlib.redirect_stderr(err):
    rc = m.main(argv)
bang(rc == 3 and "gương lệch máy chủ: thiếu" in err.getvalue(), "mất tín hiệu thử lại của bộ bọc")
```

Thêm đột biến đổi tín hiệu và đột biến chỉ sai ở cờ chế độ, yêu cầu chúng đỏ ở ca tương ứng. Đường làm thật trong fixture cần kiểm chưa ghi khi chưa khớp, và kiểm ghi sau lần khớp, với dịch vụ giả. Bản vá r3 hiện tại vẫn xử lý đúng ở các phản chứng này.

### F06 · P3 · `pham-vi-tham-quyen-xoa` · ngoai_pham_vi, pham_vi_e

§64 cần giới hạn mô tả so `head.sha` cho `pr` toàn kho. [`lenh_pr`](/tmp/claude-0/s/651939731145/scratchpad/rv1995c/sb/cay-T/ops/don_rac.py:455) dùng repo, tên nhánh thuộc packet và bằng chứng land ở nhánh `--packet`, rồi gọi đóng PR khác. Fixture `dung_land` tạo #12 có cùng tên đầu nhánh nhưng khác SHA so với gương, cho B/T khi khớp ngay đều ghi `se_lam`. Khi đổi nhánh trong lúc dựng gương và giữ SHA PR cũ, T đo lại cho tới khi gương đúng và vẫn ghi `se_lam`. Cách xét đã có trong B. Sửa đặc tả theo từng đường gọi, gồm cả chỗ không có CAS ở thao tác PATCH. Khi mô tả tag của lịch, nêu cùng các chốt tuổi/trần, tag đã có và tên tag trùng của `lenh_nhanh`; các chốt ấy làm câu “mọi nhánh ứng viên” thiếu điều kiện. Quyền của hai vai và phạm vi tệp đã được làm rõ ở r3.

### F07 · P2 · `phan-loai-cong-windows-sai` · M3/K6, §25 và §144–148

Câu “không dòng thêm nào chứa các chuỗi” sai trên chính nội dung đóng băng. [Ca mới](/tmp/claude-0/s/651939731145/scratchpad/rv1995c/sb/cay-T/ops/don_rac_test.py:1528) thêm `json.loads(bn.read_text(encoding="utf-8"))`. M3 bước 2 xét cả tệp kiểm thử Python. `python3 -B review-r3/static.py` in một dòng khớp và `M3 classify exact B..T required`. `python3 -B review-r3/k6.py` chạy nguyên thân K6 và trả rc 12 cả khi không có chứng cứ lẫn khi có comment chủ kho `windows: <H> not_required`; một bản ghi có ca đỏ cũng rc 12. Nếu làm theo §144–148, người thi công sẽ bỏ lượt đo bắt buộc trên Windows, xin sai loại chốt và gặp K6 đỏ ngay cả khi đã có dòng mà đặc tả yêu cầu.

Vá theo lớp bằng cách lấy kết quả từ bộ phân loại trên diff đóng băng trước khi viết mọi chỗ mô tả cổng. Với nội dung r3 hiện tại, đặt `windows: required` và ghi kế hoạch đo cặp B/T theo M3 cùng chứng cứ K6 đúng head. Sửa hàng thẩm quyền sang xử lý ca đỏ thuộc write set và quyền miễn hiện hành, gắn với H. Giữ Windows CI trong kế hoạch. Bằng chứng thật trên máy Windows hiện **KHÔNG ĐO ĐƯỢC**.

### Có sẵn ở B

Phép đối chứng đổi tag ở giữa fetch và `ls-remote --heads` cho B/T cùng rc 0 với heads khớp và tag lệch. Đổi head sau khi gương đã khớp rồi trả SHA PR cũ từ API cho B/T cùng `#5 se_lam` ở đường toàn kho. Xoá nhánh giữ CAS neo SHA, đóng PR dùng PATCH theo số. Đường `pr --packet` nói ở F06 đã có sẵn. Bộ bọc vẫn có hành vi lỗi REST của F22, giữ ở #1997. Dữ liệu refs/objects hỏng sâu từ kho mạng, thời điểm cập nhật GitHub thực khi chạy đồng thời, và các góc hệ tệp của hai máy Windows **KHÔNG ĐO ĐƯỢC** offline. Với các hướng đó, chỉ có thể mô tả: gửi lỗi ở giai đoạn Git phân tích ref hoặc mở object, hoặc làm GitHub trả head cũ sau phép đo, rồi so rc, số lần gọi và biên nhận B/T.

## ĐỐI CHIẾU G1–G3

| Mục | Mã T và bằng chứng |
|---|---|
| G1 · thứ tự, đúng chế độ, tối đa ba lần | [`dung_guong`](/tmp/claude-0/s/651939731145/scratchpad/rv1995c/sb/cay-T/ops/don_rac.py:136) luôn fetch có prune/force và đủ hai refspec, đọc `ls-remote --heads`, rồi đọc refs heads của gương. `nhanh` và `pr` khớp ở lần 1/2/3 lần lượt ra `FLR`, `FLRFLR`, `FLRFLRFLR`; trả gương ngay lần khớp. Không có lệnh chờ. `TienDo` dùng chung đầu vào CLI cho toàn kho và packet, chạy khô và làm thật. Đã đo ba đường packet chạy khô và `pr --ap-dung` với dịch vụ giả. |
| G1 · hết ngân sách | T cả `nhanh` và `pr` lệch cả ba trả rc 3, `gh=0`, không tạo biên nhận mới. Biểu thức `Dung(3, ...)` trong B/T giống nhau, với T lấy hai tập của lần đo cuối. |
| G2 · tập trọn và lỗi Git | Đẳng thức tập cặp `(tên, SHA)` kiểm cả hai chiều. Phép đổi SHA và xoá ref để lại trong gương đều khiến `pr` đo lại; sau khi gương khớp, PR trả SHA cũ ghi `khong_do_duoc` ở đường toàn kho. Cả ba lệnh dùng `git_ra`, ném `Dung(3)` ngay khi Git trả khác 0, không có lớp bắt để lặp. Probe lỗi fetch, ls-remote, đọc refs ở lần hai và đọc refs lần ba đều dừng trước GitHub. |
| G3 · trực tiếp | B/T `may` một lần dựng gương như nhau. Lệch ở lần đầu: `FLR`, rc 3, `gh=0`. Git đọc refs lỗi: cùng `FLR`, rc 3, `gh=0`. Gương khớp nhưng `gh` lỗi: cùng `FLR`, một lần gọi `gh`, rc 3, không REST, không biên nhận. |
| G3 · qua bọc | B/T cùng thành công ở lần khớp thứ hai hoặc ba. Lệch mãi: đúng ba fetch và ba `ls-remote`, rc 3; lỗi Git dừng ngay. Gương khớp rồi `gh` lỗi: cùng fallback REST, cùng rc với ba phản hồi giả gồm lỗi kết nối, thành công và body ngắn. Chữ R thừa cuối vết của ca thành công là lần đọc refs khác trong đường bọc sau khi dựng gương, không kèm fetch/ls-remote. |

## BẢNG SĂN

Các lệnh chạy từ gốc sandbox, đặt `TMPDIR=$PWD/review-r3/tmp` và `GIT_ALLOW_PROTOCOL=file` ở môi trường thử. Các đầu GitHub trong phép đo là fixture. Log nằm ở `review-r3/logs/`.

| Hướng | Lệnh | Output thật, trích |
|---|---|---|
| Đỏ trên B ở lệch thứ nhất | `DON_RAC_MA=$PWD/cay-kho/ops/don_rac.py python3 -B cay-T/ops/don_rac_test.py --mot-ca z01_guong_lech_thi_do_lai` | rc 3, `DO:z01_guong_lech_thi_do_lai:nhanh them lệch 1 hỏng '': rc=3, ('FLR', '')`. Cùng lệnh với mã T mặc định rc 0. |
| Khớp đúng lần thứ ba và hết ngân sách | `python3 -B review-r3/probe.py mirror` | `T pr settle-3 ... rc=0 bn=True trace=FLRFLRFLR heads=True gh=2`; `T pr permanent ... rc=3 bn=False trace=FLRFLRFLR heads=False gh=0`. |
| PR lịch khi mất ref hoặc đổi SHA | `python3 -B review-r3/probe.py mirror` | Cả `T pr remove` và `T pr move`: `rc=0 bn=True trace=FLRFLR heads=True`, `('pr', '#5', 'khong_do_duoc', None)`. |
| Cắt ngay khi Git hỏng giữa lượt | `python3 -B review-r3/probe.py mirror` | Lỗi F/L/R lần hai ra lần lượt `FLRF`, `FLRFL`, `FLRFLR`; lần ba ở R ra `FLRFLRFLR`. Cả bốn `rc=3 bn=False gh=0`. |
| Tầng Windows và fallback | `python3 -B review-r3/probe.py wrapper` | B+bọc và T+bọc `settle-2` cùng `rc=0 bn=True trace=FLRFLRR`; `permanent` cùng `rc=3 bn=False trace=FLRFLRFLR`; `rest-short` cùng `rc=IncompleteRead bn=False`. |
| Chốt công khai bằng thông báo | `python3 -B review-r3/probe.py mutations` | `MUT doi_thong_diep z01_guong_lech_thi_do_lai rc=0 SONG_SOT`; `doi_thong_diep+boc may settle-2 ... rc=3 bn=False trace=FLR`. |
| Chế độ áp dụng và tác động có điều kiện | `python3 -B review-r3/probe.py mutations` | `MUT dung_mot_lan_khi_apply ... rc=0 SONG_SOT`; T apply `rc=0 bn=True trace=FLRFLR`, fixture ghi `('repos/o/r/pulls/5', 'PATCH')`; đột biến dừng `rc=3 bn=False trace=FLR`, fixture không ghi. |
| Phân biệt PR hậu merge với lịch | `python3 -B review-r3/probe.py packet` | `T pr move packet=True ... rc=0 bn=True trace=FLRFLR heads=True ... ('pr', '#12', 'se_lam', None)`. B/T `pr settle-1 packet=True` cùng `#12 se_lam`. |
| Thời điểm đổi tag và sau khi khớp | `python3 -B review-r3/probe.py mirror` | B/T `pr settle-1` với đổi tag có `heads=True tag_match=False`; đổi head sau khớp có `heads=False` và `#5 se_lam`. Cả hai biến thể cùng rc 0 ở B/T. |
| A1 đúng, sai cây, sai mode | `bash review-r3/a1.sh` | `cmp A1 MATCH`; `A1 DAT d8e8d44782d09b025fba2e1077ede0abbbeb7dc2`; cây sai `A1 DO: T co cay 619385c4ae8cbfad6a5aeccbbbe76777c01b6c55`; mode sai `A1 DO: mode sai ... 100644` rồi `100755`. Các trường hợp này rc 0. |
| A4 thiếu biên nhận và lỗi từng lệnh | `python3 -B review-r3/a4.py` | Ca xanh `step_rc=0 receipts=['nhanh.json', 'pr.json'] outcome=DAT`; lỗi nhanh `step_rc=3 receipts=[]`; lỗi pr `step_rc=3 receipts=['nhanh.json']`; bỏ biên nhận PR dù rc 0 vẫn `outcome=DO`. |
| Windows và K6 | `python3 -B review-r3/static.py`; `python3 -B review-r3/k6.py` | `M3 changed lines with hits 1`; `M3 classify exact B..T required`; `M9 True`; `K6 owner_not_required` rồi thông báo `Windows required` và rc 12. |

## BẢNG ĐO

| Tiêu chí | Trạng thái và chứng cứ |
|---|---|
| A1 | **Đạt.** Khối đặc tả và `a1-1995.sh` byte giống nhau sau khi thay đúng bốn chỗ điền bằng `"$@"`. T đúng cho DAT, cây thêm tệp/sai mode/thiếu tệp cho DO. Bản vá sai băm trả rc 1, không in DAT/DO, đúng trạng thái đầu vào lỗi. Script gốc dùng `env -i`; shim `mktemp` trên PATH của phép đo chỉ đặt đường dẫn tạm trong sandbox. |
| A2 · ca, đối chứng và mảnh z | **Đạt theo đầu ra đã định.** `z01` chạy trực tiếp trong tiến trình của bộ test. B rc 3, đúng tiền tố stdout, phân biệt rc 4 và `HONG:`. Bốn tiến trình `python3 -B manh.py cay-T <i> 4 z` song song đều rc 0. Ca lần lượt 1/1, 0/0, 0/0, 0/0; đột biến 4/4, 5/5, 5/5, 5/5. Tổng 1/1 và 19/19. Đã đọc kết quả từng mảnh, vì `manh.py` không dùng exit status để báo đỏ từng mục. F05 ghi khoảng hở của phép nghiệm thu. |
| A2 · bộ đầy đủ | **Đạt trên cây dựng.** Sau khi ghi kết luận tạm, bốn tiến trình `python3 -B manh.py cay-T <i> 4` chạy song song. Mảnh 0 có (19/19 ca, 42/42 đột biến, 2/2 tự kiểm); mảnh 1 (19/19, 42/42, 1/1); mảnh 2 (19/19, 41/41, 2/2); mảnh 3 (19/19, 41/41, 2/2). Tổng **76/76, 166/166, 7/7**, mỗi mảnh rc 0, không có dòng `HONG`. |
| A2 · lint và kiểm tra diff | **Đạt.** Ruff 0.17.8 đúng ghim CI, `python3 -B -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py` cho `All checks passed!`, rc 0. `git -C cay-T diff --check HEAD^ HEAD` rc 0. `scripts/tl.py --selftest` không chạy theo yêu cầu lượt này. PR CI, connector, `human_audited` và lượt `full_mutant_audit` K7 trên H thực **KHÔNG ĐO ĐƯỢC**. M9 xác nhận K7 áp dụng. |
| A3 | **Đạt điều kiện CLI.** `python3 -B boc.py "$PWD/cay-T/ops/don_rac.py" may --help` in `usage: don_rac.py may`, rc 0. Đối chứng chức năng qua `boc.nap(...).main` nằm ở G3 và bảng săn. |
| A4 | **KHÔNG ĐO ĐƯỢC sau land.** Workflow checkout `github.sha`, chạy hai lệnh cùng bước `set -euo pipefail`, đưa thư mục `out/` lên artifact. Đường thử cục bộ trích khối ấy, thay remote/xác thực, đặt chế độ chạy khô và dùng fixture để thử điều kiện đỏ. Cả hai biên nhận cộng bước rc 0 mới cho DAT. Cần lượt lịch thật trên mã land để hoàn thành A4. |
| Kích thước | **Đạt.** `git diff --numstat` ra `13 12 ops/don_rac.py` và `86 1 ops/don_rac_test.py`. Tổng hai tệp, 99 dòng thêm. ADR-0053 hiện diện ở OID đã khai (rc 0), vắng ở cha thứ nhất (rc 128), OID trên first-parent của snapshot `origin/master`. Clone không shallow. Trần 6/450 và trần cũ 3/300 đều đủ. Độ mới của ref **KHÔNG ĐO ĐƯỢC** offline. |
| Phạm vi E4/E5 | Diff thực thi chỉ ở `dung_guong`, không sửa quyền hay điều kiện tác động sau tiền đo. D5.4 vẫn đòi gương khớp, D5.5 giữ CAS, D6/D7 quy định đường lịch, D1/D3/D4/D7 quy định hậu merge trong M7. D9 đặt xoá theo D5 và tạo tag D4 ngoài E4. Hành vi tag lịch rộng hơn đã có ở DON-RAC-C. Đọc lại đặc tả wp1793 r2 theo `spec_ref` trong lease snapshot, OID `663f9fd5538d9cbbf3831c0233b3cc27e567f869`, xác nhận lịch toàn kho đã dự kiến tạo tag trước khi giữ một số nhánh theo D5.3. Không có thay đổi thẩm quyền E5. |
| Việc cần chủ kho | QĐ2 cho tự đóng băng trong hướng Mission đã duyệt. Nội dung plan hiện hành của #1506 và tư cách packet trong plan **KHÔNG ĐO ĐƯỢC** offline, nên chưa xác minh được tiền đề §141. `granted_by` hiện chỉ nhận `ducthangho`; audit người là một đường K4 nếu dùng; duyệt merge M7 neo H. Miễn cổng cần comment chủ kho kèm mã cổng, neo và lý do. §144–148 về Windows vướng F07, cần theo đường `required`. Biên nhận cấp lease, audit, duyệt và miễn thật **KHÔNG ĐO ĐƯỢC**. |

## CHỐT WINDOWS

`windows: required` theo ADR-0060 M3, bước 2.

1. Bước 1 không khớp. Diff là hai tệp Python, ngoài làn lưu trữ.
2. Bước 2 khớp. `ops/don_rac_test.py:1528` thêm `encoding=`. Cổng phân loại ra `required` ngay với nguyên đặc tả đang khai `unknown`. Dừng tại bước 2.

M3 yêu cầu đo cặp B/T trên cùng máy Windows của chủ kho và kiểm riêng tập ca đỏ, cộng với Windows CI. K6 đọc biên nhận ứng viên đúng H theo yêu cầu của cổng hoặc miễn hợp lệ của chủ kho. Phép thử bọc trên Linux chỉ chứng minh tương đương số lần đo và đường gọi trong fixture. Báo cáo ASUS lưu trong kho ghi T `6b27f460…`, test `4a2c4523…` và ba ca w01–w03. Blob T r3 là `d9227af2…` và `4057cc68…`, nên báo cáo ấy không là chứng cứ cặp cho diff này. Máy Windows, CI và biên nhận thật **KHÔNG ĐO ĐƯỢC** trong lượt này.

Đối chứng bổ sung cho F01/F04: `python3 -B review-r3/probe.py issues` dùng thư mục cũ trong fixture. B/T trực tiếp rc 3 với 0 REST. B/T qua bọc ghi `thu_muc se_lam` khi REST giả trả số Issue khác và kiểu PR, và cùng ghi `giu/D8.dau` khi payload thiếu state. Đây là hành vi của bộ bọc đang dùng ở cả hai bản. `python3 -B review-r3/tag_cas.py` cho B/T cùng `('tag', 'luu-tru/x', 'se_lam', None)` rồi `('nhanh', 'x', 'giu', 'D5.3')`; ca CAS `h9_cas_va_loi_khac` chạy với từng mã đều rc 0.

Theo lịch sử lớp trong §153, lượt này là lần thứ năm của `nghiem-thu-khong-phu-tung-chot`. Kết quả dẫn đến dừng cứng theo ADR-0069 Q4.3 và hướng Q3.2, độc lập với trần revision. Lượt review chỉ xuất chứng cứ để phiên điều phối xử lý. Ghi sổ/biên nhận trên Issue, quyền thật và mốc từ xa **KHÔNG ĐO ĐƯỢC** trong sandbox này.

Kết luận M1 là `changes_requested`, với 0 P0, 0 P1, 2 P2 và 1 P3 mở. Cả hai checkout sạch ở lần đọc cuối.

Biên nhận `dac_ta-3.json` qua `kiem-verdict --truoc cay-kho/ops/specs/wp1995/review/verdict_lop/dac_ta-2.json dac_ta-3.json` với rc 0, in `kiem-verdict HỢP LỆ: wp1995 dac_ta-3 ket_luan=changes_requested`. Bản ở đường dẫn `ket-qua.json` do người gọi chỉ định trùng byte với biên nhận.
