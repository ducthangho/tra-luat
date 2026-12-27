# REVIEW ĐẶC TẢ — wp2051 r1, lượt 1

**Yêu cầu sửa. Còn 4 finding mở, gồm 0 P0, 0 P1, 2 P2 và 2 P3.**

Bản thử M1/M2 hoạt động đúng trên Linux. Hai vấn đề chặn approval nằm ở bằng chứng N3 và cách xác minh đột biến N4. Có thể sửa cả hai mà vẫn giữ phương án nghiệm thu trực tiếp do chủ kho chọn.

## 1. Định danh và preflight

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2051-spec-r1` |
| `reviewed_sha` | `ac98e033c890345c07a42d2b8fd45c02f77db4f3` |
| Tree | `140905da18f283361eef2db436d1ffe4d94c3c8a` |
| Base | `00e522e5defaf43051eb945a68da48f20251bb0f` |
| Đặc tả | `ops/specs/wp2051.md`, revision 1, `proposed` |
| Blob | `b6d5fc437bd1b82f9b9770b09f71f761964d9063` |
| SHA-256 | `e82ba736c06cb84dccce8f9be829a1343f72b9c9bf4029d592bfb76af18cc2bf` |
| Review Class | `sensitive`, classifier xác nhận |
| Write set mã | `.claude/dev/agy_route_test.py` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Run ID | `b4e74f5e2d864950bb59afa1dd6e9698` |
| Model và effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Sandbox | `workspace-write`, giữ checkout review chỉ đọc |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8 |

Blob nguồn và bản local khớp băm trước khi đọc và sau review. `_spec_merge` xác nhận nguồn ghim OID hợp lệ. Chưa có lease hay generation thi công.

### Kiểm dòng khai

| Dòng | Kết quả |
|---|---|
| 4 — ADR-0055 | Đúng một dòng, không có ADR-0052, ba phép kiểm OID trả `0/128/0` |
| 5 — ADR-0053 | Đúng một dòng, ba phép kiểm OID trả `0/128/0` |
| 6 — ADR-0069 | Đúng nguyên văn |
| ADR-0060 | Áp mặc định theo ADR-0062 |

Clone không shallow. Đã kiểm lịch sử first-parent của `origin/master` được giao. Chưa đo độ mới của remote GitHub.

## 2. FINDINGS

### D1-F1 — P2 — `thu-tu-ca-khong-khop-nghiem-thu`

**Vị trí** `ops/specs/wp2051.md:85,123–125,178–188`.

N3 yêu cầu ca mới đứng cuối `CA`. Mục 6a lại ghi bản thử đạt N3 trong khi bản thử đặt ca mới ở đầu.

**Bằng chứng tự đo**

Dựng lại bản thử bằng `git apply` trên base, thu được đúng tree `c88ed3ce21a80f034d2ecc0135c3f8efc87537a3` mà đặc tả khai.

Đối chiếu danh sách bằng AST cho kết quả sau.

| Phép kiểm | Kết quả |
|---|---|
| Số ca base/H | 22/23 |
| Vị trí ca mới | 1 |
| `CA_H[1:] == CA_base` | True |
| `CA_H[:-1] == CA_base` | False |
| `DB`, `CHI_POSIX` giữ nguyên | True |

N1 vẫn trả 0 và `cmp` trả 0. Dòng tổng không chứng minh được thứ tự mà N3 quy định.

Tôi chuyển riêng ca mới xuống cuối trong scratch, tạo commit `589bd4c05c1cbeb269916bd03af72e19f80e4421`. N3 đạt, N1 và N4 vẫn khớp từng byte, Ruff giữ nguyên một F541.

**Đề xuất sửa.** Giữ yêu cầu N3, ghi rõ vị trí cuối ngay tại M2 và cập nhật bản thử cùng bảng bằng chứng mục 6a. Kiểm đóng lớp bằng `CA_H == CA_base + [ragy_tao_ban_nguon_chi_doc]`.

### D1-F2 — P2 — `dot-bien-khong-khoa-diem-thay`

**Vị trí** `ops/specs/wp2051.md:108–114,126–138`.

N4 yêu cầu một commit tạm với đúng một hunk nhưng chỉ định `git diff -U0` không có hai đầu so sánh.

Trên clone sạch của commit tạm, lệnh này trả 0 và xuất 0 byte. Trước commit, nó bỏ qua thay đổi đã nằm trong index.

**Bằng chứng tự đo**

Tôi dựng phản chứng từ bản thử đã đạt N3, đưa riêng thay đổi thứ tự `CA` vào index, rồi thay đúng `copyfile` thành `copy2`.

| Phép kiểm | Kết quả |
|---|---|
| `git diff -U0` trước commit | Một hunk tại dòng 155 |
| So diff ấy với đột biến chuẩn | `cmp=0` |
| `git diff -U0` sau commit | 0 byte, rc 0 |
| `git diff -U0 HEAD^ HEAD` | Ba hunk tại 155, 722, 727 |
| `git diff --numstat HEAD^ HEAD` | `3 3` |

Commit phản chứng là `73e627577deb63e488b2e9f3a91b54a989bff65e`.

Chạy bộ test thật trên clone mới của commit ấy vẫn cho đúng hai dòng N4, `rc=1`, `cmp=0`. Vì vậy output và phép kiểm diff hiện tại chưa chứng minh đột biến chỉ thay đúng một câu.

**Đề xuất sửa.** Gọi commit đột biến là `M`, xác nhận cha trực tiếp duy nhất của `M` là `H`, rồi dùng `git diff -U0 H M` trên toàn cây. Đòi đúng một tệp, một hunk, `+1/−1`, đúng câu lệnh trong thân thực thi của `Ban.tao_ban`. Chạy trên clone sạch của chính `M`.

Không cần dựng lại công cụ đo hay khối shell.

### D1-F3 — P3 — `doi-chieu-thieu-dinh-danh-luot-do`

**Vị trí** `ops/specs/wp2051.md:10–13,178–181,195–197`.

Mốc thời gian của bằng chứng không khớp mốc đóng gói đặc tả.

**Bằng chứng tự đo**

| Sự kiện | UTC ngày 27-12-2026 |
|---|---|
| Author và committer của HEAD | 12:11:28 |
| Launcher bắt đầu review snapshot | 12:12:04 |
| Đặc tả khai đã đo `ai-dang-giu` | Khoảng 12:15 |
| Đặc tả khai đã đo r1 | 12:20–12:45 |

Hai mốc đo được khai đều nằm sau thời điểm snapshot đã được giao review. Tôi tái lập được tree và các output Linux chính, nhưng chưa xác minh được nguồn thời gian của các lượt tác giả khai.

**Đề xuất sửa.** Đối chiếu lại timestamp với log gốc của từng lượt, ghi đúng múi giờ và liên kết lượt đo với SHA/tree tương ứng. Nếu không có timestamp đáng tin cậy thì ghi chưa đo được thời điểm.

### D1-F4 — P3 — `trang-thai-do-windows-khong-nhat-quan`

**Vị trí** `ops/specs/wp2051.md:155–164,232–238`.

N8 quy định revision này chỉ có đường miễn. Dòng 234 lại xếp N8 cùng các phép đo có thể thực hiện sau push hoặc trên Windows.

**Bằng chứng tự đo**

Đọc `main()` và mô phỏng riêng nhánh chọn nền xác nhận Windows loại đúng hai đột biến POSIX, còn 93 đột biến. Bộ chạy không xuất danh sách kết quả từng ID.

Tôi thực thi `k6` và `kiem_windows_json` trên fixture. Báo cáo chỉ chứa một ID M2 `passed` vẫn cho K6 trả 0. Báo cáo đó không đủ M3(a).

**Đề xuất sửa.** Mục 11 tách N7 và CI PR khỏi N8. Ghi N8 chờ lời miễn hợp lệ neo H, lượt Windows nếu được phép chạy chỉ cung cấp thông tin.

## 3. Kết quả tự đo

### N1, N3, N4 và các phản chứng

Mỗi lượt dùng một clone mới dưới `/tmp/wp2051-d1`, helper ban đầu `0644`. Lệnh chạy trực tiếp là

```bash
python3 .claude/dev/agy_route_test.py > out.txt 2>&1; echo "rc=$?"
```

| Lượt | Ca qua | Đột biến giết | rc Python | rc `cmp` |
|---|---:|---:|---:|---:|
| Base | 22/22 | 95/95 | 0 | 0 |
| N1 bản thử | 23/23 | 95/95 | 0 | 0 |
| N4 `copy2` | 22/23 | 95/95 | 1 | 0 |
| N4 gỡ bước 3 | 22/23 | 95/95 | 1 | 1 |
| N4 đổi tên `t` | 22/23 | 95/95 | 1 | 1 |
| N4 xóa neo P0/O2 | 3/23 | 91/95 | 1 | 1 |
| N1 ca mới đứng cuối | 23/23 | 95/95 | 0 | 0 |
| N4 ca mới đứng cuối | 22/23 | 95/95 | 1 | 0 |
| N4 có thêm thay đổi trong index | 22/23 | 95/95 | 1 | 0 |

Ba phản chứng được yêu cầu đều bị N4 bác đúng. Tám đối chứng output rỗng, thiếu byte cuối, thừa dòng và tráo hai mẫu đều cho `cmp=1`.

Văn bản kỳ vọng N1 và N4 khớp nguyên văn output thật.

### M1/M2 và chốt mode

Đo trực tiếp hai lời gọi `bang` của M2.

| Thuộc tính | `copyfile` | `copy2` |
|---|---:|---:|
| Mode nguồn | `0444` | `0444` |
| Mode đích | `0644` | `0444` |
| `st_mode & stat.S_IWUSR` | 128 | 0 |
| Chốt neo P0/O2 | Đạt | Đạt |
| Chốt mode | Đạt | `TinHieuChotCa` |
| Mode nguồn sau `finally` | `0644` | `0644` |

M1/M2 đủ cụ thể về nguồn, đích, kiểm bit, tín hiệu và phục hồi nguồn. N4 có khả năng phát hiện hồi quy mà không cần dựng lại quyền DAC. Chưa đo trực tiếp trên tiến trình đang giữ capability vượt DAC.

### N5 và N6

`git diff --name-only <base>...<H>` trả đúng `.claude/dev/agy_route_test.py`. `git diff --check <base>...<H>` trả 0. Numstat `26 3` trên một tệp.

Đã chạy nguyên lệnh Ruff của N6.

```bash
python3 -m ruff check --select F --output-format concise .claude/dev/agy_route_test.py
```

| Cây | Finding | rc | `cmp` với hiện vật |
|---|---|---:|---:|
| Base | F541, 535:55 | 1 | 0 |
| H thử | F541, 538:55 | 1 | 0 |
| H đặt ca mới cuối | F541, 538:55 | 1 | 0 |

Câu nguồn F541 giữ nguyên từng byte. Các đối chứng đổi F541 thành F821, nhân đôi F541 và chuyển F541 sang câu `RuntimeError` đều phân biệt được khi đọc toàn bộ output và câu nguồn.

**N6 đủ cho phạm vi một finding nền hiện tại.** Bare lint vẫn đỏ với rc 1. Delta bằng 0. Ruff pin/probe contract đạt riêng với `RUFF_CONTRACT 3 []`, rc 0.

### N7, N8 và lời miễn

Thực thi các hàm K6, K7 và `k7_run` của `packet_loop.py` trên fixture.

- Run hợp lệ trả 0. Chín biến thể sai gồm jobs rỗng, thiếu trang, skipped, failure, sai attempt, run ID, SHA, workflow và run failure đều trả 12.
- Không có bằng chứng hoặc miễn thì K6 và K7 trả 12.
- Miễn sai SHA bị cả hai bác.
- Lần lượt bỏ từng trường lý do, phạm vi, hạn và điều kiện thay thế vẫn cho K6/K7 trả 0/0.

Điều kiện kiểm thủ công bốn trường tại dòng 166–172 cần được giữ. Run đã thất bại phải giữ `failed` và xử lý theo `mien_cong:`.

### Phân loại Windows theo đúng thứ tự M3

| Phạm vi | Bước đầu khớp | Windows | M9 |
|---|---:|---|---|
| Base → HEAD đặc tả | 3 | `not_required` | Không |
| Base → H mã thử | 2 | `required` | Có |

Bước 1 không khớp vì `ops/specs/**` nằm ngoài làn lưu trữ M8. Đã gọi `_phan_loai_windows` và `_cham_m9` trên cả hai phạm vi.

**PR mã là `required`.** N8 chặn khi chưa có lời miễn hợp lệ. Ngoại lệ M3(a.1) của #1748 không áp dụng.

### Quét lớp mục 3

Đã kiểm các đường sao chép và ghi tệp trong `agy_route_test.py`. Dòng 152 thuộc lớp lỗi. Dòng 896 không có đường ghi vào bản helper của vòng đột biến. W2 và W3 đều đi qua ca sử dụng bản sao do `tao_ban` dựng.

Hai biểu hiện ngoài write set ở `packet_loop_test.py` và `idiom_py_test.py` đã được ghi nhận trong đặc tả. Không phát hiện thêm biểu hiện trong tệp mục tiêu.

## 4. BẢNG LỚP

Đã kiểm sáu JSON lịch sử bằng `kiem-verdict`, tất cả trả 0. Đếm lại theo ADR-0069 Q3 và Q4.1 trên `findings` của từng lượt có kết luận khác `approve`.

Nguồn lịch sử là wp2028 tại `8759eb82924320755272b927770663d730448382` và wp2045 tại `6292fc6fc9b5b996851f9691a9dd662eebcb467d`.

| `class_slug` | Kế thừa vào wp2045 | Lượt wp2045 | Tổng wp2045 | Vào wp2051 | Finding lượt này | Kiểm đóng lớp |
|---|---:|---|---:|---:|---|---|
| `do-nen-khong-truyen-loi` | 2 | 1,2,3 | 5 | 2 | Không | rc trực tiếp và `cmp` toàn output |
| `mau-so-dot-bien-theo-nen` | 2 | 1 | 3 | 2 | Không | 95 Linux, 93 Windows, hai ID POSIX |
| `ruff-chi-so-tong-so-finding` | 0 | 1,2,3 | 3 | 2 | Không | So mã, câu nguồn và số lần |
| `dot-bien-khong-khoa-diem-thay` | 2 | — | 2 | 2 | D1-F2 · P2 | Diff trực tiếp H→M, bác thay đổi staged |
| `tin-hieu-khong-dung-chot-ca` | 2 | — | 2 | 2 | Không | Ba phản chứng N4 bị bác |
| `thieu-ket-qua-tung-job` | 2 | — | 2 | 2 | Không | Đủ trang, đúng attempt, mọi job xanh |
| `doi-chieu-thieu-dinh-danh-luot-do` | 0 | 2,3 | 2 | 2 | D1-F3 · P3 | Đối chiếu mốc UTC với log gốc |
| `thu-tu-ca-khong-khop-nghiem-thu` | 0 | — | 0 | 0 | D1-F1 · P2 | So danh sách có thứ tự |
| `trang-thai-do-windows-khong-nhat-quan` | 0 | — | 0 | 0 | D1-F4 · P3 | Mục 11 thống nhất với N8 |

**Mục 10 đếm đúng cả bảy lớp kế thừa.** Hai lớp một lần của wp2045 được loại đúng.

Lượt này có 4 lớp mở với 4 finding. Hai lớp kế thừa xuất hiện lần thứ ba, cần mục sổ `xet_lai_cach_lam` mới theo Q4.2 và Q6.

```text
lop=dot-bien-khong-khoa-diem-thay loai=dac_ta luot=1
lop=doi-chieu-thieu-dinh-danh-luot-do loai=dac_ta luot=1
```

Chưa chạm dừng cứng lần thứ năm. Tỷ lệ hội tụ của wp2051 là `N/A` vì đây là lượt đầu.

## 5. Giới hạn và bản ghi verdict

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, dòng khai trên snapshot, lịch sử lớp, N1, tín hiệu N4 chuẩn và ba phản chứng, N5, delta N6, fixture K7, doctrine-scan 20 tệp |
| `failed` | Bằng chứng N3 bản thử, tính đầy đủ phép kiểm diff N4, bare Ruff với F541 nền |
| `skipped` | Không có ca bị bỏ qua trong các lượt Linux chuẩn |
| `not_run` | Windows native, CI PR, full mutant audit thật, selftest toàn kho |
| `not_measured` | Lượt thông tin `capsh`, tiến trình giữ capability vượt DAC, người dùng thường, độ mới remote, model và effort phục vụ |

`capsh` trả 1 với `unable to raise CAP_SETPCAP for BSET changes: Operation not permitted`. Không suy kết quả lượt thông tin.

Các commit thử chỉ tồn tại trong scratch, dùng commit tạm không ký vì dịch vụ ký không truy cập được trong sandbox. Snapshot checkout đầu/cuối khớp, `cmp=0`. HEAD, tree, diff, index, untracked và ignored không có delta quan sát được. Không sửa tệp trong checkout review.

**Bản ghi `verdict_lop.v1`**

`/tmp/wp2051-d1/dac_ta-1.json`

SHA-256 `3be1d64e4c77c55363123c8f26977d779d5c46d326e2d78a91a8d12c8cc4b4e2`

JSON chứa đúng bốn lớp mở theo Q5. Bảng Markdown giữ đủ bảy lớp kế thừa. Bằng chứng lệnh, SHA, tree, rc và hash output ở `/tmp/wp2051-d1/measurements.tsv`.

```text
$ python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2051-d1/dac_ta-1.json
kiem-verdict HỢP LỆ: wp2051 dac_ta-1 ket_luan=changes_requested
rc=0
```

KET_LUAN: request_changes
