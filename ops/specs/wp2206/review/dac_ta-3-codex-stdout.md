# REVIEW ĐẶC TẢ wp2206 r3 — Lượt 3

**Đề nghị không đóng băng đặc tả.** Còn 3 finding thuộc 3 lớp mở, gồm 1 P1, 1 P2 và 1 P3. Cả ba lớp đều đã xuất hiện lần thứ năm, chạm điều kiện dừng cứng của ADR-0069 Q4.

M1 cho kết luận đúng trên các đồ thị đã đo trong phạm vi bảo đảm r3. Tuy nhiên, điều kiện nghiệm thu (g) không thể đạt với bộ chấm hiện hành.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đối chiếu r2 tại `4942a17338c8345e44617692051db1a4a27853a0` với r3, đọc hai báo cáo trước và chạy lại các phản chứng trên bản sao tạm của base.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F26 | **ĐÃ VÁ THẬT** trong phạm vi r3 | Trên cùng fixture A13, giữ `GIT_CONFIG_GLOBAL=/dev/null` đưa kết quả từ rc 0 trên r2 về rc 12 trên r3. A18 cũng vậy. `GIT_DIR`, `GIT_COMMON_DIR`, `GIT_NAMESPACE` đều giữ được tip thật. Phản chứng cấu hình tường minh vẫn tồn tại và thuộc #2197. |
| F29 | **VÁ SINH LỖI MỚI** | Cô lập trước `_k2g_chay` cho 24/24 lượt mới đạt trong cả ba môi trường thử. Tuy nhiên, điều kiện (g) mới đòi chuỗi mà `main()` không thể in. |
| F31 | **ĐÃ VÁ THẬT** | `k2_canh.py` rc 0, 30/30. `bo_kiem_graft` chỉ đổi `e1`, `bo_kiem_bien` đổi `e4/e5`, `e2` là `chan`. Mục 2 đã khớp. |
| F32 | **ĐÃ VÁ THẬT** | A18(i)/(ii) đều rc 12 đúng `phai2`. Giữ riêng `GIT_DIR` làm mất kết luận K2 ở lượt (ii). Khi bare thay thế có cùng PR head, toàn lệnh trả rc 0 dưới đột biến. |
| F33 | **VÁ HỜ** | A19 bắt được `chi_giu_chi_so_0`, nhưng do Git không phân tích được cấu hình ngay tại phép kiểm kho nông. Biến thể chỉ giữ chỉ số một chữ số vẫn qua 19/19 ca. |
| F34 | **ĐÃ VÁ THẬT** | Phân tích YAML và trích độc lập ID mục 5 cho đúng 22 ID duy nhất ở mỗi bên. Hiệu hai chiều rỗng, có A18 và A19. |
| F35 | **ĐÃ VÁ THẬT** | A9(ii) có `.git` tại `sub` là `False`, tại `--show-toplevel` là `True`, count 1. A10(ii) bật/tắt replace cùng cây `979bf199ab3e`, count tương ứng 1/2. Điều kiện dựng mới phân biệt đúng. |

Với F26, phần cấu hình Git chuyển sang #2197 vẫn **chưa được khắc phục**. Tôi chỉ ghi nhận thay đổi thực sự đã đo trong phạm vi r3 và giữ giới hạn này trong verdict.

## FINDINGS

### F29 — P1 — `doi-chung-va-do-phu-r1`

**Điều kiện nghiệm thu (g) không thể đạt với bộ chấm hiện hành.**

**Vị trí** — `ops/specs/wp2206.md:197–202,280–284`, `.claude/dev/packet_loop_test.py:9381–9402,16358–16360`.

Chạy đúng lệnh mới của r3 trên mô phỏng M1 đã đăng ký đủ ca và đột biến.

```bash
env GIT_NAMESPACE=previous GIT_SHALLOW_FILE=/dev/null \
  python3 "$DO/tt_manh.py" k2g2206_ < /dev/null > tt_bien.log 2>&1
```

Kết quả thực đo, rc 0.

```text
nền: 18/18 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=18 dot_bien=25 luot=25
```

Đặc tả đòi `TỔNG: 0 lỗi`. Mã base in như sau.

```python
print("\nTỔNG: "+("ĐẠT" if not rc and not missing else str(max(1,failures))+" lỗi"))
```

| Phép kiểm | rc |
|---|---:|
| `grep -Fx 'TỔNG: 0 lỗi' tt_bien.log` | 1 |
| `grep -Fx 'TỔNG: ĐẠT' tt_bien.log` | 0 |

Nhánh thành công in `ĐẠT`. Nhánh thất bại in ít nhất một lỗi. Vì vậy không có kết quả chạy hợp lệ nào thỏa (g) nguyên văn.

**Biểu hiện thứ hai cùng lớp.** Thời điểm cô lập ở dòng 197–202 vẫn cho phép cách hiểu xóa biến ngay khi vào `doi`. `_c1106` đã chạy `git init`, `remote add` và tạo ba commit trước lần gọi `doi` đầu tiên.

Tôi đặt `GIT_INDEX_FILE` trỏ tới tệp trong thư mục tạm chưa tồn tại.

| Thời điểm cô lập | A1 |
|---|---|
| Khi vào `doi` | `git add -A` rc 128 trước callback |
| Trước `_k2g_chay` | rc 0, đúng chuỗi đạt |

**Đề xuất cho packet kế nhiệm.** Sửa điều kiện (g) thành `TỔNG: ĐẠT`, đòi thêm rc 0 và dòng `TT_MANH` đúng số lượt. Quy định xóa đủ 13 biến trước khi gọi `_k2g_chay`, khôi phục trong `finally`. Thử thêm biến chọn index để phân biệt hai thời điểm cô lập. Giữ nguyên bộ chấm chung.

### F33 — P2 — `neo-va-ngu-nghia-dot-bien`

**A19 đổi màu sai nguyên nhân và chưa kiểm được hợp đồng giữ mọi chỉ số.**

**Vị trí** — `ops/specs/wp2206.md:142–148,183–184,219–223,269`.

Đột biến được chỉ định thay `[0-9]+` bằng `0`. Nó giữ `GIT_CONFIG_COUNT=3`, nhưng loại các khóa và giá trị ở chỉ số 1, 2.

Git 2.43.0 trả ngay tại `rev-parse --is-shallow-repository`:

```text
error: missing config key GIT_CONFIG_KEY_1
fatal: unable to parse command-line config
```

Mã thoát Git là 128. K2 trả rc 12 với thông điệp `KHÔNG ĐO ĐƯỢC: kho nông không kiểm được phiên bản workflow`. Chưa tới `ls-remote` như dòng 222–223 mô tả.

Tôi chạy lại A19 bằng ba cấu hình, luôn giữ tổng cộng ba cặp.

| Vị trí cặp URL quyết định | M1 | `chi_giu_chi_so_0` | Chỉ giữ cặp 0 và điều chỉnh COUNT thành 1 |
|---|---|---|---|
| 0 | 0 | 12, kho nông | 0 |
| 1 | 0 | 12, kho nông | 12, lỗi đọc tip |
| 2 | 0 | 12, kho nông | 12, lỗi đọc tip |

Đột biến hiện tại vẫn chết ngay cả khi cặp URL quyết định được giữ nguyên.

**Phản chứng bổ sung.** Thay riêng `[0-9]+` thành `[0-9]` trong môi trường M1 mô phỏng.

| Phép đo | M1 | Biến thể |
|---|---:|---:|
| 19 ca A1–A19 | 19/19 | 19/19 |
| A19 thông thường | 0 | 0 |
| A19 với 11 cặp và URL ở chỉ số 10 | 0 | 12 |

Đây là sai khác về việc giữ biến mà bảng vế cam kết đo. Các khóa cấu hình dùng trong phép thử đều phục vụ fixture cục bộ.

**Đề xuất cho packet kế nhiệm.** Cho đột biến giữ cặp 0 đồng thời điều chỉnh COUNT tương ứng, rồi kiểm hai chiều với URL ở vị trí 0 và vị trí sau 0. Thêm lượt có chỉ số hai chữ số cùng đột biến tương ứng. Giữ đường dẫn cục bộ không tồn tại làm đối chứng để lỗi vận chuyển không phụ thuộc SSH.

### F36 — P3 — `moc-do-va-bo-dem`

**Mục 8 khai sai độ phủ thực tế của các ca và đột biến.**

**Vị trí** — `ops/specs/wp2206.md:176–195,360–368`, `ops/specs/wp2206/do/ky_vong_ke.txt:78–98`.

Tôi bỏ riêng `sach=True` tại từng lời gọi mà mục 8 khai chưa có ca bắt, rồi chạy toàn bộ A1–A19.

| Lời gọi bị bỏ `sach=True` | Ca đạt | Ca phát hiện |
|---|---:|---|
| `cat-file` | 19/19 | Không |
| `merge-base --is-ancestor` | 18/19 | **A11** |
| `ls-tree` tại tip | 19/19 | Không |

Trên fixture A11, `merge-base --is-ancestor B M` trả rc 0 khi sạch và rc 1 khi thừa kế `GIT_SHALLOW_FILE` chứa M. K2 chuyển sang thông điệp `base.sha ... không là tổ tiên master`, làm mất `phai2` của A11.

Như vậy, dòng 361–363 khai sai đối với `merge-base`.

Dòng 366–367 còn ghi có đột biến riêng cho `GIT_NAMESPACE` và `GIT_SHALLOW_FILE`. Đối chiếu trọn bảng 14 vế và 26 đột biến mới cho thấy:

- `giu_git_dir` giữ riêng `GIT_DIR`.
- `uu_tien_graft_thua_ke` kiểm riêng việc ưu tiên graft thừa kế.
- `giu_bien_git` giữ mọi biến Git.
- `bo_sach_ls_remote` và `bo_sach_nong` bỏ môi trường sạch tại từng lời gọi.

Không có đột biến chỉ giữ riêng `GIT_NAMESPACE` hoặc chỉ giữ riêng `GIT_SHALLOW_FILE`. Hai biến này có ca sử dụng, nhưng chưa có đột biến lọc riêng như lời khai.

**Đề xuất cho packet kế nhiệm.** Sửa mục 8 theo kết quả quét từng lời gọi và từng tên biến. Tách rõ ba trạng thái có ca phát hiện, có đột biến riêng và chưa đo. Kiểm lại từng dòng với bảng đăng ký để tránh lời khai độ phủ trôi khi thêm ca.

## BẢNG LỚP

Đã tự đếm 14 bản ghi `verdict_lop` trước lượt này. Mỗi lớp chỉ tính một lần trong một lượt. Áp dụng ADR-0069 Q3 tại từng lần chuyển packet.

Các nguồn lịch sử lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, hồ sơ wp2206 tại `8f06fd5`, `241e7e1` và ứng viên `222909a`.

| class_slug | wp2182 | wp2191 | wp2196 | wp2200 | Vào wp2206 | L1 | L2 | L3 | Mở |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 2 | 3 | 4 | **5** | F33 · P2 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 2 | 3 | 4 | **5** | F36 · P3 |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | 2 | 2 | — |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 2 | 3 | 4 | **5** | F29 · P1 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | 2 | 2 | — |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 2 | 3 | 4 | 4 | Giới hạn #2197 |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | — |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 0 | 1 | 2 | 2 | — |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | — |

Mục 7 khai đúng tám lớp kế thừa. Hội tụ của wp2200 là 3/6 rồi 2/3, khớp đặc tả.

### Phép kiểm đóng lớp

| Lớp | Cách xử lý chung và phép kiểm |
|---|---|
| `doi-chung-va-do-phu-r1` | Cô lập môi trường trước khi dựng kho, đo lại (g) bằng đúng chuỗi của bộ chấm và kiểm hoàn nguyên |
| `neo-va-ngu-nghia-dot-bien` | Dùng cấu hình hợp lệ ở cả hai phía của phép đo, phân biệt vị trí 0, sau 0 và chỉ số hai chữ số |
| `moc-do-va-bo-dem` | So từng lời khai với ca thực sự phát hiện và từng đột biến đã đăng ký |
| `k2-nguon-goc-nhanh-dich` | Kiểm tip với biến chọn kho, namespace, graft, replace và shallow trong phạm vi r3. Nợ cấu hình giữ riêng ở #2197 |
| `muc-tieu-va-pham-vi` | So tập ID YAML với toàn bộ ID nghiệm thu theo cả hai chiều |

**Hội tụ lượt 2 → 3 theo trạng thái verdict là 2/5 = 40%.** Nếu loại phần thu hẹp phạm vi F26 khỏi số lớp được xác minh khắc phục trọn vẹn theo §8.3, tỷ lệ chỉ còn 1/5 = 20%. Cả hai cách đều dưới 50%. Chuyển tiếp trước là 0/5.

**DỪNG CỨNG theo ADR-0069 Q4.** Ba lớp đã lên lần thứ năm và hai chuyển tiếp liên tiếp đều dưới 50%. Theo Q3 mục 2, wp2206 phải dừng và tách phần còn lại sang packet kế nhiệm. Không mở thêm lượt review hoặc r4 để tiếp tục vòng vá này.

## TỰ ĐO

### 1. Định danh và preflight

| Trường | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2206-spec-r1` |
| `reviewed_sha` | `222909aae1605515160902b543f563a09e37b87c` |
| Tree | `e705f89458f4d69b103090e42bfcfd16ffadca25` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| Blob đặc tả | `cbf03ebcc6a82d7c0b7ab8592c17bdef69633ec0` |
| SHA-256 đặc tả | `791f1ab85ca2e9168a322e5ebe1a920aaf3f3f6b32f269b0eb186a6bbf98f4ff` |
| Revision | 3, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Session | `01a2ca60-5916-7423-bb00-f6f8baa8fbf9` |
| Run | `92906ba8` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm băm trước khi đọc. Blob tại HEAD và tệp tại chỗ khớp nhau.

Write set dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`. Diff trên hai tệp này cùng `packet_loop_test_manh.py` từ base tới HEAD rỗng, rc 0.

Đã chạy cả hai phép đối chiếu được giao.

```bash
git diff refs/remotes/origin/ops/wp2200-spec-r1:ops/specs/wp2200.md HEAD:ops/specs/wp2206.md
git diff 4942a17 HEAD -- ops/specs/wp2206.md ops/specs/wp2206/do
```

### 2. Nền và ba tệp kỳ vọng

Trên clone sạch, detached tại base:

```bash
python3 "$DO/tt_manh.py" k2g2156_ < /dev/null > tt.log 2>&1
```

Kết quả rc 1, nền 22/22, bỏ qua 0, 34 đột biến, 34 lượt.

Hai lỗi đúng tên `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

| Phép đo | rc | Thừa | Thiếu | Tổng lệch |
|---|---:|---:|---:|---:|
| Diff bản kê | 1 | 4 | 70 | 74 |
| Diff dòng đỏ | 0 | 0 | 0 | 0 |
| Diff danh sách `ok` | 1 | 2 | 26 | 28 |

Chạy `dung_ky_vong.py` trên log tự đo cho rc 0. So bằng `cmp` cả ba tệp đều rc 0.

| Thành phần | Số lượng xác minh |
|---|---:|
| `KE_CA` | 40 = 22 + 18 |
| `KE_DOT_BIEN` | 58 = 32 + 26 |
| `KE_DOI_CHUNG` | 58, mỗi dòng đúng ba ID |
| `KE_DOI_CHUNG_VANG` | 0 |
| `ky_vong_do.txt` | 2 |
| `ky_vong_ok.txt` | 56 = 30 + 26 |

### 3. Mô phỏng M1 qua `_k2g_chay`

Tôi dựng M1 trong bản sao riêng của base, giữ `_k2g_chay`, `_legacy_main` và `packet_loop_test_manh.chay` hiện hành.

Mô phỏng đầu tiên gặp lỗi dựng A5 khi đổi mode trong index rồi chuyển nhánh. Tôi đồng bộ mode tệp trong bản sao mới và chạy lại toàn bộ lượt tập trung. Kết quả dưới đây lấy từ lần dựng đã sửa.

Ký hiệu:

- `W` là rc 12, có `K2 CI` và `tệp workflow đã đổi trên master`.
- `S` là rc 12, thông điệp kho nông.
- `L` là rc 12, không đọc được tip remote.
- `K0` là rc 12, K0 còn chặn, mất kết luận K2.
- `0` là rc 0, đúng chuỗi đạt và không có `K2 CI`.

| Ca | M1 | Đột biến | Kết quả dưới đột biến |
|---|---|---|---|
| A1 | 0 | `bo_ancestry` | W |
| A2 | W | `chi_hai_dau` | 0 |
| A3 | W | `bo_commit_gop` | 0 |
| A4 | 0 | `bo_ancestry` | W |
| A5 | W | `chi_blob` | 0 |
| A6 | W | `tha_vang` | 0 |
| A7 | W | `quay_lai_lenh_gop` | 0 |
| A8 | 0 | `chi_P` | W |
| A9 | W/W/W | `bo_graft_file` | 0/0/W |
| A9 | W/W/W | `uu_tien_graft_thua_ke` | W/W/0 |
| A9 | W/W/W | `bo_sach` | 0/0/0 |
| A10 | W/W | `bo_no_replace`, `bo_sach` | 0/0 |
| A10 | W/W | `bo_sach_ban` | 0/W |
| A10 | W/W | `bo_sach_p`, `bo_sach_q` | W/0 |
| A11 | W | `giu_bien_git`, `bo_sach_nong`, `bo_sach` | S |
| A12 | 12, vắng tại B | `bo_kiem_goc` | W |
| A13 | W | `bo_full_tree` | 0 |
| A14 | 0/0 | `so_voi_h` | W/W |
| A14 | 0/0 | `goc_khong_sach` | 0/W |
| A15 | W/W | `so_voi_h` | 0/0 |
| A15 | W/W | `goc_khong_sach` | W/0 |
| A16 | 0 | `bo_full_tree_tip` | 12, tip sai kiểu |
| A17 | W | `bo_cau_chan` | 0 |
| A18 | W/W | `bo_sach_ls_remote`, `giu_bien_git`, `bo_sach` | K0/K0 |
| A18 | W/W | `giu_git_dir` | W/K0 |
| A19 | 0 | `bo_giu_van_chuyen` | L |
| A19 | 0 | `chi_giu_chi_so_0` | S |

Đủ 25 lượt fixture của 19 ca, 26 đột biến mới và 33/33 quan hệ đột biến–ca đích đổi màu. A19 có sai khác nguyên nhân đã ghi ở F33.

### 4. Điều kiện nghiệm thu và R1

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2206_ < /dev/null > tt.log 2>&1
```

| Điều kiện | Kết quả | Trạng thái |
|---|---|---|
| (a) Diff kê | rc 0, rỗng | `passed` |
| (b) Diff đỏ | rc 0, rỗng | `passed` |
| (c) Diff `ok` | rc 0, rỗng | `passed` |
| (d) Nền | 40/40, bỏ qua 0 | `passed` |
| (e) Tổng lỗi | 2 | `passed` |
| (f) `rc / ca / dot_bien / luot` | 1/40/58/58 | `passed` |
| (g) Môi trường thừa kế | rc 0, 18/18, 25/25, chuỗi tổng không khớp | **`failed`** |

R1 khớp 22 ca cũ, 30 đột biến cũ `ok`, đủ bốn mỏ neo đã đổi và hai dòng đỏ nguyên văn.

SHA-256 log mô phỏng đầy đủ `c55f29447834c689dd5ef8a5eab50b8819d95a9dfaae957f72a861eb713aa570`.

SHA-256 log điều kiện (g) `b00cb1215c2890137b933205058f3ed0a81b04609564d5840485d8b7a0693edb`.

### 5. Môi trường dựng sẵn và phản chứng độc lập

`bash "$DO/moi_truong_sach.sh" <tmp>` ban đầu rc 128 do dịch vụ ký commit mặc định bị sandbox chặn. Chạy lại với cấu hình Git thử nghiệm cô lập cho rc 0, tái hiện đủ chín cơ chế.

| Cơ chế | Thừa kế | Dựng sẵn |
|---|---|---|
| Graft tại gốc | 1 | 2 |
| Graft tại worktree/sub | 1 | 2 |
| Graft ngoài kho | 1 | 2 |
| Replace cha của M | 1 | 2 |
| `core.useReplaceRefs=true` | — | 2 |
| Replace cây B | `9a7af0a7e694` | `4b825dc642cb`, cây thật |
| Shallow thừa kế | `true`, 1 | `false`, 2 |
| Namespace | B | M |
| `GIT_DIR` | B | M |

**Phản chứng độc lập thứ nhất.** Trên A13, dùng `GIT_CONFIG_PARAMETERS` với quy tắc đổi URL sang bare có tip B. M1 đọc `828b3d09c5ec` thay `6af7a74c2f7c`, giao từ 2 xuống 0, toàn lệnh từ rc 12 xuống 0. Bỏ cấu hình trả lại rc 12. Đây là nợ #2197, không tính thành finding.

**Phản chứng độc lập thứ hai.** Biến thể giữ chỉ số một chữ số qua đủ 19 ca, nhưng hỏng với chỉ số 10. Chi tiết ở F33.

**Phản chứng bổ sung.** Biến thể giữ riêng `GIT_COMMON_DIR` qua 19/19 ca, nhưng chuyển từ rc 12 về rc 0 khi có bản sao trỏ bare tại B. Giới hạn này đã được khai ở mục 8 nên không tính thành finding mới.

Trên M1 đúng, tôi không tái hiện được trường hợp biến ngoài danh sách cho phép hoặc graft/replace làm K2 cho qua sai trong các fixture đã đo. Tệp shallow thực làm K2 từ chối đo đúng dự kiến.

### 6. Các phép kiểm khác

| Phép đo | Kết quả |
|---|---|
| `k2_giao.py`, bốn cấu hình | rc 0 cả bốn, giao lệch 0/2.250, lệnh gộp lệch 446 |
| `k2_canh.py` | rc 0, 30/30, 16 đột biến đổi màu |
| `k2_lich_su.py . 150` | rc 0, nền chặn 50, luật chặn 17, tip khác B ở 17, lệch 33 |
| A9–A11, thừa kế ba biến graft/replace | rc 0, 3/3 ca, 7/7 đột biến, khôi phục đủ biến |
| R3, mô phỏng `lenh_gom` | Đủ 16 mảnh rc 0 và `GOM: ĐẠT`. Thiếu A19 rc 1. `bo_qua/skipped` rc 0 và `GOM: KHÔNG ĐO` |
| `_rev_list_loi` | Hai ca `cong_c_k1_git_loi`, `cong_c_d3_git_loi` vẫn đạt trong mô phỏng |
| ADR-0053 và ADR-0055 | Cả hai OID có tệp tại commit land rc 0, vắng tại parent rc 128, có trên first-parent của ref được cấp |
| Ruff nền `--no-cache --select F` | rc 1, F841=3, F401=8, F541=2, F811=3, khớp số khai |
| `git diff --check HEAD^ HEAD` | rc 0 |
| `git diff --check origin/master HEAD` | rc 2, khoảng trắng cuối dòng ở báo cáo lịch sử `dac_ta-1-codex-stdout.md:273` |

Diff riêng r2 → r3 trên đặc tả và thư mục `do/` đạt `git diff --check`, rc 0.

### 7. Windows và giới hạn bằng chứng

**Windows `required` theo ADR-0060 M3 bước 2.**

Bước 1 không khớp làn lưu trữ M8. Bước 2 khớp vì diff có `moi_truong_sach.sh` và mã Python chứa các từ khóa thuộc M3. Dừng tại bước 2. Write set thi công dự kiến cũng chạm `.claude/dev/**`.

Classifier `_phan_loai_windows` trả `required`. `_cham_m9` trả `True`. Không yêu cầu chạy hai phép đo này trong review đặc tả.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, đếm kế thừa, phép giao, ba tệp kỳ vọng, M1 trên 25 lượt, sáu điều kiện (a)–(f), R1 mô phỏng, đối chứng R3 cục bộ |
| `failed` | F29, F33, F36, Ruff nền, hai đột biến đỏ đã khai, `diff --check` toàn nhánh |
| `skipped` | 0 ca trong các lượt tập trung |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, R2 và Ruff trên mã thi công |
| `not_measured` | `ls_remote_github.py` với xác thực thật, GitHub facts động, model/effort phục vụ từ receipt hoàn tất |

Không đăng GitHub, không sửa checkout. Đã dọn các clone và fixture tạm. `/tmp/.git` là mount `tmpfs` chỉ đọc có sẵn từ đầu, vẫn rỗng.

Snapshot đầu cuối khớp HEAD, tree, băm index và băm tập hiện vật wp2206. Diff, staged diff đều rc 0. Không có delta tracked, untracked hoặc ignored quan sát được ở hai mốc.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2206-d3/dac_ta-3.json`.

SHA-256 `325c01df8c469397ef5f0cbe08635d4640faacd5233e94552ad489c4f0abe328`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2206-d3/dac_ta-3.json --truoc ops/specs/wp2206/review/verdict_lop/dac_ta-2.json
kiem-verdict HỢP LỆ: wp2206 dac_ta-3 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
