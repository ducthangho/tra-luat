# REVIEW ĐẶC TẢ wp2130 — lượt 1

**Đề nghị sửa. Còn 3 finding thuộc 3 lớp, gồm 2 P2 và 1 P3.** Bản thử tái lập đúng cây công bố. Phép cắt hậu tố hoạt động trên cả 14 comment thật. Hai vấn đề cần giải quyết trước khi approve là thiếu một lớp kế thừa và cách xác định thân hợp lệ sau khi cắt.

## Định danh lượt review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Nhánh | `ops/wp2130-spec-r1`, detached HEAD cùng OID |
| `reviewed_sha` | `d9375ed13cc9f33088bbd310adca154f5ac1cab7` |
| Tree | `3bc37fb63edec59b1d9983107ff9a9336af1fb59` |
| Base | `848aa3963602780333c813b3fe54d7efd031a24c` |
| Spec blob | `42a46ffc5e12b3e502d6d7f0eec7ede028baff93` |
| SHA-256 r1 | `8af5aeba7df0907d99f659fb1cea4c62aed759a3d4be12deeb968366fecd70f3` |
| Trạng thái | `proposed`, chưa đóng băng, chưa có generation/lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Session | `01a2be02-4096-7b10-a7ee-bfb7d88cd8b3` |
| Run | `aae0eced` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |

Đã kiểm băm blob và bản checkout trước khi đọc đặc tả. Hai băm khớp. Model và effort thực phục vụ theo biên nhận launcher chưa đo được. Executor dự kiến là `google_antigravity`, chưa có lượt thi công để xác minh họ model.

## FINDINGS

### W2130-D1-F1 — P2 — `lich-su-lop`

**Vị trí** `ops/specs/wp2130.md:136–138`, ADR-0069 Q3 dòng 60–63 và Q4 dòng 68–74.

Danh sách `hinh_dang_ke_thua` thiếu `hop-dong-packet-thieu-truong`.

Q3 yêu cầu kế thừa mọi lớp đã xuất hiện từ hai lần trở lên ở packet cũ. Việc lớp được đóng ở lượt cuối không xóa hai lần xuất hiện trước đó.

**Bằng chứng tự đo**

Đọc và kiểm ba bản ghi `verdict_lop.v1` từ `d185db24f62f89398b3a354da353a3457730b497`. Cả ba qua `kiem-verdict`, rc 0. Băm đối tượng từng lượt khớp blob đặc tả tương ứng.

| Lớp | L1 | L2 | L3 | Số lần |
|---|---|---|---|---:|
| `mien-ci-hau-merge-thieu-neo` | Có | Có | Có | 3 |
| `thieu-chot-tham-quyen-e5` | Có | Có | Có | 3 |
| `kiem-than-sai-bien-rao` | Có | Có | Có | 3 |
| `delta-doc-claims-sai-truong` | Có | Có | Có | 3 |
| `hoi-e2-khong-thieu-nguon-luc` | — | Có | Có | 2 |
| `hop-dong-packet-thieu-truong` | Có | Có | Đã đóng | 2 |

D1-F7 của wp2124 mang nhãn `VÁ HỜ` ở lượt 2 và `ĐÃ VÁ THẬT` ở lượt 3. Verdict lượt 3 còn ghi rõ phải giữ lớp này khi tách.

Phép trừ tập cho kết quả sáu lớp phải kế thừa, năm lớp đã khai, thiếu đúng một lớp. [Issue #2130](https://github.com/ducthangho/tra-luat/issues/2130) cũng đang mang danh sách năm lớp.

Hệ quả là nếu lỗi hợp đồng Packet tái xuất hiện, bộ đếm dựa trên danh sách hiện tại sẽ bỏ qua nghĩa vụ xét lại cách làm ngay lần đầu tại wp2130.

**Gợi ý vá**

Bổ sung slug còn thiếu ở mục 7 và đồng bộ hồ sơ điều phối. Dẫn ba verdict nguồn, tính theo tập slug mỗi lượt có kết luận khác `approve`. Khóa bằng ca lớp xuất hiện hai lần rồi đóng ở lượt thứ ba. Tránh lọc theo trạng thái mở của lượt cuối hoặc đếm số finding thay số lượt.

### W2130-D1-F2 — P2 — `kiem-than-sai-bien-rao`

**Vị trí** `ops/specs/wp2130.md:76–90`, `ops/specs/wp2130/do/ban-thu.diff:18–30,38–42`, ADR-0067 dòng 62–64, 187–195 và ADR-0069 Q6.

Phép cắt `CK` xác định được chính xác. Tuy nhiên, phần luật được dẫn chiếu sau khi cắt chưa xác định đầy đủ điều kiện kết luận thân đúng khuôn.

ADR-0067 dùng cụm “đúng một khối YAML”. Q6 nói rõ hơn đối với mục sổ, cho phép mapping trần hoặc đúng một khối rào `yaml`. Chưa có quy định chung về rào đóng tường minh và phương pháp xác định toàn bộ phần thân đã được tiêu thụ. Comment cấp hoặc gia hạn ủy quyền thường trực cũng không có câu tương ứng với Q6 về dạng trần và dạng rào.

Trong khi đó, `ban-thu.diff:26–27` khẳng định văn bản khác sau khối vẫn làm comment lệch khuôn.

**Bằng chứng tự đo**

Từ mapping 12 khóa của [comment 8160796940](https://github.com/ducthangho/tra-luat/issues/2124#issuecomment-8160796940), giữ nguyên dữ liệu, bỏ dòng đóng rào rồi nối `CK`. Sau khi cắt hậu tố, kết quả như sau.

| Ca | Pandoc GFM kết hợp PyYAML | `do_mau.py` |
|---|---|---|
| Rào đóng đầy đủ | Một CodeBlock, mapping 12 khóa | `mapping=True` |
| Thiếu dòng đóng rào | Một CodeBlock, cùng mapping 12 khóa | `mapping=False` |
| Rào đóng rồi có định nghĩa liên kết Markdown | Một CodeBlock, cùng mapping | `mapping=False` |
| Văn bản thường sau rào | Có thêm Para | `mapping=False` |

Định nghĩa liên kết dùng trong phản chứng là `[ghi-chu]: https://example.org/info`, nằm sau rào và trước chữ ký.

Với mapping trần, thêm `...` kết thúc tài liệu rồi thêm dòng `# NHAN XET NGOAI VAN BAN` trước `CK`, PyYAML vẫn dựng đúng mapping cũ và `do_mau.py` báo `mapping=True`.

Đã lặp lại ca thiếu rào đóng với mapping bốn khóa `uy_quyen_thuong_truc.v1`. Hai cách đọc vẫn cho hai kết quả khác nhau.

`do_mau.py` chỉ là phép đo thông tin như đặc tả đã khai. Sự khác biệt trên chứng minh cần xác định cách đọc có thẩm quyền trước khi khẳng định kết quả tuyệt đối cho các trường hợp biên.

**Gợi ý vá**

Giữ nguyên phép cắt một lần. Tại mục *Chữ ký tự nối* và câu dẫn Q6, xác định ngắn gọn cách xét toàn bộ phần còn lại, gồm dạng thân được nhận, yêu cầu rào đóng và cách xử lý phần dư ngoài tài liệu. Nếu chủ đích là chỉ bảo toàn luật cũ, giới hạn lời khẳng định ở những trường hợp luật cũ xác định được và xử lý rõ trường hợp chưa xác định.

Khóa bằng mapping thật với rào đóng đủ, thiếu rào đóng, định nghĩa liên kết ngoài rào, chú thích sau dấu kết thúc tài liệu và rào nằm trong scalar. Giữ đối chứng YAML trần và hai kiểu LF của 14 mẫu. Tránh dựng lại một bộ parser riêng hoặc vô tình thu hẹp những comment cũ hợp lệ.

### W2130-D1-F3 — P3 — `nghiem-thu-thieu-phan-chung`

**Vị trí** `ops/specs/wp2130.md:98–115`, `.claude/skills/soan-spec/SKILL.md:48–50,120–127`.

N1–N3 đều có phép đo thực hiện được. Tuy nhiên, mục nghiệm thu chưa ghi phản chứng làm từng tiêu chí đổi màu theo L3 của hướng dẫn soạn đặc tả.

Điều này đáng lưu ý vì ba tiêu chí đang đo các tính chất khác nhau.

**Bằng chứng tự đo**

| Thay đổi thử | N1 | `adr-song` | `doctrine-scan` | `doc-claims-check --strict` |
|---|---|---:|---:|---:|
| Đổi một ký tự trong `CK` | Lệch tree | 0 | 0 | 0 |
| Xóa nhãn trạng thái ADR-0069 | Lệch tree | 9 | — | — |
| Đổi khoảng trắng trong INV-01 | Lệch tree | — | 9 | — |
| Thêm tên selftest không tồn tại | Lệch tree | — | — | 2 |

Đổi riêng `_Generated` thành `_Xenerated` tạo tree `0220b9ee0e88dad1d20ad05cf1de4050b740dcf5`. N1 phát hiện thay đổi này. Ba cổng tài liệu còn lại đều xanh.

**Gợi ý vá**

Thêm một dòng phản chứng và thời điểm đo cho từng tiêu chí. Có thể dùng ngay các ca đã đo trên. Ghi rõ N1 bảo đảm nội dung đúng bản thử, N2 kiểm các bất biến tài liệu, N3 kiểm kết quả CI thực tế. Tránh nâng `do_mau.py` thành cổng mới hoặc yêu cầu chạy full mutant audit.

## BẢNG LỚP

Nguồn L1 hiện tại là `d9375ed13cc9f33088bbd310adca154f5ac1cab7`. Nguồn kế thừa wp2124 là ba lượt tại `992cc73`, `13619f5`, `fd86993`, được lưu ở `d185db2`.

| `class_slug` | Finding | Mức mở | Nguồn | Kết quả hoặc phép kiểm đóng lớp |
|---|---|---|---|---|
| `lich-su-lop` | W2130-D1-F1 | P2 | wp2124 L1–L3, L1 | Đối chiếu đủ sáu slug kế thừa |
| `kiem-than-sai-bien-rao` | W2130-D1-F2 | P2 | wp2124 L1–L3, L1 | Thống nhất kết luận cho rào hở và phần dư |
| `nghiem-thu-thieu-phan-chung` | W2130-D1-F3 | P3 | L1 | Ghi đối chứng đổi màu từng tiêu chí |
| `hop-dong-packet-thieu-truong` | — | — | wp2124 L1–L2, L1 | Hợp đồng r1 có các trường khai báo cần thiết |
| `thieu-chot-tham-quyen-e5` | — | — | wp2124 L1–L3, L1 | Đủ mốc chủ kho, audit tách K4 |
| `kich-hoat-mission-thieu-quyet-dinh-start` | — | — | wp2124 L3, L1 | Quyết định start riêng, đúng Mission, revision và băm |
| `mien-ci-hau-merge-thieu-neo` | — | — | wp2124 L1–L3, L1 | Dẫn M8 và ADR-0073 §6, không miễn |
| `hoi-e2-khong-thieu-nguon-luc` | — | — | wp2124 L2–L3, L1 | Dẫn §10.2.3, không đặt E2 mặc định |
| `mien-thieu-dieu-kien-ghi-ho` | — | — | wp2124 L1, L1 | Không sử dụng miễn dựng sẵn |
| `delta-doc-claims-sai-truong` | — | — | wp2124 L1–L3, L1 | Bỏ bộ so delta, chạy strict chuẩn |
| `doi-base-bo-sot-dau-vao` | — | — | wp2124 L1, L1 | Thay Q6 ngoài hunk kích hoạt dừng |
| `hoi-to-thieu-moc-hieu-luc` | — | — | wp2124 L1, L1 | Có mốc first-parent, giữ hạn và quyết định đã xử lý |
| `n4-gom-nham-readback-mission` | — | — | wp2124 L3, L1 | Thư mục `rb/` riêng, đủ 14 comment |
| `chu-ky-dung-mot-chuoi` | — | — | L1 | 58 vị trí thay và xóa trên hai dạng thân |
| `muc-so-khong-dung-khuon` | — | — | L1 | 14/14 mẫu đúng hình dạng sau cắt |
| `neo-thoi-gian-va-bac` | — | — | L1 | 10 mục neo lượt đúng khoảng thời gian, chưa sửa |
| `pham-vi-cau-luat` | — | — | L1 | Quét 118 tệp mỗi cây, đủ ba câu |
| `cay-va-pham-vi-diff` | — | — | L1 | Tree đúng, hai tệp, +19/−3 |
| `review-class-va-tran` | — | — | L1 | Classifier `sensitive`, hai OID land hợp lệ |
| `windows-m3-va-m9` | — | — | L1 | M3 bước 3, M9 không bắt buộc |
| `lich-do-adr-0072` | — | — | L1 | Chỉ chạy phép kiểm tập trung |

Tổng cộng **21 lớp đã xét, 3 lớp mở, 3 finding**. Lượt đầu của wp2130 nên `doi_chieu` rỗng.

Lớp `kiem-than-sai-bien-rao` đã có hai lần xuất hiện được chuyển sang wp2130 theo Q3. Lượt này là lần thứ ba theo Q4, cần mục sổ `xet_lai_cach_lam` mới neo đúng `lop=kiem-than-sai-bien-rao loai=dac_ta luot=1`. Việc ghi sổ thuộc phiên điều phối. Chưa chạm dừng cứng của wp2130.

## TỰ ĐO

### 1. Môi trường và N1

Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3, Pandoc 3.1.3, Codex CLI 0.180.0. Clone riêng không shallow, `core.abbrev=7`.

`$DO` trỏ tuyệt đối tới thư mục `ops/specs/wp2130/do` trong checkout được giao.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD^` | 0 | Khớp assignment |
| `sha256sum ops/specs/wp2130.md` | 0 | Khớp băm r1 |
| `git show HEAD:ops/specs/wp2130.md \| sha256sum` | 0 | Khớp bản checkout |
| `git clone --no-checkout --no-hardlinks …` | 0 | Clone mới dưới `/tmp` |
| `git checkout --detach <base>` | 0 | Đúng base |
| `git apply "$DO/ban-thu.diff"` | 0 | Áp sạch |
| `git add -A`, `git write-tree` | 0 | `bd6f175e8e5eda8568d0a19320d181cebac3942b` |
| `git diff --check <base> <H_thử>` | 0 | Không lỗi |
| `git diff -U1 <base> <H_thử> \| cmp - "$DO/ban-thu.diff"` | 0 | Khớp từng byte |

Commit thử độc lập `3d5f81ea768929734705cc28e7a7d36b3fb6c6e2`, đúng một cha là base.

```text
17  2  docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
2   1  docs/adr/0069-dung-som-vong-va.md
```

Thay bất đẳng thức thời gian trong Q6 ngoài hunk cho `git apply --check` rc 0 và phép so hai ADR với base rc 1. Mục 7 chặn đúng trường hợp này.

Lần dựng thêm worktree nền gặp `No space left on device`, rc 128. Đã chuyển sang checkout tuần tự hai commit trong clone thử và hoàn thành các phép đo.

### 2. N2 và N3

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | Sạch, 72 ADR, 72 dòng §20 |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | Sạch, 21 tệp, 0 chỗ chép doctrine |
| `cmp` hai output với hiện vật N2 | 0 | Khớp từng byte |
| `python3 scripts/tl.py doc-claims-check --strict --json` trước khi bổ sung tag | 2 | Một hard flag |
| Cùng lệnh sau khi bổ sung tag | 0 | `ok=true`, 139 tệp, 0 hard flag, 394 advisory |

Cả ba lần chạy strict trên nền và ba lần trên bản thử trước khi bổ sung tag đều trả rc 2, cùng JSON và SHA-256 `11cf35efb458017d00731f1dc13f8a30f7178e13025a06f24090e66c83e538e1`.

Đã xác định nguyên nhân cụ thể. Clone ban đầu thiếu commit `f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd` được ADR-0060 dòng 79 dẫn. Tải đủ nhánh vẫn chưa có commit này. Sau `git fetch --quiet --tags origin` trong clone thử, tag `luu-tru/wp1748-t-g2` giải đúng commit, strict chuyển sang rc 0.

SHA-256 JSON strict đạt là `2c308acfb0f670322bb7a49892102006bf61e0ba355ed2dafadf43b986362ad8`.

Workflow `.github/workflows/ci.yml:407–408` có bước strict thực thi trực tiếp. N3 trên PR tương lai vẫn `not_run`.

### 3. M1 và comment thật

`python3 -I "$DO/do_mau.py" "$DO"/rb/*.json` trả rc 0. Output khớp `do-mau.txt` từng byte.

Đối chiếu bằng GitHub connector trên [#1995](https://github.com/ducthangho/tra-luat/issues/1995), [#2051](https://github.com/ducthangho/tra-luat/issues/2051), [#2046](https://github.com/ducthangho/tra-luat/issues/2046) và [#2124](https://github.com/ducthangho/tra-luat/issues/2124).

- 14/14 khớp ID, URL, nguyên văn `body` và `updated_at`.
- 8 thân không có LF ngay trước `CK`, 6 thân có một LF.
- Cả 14 không có CR, sau cắt đều là một khối rào chứa mapping 12 khóa.
- 10 mục `xet_lai_cach_lam` đạt kiểm kiểu, neo slug, băm đặc tả, khoảng thời gian và điều kiện chưa sửa. Không thấy dòng đầu `bac:` trong comment của bốn Issue.
- Bốn mục `khac` không dùng làm neo Q6.

Chuỗi `CK` dài 58 ký tự. Nội dung trong đặc tả, bản thử và `do_mau.py` trùng nhau.

| Phản chứng | Kết quả |
|---|---|
| Thân rào + CK | Nhận |
| Thân trần + CK | Nhận |
| Chữ ký lệch một ký tự | Bác |
| Hai CK liên tiếp | Cắt một, phần còn lại bị bác |
| Văn bản thường sau rào rồi CK | Bác |
| LF sau CK | Không cắt, bác |
| Chữ ký dùng CRLF | Không cắt, bác |
| Không có CK | Giữ nguyên |
| Thiếu rào đóng | Hai cách đọc khác kết quả |
| Chú thích sau dấu kết thúc YAML | PyYAML vẫn nhận |

Đã thử thay và xóa từng vị trí của CK trên cả thân trần và thân rào không có LF cuối. Tổng cộng 232 biến thể, không biến thể nào được nhận.

Giới hạn của phép đo là chữ ký chỉ nhận diện theo hậu tố thực tế. Một thân kết LF cộng chữ ký thiếu LF đầu có thể cho cùng chuỗi byte với thân không kết LF cộng CK chuẩn. Không thể suy ngược duy nhất thân gửi từ byte readback.

### 4. Phạm vi và hồi tố

Quét bằng `git grep` kết hợp đọc các đoạn đã nối dòng trong `docs/`, `.claude/skills/`, `CLAUDE.md`, `CONTEXT.md`, tổng cộng 118 tệp trên mỗi cây. Không phát hiện câu luật thứ tư yêu cầu toàn thân mục sổ là một khối YAML.

Ba câu trỏ trong bản thử khớp vị trí M1 yêu cầu.

Mốc hiệu lực trên first-parent master đã được ghi rõ. Thời điểm, sửa, bác, hết hạn và thu hồi vẫn có hiệu lực độc lập.

Đã thử thêm một comment cấp ủy quyền giả lập đúng 30 ngày. Sau cắt, mapping trước đó không parse được trở thành mapping bốn khóa hợp lệ. Ca hết hạn và ca thu hồi vẫn bị loại khi áp điều kiện thời gian.

Đây là một hệ quả cần lưu ý khi chủ kho duyệt E5. Một comment cũ còn trong hạn có thể lần đầu đạt điều kiện hình dạng. Không tìm thấy comment cấp ủy quyền thường trực thật để đo hệ quả vận hành này. Mâu thuẫn giữa nhãn ghi hộ và khuôn YAML đã được đặc tả ghi thành nợ.

Ngoại lệ đọc hình dạng cũng không thay nghĩa vụ so khớp nguyên văn readback của protocol §7.

### 5. Hợp đồng Packet, Mission và E5

Khối YAML của đặc tả parse được, `mission_issue` là số nguyên 2128, hai đường dẫn `exact` khớp diff, `depends_on` rỗng, executor và environment đúng khai báo.

`_spec_merge` nhận nguồn ghim `refs/heads/ops/wp2130-spec-r1@d9375ed13cc9f33088bbd310adca154f5ac1cab7` và bác ref trần.

Đọc trực tiếp [Mission #2128](https://github.com/ducthangho/tra-luat/issues/2128) bằng GitHub connector rồi chạy `parse_mission_issue`. Kết quả hiện hành là R1, `proposed`, băm `901a752d75d11d01d14851d44895bcdf77d369489c304d4c2d8dc03d70ec28cc`.

[Comment 8160811330](https://github.com/ducthangho/tra-luat/issues/2128#issuecomment-8160811330) xác nhận R1 không còn duyệt được và R2 sẽ được lập sau review đặc tả. R2 chưa tồn tại để kiểm băm và seed.

Đã chạy `MissionStartReconciler` thật với fixture `Memory` cô lập, mô phỏng `gh-2128` revision 2.

| Quyết định hoặc đầu vào giả lập | Kết quả |
|---|---|
| Chỉ duyệt băm | `mismatch` |
| Duyệt đúng Mission, R2 và băm, thiếu ý chí start | Event và projection `running` |
| Duyệt và yêu cầu bắt đầu đúng Mission, R2 và băm | Event và projection `running` |
| Câu quyết định nêu sai Mission nhưng đúng revision và băm | Event và projection `running` |
| Sai băm hoặc URL quyết định ngoài Mission | `mismatch` |
| Quyết định bị bác | `revoked` |
| Comment ghi hộ thiếu trích dẫn hoặc bị sửa | `HOLD` |
| Thiếu `expected_state_revision` | `invalid_schema` |
| R2 thiếu cửa sổ đóng | `HOLD` |

Máy chưa phân biệt được đầy đủ ý chí bắt đầu và tên Mission trong câu quyết định. Mục 6 đã đặt nghĩa vụ kiểm riêng hai điều này, khắc phục vấn đề của wp2124.

Đối chứng `kiem-merge` bằng fixture `_c1106` cho kết quả chỉ có review model hợp lệ rc 0, thiếu cả hai nguồn review rc 12, sai H hoặc sai băm stdout rc 12, CI đỏ rc 12. Việc tách audit chủ kho khỏi K4 ở mục 6 có căn cứ.

Các mốc E5 được giữ đủ. Dẫn nguồn hậu merge qua ADR-0060 M8 và ADR-0073 mục 6 cũng đủ để lần theo yêu cầu D10 và `kiem-dong-wp`.

### 6. Review Class, lease và Windows

`_tinh_lop_tu_write_set` trả `sensitive` cho từng ADR và cả hai đường dẫn.

Hai OID land ADR-0053 và ADR-0055 đều cho `git cat-file -e` rc 0 tại commit khai báo, rc 128 tại cha đầu và có mặt trên first-parent của `origin/master`. Diff sản phẩm nằm trong trần.

`ai-dang-giu` lần đầu trả rc 12 do sandbox chặn kết nối. Đã đọc lại các ref máy chủ trong clone tạm và chạy lại cho cả hai đường dẫn. Cả hai trả rc 0, `NGƯỜI_GIỮ 0`. Chưa xác nhận closure phái sinh của lease tương lai. Tệp policy `.github/coordination/change-impact.v1.json` chưa có ở base.

**Windows theo đúng thứ tự ADR-0060 M3**

| Bước | Kết quả |
|---|---|
| 1. PR lưu trữ M8 | Không khớp |
| 2. Đường dẫn, dòng mã nhạy nền hoặc khai `windows: required` | Không khớp |
| 3. Toàn bộ là Markdown trong `docs/**` | Khớp, dừng |

**Windows = `not_required`. M9 = không bắt buộc.**

`_phan_loai_windows` và `_cham_m9` xác nhận kết quả trên diff sản phẩm. Đối chứng thêm dòng `windows: required` làm classifier chuyển thành `required`.

Đo riêng nhánh hồ sơ cho Windows `required`, M9 `True`, do `do_mau.py` trong `ops/specs/`. Cần giữ đúng việc tách hồ sơ khỏi PR sản phẩm theo mục 3. Không sử dụng lời miễn.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, N1, N2, strict sau bổ sung tag, 14 readback, classifier, kiểm lịch sử và validator verdict |
| `failed` | Strict ban đầu thiếu tag, phản chứng biên thân và đối chiếu danh sách kế thừa |
| `skipped` | Không có ca tự đo bị bỏ qua |
| `not_run` | Selftest toàn bộ, Ruff, Windows, full mutant audit, CI PR và CI master thật |
| `not_measured` | Commit thử tạm của tác giả `0a1c371d…`, Mission R2, closure lease tương lai, model/effort thực phục vụ và các gate H/M tương lai |

Đã dọn clone cùng toàn bộ fixture thử. Snapshot đầu và cuối giữ nguyên HEAD, tree, index, diff, untracked và ignored. Băm tổng nội dung tracked ở hai mốc đều là `00fdd5e691d93b1c73394f4b8610df257a9f42345a03009ffce18d5acd6fa0d3`.

`/tmp/.git` là mount `tmpfs` rỗng chỉ đọc, có sẵn trước lượt. Không tạo hoặc sửa mount ấy. Không đăng gì lên GitHub.

## Bản ghi verdict_lop.v1

**Đường dẫn** `/tmp/wp2130-d1/dac_ta-1.json`

**SHA-256** `960ebd2fd6815bbb916fefae3a1109bef94680f6f8fe16987dc4a88d8408c85c`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2130-d1/dac_ta-1.json

kiem-verdict HỢP LỆ: wp2130 dac_ta-1 ket_luan=changes_requested
rc=0
```

JSON có ba finding, ba dòng `bang_lop` theo tập lớp bắt buộc của Q5 và `doi_chieu` rỗng. Đã kiểm lại sau khi dọn scratch, rc 0.

KET_LUAN: request_changes
