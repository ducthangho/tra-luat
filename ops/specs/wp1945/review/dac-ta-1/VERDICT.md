verdict: changes_requested
reviewed_sha: ddbd14bf7f412ecf8d737616fa0742c5754d9b47
spec_sha256: 7d1cf0c105594bd06042c8e3600f3a054374c392ea4685d17e7c9960ceb5992c
reviewed_tree: 9bb130747bba10805e48d170d5c47311f0773563
reviewer: Codex (OpenAI, GPT-6), phiên API với shell cục bộ, offline

Nguồn được giao là `cay-kho/ops/specs/wp1945-r1.md` tại `reviewed_sha`. Blob `54dbb68c59208d35c73cb7d42bfd75005de141f3` tại HEAD và bản làm việc cùng SHA-256 ở đầu verdict. Bản vá tại HEAD có blob `3f827a52a219fba9db749d0497018188a4701f42`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu verdict trọn của wp1944 lượt 2 và bản ghi dở lượt 3. Đây là lượt 1 của wp1945, nên `doi_chieu` trong JSON rỗng theo Q5.

| Finding | Nhãn | Kết quả tự đo |
|---|---|---|
| F17 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | Năm tự kiểm mới đều ghi `HONG:<ca>:` và được xếp `TIN_DUNG_GIA` (mã ca 4). y01 bác `ValueError` và `Dung(3)` ở dựng gương. y05 bác cả `Dung(3)`, `Dung(2)` và `SystemExit(1)` trước dấu lệnh đọc ngày. Bốn đột biến có đích y05 vẫn `GIET` qua `[ca lenh]`. Cùng một `chay_xong` chặn rc khác 0 và thiếu biên nhận ở y01–y04, y06–y07. Trên mã B, y05 vẫn đỏ đúng `[ca lenh]` vì không thử đọc, trả 0 và ghi biên nhận. [Log](review-evidence/cases.jsonl) |
| F18 · `doi-chieu-write-set-bo-sot-duong-dan` | **VÁ HỜ** | Dùng index riêng để thêm gitlink `extra-embedded` (mode `160000`) vào cây giữ nguyên cả ba blob T. Với `diff.ignoreSubmodules=all`, phép đọc cũ trả đúng ba đường dẫn. Thêm `--ignore-submodules=none` như A1 trả bốn, đưa `extra-embedded` trở lại tập so. Cây áp bản vá sạch vẫn trả đúng ba. Cùng lớp còn tái hiện khi Git đọc qua replace ref, xem F18 bên dưới. [Log gitlink](review-evidence/a1.log) · [Log cây thật](review-evidence/a1-object-view.log) |

## FINDING

### F18 · P2 · `doi-chieu-write-set-bo-sot-duong-dan`

Sửa câu A1 về hai lệnh đọc cây và lời bảo đảm “bất kể cấu hình git của máy”. `--ignore-submodules=none` đóng đường lọc gitlink do cấu hình diff, nhưng cả `git diff` và `git ls-tree` mặc định vẫn đọc qua `refs/replace`. Đo tại chỗ trên commit thử `1d6269ab6df6ef4861faab8d234a470e095e92c9` có gitlink ngoài phạm vi: khi Git dùng replace ref cục bộ, hai vế A1 chạy đúng nguyên văn đều xanh, với đúng ba đường dẫn và ba blob. Cùng OID đó, đọc đối tượng gốc cho thêm `extra-embedded` mode `160000`. Đây là cùng lỗi đọc thiếu phạm vi thật của F18. Nếu checkout thi hành có replace ref, A1 có thể xác nhận một ứng viên mà commit thực vẫn chứa đường dẫn ngoài write set, trái PROTOCOL §5 và INV-09. Hậu quả xảy ra ngay ở nghiệm thu của packet này.

Ghìm cách đọc đối tượng gốc cho **cả hai vế A1** và phép đối chứng blob ở B, ví dụ `git --no-replace-objects diff --name-only --no-renames --ignore-submodules=none -z "$B" "$T" --` và `git --no-replace-objects ls-tree "$T" -- <ba tệp>`, chạy từ gốc kho, đòi rc 0 và so đúng đường dẫn, mode, loại, blob. Áp cách đọc ấy khi neo tree của exact B/T. Giữ cả đối chứng gitlink chịu `diff.ignoreSubmodules=all` và đối chứng chế độ replace, với cây đúng làm vế dương. [Số đo đối chiếu](review-evidence/a1-object-view.log)

## BẢNG LỚP

| Slug | Finding ID | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F17 từ wp1944 | Đóng | — | Ca cần biên nhận dùng `chay_xong`. Ca chờ lỗi xác nhận đã đến lệnh đọc ngày trước khi tính lỗi chạy con là tín hiệu của chốt. | Tự kiểm 7/7 đúng hạng, 4/4 đột biến đích y05 bị giết, cùng đối chứng trên B. Tự kiểm lỗi vô can đo trước lệnh đọc ngày. |
| `doi-chieu-write-set-bo-sot-duong-dan` | F18 | Mở | P2 | Đọc cây gốc đúng OID, so đủ đường dẫn, mode, loại và blob. | A1 đúng với cây bản vá và thấy gitlink khi chỉ có `diff.ignoreSubmodules=all`. A1 hiện vẫn đọc thay thế đối tượng khi có replace ref. Đối chứng độc lập bằng phép đọc cây gốc đã đỏ đúng. |

## KIỂM MỤC TIÊU VÀ NGHIỆM THU

| Mục | Kết quả |
|---|---|
| G1 và ADR-0070 | Diff ADR chỉ sửa D6(a). D5 và D9–D11 giữ nguyên. `--packet` bỏ qua phép đọc và chốt tuổi, gồm D3 và D4. Câu tuổi ở D6 khớp mốc receipt, bao gồm ngày tương lai và nhánh đã gộp. |
| G2 | `lenh_nhanh` dùng `luc_utc` của chính biên nhận trừ `timedelta(days=7)`, so `>` và bỏ qua ngay trước cả trần, tạo tag và xoá. y01 qua bốn chế độ, ghim mốc 12:34:56Z, kiểm đúng biên và lệch một giây, nhánh gộp, ngày tương lai, author khác committer và cả tập ref. y02 và y06 đo đường packet và nhánh mặc định khác `master`. |
| G3 | `ngay_theo_sha` hỏi đúng SHA chụp bởi `TienDo`, sắp và loại SHA trùng, đọc `cat-file --batch` với `core.useReplaceRefs=false`. Khuôn byte, vùng header và số dòng `committer` đúng đặc tả. y03 dùng 19 trường hợp sai khuôn ở hai trạng thái commit-graph. y04 kiểm ref lùi và replace; y05 đạt với rc lỗi và phản hồi sai định danh trong cả bốn chế độ. Dữ liệu phản hồi lỗi khác xem BẢNG SĂN. |
| G4 | Khi có trần, dùng khoá `(ngày, tên)`, có `0` cho ngày không đo được. Khi không có trần, dùng tên. Giữ vì tuổi không tăng bộ đếm. y01, y07 và h4 xác nhận các biên trần 1 và 2, thứ tự khi bằng ngày và trường hợp còn chỗ. |
| G5 | So trực tiếp tệp khi áp r2 và r1. Tách lỗi chạy con qua `chay_xong`; y05 bổ sung dấu trước khi trả payload thử và vẫn thử cả hai kết quả lỗi, cả bốn chế độ. Bỏ hai đột biến mà bằng chứng cũ chỉ là sập. 147 đột biến còn lại giống từng tuple, gồm bốn đích y05 đã đo lại. Năm tự kiểm mới canh lỗi bước dựng gương. y05 kiểm hậu điều kiện biên nhận và tập ref. |
| A1 | Việc đóng băng bản vá bằng SHA-256, mode và blob phù hợp PROTOCOL §3.2.1 và §5. Cây sạch đạt, cây B đỏ về blob. F18 làm hở chính phép đọc exact tree. Điều kiện chỉ cấp lease khi ba blob nền khớp và các cổng trên exact B/T vẫn áp. |
| A2 | Ca, Ruff, `diff --check`, `adr-song` và `doctrine-scan` đã đo cục bộ. Đã đo tự kiểm và đột biến đích y05 như giao. Chưa chạy một lượt tổng `python3 ops/don_rac_test.py` trong phiên này. `full_mutant_audit`, CI, selftest trên checkout Executor và các gate trên exact T vẫn cần biên nhận của đúng mốc. |
| L1–L3, L6 | Số đo có đơn vị. G1 chiếu vào ADR, G2–G4 vào mã và G5 vào bộ kiểm. Đối chứng B chuyển màu như yêu cầu cho các ca mới, với y02/h4 giữ bất biến. Thước đo đường dẫn còn xanh giả theo F18. |
| L4–L5, ADR-0068/0069 | Đếm lại 5 lớp kế thừa, lần lượt `4/5/4/2`, `4/4/2/2`, `3/2/2/2`, `2/2/2/2`, `2/2/2/2` theo thứ tự đặc tả. F18 có một lần ở wp1944 nên chưa vào nhóm mang hai lần kế thừa. r1 có dòng khai ADR-0069, luồng dừng và tách theo Q3. Cần đọc lại số liệu live trước các mốc công bố. |
| L7 và ADR-0067 | Không thấy điểm hỏi tự đặt. Hàng E2 gắn với cổng băm, lease, audit, Windows hoặc merge, và điều kiện chuyển tiếp được xét tại thời điểm làm. Mốc thẩm quyền trên Mission/Issue không xác minh được offline. `pham_vi_e` phù hợp diff đã đo, vì đổi chốt tuổi trong đường D6 mà không đổi quyền của Executor hay các điều kiện xoá D5. |

## BẢNG SĂN

| Giả thuyết | Cách thử | Kết quả và giới hạn |
|---|---|---|
| Mode, blob, hoặc đường dẫn bổ sung lọt A1 | Đối chiếu cây A1 thật và đối chứng gitlink dùng cấu hình submodule, rồi so lại exact tree với và không có chế độ replace. Bằng chứng r2 cho dòng chèn và mode `100755` vẫn áp cho phép so blob/mode khi đọc cây gốc. | Cấu hình submodule bị chặn. Khi có replace ref, A1 có thể đọc cây khác exact commit. **F18**. |
| y05 tính nhầm lỗi ở dựng gương là giết đột biến | Dùng đúng `TU_KIEM`, các đột biến đích y05 và đối chứng `DON_RAC_MA` trên B. | Đã đo. Lỗi vô can ở dựng gương ra mã ca 4. Đối chứng B và bốn đột biến đích y05 đổi màu đúng dấu. **F17 đóng**. |
| Trả rc 0, header đúng SHA/loại nhưng thiếu byte payload, sai ký tự kết thúc bản ghi hoặc thừa dữ liệu cuối lô | Với bộ thử của phiên điều phối, giữ một nhánh cũ đáng lẽ được xử lý, đổi riêng cách kết khung phản hồi `cat-file`. Đo rc, biên nhận và toàn bộ ref. | **KHÔNG ĐO ĐƯỢC**. Dự đoán tĩnh cho bản ghi cuối: hàm cắt theo kích thước mà không kiểm đủ byte/ký tự kết thúc/phần dư, nên có thể đi tiếp. Chưa có số đo cho thấy Git thật trả dạng đó với rc 0. |
| Chốt y05 phân hạng nhầm lỗi vô can sau dấu đã vào lệnh | Phiên điều phối cho lượt chạm điểm in dấu rồi dừng ở công đoạn khác bằng lỗi không traceback. So với lỗi thực từ phép đọc và với đường mã B hoàn tất không đọc. | **KHÔNG ĐO ĐƯỢC**. Dự đoán một mã thoát khác 0 sau dấu có thể thành `[ca lenh]` dù nguyên nhân nằm ngoài điều ca đang đo. Giới hạn này thuộc bằng chứng hồi quy, và khác trường hợp F17 đã đo trước dấu. |
| Biến đổi ref trong cửa sổ H1 làm dùng SHA chưa đối chiếu | Dùng bằng chứng H1 kế thừa để phân biệt đổi ref trước khi chụp `TienDo` với đổi sau ảnh chụp y04. Đọc lại nhánh máy chủ sau CAS. | Tái dùng r2 cho H1 và hai blob giữ nguyên. y04 trên r1 xác nhận cửa sổ sau ảnh chụp. Cửa sổ trước ảnh chụp đã khai ngoài phạm vi và có từ B. |

## BẢNG ĐO

Đo ngày 26-12-2026 UTC tại sandbox, Ubuntu 24.04.5 LTS, Python 3.13.18, Git 2.43.0, 4 CPU. Cây áp bản vá `c5c6782a798fbd2cb31fbe5c43a0e0558ef34d4b` được tạo từ nền thử `93ada135f6b702c21e6f30efd1395b044def4b2a` (tree `159f9f1f0e6b714825d4d01552e73da0b69b27b5`). Reviewed SHA ở đầu tệp là HEAD của checkout đặc tả. B lúc cấp lease và T của Executor vẫn chưa có.

| Hạng mục | Phép đo và kết quả |
|---|---|
| Nguồn và kích thước | `sha256sum` khớp băm đặc tả, bản vá `011bdd11e42ddaa57ef91b2b66e559d172e044637d08166af64c4ca472dd6988` và wp1944 r3 `b286c5fee674fbbfcae8a903ec5e19ab91c9507ac075e83f0382e673b235b0e1`. `git apply --index` rc 0. `diff --numstat` tại 12:11:30Z cho ADR `+4/-1`, mã `+31/-7`, bộ kiểm `+312/-17`, tổng 347 dòng thêm trên 3 tệp. `diff --check` rc 0. [Cây và số dòng](review-evidence/a1.log) |
| Ba blob và phạm vi | `ls-tree` nền và cây thử khớp đủ 6 blob, mỗi mục mode `100644` loại `blob`. Cây sạch có đúng 3 đường dẫn. Hai đoạn diff ADR và mã công cụ giống r2 từng byte, nên tái dùng bằng chứng r2. AST xác nhận chỉ `lenh_nhanh` đổi trong 39 định nghĩa gốc và thêm `ngay_theo_sha`. [Diff bộ kiểm r2 → r1](review-evidence/r2-r1-test.diff) |
| Trần, nhánh nền lưu | Ba phép đo land của ADR-0053 và ADR-0055 đều lần lượt có rc `0/128/0` trên clone đầy đủ với ref `origin/master` lưu `6ec7a668c2a098c23e52c28b4259efe579f83f30`. Nền thử là tổ tiên và ba blob B khớp ref lưu. 3 tệp, 347 dòng thêm nằm trong trần 6 tệp, 450 dòng thêm. Classifier của `lease_publish.py` trả `sensitive` với 3 đường dẫn, lớp hiệu lực cũng là `sensitive`. Ref lưu chưa được fetch trong phiên offline. |
| Ca đích | `python3 -B ops/don_rac_test.py --mot-ca <tên>` cho y01–y07 và h4. Cây bản vá: 8/8 rc 0. Test cây bản vá với `DON_RAC_MA` trỏ bản B có `lease_publish.py` cạnh mã: y02 và h4 rc 0; y01/y03/y04/y06/y07 rc 3 `[tron kho]`; y05 rc 3 `[ca lenh]`. [Log từng ca](review-evidence/cases.jsonl) |
| Ca toàn bộ và ngày | Chạy từng ca: 75/75 rc 0 mặc định và 75/75 rc 0 với `GIT_COMMITTER_DATE=2026-12-26T12:12:12Z`. y02 với `GIT_COMMITTER_DATE=invalid` ra rc 4 tại `git commit -qm goc`. [Log từng ca](review-evidence/cases.jsonl) |
| Đột biến | Nền có 68 ca, 84 đột biến chính và 2 tự kiểm. Cây bản vá có thêm 7 ca, 63 đột biến chính và 5 tự kiểm, tổng tương ứng là 75, 147 và 7. `chay_dot_bien` cho 7/7 tự kiểm đúng hạng và 4/4 đột biến đích y05 `GIET`. 143 đột biến chính khác giữ tuple như r2 và không chạy lại theo phạm vi lượt này. Do vậy không ghi `147/147` là kết quả của lượt này. [Log](review-evidence/cases.jsonl) |
| ADR, doctrine, lint | `packet_loop.py adr-song --root .` rc 0, 70 ADR/70 dòng. `doctrine-scan --root .` rc 0, 20 tệp, 0 vi phạm. `ruff 0.17.8` đúng pin CI, `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` rc 0. |
| Ảnh ref và mốc vận hành | Đo lại 536 remote-tracking ref lưu, bỏ `HEAD` và `master` còn 534 nhánh, 526 SHA khác nhau. Dùng `ngay_theo_sha` với cutoff của 11:31Z ngày 26-12-2026 được 138 mới, 396 cũ, 0 không đọc được. Đây là phân hoạch theo tuổi của ảnh ref lưu. **KHÔNG ĐO ĐƯỢC** 485 → 359 `se_lam`, trạng thái/mã của cả 396 nhánh ở lần chạy thật, và 0 người giữ live lúc 11:10Z. |
| Dữ kiện ngoài sandbox | **KHÔNG ĐO ĐƯỢC** plan revision 2 của Mission #1506 (lời khai: chỉ DON-RAC-A/B/C), mục sổ `khac` trên Issue #1939, mục sổ tách wp1944 được khai đã đăng cùng lúc đẩy đặc tả, nội dung Issue #1945, exact B/T, CI của PR, `full_mutant_audit`, connector, `human_audited` và lượt lịch GitHub đầu tiên. |
| Selftest | `python3 -B scripts/tl.py --selftest` trên nền thử và cây áp bản vá đều rc 1, 1778/1794. Hai tập 16 ID `[FAIL]` bằng nhau. Vế trên checkout Executor chưa đo. [Nền](review-evidence/selftest-base.log) · [Cây bản vá](review-evidence/selftest-patch.log) · [ID đỏ](review-evidence/selftest-failed-ids.txt) |

## CHỐT WINDOWS

1. **M3(1)** không khớp. Diff có hai tệp Python của sản phẩm và bộ kiểm, ngoài làn sổ sách M8.
2. **M3(2)** không khớp. Không đường dẫn nào thuộc nhóm bắt buộc, đặc tả khai `windows: unknown`. Quét bảy chuỗi quy định (`os.name`, `sys.platform`, `platform.system`, `subprocess`, `encoding=`, `os.sep`, `pathlib`) trên dòng thêm/sửa của hai tệp mã bằng `git diff -U0`, có 0 kết quả (`rg` rc 1).
3. **M3(3)** không khớp vì hai tệp là `*.py` trong `ops/`.
4. **M3(4)** bộ phân loại cục bộ trả `unknown`. Reviewer chốt **`not_required` cho nội dung đặc tả đã đo**. Workflow lịch gọi `nhanh` trên `ubuntu-latest`, task Windows gọi `may`, phần thực thi dùng chung không đổi qua so AST. Reviewer mã cần chốt lại trên exact `B..T`. K6 vẫn cần quyền chủ kho neo H nếu cổng còn nhận `unknown`. Kiểm tra CI Windows và nghĩa vụ `full_mutant_audit` theo M9 áp riêng. Helper `_cham_m9` trả `True` cho cây bản vá.

F18 là finding còn mở duy nhất, mức P2. Bản ghi `dac_ta-1.json` đã qua `packet_loop.py kiem-verdict`.
