VERDICT: approve · reviewed_sha: e972cc04361c02c586a50448b5c9ddb763ade537

# Review mã lượt 4/4 (lời gọi cuối) — packet `dot-b-rang` r2 g3 (#1570)

Reviewer độc lập, chỉ đọc. Nguồn tiêu chí: đặc tả đóng băng `dot-b-rang-r2.md` (tự băm `698c93fd…a470`, khớp),
`docs/PROTOCOL_DA_PHIEN.md` §8.3, ADR-0060 M1/M2/M3, ba verdict trước (`../dau-vao/review/VERDICT-luot{1,2,3}.md`; lượt 3 đã đọc
trọn). Mọi tệp tôi tạo nằm dưới `../out/` (script ở `../out/scripts/`, log ở `../out/*.log`, dữ liệu tạm ở `../out/tmp/`); `<rv4>`
dưới đây là thư mục review. Clone không bị sửa (mục 0).

**Kết luận.** Không có finding. Generation 3 không đóng góp byte mã nào: tệp test của HEAD là đúng blob đã được approve ở lượt 3,
và patch so với base mới trùng từng dòng với patch so với base cũ. Phần cặp A đổi trên master không chạm ca nào của ứng viên, không
chạm phân hạng của 58 ID còn sống, và không sinh consumer mới của đầu ra module B. `approve` chỉ phủ phần review mã của đúng SHA
này trên base `0587d3c`. Nó không thay các phép đo mà phiên điều phối đang làm trên base mới (mục 6): Windows M3, luật 9 đủ 695 hai
vế, selftest, ba cặp thời gian, §5.2.

## 0. Danh tính đã tự xác minh (`../out/danh_tinh.log`, `../out/clone_sau_review.log`)

| Mục | Kết quả đo |
|---|---|
| HEAD / cha / ông / base | `e972cc04361c…` / `c1d8f0329811…` / `a59bbce46f7f…` / `0587d3c5656a…`. Base bằng `HEAD~3`, bằng `git merge-base HEAD 0587d3c`, bằng `origin/master` của clone. Clone đầy đủ (`is-shallow-repository` = false), `core.abbrev` 7 |
| Tệp test | blob `60a21633…8c61` ở cả `HEAD` lẫn `ung-vien-g2`; sha256 `c99d9627e2824d193685a90c38145cb208fbd90a6a513caa6301792822f69072` ở cây làm việc, `HEAD:` và `ung-vien-g2:` |
| Module B / bộ quét ghim / test B của base | `47db3cf8…6691` / `1b3e4a9e…c0c` / `f4731a60…ef29`, giống nhau ở `24d624a`, `0587d3c` và cây làm việc |
| Đặc tả / tồn kho / manifest / kho hồi quy | `698c93fd…a470` / `08d74e06…b490b` / `a4ed8c0e…0452` / tệp 0 byte |
| Cặp A trên base mới | module `4507d4a9…bedf`, bộ test `ddff3b95…4688` |
| Clone sau mọi phép đo | `git status --porcelain --ignored` chỉ có `!! .claude/.packet_state/`; cây làm việc và index sạch; HEAD và băm tệp test nguyên. Hai tệp duy nhất mới hơn `PROMPT.md` là `session-start.ran` và `.git/.tl_reqs_…` của hook phiên (14:34:00Z, trước lệnh đầu tiên của tôi); không có `__pycache__` dưới `ops/` và `.claude/` |

## 1. Tương đương của rebase: ĐẠT

| Phép kiểm | Kết quả |
|---|---|
| `git range-diff 24d624a..6e16e0f 0587d3c..HEAD` | `1: 51a8a1b = 1: a59bbce` · `2: 257b06f = 2: c1d8f03` · `3: 6e16e0f = 3: e972cc0`; rc 0 |
| `git show <commit> \| git patch-id --stable` | ba cặp trùng: `8b4e64cc…`, `ffaeddfe…`, `b18106cf…` |
| `diff <(git diff 24d624a...6e16e0f \| grep -v '^index ') <(git diff 0587d3c...HEAD \| grep -v '^index ')` | rỗng: hai patch trùng cả ngữ cảnh lẫn số dòng hunk |
| `git diff --quiet ung-vien-g2 HEAD -- ops/land_evidence_nguon_test.py` | rc 0 (cùng blob) |
| `git diff --name-status 0587d3c...HEAD` | `M ops/land_evidence_nguon_test.py`: một tệp, đúng write set §7 |
| `git diff --numstat 0587d3c...HEAD` | `169 0 ops/land_evidence_nguon_test.py`, dưới trần 420 |
| `git diff --check 0587d3c...HEAD` | rc 0 |
| `git diff --numstat 24d624a 0587d3c` trên cặp B và `ops/reviews/wp1236-r10-soan/` | rỗng. Cặp A: module `81 19`, bộ test `636 59`. Giữa hai base có 102 commit, 379 tệp đổi dưới `ops/` |

Ba commit giữ ngày tác giả của bản gốc; chỉ ngày committer đổi (2026-12-10T14:27:50Z). Lời khai của phiên điều phối về rebase đúng
ở mọi điểm tôi đo.

## 2. Tương tác với cặp A đã đổi trên master

### 2.0 Cặp A đổi gì (`../out/tmp/diff_test_a.patch`, `../out/ast_a_dung_boi_b.log`)

Module A: thêm `symlink_hop_le`, `_lstat`, `_ten`, `_thu_muc_dung_ten`, `MODULE_SEP`; sửa `chon_provenance`, `_tep_trong`, `kiem_mien`
và hai hàm mà module B gọi, `kiem_ho_so` và `kiem_v4`. Hai hàm này nay bắt đầu bằng `thu_muc = _thu_muc_dung_ten(thu_muc)`: thư mục
provenance chỉ được dùng khi tên của nó có nguyên văn trong danh sách liệt kê của thư mục cha, và mọi mục của thư mục cha phải
`lstat` được. Bộ test A: 107 lên 138 hàm; 10 định nghĩa đổi (`CHI_POSIX`, `DOT_BIEN`, `a112`, `a116`, `a118`, `a204`, `a209`, `a215`,
`chay_ca`, `main`), 40 định nghĩa thêm (các ca `w01`–`w29`, `tam`, `tam_rieng`, `ntfs`…). `chay_ca` của bộ test A nay bọc ca trong
`with tam_rieng():`, tức đổi `tempfile.tempdir` sang một thư mục riêng trong lúc ca chạy rồi trả lại.

### 2.1 (a) c41–c44 và c37/c39 có còn đúng trên base mới không: CÒN ĐÚNG

- **c41–c44 không chạm cặp A.** Tĩnh (`../out/ca_dung_a_that.log`): bao đóng gọi của bốn ca không đọc `DOI_CHIEU`, `nap_a`,
  `ROOT_THAT`, `cay_tai`, `BASE_B` và không import bộ test A; 27 trong 56 ca của bộ test có chạm, bốn ca này thuộc 29 ca còn lại.
  Động (`../out/moi_va_do_dong.log`, `ca_moi_khong_cham_a.py` bọc `cay` và `nap_a` rồi chạy từng ca): c41 dựng 37 cây tạm, c42 12,
  c43 1, c44 2; tệp `ops/gate_output_doi_chieu.py` trong 51 cây là module câm `L8_CAM`, trong 1 cây là module câm riêng của c44;
  0 cây mang module A thật; `nap_a` được gọi 0 lần; bốn ca rc 0. Lời gọi thứ ba của c43 (nhánh thiếu PyYAML) dừng ở `import yaml`,
  trước khi tới L8.
- **Phần thêm của c37/c39 chỉ dựa vào bộ sinh của bộ test A, và bộ sinh không đổi.** Chốt `:1138` là một phép so tập hợp thuần.
  P1–P4 (`:1208–1219`) chạy c37 với `ky8` bị thay bằng bộ đếm, nên không qua module nào; chúng cần `_mau_loai_unicode("\r\n", ("Cs",))`
  trả đúng 30 ký tự. AST của `_mau_loai_unicode`, `LOAI_UNICODE`, `BO_SINH_MONG` giống hệt ở hai base; tám ca của bộ test A mà
  c36/c38/c40 chạy (`a124`, `a125`, `a126`, `a129`, `a131`–`a134`) cũng giống hệt.
- **Bằng chứng dương trên HEAD:** bộ test đầy đủ `CA: 44/44 dat` (mục 3.1), trong đó có c37, c39, c41–c44.
- **Răng của chốt R4-02 đo lại trên base mới** (`../out/rang_r402.log`; bản sao tạm `../out/tmp/ban_sao/ops/` trích bằng
  `git archive HEAD`, script lượt 3 không sửa): 11/11 biến thể gỡ hoặc làm yếu chốt `:1138` làm c39 đỏ
  (`DO:c39_…:P1: rc=0, o=648`; `bo_U007F` đỏ ở P2, `chi_hai_dau` đỏ ở P3); bản nguyên vẹn rc 0; bản sao khôi phục đúng băm `c99d9627…`.

### 2.2 (b) Phân hạng của 58 ID còn sống có dựa vào hành vi cặp A vừa đổi không: KHÔNG

Module B chỉ chạm cặp A trong `l8()` (`ops/land_evidence_nguon.py:470–496`): nạp `<--root>/ops/gate_output_doi_chieu.py`, gọi
`kiem_ho_so(du_lieu, prov)` và `kiem_v4(du_lieu, prov)`. Kết quả của A đi vào đầu ra của B qua đúng các dòng `:476–481` và
`:490–495`. Đối chiếu 58 ID với các dòng ấy (`../out/nhd37_dong.log`, mỗi ID một chỗ khác so với `ast.unparse` của module gốc):

| Nhóm | Số ID | Chỗ đột biến | Quan hệ với cặp A |
|---|---|---|---|
| `TUONG_DUONG`, toán tử `j1` | 11 | `is None` / `is not None` thành `==` / `!=` trên `Path`, `str` băm, `datetime`, nút PyYAML, giá trị YAML và JSON | Biểu thức nội bộ của B cho cùng giá trị, nên đối số B đưa cho A không đổi. Riêng `j1:l8:487:11` nằm trong `l8()` nhưng so `MIEN_TRU_V4.get(tep.name)`, bảng của chính B (`str` hoặc `None`) |
| `TUONG_DUONG`, `b` `c2` `g` `i6` | 8 | `t and (…)`, `return None` thành `pass`, tên codec `utf-8~`, `rstrip('.~')`, hai lookahead của `RE_SO_POS` | Như trên; không dòng nào dựng `du_lieu`, `prov` hay đọc kết quả của A |
| `TUONG_DUONG`, `d` (ngoại lệ chủ kho §2.3) | 2 | `deep` trong `map_khong_trung` | Giữ theo quyết định chủ kho. Khác biệt mà bảng nêu (thứ tự lỗi khi tài liệu có nhiều lỗi) nằm trên đường ném lỗi của `nap_yaml`, trước khi `l8()` được gọi |
| `NGOAI_HOP_DONG`, `g` `e` `k1` | 37 | thêm `~` vào một hằng chuỗi (30: 29 là câu chẩn đoán, ghi chú hoặc mô tả `--help`; `g:_thoi_diem:249:62` là hằng `'Z'` của phép thay, chỉ lộ ở giá trị in lại trong thông điệp lỗi, F1 lượt 1), độ dài cắt trích đoạn `[:60]`/`[:90]` (6), bỏ `.strip()` của trích đoạn (1) | Không chuỗi nào được đưa cho A; không ID nào nằm trên dòng mang kết quả của A. `g:kiem_ho_so:320:58` ở sát vùng ấy nhưng là thông điệp của lỗi parse YAML, ném trước `l8()` |

Trong 36 đột biến của `l8()`, 33 đã `GIET` từ base cũ; 3 ID còn lại thuộc tồn kho: `d:l8:466:49` và `b:l8:483:7:ve0` bị c44 giết
bằng module câm, `j1:l8:487:11` là hàng `TUONG_DUONG` nêu trên. 129 ID `GIET` của bảng đều do c41–c44 giết (c41 55, c42 54, c43 11,
c44 9); bốn ca này đứng đầu sổ `CA` nên dưới bộ quét chúng chạy trước mọi ca dùng module A thật, và chính chúng không dùng A. Vì
vậy hạng ở head của cả 187 ID không phụ thuộc phiên bản cặp A, miễn baseline xanh.

Lý do (c) mà bảng ghi cho hai consumer thuộc cặp A vẫn đúng trên base mới (`../out/cap_a_nhac_cap_b.log`): module A chỉ nhắc cặp B
ở docstring `:3`; bộ test A chỉ đọc AST `ID_TEP`/`MA_TRAN` của bộ test B (`kiem_id_hai_tep`, nay ở `:2634`, AST không đổi) và một
chú thích `:1151`. Diff cặp A giữa hai base có 0 dòng thêm hoặc bớt nhắc tới cặp B. Không có đường import mới.

Hai phép đo trên base mới, module A mới:

- Vi sai trên cây thật (`../out/vi_sai_58.log`, `vi_sai_58_cay_that.py`): module B gốc và toàn văn `src` của từng đột biến trong 58
  ID, nạp trong bộ nhớ, cùng chạy `main(["--root", <clone>])`. Bản gốc: rc 0, 303 dòng,
  `161 ĐẠT · 25/28 miễn trừ (băm khớp) · 0 vi phạm · 0 KHÔNG ĐO ĐƯỢC · tổng 186`, `TỔNG: ĐẠT`. 21/21 `TUONG_DUONG` giống từng byte
  cả rc lẫn stdout. 36/37 `NGOAI_HOP_DONG` giống từng byte; `g:kiem_ho_so:404:31` khác 3 dòng `ghi chú`, mỗi dòng chỉ thêm `~` cuối
  câu, còn rc, số dòng, dòng tóm tắt và `TỔNG` giữ nguyên. Phép này chỉ phủ đầu vào có trong cây thật; tương đương trên đầu vào
  dựng riêng là phần lượt 3 đã đo trên cùng bytes module.
- Luật 9 trên hai ID còn sống (mục 3.2): `j1:l8:487:11` và `g:kiem_ho_so:320:58` đều `SONG`, 56/56 ca đạt, 0 `HONG`.

### 2.3 (c) Consumer mới của đầu ra module B kể từ `24d624a`: KHÔNG CÓ

Phép tìm (`../out/consumer_moi.log`, `git grep -l -I -E 'land_evidence_nguon|land-evidence-nguon' <commit> -- .`): 791 tệp ở
`24d624a`, 793 ở `0587d3c`. Hai tệp mới đều là bản ghi thụ động của PR #1605: `ops/land/pr1605-wp1555-land-evidence.yaml:121` (câu
kể lại một lượt chạy) và `ops/land/pr1605-wp1555-provenance/nghiem-thu-daf5a35.txt:18` (dòng tóm tắt được chụp lại). Tệp `.py` khớp
mẫu: 91 ở cả hai base, cả 91 nằm trong 93 mục consumer của executor (hai mục còn lại là `.github/workflows/` và
`docs/PROTOCOL_DA_PHIEN.md`); 0 tệp mã mới.

Năm tệp khớp mẫu ở cả hai base có đổi nội dung. Hai tệp cặp A đã xét ở 2.2. Ba tệp còn lại (`.claude/dev/ci_dang_ky_test.py`,
`docs/PROTOCOL_DA_PHIEN.md`, `ops/ci_duong_nhanh_test.py`) không có dòng thêm hoặc bớt nào nhắc module B
(`../out/consumer_moi_chi_tiet.log`); mục `MOI` của bộ test B không đổi và khớp stdout lượt chạy của tôi (nhóm bắt `44`, `44`,
`145`; `../out/moi_va_do_dong.log`).

Để không lệ thuộc tên module, tôi quét thêm mọi dòng THÊM trong 28 tệp mã đổi hoặc mới giữa hai base theo các nhãn đầu ra
(`land.evidence`, `TỔNG: ĐẠT|ĐỎ|KHÔNG`, `MIỄN TRỪ`, `L8v4`, `nguon_positive`; `../out/consumer_dong_them.log`): 6 dòng, đều là tên
tệp fixture `*-land-evidence.yaml` trong các ca `w*` của bộ test A, không dòng nào đọc đầu ra của module B.

### 2.4 Nợ #1236 (biến `MA` va chạm) trên base mới: vẫn vô hại

Dưới bộ quét, `GATE_OUTPUT_DOI_CHIEU_MA` trỏ bản đột biến của module B, và biến `MA` của bộ test A trỏ theo khi các ca `wc*` import
nó. Đo bằng AST trên `0587d3c` (`../out/ast_cap_a.log`, `../out/ast_cap_a_luc_nap.log`):

- Không câu lệnh cấp module nào của bộ test A đọc `MA`. Các lời gọi `_dung_muc`, `_rb_chua_gan`, `w09_…` ở cấp module
  (`:1804`, `:1860–1861`, `:1983–1984`) đều nằm trong thân `lambda` đăng ký vào `CA`, không chạy lúc nạp; `main` và `tam_rieng` nằm
  dưới `if __name__ == "__main__"`.
- Bao đóng gọi của `mau_c`, `kiem_id_c`, `tong_wave_c` vẫn là 6 định nghĩa (`TinHieuChotCa`, `bang`, `ca` và ba hàm ấy) cùng ba
  biến `CA`, `C_PHU`, `C_SINH`; tập tên và AST giống hệt base cũ; không chứa `MA`, `G`, `_M`, `tam`. Chỉ `G` và `cli` đọc `MA`, như
  ở base cũ.
- Bằng chứng chạy: baseline của bộ quét trên HEAD đạt 56/56 ca, gồm 12 ca `wc*`/`wx*` (mục 3.2).

## 3. Lượt chạy

### 3.1 Bộ test đầy đủ trên HEAD (một lượt duy nhất; `../out/run1.log`)

```
$ git rev-parse HEAD; sha256sum ops/land_evidence_nguon_test.py
e972cc04361c02c586a50448b5c9ddb763ade537
c99d9627e2824d193685a90c38145cb208fbd90a6a513caa6301792822f69072  ops/land_evidence_nguon_test.py
$ TMPDIR=<rv4>/out/tmp/run1 PYTHONDONTWRITEBYTECODE=1 python3 -B ops/land_evidence_nguon_test.py
WAVE C: ID 12 · CA 12/12 · DOT BIEN 14/14
TONG: DAT
CA: 44/44 dat
DOT BIEN: 145/145 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
--- stderr (0 byte)
rc=0 wall=318s
```

Bằng chứng dương: bốn cặp `N/N` đều hai số bằng nhau (12/12, 14/14, 44/44, 145/145), đủ các dòng hợp đồng §4 theo đúng thứ tự.
Python 3.13.18, Linux. Con số 318 giây không phải mẫu thời gian: cùng lúc ấy máy chạy tiến trình đo của phiên điều phối.

### 3.2 Luật 9 trên manifest con 5 ID (bộ quét ghim; `../out/kq-5.log`, `../out/kq-5.jsonl`)

Manifest con `../out/tmp/manifest-5.jsonl` (5 dòng trích nguyên văn, sha256 `7f92af98…4bab`). Tôi chọn ID theo tương tác với cặp A
và ghi dự đoán trước khi chạy: hai ID còn sống đi hết 56 ca, một ID do ca mới giết bằng module câm, hai ID mà ca giết ở base cũ
dùng module A thật.

```
$ TMPDIR=<rv4>/out/tmp/scan PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py \
    chay ../out/tmp/manifest-5.jsonl ops/land_evidence_nguon_test.py --ra ../out/kq-5.jsonl --song-song 4 --goc ops/land_evidence_nguon.py
SONG j1:l8:487:11
SONG g:kiem_ho_so:320:58
TONG 5 · GIET 3 · SONG_SACH 2 · CHI_LOI_VO_CAN 0 · LOI_CHAY 0
TAP_CON neo={"cong_cu": "1b3e4a9e…c0c", "goc": "47db3cf8…6691", "manifest": "7f92af98…4bab", "python": "3.13.18", "test": "c99d9627…9072"}
rc=0 wall=176s · baseline SONG, 56/56 ca đạt
```

| ID | Hạng đã biết (base cũ / head cũ), dùng làm dự đoán | Kết quả trên HEAD | Ca giết và thông điệp |
|---|---|---|---|
| `j1:l8:487:11` | `SONG` / `SONG` | `SONG`, 56 ca đạt, 0 `HONG` | — |
| `g:kiem_ho_so:320:58` | `SONG` / `SONG` | `SONG`, 56 ca đạt, 0 `HONG` | — |
| `g:main:572:67` | `SONG` / `GIET` c43 | `GIET` | c43: `DO:c43_dem_cli_va_thieu_yaml:duong CLI: thieu '<rv4>/out/tmp/scan/len_cay_…/kho/ops/land'` |
| `g:l8:486:30` | `GIET` wc12 / ngoài tồn kho | `GIET` | wc12 (module A thật): `DO:wc12_mien_khop:… được (0, [], [], ['L8v4 miễn trừ (băm khớp ảnh chụp base đợt C)~'])` |
| `h1:MIEN_TRU_L8:0` | `GIET` c11 / ngoài tồn kho | `GIET` | c11 (cây thật, module A thật): `DO:c11_cay_that_dat_va_mien_tru_du:cây thật phải ĐẠT, mẫu số 28 miễn trừ: rc=1 …` |

5/5 đúng dự đoán; 3 kill đều qua `DO:` của đúng ca chốt, 0 `HONG`, 0 `LOI_CHAY`.

## 4. ADR-0060 M3: GIỮ `required`

Phân loại theo diff thật dừng ở bước 2 như ba lượt trước, vì patch không đổi một dòng (mục 1): các dòng thêm có `subprocess` ở
`ops/land_evidence_nguon_test.py:184`, `:235`, `:292`, `:303` (`../out/m3.log`). Bước 1 không khớp (diff chạm `ops/*.py`, không
thuộc làn lưu trữ). Tôi không hạ, và có thêm một lý do để lượt Windows phải làm lại chứ không được dùng số cũ:

1. Base đã đổi, nên vế nền của điều kiện "tập đỏ ứng viên nằm trong tập đỏ nền" phải đo trên `0587d3c`. Phần cặp A vừa đổi chính
   là hành vi riêng Windows (tra tên nguyên văn, định danh `st_ino`, ca symlink nay chạy trên mọi nền), và 27 ca của bộ test B chạm
   module A thật, bộ test A hoặc cây thật; tập đỏ của nền trên Windows có thể đã khác mọi lượt đo trước đó.
2. Hai điểm lượt 3 nêu vẫn chưa có phép đo thật: bản vá CRLF mới chỉ được đo bằng mô phỏng, và `:320`
   (`_la_nguon(f, "a.txt", goc, f / "x.yaml")`, `tep.resolve()` dưới một tệp) chưa từng chạy trên NTFS.

Đọc mã không cho thấy rủi ro Windows mới do base: c41–c44 chỉ dùng module câm nên không đi qua mã A vừa đổi; phần thêm của c37/c39
không đụng hệ tệp. Đây là đọc mã, không phải phép đo. Tôi KHÔNG ĐO ĐƯỢC Windows (container Linux). "Xanh" theo M3 đòi hai lượt
`0587d3c` và `e972cc0` cùng máy, và c41–c44 phải xanh vì chúng không có trong tập đỏ của nền.

## 5. Bảng lớp (ADR-0060 M2, §8.3)

Lượt này: **0 finding mới, 0 lớp có finding mở, 0 biểu hiện mở.** Đổi base không xoá lịch sử lớp, nên bảng dưới giữ sáu slug của ba
lượt trước và ghi phần tôi đo lại trên base mới. Một lớp còn phần `chua_do_duoc` (Windows gốc), thẩm quyền đo thuộc lượt M3.

| Slug lớp | Biểu hiện, trạng thái sau lượt 3 | Đo lại ở lượt 4 trên base mới | Mức còn mở | Phép đóng còn lại |
|---|---|---|---|---|
| `ky-vong-duong-dan-khong-chinh-tac` | F3, F5 (c43): đóng trên Linux và mô phỏng CRLF | c43 xanh trong bộ đầy đủ; `g:main:572:67` `GIET` bởi c43 đúng chốt `duong CLI` | — (0 mở); `chua_do_duoc`: Windows gốc | Lượt Windows M3 trên `0587d3c` và `e972cc0`: c41–c44 xanh. Nếu đỏ, lớp mở lại |
| `tuong-duong-co-dau-vao-phan-biet` | F1, F2: ĐÃ VÁ THẬT | 21/21 `TUONG_DUONG` giống từng byte trên cây thật; `j1:l8:487:11` `SONG` 56/56 | — | — |
| `phan-hang-ngoai-hop-dong-khong-du-bang-chung` | F4: ĐÃ VÁ THẬT | Consumer đo lại (2.3): 0 consumer mới; 37/37 chỉ đổi văn bản tự do | — | — |
| `lap-luan-ke-thua-chua-doc-lai` | 0 biểu hiện | Lập luận của 58 hàng dẫn dòng của module B (bytes không đổi); không hàng nào dựa vào cặp A (2.2) | — | — |
| `dot-bien-song-chua-phan-hang` | 0 biểu hiện | Bảng không đổi: 187 hàng, 129 + 21 + 37 + 0 | — | — |
| `nghiem-thu-khong-co-lap-chot-dich` (R4-02) | Đóng có bằng chứng | 11/11 biến thể yếu đỏ, nguyên vẹn xanh (2.1) | — | — |

F1, F2, F4 không được chạy lại riêng: phép đóng của chúng chỉ phụ thuộc bytes module B, bytes tệp test và module câm, cả ba không
đổi so với lượt 3.

## 6. Chưa đo được: điều kiện còn lại trước merge, verdict này không thay

1. **Windows M3** (`required`): KHÔNG ĐO ĐƯỢC, container Linux.
2. **§2.4 / §5.7, luật 9 đủ 695 hai vế trên base mới**: KHÔNG ĐO ĐƯỢC, tôi chỉ được tối đa 5 ID. Theo 2.2, vế head phải ra đúng
   637 `GIET` và 58 `SONG`, với 58 ấy là đúng 58 hàng không-`GIET` của bảng. Vế base cần đo thật vì 208 trong 508 kill ở base cũ
   có ca giết đầu tiên chạm module A thật hoặc cây thật (c11 174; `../out/ca_dung_a_that.log`). Nếu vế base cho thấy một ID ngoài
   tồn kho 187 không còn `GIET`, hoặc vế head lệch con số trên, thì đó là việc verdict này không phủ: dừng, hỏi chủ kho.
3. **§5.4** `scripts/tl.py --selftest`: đề bài cấm tôi chạy.
4. **§4 thời gian**, ba cặp base/head xen kẽ: không đo; lượt 3.1 chạy khi máy có tải khác.
5. **§5.2** `ops/gate_output_doi_chieu_test.py` trên HEAD: không chạy. Bộ ấy vừa đổi 636 dòng; tôi chỉ đo phần nó đọc bộ test B
   (AST của `kiem_id_hai_tep` không đổi).
6. **§5.5** ruff: không chạy lại; bytes tệp test trùng lượt 3 (delta 0 khi ấy), phiên điều phối đo trên base mới.

## 7. Ghi nhận khác (không tính finding)

1. **Neo của bộ quét không phân biệt được base cũ với base mới.** Neo gồm đúng năm khoá `cong_cu`, `goc`, `manifest`, `python`,
   `test` (`quet_dot_bien.py:305–306`), không khoá nào băm cặp A. Trên base mới, nếu dùng lại cùng các khúc manifest thì neo của vế base trùng neo
   của `../dau-vao/kq-base/` (test `f4731a60…`), và neo của vế head trùng neo của lượt đo trên `6e16e0f` (test `c99d9627…`). Lệnh `chay`
   nhận lại kết quả cũ khi tệp `--ra` có neo khớp (`:309–313`). Một lượt "đo lại" ghi vào tệp kết quả cũ sẽ in lại số của cặp A cũ
   mà không chạy đột biến nào. Lượt đo của phiên điều phối cần tệp `--ra` mới, và bằng chứng nên kèm thứ neo không mang: băm cặp A
   và SHA commit của cây được đo.
2. **Tiền đề đo của đặc tả không còn đúng cho hai trong năm tệp.** Mục Định danh ghi blob cặp A là `d17ec03` và `5d45aa1`; trên base
   mới là `d12ba87` và `244280e`. Tồn kho 187 ID vì thế được đo với cặp A cũ. Theo 2.2 điều này không đổi hạng ở head; nó chỉ làm
   vế base phải đo lại, đúng như §5 bước 7 đã đòi.
3. **Hiện vật executor vẫn là của generation 2** (`../ra-executor/`: base `24d624a`, cột `hang_base` đo trên base cũ, phép tìm
   consumer ghi 2329 dòng). Trên HEAD cùng lệnh `rg` cho 793 tệp, 2331 dòng; hai tệp và hai dòng thêm là bản ghi thụ động ở 2.3.
   Handoff cuối của generation 3 nên ghi con số của base mới.
4. **Lease g3** ghi `reviewed_sha_required` bằng SHA của base (`0587d3c…`), không phải SHA ứng viên. Tôi không biết ngữ nghĩa
   trường ấy trong schema nên chỉ nêu để phiên điều phối đối chiếu; verdict này neo `e972cc0…` như đề bài yêu cầu.
5. Tôi dùng đúng một lượt chạy bộ test đầy đủ và một lượt bộ quét 5 ID. Các phép còn lại là script riêng dưới `../out/scripts/`:
   đọc `git show`, chạy riêng bốn ca c41–c44 (đo động ở 2.1), chạy c39 trên bản sao tạm ngoài clone (R4-02), nạp mã module trong
   bộ nhớ (vi sai ở 2.2). Không gọi mạng, không gọi agent khác, không chạy `scripts/tl.py`.
