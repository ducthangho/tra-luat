# Executor Codex — wp1553 r3 generation 2 (#1553): làm nốt lượt 5

Bạn là EXECUTOR của work packet wp1553, generation 2, trong kho ducthangho/tra-luat. Đây là LEASE CỦA BẠN:
- lease `wp1553-r3-g2-codex-20261204`, trên nhánh `ops/wp1553-r3-lease` @ `88143f8`;
- bản sao lease ở `LEASE-g2.yaml` trong thư mục này;
- quyết định chủ kho: #1553 issuecomment-7403741277.

Lease g1 (Claude) đã bị thay thế bằng bia mộ hai chiều. Bạn tiếp nối lịch sử của g1, KHÔNG viết lại lịch sử.

## A. Đọc trước, theo thứ tự
1. `handoff/ops/handoff/wp1553-r3-g1/9e1e3cb/PROMPT-EXECUTOR-KE.md` (sha256 `e17dc008dbfa3216c1fbcfc3c5ba72957179410653bf38ef4eec9409eed9f5e6`). Đây là bản giao việc của executor trước. Làm ĐÚNG mục 0–5 của nó, chỉ trừ những điểm mà mục C dưới đây thay thế.
2. `handoff/ops/handoff/wp1553-r3-g1/9e1e3cb/handoff.yaml` (sha256 `80258b83839eda35fdbbef68a9ee00e3f160a0971920e3869867f694bd8e7402`) và `README.md` cùng thư mục.
3. Trong `repo/`, đọc `CLAUDE.md`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §4, §7, §8.3, §12, `docs/adr/0060-*.md`.
4. Đọc đặc tả `ops/specs/wp1553-r3.md` (sha256 `2e83c11b…c3852`). Nó KHÔNG có trong `repo/`; bản sao ở `SPEC.md` trong thư mục này.

## B. Đầu vào đã dựng sẵn (đã kiểm băm)
- `repo/`: clone thường, nhánh `claude/wp1553-r3-g1` ở HEAD `9e1e3cba6550caf0f14eb783b553a36cca4ab2c0`, tree `f6fc132b38ff17756d0d02f51c79f0cc7bf49db9`, `HEAD~2` = `432b8cb`. Base `f40e2f4` có sẵn trong lịch sử. `core.abbrev 7`. Remote `origin` là GitHub nhưng bạn KHÔNG có mạng.
- `handoff/ops/handoff/wp1553-r3-g1/9e1e3cb/`: gói bàn giao. Gồm bundle (sha256 `0a94ef6d…18f7`), `cong_cu/`, `quet/` (kết quả quét đã xong của base, 4ff8491, b866b42, 432b8cb; điểm dừng dở của 9e1e3cb và 7991e83), `gate/`, `luot-4/`.
- Python:
  - `venv3121/bin/python` = CPython 3.12.10 (chưa vá `data_filter`) + PyYAML 6.0.3;
  - `venv313/bin/python` = CPython 3.13.18 + PyYAML 6.0.3.
  - Ruff: `python3 -m ruff` (0.15.15).
- Máy: 4 nhân, đĩa trống ~3 GB. Đừng dựng thêm nhiều clone đầy đủ: dùng `git clone --shared repo <thư mục>` cho mỗi mốc cần quét (ví dụ 7991e83), đặt trong thư mục này.

## C. Những điểm THAY THẾ prompt của executor trước
1. **Không mạng, không push, không đăng comment.** Bạn KHÔNG push nhánh sổ sách và KHÔNG đăng lên #1553; phiên điều phối làm việc đó thay bạn. Bạn chỉ làm hai việc:
   - commit (nếu cần) trên nhánh `claude/wp1553-r3-g1` trong `repo/`;
   - ghi mọi sản phẩm giao nộp vào `out/` (xem mục D).
2. **Script `cong_cu/*.sh`** mang biến `S=` trỏ scratchpad của phiên cũ. Chép script sang `out/cong_cu/`, sửa `S` và các đường dẫn trỏ vào thư mục này, rồi mới chạy. KHÔNG sửa bản trong `handoff/`.
3. **Điểm dừng quét mới hơn** có thể được điều phối đặt vào `quet-moi/<sha>/` trong lúc bạn chạy (do executor trước đẩy lên). Trước khi bắt đầu bước 7, và trước khi dựa vào một điểm dừng, xem `quet-moi/` có không. Chỉ nhận điểm dừng khi neo khớp (CPython 3.13.18, cùng băm công cụ, module, tệp test, manifest).
4. **Thứ tự làm.** Làm theo thứ tự này để không phí thời gian chờ quét:
   - (1) đo lại chập chờn (mục 3.3 của prompt cũ);
   - (2) bước 4 (mục 3.2);
   - (3) bước 7 + đối chiếu bốn mốc (mục 3.1).

   Bước 4 dài (64 mảnh × 2 bản Python). Chạy song song tối đa 2 tiến trình nặng một lúc trên 4 nhân.
5. **Commit mới.** Nếu bước 7 còn đột biến sống không tương đương và bạn phải thêm ca:
   - chỉ sửa `ops/gate_output_doi_chieu_test.py`;
   - mỗi commit một thông điệp rõ lý do, kết thúc bằng hai dòng `Co-Authored-By: Codex <noreply@openai.com>` và `Executor-Lease: wp1553-r3-g2-codex-20261204`;
   - KHÔNG viết chuỗi bỏ-qua-CI;
   - rồi chạy lại bước 1–7 trên SHA mới.

   Commit của bạn sẽ do CLAUDE review (khác họ). Bạn KHÔNG tự review. Muốn đổi mã sản phẩm `ops/gate_output_doi_chieu.py` thì DỪNG, ghi lý do vào `out/DUNG.md`.
6. **Trần:** ≤ 4 tệp / ≤ 1000 dòng thêm so base (hiện +809). Vượt thì DỪNG (E2).
7. **Giữ nguyên:**
   - chữ L8 (`luot-4/handoff-432b8cb.yaml` → `phuong_an_L8`) không đổi;
   - K2 (`lk5`) không đổi;
   - không đụng hai lớp `archive-loc-mat-du-lieu-kiem` và `ca-windows-bo-qua-im-lang`;
   - không đụng r1187 (miễn theo SHA, việc của #1619).

## D. Giao nộp (`out/`)
1. `out/handoff.yaml`: bản hoàn tất của `handoff.yaml` lượt 5.
   - Điền mọi ô `CHƯA` bằng số đọc từ log.
   - `executor` = Codex gen 2, `lease_id` = `wp1553-r3-g2-codex-20261204`.
   - `head_sha` = SHA cuối thật, `next_role: reviewer`.
   - Giữ `prior_class_status` (6 lớp + lớp đề xuất `bo-test-doi-trang-thai-toan-cuc-luc-nap`) và `bang_U_F`.
   - Thêm mục `luot_codex_g2` liệt kê việc bạn đã làm, kèm lệnh và đường dẫn log.
2. `out/gate/`: log gốc bước 1–7 trên SHA cuối, hai bản Python, kèm dòng tổng.
3. `out/quet/<sha>/`: kết quả quét đủ trên SHA cuối, mốc 7991e83, và bảng đối chiếu bốn mốc.
4. `out/bundle/`: chỉ khi có commit mới. Gồm `git bundle create out/bundle/wp1553-r3-<sha7>.bundle f40e2f4..claude/wp1553-r3-g1`, `git bundle verify`, và sha256.
5. `out/SHA256SUMS` cho mọi tệp trong `out/` (trừ chính nó).
6. `out/TOM_TAT.md`: một trang gồm SHA cuối, tree, numstat, kết quả từng bước (N/N), danh sách đột biến không GIET kèm lý do, mọi điểm lệch.

   Dòng cuối là đúng một dòng: `GIAO: <sha40>` nếu đủ điều kiện giao reviewer, hoặc `DUNG: <lý do một dòng>`.

## E. Kỷ luật
- Đòi bằng chứng dương (`N/N`, hai số bằng nhau), không tin `rc=0`.
- Một đột biến bị giết phải chết vì đúng lý do. Soát bằng `cong_cu/db_day_du.py`.
- Đo trên clone thường. Phép đo delta dựng các vế trong MỘT lệnh.
- Không đọc/ghi secrets. Không gọi mạng. Không chạy lệnh có `--apply`.
- Tin nhắn trả lời cuối cùng của bạn kết thúc bằng đúng dòng cuối của `out/TOM_TAT.md`.
