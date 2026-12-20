# Handoff #1806 K4-KET-QUA-TAI-LIEU-VA-M07 — chuyển sang Codex executor, Antigravity reviewer

Viết 2026-12-20 ~06:45Z bởi phiên Claude `session_015GtxraFkPSaDHtQF83oYdM` theo yêu cầu chủ kho: "Đóng gói và cho tôi
prompt để chuyển chạy sang codex. Codex executor, agy reviewer". Handoff không cấp việc (protocol §7); thứ giao việc là
Issue #1806 cộng lease, mà lease CHƯA cấp.

## 1. Định danh và nơi tìm

- Issue: https://github.com/ducthangho/tra-luat/issues/1806 (kế nhiệm #1695, đã đóng).
- Nền: `origin/master` `deda408bd3a2056063ca2eacb62d7a9d11852971` (merge PR #1805 của #1695). Đo lại trước mọi bước công bố.
- Mọi tệp dưới đây nằm trên nhánh `claude/adoring-sagan-5k1x7q` (nhánh của PR nháp #1763, chưa vào master), commit
  `ccc0845553bdc3a1105746fcab7ef11d0764a3ad` trở về sau. Thứ định danh tệp là BĂM, không phải tên nhánh: tìm ở `master`
  trước, chưa thấy thì `git fetch origin claude/adoring-sagan-5k1x7q`.
  - Đặc tả r1 `ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07-r1.md` sha256 `f8c2380e7ab5ed6032d0e49d0d08a730a15a557efbb6b5ec19fc39d6fb932b9a`.
  - Đặc tả r2 `ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07-r2.md` sha256 `cf294396baa495c16c4f4314e0a1a802250b8451a19f9227a05afe8772b5d6c4` (commit `0e4deae`).
  - Bằng chứng r2 `ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07/bang-chung/` (băm ở §8.1 của r2).
  - Review: `ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07/review/dac_ta-1-antigravity/`, `dac_ta-2-antigravity/` (VERDICT.md,
    PROMPT.md, run.json) và `review/verdict_lop/dac_ta-1.json`, `dac_ta-2.json`.
- Nguồn nợ: M8 #1695 issuecomment-7880879628; nợ ngoài packet đã đóng ở #1695 issuecomment-7881053866 và -7881980082
  (dọn nhánh, lỗi thứ 7, Windows M3 và `full_mutant_audit` của `deda408` đều xong).
- Verdict review mã lượt 4 của #1695 (nguồn M07): tag `luu-tru/wp1695-r4-lease-hoso`,
  `ops/specs/K4-VERDICT-CO-BAM/review/ma-4-antigravity/VERDICT.md`; tám `verdict_lop` ở `.../review/verdict_lop/`.

## 2. Trạng thái

| bước | trạng thái |
|---|---|
| Quyết định Q1–Q11 | chủ kho chọn theo khuyến nghị (ghi trong r2 đầu tệp) |
| Đặc tả r1 → review lượt 1 | `changes_requested` 4 P1, 3 P2, 1 P3 (run `f2bfd246`) |
| Đặc tả r2 → review lượt 2 | `changes_requested`: S01–S03, S06–S08 ĐÃ VÁ THẬT; S04 (P2) VÁ HỜ; S05 (P3) VÁ SINH LỖI MỚI (run `13f44dc8`) |
| Trục revision đặc tả `ADR-0069` Q2 | đã dùng 2/3. r3 là revision cuối; r3 không approve thì THU HẸP (Q3 mục 1: chỉ bỏ, không thêm `muc_tieu`) hoặc tách |
| Duyệt băm, lease, thi công | CHƯA |

## 3. Bảng lớp đến nay (đếm `ADR-0069` Q3 kế thừa + Q4)

| lớp | lần | sổ `xet_lai_cach_lam` |
|---|---|---|
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **4** (kế thừa 2; dac_ta-1; dac_ta-2) | #1806 -7881326718 (lần 3), -7881976317 (lần 4). **Lần 5 = dừng cứng, tách** |
| `tuong-thich-windows-ca-va-dot-bien-launcher` | 3 (kế thừa 2; dac_ta-1), đã đóng ở dac_ta-2 | -7881326624 |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | 3 (kế thừa 2; dac_ta-1), đã đóng ở dac_ta-2 | -7881326831 |
| `sai-luat-luat-dung-va-ma-e` | 2 (dac_ta-1, dac_ta-2; không kế thừa) | lần 3 ⇒ sổ |
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`, `hop-dong-duong-dan-va-toctou-ket-qua` | kế thừa 2, chưa xuất hiện ở #1806 | lần kế tiếp là 3 ⇒ sổ |

## 4. Việc kế tiếp: soạn r3 theo mục sổ -7881976317

Gốc của S04: dùng khớp chuỗi để đo NGHĨA văn xuôi tiếng Việt. Không tập mẫu hữu hạn nào đóng cả hai chiều (lượt 2 đo 5
văn bản đảo nghĩa vẫn đạt, 6 câu đúng đỏ oan). Cách làm r3:

1. **Máy chỉ đo CẤU TRÚC** (thay D1, bỏ hẳn D2):
   - tiêu đề nguyên văn `` ### `{KET_QUA_FILE}` — tệp kết quả của lượt, có băm ``, đứng ngay sau mục `{PROMPT_FILE}`;
   - cắt mục và tách đoạn phải BỎ QUA khối rào ``` (dòng `#` trong khối mã không phải tiêu đề) — lỗi FP5 lượt 2;
   - đúng năm gạch đầu dòng trạng thái, mỗi gạch bắt đầu bằng đúng một trong `khong_chay` `co` `vang` `khong_hop_le`
     `khong_doc_duoc`, không trùng, không thiếu;
   - đủ bốn tên khoá `ket_qua_tep` `ket_qua_sha256` `ket_qua_byte` `ket_qua_trang_thai`;
   - một khối mã ví dụ chứa cả `--offline-run-json` lẫn `--offline-ket-qua`;
   - S1 tương tự: đoạn liền sau mốc chứa `verdict_lop.v1`, `{KET_QUA_FILE}`, `--offline-run-json`, `--offline-ket-qua`,
     `docs/GOI_AGENT_DA_NEN.md` (chuỗi kỹ thuật, không câu văn).
   Mỗi tiêu chí kèm đột biến làm đỏ, và đột biến "đổi từ đệm / ngắt dòng lại / thêm dòng `#` trong khối mã" phải giữ xanh.
2. **Nghĩa từng câu là tiêu chí đọc của reviewer**: bảng đối chiếu từng gạch của §3 mục 3 (r2) với câu tương ứng trong
   tài liệu, reviewer tự đặt phản chứng. Ghi thẳng ở `chua_do_duoc` theo L3 rằng máy không đo nghĩa.
3. **Vá S05 (P3)**: §10 dẫn `ADR-0069` Q2–Q4 bằng tên, KHÔNG chép con số ngưỡng ("lần ba", "lần năm"); E2 về Windows
   chỉ là "ca đỏ thuộc tệp trong `write_set`" theo `ADR-0060` M3(c), không phải "ca đỏ trên Windows".
4. **Bằng chứng tự tái lập**: thêm bản nháp đoạn `.claude/skills/cross-review/SKILL.md` vào `bang-chung/` (lượt 2 thiếu);
   cập nhật `kiem_tai_lieu.py` và `dot_bien_tai_lieu.py` theo mục 1; chạy lại toàn bộ §8.2 trên nền `deda408` và bản nháp,
   ghi số mới với giờ đo.
5. Giữ nguyên phần đã VÁ THẬT: ca M07 (`bang-chung/ca_nhap.py`, bốn đột biến `r1806_*` thẻ `posix`), §3 mục 3, §4, §12.
   Chú ý reviewer lượt 2: thêm bốn mục `DOT_BIEN` thì diff là +102 dòng (không phải +85), vẫn dưới trần `ADR-0053`.
6. Commit r3 và bằng chứng, chạy review Antigravity lượt 3 (§5). Approve ⇒ báo chủ kho duyệt băm (E2). Không approve ⇒
   xét `ADR-0069` Q3/Q4 (lớp nào lên lần 5 thì dừng cứng và tách), ghi sổ, báo chủ kho kèm phương án.

## 5. Cách gọi reviewer Antigravity (đã chạy được trong phiên cloud)

Dựng thư mục review `R` (ngoài kho): `SPEC.md` (r3), `SPEC_R2.md`, `VERDICT_DAC_TA_2.md`, `dac_ta-2.json`, `bang-chung/`,
`VERDICT_MA_4_1695.md`, `verdict_lop_1695/`, `cay-kho/` (clone đầy đủ, checkout `deda408`), `out/`. Prompt mẫu: lấy
`review/dac_ta-2-antigravity/PROMPT.md`, đổi số lượt, băm, đối chiếu lượt trước (S04, S05 của lượt 2), tệp ra
`out/dac_ta-3.json` với `kiem-verdict out/dac_ta-3.json --truoc dac_ta-2.json`. Rồi:

```
H=$(sha256sum $R/PROMPT.md | cut -d' ' -f1)
python .claude/dev/launcher.py run --workspace $R/cay-kho \
  --expected-root-commit 394e93468fc8d84ec20938e6df8fb7ab72b2cc37 \
  --expected-head deda408bd3a2056063ca2eacb62d7a9d11852971 \
  --prompt-file $R/PROMPT.md --expected-prompt-sha256 $H \
  --run-root $R/runs --name review-dac-ta-1806-l3 --agent khong -- \
  python3 scripts/tl.py agent-creds-exec --gemini -- \
  agy -p "Đọc và làm đúng theo tệp {PROMPT_FILE}. Thư mục làm việc (chứa SPEC.md, cay-kho/, bang-chung/, out/) là: $R" \
  --model gemini-4-neon-xhigh --add-dir $R --dangerously-skip-permissions --output-format json
```

Ghi chú đã đo: `--dangerously-skip-permissions` bắt buộc để `agy -p` chạy lệnh shell (chỉ dùng trên bản sao); lượt đặc tả
mất 13–17 phút; `kiem-verdict` chạy bằng `packet_loop.py` của `origin/master`. `launcher.py run` cho con `stdin=DEVNULL`,
nên prompt phải là đối số hay tệp, không qua stdin; với `codex` phải truyền đường dẫn đã resolve (CLAUDE.md).

## 6. Quy tắc phiên (đã học ở #1695, #1806)

- Ghi sổ `uy_quyen_quyet_dinh.v1`: quyết định của chủ kho là `vai: uy_quyen`; `xet_lai_cach_lam` do phiên quyết.
- Chạy `kiem-merge`, `kiem-dong-wp` bằng `packet_loop.py` của `origin/master` trong worktree detached.
- Trước `ai-dang-giu`: `git fetch --prune origin '+refs/heads/*:refs/remotes/origin/*'` (lỗi #1695: ref cũ không prune
  làm bia mộ tạo lại nhánh đã xoá).
- Không sửa tệp trong worktree đang chạy bộ thử (lỗi thứ 7 của #1695 do chính việc ấy).
- Chỉ merge khi chủ kho duyệt neo SHA trong chat. PR luôn nháp. Không viết chuỗi bỏ-qua-CI trong commit.
- Đếm lời gọi Codex trước mỗi lời gọi theo dòng khai `ADR-0055` của đặc tả (Codex ở đây là executor, không phải reviewer;
  reviewer là Antigravity).

## 7. Việc còn treo ngoài #1806

- PR nháp #1763 (nhánh `claude/adoring-sagan-5k1x7q`): mọi commit đặc tả/review #1806 đang nằm trên nhánh này. Executor mới
  không đẩy vào nhánh ấy; dùng nhánh được chủ kho cho phép khi cấp lease (đặc tả r2 §13 dự kiến
  `ops/lease-k4-ket-qua-tai-lieu-va-m07-r2-g1-claude` và `agent/...-r2-g1-claude`; với Codex nên đổi hậu tố `-codex` và
  theo revision cuối khi cấp).
- Phiên Claude cũ còn hẹn kiểm an toàn #1763 lúc 10:11Z (trigger `trig_01Cj1aP1KRyGRUMDXTSv7CC5`).
