Reviewed head: be8330cced57ef866065057a3934f87a488c8edd

**Approve đặc tả r2.** Không có P0, P1, P2 mở. Còn hai P3 cần đóng hoặc được miễn theo M1 trước merge.

Tree `a5a5e7fe9d7c7797a185d25b9376e9846498eccc`. SHA-256 đặc tả và bản vá đều khớp.

## A. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 `8bfe7f51c69b12e1168bb3119aae1035ebaafa4d`.

- **N02 — VÁ HỜ.** A9 loại đúng `docs/.MẢNH NGHỈ.md` và nhận đúng lượt nghỉ thật. Tuy nhiên, đường dẫn chứa ký tự xuống dòng vẫn tạo được nguyên dòng báo nghỉ trong log chạy đủ. Tái hiện với 8/8 số mảnh.

## B. Finding

`ĐT` là `cong-cu-nghi-pr-r2.md`.

| Mã | Mức | class_slug | Tệp:dòng | Sai gì, phép đo và cách vá |
|---|---|---|---|---|
| N02 | P3 | `dieu-kien-chon-canary` | ĐT:98, `ops/cong_cu_chon.py:83,120` | Trên Git thật, tạo đường dẫn gồm `docs/test`, LF, nguyên dòng nghỉ của mảnh k, LF, `.md`. Bộ phân loại trả `day_du`. Wrapper gọi lệnh đủ giả lập rc 7 nhưng lý do `PR chạm` in nguyên dòng nghỉ đúng k. Đặt log này trước lượt nghỉ thật thì A9 chọn nhầm, có thể báo đỏ oan. Mã hóa ký tự điều khiển trong mọi lý do ghi log và thêm đối chứng cho cả tám mảnh. |
| N07 | P3 | `ap-nguyen-van` | ĐT:46,141 | Định nghĩa đo được nhưng bỏ sót mode Git. Trong index tạm, lần lượt dùng `git update-index --chmod=+x` cho từng tệp của G. Cả 5/5 lần không có xung đột, dãy dòng thêm/bỏ vẫn giống từng byte nhưng tree đều đổi. Riêng `ops/cong_cu_chon.py` cho tree `d5835c9969d4bcaf7b820ff7400c7850bf116d61`. Bổ sung kiểm tập đường dẫn, trạng thái và mode bằng `git diff --raw` cùng phép so nội dung. |

## C. Bảng lớp

| class_slug | Finding | Nguồn | Cao nhất mở | Phép kiểm đóng |
|---|---|---|---|---|
| `dieu-kien-chon-canary` | N02 | Lượt 2–3 | P3 | Log chạy đủ chứa đường dẫn nhiều dòng không được chọn |
| `ap-nguyen-van` | N07 | Lượt 3 | P3 | Bác cả năm biến thể đổi mode |

Đóng 0/1 lớp mở từ lượt trước. Một lớp mới.

## D. Đã đo và chưa đo

**Passed**, Linux, Python 3.13.18, rc 0.

- `git diff HEAD~2 HEAD~1` đúng 5 tệp, +636/−13, trùng SHA-256 bản vá. So từng tệp với bản r1 tại `4373cdc` cho đủ 649 dòng thêm/bỏ giống nhau.
- R1 áp trực tiếp thất bại rc 1 tại dòng 86 của sổ. `git apply --3way` r1 và `git apply --index` r2 cùng tạo tree G `8f65abc379b5fa4ff12c345f028f9fe8a6da072b`.
- #2247 thêm đăng ký GAS. #2262 sửa bộ thử packet-loop. Vùng vẫn 10 mục, bảng 499 đột biến, 61 ca. Gọi riêng `t16`, `t18` đều đạt. Sổ 47/47, bốn phép kiểm A4 và `actionlint` đạt.
- `python3 ops/cong_cu_chon_test.py` đạt 13/13 ca, 80/80 đột biến.
- `python3 ops/ci_duong_nhanh_test.py --mot-ca` với t56, t111, t114, y04, y12, y13, y17 đạt. 798/798 neo áp được. `chay_tap_dot_bien` giết đúng 111/111 đột biến workflow.
- A2 đúng bốn log. A6 đúng 13 đường dẫn, ba chuỗi sự kiện và 24 ví dụ. Tám mảnh và gom nghỉ rc 0. Sai run, thiếu phiếu, liên kết, job hỏng đều rc 1.
- Tính lại lịch sử 138 merge bằng diff và vùng hiện tại cho 9 nhanh, 23 chạm vùng, 8 đổi mục nạp, 98 nghỉ. Thêm launcher còn 85.

**Failed** gồm hai phản chứng trên và Ruff 0.17.8 `check --no-cache --select F scripts/tl.py`, rc 1, cùng 12 F821 với nền.

**Skipped** không có trong các ca nhắm đích đã hoàn tất.

**Not_run** gồm ba bộ toàn phần theo giới hạn, Windows và A7–A10. **Not_measured** gồm Actions thật, thời lượng, lease hiện hành và phép dò I/O lịch sử.

Reviewer `openai_codex / codex_cli / machine`, họ `openai`. Checkout được giao ngoài sandbox, sạch đầu và cuối.

Đã ghi `ket-qua.json` đúng đường dẫn yêu cầu. `packet_loop.py kiem-verdict --truoc …` trả **HỢP LỆ**, rc 0.

## E. Windows M3

Bước 1 không khớp. Bước 2 khớp `.claude/dev/**` và `.github/workflows/**`. `_phan_loai_windows` trả **required**. Miễn xét riêng theo exact SHA.

KET_LUAN: approve
