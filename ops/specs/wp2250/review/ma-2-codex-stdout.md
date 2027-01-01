# REVIEW MÃ wp2250 — Lượt 2

**Đề nghị sửa bộ kiểm thử.** Chưa phát hiện trường hợp mã K2 hiện tại cho qua sai hoặc chặn oan. Tuy nhiên, một số đột biến làm sai quyết định vẫn vượt qua toàn bộ 34 ca tập trung.

- [Báo cáo đầy đủ](sandbox:/tmp/wp2250-m2/bao-cao.md)
- [Verdict máy đọc](sandbox:/tmp/wp2250-m2/ma-2.json)
- [Ma trận 55 đột biến độc lập](sandbox:/tmp/wp2250-m2/ma-tran.md)

## ĐỊNH DANH ĐÃ KIỂM

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `m1-k2-base-b` |
| reviewed_sha | `a69a2bf2896da99c1a724376e5a7baca6b86f3b5` |
| Tree | `ba142ba9e5300218857cc5c87a97c945a2363789` |
| Base | `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` |
| Patch-id | `d27634ac41ef35bbb4749251ef004f1f1c37e63d` |
| Review Class | `sensitive` |
| Provider | `openai_codex / codex_cli / machine` |
| Windows M3 | `required`, khớp bước 2 |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |

Đây là review ứng viên trước lease theo chỉ thị được giao. Chưa có generation và spec_hash của lease thi công. Clone không có ref `origin/master`, nhưng đã xác minh đúng object base, quan hệ cha và patch-id. Model và effort phục vụ chưa đo được từ receipt.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | Ref thật kèm hậu tố trả 0, chỉ hậu tố trả 12. |
| F02 | ĐÃ VÁ THẬT | Phân biệt đúng `merge-base` rc 0, 1 và 128. |
| F03 | ĐÃ VÁ THẬT | 0/2.459 mỏ neo thiếu. Đột biến m1174 giết đúng một ca đích, năm đối chứng xanh. |
| F04 | **VÁ HỜ** | 8/9 đột biến cũ bị bắt. Đồ thị có cả nhánh và ref theo dõi cũ vẫn chưa được khóa đầy đủ. |
| F05 | ĐÃ VÁ THẬT | HEAD khớp base 16/16 tổ hợp. Cả năm đột biến cũ bị bắt. |
| F06 | ĐÃ VÁ THẬT | Nội dung, mode, xóa lần lượt cho 12/12/12 trên HEAD và 12/0/12 khi bỏ so mode. |
| F07 | ĐÃ VÁ THẬT | 12/12 ca mới xanh trên từng môi trường Git thừa kế đã thử. |
| F08 | ĐÃ VÁ THẬT | PurePosixPath và PureWindowsPath đều xanh trên mô phỏng Linux. |
| F09 | ĐÃ VÁ THẬT | Đến đúng lỗi tập P. Khôi phục chữ ký cũ làm ca đỏ vì TypeError. |
| F10 | ĐÃ VÁ THẬT | Báo nhầm tip hoặc đảo thứ tự đều bị bắt trên 10/10 seed. |

## FINDINGS

### 1. Mã có đúng luật K2 không?

**Có, trong phạm vi đã đo.** Cả sáu vị trí gọi Git đều qua `g` với `sach=True`. P, Q, phép giao, phép so bytes và thứ tự OID đúng luật.

Đối chiếu độc lập trên đồ thị 37 commit, 18 tip và 72 cặp H–tip cho kết quả đúng 72/72, gồm 36 trường hợp cho qua và 36 trường hợp chặn. Bảy phép thử lỗi Git chọn lọc đều chặn đúng với `KHÔNG ĐO ĐƯỢC`.

### 2. Ca và đột biến có đủ không?

**Chưa đủ.** Còn bảy finding về độ phủ.

| ID | Mức | class_slug | Vị trí và phản chứng |
|---|---|---|---|
| F04 | P2 | `doi-chung-va-do-phu-r1` | `packet_loop.py:3300–3301`. Thay tip bằng ref theo dõi ở P hoặc Q, hoặc H bằng HEAD, đều qua 34/34. Đồ thị phân biệt cho 12 → 0. Cần tách ba đầu mút. |
| F11 | P2 | `k2-nguon-goc-nhanh-dich` | `packet_loop.py:3271–3273`. Lấy dòng đầu hoặc cuối thay vì ref đúng đều qua 34/34. Cần hai ref có OID khác nhau và thử cả hai thứ tự. |
| F12 | P2 | `k2-phan-loai-loi-git` | `packet_loop.py:3269,3278`. Bỏ kiểm rc của ls-remote hoặc đổi `mb != 0` thành `mb > 1` đều qua 34/34, nhưng cho qua sai khi Git trả rc âm. |
| F13 | P2 | `doi-chung-va-do-phu-r1` | `packet_loop.py:2680–2686`. Đổi `if env is not None` thành `if env` qua 34/34. Git thật trả 128 thay vì 0 khi môi trường sau lọc rỗng. Cần kiểm cả sự hiện diện của khóa env. |
| F14 | P2 | `doi-chung-va-do-phu-r1` | `packet_loop.py:3338`. Lấy B từ `runs[0]` qua 34/34. Hai run có B khác nhau làm quyết định sai theo thứ tự danh sách. |
| F15 | P3 | `dieu-kien-va-dau-ra-ca-comment` | `packet_loop.py:3302–3304`. Thay sai B, H, tip, nhánh hoặc bỏ tên workflow đều qua 34/34. Bỏ `sorted` còn sống ở 4/10 seed. |
| F16 | P3 | `doi-chung-va-do-phu-r1` | `packet_loop.py:3268,3274,3281,3288`. Cố định workflow thành ci.yml vẫn qua 34/34 nhưng chặn oan workflow hợp lệ khác. Cần kiểm trực tiếp argv và đường dẫn. |

Các kết quả sai trên được tái hiện bằng đột biến trên bản sao riêng. HEAD nguyên trạng không mắc các lỗi chức năng đó.

## BẢNG LỚP

| class_slug | Finding mở | Cao nhất | Trạng thái |
|---|---|---|---|
| `k2-nguon-goc-nhanh-dich` | F11 | P2 | Mở |
| `k2-phan-loai-loi-git` | F12 | P2 | Mở |
| `neo-va-ngu-nghia-dot-bien` | — | — | Đóng |
| `doi-chung-va-do-phu-r1` | F04, F13, F14, F16 | P2 | Mở |
| `dieu-kien-va-dau-ra-ca-comment` | F15 | P3 | Mở |

Tỷ lệ đóng lớp là **1/5 = 20%**. Đây là chuyển tiếp đầu tiên của chuỗi review mã wp2250. Ba lớp kế thừa đang ở lần xuất hiện thứ tư. F04 lặp hai lượt, cần xét chốt cùng finding ID theo ADR-0069 Q4 trên đường state.

Bản đọc lại mục sổ 8273790327 có `spec_sha256` dài 40 ký tự và ghép bốn slug trong một giá trị `lop=`. Chưa xác nhận mục sổ này đủ điều kiện neo theo Q6.

## TỰ ĐO

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check af10b8c HEAD` | 0 | Passed |
| `python3 ../rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null` | 0 | 34/34 ca, 75/75 đột biến |
| Ruff trên HEAD và base | 1 / 1 | Cùng 16 lỗi, delta 0 |
| Đối chứng ngược #2182 | 0 | HEAD xanh, mã nền đỏ với CLI rc 12 |
| Chạy lại script phản chứng lượt 1 | 0 | 15/20 đột biến từng sống đã bị bắt |
| Đối chiếu đồ thị độc lập | 0 | 72/72 đúng |
| Kiểm snapshot trước và sau | 0 | 22.926 tệp giống hệt |
| `kiem-verdict` với `--truoc` | 0 | Hợp lệ |

**Skipped** bằng 0 trong bộ tập trung. **Not run** gồm Windows thật, CI Windows, full mutant audit và full selftest theo miễn trong chỉ thị. Bare Ruff vẫn failed ở cả hai bản.

Checkout được giữ nguyên. Toàn bộ script, log và phản chứng nằm trong `/tmp/wp2250-m2/`.

## VERDICT

**0 P0 · 0 P1 · 5 P2 · 2 P3.**

Đã ghi và kiểm thành công `/tmp/wp2250-m2/ma-2.json`.

SHA-256 của verdict là `e2ff7cd2155208e8e5f52585bd2257ac93cd16c32ca9ba1c7fa0e09b73c2711d`.

KET_LUAN: request_changes
