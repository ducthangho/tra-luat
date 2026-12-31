verdict: changes_requested
reviewed_sha: 87c3aae126a5142f8a4908655b1810f9c4f156c9
spec_sha256: 5ebaa40ed00c1f0ce9895b00191a505690bc1125ac847d702732022c650a135c
reviewed_tree: 34d63977e6867a49080f2cd206d8ae2f72adde66
reviewer: Codex (OpenAI, GPT-6), phiên API với shell cục bộ

## FINDING

### F17 · P3 · `nghiem-thu-khong-phu-tung-chot`

Sửa G5 và phần A2 mô tả bằng chứng của đột biến. `so_tron` (bản vá, `ops/don_rac_test.py:628–638`) đổi mọi lượt con trả rc khác 0 hoặc thiếu biên nhận thành `TinHieuChotCa` với dấu `[sap…]`. `phan_hang` (dòng 1699–1705) xếp mọi rc 3 có `DO:<ca>:` là `GIET`. Đối chứng `python3 -B review-evidence/assertions.py` dùng chính bộ phân hạng, gây `ValueError` ở bước vào gương trước khi xét ngày. Kết quả thật `GIET`, `DO:y01_bien_7_ngay_moi_che_do:[sap kho] ValueError: loi doc cau hinh vo can`. Hai tự kiểm đang có chọn `n02`, vì vậy chưa quét đường `so_tron` dùng bởi y01, y03, y04, y06 và y07. y05 có chốt nguyên nhân riêng. Tách mọi lỗi chạy con khỏi sai ngữ nghĩa của kết quả. Với đột biến cố ý làm sập do ngày hỏng, kiểm đúng lỗi tại điểm phân tích ngày và đối chứng lỗi cùng loại từ bước gương. Hệ quả nằm ở độ tin cậy của bằng chứng hồi quy khi sửa bộ kiểm về sau. A1 chặn biến thể bằng blob. [Log](review-evidence/assertions.log)

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1: b08e6f651a01bfafc5b03287a913ec0cd96c5554, đặc tả r1 băm 84661e2d98c9728a925166aa70b16351f4536af68823219118ef8fc80b221cf8, verdict blocked.

| Finding | Nhãn | Kết quả tự đo |
|---|---|---|
| F14 · nguon-ngay-git-chua-neo | **ĐÃ VÁ THẬT** | Phép old_projections dựng đối tượng commit thật. Git 2.43.0 chiếu số âm lớn thành 1, số âm ca graph từ 9223372036854775808 thành 0, và 99999999999 thành 14100654079 sau ghi graph. r2 cho cùng kết quả trước và sau graph. Số âm, 0, số đệm 0, múi giờ sai khuôn và số quá 12 chữ số đều khong_do_duoc/D6.tuoi. Trong lượt thật chỉ nhánh old được gắn tag và xoá. y03, y04 và y05 xanh. [Đối chứng](review-evidence/probe-old_projections.log) |
| F15 · kiem-pham-vi-them-lenh-ngoai-muc-tieu | **ĐÃ VÁ THẬT** | Phép tree_test dựng cây chỉ đổi bit thực thi và cây chèn thêm dòng. Cả hai đúng tập đường dẫn. Cây đổi mode giữ nguyên blob và in 100755. Cây chèn dòng in blob khác. A1 bác cả hai, còn cây áp bản vá qua cả hai vế. M2 cũng đỏ ở [dau that tran]. [Đối chứng cây](review-evidence/probe-tree_test.log) |
| F16 · fixture-phu-thuoc-moi-truong-may | **ĐÃ VÁ THẬT** | G5 xác định rõ phần ngày lấy từ môi trường. y02 với hai biến ngày bằng invalid cho rc 4 tại commit goc, đúng lớp lỗi dựng kho đã khai. Cả 75 ca đều đạt khi bỏ hai biến và khi đặt committer thành 2026-12-26T12:12:12Z. Đọc mã xác nhận Kho.nhanh truyền ngày riêng và Kho.gop dùng môi trường. [Log ca](review-evidence/cases.jsonl) |

## BẢNG LỚP

| Slug | Finding ID | Trạng thái | Mức còn mở | Phương án chung | Phép kiểm và giới hạn |
|---|---|---|---|---|---|
| nguon-ngay-git-chua-neo | F14 (lượt 1) | Đóng | — | Đọc byte gốc đúng SHA, bỏ qua replace và khoá miền giá trị. | M6, hai trạng thái graph, y03/y04/y05. Chốt theo Git cục bộ và đúng blob r2. |
| kiem-pham-vi-them-lenh-ngoai-muc-tieu | F15 (lượt 1) | Đóng | — | So đường dẫn, mode, loại và blob ở cây Git. | A1 trên B/cây bản vá/đổi mode/chèn byte. Hồ sơ offline chưa có exact T của lease. |
| fixture-phu-thuoc-moi-truong-may | F16 (lượt 1) | Đóng | — | Khai rõ fixture nào ghim ngày, fixture nào chịu môi trường. | Lượt ngày hợp lệ và ca ngày sai cú pháp. Lỗi dựng fixture được ghi rc 4 riêng. |
| nghiem-thu-khong-phu-tung-chot | F17 (lượt 2, kế lớp F04) | Mở | P3 | Phân loại lỗi chạy con tách khỏi chốt sai kết quả. Định danh lỗi kỳ vọng ở đối chứng làm sập có chủ đích. | M0, các đường dùng so_tron và ca y05. Sai phân hạng ảnh hưởng bằng chứng hồi quy. Nội dung ứng viên vẫn chịu A1. |

## BẢNG SĂN

Lệnh chạy từ gốc sandbox, trên các bản sao hoặc kho bare fixture. GitHub API được thay bằng fixture gh của bộ kiểm.

| Hướng | Giả thuyết | Lệnh và kết quả thật rút gọn | Kết luận |
|---|---|---|---|
| N1 · áp bản vá | Bản cùng ba tệp nhưng khác mode hoặc có một dòng chèn vẫn lọt A1. | `python3 -B review-evidence/probes.py tree_test` → cây r2 (True, True), đổi mode (True, False), thêm byte (True, False). | **KHÔNG PHẢI LỖI** |
| N2 · B trôi | Bản vá vẫn áp được trên B khác mà tạo sai nội dung. | `python3 -B review-evidence/probes.py drift` → origin/master 6ec7a66…, ba mục cây gốc khớp, apply rc 0 và đúng ba blob T. Thêm dòng ngoài hunk vào B cho blob d0d3b5e…, apply vẫn rc 0 nhưng tạo 828cc6c…. Điều kiện trước lease và A1 đều đỏ đối với biến thể ấy. | **KHÔNG PHẢI LỖI** |
| N3 · đường chạy lịch | Cờ runtime đặt nhánh mới dưới chốt xóa hoặc làm mất lệnh pr. | `python3 -B review-evidence/probes.py workflow` chạy nguyên thân bash và CLI thật, định tuyến remote về bare cục bộ. false: rc 0, fresh/giu/D6.tuoi, không tag hay xoá. true: rc 0, old/da_lam và tag, fresh/giu/D6.tuoi. Có pr.json ở cả hai chế độ. | **KHÔNG PHẢI LỖI** tại chỗ. Attempt trên GitHub **KHÔNG ĐO ĐƯỢC**. |
| N4 · commit bất thường | Số 12/13 chữ số hoặc dữ liệu graph cũ làm đổi kết quả đọc ngày. | `python3 -B review-evidence/probes.py old_projections` → ngày 999999999999 vẫn giu, 1000000000000 khong_do_duoc. Hai lượt graph ra cùng trạng thái. Lượt thật chỉ có refs/tags/luu-tru/old. | **KHÔNG PHẢI LỖI** |
| N5 · 550 nhánh mới | Lô nhiều SHA hoặc trần 100 làm mất nhánh mới hoặc ăn chỗ của nhánh cũ. | `python3 -B review-evidence/probes.py bench` → rc 0, 550 giu/D6.tuoi, 1 da_lam, chỉ tag luu-tru/old, 552 refs trước và sau. | **KHÔNG PHẢI LỖI** ở quy mô đo, commit fixture có kích thước thường. |
| N6 · tái dùng gương | Gương cũ chứa nhánh dư, ref lùi và replace refs sẽ trả tuổi cũ cho nhánh mới. | `python3 -B review-evidence/probes.py stale` → fetch prune ref stale, khôi phục new, rc 0, new/giu/D6.tuoi, chỉ xoá và gắn tag old. y04 đổi ref sau khi TienDo chụp cũng xanh. | **KHÔNG PHẢI LỖI**. Cửa sổ H1 trước ảnh TienDo là giới hạn kế thừa đã khai, lệnh xoá vẫn có CAS. |
| N7 · phân hạng lỗi chạy | Lỗi cấu hình vô can bị tính là tín hiệu giết đột biến. | `python3 -B review-evidence/assertions.py` → GIET, [sap kho] ValueError: loi doc cau hinh vo can. | **LỖI** F17 |

### Phản chứng kế thừa từ wp1939 lượt 3

| Ca | Đo trên r2 và đối chứng | Kết quả |
|---|---|---|
| M1 | `python3 -B review-evidence/counterexamples.py`, nhánh đúng 7 ngày ở 12:34:56Z. | r2 xoá và lưu tag. Làm tròn nửa đêm giữ nhánh. tuoi_moc_tron_ngay đỏ đúng [tron kho]. |
| M2 | Cùng lệnh, đổi riêng che_do đầu biên nhận, và probes.py tree_test cho thay đổi byte. | r2 ghi ap_dung. Đối chứng vẫn xoá hai nhánh nhưng ghi chay_kho. Đột biến đỏ [dau that tran], cây chèn mã cũng không qua A1. |
| M3 | Cùng lệnh, nhánh trên commit thật có 01 +0000. | r2 giữ khong_do_duoc, regex nới xoá nhánh và tạo tag. tuoi_khuon_so_0 bị giết. |
| M4 | Cùng lệnh, ba nhánh cũ và trần 2. | r2 xoá hai, trần cứng 1 xoá một. tran_co_dinh_mot bị giết bởi y07. |
| M6 | probes.py old_projections, so Git với đọc bytes ở hai trạng thái graph. | Chứng minh lại sai khác chiếu ngày và r2 giữ đúng. Xem F14. |
| M8 | counterexamples.py, chỉ một nhánh mới, làm thật trần 1 còn chỗ. | r2 giữ nhánh, đối chứng bỏ chốt thì xoá và tạo tag. tuoi_moi_thi_xoa_khi_tran_con_cho đỏ ở y07 với trần 2. |

[Log M1–M4 và M8](review-evidence/counterexamples.log) · [Log M6](review-evidence/probe-old_projections.log)

## KIỂM MỤC TIÊU VÀ NGHIỆM THU

| Mục | Kết quả |
|---|---|
| G1, ADR-0070 | Chỉ sửa D6(a), +4/-1. Ghi đúng mốc biên nhận, committer, ngày tương lai, nhánh đã gộp, ngày không đọc được và ngoại lệ D3/D4. D5 giữ nguyên, D9/D11 phân biệt quyền dọn của lịch/Land Operator với quyền Executor. |
| G2 | y01 so bốn chế độ và đúng biên một giây ở giờ khác nửa đêm, author khác committer, commit tương lai, nhánh đã gộp, biên nhận và toàn bộ refs. y02 xác nhận hai đợt packet ở khô và thật. Đo trực tiếp workflow cho hai chế độ thực tế. |
| G3 | y03 kiểm 19 commit sai khuôn ở hai trạng thái graph. y04 xác nhận SHA khi thay ref và khi có replace. y05 tiêm lỗi tiến trình và sai định danh đối tượng, đòi đúng nguồn lỗi, rc 3, vắng biên nhận và ref nguyên. Phép chiếu M6 xác nhận F14 đã đóng. |
| G4 | y01 đo thứ tự có và không trần, đồng giây xếp theo tên, ngày không đo được xếp đầu. H4 và y07 đo trần 1 và 2, không tính nhánh giữ vào ngân sách, chạy khô vẫn kê hết. M4/M8 và kho 550 nhánh có đối chứng trạng thái và refs. |
| G5 | 68 → 75 ca, 84 → 149 đột biến chính, hai tự kiểm giữ nguyên. Ngày của Kho.nhanh kiểm tường minh, rc 4 của ngày sai khai đúng. F17 xác định giới hạn của tuyên bố giết đột biến đúng lý do. |
| A1 | Đạt trên cây sinh từ patch. Cây B, mode khác và chèn byte đều đỏ. lenh_nhanh là định nghĩa cũ duy nhất thay đổi trong 39 định nghĩa công cụ. Thêm ngay_theo_sha và hằng 7 ngày. Có thể neo hiện vật bằng digest và mục cây theo protocol §3.2.1 và §5. Cổng exact SHA, tổ tiên, lease và write set vẫn áp. |
| A2 | Các vế cục bộ và đối chứng B đo ở bảng dưới. F17 làm yếu diễn giải về răng của suite. Exact T, CI, audit đầy đủ, connector và audit người là các mốc riêng cần evidence trên T. |
| L1–L2 | Các số có đơn vị ca, đột biến, nhánh, dòng, giây và ngày. G1 ánh xạ ADR, G2–G4 vào công cụ, G5 vào bộ kiểm. Workflow được kiểm theo đường gọi hiện hữu. |
| L3, L6 | A1 có đối chứng byte/mode và vế âm trên B. A2 có ngưỡng rõ và đối chứng hành vi cũ. Dấu [tron kho]/[ca lenh] lấy ở từng ca kèm rc. F17 thuộc phân hạng nguyên nhân. |
| L4–L5 | Năm bộ đếm kế thừa khớp. Snapshot cho đúng 534 nhánh, 138 mới, 396 cũ. Các số vận hành còn phụ thuộc PR, lease, tag và chỉ mục Issue của mốc lịch sử. |
| L7, ADR-0067 | Các điểm cần chủ kho gắn E2 và khai E4/E5. QĐ2/QĐ5 phụ thuộc phạm vi Mission được duyệt, phải xác minh trước đóng băng/cấp lease. Đường miễn P3 thuộc thẩm quyền riêng. |
| ADR-0068, ADR-0069 | Giữ ba slug lượt 1, nối F17 về lớp của F04. Lớp F17 có hai lần kế thừa. Lượt hiện tại là lần thứ ba nên phiên giữ việc phải ghi mục sổ xét lại neo lượt theo Q4/Q6. Chưa chạm lần thứ năm. |

## CHỐT WINDOWS

Áp ADR-0060 M3 theo thứ tự trên diff 93ada135… → cây r2 6f0cca8b….

1. Làn sổ sách M8 không khớp vì diff có hai tệp Python thực thi.
2. Mức required không khớp. Ba đường dẫn nằm ngoài nhóm bắt buộc, spec khai windows: unknown. Quét bảy chuỗi M3 trên các dòng thêm/sửa của tệp mã lấy từ git diff --cached -U0 có 0 kết quả, rg rc 1.
3. Miễn theo loại tệp không khớp vì diff có hai tệp Python.
4. Chốt **not_required** cho nội dung review đặc tả. Đường thực thi thay đổi là nhanh ở workflow ubuntu-latest. Task Windows gọi may và các hàm sản phẩm dùng chung giữ nguyên AST. Bộ phân loại cổng trả unknown trên cây đã đo. Reviewer mã áp lại M3 trên B..T. Nếu K6 vẫn nhận unknown, cổng còn cần dòng của chủ kho neo H. CI Windows và nghĩa vụ M9 là các phép đo riêng.

## BẢNG ĐO

Môi trường Ubuntu 24.04.5 LTS, Python 3.13.18, Git 2.43.0, 4 CPU. Đo ngày 26-12-2026 UTC. "Cây r2" dưới đây là cây thử trong bản sao rời, sinh từ patch. B thực tế lúc cấp lease và T thực tế là hai mốc khác.

| Hạng mục | Lệnh | Kết quả |
|---|---|---|
| Hash, commit và nguồn | `sha256sum` cho r2, r1, wp1939 r4 và patch. `git -C cay-kho rev-parse HEAD HEAD^{tree}`. | Băm r2 và HEAD/tree khớp đầu verdict. Băm patch 07913b6b2e9638d463b389f64f4f90ce977965c93540d2e8d64b27fc84a1a6e6, hash r1 và wp1939 r4 đều khớp đặc tả. [Log](review-evidence/meta.log) |
| Dựng bản sao và kích thước | `git clone --shared cay-kho review-r2`, checkout detached ở 93ada135f6b702c21e6f30efd1395b044def4b2a, `git apply --check --index`, `git apply --index`, `git diff --cached --numstat`, `git diff --cached --check`, `git ls-files --stage`, `git write-tree`. | Apply và diff check rc 0. ADR +4/-1, công cụ +31/-7, test +296/-17, tổng +331/-25 trên ba tệp, dưới ADR-0053 là 6 tệp/+450. B và cây r2 khớp cả ba mode 100644 và sáu blob đặc tả. Cây r2 là 6f0cca8bb901ff3efddc4f0bf95b7bec26e59422. [Log B và so B trôi](review-evidence/probe-drift.log) |
| y01–y07, H4 và lỗi ở B | `python3 -B review-evidence/matrix.py cases` gọi `python3 -B ops/don_rac_test.py --mot-ca <ca>`. Lượt B dùng DON_RAC_MA chỉ sang mã nền với lease_publish.py cạnh đó. | r2 cả 8 rc 0. B theo thứ tự y01–y07, H4 là 3 [tron kho], 0, 3 [tron kho], 3 [tron kho], 3 [ca lenh], 3 [tron kho], 3 [tron kho], 0. Lượt thêm của B với ngày committer thiếu và trần 100 tái hiện ValueError, vắng biên nhận. [Ma trận](review-evidence/cases.jsonl) · [B thiếu ngày](review-evidence/base-bad-date.log) |
| Các ca và đột biến A2 | `matrix.py cases` và `matrix.py mutants` chạy song song. `summary.py` kiểm log. | 75/75 không đặt ngày, 75/75 đặt GIT_COMMITTER_DATE, 149/149 đột biến chính được harness xếp GIET, gồm 64 tuoi_* và tran_co_dinh_mot. Hai tự kiểm ra TIN_DUNG_GIA và SONG_SOT đúng kỳ vọng. Đã chạy theo từng ca/mảnh, chưa chạy lại entry point tổng tuần tự. Phân hạng có giới hạn F17. [Tổng hợp](review-evidence/summary.log) · [Đột biến](review-evidence/mutants.jsonl) |
| ADR, doctrine và Ruff | Trong review-r2, `python3 -B .claude/dev/packet_loop.py adr-song --root .`, `doctrine-scan --root .`, `python3 -B -m ruff --version`, `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py`. | Cả ba cổng rc 0. 70 ADR/70 dòng, doctrine 20 tệp/0 vi phạm. Ruff 0.17.8 đúng pin trong ci.yml và ci-dot-bien-du.yml. Lint thực trả All checks passed. |
| Selftest | `python3 -B scripts/tl.py --selftest` song song ở 93ada135… và cây r2. So tập ID dòng [FAIL]. | Cả hai rc 1, 1778/1794, cùng đúng 16 ID đỏ, diff tập ID rc 0. Vế A2 trên checkout Executor vẫn chưa đo. Selftest sinh tệp ignored trong hai bản sao thử. [Nền](review-evidence/selftest-review-base.log) · [Cây r2](review-evidence/selftest-review-r2.log) |
| Lịch sử Git, lớp và trần | `python3 -B review-evidence/meta.py`, các lệnh kiem-verdict lịch sử, kiểm OID khai đầu spec. | B thử là tổ tiên trên origin/master lưu cục bộ, repo không shallow. Hai OID trần có đối tượng trong clone. Các bản ghi wp1929, wp1939 và wp1944 lượt 1 hợp lệ. Năm hàng wp1929/wp1939/wp1944 lần lượt là 4/5/2, 4/4/2, 3/2/2, 2/2/2, 2/2/2 theo thứ tự trong spec. Ba P2 còn mở của wp1939 lượt 3 khớp hồ sơ. [Log](review-evidence/meta.log) |
| Nhánh và lease từ ảnh ref lưu | `meta.py` so for-each-ref, rev-list và batch ở mốc 11:31Z 26-12-2026; `python3 -B review-evidence/lease_snapshot.py` dựng máy chủ cục bộ từ ảnh ref, chạy ai-dang-giu trên từng tệp. | Snapshot có 536 remote-tracking refs kể cả HEAD và master, 534 nhánh ứng viên / 526 SHA, 138 mới, 396 cũ, 0 ngày hỏng, hai cách đọc khớp 526/526. Cả ba lượt ai-dang-giu rc 0 và NGƯỜI_GIỮ 0 lúc 11:49Z trên snapshot lưu. [Ref](review-evidence/meta.log) · [Lease](review-evidence/lease_snapshot.log) |
| GitHub và T | Đọc hồ sơ trong clone và chạy workflow offline trên fixture. | **KHÔNG ĐO ĐƯỢC**: lượt quét thật cho 485→359 se_lam và trạng thái/mã của 396 nhánh còn lại, phép quét live 11:10Z, plan revision 2 của Mission #1506 chỉ gồm DON-RAC-A/B/C, mục sổ khac trên Issue #1939 cho đường tách, Issue #1944, nguyên nhân/thời lượng gián đoạn 279 giây của phiên trước. B/T cấp lease, CI và full_mutant_audit trên T, connector, human_audited và attempt lịch thật chưa có bằng chứng trong snapshot này. |

## KẾT LUẬN VÀ ĐIỂM DỪNG

Ba finding lượt 1 đã đóng. Lượt này có 0 P0, 0 P1, 0 P2 và 1 P3 mở. Theo điều kiện severity trong PROTOCOL §8 và ADR-0060 M1, P3 cần bằng chứng đóng hoặc miễn hợp lệ neo SHA. Hồ sơ offline này chưa có điều kiện ấy nên verdict là **changes_requested**. Việc xét lại theo ADR-0069 Q4 thực hiện trên sổ neo lượt. Mã đóng băng đã được đối chiếu trên ba blob và cây thử. Kiểm cuối HEAD/tree và trạng thái tracked/untracked/ignored của cay-kho giữ nguyên theo snapshot cục bộ, giới hạn phép so là trạng thái ở hai mốc.

Bản ghi lớp ở [dac_ta-2.json](dac_ta-2.json). Lệnh kiểm `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp1944/review/verdict_lop/dac_ta-1.json` trả rc 0, `kiem-verdict HỢP LỆ: wp1944 dac_ta-2 ket_luan=changes_requested`.
