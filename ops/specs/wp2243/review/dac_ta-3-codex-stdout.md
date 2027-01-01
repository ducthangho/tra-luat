# ĐỐI CHIẾU LƯỢT TRƯỚC

**Review đặc tả wp2243 r3, lượt 3 — request_changes.** Còn hai finding P2 và một finding P3. Cả hai lớp đang mở đều lên lần xuất hiện thứ năm. Packet chạm điều kiện dừng cứng của ADR-0069.

| Định danh | Giá trị đã kiểm |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2243-spec-r1` |
| `reviewed_sha` | `ad0dd9e17e716bc53e858a12ad7da7f672d043d7` |
| Tree | `6022acfa94d7771c78f55fe37795569c519ca89b` |
| Spec SHA-256 | `8205bb5e70e2aa0739d44ea390dc2fb72f7fa3e7279f6435f7918c12dc0377a6` |
| Base đã review | `a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43` |
| Master lúc soạn | `b890a24b26be7a3602904ea2f1eb4107c1aed50e` |
| Revision | 3, `proposed`, chưa đóng băng |
| Review Class | `sensitive`, E5 |

Đã kiểm băm trước khi đọc đặc tả. Đã đối chiếu r2 `fc46e23205915160846090254f68349aa9c909ae`, hồ sơ lượt 2 tại `d723789e2f40c9c328387d4ba6bb36d06d4abf3e` và hồ sơ wp2232 tại `a628956a9b50771b124ebc04d82018e4aa9db0e8`.

## F49 — VÁ HỜ — `doi-chung-va-do-phu-r1`

Đã dựng được A8(ii) bằng `_k2g_chay` hiện có.

Trong lần gọi `doi` trước khi tạo H, dựng T, V, R và commit gộp J có cha thứ nhất T, cha thứ hai R. Tách HEAD tại J và đặt master cục bộ tại R trước khi `_c1106` đẩy master và tạo nhánh PR. Trong lần gọi `doi` sau khi tạo H, tiến master từ R tới M.

Đã kiểm trực tiếp cha của J và các tập bằng `git rev-list`.

| Phép đo | M1 đúng | Q giữ `--exclude-first-parent-only` |
|---|---|---|
| P | V, R, M | V, R, M |
| Q | M | V, R, M |
| A8(i) | SONG | SONG |
| A8(ii) | SONG | GIET |
| `kiem-merge` tại A8(ii) | 0 | 12 |

Đột biến `chi_P` bị giết ở cả hai lượt. Đột biến mới `q_cha_thu_nhat` chỉ bị giết ở lượt (ii), đúng thiết kế.

Trên H lỗi mô phỏng `f4126310236858e641eaac414be878c5dcb1be3d`, nền đạt 40/41, ba diff trả `0/1/0`, `TT_MANH` trả 1.

Phản chứng lượt 2 đã bị bắt. Hai phản chứng mới dưới đây vẫn vượt qua cả chín điều kiện.

## F52 — VÁ HỜ — `doi-chung-va-do-phu-r1`

Đã tái dựng A1 quên khôi phục `GIT_INDEX_FILE` và A2 chỉ cô lập biến này khi vào `doi`.

| Phép đo | Bản chuẩn | Bản lỗi cũ |
|---|---:|---:|
| Nền tập trung | 41/41 | 41/41 |
| Đột biến tập trung | 68/68 | 68/68 |
| Nền (g) | 19/19 | 19/19 |
| Điều kiện (i), số ID có rc 0 | 19/19 | **18/19** |
| A2 chạy riêng | 0 | 1 |

H lỗi cũ `6279aba78bed852610541a197569619d12ce0873`.

A2 đỏ tại `git add -A`, rc 128. Khối shell của (i) vẫn trả 0, nên phải đọc từng dòng `ID … rc=` như đặc tả yêu cầu.

Phản chứng cũ đã bị bắt. Hai cặp tiền tố lồng nhau vẫn cho phép che lỗi tương tự.

## F51 — ĐÃ VÁ THẬT — `moc-do-va-bo-dem`

Dòng 12–13 đã giới hạn lời khai vào số nền K2 và dẫn tới bảng nguồn từng hiện vật ở mục 9.

Tự đo lại được các kết quả sau.

- `git diff --name-status a1d97f0 b890a24` có 97 đường dẫn, gồm 7 dưới `.agents/skills` và 90 dưới `ops/land`. Khớp nguyên danh sách trong `buoc0_name_status.log`.
- Không có đường dẫn nào thuộc nhóm năm tệp ở mục 8.8.
- Hai cây hiện vật có 17 tệp giống nguyên byte, 2 D, 2 A và 4 M.
- Ba tệp kỳ vọng dựng lại khớp từng byte. Tệp kỳ vọng dòng đỏ dài 0 byte.
- Đã đối chiếu 17 dòng băm lịch sử và giờ UTC của 11 log.

Lỗi quy nguồn của F51 đã đóng. Lớp vẫn mở do F53.

## F50 — ĐÃ VÁ THẬT — `muc-tieu-va-pham-vi`

Giữ kết luận lượt 2 sau khi đo lại trên r3.

| Đăng ký trên base | Sáu rc bước 0 | Diff `packet_loop_test.py` |
|---|---|---|
| Đủ hai | `000000` | +255/−8 |
| Thiếu `bo_full_history` | `000000` | +255/−7 |
| Thiếu `bo_rev_list_wf` | `000000` | +255/−7 |
| Thiếu cả hai | `000000` | +255/−6 |

Cả bốn H có cùng tree `97a7b9fe2eefe2b36273295d4dcd4f2b8a7d8883`.

Đối chứng xoá `bo_loc_pr_k2` làm ba phép `cmp` trả `1/0/1`. Luật dừng tại dòng 432–435 nhất quán với hậu điều kiện mục 4 và phạm vi sửa lỗi thi công.

# FINDINGS

## F49 — P2 — `doi-chung-va-do-phu-r1`

**Vị trí** `ops/specs/wp2243.md` dòng 49–55, 125–128, 211–215, 272–276, 337–343, 366–400.

**Cả chín điều kiện và R1 có thể đạt khi Q bỏ sót commit làm thay đổi workflow.**

Tôi dựng hai thay đổi base từ `b890a24`, trong chính lệnh `rev-list` của `_kiem_phien_ban_wf`. Mô phỏng M1 giữ lại từng giới hạn trong lệnh tính Q. Các đột biến dùng mỏ neo khớp mã mô phỏng và giữ nguyên phép biến đổi được giao.

| Bản | Base mô phỏng | H mô phỏng |
|---|---|---|
| Giới hạn 10 commit | `67dfa579700885f4211d12423645d5405833ed00` | `d684a14656a7297955582f664a81a157945a9c3a` |
| Loại commit trên hai cha | `9b96a54f23249a14701b370e851e10ddd897412a` | `1b70b8bf2d4332e98e945d24a40fdfdb75df6c3d` |

Tree H tương ứng:

```text
53c55300cca3a4b1e9ab921344ab037fce6ed7ef
ac59df50f3c6cc26a6cd3a6550171bf50117d803
```

Cả hai base qua sáu rc bước 0. Cả hai H qua (a)–(i) và R1.

### Biểu hiện 1 — Q bị giới hạn độ dài

Đổi `-n 1` của lệnh cũ thành `-n 10` trên base, chỉnh mỏ neo `bo_full_history` tương ứng. H giữ `-n 10` trong Q.

Dựng master từ B qua U đổi workflow, R khôi phục rồi thêm các commit không đổi workflow. H rẽ từ B. U là commit duy nhất có workflow khác B.

| Số commit trong P và Q đúng | M1 đúng | Q sai |
|---:|---:|---:|
| 9 | 12 | 12 |
| 10 | 12 | 12 |
| 11 | 12 | **0** |
| 30 | 12 | **0** |

Ở độ dài 11 và 30, U biến mất khỏi Q sai. `kiem-merge` in `ĐỦ ĐIỀU KIỆN MERGE`.

### Biểu hiện 2 — Q bỏ commit gộp ba cha

Thêm `--max-parents=2` vào lệnh cũ rồi giữ trong Q. Không cần đổi mỏ neo trên base.

Dựng hai nhánh S, T rẽ trước B. U là commit gộp với ba cha B, S, T và là commit duy nhất đổi workflow. M khôi phục workflow.

| Đại lượng | M1 đúng | Q sai |
|---|---:|---:|
| Số commit P | 2 | 2 |
| Số commit Q | 4 | 3 |
| U thuộc Q | Có | Không |
| `kiem-merge` | 12 | **0** |

Đã chạy riêng cả hai đồ thị qua `_k2g_chay`, gồm chiều có và không đổi workflow. Mỗi đồ thị bắt đúng bản lỗi tương ứng. Cả ba phiên bản đều cho qua khi workflow được giữ nguyên.

Các lượt wp2232 tập trung kiểm phép đo trước lease. A8(ii) mới kiểm cách loại tổ tiên H. A3 kiểm việc bỏ commit gộp trên đồ thị hai cha. Những phép ấy chưa kiểm hai dạng lọc Q nói trên.

**Đề xuất cho packet kế nhiệm.** Khi review mã, đối chiếu trực tiếp hai lệnh tính P và Q với công thức đầy đủ ở mục 4, gồm mọi đối số lọc và giới hạn. Bổ sung hai lượt đồ thị vừa đo cùng đột biến tương ứng bằng khuôn hiện có. Kiểm cả chiều workflow giữ nguyên.

Hai đồ thị hữu hạn vẫn chưa chứng minh được mọi độ dài lịch sử. Cần giữ phép đối chiếu mã khi nghiệm thu.

## F52 — P2 — `doi-chung-va-do-phu-r1`

**Vị trí** `ops/specs/wp2243.md` dòng 231–233, 264–270, 389–399 và `ops/specs/wp2243/do/tt_manh.py` dòng 13–17, 25.

**Điều kiện (i) tạo tiến trình riêng theo tiền tố, nên một ca vẫn có thể dựa vào trạng thái của ca trước.**

Quét đủ 19 ID cho 17 tiền tố chọn một ca và hai tiền tố chọn hai ca.

| ID ngắn | ID cũng được chọn |
|---|---|
| `k2g2210_thu_muc_con` | `k2g2210_thu_muc_con_sach` |
| `k2g2210_giu_van_chuyen` | `k2g2210_giu_van_chuyen_chi_so_0` |

`tt_manh.py` dùng `startswith`. Bản kê `KE_CA` được sắp tên, còn `chay_suite` chạy theo thứ tự đăng ký trong `CASES`.

Trên H `0ac128ba67e5e607259777f1264c6b1ea726ba59`, tree `5ba10e7af2cc95edd3411ff1af45fd01222d028f`, tôi đăng ký A16 trước A13. A16 quên khôi phục `GIT_INDEX_FILE`, A13 chỉ xoá biến này khi vào `doi`.

| Phép đo | Kết quả |
|---|---|
| (a)–(f) | 41/41, 68/68, ba diff rc 0 |
| (g) | 19/19, 32/32, diff rc 0 |
| (h) | Đúng `SONG,SONG` và `SONG,GIET` |
| (i) | **19/19 dòng rc 0** |
| Lệnh tiền tố A13 | `rc=0 ca=2 dot_bien=4 luot=4` |
| A13 chọn đúng ID | `git add -A` rc 128 |
| A16 chọn đúng ID | Đạt nhưng mất `GIT_INDEX_FILE` |
| A16 rồi A13 | Cả hai đạt |

R1 cũng đạt.

Đã lặp lại với A20 trước A19. Hai lệnh tiền tố đều trả 0, lần lượt chọn hai ca và một ca. A19 chạy đúng ID lỗi rc 128, A20 làm mất biến. Với cặp thứ hai, tôi đo riêng tiền tố và ID, chưa chạy lại toàn bộ chín điều kiện.

Đây là lỗi trong phần ca mới thuộc mục 4. Nó không cần thay đổi khởi tạo module hoặc giàn test. R3 đã nhận diện hai cặp tiền tố nhưng vẫn kết luận rằng một ca không thể dựa vào ca trước.

**Đề xuất cho packet kế nhiệm.** Dùng API sẵn có `chay_suite(..., chi_chay={id})`, đặt lại môi trường (g) trước từng ca, kiểm đúng một ID đạt và so môi trường sau ca. Đã thử cách này trên 19 ID chuẩn, cả 19 đạt và bảo toàn biến. Cách này phát hiện cả ba cặp lỗi đã dựng.

F49 và F52 cần đối chứng riêng vì một lỗi phụ thuộc đồ thị commit, lỗi còn lại phụ thuộc trạng thái tiến trình.

## F53 — P3 — `moc-do-va-bo-dem`

**Vị trí** `ops/specs/wp2243.md` dòng 366–375, 399–400. Đối chiếu thêm dòng 63.

**R3 quy sai mã thoát của lệnh đầu điều kiện (g) cho điều kiện (f).**

Điều kiện (f) đọc `tt.log` của lượt 41 ca. Điều kiện (g) chạy lệnh khác dưới môi trường khác và ghi `tt_bien.log`.

Tôi dựng H `8c4b036444cbddc2a2fc1ee317573b7d820f6dff`, tree `d11625426bc487caaf5846fb79e541b70be1d5ac`, chỉ để A13 cô lập `GIT_INDEX_FILE` muộn, không có ca trước che lỗi.

| Phép đo | Kết quả |
|---|---|
| Ba diff (a)–(c) | `0/0/0` |
| (f) | `rc=0 ca=41 dot_bien=68 luot=68` |
| Lệnh đầu (g) | **rc 1** |
| Nền (g) | **18/19** |
| Tổng (g) | `TỔNG: 1 lỗi` |
| TT_MANH của (g) | `rc=1 ca=19 dot_bien=32 luot=32` |
| Diff 32 tên `ok` của (g) | 0, rỗng |

Như vậy có thể đạt (f) và diff cuối (g) trong khi lệnh đầu (g) thất bại.

Dòng 63 cũng cần phân biệt số đo lịch sử với kết quả hiện hành. Phản chứng mỏ neo `bo_kiem_duong_dan_wf` cho `luot=66` trên bảng cũ. Đo lại bằng r3 cho `rc=1 ca=41 dot_bien=68 luot=67`, diff (b), (c) cùng trả 1.

**Đề xuất cho packet kế nhiệm.** Giữ yêu cầu rc của lệnh đầu (g) độc lập trong (g), bỏ câu quy nó vào (f). Gắn revision với số đo `luot=66` hoặc ghi thêm kết quả r3. Kiểm đóng bằng hai phản chứng trên và dựng lại mọi tệp kỳ vọng.

# BẢNG LỚP

Nguồn đếm gồm mục 7 của wp2232 r3, ba verdict tại `a628956`, hai verdict wp2243 tại `d723789` và lượt hiện hành trên `ad0dd9e`.

| `class_slug` | Cuối wp2232 | Vào wp2243 | L1 | L2 | L3 | Trạng thái |
|---|---:|---:|---:|---:|---:|---|
| `doi-chung-va-do-phu-r1` | 5 | 2 | 3 | 4 | **5** | Mở, F49 và F52 P2 |
| `moc-do-va-bo-dem` | 4 | 2 | 3 | 4 | **5** | Mở, F53 P3 |
| `muc-tieu-va-pham-vi` | 2 | 2 | 3 | 3 | 3 | F50 đóng từ L2 |
| `phan-chung-kiem-tra-chung` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `don-thu-muc-tam` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |

Hai lớp mở, ba finding, gồm 0 P0, 0 P1, 2 P2 và 1 P3. Không có lớp mới hoặc lớp tái mở.

| Lớp | Nguồn biểu hiện | Phép kiểm đóng |
|---|---|---|
| `doi-chung-va-do-phu-r1` | F49 L1–L3, F52 L2–L3 | Đối chiếu P, Q đầy đủ, hai đồ thị phản chứng, chọn chính xác từng ID và kiểm phục hồi môi trường |
| `moc-do-va-bo-dem` | F51 L1–L2, F53 L3 | Đối chiếu nguồn từng log, lệnh và rc độc lập, dựng lại kỳ vọng theo revision |
| `muc-tieu-va-pham-vi` | F50 L1 | Bốn trạng thái đăng ký cho cùng cây H, đối chứng xoá đăng ký ngoài phạm vi đỏ |

## Hội tụ và điều kiện dừng

| Chuyển tiếp | Lớp mở đầu kỳ | Lớp đóng thật | Hội tụ |
|---|---:|---:|---:|
| L1 → L2 | 3 | 1 | 33,33% |
| L2 → L3 | 2 | 0 | **0%** |

F51 đã đóng riêng, nhưng F53 giữ `moc-do-va-bo-dem` mở theo §8.3.

**Dừng cứng theo cả ADR-0069 Q4 mục 3 và mục 4.** Hai lớp lên lần năm và hai chuyển tiếp liên tiếp đều dưới 50%. Đây cũng là lời gọi Codex thứ ba của wp2243, lần đầu trên r3, revision cuối theo Q2.

Đường ra áp dụng là Q3 mục 2. Dừng wp2243, không review tiếp, không merge, không dùng r4 hoặc mục sổ xét lại để tiếp tục packet này. Việc còn lại chuyển sang packet kế nhiệm có ID mới, kế thừa mỗi lớp đủ điều kiện ở lần 2. Phiên điều phối ghi quyết định tách theo ADR-0067.

## Kiểm mục sổ lượt 2 theo Q6

Đã đọc lại [mục sổ 8272564978](https://github.com/ducthangho/tra-luat/issues/2243#issuecomment-8272564978), [bản chiếu 8272564727](https://github.com/ducthangho/tra-luat/issues/2243#issuecomment-8272564727) và toàn bộ bốn comment hiện có của Issue #2243.

**Đạt 5/5 vế Q6.**

- Đúng một mapping YAML, 12 khoá, đúng kiểu và quy tắc nháy kép.
- Đủ E1–E5, đều `khong`.
- Hai phép đo neo đúng hai lớp mở, cùng `loai=dac_ta luot=2`.
- `created_at` và `updated_at` cùng bằng `2027-01-01T03:58:17Z`, sau verdict L2 lúc `03:54:32Z` và trước verdict L3.
- Không có dòng `bac:` tương ứng.

SHA hồ sơ và băm đặc tả r2 khớp.

# TỰ ĐO

## 1. Bước 0 và bảng thay đổi base

Đã chạy nguyên văn khối bước 0 bằng Bash trên từng clone tạm mới, ghim `core.abbrev=7`. Thứ tự sáu chữ số dưới đây là `tt_manh`, `dung_ky_vong`, ba `cmp` theo thứ tự kê/đỏ/ok và `git diff`.

| Bản đo | Sáu rc | Kết luận |
|---|---|---|
| `a1d97f0` | `000000` | Danh sách diff rỗng |
| `b890a24` | `000000` | 97 đường dẫn |
| Bản vá đóng băng wp2195 | `000000` | Nền và kỳ vọng giữ nguyên |
| Đổi tên `bo_loc_event_push` | `001010` | Dừng bước 0 |
| Đổi thụt `return ket` | `100010` | Dừng bước 0 |
| Đổi cụm chữ §8.3 | `100110` | Dừng bước 0 |
| Mở rộng mỏ neo cũ | `000000` | Đỏ tại (b), (c), (f) trên H |
| 16 mảnh thành 15 | `000000` | Không đủ R3(iii), chưa chạy CI |
| Chỉ đổi mode | `000000` | Không dừng |
| Thiếu một hoặc hai đăng ký phải xoá | `000000` | Hậu điều kiện đạt |
| Xoá `bo_loc_pr_k2` | `001010` | Dừng bước 0 |
| Cờ Q sai của L2 | `000000` | A8(ii) bắt trên H |
| Q giới hạn 10 commit | `000000` | Xanh giả |
| Q loại commit trên hai cha | `000000` | Xanh giả |

Đã đối chiếu nguồn bảy thay đổi của wp2232 với ba báo cáo gốc. Vị trí dừng phù hợp với kết quả tự đo, với lưu ý số `luot` lịch sử tại F53. Phép chia 15 và 16 mảnh đều phân bố đủ 41 ID K2 trong mô phỏng.

Dòng bổ sung về `_kiem_ci` và khởi tạo module test đã khai ngoài bảo đảm. Tôi không dùng các thay đổi ngoài mục 4 làm finding.

## 2. Mô phỏng M1, A1–A20 và R1

Bản chuẩn trên `a1d97f0`:

```text
H    5b8658b36580239e7d3c4d19d3c4d163ba99fc74
tree 82810b599945e8fdc78c7ef4c04a4b4b9771357a
```

Đã chạy các lệnh tập trung của mục 5 bằng `tt_manh.py`, ba pipeline `diff`, môi trường (g), `doi_chung.py` của (h) và vòng lặp (i) nguyên văn.

| Tiêu chí | Chuẩn | Q giới hạn | Q loại ba cha | A16 che A13 |
|---|---:|---:|---:|---:|
| (a)–(c) rc | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| (d) nền | 41/41 | 41/41 | 41/41 | 41/41 |
| (e) tổng | ĐẠT | ĐẠT | ĐẠT | ĐẠT |
| (f) rc/ca/đột biến/lượt | 0/41/68/68 | 0/41/68/68 | 0/41/68/68 | 0/41/68/68 |
| (g) nền | 19/19 | 19/19 | 19/19 | 19/19 |
| (g) đột biến có `ok` | 32 | 32 | 32 | 32 |
| (h) rc | 0 | 0 | 0 | 0 |
| (i) ID rc 0 | 19/19 | 19/19 | 19/19 | 19/19 |
| R1 | Đạt | Đạt | Đạt | Đạt |

Bằng chứng dương của (h) trên cả bốn bản:

```text
DOI_CHUNG: rc=0 nen=SONG,SONG dot_bien=SONG,GIET
```

Đã tách kiểm 43 cặp đột biến–ca đích qua 73 lượt con. Mỗi cặp có ít nhất một lượt giết đúng đột biến.

Đã dựng lại ba tệp kỳ vọng bằng `python3 dung_ky_vong.py` trên bản sao tạm.

| Đại lượng | Kết quả |
|---|---:|
| Ca | 41 = 22 + 19 |
| Đột biến | 68 = 35 + 33 |
| Dòng đối chứng | 68, mỗi dòng 3 ID |
| Đối chứng vắng | 0 |
| Đột biến của (g) | 32 |
| Ba số lệch nền | 89/0/35 |
| `ky_vong_do.txt` | 0 byte |

Các bộ đếm hiện hành khớp. `26/31` tại dòng 378 ghi rõ số đo lịch sử.

## 3. Gate và môi trường

| Kiểm tra | rc | Trạng thái và bằng chứng |
|---|---:|---|
| `git diff --check a628956 HEAD` | 0 | passed |
| `git diff --check fc46e23 HEAD` | 0 | passed |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | passed, 21 tệp, 0 lỗi |
| Kiểm hợp đồng Ruff bằng `loi_ruff_ci` | 0 | passed, ba ngữ cảnh đều `[]` |
| `python3 -m ruff check --no-cache --select F --output-format concise .claude/dev/packet_loop{,_test}.py` | 1 | failed trên nền và H, cùng 16 lỗi, delta 0 |
| `python3 "$DO/doi_chung.py" --tu-kiem` | 0 | passed, 8/8 |
| `python3 "$DO/k2_canh.py" <tmp>` | 0 | passed, 30 ca, 16 đột biến |
| `python3 "$DO/k2_giao.py" <tmp> …` | 0 | passed, giao lệch 0/2.250, lệnh gộp lệch 446 |
| `python3 "$DO/k2_lich_su.py" <clone>` | 0 | passed, 150 commit, 49/15/15, lệch 34 |
| `bash "$DO/moi_truong_sach.sh" <tmp>` | 0 | passed, chín cơ chế |
| `bash "$DO/don_g.sh"` | 0 | passed, giữ rc 0/1/12 và dọn thư mục |
| Windows, CI thật, full selftest, full mutant audit, LIVE | — | not_run |
| `ls_remote_github.py` cần xác thực | — | not_run |

Không có ca nền bị `skipped` trong các lượt tập trung đạt.

**R2 trên mô phỏng** gồm hai tệp, `packet_loop.py` +33/−12 và `packet_loop_test.py` +255/−8, tổng 288 dòng thêm. Chưa có H thi công thật để chốt R2.

**Windows M3 — required.** Bước 1 không khớp làn lưu trữ. Bước 2 khớp hai tệp `.sh` trong diff tổng hợp wp2243 và `.claude/dev/**` trong write set thi công. Dừng tại bước 2. Riêng delta r2 → r3 có tệp Python nên qua bước 4, chốt `not_required` cho riêng delta này vì chỉ đổi docstring và bảng đích đột biến. Phân loại toàn packet vẫn là `required`. M9 áp dụng cho phạm vi mã tương ứng.

**Lease và authority.** `ai-dang-giu` trực tiếp trên checkout được giao trả 12 do master cục bộ tụt sau origin. Tôi giữ nguyên checkout. Trên bản sao kiểm tra 213 nhánh cục bộ, lệnh trả 0 cho `packet_loop.py` và 11 cho `packet_loop_test.py`, người giữ duy nhất là `wp2195-r3-g1-google_antigravity`. Không đo được trạng thái remote lịch sử đúng 180 nhánh hoặc trạng thái lease hiện thời trên GitHub từ phép đo này.

Reviewer `openai_codex`, model family `openai`, execution surface `codex_cli`, transport `machine`. Run `f25dd8a716fc4597abdbc048ec7cfa61`. Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7`. Model thực phục vụ, effort và rc cuối launcher chưa đo được khi phiên còn chạy.

## 4. Toàn vẹn và dọn dẹp

Đã kiểm lại HEAD, tree, băm đặc tả, index, trạng thái Git và bốn tệp cache có sẵn. Tất cả giữ nguyên. `git status --porcelain` rỗng, rc 0.

Đã dọn toàn bộ bản sao và script tạm của lượt review. Không đăng GitHub, không sửa checkout. `/tmp/.git` là mount rỗng chỉ đọc có sẵn từ đầu phiên, giữ nguyên. `git -C /tmp rev-parse --is-inside-work-tree` trả 128.

# VERDICT

Đã ghi [dac_ta-3.json](/tmp/wp2243-d3/dac_ta-3.json) tại `/tmp/wp2243-d3/dac_ta-3.json`.

SHA-256 `531192cd977d1f6d0003c40b45fada2e0589b09e48c8dfb2f2a0326e57ec17f6`.

Đã chạy đúng lệnh:

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2243-d3/dac_ta-3.json --truoc ops/specs/wp2243/review/verdict_lop/dac_ta-2.json
```

```text
kiem-verdict HỢP LỆ: wp2243 dac_ta-3 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
