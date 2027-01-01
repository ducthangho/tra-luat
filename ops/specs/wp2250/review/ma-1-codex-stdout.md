## ĐỊNH DANH ĐÃ KIỂM

| Mục | Kết quả |
|---|---|
| Packet | `wp2250` · review mã lượt 1 |
| Kho | `ducthangho/tra-luat` |
| Nhánh | `m1-k2-base-b` |
| Reviewed SHA | `30415a143f5019046e2c168bfd986b1952284e87` |
| Tree | `69856c84f3f4ddae36f8d884a2e292a2d5eb1d6e` |
| Base | `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` |
| Patch-id | `8d081bb9be990739690bbbab70805a4a1215800f` |
| Diff | Đúng hai tệp được giao, +207/−19 |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run | `774c0181fcda45c69cb1c165a1b43bf4` |

Ứng viên được đóng băng bằng patch-id trước khi cấp lease theo chỉ định review này. Checkout không có thay đổi qua hai lần kiểm tra 22.920 tệp.

**Windows `required`** theo ADR-0060 M3. Bước 1 không khớp làn lưu trữ, bước 2 khớp `.claude/dev/**`. Miễn thực thi theo chỉ thị trong prompt.

## FINDINGS

Phép tính P, Q, giao hai tập và so byte trên HEAD đúng luật trong các đồ thị đã đo. Cả sáu vị trí gọi Git đều đi qua `g` với `sach=True`. Chưa phát hiện trường hợp HEAD cho qua sai.

**Có 8 P2 và 2 P3 mở.**

Các vị trí dưới đây tính từ `.claude/dev/`.

| ID | Mức | class_slug | Vị trí và bằng chứng |
|---|---|---|---|
| F01 | P2 | `k2-nguon-goc-nhanh-dich` | `packet_loop.py:3267–3272`. Thêm nhánh `team/refs/heads/master` khiến `ls-remote` trả hai dòng. K2 chặn oan rc 12 dù master = B và giao rỗng. Lỗi có sẵn trên base. |
| F02 | P3 | `k2-phan-loai-loi-git` | `packet_loop.py:3275`. B không tồn tại cho Git rc 128 nhưng thông báo giống trường hợp không là tổ tiên rc 1. Lỗi có sẵn trên base. |
| F03 | P2 | `neo-va-ngu-nghia-dot-bien` | `packet_loop_test.py:14571`. Đột biến `m1174_legacy_env_isolation` mất mỏ neo sau thay đổi dòng 2682. Chạy riêng rc 1, không thực thi được đột biến. |
| F04 | P2 | `doi-chung-va-do-phu-r1` | `packet_loop.py:3267–3298`. Chín đột biến sai về đầu mút, nhánh đích, vị trí và mode vẫn qua 31/31 ca. Có phản chứng bên dưới. |
| F05 | P2 | `doi-chung-va-do-phu-r1` | `packet_loop.py:2673,2682–2685`. Ba đột biến thay đổi hành vi `sach=False` vẫn qua 31/31 ca. Hai đột biến lọc tên biến cũng sống. |
| F06 | P2 | `neo-va-ngu-nghia-dot-bien` | `packet_loop_test.py:23371`. `ban_bo_mode` chết vì làm hỏng header tại tip ngay lượt đổi nội dung, trước khi thử phép so mode. |
| F07 | P2 | `doi-chung-va-do-phu-r1` | `packet_loop_test.py:23244–23334`. Đặt `GIT_NAMESPACE=case` khiến 8/9 ca mới đỏ. `GIT_GRAFT_FILE=/dev/null` và `GIT_NO_REPLACE_OBJECTS=1` mỗi biến làm đỏ một ca. |
| F08 | P2 | `dieu-kien-va-dau-ra-ca-comment` | `packet_loop_test.py:23355–23356`. Kỳ vọng argv cố định `/r`. Mô phỏng bằng `PureWindowsPath` làm ca đỏ ngay deadline đầu tiên. |
| F09 | P2 | `dieu-kien-va-dau-ra-ca-comment` | `packet_loop_test.py:9357`. `_rev_list_loi` không nhận `sach`. K2 dừng vì `TypeError`, trong khi ca kiểm K1 vẫn xanh. |
| F10 | P3 | `dieu-kien-va-dau-ra-ca-comment` | `packet_loop.py:3299–3301`. Thay OID commit vi phạm bằng OID tip hoặc đảo thứ tự duyệt đều qua 31/31 ca. |

### Phản chứng chính cho F04

Mỗi đột biến được áp riêng trên bản sao ngoài checkout.

| Dòng | Đột biến sống qua 31/31 | Đồ thị phân biệt | rc HEAD → đột biến |
|---|---|---|---|
| 3287 | `ban(base_sha)` → `ban(h)` | H khác B, M ngoài H mang workflow của H | 12 → 0 |
| 3287 | Như trên | M mang workflow của B | 0 → 12 |
| 3297 | Thay `m_tip` bằng `target_branch` trong P | Nhánh cục bộ cũ, remote đã đổi workflow | 12 → 0 |
| 3298 | Thay tương tự trong Q | Cùng đồ thị | 12 → 0 |
| 3298 | `H..M` → `H^..M` | M = H, H sửa workflow | 0 → 12 |
| 3278 | Bỏ `--full-tree` | Thư mục con có workflow trùng tên không đổi, workflow gốc đã đổi | 12 → 0 |
| 3267 | Cố định `master` | Đích release đổi, master giữ nguyên | 12 → 0 |
| 3268 | Bỏ `--heads` | Tag có hậu tố trùng ref đích | 0 → 12 |
| 3271 | Bỏ so tên ref | Chỉ tồn tại nhánh có hậu tố trùng | 12 → 0 |
| 3285 | Chỉ nhận `100644` | Workflow hợp lệ có mode `100755` | 0 → 12 |

Các trường hợp cho qua sai trong bảng thuộc **mã đột biến**.

## BẢNG LỚP

Nguồn chung là lượt mã 1 trên reviewed SHA nêu trên.

| Lớp | Finding | Cao nhất | Đề xuất và phép kiểm đóng lớp |
|---|---|---|---|
| `k2-nguon-goc-nhanh-dich` | F01 | P2 | Lọc đúng tên ref trước khi đếm. Kiểm cả đích thật, đích kèm hậu tố và chỉ có hậu tố. |
| `k2-phan-loai-loi-git` | F02 | P3 | Phân biệt rc 0, 1 và lỗi khác của `merge-base`. Kiểm đúng thông báo từng trường hợp. |
| `neo-va-ngu-nghia-dot-bien` | F03, F06 | P2 | Cập nhật mỏ neo cũ, đặt đột biến bỏ mode tại phép so. Đòi ca đích chết đúng nguyên nhân. |
| `doi-chung-va-do-phu-r1` | F04, F05, F07 | P2 | Bổ sung đồ thị phân biệt, ma trận `sach=False` và cô lập môi trường trước khi dựng fixture. |
| `dieu-kien-va-dau-ra-ca-comment` | F08, F09, F10 | P2 | So argv bằng `str(root)`, chuyển tiếp tham số từ khóa trong mock, kiểm đúng OID gây chặn và thứ tự. |

Tổng cộng **5 lớp, 10 finding**. Lượt mã đầu nên chưa tính tỷ lệ hội tụ. Lớp kế thừa `doi-chung-va-do-phu-r1` tái diễn, cần xử lý checkpoint theo ADR-0069 Q3/Q4.

## TỰ ĐO

Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7`.

| Phép đo | rc | Kết quả |
|---|---:|---|
| `python3 ../rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null` | 0 | 31/31 ca, 58/58 đột biến, 0 bỏ qua |
| Ruff `--select F --output-format concise` trên HEAD | 1 | 16 lỗi |
| Ruff cùng lệnh trên base | 1 | 16 lỗi, delta 0 |
| `python3 /tmp/wp2250-m1/reverse.py` | 0 | Hồi quy xanh trên HEAD, mã cũ đỏ rc 12 với “tệp workflow đã đổi” |
| `python3 /tmp/wp2250-m1/oneanchor.py` | 1 | Xác nhận F03 |
| `probe.py` | 0 | 20/26 đột biến bổ sung sống qua toàn bộ 31 ca. Sáu lần bỏ `g` riêng từng vị trí đều bị phát hiện |
| `legacy.py` | 0 | HEAD khớp base 16/16 tổ hợp hành vi cũ |
| `trace.py` | 0 | 7/7 lỗi chọn lọc thử nghiệm chặn đúng `KHÔNG ĐO ĐƯỢC` |
| `git diff --check af10b8c HEAD` | 0 | Đạt |
| `cmp` snapshot đầu/cuối | 0 | Không có delta |
| `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m1/ma-1.json` | 0 | `kiem-verdict HỢP LỆ: wp2250 ma-1 ket_luan=changes_requested` |

**Passed** cho bộ tập trung, đối chứng ngược, delta Ruff, kiểm verdict và checkout. **Failed** cho bare Ruff cả hai bản và đột biến mất mỏ neo. **Skipped** 0 ca tập trung. **Not run** cho Windows thật, CI, full mutant audit và full selftest theo phạm vi được giao.

Bốn đột biến bổ sung còn xanh chưa chứng minh được sai lệch chức năng độc lập. Báo cáo chi tiết ghi riêng giới hạn này.

## VERDICT

**`changes_requested` — 0 P0, 0 P1, 8 P2, 2 P3.**

Đã lưu báo cáo đầy đủ, hướng vá, rủi ro, script phản chứng và log đo tại `/tmp/wp2250-m1/`.

- Báo cáo `/tmp/wp2250-m1/bao-cao.md`
- Verdict `/tmp/wp2250-m1/ma-1.json`
- SHA-256 verdict `5aff93a1ab902e1bfbcdef8b51c0314835c0c9a068e2be2f343074ebbeee587a`

KET_LUAN: request_changes
