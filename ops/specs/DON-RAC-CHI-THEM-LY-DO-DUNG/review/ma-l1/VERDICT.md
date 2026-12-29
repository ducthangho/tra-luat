VERDICT: approve

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/19e4768b/ket-qua.json). `kiem-verdict` xác nhận **HỢP LỆ**, rc **0**.

- SHA review: `864589e9eed8dc73c62a47bd3500af319039f41a`
- Tree: `2d61d4f8ef24be4e92906e0d2b9288cabb09fa1a`
- Nền: `5cba795b41b7d0503b3f068064308a2226194e4a`
- Đặc tả r1/g1: băm khớp `9ceb0129528de083a06b0b3a1a73a9f8849400c33aff03fc8de74f1f927e9b8a`.
- Reviewer: `codex`, họ `openai`; surface `codex_service`, transport `machine`. Môi trường đo: Linux, Python 3.13.18, Git 2.43.0. Model/effort phục vụ không đo độc lập.

**Windows — required.** Theo đúng thứ tự ADR-0060 M3: bước 1 không khớp vì đây là thay đổi mã; bước 2 khớp vì đặc tả khai `windows: required`, đồng thời diff thêm dòng mã chứa `encoding=`. Dừng phân loại tại bước 2.

**Bảng lớp.** Số chỗ tính theo chốt/call site hoặc nhóm ca được nêu; “sạch” giới hạn trong phạm vi đã kiểm.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `moi-truong-git` | K1 chặn đúng tập biến trước xử lý lệnh | 1 call site, 1 helper | — | Sạch | — |
| `neo-thu-muc-git` | K2/K4/K5 xác minh đúng gitdir và gốc cây | 3 chốt, 2 helper | — | Sạch trên Linux | — |
| `neo-nguon-ref-may-chu` | K3 kiểm namespace/HEAD/grafts; K8 hỏi thêm gương | 4 điều kiện | — | Sạch | — |
| `neo-hop-dong-doi-tuong` | K6/K7 giữ đối tượng không có neo đúng yêu cầu | 2 nhánh xử lý, 3 namespace riêng | — | Sạch | — |
| `don-dieu-quyen-don-toan-luot` | Chốt mới chỉ cho đi tiếp hoặc dừng toàn lượt | 5 vị trí tích hợp | — | Sạch trong phạm vi P | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Lỗi vô can không được tính là giết | 9 ca mới, 21 đột biến, 12 đối chứng | — | Sạch | — |
| `kiem-tra-chi-doc-va-loi-dung` | Phép đọc mới không ghi index/ref; lỗi không tiếp tục dọn | 5 helper và K8 | — | Sạch trong phạm vi đo | — |
| `duong-dan-da-nen` | So danh tính đường dẫn bằng `samefile` | 2 vị trí gọi | — | Linux đạt; Windows chưa đo | — |

**ĐỐI CHIẾU C01 — CHƯA VÁ tại blob đặc tả đóng băng; không lặp lại trong mã được review.** Chốt bảy ngày của nhánh dùng `bn.d["luc_utc"]` đã lấy trước K1, không đọc lại đồng hồ muộn: [don_rac.py:151](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:151), [don_rac.py:439](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:439). Chốt thư mục dùng 24 giờ tại [don_rac.py:564](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:564). Ca `y04` vẫn ghim thời điểm biên nhận; phần sửa chỉ dọn ref thay thế của lượt trước tại [don_rac_test.py:881](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac_test.py:881). Không phát sinh finding mã từ C01.

**Findings:** Không ghi nhận finding P0–P3 mới.

**Đã kiểm và sạch**

| Lệnh/phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `don_rac_test.py --mot-ca TEN` | 0 | 9/9 ca `r2162*` và `y04` đạt |
| `chay_dot_bien(...)`, lọc tiền tố `r2162` | 0 | 21/21 giết đúng tín hiệu; 8/8 tự kiểm phân hạng đúng |
| Bốn đột biến chỉ dừng khi áp dụng | 0 | 4/4 trả `TIN_DUNG_GIA` qua `_cham_2162` |
| `independent_probes.py` | 0 | 24/24: Unicode, symlink POSIX, gitfile, đối tượng riêng, đọc không đổi bytes/mtime |
| T3: diff và đối chiếu AST | 0 | 60 dòng thêm, 0 dòng xoá; lời gọi Git cũ được giữ nguyên |
| `do_don_dieu.py OPS MA_NEN '^(r2162\|y04_\|m13e_)'` | 0 | 11 ca; 36 lời gọi giống nền, 28 dừng sớm, 27 lượt áp dụng thật; 0 vi phạm |
| `do_don_dieu_thu.py OPS MA_NEN` | 0 | 9/9 |
| `do_bien_gio.py OPS MA_NEN` | 0 | 8/8 |
| `git diff --check BASE HEAD` | 0 | Không lỗi |
| `ruff check --no-cache --select F` trên hai tệp | 0 | `All checks passed!`, Ruff 0.17.8 |
| `doctrine-scan --root .`; `adr-song --root .` | 0 | 21 tệp sạch; 72 ADR khớp 72 dòng |
| Ruff pin/probe contract | 0 | 3 mục, không lỗi |

T4/T4b lần đầu lỗi do bản nền trong scratch thiếu `lease_publish.py`. Đã bổ sung đúng blob nền rồi đo lại; kết quả đầu không được tính là lỗi ứng viên.

`samefile` và đọc HEAD có thể ném `OSError` ra ngoài đường `Dung`; phép tiêm lỗi xác nhận hành vi này. Nó phù hợp điều khoản đặc tả cho phép phép kiểm tự sập và kết thúc lượt, không chứng minh mọi lỗi I/O đều trả rc 3.

[Bằng chứng tổng hợp](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/19e4768b-review/review-evidence.json). HEAD/tree, tracked diff, index diff và danh sách untracked/ignored cuối lượt khớp đầu lượt.

**Không đo được / not_run:** Windows T5/T6; hoa thường, 8.3, junction, đường dài, UNC/subst trên Windows; CI; trọn bộ 107 ca, 289 đột biến, 15 tự kiểm và T4 toàn bộ. Không kiểm nội dung vùng cấu hình bị cấm. Các kết quả chọn lọc trên không thay nghiệm thu đầy đủ.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE:** thiếu Windows, CI và các phép nghiệm thu đầy đủ chưa chạy.

KET_LUAN: approve
