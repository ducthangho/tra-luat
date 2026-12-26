Reviewed commit: b753015acc6e987157717359a5f5d9add96132eb

**Review đặc tả wp1906-pha2 r2, lượt 3 — còn 1 finding P2.**

Đã ghi [ket-qua.json](../runs/825f6a3f/ket-qua.json) đúng 12 khóa, UTF-8 không BOM. `kiem-verdict --truoc` trả rc 0. Checkout vẫn sạch.

## 1. Định danh và đối chiếu — ĐẠT

SHA-256 tự đo từ byte Git bằng Python khớp cả hai giá trị được giao.

- Đặc tả: `8baa2d9b5befd9af252c9ceec0b05245643cae89ef2590058c3594bbacb8cc21`
- Bản vá: `68fb27e0c5296ae1f60fdf5a9c053c2049d8e53a07e3cd1a4cedf0ed76956e01`

Đã đọc trọn r2, bản vá và hai diff `--no-index`. Các lệnh mẫu không đổi. Bản vá sửa diễn giải trust và hàng 13, 15.

## 2. Đối chiếu launcher — KHÔNG ĐẠT

Verdict đặc tả lượt 2 có 0 finding, nên `doi_chieu=[]`.

| Finding mã r1 | Phân loại | Bằng chứng |
|---|---|---|
| M-01 `trust-theo-duong-dan` | ĐÃ VÁ THẬT | Profile giả có trust ở đường dẫn khác trả 15 `entry_missing`, đúng đường dẫn trả 0 `exact_entry`. Khớp `launcher.py:1852–1864`. |
| M-02 `dien-giai-ma-thoat` | VÁ HỜ | Đã sửa trường hợp chưa chứng minh được khả dụng, nhưng bảng vẫn thiếu nhánh trả mã 13. |

### S-01 — `dien-giai-ma-thoat` — P2

**Vị trí:** `ops/specs/wp1906-pha2/do/tai-lieu-r2.patch:133–135,145–149`, liên quan A2 của đặc tả.

Ba phản chứng tự đo trong môi trường giả, cách ly cấu hình người dùng:

- **13:** `doctor` không có `--doi-kha-dung`, với snapshot Codex giả sai định dạng, trả 13 trước khi đo công cụ. `launcher.py:6884` gọi `_chuan_bi_va_bo_snapshot`, nhánh lỗi tại 4626. Bảng chỉ nêu `doctor --doi-kha-dung`.
- **15:** `preflight --agent codex` trả 15 với `unsupported/provider_not_supported` tại dòng 7572. Bảng chỉ gắn `preflight` với trust Claude.
- **18:** Tạo thư mục sổ rỗng và khóa đang được giữ trong profile giả. `don-trust-tam` trả 18 với `so con lai: []` tại dòng 2144. Câu “18 là còn” và hàng 18 khẳng định quá mức, có thể khiến người vận hành tìm sổ không tồn tại.

**Chữa theo lớp:** Lập bảng theo từng lệnh và từng nguyên nhân trả mã. Bổ sung lỗi chuẩn bị snapshot của `doctor`, provider chưa hỗ trợ của `preflight`, và trường hợp không chứng minh được đã dọn sạch do không lấy được khóa. Sửa đồng bộ đoạn hướng dẫn phục hồi.

Đã quét các điểm dùng `MA_CHUA_XAC_THUC`, `MA_PROBE`, mã 14, 16–18, bốn khóa trust, trạng thái terminal và các câu tuyệt đối trong phần thêm. Không phát hiện lớp lỗi khác.

## 3. Áp bản vá — ĐẠT

Áp sạch trên bản sao tạm của `93ada135f6b702c21e6f30efd1395b044def4b2a`.

| Tệp | Thêm | Bớt |
|---|---:|---:|
| `.agents/skills/work-packet/SKILL.md` | 21 | 0 |
| `.claude/skills/work-packet/SKILL.md` | 30 | 0 |
| `docs/GOI_AGENT_DA_NEN.md` | 49 | 1 |
| **Tổng** | **100** | **1** |

`git diff --check` rc 0. `doctrine-scan` rc 0, quét 20 tệp. Ba liên kết tồn tại và sáu lượt trỏ tên mục đều khớp đúng một tiêu đề.

## 4. Ngoại lệ A1 — ĐẠT

Ngoại lệ giới hạn vào câu hoặc ô bảng mới, buộc có finding review mã r2, ID trong commit, trần 130 dòng thêm và reviewer xác nhận đã vá thật. Luật launcher, lệnh mẫu và E3 vẫn được bảo vệ.

Không thấy mâu thuẫn với PROTOCOL §3.2 hay INV-08. Ngoại lệ nằm trong hợp đồng r2 trước khi đóng băng. Đổi chính hợp đồng vẫn phải tạo revision mới.

## 5. Lease, ADR và nghiệm thu

- Lease thay thế hai chiều phù hợp `lease_publish.py:918–960`. Có kiểm tra người giữ trước và sau đăng.
- ADR-0053/0055 có OID đúng, kiểm tra blob tại commit và cha lần lượt trả 0/128. Cả hai thuộc first-parent `origin/master` cục bộ, clone không shallow.
- ADR-0069 khai đúng. Review Class `sensitive` phù hợp.
- **M3:** bước 1 không khớp → bước 2 không khớp → bước 3 khớp vì cả ba tệp là Markdown. Chốt Windows `not_required`.
- **M9:** không bắt buộc `full_mutant_audit`. Nghĩa vụ CI vẫn giữ.
- A1–A5 đều có điều kiện làm đỏ tương ứng với phạm vi, hành vi, chạy mẫu, doctrine/liên kết và review/CI. S-01 làm đỏ A2.

## 6. Săn thêm

| Giả thuyết | Nơi kiểm tra | Kết luận |
|---|---|---|
| Mã 18 đè 16/17 | `launcher.py:3777–3782,3848` | KHÔNG PHẢI LỖI |
| Bỏ probe vượt trust | `launcher.py:3406–3412` | KHÔNG PHẢI LỖI |
| Dispatch dùng sai `runner_set` | `launcher-windows.yml` | KHÔNG PHẢI LỖI |
| Đảo thứ tự dọn hậu merge | ADR-0070 D1/D10, đặc tả §4 | KHÔNG PHẢI LỖI |

## Bảng lớp

| class_slug | Finding | Mức cao nhất còn mở | Trạng thái |
|---|---|---|---|
| `dien-giai-ma-thoat` | S-01 | P2 | Mở |

**Không đo được:** độ mới của ref remote do cấm fetch, trạng thái lease trực tuyến, A3 trên Linux native và A5 trên HEAD thi công tương lai. Không đọc hay sửa cấu hình Claude thật.

KET_LUAN: changes_requested
