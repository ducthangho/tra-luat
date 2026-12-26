Reviewed commit: a7679739f74ab2cae9df998a5567c7de1831068f

**Review độc lập lượt 2 — wp1906-pha2 r3 g2**

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 trên `89b17f6ca9f89a79fb2a4632f70477b622fe9272`. Đã đọc báo cáo và JSON verdict, kiểm lại cả hai lớp trên H.

### M-01 — `trust-theo-duong-dan` — P2 — ĐÃ VÁ THẬT

`docs/GOI_AGENT_DA_NEN.md:638–640,653` đã sửa điều kiện theo đường dẫn workspace.

Phản chứng tự đo trên cùng clone sạch, profile giả, không truyền cờ trust tạm:

- `entry_missing` trả 15.
- `exact_entry` với trust `true` trả 0, giữ nguyên dữ liệu cấu hình.
- Trust `false` kể cả khi truyền cờ trust tạm và `--bo-qua-probe` vẫn trả 15.

Khớp `launcher.py:1852–1864,2064–2072`. Cả hai adapter dùng đúng điều kiện clone chưa được trust. Cách chữa theo lớp đã bao phủ các biểu hiện trong ba tệp.

### M-02 — `dien-giai-ma-thoat` — P2 — ĐÃ VÁ THẬT

`docs/GOI_AGENT_DA_NEN.md:638–662,841,852–853`.

Tự gọi `_ma_doctor([], [], True, ['cham'])` được 13, đổi `True` thành `False` được 0. Phản chứng lượt trước vẫn đúng với launcher. r3 đã loại bỏ câu diễn giải sai khỏi bảng.

Đã quét lại toàn bộ mã còn được phần sửa diễn giải. Đo độc lập được 2 khi thiếu `--require-clean`, 15 khi thiếu trust và 18 khi mô phỏng lỗi gỡ trust. Không phát hiện biểu hiện sai cùng lớp. Các hàng 13–17 thuộc phạm vi đã loại trừ của r3.

## 1. A1 — ĐẠT

- SHA-256 đặc tả `ca7ee4b4f5cf45e1b27d5803668193c4fc972b56e3bb5b00a0a89bd7207e5741`.
- SHA-256 bản vá `2b9d96fd6b74f5bfcf8d8d10950ac384e9b71b8e62eee8f99949fcc9fb10553f`.
- H có duy nhất cha B `93ada135f6b702c21e6f30efd1395b044def4b2a`.
- `git diff --numstat` đúng ba tệp, lần lượt 22/0, 31/0, 45/1.
- Áp bản vá lên byte gốc của B trong thư mục nháp, cả ba kết quả giống từng byte với H.
- `git diff --check` rc 0.

## 2. A2 — ĐẠT

Đã đối chiếu các phần thêm với `launcher.py` và bốn nhóm ca `r1906_vong_doi`, `r1906_tu_choi`, `r1906_go_moi_duong`, `r1906_phuc_hoi`.

Các cờ, điều kiện cấp trust, bốn khóa `tam_trust_*`, đường dẫn sổ, tám trạng thái terminal và quy tắc ưu tiên mã thoát đều phù hợp.

Mô phỏng lỗi gỡ trust cho kết quả `trust_tam_chua_go`, launcher trả 18, `ma_thoat=0`, `tam_trust_da_go=false`. Dọn khi launcher còn sống trả 18, sau khi launcher kết thúc trả 0 và cấu hình giả được phục hồi.

Không phát hiện câu mới khiến người đọc thực hiện sai.

## 3. A3 — ĐẠT trên Windows

Dùng clone sạch đúng H và `claude.exe` giả. Đặt cả `HOME`, `USERPROFILE` trong thư mục nháp, gỡ hai biến cấu hình được chỉ định.

| Mẫu | Run | Dọn | Trạng thái | Thêm/gỡ trust |
|---|---:|---:|---|---|
| PowerShell `.agents` | 0 | 0 | `xong` | true/true |
| Git Bash `.claude` | 0 | 0 | `xong` | true/true |
| Git Bash tài liệu | 0 | 0 | `xong` | true/true |

Cả ba mẫu truyền đúng đường dẫn `prompt.snapshot` cho con, nội dung snapshot khớp prompt và dữ liệu cấu hình giả sau lượt khớp trước lượt. Đã thêm `-B` theo yêu cầu phiên và loại WindowsApps khỏi PATH thử nghiệm.

## 4. A4 — ĐẠT

`doctrine-scan --root .` rc 0, quét 20 tệp, 0 chỗ chép doctrine.

Cả ba liên kết tương đối mới có tệp đích trong H. Năm tên mục được trỏ đều khớp đúng một tiền tố tiêu đề.

## 5. PROTOCOL, ADR và workflow

Hai adapter thống nhất luật phóng agent, điều kiện trust và con trỏ ngoại lệ.

Đã đối chiếu `runner_set=windows-and-ubuntu`, sự kiện `labeled`, điều kiện nhãn và ma trận `ci.yml`. Hướng dẫn E3 phù hợp quyết định đã duyệt.

Con trỏ dọn hậu merge phù hợp ADR-0070 D1/D10, bao gồm nhả lease giữa hai đợt. Không phát hiện mâu thuẫn.

## 6. Windows và M9

- M3 bước 1 không khớp vì PR không thuộc làn lưu trữ.
- Bước 2 không khớp vì không chạm đường dẫn hay dòng mã bắt buộc và đặc tả không khai `required`.
- **Bước 3 khớp đầu tiên** vì toàn bộ diff là Markdown. Windows `not_required`.
- M9 `full_mutant_audit` không bắt buộc. Nghĩa vụ CI vẫn giữ nguyên.

## 7. Săn thêm ngoài tiêu chí

| Giả thuyết | Nơi kiểm tra | Kết luận |
|---|---|---|
| PID tái sử dụng làm dọn nhầm | `_launcher_da_chet`, `r1906_phuc_hoi` | KHÔNG PHẢI LỖI |
| Sổ sống của workspace khác chặn mọi lượt | `_chan_neu_vuong`, ca `w2` | KHÔNG PHẢI LỖI |
| Gỡ trust làm mất dữ liệu dự án khác | `_go_mot_trust_tam`, ca `du-an-khac` | KHÔNG PHẢI LỖI |
| Cờ bỏ probe vượt được trust `false` | `lenh_run`, phép chạy độc lập | KHÔNG PHẢI LỖI |
| Mã 18 đè lỗi ghi workspace | `launcher.py:3848–3849`, ca `ghi-ws` | KHÔNG PHẢI LỖI |
| Dọn khi launcher còn sống xóa trust đang dùng | `lenh_don_trust_tam`, phép chạy độc lập | KHÔNG PHẢI LỖI |

## Bảng lớp

| class_slug | Finding nguồn | Mức cao nhất còn mở | Trạng thái |
|---|---|---|---|
| `trust-theo-duong-dan` | M-01 | — | Đóng |
| `dien-giai-ma-thoat` | M-02 | — | Đóng |

Đóng 2/2 lớp, 2/2 biểu hiện. Không có finding mới. Không còn P0–P3 mở.

**Không đo được trong lượt này:** Bash trên Linux native, Claude Code thật, CI và selftest đầy đủ của A5. Chưa xác nhận đủ điều kiện merge.

Đã ghi [ket-qua.json](../runs/bf2d1335/ket-qua.json) đúng `verdict_lop.v1`, UTF-8 không BOM, đủ 12 khóa. `kiem-verdict --truoc` xác nhận hợp lệ, rc 0. Checkout được giao vẫn sạch.

KET_LUAN: approve
