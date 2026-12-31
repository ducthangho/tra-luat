# REVIEW ĐẶC TẢ wp2210 r2 — Lượt 2

**Đề nghị chưa đóng băng đặc tả.** Còn 3 finding thuộc 3 lớp, gồm 1 P2 và 2 P3. M1 mô phỏng cho kết luận đúng trên toàn bộ đồ thị đã đo trong phạm vi bảo đảm. Tiêu chí (h) mới vẫn có thể nhận bằng chứng không hợp lệ.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đối chiếu r1 tại `a211138cbe8798d223e04527c284a510293b7487` với r2 tại `81a7a1287e7c63a34cfb28f42f30af3a91895207`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F37 | **ĐÃ VÁ THẬT** | A13(ii) phân biệt được M1 với `danh_sach_cu` và `bo_sach_tip`. Cả hai đột biến chết vì mất đúng chuỗi `phai2`. A13(i) vẫn bắt `bo_full_tree`. |
| F38 | **VÁ SINH LỖI MỚI** | A20 đã chạy độc lập. (h) trả rc 0 với COUNT=1, rc 1 với COUNT=0. Tuy nhiên, script mới vẫn trả rc 0 khi A19 bị bỏ qua, CLI sập hoặc thiếu kết quả. |

### Phản chứng F37

Chạy lại trên fixture A13 bằng `_k2g_chay` hiện hành.

| Biến thừa kế | `ls-remote` rc | `ls-tree` rc | M1 | `danh_sach_cu` |
|---|---:|---:|---|---|
| Không đặt | 0 | 0 | W | W |
| `GIT_ICASE_PATHSPECS=1` | 0 | 128 | W | T |
| `GIT_GLOB_PATHSPECS=1` | 0 | 128 | W | T |
| `GIT_PROTOCOL_FROM_USER=0` | 128 | 0 | W | L |
| `GIT_CEILING_DIRECTORIES` trỏ gốc worktree | 128 | 128 | W | S |

W là rc 12 với đúng `tệp workflow đã đổi trên master`. T, L, S lần lượt là lỗi kiểu tệp tại tip, lỗi đọc tip và lỗi kiểm kho nông.

Việc xác nhận ba cây B, H, M của A13 vẫn thực hiện được sau khi đặt biến bằng `ls-tree -rz --full-tree` không truyền pathspec, rồi đối chiếu tên đường dẫn.

### Phản chứng F38

| Vị trí URL quyết định | M1 | COUNT=1 | COUNT=0 |
|---|---:|---:|---:|
| A19(i), chỉ số 2 | 0 | 12 | 12 |
| A19(ii), chỉ số 10 | 0 | 12 | 12 |
| A20, chỉ số 0 | 0 | 0 | 12 |

Các rc 12 trong bảng đều xuất phát từ lỗi đọc tip remote.

Kết quả thực tế của (h) với đột biến đúng:

```text
nen: k2g2210_giu_van_chuyen_chi_so_0=đạt k2g2210_giu_van_chuyen=đạt
dot_bien: k2g2210_giu_van_chuyen_chi_so_0=đạt k2g2210_giu_van_chuyen=đỏ
DOI_CHUNG: rc=0 nen=d dot_bien=s
```

Biến thể COUNT=0 cho `DOI_CHUNG: rc=1 nen=d dot_bien=x`. Biểu hiện cũ đã được xử lý. Lỗi mới nằm trong cách script xác nhận ca đích đỏ.

### Đối chiếu ba finding còn mở của wp2206 r3

| Finding | Biểu hiện cũ | Bằng chứng tự đo trên r2 |
|---|---|---|
| F29 | **ĐÃ VÁ THẬT** | (g) rc 0, 19/19, 31/31 lượt, `TỔNG: ĐẠT`. Xóa biến khi vào `doi` khiến `git add -A` rc 128. Xóa trước `_k2g_chay` cho A1 rc 0 và hoàn nguyên môi trường. |
| F33 | **ĐÃ VÁ THẬT** | Biến thể cũ giữ COUNT sai gây lỗi kho nông. Hai đột biến mới giữ cấu hình hợp lệ và chết tại `ls-remote`. A19(ii) phân biệt chỉ số nhiều chữ số. |
| F36 | **ĐÃ VÁ THẬT** | Bỏ sạch riêng tại `cat-file`, `merge-base`, `ls-tree` tip cho lần lượt 20/20, 19/20, 19/20 ca đạt. A11 bắt `merge-base`, A13 bắt `ls-tree` tip. Hai đột biến giữ riêng namespace và shallow đều có hiệu lực. |

F39 dưới đây là biểu hiện mới của lớp đếm và tham chiếu.

## FINDINGS

### F38 — P2 — `doi-chung-va-do-phu-r1`

**Tiêu chí (h) chấp nhận A19 chưa có bằng chứng giết đột biến hợp lệ.**

**Vị trí** — `ops/specs/wp2210.md:235–237,307–309`, `ops/specs/wp2210/do/doi_chung.py:24–34`, `.claude/dev/packet_loop_test.py:5593–5595,9308–9340,12890–12918`.

Script chuyển mọi kết quả thành Boolean bằng phép kiểm:

```python
dat = {t: ket.get(t, "VẮNG") is None for t in (doi_chung, dich)}
```

Sau đó, `not m[dich]` được dùng làm bằng chứng ca đích đỏ. Phép chuyển này làm mất phân biệt giữa `GIET`, `BO_QUA`, `TIN_DUNG_GIA` và thiếu ID.

Tôi chạy phản chứng có kiểm soát trên bản sao mô phỏng, giữ A20 đạt ở cả hai lượt.

| Kết quả A19 dưới đột biến | Bộ phân loại gốc | `doi_chung.py` rc | Kết luận |
|---|---|---:|---|
| Lỗi đọc tip đúng thiết kế | `GIET` | 0 | Đúng |
| Ca ném `BoQua` có nguyên nhân `OSError` | `BO_QUA` | **0** | Đạt sai |
| CLI sập có traceback riêng khi URL ở chỉ số 2 | `TIN_DUNG_GIA` | **0** | Đạt sai |
| Mô phỏng thiếu khóa A19 trong kết quả | Vắng | **0** | Đạt sai |
| COUNT=0 làm cả A20 và A19 đỏ | A20 chết | 1 | Đúng |

Cả ba phản chứng đạt sai đều in:

```text
DOI_CHUNG: rc=0 nen=d dot_bien=s
```

Đây là lỗi của script mới đọc kết quả. Bộ chấm gốc đã nhận diện đúng `BO_QUA` và `TIN_DUNG_GIA`. Phản chứng này không yêu cầu sửa phần phân loại ngoại lệ thông thường thuộc nợ #2201.

**Đề xuất.** Sửa riêng `doi_chung.py`, yêu cầu đủ hai ID và dùng `T._phan_loai_giet` hiện có. Lượt nền phải có hai `SONG`. Lượt đột biến phải có A20 `SONG`, A19 `GIET`. Kiểm sự hiện diện của ID trước khi phân loại, vì truyền chuỗi `"VẮNG"` vào `_phan_loai_giet` cũng có thể được phân loại `GIET`.

Tôi đã thử hướng sửa trên bản sao riêng.

| Phản chứng | Script r2 | Bản thử |
|---|---:|---:|
| Đột biến đúng | 0 | 0 |
| COUNT=0 | 1 | 1 |
| `BO_QUA` | 0 | 1 |
| `TIN_DUNG_GIA` | 0 | 1 |
| Thiếu ID | 0 | 1 |

Nên bổ sung các kết quả âm này vào log tự kiểm. Giữ nguyên `_k2g_chay`, `chay_suite` và bộ chấm chung.

### F39 — P3 — `moc-do-va-bo-dem`

**Một số lời khai chưa được cập nhật đồng bộ sau khi tách A20 và bổ sung A13(ii).**

**Vị trí** — `ops/specs/wp2210.md:189,230–237,328,375–386,401–405`.

Quét toàn bộ bảng vế, bảng nghiệm thu, các tham chiếu A19/A20, khai báo độ phủ và danh mục hiện vật cho bốn biểu hiện.

| Vị trí | Lời khai r2 | Kết quả tự đo |
|---|---|---|
| Dòng 189 | `chi_giu_mot_chu_so` dùng A19(iii) | A19 chỉ còn hai lượt. Chỉ số 10 nằm ở lượt (ii). |
| Dòng 328 | R3 gồm 40 ca K2 | Bộ đăng ký và phân hoạch chứa đủ **41** ID `k2g2156_` và `k2g2210_`. |
| Dòng 375–378 | Mọi tên `GIT_*` khác chỉ được bắt gộp qua `giu_bien_git` | Giữ riêng `GIT_ICASE_PATHSPECS` làm A13(ii) đổi màu. Đích đăng ký của `giu_bien_git` chỉ gồm A11 và A18. |
| Dòng 403–404 | Các tệp trong `$DO` chép từ wp2206, chỉ dựng lại bộ kỳ vọng | `doi_chung.py` và `doi_chung_tu_kiem.log` là hai tệp mới, vắng tại `d45294a`. |

**Bằng chứng R3.** Tôi dựng lại phân hoạch bằng `ca_dang_ky`, `chia` và `lenh_gom` trên bản sao đã đăng ký đủ ca.

```text
registered groups 41 41
shards [0, 0, 3, 3, 3, 3, 4, 3, 3, 3, 3, 3, 3, 3, 2, 2]
GOM: ĐẠT · 16 mảnh
```

Bỏ A20 khỏi hiện vật mảnh 6:

```text
GOM: ĐỎ - mảnh 6/16 lệch tập ca (141/142): thiếu ['k2g2210_giu_van_chuyen_chi_so_0']
GOM: 1 lỗi
```

Rc lần lượt 0 và 1.

**Đề xuất.** Sửa tham chiếu thành A19(ii), sửa số ca R3 thành 41 hoặc dẫn trực tiếp tập ID đã đăng ký, tách `GIT_ICASE_PATHSPECS` khỏi nhóm chưa đo và ghi riêng nguồn của hai tệp mới. Giữ nguyên mô tả lịch sử A19 ba lượt của r1 tại bảng mục 7. Đối chiếu lại cả số lượng lẫn tập tên để tránh sửa đúng tổng nhưng mất một ca.

### F40 — P3 — `don-thu-muc-tam`

**Script đối chứng để lại hai bản sao và các kho Git fixture sau mỗi lần chạy.**

**Vị trí** — `ops/specs/wp2210/do/doi_chung.py:24–32`.

`luot()` gọi `tempfile.mkdtemp()` hai lần qua hai lượt nền và đột biến. Không có đường dọn sau khi đọc kết quả, kể cả đường thành công.

Tôi đặt `TMPDIR` trỏ tới thư mục mới, gọi đúng (h) rồi đếm hiện vật còn lại.

| Phép đo | Script r2 | Bản thử dùng `TemporaryDirectory` |
|---|---:|---:|
| Thư mục `dc2210-*` còn lại | 2 | 0 |
| Thư mục `.git` còn lại | 5 | 0 |
| Rc đối chứng chuẩn | 0 | 0 |

**Đề xuất.** Dùng `with tempfile.TemporaryDirectory(...)` trong `luot()` và đọc xong kết quả trước khi ra khỏi khối. Thử cả đường thành công, đường lỗi và đường thiếu kết quả. Khi chạy Windows cần tránh giữ handle mở tới tệp trong fixture lúc dọn.

## BẢNG LỚP

Tự đếm lại 15 bản ghi tiền nhiệm và bản ghi lượt 1 của wp2210. Áp ADR-0069 Q3 tại từng lần chuyển packet, mỗi slug xuất hiện tối đa một lần trong một lượt.

| `class_slug` | wp2182 | wp2191 | wp2196 | wp2200 | wp2206 | Vào wp2210 | L1 | L2 | Trạng thái |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 5 | 2 | 3 | 3 | F37 đóng |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 5 | 2 | 3 | **4** | F38 · P2 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 5 | 2 | 2 | **3** | F39 · P3 |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 4 | 2 | 2 | 2 | Giới hạn #2197 |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | 2 | 2 | — |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | 2 | 2 | Nợ #2201 |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | — |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 2 | 2 | 2 | 2 | — |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | — |
| `don-thu-muc-tam` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **1** | F40 · P3 |

Hai lớp `mien-sai-moc-va-neo`, `tham-quyen-cong-merge` từng xuất hiện một lần ở wp2182, không kế thừa.

Nguồn lịch sử lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`, `afddae0`.

Mục 7 khai đúng chín lớp kế thừa. Hội tụ wp2206 theo bản ghi là 0/5 rồi 2/5.

### Phép kiểm đóng lớp

| Lớp | Finding | Phép kiểm |
|---|---|---|
| `neo-va-ngu-nghia-dot-bien` | F37 | A13(i), A13(ii), `bo_full_tree`, `danh_sach_cu`, `bo_sach_tip` |
| `doi-chung-va-do-phu-r1` | F38 | Đối chứng COUNT=1/0 và từ chối `BO_QUA`, `TIN_DUNG_GIA`, thiếu ID |
| `moc-do-va-bo-dem` | F39 | So từng lượt, tập ID, đích đột biến và nguồn tệp với hiện vật |
| `don-thu-muc-tam` | F40 | `TMPDIR` riêng, đếm thư mục sau cả đường thành công và thất bại |

**Hội tụ lượt 1 → 2 là 1/2 = 50%.** Lớp F39 tái xuất hiện từ lịch sử kế thừa. Lớp F40 mới xuất hiện.

**Tổng cộng 3 finding, 3 lớp mở, 0 P0, 0 P1, 1 P2, 2 P3.**

Theo ADR-0069 Q4, phiên điều phối cần xét lại cách làm và ghi mục sổ mới cho lượt này.

```text
lop=doi-chung-va-do-phu-r1 loai=dac_ta luot=2
lop=moc-do-va-bo-dem loai=dac_ta luot=2
```

Chưa chạm dừng cứng. Lớp F38 sẽ chạm lần thứ năm nếu tiếp tục xuất hiện ở lượt sau.

## TỰ ĐO

### 1. Định danh và môi trường

| Trường | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2210-spec-r1` |
| `reviewed_sha` | `81a7a1287e7c63a34cfb28f42f30af3a91895207` |
| Tree | `2a1a26fb40599d2eb4ca75064d66c183826e2dff` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| Blob đặc tả | `a50e8fdd40f9ea92d0cb2abbcd8dc072621786c8` |
| SHA-256 đặc tả | `f1249e039c1beaf1d7fb766a4963fbc00f7ac73e106756e575b7d1c1e58d507b` |
| Revision | 2, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Session | `01a2cb08-0dc5-7032-86a0-8f9552c8a1be` |
| Run | `74ac1a3a` theo đường dẫn assignment |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm băm trước khi đọc. Blob tại HEAD và tệp tại chỗ khớp nhau. Merge-base của HEAD với `origin/master` đúng base được giao.

Write set thi công dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`. Diff ba tệp mã được giao đọc từ base tới HEAD rỗng, rc 0.

Đã chạy hai phép đối chiếu:

```bash
git diff refs/remotes/origin/ops/wp2206-spec-r1:ops/specs/wp2206.md HEAD:ops/specs/wp2210.md
git diff a211138 HEAD -- ops/specs/wp2210.md ops/specs/wp2210/do
```

Cả hai rc 0. Bốn băm lịch sử ở mục 10 đều khớp blob tương ứng.

### 2. Nền và ba tệp kỳ vọng

Trên clone sạch detached tại base:

```bash
python3 "$DO/tt_manh.py" k2g2156_ < /dev/null > tt.log 2>&1
```

Rc 1, nền 22/22 đạt, bỏ qua 0, 34 đột biến và 34 lượt.

Hai lỗi đúng tên `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

| Ba lệnh diff nguyên văn mục 5 | rc | Thừa | Thiếu | Tổng lệch |
|---|---:|---:|---:|---:|
| Bản kê | 1 | 4 | 83 | **87** |
| Dòng đỏ | 0 | 0 | 0 | **0** |
| Danh sách `ok` | 1 | 2 | 32 | **34** |

Chạy `dung_ky_vong.py` trên log tự đo rc 0. `cmp` cả ba tệp kỳ vọng đều rc 0.

| Thành phần | Số lượng xác minh |
|---|---:|
| `KE_CA` | 41 = 22 + 19 |
| `KE_DOT_BIEN` | 64 = 32 + 32 |
| `KE_DOI_CHUNG` | 64, mỗi dòng đúng ba ID |
| `KE_DOI_CHUNG_VANG` | 0 |
| `ky_vong_do.txt` | 2 |
| `ky_vong_ok.txt` | 62 = 30 + 32 |

Tập 23 ID nghiệm thu trong YAML khớp A1–A20 và R1–R3 theo cả hai chiều.

### 3. Mô phỏng M1 qua `_k2g_chay`

Dựng trên bản sao riêng của base. Giữ `_k2g_chay`, `_legacy_main` và `packet_loop_test_manh.chay` hiện hành. `_c1106` đổi đường dẫn `--root` theo mục 4.

Bản mô phỏng đầu của tôi trích thiếu A14 trong tập đích `goc_khong_sach`. Diff bản kê đã phát hiện sai lệch. Tôi sửa phần trích bảng của mô phỏng và chạy lại trên clone mới. Kết quả dưới đây lấy từ bản đã sửa và các phép đo tách từng lượt.

Ký hiệu W, T, L, S như trên. B là rc 12 báo workflow vắng tại base. A là rc 12 báo base không phải tổ tiên. K0 là toàn lệnh còn bị K0 chặn nhưng mất kết luận K2. `0` là đúng chuỗi đạt và không có `K2 CI`.

| Ca | M1 | Đột biến | Kết quả đột biến |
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
| A11 | W | `giu_bien_git`, `giu_git_shallow_file`, `bo_sach_nong`, `bo_sach` | S |
| A11 | W | `bo_sach_merge_base` | A |
| A12 | B | `bo_kiem_goc` | W |
| A13 | W/W | `bo_full_tree` | 0/0 |
| A13 | W/W | `danh_sach_cu`, `bo_sach_tip` | W/T |
| A14 | 0/0 | `so_voi_h` | W/W |
| A14 | 0/0 | `goc_khong_sach` | 0/W |
| A15 | W/W | `so_voi_h` | 0/0 |
| A15 | W/W | `goc_khong_sach` | W/0 |
| A16 | 0 | `bo_full_tree_tip` | T |
| A17 | W | `bo_cau_chan` | 0 |
| A18 | W/W | `bo_sach_ls_remote`, `giu_bien_git`, `bo_sach` | K0/K0 |
| A18 | W/W | `giu_git_dir` | W/K0 |
| A18 | W/W | `giu_git_namespace` | K0/W |
| A19 | 0/0 | `bo_giu_van_chuyen` | L/L |
| A19 | 0/0 | `chi_giu_chi_so_0` | L/L |
| A19 | 0/0 | `chi_giu_mot_chu_so` | 0/L |
| A20 | 0 | `bo_giu_van_chuyen` | L |

Đủ **28/28 lượt fixture M1**, 32 đột biến mới và **40/40 quan hệ đột biến–ca đích đổi màu**.

### 4. Tám điều kiện nghiệm thu và R1

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2210_ < /dev/null > tt.log 2>&1
```

| Điều kiện | Kết quả trên M1 mô phỏng | Trạng thái |
|---|---|---|
| (a) Diff kê | rc 0, rỗng | `passed` |
| (b) Diff đỏ | rc 0, rỗng | `passed` |
| (c) Diff `ok` | rc 0, rỗng | `passed` |
| (d) Nền | 41/41, bỏ qua 0 | `passed` |
| (e) Tổng lỗi | 2 | `passed` |
| (f) `rc / ca / dot_bien / luot` | 1/41/64/64 | `passed` |
| (g) Môi trường thừa kế | rc 0, 19/19, 31/31, `TỔNG: ĐẠT` | `passed` |
| (h) Đối chứng riêng | Đúng COUNT=1/0, sai ba phản chứng F38 | `failed` |

R1 khớp 22 ca cũ, 30 đột biến cũ `ok`, đủ bốn mỏ neo thay đổi và hai dòng đỏ nguyên văn.

SHA-256 log mô phỏng chính:

`fc07ec8b80bae1e9c6ba3315f2eb136706180bd3e8bb06eef3db1ad58e2d78e2`

SHA-256 log điều kiện (g):

`c3f178444d636abf3772951931b093a7e0b965ab1d1c43fdccacbfea03c5f6ec`

### 5. Tự kiểm `doi_chung.py` trên base

Chạy với `k2g2156_bo_kiem_shallow`.

| Đối chứng và đích | rc |
|---|---:|
| `a1_dispatch_che_pr_do`, `a3_kho_nong` | 0 |
| Đảo vai hai ca | 1 |
| Hai ID cùng là `a3_kho_nong` | 1 |
| Hai ca đều sống dưới đột biến | 1 |

Hai lượt đầu khớp `doi_chung_tu_kiem.log`. Các phản chứng bổ sung trên M1 được ghi tại F38.

### 6. Môi trường dựng sẵn và phản chứng độc lập

```bash
GIT_CONFIG_GLOBAL=/dev/null bash "$DO/moi_truong_sach.sh" <tmp>
```

Rc 0, đủ chín cơ chế.

| Cơ chế | Thừa kế | Dựng sẵn |
|---|---|---|
| Graft ở gốc | 1 | 2 |
| Graft tại worktree/sub | 1 | 2 |
| Graft ngoài kho | 1 | 2 |
| Replace cha M | 1 | 2 |
| `core.useReplaceRefs=true` | — | 2 |
| Replace cây B | `9a7af0a7e694` | `4b825dc642cb`, cây thật |
| Shallow thừa kế | `true`, 1 | `false`, 2 |
| Namespace | B | M |
| `GIT_DIR` | B | M |

**Phản chứng cấu hình.** Trên A13, tôi tạo bare cục bộ có cùng PR head và master tại B, sau đó đặt `url.*.insteadOf` qua cấu hình Git của fixture.

| Trạng thái | Tip đọc được | rc |
|---|---|---:|
| Có cấu hình đổi URL | `440b5dce8da7` | 0 |
| Bỏ cấu hình | `94406e65be47` | 12 |

Thuộc #2197 theo ranh giới chủ kho đã quyết, không tính thành finding.

**Phản chứng độ phủ chỉ số.** Biến thể chỉ giữ các chỉ số 0–10 và giới hạn COUNT tương ứng vẫn đạt 20/20 ca. Khi đặt URL quyết định ở chỉ số 11 trong 12 cặp, M1 trả 0, biến thể trả 12 lỗi đọc tip. Biến thể giữ hai chỉ số 0 và 1 cũng vượt qua (h).

Đây là giới hạn tính đại diện của các mẫu A19/A20. Tôi không nâng thành finding riêng vì đột biến được chỉ định ở bảng mục 5 vẫn đổi màu đúng thiết kế.

**Phản chứng lọc theo tên.** Giữ riêng `GIT_ICASE_PATHSPECS` cho A13(i)/(ii) kết quả W/T, A11 và cả hai lượt A18 vẫn W. Kết quả này xác nhận F37 đã có ca bắt và là căn cứ của F39.

Trong các phép thử, chưa tái hiện được việc biến ngoài danh sách cho phép, graft, replace hoặc shallow làm M1 đúng cho K2 qua sai.

### 7. Các phép kiểm khác

| Phép đo | Kết quả |
|---|---|
| `k2_giao.py`, bốn cấu hình | Rc 0 cả bốn, giao lệch 0/2.250, lệnh gộp lệch 446 |
| `k2_canh.py` | Rc 0, 30/30, 16 đột biến đổi màu |
| `k2_lich_su.py <clone> 150` | Rc 0, nền chặn 50, luật chặn 17, tip khác B ở 17, lệch 33 |
| R3 mô phỏng `lenh_gom` | Đủ 16 mảnh rc 0, thiếu A20 rc 1, `bo_qua/skipped` rc 0 và `GOM: KHÔNG ĐO` |
| `_rev_list_loi` | `cong_c_k1_git_loi`, `cong_c_d3_git_loi` đều đạt |
| ADR-0053, ADR-0055 | Cả hai OID có tệp tại commit land rc 0, vắng tại parent rc 128, có trên first-parent của ref được cấp |
| Ruff nền `python3 -m ruff check --no-cache --select F` | Rc 1, F841=3, F401=8, F541=2, F811=3, khớp số khai |
| `git diff --check HEAD^ HEAD` | Rc 0 |
| `git diff --check a211138 HEAD` | Rc 0 |
| `git diff --check origin/master HEAD` | Rc 2, khoảng trắng cuối dòng trong hồ sơ lịch sử `wp2206/review/dac_ta-1-codex-stdout.md:273` |

### 8. Windows và giới hạn bằng chứng

**Windows `required` theo ADR-0060 M3 bước 2.**

Bước 1 không khớp làn lưu trữ M8. Bước 2 khớp vì diff có `moi_truong_sach.sh` và mã Python chứa từ khóa thuộc M3. Dừng tại bước 2. Write set thi công cũng chạm `.claude/dev/**`.

Classifier `_phan_loai_windows` trả `required`. `_cham_m9` trả `True`.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, kế thừa, phép giao, ba tệp kỳ vọng, M1 mô phỏng, (a)–(g), R1 và mô phỏng R3 |
| `failed` | F38, F39, F40, Ruff nền, hai đột biến đỏ đã khai, `diff --check` toàn nhánh |
| `skipped` | 0 ca trong các lượt tập trung |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, R2 và Ruff trên mã thi công |
| `not_measured` | Xác thực GitHub thật, GitHub facts động, readback độc lập comment 8247734818, model/effort phục vụ từ receipt hoàn tất |

Không đăng GitHub, không sửa checkout. Đã dọn toàn bộ clone và fixture tạm do phiên này tạo. `/tmp/.git` là mount `tmpfs` chỉ đọc có sẵn từ đầu, vẫn rỗng.

Snapshot đầu cuối khớp HEAD, tree, băm index và băm tập hiện vật wp2210. Diff và staged diff đều rc 0. Không có delta tracked, untracked hoặc ignored quan sát được tại hai mốc.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2210-d2/dac_ta-2.json`.

SHA-256 `21b69eb4e275aef2f5b180aacf12ebc8db702479c658dea50b22a02cb026cef8`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2210-d2/dac_ta-2.json --truoc ops/specs/wp2210/review/verdict_lop/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2210 dac_ta-2 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
