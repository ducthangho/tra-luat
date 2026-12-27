verdict: approve
reviewed_sha: 2a66334008704cb20908bf7c4ddd0437be1f2f15
spec_sha256: cade521b75a69e557e2411f7e5c2a20619d25de7ed0b7e608b7e574cda74a195

Đã xác minh HEAD và SHA-256 trước khi review.

## Kết luận tạm trước bộ đầy đủ

Tạm kết luận `approve` ở review đặc tả, với các điểm P3 cần làm rõ. T đúng blob, A1 đạt cây đúng và in đỏ với cây sai, mode sai, T thiếu một hoặc hai tệp. `z01` đạt trên T, đỏ đúng tiền tố A2 trên B, bốn mảnh giết đủ 37 đột biến khai báo. Phản chứng `stale_return` đỏ ngay ở lần hỏi GitHub đầu khi chạy `nhanh --toi-da 100 --ap-dung`. Khối A3 đạt cùng kết quả với B và T, đỏ khi đổi tín hiệu hoặc cho lõi `may` đo ba lần. Ghi kết luận này trước khi khởi chạy bộ đầy đủ.

## Neo và môi trường

- OpenAI Codex, họ GPT, Codex CLI, transport machine theo phiên chạy. Linux, Git 2.43.0. Cây của commit đặc tả là `00178a21c89ae11c0d6b53f04d2b9ae861843570`. Commit gần nhất sửa tệp đặc tả cũng là `2a66334008704cb20908bf7c4ddd0437be1f2f15`.
- SHA-256 bản vá `83d47a0a49fce48a7666501b948b3500adda9bdfa3023b881a8b5d3d2b931e28`. Sandbox dựng B `87c51cf000eb47a82016370c6b9324126e5a42e1`, cây `00178a21c89ae11c0d6b53f04d2b9ae861843570`, và T `4a7c718d7fe2a392f85624c3417be8fdfa0d2795`, cây `5f39243f4dbfd05e01213ce94f1bc12b4574e322`. Đây là commit dựng để đo nội dung đóng băng. B thật khi giao lease và T thật khi thi công **KHÔNG ĐO ĐƯỢC** trong lượt này.
- Chạy từ `.review-wp2003/` trên bản sao rời của `cay-T`, với `TMPDIR="$PWD/tmp"`, `GIT_ALLOW_PROTOCOL=file` và Python `-B`. Git ghi/xoá chỉ chạm các máy chủ bare cục bộ của fixture. API dùng dữ liệu giả. Nhật ký nằm ở `.review-wp2003/logs/`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng reviewer tự đo |
|---|---|---|
| F01 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | Phản chứng `stale_return` giữ bản sao từ fetch đầu rồi dùng nó sau lần khớp ở `nhanh --toi-da 100 --ap-dung`. `probe.py matrix` trả rc 3 và `DO:z01_guong_lech_thi_do_lai:nhanh --ap-dung them lệch 1: gương đem dùng không khớp máy chủ`. Ca bắt giá trị đặt lên `TienDo.g` và đọc nó tại lần hỏi GitHub đầu. `probe.py lease` lặp hậu quả trên remote bare với lease mới giữa hai lệnh Git. B rc 3, 0 API, giữ x. T rc 0, `giu/D5.4`, giữ x. Biến thể rc 0, `da_lam`, xoá x. T nguyên bản qua z01. |
| F02 · `a1-phan-loai-thieu-tep` | **ĐÃ VÁ THẬT** | `bash a1-probe.sh` với B hợp lệ và T bỏ cả hai tệp in `A1 DO: thieu tep hay sai mode`, rc 0 theo hợp đồng. T bỏ một tệp cũng in `A1 DO`. Cây đúng và cây sai mode ra đúng hai nhãn. B thiếu tệp vướng kiểm tiền đề blob, được ghi riêng ở A1. |
| F03 · `mo-ta-trung-che-do-z01` | **ĐÃ VÁ THẬT** | Mã xây một cấu hình `may --ap-dung` và tích 5 × 2, thành 11. So với ba cấu hình chạy tới hết, giao duy nhất là `pr` chạy khô. Đặc tả ghi 11 cấu hình và 10 cấu hình mới. Đếm runtime ở bảng săn. |

## G1–G3 đối chiếu với mã T

| Mục | Đối chiếu từng điều |
|---|---|
| G1 | Tại `ops/don_rac.py:136–157`, mỗi phép đo lần lượt gọi fetch heads/tags với prune và force, `ls-remote --heads`, rồi đọc trực tiếp `refs/heads` của gương. Mỗi vòng dựng hai tập (tên, SHA) mới. `nhanh` và `pr` đều qua `TienDo` trước các nhánh xử lý theo cờ. Chỉ `a.lenh` quyết định số vòng. Khớp trả ngay chính `g`, lệch quay lại fetch, không có lệnh chờ. Hết ba phép đo thì `Dung(3)` dựng thiếu/thừa từ phép đo cuối, cắt mỗi bên ở năm mục theo đúng mẫu B. `main` xử lý ngoại lệ trước khối xuất biên nhận. |
| G2 | B dừng khi hai tập khác nhau, T chỉ trả gương khi hai tập bằng nhau. Nhánh thừa, thiếu và cùng tên khác SHA đều làm lệch. Ba lệnh Git của phép đo đều đi qua `git_ra`; Git trả khác 0 thì `Dung(3)`, vòng không bắt hay thử lại lỗi. `TienDo` gọi `gh` sau khi `dung_guong` trả về. Ca lệch hỗn hợp và các lỗi Git đầu/lặp kiểm thứ tự này. Tags đi theo fetch nhưng không nằm trong tập so ở G2, đúng giới hạn ngoài phạm vi. |
| G3 | Vòng của `may` dài một, thông điệp lệch giữ nguyên mẫu của B. Tiền tố và định dạng lỗi do `git_ra` tạo không chèn cụm tín hiệu. Stderr hay đối số Git chứa sẵn cụm ấy vẫn làm bộ bọc thử lại theo đúng ngoại lệ đã nêu. `boc.py:75` lặp tối đa ba lần khi thấy cụm `gương lệch`. Phép A3 cho kết quả giống hệt B/T. Đối chứng độc lập qua đường thật của bộ bọc cho thấy fallback GET có thể thành công hoặc dừng với lỗi REST, cả hai giống B/T. |

Bản vá sản xuất chỉ thay `dung_guong`. Sau khi đo khớp, các đường giữ/xoá nhánh, tạo tag, đóng PR, chọn/sao lưu/gỡ thư mục và thông điệp biên nhận dùng cùng mã với B. Ca làm thật với lease mới kiểm đúng phần có thể làm thay đổi kết quả xoá nếu phép đo dùng sai gương. Với PR, các ca cũ trên B và T kiểm cả kết quả lịch (SHA khớp và fork), phạm vi packet và bằng chứng land.

## BẢNG LỚP

| class_slug | Finding và mức cao nhất còn mở | Nguồn, phạm vi quét và cách kiểm đóng |
|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 đóng. F04 mở · P3 | Lượt 1 và r2. Quét gương tiêu thụ tại G, vết lệnh, lỗi, nhánh/tag, PR, biên nhận và 37 đột biến. `stale_return` đỏ, T xanh. F04 kiểm thiếu quan sát một kênh xuất biên nhận. Bổ sung thu stdout trong chốt không biên nhận, rồi chạy lại phản chứng. |
| `a1-phan-loai-thieu-tep` | F02 đóng | Lượt 1 và r2. Chạy cây đúng, nội dung sai, mode sai, T thiếu một và hai tệp, và B không thoả tiền đề. Tiền đề B sai không thể cho `A1 DAT`. |
| `mo-ta-trung-che-do-z01` | F03 đóng | Lượt 1 và r2. Đếm cấu hình từng pha và giao giữa hai tập. |
| `a3-dem-lan-do-qua-ls-remote` | F05 mở · P3 | R2. Phản chứng ngưỡng số vòng ở hai lớp, tín hiệu lệch và fetch một phần. Đếm cả fetch và ls-remote để đỏ trước khi có lần đọc heads thứ tư. |
| `phan-loai-cong-windows-sai` · `phan-biet-loi-git-voi-guong-lech` | Không mở finding | Quét toàn diff theo M3, và đối chiếu B/T ở lỗi Git thường, lỗi có tín hiệu, lỗi API, hai kết quả REST, trực tiếp và qua bộ bọc. |
| `pham-vi-tham-quyen-xoa` · `phan-loai-loi-va-trang-thai-tung-ung-vien` | Không mở finding | Quét D5/D6/D7/D9, hai đường gọi thật, tag, trần, CAS, nhánh có lease mới và PR cả hai phạm vi. |
| `kho-muon-doi-tuong-khong-duoc-giu` · `xoa-tac-dong-dich-lien-ket` · `ban-sao-luu-khong-phuc-hoi-du` · `chay-kho-khong-co-bien-ghi-ro` · `neo-commit-bi-xoa-cung-clone` · `pham-vi-chot-giu-thu-muc` | Không mở finding | Quét điểm truyền gương sang các đường tiêu thụ, so mã sau phép đo với B và chạy ca phục hồi cũ. |

Ba biểu hiện lượt trước đều đóng. Hai biểu hiện P3 của phép đo còn mở ở hai lớp. Theo ADR-0069 Q4, verdict `approve` không cộng lượt xuất hiện cho lớp kế thừa. Trạng thái mục sổ trên Issue **KHÔNG ĐO ĐƯỢC** offline.

## FINDING

### F04 · P3 · `nghiem-thu-khong-phu-tung-chot` · Chốt không biên nhận chỉ đọc tệp

Mục *nghiem_thu* nói mỗi ô thất bại không có biên nhận. Tại `ops/don_rac_test.py:1548–1555`, ca luôn truyền `--bien-nhan` và chỉ đo `bn.exists()`. Biến thể `stdout_receipt` in đối tượng biên nhận JSON lên stdout khi bắt `Dung`, giữ nguyên rc, stderr, vết Git và không tạo tệp. `python3 -B probe.py matrix` cho `stdout_receipt 0 … stdout_lines 159 receipts 159`. T nguyên bản dừng trước khi xuất ở cả hai kênh. Điều kiện có thể viết rõ là “không tạo tệp biên nhận ở đường dẫn chỉ định”, hoặc ca thu stdout và kiểm không có JSON biên nhận khi dừng. Ở mức P3 vì đường lịch chỉ dùng tệp và mã thoát, đều được ca kiểm.

### F05 · P3 · `a3-dem-lan-do-qua-ls-remote` · A3 đếm phép đo chưa tới bước đọc heads

A3 hứa sau ba lần lệch thì không có lần đo thứ tư. `a3.py` chỉ đếm `ls-remote`; theo G1, phép đo bắt đầu từ fetch. Trong `mutants/boc_extra_fetch.py`, thêm một fetch sau lần lệch cuối rồi giữ nguyên ngoại lệ. Khối A3 gốc vẫn in `A3 DAT [(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. Bản đo thêm vết cho thấy ô cuối có bốn fetch, ba `ls-remote`; bộ bọc thật có ba fetch, ba `ls-remote`. A3 có thể đếm cả hai lệnh, hoặc ghi rõ ngưỡng đang đếm số lần đọc heads. Chênh lệch ở phép chứng minh số lần thử, với lỗi vẫn dừng rc 3 trước biên nhận.

## BẢNG SĂN

Các lệnh trong bảng chạy từ `.review-wp2003/`. Mỗi máy chủ, nhánh, PR và biên nhận trong phép phản chứng là dữ liệu cục bộ.

| Hướng | Lệnh | Output thực |
|---|---|---|
| Neo nội dung, sai nội dung, mode và tệp | `bash a1-probe.sh` | `A1 DAT 5f39243f4dbfd05e01213ce94f1bc12b4574e322`; cây sai `A1 DO: T co cay 00178a21c89ae11c0d6b53f04d2b9ae861843570, dung ra 5f39243f4dbfd05e01213ce94f1bc12b4574e322`; mode sai và T thiếu tệp `A1 DO: thieu tep hay sai mode`. Các đối chứng này rc 0 theo hợp đồng dòng. |
| Tín hiệu lần đo, lỗi Git, trần số vòng | `python3 -B cay-T/ops/don_rac_test.py --mot-ca z01_guong_lech_thi_do_lai`, lặp với `DON_RAC_MA="$PWD/../cay-kho/ops/don_rac.py"`; `python3 -B manh.py cay-T <i> 4 z` | T rc 0. B rc 3, `DO:z01_guong_lech_thi_do_lai:nhanh  them lệch 1 hỏng '': rc=3, ('FLR', '')`. Mảnh 0 có 1/1 ca và 9/9 đột biến. Mảnh 1–3 có 0/0 ca và lần lượt 10/10, 9/9, 9/9 đột biến. |
| Số cấu hình, ô thực chạy và phạm vi lỗi | `python3 -B count-cells.py` | `rc 0`, cấu hình `{False: 3, True: 11}`, giao `[('pr', ())]`, tổng 187 ô. Pha đầy đủ có 25/25/19 ô `nhanh/pr/may`. Pha dừng ở G có 66/44/8 ô tương ứng. Ô `may --ap-dung` đặt ngưỡng lệch 3 chỉ có vết `FLR`, rc 3, theo thiết kế một phép đo của `may`. |
| Gương đem dùng, pha hỗn hợp và khả năng giữ ref có lease mới | `python3 -B probe.py matrix`; `python3 -B probe.py lease` | `stale_return` và `mixed` đều đỏ rc 3 do sai gương ở G. B/T/biến thể `stale_return` lần lượt rc 3/0/0, `x_exists True/True/False`, GH 0/2/5. T ghi `giu/D5.4`. |
| Biên nhận nhầm kênh và giá trị CLI ngoài ma trận | `python3 -B probe.py matrix` | `stdout_receipt 0 … stdout_lines 159 receipts 159` và `cap_one 0 … stdout_lines 0 receipts 0`. |
| `may` trực tiếp và qua bọc, đếm vòng và tín hiệu | `python3 -B a3.py ../boc.py <ma B hoặc T>`; lặp trên `mutants/may_three.py` và `mutants/no_signal.py`; `python3 -B a3-trace.py mutants/boc_extra_fetch.py cay-T/ops/don_rac.py` | B/T đều `A3 DAT [(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. `may_three` đỏ với ô cuối `(0, True, 4)`. `no_signal` đỏ ở cả ba ô có lệch, `(3, False, 1)`. Biến thể fetch thêm vẫn `A3 DAT`; vết ô cuối thêm một `fetch` sau ba cặp fetch/ls-remote. |
| Biên lỗi Git và fallback của bọc | `python3 -B probe.py may` | B/T khớp cả chạy khô và `--ap-dung` (12 kịch bản mỗi chế độ), từng tuple `(rc, biên nhận, fetch, ls-remote, gh, REST)`. Lệch trực tiếp `(3, False, 1, 1, 0, 0)`; qua bọc `(3, False, 3, 3, 0, 0)`. Git hỏng thường qua bọc `(3, False, 1, 0, 0, 0)`; stderr Git chứa cụm dò `(3, False, 3, 0, 0, 0)`. Lỗi gh trực tiếp `(3, False, 1, 1, 1, 0)`; bọc và REST thành công `(0, True, 1, 1, 2, 2)`; bọc và REST hỏng `(3, False, 1, 1, 1, 1)`. |
| CAS, phạm vi PR và phục hồi | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ca>` trên B/T với `h9_cas_va_loi_khac`, `p10_dong_pr_cu_cua_packet`, `p11_lich_dong_pr_da_gop_va_fork`, `m14_sao_luu_phuc_hoi_du`, `h4_toi_da_cu_nhat_truoc` | 10 lần rc 0. |
| Lịch dọn, điều kiện đỏ sau land | `python3 -B a4.py` | `ok rc=0 ['nhanh', 'pr'] ['nhanh.json', 'pr.json'] A4=DAT`; `nhanh rc=3 ['nhanh'] [] A4=DO`; `pr rc=3 ['nhanh', 'pr'] ['nhanh.json'] A4=DO`; `pr-thieu rc=0 ['nhanh', 'pr'] ['nhanh.json'] A4=DO`. |
| Trần xoá, tag và thay đổi riêng của tag sau fetch | `python3 -B scope.py` | B/T cùng rc 0, tạo ba tag, giữ a/b theo D5.3 và xoá c dưới trần 1. Đối chứng chỉ gỡ tag sau fetch cho B/T cùng `tag drift 0 ('da_lam', None) x_exists False tag_exists False`. |
| Cổng K6/K7 | `python3 -B gates.py` | Fixture thiếu chốt hoặc chốt lệch H: rc 12 tại K6. Chốt chính chủ đúng H: rc 0. Thêm từ khoá `encoding=` với cùng kiểu chốt: rc 12, đòi bằng chứng Windows. Thiếu audit: rc 12 tại K7. |
| Phân loại Windows và M9 | `python3 -B probe.py windows` | `B/T unknown hits [] M9 True`; đối chứng YAML khai rõ `required` cho `spec windows: required required`. |

## BẢNG ĐO

| Mục | Kết quả |
|---|---|
| A1 · Nội dung | Đạt trên B/T dựng cục bộ. Khối Bash trong đặc tả khớp từng byte với `a1-03b.sh` sau khi thay bốn chỗ điền bằng `"$@"`. Để `mktemp` vẫn nằm trong sandbox qua `env -i`, dùng shim PATH gọi `/usr/bin/mktemp -p "$TMPDIR"` với đường dẫn đã cố định. Kết quả đúng cây T và đỏ cho sai cây, sai mode, T thiếu một hoặc hai tệp. Hai blob B `c0f3a3952c790909ae5fadfff800106139cf9e22` / `0a61eeceb4f87e0ffcba16b5e59b0044034b761e`; T `d9227af2f4515cf577c3d3460a8b0667c038b1ca` / `e0e25ac3ef57a0284c11c2f64bf4a59273cf25aa`; bốn mode `100644`. B thiếu cả hai dừng với `fatal: path … does not exist`, rc 128 ở kiểm blob B. Đó là đầu vào B không hợp lệ, theo mục đóng băng phải xét revision mới. |
| A2 · Ca mới và đối chứng | T rc 0, B rc 3, đúng tiền tố hai dấu cách và không có `HONG:`. Tổng 1/1 ca riêng và 37/37 đột biến mới bị giết đúng lý do. |
| A2 · Bộ đầy đủ | Đạt trên bản sao T. `python3 -B manh.py cay-T <i> 4` chạy bốn mảnh song song, tất cả rc 0, không có `HONG`. Theo thứ tự ca/đột biến chính/tự kiểm, mảnh 0–2 mỗi mảnh đạt 19/19 · 46/46 · 2/2, mảnh 3 đạt 19/19 · 46/46 · 1/1. Tổng **76/76 ca, 184/184 đột biến chính, 7/7 tự kiểm phân hạng**. |
| A2 · Lint và hậu kiểm | Ruff ghim `0.17.8`, `All checks passed!`, rc 0 với `--no-cache --select F` trên hai tệp. `git diff --check B T` rc 0. `scripts/tl.py --selftest` bỏ theo yêu cầu. PR CI, `full_mutant_audit` trên đúng head PR, connector và audit người **KHÔNG ĐO ĐƯỢC** offline. M9 yêu cầu audit đủ vì diff chạm `ops/*.py`. |
| A3 · Bộ bọc | Khối nguyên văn in `A3 DAT` với B và T. Hai phản chứng đổi tín hiệu hoặc cho lõi `may` đo ba lần in `A3 DO`, rc 0 theo hợp đồng. Phạm vi bộ đếm được ghi ở F05. |
| A4 · Sau land | **KHÔNG ĐO ĐƯỢC** lượt lịch thật. Workflow Ubuntu checkout `github.sha`, hai lệnh chung bước `set -euo pipefail`, artifact tải `out/` với `if: always()`. Chạy đúng thân bước bằng các lệnh con giả lập cho kết quả trong bảng săn, gồm rc 0 thiếu biên nhận vẫn đỏ. A4 là hậu kiểm, không chặn merge. |
| Kích thước | `git diff --numstat B T`: `13 12 ops/don_rac.py`, `129 1 ops/don_rac_test.py`. Hai tệp, 142 dòng thêm, dưới trần 6/450 của ADR-0053. OID khai trong đặc tả là mốc first-parent cục bộ của ADR. |
| `pham_vi_e` | Diff giữ điểm gọi lịch trên Ubuntu và dọn hậu merge theo `land-packets`. Chốt giữ/xoá theo D5 và CAS giữ SHA, D6 giới hạn tuổi lịch, D7 phân biệt lịch với packet. D9 miễn E4 cho xoá theo D5 và tạo tag theo D4. Lịch đã có phạm vi tạo tag rộng hơn D4 kể từ DON-RAC-C, với 613 tag dự kiến và quyết định bật làm thật Q1 trong `wp1793-r2.md` tại `663f9fd5538d9cbbf3831c0233b3cc27e567f869`, merge `01c8fdab071802e04f86d05b03970ca6ace7c759`. R2 giữ phạm vi đích và quyền, yêu cầu một phép đo khớp trước khi dùng gương. |
| Thẩm quyền | ADR-0067 QĐ2 cho tự đóng băng theo Mission đã duyệt hướng khi đủ điều kiện; tình trạng plan #1506 và phạm vi WP hiện tại **KHÔNG ĐO ĐƯỢC** offline. Cổng lease hiện có `NGUOI_CO_THAM_QUYEN = ("ducthangho",)` và kiểm actor nếu có. Audit người khi dùng đường K4 phải neo đúng H. K6 nhánh `unknown` đòi dòng đúng H của chủ kho theo mã. Duyệt merge M7 neo H và bao trùm dọn hậu merge; hàng uỷ quyền tự merge chưa qua mốc chuyển tiếp trong luật này. Miễn cổng đọc đúng chủ kho, cổng, neo và lý do theo ADR-0060. Không có thay đổi cổng hay tập thẩm quyền trong patch. |

## CHỐT WINDOWS

**`windows: not_required`** theo ADR-0060 M3 bước 4, trên diff mã B..T đã đóng băng.

1. Bước 1 không áp: `ops/don_rac.py` và `ops/don_rac_test.py` nằm ngoài làn lưu trữ M8.
2. Bước 2 không áp: hai đường dẫn nằm ngoài nhóm bắt buộc; không dòng thêm/sửa nào chứa từ khoá M3; đặc tả khai `unknown`.
3. Bước 3 không áp: hai tệp Python là mã.
4. Máy phân loại trả `unknown`. Chốt `not_required` vì vòng mới dành cho `nhanh` và `pr` dùng ở lịch Ubuntu và lời gọi hậu merge, lặp đúng ba thao tác Git có sẵn. Đường `may` bộ bọc Windows gọi vẫn dùng một phép đo trong lõi, giữ tín hiệu và ranh giới lỗi. Kết quả B/T đối chứng bằng nhau khi chạy cùng bộ bọc.

K6 vẫn sử dụng kết quả máy `unknown` và đòi `windows: <H> not_required` từ chủ kho neo đúng H. Máy Windows và chứng cứ K6 thật của H **KHÔNG ĐO ĐƯỢC** offline.

## GHI NHẬN

- Biến thể `cap_one` chỉ làm hỏng `nhanh --toi-da 1`. `z01` rc 0 vì ma trận dùng `--toi-da 100`. Mã T thực quyết định số vòng bằng tên lệnh. H4 đời trước vẫn đạt khi chạy riêng cả B/T với trần 1.
- Với `may`, các kịch bản đặt ngưỡng lệch 2 hoặc 3 tiêm lệch ở phép đo đầu rồi xác nhận lệnh dừng. Chúng hữu ích khi đối chứng mã cố gọi thêm, còn số lần lệch thực trên đúng B/T ở các ô ấy là một.
- Giới hạn có sẵn của B: G2 so heads, không đối chiếu tags riêng trên máy chủ. Sau khi gương khớp, CAS của lệnh xoá chỉ bảo vệ SHA nhánh đích. API đóng PR theo số PR, đường lịch so SHA trước khi đóng, đường packet dùng phạm vi và chứng minh land. T giữ các giới hạn ấy. Đối chứng tag ở `scope.py` gỡ tag sau fetch, cho thấy cùng hành vi ở B/T.
- Object hoặc giao thức Git hỏng sâu **KHÔNG ĐO ĐƯỢC** ở lượt này. Để đo cần một remote cục bộ trả lỗi đọc/truyền object trong lần fetch sau một lần lệch. Ma trận hiện dùng rc 128 giả hợp lệ cho fetch, ls-remote và đọc ref, đồng thời xác nhận dừng, vết API và biên nhận.
- Tần suất ba lần lệch ở môi trường sản xuất và lượt lịch thực đầu tiên sau land **KHÔNG ĐO ĐƯỢC** offline.

## Kết luận

Đạt nội dung đóng băng của r2, với 0 P0, P1, P2 mở. F01, F02 và F03 đều đã vá thật. Hai finding P3 F04 và F05 mô tả giới hạn của phép đo. Theo M1, chúng cần được đóng có bằng chứng hoặc được chủ kho miễn đúng SHA trước merge. Hai cây đầu vào giữ nguyên HEAD và sạch.

`kiem-verdict --truoc` trả rc 0 và in `kiem-verdict HỢP LỆ: wp2003 dac_ta-2 ket_luan=approve`. Bản giao `ket-qua.json` là bản sao nguyên byte của `dac_ta-2.json`.

KET_LUAN: approve
