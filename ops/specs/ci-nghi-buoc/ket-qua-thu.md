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

## Đưa lên master mới (01-01-2027 00:2x giờ Việt Nam)
`master` lên 3e6a64ec (PR #2220, #2221, #2229, không chạm ba tệp của gói). Ứng viên mới 3ee9d912453325414d43f2b22bfd40fa429f2b2d, cùng bản vá đóng băng (sha256 2a5053a4… không đổi). Chạy lại trọn ca nền của `ops/ci_duong_nhanh_test.py`: 158 trên 158 đạt. Bản f94fec74 chưa được review, không dùng nữa.

## Bản r4 (01-01-2027, 01:2x tới 01:4x giờ Việt Nam)
Đặc tả `ci-nghi-buoc-r4.md` sha256 a6ae8104a1d1ee15b5d036652bb0a0d5e88b62eaeb5f3aff0df5c129403a673b; bản vá `ban-ma-r4.patch` sha256 7be984ac1307e4e46d628b87b81ebf918345d1c5dfe38fe49762c0e338a2562d, áp trên `master` d1e2a19 (từ d5ed5b2e tới đó không giao ba tệp). `ci.yml` giống hệt r3 từng byte.

- A1: 158 trên 158 ca đạt.
- A2: 27 trên 27 đột biến `ng_*` (cũng là mọi cái có ca đích `tng1`, `tng2`, `y17`) bị giết đúng ca đích; áp thử hàm biến đổi của cả 792: không neo nào hỏng. Trọn 792 chưa chạy lại trên r4, sẽ chạy ở `gate-ops` của PR.
- A5: như r3 vì `ci.yml` không đổi; `loi_ruff_ci`, `loi_ci_dispatch_windows`, `kiem` chạy lại vẫn rỗng.
- A10: bảng `NHOM_NGHI` không đổi so với r3, không chạy lại.
- Mọi mục cấp một đang có trong kho đều nằm trong `CAP_MOT_DA_BIET`.

Ứng viên mã r4: commit 38bec88828faca1d33a1f1f4af22c998486c929e (cây f01df9e1, nền d1e2a19), `git diff` với nền bằng đúng bản vá. Review mã lượt 2 (Antigravity trên ASUS, run a7d25688f7854e0daf0aa01bff8dadd9): approve, `review/VERDICT-ma-2.md` sha256 314169f4e706e7c2145ad59fcbd61b70dca25574596f4d4afc3b5cce2fe9a7d6; M-01 đã vá thật, M-02 còn mức P3.

`python3 scripts/tl.py --selftest` trọn bộ trên 38bec888: 1794/1794, rc 0 (máy cloud, `core.abbrev` 7).
