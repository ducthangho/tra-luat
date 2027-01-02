Bạn là reviewer MÃ độc lập (`openai_codex`), phiên mới, CHỈ ĐỌC workspace, thực hiện lượt review mã thứ `2` (`loai: "ma"`, `luot: 2`) của `wp2205`. Trả lời bằng tiếng Việt.
Áp `ADR-0060`, `ADR-0068`, `ADR-0069`, `ADR-0072` và `docs/PROTOCOL_DA_PHIEN.md` (§8, §8.3, §12, §13).

### Ràng buộc cách ly bắt buộc
- Workspace hiện tại là clone đầy đủ (`--is-shallow-repository == false`) đang checkout tại exact head `H = f0b861bbca0b337ea10e0c01dbee50ac2242775a` (nhánh `agent/wp2205-r2-g2-google_antigravity`, rẽ từ `base_sha` `B = 9fa3d8521efab83263d13ea6df6efa799e5373a3`).
- **TUYỆT ĐỐI KHÔNG** sửa, tạo hay xoá bất kỳ tệp nào bên trong workspace (kể cả tệp không theo dõi hoặc tệp bị gitignore; luôn dùng `-B` hoặc `PYTHONDONTWRITEBYTECODE=1` khi gọi Python để không sinh `.pyc` trong workspace). Mọi thư mục thử nếu cần chỉ đặt ở thư mục tạm hệ thống ngoài workspace rồi dọn sạch.
- Không commit, không push, không gọi mạng hay ghi lên GitHub.
- Chỉ ghi **duy nhất một tệp kết quả JSON `verdict_lop.v1`** tại đúng đường dẫn `{KET_QUA_FILE}` (nằm trong `--run-root` ngoài workspace do launcher cấp).

### Đối tượng review và nguồn đối chiếu có sẵn tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2`
1. **Commit ứng viên `H`:** `f0b861bbca0b337ea10e0c01dbee50ac2242775a` (`tree`: `15f7bccf979d763bb553d8e0024840f36caf8a58`, `parent` `B`: `9fa3d8521efab83263d13ea6df6efa799e5373a3`).
2. **Đặc tả đã đóng băng `wp2205 r2` (chủ kho duyệt đóng băng tại `#2205#issuecomment-8295842792`):**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/wp2205-r2.md` (`spec_sha256` = `"aa8a49127e6cbaf309fbfdff23012f333759eb06d46cf12941cb4f194a9ea30a"`).
3. **Bộ nghiệm thu đã đóng băng (`nghiem_thu.py` bản `r2`):**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/nghiem_thu.py` (`sha256` = `"32595a8963f6046b37e342447ad3107a016f7825a779e5f3b5fcf927017cde1b"`).
4. **Lease đang hiệu lực (`wp2205-r2-g2-google_antigravity`, bot đăng tại `#2205#issuecomment-8298602011`):**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/wp2205-r2-g2-google_antigravity.yaml` (`write_set`: `[".claude/dev/packet_loop_test.py"]`, `base_sha = start_from_sha = reviewed_sha_required = "9fa3d8521efab83263d13ea6df6efa799e5373a3"`).
5. **Hồ sơ lượt review mã liền trước (`ma-1` trên ứng viên `85fa6d540cde77d614ddd7cdc14296c344bf3625`):**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/ma-1.json` và `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/ma-1-VERDICT.md` (Codex `6ccd0f40`, `changes_requested`, 4 finding trong `BLOCK_2205`: `M01` P2 `tin-dung-gia-loi-gian`, `M02` P2 `thieu-quan-sat-luot-long`, `M03` P3 `cach-ly-moi-truong-ca-long`, `M04` P2 `lo-gia-tri-moi-truong-qua-log`).
6. **Nhật ký đo nghiệm thu thực tế của Executor trên cặp `(B = 9fa3d852, H = f0b861bb)`:**
   - Đặt tại `C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/evidence-a1-a4-g2.txt` (gồm `NGHIEM_THU_R2_SHA256`, `A3 --cot B`, `A1`, `A3 --cot T`, `A4`, và trọn đầu ra không cắt dòng của `A2` `21/21` ca · `26/26` đột biến).
   - Theo `ADR-0072` Q1–Q2: `A5` (`scripts/tl.py --selftest`) mang trạng thái `not_run` trước `approve` và sẽ chạy trên đúng `H` ngay sau khi review mã đạt `approve` (không phải finding).

### Yêu cầu tự đo độc lập của Reviewer (Standards + Spec + Đối chiếu `ma-1`)
1. **Kiểm ranh giới `write_set`, băm đặc tả/công cụ và `A1`:**
   - Kiểm `sha256(C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/wp2205-r2.md)` == `aa8a49127e6cbaf309fbfdff23012f333759eb06d46cf12941cb4f194a9ea30a` và `sha256(C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/nghiem_thu.py)` == `32595a8963f6046b37e342447ad3107a016f7825a779e5f3b5fcf927017cde1b`.
   - Tự chạy `git rev-parse HEAD HEAD^{tree} HEAD^`, `git diff --raw --no-renames 9fa3d8521efab83263d13ea6df6efa799e5373a3 f0b861bbca0b337ea10e0c01dbee50ac2242775a`, `git diff --numstat` và `git diff --check`: xác nhận chỉ chạm đúng `1` tệp `.claude/dev/packet_loop_test.py` (`+441/-21`, mode `100644`, dưới trần `ADR-0053` `<= 450` dòng thêm).
   - Tự chạy `python -X utf8 -B -W ignore "C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/nghiem_thu.py" a1 . 9fa3d8521efab83263d13ea6df6efa799e5373a3 f0b861bbca0b337ea10e0c01dbee50ac2242775a` xác nhận `rc=0`.
2. **Đối chiếu trực tiếp và tự chạy phản chứng cho cả 4 finding `M01`–`M04` của `ma-1.json`:**
   - **`M01` (`tin-dung-gia-loi-gian`):** kiểm `ca_doc_lai` bọc `@_ca2205` + kiểm `returncode in (0, 1)` + đẩy `_TinDungGia` ra `CliSapDo`; kiểm `_kiem_co_lap_trong2205` và `ma_test_mini` của `cham2205_carrier` bắt `OSError` / `rc not in (0, 1)` thành `CliSapDo`; kiểm `cham2205_legacy_dot_bien` bọc `cham_dot_bien` xác minh đúng `AssertionError: CHOT_RO_RI_2205` và `Chot2205: CHOT_SP_2205`. Tự tiêm thử `OSError`, `rc=128` và đổi `AssertionError` ở `dich_2205` thành `OSError` để xác nhận cả ba đều ra `_TinDungGia` (`CliSapDo`), không còn bị tính là `GIẾT` hay xanh giả.
   - **`M02` (`thieu-quan-sat-luot-long`):** kiểm `_chay_ca_long_2205` quan sát cả hai kênh (`goc` và `nap_lai`) ở cả đầu vào lẫn `finally` đầu ra của `chay_suite` và kiểm khớp `{"goc": 6, "nap_lai": 14}` ở `cham2181_dau_cuoi`, `{"nap_lai": 4}` ở `dot_bien_test_khai_bao_chay_va_giet_dung_ca`. Tự tiêm thử `GIT_AUTHOR_NAME="probe-wrong-author"` trong `chay_suite` của module nạp lại để xác nhận `cham2205_dau_cuoi` bắt được bằng `Chot2205`.
   - **`M03` (`cach-ly-moi-truong-ca-long`):** kiểm `_nen_thu2205` loại `WP2205_CARRIER_BOOM` và `cham2205_carrier` bọc `mock.patch.dict(sys.modules)` + kiểm kịch bản `co_truoc=True` giữ nguyên sentinel đặt trước.
   - **`M04` (`lo-gia-tri-moi-truong-qua-log`):** kiểm `_doi_env2205` chỉ in danh sách tên khoá `thieu`/`thua`/`doi`, không in giá trị biến môi trường.
   - Tự chạy `4` ca `cham2205_*`, `cham2181_khoa`, các phép kiểm thành phần của `A4` và `ruff` contract để đối chiếu không có hồi quy hay lỗi mới trên diff `B..H`.

### Luật phân mức, ghi `{KET_QUA_FILE}` (`loai: "ma"`, `luot: 2`) và dòng cuối stdout
- Mức `P0` tới `P3`; `approve` chỉ khi `0` finding `P0`, `P1`, `P2` còn mở.
- **BẮT BUỘC ghi tệp JSON `verdict_lop.v1`** (UTF-8, không BOM) vào đúng đường dẫn `{KET_QUA_FILE}` với đúng 12 khoá theo `ADR-0069` Q5 cho **`loai: "ma"`, `luot: 2`**:
  - `"schema"`: `"verdict_lop.v1"`
  - `"packet_id"`: `"wp2205"`
  - `"loai"`: `"ma"`
  - `"luot"`: `2`
  - `"doi_tuong"`: `"f0b861bbca0b337ea10e0c01dbee50ac2242775a"`
  - `"luc"`: thời điểm UTC hiện tại dạng `"YYYY-MM-DDTHH:MM:SSZ"` (lớn hơn `"2027-01-01T16:25:17Z"` của `ma-1.json`)
  - `"reviewer"`: `{"provider": "openai_codex", "model_family": "openai"}`
  - `"nguon"`: `"Codex offline code review wp2205 r2 g2 luot 2"`
  - `"ket_luan"`: `"approve"` hoặc `"changes_requested"`
  - `"findings"`: danh sách finding còn mở hoặc mới phát sinh ở lượt 2 (`[]` nếu cả 4 finding `M01`–`M04` đều `ĐÃ VÁ THẬT` và không có finding mới)
  - `"bang_lop"`: theo `ADR-0069` Q5 ràng buộc chéo 2–3, **MỌI lớp `mo` ở `ma-1.json` (`"tin-dung-gia-loi-gian"`, `"thieu-quan-sat-luot-long"`, `"cach-ly-moi-truong-ca-long"`, `"lo-gia-tri-moi-truong-qua-log"`) PHẢI có dòng trong `bang_lop` của lượt 2** (khi đã đóng thì `"finding_ids": []`, `"trang_thai": "dong"`, `"muc_cao_nhat_con_mo": null`), cộng các lớp có finding mới (nếu có); không thêm lớp nào khác.
  - `"doi_chieu"`: ở `luot: 2`, đối chiếu **đúng một lần cho mỗi finding của `ma-1.json`** (`"M01"` `tin-dung-gia-loi-gian`, `"M02"` `thieu-quan-sat-luot-long`, `"M03"` `cach-ly-moi-truong-ca-long`, `"M04"` `lo-gia-tri-moi-truong-qua-log`), mỗi phần tử gồm 4 khoá `finding_id_truoc`, `class_slug`, `nhan` (một trong `"ĐÃ VÁ THẬT"`, `"VÁ HỜ"`, `"VÁ SINH LỖI MỚI"`, `"CHƯA VÁ"`), `bang_chung` (chuỗi khác rỗng).
- Ngay sau khi ghi `{KET_QUA_FILE}`, tự chạy:
  1. `python -B .claude/dev/packet_loop.py kiem-verdict --truoc "C:/Users/admin/.gemini/antigravity/brain/18c479ee-d617-4e9f-a227-9be81a976c68/scratch/ho_tro_g2/ma-1.json" "{KET_QUA_FILE}"` → phải đạt **`rc=0`**.
  2. `git status --porcelain=v1 --untracked-files=all --ignored=matching` → workspace không có thay đổi nào phát sinh.
- Dòng không rỗng **CUỐI CÙNG** trên stdout bắt buộc đúng nguyên văn một trong hai dòng:
  `KET_LUAN: approve`
  hoặc
  `KET_LUAN: changes_requested`
