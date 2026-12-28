# Review đặc tả wp2030-eloop r3 — lượt 3

**Kết quả: changes_requested.** Còn một finding P2 thuộc lớp `do-phu-mau`. Lớp này đã xuất hiện lần thứ năm sau kế thừa, chạm điều kiện dừng cứng của ADR-0069 Q4.

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là SHA `983a39acac3297867d2406a326a1489a0ba5f096`.

| Finding | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| f05 | `do-phu-mau` | **VÁ HỜ** | Giết 4/4 đột biến cũ. EIO phủ đủ 123 cặp nơi gọi và đường dẫn. Vẫn còn đột biến sống làm `t20zn` đạt giả. |
| f06 | `chung-cu-tai-hien` | **ĐÃ VÁ THẬT** | Nhật ký khớp số liệu mới. Tái tiêm 16 vị trí của 10 lượt, ELOOP chuyển từ đỏ sang đạt khi bọc, EIO vẫn đỏ. |
| f09 | `giao-dien-bo-bao` | **ĐÃ VÁ THẬT** | Bản ghim giữ thứ tự đọc và đóng. EIO, ELOOP ở lần `next` thứ hai vẫn làm đỏ. EIO khi đóng vẫn thoát ra. |

### Bốn đột biến sống của lượt 2

Thư mục bằng chứng là `/tmp/tmp.W6PfTudoa5`. Các phép đo thực hiện trên bản sao ngoài checkout.

```bash
cd /tmp/tmp.W6PfTudoa5/b
PYTHONPATH=ops python3 -BWignore ../oldsig.py
```

Rc 0. Tiêm lỗi khi mở `scandir` tại `d07`, mắt 25, trên fixture thật.

| Đột biến | Chuỗi lỗi | Bản ghim | Đột biến | `t2030a` |
|---|---|---|---|---|
| Chỉ nhận `d02`, `d39` | ELOOP | 2 lần, đạt | 1 lần, đỏ | GIET |
| `scandir` chỉ gọi lại một lần | ELOOP × 2 | 3 lần, đạt | 2 lần, đỏ | GIET |
| `scandir` bỏ kiểm errno sau lần đầu | ELOOP → EIO | 2 lần, đỏ | 3 lần, đạt giả | GIET |
| `scandir` gọi lại EIO khi sâu hơn 21 mắt | EIO | 1 lần, đỏ | 2 lần, đạt giả | GIET |

Cả bốn ca đích trên bản đột biến đều rc 3, đúng lý do.

### Độ phủ tiêm EIO

```bash
cd /tmp/tmp.W6PfTudoa5/a
PYTHONPATH=ops python3 -B ../measure.py
PYTHONPATH=ops python3 -BWignore ../count.py
```

Cả hai lệnh rc 0.

| Nơi gọi | Đường đủ dài | Đường được tiêm EIO | Số lần gọi đủ dài |
|---|---:|---:|---:|
| `stat` | 31 | 31 | 31 |
| `lstat` | 1 | 1 | 1 |
| `scandir` | 30 | 30 | 30 |
| `is_dir` | 31 | 31 | 31 |
| `next` | 30 | 30 | 60 |
| `close` | 30 | 0 | 30 |

Lỗ hổng cũ về việc lỗi ở đường nông ngăn kiểm đường sâu đã được khắc phục. Tuy nhiên, mỗi đường có hai lần `next`, chỉ lần đầu được tiêm lỗi.

## 2. Finding còn mở

### f05 — P2 — `do-phu-mau`

**Vị trí**

- `ops/specs/wp2030-eloop-r3.md:15,39–41,58–65,106–107,173`
- `ops/specs/wp2030-eloop/ban-va.patch:44–51,80–82,103,123–126,132–140,168–173`

**Vấn đề**

Đặc tả tuyên bố quét hết miền đầu vào và tiêm lỗi đơn vào từng lời gọi đủ dài. Ba điểm còn thiếu cho phép các thay đổi làm mất lỗi thật vượt qua các ca kiểm.

1. `t2030b` gộp nhật ký thành tập `(nơi gọi, đường)` và dùng `so.count(loi_o) == 1`. Lần đọc thứ hai không được tiêm lỗi.
2. `t2030a` tạo `OSError` thiếu `filename`. `t2030b` có `filename` nhưng chỉ tiêm lỗi đơn. Chuỗi lỗi thực tế có `filename` sau một ELOOP chưa được kiểm.
3. `close` bị loại khỏi vòng tiêm lỗi dù đặc tả bảo đảm lỗi đóng được chuyển nguyên tới nơi gọi.

### Phản chứng trên fixture thật

```bash
cd /tmp/tmp.W6PfTudoa5/a
PYTHONPATH=ops PYTHONWARNINGS=ignore python3 -B ../strong.py
```

Rc 0. Nhật ký tại `/tmp/tmp.W6PfTudoa5/strong.log` và `strongmut.log`.

Đột biến thứ nhất biến `OSError` sau khi đã đọc được một mục thành `StopIteration`. Đột biến thứ hai cho phép tiếp tục thử sau ELOOP nếu ngoại lệ tiếp theo có `filename`, bất kể errno.

| Tiêm tại `d07`, mắt 25 | Bản ghim | Đột biến tương ứng |
|---|---|---|
| EIO ở `next` thứ hai | Đỏ | **Đạt giả** |
| ELOOP ở `next` thứ hai | Đỏ | **Đạt giả** |
| `scandir` ELOOP rồi EIO có `filename` | Đỏ | **Đạt giả** |

Bản kết hợp hai đột biến vẫn qua cả năm ca `t2030a`, `t2030b`, `t2030c`, `t20zn`, `t98b`, từng ca rc 0. **Cả 31/31 đột biến ghim vẫn bị giết**, baseline rc 0 và bản đột biến rc 3.

Phản chứng bổ sung trên nền có wp1967-nen:

```bash
cd /tmp/tmp.W6PfTudoa5/b
PYTHONPATH=ops PYTHONWARNINGS=ignore python3 -B ../closing.py
```

Rc 0. Đột biến nuốt `OSError` khi đóng thư mục qua cả năm ca, từng ca rc 0. Tiêm EIO và ELOOP ở `close` đều cho kết quả đạt giả.

Các đường và thứ tự gọi này có thật trong `t20zn`. Bản ghim hiện tại xử lý đúng các trường hợp trên. Finding nằm ở độ phủ nghiệm thu A1/A2 và lời khai quét hết miền. A4 vẫn phát hiện một cây bị sửa khác bản ghim.

### Đột biến tương đương

`extra.py` còn thử chặn gọi lại khi `so_mat > 41`. Đột biến sống qua năm ca nhưng tương đương trên miền Linux của `t20zn`, vì fixture chỉ sinh tối đa 41 mắt. Trên Windows, dấu phân cách đã không khớp mẫu `/l`. Không tính đột biến này là finding.

### Đề nghị sửa theo lớp

- Định danh lần tiêm bằng `(nơi gọi, đường, thứ tự xuất hiện)` và kiểm cả lần đọc kết thúc iterator.
- Kiểm ngoại lệ có và không có `filename`, gồm chuỗi ELOOP rồi lỗi khác.
- Tiêm lỗi đóng, đối chiếu ngoại lệ và số lần đóng trong hai chế độ.
- Thêm đột biến tương ứng, cập nhật kiểm kê và băm bản vá.

Tôi đã thử hai thay đổi đầu trong `strong.py`. Bản ghim vẫn rc 0. Ca `t2030a` bắt lỗi gọi lại EIO có `filename`, ca `t2030b` bắt lỗi đọc thứ hai, cả hai rc 3 đúng lý do.

Đây là hướng sửa cho packet kế nhiệm theo điều kiện dừng bên dưới.

## 3. Vỏ bọc và bảo đảm hành vi

```bash
cd /tmp/tmp.W6PfTudoa5/a
PYTHONPATH=ops python3 -BWignore ../real.py
PYTHONPATH=ops python3 -BWignore ../count.py
```

Rc 0.

| Phép đo | Không bọc | Bản ghim |
|---|---:|---:|
| Fixture thư mục thật của `t2030b` | 461 sự kiện | 461 sự kiện |
| Fixture symlink thật của `t20zn`, hai nhánh | 10.906 sự kiện | 10.922 sự kiện |
| EIO tại `is_dir`, `stat`, `scandir` | Đỏ | Đỏ |
| EIO tại `lstat`, mắt 41 | Đỏ | Đỏ |
| EIO hoặc ELOOP tại `next` thứ hai | Đỏ | Đỏ |
| EIO khi đóng | Ngoại lệ thoát ra | Ngoại lệ thoát ra |
| ELOOP liên tục ở `is_dir` và `stat`, mắt 21 | Đạt | Đạt |

16 sự kiện tăng thêm gồm 8 lần `is_dir` và 8 lần `stat` gọi lại tại mắt 41. Sau khi loại đúng các lần gọi lại này, nhật ký có cùng thứ tự với đối chứng.

`_Muc` chuyển tiếp thuộc tính, `_LuotQuet` đọc trực tiếp iterator và đóng qua `close()`. Không phát hiện thay đổi ngoài các lần gọi lại đã dự kiến trên miền đo.

Mục **Bảo đảm gì và không bảo đảm gì** phản ánh đúng hành vi bản ghim trong các phép đo. Trường hợp TREO sớm khi `is_dir` và `stat` cùng trả ELOOP liên tục là giới hạn có sẵn của điều kiện cũ.

Không mở lại f09.

## 4. Ca kiểm, đột biến và bằng chứng tái hiện

### Ca nhắm đích

```bash
bash /tmp/tmp.W6PfTudoa5/cases.sh
```

Script chạy từng ca bằng `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên đầy đủ>` trên các cây tạm đã dựng. Rc 0.

| Môi trường | Kết quả |
|---|---|
| Nền mốc, Python 3.13 | `t2030a/b/c`, `t20zn`, `t98b` đều rc 0 |
| Nền mốc, Python 3.11 và 3.12 | Ba ca mới đều rc 0 |
| Nền wp1967-nen, Python 3.13 | Năm ca trên và `t1967_nen_chay_mot_lan_va_van_chan_giet` đều rc 0 |

### Đột biến ghim

```bash
cd /tmp/tmp.W6PfTudoa5/a
PYTHONPATH=ops python3 -B ../mut.py
```

Rc 0. Dùng `chay_mot_dot_bien` và `chay_con` của chính repository.

| Nhóm | Ca đích | GIET |
|---|---|---:|
| E1–E23 | `t2030a` | 23/23 |
| E24–E25 | `t2030b` | 2/2 |
| E26–E31 | `t2030c` | 6/6 |
| **Tổng** | | **31/31** |

Mỗi baseline rc 0, mỗi bản đột biến rc 3. Tên và ca đích khớp bảng A2.

Nhật ký tại `/tmp/tmp.W6PfTudoa5/mut.log`.

### f06 và nhật ký tải

```bash
cd /tmp/tmp.W6PfTudoa5/a
PYTHONPATH=ops python3 -BWignore ../replay.py
```

Rc 0.

| Nhật ký | Lượt | Đạt | Đỏ | ELOOP trực tiếp | Chỉ mất errno | Mount tối thiểu |
|---|---:|---:|---:|---:|---:|---:|
| `ban-moc.log` | 10 | 0 | 10 | 6 | 4 | 191 |
| `ban-thu.log` | 30 | 30 | 0 | 0 | 0 | 315 |

Khớp `spec:156`, gồm số tối thiểu 315 của bản thử mới.

Tái tiêm 16 vị trí lỗi từ 10 lượt trên fixture thật:

| Lỗi giả lập | Không bọc | Có bọc |
|---|---|---|
| ELOOP | 10 đỏ | 10 đạt |
| EIO | 10 đỏ | 10 đỏ |

ELOOP tại các vị trí đã mất errno là giả thuyết thử cơ chế. Không suy ngược được errno lịch sử của chúng.

Không chạy mount hay umount.

## 5. Bản vá, cây và băm

### Preflight

| Thuộc tính | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Reviewed SHA | `3a0cb11f53e1cb8dbf454b77853f0dd28c7f0575` |
| Reviewed tree | `6636d7343c988dc20fde4f866f1fdd14cb10ea21` |
| Checkout | Detached HEAD |
| Revision / generation | 3 / 1 |
| Review Class | `sensitive`, khớp classifier |
| Effective write set dự kiến | `ops/ci_duong_nhanh_test.py` |
| Provider / surface / transport | `openai_codex / codex_cli / machine` |
| Môi trường | Linux `6.18.44-fc-v5796`, Python 3.13.18 |
| Sandbox quan sát | `workspace-write`, review thực hiện chỉ đọc trên checkout |

Đầu và cuối lượt cùng HEAD/tree, diff và index sạch, không có tệp untracked hoặc ignored được `git ls-files` liệt kê. Thư mục `.codex/` rỗng do môi trường quản lý xuất hiện trong `status --ignored=matching`.

### Băm xác minh trực tiếp

| Hiện vật | SHA-256 |
|---|---|
| Đặc tả r1 | `e24ff92ee5c75362620f6f8f50ac2458f67d53f0b127ef9757a181fd5280023c` |
| Đặc tả r2 | `ab009d197c7b641527d9f0f0ee0303f6ceb9d1bb8069dcf684a2f863de010346` |
| Đặc tả r3 | `a1bf89701a201fd765825057b38a2e7407e4eab30be7778fc976c972f1266431` |
| Bản vá ghim | `535fe5620ad66796c6cd059320901012ce55b54f837af2060c9f442e4e25cd72` |
| Bản thử wp1967-nen | `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6` |

Blob test nền `d751f36c61216426ba343baaf21da5db761273a4` và blob chốt `c3e7944c742825350f338f79325ef394dbf07bc5` khớp.

### Hai nền

Dựng bằng `git apply --3way --index` trên worktree tạm, đối chiếu độc lập bằng `git read-tree`, `git apply --cached --3way`, `git write-tree`.

```bash
bash /tmp/tmp.W6PfTudoa5/check.sh
```

Rc 0 trong môi trường đo.

| Nền | Tree nền | Tree kỳ vọng sau vá |
|---|---|---|
| B | `af3831771687cbb7052bb5ba072be18c96d5d9e1` | `df58b518203f2e793f98d7d5279a4f99ad2e680c` |
| B + wp1967-nen | `f4f55aa57a1c877320d36ba9d4357a1544e801af` | `59900f08d10a870d72cd5a09737baa34fcda4343` |

Trên cả hai nền:

- Áp vá rc 0, không có mục unmerged.
- Hai cách dựng cho cùng tree OID.
- Đúng một tệp, `+225/-1`, dưới trần 6 tệp và 450 dòng thêm.
- `git diff --check` rc 0.
- Ruff F sạch, rc 0.
- `doctrine-scan` rc 0, sạch 21 tệp.
- Băm dòng đổi đúng `17a99600dd16f74bda824745d077dedb7aa1a1bb04bd8d3739d820b2c6844661`.

### Kiểm kê

| Cây | Ca | Đột biến |
|---|---:|---:|
| B | 147 | 680 |
| B + bản ghim | 150 | 711 |
| B + wp1967-nen | 148 | 688 |
| B + wp1967-nen + bản ghim | 151 | 719 |

Cả hai nền thêm đúng 3 ca và 31 đột biến. Tên ca và tập ca đích của các đột biến cũ được giữ nguyên.

`ca38/k.kq` có đúng 150 tên ca của bản thử, mỗi tên một lần, toàn bộ rc 0. Đây là bằng chứng do người soạn cung cấp đã được kiểm tra.

### Kết quả tái dùng và giới hạn xác minh

Tái dùng kết quả lượt 2 cho các phần không đổi:

- 104 lượt nguyên nhân, 69 dòng `os.walk`, 60 dòng `os.stat`, 69 dòng mất errno, 54 lượt có mất errno, miền 21–40 mắt.
- Tám ca symlink khác, mỗi ca sáu lượt.
- Lịch sử hai OID ADR-0053 và ADR-0055, quyết định tách packet trước.
- Giới hạn xác minh backport nhân Linux và nguyên nhân lần đỏ CI gốc.

Không có object `6a066a7` và `effaa1a5977b129f1f0cbee458026e3a634e77f3` trong clone. Chưa xác minh độc lập quan hệ giữa hai object đó và hiện vật được cấp. Không gọi mạng.

## 6. BẢNG LỚP

Nguồn kế thừa là ba verdict `wp2030-do-lai`. Nguồn của packet hiện hành là lượt 1 `b8c93693fefa69a7bd3391fe0d19978790b52a6e`, lượt 2 và lượt 3 ghi trên.

| class_slug | Finding / biểu hiện | Sau lượt 2 | Sau lượt 3 | Mức mở | Cách kiểm đóng lớp |
|---|---|---:|---:|---|---|
| `do-phu-mau` | f05, đọc tiếp, chuỗi ngoại lệ có filename, đóng | 4 | **5** | **P2** | Tiêm từng lần gọi, kiểm dữ liệu ngoại lệ và giết các đột biến mới |
| `chung-cu-tai-hien` | f06 | 3 | 3 | Đóng | Nhật ký mới, tái tiêm 16 vị trí, kiểm cây |
| `giao-dien-bo-bao` | f09 | 3 | 3 | Đóng | Đối chiếu thứ tự, đọc tiếp, đóng và ngoại lệ |
| `bat-bien-treo` | f03 | 2 | 2 | Đóng | TREO sớm và ELOOP kép giữ kết quả cũ |

Năm lớp từng xuất hiện một lần ở packet cũ vẫn đóng, gồm `ghep-ban-va`, `mat-errno`, `dem-lan-do`, `dong-nhat-cay`, `dinh-danh-packet`.

Một lớp mở, ba biểu hiện, một finding P2. Không có P0, P1 hoặc P3 mở.

## 7. ADR-0069 và điều kiện dừng

### Kế thừa và sổ xét lại

```bash
python3 -B /tmp/tmp.W6PfTudoa5/history.py
```

Rc 0. Đếm trực tiếp từ các JSON verdict cho thấy packet cũ có số lần xuất hiện 3, 3, 2, 2 tương ứng với bốn lớp kế thừa. Quy đổi thành hai lần mỗi lớp theo Q3 là đúng.

`so4.md` có đủ 12 khóa, đúng packet, revision 2, SHA, băm đặc tả, kiểu nháy kép và chuỗi neo `lop=do-phu-mau loai=dac_ta luot=2`. Thời điểm khai trong sổ sau verdict lượt 2.

Không xác minh được `created_at`, `updated_at` và tình trạng bác sổ trên GitHub trong phạm vi ngoại tuyến.

### Hội tụ

| Chuyển tiếp | Lớp mở đầu kỳ | Lớp đóng thật | Tỷ lệ |
|---|---:|---:|---:|
| Lượt 1 → 2 | 3 | 2 | 66,67% |
| Lượt 2 → 3 | 1 | 0 | **0%** |

Chưa có hai chuyển tiếp liên tiếp dưới 50%. Tuy nhiên, `do-phu-mau` đã đạt lần xuất hiện thứ năm.

**Dừng cứng theo ADR-0069 Q4 mục 3.** Áp Q3 mục 2, dừng packet cũ và tách phần còn lại sang packet kế nhiệm. Không dùng sổ xét lại để tiếp tục, không mở revision 4 theo đường thu hẹp.

### Windows theo ADR-0060 M3

1. Packet thay đổi ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`. Bản vá còn thêm `sys.platform` và `os.sep`.

**Chốt `required` tại bước 2.** Dừng phân loại ở đây.

`full_mutant_audit` cũng `required` theo M9 vì thay đổi tệp Python dưới `ops/`.

## 8. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Preflight, băm, hai nền áp vá, cây kỳ vọng, kiểm kê, Ruff F, doctrine-scan, các ca nhắm đích, 31/31 đột biến ghim, bốn phản chứng cũ, đối chứng f06 và f09 |
| `failed` | f05 với ba biểu hiện làm đạt giả trên miền đầu vào thực |
| `skipped` | Không có phép đo đã chạy nào được tính đạt từ trạng thái skipped |
| `not_run` | Full suite, toàn bộ 711 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE và nghiệm thu trên T có lease |

## 9. Bản ghi verdict_lop.v1

Đã xuất và đọc lại JSON tại:

`/tmp/tmp.W6PfTudoa5/dac_ta-3.json`

SHA-256 `782c0615a5f2e893903124bf0a78d67823a692f84d39dc840714c5a94a9420f2`.

JSON giữ đúng tập `doi_chieu` của lượt liền trước theo Q5, gồm f05. f06 và f09 đã đóng ở lượt 2 được đối chiếu bổ sung trong báo cáo này.

Không sửa checkout, không commit, không ghi GitHub.

KET_LUAN: changes_requested
