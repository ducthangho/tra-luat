verdict: changes_requested
reviewed_sha: d6227bdecc341e0bcc495a8cacac2613dc05e0a5
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: cc7495f4b1014714ae4968312318f5e65f681c4447d370c5e398b7df02eacbc4

reviewed_tree: 3f99dd3a8c7a54c38135df03b7727ec3574940f6  
base_tree: e3a7042475d7b72687480f7fbb84d30f308b4bde  
patch_sha256: 059ba98dbca62ba7e0cb42801b5148f6d8e474d36ed883a7efb48c8c7a8159aa

Packet `wp2244-p2c` r4 g1, lượt `ma/1`. Reviewer OpenAI Codex, họ GPT, shell cục bộ trong sandbox Linux, phiên độc lập với Executor Antigravity. Trong báo cáo này, “bọc” là `cay-kho/ops/don_rac_may_boc.py`, “lõi” là `cay-kho/ops/don_rac.py`, và “test” là `cay-kho/ops/don_rac_test.py`.

T có đúng một cha là B và A1 xác nhận toàn bộ cây T bằng B cộng bản vá đã duyệt. Băm đặc tả và bản vá khớp lời giao. Blob Git của đặc tả khớp lease (`d6bdd9b6bb42deb55cc1dcf1ee7b4ab7828286b3`). Hai blob đích và mode khớp A1. Blob lõi `2583802d1ca5891f94890b302071bc61483c93ee` giữ nguyên.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Trạng thái trong mã T |
|---|---|
| F01 | Đóng. Lõi 886–889 xác thực cây Git một lần. Lõi 924–939 gọi hook chung trước nhánh chạy khô hoặc sao lưu và gỡ, cho cả clone lẫn worktree. F08 nằm trong cách hook đọc cờ. |
| F02 | Đóng theo thu hẹp r4. Bọc 192–219 chỉ xét index và tệp theo dõi của ứng viên. Bọc 223–242 giữ tuyến liên kết và nguồn chung có sẵn. Không còn phép duyệt P3 xuyên junction. |
| F03 | Đóng. Lọc packet ở lõi 892–900 và kiểm tuổi ở 917–919 đứng trước hook. Bọc 194–197, 207–210, 235–240 để lỗi Git và lỗi thư mục tạm thoát lên lõi, còn `Giu` thành biên nhận giữ. |
| F04 | Đóng. Biên nhận P2 dùng biểu diễn danh sách tên ở bọc 219, cắt ghi chú ở 239. Tên con có LF hay byte do `os.fsdecode` trả về dạng surrogate được escape trong biểu diễn. |
| F05 | Đóng. Đối chứng theo packet của ca f thuộc phần đã rút. Ca h buộc rc 0 qua harness ở cả hai lượt, kiểm mọi ứng viên, kiểm mode trước/sau `chmod` và sau từng lượt trên Linux (test 3094–3097, 3110–3120). |
| F06 | Đóng theo mục sổ `so-thu-hep.yaml` và verdict đặc tả lượt 4. Chốt giữ cha vì mục lồng đã rút cả mã lẫn ca. Nhánh thư mục thường tiếp tục theo lõi 946–986. |
| F07 | Đóng. Bọc 206–210 dùng `HEAD --` cho cả hai diff. Ca h dựng clone sạch có tệp theo dõi tên `HEAD` và đòi gỡ hết ở lượt áp dụng. Đường sao lưu có sẵn được ghi ở mục ngoài ranh giới. |

Bản ghi máy `ma/1` có `doi_chieu: []` theo ADR-0069 Q5. Bảng trên đối chiếu lịch sử đặc tả F01–F07.

## FINDING

### F08 · P2 · `ban-sao-luu-khong-phuc-hoi-du` · Ranh giới (2), (3)

**T bỏ qua cờ `skip-worktree` còn lưu trong index của sparse checkout khi tệp đã xuất hiện lại trên đĩa.** Bọc 204 đọc cờ bằng `git ls-files -v -z` với cấu hình sparse của checkout đang bật. Git 2.43 đọc index qua `repo_read_index` và bỏ cờ `CE_SKIP_WORKTREE` trong bản index trong bộ nhớ cho mục mà nó thấy có mặt trên đĩa, trước khi `ls-files` in nhãn. Vì vậy bọc 205 có thể nhận `H` thay vì `S`. Lệnh tắt sparse ở bọc 206 chỉ được dùng khi dựng và so index tạm, sau lúc đọc cờ.

Xét một clone tới hạn và đã qua các chốt cũ, bật `core.sparseCheckout`, với một tệp ngoài vùng lấy về vẫn mang cờ `skip-worktree` trong index trên đĩa. Tệp được chép trở lại với đúng byte và mode của `HEAD`, rồi để quá hạn kiểm tuổi. Khi chạy T, mục ấy vắng khỏi tập cờ ở bọc 205 và cả hai diff đều không liệt kê tên nó. Các mục sparse còn vắng trên đĩa được loại đúng ở bọc 211. Khi đó P2 bỏ qua clone, lượt khô có thể ghi `se_lam` và lượt áp dụng có thể gỡ. Đặc tả 176–183 yêu cầu `giu/may.sua_bi_che` cho mục có cờ và hiện diện, kể cả khi khớp `HEAD`.

Đây là kết luận từ mã, chưa chạy ca mới. Đối chiếu tĩnh binary Git 2.43.0 tại máy: `cmd_ls_files` gọi đường đọc index ở địa chỉ tương đối `0xa561f`. Trong đường này, `clear_skip_worktree_from_present_files` đi qua `lstat` ở `0x2756f7` và xoá bit `0x40000000` trong bộ nhớ ở `0x275826` khi tệp hiện diện. Ca h chỉ dùng `update-index --skip-worktree` trên clone thường (test 3091–3092, 3103–3104), chưa đi qua chế độ sparse checkout. Cả clone và worktree dùng cùng phép đọc cờ qua hook 215–221. Hai nguồn giữ khác đã được quét: gitlink lấy theo mode `160000`, còn phép trừ hai diff theo tên chỉ bổ sung mục thật sự khác HEAD và không khôi phục được cờ trên tệp khớp HEAD.

Tiêu chí sửa là đọc được cờ lưu trong index của từng checkout trước khi Git chuẩn hoá cờ theo sự hiện diện của tệp, rồi áp ngoại lệ vắng trên đĩa sau đó. **CHỜ ĐIỀU PHỐI ĐO** clone và worktree sparse tới hạn có tệp ngoài vùng được chép lại nguyên vẹn, cùng đối chứng còn vắng, ở cả hai chế độ và so index trước/sau lượt khô.

## BẢNG LỚP

| `class_slug` | Trạng thái | Số lần trước → sau | Bề mặt đã quét |
|---|---|---:|---|
| `ban-sao-luu-khong-phuc-hoi-du` | F08 mở, P2 | 3 → 4 | Bốn nhánh giữ theo cờ, gitlink, hiệu hai diff và lọc vắng. Clone, worktree, đường sao lưu và gỡ. |
| `pham-vi-chot-giu-thu-muc` | Đóng | 4 → 4 | Điểm vào của ứng viên, liên kết, nguồn chung, phần sót, nhánh chờ và phạm vi lồng đã rút. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | Đóng | 4 → 4 | Lỗi đọc có sẵn, lỗi Git/index tạm, biên nhận `Giu` và thứ tự chốt. |
| `chay-kho-khong-co-bien-ghi-ro` | Đóng | 3 → 3 | Ghi chú tên tệp, ghi biên nhận, đường khô và vị trí `GIT_INDEX_FILE`. |
| `nghiem-thu-khong-phu-tung-chot` | Đóng | 3 → 3 | Ca h, ảnh cây, đối chứng xoá hết và sao lưu, đối chiếu ca cũ và đột biến. |
| `doi-so-git-mo-ho-giua-ref-va-duong-dan` | Đóng | 1 → 1 | Hai diff P2, tệp tên `HEAD`, đường sao lưu cũ. |

ADR-0068 Q1 và ADR-0069 Q4 ghi nhận lần xuất hiện thứ tư của lớp F08. Mục sổ ở `ho-so/` neo các lượt đặc tả trước. Lượt này cần mục `xet_lai_cach_lam` riêng neo `ma/1` do điều phối ghi trước vòng tiếp. Chưa chạm lần xuất hiện thứ năm.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| 1. Đồng nhất cây và giới hạn ghi | A1 dương/âm, mode hai blob, `git diff --name-status`. Write set đúng hai tệp lease. |
| 2. Phần sót và thứ tự ưu tiên | Bọc 223–239 ghi `may.phan_sot` sau liên kết, nguồn chung. Ca b có lỗi trước phần sót. Ca e đo khô và áp dụng. Ca a đo nguồn dùng chung. |
| 3. Thời điểm hook và loại checkout | Lõi 886–939 phân loại checkout, tuổi và neo trước hook. Ca d đo quyết định cũ, ca h có worktree chờ tới hạn và clone. |
| 4. Cờ Git, gitlink, sparse thật | Bọc 204–211 dùng nhãn chữ thường, `S`, mode `160000` và `lstat` với đối chứng tệp vắng. Git có thể bỏ `S` trước lúc in (F08). |
| 5. Dấu giờ và tập tên ở diff | Bọc 206–210 dựng lại HEAD, tắt fsmonitor và rename detection cho mục so tương ứng. Ca h có hai ứng viên cùng cỡ/cùng mtime và hai đối chứng staged add/rename. |
| 6. Phân giải đối số và tên bất thường | Hai diff có `HEAD --`, tên phân tách NUL và vào ghi chú dưới dạng biểu diễn danh sách. Ca h có tên `HEAD`. |
| 7. Lỗi Git, I/O và biên nhận giữa lượt | Bọc 194–203, 207–210 và lõi 1098–1112 đưa lỗi mới ra trước sao lưu ứng viên. Ca b xác nhận đường lỗi đọc cũ. **CHỜ ĐIỀU PHỐI ĐO** lỗi Git ở từng phép đọc và lỗi tạo/dọn index tạm, với ứng viên đối chứng đứng sau. |
| 8. Hiện vật, quyền và sao lưu | Ca h đối chiếu byte/loại/đích ở cả hai lượt, kiểm mode hai mẫu, bốn đối chứng xoá hết và hai thay đổi staged trong bản vá. Ca e kiểm biên nhận lỗi khi gói lệch. |
| 9. Tác dụng phụ của index tạm | Bọc 195, 207–210 đặt `--no-optional-locks` và `GIT_INDEX_FILE`. **CHỜ ĐIỀU PHỐI ĐO** đọc và tạo index tạm với split index, kiểm hash index thật và dấu thời gian/tập tệp shared index ở lượt khô. |

## BẢNG ĐO

Linux x86-64, Git 2.43.0, Python 3.13.18, Ruff 0.17.8. A1 và A2 dưới đây đã chạy lại tại máy.

| Kiểm | Lệnh hoặc đối tượng | Kết quả |
|---|---|---|
| A1 · T | `bash a1.sh <cay-kho tuyệt đối> <B> <T> <bản vá tuyệt đối>` | rc 0, `A1 DAT 3f99dd3a8c7a54c38135df03b7727ec3574940f6`. |
| A1 · đối chứng | Cùng lệnh, thay T bằng B | rc 0 theo script. `A1 DO`, cây thực tế `e3a7042475d7b72687480f7fbb84d30f308b4bde`. |
| A2 · T | `python3 -B ops/don_rac_test.py --mot-ca <ca>`, sáu ca song song | a, b, c, d, e, h đều rc 0. |
| A2 · đối chứng B | Cùng lệnh với `DON_RAC_BOC` trỏ `do-san/boc-M.py`. `cmp` với script bọc ở B rc 0. | b, e, h đều rc 3 và có `DO:<ca>:`. b trả `D8.doc_loi` cho phần sót sau lỗi đọc. e trả `se_lam` cho phần sót ở lượt khô. h ngã ở chốt ứng viên `assume-unchanged` ở lượt khô. |
| A2 · đột biến | Từ `cay-kho`, `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` | rc 0, `29 / 29` hạng `GIET`, không có dòng `XAU`. Hạng `GIET` đòi bản gốc rc 0 và bản đột biến báo `DO:<ca>:` với rc 3. |
| A2 · lint | Từ `cay-kho`, `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` | rc 0, `All checks passed!`. |
| Diff và write set | `git diff --check B T`, `git diff --name-status B T`, `git diff --numstat B T` | rc 0. Chỉ sửa `ops/don_rac_may_boc.py` (+45/−21) và `ops/don_rac_test.py` (+75/−7). Băm write set `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c` khớp lease. |
| A3 | Trọn bộ `don_rac_test.py`, `scripts/tl.py --selftest`, CI Linux | `not_run` cho lượt ma/1 theo ADR-0072. Kết quả 126/126 trong log điều phối thuộc cây mẫu. |

Đối chiếu bảng đăng ký trực tiếp từ mã B và T:

| Bảng | B → T | Thay đổi |
|---|---:|---|
| `CA` | 125 → 126 | Chỉ thêm `r2244h_khong_mat_phan_sua_bi_che`. Đủ 125 ID cũ. |
| `DOT_BIEN` | 362 → 371 | Thêm 11. Bỏ đúng `r2244_sot_khong_go`, `r2244_sot_xoa_sau_khi_hong` theo đặc tả. Sửa neo/thay của `r2244_nuot_loi_thu_muc`. Các mục khác và ca đích giữ nguyên. |
| `TU_KIEM` | 15 → 15 | Cùng 15 ID và nội dung. |

## CHỐT WINDOWS

Theo thứ tự ADR-0060 M3, bước 1 không áp vì đây là diff mã của packet. Bước 2 khớp ngay ở khai báo `windows: required` và dòng mã kiểm `os.name` trong test. Phân loại **`required`**. Hai bước sau không cần xét.

Đo Windows theo cặp B/T, CI Windows và `full_mutant_audit` đều `not_run`, đã được chủ kho miễn trong kế hoạch, cùng CI hậu merge. Hồ sơ lease và đặc tả dẫn cùng quyết định của chủ kho. Neo miễn vào SHA khi có ứng viên được approve theo điều kiện M-3 của lease, rồi ghi K6 theo ADR-0060. [Quyết định miễn của chủ kho](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511)

## NGOÀI RANH GIỚI

- Giữ thư mục cha khi trong đó còn kho Git hay phần sót, và giữ dữ liệu chỉ còn trong index, thuộc `wp2244-p2d`. Packet kế nhiệm phải xong trước khi hai máy chuyển lịch.
- Đường sao lưu cũ với tệp tên `HEAD`, G2 (gốc mặc định), G3 (cờ chỉ đọc của hardlink), G4 (gói sao lưu quá hạn xoá dở) và trường hợp gốc clone nằm dưới thư mục sao lưu được khai là giới hạn có ở B. Nợ theo #2133.
- Các diff vẫn theo cấu hình EOL, filter và `core.filemode` của checkout theo đặc tả. Bộ lọc nội dung này khác với việc đọc cờ đang lưu trong index ở F08.

## GHI NHẬN

- ADR-0053: hai tệp, thêm 120 dòng. Mốc ADR hiện diện ở commit đã khai và vắng ở cha. Mốc nằm trên first-parent của `origin/master` cục bộ. Cỡ diff cũng dưới ngưỡng dự phòng 3 tệp/300 dòng trong phiên offline.
- Theo ADR-0067 và ADR-0070 D8, packet chạm E4 và giữ điều kiện chủ kho duyệt neo SHA cho merge. Lượt này chỉ review tại máy. Lời miễn cổng trong kế hoạch và biên nhận review có vai trò riêng theo lease.
- `TMPDIR` được đặt về `$PWD/tmp` cho các ca và đột biến. `a1.sh` dùng `env -i` nên hai clone tham chiếu tạm của chính A1 rơi vào `/tmp`, khoảng 4 MiB mỗi bản. Các lần quan sát thư mục kiểm khoảng 50 MiB khi chạy song song, dưới ngân sách 1 GB. Đã dọn hai clone tạm của A1.
- Hai checkout sạch sau phép đo, HEAD vẫn khớp T và B. Cả phiên dùng bằng chứng cục bộ.
- Bản ghi `ma-1.json` qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json` (rc 0). Bản giao `ket-qua.json` trùng từng byte (rc 0 của `cmp`).
