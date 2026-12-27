# REVIEW ĐẶC TẢ — wp2051 r2, lượt 2

**Approve đặc tả. Còn 0 P0, 0 P1, 0 P2 và 2 P3 mở.**

Bản thử M1/M2 khắc phục được lỗi gốc trên Linux. Nghiệm thu trực tiếp bằng bộ test và so nguyên văn output đủ chứng minh T1. Hai P3 liên quan đến độ chính xác của hồ sơ bằng chứng và mô tả cổng miễn.

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2051-spec-r1` |
| `reviewed_sha` | `2e25aef3144f1707a0d877c0a9a3872649622e65` |
| Tree | `a14d2057795ffa0adee86e84a0cf405907ed3508` |
| Base | `00e522e5defaf43051eb945a68da48f20251bb0f` |
| Đặc tả | `ops/specs/wp2051.md`, revision 2, `proposed` |
| Blob | `0b8c605eab0fb8555d8ca7cc588da8f37cbc8c08` |
| SHA-256 | `2e7c01df9d485ce1b9c7bcc5e3392b464302df81635954c72ea261ecd5d3d2ae` |
| Review Class | `sensitive`, classifier xác nhận |
| Write set mã | `.claude/dev/agy_route_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Run ID | `b4ccb961c6e34853b9e023c330ae5098` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, giữ checkout review chỉ đọc |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, uid 0 |

Blob nguồn và bản local khớp băm trước khi đọc. `_spec_merge` xác nhận nguồn ghim OID hợp lệ. Chưa có lease hoặc generation thi công.

### Kiểm dòng khai

| Dòng | Kết quả |
|---|---|
| 4 — ADR-0055 | Đúng một dòng, không có ADR-0052, ba phép kiểm OID trả `0/128/0` |
| 5 — ADR-0053 | Đúng một dòng, ba phép kiểm OID trả `0/128/0` |
| 6 — ADR-0069 | Đúng nguyên văn |
| ADR-0060 | Áp mặc định theo ADR-0062 |

Clone không shallow. Ba tệp ở mục 2 không đổi từ `567f97b` tới base và từ base tới `origin/master` được giao, cả hai phép `git diff --exit-code` trả 0. Chưa đo độ mới của remote GitHub.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là commit `ac98e033c890345c07a42d2b8fd45c02f77db4f3`. SHA-256 của JSON lượt 1 khớp bản ghi stdout.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| D1-F1 · P2 | **ĐÃ VÁ THẬT** | Bản thử đặt ca mới ở vị trí 1, đúng một lần. Bỏ ca ấy còn đúng 22 ca cũ theo thứ tự. Đặt cuối cũng đạt N3. Đảo hai ca cũ, thiếu ca hoặc lặp ca đều bị bác. |
| D1-F2 · P2 | **ĐÃ VÁ THẬT** | Đột biến chuẩn có một cha H, một hunk tại dòng 155, numstat `1/1`. Phản chứng staged vẫn cho output N4 với `cmp=0`, nhưng diff hai đầu phát hiện ba hunk và numstat `3/3`. |
| D1-F3 · P3 | **VÁ SINH LỖI MỚI** | Đã bỏ giờ đoán của r1. Mốc chạy r2 phù hợp thời gian commit. Tuy nhiên, mục 6a quy kết quả `cmp` cho log không có bản ghi ấy, mục 7 chưa phân biệt rõ lượt bị chặn với lượt thành công. |
| D1-F4 · P3 | **ĐÃ VÁ THẬT** | Mục 11 đã thống nhất với N8. Mô phỏng nhánh Windows xác nhận 93 đột biến và hai ID bị bỏ qua. K6 nhận fixture một ID nhưng fixture này thiếu bằng chứng M3(a). |

Tỷ lệ đóng lớp theo §12 là **3/4 = 75%**. Có một lớp mới ở lượt 2. Chưa có hai chuyển tiếp liên tiếp dưới 50%.

## 3. FINDINGS

### D1-F3 — P3 — `doi-chieu-thieu-dinh-danh-luot-do`

**Vị trí** `ops/specs/wp2051.md:10–16,198,206–207,264` và `ops/specs/wp2051/do/do-r2.log:1–23`.

Giờ chạy r1 đã được xử lý đúng bằng cách thừa nhận không đo được. Hồ sơ r2 phát sinh hai điểm chưa chính xác.

- Dòng 198 nói `do-r2.log` ghi phép `cmp` với `m.txt`. Toàn bộ log không có lệnh hoặc mã thoát của phép so ấy.
- Dòng 207 ghi hai lần đo đều có `NGƯỜI_GIỮ 0`. Riêng log r2 ghi nhận hai lần gọi, trong đó lần đầu bị chặn. Cần phân biệt số lần gọi với số kết quả hợp lệ.

**Bằng chứng tự đo**

| Sự kiện | UTC ngày 27-12-2026 |
|---|---|
| Commit r1 | 12:11:28 |
| Bắt đầu lượt `m2` | 12:31:38 |
| `ai-dang-giu` bị chặn theo ghi chú log | 12:32:14 |
| `ai-dang-giu` có `NGƯỜI_GIỮ 0` | 12:32:20 |
| Kết thúc lượt `m2` | 12:34:46 |
| Commit r2 | 12:36:26 |

`grep -n cmp do-r2.log` trả 1. Tôi tự chạy `cmp m.txt m2.txt`, nhận rc 0. Cả hai có cùng SHA-256 `218a17e413c7324945f675ae02c4895503f37fc1ece20bc041dca6e6a826e9ff`.

**Đề xuất sửa.** Tại mục 6a, tách kết quả so có thể tái lập khỏi những dữ kiện đã ghi trong log gốc. Tại mục 7, ghi riêng lần bị chặn và lần đo hợp lệ. Kiểm đóng lớp bằng cách đối chiếu từng khẳng định với dòng log tương ứng và chạy lại `cmp`. Tránh sửa hồi tố log gốc hoặc suy thời điểm cho lượt r1.

### D2-F5 — P3 — `mien-khai-sai-phep-so-nguyen-dong`

**Vị trí** `ops/specs/wp2051.md:176–182`, đối chiếu `.claude/dev/packet_loop.py:3476–3485,3995–4025`.

Yêu cầu dòng miễn đứng riêng phù hợp §10.2.3. Tuy nhiên, lý giải rằng K6 và K7 đều so nguyên dòng chưa phản ánh đúng mã đang chạy.

K6 gọi `_dong_chu_kho` với chế độ mặc định, có `splitlines()` và `strip()`. K7 dùng `tho=True`, chỉ tách LF/CRLF và giữ khoảng trắng.

**Bằng chứng tự đo**

Tôi thực thi nguyên các hàm K6 và K7 trên fixture cùng H, không cung cấp báo cáo Windows hoặc run mutant.

| Comment giả lập | K6 | K7 |
|---|---:|---:|
| Dòng miễn chuẩn | 0 | 0 |
| Sai SHA | 12 | 12 |
| Có khoảng trắng bao quanh dòng miễn | **0** | 12 |
| Ngăn bằng `U+000C` | **0** | 12 |
| Ngăn bằng `U+2028` | **0** | 12 |
| Nối lý do vào cuối dòng | 12 | 12 |
| Thiếu lần lượt từng trường metadata | 0 | 0 |

**Đề xuất sửa.** Giữ yêu cầu nguyên dòng và bốn trường bắt buộc. Ghi rõ người lập biên bản phải tự kiểm dòng miễn trên nội dung comment gốc vì K6 có bước chuẩn hóa. Dùng các fixture khoảng trắng, ngắt trang và thiếu metadata để khóa cách diễn giải. Tránh mở rộng write set sang sửa cổng.

## 4. Kết quả tự đo

### N1, N3 và N4

Đã lấy bản thử bằng `git show` từ nhánh wp2028, áp bằng `git apply` trên clone của base và tạo commit tạm trong scratch.

| Đối tượng | Git OID |
|---|---|
| H thử | `a870ea247478518673b14b8eb809baee25b7bc25` |
| Tree H | `c88ed3ce21a80f034d2ecc0135c3f8efc87537a3` |
| M chuẩn | `dccc7495a46bd2a161e025b3af85184979b172f9` |
| Tree M | `c16fa3144e57af9f5b1e0fb87548394f2d7f9fdc` |
| Phản chứng staged | `034e6a61a27c1caed2e6eb3ded10ca6bc2ee404e` |

Tree H khớp chính xác tree bản thử của đặc tả.

Mỗi lượt dùng một clone mới, sạch, helper ban đầu `0644`. Chạy trực tiếp bằng lệnh được giao.

```bash
python3 .claude/dev/agy_route_test.py > out.txt 2>&1; echo "rc=$?"
```

| Lượt | Ca qua | Đột biến giết | rc Python | rc `cmp` |
|---|---:|---:|---:|---:|
| Base | 22/22 | 95/95 | 0 | 0 |
| N1 bản thử | 23/23 | 95/95 | 0 | 0 |
| N4 `copy2` | 22/23 | 95/95 | 1 | 0 |
| N4 có thay đổi staged | 22/23 | 95/95 | 1 | 0 |
| N4 gỡ bước 3 | 22/23 | 95/95 | 1 | 1 |
| N4 đổi `t` | 22/23 | 95/95 | 1 | 1 |
| N4 xóa neo P0/O2 | 3/23 | 91/95 | 1 | 1 |

N1 và N4 khớp nguyên văn mẫu trong đặc tả. Tám đối chứng output rỗng, thiếu byte cuối, thừa dòng và tráo hai mẫu đều trả `cmp=1`.

Ba phản chứng N4 lần lượt sinh `PermissionError`, tín hiệu mang tên `doi_t` và thông điệp `mat neo hang P0/O2: 0`. Cả ba đều bị bác đúng.

### Khóa điểm thay của N4

Phản chứng staged được dựng trên H đặt ca mới cuối `CA`, rồi đưa thay đổi vị trí ca vào index trước khi thay `copyfile`.

| Phép kiểm | Kết quả |
|---|---|
| `git diff -U0` trước commit | Khớp đột biến chuẩn, `cmp=0` |
| `git diff -U0` sau commit | 0 byte |
| `git diff -U0 H M` | Ba hunk tại 155, 722, 727 |
| `git diff --numstat H M` | `3 3` |

N4 r2 loại đúng phản chứng này trước khi tính kết quả bộ test. Đột biến chuẩn có đúng một cha, một hunk và một dòng thay trong thân `Ban.tao_ban`.

### M1, M2 và quét lớp

Đo trực tiếp hai lời gọi `bang` của M2.

| Thuộc tính | `copyfile` | `copy2` |
|---|---:|---:|
| Mode nguồn | `0444` | `0444` |
| Mode đích | `0644` | `0444` |
| `st_mode & stat.S_IWUSR` | 128 | 0 |
| Chốt neo P0/O2 | Đạt | Đạt |
| Chốt mode | Đạt | `TinHieuChotCa` |
| Mode nguồn sau `finally` | `0644` | `0644` |
| Nội dung nguồn và đích | Trùng | Trùng |

M1/M2 đủ cụ thể về nguồn, đích, thứ tự kiểm, thông điệp và phục hồi nguồn. N4 phát hiện việc chép mode bằng bit quyền ghi.

Phép thử bổ sung trên bản sao riêng với helper `0444`, trong tiến trình hiện tại không có capability vượt DAC, cho kết quả sau.

| Đối tượng | Base | H thử |
|---|---|---|
| `ragy_b1_tra_lai_co_bytecode` | `PermissionError` | Qua |
| W2 | `PermissionError` | `GIET` đúng ca đích |
| W3 | `PermissionError` | `GIET` đúng ca đích |

Lượt bổ sung này được ghi riêng. Lượt thông tin bằng `capsh` vẫn là `not_measured`.

Quét lớp xác nhận dòng 152 thuộc lớp lỗi. Bản helper của vòng đột biến ở dòng 896 vẫn giữ `0444` và nguyên nội dung trong phép thử W2/W3. Đường ghi đi qua bản do `tao_ban` tạo.

Hai biểu hiện ngoài write set tại `packet_loop_test.py` và `idiom_py_test.py` phù hợp nợ #2046. Không phát hiện thêm biểu hiện trong tệp mục tiêu.

### N5 và N6

`git diff --name-only <base>...<H>` trả đúng `.claude/dev/agy_route_test.py`. `git diff --check` trả 0. Numstat `26 3`, dưới trần ADR-0053.

Đã chạy nguyên lệnh N6.

```bash
python3 -m ruff check --select F --output-format concise .claude/dev/agy_route_test.py
```

| Cây | Finding | rc | `cmp` với hiện vật |
|---|---|---:|---:|
| Base | F541, 535:55 | 1 | 0 |
| H thử | F541, 538:55 | 1 | 0 |

Câu nguồn F541 giữ nguyên từng byte. Đối chứng F821 thay F541, nhân đôi F541, chuyển F541 sang `RuntimeError` và chèn ngắt trang đều phân biệt được khi đọc đúng dòng vật lý.

**N6 đủ cho phạm vi hiện tại.** Bare Ruff vẫn `failed` với rc 1 do lỗi nền, delta bằng 0. Ruff pin/probe contract đạt riêng với `RUFF_CONTRACT 3 []`, rc 0.

### N7, N8 và lời miễn

`k7_run` nhận fixture hợp lệ với rc 0. Mười một biến thể sai gồm jobs rỗng, thiếu trang, skipped, failure, sai attempt, run ID, SHA, workflow, run failure, run chưa hoàn thành và sai kiểu ID đều trả 12.

Điều kiện kiểm thủ công bốn trường của lời miễn cần được giữ. Check đã `failed` vẫn phải xử lý bằng `mien_cong:` tương ứng theo ADR-0060 và §10.2.3.

### Phân loại Windows theo đúng thứ tự M3

| Phạm vi | Bước đầu khớp | Windows | M9 |
|---|---:|---|---|
| Base → HEAD đặc tả | 3 | `not_required` | Không |
| Base → H mã thử | 2 | `required` | Có |

Bước 1 không khớp vì `ops/specs/**` nằm ngoài làn lưu trữ M8. Đã chạy `_phan_loai_windows` và `_cham_m9` trên cả hai phạm vi.

**PR mã là `required`.** Revision này chờ lời miễn Windows hợp lệ neo H. Mô phỏng nhánh `nt` cho đúng 93/93 và hai ID POSIX, chưa chứng minh thực thi Windows native hoặc M3(a). Ngoại lệ M3(a.1) của #1748 không áp dụng.

## 5. BẢNG LỚP

Đã kiểm sáu JSON lịch sử bằng `kiem-verdict`, tất cả trả 0. Đếm lại theo ADR-0069 Q3 và Q4.1 trên tập slug phân biệt của từng lượt khác `approve`.

Nguồn lịch sử gồm wp2028 tại `8759eb82924320755272b927770663d730448382` và wp2045 tại `6292fc6fc9b5b996851f9691a9dd662eebcb467d`.

| `class_slug` | Kế thừa vào wp2045 | Lượt wp2045 | Tổng wp2045 | Vào wp2051 | Finding lượt 2 | Phép kiểm đóng lớp |
|---|---:|---|---:|---:|---|---|
| `do-nen-khong-truyen-loi` | 2 | 1,2,3 | 5 | 2 | Không | rc trực tiếp và `cmp` toàn output |
| `mau-so-dot-bien-theo-nen` | 2 | 1 | 3 | 2 | Không | 95 Linux, 93 Windows, hai ID POSIX |
| `ruff-chi-so-tong-so-finding` | 0 | 1,2,3 | 3 | 2 | Không | So mã, câu nguồn và số lần |
| `dot-bien-khong-khoa-diem-thay` | 2 | — | 2 | 2 | D1-F2 đóng | Diff H→M bác thay đổi staged |
| `tin-hieu-khong-dung-chot-ca` | 2 | — | 2 | 2 | Không | Ba phản chứng N4 bị bác |
| `thieu-ket-qua-tung-job` | 2 | — | 2 | 2 | Không | Đủ trang, đúng attempt, mọi job xanh |
| `doi-chieu-thieu-dinh-danh-luot-do` | 0 | 2,3 | 2 | 2 | D1-F3 · P3 | Đối chiếu từng kết quả với log gốc |
| `thu-tu-ca-khong-khop-nghiem-thu` | 0 | — | 0 | 0 | D1-F1 đóng | Bỏ ca mới rồi so danh sách có thứ tự |
| `trang-thai-do-windows-khong-nhat-quan` | 0 | — | 0 | 0 | D1-F4 đóng | Mục 11 thống nhất với N8 |
| `mien-khai-sai-phep-so-nguyen-dong` | 0 | — | 0 | 0 | D2-F5 · P3 | Kiểm comment gốc và đối chứng ký tự phân cách |

**Mục 10 đếm đúng cả bảy lớp kế thừa.** Hai lớp chỉ xuất hiện một lần ở wp2045 được loại đúng.

Lượt 2 có hai finding mở thuộc hai lớp, đều P3. Theo Q4.1, lượt `approve` không tăng số lần xuất hiện. Hai lớp kế thừa tái xuất ở lượt 1 giữ nguyên ba lần. Chưa chạm dừng cứng.

## 6. Trạng thái và giới hạn

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, dòng khai trên snapshot, lịch sử lớp, N1, N3, N4 và phản chứng, N5, delta N6, fixture K7, Ruff contract, doctrine-scan 20 tệp |
| `failed` | Bare Ruff trên base và H với F541 nền |
| `skipped` | Không có ca bị bỏ qua trong các lượt Linux chuẩn |
| `not_run` | Windows native, CI PR, full mutant audit thật, selftest toàn kho |
| `not_measured` | `capsh`, tiến trình giữ capability vượt DAC, người dùng thường, độ mới remote, model và effort phục vụ |

`capsh` trả 1 với `unable to raise CAP_SETPCAP for BSET changes: Operation not permitted`.

Snapshot đầu và cuối khớp, `cmp=0`. HEAD, tree, diff, index, untracked, ignored và các hiện vật được kiểm không có delta quan sát được. Không sửa tệp trong checkout review. Các commit thử không ký chỉ tồn tại trong scratch.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** đóng hoặc miễn hai P3 theo M1, duyệt băm, lease, review mã trên H thật, bằng chứng CI, N7, lời miễn N8 hợp lệ và các điều kiện merge còn lại. Verdict này chỉ áp cho đặc tả r2.

## 7. Bản ghi verdict

**`/tmp/wp2051-d2/dac_ta-2.json`**

SHA-256 `03a362ef0dfb949fc4961a4de388990eb6c4d7608209a9521902d32ea59c207b`

Bảng lệnh, SHA, tree, mã thoát và hash output của chín lượt đo nằm tại `/tmp/wp2051-d2/measurements.tsv`.

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2051-d2/dac_ta-2.json --truoc ops/specs/wp2051/review/verdict_lop/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2051 dac_ta-2 ket_luan=approve
rc=0
```

KET_LUAN: approve
