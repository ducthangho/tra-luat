verdict: changes_requested
reviewed_sha: 3b7c467ae1b98f3e0abcff59435b0dfdee537f58
base_sha: 0880408e1f24dc91027d0df2446ce6c5e166eb26
reviewed_tree: 71d03c9fa6cdb0ada0faaf7e26a81e823ca2e94a
spec_sha256: 6edcc7016cad6b7c7ab12dc1185a4c0417ac1f7c59e60cef8a32db03779a4d55
patch_sha256: 148c49a4ac17f37926081e15a90c8e16d733536381dc8dcdc93fabcf54648108

# wp2100 r5 g1 · review mã ma/1

A1 đạt. T có đúng một cha B, cây T đúng bằng B cộng bản vá đóng băng, và exact diff chỉ sửa hai tệp trong write set. Còn 1 P2 và 2 P3 mở. P2 thuộc đường gọi thẳng trên Windows. Gỡ được nguồn đối tượng Git có thể làm một clone vẫn đang dùng mất lịch sử cần thiết. ADR-0060 M1 chặn approve.

## FINDING

### F01 · P3 · `mo-ta-ngoai-le-bo-boc` · Phạm vi lời khai về cả lượt qua bộ bọc

`wp2100-r5.md:122` nói đường qua bộ bọc “không gỡ thêm gì so với B”. Ở B, nếu `p.is_dir()` ném lỗi quyền khi nhận ứng viên, lượt dừng trước vòng xử lý. T ghi `D8.doc` cho riêng mục lỗi rồi đi tiếp (`ops/don_rac.py:671–689`). Nếu lỗi chỉ xảy ra ở lần đọc đầu và lần quét riêng `nguon_chung` của bộ bọc thành công (`boc.py:164–187`), T có thể gỡ clone đủ điều kiện đứng sau. Chốt D8 và sao lưu vẫn áp dụng cho clone đó. Câu ở dòng 73 về lợi ích chỉ đến khi bỏ bộ bọc cần nói rõ đang nói tới lợi ích **gỡ qua handle**.

Đã so mục tiêu, Giới hạn đã biết, ngoài phạm vi, `pham_vi_e` và đường đi qua `boc.nap`, `nguon_chung`, `xoa_cay`. Lỗi đổi tên mang tên clone gốc hoặc dạng đường dài. Sau đổi tên, lỗi mang tên trong cây `.dang-xoa-*`. Cả hai ở ngoài tiền tố thử lại của `go_clone`. Benchmark Windows xác nhận đường xóa của bộ bọc đổi cờ hardlink ngoài. **KHÔNG ĐO ĐƯỢC** ca lỗi thoáng qua ở lần quét đầu rồi hết ở lần quét lại qua bộ bọc. Chỉnh cả hai câu mô tả kết quả cả lượt và lợi ích gỡ qua handle. Giữ cơ chế bộ bọc trong phạm vi #1997.

### F02 · P3 · `quet-lai-cay-sau-moi-tep-chi-doc` · Duyệt lại từ gốc sau mỗi tệp chỉ đọc

`ops/don_rac.py:742–759` gọi lại `shutil.rmtree(p)` sau từng lần xóa qua handle. `dem_tep` chỉ chạy một lần và giới hạn số lần thử. Mỗi lần `rmtree` vẫn có thể liệt kê phần lớn cây còn lại. Trên DESKTOP, T gỡ hết ở cả ba cỡ. Từ 302 đến 2.002 đối tượng chỉ đọc, số đối tượng tăng 6,6 lần và thời gian tăng 16,3 lần. Mã có thể tốn thời gian bậc hai khi mỗi lượt liệt kê lại hầu hết các tệp còn lại. Ba mẫu chỉ cho thấy mức tăng quan sát được.

Một clone đã đóng gói thường chỉ có vài pack. Kho có nhiều đối tượng rời tốn 18,990 giây ở mẫu 2.002 đối tượng, trì hoãn ứng viên sau và biên nhận cuối lượt. T gỡ hết và giữ nguyên cờ, nội dung hardlink ngoài. Đường xóa của bộ bọc mất 2,672 giây ở cỡ đó và bỏ cờ ngoài. Đã quét phép đếm, điều kiện dừng, các caller và các nhánh POSIX, worktree, thư mục thường. Độ trễ đo được thuộc đường gọi thẳng, còn lịch hiện tại dùng bộ bọc. Chưa có bằng chứng tiến trình vượt thời hạn vận hành. Xếp P3.

Có thể tái hiện bằng `so-sanh-windows.py` trên DESKTOP với hai blob mã B/T và bộ bọc đã dùng trong gói đo. Cách sửa theo lớp là xử lý lỗi ở đúng tên trong cùng lượt duyệt, giữ chốt phạm vi, thao tác qua handle và lỗi gỡ gốc. Dùng lại ba cỡ mẫu và các ca tên ngoài cây, lỗi phụ và hardlink để kiểm.

### F03 · P2 · `kho-muon-doi-tuong-khong-duoc-giu` · Gỡ kho nguồn làm hỏng clone mượn đối tượng

Đường gọi thẳng nhận ứng viên ở `ops/don_rac.py:670–689`. Chốt `git worktree list` ở dòng 781 giữ worktree do chính ứng viên quản lý. `neo_may_chu` (542–563) so HEAD và ref của ứng viên với gương. Sau khi xét tuổi, danh sách giữ và sao lưu thay đổi của ứng viên nếu có, dòng 810 gọi `go_clone`. Cả lớp đường gọi thẳng thiếu chốt giữ một ứng viên đang làm nguồn cho kho khác qua Git alternates. Chốt `nguon_chung` và trạng thái `may.nguon_chung` chỉ nằm ở bộ bọc (`boc.py:164–190`). Clone mượn có thể nằm trong gốc đã khai và được giữ vì còn việc, nên tác động tồn tại ngay cả khi có thể nhìn thấy cả hai clone. B cũng thiếu chốt này. Trên Linux, B vốn gỡ được nguồn. Trên Windows, T gỡ được các đối tượng chỉ đọc vốn làm B dừng. Đây là tác động của việc mở đường gỡ trên máy chủ kho.

**Tái hiện bằng lời, KHÔNG ĐO ĐƯỢC đầu cuối trong lượt này.** Trên NTFS, có một clone nguồn với các đối tượng Git rời chỉ đọc và một clone mượn tạo bằng `git clone --shared`. Cho clone mượn giữ một commit cục bộ có cha chỉ còn trong kho nguồn, rồi đưa các ref của kho nguồn về các commit đã có trên máy chủ. Commit cha có thể còn dưới dạng đối tượng rời trong kho nguồn dù các ref ở đó đã thôi trỏ tới nó. Để kho nguồn sạch, đủ tuổi, qua các chốt D8 và giữ clone mượn. Gọi thẳng `may --ap-dung` trên Windows. Theo mã T, kho nguồn được gỡ và có thể được ghi `da_lam`. Sau đó Git ở clone mượn không đọc được commit cha, làm gián đoạn việc đang làm. Nếu đối tượng đó chưa lên máy chủ và chỉ còn ở nguồn, fetch không khôi phục được. Bản sao lưu thay đổi chưa commit của nguồn không lưu kho đối tượng Git. Phép đọc trên bản sao rời của reviewer xác nhận một clone `--shared` có thể có 0 đối tượng cục bộ mà vẫn đọc được HEAD nhờ alternate. Số đo DESKTOP xác nhận T gỡ được các đối tượng chỉ đọc. Hai phép ấy không thay cho ca đầu cuối.

Vá theo lớp ở bước lập và duyệt tập ứng viên trước khi gỡ. Trong các gốc quản lý, thu thập và chuẩn hóa dependency vào kho đối tượng, kể cả đường dẫn alternates tương đối và chuỗi mượn qua trung gian. Giữ nguồn còn được dùng, kể cả khi kho mượn bị giữ hoặc không đủ điều kiện dọn, và giữ ứng viên liên quan khi không xác minh được dependency cần thiết. Ghi rõ phạm vi kiểm kê cho kho ngoài các gốc khai báo. Khóa bằng ca nguồn đủ D8 và clone mượn còn đối tượng cần đọc sau lượt gỡ. Phần sửa bộ bọc vẫn thuộc #1997.

## BẢNG LỚP

| class_slug | Finding | Trạng thái và phạm vi đã quét |
|---|---|---|
| `mo-ta-ngoai-le-bo-boc` | F01 P3 | Mở. Mục tiêu, lời khai cả lượt, lần quét riêng, dạng đường dẫn lỗi đổi tên và cờ hardlink. |
| `quet-lai-cay-sau-moi-tep-chi-doc` | F02 P3 | Mở. Vòng `rmtree`, bước đếm một lần, tập tên đã thử, Windows thật và các caller còn lại. |
| `kho-muon-doi-tuong-khong-duoc-giu` | F03 P2 | Mở. Đã rà clone thường và clone có worktree, gương và refs, sao lưu, luồng gọi thẳng và chốt nguồn trong bộ bọc. Hai lần kế thừa theo đặc tả. Đây là lần thứ ba tính theo Q4, cần checkpoint xét lại cách làm trước vòng vá. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | — | Không mở lại. `lstat`, `is_dir`, `resolve`, nhận diện `.git`, biên nhận và ứng viên đứng sau. API đường dẫn có thể trả False với một số lỗi tra cứu đã bị nuốt ngay trong API. Ca tiêm lỗi kiểm đúng trường hợp API ném lỗi. |
| `xoa-tac-dong-dich-lien-ket` | — | Không mở lại. Symlink và junction đầu vào, lọc thư mục con, mở handle ở tên lá, hardlink ngoài, tên ngoài tiền tố và giới hạn thay đồng thời thư mục cha. |
| `nghiem-thu-khong-phu-tung-chot` | — | Không mở lại. Các đột biến nhắm đích bị giết đúng chốt. Độ phủ Windows thật của A3 và cổng M3 được ghi riêng. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Không mở lại. Chốt sao lưu và đọc lại dữ liệu chưa commit của ứng viên vẫn đứng trước `go_clone`. F03 thuộc dependency kho đối tượng của clone khác. |

## BẢNG SĂN

Các lệnh dùng `TMPDIR="$PWD/tmp"`. `C="$TMPDIR/review-ma-1"` là clone `--shared` đã checkout detached exact T. B và T trong bảng là hai OID đầy đủ ở đầu tệp. Các ca có stdout rỗng khi đạt, dòng `rc=` là mã thoát do shell in.

| Hướng | Lệnh | Đầu ra thật |
|---|---|---|
| OID, băm, mode, cây | `git -C cay-kho rev-list --parents -n 1 HEAD`, `sha256sum wp2100-r5.md noi-dung-r5.patch`, `bash a1.sh "$PWD/cay-kho" "$B" "$T" "$PWD/noi-dung-r5.patch"` | HEAD và cha như trên, hai băm khớp. `A1 DAT 71d03c9fa6cdb0ada0faaf7e26a81e823ca2e94a`, rc 0. |
| Symlink ngay gốc clone | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m12b_symlink_ra_ngoai`, đọc dòng `theo_symlink` ở `tmp/ra.jsonl` | `m12b_symlink_ra_ngoai rc=0`. Đột biến `GIET` với `gỡ đích symlink ngoài gốc`. |
| Junction và lỗi từng mục | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m12m_lien_ket_va_muc_khong_doc_duoc`, đọc `theo_junction` và `quet_*` | Ca rc 0. Bốn đột biến `GIET`. `quet_mat_loi_goc` hiện `'ma': 'D8.doc', 'ban_va': None, 'ghi_chu': ''` và `z_dat` vẫn có `'trang_thai': 'da_lam'`. |
| Biên tên, nhánh POSIX và lỗi gỡ gốc | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m14d_go_clone_xoa_dung_ten_dang_chan`, đọc `chi_doc_bo_duoi_p`, `chi_doc_ca_linux`, `chi_doc_mat_loi_goc` | Ca rc 0. Ba `GIET` với `ngoài clone`, `posix không ném nguyên`, `mất lỗi gốc hay __cause__: FileNotFoundError(2, 'No such file') cause=None`. |
| Tên lặp, giới hạn thử và phép đếm | Đọc `chi_doc_chi_nho_gan_nhat`, `chi_doc_bo_gioi_han`, `chi_doc_dem_qua_junction`, `chi_doc_dem_nem_loi_lstat` ở `tmp/ra.jsonl` | Bốn `GIET` với `gọi 11/3`, `gọi 11/5`, `junction c7: gọi 6/3`, `junction c8: gọi 1/3` và `lstat giả`. |
| Cờ Win32 và vòng đời handle | `python3 -B "$C/ops/don_rac_test.py" --mot-ca m14e_xoa_chi_doc_khong_doi_thuoc_tinh`, đọc ba đột biến của ca | Ca rc 0. Ba `GIET`, gồm `sai đối số xoá hay đóng handle: [(42, 21, 3, 4)] [42]` và danh sách đóng handle `[]` khi xóa thất bại và bỏ `finally`. |
| Sao lưu, đọc lại, chốt trước gỡ | `python3 -B "$C/ops/don_rac_test.py" --mot-ca` cho `m14_sao_luu_phuc_hoi_du`, `m14b_sao_luu_trong_dich`, `m14c_doc_lai_lech_thi_giu` | rc `0/0/0`, stdout rỗng. |
| Kho phụ thuộc đối tượng | `git -C "$C" count-objects -v`, `git -C "$C" cat-file -t HEAD`, `rg -n 'alternates\|GIT_ALTERNATE_OBJECT_DIRECTORIES\|may.nguon_chung' cay-kho/ops/don_rac.py boc.py` | `count: 0`, `in-pack: 0`, có `alternate: /dev/shm/rvm2/sb/cay-kho/.git/objects`. `commit`, rc 0. Ba kết quả tìm đều ở `boc.py:165,176,190`. |
| Hardlink và chi phí gỡ ngoài fixture Linux | `cat so-sanh-windows.jsonl` | Dòng T với 2.000 tệp có `"giay": 18.99, "go_het": true, "loi": null, "ngoai_con_co_chi_doc": true, "ngoai_nguyen": true`. |
| Kiểm rẻ và đăng ký CI | `git -C cay-kho diff --check "$B" "$T"`, `python3 -B -m ruff check --no-cache --select F "$C/ops/don_rac.py" "$C/ops/don_rac_test.py"`, `PATH="$TMPDIR/khong-co-git" "$PYTHON_ABS" -B "$C/ops/don_rac_test.py" --mot-ca ci1_mau_dang_ky_duong_va_am` | rc `0/0/0`. Ruff 0.17.8 in `All checks passed!`. `ci1_rc=0`, stdout ca rỗng. |

**KHÔNG ĐO ĐƯỢC** bằng ca sẵn có. Việc đổi mục thành junction sau `lstat` nhưng trước `resolve`, hoặc đổi thư mục cha giữa `rmtree` và mở handle, cần kịch bản thay cây đồng thời. `go_clone` kiểm tiền tố tên do `rmtree` sinh, còn `OPEN_REPARSE_POINT` bảo vệ tên lá. Khe thư mục cha ở Windows đã được khai ở Giới hạn đã biết. Lỗi quét chính gốc, lỗi sau khi nhận ứng viên, đường dài, filesystem cũ và xóa dở thuộc các giới hạn đã nêu. Trên POSIX, `go_clone` gọi `rmtree` cũ rồi ném nguyên lỗi quyền nếu gặp. Thay đổi thấy được trên Linux nằm ở biên nhận lỗi từng ứng viên và việc tiếp tục xử lý theo G6.

## BẢNG ĐO

| Phép | Nền và đầu vào | Kết quả |
|---|---|---|
| Exact A1 và diff | B, T, SHA-256 bản vá và đặc tả | Đạt. Hai tệp mode 100644 kiểm trong A1. Numstat `+69/-5` và `+239/-1`. |
| Ca nhắm đích | Ubuntu 24.04.5 x86-64, Python 3.13.18, Git 2.43.0, exact T | 7/7 rc 0. Junction và Win32 được giả lập trong các nhánh liên quan trên Linux. |
| Đột biến nhắm đích | `python3 -B manh.py "$C" "$TMPDIR/ra.jsonl" m12m,m14,chi_doc,theo_,quet_`, 4 luồng | rc 0, 14 giây. 6 ca gốc rc 0 và 20/20 `GIET`, trùng kết quả theo ID với lượt blocked. Dòng `["XONG", 98, 7, 265, 14]` in quy mô bộ đầy đủ. |
| DESKTOP · 30 tệp | 32 đối tượng chỉ đọc | B 0,004 s, bộ bọc 0,032 s, T 0,119 s. |
| DESKTOP · 300 tệp | 302 đối tượng chỉ đọc | B 0,004 s, bộ bọc 0,315 s, T 1,167 s. |
| DESKTOP · 2.000 tệp | 2.002 đối tượng chỉ đọc | B 0,005 s, bộ bọc 2,672 s, T 18,990 s. |
| Bộ đầy đủ, selftest, CI, audit đột biến đầy đủ | Exact T | `not_run` theo ADR-0072 Q1. |

Benchmark DESKTOP là số đo được giao, chạy đường xóa trực tiếp trên fixture của `so-sanh-windows.py`. Cả ba cỡ đều cho B dừng với `PermissionError winerror=5`, bộ bọc và T gỡ hết. Cả ba cách giữ nội dung hardlink ngoài, B và T giữ cờ, bộ bọc bỏ cờ. Số đo không gồm bước nhận ứng viên, D8, sao lưu và các clone sau trong cả lượt `may`.

## CHỐT WINDOWS

ADR-0060 M3, exact `B..T`. Bước 1 không khớp vì hai tệp mã ở `ops/` nằm trong write set thi công. Bước 2 khớp vì đặc tả có `windows: required` và dòng thêm ở `ops/don_rac.py` chứa `os.name`, `os.sep`. Dừng phân loại tại bước 2. `packet_loop._phan_loai_windows(Path("cay-kho").resolve(), B, T, Path("wp2100-r5.md").read_bytes())` in `required`, rc 0.

M3(a) chưa xanh. Bằng chứng A3 từ ASUS-LAPTOP báo `cach_ly DAT`, `ten_may=khop`, `m14d=0`, `m14e=0` với hai blob T. Pha đầu cuối dùng bộ kiểm ghép đã khai và có đủ ba ca mỗi bên. Theo thứ tự `m14/m12b/m12m`, kết quả B là `3/0/3`, kết quả với mã T là `0/0/0`. `m14` ở B ghi `winerror=5`; rc của `m12m` ở B không cô lập nguyên nhân junction. Các OID cây/commit Windows thuộc lượt trước đóng băng, và bộ kiểm nền nguyên trạng có lỗi setup đã khai. A3 theo blob và benchmark DESKTOP cung cấp chứng cứ mục tiêu, còn cặp lượt đủ mọi ID bắt buộc trên exact SHA cho M3(a) vẫn thiếu. Dừng tại (a), chưa đánh giá (b), (c). Quyết định cổng Windows thuộc chủ kho và phải neo SHA tương ứng.

## GHI NHẬN

- Reviewer OpenAI Codex, GPT-6, Codex CLI trong sandbox Linux, vận hành offline. Executor Antigravity, điều phối Claude. Lượt blocked trước là lỗi giao kho đối tượng. A1 lần này đồng nhất exact T với cây dựng lại của lượt ấy. Tôi giữ F01, F02 và hai slug cũ sau khi đối chiếu lại, chạy lại cả nhóm nhắm đích và mở F03 theo lớp kế thừa. Đây là bản ghi ma/1 với `doi_chieu` rỗng.
- Kho giao được dùng chỉ đọc và worktree sạch. Không dùng mạng, GitHub hoặc push. Clone và nhật ký phép chạy dùng khoảng 444 MiB trong thư mục tạm của sandbox. A1 dùng `/tmp` theo cách ly môi trường đã nêu trong lệnh.
- `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json` rc 0, in `kiem-verdict HỢP LỆ: wp2100 ma-1 ket_luan=changes_requested`. `cmp ma-1.json /dev/shm/rvm2/runs2/22bb4faa/ket-qua.json` rc 0.
