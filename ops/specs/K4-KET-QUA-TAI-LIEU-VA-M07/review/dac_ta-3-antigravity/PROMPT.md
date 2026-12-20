# Review đặc tả lượt 3 — packet K4-KET-QUA-TAI-LIEU-VA-M07 r3 (Issue #1806)

Bạn là reviewer độc lập (họ Google), chỉ đọc. Áp ADR-0060 và ADR-0068 của repo: mỗi finding một `class_slug` ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; `approve` chỉ khi 0 P0, P1, P2 mở. Đây là review ĐẶC TẢ
(chưa có mã), lượt 3. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` xếp TỪNG finding lượt 2 (S04, S05) vào đúng một nhãn `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`, kèm bằng chứng bạn tự đo, rồi mới kết luận. Giữ `class_slug` của lượt 2.

## Định danh
- Commit đặc tả `d66c0795abeb51a43b0fbcacbe0ad3292ed9e683`. Ghi reviewed_sha, provider, model_family, execution_surface và transport.
- Chỉ ghi vào out/. Cây nền chỉ đọc, dùng `cp -a cay-kho out/nhap` rồi `chmod -R u+w out/nhap` để thử trên bản sao ngoài cây nền. Bản sao có đối tượng f4b1b5a. Không đọc thông tin xác thực, không thay đổi đầu vào.
- `SPEC.md`: đặc tả revision 3 cần review, sha256 `ac12d2135f6730f1afe5d2c39693f16006b2ed025f0412fb091bbbd8895e703a`. Tự kiểm băm.
  `SPEC_R2.md`: revision 2. `VERDICT_DAC_TA_2.md`, `dac_ta-2.json`: verdict lượt 2 (cùng họ reviewer). §0 của r3 khai cách sửa từng finding.
- `bang-chung/`: bản nháp ca (`ca_nhap.py`), bản nháp mục tài liệu (`muc_nhap.md`), đoạn skill (`skill_nhap.md`), cách dựng (`dung_nhap.py`), công cụ đo D1/S1 (`kiem_tai_lieu.py`) và 35
  đột biến tài liệu (`dot_bien_tai_lieu.py`) mà §8.1–§8.2 dẫn; băm ghi ở §8.1. Hãy tự chạy lại các phép đo §8.2 trên bản sao
  của `cay-kho/` trong `out/` (áp bản nháp vào bản sao), không tin số đo của đặc tả.
- `cay-kho/`: clone kho tại nền `deda408bd3a2056063ca2eacb62d7a9d11852971` (nền chỉ định, merge PR #1805 của packet tiền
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
   `lenh_run` thật, tắt `gc`, đọc `da_dong` và `EBADF`); bốn đột biến có thật sự làm ca đỏ, và có đột biến nào giữ ca
   xanh mà vẫn bỏ được việc đóng fd ngay không; ca có thể xanh nhờ `__del__` hay nhờ đường thoát khác không. Thử trên
   bản sao trong `out/` nếu cần, không sửa `cay-kho/`.
3. Đo lại D1, S1, S2 theo §8 và L6. Tự thử đột biến cấu trúc và cách diễn đạt đúng. Phân biệt phạm vi máy đo với R1.
   Thực hiện R1 bằng bảng đối chiếu từng hàng §8.3 với câu, vị trí và phản chứng tự đặt. Kiểm cả nghĩa đoạn skill.
   S05 đối chiếu L7, ADR-0060 M3(c) và ADR-0069 Q2–Q4.
4. Write set, `review_class`, Windows M3, trần, `luat_dung` (mã E), `pham_vi_e`, §12 `hinh_dang_ke_thua` (đếm theo
   ADR-0069 Q4 từ `verdict_lop_1695/`) có đúng luật không.
5. Đừng sửa `cay-kho/` hay `SPEC.md`. Đừng gọi dịch vụ mạng. Đột biến hay thử nghiệm làm trên bản sao trong `out/`.

## Đầu ra
Ghi `out/VERDICT.md` (thư mục `out/` cạnh tệp này), TĂNG DẦN. Dòng đầu `VERDICT: approve` hoặc `VERDICT: request_changes`;
băm đặc tả; bảng lớp (class_slug · mức · số biểu hiện · trạng thái); từng finding (id `S01`…, mức, class_slug, chỗ trong
đặc tả, cơ chế, bằng chứng tự đo, đề xuất sửa); "Đã kiểm và sạch"; "Không đo được"; phụ lục bản ghi `verdict_lop.v1`
(`packet_id: K4-KET-QUA-TAI-LIEU-VA-M07`, `loai: dac_ta`, `luot: 3`, `doi_tuong` là băm đặc tả r3, `doi_chieu` đủ cho mọi finding lượt 2) theo
ADR-0069 Q5, đồng thời ghi riêng bản ghi ấy ra `out/dac_ta-3.json` (phải qua
`python cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-3.json --truoc dac_ta-2.json`).
Cuối cùng in đúng một dòng `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
