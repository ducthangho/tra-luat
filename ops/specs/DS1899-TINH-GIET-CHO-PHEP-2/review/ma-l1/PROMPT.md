# Review mã lượt 1: DS1899-TINH-GIET-CHO-PHEP-2 r2 g1 (Issue #2135)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review MÃ. Thư mục làm việc là clone kho tại đúng SHA ứng viên d3b07074546d17af4feb34d95d9c9a8816431357 (nền 19a0f3005a4210943339c48b4df5efc5a23fa090). Chưa push.
Bạn ĐƯỢC chạy lệnh để đo: ca chọn lọc, phản chứng tự viết, đột biến. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn sửa mã để thử thì sao chép cây sang đó. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Mỗi finding P2 trở lên phải kèm phản chứng bạn đã chạy và kết quả.
Bộ packet_loop_test.py đầy đủ chạy lâu, đang chạy riêng ở ngoài: bạn chỉ chạy chọn lọc. Trợ giúp: "python3 /tmp/claude-0/s/017973176297/scratchpad/bnt/loc.py <kho> 0/1 ca ds1899_ moc_dot_bien" (14 ca), và /tmp/claude-0/s/017973176297/scratchpad/rvc/cu/{do_bang,do_hang,do_nhieu,do_duong,do_moi_truong,cai_loi,probe_sequences2}.py (cách dùng ở đầu tệp). Ca ds1899_tu_kiem nay gọi ba ca đối chứng có thật, nên chạy nó bằng chay_suite(..., chi_chay={"ds1899_tu_kiem"}); đừng thay hẳn CASES bằng một mình nó. Máy 4 nhân, đĩa còn khoảng 7 GB: tối đa 2 tiến trình song song và ba bản sao kho (git clone --shared). Đặt PYTHONDONTWRITEBYTECODE=1.

## Đối tượng
- Diff: git diff 19a0f3005a4210943339c48b4df5efc5a23fa090 d3b07074546d17af4feb34d95d9c9a8816431357, một tệp .claude/dev/packet_loop_test.py, 232 dòng thêm, 45 bớt.
- Đặc tả đã đóng băng, chủ kho duyệt băm 759b2d1866a2ada9bb8bf5afe3e6aa41a41df0230fb136bd59728e380e867ce7: chép ở cuối prompt. Đặc tả không phải đối tượng review.
- Luật: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md, docs/PROTOCOL_DA_PHIEN.md, docs/adr/ 0053, 0054, 0060, 0067, 0068, 0069.
- Packet kế nhiệm của #2114 (dừng cứng). Review đặc tả: lượt 1 changes_requested (C04), lượt 2 approve kèm D01 P3 (doi-chung-dot-bien-lech-pham-vi). Hồ sơ: git show fb1ec4fa965fe331eca002371ba09b5b48de744e:ops/specs/DS1899-TINH-GIET-CHO-PHEP-2/review/dt-l2/VERDICT.md.
- Khác bản thử đã review ở đúng một chỗ, là bản chữa D01: hằng DOI_CHUNG_KHONG_CLI, nhánh đầu của _doi_chung_khac_ho, phép kiểm trong case_ds1899_tu_kiem và đột biến t2114_doi_chung_ve_cli. Vì thế số đột biến t2114_* là 42, đặc tả ghi 41.
- Nền đã đổi từ dbc536787 (đặc tả) sang 19a0f3005a4210943339c48b4df5efc5a23fa090 (merge #2125, chỉ chạm launcher).

## Số đo đã có trên đúng cây này
Đo trên đúng d3b07074546d17af4feb34d95d9c9a8816431357, Linux:
- Ca ds1899_* và ca mỏ neo 14/14. do_bang.py 47/47. do_hang.py 28 hàng, 0 thừa. do_nhieu.py 168182 biến thể, lọt 0. do_duong.py chê nhầm 0.
- 42/42 đột biến t2114_* theo đúng vòng lặp của _legacy_main: đích GIET bằng ChotDs và ba đối chứng xanh; ép t2114_canh_moi_ho về đối chứng cũ thì cả ba đỏ.
- probe_sequences2.py: sai 0/18; xoá mọi dấu thì sai 12/18 và ca tự kiểm đỏ.
- ruff F 13 = 13; git diff --check sạch.
Trọn bộ packet_loop_test.py, cai_loi.py, do_moi_truong.py và cặp nền/ứng viên Windows đang chạy, chưa có kết quả, đừng coi là đạt.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu bất biến; liệt kê MỌI chỗ nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định; trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Phạm vi đe doạ: phiên điều phối làm đúng quy trình nhưng có thể nhầm. Người cố ý sửa công cụ hay bịa biên nhận nằm ngoài. Giới hạn đã khai ở mục 10 của đặc tả không phải finding.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. P2 trở lên phải nêu đầu vào cụ thể và hành vi sai cụ thể; phong cách hay phòng xa là P3.
5. Mỗi finding P2 trở lên có đề xuất vá cho cả lớp và ca kèm đột biến.

## Điểm cần soi
- D01 đã đóng thật chưa; nhánh chọn đối chứng mới có làm đổi đối chứng của đột biến nào khác không; phép kiểm mới có đo thật không, có để lại run hay CASES bị thay khi hỏng giữa chừng không.
- Có đường nào trong họ ds1899_* mà sản phẩm sập, hay phần dựng kho thử hỏng, vẫn ra GIET không, trong ranh giới §4 và §10 của đặc tả.
- Mã có làm đúng từng vế B1, B2, B2b, B3, B4 không; chỗ nào làm khác lời đặc tả.
- Ca hay đột biến họ khác có đổi phân hạng không; cờ _DS_DAU có rò không.
- Trên Windows: CRLF, đường dẫn, mã hoá có làm ca ds1899_* hay ca tự kiểm đỏ oan không.
- Lớp loi-phep-do-thanh-dat kế thừa 2 lần (mục 9 của đặc tả).

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: SHA đã review; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; từng finding (id từ E01, mức, class_slug, tệp:dòng, cơ chế, đầu vào gây lỗi, đề xuất vá); Đã kiểm và sạch; Không đo được.
Bản ghi máy đọc: GHI vào tệp kết quả (đường dẫn nêu trong lệnh gọi bạn) đúng một đối tượng JSON verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id DS1899-TINH-GIET-CHO-PHEP-2, loai ma, luot 1, doi_tuong d3b07074546d17af4feb34d95d9c9a8816431357, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding, doi_chieu [] (lượt 1). Không thêm khoá nào khác. In lại đúng đối tượng ấy trong một khối rào json.
DÒNG CUỐI CÙNG, đứng riêng, đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested


