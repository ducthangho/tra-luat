# Báo cáo Review Độc Lập ĐẶC TẢ — Lượt 4 — Packet `#1807` (`agy-hai-che-do-b` r4)

## 1. Preflight, danh tính thực tế và giới hạn đo

- **Đối tượng review:** [agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md) (chỉ đọc, không sửa tệp, không đọc env/secrets, không gọi mạng, không chạy `agy` hay `kill`).
- **Hai lệnh shell riêng rẽ tự đo:**
  1. `git rev-parse HEAD` → `rc=0`: `075b9db80a9810915b125acd8dad153bda998b8c` (**khớp**).
  2. `sha256sum ops/specs/agy-hai-che-do-b-r4.md` → `rc=0`: `c2bd5d09f4aeff7824aca8627ccaae17f31ee06989035e88d8d2aef320e4a3f3` (**khớp**).
  - Kiểm `bam_r3` trong r4 (`4599fbfed7646725309bea82aec4e60c7935176f4074cc52a0012841515a23f5`): khớp `doi_tuong` của [dac_ta-3.json](file:///tmp/r4review/ops/specs/agy-hai-che-do-b/review/verdict_lop/dac_ta-3.json) và [VERDICT.md](file:///tmp/r4review/ops/reviews/agy-hai-che-do-b-spec-review-3-antigravity/VERDICT.md).
- **Danh tính phiên reviewer thực tế (§4, §8.1, `ADR-0065`):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini` (khác họ `openai` của `executor: codex`; model hiển thị phiên: Gemini 4 Neon (High); bằng chứng đo máy độc lập ngoài phiên: `KHONG_DO_DUOC` theo `ADR-0065`)
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
- **Phần chưa đo (`not_run` / `KHÔNG ĐO ĐƯỢC`):**
  - Số lease đang sống trên GitHub: `KHÔNG ĐO ĐƯỢC` (không gọi mạng, không suy từ clone tạm).
  - Ba phép kiểm Git cho OID land `ADR-0055`/`ADR-0053`: `not_run` (chỉ chạy đúng 2 lệnh shell được phép; đã đối chiếu 3 dòng khai trần đầu r4 khớp nguyên văn [SKILL.md](file:///tmp/r4review/.claude/skills/soan-spec/SKILL.md#L174-L187)).
  - Tệp `docs/adr/0045-*.md`: chưa mở trực tiếp do không có lệnh liệt kê thư mục; đã đối chiếu quy định `ADR-0045` qua [PROTOCOL_DA_PHIEN.md](file:///tmp/r4review/docs/PROTOCOL_DA_PHIEN.md) §8, §20 và [0041-ngan-sach-executor-claude-70-codex-30.md](file:///tmp/r4review/docs/adr/0041-ngan-sach-executor-claude-70-codex-30.md).
  - Chạy thử test / `lease_publish.py`: `not_run` (chỉ đọc; đánh giá bằng đối chiếu trực tiếp mã nguồn [launcher.py](file:///tmp/r4review/.claude/dev/launcher.py), [launcher_test.py](file:///tmp/r4review/.claude/dev/launcher_test.py), [agy_route.py](file:///tmp/r4review/.claude/dev/agy_route.py), [ci_dang_ky_test.py](file:///tmp/r4review/.claude/dev/ci_dang_ky_test.py) và [lease_publish.py](file:///tmp/r4review/ops/lease_publish.py)).

---

## 2. Đánh giá chất lượng đặc tả và việc thu hẹp theo `ADR-0069` Q3

- **Tuân thủ `ADR-0069` Q3(1) (thu hẹp revision thứ 4):** Hợp lệ. So với [agy-hai-che-do-b-r3.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r3.md#L72-L79), r4 bỏ 3 mục tiêu (`M2` `antigravity-api`, phần `agy-han-muc` của `M4`, và `M8` `docs/GOI_AGENT_DA_NEN.md`), giữ 5 mục tiêu (`M1`, `M3`, `M5`, `M6`, `M7`) với đánh số gốc và không thêm mục mới (nhánh cách ly `_XAC_THUC_DA_DO` gộp vào `M1` vốn đã là ràng buộc của Q1/N6b từ r3). `write_set` thu từ 4 còn 3 tệp sản phẩm. Phần cắt ra chuyển sang packet kế nhiệm `#1808` (đã mở theo sổ `#1807` comment `7882174239`) kèm quyết định sửa Q3/Q4 của chủ kho. Mục 8 chốt rõ r4 là lần thu hẹp cuối, không có r5.
- **Tính khả thi kỹ thuật (đối chiếu mã nguồn):**
  - `_do_antigravity` ([launcher.py](file:///tmp/r4review/.claude/dev/launcher.py#L4964-L5025)): chèn lọc biến bằng `agy_route.dung_env(mt, "sub")` (lọc cả 3 khoá không phân biệt hoa thường, kể cả biến rỗng, không sửa env cha — [agy_route.py](file:///tmp/r4review/.claude/dev/agy_route.py#L127-L131)) ngay sau `mt = _env_da_chuan(moi_truong)` và tách phép tra `_XAC_THUC_DA_DO.get((duong_agy, ("models",)))` giữ đúng thụt lề 8 dấu cách bảo toàn nguyên văn cả 10 mỏ neo đột biến AGY ở [launcher_test.py](file:///tmp/r4review/.claude/dev/launcher_test.py#L18873-L18928) và `t145`–`t148` ([launcher_test.py](file:///tmp/r4review/.claude/dev/launcher_test.py#L6166-L6410)) mà không chạm `launcher_test.py` (đạt L2).
  - `_do_agy_thu_tu`: gọi `agy_route.thu_tu_hieu_luc(None, env)` ([agy_route.py](file:///tmp/r4review/.claude/dev/agy_route.py#L70-L79)); yêu cầu không in dữ liệu cấu hình thô khi `LoiCauHinh` là chính xác vì `doc_thu_tu` ([agy_route.py](file:///tmp/r4review/.claude/dev/agy_route.py#L50)) có kèm `{gia_tri!r}` trong thông điệp lỗi.
  - `N9` và `MOI` trong [ci_dang_ky_test.py](file:///tmp/r4review/.claude/dev/ci_dang_ky_test.py#L55) / [ci_dang_ky_test.py](file:///tmp/r4review/.claude/dev/ci_dang_ky_test.py#L732-L736): khớp đúng mẫu `agy_route_test` đổi tiền tố `launcher_agy`, qua đủ L6(a)–(d).
  - Toàn bộ L1–L7 và các mục bắt buộc của [SKILL.md](file:///tmp/r4review/.claude/skills/soan-spec/SKILL.md#L194-L210) đều đủ, không có mâu thuẫn nội tại.

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (§8, §8.3, `ADR-0068`)

Đối chiếu toàn bộ 7 finding (`F1`–`F7`) của Lượt 3 ([VERDICT.md](file:///tmp/r4review/ops/reviews/agy-hai-che-do-b-spec-review-3-antigravity/VERDICT.md), [dac_ta-3.json](file:///tmp/r4review/ops/specs/agy-hai-che-do-b/review/verdict_lop/dac_ta-3.json)) trên r4 (`c2bd5d09…`, SHA `075b9db8…`):

- F1 | ĐÃ VÁ THẬT | Mục 4 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L51)) chuyển mục tiêu `antigravity-api` (M2, N3, N4) sang `#1808` theo Q3(1), ghi nhận chủ kho đã sửa Q4 và cấm dùng tồn tại tệp `.enc` làm bằng chứng cấu hình; mục 10 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L98)) giữ vết và chốt rõ chuyển phạm vi không chứng minh đã vá mã. Quét toàn tệp r4: 0 biểu hiện còn lại của lỗi `.enc`. *(Ghi chú §8.3: đóng trong phạm vi đặc tả r4; phần thực thi/spec API thuộc `#1808` tự kiểm riêng.)*
- F2 | ĐÃ VÁ THẬT | Mục 2 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L42)) cấm thêm probe `/usage`; mục 4 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L51)) chuyển `agy-han-muc` (phần hạn mức của M4, N6) sang `#1808`, ghi nhận chủ kho sửa Q3 và chốt hạn mức không đo được phải báo `KHONG_DO_DUOC`. Quét toàn tệp r4: mọi nhánh không đo được (N2, N5, N7) đều trả `KHONG_DO_DUOC`, 0 chỗ nâng nhãn thành `DUNG_DUOC`. *(Ghi chú §8.3: tương tự F1, phần hạn mức do `#1808` tự kiểm.)*
- F3 | ĐÃ VÁ THẬT | Đồng bộ toàn tệp theo L1: mục 2 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L42)) thêm duy nhất `agy-thu-tu`; mục 3 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L46-L48)) đúng 3 tệp sản phẩm; mục 5 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L57-L63)) khai và đếm đúng 5 mục tiêu (`M1, M3, M5, M6, M7`); N7 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L72)) khớp 1 mục mới `agy-thu-tu` + fallback `sub`; N10/N12 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L76-L78)) khớp đúng 2 tên (`antigravity`, `agy-thu-tu`); mục 1 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L34)) ghi mốc `06:50 UTC` cho ảnh chụp lease.
- F4 | ĐÃ VÁ THẬT | Mục 7 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L82)) chỉ áp `ADR-0053` cho kích thước và dẫn 4 trục `ADR-0069` Q2 sang Q3 (không `nang_tran`); mục 8 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L86)) chốt R4 là lần thu hẹp cuối (không r5), E2 chỉ cho thiếu tài nguyên ngoài Q2, E3 đúng nghĩa đảo chỉ đạo theo `ADR-0067`, và xác nhận xung đột lease chặn thi công theo §4 chứ không phải E3.
- F5 | ĐÃ VÁ THẬT | Khối metadata ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L13-L23)) khai đủ bộ trường `codex`/`openai`/`codex_service`/`machine` và `google_antigravity`/`gemini`/`antigravity`/`machine/local` + `assurance_target: cross_approved` khớp [lease_publish.py](file:///tmp/r4review/ops/lease_publish.py#L120-L248); đoạn đầu ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L25)) chốt điều kiện ngoại lệ `ADR-0045`, kiểm trần `ADR-0041`, `lease_publish.py check`, `ADR-0065` và human readback trước land; N12 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L78)) và mục 11 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L103)) phân công rõ phiên điều phối Windows qua Desktop Commander trên ASUS và nêu rõ chưa xác nhận truy cập ASUS từ cloud.
- F6 | ĐÃ VÁ THẬT | Mục tiêu 8 và N4 đã chuyển `#1808`; mọi mục tiêu còn lại (`M1, M3, M5, M6, M7`) đều có ≥1 tiêu chí kèm điều kiện ĐỎ rõ (L3). N1 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L68)) phủ đủ cả 3 tên khoá riêng, biến thể hoa thường, biến rỗng, tổ hợp cả ba, và `--version` trả `rc 0` kèm phiên bản (khớp `_phien_ban` ở [launcher.py](file:///tmp/r4review/.claude/dev/launcher.py#L3769-L3773)); N2 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L69)) phủ đủ `DUNG_DUOC`/`KHONG_DO_DUOC`/`THIEU`; N6b ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L71)) phủ từng tên khoá riêng, cả ba, đầu ra `--version`, bộ đệm giả báo lỗi khi tra và cả hai đột biến ngược chiều.
- F7 | ĐÃ VÁ THẬT | N8 ([agy-hai-che-do-b-r4.md](file:///tmp/r4review/ops/specs/agy-hai-che-do-b-r4.md#L73)) đã liệt kê đủ cả bốn ca `t145`, `t146`, `t147`, `t148` khớp [launcher_test.py](file:///tmp/r4review/.claude/dev/launcher_test.py#L6166-L6410).

- **Tỷ lệ hội tụ theo lớp (§12, `ADR-0069` Q4):** `|F|/|U| = 7/7 = 100%`. Không có lớp nào lặp ≥ 3 lượt; **0 finding mới** (P0–P3).

---

## 4. Bảng lớp (`ADR-0068` Q1, `ADR-0069` Q5)

Giữ đúng `id` và `class_slug` theo [dac_ta-3.json](file:///tmp/r4review/ops/specs/agy-hai-che-do-b/review/verdict_lop/dac_ta-3.json):

| `id` | `class_slug` | trạng thái | mức cũ | mức cao nhất còn mở | nguồn lượt / đối tượng | bằng chứng đóng lớp |
|---|---|---|---|---|---|---|
| `F1` | `q4-n3-sai-co-che-agent-creds` | `dong` | P1 | `null` | Lượt 3 (`4599fb…`) → đóng Lượt 4 (`c2bd5d…`) | Bỏ M2/N3/N4 sang `#1808` theo Q3(1); mục 4 cấm `.enc`, mục 10 tách rõ khỏi vá mã. |
| `F2` | `q3-han-muc-nang-nhan-khong-do-duoc` | `dong` | P1 | `null` | Lượt 3 (`4599fb…`) → đóng Lượt 4 (`c2bd5d…`) | Bỏ `agy-han-muc`/N6 sang `#1808` theo Q3(1); mục 2 cấm `/usage`, mọi nhánh không đo được của r4 trả `KHONG_DO_DUOC`. |
| `F3` | `l1-dem-muc-va-loi-import-mau-thuan` | `dong` | P2 | `null` | Lượt 3 (`4599fb…`) → đóng Lượt 4 (`c2bd5d…`) | Thống nhất toàn tệp: 3 tệp `write_set`, 5 `muc_tieu`, 1 mục mới (`agy-thu-tu`), 2 mục doctor (`antigravity`, `agy-thu-tu`), mốc đo lease rõ. |
| `F4` | `luat-dung-mau-thuan-adr0069-va-adr0067` | `dong` | P2 | `null` | Lượt 3 (`4599fb…`) → đóng Lượt 4 (`c2bd5d…`) | Mục 7–8 tuân đúng `ADR-0069` Q2–Q3 (không `nang_tran` cho 4 trục Q2, không r5) và `ADR-0067` (xung đột lease là §4, không phải E3). |
| `F5` | `executor-codex-sensitive-thieu-ngoai-le-adr0045` | `dong` | P2 | `null` | Lượt 3 (`4599fb…`) → đóng Lượt 4 (`c2bd5d…`) | Đủ tuple identity/assurance khớp `lease_publish.py`, chốt điều kiện ngoại lệ `ADR-0045`/`ADR-0041` trước lease và phân công N12 Windows. |
| `F6` | `l3-thieu-tieu-chi-va-nhanh-am` | `dong` | P2 | `null` | Lượt 3 (`4599fb…`) → đóng Lượt 4 (`c2bd5d…`) | Mọi `muc_tieu` r4 có tiêu chí + phép làm ĐỎ; N1/N2/N6b đủ 3 tên khoá, biến rỗng, hoa thường, đầu ra `--version`, bộ đệm giả. |
| `F7` | `n8-thieu-t148-trong-lenh-nham-dich` | `dong` | P3 | `null` | Lượt 3 (`4599fb…`) → đóng Lượt 4 (`c2bd5d…`) | N8 đã bổ sung đủ `t145`, `t146`, `t147`, `t148`. |

- **Finding mới phát hiện trên r4:** Không có (`0 P0`, `0 P1`, `0 P2`, `0 P3`).

---

## 5. Tách biệt điều kiện cấp lease và nghiệm thu / merge sau này

1. **Điều kiện đóng băng & cấp lease (chặn trước thi công — chưa cấp lease từ verdict này):**
   - Ghi bền quyết định duyệt ngoại lệ `ADR-0045` của chủ kho (comment ghi hộ/chủ kho theo `ADR-0067`, neo `#1807` và `spec_sha256` `c2bd5d09…`) và ký lease `sensitive` đúng băm r4.
   - Fetch đủ `refs/heads/*` và chạy `python3 ops/lease_publish.py ai-dang-giu --root . <tệp>` riêng cho từng tệp trong 3 tệp `write_set` ⇒ phải ra `NGƯỜI_GIỮ 0` cả ba (lỗi đo hoặc còn người giữ thì chặn theo §4).
   - Dispatcher kiểm trần `ADR-0041` và chạy `python3 ops/lease_publish.py check` đạt với tệp lease thật.
2. **Nghiệm thu & cổng merge sau thi công (trên SHA ứng viên):**
   - **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:** Bước 1 (làn lưu trữ M8) không khớp → Bước 2 (`write_set` chạm `.claude/dev/**`) **khớp → dừng ngay tại bước 2, chốt `windows: required`**.
   - **M9 (`ADR-0060`):** `full_mutant_audit` **bắt buộc** vì diff chạm `.claude/dev/**`.
   - **Kích thước (`ADR-0053`):** đo `git diff --numstat` trước review mã (`≤ 6` tệp và `≤ 450` dòng thêm).
   - **Thi công & kiểm thử:** hoàn thành N1, N2, N5, N6b, N7, N8, N9, N10, N11 (và N12 do phiên điều phối Windows chạy trên ASUS theo `ADR-0057`); review mã độc lập khác họ `openai` (§8, `ADR-0065`), human readback và duyệt merge neo exact SHA theo `ADR-0045` và `ADR-0060` M6–M7.
   - *Lưu ý triển khai (không chặn):* (i) tệp bàn giao lịch sử [handoff-agy-hai-che-do-b-codex-20261220.md](file:///tmp/r4review/ops/prompts/handoff-agy-hai-che-do-b-codex-20261220.md) vẫn chứa phạm vi kỹ thuật r2 — executor chỉ lấy r4 làm hợp đồng thi công; (ii) ở N1 trên Windows, nên truyền dict env trực tiếp cho `_do_antigravity` để biến thể chữ thường giết được đột biến chỉ lọc chữ hoa trên cả hai nền.

Đạt ngưỡng `0 P0–P2 mở` (`0 P0`, `0 P1`, `0 P2`, `0 P3`).

VERDICT: APPROVE
