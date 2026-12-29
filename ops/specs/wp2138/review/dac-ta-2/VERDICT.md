# Review độc lập đặc tả wp2138 r1 — Lượt 2

- `reviewed_sha`: `941d8c00558bf906285b2a15d5671f15bdf1a484`
- `spec_sha256`: `b6c7aa8898f55094f92e7888a263605187165080b1e4fd31a94930b1166abbae`
- `provider`: `anthropic_claude`
- `execution_surface`: `claude_code`
- `transport`: `machine/local`
- `launcher_run_id`: `e464ac69a7904910a0feda0b2bb88d2f` (`short_id`: `e464ac69`)
- `bat_dau_utc`: `2026-12-29T03:02:16Z`
- `ket_thuc_utc`: `2026-12-29T03:06:29Z`
- `thoi_luong_giay`: `253.284`
- `stdout_sha256`: `f8dbccfc2db4f9558d63d15834401012aad0cf4e0176ce4bf75bf8ac04b36330`
- `ket_luan`: `approve`

---

**Review đặc tả wp2138 r1, lượt 2: approve.** Không còn finding P0, P1 hay P2 nào mở. Bốn finding của lượt 1 đều đã vá thật. Có thêm một ghi chú P3 mới. Tôi chỉ đọc, không sửa tệp nào, không gọi mạng, không chạy selftest hay bộ nặng.

## 1. Mốc tự đo

| Kiểm | Kết quả |
|---|---|
| `HEAD` | `941d8c00558bf906285b2a15d5671f15bdf1a484`, khớp T. B..T có 2 commit (`d710042`, `941d8c0`) |
| `tree` | `71c9ec72533eee0113b5f4647a6c70b4da17c894`, khớp |
| `git status --porcelain` | rỗng, trước và sau khi đo |
| `git diff --check B T` | `rc=0` |
| Diff B→T | 3 tệp thêm mới: `ops/specs/wp2138-r1.md` (+100), `ops/specs/wp2138/review/dac-ta-1/VERDICT.md` (+76), `ops/specs/wp2138/review/verdict_lop/dac_ta-1.json` (+71). Cả ba mode `100644` |
| EOL của đặc tả | 0 ký tự CR, chỉ có LF |
| `sha256` của đặc tả | trên đĩa và blob tại T đều là `b6c7aa88…abbae`, khớp mốc giao |
| `adr-song --root .` | `rc=0`: 72 ADR, 72 dòng §20, khớp 1–1 |
| `doctrine-scan --root .` | `rc=0`: 21 tệp, 0 chỗ chép doctrine |
| `kiem-verdict dac_ta-1.json` | `HỢP LỆ: wp2138 dac_ta-1 ket_luan=changes_requested`, `rc=0` |
| H1 | dòng 5: `# wp2138 r1 — Thay toàn bộ assert trần của cụm r2118…`, đạt |
| `ADR-0055@d2e3052…` | phép 1 `rc=0`, phép 2 `rc=128` (khác 0), phép 3 `rc=0`. Clone không shallow. Có đúng 1 dòng khai |
| `ADR-0053@8ab1007…` (`0053-tran-kich-thuoc-sensitive-len-sau-tep.md`) | phép 1 `rc=0`, phép 2 `rc=128`, phép 3 `rc=0` |
| `tran_dung_som: ADR-0069` | có |
| `dieu_kien_merge:` | không có |

Giới hạn: phép 3 đo trên `origin/master` cục bộ. Ref này bằng B và chưa fetch lại, vì tôi không được gọi mạng.

Tôi tự đo thêm trên tệp `.claude/dev/launcher_test.py` tại T. Tệp này giống hệt ở B (`git diff --quiet` cho `rc=0`):
- **Quét AST mọi hàm có `2118` trong tên:** chỉ có ba `ast.Assert`. Hai cái nằm trong `_r2118_run` (khoảng 18592–18692), ở dòng 18658 và 18689. Cái thứ ba nằm trong `r2118_run_bam` (`def` ở 18725), ở dòng 18730.
- **Ngoài cụm này:** không còn hàm cấp đỉnh nào thiếu `@ca` mà chứa `assert`. Cũng không lớp nào chứa `assert`.
- **Tái hiện `r1122_khong_assert_tran_trong_ca()`:** ca này ném `TinHieuChotCa: assert tran trong ca: thua ['r2118_run_bam'], cho phep khong con dung []`, khớp mục Bối cảnh của đặc tả.
- **`chot_tu_ca_khac` (dòng 218):** chỉ coi là chốt của ca khác khi khung traceback thuộc một ca đã đăng ký trong `CA`. `_r2118_run` không có `@ca`, nên `bang()` gọi bên trong nó vẫn được tính là `giet` cho ca đích. Như vậy A1.3 đạt được.
- **Bốn đột biến nhắm `run_bam`:** `tran`, `bien`, `dung_bam`, `doc_lai` nằm đúng ở dòng 18769–18772.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC (`dac-ta-1` → `dac-ta-2`)

| ID | class_slug | Mức cũ | Nhãn | Bằng chứng tự đo |
|---|---|---|---|---|
| F1 | `lop-assert-tran-r2118-chua-quet-het` | P2 | **ĐÃ VÁ THẬT** | `muc_tieu` (dòng 57–60) nay liệt kê cả 3 chỗ: 18658, 18689, 18730. Mỗi chỗ có câu thay bằng `bang(...)` đúng biểu thức gốc. A1.1 đòi quét AST `r2118_*` cùng `_r2118_run` ra 0 `ast.Assert`. A1.4 đổi thành `+3/-3`, và `luat_dung` cũng ước lượng `+3/-3`. Quét AST của tôi cho đúng 3 chỗ trong cụm. Bản vá không sinh lỗi mới: không nới danh sách cho phép của `r1122`, không thêm tệp vào write set |
| F2 | `nghiem-thu-thieu-buoc-dot-bien-workflow` | P2 | **ĐÃ VÁ THẬT** | `objective` không còn khai "`launcher-windows.yml` đạt lại". A1.3 thêm phép đo `--dot-bien` cho mọi đột biến `r2118_*` trên T, đối chiếu với B, và đòi 0 `loi`, 0 sống sót. `chua_do_duoc` (dòng 98–100) ghi rõ bước `--dot-bien` đầy đủ của workflow trên hai nền là chưa đo |
| F3 | `vi-tri-dong-lech-def-va-assert` | P3 | **ĐÃ VÁ THẬT** | Dòng 48 ghi "Dòng 18730 … (`def` ở dòng 18725)", dòng 49 ghi `def` của `_r2118_run` ở 18592, dòng 60 cũng ghi `def` 18725. Cả ba số tôi đo đều khớp |
| F4 | `m3-chua-khai-phan-loai-packet-ma` | P3 | **ĐÃ VÁ THẬT** | `pham_vi_e` (dòng 89–90) ghi "`required` (khớp bước 2 vì chạm `.claude/dev/**`), miễn theo `K6`", và nói rõ lời miễn chỉ có hiệu lực khi đã được ghi và đọc lại, neo đúng SHA |

## 3. Finding mới

### F5 (P3): `nghiem-thu-dot-bien-r2118-chua-chi-cach-loc`
**Vấn đề.** A1.3 đòi kết quả `--dot-bien` riêng cho nhóm `r2118_*` trên cả T và B. Nhưng `launcher_test.py` không có cờ nào lọc theo tên đột biến. Ở dòng 22102–22110 chỉ có `--dot-bien`, `--moi-truong`, `--lap-ca`, `--lan`, `--nhat-ky`, và `chay_dot_bien` (dòng 21705) duyệt toàn bộ `DOT_BIEN`.
- Muốn đo nhóm `r2118_*`, executor phải chạy trọn `--dot-bien` hai lần (B và T) rồi lọc output, hoặc tự dựng một harness.
- Mục `ngoai_pham_vi` lại ghi "không kèm script thực thi".
- Đặc tả cũng không nói phép đo này thuộc vòng vá hay thuộc "bộ nặng một lần" theo `ADR-0072` Q1.

**Vì sao chỉ là P3.** Nhánh "hoặc đối chiếu kết quả từng đột biến `r2118_*` giữa `B` và `T`" vẫn làm được bằng cách chạy trọn rồi lọc. Tiêu chí đạt (0 `loi`, 0 sống sót) đã rõ.

**Gợi ý.** Ghi rõ lệnh sẽ chạy (chạy trọn `--dot-bien`, lọc các dòng `r2118_`) và thời điểm chạy theo `ADR-0072`.

## 4. Bảng lớp (`ADR-0068` Q1)

| ID | class_slug | Mức | Số chỗ | Trạng thái |
|---|---|---|---|---|
| F1 | `lop-assert-tran-r2118-chua-quet-het` | P2 | 3 (18658, 18689, 18730) | đã vá thật |
| F2 | `nghiem-thu-thieu-buoc-dot-bien-workflow` | P2 | 1 (A1.3 và `chua_do_duoc`) | đã vá thật |
| F3 | `vi-tri-dong-lech-def-va-assert` | P3 | 2 (dòng 48–49, 60) | đã vá thật |
| F4 | `m3-chua-khai-phan-loai-packet-ma` | P3 | 1 (`pham_vi_e`) | đã vá thật |
| F5 | `nghiem-thu-dot-bien-r2118-chua-chi-cach-loc` | P3 | 1 (A1.3) | mở, không chặn |

Không lớp nào xuất hiện ở ba lượt, nên chưa chạm điều kiện `xet_lai_cach_lam`.

## 5. Phân loại Windows theo đúng thứ tự `ADR-0060` M3

- **Diff đặc tả (B→T):** `not_required`, dừng ở bước 3.
  - Bước 1 không khớp: đây không phải làn lưu trữ.
  - Bước 2 không khớp: diff không chạm đường dẫn nào trong danh sách, và `*.md`, `*.json` không phải tệp mã cần xét từ khoá.
  - Bước 3 khớp: cả 3 tệp nằm trong `ops/specs/**` và không phải `*.py`, `*.ps1`, `*.sh`, `*.cmd`, `*.bat`.
- **Packet mã tương lai:** `required`, dừng ở bước 2.
  - Bước 1 không khớp.
  - Bước 2 khớp vì diff chạm `.claude/dev/**`.
  - Đặc tả khai đúng kết quả này. Miễn `K6` chỉ có hiệu lực khi lời miễn đã được ghi và đọc lại, neo đúng SHA. Reviewer không hạ mức.

## 6. Tổng kết mức độ mở

P0: 0 · P1: 0 · P2: 0 · P3: 1 (F5). Không còn P0, P1 hay P2 mở, nên đặc tả được approve.

KET_LUAN: approve
