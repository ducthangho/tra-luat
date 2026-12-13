VERDICT: request_changes · reviewed_sha: 9277180ad04c98657c7a945e0f599ebb8e21d87f

# Review mã lượt 2/4 — packet `dot-a-rang` r2 g2 (#1569), reviewer độc lập, chỉ đọc

`V` = `/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/rv2`. Mọi tệp reviewer tạo nằm dưới `V/out/`; tệp này là `V/out/VERDICT.md`.

Cách đo dùng suốt tệp: các script ở `V/out/kiem/` chép tệp test HEAD vào `V/out/tmp/<tên>/ops/`, áp phép thay (mỗi neo phải khớp đúng số lần khai), rồi chạy `python3 -B <bản sao> --mot-ca <ca>` với `TMPDIR` dưới `V/out/tmp/`. Bộ ba số `x/y/z` là rc của a135/a136/a137. Dòng trích là output thật; chỗ rút gọn ghi `…`, chỗ gộp nhiều dòng cùng dạng thành một có ghi `(gộp)`.

## 1. Kết luận

- Cả năm biểu hiện của lượt 1 (F1.1, F1.2, F1.3, F2.1, F2.2) đã đóng: phép đóng ghi trong bảng lớp lượt 1 chạy lại đều ra đúng kết quả đòi (mục 3). Lớp `vo-can-doi-thanh-tin-hieu-chot` đóng hẳn.
- Lớp `nghiem-thu-khong-co-lap-chot-dich` chưa đóng. Quét lại mọi mệnh đề của chốt mới thấy hai mắt xích còn gỡ được mà không ca nào đỏ: F1.4 (cặp `len(dac_ta) == 5` và `len(mien) == 5`) và F1.5 (điều kiện tên hàm `chr` trong bộ đọc literal). Cả hai mức P3, có từ `3db701f`, không do rework sinh ra; lượt 1 chưa quét tới.
- Không có finding P0, P1, P2. Trong mọi phép đo, hành vi của HEAD đúng; thứ thiếu là phản chứng cho hai mắt xích trên.
- Theo ADR-0060 M1, P3 mở phải đóng có bằng chứng hoặc được chủ kho miễn neo SHA. Reviewer không tự miễn, nên verdict là `request_changes`. Bản gợi ý `V/out/goi-y-r2.patch` (+5 −0, hai biến thể thêm vào a137) đã thử trên bản sao tạm và qua phép đóng (mục 5).
- Không hồi quy trong phần reviewer đo được (mục 7): Q1–Q4 đạt, bộ test đủ rc 0 với `84/84` và `247/247`, ba ID `GIET` vẫn `GIET` đúng lý do, 0 đột biến `GIET` ở base đổi hạng, bảng 30 ID cộng đúng 30, sáu nhóm mẫu `TUONG_DUONG` 0 lệch.
- M3 Windows: `required` (mục 9).

## 2. Đối tượng đã tự xác minh

| Mục | Kết quả đo |
|---|---|
| HEAD, tree, cha, ông | `9277180a…d87f`, tree `311b1aa8…`, cha `3db701f1…`, ông `5fbf6db9…`; clone đủ (`is-shallow-repository` = false), `core.abbrev` 7 |
| Diff | `git diff --numstat 5fbf6db...HEAD` = `132 3 ops/gate_output_doi_chieu_test.py`, một tệp; rework `3db701f..HEAD` +16 −6; `git diff --check` rc 0 |
| Băm | test `7f19881f…`, module `4507d4a9…` (bằng base, không sửa), đặc tả `6a91b6c2…`, tồn kho `b3496878…`, kho A `191225ca…`, kq base `1a0344c8…`, bộ quét `1b3e4a9e…` |
| Hiện vật executor | `sha256sum -c V/ra-executor.sha256`: 151/151 OK; patch executor trùng diff commit (135 dòng thêm bớt); bundle trỏ `9277180` |
| Manifest | `V/dau-vao/manifest.jsonl` có 927 dòng (đột biến sinh từ module), không phải 1062 như prompt ghi; 135 đột biến từ kho nằm ở `dau-head-rw1/tat_ca.jsonl` (băm `2e11a528…`, đúng `neo.manifest`). Không ảnh hưởng phép đo nào |
| Cây repo sau review | `git status --porcelain` rỗng. Mục ignored duy nhất `.claude/.packet_state/` do hook SessionStart của phiên tạo lúc 12:29:11Z, trước lệnh đầu tiên của reviewer |

## 3. Đối chiếu lượt 1

Nguồn: `V/dau-vao/VERDICT-luot1.md` (sha256 `53edc7f9…`, SHA được review `3db701f`). Lệnh: `python3 -B V/out/kiem/tn_dong_luot1.py`; log `V/out/kiem/tn_dong_luot1.log`.

| Biểu hiện | Nhãn | Phép đóng đã chạy trên bản sao HEAD | Kết quả |
|---|---|---|---|
| F1.1 nguồn AST không có phản chứng | ĐÃ VÁ THẬT | gỡ `set(mien)` khỏi chuỗi so; gỡ thêm cả `len(mien)` | a137 rc 3 `Q5-1: rc=0` ở cả hai |
| F1.2 hai mệnh đề của `_hang_doi_so_doc_lap` | ĐÃ VÁ THẬT | gỡ `== BO_DOI_SO_DAC_TA`; gỡ `len(gan) == 1` | a137 rc 3 `Q3-gan-lai: rc=0`; a137 rc 3 `Q3-hai-gan: rc=0` |
| F1.3 `doi_ca` không tự kiểm | ĐÃ VÁ THẬT | điều kiện khớp thành `if False:`; thêm gỡ neo (Z2 của lượt 1) | a137 rc 3 `Q: không lời gọi nào của bộ ('—', ()) được sửa` ở cả hai |
| F2.1 a138 bọc `G()` trong `except KeyError` | ĐÃ VÁ THẬT | module ném `KeyError` lúc nạp; đối chứng `g:kiem_v4:385:42` | a138 rc 4 `HONG`; đối chứng vẫn rc 3 |
| F2.2 `_hang_doi_so_doc_lap` nuốt `OSError`/`SyntaxError` | ĐÃ VÁ THẬT | đọc tệp vắng; nguồn không parse được | a135 rc 4 `FileNotFoundError`; a135 rc 4 `SyntaxError` |

```
[d0-nguyen] a135 · a136 · a137 · a138: rc=0 ''                      (gộp bốn dòng)
[f11-go-set-mien] ca=a137_… rc=3 'DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0'
[f11b-go-set-len-mien] ca=a137_… rc=3 'DO:a137_…:Q5-1: rc=0'
[f12a-go-so-runtime] ca=a137_… rc=3 'DO:a137_…:Q3-gan-lai: rc=0'
[f12b-go-len-gan] ca=a137_… rc=3 'DO:a137_…:Q3-hai-gan: rc=0'
[f13-doi-ca-khong-sua] ca=a137_… rc=3 "DO:a137_…:Q: không lời gọi nào của bộ ('—', ()) được sửa"
[f13b-doi-ca-khong-sua+go-neo] ca=a137_… rc=3 "DO:a137_…:Q: không lời gọi nào của bộ ('—', ()) được sửa"
[z0-go-neo] ca=a137_… rc=3 'DO:a137_…:Q1-1: rc=0'
[f21-nap-KeyError] ca=a138_… rc=4 "HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'nap module'"
[f21-g-kiem_v4-385-42] ca=a138_… rc=3 "DO:a138_…:L8v4 không được lỗi khoá trên đánh giá hợp lệ: ('bo_sinh~',)"
[f22-doc-tep-OSError] ca=a135_… rc=4 "HONG:a135_bo_sinh_dung_mien_dac_ta:FileNotFoundError: [Errno 2] …"
[f22b-parse-SyntaxError] ca=a135_… rc=4 "HONG:a135_…:SyntaxError: '(' was never closed (<unknown>, line 2854)"
```

Ở mỗi phép gỡ của F1.x, a135 và a136 vẫn rc 0, tức đúng a137 là ca bắt. Không bản vá nào sinh lỗi mới (mục 6).

Theo lớp: `vo-can-doi-thanh-tin-hieu-chot` ĐÃ VÁ THẬT. `nghiem-thu-khong-co-lap-chot-dich` có 3/3 biểu hiện cũ ĐÃ VÁ THẬT nhưng lớp chưa được ghi đóng vì còn F1.4 và F1.5 cùng cơ chế. Tỷ lệ đóng lớp của chuyển tiếp này là 1/2.

## 4. Bảng lớp (ADR-0060 M2)

| Slug lớp | Biểu hiện mở trên `9277180` | Mức cao nhất | Cách vá chung | Phép đóng |
|---|---|---|---|---|
| `nghiem-thu-khong-co-lap-chot-dich` (lịch sử #1539; lượt 1 F1.1–F1.3 đã đóng) | F1.4 cặp `len(dac_ta) == 5` / `len(mien) == 5` · F1.5 điều kiện `n.func.id == "chr"` của bộ đọc literal | P3 | Mỗi mắt xích thêm vào a137 một biến thể chỉ vi phạm đúng mắt xích ấy: hằng năm phần tử thô nhưng bốn bộ phân biệt, ba nguồn cùng theo; và hằng viết bằng lời gọi một hàm khác `chr` đọc nguồn đang kiểm | Trên bản sao ứng viên mới: gỡ cả `len(dac_ta)` lẫn `len(mien)` thì a137 phải rc 3 `DO:a137…`; gỡ `n.func.id == "chr"` thì a137 phải rc 3; bản nguyên 0/0/0; năm phép đóng của lượt 1 vẫn ra như mục 3 |
| `vo-can-doi-thanh-tin-hieu-chot` | 0 (ĐÃ VÁ THẬT) | — | — | — |
| `dot-bien-song-chua-phan-hang` | 0 (30/30 ID có đúng một trạng thái) | — | — | — |
| `lap-luan-ke-thua-chua-doc-lai` | 0 trong sáu nhóm mẫu (mục 8) | — | — | — |
| `vo-can-xep-tuong-duong` | 0 (ID `VO_CAN` là `GIET`) | — | — | — |

Lớp mở: 1. Biểu hiện mở: 2. Không có slug mới.

## 5. Finding và bằng chứng chạy được

**Thước quét.** Một mệnh đề của chốt đích là mắt xích cần phản chứng khi có một trạng thái của các nguồn được canh (hằng đặc tả, `BO_SINH_MONG`, lời gọi trong các ca) mà đặc tả đòi ca đích đỏ, và mệnh đề ấy là lý do duy nhất khiến a135 đỏ ở trạng thái đó. Mắt xích là biểu hiện khi gỡ nó mà không ca nào đỏ. Hai mệnh đề suy ra nhau tính là một mắt xích, đúng như lượt 1 đã xử cặp `goi`/`mong`. Thước này cho ra đúng hai biểu hiện dưới đây; các mệnh đề còn lại ở mục 6.

### F1.4 — mắt xích "đúng năm bộ phân biệt" không có phản chứng (P3)

Chốt cuối của `kiem_bo_sinh` (dòng 1224–1225) có `len(BO_DOI_SO_DAC_TA) == len(dac_ta) == 5` và `len(goi) == len(mong) == len(mien) == 5`. Gỡ riêng `len(dac_ta)` hoặc riêng `len(mien)` là tương đương logic (mệnh đề kia cùng `set(mien) == dac_ta` suy ra nó). Gỡ cả hai thì không còn tương đương, và không ca nào đỏ:

```
$ python3 -B V/out/kiem/tn_quet_lop.py
   => s03-bo-len-dac_ta: rc a135/a136/a137 = 0/0/0   KHÔNG CA NÀO ĐỎ
   => s04-bo-len-mien: rc a135/a136/a137 = 0/0/0   KHÔNG CA NÀO ĐỎ
   => s05-bo-len-dac_ta+len-mien: rc a135/a136/a137 = 0/0/0   KHÔNG CA NÀO ĐỎ
```

Trạng thái phân biệt (B7): hằng đặc tả có bộ 5 bị thay bằng bản sao bộ 2 (năm phần tử thô, bốn bộ phân biệt), `BO_SINH_MONG` và lời gọi trong ca cùng theo. Đặc tả §2.1 đòi "đúng năm phần tử", nên a135 phải đỏ:

```
$ python3 -B V/out/kiem/tn_r401.py
[B7 × chot-nguyen] a135 rc=3 "DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: đã kiểm [('', ()), ('', ('Cs',)), ('', ('Cs',)), …"
[B7 × go-len-dac_ta] a135 rc=3 …
[B7 × go-len-mien] a135 rc=3 …
[B7 × go-ca-hai] a135 rc=0 ''
```

Đây là mất cô lập so với base. Ở base, `len(mien) == 5` có phản chứng riêng là biến thể `ca dung sau bo` của a136; ở HEAD neo `== dac_ta` bắt biến thể ấy trước, nên nó không còn chứng minh phép đếm:

```
$ python3 -B V/out/kiem/tn_base_len_mien.py
[base-go-len-mien] ca=a136_… rc=3 'DO:a136_a135_do_khi_bo_sinh_lech_mien:BO_SINH_MONG ca dung sau bo: rc=0'
$ python3 -B V/out/kiem/tn_nguyen_tu.py        # mệnh đề nào sai ở từng biến thể, đo trên HEAD
a136/ca dung sau bo          sai=['len_goi', 'len_mong', 'len_mien', 'set_goi', 'set_mong', 'set_mien']
```

Chú thích ở dòng 1270 (`⇒ chỉ chốt "đúng năm bộ" bắt`) vì thế không còn đúng ở HEAD. Bảng kiểm kê của executor có liệt kê đường này (`rework1-lop.md`, A10: "Không tuyên bố là chốt độc lập") nhưng không đo, và lập luận "tập bằng hằng năm phần tử thì độ dài bắt buộc là năm" giả định đúng điều mệnh đề đang kiểm.

Lý do xếp P3 chứ không P2, cùng lập luận với F1.1 của lượt 1: tại HEAD trạng thái B7 làm ca đích đỏ, và sau khi gỡ cặp mệnh đề thì a136 vẫn đỏ bằng chốt riêng ở dòng 1244:

```
$ python3 -B V/out/kiem/tn_bo_sung.py
[B7 trên đĩa × go-cap-len-dac_ta+len-mien] ca=a135_… rc=0 ''
[B7 trên đĩa × go-cap-len-dac_ta+len-mien] ca=a136_… rc=3 "DO:a136_…:các ca phải dùng đúng năm bộ đối số: […"
```

### F1.5 — điều kiện tên hàm `chr` của bộ đọc literal không có phản chứng (P3)

`gia_tri` trong `_hang_doi_so_doc_lap` chỉ nhận lời gọi khi `n.func.id == "chr"` (dòng 1172). Gỡ điều kiện ấy thì không ca nào đỏ: ba biến thể Q3 của a137 vẫn bị từ chối, nhưng bởi điều kiện khác (đối số không phải `Constant`).

```
$ python3 -B V/out/kiem/tn_bo_doc.py
   => g4b-bo-ten-chr: rc a135/a136/a137 = 0/0/0   KHÔNG CA NÀO ĐỎ
```

Trạng thái phân biệt (B8): hằng viết `((_lay(0x2014), ()), …)` với `def _lay(n): return BO_SINH_MONG[0][0]`. Đây là "hằng dựng lại từ `BO_SINH_MONG`" của Q3, nên a135 phải đỏ:

```
[B8 khong-lech × chot-nguyen] a135 rc=3 "DO:a135_…:miền đối số lệch đặc tả: …"          (cùng lệnh tn_bo_doc.py)
[B8 khong-lech × go-ten-chr] a135 rc=0 ''
[B8 co-lech-bo-1 × go-ten-chr] a135 rc=3 "DO:a135_…:miền đối số lệch đặc tả: …"
```

Biểu hiện này yếu hơn F1.4: bản đã gỡ vẫn đỏ khi có lệch (dòng cuối), vì phép so runtime còn đó. Thứ thiếu chỉ là phản chứng cho chữ "chỉ `chr(số)`" trong docstring và Q3. Reviewer vẫn tính vì lượt 1 đã tính `len(gan) == 1` theo cùng chuẩn, và vì M2 đòi báo hết biểu hiện cùng lớp trong một lượt.

### Bản gợi ý và phép đóng trên bản gợi ý

`V/out/goi-y-r2.patch` thêm vào a137 biến thể `Q7-trung-bo` (trạng thái B7) và `Q3-ham-la` (trạng thái B8). Nhãn: chưa chạy trên cây thật; executor tự áp, tự đo, tự chịu trách nhiệm commit. Chưa chạy bộ test đủ và luật 9 trên bản gợi ý.

```
$ python3 -B V/out/kiem/tn_goi_y.py
numstat bản gợi ý: 5 thêm / 0 bớt
   => [gợi ý | gy-nguyen] rc a135/a136/a137 = 0/0/0
[gy-go-len-dac_ta+len-mien] ca=a137_… rc=3 'DO:a137_danh_tinh_doi_so_neo_dac_ta:Q7-trung-bo: rc=0'
[gy-go-ten-chr] ca=a137_… rc=3 'DO:a137_…:Q3-ham-la: rc=0'
[gy-go-set-mien] ca=a137_… rc=3 'DO:a137_…:Q5-1: rc=0'
[gy-go-len-tho] ca=a137_… rc=3 'DO:a137_…:Q6-lap-dac-ta: rc=0'
[gy-go-so-runtime] ca=a137_… rc=3 'DO:a137_…:Q3-gan-lai: rc=0'
   => [gợi ý | gy-go-len-dac_ta] rc a135/a136/a137 = 0/0/0      # gỡ riêng một vế vẫn xanh là đúng: tương đương logic
   => [gợi ý | gy-go-len-mien] rc a135/a136/a137 = 0/0/0
```

Trên bản gợi ý, a137 chạy 6,2 giây (bằng HEAD trong sai số đo) và ruff `--select F` rc 0.

## 6. Quét lại theo lớp: đã đo, không tính là biểu hiện

### Lớp `nghiem-thu-khong-co-lap-chot-dich`

**Biến thể nào đỏ vì mệnh đề nào** (`tn_nguyen_tu.py` gắn lệnh in vào bản sao, logic chốt giữ nguyên). a137 có 19 biến thể, cả 19 ra đúng kỳ vọng; không biến thể nào đỏ vì giàn:

| Biến thể | Mệnh đề sai, đo được |
|---|---|
| Q4 | không; rc 0 |
| Q1-1…Q1-5 | `set(goi)`, `set(mong)`, `set(mien)` cùng khác `dac_ta` |
| Q5-1…Q5-5 (mới) | chỉ `set(mien)` |
| Q3-gan-lai (mới) | chỉ `_hang_doi_so_doc_lap`: một phép gán, literal khác runtime |
| Q3-hai-gan (mới) | chỉ `_hang_doi_so_doc_lap`: hai phép gán, literal bằng runtime |
| Q6-lap-dac-ta (mới) | chỉ `len(BO_DOI_SO_DAC_TA)` |
| Q3-MONG, Q3-AST, Q3-goi | chỉ `_hang_doi_so_doc_lap`: bộ đọc từ chối bằng `ValueError` |
| Q2-bo, Q2-them | cả ba `len` của nguồn và cả ba `set` |
| a136 `bo 5 thanh ban sao bo 2` · `thua ban sao bo 1` | `set(goi)`, `set(mong)` · `len(goi)`, `len(mong)` |

**Gỡ từng mệnh đề** (`tn_quet_lop.py`, `tn_bo_sung.py`, `tn_bo_doc.py`):

| Gỡ khỏi chốt | rc a135/a136/a137 | Nhận định |
|---|---|---|
| `_hang_doi_so_doc_lap()` · `len(BO_DOI_SO_DAC_TA)` · `set(mien)` · neo `== dac_ta` | 0/0/3 mỗi phép | có phản chứng |
| `len(goi)` riêng · `len(mong)` riêng · `set(goi)` riêng · `set(mong)` riêng | 0/0/0 mỗi phép | cặp suy ra nhau |
| cả `len(goi)` và `len(mong)` · cả `set(goi)` và `set(mong)` | 0/3/0 mỗi phép | cặp có phản chứng ở a136 |
| trọn vế `goi` · trọn vế `mong` | 0/0/0 mỗi phép | xem đoạn dưới |
| bộ đọc: nhánh từ chối đổi thành đánh giá động | 0/0/3 `Q3-MONG: rc=0` | có phản chứng |
| bộ đọc: `isinstance(n.op, ast.Add)` · `not n.keywords` · `type(…) is int` | 0/0/0 mỗi phép | không tính: toán hạng vẫn phải là literal, reviewer không dựng được trạng thái nguồn nào đổi từ đỏ sang xanh |

**Vế `goi` so với vế `mong`.** Hai vế chỉ khác nhau khi chính vòng lặp của `kiem_bo_sinh` bị sửa, tức sửa mã của chốt chứ không phải nguồn được canh. Khi ấy a136 vẫn đỏ nhờ năm bộ sinh giả "chỉ sai ở bộ k":

```
[c1-cat-vong | chot-nguyen] a135 rc=3 · a136 rc=3                                          (gộp)
[c2-cat-vong | da-go-ve-goi] a135 rc=0 · a136 rc=3 'DO:a136_…:bộ sinh chi sai o bo 3: rc=0'   (gộp)
```

Reviewer giữ cách xếp của lượt 1 (dư thừa theo cặp). Chủ kho nên biết ranh giới này: nếu coi "cắt vòng lặp" là trạng thái trong phạm vi (docstring R3-01 của `_mien_doi_so` có nhắc), thì đây là biểu hiện thứ ba, đóng bằng một biến thể sửa vòng lặp.

**Đường thứ ba cho Q3: che tên `chr`.** Literal giữ nguyên, không gán lại, nhưng module định nghĩa một hàm `chr` đọc `BO_SINH_MONG`. a135 bị qua mặt, song a137 tự bắt vì Q1 không còn đỏ:

```
$ python3 -B V/out/kiem/tn_che_chr.py
[c1-che-chr-khong-lech] a135 rc=0 · a136 rc=0 · a137 rc=3 'DO:a137_danh_tinh_doi_so_neo_dac_ta:Q1-1: rc=0'   (gộp)
```

**So `bo_loai` theo tập.** Lời gọi bộ 2 viết lặp `('Cs', 'Cs')`: HEAD rc 0; bỏ `set(` trong `_mien_doi_so` thì rc 3. Phép chuẩn hoá có tác dụng nhưng bộ test không có biến thể dương cho nó. Không tính: đây không phải chốt, chiều hỏng là đỏ giả, và §3 không đòi.

**Chín dạng dựng lại hằng ngoài bộ** (tại chỗ, `AnnAssign`, walrus, biến vòng `for`, `globals()`, `setattr`, phép gán thứ hai, gán trong hàm, literal chứa tên): đều rc 3 khi có lệch (`tn_r401.log`).

### Lớp `vo-can-doi-thanh-tin-hieu-chot`

Diff chỉ còn hai `try/except`. Lệnh: `python3 -B V/out/kiem/tn_vo_can.py`.

| Chỗ tiêm lỗi vô can | Kết quả | Nhận định |
|---|---|---|
| `_hang_doi_so_doc_lap`, ngoài `try`: nguồn có NUL · giải mã ASCII · `ast.parse(None)` · `AttributeError` khi duyệt cây | a135 rc 4 ở cả bốn | đúng |
| `_hang_doi_so_doc_lap`, trong `try`: `KeyError` · `IndexError` | a135 rc 4 | đúng |
| như trên với `ValueError` tiêm vào đầu `gia_tri` | a135 rc 3 | không tính: trong vùng `try` chỉ còn phép đánh giá literal, và `ValueError`/`TypeError` thật ở đó chỉ phát sinh khi literal không hợp lệ, tức đúng tính chất đang đo |
| a138: `KeyError` khi dựng fixture · `TypeError` trong `kiem_v4` | a138 rc 4 | đúng |
| a138: `KeyError` ở hàm con `loi_khai` của `kiem_v4` | a138 rc 3; `wx02`, `w12`, `a201` rc 4 | thiết kế lượt 1 đã chấp nhận; trên kq rework nhánh này cấp `GIET` cho đúng một ID là `g:kiem_v4:385:42` |
| a138: `KeyError` trong `_kiem_tep` | a138 rc 3, `wc01_passed` cũng rc 3 | hợp đồng của module (`kiem_tep` đổi ngoại lệ thành `not_measured`), có từ trước |
| lượt a135 lồng bên trong chết rc 4 | a136 rc 3 và a137 rc 3 | không tính: ca kiểm chứng đòi đúng `(3, DO:a135…)`; a136 ở base cùng dạng; không đột biến module nào chạm được đường này (a137 có mặt trong `giet`/`hong` của 0/1062 ID) |

### Lớp mới do rework

Không thấy. Tám biến thể mới đỏ đúng mệnh đề định đo; `doi_ca` nay đòi `da_sua > 0`, và bộ lọc tên của nó là phủ định đúng của điều kiện trong `_mien_doi_so` (cùng ba vế); không `try/except` mới.

## 7. Không hồi quy

- **Q1–Q4, dựng độc lập với a137.** `tn_r401.py` sửa bản sao trên đĩa theo vị trí AST rồi chạy `--mot-ca a135`: `HEAD: 25/25 biến thể đúng kỳ vọng`. Trong đó 23 biến thể kỳ vọng đỏ (năm Q1 đổi `cam`, một Q1 đổi `bo_loai`, hai Q2, mười lăm dạng Q3) và hai biến thể kỳ vọng xanh (Q4, và dạng giữ literal rồi gán lại bằng `globals()` mà không lệch). Trên base `5fbf6db`, sáu biến thể Q1 rc 0 (lỗ R4-01 có thật) và hai biến thể Q2 rc 3.
- **Bộ test đủ**, một lượt trên HEAD: rc 0, 446 giây, stderr rỗng.

```
MOC_GATE_OUTPUT: passed (11/11 job co dau hieu duong)
WAVE C: ID 14 · CA 14/14 · DOT BIEN 15/15
TONG: DAT
CA: 84/84 dat
DOT BIEN: 247/247 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

- **Luật 9, so kq base với kq rework** (`doi_chieu_kq.py`): cùng 1062 ID, cùng thứ tự, băm nguồn đột biến khớp 1062/1062. Chuyển hạng: `GIET→GIET` 1032, `SONG→GIET` 2, `VO_CAN→GIET` 1, `SONG→SONG` 27. Số `GIET` ở base đổi hạng khác: 0.
- **Bộ quét ghim, một lượt, 5 ID** (ba ID `GIET` và hai ID mẫu):

```
$ PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay V/out/manifest-con-5.jsonl ops/gate_output_doi_chieu_test.py --goc ops/gate_output_doi_chieu.py --ra V/out/kq-con-5.jsonl
SONG j1:chon_provenance:160:77
SONG j1:kiem_mien:340:25
TONG 5 · GIET 3 · SONG_SACH 2 · CHI_LOI_VO_CAN 0 · LOI_CHAY 0
TAP_CON neo={… "test": "7f19881f…" …}          # rc 0, 314 giây, baseline SONG 98/98 ca
```

| ID | Hạng base | HEAD | Tín hiệu, trùng kq executor từng ký tự |
|---|---|---|---|
| `g:kiem_v4:385:42` | VO_CAN | GIET bởi a138 | `L8v4 không được lỗi khoá trên đánh giá hợp lệ: ('bo_sinh~',)` |
| `h2:BO_SINH_V4_PHU` | SONG | GIET bởi a138 | `phụ thuộc '~them~': mong ('not_measured', ['v4_phu_thuoc_la']), được ('passed', [])` |
| `k3:_kiem_tep:203:75` | SONG | GIET bởi a138 | `phụ thuộc 'prefixc1345d98…': mong ('not_measured', …), được ('passed', [])` |

- **Bảng 30 ID** (`bang_30.log`): 30 dòng, trùng tập và thứ tự tồn kho; cột hạng base khớp kq base 30/30, cột hạng máy khớp kq rework 30/30; `GIET` 3 + `TUONG_DUONG` 27 + chờ quyết định 0 = 30; ID `VO_CAN` duy nhất là `GIET`.
- **a138** là ca giết đầu tiên của 36 ID (ở base: `wc01` 16, `w12` 12, `wc06` 3, `wc02` 1, `wx02` 1, hai `SONG`, một `VO_CAN`). a137 không giết ID nào, đúng vai.

## 8. Mẫu `TUONG_DUONG` đã kiểm

Hạt giống `1569002`, cố định trước khi đo (`chon_mau.py`). Quần thể: 27 ID trừ 10 ID lượt 1 đã kiểm, trừ tiếp 3 ID cùng băm nguồn với một ID lượt 1 (`j1:_la_so:96:11`, `kho:identity_154_11`, `kho:identity_271_11`). Còn 14 ID, gom theo băm nguồn thành 10 đột biến phân biệt; `random.Random(1569002).sample(nhóm, 6)`.

Phép so (`vi_sai.py`): nạp module gốc và bản đột biến (`src` của manifest) trong bộ nhớ, so giá trị trả, ngoại lệ, stdout, stderr trên 8771 phép mỗi bản: 85 tệp đánh giá thật, 186 hồ sơ land thật, 16 thư mục tổng hợp (v4, v3, thiếu provenance, tám dạng symlink), lưới `kiem_mien` 7 lời khai × 25 giá trị `head`, 7429 chuỗi cho `token`, và CLI.

| Nhóm mẫu | Caller đã đọc lại trên module r2 | Số lệch | Đầu vào phân biệt |
|---|---|---|---|
| `h2:TOKEN` | `TOKEN` chỉ được đọc trong `token()` (dòng 271); `land_evidence_nguon` và `packet_loop` không đọc hằng này | 0/8771, gồm vét cạn bảng chữ `~them_ -:` tới dài 4 | chỉ khi đọc thẳng hằng: `'~them~' in TOKEN` |
| `j1:_kiem_tep:185:7`, `kho:identity_126_7` | `_kiem_tep` chỉ qua `kiem_tep` (CLI, `kiem_ho_so`, D2b dòng 4082); `d` là `None` hoặc dict của `doc_danh_gia` | 0/8771; nhánh `d` là `None` có được đi qua | không tìm được |
| `j1:_kiem_tep:190:7`, `kho:identity_131_7` | `y` là `None` hoặc dict đã qua `isinstance(y, dict)` | 0/8771; 10 phép đi nhánh `y` là `None` | không tìm được |
| `j1:chon_provenance:160:77` | lambda chỉ đi vào `symlink_hop_le`; `_tep_trong` trả `Path` hoặc `None` | 0/8771; 6 phép ra lý do `symlink`; bộ quét ghim: `SONG`, 98/98 ca | không tìm được |
| `j1:kiem_mien:340:25`, `kho:identity_262_25` | `kiem_ho_so` truyền `None`; D2b truyền `merge_commit` sau khi `cmd_kiem_dong_wp` đã đòi `type(v) is str` và `SHA_RE` (`_d2b` chỉ chạy khi `not sai`, dòng 4104–4128) | 0/8771; 75 phép tới dòng 340; bộ quét ghim: `SONG` | chỉ với đối tượng ghi đè `__ne__`: `head = unittest.mock.ANY` cho `[]` so với `['sha']`; không caller thực nào truyền kiểu ấy |
| `j1:kiem_v4:384:51` | `kiem_v4` do L8 gọi (`land_evidence_nguon.py` dòng 490); `p` là `Path` hoặc `None` | 0/8771; 348 phép `kiem_v4` | không tìm được |

Bốn nhóm ngoài mẫu (`h2:PHI_LOI_KHAI`, `j1:doc_danh_gia:83:43`, `j1:kiem_ho_so:363:19` cùng `kho:identity_285_19`, `kho:r11_consumer_ascii_conclusion`) cũng 0 lệch. Đối chứng: gốc so gốc 0/8771; `g:kiem_v4:385:42` 127 lệch; `h2:BO_SINH_V4_PHU` 12 lệch; `k3:_kiem_tep:203:75` 12 lệch.

Kết luận cho cả sáu nhóm: `TUONG_DUONG` trong khung "caller thực của kho", khớp lập luận của bảng executor. Số dòng và caller trong bảng đúng với module r2.

## 9. §4 Không đổi và phân loại M3 Windows

- Module không sửa (băm bằng base). 88 hàm `@ca` của base còn đủ, đúng thứ tự; thêm `a137_…` và `a138_…`, không trùng tiền tố.
- Stdout lượt chạy của reviewer khớp mẫu consumer `MOI` trong `.claude/dev/ci_dang_ky_test.py` (nhóm bắt được: `84`, `84`, `247`).
- Ruff 0.15.15 `--select F --no-cache`: rc 0 ở cả HEAD và base.

**M3: `required`.** Bước 1 không khớp (không thuộc làn lưu trữ). Bước 2 khớp: diff thêm ba dòng chứa `encoding=` trong tệp `*.py`, ở dòng 1177 (`_hang_doi_so_doc_lap`, cũng là dòng rework chạm), 1284 (đầu a137) và 1372 (`prov.write_text(…)` của a138). Khi chạy Windows nên nhìn riêng a137: sau rework nó nạp lại nguồn 19 lần (lượt 1 là 11), mỗi lần tạo một thư mục `godc_tam_*` và vá `Path.read_text` ở mức lớp.

## 10. Không đo được, không tự đo, sai sót của reviewer

- KHÔNG ĐO ĐƯỢC: hành vi Windows của ca mới (không có máy Windows trong lượt này).
- Không tự đo, chỉ đối chiếu hiện vật: bộ test B (`44/44`, `145/145`), `land_evidence_nguon.py --root .` (`TỔNG: ĐẠT`), selftest (executor ghi `not_run` trên bytes mới), luật 9 đủ 1062 trên HEAD (reviewer chỉ chạy 5 ID).
- Thời gian: đặc tả §4 đòi ba cặp base/head; trên bytes rework executor đo một cặp (+24,6 giây) và ghi thẩm quyền là prompt của điều phối. Reviewer không đo cặp nào; chỉ có số đo cơ chế: a137 6,2 giây, a138 0,1 giây, cả hai vắng ở base.
- Số lượt đã dùng: bộ test đủ 1/2, bộ quét 1 lượt 5 ID.
- Sai sót của reviewer, đã sửa hoặc đã loại: script đối chiếu bảng 30 ID lần đầu vỡ vì so với một bảng nháp bốn cột (log hiện tại là bản chạy lại); phép "che `chr` kèm lệch" hỏng vì hàm che làm vỡ chính bộ sinh, nên không dùng làm bằng chứng; phép tiêm NUL dự đoán `ValueError` nhưng Python 3.13 ném `SyntaxError`, kết quả vẫn rc 4.
- Thư mục tạm: mọi lượt của reviewer đặt `TMPDIR` dưới `V/out/tmp/`. Các mục `godc_tam_*`, `quet_db_*` mới trong `/tmp` thuộc một tiến trình `quet_dot_bien.py do` khác đang chạy (cwd `…/r1569/do/sau2`, `TMPDIR=/tmp`), không phải của reviewer.

## 11. Chỉ mục bằng chứng (dưới `V/out/`)

| Tệp | Nội dung |
|---|---|
| `kiem/thi_nghiem.py` | giàn chép, thay, chạy |
| `kiem/tn_dong_luot1.{py,log}` | phép đóng F1.1–F2.2 |
| `kiem/tn_nguyen_tu.{py,log}` | mệnh đề sai ở từng biến thể của a137 và a136 |
| `kiem/tn_quet_lop.{py,log}`, `kiem/tn_bo_sung.{py,log}`, `kiem/tn_bo_doc.{py,log}`, `kiem/tn_base_len_mien.{py,log}` | gỡ từng mệnh đề; B7 trên đĩa; cắt vòng lặp; bộ đọc literal và B8; đối chiếu base |
| `kiem/tn_r401.{py,log}`, `kiem/tn_r401_lib.py` | Q1–Q4 độc lập trên HEAD và base; B7 |
| `kiem/tn_vo_can.{py,log}`, `kiem/tn_che_chr.{py,log}` | tiêm lỗi vô can; che `chr`; so theo tập |
| `goi-y-r2.patch`, `kiem/tn_goi_y.{py,log}` | bản gợi ý và phép đóng |
| `full-A-run1.{stdout,stderr,rc,giay}` | bộ test đủ trên HEAD |
| `manifest-con-5.jsonl`, `kq-con-5.jsonl`, `quet-con-5.{stdout,stderr,rc,giay}` | bộ quét ghim trên 5 ID |
| `kiem/doi_chieu_kq.{py,log}`, `kiem/bang_30.log` | kq base so rework; bảng 30 ID |
| `kiem/chon_mau.{py,log}`, `kiem/mau.json`, `kiem/trich_mau.log`, `kiem/vi_sai.{py,log}` | mẫu, diff từng đột biến, so vi sai |

KET_LUAN: request_changes
