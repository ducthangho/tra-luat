Reviewed head: 53597193808f89ad61909b27f235967009ec1f47

**Yêu cầu sửa r3.** Còn 6 finding thuộc 6 lớp, gồm 4 P2 và 2 P3.

Tree `851ecbe3e3075d3f916e39542c26881e09df0a9c`. Worktree sạch. Băm đặc tả và bản vá khớp. Áp bản vá vào Git index tạm cho tree trùng `HEAD~1`.

## A. ĐỐI CHIẾU LƯỢT TRƯỚC

- **F02 — VÁ HỜ.** `.gitattributes` đổi 9.663 dòng sang CRLF và package làm `t5_thoat_som` chuyển sang `tin_dung_gia` đều kích hoạt chạy đủ. `ops/yaml.md` được nghỉ, nhưng tên nhiều dấu chấm vẫn bị bắt oan.
- **F03 — ĐÃ VÁ THẬT.** Mảnh chạy lại rc 5, gom nhận `failure` cùng tám phiếu cũ trả rc 1. Liên kết thư mục, lá, sai run, thiếu phiếu, dư byte và trộn MANH đều rc 1. Tái dùng hoặc thay đủ phiếu hợp lệ đều rc 0.
- **F04 — ĐÃ VÁ THẬT.** `BAN_KINH` rỗng cùng `MANH` chuyển sang lệnh cũ. Gom bác biến dư rỗng và cả ba chế độ sai.
- **F05 — VÁ HỜ.** `--am-buoc` đạt 9/9, bác sai mảnh và Windows. Log mâu thuẫn giữa các job vẫn được nhận.
- **F06 — VÁ HỜ.** `c09` bắt ma trận `false,true`, đổi cron và bỏ dispatch. Còn lọt biến kế thừa cấp workflow.
- **F07 — VÁ HỜ.** `_b4_che_do` trả `du` với tám job, `khac` với bảy. Manifest và `.githooks` chạy đủ. Ngoại lệ release và selector vẫn thiếu.
- **F08 — ĐÃ VÁ THẬT.** Dispatch hồ sơ mặc định ra `duong_nhanh`, ép `day_du` đúng. Chú thích sai đã bỏ.
- **F10 — ĐÃ VÁ THẬT.** Đối chiếu AST thấy đủ bốn cặp băm cũ, thêm đúng `80c9b961…` v4. `wx02`, `wx04`, `wx05` đều rc 0.

## B. Finding còn mở hoặc mới

| ID | Mức | class_slug | Tệp:dòng | Phản chứng và cách vá |
|---|---|---|---|---|
| F02 | P3 | `phu-thuoc-thuc` | `cong_cu_chon.py:46–50` | `ops/yaml.notes.py`, `ops/json.old.py`, `ops/json.bak/README.md` buộc chạy đủ dù `PathFinder` không tìm thấy module tương ứng trong thư mục thử. Bóc đúng hậu tố nạp được và giữ nguyên tên thư mục. |
| F05 | P2 | `doi-chieu-log` | `danh_gia_gate.py:29–30,122–143,198–218` | Giả lập mất symlink ở tám mảnh và gom, phiếu 496 hợp lệ trong khi gate ghi 499. Đánh giá vẫn `passed` 10/10. RestGia trộn một mảnh đủ với bảy mảnh nghỉ cũng `passed` 18/18. Kiểm đồng nhất chế độ và tổng theo run trước khi kết luận. |
| F06 | P2 | `phu-bang-tuan` | `cong_cu_chon_test.py:258–271` | Thêm `env` cấp workflow đặt `CONG_CU_TEST_BAN_KINH=manh` hoặc rỗng. `c09` và actionlint rc 0, `_doc_che_do` báo `C-ca-hai`. Đổi `merge-multiple` thành `1` cũng lọt. Khoá cấu hình kế thừa và so kiểu cả bước. |
| F07 | P2 | `ngoai-le-gate` | Đặc tả:118 | Sửa riêng `scripts/tl_core/release.py`, `scripts/deploy-package.sh`, `VERSION`, `ops/ci_duong_nhanh.py` hoặc `ci_dang_ky_test.py` đều được nghỉ. Khai đầy đủ ngoại lệ §10.1 hoặc buộc chạy đủ. |
| F11 | P2 | `dieu-kien-chon-canary` | Đặc tả:101,120 | A9 đòi nghỉ khi không chạm vùng. Có 9 merge ngoài vùng vẫn phải chạy đủ, gồm `404dc4ee` sửa workflow tuần. Chọn canary đủ mọi điều kiện M2–M3. |
| F12 | P3 | `cay-nguon-phep-do` | `ket-qua-thu.md:3,22` | Khai mọi phép thử trên cây ghép nhưng phép dò dùng `70d6748`. Hai cây lệch 13 tệp, gồm `ci.yml`. Ghi nguồn riêng từng phép đo. |

## C. Bảng lớp

Nguồn lượt 2 `3324d13c5f893f5a864e4153e9ac3daf590377f2`, lượt 3 trên SHA đầu báo cáo. Phép kiểm đóng lớp theo bảng A–B.

| class_slug | ID | Cao nhất mở |
|---|---|---|
| goc-diff | F01 | Đóng |
| phu-thuoc-thuc | F02 | P3 |
| nguon-phieu | F03 | Đóng |
| che-do-nghi | F04 | Đóng |
| doi-chieu-log | F05 | P2 |
| phu-bang-tuan | F06 | P2 |
| ngoai-le-gate | F07 | P2 |
| goi-tay-day-du | F08 | Đóng |
| mau-lich-su | F09 | Đóng |
| allowlist-ghim-bam-tep-khac-khong-canh-head | F10 | Đóng |
| dieu-kien-chon-canary | F11 | P2 |
| cay-nguon-phep-do | F12 | P3 |

Đóng 4/8 lớp cũ. F02, F05, F06, F07 xuất hiện lần ba. Áp checkpoint ADR-0069 Q3–Q4 nếu cần revision tiếp.

## D. Bằng chứng

**Passed**, Linux Python 3.13.18, rc 0.

- `python3 ops/cong_cu_chon_test.py` đạt 13/13, 69/69.
- `python3 ops/danh_gia_gate_test.py` đạt 29/29, 35/35.
- `--mot-ca` đạt y04, y13, t114. Đủ 792 neo, 111/111 đột biến workflow qua hai lượt, bốn ca cuối chạy với `GIT_CONFIG_GLOBAL=/dev/null` để tắt ký commit thử.
- Sổ 46/46, actionlint sạch. F01 bắt đúng diff cha thứ nhất. F09 tái đo 138 merge, 9 nhanh, 23 đủ, 106 nghỉ.

**Failed** gồm các phản chứng bảng B. **Skipped** không có. **Not_run** gồm ba bộ toàn phần bị giới hạn, Actions thật và Windows. Chưa đo vận chuyển artifact xuyên attempt.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`.

## E. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`. Chốt **required**. Miễn xét riêng.

Đã ghi `ket-qua.json` đúng đường dẫn. `python3 .claude/dev/packet_loop.py kiem-verdict` kèm `--truoc` trả **HỢP LỆ**, rc 0.

KET_LUAN: changes_requested
