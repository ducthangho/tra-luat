Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Việc: REVIEW ĐẶC TẢ (chưa có mã) lượt 3, packet kiem-dong-wp-spec-ref-7, revision 3 (revision cuối được phép theo ADR-0069 Q2), Issue #1985. SHA giao: b80030d06b5a70209efcda9ed8d52249bc923527 (clone ở `clone/`, HEAD detached). Lý do lượt Codex này (ADR-0052): lượt 2 changes_requested với F04 P2; r3 đặt một chốt chung Q12 cho cả lớp acceptance-observation theo mục sổ xet_lai_cach_lam issuecomment-8123297445 (lần tính 4; lần kế tiếp là dừng cứng).
- Đối tượng: `ops/specs/kiem-dong-wp-spec-ref-7-r3.md`, sha256 9067262c311c8eaac49a3e1c1cb312c8cd31bb6ac9111a2f203b2b8285118c4a, blob 5cdd14aba0d9a0010c4e23c5f97fed4c624c42f9. Kiểm băm trước khi đọc.
- Lượt trước: `ops/reviews/kiem-dong-wp-spec-ref-7-spec-review-2-codex/VERDICT.md`, `ops/specs/kiem-dong-wp-spec-ref-7/review/verdict_lop/dac_ta-2.json` (lượt 1: `...-review-1-codex/`, `dac_ta-1.json`). Bản vá: `git diff efcbd0b:ops/specs/kiem-dong-wp-spec-ref-7-r2.md b80030d:ops/specs/kiem-dong-wp-spec-ref-7-r3.md`.
- Nguồn khác như lượt 1 và 2 (xem PROMPT.md của hai lượt ấy trong `ops/reviews/`): mã khởi điểm 49300f3 ở `refs/ung49/heads/agent/kiem-dong-wp-spec-ref-6-r3-g1-claude`, nền cc8e782 (`refs/remotes/origin/master`), H3 ở `refs/h3b/...`, verdict -4 ở `refs/remotes/origin/ops/kiem-dong-wp-spec-ref-4-r2-review`. Hướng chủ kho đã chọn như các lượt trước, không phải đối tượng tranh luận.

Kiểm, kèm bằng chứng tự đo (ghi tạm chỉ trong `scratch/`):
1. ĐỐI CHIẾU LƯỢT TRƯỚC cho F04: tự hiện thực Q12 tối thiểu trên bản thử Q9–Q10 của bạn (cherry-pick 00e522e..49300f3 lên cc8e782), chạy phản chứng F04 của lượt 2 bằng cách tiêm DƯỚI bộ ghi (như Q12 hướng dẫn) cho N2, I, G và tiêm trong tiến trình con cho N1; bỏ tiêm thì 29/29 đạt; kiểm hàng I rc âm, X08, Y15–Y17 và một mẫu hàng DB giữ kết quả; chạy HT-D12–HT-D14 và đối chứng chép F04 trên bản sao HT-D12.
2. Bảng 11 đường của Q12: tìm đường thứ mười hai mà lỗi hạ tầng (không phải hành vi sản phẩm) vẫn thành GIET dưới Q8+Q9+Q10+Q12; thấy thì báo kèm phản chứng chạy được.
3. Trần: đo lại +450/450 với bản thử của bạn; xét câu "sát trần ⇒ dừng trước review (E2)" có đúng ADR-0053, ADR-0069.
4. Diff r2 → r3 chỉ gồm phần đã khai; script mục 5c cả hai chế độ trên r3; mục 5b đúng ADR-0069 Q3, Q4.
5. Quét lại cả đặc tả theo lớp.

Không sửa tệp nào trong `clone/`. Không đẩy, không gọi API ghi, không dùng mạng ngoài. Viết VERDICT tiếng Việt vào `out/VERDICT.md`: đối tượng và phạm vi; mục ĐỐI CHIẾU LƯỢT TRƯỚC (F04); bảng finding (finding mang sang giữ ID, mới đánh số từ F05; class_slug giữ nguyên cho cùng gốc lỗi); bảng lớp gồm mọi lớp có finding và mọi lớp mở ở lượt 2; lần tính lớp kế thừa nếu có finding. Ghi `out/verdict_lop.json` theo verdict_lop.v1 (packet_id kiem-dong-wp-spec-ref-7, loai dac_ta, luot 3, doi_tuong sha256 r3, doi_chieu đủ finding lượt 2). Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested
