## ĐỐI CHIẾU LƯỢT TRƯỚC

**f05 — VÁ HỜ — P2 — `do-phu-mau`.**

Đã chạy lại sáu phản chứng trên bản vá r3.

| Phản chứng | rc `t2030c` |
|---|---:|
| Kiểm fixture ở mắt 41 | 3 |
| Gọi chốt ở mắt 41 | 3 |
| Gọi chốt ở mắt 41 rồi dự phòng | 3 |
| Đổi loại mục khi kiểm fixture | 3 |
| Đổi loại mục khi gọi chốt | 3 |
| Đổi loại mục ở cả hai thời điểm | 3 |

Cả sáu đều bị bắt. Tuy nhiên, phản chứng mới với đối số `self=kho` vẫn làm mất lần gọi trong nhật ký, rc 0 trên cả r2 và r3.

## 1. Findings

**Còn 4 P2 thuộc 2 lớp.**

Các lệnh phản chứng chạy trong `/tmp/tmp.ei81ebR9CM/T`, bằng `PYTHONPATH=ops python3 -B ../<script>.py`.

| ID | Mức | `class_slug` | Vị trí |
|---|---|---|---|
| f05 | P2 | `do-phu-mau` | Đặc tả:40,82,122–127. Patch:270–293 |
| f10 | P2 | `do-phu-mau` | Đặc tả:82,127. Patch:291–293 |
| f11 | P2 | `do-phu-mau` | Đặc tả:80–82,120–125. Patch:78–80,145,183,268,320 |
| f12 | P2 | `neo-mien-cong` | Đặc tả:188,192–196. ADR-0060:193–209 |

### f05 — Nhật ký vẫn có thể mất lần gọi

Chèn trước lời gọi chốt chuẩn:

```python
with contextlib.suppress(TypeError):
    m.kiem_symlink_treo_ca_cay(self=kho)
```

`extra.py` đo được rc 0. Python phát hiện đối số `self` trùng trước khi thực thi thân phương thức giả.

Đổi sang `other=kho` thì rc 3. Sửa thử chữ ký thành `self, /, *a, **k` thì phản chứng `self=kho` cũng rc 3.

Đề nghị dùng tham số chỉ vị trí hoặc `staticmethod`, bổ sung đột biến tương ứng.

### f10 — Ghi việc đọc thuộc tính thành gọi hàm

`extra.py` thêm một phép đọc:

```python
getattr(m, "kiem_loai_tep", None)
```

`t20zn` thật rc 0, `t2030c` rc 3 với sự kiện `ham la`. Không có lời gọi hàm nào phát sinh. Đây là đỏ giả trong phép so nhật ký.

Đề nghị đồ giả trả hàm bọc và ghi sự kiện khi hàm được gọi.

### f11 — Thay đổi kiểu dữ liệu ngoại lệ vẫn lọt

`finish.py` đổi `e.errno` thành `float(e.errno)` khi ngoại lệ có errno và không có filename, sau đó ném lại.

Cả `t2030a`, `t2030b`, `t2030c` đều rc 0. `extra.py` cũng xác nhận đổi errno của ngoại lệ chốt từ `5` thành `5.0` vẫn xanh.

Nguyên nhân là phép so tuple của Python coi hai giá trị này bằng nhau. `measure.py` xác nhận thay đổi thực sự ảnh hưởng thông điệp từ `ELOOP/40` thành `ELOOP/40.0`.

Đề nghị chụp cả kiểu và giá trị của từng trường, từng phần tử `args`. Bản sửa thử bắt được hai phản chứng với rc 3.

### f12 — Lời miễn chưa đủ điều kiện áp dụng

Nội dung lời chủ kho được chép đúng. Hướng dẫn thực hiện tại dòng 195 còn thiếu điều kiện về tác giả và neo.

`check.py` gọi `_doc_mien_cong` trên dữ liệu mô phỏng, kết quả:

| Comment | Mốc K tại H | Mốc D tại M khác H |
|---|---|---|
| Chủ kho, neo H | K2, K6, K7 | Rỗng |
| Agent, neo H | Rỗng | Rỗng |

Theo `.claude/dev/packet_loop.py:3477–3516,4435–4436`, cần tách neo head H và `merge_commit` của M8. Agent chỉ ghi hộ khi chủ kho đã nói rõ bước và neo theo ADR-0060.

Đề nghị sửa hướng dẫn miễn, giữ kiểm chứng Ubuntu độc lập và tiếp tục xử lý CI hậu merge đỏ.

## 2. Kiểm chứng bản vá và A1–A4

Đoạn vá, chỗ dùng trong `t20zn`, `t2030a` và `t2030b` giữ nguyên từng byte so với r2 sau khi loại metadata hunk. Tái dùng kết quả hành vi trước đó và đã chạy lại ca đích.

Phạm vi cam kết tại mục *Ca kiểm so những gì* đủ cho yêu cầu chủ kho khi kết hợp A4. Các finding f05, f10 và f11 nằm ngay trong những phép so đã cam kết.

| Phép đo | Kết quả |
|---|---|
| `t2030a` | rc 0, 1.127.376 ô |
| `t2030b` | rc 0, 461 vị trí × 3 chuỗi lỗi |
| `t2030c` | rc 0, 227 ô, 23 dòng lỗi thật |
| `t20zn`, `t98b` | rc 0 |
| Ba ca mới trên Python 3.11, 3.12, 3.13 | 9/9 đạt |
| Đột biến ghim | 54/54 bị giết đúng ca, rc 3 |
| Phân bố đột biến a/b/c | 29/1/24 |
| Kiểm kê | 148 → 151 ca, 688 → 742 đột biến |
| Ruff F, `git diff --check` | rc 0 |
| `doctrine-scan` | rc 0, sạch 21 tệp |

`t2030c` có 11 ô đạt, 204 ô đỏ và 12 ô ném ngoại lệ. Đã xác nhận tiêm 15/28 vị trí cho từng errno.

Hai đột biến bổ sung sống hợp lệ gồm đổi sang đối số `kho=kho` tương đương và từ chối TREO ở 19 mắt nằm ngoài danh sách ô cam kết.

## 3. Băm và số liệu

| Hiện vật | Giá trị xác minh |
|---|---|
| `reviewed_sha` | `c5e07300286815be6c84feece3ccbcc67d6a4ab8` |
| Tree đặc tả | `dee1df533adf797edb8082f26156033d75954c23` |
| Revision / generation | 3 / 1 |
| B | `0880408e1f24dc91027d0df2446ce6c5e166eb26` |
| Tree kỳ vọng trên B | `057241161d1862c7f315a05e6bf822d80070ba8b` |
| Tree trên nền cũ | `475bf2688a8405737f9be81a926b64b432cf722a` |
| Review Class | `sensitive` |
| Write set | `ops/ci_duong_nhanh_test.py` |

Băm đặc tả, bản vá, dòng đổi trên cả hai nền, blob B và các băm lịch sử đều khớp.

`git apply --3way --index` rc 0, không có mục xung đột. Diff đúng một tệp, +362/-1.

Nhật ký xác nhận 104 lượt đỏ, phân bố 69/60/69, 54 lượt mất errno, đường lỗi 21–40 mắt. Nhật ký mount của r3 khớp 10/10 đỏ và 30/30 đạt. Danh sách 151 ca khớp kiểm kê.

Đo lại hiệu năng cho trung vị 0,946/0,838 giây và 65.808/65.851 lời gọi hệ thống. Các số đo lịch sử không tái lập chính xác nhưng không phải tiêu chí nghiệm thu.

## 4. ADR-0069 và bảng lớp

`so8.md`, `so9.md`, `so10.md` khớp nội dung tách và neo sổ được cung cấp. Chưa xác minh được timestamp GitHub và trạng thái bị bác trong điều kiện ngoại tuyến.

| `class_slug` | Kế thừa | Lượt 1 | Lượt 2 | Lượt 3 | Finding mở |
|---|---:|---:|---:|---:|---|
| `do-phu-mau` | 2 | 3 | 4 | **5** | f05, f10, f11 |
| `chung-cu-tai-hien` | 2 | 2 | 2 | 2 | — |
| `giao-dien-bo-bao` | 2 | 2 | 2 | 2 | — |
| `bat-bien-treo` | 2 | 2 | 2 | 2 | — |
| `neo-mien-cong` | 0 | 0 | 0 | 1 | f12 |

Năm lớp xuất hiện một lần của `wp2030-do-lai` khớp dòng 240.

**Dừng cứng theo ADR-0069 Q4.3 và Q4.4.** Lớp `do-phu-mau` xuất hiện lần thứ năm. Hai chuyển tiếp liên tiếp đều có tỷ lệ hội tụ 0/1.

Phải tách theo Q3.2. Không tiếp tục vá hoặc mở lượt review mới cho packet hiện tại.

## 5. Windows và trạng thái bằng chứng

Theo thứ tự M3:

1. Packet không thuộc làn lưu trữ.
2. Đặc tả khai `windows: required`, bản vá thêm `os.sep` và `sys.platform`.

**Chốt `required` tại bước 2.** `full_mutant_audit` cũng `required` theo M9. Lời miễn không đổi kết quả phân loại.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, cây, kiểm kê, năm ca đích, 54 đột biến ghim, Ruff, doctrine-scan |
| `failed` | Bốn finding P2 |
| `skipped` | Không có phép đo skipped tính đạt |
| `not_run` | Full suite, full audit, Windows, mount/umount, selftest toàn kho, CI, LIVE và nghiệm thu trên T có lease |

Môi trường Linux `6.18.44-fc-v5796`, Python 3.13.18. Reviewer GPT-6, `openai_codex / codex_service / machine`.

Checkout gốc sạch, HEAD và tree giữ nguyên. Không commit, ghi GitHub hay gọi mạng.

## 6. Bản ghi verdict

Đã xuất:

- `/tmp/tmp.ei81ebR9CM/dac_ta-3.json`
- `/tmp/tmp.ei81ebR9CM/dac-ta-luot-3.md`

SHA-256 của JSON là `3445af1c78d284ecb45d330b0b20b47819aa4cd80cf45dd9c13bc7552110aaf2`.

`kiem-verdict --truoc ...` rc 0.

```text
kiem-verdict HỢP LỆ: wp2030-eloop3 dac_ta-3 ket_luan=changes_requested
```

KET_LUAN: changes_requested
