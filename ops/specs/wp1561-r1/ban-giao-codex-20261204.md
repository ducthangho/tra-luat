# Bàn giao cho Codex — hai việc tồn sau wp1561 (04-12-2026)

Quyết định của chủ kho (phiên điều phối wp1561, 2026-12-04 ~08:1xZ): *"2 việc sau chuyển sang codex làm, đóng gói kèm"*.
Tệp này là GÓI DỮ LIỆU, không cấp việc. Thứ giao việc là Packet Issue + lease còn hiệu lực (`docs/PROTOCOL_DA_PHIEN.md`
§3.2, §4, §7). Phiên điều phối Mission #1172 cấp lease; executor Codex chỉ bắt đầu khi lease đã đăng.

---

## Việc 1 — #1544: `wp1174_admission_*` đỏ trên `windows-latest` ("journal Packet path")

**Hiện trạng đo được (04-12):**
- Đỏ lại ở run `ci.yml` workflow_dispatch 47265753806 trên master `764b59d` (chủ kho gọi 04:19Z): mảnh
  `gate-packet-loop-manh (windows-latest, 0)` — `ĐỎ wp1174_admission_valid: valid fixture rejected: WP1174 UNKNOWN: journal Packet path`
  (cùng `wp1174_admission_wrong_scope`); mảnh 14 có thêm `ĐỎ wp1315_pending_exhausted_budget: … unsupported native operating system`.
  Cùng họ mảnh đỏ ở 47140816752 (`claude/wp1547-r2` bc625b4) và 47265750699 (`agent/wp1521-r5-g2-codex` f670b33).
- Đặc tả r1 có sẵn: `ops/specs/wp1544.md` @ `refs/heads/ops/wp1544-spec@b3f132d14c9162438c57c575ae2478690f1b3fd2`,
  sha256 `7c9fe280b2d22a2350d6f79ab173b3762f298e112607fd23a38e51ce5f929f56`. Nguyên nhân đã đo: fixture `_a1174` trộn
  `c.tmp.resolve()` với `c.tmp` chưa resolve; runner Windows có TEMP dạng 8.3. Chốt sản phẩm đúng, không sửa `packet_loop.py`.
- Lease r1 (executor claude) đã hết hạn từ 26-11. Nhánh `agent/wp1544-r1-g1-claude` @ `72d5473` có bản làm (+32/−5
  `packet_loop_test.py`), **chưa review, chưa PR**, base cũ `1a7c524`.
- Ca `wp1315_pending_exhausted_budget` ("unsupported native operating system") NẰM NGOÀI đặc tả r1 — cần r2 hoặc nợ riêng.

**Đề xuất cho Mission:** soạn `wp1544-r2.md` (executor `codex`, reviewer `claude` chỉ đọc), base = master hiện tại.
Phạm vi: M1–M3 của r1 (có thể lấy `72d5473` làm điểm tham chiếu, executor phải tự đo lại) + quyết định về
`wp1315_pending_exhausted_budget` (gộp hay tách). Write set `.claude/dev/packet_loop_test.py` (+ đặc tả).
Bắt buộc lượt Windows thật (máy `tra-luat-win` hoặc `ci.yml` `runner_set=windows-only`): ca mới chỉ đo được trên Windows.
Đột biến trong `.claude/dev/**` ⇒ M9 `full_mutant_audit` bắt buộc.

## Việc 2 — #1630: `NO-CI-DANG-KY-SUBPROCESS-ENCODING`

**Hiện trạng đo được:** `.claude/dev/ci_dang_ky_test.py --chay` trên Windows không UTF-8 mode (`utf8_mode=0`, cp1252) sập ở
`phan_chung`, ca `p661-M4-main-do-truoc-khi-chay`: tiến trình con chế độ văn bản không đặt `encoding` ⇒ `UnicodeDecodeError
'charmap' … 0x90` ⇒ `_r.stdout` None ⇒ `TypeError`. Đỏ sẵn, delta 0 so với B `f40e2f4` (log trùng từng byte, sha256
`b112f626…`). CI không thấy vì đặt `PYTHONUTF8=1`. Hiện vật: `ops/specs/wp1561-r1/src-reviews/windows/` trên nhánh này
(commit `2447bc5`). Chi tiết đủ trong thân #1630.

**Đề xuất cho Mission:** packet mới, đặc tả đóng băng trước (chưa có). Vá THEO LỚP như wp1561 (RV1-F01/RV2-F01): rà MỌI
điểm sinh tiến trình con chế độ văn bản trong `.claude/dev/ci_dang_ky_test.py`, đặt `encoding="utf-8"` hoặc ép
`PYTHONUTF8=1` cho con, kèm ca đo dưới locale không UTF-8 thật (`localedef` cp1252/cp1258 vào LOCPATH riêng — cách
reviewer wp1561 lượt 2–3 đã làm) và đột biến gỡ từng chốt. Bắt buộc lượt Windows thật `utf8_mode=0`. Đột biến trong
`.claude/dev/**` ⇒ M9 bắt buộc.

## Khuôn prompt executor Codex
Dùng `ops/prompts/wp1561-r5-g3-codex.txt` trên nhánh này làm khuôn (lựa chọn A: Codex sửa, không commit; điều phối đo
diff sha rồi commit kèm trailer Codex). Review mã: Claude `claude -p` chỉ đọc, trust từng thư mục review do chủ kho cấp.

## Nợ khác (đã có chủ)
`NO-1561-ANH-CHUP-TIEN-DO` (successor L5–L8 của #1561) — Mission #1172 đã đăng ký; không thuộc gói này.
