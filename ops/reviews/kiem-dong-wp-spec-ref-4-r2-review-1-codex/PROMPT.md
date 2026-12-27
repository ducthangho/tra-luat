# Review mã offline — packet `kiem-dong-wp-spec-ref-4` revision 2, lượt 1

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

## Đối tượng
- Kho: ducthangho/tra-luat. Bản làm việc ở `./clone` (thư mục hiện tại là thư mục cha của nó), detached tại
  **H = `16771de3aa0cc7fce72bf54e229d0a98b8db7f94`**. Kiểm `git -C clone rev-parse HEAD` bằng H trước khi làm gì; lệch thì dừng.
- Nền thực dùng: `origin/master` = `5ffa0ac99a422550e68fe8f741a25913b918bb5d`; `continuation_base` của đặc tả là
  `208b803df8d413d38f8573ee4e435879140b2f1f` (tổ tiên của nền). Diff cần review: `git -C clone diff 5ffa0ac..H`
  (một commit, hai tệp `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`).
- Đặc tả đóng băng: `./spec.md` (bản sao của `ops/specs/kiem-dong-wp-spec-ref-4-r2.md` tại commit `9d3414b` nhánh
  `ops/kiem-dong-wp-spec-ref-4-spec-r1`, sha256 `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51`).
  Kiểm băm `sha256sum spec.md` trước. Đặc tả là nguồn sự thật cho Q1–Q4 và N1–N5.
- Review Class `sensitive`. Write set chỉ hai tệp trên. Bộ thu tham chiếu: `clone/ops/kiem_dong_wp_gate.py` (`doc_dac_ta`,
  `doc_blob`), không đổi trong diff này.

## Việc phải làm
1. Đối chiếu `_kiem_spec_ref` với Q1 (từng bước 1–5, thứ tự, mã lý do) và với `doc_dac_ta`/`doc_blob` của bộ thu; Q2 (vị trí trong
   khối D4, độc lập với phép kiểm lease, dòng `D4 spec_ref:`); Q3, Q4 (không đổi bộ thu, không chuyển tiếp). Tìm mọi chỗ lệch
   ngữ nghĩa giữa hai bên, kể cả ngoại lệ có thể ném ra D4.
2. Kiểm test có đạt N1 và N2 đúng nguyên văn đặc tả không (từng ý tối thiểu của N1; mỗi bước 1–5 có hàng bác, mỗi tập giá trị
   nhận có hàng nhận; cặp hàng NUL; ánh xạ ngoại lệ; báo riêng ngoại lệ bất ngờ). Chạy các ca mới thật:
   ```
   cd clone && PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
   import sys, tempfile; from pathlib import Path
   sys.path.insert(0, ".claude/dev"); import packet_loop_test as T
   k = T.chay_suite(T.CANONICAL, Path(tempfile.mkdtemp()), {n for n, _ in T.CASES if n.startswith("sr1985")})
   [print(n, "OK" if v is None else f"DO {type(v).__name__}: {v}") for n, v in k.items()]
   PY
   ```
   `chay_suite(script, tmp, chi_chay)` chạy các ca trên `script` bất kỳ (một bản sao đã đột biến của `packet_loop.py` đặt cạnh
   `launcher.py` của cây — chép cả thư mục `.claude/dev` sang thư mục tạm rồi sửa bản sao, KHÔNG sửa tệp trong `clone`).
   Kết quả `str` = ca đỏ do assertion/ngoại lệ thường (giết); kiểu `_TinDungGia` = ca đỏ vì fixture/CLI sập (KHÔNG tính giết).
3. **N3 nghĩa vụ 1 (bắt buộc, đây là phần chính của lượt này):** tự xác định phạm vi đột biến trên Q1–Q2 trong `_kiem_spec_ref`
   và dòng gọi trong `cmd_kiem_dong_wp`, tự dựng, chạy trên test thật ở đúng H. Ghi trong VERDICT một bảng, mỗi đột biến một hàng:
   nguyên bản · biến thể · ca phân biệt (tên ca đỏ) · kết quả (giết / sống / tín dụng giả / chưa đo được) · đối chứng (bản không
   đột biến cùng ca xanh). Chỉ tính giết khi assertion của một ca có tên đỏ; ngoại lệ chưa bắt, rc khác 0/12, chết trước D4 không
   tính. Mỗi đột biến sống/tín dụng giả/chưa đo được phải có kết luận xử lý (finding cần vá, hay đề xuất trình chủ kho miễn).
   Tối thiểu nên thử: bỏ từng vế điều kiện của bước 1, 2 (từng điều kiện con của `_duong_sach`), 3 (regex, `type is str`,
   check-ref-format, tập rc nhận), 4 (giá trị mặc định của `get`), 5 (`cat-file -t`, `rc == 0` của ls-tree, `len(muc) == 1`,
   mode, rc của `cat-file blob`, so băm); đảo thứ tự hai bước kề nhau; đổi mã lý do; bỏ/di chuyển dòng gọi trong D4 (ra ngoài
   `if not sai:`, gộp vào điều kiện lease cũ bằng `elif`); trả `None` thay cho `KHÔNG ĐO ĐƯỢC`.
   Lưu ý an toàn nội dung: mọi đầu vào đường dẫn bất thường đã có sẵn trong bảng `_SR_BANG`; đừng tự soạn chuỗi dựng đường dẫn
   thoát cây thư mục. Hướng nào cần đầu vào kiểu ấy thì mô tả bằng lời trong VERDICT.
4. N4: `python3 -m ruff check --select F --output-format json` trên hai tệp, so đa tập `(code, filename, message)` của H với
   `5ffa0ac` và với `208b803` (chú ý: master thêm dòng trước vị trí sửa nên số dòng trong thông báo F811 có thể dịch; nói rõ bạn
   kết luận gì). Dùng `python3 -m ruff` (0.17.8), không dùng `ruff` trần.
5. Phạm vi Windows (M3, N5): chỉ phân loại theo đúng thứ tự M3 của ADR-0060 (`clone/docs/adr/0060-*.md`); lượt Windows sẽ chạy riêng.

## Đầu ra
- Ghi `./out/VERDICT.md` TĂNG DẦN (ghi từng mục ngay khi xong). Gồm: kết luận, findings (id, class_slug, mức, mô tả, bằng chứng
  tự đo, cách vá đề xuất), bảng lớp, bảng đột biến N3, kết quả N1/N2/N4, phân loại M3.
- Ghi bản ghi `verdict_lop.v1` (JSON) vào `{KET_QUA_FILE}` với: `schema`="verdict_lop.v1", `packet_id`="kiem-dong-wp-spec-ref-4",
  `loai`="ma", `luot`=1, `doi_tuong`=H (40 hex), `luc`=UTC `YYYY-MM-DDTHH:MM:SSZ`, `reviewer`={"provider":"openai_codex",
  "model_family":"openai"}, `nguon`="out/VERDICT.md", `ket_luan` ∈ approve/changes_requested/blocked, `findings`=[{id, class_slug,
  muc}], `bang_lop`=[{class_slug, finding_ids, trang_thai "mo"/"dong", muc_cao_nhat_con_mo}], `doi_chieu`=[] (lượt 1). Tự kiểm bằng
  `python3 clone/.claude/dev/packet_loop.py kiem-verdict {KET_QUA_FILE}` trước khi kết thúc (rc phải 0).
- Không sửa tệp nào trong `clone`, không push, không gọi mạng ngoài những gì test tự làm.
