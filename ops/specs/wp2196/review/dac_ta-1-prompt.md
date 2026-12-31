Bạn là reviewer độc lập, chỉ đọc, cho REVIEW ĐẶC TẢ lượt 1 của packet wp2196 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = a94ae9d639777906fd87ef09b1a57ff3bc2259d7 (nhánh ops/wp2196-spec-r1), trên base
  6504f7156defc7ff10f3270a222bd521b6aab081 (= refs/remotes/origin/master của bản sao này). Nhánh CHƯA được đẩy lên GitHub.
- Tệp đặc tả: ops/specs/wp2196.md, revision 1, sha256 0885c16617e4dcb4bd363d960d130d1e7d7d5f923c43a60fe24cd87a2dd557ff. Thứ định danh
  tệp là BĂM, không phải tên nhánh. Kiểm băm trước khi đọc. Hiện vật đo ở ops/specs/wp2196/do/ (bảng ở mục 9).
- wp2196 là kế nhiệm của wp2191, packet đã DỪNG CỨNG theo ADR-0069 Q4 sau ba lượt review đặc tả. Hồ sơ wp2191 ở ref
  refs/remotes/origin/ops/wp2191-spec-r1 (f180b70): ops/specs/wp2191.md và ops/specs/wp2191/review/ (ba báo cáo và verdict_lop). Hồ sơ
  wp2182 ở refs/remotes/origin/ops/wp2182-spec-r1. Mục 7 khai lớp kế thừa theo ADR-0069 Q3; kiểm lại số lần bằng cách tự đếm trên
  các verdict_lop. Đây là lượt 1 của wp2196 nên không có mục đối chiếu lượt trước của chính packet này; tuy vậy hãy kiểm các lỗ đã
  đo ở review wp2191 lượt 3 (F03, F05, F06, F07, F09, F11) xem lỗ nào còn áp được vào phạm vi hẹp này, lỗ nào đã ra ngoài phạm vi có
  lý do (mục 3, mục 8, #2197).
- Quyết định chủ kho (ghi hộ ở #2182 issuecomment-8229013857, -8229892184, và lựa chọn "Tách hẹp chỉ luật K2" ngày 31-12): E5; K2
  theo luật base B; `merge -s ours` gộp nhánh rẽ TRƯỚC B được cho qua; không dựng bộ chạy, helper hay bộ kiểm riêng, đo bằng đường có
  sẵn của kho; lỗ insteadOf tách sang #2197. Đừng báo các quyết định ấy là finding. Đặc tả không có lời miễn nào; đừng đòi đo Windows
  hay full mutant audit trong review đặc tả.

Việc của bạn:
1. Đọc docs/PROTOCOL_DA_PHIEN.md §3.2, §8, §8.3, §12, §20 và docs/adr/0060*, 0063*, 0068*, 0069*, 0072*, 0053*, 0055*, cùng
   .claude/skills/soan-spec/SKILL.md.
2. Đọc mã trên base: `_kiem_phien_ban_wf`, `_git_do`, `_1174_git_env`, `_khop_pr_run`, phần K2 của kiem-merge trong
   .claude/dev/packet_loop.py; `_c1106`, `_k2g_chay`, `chay_suite`, `_legacy_main`, `_phan_loai_giet`, `_co_sap_do`, bảng MUTANTS
   k2g2156 trong .claude/dev/packet_loop_test.py; `chay` trong .claude/dev/packet_loop_test_manh.py. Kiểm: M1 có giữ đúng bất biến
   không, còn lỗ nào trong phạm vi; mỗi tiêu chí A1–A14, R1, R2 làm được ĐỎ bằng đột biến nêu kèm không; đường đo do/tt_manh.py qua
   `packet_loop_test_manh.chay` có chấm đúng bằng `_legacy_main` không, có đường xanh giả nào với bốn điều kiện (a)–(d) của mục 5 không.
3. Tự đo, mỗi lượt một bản sao mới dưới /tmp: (a) do/tt_manh.py k2g2156_ trên clone sạch của base (đối chiếu do/tt_manh_nen.log), và
   ít nhất hai phản chứng của chính bạn cho bốn điều kiện (a)–(d); (b) do/k2_canh.py và ít nhất hai phản chứng mới cho M1; (c) mô
   phỏng M1 trên mã base (bản sao tạm) với fixture `_c1106` của vài ca bảng A, kiểm định dạng dòng stderr và rc. Thiếu công cụ hay
   quyền thì ghi not_measured.
4. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp. Dọn bản sao khi xong, và đừng
   để lại /tmp/.git.
5. Ghi bản ghi verdict_lop.v1 (packet_id wp2196, loai dac_ta, luot 1, doi_tuong = sha256 đặc tả r1) ra /tmp/wp2196-d1/dac_ta-1.json,
   kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2196-d1/dac_ta-1.json`.

Đầu ra (stdout): FINDINGS (mã, mức, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất); BẢNG LỚP (kèm số lần, tính kế thừa);
TỰ ĐO; đường dẫn verdict và kết quả kiem-verdict. Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
