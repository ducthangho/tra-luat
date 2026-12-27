# VERDICT — `kiem-dong-wp-spec-ref-4` r1 · lượt 1 · Issue #1985

**Đề nghị sửa đặc tả trước khi đóng băng.** F03 và F10 đều đã vá thật. Còn một finding P2 về cách áp ADR-0069 khi xác định dừng cứng và ghi lịch sử kế thừa.

## 1. Neo review

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `522d033915c6cabb42cf2642dd642f08ab87fcea` |
| Tree | `21b0b1ffe85d4c622a9729a508272df257f570c7` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-4-r1.md` |
| Git blob | `16976a940c24429106a627a822b52c09209af20d` |
| SHA-256 | `edb29c2e844f39be43a7af65d49df3868d7b0be4486993d9460055384aea0a33` |
| Revision | 1, `nhap` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_service / machine` |
| Model, effort theo receipt launcher | `KHONG_DO_DUOC` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, sandbox read-only |
| Windows | **`required`** |

Đã đọc [Issue #1985](https://github.com/ducthangho/tra-luat/issues/1985) và [mục sổ quyết định tách lần ba](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8108382917). SHA và băm đặc tả khớp với mục sổ.

Các ref tiền nhiệm có sẵn tại đúng commit được giao. Tôi đọc trực tiếp bằng `git show` và `git diff`, không fetch để giữ checkout chỉ đọc.

Đây là review đặc tả trước thi công. Chưa có generation, lease thi công hoặc mã ứng viên để nghiệm thu.

## 2. Bảng finding

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| F11 | `adr0069-inheritance-count` | **P2** | Dòng 22–23, 129–140 | Đặc tả áp sai ngưỡng dừng cứng cho packet `-3` và ghi thiếu một lượt thực của mỗi lớp F03, F10. Hai lần kế thừa cộng một lần xuất hiện mới bằng ba, chưa đạt năm theo Q4.3. Cần sửa căn cứ tách, phân biệt số lượt thực với số tính theo kế thừa và đối chiếu lại mục sổ điều phối. |

Không có finding P0, P1 hoặc P3 mới.

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là verdict packet `-3`, lưu tại `0ab79cd26b3bc277ac346c8482daeec428bf2406`, review trên `592da85fedd9c79ae73c1a5182a0a3a777f3240d`.

Đã đối chiếu trực tiếp bằng lệnh người giao việc chỉ định.

```bash
git diff 592da85:ops/specs/kiem-dong-wp-spec-ref-3-r1.md 522d033915c6cabb42cf2642dd642f08ab87fcea:ops/specs/kiem-dong-wp-spec-ref-4-r1.md
```

| ID | class_slug | Mức cũ | Phân loại | Bằng chứng tự đo |
|---|---|---|---|---|
| F03 | `spec-ref-acceptance-coverage` | P2 | **ĐÃ VÁ THẬT** | N3 tách hai nghĩa vụ độc lập, yêu cầu reviewer mã tự đo trên exact SHA, ghi từng đột biến, ca phân biệt, kết quả, đối chứng và xử lý mọi trường hợp sống, tín dụng giả hoặc chưa đo được. Kiểm lại registry và workflow xác nhận M9 không chạy bảng đột biến của `packet_loop_test.py`. |
| F10 | `acceptance-observation` | P3 | **ĐÃ VÁ THẬT** | N2 chốt chính xác hai ref chỉ khác một ký tự, cùng tiền điều kiện hợp lệ và hai kết luận khác nhau. Cả hai hàng đều tới Git. Biến thể trả `spec_ref_sai` cho NUL bị hàng mới phát hiện. Phản chứng dùng thêm `@` của lượt trước không còn thỏa N2. |

**Kết quả đối chiếu tiền nhiệm 2/2 lớp đã đóng.** F11 thuộc cơ chế đếm lịch sử review, không thuộc hai lớp vừa vá.

Theo ADR-0069 Q5, trường `doi_chieu` của bản ghi máy cho lượt 1 của `packet_id` mới vẫn là danh sách rỗng. Bảng trên thực hiện yêu cầu đối chiếu xuyên packet của người giao việc.

## 4. F11 — Đếm lại toàn bộ lịch sử kế thừa

Tôi đọc đủ bảy verdict tại ba commit lưu lịch sử.

| Packet | Commit lưu verdict | Số lượt |
|---|---|---:|
| Packet đầu | `7937c91ee390819824282222c645c9739e6f0c38` | 3 |
| `-2` | `131f790b2abd936169412bf872c6b0214b055c5d` | 3 |
| `-3` | `0ab79cd26b3bc277ac346c8482daeec428bf2406` | 1 |

Đếm bằng Python trên các bảng lớp của từng verdict, mỗi slug tối đa một lần mỗi lượt có finding mở. Cả bảy verdict đều kết thúc bằng `request_changes`.

| class_slug | Đầu | `-2` | `-3` | Tổng lượt thực | Mục 5b ghi | Mang sang `-4` |
|---|---:|---:|---:|---:|---:|---:|
| `spec-ref-acceptance-coverage` | 3 | 3 | 1 | **7** | 6 | 2 |
| `acceptance-observation` | 3 | 2 | 1 | **6** | 5 | 2 |
| `windows-m3-evidence` | 3 | 0 | 0 | 3 | 3 | 2 |
| `spec-ref-source-semantics` | 2 | 0 | 0 | 2 | 2 | 2 |
| `baseline-population-evidence` | 2 | 0 | 0 | 2 | 2 | 2 |

### Áp ADR-0069 Q3–Q4

`docs/adr/0069-dung-som-vong-va.md:60–76` quy định mỗi lớp đủ điều kiện mang sang đúng hai lần. Lần xuất hiện mới thứ ba **trong packet kế nhiệm** mới là lần thứ năm tính cả kế thừa.

Với cả hai lớp F03 và F10 trong packet `-3`, phép tính là:

| Mốc | Số lần tính theo Q4 | Hệ quả |
|---|---:|---|
| Bắt đầu `-3` | 2 | Kế thừa |
| Lượt 1 `-3` | 3 | Cần `xet_lai_cach_lam` theo Q4.2 |
| Nếu tái diễn lần thứ hai tại `-3` | 4 | Cần mục sổ mới |
| Nếu tái diễn lần thứ ba tại `-3` | 5 | Dừng cứng Q4.3 |

Chính verdict `-3` cũng ghi hai lớp ở lần thứ ba và kết luận chưa chạm dừng cứng Q4.3.

Mục sổ [8108382917](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8108382917) đã sử dụng cách tính sai này để kết luận dừng cứng ngay lượt 1. Mục sổ có `loai: khac`, không thay được mục `xet_lai_cach_lam` theo Q6.

Tôi cũng kiểm lại hai lần dừng trước đó.

- Packet đầu có hai chuyển tiếp hội tụ `0/5` và `2/5`, cùng dưới 50%. Khớp Q4.4.
- Packet `-2` có lớp F03 đạt `2 + 3 = 5`. Khớp Q4.3.
- Packet `-3` chỉ có một verdict. Chưa có hai chuyển tiếp để áp Q4.4.

**Kết luận mục 5b:** đủ năm slug và đúng số khởi đầu hai lần cho mỗi slug. Hai số lịch sử đầu bảng sai. Căn cứ dừng cứng ở dòng 22–23 cũng sai và có ảnh hưởng trực tiếp tới cách áp trần review.

**Phép kiểm đóng F11**

1. Ghi đúng tổng lượt thực `7, 6, 3, 2, 2`.
2. Sửa phần lịch sử `-3` theo đúng phép tính `2 + 1 = 3`.
3. Điều phối xác lập và ghi lại căn cứ tiếp tục hoặc tách phù hợp với Q3–Q6, bảo toàn lịch sử và ngân sách đã dùng.
4. Đếm lại cùng bảy verdict và đối chiếu mục sổ sau đính chính.

Không cần mở lại F03 hoặc F10 để xử lý finding này.

## 5. Q1 và N2 — Đối chiếu bộ thu

### 5.1. Hợp đồng hành vi

Đã đối chiếu `ops/kiem_dong_wp_gate.py:68–73,134–148,338–347,370–395` với Q1.

| Thành phần | Kết quả |
|---|---|
| Vắng khóa `spec_ref` | Ngoại lệ có chủ ý được ghi rõ |
| Q1.1 — `_khop` | Khớp kiểu `str` chính xác, `fullmatch`, 64 hex thường |
| Q1.2 — `_duong_sach` | Khớp hai dải ký tự điều khiển, dấu `\`, thành phần đường dẫn cấm và `strip()` |
| Q1.3 — ref | Khớp regex, kiểu chuỗi, `check-ref-format` và phân biệt rc |
| Q1.4 — required hash | Khớp khóa vắng, bằng, khác và `null` |
| Q1.5 — `doc_blob` | Khớp nguồn OID ghim, commit, literal pathspec, một entry, mode blob, rc và băm byte |

Tôi thử 32 tổ hợp kiểu dữ liệu sai trên bốn trường, gồm `null`, bool, số nguyên, số thực, danh sách, mapping, bytes và chuỗi có LF cuối. Hai bộ đọc YAML dựng cùng giá trị và bộ thu trả đúng phân loại dự kiến.

Quét đủ 65 ký tự thuộc hai dải điều khiển bị cấm trong `_duong_sach`, bộ thu bác cả 65.

Các phép đo thứ tự quyết định:

| Đầu vào | Kết quả bộ thu |
|---|---|
| Path bẩn và ref sai | `KhongDoDuoc` |
| Ref sai và required hash lệch | `spec_ref_sai` |
| Required hash lệch và OID vắng | `spec_hash_lech` |
| OID vắng | `KhongDoDuoc` |
| OID tree hoặc blob | `KhongDoDuoc` |
| Path là thư mục hoặc wildcard không tồn tại | `KhongDoDuoc` |
| Blob thật, băm sai | `spec_hash_lech` |
| Blob thật, mode `100644` hoặc `100755`, băm đúng | Nhận byte |

Không phát hiện sai khác cần mở finding về Q1.

### 5.2. NUL và giới hạn bắt ngoại lệ

Tôi giữ `doc_dac_ta`, `git`, `quyet_dinh` của bộ thu, thay phần tệp tạm và readback bằng adapter trong bộ nhớ. Git đọc thật trên checkout được giao.

| Phần tên nhánh | Số lời gọi Git | `doc_dac_ta` | `_git_do` rc | `quyet_dinh` |
|---|---:|---|---:|---|
| `a\x00b` | 1 | `ValueError` | −1 | `KHONG_DO_DUOC/loi_bat_ngo` |
| `a\x01b` | 1 | `Do(spec_ref_sai)` | 1 | `DO/spec_ref_sai` |
| `a@\x00b` | 0 | `Do(spec_ref_sai)` | −1 khi gọi trực tiếp | `DO/spec_ref_sai` |
| `a@\x01b` | 0 | `Do(spec_ref_sai)` | 1 khi gọi trực tiếp | `DO/spec_ref_sai` |
| `a\ud800b` | 1 | `UnicodeEncodeError` | −1 | `KHONG_DO_DUOC/loi_bat_ngo` |

Đo thêm ref dài hơn 135.000 ký tự cho `git_loi`, path chứa NUL bị bác trước Git, path chứa surrogate phát sinh `UnicodeEncodeError`.

`packet_loop.py:2614–2625` hiện đã bắt `OSError`, `subprocess.SubprocessError`, `ValueError` và trả `(-1, b"")`. `UnicodeEncodeError` thuộc họ `ValueError`.

**Giới hạn bắt ngoại lệ của N2 an toàn trên các đường vận chuyển đã đo.** Helper kiểm rc như Q1 đã xử lý được các trường hợp này. Bắt thêm `ValueError` hoặc `OSError` ngay quanh `_git_do` là dư với implementation hiện tại. Không thấy căn cứ yêu cầu bắt rộng `Exception`.

### 5.3. Kiểm phản chứng F10

Biến thể cố ý phân loại NUL thành `spec_ref_sai` cho kết quả:

| Ca | Nguyên bản sau chuẩn hóa | Biến thể | Phân biệt được |
|---|---|---|---|
| `a\x00b` | `KHÔNG ĐO ĐƯỢC` | `spec_ref_sai` | Có |
| `a\x01b` | `spec_ref_sai` | `spec_ref_sai` | Đối chứng |
| `a@\x00b` | `spec_ref_sai` | `spec_ref_sai` | Không |
| `a@\x01b` | `spec_ref_sai` | `spec_ref_sai` | Không |

Hai hàng cuối bị loại bởi hình dạng đầu vào mới của N2. N2 cũng đã yêu cầu báo riêng ngoại lệ fixture và ngoại lệ trên hàng dự kiến nhận.

Kết luận F10 được giữ ở **ĐÃ VÁ THẬT**.

## 6. N1, Q2 và luồng miễn D4

Blob lease thật của #1554 là `2378c1aedc14d83732b4f0bf93712fe7b63152b5`. `doc_dac_ta` trả `spec_ref_sai`. Nếu chỉ chép chuỗi ref vào lease thiếu hash và path thì trả `KhongDoDuoc`. N1 yêu cầu đúng mã nên phát hiện được cách dựng sai này.

Để kiểm nguồn ghim, tôi đọc `CLAUDE.md` tại commit `6c53bda1cc791fd65892a077da79e7f78582435e` với băm tương ứng. Bộ thu nhận byte. Thay riêng OID bằng HEAD trả `spec_hash_lech`.

Tôi chạy `cmd_kiem_dong_wp` trong bộ nhớ, mô phỏng điểm gọi Q2 bằng logic bộ thu. Giữ kiểm D3 bằng Git thật, kiểm lease D4, phân tích miễn và định dạng rc/stdout/stderr. Mô phỏng I/O fixture, D2b và D5.

| Tình huống | rc | THIẾU D4 | MIỄN D4 | `CÓ MIỄN: D4` |
|---|---:|---:|---:|---:|
| Vắng khóa ref | 0 | 0 | 0 | 0 |
| Ref hợp lệ | 0 | 0 | 0 | 0 |
| Chỉ lỗi #1554 | 12 | 1 | 0 | 0 |
| Chỉ lỗi lease | 12 | 1 | 0 | 0 |
| Lỗi kép | 12 | 2 | 0 | 0 |
| Lỗi kép, miễn đúng | 0 | 0 | 2 | 1 |
| Lỗi kép, miễn sai neo | 12 | 2 | 0 | 0 |
| Lỗi kép, miễn sai tác giả | 12 | 2 | 0 | 0 |
| Ref chứa NUL | 12 | 1 | 0 | 0 |
| Băm blob lệch | 12 | 1 | 0 | 0 |

Cả mười tình huống đạt assertion tương ứng.

Khi bỏ lời gọi Q2 trong mô phỏng, ca #1554 chuyển từ rc 12 sang rc 0. Ca miễn lỗi kép vẫn rc 0 nhưng chỉ còn một dòng `MIỄN D4`. Các phép quan sát bắt buộc của N1 phát hiện được cả hai sai khác.

`_doc_mien_cong` và `_ap_mien` tại `packet_loop.py:3506–3544` xử lý được nhiều lỗi cùng mốc. Chỉ danh sách mã ở tổng kết được khử trùng.

**N1 và cấu trúc Q2 đạt.** Không cần sửa `MIEN_MA_D`.

Đã quét AST, các fixture `_d1106_kho`, `_d1106_chay`, `_d2b_ca`, `_mdw_ca`, các đường `raw_ls` và test liên quan trong `ops/`. Chưa thấy fixture hiện hữu truyền lease mang `spec_ref` vào cổng thật mà Q2 sẽ đổi kết quả. Hồi quy trên mã triển khai vẫn chưa đo được.

## 7. N3 — Độ đủ đột biến và M9

Đã lần theo registry và đường chạy workflow.

| Nguồn | Kết quả |
|---|---|
| `.github/workflows/ci-dot-bien-du.yml:91` | Chạy `ci_dang_ky_test.py --chay` |
| `.claude/dev/ci_dang_ky_test.py:112` | `packet_loop_test.py` thuộc `DA_NOI` |
| `MOI` và `ke_hoach(None, manh=...)` | Không chứa `packet_loop_test.py` |
| `.github/workflows/ci.yml:1135–1190` | Chạy các mảnh ca nền |
| `.github/workflows/packet-loop-dot-bien.yml:44–45` | Workflow riêng dùng `PACKET_LOOP_DOT_BIEN` |

Probe Python trả rc 0.

```text
DA_NOI    MOI    ke_hoach
True      False  False
```

N3 mới đã quy định đủ hai nghĩa vụ độc lập.

1. Reviewer mã tự xác định phạm vi Q1–Q2, đo trên test thật của exact SHA, ghi nguyên bản, biến thể, ca phân biệt, kết quả, đối chứng và kết luận xử lý. Ngoại lệ chưa bắt, rc bất thường và chết trước D4 không được tính tín dụng.
2. `full_mutant_audit` theo M9/K7 trên đúng head trước merge, với cơ chế miễn của chủ kho theo ADR-0060.

Việc đưa finding đột biến sống vào vòng review mã phù hợp ADR-0069 Q2. Trần vòng review mã, lời gọi Codex review mã, lời gọi review đặc tả và revision đặc tả vẫn được tính độc lập.

**N3 đủ ràng buộc để reviewer mã thực hiện nhiệm vụ đã được chủ kho lựa chọn.** Không yêu cầu phục hồi danh mục chốt ở mức đặc tả.

## 8. Write set, trần kích thước và H1

`_tinh_lop_tu_write_set` trả `sensitive` cho từng tệp riêng và cả hai tệp:

- `.claude/dev/packet_loop.py`
- `.claude/dev/packet_loop_test.py`

**Trần 450 dòng thêm khả thi có điều kiện.** Có thể tái sử dụng `_d1106_kho`, `_mdw_ca`, dựng ma trận tham số hóa và dùng harness đột biến hiện hữu. Việc reviewer đo độ đủ độc lập cũng không buộc Executor ghi một danh mục dài vào hai tệp.

Cần đo `git diff --numstat` trên mã thật trước review mã. Trần kích thước ADR-0053 là trục riêng với bốn trục ADR-0069 Q2.

**H1 đạt.** `_spec_merge` đọc lại đúng 13.027 byte, khớp SHA-256, LF, `packet_id` và revision.

```markdown
# kiem-dong-wp-spec-ref-4 r1 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP
```

Ba OID khai ADR-0053, ADR-0055 và ADR-0060 đều có tệp tại commit, vắng tại cha thứ nhất và nằm trên first-parent `origin/master` cục bộ.

### Kiểm lại số liệu nền

Quét hai namespace ref cục bộ bằng `_quet` và `doc_yaml` của bộ thu.

| Ref | Blob lease phân biệt | Có `spec_ref` | Sai regex | Issue | Lỗi đọc |
|---:|---:|---:|---:|---:|---:|
| 1.114 | 1.205 | 598 | 361 | 80 | 46 |

Kết quả phù hợp với cách giới hạn ý nghĩa thống kê ở mục 1. Chưa xác định số packet thực sự bị workflow chặn.

## 9. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Diff chứa `ops/specs/kiem-dong-wp-spec-ref-4-r1.md`. M8 loại `ops/specs/**` khỏi làn lưu trữ.
2. **Bước 2 khớp, dừng.** Dòng 13 khai `windows: required`. Hai tệp thi công dự kiến cũng thuộc `.claude/dev/**`.

Không xét bước miễn tài liệu hoặc `unknown`.

Tự chạy `_phan_loai_windows` trên diff thật với hai đầu vào:

| Đầu vào | Kết quả |
|---|---|
| Byte đặc tả hiện hành | `required` |
| Đối chứng bỏ khai báo Windows | `not_required` |

**Windows = `required`.**

N5 dẫn đúng M3(a)–(c), M4 và xác định mọi ca mới là bắt buộc. Chưa chạy Windows thật. Không áp ngoại lệ dành riêng cho #1748.

## 10. Bảng lớp lượt 1

Nguồn lượt này là `522d033915c6cabb42cf2642dd642f08ab87fcea`. Nguồn lịch sử gần nhất là verdict `-3` trên `592da85fedd9c79ae73c1a5182a0a3a777f3240d`.

| class_slug | Finding IDs | Trạng thái | Mức cao nhất mở | Lần tính trong `-4` | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `adr0069-inheritance-count` | F11 | Mở | P2 | 1 | Phân biệt tổng lượt thực, số kế thừa và số lần mới. Đếm lại bảy verdict, kiểm căn cứ dừng từng packet và mục sổ điều phối theo Q3–Q6. |

### Theo dõi riêng các lớp kế thừa

| class_slug | Finding lịch sử | Kết quả quét lượt này | Số tính kế thừa |
|---|---|---|---:|
| `spec-ref-acceptance-coverage` | F03 | Đã đóng. N3 tách bằng chứng độc lập và M9 | 2 |
| `acceptance-observation` | F10 | Đã đóng. Cặp NUL phân biệt đúng, N1 quan sát đủ D4 | 2 |
| `windows-m3-evidence` | F05 | Không tái diễn | 2 |
| `spec-ref-source-semantics` | F01, F02, F08 | Không tái diễn | 2 |
| `baseline-population-evidence` | F06 | Không tái diễn | 2 |

**Tổng cộng 1 lớp mở, 1 finding mở, 2 biểu hiện cùng cơ chế.**

| P0 | P1 | P2 | P3 |
|---:|---:|---:|---:|
| 0 | 0 | **1** | 0 |

F11 là lần đầu xuất hiện của lớp mới này. Chưa chạm điều kiện dừng cứng Q4 trong `-4`. Tỷ lệ hội tụ nội bộ lượt đầu là `N/A`.

## 11. Biên bản phép đo

| Trạng thái | Lệnh hoặc phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git rev-parse HEAD HEAD^{tree}` | 0, đúng SHA và tree đầu/cuối |
| `passed` | `git show`, `git cat-file`, `sha256sum` | 0, đọc đủ bảy verdict, blob #1554 và đặc tả |
| `passed` | `git diff 592da85:… 522d033:…` | 0, xác minh thay đổi N2, N3 và lịch sử kế thừa |
| `passed` | `git diff --check HEAD^ HEAD` | 0 |
| `passed` | `git diff --numstat HEAD^ HEAD` | 0, một tệp đặc tả, +151/−0 |
| `passed` | `git diff --exit-code HEAD^ HEAD --` trên ba tệp mã liên quan | 0, mã nền không đổi |
| `passed` | `python -B` kiểm classifier, `_spec_merge`, Windows và OID | 0, kết quả tại mục 8–9 |
| `passed` | `python -B` kiểm `loi_ruff_ci()` | 0, ba hợp đồng, không lỗi |
| `passed` | `python -B` đo YAML, Git, `doc_dac_ta`, `quyet_dinh` | 0, xác nhận NUL và đối chứng sau khi sửa fixture đo trong bộ nhớ |
| `passed` | `python -B` mô phỏng D4 và miễn | 0, mười tình huống đạt assertion |
| `passed` | `python -B` kiểm registry M9 | 0, xác nhận hai đường chạy độc lập |
| `passed` | `python -B` gọi `_quet`, `doc_yaml` | 0, 1.205 blob phân biệt |
| `failed` | Đối chiếu lịch sử theo ADR-0069 Q3–Q4 | Lệnh đếm rc 0, kết quả `7,6,3,2,2` lệch đặc tả và phát hiện căn cứ dừng sai |
| `skipped` | Không có | — |
| `not_run` | Hồi quy mã triển khai, bare Ruff N4, Windows thật, CI, `full_mutant_audit`, numstat triển khai | Chưa có mã ứng viên |

Snapshot đầu/cuối không phát hiện delta tracked, index, untracked hoặc ignored. Không sửa tệp, cập nhật ref, ghi Issue hay gọi LIVE. Các mô phỏng trong bộ nhớ là bằng chứng review đặc tả, chưa chứng minh implementation tương lai đạt nghiệm thu.

**F03 và F10 đã đóng. F11 còn mở ở P2, chặn approve theo ADR-0060 M1.**

KET_LUAN: request_changes
