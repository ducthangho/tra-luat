Reviewed commit: dc885a903ba0807a2e27605c3237a24584249878

## ĐỐI CHIẾU LƯỢT TRƯỚC

**S-01 — `dien-giai-ma-thoat` — ĐÃ VÁ THẬT.**

Tự đo trên Windows với profile giả cách ly, `CODEX_HOME` trỏ tới tệp thường. `credential-status` trả mã 13, stdout và stderr đều 0 byte.

R3 đã bỏ hướng dẫn sai ở hàng 13 và điều kiện hóa việc báo đầu ra bằng cụm “nếu có”. Đã kiểm tra riêng hai đường trả mã 18 còn được hướng dẫn đọc chẩn đoán.

| Ca thử `don-trust-tam` | rc | stdout | stderr |
|---|---:|---:|---:|
| Không còn sổ | 0 | 29 byte | 0 byte |
| Sổ hỏng | 18 | 224 byte | 0 byte |
| Tệp thường thay thư mục sổ | 18 | 0 byte | 97 byte |

Ca cuối có chẩn đoán nhưng danh sách đường dẫn rỗng. Hướng dẫn r3 đã ghi “nếu có” cho đường dẫn. Không còn biểu hiện sai cùng cơ chế trong phần thêm.

## 1. Định danh và đối chiếu — ĐẠT

HEAD đúng SHA được giao, checkout sạch. SHA-256 tự đo từ byte Git bằng Python khớp cả hai giá trị.

- Đặc tả r3 `ca7ee4b4f5cf45e1b27d5803668193c4fc972b56e3bb5b00a0a89bd7207e5741`
- Bản vá r3 `2b9d96fd6b74f5bfcf8d8d10950ac384e9b71b8e62eee8f99949fcc9fb10553f`

Đã đọc trọn r3, bản vá và hai diff `--no-index` giữa r2 và r3. Các lệnh mẫu không đổi.

## 2. Đối chiếu launcher — ĐẠT

| Finding mã r1 | Kết quả | Bằng chứng |
|---|---|---|
| M-01 `trust-theo-duong-dan` | ĐÃ VÁ THẬT | Profile giả có trust khác đường dẫn trả 15 `entry_missing`, đúng đường dẫn trả 0 `exact_entry`, đặt false trả 15 `explicit_false`. |
| M-02 `dien-giai-ma-thoat` | ĐÃ VÁ THẬT | Hàng diễn giải mã 13 đã bỏ. Không còn hướng dẫn bắt buộc đọc đầu ra không tồn tại. |

Đã rà từng câu thêm về mã 2, 15, 18, các khẳng định tuyệt đối và chẩn đoán, đối chiếu `launcher.py:1826–1864,1987–2148,3376–3412,3776–3782,3811,3847–3850,7708–7717`.

Bốn khóa sổ, đường dẫn sổ, ba trạng thái bổ sung và thứ tự ưu tiên mã thoát đều phù hợp.

## 3. Áp bản vá — ĐẠT

Áp sạch trên bản sao tạm của nền `93ada135f6b702c21e6f30efd1395b044def4b2a`.

| Tệp | Thêm | Bớt |
|---|---:|---:|
| `.agents/skills/work-packet/SKILL.md` | 22 | 0 |
| `.claude/skills/work-packet/SKILL.md` | 31 | 0 |
| `docs/GOI_AGENT_DA_NEN.md` | 45 | 1 |
| **Tổng** | **98** | **1** |

`git diff --check` rc 0. `doctrine-scan` rc 0, quét 20 tệp. Cả ba liên kết tương đối tồn tại. Các tên mục được trỏ đều khớp duy nhất.

## 4. Ngoại lệ A1 — ĐẠT

Ngoại lệ giới hạn ở câu hoặc ô bảng mới, phải gắn finding review mã r3, ghi ID trong commit, giữ nguyên luật launcher, lệnh mẫu và E3, giới hạn 130 dòng thêm và được reviewer sau xác nhận đã vá thật.

Không thấy đường hợp lệ để đổi phạm vi hoặc né review. Phù hợp PROTOCOL §3.2 và INV-08. Đổi hợp đồng vẫn cần revision mới.

## 5. Lease, ADR và nghiệm thu — ĐẠT

- Lease r3 g2 thay r1 hai chiều phù hợp `lease_publish.py:918–960`.
- ADR-0053/0055 có OID đúng. Kiểm tra blob tại commit và cha trả 0/128. Cả hai thuộc first-parent `origin/master` cục bộ, clone không shallow.
- ADR-0069 khai đúng. Đây là lời gọi đặc tả đầu tiên của r3. Review Class `sensitive` phù hợp.
- **M3:** bước 1 không khớp làn lưu trữ → bước 2 không khớp đường dẫn, dòng mã hoặc khai báo bắt buộc → bước 3 khớp cả ba tệp Markdown. Chốt Windows `not_required`.
- **M9:** `full_mutant_audit` không bắt buộc. Giữ nghĩa vụ CI.

A1–A5 đều có phép đo làm đỏ, lần lượt là sai phạm vi hoặc byte, sai hành vi, sai kết quả chạy mẫu, sai doctrine hoặc liên kết, thiếu review hoặc CI đúng SHA.

## 6. Săn thêm

| Giả thuyết | Nơi kiểm tra | Kết luận |
|---|---|---|
| Mã 18 đè trạng thái 16/17 | `launcher.py:3776–3782,3848` | KHÔNG PHẢI LỖI |
| Bỏ probe vượt chốt trust | `launcher.py:3405–3412` | KHÔNG PHẢI LỖI |
| Dispatch sai `runner_set` | `launcher-windows.yml:20–27,49` | KHÔNG PHẢI LỖI |
| Sai thứ tự dọn hậu merge | ADR-0070 D1, D10 và đặc tả §4 | KHÔNG PHẢI LỖI |
| Không thay `{PROMPT_FILE}` | `launcher.py:3511–3523` | KHÔNG PHẢI LỖI |

## Bảng lớp

| class_slug | Finding mở | Mức cao nhất còn mở | Trạng thái |
|---|---|---|---|
| `dien-giai-ma-thoat` | Không | — | Đóng |

Tỷ lệ đóng lớp 1/1. Không có finding P0–P3 mới.

**Không đo được:** độ mới của ref remote do cấm fetch, lease trực tuyến, A3 đầy đủ trên Linux và Windows tại HEAD thi công tương lai, A5 trên HEAD ấy.

Đã ghi [ket-qua.json](../runs/6d8fcce1/ket-qua.json) đúng 12 khóa, UTF-8 không BOM. `kiem-verdict --truoc` rc 0. Checkout vẫn sạch.

KET_LUAN: approve
