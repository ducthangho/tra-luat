# REVIEW ĐẶC TẢ wp2206 r1 — lượt 1

**Đề nghị chưa đóng băng đặc tả.** Còn 6 finding thuộc 5 lớp mở, gồm 3 P1, 2 P2 và 1 P3.

Phép giao `P ∩ Q` đúng trên các đồ thị đã thử. Tuy nhiên, M1 vẫn có trường hợp chọn sai `M_tip` và cho qua một thay đổi workflow. Hai biến thể khác vi phạm M1 vẫn đạt đủ sáu điều kiện nghiệm thu.

## Định danh

| Trường | Giá trị đã xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2206-spec-r1` |
| `reviewed_sha` | `d7612eb23fe45b1ca158d9c6473f26eb27d47ae8` |
| Tree | `feb5918dacb6a1d86610a786565a96959563751a` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Blob đặc tả | `63438fe39c8aa17ed1bdf71523c9962e2a516432` |
| SHA-256 đặc tả | `841c32c8a3df9239df79c449739444f587fec9b962cfe0b42571ef88b45c8434` |
| Revision | 1, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Session | `01a2ca22-26b0-77d3-92b7-47b77d504f09` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Đã kiểm băm trước khi đọc. Blob tại HEAD và bản trong checkout khớp nhau. Write set dự kiến gồm đúng `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`.

## FINDINGS

### F26 — P1 — `k2-nguon-goc-nhanh-dich`

**`ls-remote` thừa kế biến chọn kho và namespace, khiến K2 kiểm sai tip.**

**Vị trí** — `ops/specs/wp2206.md:72–86,120–127,285`.

M1 lọc môi trường cho các lệnh đọc đồ thị nhưng giữ nguyên toàn bộ môi trường của `ls-remote`. Giá trị `M_tip` lấy từ lời gọi ấy quyết định cả P và Q.

Tôi dựng đồ thị A13 với B → U đổi workflow → M khôi phục, cùng H và cùng dữ liệu PR. Một bản sao khác giữ master tại B. Phản chứng thứ hai dùng namespace khác trên chính remote cục bộ, giữ nguyên URL.

| Môi trường | Tip đọc được | Số commit trong giao | rc `kiem-merge` |
|---|---|---:|---:|
| Bình thường | `f72444d4a9d5` | 2 | 12, đúng lý do |
| `GIT_DIR` trỏ bản sao có tip B | `f58483b2cde0` | 0 | **0** |
| `GIT_DIR` trỏ bản sao có tip M | `f72444d4a9d5` | 2 | 12 |
| `GIT_NAMESPACE` chọn namespace có tip B | `f58483b2cde0` | 0 | **0** |

`GIT_COMMON_DIR` cũng làm K2 mất kết luận chặn, dù K0 và K1 còn chặn trong fixture này.

Các phép đo không dùng `GIT_CONFIG_*` hay `url.insteadOf`. Riêng phản chứng namespace giữ nguyên kho và URL, nên không thuộc trường hợp đổi remote đã tách ở #2197.

**Đề xuất** — Tách môi trường phục vụ transport khỏi các biến chọn kho và namespace khi lấy tip. Giữ các thiết lập xác thực cần thiết. Thêm ca cùng H, khác tip vào khuôn `_k2g_chay`. Tôi đã thử loại ba biến trên riêng ở `ls-remote`, K2 trở lại rc 12 đúng lý do. Cần kiểm thêm khả năng giữ xác thực cloud khi thi công.

### F27 — P1 — `neo-va-ngu-nghia-dot-bien`

**A9 chưa kiểm việc ghi đè `GIT_GRAFT_FILE` thừa kế.**

**Vị trí** — `ops/specs/wp2206.md:124–127,155–172,207,262`.

A9 đo graft mặc định trong thư mục chung. Tôi thay riêng phép gán môi trường của M1 mô phỏng bằng biến thể ưu tiên giá trị `GIT_GRAFT_FILE` có sẵn trong tiến trình cha.

| Phép đo | M1 | Biến thể |
|---|---:|---:|
| A9 gốc | 12 | 12 |
| A9 worktree liên kết | 12 | 12 |
| Graft ngoài kho, theo hình `e5` | 12 | **0** |
| Sáu điều kiện mục 5 | Đạt | **Đạt** |

Biến thể vẫn có 38/38 ca đạt, 52 lượt đột biến, đúng hai lỗi nền và cả ba diff rỗng.

**Đề xuất** — Bổ sung lượt A9 theo `e5_bien_graft` đã có trong `k2_canh.py`, đặt biến sau khi dựng đồ thị và khôi phục trong `finally`. Thêm đột biến kiểm riêng quyền ưu tiên của giá trị dựng sẵn. Giữ hai lượt hiện tại để tiếp tục kiểm thư mục chung và worktree.

### F28 — P1 — `neo-va-ngu-nghia-dot-bien`

**A10 chưa phân biệt `ban(B)` chạy sạch với chỉ `ban(C)` chạy sạch.**

**Vị trí** — `ops/specs/wp2206.md:129–135,163,173–175,208,212–213`.

Tôi thay riêng đối số của `ls-tree` trong `ban(c)` từ `sach=True` thành `sach=(c != base_sha)`.

Biến thể qua **19/19 lượt A1–A17** và đủ sáu điều kiện nghiệm thu. Các replace ref hiện tại chỉ thay U hoặc M.

Khi bổ sung replace ref thay B bằng commit cùng cha, mang cây của H, kết quả đảo ở cả hai chiều.

| Fixture | M1 | Biến thể |
|---|---:|---:|
| A14, M giữ workflow của B | 0 | **12** |
| A15, M trở về workflow của H | 12 | **0** |

Blob workflow thật của B có tiền tố `edf91d584`, blob thay thế có tiền tố `c87443c43`.

**Đề xuất** — Thêm lượt replace B vào A10 hoặc A14–A15, cùng đột biến bỏ môi trường sạch riêng khi lấy bản gốc. Kiểm cả chiều chặn và chiều cho qua để tránh sửa thành chặn vô điều kiện.

### F29 — P2 — `doi-chung-va-do-phu-r1`

**A9 và A10 còn phụ thuộc biến Git của tiến trình cha.**

**Vị trí** — `ops/specs/wp2206.md:151–153,170–182,207–208`; `packet_loop_test.py:69–116,177–191`.

Bộ cô lập Git hiện hành giữ `GIT_GRAFT_FILE` và `GIT_REPLACE_REF_BASE`.

Tôi chạy `packet_loop_test_manh.chay` với ba ca A9–A11 và hai đột biến `bo_sach`, `bo_graft_file`.

| Môi trường | Nền | `bo_sach` | rc nhóm |
|---|---|---|---:|
| Thừa kế `GIT_GRAFT_FILE=/dev/null` | 3/3 | A9 vẫn xanh | **1** |
| Tạm bỏ biến trong A9 | 3/3 | Giết đủ ba ca đích | 0 |

Giá trị `/dev/null` được khôi phục sau lượt chạy.

Với `GIT_REPLACE_REF_BASE=refs/alternate/`, cả hai lượt A10 thất bại ngay khi kiểm điều kiện dựng. Git tạo ref dưới `refs/alternate/`. Tạm bỏ biến trước khi dựng replace ref thì cả hai lượt M1 trả 12, các đột biến đổi màu đúng và giá trị cũ được khôi phục.

**Đề xuất** — Cô lập hai biến này theo từng fixture, tương tự cách A10 đã xử lý `GIT_NO_REPLACE_OBJECTS`. Kiểm cả trạng thái có biến và vắng biến. Không thay bộ chấm chung.

### F30 — P2 — `muc-tieu-va-pham-vi`

**Đặc tả đồng thời yêu cầu giữ và bỏ chốt `--git-common-dir`.**

**Vị trí** — `ops/specs/wp2206.md:107–108,128,275`.

Mục 3 ghi chốt rc và số dòng của `--git-common-dir` có trong mã. M1 bước 1 bỏ chính phép kiểm này. Mục 8 vẫn liệt kê nghĩa vụ kiểm số dòng.

Đối chiếu với blob wp2200 r3 cho thấy đây là phần còn sót của bước 1 cũ. Mô phỏng M1 không cần lời gọi ấy và vẫn đạt sáu điều kiện.

**Đề xuất** — Đồng bộ mục 3 và mục 8 với M1. Giữ các chốt lỗi Git thực sự còn tồn tại và phạm vi nợ #2201. Kiểm lại toàn bộ tham chiếu tới bước 0, bước 1 cũ trước khi đóng băng.

### F31 — P3 — `moc-do-va-bo-dem`

**Một số tham chiếu và lời khai bằng chứng chưa khớp hiện vật.**

**Vị trí** — `ops/specs/wp2206.md:29–31,83,92–95,271`; `do/moi_truong_sach.sh:18–22`.

- Dòng 31 ghi đổi `k2g2206_` thành `k2g2206_`. Diff thực tế đổi từ `k2g2200_`.
- Dòng 83 khai count 1 cho `GIT_SHALLOW_FILE`, nhưng script và log chỉ ghi `true/false`. Tôi đo bổ sung được count 1 khi thừa kế và 2 khi chạy sạch.
- Mô phỏng cũ ghi `e2_replace` kỳ vọng `chan`. Hai ca môi trường bị chốt cũ từ chối là `e4_bien_shallow` và `e5_bien_graft`. Dòng 93–94 đang xếp `e2` vào nhóm từ chối cũ và bỏ sót `e5`.
- Dòng 271 ghi 0 lời gọi Codex, thiếu mốc trước lượt review này.

**Đề xuất** — Sửa tiền tố và tham chiếu theo diff, bổ sung count vào script và log hoặc giới hạn lời khai theo dữ liệu đã ghi, neo bộ đếm vào thời điểm đo trước công bố.

## BẢNG LỚP

Tôi tự đếm 12 bản ghi `verdict_lop`, mỗi lớp tối đa một lần trong một lượt, áp dụng ADR-0069 Q3 tại từng lần chuyển packet.

Nguồn lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d` và SHA được review `d7612eb23fe45b1ca158d9c6473f26eb27d47ae8`.

| class_slug | wp2182 | wp2191 | wp2196 | wp2200 | Vào wp2206 | Sau lượt 1 | Finding · mức cao nhất |
|---|---:|---:|---:|---:|---:|---:|---|
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 2 | **3** | F27, F28 · P1 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 2 | **3** | F31 · P3 |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | Không phát sinh |
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 2 | **3** | F29 · P2 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 2 | **3** | F26 · P1 |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 0 | **1** | F30 · P2 |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | Không phát sinh |

**Mục 7 khai đúng tám lớp kế thừa.** Hai tỷ lệ hội tụ của wp2200 là 3/6 và 2/3, khớp đặc tả.

| Lớp mở | Phép kiểm đóng lớp |
|---|---|
| `k2-nguon-goc-nhanh-dich` | Cùng H và đồ thị, kiểm tip đúng khi thay biến chọn kho, namespace và đối chứng cùng tip |
| `neo-va-ngu-nghia-dot-bien` | Graft ngoài kho và replace B phải bắt được hai biến thể F27–F28, đồng thời giữ các ca cũ |
| `doi-chung-va-do-phu-r1` | Chạy A9–A11 với biến thừa kế có/vắng, kiểm kết quả và hoàn nguyên |
| `muc-tieu-va-pham-vi` | Đối chiếu từng chốt còn tồn tại giữa mục 3, M1 và mục 8 |
| `moc-do-va-bo-dem` | Đối chiếu từng tham chiếu, số đo và thời điểm với blob hoặc log nguồn |

Có **4 lớp lên lần thứ ba**. Theo ADR-0069 Q4, phiên điều phối phải dừng vá để xét lại cách làm và ghi mục sổ mới neo lượt này cho từng lớp liên quan. Chưa lớp nào chạm lần năm trong wp2206. Hội tụ nội bộ wp2206 hiện là `N/A`.

## TỰ ĐO

### 1. Nền và ba tệp kỳ vọng

Chạy trên clone sạch, detached tại base, `core.abbrev=7`.

```bash
python3 "$DO/tt_manh.py" k2g2156_ < /dev/null > tt.log 2>&1
```

Kết quả rc 1, nền 22/22, bỏ qua 0, 34 đột biến và 34 lượt. Hai lỗi đúng tên `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

| Phép đo | rc | Số dòng lệch |
|---|---:|---:|
| Diff bản kê | 1 | 60, gồm 4 thừa và 56 thiếu |
| Diff hai dòng đỏ | 0 | 0 |
| Diff danh sách `ok` | 1 | 22, gồm 2 thừa và 20 thiếu |
| `dung_ky_vong.py` trong bản sao | 0 | Ba tệp khớp từng byte |

Các số lệch khớp mục 5.

### 2. Mô phỏng M1 qua `_k2g_chay`

Tôi dựng mô phỏng trong bản sao tạm của base, giữ bộ chấm `_legacy_main`, dùng `_c1106` và `_k2g_chay` theo đặc tả. Kiểm riêng rc, chuỗi kết luận và các cặp đột biến–ca đích.

| Ca | M1 | Đột biến | Kết quả dưới đột biến |
|---|---|---|---|
| A1 | 0 | `bo_ancestry` | 12, workflow đổi |
| A2 | 12 | `chi_hai_dau` | 0 |
| A3 | 12 | `bo_commit_gop` | 0 |
| A4 | 0 | `bo_ancestry` | 12 |
| A5 | 12 | `chi_blob` | 0 |
| A6 | 12 | `tha_vang` | 0 |
| A7 | 12 | `quay_lai_lenh_gop` | 0 |
| A8 | 0 | `chi_P` | 12 |
| A9 | 12/12 | `bo_graft_file`, `bo_sach` | 0/0 khi không thừa kế graft |
| A10 | 12/12 | `bo_no_replace`, `bo_sach` | 0/0 |
| A10 | 12/12 | `bo_sach_ban` | 0/12 |
| A10 | 12/12 | `bo_sach_p`, `bo_sach_q` | 12/0 |
| A11 | 12, workflow đổi | `giu_bien_git`, `bo_sach_nong`, `bo_sach` | 12, kho nông |
| A12 | 12, vắng tại base | `bo_kiem_goc` | 12, workflow đổi |
| A13 | 12 | `bo_full_tree` | 0 |
| A14 | 0 | `so_voi_h` | 12 |
| A15 | 12 | `so_voi_h` | 0 |
| A16 | 0 | `bo_full_tree_tip` | 12, tip sai kiểu |
| A17 | 12 | `bo_cau_chan` | 0 |

Đủ 19 lượt M1 đúng kỳ vọng, 20 đột biến mới với 24 quan hệ đích đổi màu trong môi trường bình thường.

Lượt mô phỏng đầu của tôi có lỗi dựng A5 do checkout sau `update-index --chmod=+x`. Tôi bỏ checkout thừa trong fixture tạm và chạy lại trên clone mới. Kết quả trong bảng lấy từ lượt đã sửa cách dựng.

### 3. Sáu điều kiện nghiệm thu và R1

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2206_ < /dev/null > tt.log 2>&1
```

| Điều kiện | M1 | Biến thể F27 | Biến thể F28 |
|---|---|---|---|
| (a) Diff kê | 0 | 0 | 0 |
| (b) Diff đỏ | 0 | 0 | 0 |
| (c) Diff `ok` | 0 | 0 | 0 |
| (d) Nền | 38/38, bỏ qua 0 | 38/38, bỏ qua 0 | 38/38, bỏ qua 0 |
| (e) Tổng lỗi | 2 | 2 | 2 |
| (f) `rc / ca / dot_bien / luot` | 1/38/52/52 | 1/38/52/52 | 1/38/52/52 |

R1 khớp 22 ca cũ, 30 đột biến cũ `ok`, gồm cả ba mỏ neo đã đổi, và hai dòng đỏ nguyên văn. Bản kê có 38 ca, 52 đột biến, 52 dòng đối chứng, không có đối chứng vắng.

### 4. Các phép đo độc lập khác

| Phép đo | Kết quả |
|---|---|
| `bash "$DO/moi_truong_sach.sh" <tmp>` | rc 0 trong môi trường Git cô lập. Graft gốc, worktree và replace đều từ 1 thành 2. Kho nông từ `true` thành `false` |
| `k2_giao.py`, bốn cấu hình | rc 0 cả bốn, giao lệch 0/2.250, lệnh gộp lệch 446 |
| `k2_canh.py` | rc 0, 30/30, 16 đột biến đổi màu |
| `k2_lich_su.py . 150` | rc 0, nền chặn 50, luật chặn 17, tip khác B ở 17, lệch 33 |
| R3, mô phỏng `lenh_gom` | 16 mảnh đủ rc 0, `GOM: ĐẠT`. Thiếu A11 hoặc thiếu mảnh 12 đều rc 1. `bo_qua/skipped` rc 0 nhưng `GOM: KHÔNG ĐO` |
| ADR-0053 và ADR-0055 | Cả hai OID có tệp tại commit land rc 0, vắng ở parent rc 128, có trên first-parent rc 0 |
| `git diff --check origin/master HEAD` | rc 0 |
| Ruff nền `--no-cache --select F` | rc 1, F841=3, F401=8, F541=2, F811=3, khớp số khai |

Lượt chạy đầu của `moi_truong_sach.sh` gặp lỗi dịch vụ ký commit của môi trường, rc 128. Chạy lại với HOME cô lập thành công trong sandbox.

### 5. Phân loại Windows và giới hạn

**Windows `required` theo ADR-0060 M3 bước 2.** Bước 1 không khớp làn lưu trữ. Diff có `moi_truong_sach.sh` và các tệp Python chứa từ khóa thuộc M3. Dừng tại bước 2. Write set mã dự kiến cũng chạm `.claude/dev/**`.

`_phan_loai_windows` trả `required`, `_cham_m9` trả `True`.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Kiểm định danh, lịch sử lớp, ba tệp kỳ vọng, phép giao, mô phỏng M1 trong môi trường bình thường, đối chứng R3 cục bộ |
| `failed` | Phản chứng F26–F29, đối chiếu F30–F31, Ruff nền và hai đột biến đỏ đã khai |
| `skipped` | 0 ca trong lượt tập trung |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, Ruff trên mã thi công |
| `not_measured` | Xác thực cloud thực tế, GitHub facts động, model/effort phục vụ từ receipt hoàn tất |

Không tính các khoản nợ #2201 đã khai thành finding mới. Không có lời miễn nào được suy diễn.

Đã dọn các bản sao tạm. `/tmp/.git` là mount chỉ đọc có sẵn trước lượt review, vẫn rỗng. Snapshot đầu cuối khớp HEAD, tree, index, nội dung tệp, tracked, untracked và ignored. Đây là bằng chứng không có delta quan sát được tại hai mốc.

## Verdict máy đọc

Tệp `/tmp/wp2206-d1/dac_ta-1.json`  
SHA-256 `fd6996b032e297950c3c893651e9bfca72315ba0408458130b8151a4522a373d`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2206-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2206 dac_ta-1 ket_luan=changes_requested
rc=0
```

Không sửa checkout được giao, không đăng GitHub, không cấp approval hay quyền land.

KET_LUAN: request_changes
