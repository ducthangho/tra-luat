# BÁO CÁO vá wp1769 r2 g1, vòng vá 1 (lease `wp1769-r2-g1-fable`)

## 1. Định danh

| Mục | Giá trị |
|---|---|
| Đặc tả | `wp1769-r2.md`, SHA-256 `4b39f7256b261fc9075982650f65f001ea6729ba9f54d988230cf9dfe7cd46e0`. Năm tệp đầu vào khớp `in.sha256` trước khi đọc |
| B0 | `72800e38f73d28998c02a860fc24a91a56ec9ddd` (không đổi so với lượt 1) |
| H cũ | `12c10b6edee5c5359e65ce4d15d37864b2bf368d` (HEAD lúc vào, cây sạch, nhánh `agent/wp1769-r2-g1-fable`) |
| **H mới** | `b02581945ec0f2bf1ac6200e031e5d1d4c45320a` |
| tree(H mới) | `c656f3fc97c9bf3e065c4a7fc998ce6297c2394e` |
| Cha của H mới | `12c10b6edee5c5359e65ce4d15d37864b2bf368d`. Một commit mới, không amend, không rebase, không push |
| Thông điệp | mở đầu `wp1769 r2 g1 va 1: `, có dòng `Packet: #1769` |
| Môi trường đo | Linux 6.18.44 (cloud), Python 3.13, 4 lõi. Chạy thẳng `python3`, không gọi mạng, `gh`, model hay agent |

`git diff --numstat 72800e38… b0258194…` (so B0):

```
56	0	.claude/dev/launcher.py
442	2	.claude/dev/launcher_test.py
```

Tổng dòng thêm **498 / 500**, đúng hai tệp.

`git diff --numstat 12c10b6e… b0258194…` (so H cũ):

```
196	66	.claude/dev/launcher_test.py
```

Commit này chỉ đổi `launcher_test.py`. `launcher.py` giữ nguyên byte so với H cũ: mã sản phẩm A1 không bị đụng tới. `git diff --check` so B0 sạch. Cây sạch sau commit và sau mọi phép kiểm.

## 2. Finding → thay đổi → ca và đột biến khoá nó

| Finding | Thay đổi | Ca, đột biến, phản chứng khoá |
|---|---|---|
| **F6** P1 `fixture-junction-windows-sai-tien-dieu-kien-api` | `_R1757San.lk`: với junction, nếu đích không phải thư mục thật (vắng, hoặc là junction đứt) thì dời đích cũ sang tên tạm, tạo thư mục thật, gọi `CreateJunction`, xoá thư mục tạm, trả đích cũ về. Nhờ đó nguồn luôn là thư mục thật lúc tạo, cho cả junction đứt và vòng `v1 ⇄ v2`. Thêm tiền kiểm độc lập trong `r1757_workspace` cho từng loại liên kết: `dut`, `v1`, `v2` phải có mặt (`lexists`), không tới được (`exists` sai), `resolve(strict=True)` phải ném, và `vang` phải thực sự vắng | Tiền kiểm chạy trên mọi hệ (Linux: symlink). Phản chứng tạm: cho `dut` trỏ tới thư mục thật thì ca đỏ ở tiền kiểm. **Windows chưa đo** (mục 5.1) |
| **F1** P2 `bien-quan-sat-tac-dung-phu-chua-kin` | (a) `os.environ` thay bằng `Mapping` không kế thừa `dict`: mọi đường đọc quy về `__getitem__`, `__iter__`, `__len__`; khoá ngoài `CLAUDE_CONFIG_DIR`, liệt kê, đếm là sự kiện; ghi, xoá và mọi thuộc tính khác (`copy`, `pop`, `update`, `_data`…) là sự kiện rồi bị từ chối. `os.environb` và bảng thô `posix.environ` / `nt.environ` được bọc với tập cho phép rỗng. (b) Lưới `sys.addaudithook` độc lập với lớp bọc tên, chỉ hoạt động trong khung đọc và đúng luồng: mọi lần mở thật đi qua đây đúng một lần, chỉ F mở-đọc được đi tiếp và được đếm tại đây; các họ `socket.*`, `subprocess.*`, `os.*`, `shutil.*`, `tempfile.*`, `_winapi.*`, `urllib.*`… bị ghi rồi chặn. Lưới phủ `io.FileIO`, `io.open_code`, `_io.open`, alias `open` đã chụp sẵn, `connect_ex`, `putenv`, `unsetenv`. (c) Nhãn tính trên đường dẫn đã chuẩn hoá (`realpath` + `normcase`); mọi thứ dưới `W/.git/hooks` và `W/.claude` mang nhãn hook | 20 phản chứng mới trong `r1757_neo_va_bo_chan` (tổng 40 ID), mỗi cái gọi API thật và đòi bị chặn trước tác dụng với đúng nhãn: `bien-items`, `bien-liet-ke`, `bien-copy`, `bien-pop`, `bien-gan`, `bien-environb`, `bien-tho`, `bien-putenv`, `bien-unsetenv`, `FileIO-doc`, `FileIO-ghi`, `open_code`, `_io.open`, `alias-da-chup`, `mang-connect_ex`, `hook-chua-rut-gon`, `hook-khac`, `hook-cau-hinh`, `doc-listdir`, `F-qua-FileIO` (F mở qua tầng dưới vẫn được đếm). Bảy phản chứng tạm gỡ từng lớp bảo vệ đều làm ca đỏ đúng ID (mục 3.2) |
| **F2** P2 `ca-nghiem-thu-co-mat-khong-do` | Thêm biến thể `C05d-read`: lần mở thành công, đối tượng tệp ném `OSError(5, sentinel)` ở `read()`. Kỳ vọng `config_unreadable`, H/F 1/1, không rò sentinel. `C05a`, `C05b` giữ nguyên (lỗi lúc mở) | Mẫu mới `r1757_F2_read` dời `read()` ra ngoài `try`: giết 1/1 `r1757_noi_dung`, đỏ đúng `C05d-read:cap`. K9.6 và K9.7 nay đỏ thêm ở `C05d-read` |
| **F3** P2 `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` | `R1757_ID`: danh sách ID theo hệ thật cho cả sáu ca, viết tay trước khi chạy, không dùng vòng sinh ID nào của ca. `_r1757_ket(fx, ca)` so bằng tập ba tập với danh sách ấy: đăng ký (`fx.dk`, ghi từ bảng hàng trước lượt đọc đầu của nhóm), thực thi (`fx.da`), có bằng chứng dương (`fx.duong`, chỉ ID không có assertion nào hỏng); kèm không trùng, không lỗi. Bỏ hẳn phép đếm số lượng và `len(thu)` tự tính | Mẫu harness mới `r1757_F3_trao` đổi `C02` thành `C02x`, giữ nguyên số lượng: giết 1/1 `r1757_noi_dung` (`lech_ID=['C02','C02x']`, số đếm vẫn 51/51/51/51). Phản chứng trong `r1757_neo_va_bo_chan`: tráo một ID ở từng tập (đăng ký, thực thi, bằng chứng dương) phải đỏ, cả ba đúng phải qua. Neo của mẫu được kiểm nằm trong thân `r1757_noi_dung` |
| **F4** P3 `doi-chung-b0-h-chua-so-tung-truong` | `r1757_cach_ly` thêm hai phần. (2) Mười một tuyến CLI thật (`check`; `run` Claude trực tiếp với trust đúng, sai, sai kèm lý do bỏ qua, lý do rỗng; worktree có và không lý do; vỏ khai `--agent claude`; `--agent codex`; `khong`; `agy`), mỗi tuyến chạy trên hai bản sao của bản đang thử với cùng fixture: bản NỀN gỡ khối bộ đọc, bản BẪY thay thân bộ đọc bằng ghi dấu rồi ném. So rc, stdout, stderr (đã che định danh lượt), tập khoá của sổ và từng trường sổ trừ chín trường biến thiên khai trong `_R1757_BIEN`; kèm kỳ vọng nền cố định (rc, có `claude_trust` trong `probe_da_chay`); dấu bẫy phải vắng. (3) Chín ca nền (`r01`, `r05`, `r09`, `r10`, `r11`, ba ca `r1335`, ca resume `r484_g2`) chạy trên bản BẪY, phải `qua` và dấu bẫy vắng | 22 ID trong `R1757_ID["cach_ly"]`. `r1757_AC1` giết 1/1; đo riêng thấy mọi tuyến có trust probe đỏ (`lech-stderr`, `nen`, `bay`) cùng 7 ca nền, còn `check`, `codex`, `khong`, `agy`, `r01`, `r484_g2` giữ xanh. Đối chứng tạm: bỏ `run_id` khỏi `_R1757_BIEN` thì các tuyến đỏ ở `lech-truong-so`, tức phép so trường không rỗng |
| **F5** P3 `bien-the-fixture-lech-chu` | `C17h` trả chính U của fixture; `F` bị xoá trước hai lượt `:md`, `:tm` rồi ghi lại bản dương. Bỏ thư mục `trong` và tham số `F` thay thế | `C17h:md` 1/1 và `C17h:tm` 0/1 nằm trong `R1757_ID["profile"]`. Dưới K5.7, C17h giữ `config_missing` (đo: chỉ C17b–g đỏ). Phản chứng tạm: quên khôi phục F thì tám lượt C17i đỏ |

## 3. Bảng kiểm

Mọi lệnh chạy trên Linux cloud, cwd là gốc workspace, sau commit, cây sạch, `tested_sha` = H mới. Log ở `io2/out/tmp/h2_*.log` (mỗi log có dòng lệnh, HEAD, UTC đầu, rc, UTC cuối). Các lệnh chạy nối tiếp.

| # | Lệnh | Nền | rc | Kết quả | UTC bắt đầu → kết thúc | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | `python3 .claude/dev/launcher_test.py` | H mới | 0 | 469/469 ca đã chạy đạt, tổng 471, bỏ qua 2, hỏng 0 | 2026-12-18T16:30:15Z → 16:39:02Z | passed 469, skipped 2, failed 0 |
| 1 | cùng lệnh | B0 | 0 | 463/463, tổng 465, bỏ qua 2, hỏng 0 | số của lượt 1, không đo lại | dùng lại |
| 2 | `python3 .claude/dev/launcher_test.py --dot-bien` | H mới | 0 | 847/847 đạt, 7 không đo được trên nền này | 2026-12-18T16:39:02Z → 17:05:05Z | passed 847, not_run 7 |
| 2 | cùng lệnh | B0 | 0 | 814/814, 7 không đo được | số của lượt 1, không đo lại | dùng lại |
| 3 | `python3 -m ruff check --select F .claude/dev/launcher.py .claude/dev/launcher_test.py` | H mới | 1 | 5 lỗi F841, cùng năm biến như B0 (`PENDING`, `goc_open`, `goc_run`, `p`, `rc`) | 2026-12-18T17:05:05Z | delta F = 0 |
| 4 | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | H mới | 0 | sạch, quét 12 tệp, 0 chỗ chép doctrine | 2026-12-18T17:05:05Z | passed |
| 4 | `python3 .claude/dev/packet_loop.py adr-song --root .` | H mới | 0 | sạch, 68 ADR khớp 68 dòng | 2026-12-18T17:05:05Z | passed |
| 5 | `python3 scripts/tl.py --selftest` | H mới | 0 | 1792/1792 | 2026-12-18T17:05:05Z → 17:09:57Z | passed |
| 5 | `python3 scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | H mới | 0 | `ok=true`, `expected_file_count` 187 = `checked_file_count` 187; `failed`, `extra_files`, `errors` rỗng | 2026-12-18T17:09:57Z → 17:09:59Z | passed |

### 3.1. Ghi chú từng phép kiểm

- **Kiểm 1.** B0 không đổi nên tôi dùng lại số B0 của lượt 1 (463/463, hai ca bỏ qua). Tập ca đỏ rỗng ở cả B0 và H mới. Hai ca bỏ qua trùng nhau và là ca chỉ dành cho Windows: `t62_qua_han_ma_khong_giet_het_cay_phai_tra_125`, `r484_g4_windows_sid_alias_identity`. Số ca đăng ký không đổi so với H cũ (471): bản vá không thêm ca, chỉ thêm biến thể trong sáu ca `r1757_*`. Suite chậm hơn lượt 1 khoảng 2 phút vì `r1757_cach_ly` nay chạy thêm 22 lượt CLI và 9 ca nền.
- **Kiểm 2.** 33 mẫu `r1757_*` đều `OK giet 1/1` đúng ca đích: 31 mẫu của lượt 1 cộng `r1757_F2_read` và `r1757_F3_trao`. So từng tên với log lượt 1 (`io/out/tmp/h_db.log`): 852 tên cũ đều còn, kết quả từng tên giống hệt (0 lệch), chỉ thêm đúng hai tên mới. Bảy mẫu không đo được trùng với lượt 1 và B0, đều là mẫu Windows. 847 = 814 mẫu nền + 33.
- **Kiểm 3.** rc=1 ở cả B0 và H mới vì năm lỗi F841 có sẵn. Mã mới không thêm lỗi F nào.
- **Windows:** `not_run`. Tôi không khai kết quả Windows nào.

### 3.2. Phép đo bổ sung (tệp tạm, không thuộc bảng kiểm)

Script ở `io2/out/tmp/thu/`. Các phản chứng sửa nguồn test trong bộ nhớ hoặc dùng bản sao launcher tạm, không ghi vào kho.

| Phép đo | Kết quả |
|---|---|
| `b0eq.py`: bản NỀN mà ca cách ly dựng (launcher của H gỡ khối bộ đọc) so với `launcher.py` của B0 | Trùng nguyên byte, SHA-256 `b1a65bb04b7fac5165e929d437b687abb933cbb456ff8ab136d9ef19157bf538` |
| `pc.py` F1: tắt lưới audit | đỏ: `mang-connect_ex`, `bien-putenv`, `bien-unsetenv`, `FileIO-doc`, `FileIO-ghi`, `open_code`, `_io.open`, `alias-da-chup`, `doc-listdir` |
| `pc.py` F1: bỏ chuẩn hoá đường dẫn | đỏ: `hook-chua-rut-gon` |
| `pc.py` F1: bỏ gốc hook | đỏ: `hook-khac`, `hook-cau-hinh` |
| `pc.py` F1: `__iter__` không ghi sự kiện | đỏ: `bien-items` |
| `pc.py` F1: bỏ bọc bảng thô | đỏ: `bien-environb`, `bien-tho` |
| `pc.py` F1: bỏ `__getattr__` | đỏ: `bien-copy`, `bien-pop` |
| `pc.py` F1: không đếm F mở qua `FileIO` | đỏ: `F-qua-FileIO` |
| `pc.py` F3: tập đăng ký lệch một ID, cùng số lượng | đỏ, `lech_ID=['C01b','C01b-x']` |
| `pc.py` F3: bỏ một hàng khi chạy | đỏ, `so=51/50/50/51` |
| `ac1.py`: tập ID đỏ dưới A.C1, F2_read, K5.7 | như cột cuối mục 2 |
| `jn.py`: mô phỏng **tiền điều kiện** của `CreateJunction` trên Linux (nguồn phải là thư mục thật, đích chưa có) | đường dựng H cũ hỏng đúng kiểu F6 (`WinError 2` giả ở `vang`); đường dựng mới qua, bốn lời gọi đều có nguồn là thư mục thật. Đây không phải phép đo Windows |

## 4. Trần kích thước và thứ tự giảm chi phí §6.1

Đo `git diff --numstat 72800e38…` trên cây làm việc sau từng bước:

| Bước | `launcher_test.py` thêm | Tổng thêm |
|---|---:|---:|
| H cũ | 312 | 368 |
| Sau F6, F2, F5 | 331 | 387 |
| Sau F1 (lõi biên quan sát) | 365 | 421 |
| Sau F3, F4 và phản chứng F1 | 454 | **510**, vượt trần |
| Sau khi áp thứ tự giảm §6.1 | 442 | 498 |
| H mới (commit) | 442 | **498** |

Ở mức 510 tôi dừng thêm mã và áp thứ tự giảm trước khi commit:

1. Loại dựng trùng và dùng chung: một `import mock` cấp khối thay ba import cục bộ; khung audit gắn vào `ExitStack` sẵn có thay khối `try/finally` riêng; lệnh chép `codex_cred.py` và đăng ký ID gộp vào dòng dựng liền kề.
2. Rút khung lặp: `lk` và `nhan_cua` viết gọn lại, hành vi không đổi.
3. Rút chú thích và docstring nhiều dòng thành một dòng.

Không ca, assertion, primitive hay đối chứng nào bị cắt. Trong lúc gộp tôi có nới nhầm kiểm `do_thi_goi` (cho phép tên bộ đọc xuất hiện 2 lần); đã khôi phục nguyên phép `!= 1` trước khi commit, và A.C1 vẫn đỏ ở `do_thi_goi`.

Còn dư 2 dòng. Khối `r1757_*` có dòng dài (tối đa 295 ký tự; tệp nền có dòng tới 1470 ký tự).

## 5. Chưa làm, lệch, giới hạn

### 5.1. Windows chưa đo

Mọi kết quả là Linux. Các điểm sau đúng theo lý thuyết nhưng chưa từng chạy trên Windows, Dispatcher cần đo:

1. **F6.** Đường dựng junction mới dựa trên phép đo của reviewer ma/2 (nguồn phải tồn tại, không là reparse đứt, đích chưa có). `os.rename` một junction đứt và `os.rmdir` thư mục đang là đích của junction chưa được đo.
2. **Danh sách ID Windows** viết tay, chưa đo: `noi_dung` 50, `workspace` 14, `profile` 35, `tinh_moi` 12, `cach_ly` 22, `neo_va_bo_chan` 40.
3. **F1, lưới audit.** Trong khung đọc, mọi sự kiện `open` ngoài F mở-đọc đều bị chặn, kể cả lần mở do import trễ gây ra. Trên Linux không có import nào rơi vào khung (suite xanh). Nếu Windows có import trễ hoặc sự kiện `os.*` / `_winapi.*` hợp lệ trong `Path.resolve`, `is_dir`, các ca `r1757_*` sẽ đỏ với sự kiện thừa. Tôi không thêm ngoại lệ cho import vì đó sẽ là một đường vòng mới.
4. **F1, phản chứng.** `bien-environb` trên Windows đi qua `nt.environ` (không có `os.environb`).
5. **F4.** Tuyến `agy` dùng `agy.exe` là bản sao trình thông dịch, giống cách `tao_claude_gia` làm. Tuyến `codex` có các trường `sandbox_*` trong sổ; trên Linux chúng ổn định qua mọi lượt đo.

### 5.2. Lệch và giới hạn của bản vá

1. **F4 không đếm trực tiếp số spawn probe và số `_phong`** ở các tuyến CLI, vì chúng chạy trong tiến trình con. Hai số này chỉ được so gián tiếp qua sổ (`probe_da_chay`, `probe.spawn`, `ma_thoat`, băm stdout và stderr của con). Tuyến `check` không có sổ nên chỉ so rc và đầu ra.
2. **F4: `resume` và shim (`claude.cmd`, `claude.ps1`, `CLAUDE.EXE`) không nằm trong bảng so NỀN/BẪY.** Chúng chỉ được phủ bằng ca nền chạy trên bản BẪY (`r484_g2_checkpoint_resume…`, `r1335_ma_tran_agent_khai_bao`), với kỳ vọng cố định của chính ca nền.
3. **F4: bản NỀN là "H gỡ khối bộ đọc".** Việc nó trùng byte với B0 được chứng minh bằng `b0eq.py` ngoài test; bản thân test không mang bytes B0.
4. **F4: `log_bam_cay_da_chet` không nằm trong tập biến thiên.** Trường này phụ thuộc hạn chờ; nếu máy quá tải tới mức hết hạn ở một trong hai lượt, tuyến tương ứng sẽ đỏ. Chưa gặp trong hai lượt chạy cả suite và lượt đột biến.
5. **F3: tập đăng ký** được ghi từ bảng hàng của ca trước lượt đọc đầu của từng nhóm, không phải từ một sổ đăng ký tách rời khỏi ca.
6. **F1: audit hook không gỡ được**, nên được cài một lần khi nạp module test và tồn tại suốt tiến trình. Ngoài khung đọc nó chỉ là một phép so rỗng.
7. **F1: nhãn hook rộng hơn chữ đặc tả**: mọi đường dẫn dưới `W/.git/hooks` và `W/.claude` đều mang nhãn hook. `os.open` và `os.write` vẫn bị chặn với mọi đối số như lượt 1.
8. **F2:** `C05b` vẫn tiêm lỗi lúc mở; biến thể lỗi lúc `read()` là ID mới `C05d-read`.
9. **Số mẫu `r1757_*` là 33**, không còn 31: thêm `r1757_F2_read` (bảng `DOT_BIEN`) và `r1757_F3_trao` (bảng harness). Hai mẫu này không thuộc 31 đơn vị thiết kế của §5.
10. Thư mục `io2/out/tmp/` còn log và script tạm; hook của kho chặn `rm -rf` nên tôi không dọn. Trước commit tôi có chạy thử cả suite (469/469, rc 0) và nhóm mẫu `r1757_*` trên cây làm việc; log ở `truoc_commit_*.log`, không dùng làm số chính thức.
