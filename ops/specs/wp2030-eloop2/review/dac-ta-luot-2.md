# Review đặc tả `wp2030-eloop2` r2 — lượt 2

**Kết quả `changes_requested`.** Còn một finding P2 thuộc lớp `do-phu-mau`. Ba phản chứng của lượt trước đều đã bị bắt. Tuy nhiên, `t2030c` vẫn có thể báo xanh sai ngay trong danh sách đóng các phép so của r2.

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `ops/specs/wp2030-eloop2/review/dac-ta-luot-1.md`, SHA `639bdde5929191070d50080ffeaef40c3a79ecb0`.

| Finding | class_slug | Phân loại | Bằng chứng |
|---|---|---|---|
| f05 | `do-phu-mau` | **VÁ HỜ** | Ba phản chứng cũ bị giết. Bốn đột biến bổ sung cùng lớp vẫn sống, thuộc ba biểu hiện của phép quan sát trong `t2030c`. |

### Chạy lại đúng ba phản chứng cũ

Thư mục bằng chứng `/tmp/rev2030.BL7wHv`.

```bash
cd /tmp/rev2030.BL7wHv/b
PYTHONPATH=ops python3 -B ../mut.py old
PYTHONPATH=ops python3 -BWignore ../fixture.py
```

Hai lệnh đều rc 0. Tôi tiêm lỗi trên fixture thật tại `d07`, mắt 25, và chạy các đột biến E29–E31 tương ứng.

| Phản chứng | Bản ghim | Đột biến | Ca kiểm r2 |
|---|---|---|---|
| `ret` — trả về `PermissionError` | Đỏ, có `DirEntry.is_dir (la)` | Đạt giả | `t2030a`, GIẾT rc 3 |
| `close` — xoá `filename` của EIO khi đóng | Ngoại lệ errno 5, đủ đường | errno 5, `filename=None` | `t2030a`, GIẾT rc 3 |
| `recheck` — chạy lại chốt khi gặp ELOOP của `os.walk` | Đỏ, 5 lần mở | Đạt giả, 6 lần mở | `t2030c`, GIẾT rc 3 |

R2 đã sửa được cả ba biểu hiện cụ thể của lượt 1. Lớp chưa đủ điều kiện đóng theo PROTOCOL §8.3 vì vẫn còn biểu hiện cùng cơ chế trong phạm vi nghiệm thu.

### Đồng nhất đoạn vá

Dùng `git show 639bdde:ops/specs/wp2030-eloop2/ban-va.patch` và Python so byte với bản ghim r2 và bản của `wp2030-eloop` r3. Kết quả rc 0.

| Đoạn so | Kết quả |
|---|---|
| `goi_lai_khi_eloop_oan`, `_Muc`, `_LuotQuet`, `boc_os` | 2.265 byte, giống nhau |
| Đoạn dùng trong `t20zn`, kèm ngữ cảnh và dòng trống | 634 byte, giống nhau |

Tái dùng kết quả hành vi trước cho phần này, gồm thứ tự đọc và đóng, 16 lời gọi thêm tại mắt 41, TREO sớm và giới hạn khi `is_dir` cùng `stat` liên tục gặp ELOOP. Ba phản chứng cũ đã được chạy lại độc lập như trên.

## 2. Finding còn mở

### f05 — P2 — `do-phu-mau`

**Vị trí**

- `ops/specs/wp2030-eloop2-r2.md:39–41,75–83,121`
- `ops/specs/wp2030-eloop2/ban-va.patch:223–240,244–263`

Phép quan sát của `t2030c` làm mất dữ liệu đầu vào, trạng thái đỏ và trạng thái thực của khối bọc. Cả ba đều thuộc những phép so được r2 cam kết.

### Bằng chứng tự đo

```bash
cd /tmp/rev2030.BL7wHv/b
PYTHONPATH=ops python3 -B ../observe.py
PYTHONPATH=ops python3 -B ../extra.py
PYTHONPATH=ops python3 -B ../scope.py
```

Cả ba lệnh hoàn tất rc 0. Mã thoát từng ca con được ghi riêng.

| Đột biến bổ sung | `t2030c` hiện tại | Sau sửa thử phép quan sát |
|---|---:|---:|
| `walk` | 0 | 3 |
| `stat` | 0 | 3 |
| `empty` | 0 | 3 |
| `scope` | 0 | 3 |
| Đối chứng không đột biến | 0 | 0 cho sửa thử `extra.py` |

`walk` và `empty` còn đạt cả năm ca nhắm đích. `scope` đạt cả `t20zn` và `t2030c`.

#### Biểu hiện 1 — Bỏ mất các dòng lỗi thật

`ban-va.patch:223–240`.

A1 cam kết thử **từng dòng lỗi thật** đứng một mình, trước và sau dòng đúng.

Đo bằng `observe.py` cho thấy chốt thật sinh 13 dòng lỗi ở các lượt tiêm. `hong.update(...)` dùng nơi gọi làm khoá nên chỉ giữ lại 4 dòng.

| Nơi gọi | Dòng sinh ra | Dòng giữ lại |
|---|---:|---:|
| `os.walk` | 4 | 1 |
| `os.stat` | 4 | 1 |
| `DirEntry.is_dir (la)` | 3 | 1 |
| `os.stat (la)` | 2 | 1 |
| **Tổng** | **13** | **4** |

Ca thực tế chạy 53 ô. Những dòng lỗi ở gốc, `/a` và các đường khác đã bị ghi đè.

Hai đột biến bổ sung chạy lại chốt khi nhận ELOOP từ `os.walk` hoặc `os.stat` trên đường không kết thúc bằng `/l`. Cả hai đều sống vì mẫu còn lại của hai nơi gọi này kết thúc bằng `/l`.

Sau khi giữ các dòng lỗi phân biệt theo toàn bộ nội dung, cả hai bị giết rc 3. Nhật ký cho thấy nhánh `xuoi` gọi chốt hai lần.

Đây là vi phạm trực tiếp A1 và phép so số lần gọi, ngay trên đầu vào mà chính ca đã sinh ra.

#### Biểu hiện 2 — Nhầm trạng thái đỏ với đạt

`ban-va.patch:255–262`.

Ca dùng `ra = ""` để biểu diễn đạt. Khi bắt `TinHieuChotCa`, ca lấy phần trước dấu `:` của thông điệp làm kết quả.

Đột biến `empty` thêm điều kiện sau phép kiểm cũ của `t20zn`:

```python
bang(not nguoc or pd[0][1].count("/l") >= 21, "")
```

Với ô đối chứng của `t2030c`, nhánh `nguoc` nhận dòng TREO hai mắt và phát tín hiệu đỏ với thông điệp rỗng. Ca lại ghi nhận `ra == ""`, giống trạng thái đạt.

| Ca | rc |
|---|---:|
| `t2030a` | 0 |
| `t2030b` | 0 |
| `t2030c` | 0 |
| `t20zn` | 0 |
| `t98b` | 0 |

Đây là thay đổi điều kiện đạt ngay trong ô đối chứng thuộc A1. Khi tách trạng thái đỏ ra khỏi chuỗi thông điệp, `t2030c` giết đột biến rc 3.

#### Biểu hiện 3 — Ghi nhận sai phạm vi `boc_os()`

`ban-va.patch:244–254`.

`boc_gia()` đánh dấu đang ở trong khối trước `yield`, rồi gọi `dang_boc.clear()` sau `yield`. Khi ngoại lệ đi qua `yield`, thao tác xoá dấu không được thực hiện.

Đột biến `scope` mô phỏng đường xử lý ngoại lệ:

```python
try:
    with boc_os():
        raise OSError("fallback")
except OSError:
    pd = phan_dong(m.kiem_symlink_treo_ca_cay(kho))
```

Cả hai lần gọi chốt đều nằm ngoài khối bọc. Kết quả đo:

- `t20zn` rc 0.
- `t2030c` rc 0.
- Sau khi dùng `try/finally` và `pop()` trong `boc_gia`, `t2030c` rc 3, ghi nhận `trong vo boc [[], []]`.

Phép so này nằm trực tiếp trong danh sách đóng ở dòng 81 của đặc tả.

### Đề nghị sửa theo lớp

Giữ nguyên đoạn xử lý ELOOP đã ghim. Sửa cách quan sát trong `t2030c`:

1. Giữ mọi dòng lỗi thật phân biệt theo nội dung. Kiểm tập nơi gọi độc lập với danh sách đầu vào.
2. Biểu diễn kết quả bằng trạng thái đạt/đỏ riêng và tên nhánh riêng. Thông điệp rỗng vẫn phải được nhận diện là đỏ.
3. Quản lý trạng thái khối bọc bằng `try/finally`, ghép đúng mỗi lần vào với một lần ra.
4. Thêm đột biến hồi quy tương ứng vào A2 và cập nhật kiểm kê, băm, bản vá ghim.

Các sửa thử đều thực hiện trong thư mục tạm, không chạm checkout. Chúng đã bắt được bốn đột biến trên. Chưa chạy toàn bộ gate trên phương án sửa thử.

**Lý do P2:** nghiệm thu A1 có thể xanh giả và lời khai về những phép so thực hiện được chưa đúng. A4 vẫn chặn cây ứng viên khác bản ghim, nhưng không chữa được sai lệch giữa lời hứa của A1 và hành vi ca kiểm.

## 3. Đánh giá danh sách đóng

### (a) Phạm vi có đủ cho yêu cầu chủ kho không?

**Có**, xét cùng A4 và phạm vi của yêu cầu đã cấp.

Bản vá chỉ thay tệp test, giới hạn gọi lại tại nơi còn errno, giữ điều kiện cũ của `t20zn` và giữ chốt thật nguyên vẹn. A4 khoá nội dung cây kỳ vọng. Ba nhóm ca kiểm bao phủ các thuộc tính chính cần bảo vệ cho lần sửa sau.

Tôi không yêu cầu mở rộng sang nhiều điểm lỗi đồng thời, đường trên 41 mắt hoặc mọi đột biến có thể nghĩ ra. Các giới hạn này không tạo finding riêng.

### (b) Các phép so có được thực hiện đúng không?

| Ca | Phép đo | Đánh giá |
|---|---|---|
| `t2030a` | 1.127.376 ô, 129 errno khác ELOOP, chín nơi gọi, hai dạng `filename` | Đạt trong phạm vi đã kiểm |
| `t2030b` | 461 vị trí, 1.383 lượt tiêm có bọc, kết quả và nhật ký | Đạt trong phạm vi đã kiểm |
| `t2030c` | 53 ô thực chạy, kiểm kết quả, số lần gọi và phạm vi bọc | **Chưa đạt**, f05 |

Phân bố nhật ký `t2030b` do `observe.py` đo:

| Nơi gọi | Số vị trí |
|---|---:|
| `stat` | 78 |
| `lstat` | 1 |
| `scandir` | 76 |
| `is_dir` | 77 |
| `next` | 153 |
| `close` | 76 |
| **Tổng** | **461** |

### Năm ca nhắm đích và 37 đột biến ghim

```bash
cd /tmp/rev2030.BL7wHv/b
PYTHONPATH=ops python3 -B ../mut.py all
```

Rc 0. Nhật ký `/tmp/rev2030.BL7wHv/mut.log`.

| Phép đo | Kết quả |
|---|---|
| Python 3.13.18, `t2030a/b/c`, `t20zn`, `t98b` | 5/5 rc 0 |
| Python 3.11.18 và 3.12.3, ba ca mới | 6/6 rc 0 |
| E1–E23, E25–E30 | 29/29 GIẾT tại `t2030a` |
| E24 | 1/1 GIẾT tại `t2030b` |
| E31–E37 | 7/7 GIẾT tại `t2030c` |

**37/37 GIẾT**, từng ca đột biến rc 3. Tên và ca đích khớp bảng A2. Không có timeout được tính là GIẾT.

### Phân loại các đột biến bổ sung

| Đột biến | Kết quả | Phân loại |
|---|---|---|
| `walk`, `stat` | Sống | Bỏ lọt đầu vào A1 và sai số lần gọi |
| `empty` | Sống | Sai phép so đạt/đỏ |
| `scope` | Sống | Sai phép so phạm vi bọc |
| `outside` — ngừng gọi lại trên 41 mắt | Sống cả năm ca | Ngoài danh sách, tương đương trên fixture Linux |
| `filename2` — sửa trường ngoại lệ | `t2030a` giết rc 3 | Đúng phép so trường ngoại lệ |
| `order` — đóng hai lần | `t2030a/b` giết rc 3 | Đúng phép so số lần gọi và nhật ký |

`filename2` sống ở riêng `t2030b` trong phép thử này vì đột biến đặt ở hàm gọi lại, không đổi ngoại lệ thoát ra trên những đường đã đo. `t2030a` bắt đúng vi phạm. Không tính thành finding khác.

## 4. Bản vá, cây kỳ vọng và số liệu

### Preflight

| Thuộc tính | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Reviewed SHA | `37e76c5a19e9cf1796cce5025934b6cdb48d6bb1` |
| Reviewed tree | `c3aa1cc64e6470e74442578f3801910985147968` |
| Checkout | Detached HEAD, sạch đầu và cuối lượt |
| Revision / generation | 2 / 1 |
| Review Class | `sensitive`, khớp classifier |
| Effective write set dự kiến | `ops/ci_duong_nhanh_test.py` |
| Provider / surface / transport | `openai_codex / codex_cli / machine` theo `run.json` |
| Model | GPT-6 theo danh tính phiên, chưa có biên nhận hoàn tất để đo model/effort |
| Môi trường | Linux `6.18.44-fc-v5796`, Python 3.13.18 |

Đây là review đặc tả trước lease. Không cấp quyền thi công.

### Băm và định danh

| Hiện vật | Giá trị đã xác minh |
|---|---|
| Đặc tả r2 | `ef24373bee896293249ddeb550468e7c8a177fa4647650177324127db7fb84d7` |
| Đặc tả r1 | `1da4f7641fe5ac1455507640efa126927afd6b14fe3afff8b752f3e0987b474d` |
| Bản vá ghim | `e1ed94f0bd29d0179ca34a46c056f074ba71d09749e60b48c9576ef23c364956` |
| Dòng đổi | `d9d144e0850afb422ab9b1e74e58ab962078f4613e2f8f582ef96d5ad02d0e36` |
| Blob test tại B | `f6cdcdd0d30ecb6c1db6e440f4ef3995088cc265` |
| Blob chốt tại B | `c3e7944c742825350f338f79325ef394dbf07bc5` |
| Blob test sau vá tại B | `12c7a28aeafa55a21cdda09b18705ae623d12623` |

Hai OID khai ADR-0055 và ADR-0053 đều có tệp ADR ở commit được khai, chưa có ở cha thứ nhất, và nằm trên first-parent của `origin/master` cục bộ. Ba phép kiểm tương ứng rc 0, 128, 0. Kho không shallow. Không fetch theo chỉ thị offline.

### Hai nền và cây kỳ vọng

Dựng bản sao bare cục bộ ngoài checkout, sau đó dùng worktree và index tạm độc lập.

```bash
export D=/tmp/rev2030.BL7wHv
export P="$PWD/ops/specs/wp2030-eloop2/ban-va.patch"
bash "$D/check.sh"
```

Rc 0 trong lượt dựng và đo ban đầu.

| Nền | Tree kỳ vọng sau vá |
|---|---|
| `f9b3c4846e1c22e6e4a209c28be8b9bc397676a3` | `d9c77c8f309369c27792babcbca7462b084f78f0` |
| `2856e874792548aa388e255fc1ac7dc3dfac2d86` | `dfbd8abcba5d64878931d22677290853b69263a3` |

Trên cả hai nền:

- `git apply --3way --index` rc 0, không có mục unmerged.
- Hai cách dựng cho cùng tree OID trên từng nền.
- Băm dòng đổi khớp.
- Đúng một tệp, `+288/-1`, dưới trần ADR-0053.
- `git diff --check` rc 0.
- Ruff `--select F` sạch trước và sau vá.

`doctrine-scan --root .` trên cây thử tại B rc 0, quét 21 tệp, 0 chỗ chép doctrine.

### Đối chiếu số liệu

```bash
cd /tmp/rev2030.BL7wHv/b
PYTHONPATH=ops python3 -B ../data.py \
  /tmp/claude-0/s/152083527211/scratchpad/rvma30
```

Rc 0.

| Nội dung | Kết quả đối chiếu |
|---|---|
| Kiểm kê B | 148 ca, 688 đột biến |
| Kiểm kê bản thử | 151 ca, 725 đột biến |
| Chênh lệch | Đúng 3 ca, 37 đột biến, giữ tên ca cũ và danh sách đột biến cũ cùng ca đích |
| `ca.txt` | 151 tên khớp kiểm kê, mỗi dòng rc 0 |
| `ban-moc.log` | 10/10 đỏ, 8 lượt ELOOP trực tiếp, 2 lượt chỉ mất errno, tối thiểu 181 mount |
| `ban-thu.log` | 30/30 đạt, tối thiểu 328 mount |
| 104 tệp `o.mnt*` | 104 đỏ, 69 dòng `os.walk`, 60 `os.stat`, 69 mất errno |
| Lượt có mất errno | 54/104 |
| Miền 198 đường lỗi | 21–40 mắt |
| Tám ca symlink khác | Mỗi ca có sáu tệp đầu ra rỗng |
| `phu39.txt` | 53 dòng GIẾT, đối chứng và `next_lai` sống |

Các số liệu trên khớp đặc tả. Nhật ký của người soạn là bằng chứng lịch sử. Tôi không chạy lại mount, toàn bộ 151 ca hay toàn bộ 53 đột biến bổ sung của người soạn.

Nguồn nhân cục bộ `n-v7.4.c:2711` có thao tác đặt lại `total_link_count` mà bản `n-v7.3.c` không có tại vị trí tương ứng. Chưa xác minh backport Ubuntu hay nguyên nhân trực tiếp của lần đỏ CI gốc.

## 5. ADR-0069, bảng lớp và hội tụ

### Bảng lớp lượt 2

| class_slug | Finding / biểu hiện | Mức cao nhất mở | Nguồn | Cách vá chung và phép đóng |
|---|---|---|---|---|
| `do-phu-mau` | f05, ba biểu hiện, bốn đột biến sống | P2 | Lượt 1 `639bdde5929191070d50080ffeaef40c3a79ecb0` → lượt 2 `37e76c5a19e9cf1796cce5025934b6cdb48d6bb1` | Giữ đủ dòng lỗi, tách trạng thái đỏ, dọn dấu bọc trong `finally`. Chạy lại đối chứng, E29–E31, `walk`, `stat`, `empty`, `scope` và toàn bộ A2. |

**Một lớp mở, một finding P2, ba biểu hiện.** Không có P0, P1 hoặc P3 mở.

### Đếm lịch sử

Đã đọc các JSON `verdict_lop` của ba packet và áp quy tắc kế thừa Q3.

| Lớp | Cuối `wp2030-eloop` sau kế thừa | Đầu packet này | Sau lượt 1 | Sau lượt 2 |
|---|---:|---:|---:|---:|
| `do-phu-mau` | 5 | 2 | 3 | **4** |
| `chung-cu-tai-hien` | 3 | 2 | 2 | 2 |
| `giao-dien-bo-bao` | 3 | 2 | 2 | 2 |
| `bat-bien-treo` | 2 | 2 | 2 | 2 |

Năm lớp chỉ xuất hiện một lần ở `wp2030-do-lai` đúng như đặc tả.

Bản chép `so6.md` có 12 khoá, đúng packet, revision, SHA và băm r1, có neo `lop=do-phu-mau loai=dac_ta luot=1`. Thời điểm khai `09:35:03Z` sau verdict lượt 1 `09:15:13Z`. Theo dữ kiện được cấp, sổ đã đăng. Không gọi mạng để kiểm độc lập `created_at`, `updated_at` và tình trạng bị bác của comment.

Lượt này là lần xuất hiện thứ tư sau kế thừa. Theo Q4, **phải dừng vá để xét lại cách làm và ghi mục sổ mới**, neo đúng:

```text
lop=do-phu-mau loai=dac_ta luot=2
```

Sổ lượt 1 không thay thế sổ lượt 2. Chưa chạm lần xuất hiện thứ năm. Nếu lớp tiếp tục xuất hiện ở lượt kế tiếp thì áp dừng cứng và tách theo Q3.

### Hội tụ

- U = `{do-phu-mau}`.
- F = `∅`.
- Tỷ lệ lượt 1 → lượt 2 là **0/1 = 0%**.
- Chưa có hai chuyển tiếp liên tiếp dưới 50% trong packet này.
- Đã có hai revision qua review, còn một revision thông thường theo Q2.

`kiem-lop` chưa có trong `packet_loop.py` của checkout này. Đếm lớp và hội tụ thực hiện thủ công theo ADR-0069.

### Windows theo ADR-0060 M3

1. Packet sửa ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`. Bản vá cũng thêm dòng chứa `sys.platform`.

**Chốt `required` tại bước 2.** Dừng phân loại tại đây.

`full_mutant_audit` cũng `required` theo M9 vì thay đổi tệp Python dưới `ops/`.

## 6. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Preflight, băm, hai nền, cây kỳ vọng, kiểm kê, Ruff F, doctrine-scan, năm ca nhắm đích, ba phiên bản Python, 37/37 đột biến ghim, ba phản chứng cũ, kiểm JSON |
| `failed` | f05, bốn đột biến bổ sung sống trong phạm vi A1 |
| `skipped` | Không có phép đo skipped nào được tính đạt |
| `not_run` | Full suite, trọn 725 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE và nghiệm thu trên T có lease |

Đầu và cuối lượt cùng HEAD/tree. `git diff`, `git diff --cached` và trạng thái checkout sạch, rc 0. Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

## 7. Bản ghi `verdict_lop.v1`

Đã xuất tại:

`/tmp/rev2030.BL7wHv/dac_ta-2.json`

SHA-256 `7558067c8bf6d7aeca7e2f7b32edb3b5e148d9d91d7004dd16af8e263548bf14`.

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  --truoc ops/specs/wp2030-eloop2/review/verdict_lop/dac_ta-1.json \
  /tmp/rev2030.BL7wHv/dac_ta-2.json
```

Rc 0, `kiem-verdict HỢP LỆ: wp2030-eloop2 dac_ta-2 ket_luan=changes_requested`.

JSON giữ `id=f05`, `class_slug=do-phu-mau`, nhãn đối chiếu `VÁ HỜ` và một lớp mở P2.

KET_LUAN: changes_requested
