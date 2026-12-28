## ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt đặc tả 1 của `wp2030-eloop`, nên `doi_chieu` trong JSON là `[]`. Đối chiếu riêng ba finding còn mở của `wp2030-do-lai` lượt 3, SHA `35eda4812d9950fd5a090eb6428a258f662682e2`.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| f05 | `do-phu-mau` | VÁ HỜ | E12, E15, E22 bị giết. Năm đột biến bổ sung vẫn sống, gồm gọi chốt hai lần và đếm mắt theo thư mục cha. |
| f06 | `chung-cu-tai-hien` | VÁ HỜ | Nhật ký B/T khớp số liệu. Phản chứng chỉ có EIO vẫn làm biểu thức của script đếm `eloop=1`. |
| f09 | `giao-dien-bo-bao` | VÁ SINH LỖI MỚI | Đã đóng tài nguyên thật trước khi trả iterator. Tuy nhiên, ELOOP khi đọc tiếp iterator làm mở lại cả thư mục và đổi kết quả từ đỏ sang đạt. |

## 1. Kết quả review

**Yêu cầu sửa đặc tả r1. Còn 3 P2 thuộc 3 lớp.**

| Thuộc tính | Kết quả |
|---|---|
| Packet | `wp2030-eloop`, Issue #2030 |
| Revision / generation | 1 / 1 |
| Reviewed SHA | `b8c93693fefa69a7bd3391fe0d19978790b52a6e` |
| Tree | `4c536a61da4c9215e8c40ea877a4b191d6f21a30` |
| SHA-256 đặc tả | `e24ff92ee5c75362620f6f8f50ac2458f67d53f0b127ef9757a181fd5280023c` |
| Base được giao | `2856e874792548aa388e255fc1ac7dc3dfac2d86` |
| Write set | `ops/ci_duong_nhanh_test.py` |
| Review Class | `sensitive`, khớp classifier |
| Provider / surface / transport | `openai_codex / codex_cli / machine` |
| Model family | GPT-6 |
| Môi trường | Linux `6.18.44-fc-v5796`, Python 3.13.18 |

`origin/master` khớp base được giao. Ref `master` cục bộ khác mốc, nên toàn bộ phép dựng cây dùng OID đầy đủ được giao.

Thư mục bằng chứng là `/tmp/tmp.aMtxMxdi8h`. Các phép thử thực hiện trên bản sao tạm. Checkout review giữ nguyên HEAD và tree, `git diff` và `git diff --cached` đều rc 0.

Quy ước đường dẫn trong báo cáo:

- `spec` là `ops/specs/wp2030-eloop-r1.md`.
- `patch` là `ops/specs/wp2030-eloop/ban-va.patch`.
- `A4` là `ops/specs/wp2030-eloop/do_mount.sh`.

## 2. Findings

### f05 — P2 — `do-phu-mau`

**Vị trí:** `spec:55–56,101–104`, `patch:109–135,139–163`.

Lưới mới đủ số ô đã khai, nhưng mô hình giả chưa phân biệt được đường của thư mục với đường của mục đang xét. Hàm `ham(*a)` cũng không kiểm đối số thực tế. Phần tích hợp không kiểm số lần gọi chốt.

Đây là khoảng trống nghiệm thu đối với chính yêu cầu gọi lại đúng lời gọi và giữ nguyên điều kiện đạt.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.aMtxMxdi8h/a
python3 -BWignore ../trace.py
PYTHONWARNINGS=ignore python3 -Bu ../extra.py
python3 -BWignore ../probe.py
```

Cả ba chương trình kiểm rc 0.

`trace.py` ghi nhận 572 ô mỗi nơi gọi, tổng cộng 2.288 ô và đủ 18 kịch bản tích hợp. Cả hai nhánh đều được tiêm riêng. ELOOP liên tục được tiêm năm lần tại từng nơi.

Các đột biến bổ sung:

| Đột biến | `t2030` rc | Kết quả |
|---|---:|---|
| `is_dir` đếm mắt theo đường thư mục cha | 0 | Sống |
| Gọi chốt thêm một lần, bỏ kết quả lần sau | 0 | Sống |
| `lstat` bỏ thành phần `/l` cuối trước khi gọi | 0 | Sống |
| Chấp nhận nhiều dòng TREO nếu tất cả đều là TREO và dòng đầu khớp | 0 | Sống |
| Chỉ gọi lại trên đường chứa `d02` hoặc `d39` | 0 | Sống |

Đối chứng trên fixture thật:

- Tiêm một ELOOP tại `is_dir`, `d02`, mắt 21. Bản ghim đạt, đột biến dùng đường cha đỏ với một TREO và một dòng lỗi.
- Đột biến gọi chốt hai lần thực hiện bốn lần gọi trên hai nhánh. Ca kiểm vẫn đạt.

**Đề nghị sửa**

- Dựng đường thư mục cha và đường mục khác nhau trong lưới `is_dir`.
- Ghi và so đối số từng lời gọi, gồm đường của `lstat`.
- Đếm số lần gọi chốt riêng cho mỗi nhánh.
- Tiêm kết quả chốt sai độc lập với lỗi hệ điều hành, gồm nhiều TREO và TREO sai đầu chuỗi.
- Thêm đột biến tương ứng tại các biên vừa đo, cập nhật kiểm kê và băm.

### f06 — P2 — `chung-cu-tai-hien`

**Vị trí:** `spec:132–134,144`, `A4:8,15–23`.

A4 dùng phép tìm chuỗi con trên toàn bộ đầu ra gộp stdout và stderr để kết luận có ELOOP oan. Phép đo này không chứng minh chuỗi đó thuộc trường errno của lỗi.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.aMtxMxdi8h/a
python3 -BWignore ../probe.py
ra=$(cat ../marker.txt)
case $ra in *'OSError[ELOOP/40]'*) echo eloop=1;; esac
```

Rc 0, kết quả `eloop=1`.

Phản chứng dùng đường thư mục tạm có chứa `OSError[ELOOP/40]` và chỉ tiêm EIO tại `os.stat`, mắt 25, `d02`.

Đầu ra thực tế có dạng:

```text
OSError[EIO/5] tai os.stat: '/tmp/tmp.aMtxMxdi8h/OSError[ELOOP/40]/cdn_cua_.../ops/specs/c/d02/...'
```

Ca đỏ vì EIO. Phép đếm của A4 vẫn xác nhận điều kiện ELOOP.

Phản chứng thứ hai dùng thư mục tạm có một symlink trong tiền tố. Không tiêm lỗi, chốt trả hai dòng TREO ở mắt 40, ca đỏ. Như vậy giả định ELOOP thật chỉ xảy ra ở mắt 41 phụ thuộc cả đường tiền tố của fixture.

Các điểm khác cùng lớp:

- `spec:134` nói `do` lớn hơn 0 ở lần đo nào cũng đỏ, trong khi B được khai `do=10` và được sử dụng làm bằng chứng hợp lệ. Cần giới hạn quy tắc này cho T.
- `A4:8,17` không kiểm lỗi mở hoặc ghi nhật ký. Script có thể hoàn thành phép đếm khi không lưu được bằng chứng.
- Script có mode `100644`. `bash -n` rc 0, `test -x` rc 1. Cần ghi cách gọi bằng `bash` để lệnh nghiệm thu thực thi được từ checkout.

**Đề nghị sửa**

1. Chủ động dùng thư mục tạm có tiền tố đã xác minh không chứa symlink.
2. Chỉ xác nhận ELOOP từ trường errno và nơi gọi hợp lệ của lượt đỏ, loại trừ chuỗi nằm trong đường dẫn.
3. Tách điều kiện kích thích trên B khỏi điều kiện đạt trên T.
4. Lỗi ghi nhật ký phải cho kết quả chưa đo được.
5. Bổ sung phản chứng bằng đầu ra lưu sẵn, không cần tạo tải mount để tự kiểm bộ đếm.

Tôi không chạy `mount` hoặc `umount`. Các phản chứng trên kiểm trực tiếp logic thu nhận bằng chứng.

### f09 — P2 — `giao-dien-bo-bao`

**Vị trí:** `spec:15,55,61–64`, `patch:58–65,95–99`.

Bộ bao đặt toàn bộ thao tác mở, đọc hết và đóng thư mục bên trong `goi(lambda: doc(path), path)`. Vì vậy lỗi khi đọc tiếp iterator cũng làm gọi lại thao tác mở thư mục đã thành công.

Điều này vượt quá lời khai chỉ gọi lại chính lời gọi hệ thống bị lỗi.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.aMtxMxdi8h/a
python3 -B ../walk.py
python3 -BWignore ../read.py
```

Hai chương trình rc 0.

Thứ tự quan sát được khi quét một thư mục có một mục:

| Trường hợp | Thứ tự |
|---|---|
| Không bọc | `open → next → is_dir → next → close` |
| Có bọc | `open → next → next → close → is_dir` |

Tiêm lỗi ở lần đọc tiếp sau khi đã nhận một mục, tại đường `d02` mắt 25 trong chốt thật:

| Lỗi | Không bọc | Có bọc |
|---|---|---|
| EIO một lần | Đỏ, mở một lần | Đỏ, mở một lần |
| ELOOP một lần | Đỏ, mở một lần | **Đạt, mở hai lần** |

Dấu vết trường hợp cuối:

```text
open, entry, error, close, open, entry, close
```

Lần đọc lỗi không phải lần mở `scandir(path)`. Mở lại thư mục đã xoá dấu vết lỗi mà `os.walk` trước đó chuyển tới `onerror`.

Đây là phản chứng tiêm lỗi. Chưa có bằng chứng ELOOP tại `readdir` xảy ra trong các nhật ký được cấp.

Phần đã sửa đúng của f09:

- `stat(path=...)`, `lstat(path=...)`, `scandir(path=...)` hoạt động.
- Số descriptor tăng thêm sau khi `scandir` trả về là 0.
- Ba hàm `os` được khôi phục sau `RuntimeError`.
- Iterator còn trả được mục sau khi ra khỏi `with` vì dữ liệu đã nằm trong bộ nhớ. Không có bằng chứng rò descriptor ở trường hợp này.

**Đề nghị sửa**

Giới hạn retry cho thao tác mở `scandir(path)`. Sau khi mở thành công, duyệt và đóng iterator theo vòng đời bình thường của `os.walk`. Lỗi trong quá trình duyệt phải được truyền theo hành vi cũ.

Thêm ca kiểm phân biệt lỗi mở với lỗi đọc sau khi đã nhận một mục, kiểm số lần mở, đóng và kết quả chốt.

## 3. Bảo đảm của bộ bao

`python3 -BWignore ../probe.py` cho kết quả sau trên fixture thật.

| Lỗi tiêm | Không bọc | Bản ghim |
|---|---|---|
| EIO tại `is_dir`, mắt 21 | Đỏ | Đỏ |
| EIO tại `stat`, mắt 21 | Đỏ | Đỏ |
| EIO tại `scandir`, mắt 21 | Đỏ | Đỏ |
| EIO tại `lstat`, mắt 41 | Đỏ | Đỏ |
| ELOOP liên tục tại `is_dir` và `stat`, mắt 21 | Đạt, TREO 21 | Đạt, TREO 21 |
| ELOOP liên tục tại `is_dir`, mắt 41 | Đạt, TREO 41 | Đạt, TREO 41 |

Ở trường hợp ELOOP kép mắt 21, mỗi nơi được gọi một lần khi không bọc và năm lần khi có bọc.

Lời khai về giới hạn TREO sớm tại `spec:63–64` phù hợp phép đo. Lớp `bat-bien-treo` tiếp tục đóng đối với hành vi của bản ghim.

Chưa thể xác nhận toàn bộ lời khai bảo toàn hành vi tại `spec:55,61` vì phản chứng f09. Đọc hết `scandir` trước khi trả làm thay đổi thứ tự quan sát lỗi và phạm vi retry.

## 4. Ca kiểm và đột biến

Các lệnh nhắm đích:

```bash
python3 -B ops/ci_duong_nhanh_test.py --mot-ca t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do
python3 -B ops/ci_duong_nhanh_test.py --mot-ca t2030_eloop_oan_chi_goi_lai_dung_loi_goi
PYTHONWARNINGS=ignore python3 -Bu ../mut.py
```

| Phép đo | Kết quả |
|---|---|
| `t20zn` trên hai nền đã vá | rc 0 cả hai |
| `t2030` trên hai nền đã vá | rc 0 cả hai |
| `t2030` Python 3.11, 3.12, 3.13 | rc 0 cả ba |
| `t1967_nen_chay_mot_lan_va_van_chan_giet` trên nền kết hợp | rc 0 |
| 22 đột biến ghim | **22/22 GIET** |
| Năm đột biến bổ sung | **5/5 sống** |

Từng đột biến E1–E22 có baseline rc 0, bản đột biến rc 3 và phân hạng `GIET` bằng harness của kho.

E20 chết ở ELOOP một lần nhánh xuôi. E21 chết ở ELOOP liên tục nhánh xuôi. E22 chết ở ELOOP liên tục nhánh ngược.

Nhật ký tại `/tmp/tmp.aMtxMxdi8h/mut.log`, `extra2.log` và `trace.log`.

## 5. Bản vá, cây kỳ vọng và số liệu

### Băm và phạm vi

`sha256sum`, `git rev-parse`, `git ls-files -s` xác nhận:

| Hiện vật | Kết quả |
|---|---|
| Đặc tả r1 | `e24ff92ee5c75362620f6f8f50ac2458f67d53f0b127ef9757a181fd5280023c` |
| Bản vá | `d20799f544e3c1efa222b3e13dd663a206557fd73cc9a013584b2a9ce3ccccfb` |
| Script A4 | `b373eea04f50b99687e347475339c402354698c9e3671f95a17fe4f4476918eb` |
| Bản thử wp1967-nen | `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6` |
| Blob test nền | `d751f36c61216426ba343baaf21da5db761273a4` |
| Blob chốt nền | `c3e7944c742825350f338f79325ef394dbf07bc5` |

Tất cả khớp lời khai tương ứng.

Không có object `6a066a7` và `effaa1a5977b129f1f0cbee458026e3a634e77f3` trong clone cục bộ. Không xác nhận được quan hệ của hai object này với blob hoặc nguồn bản thử. Bản `bt67.patch` được cấp có băm đúng.

### Đồng nhất cây

`bash /tmp/tmp.aMtxMxdi8h/setup` rc 0. Dựng trực tiếp và dựng lại bằng index tạm độc lập từ cùng cây nền.

| Nền | Tree nền | Tree sau vá |
|---|---|---|
| B | `af3831771687cbb7052bb5ba072be18c96d5d9e1` | `277ab20314c150ac0bd6784301358d8a6e5b1909` |
| B + wp1967-nen | `f4f55aa57a1c877320d36ba9d4357a1544e801af` | `563b667bd0aebbe70169580d3c83b1538f37afe6` |

Trên cả hai nền:

- `git apply --3way --index` rc 0.
- `git ls-files -u` rỗng.
- Hai cách dựng cho cùng tree OID.
- `git diff --numstat` đúng một tệp, `+170/-1`.
- `git diff --check` rc 0.
- Băm dòng đổi đều là `0bf361bb4614ee7bc6c8e3cde908c0e6d566332443246b8dae392839124e649e`.

### Kiểm kê

| Cây | Ca | Đột biến |
|---|---:|---:|
| B | 147 | 680 |
| B + bản ghim | 148 | 702 |
| B + wp1967-nen | 148 | 688 |
| B + wp1967-nen + bản ghim | 149 | 710 |

Mức tăng đúng một ca và 22 đột biến. Tên đột biến không trùng.

`python3 -B /tmp/tmp.aMtxMxdi8h/logs.py` rc 0, xác nhận `ca35/k.kq` chứa đúng 148 tên ca của bản thử, mỗi tên một lần, toàn bộ rc 0.

### Nhật ký tái hiện

| Nhật ký | Lượt | Đạt | Đỏ | Khác | Có chuỗi ELOOP | Mount tối thiểu |
|---|---:|---:|---:|---:|---:|---:|
| `k_B.log` | 10 | 0 | 10 | 0 | 9 | 197 |
| `k_T.log` | 30 | 30 | 0 | 0 | 0 | 318 |

Các số đếm khớp `spec:144`. Không có phép chạy mount mới. Rc cấp script được giữ theo dữ kiện cung cấp.

Tôi đo lại được cả 104 lượt nguyên nhân từ các tệp `o.mnt*`:

- 104 lượt đỏ.
- 69 dòng `os.walk`, 60 dòng `os.stat`, 69 dòng mất errno tại `DirEntry.is_dir`.
- Tổng 198 dòng, 54 lượt có mất errno.
- Miền đường lỗi từ 21 đến 40 mắt.

Kết quả khớp verdict lượt 3 của packet cũ. Tám ca symlink khác đều có sáu tệp đầu ra rỗng mỗi ca. Tái dùng kết luận rc của lượt 3 cho phần này.

Cơ chế lỗi nhân phù hợp các bản mã nguồn Linux cục bộ được cung cấp. Chưa xác minh độc lập bản vá backport trên máy CI hoặc sự kiện mount của lần đỏ gốc.

## 6. ADR-0069, kế thừa và Windows

### Tách packet và các trần

- Ba verdict cũ lần lượt có 3 P1 + 5 P2, 3 P2 + 1 P3, 3 P2. Băm của cả ba đặc tả khớp `doi_tuong` trong JSON tương ứng.
- Packet cũ đã dùng ba revision và còn cần sửa. Đường tách theo Q3 mục 2 phù hợp.
- Hai bản chép sổ có đủ 12 khóa, đúng packet, revision, SHA và băm r3. Sổ xét lại neo hai lớp đã xuất hiện ba lần. Sổ `khac` ghi quyết định tách.
- Không xác minh trực tuyến thời điểm đăng, chỉnh sửa hoặc trạng thái bác sổ theo Q6 vì phạm vi review cấm mạng.
- Dòng `tran_dung_som: ADR-0069` đúng Q1. Hai OID của ADR-0053 và ADR-0055 đều qua kiểm có tệp ở commit, vắng ở cha thứ nhất và thuộc first-parent của `origin/master` cục bộ. Không fetch mới.
- Một tệp, 170 dòng thêm nằm dưới cả trần `sensitive` cũ.

### Bảng lớp

Nguồn lịch sử là ba verdict `wp2030-do-lai`, gần nhất tại `35eda4812d9950fd5a090eb6428a258f662682e2`. Nguồn lượt hiện tại là SHA đã review ở mục 1.

| class_slug | ID | Cũ | Kế thừa | Sau lượt này | Trạng thái | Phép kiểm đóng lớp |
|---|---|---:|---:|---:|---|---|
| `do-phu-mau` | f05 | 3 | 2 | 3 | Mở P2 | Giết các đột biến sai đường, số lần gọi và điều kiện kết quả |
| `chung-cu-tai-hien` | f06 | 3 | 2 | 3 | Mở P2 | Phân biệt errno với tên đường, kiểm tiền tố và lỗi lưu bằng chứng |
| `giao-dien-bo-bao` | f09 | 2 | 2 | 3 | Mở P2 | Tách lỗi mở và lỗi đọc iterator, kiểm vòng đời tài nguyên |
| `bat-bien-treo` | f03 | 2 | 2 | 2 | Đóng | Đối chứng TREO sớm, ELOOP kép và EIO |

Năm lớp xuất hiện một lần ở packet cũ khớp danh sách `spec:167`. Không phát hiện biểu hiện mới thuộc các lớp đó.

**Tổng cộng 3 lớp mở, 3 finding P2.** Không có P0, P1 hoặc P3 mở.

Cả ba lớp mở hiện đạt lần xuất hiện thứ ba sau kế thừa. Theo ADR-0069 Q4, phiên điều phối phải dừng vá để xét lại cách làm và ghi mục sổ mới neo `wp2030-eloop`, `dac_ta`, lượt 1 cho cả ba lớp. Chưa chạm ngưỡng dừng cứng lần thứ năm.

Lượt đầu của packet mới chưa có chuyển tiếp cùng `loai` để tính tỷ lệ hội tụ.

### Windows theo ADR-0060 M3

1. Packet thay đổi ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`. Bản vá còn thêm `sys.platform`, và bộ tài liệu review có script `.sh`.

**Chốt `required` tại bước 2.** Dừng phân loại tại đây.

Chưa chạy Windows thực tế. Phần tích hợp `t2030` bỏ qua trên Windows nên kết quả Linux vẫn cần thiết cho E20–E22. Workflow hiện tại chạy selftest này trên Linux theo `.github/workflows/ci.yml:774–780`.

## 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Preflight SHA và băm, hai nền áp vá, tree, băm dòng đổi, `diff --check`, Ruff F tệp đích, doctrine-scan sạch 21 tệp trên cả hai nền, các ca nhắm đích, 22/22 đột biến ghim, kiểm kê và nhật ký |
| `failed` | Các phản chứng f05, f06, f09 |
| `failed` ngoài diff | Ruff F riêng `scripts/tl.py` rc 1, 12 lỗi F821 có sẵn. Tệp này giống hệt B. Hợp đồng Ruff CI trả về 3 phép kiểm, không lỗi. |
| `skipped` | Không có phép kiểm đã chạy nào được tính đạt bằng kết quả bỏ qua |
| `not_run` | Full suite, toàn bộ 702 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE và nghiệm thu trên T có lease |

Các sửa đổi cần thiết đối với bộ bao và ca kiểm thực hiện được trong write set hiện hành. Script A4, đặc tả và băm cần cập nhật ở revision tiếp theo trước khi đóng băng.

## 8. Bản ghi verdict

Đã xuất `verdict_lop.v1` tại:

`/tmp/tmp.aMtxMxdi8h/dac_ta-1.json`

Kiểm bằng:

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict /tmp/tmp.aMtxMxdi8h/dac_ta-1.json
```

Rc 0.

```text
kiem-verdict HỢP LỆ: wp2030-eloop dac_ta-1 ket_luan=changes_requested
```

Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
