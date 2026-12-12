# KN-1A0 r3 — Land ADR-0069 dừng sớm vòng vá: tệp ADR, dòng §20 và skill soạn đặc tả
packet_id: KN-1A0
revision: 3
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

Trạng thái: `proposed`, chưa đóng băng, chưa có Issue, chưa có lease. Đặc tả không cấp việc. `KN-1A0` là tên tạm: khi chủ kho mở Issue, TRƯỚC lượt review đặc tả đầu tiên, revision kế tiếp đổi `packet_id` thành `wp<số Issue>` và không đổi gì khác.

Thay đổi so với r1 (review Codex lượt 1): F06, mục 11 tách đường vượt 450 dòng (dừng trước review, tách tiếp, ghi sổ `khac`) khỏi trần lời gọi (theo `ADR-0055`); E2 chỉ khi thiếu quyền làm việc tách. Bản nháp ADR đổi theo F01–F04, F07; sha256 mới ở 8.1 và N1.

Thay đổi so với r2 (review Codex lượt 2): G03, dòng §20 ở 8.2 bỏ mọi con số trần, chỉ trỏ tới Q2–Q4 của ADR; N2 thêm phép đo dòng ấy không mang chữ số. Bản nháp ADR đổi theo F01 lượt 2 (URL và nháy kép ở Q6 vế 1) và thêm câu con số chỉ ở Q2, Q4; sha256 mới ở 8.1 và N1.

Người soạn: phiên Claude Opus 5.5 trong dự án Claude của chủ kho, ngày 12-12-2026, trên `origin/master` `a9b3c3d5a4806c40d0deb7fce4f5d8eb37c4d701`, theo skill `soan-spec`. Giờ ghi là UTC ngày 12-12-2026; phải đo lại trước khi công bố.

Đặc tả này không có dòng `tran_dung_som: ADR-0069`, vì ADR ấy chưa land; nó chịu trần của `ADR-0055`.

## 0. Phạm vi — đọc trước

KN-1A0 hứa đúng một việc: đưa `ADR-0069` vào kho đúng như bản nháp chủ kho duyệt cùng đặc tả này, kèm một dòng §20 và một đoạn skill `soan-spec`. Không mã, không cổng, không đơn vị khoá nào của `doctrine-scan`.

## 1. `packet_id` · `packet_issue`

`KN-1A0` · Issue chưa mở (chủ kho mở; executor không mở).

## 2. `nguon_cap_viec`

Issue #1470 và `ADR-0068` mục *Hiệu lực*, dòng giao cho packet của #1470 việc định hình dạng bản ghi verdict (`docs/adr/0068-bat-bien-protocol-va-review-theo-lop.md:63`). Quyết định chủ kho 12-12-2026 trong dự án Claude, phiên điều phối ghi hộ lên Issue khi mở (`ADR-0067`, *Comment ghi hộ*): tách #1470, tách tiếp khi vượt 450 dòng; luật dừng đầy đủ; trần 5/5/3 qua một ADR ngắn.

## 3. Số đo nền (master `a9b3c3d`, 07:53Z)

- `docs/adr/` có tệp cao nhất `0068-bat-bien-protocol-va-review-theo-lop.md`; số `0069` còn trống. Đo lại lúc lấy lease.
- §20 có dòng `ADR-0068` là dòng ADR cuối bảng.
- `.claude/skills/soan-spec/SKILL.md` dòng 175 là `  hỏi bảng định tuyến ADR của `docs/PROTOCOL_DA_PHIEN.md`;`, dòng cuối của gạch đầu dòng về dòng khai trần; dòng 196 là ô bảng `tran_*`.
- Một phiên khác đã thử ba sửa đổi của mục 8 trên bản sao tạm của master: `adr-song` rc 0 (68 ADR, 68 dòng), `doctrine-scan` rc 0, `doc-claims-check --strict` không thêm cờ mới (bản sao nông nên không đo được `"ok": true`).

## 4. `review_class`

`sensitive`: chạm `docs/PROTOCOL_DA_PHIEN.md` và một ADR.

## 5. `write_set`

1. `docs/adr/0069-dung-som-vong-va.md` (tệp mới)
2. `docs/PROTOCOL_DA_PHIEN.md`
3. `.claude/skills/soan-spec/SKILL.md`

## 6. `ngoai_pham_vi`

- Mọi mã và cổng: thuộc các packet thêm `kiem-verdict`, `kiem-lop` và nối chúng vào đường mặc định.
- §1.1, §8.3 và các đoạn khoá của §12: đơn vị khoá của `doctrine-scan`. Các câu cũ của §12 về E2 và `nang_tran` mà ADR-0069 Q3 thay cho đặc tả có dòng khai được ghi nợ `ADR-0069-CAU-CU-TRONG-PROTOCOL`, không sửa ở đây.
- Sửa chữ của `ADR-0043`, `ADR-0048`, `ADR-0052`, `ADR-0053`, `ADR-0055`, `ADR-0067`, `ADR-0068`. ADR-0069 thay một phần hiệu lực của chúng cho đặc tả có dòng khai (Q3, Q4) và tự ghi điều ấy; tệp của chúng không đổi.
- Đặc tả đã đóng băng: không hồi tố.

## 7. `muc_tieu`

- M1 → `docs/adr/0069-dung-som-vong-va.md`: tệp mới, nội dung theo 8.1.
- M2 → `docs/PROTOCOL_DA_PHIEN.md`: thêm đúng một dòng §20 theo 8.2.
- M3 → `.claude/skills/soan-spec/SKILL.md`: thêm một gạch đầu dòng ở mục 3 và đổi một ô bảng theo 8.3.

## 8. Hợp đồng thay đổi

### 8.1 ADR (M1)

Bản nháp chủ kho duyệt cùng đặc tả này là tệp `ADR-0069-nhap.md`, sha256 `a4251c995ef951ab088ae0f9ab067cfa55d9904c332d5688bdfbaa00c5698b43`, đính kèm Issue khi mở. Tệp tại H bằng byte bản nháp ấy, trừ đúng hai dòng 3–4 của bản nháp:

```
- **Trạng thái:** Proposed (nháp; Accepted khi chủ kho `ducthangho` duyệt băm đặc tả packet thi hành ADR này và packet
  ấy land)
```

được thay bằng đúng hai dòng:

```
- **Trạng thái:** Accepted (<YYYY-MM-DD của comment duyệt>, chủ kho `ducthangho` duyệt `spec_hash` `<băm đặc tả>` của
  đặc tả `<packet_id>` r<N> trên Issue #<N>: <URL comment duyệt>)
```

### 8.2 Dòng §20 (M2)

Thêm ngay sau dòng `ADR-0068` của §20, đúng một dòng:

```
| `ADR-0069` | Dừng sớm vòng vá cho đặc tả có dòng khai `tran_dung_som: ADR-0069`: trần trục vòng review mã, trục lời gọi Codex và trục revision đặc tả ở Q2 của ADR (dòng này không chép con số); chạm trần hay dừng cứng thì tách, không `nang_tran`, không hỏi (Q3); lớp lặp cần mục sổ `xet_lai_cach_lam` mới mỗi lượt từ ngưỡng và quá ngưỡng thì tách, ngưỡng ở Q4; bản ghi `verdict_lop.v1` (Q5) | Accepted — không hồi tố; thay đường `nang_tran` và câu E2 khi chạm trần cho đặc tả có dòng khai; máy kiểm, máy đếm có hiệu lực khi packet đổi cổng land (bảng chuyển tiếp trong ADR) | **0 cổng** lúc land; nợ `ADR-0069-TRAN-0-CONG`, `ADR-0069-THU-HEP-0-CONG`, `ADR-0069-KE-THUA-0-CONG`, `ADR-0069-VERDICT-CHEP-TAY`, `ADR-0069-LUOT-BO-SOT`, `ADR-0069-DOI-SLUG`, `ADR-0069-CAU-CU-TRONG-PROTOCOL` |
```

### 8.3 Skill `soan-spec` (M3)

Thêm ngay sau dòng 175 (dòng kết thúc bằng `` `docs/PROTOCOL_DA_PHIEN.md`; ``), đúng ba dòng:

```
- dòng khai dừng sớm: **mọi đặc tả mới có thêm dòng** `tran_dung_som: ADR-0069`, đứng riêng một dòng ở
  đầu tệp, dưới các dòng khai trần khác. Dòng này chỉ hạ trần nên không mang OID. Trần, đường ra và luật
  lớp lặp ở `docs/adr/0069-dung-som-vong-va.md`; skill này không chép con số;
```

Và thay dòng 196 bằng đúng dòng:

```
| `tran_*` | dòng khai trần ở đầu tệp theo mục 3; mặc định có dòng của `ADR-0055` và dòng của `ADR-0069` |
```

## 9. `nghiem_thu`

Gọi H là commit ứng viên, nền là `base_sha` của lease. Phép khớp chữ áp đủ năm vế của L6, trên văn bản đã nối dòng trong từng đoạn.

| # | mục | tiêu chí | phép đo làm ĐỎ |
|---|---|---|---|
| N1 | M1 | Lấy `git show H:docs/adr/0069-dung-som-vong-va.md`, thay hai dòng 3–4 bằng hai dòng gốc của 8.1: sha256 bằng `a4251c995ef951ab088ae0f9ab067cfa55d9904c332d5688bdfbaa00c5698b43`. Hai dòng 3–4 tại H khớp mẫu thứ hai của 8.1 với ngày, băm, số Issue và URL thật. Trên nền tệp không có | sha256 khác; hai dòng còn chỗ giữ chỗ `<…>` |
| N2 | M2 | `git diff nền H -- docs/PROTOCOL_DA_PHIEN.md`: đúng một hunk, chỉ thêm đúng một dòng bằng văn bản 8.2, ngay sau dòng `ADR-0068` của §20. Ô thứ hai (cột quyết định) của dòng ấy bỏ mọi chuỗi khớp `ADR-[0-9]{4}`, `Q[1-6]` và `verdict_lop\.v1` thì không còn chữ số nào (`ADR-0048` mục *Con số chỉ có MỘT chỗ ở*) | hunk thứ hai; dòng xoá; văn bản khác 8.2; còn chữ số |
| N3 | M2 | `python .claude/dev/packet_loop.py doctrine-scan --root .` rc 0 trên H | rc khác 0 |
| N4 | M2 | `python .claude/dev/packet_loop.py adr-song --root .` rc 0 trên H; trên cây H bỏ dòng 8.2 thì rc khác 0 | rc khác 0 trên H; cây bỏ dòng vẫn rc 0 |
| N5 | M3 | `git diff nền H -- .claude/skills/soan-spec/SKILL.md`: đúng hai hunk; hunk một chỉ thêm ba dòng của 8.3 sau dòng 175; hunk hai thay đúng dòng 196 bằng dòng của 8.3 | hunk thứ ba; văn bản khác 8.3 |
| N6 | tất cả | Mục *Cưỡng chế* của ADR đúng tại H: `git show H:<tệp> \| grep -cE 'ADR-0069\|tran_dung_som\|verdict_lop'` cho 0 trên từng tệp trong sáu tệp được liệt kê | một tệp khác 0 |
| N7 | tất cả | `python3 scripts/tl.py doc-claims-check --strict --json` trên clone đầy đủ (không nông) của H: `"ok": true`, `flags` rỗng | một cờ |
| N8 | tất cả | `tl --selftest` N/N trên H | một ca đỏ |
| N9 | tất cả | `git diff --numstat nền H`: đúng 3 tệp của mục 5; tổng dòng thêm ≤ 450 | tệp thứ tư; tổng lớn hơn 450 ⇒ dừng trước review |
| N10 | tất cả | CI của PR trên H xanh, đo bằng check run; mọi check bắt buộc `conclusion: success` | một check bắt buộc `failure`, `cancelled` hay vắng |
| N11 | tất cả | `kiem-merge` bằng mã của master trên H in `ĐỦ ĐIỀU KIỆN MERGE trên <H>` | một dòng `THIẾU` |

## 10. `tran_*` và kích thước

- Kích thước ước tính: ADR khoảng 165 dòng, §20 một dòng, skill bốn dòng; tổng khoảng 170. Trần `ADR-0053`.
- Trần lời gọi Codex theo dòng khai `ADR-0055`.

## 11. `luat_dung`

- Điểm dừng theo protocol §12 và `ADR-0060` M1: không merge khi còn P0, P1, P2 mở; mỗi P3 đóng có bằng chứng hay được chủ kho miễn.
- Review đòi đổi chữ của ADR ⇒ revision mới của đặc tả và bản nháp; chủ kho duyệt băm lại (E5).
- Vượt 450 dòng ⇒ dừng trước review và tách tiếp theo quyết định chủ kho ngày 12-12-2026 (ADR một packet; §20 và skill một packet), ghi một mục sổ `khac` theo `ADR-0067`; không xin nâng trần `ADR-0053`.
- Trần lời gọi Codex xử lý theo `ADR-0055` đang áp dụng cho đặc tả này.
- E2 chỉ khi phiên thật sự thiếu quyền hay tài nguyên để làm việc tách (chẳng hạn không mở được Issue cho packet mới).
- Số `0069` bị packet khác lấy trước ⇒ revision mới đổi số trong bản nháp và đặc tả; chủ kho duyệt băm lại (E5).

## 12. `pham_vi_e`

Chạm **E5**: thêm ADR và sửa protocol. Chủ kho duyệt băm đặc tả, audit exact-H và merge. Không chạm E4. Không mã nên không cần ca Windows.

## 13. `hinh_dang_ke_thua`

`khong_ap_dung`.

## 14. `chua_do_duoc`

- N7 trên clone đầy đủ, N10, N11: cần clone đầy đủ, PR và CI.
- Số ADR còn trống lúc lấy lease.
- Dạng thân của các mục sổ `xet_lai_cach_lam` thật trên Issue cũ (YAML trần hay trong khối rào): chưa đọc được từ phiên soạn; Q6 của ADR nhận cả hai dạng.
