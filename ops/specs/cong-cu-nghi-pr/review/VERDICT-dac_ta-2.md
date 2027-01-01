Reviewed head: 8bfe7f51c69b12e1168bb3119aae1035ebaafa4d

**Approve đặc tả r1.** Không còn P0, P1, P2. Còn một P3 cần đóng hoặc được chủ kho miễn theo M1 trước merge.

Tree `8009acd37da984553d6a1a32815a62ecb7ee3f53`. SHA-256 đặc tả và bản vá khớp. Diff đúng 5 tệp, +636/−13.

## A. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 `8025ff1cffca1b427a3af34d9d71149bfcb3aac8`.

- **N01 — ĐÃ VÁ THẬT.** `_d2b_kiem` nhận hồ sơ run 53002797245 cho `c1a0188`, trả `neo_head` cho cha `c606708`. §7.2 đã bỏ đo bù bằng SHA khác.
- **N02 — VÁ SINH LỖI MỚI.** `0ebd9fb` sạch nghỉ 499, sửa `ci.yml` chưa commit thì chạy đủ. Thêm liên kết cũng chạy đủ. A9 đã bỏ phép tính riêng nhưng còn khả năng chọn nhầm log ở bảng B.
- **N03 — ĐÃ VÁ THẬT.** Dựng 499 bản ghi, gom rc 0. Đổi một đích thành `qua`, gom vẫn in 499 nhưng rc 1 và `lỗi đột biến=1`. A10 mới bác lượt này.
- **N04 — ĐÃ VÁ THẬT.** Tính lại từ năm JSON #2259, cả chín lớp và danh sách lượt khớp §8. Ba lớp từng thiếu đều có lượt 1 và 2.
- **N05 — ĐÃ VÁ THẬT.** Thêm `.claude/dev/new_probe.py` import gói chưa khai vẫn nghỉ 499. Với `t1_rc_gop`, `t16` chuyển `qua` sang `giet_that`, số lỗi 0→1. §7.8 đã khai đúng giới hạn.
- **N06 — ĐÃ VÁ THẬT.** Chỉ thêm `ops/leases/x.yaml`, push và dispatch `tu_dong` đều nhanh, ép `day_du` thì đủ. Chú thích mới khớp.

## B. Finding

| Mã | Mức | class_slug | Tệp:dòng | Phản chứng và cách vá |
|---|---|---|---|---|
| N02 | P3 | `dieu-kien-chon-canary` | `cong-cu-nghi-pr-r1.md:96`, `cong_cu_chon.py:83,120,132` | Thêm `docs/.MẢNH NGHỈ.md` khiến wrapper gọi lệnh đủ và in `G5 CHON: chạy đủ (KhongDo: PR chạm docs/.MẢNH NGHỈ.md)`. Trên hai log liên tiếp, tìm chuỗi con như A9 chọn lượt 0, khớp nguyên dòng nghỉ chọn đúng lượt 1. Có thể báo đỏ oan sau land. Quy định nhận nguyên dòng `MẢNH NGHỈ k/8: KHÔNG phải bằng chứng bán kính` của đúng bước, đối chiếu k với job. |

## C. Bảng lớp

Nguồn hai lượt theo SHA đầu báo cáo và mục A. Phép kiểm đóng lớp ở A–B.

| class_slug | Finding | Cao nhất mở |
|---|---|---|
| `ngoai-le-gate` | N01 | Đóng |
| `dieu-kien-chon-canary` | N02 | P3 |
| `doi-chieu-log` | N03 | Đóng |
| `ke-thua-lop` | N04 | Đóng |
| `phu-thuoc-thuc` | N05 | Đóng |
| `goi-tay-day-du` | N06 | Đóng |

Đóng 5/6 lớp. Không có lớp mới.

## D. Đã đo và chưa đo

**Passed**, Linux, Python 3.13.18, rc 0.

- `python3 ops/cong_cu_chon_test.py` đạt 13/13 ca, 80/80 đột biến.
- `python3 ops/ci_duong_nhanh_test.py --mot-ca` với tên đầy đủ của t56, t111, t114, y04, y12, y13, y17 đều đạt.
- 798/798 neo áp được, 111 nhắm `ci.yml`. Sổ 46/46, ba chốt Ruff, `actionlint` và `git diff --check` đạt.
- Tái lập 24 ví dụ §7 và 13 đường dẫn A6. Tám mảnh nghỉ, gom đạt. Sai run, thiếu phiếu, liên kết, job hỏng đều rc 1.
- Hai biểu thức YAML giống nhau. Gốc rỗng và hai thứ tự `Master`/`master` đều gọi đường đủ ở mảnh, bác phiếu nghỉ ở gom.
- Lịch sử 138 merge gồm 9 nhanh, 23 chạm vùng, 8 đổi mục nạp, 98 nghỉ. Thêm launcher còn 85.
- `_b4_che_do` trả `du` với tám job, `khac` với bảy. Bảng mốc §7.2 phù hợp ngoại lệ đang xin duyệt. Chưa tìm thấy phản chứng ngoài §7.8.

**Failed** gồm N02 và Ruff 0.17.8 `check --no-cache --select F scripts/tl.py`, rc 1, cùng 12 lỗi với nền.

**Skipped** không có trong các ca nhắm đích đã hoàn tất.

**Not_run** gồm ba bộ toàn phần bị giới hạn, Windows và A7–A10. **Not_measured** gồm Actions thật, thời lượng, artifact xuyên attempt. Không có object `68eee5a`, đã dùng `0ebd9fb` để tái hiện N02.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`. Checkout được giao ngoài sandbox, sạch đầu và cuối.

Đã ghi `/dev/shm/dk/rvrun/runs/3880e2e9/ket-qua.json`. `packet_loop.py kiem-verdict --truoc …` trả **HỢP LỆ**, rc 0.

## E. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`. `_phan_loai_windows` trả **required**. Miễn xét riêng theo exact SHA.

KET_LUAN: approve
