Bạn là reviewer MÃ độc lập (`openai_codex`), phiên mới, CHỈ ĐỌC workspace. Trả lời bằng tiếng Việt.
Áp `ADR-0060`, `ADR-0068`, `ADR-0069`, `ADR-0072` và `docs/PROTOCOL_DA_PHIEN.md` (§8, §8.3, §12, §13).

### Ràng buộc cách ly bắt buộc
- Workspace hiện tại là clone đầy đủ (`--is-shallow-repository == false`) đang checkout tại exact head `H = 85fa6d540cde77d614ddd7cdc14296c344bf3625` (nhánh `agent/wp2205-r1-g1-google_antigravity`, rẽ từ `base_sha` `B = baa4055aed0608cb75962eb6bda69140e8029e0d`).
- **TUYỆT ĐỐI KHÔNG** sửa, tạo hay xoá bất kỳ tệp nào bên trong workspace (kể cả tệp không theo dõi hoặc tệp bị gitignore; đặt `PYTHONDONTWRITEBYTECODE=1` hoặc `-B` khi gọi Python để không sinh `__pycache__` trong workspace). Mọi tệp nháp/thư mục thử nếu cần chỉ được đặt trong thư mục tạm hệ thống ngoài workspace rồi dọn sạch.
- Không commit, không push, không gọi mạng hay ghi lên GitHub.
- Chỉ ghi **duy nhất một tệp kết quả JSON `verdict_lop.v1`** tại đúng đường dẫn `{KET_QUA_FILE}` (nằm trong `--run-root` ngoài workspace do launcher cấp).

### Đối tượng review và nguồn đối chiếu có sẵn trong thư mục hỗ trợ ngoài workspace (`C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro`)
1. **Commit ứng viên `H`:** `85fa6d540cde77d614ddd7cdc14296c344bf3625` (`tree`: `e97b097cb52d21c428e29b2c761fcda4f2b8942b`, `parent` `B`: `baa4055aed0608cb75962eb6bda69140e8029e0d`).
2. **Đặc tả đã đóng băng (`wp2205 r1`, chủ kho duyệt đóng băng tại `#2205#issuecomment-8281061464`):**
   - Tệp bản sao nguyên byte đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/wp2205-r1.md` (hoặc đọc từ git object `773d4bc5a967b1c08e62cd0d75201aa7c314cd43:ops/specs/wp2205-r1.md` nếu ref có trong kho): `spec_sha256` = `"eea4873afae5dcf1bcb1e69979471939202a4f7a16a137b8a736eb6599ff431e"`.
3. **Bộ nghiệm thu đã đóng băng (`nghiem_thu.py`):**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/nghiem_thu.py`: `sha256` = `"7ebb044cc502cf5b8e98702342435a13f7929e0227ab610df4f772f5ff5a9800"`.
4. **Lease đang hiệu lực (`wp2205-r1-g1-google_antigravity`, bot đăng tại `#2205#issuecomment-8282553367`):**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/wp2205-r1-g1-google_antigravity.yaml` (`write_set`: `[".claude/dev/packet_loop_test.py"]`, `base_sha = start_from_sha = reviewed_sha_required = "baa4055aed0608cb75962eb6bda69140e8029e0d"`).
5. **Nhật ký đo nghiệm thu thực tế của Executor trên `(B, H)` thật:**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/evidence-a1-a4.txt` (gồm `sha256(nghiem_thu.py)`, `A1`, `A3 --cot B`, `A3 --cot T`, `A4`, và trọn đầu ra không cắt dòng của `A2`).
   - Lưu ý theo `ADR-0072` Q1–Q2: `A5` (`scripts/tl.py --selftest` trọn bộ) mang trạng thái `not_run` ở thời điểm review mã trước `approve`, và sẽ chạy trên đúng `H` ngay sau khi review mã đạt `approve` — theo `ADR-0072` Q2 đó **không** phải finding.

### Yêu cầu tự đo độc lập của Reviewer (Standards + Spec)
1. **Kiểm ranh giới `write_set`, băm đặc tả/công cụ và `A1`:**
   - Tự kiểm `sha256(C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/wp2205-r1.md)` == `eea4873afae5dcf1bcb1e69979471939202a4f7a16a137b8a736eb6599ff431e` và `sha256(C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/nghiem_thu.py)` == `7ebb044cc502cf5b8e98702342435a13f7929e0227ab610df4f772f5ff5a9800`.
   - Tự chạy `git rev-parse HEAD HEAD^{tree} HEAD^` và `git diff --raw --no-renames baa4055aed0608cb75962eb6bda69140e8029e0d 85fa6d540cde77d614ddd7cdc14296c344bf3625` cùng `git diff --numstat` và `git diff --check`: xác nhận chỉ chạm đúng `1` tệp `.claude/dev/packet_loop_test.py` (`+398/-21`, mode `100644`).
   - Tự chạy `python -X utf8 -B -W ignore "C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/nghiem_thu.py" a1 . baa4055aed0608cb75962eb6bda69140e8029e0d 85fa6d540cde77d614ddd7cdc14296c344bf3625` xác nhận `rc=0`.
2. **Kiểm đầy đủ kỹ thuật trên diff `B..H` của `.claude/dev/packet_loop_test.py`:**
   - Quét AST toàn bộ `.claude/dev/packet_loop_test.py` tại `H`: kiểm tra mọi điểm nạp lại `packet_loop_test.py` trong cùng tiến trình đều đã hoàn nguyên `os.environ` (và `sys.modules["wp1174_native_exact_h"]` ở `_carrier1174`) trên cả đường thành công lẫn đường ngoại lệ, đồng thời giữ cô lập cấu hình/danh tính Git bên trong lượt lồng.
   - Đọc kỹ từng biên `B1` (`case_dot_bien_test_khai_bao_chay_va_giet_dung_ca`), `B2` (`_legacy_main` + `BAM["_legacy_main"]` trong `case_cham2181_khoa` + mỏ neo `t2181_doi_chung_tu_dot_bien`), `B3` (`_carrier1174`), `B4` (`case_cham2181_dau_cuoi`) và khối `4` ca `cham2205_*` + `17` đột biến `t2205_*`: kiểm không có rò rỉ biến môi trường, không có ngoại lệ giàn bị tính nhầm thành `giết` thay vì `TÍN DỤNG GIẢ`, không có mỏ neo đột biến khớp `!= 1` chỗ.
   - Tự chạy các phép kiểm nhanh không làm bẩn workspace (`PYTHONDONTWRITEBYTECODE=1`):
     - `python -X utf8 -B -W ignore "C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro/nghiem_thu.py" a4 .` (`t100..t103` của `ops/ci_duong_nhanh_test.py`, `.claude/dev/idiom_py_test.py`, `packet_loop.py doctrine-scan`),
     - chạy trực tiếp `4` ca mới `cham2205_khai_bao`, `cham2205_dau_cuoi`, `cham2205_legacy_dot_bien`, `cham2205_carrier` và `cham2181_khoa` (hoặc `a3 . --cot T`), và kiểm `ruff` nếu có (`python -m ruff check --no-cache --select F .claude/dev/packet_loop_test.py`).

### Luật phân mức, ghi `{KET_QUA_FILE}` và dòng cuối stdout
- Mức `P0` tới `P3`; `approve` chỉ khi `0` finding `P0`, `P1`, `P2` còn mở.
- Mỗi finding (nếu có) phải mang `id` khớp `[A-Za-z0-9_.-]+` (ví dụ `M01`), `class_slug` ổn định khớp `^[a-z0-9]+(?:-[a-z0-9]+)*$`, `muc` (`P0`..`P3`), vị trí `tệp:dòng`, bằng chứng tự đo và hướng sửa; quét trọn cả lớp trước khi báo. Luôn in bảng lớp kể cả khi `0` finding.
- **BẮT BUỘC ghi tệp JSON `verdict_lop.v1`** (UTF-8, không BOM) vào đúng đường dẫn `{KET_QUA_FILE}` với đúng 12 khoá theo `ADR-0069` Q5:
  - `"schema"`: `"verdict_lop.v1"`
  - `"packet_id"`: `"wp2205"`
  - `"loai"`: `"ma"`
  - `"luot"`: `1`
  - `"doi_tuong"`: `"85fa6d540cde77d614ddd7cdc14296c344bf3625"`
  - `"luc"`: thời điểm UTC hiện tại dạng `"YYYY-MM-DDTHH:MM:SSZ"`
  - `"reviewer"`: `{"provider": "openai_codex", "model_family": "openai"}`
  - `"nguon"`: `"Codex offline code review wp2205 r1 g1 luot 1"`
  - `"ket_luan"`: `"approve"` hoặc `"changes_requested"`
  - `"findings"`: danh sách `[{"id": ..., "class_slug": ..., "muc": ...}]` (`[]` nếu `0` finding)
  - `"bang_lop"`: danh sách `[{"class_slug": ..., "finding_ids": [...], "trang_thai": "mo"|"dong", "muc_cao_nhat_con_mo": "P0"|...|"P3"|null}]` (`[]` nếu lượt 1 có `0` finding)
  - `"doi_chieu"`: `[]` (bắt buộc rỗng ở lượt 1 của `loai: "ma"`)
- Ngay sau khi ghi `{KET_QUA_FILE}`, tự chạy:
  1. `python -B .claude/dev/packet_loop.py kiem-verdict "{KET_QUA_FILE}"` → phải đạt `rc=0`.
  2. `git status --porcelain=v1 --untracked-files=all --ignored=matching` → workspace không có bất kỳ thay đổi nào do lượt review sinh ra.
- Dòng không rỗng **CUỐI CÙNG** trên stdout bắt buộc đúng nguyên văn một trong hai dòng:
  `KET_LUAN: approve`
  hoặc
  `KET_LUAN: changes_requested`
