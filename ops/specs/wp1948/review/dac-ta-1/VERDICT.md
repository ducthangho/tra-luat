verdict: approve
reviewed_sha: 4c2822bd4942c5438070821978f413929b3f5a5d
spec_sha256: 4b108356f0df4a4fd7f0ed4b91fcf4cdb0c3257b858a7e7e1699600168b59ada
reviewed_tree: 6b1f1f78ec19022737bec08695846b8b17c2badb
reviewer: Codex (OpenAI, GPT-6), API, shell cục bộ, offline

HEAD, SHA-256 của blob và SHA-256 của tệp làm việc đều khớp. B đối chứng là `origin/master` lưu cục bộ tại `4e60843d51c9a9a5e2e2b955744ee73531c6ef53`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu packet tiền nhiệm wp1945. Đây là lượt 1 của wp1948, nên `doi_chieu` của bản ghi JSON rỗng theo ADR-0069 Q5. [Verdict wp1945 lượt 3](cay-kho/ops/specs/wp1945/review/dac-ta-3/VERDICT.md)

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F20 · `nghiem-thu-a1-loi-ha-tang-thanh-sai-noi-dung` | **ĐÃ VÁ THẬT** | Cây đúng `9161ff9a35a3796818dc50e55f1bb25a195a38a8` dựng độc lập từ bảng blob. Ở 45.056, 65.536 và 131.072 KiB, Git trả 128 vì thiếu bộ nhớ để ánh xạ pack, stdout rỗng. Ở 262.144 và 524.288 KiB, cùng B/T cho rc 0 và đúng dòng `A1 DAT`. Hợp đồng mới coi ba lượt thiếu bộ nhớ là không đo được. Cây sai thêm gitlink, đủ tài nguyên, in `A1 DO`. [Log bộ nhớ](.wp1948-r1-evidence/doi-chung-bo-nho.txt) · [OID đối chứng](.wp1948-r1-evidence/cay-doc-lap.txt) |
| F21 · `loi-khai-dot-bien-chua-cap-nhat` | **ĐÃ VÁ THẬT** | Diff xác nhận câu cuối đặc tả đã nói rõ 147/147, đủ mọi mục trong sáu mảnh, và vẫn đòi A2 trên exact T. Đây là lời khai của phiên soạn ngày 26-12-2026. Reviewer kiểm số mục trong mã và dẫn lại số đo độc lập có sẵn, không chạy lại cả 147 đột biến. [Câu mới](cay-kho/ops/specs/wp1948-r1.md#chua_do_duoc) · [Số đo wp1945 lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-đo) |
| F18 · `doi-chieu-write-set-bo-sot-duong-dan` | **Vẫn đóng** | Thêm gitlink, thêm tệp, đổi blob, đổi mode, T bằng B đều `A1 DO`. Ba ca replace trên B, T đúng, T sai giữ kết luận theo đối tượng gốc. Cây đối chứng thêm đúng một gitlink nằm ngoài ba tệp. [Bộ đối chứng](.wp1948-r1-evidence/thu-a1b.stdout) |
| F19 · `nghiem-thu-a1-phu-thuoc-pathspec` | **Vẫn đóng** | `GIT_GLOB_PATHSPECS=1`, `GIT_ICASE_PATHSPECS=1` và `GIT_LITERAL_PATHSPECS=1` đều giữ kết quả `DAT` trên cây đúng và `DO` trên cây thêm gitlink. [Bộ đối chứng](.wp1948-r1-evidence/thu-a1b.stdout) |

## BẢNG LỚP

| Slug | Finding và nguồn | Trạng thái | Mức cao nhất còn mở | Cách xử lý chung và phép kiểm |
|---|---|---|---|---|
| `doi-chieu-write-set-bo-sot-duong-dan` | F18 · wp1945 | Đóng | — | So toàn cây gốc. Đối chứng thêm gitlink/tệp, đổi blob/mode T và replace ref. |
| `nghiem-thu-a1-phu-thuoc-pathspec` | F19 · wp1945 | Đóng | — | Làm sạch biến Git trước khi gọi Git. Đối chứng glob, icase và literal ở cả hai màu. |
| `nghiem-thu-a1-loi-ha-tang-thanh-sai-noi-dung` | F20 · wp1945 | Đóng | — | Dùng dòng kết luận sau khi dựng và đọc xong hai cây. Đối chứng cùng T ở hai phía của giới hạn bộ nhớ. |
| `loi-khai-dot-bien-chua-cap-nhat` | F21 · wp1945 | Đóng | — | Ghi rõ thời điểm, phạm vi sáu mảnh và nguồn lời khai. Đối chiếu số mục với mã, giữ A2 trên T. |
| `nghiem-thu-a1-khong-kiem-mode-nen` | F22 · lượt này | Mở | P3 | Đồng nhất điều kiện nền với mode đã ghim và kiểm mode cùng blob ngay ở tiền kiểm. |

Đếm lại 13 bản ghi của bốn packet tiền nhiệm theo ADR-0069 Q3/Q4. Năm dòng của bảng `hinh_dang_ke_thua` khớp theo từng cột, gồm hai lượt `blocked` của wp1944 có finding. F18 xuất hiện một lần ở mỗi packet wp1944 và wp1945, nên không có hai lần ở riêng wp1945. F19, F20, F21 có một lần ở wp1945. Lớp F22 mới, chưa tới ngưỡng xét lại. Các dòng tiền nhiệm trong bảng Markdown phục vụ đối chiếu. Bảng JSON chỉ chứa lớp có finding lượt này theo Q5.

## FINDING

### F22 · P3 · `nghiem-thu-a1-khong-kiem-mode-nen`

Dòng 41 ghim `100644` cho cả ba tệp ở B lẫn T. Dòng 50 nêu điều kiện cấp lease theo blob nền, và dòng 95 của A1 chỉ kiểm ba OID blob. Script r3 cũ có kiểm đủ bộ ba mode, loại và blob của B. Rà cả ba đường dẫn cho thấy các hunk đều giữ mode, nên hiện tượng áp dụng cho cả ba tệp. Trên index riêng đọc từ B, đặt bit thực thi của riêng `ops/don_rac.py` rồi áp bản vá: Git cảnh báo mode nền là `100755`, tiếp tục và ghi đúng blob mới với mode vẫn là `100755`. Kết quả đó cho thấy so hai cây dựng từ một B chỉ khớp blob chưa tự chứng minh mode đã ghim. **KHÔNG ĐO ĐƯỢC** đầu-cuối với B có mode lệch vì lượt này dùng B lưu cục bộ đúng mode, không dựng commit nền lệch. [Đặc tả dòng 41–50](cay-kho/ops/specs/wp1948-r1.md#cách-làm-đóng-băng-nội-dung-không-chỉ-mô-tả-hành-vi) · [Đối chứng index](.wp1948-r1-evidence/mode-index.txt) · [Script tiền nhiệm](cay-kho/ops/specs/wp1945/kiem-a1.py.txt#L55)

Mức P3 vì nền thực đo có đủ ba mục `100644`, Executor có yêu cầu mode tường minh và reviewer mã còn đối chiếu exact `B..T` trước push. Theo cả hai yêu cầu đã ghi, Executor dừng ở khâu tiền kiểm nếu B lệch mode. Viết rõ điều kiện cấp lease là đủ ba cặp blob/mode và kiểm cặp đó trước khi áp vá để A1 từ chối một nền lệch mà không kết luận về T.

## BẢNG SĂN

| Đường rà | Kết quả |
|---|---|
| T khác ngoài write set hoặc khác một thuộc tính trong write set | Đã đo gitlink ngoài ba tệp, thêm tệp, đổi blob, đổi mode và T bằng B. Tất cả in `A1 DO`. Cùng B, cây dựng độc lập bằng ba blob/mode khớp từng byte về OID cây với kết quả apply. Chỉ nhánh so sánh bằng nhau in `A1 DAT`. |
| Đọc sai cây vì replace, sai kho/index/objects, lọc pathspec, cấu hình checkout | Đã đo 10 biến, 9 khóa cấu hình nguồn và ba replace ref thật. Hai màu giữ nguyên. Index dùng để dựng cây thuộc bản sao mới; khối lệnh truyền đủ đường dẫn cố định để đọc ba blob nền và không đưa pathspec vào phép so cây. |
| Sai kiểu định danh, thiếu object, B sai blob, sai băm bản vá, không có kho hoặc thiếu đối số | Đo đủ bảy ca, stdout rỗng. B và T được kiểm OID dạng 40 hex và kiểu `commit` trước khi dùng. B lúc cấp lease phải lấy đúng OID trong lease. |
| T đúng nhưng hạ tầng thiếu tài nguyên | Đã đo 7 mức trong bộ đối chứng. Cả 14 lượt ở các mức ấy stdout rỗng. Đo riêng tới 524.288 KiB thấy lại `DAT` khi đủ bộ nhớ. `pipefail` và các lệnh kiểm độc lập chặn các lỗi có mã khác 0 trước dòng kết luận. |
| Blob nền đúng, mode nền lệch | Đã đo riêng hành vi apply trên index có một mode đổi. **KHÔNG ĐO ĐƯỢC** đầu-cuối với commit B như vậy. Nếu chọn B chỉ theo blob, mode có thể đi từ B vào cây dự kiến. F22 ghi điều kiện áp dụng trong quy trình. |
| Tệp vá hoặc kho đối tượng thay đổi trong lúc đo | **KHÔNG ĐO ĐƯỢC**. A1 kiểm băm tệp rồi mở lại để áp, còn clone `--shared` đọc đối tượng qua kho nguồn. Nếu byte tệp vá đổi giữa hai bước và lần apply vẫn thành công, màu có thể phản ánh bản vá khác. Thiếu đối tượng do kho nguồn thay đổi thường dừng trước dòng kết luận. Quy trình dùng bản vá đã đóng băng và B/T đã ghim, còn review mã kiểm exact diff. |
| Git thành công với cây dị thường hoặc đầu ra không phù hợp hợp đồng | **KHÔNG ĐO ĐƯỢC**. Cây có mục không biểu diễn được trong index, hoặc cây con rỗng phải giữ nguyên, có thể bị chuẩn hóa khi dựng cây. Một kho thiếu đối tượng, bộ công cụ trên `PATH` khác chuẩn, hoặc `HOME=/khong-co` thực tế có cấu hình cần được xem ở tầng môi trường. Trên máy đo, `/khong-co` không tồn tại. Dấu `DAT/DO` được đọc từ stdout của khối A1, với Git/Bash chuẩn và các đối tượng Git bình thường. |
| G3/G5, các giới hạn đã rà ở wp1945 | **KHÔNG ĐO ĐƯỢC** phản hồi batch rc 0 có sai khung hoặc lỗi vô can của `y05` sau dấu đã tới lệnh. Bản vá giữ nguyên logic hai mục ấy. Dẫn lại giới hạn và điều kiện đo. [Bảng săn wp1945 lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-săn) |

Với B/T đáp ứng điều kiện đặc tả và bản vá cố định, các phép đo chưa thấy `A1 DAT` cho cây sai hoặc `A1 DO` cho cây đúng. Ca hạ tầng đã đo đều không đưa ra kết luận nội dung.

## BẢNG ĐO

Ubuntu 24.04.5 LTS, Git 2.43.0, Python 3.13.18, 4 CPU. Bản sao đối chứng độc lập dùng `git clone --local --no-hardlinks --no-checkout`, bỏ remote và checkout rời ở B. Các kiểm tra độc lập chạy song song khi có thể. B và T tại đây phục vụ đối chứng cục bộ, chưa có exact B/T thi công theo lease.

| Phép đo | Kết quả |
|---|---|
| Trích khối A1 từ đặc tả đã xác minh, thay cụm bốn chỗ điền bằng `"$@"` | Các dòng lệnh khớp tuyệt đối. Tệp `a1-1948.sh` có thêm một dòng trắng ở cuối, không ảnh hưởng thực thi. SHA-256 tệp `af05b77fb09a28e45e573a555d4ddeb83f94ca55c2a8be1180fed54b94b7c5de`. |
| `bash thu-a1b.sh <bản sao rời tuyệt đối> <a1-1948.sh tuyệt đối> <OID origin/master> <noi-dung.patch tuyệt đối>` | rc 0, 68 dòng `ok`, không có stderr, dòng cuối `HONG=0`. Phân rã 13 ca đầu, 20 ca biến môi trường, 18 ca cấu hình, 3 ca replace, 14 ca giới hạn bộ nhớ. Số 68 và cơ cấu trong đặc tả khớp. [Stdout](.wp1948-r1-evidence/thu-a1b.stdout) · [Mã thoát](.wp1948-r1-evidence/thu-a1b.rc) |
| Cây tham chiếu và âm tính độc lập | `read-tree B`, cài ba blob/mode theo bảng bằng `update-index`, rồi `write-tree` cho cây `9161ff9a35a3796818dc50e55f1bb25a195a38a8`, khớp cây dựng qua apply. A1 trả rc 0 cho cả màu `DAT` và màu `DO` khi cây lệch đúng một gitlink. `git diff --check B T` rc 0. [OID](.wp1948-r1-evidence/cay-doc-lap.txt) |
| Đối chứng tài nguyên trên T đúng | Ba mức 45.056, 65.536, 131.072 KiB rc 128 vì pack không ánh xạ được, không có kết luận. Hai mức 262.144 và 524.288 KiB rc 0 và đúng OID trong dòng `DAT`. [Số đo](.wp1948-r1-evidence/doi-chung-bo-nho.txt) |
| Hash và diff nội dung | SHA-256 bản vá `489ac1e12115b16297aee4da328720c42a82a17140564578555179edf20518ae` khớp. So với bản vá wp1945 chỉ đổi bốn chỗ tên packet trong chú thích/docstring của bộ kiểm và OID viết tắt của blob đích tương ứng ở header. `git diff --numstat` trên đối chứng cho +4/-1, +31/-7, +312/-17, tổng 347 dòng thêm và 3 tệp. Hai băm đặc tả tiền nhiệm wp1944 r3 và wp1945 r3 trích ở phần lịch sử đều khớp. |
| Số ca, đột biến và bằng chứng dùng lại | Đọc AST đếm 68/84/2 ở B và 75/147/7 ở bản vá. Danh sách tên ca, toàn bộ tuple đột biến chính và tự kiểm wp1945/wp1948 bằng nhau. Dẫn lại 75/75 ca, 7/7 tự kiểm và 4/4 đột biến đích `y05` của wp1945 lượt 1. Thông tin 147/147 qua sáu mảnh là lời khai của phiên soạn trên nội dung đóng băng. **KHÔNG ĐO ĐƯỢC** độc lập kết quả lần chạy sáu mảnh trong lượt này. [Đếm mục](.wp1948-r1-evidence/kiem-so-muc.txt) · [Bằng chứng wp1945 lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-đo) |
| Số liệu vận hành và các cổng sau review | 534 = 138 + 396, dẫn lại phép phân hoạch ảnh ref lưu ở lượt 1. 485 → 359 `se_lam`, trạng thái của 396 nhánh, 0 người giữ live và sổ `khac` tách packet là lời khai. Mục sổ được báo đã đăng đồng thời với đặc tả. **KHÔNG ĐO ĐƯỢC** các dữ kiện live, A2 trên exact T, CI, audit đột biến trên T, connector và `human_audited`. [Ảnh ref và giới hạn lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-đo) |

### Đối chiếu G1–G5 với bản vá

| Mục | Kết quả |
|---|---|
| G1 | Hunk ADR thêm luật tại D6(a), dùng ngày committer và `luc_utc`, gồm nhánh tương lai và nhánh đã gộp. Mã giữ nhánh thiếu ngày, hai đợt D3/D4 bỏ qua tuổi, D6(b) giữ nguyên. |
| G2 | `lenh_nhanh` lấy mốc từ biên nhận trừ `TUOI_NHANH`, dùng `>` và rẽ trước khi tạo tag, xoá hoặc xét trần. `y01` phủ mốc một giây ở bốn chế độ, `y02` phủ hai đợt packet. |
| G3 | `ngay_theo_sha` dùng SHA của `TienDo`, xếp và bỏ trùng, đọc lô với replace tắt. Khuôn byte, vùng header và số dòng committer khớp. Lỗi lệnh hoặc header định danh sai dừng bằng `Dung(3)` trước thao tác ref và biên nhận. Dẫn lại `y03`–`y05` và giới hạn khung batch trong bảng săn. |
| G4 | Có trần thì xếp theo ngày rồi theo tên, dùng 0 cho ngày thiếu, các ngày hợp lệ đều dương. Không trần thì theo tên. Chốt tuổi đứng trước kiểm trần và nhánh giữ không tăng bộ đếm. Dẫn lại `y01`, `y07`, `h4`. |
| G5 | Hunk thêm `y01`–`y07`, 63 đột biến chính và 5 tự kiểm. `chay_xong` báo lỗi chạy con ở sáu ca, `y05` dùng dấu trước khi xếp một lượt con có rc khác 0. Phần ghim ngày tại `Kho.nhanh` và giới hạn ở commit gốc/gộp khớp. Phạm vi của dấu `y05` đã ghi trong bảng săn. |

So AST trên B và cây chuẩn cho thấy trong các định nghĩa cũ chỉ `lenh_nhanh` đổi và chỉ thêm `ngay_theo_sha`. Không thấy mâu thuẫn mới giữa G1–G5 và bản vá. [Bản vá wp1948](cay-kho/ops/specs/wp1948/noi-dung.patch) · [Bằng chứng wp1945 lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#kiểm-mục-tiêu-và-nghiệm-thu)

## CHỐT WINDOWS

1. **M3(1)** Không khớp. Diff thi công có mã và bộ kiểm trong `ops/`, ngoài làn sổ sách M8.
2. **M3(2)** Không khớp. Ba đường dẫn nằm ngoài các nhóm bắt buộc. Đặc tả khai `windows: unknown`. Quét dòng mã thêm và sửa cho bảy chuỗi quy định được 0 hit.
3. **M3(3)** Không khớp. Hai tệp `*.py` trong `ops/` không thuộc nhóm miễn.
4. **M3(4)** Bộ phân loại kho trả `unknown` trên cây đối chứng. Chốt **`not_required` cho diff thi công đã đóng băng**. Workflow lịch Ubuntu gọi `nhanh`; task Windows gọi `may`. So AST xác nhận `may` và các định nghĩa dùng chung giữ nguyên. Reviewer mã chốt lại trên exact `B..T`. K6 vẫn cần dòng chủ kho neo H nếu máy phân loại còn trả `unknown`. Windows CI áp độc lập và M9 có hiệu lực vì diff chạm Python trong `ops/`. [Máy phân loại](.wp1948-r1-evidence/windows.txt) · [Workflow Ubuntu](cay-kho/.github/workflows/ops-don-rac-lich.yml) · [Task Windows](cay-kho/ops/don_rac_lich_windows.ps1) · [M3](cay-kho/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#quyết-định)

Kết luận review đặc tả: 0 P0, 0 P1, 0 P2 mở. F22 là P3. Điều kiện xử lý P3 của ADR-0060 M1 áp tại mốc merge.

Bản ghi [dac_ta-1.json](dac_ta-1.json) đã qua `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json`, rc 0.
