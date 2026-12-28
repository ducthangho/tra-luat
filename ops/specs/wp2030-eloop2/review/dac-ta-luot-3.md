# Review đặc tả `wp2030-eloop2` r3 — lượt 3

**Kết luận: `changes_requested` — còn 1 P2, lớp `do-phu-mau`.**

Cả bốn phản chứng của lượt trước đã được xử lý. Tuy nhiên, `t2030c` vẫn có thể đạt khi chốt chạy hai lần trên chuỗi xuôi và không chạy trên chuỗi ngược. Phép so này thuộc danh sách đóng mà đặc tả cam kết.

Theo ADR-0069 Q4, packet đã chạm điều kiện dừng cứng.

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Lớp | Mức | Phân loại |
|---|---|---|---|
| f05 | `do-phu-mau` | P2 | **VÁ HỜ** |

Nguồn lượt 2 là `37e76c5a19e9cf1796cce5025934b6cdb48d6bb1`.

Tôi chạy lại đúng bốn đột biến từ script phản chứng của lượt 2 trên cây thử r3.

```bash
cd /tmp/tmp.70IfwFFQAO/b
PYTHONPATH=ops python3 -B ../old.py
```

| Đột biến | r2 | r3 tự đo | Bằng chứng r3 |
|---|---:|---:|---|
| Đối chứng | 0 | 0 | Đạt |
| `walk` | 0 | 3 | Phát hiện gọi chốt thêm |
| `stat` | 0 | 3 | Phát hiện gọi chốt thêm |
| `empty` | 0 | 3 | Ghi nhận đỏ dù thông điệp rỗng |
| `scope` | 0 | 3 | Ghi nhận độ sâu `[0, 0]` |

Bốn biểu hiện cũ đã đóng. Cùng cơ chế quan sát sai vẫn tồn tại ở phép xác định nhánh, có trên cả r2 và r3. Theo PROTOCOL §8.3, chưa đủ điều kiện đóng lớp.

### Đối chiếu byte với r2

`cmp` rc 0 sau khi loại dòng metadata hunk có số dòng thay đổi.

| Thành phần | Kết quả |
|---|---|
| `goi_lai_khi_eloop_oan` | Y nguyên |
| `_Muc` | Y nguyên |
| `_LuotQuet` | Y nguyên |
| `boc_os` | Y nguyên |
| Chỗ dùng trong `t20zn` | Y nguyên |
| `t2030a`, `t2030b` | Y nguyên |

Phần vá chung của `wp2030-eloop` r3 và ba revision `wp2030-eloop2` có cùng SHA-256 khi trích các dòng 9–63 và 71–75 của bản vá.

`98d1ee24d42c7d3dbe9e1241b6c6298056dc4d3d3d3871c2600ecc4d8cb42399`

Tái dùng kết quả hành vi đã kiểm ở lượt trước cho phần này, gồm thứ tự đọc và đóng, ELOOP thật tại mắt 41 và giới hạn TREO sớm khi `is_dir` cùng `stat` liên tục gặp ELOOP.

## 2. Finding còn mở

### f05 — P2 — `do-phu-mau`

**`t2030c` tự suy ra nhánh theo số lần gọi nên có thể nghiệm thu xanh giả.**

Vị trí:

- `ops/specs/wp2030-eloop2-r3.md:84`
- `ops/specs/wp2030-eloop2-r3.md:124`
- `ops/specs/wp2030-eloop2/ban-va.patch:248–253,271–274`

Đặc tả cam kết so dãy nhánh đã gọi chốt. Chốt giả hiện ghi nhận:

```python
nhanh = [*dau, "thua"][min(len(goi), 2)]
goi.append((nhanh, sau[0]))
```

Hai lần gọi đầu luôn được gắn nhãn `xuoi`, `nguoc`, bất kể cây thực tế truyền qua `kho`. Chính dãy nhãn này lại được dùng để chọn kết quả giả và đối chiếu với dãy mong đợi.

### Bằng chứng tự đo

```bash
cd /tmp/tmp.70IfwFFQAO/b
PYTHONPATH=ops python3 -B ../branch.py
PYTHONPATH=ops python3 -B ../more.py

cd /tmp/tmp.70IfwFFQAO/b2
PYTHONPATH=ops python3 -B ../prior.py
```

Tôi tạo hai phản chứng.

- `sorted` dựng symlink bằng `zip(sorted(ten), sorted(ten)[1:])`, khiến cả hai fixture đều xuôi.
- `both` bỏ đảo `ten` và cho điều kiện TREO nhận đầu chuỗi của một trong hai hướng. Cả hai lượt thực tế đều chạy xuôi.

| Bản thử | `t20zn` | `t2030c` | `t2030c` khi quan sát hướng thật |
|---|---:|---:|---:|
| Đối chứng | 0 | 0 | 0 |
| `sorted` | 3 | **0** | 3 |
| `both` | **0** | **0** | 3 |

`both` còn đạt cả năm ca nhắm đích với rc 0 trên r3. Hai phản chứng cũng lọt `t2030c` của r2.

Khi thay phép suy nhánh bằng quan sát symlink trong fixture trên bản sao tạm, nhật ký thực tế của cả hai phản chứng là:

```text
[('xuoi', 1), ('xuoi', 1)]
```

Đây là vi phạm trực tiếp phép so dòng 84. Phản chứng `both` đồng thời cho thấy `t20zn` có thể xanh cùng lúc. A4 vẫn bảo vệ nội dung bản vá hiện tại, nhưng lời cam kết về khả năng phát hiện hồi quy của `t2030c` chưa đúng.

**Đề nghị sửa theo lớp:** xác định hướng bằng dữ kiện độc lập từ fixture mà chốt nhận, chẳng hạn kiểm tra hai đầu chuỗi và hướng liên kết. Dùng hướng quan sát được cho cả việc chọn kết quả giả và nhật ký. Thêm phản chứng hai lượt cùng hướng, giữ các phép so độ sâu, số lần vào khối, kết quả và ngoại lệ.

## 3. Đánh giá danh sách đóng

### (a) Phạm vi có đủ cho yêu cầu chủ kho không?

**Có.** Với A4 ghim toàn bộ nội dung, phạm vi kiểm đã chọn đủ cho yêu cầu sửa riêng ca test, gọi lại có giới hạn và có ca kiểm cùng đột biến.

Không cần mở rộng sang nhiều vị trí lỗi đồng thời, đường trên 41 mắt hoặc thay đổi chốt thật. Các giới hạn này đã được công bố.

### (b) Từng phép so có được thực hiện đúng không?

| Ca | Phạm vi tự kiểm | Kết quả |
|---|---|---|
| `t2030a` | 1.127.376 ô theo miền errno của máy, chín nơi gọi, hai trạng thái filename | Đạt |
| `t2030b` | 461 vị trí nhật ký, 1.383 phép thử chèn lỗi | Đạt |
| `t2030c` | 169 ô, 23 dòng lỗi thật khác nhau | **Không đạt phép so dãy nhánh** |

Nhật ký `t2030b` gồm 153 lần `next`, 78 `stat`, 77 `is_dir`, 76 `scandir`, 76 `close` và 1 `lstat`.

`t2030c` đã quan sát đúng trạng thái đạt/đỏ/ném, độ sâu, tổng số lần vào khối và ngoại lệ chốt trong những phản chứng đã thử.

### Năm ca nhắm đích và 42 đột biến ghim

Chạy bằng `--mot-ca` trên cây thử từ B.

| Ca | rc trên Python 3.13 |
|---|---:|
| `t2030a` | 0 |
| `t2030b` | 0 |
| `t2030c` | 0 |
| `t20zn` | 0 |
| `t98b` | 0 |

Ba ca mới cũng đều rc 0 trên Python 3.11 và 3.12.

```bash
PYTHONPATH=ops python3 -B ../check.py
PYTHONPATH=ops python3 -B ../audit.py
```

Hai lệnh rc 0. Bộ chạy đột biến trả `(42, [])`. Kiểm riêng từng kết quả cho thấy:

| Ca đích | Số đột biến bị giết | rc con |
|---|---:|---:|
| `t2030a` | 29/29 | 3 |
| `t2030b` | 1/1 | 3 |
| `t2030c` | 12/12 | 3 |
| **Tổng** | **42/42** | |

### Phân loại phản chứng bổ sung

| Đột biến | Kết quả | Phép so liên quan |
|---|---|---|
| `sorted`, `both` | **Sống** | Trong danh sách, sai dãy nhánh |
| Bọc hai lớp | Giết, rc 3 | Độ sâu và số lần vào |
| Ném bản sao ngoại lệ | Giết, rc 3 | Đúng đối tượng ngoại lệ |
| Đổi `filename2` | Giết, rc 3 | Trường ngoại lệ |
| Đóng hai lần | Giết, rc 3 | Nhật ký lời gọi |
| Ngừng gọi lại trên 41 mắt | Sống ở `t2030c` | Ngoài miền đã cam kết |
| Đọc lại iterator đã hết | Sống theo nhật ký người soạn | Tương đương trong miền đã nêu |

## 4. Bản vá, cây kỳ vọng và số liệu

### Preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | Detached HEAD |
| `reviewed_sha` | `8eeb6b585a2f7890249498a0da553843e4b42a20` |
| Tree đặc tả | `317b220eb53f68507c24af904a3958fc08e55fba` |
| Revision / generation | 3 / 1 |
| Provider / surface / transport | `openai_codex / codex_cli / machine` theo `run.json` |
| Model family | OpenAI, không đo được định danh model phục vụ cụ thể |
| Review Class | `sensitive`, khớp classifier |
| Write set | `ops/ci_duong_nhanh_test.py` |
| Môi trường | Linux `6.18.44-fc-v5796`, Python 3.13.18 |

Đây là review đặc tả, chưa cấp quyền thi công.

### Băm và định danh

Các giá trị sau đều khớp đặc tả khi đo bằng `sha256sum`, `git show` và `git rev-parse`.

| Đối tượng | Giá trị |
|---|---|
| Đặc tả r3 | `d10d5808d63b507ee8a6b4cc0ec2ec493e4ca36a39397216d49a1369345cee5c` |
| Bản vá | `74f35525f8a7f6537274e9064b3a499d8fd2f9b63d1a612f39c820cd67151557` |
| Đặc tả r2 | `ef24373bee896293249ddeb550468e7c8a177fa4647650177324127db7fb84d7` |
| Đặc tả r1 | `1da4f7641fe5ac1455507640efa126927afd6b14fe3afff8b752f3e0987b474d` |
| Blob test tại B | `f6cdcdd0d30ecb6c1db6e440f4ef3995088cc265` |
| Blob chốt tại B | `c3e7944c742825350f338f79325ef394dbf07bc5` |

Hai OID khai ADR-0053 và ADR-0055 đều đạt kiểm tra commit có tệp, cha thứ nhất chưa có và OID nằm trên first-parent của `origin/master` cục bộ. Rc tương ứng 0, 128, 0. Kho không shallow.

### Hai nền và cây kỳ vọng

Dựng worktree trong bản sao Git tạm, chạy `git apply --3way --index`, `git ls-files -u`, `git write-tree`, `git diff --cached --check` và dựng lại cây bằng index độc lập.

| Nền | Tree kỳ vọng | Apply / diff check |
|---|---|---|
| `f9b3c4846e1c22e6e4a209c28be8b9bc397676a3` | `c61a30e84c38d1047073e8cc1b82e80eb2a67d48` | 0 / 0 |
| `2856e874792548aa388e255fc1ac7dc3dfac2d86` | `f1a6149523c7d529d3e8a734c4af5c41eee7282b` | 0 / 0 |

Hai cách dựng cho cùng tree trên từng nền. Không có entry xung đột.

- Cả hai nền đổi đúng một tệp, `+304/-1`, dưới trần ADR-0053.
- Băm dòng đổi trên cả hai nền đều là `daf605f5ef6b04edf57e7d008eeee476db1c678e9ade24408453b4409f213b30`.
- `ruff check --no-cache --select F ops/ci_duong_nhanh_test.py` rc 0.
- `python3 .claude/dev/packet_loop.py doctrine-scan --root .` rc 0, sạch 21 tệp.

### Đối chiếu số liệu lịch sử

| Nội dung | Kết quả tự đếm |
|---|---|
| Kiểm kê B | 148 ca, 688 đột biến |
| Kiểm kê bản thử | 151 ca, 730 đột biến |
| Chênh lệch | Đúng 3 ca, 42 đột biến, giữ danh sách cũ và ca đích |
| `ca.txt` | 151 tên khớp, mỗi dòng rc 0 |
| `ban-moc.log` | 10/10 đỏ, 8 lượt ELOOP trực tiếp, 2 lượt mất errno, tối thiểu 181 mount |
| `ban-thu.log` | 30/30 đạt, tối thiểu 318 mount |
| 104 tệp `o.mnt*` | 104 đỏ, 69 dòng `os.walk`, 60 `os.stat`, 69 mất errno |
| Lượt có mất errno | 54/104 |
| 198 đường lỗi | 21–40 mắt |
| Tám ca symlink khác | Mỗi ca sáu tệp đầu ra rỗng |
| `phu40.txt` | 64 đột biến bị giết, đối chứng và `next_lai` sống |

Các con số khớp đặc tả. Đây là đối chiếu nhật ký của người soạn. Tôi không chạy lại mount, toàn bộ 151 ca hay toàn bộ đột biến bổ sung của người soạn.

Nguồn nhân cục bộ `n-v7.4.c:2711` có thao tác đặt lại `total_link_count` mà bản 7.3 thiếu tại vị trí tương ứng. Chưa xác minh backport Ubuntu và nguyên nhân trực tiếp của lượt CI gốc.

## 5. ADR-0069, bảng lớp và hội tụ

### Bảng lớp lượt 3

| `class_slug` | Finding / biểu hiện | Mức mở | Nguồn | Cách vá và kiểm đóng |
|---|---|---|---|---|
| `do-phu-mau` | f05, một cơ chế quan sát sai, hai phản chứng sống | P2 | Lượt 2 `37e76c5a…` → lượt 3 `8eeb6b58…` | Quan sát hướng từ fixture độc lập, chạy lại `sorted`, `both`, bốn phản chứng cũ và toàn bộ A2 |

Tổng cộng một lớp mở, một finding mở. P0 = 0, P1 = 0, P2 = 1, P3 = 0.

### Sổ xét lại và lịch sử

Hai bản chép `so6.md`, `so7.md` có đủ 12 khóa, SHA và băm đặc tả đặt trong nháy kép, đúng revision và neo:

```text
lop=do-phu-mau loai=dac_ta luot=1
lop=do-phu-mau loai=dac_ta luot=2
```

Không gọi mạng nên chưa xác minh được `created_at`, `updated_at` và tình trạng bị bác của comment. Không cấp xác nhận Q6 đầy đủ từ bản chép.

| Lớp | Kế thừa | Sau lượt 1 | Sau lượt 2 | Sau lượt 3 |
|---|---:|---:|---:|---:|
| `do-phu-mau` | 2 | 3 | 4 | **5** |
| `chung-cu-tai-hien` | 2 | 2 | 2 | 2 |
| `giao-dien-bo-bao` | 2 | 2 | 2 | 2 |
| `bat-bien-treo` | 2 | 2 | 2 | 2 |

### Hội tụ

| Chuyển tiếp | U | F | Tỷ lệ |
|---|---|---|---:|
| Lượt 1 → 2 | `{do-phu-mau}` | ∅ | 0/1 = 0% |
| Lượt 2 → 3 | `{do-phu-mau}` | ∅ | 0/1 = 0% |

**Hai điều kiện dừng cứng độc lập cùng đạt** theo ADR-0069 Q4 mục 3 và 4:

- Lớp xuất hiện lần thứ năm sau kế thừa.
- Hai chuyển tiếp liên tiếp dưới 50%.

Đã dùng ba revision qua review. Áp Q3 mục 2, dừng packet hiện tại và chuyển phần việc còn lại sang packet kế nhiệm. Không ghi thêm sổ xét lại để tiếp tục vá trên packet này.

### Windows theo ADR-0060 M3

1. Packet sửa ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`. Diff cũng thêm dòng chứa `sys.platform` tại `ban-va.patch:223`.

**Chốt `required` tại bước 2.** Dừng phân loại tại đây.

`full_mutant_audit` cũng `required` theo M9 vì thay đổi tệp Python dưới `ops/`.

## 6. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Preflight, băm, hai nền, cây kỳ vọng, kiểm kê, Ruff F, doctrine-scan, năm ca nhắm đích, ba phiên bản Python, 42/42 đột biến ghim, bốn phản chứng cũ, validator JSON |
| `failed` | f05, hai phản chứng sống vi phạm phép so dãy nhánh |
| `skipped` | Không có phép đo skipped nào được tính đạt |
| `not_run` | Full suite, trọn 730 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE và nghiệm thu trên T có lease |

HEAD và tree cuối lượt khớp đầu lượt. `git status --porcelain`, `git diff --exit-code` và `git diff --cached --exit-code` sạch, rc 0. Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

## 7. Bản ghi `verdict_lop.v1`

Đã xuất tại `/tmp/tmp.70IfwFFQAO/dac_ta-3.json`.

SHA-256:

`aaf6f72992b606bdd9228671c7a69edd79d44d8791f78633a86240d8b2508f43`

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  --truoc ops/specs/wp2030-eloop2/review/verdict_lop/dac_ta-2.json \
  /tmp/tmp.70IfwFFQAO/dac_ta-3.json
```

Rc 0.

```text
kiem-verdict HỢP LỆ: wp2030-eloop2 dac_ta-3 ket_luan=changes_requested
```

JSON giữ `id=f05`, `class_slug=do-phu-mau`, nhãn đối chiếu `VÁ HỜ` và một lớp mở P2.

KET_LUAN: changes_requested
