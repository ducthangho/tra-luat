tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# Đặc tả packet · r7 (bổ sung) · Generator sinh instruction r5 kèm sổ tay: sổ tay cho hỏi chéo notebook khi không thấy

Trạng thái: dự thảo r7, bản sau review đặc tả lượt 7 (Antigravity approve bản `72fc8285…`, 6 P3, đã vá ở bản này; xem mục cuối). Bổ sung cho đặc tả đóng băng r6 (`ops/specs/wp1858-instr-r5-r6.md`, sha256 `019280bb115a8a7bdf34ca9878825e65dcbc29a312d5d79d648871f34be1c637`). Mọi mục của r6 GIỮ NGUYÊN hiệu lực, trừ đúng những chỗ r7 nêu dưới đây; chỗ nào r7 nói khác r6 thì r7 thắng. Chưa đóng băng, chưa cấp quyền thi công.

## packet_id · packet_issue
- `packet_id`: `wp1858-instr-r5` (không đổi); `NNNN` = `1858`.
- `packet_issue`: #1858.

## Vì sao có r7
- Ứng viên r6 `7a41b6eda23b412bf3b9b99ee0b9b05a9f45c9a1` (lease `wp1858-r6-g1-claude`, nhánh `agent/wp1858-r6-g1-claude`) qua review mã lượt 1 Antigravity: approve, 1 P2 `so-tay-mau-thuan-cross-notebook` (#1858 issuecomment-8020039154). Bảng công cụ Claude của sổ tay ghi "hỏi đúng notebook của project; không hỏi chéo dự phòng nhiều notebook", còn khối `manifest_fallback` mà M3 chèn vào mục Kho tra-luat hướng dẫn `cross_notebook_query` khi MISS. Mâu thuẫn nằm ở r6 (A2 khoá sổ tay từng byte, M3/A6 buộc chèn khối), không phải lỗi thi công.
- Chủ kho chọn (2026-12-24T04:26:29Z) "Sửa luôn bằng r7", rồi (04:30:42Z) "Hỏi chéo khi không thấy, bỏ xác nhận trên": sổ tay theo khối `manifest_fallback`, hỏi notebook của project trước, không thấy mới hỏi chéo.

## Base
- Điểm bắt đầu thi công: ứng viên r6 `7a41b6eda23b412bf3b9b99ee0b9b05a9f45c9a1` (tree `83a618461aec20034212e3a3a998ee50dd14f4c7`). Nhánh mới `agent/wp1858-r7-g1-claude` tách từ đúng SHA ấy; thêm MỘT commit.
- Nền so trần và nền merge là master `c0ee6eedbd9d1849a33d0104b75267175e5bb89b`, nền mà lease r6 dùng sau khi đo lại theo L5 (văn bản r6 ghi `6ed46e2c…`; lúc cấp lease r6 master đã tiến tới `c0ee6eed`, write set không đổi giữa hai SHA). Đo 2026-12-24T04:36Z: master `d6177c91…` không chạm tệp nào của write_set r6. Đo lại trước khi cấp lease (L5).
- Dòng khai trần đo lại 2026-12-24T04:36:29Z trên `origin/master` `d6177c913f37a143812fdd10368befe4bae08caa`, cùng ba phép như r6: với `d2e3052d…` (ADR-0055) và `8ab10079…` (ADR-0053), phép 1 rc 0, phép 2 rc 128, phép 3 rc 0 cho cả hai.

## Văn bản đóng băng thay cho sổ tay r6
- Thay `so-tay-r2.md` (sha256 `4103c230…`) bằng `ops/specs/wp1858/so-tay-r2.1.md`, sha256 `af0f0e0593677ef3a8252249a4cef509ac1d012d8eef0ba5a109de78c15c522a`. 103 dòng. 12.706 ký tự NFC. Khác so-tay-r2 đúng ba dòng (xem `so-tay-r2-r2.1.diff`):
  - dòng 1 và chuỗi trích ở dòng 5: `Phiên bản: so-tay-r2 (13/12/2026)` ⇒ `Phiên bản: so-tay-r2.1 (24/12/2026)`;
  - dòng 92, ô "Công cụ hiện dùng" của hàng "Định vị trên kho": `NotebookLM qua tra-luat (hỏi đúng notebook của project; không hỏi chéo dự phòng nhiều notebook)` ⇒ `NotebookLM qua tra-luat (hỏi notebook của project trước; không thấy, hoặc cần đối chiếu xuyên corpus, mới hỏi chéo theo thứ tự ở khối `manifest_fallback` của mục Kho tra-luat, ghi rõ kết quả lấy từ notebook nào)` (khớp điều kiện "MISS hoặc cần đối chiếu xuyên corpus" của cả hai nhánh `_manifest_fallback`).
- `templates/instruction_r5.md` không đổi (r5.2, `a200032c…`).

## write_set (r7, tính từ `7a41b6ed`)
1. `templates/so_tay_r5.md` — chỉ dòng 92 của mẫu đổi như trên; dòng 1, 5 vẫn là ô `{{PHIEN_BAN_SO_TAY}}`.
2. `scripts/test_fragments/wp1858_instr_r5.py` — A2 đối chiếu với so-tay-r2.1: `_SHA_SO_TAY` = `af0f0e05…522a`, chuỗi phiên bản khôi phục khi so = `Phiên bản: so-tay-r2.1 (24/12/2026)`, thông điệp lỗi nêu `so-tay-r2.1`; thêm ca A15 dưới đây; sửa hai P3 của review mã ở A13 (`test-a13-nhan-va-guard-nho`): điều kiện `s in (st, "")` thành `s in (st0, "")`, nhãn `(iv)` thành `bản sao tên ô dòng 5 ở dòng khác`.
3. `scripts/tl_test_fragments_bundled.py`, 4. `scripts/tl_test_fragments_bundled_2.py` — sinh lại bằng generator của kho; vẫn đủ hai mảnh, không có mảnh 3.
5. `RELEASE_MANIFEST.json` — tái sinh (băm tệp đổi; vẫn 190 tệp).
6. `changelog.d/wp-1858.md` — dòng nhãn ghi `r6/r7`; thêm một câu: sổ tay mẫu dựa trên so-tay-r2.1 (bản sinh ra vẫn mang `so-tay-r3/<profile>/v<VERSION>`), hỏi notebook của project trước, không thấy hoặc cần đối chiếu xuyên corpus mới hỏi chéo theo `manifest_fallback`. `CHANGELOG.md` giữ nhãn r6 (không mở rộng write set).

Không tệp nào khác của write_set r6 được đổi trong r7: `scripts/gen_instructions.py`, `scripts/tl_core/cli.py`, `scripts/tl_core/ops_misc.py`, `VERSION` (vẫn `1.36.72`, chưa land nên không bump lại), `scripts/tl.py`, `SKILL.md`, `CHANGELOG.md`, `references/golden/parser_surface.json`, `scripts/tl_selftest.py`. Cần đổi tệp nào ngoài sáu tệp trên ⇒ DỪNG và báo. Gộp lại so với `c0ee6eed` vẫn là 16 tệp của r6.

## nang_tran
Giữ `nang_tran` của r6: 17 tệp / 900 dòng thêm, đo `git diff --numstat c0ee6eed..HEAD` trên ứng viên r7. Ứng viên r6 đã 16 tệp / 758 dòng; ước r7 thêm 10–30 dòng. Vượt ⇒ dừng, hỏi lại theo **E1**.

## Mục tiêu đổi so với r6
- **M3** giữ nguyên như r6; mẫu sổ tay mới làm hàng "Định vị trên kho" khớp khối `manifest_fallback` mà M3 chèn. Câu mở đầu mục chèn không đổi.
- **M8**: không bump lại phiên bản; tái sinh manifest và bundle.

## Nghiệm thu đổi so với r6
| Ca | Nội dung | Kiểm | Đột biến phải làm đỏ |
|---|---|---|---|
| A2 (sửa) | Mẫu sổ tay đúng so-tay-r2.1 ngoài hai ô phiên bản | khôi phục hai ô thành `Phiên bản: so-tay-r2.1 (24/12/2026)` rồi so sha256 `af0f0e05…` | để lại câu cũ "không hỏi chéo dự phòng nhiều notebook" ⇒ đỏ; các đột biến A2 của r6 vẫn đỏ |
| A15 (mới) | Sổ tay sinh ra không tự mâu thuẫn về hỏi chéo | ca `r1858_so_tay_hoi_cheo`, thêm `("A15", …)` vào danh sách ca và docstring đầu fragment: với profile `vbqppl` và một profile khác (`kx_profile`), trên sổ tay sinh ra đã chuẩn hoá NFC: (i) bản `.lower()` không chứa `không hỏi chéo`; (ii) hàng bắt đầu `| Định vị trên kho |` chứa cả `hỏi notebook của project trước` và `manifest_fallback`; (iii) cắt đoạn từ dòng `### Kho tra-luat (Claude)` tới dòng `### ChatGPT (project trên ChatGPT)`, trong đoạn ấy có đúng một dòng `#### manifest_fallback`, và đoạn từ dòng ấy tới dòng `#### ` kế tiếp chứa `cross_notebook_query` | khôi phục dòng 92 cũ ⇒ (i), (ii) đỏ; bỏ khối `manifest_fallback` khỏi phần chèn ⇒ (iii) đỏ; dời khối ra ngoài mục Kho tra-luat ⇒ (iii) đỏ |
| A12 (sửa chữ) | Selftest đầy đủ | lệnh thật `python scripts/tl.py --selftest` (r6 ghi `selftest`), N/N trên Windows; CI Linux và Windows | — |
| A11 (sửa chữ) | Đầu ra cũ không đổi | băm khoá với chuỗi phiên bản nền `1.36.71` truyền tường minh (như ứng viên r6 đã làm), để bump không làm lệch | như r6 |
Các ca còn lại của r6 (A1, A3–A10, A13, A14, H-01) giữ nguyên và phải xanh.

## Executor và review
- Executor: Claude Code `claude-opus-5-6` qua subscription trên ASUS, như lệnh chủ kho cho gói này ("Opus 5.6 sub, agy review", "Cho chạy trên ASUS"). Reviewer mã: Antigravity `gemini-helium-high`, xét diff `7a41b6ed..ứng viên r7` và đủ đặc tả r6 + r7.
- Hook giám sát git trên ASUS chặn Executor commit (lượt r6); Executor không vòng qua hook. Commit và đẩy chỉ làm khi chủ kho cho.

## Lease
- Lease mới `wp1858-r7-g1-claude`, nhánh `agent/wp1858-r7-g1-claude`, `start_from_sha` `7a41b6ed…`, `base_sha` `c0ee6eed…`. `write_set` của tệp lease khai đủ 16 tệp của r6 (vì PR và cổng land so `base_sha..HEAD`); ràng buộc riêng của r7: commit `7a41b6ed..HEAD` chỉ chạm 6 tệp ở mục write_set trên, ghi ở `write_set_ghi_chu` và prompt Executor, phiên giữ gói đo lại trước review mã. Rút lease `wp1858-r6-g1-claude` ngay khi lease r7 được đăng (không để tự hết hạn). Nhánh `agent/wp1858-r6-g1-claude` giữ tới khi land, rồi xoá.

## P3 review mã r6 không sửa ở r7
`guard-cung-tep-windows`, `ghi-tep-tuan-tu`, `ruff-f821-version`, `test-coverage-phu-size-warn-va-check-fail`: để packet sau; trước merge cần dòng `mien_p3` của chủ kho theo ADR-0060 M1 nếu reviewer lượt r7 còn để mở. `a11-version-tuong-minh`, `spec-selftest-typo` xử lý bằng sửa chữ ở bảng nghiệm thu trên.

## Đối chiếu review đặc tả lượt 7 (bản `72fc8285…`, Antigravity approve, 6 P3)
| mã | mức | xử lý ở bản này |
|---|---|---|
| `so-tay-r21-thieu-ve-doi-chieu-xuyen-corpus` | P3 | dòng 92 thêm "hoặc cần đối chiếu xuyên corpus"; sổ tay đổi băm |
| `spec-r7-lech-ghi-chu-base-vs-r6` | P3 | ghi rõ nền `c0ee6eed` của lease r6 so với `6ed46e2c` trong văn bản r6; đo lại ba phép dòng khai trần |
| `lease-write-set-diff-scope` | P3 | tệp lease khai đủ 16 tệp; ràng buộc 6 tệp cho commit r7 |
| `a15-siet-cat-khoi-va-nfc-lower` | P3 | A15 chuẩn hoá NFC, `.lower()`, cắt đúng đoạn, kiểm `manifest_fallback` trên hàng |
| `changelog-va-nhan-r6-con-cu` | P3 | `changelog.d` ghi `r6/r7`; `CHANGELOG.md` giữ nguyên |
| `so-sanh-chuoi-phien-ban-sinh-ra` | P3 | `changelog.d` ghi bản sinh ra mang `so-tay-r3` dựa trên so-tay-r2.1 |

## chua_do_duoc
- Chưa đo kích thước bundle sau khi fragment thêm A15 (fragment r6 17.386 byte, xa ngưỡng 30.000).
- Chưa thử ô instruction của project ChatGPT với bản dài tới 8.000 ký tự (như r6).
