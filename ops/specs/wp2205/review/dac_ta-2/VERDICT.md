Tôi đã review lượt `dac_ta` thứ 2 của `wp2205` r2 trên HEAD `8174c7f3`. Kết luận là **`approve`**: không có finding P0, P1 hay P2; còn một P3 mới. Tệp verdict đã ghi ra `runs_dacta2/864aa25a/ket-qua.json` (UTF-8, không BOM). `kiem-verdict --truoc …/dac_ta-1.json` trả `HỢP LỆ` với `rc=0`, `git status --porcelain` vẫn ra 0 dòng, và thư mục tạm đã dọn sạch.

**Một chỗ tôi làm khác prompt:** prompt (và chính đặc tả r2) gọi hai lớp của `dac_ta-1` là `bang-chung-ket-qua-win` và `khoi-phuc-sys-modules-rong`. Tệp `dac_ta-1.json` thật lại ghi `bang-chung-do-thieu-neo-bam` và `khoi-phuc-sys-modules-pham-vi`. `kiem-verdict --truoc` so với tệp thật, nên trong `bang_lop` và `doi_chieu` tôi dùng slug thật. Prompt cũng ghi `luc` của `dac_ta-1` là `11:06:16Z`, còn tệp ghi `11:02:40Z`. `luc` của lượt 2 (`18:53:44Z`) muộn hơn cả hai.

## Đối chiếu lượt trước
| finding | lớp | nhãn | bằng chứng tự đo |
|---|---|---|---|
| F01 | `bang-chung-do-thieu-neo-bam` | ĐÃ VÁ THẬT | Dòng `NGHIEM_THU_R2_SHA256` trong `ket-qua-win.txt:6` khớp sha256 thật của `nghiem_thu.py` (`32595a89…`). Đầu ra A2 còn trọn: dòng `nền: 21/21 đạt · BỎ QUA: 0`, đủ 26 dòng `ok … → giết` khớp `DB_GHIM`, và dòng tổng `A2: ĐẠT`. |
| F02 | `khoi-phuc-sys-modules-pham-vi` | ĐÃ VÁ THẬT | Mục 4.1 (dòng 112) ghi rõ quyết định thiết kế. `cham2205_carrier` bọc `mock.patch.dict(sys.modules)` và có thêm kịch bản `(False, True)` dùng sentinel. |

## Bốn điểm vá của `ma-1`, kiểm trong `BLOCK_2205`
- **M01:** đạt. `ca_doc_lai` đã bọc `@_ca2205` và kiểm `rc in (0, 1)`; tín hiệu `_TinDungGia` được đẩy ra thành `CliSapDo`. Cả `_kiem_co_lap_trong2205` và `ma_test_mini` đều bắt ngoại lệ và rc lạ. `cham2205_legacy_dot_bien` kiểm đúng chuỗi `AssertionError: CHOT_RO_RI_2205` và `Chot2205: CHOT_SP_2205`.
- **M02:** đạt. Cả hai kênh (`goc` và `nap_lai`) đều được quan sát ở đầu vào và trong `finally`; số lượt kiểm khớp `{"goc": 6, "nap_lai": 14}` và `{"nap_lai": 4}`.
- **M03:** đạt. `_nen_thu2205` đã loại `WP2205_CARRIER_BOOM`, và ca carrier giữ nguyên `sys.modules` của caller.
- **M04:** đạt. `_doi_env2205` chỉ in tên khoá `thieu`/`thua`/`doi`. Các giá trị còn in qua `_doi2205` đều là giá trị do chính giàn đặt, không phải giá trị môi trường của caller.

## Danh tính và các con số, tự đo
- **Đặc tả:** sha256 ra `aa8a4912…`, 0 byte CR. Gọi thật `_spec_merge` với `wp2205`/2 thì ĐẠT; hai phản chứng (`revision=1`, `packet_id=wp2206`) đều bị từ chối. `doctrine-scan` trả `rc=0`.
- **Tệp nền tại `baa4055a`:** 24.649 dòng, 1.819.637 byte, sha `b4183ea2…`. Quét AST ra 24 lời gọi `spec_from_file_location`, 1 `exec` và 24 `exec_module`.
- **Áp `ap_bien_doi_2205` trong bộ nhớ:** 8 mỏ neo, mỗi cái khớp 1 chỗ, `BAM_NEN` và `BAM_MOI` đều đạt. Kết quả có sha `5a5f1cc8…` (1.848.238 byte), đúng với nhật ký. Numstat là `441/21` (dưới trần 450 dòng thêm), không có lỗi khoảng trắng.
- **Mỏ neo đột biến:** 34 đột biến (17 `t2205_*` và 17 `t2181_*`) đều khớp đúng 1 chỗ và nằm trong `MUTANTS_NHAM_TEST`. Trong 172 đột biến nhắm test, không mỏ neo nào gãy.
- **Bảng băm mục 6:** khớp cả hai tệp kèm.

## Finding mới
| id | mức | class_slug | nội dung |
|---|---|---|---|
| F03 | P3 | `lich-su-lop-sai-slug` | `ops/specs/wp2205-r2.md:57`, `:59` và `:177` ghi sai slug lớp của `dac_ta-1` (`bang-chung-ket-qua-win`, `khoi-phuc-sys-modules-rong`), trong khi `dac_ta-1.json` và `VERDICT.md` ghi `bang-chung-do-thieu-neo-bam`, `khoi-phuc-sys-modules-pham-vi`. ADR-0068 Q1 đòi slug giữ nguyên qua các lượt. Số lần xuất hiện theo ADR-0069 không đổi, vì `dac_ta-1` là lượt approve. Đề nghị sửa ba chỗ ấy ở lần chạm đặc tả kế tiếp. |

KET_LUAN: approve
