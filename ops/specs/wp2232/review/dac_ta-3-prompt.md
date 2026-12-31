Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 3 của packet wp2232 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = 9b4469e9fd65b46942216329f21e0d3f86a2b39a (nhánh ops/wp2232-spec-r1), trên base
  a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43 (origin/master lúc soạn). Nhánh CHƯA được đẩy lên GitHub; cha của nó là 545aa18 (nhánh
  ops/wp2217-spec-r1, đã đẩy).
- Tệp đặc tả: ops/specs/wp2232.md, revision 3, sha256 2b82542f6c7efc7a54238469cecc12bb2ae5354354e823d7494c5d4ec3b48105. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2232/do/ (bảng ở mục 9).
- wp2232 là kế nhiệm của wp2217. Đặc tả wp2217 r3 (ops/specs/wp2217.md trên cùng nhánh, sha256
  c710ed5c230e1824eeb8e8dcf3e35359437c22d5e9a3c7ab94234adad11ca689) được review lượt 3 approve, 0 finding (hồ sơ
  ops/specs/wp2217/review/ ở 545aa18), chủ kho duyệt băm, nhưng hết khớp base sau PR #2221 (wp2208): nền k2g2156_ đổi từ 34 đột biến,
  hai dòng ĐỎ sang 37 đột biến, 0 dòng ĐỎ. wp2232 r1 khai chỉ đổi theo base. Dùng
  `git diff --no-index <(git show HEAD:ops/specs/wp2217.md) <(git show HEAD:ops/specs/wp2232.md)` và
  `git diff --name-status 545aa18:ops/specs/wp2217/do HEAD:ops/specs/wp2232/do` để thấy phần đổi. Kiểm lời khai "chỉ đổi theo base":
  mọi đoạn đổi phải do base mới, mọi con số phụ thuộc nền phải đã đổi, không đoạn nào của wp2217 r3 còn mang số của base cũ.
  Phần giữ nguyên của r3 vẫn thuộc đối tượng review, nhưng finding trên phần ấy phải nói vì sao base mới làm nó sai, hoặc vì sao
  review lượt 3 của wp2217 đã bỏ sót (kèm bằng chứng tự đo).
- Lượt trước: review lượt 2 trên r2 (c18380b), báo cáo và verdict ở ops/specs/wp2232/review/ (commit def3801, cùng nhánh):
  dac_ta-2-codex-stdout.md, verdict_lop/dac_ta-2.json; lượt 1 cũng ở đó. Dùng `git diff c18380b HEAD` để thấy phần r3 đổi. Bắt buộc
  mục ĐỐI CHIẾU LƯỢT TRƯỚC: xếp F47 lượt 2 (P2, doi-chung-va-do-phu-r1, hai biểu hiện) và F48 lượt 2 (P3, moc-do-va-bo-dem) vào CHƯA
  VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. r3 đổi cách làm: phép đo trước lease chốt vào ĐẦU VÀO (ba tệp mã
  trùng byte với a1d97f0, hoặc packet_loop_test.py khác đúng bản vá đóng băng của wp2195 theo patch-id) thay cho đo đầu ra dẫn xuất.
  Chạy lại khối lệnh ở đầu tệp theo đúng văn bản trên các trường hợp của do/truoc_lease_dau_vao.log và trên phản chứng của chính bạn;
  xét cả hướng ngược: khối ấy có chặn oan một base mà mọi số của đặc tả vẫn đúng không, và lời khai "vì sao đủ" có đúng không. Với
  F48, đối chiếu từng ô của bảng mục 7 với blob của revision được nêu (fb2a455 là r1, c18380b là r2). Mục sổ xet_lai_cach_lam của lượt 2:
  Issue #2232 comment 8262074572 (bản chiếu: 8262069785); kiểm nó theo ADR-0069 Q6.
- Lượt này là lời gọi Codex thứ ba của wp2232, lời gọi đầu tiên trên r3, revision cuối được review theo ADR-0069 Q2. Hai lớp đang ở lần
  4: lần 5 là dừng cứng; quét kỹ cả hai lớp trước khi báo.
- QUYẾT ĐỊNH CHỦ KHO từ wp2206 r3 ("Soạn r3 thu hẹp", 31-12-2026): K2 KHÔNG bảo đảm trước kênh cấu hình Git (mọi khoá qua GIT_CONFIG_*,
  GIT_CONFIG_PARAMETERS, tệp cấu hình hệ thống/toàn cục/của kho, gồm remote.*.uploadpack, url.*, protocol.*); kênh ấy đi nguyên vẹn qua
  M1 và thuộc nợ Issue #2197. Đừng báo một phản chứng CHỈ dùng kênh cấu hình là finding. Vẫn báo finding khi: một biến môi trường
  GIT_* ngoài danh sách cho phép, hay một nguồn đồ thị cục bộ, đổi được kết luận K2; đặc tả khai ranh giới ấy không nhất quán; một ca
  hay đột biến không làm được điều đặc tả nói.
- Quyết định chủ kho "Thu hẹp bằng chứng R3" (wp2217): R3 chỉ đọc ba tín hiệu gate; khoảng hở F45 lượt 1–3 của wp2211 ở mục 8 điểm 7
  và nợ #2201. Đừng báo khoảng hở đã khai ấy là finding, vẫn báo nếu đặc tả khai sai về nó.
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184): E5; K2 theo luật base B; môi trường Git dựng sẵn thay cho
  danh sách từ chối; `merge -s ours` gộp nhánh rẽ TRƯỚC B được cho qua; ca test theo khuôn `k2g2156_` có sẵn (`_k2g_chay`) và bộ chấm
  hiện hành, KHÔNG dựng trình bọc, phép đo đặc trưng fixture hay trình chạy lỗi Git mới. Các lỗ của giàn test đã tách thành nợ Issue
  #2201 và khai ở mục 3, mục 8. Đừng báo các quyết định ấy hay các lỗ đã khai ấy là finding. Báo finding khi: M1 sai; một lỗ giàn
  test KHÔNG nằm trong danh sách đã khai; đặc tả khai sai về chính nó (số đếm, tệp kỳ vọng, tham chiếu, giờ đo, base của log); một ca
  hay đột biến trong bảng mục 5 không làm được điều đặc tả nói với khuôn hiện có. Đặc tả không có lời miễn nào; đừng đòi đo Windows
  hay full mutant audit trong review đặc tả.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §12, §20 và docs/adr/0060*, 0063*, 0068*, 0069*, 0072*, 0053*, 0055*, cùng
   .claude/skills/soan-spec/SKILL.md.
2. Đọc mã trên base a1d97f0: `_kiem_phien_ban_wf`, `_git_do`, `_1174_git_env`, `_khop_pr_run`, `_kiem_ci`, phần K2 của kiem-merge
   trong .claude/dev/packet_loop.py; `_c1106`, `_k2g_chay`, `_k2g_copy_run`, các ca `_k2g_a*`, bảng CASES/MUTANTS k2g2156 (gồm ba
   đột biến PR #2221 thêm), `_legacy_main` trong .claude/dev/packet_loop_test.py; `chay` trong .claude/dev/packet_loop_test_manh.py.
   Kiểm: M1; mỗi ca A1–A20 với tham số `_k2g_chay` và điều kiện dựng ở mục 4 có làm đúng kết luận trên M1 và đổi màu dưới đột biến
   kèm theo không; ba tệp kỳ vọng và tám điều kiện mục 5 có khớp nhau, khớp R1, khớp số đếm khai không; thay đổi của PR #2221 (mặc
   định `_k2g_copy_run`, ba đột biến mới) có xung đột với M1, với bốn đột biến đổi mỏ neo hay với ca mới nào không.
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) do/tt_manh.py k2g2156_ trên clone sạch của base a1d97f0 và ba lệnh diff của mục 5
   trên log ấy (đối chiếu số dòng lệch khai ở mục 5, kể cả diff thứ hai với ky_vong_do.txt 0 byte); (b) mô phỏng M1 trên mã base (bản
   sao tạm) cùng một số ca bảng A dựng bằng `_k2g_chay`, kiểm rc và chuỗi `phai2`, và đột biến kèm theo đổi màu; (c) đo lại ít nhất
   một log mà mục 9 khai đã đo lại trên a1d97f0 (doi_chung_tu_kiem.log hay k2_lich_su_a1d97f0.log) và so với tệp trong kho. Thiếu
   công cụ hay quyền thì ghi not_measured.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2232, loai dac_ta, luot 3, doi_tuong = sha256 đặc tả r3) ra /tmp/wp2232-d3/dac_ta-3.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2232-d3/dac_ta-3.json --truoc ops/specs/wp2232/review/verdict_lop/dac_ta-2.json`.

Đầu ra (stdout): ĐỐI CHIẾU LƯỢT TRƯỚC; FINDINGS (mã mới từ F49, mã cũ giữ nguyên nếu cùng lớp, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); BẢNG LỚP (kèm số lần, tính kế thừa);
TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
