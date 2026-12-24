tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-GATE
packet_id: kiem-dong-wp-gate
ban: r1
packet_issue: 1864
trang_thai: nhap              # NHÁP — chạm E4 (sửa ADR-0060 M11): chủ kho duyệt băm sau khi review độc lập approve.
---

# `kiem-dong-wp-gate` — workflow chạy `kiem-dong-wp` khi đóng Issue packet ADR-0060 — bản **r1**

> Soạn trong phiên Claude Code trên web ngày 23-12-2026 theo yêu cầu chủ kho ("Thực hiện đầy đủ quy trình đến đóng
> việc đi", sau khi chọn mở packet theo prompt khuyến nghị). Quyết định ở mục 2 do chủ kho trả lời trong phiên
> ("Q1-Q8 theo khuyến nghị"). Tệp này không cấp quyền gì cho tới khi có lease còn hiệu lực (PROTOCOL §3.2, §4).

- `executor`: `claude` — model `claude-opus-5-6`, subscription. Lệnh: `launcher.py run --agent claude … -- env -u
  ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u TL_ANTHROPIC_API_KEY -u TL_MASTER_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY
  -u TL_GEMINI_API_KEY claude -p <prompt> --model claude-opus-5-6 --permission-mode acceptEdits` trên clone riêng ở đúng
  base. Trước lượt: `claude --setting-sources "" auth status --json` phải ra `loggedIn: true`, `authMethod` ∈
  {`claude.ai`, `oauth_token`}, `apiProvider: "firstParty"`. Write set có `.github/workflows/**` và `.claude/dev/**`:
  nếu `acceptEdits` chặn ghi dưới `.claude/` (đo 20-12, ghi chú memory của kho), executor dừng và báo, phiên điều phối
  áp diff đó tay từ bản executor viết ra ngoài cây — không nới quyền.
- `reviewer_provider`: `google_antigravity` — model `gemini-4-neon-xhigh`, đường `sub` (đăng nhập Google) trên ASUS qua
  `dkmt-router`, giữ `D:\tl-win\KHOA.txt` (ADR-0057). Lệnh: `python .claude/dev/launcher.py run … --json -- python
  .claude/dev/agy_route.py exec --thu-tu sub -- -p <prompt> --model gemini-4-neon-xhigh --output-format json`
  (`launcher.py run` từ chối `--agent` với `agy_route.py` và từ chối chuyển tiếp `agent-creds-exec --gemini`; router từ
  chối `--dangerously-skip-permissions`). Đường gửi prompt mở theo O1 từ PR #1861. Biên nhận review khai `provider:
  google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`, kèm
  `run.json`; `verdict_lop.v1` chỉ hai khoá `reviewer: {provider, model_family}`.
- `nguon_cap_viec`: chủ kho yêu cầu trong phiên `session_015Gtxrcf3umP9p6Gtbm8ooN` (23-12-2026) sau đề xuất "workflow
  `issues: closed` chạy `kiem-dong-wp`"; `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` mục *Cưỡng chế — M11*.
- `review_class`: **`sensitive`** — chạm `.github/workflows/**`, `.claude/dev/**`, ADR.
- `continuation_base` dự kiến: `bc3ae80` (`origin/master`, đo 2026-12-24T02:15Z; soạn ban đầu trên `6c047b9`). Đo lại lúc cấp lease (L5).
- `depends_on`: `[]`.

## 1. Phép đo nền (đo 20:08–20:15Z 23-12-2026, `origin/master` `6c047b9`)

| đo cái gì | nơi / lệnh | kết quả |
|---|---|---|
| workflow nghe sự kiện `issues` | `rg -n '^on:' -A6 .github/workflows/*.yml` | **0** workflow; bốn workflow có chữ `issues` đều là `schedule`/`push`/`workflow_dispatch` |
| phạm vi ADR-0060 | `rg -l '^dieu_kien_merge: ADR-0060@' ops/specs/*.md \| wc -l` trên 555 tệp | **44** tệp đặc tả |
| cổng hiện có | `.claude/dev/packet_loop.py:4320` `cmd_kiem_dong_wp` | đầu vào `--bien-ban` (YAML M8: `packet` `revision` `generation` `spec_hash` `head_da_review` `tree_h` `review` `windows` `duyet_chu_kho` `merge_commit` `tree_m` `ci_master` `nghiem_thu` `lease_cuoi` `landed` `moc_10_2_2`), `--lease`, `--bien-nhan-don` (D5 khi áp), `--chu-kho-comment`; không đọc state; rc 0 đóng được, khác 0 thì không |
| M11 hiện ghi | ADR-0060 dòng 221–250 | bảng sáu vị trí cổng, `.github/workflows/ci.yml` 0 dòng `ADR-0060\|dieu_kien_merge` |
| bộ đọc lease | `ops/lease_publish.py` `lenh_ai_dang_giu` (dòng 2735) và bộ quét ref | dùng lại, không viết bộ mới |
| kích thước | ước lượng | ~350–450 dòng thêm, 6 tệp mã/tài liệu (+ tệp spec); sát cặp trần `ADR-0053` — vượt thì dừng trước review và chia packet |

## 2. Quyết định đã chốt (chủ kho, 23-12-2026, "Q1-Q8 theo khuyến nghị")

| mã | quyết định |
|---|---|
| Q1 | Kích hoạt `issues: closed` + `workflow_dispatch` (input số Issue). Không chạy theo lịch. |
| Q2 | Tìm lease: quét `ops/leases/*.yaml` trên `refs/heads/ops/**` và `master` bằng bộ đọc của `ops/lease_publish.py`; chọn lease có `packet_issue` = số Issue, revision rồi generation cao nhất. Đặc tả mà `spec_path`/`spec_hash` của lease trỏ tới không có đúng một dòng `dieu_kien_merge: ADR-0060@…` ⇒ không áp: đăng một comment "không áp ADR-0060", không mở lại. Không thấy lease ⇒ `KHÔNG ĐO ĐƯỢC`. |
| Q3 | Biên bản M8 và biên nhận `don_rac.v1` lấy từ comment của chính Issue, chỉ comment do `ducthangho` hoặc `github-actions[bot]` đăng; nhiều bản thì bản mới nhất theo `created_at`. Executor đo dấu nhận diện thật của các bản M8 đã đăng và ghi vào docstring + một ca test; dòng `mien_cong:` của chủ kho truyền vào `--chu-kho-comment`. |
| Q4 | Cổng ĐỎ hoặc `KHÔNG ĐO ĐƯỢC` ⇒ mở lại Issue + một comment nêu mốc thiếu (fail-closed). ĐẠT ⇒ một comment xác nhận. `permissions:` chỉ `issues: write`, `contents: read`. Một comment mỗi lượt chạy. |
| Q5 | Executor/reviewer như hai dòng ở đầu tệp (reviewer cập nhật 24-12 theo khuôn `launcher.py run` mới; lượt review #1869 đã chạy trọn qua đường này). |
| Q6 | Chủ kho cho phép một lần cho cả packet: mỗi lượt executor ghi tạm `hasTrustDialogAccepted` cho đúng thư mục clone của lượt trong `~/.claude.json`, gỡ ngay sau lượt. |
| Q7 | Windows M3 trên ASUS qua `dkmt-router` (skill 4.2), giữ `D:\tl-win\KHOA.txt` (ADR-0057). `full_mutant_audit` gọi `ci-dot-bien-du.yml` bằng `workflow_dispatch` đúng head. |
| Q8 | Chỉ sửa mục *Cưỡng chế — M11* của ADR-0060 (thêm workflow vào bảng vị trí cổng, câu "1 cổng" thành có workflow gọi) và một dòng ở `docs/PROTOCOL_DA_PHIEN.md` §20. Chạm E4 ⇒ chủ kho duyệt băm. |

## 3. `write_set`

- `.github/workflows/ops-kiem-dong-wp.yml` (mới)
- `ops/kiem_dong_wp_gate.py` (mới — bộ thu thập đầu vào + quyết định; workflow chỉ gọi tệp này)
- `ops/kiem_dong_wp_gate_test.py` (mới — ca `rkdw_*` + bảng đột biến, dòng tổng `kiem_dong_wp_gate tests: N/N ca QUA · M/M dot bien GIET`)
- `.claude/dev/ci_dang_ky_test.py` (một mục `MOI` cho tệp test mới)
- `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` (mục *Cưỡng chế — M11*)
- `docs/PROTOCOL_DA_PHIEN.md` (§20, dòng ADR-0060)
- `ops/specs/kiem-dong-wp-gate-r1.md` (tệp này; chỉ lượt soạn spec ghi)

## 4. `ngoai_pham_vi`

- `.claude/dev/packet_loop.py` — `kiem-dong-wp` giữ nguyên; workflow gọi bản trên `origin/master` (memory: chạy cổng từ master).
- Required check / luật nhánh — GitHub không chặn được việc đóng Issue; đây là kiểm sau khi đóng.
- Tự dọn nhánh, tự tạo biên nhận `don_rac.v1` — workflow chỉ đọc.
- Hồi tố các Issue đã đóng trước khi land — chỉ chạy cho lần đóng sau land (và `workflow_dispatch` tay).

## 5. `muc_tieu`

1. `ops/kiem_dong_wp_gate.py` — `tim_lease(issue)`, `ap_adr0060(lease)`, `thu_m8(comments)`, `thu_don_rac(comments)`, `thu_mien(comments)`, `chay_cong(...)` gọi `packet_loop.py kiem-dong-wp`, `quyet_dinh(rc, out)` → một trong `DAT` · `DO` · `KHONG_DO_DUOC` · `KHONG_AP`; CLI `--issue N --dry-run` in hành động thay vì gọi API.
2. `.github/workflows/ops-kiem-dong-wp.yml` — Q1, Q4; checkout `master` đủ ref `ops/**` (fetch tường minh, đối chiếu tập tên `ls-remote` với `for-each-ref`, lệch ⇒ `KHONG_DO_DUOC`); không chèn biểu thức `${{ }}` vào thân `run` ngoài khối `env:`; không viết cú pháp biểu thức trong comment của `run`.
3. `ops/kiem_dong_wp_gate_test.py` — ca cho từng nhánh quyết định, đồ giả GIỮ TRẠNG THÁI cho API Issue (đếm lời gọi mở lại/comment), trích thân bước TỪ CHÍNH tệp YAML.
4. `.claude/dev/ci_dang_ky_test.py` — dòng `MOI`, regex đòi hai cặp số bằng nhau, khác 0.
5. `docs/adr/0060-…md` và `docs/PROTOCOL_DA_PHIEN.md` — Q8.

## 6. `nghiem_thu` (mỗi tiêu chí: phép đo làm nó ĐỎ)

| # | tiêu chí | đỏ khi |
|---|---|---|
| N1 | lease giả có `packet_issue`=N trên hai ref, generation khác nhau ⇒ chọn generation cao | đột biến lấy bản đầu tiên |
| N2 | đặc tả lease trỏ tới không có dòng `dieu_kien_merge` (và có HAI dòng) ⇒ `KHONG_AP`, 0 lời gọi mở lại, đúng 1 comment | đột biến coi thiếu dòng là áp / coi hai dòng là áp |
| N3 | không lease nào khớp ⇒ `KHONG_DO_DUOC`, mở lại 1 lần + 1 comment | đột biến coi không thấy là `KHONG_AP` |
| N4 | M8 do tác giả khác `ducthangho`/`github-actions[bot]` đăng ⇒ bị bỏ qua | đột biến bỏ lọc tác giả |
| N5 | hai bản M8 ⇒ lấy bản mới nhất theo `created_at` | đột biến lấy bản cũ |
| N6 | `kiem-dong-wp` giả rc=0 ⇒ `DAT`, 0 mở lại, 1 comment; rc=12 ⇒ `DO`, mở lại 1 lần, comment chứa các dòng `THIẾU` | đột biến đảo nhánh / nuốt rc |
| N7 | `kiem-dong-wp` ném / timeout / output rỗng với rc=0 ⇒ `KHONG_DO_DUOC` (không thành `DAT`) | đột biến tin rc=0 khi không có dòng `ĐÓNG ĐƯỢC WP` |
| N8 | tập ref `ls-remote` khác `for-each-ref` (thiếu một nhánh `ops/**`) ⇒ `KHONG_DO_DUOC` | đột biến bỏ phép so tập |
| N9 | workflow YAML: `on:` đúng `issues: [closed]` + `workflow_dispatch` có input; `permissions:` đúng `issues: write`, `contents: read`; mọi giá trị người dùng (`github.event.issue.*`, input) vào qua `env:`; `actionlint` (có `shellcheck`) rc=0 trên tệp; thân bước được ca test trích từ chính YAML và chạy với đồ giả | thêm quyền / chèn `${{ github.event.issue.title }}` vào `run` / actionlint đỏ |
| N10 | `--dry-run` không gọi API (đồ giả đếm 0 lời gọi ghi) | đột biến gọi API ở dry-run |
| N11 | `python3 ops/kiem_dong_wp_gate_test.py` xanh, bảng đột biến giết hết (`TinHieuChotCa`, không HONG, không tín dụng giả); không tiến trình con sống sót | ca đỏ / đột biến sống |
| N12 | `ci_dang_ky_test.py` xanh với dòng `MOI` mới | regex sai |
| N13 | ADR-0060 M11: vế dương — bảng có dòng `.github/workflows/ops-kiem-dong-wp.yml`; PROTOCOL §20 dòng ADR-0060 có tên workflow; `python3 .claude/dev/packet_loop.py adr-song --root .` và `doctrine-scan` rc=0 | thiếu dòng / cổng đỏ |
| N14 | Windows M3 `required` (chạm `.github/workflows/**`, `.claude/dev/**`): cặp nền/ứng viên trên ASUS, tập ca đỏ ứng viên ⊆ nền | đỏ mới trên ứng viên |
| N15 | `full_mutant_audit`: run `ci-dot-bien-du.yml` success đúng head | run đỏ / thiếu |

**Chạy thử trên nền `6c047b9`**: N1–N12 là tệp MỚI ⇒ "chưa làm"; N13 vế dương ĐỎ (bảng chưa có dòng workflow); N14, N15 đo
sau khi có diff.

## 7. `nang_tran`

RỖNG. Trục vòng/lời gọi/revision theo `ADR-0069` Q2–Q3 (thu hẹp/tách, không nâng). Trần kích thước `ADR-0053`: vượt thì
dừng trước review và chia (ví dụ tách tài liệu ADR/PROTOCOL ra packet riêng).

## 8. `luat_dung`

- `docs/PROTOCOL_DA_PHIEN.md` §12, `ADR-0069` Q2–Q4, `ADR-0060` (packet này có dòng `dieu_kien_merge`).
- E2: thiếu quyền mở Issue kế nhiệm khi phải tách (`ADR-0069` Q3); mang theo trục đã chạm, mức đã dùng, phần còn lại.
- E4: băm đặc tả này (sửa ADR) — chủ kho duyệt sau review độc lập approve.

## 9. `pham_vi_e`

**Chạm E4** (sửa văn bản ADR-0060 và PROTOCOL §20). Không chạm E5.

## 10. `hinh_dang_ke_thua`

`khong_ap_dung`. Bài học mang theo: workflow `workflow_dispatch`/sự kiện ít gặp là workflow không ai canh ⇒ phản chứng
trích thân bước từ chính YAML; `${{ }}` rỗng trong comment `run` làm GitHub từ chối tệp (`ops-don-ref.yml`, 16-08);
`for-each-ref` đọc bộ đệm — so tập tên với `ls-remote`; đồ giả phải giữ trạng thái và đếm thao tác ghi.

## 11. `chua_do_duoc`

- Dấu nhận diện của khối YAML M8 trong comment chưa đo (Q3: executor đo).
- Sự kiện `issues: closed` chỉ chạy thật sau khi workflow vào nhánh mặc định; lần chạy thật đầu tiên là canary sau land
  (đóng một Issue packet áp ADR-0060) — `chưa đo được` tới lúc ấy.
- Executor `acceptEdits` dưới `.claude/` có thể bị chặn (mục đầu tệp).
