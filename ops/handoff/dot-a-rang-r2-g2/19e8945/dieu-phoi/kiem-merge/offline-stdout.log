VERDICT: approve · reviewed_sha: 19e8945af39dd76c15d8f90ef898fd5ba3559fb0

# Review mã lượt 3/4 — packet `dot-a-rang` r2 g2 (#1569), reviewer độc lập, chỉ đọc

`V` = `/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/rv3`. Mọi tệp reviewer tạo nằm dưới `V/out/`; tệp này là `V/out/VERDICT.md`.

Cách đo dùng suốt tệp: script ở `V/out/kiem/` chép tệp test HEAD vào `V/out/tmp/<tên>/ops/`, áp phép thay văn bản (mỗi neo phải khớp đúng số lần khai), rồi chạy `python3 -B <bản sao> --mot-ca <ca>` với `TMPDIR` dưới `V/out/tmp/`. Bộ ba `x/y/z` là rc của a135/a136/a137. Dòng trích là output thật; `…` là chỗ rút gọn, `(gộp)` là nhiều dòng cùng dạng gộp làm một.

## 1. Kết luận

- Bảy biểu hiện của hai lượt trước (F1.1–F1.5, F2.1, F2.2) đều đã đóng: từng phép đóng ghi trong bảng lớp của lượt 1 và lượt 2 chạy lại trên bản sao HEAD ra đúng kết quả đòi (mục 3).
- Quét lại theo lớp bằng thước của lượt 2 trên toàn bộ mã mới, gồm phần rework 1 và rework 2: không mắt xích nào của chốt đích còn thiếu phản chứng, không `try/except` nào đổi lỗi vô can thành tín hiệu chốt ngoài các đường hai lượt trước đã chấp nhận, rework 2 không sinh lớp mới (mục 5, 7). Không có finding mới ở mức nào.
- Không hồi quy trong phần reviewer đo được (mục 8): Q1–Q4 đạt 21/21 khi dựng độc lập với a137; bộ test đủ rc 0 với `84/84` và `247/247`; ba ID `GIET` vẫn `GIET` đúng lý do; 0 đột biến `GIET` ở base đổi hạng; bảng 30 ID cộng đúng 30; 8 ID mẫu `TUONG_DUONG` 0 lệch.
- M3 Windows: `required` (mục 10).
- Hai điều chủ kho nên đọc trước khi duyệt. Một: mục 6 liệt kê các ranh giới reviewer đã đo nhưng không tính là biểu hiện, kèm lý do và điều kiện để chúng thành biểu hiện nếu chủ kho đọc đặc tả rộng hơn. Hai: verdict này không thay gate trên đúng SHA; gói giao cho reviewer không có kết quả selftest trên bytes rework 2 và reviewer không được phép chạy nó (mục 11).

## 2. Đối tượng đã tự xác minh

| Mục | Kết quả đo |
|---|---|
| HEAD, tree, cha | `19e8945a…59fb0`, tree `c507cc7a…`, cha `9277180a…`; chuỗi `5fbf6db` → `3db701f` → `9277180` → HEAD; clone đủ (`is-shallow-repository` = false), `core.abbrev` 7 |
| Diff | `git diff --numstat 5fbf6db...HEAD` = `138 4 ops/gate_output_doi_chieu_test.py`, một tệp, dưới trần 300; rework 2 (`9277180..HEAD`) +6 −1; `git diff --check` rc 0 |
| Băm | test `5eea54e3…`, module `4507d4a9…` (bằng base, không sửa), đặc tả `6a91b6c2…`, tồn kho `b3496878…`, kho A `191225ca…`, kq base `1a0344c8…`, bộ quét `1b3e4a9e…` |
| Manifest | `manifest.jsonl` 927 dòng; `tat_ca-rw2.jsonl` (băm `2e11a528…`, đúng `neo.manifest` của kq) 1128 dòng: 1062 có `src`, 66 `KHONG_AP_DUNG`; `src` khớp `sha256` 1062/1062 |
| Hiện vật executor | `sha256sum -c V/ra-executor.sha256`: 198/198 OK ở đầu và cuối lượt; bundle `dot-a-rang-19e8945.bundle` trỏ `19e8945` |
| `hint_provenance` | `handoff.yaml` khai cho cả hai rework (`review1/goi-y-r1.patch`, `review2/goi-y-r2.patch`, `da_tai_dan_xuat: true`). Diff rework 2 trùng mã với gợi ý lượt 2, khác lời hai chú thích và thêm một dòng sửa chú thích ở a136 |
| Cây repo sau review | `git status --porcelain` rỗng; mục ignored duy nhất `.claude/.packet_state/` do hook đầu phiên tạo lúc 15:50:23, trước lệnh đầu tiên của reviewer; 0 tệp `.pyc` mới |

## 3. Đối chiếu lượt trước

Nguồn: `V/dau-vao/VERDICT-luot1.md` (sha256 `53edc7f9…`, SHA `3db701f`) và `V/dau-vao/VERDICT-luot2.md` (sha256 `40c3daf3…`, SHA `9277180`). Lệnh: `python3 -B V/out/kiem/tn_dong.py`; log `V/out/kiem/tn_dong.log`.

| Biểu hiện | Nhãn | Phép đóng đã chạy trên bản sao HEAD | Kết quả |
|---|---|---|---|
| F1.1 nguồn AST không có phản chứng | ĐÃ VÁ THẬT | gỡ `set(mien)` khỏi chuỗi so; gỡ thêm `len(mien)` | a137 rc 3 `Q5-1: rc=0` ở cả hai |
| F1.2 hai mệnh đề của `_hang_doi_so_doc_lap` | ĐÃ VÁ THẬT | gỡ `== BO_DOI_SO_DAC_TA`; gỡ `len(gan) == 1` | a137 rc 3 `Q3-gan-lai: rc=0`; a137 rc 3 `Q3-hai-gan: rc=0` |
| F1.3 `doi_ca` không tự kiểm | ĐÃ VÁ THẬT | điều kiện khớp thành `if False:`; thêm gỡ neo | a137 rc 3 `Q: không lời gọi nào của bộ ('—', ()) được sửa` ở cả hai |
| F1.4 cặp `len(dac_ta) == 5` / `len(mien) == 5` | ĐÃ VÁ THẬT | gỡ cả hai vế | a137 rc 3 `Q7-trung-bo: rc=0`; gỡ riêng từng vế 0/0/0 (tương đương logic, đúng như lượt 2 ghi) |
| F1.5 điều kiện `n.func.id == "chr"` | ĐÃ VÁ THẬT | gỡ điều kiện tên hàm | a137 rc 3 `Q3-ham-la: rc=0` |
| F2.1 a138 bọc `G()` trong `except KeyError` | ĐÃ VÁ THẬT | module ném `KeyError` lúc nạp; đối chứng `g:kiem_v4:385:42` | a138 rc 4 `HONG`; đối chứng vẫn rc 3 |
| F2.2 `_hang_doi_so_doc_lap` nuốt lỗi đọc/parse | ĐÃ VÁ THẬT | đọc tệp vắng; nguồn không parse được | a135 rc 4 `FileNotFoundError`; a135 rc 4 `SyntaxError` |

```
[d0-nguyen] a135 · a136 · a137 · a138: rc=0 ''                                             (gộp)
[f11-go-set-mien] ca=a137 rc=3 'DO:a137_danh_tinh_doi_so_neo_dac_ta:Q5-1: rc=0'
[f11b-go-set-len-mien] ca=a137 rc=3 'DO:a137_…:Q5-1: rc=0'
[f12a-go-so-runtime] ca=a137 rc=3 'DO:a137_…:Q3-gan-lai: rc=0'
[f12b-go-len-gan] ca=a137 rc=3 'DO:a137_…:Q3-hai-gan: rc=0'
[f13-doi-ca-khong-sua] ca=a137 rc=3 "DO:a137_…:Q: không lời gọi nào của bộ ('—', ()) được sửa"
[f13b-doi-ca-khong-sua+go-neo] ca=a137 rc=3 "DO:a137_…:Q: không lời gọi nào của bộ ('—', ()) được sửa"
[z0-go-neo] ca=a137 rc=3 'DO:a137_…:Q1-1: rc=0'
[f14-go-len-dac_ta] a135 · a136 · a137: rc=0 ''      [f14-go-len-mien] a135 · a136 · a137: rc=0 ''      (gộp)
[f14-go-ca-hai] ca=a137 rc=3 'DO:a137_danh_tinh_doi_so_neo_dac_ta:Q7-trung-bo: rc=0'
[f15-go-ten-chr] ca=a137 rc=3 'DO:a137_danh_tinh_doi_so_neo_dac_ta:Q3-ham-la: rc=0'
[f21-nap-KeyError] ca=a138 rc=4 "HONG:a138_v4_khoa_bo_sinh_va_phu_thuoc:KeyError: 'nap module'"
[f21-g-kiem_v4-385-42] ca=a138 rc=3 "DO:a138_…:L8v4 không được lỗi khoá trên đánh giá hợp lệ: ('bo_sinh~',)"
[f22-doc-tep-OSError] ca=a135 rc=4 "HONG:a135_bo_sinh_dung_mien_dac_ta:FileNotFoundError: [Errno 2] …"
[f22b-parse-SyntaxError] ca=a135 rc=4 "HONG:a135_…:SyntaxError: '(' was never closed (<unknown>, line 2859)"
```

Ở mỗi phép gỡ của F1.x, a135 và a136 vẫn rc 0, tức đúng a137 là ca bắt. Không bản vá nào sinh lỗi mới (mục 5, 7).

Theo lớp: `nghiem-thu-khong-co-lap-chot-dich` 5/5 biểu hiện ĐÃ VÁ THẬT và không còn biểu hiện cùng cơ chế trong phạm vi thước của mục 5, nên lớp được ghi ĐÃ VÁ THẬT. `vo-can-doi-thanh-tin-hieu-chot` giữ nguyên ĐÃ VÁ THẬT. Tỷ lệ đóng lớp của chuyển tiếp lượt 2 sang lượt 3 là 1/1.

## 4. Bảng lớp (ADR-0060 M2)

| Slug lớp | Biểu hiện mở trên `19e8945` | Mức cao nhất | Cách vá chung | Phép đóng |
|---|---|---|---|---|
| `nghiem-thu-khong-co-lap-chot-dich` (lịch sử #1539; F1.1–F1.5 đã đóng) | 0 | — | — | — |
| `vo-can-doi-thanh-tin-hieu-chot` (F2.1–F2.2 đã đóng) | 0 | — | — | — |
| `dot-bien-song-chua-phan-hang` | 0 (30/30 ID có đúng một trạng thái) | — | — | — |
| `lap-luan-ke-thua-chua-doc-lai` | 0 trong 8 ID mẫu (mục 9) | — | — | — |
| `vo-can-xep-tuong-duong` | 0 (ID `VO_CAN` duy nhất là `GIET`) | — | — | — |

Lớp mở: 0. Biểu hiện mở: 0. Không có finding mới, không có slug mới.

## 5. Quét lại lớp `nghiem-thu-khong-co-lap-chot-dich`

**Thước, chép từ mục 5 của lượt 2.** Một mệnh đề của chốt đích là mắt xích cần phản chứng khi có một trạng thái của ba nguồn được canh (hằng đặc tả, `BO_SINH_MONG`, lời gọi trong các ca) mà đặc tả đòi ca đích đỏ và mệnh đề ấy là lý do duy nhất khiến a135 đỏ. Mắt xích là biểu hiện khi gỡ nó mà không ca nào đỏ. Hai mệnh đề suy ra nhau tính là một mắt xích.

**Biến thể nào đỏ vì mệnh đề nào** (`tn_nguyen_tu.py` gắn lệnh ghi vào bản sao, logic chốt giữ nguyên). a137 nay có 21 biến thể, cả 21 ra đúng kỳ vọng; hai biến thể của rework 2 đỏ đúng mệnh đề định đo, không đỏ vì giàn:

| Biến thể | Mệnh đề sai, đo được |
|---|---|
| Q4 | không; rc 0 |
| Q1-1…Q1-5 | chỉ neo: `set(goi)`, `set(mong)`, `set(mien)` cùng khác `dac_ta` |
| Q5-1…Q5-5 | chỉ `set(mien)` |
| Q3-gan-lai · Q3-hai-gan | chỉ `_hang_doi_so_doc_lap`: một phép gán, literal khác runtime · hai phép gán, literal bằng runtime |
| Q6-lap-dac-ta | chỉ `len(BO_DOI_SO_DAC_TA)` |
| **Q7-trung-bo** (rework 2) | chỉ `len(dac_ta)` và `len(mien)` |
| **Q3-ham-la** (rework 2) | chỉ `_hang_doi_so_doc_lap`: bộ đọc từ chối tại `Call(func=Name(id='_lay'), args=[Constant(value=8212)])` |
| Q3-MONG, Q3-AST, Q3-goi | chỉ `_hang_doi_so_doc_lap`: bộ đọc từ chối tại `Call(func=Name(id='tuple'), …)` |
| Q2-bo, Q2-them | ba `len` của nguồn và ba `set` |
| a136 `bo 5 thanh ban sao bo 2` · `thua ban sao bo 1` | `set(goi)`, `set(mong)` · `len(goi)`, `len(mong)` |

**Gỡ từng mệnh đề** (`tn_quet_lop.py`, 49 phép gỡ; cột rc là a135/a136/a137):

| Gỡ | rc | Nhận định |
|---|---|---|
| `_hang_doi_so_doc_lap()` · `len(BO_DOI_SO_DAC_TA)` · `set(mien)` · neo `== dac_ta` | 0/0/3 mỗi phép | có phản chứng (Q3-gan-lai, Q6, Q5-1, Q1-1) |
| `len(dac_ta)` riêng · `len(mien)` riêng | 0/0/0 | cặp suy ra nhau |
| cả `len(dac_ta)` và `len(mien)` | 0/0/3 `Q7-trung-bo: rc=0` | cặp có phản chứng (đóng F1.4) |
| `len(goi)` riêng · `len(mong)` riêng · `set(goi)` riêng · `set(mong)` riêng | 0/0/0 | cặp suy ra nhau |
| cả `len(goi)` và `len(mong)` · cả `set(goi)` và `set(mong)` | 0/3/0 mỗi phép | cặp có phản chứng ở a136 |
| cả năm mệnh đề `len` | 0/3/3 | có phản chứng |
| trong `_hang_doi_so_doc_lap`: phép so runtime · `len(gan) == 1` · `ValueError` của `except` | 0/0/3 mỗi phép | có phản chứng |
| bộ đọc: nhánh từ chối thành đánh giá động · điều kiện tên `chr` | 0/0/3 `Q3-ham-la: rc=0` | có phản chứng (đóng F1.5) |
| bộ đọc: nhánh `Constant` · nhánh `Tuple` · `isinstance(n, ast.BinOp)` | 3/3/3 · 3/3/3 · 4/3/3 | Q4 đỏ, tức có phản chứng |
| trọn vế `goi` · trọn vế `mong` | 0/0/0 | mục 6.6 |
| bộ đọc: `ast.Add` · `ast.Call` · `ast.Name` · `len(n.args) == 1` · `not n.keywords` · đối số `Constant` · `is int` | 0/0/0 mỗi phép | mục 6.1 và 6.6 |
| bốn chỗ `sorted(set(…))`, riêng và cả bốn | 0/0/0 | mục 6.2 |
| `ast.walk` thành `cay.body` · `TypeError` của `except` | 0/0/0 | mục 6.3 · không trạng thái nạp được nào làm bộ đọc ném `TypeError` |

**Trạng thái dựng trên đĩa** (`tn_trang_thai.py`, độc lập với a137) xác nhận hai phản chứng mới bắt đúng trạng thái lượt 2 đã nêu:

```
[B7 × chot-nguyen] ca=a135 rc=3 "DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả: đã kiểm [('', ()), ('', ('Cs',)), ('', ('Cs',)), …"
[B7 × go-len-dac_ta+len-mien] ca=a135 rc=0 ''
[B8 × chot-nguyen] ca=a135 rc=3 "DO:a135_…:miền đối số lệch đặc tả: …"
[B8 × go-ten-chr] ca=a135 rc=0 ''
[B8+lech-bo-1 × go-ten-chr] ca=a135 rc=3 "DO:a135_…:miền đối số lệch đặc tả: … ('—x', ())], …"
```

## 6. Đã đo, không tính là biểu hiện

Các mục dưới đây đều "gỡ mà không ca nào đỏ" nhưng hỏng một trong hai điều kiện còn lại của thước: hoặc thứ bị gỡ không phải một mệnh đề của chốt, hoặc không có trạng thái nào của ba nguồn mà đặc tả đòi đỏ. Reviewer ghi đủ vì 6.1 và 6.2 nằm sát F1.5 và F1.4, và vì hai nhận định của lượt 2 cần đính chính.

**6.1 Bộ đọc literal: `len(n.args) == 1` và `not n.keywords`.** Có trạng thái đổi từ đỏ sang xanh:

```
$ python3 -B V/out/kiem/tn_trang_thai.py
[S9 chr(0x2028, *BO_SINH_MONG[0][1]) × chot-nguyen] ca=a135 rc=3 "DO:a135_…:miền đối số lệch đặc tả: …"
[S9 × go-mot-doi-so] a135 rc=0 '' · a137 rc=0 ''                                           (gộp)
[S9+lech-bo-1 × go-mot-doi-so] ca=a135 rc=3 "DO:a135_…:miền đối số lệch đặc tả: … ('—x', ())], …"
[S10 chr(0x2028, **dict(BO_SINH_MONG[0][1])) × chot-nguyen] ca=a135 rc=3 "DO:a135_…"
[S10 × go-keywords] a135 rc=0 '' · a137 rc=0 ''                                            (gộp)
```

Không tính, vì S9 và S10 không phải trạng thái Q3. Biểu thức hằng có nhắc `BO_SINH_MONG` nhưng giá trị hằng không lấy từ đó: với `chr` của Python phần unpack buộc phải rỗng, khác rỗng thì `TypeError` ngay lúc nạp tệp (`kiem_builtin_chr.log`), và lần lệch thật vẫn đỏ sau khi gỡ (dòng thứ ba). B8 của F1.5 thì khác: ở đó giá trị hằng chính là `BO_SINH_MONG[0][0]`.

Đính chính thứ nhất: lượt 2 loại `not n.keywords` vì "không dựng được trạng thái nguồn nào đổi từ đỏ sang xanh". S10 là một trạng thái như thế, nên lý do loại nay là "trạng thái không thuộc Q3", không phải "không có trạng thái". Bảng kiểm kê của executor (`rework2-lop.md`, A20) gọi các điều kiện này là "dư thừa" với câu "phần kiểm còn lại từ chối nguồn động"; S9 và S10 là phản ví dụ cho câu ấy, dù không đổi kết luận.

Nếu chủ kho đọc Q3 theo chữ docstring của `_hang_doi_so_doc_lap` ("không cho đọc tên/nguồn đang kiểm") thay vì theo giá trị, thì đây là biểu hiện thứ sáu của lớp, mức P3, đóng bằng hai biến thể S9 và S10 trong a137.

**6.2 So `bo_loai` theo tập (bốn chỗ `sorted(set(…))`).**

```
[LAP2 (lời gọi bộ 2 viết ('Cs','Cs')) × chot-nguyen] ca=a135 rc=0 ''
[LAP2 × bo-set-o-mien] ca=a135 rc=3 "DO:a135_…: … các ca dùng [('', ()), ('', ('Cs', 'Cs')), …"
[SN (bộ 5 thành ('', ('Cs','Cs')) ở cả ba nguồn) × chot-nguyen] ca=a135 rc=3 "DO:a135_…"
[SN × bo-set-o-mien] rc=3 · [SN × bo-chuan-hoa-dac_ta] rc=3 · [SN × bo-ca-bon-chuan-hoa] ca=a135 rc=0 ''   (gộp)
```

Lượt 2 đã xử mục này: "không tính: đây không phải chốt, chiều hỏng là đỏ giả, và §3 không đòi". Đính chính thứ hai: "chiều hỏng là đỏ giả" chỉ đúng khi gỡ dưới bốn chỗ. Gỡ đủ bốn thì trạng thái SN (hằng đặc tả bị sửa để bộ 5 thành một bản viết lặp của bộ 2, hai nguồn kia cùng theo) từ đỏ thành xanh. Reviewer vẫn không tính: phép chuẩn hoá không phải một mệnh đề của chốt, mệnh đề làm a135 đỏ ở SN là cặp `len` đã có Q7, và SN đòi sửa chính hằng chép từ đặc tả. Câu "So danh tính `bo_loai` theo TẬP" của §1.1 hiện không có biến thể nào trong bộ test, cả chiều xanh lẫn chiều đỏ. Nếu chủ kho muốn có: LAP2 phải xanh, SN phải đỏ.

**6.3 Phép gán lồng trong khối.** Đổi `ast.walk(cay)` thành `cay.body`: 0/0/0. Trạng thái S14 (giữ literal, gán lại từ `BO_SINH_MONG` trong `if True:`) đỏ ở HEAD, xanh sau khi đổi, và đỏ lại khi có lệch. Không tính: đây là đổi phạm vi quét chứ không phải gỡ mệnh đề; mệnh đề `len(gan) == 1` đã có Q3-hai-gan.

**6.4 Gán đè một builtin mà chính mã của chốt gọi.** Lượt 2 đo một trạng thái che tên `chr` và ghi "a137 tự bắt". Đo lại: đúng với trạng thái ấy, nhưng không tổng quát.

```
[S8 che chr: U+2014 lấy từ BO_SINH_MONG[0][0] × chot-nguyen] a135 rc=0 · a136 rc=0 · a137 rc=3 'DO:a137_…:Q1-1: rc=0'   (gộp)
[S8V che chr: U+2028 lấy từ BO_SINH_MONG[2][0][8] × chot-nguyen] a135 rc=0 · a136 rc=0 · a137 rc=0   (gộp)
$ python3 -B V/out/kiem/tn_che_builtin.py
[cb-che-len+B7] a135 rc=0 · a136 rc=3 '…BO_SINH_MONG bo bo 5: rc=0' · a137 rc=3 '…Q7-trung-bo: rc=0'   (gộp)
```

Ở S8V, giá trị hằng phụ thuộc `BO_SINH_MONG` tại một vị trí mà hậu tố `x` của Q1 không chạm, và không ca nào đỏ. Reviewer xếp cả nhóm ra ngoài không gian trạng thái của thước: bộ đọc và chuỗi so gọi `chr`, `len`, `set`, `sorted` qua tên toàn cục của tệp, nên gán đè một tên trong số đó là sửa mã của chốt chứ không phải sửa nguồn được canh, cùng ranh giới với "cắt vòng lặp" của lượt 2. Không tập phản chứng hữu hạn nào đóng được nhóm ấy. S6 và S7 (che `chr` kèm đối số thứ hai hoặc keyword) thuộc nhóm này: HEAD rc 3, gỡ mệnh đề tương ứng thì rc 0, có lệch thì rc 3 lại.

KHÔNG ĐO ĐƯỢC: một lần lệch thật bị che bằng cách gán đè `chr`. Reviewer thử hai cách (bộ 3 với S8V, bộ 1 với S8), cả hai hỏng vì hàm che làm vỡ chính bộ sinh, vốn cũng gọi `chr`: a135 chết bằng `bộ sinh('—', ()) lệch đặc tả` hoặc rc 4 `TypeError: category() …`.

**6.5 Thứ tự của hằng so với `BO_SINH_MONG`.** Q7 chỉ cô lập được cặp `len` khi hai hằng cùng thứ tự. Đổi chỗ bộ 2 và bộ 5 trong `BO_DOI_SO_DAC_TA` (S15, hợp lệ vì chốt so theo tập): HEAD 0/0/0; gỡ thêm cặp `len` vẫn 0/0/0, vì Q7 lúc đó sai thêm ba mệnh đề `set` (`kiem/tn_s15_nguyen_tu.log`). Hiện hai hằng cùng thứ tự bảng §1.1 nên không có hậu quả; ai đổi thứ tự hằng sau này cần sửa Q7 theo.

**6.6 Giữ nguyên cách xếp của lượt 2.**

- Trọn vế `goi` hoặc trọn vế `mong`: hai vế chỉ khác nhau khi chính vòng lặp của `kiem_bo_sinh` bị sửa, và khi đó a136 vẫn đỏ: `[CAT × go-tron-ve-goi] a135 rc=0 · a136 rc=3 '…bộ sinh chi sai o bo 3: rc=0'`.
- `ast.Call`, `ast.Name`, đối số `Constant`: gỡ thì trạng thái dựng lại hằng đổi từ rc 3 sang rc 4, không sang xanh (S11 `AttributeError: 'Name' object has no attribute 'func'`, S12 `'Attribute' object has no attribute 'id'`, S13 `'Call' object has no attribute 'value'`). `ast.Add` và `is int`: toán hạng vẫn phải là literal.
- Ba chốt tự vệ của giàn a137 (đếm `da_sua`, neo duy nhất của `thay`, tiền tố mệnh đề) và dòng `ns.update` gỡ riêng thì 0/0/0 vì không có kích thích. Chốt đếm bắn khi có kích thích (`g01`: a137 rc 3 `Q: không lời gọi nào…`). Hai chốt còn lại executor đo bằng ca ngoài kho (`rework2-meta-phan-chung.*`, 38/38); reviewer không chạy lại các ca ngoài kho ấy.

## 7. Lớp `vo-can-doi-thanh-tin-hieu-chot` và lớp mới do rework

Diff toàn gói vẫn chỉ có hai `try/except` (trong `_hang_doi_so_doc_lap` và a138); rework 2 không thêm cái nào. Lệnh: `python3 -B V/out/kiem/tn_vo_can.py`, 19 phép tiêm, cả 19 đúng kỳ vọng.

| Chỗ tiêm lỗi vô can | Kết quả | Nhận định |
|---|---|---|
| `_hang_doi_so_doc_lap`, ngoài `try`: `AttributeError` khi duyệt cây · `UnicodeDecodeError` · `ValueError` · `TypeError` | a135 rc 4 ở cả bốn | đúng |
| trong `try`: `KeyError` · `IndexError` · `OSError` · `AttributeError` | a135 rc 4 ở cả bốn | đúng |
| trong `try`: `ValueError` tiêm vào đầu `gia_tri` | a135 rc 3 | lượt 2 đã chấp nhận: vùng `try` chỉ còn phép đánh giá literal |
| a138: `KeyError` khi dựng fixture · `OSError` khi ghi provenance · `KeyError` sau khối `try` · `TypeError` trong `kiem_v4` | a138 rc 4 ở cả bốn | đúng |
| a138: `KeyError` ở đầu `kiem_v4` hoặc trong `loi_khai` | a138 rc 3; `w12`, `wx02`, `a201` rc 4 | thiết kế lượt 1 đã chấp nhận |
| a138: `KeyError` trong `_kiem_tep` | a138 rc 3, `wc01` cũng rc 3 | hợp đồng của module (`kiem_tep` đổi ngoại lệ thành `not_measured`) |
| a137 (không có `try/except`): đọc nguồn lỗi · biến thể không biên dịch được · `KeyError` trong vòng biến thể | a137 rc 4 ở cả ba | đúng |

Lớp mới do rework: không thấy. Hai biến thể mới đỏ đúng mệnh đề định đo (mục 5); neo của chúng đi qua `thay` và `doi_ca` nên vẫn chịu chốt "neo duy nhất" và "có lời gọi được sửa"; ba chú thích rework 2 viết hoặc sửa khớp số đo (biến thể `ca dung sau bo` của a136 sai cả ba `len` lẫn ba `set`).

## 8. Không hồi quy

- **Q1–Q4, dựng độc lập với a137** (`tn_r401.py` sửa bản sao trên đĩa rồi chạy `--mot-ca a135`): `HEAD: 21/21 biến thể đúng kỳ vọng`, gồm Q4 xanh, sáu Q1 (năm đổi `cam`, một đổi `bo_loai`), hai Q2, bảy dạng Q3 không lệch và năm dạng Q3 kèm lệch, tất cả rc 3 `DO:a135_…:miền đối số lệch đặc tả`. Trên base `5fbf6db`: `base: 9/9`, trong đó sáu Q1 rc 0 (lỗ R4-01 có thật ở base) và hai Q2 rc 3.
- **Bộ test đủ**, một lượt trên HEAD: rc 0, 455 giây, stderr rỗng. Đã dùng 1/2 lượt.

```
MOC_GATE_OUTPUT: passed (11/11 job co dau hieu duong)
WAVE C: ID 14 · CA 14/14 · DOT BIEN 15/15
TONG: DAT
CA: 84/84 dat
DOT BIEN: 247/247 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

- **Luật 9, so kq base với kq rework 2** (`doi_chieu_kq.py`, đối chiếu hiện vật): cùng 1062 ID, cùng thứ tự, băm nguồn đột biến khớp 1062/1062; `GIET→GIET` 1032, `SONG→GIET` 2, `VO_CAN→GIET` 1, `SONG→SONG` 27; số `GIET` ở base đổi hạng khác: 0; không ID nào ngoài tồn kho còn sống. Hai kq đều là lượt `do` (`tap_con: false`), baseline 96 và 98 ca đạt; hai ca thêm là a137 và a138.
- **Bộ quét ghim, một lượt, 5 ID** (ba ID `GIET` và hai ID mẫu):

```
$ PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay V/out/manifest-con-5.jsonl ops/gate_output_doi_chieu_test.py --goc ops/gate_output_doi_chieu.py --ra V/out/kq-con-5.jsonl
SONG kho:identity_285_19
SONG h2:PHI_LOI_KHAI
TONG 5 · GIET 3 · SONG_SACH 2 · CHI_LOI_VO_CAN 0 · LOI_CHAY 0
TAP_CON neo={… "test": "5eea54e3…" …}          # rc 0, 284 giây, baseline SONG 98/98 ca
```

| ID | Hạng base | HEAD | Tín hiệu; `phan_hang`, `giet`, `assertion`, `sha256` trùng kq executor 5/5 |
|---|---|---|---|
| `g:kiem_v4:385:42` | VO_CAN | GIET bởi a138 | `L8v4 không được lỗi khoá trên đánh giá hợp lệ: ('bo_sinh~',)` |
| `h2:BO_SINH_V4_PHU` | SONG | GIET bởi a138 | `phụ thuộc '~them~': mong ('not_measured', ['v4_phu_thuoc_la']), được ('passed', [])` |
| `k3:_kiem_tep:203:75` | SONG | GIET bởi a138 | `phụ thuộc 'prefixc1345d98…': mong ('not_measured', ['v4_phu_thuoc_la']), được ('passed', [])` |

- **Bảng 30 ID** (`bang-30-id.md`): 30 dòng, 30 ID duy nhất, trùng tập và thứ tự tồn kho; cột hạng base khớp kq base 30/30, cột hạng máy khớp kq rework 2 30/30; dòng tổng `GIET 3 + TUONG_DUONG 27 + chờ quyết định 0 = 30`. a138 là ca giết đầu của 36 ID; a137 không có mặt trong `giet` hay `hong` của ID nào (0/1062), đúng vai.

## 9. Mẫu `TUONG_DUONG` đã kiểm

Hạt giống `1569003`, cố định trước khi đo (`chon_mau.py`). Quần thể: 27 ID trừ 10 ID lượt 1 và 9 ID lượt 2 đã kiểm, còn 8 ID; `random.Random(1569003).sample` cho thứ tự dưới đây. Quần thể nhỏ nên reviewer kiểm cả 8: bốn đột biến chưa lượt nào kiểm (5 ID) và ba ID cùng nguồn với một ID lượt 1.

Phép so (`vi_sai.py`): nạp module gốc và bản đột biến (`src` của manifest) trong bộ nhớ, so giá trị trả, ngoại lệ, stdout, stderr trên 7818 phép mỗi bản: 85 tệp đánh giá thật, 186 hồ sơ land thật qua API và CLI, và fixture tổng hợp nhắm từng đột biến. Cột "dòng đích" là số lần bản gốc chạy tới dòng bị đột biến, đếm bằng tracer.

| # | ID mẫu | Đột biến | Caller và miền kiểu, đọc lại trên module r2 | Dòng đích | Lệch | Đầu vào phân biệt |
|---|---|---|---|---|---|---|
| 1, 4 | `kho:identity_285_19`, `j1:kiem_ho_so:363:19` | `_tep_trong(…) is None` thành `== None` | chỉ `kiem_ho_so` (CLI `main`, `land_evidence_nguon.l8` dòng 476); `_tep_trong` dựng lại `Path(thu_muc)` nên chỉ trả `PosixPath`/`WindowsPath` hoặc `None` | 925 lần: 440 nhánh `None`, 485 nhánh `Path` | 0/7818 | không tìm được; đưa vào lớp con của `Path` ghi đè `__eq__` vẫn nhận lại `PosixPath` |
| 3 | `h2:PHI_LOI_KHAI` | thêm `'~them~'` vào frozenset | chỉ đọc ở `loi_khai` dòng 263, sau `_chuan` (chỉ giữ ký tự `isalnum`) | 120570 lần, 6090 lần nhận lời khai | 0/7818 | chỉ khi đọc thẳng hằng; vét cạn 1114112 code point: `_chuan` không bao giờ sinh `~` |
| 6 | `kho:r11_consumer_ascii_conclusion` | thêm `or not j['conclusion'].isascii()` ở K5 | `j` chỉ do `doc_danh_gia` dựng từ nhóm `[a-z_]+` của `RE_JOB` (không cờ `IGNORECASE`) | 13156 lần, 270 lần `job_lech` | 0/7818 | không tìm được; vét cạn 1112064 code point ở vị trí `conclusion`: 0 ký tự ngoài ASCII lọt |
| 8 | `j1:doc_danh_gia:83:43` | `s.re is RE_SKIP_V3` thành `==` | `s` chỉ từ `RE_SKIP_CU.fullmatch` hoặc `RE_SKIP_V3.fullmatch`; hai mẫu khác chuỗi | 693 lần; kết quả trả có `v3` là `True` 172 lần, `False` 269 lần | 0/7818 | không tìm được; `RE_SKIP_CU == RE_SKIP_V3` là `False` |
| 2 | `j1:_la_so:96:11` | `type(x) is int` thành `==` | cùng nguồn `kho:identity_85_11` (lượt 1); hai lời gọi trong `chon_provenance`, giá trị do SafeLoader tạo | 1546 lần | 0/7818 | như lượt 1: chỉ với metaclass ghi đè `__eq__` |
| 5 | `kho:identity_271_11` | `token(v) is None` thành `==` | cùng nguồn `j1:kiem_ho_so:349:11` (lượt 1); `token` trả `str` hoặc `None` | 2436 lần, 743 nhánh `None` | 0/7818 | không tìm được |
| 7 | `kho:identity_154_11` | `P.get(k) is None` thành `==` | cùng nguồn `j1:_kiem_tep:221:11` (lượt 1); `P` chỉ nhận `dict` đã qua `isinstance` | 13159 lần, 3 nhánh `None` | 0/7818 | không tìm được |

Đối chứng: gốc so gốc 0/7818; gốc dưới tracer so gốc 0 lệch; `g:kiem_v4:385:42` 175 lệch; `h2:BO_SINH_V4_PHU` 3 lệch; `k3:_kiem_tep:203:75` 6 lệch.

Kết luận cho cả 8: `TUONG_DUONG` trong khung "caller thực của kho", khớp lập luận của bảng executor. Số dòng trong bảng (363, 349, 221, 96, 83) là số dòng module r2; thứ kế thừa còn lại là tên bộ đếm mang số dòng r1 (`j1_287`, `j1_72`…), bảng có khai.

## 10. §4 Không đổi và phân loại M3 Windows

- Module không sửa (băm bằng base). 88 hàm `@ca` của base còn đủ, đúng thứ tự tương đối; thêm `a137_…` và `a138_…`, không trùng tiền tố. Trong các hàm có ở base, chỉ `_mien_doi_so` và `kiem_bo_sinh` đổi AST; a136 chỉ đổi chú thích.
- Bốn câu `print` của hợp đồng đầu ra giữ nguyên văn. Stdout lượt chạy của reviewer khớp mẫu của `ops/gate_output_doi_chieu_test.py` trong biến `MOI` của `.claude/dev/ci_dang_ky_test.py`, nhóm bắt được `('84', '84', '247')`.
- Ruff 0.15.15 `--select F --no-cache --isolated` trên bản sao: rc 0 `All checks passed!` ở cả HEAD và base.

**M3: `required`.** Bước 1 không khớp (không thuộc làn lưu trữ). Bước 2 khớp: diff toàn gói thêm ba dòng chứa `encoding=` trong tệp `*.py`, ở dòng 1177 (`_hang_doi_so_doc_lap`), 1284 (đầu a137) và 1377 (`prov.write_text(…)` của a138). Sáu dòng rework 2 thêm không chứa mẫu nào của bước 2, nhưng phân loại tính trên cả gói. Khi chạy Windows nên nhìn riêng a137: sau rework 2 nó nạp lại nguồn 21 lần (lượt 2 là 19), mỗi lần tạo một thư mục `godc_tam_*` và vá `Path.read_text` ở mức lớp; và a138, nơi `write_text` không đặt `newline=""`.

## 11. Không đo được, không tự đo, sai sót của reviewer

- KHÔNG ĐO ĐƯỢC: hành vi Windows của ca mới (không có máy Windows trong lượt này); một lần lệch thật bị che bằng gán đè `chr` (mục 6.4).
- Không tự đo, chỉ đối chiếu hiện vật: bộ test B (`44/44`, `145/145`), `land_evidence_nguon.py --root .` (`TỔNG: ĐẠT`), luật 9 đủ 1062 trên HEAD (reviewer chỉ chạy 5 ID).
- Selftest: `handoff.yaml` ghi `rw2-4-selftest: not_run` trên bytes rework 2, lý do là điều phối đo ngoài sandbox; gói giao cho reviewer không có kết quả ấy và reviewer bị cấm chạy `scripts/tl.py`. Nghiệm thu §5.4 trên `19e8945` vì thế còn phải có số đo của điều phối.
- Thời gian: đặc tả §4 đòi ba cặp base/head. Trên bytes rework 2 executor đo một cặp (base 456,1 giây, head 449,1 giây) và ghi thẩm quyền là prompt của điều phối. Reviewer không đo cặp nào; chỉ có số đo cơ chế: a137 6,2 giây, a138 0,1 giây, cả hai vắng ở base, và một lượt đủ 455 giây trên máy đang bận.
- Số lượt đã dùng: bộ test đủ 1/2, bộ quét 1 lượt 5 ID.
- Sai sót của reviewer, đã sửa hoặc đã loại:
  - Lượt so vi sai đầu cho 0 lệch ở hai trong ba đối chứng dương vì giàn thiếu đầu vào `ci_provenance_sha256` lạ. Đã thêm chín đầu vào và chạy lại; log lượt lỗi giữ ở `kiem/vi_sai.luot1-thieu-doi-chung.log`.
  - Phép tiêm `loi_khai` lần đầu gọi sai tên ca `a201` (rc 2, dòng hướng dẫn dùng); đã chạy lại với `a201_loi_khai`, kết quả ở `kiem/kiem_s4.log`.
  - Ở trạng thái S6 và S7, a137 đỏ bằng `Q: neo phải duy nhất` vì phép sửa của reviewer làm mất neo `chr(0x2014)`; hai dòng ấy không dùng làm bằng chứng.
  - Một lệnh dọn `V/out/tmp/vs` bị hệ thống quyền từ chối; reviewer không chạy lại lệnh xoá, nên thư mục ấy còn fixture của cả hai lượt so vi sai.
- Thư mục tạm: mọi lượt của reviewer đặt `TMPDIR` dưới `V/out/tmp/`. Các mục `godc*`, `quet_db_*` trong `/tmp` thuộc một tiến trình `quet_dot_bien.py do` khác (pid 24093, cwd `…/r1569/do/sau3`, `TMPDIR=/tmp`, khởi động 15:48:25, trước phiên này).

## 12. Chỉ mục bằng chứng (dưới `V/out/`)

| Tệp | Nội dung |
|---|---|
| `kiem/thi_nghiem.py` | giàn chép, thay, chạy |
| `kiem/tn_dong.{py,log}` | phép đóng F1.1–F1.5, F2.1–F2.2 |
| `kiem/tn_nguyen_tu.{py,log}` | mệnh đề sai ở từng biến thể của a137 và a136 |
| `kiem/tn_quet_lop.{py,log}` | 49 phép gỡ mệnh đề |
| `kiem/tn_trang_thai.{py,log}`, `kiem/tn_che_builtin.{py,log}`, `kiem/kiem_builtin_chr.log`, `kiem/tn_s15_nguyen_tu.log` | trạng thái dựng trên đĩa: B7, B8, S6–S15, LAP2, SN, cắt vòng lặp; gán đè builtin |
| `kiem/tn_vo_can.{py,log}`, `kiem/kiem_s4.log` | tiêm lỗi vô can; §4 và consumer `MOI` |
| `kiem/tn_r401.{py,log}` | Q1–Q4 độc lập trên HEAD và base |
| `full-A-run1.{stdout,stderr,rc,giay}` | bộ test đủ trên HEAD |
| `manifest-con-5.jsonl`, `kq-con-5.jsonl`, `quet-con-5.{stdout,stderr,rc,giay}` | bộ quét ghim trên 5 ID |
| `kiem/doi_chieu_kq.{py,log}` | kq base so rework 2; bảng 30 ID |
| `kiem/chon_mau.{py,log}`, `kiem/mau.json`, `kiem/trich_mau.{py,log}`, `kiem/vi_sai.{py,log}`, `kiem/kiem_mau_vet_can.log` | mẫu, diff từng đột biến, so vi sai, vét cạn |
| `kiem/thoi_gian_ruff.log`, `kiem/git-status-dau.txt` | thời gian ca mới, ruff; trạng thái repo đầu lượt |

KET_LUAN: approve
