# REVIEW ĐẶC TẢ wp2130 — lượt 2

**Đề nghị sửa. Còn 4 finding thuộc 4 lớp, gồm 3 P2 và 1 P3.** R2 đã sửa đúng danh sách kế thừa. Bản thử tái lập được, nhưng còn vấn đề về biên thân sau khi cắt chữ ký, hiệu lực của mục sổ lượt 1 và thẩm quyền kích hoạt Mission.

## Định danh lượt review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Nhánh | `ops/wp2130-spec-r1`, checkout detached cùng OID |
| `reviewed_sha` | `93999a7bedb53e37a3e46fb75ee432174b696155` |
| Tree | `fef2b0433bdbe05c6ba4766563b71743c520a509` |
| Base được giao | `848aa3963602780333c813b3fe54d7efd031a24c` |
| Spec blob | `e75819a0cc282d6cdb2f52ac587e3e03a342fe53` |
| SHA-256 r2 | `9d9c90d2b49364aa2f92616b6a208b54a38fe23602f38e42254fc77bf2d7df77` |
| Trạng thái | `proposed`, chưa đóng băng, chưa cấp lease/generation |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Session | `01a2be10-fc31-7893-a08f-3faebae31408` |
| Run | `a7719676c36c4de88aefb11d8638e45f` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |
| Trục review | `spec`, `standards_security` |

Băm blob Git và bản checkout khớp trước khi đọc đặc tả. Model và effort thực phục vụ theo biên nhận launcher chưa đo được. Executor dự kiến là `google_antigravity`, chưa có lượt thi công để xác minh họ model.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `d9375ed13cc9f33088bbd310adca154f5ac1cab7`, đặc tả có SHA-256 `8af5aeba7df0907d99f659fb1cea4c62aed759a3d4be12deeb968366fecd70f3`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| W2130-D1-F1 — `lich-su-lop` | **ĐÃ VÁ THẬT** | Ba verdict wp2124 qua validator. Đếm được sáu lớp đủ điều kiện kế thừa. R1 thiếu một lớp, r2 khớp đủ 6/6. [Đính chính trên #2130](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161339194) cũng khớp. |
| W2130-D1-F2 — `kiem-than-sai-bien-rao` | **VÁ HỜ** | R2 bỏ khẳng định tuyệt đối về phần dư. Hai cách đọc vẫn cho kết quả khác nhau trên ca thiếu rào đóng và định nghĩa liên kết sau rào. Đã tái hiện trên chính nội dung mục sổ #2130. |
| W2130-D1-F3 — `nghiem-thu-thieu-phan-chung` | **VÁ SINH LỖI MỚI** | Đã bổ sung đúng phản chứng và lịch đo. Các phép đo cho rc kỳ vọng, nhưng dòng 117 mới khẳng định N3 xanh khi chỉ có bằng chứng cho bước strict tại máy. |

### Đếm lại lịch sử kế thừa

Nguồn `wp2124` tại `d185db24f62f89398b3a354da353a3457730b497`.

| Lớp | L1 | L2 | L3 | Số lần |
|---|---|---|---|---:|
| `mien-ci-hau-merge-thieu-neo` | Có | Có | Có | 3 |
| `thieu-chot-tham-quyen-e5` | Có | Có | Có | 3 |
| `kiem-than-sai-bien-rao` | Có | Có | Có | 3 |
| `delta-doc-claims-sai-truong` | Có | Có | Có | 3 |
| `hoi-e2-khong-thieu-nguon-luc` | — | Có | Có | 2 |
| `hop-dong-packet-thieu-truong` | Có | Có | Đóng | 2 |

Hai chuyển tiếp của wp2124 đúng `3/8` và `1/6`. Việc tách theo ADR-0069 Q3, Q4 có căn cứ.

## FINDINGS

### W2130-D1-F2 — P2 — `kiem-than-sai-bien-rao`

**Vị trí** `ops/specs/wp2130.md:76–98,147–148`, `ops/specs/wp2130/do/ban-thu.diff:22–29,42–43`.

R2 đã thu hẹp lời khẳng định trong đặc tả về 14 mẫu rõ nghĩa. Tuy nhiên, câu quy phạm trong ADR vẫn áp phép cắt cho mọi thân thuộc hai schema. Với một số thân trước đây bị loại, phép cắt mới khiến khả năng công nhận phụ thuộc cách hiểu biên khối YAML.

**Bằng chứng tự đo**

Dùng mapping thật của [8160796940](https://github.com/ducthangho/tra-luat/issues/2124#issuecomment-8160796940), Pandoc GFM, PyYAML và `do_mau.py`.

| Thân sau cắt | Pandoc GFM kết hợp PyYAML | `do_mau.py` |
|---|---|---|
| Đủ rào | Một CodeBlock, đúng 12 khóa | Nhận |
| Thiếu rào đóng | Một CodeBlock, cùng 12 khóa | Bác |
| Có định nghĩa liên kết sau rào | Một CodeBlock, cùng 12 khóa | Bác |
| Văn bản thường sau rào | CodeBlock và Para | Bác |
| Mapping trần, `...`, chú thích | Cùng mapping | Nhận |

Đã lặp lại hai ca bất đồng trên nội dung [8161325285](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161325285). Trước khi cắt CK, cả hai cách đọc đều bác. Sau khi cắt, cách đọc theo GFM nhận lại mapping gốc.

Mapping bốn khóa `uy_quyen_thuong_truc.v1` thiếu rào đóng cũng cho kết quả khác nhau.

`do_mau.py` chỉ là phép đo thông tin. Sự bất đồng cho thấy đặc tả chưa xác định cách xử lý trường hợp còn mơ hồ sau khi áp ngoại lệ mới. Theo protocol §8.3, chuyển biểu hiện sang nợ ngoài phạm vi chưa đủ để đóng lớp.

**Đề xuất sửa**

Tại M1 và mục *Chữ ký tự nối*, giữ phép cắt đúng một lần. Quy định cách xử lý khi chưa xác định được toàn bộ phần còn lại có đúng khuôn, chẳng hạn chưa công nhận mục sổ cho đến khi có căn cứ xác định. Không cần dựng parser riêng.

Khóa bằng năm ca trên, mapping thường trực và scalar chứa backtick. Tránh siết nhầm những thân trần vốn hợp lệ.

### W2130-D2-F1 — P2 — `muc-so-khong-dung-khuon`

**Vị trí** `ops/specs/wp2130.md:50–51,153–154`, ADR-0067 dòng 62–64, ADR-0069 Q4 mục 2 và Q6.

Đặc tả ghi đã có mục sổ neo lượt 1 cho lớp `kiem-than-sai-bien-rao`. Comment thực tế vẫn có chữ ký nằm ngoài khối YAML. Chính ngoại lệ cần để công nhận hình dạng đó đang được đề xuất trong packet này và chưa có hiệu lực.

**Bằng chứng tự đo**

Đọc trực tiếp [issuecomment-8161325285](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161325285) hai lần qua GitHub.

| Thuộc tính | Kết quả |
|---|---|
| `luc` verdict lượt 1 | `2026-12-28T19:05:53Z` |
| `created_at` và `updated_at` | `2026-12-28T19:11:12Z`, bằng nhau |
| `luc` verdict lượt 2 | `2026-12-28T19:22:02Z` |
| SHA, băm r1, slug, lượt | Khớp |
| Mapping bên trong | Đủ 12 khóa |
| `bac:` | Không thấy |
| Phần sau rào đóng | 59 byte, gồm một LF và CK |
| Toàn thân theo GFM | `CodeBlock`, `HorizontalRule`, `Para` |
| Sau phép cắt đề xuất | Một `CodeBlock`, mapping hợp lệ |

Đây là cùng cơ chế với D4-F1 của wp2046. Điều kiện thời gian đạt, nhưng hình dạng toàn thân chưa đủ căn cứ công nhận theo luật hiện hành.

**Đề xuất sửa**

Tại mục 7 và hồ sơ điều phối, phân biệt rõ mục sổ đã đăng với mục sổ đã đủ điều kiện theo luật đang hiệu lực. Đối soát thẩm quyền xử lý khoảng trống chuyển tiếp trước khi dựa vào neo này để tiếp tục.

Khóa bằng readback nguyên văn, ca đã sửa comment, ca bị bác và hai biên thời gian Q6. Không sửa comment cũ hoặc dùng comment tạo sau `luc` lượt 2 để thay neo lượt 1. Áp dụng sớm chính M1 sẽ tạo vòng phụ thuộc thẩm quyền.

### W2130-D2-F2 — P2 — `kich-hoat-mission-thieu-quyet-dinh-start`

**Vị trí** `ops/specs/wp2130.md:129–141`, `ops/mission_start/cli.py:127–152,190–194`, `ops/mission_start/schema.py:97–98`, `ops/mission_start/reconciler.py:317`.

Mục 6 đã phân biệt đúng quyết định duyệt hướng và quyết định yêu cầu bắt đầu Mission. Đây là phần đã khắc phục so với wp2124 D3-F2.

Tuy nhiên, danh sách các mốc chủ kho còn thiếu quyền E4 để chạy bộ xử lý canonical trên đường kích hoạt thực tế. Bộ xử lý hiện hành kiểm `e4_live_activation.v1`, bao gồm định danh Mission, revision, băm, lệnh, phiên bản mã và hạn.

**Bằng chứng tự đo**

Dùng `MissionStartReconciler`, `verify_e4` với kênh Memory và fixture `MissionStartTest` có runner GitHub giả lập hoàn toàn.

| Đối chứng | Kết quả |
|---|---|
| Quyết định start đúng, thiếu khối E4 | `ConfigError` |
| Thiếu URL E4 | rc 2, không tạo event |
| E4 đúng lệnh, đúng cây | rc 0, event và projection `running` |
| E4 cho lệnh khác | rc 11, `HOLD`, không ghi |
| E4 bị thu hồi hoặc sai tree | rc 2, không ghi |

Cây `ops/mission_start` trên base và master đọc lại đều là `6ab853a4e30993af608480b8f7809ae4613b2dc8`.

[Quyết định kích hoạt Mission #2009](https://github.com/ducthangho/tra-luat/issues/2009#issuecomment-8113469181) cũng thể hiện tiền lệ ghi E4 cùng yêu cầu start.

**Đề xuất sửa**

Bổ sung tại mục 6 điều kiện xác minh quyền chạy bộ xử lý canonical theo hợp đồng đang hoạt động trước khi xử lý lệnh start. Có thể dùng chung một quyết định bền nếu đủ nội dung cho cả hai nghĩa vụ.

Khóa bằng ca đủ ý chí start nhưng thiếu E4, sai `command_id`, sai tree và E4 hết hạn. Tránh suy quyền thực thi từ việc chủ kho duyệt `plan_hash`, đồng thời tránh chép lại toàn bộ schema vào đặc tả.

### W2130-D1-F3 — P3 — `nghiem-thu-thieu-phan-chung`

**Vị trí** `ops/specs/wp2130.md:113–124`, đặc biệt dòng 117.

Câu mới khẳng định khi đổi `_Generated` thành `_Xenerated` thì “N2, N3 vẫn xanh”. N3 được định nghĩa ở dòng 122 là CI PR và mọi check bắt buộc của ruleset.

**Bằng chứng tự đo**

Đổi ký tự trên r2 tạo tree `92ff7c2f99875986a968131d334fda1d4c6a5b48`. N1 phát hiện, N2 và strict cục bộ đều rc 0.

Tuy nhiên, stdout lượt 1 dòng 195 ghi rõ N3 trên PR tương lai là `not_run`. Fixture `_c1106` cũng cho K2 rc 12 khi một job bắt buộc đỏ hoặc `skipped`.

**Đề xuất sửa**

Đổi dòng 117 thành kết luận đúng phạm vi đo, ghi N2 và bước `doc-claims-check --strict` tại máy vẫn xanh, còn CI PR chưa chạy.

Giữ ca thay ký tự CK và đối chứng job bắt buộc bị bỏ qua. Không dùng kết quả một bước để chứng nhận toàn bộ N3.

## BẢNG LỚP

Nguồn L1 là `d9375ed`, L2 là `93999a7`. OID đầy đủ đã ghi phía trên. Nguồn kế thừa wp2124 gồm `992cc73`, `13619f5`, `fd86993`, lưu tại `d185db2`.

| `class_slug` | Finding | Mức mở | Nguồn | Phép kiểm và hướng đóng lớp |
|---|---|---|---|---|
| `lich-su-lop` | W2130-D1-F1 | Đóng | wp2124 L1–L3, L1–L2 | Khớp tập sáu slug |
| `kiem-than-sai-bien-rao` | W2130-D1-F2 | P2 | wp2124 L1–L3, L1–L2 | Xử lý thống nhất ca chưa rõ sau cắt |
| `nghiem-thu-thieu-phan-chung` | W2130-D1-F3 | P3 | L1–L2 | Giới hạn lời khai N3 theo phép đo |
| `muc-so-khong-dung-khuon` | W2130-D2-F1 | P2 | wp2046 L4, L2 | Xác minh toàn thân theo luật hiệu lực |
| `kich-hoat-mission-thieu-quyet-dinh-start` | W2130-D2-F2 | P2 | wp2124 L3, L2 | Kiểm ý chí start và quyền E4 thực thi |
| `hop-dong-packet-thieu-truong` | — | — | wp2124 L1–L2, L2 | YAML hợp đồng parse được, K1 nhận nguồn ghim |
| `thieu-chot-tham-quyen-e5` | — | — | wp2124 L1–L3, L2 | Giữ các mốc E5 và audit riêng |
| `mien-ci-hau-merge-thieu-neo` | — | — | wp2124 L1–L3, L2 | M8 và ADR-0073 §6 đủ đường dẫn |
| `hoi-e2-khong-thieu-nguon-luc` | — | — | wp2124 L2–L3, L2 | Không đặt E2 mặc định |
| `mien-thieu-dieu-kien-ghi-ho` | — | — | wp2124 L1, L2 | Không dùng lời miễn |
| `delta-doc-claims-sai-truong` | — | — | wp2124 L1–L3, L2 | Strict chuẩn, không có bộ so delta riêng |
| `doi-base-bo-sot-dau-vao` | — | — | wp2124 L1, L2 | Đổi Q6 ngoài hunk kích hoạt dừng |
| `hoi-to-thieu-moc-hieu-luc` | — | — | wp2124 L1, L2 | Có first-parent, giữ hạn và thu hồi |
| `n4-gom-nham-readback-mission` | — | — | wp2124 L3, L2 | `rb/` chỉ chứa 14 mẫu |
| `chu-ky-dung-mot-chuoi` | — | — | L1–L2 | 232 biến thể thay/xóa bị loại |
| `neo-thoi-gian-va-bac` | — | — | L1–L2 | Đúng biên thời gian, sửa và bác |
| `pham-vi-cau-luat` | — | — | L1–L2 | 118 tệp mỗi cây, đủ ba câu trỏ |
| `cay-va-pham-vi-diff` | — | — | L1–L2 | Tree khớp, hai tệp, +21/−3 |
| `review-class-va-tran` | — | — | L1–L2 | Classifier `sensitive`, hai OID hợp lệ |
| `windows-m3-va-m9` | — | — | L1–L2 | M3 bước 3, M9 không bắt buộc |
| `lich-do-adr-0072` | — | — | L1–L2 | Chỉ chạy phép kiểm tập trung |

**Tổng cộng 21 lớp đã xét, 4 lớp mở, 4 finding.**

Tỷ lệ hội tụ L1 → L2 là **1/3 = 33,3%**. Hai lớp mới mở trong lượt này không thuộc mẫu số L1.

`kiem-than-sai-bien-rao` đã xuất hiện lần thứ tư theo ADR-0069 Q3–Q4, tính cả hai lần kế thừa. Cần mục sổ mới neo đúng `lop=kiem-than-sai-bien-rao loai=dac_ta luot=2`. Lần xuất hiện thứ năm là dừng cứng. Chưa có hai chuyển tiếp liên tiếp dưới 50% trong wp2130. Chốt lặp `finding_id` trên đường state vẫn phải được xét độc lập.

## TỰ ĐO

### 1. Môi trường, N1 và phạm vi

Linux x86_64, Python 3.13.18, Git 2.43.0, Pandoc 3.1.3, PyYAML 6.0.3 và PyYAML 6.0.1 khi chạy `python3 -I`.

Dung lượng trống ban đầu khoảng 199 MiB, thấp hơn kích thước checkout đầy đủ. Đã dùng clone mới `--shared --no-checkout` dưới `/tmp`, sparse checkout, đầy đủ index Git và các tệp được cổng tham chiếu. `core.abbrev=7`, lịch sử không shallow.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD~ HEAD~2` | 0 | Khớp chuỗi được giao |
| `sha256sum ops/specs/wp2130.md` | 0 | Khớp r2 |
| `git show HEAD:ops/specs/wp2130.md \| sha256sum` | 0 | Khớp checkout |
| `git clone --no-checkout --shared` | 0 | Clone tạm riêng |
| `git checkout --detach <base>` | 0 | Đúng `848aa39` |
| `git apply "$DO/ban-thu.diff"` | 0 | Áp sạch |
| `git add -A`, `git write-tree` | 0 | Đúng tree công bố |
| `git diff --cached --check` | 0 | Sạch |
| `git diff --cached -U1 \| cmp - "$DO/ban-thu.diff"` | 0 | Khớp byte |
| `git diff --check <base> <H_thử>` | 0 | Sạch |

Commit thử độc lập `2d71be490ef5c1b916d944735f3e6f1fc2722962`, đúng một cha là base.

```text
T(H) = bea11f3c93da54b9be487a0e7c1d9f94933d2c8e

19  2  docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
2   1  docs/adr/0069-dung-som-vong-va.md
```

Tái dựng r1 cho tree `bd6f175e8e5eda8568d0a19320d181cebac3942b`, đổi ký tự CK cho tree `0220b9ee0e88dad1d20ad05cf1de4050b740dcf5`, đúng số liệu lịch sử của đặc tả.

Master đọc trực tiếp từ GitHub trong clone tạm đã tiến tới `fc4df4d0112536a27952c2dfaa27cf32cccb8610`. Hai ADR không đổi. Dựng lại theo mục 7 cho tree `7aac14af331acca920448b80efb1212b3210b243`, N2 đạt cả hai lệnh. Không thay baseline được giao.

Đối chứng sửa bất đẳng thức thời gian Q6 ngoài hunk cho `git apply --check` rc 0 và `git diff --quiet` trên hai ADR rc 1. Điều kiện dừng ở mục 7 bắt được trường hợp này.

### 2. N2 và bước strict của N3

| Phép đo | rc | Dấu dương hoặc lỗi đúng đích |
|---|---:|---|
| `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | Sạch, 72 ADR, 72 dòng §20 |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | Sạch, 21 tệp, 0 chỗ chép |
| `cmp` hai output N2 với hiện vật | 0 | Khớp byte |
| `python3 scripts/tl.py doc-claims-check --strict --json` | 0 | `ok=true`, 139 tệp, 0 hard flag, 394 advisory |
| Đổi `_Generated` thành `_Xenerated` | 0/0/0 | N2 và strict cục bộ cùng xanh, N1 lệch |
| Xóa trạng thái ADR-0069 | 9 | Thiếu dòng trạng thái |
| Đổi khoảng trắng INV-01 | 9 | Đơn vị khóa K01 lệch |
| Thêm `wp2130_d2_khong_ton_tai` trong backtick | 2 | L12 `TEST_ID_UNKNOWN` |
| Fixture K2, job đỏ hoặc skipped | 12/12 | Thiếu CI đúng tiêu chí |

Lần strict đầu rc 2 với 31 `PATH_MISSING` do sparse checkout. Sau khi bổ sung đường dẫn được tham chiếu và tag lịch sử `luu-tru/wp1748-t-g2`, phép đo hoàn chỉnh đạt. SHA-256 output strict đạt là `0a93193419c3218f13b1c38fc2f1e27d0d752a2eb17fbf4b54437067cafff23e`.

Phản chứng đầu dùng tên `r999999_…` không đổi màu do vượt giới hạn bốn chữ số của regex legacy. Đã dùng ID packet hợp lệ về cú pháp và xác nhận lỗi đúng L12.

Workflow `ci.yml:407–408` có bước strict thực thi trực tiếp. **N3 toàn bộ trên PR vẫn `not_run`.**

### 3. M1 và readback GitHub

`python3 -I "$DO/do_mau.py" "$DO"/rb/*.json` rc 0. Output khớp `do-mau.txt` từng byte.

Đã đọc lại [#1995](https://github.com/ducthangho/tra-luat/issues/1995), [#2051](https://github.com/ducthangho/tra-luat/issues/2051), [#2046](https://github.com/ducthangho/tra-luat/issues/2046), [#2124](https://github.com/ducthangho/tra-luat/issues/2124) và [#2130](https://github.com/ducthangho/tra-luat/issues/2130).

- 14/14 mẫu khớp ID, URL, `body`, `created_at` và `updated_at`.
- 8 thân không có LF trước CK, 6 thân có một LF.
- Cả 14 mẫu không có CR. Sau cắt đều có đúng một khối rào YAML chứa mapping 12 khóa.
- 10 mục `xet_lai_cach_lam` đạt kiểm kiểu, slug, đối tượng verdict, khoảng thời gian và điều kiện chưa sửa sau phép cắt đề xuất.
- Không thấy dòng đầu `bac:` trong tập comment đã đọc.
- Bốn mục `khac` không dùng làm neo Q6.

CK dài 58 ký tự. Chuỗi trong đặc tả, bản thử và script đo trùng nhau.

| Phản chứng | Kết quả |
|---|---|
| Thân rào + CK | Nhận |
| Thân trần + CK | Nhận |
| Chữ ký lệch một ký tự | Không cắt, bác |
| Chữ ký lặp | Cắt một, bác phần còn lại |
| Văn bản thường sau rào rồi CK | Bác |
| LF sau CK hoặc CK dùng CRLF | Không cắt, bác |
| Tài liệu YAML thứ hai trước CK | Bác |
| Không có CK | Giữ nguyên |
| Thiếu rào đóng hoặc định nghĩa liên kết | Hai cách đọc bất đồng |
| Mapping trần có `...` và chú thích | Nhận |

Đã thay và xóa từng vị trí của CK trên hai dạng thân, tổng cộng 232 biến thể. Không biến thể nào được script nhận.

Giới hạn đo vẫn tồn tại khi thân gửi kết LF cộng chữ ký thiếu LF đầu tạo đúng cùng chuỗi byte với thân không kết LF cộng CK nguyên vẹn.

### 4. Phạm vi quy phạm và hồi tố

Quét `git grep` và kiểm tra đoạn nối dòng trên 118 tệp mỗi cây thuộc `docs/`, `.claude/skills/`, `CLAUDE.md`, `CONTEXT.md`. Không phát hiện câu quy phạm thứ tư cần sửa về hình dạng thân mục sổ.

Ba câu trỏ và vị trí mục mới khớp M1. Tám vị trí cổng ở §20 không có kết quả tìm kiếm cho hai schema hay `doc-so`.

Thử mapping `uy_quyen_thuong_truc.v1` đủ bốn khóa, hạn đúng 30 ngày. Sau cắt chữ ký, mapping đạt hình dạng. Ca hết hạn và thu hồi vẫn bị loại khi áp điều kiện thời gian độc lập.

Một comment cũ trước đây chưa đạt hình dạng nhưng còn hạn có thể lần đầu đạt hình dạng sau khi M1 có hiệu lực. Chưa đo được trường hợp cấp quyền thật chịu tác động này. Mâu thuẫn về nhãn ghi hộ đã được ghi thành nợ.

### 5. Hợp đồng Packet, Mission và E5

Khối YAML mục 1 parse thành công. `mission_issue` là số nguyên 2128. Hai đường dẫn `exact` khớp diff, `depends_on` rỗng. Các trường do Dispatcher bổ sung và băm đóng băng sẽ được kiểm tại mốc tương ứng.

`_spec_merge` nhận nguồn ghim OID r2, bác ref trần.

Đọc trực tiếp [Mission #2128](https://github.com/ducthangho/tra-luat/issues/2128) và chạy `parse_mission_issue`, rc 0. Kết quả hiện hành là R1, `proposed`, `plan_hash` bằng `901a752d75d11d01d14851d44895bcdf77d369489c304d4c2d8dc03d70ec28cc`.

[Comment 8160811330](https://github.com/ducthangho/tra-luat/issues/2128#issuecomment-8160811330) xác nhận R1 không còn duyệt được. R2 sẽ lập sau review đặc tả.

Phép thử `MissionStartReconciler` trên Memory cho kết quả sau.

| Quyết định giả lập | Kết quả |
|---|---|
| Chỉ duyệt băm | `mismatch` |
| Duyệt Mission, R2, băm nhưng thiếu ý chí start | Event và projection `running` |
| Duyệt và yêu cầu bắt đầu đúng Mission | Event và projection `running` |
| Nêu sai tên Mission trong câu quyết định | Event và projection `running` |
| Sai băm | `mismatch` |
| Quyết định bị bác | `revoked` |
| Ghi hộ thiếu ngữ cảnh | `HOLD` |
| Thiếu `expected_state_revision` | `invalid_schema` |
| R2 thiếu cửa sổ đóng | `HOLD` |

Mục 6 đã đặt nghĩa vụ kiểm nội dung quyết định mà máy chưa phân biệt đầy đủ. Thiếu sót về E4 ghi ở W2130-D2-F2.

Fixture `_c1106` cho K4 chỉ có model hợp lệ rc 0. Thiếu review, sai H hoặc sai băm stdout đều rc 12. Vì vậy việc tách audit E5 của chủ kho khỏi kết quả K4 là đúng.

Dẫn nguồn hậu merge qua ADR-0060 M8 và ADR-0073 mục 6 đủ để lần theo D10, lease cuối và `kiem-dong-wp`.

### 6. Review Class, lease và Windows

`_tinh_lop_tu_write_set` trả `sensitive` cho từng ADR và cả hai đường dẫn.

Hai OID khai báo ADR-0053, ADR-0055 đều cho `git cat-file -e` rc 0 tại commit khai báo, rc 128 tại cha đầu, và có mặt trong first-parent của cả base được giao lẫn master đọc lại.

`ai-dang-giu` ban đầu rc 12 do sandbox chặn kết nối. Sau khi đọc đủ ref trong clone tạm, so 282 cặp tên và SHA với máy chủ khớp, cả hai lệnh trả rc 0, `NGƯỜI_GIỮ 0`.

Chưa có closure phái sinh của lease tương lai để xác minh.

**Windows theo đúng thứ tự ADR-0060 M3**

| Bước | Kết quả trên diff sản phẩm |
|---|---|
| 1. PR lưu trữ M8 | Không khớp |
| 2. Đường dẫn, dòng mã nhạy nền hoặc khai `windows: required` | Không khớp |
| 3. Toàn bộ tệp Markdown trong `docs/**` | Khớp, dừng |

**Windows = `not_required`. M9 = không bắt buộc.**

`_phan_loai_windows` và `_cham_m9` xác nhận kết quả. Đối chứng thêm khai báo `windows: required` làm classifier chuyển sang `required`.

Nếu nhập cả nhánh hồ sơ vào diff sản phẩm, classifier trả Windows `required`, M9 `True` do `do_mau.py`. Cần giữ việc tách hồ sơ như mục 3 đã quy định.

### 7. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, N1, N2, strict cục bộ sau bổ sung dữ liệu, 14 readback, lịch sử kế thừa, classifier, validator |
| `failed` | Hình dạng neo Q6 theo luật hiện hành, đối chứng biên thân, khẳng định N3 xanh, đường kích hoạt thiếu E4. Strict ban đầu thiếu tệp đã khắc phục trong clone |
| `skipped` | Không có phép đo bắt buộc nào của lượt này bị bỏ qua |
| `not_run` | Selftest toàn bộ, Ruff, Windows, full mutant audit, CI PR, CI master, kích hoạt Mission thật |
| `not_measured` | Mission R2 thật, closure lease tương lai, commit tạm của tác giả `ae81ecc…`, model/effort thực phục vụ, các gate H/M tương lai |

Đã dọn clone cùng toàn bộ fixture thử. Snapshot đầu và cuối giữ nguyên HEAD, tree, index, diff, untracked và ignored. Băm tổng nội dung tại hai mốc đều là `35eb3c4c4fc3c5fb94cf41461c1ebee3aa135b4b87757f940724f51e496ebfe3`.

`/tmp/.git` là mount `tmpfs` chỉ đọc, rỗng, có sẵn trước lượt. Không tạo hoặc sửa mount ấy.

Không sửa checkout được giao, không đăng lên GitHub, không gọi LIVE và không sử dụng lời miễn.

## Bản ghi verdict_lop.v1

**Đường dẫn** `/tmp/wp2130-d2/dac_ta-2.json`

**SHA-256** `dad4b8866e1c86356e2b3a3b9fc25cedfb4071c0e6aa24cbdb0ecdb27a7e814e`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2130-d2/dac_ta-2.json --truoc ops/specs/wp2130/review/verdict_lop/dac_ta-1.json

kiem-verdict HỢP LỆ: wp2130 dac_ta-2 ket_luan=changes_requested
rc=0
```

JSON có 4 finding, 5 dòng `bang_lop` theo tập bắt buộc Q5 và đủ 3 dòng `doi_chieu`. Đã kiểm lại sau khi dọn scratch, rc 0.

KET_LUAN: request_changes
