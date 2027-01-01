Reviewed head: 3324d13c5f893f5a864e4153e9ac3daf590377f2

**Yêu cầu sửa r2.** Còn 8 finding thuộc 8 lớp, gồm 1 P1, 6 P2 và 1 P3. F10 mới chặn CI của chính bản vá.

Tree `8d2ef65abf55f61ab939e311171fd528e7282d29`. Băm đặc tả và bản vá khớp. Kho không có thay đổi sau review.

## A. ĐỐI CHIẾU LƯỢT TRƯỚC

- **F01 — ĐÃ VÁ THẬT.** Merge thật có diff gốc chỉ thấy tài liệu, hợp hai diff bắt `dich.py`. Push hai commit cũng bắt sửa ở commit trước.
- **F02 — VÁ HỜ.** Package `lease_publish_test` làm `t5_thoat_som` chuyển từ `giet_that` sang `tin_dung_gia`, nay chạy đủ. Thuộc tính Git cấp dưới vẫn lọt.
- **F03 — VÁ HỜ.** Run khác, thiếu phiếu và symlink lá đều rc 1. Symlink thư mục và phiếu cũ khi mảnh chạy lại hỏng vẫn được nhận.
- **F04 — VÁ HỜ.** Gom sai chế độ bị bác, bảng rỗng gọi lệnh cũ. `BAN_KINH` đặt rỗng vẫn cho nghỉ.
- **F05 — VÁ SINH LỖI MỚI.** Tám luật bác sai mảnh và Windows. Phép `--am-buoc` hỏng ở 7/8 mảnh.
- **F06 — VÁ HỜ.** Gom bác bảng trộn 496/499 thiếu hai tên. `c09` bắt đổi cron và bỏ dispatch, nhưng lọt ma trận sai kiểu.
- **F07 — VÁ HỜ.** `_b4_che_do` trả `du` với tám job, `khac` với bảy. §7 đã khai cờ siết và shadow, còn thiếu nhóm fallback bắt buộc.
- **F08 — VÁ HỜ.** Dispatch hồ sơ mặc định ra `duong_nhanh`, ép `day_du` đúng. Chú thích workflow vẫn khẳng định ngược lại.
- **F09 — ĐÃ VÁ THẬT.** Đếm 138 merge từ 20-12 giờ Việt Nam tới `70d6748`, được 9 nhanh, 129 đầy đủ, 19 chạm vùng, 110 nghỉ.

## B. Finding còn mở

| ID | Mức | class_slug | Tệp:dòng | Phản chứng và cách vá |
|---|---|---|---|---|
| F10 | P1 | `allowlist-ghim-bam-tep-khac-khong-canh-head` | `ops/gate_output_doi_chieu.py:32–36,188` | Băm mới `54234fb7…` vắng trong `BO_SINH`. `wx04`, `wx05` cùng rc 3, hồ sơ trả `bo_sinh_la`. Nền rc 0, thêm băm v4 trên bản sao cũng rc 0. Mở rộng write set, cập nhật danh sách và trần. |
| F02 | P2 | `phu-thuoc-thuc` | `cong_cu_chon.py:40–45,65–69` | `ops/.gitattributes` đổi 9.663 dòng của bộ thử sang CRLF vẫn nghỉ rc 0. `ops/yaml.md` lại chạy đủ. Kiểm thuộc tính ở mọi thư mục cha và dạng tệp Python thực sự nạp được. |
| F03 | P2 | `nguon-phieu` | `cong_cu_chon.py:95–105`, `ci.yml:706` | Mô phỏng attempt 2 có thêm module ngoài trùng tên, mảnh gọi lệnh cũ rc 5, gom dùng tám phiếu cũ rc 0. `manh` là symlink cũng rc 0. Kiểm kết luận nguồn, điều kiện tái dùng và cả đường dẫn phiếu. |
| F04 | P2 | `cong_cu_chon.py:101` | `cong_cu_test.py:8473` | Lớp `che-do-nghi`. `BAN_KINH=""` cùng `MANH=0/8` sinh phiếu 499, trái `[C-ca-hai]`. Kiểm sự hiện diện của biến. |
| F05 | P2 | `doi-chieu-log` | `danh_gia_gate.py:29–31,145–154` | `am()` lấy luật đầu cùng nhãn. Mảnh 1–7 vẫn `passed` sau phản chứng. Tám log 499 và gom 1 cũng `passed` 9/9. Chọn luật theo job và đối chiếu tổng cùng lượt. |
| F06 | P2 | `phu-bang-tuan` | `cong_cu_chon_test.py:258–260` | Đổi 0,1 thành `false,true` vẫn qua `c09` và actionlint, nhưng `false/8` bị bác. So kiểu chính xác. Gom đồng loạt bảng 496 vẫn xanh, cần khai giới hạn này. |
| F07 | P2 | `ngoai-le-gate` | Đặc tả:114 | Manifest, `.githooks/eol_policy.py`, chính sách gate vẫn nghỉ. Khai ngoại lệ §10.1 đầy đủ hoặc chạy đủ. |
| F08 | P3 | `goi-tay-day-du` | `ci.yml:627` | Bỏ khẳng định push và dispatch luôn `day_du`, đối chiếu cả hai chế độ. |

## C. Bảng lớp

Nguồn lượt 1 `3199af67222d55d6c57221cabbfb4052eb7faa93`, lượt 2 trên SHA đầu báo cáo. Phép kiểm đóng lớp và hướng vá theo bảng A–B.

| Lớp | ID | Cao nhất mở |
|---|---|---|
| goc-diff | F01 | Đóng |
| phu-thuoc-thuc | F02 | P2 |
| nguon-phieu | F03 | P2 |
| che-do-nghi | F04 | P2 |
| doi-chieu-log | F05 | P2 |
| phu-bang-tuan | F06 | P2 |
| ngoai-le-gate | F07 | P2 |
| goi-tay-day-du | F08 | P3 |
| mau-lich-su | F09 | Đóng |
| allowlist-ghim-bam-tep-khac-khong-canh-head | F10 | P1 |

## D. Bằng chứng

**Passed**, Linux, Python 3.13.18, rc 0.

- `python3 ops/cong_cu_chon_test.py` đạt 12/12, 60/60. Ba đột biến cũ đều bị `c01` giết đúng chốt.
- `python3 ops/danh_gia_gate_test.py` đạt 29/29, 35/35.
- `ci_duong_nhanh_test.py --mot-ca` đạt y04, y13, t114. Kiểm 792 neo, 111 đột biến workflow đạt qua hai lượt đo.
- Sổ 46/46, Ruff contract 3 chốt, actionlint sạch.

**Failed:** phản chứng bảng B. Ruff 0.17.8 lint rc 1, 12 lỗi bằng nền.

**Skipped:** không. **Not_run:** ba bộ toàn phần bị giới hạn, Actions thật, Windows. Chưa đo vận chuyển artifact xuyên attempt.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`.

## E. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`. Chốt **required**. Miễn theo đặc tả xét riêng.

Đã ghi `ket-qua.json` đúng đường dẫn. `python3 .claude/dev/packet_loop.py kiem-verdict` kèm `--truoc` trả **HỢP LỆ**, rc 0.

KET_LUAN: changes_requested
