## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `b8c93693fefa69a7bd3391fe0d19978790b52a6e`. Tôi đã chạy lại phản chứng trên bản sao tạm của r2.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| f05 | `do-phu-mau` | **VÁ HỜ** | 4/5 đột biến cũ bị giết. Đột biến chỉ gọi lại dưới `d02` hoặc `d39` vẫn sống và làm `t20zn` đỏ khi tiêm ELOOP dưới `d07`. |
| f06 | `chung-cu-tai-hien` | **ĐÃ VÁ THẬT** | Nhật ký khớp số liệu. Tiêm lại 16 vị trí lỗi của 10 lượt, ELOOP chuyển từ đỏ sang đạt khi bọc, EIO vẫn đỏ cả hai chế độ. |
| f09 | `giao-dien-bo-bao` | **ĐÃ VÁ THẬT** | EIO và ELOOP khi đọc tiếp iterator đều làm đỏ, mở và đóng đúng một lần. Thứ tự quan sát giống đối chứng. |

## 1. Kết quả review

**Yêu cầu sửa r2. Còn 1 finding P2 thuộc 1 lớp, với 4 biểu hiện đã đo.**

| Thuộc tính | Kết quả |
|---|---|
| Packet | `wp2030-eloop`, Issue #2030 |
| Revision / generation | 2 / 1 |
| Reviewed SHA | `983a39acac3297867d2406a326a1489a0ba5f096` |
| Tree | `15a4d10a9dad2ce86d6aa01a133d6689385f1483` |
| SHA-256 đặc tả | `ab009d197c7b641527d9f0f0ee0303f6ceb9d1bb8069dcf684a2f863de010346` |
| Base | `2856e874792548aa388e255fc1ac7dc3dfac2d86` |
| Write set | `ops/ci_duong_nhanh_test.py` |
| Review Class | `sensitive`, khớp classifier |
| Provider / surface / transport | `openai_codex / codex_cli / machine` |
| Model family | GPT-6 |
| Môi trường | Linux `6.18.44-fc-v5796`, Python 3.13.18 |

Thư mục bằng chứng là `/tmp/tmp.Vc551DyXIQ`.

Quy ước đường dẫn trong báo cáo:

- `spec` là `ops/specs/wp2030-eloop-r2.md`.
- `patch` là `ops/specs/wp2030-eloop/ban-va.patch`.

## 2. Finding còn mở

### f05 — P2 — `do-phu-mau`

**Vị trí:** `spec:15,57–60,104–107,167`, `patch:82–100,151–177,233`.

A1 chưa kiểm được toàn bộ hành vi đã hứa. Lưới kiểm quyết định gọi lại chỉ gọi với `noi="stat"` và hai tên thư mục `d02`, `d39`. Ca tích hợp cũng chỉ dùng hai tên này.

Ngoài ra, `t2030b` tiêm lỗi đồng thời vào các đường đủ dài mà chốt đi tới. Khi lỗi làm chốt dừng duyệt một nhánh, các đường sâu hơn không được kiểm. Điều kiện `bang(da, ...)` chỉ xác nhận đã tiêm ít nhất một lỗi.

#### Phản chứng lượt 1

```bash
cd /tmp/tmp.Vc551DyXIQ/a
PYTHONPATH=ops python3 -BWignore ../old.py
```

Rc 0.

| Đột biến cũ | Ca đích | Kết quả |
|---|---|---|
| `is_dir` dùng đường cha | `t2030b` | GIET |
| Gọi chốt thêm lần nữa, bỏ kết quả sau | `t2030c` | GIET |
| `lstat` bỏ thành phần cuối | `t2030b` | GIET |
| Chấp nhận nhiều TREO | `t2030c` | GIET |
| Chỉ gọi lại dưới `d02` hoặc `d39` | `t2030a/b/c` | **SONG_SOT** |

Đột biến cuối vẫn làm sai hành vi trên fixture thật.

#### Đột biến bổ sung và tác động thực tế

```bash
cd /tmp/tmp.Vc551DyXIQ/a
PYTHONPATH=ops python3 -BWignore ../more.py
PYTHONPATH=ops python3 -BWignore ../deep.py
```

Rc 0 cho chương trình đo. Tiêm lỗi tại lần mở `scandir` dưới `d07`, mắt 25.

| Đột biến | Chuỗi lỗi | Bản ghim | Đột biến |
|---|---|---|---|
| Chỉ nhận `d02`, `d39` | ELOOP | 2 lần, đạt | 1 lần, đỏ |
| `scandir` chỉ được gọi lại một lần | ELOOP × 2 | 3 lần, đạt | 2 lần, đỏ |
| `scandir` bỏ kiểm errno sau lần đầu | ELOOP → EIO | 2 lần, đỏ | 3 lần, **đạt giả** |
| `scandir` gọi lại EIO khi sâu hơn 21 mắt | EIO | 1 lần, đỏ | 2 lần, **đạt giả** |

Cả bốn đột biến đều qua `t2030a`, `t2030b`, `t2030c`, `t20zn` và `t98b`, từng ca rc 0.

Hai đột biến cuối che EIO thật, vi phạm trực tiếp mục tiêu tại `spec:15,57,64`.

#### Độ phủ tiêm lỗi thực tế

```bash
cd /tmp/tmp.Vc551DyXIQ/a
PYTHONPATH=ops python3 -BWignore ../measure.py
```

Rc 0. Đếm tập đường đủ dài từ nhật ký chạy không lỗi, rồi đối chiếu tập đường thực sự được tiêm EIO.

| Nơi gọi | Đường đủ dài | Đường được tiêm EIO |
|---|---:|---:|
| `stat` | 31 | 2 |
| `lstat` | 1 | 1 |
| `scandir` | 30 | 2 |
| `is_dir` | 31 | 2 |
| `next` | 30 | 2 |

Vì vậy lời khai tiêm một lần vào **mỗi đường dài hơn 20 mắt** tại `spec:106` không đúng với phép đo.

**Đề nghị sửa**

1. Kiểm hàm quyết định trên cả bốn giá trị `noi`, với miền tên thư mục thực tế của fixture, gồm hai đầu chuỗi.
2. Dùng nhật ký đối chứng để lập tập đường cần tiêm. Tách lần chạy khi lỗi tại tiền tố ngăn tiếp cận đường sâu hơn.
3. Kiểm số lần gọi và ngoại lệ cho chuỗi ELOOP lặp, ELOOP rồi EIO, cùng EIO đơn tại từng nơi gọi.
4. Bổ sung đột biến tương ứng, cập nhật kiểm kê, băm và bản vá ghim.

Các sửa đổi này nằm trong write set hiện hành. Tôi chưa sửa bản vá.

**Độ tin cậy cao.** Phản chứng đã chạy trên ca thật và có đối chứng với bản ghim.

## 3. Vỏ bọc và phạm vi bảo đảm

### f09 — Vòng đời iterator

`old.py` tiêm lỗi ở lần đọc tiếp sau khi đã nhận một mục, dưới `d02`, mắt 25.

| Lỗi | Không bọc | Có bọc |
|---|---|---|
| EIO | Đỏ, mở một lần | Đỏ, mở một lần |
| ELOOP | Đỏ, mở một lần | Đỏ, mở một lần |

Cả bốn phép đo đều có thứ tự:

```text
open → next → is_dir → next → error → close
```

`measure.py` còn xác nhận khi không lỗi, nhật ký có bọc và không bọc bằng nhau.

| Thao tác | Số lần mỗi chế độ |
|---|---:|
| `next` | 153 |
| `stat` | 78 |
| `is_dir` | 77 |
| `scandir` | 76 |
| `close` | 76 |
| `lstat` | 1 |

Tiêm EIO lúc đóng thư mục làm ngoại lệ thoát ra ở cả hai chế độ, mỗi chế độ đóng đúng một lần.

### Bảo đảm của bản ghim

| Lỗi tiêm trên fixture thật | Không bọc | Bản ghim |
|---|---|---|
| EIO tại `is_dir`, mắt 21 | Đỏ | Đỏ |
| EIO tại `stat`, mắt 21 | Đỏ | Đỏ |
| EIO tại `scandir`, mắt 21 | Đỏ | Đỏ |
| EIO tại `lstat`, mắt 41 | Đỏ | Đỏ |
| ELOOP liên tục tại `is_dir` và `stat`, mắt 21 | Đạt | Đạt |
| ELOOP thật tại mắt 41 | Đạt | Đạt |

Trong hai hàng cuối, `is_dir` và `stat` được gọi một lần khi không bọc, năm lần khi bọc.

Không phát hiện bản ghim che lỗi thật trong các phép đo trên. Mục *Bảo đảm gì và không bảo đảm gì* tại `spec:62–69` phù hợp với hành vi đã đo. Giới hạn nhận TREO sớm vẫn tồn tại như lời khai.

## 4. f06 và bằng chứng tái hiện

### Nhật ký được cấp

```bash
python3 -B /tmp/tmp.Vc551DyXIQ/data.py
```

Rc 0. Tôi phân loại theo trường errno gắn với nơi gọi.

| Nhật ký | Lượt | Đạt | Đỏ | Có ELOOP trực tiếp | Chỉ mất errno | Mount tối thiểu |
|---|---:|---:|---:|---:|---:|---:|
| `ban-moc.log` | 10 | 0 | 10 | 6 | 4 | 191 |
| `ban-thu.log` | 30 | 30 | 0 | 0 | 0 | 314 |

Khớp `spec:150`.

### Đối chứng độc lập

Tôi lấy 16 vị trí lỗi từ 10 lượt của `ban-moc.log`, tiêm lại trên fixture thật, đồng thời đặt thư mục tạm có chứa chuỗi `OSError[ELOOP/40]` trong tên.

```bash
cd /tmp/tmp.Vc551DyXIQ/a
TMPDIR="/tmp/tmp.Vc551DyXIQ/OSError[ELOOP/40]" \
PYTHONPATH=ops python3 -BWignore ../replay.py \
  /tmp/claude-0/s/152083527211/scratchpad/rvma30/ops/specs/wp2030-eloop/do/ban-moc.log
```

Rc 0.

| Lỗi giả lập | Không bọc | Có bọc | Vị trí đã tiêm mỗi chế độ |
|---|---|---|---:|
| ELOOP | 10 đỏ | 10 đạt | 16 |
| EIO | 10 đỏ | 10 đỏ | 16 |

Với các dòng đã mất errno, ELOOP là giả thuyết được tiêm để kiểm cơ chế. Không thể suy ngược errno lịch sử từ những dòng ấy.

Tôi cũng tái hiện trường hợp thư mục tạm có một symlink trong tiền tố. `t20zn` rc 3, xuất hiện hai TREO ở mắt 40. Đây là giới hạn fixture đã biết, cần dùng tiền tố sạch khi đo.

**Kết luận f06:** Việc bỏ tải mount khỏi nghiệm thu không làm mất yêu cầu hành vi của chủ kho. Có bằng chứng độc lập về tác động của lỗi, nhật ký có đủ dữ liệu và A4 khóa nội dung bản vá. Phần thiếu độ phủ quyết định gọi lại được giữ thành f05. Tôi không tính riêng việc bỏ tiêu chí là bằng chứng đóng lớp.

## 5. Bản vá, cây và băm

### Định danh

| Hiện vật | Kết quả |
|---|---|
| Đặc tả r1 | `e24ff92ee5c75362620f6f8f50ac2458f67d53f0b127ef9757a181fd5280023c` |
| Bản vá r2 | `f0aa8b36429154efae3a20892402ee404a6c34da92c73f79a067f93862c2dcb9` |
| Bản thử wp1967-nen | `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6` |
| Blob test nền | `d751f36c61216426ba343baaf21da5db761273a4` |
| Blob chốt nền | `c3e7944c742825350f338f79325ef394dbf07bc5` |

Các băm trên khớp đặc tả.

### Đồng nhất cây

```bash
bash /tmp/tmp.Vc551DyXIQ/tree.sh
```

Rc 0. Dựng bằng worktree và bằng index tạm độc lập.

| Nền | Tree nền | Tree sau vá |
|---|---|---|
| B | `af3831771687cbb7052bb5ba072be18c96d5d9e1` | `1e0b096988893e627a0450bdd4e18034eac2573f` |
| B + wp1967-nen | `f4f55aa57a1c877320d36ba9d4357a1544e801af` | `e1485c26885fed617ebe4428fc15b2a152ab95b8` |

Trên cả hai nền:

- `git apply --3way --index` rc 0.
- `git ls-files -u` rỗng.
- Hai phép dựng cho cùng tree OID.
- Một tệp thay đổi, `+222/-1`.
- `git diff --check` rc 0.
- Ruff F tệp đích rc 0.
- `doctrine-scan` rc 0, sạch 21 tệp.
- Băm dòng đổi đều là `4317af74f155b1050121529ee082044f2955f7413dd94653c3a391ddae20d027`.

Kích thước nằm dưới trần ADR-0053.

Không có object `6a066a7` và `effaa1a5977b129f1f0cbee458026e3a634e77f3` trong clone. Chưa xác minh độc lập quan hệ giữa hai object này và các hiện vật được khai.

### Kiểm kê

| Cây | Ca | Đột biến |
|---|---:|---:|
| B | 147 | 680 |
| B + bản ghim | 150 | 706 |
| B + wp1967-nen | 148 | 688 |
| B + wp1967-nen + bản ghim | 151 | 714 |

Cả hai nền đều tăng đúng 3 ca và 26 đột biến. Tên và tập ca đích của các đột biến cũ được giữ nguyên.

`data.py` xác nhận `ca36/k.kq` có đúng 150 tên ca của bản thử, mỗi tên một lần, toàn bộ rc 0. Đây là kiểm tra dữ liệu được cấp.

### Kết quả tái dùng từ lượt 1

Các phần không đổi được tái dùng gồm:

- 104 lượt nguyên nhân với 69 dòng `os.walk`, 60 dòng `os.stat`, 69 dòng mất errno, 54 lượt có mất errno và miền 21–40 mắt.
- Tám ca symlink khác, mỗi ca sáu lượt.
- Kiểm lịch sử hai OID ADR-0053, ADR-0055 và đường tách packet cũ.
- Giới hạn xác minh backport nhân Linux và nguyên nhân lần đỏ CI gốc.

Không xác minh lại trực tuyến các dữ kiện ngoài kho.

## 6. Ca kiểm và 26 đột biến ghim

Lệnh điều phối đã chạy:

```bash
cd /tmp/tmp.Vc551DyXIQ/a
PYTHONPATH=ops python3 -B ../tests.py
PYTHONPATH=ops python3.11 -BWignore ../tests.py alt
PYTHONPATH=ops python3.12 -BWignore ../tests.py alt
```

Các chương trình trả rc 0, sử dụng `--mot-ca` cho từng ca.

| Ca | Kết quả |
|---|---|
| `t2030a` | rc 0 |
| `t2030b` | rc 0 |
| `t2030c` | rc 0 |
| `t20zn` | rc 0 |
| `t98b` | rc 0 |

Ba ca mới đều đạt trên Python 3.11.18, 3.12.3 và 3.13.18.

Trên nền kết hợp wp1967-nen, ba ca mới và `t1967_nen_chay_mot_lan_va_van_chan_giet` đều rc 0.

| Nhóm | Ca đích | GIET |
|---|---|---:|
| E1–E14 | `t2030a` | 14/14 |
| E15–E21 | `t2030b` | 7/7 |
| E22–E26 | `t2030c` | 5/5 |
| **Tổng** | | **26/26** |

Từng đột biến có baseline rc 0, bản đột biến rc 3 và phân hạng `GIET` bằng harness của kho. Các thông báo lỗi phù hợp cơ chế đột biến.

Nhật ký nằm tại `/tmp/tmp.Vc551DyXIQ/test.log`.

## 7. ADR-0069 và bảng lớp

### Kế thừa và sổ xét lại

Tôi đếm lại ba JSON verdict của `wp2030-do-lai`. Bốn lớp có số lần xuất hiện lần lượt là 3, 3, 2, 2, được kế thừa thành hai lần mỗi lớp. Năm lớp chỉ xuất hiện một lần khớp `spec:172`.

Bản chép `so3.md` có đủ 12 khóa, đúng packet, revision, SHA và băm r1. Hai trường SHA dùng nháy kép. Ba mục phép đo đều neo `dac_ta`, lượt 1, đúng từng slug.

Chưa xác minh được `created_at`, `updated_at` và tình trạng bác sổ trên GitHub theo Q6 vì nhiệm vụ cấm mạng.

### Bảng lớp

Nguồn lượt trước là SHA `b8c93693fefa69a7bd3391fe0d19978790b52a6e`. Nguồn lượt này là SHA `983a39acac3297867d2406a326a1489a0ba5f096`.

| class_slug | ID | Sau lượt 1 | Sau lượt 2 | Trạng thái | Phép kiểm đóng lớp |
|---|---|---:|---:|---|---|
| `do-phu-mau` | f05 | 3 | 4 | **Mở P2** | Phủ miền thư mục, nơi gọi, lỗi sâu và lỗi nối tiếp. Giết bốn đột biến đã đo. |
| `chung-cu-tai-hien` | f06 | 3 | 3 | Đóng | Khớp nhật ký, tái tiêm 16 vị trí, phân biệt EIO và ELOOP, kiểm cây. |
| `giao-dien-bo-bao` | f09 | 3 | 3 | Đóng | Giữ thứ tự iterator, số lần mở và đóng, lỗi đọc tiếp và lỗi đóng. |
| `bat-bien-treo` | f03 | 2 | 2 | Đóng | Giữ đối chứng TREO sớm, ELOOP kép và EIO. |

**Hội tụ lượt 1 → lượt 2:** `|F|/|U| = 2/3 = 66,67%`.

Một lớp mở, bốn biểu hiện, một finding P2. Không có P0, P1 hoặc P3 mở.

`do-phu-mau` đã xuất hiện lần thứ tư sau kế thừa. Theo Q4, cần mục sổ `xet_lai_cach_lam` mới neo đúng lượt đặc tả 2 trước khi tiếp tục. Sổ lượt 1 không thay thế được. Lần xuất hiện thứ năm sẽ là dừng cứng. Trên đường state, chốt `finding_id` lặp vẫn áp dụng độc lập.

### Windows theo ADR-0060 M3

1. Packet thay đổi ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`. Bản vá còn thêm `sys.platform` và `os.sep`.

**Chốt `required` tại bước 2.** Dừng phân loại tại đây.

`full_mutant_audit` cũng `required` theo M9 vì thay đổi tệp Python dưới `ops/`.

## 8. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Preflight, băm, hai nền áp vá, đồng nhất cây, `diff --check`, Ruff F tệp đích, doctrine-scan, năm ca nhắm đích, 26/26 đột biến ghim, kiểm kê, nhật ký, phản chứng f06 và f09 |
| `failed` | f05 với bốn đột biến sống làm thay đổi hành vi đã hứa |
| `failed` ngoài diff | Ruff F riêng `scripts/tl.py` rc 1, 12 lỗi có sẵn. Tệp giống B. Hợp đồng Ruff CI trả 3 phép kiểm, không lỗi. |
| `skipped` | Không có phép kiểm được tính đạt bằng kết quả bỏ qua |
| `not_run` | Full suite, toàn bộ 706 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE và nghiệm thu trên T có lease |

Checkout review vẫn đúng HEAD và tree ban đầu. `git diff` và `git diff --cached` đều rc 0. Không commit, không ghi GitHub, không gọi mạng.

## 9. Bản ghi verdict

Đã xuất `verdict_lop.v1`, gồm `doi_chieu` của cả ba finding:

`/tmp/tmp.Vc551DyXIQ/dac_ta-2.json`

SHA-256:

`6a532ec49a8cb7b1e959da3146f9d122fabc2251af9b3755117a5c70ebb56b12`

Đã kiểm bằng:

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  /tmp/tmp.Vc551DyXIQ/dac_ta-2.json \
  --truoc ops/specs/wp2030-eloop/review/verdict_lop/dac_ta-1.json
```

Rc 0.

```text
kiem-verdict HỢP LỆ: wp2030-eloop dac_ta-2 ket_luan=changes_requested
```

KET_LUAN: changes_requested
