verdict: changes_requested
reviewed_sha: 33af84c413d7373093cc2827bc0243c0d94ac107
spec_sha256: 4bbc9d9be7ff440d4d37fe9929087064282ecb3b99b6c2276dfd71fc2dc4c187
reviewed_tree: d7f583e34a1b1ef5b9e1ad408a9a517f425c98df
reviewer: Codex (OpenAI, GPT-6), phiên API, điều khiển shell cục bộ, offline

Đã đối chiếu HEAD và SHA-256 của cả blob tại commit lẫn tệp trong cây làm việc. Hai giá trị khớp yêu cầu. Diff r2 → r3 cập nhật mốc revision, lịch sử, A1 và phần đối chiếu finding. Cả hai commit trỏ tới cùng blob bản vá `3f827a52a219fba9db749d0497018188a4701f42`, SHA-256 `011bdd11e42ddaa57ef91b2b66e559d172e044637d08166af64c4ca472dd6988`. Script A1 khớp SHA-256 `0f36af1c6c02b73868c7801473e0c6d0d3a70d836d3938ed964ce64b1280bd36`. B thử là `origin/master` lưu cục bộ tại `4e60843d51c9a9a5e2e2b955744ee73531c6ef53`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F19 · `nghiem-thu-a1-phu-thuoc-pathspec` | **ĐÃ VÁ THẬT** | Cùng B và T có cây đúng `6b5d5e5785dc97c5115d108cdca6f618b1925071`. Khối lệnh nguyên văn r2, với riêng `GIT_GLOB_PATHSPECS=1` hoặc `GIT_ICASE_PATHSPECS=1`, in một dòng `A1 DAT` rồi thoát 128 và thiếu ba dòng blob. r3 trả 0 và in `A1 DAT` với cả hai biến, literal, noglob và nhóm biến kết hợp. Cùng các môi trường ấy, ca thêm gitlink vẫn trả 1 và in `A1 DO`. r3 bỏ các biến này trước mọi lệnh Git và đọc `ls-tree -r -z` không truyền pathspec. [Lượt 2](cay-kho/ops/specs/wp1945/review/dac-ta-2/VERDICT.md#finding) · [Phép đo](.wp1945-r3-evidence/probe.stdout) |

F18 vẫn đóng. Cây đúng giữ mã 0 khi có replace ref trên B hoặc T. Cây thêm gitlink giữ mã 1 cả dưới `diff.ignoreSubmodules=all` và khi replace ref trỏ nó sang cây đúng. Thêm tệp, đổi blob, đổi mode và T bằng B cũng đều ra 1. [Bộ đối chứng](.wp1945-r3-evidence/thu-a1.stdout)

## BẢNG LỚP

| Slug | Finding và nguồn | Trạng thái | Mức cao nhất còn mở | Cách xử lý chung và phép kiểm |
|---|---|---|---|---|
| `doi-chieu-write-set-bo-sot-duong-dan` | F18 · lượt 1 | Đóng | — | So OID toàn cây của commit gốc. Dựng độc lập cây mong đợi bằng ba blob đã ghim và đo lại cây có gitlink, tệp, blob hoặc mode khác, gồm ca replace. |
| `nghiem-thu-a1-phu-thuoc-pathspec` | F19 · lượt 2 | Đóng | — | Bỏ biến pathspec khi gọi Git và chọn mục theo tên sau khi liệt kê toàn cây. Cùng cây đúng qua r3 với glob/icase đã làm r2 lỗi, cây thêm gitlink vẫn đỏ. |
| `nghiem-thu-a1-loi-ha-tang-thanh-sai-noi-dung` | F20 · lượt 3 | Mở | P2 | Giữ mã 1 cho kết luận có bằng chứng cây sai. Phân loại lỗi đọc và xử lý dữ liệu thành không đo được. Kiểm cây đúng dưới giới hạn bộ nhớ đã tái hiện, bên cạnh đối chứng cây sai và cây đúng đủ tài nguyên. |
| `loi-khai-dot-bien-chua-cap-nhat` | F21 · lượt 3 | Mở | P3 | Cập nhật câu về lần chạy trọn theo lời khai có thời điểm và đúng blob. Kiểm đồng thời phân biệt với bằng chứng độc lập và cổng trên T. |

F19 là lớp mở duy nhất ở lượt liền trước và đã đóng. Hai lớp mở của lượt này xuất hiện lần đầu. F20 phát sinh ở xử lý dữ liệu toàn cây trong Python, độc lập với cấu hình pathspec của Git. Chưa chạm ngưỡng lớp lặp ADR-0069 Q4. Đây là revision đặc tả thứ ba đã review. Nếu còn cần revision tiếp theo, áp ADR-0069 Q3.

## FINDING

### F20 · P2 · `nghiem-thu-a1-loi-ha-tang-thanh-sai-noi-dung`

[Đặc tả dòng 92](cay-kho/ops/specs/wp1945-r3.md#nghiem_thu) dành mã thoát 1 cho T sai nội dung và mã 2 cho lỗi khiến A1 không đo được. [Script dòng 31, 37–42, 69–78](cay-kho/ops/specs/wp1945/kiem-a1.py#L37) thu toàn bộ stdout của `ls-tree -r -z`, tách tất cả mục và tạo từ điển tất cả đường dẫn để lấy ba mục. `MemoryError` trong phép đọc ấy lọt qua danh sách ngoại lệ ở điểm vào. CPython thoát 1 với traceback và stdout rỗng.

Đã đo trên checkout rời bình thường với B ở trên, T `11739ea706b17afc7d3d86641889a8c1b29654f5` và cây đúng đã dựng độc lập `6b5d5e5785dc97c5115d108cdca6f618b1925071`. Giữ nguyên dữ liệu và lệnh A1. Đặt `core.packedGitWindowSize=1m` và `core.packedGitLimit=8m` ở cả hai vế để Git có thể đọc pack dưới hạn bộ nhớ. Với `ulimit -v 65536` (KiB), 5/5 lượt trả 0 và in đúng cây. Với `ulimit -v 45056`, 5/5 trả 1, stdout rỗng và stderr kết thúc bằng `MemoryError` trong `muc`. Ca trên sparse checkout cũng quan sát được lỗi ở bước ghép stdout và ở bước đọc T. Executor diễn giải mã 1 đúng như dòng 92 sẽ kết luận T sai và bác ứng viên hợp lệ khi thực tế phép đo bị thiếu bộ nhớ. [Đối chứng lặp](.wp1945-r3-evidence/memory-dense.log) · [Traceback](.wp1945-r3-evidence/dense-45056-1.stderr) · [Lượt sparse](.wp1945-r3-evidence/memory-repeat.log)

Có thể duyệt đầu ra NUL theo luồng và chỉ giữ ba mục cần đối chiếu, vẫn chờ và kiểm mã thoát của Git. Xử lý `MemoryError` có thể bắt được bằng thông báo cố định và mã 2. Hợp đồng gọi nên đòi cặp mã 1 và thông báo `A1 DO` để kết luận sai nội dung, đồng thời phân loại lỗi khởi chạy hoặc tiến trình bị ngắt là không đo được. Chạy lại cùng cặp B/T dưới hai hạn đã đo, giữ đối chứng cây khác và kiểm rằng chỉ kết luận nội dung có dòng `A1 DO`.

### F21 · P3 · `loi-khai-dot-bien-chua-cap-nhat`

[Dòng 145](cay-kho/ops/specs/wp1945-r3.md#chua_do_duoc) vẫn ghi 147/147 đột biến chính bị giết theo từng mảnh và “chưa chạy một lượt trọn”. Thông tin giao lượt 3 nói phiên soạn đã chạy đủ một lượt trên chính blob bản vá đóng băng và giết 147/147. Đây là lời khai chưa cập nhật về cách chạy. A2 vẫn yêu cầu chạy trên T và kiểm `full_mutant_audit` trên đúng T. Trong các chỗ nói về tổng số, G5 nêu bảy ca và 63 đột biến mới, A2 nêu tổng 75 và 147. Hai số tổng khớp lần đọc kết cấu lượt 1. Cập nhật câu ở mục `chua_do_duoc` theo thời điểm và nguồn của lần chạy trọn. Reviewer chưa đo độc lập lượt 147 đột biến ấy. [Bảng đo lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-đo)

## BẢNG SĂN

| Đường rà | Kết quả |
|---|---|
| Cây T khác ngoài ba đường dẫn nhưng các blob đã ghim vẫn đúng | Đo gitlink và tệp thường xuất hiện ngoài write set. Cả hai ra 1. Với Git đọc đối tượng gốc, tree OID bao gồm tên, loại, mode, blob và cây con. So toàn cây không phụ thuộc bộ lọc diff. |
| Cây T giữ tên với dữ liệu hoặc mode khác | Đổi đúng một blob, đổi đúng một mode của blob chính xác và dùng T bằng B. Cả ba ra 1. Cây chuẩn được dựng lại bằng ba mục index lấy từ bảng blob, cho cùng tree OID với ca `sach`. |
| Cây gốc bị replace ref che, Git đọc sai repo do biến môi trường, hoặc bộ lọc pathspec bỏ ba mục | Git mặc định đã được kiểm là thật sự thấy cây thay thế ở ba ca replace. A1 nhận cây gốc trong cả ba ca. Bốn biến pathspec, biến định tuyến repo/index/object, một tổ hợp biến và override config từ môi trường giữ kết quả đúng. |
| Index checkout, thuộc tính hiển thị và cấu hình áp bản vá | `core.splitIndex`, `core.autocrlf`, `core.filemode`, `core.abbrev`, `core.quotePath`, `core.ignoreCase` và hai thiết lập `apply.*` đo đúng cho ca sạch/gitlink. Đo thêm sparse checkout thực, có sparse index và `ops/` ngoài cone, vẫn ra 0/1. Index dùng để dựng cây là index riêng. |
| Sai kiểu OID, không có đối tượng hoặc sai nền | Tag chú giải, OID ngắn, OID không tồn tại, B đã mang các blob T, và ngoài kho đều ra 2. Lệnh kiểm loại commit xảy ra trước khi lấy cây. |
| Lỗi tài nguyên hoặc lỗi vận hành bị đưa vào mã 1 | **F20** đã đo với `MemoryError` từ dữ liệu có thật. Đối chứng 65.536 KiB không chỉnh cấu hình cửa sổ pack khiến Git không map được pack và A1 báo 2. Nhóm lỗi Git có mã thoát khác 0 được kiểm trong wrapper. |
| Đối tượng hỏng, cây Git dị thường, đầu ra Git mất phần cuối, thư mục gốc có ký tự xuống dòng ở cuối | **KHÔNG ĐO ĐƯỢC**. `muc` giả định bản ghi NUL đầy đủ, `rev-parse --show-toplevel` bị cắt CR/LF cuối, và phép dựng qua index cần giữ nguyên các cây con không bị vá. Cần xem riêng kho có đối tượng thiếu, cây con rỗng được ghi trực tiếp hoặc đường dẫn gốc bất thường. Nếu Git trả thành công với dữ liệu liệt kê thiếu, mục bắt buộc vắng có thể đi vào mã 1. Với partial clone, đối tượng chưa có có thể kích hoạt lazy fetch của Git theo cấu hình kho. Phiên này dùng bản sao cục bộ đã bỏ remote và không dựng dữ liệu dị thường hay hỏng. |
| Phản hồi batch Git sai khung hoặc lỗi vô can sau khi `y05` đã in dấu | **KHÔNG ĐO ĐƯỢC**. Dẫn lại hai giới hạn trong bảng săn lượt 1 và lượt 2. Bản vá và các mục G3/G5 giữ nguyên. [Lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-săn) · [Lượt 2](cay-kho/ops/specs/wp1945/review/dac-ta-2/VERDICT.md#bảng-săn) |

Trong các ca đo với Git và đối tượng đọc được, chưa thấy mã 0 trên cây sai. Đã đo được mã 1 trên cây đúng như F20.

## BẢNG ĐO

Ubuntu 24.04.5 LTS, Git 2.43.0, Python 3.13.18, 4 CPU. Bản sao rời `git clone --local --no-hardlinks --no-checkout`, checkout ở B và bỏ remote. Phép đối chứng bổ sung chia bốn nhóm chạy song song. Các lượt lặp kiểm giới hạn bộ nhớ và replace dùng cùng hai bản sao riêng. Các commit đối chứng ở sandbox phục vụ review đặc tả, chưa có lease.

| Phép đo | Mã thoát và bằng chứng |
|---|---|
| `bash thu-a1.sh "$ban_sao_roi" "$kiem_a1_tuyet_doi" "$B"` | Shell rc 0, 59 dòng đối chứng `ok`, dòng thứ 60 và cuối là `HONG=0`, stderr rỗng. Tổng 10 ca đầu + 22 ca của 11 biến môi trường + 22 ca của 11 cấu hình + 3 replace + 2 ca thư mục. Một trong 11 cấu hình chỉ bật `core.sparseCheckout`; sparse checkout thật được đo bổ sung. [Stdout](.wp1945-r3-evidence/thu-a1.stdout) · [Stderr](.wp1945-r3-evidence/thu-a1.stderr) |
| Kiểm bộ đối chứng có dựng đúng dữ liệu | Một lượt `bash -x` cũng ra `HONG=0`. Đọc lại cây của commit mà trace ghi để kiểm ca `sach` có đúng ba blob/mode; `link` thêm đúng một mục `160000` trỏ B; `them` thêm `la.txt` chứa `a\n`; `byte` dùng nội dung ấy thay một blob; `mode` chỉ đổi `100644 → 100755`; tag là đối tượng kiểu `tag` trỏ tới commit sạch. Mọi commit đó có cha B. Cây chuẩn dựng độc lập bằng `read-tree B` rồi cài từng blob T đã ghim bằng `update-index`, không dùng `git apply`. B đã được xác minh là commit và có ba blob nền. Các ca config đặt rồi gỡ từng khoá; ca replace tạo mapping thật và đã kiểm phép đọc mặc định khác phép đọc gốc. Bộ lệnh gốc chỉ xét mã thoát và không dừng ngay nếu một lệnh dựng lỗi. Kiểm cây và lặp `HONG=0` xác nhận dữ liệu đã dựng trong lượt này. [Trace](.wp1945-r3-evidence/trace.stderr) · [Đối chứng độc lập](.wp1945-r3-evidence/probe.stdout) · [So replace](.wp1945-r3-evidence/replace.log) |
| `python3 -I probe.py` và lặp giới hạn bộ nhớ | Probe rc 0, gồm cùng B/T qua nguyên văn A1 r2 và script r3, sparse index thực và tổ hợp biến. Lặp giới hạn bộ nhớ trên checkout đầy đủ xác nhận 5/5 đúng ở 65.536 KiB và 5/5 sai mã thoát ở 45.056 KiB. Chạy phân vùng ở checkout sparse cho cùng loại lỗi. [Probe](.wp1945-r3-evidence/probe.stdout) · [Lượt checkout đầy đủ](.wp1945-r3-evidence/memory-dense.log) |
| Số liệu và lời khai khác | Kích thước giữ nguyên theo lượt 2: ADR +4/-1, mã +31/-7, bộ kiểm +312/-17, tổng 347 dòng thêm. Dẫn lại Ruff, `git diff --check`, số ca và bằng chứng selftest ở hai lượt trước. Trong lời khai vận hành 534 nhánh = 138 + 396; lượt 1 kiểm được phân hoạch ảnh ref lưu. **KHÔNG ĐO ĐƯỢC** độc lập 485 → 359 nhánh `se_lam`, 147/147 của lần chạy trọn do phiên soạn báo, exact B/T có lease, CI, audit trên T, connector, human audit hay dữ kiện live. Mục sổ `khac` của đường tách được thông báo đã đăng cùng lúc đẩy đặc tả. [Lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-đo) · [Lượt 2](cay-kho/ops/specs/wp1945/review/dac-ta-2/VERDICT.md#đọc-lại-nội-dung-cố-định) |

### Đọc lại G1–G5

| Mục | So với bản vá và bằng chứng dùng lại |
|---|---|
| G1 | Hunk ADR sửa D6(a), đưa ngày committer, mốc biên nhận, nhánh tương lai và nhánh đã gộp vào luật. Nhánh không đọc được ngày được giữ trong mã. Các đợt D3/D4 bỏ qua chốt tuổi và D5, D6(b) giữ nguyên. |
| G2 | `lenh_nhanh` lấy mốc từ `bn.d["luc_utc"] - TUOI_NHANH`, dùng `>` và ghi `giu/D6.tuoi` trước các đường tạo tag, xoá và xét trần. `y01` giữ bằng chứng biên một giây, nhánh tương lai và đã gộp trong bốn chế độ. `y02` đo hai đợt theo packet. |
| G3 | `ngay_theo_sha` đọc lô SHA lấy từ `TienDo`, sắp và bỏ trùng, tắt replace. Khuôn byte và kiểm đúng một dòng committer ở phần đầu khớp; ngày không đúng khuôn được giữ riêng. Mã lỗi Git và header định danh sai dừng bằng `Dung(3)` trước đổi ref và ghi biên nhận. Dẫn lại `y03`–`y05` và giới hạn batch trong bảng săn. |
| G4 | Có trần thì sắp theo ngày và tên, dùng 0 cho ngày không đo được; không trần thì theo tên. Chốt tuổi đứng trước kiểm trần và nhánh giữ không tăng bộ đếm. Dẫn lại `y01`, `y07` và `h4`. |
| G5 | Bảy ca `y01`–`y07`, 63 đột biến chính mới, năm tự kiểm phân hạng và dấu lệnh ở `y05` đều nằm trong hunk bộ kiểm. `Kho.nhanh` ghim ngày của commit nhánh và G5 tả đúng giới hạn commit gốc/commit gộp. Dùng lại 7/7 tự kiểm, 4/4 đột biến đích `y05` và bằng chứng 75/75 khi chạy từng ca ở lượt 1. Giới hạn y05 sau dấu lệnh đã được ghi trong bảng săn trước. |

Không thấy mâu thuẫn mới giữa G1–G5 và bản vá. [Bản vá](cay-kho/ops/specs/wp1945/noi-dung.patch) · [Đối chiếu lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#kiểm-mục-tiêu-và-nghiệm-thu) · [Đối chiếu lượt 2](cay-kho/ops/specs/wp1945/review/dac-ta-2/VERDICT.md#đọc-lại-nội-dung-cố-định)

## CHỐT WINDOWS

M3 áp theo thứ tự trên diff thi công `B..T` của packet, với phạm vi ba tệp đã ghim.

1. **M3(1)** Không khớp. Diff có hai tệp Python thi công ngoài làn M8.
2. **M3(2)** Không khớp. `windows: unknown`; ba đường dẫn ngoài nhóm bắt buộc; lượt 1 đo 0 hit cho bảy chuỗi ở dòng thêm/sửa trong mã. Bản vá cùng blob.
3. **M3(3)** Không khớp vì có hai tệp `*.py` trong `ops/`.
4. **M3(4)** Máy phân loại trả `unknown` ở lượt 1. Chốt **`not_required` cho diff thi công đã đóng băng**. Workflow lịch Ubuntu gọi `nhanh`, tác vụ Windows gọi `may`, phần dùng chung không đổi theo so AST lượt 1. Reviewer mã chốt lại trên exact `B..T`; K6 vẫn đòi chốt chủ kho neo H nếu trả `unknown`. Windows CI và M9 áp độc lập. [Số đo lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#chốt-windows)

Commit đặc tả có thêm `ops/specs/wp1945/kiem-a1.py`. Nếu phân loại diff đưa chính hồ sơ đặc tả này vào một PR, bước M3(1) không khớp và M3(2) khớp ngay ở dòng mới chứa `pathlib` và `subprocess`, nên diff ấy là `required`. Script nghiệm thu nằm ngoài write set thi công của `B..T`. Lượt review offline này đo trên Linux. [M3](cay-kho/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#quyết-định)

Kết luận theo ADR-0060 M1: 0 P0, 0 P1, 1 P2 và 1 P3 còn mở. F20 chặn approve.

Bản ghi [dac_ta-3.json](dac_ta-3.json) đã qua `packet_loop.py kiem-verdict` với bản ghi lượt 2, rc 0.
