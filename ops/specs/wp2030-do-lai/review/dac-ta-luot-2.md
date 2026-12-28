## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `ops/specs/wp2030-do-lai/review/dac-ta-luot-1.md`, SHA `07e721ab1995944f9b9bacca87d110058609784f`. Tôi đã chạy lại các phản chứng trên bản vá r2 trong thư mục tạm.

| ID | class_slug | Phân loại | Bằng chứng tự đo |
|---|---|---|---|
| f01 | `ghep-ban-va` | ĐÃ VÁ THẬT | `bash tree.sh` rc 0. Ghép sạch trên cả hai nền, cùng băm dòng đổi, không có unmerged entry. |
| f02 | `mat-errno` | ĐÃ VÁ THẬT | `python3 -BWignore probe.py` rc 0. Tiêm EIO một lần tại `is_dir` và `stat` mắt 21 đều làm B và bản thử đỏ. |
| f03 | `bat-bien-treo` | VÁ HỜ | `probe.py` từ chối cả bốn phản chứng cũ. Tuy nhiên `edge.py` cho thấy TREO ở mắt 21 vẫn được chấp nhận khi hai lời gọi cùng hết ngân sách thử lại. |
| f04 | `dem-lan-do` | ĐÃ VÁ THẬT | `extra.py`, biến thể `extra-real`, chèn thêm ELOOP ở mắt 23 trong cả chín kịch bản tích hợp. `t2030` rc 0. |
| f05 | `do-phu-mau` | VÁ HỜ | E5, E9, E10 bị giết. Hai đột biến bổ sung bỏ mắt 39 và gọi lại sau EIO ở lần thứ ba vẫn sống, rc 0. |
| f06 | `chung-cu-tai-hien` | VÁ HỜ | `data.py` phân loại khớp các đầu ra đã lưu nhưng nhận cả đầu ra sai. `check.py` xác nhận trường hợp T đỏ bị trả rc 3. |
| f07 | `dong-nhat-cay` | ĐÃ VÁ THẬT | `git update-index --chmod=+x` trong bản sao làm tree đổi thành `97486f79d18e663fd61145ba385e7592ea9d1ff8` dù băm dòng không đổi. Điều kiện so cây mới bắt được. |
| f08 | `dinh-danh-packet` | ĐÃ VÁ THẬT | `yaml.safe_load` trả `mission_issue=None`. `_spec_merge` nhận đủ 15.985 byte. Có tiền lệ packet độc lập ở `ops/specs/wp1978.md:34`. R2 làm rõ đường audit và quan hệ với wp2030-la. |

**Tỷ lệ đóng lớp là 5/8 = 62,5%.** Ba lớp cũ còn mở và một lớp mới.

## 1. Kết quả review đặc tả

**Yêu cầu sửa revision 2. Còn 3 P2 và 1 P3.**

Thiết kế gọi lại tại nơi phát sinh ngoại lệ đã xử lý được hai rủi ro lớn của r1 là mất errno và đo lại toàn bộ kết quả chốt. Các vấn đề còn lại nằm ở tính chính xác của lời đảm bảo, độ phủ nghiệm thu và cách xác nhận bằng chứng tái hiện.

### Nhận dạng đối tượng

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Packet | `wp2030-do-lai`, revision 2, generation 1 |
| HEAD | `e11f46cde1e3e905f9b6da12f3ae4599133a5259` |
| Tree | `4d3bf14e563025da4fc8a6fe1ac6cede31f46451` |
| SHA-256 đặc tả | `bb20d59ebd78c547f22769bfe4e0acf881e0303d03dd8b20691c15cf3d18d9f6` |
| Mốc B | `2856e874792548aa388e255fc1ac7dc3dfac2d86` |
| Write set | `ops/ci_duong_nhanh_test.py` |
| Review Class | `sensitive`, khớp classifier |
| Provider / surface / transport | `openai_codex / codex_service / machine` |
| Model family | GPT-6 |

Checkout được giao ở detached HEAD, sạch trước và sau review. Không sửa checkout, không gọi mạng, không ghi GitHub, không chạy mount hay umount.

Các đường dẫn viết tắt trong findings dưới đây:

- `spec` là `ops/specs/wp2030-do-lai-r2.md`.
- `patch` là `ops/specs/wp2030-do-lai/ban-va.patch`.
- `A4` là `ops/specs/wp2030-do-lai/do_tai_hien.py`.
- Thư mục chứa các chương trình phản chứng là `/tmp/tmp.115DcxOw92`.

## 2. Findings

### f03 — P2 — `bat-bien-treo`

**Vị trí:** `spec:15,54–58,85,96`, `patch:74–77`, `ops/ci_duong_nhanh.py:805,866–889`.

Lời đảm bảo rằng ELOOP lặp lại sẽ làm ca đỏ rộng hơn hành vi thực tế.

Tôi tiêm ELOOP liên tục tại cả `DirEntry.is_dir` và `os.stat` trên đường `d00` có đúng 21 mắt. `os.walk` coi mục ấy là lá sau khi `is_dir` thất bại. Chốt tiếp tục nhận ELOOP tại `stat`, nhận diện symlink bằng `lstat` và sinh TREO ngay tại mắt 21.

Điều kiện hiện tại chấp nhận TREO từ đầu chuỗi với số mắt bất kỳ lớn hơn 0.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.115DcxOw92/t0
python3 -BWignore ../edge.py
python3 -BWignore ../base.py
```

Cả hai lệnh rc 0.

| Tiêm lỗi | B không bọc | Bản thử r2 |
|---|---|---|
| ELOOP liên tục tại `is_dir`, mắt 21 | Đỏ | Đỏ, 5 lần |
| ELOOP liên tục tại `is_dir` và `stat`, mắt 21 | Đạt | Đạt, mỗi nơi 5 lần |
| ELOOP liên tục tại `stat`, mắt 41 | Đạt | Đạt, 5 lần |
| EIO tại `is_dir`, mắt 41 | Đạt | Đạt |

Phản chứng thứ hai sinh TREO có 21 mắt ở nhánh xuôi, trong khi nhánh ngược vẫn có 41 mắt.

Đây là giới hạn có sẵn của điều kiện TREO. R2 không tạo ra regression này, nhưng đặc tả đang đưa ra lời đảm bảo mạnh hơn điều kiện thực thi. Trường hợp mắt 41 còn cho thấy ELOOP thật lặp lại chính là một phần của kết quả thành công bình thường.

**Đề nghị sửa**

Phân biệt rõ việc bộ bao ném lại nguyên ngoại lệ sau năm lần với việc `t20zn` có đỏ hay không. Nếu yêu cầu mọi TREO sớm trên Linux đều đỏ, bổ sung kiểm tra độ dài đúng 41 mắt và ca tiêm lỗi đồng thời. Nếu giữ nguyên điều kiện cũ theo phạm vi chủ kho giao, ghi rõ giới hạn này trong objective và nghiệm thu.

### f05 — P2 — `do-phu-mau`

**Vị trí:** `spec:93–118,158`, `patch:52–58,131–140`.

Ca mới bắt được hai đột biến cũ nhưng vẫn để lọt các biến thể cùng cơ chế tại miền đã có bằng chứng thực tế.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.115DcxOw92/e1
python3 -Bu ../extra.py
```

| Đột biến bổ sung | Kết quả `t2030` |
|---|---|
| Không gọi lại khi đường có đúng 39 mắt | rc 0, sống |
| Bỏ điều kiện errno ở lần gọi thứ ba, tức `con == 2` | rc 0, sống |
| Gọi chốt hai lần và lấy kết quả lần sau | rc 3, bị giết |

Đột biến thứ hai tương ứng điều kiện:

```python
if (con != 2 and e.errno != errno.ELOOP) or not con or ...:
    raise
```

A1 kiểm EIO ở lần thứ nhất, thứ hai và thứ năm. Lần thứ ba và thứ tư chưa được kiểm.

`python3 -B check.py` còn đếm được **5 dòng lỗi thật ở mắt 39** trong 198 dòng đã lưu. Miền bị bỏ sót có dữ liệu tái hiện trực tiếp.

Việc A5 ghim cây giúp ngăn executor đưa một bản vá khác lên T. Nó không chứng minh ca mới đủ sức phát hiện các biến thể sai của thuật toán.

**Đề nghị sửa**

- Kiểm toàn bộ độ dài 21–41 thay cho một số điểm đại diện.
- Sinh các chuỗi `ELOOP × k + EIO` với `k` từ 0 đến 4 tại cả bốn nơi gọi.
- Bổ sung đột biến mất một điểm nằm giữa miền và đột biến bỏ kiểm errno ở lần giữa.
- Cập nhật A2, A3, kiểm kê và các băm liên quan.

Tất cả đều thực hiện được trong write set hiện tại.

### f06 — P2 — `chung-cu-tai-hien`

**Vị trí:** `spec:47,121,131–136`, `A4:17–26,36–55`.

Có ba biểu hiện cùng thuộc cơ chế xác nhận kết quả A4.

#### a. `phan_loai` nhận đầu ra không đủ chứng minh ELOOP

```bash
python3 -B /tmp/tmp.115DcxOw92/data.py
```

Lệnh rc 0. Tôi dùng một đầu ra thật rồi thay từng thành phần.

| Đầu ra đưa vào `phan_loai(3, ...)` | Kết quả |
|---|---|
| EIO/5 | `khac` |
| ELOOP/999 | `eloop` |
| Chỉ có `khong_ro/None` tại `is_dir` | `eloop` |
| TREO sai đầu chuỗi | `eloop` |
| Đường lỗi 41 mắt | `eloop` |
| Đường lỗi 20 mắt | `khac` |
| Có thêm một dòng VONG | `eloop` |
| `KHONG DO DUOC` chứa nội dung EIO bất thường trước mẫu | `eloop` |
| `os.lstat (la)` | `eloop` |

Regex chấp nhận bất kỳ số errno nào sau `ELOOP/`, không giới hạn 40 mắt và không kiểm trọn cấu trúc kết quả. So sánh số lần xuất hiện chuỗi với số regex khớp cũng không phát hiện các dòng bất thường khác.

#### b. Số lượt có ELOOP trực tiếp thấp hơn số lượt được ghi nhận

Tôi gọi lại `phan_loai` trên toàn bộ 84 bản ghi JSONL.

| Phép đo | B được script tính `eloop` | B có ELOOP/40 trực tiếp | B chỉ có errno không rõ | T đạt |
|---|---:|---:|---:|---:|
| 0 giây | 12/12 | 9/12 | 3/12 | 12/12 |
| 0,05 giây | 4/30 | 2/30 | 2/30 | 30/30 |

Các số 12/12 và 4/30 đúng theo bộ phân loại hiện tại. Gọi toàn bộ các lượt ấy là đỏ **vì ELOOP** vượt quá bằng chứng, đặc biệt khi chính r2 đã xác định EIO tại `is_dir` có thể tạo cùng dạng mất errno.

#### c. Mã thoát không ưu tiên T đỏ

Tôi trích biểu thức tính `ma` ở dòng 54 bằng AST và chạy trên các tổ hợp, không gọi `main` hay tạo tải.

```bash
python3 -B /tmp/tmp.115DcxOw92/check.py
```

| B | T | Mã thoát tính được |
|---|---|---:|
| `eloop` | `dat` | 0 |
| `eloop` | `eloop` | 1 |
| `eloop` | `khac` | 3 |
| `dat` | `eloop` | 3 |

Trong hai hàng cuối, T có lượt không đạt nhưng script trả mã được đặc tả dành cho tình huống không kết luận được.

Ngoài ra, `timeout=120` có thể ném ngoại lệ trước dòng 53. Khi đó nhật ký tích lũy trong bộ nhớ chưa được ghi ra tệp. Bộ đếm lượt đầu còn bao gồm thời gian khởi động một giây trước khi chạy ca.

**Đề nghị sửa**

- Phân tích toàn bộ kết quả của ca, xác nhận tên ca, nhánh, cấu trúc TREO, đường fixture và miền 21–40.
- Tách `eloop_xac_nhan` khỏi `mat_errno`. Đòi ít nhất một lượt B có bằng chứng ELOOP trực tiếp.
- Ưu tiên T có lượt đỏ trong quyết định mã thoát, kể cả khi B không đủ bằng chứng. Phân biệt lỗi hạ tầng với thất bại của ca.
- Ghi nhật ký sau từng lượt, lưu timeout và số chu kỳ trước/sau từng ca.
- Kiểm các đầu ra sai ở bảng trên cùng bảng quyết định mã thoát.

Script là tài liệu phục vụ nghiệm thu đặt cùng đặc tả. Có thể sửa nó khi phát hành revision mới mà vẫn giữ write set thi công một tệp.

### f09 — P3 — `giao-dien-bo-bao`

**Vị trí:** `spec:54,165`, `patch:9–42,57–62,85–98`.

Bộ bao hoạt động với các lời gọi hiện tại của chốt nhưng chưa bảo toàn toàn bộ giao diện của các hàm `os` được thay thế.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.115DcxOw92/t0
python3 -BWignore ../probe.py
python3 -BWignore ../edge.py
```

| Phép kiểm | Kết quả |
|---|---|
| `os.stat(fd)` | Đạt |
| `os.stat(".", dir_fd=fd)` | Đạt |
| `os.lstat(".", dir_fd=fd)` | Đạt |
| `os.scandir(fd)` | Đạt |
| `iter(it) is it` | Đúng |
| Đóng iterator qua `with`, duyệt lại | Danh sách rỗng |
| `os.fspath(entry)`, `inode()`, `stat()` | Đạt |
| Khôi phục ba hàm `os` sau `RuntimeError` | Đạt |
| `isinstance(entry, os.DirEntry)` | Sai |
| `os.stat(path=".")`, `os.lstat(path=".")`, `os.scandir(path=".")` | Đều `TypeError` trong bộ bao, hợp lệ khi không bọc |

Regex cũng từ chối đường có tiền tố kết thúc bằng chữ `l`, ví dụ `/k/real` rồi 21 mắt `/l`, đường bắt đầu ngay bằng 21 mắt và đường dạng bytes. Các trường hợp này chỉ gọi một lần khi tiêm ELOOP.

Chốt hiện tại dùng đường fixture dạng chuỗi với tiền tố `dNN` và truyền đối số vị trí. Tôi chưa thấy các khác biệt trên làm hỏng đường chạy mục tiêu, nên xếp P3.

**Đề nghị sửa**

Giới hạn rõ hợp đồng bộ bao theo các lời gọi của fixture hoặc hỗ trợ `path=`, chuẩn hóa đường qua `os.fspath` và kiểm hậu tố theo thành phần. Bổ sung phép kiểm iterator, đóng tài nguyên, khôi phục hàm khi có ngoại lệ và đối số descriptor.

## 3. Kiểm chứng bản vá và nghiệm thu

### Bản vá, OID và băm

Các băm sau đều khớp byte thực tế.

| Đối tượng | Kết quả |
|---|---|
| Đặc tả r1 | `f1a440115f48c605f8febd82548f471a4b20589405870d79389891a91ca3f39f` |
| Bản vá r2 | `c1d9fed225b2f393993f8fa7771c0d698169d32aa4e7003dbade90954bd82c4e` |
| Script A4 | `0dbee1eb8faf0032b5647efba0b021975d32c9f606a424dffa4096142bc7c3ae` |
| Bản thử wp1967-nen | `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6` |
| Blob test tại B | `d751f36c61216426ba343baaf21da5db761273a4` |
| Blob chốt tại B | `c3e7944c742825350f338f79325ef394dbf07bc5` |

`bash /tmp/tmp.115DcxOw92/tree.sh` rc 0. Tôi dùng Git repository riêng trong thư mục tạm, gồm một commit object tạm để dựng worktree nền có bản thử wp1967-nen. Không tạo commit trên checkout được giao.

| Nền | `apply --3way --index` | Tree kỳ vọng và tree bản thử | Numstat |
|---|---|---|---|
| B | rc 0 | `e594a727f3ba4a1cc0ac8c730be15477cb66d529` | +170/-1 |
| B + wp1967-nen | rc 0 | `0f5acccc18bc6b49a3528718361820174fe5c0ba` | +170/-1 |

Hai phép dựng độc lập cho tree bằng nhau trên từng nền. `git ls-files -u` rỗng, `git diff --check` rc 0, danh sách thay đổi đúng một tệp.

Lệnh băm dòng đổi theo đặc tả cho cùng kết quả trên hai nền:

```text
21a8dac18782160493eddfc5a283e92a8e20709887e0faba97deed5fc657c491
```

Không có object `effaa1a5977b129f1f0cbee458026e3a634e77f3` trong clone được cấp. `git cat-file -t` rc 128. Tôi xác minh được nội dung bản thử qua băm tệp được cấp, chưa xác minh được quan hệ giữa tệp và commit ngoài kho đó.

### A1 và A2

Chạy các ca đích bằng `--mot-ca`, gồm:

```bash
python3 -B ops/ci_duong_nhanh_test.py --mot-ca t2030_eloop_oan_chi_goi_lai_dung_loi_goi
python3 -B ops/ci_duong_nhanh_test.py --mot-ca t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do
```

| Nền và môi trường | `t2030` | `t20zn` | `t1967_nen...` |
|---|---:|---:|---:|
| B + r2, Python 3.13 | 0 | 0 | Không có |
| B + r2, Python 3.11 | 0 | 0 | Không có |
| B + wp1967-nen + r2, Python 3.13 | 0 | 0 | 0 |
| B + wp1967-nen + r2, Python 3.12 | 0 | 0 | 0 |

Trên nền B + r2, `run.py` gọi `chay_mot_dot_bien` của harness cho từng đột biến.

| Nhóm | Kết quả |
|---|---|
| E1–E3, ngân sách gọi lại | 3/3 `GIET` |
| E4–E5, errno | 2/2 `GIET` |
| E6–E11, đường và ngưỡng | 6/6 `GIET` |
| E12, hết ngân sách | 1/1 `GIET` |
| E13–E16, bốn nơi gọi | 4/4 `GIET` |
| E17–E18, tích hợp `t20zn` | 2/2 `GIET` |

**18/18 đột biến khai báo bị giết đúng ca.** Nhật ký có 18 baseline rc 0 và 18 lượt đột biến rc 3 bắt đầu bằng `DO:t2030_...`.

### A3

Kiểm kê bằng `inv.py`, không chạy toàn bộ suite.

| Nền | Ca | Đột biến | Tên đột biến phân biệt |
|---|---:|---:|---:|
| B | 147 | 680 | 680 |
| B + r2 | 148 | 698 | 698 |
| B + wp1967-nen | 148 | 688 | 688 |
| B + wp1967-nen + r2 | 149 | 706 | 706 |

Đã áp thử toàn bộ hàm biến đổi nhắm vào chính tệp test trên hai nền có r2. Kết quả lần lượt 157/157 và 165/165 tạo được nội dung khác bản gốc.

`ca33/k.kq` có đúng 148 tên ca, khớp tập đăng ký của bản thử, tất cả ghi rc 0. Đây là xác minh hiện vật được cấp. Tôi không tự chạy lại 148 ca.

A3 thực hiện được. Khi nghiệm thu cần bảo đảm harness không chạy chế độ `chi_ca`, vì chế độ ấy có thể in `TONG: DAT` dù bỏ toàn bộ đột biến.

### A4

Đếm độc lập 104 tệp `eloop/o.mnt*` bằng `data.py`:

| Dạng | Số dòng |
|---|---:|
| ELOOP/40 tại `os.walk` | 69 |
| ELOOP/40 tại `os.stat` | 60 |
| `khong_ro/None` tại `DirEntry.is_dir (la)` | 69 |
| Tổng | 198 |

Có 54/104 lượt chứa dạng mất errno, trong đó 26 lượt chỉ có dạng này. Độ dài từ 21 đến 40 mắt. Các số tại `spec:47` khớp dữ liệu.

Số lần mount 4.667 và 818 là dữ kiện được cấp. JSONL không chứa bộ đếm từng lượt để cộng lại độc lập. Không thực hiện mount hay umount.

A4 cần sửa theo f06 trước khi dùng làm bằng chứng nghiệm thu.

### A5

| Phép kiểm | Kết quả |
|---|---|
| So cây kỳ vọng | `passed` trên hai nền thử |
| Băm dòng đổi | `passed` trên hai nền thử |
| `git diff --check` | `passed`, rc 0 |
| `python3 -m ruff check --select F ops/ci_duong_nhanh_test.py` | `passed`, rc 0 trên hai nền |
| `python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` | `passed`, rc 0, sạch 21 tệp trên hai nền |
| `python scripts/tl.py --selftest` | `not_run` |
| CI PR và master | `not_run` |

A5 khả thi trong phạm vi hiện tại. Tất cả kết quả trên là phép đo bản thử, chưa phải gate trên T được cấp lease.

## 4. Luật repository

| Mục | Phán quyết |
|---|---|
| YAML | Đọc được, revision 2, generation 1, write set và vai trò khớp. |
| `packet_id` | Đạt kiểm nhận dạng `_spec_merge` và cú pháp ADR-0069 Q5. |
| `mission_issue` | `null` có tiền lệ packet độc lập. Protocol §3.2 vẫn trình bày mẫu số, cần giữ giải thích trường hợp độc lập. |
| ADR-0055 | OID `d2e3052d479d140b7e7b91df41ec4914fab7d544` khớp lịch sử cục bộ. |
| ADR-0053 | OID `8ab100793df9831505f495543a74044b91c2c9ab` khớp lịch sử cục bộ. Một tệp, 170 dòng thêm nằm dưới trần. |
| ADR-0069 | Dòng khai đúng. Giữ lịch sử lớp và bộ đếm qua revision. |
| ADR-0060 | Áp mặc định theo ADR-0062 N1. |
| `pham_vi_e` | Không thấy E4 trong diff dự kiến. Phân loại E5 thận trọng phù hợp ADR-0067 khi chưa rõ hậu quả với cổng bắt buộc. Giữ duyệt băm, audit và duyệt merge của chủ kho. |

Hai OID khai trần đều có tệp tại commit rc 0, không có tại cha thứ nhất rc 128 và xuất hiện trên first-parent của `origin/master` cục bộ, rc 0. Clone không shallow. Không đo độ mới của remote vì nhiệm vụ cấm mạng.

### Windows — ADR-0060 M3

Áp đúng thứ tự:

1. Không phải làn lưu trữ M8.
2. Khớp `required` vì đặc tả khai `windows: required` và diff thêm dòng chứa `sys.platform` trong tệp Python.

**Chốt Windows `required` tại bước 2.** Dừng phân loại ở đây.

Phần tích hợp `t2030` trả về sớm trên Windows. Do đó E17 và E18 cần được chứng minh trên Linux như A1–A2 đã quy định. Chưa đo Windows thực tế, chưa có bằng chứng xanh theo M3(a)–(c).

### Full mutant audit — ADR-0060 M9

Diff dự kiến chạm `ops/ci_duong_nhanh_test.py`, thuộc phạm vi Python trong `ops/`.

**Chốt `full_mutant_audit: required`.**

## 5. Bảng lớp theo ADR-0068

Nguồn L1 là `07e721ab1995944f9b9bacca87d110058609784f`. Nguồn L2 là HEAD được review nêu trên.

| ID | class_slug | Nguồn | Mức mở | Trạng thái | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|---|---|
| f01 | `ghep-ban-va` | L1–L2 | — | Đóng | Dời điểm chèn, ghép sạch hai nền và so băm. |
| f02 | `mat-errno` | L1–L2 | — | Đóng | Bắt tại nơi phát sinh, tiêm EIO thật ở `is_dir`. |
| f03 | `bat-bien-treo` | L1–L2 | P2 | Mở | Sửa lời đảm bảo hoặc kiểm TREO sớm bằng lỗi đồng thời. |
| f04 | `dem-lan-do` | L1–L2 | — | Đóng | Tách phép đếm xác định, thử thêm ELOOP môi trường. |
| f05 | `do-phu-mau` | L1–L2 | P2 | Mở | Quét miền độ dài và từng vị trí errno, giết hai mutant bổ sung. |
| f06 | `chung-cu-tai-hien` | L1–L2 | P2 | Mở | Kiểm toàn bộ đầu ra, nguồn errno, ưu tiên T đỏ, bảo toàn log. |
| f07 | `dong-nhat-cay` | L1–L2 | — | Đóng | So tree và thử thay đổi mode ngoài bản vá. |
| f08 | `dinh-danh-packet` | L1–L2 | — | Đóng | Xác minh H1, revision, băm và tiền lệ packet độc lập. |
| f09 | `giao-dien-bo-bao` | L2 | P3 | Mở | Giới hạn hợp đồng hoặc bảo toàn chữ ký và kiểm proxy. |

Tổng cộng 9 lớp, 5 đóng, 4 mở. P0 = 0, P1 = 0, P2 = 3, P3 = 1.

Các lớp f03, f05 và f06 đã xuất hiện hai lượt. Phải giữ nguyên lịch sử và áp dụng kiểm tra dừng của ADR-0069 Q4 trước khi tiếp tục theo đường state tương ứng.

## 6. Biên nhận và giới hạn bằng chứng

Đã xuất:

- JSON `verdict_lop.v1` tại `/tmp/tmp.115DcxOw92/dac_ta-2.json`
- Bản review tại `/tmp/tmp.115DcxOw92/review.md`
- Nhật ký đột biến tại `/tmp/tmp.115DcxOw92/log`
- Các phản chứng tại cùng thư mục tạm.

Lệnh kiểm biên nhận:

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  /tmp/tmp.115DcxOw92/dac_ta-2.json \
  --truoc ops/specs/wp2030-do-lai/review/verdict_lop/dac_ta-1.json
```

Rc 0, bằng chứng dương:

```text
kiem-verdict HỢP LỆ: wp2030-do-lai dac_ta-2 ket_luan=changes_requested
```

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, ghép hai nền, so cây, ca đích, 18 mutant, kiểm kê, Ruff, doctrine-scan, validator verdict. |
| `failed` | Phản chứng f03, hai mutant bổ sung f05, phân loại và bảng mã thoát f06. |
| `skipped` | Không có gate bắt buộc nào được tính đạt bằng skip. |
| `not_run` | Full suite, full mutant audit, Windows, mount/umount, selftest toàn kho, CI, LIVE. |

Môi trường Linux `6.18.44-fc-v5796`. Đã chạy ca đích trên Python 3.11, 3.12 và 3.13. Không có receipt độc lập để xác minh effort phục vụ, độ mới remote hoặc lịch sử authority ngoài các dữ kiện được giao.

**Chưa đủ điều kiện approve đặc tả r2 theo M1.** Cần đóng ba P2 trước khi trình duyệt băm.

KET_LUAN: changes_requested
