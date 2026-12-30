# REVIEW ĐẶC TẢ wp2172 — lượt 3

**Kết luận đề nghị sửa.** Có 1 P1, 2 P2 và 1 P3. Cặp Gemini–Claude có thể đáp ứng yêu cầu độc lập về họ model. Tuy nhiên, đặc tả chưa giải quyết đầy đủ yêu cầu riêng của Review Class `sensitive` và việc chuyển generation.

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `a5c03f6695e387c05aa3945c2c59a2d8d9201106` |
| Tree | `5e6e83d26daa586e37068a52b8ac5b18e709c326` |
| Revision | 3 |
| SHA-256 đặc tả | `e6a3df0e1074b4ce8cecacc6410cd893f9f45ed888083f869c5adc5d736c1d16` |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Model/effort phục vụ | `KHONG_DO_DUOC` |
| Run ID | `8c862ebb1be446d4bd1467ca5f160c69` |
| Review axes | `spec`, `standards_security` |

Checkout thực tế là detached HEAD. Ref local `ops/wp2172-spec-r1` còn ở `0acde9e`. Tôi sử dụng đúng OID được giao và đã xác minh băm của cả blob Git lẫn tệp local trước khi đọc đặc tả.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Lượt 2 tại `0acde9e8325fa0477055a4abf2878204a8f735cd` có `ket_luan=approve`, `findings=[]`.

**Không có finding lượt trước để xếp vào bốn nhãn.** Trường `doi_chieu` của lượt này là `[]`.

Tôi đã tự đối chiếu r2 với r3.

| Nội dung | Kết quả |
|---|---|
| Băm r2 | Khớp `5e70d5f18bd36cc53df03cb72bd56e57fce4890599bf2fb28d722e31b2807520` |
| Khối YAML hợp đồng | Chỉ đổi `revision: 2` thành `revision: 3` |
| Năm trường phái sinh §1.1 | Giống từng byte |
| SHA-256 khối năm trường | `dda49c2c4e737fd3c67fce9fd66f9ffab034593bbd2cacec2e8b9e1d59d5dcdf` |
| Mục 2–5 | Giống từng byte |
| Điều khoản miễn Windows và mutant | Giống từng byte |
| Nghĩa vụ M8, nhả lease cuối, D10 | Giữ nguyên nội dung đã được duyệt ở r2 |
| N1 trên base mới | Khớp cây ứng viên |
| Lịch sử chín lớp kế thừa | Đếm lại khớp |

Phần nghiệm thu kỹ thuật và bản sửa D1-F2 của r2 được bảo toàn. Các finding dưới đây phát sinh từ phương án điều phối mới của r3.

Hội tụ lượt 2 → 3 bằng **N/A**, vì tập lớp mở cuối lượt 2 rỗng.

## FINDINGS

### D3-F1 — P1 — `pham-vi-va-phan-vai`

**Reviewer Claude độc lập nhưng chưa đủ điều kiện xét approval cho `sensitive`.**

**Vị trí** `ops/specs/wp2172.md:28–29,48–49,82,212–215`.

ADR-0034 và ADR-0050 cho phép đánh giá độc lập giữa executor Gemini và reviewer Claude. Việc phiên điều phối Claude commit hộ H không tự đồng nhất phiên ấy với một reviewer Claude Code mới. Quy định tách context và checkout ở dòng 212–214 là phù hợp.

Vướng mắc nằm ở điều kiện chặt hơn của class.

- Protocol §8, dòng 944–946, yêu cầu Codex `cross_approved` hoặc `human_audited`.
- ADR-0038 dòng 5–9 và phần review policy còn hiệu lực của ADR-0036 giữ yêu cầu ấy.
- ADR-0063 giữ đường model K4. ADR này không thay quy định chọn reviewer theo class.

**Bằng chứng tự đo**

| Phép thử | Kết quả |
|---|---|
| `_tinh_lop_tu_write_set` trên từng tệp và cả nhóm | Đều `sensitive` |
| `_kiem_provider_identity`, Gemini–Claude | Chấp nhận `cross_approved` |
| Đối chứng AG chạy Claude và reviewer Claude | Bị bác, mã 10 |
| Fixture CLI `_c1106`, reviewer Codex, đúng SHA | rc 0 |
| Fixture CLI `_c1106`, reviewer Claude, đúng SHA | rc 0 |
| Fixture CLI `_c1106`, reviewer Claude, sai SHA | rc 12, K4 bác |

K4 kiểm được neo SHA và output. Nó không phân xử đầy đủ điều kiện provider của class. Phần thân K4 ở checkout review và `origin/master` giống nhau.

Câu chủ kho đổi reviewer xác định rõ lựa chọn Claude. Hồ sơ được giao chưa chứng minh một ngoại lệ có audit đối với yêu cầu Codex của §8.

**Đề xuất sửa**

Giải quyết mâu thuẫn này tại §1 và §6 mốc 4. Giữ reviewer Claude theo quyết định chủ kho nếu có căn cứ ngoại lệ đủ phạm vi, hoặc bổ sung đường assurance đáp ứng §8. Ghi rõ căn cứ và giới hạn áp dụng vào hồ sơ cấp lease.

Ca khóa phải phân biệt được Gemini–Claude độc lập với trường hợp cùng họ và trường hợp có K4 xanh nhưng thiếu assurance bắt buộc.

Rủi ro cần tránh là suy approval hợp lệ chỉ từ kết quả K4, hoặc tự đổi ý nghĩa `cross_approved` cho mọi packet khác. Đây là điểm E3 theo ADR-0067.

### D3-F2 — P2 — `hop-dong-packet-thieu-mission`

**Chưa ràng buộc việc đóng băng r3 và cấp g2 với kết quả xử lý MCR.**

**Vị trí** `ops/specs/wp2172.md:26–29,207–211,232–235`.

R3 ghi Mission R1 `running`, dẫn `mcr-gh-2170-1`, sau đó cho phép đi tiếp theo mốc Mission đã duyệt hướng. Tệp chưa phân biệt hai trường hợp.

1. Đổi reviewer thuộc phạm vi điều phối đã được Mission R1 cho phép.
2. Đổi reviewer làm thay đổi constraint material của Mission Plan.

Ở trường hợp thứ hai, protocol §3.1.1 dòng 210–220 đòi pause phần bị ảnh hưởng, quyết định cho exact MCR, revision/plan hash mới, xử lý lease cũ và readback trước khi tiếp tục.

**Bằng chứng tự đo**

Tôi chạy `ops/mission_start/schema.py::scan_revocations` bằng fixture `mcr_approved.v1`, đúng Mission `gh-2170`, `supersedes_revision: 1`.

| Đối chứng | Kết quả |
|---|---|
| Kiểm R1 | `revoked: mcr_approved.v1` |
| Kiểm R2 | Không bị thu hồi bởi bản ghi ấy |

Script rc 0. Đây là phản chứng cho việc tiếp tục mặc định bằng R1 khi MCR đã thay R1. Tôi không suy diễn trạng thái thực của MCR từ fixture.

**Đề xuất sửa**

Tại §1 và §6, ghi rõ kết quả impact analysis. Nếu thay đổi không material, dẫn căn cứ cho phép giữ R1. Nếu material, chỉ tiếp tục sau event và readback của Mission revision/plan hash mới.

Ca khóa phải bác việc dùng R1 đã bị thay thế, đồng thời cho phép giữ R1 khi có căn cứ xác nhận thay đổi không material.

Tránh tự tạo Mission revision chỉ vì thay reviewer khi reviewer vốn nằm ngoài constraint được đóng băng.

Đây là **lần xuất hiện thứ tư** của lớp này theo ADR-0069 Q4. Cần mục sổ `xet_lai_cach_lam` mới neo lượt 3.

### D3-F3 — P2 — `tiep-noi-sai-generation`

**Đặc tả khẳng định giữ nhánh g1 cho g2 khi chưa xác định cơ chế tiếp nối hợp lệ.**

**Vị trí** `ops/specs/wp2172.md:230–235`.

Tôi xác nhận nội dung của commit `05df836` đúng N1. Tuy nhiên, dòng 234 khẳng định g2 giữ nhánh và base g1 rồi dùng luôn commit ấy làm ứng viên H.

Protocol §3.2.1 cho phép continuation base chứa phần thi công trước khi có authority tương ứng. Protocol §4, ADR-0028 và ADR-0073 §2 vẫn yêu cầu xử lý generation cũ, kiểm lại quyền cấp và đánh dấu `stale` khi thu hồi hoặc hết hạn thật.

**Bằng chứng tự đo**

| Thuộc tính | Kết quả |
|---|---|
| Lease g1 | `90625b3f38e7911cc355682fd34a96f62e1f437a` |
| Branch g1 | `agent/wp2172-r2-g1-google_antigravity` |
| Revision/generation | `2/1` |
| Reviewer g1 | `openai_codex` |
| Trạng thái theo hạn trong bản sao | `CÒN_HẠN` |
| Bia mộ g1 | Chưa có |
| Ref lease g2 trong bản sao | Không có |
| `_bia_mo_doi_xung`, chỉ một chiều | `False` |
| `_bia_mo_doi_xung`, đủ hai chiều | `True` |

Việc chưa có g2 ở thời điểm review đặc tả là bình thường. Điểm cần sửa là kết luận tiếp nối vô điều kiện.

**Đề xuất sửa**

Tại §7, tách ba mốc Git.

- Baseline nghiệm thu giữ `c2bd2a8`.
- Continuation base có thể là `05df836` khi được cấp quyền phù hợp.
- Candidate phải là head/tree được bàn giao và kiểm tra dưới generation mới.

Nếu g1 bị thu hồi, áp quy tắc branch stale của ADR-0028. Nếu thay lease còn sống, kiểm và đọc lại đủ bia mộ hai chiều cùng authority trước khi giao quyền mới.

Ca khóa phải bác g1 còn hiệu lực song song, thiếu một chiều bia mộ hoặc handoff dùng generation cũ. Giữ đối chứng dương cho continuation được cấp quyền, tránh buộc thi công lại vô ích khi đủ điều kiện.

### D3-F4 — P3 — `oid-land-va-tran`

**Chép lại con số trần review mã trong đặc tả.**

**Vị trí** `ops/specs/wp2172.md:214`.

Câu “tối đa năm lượt” đúng giá trị hiện hành. Tuy nhiên, ADR-0069 Q2 dòng 39–40 quy định con số trần và ngưỡng lớp lặp chỉ nằm tại ADR ấy. ADR-0048 cũng quy định tài liệu khác chỉ trỏ nguồn.

**Bằng chứng tự đo**

`git diff 0acde9e a5c03f6 -- ops/specs/wp2172.md` xác nhận câu này được thêm tại r3. Dòng khai ADR-0069 vẫn đúng và hai OID ADR-0053/0055 đều qua kiểm tra lịch sử Git.

**Đề xuất sửa**

Giữ con trỏ `ADR-0069 Q2`, bỏ phần chép con số. Kiểm lại toàn bộ câu quy định trần để phân biệt giới hạn với số lượt lịch sử thực tế. Giữ nguyên các số đo lịch sử, tránh xóa bằng chứng ngân sách đã tiêu.

## BẢNG LỚP

Nguồn lịch sử đã kiểm gồm wp2046 tại `d8a3501`, wp2123 tại `6c970c2`, wp2172 lượt 1 tại `c0edac8`, lượt 2 tại `0acde9e` và candidate đặc tả lượt này tại `a5c03f6`.

### Chín lớp kế thừa

| `class_slug` | Số lần sau lượt 3 | Finding mở | Phép kiểm |
|---|---:|---|---|
| `mien-ci-hau-merge-thieu-neo` | 2 | — | §5 giữ CI master và bốn mốc M8 |
| `dot-bien-khong-khoa-diem-thay` | 2 | — | Bốn câu mới đều khớp duy nhất |
| `goc-tam-lam-do-gia-launcher` | 2 | — | Tiền kiểm phát hiện `.git` tổ tiên |
| `mien-thieu-dieu-kien-ghi-ho` | 2 | — | §6 giữ xác nhận mới neo H và điều kiện miễn |
| `dong-ky-vong-duong` | 2 | — | Bốn log ca riêng dương đúng byte `0a` |
| `doi-base-bo-sot-dau-vao` | 2 | — | Ba tệp không đổi, dựng lại đủ ba cây |
| `doi-chieu-thieu-dinh-danh-luot-do` | 2 | — | 24 và 13 cặp rc/log khớp khóa |
| `lich-do-khong-phan-tang` | 2 | — | Lịch chạy đúng ADR-0072 |
| `hop-dong-packet-thieu-mission` | 4 | D3-F2 · P2 | Ràng buộc MCR và Mission revision có hiệu lực |

### Các lớp khác đã xét

| `class_slug` | Finding mở | Phép kiểm hoặc cách đóng lớp |
|---|---|---|
| `audit-ghi-ho` | — | K4 model và human audit được tách |
| `tong-so-khong-chung-minh-ca-dich` | — | Đối chiếu riêng chữ ký năm lượt âm |
| `mo-ta-sai-co-che-chep` | — | Giữ điều kiện umask và đích đã tồn tại |
| `lich-su-lop` | — | Chín JSON lịch sử qua validator |
| `khoang-trang-trong-diff-thu` | — | Diff byte và `diff --check` đạt |
| `ruff-delta` | — | Ba tệp cùng rc 0 trên base và H |
| `tra-rc-tsv-khong-khop-khoa` | — | Khớp từng dòng TSV với `.rc` và `.log` |
| `muc-so-khong-dung-khuon` | — | Giữ nguồn mục sổ lượt 1, chưa kiểm GitHub lại |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | — | Quét 10 câu chép, bốn điểm sửa |
| `oid-land-va-tran` | D3-F4 · P3 | Chỉ dẫn nguồn trần, giữ lịch sử |
| `pham-vi-va-phan-vai` | D3-F1 · P1 | Kiểm đồng thời độc lập và điều kiện `sensitive` |
| `phan-loai-windows-m9` | — | Chạy classifier M3/M9 theo từng diff |
| `tiep-noi-sai-generation` | D3-F3 · P2 | Kiểm authority tiếp nối và fencing generation |

**Tổng cộng 22 lớp đã xét, 4 lớp mở, 4 finding.** Không có lớp chạm lần xuất hiện thứ năm.

### Trần và điều kiện dừng

- Review đặc tả r1, r2, r3 mỗi revision đã dùng một lời gọi Codex theo hồ sơ được giao.
- Đổi reviewer mã sang Claude không xóa trần vòng review mã và lịch sử lời gọi Codex.
- Không cần đổi sáu context CI chỉ vì đổi reviewer.
- R3 là revision thứ ba đã qua review. Nếu cần revision tiếp theo, áp ADR-0069 Q3. Chỉ được thu hẹp đúng điều kiện Q3 mục 1 hoặc tách theo mục 2. Không tự nâng trần.

### Windows và full mutant audit

| Phạm vi | M3 | M9 |
|---|---|---|
| Diff r2 → r3 | Bước 3, `not_required` | Không chạm |
| Toàn nhánh đặc tả từ `5cba795` | Bước 2, `required` vì `chay2.sh` | Không chạm |
| Diff mã `c2bd2a8..05df836` | Bước 2, `required` vì `.claude/dev/**` | Bắt buộc |

Giữ đường miễn E theo §6 cho Windows và full mutant audit. Khi đủ lời miễn neo H, ghi `owner_waived`. Tôi không yêu cầu chạy hai phép đo này. CI hậu merge vẫn giữ nguyên.

## TỰ ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, PyYAML 6.0.3, `core.abbrev=7`. Sandbox thực tế `workspace-write`, thao tác review trong kho chỉ đọc.

### 1. Định danh và hợp đồng

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp đầu và cuối |
| `sha256sum ops/specs/wp2172.md` | 0 | Khớp băm giao |
| `git show HEAD:ops/specs/wp2172.md \| sha256sum` | 0 | Khớp bản local |
| `git diff 0acde9e a5c03f6 -- ops/specs/wp2172.md` | 0 | Xác định phần đổi |
| `git diff --check 0acde9e a5c03f6` | 0 | Sạch |
| `git diff --check 5cba795 HEAD` | 0 | Sạch |
| `git diff --exit-code` trên protocol, ADR, lease publisher giữa HEAD và `origin/master` | 0 | Không đổi |
| `kiem-verdict` lịch sử | 0 × 9 | Chín bản ghi hợp lệ |
| `git cat-file -e` trên hai OID ADR-0053/0055 và parent | 0/128 mỗi cặp | Có ở commit giới thiệu, vắng ở parent, thuộc first-parent |
| Python `_spec_merge` | 0 | Nhận đúng r2 và r3, bác băm cũ hoặc revision cũ |
| Python `_kiem_lop_review`, `_kiem_provider_identity` | 0 | Đủ đối chứng dương và âm |
| Python fixture `_c1106` gọi CLI `kiem-merge` | 0 | Ba ca con lần lượt 0/0/12 |

### 2. N1 — Dựng lại cây ứng viên

Trong clone riêng dưới `/tmp`, tôi chạy chuỗi lệnh sau với từng base.

```bash
git clone --local --no-hardlinks --no-checkout "$SRC" "$TMP/n1"
git config core.abbrev 7
git checkout --detach "$BASE"
git status --porcelain
git apply "$DO/ban-thu.diff"
git add -A
git write-tree
```

| Base | Tree tự dựng | rc |
|---|---|---:|
| `dca610b` | `921ebaa80583f0b73be51b6b72767b648fdd5f2d` | 0 |
| `5cba795` | `c659d4329307b3150ba8de9e1617425e2ef672ca` | 0 |
| `c2bd2a8` | `7b87c993b8fa9f41cc76b0163c26e8db709fbb4b` | 0 |

Ứng viên mã có đúng một cha.

- H `05df836582744cb2e756bd89cc11ba0947ad005a`
- Base `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`
- Tree `7b87c993b8fa9f41cc76b0163c26e8db709fbb4b`

`git diff --exit-code --cached 05df836` trả rc 0. `git diff -U1 c2bd2a8 05df836` giống từng byte với `ban-thu.diff`.

**N1 đạt về nội dung**, đúng ba tệp, +4/−4.

### 3. Đối chiếu lease g1 và năm trường phái sinh

Có một sai lệch lịch sử cần tránh sao chép sang g2.

| Trường | Kết quả đối chiếu |
|---|---|
| `change_policy_sha` | Cùng `null` |
| `effective_write_set` | G1 thiếu khóa riêng, ba đường dẫn `write_set` khớp sau chuẩn hóa |
| `required_checks` | Sáu tên context khớp, lease dùng cặp workflow/job |
| `land_obligations` | 5/6 chuỗi khác sau parse YAML |
| `effective_review_class` | Cùng `sensitive` |

Hai bộ đọc `yaml.safe_load` và `_yaml_cay` cho cùng kết quả. Dòng 89 và 94 của lease g1 chứa `#2172` trong chuỗi YAML không được quote. Sau parse, hai giá trị còn lại là `bản ghi M8 trên` và `kiem-dong-wp rc 0 từ origin/master rồi đóng`.

Ba chuỗi khác thay dấu hai chấm bằng dấu gạch ngang.

`ops/lease_publish.py check` trả rc 0 trên cả lease g1 và fixture chép nguyên năm trường. Riêng `_ngu_canh_lease` trên đường state trả mã 2 với danh sách context thuần, nhận đủ sáu cặp workflow/job sau chuyển dạng.

Khi lập lease kế nhiệm cần bảo toàn nghĩa vụ sau parse YAML và kiểm đối chiếu dữ liệu theo từng trường. Kết quả checker đăng lease đơn lẻ chưa xác nhận được tính tương đương ấy.

### 4. Evidence kỹ thuật và giới hạn

| Phép đo | Trạng thái | Kết quả |
|---|---|---|
| Đối chiếu hồ sơ `$DO` | `passed` | 24/24 cặp rc/log |
| Đối chiếu hồ sơ `05df836` | `passed` | 13/13 cặp rc/log, đủ 8 dương và 5 âm đúng chữ ký |
| Ruff pin/probe contract | `passed` | rc 0, 3 kiểm tra, 0 lỗi |
| Ruff `--no-cache --select F` trên ba tệp | `passed` | Base rc 0, H rc 0 |
| Tiền kiểm `chay2.sh` | `not_measured` | rc 3, phát hiện `/tmp/.git` |
| Chạy lại N2/N3 thực tế | `not_run` | Tiền kiểm môi trường chặn |
| Selftest trọn bộ, CI PR, CI master | `not_run` | Ngoài lượt review đặc tả |
| Windows, full mutant audit | `not_run` | Giữ đường miễn được giao |
| GitHub, trạng thái MCR và lease g2 thực tế | `not_measured` | Theo phạm vi review offline |

Không có phép kiểm bắt buộc nào bị ghi nhận `passed` từ trạng thái `skipped`.

`/tmp/.git` là mount `tmpfs` rỗng, chỉ đọc, đã tồn tại trước lượt review. Tôi không tạo hoặc thay đổi mount này. Các clone và fixture tạm do tôi tạo đã được dọn.

Snapshot đầu cuối của HEAD, tree, index, diff, staged diff, untracked và ignored không có delta quan sát được. Không sửa kho, không đăng GitHub.

## BẢN GHI VERDICT

Tệp `/tmp/wp2172-d3/dac_ta-3.json`

SHA-256 `f2119cfa5a4c0a95a803fc8444aab6d19aac13a095626d3408e29dfaf476e41a`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict \
  /tmp/wp2172-d3/dac_ta-3.json \
  --truoc ops/specs/wp2172/review/verdict_lop/dac_ta-2.json
```

Kết quả **rc 0**.

```text
kiem-verdict HỢP LỆ: wp2172 dac_ta-3 ket_luan=changes_requested
```

JSON chỉ chứa bốn lớp mở theo ADR-0069 Q5. Bảng đầy đủ 22 lớp nằm trong báo cáo này.

KET_LUAN: request_changes
