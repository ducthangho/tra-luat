Reviewed head: 8025ff1cffca1b427a3af34d9d71149bfcb3aac8

**Yêu cầu sửa.** Còn 4 P2 và 2 P3 thuộc 6 lớp.

Tree `4bc188e30cbc1ad3625775b20a9b515b3c85e88e`. Băm đặc tả và bản vá khớp. Diff thực tế đúng 5 tệp, +635/−12.

## A. Đối chiếu gói tiền nhiệm #2259

Nguồn lượt 5 tại `8964b0496d97e4c28b5d82776a298e46abc33fdc`.

- **F07 — VÁ HỜ.** `_b4_che_do` trả `du` với tám job, `khac` với bảy. Chín log nghỉ đều `not_measured`. Bảng mốc đã tách nghĩa vụ trước merge, nhưng đo bù khác SHA vẫn vướng D2b.
- **F11 — VÁ HỜ.** Hai đối chứng A9 đúng. Checkout nông của `0ebd9fb` trả `IndexError`, đủ lịch sử trả phiếu 499. Vẫn có trường hợp loại nhầm canary hoặc báo đỏ oan.
- **F13 — ĐÃ VÁ THẬT.** Push chỉ thêm `ops/leases/x.yaml` cho `duong_nhanh`, gom thiếu thư mục rc 0. §7.7 đã giới hạn đúng phát biểu về push.
- **F14 — ĐÃ VÁ THẬT.** Git giữ đồng thời `Master` và `master`. Hai thứ tự tên khác hoa thường đều gọi đường đủ ở mảnh và bác phiếu nghỉ ở gom, rc 1. Hai biểu thức YAML giống nhau.

## B. Finding

Tên `ĐT` dưới đây chỉ `cong-cu-nghi-pr-r1.md`.

| Mã | Mức | class_slug | Tệp:dòng | Sai gì, phép đo và cách vá |
|---|---|---|---|---|
| N01 | P2 | `ngoai-le-gate` | ĐT:124–134, `packet_loop.py:4451` | Lấy push có mã kế tiếp để đo bù không đáp ứng neo merge commit của hồ sơ land. `_d2b_kiem` nhận hồ sơ run 53002797245 trên `c1a0188`, trả `neo_head` khi gán cho cha `c606708`. Giữ T2 và §12(a) như hiện tại, đòi chạy lại đúng merge SHA hoặc quy định miễn hợp lệ cho mốc thiếu. |
| N02 | P2 | `dieu-kien-chon-canary` | ĐT:96–106, `cong_cu_chon.py:73` | Cùng merge `68eee5a` đủ lịch sử, cây sạch nhận phiếu 499, thêm thay đổi chưa commit vào `ci.yml` trả `PR chạm`, bị loại khỏi A9. PR sạch thêm liên kết `docs/protocol-link` chạy đủ đúng M3 nhưng A9 coi là lỗi đo. Kiểm cây sạch, phân biệt mọi lý do chạy đủ hợp lệ với lỗi đo. |
| N03 | P2 | `doi-chieu-log` | ĐT:96–97, `cong_cu_test.py:8601` | A10 vẫn đủ dấu hiệu ghi trong tiêu chí khi gom đỏ. Dựng 499 bản ghi hợp lệ rồi đổi một đích thành `qua`, gom rc 1 vẫn in `đột biến=499 · lỗi đột biến=1`. Đòi kết luận thành công, rc 0 và số lỗi 0 cùng run/attempt cho A9–A10. |
| N04 | P2 | `ke-thua-lop` | ĐT:165–176 | Đếm `findings` của năm JSON cho thấy thiếu `nguon-phieu`, `che-do-nghi`, `goi-tay-day-du`, mỗi lớp xuất hiện lượt 1 và 2. ADR-0069 Q3 yêu cầu kế thừa cả ba. Lỗi thuộc cơ chế đếm lịch sử. Sinh bảng từ tập slug từng lượt để tránh mất checkpoint. |
| N05 | P3 | `phu-thuoc-thuc` | ĐT:140, `cong_cu_chon.py:53–56` | **Thêm mới** `.claude/dev/new_probe.py` chứa `import goi_ngoai_chua_khai` vẫn nghỉ 499. Chạy riêng `t1_rc_gop`, `t16` chuyển `qua` thành `giet_that`, số lỗi 0→1. Nền `t16` cũng đỏ nên gate vẫn chặn. Mở rộng mô tả giới hạn sang thêm, xóa tệp được quét. |
| N06 | P3 | `goi-tay-day-du` | `ci.yml:627` | Chú thích vẫn khẳng định push và dispatch luôn `day_du`. Đo cùng thay đổi hồ sơ, push và dispatch `tu_dong` đều nhanh, ép `day_du` mới đủ. Sửa phát biểu theo chế độ thực. |

## C. Bảng lớp

Nguồn lượt hiện tại là SHA đầu báo cáo. Phép kiểm đóng lớp theo bảng B.

| class_slug | Finding | Cao nhất mở |
|---|---|---|
| `ngoai-le-gate` | N01 | P2 |
| `dieu-kien-chon-canary` | N02 | P2 |
| `doi-chieu-log` | N03 | P2 |
| `ke-thua-lop` | N04 | P2 |
| `phu-thuoc-thuc` | N05 | P3 |
| `goi-tay-day-du` | N06 | P3 |

Năm lớp kế thừa tái xuất hiện cần checkpoint `xet_lai_cach_lam` theo ADR-0069 Q3–Q4.

## D. Bằng chứng

**Passed**, Linux, Python 3.13.18, rc 0.

- `python3 ops/cong_cu_chon_test.py` đạt 13/13 và 80/80.
- `python3 ops/ci_duong_nhanh_test.py --mot-ca …` đạt t56, t111, t114, y04, y12, y13, y17.
- 798 neo áp được, 111 nhắm workflow. Đăng ký 46/46, ba chốt Ruff, `actionlint`, `git diff --check` đạt.
- Tái lập 24/24 ví dụ §7, 13/13 đường dẫn A6. Tám mảnh nghỉ và gom đạt. Sai run, thiếu phiếu, job thất bại, liên kết thư mục đều rc 1.
- Lịch sử đúng 138 merge, 9 nhanh, 98 nghỉ, 31 đủ. Thêm launcher còn 85 nghỉ.

**Failed** gồm phản chứng bảng B. Ruff 0.17.8 `check --no-cache --select F scripts/tl.py` rc 1, cùng 12 lỗi ở nền.

**Skipped** có t47 trong phép đo riêng, chạy lại cô lập cấu hình Git thì đạt cả hai cây.

**Not_run** gồm ba bộ toàn phần bị giới hạn và Windows. **Not_measured** gồm Actions thật, thời lượng, artifact xuyên attempt. Không có object `ae0b077` để lặp đúng SHA cũ của F11.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`. Kho nguồn sạch trước và sau.

Đã ghi `ket-qua.json` đúng đường dẫn được giao. `python3 .claude/dev/packet_loop.py kiem-verdict` trả **HỢP LỆ**, rc 0.

## E. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`. `_phan_loai_windows` cũng trả **required**. Miễn xét riêng theo exact SHA.

KET_LUAN: changes_requested
