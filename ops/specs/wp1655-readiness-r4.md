# WP1634-A r4 — Chứng cứ bỏ nháp và tích hợp

windows: required

Lượt chuẩn bị tích hợp đo A trên Windows vì action quản lý tiến trình con và truy cập hệ thống tệp. Lưu cặp nền/ứng viên cùng máy theo M3.

Phạm vi của packet #1655 trong Mission #1634 là đúng phần A của hợp đồng dưới đây. Hợp đồng sản phẩm kế thừa từ `a9524655fe6e5a6953172e038bde37b7926bffe9:ops/specs/wp1634-r3.md`, SHA-256 `8e54acd61b4fd37eea442d5f1a0ba9161a63a9f103f3c32d06774195766f26a8`. Nội dung từ sau tiêu đề gốc được sao nguyên byte bên dưới. Hợp đồng điều phối của các phần khác giữ ở packet tương ứng.

Head sản phẩm đã review `12b315d2b0737e9bd7bf13226096f56e007d11c2` và tree `00a94c91fdfbba8cf7a1ca03f6123ecffeadfdf1`. Bản đính chính này chỉ xác lập định danh cho hồ sơ K1 trên đường chuẩn bị merge. Việc cấp quyền viết sản phẩm, phát model, miễn finding, bỏ qua gate, hợp nhất nhánh hoặc bật journal cần căn cứ riêng. Bảo toàn hồ sơ các generation trước.

Phạm vi nguồn đã xuất trong PR này gồm `.github/actions/registry-journal/action.yml`, `.github/actions/registry-journal/index.cjs`.

## Hợp đồng đã duyệt

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

## Nguồn và thẩm quyền

Packet #1634, revision 3, trạng thái proposed. Base công khai `0587d3c5656ab32fd494bb92cd9d0db3a1475193`, tree `d31f1cbc41ba2b639fea179f0c0d5c1e7205b430`. Chủ kho đã quyết định triển khai và đặt 180 phút cho toàn job Windows, 150 phút cho Ubuntu, giữ trần mỗi bộ 5.400 giây. R3 mở rộng r2 từ biên nhận của bộ đến từng ca, đột biến và tự kiểm trong ci_provenance. R2 có advisory approve tại `517acde5c1e32c228ec0331cc4039e8b752cdc4f`, SHA-256 đặc tả `52a794ce79ebb65bc5bd3be7963ff520dfd684b1d68bd939678e0e2c591affd4`. [Intake](https://github.com/ducthangho/tra-luat/issues/1634#issuecomment-7478670550)

Sự cố hosted gốc giữ 15/20 verdict tại H `5bb53005ac67393a0b8d271acd23c020e802ddc8`, merge `8c7790642be1756e8528d1a6f5bf7b46c8de6d82`. Phép đo Windows độc lập trên merge đó đã xác nhận 92 ca, 524 đột biến và hai tự kiểm bằng đường native. Gói C91 có SHA-256 `b5a5e2d842aa0bafc45bb60cb6d71d323f0c5993865d02a4d8c66e4412842156`. Các nguồn này làm oracle và đường cơ sở khi kiểm R3. [Job bị hủy](https://github.com/ducthangho/tra-luat/actions/runs/47766691346/job/146455267625)

## Ba phần có thể giao độc lập

Cùng đích #1634, thứ tự áp dụng A → B → C. A cung cấp transport, B thêm đường native opt-in, C bật đường thực trên required check. Theo numstat của candidate, phần A có 2 tệp +399, phần B có 2 tệp +384/−2, phần C có 4 tệp +390/−29. Commit đặc tả tính riêng. Mỗi phần nằm trong ngưỡng 6 tệp và +450 dòng của ADR-0053. Nếu Dispatcher chọn một packet duy nhất vượt trần, cần lập hồ sơ nâng trần trước review. Phương án mặc định cần ba packet và ba PR riêng có dependency. Sau khi A được tiếp nhận, ghim base mới cho B; sau B, ghim base mới cho C. Ba commit trong cùng một PR vẫn tính toàn bộ 8 tệp và toàn bộ số dòng thay đổi.

| Phần | Đường dẫn |
| --- | --- |
| A | `.github/actions/registry-journal/action.yml`, `.github/actions/registry-journal/index.cjs` |
| B | `ops/registry_journal.py`, `ops/ci_provenance_test.py` |
| C | `.github/workflows/ci.yml`, `.claude/dev/ci_dang_ky_test.py`, `.claude/dev/chay-cong-windows_test.ps1`, `.github/actions/registry-journal/test.cjs` |

`review_class=sensitive`. Chấp nhận kết quả từ attempt trước tác động tiêu chí required check, áp dụng E5 và ADR-0067. Chủ kho ghi nhận băm r3, chỉ đích danh quyền cho Dispatcher phát lease #1634 theo 3 phạm vi trên, rồi audit SHA cuối và duyệt riêng trước merge. Dispatcher gắn Mission và class thực, xác nhận generation/base/holder của từng lease, kinh phí review và reviewer độc lập trước khi phát công việc chính thức. #1521, PR #1607 còn mở và có giao ở registry. Quét holder lại sát lúc cấp. Thay đổi upstream phải cập nhật băm, đối chứng và dữ liệu chi phí. Quỹ 8 lượt #1642 thuộc Mission khác. Candidate được làm trong checkout riêng theo chỉ thị triển khai. Số cuộc gọi model mới và số lượt hosted thực chi cho candidate hiện bằng 0.

## Hợp đồng thực thi và bằng chứng

1. Job `gate-registry` đặt biểu thức Windows 180, Ubuntu 150. Trình đọc PowerShell nhận đúng biểu thức với job đó. Workflow weekly Ubuntu dùng timeout 150. Fast path giữ điều kiện cũ. Lệnh nghiệp vụ và nơi phát `TỔNG` là `python .claude/dev/ci_dang_ky_test.py --chay`. Action phía trước khởi động broker, cấp capability loopback cho registry. Tuần/local dùng đường cũ. Bộ con thường bị gỡ capability khỏi env. Bộ provenance lấy client trước khi khởi động child thật.
2. Store là Results cache v2 của GitHub, một ACK cho inventory và một ACK cho mỗi sự kiện. Cache UTF-8 riêng dùng version riêng, tên exact, không extract archive. Mỗi lần ghi đòi Create, PUT blob, Finalize có ID dương. Mất phản hồi sau ghi thì đọc lại đúng bytes. Lỗi khi ghi không cấp pass. SHA/tree, ref, repo nguồn, run, job/matrix, image/version, arch, toolchain, workflow và lệnh nằm trong namespace. Mỗi đơn vị có hạng mong, target, digest inputs, variant và attempt. Tên OS/job được ràng buộc vào khóa kể cả hai OS cùng run.
3. Broker tạo Ed25519 mới trong bộ nhớ, ghi public key trong bước `Registry journal`. Orchestrator chạy lại xác thực metadata run, repo head, event, head, đúng workflow, đúng matrix job, bước producer thành công và đúng một marker trong khung log của action. Mọi manifest/START/END được ký. Nguồn fork, môi trường thiếu, key/log mất, blob đã bị GitHub thu hồi, chữ ký sai, key prefix khác hay kết quả chưa xác định đều không cấp reuse. Quyền GITHUB_TOKEN chỉ gồm `actions: read` và `contents: read` tại job. Blob đi tới dịch vụ Results bằng token runtime do Actions cấp cho local JS action.
4. Ghi plan trước giao đơn vị, ghi START ra khỏi máy trước gọi runner, ghi END ngay lúc worker kết thúc rồi đợi ACK. Outer giữ song song và thứ tự log nghiệp vụ. Inner dùng `chay_con`, kiểm sáu trường/nonce/rc thật, bốn bảng mutation/control nguyên bản, hạng `phan_hang`, `hop_thanh`, `tinh_ket_cuc`. Sidecar native hợp lệ, tên ca, trạng thái, mã thoát, SHA stdout và thời gian được lưu. Nhánh rc=3/4 của mutation được xét theo oracle, hạng của từng TU_KIEM xét đúng kỳ vọng của hàng đó. Skip quan sát được thể hiện ở receipt, tách khỏi điều kiện reuse. Native provenance luôn đi xuống các đơn vị, kể cả khi có END cho bộ bao ngoài. Baseline bị đỏ/dở/skip làm đổi input các mutation phụ thuộc. Mã receipt cũ chỉ có `group_marker` cho C91 cần chạy lại C91.
5. Phạm vi chạy tiếp là **Re-run failed jobs** hoặc re-run cùng run_id có cùng inputs. Trước khi cho đơn vị chạy, attempt mới đóng băng và ACK danh sách positive đã xác thực. Đơn vị đã đạt nằm trong danh sách ấy dù attempt bị hủy trước khi tới lượt nó. END đỏ mới hơn, dữ liệu sai chữ ký và START thiếu END thuộc cùng khóa chặn cấp tín dụng. Có thể đi qua một attempt được metadata chứng minh đã bỏ hẳn registry. Manifest và provenance cho biết số attempt nguồn thật. Đơn vị mới, đỏ, dở, sai khóa hay mất chứng cứ phải chạy. Workflow_dispatch mới, PR khác, image/toolchain mới gây lượt đo mới. Lượt lịch sử chưa cài writer không có biên nhận để phục hồi.
6. `node .github/actions/registry-journal/index.cjs --inspect SCOPE ATTEMPT [MATRIX]` dùng trong recovery job có quyền lấy log và cache runtime. SCOPE nằm trong marker issuer của producer. Lệnh in bản kiểm kê JSON từ xa, kể cả unknown, unfinished, failed, infra, skipped, reused và passed. Biên nhận được kế thừa không phải một phép đo mới theo §10.2.2. Reader cho output tổng vẫn dùng step `--chay`; bằng chứng fresh từng bộ theo #1563 không được dựng lại từ stdout của attempt cũ.
7. Mất toàn bộ disk runner sau ACK còn có thể khôi phục khi GitHub còn lưu cache và job logs. Chính sách dung lượng/eviction, retention, quyền đọc và throttling thuộc GitHub. Đối chứng throughput cho lần đủ 20 bộ + 618 đơn vị có 1.276 START/END và 4 manifest khi mọi baseline sạch. Đó là 1.280 ACK, 2.560 Results POST và 1.280 blob PUT, chưa cộng retries hay lượt đọc previous. Với 30 phút headroom, riêng phần serial cần trung bình dưới 1,406 giây/ACK để dùng hết headroom này. Độ trễ trên Windows/Ubuntu hosted và tỷ lệ giữ nóng là phép đo còn mở.

## Nghiệm thu và cấp quyền canary

Fixture repo chạy bằng `node .github/actions/registry-journal/test.cjs` ở thư mục gốc. Fixture Linux giết cả nhóm tiến trình sau lúc child F05 thật đã khởi động, tạo receiver mới, tái dùng hai positive, rồi chỉ chạy F05. Đối chứng gồm remote mất phản hồi, source/target sai, expiry/tamper, fork, prior signer, hai OS khác namespace, ba attempts, đỏ và sao chép trùng, các oracle cho DOT_BIEN_TEST/DK/TU_KIEM, consumer `danh_gia`, red/missing/skip và trường native. Canonical SHA của source Windows cũ và nguồn candidate được tách khi đánh giá.

Canary đề nghị dưới quyền Dispatcher, trên ref exact được chủ kho chấp thuận, một lần dispatch riêng và một lần re-run cùng ID. Hai OS trong mỗi attempt, mỗi job tối đa năm phút, tổng trần 20 runner-phút, tương đương 30 phút nếu tính hệ số Windows ×2. Fixture danh sách nhỏ (một ca, hai biến thể) chờ ACK rồi ngắt một OS giữa đơn vị, xác minh OS kia độc lập và recovery chỉ chạy phần thiếu; chạy readback sau mất local ACK, xác minh public key từ job log thực. Đo ms cho Create/PUT/Finalize, p50/p95 và ước lượng wall với số ACK thực. Nếu chưa đạt tính bền hoặc overhead không phù hợp, giữ candidate ngoài required check cho đến khi có thiết kế hoặc số đo đáp ứng. Kinh phí/provenance hosted phải được Dispatcher đăng đúng nguồn; không kích full CI thủ công làm probe.
