verdict: blocked
reviewed_sha: 3b7c467ae1b98f3e0abcff59435b0dfdee537f58
base_sha: 0880408e1f24dc91027d0df2446ce6c5e166eb26
spec_sha256: 6edcc7016cad6b7c7ab12dc1185a4c0417ac1f7c59e60cef8a32db03779a4d55

## XÁC MINH ĐẦU VÀO

**Blocked tại A1.** SHA-256 của đặc tả và bản vá đều khớp. `HEAD` ghi T nhưng checkout chỉ có alternate `/dev/shm/q/H2/.git/objects`, đường dẫn không tồn tại trong sandbox. `git cat-file -t` trên checkout trả 128 cho cả B và T. Kho cục bộ `/home/user/tra-luat` đọc được B (cây `028e8ad33afc3cb51083195d6018aeb831ffbd6f`) nhưng không đọc được T. Vì vậy chưa xác minh được cha và cây của T.

Đã chạy `bash a1.sh /dev/shm/rvm1/sb/cay-kho 0880408e1f24dc91027d0df2446ce6c5e166eb26 3b7c467ae1b98f3e0abcff59435b0dfdee537f58 /dev/shm/rvm1/sb/noi-dung-r5.patch`. RC 128 ở bước clone, với `trying to write ref ... with nonexistent object 3b7c467ae1b98f3e0abcff59435b0dfdee537f58`. Không có dòng `A1 DAT`. `a1.sh` xóa môi trường bằng `env -i`, nên đã đặt một lệnh `mktemp` trong PATH chỉ định thư mục tạm của sandbox.

Đối chiếu bổ sung trên clone `--shared --no-checkout` từ kho có B. Đọc index B, áp patch bằng `git apply --cached` và ghi ra cây `71d03c9fa6cdb0ada0faaf7e26a81e823ca2e94a`. Cả bốn blob và mode khớp bảng đặc tả. Hash hai tệp hiện có trong checkout cũng khớp. Dùng bản sao index của checkout để so với cây dựng lại bằng `git diff --cached --exit-code` cho RC 0 và đầu ra rỗng. Các phép đo bên dưới xác thực bản vá trên B. Việc đối chiếu cây trong commit T vẫn cần chạy A1 lại khi kho đối tượng được cung cấp.

## FINDING

### F01 · P3 · `mo-ta-ngoai-le-bo-boc` · Lời khai về kết quả cả lượt qua bộ bọc

Giữ ID và slug của lượt đặc tả. `wp2100-r5.md:122` nói đường qua bộ bọc “không gỡ thêm gì so với B”. Với lỗi tạm thời ở một mục lúc nhận ứng viên, B dừng trước vòng xử lý, còn bản vá ghi `D8.doc` rồi xét tiếp. Nếu lần quét `nguon_chung` của bộ bọc đọc được mục ấy, clone đủ D8 phía sau vẫn có thể được dọn trong lượt mà B đã dừng. Đối chiếu mục tiêu, G3, G6, phần giới hạn, `ngoai_pham_vi`, `pham_vi_e` và bản chụp thân Issue. Câu “lợi ích … chỉ tới hai máy khi lịch bỏ bộ bọc” ở dòng 73 cần chỉ rõ lợi ích của gỡ qua handle. Các mô tả về lần quét riêng, việc đổi tên và khả năng mất cờ của hardlink ngoài khớp mã bộ bọc. Số đo mới xác nhận mất cờ ở đường xóa của bộ bọc.

Hậu quả là bản mô tả đánh giá sai số clone có thể được dọn trong cả lượt. Clone đi tiếp vẫn qua D8 và bước sao lưu khi có thay đổi chưa commit. **KHÔNG ĐO ĐƯỢC** tổ hợp lỗi thoáng qua rồi quét lại thành công qua bộ bọc trong các ca có sẵn. Sửa cả hai câu mô tả để phân biệt bước nhận ứng viên với cơ chế gỡ của bộ bọc.

### F02 · P3 · `quet-lai-cay-sau-moi-tep-chi-doc` · Gọi lại rmtree từ gốc sau mỗi tệp chỉ đọc

`ops/don_rac.py:742–759` gọi lại `shutil.rmtree(p)` sau mỗi lần xóa qua handle. `dem_tep` chạy một lần để lấy trần. Nó giới hạn số lần thử, còn từng lần thử vẫn có thể duyệt lại phần lớn cây còn lại. Đã quét các đường liên quan. Nhánh POSIX ném lại lỗi ngay, công cụ chỉ gọi đường này khi gỡ clone Git đã qua D8 trên đường gọi thẳng, và phép xóa qua handle chỉ thao tác trên tên đang chặn. Bộ bọc trong gói đo tự xử lý lỗi theo từng tên.

Trên DESKTOP, bản vá gỡ hết 2.002 đối tượng chỉ đọc trong 18,990 giây, giữ cờ và nội dung hardlink ngoài. Đường xóa của bộ bọc mất 2,672 giây và bỏ cờ ngoài. Từ 302 đến 2.002 đối tượng, số đối tượng tăng 6,6 lần và thời gian của bản vá tăng 16,3 lần. Mã có chi phí duyệt gần bậc hai trong trường hợp mỗi lần thử lại phải liệt kê phần lớn cây còn lại. Ba cỡ mẫu chưa xác lập số mũ thực nghiệm. Một clone có vài pack nằm ở đầu nhỏ của đường chi phí. Clone có nhiều đối tượng rời, hoặc nhiều clone như vậy trong cùng lượt gọi thẳng, làm chậm các ứng viên phía sau và biên nhận cuối lượt. Số đo cho thấy độ trễ thực tế với 2.002 đối tượng, và chưa cho thấy lỗi gỡ hay lịch hiện hành bị trễ. Xếp P3 theo hậu quả quan sát được.

Tái hiện bằng phép có sẵn `so-sanh-windows.py` trên DESKTOP với các tệp đầu vào của gói đo. Nếu sửa, xử lý lỗi cho đúng tên trong cùng lượt duyệt cây của đường gọi thẳng để tránh khởi động lại từ gốc. Giữ chốt phạm vi, lỗi gỡ gốc và cơ chế xóa qua handle. Kiểm lại ba cỡ mẫu và các ca tên ngoài cây, lỗi phụ và hardlink ngoài.

## BẢNG LỚP

| Lớp | Finding | Trạng thái và độ phủ của rà soát bổ sung |
|---|---|---|
| `mo-ta-ngoai-le-bo-boc` | F01 P3 | Mở. Đã quét lời khai toàn lượt, bước nhận ứng viên và đường xóa của bộ bọc. |
| `quet-lai-cay-sau-moi-tep-chi-doc` | F02 P3 | Mở. Đã quét vòng thử lại, phép đếm, thao tác handle và các đường gọi liên quan. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | — | Phép bổ sung đạt với symlink, junction giả, lỗi `lstat`, lỗi `is_dir` và chuỗi lỗi trong biên nhận. Rà `resolve` và phép nhận diện `.git` trong cùng khối bắt lỗi. Các API `pathlib` có thể tự bỏ qua một số lỗi tra cứu. Ca có sẵn tiêm ngoại lệ ở ranh giới API nên không chứng minh mọi lỗi hệ thống được đưa lên `D8.doc`. |
| `xoa-tac-dong-dich-lien-ket` | — | Phép bổ sung đạt với tên ngoài cây, cờ mở handle, lọc cây con và các đối chứng hardlink trong số đo cung cấp. Khe thay thư mục cha đồng thời được ghi đúng trong giới hạn. |
| `nghiem-thu-khong-phu-tung-chot` | — | 20 đột biến nhắm đích đều bị giết đúng chốt. Windows thật trong gói A3 chỉ có tập con và dùng bộ kiểm ghép ở pha đầu cuối. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Dòng gọi gỡ vẫn sau sao lưu và đọc lại khi có thay đổi chưa commit. `m14`, `m14b`, `m14c` đạt trên cây dựng lại. |

Hai dòng mở trong JSON ghi nhận các finding từ phần đối chiếu bổ sung. Các dòng khảo sát còn lại chưa được dùng để kết luận trên exact T.

## BẢNG SĂN

Các lệnh chạy dưới đây dùng `TMPDIR="$PWD/tmp"`. Trong bảng, `$C` là clone tạm `$TMPDIR/doi-chieu-va` dựng từ B cộng bản vá. Các ca thành công với `--mot-ca` có stdout rỗng, nên log ghi thêm tên và RC thật. Đột biến lấy từ `$TMPDIR/ra.jsonl`.

| Hướng độc lập | Lệnh đã chạy hoặc trích lại | Kết quả thật |
|---|---|---|
| OID, mode và cây toàn kho | `bash a1.sh "$PWD/cay-kho" B T "$PWD/noi-dung-r5.patch"` với B, T đầy đủ như trên. Đối chứng `git -C "$C" write-tree` | A1 RC 128, `nonexistent object 3b7c467ae1b98f3e0abcff59435b0dfdee537f58`. Cây thay thế in `71d03c9fa6cdb0ada0faaf7e26a81e823ca2e94a`. |
| Giữ đích symlink ở vòng nhận ứng viên | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m12b_symlink_ra_ngoai`; đọc `theo_symlink` | RC 0. Đột biến `GIET` với `gỡ đích symlink ngoài gốc`. |
| Junction, lỗi từng mục và các clone đứng sau | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m12m_lien_ket_va_muc_khong_doc_duoc`; đọc họ `theo_junction` và `quet_*` | RC 0. Bốn đột biến `GIET`. `quet_mat_loi_goc` hiện `'ma': 'D8.doc', 'ban_va': None, 'ghi_chu': ''` và clone `z_dat` vẫn `da_lam`. |
| Biên đường dẫn và không dùng nhánh Windows trên Linux | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m14d_go_clone_xoa_dung_ten_dang_chan`; đọc `chi_doc_bo_duoi_p` và `chi_doc_ca_linux` | RC 0. Hai đột biến `GIET` với `ngoài clone` và `posix không ném nguyên`. |
| Trần thử lại, tên lặp, cây con không đọc được | Cùng ca `m14d`; đọc `chi_doc_bo_gioi_han`, `chi_doc_chi_nho_gan_nhat`, `chi_doc_dem_qua_junction`, `chi_doc_dem_nem_loi_lstat` | Bốn đột biến `GIET`, lần lượt `gọi 11/5`, `gọi 11/3`, `junction c7: gọi 6/3`, `junction c8: gọi 1/3` với `lstat giả`. |
| Kiểu tên lỗi, lỗi gỡ gốc và lỗi phụ | Cùng ca `m14d`; đọc `chi_doc_bo_kieu_str`, `chi_doc_mat_loi_goc` | Hai đột biến `GIET`, lần lượt `tên None không ném nguyên: AttributeError` và `mất lỗi gốc hay __cause__: FileNotFoundError(2, 'No such file') cause=None`. |
| Cờ Win32, đóng handle khi lỗi | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m14e_xoa_chi_doc_khong_doi_thuoc_tinh`; đọc ba đột biến của ca | RC 0. Ba đột biến `GIET`, gồm `sai đối số xoá hay đóng handle: [(42, 21, 3, 4)] [42]` và danh sách đóng handle `[]` khi bỏ `finally`. |
| Sao lưu, khôi phục và chốt trước gỡ | `python3 -B "$C/ops/don_rac_test.py" --mot-ca` cho ba tên `m14_sao_luu_phuc_hoi_du`, `m14b_sao_luu_trong_dich`, `m14c_doc_lai_lech_thi_giu` | RC `0/0/0`, stdout rỗng. |
| Hardlink ngoài và độ trễ | `cat so-sanh-windows.jsonl` | T ở 2.000 tệp in `"giay": 18.99, "go_het": true, "loi": null, "ngoai_con_co_chi_doc": true, "ngoai_nguyen": true`. |
| Khoảng trắng và tên Python | `git -C cay-kho diff --check B T` với hai OID đầy đủ; `git -C "$C" diff --cached --check B`; `ruff check --select F --no-cache "$C/ops/don_rac.py" "$C/ops/don_rac_test.py"` | Exact RC 128, `fatal: bad object 0880408e1f24dc91027d0df2446ce6c5e166eb26`. Cây dựng lại RC 0, Ruff RC 0, `All checks passed!`. |

**KHÔNG ĐO ĐƯỢC** trong lượt này. Ca sẵn có không mô phỏng một thư mục cha bị đổi giữa lần báo lỗi và mở handle, lỗi tra cứu bị API đường dẫn bỏ qua trên Windows thật, hay lỗi tạm thời chỉ ở vòng quét thứ nhất của bộ bọc. Đối chiếu bằng mã cho thấy cờ mở bảo vệ tên lá, phép so tiền tố dựa vào tên do `rmtree` nêu, và số lượt hữu hạn với cây hữu hạn. Phần giới hạn đã nói đúng về cửa sổ đổi cây, lỗi gốc quét, lỗi sau khi nhận ứng viên, đường dẫn dài, hệ tệp không hỗ trợ và việc xóa dở.

## BẢNG ĐO

| Phép | Nền hoặc đầu vào | Kết quả |
|---|---|---|
| Băm đóng băng | `sha256sum wp2100-r5.md noi-dung-r5.patch` | Cả hai khớp, RC 0. Băm bản vá `148c49a4ac17f37926081e15a90c8e16d733536381dc8dcdc93fabcf54648108`. |
| A1 và diff exact | Checkout được giao | Cả hai RC 128. Quan hệ cha và cây T **KHÔNG ĐO ĐƯỢC**. |
| Ca nhắm đích Linux | Ubuntu 24.04.5 x86-64, Python 3.13.18, Git 2.43.0. Cây dựng lại B + patch | 7/7 RC 0. Các nhánh junction và Win32 trong ca Linux có giả lập. |
| Đột biến Linux | `python3 -B manh.py "$C" "$TMPDIR/ra.jsonl" m12m,m14,chi_doc,theo_,quet_` | RC 0, 11 giây. 6 ca gốc RC 0 và 20/20 `GIET`. Dòng cuối `["XONG", 98, 7, 265, 11]` in kích thước bộ kiểm, không phải số đã chạy. Lần đầu thiếu `lease_publish.py` trong clone rời, RC 1. Đã đưa tệp nguyên bản từ index vào clone và đo lại từ đầu. |
| DESKTOP, 30 tệp | 32 đối tượng chỉ đọc | B 0,004 s, bộ bọc 0,032 s, T 0,119 s. |
| DESKTOP, 300 tệp | 302 đối tượng chỉ đọc | B 0,004 s, bộ bọc 0,315 s, T 1,167 s. |
| DESKTOP, 2.000 tệp | 2.002 đối tượng chỉ đọc | B 0,005 s, bộ bọc 2,672 s, T 18,990 s. |

Ở cả ba cỡ, B dừng với `PermissionError winerror=5`. Bộ bọc và T gỡ hết, nội dung hardlink ngoài giữ nguyên ở cả ba chế độ. Cờ chỉ đọc giữ với B và T, mất với bộ bọc. Đây là số đo đã cung cấp của đường xóa trên DESKTOP. Tên B và T trong log đo chỉ bản mã chạy, còn phép đo không đi qua cả lệnh `may`.

## CHỐT WINDOWS

Exact `B..T` chưa phân loại được bằng máy. Chạy `_phan_loai_windows` trên checkout trả `không đo được diff base..head`. Đối chứng trên cây dựng lại theo đúng thứ tự ADR-0060 M3. Bước 1 không khớp vì diff sửa hai tệp mã `ops/don_rac.py` và `ops/don_rac_test.py`. Bước 2 khớp do bản đặc tả đóng băng có `windows: required` và diff thêm `os.name`, `os.sep`. Máy phân loại cây dựng lại trả `required`. Dừng tại bước 2 và giữ yêu cầu Windows. Cần A1 để neo phân loại vào exact T.

M3(a) chưa xanh. `windows-r5.txt` từ ASUS-LAPTOP ghi `m14d=0`, `m14e=0` với bộ kiểm của bản vá. Pha đầu cuối dùng bộ kiểm ghép, theo thứ tự `m14/m12b/m12m` cho RC `3/0/3` ở B và `0/0/0` ở bản vá. Đặc tả ghi lỗi dựng bộ kiểm nguyên nền. Tập con A3 và phép đo hiệu năng DESKTOP không hoàn thành cặp đầy đủ trên exact SHA. Dừng tại M3(a), chưa xét (b) và (c). Quyết định cổng Windows thuộc chủ kho và phải neo SHA tương ứng.

## GHI NHẬN

- Packet wp2100 r5 g1, lượt ma/1. Reviewer OpenAI Codex, GPT-6, CLI cục bộ, offline. Phạm vi chính là exact B..T trước push. Kết luận máy là `blocked` vì thiếu đối tượng T. Dòng kết thúc theo khuôn hai giá trị dùng `changes_requested` để báo chưa được approve.
- Bản đóng băng và cây dựng lại đã qua phần kiểm bổ sung. Cần kho cục bộ chứa commit T và các đối tượng đi kèm để kiểm cha, chạy lại A1, `git diff --check` và phân loại M3 trên exact diff.
- Checkout gốc được dùng chỉ đọc. Dữ liệu sinh ra cho các phép chạy nằm trong sandbox, khoảng 6,1 MiB ở thư mục `tmp` sau đo. Không chạy bộ đầy đủ hoặc `scripts/tl.py --selftest` theo thứ tự ADR-0072 Q1. Không dùng mạng hay push.
- `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json` trả RC 0 và in `kiem-verdict HỢP LỆ: wp2100 ma-1 ket_luan=blocked`. `cmp` với `/dev/shm/rvm1/runs2/ddb31977/ket-qua.json` trả RC 0.
