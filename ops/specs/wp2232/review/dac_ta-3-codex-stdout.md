# REVIEW ĐẶC TẢ — wp2232 r3 · lượt 3

**Kết quả: `request_changes` — 0 P0, 0 P1, 1 P2, 0 P3 còn mở.**

F47 còn mở và đưa lớp `doi-chung-va-do-phu-r1` tới lần xuất hiện thứ năm. **Dừng cứng theo ADR-0069 Q4 mục 3.**

| Định danh | Giá trị đã kiểm |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2232-spec-r1` |
| `reviewed_sha` | `9b4469e9fd65b46942216329f21e0d3f86a2b39a` |
| Tree | `64c8ca1d18b84162f3e4bc46becbb63073d58b86` |
| Base sản phẩm | `a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43` |
| SHA256 đặc tả r3 | `2b82542f6c7efc7a54238469cecc12bb2ae5354354e823d7494c5d4ec3b48105` |
| Review Class | `sensitive`, E5 |
| Trạng thái | `proposed`, chưa đóng băng, chưa cấp lease/generation |
| Reviewer | `openai_codex` · `openai` · `codex_cli 0.180.0` · `machine/local` |
| Session | `01a2cd55-c9e6-7cd1-85a3-bf92bea326eb` |

Đã kiểm băm trước khi đọc đặc tả. SHA256 của `wp2217` r3 cũng khớp giá trị được giao.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `c18380bd6e0b4a8883047e19c3fedfedf3581d97`, hồ sơ tại `def3801aed877d79281790f40e7d7a367f9b15f1`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F47 · P2 · `doi-chung-va-do-phu-r1` | **VÁ SINH LỖI MỚI** | Cả hai phản chứng lượt 2 đều bị chặn. Tuy nhiên, phép đo mới nhận bản vá Python khác nghĩa có cùng patch-id, bỏ sót đầu vào ngoài ba tệp và chặn trường hợp chỉ đổi mode. Hai phản chứng mới mà r2 loại được với `cmp` lần lượt `0/0/1` và `0/1/1` đều lọt r3. |
| F48 · P3 · `moc-do-va-bo-dem` | **ĐÃ VÁ THẬT** | Đối chiếu đủ 10 hàng mục 7 với các blob từng revision. `fb2a455` dòng 25–27 đo có điều kiện và so số. `c18380b` dòng 28–38 mới thêm phép đo vô điều kiện và `cmp`. R3 dòng 398–409 đã quy đúng revision. Nguồn log, giờ đo và cách phân nhóm `don_g.log` khớp. |

### Sổ xét lại cách làm lượt 2

Đã đọc [comment 8262074572](https://github.com/ducthangho/tra-luat/issues/2232#issuecomment-8262074572) và [bản chiếu 8262069785](https://github.com/ducthangho/tra-luat/issues/2232#issuecomment-8262069785) trên GitHub.

**ADR-0069 Q6 đạt 5/5**, rc 0.

- Một mapping YAML, đủ 12 khoá, đúng kiểu và nháy kép của hai giá trị băm.
- SHA khớp `def3801`, `spec_sha256` khớp r2.
- `kiem_e` đủ E1–E5, cùng giá trị `khong`.
- Hai slug khớp verdict `dac_ta`, lượt 2.
- Verdict lúc `18:14:36Z`, comment được tạo và cập nhật cùng lúc `18:19:46Z`, trước verdict lượt này. Không thấy dòng `bac:` trong bốn comment đã đọc.

## FINDINGS

### F47 — P2 — `doi-chung-va-do-phu-r1`

**Vị trí:** `ops/specs/wp2232.md:28–49`, `377–380`, `466–469`.

Phép đo trước lease chưa chứng minh được điều kiện đầu vào mà đặc tả công bố. Quét cả lớp cho thấy bốn biểu hiện.

#### 1. Cùng patch-id vẫn có thể khác nghĩa chương trình

Đã kiểm SHA256 bản vá đóng băng của `wp2195`, chạy `git apply --check` và `git apply` trên bản sao sạch của `a1d97f0`, đều rc 0.

Sau đó chỉ đổi độ thụt của `return ket` trong `chay_suite` tại `packet_loop_test.py:9409`, từ bốn thành tám khoảng trắng. Python vẫn biên dịch được.

| Đại lượng | Bản vá đóng băng | Bản đổi độ thụt |
|---|---|---|
| Numstat | +282/−7 | +282/−7 |
| Git blob | `b20c3c97c3aedbf6c7c5d4241251703f2d36afc5` | `856fcca4040c0d6b489e92087deffc6fd08f0f57` |
| `git patch-id --stable` | `6655eca33a3094992c4576f7cea4fdc49a349cd2` | `6655eca33a3094992c4576f7cea4fdc49a349cd2` |
| Phép đo r3 | `ban_va_2195` | `ban_va_2195` |
| `tt_manh.py k2g2156_` | rc 0, 37 ok | rc 1 |
| `cmp` ba kỳ vọng dựng lại | `0/0/0` | `0/0/1` |

Cả hai đều in nguyên dòng được phép cấp lease.

```text
hai_tep=0 diff_test=0 packet_loop_test=ban_va_2195
```

Trên bản đổi độ thụt, `chay_suite` trả `None` cho nhóm K2. Cả `tt_manh.py` và `doi_chung.py` đều dừng với `TypeError: 'NoneType' object is not iterable`.

`git patch-id --stable` bỏ qua khoảng trắng. Vì vậy, lời khai ở dòng 38–41 và 468–469 rằng phép đo chặn mọi bản khác bản vá đóng băng là sai.

#### 2. Ba tệp chưa bao phủ đầu vào của đối chứng

`packet_loop_test.py:1541–1582`, hàm `_proto_co_khoa`, đọc `docs/PROTOCOL_DA_PHIEN.md` để dựng đối chứng.

Trên bản sao mới, chỉ thay cụm `Giữ stable slug theo lớp nguyên nhân` ở §8.3 thành `Giữ slug ổn định theo lớp nguyên nhân`. Ba blob được kiểm giữ nguyên.

```text
hai_tep=0 diff_test=0 packet_loop_test=giong_a
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: 111 lỗi
TT_MANH: rc=1 ca=22 dot_bien=37 luot=37
```

Đủ 37 đột biến ĐỎ, mỗi đột biến làm chết ba đối chứng. `cmp` kỳ vọng dựng lại trả `0/1/1`.

Phản chứng này xác nhận phụ thuộc ngoài ba tệp tại dòng 43–45. Một cổng doctrine riêng có thể bắt thay đổi đó. Kết quả vẫn bác bỏ lời khai về tính đầy đủ của đầu vào.

#### 3. Số mảnh R3 phụ thuộc workflow

Trên bản sao mới, chỉ đổi ma trận, mẫu số và tham số bộ gom trong `.github/workflows/ci.yml:1180,1225,1271` từ 16 sang 15.

Khối trước lease vẫn cho `0/0/giong_a`. Đọc YAML và chạy phép chia của bộ chạy mảnh cho 15 mảnh hợp lệ, chứa đủ 22 ID K2 nền. Điều kiện R3 đòi 16 job thành công khi ấy không thể đạt.

Đây là phụ thuộc của số đếm được đặc tả cam kết. Khoảng hở về việc từng ca CI có thực sự chạy đã được khai ở #2201 và không tính thêm finding.

#### 4. Chặn oan khi chỉ đổi mode

Chỉ đổi mode `packet_loop_test_manh.py` từ `100644` sang `100755`.

- Ba blob giữ nguyên, numstat `0/0`.
- `tt_manh.py` rc 0, 22/22, 37 ok, 0 ĐỎ.
- Ba số lệch vẫn `87/0/34`, ba `cmp` đều rc 0.
- Khối r3 in `hai_tep=1 diff_test=0 packet_loop_test=giong_a`.

`git diff --quiet` xét cả mode. Điều kiện thực tế vì vậy chặt hơn tiêu chí trùng byte được công bố.

### Đề xuất xử lý chung cho packet kế nhiệm

- So sánh trực tiếp OID blob của từng tệp với tập nội dung được phép, dừng khi không đọc được. Tách tiêu chí mode nếu cần.
- Kiểm thêm các đầu vào thực sự quyết định đối chứng và số mảnh CI, hoặc thu hẹp lời bảo đảm tương ứng.
- Giữ phép đo tập trung, đối chứng và so ba tệp kỳ vọng để xác nhận kết quả trên base lúc cấp lease.
- Dùng sáu trường hợp hiện có cùng bốn phản chứng trên làm phép kiểm đóng lớp.

Thử nghiệm so blob phân biệt được bản vá đúng với bản đổi độ thụt, đồng thời nhận trường hợp chỉ đổi mode. Bổ sung đầu vào protocol và workflow phân biệt được hai phản chứng còn lại. Phạm vi xác nhận giới hạn ở các trường hợp đã đo.

Không có finding mới từ F49.

## BẢNG LỚP

Đã tính lại lịch sử từ bảng kế thừa `wp2217` và ba verdict tại `545aa182bbfcbad125c62a2ca881fdfc21cfa8cf`.

| `class_slug` | Sau wp2217 | Vào wp2232 | L1 | L2 | L3 | Kết quả lượt 3 |
|---|---:|---:|---:|---:|---:|---|
| `doi-chung-va-do-phu-r1` | 2 | 2 | 3 | 4 | **5** | F47, P2 mở, 4 biểu hiện |
| `moc-do-va-bo-dem` | 4 | 2 | 3 | 4 | 4 | F48 đóng |
| `muc-tieu-va-pham-vi` | 3 | 2 | 2 | 2 | 2 | Không phát sinh |
| `phan-chung-kiem-tra-chung` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `don-thu-muc-tam` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `neo-va-ngu-nghia-dot-bien` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-nguon-goc-nhanh-dich` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 2 | 2 | 2 | 2 | 2 | Không phát sinh |

F48 đóng sau khi đối chiếu từng revision, kiểm nguồn và đo lại hiện vật. F47 giữ nguyên slug và ID xuyên ba lượt. Phép kiểm đóng lớp được ghi ở phần đề xuất chung.

- Một lớp mở, một lớp đóng, không có lớp mới hoặc tái mở.
- Lượt 1 → 2 đạt `0/2 = 0%`.
- Lượt 2 → 3 đạt `1/2 = 50%`.
- Chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.

**Chạm điều kiện dừng độc lập do F47 xuất hiện lần thứ năm.** Đây là lời gọi Codex thứ ba của packet, lời gọi thứ nhất trên r3, revision đã review thứ 3/3.

Theo ADR-0069 Q4.3 và Q3.2, dừng `wp2232`, không review tiếp hoặc merge. Phần còn lại chuyển sang packet kế nhiệm có ID mới, kế thừa lịch sử lớp theo Q3. Phiên điều phối ghi quyết định tách loại `khac`. Không dùng mục sổ xét lại để tiếp tục packet này.

## TỰ ĐO

### 1. Định danh, phạm vi và thay đổi theo base

Đã chạy các phép đối chiếu được giao.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git diff --no-index <(git show HEAD:ops/specs/wp2217.md) <(git show HEAD:ops/specs/wp2232.md)` | 1 | Có khác biệt, đúng tính chất lệnh |
| `git diff --name-status 545aa18:ops/specs/wp2217/do HEAD:ops/specs/wp2232/do` | 0 | 13 đường dẫn, 3 xoá, 3 thêm, 7 sửa |
| `git diff c18380b HEAD` | 0 | Đặc tả, log đầu vào mới và hồ sơ lượt 2 |
| `git diff --check 545aa18 HEAD` | 0 | Sạch |
| `git diff --check c18380b HEAD` | 0 | Sạch |

So với base cũ, trong ba tệp mã chỉ `packet_loop_test.py` đổi, +286/−37. M1, A1–A20, phạm vi bảo đảm và giới hạn R3 giữ nguyên. Các số phụ thuộc nền đã chuyển sang 37 đột biến, 0 ĐỎ, 35 đột biến cũ còn lại và 67 tổng.

Lời khai chỉ đổi theo base đúng về phạm vi sản phẩm. Định danh packet, kế thừa, nguồn đo và điều kiện trước lease cũng có thay đổi. F47 nằm ở điều kiện mới này.

Đã kiểm 14 băm lịch sử, 11 mốc log, 23 ID acceptance và bảng kế thừa cả ba revision.

### 2. Sáu trường hợp trước lease

Chạy nguyên văn dòng 31–35 trên từng clone sạch có `core.abbrev=7`.

| Trường hợp | `hai_tep` | `diff_test` | `packet_loop_test` |
|---|---:|---:|---|
| `a1d97f0` | 0 | 0 | `giong_a` |
| Áp bản vá `wp2195` | 0 | 0 | `ban_va_2195` |
| Bản vá và đổi tên đột biến | 0 | 0 | `khac` |
| Xoá `bo_full_history` | 0 | 0 | `khac` |
| Mở rộng mỏ neo `bo_kiem_duong_dan_wf` | 0 | 0 | `khac` |
| Thêm dòng trống vào `packet_loop.py` | 1 | 0 | `giong_a` |

Khớp `truoc_lease_dau_vao.log` **6/6**. Shell rc 0 ở cả sáu trường hợp. Kết quả cấp lease được xét theo dòng in.

### 3. Nền và ba tệp kỳ vọng

```text
$ python3 "$DO/tt_manh.py" k2g2156_
nền: 22/22 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=22 dot_bien=37 luot=37
```

| Diff nguyên văn mục 5 | rc | Số dòng lệch |
|---|---:|---:|
| `ky_vong_ke.txt` | 1 | 87, gồm 4 thừa và 83 thiếu |
| `ky_vong_do.txt` | 0 | 0, tệp đúng 0 byte |
| `ky_vong_ok.txt` | 1 | 34, gồm 2 thừa và 32 thiếu |

Chạy `dung_ky_vong.py` cạnh log vừa đo cho 41 `KE_CA`, 67 `KE_DOT_BIEN`, 67 `KE_DOI_CHUNG`, 0 đối chứng vắng và 67 tên `ok`. Ba `cmp` trả `0/0/0`.

### 4. M1, A1–A20 và tám điều kiện mục 5

Mô phỏng trên bản sao tạm, dùng `_k2g_chay` và bộ chấm hiện hành.

| Nhóm | Kết quả thực đo |
|---|---|
| A1, A4, A8, A14, A16, A19, A20 | 9 lượt con rc 0, không có `K2 CI` |
| A2, A3, A5–A7, A9–A11, A13, A15, A17, A18 | 18 lượt con rc 12, đúng `K2 CI` và `tệp workflow đã đổi trên master` |
| A12 | rc 12, đúng `K2 .github/workflows/ci.yml vắng tại base.sha` |
| Tổng | **28/28 lượt con đúng** |
| Đột biến và ca đích | **42/42 cặp đổi màu**, 70 lượt con |
| Mỏ neo | 67/67 khớp duy nhất |

Đã kiểm riêng các hướng graft, replace, biến kho nông, thư mục con và worktree, `phai2`, đối chứng A19/A20. Ba đột biến của PR #2221 và mặc định mới của `_k2g_copy_run` tương thích với M1 cùng bốn mỏ neo thay đổi.

```text
$ python3 "$DO/tt_manh.py" k2g2156_ k2g2210_
nền: 41/41 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=41 dot_bien=67 luot=67
```

- (a)–(c) ba diff rỗng, rc `0/0/0`.
- (d)–(f) đủ ba dòng yêu cầu.
- (g) rc 0, 19/19, 31/31 đột biến, diff rc 0.
- (h) rc 0, `nen=SONG,SONG dot_bien=SONG,GIET`.

**Đạt 8/8 và R1 trên mô phỏng.** Phép chia 16 mảnh chứa đúng 41 ID K2. Diff mô phỏng của hai tệp lần lượt +31/−11 và +215/−8.

### 5. Đo lại hiện vật mục 9

| Phép đo | rc | Kết quả |
|---|---:|---|
| `python3 "$DO/k2_lich_su.py" . 150` | 0 | Nền chặn 49, luật B chặn 15, lệch 34, khoảng dài nhất 673. Đủ 34 tiền tố SHA khớp |
| `python3 "$DO/doi_chung.py" --tu-kiem` | 0 | 8/8 |
| Đối chứng thuận và đảo | 0 / 1 | Đúng `SONG,GIET` và `GIET,SONG` |
| `moi_truong_sach.sh` | 0 | Chín cơ chế |
| `don_g.sh` | 0 | Lệnh giả giữ rc 0/1/12, không còn thư mục |
| `k2_giao.py` | 0 | Bốn seed, mỗi lượt 2.250 trường hợp |

Log lịch sử và đối chứng khớp nội dung sau khi loại metadata thời gian, đường dẫn tạm và cảnh báo Python có sẵn.

### 6. Lease, Windows và trạng thái gate

Classifier xác nhận `sensitive` cho write set gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`.

`ai-dang-giu` trên tập 211 ref dựng lại tại máy trả rc 0 cho `packet_loop.py`, rc 11 cho `packet_loop_test.py`, đúng một lease `wp2195-r3-g1-google_antigravity`. Chưa có bằng chứng trực tiếp về tập ref GitHub tại thời điểm lịch sử 17:15Z.

**Windows — `required` theo ADR-0060 M3.**

1. Bước 1 không khớp làn lưu trữ M8.
2. Bước 2 khớp vì diff đầy đủ có `*.sh` và write set sản phẩm thuộc `.claude/dev/**`. Dừng phân loại tại bước này.

`full_mutant_audit` bắt buộc theo M9 khi xét merge mã.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, Q6, sáu trường hợp đã khai, nền, mô phỏng M1, A1–A20, tám điều kiện, R1, đối chiếu log, kiểm verdict |
| `failed` | Bốn phản chứng F47. Ruff nền và mô phỏng cùng rc 1, cùng 16 lỗi đã biết |
| `skipped` | 0 ca nền trong các lượt tập trung thành công |
| `not_run` | Windows, full mutant audit, selftest đầy đủ, CI thực, R2/R3 và Ruff delta trên head sản phẩm |
| `not_measured` | Ref GitHub lịch sử, nội dung tương lai khi `wp2195` land, model/effort phục vụ thực tế, rc launcher và băm stdout cuối của launcher |

Ruff được đo bằng `python3 -m ruff check --no-cache --select F --output-format concise` trên hai tệp. Cả hai lần có F841 = 3, F401 = 8, F541 = 2, F811 = 3.

Môi trường Linux x86_64, root, Python 3.13.18, Git 2.43.0, Ruff 0.17.8. Giữ nguyên ranh giới #2197, #2201 và quyết định thu hẹp bằng chứng R3.

### 7. Tính toàn vẹn checkout

Ảnh chụp đầu và cuối khớp HEAD, tree, index, băm đặc tả, hiện vật và các tệp ignored. `git diff --exit-code`, `git diff --cached --exit-code` và so ảnh chụp đều rc 0.

Đã dọn toàn bộ bản sao tạm, rc 0. `/tmp/.git` là mount tmpfs chỉ đọc có sẵn, vẫn rỗng. Không sửa repository, không đăng GitHub, không cấp lease hoặc gọi LIVE.

## VERDICT

Đã ghi `/tmp/wp2232-d3/dac_ta-3.json`, schema `verdict_lop.v1`, 2.761 byte.

SHA256 `fb4962eb706f3c97cb63dbce6dd90ddaf3d97f0e241951fae7ce77da619c53c6`

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2232-d3/dac_ta-3.json --truoc ops/specs/wp2232/review/verdict_lop/dac_ta-2.json
kiem-verdict HỢP LỆ: wp2232 dac_ta-3 ket_luan=changes_requested
rc=0
```

F47 P2 còn mở, chưa đủ điều kiện approve theo ADR-0060 M1. Dừng cứng và chuyển việc còn lại sang packet kế nhiệm theo ADR-0069 Q4.3.

KET_LUAN: request_changes
