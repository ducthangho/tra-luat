# VERDICT — Review đặc tả wp2159 r3 (lượt 3, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2159-r3.md` (sha256: `832d4a28c258d07fd3467e1c953a6f96e1c2d52cededa7f9b70638237ff94904`, đã kiểm khớp trước khi đọc)
- **Mốc kho (HEAD):** `dca610b493d14eb56a55e90ce6ac8d00e0b03112` (worktree sạch, chỉ đọc; `git diff 82cec99 dca610b -- .claude/dev/launcher.py` rỗng)
- **Hồ sơ so sánh:** `wp2159-r2.md` (`VERDICT-luot2.md`), `VERDICT-luot1.md`
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060` (M1–M3, M9), `ADR-0067`, `ADR-0068` (`INV-12`), `ADR-0069` Q1–Q6, `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §8, §8.3, §12.
- **Lượt:** 3 (review đặc tả `wp2159` r3, revision 3/3; chưa có mã `T`)

## Tóm tắt

`wp2159-r3` đã **vá đủ, có bằng chứng trên mã thật tại `dca610b4`** toàn bộ các biểu hiện chặn và các biểu hiện P3 mở của lượt 2:

- **F04** (`tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`, P2) → **`ĐÃ VÁ THẬT`**: cả 4/4 biểu hiện và 3/3 ghi chú nhỏ của lượt 2 đều đã khép. Ba khối `except KeyboardInterrupt` giữ `hoan()` (`k1`, `k2`, `k3`) có ca đích, điểm ném, điểm tiêm và đột biến riêng tách biệt; khối thứ tư bỏ `hoan()` thừa trước `so_moi`; thêm đột biến bỏ ghi `tin_hieu_loi_thoat`; sửa đúng chuỗi tín hiệu (thứ ba bật lối thoát, thứ tư giết với `Popen.returncode == -signal.SIGTERM`); ca `chu_ky` luôn chạy với `--attempt-state` giả cục bộ (`"2"*64`); `MA_PROMPT` đi qua `--prompt-file` + `--tam-trust-claude` + vá `chay_cac_probe` đúng thứ tự dòng trong `lenh_run`; `A4` thêm `"SIGTERM" in tin_hieu_bo_qua_san` khi `getsignal` trả `None` và đột biến lấy `signal.SIGHUP` trực tiếp.
- **F07** (`mau-thuan-nho-cau-chu-va-bien-du-tran`, P3) → **`ĐÃ VÁ THẬT`**: cả 6/6 biểu hiện và 2/2 ghi chú nhỏ của lượt 2 đều đã khép. Sửa đúng cách đọc `ADR-0069` Q4 (lần 5 mới là dừng cứng, ghi rõ chuyển tiếp 1→2 = 25% và r3 là 3/3); ước lượng lại `~403` (~400) dòng bằng giàn bảng tham số hoá; đường chia dự phòng tách **theo cặp** (lối thoát + `tin_hieu_loi_thoat` + 2 ca + 3 đột biến); sửa *"Năm trường mới"*, *"tín hiệu thứ tư"* ở `chua_do_duoc`, bỏ *"nơi thứ ba"* (mã chết `L3743`); ghi rõ E1c khởi đầu F01 ở đếm **2** và bọc `contextlib.suppress(OSError)` cho hai chỗ in stderr.
- **F10** (`hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan`, P1) → **`ĐÃ VÁ THẬT`** (đã đóng từ lượt 2, r3 không làm tái phát).
- **F01** (`m1-ngoai-le-khong-bao-phu-du-duong-lenh-run`, P1) → **`VÁ HỜ`** (không chặn r3): phần còn lại trong phạm vi r3 đã khép về thiết kế (đặc biệt `M1:115` đã ghi rõ gán `tin_hieu_bo_qua_san`/`tin_hieu_khong_cai` vào **`ban_ghi` trong bộ nhớ** trước lần `_ghi_so` bổ sung có `khoa_ky`); 5 biểu hiện khoảng hở (kèm khe nhỏ trong khối thứ tư trước mốc `hoan()` ở `so_moi`) chuyển sang E1c với cùng `class_slug` F01, khởi đầu đếm **2** theo `ADR-0069` Q3. Theo `PROTOCOL_DA_PHIEN.md` §8.3, chuyển biểu hiện ra ngoài scope không tính là vá nên vẫn giữ nhãn `VÁ HỜ`.

**Số lượng finding mở trong phạm vi r3:** **0 P0**, **0 P1**, **0 P2**, **0 P3**. Có **2 ghi chú câu chữ cực nhỏ** và **5 lưu ý thi công không chặn** (mục *Chi tiết và lưu ý không chặn*). Đủ điều kiện **`approve`** theo `ADR-0060` M1.

> **Ghi chú `ADR-0069` Q4 (đếm 4 → 5):** F01, F04, F07 đều đang ở đếm **4** sau lượt 2. Theo `ADR-0069` Q4 mục 1, một lớp chỉ *xuất hiện* (tăng đếm lên **5**, chạm dừng cứng Q4 mục 3) khi lượt ấy có `ket_luan` **khác `approve`** và có ít nhất một finding của lớp. Vì lượt 3 này là **`approve`**, **không lớp nào tăng lên 5** (không chạm dừng cứng Q4 mục 3). Tỷ lệ hội tụ `|F|/|U|` của `dac_ta-2` → `dac_ta-3` là **2/3 = 66,7%** (≥ 50%, không chạm dừng cứng Q4 mục 4).

## ĐỐI CHIẾU LƯỢT TRƯỚC (bắt buộc, trước kết luận)

### 1. Bảng tổng hợp 4 lớp của lượt 2 (`VERDICT-luot2.md`)

| ID | `class_slug` | Mức lượt 2 | Đếm sau lượt 2 | Nhãn lượt 3 | Bằng chứng tự đo trên `wp2159-r3.md` và mã `dca610b4` |
|---|---|---:|---:|---|---|
| F01 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 (chuyển E1c) | 4 | **VÁ HỜ** | Phần trong phạm vi r3 đã đóng về thiết kế (`M2:131–133` đặt `hoan()` ở đầu k1/k2/k3, trước `so_moi`, và trước `tam.chot()`; `M1:115` gán `tin_hieu_bo_qua_san`/`tin_hieu_khong_cai` vào `ban_ghi` trong bộ nhớ và truyền `khoa_ky`; `M3:146` truyền `khoa_ky` ở mọi `_ghi_so`). 5 biểu hiện khoảng hở (cùng khe nhỏ khối 4 trước `so_moi`, `L79`) chuyển sang E1c (`L71–79`) với cùng slug F01, khởi đầu đếm **2** theo Q3, ghi rõ *"chưa được vá"*. Theo §8.3, giữ nhãn `VÁ HỜ` (0 biểu hiện chặn r3). |
| F10 | `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` | P1 (đóng) | — | **ĐÃ VÁ THẬT** | Giữ nguyên đóng từ lượt 2. Các sửa đổi của r3 (`M1:115` cập nhật `ban_ghi`, `M1:116`/`M3:147` thêm `suppress(OSError)`, `M2:131` bỏ `hoan()` trùng ở khối 4) không tạo mâu thuẫn mới nào về `tin_hieu_nhan`, `tin_hieu_lap`, `tin_hieu_sau_chot`, `da_ghi_cuoi()` hay lối thoát. |
| F04 | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 4 | **ĐÃ VÁ THẬT** | Đã đóng trọn 4/4 biểu hiện và 3/3 ghi chú nhỏ của lượt 2 (bảng đối chiếu chi tiết bên dưới). |
| F07 | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 4 | **ĐÃ VÁ THẬT** | Đã đóng trọn 6/6 biểu hiện và 2/2 ghi chú nhỏ của lượt 2 (bảng đối chiếu chi tiết bên dưới). |

### 2. Đối chiếu từng biểu hiện của F04 (4 biểu hiện + 3 ghi chú nhỏ từ `VERDICT-luot2.md`)

| # | Biểu hiện / ghi chú lượt 2 | Trạng thái trên r3 | Bằng chứng tự đo |
|---|---|---|---|
| 1 | A2 đòi 4 đột biến `hoan()` nhưng chỉ định sai ca (`r1252_ngat_khi_chup` + `_giet_cay`), thiếu ca cho 3/4 khối (đặc biệt khối 4) | **ĐÃ đóng** | `M2:131` bỏ `hoan()` thừa ở khối 4 (`L3864`), chuyển khe microsecond trước `so_moi` sang E1c (`L79`). `A2:173–178, 185` chỉ định 3 ca đích + 3 đột biến riêng: **(k1)** `_chup_an_toan` lần 1 ném KI → tiêm SIGTERM ở `_ket_qua_snapshot` (`L3668`); **(k2)** `p.wait` ném KI → tiêm SIGTERM ở `_giet_cay` (`L3798`); **(k3)** `_chup_an_toan` lần 2 ném KI → tiêm SIGTERM ở `_ket_qua_snapshot` (`L3839`). *(Ghi chú nhỏ về cụm tuỳ chọn `"hoặc trong _ghi_tep_0600"` ở k3 — xem mục Lưu ý.)* |
| 2 | A2 thiếu đột biến `bỏ ghi tin_hieu_loi_thoat` | **ĐÃ đóng** | `A2:187` thêm tường minh `bỏ ghi tin_hieu_loi_thoat`; bị giết bởi ca lối thoát 1 đòi `tin_hieu_loi_thoat == true` (`A2:179`). |
| 3 | A2 lẫn số thứ tự tín hiệu và ghi `rc 143` thay vì `-signal.SIGTERM` | **ĐÃ đóng** | `A2:179` viết đúng: tín hiệu 1 ở `p.wait`, 2 và 3 trong `_giet_cay` (kiểm `getsignal(SIGTERM) == SIG_DFL` sau tín hiệu 3, `tin_hieu_lap == 2`, `tin_hieu_loi_thoat == true`); ca thứ hai gửi tín hiệu thứ **4** tổng cộng và đòi `Popen.returncode == -signal.SIGTERM` (`-15`). |
| 4 | A3 làm yếu ca `chu_ky` bằng `"Nếu chạy trên hạ tầng có khoá ký"` | **ĐÃ đóng** | `A3:195` bỏ điều kiện: ca `chu_ky` luôn chạy, dựng `--attempt-state` tại chỗ theo khuôn khoá giả `"2"*64` (`launcher_test.py:10033–10034`), ngắt SIGTERM ở `p.wait`, đòi `chu_ky == ky_ban_ghi_luot(<sổ trừ chu_ky>, khoá)`. |
| n1 | Ghi chú: `A4:180` nên khẳng định `"SIGTERM" in tin_hieu_bo_qua_san` khi `getsignal` trả `None` | **ĐÃ đóng** | `A4:200` thêm tường minh `"SIGTERM" in tin_hieu_bo_qua_san`. |
| n2 | Ghi chú: `A4:184` nên thêm đột biến bỏ `getattr` cho `SIGHUP` | **ĐÃ đóng** | `A4:207` thêm `lấy signal.SIGHUP trực tiếp thay cho getattr (bắt bằng ca thiếu SIGHUP)`. |
| n3 | Ghi chú: `A3:174` nên nêu rõ `--prompt-file` và đổi tệp prompt trước `L3603` | **ĐÃ đóng** | `A3:194` nêu rõ truyền `--prompt-file`, `--expected-prompt-sha256`, `--tam-trust-claude`, vá `chay_cac_probe` ghi đè tệp prompt, và tiêm SIGTERM trong `tam.chot()`. Đã kiểm thứ tự dòng `launcher.py`: `L3492 → L3514 → L3515 → L3591+cai() → L3602–3605 → L2132+hoan()+tam.chot()`. |

### 3. Đối chiếu từng biểu hiện của F07 (6 biểu hiện + 2 ghi chú nhỏ từ `VERDICT-luot2.md`)

| # | Biểu hiện / ghi chú lượt 2 | Trạng thái trên r3 | Bằng chứng tự đo |
|---|---|---|---|
| 1 | `wp2159-r2.md:49, 243` đọc sai `ADR-0069` Q4 mục 3 (ghi lần 4 là dừng cứng) | **ĐÃ đóng** | `L51` và `luat_dung:269` sửa đúng: lần **5** mới là dừng cứng (Q4 mục 3), đã ghi `xet_lai_cach_lam` ở cả lượt 1 và lượt 2, chuyển tiếp 1→2 là 25%, r3 là revision 3/3 (chưa approve thì tách). |
| 2 | Ước lượng `~430/450` vẫn lạc quan | **ĐÃ đóng** | `L214–225` chuyển sang giàn bảng tham số hoá và ước lượng lại `55 + 28 + 15 + 80 + 140 + 85 = 403` (~400 dòng thêm) với 31 đột biến tường minh (r3 ghi *"khoảng 33"*). Biên dưới ~350, trung tâm ~400, biên trên ~475 — hợp lý với trần 450 `ADR-0053`, kèm chốt đo `git diff --numstat B...T` trước review. |
| 3 | Đường chia dự phòng tách A4 khỏi M1 | **ĐÃ đóng** | `L225` đổi sang chia **theo cặp yêu cầu và ca canh**: tách phần lối thoát (`M2`, `tin_hieu_loi_thoat`, 2 ca lối thoát ở A2, đúng 3 đột biến của chúng) sang E1c. |
| 4 | `M3:125` viết *"Bốn trường mới"* cho 5 trường | **ĐÃ đóng** | `M3:138` sửa thành *"Năm trường mới, mỗi trường chỉ được ghi khi có giá trị:"*, khớp `ngoai_pham_vi:233`. |
| 5 | `chua_do_duoc:247` viết *"tín hiệu thứ ba"* thoát treo | **ĐÃ đóng** | `chua_do_duoc:272` sửa thành *"tín hiệu thứ ba bật lối thoát, và người dùng dừng được launcher bằng tín hiệu thứ tư."* |
| 6 | `M3:131` nêu `L3743` làm *"nơi thứ ba"* dù là mã chết ở r2 | **ĐÃ đóng** | `M3:146` bỏ hẳn việc ghi ở nhánh `hong` khi `_phong` lỗi và nêu rõ trong phạm vi packet chưa tín hiệu nào tới được nhánh đó (E1c). |
| n1 | Ghi chú: `wp2159-r2.md:62` nên ghi rõ E1c khởi đầu F01 ở đếm 2 (Q3) | **ĐÃ đóng** | `L71` ghi tường minh *"Theo ADR-0069 Q3, F01 vào E1c ở đếm 2."* |
| n2 | Ghi chú: `M1:99` và `M3:135` nên bọc `print(..., file=sys.stderr)` bằng `contextlib.suppress(OSError)` | **ĐÃ đóng** | Cả `M1:116` và `M3:147` đều ghi tường minh bọc `contextlib.suppress(OSError)`. |

### 4. Tín hiệu hội tụ (§12, `ADR-0069` Q4 mục 4)

- `U` (cuối lượt 2 `wp2159`) = **3** (`F01`, `F04`, `F07`).
- `F` (`ĐÃ VÁ THẬT` ở lượt 3) = **2** (`F04`, `F07`).
- `|F|/|U|` = **2/3 = 66,7%** (≥ 50%, **không** chạm dừng cứng *hai chuyển tiếp liên tiếp `< 50%`*). Không phát sinh `class_slug` mới.

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Đếm ADR-0069 Q4 (nếu không approve → lần 5 dừng cứng) | Vị trí trong đặc tả | Trạng thái |
|---|---:|---:|---:|---|---|
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 (kế thừa, chuyển E1c) | 0 trong r3 (5 chuyển E1c + khe nhỏ khối 4) | 4 (không tăng vì `approve`; vào E1c ở đếm 2 theo Q3) | `L71–79`, `M1:115`, `M2:131–133`, `M3:146`, `ngoai_pham_vi:229–233`, `launcher.py:2133, 3591, 3667, 3716, 3797, 3837, 3864–3870` | mở (`VÁ HỜ`, F01 — chuyển E1c, **không chặn r3**) |
| `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` | P1 | 0 | — (đã đóng ở lượt 2) | `M1:100–117`, `M2:119–135`, `M3:137–149`, `chua_do_duoc:272` | đóng (`ĐÃ VÁ THẬT`, F10) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 0 | 4 (không tăng vì `approve` — **tránh lần 5**) | `A2:171–189`, `A3:190–197`, `A4:198–207`, `launcher.py:3574, 3602–3605, 3668, 3798, 3839, 3864–3870`, `launcher_test.py:10033–10034, 16783–16818` | đóng (`ĐÃ VÁ THẬT`, F04) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 0 | 4 (không tăng vì `approve` — **tránh lần 5**) | `L51`, `L71`, `M1:116`, `M3:138, 146–147`, `L214–225`, `luat_dung:269`, `chua_do_duoc:272` | đóng (`ĐÃ VÁ THẬT`, F07) |

Tổng **mở trong phạm vi `r3`**: **0 P0**, **0 P1**, **0 P2**, **0 P3**. (`F01` giữ `VÁ HỜ` do các biểu hiện khoảng hở chuyển sang E1c, không chặn r3.)

## Chi tiết và lưu ý không chặn

Không có finding P0–P3 mở trong phạm vi r3. Hai điểm câu chữ cực nhỏ và năm lưu ý thi công sau **không chặn approve**, ghi lại để Executor và vòng review mã để mắt:

1. **Câu chữ nhỏ ở `k3` (`wp2159-r3.md:176`):** cụm tuỳ chọn *"hoặc trong `_ghi_tep_0600` theo giàn `r1252_ngat_khi_chup`"* dễ đọc nhầm `_ghi_tep_0600` là nơi *tiêm SIGTERM*. Trong `r1252_ngat_khi_chup` (`launcher_test.py:16792–16808`), `_ghi_tep_0600` là nơi *ném `KeyboardInterrupt`* (`lan_ngat == 3`), còn sau khi vào `except` ở `L3837` thì `_ghi_tep_0600` không bao giờ được gọi lại. Cách chính đứng ngay trước đó (*"`_chup_an_toan` lần 2 ném `KeyboardInterrupt`; SIGTERM được tiêm trong `_ket_qua_snapshot` của khối ấy"*) đã đầy đủ và chính xác.
2. **Câu chữ nhỏ ở `M2:131`:** giữa `L3864` (`except KeyboardInterrupt`) và `L3870` (`_doc_so`) thực tế có một phép gán kép (`log_cay_chet, ngat_khi_cho = False, True`) và một lời gọi `ban_ghi.update(..., round(time.monotonic() - moc_cho, 3))` — không phải hoàn toàn *"hai phép gán"*, và chỉ "tương đương" với bộ tiêm qua hàm của launcher (một mock `time.monotonic` vẫn có thể tiêm vào đó). `L79` đã ghi nhận đúng khe microsecond này thuộc E1c.
3. **Lưu ý thi công — `k1` và `k3` với `_ket_qua_snapshot`:** `_khoa_chup_som` tại `L3574` cũng gọi `_ket_qua_snapshot` trước khi chụp đầu; nên trong `k1` (và `k3`) chỉ tiêm `SIGTERM` ở lời gọi `_ket_qua_snapshot` xảy ra *sau khi* hàm chụp đã ném `KeyboardInterrupt` (dùng một cờ một dòng).
4. **Lưu ý thi công — phân hạng `giet` vs `loi` trong `cham_mot_ca` (`launcher_test.py:242–255`):** ca *"thiếu `SIGHUP`"* (để bắt đột biến lấy `signal.SIGHUP` trực tiếp thay `getattr` → `AttributeError`) và ca *"luồng phụ"* (để bắt đột biến cài ngoài main thread → `ValueError`) nên chạy trong tiến trình con hoặc bắt ngoại lệ đó và gọi `bang(False, ...)` để `cham_mot_ca` xếp là `giet` (không phải `loi`/tín dụng giả).
5. **Lưu ý thi công — `MA_PROMPT` (`A3:194`):** để `tam.cap()` thực sự thêm trust tạm (`self.giu is not None`), lệnh trong ca phải là lệnh `claude` (có `"claude_trust" in qd["probe_can"]`) và cấu hình `~/.claude.json` ở trạng thái `entry_missing` (theo khuôn `r1906_go_moi_duong`); đồng thời bọc `tam.chot` để tiêm `SIGTERM` *trước* `self.go()`, để bắt được cả hai đột biến `không gọi hoan() trước tam.chot()` và `đặt decorator bên trong _voi_trust_tam`.
6. **Lưu ý thi công — 4 ca tổ hợp A2:** giữ khẳng định so sổ đầy đủ (hoặc khẳng định `"tin_hieu_loi_thoat" not in so`) để đột biến `lối thoát ở ngưỡng 1` chắc chắn đỏ.
7. **Lưu ý thi công — nếu phải dùng đường chia dự phòng (`L225`):** khi tách lối thoát sang E1c, cập nhật luôn mục `chua_do_duoc` để nêu tạm thời chỉ còn `SIGKILL`/`SIGQUIT` thoát treo cho tới khi E1c land.

## Trả lời 5 câu hỏi bắt buộc cho r3

1. **A2: ba ca đích (k1 chụp trước, k2 `p.wait`, k3 chụp sau) có điểm ném và điểm tiêm thực hiện được với mã hiện có không; mỗi đột biến "bỏ `hoan()` ở khối kN" có chỉ đỏ đúng ca kN không; bỏ `hoan()` ở khối thứ tư có đúng là không mất gì (mốc trước `so_moi`)?**
   - **Thực hiện được cả ba với mã hiện có:**
     - **k1 (`L3667`):** `_chup_an_toan` lần 1 ném `KeyboardInterrupt` → vào `except` (`L3667`) → tiêm `SIGTERM` ở `_ket_qua_snapshot` (`L3668`). *(Lưu ý lọc sau lần gọi ở `L3574`.)*
     - **k2 (`L3797`):** `p.wait` (`L3781`/`L3785`) ném `KeyboardInterrupt` → vào `except` (`L3797`) → tiêm `SIGTERM` ở `_giet_cay` (`L3798`).
     - **k3 (`L3837`):** `_chup_an_toan` lần 2 ném `KeyboardInterrupt` → vào `except` (`L3837`) → tiêm `SIGTERM` ở `_ket_qua_snapshot` (`L3839`). *(Bỏ qua cụm tuỳ chọn về `_ghi_tep_0600` như đã nêu ở Lưu ý 1.)*
   - **Mỗi đột biến "bỏ `hoan()` ở khối kN" chỉ đỏ đúng ca kN:** có. Các ca gửi tín hiệu thật ở `p.wait` (A1, tổ hợp A2, lối thoát A2, `r1252`/`r387` biến thể tín hiệu) đều đã chuyển sang pha `hoan` ngay trong hàm xử lý tín hiệu trước khi vào `except`. Riêng `k1`, `k2`, `k3` ném `KeyboardInterrupt` trực tiếp (pha vẫn là `nem`), nên bỏ `hoan()` ở đúng khối kN làm `SIGTERM` tiêm bên trong ném `KeyboardInterrupt` thoát `lenh_run` chỉ ở ca kN tương ứng.
   - **Bỏ `hoan()` ở khối thứ tư (`L3864`):** hợp lý về thực dụng kiểm thử và thiết kế: giữa `L3864` và `hoan()` trước `so_moi` (`L3870`) không có lời gọi hàm launcher nào (chỉ có một phép gán kép và `ban_ghi.update(..., round(time.monotonic() - moc_cho, 3))`). Khe microsecond đó đã được chuyển tường minh sang E1c (`L79`), nên không bị mất dấu.
2. **Lối thoát: chuỗi tín hiệu (thứ ba bật lối thoát, thứ tư giết với `returncode == -signal.SIGTERM`) có khớp M2 không; đột biến bỏ ghi `tin_hieu_loi_thoat` có ca bắt?**
   - **Khớp hoàn toàn M2:**
     - Tín hiệu 1 (`p.wait`, pha `nem`): gán `tin_hieu_nhan`, `tin_hieu_lap` giữ 0, chuyển pha `hoan`, ném `KeyboardInterrupt`.
     - Tín hiệu 2 (lần 1 trong `_giet_cay`, pha `hoan`): `tin_hieu_lap` = 1, không ném, chưa bật lối thoát.
     - Tín hiệu 3 (lần 2 trong `_giet_cay`, pha `hoan`): `tin_hieu_lap` = 2 → trả mặc định (`SIG_DFL`/`default_int_handler`), bật `tin_hieu_loi_thoat = True`. Ngay sau tín hiệu 3, `signal.getsignal(SIGTERM) == SIG_DFL`.
     - Tín hiệu 4 (ca thứ hai, trong lúc dọn): OS giết tiến trình con với `SIGTERM` → `Popen.returncode == -signal.SIGTERM` (`-15`).
   - **Đột biến `bỏ ghi tin_hieu_loi_thoat`:** có trong `A2:187` và bị bắt trực tiếp bởi ca lối thoát thứ nhất (`Ca đòi sổ có tin_hieu_lap == 2 và tin_hieu_loi_thoat == true`).
3. **A3: ca `chu_ky` với `--attempt-state` dựng tại chỗ; ca `MA_PROMPT` vá `chay_cac_probe` để đổi tệp prompt — có thật rơi vào `Chan(MA_PROMPT)` SAU khi `cai()` đã chạy không (đối chiếu thứ tự dòng trong `lenh_run`)?**
   - **Ca `chu_ky`:** hoàn toàn khả thi cục bộ. `launcher_test.py:10033–10034` dựng `--attempt-state` với `"attempt_open": True`, `"consumed": False`, `nonce` 32 hex và `hmac_key = "2"*64`, thoả toàn bộ chốt ở `launcher.py:3543–3557`. `ky_ban_ghi_luot` (`L108–119`) tự loại trường `chu_ky` trước khi ký HMAC-SHA256 nên so khớp `<sổ trừ chu_ky>` là chính xác.
   - **Ca `MA_PROMPT`:** **CÓ**, rơi đúng vào `Chan(MA_PROMPT)` **sau khi `cai()` đã chạy**. Đối chiếu thứ tự dòng `launcher.py`:
     1. `L3492`: `chay_cac_chot(a)` gọi `chot_prompt` (`L2347`), băm nội dung ban đầu vào `kq["prompt_sha256"]`.
     2. `L3514`: `tam and tam.cap(kq["workspace"])` cấp trust tạm (`self.giu` khác `None`).
     3. `L3515`: `chay_cac_probe(...)` bị vá ghi đè tệp prompt (không có lần đọc lại tệp prompt nào giữa `L3515` và `L3603`; `checkpoint.json` ở `L3587` dùng giá trị `kq["prompt_sha256"]` đã lưu).
     4. `L3591`: `_ghi_so(thu_muc, ban_ghi, khoa_ky)` → ngay sau đó **`a._ngat.cai()`** chạy.
     5. `L3602–3605`: đọc lại `a.prompt_file`, SHA-256 lệch → `raise Chan(MA_PROMPT, "prompt DOI giua luc kiem va luc chay")`.
     6. `L2132–2133`: vào `finally:` của `_voi_trust_tam`, gọi `a._ngat.hoan()` rồi `a.trust_tam.chot()`.
     *(Xem thêm Lưu ý 5 để đảm bảo `tam.cap` bật `self.giu`.)*
4. **A4: `"SIGTERM" in tin_hieu_bo_qua_san` khi `getsignal` trả `None`; đột biến bỏ `getattr` SIGHUP có ca bắt?**
   - **Có cả hai:** `A4:200` đòi tường minh `"SIGTERM" in tin_hieu_bo_qua_san` khi `getsignal` trả `None` (cùng không gọi `signal.signal(..., None)` lúc trả); `A4:207` thêm đột biến *"lấy `signal.SIGHUP` trực tiếp thay cho `getattr`"* bắt bằng ca thiếu `SIGHUP` (`A4:204`, thay tham chiếu mô-đun `signal` của `launcher.py` bằng đối tượng thiếu thuộc tính `SIGHUP`). *(Xem Lưu ý 4 để đảm bảo `AttributeError` được `cham_mot_ca` xếp là `giet`.)*
5. **Ước lượng (~400/450, giàn bảng tham số hoá) và đường chia dự phòng theo cặp (lối thoát cùng ca của nó sang E1c) có hợp lý; còn chỗ nào trong đặc tả mâu thuẫn với mã hay với chính nó (Review Class, M3, dòng miễn, `luat_dung`, `chua_do_duoc`, mã thoát, E1c)?**
   - **Ước lượng `~403` (~400) dòng:** hợp lý khi dùng giàn bảng tham số hoá (`launcher.py` ~89–115 dòng vs ước lượng 98; `launcher_test.py` ~260–360 dòng gồm ~80 giàn tiêm/bảng + ~140 cho ~30 dòng bảng và khẳng định riêng + ~85 cho 31 đột biến tường minh → tổng ~349–475, trung tâm ~403). Vẫn có chốt đo `git diff --numstat B...T` trước review.
   - **Đường chia dự phòng theo cặp (`L225`):** **hợp lý**, không còn tách ca canh khỏi yêu cầu. Đếm khớp đúng: 1 đoạn M2 + 1 trường `tin_hieu_loi_thoat` + 2 ca lối thoát A2 + đúng **3** đột biến (`bỏ ghi tin_hieu_loi_thoat`, `bỏ lối thoát`, `lối thoát ở ngưỡng 1`).
   - **Đối chiếu các mục meta — không còn mâu thuẫn:**
     - `review_class: sensitive` khớp `_tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` = `'sensitive'`.
     - `ADR-0060` M3 đúng thứ tự: bước 1 (M8 archive lane) không khớp → bước 2 khớp `.claude/dev/**` → **`required`** (dừng trước bước 3).
     - Hai dòng `mien_cong:` (`K6,K7`, `D2`) đều khớp `_MIEN_RE` (`packet_loop.py`, đúng dấu `\u2014`).
     - `pham_vi_e`: `Không E4. Có E5`.
     - `luat_dung`: khớp `ADR-0069` Q2–Q4 (đếm 2→3→4, dừng cứng ở **5**, 1/4 = 25%, r3 = 3/3 nên nếu không approve thì tách theo Q3 mục 2).
     - `chua_do_duoc`: khớp cơ chế lối thoát (tín hiệu 3 bật, tín hiệu 4 dừng).
     - Mã thoát (`L235`): nhất quán (SIGTERM/SIGHUP trong cả 4 khối sẵn có trả 130; ngoài 4 khối hành vi như SIGINT ở nền / E1c).
     - E1c (`L71–79`): F01 vào E1c ở đếm 2 theo Q3, giữ rõ 5 biểu hiện + khe nhỏ khối 4.

## Đã kiểm mà không thấy lỗi

- SHA-256 `wp2159-r3.md` khớp `832d4a28c258d07fd3467e1c953a6f96e1c2d52cededa7f9b70638237ff94904`; `HEAD` khớp `dca610b493d14eb56a55e90ce6ac8d00e0b03112`.
- `git diff 82cec99 dca610b -- .claude/dev/launcher.py` rỗng (`rc=0`).
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả `'sensitive'`.
- `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` (`docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`) và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (`docs/adr/0055-tran-loi-goi-codex-len-muoi.md`) đều thoả `cat-file -e` tại OID (`rc=0`), tại `^1` (`rc=128`), và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` khớp mẫu Q1.
- Số đo lưu trữ trên `dca610b`: **13** tệp `ops/**/*.json` và **3** tệp `ops/**/run.json` khớp `"trang_thai": "dang_chay"`.
- `.claude/dev/launcher.py` có `import signal` (`L91`) và **0** lời gọi `signal.signal`; 4 khối `except KeyboardInterrupt` trong `lenh_run` tại `L3667`, `L3797`, `L3837`, `L3864`; `_doc_so` trong `lenh_run` tại `L3870`; `MA_PROMPT` tại `L3605`; `chay_cac_probe` tại `L3515`; `_ghi_so` đầu tại `L3591`; `_ghi_so` cuối tại `L3967`; `_TrustTam.chot` tại `L2115`; `_voi_trust_tam` chỉ gắn trên `lenh_run` (`L3476`).
- Cả hai dòng `mien_cong:` (`K6,K7` và `D2`) khớp `_MIEN_RE` (`re.compile(r"mien_cong: ([0-9a-f]{40}) (\S+) \u2014 (.*\S.*)\Z")`).
- Đếm tường minh đột biến trong `wp2159-r3.md`: 6 (A1) + 9 (A2) + 5 (A3) + 11 (A4) = **31** đột biến (khớp *"khoảng 33"*).
- `chay_dot_bien()` (`launcher_test.py:21705–21905`) hỗ trợ tuple 4 phần tử `("posix", "tin hieu POSIX")`, `patch.dict` theo khuôn `r1079`, trả `(hong, khong_do)` khớp `== (0, 0)`.
- `cham_mot_ca()` (`launcher_test.py:242–255`) và `ket_luan_mutant()` (`L259–276`) chỉ coi `TinHieuChotCa` là `giet`; bọc tiến trình con trong *Giàn tiêm* ngăn tín hiệu giết runner.
- `R1906_DOT_BIEN` (`launcher_test.py:10235`) neo `            a.trust_tam.chot()\n`, không vỡ khi thêm `a._ngat.hoan()` ở dòng trước.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows**, chỉ đọc, chưa có mã `T`: không thực nghiệm trực tiếp tín hiệu POSIX (`SIGINT`, `SIGTERM`, `SIGHUP`, `SIGKILL`, `SIG_IGN`, `os.kill`, hành vi `signal.signal` từ trong hàm xử lý trên Linux), không chạy `launcher_test.py`, `chay_dot_bien()` hay `packet_loop.py`.
- Không có mạng / GitHub API: chưa kiểm được Issue #2159, bình luận chỉ thị chủ kho, hay các mục sổ `xet_lai_cach_lam` lượt 1 (`issuecomment-8192966068`) và lượt 2 (`issuecomment-8194869272`); nhánh `ops/wp2149-r3-spec` (`6123e0f8c386846a5b17e597476eeb0e858784b2`) không có trong clone cục bộ.
- Chưa fetch `origin/master` để kiểm `--first-parent origin/master` cho OID của `ADR-0053`/`ADR-0055` (mới kiểm `--first-parent HEAD`).

KET_LUAN: approve
