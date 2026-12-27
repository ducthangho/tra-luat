# Review offline packet #1525 LLM-KHOAN-DOCX r47 (PR #1517, ducthangho/tra-luat) — lượt 47, reviewer Codex, LỜI GỌI CUỐI

Lời gọi Codex thứ 47/47 (lease `ops/leases/llm-khoan-docx-r47-g1-claude.yaml`, `review_calls_limit: 47`; chủ kho nâng trần ngày 03-12-2026 cho đúng một lượt review trên head sẽ land).

Bạn là reviewer độc lập. Thư mục làm việc là bản sao RỜI của kho, checkout detached đúng commit cần review:

- reviewed_sha: `db917eeac207602b28a7de6424e765f5ed40c685`
- base_sha: `64b7f2c14776d5d0e1d34a6be4725490956f5bec`
- Đặc tả hiện hành: `ops/specs/llm-khoan-docx-r47.md` (§2.48 r46, §2.49 r47). Kiểm sha256 khớp `spec_hash` của lease r47.
- Lượt trước (45) chấm `32cf3ad`: `ops/acceptance/llm-khoan-docx/r1/review-45-codex/VERDICT.md` — APPROVE, 0 P1, 1 lớp P2 `can-tai-nguyen-doc-nguon`, 2 lớp P3 (`lien-ket-bang-chung-review`, `huong-dan-docx`).

Đọc `CLAUDE.md` ở gốc kho trước.

## Quyết định chủ kho đã chốt (KHÔNG phải finding)
- Lớp P2 `can-tai-nguyen-doc-nguon` (vòng đời bộ chạy `tl extract`, `_chay_gioi_han`/`_thu_hoi`/`_cho_ket_qua`) được **MIỄN TRỪ** bởi chủ kho trên Issue #1525 (comment 7210498899) và chuyển sang packet kế nhiệm **Issue #1571**. Runner giữ nguyên như ở `32cf3ad`. Chỉ báo finding ở lớp này nếu thay đổi SAU `32cf3ad` làm nó tệ hơn.
- Mọi giới hạn đã khai trong đặc tả (§2.9 tệp một Điều; §2.21/§2.22/§2.23 đường `<số hiệu>`; §2.39 nhãn số trùng số khoản; §2.41 thu hẹp miền nhãn nhiều vế; chặn oan ký tự ngoài danh sách cho phép) là quyết định chủ kho.

## PHẠM VI lượt này — chỉ phần đổi SAU lượt 45
Diff cần chấm: `git diff 32cf3ad db917eeac207602b28a7de6424e765f5ed40c685`. Gồm:
1. **r46** (`aa789f8`): vá hai lớp P3 của lượt 45 — viết lại liên kết hồ sơ lượt 44 (`ops/acceptance/llm-khoan-docx/r1/review-44-codex/VERDICT.md`, quy ước `LIEN_KET.md`), sửa mô tả ở `docs/GOI_AGENT_DA_NEN.md` (dấu `‘`, điều kiện chữ ASCII không lặp), docstring `_doan_trong` và chú thích bộ đếm trong `scripts/tl_core/llm_route.py` (chỉ chú thích, không đổi mã); đặc tả/lease r46; CHANGELOG; manifest.
2. **Merge `origin/master`** (`23e24c2`): không xung đột. Phần của PR so với master tách bằng `git diff origin-master-tai-merge..db917eeac207602b28a7de6424e765f5ed40c685` — tức `git diff 23e24c2^2 db917eeac207602b28a7de6424e765f5ed40c685`. Kiểm merge không làm hỏng tệp của packet (`scripts/tl_core/llm_route.py`, `llm_route_test.py`, `ops_misc.py`, `tl_selftest.py`, `docs/GOI_AGENT_DA_NEN.md`, `RELEASE_MANIFEST.json`).
3. **r47** (`15826b0`, `db917eeac207602b28a7de6424e765f5ed40c685`): chỉ đặc tả/lease gia hạn và nâng trần; không đổi hành vi.

Việc cần làm:
1. Đối chiếu hai lớp P3 lượt 45: ĐÃ VÁ THẬT / VÁ MỘT PHẦN / CHƯA VÁ. Với liên kết: readback từng đích từ vị trí archive (blob tại `reviewed_sha` của lượt 44 tồn tại, dòng nằm trong tệp, đường tương đối mở được, neo có thật).
2. Xác nhận diff `32cf3ad..db917eeac207602b28a7de6424e765f5ed40c685` không đổi hành vi runtime ngoài phần merge master, và phần merge không chạm/không làm hỏng đường của packet.
3. Chạy các bộ test có sẵn (mục "Cách đo") và báo số đạt/tổng.
4. Lease r47: write set phủ mọi tệp đổi trong `32cf3ad..db917eeac207602b28a7de6424e765f5ed40c685` thuộc packet (trừ nội dung đến từ master), spec_hash khớp, `thay_the_cho: []` kèm lý do (r46 đã hết hạn).
KHÔNG viết thêm tệp thử nghiệm, chuỗi thử nghiệm hay script dò mới; điều chỉ kiểm được bằng thử nghiệm mới thì ghi vào "Không đo được".

## Cách review — theo LỚP lỗi, kèm hint patch
Mỗi finding là một LỚP: bất biến, miền (mọi đường vào theo đọc mã), hint patch đóng cả lớp tại một chỗ, hint test. Hạng P0–P3. Báo đủ P3.

## Cách đo (không cần mạng)
```
python scripts/tl_core/llm_route_test.py
python scripts/tl.py --deterministic workflow-audit --strict --json
python scripts/tl.py --deterministic golden-test --json
python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json
python ops/lease_publish.py check --root . ops/leases/llm-khoan-docx-r47-g1-claude.yaml
python scripts/tl.py --selftest        # ~6 phút
```
Thư mục RỖNG `/tmp/.git` (sandbox để lại) làm khoảng 14 ca selftest `r973_bootstrap_*`, `wp433_*`, `wp727_tl_gws_refresh` đỏ trên cả base lẫn head — đỏ sẵn, không phải hồi quy; đối chiếu với base nếu thấy đỏ.

## Ràng buộc
- KHÔNG gọi Claude/Anthropic API thật, KHÔNG chạy `claude -p`, KHÔNG chạy `tl llm-khai-niem` với model thật. Không đọc/in bí mật.
- KHÔNG push, KHÔNG gọi GitHub, KHÔNG sửa tệp đã theo dõi trong cây.

## Đầu ra
Ghi tăng dần vào `.review/VERDICT.md`:
```
# Verdict packet #1525 r47 lượt 47 — Codex
reviewed_sha: db917eeac207602b28a7de6424e765f5ed40c685
## Đối chiếu lượt 45 và đặc tả r47
| Mục | Trạng thái | Bằng chứng |
## Findings THEO LỚP
## Kết quả test
## Không đo được
P0_mo: <số>
P1_mo: <số>
P2_mo: <số, KHÔNG tính lớp đã miễn can-tai-nguyen-doc-nguon trừ khi diff sau 32cf3ad làm nó tệ hơn>
P3_mo: <số>
VERDICT: APPROVE | REQUEST_CHANGES
```
APPROVE chỉ khi P0_mo = P1_mo = P2_mo = P3_mo = 0.

**BẮT BUỘC — tin nhắn trả lời CUỐI CÙNG của bạn (in ra stdout) phải kết thúc bằng đúng MỘT dòng, không có gì sau nó:**
`KET_LUAN: approve` nếu VERDICT là APPROVE, ngược lại `KET_LUAN: request_changes`.
