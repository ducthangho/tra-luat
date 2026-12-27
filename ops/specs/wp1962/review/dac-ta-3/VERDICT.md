verdict: changes_requested
reviewed_sha: fd898480263cb29ec7af0fe4264583fe39485eee
spec_sha256: a13eedac9407c8e5b7717f99ab9b004eedab7a62610215f065f758e1f9d5b75f

Đối tượng review đặc tả lượt 3, Codex GPT độc lập (`openai_codex / codex_cli / machine`), Linux ngoại tuyến. HEAD, băm tệp và băm blob đặc tả trùng nhau. Bản vá và bộ đo tay khớp SHA-256 đã khai. Tree của commit đặc tả: `0aed03df8ce0a9d2170d0d7257c7110736c872f7`.

## Kết luận tạm trước bộ đầy đủ

`changes_requested`. Cần chứng minh lượt A3 chặn việc tiến trình Python trên Windows chọn `gh.exe` thật bên ngoài fixture. Đặt canary đầu PATH và bác giao thức của Git chưa xác nhận đường gọi `gh` trần. A1 đã phân biệt cây đúng, cây sai nội dung và sai mode. Phép đo đích đạt 39/39 và đo tay đạt 13/13. Ghi nhận này có trước bốn mảnh đầy đủ.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding cũ | Lớp | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `phan-giai-lenh-gia` | VÁ HỜ | `probe.py direct`: `z01` trên T chạy 3.399 Git đã ghim và 0 Git trần. `probe.py tools`: cả hai stub mất ngay giữa một lần gọi đều làm T dừng. Nền B vẫn gọi canary `gh` khi stub không thực thi được. A3 chưa chứng minh được Python Windows chọn đúng canary của A3. Đột biến riêng còn cho `x20` rc 0 dù đã gọi thêm lệnh sau khi phát hiện thiếu stub. |
| F05 | `nhan-dang-loi-windows-m14` | ĐÃ VÁ THẬT | `a3.py`: cùng WinError 5, tệp thường chỉ đọc trong đối tượng Git được nhận, đường `.git/objects/../../moi.txt` và tệp ghi được bị bác. `do-tay.py`: 13/13, thiếu tên tệp vẫn là chốt đỏ. Lặp dưới thư mục `O'Neil` vẫn nhận đúng đối tượng chỉ đọc. Mã dùng ngoại lệ trực tiếp và không phụ thuộc nháy của chuỗi biên nhận. |
| F08 | `a1-chap-nhan-mode-sai-cua-nen` | ĐÃ VÁ THẬT | Khối A1 gốc in `A1 DAT` cho cặp đúng, `A1 DO` cho T mode 100755 và không in phán quyết khi B mode 100755 (rc 1). Hành vi cuối khớp quy ước A1 về nền sai. |

Đóng 2/3 lớp còn mở ở lượt 2. Kết luận có 2 P2 và 1 P3 còn mở. Các lớp đóng ở r2 được kiểm lại ở các mục đo bên dưới.

## BẢNG LỚP

| class_slug | Finding hiện tại | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| `phan-giai-lenh-gia` | F01 | mở | P2 |
| `nhan-dang-loi-windows-m14` | | đóng | |
| `a1-chap-nhan-mode-sai-cua-nen` | | đóng | |
| `mo-ta-do-tay-a2` | F09 | mở | P3 |
| `khoi-dong-khi-thieu-git` | F10 | mở | P2 |

Lịch sử đóng trước lượt 3: `khong-do-duoc-qua-luot-day-du`, `mat-tin-hieu-m14-truoc-bien-nhan`, `bang-chung-windows-ghep-cap`, `mo-ta-dau-ra-chi-ca`, `pham-vi-nhom-14-ca`. Bảng của biên nhận Q5 gồm finding hiện tại và finding thuộc lượt liền trước.

## FINDING

### F01 · P2 · phan-giai-lenh-gia

**A3, cách ly lượt B.** Đặc tả yêu cầu `gh` vô hại đứng đầu PATH và đòi `git ls-remote` thất bại. Kiểm Git không kiểm executable của `gh`. Trên Windows, tên trần trong `subprocess.Popen` đi qua CreateProcess. Thư mục chứa executable tiến trình gọi và các vị trí tìm kiếm trước PATH có thể thắng canary. B không ghim `gh` khi khởi động `don_rac.py`. Bỏ biến token cũng không làm mất đăng nhập từ cấu hình người dùng nếu CLI thật được chọn. Nhật ký ASUS ghi một dòng `gh=...\gh.EXE`, kèm tuyên bố đã cách ly, thiếu đầu ra hoặc rc kiểm từ tiến trình Python con. Điều này đặc biệt quan trọng khi ca của nền đi qua bước dựng fixture, chẳng hạn với một bảng mã khác cp1258.

**Tái hiện ngoại tuyến.** `python3 -B .review1962/probe.py tools` bỏ bit thực thi của stub `gh` để mô phỏng B không chạy được stub trên Windows. Giữ `GIT_ALLOW_PROTOCOL=file`. Ca `n12` của B gọi canary ngoài fixture một lần với `GET` rồi đỏ rc 3 vì canary cố ý không trả JSON. T rc 0 và có 0 lần gọi canary. Đường chạy bình thường của `n12` thử đóng PR, nên nếu CLI thật có đăng nhập và nhận lệnh thay stub, lần đọc có thể kéo theo yêu cầu ghi. Cách chọn executable Windows, hồ sơ đăng nhập và hành vi API thật **KHÔNG ĐO ĐƯỢC**. Đối chứng bản địa có thể dùng hai canary vô hại với kết quả phân biệt, một ở thư mục chứa Python thử nghiệm và một ở PATH, rồi gọi tên trần từ cùng kiểu tiến trình con như B. Không cần dùng CLI có đăng nhập để tái hiện.

**G3, ca canh dừng quá muộn.** `x20` chốt thông điệp 97 và số biên nhận. File `nk` chỉ quan sát lệnh lạ trên Linux, còn `hostname.exe` trên Windows không ghi dấu tương đương. Ca cũng không kiểm trạng thái giả sau lỗi. `python3 -B .review1962/x20.py` tạo bản sao có đúng một thay đổi: sau khi phát hiện thiếu Git, gọi thêm stub `gh` của fixture rồi mới thoát 97. `x20` vẫn rc 0. Đo trực tiếp cùng bản sao thấy `['GET repos/o/r']` sau thời điểm phát hiện thiếu, 0 biên nhận và vẫn có đúng thông điệp. Vì vậy, ca có thể báo bảo vệ đạt trong khi lệnh sau chốt đã chạy. Mã T nguyên bản dùng `os._exit(97)` và dừng ngay trong bốn đối chứng tự xóa stub.

**Quét cả lớp.** T đưa lệnh `git`, `gh` và `git apply` của `don_rac.py` cùng các lời gọi nội tiến trình của `lease_publish` qua `Popen`. Cả nhánh `runpy` và `chen` đều cài hook trước khi nạp runtime. `z01` đo 0 Git trần ở T, kể cả `lease_publish`. `d58e` chỉ nhập hàm thuần. `g` và stub Git dùng Git đã chọn bằng đường dẫn tuyệt đối trên fixture. `c22` gọi cổng D5 ở tiến trình riêng và còn giải Git trần, thấy đúng ba lời gọi cục bộ trên cả B và T. Tuyến này có sẵn ở B và không chạy `don_rac.py`. `l02` chạy Bash với Python giả, `l03` chỉ thử chế độ in khi có PowerShell. Không thấy đường nguyên bản nào trong T đưa lời gọi hiện có của `don_rac.py` ra `gh` thật.

**Vá theo lớp.** Dùng cùng một quy tắc cách ly cho runner A3 và kiểm canary của G3. Chạy B trong môi trường chặn đường mạng, với profile và cấu hình `gh` riêng trống. Đo từ chính Python dùng cho B rằng tên trần đến canary thực thi, báo lỗi trước khi chạy ca nếu phép đo không khớp và lưu cả mã thoát. Với Git, ghim cửa vào fixture và chỉ chấp nhận dấu hiệu rõ rằng giao thức ngoài `file` bị chặn. Cho cả hai canary ghi dấu trên Windows. Trong `x20`, chụp log lệnh, refs và biên nhận tại điểm phát hiện stub thiếu, rồi đối chiếu sau khi thoát để phân biệt thao tác hợp lệ trước đó với thao tác chạy muộn. Ví dụ chốt cho nhánh mất Git ngay ở lần gọi đầu:

```python
before = list(k.doc()["log"])
(k.bin / "git").unlink()
with assert_missing_stub("git"):
    k.chay("nhanh")
bang(k.doc()["log"] == before, "vẫn gọi gh sau khi phát hiện thiếu git")
```

### F09 · P3 · mo-ta-do-tay-a2

A2 nói phép đo tay tiêm bảy kiểu gỡ hỏng. `do-tay.py` chạy sáu lỗi gỡ qua `shutil.rmtree` và một đối chứng `Dung(4)` dừng trước biên nhận. Lệnh thật in đủ 13/13 theo cách đếm này. Sửa mô tả thành sáu lỗi gỡ và một lần dừng trước biên nhận để người đọc có thể đối chiếu từng dòng.

### F10 · P2 · khoi-dong-khi-thieu-git

**G2/G6.** `ops/don_rac_test.py:36` tính `os.path.abspath(shutil.which("git"))` khi nhập mô-đun. Nếu PATH không có Git, `which` trả `None` và cả CLI sập trước khi chọn ca hoặc in tổng. B vẫn chạy được ca tĩnh `ci1` mà không cần Git. T làm mất đường này và làm mất kết quả từng ca của lượt đầy đủ trong môi trường thiếu phụ thuộc.

**Tái hiện.** Lấy Python bằng đường dẫn tuyệt đối trước khi chỉnh PATH, rồi chạy `env PATH="$PWD/tmp" "$PY" -B <cây>/ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am`. B trả 0. T trả 1 và `TypeError: expected str, bytes or os.PathLike object, not NoneType`. Khi không đối số, B vẫn in bốn dòng tổng, với `CA: 4/95 dat` và `TONG: DO`. T sập ở cùng dòng và không in tổng. Đã quét các chỗ dùng `GIT_THAT`: hàm Git fixture, stub Git và hook của z01 đều có thể dùng một kết quả đã ghim sau khi giải được tên. Các ca tĩnh không cần kết quả đó.

**Vá theo lớp.** Giữ giá trị thiếu Git tại lúc nhập và báo lỗi ngay ở đường dựng fixture cần Git. Nhánh có Git vẫn ghim đường dẫn tuyệt đối trước khi chạy ca. Thử thay riêng phần ghim bên dưới trong bản sao rời, `ci1` thiếu Git trở lại rc 0.

```python
GIT_THAT = shutil.which("git")
if GIT_THAT is not None:
    GIT_THAT = os.path.abspath(GIT_THAT)
```

## BẢNG SĂN

Lệnh chạy ở gốc sandbox sau `source .review1962/env.sh`. Mọi temp vào `$PWD/tmp`. B và T dùng bản sao rời tại `.review1962/B` và `.review1962/T`. Shim `mktemp` giữ cả các clone tạm A1 trong sandbox vì khối A1 tự dùng `env -i`.

| Hướng | Lệnh | Đầu ra thực |
|---|---|---|
| Băm và nội dung đóng băng | `git -C cay-kho rev-parse HEAD`, `sha256sum cay-kho/ops/specs/wp1962-r3.md cay-kho/ops/specs/wp1962/{noi-dung-r3.patch,do-tay.py}` | HEAD `fd898480…`. SHA-256 `a13eedac…`, `9af7dd8a…`, `70569099…`. SHA-256 từ blob HEAD của spec trùng tệp. |
| A1, cây và mode | `bash .review1962/a1.sh` | Cây đúng ra `A1 DAT 9246af75…`. A1 bác blob sai (tree `aa719080…`), tệp ngoài phạm vi (tree `4f4b8c89…`) và T mode 100755 (tree `00443e11…`) với `A1 DO`. B mode 100755, kể cả khi T cũng 100755, rc 1 và không có dòng A1. |
| G1, đồng hồ và symlink | `python3 -B .review1962/probe.py gio` | Native: đích 100, symlink 200. Dự phòng: đích 300, symlink 200, `RuntimeError`. Nhóm Issue cộng 10 ca thêm: B rc 4 ở 24/24, T rc 0 ở 24/24 khi mô phỏng thiếu hỗ trợ đặt giờ. |
| G2, lời gọi nội tiến trình | `python3 -B .review1962/probe.py direct` | `z01`: B 1.549 trần + 1.850 ghim, T 0 trần + 3.399 ghim. `d58e` 0 tiến trình Git/gh ở cả hai. Các ca đều rc 0. |
| Đường D5 hiện hữu | `python3 -B .review1962/c22.py` | B và T đều rc 0, shim PATH thấy ba Git cục bộ: `rev-parse`, `log`, `merge-base`. |
| G2/G6, Git vắng trong PATH | `env PATH="$PWD/tmp" "$PY" -B <cây>/ops/don_rac_test.py --mot-ca ci1_mau_dang_ky_duong_va_am` | B rc 0. T rc 1, `TypeError` ngay khi nhập. Bản thử ghim có kiểm `None`: ci1 rc 0. |
| G3, stub mất và lượt B | `python3 -B .review1962/probe.py tools` | `x20` rc 0. Stub tự mất sau lần gọi đầu: cả bốn tổ hợp gh/git × có/không `chen` dừng với tên stub thiếu, 0 biên nhận. Ép stub B không thực thi: B nhận canary gh 1 lần rồi rc 3, T 0 lần và rc 0. |
| G3, độ nhạy của ca canh | `python3 -B .review1962/x20.py` | `mutated x20 0 ''`, mặc dù `unexpected fake gh calls ['GET repos/o/r']`, vẫn 0 biên nhận. |
| G4, bảng mã | `python3 -B .review1962/probe.py ma` | cp1258 ném `UnicodeEncodeError` khi mã hóa stub T. Mô phỏng khởi động lại nhận `PYTHONUTF8=1`, trả nguyên rc 5. Tool con rc 0 có `PYTHONUTF8` vắng. |
| G5/G6, mã và mẫu số | `python3 -B .review1962/probe.py score` | 1314: một ca rc 5, `--chi-ca` rc 0 với 1/1 và không có `TONG`, đủ rc 1 với 1/2 và `TONG: DO`. WinError 5: một ca rc 4, cả hai lượt tổng rc 1, 1/2. |
| G7, sao lưu và byte | `python3 -B .review1962/probe.py newline` | B/T m14 và m16 gốc đều rc 0. Ép CRLF ở `du_lieu.txt`: B rc 3 `gói thiếu dữ liệu`, T rc 0. |
| A2, đột biến đúng đích | `python3 -B manh.py cay-T <i> 4 "$(cat .review1962/dich-prefix)"`, `i=0..3` | 10/10 + 10/10 + 10/10 + 9/9. Tập chọn từ các tuple có đích bắt đầu `m1` hoặc `k03`. |
| A2, đo tay | `python3 -B cay-kho/ops/specs/wp1962/do-tay.py cay-T` | rc 0, `DO TAY: 13/13`. Bỏ hook `z01` ra rc 4 `FileNotFoundError: 'git'`. Dừng trước biên nhận ra rc 3. |
| A3, đối chứng kết quả | `python3 -B .review1962/a3.py` | Nhật ký ASUS và đối tượng chỉ đọc WinError 5 qua vị từ kết quả. Đối tượng ghi được, WinError 32, đường vòng qua `..`, tệp ngoài, thiếu tên, thiếu mục biên nhận, 97 xanh, skip và thiếu ID đều bị bác. Chạy lại với TMPDIR có dấu nháy đơn vẫn cho cùng phân loại. |
| A3, tập ID và phân loại | `python3 -B .review1962/probe.py data` | B có 95 ID `{4:90, 0:5}`. T có 97 ID `{0:96, 3:1}`. ID khớp bộ đăng ký và có dòng lỗi cho mọi rc khác 0. Một HEAD, hai tree. M3 `required` cả khi bỏ dòng khai, M9 `True`. |

## BẢNG ĐO

| Điều | Đối chiếu bản vá và số đo |
|---|---|
| G1 | `dat_gio` giữ `follow_symlinks=False` trên nền hỗ trợ, dùng `utime` thường cho tệp thường và bác symlink ở nhánh dự phòng. Lời gọi đặt giờ clone gốc trong `dung_may` vẫn áp cho thư mục vừa tạo như B. Nhánh thiếu hỗ trợ được mô phỏng trên Linux. Junction và cuộc đua đổi loại đường dẫn **KHÔNG ĐO ĐƯỢC**. |
| G2 | `Kho.chay` cài hook tại biên `subprocess.Popen`. Hook thay tên trần bằng Python và stub tuyệt đối, rồi mới nạp runtime. Trên Windows stub Git dùng `subprocess.run` đợi Git thật đã ghim, trên Linux giữ `execv`. `z01` dùng hook riêng ghim bao gồm mô-đun nạp sau, với `ENV_GIT` và PATH chỉ có thư mục fixture. Gh trần bị cấm tại hook. Khởi động khi Git vắng xem F10. |
| G3 | Hook kiểm `isfile` trước từng lời gọi, dùng `os._exit(97)`. `Kho.chay` nhận mã 97 và ném `RuntimeError`. `x20` chạy đủ 2 tên × 2 thời điểm × 2 chế độ `chen`, kiểm tên canary trần với lời gọi tuyệt đối. Mức quan sát lệnh chạy muộn chưa đủ, xem F01. |
| G4 | Trên Windows, bộ kiểm chạy lại khi UTF-8 mode tắt và chuyển nguyên rc. Tool con bỏ `PYTHONUTF8`. `z01` và mã chạy nội tiến trình dùng bảng mã của bộ kiểm. Đã đo nhánh chuyển env bằng mô phỏng và đối chiếu chứng cứ cp1258 trên ASUS. |
| G5 | Chỉ `winerror == 1314` từ lời gọi `symlink_to` trong m12b đổi sang rc 5. `--chi-ca` trừ khỏi mẫu số. Đủ giữ trong mẫu số và ra đỏ. Lỗi khác rc 4. `phan_hang` không tính mã 5 là giết. |
| G6 | Đủ 97 ID đăng ký, `--chi-ca` bỏ đột biến, in từng mã khác 0 có ngoặc vuông rồi `CA:`. Mẫu CI đòi cả bốn dòng tổng có kết quả dương, nên đầu ra này không qua. Trên Linux, lượt `--chi-ca` toàn bộ in duy nhất `CA: 97/97 dat` và trả rc 0. Nhánh không đối số giữ cấu trúc tổng và tập đột biến của B khi có Git. Xem F10 cho trường hợp Git vắng. |
| G7 | m16 chỉ đổi đầu vào thành byte LF. Vẫn đòi thư mục t1 biến mất, tar chứa đúng `b"quy\n"`, t2 được giữ với `D8.dau`. m14 giữ yêu cầu của B về rc 0, mục `da_lam`, clone biến mất, `ban_va`, phục hồi đúng từng byte và đủ bốn tên manifest. T đòi đúng một mục clone và kiểm biên nhận trước. Thiếu biên nhận do `Dung(4)` hoặc thiếu mục `thu_muc` trong biên nhận trả chốt rc 3. Crash vô can qua kiểm traceback của `Kho.chay` giữ rc 4 như B. Định danh WinError lấy từ ngoại lệ rmtree, chuẩn hóa đường dẫn đích và xem tệp thường chỉ đọc. |

**A1.** B của bản sao là `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`. T là `a6ce55fba7818aa86d9a10e6c702a25472e53f50`, tree `9246af7537b92125bb99eebbb08c5bfebf27db2e`. So sánh từ B trực tiếp tới T, qua hai commit dựng T ở bộ bàn giao. Blob bộ kiểm lần lượt `f41f2553f40b409da08eef2f4dd59badcdda636e` và `1b774c4d88536fd60f5131777c7a1b97dbd5d42b`, mode 100644. Hai cây cùng giữ runtime `d1afb9df86cf933cf8b1c5ce617ee1744857fa1a`. Lệnh A1 đo toàn tree, nên bắt cả thay đổi ngoài tệp được đóng băng.

**A2.** B có 95 ca, T có 97 sau khi thêm x20/x21. So tuple bằng Python: 246 đột biến chính và 7 tự kiểm đều y hệt B. Đột biến đích 39/39 được giết đúng hạng, đo tay 13/13. Ruff 0.17.8, đúng ghim CI, chạy `python3 -B -m ruff check --no-cache --select F .review1962/T/ops/don_rac_test.py`: rc 0 và `All checks passed!`. `git -C .review1962/T diff --check 34c83847 HEAD`: rc 0. `scripts/tl.py --selftest` không chạy theo chỉ thị lượt review. CI PR, connector và `full_mutant_audit` ngoài bản sao **KHÔNG ĐO ĐƯỢC**.

**Hiệu chỉnh môi trường đo A2.** Lượt đầy đủ đầu tiên cho 97/97 ca, 245/246 đột biến chính và 7/7 tự kiểm. Tôi đặt `GIT_NO_REPLACE_OBJECTS=1` trong môi trường chung, làm Git bỏ qua replace refs mà y04 cần. Đo riêng đột biến `tuoi_doc_qua_replace` có biến cho `SONG_SOT` (0/1). Bỏ biến cho kết quả giết đúng (1/1). Bốn mảnh được chạy lại với biến này vắng. Chốt A1 tiếp tục dùng biến trong khối A1 gốc. Đọc số từ `XONG`. `manh.py` vẫn có thể trả rc 0 khi một đột biến sống.

Bốn mảnh chạy song song bằng `python3 -B manh.py .review1962/T <i> 4`. Tổng Linux **97/97 ca, 246/246 đột biến giết đúng hạng, 7/7 tự kiểm đúng hạng**.

| Mảnh | Ca | Đột biến chính | Tự kiểm | rc |
|---|---|---|---|---|
| 0 | 25/25 | 61/61 | 2/2 | 0 |
| 1 | 24/24 | 62/62 | 2/2 | 0 |
| 2 | 24/24 | 62/62 | 1/1 | 0 |
| 3 | 24/24 | 61/61 | 2/2 | 0 |

**A3.** Mẫu kết quả mô phỏng bác đúng các kết quả khác dù số ca đỏ vẫn bằng một. Hợp lý để giữ m14 đỏ và chuyển sửa runtime sang #2039. A3 nêu rõ số ca và mã thoát, #2039 đòi m14 xanh trên Windows thật, #1997 vẫn giữ các lỗi Windows còn lại. Nhật ký #2039 mô tả cùng triệu chứng ở blob cũ `b168b3fa`. Số của r3 neo `d1afb9df`. Chạy A3 đầy đủ cần chứng minh cách ly riêng theo F01.

| Nhóm 14 ca của Issue #1962 | Kết quả đối chiếu |
|---|---|
| `m12`, `m12b`, `m13`, `m13b`–`m13f`, `m14b`, `m14c`, `m16b`, `k03` | 12/12 rc 0 trong log T. Tập lịch sử khớp Issue. Các ID thêm `m12c`–`m12l` cũng rc 0 trong log T, ngoài nhóm 14. |
| `m16` | Log T rc 0. Đối chứng CRLF trên Linux làm B rc 3 và T rc 0. Mốc lịch sử “đạt ngay” và lượt riêng trước G7 **KHÔNG ĐO ĐƯỢC** từ log r3. |
| `m14` | Log T rc 3, runtime rc 4, mục `loi`, WinError 5 và định danh tệp chỉ đọc thuộc `.git/objects`. Không có skip. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp làn lưu trữ M8. Diff thực thi sửa một tệp mã ở `ops/`.
2. M3 bước 2 khớp. Có dòng thêm `os.name`, `subprocess`, `encoding=` và đặc tả khai `windows: required`. Classifier trả **required**. Áp ADR-0060 theo mặc định ADR-0062 N1. Không xét nhánh miễn tài liệu hoặc unknown.
3. M3(a) **chưa xanh**. Nhật ký nêu cùng một lệnh trên ASUS, Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5, cp1258. B có 5/95 ca rc 0 và 90 lỗi setup mã hóa. T có 96/97 rc 0, m14 rc 3, 0 ca rc 5. Hai tree và hai cặp blob khớp bản sao review. Nhật ký không có commit T riêng và không in phép tự kiểm cách ly hay mã thoát của phép ấy. Đây là số đo nội dung trước T chính thức.
4. Vì (a) chưa đạt, không nâng trạng thái. Để đối chiếu (b), ID m14 có trong tập đỏ B, ở B là lỗi setup. Ở (c), m14 thuộc write set, nên chủ kho có quyền quyết hoặc miễn trên đúng H. A3 mô tả một kết quả dự kiến, không miễn M3. Windows native, quyền symlink và cách ly Windows **KHÔNG ĐO ĐƯỢC** tại đây.

## GHI NHẬN

- Classifier của lease trả `sensitive`. Diff thực từ B đến T là một tệp `ops/don_rac_test.py`, +168/-18, trong trần sensitive ADR-0053 (6 tệp, 450 dòng thêm), cũng trong trần dự phòng 3 tệp và 300 dòng thêm. Các OID ADR-0053, ADR-0055 chứa ADR tương ứng, cha thứ nhất chưa có và cả hai nằm trên first-parent của `origin/master` cục bộ. Ref từ xa hiện thời **KHÔNG ĐO ĐƯỢC**. ADR-0069 đã land ở `60a72f9` và có dòng khai. Theo Q2, trần thấp hơn là 5 vòng mã, 5 lời gọi Codex mã, 2 lời gọi Codex đặc tả trên mỗi revision và 3 revision đặc tả theo đường thường. Hồ sơ có một lượt trên mỗi r1, r2, r3. Lượt này phát sinh từ đổi nội dung theo ADR-0052. Bộ đếm state thật **KHÔNG ĐO ĐƯỢC**.
- `phan-giai-lenh-gia` xuất hiện ở cả ba lượt. Theo ADR-0068 Q1.7 và ADR-0069 Q4, phiên giữ packet phải dừng vá và xét lại cách làm, ghi mục `xet_lai_cach_lam` neo lượt này. Tỷ lệ đóng lớp 2/3 không xóa checkpoint lớp lặp. Với r3 đã dùng hết trục revision thường và còn việc P2, Q3 chỉ để đường r4 thu hẹp hoặc packet kế nhiệm tách việc, tùy stop condition ưu tiên của state. Không reset lớp khi đổi revision. Phiên review chỉ ghi kết quả, không thay quyền quyết của điều phối.
- Chỉ thị giao việc #1962 và yêu cầu quick fix tách #2039 có trong bản Issue cục bộ. Plan và approval băm #1506, lease, ủy quyền chính thức và duyệt H **KHÔNG ĐO ĐƯỢC**. Cổng cấp lease có `NGUOI_CO_THAM_QUYEN = ("ducthangho",)`. Giữ đường duyệt băm của chủ kho theo hồ sơ đầu vào, M7 duyệt H, M3/K6 quyết riêng. Write set không đổi lịch, chương trình dọn hay thẩm quyền. Nếu cách ly A3 không giữ được ranh giới fixture thì đánh giá E4 theo hiệu ứng thật.
- ADR-0070 quy định hai đợt dọn quanh nhả lease, sau merge. Packet không sửa các đường đó. Các hạn chế sẵn ở B và không xấu đi ở T gồm Git trần của tiến trình D5 ở c22, phụ thuộc Bash và l03 chỉ kiểm script tĩnh khi thiếu PowerShell. Linux không có `pwsh` trong lượt này.
- Tái hiện bằng clone rời `git clone --shared`, PATH chặn gh thật trong phép đo, Git chỉ cho giao thức file và temp dưới sandbox. Không gọi GitHub. Dữ liệu hỏng cần nhiều điều kiện đồng thời, kể cả tổ hợp junction, thuộc tính Windows và sự cố xoá dở bản địa, **KHÔNG ĐO ĐƯỢC**. Không dùng các tổ hợp ấy để quy lỗi cho T.

Hai checkout nguồn và hai bản sao rời sạch theo `git status --porcelain=v1`, HEAD còn khớp. Canary gh ngoài fixture không ghi lời gọi trong bộ đầy đủ. Tổng dung lượng sandbox tại lúc chốt khoảng 1,8 GB. `kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp1962/review/verdict_lop/dac_ta-2.json` và cùng lệnh với bản bàn giao đều rc 0, in `kiem-verdict HỢP LỆ: wp1962 dac_ta-3 ket_luan=changes_requested`. Hai bản JSON trùng byte.

KET_LUAN: changes_requested
