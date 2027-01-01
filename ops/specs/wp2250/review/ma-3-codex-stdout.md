# REVIEW MÃ wp2250 · Lượt 3

**Đề nghị sửa trước khi duyệt.** Có 1 P2 chặn oan trên HEAD và 7 P3 về độ phủ kiểm thử. Không phát hiện P0 hoặc P1.

[Báo cáo đầy đủ](/tmp/wp2250-m3/bao-cao.md) · [Verdict JSON](/tmp/wp2250-m3/ma-3.json) · [Ma trận đột biến](/tmp/wp2250-m3/ma-tran.md) · [Script tái hiện F17](/tmp/wp2250-m3/f17.py)

## ĐỊNH DANH ĐÃ KIỂM

- HEAD `4648541b219d23489a32a2cb1d2ee0adbf58b51a`
- Tree `9c66e687f9d9e846869bfc5144692750e8271eb9`
- Base `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d`
- Patch-id `adb0d81cd5593a54c3df231627b5d0793ae3bf65`
- Reviewer `openai_codex / codex_cli / machine`
- Review Class `sensitive`. Windows `required` theo M3 bước 2, được miễn chạy trong lượt này.

Clone thiếu ref `origin/master`. Đã xác minh trực tiếp object base, chuỗi commit và bản vá. Đây là review ứng viên trước lease theo chỉ thị được giao.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F04 | ĐÃ VÁ THẬT | Cả ba đột biến dùng sai ref hoặc HEAD đều bị bắt. |
| F11 | ĐÃ VÁ THẬT | Bắt được cả hai thứ tự ref, dòng trùng và dòng cụt. |
| F12 | ĐÃ VÁ THẬT | Phân biệt đúng rc âm, 0, 1 và 128. |
| F13 | ĐÃ VÁ THẬT | Khớp base 16/16 tổ hợp. Bắt được mất môi trường rỗng và bỏ trần timeout. |
| F14 | VÁ HỜ | Đã bắt `runs[0]`, nhưng hai bản lấy run cuối vẫn xanh 36/36. |
| F15 | ĐÃ VÁ THẬT | Bắt đủ năm trường thông báo sai và ba đột biến thứ tự trên 10/10 seed. |
| F16 | ĐÃ VÁ THẬT | Kiểm đúng đường dẫn, cờ Git, loại blob và header. |

## FINDINGS

**F17 · P2 · `k2-phan-cach-revision-duong-dan`**

`packet_loop.py:3294,3300–3301` truyền khoảng commit cho `rev-list` mà thiếu `--` kết thúc phần revision.

Đã dựng checkout sạch, B = M, H theo dõi thư mục `<B>..<B>/report.md`. Giao hai tập rỗng nhưng Git trả 128 vì tên đường dẫn trùng khoảng commit. CLI HEAD trả 12 với `KHÔNG ĐO ĐƯỢC: K2 tập P lỗi`.

Đối chứng trên bản sao thêm `--` cuối cả hai lệnh cho kết quả đúng. Trường hợp workflow thực sự thay đổi vẫn bị chặn. Cần đồng bộ kỳ vọng argv tại `packet_loop_test.py:23452`.

Các finding còn lại đều là P3.

| ID | Vị trí trong `packet_loop.py` | Thiếu sót |
|---|---|---|
| F14 | 3328, 3338 | Chưa đảo thứ tự danh sách run. |
| F18 | 3266, 3269, 3274 | Chưa khóa đủ dấu của rc Git. |
| F19 | 2680–2686 | Chưa khóa chính xác biên deadline và timeout. |
| F20 | 2688–2689 | Chưa bắt đột biến bỏ từng loại ngoại lệ. |
| F21 | 3286–3288 | Chưa khóa số bản ghi và số trường header. |
| F22 | 3265–3304 | Một số thông báo có thể ghi sai ref, OID hoặc rc. |
| F23 | 2667–2674 | Chưa khóa đủ biên danh sách biến môi trường. |

Báo cáo đầy đủ ghi từng đột biến, đầu vào phân biệt, kết quả và đề xuất sửa.

## BẢNG LỚP

| class_slug | Finding mở | Mức cao nhất |
|---|---|---|
| `k2-phan-cach-revision-duong-dan` | F17 | P2 |
| `k2-nguon-goc-nhanh-dich` | Đóng | — |
| `k2-phan-loai-loi-git` | F18 | P3 |
| `doi-chung-va-do-phu-r1` | F14, F19, F20, F21, F23 | P3 |
| `dieu-kien-va-dau-ra-ca-comment` | F22 | P3 |
| `neo-va-ngu-nghia-dot-bien` | Đóng | — |

Tỷ lệ đóng lớp r2 → r3 là **1/4 = 25%**, sau 20% ở chuyển tiếp trước. Đã chạm điều kiện dừng vòng vá để xét lại cách làm theo protocol §12.

## TỰ ĐO

| Phép đo | rc | Kết quả |
|---|---:|---|
| Bộ tập trung | 0 | 36/36 ca, 95/95 đột biến bị bắt |
| Ruff HEAD và base | 1, 1 | Cùng 16 lỗi, delta 0 |
| Đối chứng ngược #2182 | 0 | HEAD xanh, base đỏ đúng lý do |
| Đồ thị 37 commit | 0 | 72/72 đúng |
| Ma trận bảy trạng thái workflow | 0 | 196/196 đúng |
| Chạy lại đột biến lượt 2 | 0 | Bắt thêm 25/28 bản từng sống |
| `kiem-verdict --truoc` | 0 | JSON hợp lệ |
| So snapshot đầu–cuối | 0 | 22.931 tệp khớp hoàn toàn |

Không chạy CI, Windows thật, full mutant audit và full selftest theo miễn trừ. Checkout được giữ nguyên.

## VERDICT

**0 P0 · 0 P1 · 1 P2 · 7 P3**

Verdict đã ghi tại `/tmp/wp2250-m3/ma-3.json` và kiểm hợp lệ với verdict lượt 2.

KET_LUAN: request_changes
