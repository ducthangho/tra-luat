# REVIEW ĐẶC TẢ wp2217 r2 — Lượt 2

**Đề nghị `request_changes`.** Còn 0 P0, 0 P1, 0 P2 và 1 P3 thuộc một lớp.

F46 đã đóng. F39 còn ba biểu hiện liên quan đến nguồn lịch sử và phạm vi kiểm tra của K1. M1 cho kết luận đúng trên các đồ thị đã đo trong phạm vi bảo đảm. Cả 42/42 cặp đột biến–ca đích đều đổi màu.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đặc tả lượt trước tại `b89a68bc1459fa84c7a8c371bda66c7a6be5d546`, hồ sơ review tại `7c768e1a905987d2678a47ec701f90384724a038`.

Đã chạy `git diff b89a68b HEAD -- ops/specs/wp2217.md`, rc 0.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F46 P2 | **ĐÃ VÁ THẬT** | H1, khai báo đầu tệp, Packet Issue và YAML thống nhất wp2217 r2. Hai phản chứng thay riêng `packet_id` và `revision` đều bị phép đối chiếu phát hiện. |
| F39 P3 | **VÁ SINH LỖI MỚI** | Đã sửa số JSON, nguồn F39 và nguyên nhân dừng của wp2210. Vẫn gán sai F38 lượt 1 cho `doi_chung.py`. Câu mới về R3 ở mục 7 và K1 ở mục 10 khai sai phạm vi của phép kiểm. |

### F46 — Định danh hợp đồng

Tôi đọc YAML bằng `yaml.safe_load` từ blob đã kiểm băm.

| Nguồn | r1 | r2 |
|---|---|---|
| H1 | wp2217 r1 | wp2217 r2 |
| Khai báo đầu tệp | wp2217 r1 | wp2217 r2 |
| Packet Issue | #2217 | #2217 |
| YAML hợp đồng | wp2211 r3 | wp2217 r2 |

`revision` trong YAML r2 có kiểu số nguyên. Đủ 23 ID nghiệm thu A1–A20, R1–R3. Đúng hai đường dẫn write set. Classifier xác nhận `sensitive`.

Đo `_spec_merge` với `spec_ref` ghim đúng blob r2.

| Lease mô phỏng | Kết quả |
|---|---|
| wp2217 r2 | Nhận đúng blob |
| wp2211 r2 | `spec packet_id không khớp lease` |
| wp2217 r1 | `spec revision không khớp lease` |

Định danh của hợp đồng hiện tại đã thống nhất. Phạm vi cưỡng chế của K1 được xét riêng ở F39.

### F39 — Các biểu hiện đã đóng

- Sáu packet trước wp2211 có 18 JSON. Cộng hai lượt đầu wp2211 được 20 JSON tại thời điểm review lượt 3.
- Các tham chiếu F39, F43 đã phân biệt packet và lượt.
- `kiem_r3_log.py` xuất hiện từ wp2211 r2 tại `98184b6`.
- Nguyên nhân dừng wp2210 r3 là F41 của tiêu chí (g).
- Cả 10 băm đặc tả lịch sử ở mục 10 khớp blob Git và `doi_tuong` của verdict tương ứng.

### Kiểm mục sổ lượt 1 theo Q6

Đã đọc trực tiếp [mục sổ 8250211819](https://github.com/ducthangho/tra-luat/issues/2217#issuecomment-8250211819) và [bản chiếu 8250211407](https://github.com/ducthangho/tra-luat/issues/2217#issuecomment-8250211407), rồi đọc lại toàn bộ bình luận của Issue #2217 trước khi kết thúc.

| Vế Q6 | Kết quả |
|---|---|
| YAML và kiểu dữ liệu | Đạt. Một khối YAML, đúng 12 khóa, SHA và băm trong nháy kép, khớp hồ sơ r1 |
| `kiem_e` | Đạt. Đủ E1–E5, đều `khong` |
| Neo lớp và lượt | Đạt. Đủ hai slug, cùng `loai=dac_ta luot=1` |
| Thời gian | Đạt. `09:30:23Z` < `09:33:25Z` < `09:47:48Z`. `created_at = updated_at` |
| Chưa bị bác | Đạt. Không có dòng đầu `bac:` trong hai bình luận |

**Q6 đạt 5/5.**

## FINDINGS

### F39 — P3 — `moc-do-va-bo-dem`

**Lời khai về nguồn và thời điểm thực hiện phép kiểm còn lệch hiện vật.**

Vị trí `ops/specs/wp2217.md:385–388,481–482`.

#### Biểu hiện 1 — F38 lượt 1 của wp2210

Mục 7 gắn `doi_chung.py` với F38 lượt 1–2.

| Phép đo | Rc | Kết quả |
|---|---:|---|
| `git cat-file -e a211138:ops/specs/wp2210/do/doi_chung.py` | 128 | Vắng ở r1 |
| `git cat-file -e 81a7a12:ops/specs/wp2210/do/doi_chung.py` | 0 | Có ở r2 |

`git log --diff-filter=A` xác định commit thêm script là `81a7a1287e7c63a34cfb28f42f30af3a91895207`.

Đặc tả wp2210 r1 dòng 227–232 và báo cáo lượt 1 dòng 64–91 xác nhận F38 khi ấy là đối chứng A19(ii) không được chạy sau khi lượt (i) ném `AssertionError`. Đến r2 mới tách A20 và bổ sung script đối chứng.

#### Biểu hiện 2 — R3 của wp2211 r1

Câu mới ở mục 7 ghi “F45 lượt 1 của `wp2211` khi R3 chưa đọc log”.

Đọc `git show 521ab12:ops/specs/wp2211.md`, dòng 344–348, thấy điều kiện (ii) đã yêu cầu log job gom có dòng `GOM: ĐẠT`.

Đọc bản `98184b6`, dòng 346–353, xác nhận r2 bổ sung điều kiện (iv) đọc log thô của đủ 16 job mảnh.

Điểm phân biệt lịch sử là **log job gom** và **log thô từng mảnh**.

Khoảng hở F45 đã được khai tại mục 8 và chuyển sang #2201. Tôi giữ nguyên quyết định thu hẹp R3.

#### Biểu hiện 3 — Thời điểm K1 kiểm định danh

Mục 10 ghi khi cấp lease, `_spec_merge` của K1 đối chiếu `packet_id` và `revision` với lease.

Đối chiếu mã base cho thấy:

- `.claude/dev/packet_loop.py:4110,4130` gọi K1 trong `cmd_kiem_merge`.
- Dòng 3749–3759 trả ngay `blob(h)` nếu lease thiếu `spec_ref`.
- Dòng 3791–3795 đối chiếu định danh trên nhánh có `spec_ref`.
- `.github/workflows/ops-publish-lease.yml:212,224` gọi `ops/lease_publish.py kiem-github` và `check`.

Tôi thử ba lease tổng hợp trên bản sao cục bộ.

| Biến thể | `lease_publish.py check` | `_spec_merge` có `spec_ref` | `_spec_merge` thiếu `spec_ref` |
|---|---:|---|---|
| Đúng định danh | 0 | Nhận blob | Nhận blob |
| Sai riêng packet | 0 | Từ chối | Nhận blob |
| Sai riêng revision | 0 | Từ chối | Nhận blob |

Không cấp lease thật trong phép đo này.

Ngoài ra, K1 che vùng code fence khi đọc định danh. Việc đối chiếu YAML hợp đồng của người soạn vẫn cần được giữ riêng.

#### Đề xuất vá theo lớp

Sửa lời khai ở mục 7 và mục 10 theo cùng một nguyên tắc. Mỗi khẳng định về phép đo cần gắn với đúng phiên bản, hiện vật, điều kiện kích hoạt và dữ liệu thực sự được đọc.

- Gắn F38 lượt 1 wp2210 với đối chứng A19(ii), F38 và F40 lượt 2 với `doi_chung.py`.
- Ghi rõ wp2211 r1 đã đọc log job gom, từ r2 mới kiểm log thô từng mảnh.
- Phân biệt đối chiếu bốn nguồn của người soạn với K1 tại `kiem-merge` trên lease có `spec_ref`.

Phép kiểm đóng lớp là đối chiếu từng nguồn bằng `git cat-file`, `git show`, hồ sơ finding và thử cả hai nhánh có hoặc thiếu `spec_ref`. Giữ nguyên phạm vi M1, R3 và các khoản nợ đã được chủ kho quyết định.

## BẢNG LỚP

Đã đọc và kiểm cấu trúc, chuyển tiếp của **22 JSON**. Nguồn lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`, `efd25b2`, `25ccf2d`, `7c768e1`.

Áp Q3 tại từng lần chuyển packet. Mỗi lớp trong một lượt chỉ tăng một lần.

| `class_slug` | Cuối wp2211 | Vào wp2217 | Lượt 1 | Lượt 2 | Trạng thái |
|---|---:|---:|---:|---:|---|
| `muc-tieu-va-pham-vi` | 2 | 2 | 3 | 3 | F46 đóng |
| `moc-do-va-bo-dem` | 5 | 2 | 3 | **4** | F39 P3 mở, ba biểu hiện |
| `phan-chung-kiem-tra-chung` | 5 | 2 | 2 | 2 | F45 thuộc #2201 |
| `doi-chung-va-do-phu-r1` | 2 | 2 | 2 | 2 | Không phát sinh |
| `don-thu-muc-tam` | 2 | 2 | 2 | 2 | Không phát sinh |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | 2 | Giữ #2197 |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `neo-so-xet-lai-cach-lam` | 1 | 0 | 0 | 0 | Không kế thừa |
| `dieu-kien-dung-som` | 0 | 0 | 0 | 0 | Không kế thừa |
| `ke-thua-lop` | 0 | 0 | 0 | 0 | Không kế thừa |

Đúng 10 lớp kế thừa. Không có lớp mới hoặc lớp tái mở.

### Hội tụ và điều kiện dừng

| Packet | Lượt 1 → 2 | Lượt 2 → 3 |
|---|---:|---:|
| wp2206 | 0/5 | 2/5 |
| wp2210 | 1/2 | 0/3 |
| wp2211 | 1/3 | 0/2 |
| wp2217 | **1/2** | N/A |

Tỷ lệ đóng lớp là 50%. Chưa chạm dừng cứng theo Q4. Lượt này có vá P2, nên chưa áp điều kiện dừng của vòng vá riêng P3.

Đây là lời gọi Codex thứ hai của wp2217, lần thứ nhất trên r2. Đã sử dụng 1/2 lời gọi trên revision hiện tại và 2/3 revision đã qua review.

Lớp `moc-do-va-bo-dem` lên lần thứ tư. Trước khi tiếp tục vá, phiên điều phối cần xét lại cách làm và ghi mục sổ mới theo Q6.

```text
lop=moc-do-va-bo-dem loai=dac_ta luot=2
```

Tôi không đăng mục sổ lên GitHub theo phạm vi được giao.

## TỰ ĐO

### 1. Định danh và môi trường

| Thuộc tính | Giá trị |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2217-spec-r1` |
| `reviewed_sha` | `5154a211ee37954714661dccc47f9a8ecf3e91e4` |
| Tree | `1ee5de7548355691e842a66f85406b1ba91c0402` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| `origin/master` cục bộ | `f2745ad606ee57d4f5b1373d442837b263d1bc08` |
| Blob đặc tả | `5b16ef2fe8a12d0d0f575827c0ee50ad55146a7e` |
| SHA-256 đặc tả | `d6bb1c0a4d232fb5a50f79f018b89c4a16bb1bd95f33cea80ea1c22044c1cd0c` |
| Trạng thái | `proposed`, chưa có generation thi công |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `719985808bae40ccb953dc1728a70c59` |
| Model family | `openai` |
| Model và effort từ biên nhận hoàn tất | `KHONG_DO_DUOC` trong lúc run đang chạy |
| Sandbox thực tế | `workspace-write`, checkout được xử lý chỉ đọc |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |

Đã kiểm băm trước khi đọc đặc tả. Base là tổ tiên của HEAD và `origin/master`. Hai đường dẫn write set là `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`.

### 2. Mã nền và ba tệp kỳ vọng

Chạy trên clone sạch của base.

```bash
python3 "$DO/tt_manh.py" k2g2156_
```

Rc 1, đúng hai đột biến đỏ đã khai.

```text
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=22 dot_bien=34 luot=34
```

| Phép đối chiếu mục 5 | Rc nền | Dòng lệch nền | Rc mô phỏng M1 | Dòng lệch M1 |
|---|---:|---:|---:|---:|
| (a) `ky_vong_ke.txt` | 1 | 87 | 0 | 0 |
| (b) `ky_vong_do.txt` | 0 | 0 | 0 | 0 |
| (c) `ky_vong_ok.txt` | 1 | 34 | 0 | 0 |

Ba lệnh `diff` được chạy nguyên mẫu mục 5. Dựng lại ba tệp kỳ vọng bằng `dung_ky_vong.py` với log nền tự đo, cả ba `cmp` trả rc 0.

### 3. Mô phỏng M1 và A1–A20

Dựng lại M1, các fixture và đột biến trong bản sao tạm của base. Giữ `_k2g_chay`, bộ chấm và trình chạy mảnh hiện hành.

Tách từng lượt con khi kiểm nguyên nhân đổi màu để quan sát cả các lượt sau lần `AssertionError` đầu.

| Ca | Lượt nền | Kết quả nền | Cặp đột biến–ca đổi màu |
|---|---:|---|---:|
| A1 | 1 | Đạt | 1/1 |
| A2 | 1 | Chặn | 1/1 |
| A3 | 1 | Chặn | 1/1 |
| A4 | 1 | Đạt | 1/1 |
| A5 | 1 | Chặn | 1/1 |
| A6 | 1 | Chặn | 1/1 |
| A7 | 1 | Chặn | 1/1 |
| A8 | 1 | Đạt | 1/1 |
| A9 | 3 | Chặn cả ba | 3/3 |
| A10 | 2 | Chặn cả hai | 5/5 |
| A11 | 1 | Chặn | 5/5 |
| A12 | 1 | Vắng workflow tại B | 1/1 |
| A13 | 2 | Chặn cả hai | 5/5 |
| A14 | 2 | Đạt cả hai | 2/2 |
| A15 | 2 | Chặn cả hai | 2/2 |
| A16 | 1 | Đạt | 1/1 |
| A17 | 1 | Chặn | 1/1 |
| A18 | 2 | Chặn cả hai | 5/5 |
| A19 | 2 | Đạt cả hai | 3/3 |
| A20 | 1 | Đạt | 1/1 |
| **Tổng** | **28** | **28/28 đúng** | **42/42** |

Phép kiểm riêng chạy 70 lượt con dưới đột biến, rc 0.

- Chín lượt đạt trả rc 0, có chuỗi `ĐỦ ĐIỀU KIỆN MERGE trên`, không có `K2 CI`.
- Mười tám lượt chặn trả rc 12, có `K2 CI` và `tệp workflow đã đổi trên master`.
- A12 trả rc 12, có `K2 .github/workflows/ci.yml vắng tại base.sha`.

Một số đối chiếu phân biệt được cơ chế ngay cả khi rc giữ nguyên:

| Ca | Bằng chứng |
|---|---|
| A9 | `bo_graft_file` đổi màu ở i, ii. `uu_tien_graft_thua_ke` đổi màu ở iii |
| A10 | `bo_sach_ban` bị bắt ở i. `bo_sach_p`, `bo_sach_q` bị bắt ở ii |
| A12 | `bo_kiem_goc` vẫn rc 12 nhưng mất thông điệp yêu cầu |
| A13 | Lượt ii bắt được `bo_sach_tip`, `danh_sach_cu` qua thông điệp sai |
| A18 | `bo_sach_ls_remote` vẫn rc 12 nhưng mất thông điệp K2 |
| A19 | `chi_giu_mot_chu_so` bị bắt ở lượt ii, chỉ số 10 |
| A20 | Sống dưới `chi_giu_chi_so_0` với `COUNT=1` |

### 4. Sáu điều kiện (a)–(f), hai lượt (g)–(h) và R1

Chạy trên bản mô phỏng sạch.

```bash
python3 "$DO/tt_manh.py" k2g2156_ k2g2210_
```

Rc 1 theo đúng kết quả dự kiến của bộ chấm.

```text
nền: 41/41 đạt · BỎ QUA: 0
TỔNG: 2 lỗi
TT_MANH: rc=1 ca=41 dot_bien=64 luot=64
```

| Điều kiện | Kết quả |
|---|---|
| (a)–(c) | Ba diff rỗng, rc 0 |
| (d) | 41/41, bỏ qua 0 |
| (e) | Đúng hai lỗi nền |
| (f) | 41 ca, 64 đột biến, 64 lượt |
| (g) | Rc 0, 19/19, `TỔNG: ĐẠT`, 31/31 tên `ok`, diff rỗng |
| (h) | Rc 0, `DOI_CHUNG: rc=0 nen=SONG,SONG dot_bien=SONG,GIET` |

Đếm độc lập được 41 `KE_CA`, 64 `KE_DOT_BIEN`, 64 `KE_DOI_CHUNG`, mỗi dòng ba đối chứng và 0 `KE_DOI_CHUNG_VANG`.

R1 đạt trên mô phỏng. Có 30 tên `ok` cũ, gồm bốn đột biến đổi mỏ neo, và 32 tên `ok` mới. Hai đột biến đỏ giữ nguyên là `k2g2156_bo_loc_event` và `k2g2156_bo_schema_prs`.

### 5. Môi trường Git và phản chứng độc lập

`bash "$DO/moi_truong_sach.sh"` hoàn tất rc 0 sau khi cô lập cấu hình ký commit của môi trường. Lần dựng ban đầu trả rc 128 vì không ký được commit.

Cả chín phép đo khớp đặc tả. Graft và replace bị vô hiệu hóa, số commit từ 1 trở về 2. `core.useReplaceRefs=true` vẫn cho 2. Shallow giả chuyển từ `true` về `false`. Namespace và `GIT_DIR` giả chuyển tip từ B về M.

**Phản chứng 1 — Kênh cấu hình Git.**

Dựng hai bare repository cục bộ và đồ thị B → U → M, trong đó U đổi workflow rồi M hoàn nguyên. Dùng `GIT_CONFIG_SYSTEM` chứa `url.*.insteadOf` để chuyển `origin` sang bare có tip B.

| Biến thể | Tip đọc được | Rc K2 |
|---|---|---:|
| M1 bình thường | `33f9adb3f0f3` | 12 |
| M1 với cấu hình hệ thống | `0f96cb0a09ce` | 0 |
| Bỏ riêng `GIT_CONFIG_SYSTEM` khỏi danh sách cho phép | `33f9adb3f0f3` | 12 |

Đây là phản chứng thuộc #2197, đúng ranh giới chủ kho đã quyết định.

**Phản chứng 2 — Độ phủ từng vế.**

| Đột biến độc lập | A1–A20 |
|---|---|
| Bỏ riêng `GIT_CONFIG_SYSTEM` khỏi danh sách cho phép | 20/20 vẫn đạt |
| Bỏ riêng `sach=True` tại `cat-file` | 20/20 vẫn đạt |

Cả hai phù hợp giới hạn đã khai ở mục 8.

Thử thêm mười biến `GIT_*` ngoài danh sách cho phép, gồm `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_PREFIX`, `GIT_QUARANTINE_PATH`, `GIT_SHALLOW_FILE`, `GIT_GRAFT_FILE`, `GIT_CEILING_DIRECTORIES`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`. Cả mười giữ đúng tip M và kết luận chặn rc 12. Kho nông thật trả rc 12 với thông điệp không đo được.

Chưa tìm được phản chứng làm M1 kết luận sai trong phạm vi bảo đảm.

### 6. Đồ thị, R3 và hiện vật

| Phép đo | Rc | Bằng chứng |
|---|---:|---|
| `k2_canh.py` | 0 | 30/30, cả 16 đột biến mô phỏng đổi màu |
| `k2_giao.py` | 0 | 2.250 bộ dữ liệu, P∩Q đúng toàn bộ, lệnh gộp lệch 446 |
| `k2_lich_su.py` trên base | 0 | 150 commit, nền chặn 50, luật chặn 17, tip khác B ở 17, lệch 33 |
| `doi_chung.py --tu-kiem` | 0 | 8/8 |
| `don_g.sh` | 0 | Giữ rc 0, 1, 12, không dư thư mục |
| Đối chiếu mục 9 | 0 | 23/23 hiện vật và mốc thời gian khớp |

Mô phỏng R3 với bộ chia và gom hiện hành xác nhận đủ 16 mảnh, 41 ca K2, loại hai `CA_DAI`. Bộ gom vẫn có thể nhận A11 bị `BoQua`, hoặc sổ ca và kết quả cùng thiếu hay đổi tên A11. Thiếu hẳn một mảnh thì bị phát hiện.

Đây là bằng chứng cho giới hạn đã khai của R3. Không mở lại F45.

### 7. Gate và Windows

| Phép kiểm | Trạng thái | Rc và bằng chứng |
|---|---|---|
| `git diff --check b89a68b HEAD` | `passed` | 0 |
| `git diff --check 25ccf2d HEAD` | `passed` | 0 |
| `git diff --check f99f9a6 HEAD` | `failed` | 2, khoảng trắng thừa kế tại `ops/specs/wp2206/review/dac_ta-1-codex-stdout.md:273` |
| Ruff pin/probe `loi_ruff_ci()` | `passed` | 0, ba hợp đồng, không lỗi |
| `python3 -m ruff check --no-cache --select F --output-format concise` trên hai tệp mã nền | `failed` | 1, đúng 16 lỗi nền gồm 3 F841, 8 F401, 2 F541, 3 F811 |
| Lượt tập trung mô phỏng | `passed` | Đủ (a)–(h), hai đột biến đỏ nền đã ghi riêng |
| Ca bị bỏ qua trong lượt tập trung | `skipped` | 0 |
| R2 trên mã thi công, CI thật, Windows, `full_mutant_audit`, selftest phát hành | `not_run` | Ngoài lượt review đặc tả |
| Model/effort và rc cuối của launcher | `not_measured` | Biên nhận run chưa hoàn tất |

**Windows theo ADR-0060 M3 — `required`.**

1. Phạm vi packet không thuộc làn lưu trữ M8.
2. Diff của packet chạm `don_g.sh`, `moi_truong_sach.sh`. Write set mã dự kiến thuộc `.claude/dev/**`. Bước 2 khớp, dừng phân loại.
3. Riêng diff `7c768e1..HEAD` chỉ sửa Markdown nên classifier trả `not_required` cho phạm vi hẹp ấy.

Phân loại toàn packet giữ `required`. M9 áp dụng khi review mã thi công.

### 8. Tính toàn vẹn checkout

Snapshot đầu và cuối khớp HEAD, tree, tracked, untracked, ignored, diff, index và nội dung hiện vật.

| Thành phần | SHA-256 đầu và cuối |
|---|---|
| Diff và cached diff | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `.git/index` | `14dce3dbbb73aa78a612a16c2289a5dfd0391d5fbc2a64d555ee714ed7bad103` |
| `git ls-files -s` | `650695e51457da7996c021f7e415bf98a2fe0d7cadbcf93b715573f09aca176c` |
| Tổng hợp hiện vật wp2217 | `1c2b936c28ce5529344ec43528c19067011d4ae38014dd02dae46badb42399ed` |

Không có delta quan sát được giữa hai mốc. `.codex/` đã hiện diện trong danh sách ignored từ đầu.

Đã dọn toàn bộ bản sao và chương trình mô phỏng tạm do tôi tạo. `/tmp/.git` là thư mục rỗng, chỉ đọc, có sẵn từ đầu trong sandbox. Tôi giữ nguyên thư mục đó. Không sửa repository và không đăng GitHub.

## VERDICT

Đã ghi `/tmp/wp2217-d2/dac_ta-2.json`.

- Schema `verdict_lop.v1`
- `ket_luan` = `changes_requested`
- `luc` = `2026-12-31T09:47:48Z`
- SHA-256 bản ghi `2b82d963cf75df37746b466507b2f065b409bb4d4a29d89b8eba8eb6afba28b0`

Lệnh nguyên văn theo yêu cầu:

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2217-d2/dac_ta-2.json
```

Rc 12.

```text
kiem-verdict: lượt hiện tại: luot 2 cần --truoc (tệp lượt liền trước cùng loai)
```

Đã chạy thêm lệnh đầy đủ theo luật chuyển tiếp của validator:

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2217-d2/dac_ta-2.json \
  --truoc ops/specs/wp2217/review/verdict_lop/dac_ta-1.json
```

**Rc 0.**

```text
kiem-verdict HỢP LỆ: wp2217 dac_ta-2 ket_luan=changes_requested
```

F46 đã đóng bằng bằng chứng độc lập. F39 còn mở ở mức P3, chưa có miễn neo SHA. Đề nghị sửa ba lời khai thuộc cùng lớp trước khi đóng băng đặc tả.

KET_LUAN: request_changes
