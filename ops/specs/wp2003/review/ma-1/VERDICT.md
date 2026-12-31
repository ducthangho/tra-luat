verdict: approve
reviewed_sha: d32c7f8fcffa9331bf4e3f74b35223f7fc009fea
base_sha: 5ffa0ac99a422550e68fe8f741a25913b918bb5d
spec_sha256: cade521b75a69e557e2411f7e5c2a20619d25de7ed0b7e608b7e574cda74a195
patch_sha256: 83d47a0a49fce48a7666501b948b3500adda9bdfa3023b881a8b5d3d2b931e28
reviewed_tree: 8ecbd2c9c8ae8c08da2ef0147b57f7b12251e23c

# wp2003 r2 g1 · Review mã offline ma/1

## Neo và môi trường

- OpenAI Codex, GPT‑6, phiên Codex với shell sandbox, transport machine. Linux x86_64, 4 CPU, Git 2.43.0, Python 3.13.18.
- HEAD của `cay-kho/` là T, ở trạng thái detached. T có đúng một cha là B. Hai SHA‑256 khớp với chỉ dẫn. A1 dựng cây từ bản vá và in `A1 DAT 8ecbd2c9c8ae8c08da2ef0147b57f7b12251e23c`. Exact diff chỉ gồm `ops/don_rac.py` (+13/−12) và `ops/don_rac_test.py` (+129/−1). Hai blob T lần lượt là `d9227af2f4515cf577c3d3460a8b0667c038b1ca` và `e0e25ac3ef57a0284c11c2f64bf4a59273cf25aa`, đúng bảng đặc tả. A1 cũng kiểm hai blob B và mode `100644` của cả bốn mục.
- Bản sao rời ở `review-tmp/checkout`; tệp tạm ở `review-tmp/tmp`. Do A1 xóa môi trường qua `env -i`, shim `mktemp` qua PATH đặt thư mục tạm của A1 tại đúng vị trí này. API trong ca kiểm là giả lập. Mọi remote của phép thử là kho Git cục bộ.

## Đối chiếu mã

| Đường | Kết quả quét exact B..T |
|---|---|
| Dựng và tiêu thụ gương | `ops/don_rac.py:136–157` giữ khởi tạo gương ở ngoài vòng. Mỗi vòng fetch heads/tags với `--prune --force`, đọc heads máy chủ rồi đọc heads gương. Hai tập (tên, SHA) được dựng mới. Bất kỳ phần tử thiếu, thừa hoặc SHA khác đều buộc fetch lại. Khi khớp, trả đúng đường dẫn vừa đo vào `TienDo.g`. `TienDo` bắt đầu hỏi API sau khi phép đo thành công (`163–178`). |
| Lỗi | `git_ra` ném `Dung(3)` khi một lệnh Git trả lỗi. Vòng không bắt ngoại lệ. Khi cả ba phép đo lệch, thông điệp lấy hai hiệu tập ở lần cuối, sắp xếp và cắt mỗi bên ở năm. `main` bắt `Dung` trước khối ghi biên nhận ra tệp hoặc stdout (`843–861`). |
| Lịch và `--ap-dung` | `nhanh` luôn dựng `TienDo` trước khi xét điều kiện tuổi, trần, tag và D5. Gắn tag dùng SHA vừa đọc từ gương, kiểm lại tag trên remote. Xoá gửi SHA đã đo qua `--force-with-lease`. `pr` toàn kho kiểm kho nguồn, `head.sha` khớp gương và commit đã nằm trong nhánh mặc định trước khi đóng; API đóng theo số PR. Workflow Ubuntu gọi hai lệnh tuần tự với một gương của runner và `set -euo pipefail`. |
| `--packet` | `nhanh` đợt 1 và đợt 2 đi qua cùng chốt gương trước khi lập danh sách nhánh từ lease. `pr --packet` qua cùng chốt, kiểm PR đã merge trên first-parent nhánh mặc định và cùng phạm vi packet; giữ điều kiện B là lọc theo kho và tên nhánh. Cờ chạy thật chỉ tác động sau chốt. |
| `may` | Một phép đo; lỗi Git và chuỗi tín hiệu cho bộ bọc giống B. Cả đường trực tiếp và đường bộ bọc vẫn dùng cùng `TienDo`. Các bước chọn, giữ, sao lưu và gỡ thư mục nằm ngoài hunk thay đổi. A3 cho cùng kết quả B/T. |
| `z01` và `z_*` | Hai pha thực hiện 187 ô: pha chạy hết 25/25/19 và pha dừng ở API 66/44/8 cho `nhanh/pr/may`. 11 cấu hình pha hai có giao duy nhất là `pr` chạy khô. Ca kiểm vết F/L/R/G, lỗi theo lần, stderr, gương do `TienDo` giữ ở API đầu tiên, tập ứng viên nhánh và SHA PR cũ. Đã kiểm đủ 37 neo `z_*`: lần đo, phép so, fetch/prune/tag, lỗi Git, thông điệp, các cờ và gương cũ. Cả 37 trỏ đích `z01`. |

## FINDING

### F04 · P3 · `nghiem-thu-khong-phu-tung-chot` · Chốt không biên nhận chỉ đọc tệp

`ops/don_rac_test.py:1548–1555` luôn truyền `--bien-nhan` và kiểm `bn.exists()`. Một đối chứng cục bộ xuất biên nhận JSON ra stdout ở nhánh bắt `Dung`, giữ nguyên mã thoát, stderr và vết lệnh. `z01` vẫn rc 0 dù đối chứng phát 159 biên nhận, tính cả các ô tự ngắt ở API đầu tiên. T nguyên bản phát 0 biên nhận ra stdout trong ca và thoát trước khối xuất trên đường lỗi. Workflow lịch dùng tệp và mã thoát, nên giới hạn của phép đo ở mức P3. Để đóng, thu stdout và kiểm không có biên nhận JSON ở các ô lỗi, hoặc giới hạn phát biểu nghiệm thu vào tệp chỉ định.

### F05 · P3 · `a3-dem-lan-do-qua-ls-remote` · A3 chỉ đếm lần tới được `ls-remote`

A3 kiểm `len(so)` theo số lần đọc heads, trong khi G1 tính lần đo từ fetch. Một đối chứng thêm fetch sau lần lệch cuối rồi ném lại lỗi cũ vẫn cho `A3 DAT`. Vết ô cuối của bộ bọc thật là 3 fetch và 3 lần đọc heads, còn đối chứng có 4 fetch và 3 lần đọc heads. Cả hai dừng rc 3 ở ô cuối. Để đóng, kiểm cả hai bộ đếm hoặc ghi rõ giới hạn của phép đo A3 là số lần đọc heads.

## BẢNG LỚP

Mốc quét là exact B..T của ma/1. Có 2 lớp và 2 finding còn mở, đều P3. Các dòng không có finding mở ghi phạm vi đã quét. F01–F03 dưới đây thuộc review đặc tả. Đối chiếu máy đọc của lượt ma/1 rỗng theo Q5.

| `class_slug` | Finding và mức cao nhất còn mở | Nguồn, phạm vi quét và cách kiểm đóng |
|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 đã xử lý. F04 mở · P3 | Đặc tả r1/r2 và ma/1. Quét ma trận, vết F/L/R/G, gương tiêu thụ, cả hai kênh biên nhận, tập ứng viên và 37 đột biến. Với F01, đối chứng đổi `TienDo.g` dùng gương cũ thuộc `z_*`. Với F04, thu stdout và chạy lại đối chứng trong mục FINDING. |
| `a3-dem-lan-do-qua-ls-remote` | F05 mở · P3 | Review đặc tả r2 và ma/1. Quét hai tầng đo, mã thoát, biên nhận, tín hiệu và lượt fetch chỉ chạy một phần. Cách đóng ở F05. |
| `a1-phan-loai-thieu-tep` | F02 đã xử lý | Đặc tả r1/r2. A1 ứng viên đạt, ứng viên giả thiếu tệp hoặc sai mode in `A1 DO`. |
| `mo-ta-trung-che-do-z01` | F03 đã xử lý | Đặc tả r1/r2. Đối chiếu tích 5 × 2 cộng `may --ap-dung` và giao duy nhất với pha trước. |
| `phan-loai-cong-windows-sai` | Không mở finding | Kế thừa hình dạng từ wp2002/wp1995. Đối chiếu hai đường dẫn, các dòng thêm, khai báo đặc tả và bộ phân loại. Xem CHỐT WINDOWS. |
| `phan-biet-loi-git-voi-guong-lech` | Không mở finding | Kế thừa hình dạng từ wp2002. Quét từng lệnh Git vòng đầu/vòng lặp, thông báo lệch lần cuối, nội dung stderr truyền nguyên và tín hiệu bộ bọc. |
| `pham-vi-tham-quyen-xoa` | Không mở finding | Kế thừa từ wp2002. Quét điểm gọi lịch và hậu merge, phạm vi nhánh/PR, tuổi, trần, lease, tag và CAS. Đối chiếu bằng phép thử làm thật cục bộ và các ca phạm vi. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Không mở finding | Kế thừa từ wp2002. Quét lỗi dựng gương trước API, lỗi và trạng thái khi push, tag, PR fork, SHA cũ và lỗi API từng ứng viên. |
| `kho-muon-doi-tuong-khong-duoc-giu` | Không mở finding | Kế thừa từ wp2002. Quét `neo_may_chu`: sự có mặt của object và quan hệ đạt tới từ ref trong đúng gương được tiêu thụ. |
| `xoa-tac-dong-dich-lien-ket` | Không mở finding | Kế thừa từ wp2002. Quét chọn clone/worktree, symlink ở gốc và điểm gỡ. Đối chiếu ca `m12b_symlink_ra_ngoai`. |
| `ban-sao-luu-khong-phuc-hoi-du` | Không mở finding | Kế thừa từ wp2002. Quét gói, dựng lại, so tệp và đường lỗi trước khi gỡ. Đối chiếu `m14_sao_luu_phuc_hoi_du`. |
| `chay-kho-khong-co-bien-ghi-ro` | Không mở finding | Kế thừa từ wp2002. Quét `BienNhan` và ranh giới tác động của các lệnh ở cả hai chế độ. F04 thuộc lớp độ phủ của chốt kiểm thử. |
| `neo-commit-bi-xoa-cung-clone` | Không mở finding | Kế thừa từ wp2002. Quét HEAD, ref, stash và đường neo gương trước khi gỡ clone. Đối chiếu `m13d_neo_stash`. |
| `pham-vi-chot-giu-thu-muc` | Không mở finding | Kế thừa từ wp2002. Quét phạm vi packet, danh sách giữ, thư mục ứng dụng/thường, tuổi và điều kiện ghi vào đích sao lưu. |

ADR-0069 Q4 chỉ tính lượt có kết luận khác `approve` vào số lần xuất hiện của lớp. Hai P3 cần bằng chứng đóng hoặc miễn của chủ kho neo đúng T trước merge theo M1.

## BẢNG SĂN

| Hướng | Lệnh hoặc cách thử | Kết quả |
|---|---|---|
| Sai cây ở ranh giới tệp và mode | Dựng hai commit cục bộ trên B từ index của T, một commit bỏ tệp test và một commit đổi mode mã thành `100755`. Chạy `a1.sh` với từng commit. | Cả hai in `A1 DO: thieu tep hay sai mode`, rc 0 theo hợp đồng dòng A1. |
| Lệch nhiều dạng, lệnh Git lỗi ở các vòng, dùng gương cũ | Ca `z01` với T và `DON_RAC_MA` của B, rồi 37 `z_*` trong bộ đầy đủ. | T rc 0. B rc 3 với đúng tiền tố đối chứng. 37 đối chứng bao gồm sai số vòng, sai tập, lỗi bị nuốt, sai tín hiệu, thiếu fetch/tag/prune, nhánh cờ và trả gương cũ. |
| Nhánh thay SHA trước lần đọc heads, lịch làm thật | `python3 -B review-tmp/probe.py apply_paths`. Với `nhanh --ap-dung --toi-da 1`, đổi SHA của nhánh chưa gộp sau fetch đầu. Với `pr --ap-dung`, API giả trả một PR SHA cũ và một PR ổn định đã gộp. | B rc 3 cả hai đường, 0 API, nhánh và PR giữ nguyên, không có tag. T rc 0, tạo tag đúng SHA mới rồi xoá nhánh đã lưu; PR SHA cũ mở, PR ổn định đóng. Log `review-tmp/probe.log`. |
| Biên nhận stdout và số lần đo A3 | Đối chứng `stdout_receipt` và `boc-extra-fetch` trong `review-tmp/probe.py`; vết fetch độc lập ở `review-tmp/a3-probe.log`. | F04: T rc 0 và 0 biên nhận stdout, đối chứng rc 0 và 159 biên nhận. F05: A3 nguyên văn vẫn báo ĐẠT cho đối chứng có 4 fetch và 3 lần đọc heads ở ô cuối. |
| Tag bị xoá giữa fetch và đọc heads | `python3 -B review-tmp/probe.py tag_drift`. Xoá tag đang giữ SHA của nhánh chưa gộp sau lần fetch đầu, rồi lặp với một thay đổi heads cùng lúc. | Chỉ đổi tag: B/T cùng rc 0, xoá nhánh dựa trên tag trong gương dù tag đã mất trên máy chủ. Đây là giới hạn có sẵn ngoài phạm vi. Đổi cả heads: B rc 3 và giữ nhánh, T rc 0 sau khi fetch/prune lại, tạo lại tag đúng SHA rồi xoá nhánh. Log `review-tmp/tag-drift.log`. |
| `may` trực tiếp và qua bộ bọc | `python3 -B review-tmp/may-paths.py` trên B/T với Git cục bộ, lỗi Git tiêm và GET giả lập cả ở `gh` lẫn REST. | Tám kịch bản có cùng rc, trạng thái biên nhận, thông điệp và vết lệnh B/T. Lỗi fetch thường dừng sau một fetch. Lỗi fetch mang sẵn cụm dò dừng sau một fetch trực tiếp hoặc ba fetch qua bộ bọc. REST giả thành công rc 0 có biên nhận, thất bại rc 3. Log `review-tmp/may-paths.log`. |
| Dữ liệu Git hỏng phức tạp | Mô tả: chuẩn bị kho nguồn bare có commit trỏ object thiếu, hoặc luồng pack hỏng đúng ở lần fetch thứ hai sau khi đã gây lệch ở lần đầu. Cần ghi vết xem fetch trả lỗi và xác nhận dừng trước API, không cập nhật nhánh/tag/PR và không xuất biên nhận. | **KHÔNG ĐO ĐƯỢC**. Ma trận đã tiêm trực tiếp mã lỗi 128 ở đúng lệnh và vòng để kiểm truyền lỗi. |
| Máy chủ thật thay ref liên tục và hậu kiểm A4 | Mô tả: theo dõi ba phép đo dưới tải đồng thời thật. Đọc rc hai lệnh và hai biên nhận từ lượt lịch đầu tiên sau land. | **KHÔNG ĐO ĐƯỢC** offline. |

## BẢNG ĐO

| Mục | Lệnh và bằng chứng |
|---|---|
| A1 · Đạt | `bash a1.sh <cay-kho tuyệt đối> <B> <T> <noi-dung-r2.patch tuyệt đối>`, rc 0, `A1 DAT 8ecbd2c9c8ae8c08da2ef0147b57f7b12251e23c`. Head, cha duy nhất, hai băm, các blob và mode đều khớp. |
| A2 · Đối chứng đạt | `python3 -B review-tmp/checkout/ops/don_rac_test.py --mot-ca z01_guong_lech_thi_do_lai`, rc 0 trên T. Đặt `DON_RAC_MA` trỏ tệp tuyệt đối `review-tmp/base/ops/don_rac.py` lấy từ B, có `lease_publish.py` của B bên cạnh: rc 3, dòng bắt đầu `DO:z01_guong_lech_thi_do_lai:nhanh  them lệch 1`, vết `FLR`, không có `HONG:`. |
| A2 · Bộ đầy đủ | `python3 -B manh.py review-tmp/checkout <i> 4`, bốn mảnh song song. Mỗi mảnh rc 0, không có `HONG`. Theo thứ tự ca, đột biến chính, tự kiểm phân hạng, mảnh 0–2 mỗi mảnh **19/19 · 46/46 · 2/2** và mảnh 3 **19/19 · 46/46 · 1/1**. Tổng **76/76 ca, 184/184 đột biến chính, 7/7 tự kiểm**. Cả 37 đột biến `z_*` được giết đúng lý do. Log và rc từng mảnh ở `review-tmp/manh-<i>.log` và `review-tmp/manh-<i>.rc`. |
| Kiểm đường cũ · Đạt | Chạy riêng B/T: `h9_cas_va_loi_khac`, `p10_dong_pr_cu_cua_packet`, `p11_lich_dong_pr_da_gop_va_fork`, `m14_sao_luu_phuc_hoi_du`, `m12b_symlink_ra_ngoai`, `m13d_neo_stash`, `h4_toi_da_cu_nhat_truoc`. Cả 14 lần rc 0. |
| A2 · Kiểm tĩnh đạt | `python3 -m ruff check --no-cache --select F review-tmp/checkout/ops/don_rac{,_test}.py` dùng bản ghim 0.17.8, `All checks passed!`, rc 0. `git -C cay-kho diff --check B T` rc 0. `python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` trên bản sao T quét 20 tệp, 0 chỗ chép doctrine, rc 0. |
| A3 · Đạt | Trích nguyên khối vào `review-tmp/a3.py`, chạy `python3 -B review-tmp/a3.py boc.py <mã T hoặc B>`. Cả hai rc 0, `A3 DAT [(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. Giới hạn bộ đếm xem F05. |
| Gate và môi trường chưa đo | `scripts/tl.py --selftest` không chạy theo yêu cầu. PR CI, `full_mutant_audit` của PR, connector và A4 **KHÔNG ĐO ĐƯỢC** offline. M9 áp vì diff chạm mã Python dưới `ops/`. Máy Linux thiếu `pwsh`, nên nhánh tùy chọn thực thi PowerShell trong ca kiểm launcher chỉ có kiểm tĩnh của ca. |
| Lần chạy đầu · lỗi môi trường | Biến `GIT_NO_REPLACE_OBJECTS=1` do reviewer đặt đã vô hiệu hóa cơ chế mà đột biến `tuoi_doc_qua_replace` dùng. Lần đầu báo `SONG_SOT`; bỏ biến và chạy riêng đối chứng đạt 1/1. Bộ bốn mảnh chạy lại sau khi bỏ biến. |

## CHỐT WINDOWS

**`windows: not_required`**, chốt ở ADR-0060 M3 bước 4 trên đúng B..T.

1. Hai tệp mã ngoài làn lưu trữ M8.
2. Hai đường dẫn ngoài nhóm bắt buộc. Không dòng thêm/sửa chứa `os.name`, `sys.platform`, `platform.system`, `subprocess`, `encoding=`, `os.sep` hay `pathlib`. Đặc tả khai `unknown`.
3. Diff gồm mã Python, ngoài nhóm miễn ở bước 3.
4. Bộ phân loại máy trả `unknown`. Đối chứng đặc tả khai `required` trả `required`. Chốt `not_required` vì vòng mới chỉ gọi lại ba thao tác Git đang dùng cho hai lệnh lịch và hậu merge. `may`, lệnh dùng bởi bộ bọc trên Windows, vẫn đo một lần và giữ nguyên tín hiệu. Đối chiếu A3 trên Linux với cùng bộ bọc cho kết quả B/T bằng nhau.

K6 vẫn cần chốt của chủ kho neo T cho kết quả máy `unknown`. Biên nhận K6 thật **KHÔNG ĐO ĐƯỢC** offline.

## GHI NHẬN

- G1/G2 chốt khớp **heads** ở phép đo. Tag được fetch/prune ở từng vòng. Máy chủ có thể đổi riêng tag giữa fetch và đọc heads. Phép thử tag ở bảng săn tái hiện trên cả B và T việc xoá nhánh khi tag giữ commit vừa bị xoá trên máy chủ. Sau khi đo khớp, SHA kỳ vọng bảo vệ lần xoá chính nhánh đích. API đóng PR có khoảng thời gian giữa đọc và đóng, với quy tắc riêng cho toàn kho và cho packet đã ghi trong đặc tả. Đây là các giới hạn được đặc tả nêu là có từ B.
- Phản chứng ngoài ma trận đã ghi ở review đặc tả `cap_one` chỉ đổi hành vi khi `--toi-da 1`. Vòng thật của T chỉ phân theo tên lệnh. Phép thử làm thật ở bảng săn dùng chính trần 1 và đạt trên T. Biến thể nằm ngoài phạm vi bảo đảm của `z01`.
- Bộ bọc dò cụm `gương lệch` trong toàn thông báo. Nếu chính stderr Git đã chứa cụm đó, bộ bọc có thể gọi lại, đúng ngoại lệ của B mà đặc tả ghi cho #1997.

## Kết luận

T đúng bằng B cộng bản vá đã duyệt. Trong các đường lịch và hậu merge đã quét, vòng mới chỉ cho qua khi hai tập heads khớp tại lần đo dùng để xét. `may` giữ một lần đo và cùng chuỗi tín hiệu cho bộ bọc. Có 0 P0, 0 P1, 0 P2 và 2 P3 mở. HEAD của checkout gốc vẫn là T và worktree sạch sau review.

KET_LUAN: approve
