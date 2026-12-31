# REVIEW ĐẶC TẢ wp2210 r1 — Lượt 1

**Đề nghị chưa đóng băng đặc tả.** Còn 2 finding P2 thuộc 2 lớp kế thừa. M1 cho kết luận đúng trên các đồ thị đã đo trong ranh giới bảo đảm. Tuy nhiên, một biến thể vi phạm quy tắc lọc môi trường vẫn qua cả bảy điều kiện nghiệm thu.

## FINDINGS

### F37 — P2 — `neo-va-ngu-nghia-dot-bien`

**Bộ nghiệm thu không phát hiện việc thay bộ lọc tiền tố `GIT_` bằng danh sách tên cũ.**

**Vị trí** — `ops/specs/wp2210.md:143–149,177–202,273,351–361`.

Tôi thay bước (i) của M1 mô phỏng bằng bộ lọc theo tập `selectors` của `_1174_git_env` trên base, bao gồm 14 tên và tiền tố `GIT_CONFIG_`. Giữ nguyên bước (ii), bước (iii) và các lời gọi Git.

| Phép đo | M1 | Biến thể |
|---|---:|---:|
| Ca nền | 40/40 | 40/40 |
| Đột biến chạy | 62/62 | 62/62 |
| Ba diff rc | 0/0/0 | 0/0/0 |
| Tổng lỗi | 2 | 2 |
| Điều kiện (g) | rc 0, 18/18 | rc 0, 18/18 |
| Bảy điều kiện nghiệm thu | Đạt | **Đạt sai** |

Hai bản cho kết quả khớp từng byte trên 229 dòng bằng chứng của lượt chính và 108 dòng của lượt (g).

**Phản chứng tự đo.** Trên cùng fixture A13, sau khi dựng xong đồ thị, đặt riêng từng biến dưới đây.

| Biến | `ls-remote` thừa kế | `ls-tree` thừa kế | M1 | Biến thể |
|---|---:|---:|---|---|
| Không đặt | 0 | 0 | W | W |
| `GIT_ICASE_PATHSPECS=1` | 0 | 128 | W | T |
| `GIT_GLOB_PATHSPECS=1` | 0 | 128 | W | T |
| `GIT_PROTOCOL_FROM_USER=0` | 128 | 0 | W | L |
| `GIT_CEILING_DIRECTORIES` trỏ gốc worktree | 128 | 128 | W | S |

Trong đó W là rc 12 đúng `phai2` workflow đã đổi. T, L, S đều rc 12 nhưng lần lượt báo tip không phải blob thường, không đọc được tip và không kiểm được kho nông.

Với hai biến đầu, Git vẫn đọc đúng tip `a3ea32ed509c`. Git 2.43.0 báo lỗi tại `ls-tree`:

```text
fatal: .github/workflows/ci.yml: pathspec magic not supported by this command: 'icase'
```

Biến `GIT_GLOB_PATHSPECS` cho lỗi tương ứng với `glob`.

Hai biến này nằm ngoài danh sách cho phép và không sử dụng kênh cấu hình Git. Chúng đáp ứng chính điều kiện mà mục 8 dòng 360–361 khai chưa tìm được. M1 đúng đã lọc chúng thành công.

Tôi còn thử biến thể chỉ dùng 13 tên của `wp2200`, không lọc riêng tiền tố cấu hình. Biến thể ấy bị `bo_giu_van_chuyen` bắt. Kết quả đạt sai ở bảng trên thuộc biến thể theo đúng tập chọn của `_1174_git_env`.

**Đề xuất.** Bổ sung lượt A13 đặt `GIT_ICASE_PATHSPECS=1` sau khi dựng fixture, kiểm `ls-remote` vẫn ra tip thật, hoàn nguyên biến trong `finally`. Thêm đột biến chuyển bộ lọc về danh sách cũ và cập nhật mục 8 cùng các tệp kỳ vọng.

Tôi đã thử cách này với `_k2g_chay` và bộ chấm hiện hành.

```text
nền: 1/1 đạt · BỎ QUA: 0
  ok  k2g2210_bo_full_tree
  ok  k2g2210_danh_sach_cu
  ok  k2g2210_bo_sach_tip
TỔNG: ĐẠT
```

Rc 0, mỗi đột biến giết một ca đích, ba đối chứng khác họ còn sống. Cách này đồng thời đo được việc bỏ riêng `sach=True` tại `ls-tree` của tip. Khi sửa cần giữ lượt A13 gốc để bảo toàn phép kiểm `--full-tree`.

### F38 — P2 — `doi-chung-va-do-phu-r1`

**Đối chứng A19(ii) có thể không được chạy dưới đột biến mà nó phải kiểm.**

**Vị trí** — `ops/specs/wp2210.md:227–232,278,331,355–356`, `.claude/dev/packet_loop_test.py:9308–9340,12890–12918,22977–22982`.

Mục 4 ghi A19(ii) là đối chứng phải đạt dưới `chi_giu_chi_so_0`. Cả ba lượt dùng chung một ID. Khi chạy tuần tự theo thứ tự đặc tả, `_k2g_chay` ném `AssertionError` ngay khi lượt (i) đổi màu. `chay_suite` kết thúc hàm ca tại đó.

Tôi ghi vết các lượt thực sự được gọi qua `packet_loop_test_manh.chay`.

| Phiên bản | Lượt nền | Lượt dưới đột biến | Kết quả chấm |
|---|---|---|---|
| `chi_giu_chi_so_0` đúng, COUNT=1 | i, ii, iii | **i** | `ok`, rc 0 |
| Biến thể sai, COUNT=0 | i, ii, iii | **i** | `ok`, rc 0 |

Khi gọi riêng từng lượt, kết quả phân biệt rõ.

| A19 | M1 | COUNT=1 | COUNT=0 |
|---|---:|---:|---:|
| (i) URL ở chỉ số 2 | 0 | 12 | 12 |
| (ii) URL ở chỉ số 0 | 0 | **0** | **12** |
| (iii) URL ở chỉ số 10 | 0 | 12 | 12 |

Cả hai đột biến đều dùng cấu hình Git hợp lệ. Mọi rc 12 trong bảng đều xuất phát từ lỗi đọc tip remote. Sự khác biệt nằm ở đối chứng chưa được quan sát, độc lập với nợ phân loại lỗi phép đo của #2201.

Quét các ca nhiều lượt A9, A10, A14, A15, A18, A19 cho thấy A19(ii) là lượt được đặc tả gọi tường minh là đối chứng phải sống dưới đột biến này.

**Đề xuất.** Mục 5 cần có bằng chứng dương riêng cho A19(ii) khi áp `chi_giu_chi_so_0`, dùng chính fixture và `_k2g_chay` hiện hành trên bản sao đột biến. Phép kiểm đóng finding phải đạt với COUNT=1 và đỏ với COUNT=0. Chỉ đổi thứ tự ba lượt vẫn chưa đủ vì bộ chấm có thể tính việc đối chứng chết thành một lần giết thành công.

## ĐỐI CHIẾU BA FINDING CỦA wp2206

Đối chiếu với r3 tại `222909aae1605515160902b543f563a09e37b87c`, hồ sơ review tại `d45294a6832da16330318d925da2129a369e9072`.

| Finding | Phân loại biểu hiện cũ | Bằng chứng tự đo |
|---|---|---|
| F29 | **ĐÃ VÁ THẬT** | (g) rc 0, 18/18, `TỔNG: ĐẠT`, 29/29 lượt. Cô lập muộn tại `doi` làm `git add -A` rc 128. Cô lập trước `_k2g_chay` cho A1 rc 0 và hoàn nguyên đủ ba biến thử. |
| F33 | **ĐÃ VÁ THẬT** | Đột biến cũ giữ COUNT sai gây lỗi kho nông. Hai đột biến mới giữ cấu hình hợp lệ, lỗi đúng tại `ls-remote`. Chỉ số 10 phân biệt được biểu thức một chữ số. F38 là thiếu sót mới trong việc chấm đối chứng. |
| F36 | **ĐÃ VÁ THẬT** | Bỏ sạch riêng ở `cat-file`, `merge-base`, `ls-tree` tại tip cho lần lượt 19/19, 18/19, 19/19 ca đạt. A11 bắt `merge-base`. Đã có đột biến riêng cho namespace và shallow. |

Các biểu hiện cũ đã được khắc phục. Hai lớp đầu còn mở do F37 và F38.

## BẢNG LỚP

Tự đếm 15 bản ghi `verdict_lop.v1` tại năm ref tiền nhiệm, áp ADR-0069 Q3 ở từng lần chuyển packet. Mỗi lớp chỉ tính một lần trong một lượt.

| `class_slug` | wp2182 | wp2191 | wp2196 | wp2200 | wp2206 | Vào wp2210 | L1 | Mở |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 5 | 2 | **3** | F37 · P2 |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 5 | 2 | **3** | F38 · P2 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 5 | 2 | 2 | — |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 4 | 2 | 2 | #2197 |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | 2 | — |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | 2 | — |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | — |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 2 | 2 | 2 | — |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | — |

Nguồn lịch sử lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`.

Mục 7 khai đúng chín lớp kế thừa. Hội tụ `wp2206` theo verdict là 0/5 rồi 2/5. Hội tụ `wp2210` lượt 1 là N/A.

**Tổng cộng 2 finding, 2 lớp mở, 0 P0, 0 P1, 2 P2, 0 P3.**

Theo ADR-0069 Q4, hai lớp đã đạt lần xuất hiện thứ ba. Phiên điều phối cần xét lại cách làm và ghi mục sổ mới neo lượt này trước khi tiếp tục.

```text
lop=neo-va-ngu-nghia-dot-bien loai=dac_ta luot=1
lop=doi-chung-va-do-phu-r1 loai=dac_ta luot=1
```

Chưa chạm dừng cứng.

## TỰ ĐO

### 1. Định danh và môi trường

| Trường | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2210-spec-r1` |
| `reviewed_sha` | `a211138cbe8798d223e04527c284a510293b7487` |
| Tree | `339b06d715be4fe7fb0e8c7669a22cae1b036a90` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| Blob đặc tả | `ac7074f8a5d66a24fe74140622531fa9e78a6116` |
| SHA-256 đặc tả | `2f979be665e06cc4d24d08fdb8901acc63e5836b304301bc2ac6a8a538c261a7` |
| Revision | 1, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Session | `01a2caf6-71aa-7952-8624-330f5425d8bf` |
| Run | `9f43d111f3164167967ede12485f4122` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Băm blob tại HEAD và tệp tại chỗ khớp trước khi đọc. Write set thi công dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`.

Diff từ base tới HEAD trên hai tệp này cùng `packet_loop_test_manh.py` rỗng, rc 0.

### 2. Nền và ba tệp kỳ vọng

Trên clone sạch detached ở base:

```bash
python3 "$DO/tt_manh.py" k2g2156_ < /dev/null > tt.log 2>&1
```

Rc 1, nền 22/22 đạt, bỏ qua 0, 34 đột biến, 34 lượt. Hai lỗi đúng tên `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

| Ba lệnh diff nguyên văn mục 5 | rc | Thừa | Thiếu | Tổng lệch |
|---|---:|---:|---:|---:|
| Bản kê | 1 | 4 | 78 | **82** |
| Dòng đỏ | 0 | 0 | 0 | **0** |
| Danh sách `ok` | 1 | 2 | 30 | **32** |

Chạy `dung_ky_vong.py` trên log tự đo rc 0. `cmp` cả ba tệp kỳ vọng đều rc 0.

Đã xác nhận 40 `KE_CA`, 62 `KE_DOT_BIEN`, 62 `KE_DOI_CHUNG` với ba ID mỗi dòng, không có `KE_DOI_CHUNG_VANG`, hai dòng đỏ và 60 tên `ok`. Tập 22 ID nghiệm thu trong YAML khớp mục 5 theo cả hai chiều.

### 3. Mô phỏng M1 và bảng A

Dựng M1 trong bản sao tạm của base, dùng `_c1106`, `_k2g_chay`, `_legacy_main` và `chay` hiện hành.

Ký hiệu W, T, L, S như F37. B là rc 12 báo workflow vắng tại base. A là rc 12 báo base không phải tổ tiên. K0 là K0 còn chặn nhưng mất kết luận K2. `0` là rc 0 đúng chuỗi đạt và không có `K2 CI`.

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
| A13 | W | `bo_full_tree` | 0 |
| A14 | 0/0 | `so_voi_h` | W/W |
| A14 | 0/0 | `goc_khong_sach` | 0/W |
| A15 | W/W | `so_voi_h` | 0/0 |
| A15 | W/W | `goc_khong_sach` | W/0 |
| A16 | 0 | `bo_full_tree_tip` | T |
| A17 | W | `bo_cau_chan` | 0 |
| A18 | W/W | `bo_sach_ls_remote`, `giu_bien_git`, `bo_sach` | K0/K0 |
| A18 | W/W | `giu_git_dir` | W/K0 |
| A18 | W/W | `giu_git_namespace` | K0/W |
| A19 | 0/0/0 | `bo_giu_van_chuyen` | L/L/L |
| A19 | 0/0/0 | `chi_giu_chi_so_0` | L/0/L |
| A19 | 0/0/0 | `chi_giu_mot_chu_so` | 0/0/L |

Đủ **27/27 lượt fixture M1**, 30 đột biến mới và **37/37 quan hệ đột biến–ca đích đổi màu** khi đo tách từng lượt. Kết quả đo tách giải thích vì sao cần lưu ý F38 trong lượt chấm gộp.

### 4. Bảy điều kiện nghiệm thu và R1

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2210_ < /dev/null > tt.log 2>&1
```

| Điều kiện | Kết quả mô phỏng | Trạng thái |
|---|---|---|
| (a) Diff kê | rc 0, rỗng | `passed` |
| (b) Diff đỏ | rc 0, rỗng | `passed` |
| (c) Diff `ok` | rc 0, rỗng | `passed` |
| (d) Nền | 40/40, bỏ qua 0 | `passed` |
| (e) Tổng lỗi | 2 | `passed` |
| (f) `rc / ca / dot_bien / luot` | 1/40/62/62 | `passed` |
| (g) Môi trường thừa kế | rc 0, 18/18, 29/29, `TỔNG: ĐẠT` | `passed` |

R1 khớp 22 ca cũ, 30 đột biến cũ `ok`, đủ bốn mỏ neo thay đổi và hai dòng đỏ nguyên văn.

SHA-256 log mô phỏng chính:

`8c1cbf07811b0ec695ecf461318826b3e81cdb2a0c820f9dc571b333632144f5`

SHA-256 log điều kiện (g):

`b65b9feb8c5c67809d524fa54c31039be5ff35a3d5c18be4fa1402a73a9afc5a`

### 5. Môi trường dựng sẵn và phản chứng độc lập

`bash "$DO/moi_truong_sach.sh" <tmp>` lần đầu rc 128 vì dịch vụ ký commit mặc định bị sandbox chặn. Chạy lại trên thư mục mới với `GIT_CONFIG_GLOBAL=/dev/null` rc 0, tái hiện đủ chín cơ chế.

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

**Phản chứng cấu hình.** Trên cùng A13, tôi đặt `GIT_CONFIG_GLOBAL` trỏ tới cấu hình tạm có `url.insteadOf` chuyển remote sang bare giữ cùng PR head H, master tại B.

| Trạng thái | Tip đọc được | rc |
|---|---|---:|
| Bình thường | `a3ea32ed509c` | 12 |
| Có cấu hình | `91ceae2c250e` | 0 |
| Khôi phục | `a3ea32ed509c` | 12 |

Phản chứng này thuộc #2197 theo quyết định chủ kho, không tính thành finding.

**Phản chứng bộ lọc.** F37 chứng minh biến thể dùng danh sách tên vẫn qua bảy điều kiện. Thử thêm biểu thức chỉ nhận số một chữ số hoặc số kết thúc bằng các chữ số 0 cũng qua 19/19 ca hiện tại nhưng hỏng khi cấu hình quyết định ở chỉ số 11. Đây là giới hạn tính đại diện của mẫu A19.

Trên M1 đúng, chưa tái hiện được trường hợp biến ngoài danh sách cho phép, graft hoặc replace làm K2 cho qua sai. Tệp shallow thật làm K2 từ chối đo đúng dự kiến.

### 6. Các phép kiểm khác

| Phép đo | Kết quả |
|---|---|
| `k2_giao.py`, bốn cấu hình | Rc 0 cả bốn, giao lệch 0/2.250, lệnh gộp lệch 446 |
| `k2_canh.py` | Rc 0, 30/30, cả 16 đột biến đổi màu |
| `k2_lich_su.py <clone> 150` | Rc 0, nền chặn 50, luật chặn 17, tip khác B ở 17, lệch 33 |
| R3, mô phỏng `lenh_gom` | 16 mảnh hợp lệ rc 0. Thiếu A19 rc 1. `bo_qua/skipped` rc 0 và `GOM: KHÔNG ĐO` |
| `_rev_list_loi` | `cong_c_k1_git_loi`, `cong_c_d3_git_loi` đạt trên bản sao đầy đủ |
| ADR-0053, ADR-0055 | Hai OID đều có tệp tại commit land rc 0, vắng ở parent rc 128, có trên first-parent của ref được cấp |
| Ruff nền `python3 -m ruff check --no-cache --select F` | Rc 1, F841=3, F401=8, F541=2, F811=3, đúng số khai |
| `git diff --check HEAD^ HEAD` | Rc 0 |
| `git diff --check origin/master HEAD` | Rc 2, khoảng trắng cuối dòng trong hồ sơ lịch sử `wp2206/review/dac_ta-1-codex-stdout.md:273` |

### 7. Windows và giới hạn bằng chứng

**Windows `required` theo ADR-0060 M3 bước 2.**

Bước 1 không khớp làn lưu trữ M8. Bước 2 khớp vì diff có `moi_truong_sach.sh` và mã Python chứa từ khóa thuộc M3. Dừng tại bước 2. Write set thi công cũng chạm `.claude/dev/**`.

Classifier `_phan_loai_windows` trả `required`. `_cham_m9` trả `True`.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, kế thừa, phép giao, ba tệp kỳ vọng, M1 mô phỏng, bảy điều kiện trên M1, R1 và mô phỏng R3 |
| `failed` | F37, F38, Ruff nền, hai đột biến đỏ đã khai, `diff --check` toàn nhánh |
| `skipped` | 0 ca trong các lượt tập trung |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, R2 và Ruff trên mã thi công |
| `not_measured` | Xác thực GitHub thật, GitHub facts động, model/effort phục vụ từ receipt hoàn tất |

Không đăng GitHub, không sửa checkout. Đã dọn các clone và fixture tạm. `/tmp/.git` là mount `tmpfs` chỉ đọc có sẵn từ đầu, vẫn rỗng.

Snapshot đầu cuối khớp HEAD, tree, băm index và băm tập hiện vật wp2210. Không có delta tracked, untracked hoặc ignored quan sát được tại hai mốc.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2210-d1/dac_ta-1.json`.

SHA-256 `00a5de0f1f87627297ce43348f5afe4d21522a99094fae6e35ae073a361e1963`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2210-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2210 dac_ta-1 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
