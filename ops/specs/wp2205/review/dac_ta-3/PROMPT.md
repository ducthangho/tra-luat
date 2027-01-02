Bạn là reviewer ĐẶC TẢ độc lập (`anthropic_claude`), phiên mới, CHỈ ĐỌC workspace. Trả lời bằng tiếng Việt.
Áp `ADR-0060`, `ADR-0068`, `ADR-0069` và `ADR-0072` của repo này. Chỉ đọc trên đúng commit HEAD `cb993044903ab9a02e432be6252875a9b4954a0e` được giao (tuyệt đối không sửa, tạo hay xoá bất kỳ tệp nào trong workspace, không commit, không push, không gọi mạng hay ghi GitHub; chỉ ghi duy nhất một tệp kết quả JSON bên ngoài workspace tại đúng đường dẫn `{KET_QUA_FILE}` do launcher cấp).

### Đối tượng review (lượt `dac_ta` thứ `3` của `wp2205`)
- Đặc tả bản `r3`: `ops/specs/wp2205-r3.md` (packet `wp2205`, revision `3`, Issue `#2205`, `loai`: `"dac_ta"`, `luot`: `3`, `doi_tuong` sha256: `"6f9284006e614f9d714c1c57a41c115604d9b44584b8df1bab3d811d95177772"`).
- Tệp nghiệm thu và bằng chứng đi kèm trên cùng commit:
  - `ops/specs/wp2205/r3/nghiem_thu.py` (`sha256`: `"5d97c63d3f3cf01c8114e6e052debe975e00b028aff115a8d4c617fe5f282a8a"`)
  - `ops/specs/wp2205/r3/ket-qua-win.txt` (`sha256`: `"bf6fbe2c944791b13ad67b71e15b8ba29903477e8866ae07a6f22d5db8f37d81"`)
- Hồ sơ các lượt review trước có sẵn trên cùng commit để đối chiếu:
  - Lượt đặc tả liền trước (`dac_ta-2`): `ops/specs/wp2205/review/verdict_lop/dac_ta-2.json` và `ops/specs/wp2205/review/dac_ta-2/VERDICT.md` (Claude `864aa25a`, `approve` lúc `"2027-01-01T18:53:44Z"`, đóng `F01` `bang-chung-do-thieu-neo-bam` và `F02` `khoi-phuc-sys-modules-pham-vi`, còn 1 P3 mở `F03` lớp `"lich-su-lop-sai-slug"`).
  - Lượt review mã `ma-2` trên ứng viên của `r2`: `ops/specs/wp2205/review/verdict_lop/ma-2.json` và `ops/specs/wp2205/review/ma-2/VERDICT.md` (Codex `8f1d9bb8`, `changes_requested` lúc `"2027-01-02T05:48:03Z"`, đóng `M02` và `M03` `ĐÃ VÁ THẬT`, còn 2 P2 `VÁ HỜ` `M01` `tin-dung-gia-loi-gian` và `M04` `lo-gia-tri-moi-truong-qua-log` trong `BLOCK_2205`, là lý do đồng bộ sang `wp2205-r3.md`).

### Yêu cầu tự đo và kiểm tra độc lập
(Không nhận lời khai suông; KHÔNG chạy trọn bộ 26 đột biến `A2` đầy đủ vì tốn ~20 phút; chỉ kiểm tĩnh/AST hoặc chạy phép kiểm ngắn dưới vài chục giây với `-B` / `PYTHONDONTWRITEBYTECODE=1` và thư mục tạm ngoài workspace nếu cần, rồi dọn sạch thư mục tạm):

1. **Đối chiếu lượt liền trước `dac_ta-2.json` (`F03`) và 2 điểm vá từ `ma-2` (`M01`, `M04`):**
   - Kiểm `F03` (`lich-su-lop-sai-slug`): trong `ops/specs/wp2205-r3.md` (mục 1, mục 4.1 và mục 9), mọi chỗ dẫn tên lớp của `dac_ta-1` đã dùng đúng hai slug chính xác trong `dac_ta-1.json` (`bang-chung-do-thieu-neo-bam` và `khoi-phuc-sys-modules-pham-vi`), không còn sót hai slug lệch (`bang-chung-ket-qua-win`, `khoi-phuc-sys-modules-rong`).
   - Kiểm `M01` (`tin-dung-gia-loi-gian`) trong `BLOCK_2205` của `ops/specs/wp2205/r3/nghiem_thu.py`: `case_cham2205_legacy_dot_bien` đọc trực tiếp `_WP1174_OUTCOMES` và `_WP1174_LEGACY_FAILURE_COUNT` trong khối `mock.patch.dict(globals(), gia)` ngay sau `_legacy_main()`, kiểm `set(ket_nen) == {t for t, _ in so_ngoai}`, `loi_nen == {}`, `rc in (0, 1)`, `len(quan_sat_sp) == 1`, `so_loi_nen == 0` khi `rc == 0` — mọi `OSError` tại lượt nền `dich_sp` đều nâng thành `CliSapDo` (`TÍN DỤNG GIẢ`).
   - Kiểm `M04` (`lo-gia-tri-moi-truong-qua-log`) trong `BLOCK_2205` và `cmd_a3` của `ops/specs/wp2205/r3/nghiem_thu.py`:
     - `_KHOA_LOAI_NEN_2205` (và `dung_nen` trong `cmd_a3`) đã loại `GIT_CONFIG_PARAMETERS`.
     - Bổ sung `_doi_probe2205(co, mong, ten_truong, nhan, truong_rc)` cho tất cả các phép so quan sát Git (`ca_doc_lai`, từng phần tử của `quan_sat` trong `_chay_ca_long_2205`, `quan_sat_sp[0]` trong `case_cham2205_legacy_dot_bien`, `doc_trong` trong `case_cham2205_carrier`) để vẫn so đầy đủ giá trị từng trường nhưng khi lệch chỉ phát tên trường, loại lệch và mã thoát số nguyên `rc`, không phát giá trị chuỗi ra `Chot2205` hay `WP1174_PLATFORM_REPORT_V1`; hai chốt đường ngoại lệ (`da_nap`, `da_qua`) lưu `bool` thay vì chuỗi biến môi trường.

2. **Kiểm danh tính, hình thức đặc tả, ngân sách `ADR-0069` và các con số trên nền `da4f8ec4606b01255bcc675048ddbfcee17a7841`:**
   - `sha256(ops/specs/wp2205-r3.md)` == `"6f9284006e614f9d714c1c57a41c115604d9b44584b8df1bab3d811d95177772"`, LF (`0` byte CR), đúng grammar `_spec_merge` (`packet_id: wp2205`, `revision: 3`, H1 `# wp2205 r3 — ...`), ba dòng khai trần đầu tệp hợp lệ, `python -B .claude/dev/packet_loop.py doctrine-scan --root .` đạt `rc=0`.
   - Quét AST `.claude/dev/packet_loop_test.py` tại `da4f8ec4606b01255bcc675048ddbfcee17a7841`: đối chiếu `24.649` dòng LF, `1.819.637` byte, sha256 `b4183ea2ad87443a8a7475194caca0f93780325693b4ec0d89f93e35c3b01d29`, `24` lời gọi AST `spec_from_file_location`, `1` lời gọi AST `exec`.
   - Áp thử `ap_bien_doi_2205` trong bộ nhớ trên `da4f8ec4606b01255bcc675048ddbfcee17a7841:.claude/dev/packet_loop_test.py`: kiểm `BAM_NEN`, `8` mỏ neo khớp đúng `1` chỗ, `BAM_MOI`, sha256 đầu ra `1e157bc5c07882e6314056a26aa137218d673e2e0103e19b870b1cf386f02482` (`1.850.092` byte), kích thước diff đúng `+443/-21` dòng trên `1` tệp (dưới trần `ADR-0053`: `<= 6` tệp / `<= 450` dòng thêm), và tính duy nhất mỏ neo của toàn bộ `17` đột biến `t2205_*` cùng `t2181_*`.
   - Kiểm bảng băm mục 6 khớp byte thật của `ops/specs/wp2205/r3/nghiem_thu.py` và `ops/specs/wp2205/r3/ket-qua-win.txt` (có `NGHIEM_THU_R3_SHA256` khớp và trọn đầu ra `A2` `21/21` ca · `26/26` đột biến).
   - Kiểm mục 7 và mục 9 khớp đúng lịch sử 4 verdict đã có (`dac_ta-1`, `ma-1`, `dac_ta-2`, `ma-2`): tối đa `2` lần xuất hiện mỗi lớp theo `ADR-0069` Q4 mục 1, tỷ lệ hội tụ `ma-1 → ma-2` đúng `2/4 = 50%`, revision thứ `3` nằm trong trần của `ADR-0069` Q2.

### Luật phân mức, ghi `{KET_QUA_FILE}` (`luot: 3`) và dòng cuối stdout
- Mức `P0` tới `P3`; `approve` chỉ khi `0` finding `P0`, `P1`, `P2` còn mở.
- **BẮT BUỘC ghi tệp JSON `verdict_lop.v1`** (UTF-8, không BOM) vào đúng đường dẫn `{KET_QUA_FILE}` với đúng 12 khoá theo `ADR-0069` Q5 cho **`loai: "dac_ta"`, `luot: 3`**:
  - `"schema"`: `"verdict_lop.v1"`
  - `"packet_id"`: `"wp2205"`
  - `"loai"`: `"dac_ta"`
  - `"luot"`: `3`
  - `"doi_tuong"`: `"6f9284006e614f9d714c1c57a41c115604d9b44584b8df1bab3d811d95177772"`
  - `"luc"`: thời điểm UTC hiện tại dạng `"YYYY-MM-DDTHH:MM:SSZ"` (lớn hơn `luc` của `dac_ta-2.json` là `"2027-01-01T18:53:44Z"`)
  - `"reviewer"`: `{"provider": "anthropic_claude", "model_family": "claude"}`
  - `"nguon"`: `"Claude offline spec review wp2205 r3 luot 3"`
  - `"ket_luan"`: `"approve"` hoặc `"changes_requested"`
  - `"findings"`: danh sách finding còn mở hoặc mới phát sinh ở lượt 3 (`[]` nếu `F03` `ĐÃ VÁ THẬT` và không có finding mới)
  - `"bang_lop"`: theo `ADR-0069` Q5 ràng buộc chéo 2–3, **MỌI lớp `mo` ở `dac_ta-2.json` (chỉ có `"lich-su-lop-sai-slug"`) PHẢI có dòng trong `bang_lop` của lượt 3** (nếu đã đóng ở lượt 3 thì `{"class_slug": "lich-su-lop-sai-slug", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null}`), cộng các lớp có finding ở lượt 3 (nếu có); **KHÔNG thêm hai lớp đã `dong` ở `dac_ta-2.json`** (`bang-chung-do-thieu-neo-bam`, `khoi-phuc-sys-modules-pham-vi`) kẻo `kiem-verdict` báo thừa lớp!
  - `"doi_chieu"`: ở `luot: 3`, đối chiếu **đúng một lần cho mỗi finding của `dac_ta-2.json`** (chỉ có `"F03"` với `"class_slug": "lich-su-lop-sai-slug"`), gồm đủ 4 khoá `finding_id_truoc`, `class_slug`, `nhan` (một trong `"ĐÃ VÁ THẬT"`, `"VÁ HỜ"`, `"VÁ SINH LỖI MỚI"`, `"CHƯA VÁ"`), `bang_chung` (chuỗi khác rỗng).
- Ngay sau khi ghi `{KET_QUA_FILE}`, tự chạy lệnh kiểm tra có cờ `--truoc`:
  `python -B .claude/dev/packet_loop.py kiem-verdict --truoc ops/specs/wp2205/review/verdict_lop/dac_ta-2.json "{KET_QUA_FILE}"`
  và xác nhận **`rc=0`**, đồng thời kiểm `git status --porcelain` trong workspace vẫn rỗng (`0` dòng).
- Dòng không rỗng **CUỐI CÙNG** trên stdout phải đúng nguyên văn một trong hai dòng:
  `KET_LUAN: approve`
  hoặc
  `KET_LUAN: changes_requested`
