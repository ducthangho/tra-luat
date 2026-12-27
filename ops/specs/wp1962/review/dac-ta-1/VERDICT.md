verdict: changes_requested
reviewed_sha: 8a4d75498785644e008f6b8147f0d234f6e386e0
spec_sha256: 4f80dea9b0f22d4c775fbc3847f6172d1ba58381da2bef14f42ba4bfd4cccfce

Kiểm đầu vào: HEAD và SHA-256 của tệp làm việc lẫn blob đặc tả đều khớp. Tree của commit đặc tả: `798186a9460a1d55fa5bdb9628ef419e336c67e4`. Reviewer độc lập Codex, họ GPT, `openai_codex / codex_cli / machine`, Linux, offline.

## Ghi nhận đang đo

- Bản vá trùng SHA-256 khai báo. Đối chiếu `0e9f65e6a87284ac9de017c5c3ac0bdd79be08a1..e6134e57f8754e7a8284a126374d631fe6bbb521` cho duy nhất `ops/don_rac_test.py`, +107/-9. Đây là cặp tái dựng dùng để review, chưa phải B/T được cấp lease.
- M3 phân loại `required` ở bước 2. Nhật ký ASUS 87/88 là số đo sớm, chưa đủ bằng chứng M3(a).

## Kết luận tạm trước bộ đầy đủ

`changes_requested`. Hai lớp cần sửa ở mức chặn đang được kiểm bằng phản chứng cục bộ: G3 chỉ chốt lần đầu của `Kho.chay`, còn `z01` đi thẳng tới Git của máy; A3 chưa quy định bằng chứng ghép cặp B/T và quyết định trên ca đỏ của tệp thuộc write set theo M3.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| phan-giai-lenh-gia | F01 | mở | P2 |
| khong-do-duoc-qua-luot-day-du | F02 | mở | P2 |
| mat-tin-hieu-m14-truoc-bien-nhan | F03 | mở | P2 |
| bang-chung-windows-ghep-cap | F04 | mở | P2 |
| nhan-dang-loi-windows-m14 | F05 | mở | P2 |
| mo-ta-dau-ra-chi-ca | F06 | mở | P3 |
| pham-vi-nhom-14-ca | F07 | mở | P3 |

Lượt đầu, chưa có lớp từ lượt trước. Có 0 P0, 0 P1, 5 P2 và 2 P3 mở.

## FINDING

### F01 · P2 · phan-giai-lenh-gia

**G2/G3.** `Kho.chay` ở `ops/don_rac_test.py:254–280` xác nhận một lần qua `self.da_chot`, dù tạo lại môi trường từng lượt. Probe ở dòng 183–189 bỏ mã thoát của cả lệnh được hỏi lẫn tiến trình probe và không truyền `cwd=self.t` như lần gọi công cụ. `x20` chỉ canh trường hợp lần đầu nhận lệnh lạ/mất một thành phần. Trong bản sao rời, chạy `k.chay("nhanh")` thành công, bỏ `k.bin/gh` rồi gọi lại. Canary ở PATH ghi `api -X GET repos/o/r`, `da_chot=True`, công cụ đã chạy và trả 3. Đối chứng khác in đúng `gh gia` khi được hỏi rồi trả 17. Chốt vẫn nhận và công cụ đã gọi tiếp `gh api`. Hậu quả là lệnh ngoài fixture có thể nhận đối số API, gồm lời gọi ghi ở các đường `--ap-dung`, nếu chốt đã cũ hoặc đầu ra tự khai khớp. Phản chứng dùng canary chỉ ghi và thoát, không gọi GitHub.

Quét cả lớp: mọi lần chạy CLI chính hoặc CLI tiêm lỗi `chen` đi qua `Kho.chay`. `d58e` chỉ gọi hàm thuần và không sinh tiến trình. `z01` gắn `m.gh` giả nhưng giữ `that = m.git`; vết Linux đếm 1.549 lời gọi `git` trần ở đường này, đã có ở B và chạy trong fixture cục bộ. G2/G3 khai chốt chung nhưng không bao tuyến này. `g` và các stub cố ý gọi Git đã chọn qua `GIT_THAT` cho fixture cục bộ. `l02` giả `python3` của workflow; `l03` chạy PowerShell ở chế độ in. `c22` gọi riêng cổng `kiem-dong-wp`, có `_git_do(["git", ...])` để đọc kho fixture; không chạy `don_rac.py`, không mở đường ghi GitHub ở ca này. Việc phân giải executable native và lỗi khởi động Python trên Windows **KHÔNG ĐO ĐƯỢC** ở lượt này.

**Vá theo lớp.** Buộc đường chạy công cụ chỉ gọi stub đã định danh bằng đường dẫn tuyệt đối, ở mọi nền, và báo lỗi nếu stub thiếu. Xác minh trong chính tiến trình sắp gọi `main`, kể cả `chen`; probe có thể dùng `check=True` và trả mã lỗi con. Với `z01`, gắn Git thật theo đường dẫn đã ghim và cùng bộ `ENV_GIT` và đường dẫn fixture như `g`. Giữ `x20` và thêm ca làm mất stub giữa hai lần gọi, ở cả hai tên lệnh, kiểm không có đối số nghiệp vụ tới canary.

```python
if argv[0] in ("gh", "git"):
    stub = bin_gia / argv[0]
    if not stub.is_file():
        raise RuntimeError(f"thiếu lệnh giả: {stub}")
    argv = [sys.executable, "-B", str(stub), *argv[1:]]
```

### F02 · P2 · khong-do-duoc-qua-luot-day-du

**G5/G6/A2.** `main` lọc rc 5 trước khi rẽ giữa `--chi-ca` và lượt đầy đủ. Nhờ vậy chế độ đầy đủ cũng có thể in `TONG: DAT` và rc 0 trong khi một ca chưa đo. Mẫu CI hiện hành chấp nhận số ca dương với tử bằng mẫu và không cấm dòng `KHONG DO DUOC`. Chạy `probes.py mau-so` với ca m12b thật được tiêm 1314, một ca xanh và bộ đột biến rút gọn. Đầu ra là `[KHONG DO DUOC:m12b_…]`, `CA: 1/1 dat`, `TONG: DAT`, `main rc 0 CI regex True`. Đây là phép đo nhánh chấm điểm trên Linux, chưa phải ca bỏ qua thật ở CI. A2 đếm đúng 88/88 và A3 cấm skip nên hai cách đối chiếu bằng tay đã bác mẫu này. `--mot-ca` vẫn trả rc 5; bộ phân hạng đột biến không coi rc 5 là `GIET`. `x21` hiện chỉ canh `--chi-ca`.

**Vá theo lớp.** Tách điểm số “chạy các ca có thể đo” của `--chi-ca` khỏi kết quả đầy đủ. Giữ mọi ID trong lượt đầy đủ, đánh trượt lượt đó nếu có ca chưa đo, thêm tự kiểm cho rc 5 và cho mẫu CI trên đầu ra có skip.

```python
day_du = not argv
if not day_du:
    kq = [x for x in kq if x[0] != 5]
dat = sum(rc == 0 for rc, _ in kq)
```

### F03 · P2 · mat-tin-hieu-m14-truoc-bien-nhan

**G7.** Dời chốt rc 0 xuống sau khôi phục là hợp lý khi có biên nhận. Nếu công cụ đã chạy rồi dừng có chẩn đoán và không ghi biên nhận, `d=None` qua `chay_may` đi thẳng vào `k.muc(...)[0]`. Một trạng thái mà B bắt bằng chốt nay bị hạ thành lỗi vô can. Tiêm `raise Dung(4, "mo phong: loi go truoc khi ghi bien nhan")` ở đầu `lenh_may` qua `DON_RAC_MA`. B trả 3, `DO:m14…:rc=4 mong 0: DỪNG [4]: …`. T trả 4, `HONG:m14…:TypeError: 'NoneType' object is not subscriptable`. Phân hạng sẽ đổi từ `GIET` thành `TIN_DUNG_GIA`. Danh sách 39 đột biến đã đăng ký có đích m1*/k03 vẫn bị giết đủ. Các vế đạt của B vẫn có trong T: trạng thái `da_lam`, thư mục biến mất, có bản sao lưu, khôi phục khớp từng byte và đủ bốn mục manifest, rc 0. `m16` giữ nguyên kiểm xóa t1, byte gói sao lưu và trạng thái giữ t2; thay duy nhất dữ liệu đầu vào bằng byte chuẩn.

**Vá theo lớp.** Xác nhận có đúng mục cho thư mục trong biên nhận trước khi đọc bản sao. Giữ lỗi rc và stderr từ đường cũ đối với lượt không có biên nhận. Lỗi tiến trình sập vẫn để ở nhánh phát hiện traceback của `Kho.chay`.

```python
rc, d, loi = chay_may(k, goc, ap=True, rc_mong=None)
if d is None:
    bang(rc == 0, f"rc={rc} mong 0: {loi[-300:]}")
    bang(False, "don_rac.py không ghi biên nhận")
muc = k.muc(d, "thu_muc", str(c))
bang(len(muc) == 1, f"biên nhận thiếu hoặc lặp mục {c}: {muc}")
```

### F04 · P2 · bang-chung-windows-ghep-cap

**A3 và ADR-0060 M3.** A3 hiện chỉ đòi lượt ứng viên. Tái hiện thiếu bằng chứng bằng cách đọc bản ghi ASUS dòng 4–15: `HEAD=0e9f65e6…` là commit có blob bộ kiểm **B**; trường `test=34e77fa3…` là nội dung đã áp bản vá. Bản ghi chỉ có số cộng, một ca đỏ, rc của bộ phóng và hai số đo bản trung gian, thiếu log nền chạy ghép cặp và danh sách ID/kết quả từng lượt. Một lượt T chạy đúng 87/88 có thể đạt A3 hiện tại mà hồ sơ Windows vẫn dừng ở M3(a). Thiếu toàn bộ chứng cứ B khiến không thể xét tập đỏ M3(b), rồi quyết định ca đỏ `m14` thuộc tệp write set theo M3(c). Không có biên nhận miễn/duyệt neo H ở dữ liệu của lượt này. Ngoại lệ M3(a.1) dành riêng #1748.

**Vá theo lớp.** Ghi rõ A3 là phép nghiệm thu hành vi ứng viên riêng, ghi `m14=failed` và nói `--chi-ca` dự kiến trả 1, `--mot-ca m14…` dự kiến trả 3. Đối với cổng Windows, lưu hai lượt cùng lệnh/máy, commit/tree, danh sách ID, mã thoát và đầu ra gốc cho từng ca. Áp M3(a), (b), (c) theo thứ tự. Khi nền hỏng setup, giữ trạng thái Windows chưa xanh và dùng đường quyết định/miễn có thẩm quyền đúng neo H trước merge. Kiểm CI Windows và `full_mutant_audit` từng phần theo phạm vi hiện hành.

### F05 · P2 · nhan-dang-loi-windows-m14

**A3 có thể nhận một lỗi xóa khác.** Chữ ở phần phân loại hứa chỉ chấp nhận lỗi đã biết trên tệp chỉ đọc trong `.git/objects`. Vị từ A3 chỉ so rc 4 từ công cụ và chuỗi `[WinError 5]` trong `ghi_chu`. Trong bản sao, thay duy nhất lời gọi `shutil.rmtree(p)` ở nhánh clone bằng `raise PermissionError("[WinError 5] Access is denied: moi.txt")`. Ca vẫn xác minh sao lưu, trả 3 với đúng dòng `DO:m14…:sao lưu đủ nhưng không gỡ được, rc=4`. Ghép với 87 hàng xanh mô phỏng, vị từ A3 nhận mẫu này như lỗi đã biết. Đối chứng 88/88 hoặc lỗi WinError 32 đều đỏ đúng. Hậu quả là lỗi khác ở tệp người dùng trong thư mục clone có thể bị quy về #1997/#2039, rồi kết luận nghiệm thu đạt. Đây là mô phỏng Linux, chưa xác định các nguyên nhân WinError 5 ở máy thật.

**Vá theo lớp.** Buộc bằng chứng ngoại lệ đã biết mang đủ ID, trạng thái `loi`, rc 4, WinError 5, đường dẫn nằm trong `c1/.git/objects` và chứng cứ thuộc tính chỉ đọc của tệp gây lỗi. Nếu chẩn đoán không đủ để xác định nguyên nhân, giữ A3 đỏ để điều tra. Thêm đối chứng cùng WinError với đường dẫn ngoài `.git/objects`.

### F06 · P3 · mo-ta-dau-ra-chi-ca

**G6.** “Chỉ in dòng `CA:`” nói quá. Trước tổng, `--chi-ca` cũng in `[DO:…]`, `[HONG:…]` hoặc `[KHONG DO DUOC:…]`. Khối tổng chỉ có `CA:` và không có `TONG`. A3 nên nói rõ `--mot-ca` trả dòng chẩn đoán không có cặp ngoặc vuông ngoài cùng. Kết quả x21 và mô phỏng A3 đo đúng khác biệt này.

### F07 · P3 · pham-vi-nhom-14-ca

**“Đây là chỗ 14 ca dừng”** là phạm vi ảnh chụp #1962 ngày 26-12, không phải tổng ca của B hiện xét. B hiện có thêm `m12c` đến `m12l` cũng đi qua `dung_may`/`lam_cu`. Mô phỏng `os.utime(..., follow_symlinks=False)` không được hỗ trợ cho 24/24 ID thuộc nhóm thử. Ghi rõ bảng 14 ca là đoàn hệ lịch sử của Issue. Lượt này không có nhật ký Windows theo ID của mười ca bổ sung.

## BẢNG SĂN

Lệnh chạy từ sandbox. Các script tái hiện và log gốc ở `.review1962/`. Các lệnh Python đo thử dùng `TMPDIR=.review1962/tmp` theo đường dẫn tuyệt đối. PATH có canary `gh` chỉ ghi đối số và trả 127 khi stub fixture không dùng được. Không gọi dịch vụ GitHub. Git thật chỉ chạy cục bộ trên kho bản sao/fixture.

| Hướng | Lệnh | Đầu ra thực |
|---|---|---|
| Neo đặc tả, bản vá, blob | `git -C cay-kho rev-parse HEAD`, `sha256sum cay-kho/ops/specs/wp1962-r1.md cay-kho/ops/specs/wp1962/noi-dung-r1.patch`, `git -C cay-T ls-tree HEAD ops/don_rac_test.py ops/don_rac.py` | `8a4d7549…`, `4f80dea9…`, `e6b8f5a2…`, `100644 blob 34e77fa3…`, `100644 blob b168b3fa…` |
| A1, so toàn bộ cây | `bash .review1962/a1.sh` | `A1 DAT 5646ce411b5e7c4a83c01af42a3f670378c8ca88`; sai nội dung `A1 DO` (tree `8235d81d…`); sai mode `A1 DO` (tree `cde4feb6…`). Cả ba rc 0 |
| G3, chốt sau lần đầu và mã thoát probe | `python3 -B .review1962/probes.py chot` | `second run probe_cached True rc 3 receipt False`; canary `api -X GET repos/o/r`; `probe rc 17 probe stdout gh gia accepted True tool rc 3` |
| G2/G3, các đường gọi ngoài `Kho.chay` | `python3 -B .review1962/probes.py duong-chay` | `d58e… rc 0 raw_cmd 0`; `z01… rc 0 raw_cmd 1549`, đầu tiên Git `init` trong fixture; `c22… rc 0 raw_cmd 0` trong tiến trình cha; `x20… rc 0`, canary ghi `--ban-gia` |
| G2, hook Python cha và con | `python3 -B .review1962/site.py` | `first 0 'gh gia\\ngit gia\\n' ''`; `nested 0 'gh gia\\ngit gia\\n' ''`. Linux nạp hook theo cùng PYTHONPATH, chưa đo CreateProcess trên Windows |
| G1, giờ tệp và symlink | `python3 -B .review1962/probes.py gio` | `supports True target 100.0 mtime link 200.0`; `supports False target 100.0 RuntimeError` |
| G1, đối chiếu tập ca của B hiện tại | `python3 -B .review1962/b-gio.py` | `B selected 24 red 24 follow_symlinks 24`; `T selected 24 red 0 follow_symlinks 0` khi chỉ mô phỏng thiếu hỗ trợ follow_symlinks |
| G5/G6, mẫu số và mẫu CI | `python3 -B .review1962/probes.py mau-so` | `[KHONG DO DUOC:m12b_…]`, `CA: 1/1 dat`, `TONG: DAT`, `main rc 0 CI regex True` |
| A2, ba đột biến tay | `python3 -B .review1962/manual.py` | Bỏ chốt: `rc=3 DO:x20…:gh la: không dừng: ''`; bỏ lọc rc 5: `rc=3 DO:x21…:1314 … CA: 1/2 dat`; nhận mọi lỗi: `rc=3 DO:x21…:5 … CA: 1/1 dat` |
| G7, mọi đột biến nhắm vào m1*/k03 | `python3 -B .review1962/target.py .review1962/thu <i>`, i từ 0 đến 3 | `COVER 39`; `TARGET 0 10/10`, `1 10/10`, `2 10/10`, `3 9/9`. Bộ lọc dùng trường **ca đích**, hàm `chay_dot_bien` của bộ kiểm gọi `--mot-ca` với `DON_RAC_MA` |
| G7, m14 dừng trước biên nhận | `DON_RAC_MA=<bản sao tiêm Dung(4)> python3 -B <B hoặc T>/ops/don_rac_test.py --mot-ca m14_sao_luu_phuc_hoi_du` | B `DO:…rc=4 mong 0`, rc 3; T `HONG:…TypeError: 'NoneType' object is not subscriptable`, rc 4 |
| A3, đối chứng chẩn đoán m14 | `python3 -B .review1962/a3.py` | `clean case rc 0 A3 DO`; `expected-model case rc 3 A3 DAT`; `other-rc4 case rc 3 A3 DO`; `same-winerror-other-path case rc 3 A3 DAT`. Dòng m14 là output thật từ T; 87 ca còn lại là đầu vào mô hình chấm |
| M3 và lớp packet | `python3 -B .review1962/probes.py phan-loai`; `_tinh_lop_tu_write_set(["ops/don_rac_test.py"])` | `classifier Windows required`, `B 86 204 7`, `T 88 204 7`, `sensitive` |

A1 dùng nguyên khối shell của đặc tả với bốn đối số thay cho chỗ trống. Khối `env -i` bỏ `TMPDIR`, nên PATH của riêng phép đo chọn một wrapper `mktemp -p` để thư mục thử vẫn nằm trong sandbox. Không thay điều kiện A1 hay các lệnh Git. Điều kiện A1 kiểm tree đầy đủ, nên phát hiện tệp ngoài phạm vi và mode khác; clone và hai commit âm đều ở bản sao. Thử thêm B với blob đúng và mode 100755: `git apply --cached` từ chối patch với cảnh báo `has type 100755, expected 100644`. Đây là lỗi tiền điều kiện, không tạo được cây kỳ vọng.

## BẢNG ĐO

Môi trường reviewer: Linux 6.18.44-fc-v5796 x86_64, Python 3.13.18, Git 2.43.0. Cặp review thử là nền `0e9f65e6a87284ac9de017c5c3ac0bdd79be08a1` (tree `e46822dad546d6cbd7a7bea1e5a6cf06471aa08e`) và cây đã áp bản vá `e6134e57f8754e7a8284a126374d631fe6bbb521` (tree `5646ce411b5e7c4a83c01af42a3f670378c8ca88`). Các phép chạy lấy checkout detach của cây thử đúng OID, ngoài hai kho chỉ đọc.

| Mục | Kết quả |
|---|---|
| Bản vá và write set | 1 tệp `ops/don_rac_test.py` +107/-9; mode 100644; blob công cụ không đổi |
| A1 | Đạt đối chứng dương và hai đối chứng âm; tree T đúng |
| A2 · nhắm đích, đột biến tay | 39/39 bị giết đúng lý do; 3/3 phản chứng tay trả rc 3 đúng ID |
| A2 · lint và whitespace | `python3 -m ruff --version` → 0.17.8, khớp ba chỗ ghim CI. `python3 -m ruff check --no-cache --select F .review1962/thu/ops/don_rac_test.py` → `All checks passed!`, rc 0. `git diff --check 0e9f65e6… e6134e57…` → không có dòng, rc 0 |
| A2 · bộ đầy đủ chia bốn mảnh | **88/88 ca, 204/204 đột biến chính, 7/7 tự kiểm phân hạng**. Lệnh `python3 -B manh.py .review1962/thu <i> 4` chạy bốn mảnh song song. Mảnh 0–3 đều rc 0, mỗi mảnh 22/22 ca, 51/51 đột biến. Tự kiểm lần lượt 2/2, 2/2, 2/2, 1/1. Không có dòng HONG. Chấm theo các số trong dòng XONG, vì `manh.py` không trả lỗi theo số ca đỏ |
| G6 · chạy nguyên chế độ chỉ-ca trên Linux | `python3 -B .review1962/thu/ops/don_rac_test.py --chi-ca` → `CA: 88/88 dat`, rc 0, không có `TONG` |
| A2 · selftest, CI PR, CI master và audit trên T chính thức | KHÔNG CHẠY `scripts/tl.py --selftest` theo chỉ thị. CI, connector, audit từ runner và T theo lease KHÔNG ĐO ĐƯỢC offline |
| A3 · nhật ký nguyên mẫu ASUS | Đọc được 87/88, 1 ca đỏ `m14`, không có báo cáo skip trong bản rút gọn. Log chưa đủ để kiểm từng ID hoặc phân loại `passed` theo M3 |
| A3 · mô phỏng | Nhận lỗi mẫu, bác 88/88, bác WinError 32, lọt WinError 5 ngoài đường dẫn đã biết (F05) |

### Đối chiếu G1–G7

| Mục | Đối chiếu |
|---|---|
| G1 | `dat_gio` ở hai vòng duyệt dùng `follow_symlinks=False` khi nền hỗ trợ. Fallback tệp thường cập nhật, symlink đã tồn tại ném lỗi và đích giữ nguyên trong phép thử. Khoảng giữa `is_symlink()` và `utime()` có thể đổi đường dẫn; đua thay tệp hoặc cấu hình reparse point native **KHÔNG ĐO ĐƯỢC**. Phép đo giữ đường dẫn fixture ổn định |
| G2 | `sitecustomize` đổi chính xác tên trần dạng list/tuple; stub Git Windows dùng `subprocess.run` đồng bộ. Linux đi PATH theo B. Mô phỏng hook qua hai cấp Python xanh; ngoại lệ đối với `z01` ở F01 |
| G3 | Môi trường biến được tạo trước probe; `cwd` và thời gian sống của chốt khác lúc công cụ chạy. Ca x20 có đối chứng cho hai tên trong lần gọi đầu. Các đường vượt chốt và lệnh ra ngoài lấy từ F01 |
| G4 | `main` trên nt khi `utf8_mode=0` chạy lại với `PYTHONUTF8=1`; `Kho.chay` bỏ biến này trên nt trước khi tạo tiến trình con. Các đường chạy cùng tiến trình theo chế độ bộ kiểm. Nhật ký cp1258 là chứng cứ do người chạy cung cấp; ACP, locale và respawn native **KHÔNG ĐO ĐƯỢC** trực tiếp |
| G5 | Chỉ bắt OSError lúc `symlink_to`. 1314 → rc 5, có lý do; 5 → lỗi. Trừ mẫu số đúng ở `--chi-ca`; lượt đầy đủ thiếu chốt F02 |
| G6 | `--chi-ca` trở về trước vòng đột biến, không có `TONG` và mẫu CI yêu cầu có `TONG`. Dòng chẩn đoán vẫn được in (F06); thay đổi ở chế độ mặc định có skip thuộc F02 |
| G7 | m16 so byte trước/sau và giữ nguyên các điều kiện xóa/giữ. m14 giữ mọi điều kiện đạt của B, cho phép xem chất lượng sao lưu trước khi kết luận lỗi gỡ. Đường dừng trước biên nhận suy giảm ở F03 |

### Đối chiếu 14 ca lịch sử

| Ca của #1962 | Nhật ký ASUS và bằng chứng review |
|---|---|
| `m12`, `m12b`, `m13`, `m13b–m13f`, `m14b`, `m14c`, `m16b`, `k03` (12) | Đúng danh sách Issue. Hai bản trung gian cuối với 86 ca ghi 84/86 trước sửa m16; log cuối chỉ nêu m14 đỏ. Trạng thái từng ID được suy từ bản tổng, không có biên nhận ID độc lập. Mô phỏng giới hạn utime cho 12 ca này đều vào được phép đo |
| `m16` (1) | Log trung gian nêu “gói thiếu dữ liệu”. Đọc byte đích khớp `b"quy\n"` ở T; mẫu tar Linux và đột biến `thuong_khong_goi` xác nhận ca vẫn bắt lỗi sao lưu |
| `m14` (1) | Log cuối nêu `[WinError 5]` ở `.git/objects/00/…`, có đường dẫn sao lưu. Mã ở clone chạy sao lưu, kiểm lại, rồi mới `shutil.rmtree` và ghi `loi` nếu ném OSError. Luồng phù hợp D8 của ADR-0070 và mục 1 trong #1997. Cách tách sửa công cụ có lý khi giữ ca đỏ; #2039 và việc triển khai bộ bọc trên cả hai máy chỉ có lời khai/hiện vật `boc.py`, không xác minh quyền giao hay trạng thái máy offline |

## CHỐT WINDOWS

1. **M3(1):** Diff một tệp mã thử ở `ops/`, không thuộc làn lưu trữ M8.
2. **M3(2):** `required`. Có dòng mới chứa `os.name`, `subprocess`; đặc tả cũng khai `windows: required`. Classifier trả `required`. Dừng phân loại tại đây.
3. **M3(a):** **Chưa xanh.** ASUS Windows `10.0.26300.0`, Python `3.13.1`, Git `2.55.0.windows.5`, locale `cp1258`. Log nguyên mẫu khớp hai blob, mốc 07:34:51Z–07:52:58Z và `CA 87/88 giay=1077`. `HEAD` là nền, ứng viên chưa có neo commit/tree trong log. Dòng đỏ bị trích đuôi và `rc=0` là của bộ phóng. Thiếu hai lượt B/T cùng lệnh và từng ID. #1962 đã ghi lỗi setup trên nền cũ; mô phỏng Linux cũng cho cùng dạng lỗi ở B hiện tại. Những phép đo này không thay lượt B native.
4. **M3(b):** Chưa xét được quan hệ tập ID đỏ từ hai lượt hợp lệ. Log ghi `m14` đỏ và A3 cũng yêu cầu giữ đỏ ở mức ca.
5. **M3(c):** `m14` nằm trong `ops/don_rac_test.py` thuộc write set. Quyết định hoặc miễn của chủ kho phải neo ứng viên chính thức. Việc chuyển sửa runtime sang #1997/#2039 không thay quyết định này. Windows local trên T, quyền tạo symlink 1314 thực, lỗi xóa native và Windows CI **KHÔNG ĐO ĐƯỢC** trong lượt này.

## GHI NHẬN

- Phạm vi lớp `sensitive` khớp bộ phân loại của lease. Đo +107/-9, 1 tệp: dưới cả giới hạn 6 tệp/450 dòng thêm của ADR-0053 lẫn ngưỡng cũ 3/300; không cần `nang_tran`. Dòng khai ADR-0053/0055 có đúng OID. Cả hai hiện trên first-parent `origin/master` cục bộ, `cat-file -e` rc 0 ở commit land và rc 128 ở cha thứ nhất. Offline nên không xác nhận ref vừa fetch. Có dòng khai ADR-0069, áp Q2–Q4: 5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi Codex review đặc tả mỗi revision và 3 revision đã review theo đường thường; ngưỡng thấp hơn thắng. Lượt đang xét là đặc tả r1/lượt 1, không có lớp lặp; không xác nhận bộ đếm từ xa.
- Quyền thu hẹp theo bản sao: chỉ bộ kiểm, không sửa code lịch hay cổng, phù hợp khai không chạm E4/E5 theo write set. Với F01 còn mở, chưa chứng minh cô lập khi chạy. Nguồn #1962 lưu lời giao việc; không có phép đo plan #1506, comment đánh dấu băm hay lease thật. QĐ2 ADR-0067 chỉ cho tự đóng băng khi nằm trong hướng Mission đã được duyệt và đủ các điều kiện; đặc tả đã chọn đường xin duyệt băm. `NGUOI_CO_THAM_QUYEN = ("ducthangho",)` là chốt cấp lease hiện hành đọc được. Giữ mốc duyệt/miễn neo H của ADR-0060 M7 và M3. Không có thẩm quyền để bỏ qua một cổng ở lượt này.
- Nợ ở B ngoài các lời khai sửa: phép thử `c22` dùng Git trần trong subprocess cổng D5, trên fixture cục bộ và không đi qua `don_rac.py`; `g` dùng Git thật để dựng fixture. Ghi riêng các phụ thuộc Bash, PowerShell và actionlint như phạm vi ghi trong đặc tả. `boc.py` có nhánh đổi tên trước và gỡ chỉ đọc khi xóa; bản sao này không phải bằng chứng hai tác vụ Windows hiện đang nạp nó.
- Không sửa hai checkout nguồn; không gọi GitHub, không push ref ra ngoài. Các `git push` nội bộ trong test fixture đi tới bare repo tạm trong sandbox. Reviewer không chạy selftest theo chỉ thị.

Bản ghi `dac_ta-1.json` qua bộ kiểm `kiem-verdict`.

KET_LUAN: changes_requested
