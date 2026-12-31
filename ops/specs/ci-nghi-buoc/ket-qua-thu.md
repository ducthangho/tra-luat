# Kết quả thử bản vá ci-nghi-buoc r3

Đặc tả `ci-nghi-buoc-r3.md` sha256 0e7d0fa6a390e3c4432c8ad5d375e1745d6baf961b7d13ae81ff8d382b1123af; bản vá `ban-ma-r3.patch` sha256 2a5053a496479fac357514a539bf6c8ba52f1d6f5026dc6e42e30f379549501e, áp trên `master` d5ed5b2e5dc880415ba2ba3fc8f3b46cfb74574e. Máy cloud Linux 4 lõi, Python 3.13, PyYAML 6.0.3, không có `actionlint`, `shellcheck`, `pwsh`. Chạy 31-12-2026, 12:21Z tới 14:17Z. Chưa đẩy gì lên kho.

Bản vá r3 chỉ khác r2 ở năm dòng: một điều kiện viết lại cùng nghĩa, một câu chú thích, và ba chỗ neo đột biến. Kết quả A10 của sáu nhóm đầu đo trên r2; bảng phụ thuộc và phần `ci.yml` của hai bản giống hệt nhau.

## A1, A3, A4: các ca của bộ phân loại, trên cây đầy đủ đã vá

`python3 ops/ci_duong_nhanh_test.py --mot-ca <ca>` cho từng ca: 158 trên 158 ca rc 0 trên r2, 27 trên 27 ca liên quan phần đổi rc 0 trên r3; trọn bộ trên r3 nằm trong lượt ở A2 (gồm `y17`, `tng1`, `tng2`, `tng3`).

## A2: đột biến

`python3 -u ops/ci_duong_nhanh_test.py` trọn bộ trên r3, 13:42Z tới 14:17Z: rc 0, `CA: 158/158 dat`, `DOT BIEN: 790/790 bi giet dung ly do`, `TONG: DAT`. (Trên r2: 786 trên 790; bốn cái còn lại hỏng neo chuỗi, r3 sửa đúng bốn neo ấy.)

## A5: `ci_dang_ky_test.py` trên cây đã vá

`loi_g5_workflow`, `loi_gate_nhanh`, `loi_vung_thiet_lap`, `loi_env_registry`, `loi_ruff_ci`, `loi_ci_dispatch_windows`, `kiem`: đều rỗng.

## A10: cây cô lập (`kiem-cay-co-lap.py`)

| Nhóm | Tệp giữ lại trên 20.705 | Kết quả |
|---|---:|---|
| `vong_doi_gate` | 8 | xanh, 99 giây |
| `eol` | 245 | xanh, 1.080 giây |
| `tl` | 405 | xanh, 527 giây |
| `phat_hanh` | 239 | xanh cả bốn lệnh, 243 giây |
| `phan_loai` | 170 | 151 trên 158 ca xanh, 7 ca ngoại lệ ở dưới; đột biến đo trên cây đầy đủ (A2) |
| `bien_nhan` | 6.274 | xanh, 1.992 giây |
| `lease` | 8.172 | tập ca đỏ trùng tên với cây đầy đủ, xem dưới |

Phép thử có răng: `lease --bo ops/bash_nen.py` (bỏ một tệp khỏi phần giữ lại) làm đỏ thêm 24 ca, trong đó có `t32`.

`lease` trên cây đầy đủ và trên cây cô lập đều 345 trên 353 ca đạt, cùng tám ca đỏ: `t33`, `t136`, `t137`, `t139`, `t159`, `t222`, `t231`, `t235`. `update-linux.sh --selftest` đều 42 trên 48, cùng sáu mục đỏ (`agy-digest`, `agy-layout`, `curl-system`, `managed-postcheck-agy`, `managed-repair-agy`, `mutant-curl-system`). Các ca ấy đỏ sẵn vì máy này thiếu công cụ; vì vậy chưa đo được riêng chúng trên cây cô lập ở máy đủ công cụ.

Ngoại lệ của `phan_loai`: bảy ca đọc chính trạng thái của cây thật, xanh trên cây đầy đủ, và thứ chúng đọc có cổng khác chạy ở đúng PR đổi nó:

| Ca | Đọc gì | Cổng chạy khi PR đổi thứ ấy |
|---|---|---|
| `t20a`, `t20d`, `t23` | cần ít nhất một lease cũ hợp lệ trong `ops/leases/` để làm mẫu | nhóm `lease` (khai `ops/leases/`); PR hồ sơ thì `kiem-re` |
| `t22` | chạy ba ca dữ liệu của `lease_publish_test.py` trên hồ sơ thật | như trên |
| `t56` | chạy `doc-claims-check strict`, `eol-policy survey`, `kiem-re` trên cây thật làm đối chứng | PR có mã: hai bước đầu luôn chạy, dữ liệu `kiem-re` đọc thì theo điểm (a) mục 3 của đặc tả; PR hồ sơ: `kiem-re` luôn chạy |
| `k01` | mọi bộ test ghi trong sổ đăng ký phải có tệp | `ci_dang_ky_test.py` (`kiem`) trong `gate-registry`, luôn chạy |
| `y17` | tệp mà mười bước gọi phải tồn tại | xoá tệp thì nhóm của chính bước ấy chạy và đỏ |

`ci-phamvi selftest` cần các mục gốc `.claude/`, `.githooks/`, `docs/`, `ops/`, `CLAUDE.md` có mặt; công cụ tạo chúng rỗng, nên nội dung không ảnh hưởng.

Một bẫy của công cụ, không phải của bảng: `golden-test` và `determinism-audit` phụ thuộc độ dài mã rút gọn của HEAD, nên bản sao phải giữ `core.abbrev` của kho nguồn; thiếu nó thì đỏ.

## Chưa chạy

A6, A7: sau khi đẩy. A8, A9: sau land. Windows.
