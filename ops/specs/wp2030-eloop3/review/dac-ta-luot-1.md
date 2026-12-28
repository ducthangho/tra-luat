# Review đặc tả `wp2030-eloop3` r1 — lượt 1

**Yêu cầu sửa. Còn 2 finding P2 thuộc cùng lớp `do-phu-mau`.** Sáu phản chứng cũ đã bị bắt, nhưng phép chụp cây mới vẫn có thể nghiệm thu xanh giả. Ngoài ra, A1 khai phạm vi tiêm lỗi rộng hơn phạm vi thực hiện.

## 1. Đối chiếu lượt trước

Nguồn là `wp2030-eloop2` r3, SHA `8eeb6b585a2f7890249498a0da553843e4b42a20`.

| Finding | Lớp | Phân loại |
|---|---|---|
| f05 | `do-phu-mau` | **VÁ SINH LỖI MỚI** |

Tôi dựng cây thử từ B trong bản sao Git tạm, rồi chạy:

```bash
cd /tmp/tmp.xNdLcZXCVj/b
PYTHONPATH=ops python3 -B ../check.py
PYTHONPATH=ops python3 -B ../extra.py
```

| Phản chứng | rc `t2030c` | Quan sát |
|---|---:|---|
| Đối chứng | 0 | Đạt |
| `sorted` | 3 | Hai cây xuôi |
| `both` | 3 | Hai cây xuôi dù điều kiện TREO vẫn đạt |
| `walk` | 3 | Gọi chốt thêm |
| `stat` | 3 | Gọi chốt thêm |
| `empty` | 3 | Đỏ với thông điệp rỗng |
| `scope` | 3 | Gọi chốt sau khi ra khỏi khối bọc |

Tôi chạy thêm biến thể `walk40`, `stat40` chỉ nhận `ELOOP/40` và `scope2` dùng đường xử lý ngoại lệ của lượt trước. Cả ba rc 3.

Các biểu hiện cũ đã đóng. Cơ chế chụp cây mới sinh ra biểu hiện khác cùng lớp, trình bày ở f05 dưới đây.

### Đối chiếu byte

`cmp` trên phần chung của hai bản vá, loại metadata `index` và hunk, rc 0.

| Thành phần | Kết quả |
|---|---|
| `goi_lai_khi_eloop_oan`, `_Muc`, `_LuotQuet`, `boc_os` | Y nguyên |
| Chỗ dùng trong `t20zn` | Y nguyên |
| `t2030a`, `t2030b` | Y nguyên |

Băm phần vá chung là `98d1ee24d42c7d3dbe9e1241b6c6298056dc4d3d3d3871c2600ecc4d8cb42399`.

Tái dùng kết quả hành vi của lượt trước cho phần này, gồm thứ tự đọc và đóng, ELOOP thật tại mắt 41 và giới hạn TREO sớm. Tôi cũng chạy lại các ca đích trên bản thử hiện tại.

## 2. Findings

### f05 — P2 — `do-phu-mau`

**Ảnh chụp cây đồng nhất thư mục với symlink có đích `thu muc`.**

Vị trí:

- `ops/specs/wp2030-eloop3-r1.md:75,115,120`
- `ops/specs/wp2030-eloop3/ban-va.patch:222–227,234–235,265–276,303`

Hàm `chup()` ghi giá trị của mỗi mục bằng:

```python
Path(os.readlink(x)).as_posix() if x.is_symlink() \
    else "thu muc" if x.is_dir() else x.read_bytes()
```

Thư mục thật và symlink trỏ tới `thu muc` cùng nhận một giá trị chuỗi. Nhật ký vì thế có thể bằng tuyệt đối dù cây thực tế khác loại mục và khác khả năng phân giải.

**Phản chứng tự đo**

Trong bản sao `t20zn`, ngay trước `chep_nhu_t82`, tôi thêm:

```python
z = c / ten[-1]
z.rmdir()
_symlink(z, "thu muc", True)
```

Sau khi kiểm fixture, trước khi gọi chốt, khôi phục:

```python
z.unlink()
z.mkdir()
```

Lệnh:

```bash
cd /tmp/tmp.xNdLcZXCVj/b
PYTHONPATH=ops python3 -B ../snapshot.py
```

| Biến thể | `t2030c` hiện tại | Sau sửa thử ảnh chụp |
|---|---:|---:|
| Đối chứng | 0 | 0 |
| Đổi loại mục lúc kiểm fixture | **0** | 3 |
| Đổi loại mục lúc gọi chốt | **0** | 3 |
| Đổi ở cả hai thời điểm | **0** | 3 |

Biến thể chỉ đổi lúc kiểm fixture còn đạt **cả năm ca** `t2030a`, `t2030b`, `t2030c`, `t20zn`, `t98b`, từng ca rc 0.

Biến thể chỉ đổi lúc gọi chốt khiến `t20zn` thật rc 3, sinh thêm nhiều dòng TREO, trong khi `t2030c` vẫn rc 0.

Đây là xanh giả ngay trong phép so cây mà dòng 75 cam kết. A4 vẫn chặn việc thay bản vá ghim, nhưng không làm phép kiểm hồi quy này đúng.

**Cách sửa đề nghị**

Ghi loại mục thành thành phần riêng của giá trị ảnh chụp, chẳng hạn:

```python
("dir",)
("file", x.read_bytes())
("link", os.readlink(x).replace(os.sep, "/"))
```

Dùng cùng biểu diễn cho cây kỳ vọng. Tránh chuẩn hoá mất thành phần đích nếu cam kết so đích symlink nguyên văn. Thêm đột biến đổi loại mục tại cả hai thời điểm quan sát.

Tôi đã thử cách phân biệt symlink bằng tuple trên bản sao tạm. Đối chứng rc 0 và cả ba phản chứng rc 3.

### f06 — P2 — `do-phu-mau`

**A1 khai tiêm lỗi từng lời gọi của chốt thật, nhưng `t2030c` chỉ tiêm vào 15 trong 28 vị trí trên cây nhỏ.**

Vị trí:

- `ops/specs/wp2030-eloop3-r1.md:115`
- `ops/specs/wp2030-eloop3/ban-va.patch:44–51,237–250`

`t2030c` thay `goi_lai_khi_eloop_oan` bằng `hong_mot_cho`. Các lần đọc mục và đóng thư mục đi thẳng qua `_LuotQuet`, nên không tới điểm tiêm lỗi này.

Tôi dùng bộ ghi lời gọi của `t2030b` trên đúng cây nhỏ của `t2030c`, rồi đo riêng số lần thực sự trúng điểm tiêm của ca gốc.

```bash
cd /tmp/tmp.xNdLcZXCVj/b
PYTHONPATH=ops python3 -B ../positions.py
PYTHONPATH=ops python3 -B ../hits.py
```

Cả hai lệnh rc 0.

| Nơi gọi | Số vị trí | Được `t2030c` tiêm lỗi |
|---|---:|---:|
| `scandir` | 4 | 4 |
| `is_dir` | 5 | 5 |
| `stat` | 6 | 6 |
| `next` | 9 | 0 |
| `close` | 4 | 0 |
| **Tổng** | **28** | **15** |

Mỗi errno trúng đúng vị trí 1–15. Ca thu được 23 dòng lỗi phân biệt.

Tiêm bổ sung vào 13 vị trí còn lại cho tám dòng lỗi đã có trong tập 23 dòng và tám lượt ngoại lệ đóng thoát ra. Không tìm thấy dòng lỗi phân biệt mới trên môi trường này.

Tôi xếp P2 vì lời khai về phép đo ở A1 sai và executor bị A4 buộc giữ nguyên mã không thực hiện đủ lời khai đó. Chưa có bằng chứng mất loại dòng lỗi trên Linux đã đo.

**Cách sửa đề nghị**

Sửa A1 để mô tả chính xác phạm vi lấy mẫu qua bốn nơi được bọc, ghi rõ phần đọc mục và đóng do `t2030b` phụ trách. Nếu giữ yêu cầu từng lời gọi, dùng bộ ghi và tiêm theo vị trí cho cả 28 vị trí, xử lý riêng ngoại lệ thoát ra.

## 3. Phạm vi và nghiệm thu

Phạm vi đóng tại mục *Ca kiểm so những gì* nhìn chung đủ cho yêu cầu chủ kho khi kết hợp với A4. Không cần đòi ca kiểm bắt mọi thay đổi tương lai. Hai finding trên đều nằm trong cam kết hiện có.

### A1 — Ca nhắm đích

```bash
cd /tmp/tmp.xNdLcZXCVj/b
PYTHONPATH=ops python3 -B ../all.py
PYTHONPATH=ops python3 -B ../verify.py
```

Các tiến trình ca dùng `--mot-ca`.

| Ca | Python 3.11 | Python 3.12 | Python 3.13 |
|---|---:|---:|---:|
| `t2030a` | 0 | 0 | 0 |
| `t2030b` | 0 | 0 | 0 |
| `t2030c` | 0 | 0 | 0 |
| `t20zn` | — | — | 0 |
| `t98b` | — | — | 0 |

Đo bổ sung trên Python 3.13:

- `t2030a` chạy 62.632 đầu vào nhân 18 cách gọi, tổng 1.127.376 ô.
- `t2030b` có 461 vị trí trong nhật ký, đủ sáu loại lời gọi.
- `t2030c` chạy 217 ô, gồm 11 đạt, 204 đỏ và hai ô ngoại lệ. Có 23 dòng lỗi thật phân biệt.

Hai giới hạn của `t2030c` được ghi ở f05 và f06.

### A2 — Đột biến ghim

**46/46 bị đúng ca đích giết**, rc 3 với tín hiệu `DO:` tương ứng.

| Ca đích | Số đột biến | Bị giết |
|---|---:|---:|
| `t2030a` | 29 | 29 |
| `t2030b` | 1 | 1 |
| `t2030c` | 16 | 16 |

Tên và ca đích khớp đủ 46 dòng A2. Các đối chứng đều đạt.

### Đột biến bổ sung

| Đột biến | rc | Phân loại |
|---|---:|---|
| Thêm thư mục | 3 | Bắt đúng khác biệt cây |
| Đổi nội dung README | 3 | Bắt đúng khác biệt nội dung |
| Đổi đích symlink sang `../d09` | 3 | Bắt đúng khác biệt đích |
| Nạp module thêm | 3 | Bắt đúng nhật ký |
| Kiểm fixture thêm | 3 | Bắt đúng nhật ký |
| Ném ngoại lệ mới cùng `args` | 3 | Bắt đúng đối tượng ngoại lệ |
| Đồng nhất thư mục với symlink | 0 | Vi phạm phép so cây, f05 |
| Đích `.././dXX` | 0 | Cùng đích phân giải, khác văn bản `readlink` |
| Từ chối riêng dòng đúng 19 mắt | 0 | Ngoài các ô cam kết |
| Đảo hướng theo `nhan` thay cho `nguoc` | 0 | Tương đương |

### A3 — Kiểm kê

`python3 -B /tmp/tmp.xNdLcZXCVj/stats.py` rc 0.

| Nội dung | B | Bản thử |
|---|---:|---:|
| Ca | 148 | 151 |
| Đột biến | 688 | 734 |

Giữ nguyên danh sách đột biến cũ và ca đích. Không mất tên ca cũ. `ca.txt` khớp đủ 151 tên với rc 0.

Không chạy lại trọn bộ theo chỉ thị.

## 4. Băm, cây kỳ vọng và dữ liệu đo

### Định danh

| Thuộc tính | Giá trị |
|---|---|
| `reviewed_sha` | `3657a38705956d76f1d7c1b709c59ff436ff2606` |
| Tree đặc tả | `b5bb624a4c4c11c709a2e5717eca5cbf054f86ef` |
| Revision / generation | 1 / 1 |
| B | `0880408e1f24dc91027d0df2446ce6c5e166eb26` |
| Review Class | `sensitive` |
| Write set | `ops/ci_duong_nhanh_test.py` |

Băm SHA-256 tự đo đều khớp:

| Hiện vật | SHA-256 |
|---|---|
| Đặc tả r1 | `b2cdff3d8db7960ce26f6a2b4fcf1d4dd07e31f01fc775632dffbf03bc450f46` |
| Đặc tả tiền nhiệm r3 | `d10d5808d63b507ee8a6b4cc0ec2ec493e4ca36a39397216d49a1369345cee5c` |
| Bản vá | `9bc51166df9ab09aa57f10c1d41cebd4d27468ec2263d659fb3f759d2a3f78d0` |
| Dòng đổi | `4c03446f0354957299a878700a3c0ef7ea69fbf9a2aab0711ac3a79e71ee2b03` |

Hai blob ở B đúng như dòng 34 của đặc tả.

### Cây kỳ vọng

Chạy `git apply --3way --index`, `git ls-files -u`, `git write-tree`, `git diff --cached --check` và dựng lại bằng index độc lập.

| Nền | Tree kỳ vọng | Apply / check |
|---|---|---|
| `0880408e1f24dc91027d0df2446ce6c5e166eb26` | `f70a54cb4de70b09f1c3315335f24932e14d58d8` | 0 / 0 |
| `2856e874792548aa388e255fc1ac7dc3dfac2d86` | `c8a16ee95b08dd905a2adc4ad0b9fa593785a927` | 0 / 0 |

Mỗi nền dựng hai cách cho cùng tree, không có entry xung đột. Cả hai cùng băm dòng đổi, đúng một tệp `+337/-1`.

Hai mốc ADR-0053 và ADR-0055 qua phép kiểm tồn tại tệp, thiếu ở cha thứ nhất và có trên first-parent `origin/master` cục bộ, rc lần lượt 0, 128, 0. Clone không shallow. Không fetch theo chỉ thị.

Kích thước nằm trong trần sensitive của ADR-0053.

### Nhật ký người soạn

| Phép kiểm | Kết quả tự đếm |
|---|---|
| `ban-moc.log` | 10/10 đỏ, 8 ELOOP trực tiếp, 2 chỉ mất errno, tối thiểu 181 mount |
| `ban-thu.log` | 30/30 đạt, tối thiểu 325 mount |
| `o.mnt*` | 104/104 đỏ |
| Dòng lỗi | 69 `os.walk`, 60 `os.stat`, 69 `is_dir` mất errno |
| Lượt mất errno | 54/104 |
| Độ dài 198 đường lỗi | 21–40 mắt |
| Tám ca symlink khác | Mỗi ca sáu đầu ra rỗng |
| `phu42a.txt`, `phu42b.txt` | 85 đột biến khác tên bị giết, đối chứng và `next_lai` sống |

Nguồn nhân cục bộ `n-v7.4.c:2711` có thao tác đặt lại `total_link_count` mà bản 7.3 thiếu ở vị trí tương ứng. Nhật ký đỏ gốc `job1.log:2011` không ghi errno.

Không chạy mount, umount hoặc xác minh backport Ubuntu.

## 5. ADR-0069 và bảng lớp

Bản chép `so8.md` neo đúng packet tiền nhiệm, revision 3, SHA và băm đặc tả. Loại sổ `khac`, quyết định tách và giữ `t2030c` phù hợp Q3.

Ba verdict `wp2030-eloop2` đều mở `do-phu-mau`. Sau kế thừa, lớp đạt lần thứ năm và có hai chuyển tiếp liên tiếp 0/1. Hai điều kiện dừng cứng đều đúng.

### Bảng lớp lượt này

| `class_slug` | Finding | Mức mở | Nguồn | Cách kiểm đóng |
|---|---|---|---|---|
| `do-phu-mau` | f05, f06 | P2 | `8eeb6b58…` → `3657a387…` | Phân biệt loại mục, kiểm cả hai ảnh chụp, đối chiếu đủ vị trí tiêm lỗi với A1 |

Một lớp mở, hai finding mở. P0 = 0, P1 = 0, P2 = 2, P3 = 0.

| Lớp | Cuối packet cũ | Kế thừa | Sau lượt này |
|---|---:|---:|---:|
| `do-phu-mau` | 5 | 2 | **3** |
| `chung-cu-tai-hien` | 2 | 2 | 2 |
| `giao-dien-bo-bao` | 2 | 2 | 2 |
| `bat-bien-treo` | 2 | 2 | 2 |

Năm lớp một lần của `wp2030-do-lai` khớp danh sách dòng 205.

Theo Q4, hai finding cùng lớp trong lượt này chỉ tính một lần xuất hiện. **Phải dừng vá để xét lại cách làm và ghi mục sổ mới** neo `lop=do-phu-mau loai=dac_ta luot=1` trước khi tiếp tục. Chưa chạm dừng cứng của packet mới. Chưa có chuyển tiếp cùng packet để tính hội tụ.

Không xác nhận trạng thái comment GitHub, thời điểm cập nhật hay việc bị bác vì không gọi mạng.

### Windows theo ADR-0060 M3

1. Packet sửa ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`, bản vá cũng thêm dòng chứa `sys.platform` tại dòng 231.

**Chốt `required` ở bước 2.** Dừng phân loại tại đây.

`full_mutant_audit` cũng `required` theo M9 vì thay đổi tệp Python dưới `ops/`.

## 6. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Preflight, băm, hai nền, cây kỳ vọng, kiểm kê, năm ca đích, ba phiên bản Python cho ca mới, 46/46 đột biến ghim, sáu phản chứng cũ |
| `passed` | `ruff 0.17.8 check --no-cache --select F ops/ci_duong_nhanh_test.py` rc 0, Ruff contract `3 []` rc 0, `doctrine-scan` sạch 21 tệp rc 0 |
| `failed` | f05 và f06 |
| `failed` | Bare Ruff F trên `scripts/tl.py` rc 1, 12 F821 có sẵn trên cùng blob ở B và SHA đặc tả, ngoài write set |
| `skipped` | Không có phép đo skipped được tính đạt |
| `not_run` | Full suite, trọn 734 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE và nghiệm thu trên T có lease |

Môi trường Linux `6.18.44-fc-v5796`, Python 3.13.18, sandbox `workspace-write`. Reviewer `openai_codex / codex_cli / machine`, phiên độc lập `3242f3e3293546e992c6592927f61e93`. Chưa có receipt hoàn tất để xác minh độc lập model phục vụ và effort.

HEAD và tree cuối lượt giữ nguyên. `git diff --exit-code`, `git diff --cached --exit-code` rc 0, không có tệp untracked hay ignored mới được ghi nhận. Thư mục `.codex/` rỗng do môi trường cung cấp. Mọi bản thử và script phản chứng nằm ngoài checkout. Không commit, ghi GitHub hay gọi mạng.

## 7. Bản ghi `verdict_lop.v1`

Đã xuất tại:

`/tmp/tmp.xNdLcZXCVj/dac_ta-1.json`

SHA-256:

`707eb98d399ff33f3f620391fa90ed9c223d417b168ec768248fcab3fd1023be`

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  /tmp/tmp.xNdLcZXCVj/dac_ta-1.json
```

Rc 0.

```text
kiem-verdict HỢP LỆ: wp2030-eloop3 dac_ta-1 ket_luan=changes_requested
```

`doi_chieu` trong JSON để rỗng đúng Q5 cho lượt đầu packet mới. Phân loại f05 của packet tiền nhiệm đã ghi ở mục 1.

KET_LUAN: changes_requested
