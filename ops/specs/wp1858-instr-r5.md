tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# Đặc tả packet · Generator sinh instruction r5 dùng chung ChatGPT và Claude, kèm sổ tay

Trạng thái: dự thảo r4. Review lượt 2 và lượt 3 (Antigravity gemini-helium-high, 23/12/2026) đều APPROVE; r3 vá ba P2 và các P3 lượt 2, r4 vá nhóm P3 lượt 3; không đổi mẫu instruction r5.2. Chưa đóng băng, chưa cấp quyền thi công.
Bảng đối chiếu ba lượt review ở mục cuối.

## packet_id · packet_issue
- `packet_id`: `wpNNNN-instr-r5` — NNNN là số Issue packet, mở sau khi chủ kho duyệt băm đặc tả.
- `packet_issue`: RỖNG VÌ chưa có băm được duyệt.

## nguon_cap_viec
RỖNG trong kho VÌ quyết định nằm ở hồ sơ dự án ngoài kho (`tra-luat/instr-toi-uu/04-review.md`); khi mở Issue packet, chép nguyên văn hai quyết định dưới đây vào thân Issue và lấy Issue làm nguồn:
- 13/12/2026 16:53Z: chủ kho duyệt instruction r5 (sha256 `0afaa7334edbefd5f5589813d7a1c558da952c728b85988706e46755a8a0e569`) và sổ tay so-tay-r2 (sha256 `4103c23003b575d973520c38b199eab1539888450b6df2b21a8249891790f042`); yêu cầu instruction dưới 8.000 ký tự, dùng được cả ChatGPT và Claude; mô-đun pháp lý vào generator thành gói riêng có review.
- 23/12/2026 15:37Z: "Soạn đặc tả". 15:46Z: chọn chuyển khối quy tắc công cụ tra-luat vào sổ tay; instruction giữ một dòng luôn bật buộc đọc SKILL.md trước khi nạp, ghi. 15:55Z: Codex hết hạn mức, chuyển review sang Antigravity helium.

## hinh_dang_ke_thua
`khong_ap_dung` — không phải packet khắc phục.

## review_class
`sensitive` — các đường dẫn mã trong write_set nằm ngoài `_BANG_LOP` của `ops/lease_publish.py` nên lớp tính được là `sensitive` (đo 23/12/2026 15:40Z trên master `57c9873c`). Khai `sensitive` để khớp.

## Base
`57c9873c3ef7466abc32d0e78d7b0e33300e673f` (master, đo 23/12/2026 15:40Z). Đo lại trước khi cấp lease (L5).

## write_set
1. `scripts/gen_instructions.py`
2. `scripts/tl_core/cli.py`
3. `scripts/tl_core/ops_misc.py`
4. `templates/instruction_r5.md` (mới)
5. `templates/so_tay_r5.md` (mới)
6. `scripts/test_fragments/wpNNNN_instr_r5.py` (mới)
7. `VERSION`
8. `scripts/tl.py` (chỉ hằng `VERSION`)
9. `SKILL.md` (chỉ dòng tiêu đề phiên bản)
10. `CHANGELOG.md`
11. `changelog.d/wp-NNNN.md` (mới)
12. `RELEASE_MANIFEST.json`
13. `references/golden/parser_surface.json` (băm parser `instructions` đổi vì M5 thêm cờ)

Closure: sửa `SKILL.md` kéo `references/GOTCHAS.md` vào closure và bắt chạy check r219 (`docs/PROTOCOL_DA_PHIEN.md` §5). Packet KHÔNG sửa `GOTCHAS.md`; r219 phải xanh. r219 đỏ thì dừng, ra revision mở rộng write_set, không tự sửa.

Giao với packet đang mở: CHƯA ĐO (xem `chua_do_duoc`). Các tệp 7–10, 12, 13 là tệp bump chung, gần như chắc chắn giao; xếp thứ tự land với packet đang giữ chúng.

## nang_tran
Khối theo mục *Vượt trần MỚI vẫn phải khai `nang_tran`* của `ADR-0053`; không chép ngưỡng ở đây.
- `ai_nang`: chủ kho, theo thẩm quyền §2 của protocol; hỏi theo **E1** — duyệt băm đặc tả này là duyệt cả khối này, chủ kho nêu rõ khi duyệt.
- `tran_cu`: cặp trần `sensitive` của `ADR-0053`.
- `tran_moi`: 15 tệp / 900 dòng thêm (write_set 13 tệp, chừa 2 cho tệp closure nếu r219 hay golden khác buộc thêm — chỉ dùng qua revision đặc tả, không tự thêm).
- `can_cu`: write_set có 7 tệp bump và sinh lại (`VERSION`, `scripts/tl.py`, `SKILL.md` theo mục *Khi đóng gói* của CLAUDE.md; `CHANGELOG.md`, `changelog.d/wp-NNNN.md` theo quy ước changelog của kho; `RELEASE_MANIFEST.json` vì thêm tệp; `references/golden/parser_surface.json` vì đổi parser), nên không cách tách nào đưa một packet mã về cặp trần cũ. Số đo `git diff --numstat`: chưa có ứng viên; ước tính theo kích thước tệp nguồn: 2 mẫu ≈ 162 dòng (instruction 52, sổ tay ≈ 110), `gen_instructions.py` ≈ 150, test fragment ≈ 250, cli/ops_misc ≈ 60, tệp bump và sinh lại ≈ 30–60; tổng ≈ 650–680. Đo thật trên ứng viên trước khi xin review mã; vượt `tran_moi` thì dừng, hỏi lại theo **E1**.

## ngoai_pham_vi
- KHÔNG đổi đầu ra của `--tier core`, `--tier full`, `--target nlm`, `config`, `style-template` (đo bằng A11). Lý do: chủ kho chọn thử trên một project pháp lý trước; đổi mặc định là packet sau.
- KHÔNG đổi `REQUIRED_PROJECT`, `REQUIRED_FULL`, `REQUIRED_NLM`.
- KHÔNG đổi mặc định của `tl instructions` (vẫn `--tier core`).
- KHÔNG thêm `--tier r5` vào `tl instruction-audit` (VÌ audit r5 cần cả hai tệp; lệnh hiện chỉ nhận một `--file`; làm ở packet sau nếu cần).
- KHÔNG sửa instruction của project Claude hay ChatGPT nào; áp dụng thử thuộc việc sau packet, không thuộc packet này.
- KHÔNG đụng Code.gs, webapp, registry, NotebookLM, `references/GOTCHAS.md`.

## Văn bản đóng băng mà packet nhúng vào kho
1. `templates/instruction_r5.md` = bản **r5.2**, đúng từng byte của tệp đi kèm `instruction-r5.2.md`, sha256 `a200032c8f9eb209b3891e28a239971498f9c61a6b2f3370b7c0ce405a27c690`, 7.685 ký tự NFC (10.006 byte UTF-8). Khác r5 đã duyệt (xem `r5-r5.2.diff`):
   - §0 thêm dòng luôn bật: "Kho của project do công cụ `tra-luat` quản lý (profile {{PROFILE}}). Trước khi nạp, ghi, đổi tên, xóa nguồn, sửa registry hay notebook: đọc `SKILL.md` của tra-luat, đi đúng quy trình của nó. Nền tảng không dùng được tra-luat thì chỉ đọc tệp đã nạp; không nạp, không ghi, báo anh. Cách dùng (sổ tay)."
   - P Định vị: bỏ câu "Chỉ nói "kho thiếu" khi đã đối chiếu danh mục đầy đủ đúng phiên bản" (sổ tay P3 có nội dung tương đương, chi tiết hơn; §3 lõi vẫn buộc nói "không có" kèm phạm vi). Đánh đổi: nhắc riêng về "danh mục đầy đủ đúng phiên bản" không còn luôn bật.
   - P Kết luận: bỏ "Kiến nghị đúng văn bản gây vấn đề và cơ quan có thẩm quyền" (sổ tay P4 "Đúng địa chỉ xử lý" có nội dung tương đương); giữ "không để công cụ chốt". Đánh đổi như trên.
   - P: gộp "Giám sát" và "Góp ý, soạn thảo" thành một dòng, GIỮ câu thể thức Đảng, hành chính; ý "không cộng số khác ngày chốt" và "đúng người nhận" có ở sổ tay P6, P7.
   - N: rút còn một câu; các ý còn lại có ở sổ tay mục Nghiên cứu.
2. `templates/so_tay_r5.md` = sổ tay so-tay-r2 đã duyệt, trong đó chuỗi `Phiên bản: so-tay-r2 (13/12/2026)` ở dòng 1 và ở dòng 5 được thay bằng ô `{{PHIEN_BAN_SO_TAY}}`; ngoài hai chỗ ấy đúng từng byte (đo bằng A2).

## muc_tieu
Mỗi mục chiếu vào một đường dẫn của write_set (L2).
- **M1** (`templates/instruction_r5.md`, `templates/so_tay_r5.md`): thêm hai mẫu đóng băng.
- **M2** (`scripts/gen_instructions.py`): `generate(target="project", tier="r5", ..., bien=None)` trả instruction r5.2 đã điền biến. `tier="r5"` với target khác `project` ⇒ `ValueError`. Generator tự điền, không cho ghi đè: `{{PROFILE}}`; `{{CAC_MO_DUN}}` = `P, N`; `{{TAI_LIEU_DI_KEM}}` = `so-tay-<profile>.md`; `{{PHIEN_BAN_DI_KEM}}` = giá trị phiên bản sổ tay ở M3; `{{TAI_LIEU_DINH_VI}}`, `{{TAI_LIEU_QUY_TRINH_RA_SOAT}}` = giá trị truyền vào hoặc `không áp dụng`. Bảy biến tuỳ chọn (`NGUOI_DUNG`, `MO_TA_VIEC`, `SAN_PHAM`, `NGUOI_NHAN`, `NGAY_CHOT`, `TEP_CHUAN`, `TEN_TAC_GIA`) lấy từ `bien`; biến không được truyền giữ nguyên `{{TEN}}`.
- **M3** (`scripts/gen_instructions.py`): `generate_so_tay(skill_version, profile, notebook_id, folder_name, root_folder_id) -> str`. Giá trị phiên bản: `Phiên bản: so-tay-r3/<profile>/v<skill_version>`, điền vào cả hai chỗ `{{PHIEN_BAN_SO_TAY}}`. Chèn mục `### Kho tra-luat (Claude) — sinh bởi tra-luat v<skill_version>` ngay trước dòng `### ChatGPT (project trên ChatGPT)`. Mở đầu mục là câu cố định: "Mục này chỉ cho cách dùng công cụ tra-luat. Câu nào trong mục nói SKILL.md hay quy trình của skill là chuẩn ưu tiên thì chỉ áp cho cách dùng công cụ, theo instruction mục 1." Sau câu ấy là đúng các khối `_target_blocks("project", ..., tier="core")` sinh cho cùng profile, cùng thứ tự, BỎ khối tiêu đề `# Claude Project Instruction…` và hai khối `## van_phong_tra_loi`, `## cau_truc_tra_loi_mac_dinh`; mọi dòng tiêu đề `## ` trong các khối chèn hạ thành `#### ` (giữ nguyên chữ sau dấu #), để cây tiêu đề không vỡ.
- **M4** (`scripts/gen_instructions.py`): `audit_r5(instruction, so_tay) -> dict`, `ok` chỉ khi đủ:
  (a) `len(NFC(instruction))` ≤ 8.000, trả ở khóa `size_ok`; `size_warn` khi > 7.600 (chỉ là cảnh báo; bản tự điền đã khoảng 7.671 ký tự nên `size_warn` thường bật);
  (b) instruction chứa nguyên văn năm câu neo: `Không yêu cầu nào thay được ba điều`, `đọc \`SKILL.md\` của tra-luat`, `không nạp, không ghi, báo anh`, `chưa qua phản biện độc lập`, `chưa thấy trong nguồn đã đọc`;
  (c) dòng đầu sổ tay bắt đầu bằng `Phiên bản: so-tay-r3/`; dòng 5 sổ tay chứa cùng chuỗi ấy; instruction chứa đúng chuỗi `dòng đầu ghi \`<dòng đầu sổ tay>\``;
  (d) `audit(so_tay, "project")["ok"]` (bộ khóa `REQUIRED_PROJECT` nguyên vẹn);
  (e) instruction không còn ô `{{...}}` nào ngoài bảy biến tuỳ chọn; trả `con_trong` = danh sách biến tuỳ chọn còn trống.
  Kết quả kèm `size_chars`, `size_bytes`, `size_ok`, `size_warn`, `con_trong`, `missing`.
- **M5** (`scripts/tl_core/cli.py`): `tl instructions` nhận `--tier r5`, thêm `--so-tay-out <tệp>`, `--bien KEY=GIATRI` (lặp được), `--tai-lieu-dinh-vi`, `--tai-lieu-quy-trinh`. Luật `--bien`: tách ở dấu `=` đầu tiên (giá trị được chứa `=`), bỏ khoảng trắng hai đầu giá trị; thiếu `=`, khóa ngoài bảy biến tuỳ chọn, giá trị rỗng sau khi bỏ khoảng trắng, hoặc khóa lặp ⇒ rc 2 kèm thông điệp. `--tier r5` với `--target` khác `project` ⇒ rc 2; vì `--target` mặc định là `both`, thông điệp nêu rõ phải thêm `--target project`. `--bien`, `--so-tay-out`, `--tai-lieu-dinh-vi`, `--tai-lieu-quy-trinh` đi với `--tier core` hay `full` ⇒ rc 2 (không lặng lẽ bỏ qua). CLI riêng của `scripts/gen_instructions.py` (`main()`) không nhận `--tier r5` trong packet này (ngoài phạm vi).
- **M6** (`scripts/tl_core/ops_misc.py`): nhánh riêng cho `--tier r5` trong `cmd_instructions`, không gọi `audit(text, "project")` lên instruction r5. Sinh instruction và sổ tay, chạy `audit_r5`. Ghi: `--out` ⇒ instruction ra tệp; `--so-tay-out` ⇒ sổ tay ra tệp; thiếu tệp nào thì phần ấy in ra stdout, instruction trước, sổ tay sau; dòng ngăn `--- SO_TAY ---` chỉ in khi cả hai phần cùng ra stdout, và in ngay trước sổ tay. `--check` in kết quả kiểm dạng JSON ra stderr và vẫn ghi tệp như trên (khác nhánh core, nơi `--check` trả về trước khi ghi). `audit_r5` không đạt ⇒ rc 1, vẫn ghi tệp để người dùng xem. Không thêm import hay hằng cấp module trong `ops_misc.py` (hàm bị re-home `__globals__` qua `bind()`); import đặt trong thân hàm.
- **M7** (`scripts/test_fragments/wpNNNN_instr_r5.py`): các ca ở mục nghiệm thu.
- **M8** (tệp 7–13): bump bản vá theo CLAUDE.md (3 chỗ làm tay: `VERSION`, `scripts/tl.py`, `SKILL.md`; không dùng `--bump`); CHANGELOG và `changelog.d/wp-NNNN.md`; tái sinh `RELEASE_MANIFEST.json` (đo 23/12/2026 15:40Z: 187 tệp; sau packet 189, dưới trần 200); ghi lại golden `parser_surface.json`.

## nghiem_thu
"Ký tự" = `len(unicodedata.normalize("NFC", s))`. Mỗi tiêu chí kèm phép đo làm nó đỏ và một đột biến (L3, L6).

| mã | tiêu chí | đo | đột biến làm đỏ |
|---|---|---|---|
| A1 | Mẫu instruction đúng byte r5.2 | sha256(`templates/instruction_r5.md`) = `a200032c8f9eb209b3891e28a239971498f9c61a6b2f3370b7c0ce405a27c690` | sửa một ký tự trong mẫu |
| A2 | Mẫu sổ tay đúng byte so-tay-r2 ngoài hai ô phiên bản | thay cả hai `{{PHIEN_BAN_SO_TAY}}` bằng `Phiên bản: so-tay-r2 (13/12/2026)` rồi sha256 = `4103c23003b575d973520c38b199eab1539888450b6df2b21a8249891790f042`; đếm ô đúng 2 | xoá một dòng giữa mẫu; để lại chuỗi `so-tay-r2` ở dòng 5 (đếm ô = 1) |
| A3 | Instruction điền đủ ≤ 8.000 ký tự | ca `rNNNN_size_8000`: profile `vbqppl` và `kx_profile` (notebook `NBPROFILEX`), bảy biến tuỳ chọn mỗi biến 55 ký tự, `VERSION` thật | thêm 400 ký tự vào mẫu ⇒ đỏ |
| A3b | Trần 8.000 là cứng | ca `rNNNN_tran_8000_hang`: instruction r5 hợp lệ được độn thêm cho đúng 8.001 ký tự ⇒ `size_ok` false và `ok` false; độn cho đúng 8.000 ⇒ `size_ok` true | đổi trần trong `audit_r5` lên 9.000 ⇒ đỏ |
| A4 | Câu neo có mặt | ca `rNNNN_cau_neo`: vế dương năm câu trên đầu ra r5; vế âm: đầu ra `--tier core` cũ thiếu `Không yêu cầu nào thay được ba điều` | bỏ dòng tra-luat ở §0 mẫu ⇒ đỏ |
| A5 | Sổ tay qua `REQUIRED_PROJECT` | ca `rNNNN_so_tay_required_project` cho `vbqppl` và `kx_profile` | bỏ khối `chat_luong_truy_van_notebooklm` khỏi danh sách chèn ⇒ đỏ |
| A6 | Vị trí và cấp tiêu đề của mục chèn | ca `rNNNN_vi_tri_khoi`, đo theo chỉ số dòng: (i) dòng `### Claude (project trên claude.ai)` < dòng `### Kho tra-luat (Claude)…` < dòng `### ChatGPT (project trên ChatGPT)`; (ii) vế dương: giữa hai mốc sau có đủ các dòng `#### project_orchestration_contract`, `#### SKILL_OF_RECORD`, `#### chat_luong_truy_van_notebooklm`, `#### nap_nguon_va_cap_nhat_corpus`, `#### manifest_fallback`; (iii) vế âm: trong đoạn ấy, ngoài dòng mốc mở đầu, không dòng nào bắt đầu bằng `# `, `## ` hay `### `, và không có `van_phong_tra_loi`, `cau_truc_tra_loi_mac_dinh` | chèn ở cuối tệp; không hạ cấp tiêu đề; giữ khối văn phong — mỗi cái làm đỏ |
| A7 | Phiên bản khớp và đúng dạng | ca `rNNNN_phien_ban_khop`: dòng đầu sổ tay = `Phiên bản: so-tay-r3/<profile>/v<VERSION>`; dòng 5 sổ tay chứa cùng chuỗi; instruction chứa `dòng đầu ghi \`<chuỗi ấy>\`` | điền cứng `so-tay-r2` ở cả hai đầu ⇒ đỏ (tiền tố sai); quên thay dòng 5 ⇒ đỏ |
| A8 | Biến trống liệt kê đúng | ca `rNNNN_con_trong`: không truyền ⇒ `con_trong` đúng bảy tên; truyền `NGAY_CHOT` ⇒ sáu | thay biến trống bằng chuỗi rỗng ⇒ đỏ |
| A9 | CLI chặn đầu vào sai | ca `rNNNN_cli_chan`. Mọi ca `--bien` dưới đây chạy kèm `--target project --tier r5` (trừ ca nêu tier khác), để rc 2 chỉ đến từ kiểm đang thử: rc 2 cho `--target nlm --tier r5`; `--tier r5` không kèm `--target` (mặc định `both`); mỗi cờ `--bien NGAY_CHOT=x`, `--so-tay-out <tệp>`, `--tai-lieu-dinh-vi x`, `--tai-lieu-quy-trinh x` đi với `--target project --tier core` và với `--target project --tier full`; `--bien NGAY_CHOT` (thiếu `=`); `--bien PROFILE=x` (khóa tự điền); `--bien NGAY_CHOT=` (rỗng); `--bien NGAY_CHOT=a --bien NGAY_CHOT=b` (lặp). `--bien MO_TA_VIEC=a=b` ⇒ rc 0, giá trị `a=b` có trong instruction | bỏ một kiểm ⇒ ca tương ứng đỏ |
| A10 | Ghi tệp và stdout | ca `rNNNN_cli_ghi_tep` (thư mục tạm): `--out` + `--so-tay-out` ⇒ hai tệp UTF-8 bằng giá trị hàm trả; chỉ `--out` ⇒ sổ tay ra stdout, stdout không chứa instruction; `--check --out --so-tay-out` ⇒ vẫn ghi đủ hai tệp, JSON kết quả kiểm nằm trên stderr và parse được, stdout không chứa JSON ấy; không `--out`, không `--so-tay-out` ⇒ stdout có đúng một dòng `--- SO_TAY ---` ngay trước sổ tay; chỉ `--out` ⇒ stdout không có dòng ngăn | đảo hai đường ghi ⇒ đỏ |
| A11 | Không đổi đầu ra cũ | ca `rNNNN_dau_ra_cu`: sha256 của `generate(t, VERSION, profile, nb, …, tier=k)` với `t` ∈ {project, nlm, both, config, style-template}, `k` ∈ {core, full}, profile ∈ {vbqppl, kx_profile/NBPROFILEX} bằng số băm đo trên base, ghi vào ca lúc thi công | đổi một chữ trong `_project_tool_roles` hay `_nlm_answer_style` ⇒ đỏ |
| A12 | Selftest đầy đủ, kể cả r83, r129, r132, r139, r219, `instruction_cross_notebook_all_shards`, `gen_instructions_skill_binding`, golden parser | `python scripts/tl.py selftest` N/N trên Linux và Windows (CI) | — bất biến; răng từ A1–A11 |

Chạy thử trên base trước khi đóng băng: A1–A10 phải ĐỎ trên base (hành vi mới chưa có); A11, A12 xanh trên base.

## Số đo dòng khai trần
Đo 23/12/2026 16:11Z trên clone không shallow, `origin/master` vừa fetch (`57c9873c`): với `d2e3052d479d140b7e7b91df41ec4914fab7d544` (ADR-0055) và `8ab100793df9831505f495543a74044b91c2c9ab` (ADR-0053), phép 1 `git cat-file -e <L>:<tệp ADR>` rc 0 (tệp lần lượt `docs/adr/0055-tran-loi-goi-codex-len-muoi.md` và `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`); phép 2 trên `<L>^1` rc 128 (cha tồn tại, tệp chưa có); phép 3 `git rev-list --first-parent origin/master | grep -qx <L>` rc 0. Đo lại trước khi đóng băng.

## chua_do_duoc
- Giao write_set với PR đang mở và lease còn hạn: chưa đo (origin có 639 nhánh `agent/`, `ops/`, `spec/` lúc 23/12/2026 15:55Z; phiên soạn không có quyền đọc API PR). Đo trước khi cấp lease.
- Số dòng thêm thật (`git diff --numstat`): chưa có ứng viên; mục `nang_tran` là ước tính.
- Instruction có dán vừa ô instruction của project ChatGPT không: chưa đo được; tài liệu chính thức của OpenAI không nêu giới hạn ký tự (tìm lại 23/12/2026 khoảng 15:20Z). Người đo: chủ kho hoặc phiên được giao, sau land, khi thử trên project pháp lý đầu tiên. Chưa đo không phải đạt.
- r83, r129, r132, r139, r219 chưa chạy trên ứng viên (chưa có ứng viên).

## luat_dung
- Điểm dừng theo `ADR-0069` và trần lời gọi theo `ADR-0055`; không chép số.
- Trần kích thước: `tran_moi` ở `nang_tran`; vượt `tran_moi` thì dừng, hỏi chủ kho theo **E1** kèm số đo `git diff --numstat`.
- Khi thử trên ChatGPT mà ô instruction từ chối bản ≤ 8.000 ký tự: dừng, hỏi chủ kho theo **E2** (quyết trần mới), không tự hạ trần.

## pham_vi_e
Không chạm E4, E5. Packet không thuộc Mission đã duyệt hướng, nên đặc tả chờ chủ kho duyệt băm (kèm `tran_moi`) sau khi review độc lập approve.

## Đối chiếu review lượt 1
| lớp | mức | xử lý ở r2 |
|---|---|---|
| `ngan-sach-8000-khong-dat-a3` | P1 | Mẫu r5.2 7.685 ký tự; phiên bản sổ tay ngắn hơn; tự điền xong khoảng 7.671 ký tự với `kx_profile` (kể cả hậu tố `/v<VERSION>`), còn khoảng 424 ký tự cho bảy biến tuỳ chọn; A3 đo 7 × 55 = 385 |
| `write-set-thieu-tep-bump-va-golden` | P1 | thêm `scripts/tl.py`, `references/golden/parser_surface.json`; ghi closure GOTCHAS/r219; thêm `nang_tran` |
| `thieu-muc-bat-buoc-soan-spec` | P2 | thêm `hinh_dang_ke_thua`, `chua_do_duoc`; băm đủ 64 hex; số đo ADR-0055 phép 1–2; nguồn cấp việc chép vào Issue |
| `so-tay-lech-phien-ban-va-cap-heading` | P2 | ô phiên bản ở cả dòng 1 và dòng 5; hạ `##` → `####`; câu cố định giới hạn "SKILL.md là chuẩn ưu tiên" vào cách dùng công cụ |
| `tieu-chi-va-hop-dong-bien-ho` | P2 | M4c neo đúng ô §0 và tiền tố; A6 có vế dương và đo cấp tiêu đề; luật `--bien` và A9 |
| `r5-1-chatgpt-va-mat-luat-luon-bat` | P2 | dòng tra-luat thêm vế "nền tảng không dùng được tra-luat thì chỉ đọc tệp đã nạp"; giữ câu thể thức Đảng, hành chính trong lõi |
| `chi-tiet-ky-thuat-va-do-phu-test` | P3 | M6 chốt stdout; `generate()` chặn target khác; ghi luật re-home; `instruction-audit` vào ngoài phạm vi có lý do; A7, A11 mở rộng; giờ đo 187 tệp; bỏ câu hỏi không mã E. Deferred numbering (§9) chưa kích hoạt nên giữ bump theo CLAUDE.md |

## Tệp đi kèm (thư mục dự án `tra-luat/instr-toi-uu/goi-generator/`)
- `instruction-r5.2.md` — văn bản đóng băng của mẫu instruction.
- `r5-r5.2.diff`, `r5.1-r5.2.diff` — khác biệt so với r5 đã duyệt và so với r5.1.
- Sổ tay gốc: `tra-luat/instr-toi-uu/06-so-tay.md`.

## Đối chiếu review lượt 2 (APPROVE r2)
| lớp | mức | xử lý ở r3 |
|---|---|---|
| `sai-so-hanh-trinh-ngan-sach` | P2 | sửa thành 7.671 / 424; ghi rõ `size_warn` thường bật |
| `nang-tran-chua-kiem-mau-adr0053` | P2 | khối theo đúng bốn trường `ai_nang`, `can_cu`, `tran_cu`, `tran_moi` của `ADR-0053`; bỏ chép ngưỡng; tách nguồn tệp bump (CLAUDE.md) với changelog/golden; `tran_moi` có biên; ước tính lại dòng |
| `r5-2-doi-hai-nhac-luon-bat-va-chu-nguyen-van` | P2 | đổi "nguyên văn" thành "nội dung tương đương"; ghi rõ đánh đổi hai nhắc không còn luôn bật |
| `hop-dong-chi-tiet-m3-m6-a3b-a6-a9` | P3 | thêm khóa `size_ok`; A6 chặn cả `### `; M4c kiểm dòng 5; luật `--target` mặc định, cờ r5 với tier khác, `.strip()`, `--check` cùng ghi tệp; `main()` ngoài phạm vi; giờ đo tìm OpenAI; đo đủ ba phép của dòng khai trần |

## Đối chiếu review lượt 3 (APPROVE r3)
| lớp | mức | xử lý ở r4 |
|---|---|---|
| `a9-a10-m6-do-phu-va-tien-de-ca-test` | P3 | A9: mọi ca `--bien` kèm `--target project --tier r5`; thêm ca cho `--so-tay-out`, `--tai-lieu-dinh-vi`, `--tai-lieu-quy-trinh` với cả `core` và `full`. A10: JSON của `--check` trên stderr, không lẫn stdout; thêm ca dòng ngăn. M6: dòng ngăn chỉ in khi cả hai phần ra stdout. Dòng khai trần: ghi đủ đường dẫn hai tệp ADR. |
