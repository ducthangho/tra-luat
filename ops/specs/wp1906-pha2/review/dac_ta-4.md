Reviewed commit: ac1172e28b5514e5acbc03aed14e2d5dbb2f3d7a

## ĐỐI CHIẾU LƯỢT TRƯỚC

**S-01 — `dien-giai-ma-thoat` — VÁ SINH LỖI MỚI — P2.**

Ba phản chứng cũ đã được bao quát bởi cách diễn giải mới. Tuy nhiên, hàng 13 phát sinh một chỉ dẫn không thực hiện được trên một đường trả mã có thật.

## 1. Định danh và đối chiếu — ĐẠT

HEAD đúng SHA được giao. SHA-256 tự đo từ byte Git bằng Python khớp cả hai giá trị.

- Đặc tả r2 `21384d0a32dfc8039ae88e31585a22e3fbc71506f7d77346137a650fb6c79355`
- Bản vá r2 `cc1257c373e1e3bc2f248a689d4804aa39772e3ac1d93190d5001ed3eef1dd4a`

Đã đọc trọn hai tệp và hai diff `--no-index` giữa r1 và r2. Các lệnh mẫu không đổi.

## 2. Đối chiếu launcher — KHÔNG ĐẠT

| Finding mã r1 | Kết quả | Bằng chứng |
|---|---|---|
| M-01 `trust-theo-duong-dan` | ĐÃ VÁ THẬT | Profile giả có trust khác đường dẫn trả 15 `entry_missing`, đúng đường dẫn trả 0 `exact_entry`. |
| M-02 `dien-giai-ma-thoat` | Biểu hiện cũ đã hết, lớp còn mở | `launcher.py:6870–6874` khớp nghĩa mới của mã 13. Còn S-01 bên dưới. |

### S-01 — `dien-giai-ma-thoat` — P2

**Vị trí:** `ops/specs/wp1906-pha2/do/tai-lieu-r2.patch:145`, liên quan A2.

Hàng 13 yêu cầu “đọc lý do in ra rồi mới xử lý”.

**Phản chứng tự đo** khi chạy `credential-status` trong profile giả cách ly trên Windows.

| `CODEX_HOME` giả | rc | stdout | stderr |
|---|---:|---:|---:|
| Đường dẫn tuyệt đối tới tệp thường | 13 | 0 byte | 0 byte |
| Đường dẫn tương đối | 13 | 0 byte | 103 byte |

`launcher.py:5098–5114,7589,7708–7717` cho thấy nhánh đang chờ snapshot trả thẳng 13, không in lý do. Nhánh ném `Chan` mới in chẩn đoán.

Chỉ dẫn hiện tại khiến người đọc phải tìm thông báo không tồn tại. Đây là lỗi thao tác cụ thể.

**Cách chữa theo lớp:** Giữ nghĩa chung của mã thoát, sửa hướng dẫn thành đọc chẩn đoán nếu có. Với lệnh chỉ trả mã, hướng dẫn kiểm tra trạng thái tương ứng. Rà đồng bộ mọi câu yêu cầu dựa vào đầu ra.

Đã quét toàn bộ điểm dùng `MA_CHUA_XAC_THUC`, `MA_PROBE`, các mã 14, 16–18, điều kiện trust, khóa sổ, trạng thái terminal và các câu tuyệt đối trong phần thêm. Không phát hiện lớp lỗi khác.

## 3. Áp bản vá — ĐẠT

Áp sạch trên bản sao tạm của nền `93ada135f6b702c21e6f30efd1395b044def4b2a`.

| Tệp | Thêm | Bớt |
|---|---:|---:|
| `.agents/skills/work-packet/SKILL.md` | 21 | 0 |
| `.claude/skills/work-packet/SKILL.md` | 30 | 0 |
| `docs/GOI_AGENT_DA_NEN.md` | 49 | 1 |
| **Tổng** | **100** | **1** |

`git diff --check` rc 0. `doctrine-scan` rc 0, quét 20 tệp. Ba liên kết tồn tại và sáu lượt trỏ tên mục đều khớp duy nhất.

## 4. Ngoại lệ A1 — ĐẠT

Ngoại lệ giới hạn ở câu hoặc ô bảng mới, yêu cầu finding review mã r2, ID trong commit, tối đa 130 dòng thêm và reviewer xác nhận đã vá thật.

Luật launcher, lệnh mẫu và E3 vẫn được bảo vệ. Không thấy mâu thuẫn với PROTOCOL §3.2 và INV-08. Đổi hợp đồng vẫn phải tạo revision mới.

## 5. Lease, ADR và nghiệm thu

- Lease thay thế hai chiều phù hợp `lease_publish.py:918–960`.
- ADR-0053/0055 có OID đúng. Kiểm tra blob tại commit và cha tương ứng trả 0/128. Cả hai thuộc first-parent `origin/master` cục bộ, clone không shallow.
- ADR-0069 khai đúng. Review Class `sensitive` phù hợp.
- **M3:** bước 1 không khớp → bước 2 không khớp → bước 3 khớp vì cả ba tệp là Markdown. Chốt Windows `not_required`.
- **M9:** không bắt buộc `full_mutant_audit`. Vẫn giữ nghĩa vụ CI.
- A1–A5 đều có phép đo làm đỏ. S-01 làm đỏ A2.

Lớp `dien-giai-ma-thoat` xuất hiện lần thứ ba qua `ma/1`, `dac_ta/3`, `dac_ta/4`. Áp checkpoint ADR-0069 Q4. R2 cũng đã dùng hết hai lời gọi review đặc tả.

## 6. Săn thêm

| Giả thuyết | Nơi kiểm tra | Kết luận |
|---|---|---|
| Mã 18 đè 16/17 | `launcher.py:3776–3782,3848` | KHÔNG PHẢI LỖI |
| Bỏ probe vượt trust | `launcher.py:3405–3412` | KHÔNG PHẢI LỖI |
| Dispatch sai `runner_set` | `launcher-windows.yml:20–27` | KHÔNG PHẢI LỖI |
| Đảo thứ tự dọn hậu merge | ADR-0070 D1, đặc tả §4 | KHÔNG PHẢI LỖI |

## Bảng lớp

| class_slug | Finding | Mức cao nhất còn mở | Trạng thái |
|---|---|---|---|
| `dien-giai-ma-thoat` | S-01 | P2 | Mở |

**Không đo được:** độ mới của ref remote do cấm fetch, lease trực tuyến, A3 trên Linux native và A5 trên HEAD thi công tương lai.

Đã ghi [ket-qua.json](../runs/aaf49f6b/ket-qua.json) đúng 12 khóa, UTF-8 không BOM. `kiem-verdict --truoc` rc 0. Checkout vẫn sạch.

KET_LUAN: changes_requested
