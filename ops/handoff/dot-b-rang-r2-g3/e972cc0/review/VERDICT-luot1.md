VERDICT: request_changes · reviewed_sha: 51a8a1bc196d813c6cebe10c75dd886ccbec2a29

# Review mã lượt 1/4 — packet `dot-b-rang` r2 g2 (#1570)

Reviewer độc lập, chỉ đọc, provider khác executor. Nguồn tiêu chí: đặc tả đóng băng `dot-b-rang-r2.md`
(sha256 `698c93fd…a470`, tự băm lại khớp), `docs/PROTOCOL_DA_PHIEN.md` §8.3, ADR-0060 M1/M2/M3.
Mọi tệp tôi tạo nằm dưới `../out/` (script ở `../out/scripts/`, log ở `../out/*.log`). Clone không bị sửa
(`git status --short` rỗng sau mọi phép đo).

## 0. Danh tính đã tự xác minh

| Mục | Kết quả đo |
|---|---|
| HEAD / cha | `51a8a1bc196d813c6cebe10c75dd886ccbec2a29` / `24d624aa0e043119f8998031c6e70a76e8274b28` |
| `git diff --numstat 24d624a...HEAD` | `162 0 ops/land_evidence_nguon_test.py` (1 tệp, đúng write set, dưới trần 420) |
| `git diff --check 24d624a...HEAD` | rc 0 |
| sha256 test ứng viên | `a5f50954…62f` (khớp) |
| sha256 tồn kho / manifest | tồn kho `08d74e06…b490b` khớp; `manifest.jsonl` `a4ed8c0e…0210452` khớp §1.2; 187/187 ID có trong manifest, sha256 `src` khớp cột tồn kho; `manifest-187.jsonl` của executor là tập con đúng (0 lệch) |
| Hiện vật executor | `sha256sum -c ../ra-executor.sha256`: mọi dòng OK |
| Ruff F (`--no-cache`, 0.15.15) | head `All checks passed!` rc 0; base `All checks passed!` rc 0 ⇒ delta 0 |

## 1. Bảng lớp (ADR-0060 M2, §8.3)

Đếm: **3 lớp có finding mở, 4 biểu hiện** (2 P2, 2 P3); 1 lớp dự kiến quét ra 0 biểu hiện; 1 lớp lịch sử đã đóng có bằng chứng.

| Slug lớp | Biểu hiện (ID / dòng / ca) | Mức cao nhất | Cách vá chung | Phép đóng (phải đỏ / phải xanh) |
|---|---|---|---|---|
| `tuong-duong-co-dau-vao-phan-biet` (mới; gần slug dự kiến `dot-bien-song-chua-phan-hang`, tách vì cơ chế là lập luận tương đương bỏ sót đường ra của thông điệp lỗi / miền gọi trực tiếp, không phải bỏ sót ID) | F1 `g:_thoi_diem:249:62` (P2, CONFIRMED qua CLI thật); F2 `b:_la_nguon:212:39:ve0` (P3, phụ thuộc miền: chỉ phân biệt khi gọi trực tiếp) | **P2** | Lập luận `TUONG_DUONG` phải xét MỌI đầu ra quan sát được, kể cả thông điệp ngoại lệ được in lại vào stdout, và miền thật của chữ số `\d` (Unicode Nd); miền gọi phải nhất quán với chính bộ test (c44 gọi trực tiếp `_la_nguon`). F1: xếp lại `NGOAI_HOP_DONG` kèm (a)(b)(c) theo §2.2 (phần đổi chỉ là chuỗi Python in lại trong `ValueError`) — hoặc giết bằng ca bám trường có cấu trúc nếu tìm được. F2: giết bằng một chốt gọi trực tiếp trong c44, hoặc ghi rõ vì sao miền gọi trực tiếp với `tep` không tồn tại bị loại dù c44 dùng miền ấy | F1 không còn `TUONG_DUONG`: hoặc luật 9 trên head ra `GIET` cho ID ấy, hoặc hàng `NGOAI_HOP_DONG` ghi đúng cặp dòng trước/sau mà đầu vào ở 3.3 sinh ra, kèm (b)(c) §2.2; chạy lại `../out/scripts/cli_phan_biet.py` vẫn phải thấy `KHAC=True` (tức phân hạng mới khớp thực tế). F2: `_la_nguon(f, "a.txt", goc, f / "x.yaml")` phải bị một ca chốt (luật 9 `GIET`) hoặc có lập luận miền được reviewer chấp nhận |
| `ky-vong-duong-dan-khong-chinh-tac` (mới) | F3 `ops/land_evidence_nguon_test.py:290` (c43): kỳ vọng `str(goc / "ops/land")` chưa `resolve()` so với module in `Path(--root).resolve() / ops/land`, lại so qua `db_tu` tách theo khoảng trắng | **P2** | Dựng kỳ vọng từ đường đã chuẩn hoá (`goc.resolve()`), so như chuỗi con của dòng (không tách khoảng trắng); quét mọi kỳ vọng đường tuyệt đối trong ca mới (đã quét: chỉ một chỗ này) | c43 phải XANH khi `tempfile.tempdir` đi qua symlink và khi đường tạm có dấu cách (script `../out/scripts/c43_duong_tam.py`); và XANH ở lượt Windows M3 trên head |
| `phan-hang-ngoai-hop-dong-khong-du-bang-chung` (slug dự kiến §6: xếp ngoài hợp đồng mà chạm phần thuộc hợp đồng) | F4 `g:kiem_ho_so:335:59`: đổi giá trị rỗng `không có` của trường `(token: …)` — trường mà chính c41 coi là có cấu trúc (`"truong danh sach nguon"`) | **P3** | Hoặc giết bằng chốt trên trường đã phân tích (giá trị trường rỗng), hoặc ghi lập luận riêng cho ID này vì sao giá trị rỗng của trường không thuộc hợp đồng dù dấu `(token: ` và dấu phân cách `, ` đã được coi là hợp đồng (335:34, 334:30 bị giết bởi chính chốt ấy) | Luật 9 trên head: `g:kiem_ho_so:335:59` ra `GIET`, hoặc hàng bảng có lập luận riêng được reviewer chấp nhận |
| `lap-luan-ke-thua-chua-doc-lai` (slug dự kiến) | 0 biểu hiện. Đã đọc lại 6 hàng không-`GIET` ở vùng đợt C sửa (dòng ≥ 407: `j1:l8:487:11`, `j1:main:553:11`, `g:main:533:45`, `g:main:535:59`, `g:main:541:16`, `g:main:551:66`) trên module r2: số dòng, tên hàm, nhánh khớp | — | — | — (ghi chú: F1 và F4 là kết luận chép từ generation 1 — bảng 186 ID xếp y hệt — nhưng sai trên cả hai base nên quy về lớp riêng, không phải lớp này) |
| `nghiem-thu-khong-co-lap-chot-dich` (lịch sử #1539, R4-02) | Đóng có bằng chứng ở lượt này: chốt dòng 1131 có răng độc lập cho P1/P2/P3 (mục 3.1) | — | — | Đã đo: gỡ / làm yếu chốt ⇒ c39 đỏ đúng P1/P2/P3 |

## 2. Đối chiếu đặc tả từng mục

| Mục | Kết luận | Bằng chứng |
|---|---|---|
| §2.1 R4-02 | ĐẠT | `ops/land_evidence_nguon_test.py:1131` `set(vu_tru[:128]) == {chr(i) for i in range(128)}` — vế phải dựng từ `range`, không đọc `vu_tru`; chốt category ngoài ASCII giữ nguyên. Răng đo ở 3.1 |
| §3 P1–P4 | ĐẠT | c39 dòng 1201–1212: P1/P2/P3 rc 3 + `DO:c37…:mien_ascii:` + 0 ô; P4 rc 0 + 648 ô; qua `nap_sua` (neo đếm đúng một lần). Phản chứng cũ của c36/c37/c39/c40/`wc*`: bộ test đầy đủ xanh (3.2) |
| §2.2 phân hạng 187 ID | KHÔNG ĐẠT | F1 (một `TUONG_DUONG` có đầu vào phân biệt qua caller thật), F2 (một `TUONG_DUONG` phân biệt được dưới miền gọi trực tiếp mà chính c44 dùng), F4 (một `NGOAI_HOP_DONG` chạm trường cấu trúc) |
| §2.2 dòng tổng | ĐẠT | `TONG GIET 126 · TUONG_DUONG 24 · NGOAI_HOP_DONG 37 · CHO_QUYET_DINH 0 · cong 187`; tôi đếm lại: 187 hàng, 187 ID khác nhau = đúng tập tồn kho, mỗi ID một trạng thái; hạng base khớp tồn kho; hạng head khớp `kq-187.jsonl` 187/187 |
| §2.3 hai ID ngoại lệ | ĐẠT | Chỉ đúng 2 hàng (`d:map_khong_trung:285:39`, `:288:48`) dẫn issuecomment-7369346576; không hàng nào khác viện dẫn |
| §2.4 không `GIET`→hạng khác | KHÔNG ĐO ĐƯỢC | Cần luật 9 đủ 695 trên head; prompt giao phiên điều phối đo, tôi chỉ được ≤ 5 ID |
| §2.5 ca mới bám nhãn/trường | ĐẠT (có F3 về độ bền) | Đọc mọi `db_tu`/`bang` của c41–c44: nhãn luật, đường dẫn YAML, tên tệp, khoá, số đếm, tên kiểu ngoại lệ, dòng `TỔNG:`; không bám câu chẩn đoán nguyên văn. Không thấy kỳ vọng tính bằng chính module (hằng viết tay; `phan_giai`/`duyet`/`l8` so với giá trị dựng ở phía test) |
| §4 tên ca cũ | ĐẠT | AST: base 52 ca, head 56; 0 ca mất/đổi tên, thứ tự ca cũ giữ nguyên, 4 ca mới `c41`–`c44`, không trùng tiền tố |
| §4 khuôn đầu ra / consumer `MOI` | ĐẠT | `main`, `chay_ca`, `chay_dot_bien`, `phan_hang`, `DOT_BIEN`, `TU_KIEM`, `MA_TRAN`, `bien_doi_c`, `chay_wave_c`, `nap_sua`: AST giống hệt base. Đầu ra lượt chạy của tôi khớp regex `MOI` của `.claude/dev/ci_dang_ky_test.py:60` (đo: `True`) |
| §4 thời gian | KHÔNG ĐO ĐƯỢC (độc lập) | Không chạy cặp base/head (trần hai lượt chạy test). Lượt head của tôi: 7m23s trên máy tải ~5 |
| §5.4 selftest | KHÔNG ĐO ĐƯỢC | Prompt cấm chạy `scripts/tl.py` |
| §7 write set / trần | ĐẠT | 1 tệp, +162 −0 |

## 3. Bằng chứng chạy được

### 3.1 Răng chốt R4-02 (đột biến CA trong bộ nhớ, không ghi tệp)

`../out/scripts/rang_r402.py`: nạp nguồn test đã sửa, thay `nap_sua` để bản sao lồng đọc chính nguồn đã sửa, chạy c39.

```
$ PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ../out/scripts/rang_r402.py .
nguyen_ven: c39 rc=0 (1s)
go_chot: c39 rc=3 (0s) DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
ky_vong_tu_vu_tru: c39 rc=3 (0s) DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
chi_dem_128: c39 rc=3 (0s) DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
bo_dau_U0000: c39 rc=3 (0s) DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
bo_cuoi_U007F: c39 rc=3 (0s) DO:c39_c37_do_khi_bo_sinh_lech_mien:P2: rc=0, o=648,
tap_con: c39 rc=3 (0s) DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
chi_hai_dau: c39 rc=3 (1s) DO:c39_c37_do_khi_bo_sinh_lech_mien:P3: rc=0, o=648,
```

Gỡ chốt, thay kỳ vọng bằng chính `vu_tru` (`set(vu_tru[:128]) == set(vu_tru[:128])`), chỉ đếm 128, bỏ đầu, bỏ cuối, tập con,
chỉ kiểm hai đầu: c39 đều đỏ, và P1, P2, P3 mỗi cái có biến thể chỉ nó bắt ⇒ ba phản chứng có răng riêng. U+0081 không có trong
`_mau_loai_unicode` (bộ sinh bắt đầu từ U+0080, đại diện Cc là U+0080) ⇒ P1–P3 giữ 158 giá trị khác nhau, chỉ chốt mới bắt.

### 3.2 Bộ test đầy đủ trên HEAD (lượt 1/2 được phép)

```
$ git rev-parse HEAD; sha256sum ops/land_evidence_nguon_test.py
51a8a1bc196d813c6cebe10c75dd886ccbec2a29
a5f50954976ca3e145effaa2af196ab814afa61599030003e14e3bfc85b4d62f  ops/land_evidence_nguon_test.py
$ python3 -B ops/land_evidence_nguon_test.py
WAVE C: ID 12 · CA 12/12 · DOT BIEN 14/14
TONG: DAT
CA: 44/44 dat
DOT BIEN: 145/145 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
real 7m22.964s · rc=0
```

### 3.3 F1 — `g:_thoi_diem:249:62` không tương đương (P2, CONFIRMED)

Đột biến: `x.upper().replace('Z', '+00:00')` → `replace('Z~', '+00:00')`. `RE_MOC` dùng `\d` (khớp chữ số Unicode), nên chuỗi có chữ
số Ả Rập/toàn chiều rộng qua `fullmatch`/`findall` rồi tới `fromisoformat`, vốn ném `Invalid isoformat string: '<chuỗi ĐÃ thay>'`.
Thông điệp ấy đi vào `KhongDoDuoc` và được `main` in ra stdout. Đầu vào đi qua caller thật (hồ sơ YAML hoặc readback JSON).

`../out/scripts/cli_phan_biet.py` (CLI thật, module gốc và toàn văn `src` của đột biến trong manifest, cùng cây tạm):

```
=== g:_thoi_diem:249:62 · pre_merge_checks (YAML) mốc chữ số Ả Rập · KHAC=True
  goc   rc 2 | KHÔNG ĐO ĐƯỢC ops/land/pr9001-thu-land-evidence.yaml: mốc '٢٠٢٦-10-16T03:04Z' sai: Invalid isoformat string: '٢٠٢٦-10-16T03:04+00:00' | stderr ''
  dbien rc 2 | KHÔNG ĐO ĐƯỢC ops/land/pr9001-thu-land-evidence.yaml: mốc '٢٠٢٦-10-16T03:04Z' sai: Invalid isoformat string: '٢٠٢٦-10-16T03:04Z' | stderr ''
=== g:_thoi_diem:249:62 · readback merged_at chữ số toàn chiều rộng · KHAC=True
  goc   rc 2 | KHÔNG ĐO ĐƯỢC …: mốc '２０２６-10-16T02:58:26Z' sai: Invalid isoformat string: '２０２６-10-16T02:58:26+00:00' | stderr ''
  dbien rc 2 | KHÔNG ĐO ĐƯỢC …: mốc '２０２６-10-16T02:58:26Z' sai: Invalid isoformat string: '２０２６-10-16T02:58:26Z' | stderr ''
=== g:_thoi_diem:249:62 · đối chứng ASCII · KHAC=False
```

Lập luận của bảng ("fromisoformat cho cùng datetime") chỉ đúng trên nhánh thành công; trên 216 chuỗi ASCII dạng `RE_MOC` có `Z`
tôi cũng đo 0 khác biệt (`../out/do_tuong_duong.log`), nên lỗ chỉ lộ ở đường lỗi. Kết luận này chép từ generation 1 (bảng 186 ID,
dòng 45, cùng lập luận "Python ≥ 3.11 nhận Z"). Phần đổi là văn bản do Python in lại ⇒ hạng hợp lệ có lẽ là `NGOAI_HOP_DONG`,
nhưng phải ghi đủ (a)(b)(c) §2.2 cho đúng ID.

### 3.4 F2 — `b:_la_nguon:212:39:ve0` (P3, phụ thuộc miền)

```
$ python3 -I ../out/scripts/truong_token_va_la_nguon.py
_la_nguon(tep duoi tep) goc = True | dot bien = False
_la_nguon(tep that)      goc = True | dot bien = True
```

Qua `main` không tới được (tệp hồ sơ phải đọc được; `prov` không thể nằm dưới một tệp). Nhưng c44 của chính ứng viên giết
`f:_la_nguon:210:8` bằng lời gọi TRỰC TIẾP `m._la_nguon(pv / "vang", …)` với đường không tồn tại ⇒ bảng dùng hai miền khác nhau
cho cùng một hàm. Hoặc giết (một dòng `bang` trong c44), hoặc lập luận miền riêng.

### 3.5 F3 — c43 phụ thuộc đường tạm chính tắc, không dấu cách (P2; CONFIRMED trên Linux, Windows KHÔNG ĐO ĐƯỢC)

`../out/scripts/c43_duong_tam.py` nạp bộ test ứng viên NGUYÊN VẸN trong bộ nhớ, chỉ đổi `tempfile.tempdir`:

```
$ ln -sfn that ../out/tmp/lien_ket
$ python3 -B ../out/scripts/c43_duong_tam.py . "$(cd ../out/tmp && pwd)/lien_ket"
tam chinh tac (<rv1>/out/tmp/that): rc=0
tam qua symlink (<rv1>/out/tmp/lien_ket): rc=3 DO:c43_dem_cli_va_thieu_yaml:thieu truong {'<rv1>/out/tmp/lien_ket/len_cay_ohi_ejp5/kho/ops/land'}: KHÔNG ĐO ĐƯỢC: không thấy hồ sơ *-land-evidence.yaml nào dưới <rv1>/out/tmp/that/len_cay_ohi_ejp5/kho/ops/land …
$ python3 -B ../out/scripts/c43_duong_tam.py . "$(cd ../out/tmp && pwd)/co cach"      # thư mục thật, không symlink, có dấu cách
tam chinh tac (<rv1>/out/tmp/co cach): rc=3 DO:c43_dem_cli_va_thieu_yaml:thieu truong {'<rv1>/out/tmp/co cach/len_cay_…/kho/ops/land'}: …
```

Cơ chế: `ops/land_evidence_nguon.py:537` `goc = Path(a.root).resolve()` và dòng 572 in `{goc / THU_MUC}`; c43 dòng 290 kỳ vọng
`str(goc / "ops/land")` chưa resolve, so qua `db_tu` (tách khoảng trắng). (`<rv1>` = thư mục review; log đầy đủ: `../out/c43_duong_tam.log`.) PLAUSIBLE, chưa đo: thư mục tạm không chính tắc là chuyện thường trên
`windows-latest` (đường 8.3 dạng `RUNNER~1`, `resolve()` nở thành tên dài) và macOS (`/var` → `/private/var`); hồ sơ người dùng có
dấu cách cũng làm hỏng. Bộ test này nằm trong `test registry` (`.claude/dev/ci_dang_ky_test.py:60`) chạy cả trên Windows ⇒ khả
năng đỏ ở lượt Windows. Base không có phép so đường tuyệt đối nào kiểu này (các ca cũ dùng nhãn tương đối).

### 3.6 F4 — `g:kiem_ho_so:335:59` chạm trường có cấu trúc (P3)

Đọc trường bằng CHÍNH biểu thức c41 dùng (`ra.split("(token: ", 1)[-1].split(")", 1)[0].split(", ")`):

```
335:59 'x: "measured — khong"'        | goc rc 1 ['không có'] | dot bien rc 1 ['không có~']
335:59 'x: "measured — a.json b.txt"' | goc rc 1 ['a.json', 'b.txt'] | dot bien rc 1 ['a.json', 'b.txt']
```

Giá trị đọc ra của trường đổi. §2.2: trường có cấu trúc luôn thuộc hợp đồng. Ứng viên đã coi `(token: ` và `, ` là hợp đồng
(giết `g:kiem_ho_so:334:30`, `:335:34` bằng `"truong danh sach nguon"`), nhưng xếp giá trị rỗng của cùng trường là văn bản tự do mà
không có lập luận riêng. Tôi xếp P3 vì không consumer hiện có nào phân tích trường này (mục 4); đây là mâu thuẫn phân hạng, chưa phải lỗi chức năng.

### 3.7 Bộ quét luật 9 trên manifest con 5 ID (bộ quét ghim, kho rỗng, `PYTHONPATH=<clone>/ops`)

Manifest con `../out/tmp/manifest-5.jsonl` (sha256 `9f9fc648…1488`, 5 dòng trích nguyên văn từ manifest `a4ed8c0e…`); chọn có chủ
đích: 2 ID `VO_CAN` ở base, 2 ID `GIET` qua trường cấu trúc/regex, và F1.

```
$ PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay ../out/tmp/manifest-5.jsonl \
    ops/land_evidence_nguon_test.py --ra ../out/kq-5.jsonl --song-song 4 --goc ops/land_evidence_nguon.py
SONG g:_thoi_diem:249:62
TONG 5 · GIET 4 · SONG_SACH 1 · CHI_LOI_VO_CAN 0 · LOI_CHAY 0
TAP_CON neo={"cong_cu": "1b3e4a9e…c0c", "goc": "47db3cf8…6691", "manifest": "9f9fc648…1488", "python": "3.13.18", "test": "a5f50954…62f"}
real 3m53s · rc=0 · baseline SONG, 56/56 ca đạt
c2:_thoi_diem:247:8      GIET c41  DO:c41_truong_cau_truc_va_cli:CLI rc=1: … Traceback …
e:phan_giai:222:28       GIET c41  DO:c41_truong_cau_truc_va_cli:mot nguon glob: 1 … Traceback …
g:kiem_ho_so:335:34      GIET c41  DO:c41_truong_cau_truc_va_cli:truong danh sach nguon
i5:RE_MOC:escape@84 \d→. GIET c42  DO:c42_bien_mau_va_readback:bien moc '2026-10-16T03:041'
g:_thoi_diem:249:62      SONG
```

Bằng chứng dương 4/4 `GIET` khớp bảng (hai số bằng nhau); F1 vẫn `SONG` trên head, nên hạng của nó phụ thuộc hoàn toàn vào lập
luận trong bảng, và lập luận ấy sai (3.3).

## 4. Consumer — phép tìm độc lập

```
$ rg -l --hidden -g '!.git/**' -g '!*.enc' -g '!*token*' -g '!*cookie*' -g '!credentials*' -g '!ops/reviews/**' -g '!*.md' -g '!ops/land/**' 'land_evidence_nguon' .
.claude/dev/ci_dang_ky_test.py · ops/ci_duong_nhanh.py · ops/ci_duong_nhanh_test.py · ops/gate_output_doi_chieu.py · ops/gate_output_doi_chieu_test.py
ops/land_evidence_nguon.py · ops/land_evidence_nguon_test.py · ops/leases/wp773-*.yaml (4) · ops/specs/… (dữ liệu/patch lịch sử)
```

`ci_dang_ky_test.py` chỉ đọc đầu ra của BỘ TEST (regex `MOI`); `ci_duong_nhanh.py:1050–1059` quyết định theo returncode, in lại ba
dòng cuối; workflows (`ci.yml:116,757,764`) chỉ gọi `ci_duong_nhanh.py`; `gate_output_doi_chieu*.py` không đọc stdout module B;
`docs/PROTOCOL_DA_PHIEN.md` không phân tích stdout. Tôi không tìm thấy consumer nào executor bỏ sót (bảng của executor có thêm
`ops/land/pr1249-wp1240-provenance/do_nghiem_thu.py`, phép đo lịch sử). Ghi nhận, không tính finding: cột (c) của 37 hàng
`NGOAI_HOP_DONG` là một câu chung trỏ `bang-consumer.tsv` (lý do theo consumer, không theo ID); tôi đã kiểm lý do ấy đúng cho cả
37 ID, kể cả việc `ci_duong_nhanh.py:1058` in lại ba dòng cuối để người đọc xem (không quyết định theo nội dung).

## 5. Mẫu đã kiểm

Cách chọn: `random.Random(0x51a8a1bc)` (8 chữ số hex đầu của `reviewed_sha`, cố định trước khi đọc kết quả), `sample` 6 từ 22 ID
`TUONG_DUONG` (đã bỏ hai ID ngoại lệ chủ kho) xếp theo tên, rồi 8 từ 37 ID `NGOAI_HOP_DONG` xếp theo tên
(`../out/scripts/chon_mau.py`, `../out/mau.txt`). Ngoài mẫu, tôi đọc thêm cả 22 hàng `TUONG_DUONG` và 37 hàng `NGOAI_HOP_DONG` để quét lớp (M2).

| ID | Bảng | Kết luận của tôi | Đầu vào phân biệt / phép đo |
|---|---|---|---|
| `g:_thoi_diem:249:62` | TUONG_DUONG | **SAI** (F1) | `pre_merge_checks: ["٢٠٢٦-10-16T03:04Z"]` + readback 9001 ⇒ stdout khác (3.3) |
| `i6:RE_SO_POS:lookaround@0 bo` | TUONG_DUONG | Đúng | Vét cạn `findall` mọi chuỗi ≤ 8 ký tự trên {1,/,␠,h,x}, ≤ 6 khối trên {hong␠,1,/,x,␠}, ≤ 7 khối có chữ số U+0663: 0 khác |
| `j1:kiem_ho_so:358:7` | TUONG_DUONG | Đúng | `duyet` chặn set/tuple/bytes trước; mọi kiểu SafeLoader còn lại (int, float kể cả nan/inf, bool, null, str, date, datetime, dict, list): `is not None` ≡ `!= None` |
| `g:token_nguon:196:29` | TUONG_DUONG | Đúng | `~` không thuộc lớp `RE_DAI` (đo `False`), nên `rstrip('.~')` ≡ `rstrip('.')` trên mọi `group(0)` |
| `i6:RE_SO_POS:lookaround@14 bo` | TUONG_DUONG | Đúng | Cùng phép vét cạn: 0 khác |
| `g:kiem_ho_so:349:46` | TUONG_DUONG | Đúng | `codecs.lookup('utf-8~').name == 'utf-8'`; `decode(…, 'replace')` khớp trên 4 mẫu byte hợp lệ/hỏng |
| `g:kiem_ho_so:404:31` | NGOAI_HOP_DONG | Đúng | Chỉ thêm `~` cuối câu ghi chú; nhãn `ghi chú`, `L7`, đường `$.x.reviewer_assurance_81`, `$.assurance_81` nguyên vẹn; không consumer đọc |
| `g:kiem_ho_so:400:62` | NGOAI_HOP_DONG | Đúng | `~` cuối câu; tên kiểu `bool` và đường nguyên vẹn |
| `g:main:551:66` | NGOAI_HOP_DONG | Đúng | `~` trước `{e}`; nhãn, `nhan` (đường), tên kiểu `FileNotFoundError` nguyên vẹn (bị giết riêng bởi 551:20/551:46) |
| `g:kiem_ho_so:328:96` | NGOAI_HOP_DONG | Đúng | `~` sau "lời khai đo"; tên thư mục provenance và số đếm nguyên vẹn (bị giết riêng bởi 328:28/328:69) |
| `g:main:535:59` | NGOAI_HOP_DONG | Đúng | Chỉ chuỗi `help` của argparse (`--help`); không consumer đọc |
| `g:kiem_ho_so:351:32` | NGOAI_HOP_DONG | Đúng | `~` trước `{e}` của `OSError`; nhãn/đường/rc nguyên vẹn |
| `g:kiem_ho_so:387:28` | NGOAI_HOP_DONG | Đúng | `~` cuối "L7 mất miễn trừ: … kiểm đủ"; không consumer nào ngoài người đọc |
| `g:kiem_ho_so:335:72` | NGOAI_HOP_DONG | Đúng | `~` trước trích đoạn lời khai; trường `(token: …)` nguyên vẹn |

Quét thêm (ngoài mẫu) cùng lớp: 16 `TUONG_DUONG` còn lại (không tính hai ID ngoại lệ chủ kho) — 15 không tìm được đầu vào phân
biệt qua caller thật (đọc mã; đo chạy thêm `i6:RE_SO_POS:lookaround@46 bo` bằng cùng phép vét cạn: 0 khác, và `g:merged_at:265:48`
qua CLI với readback byte hỏng: cùng `UnicodeDecodeError: 'utf-8' codec …`, `KHAC=False`); 1 là F2 (phân biệt dưới miền gọi trực tiếp). 37 `NGOAI_HOP_DONG`: 36 chỉ đổi văn bản tự do (thêm `~` vào câu, hoặc độ dài cắt trích đoạn `[:60]`/`[:90]`, hoặc
bỏ `.strip()` của trích đoạn); 1 chạm trường cấu trúc (F4).

## 6. Ca `GIET` mới (c41–c44)

- 126 `GIET` ở `kq-187.jsonl`: c41 54, c42 53, c43 11, c44 8; không ID nào có `HONG` trước ca giết. 15 ID `VO_CAN` ở base nay chết
  bằng `DO:` của c41/c42/c44: phần lớn vì module ném traceback (rc 1 + stderr khác rỗng + thiếu dòng `TỔNG:`), đó là hành vi quan
  sát được của CLI mà `db_cli` chốt bằng `bang` ⇒ tín hiệu chốt của ca, không phải ngoại lệ vô can của giàn.
- Kill của các đột biến `g`/`e`: bám token đường dẫn (`$.x[0]`, `$.pre_merge_checks[0].x`, `pr9001-thu-provenance/`), khoá
  (`positive`, `merged_at`, `thuc_thi`, `x`), số đếm (`0`, `2`, mốc), tên kiểu ngoại lệ, dòng `TỔNG:` và bộ đếm dòng tóm tắt. Không
  thấy chốt bám câu nguyên văn. Không thấy kỳ vọng tự cấp tín dụng.
- Độ bền: F3 (c43).

## 7. Phân loại Windows ADR-0060 M3

**`required`**: dừng ở bước 2. Bước 1 không khớp (diff chạm `ops/*.py`, không thuộc làn lưu trữ). Bước 2 khớp vì các dòng THÊM
trong tệp `*.py` chứa `subprocess`: `ops/land_evidence_nguon_test.py:184` (`db_cli`), `:233` (c41), `:288` và `:298` (c43). Ngoài từ
khoá, F3 là lý do thật để lo về Windows: c43 so đường tạm tuyệt đối chưa chuẩn hoá. Lượt Windows LOCAL tập trung (§5 bước 1–3) trên
base và head do phiên điều phối chạy. Tôi KHÔNG ĐO ĐƯỢC Windows ở đây (container Linux).

## 8. Chưa đo được

- §2.4 / §5.7 luật 9 đủ 695 hai vế (phiên điều phối đo; tôi chỉ được ≤ 5 ID).
- §5.4 `scripts/tl.py --selftest` (prompt cấm).
- §4 thời gian cặp base/head (không chạy cặp; trần hai lượt chạy test).
- Hành vi trên Windows của c41–c44, đặc biệt c43 (F3).
- §5.2 `ops/gate_output_doi_chieu_test.py` và §5.3 `land_evidence_nguon.py --root .` trên HEAD: không chạy lại (ngoài lệnh được
  phép); tệp module và bộ test A không đổi so với base.
