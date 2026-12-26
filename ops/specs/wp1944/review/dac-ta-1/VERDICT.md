verdict: blocked
reviewed_sha: b08e6f651a01bfafc5b03287a913ec0cd96c5554
reviewed_tree: 580de91b4c4787766743e44fa188f001c5839a54
spec_sha256: 84661e2d98c9728a925166aa70b16351f4536af68823219118ef8fc80b221cf8
reviewer: Codex (OpenAI, GPT-6), phiên API dùng shell cục bộ

## FINDING

### F14 · P2 · `nguon-ngay-git-chua-neo`

Sửa G3 (dòng 63), rồi cập nhật G1, G5, patch và các blob liên quan. G3 đã chốt được lựa chọn giữa `rev-list` và `log %ct`, nhưng phép chiếu vẫn có thể biến ngày âm thành ngày cũ hợp lệ, trái hệ quả giữ ngày âm mà chính G3 công bố. Trên mã đóng băng, Git 2.43.0 trả rc 0 và in ngày `1` cho commit có trường committer `-18446744073709551615 +0000`. Lượt làm thật trên kho bare, có trần 100, xếp nhánh là `da_lam`, tạo tag rồi xoá nhánh. Commit còn qua tag, nhưng tên nhánh mất. `-1` hiện cùng ca được giữ. Lệnh `TMPDIR="$PWD/evidence" python3 -B evidence/probes.py projection`, [log](evidence/projection.log).

Cùng phép chiếu còn phụ thuộc commit-graph trong gương. Trước khi ghi graph, `-9223372036854775808` ra `9223372036854775808`, sau khi ghi graph cùng SHA ra `0`. `99999999999` đổi thành `14100654079`. Cần neo phép đọc đúng SHA vào dữ liệu committer gốc, đọc theo lô, giữ cam kết bỏ qua replace refs, và nói rõ cách xử dấu âm, tràn, ngày 0, khoảng trắng và múi giờ. Thêm đối chứng có và không có commit-graph và đối chiếu biên nhận, nhánh và tag trên cả hai. Thay đổi cách lấy ngày phải có revision mới vì blob đã khóa.

### F15 · P3 · `kiem-pham-vi-them-lenh-ngoai-muc-tieu`

Sửa dòng 81 để đối chiếu mục cây Git theo cả mode, loại và blob, và ghi mode B/T trong bảng dòng 41–45. Phản chứng chèn mã M2 đổi blob và bị A1 chặn. Tuy nhiên, câu “T có đúng một nội dung hợp lệ” chỉ đúng với bytes của từng blob. `bash evidence/tree.sh` dựng hai cây trên cùng nền: bản áp nguyên patch `3bf54f0140e8fc7ba592602d4db8087c8eae3cb6` và bản thêm bit thực thi cho `ops/don_rac.py` `5429eec344509021f4af8e3117d1c5307272e439`. Cả hai cùng ba đường dẫn, cùng ba blob, `diff --check` rc 0. Mode từ `100644` thành `100755` nằm ngoài ý định bản vá và có thể mở cách gọi trực tiếp của script. Workflow dùng `python3 ops/don_rac.py`, vì vậy phản chứng mode không chứng minh mất nhánh hay sai biên nhận. [Log](evidence/tree.log)

### F16 · P3 · `fixture-phu-thuoc-moi-truong-may`

Sửa lời khai G5 dòng 65 hoặc ghim ngày của các commit trong fixture theo đúng phạm vi lời khai. `Kho.nhanh` truyền ngày tường minh, còn commit gốc và commit merge của `Kho` gọi `g` không có `luc` và nhận ngày từ môi trường hoặc giờ máy. `GIT_COMMITTER_DATE=invalid GIT_AUTHOR_DATE=invalid python3 -B trial/ops/don_rac_test.py --mot-ca y02_hai_dot_cua_packet_khong_xet_tuoi` trả rc 4 từ phép dựng commit gốc với `fatal: invalid date format: invalid`, trước khi ca tới chốt tuổi. Cách vá cho cả lớp là khai chính xác ngày nào fixture đã ghim, hoặc chuẩn hóa cả hai biến mặc định tại helper và giữ các ca cần override có chủ đích. Đây là giới hạn của bộ kiểm và lời khai, chưa thấy đường làm sai lượt dọn. [Log](evidence/invalid-env.log)
