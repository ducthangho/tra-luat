VERDICT: request_changes

# Review đặc tả lượt 2 — `PROVIDER-DEEPSEEK-NHAN-DIEN` r2 (Issue #1771)

## Định danh và bằng chứng preflight

- **Đối tượng review:** `SPEC.md` (đặc tả revision 2, chưa có mã), `sha256`: `db6826a838b8f8fd614b7a11cc92f054a0dd4cade6848466fa43525d8fd676e4` (tự đo `sha256sum SPEC.md` khớp chính xác với `prompt.snapshot`).
- **Đặc tả lượt trước (`SPEC_R1.md`):** `sha256`: `de37ac72dd8bce10a3b86198faf416f98cd68deddad59feeec94ba5bc2632365` (khớp `dac_ta-1.json` trường `doi_tuong`).
- **Verdict lượt 1 đối chiếu:** `VERDICT_DAC_TA_1.md` và `dac_ta-1.json` (`loai: dac_ta`, `luot: 1`, `luc: 2026-12-18T15:41:12Z`, `ket_luan: changes_requested`, 9 finding `S01`–`S09`).
- **Prompt đối chiếu:** `PROMPT.md` và `runs/28fa11ba/prompt.snapshot` trùng `sha256`: `c64d7bc8335859cc1b079bb3d8667f2e57be7154c2cb12cd6fb5fc0746b8a831`.
- **Kho nền `cay-kho/`:** HEAD `177f70dbe5e2b56fcf2b66e26e847d88a65403b8`, tree `4f600f74eb559bacb1dbbb724c7d15dd83e99f41`, `refs/remotes/origin/master` cùng OID `177f70dbe5e2b56fcf2b66e26e847d88a65403b8`, `git rev-parse --is-shallow-repository` ⇒ `false`, `git status --porcelain --ignored -uall` rỗng (sạch cả đầu và cuối phiên; mọi lệnh Python chạy với `PYTHONDONTWRITEBYTECODE=1 python3 -B` để không sinh `.pyc`).
- **Danh tính reviewer (khai đúng thực tế theo `AGENTS.md` §3–§4, `ADR-0050`, `ADR-0065`):**
  - `provider`: `google_antigravity` · `model_family`: `gemini` (Gemini 4; model/effort phục vụ từng request không có phép đo máy độc lập ⇒ `KHONG_DO_DUOC` theo `ADR-0065`) · `execution_surface`: `antigravity` · `transport`: `machine/local`.
  - Bọc chạy cục bộ: `runs/28fa11ba/run.json` (`run_id`: `28fa11ba306e47e293d174af224a0d38`, `provider`: `local_process`, `execution_surface`: `subprocess`, `transport`: `machine`).
  - Phạm vi thực thi: chỉ đọc `SPEC.md`, `SPEC_R1.md`, `VERDICT_DAC_TA_1.md`, `dac_ta-1.json` và `cay-kho/`; chỉ ghi `out/VERDICT.md`. Không sửa `cay-kho/` hay `SPEC.md`, không gọi dịch vụ mạng/API ngoài.
- **Loại review:** review ĐẶC TẢ lượt 2 (`loai: dac_ta`, `luot: 2`), áp `ADR-0068` (`INV-12`) và `ADR-0069` Q1–Q5. Ghi nhận quyết định thu hẹp E3 của chủ kho ở đầu `SPEC.md` (`issuecomment-7846419670`) như tiền đề đã có, không review lại quyết định thu hẹp; chỉ đánh giá đặc tả r2 làm đúng và đủ phạm vi sau thu hẹp theo luật kho.
- **Phân loại Windows theo `ADR-0060` M3:** `required` (khớp ngay bước 2 vì `write_set` chạm `.claude/dev/launcher.py`, `.claude/dev/launcher_test.py` và đặc tả khai `windows: required`). Phạm vi M9 (`full_mutant_audit`): bắt buộc vì `write_set` chạm `.claude/dev/**`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu từng finding `S01`–`S09` của lượt 1 (`dac_ta-1.json`, đối tượng `de37ac72…`) trên `SPEC.md` r2 (`db6826a8…`) và nền `cay-kho/` (`177f70db`). Áp đúng bốn nhãn của `docs/PROTOCOL_DA_PHIEN.md` §8 (`ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`) và quy tắc §8.3 (*"Thiếu quan sát, cắt acceptance hoặc chuyển biểu hiện ra ngoài scope không được tính là vá. Ghi phần `chua_do_duoc`/successor và authority riêng; giữ slug trong lịch sử"*).

- **Bốn finding bị thu hẹp E3 làm mất đối tượng (`S01`, `S03`, `S05`, `S07`):** theo luật §8.3, việc bỏ tính năng/chuyển sang ADR riêng (authority: quyết định E3 chủ kho `issuecomment-7846419670`, ghi ở `SPEC.md` đầu tệp, §0, §6) **không được xếp `ĐÃ VÁ THẬT`**. Cả bốn đều xếp **`CHƯA VÁ`** và mang sang `findings` ở mức **`P3`** (không chặn `approve` theo `ADR-0069` Q5 mục 1 & mục 4, giữ nguyên `id` và `class_slug` trong lịch sử thay vì tự đặt nhãn ngoài bốn nhãn).
- **Tín hiệu hội tụ theo lớp (`PROTOCOL_DA_PHIEN.md` §12, `ADR-0069` Q4.4):** từ `dac_ta-1` sang `dac_ta-2`, `|U| = 9` lớp mở ở lượt 1, `|F| = 1` lớp được xác minh `ĐÃ VÁ THẬT` (`tran-kich-thuoc-va-co-che-cat-khong-kha-thi`), tỷ lệ **`|F|/|U| = 1/9 ≈ 11,1%`** (< 50%, là chuyển tiếp < 50% **đầu tiên**, chưa tới ngưỡng dừng cứng 2 chuyển tiếp liên tiếp). Ngoài tập `U`, phát sinh **1 lớp mới** tại lượt 2 (`chot-url-ho-khac-biet-bo-phan-tich`, P1 — không tính vào tử số `F`).

| Finding lượt 1 | `class_slug` | Nhãn đối chiếu | Mức lượt 1 → lượt 2 | Cơ chế & bằng chứng tự đo trên `SPEC.md` r2 (`db6826a8…`) và `cay-kho/` (`177f70db`) |
|---|---|---|---|---|
| `S01` | `loi-phep-do-thanh-dat` | **CHƯA VÁ** | P1 → **P3** (ngoài phạm vi r2) | Thu hẹp E3 (`issuecomment-7846419670`) bỏ hẳn `--agent deepseek`, `.claude/dev/cach_ly.sh`, 9 mã `kiem-trong` và A10/A13 (`SPEC.md` §0 dòng 19–20, §6 dòng 69–70), chuyển sang **ADR riêng về cách ly**. Theo §8.3, chuyển ra ngoài phạm vi không tính là vá; hạ P3 để không chặn phạm vi hẹp r2, giữ slug cho ADR kế nhiệm. |
| `S02` | `ca-khong-do-dau-ra-hop-dong` | **VÁ HỜ** | P1 → **P1** | Các mục về `cach_ly.sh`/`bien_nhan_v2_test` bị bỏ theo E3, nhưng **7 biểu hiện cùng lớp vẫn còn ngay trên phạm vi r2** (§7.2, §8 A1–A7): A1 & A2 vẫn dùng lệnh `claude` cho cả nhánh `--agent claude` (lặp đúng S02.5 ⇒ `ten == "claude"` lọt và đột biến `chỉ chốt nhánh suy tên` không đỏ); A1 thiếu ca làm `urlsplit` ném `ValueError` dù §7.1b đòi bắt; thiếu đuôi shim Windows (`CLAUDE.EXE`/`.cmd`/`.bat`/`.ps1`) và tính chạy được trên Windows; A1 chưa chứng minh không chạy probe (`_probe_spawn`) trước khi chặn; A4 thiếu kiểm con chạy & đột biến thô; A6 thiếu điều kiện đỏ L3 và gọi nhầm là bất biến dù ca nền `r1335_*`/`r1499_*` sẽ đỏ nếu không `pop("ANTHROPIC_BASE_URL")`; A7 vẫn lặp S02.7 (lệch cơ chế `DOT_BIEN` chỉ đột biến `launcher.py`, thiếu đột biến vế âm). |
| `S03` | `chan-chuan-bi-codex-truoc-cach-ly` | **CHƯA VÁ** | P1 → **P3** (ngoài phạm vi r2) | Thu hẹp E3 bỏ `--agent deepseek` và `_probe_cach_ly`; `SPEC.md` §6 dòng 77–78 khai rõ không đổi hành vi nền của `lenh_run` (`cay-kho/.claude/dev/launcher.py:2679,2691–2696`). Tự kiểm mã nền: với lượt `claude` bị chốt r2 chặn trong `_quyet_dinh_agent` tại dòng 2685, `chuan_bi_xac_thuc` (dòng 2692) không bao giờ chạy; riêng lỗ gốc cho tác tử tách ly khác được chuyển sang ADR DeepSeek sau theo §8.3. |
| `S04` | `khai-adr-va-tham-quyen-tu-mau-thuan` | **VÁ HỜ** | P1 → **P2** | Đã vá 3/4 lỗi P1 lượt 1: §9 dòng 125–126 tường minh dùng trần mặc định fail-closed của `ADR-0055` và bỏ câu "năm lời gọi Codex"; bỏ A10 nên `Không chạm E4` (§10 dòng 138) nay đúng; §9 dòng 127–128 ghi rõ `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (`ADR-0050`) và bổ sung dẫn chiếu `ADR-0060` + đủ vế E3. Còn **3 điểm hở**: (1) §10 dòng 140 vẫn sai căn cứ `ADR-0067` QĐ2 (`packet sensitive kế nhiệm…` thay vì không thuộc Mission có `plan_hash` đã duyệt / đổi phạm vi E3) và thiếu mã E theo L7 (cùng §9 dòng 130 `merge do chủ kho`); (2) §9 dòng 132 (E2) thiếu các trường bắt buộc của bảng `ADR-0067` (`mức đã dùng, còn thiếu bao nhiêu, để làm gì`) và các cửa E2 còn hiệu lực theo bảng chuyển tiếp; (3) §9 dòng 128–129 đòi *"đo từ model phục vụ ghi trong đầu ra của lượt"* trong khi `launcher.py:2810` chỉ đo model cho Codex và lượt 1 đã ghi `KHONG_DO_DUOC` — `ops/bien_nhan_v2.py:767–793` từ chối `cross_approved` nếu `google_antigravity` có `model_evidence: khong_do_duoc` (`ADR-0065` iv). |
| `S05` | `bang-chung-kiem-trong` | **CHƯA VÁ** | P2 → **P3** (ngoài phạm vi r2) | Thu hẹp E3 bỏ `_probe_cach_ly`, `cach_ly.sh` và A11 (`SPEC.md` §0 dòng 20, §6 dòng 69–70), chuyển sang **ADR riêng về cách ly**. Xếp `CHƯA VÁ` + hạ P3 theo §8.3 & `ADR-0069` Q5.1 để giữ slug trong lịch sử. |
| `S06` | `huong-dan-goi-agent-khong-dong-bo` | **VÁ HỜ** | P2 → **P2** | Cả 4 chỗ về `deepseek`/`cach_ly.sh` lượt 1 mất đối tượng (đã tự kiểm `launcher.py:248,254–255,6325` và `docs/GOI_AGENT_DA_NEN.md:475,488` khớp 3 giá trị `claude`/`codex`/`khong`). Tuy nhiên **2 chỗ lệch đồng bộ mới vẫn nằm ngay trong phạm vi r2**: (1) §7.1c viết `"không đọc được host"` (có dấu) lệch với A3 kiểm `"khong doc duoc host"` (không dấu — đúng kiểu chuỗi ASCII của `launcher.py:248,254`), A3 bỏ sót lối ra thứ nhất (`ANTHROPIC_BASE_URL` / gỡ hoặc sửa biến) cùng đột biến cho `api.anthropic.com` và cụm `"khong doc duoc host"`, và §7.1c chưa định nghĩa thông báo khi URL bị chặn vì scheme/cổng/userinfo/backslash (S10) mà `urlsplit.hostname` vẫn là `api.anthropic.com`; (2) §7.3 đòi 5 nội dung trong mục `--agent` nhưng A7 chỉ kiểm 3 từ khoá + `"không đọc settings"`, bỏ sót điều kiện chặn, ý môi trường cloud đặt sẵn host hợp lệ, và các biến định tuyến khác. |
| `S07` | `dot-bien-shell-do-vi-thieu-tep` | **CHƯA VÁ** | P2 → **P3** (ngoài phạm vi r2) | Thu hẹp E3 bỏ mọi tệp `.sh` nên r2 không thêm mục nào vào `DOT_BIEN_HOOK` (`SPEC.md` §0 dòng 20, §5 dòng 59–63). Tự kiểm trực tiếp `cay-kho/.claude/dev/launcher_test.py:19158–19197`: nhánh `DOT_BIEN_HOOK` vẫn chưa có bước chạy `neutral` (khác nhánh `DOT_BIEN` ở dòng 19134–19150). Nợ giàn đột biến trên nền chưa vá nhưng nằm ngoài phạm vi r2 ⇒ `CHƯA VÁ` + hạ P3 theo §8.3. |
| `S08` | `tran-kich-thuoc-va-co-che-cat-khong-kha-thi` | **ĐÃ VÁ THẬT** | P2 → **Đóng** | Đã đóng trọn 3 biểu hiện của lớp: phạm vi rút gọn còn 3 tệp (`.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`, `docs/GOI_AGENT_DA_NEN.md`, ước 120–200 dòng thêm — khả thi rõ ràng dưới trần `ADR-0053` 6 tệp / 450 dòng thêm kể cả sau khi bổ sung S10/S02); bỏ hẳn nhãn sai `M6`; bỏ hẳn cơ chế cắt tài liệu tại chỗ trái §3.2. (Riêng lỗi gõ `2 tệp` ở bảng §0 dòng 22 so với `Ba tệp` ở §5 dòng 65 thuộc lớp mô tả mâu thuẫn `S09`.) |
| `S09` | `mo-ta-nen-chua-chinh-xac` | **VÁ SINH LỖI MỚI** | P3 → **P3** | Đã sửa đúng §3.1 (nay ghi chính xác `run.json` ghi `provider: anthropic_claude`, còn `ops/bien_nhan_v2.py:193–196` suy họ model mặc định `claude`) và bỏ A7 `95/98` cũ. Nhưng bản r2 **tự sinh 3 điểm mô tả sai/thiếu chuẩn L5 mới**: (1) §0 dòng 22 ghi `2 tệp, ước 120–200` mâu thuẫn trực tiếp với §5 dòng 59–65 liệt kê `Ba tệp`; (2) §3.3 dòng 46 ghi mốc đo mờ `Đo 16:3xZ` (vi phạm L5 đòi giờ đo cụ thể, lại muộn hơn chính thời điểm tạo tệp `SPEC.md` là `16:25:47Z` ngày 18-12-2026); (3) §11 dòng 154–156 xếp `dot-bien-shell-do-vi-thieu-tep` vào *"Lớp mới của lượt 1"* trong khi lớp này có nguồn từ `#1770` L2 (F08, 1 lần nên không kế thừa thành 2 theo Q3; số đếm tại `#1771` là 1). |

> **Cảnh báo `ADR-0069` Q4 (lớp kế thừa bước sang lần xuất hiện thứ 4):** Trong lượt `changes_requested` này, cả **4 lớp kế thừa đã có 3 lần xuất hiện** sau lượt 1 (`ca-khong-do-dau-ra-hop-dong`, `huong-dan-goi-agent-khong-dong-bo` đang mở thực chất ở P1/P2; và `loi-phep-do-thanh-dat`, `bang-chung-kiem-trong` mang sang ở mức P3 do chuyển ngoài phạm vi theo §8.3) đều có mặt trong `findings` ⇒ bước sang **lần xuất hiện thứ 4**. Theo `ADR-0069` Q4 mục 2 & Q6:
> 1. Trước khi sang revision 3 (`dac_ta-3`), phiên điều phối bắt buộc ghi một mục sổ `uy_quyen_quyet_dinh.v1` (`loai: xet_lai_cach_lam`) MỚI neo đúng `(loai=dac_ta, luot=2)` cho cả 4 slug này.
> 2. Revision 3 là revision đặc tả cuối cùng trong trần 3 của `ADR-0069` Q2. Nếu `dac_ta-3` đạt **`approve`** (0 P0/P1/P2 mở — các mục mang sang P3 không chặn `approve` theo Q5 mục 4), thì theo Q4 mục 1 lượt `approve` **không** tăng bộ đếm lên lần 5; ngược lại, nếu `dac_ta-3` tiếp tục `changes_requested` với bất kỳ lớp nào trong 4 lớp trên thì chạm **lần thứ 5 (dừng cứng theo Q4 mục 3 ⇒ tách packet theo Q3 mục 2)**.

## Bảng lớp

Áp `ADR-0068` Q1 (`INV-12`), `PROTOCOL_DA_PHIEN.md` §8.3 và `ADR-0069` Q3–Q5. Tổng cộng **10 lớp** trong bảng (**1 lớp đóng**, **9 lớp mở** — tách riêng **5 lớp mở hiệu lực trong phạm vi r2** gồm **2 P1 · 2 P2 · 1 P3** với **20 biểu hiện**, và **4 lớp P3 mang sang do thu hẹp E3 ngoài phạm vi r2** với **4 biểu hiện chờ ADR riêng / nợ nền**). Vì còn **2 P1 và 2 P2 mở**, kết luận là **`request_changes`**.

| `class_slug` | Mức | Số biểu hiện | Trạng thái | Finding · gốc lớp & tóm tắt hướng sửa |
|---|---|---:|---|---|
| `chot-url-ho-khac-biet-bo-phan-tich` | P1 | 5 | Mở mới (lần 1) | **S10** · Lỗ thật trong thiết kế §7.1b: chỉ kiểm `urlsplit(...).hostname == "api.anthropic.com"` để lọt `https://api.deepseek.com\@api.anthropic.com` (Python trả `api.anthropic.com`, Node.js `new URL` nối thẳng tới `api.deepseek.com`!), cùng `http://`, `//`, `:8443`, `:badport`, `user:pass@`, `\t/\r/\n`. Siết §7.1b kiểm `scheme == "https"`, `netloc.lower() in ("api.anthropic.com", "api.anthropic.com:443")`, cấm `\` và ký tự trắng/điều khiển (`<= 0x20`, `0x7f`). |
| `ca-khong-do-dau-ra-hop-dong` | P1 | 7 | Mở (`VÁ HỜ`, kế thừa #1770, lần 4) | **S02** · Khóa đủ §7.2 & §8 (A1–A7): nhánh `--agent claude` ở A1/A2 phải gọi lệnh KHÔNG tên `claude` (chạy được cả Linux/Windows, không lệ thuộc `bash`) để giết đột biến `ten == "claude"`; bổ sung ca làm `urlsplit` ném `ValueError` (`https://[::1`) và các ca S10; kiểm đủ đuôi shim Windows (`CLAUDE.EXE`/`.cmd`/`.bat`/`.ps1`); chứng minh không chạy probe trước khi chặn; khóa đủ vế con chạy/đột biến ở A4; sửa điều kiện đỏ L3 cho A6 (`os.environ.pop("ANTHROPIC_BASE_URL", None)` ở đầu `launcher_test.py`); chốt cách chạy/đột biến ngoài `DOT_BIEN` và đột biến vế âm cho A7. |
| `khai-adr-va-tham-quyen-tu-mau-thuan` | P2 | 3 | Mở (`VÁ HỜ`, lần 2) | **S04** · Sửa §10 dòng 140 nêu đúng căn cứ `ADR-0067` QĐ2 (không thuộc Mission có `plan_hash` đã duyệt / đổi phạm vi E3) và gắn mã E theo L7 (cả §9 dòng 130); bổ sung đủ cột cuối bảng `ADR-0067` và các cửa E2 còn hiệu lực vào §9; chốt đường bằng chứng `model_evidence` khả thi (`do_may` với telemetry `agy` đã xác minh, hoặc `khai_co_audit` có `nguoi_audit`, hoặc `human_audited`) cho cổng `ops/bien_nhan_v2.py` ở packet `sensitive`. |
| `huong-dan-goi-agent-khong-dong-bo` | P2 | 2 | Mở (`VÁ HỜ`, kế thừa #1770, lần 4) | **S06** · Đồng bộ §7.1c ↔ A3 (thống nhất ASCII `"khong doc duoc host"`, kiểm cả lối ra gỡ/sửa `ANTHROPIC_BASE_URL`, tách đột biến cho `api.anthropic.com`/cụm lỗi, định nghĩa thông báo cho URL sai scheme/cổng/userinfo/backslash ở S10) và §7.3 ↔ A7 (A7 kiểm đủ 5 ý của §7.3 theo L6(b), không chỉ 3 từ khoá + `"không đọc settings"`). |
| `mo-ta-nen-chua-chinh-xac` | P3 | 3 | Mở (`VÁ SINH LỖI MỚI`, lần 2) | **S09** · Sửa §0 dòng 22 `2 tệp` thành `3 tệp` cho khớp §5 (`Ba tệp`); thay `Đo 16:3xZ` (§3.3 dòng 46) bằng mốc giờ UTC thật đã đo (L5, không muộn hơn thời điểm ghi tệp `16:25:47Z`); sửa §11 dòng 154–156 ghi đúng xuất xứ `dot-bien-shell-do-vi-thieu-tep` (từ `#1770` L2 F08, không kế thừa theo Q3, 1 lần tại `#1771`). |
| `loi-phep-do-thanh-dat` | P3 | 1 | Mở (`CHƯA VÁ`, kế thừa #1770, lần 4) | **S01** · Chuyển ngoài phạm vi r2 sang ADR riêng về cách ly theo quyết định E3 chủ kho (`issuecomment-7846419670`); không tính là vá theo §8.3, giữ slug và hạ P3. |
| `chan-chuan-bi-codex-truoc-cach-ly` | P3 | 1 | Mở (`CHƯA VÁ`, lần 2) | **S03** · Chuyển ngoài phạm vi r2 theo quyết định E3 (`§6` giữ nguyên nền `lenh_run:2679,2691–2696`); riêng lượt `claude` bị chặn ở dòng 2685 không tới dòng 2692. Giữ slug và hạ P3 theo §8.3. |
| `bang-chung-kiem-trong` | P3 | 1 | Mở (`CHƯA VÁ`, kế thừa #1770, lần 4) | **S05** · Chuyển ngoài phạm vi r2 sang ADR riêng về cách ly theo quyết định E3 (`issuecomment-7846419670`); không tính là vá theo §8.3, giữ slug và hạ P3. |
| `dot-bien-shell-do-vi-thieu-tep` | P3 | 1 | Mở (`CHƯA VÁ`, lần 2) | **S07** · Ngoài phạm vi r2 (không tệp `.sh`, không thêm `DOT_BIEN_HOOK`); nợ thiếu bước `neutral` tại `cay-kho/.claude/dev/launcher_test.py:19158–19197` vẫn còn trên nền. Giữ slug và hạ P3 theo §8.3. |
| `tran-kich-thuoc-va-co-che-cat-khong-kha-thi` | — | 0 | Đóng (`ĐÃ VÁ THẬT`) | **S08** · Đã đóng: 3 tệp, ước 120–200 dòng thêm (≤ 6 tệp / 450 dòng `ADR-0053`), bỏ nhãn sai `M6` và bỏ cơ chế cắt tài liệu bất khả thi. |

## Findings

### S10 · `chot-url-ho-khac-biet-bo-phan-tich` · P1 (mới)

- **Vị trí trong đặc tả:** §7.1b (dòng 86–88), §8 A1–A2 (dòng 109–110).
- **Vấn đề:** Đặc tả §7.1b quy định điều kiện cho qua DUY NHẤT là `urllib.parse.urlsplit(...).hostname` (hạ chữ thường) bằng `api.anthropic.com`. Phép kiểm chỉ nhìn `.hostname` của RFC 3986 (`urlsplit`) có **5 biểu hiện lọt chốt thật**, trong đó biểu hiện 1 là **vượt chốt điều hướng sang hẳn host khác (`api.deepseek.com` hoặc máy cục bộ) trên chính runtime Node.js của Claude Code**:
  1. **Lệch bộ phân tích `\` + `@` giữa Python `urlsplit` và WHATWG `URL` của Node.js (lỗ vượt chốt trực tiếp sang host khác):** trên Python 3.13.18 (`urlsplit`), ký tự `\` không phải dấu phân cách đường dẫn nên phần trước `@` bị đọc thành `userinfo`, còn `.hostname` trả về **`api.anthropic.com`** ⇒ **chốt §7.1b cho qua và `run.json` ghi `provider: anthropic_claude`**. Ngược lại, trên Node.js v22.23.5 (WHATWG `new URL(...)`, bộ phân tích URL của `fetch`/undici/SDK TypeScript/Claude Code), `\` trong scheme đặc biệt `https:` được chuẩn hoá thành `/`, nên phần trước `\` trở thành **host thật được gọi**:
     - `ANTHROPIC_BASE_URL='https://api.deepseek.com\@api.anthropic.com'`:
       - Python 3.13.18 `urlsplit`: `scheme='https'`, `hostname='api.anthropic.com'`, `port=None`, `username='api.deepseek.com\\'` ⇒ **ĐẠT §7.1b (`anthropic_claude`)**.
       - Node.js v22.23.5 `new URL('/v1/messages', u)` ⇒ **`https://api.deepseek.com/v1/messages`** (`hostname='api.deepseek.com'`); kể cả nối chuỗi `u + '/v1/messages'` ⇒ **`https://api.deepseek.com/@api.anthropic.com/v1/messages`** (`hostname='api.deepseek.com'`).
     - `ANTHROPIC_BASE_URL='https://127.0.0.1:8080\@api.anthropic.com'` (hay `http://127.0.0.1:8080\@api.anthropic.com`):
       - Python 3.13.18 `urlsplit`: `hostname='api.anthropic.com'`, `port=None`, `username='127.0.0.1'`, `password='8080\\'` ⇒ **ĐẠT §7.1b**.
       - Node.js v22.23.5 `new URL('/v1/messages', u)` ⇒ **`https://127.0.0.1:8080/v1/messages`** (`hostname='127.0.0.1'`, `port='8080'`).
  2. **Chấp nhận `userinfo` (`@`) trong authority:** `https://user:pass@api.anthropic.com`, `https://api.deepseek.com:443@api.anthropic.com` đều cho `urlsplit(...).hostname == 'api.anthropic.com'` ⇒ lọt chốt (điểm này đã bị nêu từ lượt 1 ở `VERDICT_DAC_TA_1.md:72`, chưa được khoá ở r2).
  3. **Không kiểm `scheme == "https"`:** `http://api.anthropic.com` (HTTP không mã hoá — mở cửa chặn bắt/proxy trung gian), `//api.anthropic.com` (`scheme=''`, rỗng), `ftp://api.anthropic.com`, `custom+scheme://api.anthropic.com` đều trả `urlsplit(...).hostname == 'api.anthropic.com'` ⇒ lọt chốt (trong khi chính §3.3 đo được cloud dùng `scheme https`).
  4. **Không kiểm cổng (cổng lạ hoặc cổng hỏng không ném lỗi khi chỉ đọc `.hostname`):** `https://api.anthropic.com:8443`, `https://api.anthropic.com:8080`, `https://api.anthropic.com:0`, `https://api.anthropic.com:`, `https://api.anthropic.com:00443`, đặc biệt **`https://api.anthropic.com:badport`** và **`https://api.anthropic.com:99999`** đều cho `urlsplit(...).hostname == 'api.anthropic.com'` **mà không ném `ValueError`** (Python chỉ kiểm cổng khi truy cập thuộc tính `.port`; cũng đã đo và nêu ở lượt 1 `VERDICT_DAC_TA_1.md:72`).
  5. **Ký tự điều khiển ASCII (`\t`, `\r`, `\n`) bị `urlsplit` lặng lẽ gọt bỏ:** `https://api.anthropic.com\t`, `https://api.anthropic.com\n`, `https://api.deepseek.com\t@api.anthropic.com` đều trả `hostname='api.anthropic.com'` trên Python 3.13.18.
- **Bằng chứng tự đo (chạy cục bộ offline, Python 3.13.18 & Node.js v22.23.5):**
  - `PYTHONDONTWRITEBYTECODE=1 python3 -B` trên `urllib.parse.urlsplit`:
    - `'https://api.deepseek.com\\@api.anthropic.com'` ⇒ `scheme='https'`, `netloc='api.deepseek.com\\@api.anthropic.com'`, `hostname='api.anthropic.com'`, `port=None`, `username='api.deepseek.com\\'`.
    - `'https://127.0.0.1:8080\\@api.anthropic.com'` ⇒ `scheme='https'`, `hostname='api.anthropic.com'`, `port=None`, `username='127.0.0.1'`, `password='8080\\'`.
    - `'https://api.anthropic.com:badport'` ⇒ `hostname='api.anthropic.com'`; chỉ khi gọi `.port` mới ném `ValueError: Port could not be cast to integer value as 'badport'`.
    - `'http://api.anthropic.com'`, `'//api.anthropic.com'`, `'https://api.anthropic.com:8443'`, `'https://api.anthropic.com\t'` ⇒ đều `hostname='api.anthropic.com'`.
  - `node -e` (Node v22.23.5) trên `new URL('/v1/messages', base)`:
    - `'https://api.deepseek.com\\@api.anthropic.com'` ⇒ `https://api.deepseek.com/v1/messages` (`hostname='api.deepseek.com'`).
    - `'https://127.0.0.1:8080\\@api.anthropic.com'` ⇒ `https://127.0.0.1:8080/v1/messages` (`hostname='127.0.0.1'`, `port='8080'`).
- **Đề xuất sửa đặc tả:** Siết điều kiện hợp lệ ở §7.1b thành kiểm tra cấu trúc authority chặt:
  1. Từ chối ngay chuỗi thô có ký tự trắng/điều khiển (`any(ord(c) <= 0x20 or ord(c) == 0x7f for c in raw)`) hoặc dấu gạch ngược (`"\\" in raw`);
  2. Phân tích bằng `sp = urllib.parse.urlsplit(raw)` trong `try ... except ValueError:`;
  3. Đòi đồng thời `sp.scheme.lower() == "https"` VÀ `sp.netloc.lower() in ("api.anthropic.com", "api.anthropic.com:443")` (tự động đóng trọn cả 5 biểu hiện: cấm `userinfo`/`@`, cấm `\` trong authority, cấm `http://` và `//`, cấm cổng khác `443`, cấm `:badport`/`:99999`/`:0`/`:`/`:00443` và giữ nguyên mọi URL hợp lệ ở A2 gồm `https://api.anthropic.com`, `https://API.ANTHROPIC.COM/`, `https://api.anthropic.com:443`, `https://api.anthropic.com/v1`).
  4. Cập nhật A1 & A3 tương ứng (các ca từ chối + đột biến bỏ kiểm `scheme`, bỏ cấm `userinfo`/`\`, bỏ kiểm cổng, bỏ kiểm ký tự điều khiển).

### S02 · `ca-khong-do-dau-ra-hop-dong` · P1 (`VÁ HỜ`, kế thừa #1770 F04, lần xuất hiện thứ 4)

- **Vị trí trong đặc tả:** §7.1b, §7.1d, §7.2 (dòng 94–97), §8 A1–A7 (dòng 104–116).
- **Vấn đề:** Sau thu hẹp E3, §7.2 và bảng A1–A7 còn **7 biểu hiện hở** khiến cài đặt sai vẫn đạt hình thức, phép "đỏ khi" không chắc làm tiêu chí đỏ (vi phạm `soan-spec` L3), hoặc bỏ ngỏ đường chạy trên Windows (`ADR-0060` M3):
  1. **A1 và A2 đều dùng lệnh `claude` cho cả nhánh suy tên lẫn nhánh `--agent claude` (lặp nguyên vẹn biểu hiện S02.5 của lượt 1):** A1 ghi *"qua `main run`, lệnh `claude` (đồ giả) cả không khai lẫn `--agent claude`"* và A2 ghi *"cùng hai cách chọn `claude`"*. Nếu mã kiểm sai `if ten == "claude":` (tức `_ten_lenh_chuan(lenh[0]) == "claude"`) thay vì `if suy_ra == "claude":`, thì **cả A1 lẫn A2 vẫn xanh 100%** trong khi đường gọi qua vỏ shell `--agent claude -- bash -c 'cd "$0" && claude -p x' /w` (chính ví dụ trong `docs/GOI_AGENT_DA_NEN.md:485`) **lọt hoàn toàn qua chốt và ghi `provider: anthropic_claude` cho DeepSeek**! Đồng thời, phép "đỏ khi" `chỉ chốt nhánh suy tên (bỏ nhánh khai)` ở A1 sẽ **không làm A1 đỏ** nếu đột biến sửa thành `if ten == "claude":` (vi phạm L3).
  2. **A1 không có ca nào làm `urlsplit` ném `ValueError` dù §7.1b đòi bắt lỗi ấy:** cả 7 giá trị thử của A1 (`https://api.deepseek.com/anthropic`, `https://api.anthropic.com.evil.example`, `https://xapi.anthropic.com`, `https://evil.example/api.anthropic.com`, `api.anthropic.com`, `""`, `"  "`) đều đi qua `urllib.parse.urlsplit` mà **không ném ngoại lệ**. Một cài đặt quên bọc `try ... except ValueError:` vẫn đạt A1 100%, nhưng gặp `ANTHROPIC_BASE_URL="https://[::1"` hay `"https://[api.anthropic.com]"` sẽ sập `rc=1` kèm traceback thay vì `Chan(MA_THAM_SO, ...)` (`rc=2`). (Cần bổ sung luôn các vector + đột biến khoá S10.)
  3. **A1 và A2 bỏ sót đuôi shim Windows (`CLAUDE.EXE`, `claude.cmd`, `claude.bat`, `claude.ps1`) và tính chạy được của lệnh không-tên-`claude` trên Windows (`windows: required`, `ADR-0060` M3(a) & `packet_loop.py` K6):** §7.1 đòi áp cho *"tên lệnh chuẩn hoá là `claude`"* (`HAU_TO_SHIM = (".exe", ".cmd", ".bat", ".ps1")` + `casefold()` ở `launcher.py:209,215–220`). Nếu cài đặt viết `Path(lenh[0]).name == "claude"` thay vì dùng `suy_ra`, A1 trên Linux với tệp `claude` vẫn xanh nhưng `CLAUDE.EXE` / `claude.cmd` / `claude.bat` / `claude.ps1` trên Windows lọt chốt. Khi sửa biểu hiện 1 (dùng lệnh không tên `claude` cho `--agent claude`), đặc tả cần quy định dùng tệp giả đa nền (như `_bin_python_gia` / `.cmd` trên Windows, không dựa cứng vào `bash` trên Windows kẻo sinh ca `skipped` vi phạm `ADR-0060` M3(a) & K6), kèm ca kiểm vỏ shell (`bash`, `cmd.exe`, `pwsh.exe`) + `--agent claude` qua `_quyet_dinh_agent`.
  4. **A1 chưa chứng minh chốt chạy *"trước mọi probe"* (§7.1d):** trong `cay-kho/.claude/dev/launcher.py:1558–1569,1604–1605`, `chay_cac_probe` gọi `_probe_spawn([exe, "--version"])` — tức **thực thi tệp `claude`** trước `_phong`. A1 chỉ kiểm "con không chạy bằng tệp đánh dấu" mà không quy định tệp giả phải ghi dấu ở **MỌI lần gọi kể cả `--version`** (hoặc khẳng định `chay_cac_probe`/`_probe_trust_claude` 0 lần gọi), và không có đột biến dời chốt sang sau `chay_cac_probe` hay vào trong `chay_cac_probe` (nơi `--bo-qua-probe` có thể vượt qua).
  5. **A4 thiếu kiểm con chạy và đột biến thô:** A4 kiểm `--agent khong` với `claude` + host DeepSeek ⇒ `rc=0`, `run.json` ghi `local_process`, nhưng không kiểm con có thực sự chạy (khác A2); cột "đỏ khi" gộp thành một đột biến `chốt áp cho mọi agent` nên không phân biệt được lỗi chặn `khong` khi `lenh[0] == "claude"` (vd kiểm `ten == "claude"` bất kể `--agent khong`!) với lỗi chặn `codex`; và chưa kiểm các lệnh không-`claude` khác trong `_TRANSPORT_CONTRACTS` (`agy`, `llm` tại `launcher.py:158–159`) không bị ảnh hưởng.
  6. **A6 vi phạm L3 khi ghi `(bất biến; đo tay một lần, ghi vào biên nhận)` thay vì nêu điều kiện đỏ thật:** trên nền `177f70db`, `launcher.py` chưa đọc `ANTHROPIC_BASE_URL` nên A6 xanh sẵn một cách tầm thường. **Sau khi thêm chốt vào `_quyet_dinh_agent`, A6 KHÔNG còn là bất biến tự xanh**: tự đọc `cay-kho/.claude/dev/launcher_test.py:49,15357,15370–15373,15409–15429,15562`, các ca nền `r1499_phan_loai_agy_theo_argv0`, `r1335_ma_tran_agent_khai_bao`, `r1335_khop_hai_cua_15_to_hop` và `r1335_hanh_vi_codex_theo_agent_da_quyet` đều gọi `_quyet_dinh_agent`/`run` cho `claude` mà **không gỡ `ANTHROPIC_BASE_URL`**! Vì vậy A6 sẽ ĐỎ hàng loạt nếu đầu `launcher_test.py` không có `os.environ.pop("ANTHROPIC_BASE_URL", None)` (tương tự dòng 49 gỡ `CODEX_AUTH_JSON`). Đặc tả cần nêu rõ cơ chế gỡ ở đầu `launcher_test.py` (kèm xử lý cho từng ca `r1771_`) và ghi đúng điều kiện làm A6 đỏ theo L3 (bỏ dòng `pop` đầu tệp ⇒ các ca `r1335_*`/`r1499_*` đỏ khi `ANTHROPIC_BASE_URL` ngoài trỏ DeepSeek).
  7. **A7 lặp biểu hiện S02.7 (mâu thuẫn §7.2 / `DOT_BIEN` và thiếu đột biến vế âm):** §7.2 (dòng 94) và mở đầu §8 (dòng 104) đòi các ca `r1771_` có đột biến trong `DOT_BIEN`, nhưng tự đọc `cay-kho/.claude/dev/launcher_test.py:19125–19152`: **`DOT_BIEN` chỉ đột biến bản sao của `launcher.py`, không đột biến `docs/GOI_AGENT_DA_NEN.md`**! A7 không nêu rõ A7 chạy trong `launcher_test.py` (với `_bo_qua_neu_ban_sao_roi_thieu` theo `CLAUDE.md:80–81` và tự thử đột biến trên chuỗi/bản sao nội bộ) hay phép kiểm ngoài giàn; đồng thời cột "đỏ khi" chỉ có `xoá câu giới hạn`, thiếu đột biến làm vế âm đỏ (vd thêm câu `--agent deepseek` vào tệp ⇒ vế âm đỏ).
- **Bằng chứng:** `SPEC.md:82–116`; `cay-kho/.claude/dev/launcher.py:158–159,209,215–220,239–266,1558–1569,1600–1627`; `cay-kho/.claude/dev/launcher_test.py:43–49,87–98,15334–15435,15546–15565,19125–19152`; `cay-kho/docs/GOI_AGENT_DA_NEN.md:485`; `VERDICT_DAC_TA_1.md:70,74`.
- **Đề xuất sửa đặc tả:**
  - A1 & A2: tách rõ hai nhánh — (i) suy từ tên `claude` (kèm kiểm các đuôi shim `CLAUDE.EXE`, `claude.cmd`, `claude.bat`, `claude.ps1` qua `_quyet_dinh_agent` hoặc đồ giả đa nền), và (ii) khai `--agent claude` với một **lệnh KHÔNG mang tên `claude`** (tệp giả đa nền chạy được cả Linux/Windows cho `main run`, cộng ca vỏ shell `bash`/`cmd.exe`/`pwsh.exe` + `--agent claude` qua `_quyet_dinh_agent`); thêm đột biến `if ten == "claude":` (thay cho `suy_ra == "claude"`) để bắt chặt cả hai nhánh.
  - A1: thêm vector `https://[::1` (làm `urlsplit` ném `ValueError` ⇒ rc=2, kèm đột biến bỏ `except ValueError`) và bộ vector + đột biến khoá S10 (`https://api.deepseek.com\@api.anthropic.com`, `https://127.0.0.1:8080\@api.anthropic.com`, `http://api.anthropic.com`, `//api.anthropic.com`, `https://api.anthropic.com:8443`, `https://api.anthropic.com:badport`, `https://user:pass@api.anthropic.com`, `https://api.anthropic.com\t`).
  - A1: quy định tệp giả ghi tệp đánh dấu ở **mọi lần gọi kể cả `--version`** (hoặc vá/đếm `chay_cac_probe` = 0 lần) và thêm ca chứng minh `--bo-qua-probe` không vượt được chốt (đột biến dời chốt vào sau/trong `chay_cac_probe` ⇒ đỏ).
  - A4: kiểm con thực sự chạy cho `--agent khong` + `claude` + DeepSeek; tách đột biến `chặn cả --agent khong khi lenh[0]==claude` và `chặn cả codex`; kiểm thêm `agy`/`llm` không bị ảnh hưởng qua `_quyet_dinh_agent`.
  - A6: ghi rõ ở §7.2 việc thêm `os.environ.pop("ANTHROPIC_BASE_URL", None)` ở đầu `launcher_test.py` (cùng chỗ dòng 49), và ghi điều kiện đỏ L3 của A6 (gỡ dòng `pop` đó ⇒ `r1335_*`/`r1499_*` đỏ khi `ANTHROPIC_BASE_URL` ngoài trỏ DeepSeek; đo thêm với giá trị rỗng `""`).
  - A7: nêu rõ cách chạy/đột biến (không rơi vào `DOT_BIEN` của `launcher.py`: ví dụ hàm kiểm tài liệu trong `launcher_test.py` dùng `_bo_qua_neu_ban_sao_roi_thieu` tự kiểm trên văn bản đã nối dòng và tự đối chứng đột biến trên chuỗi sao chép, hoặc phép kiểm riêng kèm cả đột biến vế dương lẫn vế âm).

### S04 · `khai-adr-va-tham-quyen-tu-mau-thuan` · P2 (`VÁ HỜ`, lần xuất hiện thứ 2)

- **Vị trí trong đặc tả:** §9 `luat_dung` (dòng 122–134), §10 `pham_vi_e` (dòng 136–140), §12 `chua_do_duoc` (dòng 159–164).
- **Vấn đề:** Ba lỗi P1 nặng nhất của lượt 1 (mâu thuẫn `ADR-0055`, khai sai `E4` do A10, nhập nhằng công cụ với họ model `ADR-0050`) đã được vá đúng. Tuy nhiên vẫn còn **3 điểm lệch ADR/thẩm quyền và đường bằng chứng**:
  1. **§10 dòng 140 vẫn ghi sai căn cứ `ADR-0067` QĐ2 và thiếu mã E theo `soan-spec` L7 (chưa đóng trọn S04.4):** câu *"Đặc tả chờ chủ kho duyệt băm (`ADR-0067`: packet sensitive kế nhiệm một packet dừng vì E3; không tự đóng băng)"* không gắn mã E nào (`soan-spec` L7 dòng 140: *"Câu nào trong đặc tả nói tới việc hỏi, báo hay chờ chủ kho thì phải mang một mã E"*), và nêu sai điều kiện QĐ2 của `ADR-0067` (`0067:41–43,57–58`). QĐ2 không cấm tự đóng băng chỉ vì packet `sensitive` kế nhiệm packet dừng vì E3; căn cứ thật khiến #1771 không tự đóng băng được là: **(a) packet không thuộc một Mission có `plan_hash` đã duyệt** và **(b) đặc tả gắn với quyết định đổi phạm vi E3 của chủ kho**. Tương tự, §9 dòng 130–131 (*"merge do chủ kho (`uy_quyen_merge: false` trong lease)"*) cần nêu rõ mã **E2** theo bảng chuyển tiếp `ADR-0067` (`0067:215,229` — cổng đổi quyền tự merge chưa land).
  2. **§9 dòng 132 (E2) thiếu đủ trường của bảng `ADR-0067` và bỏ sót các cửa E2 đang có cổng ép:** dòng 132 chỉ yêu cầu *"mang đầu ra `launcher.py doctor` và lỗi của `agy`"*, thiếu cụm bắt buộc ở cột cuối hàng E2 của `ADR-0067` (`0067:27`: *"mức đã dùng, còn thiếu bao nhiêu, để làm gì"*); đồng thời §9 chưa liệt kê các cửa E2 còn bị cổng mã đòi trong bảng chuyển tiếp `ADR-0067` (`0067:219–230`: `cap_lease`, `merge` khi `uy_quyen_merge: false`, máy Windows offline/ca đỏ trong `write_set` ở K6, miễn `full_mutant_audit` ở K7 khi không chạy được).
  3. **§9 dòng 128–129 (*"Họ model đo từ model phục vụ ghi trong đầu ra của lượt"*) xung đột với hiện trạng đo được trên `launcher.py` và cổng `ops/bien_nhan_v2.py` cho packet `sensitive`:** tự kiểm mã nền:
     - `cay-kho/.claude/dev/launcher.py:2810` (`do_model = _la_codex(qd)`) chỉ đo model phục vụ cho **Codex**, không đo cho `agy`.
     - Chính `VERDICT_DAC_TA_1.md:12,213` (và lượt review này) đều ghi model phục vụ của `agy` là `KHONG_DO_DUOC` theo `ADR-0065`.
     - Đối chiếu `cay-kho/ops/bien_nhan_v2.py:193–196,767–793` và `ADR-0065` mục (iv): `google_antigravity` cố ý không nằm trong `HO_MODEL_MAC_DINH`, nên khi lập biên nhận `cross_approved` cho lượt **review mã** của packet `sensitive`, cổng bắt buộc có `model_evidence: do_may` (kèm `model_evidence_ref`) HOẶC `khai_co_audit` (kèm `nguoi_audit`/`audit_actor`) — nếu khai `khong_do_duoc` thì `bien_nhan_v2.py:786–787` **CHẶN NGAY** (*"khai `cross_approved` với mức bằng chứng reviewer `khong_do_duoc` — không đủ điều kiện cho cross_approved"*).
     - Do đó câu §9 dòng 128–129 giả định đầu ra của lượt `agy` có sẵn model phục vụ đo máy (`do_may`) mà chưa có phép đo chứng minh — nếu tới lúc review mã không trích được `model_evidence_ref` thật từ đầu ra `agy`, gói biên nhận sẽ kẹt ngay ở cổng `bien_nhan_v2.py`!
- **Bằng chứng:** `SPEC.md:122–140`; `cay-kho/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:27,41–43,57–58,215,219–230`; `cay-kho/.claude/skills/soan-spec/SKILL.md:137–148`; `cay-kho/.claude/dev/launcher.py:2810`; `cay-kho/ops/bien_nhan_v2.py:193–196,767–793`; `cay-kho/docs/adr/0065-model-effort-phuc-vu-tuy-chon.md:32–35`; `VERDICT_DAC_TA_1.md:12,116,213`.
- **Đề xuất sửa đặc tả:**
  - Sửa §10 dòng 140 ghi đúng căn cứ `ADR-0067` QĐ2 (*"không thuộc Mission có `plan_hash` đã duyệt, và gắn quyết định thu hẹp E3; chờ chủ kho duyệt băm [E2/E3]"*), và gắn mã E2 cho các bước còn phải qua chủ kho ở §9 (`cap_lease`, `uy_quyen_merge: false`, Windows offline/ca đỏ trong `write_set` K6, thiếu khả năng chạy `full_mutant_audit` K7).
  - Bổ sung vào dòng E2 (§9 dòng 132) đủ bộ trường cột cuối của `ADR-0067` (*"mức đã dùng, còn thiếu bao nhiêu, để làm gì"*, kèm đầu ra `doctor` và lỗi `agy`).
  - Làm rõ đường bằng chứng `model_family: gemini` của reviewer mã ở §9 (và ghi phần chưa đo ở §12): nếu `agy` có log/telemetry đo máy được trích làm `model_evidence_ref` thì nêu rõ trường/cách đọc (`do_may`); nếu `agy` chưa có đường `do_may` thì khai tường minh phương án hợp lệ qua `ops/bien_nhan_v2.py` (`khai_co_audit` có `nguoi_audit`, tự khai yếu hơn `do_may` theo `ADR-0050`, hoặc `human_audited` trên exact SHA).

### S06 · `huong-dan-goi-agent-khong-dong-bo` · P2 (`VÁ HỜ`, kế thừa #1770 F07, lần xuất hiện thứ 4)

- **Vị trí trong đặc tả:** §7.1c (dòng 89–90), §7.3 (dòng 98–100), §8 A3 & A7 (dòng 111, 115).
- **Vấn đề:** Bốn chỗ về `deepseek`/`cach_ly.sh` của lượt 1 mất đối tượng sau thu hẹp E3 (đã kiểm `launcher.py:248,254–255,6325` và `docs/GOI_AGENT_DA_NEN.md:475,488` khớp 3 giá trị `claude`, `codex`, `khong`). Tuy nhiên chính phạm vi hẹp của r2 lại có **2 chỗ lệch đồng bộ giữa mục tiêu và nghiệm thu/thông báo**:
  1. **§7.1c lệch với A3 và chưa bao phủ thông báo lỗi cấu trúc URL (S10):**
     - §7.1c dòng 89 viết `"không đọc được host"` (tiếng Việt có dấu), trong khi A3 dòng 111 khớp cụm `"khong doc duoc host"` (ASCII không dấu — trùng quy ước thông báo `Chan` của `launcher.py:248,254`). Nếu executor viết đúng chữ §7.1c thì A3 đỏ (hoặc ngược lại).
     - §7.1c đòi nêu *"hai lối ra: gỡ/sửa biến, hoặc khai `--agent khong`"*, nhưng A3 chỉ kiểm host đo được (hoặc `"khong doc duoc host"`), `api.anthropic.com` và `--agent khong` — **không kiểm tên biến `ANTHROPIC_BASE_URL` hay lối ra thứ nhất (gỡ/sửa biến)**, và cột "đỏ khi" thiếu đột biến bỏ `api.anthropic.com` cùng đột biến hỏng nhánh `"khong doc duoc host"`. Đồng thời A3 phải kiểm tách bạch: URL có host khác ⇒ phải in đúng host đo được; URL không host (`""`, `"  "`, `api.anthropic.com`, `https://[::1`) ⇒ phải in `"khong doc duoc host"`.
     - Khi khoá S10 (§7.1b chặn `https://api.deepseek.com\@api.anthropic.com`, `http://api.anthropic.com`, `https://api.anthropic.com:8443`, `https://user:pass@api.anthropic.com`), `urlsplit.hostname` vẫn là `api.anthropic.com` — §7.1c phải quy định thông báo nêu đúng lý do cấu trúc (`scheme khong phai https` / `cong khong hop le` / `URL co userinfo hoac ky tu cam` / `khong doc duoc host`) để không bao giờ in câu vô nghĩa *"host `api.anthropic.com` khác `api.anthropic.com`"*.
  2. **§7.3 lệch với A7 (độ phủ nội dung tài liệu theo `soan-spec` L6(b)):** §7.3 dòng 98–100 yêu cầu đoạn bổ sung trong mục `--agent` của `docs/GOI_AGENT_DA_NEN.md` có đủ **5 ý**: (i) điều kiện chặn cho lượt `claude`, (ii) host/URL đòi hỏi (`api.anthropic.com`), (iii) lối ra `--agent khong`, (iv) môi trường cloud đặt sẵn host hợp lệ, và (v) giới hạn chỉ đọc biến tiến trình — không đọc settings hay biến định tuyến khác. Nhưng A7 dòng 115 chỉ kiểm 3 từ khoá (`ANTHROPIC_BASE_URL`, `api.anthropic.com`, `--agent khong`) và cụm *"không đọc settings"*, bỏ sót hẳn (i) điều kiện chặn (`claude`/mã 2), (iv) môi trường cloud đặt sẵn host hợp lệ, và vế *"biến định tuyến khác"* của (v).
- **Bằng chứng:** `SPEC.md:89–90,98–100,111,115`; `cay-kho/.claude/dev/launcher.py:248,254–255,6325`; `cay-kho/docs/GOI_AGENT_DA_NEN.md:473–492`; `cay-kho/.claude/skills/soan-spec/SKILL.md:84–106`.
- **Đề xuất sửa đặc tả:**
  - Thống nhất §7.1c dùng chuỗi ASCII không dấu `"khong doc duoc host"` khớp A3 và `launcher.py:248,254`; quy định rõ thông báo cho ca sai cấu trúc URL ở S10; yêu cầu A3 kiểm đủ `ANTHROPIC_BASE_URL`, lối ra gỡ/sửa biến, `api.anthropic.com`, `--agent khong`, tách riêng nhóm có host vs không host, kèm đột biến riêng cho từng thành phần.
  - Sửa A7 kiểm đủ cả 5 mệnh đề hoàn chỉnh của §7.3 trên văn bản đã nối dòng từng đoạn trong mục `### --agent` (theo `soan-spec` L6(b)), kể cả câu về môi trường cloud và câu về các biến định tuyến khác.

### S09 · `mo-ta-nen-chua-chinh-xac` · P3 (`VÁ SINH LỖI MỚI`, lần xuất hiện thứ 2)

- **Vị trí trong đặc tả:** §0 (dòng 22), §3.3 (dòng 46), §5 (dòng 59–65), §11 (dòng 154–157).
- **Vấn đề:** Đã sửa chuẩn §3.1 (phân biệt `provider: anthropic_claude` trong `run.json` với suy diễn họ model mặc định ở `ops/bien_nhan_v2.py`) và bỏ A7 cũ; tuy nhiên r2 **tự sinh 3 điểm mô tả sai/mờ mới**:
  1. **Mâu thuẫn số tệp giữa §0 và §5:** bảng §0 dòng 22 (cột r2, căn cứ S08) ghi **`2 tệp, ước 120–200`**, trong khi §5 dòng 59–65 liệt kê **3 tệp** (`.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`, `docs/GOI_AGENT_DA_NEN.md` — *"Ba tệp"*).
  2. **Mốc giờ đo ở §3.3 vi phạm `soan-spec` L5 và mâu thuẫn mốc UTC tạo tệp:** dòng 12 khai *"Mọi giờ là UTC ngày 18-12-2026"*, tệp `SPEC.md` được tạo lúc **`16:25:47Z`**, nhưng §3.3 dòng 46 lại ghi **`Đo 16:3xZ`** — vừa làm mờ chữ số phút bằng `x` (trái L5 đòi giờ đo cụ thể), vừa ở tương lai so với chính thời điểm ghi tệp `SPEC.md`!
  3. **Mô tả xuất xứ lớp ở §11 dòng 154–156 chưa chuẩn xác:** viết `Lớp mới của lượt 1 (mỗi lớp một lần): ... dot-bien-shell-do-vi-thieu-tep`. Lớp này có nguồn từ `#1770` L2 F08 (1 lần ở `#1770` nên không kế thừa thành 2 theo `ADR-0069` Q3; số lần đếm tại `#1771` đúng là 1, nhưng không phải "lớp mới của lượt 1").
- **Bằng chứng:** `SPEC.md:12,22,46,59–65,154–157`; `SPEC_R1.md:181–182`; `VERDICT_DAC_TA_1.md:33,147`; `ls -la --full-time SPEC.md` ⇒ `2026-12-18 16:25:47.608746973 +0000`.
- **Đề xuất sửa đặc tả:** Đổi `2 tệp` ở §0 dòng 22 thành `3 tệp`; thay `Đo 16:3xZ` ở §3.3 dòng 46 bằng mốc giờ UTC thật (dạng `HH:MMZ`) hoặc ghi rõ `KHONG_DO_DUOC` cho mốc phút nếu không còn log giờ; tách `dot-bien-shell-do-vi-thieu-tep` ở §11 thành *"lớp 1 lần từ #1770 L2 (không kế thừa theo Q3, 1 lần tại #1771)"*.

### Các finding mang sang mức P3 do thu hẹp E3 ngoài phạm vi r2 (`S01`, `S03`, `S05`, `S07` — `CHƯA VÁ`)

Theo `PROTOCOL_DA_PHIEN.md` §8.3 (*"chuyển biểu hiện ra ngoài scope không được tính là vá; ghi phần `chua_do_duoc`/successor và authority riêng; giữ slug trong lịch sử"*) và `ADR-0069` Q5 mục 1, bốn finding sau được giữ nguyên `id` và `class_slug`, hạ mức xuống **`P3`** (không chặn `approve` của đặc tả r2/r3 khi các P1–P2 trên đã đóng):

- **`S01` · `loi-phep-do-thanh-dat` · P3 (`CHƯA VÁ`, kế thừa #1770, lần 4):** toàn bộ `cach_ly.sh kiem-trong` và `--agent deepseek` đã bỏ khỏi r2 theo quyết định E3 chủ kho (`issuecomment-7846419670`); chuyển sang ADR riêng về cách ly (`SPEC.md` §0, §6).
- **`S03` · `chan-chuan-bi-codex-truoc-cach-ly` · P3 (`CHƯA VÁ`, lần 2):** `--agent deepseek` và `_probe_cach_ly` đã bỏ; hành vi nền `launcher.py:2679,2691–2696` được §6 khai rõ là giữ nguyên ngoài phạm vi r2 (và không chạm lượt `claude` bị chặn ở dòng 2685); chuyển sang ADR riêng nếu sau này mở lại DeepSeek qua launcher.
- **`S05` · `bang-chung-kiem-trong` · P3 (`CHƯA VÁ`, kế thừa #1770, lần 4):** `_probe_cach_ly` và A11 đã bỏ khỏi r2 theo quyết định E3; chuyển sang ADR riêng về cách ly (`SPEC.md` §0, §6).
- **`S07` · `dot-bien-shell-do-vi-thieu-tep` · P3 (`CHƯA VÁ`, lần 2):** r2 không thêm tệp `.sh` hay mục `DOT_BIEN_HOOK`; nợ thật ở `cay-kho/.claude/dev/launcher_test.py:19158–19197` (nhánh `DOT_BIEN_HOOK` thiếu bước kiểm `neutral`) vẫn tồn tại trên nền và thuộc phạm vi packet kế nhiệm chạm `DOT_BIEN_HOOK`.

## Đã kiểm và sạch

- **Preflight & toàn vẹn đầu vào:** `sha256sum SPEC.md` khớp `db6826a838b8f8fd614b7a11cc92f054a0dd4cade6848466fa43525d8fd676e4`; `SPEC_R1.md` khớp `de37ac72dd8bce10a3b86198faf416f98cd68deddad59feeec94ba5bc2632365`; `cay-kho/` HEAD, `origin/master` khớp `177f70dbe5e2b56fcf2b66e26e847d88a65403b8` (`is-shallow-repository: false`), tree `4f600f74eb559bacb1dbbb724c7d15dd83e99f41`.
- **Dòng khai ADR đầu tệp:**
  - `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: đúng regex, đúng 1 dòng, đạt cả 3 phép đo git (`cat-file <L>` rc=0, `cat-file <L>^1` rc=128, `rev-list --first-parent origin/master` rc=0).
  - `tran_dung_som: ADR-0069`: đúng mẫu Q1 của `ADR-0069`.
  - `windows: required`: khớp `ADR-0060` M3 bước 2.
  - Không khai `dieu_kien_merge`: hợp lệ theo `ADR-0062` N1 (`ADR-0060` là mặc định).
  - Không khai `ADR-0055`/`ADR-0052`: nhất quán với §9 dòng 125–126 (chấp nhận trần fail-closed mặc định = 2 trên trục lời gọi Codex theo `ADR-0055` và `ADR-0069` Q2).
- **Phân loại `review_class` (§4):** gọi `ops.lease_publish._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py', 'docs/GOI_AGENT_DA_NEN.md'])` ⇒ `sensitive`, khớp §4.
- **Khả thi kích thước (§5, S08 đóng):** 3 tệp, ước 120–200 dòng thêm (kể cả sau khi vá S10/S02 dự kiến ~160–240 dòng), nằm thoải mái dưới trần `ADR-0053` (6 tệp / 450 dòng thêm); không cần `nang_tran`.
- **Độ chính xác kỹ thuật của §3.1, §3.2 và vế quét kho của §3.3 đối chiếu với `cay-kho/`:**
  - `_quyet_dinh_agent` (`launcher.py:239–266`) đúng là suy `claude` (kể cả qua `_ten_lenh_chuan` cắt 1 đuôi `.exe/.cmd/.bat/.ps1` + `casefold`) hoặc `--agent claude` ⇒ `provider: anthropic_claude`, `execution_surface: claude_code`, `transport: machine/local` mà không đọc `ANTHROPIC_BASE_URL`; `--agent khong` với lệnh `claude` cho `local_process`/`subprocess`/`machine` (`launcher.py:258–261`, khớp §6 và A4).
  - `_dinh_danh_van_chuyen` (`launcher.py:336–341`) gọi `_quyet_dinh_agent(lenh, agent)` ở dòng 339 (giữ nguyên chữ ký mặc định `env=None` sẽ không làm vỡ neo đột biến `r1335_T1_tach_hai_nguon` tại `launcher_test.py:16453`); `chay_cac_probe` (`launcher.py:1600–1603`) gọi `_quyet_dinh_agent(lenh)` khi `qd is None`.
  - `lenh_run` (`launcher.py:2677–2862`) gọi `_quyet_dinh_agent(a.lenh, agent)` tại dòng 2685 (trước `chay_cac_chot`, `_dinh_danh_van_chuyen`, `chuan_bi_xac_thuc`, `chay_cac_probe`, `_cap_id`, `_phong`); và với lượt `claude` (`do_model = _la_codex(qd)` là `False` tại dòng 2810) không truyền `env=` riêng vào `_phong` (dòng 2860), nên tiến trình con thừa kế `os.environ` của launcher (trừ `CODEX_AUTH_JSON` đã `pop` ở dòng 2679).
  - Quét kho trên `177f70db`: 0 dòng `ANTHROPIC_BASE_URL` trong `.github/workflows/` và `.claude/settings.json` (khớp §3.3 dòng 50). Chỗ duy nhất đọc `ANTHROPIC_BASE_URL` trong `launcher.py` là dòng 4909 (`_do_anthropic_api` của lệnh `doctor --kiem-song`, ngoài đường `run`).
  - Các thông báo/tài liệu nền liên quan `--agent` (`launcher.py:248,254–255,6325`, `docs/GOI_AGENT_DA_NEN.md:475,488`) đều giữ đúng 3 giá trị `claude`, `codex`, `khong`, nhất quán với việc bỏ `--agent deepseek`; `grep -in deepseek docs/GOI_AGENT_DA_NEN.md` trả 0 dòng.
- **Kiểm tra nền:** `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` ⇒ `rc=0` (`12 tệp, 0 chỗ chép doctrine`); `ruff check --select F --no-cache .claude/dev/launcher.py .claude/dev/launcher_test.py` đo nền 0 lỗi ở `launcher.py`, 5 lỗi F841 có sẵn ở `launcher_test.py` (không lỗi mới).
- **Khối `ngoai_pham_vi` (§6) và `Không chạm E4`/`E5` (§10):** nhất quán với quyết định thu hẹp E3; bỏ A10 nên không còn cuộc gọi mạng/API hay thao tác hạ tầng ngoài kho (`Không chạm E4` đúng); chốt mới chỉ thu hẹp điều kiện ghi `anthropic_claude`, không nới danh sách cho phép nào (`Không chạm E5` đúng). Giới hạn chỉ đọc biến tiến trình `ANTHROPIC_BASE_URL` (không đọc settings, biến Bedrock/Vertex hay chuỗi vỏ shell) được khai rõ ở §6, §7.3, §12 và không làm mục tiêu vô nghĩa.

## Không đo được

- **Phép đo runtime thực của `claude 2.1.352` ở §3.3** (môi trường cloud đặt sẵn `ANTHROPIC_BASE_URL`, `http://127.0.0.1:9` gây rc=124, cờ `--settings` không điều hướng API): phiên review đặc tả offline không gọi mạng/API và không chạy `claude -p`. Tương tự, ảnh hưởng của khoá `env` trong `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json` và managed settings chưa đo (đã khai ở §12).
- **Phân tích URL của `libcurl` ở runtime:** không thực hiện gọi mạng; đối chứng lệch bộ phân tích URL ở S10 được đo trực tiếp bằng **Python 3.13.18 (`urllib.parse.urlsplit`)** và **Node.js v22.23.5 (`new URL`)** (runtime WHATWG của Claude Code / undici / Anthropic SDK).
- **Hành vi thật trên Windows (`ADR-0060` M3):** chưa có mã và không có máy Windows trong phiên review đặc tả này; nhận định về `HAU_TO_SHIM`, `os.environ` không phân biệt hoa thường trên Windows, tính đa nền của tệp giả không phụ thuộc `bash` và K6 dựa trên đọc mã nguồn nền.
- **Lượt chạy trọn bộ `launcher_test.py`, `launcher_test.py --dot-bien`, `ci_dang_ky_test.py`, `full_mutant_audit`:** đây là review đặc tả (chưa có diff mã).
- **Khả năng xuất telemetry model phục vụ (`do_may`) của CLI `agy`:** không gọi `agy` trong phiên review offline; nhận định ở S04.3 dựa trên `launcher.py:2810`, `ops/bien_nhan_v2.py:193–196,767–793` và `VERDICT_DAC_TA_1.md:12,213`.
- **Trạng thái GitHub thực tế (comment E3 `7846419670`, mục sổ `7846431399` trên #1771, lease trên remote):** phiên review offline không truy vấn GitHub API.
- **Model/effort phục vụ từng request của chính phiên reviewer:** `KHONG_DO_DUOC` theo `ADR-0065` (chỉ khai báo cấu hình phiên).

## Kết luận

**`VERDICT: request_changes`** — đặc tả `PROVIDER-DEEPSEEK-NHAN-DIEN` r2 (`sha256: db6826a838b8f8fd614b7a11cc92f054a0dd4cade6848466fa43525d8fd676e4`) **chưa đủ điều kiện đóng băng**: còn **2 lớp P1** (`S10` mở mới, `S02` `VÁ HỜ`) và **2 lớp P2** (`S04` `VÁ HỜ`, `S06` `VÁ HỜ`) mở trong phạm vi r2, cùng 1 lớp P3 mới sinh lỗi mô tả (`S09`) và 4 lớp P3 mang sang từ thu hẹp E3 (`S01`, `S03`, `S05`, `S07`).

Bốn việc bắt buộc trước khi sang revision 3 (`dac_ta-3`):
1. **Ghi mục sổ `xet_lai_cach_lam` theo `ADR-0069` Q4 & Q6** neo `(loai=dac_ta, luot=2)` cho **4 lớp kế thừa đã chạm lần xuất hiện thứ 4** (`ca-khong-do-dau-ra-hop-dong`, `huong-dan-goi-agent-khong-dong-bo`, `loi-phep-do-thanh-dat`, `bang-chung-kiem-trong`). Revision 3 cần đóng trọn 0 P0–P2 để `approve` ngay ở lượt 3 (tránh đụng trần 3 revision và dừng cứng lần 5).
2. **Đóng hai lỗi P1:** siết §7.1b theo **S10** (`scheme == "https"`, `netloc.lower() in ("api.anthropic.com", "api.anthropic.com:443")`, cấm `\` và ký tự trắng/điều khiển); và khóa đủ A1–A7 theo **S02** (nhánh `--agent claude` dùng lệnh không tên `claude` đa nền, đủ ca `urlsplit` `ValueError` + S10 + đuôi shim Windows, chứng minh không chạy probe trước khi chặn, sửa L3 của A6 & cách chạy/đột biến của A7).
3. **Đóng hai lỗi P2:** sửa căn cứ `ADR-0067` QĐ2 + mã E + đường bằng chứng `model_evidence` của `agy` cho cổng `ops/bien_nhan_v2.py` ở **S04**; đồng bộ §7.1c ↔ A3 (ASCII `"khong doc duoc host"`, lối ra gỡ/sửa biến, thông báo lỗi cấu trúc URL) và §7.3 ↔ A7 (đủ 5 ý) ở **S06**.
4. **Sửa lỗi P3 `S09`:** đổi `2 tệp` thành `3 tệp` ở §0, sửa mốc giờ đo `16:3xZ` ở §3.3 theo L5, và ghi đúng xuất xứ `dot-bien-shell-do-vi-thieu-tep` ở §11.

## Phụ lục · `ADR-0069` Q5 (`verdict_lop.v1`)

<details>
<summary>Bản ghi `dac_ta-2.json` cho `ops/specs/PROVIDER-DEEPSEEK-NHAN-DIEN/review/verdict_lop/dac_ta-2.json` (tự kiểm bằng `packet_loop.py kiem-verdict` với `--truoc dac_ta-1.json`)</summary>

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-NHAN-DIEN",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "db6826a838b8f8fd614b7a11cc92f054a0dd4cade6848466fa43525d8fd676e4",
  "luc": "2026-12-18T16:40:57Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "runs/28fa11ba · out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "S01", "class_slug": "loi-phep-do-thanh-dat", "muc": "P3"},
    {"id": "S02", "class_slug": "ca-khong-do-dau-ra-hop-dong", "muc": "P1"},
    {"id": "S03", "class_slug": "chan-chuan-bi-codex-truoc-cach-ly", "muc": "P3"},
    {"id": "S04", "class_slug": "khai-adr-va-tham-quyen-tu-mau-thuan", "muc": "P2"},
    {"id": "S05", "class_slug": "bang-chung-kiem-trong", "muc": "P3"},
    {"id": "S06", "class_slug": "huong-dan-goi-agent-khong-dong-bo", "muc": "P2"},
    {"id": "S07", "class_slug": "dot-bien-shell-do-vi-thieu-tep", "muc": "P3"},
    {"id": "S09", "class_slug": "mo-ta-nen-chua-chinh-xac", "muc": "P3"},
    {"id": "S10", "class_slug": "chot-url-ho-khac-biet-bo-phan-tich", "muc": "P1"}
  ],
  "bang_lop": [
    {"class_slug": "loi-phep-do-thanh-dat", "finding_ids": ["S01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "ca-khong-do-dau-ra-hop-dong", "finding_ids": ["S02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "chan-chuan-bi-codex-truoc-cach-ly", "finding_ids": ["S03"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "khai-adr-va-tham-quyen-tu-mau-thuan", "finding_ids": ["S04"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "bang-chung-kiem-trong", "finding_ids": ["S05"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "huong-dan-goi-agent-khong-dong-bo", "finding_ids": ["S06"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "dot-bien-shell-do-vi-thieu-tep", "finding_ids": ["S07"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "tran-kich-thuoc-va-co-che-cat-khong-kha-thi", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "mo-ta-nen-chua-chinh-xac", "finding_ids": ["S09"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "chot-url-ho-khac-biet-bo-phan-tich", "finding_ids": ["S10"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"}
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S01",
      "class_slug": "loi-phep-do-thanh-dat",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Thu hẹp E3 chủ kho (issuecomment-7846419670) bỏ hẳn --agent deepseek, cach_ly.sh kiem-trong và A10/A13 (SPEC.md §0, §6), chuyển sang ADR riêng về cách ly; theo PROTOCOL §8.3 chuyển ngoài scope không tính là vá, giữ slug và hạ P3."
    },
    {
      "finding_id_truoc": "S02",
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "nhan": "VÁ HỜ",
      "bang_chung": "r2 vẫn còn 7 biểu hiện trong §7.2 và A1-A7: A1/A2 dùng lệnh claude cho cả --agent claude (ten=='claude' lọt, lặp S02.5); A1 thiếu ca làm urlsplit ném ValueError và các ca S10; thiếu đuôi shim Windows và tính chạy được trên Windows; A1 chưa chứng minh không chạy _probe_spawn; A4 thiếu kiểm con chạy và tách đột biến; A6 thiếu điều kiện đỏ L3 dù r1335_*/r1499_* sẽ đỏ nếu không pop ANTHROPIC_BASE_URL; A7 lệch cơ chế DOT_BIEN (chỉ đột biến launcher.py) và thiếu đột biến vế âm."
    },
    {
      "finding_id_truoc": "S03",
      "class_slug": "chan-chuan-bi-codex-truoc-cach-ly",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Thu hẹp E3 bỏ --agent deepseek và _probe_cach_ly; SPEC.md §6 giữ nguyên hành vi nền launcher.py:2679,2691-2696 (riêng lượt claude bị chặn ở dòng 2685 không tới dòng 2692); theo PROTOCOL §8.3 giữ slug và hạ P3 chờ ADR DeepSeek riêng."
    },
    {
      "finding_id_truoc": "S04",
      "class_slug": "khai-adr-va-tham-quyen-tu-mau-thuan",
      "nhan": "VÁ HỜ",
      "bang_chung": "Đã vá 3 lỗi P1 (ADR-0055 fail-closed, Không chạm E4 sau khi bỏ A10, tách model_family: gemini theo ADR-0050), nhưng còn 3 điểm: §10 dòng 140 sai căn cứ ADR-0067 QĐ2 và thiếu mã E theo L7 (cả §9 dòng 130); §9 dòng 132 thiếu đủ cột cuối E2 và các cửa E2 bảng chuyển tiếp; §9 dòng 128-129 giả định đầu ra agy có model đo máy trái launcher.py:2810 và lượt 1 KHONG_DO_DUOC trong khi ops/bien_nhan_v2.py:767-793 chặn cross_approved với khong_do_duoc."
    },
    {
      "finding_id_truoc": "S05",
      "class_slug": "bang-chung-kiem-trong",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Thu hẹp E3 bỏ _probe_cach_ly, cach_ly.sh và A11 (SPEC.md §0, §6), chuyển sang ADR riêng về cách ly; theo PROTOCOL §8.3 không tính là vá, giữ slug và hạ P3."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "huong-dan-goi-agent-khong-dong-bo",
      "nhan": "VÁ HỜ",
      "bang_chung": "Bốn mục về deepseek/cach_ly.sh mất đối tượng (launcher.py:248,254-255,6325 và GOI_AGENT_DA_NEN.md:475,488 khớp 3 giá trị), nhưng phạm vi r2 vẫn có 2 chỗ lệch: §7.1c (có dấu 'không đọc được host', 2 lối ra) lệch A3 (không dấu 'khong doc duoc host', bỏ sót lối ra gỡ/sửa biến và thông báo lỗi cấu trúc URL S10); §7.3 đòi 5 ý nhưng A7 chỉ kiểm 3 từ khoá và 'không đọc settings'."
    },
    {
      "finding_id_truoc": "S07",
      "class_slug": "dot-bien-shell-do-vi-thieu-tep",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Thu hẹp E3 bỏ tệp .sh nên r2 không thêm mục DOT_BIEN_HOOK; tự kiểm cay-kho/.claude/dev/launcher_test.py:19158-19197 xác nhận nhánh DOT_BIEN_HOOK vẫn thiếu bước kiểm neutral. Theo PROTOCOL §8.3 giữ slug và hạ P3."
    },
    {
      "finding_id_truoc": "S08",
      "class_slug": "tran-kich-thuoc-va-co-che-cat-khong-kha-thi",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "SPEC.md §5 thu gọn còn 3 tệp (.claude/dev/launcher.py, .claude/dev/launcher_test.py, docs/GOI_AGENT_DA_NEN.md), ước 120-200 dòng thêm (nằm gọn trong trần ADR-0053 6 tệp / 450 dòng thêm kể cả sau khi vá S10/S02), bỏ nhãn sai M6 và bỏ cơ chế cắt tài liệu bất khả thi."
    },
    {
      "finding_id_truoc": "S09",
      "class_slug": "mo-ta-nen-chua-chinh-xac",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Đã sửa chuẩn §3.1 và bỏ A7 cũ, nhưng r2 sinh 3 điểm mô tả sai mới: §0 dòng 22 ghi '2 tệp' mâu thuẫn §5 dòng 59-65 ('Ba tệp'); §3.3 dòng 46 ghi mốc đo mờ 'Đo 16:3xZ' trái L5 và muộn hơn mtime tệp SPEC.md (16:25:47Z); §11 dòng 154-156 gọi dot-bien-shell-do-vi-thieu-tep là 'lớp mới của lượt 1' dù nguồn từ #1770 L2 F08."
    }
  ]
}
```

</details>
