verdict: changes_requested
reviewed_sha: 281b33fd7aaf9baa964551ee8c44c2c09d73fba1
spec_sha256: f74e2f0500410c4bd9c42dee7f3c5323bf64853caa5953e4f66aeb547fea0e5d
reviewed_tree: d59892ba0212b27cc6e5291aa025664bfb330842
reviewer: Codex (OpenAI, GPT-6), API, shell cục bộ, offline

Đã kiểm HEAD, SHA-256 của tệp trong checkout và SHA-256 của bản tại commit được giao. Các giá trị khớp mỏ neo ở trên. Diff r1 → r2 đổi số revision và dẫn chiếu, thêm dòng lịch sử, thay A1 và cập nhật dòng F18. Hai commit có cùng blob bản vá `3f827a52a219fba9db749d0497018188a4701f42`. Bản sao dùng `origin/master` lưu tại `6ec7a668c2a098c23e52c28b4259efe579f83f30` làm B thử. Cây thử không có lease và chỉ dùng cho review đặc tả.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding tại `ddbd14bf7f412ecf8d737616fa0742c5754d9b47` | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F18 · `doi-chieu-write-set-bo-sot-duong-dan` | **ĐÃ VÁ THẬT** | Cây đúng đạt với `diff.ignoreSubmodules=all` và khi B bị replace. Cây có gitlink ngoài write set giữ nguyên ba blob, nhưng A1 in `A1 DO` ngay cả khi replace ref làm phép đọc mặc định thấy cây đúng. Đối chứng thêm tệp, đổi blob, đổi mode và T bằng B đều đỏ. Phép so toàn cây đã đóng đường chấp nhận sai vì đọc qua replace hoặc vì diff lọc đường dẫn. F19 ghi một lỗi riêng ở bước liệt kê ba blob, khiến cây đúng bị từ chối. [Verdict lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md) |

## BẢNG LỚP

| Slug | Finding | Trạng thái | Mức còn mở | Cách xử lý chung và phép kiểm |
|---|---|---|---|---|
| `doi-chieu-write-set-bo-sot-duong-dan` | F18, lượt 1 | Đóng | — | So tree OID của commit gốc với tree OID dựng từ B cộng bản vá. Ca dương và các đối chứng toàn cây đã đo, gồm replace trên cả B và T. |
| `nghiem-thu-a1-phu-thuoc-pathspec` | F19, lượt 2 | Mở | P2 | Làm phép kiểm ba đường dẫn độc lập với chế độ pathspec thừa kế. Cây đúng phải cho đủ ba dòng khi có và khi bỏ từng biến gây lỗi. Cây chệch vẫn phải đỏ. |

Lượt 1 có một lớp mở, lượt 2 đóng lớp ấy và mở một lớp khác. F17 vẫn dùng kết quả đóng ở lượt 1. F19 xuất hiện lần đầu. ADR-0069 Q4 chưa kích hoạt mục sổ xét lại theo lớp ở lượt này.

## FINDING

### F19 · P2 · `nghiem-thu-a1-phu-thuoc-pathspec`

A1, dòng 96 và 99. Khối lệnh chạy đúng từ gốc kho với B, T, P hợp lệ và T có đúng cây `728fc92fe872540b8812542d1278298a34392424`. Khi môi trường Bash đã có `GIT_GLOB_PATHSPECS=1` hoặc `GIT_ICASE_PATHSPECS=1`, phép so cây vẫn in `A1 DAT`, rồi `ls-tree` thoát 128 vì không hỗ trợ magic tương ứng. Mỗi lần chỉ đổi một biến môi trường, dùng nguyên khối A1 và đúng cùng commit. Ba dòng bắt buộc vắng mặt, nên Executor làm theo đặc tả không thể nghiệm thu ứng viên đúng trên môi trường đó. Cấu hình đường dẫn của Git có thể thay đổi kết luận ngay cả khi B, bản vá và T đều giữ nguyên. [Ca glob](.wp1945-r2-evidence/controls/glob.stderr) · [Ca icase](.wp1945-r2-evidence/controls/icase.stderr) · [Cây đúng](.wp1945-r2-evidence/controls/clean.stdout)

Có thể chuẩn hoá các biến môi trường pathspec ngay ở lệnh đọc ba dòng, hoặc đọc `ls-tree -r -z` không truyền pathspec rồi chọn đúng ba đường dẫn bằng so byte. Ghim điều kiện thành công sau khi đã kiểm đủ ba dòng và mã thoát Git. Đã đo riêng bước liệt kê: vô hiệu từng biến đưa nguyên khối về cùng đầu ra với ca sạch. Liệt kê đệ quy không truyền pathspec cũng trả đúng ba mục khi lọc theo đường dẫn, trong cả hai môi trường gây lỗi. Phép đo gợi ý này dùng cây chuẩn của reviewer.

## BẢNG SĂN

| Giả thuyết | Phép rà và kết quả |
|---|---|
| Cây T có thay đổi ngoài write set nhưng ba blob giữ nguyên | Giữ ba blob, thêm tệp thường hoặc gitlink. Cả hai đỏ. Gitlink vẫn đỏ khi `diff.ignoreSubmodules=all`. So tree OID gồm tên, mode, loại, blob và cây con. A1 không gọi diff để chọn đường dẫn. |
| Một đường dẫn trong write set có blob hoặc mode sai | Trả riêng blob `ops/don_rac.py` về B, hoặc đặt mode `100755` cho đúng blob T. Cả hai đỏ. T bằng B cũng đỏ, hiện ba blob B. |
| Replace làm sai cây mong đợi hoặc che đối chứng âm | Đo riêng phép đọc mặc định để xác nhận cả B được thay và T có gitlink đều thấy cây đúng qua replace ref. Nguyên khối A1 vẫn đạt khi thay B, vẫn đỏ khi T sai bị che. |
| Cài đặt index, kiểu checkout hoặc pathspec làm cây đúng đỏ oan | `core.splitIndex=true`, sparse checkout với sparse index (ba tệp ngoài vùng checkout), `core.autocrlf=true`, `core.filemode=false`, `core.abbrev=7`, index thừa kế, literal và noglob đều đạt. Glob và icase làm vế cuối thoát 128. **F19**. |
| Tín hiệu in ra lẫn lỗi hạ tầng với kết luận nội dung | Các đối chứng âm thông thường đều in `A1 DO` với rc khối 0 vì rc cuối đến từ `ls-tree`. F19 cho trường hợp ngược lại: in `A1 DAT`, rc 128, thiếu ba dòng. Đặc tả mô tả hai vế bằng stdout nên chỉ dựa vào rc hoặc riêng dòng `A1 DAT` đều sai. |
| Thư mục tạm hết chỗ, đường index tạm bị lấy sau `mktemp -u`, đối tượng thiếu hoặc stdout của Git bị cắt | **KHÔNG ĐO ĐƯỢC**. Khi một bước dựng cây lỗi, chuỗi có thể in `A1 DO` cho cây đúng. Lỗi `cat-file` giữa pipeline không được kiểm riêng. Dùng thư mục tạm tạo nguyên tử, dọn khi xong và báo lỗi dựng/đọc riêng để dễ phân biệt. Không dựng đối tượng hoặc kho hỏng cho phép rà này. |
| Truyền OID của một đối tượng tag thay cho OID commit | **KHÔNG ĐO ĐƯỢC**. Dùng `cat-file commit` có thể dereference tag. Việc chứng minh B/T là exact commit thuộc bước chọn mỏ neo theo §3.2.1. Tag ngoài miền đầu vào B/T của packet. |
| Git trả batch sai khung hoặc lỗi vô can sau dấu của y05 | **KHÔNG ĐO ĐƯỢC**. Hai giới hạn đã ghi ở lượt 1. G3/G5 và bản vá giữ nguyên. Không dựng thêm dữ liệu lỗi. [Bảng săn lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#bảng-săn) |

Trong các đường đã đo, không thấy kết quả đạt đủ hai vế khi cây commit T khác cây mong đợi.

## BẢNG ĐO

Ubuntu 24.04.5 LTS, Git 2.43.0, Python 3.13.18, 4 CPU. Dựng các cây đối chứng và chạy các nhóm đối chứng độc lập song song, tối đa bốn tiến trình. Bản sao Git rời nằm trong sandbox, bỏ remote của bản sao trước khi đo. Checkout được giao chỉ dùng để đọc.

### Khối A1 nguyên văn, dòng 89–96

```bash
  G="git --no-replace-objects -c core.useReplaceRefs=false"
  X="$(mktemp -u)"   # index tạm, không đụng index của checkout
  GIT_INDEX_FILE="$X" $G read-tree "$B" &&
  GIT_INDEX_FILE="$X" $G apply --cached --whitespace=nowarn "$P" &&
  MONG="$(GIT_INDEX_FILE="$X" $G write-tree)" &&
  CO="$($G cat-file commit "$T" | sed -n '1s/^tree //p')" &&
  [ -n "$CO" ] && [ "$MONG" = "$CO" ] && echo "A1 DAT $CO" || echo "A1 DO"
  $G ls-tree "$T" -- docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md ops/don_rac.py ops/don_rac_test.py
```

Khối được trích theo byte, gồm hai dấu cách đầu dòng. SHA-256 của script là `8ca2a1b5fcb15524ef492084d4a6a42030be8ebafe74decfbb3107a210688eea`. Chạy `bash ../a1.bash` từ gốc bản sao, truyền B, T, P qua môi trường. P là đường dẫn tuyệt đối tới bản vá đã băm `011bdd11e42ddaa57ef91b2b66e559d172e044637d08166af64c4ca472dd6988`. T dựng bằng `git apply --index --whitespace=nowarn` trên checkout rời của B rồi commit. `TMPDIR` trỏ vào thư mục riêng của từng ca trong sandbox.

Đặc tả cho biết cần lấy B từ lease, T từ ứng viên và P từ hiện vật đã băm. Người thi hành cần cấp ba biến trước khi chạy. Nếu chạy tệp Bash riêng thì cần export hoặc truyền qua môi trường. Các thao tác dựng đối chứng chỉ được mô tả bằng kết quả, nên phải tự chọn cách dựng cây thử. A1 yêu cầu đọc cả dấu và ba dòng. Người thi hành phải tự chẩn đoán lỗi ở các bước dựng cây, đọc commit và đọc ba mục vì khối không xuất một mã thoát chung đại diện cho A1. Hai biến pathspec ở F19 chưa được nêu trong điều kiện chạy.

| Đầu vào/cấu hình | Dấu A1 | Ba mục `ls-tree` | rc khối | Đánh giá |
|---|---|---|---:|---|
| Cây đúng | `A1 DAT` | Đủ, đúng blob/mode | 0 | Đạt |
| Cây đúng, `diff.ignoreSubmodules=all` | `A1 DAT` | Đủ, đúng | 0 | Đạt |
| Cây đúng, B bị replace | `A1 DAT` | Đủ, đúng | 0 | Đạt |
| Thêm gitlink, cả mặc định lẫn `diff.ignoreSubmodules=all` | `A1 DO` | Ba mục giữ nguyên | 0 | Đỏ đúng |
| Thêm tệp thường | `A1 DO` | Ba mục giữ nguyên | 0 | Đỏ đúng |
| Đổi một blob | `A1 DO` | Một blob khác | 0 | Đỏ đúng |
| Đổi mode thành `100755` | `A1 DO` | Một mode khác | 0 | Đỏ đúng |
| T bằng B | `A1 DO` | Ba blob B | 0 | Đỏ đúng |
| T có gitlink bị replace che, cả khi đặt `diff.ignoreSubmodules=all` | `A1 DO` | Ba mục giữ nguyên | 0 | Đỏ đúng |
| Cây đúng, `GIT_GLOB_PATHSPECS=1` | `A1 DAT` | Lỗi magic `glob`, thiếu cả ba | 128 | Đỏ oan, F19 |
| Cây đúng, `GIT_ICASE_PATHSPECS=1` | `A1 DAT` | Lỗi magic `icase`, thiếu cả ba | 128 | Đỏ oan, F19 |

B thử `6ec7a668c2a098c23e52c28b4259efe579f83f30`, tree `25e5085074ad9a5508e74d2f4173445461629dbb`. T thử `3d9bd25db0961302899969163a306423e732eee2`, tree `728fc92fe872540b8812542d1278298a34392424`, cha là B. Đối chứng gitlink `00307dc8e49f150f591795f2216483bc69a3ad46`, tree `ae606e1217c26811d342a2b0be3b851b598da3db`. [Định danh cây](.wp1945-r2-evidence/controls/trees.tsv) · [Đối chứng gitlink](.wp1945-r2-evidence/controls/gitlink.tsv) · [Giá trị tại B](.wp1945-r2-evidence/controls/B.ls-tree) · [Giá trị tại T](.wp1945-r2-evidence/controls/T.ls-tree)

### Đọc lại nội dung cố định

| Mục | So với bản vá và nguồn bằng chứng |
|---|---|
| G1 | Hunk ADR-0070 chỉ sửa D6(a). Giữ nhánh mới, tương lai, đã gộp và nhánh không đọc được ngày. Hai đợt D3/D4 theo packet bỏ qua tuổi. D5, D6(b), D9–D11 giữ nguyên. |
| G2 | `lenh_nhanh` lấy cutoff từ chính `bn.d["luc_utc"]` trừ `TUOI_NHANH`. So `>`, để biên đúng 7 ngày đi tiếp. Nhánh mới ghi `giu` và `D6.tuoi` trước mọi đường tag/xoá và ở cả bốn chế độ. `y01` đo biên lệch một giây, ngày tương lai, nhánh đã gộp và author khác committer. `y02` đo hai đợt packet. |
| G3 | `ngay_theo_sha` sắp và bỏ SHA trùng, đọc `cat-file --batch` từ SHA trong `TienDo`, tắt replace. Khuôn byte, phần đầu commit và số dòng `committer` khớp G3. Lỗi rc hoặc header định danh sai dừng với `Dung(3)` trước thay đổi ref hoặc ghi biên nhận. Tái dùng `y03`–`y05` và giới hạn ở bảng săn. |
| G4 | Xếp theo `(ngày, tên)` có trần, dùng 0 cho ngày không đo được. Xếp theo tên khi không có trần. Giữ vì tuổi diễn ra trước kiểm trần và không tăng bộ đếm. Tái dùng `y01`, `y07`, `h4`. |
| G5 | Hunk bộ kiểm thêm `y01`–`y07`, ghim ngày tại `Kho.nhanh`, năm tự kiểm phân hạng và dấu lệnh ở `y05`. G5 ghi rõ commit gốc và commit gộp lấy ngày môi trường. Tái dùng bằng chứng lượt 1 cho F17, 7/7 tự kiểm, 4/4 đột biến đích `y05`, 75/75 ca khi chạy từng ca và đối chứng B. Giới hạn đã biết của dấu `y05` nằm ở bảng săn. |
| Số liệu và lời khai | Hai cột blob/mode khớp cả sáu mục. `git diff --numstat B T` cho ADR +4/-1, mã +31/-7, bộ kiểm +312/-17, tổng 3 tệp và 347 dòng thêm. `git diff --check B T` rc 0. Các ca A1 được đặc tả nêu đều tái lập. Kết luận A1 còn thiếu điều kiện môi trường ở F19. Không thấy mâu thuẫn mới giữa G1–G5 và nội dung đóng băng. |
| Tái dùng bằng chứng | Bản vá giữ nguyên từng byte. Dẫn lại kết quả A2, hai tập 16 ID selftest đỏ giống nhau trên sandbox lượt 1, kích thước/lớp `sensitive`, 5 lớp kế thừa và ảnh ref lưu của lượt 1. Các đường dẫn log tương đối của lượt 1 không có trong bản checkout hiện tại. Nguồn tái dùng là chính verdict đã lưu. |
| Lời khai 147 đột biến | Phiên soạn báo đã giết 147/147 trên đúng blob, chạy theo mảnh. Lượt 1 đo 4/4 đích `y05` và ghi rõ 143 mục còn lại chưa chạy lại trong phiên ấy. Lượt 2 dùng lại phần bằng chứng đó. 147/147 là lời khai phiên soạn, **KHÔNG ĐO ĐƯỢC** độc lập trong lượt này. `full_mutant_audit` trên exact T vẫn là cổng riêng. |
| Ngoài sandbox | **KHÔNG ĐO ĐƯỢC** exact B/T của Executor, CI, connector, human audit, lượt lịch đầu tiên và trạng thái live. Mục sổ `khac` của đường tách đã đăng cùng lúc đẩy đặc tả theo thông tin điều phối. Không đọc lại Issue trong phiên offline. |

[Nguồn số dòng](.wp1945-r2-evidence/controls/patch.numstat) · [G1–G5 của đặc tả](cay-kho/ops/specs/wp1945-r2.md#muc_tieu) · [Bản vá](cay-kho/ops/specs/wp1945/noi-dung.patch) · [Bằng chứng lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md)

## CHỐT WINDOWS

1. **M3(1)** Không khớp. Nội dung thi công có hai tệp Python trong `ops/`, ngoài làn M8.
2. **M3(2)** Không khớp. Đặc tả khai `windows: unknown`, không chạm các nhóm đường dẫn bắt buộc. Dẫn lại số đo lượt 1 trên cùng bản vá: quét dòng thêm/sửa của hai tệp mã với bảy chuỗi của M3(2), 0 kết quả.
3. **M3(3)** Không khớp vì diff có hai tệp `*.py` trong `ops/`.
4. **M3(4)** Bộ phân loại ở lượt 1 trả `unknown`. Reviewer chốt **`not_required` cho nội dung đặc tả này**. Workflow lịch Ubuntu gọi `nhanh`, task Windows gọi `may`, phần dùng chung giữ nguyên theo so AST lượt 1. Reviewer mã chốt lại trên exact `B..T`. Nếu cổng K6 còn nhận `unknown`, cần chốt của chủ kho neo H. Windows CI và nghĩa vụ M9 vẫn áp dụng theo cổng riêng.

[Chốt và bằng chứng lượt 1](cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md#chốt-windows)

Còn 0 P0, 0 P1 và 1 P2 mở. F19 chặn nghiệm thu một cây đúng khi chạy nguyên A1 trong môi trường đã đo.

Bản ghi `dac_ta-2.json` đã qua `packet_loop.py kiem-verdict` với bản ghi lượt 1, rc 0.

KET_LUAN: changes_requested
