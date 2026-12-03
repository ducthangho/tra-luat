# Review offline packet #1525 LLM-KHOAN-DOCX r50 (PR #1517, ducthangho/tra-luat) — lượt 49 (lời gọi 50), reviewer Codex, LỜI GỌI CUỐI

Lời gọi Codex thứ 50/50 (lease `ops/leases/llm-khoan-docx-r50-g1-claude.yaml`, `review_calls_limit: 50`; chủ kho 03-12-2026: *"Sửa 1 số, trần 50"* — đúng một lượt review trên head sẽ land).

Bạn là reviewer độc lập. Thư mục làm việc là bản sao RỜI của kho, checkout detached đúng commit cần review:

- reviewed_sha: `52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51`
- base_sha: `64b7f2c14776d5d0e1d34a6be4725490956f5bec`
- Đặc tả hiện hành: `ops/specs/llm-khoan-docx-r50.md` (§2.48 r46, §2.49 r47, §2.50 r48, §2.51 r49, §2.52 r50). Kiểm sha256 khớp `spec_hash` của lease r50.
- Lượt 48 (lời gọi 49) chấm `b21a652`: `ops/acceptance/llm-khoan-docx/r1/review-48-codex/VERDICT.md` — REQUEST_CHANGES, 0 P0–P2, 1 lớp P3 `dong-bo-tran-review` (§5 spec r49 còn ghi trần 48); `huong-dan-docx` xác nhận ĐÓNG.
- Lượt 47 (lời gọi 48) chấm `558e6c0`: `ops/acceptance/llm-khoan-docx/r1/review-47-codex/VERDICT.md` — REQUEST_CHANGES, 0 P0–P2, 1 lớp P3 `huong-dan-docx` (docstring `_doan_trong`).
- Lượt trước (46, lời gọi 47) chấm `db917ee`: `ops/acceptance/llm-khoan-docx/r1/review-46-codex/VERDICT.md` — REQUEST_CHANGES, 0 P0–P2, 2 lớp P3 (`huong-dan-docx`, `dong-bo-tran-review`). Lượt 45 chấm `32cf3ad`: `review-45-codex/VERDICT.md`.

Đọc `CLAUDE.md` ở gốc kho trước.

## Quyết định chủ kho đã chốt (KHÔNG phải finding)
- Lớp P2 `can-tai-nguyen-doc-nguon` (vòng đời bộ chạy `tl extract`, `_chay_gioi_han`/`_thu_hoi`/`_cho_ket_qua`) được **MIỄN TRỪ** bởi chủ kho trên Issue #1525 (comment 7210498899) và chuyển sang packet kế nhiệm **Issue #1571**. Runner giữ nguyên như ở `32cf3ad`. Chỉ báo finding ở lớp này nếu thay đổi SAU `32cf3ad` làm nó tệ hơn.
- Mọi giới hạn đã khai trong đặc tả (§2.9 tệp một Điều; §2.21/§2.22/§2.23 đường `<số hiệu>`; §2.39 nhãn số trùng số khoản; §2.41 thu hẹp miền nhãn nhiều vế; chặn oan ký tự ngoài danh sách cho phép) là quyết định chủ kho.

## PHẠM VI lượt này — phần đổi SAU lượt 45 (`32cf3ad`), trọng tâm là r48–r50
Diff cần chấm: `git diff 32cf3ad 52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51`. Gồm:
1. **r46** (`aa789f8`): vá hai lớp P3 của lượt 45 (liên kết hồ sơ lượt 44 theo `LIEN_KET.md`; mô tả đầu dòng trong `docs/GOI_AGENT_DA_NEN.md`; docstring/chú thích trong `scripts/tl_core/llm_route.py`); đặc tả/lease r46; CHANGELOG; manifest. Đã được lượt 46 xác nhận 43/43 liên kết.
2. **Merge `origin/master`** (`23e24c2`): không xung đột. Phần của PR so với master tách bằng `git diff 23e24c2^2 52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51`. Lượt 46 đã kiểm merge không làm hỏng tệp của packet; chỉ cần xác nhận không có thay đổi mới ở đó.
3. **r47** (`15826b0`, `db917ee`): chỉ đặc tả/lease gia hạn và nâng trần 47; không đổi hành vi.
4. **r48** (`52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51`): vá hai lớp P3 của lượt 46 — chú thích danh sách cho phép đầu dòng và docstring `_doan_trong` trong `llm_route.py`, câu đầu dòng ở `docs/GOI_AGENT_DA_NEN.md`, spec r48 (§2.49 cập nhật, §2.50 mới, §5 trần 48), lease r48 (`thay_the_cho` r47, r47 mang `da_bi_thay_the`), hồ sơ lượt 46 ở `ops/acceptance/llm-khoan-docx/r1/review-46-codex/` (kèm `GHI_CHU.md` giải thích số lượt/lời gọi), CHANGELOG, manifest.

5. **r49** (`52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51`): docstring `_doan_trong` và chú thích `_KHOI_BO_QUA` trong `llm_route.py` liệt kê đủ nhánh duyệt khối DOCX (P3 lượt 47); spec/lease r49 (trần 49, bia mộ r48↔r49), hồ sơ lượt 47 (`review-47-codex/`), CHANGELOG, manifest, `LIEN_KET.md`.
6. **r50** (`52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51`): chỉ đặc tả/lease/hồ sơ — spec r50 §5 trần 50, §2.52 mới; lease r50 (trần 50, `review_calls_used_truoc: 49`, bia mộ r49↔r50); hồ sơ lượt 48 (`review-48-codex/`); CHANGELOG; manifest; `LIEN_KET.md`. Không đổi mã.

Việc cần làm:
00. Đối chiếu lớp P3 lượt 48 (`dong-bo-tran-review`): MỌI con số trần/đã dùng trong spec r50 (§2.49–§2.52, §5) và lease r50 phải nhất quán; các mốc lịch sử mang nhãn revision của chúng. Tính lại tổng đã dùng.
0. Đối chiếu lớp P3 lượt 47 (`huong-dan-docx`, docstring `_doan_trong`): so TỪNG nhánh trong docstring với mã (`_doan_trong`, `_sdt_hop_le`, `_KHOI_BO_QUA`, `_kiem_don_tri`, bên gọi chặn "bang"/"la"). Rà cả các mô tả khác của bộ duyệt DOCX để lớp này không còn chỗ nào khác.
1. Đối chiếu hai lớp P3 lượt 46 (`huong-dan-docx`, `dong-bo-tran-review`): ĐÃ VÁ THẬT / VÁ MỘT PHẦN / CHƯA VÁ, so mô tả với mã thật (`dau_dong_cho_phep`, `_doan_trong`, bảng ký tự cho phép) và so spec r48 với lease r48.
2. Xác nhận `git diff db917ee 52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51` không đổi hành vi runtime (chỉ chú thích/docstring/tài liệu/hồ sơ).
3. Chạy các bộ test có sẵn (mục "Cách đo") và báo số đạt/tổng.
4. Lease r50: write set phủ mọi tệp đổi trong `32cf3ad..52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51` thuộc packet (trừ nội dung đến từ master), spec_hash khớp, bia mộ hai chiều r49↔r50 (các cặp trước giữ), trần 50 và `review_calls_used_truoc: 49` khớp spec §2.52/§5.
KHÔNG viết thêm tệp thử nghiệm, chuỗi thử nghiệm hay script dò mới; điều chỉ kiểm được bằng thử nghiệm mới thì ghi vào "Không đo được".

## Cách review — theo LỚP lỗi, kèm hint patch
Mỗi finding là một LỚP: bất biến, miền (mọi đường vào theo đọc mã), hint patch đóng cả lớp tại một chỗ, hint test. Hạng P0–P3. Báo đủ P3.

## Cách đo (không cần mạng)
```
python scripts/tl_core/llm_route_test.py
python scripts/tl.py --deterministic workflow-audit --strict --json
python scripts/tl.py --deterministic golden-test --json
python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json
python ops/lease_publish.py check --root . ops/leases/llm-khoan-docx-r50-g1-claude.yaml
python scripts/tl.py --selftest        # ~6 phút
```
Thư mục RỖNG `/tmp/.git` (sandbox để lại) làm khoảng 14 ca selftest `r973_bootstrap_*`, `wp433_*`, `wp727_tl_gws_refresh` đỏ trên cả base lẫn head — đỏ sẵn, không phải hồi quy; đối chiếu với base nếu thấy đỏ.

## Ràng buộc
- KHÔNG gọi Claude/Anthropic API thật, KHÔNG chạy `claude -p`, KHÔNG chạy `tl llm-khai-niem` với model thật. Không đọc/in bí mật.
- KHÔNG push, KHÔNG gọi GitHub, KHÔNG sửa tệp đã theo dõi trong cây.

## Đầu ra
Ghi tăng dần vào `.review/VERDICT.md`:
```
# Verdict packet #1525 r50 lượt 49 (lời gọi 50) — Codex
reviewed_sha: 52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51
## Đối chiếu lượt 46–48 và đặc tả r50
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
