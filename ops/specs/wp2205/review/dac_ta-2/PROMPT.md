Bạn là reviewer ĐẶC TẢ độc lập (`anthropic_claude`), phiên mới, CHỈ ĐỌC workspace. Trả lời bằng tiếng Việt.
Áp `ADR-0060`, `ADR-0068` và `ADR-0069` của repo này. Chỉ đọc trên đúng commit HEAD `8174c7f3d1c249197d1bc7a40e8c10b626451222` được giao (tuyệt đối không sửa, tạo hay xoá bất kỳ tệp nào trong workspace, không commit, không push, không gọi mạng hay ghi GitHub; chỉ ghi duy nhất một tệp kết quả JSON bên ngoài workspace tại đúng đường dẫn `{KET_QUA_FILE}` do launcher cấp).

### Đối tượng review (lượt `dac_ta` thứ `2` của `wp2205`)
- Đặc tả bản `r2`: `ops/specs/wp2205-r2.md` (packet `wp2205`, revision `2`, Issue `#2205`, `loai`: `"dac_ta"`, `luot`: `2`, `doi_tuong` sha256: `"aa8a49127e6cbaf309fbfdff23012f333759eb06d46cf12941cb4f194a9ea30a"`).
- Tệp nghiệm thu và bằng chứng đi kèm trên cùng commit:
  - `ops/specs/wp2205/r2/nghiem_thu.py` (`sha256`: `"32595a8963f6046b37e342447ad3107a016f7825a779e5f3b5fcf927017cde1b"`)
  - `ops/specs/wp2205/r2/ket-qua-win.txt` (`sha256`: `"5cb994153493b2ad2b2e861e5c9c108be4a98793bfab7ff24151d222618fca13"`)
- Hồ sơ các lượt review trước có sẵn trên cùng commit để đối chiếu:
  - Lượt đặc tả liền trước (`dac_ta-1`): `ops/specs/wp2205/review/verdict_lop/dac_ta-1.json` và `ops/specs/wp2205/review/dac_ta-1/VERDICT.md` (Claude `bbdcc7a9`, `approve`, 2 P3 `F01` `bang-chung-ket-qua-win` và `F02` `khoi-phuc-sys-modules-rong`).
  - Lượt review mã `ma-1` trên ứng viên của `r1`: `ops/specs/wp2205/review/verdict_lop/ma-1.json` và `ops/specs/wp2205/review/ma-1/VERDICT.md` (Codex `6ccd0f40`, `changes_requested`, 3 P2 `M01`/`M02`/`M04` và 1 P3 `M03` trong khối test `BLOCK_2205`, là lý do đồng bộ sang `wp2205-r2.md`).

### Yêu cầu tự đo và kiểm tra độc lập
(Không nhận lời khai suông; KHÔNG chạy trọn bộ 26 đột biến `A2` đầy đủ vì tốn ~15 phút; chỉ kiểm tĩnh/AST hoặc chạy phép kiểm ngắn dưới vài chục giây với `PYTHONDONTWRITEBYTECODE=1` và thư mục tạm ngoài workspace nếu cần, rồi dọn sạch thư mục tạm):

1. **Đối chiếu lượt liền trước `dac_ta-1.json` (`F01`, `F02`) và 4 điểm vá từ `ma-1` (`M01`–`M04`):**
   - Kiểm `F01` (`bang-chung-ket-qua-win`): trong `ops/specs/wp2205/r2/ket-qua-win.txt` đã có dòng `NGHIEM_THU_R2_SHA256` khớp đúng `sha256(ops/specs/wp2205/r2/nghiem_thu.py)` và giữ trọn đầu ra `A2` không cắt dòng.
   - Kiểm `F02` (`khoi-phuc-sys-modules-rong`): mục 4.1 của `ops/specs/wp2205-r2.md` đã ghi rõ quyết định thiết kế về `mock.patch.dict(sys.modules, {loader.name: suite})` ở `_carrier1174`, đồng thời `cham2205_carrier` bọc `mock.patch.dict(sys.modules)` và kiểm cả `co_truoc=True` (`M03`).
   - Kiểm `M01`, `M02`, `M03`, `M04` trong `BLOCK_2205` của `ops/specs/wp2205/r2/nghiem_thu.py`:
     - `M01`: `ca_doc_lai` bọc `@_ca2205`, kiểm `returncode in (0, 1)`, truyền `_TinDungGia` ra `CliSapDo`; probe git bên trong (`_kiem_co_lap_trong2205`, `ma_test_mini`) bắt `OSError` / `rc not in (0, 1)` thành `CliSapDo`; `cham2205_legacy_dot_bien` bọc `cham_dot_bien` kiểm đúng chuỗi ngoại lệ dự kiến.
     - `M02`: `_chay_ca_long_2205` bọc cả hai kênh (`goc` và `nap_lai`), đo ở cả đầu vào lẫn `finally` đầu ra của `chay_suite`, kiểm khớp `{"goc": 6, "nap_lai": 14}` và `{"nap_lai": 4}`.
     - `M03`: `_nen_thu2205` loại `WP2205_CARRIER_BOOM`, `cham2205_carrier` bảo toàn `sys.modules` có sẵn của caller.
     - `M04`: `_doi_env2205` chỉ in danh sách tên khoá `thieu`/`thua`/`doi`, không lộ giá trị biến môi trường.

2. **Kiểm danh tính, hình thức đặc tả và các con số trên nền `baa4055aed0608cb75962eb6bda69140e8029e0d`:**
   - `sha256(ops/specs/wp2205-r2.md)` == `"aa8a49127e6cbaf309fbfdff23012f333759eb06d46cf12941cb4f194a9ea30a"`, LF (`0` byte CR), đúng grammar `_spec_merge` (`packet_id: wp2205`, `revision: 2`, H1 `# wp2205 r2 — ...`), ba dòng khai trần đầu tệp hợp lệ, `python -B .claude/dev/packet_loop.py doctrine-scan --root .` đạt `rc=0`.
   - Quét AST `.claude/dev/packet_loop_test.py` tại `baa4055aed0608cb75962eb6bda69140e8029e0d`: đối chiếu `24.649` dòng LF, `1.819.637` byte, sha256 `b4183ea2ad87443a8a7475194caca0f93780325693b4ec0d89f93e35c3b01d29`, `24` lời gọi AST `spec_from_file_location`, `1` lời gọi AST `exec`.
   - Áp thử `ap_bien_doi_2205` trong bộ nhớ trên `baa4055aed0608cb75962eb6bda69140e8029e0d:.claude/dev/packet_loop_test.py`: kiểm `BAM_NEN`, `8` mỏ neo khớp đúng `1` chỗ, `BAM_MOI`, kích thước diff đúng `+441/-21` dòng trên `1` tệp (dưới trần `ADR-0053`: `<= 6` tệp / `<= 450` dòng thêm), và tính duy nhất mỏ neo của toàn bộ `17` đột biến `t2205_*` cùng `t2181_*`.
   - Kiểm bảng băm mục 6 khớp byte thật của `ops/specs/wp2205/r2/nghiem_thu.py` và `ops/specs/wp2205/r2/ket-qua-win.txt`.

### Luật phân mức, ghi `{KET_QUA_FILE}` (`luot: 2`) và dòng cuối stdout
- Mức `P0` tới `P3`; `approve` chỉ khi `0` finding `P0`, `P1`, `P2` còn mở.
- **BẮT BUỘC ghi tệp JSON `verdict_lop.v1`** (UTF-8, không BOM) vào đúng đường dẫn `{KET_QUA_FILE}` với đúng 12 khoá theo `ADR-0069` Q5 cho **`loai: "dac_ta"`, `luot: 2`**:
  - `"schema"`: `"verdict_lop.v1"`
  - `"packet_id"`: `"wp2205"`
  - `"loai"`: `"dac_ta"`
  - `"luot"`: `2`
  - `"doi_tuong"`: `"aa8a49127e6cbaf309fbfdff23012f333759eb06d46cf12941cb4f194a9ea30a"`
  - `"luc"`: thời điểm UTC hiện tại dạng `"YYYY-MM-DDTHH:MM:SSZ"` (lớn hơn `luc` của `dac_ta-1.json` là `"2027-01-01T11:06:16Z"`)
  - `"reviewer"`: `{"provider": "anthropic_claude", "model_family": "claude"}`
  - `"nguon"`: `"Claude offline spec review wp2205 r2 luot 2"`
  - `"ket_luan"`: `"approve"` hoặc `"changes_requested"`
  - `"findings"`: danh sách finding còn mở hoặc mới phát sinh ở lượt 2 (`[]` nếu cả `F01`, `F02` đều `ĐÃ VÁ THẬT` và không có finding mới)
  - `"bang_lop"`: theo `ADR-0069` Q5 ràng buộc chéo 2–3, **MỌI lớp `mo` ở `dac_ta-1.json` (`"bang-chung-ket-qua-win"` và `"khoi-phuc-sys-modules-rong"`) PHẢI có dòng trong `bang_lop` của lượt 2** (nếu đã đóng ở lượt 2 thì `"finding_ids": []`, `"trang_thai": "dong"`, `"muc_cao_nhat_con_mo": null`), cộng các lớp có finding ở lượt 2 (nếu có); không thêm lớp nào khác!
  - `"doi_chieu"`: ở `luot: 2`, đối chiếu **đúng một lần cho mỗi finding của `dac_ta-1.json`** (`"F01"` với `"class_slug": "bang-chung-ket-qua-win"` và `"F02"` với `"class_slug": "khoi-phuc-sys-modules-rong"`), mỗi phần tử gồm đủ 4 khoá `finding_id_truoc`, `class_slug`, `nhan` (một trong `"ĐÃ VÁ THẬT"`, `"VÁ HỜ"`, `"VÁ SINH LỖI MỚI"`, `"CHƯA VÁ"`), `bang_chung` (chuỗi khác rỗng).
- Ngay sau khi ghi `{KET_QUA_FILE}`, tự chạy lệnh kiểm tra có cờ `--truoc`:
  `python -B .claude/dev/packet_loop.py kiem-verdict --truoc ops/specs/wp2205/review/verdict_lop/dac_ta-1.json "{KET_QUA_FILE}"`
  và xác nhận **`rc=0`**, đồng thời kiểm `git status --porcelain` trong workspace vẫn rỗng (`0` dòng).
- Dòng không rỗng **CUỐI CÙNG** trên stdout phải đúng nguyên văn một trong hai dòng:
  `KET_LUAN: approve`
  hoặc
  `KET_LUAN: changes_requested`
