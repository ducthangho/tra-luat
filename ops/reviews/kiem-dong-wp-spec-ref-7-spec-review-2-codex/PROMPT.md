Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Việc: REVIEW ĐẶC TẢ (chưa có mã) lượt 2, packet kiem-dong-wp-spec-ref-7, revision 2, Issue #1985. SHA giao: efcbd0bf227f67802169b36c4ac2746265fec65f (clone ở `clone/`, HEAD detached đúng SHA ấy). Lý do lượt Codex thứ hai (ADR-0052): lượt 1 changes_requested với 3 P2; r2 vá theo lớp sau mục sổ xet_lai_cach_lam của lớp acceptance-observation (lần tính 3).
- Đối tượng: `ops/specs/kiem-dong-wp-spec-ref-7-r2.md`, sha256 4631f622aae833726dae5a1e28269dfa2841ee31589275aa9688ff465315a0ed, blob 674e26eefe91fddff135f04aba9e143d4ea6aed1. Kiểm băm trước khi đọc.
- Lượt trước: `ops/reviews/kiem-dong-wp-spec-ref-7-spec-review-1-codex/VERDICT.md` và `ops/specs/kiem-dong-wp-spec-ref-7/review/verdict_lop/dac_ta-1.json` (cùng commit). Bản vá: `git diff ec08e15:ops/specs/kiem-dong-wp-spec-ref-7-r1.md efcbd0b:ops/specs/kiem-dong-wp-spec-ref-7-r2.md`. Bản gốc của -6: `git show d3f97ccf1a5602959b527c00240c1f150d7d1fc9:ops/specs/kiem-dong-wp-spec-ref-6-r3.md`.
- Mọi nguồn khác như lượt 1 (prompt lượt 1 ở `ops/reviews/kiem-dong-wp-spec-ref-7-spec-review-1-codex/PROMPT.md`): mã khởi điểm 49300f3 ở `refs/ung49/heads/agent/kiem-dong-wp-spec-ref-6-r3-g1-claude`, nền cc8e782 (`refs/remotes/origin/master`), H3 ở `refs/h3b/...`, verdict -4 ở `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-4-r2-review`, verdict mã -6 ở 125de79, hồ sơ đặc tả -6 ở 58ee368. Hướng chủ kho đã chọn như lượt 1, không phải đối tượng tranh luận.

Kiểm, kèm bằng chứng tự đo (ghi tạm chỉ trong `scratch/`):
1. ĐỐI CHIẾU LƯỢT TRƯỚC cho F01, F02, F03 của lượt 1, mỗi finding một nhãn, đo lại (F03: dựng hai vế nền cc8e782 và đầu cherry-pick + bản thử, chứng minh phép so N6 mới bắt được ca "đạt → BO_QUA" và "đỏ → đạt" mà phép so cũ bỏ qua; F01: kiểm điều kiện danh tính mục 0 vế 4 với PROTOCOL đầu tệp và §8, đọc mã launcher/agy_route, không gọi agy; F02: Q7 mới phủ được vi phạm Q9 kiểu `raise CliSapDo("x") from None`).
2. Diff r1 → r2 chỉ gồm phần đã khai ở mục "Thay đổi so với r1"; chạy cả hai chế độ script mục 5c trên r2.
3. Kiểm lại Q9, Q10, bảy đối chứng HT-D5–HT-D11 và ràng buộc F811 (gồm `location.row` mới khai) trên bản thử của bạn; tìm đường thứ ba nếu có.
4. Mục 5b: bảng đếm cập nhật đúng ADR-0069 Q3, Q4.
5. Quét lại cả đặc tả theo lớp.

Không sửa tệp nào trong `clone/`. Không đẩy, không gọi API ghi, không dùng mạng ngoài. Viết VERDICT tiếng Việt vào `out/VERDICT.md`: đối tượng và phạm vi; mục ĐỐI CHIẾU LƯỢT TRƯỚC; bảng finding (finding mang sang giữ ID cũ, finding mới đánh số tiếp từ F04; class_slug giữ nguyên cho cùng gốc lỗi); bảng lớp gồm mọi lớp có finding và mọi lớp mở ở lượt 1; lần tính của lớp kế thừa nếu có finding. Ghi `out/verdict_lop.json` theo verdict_lop.v1 (packet_id kiem-dong-wp-spec-ref-7, loai dac_ta, luot 2, doi_tuong sha256 r2, doi_chieu đủ ba finding lượt 1). Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested
