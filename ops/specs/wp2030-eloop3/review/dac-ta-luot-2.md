## ĐỐI CHIẾU LƯỢT TRƯỚC

**Yêu cầu sửa. Còn một finding P2 thuộc lớp `do-phu-mau`.**

Nguồn đối chiếu là r1, SHA `3657a38705956d76f1d7c1b709c59ff436ff2606`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| f05 | **VÁ SINH LỖI MỚI** | Ba phản chứng đổi loại mục đều bị bắt. Tuy nhiên, lỗi khi chụp cây có thể làm mất cả lần gọi trong nhật ký. Phản chứng mới đỏ ở r1, xanh ở r2. |
| f06 | **ĐÃ VÁ THẬT** | Đo lại 15/28 vị trí cho từng errno, khớp phạm vi A1 dòng 118. Tiêm bổ sung vào 13 vị trí còn lại không sinh dòng lỗi phân biệt mới. |

Thư mục phản chứng là `/tmp/tmp.HspoOR5Lhz`. Các lệnh dưới đây chạy trong cây thử `b` thuộc thư mục đó.

```bash
PYTHONPATH=ops python3 -B ../extra.py
PYTHONPATH=ops python3 -B ../probe.py
PYTHONPATH=ops python3 -B ../more.py
```

Cả ba lệnh rc 0.

### f05 — Phản chứng cũ

| Biến thể | rc `t2030c` r2 |
|---|---:|
| Đối chứng | 0 |
| Đổi thư mục thành symlink khi kiểm fixture | 3 |
| Đổi khi gọi chốt | 3 |
| Đổi ở cả hai thời điểm | 3 |

### f06 — Phép đếm vị trí tiêm lỗi

| Nơi gọi | Tổng vị trí | Được tiêm |
|---|---:|---:|
| `scandir` | 4 | 4 |
| `is_dir` | 5 | 5 |
| `stat` | 6 | 6 |
| `lstat` | 0 | 0 |
| `next` | 9 | 0 |
| `close` | 4 | 0 |
| **Tổng** | **28** | **15** |

ELOOP và EIO đều trúng đúng vị trí 1–15. Thu được 23 dòng lỗi phân biệt. Tiêm thêm vào phần đọc và đóng cho tám dòng đã có trong tập đó và tám lượt ngoại lệ đóng thoát ra.

## 1. Finding còn mở

### f05 — P2 — `do-phu-mau`

**`t2030c` có thể bỏ mất lần kiểm fixture hoặc gọi chốt khi chụp cây gặp lỗi.**

Vị trí:

- `ops/specs/wp2030-eloop3-r2.md:39,78,118,123`
- `ops/specs/wp2030-eloop3/ban-va.patch:222–230,268–279,305–306`

Đoạn ghi nhật ký hiện tại:

```python
nhat_ky.append((viec, chup(kho)))
```

Python thực hiện `chup(kho)` trước khi gọi `append`. Ở r2, `loi_duyet` ném lại lỗi của `os.walk`. Nếu `t20zn` bắt ngoại lệ đó rồi tiếp tục, nhật ký mất hoàn toàn lần gọi vừa xảy ra.

Đây là xanh giả trong chính phép so số lần gọi và thứ tự nhật ký mà A1 cam kết.

### Phản chứng tự đo

Trong bản sao tạm, thay lời gọi chốt của `t20zn` bằng:

```python
try:
    pd = phan_dong(m.kiem_symlink_treo_ca_cay(
        c / ten[0] / ("/".join(["l"] * 41))))
except OSError:
    pd = phan_dong(m.kiem_symlink_treo_ca_cay(kho))
```

Đường thử nằm ngay trên fixture hiện có.

```bash
PYTHONPATH=ops python3 -B ../hidden.py
PYTHONPATH=ops python3 -B ../compare.py
```

Hai lệnh rc 0. Kết quả tiến trình con:

| Phản chứng | r1 `t2030c` | r2 `t2030c` | Sau sửa thử |
|---|---:|---:|---:|
| Gọi thêm kiểm fixture ở mắt 41, bắt lỗi | 3 | **0** | 3 |
| Gọi thêm chốt ở mắt 41, bắt lỗi | 3 | **0** | 3 |
| Gọi chốt ở mắt 41 rồi dự phòng bằng gốc | 3 | **0** | 3 |

Biến thể thứ ba chạy `t20zn` thật trên r2 cho **rc 3**, với dòng `OSError[ELOOP/40] tai os.walk`. Trong khi đó `t2030c` cho rc 0.

Hai đối chứng gọi thêm trên gốc hợp lệ đều bị r2 bắt, rc 3. Điều này cô lập nguyên nhân ở thời điểm ghi nhật ký khi chụp cây thất bại.

Ở r1, `os.walk` bỏ qua lỗi duyệt nên ảnh chụp rỗng vẫn được ghi thành cây lạ. Thay đổi xử lý lỗi của r2 khiến cả lần gọi biến mất. Vì vậy tôi giữ ID f05 và phân loại **VÁ SINH LỖI MỚI**.

### Cách sửa đề nghị

Ghi nhận sự kiện trước khi bắt đầu thao tác có thể ném ngoại lệ, dùng chung cho kiểm fixture và gọi chốt. Ví dụ đã thử trong bản sao:

```python
nhat_ky.append((viec, None))
nhat_ky[-1] = (viec, chup(kho))
```

Nếu chụp thất bại, sự kiện chưa hoàn tất vẫn tồn tại và không thể bằng nhật ký kỳ vọng.

Đối chứng sau sửa thử rc 0. Cả ba phản chứng trên rc 3. Nên bổ sung đột biến cho cả hai điểm quan sát và cập nhật bản vá ghim cùng các băm ở revision tiếp theo.

## 2. Đối chiếu mã và phạm vi nghiệm thu

So phần chung của bản vá r1, r2 và `wp2030-eloop2` r3 bằng cách bỏ metadata `index`, hunk và phần từ `t2030c` trở đi.

Cả ba cho cùng SHA-256:

`367ae9d8d5efd191ed802a0864bb2c370eb90a510c2ba650e030843bdafb159a`

| Thành phần | Kết quả |
|---|---|
| `goi_lai_khi_eloop_oan`, `_Muc`, `_LuotQuet`, `boc_os` | Y nguyên |
| Chỗ dùng trong `t20zn` | Y nguyên |
| `t2030a`, `t2030b` | Y nguyên |

Tái dùng kết quả hành vi trước đây cho phần này, gồm giới hạn gọi lại, thứ tự đọc và đóng, ELOOP thật ở mắt 41 và giới hạn TREO sớm.

Phạm vi tại *Ca kiểm so những gì* đủ cho yêu cầu chủ kho khi kết hợp với A4. Finding f05 nằm ngay trong phạm vi đã cam kết.

### A1 — Các phép so

```bash
PYTHONPATH=ops python3 -B ../run.py
```

Rc 0. Các tiến trình ca dùng `--mot-ca`.

| Ca | Python 3.11, 3.12, 3.13 | Kết quả |
|---|---|---|
| `t2030a` | 0 / 0 / 0 | Đạt |
| `t2030b` | 0 / 0 / 0 | Đạt |
| `t2030c` | 0 / 0 / 0 | Đạt trên bản gốc, còn f05 |
| `t20zn` | Chạy 3.13 | 0 |
| `t98b` | Chạy 3.13 | 0 |

- `t2030a` có 1.127.376 ô trên máy đo, tương ứng 129 errno khác ELOOP.
- `t2030b` có 461 vị trí, gồm 153 lần đọc, 76 lần đóng, 78 `stat`, 77 `is_dir`, 76 `scandir` và một `lstat`.
- `t2030c` có 217 ô với 23 dòng lỗi thật phân biệt. Các nhóm đạt, fixture vô hiệu, kết quả rỗng, TREO lặp, dòng sai đứng riêng hoặc ghép hai thứ tự, ngoại lệ chốt và hai chiều fixture đều có trong lưới.

### A2 — Đột biến

**49/49 đột biến ghim bị giết**, đúng ca đích với rc 3.

| Ca đích | Số đột biến |
|---|---:|
| `t2030a` | 29 |
| `t2030b` | 1 |
| `t2030c` | 19 |

Tên và ca đích khớp bảng E1–E49.

Các đột biến tự bổ sung:

| Biến thể | rc | Đánh giá |
|---|---:|---|
| Thêm tệp khi gọi chốt | 3 | Bắt đúng sai khác cây |
| Nạp module thêm lần nữa | 3 | Bắt đúng nhật ký |
| Ném đối tượng ngoại lệ mới cùng dữ liệu | 3 | Bắt đúng định danh ngoại lệ |
| Từ chối TREO ở 20 mắt | 3 | Bắt đúng ô A1 |
| Từ chối TREO ở 19 mắt | 0 | Ngoài danh sách ô đã cam kết |
| Đảo hai toán hạng của `len(pd) == 1` | 0 | Tương đương |
| Ba biến thể mất sự kiện khi chụp cây lỗi | 0 | Phá phép so nhật ký, f05 |

## 3. Băm, cây kỳ vọng và số liệu

### Định danh

| Thuộc tính | Giá trị |
|---|---|
| `reviewed_sha` | `764bee5daef3bed072e1fc507bd033507b917de2` |
| Tree đặc tả | `06aeec3ecbfb3b20f5bf7cdd2b3c8eca68681694` |
| Revision / generation | 2 / 1 |
| B | `0880408e1f24dc91027d0df2446ce6c5e166eb26` |
| Review Class | `sensitive`, classifier xác nhận |
| Write set | `ops/ci_duong_nhanh_test.py` |

Các băm tự đo đều khớp.

| Hiện vật | SHA-256 |
|---|---|
| Đặc tả r2 | `d2723f0f59a7abf3e6933d3a7584107c197bc997c60f5e901c47dff47ad34d6f` |
| Đặc tả r1 | `b2cdff3d8db7960ce26f6a2b4fcf1d4dd07e31f01fc775632dffbf03bc450f46` |
| Đặc tả tiền nhiệm r3 | `d10d5808d63b507ee8a6b4cc0ec2ec493e4ca36a39397216d49a1369345cee5c` |
| Bản vá r2 | `2dfda1c7af0c7be63a9ab98c5c06dc7150678ee6be9385b73f6b990547e8a81d` |
| Dòng đổi | `1320cc9bcea95ccbe6d85974e71d2d63827ca6cf43a6ae283b83d95ea97bbdc3` |

Hai blob tại B khớp dòng 34 của đặc tả.

### Cây kỳ vọng

Dựng trong bản sao Git tạm bằng `git apply --3way --index`, `git write-tree`, sau đó dựng lại bằng index độc lập và `git apply --cached`.

| Nền | Tree kỳ vọng | Apply / check |
|---|---|---|
| `0880408e1f24dc91027d0df2446ce6c5e166eb26` | `379639f1a849b2509970f359ec1a067dd416e880` | 0 / 0 |
| `2856e874792548aa388e255fc1ac7dc3dfac2d86` | `7854ad44e55fe86bcef497fa01bc4266d24926a1` | 0 / 0 |

Mỗi nền cho cùng tree qua hai cách dựng, không có entry xung đột. Cả hai đúng một tệp, `+343/-1`, cùng băm dòng đổi.

Hai OID ADR-0053 và ADR-0055 qua ba phép kiểm cục bộ với rc 0, 128, 0. Clone không shallow. Không fetch theo chỉ thị. Kích thước nằm dưới trần 6 tệp, 450 dòng thêm của ADR-0053.

### Kiểm kê và nhật ký người soạn

`python3 -B /tmp/tmp.HspoOR5Lhz/measure.py` rc 0.

| Phép đo | Kết quả |
|---|---|
| Ca tại B → bản thử | 148 → 151 |
| Đột biến tại B → bản thử | 688 → 737 |
| `ca.txt` | Khớp 151 tên, tất cả ghi rc 0 |
| `ban-moc.log` | 10/10 đỏ, 8 ELOOP trực tiếp, 2 chỉ mất errno, tối thiểu 181 mount |
| `ban-thu.log` | 30/30 đạt, tối thiểu 339 mount |
| `o.mnt*` | 104/104 đỏ |
| Dòng lỗi | 69 `os.walk`, 60 `os.stat`, 69 `is_dir` mất errno |
| Lượt mất errno | 54/104 |
| Đường lỗi | 21–40 mắt |
| Tám ca symlink khác | Mỗi ca sáu đầu ra rỗng |
| `phu43a.txt`, `phu43b.txt` | 85 tên bị giết, đối chứng và `next_lai` sống |

`va43.patch` khớp băm bản vá r2. Nguồn nhân cục bộ `n-v7.4.c:2711` có thao tác đặt lại bộ đếm mà bản 7.3 thiếu tại vị trí tương ứng. `job1.log:2011` không ghi errno.

Không chạy mount hoặc umount.

## 4. ADR-0069 và bảng lớp

Bản chép `so8.md` khớp packet tiền nhiệm, revision 3, SHA và băm đặc tả. Lịch sử `wp2030-eloop2` xác nhận lần xuất hiện thứ năm của `do-phu-mau` và hai chuyển tiếp liên tiếp 0/1. Quyết định tách có căn cứ.

`so9.md` có đủ 12 khóa, đúng packet, r1, SHA, băm, loại `xet_lai_cach_lam` và neo `lop=do-phu-mau loai=dac_ta luot=1`. `luc` muộn hơn verdict lượt 1.

Không xác minh được `created_at`, `updated_at` và trạng thái bị bác trên GitHub trong điều kiện ngoại tuyến.

### Bảng lớp lượt 2

| `class_slug` | Finding | Mức mở | Nguồn | Cách sửa và kiểm đóng |
|---|---|---|---|---|
| `do-phu-mau` | f05 mở, f06 đã đóng | P2 | `3657a387…` → `764bee5d…` | Ghi sự kiện trước thao tác chụp có thể lỗi. Kiểm cả fixture, chốt, đường 41 mắt và ba phản chứng đổi loại mục. |

**Một lớp mở, một finding mở.** P0 = 0, P1 = 0, P2 = 1, P3 = 0.

| Lớp | Cuối packet cũ | Kế thừa | Sau lượt 1 | Sau lượt 2 |
|---|---:|---:|---:|---:|
| `do-phu-mau` | 5 | 2 | 3 | **4** |
| `chung-cu-tai-hien` | 2 | 2 | 2 | 2 |
| `giao-dien-bo-bao` | 2 | 2 | 2 | 2 |
| `bat-bien-treo` | 2 | 2 | 2 | 2 |

Năm lớp một lần của `wp2030-do-lai` khớp dòng 211.

Tỷ lệ hội tụ lượt 1 → 2 là **0/1**. Đây là chuyển tiếp đầu tiên của packet hiện tại.

**Dừng vá để xét lại cách làm.** Theo Q4, lần xuất hiện thứ tư cần mục sổ mới neo `lop=do-phu-mau loai=dac_ta luot=2`. Đồng thời f05 đã lặp hai lượt, phải giữ chốt `finding_id` của đường state nếu áp dụng. Chưa chạm lần thứ năm hoặc hai chuyển tiếp thấp liên tiếp của packet này.

## 5. Windows và trạng thái bằng chứng

Phân loại theo ADR-0060 M3:

1. Packet sửa ca kiểm, không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`. Bản vá cũng thêm dòng chứa `os.sep` và `sys.platform`.

**Chốt `required` ở bước 2.** Dừng phân loại tại đây.

`full_mutant_audit` là `required` theo M9.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, hai cây kỳ vọng, kiểm kê, năm ca đích, ba phiên bản Python cho ca mới, 49/49 đột biến ghim, phản chứng cũ |
| `passed` | Ruff 0.17.8 trên tệp test tại B và bản thử rc 0, Ruff contract 3 kiểm tra không lỗi, doctrine-scan sạch 21 tệp rc 0 |
| `failed` | f05, ba phản chứng mới làm lộ xanh giả |
| `failed` | Bare Ruff F trên `scripts/tl.py` rc 1, 12 F821 có sẵn trên cùng blob tại B và SHA đặc tả, ngoài write set |
| `skipped` | Không có phép đo skipped được tính đạt |
| `not_run` | Full suite, trọn 737 đột biến, Windows, mount/umount, selftest toàn kho, CI, connector, LIVE và nghiệm thu trên T có lease |

Môi trường Linux `6.18.44-fc-v5796`, Python 3.13.18, 3.12.3 và 3.11.18. Reviewer `openai_codex / codex_cli / machine`, run `46fe814cbcac49c689032ed2d26c5bef`. Chưa có receipt hoàn tất để xác minh độc lập model và effort phục vụ.

HEAD và tree giữ nguyên. `git diff --exit-code` và `git diff --cached --exit-code` cùng rc 0. Không sửa checkout, commit, ghi GitHub hay gọi mạng.

## 6. Bản ghi `verdict_lop.v1`

Đã xuất tại `/tmp/tmp.HspoOR5Lhz/dac_ta-2.json`.

SHA-256:

`6dad1578cea9873699cc4ee1ed37706cdd864582b27a54d50d2bfadac2b33b52`

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict \
  --truoc ops/specs/wp2030-eloop3/review/verdict_lop/dac_ta-1.json \
  /tmp/tmp.HspoOR5Lhz/dac_ta-2.json
```

Rc 0.

```text
kiem-verdict HỢP LỆ: wp2030-eloop3 dac_ta-2 ket_luan=changes_requested
```

KET_LUAN: changes_requested
