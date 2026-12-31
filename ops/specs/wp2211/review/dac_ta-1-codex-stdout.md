# REVIEW ĐẶC TẢ wp2211 r1 — Lượt 1

**Đề nghị `request_changes`.** Còn 3 finding thuộc 3 lớp, gồm **2 P2 và 1 P3**.

M1 cho kết luận đúng trên toàn bộ đồ thị đã đo trong phạm vi bảo đảm. Hai vấn đề chặn approve nằm ở bằng chứng nghiệm thu R3 và quy tắc neo mục sổ cho các lượt review tiếp theo.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu `wp2210` r3 tại `c14ec5f29ec7e8d4f0400fe020c62becfc3a0c84` với `wp2211` r1 tại `521ab1271a1b153dbf2366c0f0dd5c1778b7f851`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F41 | **ĐÃ VÁ THẬT** | (g) chuẩn có 31/31 `ok`, diff rc 0. Cho A11 ném `BoQua` dưới đột biến còn 26/31, diff rc 1. Đổi một tên thành tên trùng cũng rc 1. |
| F42 | **ĐÃ VÁ THẬT** | Tự đếm `wp2210` được 1/2 rồi 0/3. Hai cặp 50%–33,33% và 50%–0% đều không kích hoạt Q4 mục 4. Cặp 0%–40% kích hoạt. |
| F43 | **VÁ SINH LỖI MỚI** | Đã ghi nhận thiếu hụt lịch sử. Quy định mới cố định `loai=dac_ta` cho mọi mục sổ, không neo được lượt `ma`. |
| F39 | **VÁ SINH LỖI MỚI** | Năm dòng tổng, bốn nhóm biến, độ phủ A9 và mốc giờ đã khớp. Còn sai số khóa, mô tả mã thoát và nguồn hiện vật trong bản mới. |
| F44 | **ĐÃ VÁ THẬT** | `don_g.sh` giữ rc 0, 1, 12 và còn 0 thư mục. Đối chứng cũ còn 1. Hai lượt (g) thực tế cũng còn 0 thư mục `tmp.*`. |

### F41 — Phản chứng nguyên dạng

Trong bản sao riêng, tôi cho A11 ném `BoQua` có nguyên nhân `OSError` khi `GIT_NAMESPACE=previous` và đang chạy đột biến.

Cả lượt chuẩn và lượt phản chứng đều in:

```text
nền: 19/19 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=19 dot_bien=31 luot=31
```

| Phép đo | Chuẩn | Phản chứng |
|---|---:|---:|
| Rc bộ chạy | 0 | 0 |
| Số tên `ok` | 31 | 26 |
| Diff mới của (g) | 0 | 1 |

Năm đột biến bị bỏ qua đúng như lượt trước là `bo_sach`, `bo_sach_merge_base`, `bo_sach_nong`, `giu_bien_git`, `giu_git_shallow_file`.

### F39 — Độ phủ A9

Chạy riêng từng lượt con qua `_k2g_chay`:

| Đột biến | A9(i) | A9(ii) | A9(iii) |
|---|---|---|---|
| `bo_graft_file` | GIẾT | GIẾT | SỐNG |
| `uu_tien_graft_thua_ke` | SỐNG | SỐNG | GIẾT |
| `bo_sach` | GIẾT | GIẾT | GIẾT |

Cả ba vị trí khai độ phủ hiện tại đều khớp kết quả này.

## FINDINGS

### F45 — P2 — `phan-chung-kiem-tra-chung`

**R3 có thể đạt dù một ca K2 bắt buộc bị bỏ qua.**

Vị trí `ops/specs/wp2211.md:344–348`, `.claude/dev/packet_loop_test.py:12805–12817`, `.claude/dev/packet_loop_test_manh.py:85,109–129,176`.

`_legacy_main` loại `BoQua` khỏi mẫu số ca nền. Ca K2 bị bỏ qua không làm tăng tổng lỗi. `chay` vẫn đưa ID ấy vào `da_chay`, và JSON mảnh chỉ ghi danh sách ID, rc cùng thông tin mảnh. Bộ gom không có trạng thái từng ca để phân biệt.

Tôi chạy phản chứng A11 trên hai mốc, giữ nguyên bộ chạy mảnh và bộ gom. Các ca ngoài K2 của mảnh được mô phỏng đạt, 15 hiện vật mảnh còn lại được dựng theo phân hoạch thật. Đây là phép thử cơ chế nghiệm thu, chưa phải CI thật.

| Mốc | Log mảnh chứa A11 | Rc mảnh | JSON so với lượt đạt | Rc gom |
|---|---|---:|---|---:|
| `f99f9a6` | 141/141, bỏ qua 0 | 0 | Chuẩn | 0 |
| `f99f9a6` | 140/140, bỏ qua 1 | 0 | Giống hệt | 0 |
| `f2745ad` | 142/142, bỏ qua 0 | 0 | Chuẩn | 0 |
| `f2745ad` | 141/141, bỏ qua 1 | 0 | Giống hệt | 0 |

Cả hai phản chứng đều in `GOM: ĐẠT`. Xóa hẳn ID A11 khỏi hiện vật thì bộ gom trả rc 1.

Đây là thiếu sót của tiêu chí đọc bằng chứng CI. Tôi đã đối chiếu [Issue #2201](https://github.com/ducthangho/tra-luat/issues/2201), danh sách nợ hiện hành chưa bao gồm việc ID bị bỏ qua vẫn được tính là đã chạy trong R3.

**Đề xuất.** Bổ sung ngay tại R3 phép đọc log của 16 mảnh cùng run/attempt. Kiểm dòng tổng nền, đối chiếu số bỏ qua với các dòng `BỎ QUA`, từ chối mọi ID K2 bắt buộc bị bỏ qua và từ chối log thiếu bằng chứng.

Tôi đã thử phép kiểm này trên hai cặp log. Lượt chuẩn đạt, lượt bỏ qua A11 và log bị cắt mất dòng tổng đều bị từ chối. Cần tránh chặn oan các ca ngoài K2 có điều kiện bỏ qua hợp lệ. Không cần mở rộng write set để sửa bộ chạy chung.

### F43 — P2 — `neo-so-xet-lai-cach-lam`

**Quy tắc mục sổ mới cố định sai loại review.**

Vị trí `ops/specs/wp2211.md:388–390`, đối chiếu ADR-0069 Q4 mục 1–2 và Q6 mục 1–5.

Mục 7 quy định mỗi mục sổ `xet_lai_cach_lam` từ wp2211 mang:

```text
lop=<slug> loai=dac_ta luot=<n>
```

Q4 đếm chung các loại review của packet. Q6 yêu cầu neo đúng cặp `loai`, `luot` của verdict thực tế.

Tôi trích mẫu trực tiếp từ đặc tả và thay cùng slug, cùng số lượt:

| Verdict cần neo | Mẫu tại mục 7 khớp Q6 |
|---|---|
| `dac_ta`, lượt 1 | Có |
| `ma`, lượt 1 | Không |

Ngoài ra, tôi dựng mapping đủ 12 khóa, có vai `review` và chuỗi neo đúng mẫu nhưng dùng `revision: true`. Phép đếm khóa đạt, kiểm kiểu Q6 thất bại.

Tôi đã đọc lại ba comment lịch sử liên quan trên #2210. Hai mục sổ cũ không neo được đã được đặc tả ghi nhận. Tôi không mở lại thiếu hụt lịch sử ấy.

**Đề xuất.** Tại mục 7, lấy `loai` và `luot` từ chính verdict đang xét. Giới hạn mẫu `dac_ta` cho review đặc tả nếu cần minh họa. Dẫn đủ Q6 cho kiểm kiểu, vai bằng chứng, cửa sổ thời gian, trạng thái cập nhật và bác bỏ.

Ca khóa gồm `dac_ta-1`, `ma-1`, sai loại, sai kiểu và hai lượt khác loại trùng thời điểm. Tránh dùng cùng số lượt làm căn cứ ghép hai loại review.

### F39 — P3 — `moc-do-va-bo-dem`

**Một số lời khai vẫn chưa khớp hiện vật.**

| Vị trí trong `wp2211.md` | Kết quả tự đo |
|---|---|
| 384–385 | Hai mapping cũ có tổng cộng lần lượt 6 và 7 khóa. Mỗi mapping chỉ có 2/12 tên khóa thuộc schema chuẩn, là `loai`, `can_cu`. |
| 323–326 | Thiếu khóa trong kết quả `chay_suite` cho rc 1. Thiếu ID đăng ký đầu vào cho rc 2 tại `doi_chung.py:53–54`. |
| 438–441 | Diff thư mục `do` có ba tệp mới và một tệp sửa. `dung_ky_vong.py` đổi dòng docstring đầu tiên, blob từ `a1224eb` thành `1a18e2e`. |

Tôi đã kiểm riêng ba trường hợp thiếu ID đầu vào gồm ca đích, đối chứng và đột biến. Cả ba trả rc 2. Mười hai phản chứng thiếu kết quả, `BoQua`, `TIN_DUNG_GIA` tại bốn vị trí kết quả đều trả rc 1.

**Đề xuất.** Sửa lời khai tại ba vị trí, phân biệt tổng số khóa với số khóa khớp schema, phân biệt thiếu đăng ký với thiếu kết quả, ghi rõ tệp chỉ đổi docstring. Khóa lớp bằng phép so tập khóa, thử cả hai đường sai ID và `git diff --name-status` giữa hai thư mục hiện vật. Giữ nguyên hành vi từ chối hiện có của `doi_chung.py`.

## BẢNG LỚP

Tự đếm 18 JSON của sáu packet tiền nhiệm, kiểm từng chuyển tiếp bằng `_vl_noi_tai` và `_vl_chuyen`, áp Q3 tại từng lần chuyển packet.

Nguồn theo thứ tự là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`, `efd25b2`. Lượt hiện tại neo `521ab12`.

| `class_slug` | 2182 | 2191 | 2196 | 2200 | 2206 | 2210 | Vào 2211 | Lượt 1 | Trạng thái |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | 2 | **3** | F45 P2 |
| `neo-so-xet-lai-cach-lam` | 0 | 0 | 0 | 0 | 0 | 1 | 0 | **1** | F43 P2 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 5 | 4 | 2 | **3** | F39 P3 |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 5 | 5 | 2 | 2 | F41 đóng |
| `don-thu-muc-tam` | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 2 | F44 đóng |
| `dieu-kien-dung-som` | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | F42 đóng |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 5 | 3 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 4 | 2 | 2 | 2 | Giữ ranh giới #2197 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | 2 | 2 | Nợ #2201 |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | Không kế thừa |

Hai lớp `mien-sai-moc-va-neo`, `tham-quyen-cong-merge` từng xuất hiện một lần ở wp2182, không kế thừa.

**Mục 7 khai đúng 10 lớp kế thừa.**

- `phan-chung-kiem-tra-chung` và `moc-do-va-bo-dem` đạt lần 3. Phiên điều phối cần xét lại cách làm và ghi mục sổ Q6 mới cho hai lớp này.
- Chưa lớp nào đạt lần 5 trong wp2211.
- Hội tụ nội bộ wp2211 là `N/A` ở lượt đầu.
- Lời gọi Codex review đặc tả r1 đã dùng 1/2 theo Q2.

## TỰ ĐO

### 1. Định danh và preflight

| Trường | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2211-spec-r1` |
| `reviewed_sha` | `521ab1271a1b153dbf2366c0f0dd5c1778b7f851` |
| Tree | `3e0e06e8dc206afd47d0d1fc6c843830ca9b92a9` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| `origin/master` | `f2745ad606ee57d4f5b1373d442837b263d1bc08` |
| Blob đặc tả | `f021557ad08e33b9f6ca59a554f84417edb84f39` |
| SHA-256 | `82effc0c7c86f4ade1954d41d9e84444415e9f311edb763048c4f6d59db50c99` |
| Revision | 1, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Session | `01a2cb2e-65ea-76b0-acc2-c80402bc0793` |
| Run | `bee43f18` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Băm blob HEAD và bản tại chỗ khớp trước khi đọc. Merge-base đúng base được giao. Ba tệp mã được giao đọc không đổi giữa base và HEAD.

Write set thi công dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`.

Hai lệnh đối chiếu đều rc 0:

```bash
git diff refs/remotes/origin/ops/wp2210-spec-r1:ops/specs/wp2210.md HEAD:ops/specs/wp2211.md
git diff refs/remotes/origin/ops/wp2210-spec-r1:ops/specs/wp2210/do HEAD:ops/specs/wp2211/do
```

Sáu băm revision lịch sử ở mục 10 đều khớp. Hai OID kích hoạt ADR-0053 và ADR-0055 qua ba phép kiểm trên ref được cấp, với rc lần lượt 0, 128, 0. Tôi không fetch lại remote.

### 2. Mã nền và ba tệp kỳ vọng

Chạy trên clone sạch của base:

```bash
python3 "$DO/tt_manh.py" k2g2156_
```

Rc 1, nền 22/22, bỏ qua 0, 34 đột biến, 34 lượt, tổng 2 lỗi.

| Phép đo mục 5 | Rc | Dòng lệch |
|---|---:|---:|
| Diff bản kê | 1 | 87 |
| Diff dòng đỏ | 0 | 0 |
| Diff tên `ok` | 1 | 34 |

Diff tên `ok` có đúng 2 tên thừa và 32 tên thiếu.

Chạy `dung_ky_vong.py` trong thư mục riêng, rc 0. `cmp` cả ba tệp đều rc 0.

| Nội dung | Tự đếm |
|---|---:|
| `KE_CA` | 41 |
| `KE_DOT_BIEN` | 64 |
| `KE_DOI_CHUNG` | 64, mỗi dòng 3 ID |
| `KE_DOI_CHUNG_VANG` | 0 |
| Tên `ok` | 62 |
| Dòng đỏ | 2 |

### 3. Mô phỏng M1 qua `_k2g_chay`

Dựng M1 trong clone tạm của base, đăng ký đủ 19 ca mới và 32 đột biến mới, giữ bộ chấm hiện hành. Kiểm riêng từng lượt fixture và từng quan hệ đột biến–ca đích.

Ký hiệu:

- **Đ** — rc 0, có chuỗi đạt, không có `K2 CI`.
- **W** — rc 12, có `K2 CI` và `phai2="tệp workflow đã đổi trên master"`.
- **B** — rc 12, có `K2 CI` và chuỗi workflow vắng tại `base.sha`.

| Ca | Kết quả từng lượt | Đột biến đích đổi màu |
|---|---|---:|
| A1 | Đ | 1/1 |
| A2 | W | 1/1 |
| A3 | W | 1/1 |
| A4 | Đ | 1/1 |
| A5 | W | 1/1 |
| A6 | W | 1/1 |
| A7 | W | 1/1 |
| A8 | Đ | 1/1 |
| A9 | W, W, W | 3/3 |
| A10 | W, W | 5/5 |
| A11 | W | 5/5 |
| A12 | B | 1/1 |
| A13 | W, W | 5/5 |
| A14 | Đ, Đ | 2/2 |
| A15 | W, W | 2/2 |
| A16 | Đ | 1/1 |
| A17 | W | 1/1 |
| A18 | W, W | 5/5 |
| A19 | Đ, Đ | 3/3 |
| A20 | Đ | 1/1 |

Đủ **28 lượt fixture, 20 ID, 42/42 quan hệ đột biến–ca đích**.

A13(ii) kiểm sự hiện diện của tệp trùng tên sau khi đặt biến bằng `ls-tree -r --name-only --full-tree` rồi so tên. Truyền pathspec trực tiếp trong môi trường ấy trả rc 128 đúng như thiết kế phản chứng.

A18 dưới đột biến đọc tip khác có thể vẫn trả rc 12 vì K0. Việc kiểm chuỗi K2 và `phai2` phát hiện được sai khác.

### 4. Tám điều kiện nghiệm thu và R1–R3

Mục 5 thực tế có tám điều kiện (a)–(h).

| Điều kiện trên M1 mô phỏng | Kết quả |
|---|---|
| (a)–(c) | Ba diff rc 0, rỗng |
| (d) | 41/41, bỏ qua 0 |
| (e) | `TỔNG: 2 lỗi` |
| (f) | `TT_MANH: rc=1 ca=41 dot_bien=64 luot=64` |
| (g) | Rc 0, 19/19, 31/31 `ok`, diff rc 0 |
| (h) | Rc 0, `SONG,SONG → SONG,GIET` |

Đảo vai A19/A20 tại (h) trả rc 1. `--tu-kiem` đạt 8/8. Đối chứng đúng cũng đạt trên mô phỏng `f2745ad`.

**R1 đạt trong mô phỏng.** Đủ 22 ca cũ, 30 đột biến cũ `ok`, gồm bốn mỏ neo đổi. Hai dòng đỏ giữ nguyên là `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

**R2 khả thi.** Bản mô phỏng có hai tệp, +225/−19. Kết quả trên mã thi công thật chưa đo.

**R3.** Phân hoạch có đủ 41 ID K2. Thiếu A20 làm bộ gom rc 1. Đường `bo_qua/skipped` trả rc 0 với `GOM: KHÔNG ĐO`, được đặc tả loại trừ đúng. Phản chứng bỏ qua từng ca vẫn lọt, xem F45.

### 5. Môi trường Git và phản chứng độc lập

`bash "$DO/moi_truong_sach.sh" <thư mục tạm>` với cấu hình Git toàn cục cô lập, rc 0.

| Cơ chế | Thừa kế | Môi trường M1 |
|---|---|---|
| Graft tại gốc | 1 | 2 |
| Graft trong worktree/sub | 1 | 2 |
| Graft ngoài kho | 1 | 2 |
| Replace cha M | 1 | 2 |
| Replace và `core.useReplaceRefs=true` | — | 2 |
| Replace cây B | Cây thay thế | Cây thật |
| Shallow thừa kế | true, 1 | false, 2 |
| Namespace | B | M |
| `GIT_DIR` | B | M |

**Phản chứng độc lập thứ nhất.** Trên hai bare cục bộ của cùng lịch sử, cấu hình `url.*.insteadOf` làm M1 đọc B thay M. K2 chuyển từ rc 12 sang 0. Loại cấu hình thì trở lại rc 12. Trường hợp này thuộc #2197 theo quyết định chủ kho.

**Phản chứng độc lập thứ hai.** Biến thể chỉ giữ chỉ số cấu hình từ 0 tới 10 vẫn qua cả 28 lượt fixture. Với 12 cặp cấu hình hợp lệ, Git dưới M1 trả rc 0, biến thể trả rc 128. Bỏ riêng `GIT_CONFIG_NOSYSTEM` cũng không bị 28 lượt bắt. Đây là giới hạn độ phủ từng tên và từng giá trị ngoài các đột biến cụ thể đã giao.

Không tìm thấy sai kết luận M1 trong phạm vi bảo đảm qua các phép đo đã chạy.

### 6. Phép đo bổ sung

| Lệnh / phép đo | Kết quả |
|---|---|
| `k2_giao.py`, bốn cấu hình | Rc 0 cả bốn, 2.250 bộ, giao lệch 0, lệnh gộp lệch 446 |
| `k2_canh.py` | Rc 0, 30/30, 16 đột biến đổi màu |
| `k2_lich_su.py` trên base | Rc 0, 150 commit, 50/17/17, lệch 33 |
| Ba ca giả lỗi Git hiện hành | 3/3 đạt trong mô phỏng |
| Ruff pin/probe contract trên base | Rc 0, 3 phép, 0 lỗi |
| Ruff `--no-cache --select F` | Rc 1 trên base và mô phỏng, cùng F841=3, F401=8, F541=2, F811=3 |
| `adr-song --root .` trên base | Rc 0, 72/72 |
| `doctrine-scan --root .` trên base | Rc 0, 21 tệp, 0 lỗi |
| `git diff --check efd25b2 HEAD` | Rc 0 |
| `git diff --check` riêng wp2211 | Rc 0 |
| `git diff --check origin/master HEAD` | Rc 2, khoảng trắng cuối dòng tại báo cáo wp2206 lượt 1 dòng 273 |

### 7. Windows và giới hạn bằng chứng

**Windows `required` theo ADR-0060 M3.**

1. Diff không thuộc làn lưu trữ M8.
2. Diff có `don_g.sh`, `moi_truong_sach.sh`. Write set thi công cũng chạm `.claude/dev/**`. Dừng tại bước 2.

`_phan_loai_windows` trả `required`, `_cham_m9` trả `True` trên cả ba phạm vi từ base, từ `efd25b2` và từ `origin/master`.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, kế thừa, phép giao, M1 mô phỏng, 42 quan hệ đích, ba tệp kỳ vọng, R1 mô phỏng, F41/F42/F44 |
| `failed` | F39, F43, F45, hai đột biến nền đã khai, Ruff nền, `diff --check` toàn nhánh |
| `skipped` | 0 ca trong lượt chuẩn. Năm đột biến và A11 trong các phản chứng có chủ đích |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, nghiệm thu mã thi công thật |
| `not_measured` | Model/effort từ receipt hoàn tất, xác thực GitHub bằng script M1, độ mới của remote qua fetch độc lập |

Lần thử F41 trên bản sao tối giản thiếu dữ liệu Git đã lỗi setup. Tôi loại kết quả ấy và chạy lại thành công trên clone đầy đủ.

Không sửa checkout được review, không đăng GitHub. Đã dọn toàn bộ bản sao và fixture tạm của lượt này. `/tmp/.git` là mount `tmpfs` chỉ đọc, tồn tại trước phiên và vẫn rỗng.

HEAD, tree, băm đặc tả và băm danh sách index đầu–cuối khớp nhau. Không có delta tracked, staged, untracked hoặc ignored quan sát được tại hai mốc.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2211-d1/dac_ta-1.json`, 1.213 byte.

SHA-256 `697a046ada8615cb2257a84977e07ad5fff8983e61a73d9188a8532b799fc309`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2211-d1/dac_ta-1.json
```

```text
kiem-verdict HỢP LỆ: wp2211 dac_ta-1 ket_luan=changes_requested
```

**Rc 0.** JSON giữ `doi_chieu: []` đúng Q5 cho lượt 1 của packet mới. Phần đối chiếu năm finding tiền nhiệm được ghi đầy đủ trong báo cáo này.

Tổng cộng **0 P0, 0 P1, 2 P2, 1 P3**.

KET_LUAN: request_changes
