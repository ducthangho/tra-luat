VERDICT: request_changes · reviewed_sha: 3db701f19296928b4ba28bc0291e6fe5d6acfeae

# Review mã lượt 1/4 — packet `dot-a-rang` r2 g2 (#1569), reviewer độc lập, chỉ đọc

`V` = `/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/rv1`. Mọi tệp reviewer tạo nằm dưới `V/out/`; tệp này là `V/out/VERDICT.md`.

## 1. Kết luận

- Không có finding P0, P1, P2. Trong phần reviewer đo được, mọi nghĩa vụ §2, §3, §4 của đặc tả đều đạt về hành vi trên đúng SHA; mục 9 liệt kê phần không tự đo.
- Có 2 lớp finding mức P3, 5 biểu hiện, đều nằm trong mã test mới thêm. Theo ADR-0060 M1, mỗi P3 phải đóng có bằng chứng hoặc được chủ kho miễn neo SHA; reviewer không tự miễn, nên verdict là `request_changes`.
- Cả hai lớp đóng được bằng thay đổi nhỏ: bản gợi ý `V/out/goi-y-r1.patch` (+11 −3) đã chạy thử trên bản sao tạm và qua hết các phép đóng ở mục 3.
- M3 Windows: `required` (mục 8).

Lượt này là lượt 1 nên không có mục đối chiếu lượt trước.

## 2. Đối tượng đã tự xác minh

| Mục | Kết quả đo |
|---|---|
| HEAD, tree, cha | `3db701f1…acfeae`, tree `925bb716…`, cha `5fbf6db9…`; clone đủ, `core.abbrev` 7 |
| Diff | `git diff --numstat 5fbf6db...HEAD` = `122 3 ops/gate_output_doi_chieu_test.py`, một tệp; `git diff --check` rc 0 |
| Băm | test `76bc4629…`, module `4507d4a9…` (bằng base, không bị sửa), đặc tả `6a91b6c2…`, tồn kho `b3496878…`, kho A `191225ca…` |
| Hiện vật executor | `sha256sum -c V/ra-executor.sha256`: 119/119 OK; patch executor bằng diff của commit; bundle trỏ `3db701f` |
| Cây repo sau review | `git status --porcelain --ignored` chỉ còn `.claude/.packet_state/` (có từ trước khi review) |

## 3. Bảng lớp (ADR-0060 M2)

| Slug lớp | Biểu hiện trên ứng viên | Mức cao nhất | Cách vá chung | Phép đóng |
|---|---|---|---|---|
| `nghiem-thu-khong-co-lap-chot-dich` (slug có sẵn, lịch sử #1539) | F1.1 nguồn AST gỡ khỏi chốt đích mà không ca nào đỏ · F1.2 hai mệnh đề trong `_hang_doi_so_doc_lap` không có phản chứng · F1.3 `doi_ca` của a137 không tự kiểm đã sửa lời gọi | P3 | Thêm vào a137 biến thể chỉ một nguồn lệch và biến thể hằng bị gán lại ngoài phép gán thường; `doi_ca` đòi đã sửa ít nhất một lời gọi và dùng cùng bộ lọc tên với `_mien_doi_so` | Trên bản sao của ứng viên mới: gỡ `set(mien)` khỏi chuỗi so, gỡ phép so runtime trong `_hang_doi_so_doc_lap`, vô hiệu `doi_ca` ⇒ mỗi phép `--mot-ca a137_…` phải rc 3 `DO:a137…`; bản nguyên rc 0 |
| `vo-can-doi-thanh-tin-hieu-chot` (slug mới) | F2.1 `except KeyError` của a138 bọc cả `G()` · F2.2 `_hang_doi_so_doc_lap` bắt `OSError`/`SyntaxError` rồi trả `False` | P3 | Thu vùng `try` về đúng lời gọi bị cấm ném; chỉ bắt lỗi của phép đánh giá literal | Module ném `KeyError` lúc nạp ⇒ `--mot-ca a138_…` rc 4, không rc 3; `g:kiem_v4:385:42` vẫn rc 3; lỗi đọc tệp ở `_hang_doi_so_doc_lap` ⇒ a135 rc 4 |
| `dot-bien-song-chua-phan-hang` | 0 (30/30 ID có đúng một trạng thái) | — | — | — |
| `lap-luan-ke-thua-chua-doc-lai` | 0 (mục 7) | — | — | — |
| `vo-can-xep-tuong-duong` | 0 (ID `VO_CAN` là `GIET`) | — | — | — |

Lớp có biểu hiện mở: 2. Biểu hiện: 5. Slug mới không gộp vào `vo-can-xep-tuong-duong` vì cơ chế ngược chiều: ở đây lỗi vô can được tính thành giết, không phải đột biến vô can bị xếp tương đương.

## 4. Finding và bằng chứng chạy được

Giàn đo: `V/out/kiem/thi_nghiem.py` chép tệp test ứng viên vào `V/out/tmp/<tên>/ops/`, áp phép thay (mỗi neo khớp đúng số lần khai), rồi chạy `python3 -B <bản sao> --mot-ca <ca>`. Các dòng dưới đây là output thật; tên ca dài và chuỗi dài được rút bằng `…`.

### F1 — `nghiem-thu-khong-co-lap-chot-dich` (P3)

**F1.1 Nguồn AST không có phản chứng cô lập.** Neo `set(goi) == set(mong) == set(mien) == dac_ta` thay bằng `set(goi) == set(mong) == dac_ta` trong `kiem_bo_sinh`:

```
$ python3 -B V/out/kiem/tn_go_chot.py
[go-chot/G6-bo-mat-xich-AST(mien)] ca=a135_bo_sinh_dung_mien_dac_ta rc=0
[go-chot/G6-bo-mat-xich-AST(mien)] ca=a136_a135_do_khi_bo_sinh_lech_mien rc=0
[go-chot/G6-bo-mat-xich-AST(mien)] ca=a137_danh_tinh_doi_so_neo_dac_ta rc=0
$ python3 -B V/out/kiem/tn_menh_de.py
[M-bo-A+lenA] rc a135/a136/a137 = 0/0/0  KHÔNG CA NÀO ĐỎ        # gỡ cả len(mien) == 5
```

Ở base, gỡ mắt xích tương ứng thì a136 đỏ, tức ứng viên làm mất sự cô lập đã có:

```
[go-chot/B6-base-bo-mat-xich-goi-mien] ca=a136_… rc=3
      'DO:a136_a135_do_khi_bo_sinh_lech_mien:BO_SINH_MONG bo bo 4: rc=0'
```

Nguyên nhân: các biến thể "chỉ `BO_SINH_MONG` lệch" của a136 nay bị neo `== dac_ta` bắt trước, còn Q1–Q4 của a137 không có biến thể nào làm lệch riêng nguồn AST. Hệ quả đo được khi một ca đổi lời gọi mà `BO_SINH_MONG` giữ nguyên:

```
$ python3 -B V/out/kiem/tn_ast_lech.py
[AST-doi-bo1(— thành —x) | head-chot-nguyen] a135 rc=3 · a136 rc=3 · a137 rc=3
[AST-doi-bo1(— thành —x) | head-go-A] a135 rc=0 · a136 rc=3 · a137 rc=0
```

Lý do xếp P3 chứ không P2: tại HEAD, lệch ở nguồn AST vẫn làm ca đích đỏ (dòng đầu), và sau khi gỡ mắt xích thì a136 vẫn đỏ gián tiếp. Thứ thiếu là phản chứng chứng minh mắt xích ấy, không phải hành vi.

**F1.2 Hai mệnh đề trong `_hang_doi_so_doc_lap` không có phản chứng.**

```
[N-hang-bo-so-voi-runtime] rc a135/a136/a137 = 0/0/0  KHÔNG CA NÀO ĐỎ   # bỏ `== BO_DOI_SO_DAC_TA`
[N-hang-bo-len-gan] rc a135/a136/a137 = 0/0/0  KHÔNG CA NÀO ĐỎ          # bỏ `len(gan) == 1`
```

Q3 của a137 chỉ có một dạng: literal thành `pass` rồi gán lại bằng phép gán thường ở cuối tệp. Dạng giữ literal rồi gán lại bằng `globals()`, `setattr` hay phép gán thứ hai không có trong bộ. Reviewer đo ngoài bộ thì hành vi hiện tại đúng: cả chín dạng dựng lại đều rc 3 khi có lệch (`V/out/kiem/tn_r401.log`, `tn_r401_b.log`).

**F1.3 `doi_ca` không tự kiểm.** Đặc tả §3 đòi neo xuất hiện đúng một lần; `doi_ca` chấp nhận không lần nào. Thay điều kiện khớp bằng `if False:`:

```
$ python3 -B V/out/kiem/tn_bo_sung.py
[bo-sung/Z1-doi_ca-khong-sua] ca=a137_… rc=0
[bo-sung/Z2-doi_ca-khong-sua+go-neo-dac_ta] ca=a137_… rc=0
[bo-sung/Z0-chi-go-neo-dac_ta(doi-chung)] ca=a137_… rc=3   'DO:a137_…:Q1-1: rc=0'
```

Khi Q1 lặng lẽ thoái hoá thành "chỉ `BO_SINH_MONG` lệch", gỡ neo đặc tả không còn bị bắt (Z2). Đường vào thực: `doi_ca` lọc hàm bằng `re.match(r"a[0-9]+_")` còn `_mien_doi_so` lọc `f.name[0] == "a"`; hiện chỉ hàm `an_so` rơi vào khe và nó không gọi bộ sinh, nên chưa có hậu quả.

Đã quét cùng lớp, không tính là biểu hiện: `set(goi)` và `set(mong)` gỡ riêng lẻ không đỏ nhưng gỡ cả cặp thì a136 đỏ (`M-bo-G+M`: `bo 5 thanh ban sao bo 2: rc=0`); các `len(...)` cũng vậy (`M-bo-lenG+lenM`: `thua ban sao bo 1: rc=0`). Đây là dư thừa theo cặp.

### F2 — `vo-can-doi-thanh-tin-hieu-chot` (P3)

**F2.1 a138 đổi lỗi nạp module thành tín hiệu chốt.** Module = bản gốc thêm dòng `{}["nap module"]` sau `CHU_KHO = "ducthangho"`:

```
$ python3 -B V/out/kiem/tn_a138.py
[a138/H3-nap-KeyError] ca=a138_v4_khoa_bo_sinh_va_phu_thuoc rc=3
      "DO:a138_…:L8v4 không được lỗi khoá trên đánh giá hợp lệ: ('nap module',)"
[a138/H3-nap-KeyError] ca=wx02_v4_kiem_moi_tep rc=4    "HONG:wx02_v4_kiem_moi_tep:KeyError: 'nap module'"
[a138/H3-nap-KeyError] ca=w12_v4_ten_chinh_xac rc=4
```

`kiem_v4` chưa hề được gọi nhưng a138 báo vi phạm của `kiem_v4`, và bộ phân hạng sẽ xếp `GIET`. Chú thích trong ca ghi "Chỉ lỗi khoá trên dữ liệu đã được parser nhận"; đo được là không chỉ thế. Đưa `G()` ra ngoài `try` thì đúng: nạp lỗi rc 4, module gốc rc 0, `g:kiem_v4:385:42` vẫn rc 3 (`H3b`).

**F2.2 Cùng cơ chế ở `_hang_doi_so_doc_lap`.** Cho lần đọc tệp trong hàm này trỏ tới tệp vắng:

```
[bo-sung/C3-doc-tep-loi-OSError] ca=a135_… rc=3   "DO:a135_…:miền đối số lệch đặc tả: đã kiểm …"
```

Đường này khó tới trong thực tế vì `_mien_doi_so()` đọc cùng tệp ngay trước đó mà không có `try`.

Ghi nhận phạm vi, không tính là biểu hiện: `KeyError` tiêm vào `loi_khai`, `_ten`, `doc_danh_gia` cũng thành rc 3 qua a138 (`H4`), trong khi `TU_KIEM vo_can_KeyError` của chính tệp coi `KeyError` ở `la_landed` là `TIN_DUNG_GIA`. Reviewer coi đây là đúng thiết kế, xem mục 6. Trên kq head, nhánh này cấp `GIET` cho đúng một ID là `g:kiem_v4:385:42`.

### Phép đóng đã chạy thử trên bản gợi ý

```
$ python3 -B V/out/kiem/tn_goi_y.py
[gợi ý | nguyen (goi y)] a135/a136/a137 rc = 0/0/0
[gợi ý | go A] a135/a136/a137 rc = 0/0/3  a137: DO:a137_…:Q5-1: rc=0
[gợi ý | go A+lenA] a135/a136/a137 rc = 0/0/3  a137: DO:a137_…:Q5-1: rc=0
[gợi ý | hang: bo so voi runtime] a135/a136/a137 rc = 0/0/3  a137: DO:a137_…:Q3-gan-lai: rc=0
[gợi ý | doi_ca khong sua] a135/a136/a137 rc = 0/0/3  a137: DO:a137_…:Q: không lời gọi nào của bộ ('—', ()) được sửa
[gợi ý | a138 × nạp KeyError] rc=4 HONG:a138_…:KeyError: 'nap module'
[gợi ý | a138 × g:kiem_v4:385:42] rc=3
[goi-y/C3-doc-tep-loi-OSError] ca=a135_… rc=4   "HONG:a135_…:FileNotFoundError: …"
```

`V/out/goi-y-r1.patch` mang nhãn "chưa chạy trên cây thật — executor tự áp, tự đo, tự chịu trách nhiệm commit". Bản gợi ý chưa chạy bộ test đủ, chưa chạy luật 9.

## 5. R4-01 và Q1–Q4

- **Hằng.** `BO_DOI_SO_DAC_TA` (dòng 1158–1160) khớp bảng §1.1 từng ký tự ở 5/5 bộ; bộ 3 là `U+000A U+000D U+000B U+000C U+001C U+001D U+001E U+0085 U+2028 U+2029 U+0020 U+0009`. Vế phải chỉ gồm literal, tuple, phép cộng và `chr(số)`; tên duy nhất được đọc là `chr`; mã nguồn phép gán không có ký tự ngoài ASCII (`V/out/kiem/hang_vs_dac_ta.log`).
- **Ba nguồn.** Chuỗi so đòi `goi`, `mong`, `mien` cùng bằng `dac_ta`, mỗi thứ đúng 5 phần tử.
- **Q1.** Đổi đồng thời lời gọi và `BO_SINH_MONG` ở từng bộ 1..5, thêm một biến thể đổi `bo_loai` (viết theo thứ tự đã sắp): head rc 3 `DO:a135_bo_sinh_dung_mien_dac_ta:miền đối số lệch đặc tả`, base rc 0 ở cả sáu. Lỗ R4-01 có thật ở base và đã đóng ở head.
- **Q2.** Bỏ bộ 4 ở cả hai nơi, thêm bộ thứ sáu ở cả hai nơi: head rc 3 (base cũng rc 3 vì chốt đếm cũ).
- **Q3.** Chín dạng dựng lại hằng kèm lệch đều rc 3 (gán tại chỗ từ `BO_SINH_MONG`, `AnnAssign`, walrus, biến vòng `for`, `globals()`, `setattr`, phép gán thứ hai, từ AST, từ lời gọi thực). Giữ literal rồi gán lại bằng `globals()` hoặc `setattr` mà không lệch thì rc 0: chốt thực chất neo vào literal, nên không có trạng thái nào che được một lần lệch.
- **Q4.** Bản nguyên vẹn rc 0.
- **Gỡ chốt.** Gỡ `== dac_ta` ⇒ a137 rc 3 `Q1-1: rc=0`; gỡ `_hang_doi_so_doc_lap()` ⇒ a137 rc 3 `Q3-MONG: rc=0`; đưa chốt về như base ⇒ a137 rc 3.
- **Từng biến thể của a137 chết đúng mệnh đề.** Thay câu `bang` cuối của a137 bằng lệnh in: dưới chốt nguyên Q4 = 0, mười biến thể còn lại = 3; gỡ neo thì Q1-1..5 về 0; gỡ kiểm hằng thì Q3-MONG/AST/goi về 0 (`V/out/kiem/tn_menh_de.log`). Không biến thể nào đỏ vì giàn.

## 6. Bảng 30 ID, ca a138 và mẫu đã kiểm

**Bảng.** 30 dòng, 30 ID duy nhất, trùng tập tồn kho; 3 `GIET` + 27 `TUONG_DUONG` + 0 chờ quyết định = 30. Băm nguồn đột biến của cả 30 ID khớp cột tồn kho. Hạng base trong bảng khớp `V/dau-vao/kq-base/kq.jsonl`, hạng máy head khớp `V/ra-executor/dau-head/kq.jsonl`.

**Ba ID `GIET`** (trường `giet`, `phan_hang` của kq head; đo lại bằng bộ quét ghim trên manifest con):

```
$ PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay V/out/manifest-con-5.jsonl ops/gate_output_doi_chieu_test.py --goc ops/gate_output_doi_chieu.py --ra V/out/kq-con-5.jsonl
SONG g:_thu_muc_dung_ten:309:52
SONG j1:kiem_ho_so:349:11
TONG 5 · GIET 3 · SONG_SACH 2 · CHI_LOI_VO_CAN 0 · LOI_CHAY 0
TAP_CON neo={… "test": "76bc4629…" …}          # rc 0, baseline SONG 98/98 ca
```

| ID | Hạng base | Head | Tín hiệu |
|---|---|---|---|
| `g:kiem_v4:385:42` | VO_CAN | GIET bởi a138 | `L8v4 không được lỗi khoá trên đánh giá hợp lệ: ('bo_sinh~',)` |
| `h2:BO_SINH_V4_PHU` | SONG | GIET bởi a138 | `phụ thuộc '~them~': mong ('not_measured', ['v4_phu_thuoc_la']), được ('passed', [])` |
| `k3:_kiem_tep:203:75` | SONG | GIET bởi a138 | `phụ thuộc 'prefixc1345d98…': mong ('not_measured', …), được ('passed', [])` |

**ID `VO_CAN` có `GIET` đúng lý do không.** Có, với giới hạn F2.1. Phép giết dựa hoàn toàn vào `except KeyError → bang(False)`: gỡ `try/except` thì rc 4 `HONG:…KeyError: 'bo_sinh~'` (`H2`). Reviewer chấp nhận vì đột biến ném `KeyError` trên mọi đánh giá hợp lệ, không có đường nào trả giá trị, nên một chốt so giá trị trả không bao giờ nổ; chốt "không được ném" là cách duy nhất trong write set. Đây là mở rộng so với lệ `TU_KIEM` của tệp, chủ kho nên biết.

**a138.** Bám nhãn có cấu trúc (`bo_sinh_cu_sau_cutover`, `v4_phu_thuoc_la`, trạng thái); kỳ vọng là literal và hằng riêng của bộ test, không tính bằng module. Chuỗi `"~them~"` trùng phần tử mà toán tử `h2` chèn; đây là đầu vào duy nhất phân biệt được đột biến ấy, và gỡ nó thì `h2:BO_SINH_V4_PHU` rc 0 (`H5`). a138 đứng sớm trong `CA` nên thành ca giết đầu tiên của 36 đột biến, trong đó 33 trước đây do `wc01`, `w12`, `wc06`, `wc02`, `wx02` giết; tất cả vẫn `GIET`, 0 tụt hạng. a137 không giết đột biến module nào, đúng vai.

**Mẫu ngẫu nhiên.** Hạt giống `20261211`, cố định trước khi đo. Cách chọn (`V/out/kiem/chon_mau.py`): 27 ID `TUONG_DUONG` sắp theo chuỗi, chia họ theo phần trước dấu `:` đầu tiên, duyệt họ theo thứ tự chuỗi, `random.Random(20261211).sample` với hạn ngạch j1 = 3, họ khác = 1. Ra 10 ID, đủ tám họ.

Phép so: nạp module gốc và bản đột biến (`src` của manifest) trong bộ nhớ, so giá trị trả, ngoại lệ, stdout, stderr, rc trên 186 hồ sơ land thật, 85 tệp đánh giá thật, mẫu tổng hợp, `main()` và đầu vào riêng từng ID (`V/out/kiem/vi_sai_tat_ca.log`).

| ID mẫu | Caller đã liệt kê | Qua API/CLI | Đầu vào phân biệt |
|---|---|---|---|
| `e:error:393:25` | `_ThamSo` chỉ dựng trong `main`; ngoài module không ai dùng | 2260 phép, 0 lệch (gồm 10 argv qua tiến trình con) | Chỉ khi gọi thẳng lớp riêng: `_ThamSo().error('x')` ném `SystemExit(2)` ↔ `(3)` |
| `g:_thu_muc_dung_ten:309:52` | `kiem_ho_so`, `kiem_v4`; qua đó `land_evidence_nguon.l8` | 3570 phép, 0 lệch (22 trạng thái thư mục) | Chỉ khi gọi thẳng hàm riêng: trả `…/\x00` ↔ `…/\x00~` |
| `h2:BO_SINH` | `_kiem_tep`, `kiem_v4`; ca `wc16` đọc thẳng hằng, lọc `v == "v4"` | 2524 phép, 0 lệch | Chỉ khi đọc thẳng hằng: `'~them~' in BO_SINH` |
| `i4:RE_TOKEN:luong_tu@13 +→*` | chỉ `token()` | 74557 phép, 0 lệch (vét cạn 16 ký tự, dài ≤ 4) | Chỉ khi đọc thẳng regex: `RE_TOKEN.match('')` |
| `i7:doc_danh_gia:77:16` | `_kiem_tep`, `kiem_v4`, `packet_loop._d2b_kiem` (hàm `neo`), `danh_gia_gate_test` | 23350 phép, 0 lệch (ký tự `\x0b \x0c \x1c–\x1e \x85 U+2028 U+2029`, 20000 dòng ngẫu nhiên) | Không tìm được, kể cả gọi thẳng |
| `j1:kiem_ho_so:349:11` | CLI `main`, `l8` | 4746 phép, 0 lệch | Không tìm được (`token()` chỉ trả `str` hoặc `None`) |
| `j1:kiem_v4:385:15` | `l8` | 4746 phép, 0 lệch | Không tìm được (`d` là `dict` hoặc `None`) |
| `j1:_kiem_tep:221:11` | `kiem_tep` từ CLI, `kiem_ho_so`, D2b | 2524 phép, 0 lệch (19 dạng bảng jobs) | Không tìm được |
| `k3:_kiem_tep:187:7` | như trên | 2524 phép, 0 lệch (27 băm đầu tệp) | Không tìm được (mọi khoá `BO_SINH` dài 64) |
| `kho:identity_85_11` | `_la_so` chỉ được `chon_provenance` gọi | 2524 phép, 0 lệch (30 dạng YAML của `run_id`/`attempt_yeu_cau`) | Chỉ với đối tượng có metaclass ghi đè `__eq__`, kiểu SafeLoader không sinh ra |

Kết luận của reviewer cho cả 10: `TUONG_DUONG` trong khung "caller thực của kho", là khung mà ví dụ ở đặc tả §2.2 dùng. Mười bảy ID ngoài mẫu cũng 0 lệch. Đối chứng: gốc so gốc 102226 phép, 0 lệch; `g:kiem_v4:385:42` 178 lệch; `k3:_kiem_tep:203:75` 2 lệch; `h2:BO_SINH_V4_PHU` 1 lệch.

Điểm chủ kho nên biết: `e:error`, `g:_thu_muc_dung_ten`, ba ID `h2` và `i4` phân biệt được nếu gọi thẳng tên riêng hoặc đọc thẳng hằng. Bảng executor có khai khung này. Nếu chủ kho muốn khung chặt hơn thì sáu ID ấy giết được bằng một dòng chốt mỗi ID.

## 7. Lớp `lap-luan-ke-thua-chua-doc-lai`

0 biểu hiện. Đã so từng dòng bảng 30 ID với bảng 23 ID của generation 1 và với module tại base r2:

- Số dòng trong 23 dòng kế thừa đều là số dòng r2 (khớp trường `dong` của manifest).
- Caller được cập nhật đúng: `kiem_mien` có thêm D2b (`packet_loop.py` 4012/4087/4104–4128, `merge_commit` qua `type(v) is str` và `SHA_RE`); `token`, `doc_danh_gia`, `BO_SINH` có thêm `kiem_v4`; `wc16` đọc `BO_SINH`.
- `_tep_trong` viết lại ở wp1553 r3 vẫn chỉ trả `Path` hoặc `None`.
- Thứ kế thừa còn lại là tên bộ đếm mang số dòng r1 (`i7_66`, `j1_126`…); bảng có khai và neo đo được kiểm duy nhất trên module r2.

Nguồn đối chiếu: `V/dau-vao/tu-lieu-r1/` không tồn tại trong gói. Reviewer đọc `bang_23_id.md` (sha256 `a9cc1aa4…`) ở `…/r1569/exec1/tl-r1/`, là đường dẫn mà `V/ra-executor/luot1-dung/PROMPT-luot1.md` giao cho executor. Tệp khớp `SHA256SUMS` cùng thư mục; không đối chiếu được với băm `tu_lieu.tar.gz` của đặc tả vì gói ấy không có ở đó.

## 8. §4 Không đổi và phân loại M3 Windows

- Module không sửa (băm bằng base). 88 hàm `@ca` của base còn đủ, đúng thứ tự; thêm `a137_danh_tinh_doi_so_neo_dac_ta`, `a138_v4_khoa_bo_sinh_va_phu_thuoc`, không trùng tiền tố.
- Bộ test đủ, reviewer chạy một lần trên HEAD: rc 0, 485 giây, stderr rỗng.

```
CA: 84/84 dat
DOT BIEN: 247/247 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

- Bốn dòng trên khớp mẫu consumer `MOI` của `ops/gate_output_doi_chieu_test.py` trong `.claude/dev/ci_dang_ky_test.py`; mẫu không ghim số ca.
- Ruff 0.15.15 `--select F --no-cache`: rc 0 ở cả head và base.
- §2.4: a137 bám tiền tố `miền đối số lệch đặc tả:` của thông điệp trong chính bộ test, theo tiền lệ a136, để tách hai câu `bang` của `kiem_bo_sinh`. Chiều hỏng là đỏ giả. Không tính finding.

**M3: `required`.** ADR-0060 M3 bước 2 khớp: diff thêm ba dòng chứa `encoding=` trong tệp `*.py` (`_hang_doi_so_doc_lap`, đầu a137, `prov.write_text(…)` của a138). Khi chạy Windows nên nhìn riêng a137 (nạp lại nguồn 11 lần, vá `Path.read_text` ở lớp `Path`, `tam()` lồng) và a138 (`write_text` không `newline=""`).

## 9. Không đo được và sai sót của chính reviewer

- KHÔNG ĐO ĐƯỢC: hành vi Windows của ca mới (không có máy Windows trong lượt này).
- Không tự đo, chỉ đối chiếu hiện vật: bộ test B, `land_evidence_nguon.py --root .`, selftest (không thuộc danh sách lệnh được chạy); luật 9 đủ 1062 trên head (chỉ chạy 5 ID); thời gian ba cặp (executor: trung vị +4,95 s, lớn nhất +11,42 s; lượt 485 s của reviewer chạy trên máy bận, không so được).
- Lần khởi động đầu của bộ test đủ hỏng trước khi test chạy (rc 127, thiếu `/usr/bin/time`); bộ test đủ thực chạy một lần.
- Giàn của reviewer sai ba lần và đã sửa: chèn câu lệnh Q3 sau khối `__main__`; cho `kiem_tep` duyệt cả `ops/land`; dùng `/tmp` chung làm 8 phép báo lệch giả ở hai ID mẫu. Nguyên nhân lần ba đã đo: module gốc so với chính nó cho 913/3000 kết quả khác khi thư mục cha bị xáo trộn, 0/3000 khi yên tĩnh (`V/out/kiem/tn_nhieu_cha.log`). Log lượt lỗi giữ ở `V/out/kiem/vi_sai.luot1-tmp-chung.log`.
- Lượt vi sai bị dừng để lại `/tmp/rv_vs_mzx1wy21` (23 tệp fixture tổng hợp) ngoài `V/out`. Reviewer đã thử xoá nhưng lệnh bị từ chối quyền; phiên điều phối xoá giúp.
- Ghi nhận ngoài ứng viên: đặc tả §3 nhắc phản chứng "AST không đọc được ⇒ đỏ" của a136; reviewer không thấy biến thể ấy trong a136 ở base lẫn head.

## 10. Chỉ mục bằng chứng (dưới `V/out/`)

| Tệp | Nội dung |
|---|---|
| `full-A-run1.{stdout,stderr,rc}` | bộ test đủ trên HEAD |
| `kq-con-5.jsonl`, `quet-con-5.{stdout,rc}`, `manifest-con-5.jsonl` | bộ quét ghim trên 5 ID |
| `kiem/hang_vs_dac_ta.log` | hằng so bảng §1.1 |
| `kiem/tn_r401.log`, `kiem/tn_r401_b.log` | Q1–Q4 trên head và base |
| `kiem/tn_go_chot.log`, `kiem/tn_menh_de.log`, `kiem/tn_ast_lech.log`, `kiem/tn_bo_sung.log` | gỡ chốt, từng mệnh đề, hệ quả, tự kiểm của a137 |
| `kiem/tn_a138.log` | a138: H1–H5 |
| `kiem/doi_chieu_kq.log`, `kiem/trich_30.log` | kq base so head, 30 đột biến |
| `kiem/chon_mau.log`, `kiem/vi_sai_tat_ca.log` | mẫu và so vi sai 27 ID cùng đối chứng |
| `goi-y-r1.patch`, `kiem/tn_goi_y.log`, `kiem/tn_goi_y_c3.log` | bản gợi ý và phép đóng |

KET_LUAN: request_changes
