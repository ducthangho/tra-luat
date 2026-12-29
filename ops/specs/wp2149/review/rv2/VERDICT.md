# VERDICT — Review đặc tả wp2149 r2 (lượt 2, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2149-r2.md` (sha256: `061d6837717e2d8b8e98d9864caeb6dcc691a900a12c52c0d7121818606cb922`, đã kiểm khớp trước khi đọc)
- **Mốc kho (HEAD):** `82cec991191d436ff5d2133abd31df8851af2cf5` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060`, `ADR-0067`, `ADR-0068` (`INV-12`), `ADR-0069` Q2–Q4, `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §8, §8.3, §12.
- **Lượt:** 2 (review đặc tả `r2`, chưa có mã `T`; so với `wp2149-r1.md` sha256 `06b1ba8bfb0073e60a7b8852b6ac226d1a77e7a673428f3e6eb12fdcba15a9d2` và `VERDICT-luot1.md`)

## Tóm tắt

Việc cắt M2–M4 sang packet kế nhiệm E2 là **hợp lệ** theo `ADR-0053` và *Stable Slice* của `PROTOCOL_DA_PHIEN.md` §12, giúp phạm vi `r2` gọn và đo được. Số liệu lưu trữ (F03), phân loại Windows theo `ADR-0060` M3, dòng miễn `mien_cong:`, `pham_vi_e` và cơ chế `chay_dot_bien()` + `patch.dict` theo khuôn `r1079` đều khớp mã.

Tuy nhiên, **`wp2149-r2` chưa đủ điều kiện approve** (`approve` đòi 0 P0, P1, P2 mở trong phạm vi `r2`). Còn **2 lớp P1** và **1 lớp P2** mở trong phạm vi `r2` (cùng 2 lớp P3; 3 lớp của phần M2–M4 đã cắt sang E2 được giữ nguyên nhãn `CHƯA VÁ` theo §8.3 nhưng không chặn `r2`):

1. **P1 — `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` (`VÁ HỜ`):** `SIGINT` không được cài vào trình xử lý hai pha nên vẫn ném `KeyboardInterrupt` trần ngay trong pha hoãn (`_giet_cay`, `tam.go()` ở L2109, `_ghi_so` cuối); lớp chắn ngoài chưa ghi `p.pid`/`khoa` khi ngắt trước L3760, bỏ sót `bo_loc.ket_thuc`/`sandbox.ket_thuc`/`dfd_*`/`p.stderr`, bỏ qua hậu duệ giữ ống ở `sau_cho` khi `p.poll() is not None`, và `tam.chot()` chạy ngoài `V` sau khi đã trả trình xử lý mặc định.
2. **P1 — `hop-dong-ket-qua-va-lop-chan-ngoai-mau-thuan` (`VÁ SINH LỖI MỚI` / mới):** lớp chắn ngoài ghi đè `bi_ngat` mà không đọc lại `da_dung` (mở lại lớp `t50`) và không giữ `qua_han`; quy tắc cứng `rc = 128 + n` / `trang_thai = bi_ngat` mâu thuẫn trực tiếp với `lenh_run:3881,3893` và ca `r387_m2_ngat_trong_luc_doi_ghi_bi_ngat` (h2: đòi `rc == MA_GHI_WORKSPACE`, `trang_thai == "ghi_workspace"`); dòng 101 và dòng 111 tự mâu thuẫn về `ma_thoat` ở lớp chắn ngoài khi con đã thoát.
3. **P2 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`VÁ HỜ`):** thiếu ca cho `giai_doan == "sau_cho"`; A2(b) chưa buộc `_khoa_danh_tinh` trả `None` ở lần gọi trong lớp chắn ngoài nên đột biến bỏ `p.kill()` có thể sống sót; A4 ghi sai cách vá *"vá `getattr` trên mô-đun `signal`"*; đột biến ngoài main thread có nguy cơ ra `loi` thay vì `giet` trong `cham_mot_ca`; thiếu kiểm chuỗi `ly_do_dung` ở `t72` và một số đột biến nhỏ (`ma_thoat` cứng 130, `tin_hieu_bo_qua_san`, `tin_hieu_khong_cai`, trả không độc lập).

## ĐỐI CHIẾU LƯỢT TRƯỚC

Áp `PROTOCOL_DA_PHIEN.md` §8 và §8.3: mỗi lớp của lượt 1 được xếp vào đúng một trong bốn nhãn (`ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`) bằng bằng chứng tự đo trên `wp2149-r2.md` và mã tại `82cec991`.

| ID | `class_slug` | Mức r1 | Nhãn r2 | Bằng chứng tự đo |
|---|---|---|---|---|
| F01 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | **VÁ HỜ** | `r2` đã dựng vùng `V`, pha ném/hoãn, lớp chắn ngoài, điều kiện main thread/`SIG_IGN`/trả từng tín hiệu (`wp2149-r2.md:77-115`), và làm rõ nhánh `#1252`/`#387`. Nhưng tự đo với `launcher.py` cho thấy: (a) **không cài `SIGINT`** (`wp2149-r2.md:83`), nên trong pha hoãn `SIGINT` vẫn ném `KeyboardInterrupt` trần cắt ngang `_giet_cay` (L3798), bị `tam.go()` (L2109) nuốt thành `tam_trust_da_go=False`, và cắt ngang `_ghi_so` cuối (L3967); (b) lớp chắn ngoài (L107–L114) không ghi `p.pid`/`khoa` nếu ngắt giữa `_phong` (L3716) và `ban_ghi.update(pid=...)` (L3760), không dừng `bo_loc`/`sandbox` (L3724–L3726), không nêu đóng `dfd_luot`/`dfd_kq`/`p.stderr`, và bỏ qua `_giet_cay` khi `p.poll() is not None` dù hậu duệ giữ ống còn sống (`sau_cho`); (c) khi `p` đã thoát, bước 3 thiếu `<mô tả giết hoặc chua sinh con>`, còn khi thiếu khoá trên POSIX `p.kill()` không giết nhóm (`start_new_session=True` ở L3653); (d) `tam.chot()` (L2132) chạy **ngoài `V`** sau khi đã trả trình xử lý mặc định. |
| F02 | `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` | P1 | **CHƯA VÁ** | Thuộc M2–M4 đã cắt sang packet kế nhiệm E2 (`wp2149-r2.md:38,148`). Theo `PROTOCOL_DA_PHIEN.md` §8.3: *"Thiếu quan sát, cắt acceptance hoặc chuyển biểu hiện ra ngoài scope không được tính là vá."* Giữ slug trong lịch sử và bắt buộc đưa vào `hinh_dang_ke_thua` của E2. **Không chặn `r2`** vì M2–M4 không nằm trong mã của `r2`. |
| F03 | `hien-trang-so-lieu-luu-tru-khong-khop` | P2 | **ĐÃ VÁ THẬT** | `wp2149-r2.md:54` ghi lệnh và số mới (**13** tệp `ops/**/*.json`, **3** tệp `ops/**/run.json`). Tự đo trên `82cec991`: `git grep -l -E '"trang_thai"[[:space:]]*:[[:space:]]*"dang_chay"' -- 'ops/**/*.json'` trả đúng **13** tệp; `-- 'ops/**/run.json'` trả đúng **3** tệp. |
| F04 | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | **VÁ HỜ** | `r2` đã sửa cơ chế chạy đột biến nhắm đích (`chay_dot_bien()` + `patch.dict` theo khuôn `r1079`, đã xác nhận chạy được với `launcher_test.py:21705-21910`), nêu nối `*R2149_DOT_BIEN` vào `DOT_BIEN` và kiểm `@ca`/`t116`/`t117`/`kiem_registry(CA)`. Nhưng còn hở 5 điểm trong A1–A4 (xem chi tiết mục Finding). |
| F05 | `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` | P2 | **CHƯA VÁ** | Thuộc M2–M4 đã cắt sang E2 (`wp2149-r2.md:38,148`). Theo §8.3, không tính là đã vá; giữ slug cho `hinh_dang_ke_thua` của E2. **Không chặn `r2`**. |
| F06 | `dinh-danh-launcher-thieu-ranh-gioi-may` | P3 | **CHƯA VÁ** | Thuộc M2–M4 đã cắt sang E2 (`wp2149-r2.md:38,148`). Theo §8.3, không tính là đã vá; giữ slug cho `hinh_dang_ke_thua` của E2. **Không chặn `r2`**. |
| F07 | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | **VÁ HỜ** | 2/4 mục con đã đóng thật trong `r2`: A6 ghi rõ `python3` container + ghi cả hai nếu khác 3.13.18 (`wp2149-r2.md:142`); nhắc kiểm tay M8/`moc_10_2_2`/`nghiem_thu` bên cạnh miễn D2 theo `ADR-0073` (`wp2149-r2.md:161`). Mục con `nhip_loi: 0` chuyển sang E2 cùng M2 (theo §8.3 chưa tính là vá). Mục con biên dư trần `ADR-0053` thực tế hẹp hơn (~60 dòng theo ước lượng `r2`, có thể sát/chạm 450 khi thêm các ca/đột biến thiếu ở F04 và `sau_cho`). |

### Đánh giá việc cắt M2–M4 sang E2

- **Hợp lệ về kỹ thuật và `ADR-0053`:** `ADR-0053` cho phép dừng trước review để tách thiết kế; M1 đủ điều kiện **Stable Slice** (`PROTOCOL_DA_PHIEN.md` §12): hữu ích độc lập (ngăn `SIGTERM`/`SIGHUP` để lại con mồ côi và `dang_chay`), có nghiệm thu A1–A6 riêng, không phụ thuộc M2–M4, không làm yếu security/gate. Ước lượng M1–M4 gộp (~200 + 420 = ~620 dòng thêm) vượt trần `sensitive` 450 dòng của `ADR-0053` là hợp lý.
- **Lịch sử lớp giữ ở đâu:** F02, F05, F06 mới xuất hiện **1 lần** ở lượt 1 (dưới ngưỡng 2 lần của `ADR-0069` Q3); `r2` đã giữ tên slug và ghi nghĩa vụ mang sang `hinh_dang_ke_thua` của E2 — chặt hơn mức sàn của `ADR-0069` Q3. Tuy nhiên, tại `82cec991`, đường dẫn `ops/specs/wp2149/review/verdict_lop/dac_ta-1.json` và `ops/specs/wp2149/review/rv1/VERDICT.md` mà `wp2149-r2.md:36` dẫn **chưa có trong repo** (hợp lệ trước khi đẩy theo `ADR-0072` Q4), và Issue E2 chưa mở — phải lưu đủ biên nhận khi đẩy nhánh đặc tả và dẫn permalink khi mở E2.
- **Vì sao chọn `CHƯA VÁ` cho F02, F05, F06:** trong bốn nhãn bắt buộc của §8, chuyển sang packet kế nhiệm không phải `ĐÃ VÁ THẬT`, không phải `VÁ HỜ` hay `VÁ SINH LỖI MỚI`, mà đúng là **`CHƯA VÁ`** (phạm vi E2, không chặn `r2`).

### Tín hiệu hội tụ (§12, `ADR-0069` Q4)

- `U` (cuối lượt 1) = 7 lớp (`F01`–`F07`); `F` (được xác minh `ĐÃ VÁ THẬT` ở lượt 2) = 1 lớp (`F03`).
- `|F|/|U|` = **1/7 (14,3%)** (riêng 4 lớp còn trong phạm vi `r2`: 1/4 = 25%; 3 lớp `F02`/`F05`/`F06` tách sang E2 không cộng vào `F`). Đây là chuyển tiếp đầu tiên (`r1 → r2`), chưa chạm dừng cứng hai chuyển tiếp liên tiếp < 50% của `ADR-0069` Q4 mục 4.
- `r2` là revision đặc tả thứ **2/3** theo `ADR-0069` Q2 (chỉ còn 1 revision `r3` trước khi phải thu hẹp hoặc tách theo Q3). Lớp `F01`, `F04`, `F07` đã xuất hiện **2 lần** (nếu còn ở lượt 3 sẽ chạm ngưỡng `xet_lai_cach_lam` của `ADR-0068` Q1 mục 7 / `ADR-0069` Q4 mục 2).

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Vị trí trong đặc tả | Trạng thái |
|---|---:|---:|---|---|
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | 4 | M1 (`wp2149-r2.md:81-115`) | mở (`VÁ HỜ`, F01) |
| `hop-dong-ket-qua-va-lop-chan-ngoai-mau-thuan` | P1 | 3 | M1 (`wp2149-r2.md:97-115`) | mở (`VÁ SINH LỖI MỚI`, mới) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 5 | A1–A4 (`wp2149-r2.md:122-141`) | mở (`VÁ HỜ`, F04) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 2 | Ước lượng (`wp2149-r2.md:144`), E2 | mở (`VÁ HỜ`, F07) |
| `bien-cai-dat-tin-hieu-va-ho-so-chua-ghi-ro` | P3 | 4 | M1 (`wp2149-r2.md:81-87`), `ngoai_pham_vi`, `luat_dung`, A1–A4 | mở (mới) |
| `hien-trang-so-lieu-luu-tru-khong-khop` | P2 | 0 | Hiện trạng (`wp2149-r2.md:54`) | đóng (`ĐÃ VÁ THẬT`, F03) |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` | P1 | 0 (trong r2) | Chuyển sang E2 (`wp2149-r2.md:38,148`) | chuyển E2 (`CHƯA VÁ`, F02; không chặn r2) |
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` | P2 | 0 (trong r2) | Chuyển sang E2 (`wp2149-r2.md:38,148`) | chuyển E2 (`CHƯA VÁ`, F05; không chặn r2) |
| `dinh-danh-launcher-thieu-ranh-gioi-may` | P3 | 0 (trong r2) | Chuyển sang E2 (`wp2149-r2.md:38,148`) | chuyển E2 (`CHƯA VÁ`, F06; không chặn r2) |

Tổng **trong phạm vi `r2`**: **5 lớp mở** (0 P0, **2 P1**, **1 P2**, 2 P3), 18 biểu hiện; **1 lớp đóng** (`F03`). Ngoài ra **3 lớp chuyển sang E2** (`CHƯA VÁ`, không chặn `r2`).

## Chi tiết từng finding

### 1. `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` — **P1** (`VÁ HỜ`, F01, 4 biểu hiện)

- **Vị trí:** `wp2149-r2.md:81-115` (Cài/trả, hai pha, lớp chắn ngoài).
- **Bằng chứng trích mã** (`.claude/dev/launcher.py` tại `82cec991`):
  1. **Pha hoãn không chắn `SIGINT`:** dòng 83 chỉ cài `SIGTERM` và `SIGHUP`, không cài `SIGINT`. Do đó `signal.default_int_handler` vẫn ném `KeyboardInterrupt` trần **ngay trong pha hoãn**: trong `_giet_cay` (L3798, có `time.sleep` tới ~2,3s), trong `tam.go()` (L2109 bắt `KeyboardInterrupt` và lặng lẽ đặt `tam_trust_da_go = False`), và trong `_ghi_so` cuối (L3967). Khi `SIGTERM` tới trước (ghi `X=SIGTERM, n=15`) rồi `SIGINT` tới sau trong `_giet_cay` và thoát ra lớp chắn ngoài dưới dạng `KeyboardInterrupt` trần, đặc tả cũng chưa nói lớp chắn ngoài lấy tín hiệu đầu `X` đã lưu (143/SIGTERM) thay vì ngoại lệ vừa bắt (130/SIGINT).
  2. **Lớp chắn ngoài sót cập nhật `pid`, dọn luồng nền/fd và hậu duệ giữ ống ở `sau_cho`:**
     - Giữa `p = _phong(...)` (L3716) và `ban_ghi.update(pid=p.pid, khoa_danh_tinh=khoa)` (L3760), `ban_ghi["pid"]` vẫn là `None`. Bước 3 (`wp2149-r2.md:111`) chỉ nói *"Phần sổ đã có từ trước (`pid`, `khoa_danh_tinh`, …) giữ nguyên"* — không ghi `p.pid` (và `khoa` vừa lấy được ở bước 2) vào `ban_ghi`.
     - Tại `sau_cho` (sau `p.wait()`), `p.poll()` khác `None` nên bước 2 bỏ qua `_giet_cay`, dù hậu duệ giữ ống vẫn có thể còn sống (chính là lý do `bo_loc.ket_thuc(10)` ở L3806 chờ EOF tới 10s).
     - `bo_loc.bat_dau()` (L3724) và `sandbox.bat_dau()` (L3726) mở luồng nền trước `khoa_danh_tinh` (L3759), còn bước 4 chỉ nói *"đóng các tệp đang mở"* — chưa gọi `bo_loc.ket_thuc`/`sandbox.ket_thuc`, chưa nêu đóng `dfd_luot`/`dfd_kq`/`p.stderr` (và `_fd` nếu ngắt ngay giữa `os.open` L3608 và `os.fdopen` L3609), và bỏ qua `bo_loc.ghi_so`/`sandbox.ghi_so`.
  3. **Thiếu khoá sau `_phong` và trường hợp `p` đã thoát:** trên POSIX `start_new_session=True` (L3653) nên `p.kill()` chỉ giết `p`, không giết nhóm nếu `p` kịp đẻ cháu (r2 có ghi `giet_tron_ven: false` — nên nêu thẳng giới hạn này). Khi `p is not None` và `p.poll() is not None`, bước 2 không chạy và bước 3 chưa quy định chuỗi `<mô tả giết hoặc chua sinh con>`.
  4. **`tam.chot()` nằm ngoài `V`:** `_voi_trust_tam` gọi `tam.chot()` (L2132) trong `finally` **sau** khi `lenh_run` đã trả về (đường `chup_truoc` L3667 hoặc lớp chắn ngoài) và đã trả trình xử lý mặc định `SIGTERM`/`SIGHUP`; tín hiệu tới đúng lúc `tam.chot()` sẽ giết launcher trước khi gỡ trust tạm.
- **Đề xuất sửa:** Hoặc tạm hoãn `SIGINT` trong pha hoãn (cài đủ cả `SIGINT`, giữ nguyên chuỗi/rc 130 cho `SIGINT` đầu tiên), hoặc ghi rõ giới hạn `SIGINT` thứ hai và luôn dùng tín hiệu `X` đầu tiên đã lưu ở lớp chắn ngoài; bổ sung ghi `p.pid`/`khoa` (nếu có), dọn `bo_loc`/`sandbox`/`dfd_luot`/`dfd_kq`/`p.stderr`, quy định mô tả khi `p` đã thoát, và gọi `tam.go()` hoặc ghi rõ giới hạn `tam.chot()` trong `chua_do_duoc`.

### 2. `hop-dong-ket-qua-va-lop-chan-ngoai-mau-thuan` — **P1** (`VÁ SINH LỖI MỚI`, mới, 3 biểu hiện)

- **Vị trí:** `wp2149-r2.md:97-115` (*Hợp đồng kết quả* và *Lớp chắn ngoài*).
- **Bằng chứng trích mã:**
  1. **Lớp chắn ngoài mở lại lớp `t50` và ghi đè `qua_han`:** bước 3 (`wp2149-r2.md:111`) luôn ghi `trang_thai: bi_ngat` và `ma_thoat: 128 + n` mà **không** đọc lại `so_moi = _doc_so(thu_muc)` để giữ `da_dung` (khác L3869–L3874) và **không** kiểm `qua_han` (khác L3871, L3881, L3893). Nếu `stop` vừa ghi `da_dung` (hoặc `p.wait()` đã `TimeoutExpired` và đặt `qua_han = True`), rồi `SIGTERM` tới trong `finally:` của khối `p.wait` (L3801–L3809, `sandbox.ket_thuc(5)` / `bo_loc.ket_thuc(10)`) hay ngay trước L3869, lớp chắn ngoài sẽ ghi đè thành `bi_ngat` / `143`.
  2. **Mâu thuẫn trực tiếp với `lenh_run:3881,3893` và `r387_m2_ngat_trong_luc_doi_ghi_bi_ngat` (h2):** `wp2149-r2.md:97-102` khẳng định vô điều kiện launcher trả `128 + n` và `trang_thai: bi_ngat` (chỉ trừ pha hoãn chốt sổ). Nhưng trong mã hiện hành (và ca `r387_m2_ngat_trong_luc_doi_ghi_bi_ngat` tại `launcher_test.py:18151-18153`), `ngat_khi_chup` và `ngat_khi_cho` **chỉ** thay `xong`; khi `snapshot_ket_qua == "ghi_workspace"`, sổ phải giữ `ghi_workspace` và rc là `MA_GHI_WORKSPACE`, không phải `128 + n` hay `bi_ngat`. Tương tự, ở pha hoãn chốt sổ, nếu lượt có `trang_thai` là `ghi_workspace`, `khong_do_duoc_workspace`, `qua_han`, `da_dung`, hay `trust_tam_chua_go`, việc trả cứng `128 + n` sẽ che mã lỗi thật (và L3970 sẽ in `trang thai: xong  ma_thoat=143` trong khi `run.json` ghi `ma_thoat: 0`).
  3. **Tự mâu thuẫn về `ma_thoat` của lớp chắn ngoài khi con đã thoát:** dòng 101 ghi *"lớp chắn ngoài **khi con chưa thoát**, ghi `128 + n`"* (không nói ghi gì khi con **đã** thoát ở `sau_cho`), còn dòng 111 lại ghi unconditionally *"`ma_thoat: 128 + n`"*.
- **Đề xuất sửa:** Chốt một bảng thứ tự ưu tiên duy nhất (`da_dung` > `qua_han` > `bi_ngat` > `ghi_workspace` > `khong_do_duoc_workspace` > `trust_tam_chua_go` > `xong`) áp cho cả lớp chắn ngoài lẫn hai nhánh `#1252`/`#387` và pha hoãn chốt sổ; lớp chắn ngoài phải đọc `_doc_so(thu_muc)` để giữ `da_dung`, giữ `qua_han` nếu đã quá hạn, và thống nhất dòng 101 với dòng 111 về `ma_thoat` ở `sau_cho` (giữ `ma_that` nếu đã có hay luôn `128 + n`).

### 3. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` — **P2** (`VÁ HỜ`, F04, 5 biểu hiện)

- **Vị trí:** A1–A4 (`wp2149-r2.md:122-141`).
- **Bằng chứng:**
  1. **Thiếu ca cho `giai_doan == "sau_cho"`:** dòng 111 định nghĩa 3 giá trị (`truoc_phong`, `sau_phong_truoc_cho`, `sau_cho`), nhưng A2 chỉ đo (a) `truoc_phong` và (b) `sau_phong_truoc_cho`; không có ca tiêm `SIGTERM` trong `finally:` của `p.wait` (ví dụ vá `bo_loc.ket_thuc` hoặc `sandbox.ket_thuc` hay ngay sau `p.wait` trước L3869).
  2. **A2(b) không buộc `_khoa_danh_tinh` trả `None` trong lớp chắn ngoài:** A2(b) chỉ vá *lần gọi đầu tiên* để gửi `SIGTERM`. Khi lớp chắn ngoài gọi lại `_khoa_danh_tinh(p.pid)` (bước 2 dòng 109), nó sẽ lấy được khoá thật và đi nhánh `_giet_cay` — nên đột biến *"ở (b), bỏ đường `p.kill()` khi thiếu khoá"* sẽ **sống sót**. A2(b) cần thêm ca con giữ `_khoa_danh_tinh` trả `None` và khẳng định `giet_tron_ven is False` kèm mô tả `"khong co khoa; da kill qua handle Popen"`.
  3. **A4 hướng dẫn vá sai kỹ thuật:** dòng 139 ghi *"vá `getattr` trên mô-đun `signal`"*. `getattr` là hàm builtin, không phải thuộc tính của mô-đun `signal` — phải xoá/vá `signal.SIGHUP` (ví dụ `patch.object` hoặc `delattr`) hoặc vá `getattr` trong namespace của module launcher.
  4. **Đột biến *"cài khi không ở main thread"* có nguy cơ ra `loi` thay vì `giet`:** ngoài main thread, `signal.signal` ném `ValueError`. Trong `cham_mot_ca` (`launcher_test.py:254-255`), chỉ `TinHieuChotCa` mới tính là `giet`; `ValueError` không được bắt đổi sang `bang(False, ...)` sẽ bị phân hạng `loi` (tín dụng giả). A4 cần ghi rõ bắt lỗi trong luồng con rồi chốt bằng `bang(...)` ở luồng chính.
  5. **Sót chốt kiểm nhỏ:** `t72` (`launcher_test.py:1843-1875`) **không** kiểm `ly_do_dung`, nên đột biến đổi chuỗi `SIGINT` thành `"bi ngat (SIGINT): ..."` sẽ qua A1; A1 thiếu đột biến cứng `ma_thoat = 130` (tách khỏi `rc = 130` vì `lenh_run:3920` ghi `ma_that`); A4 thiếu đột biến bỏ ghi `tin_hieu_bo_qua_san`, bỏ ghi `tin_hieu_khong_cai`, và trả không độc lập khi lần trả đầu ném lỗi.
- **Đề xuất sửa:** Bổ sung đủ 5 điểm trên vào A1–A4.

### 4. `mau-thuan-nho-cau-chu-va-bien-du-tran` — **P3** (`VÁ HỜ`, F07, 2 biểu hiện)

- **Vị trí:** Ước lượng kích thước (`wp2149-r2.md:144`), mục `nhip_loi` chuyển sang E2.
- **Bằng chứng:**
  1. `r2` ước lượng `90 + 300 = 390` dòng thêm (dư ~60 dòng so với trần 450 của `ADR-0053`). Khi cộng thêm các ca/đột biến ở Finding 1–3 (`sau_cho`, (b) thiếu khoá, `da_dung`/`qua_han` trong lớp chắn ngoài, đủ đột biến A4), tổng thực tế có thể rơi vào khoảng ~365–495 dòng — rất sát trần. (`r2` đã có quy tắc dừng và chia tiếp trước review nếu vượt.)
  2. Mục con `nhip_loi: 0` (từ F07 r1) đã chuyển sang E2 cùng M2; giữ ghi chú để E2 chốt.
- **Đề xuất sửa:** Rà lại ước lượng khi triển khai; nhớ E2 cần chốt `nhip_loi: 0` hay bỏ trường.

### 5. `bien-cai-dat-tin-hieu-va-ho-so-chua-ghi-ro` — **P3** (mới, 4 biểu hiện)

- **Vị trí:** `wp2149-r2.md:81-87, 119-120, 152-153, 164`.
- **Bằng chứng:**
  1. `signal.getsignal(sig)` có thể trả `None` (handler C không cài từ Python); kiểm mỗi `is signal.SIG_IGN` sẽ bỏ sót và gọi `signal.signal(sig, None)` trong `finally` sẽ ném `TypeError`.
  2. `tin_hieu_bo_qua_san` và `tin_hieu_khong_cai` gán sau lần `_ghi_so` đầu (L3591) nên chưa có trên đĩa cho tới lần `_ghi_so` kế; chưa nêu rõ `tin_hieu_bo_qua_san` bỏ khỏi sổ khi rỗng hay ghi `[]` (khác `tin_hieu_hoan` đã nêu rõ).
  3. `ngoai_pham_vi` dòng 153 chưa nhắc việc `chup_truoc` đổi `ma_thoat` của `SIGINT` từ `null` (L3667–L3672) sang `130`; `luat_dung` dòng 164 liệt kê sót `ADR-0055` và `ADR-0060`.
  4. `chay_dot_bien()` (`launcher_test.py:21909`) trả tuple `(hong, khong_do)` (không phải `int` dù annotation ghi `-> int`); nên ghi rõ script nhắm đích kiểm `== (0, 0)` trên POSIX và thêm phần tử thứ 4 `("posix", "...")` vào các mục `R2149_DOT_BIEN` (L21742–L21748) để Windows CI không chấm sai. Ngoài ra, khi đẩy nhánh đặc tả theo `ADR-0072` Q4, nhớ kèm `ops/specs/wp2149/review/verdict_lop/dac_ta-1.json` và `rv1/VERDICT.md` để E2 có đường dẫn bền.
- **Đề xuất sửa:** Chỉnh ngắn bốn chi tiết trên trong `r3`.

## Trả lời ngắn 5 câu hỏi bắt buộc

1. **Đường còn hở sau lần `_ghi_so` `dang_chay` đầu tiên:** CÓ. Chi tiết ở Finding 1 và 2: (a) `_ghi_so` trung gian an toàn trước `SIGTERM`/`SIGHUP` (trên POSIX `os.replace` nguyên tử, `finally` xoá `tam`, lớp chắn ngoài ghi lại), trừ trường hợp `SIGINT` thứ hai trong pha hoãn; (b) ngay sau `_phong` khi chưa có khoá, `ban_ghi["pid"]` chưa được cập nhật, `p.kill()` chỉ giết `p` không giết nhóm (`start_new_session=True`), `bo_loc`/`sandbox` chưa được dừng nếu ngắt sau L3724–L3726; (c) lúc `finally:` của `p.wait`, lớp chắn ngoài đè `da_dung`/`qua_han` và bỏ qua hậu duệ giữ ống; (d) lúc lớp chắn ngoài đang chạy, `SIGINT` vẫn không bị chặn (chỉ `SIGTERM`/`SIGHUP` đang hoãn) và `tam.chot()` nằm ngoài `V`.
2. **Hợp đồng `ma_thoat` / rc / `ly_do_dung` / `trang_thai`:** CÓ mâu thuẫn với `r387_m2_ngat_trong_luc_doi_ghi_bi_ngat` (h2) và tự mâu thuẫn ở dòng 101 vs 111 về `ma_thoat` lớp chắn ngoài khi con đã thoát (Finding 2). `t72` và `r1252_ngat_khi_chup` không mâu thuẫn, nhưng `t72` không canh chuỗi `ly_do_dung`.
3. **Điều kiện cài/trả:** Gần đủ và đo được; còn hở `getsignal() is None`, chưa rõ thời điểm flush/bỏ qua khi rỗng của `tin_hieu_bo_qua_san`, và A4 ghi sai cách vá `getattr` trên mô-đun `signal`.
4. **A1–A6, `chay_dot_bien()` và kích thước:** `chay_dot_bien()` + `patch.dict(chay_dot_bien.__globals__, {"DOT_BIEN": R2149_DOT_BIEN, "DOT_BIEN_HOOK": [], "DOT_BIEN_HARNESS": []})` **chạy được** với mã hiện có (L21705–L21910, trả `(hong, khong_do)`). Chưa đủ ca/đột biến cho mọi chốt M1 (Finding 3). Ước lượng 390/450 hợp lý nhưng sát trần `ADR-0053` (~365–495 khi đủ ca).
5. **Phạm vi, Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `chua_do_duoc`:** Đúng. `_tinh_lop_tu_write_set` trả `sensitive`; Windows đúng thứ tự M3 (dừng ở bước 2 `.claude/dev/**` → `required` trước bước miễn tài liệu); hai dòng `mien_cong:` khớp `_MIEN_RE` (`packet_loop.py:3547`); `pham_vi_e` đúng `E5` không `E4`; chỉ cần thêm ghi chú nhỏ về `tam.chot()`/`SIGINT` ở `chua_do_duoc` và `ADR-0055`/`ADR-0060` ở `luat_dung`.

## Đã kiểm mà không thấy lỗi

- Băm SHA-256 của `wp2149-r2.md` khớp `061d6837717e2d8b8e98d9864caeb6dcc691a900a12c52c0d7121818606cb922`; của `wp2149-r1.md` khớp `06b1ba8bfb0073e60a7b8852b6ac226d1a77e7a673428f3e6eb12fdcba15a9d2`; `HEAD` khớp `82cec991191d436ff5d2133abd31df8851af2cf5`; worktree sạch.
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả đúng `sensitive`.
- Hai dòng khai trần `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` thoả `cat-file` tại OID (`rc=0`), tại `^1` (`rc=128`), và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` khớp mẫu Q1.
- Cắt M2–M4 sang E2 thoả `ADR-0053` và *Stable Slice* của `PROTOCOL_DA_PHIEN.md` §12.
- Số đo lưu trữ trên `82cec991`: **13** tệp `ops/**/*.json`, **3** tệp `ops/**/run.json`.
- `.claude/dev/launcher.py` có 0 lời gọi `signal.signal(`; các chỗ bắt `KeyboardInterrupt` khớp đúng L2109 (`tam.go`), L3667, L3797, L3837, L3864.
- Hai dòng `mien_cong:` (`K6,K7` và `D2`) khớp `_MIEN_RE` tại `.claude/dev/packet_loop.py:3547` (dùng đúng dấu gạch dài `\u2014`).
- `t116` regex (`^def [tr]\d+_`) khớp `r2149_*`; `t117` quét trọn `DOT_BIEN`; `chay_dot_bien()` hỗ trợ `patch.dict` theo khuôn `r1079` (`launcher_test.py:12119`) và tuple 4 phần tử `("posix", ly_do)` (L21742–L21748).
- Các ca `t29`, `t31`, `t32`, `t33`, `t50`, `t69`, `t72`, `t116`, `t117`, `r1252_*`, `r387_*` và `kiem_registry(CA)` đều tồn tại trong `launcher_test.py`.

## Phần chỉ đọc / không đo được

- Môi trường review chạy trên **Windows**, nên không thực nghiệm trực tiếp tín hiệu POSIX (`SIGINT`, `SIGTERM`, `SIGHUP`, `SIGKILL`, `SIG_IGN`/`nohup`) hay `os.replace` trên Linux; các kết luận dựa trên phân tích mã nguồn.
- Không chạy `launcher_test.py`, `chay_dot_bien()` hay `packet_loop.py` trên bản sao ngoài kho (review đặc tả, chưa có mã `T`).
- Không có mạng / GitHub API: chưa đọc Issue #2149, comment #1967, lease `wp2138-r1-g1-google_antigravity` trên remote (không thấy tệp `wp2138` trong `ops/leases/` tại `82cec991`), và chưa fetch `origin/master` để kiểm `--first-parent origin/master` (mới kiểm `--first-parent HEAD`).
- Các đường dẫn `ops/specs/wp2149/review/verdict_lop/dac_ta-1.json` và `ops/specs/wp2149/review/rv1/VERDICT.md` chưa có trong `82cec991` (chưa đẩy nhánh đặc tả theo `ADR-0072` Q4).

KET_LUAN: changes_requested
