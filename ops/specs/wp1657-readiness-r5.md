# WP1634-C r5 — Chứng cứ bỏ nháp và tích hợp

Phạm vi của packet #1657 trong Mission #1634 là đúng phần C của hợp đồng dưới đây. Hợp đồng sản phẩm kế thừa từ `ff1b0dfca14235689f96ac8e5a83d25f9a109e8c:ops/specs/wp1634-r4.md`, SHA-256 `71bf59c7a1ca4ae36a190cb5ca0903fe556b1170b4c86d04de8bba2c5cad29ab`. Nội dung từ sau tiêu đề gốc được sao nguyên byte bên dưới. Hợp đồng điều phối của các phần khác giữ ở packet tương ứng.

Head sản phẩm đã review `c5919a5419ccf25e56250d6413797589571bfd1f` và tree `cea2a24de019b4690451b93b2afe79b948a44fe0`. Bản đính chính này chỉ xác lập định danh cho hồ sơ K1 trên đường chuẩn bị merge. Việc cấp quyền viết sản phẩm, phát model, miễn finding, bỏ qua gate, hợp nhất nhánh hoặc bật journal cần căn cứ riêng. Bảo toàn hồ sơ các generation trước.

Phạm vi nguồn đã xuất trong PR này gồm `.claude/dev/chay-cong-windows_test.ps1`, `.claude/dev/ci_dang_ky_test.py`, `.github/actions/registry-journal/test.cjs`, `.github/workflows/ci.yml`, `ops/ci_duong_nhanh_test.py`.

## Hợp đồng đã duyệt

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

## Phạm vi kế nhiệm

Đề nghị thay đổi `mcr-1634-04`, Mission #1634, supersedes_revision 3, affected_packets #1656 và #1657. Người đề nghị là Dispatcher theo chỉ đạo chủ kho «Tiếp tục sửa theo quy trình tới khi duyệt đi». Thẩm quyền phê MCR là chủ kho. Quyết định được ghi riêng bằng biên nhận bền gắn băm tệp này. R4 kế thừa hợp đồng r3 ở commit `a9524655fe6e5a6953172e038bde37b7926bffe9`, SHA-256 `8e54acd61b4fd37eea442d5f1a0ba9161a63a9f103f3c32d06774195766f26a8`. Giữ thứ tự A → B → C, lớp sensitive, tiêu chí biên nhận, ràng buộc 6 tệp và +450 dòng trên mỗi PR sản phẩm, ngân sách và mô hình tin cậy. Landed work impact = none. Risk change = decreased do kiểm nghiệm trước khi bật. Tình trạng proposed cho đến khi có quyết định dương gắn đúng băm.

| Packet | Base và ứng viên tại lúc đề nghị | Write set của sản phẩm |
| --- | --- | --- |
| A #1655 | A đã review, draft #1658 tại `12b315d2b0737e9bd7bf13226096f56e007d11c2` | Theo r3, các finding và chi phí throughput tiếp tục có hiệu lực |
| B #1656 | A → `7cb48c4c45ec7a8d0242b8ba3b16c56208341ea9` | `ops/ci_provenance_test.py`, `ops/registry_journal.py` |
| C #1657 | B → `195dc7e8bfcfc1b4bb6f64507bbc1008b246cb5b` | `.github/workflows/ci.yml`, `.claude/dev/ci_dang_ky_test.py`, `.claude/dev/chay-cong-windows_test.ps1`, `.github/actions/registry-journal/test.cjs`, `ops/ci_duong_nhanh_test.py` |
| Canary annex #1657 | C → `cec161aed712fe723a0832e827548f153f5c3cbf` | Nhánh probe riêng có workflow dispatch-only và `wp1634-canary/{run.py,latency.cjs,observe/action.yml,observe/index.cjs}` |

C thêm đúng một tệp của sản phẩm, `ops/ci_duong_nhanh_test.py`, để cập nhật oracle của fast path và phép ghim workflow. B giữ write set cũ. Annex có vòng đời và verdict riêng. Gói review chứa exact diff B/C/annex, disposition 20 finding, provenance và kết quả kiểm hẹp. Reviewer nhận nội dung ở kênh AGY riêng trên quota tích hợp, một conversation chung mỗi vòng; mỗi SHA có verdict riêng. Lưu công khai trên #1634, #1656 và #1657 metadata cùng loại đã duyệt gồm quyết định, số hiệu, SHA, write set, lease, handoff, finding, verdict và trạng thái. Source chỉ lên nhánh sản phẩm theo cổng publication. Prompt nghiệp vụ riêng, tệp thô trên máy và credentials nằm ngoài dữ liệu công khai.

## Tiêu chí đối chứng

1. Với B, baseline có positive, nonce, source và input khớp được dùng tiếp dù thiếu stdout thô. Cả ba engine kiểm đột biến cùng hai TU_KIEM phải cho oracle native đúng khi baseline không đọc được stdout. Chỉ thu sidecar child đích; skip/defer thuộc đúng suite hoặc ca, không cấp credit cho phần chưa đo.
2. Với C, chạy kiểm transport trong workflow, cả hai OS ở chế độ đo. Danh mục skip fast path và hash CI được kiểm bằng oracle gốc. Kết quả kế thừa chỉ rõ attempt nguồn, thời gian đo mới để null; parser và summary cũ vẫn tính được rc. Hàm dùng chung giữ cấu trúc workflow gốc. Required check dùng bước `python .claude/dev/ci_dang_ky_test.py --chay`. Windows tối đa 180 phút toàn job, Ubuntu và weekly 150 phút, từng bộ 5.400 giây.
3. Để cờ `WP1634_JOURNAL_ENABLED` tắt theo mặc định. Trước khi bật cho required check, đo trên cây C sản phẩm ở cả hai OS với checkout sạch qua đúng preamble và đường registry. Đo số ACK, độ trễ p50/p95, throttling, recovery và wall clock. Với 1.280 ACK dự kiến, so p95 × 1.280 với headroom 30 phút và báo mức quan sát thật. Canary nhỏ chỉ là một mẫu. Mọi quyền kích hoạt hosted và thay đổi biến rollout được xét riêng.
4. Annex đo đúng một ca và hai biến thể qua API/entry native. Attempt 1 phải chứng minh riêng từng unit, START của F05 bị ngắt trên Windows. Attempt 2 của cùng run_id, khi scope khớp, hai positive Windows và cả ba Ubuntu phải có đúng source attempt 1, F05 Windows chạy fresh. Sai tập, sai nguồn, sai status hay sai scope buộc bỏ claim thành công. Ghi riêng sửa lỗi lost-Finalize-ACK bằng readback, số lần REST/cache/PUT/GET, n/p50/p95 và 429/503. Giới hạn phép thử là exit tiến trình và Re-run all, không đại diện cho runner timeout hoặc scheduling Re-run failed jobs.
5. Quyền đề nghị cho Dispatcher ở r4 là cấp lại lease executor B/C generation 2 theo write set trên và annex riêng, cấp reviewer read-only chung B/C/annex trên quota đã có và ghi biên nhận trong từng vòng sửa/review cùng phạm vi đến khi đủ approve. Bảo toàn source cục bộ, quét holder và xác nhận lùi/đổi generation trước khi chính thức giao/push; A giữ grant/PR cũ. Review trước khi đưa sản phẩm ra nhánh công khai. Nếu đổi phạm vi thẩm quyền thì ghi thay đổi cụ thể. Không phát paid AI. Chủ kho audit/cho phép merge trên SHA cuối theo E5. Quyết định ký spec/lease không đồng thời cấp quyền hosted, bật cờ hay merge.

[Mission #1634](https://github.com/ducthangho/tra-luat/issues/1634) · [B #1656](https://github.com/ducthangho/tra-luat/issues/1656) · [C và canary #1657](https://github.com/ducthangho/tra-luat/issues/1657)
