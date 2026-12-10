VERDICT: approve · reviewed_sha: 6e16e0fa6cc7197fb8a30440ad0ecc2fd12bd3a4

# Review mã lượt 3/4 — packet `dot-b-rang` r2 g2 (#1570)

Reviewer độc lập, chỉ đọc, khác provider với executor. Nguồn tiêu chí: đặc tả đóng băng `dot-b-rang-r2.md` (tự băm
`698c93fd…a470`, khớp), `docs/PROTOCOL_DA_PHIEN.md` §8 và §8.3, ADR-0060 M1/M2/M3, hai verdict trước
(`../dau-vao/review1/VERDICT.md`, `../dau-vao/review2/VERDICT.md`). Mọi tệp tôi tạo nằm dưới `../out/` (script `../out/scripts/`,
log `../out/*.log`, dữ liệu tạm `../out/tmp/`); `<rv3>` dưới đây là thư mục review. Clone không bị sửa:
`git status --porcelain --ignored` sau mọi phép đo chỉ có `!! .claude/.packet_state/` (hook phiên tạo trước lệnh đầu tiên của tôi).

**Kết luận.** F1–F5 đều đóng theo phép đo tôi tự chạy; không có finding mới; không lớp nào còn biểu hiện mở đo được. Bản vá CRLF
không làm mù chốt nào: trên Linux nó là phép đồng nhất (0/52 lời gọi module có CR trong stdout, 0/695 đột biến đưa CR vào nguồn), và
18/18 đối chứng âm vẫn đỏ dưới cả LF lẫn CRLF. `approve` chỉ phủ phần review mã của đúng SHA này. Bốn điều kiện trước merge chưa có
phép đo nào tôi kiểm được và verdict này không thay thế (mục 10): lượt Windows M3 (`required`), luật 9 đủ 695, selftest, ba cặp thời
gian base/head trên đúng bytes ứng viên.

## 0. Danh tính đã tự xác minh

| Mục | Kết quả đo |
|---|---|
| HEAD / cha / ông / base | `6e16e0fa6cc7…` / `257b06f31778…` / `51a8a1bc196d…` / `24d624aa0e04…`; clone đầy đủ (`is-shallow-repository` = false), `core.abbrev` 7 |
| Tree / blob test HEAD | tree `af40b0e5…f2bc` = tree executor tính trước khi có commit; blob `60a21633…8c61` = handoff |
| sha256 test HEAD | `c99d9627e2824d193685a90c38145cb208fbd90a6a513caa6301792822f69072` (khớp) |
| `git diff --numstat 24d624a...HEAD` | `169 0 ops/land_evidence_nguon_test.py` (1 tệp, đúng write set, dưới trần 420); `git diff --check` rc 0 |
| Rework 2 `git diff 257b06f HEAD` | `3 3`: ba lần thêm `.replace("\r\n", "\n")` tại `:185`, `:293`, `:305`; trùng từng byte với `rework.patch` của executor |
| Module / bộ quét / đặc tả / tồn kho / manifest | `47db3cf8…6691` / `1b3e4a9e…c0c` / `698c93fd…a470` / `08d74e06…b490b` / `a4ed8c0e…0452` (khớp §Định danh, §1.2) |
| Hiện vật executor | `sha256sum -c ../ra-executor.sha256` (chạy trong `../ra-executor/`): 64/64 OK |
| Manifest | 187/187 ID tồn kho có trong `manifest.jsonl`; sha256 `src` khớp cột tồn kho (0 lệch) |
| Ruff F 0.15.15 `--no-cache` | HEAD `All checks passed!` rc 0; base (trích `24d624a`) `All checks passed!` rc 0 ⇒ delta 0 |

## 1. Đối chiếu lượt trước: bảng đóng finding

| Finding (lớp) | Phép đóng theo verdict gốc, tôi tự chạy | Output thật | Nhãn §8 | Đóng? |
|---|---|---|---|---|
| F1 `g:_thoi_diem:249:62` (`tuong-duong-co-dau-vao-phan-biet`) | `python3 -I -B ../out/scripts/cli_phan_biet.py` (CLI thật, module gốc và toàn văn `src` đột biến); hàng bảng phải là `NGOAI_HOP_DONG` với (a) đúng cặp dòng, kèm (b)(c) | Ả Rập `KHAC=True`, toàn chiều rộng `KHAC=True`, ASCII `KHAC=False`, readback hỏng `KHAC=False`. Hàng bảng `SONG/SONG/NGOAI_HOP_DONG`; (a) `before`/`after` trùng dòng tôi đo (`…Invalid isoformat string: '٢٠٢٦-10-16T03:04+00:00'` → `…'٢٠٢٦-10-16T03:04Z'`), rc [2, 2]; (b) 93 consumer; (c) lý do theo từng consumer, nêu đúng ID | ĐÃ VÁ THẬT | **ĐÓNG** |
| F2 `b:_la_nguon:212:39:ve0` (cùng lớp) | Luật 9, bộ quét ghim, manifest con 5 ID (mục 5.3); gọi trực tiếp `truong_token_va_la_nguon.py` | `GIET · ['c44_ham_tra_ve_va_l8_tuy_chon'] · hong [] · DO:c44…:nguon tep voi ho so duoi tep`; gọi trực tiếp: gốc `True`, đột biến `False` | ĐÃ VÁ THẬT | **ĐÓNG** |
| F3 c43, đường tạm không chính tắc (`ky-vong-duong-dan-khong-chinh-tac`) | `c43_duong_tam.py` với tạm qua symlink và tạm có dấu cách | `tam qua symlink (<rv3>/out/tmp/lien_ket): rc=0`; `tam chinh tac (<rv3>/out/tmp/co cach): rc=0`; hai dòng đối chứng `rc=0` | ĐÃ VÁ THẬT (Linux) | **ĐÓNG**; vế Windows xem F5 |
| F4 `g:kiem_ho_so:335:59` (`phan-hang-ngoai-hop-dong-khong-du-bang-chung`) | Luật 9 (cùng lượt 5 ID) | `GIET · ['c41_truong_cau_truc_va_cli'] · hong [] · DO:c41…:truong danh sach nguon rong`; đo trực tiếp: gốc `['không có']`, đột biến `['không có~']` | ĐÃ VÁ THẬT | **ĐÓNG** |
| F5 c43 đỏ khi stdout CLI là CRLF (`ky-vong-duong-dan-khong-chinh-tac`) | (1) `c43_crlf.py <test> c43… {lf,crlf} <tạm>` với tạm chính tắc, symlink, dấu cách: phải xanh. (2) `c43_duong_tam.py`: phải xanh. (3) Luật 9 `g:main:572:67`: phải `GIET`; c43 trên đột biến dưới CRLF: phải đỏ. (4) Lượt Windows M3 | (1) 6/6 `rc=0`. (2) 4/4 `rc=0`. (3) `GIET · c43 · DO:c43…:duong CLI: thieu '<rv3>/out/tmp/scan/len_cay_…/kho/ops/land'`; đột biến 572:67 và 551:20 dưới LF và CRLF: 4/4 `rc=3`. Đối chứng: bản cha `257b06f` dưới CRLF `rc=3 DO:c43…:duong CLI`. (4) KHÔNG ĐO ĐƯỢC (container Linux) | ĐÃ VÁ THẬT trên phạm vi đo được; không phải VÁ SINH LỖI MỚI (mục 3.3, 3.4) | **ĐÓNG** trên Linux và mô phỏng CRLF; vế Windows gốc chờ M3 |

## 2. Bảng lớp (ADR-0060 M2, §8.3)

Đếm: **0 lớp có finding mở, 0 biểu hiện mở.** Một lớp còn phần `chua_do_duoc` (Windows gốc), thẩm quyền đo thuộc lượt M3 của phiên
điều phối. Chuyển tiếp lượt 2 → 3: U = {`ky-vong-duong-dan-khong-chinh-tac`}, biểu hiện duy nhất còn mở của U (F5) đã vá thật theo
phép đo của tôi; theo chữ §8.3 tôi không ghi cả lớp là ĐÃ VÁ THẬT khi còn một phép đo chưa làm được.

| Slug lớp | Biểu hiện (ID / dòng / ca) | Mức cao nhất còn mở | Cách vá chung | Phép đóng (phải đỏ / phải xanh) |
|---|---|---|---|---|
| `ky-vong-duong-dan-khong-chinh-tac` (lượt 1; tái diễn lượt 2) | F3 (`51a8a1b`, đường chưa `resolve()`, tách khoảng trắng): đóng. F5 (`257b06f`, `:298` so dòng đầu trên bytes chưa chuẩn hoá kết thúc dòng): đóng trên phạm vi đo được. Quét lại ở lượt này MỌI phép so trên stdout/stderr/rc tiến trình con trong phần thêm, 14 chỗ (mục 3.1): chỉ `:298` nhạy kết thúc dòng, nay đã qua chuẩn hoá ở cả ba điểm decode (`:185`, `:293`, `:305`). Mọi đường dẫn trong phần thêm đã đọc (mục 3.4): không thấy biểu hiện mới | — (0 mở); `chua_do_duoc`: Windows gốc | Đã áp: chuẩn hoá `\r\n` → `\n` ngay sau decode, giữ `goc.resolve()` và ranh giới `" " + duong` | Đã chạy (mục 3.2): xanh 6/6 + 4/4 + c41–c44 dưới CRLF bằng hai cách mô phỏng; đỏ 4/4 trên hai đột biến đường dẫn, đỏ 18/18 đối chứng âm, `GIET` 3/3 ở luật 9. CÒN LẠI: lượt Windows M3 (§5 bước 1) — c41–c44 không được nằm trong tập đỏ của head ngoài tập đỏ của base. Nếu đỏ, lớp mở lại |
| `tuong-duong-co-dau-vao-phan-biet` (lượt 1) | F1, F2: đóng. Mẫu 6 ID lượt này (mục 6): 0 đầu vào phân biệt trong miền kiểu mà bảng nêu | — (ĐÃ VÁ THẬT) | — | Đã chạy: mục 1, mục 6 |
| `phan-hang-ngoai-hop-dong-khong-du-bang-chung` (slug dự kiến §6; lượt 1) | F4: đóng. Mẫu 8 ID + quét cả 37 hàng `NGOAI_HOP_DONG` (`../out/quet_nhd37.log`): 37/37 chỉ đổi văn bản tự do (hậu tố/tiền tố `~` trong câu, độ dài cắt trích đoạn `[:60]`/`[:90]`, bỏ `.strip()` của trích đoạn, chuỗi Python in lại); 37/37 có (a)(b)(c), 93 consumer, đủ 5 consumer tối thiểu của §2.2 | — (ĐÃ VÁ THẬT) | — | Đã chạy: mục 1, mục 6 |
| `lap-luan-ke-thua-chua-doc-lai` (slug dự kiến §6) | 0 biểu hiện (mục 8) | — | — | — |
| `dot-bien-song-chua-phan-hang` (slug dự kiến §6) | 0 biểu hiện: 187/187 ID có đúng một trạng thái (mục 4) | — | — | — |
| `nghiem-thu-khong-co-lap-chot-dich` (lịch sử #1539, R4-02) | Đóng có bằng chứng, đo lại ở lượt này trên bản sao tạm ngoài clone (mục 5.1) | — | — | Đã chạy: gỡ hoặc làm yếu chốt `:1138` theo 11 cách ⇒ c39 đỏ 11/11; nguyên vẹn xanh |

## 3. F5 và bản vá CRLF

### 3.1 Mọi đường vào của lớp (tự liệt kê, không lấy danh sách executor làm trần)

`../out/duong_vao_lop.log` (awk trên dòng 176–330 của HEAD). 14 chỗ dùng đầu ra tiến trình con:

| Dòng | Phép so | Nhạy kết thúc dòng trước bản vá? |
|---|---|---|
| `:186` | `r.returncode == mong`; `not r.stderr`; `ra.splitlines()[-1:] == ["TỔNG: …"]` | Không (`splitlines` nhận cả `\r\n`) |
| `:188` | `db_tu(ra.split("\nland_evidence_nguon:", 1)[0], …)` | Không (`"\r\n…"` vẫn chứa `"\n…"`; `\r` dư bị `split()` bỏ) |
| `:197`, `:199` | trường `(token: …)` tách theo `(token: `, `)`, `, ` | Không |
| `:211` | chuỗi con `ĐỎ ops/land/<TEN>: 1 ` | Không |
| `:229` | `db_tu(ra.split("—", 1)[0], "CHO_DIEN")` | Không |
| `:236` | rc và stderr rỗng (không decode stdout) | Không |
| `:295`, `:299` | `db_tu` theo từ | Không |
| `:298` | `ra.partition("\n")[0].endswith(" " + duong)` | **Có** (F5) |
| `:300–301` | dòng tóm tắt qua `splitlines()`, sáu số nguyên, rc, stderr | Không |
| `:306` | rc, stderr, đúng 2 dòng, dòng cuối `TỔNG: KHÔNG ĐO ĐƯỢC` | Không |

Phần thêm ở c37/c39 (`:1138`, `:1208–1219`) không có tiến trình con (đếm 0). c44 không gọi tiến trình con (đo: 0 lời gọi). Danh
sách năm đường so theo vị trí dòng của executor (`lop-truoc-khi-sua.yaml`) nằm trọn trong bảng trên; tôi không tìm thấy đường
nào executor bỏ sót. Bản vá đặt ở điểm decode nên phủ cả 14 chỗ, không chỉ `:298`.

### 3.2 Ma trận đo (`../out/f5_dong.log`, `../out/f5_crlf3.log`)

Script lượt 2 `c43_crlf.py` chỉ bọc lời gọi dạng `python -B <MA> …`, nên bỏ qua lời gọi thứ ba của c43 (nhánh thiếu YAML,
`python -B -c "…runpy…" <MA>`, điểm decode `:305`). Tôi viết `../out/scripts/crlf3.py` phủ cả ba điểm decode bằng HAI cách độc lập:
`boc` (tiến trình con chạy module sau `sys.stdout.reconfigure(newline='\r\n')`, tức `TextIOWrapper` dịch thật) và `byte` (đổi
`b"\n"` thành `b"\r\n"` trên bytes đã bắt).

```
$ cd repo; export PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1
## A. c43_crlf.py trên HEAD, tạm {that, lien_ket (symlink), "co cach"} × {lf, crlf}
c43_dem_cli_va_thieu_yaml · newline=lf   · loi goi module boc=2 · rc=0 ''      (×3)
c43_dem_cli_va_thieu_yaml · newline=crlf · loi goi module boc=2 · rc=0 ''      (×3)
## B. c43_duong_tam.py
tam chinh tac (<rv3>/out/tmp/that): rc=0 · tam qua symlink (<rv3>/out/tmp/lien_ket): rc=0
tam chinh tac (<rv3>/out/tmp/co cach): rc=0 · tam qua symlink (<rv3>/out/tmp/co cach): rc=0
## C. đối chứng bản cha dưới CRLF
test_257b06f.py: newline=lf rc=0 · newline=crlf rc=3 "DO:c43_dem_cli_va_thieu_yaml:duong CLI: thieu '<rv3>/out/tmp/that/len_cay_…/kho/ops/land': …"
test_51a8a1b.py: newline=lf rc=0 · newline=crlf rc=0
## E. đột biến đường dẫn (LAND_EVIDENCE_NGUON_MA=<src manifest>), c43 phải đỏ
g:main:572:67: lf rc=3 · crlf rc=3  "DO:c43…:duong CLI: thieu '…/kho/ops/land': … dưới ~<rv3>/out/tmp/that/len_cay_…/kho/ops/land"
g:main:551:20: lf rc=3 · crlf rc=3  "DO:c43…:thieu truong {'vang.yaml'}: KHÔNG ĐO ĐƯỢC ~vang.yaml: FileNotFoundError: …"
## F. crlf3.py trên HEAD, cả ba điểm decode
c41 · nl=crlf · cach=boc  · goi module=37 · stdout co CRLF 37/37 · rc=0      c41 · cach=byte · 37/37 · rc=0
c42 · nl=crlf · cach=boc  · goi module=12 · stdout co CRLF 12/12 · rc=0      c42 · cach=byte · 12/12 · rc=0
c43 · nl=crlf · cach=boc  · goi module=3  · stdout co CRLF 3/3   · rc=0      c43 · cach=byte · 3/3   · rc=0
c44 · nl=crlf · goi module=0 · rc=0 (hai cách)
## G. crlf3.py trên bản cha 257b06f: c43 rc=3 (cả boc lẫn byte)
```

### 3.3 Bản vá có làm mù chốt nào không

Hai câu hỏi của đề bài, mỗi câu một phép đo.

**Một đột biến trước bị giết nay sống?** Không, và trên Linux là không thể:
- `.replace("\r\n", "\n")` chỉ đổi chuỗi có `\r\n`. Trên Linux, stdout của module gốc không có CR ở lời gọi nào:
  `c41 … stdout co CRLF 0/37`, `c42 … 0/12`, `c43 … 0/3` (`crlf3.py … lf byte -`, mục J của `f5_crlf3.log`).
- Không đột biến nào đưa CR vào module: quét 695 dòng `src` của manifest, `so dot bien co dong THEM chua CR (\r, \x0d, chr(13)): 0`;
  module gốc không có chuỗi `\r`; phần thêm của bộ test không có `\r` ngoài ba chỗ `.replace` (đếm 3 và 0).
- Do đó với cả 695 đột biến, `ra` trước và sau bản vá giống nhau từng ký tự trên Linux, mọi `bang()` cho cùng kết quả ⇒ phân hạng
  dưới `6e16e0f` bằng phân hạng dưới `257b06f`. Bằng chứng dương: luật 9 trên 5 ID chọn theo ba điểm decode (mục 5.3) ra `GIET` 5/5,
  đúng ca và đúng thông điệp chốt như `kq-187.jsonl`; `kq-187.jsonl` của executor đo trên bytes `c99d9627…` vẫn 129 `GIET`
  (c41 55, c42 54, c43 11, c44 9, bằng lượt 2), 129/129 bắt đầu `DO:<ca giết>:`, 0 `HONG`.

**Một phép so đòi chính xác dòng nay nhận cả dòng sai?** Không. Đối chứng âm (`crlf3.py … byte <phá>`, phá trên bytes stdout đã
bắt), mỗi phép dưới LF và dưới CRLF:

| Phá | Ca | LF | CRLF |
|---|---|---|---|
| nối thêm một dòng `x` cuối stdout | c41, c42, c43 | rc 3 ×3 | rc 3 ×3 |
| thêm dấu cách cuối dòng `TỔNG: …` | c41, c42, c43 | rc 3 ×3 | rc 3 ×3 |
| thêm `X` sau đường tuyệt đối ở dòng đầu | c43 | rc 3 `duong CLI` | rc 3 `duong CLI` |
| dán `dưới` vào đường (bỏ ranh giới dấu cách) | c43 | rc 3 `duong CLI` | rc 3 `duong CLI` |
| thêm chữ số vào dòng tóm tắt | c43 | rc 3 `dem CLI` | rc 3 `dem CLI` |

18/18 đỏ bằng `DO:<ca>:`. Thứ duy nhất chốt `:298` nay nhận thêm là một CR đứng ngay trước LF, tức đúng dạng kết thúc dòng của
Windows; nó không thuộc nhãn, đường dẫn, khoá hay số đếm. Ghi nhận: kết thúc dòng chỉ có CR lẻ thì c43 vẫn đỏ (`pha=cr_le` rc 3);
Python trên Windows không sinh dạng ấy.

### 3.4 Biểu hiện mới trên Windows: đọc từng phép so và từng đường dẫn trong các dòng thêm

Tôi KHÔNG ĐO ĐƯỢC Windows (container Linux). Dưới đây là kết quả đọc mã, đối chiếu `ops/land_evidence_nguon.py`:

| Dòng test | Kỳ vọng | Phía module | Nhận định cho Windows |
|---|---|---|---|
| `:211` | `ĐỎ ops/land/<TEN>: 1 ` | `:546` nhãn qua `.as_posix()` | Không phụ thuộc dấu phân cách |
| `:212–214` | từ `'thu/'`, `'vang.txt'` | `:345` in `repr` của chuỗi YAML | Không phụ thuộc |
| `:217–218` | từ `pr9001-thu-provenance/` | `:328` in `prov.name` + `/` viết cứng | Không phụ thuộc |
| `:295` | từ `vang.yaml`, `FileNotFoundError` | `:546` nhãn tương đối một thành phần; `:551` tên kiểu | Không phụ thuộc |
| `:297–298` | `str(goc.resolve() / "ops/land")`, đứng cuối dòng đầu, sau một dấu cách | `:537` `Path(a.root).resolve()`, `:572` `{goc / THU_MUC}` | Hai vế dựng bằng cùng biểu thức `Path` trên cùng đường ⇒ cùng dấu phân cách, cùng dạng tên dài khi tạm là tên 8.3; mô phỏng gần nhất đo được: symlink xanh |
| `:303–306` | đúng 2 dòng, dòng cuối `TỔNG: KHÔNG ĐO ĐƯỢC` | `:541` | Sau chuẩn hoá CRLF: xanh ở mô phỏng (3/3 lời gọi có CRLF) |
| `:317` | `phan_giai("*.txt", …) == pv / "a.txt"` | `:219` `Path(glob…)` | `Path` chuẩn hoá `/` lẫn `\`; không dự báo lệch |
| `:320` | `_la_nguon(f, "a.txt", goc, f / "x.yaml") is True` | `:212` `tep.resolve()` với `tep` nằm "dưới" một tệp | **Điểm cần nhìn ở lượt M3.** Nguồn `ntpath._getfinalpathname_nonstrict` của Python 3.13 tại máy này: `allowed_winerror = 1, 2, 3, 5, 21, …` (có 3, không có 267), tức `realpath` không ném khi Windows trả mã lỗi 3 (đường không tồn tại) và ném nếu trả 267 (không phải thư mục). Tôi cho rằng NTFS trả mã 3 cho thành phần trung gian là tệp, nhưng không đo được; nếu ném, c44 thoát 4 (`HONG`) trên head mà không có trên base |

Mọi chỗ kiểm stderr chỉ đòi rỗng. Mọi lời gọi tiến trình con dùng danh sách đối số (không qua shell). Module tự `reconfigure`
stdout sang UTF-8 (`:68–70`) trước khi in, kể cả khi chạy qua `runpy`. Tôi không dự báo biểu hiện mới nào; đây là đọc mã, không
phải phép đo, nên M3 vẫn là `required` (mục 9).

## 4. Đối chiếu đặc tả từng mục

| Mục | Kết luận | Bằng chứng |
|---|---|---|
| §2.1 R4-02 | ĐẠT | `test:1138` `bang(set(vu_tru[:128]) == {chr(i) for i in range(128)}, "mien_ascii: …")`: vế phải dựng từ `range`, không đọc `vu_tru`; chốt category ngoài ASCII (`:1139–1142`) giữ nguyên. Răng đo ở 5.1 |
| §3 P1–P4 | ĐẠT | c39 `:1208–1219`: P1 `chr(129)` thay U+0000, P2 `range(127)` rồi `chr(129)`, P3 `chr(129)` tại U+0041, P4 bản sao nguyên vẹn; qua `nap_sua` (neo đúng một lần, chỉ trong bộ nhớ); đòi rc 3 + `DO:c37…:mien_ascii:` + 0 ô, P4 rc 0 + 648 ô. Bộ test đầy đủ xanh (5.2) ⇒ phản chứng cũ của c36/c37/c39/c40/`wc*` giữ hành vi (`DOT BIEN 145/145`, `WAVE C … 12/12 … 14/14`) |
| §2.2 phân hạng 187 ID | ĐẠT | Mẫu ngẫu nhiên 6 `TUONG_DUONG` + 8 `NGOAI_HOP_DONG` đúng cả (mục 6); quét 37/37 `NGOAI_HOP_DONG` và đọc 21/21 lập luận `TUONG_DUONG` không thấy ID sai hạng |
| §2.2 dòng tổng | ĐẠT | `TONG GIET 129 · TUONG_DUONG 21 · NGOAI_HOP_DONG 37 · CHO_QUYET_DINH 0 · cong 187`. Tôi đếm lại (`../out/kiem_bang.log`): 187 hàng, 187 ID khác nhau, đúng tập tồn kho (0 thiếu, 0 thừa; tệp tồn kho có thêm một dòng chú thích `# TONG …`); mỗi ID một trạng thái trong ba giá trị; hạng base khớp tồn kho 187/187; hạng head khớp `kq-187.jsonl` 187/187; `GIET` của bảng = `GIET` của `kq-187` (129, 0 lệch hai chiều) |
| §2.3 hai ID ngoại lệ | ĐẠT | Chỉ đúng 2 hàng (`d:map_khong_trung:285:39`, `:288:48`) dẫn issuecomment-7369346576, cả hai `TUONG_DUONG`; không hàng nào khác viện dẫn |
| §2.4 không `GIET` → hạng khác | KHÔNG ĐO ĐƯỢC | Cần luật 9 đủ 695 trên head (phiên điều phối đo; tôi chỉ được ≤ 5 ID). Lập luận cấu trúc, không thay phép đo: diff là +169 −0, mọi ca cũ ngoài c37/c39 giống hệt base theo AST, c37/c39 chỉ thêm chốt không đọc module; bộ quét xếp `GIET` khi có bất kỳ ca nào ra tín hiệu chốt, nên ca mới không thể làm mất một kill cũ |
| §2.5 ca mới bám nhãn/trường | ĐẠT | Mục 7 |
| §4 không sửa ngoài write set | ĐẠT | Mục 0 |
| §4 tên ca cũ | ĐẠT | AST (`../out/ast_s4.log`): base 52 ca, head 56; 0 ca mất hoặc đổi tên; thứ tự ca cũ giữ nguyên; ca mới `c41`–`c44`; không trùng tên, không trùng tiền tố |
| §4 khuôn đầu ra / consumer `MOI` | ĐẠT | Định nghĩa cấp module: 127 ở base, 133 ở head; chỉ thêm `db_tu`, `db_cli`, `c41`–`c44`; chỉ `c37` và `c39` có AST khác; `main`, `chay_ca`, `chay_dot_bien`, `phan_hang`, `DOT_BIEN`, `TU_KIEM`, `MA_TRAN`, `ID_TEP` và mọi câu lệnh cấp module giống hệt. Đầu ra lượt chạy của tôi khớp regex `MOI` ở `.claude/dev/ci_dang_ky_test.py:60`: `MOI khop: True`. Bộ test A đọc `ID_TEP`/`MA_TRAN` của bộ B qua AST (`gate_output_doi_chieu_test.py:2058`): `kiem_id_hai_tep()` trên HEAD không ném (`../out/bo_a_doc_bo_b.log`) |
| §4 thời gian | KHÔNG ĐO ĐƯỢC theo phương pháp đặc tả | Executor tự khai không đo lại trên bytes này. Tôi chỉ có hai lượt chạy: một cặp cùng máy và ước lượng theo thành phần (5.4). Ba cặp xen kẽ trên đúng bytes còn nợ (mục 10) |
| §5.1 | ĐẠT trên Linux | Mục 5.2. Windows: M3 |
| §5.2 | KHÔNG ĐO ĐƯỢC (không chạy) | Ngoài các lệnh được phép. Executor khai rc 0, `CA: 53/53`, `DOT BIEN: 158/158` trên bytes này (`5.2.log`); tôi chỉ đo phần bộ A đọc bộ B (hàng trên) |
| §5.3 | ĐẠT | `python3 -B ops/land_evidence_nguon.py --root .` trên HEAD: `land_evidence_nguon: 157 ĐẠT · 25/28 miễn trừ (băm khớp) · 0 vi phạm · 0 KHÔNG ĐO ĐƯỢC · tổng 182`, `TỔNG: ĐẠT`, rc 0 |
| §5.4 selftest | KHÔNG ĐO ĐƯỢC | Đề bài cấm chạy `scripts/tl.py` |
| §5.5 / §5.6 / §7 | ĐẠT | Mục 0 |
| §5.7 | KHÔNG ĐO ĐƯỢC (đủ 695) | Xem §2.4. Trong tập 187: bảng khớp `kq-187.jsonl`; lượt 5 ID của tôi `GIET` 5/5 |
| §5.8 | ĐẠT | `phan-chung.tsv` 215 hàng: 4 hàng R4-02, 187 hàng §2.2 (mỗi ID một hàng), 24 hàng F5 và đối chứng dòng; `bang-ton-kho.tsv` có dòng tổng cộng 187 |

## 5. Bằng chứng chạy được khác

### 5.1 Răng chốt R4-02, đột biến CA trên bản sao tạm ngoài clone

`../out/tmp/ban_sao/ops/` trích bằng `git archive HEAD` (bốn tệp; băm test `c99d9627…`). `../out/scripts/rang_r402_ban_sao.py` ghi đè
tệp test của BẢN SAO với chốt `:1138` bị gỡ hoặc làm yếu, rồi một tiến trình con nạp bản sao và chạy c39 (c39 tự `nap_sua` đọc lại
chính tệp bản sao, nên các bản lồng P1–P4 mang cùng chỗ sửa). Cuối cùng khôi phục bytes gốc (`ban sao khoi phuc: c99d9627e2824d19`).

```
$ python3 -B out/scripts/rang_r402_ban_sao.py out/tmp/ban_sao
nguyen_ven:                c39 0
go_chot:                   c39 3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
ky_vong_tu_chinh_vu_tru:   c39 3 DO:c39_…:P1: rc=0, o=648,      (set(vu_tru[:128]) == set(vu_tru[:128]))
ky_vong_tu_ban_sao_vu_tru: c39 3 DO:c39_…:P1: rc=0, o=648,
chi_dem_128_khac_nhau:     c39 3 DO:c39_…:P1: rc=0, o=648,
chi_kieu_str_do_dai_1:     c39 3 DO:c39_…:P1: rc=0, o=648,
bo_U0000:                  c39 3 DO:c39_…:P1: rc=0, o=648,
bo_U007F:                  c39 3 DO:c39_…:P2: rc=0, o=648,
chi_hai_dau:               c39 3 DO:c39_…:P3: rc=0, o=648,
tap_con_noi_them_U0081:    c39 3 DO:c39_…:P1: rc=0, o=648,
duoi_U0100:                c39 3 DO:c39_…:P1: rc=0, o=648,
dao_dieu_kien:             c39 3 DO:c39_…:P1: rc=0, o=648,
```

Gỡ chốt thì c39 đỏ, và đỏ vì P1 chạy ra `rc=0, o=648`: không chốt nào khác của c37 bắt được việc đổi danh tính (158 giá trị và 648 ô
vẫn giữ). Thay kỳ vọng bằng chính `vu_tru` cũng đỏ ⇒ vế phải phải độc lập với `vu_tru`. P1, P2, P3 mỗi cái có một biến thể chỉ nó
bắt (`bo_U0000` → P1, `bo_U007F` → P2, `chi_hai_dau` → P3) ⇒ ba phản chứng có răng riêng. 11/11 biến thể yếu đều đỏ; nguyên vẹn xanh.

### 5.2 Bộ test đầy đủ trên HEAD (lượt 1/2)

```
$ git rev-parse HEAD; sha256sum ops/land_evidence_nguon_test.py
6e16e0fa6cc7197fb8a30440ad0ecc2fd12bd3a4
c99d9627e2824d193685a90c38145cb208fbd90a6a513caa6301792822f69072  ops/land_evidence_nguon_test.py
$ TMPDIR=<rv3>/out/tmp/run1 PYTHONDONTWRITEBYTECODE=1 python3 -B ops/land_evidence_nguon_test.py
WAVE C: ID 12 · CA 12/12 · DOT BIEN 14/14
TONG: DAT
CA: 44/44 dat
DOT BIEN: 145/145 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
rc=0 wall=370s
```

### 5.3 Luật 9 trên manifest con 5 ID (bộ quét ghim, `PYTHONPATH=<clone>/ops`)

Manifest con `../out/tmp/manifest-5.jsonl` (5 dòng trích nguyên văn, sha256 `4d776875…6349`), chọn có chủ đích để phủ phép đóng F2, F4,
F5 và cả ba điểm decode của bản vá (`:185` qua 335:59, `:293` qua 572:67 và 551:20, `:305` qua 541:56).

```
$ TMPDIR=<rv3>/out/tmp/scan PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py \
    chay ../out/tmp/manifest-5.jsonl ops/land_evidence_nguon_test.py --ra ../out/kq-5.jsonl --song-song 4 --goc ops/land_evidence_nguon.py
TONG 5 · GIET 5 · SONG_SACH 0 · CHI_LOI_VO_CAN 0 · LOI_CHAY 0
TAP_CON neo={"cong_cu": "1b3e4a9e…c0c", "goc": "47db3cf8…6691", "manifest": "4d776875…6349", "python": "3.13.18", "test": "c99d9627…9072"}
rc=0 wall=112s · baseline SONG, 56/56 ca đạt
g:main:572:67          | GIET | c43 | hong [] | DO:c43_dem_cli_va_thieu_yaml:duong CLI: thieu '<rv3>/out/tmp/scan/len_cay_…/kho/ops/land'
b:_la_nguon:212:39:ve0 | GIET | c44 | hong [] | DO:c44_ham_tra_ve_va_l8_tuy_chon:nguon tep voi ho so duoi tep
g:kiem_ho_so:335:59    | GIET | c41 | hong [] | DO:c41_truong_cau_truc_va_cli:truong danh sach nguon rong
g:main:551:20          | GIET | c43 | hong [] | DO:c43_dem_cli_va_thieu_yaml:thieu truong {'vang.yaml'}: KHÔNG ĐO ĐƯỢC ~vang.yaml: FileNotFoundError: …
g:main:541:56          | GIET | c43 | hong [] | DO:c43_dem_cli_va_thieu_yaml:thieu yaml: 2 KHÔNG ĐO ĐƯỢC: thiếu PyYAML (…) TỔNG: KHÔNG ĐO…
```

Bằng chứng dương 5/5 `GIET` (hai số bằng nhau), mỗi kill qua `DO:` của đúng ca chốt, 0 `HONG`.

### 5.4 Thời gian (§4): một cặp cùng máy và ước lượng theo thành phần

Đặc tả đòi ba cặp base/head xen kẽ trong cùng một lệnh. Tôi chỉ được hai lượt chạy nên không làm được phép đo ấy; dưới đây là hai
số độc lập để định cỡ, không phải bằng chứng nghiệm thu.

```
head 6e16e0f (lượt 1, 15:02:55Z–15:09:05Z, tải đầu lượt 3,4):  rc=0 wall=370s   CA 44/44 · DOT BIEN 145/145 · WAVE C 12/12, 14/14
base 24d624a (lượt 2, 15:21:35Z–15:27:35Z, tải 4,1 → 5,0):     rc=0 wall=360s   CA 40/40 · DOT BIEN 145/145 · WAVE C 12/12, 14/14
⇒ một cặp, cùng máy, KHÔNG xen kẽ, tải khác nhau: head − base = +10 s (ngưỡng mẫu 120 s, ngưỡng trung vị 60 s)

$ TMPDIR=<rv3>/out/tmp/that PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ../out/scripts/thoi_gian_thanh_phan.py
c41_truong_cau_truc_va_cli: rc=0 2.23s
c42_bien_mau_va_readback: rc=0 0.69s
c43_dem_cli_va_thieu_yaml: rc=0 0.17s
c44_ham_tra_ve_va_l8_tuy_chon: rc=0 0.01s
tong bon ca moi: 3.11s
c39 (HEAD, co P1-P4): rc=0 0.85s
c39 (go vong P1-P4 trong bo nho): rc=0 0.22s · chenh +0.64s
ca dich cua DOT_BIEN/TU_KIEM thuoc {c37,c39,c41..c44}: {'c37': 1}
```

Phần thêm của ứng viên tốn khoảng 3,1 s (bốn ca mới) + 0,6 s (P1–P4 trong c39) cho mỗi lượt chạy; chỉ c37 là ca đích của một mục
`DOT_BIEN`, và phần thêm ở c37 là một phép so tập hợp. Lượt base chạy trong checkout riêng `../out/tmp/base` (băm test base
`f4731a60…ef29`, khớp §Định danh). Ba dòng của rework 2 là ba lời gọi `str.replace` trên tối đa 52 chuỗi ngắn mỗi lượt.

## 6. Mẫu đã kiểm

Cách chọn (`../out/scripts/chon_mau.py`, `../out/mau.txt`): `random.Random(0x6e16e0fa)` (8 chữ số hex đầu của `reviewed_sha`, cố định
trước khi đọc kết quả); `sample` 6 từ 19 ID `TUONG_DUONG` (đã bỏ hai ID ngoại lệ chủ kho) xếp theo tên, rồi `sample` 8 từ 37 ID
`NGOAI_HOP_DONG` xếp theo tên, trên cùng một bộ sinh. Với mỗi ID tôi đọc dòng gốc và dòng đột biến (`src` của manifest, so với
`ast.unparse` của module gốc; `../out/diff-td.log`, `../out/diff-nhd.log`) rồi tự dựng đầu vào; không dùng đầu vào của executor.

`TUONG_DUONG` (`../out/scripts/mau_td3.py`, `../out/mau_td.log`): nạp module gốc và toàn văn `src` trong bộ nhớ, 223 đầu vào tự dựng
(15 biến thể `nguon_positive`; 63 đầu vào L7: 60 tổ hợp trên ba tên hồ sơ và 3 đầu vào dùng byte thật của `pr924` tại `7129f7d`,
có băm khớp `MIEN_TRU_L7`; 120 tổ hợp `pre_merge_checks` × readback; 25 tài liệu YAML biên), mỗi đầu vào so ba đường: `main(["--root", …])` (rc + stdout),
gọi trực tiếp `kiem_ho_so(tep, byte, goc, yaml)` và `nap_yaml(yaml, byte)` (giá trị trả về hoặc kiểu + thông điệp ngoại lệ).
Độ phủ nhánh trên module gốc: L2 thiếu tệp 7 / đủ tệp 4; L7 miễn trừ 1 / mất miễn trừ 17 / `bam` None 7; L3 không áp dụng 43 /
có mốc merge 36; YAML rỗng 8 / có nút 7 / ném 10.

| ID | Bảng | Kết luận của tôi | Đầu vào phân biệt / phép đo |
|---|---|---|---|
| `j1:kiem_ho_so:346:15` | TUONG_DUONG | Đúng | `p is None` → `p == None`; `p` là `Path` hoặc `None`. 669 phép so, 0 khác |
| `j1:kiem_ho_so:385:11` | TUONG_DUONG | Đúng | `bam is not None` → `!= None`; `bam` là `str` hoặc `None` (bộ test gán `MIEN_TRU_L7[…]` bằng `hexdigest`). 669 phép so, 0 khác |
| `j1:kiem_ho_so:345:86` | TUONG_DUONG | Đúng | Cùng biểu thức ở list comprehension dòng 345. 669 phép so, 0 khác |
| `j1:kiem_ho_so:360:11` | TUONG_DUONG | Đúng | `moc_merge is None` → `== None`; `merged_at` trả `datetime` hoặc `None`. 669 phép so, 0 khác (cả nhánh có mốc lẫn nhánh `None`) |
| `j1:nap_yaml:300:35` | TUONG_DUONG | Đúng | `goc is not None` → `!= None`; `get_single_node` trả `Node` hoặc `None`. 669 phép so, 0 khác (8 tài liệu rỗng đi nhánh `None`) |
| `b:kiem_ho_so:384:15:ve0` | TUONG_DUONG | Đúng trong miền kiểu bảng nêu (`byte` là `bytes`) | 669 phép so, 0 khác. Ngoài miền ấy có khác: `kiem_ho_so(tep, "assurance_81: {reviewer_assurance_81: DAT}\n", goc, yaml)` với `byte` là `str`: gốc ném `KhongDoDuoc('L8 không nạp/chạy được …: TypeError: Strings must be encoded before hashing')`, đột biến ném `TypeError('Strings must be encoded before hashing')`. Không tính finding (mục 11.3) |
| `g:merged_at:271:87` | NGOAI_HOP_DONG | Đúng | readback `{"merged_at": [1, "hai"]}`; và tên hồ sơ không có số PR với `"2026-10-16"`: chỉ thêm `~` sau `)` cuối câu; tên tệp readback, `merged_at`, `repr` giá trị, rc 2 giữ nguyên |
| `e:kiem_ho_so:393:132` | NGOAI_HOP_DONG | Đúng | `effort` dài 80 ký tự: trích đoạn 60 → 61 ký tự; `L7`, `$.assurance_81.thuc_thi.effort`, rc 1 giữ nguyên. Giá trị ngắn: 0 dòng khác |
| `g:merged_at:271:40` | NGOAI_HOP_DONG | Đúng | `merged_at` = `"2026-10-16"` và `null`: `(được '2026-10-16')` → `(được ~'2026-10-16')`, `(được None)` → `(được ~None)`; nhãn, tên tệp, rc 2 giữ nguyên. Giá trị in lại không được ca nào đọc như một trường (khác trường `(token: …)` của F4) |
| `e:kiem_ho_so:335:90` | NGOAI_HOP_DONG | Đúng | lời khai đo dài 128 ký tự, không có token: trích đoạn 90 → 91 ký tự; `L1`, `$.x[0]`, `(token: không có)`, rc 1 giữ nguyên. Lời khai ngắn: 0 dòng khác |
| `g:kiem_ho_so:400:62` | NGOAI_HOP_DONG | Đúng | `y: [{reviewer_assurance_81: 3.5}, {z: {reviewer_assurance_81: [DAT]}}]`: hai dòng ghi chú thêm `~` sau `L7 không áp`; đường `$.y[0]…`, `$.y[1].z…`, tên kiểu `float`/`list`, rc 0 giữ nguyên |
| `g:main:541:16` | NGOAI_HOP_DONG | Đúng | `python3 -S -B <module> --root …` (không site-packages, `import yaml` hỏng thật): `thiếu PyYAML (No module named 'yaml')` → `(~No module named 'yaml')`; `KHÔNG ĐO ĐƯỢC:`, 2 dòng, `TỔNG: KHÔNG ĐO ĐƯỢC`, rc 2 giữ nguyên |
| `g:main:533:45` | NGOAI_HOP_DONG | Đúng | `--help`: đúng một dòng mô tả argparse thêm `~`, rc 0; `--khong-co` (sai tham số): stderr bằng nhau, rc 2; chạy thường: 0 dòng khác |
| `g:kiem_ho_so:378:43` | NGOAI_HOP_DONG | Đúng | landed true với `bookkeeping: "se dien sau"`, và với `post_merge_checks: []` + `bookkeeping: [1, {a: 2}]`: `— 'se dien sau'` → `— ~'se dien sau'`; `L6`, `$.bookkeeping`, `$.post_merge_checks`, rc 1 giữ nguyên |

Với 8 mẫu `NGOAI_HOP_DONG` (`../out/scripts/mau_nhd3.py`, `../out/mau_nhd.log`, 15 lượt CLI thật): rc bằng nhau, stderr bằng nhau, số
dòng bằng nhau, dòng `land_evidence_nguon: …` và `TỔNG:` bằng nhau; mọi dòng khác nhau chỉ khác ở đoạn nêu trên. Hàng bảng của cả 8
có (a)(b)(c), 93 consumer, đủ 5 consumer tối thiểu.

Consumer, phép tìm độc lập: `rg -l --hidden -g '!.git/**' -g '!*.enc' -g '!*token*' -g '!*cookie*' -g '!credentials*'
'land_evidence_nguon|land-evidence-nguon' .` cho 791 tệp (`../out/consumer-rg.txt`), trong đó 91 tệp `.py`; cả 91 nằm trong 93 mục
consumer của executor (hai mục còn lại là `.github/workflows/` và `docs/PROTOCOL_DA_PHIEN.md`); 0 tệp mã tôi thấy mà executor
không liệt kê. Chạy lại đúng lệnh `rg -n …` ghi trong handoff: 2329 dòng, bằng con số handoff (băm không so được vì `rg` không
cố định thứ tự). Đọc mã consumer sống: `ops/ci_duong_nhanh.py:1054–1058` quyết định theo rc, chỉ nối ba dòng cuối để người đọc;
`.claude/dev/ci_dang_ky_test.py:60` chỉ đọc đầu ra của bộ test; `do_nghiem_thu.py:150` đọc dòng `land_evidence_nguon:`. Không
consumer nào đọc phần bị đổi; không thấy consumer bị bỏ sót.

## 7. Ca `GIET` mới (§2.5, tín dụng giả, chết vì giàn)

- `kq-187.jsonl`: 129 `GIET`, mỗi ID đúng một ca giết, 129/129 thông điệp bắt đầu `DO:<ca giết>:`, 0 ID có `HONG`, 0 thông điệp trỏ
  lỗi của chính bộ test. 18 kill có `Traceback` trong thông điệp là traceback của MODULE đột biến bên trong tiến trình con, bị
  chốt `db_cli` bắt (`rc == mong and not r.stderr and dòng cuối == nhãn TỔNG`; 1 trong số đó ở chốt `mot nguon glob`), tức tín hiệu
  chốt của ca chứ không phải ngoại lệ vô can của giàn. `TimeoutExpired` của `subprocess.run` không phải `TinHieuChotCa` nên sẽ ra
  `HONG`, không thành kill giả.
- Trường mà các ca mới bám: nhãn luật (`L1`…`L7`, `ĐỎ`, `TỔNG:`), đường YAML (`$.x[0]`, `$.pre_merge_checks[0].x`,
  `$.trang_thai_packet.landed`…), tên tệp và thư mục (`a.json`, `vang.yaml`, `pr9001-thu-provenance/`), khoá (`positive`, `merged_at`,
  `thuc_thi`), số đếm, mốc thời gian đầu vào, tên kiểu ngoại lệ, sáu số của dòng tóm tắt, số dòng của nhánh thiếu YAML. Không chốt
  nào bám câu chẩn đoán nguyên văn. `"không có"` (`:199`) là dấu rỗng của trường `(token: …)` đã được coi là cấu trúc từ F4.
- Không có tín dụng giả: mọi kỳ vọng là hằng viết tay hoặc dựng ở phía test (`duong` dựng từ `goc.resolve()` và chuỗi `"ops/land"`
  viết cứng, không đọc `m.THU_MUC`; c42 không dùng regex sản phẩm để tính kỳ vọng; c44 so với `("model", "effort")`, `("DAT", "ĐẠT")`
  viết tay).
- Ba dòng đổi ở lượt này không thêm chốt nào và không đổi kỳ vọng nào.

## 8. Lớp `lap-luan-ke-thua-chua-doc-lai`

`../out/lap_luan_td.log`. 58 hàng không-`GIET`; 52 có cùng ID trong `bang-186-id.tsv`. Kiểm máy: với 58/58 hàng, tên hàm (hoặc hằng)
trong ID khớp module r2 tại đúng số dòng của ID (0 lệch). Độ giống văn bản với lập luận generation 1: 0,05–0,69; ba hàng trên 0,6
(`c2:phan_giai:227:4`, `j1:kiem_ho_so:358:7`, `j1:merged_at:268:11`) đều ở vùng đợt C không chạm (dòng < 407) và tôi đọc lại thấy
đúng trên r2. Sáu hàng ở dòng ≥ 407: `j1:l8:487:11` (`bam_mien_v4` từ `MIEN_TRU_V4`), `j1:main:553:11` (`MIEN_TRU_CUTOVER.get`),
`g:main:533:45` (mô tả argparse), `g:main:535:59` (`help`), `g:main:541:16` (thông điệp `ImportError`), `g:main:551:66` (thông điệp
`OSError`): số dòng, tên hàm và nhánh khớp. Không hàng nào nhắc số dòng của base cũ. Ba hàng đổi trạng thái so generation 1 đều có
căn cứ: hai ID ngoại lệ chủ kho (`CHO_QUYET_DINH` → `TUONG_DUONG`, §2.3) và F1 (`TUONG_DUONG` → `NGOAI_HOP_DONG`). 0 biểu hiện.

## 9. Phân loại Windows ADR-0060 M3

**`required`**, dừng ở bước 2. Bước 1 không khớp: diff chạm `ops/*.py`, không thuộc làn lưu trữ M8. Bước 2 khớp: các dòng THÊM
thật trong tệp `*.py` có `subprocess` tại `ops/land_evidence_nguon_test.py:184` (`db_cli`), `:235` (c41), `:292` và `:303` (c43)
(`git diff -U0 24d624a...HEAD`). Không dòng thêm nào chứa `os.name`, `sys.platform`, `platform.system`, `encoding=`, `os.sep`,
`pathlib`. Ngoài từ khoá còn hai lý do thật: bản vá F5 mới chỉ được đo bằng mô phỏng, và `:320` chưa từng chạy trên NTFS (mục 3.4).
Phiên điều phối chạy Windows local TẬP TRUNG (§5 bước 1–3) trên base và head; "xanh" theo M3 đòi tập đỏ của head nằm trong tập đỏ
của base, nên c41–c44 (ca mới) đều phải xanh. Tôi KHÔNG ĐO ĐƯỢC Windows ở đây.

## 10. Chưa đo được: điều kiện còn lại trước merge, verdict này không thay

Bốn mục đầu chưa có phép đo nào trên đúng SHA mà tôi kiểm được; mục 5 đã có số của executor nhưng tôi không tự chạy.

1. **Windows M3** (`required`): hành vi thật của c41–c44 trên Windows; là phép đo còn lại để đóng trọn lớp
   `ky-vong-duong-dan-khong-chinh-tac`.
2. **§2.4 / §5.7**: luật 9 đủ 695 trên hai vế (phiên điều phối đang đo; tôi chỉ được ≤ 5 ID).
3. **§5.4** `scripts/tl.py --selftest`: đề bài cấm tôi chạy; executor cũng không chạy.
4. **§4 thời gian**: ba cặp base/head xen kẽ trên đúng bytes `c99d9627…` chưa ai đo (executor tự khai `not_run`; ba cặp của lượt 2
   đo trên bytes `86f77cba…`). Số của tôi ở 5.4 là một cặp và một ước lượng, không đủ phương pháp của đặc tả.
5. **§5.2** `ops/gate_output_doi_chieu_test.py` trên HEAD: tôi không chạy; chỉ có số executor khai.

## 11. Ghi nhận khác (không tính finding)

1. **Chín tệp bằng chứng được dẫn mà không có trong `../ra-executor/` lượt này.** Đề bài liệt kê `outside-contract.json`,
   `phan-chung-rework.json`, `cli-phan-biet.log`, `diagnostic-pairs.jsonl`, `bang-consumer.tsv`, `equivalence-rationale.json`,
   `equivalence-probes.*`; bảng 187 ID còn dẫn `consumer-search.json`, và verdict lượt 2 dẫn `direct-call-domains.json`. Kiểm
   `[ -e ../ra-executor/<tệp> ]`: cả chín đều VẮNG (thư mục có đúng 64 tệp, 64/64 khớp băm). Handoff tự khai chúng thuộc gói lượt 2
   (`../dau-vao/ra-luot2`, tôi không được giao). Tôi không đọc được chín tệp ấy; mọi kết luận về `TUONG_DUONG`/`NGOAI_HOP_DONG` ở
   trên dựa trên phép đo của tôi và nội dung nằm ngay trong `bang-ton-kho.tsv` ((a), danh sách consumer và lý do (c) đều ghi tại
   hàng). Bằng chứng tương đương đo module và đột biến, cả hai không đổi giữa hai lượt, nên còn giá trị; khi đăng handoff cuối nên
   kèm gói lượt 2 theo băm để các con trỏ trong bảng mở được.
2. **Script đóng của lượt 2 phủ thiếu một điểm decode** (mục 3.2): `c43_crlf.py` in `loi goi module boc=2` cho c43 trong khi ca gọi
   module 3 lần. Sáu dòng xanh ở phép đóng (1) vì thế chỉ chứng minh hai điểm; điểm thứ ba do `crlf3.py` của tôi đo (3/3).
3. **`b:kiem_ho_so:384:15:ve0` ngoài miền kiểu.** Khác biệt ở mục 6 chỉ xuất hiện khi `byte` là `str`, trái docstring ("trên `byte`
   — CHÍNH bản đã băm"); caller sản phẩm duy nhất (`main`, `tep.read_bytes()`) và mọi lời gọi trực tiếp trong bộ test đều truyền
   `bytes`; bản gốc cũng không chạy được với `str` (kết thúc bằng `KhongDoDuoc`). §2.2 định miền theo "mọi kiểu thực tại vị trí
   ấy", và hàng bảng nêu rõ tập kiểu. Khác F2: ở đó giá trị đúng kiểu và chính c44 dùng miền ấy.
4. **Handoff ghi `head_sha: 257b06f…`, `candidate.committed: false`** vì executor không ghi được `.git`; tree và blob của commit
   điều phối khớp số executor tính trước (mục 0). Handoff cũng tự khai không chạy lại vét cạn tương đương và không tìm lại consumer
   ở lượt này; tôi đã đo lại cả hai cho mẫu và cho phép tìm consumer.
5. Lượt chạy thứ hai của tôi dùng cho bản BASE trong một checkout riêng `../out/tmp/base` (`git clone --shared` từ clone được
   giao, chỉ đọc clone gốc), để có một mẫu thời gian cùng máy. Thư mục tạm của mọi phép đo nằm dưới `../out/tmp/`.
6. Dấu vết trong clone sau review (`find repo -newer ../PROMPT.md`): `.git/index`, `.git/.tl_reqs_…` và
   `.claude/.packet_state/session-start.ran` đều mang mốc 15:00:14–15:00:15Z của hook phiên, trước lệnh đầu tiên của tôi. Riêng thư
   mục `.git` có mtime mới hơn vì `git status` tạo rồi xoá `index.lock`; tệp `index` không đổi, 0 object rời, HEAD và cây làm việc
   nguyên vẹn (băm test vẫn `c99d9627…`).
