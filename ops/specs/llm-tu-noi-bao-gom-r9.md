# LLM-TU-NOI-BAO-GOM r9: `tl llm-khai-niem` nhận thêm từ nối và các dạng gặp trong kho nền (đặc tả đóng băng)

- **Packet:** #1604. Revision 9, generation 1 — **Review Rescue Checkpoint** sau lượt 11 (lời gọi 12/12, chạm trần;
  `REQUEST_CHANGES` F1 P2 · F2 P2, verdict `ops/acceptance/llm-tu-noi-bao-gom/r8/review-12-codex/VERDICT.md`), vá ở `d4dca55`
  (§2.9 r9). Hai lớp `tien-kiem-tu-noi-thieu-ve` và `ranh-gioi-tu-noi` mở lại 4–5 lượt liên tiếp, mỗi lượt một hình dạng hẹp
  mới. Chủ kho 04-12-2026 chọn (E3): nhận `d4dca55` không thêm lời gọi Codex, khai nợ §3 r9. r8 đã thay r7 sau lượt 10 (lời gọi 11/11, chạm trần; `REQUEST_CHANGES` F1 P2 · F2 P2 ·
  F3 P3, verdict `ops/acceptance/llm-tu-noi-bao-gom/r7/review-11-codex/VERDICT.md`), vá ở `77a8ea3` theo bản thử của reviewer
  (§2.9 r8). Chủ kho 03-12-2026 trả lời "Tiếp đi theo đúng quy trình" ⇒ nâng trần thêm ĐÚNG MỘT lời gọi xác nhận (trần 12).
  r7 đã thay r6 sau lượt 9 (lời gọi 10/10, chạm trần; `REQUEST_CHANGES` F1 P2 · F2 P2,
  verdict `ops/acceptance/llm-tu-noi-bao-gom/r6/review-10-codex/VERDICT.md`). PR #1614 mở draft để chủ kho quyết; chủ kho
  03-12-2026 trả lời "Xử lý đi" ⇒ vá cả hai P2 (§2.9 r7) và nâng trần thêm ĐÚNG MỘT lời gọi xác nhận (trần 11). r6 đã thay
  r5 sau **Review Rescue Checkpoint** thứ ba ở lượt 6 (lời gọi 7/10,
  `REQUEST_CHANGES` F1 P1 · F2 P2 · F3 P3, verdict `ops/acceptance/llm-tu-noi-bao-gom/r5/review-7-codex/VERDICT.md`). Chủ kho
  03-12-2026 chọn (E3): F1 — nợ bộ chọn Điều NFD (§3 r4) áp cho MỌI từ nối, kể cả `gồm`/`bao gồm`, sửa ở packet riêng ngay
  sau #1604; F2 — nợ nhãn gõ tay (§3 r5) mở rộng cho MỌI nhãn gõ tay (chữ hoặc số, một hay nhiều cấp); F3 — thêm ca + đột
  biến ngân sách (§4 r6). r5 đã thay r4 sau **Review Rescue Checkpoint** thứ hai ở lượt 5 (lời gọi 6/10,
  `REQUEST_CHANGES` F1 P2 · F2 P3, verdict `ops/acceptance/llm-tu-noi-bao-gom/r4/review-6-codex/VERDICT.md`; lượt 4, lời gọi
  5/10, verdict `r4/review-5-codex/VERDICT.md`; lời gọi 4/10 chết vì đĩa đầy, không verdict): ba chuyển tiếp liên tiếp đóng
  dưới 50% lớp. Chủ kho 03-12-2026 chọn (E3): F1 (nhãn gõ tay trong điểm đánh số tự động) là NỢ ĐÃ KHAI — §3 r5; F2 gom bước
  chuẩn bị trước model về `llm_route` — §2.7 r5. r4 đã thay r3 sau **Review Rescue Checkpoint** (protocol §12) ở lượt 3 (lời gọi 3/10,
  `REQUEST_CHANGES` F1–F5, verdict `ops/acceptance/llm-tu-noi-bao-gom/r3/review-3-codex/VERDICT.md`): hai chuyển tiếp liên
  tiếp đóng dưới 50% lớp. Executor xét lại cách làm, hỏi chủ kho theo E3 (`ADR-0067`); chủ kho 03-12-2026 chọn hai điểm ở §2.1
  r4 và §3 r4. r3 đã thay r2 sau cross-review Codex lượt 2, lời gọi 2/10, `REQUEST_CHANGES`
  F1–F6; verdict ở `ops/acceptance/llm-tu-noi-bao-gom/r2/review-2-codex/VERDICT.md`). r2 đã thay r1 sau cross-review Codex lượt 1, lời gọi 1/10, `REQUEST_CHANGES` F1–F5;
  verdict ở `ops/acceptance/llm-tu-noi-bao-gom/r1/review-1-codex/VERDICT.md`). Role `executor` (Claude), reviewer Codex. Review Class `sensitive` (write set
  chạm mã runtime trong gói phát hành: `scripts/tl_core/llm_route.py`, `scripts/tl_core/ops_misc.py`).
- **Căn cứ:** Issue #1604. Thử 34 luật (phiên `session_015GtxrZQYT3Vt8PJdXrjEKg`, 03-12-2026), rồi quét không gọi model
  558 văn bản kho nền (222 có Điều giải thích từ ngữ, 2.371 khoản). Chủ kho 03-12-2026 chọn: thêm trường `tu_noi`; tập từ nối
  `là`/`bao gồm`/`gồm`; trần review Codex 10; gộp các lớp "từ nối có dấu `:`", "thuật ngữ trong ngoặc kép", "câu dẫn và dấu
  NFD", "nháy lửng U+2019 + thông báo rõ".
- **Nền:** `origin/master` `24d624aa0e043119f8998031c6e70a76e8274b28` (sau merge PR #1517). Nhánh `ccr-89c0d2e2-inanqb`.

## 1. Bất biến giữ nguyên
- Kết quả luôn mang `can_nguoi_duyet: true`; không đổi đường gọi model, không thêm cờ CLI.
- Điều 3 Luật 134/2025/QH15 và ba kết quả đã lưu vẫn đạt 8/8 (kết quả không có `tu_noi` ⇒ `"là"`).
- Mọi chốt chặn của #1525 giữ nguyên trừ đúng các chỗ §2 nới, mỗi chỗ một danh sách cho phép.

## 2. Hành vi mới (`scripts/tl_core/llm_route.py`)
1. **Từ nối** (`TU_NOI = ("là", "bao gồm", "gồm")`, `_RE_LA` nhóm `tu`): từ nối cấp khoản là từ nối XUẤT HIỆN SỚM NHẤT ngoài
   ngoặc ở phần đầu khoản. Trước từ nối: khoảng trắng / đầu chuỗi / `:` / `,` (dấu thuộc từ nối, không thuộc thuật ngữ); "Là"
   viết hoa chỉ nhận ngay sau `:`. Sau từ nối: khoảng trắng hoặc hết chuỗi, được có một `:` (không thuộc định nghĩa).
   `bao` và `gồm` cách nhau bởi khoảng trắng bất kỳ (kể cả NBSP). `_tu_noi` xét từ nối TRƯỚC chốt `:`; dấu `:` không mở từ
   nối vẫn trả None (lượt 4 Q1). **r4 (quyết định chủ kho sau checkpoint, thay quy tắc đoán của r2 — danh sách
   phủ định — và r3 — ranh giới câu):** `gồm`/`bao gồm` CHỈ được nhận khi phần đầu khoản, ngoài ngoặc và cụm trích dẫn, có ĐÚNG
   MỘT token từ nối (`là`/`gồm`, mọi hoa thường, theo biên từ). Có token thứ hai ở bất cứ đâu ⇒ không có từ nối, dừng trước
   model. Không đoán phủ định, dấu câu hay ranh giới câu. Từ nối sớm nhất là `là` thì nhận như cũ. Quét tuyến tính. Đo kho nền:
   69/76 khoản `gồm` vẫn nhận (44/49 văn bản), 0 khoản đổi ranh giới so với r2. `_mo_dau_nhieu_ve` (đường thô) chỉ khép phần đầu khoản tại `là` ĐÚNG DẠNG CŨ (trước là khoảng
   trắng/đầu dòng, sau không có `:`); với `gồm`/`bao gồm` và các dạng mới `: là`, `: Là`, `,là`, `là:` xét cả dòng (r3, r4) — không lỏng hơn
   nền ở ca nào.
2. **Kết quả:** mỗi khái niệm có `tu_noi` (chuỗi, không bắt buộc trong schema). `chuan_hoa_khai_niem`: vắng hoặc `null` ⇒ `"là"` (**r2 F3:** chuỗi rỗng
   khai tường minh giữ là `""` và bị lệch, không thành `"là"`), gộp
   khoảng trắng, viết thường; cắt từ nối ở đầu `dinh_nghia` (không phân biệt hoa thường) CHỈ khi `tu_noi` thuộc `TU_NOI`.
   Prompt nói rõ ba từ nối và dấu `:`/`,` quanh từ nối.
3. **So nguyên văn** (`lech_nguyen_van`): ngoài thuật ngữ và định nghĩa như cũ, `tu_noi` (viết thường) phải bằng từ nối của
   nguồn. Thuật ngữ nhận thêm dạng bỏ ĐÚNG MỘT cặp ngoặc kép (`“…”` hoặc `"…"`) bọc TRỌN thuật ngữ nguồn, ruột khác rỗng và
   không còn dấu ngoặc kép (`_thuat_ngu_nhan`).
4. **Câu dẫn** (`_RE_CAU_DAN_TRON`, vẫn nguyên dòng): dấu phẩy sau "này" tuỳ chọn; "các"/"những"/"một số" tuỳ chọn; thêm
   "văn bản" và "luật".
5. **NFC** (`chuan_nfc`): chữ đoạn .docx và văn bản đầu vào CLI (mọi nguồn) chuẩn hoá NFC TRƯỚC chốt danh sách ký tự; dấu tổ
   hợp không ghép được vẫn bị chặn.
6. **Nháy lửng:** `_dong_mo_ho` bỏ qua U+2019 đứng GIỮA hai chữ cái (`_nhay_lung`); đứng rời vẫn mơ hồ.
7. **Chốt trước model** (`khoan_khong_tu_noi`, CLI `cmd_llm_khai_niem` trong `scripts/tl_core/ops_misc.py`): ranh giới khoản
   không xác định được (đường thô) ⇒ rc 2 "khong xac dinh duoc ranh gioi khoan"; có khoản không từ nối ⇒ rc 2 nêu số khoản.
   **r2 (F4), r3 (lượt 2 F4):** "khoản không từ nối" nghĩa là khoản không xác định được HAI VẾ có nội dung (ít nhất một chữ
   cái hoặc chữ số; vế chỉ là dấu câu là vế thiếu; r4: nhãn điểm đầu dòng — Word sinh hay gõ tay — không tính là nội dung) — cùng một hàm `_hai_ve` dùng cho
   tiền kiểm và cho `lech_nguyen_van` (`là tài liệu.`, `Hồ sơ gồm:` không điểm con ⇒ rc 2; `Hồ sơ bao gồm:` có điểm con vẫn
   qua). Cả hai KHÔNG gọi model. r3: logic chốt nằm ở `llm_route.chot_truoc_model`, CLI chỉ in lý do và trả rc 2.
   **r5 (lượt 4 F1):** khoản từ cấu trúc .docx mang thêm chữ các điểm KHÔNG nhãn (phần tử thứ tư); vế phải đo trên đó (nhãn
   Word không bao giờ là nội dung); chỉ khoản không có thông tin cấu trúc mới bỏ nhãn gõ tay theo `_RE_DIEM`.
   **r5 (lượt 5 F2, chủ kho chọn):** NFC, văn bản rỗng, ngân sách + ký tự ngoài danh sách (đường thô) và `chot_truoc_model`
   gom một hàm `llm_route.van_ban_truoc_model(van_ban, khoan)` → `(văn bản NFC, lý do | None)`; CLI gọi đúng một lần, prompt
   và phép so dùng văn bản trả về. `so_dieu_tu_tieu_de` tự NFC dòng tiêu đề. Token từ nối trong cụm trích dẫn không được đếm.
8. **r2 (F2):** đường `--tep .txt` chuẩn hoá NFC ngay sau khi đo ngân sách chữ gốc, TRƯỚC khi đọc số Điều từ tiêu đề —
   metadata `dieu`, prompt và phép so dùng cùng một chuỗi. **r5:** NFC của metadata nằm trong `so_dieu_tu_tieu_de`, của
   prompt/phép so trong `van_ban_truoc_model` (cùng một chuỗi NFC cho cả ba nguồn `.txt`, `.docx`, `<số hiệu>`). Trước #1604 hai ca này gọi model rồi trả rc 5 (`[0]` hoặc lệch) — đổi mã thoát có chủ đích.
9. **r7 (lượt 9, chủ kho bảo xử lý).** F1: vế trái là GIÁ TRỊ số — số nguyên có dấu (`-3`, `+2`), số có phần thập
   phân (`1.5`, `1,5`), số thập phân trong ngoặc (`(1.5)`) — không bị `_chi_nhan` tính là nhãn điểm dù trùng hình dạng;
   nhãn số thuần (`1.`, `(1)`, `1)`) vẫn là nhãn. Chính sách khi trùng hình dạng: GIÁ TRỊ thắng cho đúng ba dạng trên
   (đã đạt trên master), nhãn thắng cho mọi dạng khác. F2: `_dem_ung_vien` đếm trên bản chiếu coi nháy lửng U+2019 giữa
   hai chữ cái là một chữ của từ (cùng quy tắc `_nhay_lung` của §2.6) — `O’Là`, `G’Gồm` không tạo token thứ hai; văn bản
   và offset dùng để tách không đổi; U+2019 đứng rời hay chỉ kề một chữ vẫn là biên từ.
   **r8 (lượt 10):** ngoại lệ giá trị số nhận ĐÚNG MỘT dấu thập phân — nhãn nhiều cấp (`(1.1.2)`, `(-1.1.2)`) là nhãn. `gồm`
   đứng ngay sau từ `bao` + khoảng trắng là hậu tố của `bao gồm` (cụm bị loại vì dấu trước `bao` nằm ngoài §2.1, vd `)bao gồm`,
   `;bao gồm`) ⇒ coi như không có từ nối, chặn trước model; không tách giữa cụm.
   **r9 (lượt 11):** vế trái không có chữ cái, có ít nhất một chữ số, chỉ gồm chữ số và dấu nhãn (`.` `,` `(` `)` `-` `–` `+`,
   khoảng trắng) mà không phải giá trị số (số nguyên có/không dấu, một dấu thập phân, thập phân trong ngoặc) là NHÃN ở mọi
   cấp, có hay không dấu kết (`1.1.2`, `1-1-2`). Chốt hậu tố `gồm` chỉ nhận `bao` viết thường như `_RE_LA`, và nháy lửng giữa
   hai chữ trước `bao` (`O’bao`) thuộc từ, không là biên.

## 3. Ngoài phạm vi
Định nghĩa đặt trong điểm (Viễn thông khoản 7, 29); câu khẳng định không từ nối ("được tính bằng", "dùng để chỉ"); thuật
ngữ một từ trong ngoặc kép trên đường thô (`dau_dong_cho_phep` thu hẹp có chủ đích); gạch nối mềm U+00AD; đoạn tiếp nối không
đánh số. **r4 (quyết định chủ kho 03-12-2026 — nợ có sẵn, packet riêng):** tiêu đề Điều dạng NFD trên đường
`<số hiệu>`. Điều được chọn và cắt bởi bộ chọn dùng chung của `tl extract` (`tl.py` `extract_dieu`, `extract_cache.py`), KHÔNG
đổi ở #1604 (đo: cùng hành vi trên `24d624a`). Khi Điều đích có tiêu đề NFD và phụ lục có Điều cùng số dạng NFC, bộ chọn lấy
Điều phụ lục và phép so đạt trên văn bản SAI — có trên master trước #1604 (lượt 3 F2). Sửa bộ chọn ở packet riêng. **r6 (quyết định chủ kho 03-12-2026, lượt 6 F1):** nợ này áp cho MỌI từ nối của #1604 —
với `gồm`/`bao gồm`, `24d624a` trả rc 5 (không nhận từ nối mới) còn #1604 trả rc 0 trên Điều phụ lục bị chọn nhầm; đó là
cùng mức phơi nhiễm `là` đã có trên master, chấp nhận có chủ đích; sửa bộ chọn (NFC tiêu đề trước khi khớp) ở packet riêng
ngay sau #1604. **r5 (quyết định chủ kho 03-12-2026 — nợ đã khai, không sửa ở #1604):** điểm đánh số TỰ
ĐỘNG trong .docx mà chữ điểm lại mở bằng nhãn GÕ TAY dạng chữ (`a. ?`, `(a) ?`, `B. ?`) và phần còn lại chỉ có dấu câu
được tính là vế có nội dung (nhãn gõ tay là chữ cái). **r6 (lượt 6 F2):** mở rộng cho MỌI nhãn gõ tay — chữ hoặc số, một
hay nhiều cấp (`1.1.2. ?`, `(1.1.2) ?`) ⇒ tiền kiểm không chặn và phép so có thể đạt. Không gặp trong 558 văn
bản kho nền; đoán nhãn gõ tay trong chữ điểm lại đụng giá trị số (`1.5.`) — chính hình dạng đã mở lại lớp này qua các lượt.
Finding về đúng hình dạng này không tính. **r9 (quyết định chủ kho 04-12-2026 — nợ đã khai, Review Rescue Checkpoint sau
lời gọi 12/12):** (a) vế trái khoản là nhãn nhiều cấp LẪN CHỮ (`1.a`, `a.1`, `1.1.a`) vẫn được tính là thuật ngữ; (b) mọi hình
dạng hẹp còn lại của hai lớp `tien-kiem-tu-noi-thieu-ve` (vế trái trùng hình dạng giữa nhãn và giá trị) và `ranh-gioi-tu-noi`
(biên trước/sau từ nối với dấu hiếm, chữ hoa, nháy) mà bản `d4dca55` xử lý theo hướng CHẶN trước model (rc 2) hoặc NHẬN theo
chính sách §2.9 — không gặp trong 558 văn bản kho nền. Finding về các hình dạng này không tính; sửa ở packet riêng nếu gặp
thật. Không bump VERSION; không deploy.

## 4. Test
`scripts/tl_core/llm_route_test.py`: `ca_wp1604_tu_noi`, `ca_wp1604_lop_quet`, `ca_wp1604_luot1` (r2: F1–F5; r3: lượt 2 F1, F3–F6 và chốt trước model qua `chot_truoc_model`; r4: token duy nhất, hậu tố
`là:`, nhãn điểm không phải nội dung; r5: chữ điểm từ cấu trúc .docx), `ca_wp1604_luot5` (r5: từng bước `van_ban_truoc_model`, tiêu đề NFD, token trong trích dẫn; r6: vượt ngân sách với toàn ký tự cho phép, đo đúng lý do), `ca_wp1604_luot9` (r7: giá trị số trên .docx qua ba từ nối, nhãn thật vẫn chặn; nháy lửng trong tên, đối
chứng hai token thật / nháy rời / nháy kề một chữ; r8: nhãn nhiều cấp, hậu tố `gồm` của `bao gồm`, `,bao gồm` viết liền; r9: nhãn số nhiều cấp thiếu dấu kết, `Bao`/`O’bao` trước `gồm`), mỗi chốt §2 một đột biến bị giết bằng
`TinHieuChotCa`; fixture cũ dùng "gồm" làm khoản không từ nối đổi sang "như sau". `scripts/tl_selftest.py`:
`r1604_llm_khai_niem_tu_noi_va_chot_truoc_model` (rc 0 kèm `tu_noi`; rc 2 không gọi model cho hai chốt §2.7, khoản thiếu vế; r2: tiêu đề NFD đọc đúng số Điều,
sai `--dieu` ⇒ rc 2 không gọi model), `r1604_llm_khai_niem_so_hieu_nfc` (r5: đường `<số hiệu>` thân NFD ⇒ rc 0, prompt NFC).

## 5. Nghiệm thu
1. `python scripts/tl_core/llm_route_test.py`: mọi ca đạt, mọi đột biến bị giết.
2. `python scripts/tl.py --selftest` N/N; `release-verify RELEASE_MANIFEST.json --strict`; `workflow-audit --strict`,
   `golden-test`, `determinism-audit --strict`, `doc-claims-check --strict` rc 0; ruff F delta 0.
3. Cross-review Codex (trần 12 lời gọi — r7, r8: chủ kho mỗi lần nâng thêm một lời gọi xác nhận) không còn P1/P2/P3 mở, hoặc chủ kho miễn.
   **r9:** chủ kho miễn (04-12-2026) — nhận `d4dca55` (và commit đặc tả r9 không đổi mã) không cần lời gọi Codex thứ 13.
