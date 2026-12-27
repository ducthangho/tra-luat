# VERDICT — `kiem-dong-wp-spec-ref-4` r2 · lượt 2 · Issue #1985

**Approve đặc tả r2.** F11 đã vá thật. Đếm lại độc lập cả bảy verdict tiền nhiệm cho kết quả khớp mục 5b. Không phát hiện finding mới trong đặc tả. Windows là `required`.

## 1. Neo review

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `9d3414bf40fee978ebe259d5bef9970fba774b38` |
| Tree | `08e1c8da2e6416ce13ca516a1be56adcdf55c042` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-4-r2.md` |
| Git blob | `e81bd0024181f4f32bd6bbd78521c9b7f5809099` |
| SHA-256 | `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` |
| Revision | 2, `nhap` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_service / machine` |
| Model, effort theo receipt launcher | `KHONG_DO_DUOC` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, sandbox read-only |
| Windows | **`required`** |

Đã đọc [Issue #1985](https://github.com/ducthangho/tra-luat/issues/1985) và [mục sổ đính chính 8108590673](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8108590673). SHA, revision và SHA-256 trong mục đính chính khớp đặc tả được giao.

Đây là review đặc tả trước thi công. Chưa có generation, lease thi công hoặc mã ứng viên để nghiệm thu.

## 2. Bảng finding

| ID | class_slug | Mức | Vị trí | Kết quả |
|---|---|---|---|---|
| — | — | — | — | Không có finding mở |

| P0 | P1 | P2 | P3 |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC

Verdict lượt 1 review trên `522d033915c6cabb42cf2642dd642f08ab87fcea`, tree `21b0b1ffe85d4c622a9729a508272df257f570c7`.

Đã đọc verdict và đối chiếu trực tiếp bằng `git diff` giữa hai blob đặc tả theo lệnh được giao, rc 0.

| ID | class_slug | Mức cũ | Phân loại | Bằng chứng tự đo |
|---|---|---|---|---|
| F11 | `adr0069-inheritance-count` | P2 | **ĐÃ VÁ THẬT** | Dòng 22–27 sửa đúng căn cứ dừng `-3`. Dòng 133–144 phân biệt số tính với số thực. Đếm lại bảy verdict cho tổng `7, 6, 3, 2, 2`. Mục sổ đính chính xác nhận lỗi đếm, quyết định giữ packet kế nhiệm và đúng băm r2. |

Diff đặc tả có `+17/−13`. Ngoài revision và H1, thay đổi tập trung vào đoạn Kế nhiệm và mục 5b. So sánh nội dung từ mục 1 đến trước 5b, rồi từ mục 6 đến hết tệp, cho kết quả bằng nhau giữa r1 và r2.

Không phát hiện biểu hiện mới cùng cơ chế F11 trong các phần còn lại.

### 3.1. Nguồn lịch sử

`git fetch --dry-run` thất bại rc 128 do kết nối mạng của sandbox. Yêu cầu thử lại ngoài sandbox bị hệ thống phê duyệt từ chối. Tôi dùng GitHub Compare xác minh từng nhánh với commit cục bộ, sau đó đọc các verdict bằng `git show`.

| Nhánh | Commit lưu verdict | GitHub Compare | Số verdict |
|---|---|---|---:|
| `ops/kiem-dong-wp-spec-ref-spec-r1` | `7937c91ee390819824282222c645c9739e6f0c38` | `identical`, 0 ahead, 0 behind | 3 |
| `ops/kiem-dong-wp-spec-ref-2-spec-r1` | `131f790b2abd936169412bf872c6b0214b055c5d` | `identical`, 0 ahead, 0 behind | 3 |
| `ops/kiem-dong-wp-spec-ref-3-spec-r1` | `0ab79cd26b3bc277ac346c8482daeec428bf2406` | `identical`, 0 ahead, 0 behind | 1 |

Cả bảy verdict đều kết thúc bằng `request_changes`.

### 3.2. Đếm lại theo ADR-0069 Q3–Q4

Phép đo bằng `python -B` đọc từng bảng lớp, lấy tập slug có finding mở hoặc tái mở trong mỗi lượt, khử trùng slug trong cùng lượt rồi cộng theo packet.

| class_slug | Đầu, thực | `-2`, tính / thực | `-3`, tính / thực | Tổng thực | Khởi đầu `-4` | Đối chiếu 5b |
|---|---:|---:|---:|---:|---:|---|
| `spec-ref-acceptance-coverage` | 3 | 5 / 3 | 3 / 1 | **7** | 2 | Khớp |
| `acceptance-observation` | 3 | 4 / 2 | 3 / 1 | **6** | 2 | Khớp |
| `windows-m3-evidence` | 3 | 2 / 0 | 2 / 0 | **3** | 2 | Khớp |
| `spec-ref-source-semantics` | 2 | 2 / 0 | 2 / 0 | **2** | 2 | Khớp |
| `baseline-population-evidence` | 2 | 2 / 0 | 2 / 0 | **2** | 2 | Khớp |

Ở ba dòng cuối, dấu `—` hoặc chữ `đóng` trong 5b phù hợp với việc không phát sinh finding mới. Cả ba vẫn được mang sang `-4` với số tính bằng hai.

Kiểm riêng từng quyết định dừng:

| Packet | Bằng chứng | Kết luận |
|---|---|---|
| Đầu | Hai chuyển tiếp `0/5`, `2/5` | Dừng cứng Q4.4 |
| `-2` | F03 có hai lần kế thừa và ba lượt xuất hiện thực | Dừng cứng Q4.3 |
| `-3` | F03, F10 mỗi lớp có hai lần kế thừa và một lượt xuất hiện thực | Lần tính thứ ba, thuộc Q4.2 |
| `-4` r1 | F03, F10 đóng. F11 xuất hiện lần đầu | Chưa chạm dừng cứng |

Đặc biệt, `-3` chỉ có một verdict nên cũng chưa thể kích hoạt Q4.4.

### 3.3. Đối chiếu sổ Issue #1985

Đọc được toàn bộ bảy comment tại thời điểm kiểm tra.

- [8108382917](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8108382917) ghi sai căn cứ dừng cứng của `-3`.
- [8108590673](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8108590673) đính chính đúng `2 + 1 = 3`, dẫn verdict F11, giữ quyết định không mở lại `-3` và xác nhận `-4` kế thừa nội dung cũ.

**Giới hạn bằng chứng điều phối:** Cả hai comment đều có `loai: khac`. Không tìm thấy mục `xet_lai_cach_lam` riêng cho lượt 1 của `-3` đáp ứng Q6. Hai mục loại này hiện có trên Issue đều thuộc `-2`. Không thấy dòng `bac:`.

Mục đính chính đủ để xác nhận việc sửa căn cứ và số đếm của r2. Nghĩa vụ sổ lịch sử của `-3` vẫn chưa có bằng chứng hoàn tất. Tôi không xác nhận Q6 của `-3` đã đạt và không coi verdict này là quyền phục hồi packet ấy.

## 4. Kiểm lại Q1–Q4

### Q1 — Ngữ nghĩa nguồn đặc tả

Đối chiếu `ops/kiem_dong_wp_gate.py` tại các dòng 68–73, 134–148, 338–347, 370–395 và 795–821. Mã các hàm này không đổi so với `continuation_base`.

| Điều kiện | Kết quả |
|---|---|
| Vắng khóa `spec_ref` | Ngoại lệ có chủ ý được ghi rõ |
| Q1.1 | Khớp kiểu `str` chính xác và `fullmatch` 64 hex thường |
| Q1.2 | Khớp `strip()`, `_duong_sach`, thành phần đường dẫn và các dải ký tự cấm |
| Q1.3 | Khớp regex, `check-ref-format`, phân biệt rc 0, 1 và lỗi Git |
| Q1.4 | Khớp trường hợp khóa vắng, bằng, khác và `null` |
| Q1.5 | Khớp OID ghim, commit, literal pathspec, mode blob, rc và băm byte |

Tự chạy kiểm tra trong bộ nhớ với Git thật, thay adapter tệp tạm của bộ thu bằng vận chuyển qua pipe để giữ checkout chỉ đọc.

- 32 tổ hợp giá trị bất hợp lệ trên bốn trường đều cho phân loại dự kiến.
- Cả 65 ký tự điều khiển thuộc hai dải cấm đều bị bác.
- Các đối chứng commit, tree, blob, OID vắng, thư mục, wildcard, blob sai băm, mode `100644` và `100755` đạt kết quả dự kiến.
- Đọc `CLAUDE.md` theo OID lịch sử `6c53bda` và băm tương ứng nhận được byte. Chỉ thay OID bằng HEAD cho `spec_hash_lech`.

### Q2 — D4 và cơ chế miễn

Đối chiếu `packet_loop.py:3506–3544,4353–4410`. Vị trí gọi trong `if not sai:` cho phép đo độc lập lỗi lease và lỗi `spec_ref`.

Tôi mô phỏng điểm gọi Q2 bằng `doc_dac_ta` trên dữ liệu trong bộ nhớ, giữ nguyên kiểm D3 bằng Git thật, kiểm lease, xử lý miễn và xuất kết quả của `cmd_kiem_dong_wp`. D2b, D5 và I/O fixture được mô phỏng.

| Tình huống | rc | THIẾU D4 | MIỄN D4 |
|---|---:|---:|---:|
| Không có khóa ref | 0 | 0 | 0 |
| Ref hợp lệ, HEAD khác bản ghim | 0 | 0 | 0 |
| Chỉ lỗi ref #1554 | 12 | 1 | 0 |
| Chỉ lỗi lease | 12 | 1 | 0 |
| Lỗi kép | 12 | 2 | 0 |
| Lỗi kép, miễn đúng | 0 | 0 | 2 |
| Miễn sai neo | 12 | 2 | 0 |
| Miễn sai tác giả | 12 | 2 | 0 |

Hai phản chứng bỏ điểm gọi Q2 cũng phân biệt được hành vi:

- Ca #1554 chuyển thành rc 0.
- Ca miễn lỗi kép chỉ còn một dòng `MIỄN D4`.

N1 phát hiện được cả hai sai khác. Không cần thêm mã vào `MIEN_MA_D`.

### Q3–Q4 — Phạm vi và chuyển tiếp

Bộ thu, workflow và công cụ mở lại WP nằm ngoài write set. Hai đường miễn đang có phù hợp mục tiêu.

Tự gọi `co_mien` của `ops/kiem_dong_wp_mo_lai.py` với ba trường hợp cho kết quả:

| Tác giả và neo | Kết quả |
|---|---|
| Chủ kho, đúng #1554 | `True` |
| Sai tác giả | `False` |
| Chủ kho, sai Issue | `False` |

Q4 phân biệt đúng miễn D4 của cổng tay với miễn `mo_lai_wp` của workflow.

## 5. Kiểm lại N1–N5

### N1 — Hành vi quan sát

**Đạt ở mức đặc tả.** Các yêu cầu rc, stdout, stderr, số dòng, mã lỗi và đối chứng lỗi kép đủ để phát hiện hai phản chứng vừa đo.

Blob lease thật của #1554 có OID `2378c1aedc14d83732b4f0bf93712fe7b63152b5`. Bộ thu trả `spec_ref_sai`.

Quét lại `_d1106_kho`, `_d1106_chay`, các ca D2b, `_mdw_ca` và đường `raw_ls`. Chưa thấy fixture cổng đóng WP hiện hữu mang ref làm thay đổi kết quả theo Q2.

### N2 — Đồng nhất với bộ thu

Tự đo lại cặp phân biệt của F10 trên hai bộ đọc YAML.

| Phần tên nhánh | `doc_dac_ta` | `_git_do` rc | `quyet_dinh` |
|---|---|---:|---|
| `a\x00b` | `ValueError` | −1 | `KHONG_DO_DUOC/loi_bat_ngo` |
| `a\x01b` | `spec_ref_sai` | 1 | `DO/spec_ref_sai` |
| `a@\x00b` | `spec_ref_sai` | −1 khi gọi Git trực tiếp | Bị regex bác trước Git |
| `a@\x01b` | `spec_ref_sai` | 1 khi gọi Git trực tiếp | Bị regex bác trước Git |

Hai hàng cuối không thỏa hình dạng cặp mà N2 yêu cầu. Hai hàng đầu phân biệt được biến thể phân loại sai NUL.

`_git_do` hiện bắt `OSError`, `subprocess.SubprocessError`, `ValueError` và trả `(-1, b"")`. Đo thêm surrogate cho `UnicodeEncodeError`, thuộc `ValueError`.

**F10 giữ trạng thái đã đóng.** Không thấy căn cứ mở rộng yêu cầu bắt mọi `Exception`.

### N3 — Đột biến và `full_mutant_audit`

Đã kiểm lại registry và workflow.

| Phép đo | Kết quả |
|---|---|
| `packet_loop_test.py` thuộc `DA_NOI` | `True` |
| Thuộc `MOI` | `False` |
| Thuộc `ke_hoach(None, manh=...)` | `False` |
| `ci-dot-bien-du.yml:91` | Chạy `ci_dang_ky_test.py --chay` |
| `packet-loop-dot-bien.yml:44–45` | Đường riêng chạy bảng đột biến |

Hai nghĩa vụ của N3 độc lập và phù hợp phạm vi M9/K7.

Reviewer mã phải đo đột biến trên exact SHA, ghi ca phân biệt, đối chứng và xử lý đột biến sống hoặc tín dụng giả. `full_mutant_audit` vẫn bắt buộc cho diff thi công chạm `.claude/dev/**`, trừ miễn hợp lệ.

**F03 giữ trạng thái đã đóng.** Không yêu cầu đưa danh mục đột biến trở lại đặc tả.

### N4 — Ruff

Tiêu chí so đa tập `(code, filename, message)` trên hai tệp giữ được cả số lần lặp và nội dung chẩn đoán.

Probe `loi_ruff_ci()` trả `([], 3)`, rc 0. Đây là ba kiểm tra hợp đồng CI. Bare Ruff N4 trên mã triển khai chưa chạy.

### N5 — Windows

N5 dẫn đúng M3(a)–(c), M4 và xác định mọi ca mới là bắt buộc. Không áp ngoại lệ M3(a.1) dành riêng cho #1748.

## 6. Write set, trần 450 và H1

### Write set

| Tệp | `_tinh_lop_tu_write_set` |
|---|---|
| `.claude/dev/packet_loop.py` | `sensitive` |
| `.claude/dev/packet_loop_test.py` | `sensitive` |
| Cả hai | `sensitive` |

Hai tệp đủ để thực hiện phạm vi được mô tả. Không thấy yêu cầu phải sửa bộ thu, workflow, lease lịch sử hoặc `kiem-merge`.

### Trần kích thước

Ba OID khai ADR-0053, ADR-0055 và ADR-0060 đều có tệp tại commit khai báo, vắng tại cha thứ nhất và nằm trên first-parent `origin/master` cục bộ. Với từng OID, hai lệnh `git cat-file -e` trả lần lượt 0 và 128 đúng kỳ vọng.

Clone không shallow. GitHub hiện có master mới hơn snapshot cục bộ. Kiểm bằng GitHub xác nhận `208b803` nằm tại `master~4` của snapshot remote đã đọc.

**Trần 450 dòng thêm khả thi có điều kiện**, nhờ tái sử dụng fixture hiện hữu, ma trận tham số hóa và harness đột biến. Cần đo lại trên diff thi công thật.

Phân biệt hai phạm vi numstat:

| Phạm vi | Kết quả |
|---|---|
| Nhánh đặc tả và verdict so với `208b803` | 3 tệp sổ sách, +500/−0 |
| Hai tệp write set thi công so với `208b803` | Không có thay đổi |

Số `+500` gồm 12 dòng prompt, 333 dòng verdict và 155 dòng đặc tả. Chưa có diff thi công để kết luận đã qua trần 450.

### H1

`_spec_merge` đọc thành công đúng 13.812 byte, khớp SHA-256, không có CR, đúng `packet_id`, revision và duy nhất một H1.

```markdown
# kiem-dong-wp-spec-ref-4 r2 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP
```

**H1 đạt.**

### Số liệu nền

Tự quét hai namespace ref cục bộ bằng `_quet` và `doc_yaml` của bộ thu.

| Ref | Blob phân biệt | Có `spec_ref` | Sai regex | Issue | Lỗi đọc |
|---:|---:|---:|---:|---:|---:|
| 1.114 | 1.205 | 598 | 361 | 80 | 46 |

Kết quả phù hợp cách giới hạn ý nghĩa thống kê tại mục 1. Số packet thực sự bị workflow chặn vẫn là **KHÔNG ĐO ĐƯỢC**.

## 7. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Diff có `ops/specs/kiem-dong-wp-spec-ref-4-r2.md`. M8 loại `ops/specs/**` khỏi làn lưu trữ.
2. **Bước 2 khớp, dừng.** Dòng 13 khai `windows: required`. Hai tệp thi công dự kiến cũng đều thuộc `.claude/dev/**`.

Không xét bước 3 hoặc bước 4.

Đo trực tiếp `_phan_loai_windows` trên hai phạm vi diff:

| Diff | Đặc tả hiện hành | Đối chứng bỏ khai báo Windows |
|---|---|---|
| `208b803..9d3414b` | `required` | `not_required` |
| `522d033..9d3414b` | `required` | `not_required` |

**Windows = `required`.** Chưa chạy Windows thật.

## 8. Bảng lớp lượt 2

Nguồn lượt trước là `522d033915c6cabb42cf2642dd642f08ab87fcea`. Nguồn lượt này là `9d3414bf40fee978ebe259d5bef9970fba774b38`.

| class_slug | Finding đối chiếu | Finding mở lượt này | Trạng thái | Mức cao nhất mở | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|---|
| `adr0069-inheritance-count` | F11 | ∅ | **Đóng** | — | Tách số lượt thực, số kế thừa và số tính. Đếm lại bảy verdict, kiểm ngưỡng Q3–Q4, đối chiếu cả đoạn Kế nhiệm, bảng 5b và mục sổ đính chính. |

**Tổng cộng một lớp được đối chiếu, hai biểu hiện đã sửa, không còn lớp hoặc finding mở.**

### Theo dõi riêng các lớp kế thừa

| class_slug | Finding lịch sử | Kết quả lượt này | Số tính ở `-4` |
|---|---|---|---:|
| `spec-ref-acceptance-coverage` | F03, F07 | Không tái diễn | 2 |
| `acceptance-observation` | F04, F09, F10 | Không tái diễn | 2 |
| `windows-m3-evidence` | F05 | Không tái diễn | 2 |
| `spec-ref-source-semantics` | F01, F02, F08 | Không tái diễn | 2 |
| `baseline-population-evidence` | F06 | Không tái diễn | 2 |

Tỷ lệ hội tụ nội bộ `-4`, lượt 1 → lượt 2:

- `U = {adr0069-inheritance-count}`.
- `F = {adr0069-inheritance-count}`.
- **`|F|/|U| = 1/1 = 100%`**.
- Lớp mới 0, lớp tái mở 0.

Không kích hoạt dừng cứng Q4.3 hoặc Q4.4 trong packet `-4`. Việc đóng F11 không tạo thêm lần xuất hiện của lớp ấy.

## 9. Biên bản phép đo

| Trạng thái | Lệnh hoặc phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git rev-parse HEAD HEAD^{tree}` | 0, đúng SHA và tree đầu/cuối |
| `passed` | `git show`, `git cat-file`, `sha256sum` | 0, blob chính và bản checkout cùng băm |
| `passed` | `git diff 522d033:… 9d3414b:…` | 0, `+17/−13` trong đặc tả |
| `passed` | `git diff --check` trên hai phạm vi | 0 |
| `passed` | `git diff --exit-code` trên mã nền liên quan | 0, không thay đổi |
| `passed` | GitHub Compare và đọc Issue | Ba nhánh `identical`, đọc được bảy comment |
| `passed` | `python -B` đếm bảng lớp | 0, tổng `7,6,3,2,2` |
| `passed` | `python -B` kiểm classifier, H1, Windows, OID | 0 |
| `passed` | `python -B` kiểm YAML, Git, bộ thu và cặp NUL | 0 |
| `passed` | `python -B` mô phỏng D4 và miễn | 0, tám tình huống và hai phản chứng |
| `passed` | `python -B` kiểm registry, Ruff CI và `_quet` | 0 |
| `failed` | `git fetch --dry-run` | 128, lỗi kết nối. Đã xác minh ref bằng GitHub Compare |
| `skipped` | Không có | — |
| `not_run` | Hồi quy mã triển khai, bare Ruff N4, Windows thật, CI, `full_mutant_audit`, numstat thi công | Chưa có mã ứng viên |

Snapshot đầu/cuối không phát hiện delta tracked, index, untracked hoặc ignored. Không sửa tệp, cập nhật ref, ghi Issue hay gọi LIVE.

Chưa đo được receipt launcher, số lời gọi thực tế theo launcher và bằng chứng hoàn tất Q6 của packet `-3`. Các phép mô phỏng trong bộ nhớ chỉ phục vụ review đặc tả.

**F11 đã đóng. Đặc tả r2 đạt điều kiện nội dung để approve.** Verdict này không cấp quyền đóng băng, thi công, merge hoặc land.

KET_LUAN: approve
