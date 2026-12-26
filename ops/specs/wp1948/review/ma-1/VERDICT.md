verdict: approve
reviewed_sha: 5a15c15b0f346983d03da709449f742426e4469a
base_sha: dfe55b83c7556d3698198184fbec92e4e54749e1
spec_sha256: 4b108356f0df4a4fd7f0ed4b91fcf4cdb0c3257b858a7e7e1699600168b59ada
reviewed_tree: c3e0fadaeaa13dd99449ce974e0f6772b9e12aed
reviewer: Codex (OpenAI, GPT-6), API, shell cục bộ, offline

`HEAD` là T, cha duy nhất là B. Băm bản vá khớp `489ac1e12115b16297aee4da328720c42a82a17140564578555179edf20518ae`. Khối lệnh A1 khớp đặc tả. A1 in `A1 DAT c3e0fadaeaa13dd99449ce974e0f6772b9e12aed`. Exact `B..T` có ba tệp trong write set, thêm 347 dòng và bỏ 25 dòng. Bản sao rời giữ đúng T trong suốt phép đo.

## FINDING

Lượt mã có 0 P0, 0 P1, 0 P2 và 0 P3 mới. Trên exact B..T, chốt D6 giữ nhánh mới hoặc thiếu ngày trước mọi thao tác trên ref; hai đợt theo packet đi qua các chốt D3–D5. A1 xác nhận T đúng cây B cộng bản vá.

F22 của review đặc tả đã được đối chiếu trực tiếp cho B/T của lượt này. Cả ba đường dẫn là blob mode `100644` tại cả hai đầu.

| Tệp | Blob B | Blob T |
|---|---|---|
| `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` | `de3fb16e64fdd288ef9faa79e26f7ae082d5627c` | `ff98d71d796cc38055e95bbb673d7d20eddf47ef` |
| `ops/don_rac.py` | `d33606731bb91fcec93b75ae3a55c96edc055c96` | `c0f3a3952c790909ae5fadfff800106139cf9e22` |
| `ops/don_rac_test.py` | `967d90888dfeb2b25578809bf69a34a589447255` | `0a61eeceb4f87e0ffcba16b5e59b0044034b761e` |

## BẢNG LỚP

| Lớp | Finding và nguồn | Trạng thái trên T | Mức cao nhất còn mở | Bằng chứng và phạm vi |
|---|---|---|---|---|
| `nghiem-thu-a1-khong-kiem-mode-nen` | F22, lượt đặc tả | Đã xác minh điều kiện nền của lượt này | — | Đo đủ mode, loại và blob của cả ba tệp ở B/T bằng `git ls-tree`. F22 của quy trình A1 tổng quát vẫn có nguồn tại verdict đặc tả. |

Số lớp mở và finding mới của lượt mã là 0. Đây là lượt mã đầu tiên, nên `doi_chieu` của bản ghi JSON rỗng.

## BẢNG SĂN

| Đường rà | Kết quả |
|---|---|
| G1/G2, nhánh dưới 7 ngày lọt tới tạo tag hoặc xoá | D6(a) nêu ngày committer của tip so với `luc_utc`, gồm nhánh tương lai, nhánh đã gộp và đường theo packet. `lenh_nhanh` tính mốc bằng UTC của biên nhận trừ đúng 7 ngày. Chốt `t > moc` cùng nhánh thiếu ngày đứng trước xét gộp, tạo tag, xoá và xét trần. `y01` kiểm mốc ±1 giây, ngày tương lai và nhánh mới đã gộp ở bốn chế độ bằng toàn bộ biên nhận và ref máy chủ giả cục bộ. [ADR-0070 D6](cay-kho/docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md#quyết-định) · [Vị trí chốt](cay-kho/ops/don_rac.py#L376) |
| G3, nguồn ngày có thể lệch SHA hoặc nhận ngày sai | `ngay_theo_sha` bỏ trùng SHA, dùng một lô `cat-file` với replace tắt, kiểm OID và kiểu đối tượng ở header mỗi mục. Ngày lấy từ đúng một dòng `committer` ở phần header raw, theo nguyên khuôn đặc tả. `y03` đo 19 dạng sai khuôn cả trước và sau khi ghi commit-graph, `y04` đo ref đổi và replace ref. `y06` đo nhánh mặc định tên `main` và `master` là nhánh thường. [Bộ đọc](cay-kho/ops/don_rac.py#L315) |
| G3, lỗi cả lô | `y05` xác nhận rc 3, vắng biên nhận và ref nguyên vẹn khi Git trả rc khác 0 hoặc báo OID vắng. So tĩnh các nhánh sai OID, sai kiểu và thiếu header. Cách đo tiếp nếu cần dựng dữ liệu: giữ header OID/kiểu hợp lệ nhưng cắt payload ở mục cuối, thử cả thiếu byte thân và thiếu LF phân cách; kỳ vọng toàn lô dừng trước ghi ref/biên nhận. Chưa có phép đo về một tiến trình Git rc 0 trả khung như vậy. Bộ đọc hiện tin vào kích thước và byte phân cách của `cat-file` sau khi chấp nhận header. |
| G4, trần đếm cả nhánh được bảo vệ hoặc làm sai thứ tự | Ngày hợp lệ đều lớn hơn 0, do đó nhánh thiếu ngày đứng đầu khi có trần, rồi xếp ngày và tên; không trần thì xếp theo tên. Chốt tuổi `continue` trước bộ đếm; chỉ đường thử xoá thật mới tăng bộ đếm. `y01`, `y07` và `h4` đo trần 1 và 2, tie theo tên, trần còn chỗ và trần đã đầy. |
| Phạm vi `--packet`, D3/D4 và D5 | Hai đợt dùng danh sách từ lease của packet, loại nhánh `ops/` và nhánh chứa tệp lease ở đợt 1. Cả hai bỏ qua batch ngày và chốt tuổi; parser từ chối ghép `--toi-da`. `y02` đo cả khô và thật cho mỗi đợt; `n06` và `d51` kiểm nhánh phải giữ ở đợt 1. Đường xoá cuối đi qua `xet_xoa` và CAS trên SHA đã dùng để xét tuổi. [D5 và CAS](cay-kho/ops/don_rac.py#L337) |
| Ranh giới ảnh chụp ref H1 | `y04` đổi ref gương sau khi `TienDo` cất SHA; tuổi vẫn theo SHA đã cất. Nếu cần đo tiếp khoảng giữa đối chiếu H1 và lần đọc nhánh của `TienDo`, dựng một lần đổi ref ở khoảng đó rồi kiểm riêng tag và CAS của nhánh thật. Đây là khoảng đã nêu trong đặc tả ở B. Chưa đo lần đổi ở khoảng này trong lượt mã. |
| G5, phân hạng và đối chứng | Đối chứng dùng ca của T chạy mã B. Sáu ca hành vi lịch cho tín hiệu đúng lớp, `y02` đạt trên cả hai SHA. Đường cần dữ liệu mới nếu cần canh thêm: làm lượt con lỗi vì nguyên nhân ngoài phép đo sau khi `y05` in dấu đã tới batch, rồi đối chiếu phân hạng lỗi vô can với tín hiệu chốt thật. Dấu hiện có xác nhận đã đi tới lần gọi batch; phép đo mới này chưa chạy. |

## BẢNG ĐO

Môi trường đo là Ubuntu 24.04.5 LTS x86_64, Git 2.43.0, Python 3.13.18, 4 CPU. Bộ kiểm chạy trên checkout rời T. Máy chủ Git của ca thử là kho bare cục bộ, `gh` là fixture của bộ kiểm. A1 dùng thư mục tạm mặc định của hệ thống do lệnh xoá môi trường; bản sao đó đã được chuyển vào `review-scratch/a1`.

| Phép đo | Kết quả |
|---|---|
| `bash a1.sh <cay-kho tuyệt đối> <B> <T> <noi-dung.patch tuyệt đối>` | rc 0, dòng dương `A1 DAT c3e0fadaeaa13dd99449ce974e0f6772b9e12aed`. [Log](review-evidence/a1.log) |
| `git ls-tree B/T`; `git diff --check B T` | 3/3 thuộc tính mode, loại, blob khớp ở từng đầu. Diff check rc 0, stdout rỗng. |
| `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` | Ruff 0.17.8 đúng pin CI, rc 0, `All checks passed!`. [Log](review-evidence/ruff.log) |
| `python3 -B .claude/dev/packet_loop.py adr-song --root .` | rc 0, khớp 70/70 ADR, với ngoại lệ trạng thái 0016 do cổng in. [Log](review-evidence/adr-song.log) |
| `python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` | rc 0, 20 tệp, 0 chỗ chép doctrine. [Log](review-evidence/doctrine-scan.log) |
| `python3 -B ops/don_rac_test.py --mot-ca <ca>` | 14/14 rc 0 gồm y01–y07, h4, n04, n05, n05b, n06, d51 và n07b. Ca nhánh mới đã gộp nằm trong y01; h4 xác nhận nhánh cũ đã gộp được xoá theo trần. [Log](review-evidence/cases.log) |
| Đối chứng B với `DON_RAC_MA` và bộ kiểm T | y02 rc 0; y01, y03, y04, y06, y07 rc 3 với `[tron kho]`; y05 rc 3 với `[ca lenh]`. [Log](review-evidence/cases-B.log) |
| Nhóm ca D5/CAS chạy riêng | 7/7 rc 0 gồm n07, n07c, d53, d54b, h9, h9b và k01. [Log](review-evidence/cases-D5.log) |
| Đột biến `tuoi_*` và `tran_co_dinh_mot` qua `chay_dot_bien` | 63/63 `GIET`, rc 0, chia trên 3 tiến trình. [Log](review-evidence/mutations.log) |
| 84 đột biến chính còn lại và 7 tự kiểm qua `chay_dot_bien` | 84/84 `GIET` và 7/7 đúng hạng, rc 0, chia trên 3 tiến trình. Cộng hai lượt chạy song song là 147/147 và 7/7. [Log](review-evidence/mutations-complement.log) |
| `python3 -B ops/don_rac_test.py` | rc 0, `CA: 75/75 dat`, `DOT BIEN: 147/147 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (7 dot bien)`, `TONG: DAT`. [Log](review-evidence/full.log) |

Phần nghiệm thu của Executor và tầng sau review gồm `tl.py --selftest` trên checkout Executor, CI, M9 `full_mutant_audit`, connector và human audit. Các phép đo đó nằm ngoài kết quả lượt offline này.

## CHỐT WINDOWS

1. **M3(1)** Không khớp. Exact `B..T` là diff thi công, chạm mã và bộ kiểm trong `ops/`.
2. **M3(2)** Không khớp. Ba đường dẫn nằm ngoài nhóm bắt buộc, dòng mã thêm/sửa có 0 hit theo bảy chuỗi quy định và đặc tả khai `windows: unknown`.
3. **M3(3)** Không khớp. Hai tệp Python trong `ops/` ở ngoài các nhóm miễn.
4. **M3(4)** Bộ phân loại trên exact `B..T` trả `unknown`; reviewer chốt **`not_required`**. Workflow Ubuntu gọi `nhanh` cho lịch, task Windows gọi `may`. So AST mã sản phẩm giữa B/T chỉ thấy thêm `ngay_theo_sha` và sửa `lenh_nhanh`. K6 áp cách xử lý của cổng cho `unknown`; kiểm tra Windows CI và M9 là các nghĩa vụ riêng. [Kết quả máy](review-evidence/windows.log) · [Workflow Ubuntu](cay-kho/.github/workflows/ops-don-rac-lich.yml) · [Task Windows](cay-kho/ops/don_rac_lich_windows.ps1)
