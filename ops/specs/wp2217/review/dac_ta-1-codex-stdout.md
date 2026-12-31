# REVIEW ĐẶC TẢ wp2217 r1 — Lượt 1

**Đề nghị `request_changes`.** Còn hai finding thuộc hai lớp, gồm 0 P0, 0 P1, 1 P2 và 1 P3.

M1 cho kết luận đúng trên các đồ thị đã đo trong phạm vi bảo đảm. Cả 42/42 cặp đột biến–ca đích đều đổi màu. Điểm chặn approve nằm ở định danh của hợp đồng Packet.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `wp2211` r3 tại `264304a0d9448fadc3bbd3667995af79cac6137e`, hồ sơ review tại `25ccf2d65520893f51507f1f1d2dce66bcda150b`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F45 | **CHƯA VÁ** | Tái hiện được cả ba trường hợp CI bỏ qua, thiếu và đổi tên A11. R3 đã thu hẹp đúng quyết định chủ kho, ghi rõ khoảng hở tại mục 8.7 và chuyển sang #2201. Không mở finding trên wp2217. |
| F39 | **VÁ SINH LỖI MỚI** | Script và lời khai tự kiểm cũ đã được loại bỏ. Bản mới lại khai sai nguồn của 20 JSON và có tham chiếu finding không phân biệt được packet. Giữ F39 và slug cũ. |

### F45 — Đối chiếu R3 với lượt tập trung tại máy

Tôi dùng bộ chia mảnh, `_legacy_main`, `chay` và `lenh_gom` trên bản sao mô phỏng M1. Trong phép thử riêng về sổ ca, các ca không liên quan được mô phỏng đạt và carrier mảnh 0 được dựng sẵn.

| Biến thể | ID K2 khớp | Rc gom | Diff (a) | Nền (d) |
|---|---:|---:|---:|---|
| Chuẩn | 41/41 | 0 | 0 | 41/41, bỏ qua 0 |
| A11 ném `BoQua` | 41/41 | 0 | 0 | 40/40, bỏ qua 1 |
| Bỏ A11 khỏi sổ | 40/41 | 0 | 1 | 40/40, bỏ qua 0 |
| Đổi tên A11 | 40/41 | 0 | 1 | 41/41, bỏ qua 0 |
| Chỉ bỏ A11 khỏi JSON mảnh | 41/41 trong sổ | 1 | 0 | 41/41, bỏ qua 0 |

Kết quả xác nhận phạm vi bảo đảm mới của R3. Hai điều kiện (a), (d) tại máy phân biệt được cả ba trường hợp đã chuyển thành nợ.

### F39 — Đối chiếu script cũ

Trên bản sao `kiem_r3_log.py` của wp2211 r3, đổi `sys.exit(2)` thành `sys.exit(1)` vẫn cho tự kiểm 27/27, rc 0, trong khi gọi thiếu đối số trả rc 1. Phản chứng cũ tái hiện được.

Lệnh so thư mục hiện vật theo yêu cầu cho đúng ba dòng xóa:

```text
D  kiem_r3_log.py
D  kiem_r3_tu_kiem.log
D  manh15_f2745ad.log
```

Không có tệp thêm hoặc sửa trong phép so này. Lời khai tự kiểm cũ đã hết đối tượng.

## FINDINGS

### F46 — P2 — `muc-tieu-va-pham-vi`

**Hợp đồng Packet vẫn mang định danh wp2211 r3.**

Vị trí `ops/specs/wp2217.md:1–3,24,45–63`.

| Nguồn | Packet | Revision |
|---|---|---:|
| H1 và khai báo đầu tệp | wp2217 | 1 |
| Packet Issue | #2217 | — |
| Khối YAML hợp đồng | **wp2211** | **3** |

Tôi đọc khối YAML bằng `yaml.safe_load` và so byte với khối tương ứng của wp2211 r3. Hai khối giống hệt nhau, SHA-256 `d837145f8cd17b3349dd9e924546a5afaa6c3af4b56a540729d60b8227d0aba2`.

Kiểm trực tiếp `_spec_merge` trên blob đã ghim theo ADR-0063 cho kết quả sau.

| Định danh lease mô phỏng | Kết quả |
|---|---|
| wp2217 r1 | Nhận đúng blob |
| wp2211 r3 | `spec packet_id không khớp lease` |
| wp2217 r3 | `spec revision không khớp lease` |
| wp2211 r1 | `spec packet_id không khớp lease` |

K1 che vùng code fence khi đọc định danh. Vì vậy K1 có thể nhận đặc tả hiện tại với lease wp2217 r1 dù người cấp lease sao chép hợp đồng YAML sẽ lấy nhầm định danh của packet đã dừng cứng.

Tập `acceptance_criteria` khớp đủ 23 ID. Hai đường dẫn write set và classifier `sensitive` đều khớp.

**Gợi ý vá**

- Sửa hai trường định danh tại khối YAML mục 1 theo packet và revision thực tế của bản sửa kế tiếp.
- Đối chiếu đồng thời H1, khai báo đầu tệp, Packet Issue và YAML trước khi công bố băm.
- Khóa bằng hai phản chứng độc lập, một bản sai riêng `packet_id`, một bản sai riêng `revision`. Tôi đã thử cả hai và phép đối chiếu phát hiện đúng từng trường.
- Giữ nguyên định danh lịch sử wp2211 và tiền tố ca `k2g2210_`. Thay thế toàn tệp có nguy cơ làm sai nguồn lịch sử.

### F39 — P3 — `moc-do-va-bo-dem`

**Lời khai nguồn lịch sử review chưa khớp hiện vật.**

Vị trí `ops/specs/wp2217.md:14–18,41–43,364–365,370,382–386`.

| Biểu hiện | Bằng chứng tự đo |
|---|---|
| Mục 7 ghi 20 JSON của sáu packet trước wp2211 | Sáu packet có đúng 18 JSON. Báo cáo wp2211 lượt 3 dòng 142–144 tính thêm hai lượt đầu của chính wp2211 để được 20. |
| Quy tắc nhận diện `F.. lượt N` bằng mã F | F39 xuất hiện tại wp2210 lượt 2–3 và wp2211 lượt 1–3. `F39 lượt 3` có hai nguồn khác nhau. F43 cũng được dùng lại giữa hai packet. |
| Mục 7 gắn `kiem_r3_log.py` với F45, F39 lượt 1–3 | Cây `521ab12` của wp2211 r1 chưa có script này. Script xuất hiện từ `98184b6` ở r2. F39 lượt 1 nói về các lời khai khác. |
| Mục 1 quy hai lần dừng cuối cho script đo mới | Lớp chạm lần thứ năm ở wp2210 r3 là F41 của tiêu chí (g). `tt_manh.py` giữ nguyên blob `1d53b3b` từ wp2206. F38 của `doi_chung.py` đã đóng ở lượt ấy. |

Tôi đã kiểm cả chín băm đặc tả lịch sử trong mục 10. Chúng đều khớp blob và `doi_tuong` của verdict tương ứng.

**Gợi ý vá**

- Sửa mục 1 và mục 7, ghi rõ 18 JSON tiền nhiệm cộng hai JSON wp2211.
- Dùng bộ ba packet, lượt, finding khi dẫn F39 và F43. Phân biệt lỗi tiêu chí (g) với lỗi script mới.
- Khóa bằng phép liệt kê `git ls-tree` trên từng ref cùng phép đối chiếu ID trong JSON. Thử bỏ tên packet khỏi một tham chiếu F39 lượt 3 để xác nhận phát hiện được sự nhập nhằng.
- Giữ nguyên ID và slug lịch sử. Đổi mã để tránh trùng sẽ làm mất liên kết giữa các lượt.

## BẢNG LỚP

Tôi đọc **21 JSON của bảy packet**, kiểm `_vl_noi_tai` và `_vl_chuyen` thành công, áp Q3 tại từng lần chuyển packet.

Nguồn lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`, `efd25b2`, `25ccf2d`. Lượt hiện tại neo `b89a68b`.

| `class_slug` | Cuối wp2211 | Vào wp2217 | Lượt 1 | Trạng thái |
|---|---:|---:|---:|---|
| `muc-tieu-va-pham-vi` | 2 | 2 | **3** | F46 P2 mở |
| `moc-do-va-bo-dem` | 5 | 2 | **3** | F39 P3 mở |
| `phan-chung-kiem-tra-chung` | 5 | 2 | 2 | F45 chuyển #2201 |
| `doi-chung-va-do-phu-r1` | 2 | 2 | 2 | Không phát sinh |
| `don-thu-muc-tam` | 2 | 2 | 2 | Không phát sinh |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | Giữ #2197 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | Ngoài phạm vi |
| `neo-so-xet-lai-cach-lam` | 1 | 0 | 0 | Không kế thừa |
| `dieu-kien-dung-som` | 0 | 0 | 0 | Không kế thừa |
| `ke-thua-lop` | 0 | 0 | 0 | Không kế thừa |

Mục 7 khai đúng tập **10 lớp kế thừa**. Hai finding mở thuộc hai lớp cũ, với sáu biểu hiện đã nêu.

Phép kiểm đóng lớp F46 là đối chiếu đầy đủ định danh hợp đồng. Phép kiểm đóng lớp F39 là đối chiếu từng số hạng và nguồn dẫn với đúng blob, verdict và lượt review.

### Hội tụ và điều kiện dừng

| Packet | Lượt 1 → 2 | Lượt 2 → 3 |
|---|---:|---:|
| wp2206 | 0/5 | 2/5 |
| wp2210 | 1/2 | 0/3 |
| wp2211 | 1/3 | 0/2 |
| wp2217 | N/A | N/A |

Hai lớp mở đều đạt lần xuất hiện thứ ba. Theo ADR-0069 Q4 mục 2, cần mục sổ `xet_lai_cach_lam` mới neo lượt này, với hai dòng kết quả tương ứng.

```text
lop=muc-tieu-va-pham-vi loai=dac_ta luot=1
lop=moc-do-va-bo-dem loai=dac_ta luot=1
```

Chưa chạm dừng cứng. Đây là lời gọi Codex thứ nhất trên revision 1 theo bản giao việc.

## TỰ ĐO

### 1. Định danh và môi trường

| Thuộc tính | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2217-spec-r1` |
| Reviewed SHA | `b89a68bc1459fa84c7a8c371bda66c7a6be5d546` |
| Reviewed tree | `1df157bace297b9cd28c200df3c95c9e89fe0fad` |
| Immutable base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| `origin/master` cục bộ | `f2745ad606ee57d4f5b1373d442837b263d1bc08` |
| Spec blob | `acce2981ecbea78e4c9adaca90bb21a5f96a6beb` |
| SHA-256 blob và bản tại máy | `3b3ba9f33e978ed6737486c12cedbf4a65ad19991d54ac3a7fca6fa11dfe6071` |
| Trạng thái | `proposed`, chưa đóng băng, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `fdd89397564649e2bb48b12f961e7481` |
| Model family | `openai` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ biên nhận đang chạy |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được xử lý chỉ đọc |

Đã kiểm base là tổ tiên của HEAD và `origin/master`. Ba tệp mã được giao đọc không đổi giữa base và HEAD.

Review độc lập trên hai trục Spec và Standards/Security. Không đăng GitHub, không tự cấp assurance hoặc quyền land.

### 2. Lượt nền và ba tệp kỳ vọng

Chạy `python3 "$DO/tt_manh.py" k2g2156_` trên clone sạch của base.

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=22 dot_bien=34 luot=34
```

| Phép so mục 5 | Rc | Dòng nội dung lệch | Tổng dòng stdout của diff |
|---|---:|---:|---:|
| (a) Bản kê | 1 | 87 | 94 |
| (b) Đỏ | 0 | 0 | 0 |
| (c) Tên `ok` | 1 | 34 | 37 |

Số 87/0/34 khớp cách đếm các dòng bắt đầu bằng `<` hoặc `>` của `dung_ky_vong.py`.

Dựng lại từ log nền tự đo trong thư mục riêng, script rc 0. Cả ba phép `cmp` trả rc 0.

- `ky_vong_ke.txt` có 41 ca, 64 đột biến, 64 dòng đối chứng, mỗi dòng đủ ba ID, không có đối chứng vắng.
- `ky_vong_do.txt` có đúng hai dòng đỏ cũ.
- `ky_vong_ok.txt` có 62 tên, gồm 30 cũ và 32 mới.

### 3. Mô phỏng M1 và A1–A20

Tôi dựng bản mô phỏng trên mã base trong clone tạm, dùng `_c1106`, `_k2g_chay`, `_legacy_main` và bộ chạy mảnh hiện hành.

Ký hiệu **Đ** là rc 0, có chuỗi đạt và vắng `K2 CI`. **W** là rc 12, có `K2 CI` và `tệp workflow đã đổi trên master`. **B** là rc 12 với đúng thông báo vắng workflow tại `base.sha`.

| Ca | Kết quả từng lượt | Cặp đột biến–đích đổi màu |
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
| **Tổng** | **28/28 lượt** | **42/42** |

Các đối chứng đáng chú ý:

- A9 cho đúng ma trận giết theo từng lượt của `bo_graft_file`, `uu_tien_graft_thua_ke`, `bo_sach`.
- A10 phân biệt được thay cây và thay cha. `bo_sach_p`, `bo_sach_q` chỉ đổi màu ở lượt thay cha.
- A12 dưới `bo_kiem_goc` vẫn rc 12 nhưng mất `phai2` mong đợi.
- A13(ii) bắt `danh_sach_cu` và `bo_sach_tip`.
- A18 dưới `bo_sach_ls_remote` vẫn có thể rc 12 do K0. Dòng K2 biến mất ở cả hai lượt, nên `_k2g_chay` bắt đúng.
- A19(i) sống dưới `chi_giu_mot_chu_so`, A19(ii) chết tại `ls-remote`. A20 sống dưới `chi_giu_chi_so_0`.

Lần dựng thử đầu của tôi gặp lỗi chuyển nhánh sau khi đổi mode ở A5. Tôi bỏ bước chuyển nhánh thừa và đo lại trong clone mới. A7 được kiểm riêng thêm với `v.md` đúng hình đồ thị `d1`.

### 4. Tám điều kiện mục 5 và R1

| Điều kiện | Kết quả trên M1 mô phỏng |
|---|---|
| (a) | Diff rc 0, rỗng |
| (b) | Diff rc 0, rỗng |
| (c) | Diff rc 0, rỗng |
| (d) | `nền: 41/41 đạt · BỎ QUA: 0` |
| (e) | `TỔNG: 2 lỗi` |
| (f) | `TT_MANH: rc=1 ca=41 dot_bien=64 luot=64` |
| (g) | Rc 0, 19/19, 31/31 `ok`, diff rc 0 |
| (h) | Rc 0, `nen=SONG,SONG dot_bien=SONG,GIET` |

R1 khớp. Bốn đột biến cũ đổi mỏ neo đều có `ok`. Hai đột biến đỏ nguyên trạng là `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

Rc 1 của lượt chung được giữ nguyên. Tám điều kiện nghiệm thu của phép mô phỏng đều đạt theo định nghĩa mục 5.

### 5. Môi trường dựng sẵn và phản chứng độc lập

`bash "$DO/moi_truong_sach.sh" <thư mục mới>` trả rc 0 với cấu hình Git toàn cục và hệ thống cô lập. Lần đầu dùng cấu hình máy gặp lỗi ký commit fixture, rc 128.

| Cơ chế | Thừa kế | Dựng sẵn |
|---|---|---|
| Graft ở gốc | 1 | 2 |
| Graft ở worktree/sub | 1 | 2 |
| Graft ngoài kho | 1 | 2 |
| Replace cha M | 1 | 2 |
| Replace và `core.useReplaceRefs=true` | — | 2 |
| Replace B | Cây thay thế | Cây thật |
| `GIT_SHALLOW_FILE` | true, 1 | false, 2 |
| `GIT_NAMESPACE` | B | M |
| `GIT_DIR` | B | M |

**Phản chứng độc lập thứ nhất.** Trên đồ thị B → U → M tự dựng, B=`7354170e0a85`, M=`a66947c11427`, tôi dùng `url.*.insteadOf` qua `GIT_CONFIG_GLOBAL` và qua `GIT_CONFIG_PARAMETERS` riêng biệt. Cả hai làm M1 đọc tip B và K2 trả rc 0. Bỏ cấu hình thì đọc M, chặn rc 12. Trường hợp này thuộc #2197.

Đặt riêng `GIT_COMMON_DIR` trỏ bản sao có origin tip B làm Git thừa kế đọc B. M1 vẫn đọc M và chặn rc 12. Đặt đồng thời thêm `GIT_OBJECT_DIRECTORY`, `GIT_GLOB_PATHSPECS`, `GIT_NOGLOB_PATHSPECS` vẫn cho kết luận đúng. Tệp `.git/shallow` thật bị chặn với rc 12.

**Phản chứng độc lập thứ hai.** Bỏ riêng `GIT_SSH_COMMAND` hoặc `GIT_CONFIG_PARAMETERS` khỏi danh sách cho phép. Mỗi biến thể vẫn đạt 20/20 ca, 28/28 lượt. Với cấu hình thay URL qua `GIT_CONFIG_PARAMETERS`, bỏ biến này làm kết luận riêng của K2 đổi từ rc 0 sang rc 12.

Đây là giới hạn độ phủ từng tên biến đã khai tại mục 8. Các đột biến cụ thể trong bảng vẫn bị bắt.

### 6. Các phép đo bổ sung

| Phép đo | Trạng thái | Bằng chứng |
|---|---|---|
| `k2_giao.py` | `passed` | Bốn lần rc 0, 2.250 bộ, giao lệch 0, lệnh gộp lệch 446 |
| `k2_lich_su.py` trên base | `passed` | Rc 0, 150 commit gộp, 50/17/17, 33 lệch |
| `k2_canh.py` | `passed` | Rc 0, 30/30, 16 đột biến đổi màu |
| `doi_chung.py --tu-kiem` | `passed` | Rc 0, 8/8 |
| `don_g.sh` | `passed` | Rc 0, giữ mã thoát 0/1/12, còn 0 thư mục |
| Ruff pin/probe | `passed` | `loi_ruff_ci()` trả 3 hợp đồng, 0 lỗi |
| Ruff bare `--no-cache --select F` | `failed` | Rc 1, đúng 16 lỗi nền đã khai |
| `git diff --check 25ccf2d HEAD` | `passed` | Rc 0 |
| `git diff --check f99f9a6 HEAD` | `failed` | Rc 2, khoảng trắng cuối dòng 273 của báo cáo wp2206 lượt 1, ngoài thay đổi wp2217 |
| Ca bỏ qua trong lượt tập trung | `skipped` | 0 |
| CI sản phẩm, selftest đầy đủ, Windows, full mutant audit | `not_run` | Chưa tới giai đoạn nghiệm thu mã |
| Ruleset và comment GitHub hiện hành | `not_measured` | Review offline trên refs được giao |

### 7. Windows và giới hạn nghiệm thu

Áp ADR-0060 M3 theo thứ tự.

1. Không thuộc làn lưu trữ M8.
2. Diff chứa `don_g.sh`, `moi_truong_sach.sh`. Write set mã dự kiến cũng chạm `.claude/dev/**`.

**Windows = `required`**, dừng tại bước 2. `_phan_loai_windows` trả cùng kết quả trên cả hai phạm vi `HEAD^..HEAD` và `f99f9a6..HEAD`.

M9 yêu cầu `full_mutant_audit` cho phạm vi mã dự kiến. Không lấy hai phép chưa chạy này làm finding của review đặc tả.

R2 chưa đo trên mã thi công. Các OID khai ADR-0053 và ADR-0055 đều qua ba phép kiểm trên lịch sử `origin/master` cục bộ.

### 8. Tính toàn vẹn và dọn dẹp

HEAD, tree, băm đặc tả, băm index và băm nội dung tracked đầu/cuối trùng nhau. Trạng thái tracked, untracked, ignored và diff đều sạch. Đây là quan sát tại hai mốc.

Đã dọn toàn bộ bản sao và fixture do lượt review tạo. `/tmp/.git` là thư mục rỗng chỉ đọc có sẵn từ trước lượt review, được giữ nguyên. Không sửa checkout, không push, không đăng GitHub.

## VERDICT

Tệp `/tmp/wp2217-d1/dac_ta-1.json` đã được ghi theo `verdict_lop.v1`. Trường `doi_chieu` rỗng đúng Q5 cho lượt đầu của packet mới. Phần đối chiếu predecessor được ghi trong báo cáo này.

SHA-256 `40d42d879e74da9cd3d859bcd9dc60443112f88f0b865ad3c068d800b941dcf2`.

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2217-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2217 dac_ta-1 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
