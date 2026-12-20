# Review đặc tả lượt 2 — packet K4-KET-QUA-TAI-LIEU-VA-M07 r2 (Issue #1806)

Bạn là reviewer độc lập (họ Google), chỉ đọc. Áp ADR-0060 và ADR-0068 của repo: mỗi finding một `class_slug` ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; `approve` chỉ khi 0 P0, P1, P2 mở. Đây là review ĐẶC TẢ
(chưa có mã), lượt 2. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` xếp TỪNG finding lượt 1 (S01–S08) vào đúng một nhãn `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, kèm bằng chứng bạn tự đo, rồi mới kết luận. Giữ `class_slug` của lượt 1.

## Định danh
- `SPEC.md`: đặc tả revision 2 cần review, sha256 `cf294396baa495c16c4f4314e0a1a802250b8451a19f9227a05afe8772b5d6c4`. Tự kiểm băm.
  `SPEC_R1.md`: revision 1. `VERDICT_DAC_TA_1.md`, `dac_ta-1.json`: verdict lượt 1 (cùng họ reviewer). §0 của r2 khai cách sửa từng finding.
- `bang-chung/`: bản nháp ca (`ca_nhap.py`), bản nháp mục tài liệu (`muc_nhap.md`), công cụ đo D1/D2/S1 (`kiem_tai_lieu.py`) và 13
  đột biến tài liệu (`dot_bien_tai_lieu.py`) mà §8.1–§8.2 dẫn; băm ghi ở §8.1. Hãy tự chạy lại các phép đo §8.2 trên bản sao
  của `cay-kho/` trong `out/` (áp bản nháp vào bản sao), không tin số đo của đặc tả.
- `cay-kho/`: clone kho tại nền `deda408bd3a2056063ca2eacb62d7a9d11852971` (origin/master; merge PR #1805 của packet tiền
  nhiệm #1695). Luật: `cay-kho/docs/PROTOCOL_DA_PHIEN.md`, `cay-kho/docs/adr/` (0053, 0055, 0060, 0067, 0068, 0069),
  `cay-kho/CLAUDE.md`, `cay-kho/.claude/skills/soan-spec/SKILL.md` (luật L1–L7 cho đặc tả).
- `VERDICT_MA_4_1695.md`: verdict review mã lượt 4 của #1695 (nguồn finding M07). `verdict_lop_1695/`: tám bản ghi
  `verdict_lop.v1` của #1695 (nguồn §12 `hinh_dang_ke_thua`).
- Các quyết định Q1–Q11 trong đặc tả do chủ kho chọn (tách ba mục nợ ra ngoài packet; ca và đột biến; nội dung tài liệu;
  trần; chủ kho duyệt băm). Chúng không phải đối tượng review, trừ khi một quyết định làm mục tiêu vô nghĩa — khi ấy báo,
  kèm cơ chế.

## Việc
1. Kiểm mọi điều §3 nói về mã nền: `cay-kho/.claude/dev/launcher.py` (`_FdGhim`, `_doc_ket_qua`, chỗ thay `{KET_QUA_FILE}`,
   khối `try/finally` sau `_cho_cay_chet_truoc_bam`, các giá trị `ket_qua_trang_thai`), `cay-kho/.claude/dev/launcher_test.py`
   (CLI `--lap-ca`, `--lan`, `--dot-bien`, thẻ `posix`, bảng đột biến), `cay-kho/.claude/dev/packet_loop.py` (`kiem-merge`
   `--offline-run-json` `--offline-stdout` `--offline-ket-qua`), số dòng trích dẫn ở `docs/GOI_AGENT_DA_NEN.md` và
   `.claude/skills/cross-review/SKILL.md`.
2. Mục tiêu 1 và A1–A4 (tự áp `bang-chung/ca_nhap.py` vào bản sao, chạy lại bốn đột biến và mô phỏng không `dir_fd`): ca mô tả có làm được không trên mã nền (tiêm `KeyboardInterrupt` vào `_doc_ket_qua` khi chạy
   `lenh_run` thật, tắt `gc`, đọc `da_dong` và `EBADF`); hai đột biến có thật sự làm ca đỏ, và có đột biến nào giữ ca
   xanh mà vẫn bỏ được việc đóng fd ngay không; ca có thể xanh nhờ `__del__` hay nhờ đường thoát khác không. Thử trên
   bản sao trong `out/` nếu cần, không sửa `cay-kho/`.
3. Mục tiêu 2, 3 và D1, D2, S1, S2 (tự chạy `kiem_tai_lieu.py`, `dot_bien_tai_lieu.py`, và thử thêm đột biến của bạn — văn bản đảo nghĩa mà vẫn đạt, câu đúng mà bị đỏ): theo L6 (a)–(e) của soan-spec; có cách đạt hình thức mà tài liệu vẫn sai nghĩa không;
   tài liệu đặc tả yêu cầu có khớp hợp đồng thật của mã (năm giá trị trạng thái, bốn khoá, vị trí tệp, thứ tự đọc,
   `ma_thoat`) không; S2 có đo được không.
4. Write set, `review_class`, Windows M3, trần, `luat_dung` (mã E), `pham_vi_e`, §12 `hinh_dang_ke_thua` (đếm theo
   ADR-0069 Q4 từ `verdict_lop_1695/`) có đúng luật không.
5. Đừng sửa `cay-kho/` hay `SPEC.md`. Đừng gọi dịch vụ mạng. Đột biến hay thử nghiệm làm trên bản sao trong `out/`.

## Đầu ra
Ghi `out/VERDICT.md` (thư mục `out/` cạnh tệp này), TĂNG DẦN. Dòng đầu `VERDICT: approve` hoặc `VERDICT: request_changes`;
băm đặc tả; bảng lớp (class_slug · mức · số biểu hiện · trạng thái); từng finding (id `S01`…, mức, class_slug, chỗ trong
đặc tả, cơ chế, bằng chứng tự đo, đề xuất sửa); "Đã kiểm và sạch"; "Không đo được"; phụ lục bản ghi `verdict_lop.v1`
(`packet_id: K4-KET-QUA-TAI-LIEU-VA-M07`, `loai: dac_ta`, `luot: 2`, `doi_tuong` là băm đặc tả r2, `doi_chieu` đủ cho mọi finding lượt 1) theo
ADR-0069 Q5, đồng thời ghi riêng bản ghi ấy ra `out/dac_ta-2.json` (phải qua
`python cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-2.json --truoc dac_ta-1.json`).
Cuối cùng in đúng một dòng `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
