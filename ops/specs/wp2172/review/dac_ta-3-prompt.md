Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 3 của packet wp2172 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = a5c03f6695e387c05aa3945c2c59a2d8d9201106 (nhánh ops/wp2172-spec-r1); chuỗi:
  0acde9e (r2, bạn đã approve ở lượt 2) → 037b1c1 (hồ sơ lượt 2) → 64cbb2a (biên nhận L2 bộ xử lý Mission) → a5c03f6 (r3).
- Tệp đặc tả: ops/specs/wp2172.md, revision 3, sha256 e6a3df0e1074b4ce8cecacc6410cd893f9f45ed888083f869c5adc5d736c1d16.
  Thứ định danh tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc.
- Vì sao có r3: r2 đã đóng băng (mục sổ #2172 issuecomment-8216055368), có lease g1 (ops/leases/wp2172-r2-g1-google_antigravity.yaml
  trên nhánh origin ops/wp2172-r2-g1-lease, đã đăng ở #2172 issuecomment-8216434583; có ở refs/remotes/origin/ops/wp2172-r2-g1-lease của bản sao này), Agy đã thi công ra commit 05df836 (chưa push; có ở refs/remotes/origin/agent/wp2172-r2-g1-google_antigravity của bản sao này;
  hồ sơ đo trước review ở ops/specs/wp2172/review/do-truoc-review-05df836/). Chủ kho rồi quyết đổi reviewer mã từ Codex sang Claude
  (ghi hộ #2172 issuecomment-8216803562); Change Request mcr-gh-2170-1 ở #2170 issuecomment-8216811806. Bạn không cần truy cập GitHub;
  coi các URL ấy là ngữ cảnh. r3 đổi: tiêu đề, trạng thái, dòng mission_issue, câu executor/reviewer ở mục 1, revision trong khối
  YAML, mốc 4 của mục 6, một gạch mới ở mục 7 về commit 05df836, luat_dung, bảng lịch sử. So `git diff 0acde9e a5c03f6 -- ops/specs/wp2172.md`.
- Chín lớp kế thừa ở mục 7 giữ nguyên class_slug.
- Bối cảnh lời miễn: chủ kho miễn CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge cho mọi packet của kế hoạch
  này. Đặc tả dùng lời miễn Windows và full mutant audit theo đường E (mục 6), KHÔNG dùng lời miễn CI hậu merge. Đừng đòi đo
  Windows hay full mutant audit.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.1, §3.1.1, §3.2, §4, §5, §8, §12, §20 và docs/adr/0034*, 0060*, 0063*, 0067*, 0068*, 0069*, 0072*.
2. Mục ĐỐI CHIẾU LƯỢT TRƯỚC: lượt 2 approve, 0 finding (ops/specs/wp2172/review/verdict_lop/dac_ta-2.json); ghi rõ không có finding
   nào để xếp, và xác nhận phần r2 không bị r3 làm hỏng.
3. Trọng tâm: đổi reviewer mã sang Claude có giữ được độc lập (ADR-0034, ADR-0063 đường model, protocol §8) không, khi executor là
   Antigravity (gemini) và phiên điều phối là Claude (phiên đã commit hộ H); đổi reviewer có buộc đổi gì khác trong đặc tả không
   (trần lời gọi, khối hợp đồng, năm trường phái sinh của mục 1.1, Mission); việc giữ commit 05df836 làm ứng viên H dưới lease g2
   có hợp lệ không. Nếu thấy cần, tự đo: dựng T(H) theo N1 trên base c2bd2a89bdcf2641c8a816a8fa221de77752a7d9 (là refs/remotes/origin/master
   của bản sao này nếu có; thiếu thì ghi not_measured) bằng clone mới dưới /tmp.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và
   đừng để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2172, loai dac_ta, luot 3, doi_tuong = sha256 của đặc tả r3) ra
   /tmp/wp2172-d3/dac_ta-3.json, rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2172-d3/dac_ta-3.json --truoc ops/specs/wp2172/review/verdict_lop/dac_ta-2.json`.

Đầu ra (stdout):
- Mục ĐỐI CHIẾU LƯỢT TRƯỚC.
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (mọi lớp đã xét, kể cả chín lớp kế thừa và lớp không có finding).
- Mục TỰ ĐO: lệnh, rc, kết quả, hoặc not_measured kèm lý do.
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
