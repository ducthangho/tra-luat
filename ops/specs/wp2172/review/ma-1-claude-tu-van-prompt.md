Bạn là reviewer độc lập, chỉ đọc, cho REVIEW MÃ lượt 1 của packet wp2172 trong kho ducthangho/tra-luat. Lượt này là review TƯ VẤN theo quyết định chủ kho: không phải K4, không phải audit, không đổi assurance; review K4 do Codex làm riêng, bạn không thấy kết quả của nó.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = H = 05df836582744cb2e756bd89cc11ba0947ad005a (nhánh cục bộ
  agent/wp2172-r2-g1-google_antigravity, CHƯA push), cha trực tiếp là master c2bd2a89bdcf2641c8a816a8fa221de77752a7d9 (base của
  lease, = refs/remotes/origin/master của bản sao này). Diff H so base chỉ chạm ba tệp: .claude/dev/idiom_py_test.py,
  ops/gate_output_doi_chieu_test.py, ops/canh_do_lien_tiep_test.py.
- Đặc tả đã đóng băng: ops/specs/wp2172.md r2, sha256 5e70d5f18bd36cc53df03cb72bd56e57fce4890599bf2fb28d722e31b2807520, ở commit
  0acde9e8325fa0477055a4abf2878204a8f735cd (đọc bằng `git show 0acde9e:ops/specs/wp2172.md`; thứ định danh là BĂM). Kiểm băm trước
  khi đọc. Hiện vật đo ở ops/specs/wp2172/do/ của commit ấy. Ref refs/remotes/origin/ops/wp2172-spec-r1 của bản sao này còn có các
  commit sau 0acde9e: hồ sơ review đặc tả lượt 2 (approve), biên nhận L2, đặc tả r3 (a5c03f6) và hồ sơ review đặc tả lượt 3. r3
  KHÔNG đóng băng và KHÔNG dùng: chủ kho quyết giữ Codex làm reviewer mã, nên r2 là đặc tả hiện hành. Hồ sơ đo trước review của H
  do phiên điều phối ghi ở ops/specs/wp2172/review/do-truoc-review-05df836/ trên ref ấy (khai báo, hãy tự đo).
- Lease: ops/leases/wp2172-r2-g1-google_antigravity.yaml trên refs/remotes/origin/ops/wp2172-r2-g1-lease (đã đăng lên Issue
  #2172). Mission #2170 R1 running.
- Cách H được tạo: executor Antigravity chạy headless không có quyền shell, nên chỉ sửa ba tệp theo ban-thu.diff; phiên điều
  phối (Claude) commit. Đây là khai báo, hãy tự đo.
- Bối cảnh lời miễn: chủ kho miễn CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge cho mọi packet của kế hoạch
  này, và chỉ chạy test tập trung trước approve. Đặc tả dùng lời miễn Windows và full mutant audit theo đường E (mục 6). Đừng đòi
  đo Windows hay full mutant audit. Lượt trọn bộ ops/gate_output_doi_chieu_test.py (khoảng 7,5 phút) theo lịch đo mục 5 chạy SAU
  approve; bạn không bắt buộc chạy nó.

Việc của bạn:
1. Đọc đặc tả r2 (mục 2, 4, 5, 6, 7), docs/PROTOCOL_DA_PHIEN.md §8, §8.3, §12 và docs/adr/0060*, 0068*, 0069*, 0072*.
2. Đo N1: trong một clone tạm dưới /tmp của base c2bd2a8, `git apply` ban-thu.diff (lấy từ commit 0acde9e), `git add -A`,
   `git write-tree`, so với `git rev-parse H^{tree}`.
3. Đo N2, N3 nếu môi trường cho phép, bằng chay2.sh của đặc tả ($DO là ops/specs/wp2172/do lấy từ 0acde9e ra một thư mục tạm
   dưới /tmp; cần capsh và quyền root; thiếu thì ghi not_measured, không suy ra đạt): bản ro và rw của H, idiom_py_test.py và
   canh_do_lien_tiep_test.py trọn bộ, gate_output_doi_chieu_test.py hai ca --mot-ca; bốn đột biến N3 trên bản ro, đối chiếu chữ
   ký. Mỗi lượt một clone mới dưới /tmp.
4. Đọc kỹ bốn dòng đổi: đúng một nghĩa; có chỗ nào khác trong ba tệp vẫn chép mode của checkout mà đặc tả phải phủ không;
   copyfile có đổi hành vi nào khác (symlink, quyền, metadata) mà bộ test dựa vào không. Quét lớp.
5. Kiểm write set: diff H so base đúng ba tệp của lease; không tệp nào ngoài write set. Kiểm commit message không ghi tên model.
6. Kế thừa: mục 7 đặc tả liệt kê chín lớp kế thừa; lớp nào tái xuất ở lượt này thì dùng đúng class_slug cũ.
7. KHÔNG sửa tệp nào trong thư mục làm việc, không đăng gì lên GitHub. Bản sao tạm chỉ đặt dưới /tmp; dọn khi xong, và đừng để
   lại /tmp/.git.
8. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2172, loai ma, luot 1, doi_tuong = H) ra /tmp/wp2172-mc1/ma-1-claude.json,
   rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2172-mc1/ma-1-claude.json`.

Đầu ra (stdout):
- Mục ĐỊNH DANH: H, cây của H, base, băm đặc tả đã kiểm.
- Mục ĐO: N1, N2, N3 với lệnh, rc, kết quả, hoặc not_measured kèm lý do.
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (gồm chín lớp kế thừa của mục 7, ghi lớp nào có finding ở lượt này).
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
