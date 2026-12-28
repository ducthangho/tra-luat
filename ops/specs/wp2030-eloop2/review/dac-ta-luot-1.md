# Review đặc tả `wp2030-eloop2` r1 — lượt 1

**Kết quả `changes_requested`.** Còn một finding P2 thuộc lớp `do-phu-mau`, với ba biểu hiện. Bản vá ghim xử lý đúng các phản chứng đã thử, nhưng bộ ca nghiệm thu vẫn bỏ lọt thay đổi vi phạm những điều đặc tả hứa kiểm.

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt đầu của packet kế nhiệm nên `doi_chieu` trong JSON là `[]`.

Đối chiếu riêng verdict `wp2030-eloop` lượt 3, SHA `3a0cb11f53e1cb8dbf454b77853f0dd28c7f0575`.

| Finding | class_slug | Phân loại | Bằng chứng |
|---|---|---|---|
| f05 | `do-phu-mau` | **VÁ HỜ** | Đã bắt đủ ba đột biến cũ. Ba đột biến mới cùng lớp vẫn sống, trong đó hai đột biến làm `t20zn` đạt giả. |

### Chạy lại phản chứng cũ

Thư mục bằng chứng `/tmp/wp2030-review.BYarOr`.

```bash
cd /tmp/wp2030-review.BYarOr/b
PYTHONPATH=ops python3 -BWignore ../old.py
```

Rc 0. Tiêm lỗi trên fixture thật tại `d07`, mắt 25.

| Điểm tiêm | Bản ghim | Đột biến | Ca mới |
|---|---|---|---|
| `next` thứ hai, EIO | Đỏ | Đạt giả | GIẾT |
| `next` thứ hai, ELOOP | Đỏ | Đạt giả | GIẾT |
| Mở `scandir`, ELOOP rồi EIO có `filename` | Đỏ, 2 lần gọi | Đạt giả, 3 lần gọi | GIẾT |
| `close`, EIO | Ngoại lệ thoát ra | Đạt giả | GIẾT |
| `close`, ELOOP | Ngoại lệ thoát ra | Đạt giả | GIẾT |

E26, E27, E28 đều bị `t2030a` giết với rc 3 đúng lý do.

### Đồng nhất đoạn vá

```bash
python3 -B /tmp/wp2030-review.BYarOr/data.py
```

Rc 0. So byte hai bản vá, khối chứa `goi_lai_khi_eloop_oan`, `_Muc`, `_LuotQuet`, `boc_os` dài 2.265 byte và đoạn dùng trong `t20zn` kèm ngữ cảnh dài 633 byte đều giống nhau.

Tái dùng kết quả hành vi lượt 3 cho phần này, gồm thứ tự đọc và đóng, 16 lời gọi thêm tại mắt 41, hành vi TREO sớm và giới hạn khi `is_dir` cùng `stat` đều gặp ELOOP liên tục. Các phản chứng cũ bên trên được chạy lại độc lập.

## 2. Finding còn mở

### f05 — P2 — `do-phu-mau`

**Vị trí**

- `ops/specs/wp2030-eloop2-r1.md:57–67,71–80,115–119`
- `ops/specs/wp2030-eloop2/ban-va.patch:29–30,44–45,72–73,132–140,174–177,212–241`

Bốn điều hứa bao quát đúng những thuộc tính quan trọng của yêu cầu chủ kho. Tuy nhiên, cách quan sát kết quả trong ba ca chưa đủ phân biệt hành vi đúng và sai.

### Bằng chứng tự đo

```bash
cd /tmp/wp2030-review.BYarOr/b
PYTHONPATH=ops python3 -BWignore ../extra.py
PYTHONPATH=ops python3 -BWignore ../permission.py
```

Cả hai lệnh rc 0. Nhật ký chạy đột biến tại `../extra2.log`.

| Đột biến bổ sung | t2030a | t2030b | t2030c | t20zn | t98b |
|---|---:|---:|---:|---:|---:|
| `ret` | 0 | 0 | 0 | 0 | 0 |
| `close` | 0 | 0 | 0 | 0 | 0 |
| `recheck` | 0 | 0 | 0 | 0 | 0 |
| `upper` | 0 | 0 | 0 | 0 | 0 |

Các số là mã thoát thật, chạy qua `chay_con` của repository. Lần thử ban đầu trên bản sao tối thiểu thiếu nội dung `t82` gặp rc 4 đã được loại khỏi kết quả và chạy lại đúng harness.

**Biểu hiện 1 — Trả về ngoại lệ thay vì ném ngoại lệ**

Đột biến `ret` sửa `_Muc.is_dir` để bắt `PermissionError` rồi `return e`.

`t2030a` đưa cả giá trị trả về lẫn ngoại lệ bắt được vào cùng biến `duoc`, sau đó chỉ so identity. Vì vậy trả về chính đối tượng đáng lẽ phải ném vẫn đạt. `t2030b` không tiêm `PermissionError`.

Tiêm EACCES một lần tại `is_dir`, `d07`, mắt 25, trên fixture thật:

| Bản | Kết quả |
|---|---|
| Ghim | Đỏ, có dòng `DirEntry.is_dir (la)` |
| Đột biến | **Đạt giả** |

Đối tượng ngoại lệ trả về có giá trị chân lý đúng, khiến `os.walk` tiếp tục coi mục đó là thư mục.

Vi phạm điều hứa 1 ngay trên lưới errno đã khai.

**Biểu hiện 2 — Làm mất `filename` của lỗi đóng**

Đột biến `close` bắt `OSError` khi đóng, đặt `e.filename = None`, rồi ném lại chính đối tượng ấy.

`t2030a` vẫn thấy đúng identity. `t2030b` so `repr(e)`, trong khi `repr(OSError)` ở môi trường đo không chứa `filename`.

Tiêm EIO tại `close` trên fixture thật:

| Bản | Ngoại lệ thoát ra |
|---|---|
| Ghim | `OSError`, errno 5, có đường đầy đủ |
| Đột biến | `OSError`, errno 5, `filename=None` |

Vi phạm điều hứa 2 về lỗi nguyên vẹn và điều hứa 3 về kết quả ngoại lệ.

**Biểu hiện 3 — Chạy lại cả chốt khi gặp đúng dòng lỗi thật**

Đột biến `recheck` gọi lại chốt nếu kết quả chứa `ELOOP/40] tai os.walk`.

`t2030c` dùng dòng giả `KHONG DO DUOC: OSError[ELOOP/40]: '/x'`. Dòng này thiếu nơi gọi của lỗi thật, nên không kích hoạt đột biến.

Tiêm năm ELOOP liên tiếp tại lần mở `scandir`, `d07`, mắt 25:

| Bản | Số lần mở tại điểm tiêm | Kết quả |
|---|---:|---|
| Ghim | 5 | Đỏ |
| Đột biến | 6 | **Đạt giả** |

Đây là một điểm lỗi duy nhất. Đột biến thay kết quả sai của lượt chốt đầu bằng kết quả lượt sau, vi phạm điều hứa 4 và mục tiêu dòng 59, 65.

**Đột biến tương đương**

`upper` ngừng gọi lại khi số mắt vượt 41. Đột biến sống nhưng nằm ngoài miền đã hứa và tương đương trên fixture Linux hiện tại. Không tính thêm finding.

### Đề nghị sửa theo lớp

Sửa ngay các phép quan sát trong ba ca của `ops/ci_duong_nhanh_test.py`, giữ nguyên phần xử lý ELOOP đã ghim.

1. `t2030a` phân biệt tường minh trả về và ném. So thêm `errno`, `filename` với dữ liệu kỳ vọng độc lập, tránh chỉ so với đối tượng có thể đã bị sửa tại chỗ.
2. `t2030b` đối chiếu ngoại lệ bằng kiểu, `args`, `errno`, `filename`, `filename2` thay cho `repr`.
3. `t2030c` dùng mẫu dòng lỗi đúng định dạng chốt thật, bao gồm `os.walk`, `os.stat` và dạng mất errno của `is_dir`. Giữ kiểm số lần gọi ở từng nhánh.
4. Thêm đột biến tương ứng vào A2, cập nhật kiểm kê, băm và cây kỳ vọng.

Tôi đã thử hướng sửa trên bản sao tạm:

```bash
cd /tmp/wp2030-review.BYarOr/b
PYTHONPATH=ops python3 -BWignore ../fix.py
```

Rc 0.

| Phép thử | Kết quả sau sửa thử |
|---|---|
| Ba ca trên bản ghim | 3/3 rc 0 |
| `ret` tại `t2030a` | GIẾT, rc 3 |
| `close` tại `t2030a` | GIẾT, rc 3 |
| `close` tại `t2030b` | GIẾT, rc 3 |
| `recheck` tại `t2030c` | GIẾT, rc 3 |

Rủi ro khi sửa là ràng buộc quá chặt vào cách hệ điều hành trình bày ngoại lệ hoặc chuỗi thông báo. Nên so các trường dữ liệu có nghĩa và dùng mẫu lấy từ hành vi thật của chốt.

A4 vẫn chặn cây khác bản ghim. Finding này thuộc độ phủ A1/A2 và tính chính xác của lời hứa nghiệm thu.

## 3. Kiểm bốn điều hứa và đột biến

| Điều hứa | Kết quả |
|---|---|
| 1. Bốn nơi được gọi lại | Chưa đạt, bỏ lọt `ret` |
| 2. Đọc và đóng đúng một lần, lỗi nguyên vẹn | Chưa đạt, bỏ lọt `close` |
| 3. Chuỗi lời gọi và kết quả của chốt thật | Đã tiêm đủ vị trí, còn thiếu dữ liệu ngoại lệ |
| 4. Mỗi nhánh gọi chốt một lần, giữ điều kiện | Chưa đạt, bỏ lọt `recheck` |

Phần loại trừ đường trên 41 mắt, lỗi nhiều vị trí và ngoại lệ ngoài `OSError` không che khuất ba phản chứng trên. Các phản chứng đều nằm trong phạm vi cần kiểm.

### Đo độ phủ

```bash
cd /tmp/wp2030-review.BYarOr/b
PYTHONPATH=ops python3 -B ../bcount.py
```

Rc 0. Nhật ký đối chứng có 461 vị trí.

| Nơi gọi | Vị trí |
|---|---:|
| `stat` | 78 |
| `lstat` | 1 |
| `scandir` | 76 |
| `is_dir` | 77 |
| `next` | 153 |
| `close` | 76 |

Đã xác nhận đủ 1.383 lượt tiêm có bọc, gồm ba chuỗi lỗi tại từng vị trí.

Lưới `t2030a` có 129 errno khác ELOOP trên máy đo, tổng cộng 1.127.376 ô theo cấu trúc bản vá.

### Ca nhắm đích và 34 đột biến ghim

```bash
cd /tmp/wp2030-review.BYarOr/b
PYTHONPATH=ops python3 -B ../mut.py
```

Rc 0. Nhật ký `../mut.log`.

| Phép đo | Kết quả |
|---|---|
| Python 3.13, `t2030a/b/c`, `t20zn`, `t98b` | 5/5 rc 0 |
| Python 3.11 và 3.12, ba ca mới | 6/6 rc 0 |
| E1–E23, E25–E28 | 27/27 GIẾT tại `t2030a` |
| E24 | 1/1 GIẾT tại `t2030b` |
| E29–E34 | 6/6 GIẾT tại `t2030c` |

Tổng **34/34 GIẾT**, từng bản đột biến rc 3, tên và ca đích khớp A2. Baseline từng ca đích rc 0.

## 4. Bản vá, cây và bằng chứng định lượng

### Preflight

| Thuộc tính | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Reviewed SHA | `639bdde5929191070d50080ffeaef40c3a79ecb0` |
| Reviewed tree | `1ebd607088fae257cd9fcf2704bcbd7cef976481` |
| Checkout | Detached HEAD, sạch |
| Revision / generation | 1 / 1 |
| Review Class | `sensitive`, khớp classifier |
| Effective write set dự kiến | `ops/ci_duong_nhanh_test.py` |
| Provider / surface / transport | `openai_codex / codex_cli / machine` theo `run.json` |
| Model | GPT-6 theo danh tính phiên, chưa có biên nhận đo model/effort hoàn tất |
| Môi trường | Linux `6.18.44-fc-v5796`, Python 3.13.18 |

Đầu và cuối lượt cùng HEAD/tree. Diff và index sạch. `.codex/` là thư mục rỗng bị bỏ qua. Mọi cây thử nằm ngoài checkout.

### Băm xác minh

| Hiện vật | SHA-256 |
|---|---|
| Đặc tả r1 | `1da4f7641fe5ac1455507640efa126927afd6b14fe3afff8b752f3e0987b474d` |
| Bản vá ghim | `f31114f4cc16e08d95663f90d85f6bdad8acf87a2eeab567c4d5bdb4a0d4fa0b` |
| Dòng đổi | `4de5567606b75e7d70a25e1cb4ae1a37a54268b258e0d1f7941a5008a8484509` |

```bash
bash /tmp/wp2030-review.BYarOr/check.sh
```

Rc 0. Dựng worktree từ bản sao bare cục bộ, đối chiếu thêm bằng index tạm độc lập.

| Nền | Tree kỳ vọng sau vá |
|---|---|
| `f9b3c4846e1c22e6e4a209c28be8b9bc397676a3` | `f1584cc4cc0e7a849cc2f40c529e0e292c9389de` |
| `2856e874792548aa388e255fc1ac7dc3dfac2d86` | `59eb8f9e4aad277a1ab0a9b37e60158a3ef3bfff` |

Trên cả hai nền:

- `git apply --3way --index` rc 0, không có mục unmerged.
- Hai cách dựng cho cùng tree OID.
- Một tệp, `+263/-1`, dưới trần kích thước.
- `git diff --check` rc 0.
- Ruff F sạch, rc 0.
- `doctrine-scan` rc 0, sạch 21 tệp.
- Băm dòng đổi khớp.

Blob test tại B là `f6cdcdd0d30ecb6c1db6e440f4ef3995088cc265`, blob chốt là `c3e7944c742825350f338f79325ef394dbf07bc5`, đúng đặc tả.

### Kiểm kê và dữ liệu đo

```bash
PYTHONPATH=/tmp/wp2030-review.BYarOr/b/ops \
  python3 -B /tmp/wp2030-review.BYarOr/count.py
python3 -B /tmp/wp2030-review.BYarOr/data.py
```

Cả hai rc 0.

| Chỉ số | Kết quả |
|---|---|
| B | 148 ca, 688 đột biến |
| B cộng bản vá | 151 ca, 722 đột biến |
| Ca cũ và đích đột biến cũ bị mất | 0 |
| `ca.txt` | 151 tên khớp, đủ 151 rc 0 |
| `ban-moc.log` | 10/10 đỏ, 8 lượt ELOOP trực tiếp, 2 lượt chỉ mất errno, tối thiểu 181 mount |
| `ban-thu.log` | 30/30 đạt, tối thiểu 321 mount |
| 104 tệp `o.mnt*` | 104 đỏ, 69 dòng `os.walk`, 60 `os.stat`, 69 mất errno |
| Lượt có mất errno | 54/104 |
| Miền đường lỗi | 21–40 mắt |
| Tám ca symlink khác | Mỗi ca có sáu tệp đầu ra rỗng |

Nhật ký `phu38.txt` của người soạn có 34 dòng giết đột biến, cùng đối chứng và `next_lai` sống. Đây là bằng chứng lịch sử được đọc lại. Tôi không chạy lại toàn bộ tập bổ sung đó.

Nguồn nhân Linux cục bộ cho thấy v7.4 có thêm thao tác đặt lại `total_link_count` so với v7.3. Chưa xác minh backport Ubuntu hay nguyên nhân trực tiếp của lần đỏ CI gốc.

Không chạy mount hoặc umount.

## 5. ADR-0069 và bảng lớp

### Tách packet và kế thừa

Đếm độc lập sáu JSON verdict của hai packet trước cho kết quả khớp đặc tả.

| class_slug | `wp2030-do-lai` | `wp2030-eloop` sau kế thừa | Kế thừa vào packet mới | Sau lượt này |
|---|---:|---:|---:|---:|
| `do-phu-mau` | 3 | 5 | 2 | **3** |
| `chung-cu-tai-hien` | 3 | 3 | 2 | 2 |
| `giao-dien-bo-bao` | 2 | 3 | 2 | 2 |
| `bat-bien-treo` | 2 | 2 | 2 | 2 |

`so5.md` có đủ 12 khóa, loại `khac`, đúng packet cũ, revision 3, SHA và băm đặc tả. Nội dung tách phù hợp Q4 mục 3 và Q3 mục 2. Không xác minh metadata comment trực tuyến.

Ba dòng khai trần đúng dạng. Hai OID ADR-0053 và ADR-0055 đều qua kiểm tra tồn tại tệp, chưa tồn tại ở cha thứ nhất và thuộc lịch sử first-parent của `origin/master` cục bộ, clone không shallow. Không fetch theo chỉ thị ngoại tuyến.

### BẢNG LỚP

Nguồn lượt này là SHA `639bdde5929191070d50080ffeaef40c3a79ecb0`, đối chiếu lượt 3 packet cũ tại SHA `3a0cb11f53e1cb8dbf454b77853f0dd28c7f0575`.

| class_slug | Finding / biểu hiện | Mức mở | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|
| `do-phu-mau` | f05 — trả về ngoại lệ, mất `filename`, chạy lại chốt | **P2** | Phân biệt kênh trả về và ném, so trường ngoại lệ, dùng dòng lỗi thật. Giết cả ba biến thể mới cùng 34 đột biến ghim |
| `chung-cu-tai-hien` | f06 | Đóng | Đối chiếu số liệu nhật ký và cây |
| `giao-dien-bo-bao` | f09 | Đóng | So byte, tái tiêm lỗi đọc và đóng |
| `bat-bien-treo` | f03 | Đóng | Giữ nguyên điều kiện TREO và giới hạn đã khai |

Năm lớp xuất hiện một lần trước đây vẫn đóng, gồm `ghep-ban-va`, `mat-errno`, `dem-lan-do`, `dong-nhat-cay`, `dinh-danh-packet`.

**Một lớp mở, một finding P2, ba biểu hiện.** Không có P0, P1 hoặc P3 mở.

`do-phu-mau` đã đạt lần xuất hiện thứ ba sau kế thừa. Theo ADR-0069 Q4, phiên điều phối phải dừng vá để xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` mới neo đúng lượt:

```text
lop=do-phu-mau loai=dac_ta luot=1
```

Chưa chạm ngưỡng dừng cứng. Chưa có chuyển tiếp cùng packet để tính tỷ lệ hội tụ.

### Windows theo ADR-0060 M3

1. Packet thay đổi ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`, bản vá còn thêm dòng chứa `sys.platform`.

**Chốt `required` tại bước 2.** Dừng phân loại tại đây.

`full_mutant_audit` cũng `required` theo M9 vì thay đổi tệp Python dưới `ops/`.

## 6. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Preflight, băm, hai nền, cây kỳ vọng, kiểm kê, Ruff F, doctrine-scan, năm ca nhắm đích, ba phiên bản Python, 34/34 đột biến ghim, phản chứng cũ, kiểm JSON |
| `failed` | f05, ba đột biến sống vi phạm lời hứa nghiệm thu |
| `skipped` | Không có phép đo skipped nào được tính đạt |
| `not_run` | Full suite, trọn 722 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE, nghiệm thu trên T có lease |

## 7. Bản ghi `verdict_lop.v1`

Đã xuất tại:

`/tmp/wp2030-review.BYarOr/dac_ta-1.json`

SHA-256 `87db5b4b07d6002cec1caeb338fa0998b83f5be203b3a8557589f07bbd8b9e47`.

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  /tmp/wp2030-review.BYarOr/dac_ta-1.json
```

Rc 0, `kiem-verdict HỢP LỆ`. JSON giữ `doi_chieu: []` và một lớp mở đúng Q5.

Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
