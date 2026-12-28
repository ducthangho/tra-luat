# REVIEW ĐẶC TẢ wp2124 — lượt 3

**Đề nghị sửa. Còn 7 finding thuộc 7 lớp, gồm 2 P1 và 5 P2.**

Tỷ lệ hội tụ lượt này là **1/6 = 16,67%**. Sau lượt trước đạt 3/8, đây là chuyển tiếp thứ hai liên tiếp dưới 50%. Áp dụng **dừng cứng theo ADR-0069 Q4 mục 4**, tách theo Q3 mục 2.

## Định danh lượt review

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2124-spec-r1`, detached HEAD cùng OID |
| `reviewed_sha` | `fd86993a58aeec1296362ecad246b58a47eed9e3` |
| Tree | `ea7035caecb03c9681db43def19b42e03a1c2b56` |
| Base | `70b62c38b9b7f78fd896bdbb399b8a793f141885` |
| Spec blob | `f3d2c3b1b1484b112413c570e718a38c0eb8c60e` |
| SHA-256 r3 | `2c16d45ddf4f16881d3b113b30c30bd9ba74a932f42e16efde5fec003dc16770` |
| Trạng thái | `proposed`, chưa đóng băng, chưa có generation/lease |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `90e3cdbf4364494885d22b05393fbb60` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |

Đã kiểm băm trước khi đọc đặc tả. Blob Git và bản checkout khớp. Đã đọc lại [Issue #2124](https://github.com/ducthangho/tra-luat/issues/2124) và [Mission #2128](https://github.com/ducthangho/tra-luat/issues/2128) qua GitHub.

Provider, execution surface và transport lấy từ `run.json`. Model và effort thực sự phục vụ theo evidence launcher hiện có là `KHONG_DO_DUOC`. Executor dự kiến là Antigravity, chưa có lượt thi công để xác minh họ model thực tế.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `13619f59cf244b0be4d07295f5b8d620e7a0a4d0`, SHA-256 đặc tả `a2ac8433d6d9f17106d296aaea7d1876889b5b618830c44b3788122b7e394dcc`. Đã đọc JSON verdict và stdout của hai lượt trước.

| Finding | Phân loại | Bằng chứng tự đo trên r3 |
|---|---|---|
| D1-F1 | **VÁ HỜ** | Đã tách `kiem-dong-wp` khỏi N7. Năm ca trước và sau D10 trả `12/12/12/12/0`. Tuy nhiên N7 vẫn đòi đo `landed=true` trước M8, trong khi điều kiện `landed` phụ thuộc hoàn tất nghiệm thu từng mục. |
| D1-F2 | **VÁ SINH LỖI MỚI** | Đã tách audit E5 khỏi K4. Biên thời gian K4 cho `0/12/12`. Hai cờ model mới ghi ở §6 bị CLI từ chối rc 2. Cặp cờ thực tế trả rc 0 trên cùng fixture. |
| D1-F3 | **VÁ HỜ** | CRLF thụt 1–3 bị bác đúng. Đột biến bỏ nhận diện riêng thụt 2 và 3 đã bị bắt. Ba đột biến khác vẫn qua 30/30 dù nhận sai mapping 12 khóa. |
| D1-F4 | **VÁ HỜ** | Đã bắt hai JSON bị cắt 4.096 byte và hai báo cáo bỏ L8. Nhưng khi rc 1, xóa `ok` cả hai phía hoặc đổi thành `null` vẫn đạt N3. Đột biến làm mất kiểm bội số advisory vẫn qua 13/13. |
| D1-F7 | **ĐÃ VÁ THẬT** | `mission_issue` là số nguyên 2128. Parser nhận Mission R1, băm canonical, seed, commit, tree, blob, base, dependency và write set khớp. `init` với đủ identity AG giả lập trả rc 0. Điều kiện cho phép kích hoạt Mission được xét riêng ở D3-F2. |
| D2-F1 | **VÁ SINH LỖI MỚI** | Đã bỏ hỏi E2 mặc định cho mọi CI đỏ. Tuy nhiên đường B được chỉ định cho lỗi do chính gói sau merge không đáp ứng điều kiện giữ SHA và không giao write set. D2b bác evidence của commit sửa kế tiếp bằng `neo_head`. |

**Hội tụ theo lớp**

| Chuyển tiếp | Đóng thật | Tỷ lệ |
|---|---:|---:|
| L1 → L2 | 3/8 | 37,50% |
| L2 → L3 | 1/6 | 16,67% |

Hai lớp mới ở L3 không tính vào tử số hoặc mẫu số của chuyển tiếp thứ hai.

Bốn lớp D1-F1, D1-F2, D1-F3, D1-F4 đã xuất hiện ở ba lượt khác nhau. Giữ lịch sử lớp và nghĩa vụ xét lại cách làm theo ADR-0068, ADR-0069 Q4. Dừng cứng chi phối quyết định tiếp tục.

## FINDINGS

### D1-F1 — P1 — `mien-ci-hau-merge-thieu-neo`

**Vị trí** `ops/specs/wp2124.md:158–168`, protocol §10.2.4 và §13.1, ADR-0070 D1–D2, `.claude/dev/packet_loop.py:4394–4445`.

R3 đã chuyển việc kiểm đóng WP sang sau D10. Đây là sửa đổi đúng cho vòng phụ thuộc D4/D5 ở r2.

Vẫn còn vòng phụ thuộc ở điều kiện `landed`. N7 quy định phải đo được `landed: true` trước khi ghi chính N7 là `passed` trong M8. Protocol §10.2.4 đòi `landed` có hậu kiểm đạt và bookkeeping Packet xong, gồm kiểm từng mục nghiệm thu của lease.

Nếu hiểu `landed` là trạng thái đã xác lập, N7 đang phụ thuộc vào kết quả hoàn thành chính nó. Nếu hiểu là giá trị boolean dự kiến ghi trong M8, giá trị ấy chưa có phép đo độc lập.

**Tự đo**

- `_d2b_kiem` vẫn trả danh sách lỗi rỗng và in `D2b ĐẠT` khi bỏ cả `landed` và `nghiem_thu` khỏi đầu vào thử.
- Sau đủ D10, `landed=false` trả rc 12 D2.
- Sau đủ D10, bỏ riêng N7 vẫn rc 0.
- `landed=true` và hai mapping `review`, `windows` rỗng vẫn rc 0 ở fixture.

Cổng máy chỉ kiểm một phần lời khai.

**Gợi ý vá** tại N7 và thủ tục đóng WP. N7 đo trực tiếp bốn mốc, CI master đúng M và các nghĩa vụ hậu kiểm được định danh. Sau khi đối chiếu đủ N1–N7 và bookkeeping, mới lập kết luận `landed` cho M8. Giữ năm ca D10, thêm ca thiếu N7 và thiếu bằng chứng của từng nghĩa vụ. Tránh đưa D4/D5 trở lại điều kiện của `landed`.

### D1-F2 — P2 — `thieu-chot-tham-quyen-e5`

**Vị trí** `ops/specs/wp2124.md:196–200`, `.claude/dev/packet_loop.py:3976,8041–8044`.

R3 chọn đúng hướng tách review model K4 và audit E5 của chủ kho. Tuy nhiên cặp đối số ghi trong đặc tả không tồn tại.

**Tự đo** bằng `_c1106` trên cùng H fixture `1798b215cc06dc51bcd2fda1dccb7bb68318dab7`.

| Cặp cờ | rc |
|---|---:|
| `--model-run --model-stdout` | 2 |
| `--offline-run-json --offline-stdout` | 0 |

CLI báo `unrecognized arguments` với cặp cờ của đặc tả.

**Gợi ý vá** sửa cặp cờ tại §6 theo parser hiện hành. Giữ audit E5 riêng trên #2124, với nguyên văn quyết định, ngữ cảnh, exact H và readback. Khóa bằng fixture chạy đúng argv được công bố, kèm ca sai H, sai băm stdout và thiếu audit E5. Tránh lấy K4 xanh làm bằng chứng chủ kho đã audit.

### D1-F3 — P2 — `kiem-than-sai-bien-rao`

**Vị trí** `ops/specs/wp2124.md:150–154`, `ops/specs/wp2124/do/kiem_than.py:22–61,87–100`, `dot_bien.py`.

Bộ kiểm hiện tại đã xử lý đúng phản chứng CRLF ở lượt 2. Phần ma trận chưa chứng minh đủ các tính chất đã tuyên bố.

Ca `lui_0_dong_trong` có phần giữa gây `ScannerError` khi dựng YAML. Hai ca CR bên trong đều dùng CRLF. Ca bốn backtick cuối không đo khả năng nhận diện rào dài nằm giữa scalar.

**Tự đo**

| Đột biến độc lập | Kết quả `--tu-thu` | Ca độc lập |
|---|---:|---|
| Bỏ nhận diện riêng thụt 2 | 28/30 | Bị bắt |
| Bỏ nhận diện riêng thụt 3 | 29/30 | Bị bắt |
| Bỏ nhận diện rào giữa ở cột 0 | **30/30** | Nhận sai |
| Bỏ nhận diện rào từ bốn backtick | **30/30** | Nhận sai |
| Chỉ cấm CRLF, bỏ CR đơn | **30/30** | Nhận sai |

Cả ba ca độc lập cuối đều dùng mapping 12 khóa từ comment `8158395939`. Rào giữa cột 0 được đặt trong scalar nháy kép nhiều dòng. Pandoc GFM dựng hai `CodeBlock` kẹp một `Para` với rào cột 0 và rào dài.

**Gợi ý vá** bổ sung ba ca độc lập trên và ba đột biến tương ứng. Kiểm trước rằng phần giữa từng ca biên rào là mapping hợp lệ, rồi xác nhận ca chết vì đúng lỗi biên. Giữ đối chứng thụt 4 LF, scalar chứa backtick và thân ngoài phạm vi. Tránh coi YAML hỏng hoặc lỗi setup là bằng chứng bắt được rào.

### D1-F4 — P2 — `delta-doc-claims-sai-truong`

**Vị trí** `ops/specs/wp2124.md:143–149`, `ops/specs/wp2124/do/kiem_dc.py:35–51,73–95`.

Điều kiện kiểm `ok` hiện tại chỉ phân biệt giá trị `True` với mọi giá trị còn lại khi rc 1. Vì vậy một báo cáo thiếu trường hoặc sai kiểu vẫn được coi là đầy đủ. Kiểm số nguyên cũng nhận `bool` cho `files_scanned`.

**Tự đo**

| Thay đổi trên cả hai báo cáo | rc `kiem_dc.py` |
|---|---:|
| Không đổi | 0 |
| Xóa `ok`, giữ rc 1 | **0** |
| `ok=null`, giữ rc 1 | **0** |
| `ok="true"`, giữ rc 1 | **0** |
| `files_scanned=true` | **0** |
| `ok=true`, rc 0, vẫn có hard flag | **0** |
| Tệp bị cắt | 1 |
| Bỏ L8 | 1 |

Đột biến thay phép so byte bằng phép so tập `flags` và `advisories` vẫn qua **13/13**. Ca độc lập giữ nguyên tập và tổng số advisory, đổi bội số hai phần tử, cho bộ gốc rc 1 và mutant rc 0.

**Gợi ý vá** kiểm `type(ok) is bool`, quan hệ giữa `ok`, rc và `flags`, dùng kiểu số nguyên chính xác cho các trường đếm. Bổ sung đối chứng sạch rc 0 và ca đổi bội số giữ nguyên tập. Giữ phép so nguyên byte và hai ca tệp cắt, bỏ lớp. Tránh để hai báo cáo cùng hỏng được nhận là delta hợp lệ.

### D2-F1 — P2 — `hoi-e2-khong-thieu-nguon-luc`

**Vị trí** `ops/specs/wp2124.md:170–175,219–220`, protocol §10.2.3 dòng 1188–1213.

R3 đã phân biệt việc chặn đóng WP với việc hỏi E2 khi còn allowance. Tuy nhiên r3 chỉ định lỗi do chính gói thì mở packet vá, merge xong đi đường B.

Đường B cho bản vá trong kho đòi SHA ứng viên giữ nguyên, diff bản vá không giao effective write set và chủ kho đóng/mở lại PR để dựng bản ghép mới. N7 đang kiểm run `push` trên master tại M đã merge.

**Tự đo** dựng M và một commit merge sửa tiếp chính ADR-0067.

| Mốc | OID |
|---|---|
| M | `aaca36fc562ee060fafb030eea8ae4b3871837a8` |
| M sửa tiếp | `1acbba865c356a899bdff376243a6ce78467d177` |

Diff giao đúng một tệp của write set. Nội dung sửa chỉ có ở M mới. `kiem-dong-wp` với evidence mới gắn vào M cũ trả rc 12 `D2b neo_head`. Đổi riêng `ci_master.head_sha` trong lời khai lại cho rc 0, nên việc đối chiếu REST vẫn bắt buộc.

**Gợi ý vá** tách xử lý lỗi hạ tầng giữ nguyên M, lỗi nền đủ điều kiện B và lỗi nội dung cần corrective packet. Với trường hợp cuối, giữ trạng thái chưa đạt của M và quy định disposition có thẩm quyền cho kết quả cũ. Thử cả ba nhánh, kể cả trường hợp hết allowance. Tránh yêu cầu E2 đóng/mở PR không còn phù hợp hoặc thay evidence M bằng M mới.

### D3-F1 — P2 — `n4-gom-nham-readback-mission`

**Vị trí** `ops/specs/wp2124.md:151–154,269–277`, `ops/specs/wp2124/do/rb-mission-2128.json`.

Lệnh nghiệm thu N4 dùng `rb-*.json`. Commit cuối thêm readback Mission tại chính thư mục ấy, khiến lệnh đọc bảy tệp.

**Tự đo**

| Nguồn | Số tệp | rc |
|---|---:|---:|
| Commit `2f5ce4e` | 6 | 0 |
| HEAD `fd86993` | 7 | **1** |
| HEAD, chỉ `rb-[0-9]*.json` | 6 | 0 |

Dòng lỗi thực tế là `KHONG DAT ... rb-mission-2128.json: dòng đầu không phải ```yaml`.

Ở hai commit, `kiem_than.py`, `ban-thu.diff` và băm đặc tả đều giữ nguyên. Kết quả sáu comment riêng khớp từng byte với `rb.txt`.

**Gợi ý vá** tại N4 và danh mục hiện vật. Dùng danh sách sáu ID chính xác, kiểm đủ và duy nhất, tách readback Mission sang nhóm riêng. Thử thêm tệp Mission, thiếu một ID và thay một ID. Tránh để nội dung thư mục ngoài tập mẫu thay đổi kết quả nghiệm thu.

### D3-F2 — P1 — `kich-hoat-mission-thieu-quyet-dinh-start`

**Vị trí** `ops/specs/wp2124.md:182–188`, ghi chú Mission #2128, protocol §3.1 dòng 160–187, `ops/mission_start/schema.py:279–288`.

§6 quy định chủ kho nêu `plan_hash` và `/mission start` dẫn quyết định duyệt. Chưa khóa nội dung quyết định bền phải duyệt **và yêu cầu bắt đầu đúng Mission, revision và plan_hash**.

Đây là điều kiện riêng của §3.1. Việc chủ kho đồng ý mở Mission trước đó chưa cấp quyền kích hoạt.

**Tự đo** bằng `parse_mission_issue`, `check_match` và `MissionStartReconciler` thật trên kênh `Memory` cô lập, dùng thân Mission #2128 đã đọc lại.

| Nội dung quyết định giả lập | Kết quả |
|---|---|
| Chỉ duyệt `plan_hash` | `mismatch`, không có event |
| Duyệt `gh-2128 R1` và `plan_hash`, không yêu cầu bắt đầu | **Event và projection đều `running`** |
| Duyệt và yêu cầu bắt đầu `gh-2128 R1` với đúng băm | Event và projection đều `running` |

Máy phân biệt revision và băm, nhưng không phân biệt hai ý nghĩa quyết định cuối. Chỉ dựa vào readback `running` sẽ bỏ qua điều kiện thẩm quyền bằng lời của protocol.

**Gợi ý vá** tại §6 và ghi chú Mission. Yêu cầu quyết định nguyên văn bao gồm ý chí bắt đầu, `gh-2128`, R1 và đủ 64 ký tự `plan_hash`. Ghi hộ đúng nhãn, ngữ cảnh và readback, sau đó mới đưa lệnh có ID ổn định vào inbox. Khóa bằng ba ca trên và ca quyết định bị bác. Không suy quyền start từ duyệt hướng hoặc duyệt đặc tả.

## BẢNG LỚP

Nguồn các lượt được cố định như sau.

- L1 `992cc73c4ed6d63e209e889dcd7c54819efd935a`
- L2 `13619f59cf244b0be4d07295f5b8d620e7a0a4d0`
- L3 `fd86993a58aeec1296362ecad246b58a47eed9e3`

| `class_slug` | Finding | Mức mở | Nguồn | Cách kiểm đóng lớp hoặc kết quả |
|---|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | D1-F1 | P1 | L1–L3 | Tách nghiệm thu, kết luận landed và thủ tục D10 |
| `thieu-chot-tham-quyen-e5` | D1-F2 | P2 | L1–L3 | Cặp cờ K4 thật, audit E5 độc lập |
| `kiem-than-sai-bien-rao` | D1-F3 | P2 | L1–L3 | Mapping hợp lệ, rào cột 0, rào dài, CR đơn |
| `delta-doc-claims-sai-truong` | D1-F4 | P2 | L1–L3 | Kiểu trường, báo cáo đầy đủ, bội số advisory |
| `doi-base-bo-sot-dau-vao` | D1-F5 | Đóng | L1–L3 | Đổi Q6 ngoài hunk kích hoạt dừng |
| `mien-thieu-dieu-kien-ghi-ho` | D1-F6 | Đóng | L1–L3 | Không dùng miễn dựng sẵn |
| `hop-dong-packet-thieu-truong` | D1-F7 | Đóng | L1–L3 | Mission 2128, seed và nguồn ghim khớp |
| `hoi-to-thieu-moc-hieu-luc` | D1-F8 | Đóng | L1–L3 | Mốc first-parent, giữ hạn và quyết định |
| `hoi-e2-khong-thieu-nguon-luc` | D2-F1 | P2 | L2–L3 | Giới hạn đường B, xử lý corrective packet |
| `n4-gom-nham-readback-mission` | D3-F1 | P2 | L3 | Khóa sáu ID readback |
| `kich-hoat-mission-thieu-quyet-dinh-start` | D3-F2 | P1 | L3 | Quyết định start có ý chí và đủ identity |
| `chu-ky-dung-mot-chuoi` | — | — | L2–L3 | 59/59 thay, 59/59 xóa ký tự không được nhận |
| `muc-so-khong-dung-khuon` | — | — | L2–L3 | Sáu mẫu nguồn đạt hình dạng |
| `neo-thoi-gian-va-bac` | — | — | L2–L3 | Hai biên thời gian, sửa comment, dòng đầu |
| `pham-vi-cau-luat` | — | — | L2–L3 | Quét 118 tệp mỗi cây, ba câu luật |
| `cay-va-pham-vi-diff` | — | — | L2–L3 | Đúng tree và hai tệp, +21/−3 |
| `review-class-va-tran` | — | — | L2–L3 | Classifier và OID land |
| `windows-m3-va-m9` | — | — | L2–L3 | Phân loại sản phẩm và hồ sơ riêng |
| `lich-do-adr-0072` | — | — | L2–L3 | Phép đo tập trung, chưa chạy bộ nặng |
| `lich-su-lop` | — | — | L2–L3 | Đếm verdict wp2046 và wp2124 |

Tổng cộng **20 lớp đã xét, 7 lớp mở, 7 finding**. Năm finding mang sang giữ nguyên ID và slug. Hai finding mới có cơ chế độc lập.

## TỰ ĐO

### 1. Môi trường và N1

Linux x86_64, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3, Pandoc 3.1.3. Hai clone riêng, không shallow, `core.abbrev=7`. Mọi fixture nằm dưới `/tmp`.

`$DO` là đường dẫn tuyệt đối tới thư mục hiện vật của checkout được giao.

| Lệnh | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} origin/master` | 0 | Khớp assignment |
| `sha256sum ops/specs/wp2124.md` | 0 | Khớp băm r3 |
| `git show HEAD:ops/specs/wp2124.md \| sha256sum` | 0 | Khớp bản checkout |
| `git clone --no-checkout --no-hardlinks …` | 0 | Hai clone mới |
| `git checkout --detach <base>` | 0 | Đúng base |
| `git apply "$DO/ban-thu.diff"` | 0 | Áp sạch |
| `git add -A` và `git write-tree` | 0 | `32f04f5668e274bffc0b0cd24a301927257b4091` |
| `git diff --check <base> <H_thử>` | 0 | Không lỗi |
| `git diff -U1 <base> <H_thử> \| cmp - "$DO/ban-thu.diff"` | 0 | Khớp từng byte |

Commit thử độc lập là `29bedae635b3d1ae7491a2ad1714bed1394a6648`, có đúng một cha là base.

```text
19  2  docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
2   1  docs/adr/0069-dung-som-vong-va.md
```

Đổi riêng một ký tự trong chữ ký tạo tree `dd3afedc51e1d8dc83eba25e27b9ffce972f3928`. Hai cổng N2 vẫn rc 0, N1 phát hiện lệch tree.

Đổi bất đẳng thức Q6 ngoài hunk cho `git apply --check` rc 0 và phép so hai ADR rc 1. §7 chặn đúng.

### 2. N2 và N3

| Lệnh | Base | Bản thử |
|---|---:|---:|
| `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | 0 |
| `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | 0 |
| `python3 scripts/tl.py doc-claims-check --json` | 1 | 1 |
| `python3 scripts/tl.py doc-claims-check --strict --json` | 2 | 2 |
| `cmp` hai JSON thường | 0 | |
| `cmp` hai JSON strict | 0 | |

Đã chạy ba lần mỗi chế độ `doc-claims-check` trên từng cây, cùng mã thoát và nội dung.

- `adr-song` đạt 72 ADR và 72 dòng §20.
- `doctrine-scan` quét 21 tệp, 0 chỗ chép doctrine.
- Xóa dòng trạng thái ADR-0069 làm `adr-song` rc 9.
- Thay khoảng trắng trong INV-01 làm `doctrine-scan` rc 9.

Hai báo cáo thường dài 76.283 byte, đều có SHA-256 `bca7e951f668c62095156e1845cdd500ea84f5ce708adf5df23da7695d02c120`. Khớp hiện vật đã giao.

Có 139 tệp, 394 phát hiện, gồm 1 hard flag và 393 advisory. Hard flag là `SHA_NOT_A_COMMIT` tại ADR-0060 dòng 79.

| Phép thử N3 | rc |
|---|---:|
| `python3 -I "$DO/kiem_dc.py" <base> <h>` | 0 |
| `python3 -I "$DO/kiem_dc.py" --tu-thu` | 0, 13/13 |
| Đổi `reason` một phía | 1 |
| Đổi số lần advisory một phía | 1 |
| `ulimit -f 4`, hai JSON 4.096 byte | 1 |
| Làm rỗng dữ liệu parser surface ở hai clone | 1 |

**Delta N3 thực tế bằng 0.** Hai lệnh gốc vẫn `failed`. Workflow có bước strict tại `.github/workflows/ci.yml:407–408`. Không suy CI PR tương lai xanh từ delta này.

### 3. N4, M1 và hồi tố

| Lệnh hoặc ca thử | rc | Kết quả |
|---|---:|---|
| `python3 -I "$DO/kiem_than.py" --tu-thu` | 0 | 30/30, 30 thân khác nhau |
| `python3 -I "$DO/dot_bien.py"` | 0 | 13/13 |
| `python3 -I "$DO/kiem_than.py" "$DO"/rb-*.json` | **1** | Sáu đạt, Mission bị bác |
| Chỉ sáu readback số | 0 | 6/6 |
| Chữ ký lệch một ký tự | 1 | `NGOAI` |
| Văn bản thừa, chữ ký lặp | 1 | Bác |
| Một LF cuối chữ ký | 0 | Nhận |
| Hai LF cuối chữ ký | 1 | `NGOAI` |
| Thân trần kèm chữ ký | 1 | Bác |
| Khối rào lồng | 1 | Bác |
| Mapping cấp ủy quyền có chữ ký | 0 | Đạt hình dạng |
| Dòng nhãn ghi hộ trước rào | 1 | Bác |

Đã thử thay và xóa từng ký tự trong chuỗi chữ ký dài 59 ký tự. Cả 118 biến thể đều không được nhận theo ngoại lệ mới.

**Biên rào trên mapping 12 khóa**

| Thụt | LF | CRLF | CR đơn |
|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 |
| 1 | 1 | 1 | 1 |
| 2 | 1 | 1 | 1 |
| 3 | 1 | 1 | 1 |
| 4 | 0 | 1 | 1 |

`ban-thu.diff` sửa đủ ba câu trỏ. Chuỗi chữ ký, giới hạn áp dụng cho khối có rào, điều kiện CR, biên rào và mốc first-parent khớp M1.

Quét 118 tệp mỗi cây thuộc `docs/`, `.claude/skills/`, `CLAUDE.md`, `CONTEXT.md`, kết hợp tìm theo từ khóa và nối dòng theo đoạn. Không phát hiện câu luật thứ tư bắt buộc toàn thân mục sổ ngoài ba vị trí đã xét.

Tám vị trí cổng của §20 không có chỗ đọc `uy_quyen_quyet_dinh`, `uy_quyen_thuong_truc` hay `doc-so`. Bảy tệp Python khớp trên base đều thuộc hồ sơ đo lịch sử wp1466.

Mâu thuẫn sẵn có về nhãn ghi hộ của comment ủy quyền thường trực vẫn tồn tại như nợ §9. Kiểm hình dạng không chứng minh danh tính hoặc hiệu lực ủy quyền.

### 4. GitHub và Q6

Đã đối chiếu sáu readback qua GitHub connector, khớp ID, URL, tài khoản, nội dung, `created_at` và `updated_at`.

| Comment | Loại | Kết quả |
|---|---|---|
| [8120469704](https://github.com/ducthangho/tra-luat/issues/2051#issuecomment-8120469704) | `xet_lai_cach_lam` | Đúng khoảng lượt 1 |
| [8158395939](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158395939) | `xet_lai_cach_lam` | Đúng khoảng lượt 3 |
| [8158396479](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396479) | `xet_lai_cach_lam` | Đúng khoảng lượt 3 |
| [8158396979](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396979) | `khac` | Không dùng làm neo Q6 |
| [8158901876](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158901876) | `xet_lai_cach_lam` | Đúng khoảng lượt 4 |
| [8158902559](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158902559) | `khac` | Không dùng làm neo Q6 |

Đối chứng Q6 nhận đúng biên dưới, bác đúng biên trên khi có lượt kế tiếp, bác comment đã sửa và dòng đầu `bac:`. Chữ ký nối cuối không thay dòng đầu.

Đọc lại 26 comment lịch sử trên bảy Issue cho kết quả sau.

- 20 mục có chữ ký đạt hình dạng.
- 3 mục không chữ ký nằm ngoài ngoại lệ mới và parse được mapping theo dạng cũ.
- 3 mục #1995 có hai LF bị loại khỏi ngoại lệ. Thêm một LF thì cả ba đạt.
- [Mục đóng băng #1769](https://github.com/ducthangho/tra-luat/issues/1769#issuecomment-7838206271) đạt hình dạng.

Đọc bốn verdict wp2046 tại `d8a3501fd4bd3afed8364c05b25bda53fa34a262`. Lớp `muc-so-khong-dung-khuon` xuất hiện một lần ở lượt 4. Không có căn cứ dùng sửa đổi hình dạng để mở lại quyết định đã xử lý.

### 5. Mission #2128 và E5

`parse_mission_issue` chạy thành công trên readback. Thân Issue lấy lại từ GitHub khớp nguyên văn.

| Thuộc tính | Kết quả |
|---|---|
| Mission | `gh-2128`, R1, `proposed` |
| `plan_hash` | `901a752d75d11d01d14851d44895bcdf77d369489c304d4c2d8dc03d70ec28cc` |
| Seed commit | `2f5ce4e7f186dd0e24054b776d898a3cc9a660c7` |
| Seed tree | `f62b4ab79491927e6683eaa5e10329bca8057897` |
| Seed SHA-256 | Khớp r3 |
| Base, write set, dependencies, executor, class | Khớp |
| `activation_close_utc` | `2027-01-15T00:00:00Z` |

Thay nội dung JSON không cập nhật băm bị `Hold`. Phép thử cửa sổ nhận thời điểm trước hạn một giây và bác đúng thời điểm đóng.

`_spec_merge` nhận nguồn ghim `refs/heads/ops/wp2124-spec-r1@2f5ce4e7f186dd0e24054b776d898a3cc9a660c7`. Truyền ref trần bị bác. Lease tương lai phải ghép ref và OID theo ADR-0063.

`init --mission null` và thiếu `--mission` đều rc 2. Với `--mission 2128` và đủ identity AG giả lập, rc 0 trong scratch.

**Biên K4**

| Fixture | rc |
|---|---:|
| Chỉ model hợp lệ | 0 |
| Thiếu model và human | 12 |
| Audit trước run đầu một giây | 0 |
| Audit đúng thời điểm run đầu | 12 |
| Audit sau run đầu một giây | 12 |
| Tạo trước, chỉnh sửa sau | 12 |
| Chọn run muộn hơn | 12 |
| Human audit sai H, sai actor hoặc sai Issue | 12 |
| Model sai H hoặc sai băm stdout | 12 |

Đặc tả nhận diện đúng E5 và giữ các mốc chủ kho duyệt băm, cấp lease, audit exact H, duyệt merge. Chưa có quyền nào được thực hiện trong lượt review này.

### 6. N7 và xử lý E2

Đã dựng kho fixture có D5 thực sự hoạt động, commit nhả lease được kiểm qua remote Git cục bộ, hai biên nhận dọn và nguồn D2b hợp lệ. Không dùng lời miễn.

| Thời điểm | N7 | rc | Mốc thiếu |
|---|---|---:|---|
| Trước nhả lease | `not_run` | 12 | D2, D4, D5 |
| Trước nhả lease | `passed` | 12 | D4, D5 |
| Sau nhả, chỉ có đợt 1 | `passed` | 12 | D5 |
| Đủ D10 | `not_run` | 12 | D2 |
| Đủ D10 | `passed` | 0 | Không |

Cả năm ca đều in `D2b ĐẠT`.

Các phản chứng bổ sung chạy qua `kiem-dong-wp` thật.

| Trường hợp | rc |
|---|---:|
| `failure`, `cancelled`, `skipped`, `neutral`, `timed_out`, `action_required` | 12 |
| `pending`, `in_progress` | 12 |
| Bất kỳ mốc provenance nào `failed` hoặc `not_measured` | 12 |
| `run`, `checkout`, `workflow_definition` là `owner_waived` | 0 |
| `gate_output=owner_waived` thiếu căn cứ | 12 |
| Thiếu N3, thiếu N7 hoặc thêm N8 `passed` | 0 |
| N7 `owner_waived` | 0 |
| Sai tree M | 12 |
| Thiếu nguồn Gate output | 12 |
| Sai run ID hoặc attempt | 12 |
| Sai `head_sha`, event, branch hoặc workflow path chỉ trong lời khai | 0 |

R3 đã chặn bằng câu chữ nhiều trường hợp mà cổng máy còn nhận. Người lập M8 phải kiểm riêng tập khóa, trạng thái và nguồn REST. `rc=0` không đủ chứng minh toàn bộ N7.

### 7. Review Class, trần và Windows

`_tinh_lop_tu_write_set` trả `sensitive` cho từng ADR và cho cả hai đường dẫn.

Hai OID land ADR-0053 và ADR-0055 đều cho `git cat-file -e` rc 0 tại commit khai báo, rc 128 tại cha đầu và có mặt trên first-parent của `origin/master` trong bản sao. Không có dòng khai ADR-0052. Diff sản phẩm nằm trong trần kích thước.

**Windows theo đúng thứ tự M3**

| Bước | Kết quả |
|---|---|
| 1. Làn lưu trữ M8 | Không khớp |
| 2. Path nhạy nền, dòng mã nhạy nền hoặc `windows: required` | Không khớp |
| 3. Toàn bộ là Markdown trong `docs/**` | Khớp, dừng |

**Windows = `not_required`. M9 = không bắt buộc.**

`_phan_loai_windows` và `_cham_m9` xác nhận kết quả. Thêm `windows: required` trong đối chứng làm classifier trả `required`.

Đo riêng nhánh hồ sơ tới HEAD cho Windows `required`, M9 `True`, do có các tệp Python trong `ops/specs/`. Cần giữ việc tách hồ sơ khỏi PR sản phẩm.

Fixture kích hoạt cả K6/K7 cho rc 12 khi chỉ có lời miễn chung của kế hoạch, rc 0 với hai dòng đúng H, rc 12 khi sai H hoặc CI bắt buộc đỏ.

R3 không sử dụng miễn dựng sẵn. Không yêu cầu đo Windows hoặc full mutant audit trong lượt này.

### 8. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, N1, N2, delta JSON thực tế, 30 ca có sẵn, 13 mutant có sẵn, sáu readback riêng, classifier, parse Mission, validator verdict |
| `failed` | N4 nguyên lệnh trên HEAD, cặp cờ K4 công bố, `doc-claims-check` thường và strict trên cả hai cây, các phản chứng nêu trong findings |
| `skipped` | Không có ca tự đo bị bỏ qua |
| `not_run` | Selftest toàn bộ, Ruff, Windows, full mutant audit, CI PR và CI master thật |
| `not_measured` | Độ tươi toàn bộ ref lease máy chủ, commit thử tạm `d47f7732…` của tác giả, model/effort thực phục vụ, gate H/M tương lai |

Đã dọn toàn bộ clone, kho fixture và script thử của lượt này. Snapshot đầu/cuối giữ nguyên HEAD, tree, index, diff, untracked và ignored. Băm tập đặc tả cùng hiện vật ở hai mốc đều là `7b0bb2bf1ca5410dcd36fc5be4d01a30c38783817e65a037f428ba9d41fac265`.

`/tmp/.git` là mount `tmpfs` rỗng, chỉ đọc, có sẵn trước lượt. Không tạo thêm hoặc sửa mount ấy. Không đăng gì lên GitHub.

## Bản ghi verdict_lop.v1

**Đường dẫn** `/tmp/wp2124-d3/dac_ta-3.json`

**SHA-256** `5bcf3718751c93c539fd76639ccd7f31e669d5795ea36280d82692d0bd2b21e1`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2124-d3/dac_ta-3.json --truoc ops/specs/wp2124/review/verdict_lop/dac_ta-2.json

kiem-verdict HỢP LỆ: wp2124 dac_ta-3 ket_luan=changes_requested
rc=0
```

JSON có 7 finding, 8 dòng `bang_lop` theo tập lớp Q5 và 6 dòng `doi_chieu`. Đã kiểm lại sau khi dọn scratch, rc 0.

**Điều kiện dừng:** ADR-0069 Q4 mục 4 đã kích hoạt. Packet cũ phải dừng và tách theo Q3 mục 2. Không tiếp tục review r4 thu hẹp để vượt dừng cứng. Packet kế nhiệm giữ lịch sử các lớp đủ ngưỡng kế thừa, kể cả lớp đã đóng D1-F7. Việc ghi sổ và quyết định chia thuộc phiên điều phối.

KET_LUAN: request_changes
