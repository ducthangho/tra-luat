VERDICT: request_changes · reviewed_sha: 257b06f31778a5eaebc989a825fca386bfccfa85

# Review mã lượt 2/4 — packet `dot-b-rang` r2 g2 (#1570)

Reviewer độc lập, chỉ đọc, khác provider với executor. Nguồn tiêu chí: đặc tả đóng băng `dot-b-rang-r2.md` (tự băm:
`698c93fd…a470`, khớp), `docs/PROTOCOL_DA_PHIEN.md` §8.3, ADR-0060 M1/M2/M3, verdict lượt 1 (`../dau-vao/review1/VERDICT.md`).
Mọi tệp tôi tạo nằm dưới `../out/` (script `../out/scripts/`, log `../out/*.log`, dữ liệu tạm `../out/tmp/`). `<rv2>` dưới đây là
thư mục review. Clone không bị sửa: `git status --porcelain --ignored` trước và sau mọi phép đo chỉ có `!! .claude/.packet_state/`
(tệp `session-start.ran` do hook phiên tạo lúc 13:54:14Z, trước lệnh đầu tiên của tôi).

Kết luận một dòng: F1, F2, F4 đóng có bằng chứng. F3 **chưa đóng**: bản vá F3 sửa được symlink và dấu cách nhưng sinh biểu hiện
mới cùng lớp (F5, P2): c43 so dòng stdout CLI theo `"\n"` trên bytes chưa chuẩn hoá kết thúc dòng, nên đỏ khi stdout là CRLF như
Python gốc trên Windows. Bản cha `51a8a1b` không có lỗi này. M3 Windows là `required`.

## 0. Danh tính đã tự xác minh

| Mục | Kết quả đo |
|---|---|
| HEAD / cha / ông | `257b06f31778…` / `51a8a1bc196d…` / `24d624aa0e04…`; clone đầy đủ (`is-shallow-repository` = false), `core.abbrev` 7 |
| Tree / blob test HEAD | tree `fe042ca3…` = tree executor tính trước; blob `c91b07bd…` = handoff |
| sha256 test HEAD | `86f77cba52695a1f4d5b166e669121eb5047443f06bff590a3f3b18599a79ef1` (khớp) |
| `git diff --numstat 24d624a...HEAD` | `169 0 ops/land_evidence_nguon_test.py` (1 tệp, đúng write set, dưới trần 420) |
| `git diff --check 24d624a...HEAD` | rc 0 |
| Rework `git diff 51a8a1b HEAD` | `10 3`; khớp nội dung `rework.patch` của executor |
| Module / bộ quét | `ops/land_evidence_nguon.py` `47db3cf8…6691`; `quet_dot_bien.py` `1b3e4a9e…c0c` (khớp §Định danh) |
| Đặc tả / tồn kho | `698c93fd…a470` / `08d74e06…b490b` (khớp) |
| Hiện vật executor | `sha256sum -c ../ra-executor.sha256`: 134/134 OK |
| Manifest | 187/187 ID tồn kho có trong `manifest.jsonl`; sha256 `src` khớp cột tồn kho (0 lệch) |
| Ruff F 0.15.15 `--no-cache` | HEAD `All checks passed!` rc 0; base (trích `24d624a`) `All checks passed!` rc 0 ⇒ delta 0 (`../out/ruff.log`) |

## 1. Bảng đóng finding lượt 1

| Finding | Phép đóng (theo verdict lượt 1) tôi tự chạy | Output thật | Đóng? |
|---|---|---|---|
| F1 `g:_thoi_diem:249:62` (`tuong-duong-co-dau-vao-phan-biet`) | (1) `python3 -I -B ../out/scripts/cli_phan_biet.py` (CLI thật, module gốc vs `src` đột biến). (2) Hàng bảng phải là `NGOAI_HOP_DONG`, cặp (a) đúng dòng mà đầu vào ấy sinh ra, kèm (b)(c). (3) Thêm: vét cạn 135 000 chuỗi khớp `RE_MOC` xem có khác THÀNH/BẠI (đổi rc/nhãn) không | (1) Ả Rập `KHAC=True`, toàn chiều rộng `KHAC=True`, ASCII `KHAC=False`, readback hỏng `KHAC=False`. (2) Hàng `SONG/SONG/NGOAI_HOP_DONG`; (a) `before`/`after` trùng từng ký tự với dòng tôi đo (`…sai: Invalid isoformat string: '٢٠٢٦-10-16T03:04+00:00'` → `…'٢٠٢٦-10-16T03:04Z'`), rc [2,2]; (b) 93 consumer, bao trùm cả 8 tệp mã tôi tìm được (mục 6); (c) lý do theo từng consumer và từng ID. (3) `135000 chuoi · khac THANH/BAI 0 · khac GIA TRI 0 · chi khac VAN BAN LOI 28080` ⇒ chỉ văn bản do Python in lại đổi; nhãn, mốc đầu vào, đường, số đếm, rc giữ nguyên | **ĐÓNG** |
| F2 `b:_la_nguon:212:39:ve0` (`tuong-duong-co-dau-vao-phan-biet`) | Luật 9, bộ quét ghim, manifest con 5 ID, kho rỗng, `PYTHONPATH=<clone>/ops` | `b:_la_nguon:212:39:ve0 \| GIET \| ['c44_ham_tra_ve_va_l8_tuy_chon'] \| hong [] \| DO:c44_ham_tra_ve_va_l8_tuy_chon:nguon tep voi ho so duoi tep`. Ca `test:320` gọi đúng `_la_nguon(f, "a.txt", goc, f / "x.yaml")`, kỳ vọng `True` viết tay (gốc True / đột biến False, `../out/truong_token_va_la_nguon.log`) | **ĐÓNG** |
| F3 c43 (`ky-vong-duong-dan-khong-chinh-tac`) | `../out/scripts/c43_duong_tam.py` với tạm qua symlink và tạm có dấu cách; vế "XANH ở lượt Windows M3" thì đo bằng mô phỏng CRLF (Windows thật KHÔNG ĐO ĐƯỢC ở container Linux) | Linux: `tam qua symlink (…/lien_ket): rc=0`, `tam chinh tac (…/co cach): rc=0` ⇒ hai biểu hiện cũ đóng. Windows (mô phỏng): `c43_dem_cli_va_thieu_yaml · newline=crlf · rc=3 "DO:c43_dem_cli_va_thieu_yaml:duong CLI: thieu '…/kho/ops/land': KHÔNG ĐO ĐƯỢC: không thấy hồ sơ … dưới …/kho/ops/land\r\n…"` ⇒ bản vá sinh biểu hiện mới F5 (mục 3) | **CHƯA ĐÓNG** |
| F4 `g:kiem_ho_so:335:59` (`phan-hang-ngoai-hop-dong-khong-du-bang-chung`) | Luật 9 trên head (cùng lượt 5 ID) | `g:kiem_ho_so:335:59 \| GIET \| ['c41_truong_cau_truc_va_cli'] \| hong [] \| DO:c41_truong_cau_truc_va_cli:truong danh sach nguon rong`. Chốt `test:199` so trường đã tách với hằng viết tay `"không có"` (gốc `['không có']` / đột biến `['không có~']`) | **ĐÓNG** |

Lượt luật 9 trên manifest con (5 dòng trích nguyên văn, sha256 `b45f05b3…f500`):

```
$ TMPDIR=<rv2>/out/tmp/scan PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py \
    chay ../out/tmp/manifest-5.jsonl ops/land_evidence_nguon_test.py --ra ../out/kq-5.jsonl --song-song 4 --goc ops/land_evidence_nguon.py
TONG 5 · GIET 5 · SONG_SACH 0 · CHI_LOI_VO_CAN 0 · LOI_CHAY 0
TAP_CON neo={"cong_cu": "1b3e4a9e…c0c", "goc": "47db3cf8…6691", "manifest": "b45f05b3…f500", "python": "3.13.18", "test": "86f77cba…9ef1"}
rc=0 wall=112s · baseline SONG, 56/56 ca đạt
i6:RE_SO_POS:lookaround@0 bo | GIET | c42 | DO:c42_bien_mau_va_readback:bien so positive khi bat dau giua day: '11/1'
g:main:572:67               | GIET | c43 | DO:c43_dem_cli_va_thieu_yaml:duong CLI: thieu '<rv2>/out/tmp/scan/len_cay_…/kho/ops/land'
g:main:551:20               | GIET | c43 | DO:c43_dem_cli_va_thieu_yaml:thieu truong {'vang.yaml'}: …
```

Bằng chứng dương 5/5 `GIET` (hai số bằng nhau), mỗi kill qua `DO:` của đúng ca chốt, 0 `HONG`.

## 2. Bảng lớp (ADR-0060 M2, §8.3)

Đếm: **1 lớp có finding mở, 1 biểu hiện mở** (F5, P2). Hai lớp của lượt 1 ĐÃ VÁ THẬT. Hai lớp dự kiến còn lại quét ra 0 biểu hiện.

| Slug lớp | Biểu hiện (ID / dòng / ca) | Mức cao nhất còn mở | Cách vá chung | Phép đóng (phải đỏ / phải xanh) |
|---|---|---|---|---|
| `ky-vong-duong-dan-khong-chinh-tac` (lượt 1, `51a8a1b`) | F3 (lượt 1): kỳ vọng đường tuyệt đối chưa `resolve()`, tách theo khoảng trắng. Linux đã đóng. **F5 (lượt 2, `257b06f`, do bản vá F3 sinh ra):** `ops/land_evidence_nguon_test.py:298` `ra.partition("\n")[0].endswith(" " + duong)`, với `ra = r.stdout.decode("utf-8")` (`:293`) là bytes chưa qua universal newlines. Stdout CRLF ⇒ dòng đầu kết thúc bằng `\r` ⇒ c43 đỏ dù đường đúng. Đã quét mọi phép so dòng stdout CLI trong phần thêm (`:188` split `"\nland_evidence_nguon:"`, `:300` `splitlines()`+`startswith`, `:199` trường token, `:1219` trong bộ nhớ): chỉ `:298` nhạy CRLF (đo: c41, c42 xanh dưới CRLF) | **P2** | Chuẩn hoá kết thúc dòng trước mọi phép so theo vị trí dòng của stdout CLI: `splitlines()`, `.rstrip("\r")`, hoặc bắt bằng `text=True` như base (`24d624a` dòng 263/283/295). Giữ kỳ vọng dựng từ `goc.resolve()` và ranh giới khoảng trắng trước đường, để `g:main:572:67` vẫn chết. Vá thử trong bộ nhớ (`.rstrip("\r")` sau `partition`) cho xanh 6/6 tổ hợp và vẫn giết 572:67 (mục 3) | Phải XANH: `../out/scripts/c43_crlf.py <test> c43_dem_cli_va_thieu_yaml crlf <tạm>` với tạm chính tắc, qua symlink, có dấu cách (cả `lf`); `c43_duong_tam.py` symlink và dấu cách. Phải ĐỎ (GIET): luật 9 `g:main:572:67`, cả khi chạy c43 trên đột biến dưới CRLF. Và lượt Windows M3 (§5 bước 1) trên head: c43 không nằm trong tập đỏ của head ngoài tập đỏ của base |
| `tuong-duong-co-dau-vao-phan-biet` (lượt 1) | F1 (→ `NGOAI_HOP_DONG`, đóng), F2 (→ `GIET`, đóng), `i6:RE_SO_POS:lookaround@0 bo` (executor tự tìm, → `GIET`). Quét lại 19 `TUONG_DUONG` còn lại (trừ 2 ngoại lệ chủ kho) theo cả hai cơ chế của lớp: (a) khác biệt chỉ lộ ở thông điệp lỗi (cơ chế F1): chỉ `g:merged_at:265:48` và `g:kiem_ho_so:349:46` có đường lỗi chạm phần đổi, đo `KHAC=False` (CLI byte hỏng; `decode(…,'replace')` không ném); (b) miền gọi trực tiếp (cơ chế F2): `token_nguon`, `phan_giai`, `l8`, `nap_yaml`, `kiem_ho_so`, `RE_SO_POS` đo ở mục 5–6, 0 khác | — (ĐÃ VÁ THẬT) | — | Đã chạy: mục 1, mục 5.3–5.4, mục 6 |
| `phan-hang-ngoai-hop-dong-khong-du-bang-chung` (slug dự kiến §6, lượt 1) | F4 (→ `GIET`, đóng). Quét 37 `NGOAI_HOP_DONG`: với mỗi ID, liệt kê đột biến anh em cùng dòng và chốt giết chúng (`../out/anh_em_nhd.log`). Không còn ID nào mà anh em bị giết bằng chốt đọc chính phần mà ID ấy đổi; mọi chốt anh em bám nhãn/đường/khóa/tên kiểu/số đếm. 37/37 hàng có (a)(b)(c) theo từng ID | — (ĐÃ VÁ THẬT) | — | Đã chạy: mục 1, mục 6 |
| `lap-luan-ke-thua-chua-doc-lai` (slug dự kiến §6) | 0 biểu hiện. So 58 hàng không-`GIET` với `bang-186-id.tsv`: độ giống văn bản 0,02–0,38, không hàng nào chép nguyên. Đọc 19 lập luận `TUONG_DUONG` và 37 `NGOAI_HOP_DONG` trên module r2: tên hàm, nguồn kiểu (`MIEN_TRU_V4` cho 487:11, `MIEN_TRU_CUTOVER` cho 553:11, `get_single_node` cho 300:35/310:46) và nhánh khớp; con số "710" trong hai hàng là số phép thử, không phải số dòng | — | — | — |
| `nghiem-thu-khong-co-lap-chot-dich` (lịch sử #1539, R4-02) | Đóng có bằng chứng (mục 5.1) | — | — | Đo lại ở lượt này: gỡ hoặc làm yếu chốt `:1138` ⇒ c39 đỏ; P1/P2/P3 mỗi cái có biến thể chỉ nó bắt |
| `dot-bien-song-chua-phan-hang` (slug dự kiến §6) | 0 biểu hiện: 187/187 ID có đúng một trạng thái (mục 4) | — | — | — |

## 3. Finding mới F5 — c43 đỏ khi stdout CLI là CRLF (P2, lớp `ky-vong-duong-dan-khong-chinh-tac`)

**Cơ chế.** `test:292–298`: `r = subprocess.run([...], capture_output=True, timeout=30)`; `ra = r.stdout.decode("utf-8")`;
`bang(ra.partition("\n")[0].endswith(" " + duong), …)`. Bắt dạng bytes nên không có universal newlines. Python gốc trên Windows ghi
stdout với newline dịch thành `\r\n`, và `reconfigure(encoding=…, errors=…)` ở `land_evidence_nguon.py:68–70` không đổi newline.
Kho đã tự đo hành vi này trên `windows-latest` (`ops/cong_cu_test.py` t23: "Git Bash trên Windows nhận stdout CRLF từ python native",
run 33629605694, `'batch-path-t21\r'`). Base không dính vì mọi chỗ base bắt stdout CLI đều dùng `text=True` hoặc chỉ tìm chuỗi
con/regex (số dòng của base `24d624a`: `263, 283, 295, 357–358, 752–753`); `chay`/`ky` của base chạy trong tiến trình qua
`redirect_stdout` (LF, dòng 153–161).

**Đo** (`../out/scripts/c43_crlf.py`): nạp bộ test NGUYÊN VẸN trong bộ nhớ, chỉ bọc lời gọi `python -B <MA> …` để module chạy qua
`runpy` sau `sys.stdout.reconfigure(newline=NL)`. Không ghi tệp nào trong clone.

```
$ PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ../out/scripts/c43_crlf.py <nguon test> c43_dem_cli_va_thieu_yaml <lf|crlf>
[land_evidence_nguon_test.py (HEAD 257b06f)] newline=lf   · rc=0 ''
[land_evidence_nguon_test.py (HEAD 257b06f)] newline=crlf · rc=3 "DO:c43_dem_cli_va_thieu_yaml:duong CLI: thieu '/tmp/len_cay_lh0hrd8m/kho/ops/land':
    KHÔNG ĐO ĐƯỢC: không thấy hồ sơ *-land-evidence.yaml nào dưới /tmp/len_cay_lh0hrd8m/kho/ops/land\r\nland_evidence_nguon: 0 ĐẠT · … · tổng 0\r\nTỔNG: KHÔNG ĐO ĐƯỢC\r\n"
[test_51a8a1b.py (cha, trước rework)] newline=lf   · rc=0 ''
[test_51a8a1b.py (cha, trước rework)] newline=crlf · rc=0 ''
c41_truong_cau_truc_va_cli · newline=crlf · loi goi module boc=37 · rc=0 ''
c42_bien_mau_va_readback   · newline=crlf · loi goi module boc=12 · rc=0 ''
```

Ma trận (`../out/c43_crlf_ma_tran.log`; HEAD = ứng viên, vá thử = HEAD với `.rstrip("\r")` chèn sau `partition`, chỉ ở `../out/tmp/`):

| Nguồn test | LF chính tắc | LF symlink | LF dấu cách | CRLF chính tắc | CRLF symlink | CRLF dấu cách | c43 trên đột biến `g:main:572:67` (LF / CRLF) |
|---|---|---|---|---|---|---|---|
| HEAD `257b06f` | rc 0 | rc 0 | rc 0 | **rc 3** | **rc 3** | **rc 3** | rc 3 / rc 3 |
| Vá thử | rc 0 | rc 0 | rc 0 | rc 0 | rc 0 | rc 0 | rc 3 / rc 3 |

**Tác động.** M3 là `required` (mục 8). Lượt Windows chạy §5 bước 1 trên base và head; c43 là ca mới nên đỏ trên head mà không có
trên base ⇒ vi phạm ADR-0060 M3 "xanh" (b) ⇒ chặn merge. `gate-registry` trên `windows-latest` (khi dispatch hoặc PR mang nhãn
`windows`, `ci.yml:79–84`) cũng đỏ. Vì vậy xếp P2, cùng mức F3 lượt 1.

**Trạng thái đo.** Đã xác nhận bằng mô phỏng trên Linux và bằng đối chứng bản cha. Windows thật: KHÔNG ĐO ĐƯỢC (container Linux).
Phép đóng ghi ở bảng lớp.

## 4. Đối chiếu đặc tả từng mục

| Mục | Kết luận | Bằng chứng |
|---|---|---|
| §2.1 R4-02 | ĐẠT | `test:1138` `set(vu_tru[:128]) == {chr(i) for i in range(128)}`: vế phải dựng từ `range`, không đọc `vu_tru`; chốt category ngoài ASCII (`:1139–1142`) giữ nguyên. Răng đo ở 5.1 |
| §3 P1–P4 | ĐẠT | c39 `:1209–1219`: P1/P2/P3 thay qua `nap_sua` (neo đúng một lần), đòi rc 3 + `DO:c37…:mien_ascii:` + 0 ô; P4 rc 0 + 648 ô. Bộ test đầy đủ xanh (5.2) ⇒ phản chứng cũ của c36/c37/c39/c40/`wc*` giữ hành vi |
| §2.2 phân hạng 187 ID | ĐẠT | Mẫu ngẫu nhiên 6 `TUONG_DUONG` + 8 `NGOAI_HOP_DONG` (mục 6) đúng cả; quét lớp (mục 2) không thấy ID sai hạng |
| §2.2 dòng tổng | ĐẠT | `TONG GIET 129 · TUONG_DUONG 21 · NGOAI_HOP_DONG 37 · CHO_QUYET_DINH 0 · cong 187`. Tôi đếm lại (`../out/kiem_bang.log`): 187 hàng, 187 ID khác nhau, đúng tập tồn kho (0 thiếu, 0 thừa); mỗi ID đúng một trạng thái trong ba giá trị; hạng base khớp tồn kho 187/187; hạng head khớp `kq-187.jsonl` 187/187; `GIET` của bảng = `GIET` của `kq-187` (129, 0 lệch hai chiều) |
| §2.3 hai ID ngoại lệ | ĐẠT | Chỉ đúng 2 hàng (`d:map_khong_trung:285:39`, `:288:48`) dẫn issuecomment-7369346576, cả hai `TUONG_DUONG`; không hàng nào khác viện dẫn |
| §2.4 không `GIET`→hạng khác | KHÔNG ĐO ĐƯỢC | Cần luật 9 đủ 695 trên head; phiên điều phối đo, tôi chỉ được ≤ 5 ID. Trong tập 187: 126 kill của ứng viên lượt 1 vẫn `GIET` (bảng khớp `kq-187`) |
| §2.5 ca mới bám nhãn/trường | ĐẠT | Mục 7. Ca `findall(van, 1)`: hợp lệ (5.4) |
| §4 tên ca cũ | ĐẠT | AST (`../out/ast_s4.log`): base 52 ca, head 56; 0 ca mất/đổi tên; thứ tự ca cũ giữ nguyên; ca mới `c41`–`c44`; không trùng tiền tố |
| §4 khuôn đầu ra / consumer `MOI` | ĐẠT | `main`, `chay_ca`, `chay_dot_bien`, `phan_hang`, `bien_doi_c`, `chay_wave_c`, `nap_sua`, `bang`, `ca`, `nap`, `cay`, `ky` và `DOT_BIEN`, `TU_KIEM`, `MA_TRAN`, `CA`, `ID_TEP`: AST giống hệt base. Đầu ra lượt chạy của tôi khớp regex `MOI` ở `.claude/dev/ci_dang_ky_test.py:60`: `MOI khop: True` |
| §4 thời gian | KHÔNG ĐO ĐƯỢC (độc lập) | Không chạy được ba cặp base/head (trần hai lượt chạy test). Lượt head của tôi: 389 s, tải 2,5–3,5. Executor công bố 3 cặp xen kẽ trên đúng bytes `86f77cba…`: delta −82,4 / +10,3 / −57,3 s ⇒ trung vị −57,3 (≤ 60), max +10,3 (≤ 120); tôi chỉ đọc, không đo lại |
| §5.1 | ĐẠT trên Linux | Mục 5.2. Windows: xem F5 |
| §5.2, §5.3 | KHÔNG ĐO ĐƯỢC (không chạy) | Không thuộc các lệnh prompt cho phép rõ ràng. Module và bộ test A không đổi so với base, chỉ bộ test B đổi |
| §5.4 selftest | KHÔNG ĐO ĐƯỢC | Prompt cấm chạy `scripts/tl.py` |
| §5.5 / §5.6 / §7 | ĐẠT | Mục 0 |

## 5. Bằng chứng chạy được khác

### 5.1 Răng chốt R4-02 (đột biến CA trong bộ nhớ)

```
$ PYTHONPATH=$PWD/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ../out/scripts/rang_r402.py .
nguyen_ven:        c39 rc=0
go_chot:           c39 rc=3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
ky_vong_tu_vu_tru: c39 rc=3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
chi_dem_128:       c39 rc=3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
bo_dau_U0000:      c39 rc=3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
bo_cuoi_U007F:     c39 rc=3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P2: rc=0, o=648,
chi_hai_dau:       c39 rc=3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P3: rc=0, o=648,
tap_con:           c39 rc=3 DO:c39_c37_do_khi_bo_sinh_lech_mien:P1: rc=0, o=648,
```

Gỡ chốt làm c39 đỏ. Thay kỳ vọng bằng chính `vu_tru` cũng làm c39 đỏ, nên vế phải phải dựng độc lập với `vu_tru`. P1, P2, P3 mỗi cái
có một biến thể chỉ nó bắt (`bo_dau`→P1, `bo_cuoi`→P2, `chi_hai_dau`→P3), tức răng riêng.

### 5.2 Bộ test đầy đủ trên HEAD (lượt 1/2 được phép; lượt 2 không dùng)

```
$ git rev-parse HEAD; sha256sum ops/land_evidence_nguon_test.py
257b06f31778a5eaebc989a825fca386bfccfa85
86f77cba52695a1f4d5b166e669121eb5047443f06bff590a3f3b18599a79ef1  ops/land_evidence_nguon_test.py
$ TMPDIR=<rv2>/out/tmp/run1 PYTHONDONTWRITEBYTECODE=1 python3 -B ops/land_evidence_nguon_test.py
WAVE C: ID 12 · CA 12/12 · DOT BIEN 14/14
TONG: DAT
CA: 44/44 dat
DOT BIEN: 145/145 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
rc=0 wall=389s
```

### 5.3 F1: không có đầu vào đổi rc/nhãn (`../out/f1_va_re_so_pos.log`)

```
F1: 135000 chuoi fullmatch RE_MOC · khac THANH/BAI 0 · khac GIA TRI 0 · chi khac VAN BAN LOI 28080
```

Không gian thử: 5 giá trị năm (ASCII gồm biên 0000/9999, Ả Rập, toàn chiều rộng), tháng/ngày/giờ/phút/giây có cả giá trị biên
(00, 13, 24, 60, giờ toàn chiều rộng), giây lẻ 3/7/10 chữ số, `T`/`t`/dấu cách, `Z`/`z`/`+00:00`/`-0230`/rỗng. Mọi caller thật đưa vào `_thoi_diem` chuỗi `fullmatch` hoặc `findall`
của `RE_MOC`, nên `'Z~'` không bao giờ xuất hiện; khác biệt chỉ còn chuỗi Python in lại trong `ValueError`.

### 5.4 Ca mới `RE_SO_POS.findall(van, 1)` (`test:252–253`): miền gọi hợp lệ, không phải hợp đồng dựng ra để giết đột biến

```
$ python3 -I -B ../out/scripts/f1_va_re_so_pos.py <rv2>     # findall(s, pos, endpos), mọi chuỗi ≤ 6 khối trên {1, ٣, /, ␠, h, "hong ", x}
i6:RE_SO_POS:lookaround@14 bo: 8608530 phep so findall(s,pos,endpos) · 0 khac · vi du None
i6:RE_SO_POS:lookaround@46 bo: 8608530 phep so findall(s,pos,endpos) · 0 khac · vi du None
i6:RE_SO_POS:lookaround@0 bo:  8608530 phep so findall(s,pos,endpos) · 3676 khac · vi du ('11/1', 1, 4, [], ['1/1'])
$ (../out/re_so_pos_pos0.log)
@0 voi findall(s) (pos=0, mien module dong 352): 2396745 chuoi, 0 khac
@0 findall("11/1", 1): goc [] dot bien ['1/1']
```

Phán quyết, đối chiếu đặc tả:
- §2.2 định nghĩa `TUONG_DUONG` là "không đầu vào nào phân biệt được hành vi quan sát được (giá trị trả về …)". `RE_SO_POS` là hằng
  công khai của module, và c42 của chính ứng viên đã gọi thẳng `m.RE_SO_POS.findall(van)`. `pos` nằm trong chữ ký của đúng phương
  thức ấy. Với miền đó, @0 có đầu vào phân biệt (`[]` vs `['1/1']`), nên `TUONG_DUONG` sai. Không có trạng thái thứ tư, và
  `NGOAI_HOP_DONG` chỉ dành cho văn bản tự do, nên `GIET` là trạng thái duy nhất hợp đặc tả. Tiền lệ: F2 lượt 1 (miền gọi trực tiếp
  phải nhất quán với chính bộ test).
- §2.5 cấm biến VĂN BẢN chẩn đoán thành hợp đồng. Ca này chốt ngữ nghĩa ngữ pháp token (biên chữ số trái, đúng câu "biên chữ số"
  của L2 trong docstring module) bằng kỳ vọng viết tay `[]`, không chạm văn bản. Không vi phạm.
- Miền được áp nhất quán, không chọn riêng để giết: cùng miền `pos/endpos` áp cho anh em @14/@46 và chúng vẫn tương đương (0 khác
  trên 8,6 triệu phép so). Tôi chấp nhận hạng `TUONG_DUONG` của @14/@46.
- Ghi nhận, không tính finding: dưới lời gọi thật của module (`land_evidence_nguon.py:352`, `pos=0`) @0 tương đương (0 khác trên
  2,4 triệu chuỗi). Kill này chốt một tính chất của hằng, không thêm bảo vệ cho đường chạy của cổng. Câu `call_domains` trong
  `handoff.yaml` (`lop_va_duong_vao`) vẫn ghi `RE_SO_POS.findall(str)`; câu đúng nằm ở `direct-call-domains.json` và
  `additional-entry-before-edit.json` (`str và pos/endpos`).

## 6. Mẫu đã kiểm

Cách chọn (`../out/scripts/chon_mau.py`, `../out/mau.txt`): `random.Random(0x257b06f3)` (8 chữ số hex đầu của `reviewed_sha`, cố định
trước khi đọc kết quả); `sample` 6 từ 19 ID `TUONG_DUONG` (đã bỏ hai ID ngoại lệ chủ kho) xếp theo tên, rồi `sample` 8 từ 37 ID
`NGOAI_HOP_DONG` xếp theo tên. Với mỗi ID tôi đọc dòng gốc và bản đột biến (`src` của manifest, `../out/diff-td.log`,
`../out/diff-nhd.log`), rồi tự dựng đầu vào và chạy CLI thật: module gốc vs toàn văn `src`, cùng cây tạm dưới `../out/tmp`
(`../out/scripts/mau_td.py`, `../out/scripts/mau_nhd.py`). Không dùng đầu vào của executor.

| ID | Bảng | Kết luận của tôi | Đầu vào phân biệt / phép đo |
|---|---|---|---|
| `g:token_nguon:196:29` | TUONG_DUONG | Đúng | `RE_DAI.search('~')` = None. Vét cạn 66 429 chuỗi ≤ 5 khối trên {a . ~ / ␠ x.txt .json - *}: 0 khác; `token_nguon(None/7/b'a.txt')`: cùng `TypeError` cùng thông điệp |
| `j1:main:553:11` | TUONG_DUONG | Đúng | `bam` ∈ {str, None}. CLI với tên trong/ngoài `MIEN_TRU_CUTOVER` × 3 hồ sơ (hợp lệ, YAML hỏng, lời khai đo): 6/6 `KHAC=False` |
| `j1:kiem_ho_so:358:7` | TUONG_DUONG | Đúng | `pre_merge_checks` ∈ {null, ~, [], {}, "", 0, false, .nan, .inf, date, datetime, "x", [datetime], {a: datetime}, [null], [[]]} × 3 provenance: 48/48 `KHAC=False` |
| `j1:kiem_ho_so:360:11` | TUONG_DUONG | Đúng | Cùng 48 tổ hợp (readback có/không/`merged_at: null`): 48/48 `KHAC=False` |
| `j1:kiem_ho_so:385:11` | TUONG_DUONG | Đúng | Tên trong/ngoài `MIEN_TRU_L7` × `reviewer_assurance_81` ∈ {DAT, ĐẠT, chua dat, 7}: 8/8 `KHAC=False` |
| `g:kiem_ho_so:349:46` | TUONG_DUONG | Đúng | Nội dung nguồn {1/1, `\xff`, `\xc3\x28`, UTF-8 có dấu} × cờ {mặc định, `-W default`, `-W error`}: 12/12 `KHAC=False` (stderr cũng bằng nhau, không có cảnh báo tên codec) |
| `g:kiem_ho_so:386:23` | NGOAI_HOP_DONG | Đúng | Nhánh chỉ tới được bằng byte có băm `f2460002…` (bản `pr924` tại `7129f7d`). Chạy với đúng byte ấy: rc 1/1, stderr rỗng, dòng tóm tắt + `TỔNG: ĐỎ` bằng nhau; đổi duy nhất `…NO-L7-3-HO-SO-KHAI-DAT-THIEU-DO)` → `…)~` (nhãn `L7 miễn trừ`, mã nợ nguyên vẹn) |
| `g:kiem_ho_so:379:84` | NGOAI_HOP_DONG | Đúng | landed true + `bookkeeping: [{y: "CHO_DIEN abc"}]`: `— 'CHO_DIEN abc'` → `— ~'CHO_DIEN abc'`; `L6`, `$.bookkeeping[0].y`, `CHO_DIEN`, rc 1 giữ nguyên |
| `g:_thoi_diem:249:62` | NGOAI_HOP_DONG | Đúng (F1) | Mục 1, 5.3 |
| `e:kiem_ho_so:393:132` | NGOAI_HOP_DONG | Đúng | `model` dài 75 ký tự: trích đoạn 60 → 61 ký tự; `L7`, `$.assurance_81.thuc_thi.model`, rc 1 giữ nguyên |
| `g:kiem_ho_so:345:45` | NGOAI_HOP_DONG | Đúng | `nguon_positive: vang.txt` vắng: `không có tệp` → `không có tệp~`; `L2`, `$.x`, `'vang.txt'` giữ nguyên |
| `g:duyet:235:69` | NGOAI_HOP_DONG | Đúng | `x: !!set {a: null}`: `…dict/list/vô hướng` → `…~`; `KHÔNG ĐO ĐƯỢC`, `$.x`, `set`, rc 2 giữ nguyên |
| `g:merged_at:267:60` | NGOAI_HOP_DONG | Đúng | readback `{`: `JSONDecodeError: Expecting…` → `JSONDecodeError: ~Expecting…`; tên tệp, tên kiểu, rc 2 giữ nguyên |
| `g:kiem_ho_so:393:51` | NGOAI_HOP_DONG | Đúng | `model: 7`: `— '7'` → `— ~'7'`; nhãn, đường, rc 1 giữ nguyên |

Với 8 mẫu `NGOAI_HOP_DONG`: rc, stderr (rỗng), số dòng, dòng `land_evidence_nguon: …` và `TỔNG:` bằng nhau; đúng 1 dòng khác; hàng
bảng có (a)(b)(c) và 93 consumer. Consumer: phép tìm độc lập của tôi
(`rg -l --hidden -g '!.git/**' -g '!*.enc' -g '!*token*' -g '!*cookie*' -g '!credentials*' 'land_evidence_nguon|land-evidence-nguon' .`,
bỏ `ops/reviews/`, `ops/specs/`, 223 tệp, `../out/consumer-rg.txt`) cho 8 tệp mã: `.claude/dev/ci_dang_ky_test.py`,
`ops/ci_duong_nhanh.py`, `ops/ci_duong_nhanh_test.py`, `ops/gate_output_doi_chieu.py`, `ops/gate_output_doi_chieu_test.py`,
`ops/land/pr1249-wp1240-provenance/do_nghiem_thu.py`, module và bộ test. Cả 8 đều có trong cột consumer của executor; executor còn
có thêm script lịch sử `ops/reviews/**`, `.github/workflows/`, `docs/PROTOCOL_DA_PHIEN.md`. Đọc mã consumer thật:
`ci_duong_nhanh.py:1050–1059` quyết định theo rc, in lại ba dòng cuối; `do_nghiem_thu.py:64–74,131–156` đếm vi phạm L7, tìm chuỗi
đường `thuc_thi.<k>` và dòng `land_evidence_nguon:` / ` 0 vi phạm`. Không consumer nào đọc phần bị đổi. Không thấy consumer bị bỏ sót.

## 7. Ca `GIET` mới (§2.5, tín dụng giả, chết vì giàn)

- `kq-187.jsonl` (`../out/kill_giàn.log`): 129 `GIET`, 129/129 assertion bắt đầu `DO:<ca>:`, 0 ID có `HONG` trước ca giết, 0
  assertion trỏ lỗi của chính bộ test (`IndexError/KeyError/AttributeError/TypeError/NameError` của giàn). Phân bố: c41 55, c42 54,
  c43 11, c44 9. Lượt 5 ID của tôi khớp (mục 1).
- Chốt mới của rework: `:199` so trường `(token: …)` đã tách với hằng `"không có"`; `:253` `findall(van, 1) == []`; `:296–299`
  `vang.yaml` + `FileNotFoundError` (token) và đường tuyệt đối dựng từ `goc.resolve()`; `:320` `_la_nguon(...) is True`. Mọi kỳ vọng
  đều viết tay hoặc dựng ở phía test, không gọi lại hàm đang bị kiểm: không có tín dụng giả. Không chốt nào bám câu chẩn đoán nguyên
  văn. `"không có"` là dấu "rỗng" của trường đã được coi là cấu trúc, theo đúng hướng vá lượt 1 gợi ý.
- Độ bền: F5 (`:298`, CRLF).

## 8. Phân loại Windows ADR-0060 M3

**`required`**: dừng ở bước 2. Bước 1 không khớp: diff chạm `ops/*.py`, không thuộc làn lưu trữ M8. Bước 2 khớp: các dòng THÊM thật
trong tệp `*.py` có `subprocess`, tại `ops/land_evidence_nguon_test.py:184` (`db_cli`), `:235` (c41), `:292` và `:303` (c43)
(`git diff -U0 24d624a...HEAD`, `../out/tmp/added_lines.txt`). Ngoài từ khoá còn có lý do thật: F5 dự báo c43 đỏ trên Windows.
Không thêm dòng nào chứa `os.name`, `sys.platform`, `platform.system`, `encoding=`, `os.sep`, `pathlib`. Sau khi vá F5, phiên điều
phối chạy Windows local TẬP TRUNG (§5 bước 1–3) trên base và head. Tôi KHÔNG ĐO ĐƯỢC Windows ở đây (container Linux).

## 9. Chưa đo được

- §2.4 / §5.7: luật 9 đủ 695 trên hai vế (phiên điều phối đo; tôi chỉ được ≤ 5 ID).
- §5.4 `scripts/tl.py --selftest`: prompt cấm.
- §4 thời gian cặp base/head: trần hai lượt chạy test; chỉ dùng một lượt head.
- §5.2 `ops/gate_output_doi_chieu_test.py`, §5.3 `land_evidence_nguon.py --root .` trên HEAD: không chạy.
- Hành vi thật trên Windows của c41–c44. F5 đo bằng mô phỏng CRLF. Riêng dòng mới `:320`
  (`_la_nguon(f, …, f / "x.yaml")`, `Path.resolve()` của đường nằm "dưới" một tệp trên NTFS) chưa đo được trên Windows.

## 10. Ghi nhận khác (không tính finding)

- Một số lượt mô phỏng c43 (`c43_crlf.py` không truyền thư mục tạm) để bộ test tạo `TemporaryDirectory` dưới `/tmp`. Thư mục ấy tự
  dọn; các `/tmp/len_cay_*`, `/tmp/quet_db_*` còn thấy có mốc 08:11–08:12 hoặc đang đổi liên tục, tức của tiến trình khác. Mọi tệp
  tôi chủ động tạo đều ở `../out/`.
- Handoff ghi `head_sha: 51a8a1b…`, `candidate.committed: false`, vì executor không ghi được `.git`. Tree/blob của commit điều phối
  `257b06f` khớp số executor tính trước (mục 0).
