# ĐỐI CHIẾU LƯỢT TRƯỚC

**wp2243 r2 — review đặc tả lượt 2. Còn mở 2 P2 và 1 P3, thuộc 2 lớp.**

| Định danh | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2243-spec-r1` |
| `reviewed_sha` | `fc46e23205915160846090254f68349aa9c909ae` |
| Tree | `62dd0b9a5201ce42422d8a02af0646ea80bc4eb1` |
| Spec SHA-256 | `04dc2ffeaa70eda0e6a3b3f9fcae5cda999881417427d4c1348790f9227e9de1` |
| Base đã review | `a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43` |
| Base lúc soạn | `b890a24b26be7a3602904ea2f1eb4107c1aed50e` |
| Lượt trước | `910e6c001ded7c8e59c53300aa6ba842c1244315` |

Đã kiểm băm đặc tả trước khi đọc. Băm wp2232 r3 cũng khớp.

### F49 — VÁ HỜ — `doi-chung-va-do-phu-r1`

R2 đã thu hẹp bảo đảm nhất quán đối với hai phản chứng cũ tại dòng 49–55, 67, 429 và 494–500. Tôi chạy lại từng đối chứng trên bản sao độc lập.

| Phép đo | Bản chuẩn | Base mang thay đổi cũ |
|---|---:|---:|
| Hai run `[101,100]`, cùng H khác B | rc 12 | rc 0 |
| Hai run `[100,101]` | rc 12 | rc 12 |
| Chỉ run 101 | rc 12 | rc 12 |
| Chỉ run 100 | rc 0 | rc 0 |
| Cô lập muộn, sau import mất `GIT_INDEX_FILE` | 0/19 đạt | 19/19 đạt |

Hai thay đổi base ấy đã được khai ngoài bảo đảm. Tuy nhiên, tôi dựng được phản chứng mới ngay trong phép tính Q của M1. Cả tám điều kiện và R1 đều xanh. Theo protocol §8.3, lớp này chưa đủ điều kiện đóng.

### F50 — ĐÃ VÁ THẬT — `muc-tieu-va-pham-vi`

Dòng 314–316 xác định hậu điều kiện trên H và chỉ yêu cầu xoá những đăng ký còn tồn tại. Dòng 65, 414–417 và 435 khớp cách hiểu ấy.

| Đăng ký thiếu trên base | Bước 0 | Numstat tệp test |
|---|---|---|
| Không thiếu | 6 rc 0 | +231/-8 |
| `bo_full_history` | 6 rc 0 | +231/-7 |
| `bo_rev_list_wf` | 6 rc 0 | +231/-7 |
| Cả hai | 6 rc 0 | +231/-6 |

Bốn H mô phỏng có cùng tree `a7e6534c250acc0b933270a13ac4d230717a5a96`. Xoá đăng ký ngoài danh sách `bo_loc_pr_k2` làm ba `cmp` trả `1/0/1`, dừng ngay ở Bước 0.

Tôi đọc cụm “xoá hai đột biến” ở dòng 194 theo hậu điều kiện được định nghĩa cụ thể trong cùng mục. Có thể đổi câu tóm tắt thành “bảo đảm hai ID vắng trên H” để tránh cách đọc theo số thao tác.

### F51 — VÁ SINH LỖI MỚI — `moc-do-va-bo-dem`

R2 đã bỏ lời khai “không con số nào mới” và chuyển sang danh sách thay đổi toàn kho. Tôi đối chiếu được đủ 97 đường dẫn. Tuy nhiên, log đo mới cũng trên `b890a24` lại chưa được tính vào ngoại lệ ở đầu đặc tả.

# FINDINGS

## F49 — P2 — `doi-chung-va-do-phu-r1`

**Vị trí** `ops/specs/wp2243.md` dòng 49–55, 125–128, 211–215, 337, 351–397.

**A8 chưa phân biệt được phép loại tổ tiên đầy đủ của H với phép chỉ đi theo cha thứ nhất.**

Trên bản sao `b890a24`, tôi thêm `--exclude-first-parent-only` vào lệnh `rev-list` cũ trong `_kiem_phien_ban_wf`, rồi mô phỏng M1 giữ cờ ấy trong chính lệnh tính Q. Tôi chỉnh ba mỏ neo đột biến cho khớp câu lệnh mới, giữ nguyên phép biến đổi và các ca.

- Base giả lập `9ffe13aa918cf2a0f4df7f442c530613521ee3d8`.
- H mô phỏng `76dac0c3b3bb5be1efbe30b1747eeb8a10d92ab2`.
- Tree `0c1a404288285ce7b09299ebbc6a30bc634a5d22`.
- Bước 0 có sáu rc 0. Cả (a)–(h) và R1 đạt.

Tôi dùng `_c1106` dựng lịch sử sau.

```text
B ── V ── R ── M        master
 \         \
  T ─────── J ── H      nhánh PR
```

V đổi workflow, R khôi phục. M chỉ đổi tài liệu. J gộp với T là cha thứ nhất và R là cha thứ hai. `--base=B`.

| Phép đo | M1 đúng | M1 giữ cờ sai |
|---|---|---|
| P | V, R, M | V, R, M |
| Q | M | V, R, M |
| P ∩ Q | M | V, R, M |
| `kiem-merge` | rc 0 | **rc 12, chặn nhầm K2** |

Đây là lỗi nằm trong phần M1 phải viết theo mục 4. Không cần đổi `_kiem_ci`, giàn test, cấu hình Git hay nguồn đồ thị cục bộ.

Ba lượt wp2232 tập trung kiểm phép đo trước lease. A8 hiện dùng `d3` với các tổ tiên liên quan nằm trên lịch sử tuyến tính của H. Đột biến `chi_P` kiểm việc bỏ Q hoàn toàn, chưa phân biệt cách duyệt các cha của H.

**Đề xuất và phép kiểm đóng.** Thêm một lượt vào A8 bằng `_k2g_chay` hiện có, giữ ID và các bộ đếm. Ép J là commit gộp thực sự để tránh fast-forward. Tôi đã chạy thử riêng lượt này.

| Phiên bản | A8 hiện tại | Lượt bổ sung |
|---|---|---|
| M1 đúng | SONG | SONG |
| Q giữ `--exclude-first-parent-only` | SONG | **GIET** |
| `chi_P` | GIET | GIET |

## F52 — P2 — `doi-chung-va-do-phu-r1`

**Vị trí** `ops/specs/wp2243.md` dòng 230–232, 264–270, 330–331, 361–375.

**Điều kiện (g) để ca trước làm mất biến kiểm tra của ca sau.**

Tôi dựng H trên `b890a24` sạch, chỉ đưa hai lỗi vào mã ca mới thuộc mục 4.

1. A1 quên khôi phục `GIT_INDEX_FILE` trong `finally`.
2. A2 chuyển việc xoá biến ấy vào đầu `doi`, sau lần `git add` đầu tiên của `_c1106`.

Không thay đổi khởi tạo module, `_k2g_chay` hoặc `chay_suite`.

H `5088a73e757385c2227faa59c0b0575aa85db7ad`, tree `4e5053c0b34bf57521e5a8838ab91f43156fb8d3`, đạt đủ (a)–(h) và R1.

| Phép đo | Bản chuẩn | Bản mang hai lỗi |
|---|---|---|
| (g) chạy chung | 19/19 | **19/19** |
| A1 rồi A2 | Đạt, biến được phục hồi | Đạt, biến mất sau A1 |
| A2 chạy riêng | Đạt | `git add -A` rc 128 |
| A2 rồi A1 | Đạt | A2 lỗi rc 128 |
| Chạy riêng 19 ID, đặt lại ba biến trước mỗi ca và kiểm phục hồi | 19/19 | **17/19** |

Lệnh `tt_manh.py k2g2210_ours_nhanh_re_tu_b` trong môi trường (g) trả rc 0 trên bản chuẩn và rc 1 trên bản lỗi, với `nền: 0/1 đạt`.

Biểu hiện này khác phản chứng import đã được loại ở F49 lượt trước. Chính mã ca mới làm mất tiền điều kiện của ca kế tiếp. `GIT_INDEX_FILE` là biến mà đặc tả tuyên bố đo trực tiếp. Các lượt wp2232 chỉ kiểm kết quả gộp, chưa kiểm sự độc lập giữa các ca.

**Đề xuất và phép kiểm đóng.** Trong review mã, chạy từng ID bằng `chay_suite(..., chi_chay={id})` với ba biến của (g) được đặt lại trước mỗi ca, kiểm đúng ID đạt và môi trường được phục hồi sau ca. Dùng đối chứng A1 quên phục hồi và A2 cô lập muộn. Có thể dùng API hiện hành, giữ nguyên quyết định không dựng trình chạy mới.

F49 và F52 cùng lớp thiếu độ phân biệt của phép đo. Hai biểu hiện cần đối chứng riêng vì một biểu hiện phụ thuộc đồ thị commit, biểu hiện kia phụ thuộc trạng thái môi trường giữa các ca.

## F51 — P3 — `moc-do-va-bo-dem`

**Vị trí** `ops/specs/wp2243.md` dòng 12–13, 47, 428, 497–498, 510–511, 518–520.

Dòng 12–13 chỉ loại `$DO/buoc0_b890a24.log` khỏi lời khai mọi con số đều trên base đã review. R2 thêm `$DO/buoc0_name_status.log`, đo trên `b890a24` lúc `2027-01-01T03:36:00Z`.

Tự đo bằng `git diff --name-status a1d97f0 b890a24` cho 97 tệp, gồm 7 dưới `.agents/skills` và 90 dưới `ops/land`, 0 trong năm đường dẫn nêu ở mục 8.8. Danh sách khớp từng dòng với log mới.

So hai cây hiện vật wp2232 và wp2243 cho 21 tệp giữ nguyên, hai `D` và hai `A`. Mục 9 ghi đúng cả hai log mới.

**Đề xuất và phép kiểm đóng.** Giới hạn câu đầu tệp vào số nền K2 trên `a1d97f0`, dẫn tới bảng nguồn từng phép đo ở mục 9. Đối chiếu toàn bộ hiện vật A/D/M và các câu khai base sau mỗi lần thêm log.

# BẢNG LỚP

Đã đếm lại từ mục 7 wp2232 r3 và ba JSON verdict tại `a628956a9b50771b124ebc04d82018e4aa9db0e8`.

| `class_slug` | Sau wp2232 | Vào wp2243 | Lượt 1 | Lượt 2 | Trạng thái |
|---|---:|---:|---:|---:|---|
| `doi-chung-va-do-phu-r1` | 5 | 2 | 3 | **4** | Mở, F49 và F52 P2 |
| `moc-do-va-bo-dem` | 4 | 2 | 3 | **4** | Mở, F51 P3 |
| `muc-tieu-va-pham-vi` | 2 | 2 | 3 | 3 | Đóng, F50 |
| `phan-chung-kiem-tra-chung` | 2 | 2 | 2 | 2 | Không phát sinh |
| `don-thu-muc-tam` | 2 | 2 | 2 | 2 | Không phát sinh |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | 2 | Không phát sinh |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | 2 | Không phát sinh |

Ba lớp `neo-so-xet-lai-cach-lam`, `dieu-kien-dung-som`, `ke-thua-lop` không kế thừa. Không có lớp mới hoặc tái mở.

**Hội tụ đạt 1/3 = 33,33%.** Đây là chuyển tiếp đầu tiên dưới 50% của wp2243. Hai lớp lên lần 4. F49 và F52 cùng lớp chỉ tính một lần trong lượt này.

Đã kiểm [sổ lượt 1](https://github.com/ducthangho/tra-luat/issues/2243#issuecomment-8272200372) và [bản chiếu review](https://github.com/ducthangho/tra-luat/issues/2243#issuecomment-8272197118). Sổ đạt đủ năm vế ADR-0069 Q6, neo đúng ba lớp, đúng SHA và spec hash. `created_at=updated_at=2027-01-01T03:34:50Z`, nằm giữa hai verdict. Không có dòng `bac:`. Hai sổ wp2232 `8261532139`, `8262074572` cũng đạt Q6. Sổ `8262438689` ghi dừng lượt 3.

**Dừng vá để xét lại cách làm** theo ADR-0069 Q4. Hai dòng cần neo vào sổ mới của lượt này là

```text
lop=doi-chung-va-do-phu-r1 loai=dac_ta luot=2
lop=moc-do-va-bo-dem loai=dac_ta luot=2
```

Chưa chạm lần 5 hoặc hai chuyển tiếp liên tiếp dưới 50%. Giữ chốt `finding_id` lặp hai lần nếu đi đường state. Lượt này là lời gọi Codex thứ hai của packet, thứ nhất trên r2, đã dùng hai trong ba revision thông thường.

# TỰ ĐO

## 1. Bước 0 và bảng thay đổi base

Chạy nguyên văn dòng 35–39 bằng Bash trên từng clone tạm độc lập. Sáu cột rc theo thứ tự `tt_manh`, `dung_ky_vong`, `cmp ke`, `cmp do`, `cmp ok`, `diff`.

| Base hoặc thay đổi | Sáu rc | Điểm dừng |
|---|---|---|
| `a1d97f0` | `0/0/0/0/0/0` | Đi tiếp |
| `b890a24` | `0/0/0/0/0/0` | Đi tiếp, 97 đường dẫn |
| Đổi tên `bo_loc_event_push` | `0/0/1/0/1/0` | Bước 0 |
| Thụt `return ket` sau bản vá wp2195 | `1/0/0/0/1/0` | Bước 0 |
| Đổi cụm chữ protocol §8.3 | `1/0/0/1/1/0` | Bước 0 |
| Nối mỏ neo `bo_kiem_duong_dan_wf` | `0/0/0/0/0/0` | Mục 5 |
| CI 16 → 15 mảnh | `0/0/0/0/0/0` | R3(iii), chưa chạy CI |
| Thiếu `bo_full_history` | `0/0/0/0/0/0` | Không dừng |
| Chỉ đổi mode | `0/0/0/0/0/0` | Không dừng |
| Bản vá đóng băng wp2195 | `0/0/0/0/0/0` | Đi tiếp |
| Hai thay đổi base của F49 cũ, chạy riêng | Mỗi bản 6 rc 0 | Ngoài bảo đảm |
| Cờ tính Q sai của F49 lượt này | `0/0/0/0/0/0` | Xanh giả |

Phản chứng mỏ neo trên H `f851298af67915fe3239a0539dd6b59ddd9efe3b`, tree `809847c64047f808d08eeff6368fae1035eac631`, cho `TT_MANH: rc=1 ca=41 dot_bien=67 luot=66`, ba diff `0/1/1`. Có dòng đỏ đúng tên đột biến.

Bảy dòng lịch sử khớp nguồn `dac_ta-{1,2,3}-codex-stdout.md` của wp2232. RC tổng của khối Bước 0 vẫn bằng 0 ở các phản chứng đỏ do `rm` cuối khối. Đặc tả đã chỉ đúng cách đọc sáu dòng riêng.

## 2. Mô phỏng M1, A1–A20 và R1

H đối chứng trên `a1d97f0` là `6ab6a36115477130323d04497e926f93ca693eee`, tree `f9a74b584fca6a935ba3868aa6568ba7a2648ffb`.

Chạy `python3 "$DO/tt_manh.py" k2g2156_ k2g2210_`, ba lệnh diff, môi trường (g) và `doi_chung.py` của (h).

| Tiêu chí | Đối chứng | F49 sai Q | F52 sai cô lập |
|---|---|---|---|
| (a)–(c) | 0/0/0 | 0/0/0 | 0/0/0 |
| (d) | 41/41, bỏ qua 0 | 41/41, bỏ qua 0 | 41/41, bỏ qua 0 |
| (e) | ĐẠT | ĐẠT | ĐẠT |
| (f) | 0, 41/67/67 | 0, 41/67/67 | 0, 41/67/67 |
| (g) | 0, 19/31/31 | 0, 19/31/31 | 0, 19/31/31 |
| (g) diff 31 ID | 0 | 0 | 0 |
| (h) | rc 0 | rc 0 | rc 0 |
| R1 | Đạt | Đạt | Đạt |

Cả ba có đúng 35 đột biến `k2g2156_` và 32 `k2g2210_` được ghi `ok`. Điều kiện (h) đều cho `SONG,SONG → SONG,GIET`.

Đã tách 33 cặp ca–đột biến để kiểm các lượt con. A9 phân biệt hai lượt graft nội bộ với lượt graft thừa kế. A10 phân biệt thay cây với thay cha. A13, A14, A15, A18, A19 và A20 cho kết quả đúng các lượt thiết kế.

Numstat đối chứng là `+34/-12` và `+231/-8`, tổng 265 dòng thêm, hai tệp. Nằm trong cả trần sensitive cũ. Đây là kích thước mô phỏng, chưa phải R2 của bản thi công.

## 3. Gate, authority và môi trường

| Phép kiểm | Kết quả |
|---|---|
| `git diff --check a628956 HEAD` | passed, rc 0 |
| `packet_loop.py doctrine-scan` | passed, rc 0, 21 tệp |
| `ci_dang_ky_test.py` qua `loi_ruff_ci()` | passed, rc 0, 3 context, 0 lỗi |
| `python3 -m ruff check --no-cache --select F --output-format concise` trên hai tệp | failed, rc 1, cùng 16 lỗi trên nền và ba H, delta 0 |
| `doi_chung.py --tu-kiem` | passed, rc 0, 8/8 |
| `k2_canh.py` | passed, rc 0, 30/30 và 16 đột biến |
| `k2_giao.py` | passed, rc 0, giao lệch 0/2.250, lệnh gộp lệch 446 |
| `k2_lich_su.py` | passed, rc 0, 150 commit, 49/15/15, lệch 34 |
| `moi_truong_sach.sh` | passed, rc 0, chín cơ chế |
| `don_g.sh` | passed, giữ rc 0/1/12, không còn thư mục của cách mới |
| Ca bỏ qua trong các lượt tập trung đạt | skipped = 0 |
| Windows, full mutant audit, CI thật, full selftest, LIVE | not_run |

Classifier xác nhận `sensitive`. Effective write set đúng hai tệp. Đặc tả vẫn `proposed`, chưa có generation hoặc lease wp2243.

`ai-dang-giu` trên tập 213 ref cục bộ cho rc 0 với `packet_loop.py`, rc 11 với `packet_loop_test.py`, đúng một holder `wp2195-r3-g1-google_antigravity`, hạn `2027-01-01T17:02:53Z`. Không xác minh lại được tập 180 ref lịch sử lúc 03:07Z. Cần quét lại lúc cấp lease. Không có phép đo K2 nào là điều kiện cấp lease.

**Windows M3 — required.** Bước 1 không khớp làn lưu trữ M8. Bước 2 khớp các tệp `.sh` trong diff tổng hợp wp2243 và `.claude/dev/**` trong write set thi công. Dừng tại bước 2. Riêng delta r1 → r2 chỉ gồm tài liệu và bản ghi, khớp bước 3. M9 áp dụng cho bản thi công.

Reviewer `openai_codex`, model family `openai`, execution surface `codex_cli`, transport `machine`. Run `836c0800baa74d89b91bf01eba1bd49d`. Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7`. Model thực phục vụ, effort và rc cuối của launcher chưa đo được khi phiên còn chạy.

Đã dọn toàn bộ bản sao tạm. HEAD, tree, index, hash trạng thái và hash tệp ngoài index khớp đầu lượt. Không sửa checkout, không đăng GitHub. `/tmp/.git` là điểm mount tmpfs rỗng chỉ đọc có sẵn của sandbox, `git -C /tmp rev-parse --is-inside-work-tree` trả 128. Không tạo Git repository tại đó.

# VERDICT

Tệp `/tmp/wp2243-d2/dac_ta-2.json`

SHA-256 `c7c8fac47e92c7bc1f76bf21d48b65c9188dc79d0c16efc81cd720a29f220080`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2243-d2/dac_ta-2.json --truoc ops/specs/wp2243/review/verdict_lop/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2243 dac_ta-2 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
