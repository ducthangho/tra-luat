Bạn là reviewer độc lập, chỉ đọc, cho REVIEW MÃ lượt 1 của packet wp2130 trong kho ducthangho/tra-luat.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

Đối tượng:
- Thư mục làm việc hiện tại là clone của kho, HEAD = H = 84141ff536eb423b109eec0bb721cb3e05e076f7 (nhánh cục bộ
  agent/wp2130-r3-g1-google_antigravity, CHƯA push), cha trực tiếp là master 82cec991191d436ff5d2133abd31df8851af2cf5 (base
  của lease). Diff H so base chỉ chạm hai tệp: docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md và
  docs/adr/0069-dung-som-vong-va.md.
- Đặc tả đã đóng băng: ops/specs/wp2130.md r3, sha256 679018bbccc077f0c10fbe3fa118621f7836018f636172b7ee92539cdd347efb.
  Tệp KHÔNG có trong H. Lấy bằng `git fetch origin ops/wp2130-spec-r1` rồi `git show FETCH_HEAD:ops/specs/wp2130.md`
  (nhánh có thể đã bị xoá sau này; thứ định danh là BĂM, không phải tên nhánh). Kiểm băm trước khi đọc. Hiện vật đo ở
  ops/specs/wp2130/do/ và bốn lượt review đặc tả ở ops/specs/wp2130/review/ trên cùng nhánh ấy.
- Lease: ops/leases/wp2130-r3-g1-google_antigravity.yaml trên nhánh origin/ops/wp2130-r3-g1-lease (đã đăng lên
  Issue #2130). Mission #2139 đang running.
- Cách H được tạo: executor Antigravity chạy headless không có quyền shell, nên chỉ sửa hai tệp theo
  ops/specs/wp2130/do/ban-thu.diff; phiên điều phối commit. Đây là khai báo, hãy tự đo.

Việc của bạn:
1. Đọc đặc tả r3 (mục 4, 5, 6, 7), docs/PROTOCOL_DA_PHIEN.md §8, §8.3, §12 và docs/adr/0060*, 0067*, 0068*, 0069*.
2. Đo N1: trong một clone tạm dưới /tmp của base 82cec99, `git apply` ban-thu.diff (lấy từ nhánh đặc tả), `git add -A`,
   `git write-tree`, so với `git rev-parse H^{tree}`. Đo N2 trên H: `python3 .claude/dev/packet_loop.py adr-song --root .`
   và `... doctrine-scan --root .`, ghi rc và dòng kết luận. Chạy thêm `python3 scripts/tl.py doc-claims-check --strict`
   nếu chạy được (ghi rc; không chạy được thì ghi not_measured). N3 là CI PR, chưa có: ghi not_measured.
3. Đọc kỹ văn bản mới trong hai ADR: luật cắt chữ ký có đúng một nghĩa không; có mâu thuẫn với phần còn lại của ADR-0067,
   ADR-0069 Q6 hoặc protocol không; câu trỏ có trỏ đúng mục không; có chép doctrine sang tệp khác không; phạm vi áp
   (comment cũ từ lúc land) có rõ không. Quét lớp: một lỗi văn bản thì tìm mọi chỗ cùng dạng trong diff.
4. Kiểm write set: diff H so base đúng hai tệp của lease; không tệp nào ngoài write set.
5. Kế thừa: mục 7 đặc tả liệt kê các lớp kế thừa; lớp nào tái xuất ở lượt này thì dùng đúng class_slug cũ.
6. KHÔNG sửa tệp nào trong thư mục làm việc. Bản sao tạm chỉ đặt dưới /tmp.
7. Ghi bản ghi verdict_lop.v1 của lượt này (packet_id wp2130, loai ma, luot 1, doi_tuong = H) ra /tmp/wp2130-m1/ma-1.json,
   rồi kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2130-m1/ma-1.json`.

Đầu ra (stdout):
- Mục ĐỊNH DANH: H, cây của H, base, băm đặc tả đã kiểm.
- Mục ĐO: N1, N2, doc-claims-check, N3 với lệnh, rc, kết quả.
- Mục FINDINGS: mỗi finding có mã, mức P0–P3, class_slug, vị trí, mô tả, bằng chứng tự đo, đề xuất sửa.
- Mục BẢNG LỚP (gồm các lớp kế thừa của mục 7, ghi lớp nào có finding ở lượt này).
- Đường dẫn bản ghi verdict_lop và kết quả kiem-verdict.
- Dòng KHÔNG RỖNG cuối cùng của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.
