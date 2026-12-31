## Review mã wp2181 r3 g1 — lượt 1

**Approve mã.** Không có P0, P1, P2 mở. Còn một P3 về cách ly môi trường khi chạy ca lồng. P3 cần được xử lý theo M1 trước merge.

- `reviewed_sha` — `93db604e87aa8392ebc9040f594a8249d417687a`
- `tree` — `f6fb7628d85a5519f05417dfdd670394c010e65b`
- `base_sha` — `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57`
- Review Class — `sensitive`

## A. Bảng finding

| Mã | Mức | class_slug | Tệp và dòng | Phát hiện |
|---|---|---|---|---|
| M01 | P3 | `cach-ly-moi-truong-ca-long` | `.claude/dev/packet_loop_test.py:23560–23563` | `cham2181_dau_cuoi` gọi `_legacy_main()` lồng, nạp lại module đột biến và làm thay đổi `os.environ` của tiến trình ngoài. |

**Phản chứng M01.** Sau khi nạp harness, đặt `GIT_AUTHOR_NAME=wp2181-probe`, `GIT_CONFIG_COUNT=1` cùng cặp cấu hình `wp2181.probe=sentinel`. Chạy ca mới và một ca đọc lại cấu hình bằng `git config --get wp2181.probe`.

| Thứ tự hoặc điều kiện | Kết quả tự đo |
|---|---|
| Ca mới → ca đọc lại | Ca mới xanh, ca đọc lại đỏ, Git rc 1 |
| Ca đọc lại → ca mới | Cả hai xanh |
| Bọc ca mới bằng `mock.patch.dict(os.environ)` | Cả hai xanh, không còn biến thay đổi |
| Gây lỗi giữa lượt chạy lồng | Tín dụng giả đúng, nhưng môi trường vẫn bị thay đổi |

Nguyên nhân là `_ep_git_co_lap(os.environ)` chạy lại lúc nạp module. Bốn biến thử nghiệm bị thay đổi hoặc xoá. Một ca cũ trên B cũng có cùng cơ chế. Tôi xếp P3 vì chưa thấy ảnh hưởng đến kết quả G1, G2 hoặc cấu hình CI hiện hành.

**Gợi ý vá theo lớp.** Bảo toàn `os.environ` tại ranh giới gọi `_legacy_main()` lồng trong `case_cham2181_dau_cuoi`. Khoá bằng phản chứng trên ở cả đường thành công và đường ngoại lệ. Đột biến gỡ bước khôi phục phải bị bắt. Giữ nguyên việc cô lập Git bên trong lượt chạy để tránh làm yếu fixture hiện có.

## B. Bảng lớp

| class_slug | Finding | Trạng thái | Cao nhất còn mở | Phép kiểm đóng |
|---|---|---|---|---|
| `cach-ly-moi-truong-ca-long` | M01 | Mở | P3 | Môi trường trước và sau bằng nhau, hai thứ tự đều xanh, kể cả khi lượt lồng phát sinh lỗi |

Lượt mã đầu tiên, một lớp mới, một biểu hiện. Đã đọc lịch sử ba lượt review đặc tả. Không phát hiện tái mở các lớp đã đóng.

## C. Bằng chứng tự đo

| Phép kiểm | Trạng thái | Kết quả |
|---|---|---|
| SHA-256 đặc tả và bản vá | `passed` | Khớp cả hai băm đã giao |
| A1 — `git diff --full-index B T \| cmp` | `passed` | rc 0, khớp từng byte, đúng một tệp +277/−32 |
| `git diff --check B T` | `passed` | rc 0 |
| A2 nguyên văn | `passed` | rc 0, 87/87 ca, 0 bỏ qua, 56/56 đột biến, `A2: ĐẠT` |
| A3 trên B | `passed` | Shell rc 0, đúng cột B, 4 dòng, bộ chia mảnh rc 1 |
| A3 trên T | `passed` | Shell rc 0, đúng cột T, 11 dòng, bộ chia mảnh rc 1 |
| A4 — `ci_duong_nhanh_test.py --mot-ca` | `passed` | t100, t101, t102, t103 đều rc 0 |
| `idiom_py_test.py` | `passed` | rc 0, `TỔNG: ĐẠT` |
| `packet_loop.py doctrine-scan --root .` | `passed` | rc 0, 21 tệp sạch |
| Phản chứng M01 | `failed` | Tái hiện được phụ thuộc thứ tự |

### Kiểm tra bổ sung

- **G1** — Dùng kết quả giả theo danh sách đích và đối chứng của 2.418 khai báo đột biến. Cả 13.846 phép thử thiếu tên đều báo đúng tên, đúng số lỗi. Thêm 3.069 phép thử tín dụng giả đều bị bác. Đây là phép thử bộ chấm bằng dữ liệu giả.
- **G2** — Thân ca giả ném `BoQua` trần trên 2.120 tên đăng ký. Linux cho 2.119 tín dụng giả và đúng một ngoại lệ `WINDOWS_ONLY`. Windows giả cho 2.120 tín dụng giả.
- **17 đột biến mới** — Chạy lại đảo thứ tự, kiểm trực tiếp lý do. Cả 17 bị bắt bằng `Chot2181`, đủ ba đối chứng xanh cho từng đột biến.
- **Ba đột biến đổi màu** — Ca root bắt đúng việc tự tha, `skip_oserror` bắt crash bị rửa thành `BO_QUA`, `ChotDs` bắt sai hạng của `t2114_bo_boqua`.
- **Mảnh và gom** — Năm ca mới nằm ở các mảnh 2–6. Bộ gom bác đủ năm phép xoá riêng từng ca khỏi bộ bản ghi giả 16 mảnh. Thử `--dot-bien 1/16` thu hẹp còn ba đột biến cho rc 0, đủ ba lượt giết.
- **Trạng thái** — Không thấy thay đổi `CASES`, `sys.path`, `sys.argv` sau các phép thử năm ca mới. Có M01. Cache `tl-doctor-*` để lại thư mục tạm khi chạy từ cache rỗng đã tái hiện trên cả B và T. Đã dọn các cây và fixture tạm do reviewer tạo.

Không tìm thấy đường cấp tín dụng sai trực tiếp trong phạm vi G1 và G2.

### Giới hạn

`not_run` gồm selftest trọn bộ, trọn sổ ca, trọn bảng đột biến, CI PR, Windows thực, full mutant audit và CI hậu merge. Không có phép nghiệm thu tập trung nào bị `skipped`.

Môi trường Linux x86_64, Git 2.43.0, Python 3.12.3 chạy test, Python 3.13.18 kiểm verdict. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `6f8a745822064788878cf8bccb9ddab3`, sandbox `workspace-write`. Model phục vụ và effort chưa đo được từ receipt hiện có.

Đã đối chiếu [quyết định chủ kho](https://github.com/ducthangho/tra-luat/issues/2181#issuecomment-8242284773) và [lease g1](https://github.com/ducthangho/tra-luat/issues/2181#issuecomment-8242463912). Checkout gốc giữ nguyên HEAD, tree, index, tracked, untracked và nội dung ignored tại hai mốc quan sát. Không push hoặc ghi mạng.

## D. Windows theo ADR-0060 M3

1. Packet không thuộc làn lưu trữ M8.
2. Diff chạm `.claude/dev/**` và đặc tả khai `windows: required`. Dừng tại bước này.

**Windows `required`**, M9 `True`, đã xác nhận bằng classifier trên B..T.

Chủ kho đã miễn các phép đo nêu trong đặc tả. Khi đọc lại #2181, chưa thấy dòng miễn Windows và full mutant audit neo đúng SHA ứng viên, nên chưa ghi `owner_waived` cho hai bước này.

## E. Bản ghi verdict

Đã ghi đúng tệp `ket-qua.json` được chỉ định, UTF-8, schema `verdict_lop.v1`.

```text
kiem-verdict HỢP LỆ: wp2181 ma-1 ket_luan=approve
rc=0
```

SHA-256 của bản ghi là `5600c13c395509b0c07acc82b43a99e04740940ea5a19500bbd71eb61bd5283b`.

Verdict áp dụng cho review mã trên đúng SHA đã giao. Chưa đủ điều kiện merge.

KET_LUAN: approve
