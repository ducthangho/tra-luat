#Requires -Version 7.1
# Phản chứng cho `.claude/dev/chay-cong-windows.ps1` — dựng một kho GIẢ (đích cổng là stub) rồi chạy
# script THẬT, byte-identical, trong tiến trình riêng. Mỗi ca khoá một lớp của cross-review PR #602:
#   t1 trang-thai-lac-quan-song-sot-cau-lenh-nem  release-bundle rc=0 mà không ghi zip / zip CŨ ⇒ ĐỎ
#   t2 bo-giai-cong-cu-theo-ten-thu-tu            `bash`/`bash.exe` nuốt argv đầu PATH ⇒ không được ĐẠT
#   t3 runner-tu-nhiem-cay-dang-do                sau một lượt, `git status` của kho giả SẠCH
#   t4 nhan-noi-hon-phep-do (nếp git)             `.git/config.lock` ⇒ rc=4, không in "→ 7" suông
#   t5 nhan-noi-hon-phep-do (khởi động)           Start-Process hỏng ⇒ không in "TREO"
#   t6 guong-ci-bo-dieu-kien-nen                  bước ci.yml `runner.os != 'Windows'` ⇒ script bỏ trên Windows
#   t7 sua-moi-truong-phien-goi                   PATH dùng dấu phân cách của nền, không chèn lặp AL_DICH; AL_DICH CHÍNH LÀ
#                                                 `dist/actionlint` (samefile — kể cả khi TEMP có sẵn `actionlint/`)
#   t8 bo-giai-cong-cu-theo-ten-thu-tu            `python` thoát 0 cho mọi lời gọi ⇒ không được ĐẠT
#   t9 han-mac-dinh-duoi-thoi-luong-da-do         mặc định -HanGiay ≥ `timeout-minutes` LỚN NHẤT của MỌI job `gate*` trong ci.yml
#   t10 duong-dan-du-lieu-thanh-mau-wildcard      gốc kho dưới `…[1]…` ⇒ rc=2 + nói "wildcard", không "không tìm thấy gốc"
#   t11 nhan-noi-hon-phep-do (giết)               `Kill` ném, tiến trình còn sống ⇒ không in "ĐÃ GIẾT"
#   t12 nhan-noi-hon-phep-do (tham số)            `-HanGiay 0` bị từ chối, không thành "TREO > 0s"
#   t13 do-loi-goi-khong-do-hieu-qua (git)        biến môi trường, `[include]`, biến `GIT_CONFIG` (legacy) che `core.abbrev` ⇒ rc=4 (mỗi đường một chốt)
#   t14 cong-chay-ngoai-hop-dong-chay-cong        bundle treo quá `-HanGiay` ⇒ không ĐẠT, không chờ trọn
#   t15 do-loi-goi-khong-do-hieu-qua (zip)        zip cũ KHÔNG xoá được + bundle rc=0 không ghi ⇒ không ĐẠT
#   t16 treo-ngoai-han-gio                        cổng thoát ngay, CHÁU giữ stdout ⇒ chờ THÊM < 15 s so với lượt nền; ngoài Windows rc=4
#   t17 khoa-hep-hon-hop-dong (tất định)          hai zip KHÁC nhau ⇒ tất định ĐỎ
#   t18 xa-qua-han-nuot-cong-do                   cổng rc=1 + CHÁU giữ stdout ⇒ vẫn ĐỎ (rc=1), in log cổng; cổng thoát ở giây 3 ⇒ thời
#                                                 lượng trong [HanGiay−0,5; HanGiay+2,5] (gồm phần chờ, xả chỉ bằng phần hạn CÒN LẠI)
#   t19 mot-du-lieu-hai-nhan                      `ExitCode` KHÔNG đọc được ở đường chung ⇒ KHÔNG ĐO ĐƯỢC, không ĐỎ; cột rc in `-`
#   t20 tep-test-khong-kin-moi-truong-may         console code page 437 ⇒ vẫn đọc đúng output UTF-8 của script
#   t21 bo-giai-cong-cu-theo-ten-thu-tu (PATH)    `python` giả trong `<TEMP>/actionlint` (TEMP dùng chung) ⇒ cổng Python không ĐẠT
#   t22 bo-giai-cong-cu-theo-ten-thu-tu (tách)    gốc kho chứa dấu phân cách PATH (AL_DICH vỡ đôi, tiền tố lên đầu PATH) ⇒ rc=2
#   t23 bo-giai-cong-cu-theo-ten-thu-tu (tuyệt đối) Tim-Python trả ĐƯỜNG DẪN của tệp đã kiểm, không trả TÊN (hàm nạp từ AST)
#   t24 bo-giai-cong-cu-theo-ten-thu-tu (theo dõi) tệp THEO DÕI dưới `dist/actionlint` (đầu PATH của wrapper lease) ⇒ rc=2
#   t25 bo-giai-cong-cu-theo-ten-thu-tu (cho phép) `dist/actionlint` chứa thứ installer không sinh ra — `python` chưa theo dõi;
#                                                 symlink `dist` CHƯA theo dõi trỏ sang thư mục có `actionlint/python` ⇒ rc=2
#   t26 duong-dan-du-lieu-thanh-mau-wildcard (FilePath) đường dẫn công cụ chứa `[ ]` ⇒ KHÔNG gọi Start-Process, KHÔNG ĐO ĐƯỢC
#   t27 bo-giai-cong-cu-theo-ten-thu-tu (mục dist) `dist` THEO DÕI ở dạng mà `ls-files -- dist/actionlint` không thấy — symlink `dist`;
#                                                 `DIST/…` — kèm `actionlint` giả (TÊN được phép) ⇒ rc=2; `GIT_LITERAL_PATHSPECS` ⇒ rc=2
#   t28 bo-giai-cong-cu-theo-ten-thu-tu (nền)     danh sách CHO PHÉP là của NỀN ĐANG CHẠY: tên installer chỉ sinh ra ở nền KHÁC
#                                                 (`actionlint` không đuôi trên Windows, `actionlint.exe` ngoài Windows) ⇒ rc=2; đúng bộ
#                                                 tên của nền này ⇒ KHÔNG bị chặn
#   t29 chot-dat-sau-diem-dung                    `dist` THEO DÕI (symlink sang `tools`) ⇒ rc=2 và KHÔNG gì được ghi qua nó trước khi bị
#                                                 từ chối (thư mục nhật ký từng được tạo TRƯỚC chốt `ls-files`)
#   t30 guong-lenh-bo-env-buoc                    `env:` của bước cổng: mọi khoá `env` (workflow/job/bước) của job `gate*` trong ci.yml và
#                                                 của `ci-dot-bien-du.yml` có mặt trong script (wp1325 r4: kể cả `CI_DANG_KY_GOP_KQ`,
#                                                 `CONG_CU_TEST_GOP_CHE_DO`, `NHANH_DON_DUOC_DICH{,_RA,_DU}`); MỌI khoá ấy RÒ từ phiên gọi đều bị xoá
#                                                 trước khi tới cổng (wp1325 r5: cả họ biến chọn chế độ/kênh tầng đỉnh của
#                                                 `nhanh_don_duoc_test` — `CHI_TU_KIEM`, `KHONG_DOT_BIEN`, `TU_KIEM_CHI_CA`, `KENH`,
#                                                 `DAU_PHIEN`, `MUTANT`, `LAN_THU`, `TU_KIEM_NONCE`, `TU_KIEM_FILE` —: đồ giả quan sát của
#                                                 lượt `day-du` gọi ĐỘC LẬP, không đối số, phải thấy từng biến VẮNG, lượt gộp + từng biến
#                                                 rút gọn một lượt; biến canh không bị xoá phải tới được nó — chỉ là kho GIẢ, KHÔNG phải
#                                                 bằng chứng vòng đột biến thật đã chạy); `test registry` mang env `pull_request` (GOC/DAU đúng) khi cây
#                                                 SẠCH + HEAD đi trước `origin/master`, vắng (ĐỦ) khi bẩn, khi có mục assume-unchanged /
#                                                 skip-worktree bị sửa, hoặc khi không đi trước
#   t31 env-cong-cu-phien-goi-lot-qua             `PYTHON*` lạ (`PYTHONOPTIMIZE` gỡ `assert` trần), biến git cục bộ của kho (tập lấy từ
#                                                 `git rev-parse --local-env-vars` — `GIT_WORK_TREE` đổi cây mà `git status` đo, `GIT_DIR`
#                                                 đổi kho nhận nếp git), `BASH_ENV` và hàm bash export `BASH_FUNC_*` (hàm che cả lệnh
#                                                 nội trú `exit`/`exec`) RÒ từ phiên gọi đều bị xoá trước khi tới cổng
#   t32 guong-ci-troi-theo-master                 mọi bước của ci.yml (mọi job trừ `chuan-bi`; trừ bước chỉ chạy ở chế độ `duong_nhanh`) có LỆNH trong
#                                                 script — mỗi (đích `.py/.sh/.ps1` + MỌI đối số sau nó) BẰNG đuôi của một mảng/lệnh, đối số script lấy từ
#                                                 BIẾN là hằng có mặt trong script — hoặc có TÊN ĐÚNG trong một hằng chuỗi `KHÔNG CHẠY…`/`THAY BẰNG…`; bước
#                                                 không đích, bước `uses:` lạ và ghim phiên bản phải khớp danh sách CHO PHÉP / hằng của script (bước mới ⇒ ĐỎ).
#                                                 VÀ dấu vân từng job (`$DauVanCi`: thân `run`, env, with, uses, if…) khớp bảng ghim ⇒ đổi MỘT chữ ở bước nào cũng ĐỎ
#                                                 (wp1325 r4: gương `update-linux.sh --selftest` chỉ Linux, `nhanh_don_duoc_test` TRỌN thay mảnh +
#                                                 `THAY BẰNG` cho gom `gate-nhanh-gop`; bảng ghim phủ cả `gate-nhanh-manh`/`gate-nhanh-gop`)
#   t33 bo-giai-cong-cu-theo-ten-thu-tu (wrapper) `python` giả (thoát 0) ĐẦU PATH, `python3` thật sau nó ⇒ cổng lease (wrapper THẬT
#                                                 chọn Python theo TÊN) không ĐẠT; `python` in `TLPY=` rồi thoát khác 0 ⇒ cổng lease
#                                                 không chạy (vế `$LASTEXITCODE` của thăm dò)
#   t34 guong-ci-troi-theo-master (bộ so)         bộ so của t32 chạy trên kho GIẢ: nền sạch ⇒ rỗng; mỗi chốt CHẶN của bộ so một hàng đột biến (chốt chỉ giảm nhiễu — cắt `2>&1`, bỏ env có `{{`, `install` trước ghim, `posix` — và so hoa/thường của giá trị `$env:` không có hàng; neo đầu chuỗi và so hoa/thường của dòng `KHÔNG CHẠY` CÓ hàng từ lượt 20) (cờ, bước trùng cặp,
#                                                 `uses:` lạ, ghim, `env`, job không `gate`, bước không tên/không đích, nối dòng, nháy không cân, đối số mới qua biến,
#                                                 tên trong chuỗi lạ); ci.yml đổi ở kênh bộ so không thấy ⇒ chỉ dấu vân bắt; chú thích / dòng trống / CRLF ⇒ dấu vân KHÔNG đổi
#   t35 guong-co-mat-khong-do-chay                script CHẠY đủ các cổng trên kho giả — ba lượt: MẶC ĐỊNH (không `-Muc`) · `nhanh` · `day-du` —: tên cổng in ra khớp bảng ghim `$CongDayDu` (t32 chỉ thấy VĂN BẢN);
#                                                 bộ so của t35 (`Tim-CongLech`) có hàng đột biến SCRIPT riêng: `if ($false)`, cổng rơi khỏi `nhanh`, đổi tên, cổng thừa, đổi mức mặc định
#   t36 dist-symlink-ra-ngoai-kho (Codex #602)    `dist` hoặc `dist/cong-windows` CHƯA theo dõi là symlink/junction tới thư mục NGOÀI kho ⇒ rc=2
#                                                 trước mọi lần ghi; thư mục đích giữ nguyên (`a.zip`, `b.zip`, không `cong-windows/`)
# Bộ này KÍN với config git của máy chạy, với biến git trỏ kho khác (khối ngay dưới `$script:Rac`), với code page của
# console (`Doc-Utf8`), với dấu thập phân của locale (t18 nhận `5,1s`) và với `<TEMP>/actionlint` của máy (t7, t21 tự đặt TEMP).
# ĐỘT BIẾN để đo răng (đo trên pwsh 7.4.6/Linux, bộ 28 ca, TMPDIR sạch): `-Script` trỏ f2392df ⇒ 2/28 (đạt t17 — bản ấy đã so băm —
# và t21 — dấu `;` ghim cứng dán AL_DICH vào mục PATH kế nên nó không thành một mục); 8b82d40 ⇒ 13/28 (đỏ t7 t13 t14 t15 t16 t18 t19
# t21 t22 t23 t24 t25 t26 t27 t28); 66efc78 ⇒ 15/28 (đỏ t7 t13 t16 t18 t19 t21 t22 t23 t24 t25 t26 t27 t28); 131c608 ⇒ 16/28 (đỏ t7
# t13 t18 t19 t21 t22 t23 t24 t25 t26 t27 t28); bd62cad ⇒ 18/28 (đỏ t7 t19 t21 t22 t23 t24 t25 t26 t27 t28); 131c2e7 ⇒ 19/28 (đỏ t7
# t21 t22 t23 t24 t25 t26 t27 t28); c8c2c6a ⇒ 21/28 (đỏ t22 t23 t24 t25 t26 t27 t28); 623864e ⇒ 24/28 (đỏ t25 t26 t27 t28); f1f753b ⇒
# 26/28 (đỏ t27 t28); 543f2e8 ⇒ 27/28 (chỉ t28).
# Lượt 11: bộ 29 ca — mỗi hàng ở trên đỏ thêm t29 (eba9b1d ⇒ 28/29, chỉ t29: `New-Item $NhatKy` đứng TRƯỚC chốt `dist`).
# Lượt 12: bộ 30 ca — mỗi hàng ở trên đỏ thêm t30 (87eea22 ⇒ 29/30, chỉ t30: thiếu khoá `env` của bước `gate*`, ở cả cây nhánh lẫn
# cây merge). Đột biến bản vá, mỗi chốt một lượt của t30: bỏ `CONG_CU_TEST_BAN_KINH` khỏi danh sách xoá ⇒ lượt 1 (cây merge: vế tĩnh);
# bỏ `CI_DANG_KY_DOT_BIEN_MANH` ⇒ lượt 1; bỏ `CI_DANG_KY_SU_KIEN` ⇒ lượt 2; bỏ vế cây SẠCH ⇒ lượt 2; bỏ vế đi TRƯỚC ⇒ lượt 3; đảo
# GOC/DAU ⇒ lượt 1.
# Lượt 13: b5a9f79 ⇒ chỉ t30 (cây merge: vế tĩnh thiếu `NHANH_DON_DUOC_MANH(_RA)` của `ci-dot-bien-du.yml`; cây nhánh: lượt 1 — biến ấy
# rò tới cổng). Giữ tên trong danh sách nhưng bỏ xoá `CONG_CU_TEST_MANH*` ⇒ t30 lượt 1 (trước lượt này: SỐNG 30/30 cả hai cây); bỏ
# chốt cờ index ⇒ t30 lượt 3 (assume-unchanged); chốt chỉ nhận thẻ thường (bỏ `S`) ⇒ lượt 4 (skip-worktree); bỏ riêng
# `NHANH_DON_DUOC_MANH_RA` khỏi danh sách ⇒ lượt 1. Từ lượt này t30 có NĂM lượt `Chay`: sạch+trước · bẩn · assume-unchanged ·
# skip-worktree · không đi trước — nên "bỏ vế đi TRƯỚC ⇒ lượt 3" của dòng Lượt 12 nay là lượt 5 (đo: thông báo "HEAD khong di truoc").
# Lượt 14: bộ 31 ca — 34e7a9d ⇒ chỉ t31 (vế tĩnh: thiếu 12 biến git cục bộ + `BASH_ENV`; cả cây nhánh lẫn cây merge). Đột biến bản vá,
# mỗi cửa một lượt: bỏ xoá `PYTHON*` ⇒ t31 "assert tran bi go"; xoá `PYTHON*` theo danh sách CẤM chỉ có `PYTHONOPTIMIZE` ⇒ t31 "ro toi
# cong_cu_test" (`PYTHONWARNINGS`); giữ tên mà bỏ xoá `GIT_WORK_TREE` / `GIT_DIR` / `BASH_ENV` / `GIT_SHALLOW_FILE` ⇒ t31 "ro toi
# cong_cu_test". Bỏ vế THẤY TÊN của đồ giả (`STUB_KHOA_RO` không trùng biến nào) thì ba đột biến đầu vẫn chết ở vế HỆ QUẢ: `GIT_WORK_TREE`
# ⇒ registry mang env diff trên cây BẨN; `GIT_DIR` ⇒ `core.abbrev=7` trong config kho khác; `BASH_ENV` ⇒ bash nạp tệp ấy 3 lần.
# Lượt 15: bộ 32 ca — ad4e724 ⇒ cây nhánh 30/32 (t30: khoá `CI_DUONG_NHANH_*` của danh sách cố định rò tới `cong_cu_test`; t31: vế tĩnh
# `BASH_FUNC_*`), cây merge 7e5958e 29/32 (t30 vế tĩnh, t31, t32 `ci-duong-nhanh selftest`). Đột biến bản vá: giữ hằng `BASH_FUNC_*` mà
# bỏ xoá ⇒ t31 "ro toi cong_cu_test", kèm bỏ vế THẤY TÊN ⇒ t31 "ham export che lenh noi tru exit"; bỏ xoá `CI_DUONG_NHANH_MERGE` (giữ
# hằng) ⇒ t30 "ro toi cong_cu_test" ở cả hai cây; bỏ dòng `KHÔNG CHẠY` của `ci-duong-nhanh selftest` ⇒ t32 (cây merge); bỏ cổng
# `bien-nhan v2 selftest` ⇒ t32 (cây nhánh).
# Lượt 16: bộ 33 ca — 9b8a420 ⇒ chỉ t32 (cặp `scripts/tl.py release-manifest` của lane WORKER không có trong script và tên dòng
# `KHÔNG CHẠY` không ĐÚNG tên bước; cây merge thêm `ops/cong_cu_test.py --gop`) và t33. Trước lượt này t32 so theo TỆP: `scripts/tl.py`
# là đích của 11 bước, nên bỏ `golden-test` ⇒ SỐNG 32/32, bỏ chín cổng dùng chung tệp ⇒ SỐNG 32/32 (cả hai cây); ci.yml thêm bước
# `scripts/tl.py new-audit`, `ruff check … scripts/tl.py`, `actionlint` ⇒ t32 vẫn ĐẠT.
# Lượt 17: bộ 34 ca — 2b8f000 (bộ 33 ca, t32 so theo (đích, đối số đầu)) sống sót bảy đột biến: thêm `--strict` vào `golden-test` ở ci.yml,
# thêm bước `tl.py doc-claims-check --lane-moi`, bỏ `--strict` ở script, bước `uses: ./.github/actions/…`, đổi ghim `PyYAML`/`AL_VER`, đổi tên job
# `gate-ops` + bước mới, và `CI_DANG_KY_WORKERS` 2→4 ở ci.yml (cả bảy: t32 ĐẠT). Nay mỗi đột biến ấy là một dòng của t34 và ra ĐỎ; bỏ riêng từng
# chốt của `Tim-ThieuGuong` (so đuôi / `uses:` / ghim / `env` hằng / lọc job / tên rỗng) ⇒ t34 ĐỎ.
# Vế `$LASTEXITCODE -eq 0` của thăm dò `python` của wrapper lease (t33) sống sót ở 2b8f000 (bỏ vế ấy ⇒ t33 vẫn ĐẠT); nay có lượt thứ ba của t33.
# Lượt 18: bộ 34 ca — c848fee (t32 so đuôi) sống sót mười sáu đột biến ở ci.yml / script, mỗi cái t32 ĐẠT: tiền tố trước đích (`python -O …`), lệnh không đích
# thêm vào bước đã gương (`actionlint -color`), `env` kiểu số (`CI_DANG_KY_WORKERS: 4`), dòng `git config` của bước "Force LF" (bước không đích được tha theo
# TÊN: `core.abbrev 7`→`8`, bỏ `core.eol lf`), đối số mới mà script nhận qua BIẾN (`bash ops/cai_cong_cu.sh jq`), `with: python-version`, `pip install … pytest` (ghim
# thiếu `==`), job `uses:` tái dùng, `if: runner.os == 'Linux'` / `matrix.os != 'windows-latest'` (t6 chỉ đọc cách viết `!= 'Windows'`), `env` cấp workflow, `defaults`/`container`/`continue-on-error` cấp job,
# và script giữ tên bước trong một chuỗi bất kỳ (`Noi 'ghi chu "<tên>"'` thay dòng gương). Nay: dấu vân từng job (`$DauVanCi`) bắt mọi đột biến phía ci.yml (kể cả `defaults`/`container`/`services`/
# `continue-on-error` cấp job và `env`/`defaults` cấp workflow); vị từ "tên trong dòng KHÔNG CHẠY" đòi hằng chuỗi BẮT ĐẦU bằng `KHÔNG CHẠY`/`THAY BẰNG`; đối số-từ-biến
# phải là hằng có mặt trong script. t34 thêm hàng cho tám chốt trước đây không có răng riêng trong t34 (ghim `AL_VER`, `env` cấp job, nối dòng, `$BIEN`→`*`, nháy không
# cân, chú thích, bước `duong_nhanh`, `&&`) và cho từng chốt của dấu vân: gỡ riêng từng chốt CHẶN ⇒ t32 hoặc t34 ĐỎ (lượt 18 đo 33 chốt; lượt 20 đo 64 đột biến gỡ chốt/nối dây trên d53e681, ICU — sau các hàng của lượt này chỉ còn ĐẠT ở cả t32 lẫn t34: nhóm khai ở dòng 57 và các chốt tương đương — lookbehind của `mau`, `punctuation_chars`, dấu nháy ngược, dòng cuối nối dòng, `sorted(jobs)`). Lượt 19 đo thêm trên 72dc360: t32 gọi thiếu `$DauVanCi` / `$DauVanCi = $null` ⇒ 34/34 (nay: `Tim-ThieuGuong` từ chối ở chỗ TIÊU THỤ; lượt 20: `$null` viết thẳng ở lời gọi của t32 cũng 35/35 — cờ `-ChiBoSoTungDong` thay `$null`); dấu vân không có hàng cho `defaults` cấp workflow, `with`/`env`/`if` cấp job, `chuan-bi`, khoảng trắng cuối dòng, job biến mất; bộ so không có hàng cho `-cne`, `-ccontains`, tên chứa tên (nay có). Trên bộ 34 ca của lượt 17, gỡ chốt ghim `AL_VER` /
# `env` cấp job / nối dòng / `$BIEN` / nháy không cân / chú thích ⇒ t34 ĐẠT (sáu chốt không răng); gỡ chốt bước `duong_nhanh` / `&&` chỉ ĐỎ ở t32 trên ci.yml THẬT.
# Lượt 10: danh sách hợp hai nền (543f2e8) ⇒ chỉ t28 (lượt 1); đảo nền ⇒ chỉ t28 (lượt 1); danh sách của nền này rỗng / thiếu `goi.gz`
# ⇒ chỉ t28 (lượt 2); bỏ danh sách CHO PHÉP nay ⇒ t25 t28; nhánh Windows của t27 ép chạy trên Linux: fixture mới ⇒ 28/28, fixture dẫn
# `'tools'` qua ống (blob 6 byte) ⇒ chỉ t27 (chốt tự kiểm KHÔNG ĐO ĐƯỢC).
# Lượt 9: hỏi lại `ls-files -- dist/actionlint` ⇒ chỉ t27; bỏ `--icase-pathspecs` ⇒ chỉ t27 (lượt
# `DIST/…`); `:(icase)dist` thay cờ ⇒ chỉ t27 (lượt `GIT_LITERAL_PATHSPECS`); gỡ vế `$LASTEXITCODE -ne 0` của chốt `ls-files` ⇒ chỉ t27
# (cùng lượt ấy — đo trên bộ 27 lẫn 28 ca); bộ này bỏ lượt 1 của t25 × bỏ CHO PHÉP ⇒ t25 (lượt symlink
# CHƯA theo dõi). Lượt 8, mỗi chốt một ca: bỏ chốt wildcard của Chay-Cong ⇒ chỉ t26; bỏ danh sách CHO PHÉP ⇒ chỉ t25 (riêng đường symlink cũng làm
# t25 đỏ trên 623864e); so tên KHÔNG phân biệt hoa thường ⇒ SỐNG 26/26 (TƯƠNG ĐƯƠNG: tên chỉ khác hoa thường là CÙNG tệp trên hệ tệp
# không phân biệt, còn trên hệ tệp phân biệt thì PATH không đọc nó thành `actionlint`). Lượt 7: Tim-Python trả TÊN ⇒ chỉ t23; bỏ chốt
# phân cách PATH ⇒ chỉ t22; bỏ chốt tệp theo dõi ⇒ chỉ t24; AL_DICH về TEMP ⇒ t7 t21 t25 (danh sách CHO PHÉP nay soi `<TEMP>/actionlint`;
# bỏ vế samefile của t7 thì t7 SỐNG trước đột biến ấy); TÊN + TEMP ⇒ t7 t21 t23 t25. Lượt 6: cột rc in TRỐNG thay cho `-` ⇒ t19. 29 đột biến trên script (lượt 4): 25 đỏ ÍT NHẤT ca
# của mảnh nó gỡ, 4 sống đúng là bốn mảnh khai ở cuối đoạn này. Lượt 5 đo lại trên bộ 20 ca: gỡ nhánh rc≠0 của xả / `$giay` trước xả / bỏ trừ phần hạn đã trôi /
# xả 2×HanGiay / sàn 12 s ⇒ chỉ t18; xả cố định 30 s ⇒ t16 t18; nhánh xả đếm ĐẠT ⇒ t16; rc=null đếm ĐỎ ⇒ t19; giải bash
# theo tên ⇒ t2; bỏ `$env:GIT_CONFIG = $null` ⇒ t13; sàn 0 ⇒ SỐNG (đã khai). Trên chính bộ này: `Doc-Utf8` rỗng ⇒ t20;
# bộ đọc thời lượng chỉ nhận dấu chấm ⇒ t18. Ca chung chốt thì khai: gỡ `exit 4` của nếp git đỏ t4 lẫn t13; `$td` khởi
# ĐẠT đỏ t1 t14 t15; bỏ xả luồng có hạn (bỏ hẳn / vô hạn / `WaitForExit()` / cố định 30 s) đỏ t16 lẫn t18 (vế thời
# lượng). Gỡ khối kín config của chính bộ này, dưới config toàn cục của ci.yml ⇒ t4 lẫn t20 (cùng dựng `config.lock`).
# Từng SỐNG rồi mới có ca: `$ha -eq $hb` (nay t17); nhánh xả-quá-hạn in "TREO" mà vẫn đếm ĐẠT (nay t16 đọc rc);
# giải `bash` theo tên trên Linux (nay t2 đặt cả `bash`); xả KHÔNG trừ phần hạn đã trôi / xả 2×HanGiay / sàn 12 s (18/18
# khi cổng thoát ngay — nay t18 cho cổng thoát ở giây 3); cột rc in `-` (20/20 — nay t19). Mảnh KHÔNG ca nào đo được trên
# nền này — khai thẳng: `$null -eq $rc` của nhánh xả (TƯƠNG ĐƯƠNG từ lượt 5: rc=null rơi xuống đường chung cũng ra KHÔNG ĐO
# ĐƯỢC — gỡ ra vẫn 24/24);
# `[bool]$ha`, `[string]$ban`, `-ErrorAction Stop` của Start-Process (tương đương: nó vốn ném lỗi kết thúc);
# `$null = $tt.Handle` và `catch { $xa = $false }` (chỉ có tác dụng khi `.Handle`/`WaitForExitAsync` ném — Windows,
# pwsh 7.0); `#Requires -Version 7.1` (bộ này chạy bằng pwsh ≥ 7.1); sàn 1 s của `$conMs` (chỉ đổi kết quả khi cổng
# thoát sát hạn); phần khối kín cho `GIT_INDEX_FILE`/`GIT_DIR` (đo bằng chạy dưới biến ấy — gỡ ra ⇒ index kho khác
# 2144 → 34 mục — không có ca); dòng ép UTF-8 trong harness t11/t19 (chỉ có tác dụng khi console của tiến trình con là
# code page cũ — Windows); `try/catch` quanh danh sách CHO PHÉP (chỉ khi không liệt kê được thư mục); vế `$LASTEXITCODE -eq 0` của
# chốt `ls-files -v` (`git status` vừa chạy được mà `ls-files` hỏng là ca không dựng được — gỡ ra ⇒ SỐNG ở mọi bộ đã đo: 30/30 bộ 30
# ca, 31/31 bộ 31 ca, 32/32 bộ 32 ca). CHƯA ĐÓNG — khai thẳng:
# `ops/chay_lease_publish_test.sh` (ngoài write set) vẫn gọi `python` theo tên SAU khi chèn AL_DICH; script chỉ bảo đảm thư mục ấy
# không có mục THEO DÕI và chỉ chứa TÊN installer sinh ra TẠI LÚC chèn — một cổng chạy trước wrapper (mã của nhánh) vẫn ghi được vào
# đó, và một `actionlint[.exe]` (tên của NỀN NÀY) chưa theo dõi mà installer không ghi (lượt trước) vẫn qua tới lượt installer thành
# công kế tiếp.
[CmdletBinding()]
param([string]$Script, [AllowNull()][AllowEmptyCollection()][AllowEmptyString()][string[]]$ChiCa)
$CoChon = $PSBoundParameters.ContainsKey('ChiCa')
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$GocKho = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot (Join-Path '..' '..'))).Path
if (-not $Script) { $Script = Join-Path $PSScriptRoot 'chay-cong-windows.ps1' }
$Script = (Resolve-Path -LiteralPath $Script).Path
$PwshExe = (Get-Process -Id $PID).Path
$Sep = [IO.Path]::PathSeparator

$Stub = 'import os,sys; sys.exit(int(os.environ.get("STUB_RC_"+os.path.basename(sys.argv[0]).replace(".","_").replace("-","_"),"0")))'
$TlStub = @'
import os, sys
a = sys.argv[1:]
if a and a[0] == "release-bundle":
    out = a[a.index("--out") + 1]
    m = os.environ.get("STUB_BUNDLE", "same")
    if m == "ngu":
        import time; time.sleep(float(os.environ.get("STUB_NGU", "30")))
    if m in ("same", "ghi-rc1", "ngu"):
        open(out, "wb").write(b"ZIP-CO-DINH")
    if m == "khac":
        open(out, "wb").write(b"ZIP-" + out.encode())
    sys.exit(1 if m == "ghi-rc1" else 0)
sys.exit(0)
'@

# Chỉ dọn vùng do bộ ca tạo. Không dùng đường dẫn đọc từ stdout làm đích xóa.
$TamCa = Join-Path ([IO.Path]::GetTempPath()) ('ccw-run-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $TamCa | Out-Null
$env:TEMP = $TamCa; $env:TMP = $TamCa; $env:TMPDIR = $TamCa
$script:Rac = @()
# KÍN với config git của MÁY CHẠY: `ci.yml` đặt `core.autocrlf/eol/abbrev` bằng `--global` ở cả ba job gate, nên khi ghi
# `--local` trượt (t4) giá trị CÓ HIỆU LỰC vẫn đúng và script chạy tiếp ⇒ t4 ĐỎ oan đúng nơi bộ này sẽ được nối (đo:
# 14/15 dưới config toàn cục của ci.yml). Mọi git — của bộ test lẫn của script đang đo — đọc config toàn cục RỖNG,
# bỏ tầng system, bỏ tham số truyền qua biến.
$GitRong = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10) + '.gitconfig')
Set-Content -LiteralPath $GitRong -Value '' -Encoding utf8NoBOM
$script:Rac += $GitRong
$script:ParserArtifacts = Join-Path ([IO.Path]::GetTempPath()) ('ccw-parser ' + [guid]::NewGuid().ToString('N'))
$script:Rac += $script:ParserArtifacts
$env:GIT_CONFIG_GLOBAL = $GitRong; $env:GIT_CONFIG_NOSYSTEM = '1'
$env:GIT_CONFIG_COUNT = $null; $env:GIT_CONFIG_PARAMETERS = $null
# …và KÍN với biến git trỏ KHO KHÁC: hook `pre-commit` của `git commit -a` xuất `GIT_INDEX_FILE` TUYỆT ĐỐI, khi ấy
# `git -C <kho giả> add -A` ghi đè index của kho THẬT (đo: 2144 → 34 mục, index trỏ blob không có); `GIT_DIR` cùng họ
# (đo: `git -C <kho giả> commit` ghi vào kho mà biến trỏ tới). t13 tự đặt lại `GIT_CONFIG` qua `Chay`.
foreach ($n in 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES',
               'GIT_COMMON_DIR', 'GIT_CONFIG') { [Environment]::SetEnvironmentVariable($n, [NullString]::Value) }
# …và KÍN với code page của console: pwsh GIẢI MÃ output lệnh ngoài bằng `[Console]::OutputEncoding` của tiến trình NÀY — trên
# Windows mặc định là code page OEM/ANSI (437/1252; chính script khai ở `.DESCRIPTION`) — còn script và harness GHI UTF-8. Không ép
# thì mọi regex tiếng Việt thành rác (giả lập console 437 trên Linux: 13/18, t1 t4 t11 t13 t17 ĐỎ oan, vế phủ định `tất định … rc=0`
# của t14/t15 mù). Ép UTF-8 quanh lời gọi rồi trả lại (trên Windows setter đổi code page của CẢ console). Setter ném (máy không
# có console) thì đi tiếp: giải mã sai làm ca đòi KHỚP thành ĐỎ nhưng làm MÙ vế phủ định (đo, 437 + setter gỡ + `$td` khởi ĐẠT ⇒
# t14 ĐẠT) — cả bộ vẫn ĐỎ vì t20 đỏ trong đúng tình huống ấy.
function Doc-Utf8 { param([scriptblock]$Lam)
    $enc = [Console]::OutputEncoding
    try { [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false) } catch { }
    try { & $Lam } finally { try { [Console]::OutputEncoding = $enc } catch { } } }
function Dung-Kho { param([string]$Scr = $Script)
    $d = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $d
    $k = Join-Path $d 'k'
    foreach ($t in 'ops', 'ops/environment', '.claude/dev', 'scripts/tl_core', '.githooks', '.github/checks') {
        New-Item -ItemType Directory -Force -Path (Join-Path $k $t) | Out-Null
    }
    Copy-Item -LiteralPath $Scr -Destination (Join-Path $k '.claude/dev/chay-cong-windows.ps1')
    foreach ($f in 'packet_loop_markdown_stage.py', 'packet_loop_markdown_html.mjs', 'packet_loop_parser_runner.py', 'packet_loop_parser_runner_test.py') {
        $tep = Join-Path $GocKho ".claude/dev/$f"
        if (Test-Path -LiteralPath $tep) { Copy-Item -LiteralPath $tep -Destination (Join-Path $k '.claude/dev') }
    }
    if (Test-Path -LiteralPath (Join-Path $k '.claude/dev/packet_loop_markdown_stage.py')) {
        $py = Tim-PyYaml; $pd = $py.Dau
        $ma = @'
import gzip, io, json, sys, tarfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import packet_loop_markdown_stage as s
a = Path(sys.argv[2]); a.mkdir(exist_ok=True)
def pin(name, payload):
    (a / name).write_bytes(payload)
    return dict(url='https://fixture.invalid/' + name, sha256=s.digest(payload))
runtime = {n: pin(n, n.encode()) for n in ('comrak', 'node')}
packages = {}
for n in ('parse5', 'entities'):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode='w') as tar:
        f = tarfile.TarInfo('package/package.json'); f.size = 2
        tar.addfile(f, io.BytesIO(b'{}'))
    packages[n] = dict(pin(n + '.tgz', gzip.compress(data.getvalue(), mtime=0)), tree_sha256=s.digest(s.canonical({'package.json': s.digest(b'{}')})))
s.LOCK.write_text(json.dumps(dict(runtime=dict.fromkeys(('Windows-x64', 'Linux-x64'), runtime), packages=packages)))
'@
        & $py.Ten @pd -B -c $ma (Join-Path $k '.claude/dev') $script:ParserArtifacts
        if ($LASTEXITCODE -ne 0) { throw "không tạo được fixture parser: rc=$LASTEXITCODE" }
    }
    Copy-Item -LiteralPath (Join-Path $GocKho 'ops/bash_nen.py') -Destination (Join-Path $k 'ops/bash_nen.py')
    Copy-Item -LiteralPath (Join-Path $GocKho '.gitignore') -Destination (Join-Path $k '.gitignore')
    foreach ($f in 'ops/lease_publish_test.py', 'ops/cong_cu.py', 'ops/cong_cu_test.py', 'ops/nhanh_don_duoc_test.py',
                   '.claude/dev/packet_loop_test.py', '.claude/dev/ci_dang_ky_test.py',
                   '.claude/dev/codex_cred_test.py', 'ops/bien_nhan_v2_test.py', '.claude/dev/idiom_py_test.py',
                   '.githooks/eol_policy_test.py', '.githooks/pre_push_test.py', '.claude/dev/gate_lifecycle_test.py',
                   '.githooks/eol_policy.py', '.github/checks/bundle_fragment_check.py', 'scripts/gen_instructions.py',
                   'scripts/tl_core/command_registry_test.py', '.github/checks/ci_phamvi.py',
                   '.github/checks/ci_phamvi_test.py', 'scripts/tl_boot.py', 'scripts/tl_core/__init__.py',
                   'scripts/tl_core/deterministic.py', 'scripts/tl_core/jsonio.py', 'scripts/tl_core/workflow.py',
                   'scripts/tl_core/release.py', 'scripts/tl_core/live.py', 'scripts/tl_core/zip_ingest.py',
                   'scripts/tl_core/ocr.py', 'scripts/tl_core/chunking.py', 'scripts/tl_core/command_registry.py') {
        Set-Content -LiteralPath (Join-Path $k $f) -Value $Stub -Encoding utf8NoBOM
    }
    Set-Content -LiteralPath (Join-Path $k 'scripts/tl.py') -Value $TlStub -Encoding utf8NoBOM
    Set-Content -LiteralPath (Join-Path $k 'ops/chay_lease_publish_test.sh') -Value "exit `${STUB_RC_LEASE:-0}" -Encoding utf8NoBOM
    Set-Content -LiteralPath (Join-Path $k 'ops/environment/update-linux.sh') -Value "exit `${STUB_RC_UPDATE_LINUX:-0}" -Encoding utf8NoBOM
    Set-Content -LiteralPath (Join-Path $k 'ops/don_ref_chot_test.sh') -Value 'exit 0' -Encoding utf8NoBOM
    Set-Content -LiteralPath (Join-Path $k 'scripts/don-nhanh_test.ps1') -Value 'exit 0' -Encoding utf8NoBOM
    & git -C $k init -q
    & git -C $k add -A
    & git -C $k -c user.email=t@t -c user.name=t commit -qm fx
    return $k
}

# wp1325 r6: giá trị `$null` (VẮNG — lúc đặt, hoặc lúc trả lại biến vốn không có) phải tới API là CLR null `[NullString]::Value`;
# `$null` trần bị bộ gắn đối số đổi thành `''` và .NET 9+ để biến CÓ MẶT/RỖNG (đo Windows pwsh 7.6.10/.NET 10: `GIT_CONFIG=''`
# sau t13 ⇒ git `empty string is not a valid path`). `''` và giá trị khác giữ nguyên. Cùng lớp: dòng xoá biến git ở trên. t31 khoá.
function Chay {
    param([string]$Kho, [string[]]$Doi = @(), [hashtable]$Env = @{}, [switch]$KhongArtifact)
    if (-not $KhongArtifact -and '-PacketLoopArtifactDir' -notin $Doi -and (Test-Path -LiteralPath $script:ParserArtifacts)) {
        $Doi += @('-PacketLoopArtifactDir', $script:ParserArtifacts)
    }
    $cu = @{}
    foreach ($n in $Env.Keys) { $cu[$n] = [Environment]::GetEnvironmentVariable($n); [Environment]::SetEnvironmentVariable($n, $(if ($null -eq $Env[$n]) { [NullString]::Value } else { $Env[$n] })) }
    try {
        $ra = Doc-Utf8 { & $PwshExe -NoProfile -File (Join-Path $Kho '.claude/dev/chay-cong-windows.ps1') @Doi 2>&1 }
        $rc = $LASTEXITCODE
    } finally { foreach ($n in $cu.Keys) { [Environment]::SetEnvironmentVariable($n, $(if ($null -eq $cu[$n]) { [NullString]::Value } else { $cu[$n] })) } }
    $txt = (($ra | ForEach-Object { "$_" }) -join "`n") -replace "\x1b\[[0-9;]*m", ''
    return @{ rc = $rc; ra = $txt }
}

# Python cho t6/t9: chọn theo NĂNG LỰC (in được `TLYAML=ok` sau `import yaml`), không lấy tên đầu tiên —
# đúng lớp `bo-giai-cong-cu-theo-ten-thu-tu` mà bộ này khoá (alias Store `python.exe` trên Windows).
function Tim-PyYaml {
    foreach ($u in @([pscustomobject]@{ Ten = 'py'; Dau = @('-3') }, [pscustomobject]@{ Ten = 'python'; Dau = @() },
                     [pscustomobject]@{ Ten = 'python3'; Dau = @() })) {
        if (Get-Command $u.Ten -ErrorAction SilentlyContinue) {
            $d = $u.Dau
            $ra = @(& $u.Ten @d -c "import yaml; print('TLYAML=ok')" 2>$null)
            if ($LASTEXITCODE -eq 0 -and @($ra -match '^TLYAML=ok$').Count -gt 0) { return $u }
        }
    }
    throw 'KHONG DO DUOC: khong co Python nao import duoc yaml'
}

$script:KetQua = @()
$YeuCau = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
$script:CaDaChay = [Collections.Generic.HashSet[string]]::new($YeuCau.Comparer)
if ($CoChon) {
    if (-not $ChiCa) { $ChiCa = @('') }
    foreach ($ma in $ChiCa) { [void]$YeuCau.Add([string]$ma) }
}
function Ca { param([string]$Ten, [scriptblock]$Than)
    $ma = ($Ten -split ' ', 2)[0]
    if ($CoChon -and -not $YeuCau.Contains($ma)) { return }
    [void]$script:CaDaChay.Add($ma)
    try { & $Than; $script:KetQua += "DAT  $Ten" }
    catch { $script:KetQua += "DO   $Ten — $($_.Exception.Message)" } }

Ca 't1 bundle rc=0 khong ghi zip / zip cu => DO' {
    $k = Dung-Kho
    $a = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'none' }
    if ($a.ra -notmatch 'release-bundle tất định\s+rc=1') { throw "khong zip: van khong DO (rc_script=$($a.rc))" }
    $b = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'same' }
    if ($b.ra -notmatch 'release-bundle tất định\s+rc=0' -or ($b.rc -ne 0 -and ($b.rc -ne 4 -or $b.ra -notmatch 'KHÔNG ĐO ĐƯỢC 1 ' -or $b.ra -notmatch 'parser admission: backend_unqualified'))) { throw "nen: luot same phai DAT, rc=$($b.rc)" } # Judged on the bundle's own row. The fabricated checkout is never an approved parser profile (t37 measures that refusal), so the parser gate may be the one unmeasured gate here, and nothing else may.
    $c = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'none' }
    if ($c.ra -notmatch 'release-bundle tất định\s+rc=1') { throw "luot none sau luot same: tat dinh khong ra rc=1 — zip CU bi bam hoac khong xoa duoc (rc_script=$($c.rc))" }
    $e = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'ghi-rc1' }
    if ($e.ra -match 'release-bundle tất định\s+rc=0' -or $e.rc -eq 0) { throw "bundle rc=1 (da ghi zip) ma tat dinh DAT (rc_script=$($e.rc))" }
}

Ca 't2 bash.exe nuot argv dau PATH => lease khong DAT' {
    $k = Dung-Kho
    $shim = Join-Path (Split-Path $k) 'shim'
    New-Item -ItemType Directory -Force -Path $shim | Out-Null
    if ($IsWindows) {
        Set-Content -LiteralPath (Join-Path $shim 'bash.cmd') -Value '@exit /b 0' -Encoding ascii
    } else {
        # Cả tên TRẦN `bash`: chỉ đặt `bash.exe` thì ca chỉ bắt bộ giải thử `bash.exe` trước — bộ giải `Get-Command bash`
        # (cùng lớp "theo tên") sống qua cả bộ trên Linux (đo: 18/18).
        foreach ($n in 'bash.exe', 'bash') {
            Set-Content -LiteralPath (Join-Path $shim $n) -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
            & chmod +x (Join-Path $shim $n)
        }
    }
    $a = Chay $k @() @{ STUB_RC_LEASE = '1'; PATH = "$shim$Sep$env:PATH" }
    if ($a.ra -match 'lease-publish selftest\s+rc=0') { throw 'shim duoc chon, cong lease DAT ma khong chay gi' }
}

Ca 't3 luot chay khong de rac trong cay' {
    $k = Dung-Kho
    $null = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'same' }
    $rac = @(& git -C $k status --porcelain --untracked-files=all)
    if ($rac.Count -gt 0) { throw "git status ban: $($rac -join ' | ')" }
}

Ca 't4 .git/config.lock => rc=4, khong in "→ 7" suong' {
    $k = Dung-Kho
    New-Item -ItemType File -Path (Join-Path $k '.git/config.lock') | Out-Null
    $a = Chay $k
    Remove-Item -LiteralPath (Join-Path $k '.git/config.lock') -Force
    if ($a.rc -ne 4) { throw "rc=$($a.rc), mong 4" }
    if ($a.ra -notmatch 'KHÔNG ĐẶT ĐƯỢC') { throw 'khong bao nep hong' }
}

Ca 't5 Start-Process hong => khong goi la TREO' {
    $k = Dung-Kho
    foreach ($d in (Join-Path $k 'dist/cong-windows'), (Join-Path $k '.cong-windows')) {
        New-Item -ItemType Directory -Force -Path (Join-Path $d 'cong_cu_kiem-tra.out') | Out-Null
    }
    $a = Chay $k
    if ($a.ra -match 'cong_cu kiem-tra\s+TREO') { throw 'khoi dong hong ma in TREO/DA GIET' }
    if ($a.rc -eq 0) { throw 'rc=0 cho mot cong khong chay' }
}

# Đo được trên MỌI nền (không cần `$IsWindows` thật): đọc `if:` từ ci.yml, rồi đòi mỗi đích của
# bước `runner.os != 'Windows'` chỉ xuất hiện trong nhánh `else` của một `if ($IsWindows)`.
Ca 't6 buoc ci.yml bo tren Windows => script cung bo tren Windows' {
    $ci = Join-Path $GocKho '.github/workflows/ci.yml'
    $py = Tim-PyYaml; $pd = $py.Dau
    $ma = "import re,sys,yaml`nd=yaml.safe_load(open(sys.argv[1],encoding='utf-8'))`n" +
          "for j in d['jobs'].values():`n for s in j.get('steps',[]):`n  c=str(s.get('if',''))`n" +
          "  if 'Windows' in c and '!=' in c:`n   [print(t) for t in re.findall(r'[\w./-]+\.(?:py|sh|ps1)', s.get('run') or '')]"
    $dich = @(& $py.Ten @pd -c $ma $ci)
    if ($LASTEXITCODE -ne 0 -or $dich.Count -eq 0) { throw "khong doc duoc ci.yml (rc=$LASTEXITCODE, $($dich.Count) dich)" }
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    foreach ($t in $dich) {
        $hits = @($ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.StringConstantExpressionAst] -and $n.Value -eq $t }, $true))
        # 0 lần khớp = ca KHÔNG ĐO gì (tên viết bằng phép nối / Join-Path lọt qua) ⇒ ĐỎ, không ĐẠT êm.
        if ($hits.Count -eq 0) { throw "KHONG DO DUOC: '$t' khong xuat hien NGUYEN VAN trong script — viet dich thanh hang chuoi" }
        foreach ($h in $hits) {
            $p = $h.Parent; $gac = $false
            while ($p) {
                if ($p -is [System.Management.Automation.Language.IfStatementAst] -and $p.ElseClause -and
                    $p.Clauses[0].Item1.Extent.Text -match '^\$IsWindows$' -and
                    $p.ElseClause.Extent.StartOffset -le $h.Extent.StartOffset -and
                    $h.Extent.EndOffset -le $p.ElseClause.Extent.EndOffset) { $gac = $true; break }
                $p = $p.Parent
            }
            if (-not $gac) { throw "'$t' chay vo dieu kien trong khi ci.yml bo no tren Windows" }
        }
    }
}

Ca 't7 PATH: dau phan cach cua NEN, khong chen lap AL_DICH' {
    $k = Dung-Kho
    $al = Join-Path $k (Join-Path 'dist' 'actionlint')
    New-Item -ItemType Directory -Force -Path $al | Out-Null
    Set-Content -LiteralPath (Join-Path $k 'ops/cong_cu.py') -Encoding utf8NoBOM -Value @'
import os, sys
al = os.environ.get("AL_DICH", "")
ds = os.environ.get("PATH", "").split(os.pathsep)
# pwsh tự chèn thư mục của nó vào ĐẦU PATH lúc khởi động, nên trên nền không phải Windows
# `"$AlDich;$env:PATH"` dán AL_DICH vào thư mục ấy chứ không đụng mục AL_DICH có sẵn —
# chỉ đếm `ds.count(al)` là ca KHÔNG CÓ RĂNG trên Linux (đã đo: bản gốc vẫn qua).
dan = os.name != "nt" and any(";" in d for d in ds)
# AL_DICH phải CHÍNH LÀ `dist/actionlint` của gốc (cwd của cổng) — so bằng samefile, không so chuỗi. Thiếu vế này thì
# AL_DICH về TEMP vẫn qua t7 trên máy CÓ SẴN `<TEMP>/actionlint` (đo: 131c2e7 ⇒ 20/21, chỉ t21 đỏ).
dung = bool(al) and os.path.isdir(al) and os.path.samefile(al, os.path.join(os.getcwd(), "dist", "actionlint"))
sys.exit(0 if dung and ds.count(al) == 1 and not dan else 7)
'@
    # PATH đã có sẵn AL_DICH = lượt thứ hai trong cùng một phiên. TEMP CÓ SẴN `actionlint/` (như máy đã từng chạy installer
    # với mặc định `/tmp/actionlint`) ⇒ kết quả ca không phụ thuộc máy chạy.
    $tam = Join-Path (Split-Path $k) 'tmp'
    New-Item -ItemType Directory -Force -Path (Join-Path $tam 'actionlint') | Out-Null
    $a = Chay $k @() @{ PATH = "$al$Sep$env:PATH"; TMPDIR = $tam; TEMP = $tam; TMP = $tam }
    if ($a.ra -notmatch 'cong_cu kiem-tra\s+rc=0') { throw 'PATH sai dau phan cach hoac chen lap AL_DICH' }
}

Ca 't8 python gia thoat 0 dau PATH => cong Python khong DAT' {
    $k = Dung-Kho
    $shim = Join-Path (Split-Path $k) 'shimpy'
    New-Item -ItemType Directory -Force -Path $shim | Out-Null
    foreach ($n in 'py', 'python', 'python3') {
        if ($IsWindows) { Set-Content -LiteralPath (Join-Path $shim "$n.cmd") -Value '@exit /b 0' -Encoding ascii }
        else {
            $f = Join-Path $shim $n
            Set-Content -LiteralPath $f -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
            & chmod +x $f
        }
    }
    $a = Chay $k @() @{ STUB_RC_cong_cu_py = '1'; PATH = "$shim$Sep$env:PATH" }
    if ($a.ra -match 'cong_cu kiem-tra\s+rc=0') { throw 'python gia duoc chon, cong Python DAT ma khong chay gi' }
}

# Hạn mặc định cho MỘT cổng không được thấp hơn trần job CI chạy chính cổng ấy: thấp hơn thì mức
# mặc định có thể KHÔNG BAO GIỜ ra ĐẠT (đo: `test registry` > 900 s cả trên CI Windows lẫn ở đây). Đọc MỌI job `gate*`, không
# ghim ba tên: master fc852ff đã tách cổng sang `gate-ops`/`gate-cong-cu`, và ba tên ghim cứng là danh sách sẽ trôi.
Ca 't9 han mac dinh >= timeout-minutes cua job CI' {
    # wp1325: `gate-packet-loop` dùng biểu thức ma trận (Windows 240, Ubuntu 150). wp1361 (master a0702d0): từ 26090fd biểu thức ấy
    # nằm ở job mảnh `gate-packet-loop-manh`; job gom `gate-packet-loop` còn `timeout-minutes: 10` — trần lớn nhất vẫn 240. Bộ đọc trần CHỈ nhận số nguyên
    # dương thật (không bool/float/chuỗi số) hoặc ĐÚNG NGUYÊN VĂN biểu thức đã đóng băng (= trần Windows 240);
    # biểu thức/kiểu lạ, 0, âm, thiếu khóa ⇒ TỪ CHỐI (rc=3). So chuỗi tuyệt đối, KHÔNG eval biểu thức.
    $ci = Join-Path $GocKho '.github/workflows/ci.yml'
    $py = Tim-PyYaml; $pd = $py.Dau
    $d = Join-Path ([IO.Path]::GetTempPath()) ('ccw-t9-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $d
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    $kiem = Join-Path $d 'tran_phut.py'
    Set-Content -LiteralPath $kiem -Encoding utf8NoBOM -Value @'
import sys, yaml
BIEU_THUC_WINDOWS_240 = "${{ matrix.os == 'windows-latest' && 240 || 150 }}"
d = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
tran = []
for j, job in d["jobs"].items():
    if not j.startswith("gate"):
        continue
    v = job.get("timeout-minutes") if isinstance(job, dict) else None
    if type(v) is int and v > 0:
        tran.append(v)
    elif type(v) is str and v == BIEU_THUC_WINDOWS_240:
        tran.append(240)
    else:
        print("TU_CHOI %s %s %r" % (j, type(v).__name__, v))
        sys.exit(3)
if not tran:
    print("TU_CHOI khong co job gate*")
    sys.exit(3)
print(max(tran))
'@
    $DocTran = {
        param([string]$tep)
        $o = @(& $py.Ten @pd $kiem $tep | ForEach-Object { "$_" })
        $rc = $LASTEXITCODE
        if ($rc -eq 0 -and $o.Count -eq 1 -and $o[0] -match '^[1-9][0-9]*$') { return [int]$o[0] }
        return "TU_CHOI rc=$rc $($o -join ' | ')"
    }
    $DuHan = { param([int]$han, [int]$phut) $han -ge $phut * 60 }

    # Cây thật: trần ci.yml và mặc định -HanGiay đọc từ AST (không chạy script).
    $phut = & $DocTran $ci
    if ($phut -isnot [int]) { throw "khong doc duoc timeout-minutes cua ci.yml: $phut" }
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $p = @($ast.ParamBlock.Parameters | Where-Object { $_.Name.VariablePath.UserPath -eq 'HanGiay' })
    if ($p.Count -ne 1 -or -not $p[0].DefaultValue) { throw 'khong thay mac dinh cua -HanGiay' }
    $mac = [int]$p[0].DefaultValue.SafeGetValue()
    if (-not (& $DuHan $mac $phut)) { throw "HanGiay mac dinh $mac s < $($phut * 60) s cua job CI" }

    # Biến thể đóng băng — CÙNG ca t9 (giữ nguyên danh mục ca cấp cao). `phut` = trần phải đọc ra; $null = phải TỪ CHỐI.
    $bt = '${{ matrix.os == ''windows-latest'' && 240 || 150 }}'
    $bienThe = @(
        @{ ten = 'nguyen-150'; v = '150'; phut = 150 },
        @{ ten = 'nguyen-240'; v = '240'; phut = 240 },
        @{ ten = 'bieu-thuc-dong-bang'; v = $bt; phut = 240 },
        @{ ten = 'float-240.0'; v = '240.0'; phut = $null },
        @{ ten = 'bool-true'; v = 'true'; phut = $null },
        @{ ten = 'chuoi-so-240'; v = '"240"'; phut = $null },
        @{ ten = 'khong'; v = '0'; phut = $null },
        @{ ten = 'am-1'; v = '-1'; phut = $null },
        @{ ten = 'bieu-thuc-la-300'; v = '${{ matrix.os == ''windows-latest'' && 300 || 150 }}'; phut = $null },
        @{ ten = 'bieu-thuc-la-khoang-trang'; v = '${{ matrix.os == ''windows-latest'' && 240 || 150  }}'; phut = $null },
        @{ ten = 'bieu-thuc-la-don'; v = '${{ 240 }}'; phut = $null }
    )
    foreach ($b in $bienThe) {
        $tep = Join-Path $d ("ci-" + $b.ten + ".yml")
        Set-Content -LiteralPath $tep -Encoding utf8NoBOM -Value ("jobs:`n  gate-x:`n    timeout-minutes: " + $b.v + "`n  gate-y:`n    timeout-minutes: 10`n")
        $r = & $DocTran $tep
        if ($null -eq $b.phut) {
            if ($r -is [int]) { throw "bien the $($b.ten) phai bi TU CHOI, lai doc ra $r phut" }
            if ($r -notmatch '^TU_CHOI rc=3 TU_CHOI gate-x ') { throw "bien the $($b.ten) tu choi sai cho: $r" }
        } else {
            if ($r -isnot [int] -or $r -ne $b.phut) { throw "bien the $($b.ten) phai doc $($b.phut) phut, duoc: $r" }
            if (-not (& $DuHan 14400 $r)) { throw "bien the $($b.ten): HanGiay 14400 phai du cho $r phut" }
        }
    }
    # Trần Windows 240 của biểu thức đóng băng: HanGiay < 14400 phải bị coi là THIẾU; mặc định hiện hành phải ≥ 14400.
    if (& $DuHan 14399 240) { throw 'HanGiay 14399 < 14400 ma van duoc coi la du cho tran Windows 240' }
    if (& $DuHan 9000 240) { throw 'HanGiay 9000 (mac dinh cu) ma van duoc coi la du cho tran Windows 240' }
    if (-not (& $DuHan $mac 240)) { throw "HanGiay mac dinh $mac s < 14400 s cua tran Windows 240" }
}

Ca 't10 goc kho co [ ] => bao dung nguyen nhan, khong bao "khong tim thay goc"' {
    $k = Dung-Kho
    $moi = Join-Path (Split-Path $k) 'b[1]'
    New-Item -ItemType Directory -Force -Path $moi | Out-Null
    & git clone -q $k (Join-Path $moi 'k')
    if ($LASTEXITCODE -ne 0) { throw "git clone vao duong dan co [ ] that bai (rc=$LASTEXITCODE)" }
    $a = Chay (Join-Path $moi 'k')
    if ($a.ra -match 'không tìm thấy gốc kho') { throw 'goc CO THAT ma bao "khong tim thay goc" (Test-Path doc [1] thanh mau)' }
    if ($a.rc -ne 2 -or $a.ra -notmatch 'wildcard') { throw "khong noi dung nguyen nhan wildcard (rc=$($a.rc))" }
}

# Nạp NGUYÊN VĂN `Chay-Cong` từ AST, cho `Start-Process` một đồ giả GIỮ TRẠNG THÁI: không bao giờ thoát,
# `Kill` ném (ca `taskkill Access denied` của CLAUDE.md). Trên nền thật không dựng được tiến trình giết-không-chết.
Ca 't11 Kill nem + tien trinh con song => khong in "DA GIET"' {
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $fn = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Chay-Cong' }, $true)
    if (-not $fn) { throw 'khong thay ham Chay-Cong trong script' }
    $d = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $d
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    $h = Join-Path $d 'h.ps1'
    Set-Content -LiteralPath $h -Encoding utf8NoBOM -Value (@'
Set-StrictMode -Version Latest
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$KetQua = New-Object System.Collections.ArrayList
$NhatKy = $PSScriptRoot; $Goc = $PSScriptRoot; $HanGiay = 1; $ChiTiet = $false
$script:SoKill = 0
function Start-Process {
    $o = [pscustomobject]@{ HasExited = $false; ExitCode = $null }
    $o | Add-Member -MemberType ScriptMethod -Name WaitForExit -Value { $false }
    $o | Add-Member -MemberType ScriptMethod -Name Kill -Value { $script:SoKill++; throw 'Access is denied' }
    return $o
}
'@ + "`n" + $fn.Extent.Text + "`n" + @'
Chay-Cong -Ten 'gia' -Tep 'khong-co' -DoiSo @()
Write-Host ("TRANG_THAI=" + $KetQua[0].TrangThai + " SO_KILL=" + $script:SoKill)
'@)
    $ra = (Doc-Utf8 { & $PwshExe -NoProfile -File $h 2>&1 } | ForEach-Object { "$_" }) -join "`n"
    if ($ra -notmatch 'TRANG_THAI=KHÔNG ĐO ĐƯỢC SO_KILL=[1-9]') { throw "harness khong chay toi Kill: $ra" }
    if ($ra -match 'ĐÃ GIẾT') { throw 'Kill nem, tien trinh con song ma van in "DA GIET"' }
}

Ca 't12 -HanGiay 0 bi tu choi, khong thanh "TREO > 0s"' {
    $k = Dung-Kho
    $a = Chay $k @('-HanGiay', '0')
    if ($a.ra -match 'TREO\s+>\s*0s') { throw 'HanGiay 0 duoc nhan: moi cong "TREO > 0s"' }
    if ($a.rc -eq 0 -or $a.ra -notmatch 'HanGiay') { throw "HanGiay 0 khong bi tu choi dung cho (rc=$($a.rc))" }
}

Ca 't13 bien moi truong / [include] de core.abbrev => rc=4, khong in "→ 7" suong' {
    $k = Dung-Kho
    $a = Chay $k @() @{ GIT_CONFIG_COUNT = '1'; GIT_CONFIG_KEY_0 = 'core.abbrev'; GIT_CONFIG_VALUE_0 = '8' }
    if ($a.rc -ne 4 -or $a.ra -notmatch 'KHÔNG ĐẶT ĐƯỢC') { throw "git dung abbrev 8 ma script bao nep dung (rc=$($a.rc))" }
    # Đường thứ hai, chốt riêng: `[include]` nằm SAU `[core]` trong `.git/config` ⇒ thắng giá trị `--local` vừa ghi.
    $k2 = Dung-Kho
    $inc = Join-Path (Split-Path $k2) 'inc.gitconfig'
    Set-Content -LiteralPath $inc -Value "[core]`n`tabbrev = 8" -Encoding utf8NoBOM
    & git -C $k2 config --local include.path $inc
    $b = Chay $k2
    if ($b.rc -ne 4 -or $b.ra -notmatch 'KHÔNG ĐẶT ĐƯỢC') { throw "[include] de abbrev 8 ma script bao nep dung (rc=$($b.rc))" }
    # Đường thứ ba, chốt riêng: biến `GIT_CONFIG` (legacy) làm `--local` ghi trượt (rc=129) và `--get` CHỈ đọc tệp ấy —
    # tệp nói 7 trong khi mọi lệnh git khác dùng 8 từ `[include]`.
    $k3 = Dung-Kho
    $inc3 = Join-Path (Split-Path $k3) 'inc.gitconfig'
    Set-Content -LiteralPath $inc3 -Value "[core]`n`tabbrev = 8" -Encoding utf8NoBOM
    & git -C $k3 config --local include.path $inc3
    $leg = Join-Path (Split-Path $k3) 'legacy.gitconfig'
    Set-Content -LiteralPath $leg -Value "[core]`n`tautocrlf = false`n`teol = lf`n`tabbrev = 7" -Encoding utf8NoBOM
    $c = Chay $k3 @() @{ GIT_CONFIG = $leg }
    if ($c.rc -ne 4 -or $c.ra -notmatch 'KHÔNG ĐẶT ĐƯỢC') { throw "GIT_CONFIG legacy che abbrev 8 ma script bao nep dung (rc=$($c.rc))" }
}

Ca 't14 bundle treo qua HanGiay => khong DAT, khong cho tron' {
    $k = Dung-Kho
    $w = [Diagnostics.Stopwatch]::StartNew()
    $a = Chay $k @('-Muc', 'day-du', '-HanGiay', '3') @{ STUB_BUNDLE = 'ngu'; STUB_NGU = '30' }
    $w.Stop()
    if ($a.ra -match 'release-bundle tất định\s+rc=0') { throw 'bundle treo ma tat dinh DAT' }
    if ($w.Elapsed.TotalSeconds -ge 45) { throw "bundle khong co han gio: cho $([math]::Round($w.Elapsed.TotalSeconds))s voi HanGiay 3" }
}

Ca 't15 zip cu KHONG xoa duoc + bundle rc=0 khong ghi => khong DAT' {
    $k = Dung-Kho
    $b = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'same' }
    if ($b.rc -ne 0) { throw "nen: luot same phai DAT, rc=$($b.rc)" }
    $dist = Join-Path $k 'dist'
    $zip = @((Join-Path $dist 'a.zip'), (Join-Path $dist 'b.zip'))
    $do = Join-Path $dist 'do.zip'
    Set-Content -LiteralPath $do -Value 'x'
    $mo = @(); $go = $null
    try {
        if ($IsWindows) {
            foreach ($f in $zip + $do) { $mo += [IO.File]::Open($f, 'Open', 'Read', 'Read') }   # không FileShare.Delete
        } elseif ((& id -u) -eq '0') {
            & chattr +i @($zip + $do) 2>$null; $go = { & chattr -i @($zip + $do) 2>$null }
        } else {
            & chmod 0555 $dist; $go = { & chmod 0755 $dist }
        }
        # TỆP DÒ: khoá không có tác dụng trên nền này thì ca KHÔNG ĐO ĐƯỢC — ĐỎ, không bỏ qua êm.
        Remove-Item -LiteralPath $do -Force -ErrorAction SilentlyContinue
        if (-not (Test-Path -LiteralPath $do)) { throw 'KHONG DO DUOC: khong dung duoc tep khong xoa duoc tren nen nay' }
        $a = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'none' }
    } finally {
        foreach ($m in $mo) { $m.Dispose() }
        if ($go) { & $go }
    }
    if ($a.ra -match 'release-bundle tất định\s+rc=0') { throw "zip CU khong xoa duoc ma tat dinh DAT (rc_script=$($a.rc))" }
    if ($a.rc -eq 0) { throw 'rc=0 khi tat dinh khong do duoc' }
}

# Cổng thoát NGAY nhưng để lại CHÁU giữ stdout: hạn giờ phải phủ cả phần xả luồng (Start-Process trên Unix đọc qua
# ỐNG, `WaitForExit()` không hạn chờ EOF). Windows chuyển hướng bằng handle tệp ⇒ vế trạng thái chỉ đòi ngoài Windows.
# Đo phần chờ THÊM so với một lượt nền cùng tham số: trần tuyệt đối 40 s để lọt một bản xả cố định 30 s — gấp 6 lần
# `-HanGiay 5` (đo: 34 s vẫn ĐẠT). Vế trạng thái đọc MÃ THOÁT, không chỉ đọc chữ: một bản in "TREO" mà vẫn đếm ĐẠT
# thì script thoát 0 (đo).
Ca 't16 cong thoat ngay, CHAU giu stdout => khong treo qua -HanGiay' {
    $k0 = Dung-Kho
    $w0 = [Diagnostics.Stopwatch]::StartNew(); $null = Chay $k0 @('-HanGiay', '5'); $w0.Stop()
    $k = Dung-Kho
    $pidf = Join-Path (Split-Path $k) 'chau.pid'
    Set-Content -LiteralPath (Join-Path $k 'ops/cong_cu.py') -Encoding utf8NoBOM -Value @'
import os, subprocess, sys
if sys.argv[1:2] == ["kiem-tra"]:
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    open(os.environ["STUB_CHAU_PID"], "w").write(str(p.pid))
sys.exit(0)
'@
    $w = [Diagnostics.Stopwatch]::StartNew()
    try { $a = Chay $k @('-HanGiay', '5') @{ STUB_CHAU_PID = $pidf } }
    finally {
        $w.Stop()
        if (Test-Path -LiteralPath $pidf) { Stop-Process -Id ([int](Get-Content -LiteralPath $pidf)) -Force -ErrorAction SilentlyContinue }
    }
    $them = $w.Elapsed.TotalSeconds - $w0.Elapsed.TotalSeconds
    if ($them -ge 15) { throw "cong thoat roi ma cho CHAU them $([math]::Round($them))s so voi luot nen $([math]::Round($w0.Elapsed.TotalSeconds))s (HanGiay 5)" }
    if (-not $IsWindows -and $a.ra -match 'cong_cu kiem-tra\s+rc=0') { throw 'CHAU con giu stdout ma cong van DAT' }
    if (-not $IsWindows -and $a.rc -ne 4) { throw "CHAU con giu stdout ma rc_script=$($a.rc), mong 4 (KHONG DO DUOC)" }
}

# Lõi của cổng: hai lần build ra zip KHÁC nhau ⇒ ĐỎ. Mọi ca khác dùng stub ghi CÙNG byte, nên bỏ `$ha -eq $hb` không ca nào thấy.
Ca 't17 hai zip KHAC nhau => tat dinh DO' {
    $k = Dung-Kho
    $a = Chay $k @('-Muc', 'day-du') @{ STUB_BUNDLE = 'khac' }
    if ($a.ra -notmatch 'release-bundle tất định\s+rc=1' -or $a.rc -eq 0) { throw "a.zip khac b.zip ma tat dinh khong DO (rc_script=$($a.rc))" }
}

# Cổng ĐỎ (rc=1) mà để lại CHÁU giữ stdout — hai sự cố hay đi cùng nhau (ca hỏng bỏ dở phần dọn). rc đã đọc từ chính
# tiến trình ⇒ vẫn ĐỎ; hạ thành KHÔNG ĐO ĐƯỢC là exit 4 + "ĐỎ 0" + log cổng không in (đo trên 131c608).
Ca 't18 cong rc=1 + CHAU giu stdout => van DO, in log' {
    $k = Dung-Kho
    $pidf = Join-Path (Split-Path $k) 'chau.pid'
    Set-Content -LiteralPath (Join-Path $k 'ops/cong_cu.py') -Encoding utf8NoBOM -Value @'
import os, subprocess, sys
if sys.argv[1:2] == ["kiem-tra"]:
    import time
    print("DONG-LOI-CUA-CONG-T18", flush=True)
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    open(os.environ["STUB_CHAU_PID"], "w").write(str(p.pid))
    time.sleep(3)
    sys.exit(1)
sys.exit(0)
'@
    try { $a = Chay $k @('-HanGiay', '5') @{ STUB_CHAU_PID = $pidf } }
    finally { if (Test-Path -LiteralPath $pidf) { Stop-Process -Id ([int](Get-Content -LiteralPath $pidf)) -Force -ErrorAction SilentlyContinue } }
    if ($a.rc -ne 1) { throw "cong rc=1 ma rc_script=$($a.rc), mong 1 (DO)" }
    if ($a.ra -notmatch 'DONG-LOI-CUA-CONG-T18') { throw 'cong DO ma log cua no khong duoc in' }
    # Ngoài Windows script chờ cháu tới hạn 5 s. Cổng thoát ở giây 3 nên hạn CÒN LẠI ≈ 2 s: cột thời lượng ≈ 5 s — không phải 3
    # (bỏ phần chờ), không phải 3 + 5 (xả bằng CẢ hạn: đo 8,1 s), 13 s (xả 2×HanGiay), 15 s (sàn 12 s). Số in theo văn hoá của máy:
    # locale vi_VN in `5,1s` (đo: regex chỉ nhận dấu chấm ĐỎ oan 1/6 lượt dưới tải) — lỗi ấy chập chờn theo phép làm tròn, nên bộ
    # đọc tự kiểm trên một dòng CỐ ĐỊNH trước khi đọc dòng thật.
    $reGiay = 'cong_cu kiem-tra\s+rc=1\s+(\d+(?:[.,]\d+)?)s'
    if ('  cong_cu kiem-tra   rc=1        5,1s  ĐỎ' -notmatch $reGiay) { throw 'bo doc cot thoi luong khong nhan dau phay thap phan (locale vi_VN)' }
    if (-not $IsWindows) {
        $m = [regex]::Match($a.ra, $reGiay)
        if (-not $m.Success) { throw 'khong thay cot thoi luong cua cong_cu kiem-tra' }
        $g = [double]($m.Groups[1].Value -replace ',', '.')
        if ($g -lt 4.5 -or $g -gt 7.5) { throw "cot thoi luong ${g}s ngoai [4.5; 7.5] (HanGiay 5, cong thoat o giay 3)" }
    }
}

# rc KHÔNG đọc được (`ExitCode` = $null — lỗi handle của Start-Process trên Windows; getter ném cũng ra $null) phải là KHÔNG ĐO ĐƯỢC
# ở đường CHUNG, không chỉ ở nhánh xả-quá-hạn (đo trên bd62cad: `rc=  0.1s ĐỎ`, exit 1). Nạp NGUYÊN VĂN `Chay-Cong` như t11.
Ca 't19 ExitCode khong doc duoc => KHONG DO DUOC, khong DO' {
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $fn = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Chay-Cong' }, $true)
    if (-not $fn) { throw 'khong thay ham Chay-Cong trong script' }
    $d = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $d
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    $h = Join-Path $d 'h.ps1'
    Set-Content -LiteralPath $h -Encoding utf8NoBOM -Value (@'
Set-StrictMode -Version Latest
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$KetQua = New-Object System.Collections.ArrayList
$NhatKy = $PSScriptRoot; $Goc = $PSScriptRoot; $HanGiay = 5; $ChiTiet = $false
function Start-Process {
    $o = [pscustomobject]@{ HasExited = $true; ExitCode = $null }
    $o | Add-Member -MemberType ScriptMethod -Name WaitForExit -Value { $true }
    $o | Add-Member -MemberType ScriptMethod -Name WaitForExitAsync -Value { [Threading.Tasks.Task]::CompletedTask }
    return $o
}
'@ + "`n" + $fn.Extent.Text + "`n" + @'
Chay-Cong -Ten 'gia' -Tep 'khong-co' -DoiSo @()
Write-Host ("TRANG_THAI=" + $(switch ($KetQua[0].TrangThai) { 'ĐẠT' { 'DAT' } 'ĐỎ' { 'DO' } 'KHÔNG ĐO ĐƯỢC' { 'KDD' } default { '?' } }))
'@)
    $ra = (Doc-Utf8 { & $PwshExe -NoProfile -File $h 2>&1 } | ForEach-Object { "$_" }) -join "`n"
    if ($ra -notmatch 'TRANG_THAI=') { throw "harness khong chay toi het Chay-Cong: $ra" }
    if ($ra -notmatch 'TRANG_THAI=KDD') { throw "ExitCode null o duong chung ma khong ra KHONG DO DUOC: $ra" }
    # Cột rc in `-`, không in TRỐNG (bản vá lượt 5 khai vậy; thiếu vế này thì gỡ nó vẫn 20/20).
    if ($ra -notmatch 'gia\s+rc=-\s') { throw "ExitCode null ma cot rc khong in '-': $ra" }
}

# Đo được trên MỌI nền: đặt console 437 (mặc định kiểu Windows) ngay trong ca rồi đòi `Chay` vẫn thấy chữ tiếng Việt của script.
Ca 't20 console code page 437 => van doc dung output UTF-8 cua script' {
    $k = Dung-Kho
    New-Item -ItemType File -Path (Join-Path $k '.git/config.lock') | Out-Null
    $enc = [Console]::OutputEncoding
    try {
        try { [Console]::OutputEncoding = [Text.Encoding]::GetEncoding(437) } catch { throw "KHONG DO DUOC: khong dat duoc code page 437 ($($_.Exception.Message))" }
        $a = Chay $k
    } finally {
        [Console]::OutputEncoding = $enc
        Remove-Item -LiteralPath (Join-Path $k '.git/config.lock') -Force -ErrorAction SilentlyContinue
    }
    if ($a.ra -notmatch 'KHÔNG ĐẶT ĐƯỢC') { throw 'console 437: output UTF-8 cua script bi giai ma thanh rac' }
}

# `AL_DICH` lên ĐẦU PATH SAU khi Tim-Python đã kiểm Python, mà cổng Python gọi theo TÊN: nếu nó là TEMP dùng chung (`/tmp/` 1777
# trên Linux) thì ai cũng đặt được `python` vào `<TEMP>/actionlint` ⇒ Python đã kiểm ≠ Python được chạy (cùng lớp t8, đường thứ ba).
Ca 't21 python gia trong <TEMP>/actionlint => cong Python khong DAT' {
    $k = Dung-Kho
    $tam = Join-Path (Split-Path $k) 'tmp'
    $al = Join-Path $tam 'actionlint'
    New-Item -ItemType Directory -Force -Path $al | Out-Null
    foreach ($n in 'py', 'python', 'python3') {
        if ($IsWindows) { Set-Content -LiteralPath (Join-Path $al "$n.cmd") -Value '@exit /b 0' -Encoding ascii }
        else {
            $f = Join-Path $al $n
            Set-Content -LiteralPath $f -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
            & chmod +x $f
        }
    }
    $a = Chay $k @() @{ TMPDIR = $tam; TEMP = $tam; TMP = $tam; STUB_RC_cong_cu_py = '1' }
    if ($a.ra -notmatch 'cong_cu kiem-tra\s+rc=1') { throw "python gia trong TEMP/actionlint duoc chon, cong Python khong chay that (rc_script=$($a.rc))" }
}

# Gốc kho chứa dấu phân cách PATH của nền ⇒ AL_DICH (DẪN TỪ gốc) vỡ đôi trên PATH: tiền tố lên ĐẦU PATH của script VÀ của
# wrapper lease. Đo trên c8c2c6a: `python` giả trong tiền tố ⇒ 6/6 cổng ĐẠT, rc=0. Từ chối như gốc có wildcard (t10).
Ca 't22 goc kho co dau phan cach PATH => rc=2, noi dung nguyen nhan' {
    $k = Dung-Kho
    $moi = Join-Path (Split-Path $k) ('a' + $Sep + 'b')
    New-Item -ItemType Directory -Force -Path $moi | Out-Null
    & git clone -q $k (Join-Path $moi 'k')
    if ($LASTEXITCODE -ne 0) { throw "git clone vao duong dan co dau phan cach PATH that bai (rc=$LASTEXITCODE)" }
    New-Item -ItemType Directory -Force -Path (Join-Path $moi (Join-Path 'k' (Join-Path 'dist' 'actionlint'))) | Out-Null
    $a = Chay (Join-Path $moi 'k')
    if ($a.rc -ne 2 -or $a.ra -notmatch 'phân cách PATH') { throw "goc co dau phan cach PATH ma khong bi tu choi dung cho (rc=$($a.rc))" }
}

# Tim-Python trả `.Source` của tệp ĐÃ KIỂM, không trả TÊN: sau nó `dist/actionlint` lên ĐẦU PATH, nên `python` theo tên lúc chạy cổng
# có thể là tệp KHÁC (đo trên c8c2c6a: `python` giả trong `dist/actionlint` ⇒ 6/6 ĐẠT, rc=0). Đường vào ấy nay bị danh sách CHO PHÉP
# chặn trước (t25), nên ca đo THẲNG trên hàm — nạp NGUYÊN VĂN `Tim-Python` từ AST như t11 — để chốt này có ca riêng.
Ca 't23 Tim-Python tra DUONG DAN tep da kiem, khong tra TEN' {
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $fn = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Tim-Python' }, $true)
    if (-not $fn) { throw 'khong thay ham Tim-Python trong script' }
    $d = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $d
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    $h = Join-Path $d 'h.ps1'
    Set-Content -LiteralPath $h -Encoding utf8NoBOM -Value ("Set-StrictMode -Version Latest`n" + $fn.Extent.Text + "`n" +
        '$p = Tim-Python; Write-Host ("TEN=" + $(if ($p) { $p.Ten } else { "(null)" }))')
    $ra = (Doc-Utf8 { & $PwshExe -NoProfile -File $h 2>&1 } | ForEach-Object { "$_" }) -join "`n"
    $m = [regex]::Match($ra, '(?m)^TEN=(.+)$')
    if (-not $m.Success -or $m.Groups[1].Value.Trim() -eq '(null)') { throw "harness khong tim duoc Python: $ra" }
    # Có dấu cheo ⇒ đường dẫn (`.Source` tuyệt đối, hoặc tương đối khi PATH có mục tương đối); không có ⇒ TÊN.
    $ten = $m.Groups[1].Value.Trim()
    if ($ten.IndexOfAny([char[]]@('/', '\')) -lt 0) { throw "Tim-Python tra TEN '$ten', khong tra duong dan tep da kiem" }
}

# Tệp THEO DÕI dưới `dist/actionlint` (bị `.gitignore`, chỉ vào được bằng `git add -f`) là dữ liệu của NHÁNH, mà thư mục ấy lên
# ĐẦU PATH của wrapper lease (gọi `python` theo tên). Đo trên c8c2c6a với wrapper thật: lease ĐẠT dù bộ test thoát 1.
Ca 't24 tep THEO DOI duoi dist/actionlint => rc=2' {
    $k = Dung-Kho
    $al = Join-Path $k (Join-Path 'dist' 'actionlint')
    New-Item -ItemType Directory -Force -Path $al | Out-Null
    Set-Content -LiteralPath (Join-Path $al 'python') -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
    & git -C $k add -f -- dist/actionlint
    & git -C $k -c user.email=t@t -c user.name=t commit -qm theo-doi
    $a = Chay $k
    if ($a.rc -ne 2 -or $a.ra -notmatch 'THEO DÕI') { throw "dist/actionlint co tep theo doi ma khong bi tu choi (rc=$($a.rc))" }
}

# Thư mục đầu PATH (của script lẫn wrapper lease, vốn gọi `python` theo tên) chỉ được chứa TÊN mà installer sinh ra — danh sách
# CHO PHÉP. Hai đường git KHÔNG thấy (tệp, symlink `dist` CHƯA theo dõi), mỗi đường một lượt. Lượt 8 đo trên 623864e với wrapper +
# installer thật: symlink `dist` THEO DÕI ⇒ `lease-publish selftest` ĐẠT dù bộ test thoát 1 (131c2e7: ĐỎ) — dạng THEO DÕI nay do
# chốt `ls-files` chặn trước (t27).
Ca 't25 dist/actionlint chua thu installer khong sinh ra => rc=2' {
    $k = Dung-Kho
    $al = Join-Path $k (Join-Path 'dist' 'actionlint')
    New-Item -ItemType Directory -Force -Path $al | Out-Null
    Set-Content -LiteralPath (Join-Path $al 'python') -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
    $a = Chay $k
    if ($a.rc -ne 2 -or $a.ra -notmatch 'installer không sinh ra') { throw "python CHUA theo doi trong dist/actionlint ma khong bi tu choi (rc=$($a.rc))" }
    # Symlink/junction `dist` CHƯA theo dõi — thứ git không thấy (`ls-files -- dist` rỗng), nên chỉ danh sách CHO PHÉP chặn được.
    # (Symlink `dist` THEO DÕI thì chốt `ls-files` chặn trước — t27.)
    $k2 = Dung-Kho
    $t = Join-Path $k2 (Join-Path 'tools' 'actionlint')
    New-Item -ItemType Directory -Force -Path $t | Out-Null
    Set-Content -LiteralPath (Join-Path $t 'python') -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
    if ($IsWindows) { New-Item -ItemType Junction -Path (Join-Path $k2 'dist') -Target (Join-Path $k2 'tools') | Out-Null }
    else { & ln -s tools (Join-Path $k2 'dist') }
    if (@(& git -C $k2 ls-files -- 'dist').Count -ne 0 -or
        -not (Test-Path -LiteralPath (Join-Path $k2 (Join-Path 'dist' (Join-Path 'actionlint' 'python'))))) {
        throw 'KHONG DO DUOC: kho gia khong dung duoc symlink dist CHUA theo doi tro toi actionlint/python' }
    $b = Chay $k2
    # Từ lượt Codex 5479765901 chốt reparse-point (t36) chặn TRƯỚC danh sách CHO PHÉP: symlink `dist` chưa theo dõi bị từ chối dù đích có gì.
    if ($b.rc -ne 2 -or $b.ra -notmatch 'symlink/junction') { throw "symlink dist tro sang thu muc co python ma khong bi tu choi (rc=$($b.rc))" }
}

# `-FilePath` của Start-Process là MẪU: đường dẫn công cụ chứa `[ ]` làm nó chạy tệp KHÁC tệp đã kiểm (đo trên 623864e: đã kiểm
# `…/p[1]/python`, chạy `…/p1/python` ⇒ 6/6 ĐẠT, rc=0; bash dưới `b[1]` cũng vậy, có sẵn từ trước). Nạp NGUYÊN VĂN `Chay-Cong` như
# t19; Start-Process giả ĐẾM lời gọi và trả rc=0, nên thiếu chốt thì ca thấy `ĐẠT` + một lời gọi.
Ca 't26 duong dan cong cu co wildcard => khong goi Start-Process, KHONG DO DUOC' {
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $fn = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Chay-Cong' }, $true)
    if (-not $fn) { throw 'khong thay ham Chay-Cong trong script' }
    $d = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $d
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    $h = Join-Path $d 'h.ps1'
    Set-Content -LiteralPath $h -Encoding utf8NoBOM -Value (@'
Set-StrictMode -Version Latest
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$KetQua = New-Object System.Collections.ArrayList
$NhatKy = $PSScriptRoot; $Goc = $PSScriptRoot; $HanGiay = 5; $ChiTiet = $false
$script:SoGoi = 0
function Start-Process {
    $script:SoGoi++
    $o = [pscustomobject]@{ HasExited = $true; ExitCode = 0 }
    $o | Add-Member -MemberType ScriptMethod -Name WaitForExit -Value { $true }
    $o | Add-Member -MemberType ScriptMethod -Name WaitForExitAsync -Value { [Threading.Tasks.Task]::CompletedTask }
    return $o
}
'@ + "`n" + $fn.Extent.Text + "`n" + @'
Chay-Cong -Ten 'gia' -Tep (Join-Path (Join-Path $PSScriptRoot 'p[1]') 'python') -DoiSo @()
Write-Host ("TRANG_THAI=" + $(switch ($KetQua[0].TrangThai) { 'ĐẠT' { 'DAT' } 'ĐỎ' { 'DO' } 'KHÔNG ĐO ĐƯỢC' { 'KDD' } default { '?' } }) + " SO_GOI=" + $script:SoGoi)
'@)
    $ra = (Doc-Utf8 { & $PwshExe -NoProfile -File $h 2>&1 } | ForEach-Object { "$_" }) -join "`n"
    if ($ra -notmatch 'TRANG_THAI=') { throw "harness khong chay toi het Chay-Cong: $ra" }
    if ($ra -notmatch 'TRANG_THAI=KDD SO_GOI=0') { throw "duong dan co wildcard van duoc dua cho Start-Process: $ra" }
}

# `dist` THEO DÕI ở hai dạng mà `ls-files -- dist/actionlint` không thấy, mỗi dạng một lượt, kèm `actionlint` giả — TÊN nằm trong danh
# sách CHO PHÉP, nên chỉ chốt `ls-files` cản được. Đo trên f1f753b với cổng `cong_cu kiem-tra` THẬT và symlink `dist` theo dõi: ĐẠT,
# script rc=0 (không có actionlint: cổng rc=3 ĐỎ). Windows: symlink theo dõi đòi `core.symlinks`, nên lượt ấy ghi mục 120000 vào index.
Ca 't27 dist THEO DOI (symlink dist, DIST/...) kem actionlint gia => rc=2' {
    $k = Dung-Kho
    $t = Join-Path $k (Join-Path 'tools' 'actionlint')
    New-Item -ItemType Directory -Force -Path $t | Out-Null
    Set-Content -LiteralPath (Join-Path $t 'actionlint') -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
    & git -C $k add -A
    if ($IsWindows) {
        # Blob của symlink phải đúng 5 byte `tools`: dẫn chuỗi qua ỐNG vào lệnh ngoài thì pwsh THÊM dấu xuống dòng của nền (đo trên
        # Linux: blob 6 byte, checkout ra symlink trỏ tới `tools` + LF — treo). Ghi tệp tạm KHÔNG xuống dòng rồi băm nó.
        $dich = Join-Path (Split-Path $k) 'dich-symlink'
        [IO.File]::WriteAllBytes($dich, [Text.Encoding]::ASCII.GetBytes('tools'))
        $sha = @(& git -C $k hash-object -w --no-filters -- $dich)[0]
        & git -C $k update-index --add --cacheinfo "120000,$sha,dist"
    } else {
        & ln -s tools (Join-Path $k 'dist')
        & git -C $k add -A
    }
    & git -C $k -c user.email=t@t -c user.name=t commit -qm symlink
    if (@(& git -C $k ls-files -- 'dist/actionlint').Count -ne 0 -or @(& git -C $k ls-files -- 'dist').Count -ne 1 -or
        [string]@(& git -C $k cat-file -s ':dist')[0] -ne '5') {
        throw 'KHONG DO DUOC: kho gia khong dung duoc symlink dist -> tools THEO DOI ma ls-files dist/actionlint rong' }
    $a = Chay $k
    if ($a.rc -ne 2 -or $a.ra -notmatch 'THEO DÕI') { throw "symlink dist THEO DOI kem actionlint gia ma khong bi tu choi (rc=$($a.rc))" }
    # `GIT_LITERAL_PATHSPECS` đọc pathspec NGUYÊN VĂN: dạng `:(icase)dist` thành tên tệp lạ ⇒ rỗng ⇒ lọt; cờ `--icase-pathspecs` thì
    # git từ chối (rc=128) ⇒ phải rc=2.
    $c = Chay $k @() @{ GIT_LITERAL_PATHSPECS = '1' }
    if ($c.rc -ne 2 -or $c.ra -notmatch 'không hỏi được git') { throw "GIT_LITERAL_PATHSPECS lam chot ls-files mu (rc=$($c.rc))" }
    # `DIST/…` theo dõi: trên hệ tệp không phân biệt hoa thường (NTFS, APFS) nó CHÍNH LÀ `dist/actionlint`.
    $k2 = Dung-Kho
    $al = Join-Path $k2 (Join-Path 'DIST' 'actionlint')
    New-Item -ItemType Directory -Force -Path $al | Out-Null
    Set-Content -LiteralPath (Join-Path $al 'actionlint') -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
    & git -C $k2 add -f -- DIST
    & git -C $k2 -c user.email=t@t -c user.name=t commit -qm hoa-thuong
    if (@(& git -C $k2 ls-files -- 'dist/actionlint').Count -ne 0 -or @(& git -C $k2 ls-files -- 'DIST').Count -ne 1) {
        throw 'KHONG DO DUOC: kho gia khong dung duoc DIST/actionlint THEO DOI ma ls-files dist/actionlint rong' }
    $b = Chay $k2
    if ($b.rc -ne 2 -or $b.ra -notmatch 'THEO DÕI') { throw "DIST/actionlint THEO DOI ma khong bi tu choi (rc=$($b.rc))" }
}

# Danh sách CHO PHÉP là của NỀN ĐANG CHẠY, không phải hợp hai nền. Gói Windows ghim chỉ có `actionlint.exe`, nên `actionlint` KHÔNG
# đuôi ở đó không bao giờ bị lượt cài giải nén đè — và `ops/cai_actionlint.sh` còn chọn nó TRƯỚC `.exe` để đối chiếu bản (đo trên
# 543f2e8: installer thật, `AL_NEN=Windows`, gói Windows thật, `actionlint` giả in `1.7.7` ⇒ rc=0, băm tệp giả không đổi; danh sách
# hợp hai nền cho nó qua). Lượt 1: tên chỉ nền KHÁC sinh ra ⇒ rc=2. Lượt 2 (đối chứng): đúng bộ tên installer sinh ra trên nền này
# ⇒ KHÔNG bị chặn — thiếu lượt này thì một danh sách RỖNG hay thiếu tên vẫn qua ca.
Ca 't28 dist/actionlint chua ten cua NEN KHAC => rc=2; ten cua nen nay => qua' {
    $khac = if ($IsWindows) { 'actionlint' } else { 'actionlint.exe' }
    $nay  = if ($IsWindows) { @('actionlint.exe', 'goi.zip', 'goi_giai_nen.zip') } else { @('actionlint', 'goi.gz', 'goi_giai_nen.tar.gz') }
    $k = Dung-Kho
    $al = Join-Path $k (Join-Path 'dist' 'actionlint')
    New-Item -ItemType Directory -Force -Path $al | Out-Null
    Set-Content -LiteralPath (Join-Path $al $khac) -Value "#!/bin/sh`necho 1.7.7" -Encoding utf8NoBOM
    $a = Chay $k
    if ($a.rc -ne 2 -or $a.ra -notmatch "installer không sinh ra: $([regex]::Escape($khac))") {
        throw "ten cua nen khac '$khac' trong dist/actionlint ma khong bi tu choi (rc=$($a.rc))" }
    $k2 = Dung-Kho
    $al2 = Join-Path $k2 (Join-Path 'dist' 'actionlint')
    foreach ($d in 'docs', 'man') { New-Item -ItemType Directory -Force -Path (Join-Path $al2 $d) | Out-Null }
    foreach ($f in @('LICENSE.txt', 'README.md') + $nay) { Set-Content -LiteralPath (Join-Path $al2 $f) -Value 'x' -Encoding utf8NoBOM }
    $b = Chay $k2
    if ($b.rc -ne 0 -or $b.ra -match 'installer không sinh ra') { throw "bo ten installer sinh ra tren nen nay bi chan (rc=$($b.rc))" }
}

# `dist` THEO DÕI là dữ liệu của nhánh: script phải từ chối nó TRƯỚC khi ghi bất cứ gì qua nó. Đo trên eba9b1d: thư mục nhật ký
# `dist/cong-windows` được tạo TRƯỚC chốt `ls-files` ⇒ symlink `dist` theo dõi sang `tools` làm `tools/cong-windows` mọc ra, rồi
# mới rc=2. Windows: mục 120000 trong index (như t27) cộng junction `dist` → `tools`, để cây làm việc đi qua đúng đích ấy.
Ca 't29 dist THEO DOI => tu choi TRUOC khi ghi qua no' {
    $k = Dung-Kho
    $t = Join-Path $k 'tools'
    New-Item -ItemType Directory -Force -Path $t | Out-Null
    Set-Content -LiteralPath (Join-Path $t 'giu') -Value 'x' -Encoding utf8NoBOM
    & git -C $k add -A
    if ($IsWindows) {
        $dich = Join-Path (Split-Path $k) 'dich-symlink'
        [IO.File]::WriteAllBytes($dich, [Text.Encoding]::ASCII.GetBytes('tools'))
        $sha = @(& git -C $k hash-object -w --no-filters -- $dich)[0]
        & git -C $k update-index --add --cacheinfo "120000,$sha,dist"
        New-Item -ItemType Junction -Path (Join-Path $k 'dist') -Target $t | Out-Null
    } else {
        & ln -s tools (Join-Path $k 'dist')
        & git -C $k add -A
    }
    & git -C $k -c user.email=t@t -c user.name=t commit -qm symlink
    if (@(& git -C $k ls-files -- 'dist').Count -ne 1 -or -not (Test-Path -LiteralPath (Join-Path $k (Join-Path 'dist' 'giu')))) {
        throw 'KHONG DO DUOC: kho gia khong dung duoc dist THEO DOI di qua tools' }
    $a = Chay $k
    if ($a.rc -ne 2 -or $a.ra -notmatch 'THEO DÕI') { throw "dist THEO DOI ma khong bi tu choi (rc=$($a.rc))" }
    $sot = @(Get-ChildItem -LiteralPath $t -Force | Where-Object { $_.Name -ne 'giu' } | ForEach-Object Name)
    if ($sot.Count -gt 0) { throw "script ghi qua dist THEO DOI TRUOC khi tu choi: tools/$($sot -join ', tools/')" }
}

# `env:` của bước cổng là một phần của lệnh. Vế tĩnh (đúng ở cả hai phía merge): mọi khoá `env` — tầng workflow, job VÀ bước — của
# job `gate*` trong ci.yml và của mọi job trong `ci-dot-bien-du.yml` (lượt tuần; nhánh gốc d553efa chưa có tệp ấy) phải có mặt trong
# script (hằng chuỗi hoặc `$env:`) — thêm khoá mà quên script thì ĐỎ. Vế hành vi: MỌI khoá ấy (cộng danh sách cố định dưới đây, để vế
# này có răng cả ở cây không có tệp lượt tuần) RÒ từ phiên gọi; đồ giả THOÁT 0 CHỈ KHI env nó thấy đúng kỳ vọng. Đo trên cây merge
# 20ec8d5 với 87eea22: vắng env ⇒ registry ĐỦ ×3 (`nhanh_don_duoc_test` ĐỦ > 540 s, NHẸ 2 s); `CONG_CU_TEST_BAN_KINH=manh` rò ⇒
# `cong_cu_test` rc=0 mà bỏ trọn bán kính 416 đột biến. Đo với b5a9f79: `CONG_CU_TEST_MANH=15/16` rò ⇒ `cong_cu_test` rc=0, 26/416,
# bỏ cổng cây thật; `NHANH_DON_DUOC_MANH=7/8` rò ⇒ `nhanh_don_duoc_test` chạy MẢNH 783 s thay vì NHẸ 2 s, registry ĐỎ vì máy.
Ca 't30 env cua buoc cong: khoa ci.yml co mat, bien ro bi xoa, registry mang env pull_request khi do duoc diff' {
    # wp1325 r5: biến chọn chế độ / kênh bằng chứng mà `main()` của `ops/nhanh_don_duoc_test.py` đọc ở tầng đỉnh (ngoài
    # `NHANH_DON_DUOC_MANH*`/`_DICH*` ở trên). Hai biến đầu đo được trên AST thật (chạy trong bộ nhớ, hàm nặng thay bằng đồ đứng
    # thế — KHÔNG phải lượt trọn thật): `CHI_TU_KIEM` ⇒ chỉ tự kiểm, `KHONG_DOT_BIEN` ⇒ chỉ ca nền; cả hai rc=0, không đột biến.
    $ndRutGon = @('NHANH_DON_DUOC_CHI_TU_KIEM', 'NHANH_DON_DUOC_KHONG_DOT_BIEN', 'NHANH_DON_DUOC_TU_KIEM_CHI_CA', 'NHANH_DON_DUOC_KENH',
                  'NHANH_DON_DUOC_DAU_PHIEN', 'NHANH_DON_DUOC_MUTANT', 'NHANH_DON_DUOC_LAN_THU', 'NHANH_DON_DUOC_TU_KIEM_NONCE',
                  'NHANH_DON_DUOC_TU_KIEM_FILE')
    $ci = Join-Path $GocKho '.github/workflows/ci.yml'
    $py = Tim-PyYaml; $pd = $py.Dau
    $ma = "import os,sys,yaml`ndef k(p,chon):`n d=yaml.safe_load(open(p,encoding='utf-8')); s=set(d.get('env') or {})`n" +
          " for j,v in (d.get('jobs') or {}).items():`n  if chon(j): s|=set(v.get('env') or {})|{x for b in (v.get('steps') or []) for x in (b.get('env') or {})}`n return s`n" +
          "s=k(sys.argv[1],lambda j:j.startswith('gate'))`nt=os.path.join(os.path.dirname(sys.argv[1]),'ci-dot-bien-du.yml')`n" +
          "s|=k(t,lambda j:True) if os.path.exists(t) else set()`nprint(chr(10).join(sorted(s)))"
    $khoa = @(& $py.Ten @pd -c $ma $ci | Where-Object { $_ })
    if ($LASTEXITCODE -ne 0 -or $khoa.Count -eq 0) { throw "KHONG DO DUOC: khong doc duoc khoa env cua job gate* trong ci.yml (rc=$LASTEXITCODE)" }
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $co = @{}
    foreach ($n in $ast.FindAll({ param($x) $x -is [System.Management.Automation.Language.StringConstantExpressionAst] }, $true)) { $co[$n.Value] = 1 }
    foreach ($n in $ast.FindAll({ param($x) $x -is [System.Management.Automation.Language.VariableExpressionAst] -and $x.VariablePath.DriveName -eq 'env' }, $true)) {
        $co[$n.VariablePath.UserPath.Substring(4)] = 1 }
    $thieu = @($khoa | Where-Object { -not $co.ContainsKey($_) })
    if ($thieu.Count -gt 0) { throw "khoa env cua job gate* / luot tuan khong co trong script: $($thieu -join ', ')" }
    # Khoá RÒ: tập đọc từ workflow ∪ danh sách cố định; trừ PYTHON* (script tự đặt, job CI cũng đặt). AL_VER và CI_DANG_KY_* script
    # đặt lại sau khi xoá, nên đồ giả `cong_cu_test` (chạy TRƯỚC registry) đòi vắng mọi khoá trừ AL_VER, đồ giả registry đòi vắng mọi
    # khoá trừ AL_VER và bốn khoá nó tự đặt.
    $tenRo = @(@($khoa) + @('CONG_CU_TEST_BAN_KINH', 'CONG_CU_TEST_MANH', 'CONG_CU_TEST_MANH_RA', 'CI_DANG_KY_DOT_BIEN_MANH',
                            'NHANH_DON_DUOC_MANH', 'NHANH_DON_DUOC_MANH_RA', 'PR_HEAD_SHA', 'EOL_BASE_SHA', 'CI_DUONG_NHANH_SU_KIEN',
                            'CI_DUONG_NHANH_GOC', 'CI_DUONG_NHANH_DAU', 'CI_DUONG_NHANH_MERGE',
                            'CI_DANG_KY_GOP_KQ', 'CONG_CU_TEST_GOP_CHE_DO', 'NHANH_DON_DUOC_DICH', 'NHANH_DON_DUOC_DICH_RA',
                            'NHANH_DON_DUOC_DICH_DU') + $ndRutGon |
               Where-Object { $_ -notlike 'PYTHON*' } | Sort-Object -Unique)
    $k = Dung-Kho
    Set-Content -LiteralPath (Join-Path $k '.claude/dev/ci_dang_ky_test.py') -Encoding utf8NoBOM -Value @'
import os, sys
g = lambda n: os.environ.get(n) or ""
thay = "|".join(g(n) for n in ("CI_DANG_KY_WORKERS", "CI_DANG_KY_SU_KIEN", "CI_DANG_KY_GOC", "CI_DANG_KY_DAU", "CI_DANG_KY_DOT_BIEN_MANH"))
dat = {"AL_VER", "CI_DANG_KY_WORKERS", "CI_DANG_KY_SU_KIEN", "CI_DANG_KY_GOC", "CI_DANG_KY_DAU"}
ro = [n for n in os.environ.get("STUB_KHOA_RO", "").split(",") if n and n not in dat and n in os.environ]
print("REG_ENV=" + thay + " RO=" + ",".join(ro))
sys.exit(0 if thay == os.environ.get("STUB_REG_MONG") and not ro else 7)
'@
    Set-Content -LiteralPath (Join-Path $k 'ops/cong_cu_test.py') -Encoding utf8NoBOM -Value @'
import os, sys
ro = [n for n in os.environ.get("STUB_KHOA_RO", "").split(",") if n and n != "AL_VER" and n in os.environ]
print("CC_RO=" + ",".join(ro))
sys.exit(7 if ro else 0)
'@
    # Đồ giả QUAN SÁT của lượt TRỌN `nhanh_don_duoc_test` (`day-du`): ghi argv, biến RÒ nó thấy (danh sách rò ∪ cả họ `NHANH_DON_DUOC_*`)
    # và biến canh KHÔNG bị xoá (chứng minh nó thấy env của phiên gọi — vắng mới có nghĩa) ra tệp; thoát 0 CHỈ KHI gọi độc lập không
    # đối số, không thấy biến rò nào và thấy biến canh.
    Set-Content -LiteralPath (Join-Path $k 'ops/nhanh_don_duoc_test.py') -Encoding utf8NoBOM -Value @'
import json, os, sys
dat = {"AL_VER", "CI_DANG_KY_WORKERS", "CI_DANG_KY_SU_KIEN", "CI_DANG_KY_GOC", "CI_DANG_KY_DAU"}   # script tu dat (nhu do gia registry)
ro = sorted({n for n in os.environ.get("STUB_KHOA_RO", "").split(",") if n and n not in dat and n in os.environ}
            | {n for n in os.environ if n.upper().startswith("NHANH_DON_DUOC_")})
qs = {"tep": os.path.basename(sys.argv[0]), "argv": sys.argv[1:], "ro": ro, "canh": os.environ.get("STUB_NDD_CANH")}
with open(os.environ["STUB_NDD_QUAN_SAT"], "w", encoding="utf-8") as f:
    json.dump(qs, f)
print("NDD_QUAN_SAT=" + json.dumps(qs))
sys.exit(0 if not ro and not qs["argv"] and qs["canh"] == "co" else 7)
'@
    & git -C $k add -A
    & git -C $k -c user.email=t@t -c user.name=t commit -qm stub-env
    & git -C $k update-ref refs/remotes/origin/master HEAD
    Set-Content -LiteralPath (Join-Path $k 'di-truoc-t30') -Value 'x' -Encoding utf8NoBOM
    & git -C $k add -A
    & git -C $k -c user.email=t@t -c user.name=t commit -qm di-truoc
    $goc = @(& git -C $k rev-parse 'refs/remotes/origin/master')[0]; $dau = @(& git -C $k rev-parse HEAD)[0]
    # Biến RÒ từ phiên gọi — MỌI khoá ở trên; GOC/DAU cố ý đảo — phải bị xoá hoặc đè ở mọi lượt.
    $ro = @{ STUB_KHOA_RO = ($tenRo -join ',') }
    foreach ($n in $tenRo) { $ro[$n] = 'ro' }
    $ro['CONG_CU_TEST_BAN_KINH'] = 'manh'; $ro['CI_DANG_KY_DOT_BIEN_MANH'] = 'ops/nhanh_don_duoc_test.py'; $ro['CI_DANG_KY_SU_KIEN'] = 'push'
    $ro['NHANH_DON_DUOC_CHI_TU_KIEM'] = '1'; $ro['NHANH_DON_DUOC_KHONG_DOT_BIEN'] = '1'
    $ro['CI_DANG_KY_GOC'] = $dau; $ro['CI_DANG_KY_DAU'] = $goc
    $a = Chay $k @() ($ro + @{ STUB_REG_MONG = "2|pull_request|$goc|$dau|" })
    if ($a.ra -notmatch 'cong_cu_test\s+rc=0') { throw "bien che do ro tu phien goi toi cong_cu_test (rc_script=$($a.rc))" }
    if ($a.ra -notmatch 'registry test\s+rc=0') { throw "cay SACH + di truoc origin/master ma registry khong mang env pull_request dung GOC/DAU, hoac bien ro toi registry (rc_script=$($a.rc))" }
    Set-Content -LiteralPath (Join-Path $k 'ban-t30') -Value 'x' -Encoding utf8NoBOM
    try { $b = Chay $k @() ($ro + @{ STUB_REG_MONG = '2||||' }) } finally { Remove-Item -LiteralPath (Join-Path $k 'ban-t30') -Force }
    if ($b.ra -notmatch 'registry test\s+rc=0') { throw "cay BAN ma registry van mang env diff (rc_script=$($b.rc))" }
    # `git status` TIN cờ index: tệp THEO DÕI bị sửa mà mang cờ assume-unchanged / skip-worktree thì status RỖNG — mỗi cờ một lượt.
    foreach ($coIdx in '--assume-unchanged', '--skip-worktree') {
        Set-Content -LiteralPath (Join-Path $k 'di-truoc-t30') -Value 'sua' -Encoding utf8NoBOM
        & git -C $k update-index $coIdx -- 'di-truoc-t30'
        try {
            if (@(& git -C $k status --porcelain --untracked-files=all).Count -ne 0) { throw "KHONG DO DUOC: $coIdx khong che duoc sua doi" }
            $e = Chay $k @() ($ro + @{ STUB_REG_MONG = '2||||' })
        } finally {
            & git -C $k update-index ($coIdx -replace '^--', '--no-') -- 'di-truoc-t30'
            & git -C $k checkout -q -- 'di-truoc-t30'
        }
        if ($e.ra -notmatch 'registry test\s+rc=0') { throw "tep sua mang co $coIdx (status rong) ma registry van mang env diff (rc_script=$($e.rc))" }
    }
    & git -C $k update-ref refs/remotes/origin/master HEAD
    $c = Chay $k @() ($ro + @{ STUB_REG_MONG = '2||||' })
    if ($c.ra -notmatch 'registry test\s+rc=0') { throw "HEAD khong di truoc origin/master ma registry van mang env diff (rc_script=$($c.rc))" }
    # Lượt `day-du`: lượt TRỌN `nhanh_don_duoc_test` (thay 8 mảnh + gom) phải tới đồ giả ĐỘC LẬP, không đối số, VẮNG mọi biến rò.
    # Lượt gộp (mọi khoá rò ở trên) rồi TỪNG biến rút gọn tầng đỉnh một lượt riêng (chỉ biến ấy rò) — bỏ một tên khỏi danh sách xoá
    # của script thì đúng lượt / đúng tên ấy ĐỎ. Đây là kho GIẢ: chứng minh biến không tới cổng, KHÔNG chứng minh vòng đột biến thật chạy.
    $qsTep = Join-Path (Split-Path $k) 'ndd-quan-sat.json'
    $luot = @([pscustomobject]@{ Ten = 'gop'; Env = $ro; Mong = $tenRo })
    foreach ($n in $ndRutGon) {
        $luot += [pscustomobject]@{ Ten = $n; Env = @{ STUB_KHOA_RO = $n; $n = $(if ($n -in 'NHANH_DON_DUOC_CHI_TU_KIEM', 'NHANH_DON_DUOC_KHONG_DOT_BIEN') { '1' } else { 'ro' }) }; Mong = @($n) } }
    foreach ($l in $luot) {
        Remove-Item -LiteralPath $qsTep -Force -ErrorAction SilentlyContinue
        $d = Chay $k @('-Muc', 'day-du') ($l.Env + @{ STUB_REG_MONG = '2||||'; STUB_BUNDLE = 'same'; STUB_NDD_QUAN_SAT = $qsTep; STUB_NDD_CANH = 'co' })
        if (-not (Test-Path -LiteralPath $qsTep)) { throw "KHONG DO DUOC: luot day-du ($($l.Ten)) khong goi ops/nhanh_don_duoc_test.py (rc_script=$($d.rc))" }
        $qs = Get-Content -LiteralPath $qsTep -Raw -Encoding utf8 | ConvertFrom-Json
        if ($qs.tep -ne 'nhanh_don_duoc_test.py' -or @($qs.argv).Count -ne 0) { throw "luot TRON nhanh_don_duoc_test ($($l.Ten)) khong goi doc lap khong doi so: tep=$($qs.tep) argv=$(@($qs.argv) -join ' ')" }
        if ($qs.canh -ne 'co') { throw "KHONG DO DUOC: do gia nhanh_don_duoc_test ($($l.Ten)) khong thay bien canh cua phien goi — vang khong co nghia" }
        $thay = @(@($qs.ro) | Where-Object { $_ })
        if ($thay.Count -gt 0) { throw "bien ro tu phien goi toi luot TRON nhanh_don_duoc_test (day-du, $($l.Ten)): $($thay -join ', ')" }
        if ($d.ra -notmatch 'nhanh_don_duoc_test\s+rc=0') { throw "luot day-du ($($l.Ten)): cong nhanh_don_duoc_test khong rc=0 du do gia thay env sach (rc_script=$($d.rc))" }
        $chua = @($l.Mong | Where-Object { -not $l.Env.ContainsKey($_) })
        if ($chua.Count -gt 0) { throw "KHONG DO DUOC: luot $($l.Ten) khong ro $($chua -join ', ')" }
    }
}

# Biến của TRÌNH THÔNG DỊCH / git / bash từ phiên gọi — job CI không có biến nào trong số đó, nên chúng là một phần của lệnh như `env:`
# của bước (t30). Đo với 34e7a9d: `PYTHONOPTIMIZE=1` gỡ mọi `assert` trần ⇒ cổng `assert False` ĐẠT, script rc=0 (đích THẬT:
# `lease_publish_test.py --chi-ca=t33_` với workflow actionlint ĐỎ ⇒ rc=0 `1/1 đạt`); `GIT_WORK_TREE` trỏ bản sạch ⇒ `git status` đo
# cây KHÁC ⇒ registry mang env `pull_request` trên cây BẨN; `GIT_DIR` trỏ kho khác ⇒ nếp git ghi vào config kho ấy; `BASH_ENV` ⇒ bash
# nạp tệp ấy trước wrapper lease. Tập biến git lấy từ CHÍNH git (`rev-parse --local-env-vars`, trừ `GIT_CONFIG*` — t13 khoá đường ấy
# bằng giá trị CÓ HIỆU LỰC); mỗi biến mang giá trị LÀNH trừ hai biến đo hệ quả, nên đột biến bỏ một tên chết vì đồ giả THẤY tên ấy.
Ca 't31 bien trinh thong dich / git / bash cua phien goi bi xoa truoc cong' {
    $gitCucBo = @(& git rev-parse --local-env-vars | Where-Object { $_ -and $_ -notlike 'GIT_CONFIG*' })
    if ($LASTEXITCODE -ne 0 -or $gitCucBo.Count -eq 0) { throw "KHONG DO DUOC: git rev-parse --local-env-vars (rc=$LASTEXITCODE)" }
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $co = @{}
    foreach ($n in $ast.FindAll({ param($x) $x -is [System.Management.Automation.Language.StringConstantExpressionAst] }, $true)) { $co[$n.Value] = 1 }
    $thieu = @(@($gitCucBo) + 'BASH_ENV' + 'BASH_FUNC_*' | Where-Object { -not $co.ContainsKey($_) })
    if ($thieu.Count -gt 0) { throw "bien git cuc bo cua kho / BASH_ENV / BASH_FUNC_* khong co trong script: $($thieu -join ', ')" }
    $k = Dung-Kho
    $d = Split-Path $k
    $ktRo = "import os, sys`nro = [n for n in os.environ.get('STUB_KHOA_RO', '').split(',') if n and n in os.environ]`n" +
            "ro += [n for n in os.environ if n.upper().startswith('PYTHON') and n.upper() not in ('PYTHONUTF8', 'PYTHONIOENCODING', 'PYTHONUNBUFFERED', 'PYTHONDONTWRITEBYTECODE')]`n"
    Set-Content -LiteralPath (Join-Path $k 'ops/cong_cu_test.py') -Encoding utf8NoBOM -Value ($ktRo + "print('CC_RO=' + ','.join(ro)); sys.exit(7 if ro else 0)")
    Set-Content -LiteralPath (Join-Path $k '.claude/dev/ci_dang_ky_test.py') -Encoding utf8NoBOM -Value ($ktRo +
        "thay = '|'.join(os.environ.get(n) or '' for n in ('CI_DANG_KY_WORKERS', 'CI_DANG_KY_SU_KIEN', 'CI_DANG_KY_GOC', 'CI_DANG_KY_DAU'))`n" +
        "print('REG_ENV=' + thay + ' RO=' + ','.join(ro)); sys.exit(0 if thay == '2|||' and not ro else 7)")
    # Cổng Python chỉ ĐỎ được qua `assert` trần.
    Set-Content -LiteralPath (Join-Path $k '.claude/dev/packet_loop_test.py') -Encoding utf8NoBOM -Value "assert False, 'assert phai chay'"
    & git -C $k add -A
    & git -C $k -c user.email=t@t -c user.name=t commit -qm stub-t31
    & git -C $k update-ref refs/remotes/origin/master HEAD
    Set-Content -LiteralPath (Join-Path $k 'vung-t31') -Value 'x' -Encoding utf8NoBOM
    & git -C $k add -A
    & git -C $k -c user.email=t@t -c user.name=t commit -qm di-truoc
    $sach = Join-Path $d 'sach'
    & git clone -q $k $sach
    Set-Content -LiteralPath (Join-Path $k 'vung-t31') -Value 'sua' -Encoding utf8NoBOM
    if (@(& git -C $k status --porcelain).Count -eq 0) { throw 'KHONG DO DUOC: kho gia khong BAN' }
    $khac = Join-Path $d 'khac'
    & git init -q $khac
    $dau = Join-Path $d 'dau-bash-env'
    $benv = Join-Path $d 'benv.sh'
    Set-Content -LiteralPath $benv -Value ("echo nap >> '" + $dau.Replace([string][char]92, '/') + "'") -Encoding utf8NoBOM
    $rong = Join-Path $d 'obj-rong'
    New-Item -ItemType Directory -Force -Path $rong | Out-Null
    $lanh = @{ GIT_INDEX_FILE = (Join-Path $k '.git/index'); GIT_OBJECT_DIRECTORY = (Join-Path $k '.git/objects')
               GIT_ALTERNATE_OBJECT_DIRECTORIES = $rong; GIT_COMMON_DIR = (Join-Path $k '.git'); GIT_IMPLICIT_WORK_TREE = '1'
               GIT_GRAFT_FILE = (Join-Path $d 'graft-khong-co'); GIT_SHALLOW_FILE = (Join-Path $d 'shallow-khong-co')
               GIT_NO_REPLACE_OBJECTS = '1'; GIT_REPLACE_REF_BASE = 'refs/replace/'; GIT_PREFIX = 'x/' }
    # Hàm bash EXPORT mang tên lệnh NỘI TRÚ `exit` (wrapper giả kết thúc bằng `exit`): ghi tệp đánh dấu rồi `builtin exit` giữ rc.
    $dauHam = Join-Path $d 'dau-bash-func'
    $ro = @{ PYTHONOPTIMIZE = '1'; PYTHONWARNINGS = 'ignore'; PYTHONHASHSEED = '0'; BASH_ENV = $benv
             GIT_DIR = (Join-Path $khac '.git'); GIT_WORK_TREE = $sach
             STUB_KHOA_RO = (@(@($gitCucBo) + 'BASH_ENV' + 'BASH_FUNC_exit%%') -join ',') }
    $ro['BASH_FUNC_exit%%'] = '() { echo nap >> ''' + $dauHam.Replace([string][char]92, '/') + '''; builtin exit "$@"; }'
    foreach ($n in $gitCucBo) { if (-not $ro.ContainsKey($n)) { $ro[$n] = if ($lanh.ContainsKey($n)) { $lanh[$n] } else { Join-Path $d "khong-co-$n" } } }
    $vangTruoc = @($ro.Keys | Where-Object { $null -eq [Environment]::GetEnvironmentVariable($_) })
    $a = Chay $k @() $ro
    if ($a.ra -notmatch 'packet-loop selftest +rc=1' -or $a.ra -notmatch 'assert phai chay') {
        throw "PYTHON* ro tu phien goi: assert tran bi go, cong khong do gi (rc_script=$($a.rc))" }
    if ($a.ra -notmatch 'cong_cu_test +rc=0') { throw "bien trinh thong dich / git / BASH_ENV ro toi cong_cu_test (rc_script=$($a.rc))" }
    if ($a.ra -notmatch 'registry test +rc=0') {
        throw "GIT_WORK_TREE ro: cay BAN duoc do la SACH nen registry mang env diff, hoac bien ro toi registry (rc_script=$($a.rc))" }
    if ($a.ra -notmatch 'lease-publish selftest +rc=') { throw 'KHONG DO DUOC: cong bash khong chay, ve BASH_ENV khong co rang' }
    if (Test-Path -LiteralPath $dau) { throw "BASH_ENV ro tu phien goi: bash nap tep ay truoc cong ($(@(Get-Content -LiteralPath $dau).Count) lan)" }
    if (Test-Path -LiteralPath $dauHam) { throw "BASH_FUNC_* ro tu phien goi: ham export che lenh noi tru exit ($(@(Get-Content -LiteralPath $dauHam).Count) lan)" }
    $ab = @(& git -C $khac config --local --get core.abbrev)
    if ($ab.Count -gt 0) { throw "GIT_DIR ro tu phien goi: nep git ghi vao config cua KHO KHAC (core.abbrev=$($ab -join ''))" }
    # wp1325 r6 — lớp `dotnet-null-retains-empty-environment` (Windows pwsh 7.6.10/.NET 10.0.15: `$null` trần tới
    # `SetEnvironmentVariable` thành `''`, biến CÓ MẶT/RỖNG thay vì VẮNG). (a) Chay trả lại biến VỐN VẮNG thành VẮNG thật.
    if ($vangTruoc.Count -eq 0) { throw 'KHONG DO DUOC: moi bien ro deu co san trong phien goi' }
    $conLai = @($vangTruoc | Where-Object { $null -ne [Environment]::GetEnvironmentVariable($_) })
    if ($conLai.Count -gt 0) { throw "Chay tra lai bien VON VANG thanh CO MAT/RONG: $($conLai -join ', ')" }
    # (b) Bộ ghi ranh giới CLR: kiểu C# tham số `string` thay `[Environment]` ở ĐÚNG các lời gọi của bản sao nguồn, ghi null/rỗng/giá
    # trị mà bộ gắn đối số THẬT của PowerShell truyền rồi gọi API thật. Trên .NET 8 `''` cũng xoá nên hành vi không phân biệt được — bộ
    # ghi thì phân biệt. KHÔNG phải phép đo Windows .NET 10: cặp native 7.6 vẫn là cổng riêng.
    $recCs = @'
public static class Wp1325Rec {
    public static string Tep;
    public static void SetEnvironmentVariable(string n, string v) {
        System.IO.File.AppendAllText(Tep, n + "=" + (v == null ? "NULL" : v.Length == 0 ? "EMPTY" : "VAL") + "\n");
        System.Environment.SetEnvironmentVariable(n, v);
    }
}
'@
    $goi = '[Environment]::SetEnvironmentVariable('
    $gan = { param([string]$Ma)
        if (([regex]::Matches($Ma, [regex]::Escape($goi))).Count -eq 0) { throw "KHONG DO DUOC: khong co loi goi $goi de thay" }
        $Ma.Replace($goi, '[Wp1325Rec]::SetEnvironmentVariable(') }
    $nap = { param([string]$Tep) "Add-Type -TypeDefinition @'`n$recCs`n'@`n[Wp1325Rec]::Tep = '$($Tep.Replace("'", "''"))'`n" }
    # (b1) Script ĐANG ĐO (kể cả bản đột biến `-Script`), chạy TRỌN qua Chay với đúng bộ biến rò ở trên.
    $nguon = Get-Content -LiteralPath $Script -Raw -Encoding utf8
    $pa = [System.Management.Automation.Language.Parser]::ParseInput($nguon, [ref]$null, [ref]$null)
    if (-not $pa.ParamBlock) { throw 'KHONG DO DUOC: script khong co khoi param de chen bo ghi' }
    $cat = $pa.ParamBlock.Extent.EndOffset
    $ghiS = Join-Path $d 'ghi-clr-script.txt'
    $banGhi = Join-Path $d 'chay-cong-windows-ghi.ps1'
    Set-Content -LiteralPath $banGhi -Encoding utf8NoBOM -NoNewline -Value ($nguon.Substring(0, $cat) + "`n" + (& $nap $ghiS) + (& $gan $nguon.Substring($cat)))
    $k2 = Dung-Kho $banGhi
    $null = Chay $k2 @() $ro
    if (-not (Test-Path -LiteralPath $ghiS)) { throw 'KHONG DO DUOC: bo ghi CLR khong chay trong script' }
    $L = @(Get-Content -LiteralPath $ghiS -Encoding utf8)
    $rongS = @($L | Where-Object { $_ -like '*=EMPTY' } | Select-Object -Unique)
    if ($rongS.Count -gt 0) { throw "script xoa bien bang '' thay vi CLR null (.NET 9+ giu CO MAT/RONG): $($rongS -join ', ')" }
    $thieuNull = @(@($ro.Keys | Where-Object { $_ -ne 'STUB_KHOA_RO' }) + 'NHANH_DON_DUOC_MANH' | Where-Object { "$_=NULL" -notin $L })
    if ($thieuNull.Count -gt 0) { throw "bien ro khong duoc xoa bang CLR null o ranh gioi: $($thieuNull -join ', ')" }
    # (b2) Chính bộ test: `Chay` (đặt + trả lại) và vòng xoá biến git đầu tệp, tách bằng AST từ tệp đang chạy, chạy trong con riêng.
    $tepTest = $PSCommandPath
    if (-not $tepTest) { throw 'KHONG DO DUOC: khong biet duong dan bo test' }
    $pt = [System.Management.Automation.Language.Parser]::ParseInput((Get-Content -LiteralPath $tepTest -Raw -Encoding utf8), [ref]$null, [ref]$null)
    $ham = @($pt.EndBlock.Statements | Where-Object { $_ -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $_.Name -in 'Chay', 'Doc-Utf8' })
    $don = @($pt.EndBlock.Statements | Where-Object { $_ -is [System.Management.Automation.Language.ForEachStatementAst] -and $_.Condition.Extent.Text -match "'GIT_CONFIG'" })
    if ($ham.Count -ne 2 -or $don.Count -ne 1) { throw "KHONG DO DUOC: khong tach duoc Chay/Doc-Utf8/vong xoa git ($($ham.Count)/$($don.Count))" }
    $ghiP = Join-Path $d 'ghi-clr-do.txt'; $ghiT = Join-Path $d 'ghi-clr-chay.txt'; $ghiD = Join-Path $d 'ghi-clr-xoa-git.txt'
    $kc = Join-Path $d 'kho-con'
    New-Item -ItemType Directory -Force -Path (Join-Path $kc '.claude/dev') | Out-Null
    Set-Content -LiteralPath (Join-Path $kc '.claude/dev/chay-cong-windows.ps1') -Encoding utf8NoBOM -Value 'exit 0'
    $q = { param([string]$s) "'" + $s.Replace("'", "''") + "'" }
    $con = (& $nap $ghiP) + "[Wp1325Rec]::SetEnvironmentVariable('WP1325_DO', `$null)`n`$PwshExe = (Get-Process -Id `$PID).Path`n" +
        (& $gan (($ham | ForEach-Object { $_.Extent.Text }) -join "`n")) + "`n`$env:WP1325_CO = 'giu'`n[Wp1325Rec]::Tep = $(& $q $ghiT)`n" +
        "`$null = Chay $(& $q $kc) @() @{ WP1325_VANG = 'x'; WP1325_CO = 'moi'; WP1325_NULL = `$null; WP1325_RONG = '' }`n" +
        "if (`$env:WP1325_CO -ne 'giu') { exit 9 }`n[Wp1325Rec]::Tep = $(& $q $ghiD)`n" + (& $gan $don[0].Extent.Text) + "`nexit 0`n"
    $tepCon = Join-Path $d 'ghi-clr-con.ps1'
    Set-Content -LiteralPath $tepCon -Value $con -Encoding utf8NoBOM
    $raCon = @(& $PwshExe -NoProfile -File $tepCon 2>&1)
    if ($LASTEXITCODE -eq 9) { throw 'Chay khong tra lai gia tri CO SAN cua bien (WP1325_CO)' }
    if ($LASTEXITCODE -ne 0) { throw "KHONG DO DUOC: con ghi CLR rc=$LASTEXITCODE $($raCon -join ' | ')" }
    # Đối chứng ÂM trong ca: bộ ghi PHẢI thấy `$null` trần thành rỗng — không thấy thì bộ ghi mù, ca không đo được gì.
    $do = @(Get-Content -LiteralPath $ghiP -Encoding utf8)
    if (($do -join ',') -ne 'WP1325_DO=EMPTY') { throw "KHONG DO DUOC: bo ghi CLR khong phan biet `$null tran ($($do -join ','))" }
    $t = @(Get-Content -LiteralPath $ghiT -Encoding utf8)
    $thuc = @(for ($i = 0; $i -lt $t.Count; $i++) { "$([int]($i -ge 4))|$($t[$i])" }) | Sort-Object
    $mong = @('0|WP1325_VANG=VAL', '1|WP1325_VANG=NULL', '0|WP1325_CO=VAL', '1|WP1325_CO=VAL', '0|WP1325_NULL=NULL', '1|WP1325_NULL=NULL',
              '0|WP1325_RONG=EMPTY', '1|WP1325_RONG=NULL') | Sort-Object
    if (($thuc -join ',') -ne ($mong -join ',')) { throw "Chay dat/tra lai bien sai CLR null / rong / gia tri: $($t -join ',')" }
    $dn = @(Get-Content -LiteralPath $ghiD -Encoding utf8)
    if ('GIT_CONFIG=NULL' -notin $dn -or @($dn | Where-Object { $_ -notlike '*=NULL' }).Count -gt 0) {
        throw "vong xoa bien git cua bo test xoa bang '' thay vi CLR null: $($dn -join ',')" }
}

# Gương CI trôi theo master: `ci.yml` thêm một bước `gate*` mà script không gương và không khai `KHÔNG CHẠY` thì không ca nào ở trên ĐỎ
# (t6 chỉ đọc bước bỏ trên Windows, t30 chỉ đọc khoá `env`). Đo: cây merge ad4e724 với master 7e5958e có bước `ci-duong-nhanh selftest`
# (`ops/ci_duong_nhanh_test.py`, chỉ Linux) — script ad4e724 im lặng, bộ 31 ca chỉ đỏ t30. Bước chỉ chạy ở chế độ `duong_nhanh` thì
# bỏ: script luôn chạy ĐỦ. Python in UTF-8 (tên bước có tiếng Việt; console Windows không phải UTF-8); mã Python không dùng dấu chéo
# ngược lẫn dấu nháy kép (đối số `-c` đi qua lớp trích dẫn của Windows).
# Hai lớp canh, mỗi lớp một việc — lớp thứ hai tồn tại vì lớp thứ nhất là PHÉP CHIẾU, và phép chiếu nào cũng có kênh nó không chiếu:
#   (1) Bộ so TỪNG DÒNG (`Doc-DichCi` + `Tim-ThieuGuong`) nói bước nào thiếu gương. So LỆNH, không so TỆP (`scripts/tl.py` là đích của 11 bước): mỗi (đích + MỌI đối
#       số sau nó, tới toán tử shell đầu tiên) của ci.yml phải BẰNG đuôi của một mảng/lệnh trong script; đối số script lấy từ BIẾN phải là hằng CÓ MẶT trong script;
#       phần tử nội suy ⇒ khớp mọi giá trị; bước `uses:` ngoài checkout/setup-python/artifact, ghim phiên bản (`pkg==x.y.z`, `AL_VER`), giá trị HẰNG của `env:` (khoá script
#       ĐẶT bằng hằng) và mọi job KHÁC `chuan-bi` đều bị so; bước KHÔNG đích phải có tên trong `$NepCaiDat`; tên chỉ được tha bằng một hằng chuỗi BẮT ĐẦU bằng
#       `KHÔNG CHẠY`/`THAY BẰNG`, tên rỗng thì không bao giờ. KHÔNG thấy: tiền tố trước đích, lệnh không đích nằm trong bước đã gương, `env` kiểu số, nội dung bước không đích
#       (`git config` của "Force LF"), `with:`, job `uses:`, `if:` theo nền, đối số sau toán tử shell, mã Python nhúng (heredoc) — kênh thứ mười ba sẽ lại có kênh thứ mười bốn.
#   (2) Dấu vân từng job (`$DauVanCi`) thấy MỌI thay đổi ở các kênh trên nhưng không nói gì về gương: nó chỉ buộc người sửa `ci.yml` dừng lại rà script rồi ghim lại.
#       `ops/ci_duong_nhanh_test.py` (ca `y13`) đã khoá mọi thứ NGOÀI thân `run:` ở phía CI; dấu vân này khoá luôn THÂN `run:` — chỗ không ca nào khác canh — và cho gương
#       Windows một cò riêng. Lượt 17 nâng từ so (đích, đối số đầu) lên so đuôi; lượt 18 không thêm kênh nào cho (1) mà thêm (2). t34 khoá CẢ HAI lớp bằng kho GIẢ.
$NepCaiDat = @('Force LF checkout (hash parity với manifest)', 'cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)',
               'cài Ruff 0.15.15 và in probe dương', '<USES>actions/checkout', '<USES>actions/setup-python',
               '<USES>actions/upload-artifact', '<USES>actions/download-artifact')
function Doc-DichCi { param([string]$Ci)
    $py = Tim-PyYaml; $pd = $py.Dau
    $ma = @'
import re, shlex, sys, yaml
sys.stdout.reconfigure(encoding='utf-8')
d = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
mau = re.compile('(?<![A-Za-z0-9_./-])[A-Za-z0-9_./-]+[.](?:py|sh|ps1)(?![A-Za-z0-9_.])')
pin = re.compile('[A-Za-z][A-Za-z0-9_.-]*==[0-9][A-Za-z0-9.]*')
tab, us, bs = chr(9), chr(31), chr(92)
def duoi(rest):
    try:
        lx = shlex.shlex(rest, posix=True, punctuation_chars=True)
        lx.whitespace_split = True
        tk = list(lx)
    except ValueError:
        return '<KHONG-PHAN-TICH-DUOC>'
    ra = []
    for i, t in enumerate(tk):
        if re.fullmatch('[();<>|&]+', t) or (re.fullmatch('[0-9]+', t) and i + 1 < len(tk) and re.fullmatch('[<>&|]+', tk[i + 1])):
            break
        ra.append('*' if ('$' in t or chr(96) in t) else t)
    return us.join(ra)
def lenh(run):
    ds, cur = [], ''
    for l in run.splitlines():
        if l.strip().startswith('#'):
            continue
        if l.rstrip().endswith(bs):
            cur += l.rstrip()[:-1] + ' '
            continue
        ds.append(cur + l)
        cur = ''
    return ds + ([cur] if cur else [])
def envs(ten, e):
    for k, val in (e or {}).items():
        if isinstance(val, str) and '{{' not in val:
            print(ten + tab + '<ENV>' + tab + k + '=' + val)
            if k == 'AL_VER':
                print(ten + tab + '<PIN>' + tab + val)
for j, v in (d.get('jobs') or {}).items():
    if j == 'chuan-bi':
        continue
    envs('', v.get('env'))
    for b in v.get('steps') or []:
        ten = str(b.get('name') or '')
        if '== ' + chr(39) + 'duong_nhanh' + chr(39) in str(b.get('if', '')):
            continue
        envs(ten, b.get('env'))
        if not b.get('run'):
            print(ten + tab + '<USES>' + str(b.get('uses') or '').split('@')[0] + tab)
            continue
        cap, pins = set(), set()
        for dong in lenh(b['run']):
            for m in mau.finditer(dong):
                cap.add((m.group(0), duoi(dong[m.end():])))
            if 'install' in dong:
                pins.update(pin.findall(dong))
        for t, s in sorted(cap) or [('<KHONG-DICH>', '')]:
            print(ten + tab + t + tab + s)
        for p in sorted(pins):
            print(ten + tab + '<PIN>' + tab + p)
'@
    $r = @(Doc-Utf8 { & $py.Ten @pd -c $ma $Ci } | Where-Object { $_ })
    if ($LASTEXITCODE -ne 0 -or $r.Count -eq 0) { throw "KHONG DO DUOC: khong doc duoc dich cua buoc gate* trong $Ci (rc=$LASTEXITCODE)" }
    return $r
}
function Khop-Duoi { param([string[]]$A, [string[]]$B, [string[]]$Hang)
    $A = @($A); $B = @($B); $Hang = @($Hang)   # $null (đuôi rỗng) không có .Count dưới StrictMode
    if ($A.Count -ne $B.Count) { return $false }
    $bien = [string][char]30
    for ($k = 0; $k -lt $A.Count; $k++) {
        if ($A[$k] -eq '*' -or $B[$k] -eq '*') { continue }
        # Đối số script lấy từ BIẾN (`$t` trong `foreach ($t in 'shellcheck', 'rg')`) khớp được MỌI giá trị — kể cả giá trị mà script không
        # hề có (đo trên c848fee: ci.yml thêm `bash ops/cai_cong_cu.sh jq` ⇒ t32 ĐẠT). Chỉ nhận giá trị ci.yml là một HẰNG có mặt trong script.
        # Ordinal: `StartsWith(string)` so theo VĂN HOÁ, mà ký tự điều khiển (U+001E) là ignorable ⇒ trả True cho MỌI chuỗi (đo trên ICU/pwsh 7.4.6).
        if ($B[$k].StartsWith($bien, [System.StringComparison]::Ordinal)) { if ($Hang -ccontains $A[$k]) { continue } else { return $false } }
        if ($A[$k] -cne $B[$k]) { return $false }
    }
    return $true
}
# Dấu vân từng job: sha256[:12] của JSON chuẩn hoá (khoá xếp thứ tự) của MỌI trường của bước — `run` (bỏ dòng chú thích / dòng trống /
# khoảng trắng cuối dòng), `env`, `with`, `uses`, `if`, `shell`, `working-directory`… — cộng `uses`/`with`/`env`/`if`/`defaults`/`container`/`services`/`continue-on-error` cấp job và `env`/`defaults` cấp workflow (dòng `<workflow>`). Bỏ: job
# `chuan-bi`, bước chỉ chạy ở chế độ `duong_nhanh`, và `timeout-minutes`/`strategy`/`needs`/`runs-on` cấp job (t9 canh trần giờ). Mã Python
# không có dấu nháy kép lẫn dấu chéo ngược (đối số `-c` đi qua lớp trích dẫn của Windows).
function Doc-DauVanCi { param([string]$Ci)
    $py = Tim-PyYaml; $pd = $py.Dau
    $ma = @'
import hashlib, json, sys, yaml
d = yaml.safe_load(open(sys.argv[1], encoding='utf-8'))
def nor(x):
    if isinstance(x, dict):
        return {str(k): nor(v) for k, v in x.items()}
    if isinstance(x, list):
        return [nor(i) for i in x]
    return x if isinstance(x, (str, int, float, bool, type(None))) else str(x)
def buoc(b):
    b = nor(b)
    if isinstance(b.get('run'), str):
        b['run'] = [l.rstrip() for l in b['run'].splitlines() if l.strip() and not l.strip().startswith('#')]
    return b
print('<workflow>' + chr(9) + hashlib.sha256(json.dumps(nor({k: d[k] for k in ('env', 'defaults') if k in d}), sort_keys=True).encode('utf-8')).hexdigest()[:12])
for j, v in sorted((d.get('jobs') or {}).items()):
    if j == 'chuan-bi':
        continue
    goc = nor({k: v[k] for k in ('uses', 'with', 'env', 'if', 'defaults', 'container', 'services', 'continue-on-error') if k in v})
    bs = [buoc(b) for b in v.get('steps') or [] if '== ' + chr(39) + 'duong_nhanh' + chr(39) not in str(b.get('if', ''))]
    print(j + chr(9) + hashlib.sha256(json.dumps([goc, bs], sort_keys=True).encode('utf-8')).hexdigest()[:12])
'@
    $r = @(Doc-Utf8 { & $py.Ten @pd -c $ma $Ci } | Where-Object { $_ })
    if ($LASTEXITCODE -ne 0 -or $r.Count -eq 0) { throw "KHONG DO DUOC: khong tinh duoc dau van job cua $Ci (rc=$LASTEXITCODE)" }
    $h = @{}
    foreach ($x in $r) { $kv = $x -split "`t", 2; $h[$kv[0]] = $kv[1].Trim() }
    return $h
}
# Dấu vân các job của ci.yml trên master 8b59185 (cây merge của PR này không đụng ci.yml). ĐỎ ở đây = một bước `gate*` ĐÃ ĐỔI (thân `run`, env,
# with, uses, if, shell…) — không nói bước nào: đọc `git diff 8b59185 -- .github/workflows/ci.yml`, rà gương trong chay-cong-windows.ps1 (lệnh, tiền tố,
# đối số, ghim, nếp `git config`, `if:` theo nền), RỒI mới dán dòng ghim mới mà thông báo lỗi in sẵn. Bộ so từng dòng (`Tim-ThieuGuong`) chỉ thấy
# những kênh nó biết; dấu vân thấy MỌI kênh (đo trên c848fee: tiền tố `python -O`, lệnh `actionlint` thêm vào bước đã gương, `env` kiểu số, dòng
# `git config` của bước "Force LF", `with: python-version`, job `uses:` tái dùng, `if: runner.os == 'Linux'` — t32 ĐẠT cả chín). Đổi `ci.yml` là
# việc của packet khác: bảng này là CHỖ BUỘC người đó dừng lại một nhịp, không phải chỗ chứng minh gương đúng.
# wp1325 r4 (nền Y 9aa40ac; ci.yml = canonical 815b9ac + chỉ trần `gate-packet-loop` 240/150): ghim lại SAU khi rà `git diff 8b59185 -- ci.yml`
# (bỏ chú thích): đổi NGOÀI lệnh là điều kiện `che_do != 'duong_nhanh'` (script luôn chạy ĐỦ), mảnh `gate-cong-cu` Windows chỉ còn 0 và
# `upload-artifact` chỉ ngoài Windows (script chạy `cong_cu_test` TRỌN), env `test registry` thêm `CI_DANG_KY_DOT_BIEN_MANH`/`CI_DANG_KY_GOP_KQ`
# (script xoá — registry tự quyết kế hoạch), `timeout-minutes` (t9 canh). Đổi LỆNH thật đã gương trước khi ghim: `update-linux.sh --selftest`
# (chỉ Linux, như `RUNNER_OS = Linux` của bước) và job MỚI `gate-nhanh-manh`/`gate-nhanh-gop` (`nhanh_don_duoc_test` TRỌN + dòng `THAY BẰNG`).
# wp1361 (nền a0702d0, merge PR #1360): ghim lại SAU khi rà `git diff 9aa40ac a0702d0 -- ci.yml` (bỏ chú thích) — chỉ hai job packet-loop
# đổi (#1343 = 26090fd), dấu vân bảy job còn lại và `<workflow>` giữ nguyên. `gate-packet-loop` cũ thành job mảnh `gate-packet-loop-manh`
# (MỚI); `gate-packet-loop` nay là job gom. Đổi NGOÀI lệnh: `if:` cấp job (mảnh `packet_loop != 'bo_qua'`, gom `!cancelled()`) và ma trận
# `manh` 0..15 (script luôn chạy ĐỦ); bỏ `if: che_do != 'duong_nhanh'` ở năm bước và bỏ bước liệt kê `DUONG_NHANH`; bỏ bước cài Ruff ở
# hai job (script vẫn cài bản ghim, các job `gate*` khác còn dùng); `shell: bash` + env `PACKET_LOOP_MANH`/`PACKET_LOOP_RA` ở bước mảnh,
# `PACKET_LOOP`/`KQ_MANH` ở bước gom (script xoá cả bốn — t30); `upload-artifact`/`download-artifact` (nếp đã có trong `$NepCaiDat`);
# job gom chỉ còn Force LF + checkout + setup-python, `timeout-minutes: 10` (t9 canh trần). Đổi LỆNH: `packet-loop selftest` chạy
# `packet_loop_test_manh.py` (mảnh, sổ ca − `CA_DAI`, không đột biến) thay `packet_loop_test.py`; bước MỚI `gom manh packet-loop (so TAP
# ca; wp1343)` = `packet_loop_test_manh.py --gom manh --n 16`. Gương: script giữ `packet_loop_test.py` TRỌN + dòng `THAY BẰNG` nêu tên hai bước.
# WP1663 r14: 6ffdab185 thêm don-ref chỉ Linux; bước parser dùng artifact nạp trước và stage production trước selftest trọn.
$DauVanCi = @{ '<workflow>' = '44136fa355b3'; 'gate' = '63dc12af15ef'; 'gate-cong-cu' = '3d82f41a1eb5'; 'gate-cong-cu-gop' = 'ade3f0565731'
               'gate-nhanh-gop' = '3d6daa7c4f6c'; 'gate-nhanh-manh' = 'ac39ba6c783c'
               'gate-ops' = '23ab765cb2b8'; 'gate-packet-loop' = '67a508fb841f'; 'gate-packet-loop-manh' = '7ac25a233100'
               'gate-registry' = '25db60055731' }
# Trả về các hàng "tên :: đích đuôi" của ci.yml mà script KHÔNG gương và KHÔNG khai tên, cộng các job có dấu vân lệch bảng ghim
# (`$DauVan`; $null = chỉ bộ so từng dòng — t34 dùng để đo răng riêng từng chốt). Rỗng = gương đủ.
function Tim-ThieuGuong { param([string]$Ci, [string]$Tep, [string[]]$Nep, [hashtable]$DauVan, [switch]$ChiBoSoTungDong)
    # Lớp dấu vân tắt được LẶNG LẼ bằng bao nhiêu cách thì kiểm ở chỗ TIÊU THỤ đối số, không ở chỗ gán biến (đo trên d53e681: bỏ đối số ở t32, `$DauVanCi = $null`
    # ⇒ t32 từ chối; nhưng `$null` hay một biến khác viết thẳng ở lời gọi của t32 ⇒ t32 ĐẠT, cả bộ 35/35 — chốt kiểm BIẾN, lời gọi dùng thứ khác).
    # Muốn CHỈ bộ so từng dòng thì phải gọi TÊN cờ `-ChiBoSoTungDong` (chỉ t34 dùng); `$null`, `@{}`, bảng thiếu `<workflow>` hay thiếu đối số đều bị từ chối.
    if (-not $ChiBoSoTungDong -and ($null -eq $DauVan -or -not $DauVan.ContainsKey('<workflow>'))) {
        throw 'KHONG DO DUOC: Tim-ThieuGuong thieu bang dau van (null / rong / thieu <workflow>) — lop dau van bi tat; CHI bo so tung dong thi goi -ChiBoSoTungDong' }
    $dong = @(Doc-DichCi $Ci)
    $tStr = [System.Management.Automation.Language.StringConstantExpressionAst]
    $tVar = [System.Management.Automation.Language.VariableExpressionAst]
    $bien = [string][char]30
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Tep, [ref]$null, [ref]$null)
    $nut = @($ast.FindAll({ param($x) $x -is [System.Management.Automation.Language.StringConstantExpressionAst] }, $true))
    $hang = @($nut | ForEach-Object Value)
    # Đuôi LIỀN SAU mỗi hằng trong mảng / lệnh của script: hằng ⇒ giá trị, BIẾN ⇒ dấu hiệu `$bien` + tên (chỉ khớp một hằng CÓ MẶT trong
    # script), thứ khác (chuỗi nội suy, biểu thức) ⇒ '*'.
    $cap = @{}
    foreach ($n in $nut) {
        $p = $n.Parent
        $ds = @(if ($p -is [System.Management.Automation.Language.ArrayLiteralAst]) { $p.Elements }
                elseif ($p -is [System.Management.Automation.Language.CommandAst]) { $p.CommandElements } else { $n })
        $i = [array]::IndexOf($ds, $n)
        $duoi = @(for ($k = $i + 1; $k -lt $ds.Count; $k++) {
            if ($ds[$k] -is $tStr) { $ds[$k].Value } elseif ($ds[$k] -is $tVar) { $bien + $ds[$k].VariablePath.UserPath } else { '*' } })
        if (-not $cap.ContainsKey($n.Value)) { $cap[$n.Value] = @() }
        $cap[$n.Value] += , $duoi
    }
    # `$env:KHOA = 'hằng'` của script: khoá mà ci.yml đặt bằng hằng thì script (nếu ĐẶT nó, không chỉ xoá) phải đặt đúng giá trị ấy.
    $gan = @{}
    foreach ($a in $ast.FindAll({ param($x) $x -is [System.Management.Automation.Language.AssignmentStatementAst] }, $true)) {
        if ($a.Left -is [System.Management.Automation.Language.VariableExpressionAst] -and $a.Left.VariablePath.DriveName -eq 'env' -and
            $a.Right -is [System.Management.Automation.Language.CommandExpressionAst] -and $a.Right.Expression -is $tStr) {
            $kh = $a.Left.VariablePath.UserPath.Substring(4)
            if (-not $gan.ContainsKey($kh)) { $gan[$kh] = @() }
            $gan[$kh] += $a.Right.Expression.Value
        }
    }
    $thieu = @(foreach ($x in $dong) {
        $ten, $dich, $sau = $x -split "`t", 3
        $c = @(if ($sau) { $sau -split [char]31 })
        $co = $false
        if ($dich -eq '<PIN>') { $co = $hang -ccontains $sau }
        elseif ($dich -eq '<ENV>') { $kv = $sau -split '=', 2; $co = (-not $gan.ContainsKey($kv[0])) -or ($gan[$kv[0]] -ccontains $kv[1]) }
        elseif ($dich -like '<USES>*') { $co = $Nep -ccontains $dich }
        elseif ($dich -eq '<KHONG-DICH>') { $co = $Nep -ccontains $ten }
        elseif ($cap.ContainsKey($dich)) { $co = @($cap[$dich] | Where-Object { Khop-Duoi $c $_ $hang }).Count -gt 0 }
        # "Có TÊN ĐÚNG trong một dòng KHÔNG CHẠY/THAY BẰNG": hằng chuỗi BẮT ĐẦU bằng một trong hai cụm ấy và chứa tên trong nháy kép — không
        # phải MỌI hằng chuỗi chứa tên (đo trên c848fee: thay dòng gương bằng `Noi 'ghi chu "<tên bước>"'` ⇒ t32 ĐẠT).
        $khai = [bool]$ten -and @($hang | Where-Object { $_ -cmatch '^ *(KHÔNG CHẠY|THAY BẰNG)' -and $_.Contains('"' + $ten + '"') }).Count -gt 0
        if (-not $co -and -not $khai) { "$ten :: $dich $($c -join ' ')" }
    })
    if ($null -ne $DauVan) {
        $nay = Doc-DauVanCi $Ci
        $thieu += @(foreach ($j in ($nay.Keys | Sort-Object)) {
            if (-not $DauVan.ContainsKey($j)) { "job $j :: <DAU-VAN> job MOI chua ghim — ghim: '$j' = '$($nay[$j])'" }
            elseif ($DauVan[$j] -cne $nay[$j]) { "job $j :: <DAU-VAN> da DOI ($($DauVan[$j]) -> $($nay[$j])) — ra gương rồi ghim: '$j' = '$($nay[$j])'" }
        })
        $thieu += @(foreach ($j in ($DauVan.Keys | Sort-Object)) { if (-not $nay.ContainsKey($j)) { "job $j :: <DAU-VAN> job da MAT khoi ci.yml — bo dong ghim" } })
    }
    return @($thieu | Select-Object -Unique)
}
Ca 't32 moi buoc gate* co guong trong script hoac co ten trong dong KHONG CHAY' {
    # Nối dây của lớp dấu vân: `Tim-ThieuGuong` TỰ từ chối bảng null / rỗng / thiếu `<workflow>` / thiếu đối số (chốt ở chỗ tiêu thụ; t34 khoá bằng bốn lời gọi).
    $thieu = @(Tim-ThieuGuong (Join-Path $GocKho '.github/workflows/ci.yml') $Script $NepCaiDat $DauVanCi)
    if ($thieu.Count -gt 0) { throw "ci.yml lech guong / dau van (buoc khong co guong, khong co ten trong dong KHONG CHAY, hoac job doi): $($thieu -join ' | ')" }
}

# t34 khoá CHÍNH bộ so của t32 bằng kho GIẢ: nền sạch phải ra RỖNG, mỗi đột biến (ci.yml hoặc script) phải ra KHÁC RỖNG. Không có ca
# này thì t32 chỉ "có mặt" — chạy trên ci.yml thật nó đúng khi và chỉ khi master chưa trôi, tức không bao giờ ĐỎ trong bộ.
# Ba nhóm hàng, mỗi nhóm một lý do:
#   · SO TỪNG DÒNG (không truyền dấu vân): mỗi chốt của `Doc-DichCi` / `Tim-ThieuGuong` có MỘT hàng đột biến, và nền sạch chứa đúng thứ chốt ấy
#     phải bỏ qua (bước nối dòng, dòng chú thích mang tên tệp, `$BIEN` trong lệnh, `&&` sau lệnh, bước `duong_nhanh`, `env` cấp job, `AL_VER`) —
#     bỏ riêng chốt nào thì nền sạch HOẶC hàng của nó ĐỎ (đo 33 chốt; xem "Lượt 18" ở đầu tệp).
#   · CHỈ DẤU VÂN: đột biến ở ci.yml mà bộ so từng dòng KHÔNG thấy (tiền tố, lệnh không đích, `env` kiểu số, `git config`, `with`, job `uses:`,
#     `if:` theo nền) — phải khác rỗng khi có dấu vân; và chú thích / dòng trống / CRLF KHÔNG được làm dấu vân đổi (không ồn).
Ca 't34 bo so guong: ci.yml / script bi dot bien => t32 phai DO' {
    $d = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $d
    New-Item -ItemType Directory -Force -Path $d | Out-Null
    $scrNen = @'
param([string]$AlVer = '1.7.7')
Chay-Py 'alpha' @('scripts/a.py', 'sub', '--json')
Chay-Py 'beta' @('ops/b_test.py')
Chay-Bash 'gamma' @('ops/c.sh', 'x')
$env:WORKERS = '2'
$env:JOBENV = '7'
foreach ($t in 'rg', 'shellcheck') { & $Bash 'ops/d.sh' $t }
& $PyTen -m pip install --quiet PyYAML==6.0.3
Chay-Py 'cont' @('scripts/g.py', 'x', '--json')
Chay-Py 'opc' @('ops/h_test.py')
Chay-Py 'flag' @('scripts/f.py', '--json')
Chay-Bash 'alver' @('ops/e.sh')
Noi 'KHÔNG CHẠY: "delta"'
Noi 'KHÔNG CHẠY: ""'
'@
    $ciNen = @'
jobs:
  chuan-bi:
    steps:
      - run: python ops/chi_o_chuan_bi.py
  tai-dung:
    uses: ./.github/workflows/x.yml
  gate:
    env:
      JOBENV: "7"
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - name: alpha
        run: python scripts/a.py sub --json
      - name: beta
        run: python ops/b_test.py
      - name: gamma
        env:
          WORKERS: "2"
        run: bash ops/c.sh x
      - name: dd
        run: |
          bash ops/d.sh rg
          bash ops/d.sh shellcheck
      - name: pip
        run: python -m pip install --quiet PyYAML==6.0.3
      - name: nep
        run: git config --global core.abbrev 7
      - name: cont
        run: |
          # python scripts/zzz.py chi nam trong chu thich
          python scripts/g.py @@BS@@
            x --json
      - name: opc
        run: python ops/h_test.py && echo xong
      - name: flag
        run: python scripts/f.py $FLAG
      - name: alver
        shell: bash
        env:
          AL_VER: 1.7.7
        run: bash ops/e.sh
      - name: dn
        if: ${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}
        run: python scripts/zz_chi_duong_nhanh.py
      - name: delta
        run: python ops/delta.py
'@
    $ciNen = $ciNen.Replace('@@BS@@', [string][char]92)
    $nep = @('pip', 'nep', '<USES>actions/checkout')
    $thu = { param($ci, $scr, $dv)
        Set-Content -LiteralPath (Join-Path $d 'ci.yml') -Value $ci -Encoding utf8NoBOM
        Set-Content -LiteralPath (Join-Path $d 's.ps1') -Value $scr -Encoding utf8NoBOM
        if ($null -eq $dv) { @(Tim-ThieuGuong (Join-Path $d 'ci.yml') (Join-Path $d 's.ps1') $nep -ChiBoSoTungDong) }
        else { @(Tim-ThieuGuong (Join-Path $d 'ci.yml') (Join-Path $d 's.ps1') $nep $dv) } }
    $nen = @(& $thu $ciNen $scrNen $null)
    # Chốt ở chỗ TIÊU THỤ: lớp dấu vân không tắt được lặng lẽ bằng thiếu đối số / `$null` / `@{}` / bảng thiếu `<workflow>` (mỗi lời gọi phải ném).
    $cF = Join-Path $d 'ci.yml'; $sF = Join-Path $d 's.ps1'
    $tuChoi = [ordered]@{
        'thieu doi so DauVan'      = { Tim-ThieuGuong $cF $sF $nep }
        'DauVan = $null'           = { Tim-ThieuGuong $cF $sF $nep $null }
        'DauVan = @{}'             = { Tim-ThieuGuong $cF $sF $nep @{} }
        'DauVan thieu <workflow>'  = { Tim-ThieuGuong $cF $sF $nep @{ gate = 'x'; 'gate-ops' = 'y' } }
    }
    foreach ($ten in $tuChoi.Keys) {
        $nem = $false
        try { $null = & $tuChoi[$ten] } catch { $nem = $true }
        if (-not $nem) { throw "dau van: '$ten' KHONG bi tu choi — lop dau van tat duoc lang le" }
    }
    if ($nen.Count -ne 0) { throw "KHONG DO DUOC: kho gia sach ma bo so van bao thieu: $($nen -join ' | ')" }
    $dau = Doc-DauVanCi (Join-Path $d 'ci.yml')
    $nenDv = @(& $thu $ciNen $scrNen $dau)
    if ($nenDv.Count -ne 0) { throw "KHONG DO DUOC: kho gia sach ma dau van van bao lech: $($nenDv -join ' | ')" }
    $dotBien = [ordered]@{
        'them co --strict vao buoc da guong'       = @($ciNen.Replace('sub --json', 'sub --strict --json'), $scrNen)
        'buoc moi trung (dich, doi so dau)'      = @(($ciNen + "`n      - name: alpha2`n        run: python scripts/a.py sub --lane-moi`n"), $scrNen)
        'lenh con moi cua cung dich'             = @($ciNen.Replace('a.py sub --json', 'a.py newsub --json'), $scrNen)
        'script bo co --json'                    = @($ciNen, $scrNen.Replace("'sub', '--json'", "'sub'"))
        'script bo han buoc alpha'               = @($ciNen, $scrNen.Replace("Chay-Py 'alpha' @('scripts/a.py', 'sub', '--json')", ''))
        'buoc uses: cuc bo moi'                  = @(($ciNen + "`n      - uses: ./.github/actions/gate-moi`n"), $scrNen)
        'doi ghim PyYAML o ci.yml'               = @($ciNen.Replace('PyYAML==6.0.3', 'PyYAML==6.0.4'), $scrNen)
        'doi ghim AL_VER o ci.yml'               = @($ciNen.Replace('AL_VER: 1.7.7', 'AL_VER: 1.7.8'), $scrNen)
        'job moi khong mang tien to gate'        = @(($ciNen + "`n  kiem-moi:`n    steps:`n      - name: moi`n        run: python scripts/moi.py`n"), $scrNen)
        'buoc moi KHONG TEN, dich la'            = @(($ciNen + "`n      - run: python scripts/moi.py`n"), $scrNen)
        'doi gia tri env o ci.yml'               = @($ciNen.Replace('WORKERS: "2"', 'WORKERS: "4"'), $scrNen)
        'doi gia tri env cap job o ci.yml'       = @($ciNen.Replace('JOBENV: "7"', 'JOBENV: "8"'), $scrNen)
        'script doi gia tri env'                 = @($ciNen, $scrNen.Replace("WORKERS = '2'", "WORKERS = '4'"))
        'buoc moi khong co dich (actionlint)'    = @(($ciNen + "`n      - name: lint`n        run: actionlint -color`n"), $scrNen)
        'them co vao lenh noi dong'              = @($ciNen.Replace('x --json', 'x --strict --json'), $scrNen)
        'doi thu tu doi so (moi doi so deu la hang cua script)' = @($ciNen.Replace('sub --json', '--json sub'), $scrNen)
        'nhay kep khong can bang sau lenh'       = @($ciNen.Replace('ops/h_test.py && echo xong', 'ops/h_test.py "xong'), $scrNen)
        'doi so MOI qua bien cua script (jq)'    = @(($ciNen + "`n      - name: jq`n        run: bash ops/d.sh jq`n"), $scrNen)
        'script bo gia tri khoi vong lap bien'   = @($ciNen, $scrNen.Replace("foreach (`$t in 'rg', 'shellcheck')", "foreach (`$t in 'rg')"))
        'script giu ten buoc trong chuoi la'     = @($ciNen, $scrNen.Replace('KHÔNG CHẠY: "delta"', 'ghi chu: "delta"'))
        'doi so khac HOA/thuong (--JSON)'        = @($ciNen.Replace('sub --json', 'sub --JSON'), $scrNen)
        'doi so qua bien khac HOA/thuong (RG)'   = @(($ciNen + "`n      - name: rg`n        run: bash ops/d.sh RG`n"), $scrNen)
        'ten buoc la chuoi con cua ten da khai'  = @(($ciNen + "`n      - name: del`n        run: echo hi`n"), $scrNen)
        'ten buoc trong chuoi co KHONG CHAY giua chuoi' = @($ciNen, $scrNen.Replace('KHÔNG CHẠY: "delta"', 'ghi chu: KHÔNG CHẠY "delta"'))
        'ten buoc trong dong khong chay viet thuong' = @($ciNen, $scrNen.Replace('KHÔNG CHẠY: "delta"', 'không chạy: "delta"'))
    }
    foreach ($ten in $dotBien.Keys) {
        $ci, $sc = $dotBien[$ten]
        if ($ci -ceq $ciNen -and $sc -ceq $scrNen) { throw "KHONG DO DUOC: dot bien '$ten' khong doi gi (chuoi thay khong co mat)" }
        $r = @(& $thu $ci $sc $null)
        if ($r.Count -eq 0) { throw "bo so guong MU: dot bien '$ten' khong lam t32 DO" }
    }
    # Chỉ dấu vân: ci.yml đổi ở kênh bộ so từng dòng không thấy. Không khẳng định bộ so từng dòng RỖNG ở đây (nếu sau này nó học thêm kênh
    # thì hàng này vẫn đúng) — chỉ đòi dấu vân bắt được.
    $chiDau = [ordered]@{
        'tien to truoc dich (python -O)'         = $ciNen.Replace('python scripts/a.py sub --json', 'python -O scripts/a.py sub --json')
        'lenh khong dich them vao buoc da guong' = $ciNen.Replace('run: python scripts/a.py sub --json', "run: |`n          python scripts/a.py sub --json`n          actionlint -color")
        'env kieu so thay chuoi'                 = $ciNen.Replace('WORKERS: "2"', 'WORKERS: 4')
        'dong git config cua buoc khong dich'    = $ciNen.Replace('core.abbrev 7', 'core.abbrev 8')
        'with: doi gia tri'                      = $ciNen.Replace('fetch-depth: 0', 'fetch-depth: 1')
        'job uses: them job tai dung'            = $ciNen + "`n  tai-dung-moi:`n    uses: ./.github/workflows/x.yml`n"
        'job uses: doi duong dan'                = $ciNen.Replace('workflows/x.yml', 'workflows/y.yml')
        'if: Linux-only o buoc da guong'         = $ciNen.Replace("- name: alpha`n", "- name: alpha`n        if: runner.os == 'Linux'`n")
        'buoc ghim thieu =='                     = $ciNen.Replace('PyYAML==6.0.3', 'PyYAML==6.0.3 pytest')
        'defaults.run cap job (cwd cua moi buoc)' = $ciNen.Replace("  gate:`n    env:", "  gate:`n    defaults:`n      run:`n        working-directory: ops`n    env:")
        'container cap job'                      = $ciNen.Replace("  gate:`n    env:", "  gate:`n    container: python:3.13`n    env:")
        'services cap job'                       = $ciNen.Replace("  gate:`n    env:", "  gate:`n    services:`n      db:`n        image: postgres`n    env:")
        'continue-on-error cap job'              = $ciNen.Replace("  gate:`n    env:", "  gate:`n    continue-on-error: true`n    env:")
        'env cap workflow'                       = "env:`n  FOO: 1`n" + $ciNen
        'shell: doi bash sang pwsh'              = $ciNen.Replace('shell: bash', 'shell: pwsh')
        'defaults cap workflow'                  = "defaults:`n  run:`n    working-directory: ops`n" + $ciNen
        'with cap job (job uses:)'               = $ciNen.Replace("    uses: ./.github/workflows/x.yml`n", "    uses: ./.github/workflows/x.yml`n    with:`n      k: 1`n")
        'env cap job kieu so thay chuoi'         = $ciNen.Replace('JOBENV: "7"', 'JOBENV: 7')
        'if cap job'                             = $ciNen.Replace("  gate:`n    env:", "  gate:`n    if: github.event_name == 'push'`n    env:")
        'job bien mat khoi ci.yml'               = $ciNen.Replace("  tai-dung:`n    uses: ./.github/workflows/x.yml`n", '')
    }
    foreach ($ten in $chiDau.Keys) {
        $ci = $chiDau[$ten]
        if ($ci -ceq $ciNen) { throw "KHONG DO DUOC: dot bien dau van '$ten' khong doi gi (chuoi thay khong co mat)" }
        if (@(& $thu $ci $scrNen $dau).Count -eq 0) { throw "dau van MU: dot bien '$ten' o ci.yml khong lam t32 DO" }
    }
    # Không ồn: chú thích trong thân `run`, dòng trống, CRLF không phải thay đổi của bước.
    $khongDoi = [ordered]@{
        'them chu thich trong than run'          = $ciNen.Replace("bash ops/d.sh rg`n", "# ghi chu moi`n          bash ops/d.sh rg`n")
        'them dong trong trong than run'         = $ciNen.Replace("bash ops/d.sh rg`n", "bash ops/d.sh rg`n`n")
        'doi dau dong sang CRLF'                 = $ciNen.Replace("`n", "`r`n")
        'doi buoc chi chay o duong_nhanh'        = $ciNen.Replace('zz_chi_duong_nhanh.py', 'zz_khac.py')
        'doi thu tu khoa trong buoc'             = $ciNen.Replace("        shell: bash`n        env:`n          AL_VER: 1.7.7`n", "        env:`n          AL_VER: 1.7.7`n        shell: bash`n")
        'doi buoc cua job chuan-bi'              = $ciNen.Replace('python ops/chi_o_chuan_bi.py', 'python ops/chi_o_chuan_bi_moi.py')
        'them khoang trang cuoi dong trong than run' = $ciNen.Replace("bash ops/d.sh rg`n", "bash ops/d.sh rg   `n")
    }
    foreach ($ten in $khongDoi.Keys) {
        $ci = $khongDoi[$ten]
        if ($ci -ceq $ciNen) { throw "KHONG DO DUOC: hang khong-on '$ten' khong doi gi (chuoi thay khong co mat)" }
        $r = @(& $thu $ci $scrNen $dau)
        if ($r.Count -gt 0) { throw "dau van ON: '$ten' khong phai thay doi cua buoc ma van lam t32 DO: $($r -join ' | ')" }
    }
}

# Wrapper lease THẬT (`ops/chay_lease_publish_test.sh`) chọn Python THEO TÊN trên PATH của phiên gọi. `python` giả (thoát 0) ĐẦU PATH,
# `python3` thật sau nó: Tim-Python bỏ nó, wrapper thì chạy nó ⇒ đo trên 9b8a420: `lease-publish selftest` rc=0 ĐẠT, script rc=0, bộ
# test (giả, thoát 1) không chạy. Lượt đối chứng không shim: wrapper THẬT phải tới được bộ test (dấu in ra, rc=1) — không thế thì ca
# không có răng. Windows: shim là bản chép `whoami.exe` (thoát 0, không in `TLPY=`) — KHÔNG ĐO ĐƯỢC trên nền này.
Ca 't33 python gia chi o ten python dau PATH => cong lease (wrapper chon theo TEN) khong DAT' {
    $k = Dung-Kho
    Copy-Item -LiteralPath (Join-Path $GocKho 'ops/chay_lease_publish_test.sh') -Destination (Join-Path $k 'ops/chay_lease_publish_test.sh') -Force
    Set-Content -LiteralPath (Join-Path $k 'ops/cai_actionlint.sh') -Encoding utf8NoBOM -Value @'
mkdir -p "$AL_DICH"
echo '#!/bin/sh' > "$AL_DICH/actionlint"
echo 'echo 1.7.7' >> "$AL_DICH/actionlint"
chmod +x "$AL_DICH/actionlint"
'@
    Set-Content -LiteralPath (Join-Path $k 'ops/lease_publish_test.py') -Encoding utf8NoBOM -Value "import sys; print('THAT-CHAY-LEASE-T33'); sys.exit(1)"
    & git -C $k add -A
    & git -C $k -c user.email=t@t -c user.name=t commit -qm wrapper-that
    $a = Chay $k
    if ($a.ra -notmatch 'lease-publish selftest +rc=1' -or $a.ra -notmatch 'THAT-CHAY-LEASE-T33') {
        throw "KHONG DO DUOC: wrapper THAT khong toi duoc bo test o luot doi chung (rc_script=$($a.rc))" }
    Remove-Item -LiteralPath (Join-Path $k 'dist') -Recurse -Force -ErrorAction SilentlyContinue
    $shim = Join-Path (Split-Path $k) 'shim-python'
    New-Item -ItemType Directory -Force -Path $shim | Out-Null
    if ($IsWindows) { Copy-Item -LiteralPath (Join-Path $env:SystemRoot 'System32/whoami.exe') -Destination (Join-Path $shim 'python.exe') }
    else {
        Set-Content -LiteralPath (Join-Path $shim 'python') -Value "#!/bin/sh`nexit 0" -Encoding utf8NoBOM
        & chmod +x (Join-Path $shim 'python')
    }
    $b = Chay $k @() @{ PATH = "$shim$Sep$env:PATH" }
    if ($b.ra -match 'lease-publish selftest +rc=0' -or $b.rc -eq 0) {
        throw "python gia chi o ten python: wrapper chon no, cong lease DAT ma bo test khong chay (rc_script=$($b.rc))" }
    # Lượt 3 — vế `$LASTEXITCODE -eq 0` của thăm dò: `python` in `TLPY=3.12.0` RỒI thoát 3 không phải bằng chứng. Bỏ vế ấy thì cổng lease
    # CHẠY shim và ra `lease-publish selftest rc=3 ĐỎ` (thay vì BỎ QUA/KHÔNG ĐO ĐƯỢC). Nền Windows: shim cần `.exe` in được `TLPY=` — KHÔNG ĐO ĐƯỢC.
    if (-not $IsWindows) {
        Set-Content -LiteralPath (Join-Path $shim 'python') -Value "#!/bin/sh`necho TLPY=3.12.0`nexit 3" -Encoding utf8NoBOM
        $c = Chay $k @() @{ PATH = "$shim$Sep$env:PATH" }
        if ($c.ra -match 'lease-publish selftest +rc=' -or $c.rc -eq 0) {
            throw "python in TLPY= roi thoat 3: tham do van tin no, cong lease chay shim (rc_script=$($c.rc))" }
    }
}

# t35 khoá cái mà t32 KHÔNG đo (cả mức mặc định, `nhanh` lẫn `day-du`): t32 đọc VĂN BẢN script (mọi hằng chuỗi trong AST) nên một cổng chỉ cần CÒN CHỮ là "có gương". Đo trên 72dc360:
# bọc `Chay-Py 'golden-test' …` trong `if ($false) { }` / `if ($Muc -eq 'khong-co') { }`, đổi nó thành một mảng không dùng, hoặc đặt trong
# một hàm không ai gọi ⇒ t32 ĐẠT và cả bộ 34/34 — script không còn chạy `golden-test` mà không ca nào đỏ. Ca này chạy script THẬT trên kho giả
# (mọi cổng là stub thoát 0) và đòi tên cổng IN RA khớp bảng ghim: cổng biến mất khỏi lượt chạy ⇒ ĐỎ; thêm cổng mà quên khai ⇒ ĐỎ.
# Lượt MẶC ĐỊNH chạy KHÔNG `-Muc` (đo trên d53e681: đổi `[string]$Muc = 'nhanh'` thành `'day-du'` ⇒ cả bộ 35/35, vì chỉ có lượt `-Muc nhanh` tường minh).
# Bộ so (`Tim-CongLech`) có hàng đột biến SCRIPT riêng như t34 có cho t32 — không có hàng thì gỡ `thua`/`thieu`/lượt mặc định khỏi t35 vẫn 35/35 vì script nền sạch.
# Giới hạn: đo TÊN cổng đã chạy, không đo đối số lúc chạy (stub bỏ qua đối số; đối số do t32 so với ci.yml). Windows: KHÔNG ĐO ĐƯỢC ở đây — bảng
# bỏ hai cổng ci.yml cũng bỏ trên Windows (`don-nhanh selftest (ps1)`, `ci-phamvi selftest`) và `update-linux selftest` ngoài Linux (ci.yml gác
# `RUNNER_OS = Linux`), phần còn lại chưa chạy trên Windows thật.
$CongDayDu = @('cong_cu kiem-tra', 'cong_cu_test', 'lease-publish selftest', 'packet-loop selftest', 'registry test', 'don-nhanh selftest (ps1)',
               'py_compile', 'codex credential selftest', 'bien-nhan v2 selftest', 'idiom-ba-ten selftest', 'eol-policy selftest', 'pre-push selftest',
               'gate lifecycle selftest', 'eol-policy survey', 'bundled-fragment check', 'gen_instructions selftest', 'command-registry unit',
               'tl selftest', 'workflow-audit strict', 'golden-test', 'doc-claims-check strict', 'determinism-audit strict', 'ci-phamvi guard',
               'ci-phamvi selftest', 'release-check full', 'release-verify strict', 'tl_boot smoke', 'update-linux selftest', 'don-ref selftest (chốt xoá ref)', 'nhanh_don_duoc_test',
               'release-bundle a', 'release-bundle b', 'release-bundle tất định')
# Chạy script `$Scr` trên kho giả với đối số `$DoiMuc`; trả về cổng THIẾU so với `$Bang` và cổng THỪA (in ra mà bảng không khai).
function Tim-CongLech { param([string]$Scr, [string[]]$DoiMuc, [string[]]$Bang)
    $k = Dung-Kho $Scr
    $a = Chay $k $DoiMuc
    $co = @(foreach ($d in ($a.ra -split "`n")) { if ($d -cmatch '^  ([^ ].*?) +rc=[^ ]* +') { $Matches[1] } })
    if ($co.Count -eq 0) { throw "KHONG DO DUOC: khong doc duoc dong cong nao trong output (rc_script=$($a.rc))" }
    $can = @($Bang | Where-Object { (-not $IsWindows -or ($_ -cne 'don-nhanh selftest (ps1)' -and $_ -cne 'ci-phamvi selftest')) -and
                                    ($IsLinux -or $_ -cnotin ('update-linux selftest', 'don-ref selftest (chốt xoá ref)')) })
    return @{ thieu = @($can | Where-Object { $co -cnotcontains $_ }); thua = @($co | Where-Object { $can -cnotcontains $_ }) }
}
Ca 't35 script CHAY du cac cong (ten cong in ra khop bang ghim, khong chi co mat trong van ban)' {
    # `nhanh` là mức MẶC ĐỊNH (sáu cổng đầu của bảng); `day-du` là toàn bảng. Lượt `mac dinh` KHÔNG truyền `-Muc`.
    $nhanh = @($CongDayDu[0..5])
    $luot = [ordered]@{
        'mac dinh' = @{ Doi = @();                  Bang = $nhanh }
        'nhanh'    = @{ Doi = @('-Muc', 'nhanh');   Bang = $nhanh }
        'day-du'   = @{ Doi = @('-Muc', 'day-du');  Bang = $CongDayDu }
    }
    foreach ($ten in $luot.Keys) {
        $r = Tim-CongLech $Script $luot[$ten].Doi $luot[$ten].Bang
        if ($r.thieu.Count -gt 0 -or $r.thua.Count -gt 0) {
            throw "muc $($ten): cong khong khop bang ghim — KHONG CHAY: [$($r.thieu -join ' | ')]; CHAY MA CHUA KHAI: [$($r.thua -join ' | ')]" }
    }
    # Hàng đột biến của chính bộ so: script bị đổi ⇒ `Tim-CongLech` phải ra ĐÚNG hiệu số (không chỉ "ném lỗi"): `Thieu` = cổng phải nằm trong THIẾU, `Thua` = cổng phải nằm trong THỪA.
    $nen = [IO.File]::ReadAllText($Script)
    $vong = "(?m)^([ \t]*)(Chay-Py[ \t]+'{0}'[ \t][^\r\n]*)$"
    $dot = [ordered]@{
        'cong golden-test boc trong if false (day-du)' = @{ Luot = 'day-du'; Mau = ($vong -f 'golden-test'); Thay = '${1}if ($$false) { ${2} }'; Thieu = 'golden-test' }
        'cong packet-loop chi con o day-du (nhanh)'    = @{ Luot = 'nhanh'; Mau = (($vong -replace 'Chay-Py', 'Chay-PacketLoop') -f 'packet-loop selftest'); Thay = '${1}if ($$Muc -eq ''day-du'') { ${2} }'; Thieu = 'packet-loop selftest' }
        'cong golden-test doi ten (day-du)'            = @{ Luot = 'day-du'; Mau = "(?m)^([ \t]*Chay-Py[ \t]+)'golden-test'"; Thay = '${1}''golden-test2'''; Thieu = 'golden-test'; Thua = 'golden-test2' }
        'cong moi chua khai bang (day-du)'             = @{ Luot = 'day-du'; Mau = ($vong -f 'golden-test'); Thay = ('${1}${2}' + "`n" + '${1}Chay-Py ''cong-moi'' @(''ops/cong_cu.py'', ''kiem-tra'')'); Thua = 'cong-moi' }
        'muc mac dinh doi sang day-du'                 = @{ Luot = 'mac dinh'; Mau = '(\[string\]\$Muc = )''nhanh'''; Thay = '${1}''day-du'''; Thua = 'golden-test' }
    }
    $dr = Join-Path ([IO.Path]::GetTempPath()) ('ccw-' + [guid]::NewGuid().ToString('N').Substring(0, 10))
    $script:Rac += $dr
    New-Item -ItemType Directory -Force -Path $dr | Out-Null
    foreach ($ten in $dot.Keys) {
        $h = $dot[$ten]
        if (-not $luot.Contains($h.Luot)) { throw "KHONG DO DUOC: hang '$ten' goi luot '$($h.Luot)' khong co" }
        if ([regex]::Matches($nen, $h.Mau).Count -ne 1) { throw "KHONG DO DUOC: dot bien '$ten' khong khop dung 1 cho trong script (mau khong co mat / khong duy nhat)" }
        $tep = Join-Path $dr 'chay-cong-windows.ps1'
        Set-Content -LiteralPath $tep -Value ([regex]::Replace($nen, $h.Mau, $h.Thay)) -Encoding utf8NoBOM -NoNewline
        $r = Tim-CongLech $tep $luot[$h.Luot].Doi $luot[$h.Luot].Bang
        $dung = $(if ($h['Thieu']) { $r.thieu -ccontains $h['Thieu'] } else { $true }) -and $(if ($h['Thua']) { $r.thua -ccontains $h['Thua'] } else { $true })
        if (-not $dung) { throw "bo so cua t35 MU: dot bien '$ten' khong ra dung hieu so (thieu=[$($r.thieu -join ' | ')]; thua=[$($r.thua -join ' | ')])" }
    }
}

# `dist` CHƯA theo dõi là symlink/junction tới thư mục NGOÀI kho, đích KHÔNG có `actionlint/` (nên danh sách CHO PHÉP qua) và có sẵn
# `a.zip`/`b.zip`. Trước bản vá (16522a9): script đi tiếp, `cong-windows/` mọc ra ở đích (và `-Muc day-du` xoá hai zip ở đó). Sau: rc=2
# TRƯỚC mọi lần ghi — đích không có `cong-windows/`, hai zip còn nguyên. Ca `dist/cong-windows` là symlink: cùng chốt, mục con.
Ca 't36 dist chua theo doi la symlink ra ngoai kho => rc=2, khong ghi/xoa gi o dich' {
    foreach ($kieu in 'dist', 'dist/cong-windows') {
        $k = Dung-Kho
        $ngoai = Join-Path (Split-Path -Parent $k) 'ngoai-kho'
        New-Item -ItemType Directory -Force -Path $ngoai | Out-Null
        foreach ($z in 'a.zip', 'b.zip') { Set-Content -LiteralPath (Join-Path $ngoai $z) -Value 'giu' -Encoding utf8NoBOM }
        $lk = Join-Path $k $kieu
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $lk) | Out-Null
        if ($IsWindows) { New-Item -ItemType Junction -Path $lk -Target $ngoai | Out-Null } else { & ln -s $ngoai $lk }
        if (@(& git -C $k ls-files -- 'dist').Count -ne 0 -or -not ((Get-Item -LiteralPath $lk -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "KHONG DO DUOC: kho gia khong dung duoc $kieu la symlink CHUA theo doi" }
        $a = Chay $k
        if ($a.rc -ne 2 -or $a.ra -notmatch 'symlink/junction') { throw "$kieu symlink ra ngoai kho ma khong bi tu choi (rc=$($a.rc))" }
        $moc = @(Get-ChildItem -LiteralPath $ngoai -Force | ForEach-Object Name | Sort-Object)
        if (($moc -join ',') -cne 'a.zip,b.zip') { throw "${kieu}: script da ghi/xoa o thu muc ngoai kho (con: $($moc -join ', '))" }
    }
}

Ca 't37 stage production: checkout gia bi tu choi truoc moi hieu ung o ca ba muc; nguon ghim bat bien cua lab voi pin that: du/thieu/hong, child, rc, env va don stage' {
    $k = Dung-Kho; $py = Tim-PyYaml; $pd = $py.Dau
    $ngoai = Split-Path -Parent $k; $raStub = Join-Path $ngoai 'caller-output'; $null = New-Item -ItemType Directory -Force -Path $raStub # The stub's only output: a synthetic directory of its own, outside the checkout. A refused run must leave it empty.
    $dau = Join-Path $raStub 'child.txt'
    Set-Content -LiteralPath (Join-Path $k '.claude/dev/packet_loop_test.py') -Encoding utf8NoBOM -Value @'
import hashlib, os, sys
from pathlib import Path
assert not sys.argv[1:]
stage = Path(os.environ['PACKET_LOOP_MARKDOWN_STAGE']).resolve(strict=True)
assert stage.parent != Path(os.environ['STUB_AMBIENT']).parent
assert not stage.is_relative_to(Path.cwd())
inv = (stage / 'inventory.json').read_bytes()
Path(os.environ['STUB_CHILD']).write_text(str(stage) + '\n' + hashlib.sha256(inv).hexdigest())
sys.exit(int(os.environ['STUB_PL_RC']))
'@
    Set-Content -LiteralPath (Join-Path $k '.claude/dev/ci_dang_ky_test.py') -Encoding utf8NoBOM `
        -Value "import os; assert 'PACKET_LOOP_MARKDOWN_STAGE' not in os.environ"
    & git -C $k -c user.email=t@t -c user.name=t commit -qam stub # A clean checkout with a commit of its own that no operator approved: it must be refused for what it is, not for a stray change.
    $ambient = Join-Path $ngoai 'giu-nguyen'
    Set-Content -LiteralPath $ambient -Value 'cu'
    $moiTruong = @{ PACKET_LOOP_MARKDOWN_STAGE = $ambient; STUB_AMBIENT = $ambient; STUB_CHILD = $dau; STUB_PL_RC = '0' }
    # R3 mục 4 điểm 5: t37 chỉ đọc nguồn cố định. Trạng thái đường cố định được đo trước khi gọi W, bằng phép đọc không hiệu ứng; trạng thái có lab thuộc wp1685-tach-b.
    $labT = if ($IsWindows) { Join-Path ([IO.Path]::GetPathRoot([Environment]::SystemDirectory)) 'ProgramData/tra-luat/wp1663/launch.json' } else { '/var/lib/tra-luat/wp1663/launch.json' } # The place the runner itself fixes. Nothing here writes it or stands in for it.
    $cha = Split-Path -Parent (Split-Path -Parent $labT)
    $trangThai = if (-not (Test-Path -LiteralPath $cha)) { 'cha-khong-ton-tai' } elseif (Test-Path -LiteralPath $labT) { 'co-launch' } else { 'cha-ton-tai-khong-launch' }
    Write-Host "  t37 trạng thái đường cố định: $trangThai — $labT"
    if ($trangThai -eq 'co-launch') { throw "máy chạy manifest có launch.json ở đường cố định ($labT): kiểm sơ bộ KHÔNG ĐO ĐƯỢC, không ứng viên nào được nộp (R3 nghiem_thu 6)" }
    $nguyenNhan = if ($trangThai -eq 'cha-khong-ton-tai') { '1' } else { '[12]' } # Cha tồn tại: (2) khi chỉ quản trị ghi được, (1) khi không. Phép đọc ở đây không tự tính quyền hiệu lực; dòng runner nêu nguyên nhân nó thấy và được in ra.
    foreach ($muc in '', 'nhanh', 'day-du') { # The fabricated checkout, at every level: refused by the runner's qualification before any effect. No receipt, no verdict on any profile, no child, nothing in the stub's directory, the ambient binding untouched; the other gates are still measured.
        $a = Chay $k (@('-PacketLoopArtifactDir', $script:ParserArtifacts) + @(if ($muc) { '-Muc', $muc })) $moiTruong
        if ($a.rc -ne 4 -or $a.ra -notmatch "(?m)^  parser admission: backend_unqualified — \w+: \($nguyenNhan\) " -or $a.ra -match 'biên nhận parser:|parser ban-giao:|parser profile:|parser admission: run |du_tru_giay|thiếu D' -or
            $a.ra -notmatch '(?m)^  parser caller: KHÔNG ĐO ĐƯỢC — backend_unqualified' -or
            $a.ra -notmatch 'registry test +rc=0' -or (Get-ChildItem -LiteralPath $raStub -Force) -or (Get-Content -LiteralPath $ambient) -cne 'cu') {
            throw "checkout giả không bị từ chối trước mọi hiệu ứng ở mức '$muc', hoặc sai nguyên nhân cho trạng thái $trangThai (rc=$($a.rc))`n$($a.ra)"
        }
        Write-Host "  t37 mức '$muc': $([regex]::Match($a.ra, '(?m)^  parser admission: backend_unqualified — [^\r\n]+').Value.Trim())"
    }
    if ((Test-Path -LiteralPath $cha) -ne ($trangThai -ne 'cha-khong-ton-tai') -or (Test-Path -LiteralPath $labT)) { throw 'đường cố định đổi trong lúc chạy t37: không tiến trình nào được tạo thứ gì ở đó' }
}
Ca 't38 parser: deadline, disposition, ownership, publication, recovery' {
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $defs = $ast.EndBlock.Statements | Where-Object {
        $_ -is [System.Management.Automation.Language.FunctionDefinitionAst] -and
            ($_.Name -like '*Parser*' -or $_.Name -in 'Chay-PacketLoop','CongBo-KetQuaCaller','Noi','Trong-Checkout','DuongDan-That','Doc-TickNguyen','Doc-Gio','Moc6','Us6','Tinh-CutoffDon')
    }
    . ([scriptblock]::Create($defs.Extent.Text -join "`n"))
    Nap-ParserNative
    if (-not $IsWindows -and -not [ParserGate.PacketLoopPath]::Stop($null, [int]::MaxValue - 1)) { throw 'ESRCH sau khi nhóm đã thoát phải là đã gửi' }
    $pyT = Tim-PyYaml; $pdT = $pyT.Dau; $devDir = Split-Path -Parent $Script; $ParserGrant = 'fixture' # Injected outcomes: a mock grant, and the launcher replaced by an adapter that publishes through the real runner lifecycle (fixture entry) in the run directory.
    $ra = @(& $pyT.Ten @pdT -B (Join-Path $devDir 'packet_loop_parser_runner_test.py') 2>&1)
    if ($LASTEXITCODE -ne 0) { throw "ca fixture của runner (admission, grant, lifecycle native) rc=$LASTEXITCODE`n$($ra -join "`n")" }
    $canDen = if ($IsWindows) { 79 } else { 72 } # Every runner case must have been reached, once and under an ID of its own, not only none red: 16/20 refusals, 2 admission checks, the 2 checks that hold the fixture evidence itself to positive proof, the proven receiver of each handoff, the misdirected handoff refused natively, the precondition rule, the deadline bound, the stage custody records, 4 provisional-settlement and confirmation checks, the restart, 30 breach rows, 3 requalification checks, late settlement, late and stalled confirmation, grant, 8 native custody rounds and 3 native rights checks (Windows) and the lifecycle matrix as one, whose 23 cases are counted by name from their raw logs. This counts distinct IDs; it does not hold them against a fixed list of names.
    if (-not ($ra -match "^0 red \[\]; reached $canDen cases$") -or -not ($ra -match '^ok  native lifecycle matrix') -or @($ra -match '^ok  ' | Sort-Object -Unique).Count -ne $canDen -or (@([regex]::Matches(($ra -join "`n"), '"case": "([^"]+)"') | ForEach-Object { $_.Groups[1].Value } | Group-Object | ForEach-Object Count) -join '') -cne '1' * 23) { throw "ca fixture của runner không tới đủ $canDen ID riêng biệt, hoặc 23 ca lifecycle native thiếu hay lặp`n$($ra -join "`n")" }
    function Nhan-BackendParser { if ($row['unqualified']) { $row.unqualified } else { @{ region = $row['region'] ?? $vung.id } } } # Mock claim: refused with the row's reason, or a grant that names a region by object ID (the row's temporary directory, unless the row names another object).
    function Goi-RunnerParser { param($Request, $Ms)
        if ($Request.op -eq 'stage') { [void][IO.Directory]::CreateDirectory($Request.path); $made = Mo-ThuMucParser $Request.path; $made.handle.Dispose(); return @{ identity = $made.id } }
        if ($Request.op -eq 'seal') { $mock.sealed = $Request.ledger; if ($collision -eq 'seal-throws') { throw 'fixture: custodian did not answer' } # Fixture custodian: it seals the ledger the mock stager reported. Five controls: no typed answer, a zero tag, a Boolean tag, an unrelated well-formed digest, and a request that fails.
            return $(switch ($collision) { 'seal-untyped' { @{} } 'seal-zero' { @{ custody = 0; identity = $Request.identity; members = 0; inventory = $mock.sealed } } 'seal-boolean' { @{ custody = $true; identity = $Request.identity; members = 3; inventory = $mock.sealed } } 'seal-other' { @{ custody = 'sealed'; identity = $Request.identity; members = 3; inventory = 'd' * 64 } } default { @{ custody = 'sealed'; identity = $Request.identity; members = 3; inventory = $mock.sealed } } }) }
        if ($Request.op -eq 'release') { if ($collision -eq 'cleanup') { throw 'fixture: custodian refused' }; (Mo-ThuMucParser $r.stage $Request.identity).handle.Dispose() # It proves the issued object, then removes exactly that inventory and the root, never recursively: an unowned member would stay and make the root removal fail.
            foreach ($name in 'node_modules/p/x.js', 'node_modules/p', 'node_modules', '') { $path = Join-Path $r.stage $name; if ([IO.File]::Exists($path)) { [IO.File]::Delete($path) } elseif ([IO.Directory]::Exists($path)) { [IO.Directory]::Delete($path) } }; return @{ custody = 'gone'; inventory = $mock['sealed'] } }
        if ($Request.op -ne 'publish') { return @{} }
        $once = @($pdT) + @('-I', '-B', (Join-Path $devDir 'packet_loop_parser_runner.py'), 'qualify-fixture', $runDir, '--once', '--cutoff', ([double]$Request.cutoff).ToString('R', [cultureinfo]::InvariantCulture)) + @(if ($row['readback']) { '--tamper', $row.readback }) + @(if ($row['lifecycle']) { '--case', $row.lifecycle }) # The real lifecycle under the very cutoff this wrapper named, on the shared OS counter. Mocked observations: other ID, other digest, lost and late confirmation. `lifecycle` rows run a case of the native matrix, holds included, under that same cutoff.
        $seen = [Text.Encoding]::UTF8.GetString([Convert]::FromHexString($Request.data)) | & $pyT.Ten @once | ConvertFrom-Json -AsHashtable
        $mock.cutoff = $seen['cutoff'] -eq $Request.cutoff # One clock: the lifecycle decided under exactly the wrapper's C and fixed none of its own.
        $mock.lifecycle = "$($seen['outcome'])/$($seen['held'] -join ',')$(if ($seen['fault']) { " precondition lost in phase $($seen.fault)" })" # What the lifecycle concluded, and which holds its witness saw ended only by the forced stop. A case that lost its own precondition (seal, permit or hold) carries the phase here and can match no expected value.
        if ($seen['shown'] -and $LASTEXITCODE -eq 0) { $seen.shown } else { throw 'fixture: publication was not confirmed; the lifecycle revoked or refused it' }
    }
    function Chay-WorkerParser { param($Path, $Leaf, $CleanupMs, $Trace, $Region)
        $deadline = [Diagnostics.Stopwatch]::GetTimestamp() + 10 * [Diagnostics.Stopwatch]::Frequency
        $Trace.reason = 'completed'
        $Trace.cleanup_reason = $row['cleanup']
        $Trace.stopped = -not $Trace.cleanup_reason
        if ($Trace.cleanup_reason) { $Trace.worker_pid = 123; $Trace.worker_created_utc = '2000-01-01T00:00:00Z' }
        if ($row['preparation'] -and $row.preparation -ne 'completed') { $Trace.reason = $row.preparation; return }
        try { $location = ChuanBi-Parser $Path $Leaf $deadline $Region }
        catch [UnauthorizedAccessException] { $Trace.reason = 'receipt_location'; return }
        catch { $Trace.reason = 'receipt_location_error'; return }
        if ($kind -eq 'close_preparation') { $mock.ms = 1000 }
        return $location
    }
    function Dung-CayParser { param($Process, $Job, $CleanupMs, $Trace)
        if ($Process.State -eq 'natural_exit_race') { $Process.HasExited = $true }
        if (-not $Process.HasExited) {
            $Trace.stop_requested_tick = 1
            $Process.Mock.waits.Add((& $CleanupMs))
            $Process.HasExited = $Process.State -ne 'live'
        }
        $Trace.stopped = $Process.HasExited -and $Process.State -notin 'root_only','descendant','unknown_tree'
        if (-not $Trace.stopped) { $Trace.cleanup_reason = 'preparation_cleanup_unconfirmed' }
    }
    function BatDau-Parser { param($Start, $ConMs)
        $mock.launches.Add($phase)
        $state = if ($phase -eq $target) { $kind } else { 'completed' }
        if ($state -eq 'start_failed') { throw 'fixture start failure' }
        $mock.ms += 70
        $bound = if ($phase -ne 'child') { -not (Test-Path Env:PACKET_LOOP_MARKDOWN_STAGE) -and -not (Test-Path Env:PACKET_LOOP_MARKDOWN_STAGE_ID) } # Present-but-empty leaks too. Only the child dereferences its owner.
            else { $env:PACKET_LOOP_MARKDOWN_STAGE -ceq $r.stage -and $r['stage_seal'] -and $env:PACKET_LOOP_MARKDOWN_STAGE_ID -ceq "$($stageOwner.id)|$($r.stage)|$($r.stage_seal)" } # Object, path and the sealed custody record: the explicit binding both parser consumers pass on.
        if (-not $bound) { throw 'fixture env leaked or stage identity not issued' }
        if ($phase -eq 'stager') { [void][IO.Directory]::CreateDirectory("$($r.stage)/node_modules/p"); [IO.File]::WriteAllText("$($r.stage)/node_modules/p/x.js", 'staged') }
        if ($phase -eq 'setup' -and $collision -eq 'run-swap') {
            [IO.Directory]::Move($runDir, "$runDir-old")
            [void][IO.Directory]::CreateDirectory($runDir)
            [IO.File]::WriteAllText((Join-Path $runDir 'untouched'), 'prior')
        }
        if ($phase -eq 'child') {
            switch ($collision) {
                temp { [IO.File]::WriteAllText((Join-Path $runDir 'receipt.tmp'), 'prior') }
                file { [IO.File]::WriteAllText((Join-Path $runDir 'receipt.json'), 'prior') }
                directory { [void][IO.Directory]::CreateDirectory((Join-Path $runDir 'receipt.json')); [IO.File]::WriteAllText((Join-Path $runDir 'receipt.json/marker'), 'prior') }
                { $_ -like 'stage-*' } { # Windows: the wrapper's pin must refuse the rename. POSIX: the swap happens and cleanup must refuse it.
                    try { [IO.Directory]::Move($r.stage, "$runDir/stage-old") } catch { if (-not $IsWindows) { throw }; $mock.pinned = $true; break }
                    if ($collision -eq 'stage-swap') { [void][IO.Directory]::CreateDirectory($r.stage) }
                    elseif ($collision -eq 'stage-link') { New-Item -ItemType $linkType -Path $r.stage -Target $NhatKy | Out-Null } }
            }
        }
        $out = switch ($phase) {
            setup { ConvertTo-Json -Compress -InputObject @{ source = $PacketLoopArtifactDir } }
            stager { $held = Mo-ThuMucParser $r.stage; $held.handle.Dispose(); "Markdown stage verified: lock $('a' * 64), inventory $('b' * 64), identity $(if ($collision -eq 'stager-identity') { '00' } else { $held.id }), custody $('c' * 64)" }
            child { 'fixture selftest' }
        }
        if ($state -eq 'verification_failed' -and $collision -ne 'stager-identity' -and $collision -notlike 'seal-*') { $out = 'fixture invalid evidence or pin' }
        if ($state -eq 'output_unreadable') { [IO.File]::Delete($Start.RedirectStandardOutput) }
        else { [IO.File]::WriteAllText($Start.RedirectStandardOutput, $out) }
        [IO.File]::WriteAllText($Start.RedirectStandardError, '')
        $p = [pscustomobject]@{ HasExited = $state -notin 'execution_timeout','live','stopped_pipe','root_only','natural_exit_race'
            ExitCode = $cases[$state][2]; State = $state; Mock = $mock }
        $p | Add-Member ScriptMethod WaitForExit {
            param($ms)
            $this.Mock.waits.Add($ms); $this.Mock.ms += 100
            if ($this.State -match '^late_|execution_timeout|live|stopped_pipe|root_only|natural_exit_race') { $this.Mock.ms = 1001 }
            $this.HasExited
        }
        $p | Add-Member ScriptMethod Dispose {}
        $task = [pscustomobject]@{ Complete = $state -notmatch '^drain_|stopped_pipe'; Mock = $mock }
        $task | Add-Member ScriptMethod Wait { param($ms) $this.Mock.drains.Add($ms); $this.Complete }
        $marker = if ($phase -eq $target -and $row.ContainsKey('witness_rc')) {
            $path = Join-Path $runDir '.tree-fixture'
            [IO.File]::WriteAllText("$path.rc", [string]$row.witness_rc)
            $path
        }
        @{ Process = $p; Drain = $task; Job = $null; Owner = @{}; Streams = @(); Marker = $marker }
    }
    $Goc = Join-Path $TamCa 'repo'; $NhatKy = Join-Path $TamCa 'repo-sibling'; $alias = Join-Path $TamCa 'alias'
    New-Item -ItemType Directory -Path $Goc, $NhatKy | Out-Null
    $linkType = if ($IsWindows) { 'Junction' } else { 'SymbolicLink' }
    New-Item -ItemType $linkType -Path $alias -Target $Goc | Out-Null
    $vung = Mo-ThuMucParser $NhatKy # The object the mock grant names as the run region: the rows' ordinary temporary directory.
    $vung.handle.Dispose()
    $HanGiay = 1; $ChiTiet = $false; $PacketLoopArtifactDir = $NhatKy; $py = @{ Interpreter = 'fixture' }
    $pathComparison = if ($IsWindows) { [StringComparison]::OrdinalIgnoreCase } else { [StringComparison]::Ordinal }
    $cafe = Join-Path $TamCa 'café'; $softPath = Join-Path $TamCa ("re$([char]0xAD)o")
    if ((Trong-Checkout $NhatKy $Goc) -or (Trong-Checkout $Goc.ToUpperInvariant() $Goc) -ne $IsWindows -or
        (Trong-Checkout (Join-Path $softPath 'notes') (Join-Path $TamCa 'reo')) -or
        (Trong-Checkout (Join-Path ($cafe.Normalize([Text.NormalizationForm]::FormD)) 'notes') $cafe)) { throw 'so đường dẫn sai' }
    $phases = 'setup','stager','child'; $u = 'KHÔNG ĐO ĐƯỢC'; $red = 'ĐỎ'
    $cases = [ordered]@{
        deadline_before_start = @($u, 'deadline_before_start', $null)
        start_failed = @($u, 'start_failed', $null)
        exit_code_unavailable = @($u, 'exit_code_unavailable', $null)
        execution_timeout = @($u, 'execution_timeout', 7)
        nonzero_exit = @($red, 'nonzero_exit', 7)
        late_nonzero = @($red, 'deadline_expired', 7)
        natural_exit_race = @($red, 'deadline_expired', 7)
        late_zero = @($u, 'deadline_expired', 0)
        drain_zero = @($u, 'output_drain_incomplete', 0)
        drain_nonzero = @($red, 'output_drain_incomplete', 7)
        output_unreadable = @($u, 'output_unreadable', 0)
        verification_failed = @($red, 'verification_failed', 0)
    }
    $rows = @(foreach ($phase in $phases) {
        foreach ($name in $cases.Keys) { if ($phase -ne 'child' -or $name -ne 'verification_failed') { @{ phase = $phase; kind = $name } } }
    })
    foreach ($name in 'stopped_pipe','root_only') { $cases[$name] = $cases.execution_timeout }
    foreach ($name in 'descendant','unknown_tree') { $cases[$name] = @($u, 'tree_exit_unconfirmed', 0) }
    $cases.live = @($u, 'execution_timeout', $null); $cases.completed = @('ĐẠT', 'completed', 0)
    $cases.close_preparation = @($u, 'preparation_timeout', $null)
    $rows += @{ phase = 'setup'; kind = 'close_preparation' }, @{ phase = 'stager'; kind = 'live' }, @{ phase = 'stager'; kind = 'root_only' },
        @{ phase = 'child'; kind = 'deadline_before_start'; collision = 'cleanup' }, @{ phase = 'child'; kind = 'drain_zero'; collision = 'temp' }
    $rows += @{ phase = 'setup'; kind = 'completed'; collision = 'run-swap' }, @{ phase = 'stager'; kind = 'verification_failed'; collision = 'stager-identity' }, @{ phase = 'stager'; kind = 'verification_failed'; collision = 'seal-untyped' }, @{ phase = 'stager'; kind = 'verification_failed'; collision = 'seal-zero' }, @{ phase = 'child'; kind = 'completed'; unqualified = 'fixture: no grant' }
    $rows += foreach ($name in 'seal-boolean','seal-other','seal-throws') { @{ phase = 'stager'; kind = 'verification_failed'; collision = $name } } # A Boolean custody tag, a well-formed digest that is not the stager's ledger, and a seal request that fails: each keeps the stage and starts no child.
    $rows += foreach ($name in 'id','digest','lost','late') { @{ phase = 'child'; kind = 'completed'; readback = $name } } # Equal bytes on another ID, same ID with another digest, lost and late confirmation.
    $rows += foreach ($name in 'file','directory','stage-swap','stage-missing','stage-link','') { @{ phase = 'child'; kind = 'completed'; collision = $name } }
    $rows += foreach ($name in 'live','stopped_pipe','root_only','descendant','unknown_tree') { @{ phase = 'child'; kind = $name } }
    $rows += @{ phase = 'child'; kind = 'execution_timeout'; witness_rc = '' },
        @{ phase = 'child'; kind = 'execution_timeout'; witness_rc = '19' }
    $rows += foreach ($work in 'completed','receipt_location','receipt_location_error','preparation_timeout') {
        foreach ($cleanup in $null,'preparation_cleanup_failed','preparation_cleanup_unconfirmed') {
            @{ phase = 'child'; kind = 'completed'; preparation = $work; cleanup = $cleanup }
        }
    }
    $rows += @{ phase = 'setup'; kind = 'completed'; temp = $alias; reject = 'receipt_location' },
        @{ phase = 'setup'; kind = 'completed'; temp = $Goc; reject = 'receipt_location' },
        @{ phase = 'setup'; kind = 'completed'; temp = (Join-Path $TamCa 'absent'); reject = 'receipt_location_error' }
    $rows += @{ phase = 'setup'; kind = 'completed'; region = '00'; reject = 'receipt_location_error' } # A grant that names another object than the directory the worker would write in: nothing is made.
    $rows += @{ phase = 'child'; kind = 'completed'; lifecycle = 'self-release'; seen = 'published/' }, @{ phase = 'child'; kind = 'completed'; lifecycle = 'compound-in-window'; seen = 'recovered/publisher.ack' }, @{ phase = 'child'; kind = 'completed'; lifecycle = 'compound-800'; seen = 'unconfirmed/publisher.ack' } # Native holds through the wrapper's own cutoff: one that ends by itself and publishes; a withheld acknowledgment with further holds that still fit C-250 ms and is revoked; and one that does not fit and stays unconfirmed. Neither of the last two leaves a receipt.
    if ($IsWindows) { $rows += @{ phase = 'child'; kind = 'completed'; hold = 'release' }, @{ phase = 'child'; kind = 'completed'; collision = 'hold-revoked'; hold = 'revoke' } } # wp1685 r2: the seventh r19 hold, in the real Chay-PacketLoop at the custodian's release. Released by the observer, the stage goes and the run passes; ended without a release, nothing is asked of the custodian and the stage stays.
    $proven = [Collections.Generic.List[string]]::new() # Hold points an observer saw entered, still held 300 ms later, and ended only by its own release.
    $watch = { param($Pipe, $Mode, $Root, $Old) # The observer of one hold, in a runspace of its own while the wrapper's thread or worker is held: it serves the pipe the r19 protocol names and records what it sees on the OS counter. It never takes the wrapper's word for a hold.
        $seen = @{ mode = $Mode; held = $false }
        try {
            if (-not $Pipe.WaitForConnectionAsync().Wait(20000)) { return $seen } # The point was never reached.
            $id = [byte[]]::new(4)
            if (-not $Pipe.ReadAsync($id, 0, 4).Wait(5000)) { return $seen }
            $seen.pid = [BitConverter]::ToInt32($id, 0)
            $seen.entered = [Diagnostics.Stopwatch]::GetTimestamp()
            $next = $Pipe.ReadAsync([byte[]]::new(1), 0, 1) # Completes only when the holder ends the hold by itself or goes away.
            $quiet = -not $next.Wait(300)
            $alive = try { -not [Diagnostics.Process]::GetProcessById($seen.pid).HasExited } catch { $false }
            $seen.held = $quiet -and $Pipe.IsConnected -and $alive
            $seen.fresh = @([IO.Directory]::GetDirectories($Root) | Where-Object { [IO.Path]::GetFileName($_) -notin $Old } | ForEach-Object { "$([IO.Path]::GetFileName($_))/$([IO.File]::Exists("$_/stage/node_modules/p/x.js"))" }) -join ',' # What the run had made when the hold was confirmed: nothing, or its directory with the staged member still in place.
            $seen.confirmed = [Diagnostics.Stopwatch]::GetTimestamp()
            if ($Mode -eq 'release') {
                $seen.released = [Diagnostics.Stopwatch]::GetTimestamp() # Taken before the byte is written: nothing the release causes can precede it.
                $Pipe.WriteByte(1)
                $seen.left = try { $next.Wait(5000) -and $next.Result -eq 0 } catch { $true } # The holder closed its end after the release, without a self-expiry byte.
            }
        } finally { $Pipe.Dispose() } # `revoke`: closed without a release.
        $seen
    }
    function Mo-GiuFixture { param($Point, $Mode) # One served hold. The pipe exists before the wrapper can reach the point, and the wrapper finds it only through the variable the r19 protocol reads.
        $name = "wp1663-$([guid]::NewGuid().ToString('N'))-$Point"
        $pipe = [IO.Pipes.NamedPipeServerStream]::new($name, 'InOut', 1, 'Byte', 'Asynchronous')
        $shell = [powershell]::Create().AddScript($watch).AddArgument($pipe).AddArgument($Mode).AddArgument($NhatKy).AddArgument(@(Get-ChildItem -LiteralPath $NhatKy -Directory | ForEach-Object Name))
        $env:TL_PACKET_PARSER_HOLD = $name
        @{ shell = $shell; pending = $shell.BeginInvoke() }
    }
    function Dong-GiuFixture { param($Hold) # What the observer saw, asked once the wrapper's own call has returned.
        $env:TL_PACKET_PARSER_HOLD = $null
        try { $Hold.shell.EndInvoke($Hold.pending)[0] } finally { $Hold.shell.Dispose() }
    }
    $binding = 'PACKET_LOOP_MARKDOWN_STAGE', 'PACKET_LOOP_MARKDOWN_STAGE_ID'; $oldStage = @{} # The run starts with both scrubbed, as the script does.
    foreach ($name in $binding) { $oldStage[$name] = [Environment]::GetEnvironmentVariable($name); [Environment]::SetEnvironmentVariable($name, [NullString]::Value) }
    try {
        foreach ($row in $rows) {
            $target = $row.phase; $kind = $row.kind; $collision = $row['collision']
            $env:TEMP = $env:TMP = $env:TMPDIR = if ($row['temp']) { $row.temp } else { $NhatKy }
            $KetQua = [Collections.ArrayList]::new()
            $mock = @{ ms = 100; waits = [Collections.Generic.List[int]]::new(); drains = [Collections.Generic.List[int]]::new()
                launches = [Collections.Generic.List[string]]::new() }
            $clock = { if ($runDir -and $kind -eq 'deadline_before_start' -and $phase -eq $target -and $phase -notin $mock.launches) { 1000 } else { $mock.ms } }
            $old = @(Get-ChildItem -LiteralPath $NhatKy -Directory | ForEach-Object Name)
            $holdSeen = if ($row['hold']) { Mo-GiuFixture 'stage-cleanup' $row.hold }
            $console = (Chay-PacketLoop 'packet-loop selftest' @('fixture-selftest') -DocMs $clock -HanRun (Moc6 ((Doc-Gio) + 60)) 6>&1) -join "`n" # R3: the launcher's run deadline C − D, far enough that the wrapper's own 10 s cleanup ceiling still decides every row.
            if ($holdSeen) { $holdSeen = Dong-GiuFixture $holdSeen }
            $new =@(Get-ChildItem -LiteralPath $NhatKy -Directory | Where-Object Name -notin $old)
            $status, $reason, $rc = $cases[$kind]
            if ($row['witness_rc']) { $status = $red; $rc = [int]$row.witness_rc }
            $step = $KetQua[0]; $trace = $step.Preparation
            $count = [array]::IndexOf($phases, $target) + 1 - [int]($kind -eq 'deadline_before_start')
            $work = if ($row['reject']) { $row.reject } elseif ($row['preparation']) { $row.preparation } elseif ($row['unqualified']) { $null } else { 'completed' } # A refused claim starts no worker: no preparation is ever decided.
            $cleanup = $row['cleanup']; $preparationFailed = $work -ne 'completed' -or $cleanup -or $kind -eq 'close_preparation' -or $row['unqualified']
            $blocked = $collision -in 'temp','file','directory','run-swap' -or $row['readback'] -or ($row['seen'] -and $row.seen -notlike 'published/*')
            $kept = $target -ne 'setup' -and $kind -match 'stopped_pipe|root_only|live|descendant|unknown_tree|^drain_'; $pinned = $IsWindows -and $collision -like 'stage-*'
            $gateStatus, $gateReason = $status, $reason
            if ($preparationFailed) {
                $count = 0; $rc = $null
                $gateStatus = if ($work -like 'receipt_location*' -or $cleanup -eq 'preparation_cleanup_failed') { $red } else { $u }
                $gateReason = if ($cleanup -eq 'preparation_cleanup_failed' -or ($work -eq 'completed' -and $cleanup)) { $cleanup }
                    elseif ($row['unqualified']) { 'backend_unqualified' } elseif ($work -eq 'completed') { 'deadline_before_start' } else { $work }
            } elseif ($blocked -or ($collision -and -not $pinned)) { # An owned stage must disappear on both OSes. Only a swapped POSIX stage is refused.
                $gateStatus = $red; $gateReason = if ($blocked) { 'receipt_write_failed' } else { 'cleanup_failed' }
                if ($collision -eq 'run-swap') { $count = 1; $rc = $null }
            }
            $case = "$target/$kind/$collision$($row['readback'])$($row['unqualified'])$($row['region'])$($row['lifecycle'])$(if ($row['hold']) { "hold-$($row.hold)" })/$work/$cleanup"
            if ($row.ContainsKey('witness_rc')) { $case += "/witness='$($row.witness_rc)'" }
            $textRc = if ($gateStatus -eq $u -or $null -eq $rc) { '-' } else { $rc }
            if (($mock.launches -join ',') -ne (($phases | Select-Object -First $count) -join ',') -or
                $KetQua.Count -ne 1 -or $step.Rc -ne $rc -or $step.TrangThai -ne $gateStatus -or $step.Reason -ne $gateReason -or
                $console -notmatch "packet-loop selftest +rc=$textRc  $gateStatus — $gateReason" -or
                $trace.reason -ne $work -or $trace.cleanup_reason -ne $cleanup -or -not $console.Contains(($trace | ConvertTo-Json -Compress))) { throw "$case gate/console mismatch: $console" }
            $finals = @($new | Get-ChildItem -Force -Filter 'receipt.json')
            if ($mock['cutoff'] -eq $false -or ($row['seen'] -and $mock['lifecycle'] -cne $row.seen)) { throw "$case lifecycle did not decide under the wrapper's own cutoff, or concluded '$($mock['lifecycle'])'" }
            if ($row['region'] -and $new) { throw "$case made a run directory although the grant names another region object" }
            if ($preparationFailed -or $blocked) {
                if (($finals -and $collision -notin 'file','directory') -or $console -match 'biên nhận parser:' -or
                    ($collision -ne 'temp' -and ($new | Get-ChildItem -Force -Filter 'receipt.tmp'))) { throw "$case final or temporary receipt survived failure" }
                if ($row['unqualified'] -and ($trace.admission -cne $row.unqualified -or $new -or $null -ne $trace.reason)) { throw "$case acted before its claim was admitted: a directory or a worker decision exists" }
                if ($cleanup -and ($trace.stopped -ne $false -or -not $trace.worker_pid -or -not $trace.worker_created_utc -or
                    ($work -eq 'completed') -ne [bool]$trace.verified_directory -or $trace.leaf -notmatch '^packet-loop-[a-f0-9]{32}$')) { throw "$case lost recovery evidence" }
                if ($kind -eq 'close_preparation' -and ($trace.phase_gate -cne 'deadline_before_start' -or -not $trace.phase_gate_tick)) { throw "$case overwrote the preparation decision" }
                if ($row['reject'] -and (Get-ChildItem -LiteralPath $Goc -Force)) { throw "$case wrote inside checkout" }
                if ($collision -in 'file','directory','temp') { # A preclaimed artifact stays at its original name with its bytes. Nothing is moved aside.
                    $prior = @($new | Get-ChildItem -Force -Filter $(if ($collision -eq 'temp') { 'receipt.tmp' } else { 'receipt.json' }))
                    if ($prior.Count -ne 1 -or ($new | Get-ChildItem -Force -Filter 'receipt-conflict-*') -or
                        [IO.File]::ReadAllText($(if ($collision -eq 'directory') { Join-Path $prior[0].FullName 'marker' } else { $prior[0].FullName })) -cne 'prior') { throw "$case lost conflict data" }
                }
                if ($collision -eq 'run-swap' -and ($new.Count -ne 2 -or
                    [IO.File]::ReadAllText((Join-Path $trace.verified_directory 'untouched')) -cne 'prior')) { throw "$case touched a replaced invocation" }
            } else {
                if ($finals.Count -ne 1) { throw "$case expected one final receipt" }
                $receipt = Get-Content -Raw -LiteralPath $finals[0].FullName | ConvertFrom-Json -AsHashtable
                $phaseResult = $receipt[$target]
                $expectedCleanup = if ($collision -and -not $pinned) { 'failed' } elseif ($kept) { 'retained_in_use' } else { 'removed_or_absent' }
                if ($receipt.preparation.leaf -cne $finals[0].Directory.Name -or $receipt.disposition -ne $gateStatus -or ($new | Get-ChildItem -Force -Filter 'receipt.tmp') -or
                    ($receipt.preparation.phases_started -join ',') -cne (($mock.launches | Where-Object { $_ -ne $target -or $kind -ne 'start_failed' }) -join ',') -or
                    $receipt.reason -ne $gateReason -or $receipt.cleanup_status -ne $expectedCleanup -or $phaseResult.rc -ne $rc -or
                    ($kept -and -not (Test-Path -LiteralPath $receipt.stage)) -or ($receipt.cleanup -and (Test-Path -LiteralPath $receipt.stage)) -or
                    $phaseResult.disposition -ne $status -or $phaseResult.reason -ne $reason -or
                    $phaseResult.started -ne ($kind -notin 'deadline_before_start','start_failed') -or
                    $phaseResult.stop_requested -ne ($kind -in 'execution_timeout','live','stopped_pipe','root_only') -or
                    ($kind -in 'execution_timeout','stopped_pipe' -and ($phaseResult.drained -ne ($kind -eq 'execution_timeout') -or $mock.drains[-1] -le 0))) { throw "$case receipt mismatch" }
                if ($collision -like 'stage-*' -and ($pinned -ne [bool]$mock['pinned'] -or $pinned -eq (Test-Path -LiteralPath "$($trace.verified_directory)/stage-old") -or
                    ($collision -ne 'stage-missing' -and -not $pinned) -ne (Test-Path -LiteralPath $receipt.stage))) { throw "$case stage was not pinned, or cleanup touched a replacement" }
                if (($collision -eq 'stager-identity' -or $collision -like 'seal-*') -and (-not (Test-Path -LiteralPath "$($receipt.stage)/node_modules/p/x.js") -or 'child' -in $mock.launches)) { throw "$case removed a stage the stager did not prove or the custodian did not seal, or started the child on it" }
                if ($kind -eq 'completed' -and (($mock.waits -join ',') -ne '830,660,490' -or ($mock.drains -join ',') -ne '730,560,390')) { throw "$case millisecond budgets $($mock.waits) / $($mock.drains)" }
                if ($kind -match '^late_' -and $mock.drains[-1] -ne 0) { throw "$case waited past the work deadline" }
                if ($phaseResult.stop_requested -and ($mock.waits[-1] -le 0 -or $mock.waits[-1] -gt 10000)) { throw "$case cleanup budget" }
                if ($row['hold']) { # Held inside the cleanup cutoff that was already running: entered by this very process after the stage trace began, the staged member still in place while held, and the custodian's release only after the observer's.
                    $clean = $receipt['stage_cleanup']
                    $ended = $row.hold -eq 'release'
                    if (-not $holdSeen['held'] -or $holdSeen['pid'] -ne $PID -or $holdSeen['fresh'] -cne "$($receipt.preparation.leaf)/True" -or -not $clean -or $clean.start_tick -gt $holdSeen['entered'] -or $clean.elapsed_ms -lt 300 -or
                        $ended -ne ($clean['reason'] -ceq 'completed') -or $ended -ne [bool]$holdSeen['left'] -or $ended -eq (Test-Path -LiteralPath "$($receipt.stage)/node_modules/p/x.js")) { throw "$case hold at stage-cleanup was not observed held, or did not end as the observer ended it: $($holdSeen | ConvertTo-Json -Compress) $($clean | ConvertTo-Json -Compress)" }
                    if ($ended) { $proven.Add('stage-cleanup') }
                    Write-Host "  hold stage-cleanup/$($row.hold) pid=$($holdSeen['pid']) entered=$($holdSeen['entered']) confirmed=$($holdSeen['confirmed']) released=$($holdSeen['released']) elapsed_ms=$($clean.elapsed_ms) — real Chay-PacketLoop; grant, custodian and phase processes are fixture adapters"
                }
            }
            Write-Host "  $case phases=$count reason=$gateReason"
        }
    } finally {
        $env:TEMP = $env:TMP = $env:TMPDIR = $TamCa
        $env:TL_PACKET_PARSER_HOLD = $null
        foreach ($name in $binding) { if ($null -ne $oldStage[$name]) { [Environment]::SetEnvironmentVariable($name, $oldStage[$name]) } else { [Environment]::SetEnvironmentVariable($name, [NullString]::Value) } }
    }
    # R3: the caller's branch (former five rows here) is now t41–t83 below, on the real Chay-ChuoiParser with simulated runner commands.
    if (-not $IsWindows) { Write-Host '  hold points: KHÔNG ĐO ĐƯỢC trên OS này — bảy điểm giữ r19 của wrapper chỉ được lái trên Windows; ở đây không ca nào tính là đã đo chúng'; return }
    . ([scriptblock]::Create($defs.Extent.Text -join "`n")) # The real functions again. From here no adapter stands in for the worker, its start or its stop: the six remaining r19 holds are entered by the real Chay-WorkerParser, in its own runspace or in the worker process it starts.
    $holdUntil = { param($At) # The wrapper's own rule for stopping a worker: one cutoff fixed at the first decision, a 10 s ceiling, 3 s held back.
        if (-not $trace['cleanup_cutoff_tick']) { $trace.cleanup_cutoff_tick = ($At ?? [Diagnostics.Stopwatch]::GetTimestamp()) + 10 * [Diagnostics.Stopwatch]::Frequency }
        [int][math]::Max(0, [math]::Floor(($trace.cleanup_cutoff_tick - [Diagnostics.Stopwatch]::GetTimestamp()) * 1000 / [Diagnostics.Stopwatch]::Frequency) - 3000)
    }
    $env:TEMP = $env:TMP = $NhatKy # The worker makes the run directory in the object the grant names, as in the rows above.
    try {
        foreach ($hold in @('initialize', 'before-launch', 'launch', 'handshake', 'resolve', 'create' | ForEach-Object { @{ point = $_; mode = 'release' } }) + @{ point = 'launch'; mode = 'revoke' }, @{ point = 'create'; mode = 'revoke' }) { # Each point released by the observer; then one hold ended without a release in the supervising runspace and one in the worker itself.
            $trace = [ordered]@{ start_tick = [Diagnostics.Stopwatch]::GetTimestamp(); budget_ms = 20000; reason = $null; cleanup_reason = $null; stopped = $null }
            $leaf = 'packet-loop-' + [guid]::NewGuid().ToString('N')
            $holdSeen = Mo-GiuFixture $hold.point $hold.mode
            $location = Chay-WorkerParser $Goc $leaf $holdUntil $trace $vung.id
            $holdSeen = Dong-GiuFixture $holdSeen
            $made = [IO.Directory]::Exists((Join-Path $NhatKy $leaf))
            $want = if ($hold.point -in 'initialize', 'before-launch') { $PID } else { $trace['worker_pid'] } # Who entered: this process's supervising runspace while no worker exists yet, afterwards the worker the OS started.
            $fine = $holdSeen['held'] -and $holdSeen['pid'] -eq $want -and $holdSeen['fresh'] -ceq '' -and $trace.start_tick -le $holdSeen['entered'] -and $trace['stopped'] -eq $true # Held with nothing of the run made yet: every one of these points lies before the creating call.
            if ($hold.mode -eq 'release') { $fine = $fine -and $trace.reason -ceq 'completed' -and $location -and $location.leaf -ceq $leaf -and $made -and $holdSeen['left'] -and $holdSeen['released'] -le $trace.decision_tick }
            else { $fine = $fine -and $trace.reason -ceq 'receipt_location_error' -and "$($trace['error'])" -match 'fixture hold ended without release' -and -not $location -and -not $made }
            if ($location) { $location.owner.handle.Dispose() }
            if (-not $fine) { throw "hold $($hold.point)/$($hold.mode) was not observed held, or the worker did not end as the observer ended the hold: $($holdSeen | ConvertTo-Json -Compress) $($trace | ConvertTo-Json -Compress)" }
            if ($hold.mode -eq 'release') { $proven.Add($hold.point) }
            Write-Host "  hold $($hold.point)/$($hold.mode) pid=$($holdSeen['pid']) entered=$($holdSeen['entered']) confirmed=$($holdSeen['confirmed']) released=$($holdSeen['released']) decision=$($trace.decision_tick) reason=$($trace.reason) — real Chay-WorkerParser, worker process and stop"
        }
    } finally {
        $env:TL_PACKET_PARSER_HOLD = $null
        $env:TEMP = $env:TMP = $TamCa
    }
    if ((($proven | Sort-Object) -join ',') -cne 'before-launch,create,handshake,initialize,launch,resolve,stage-cleanup') { throw "không đủ bảy điểm giữ r19 được quan sát giữ rồi nhả: $($proven -join ',')" }
}

Ca 't39 bộ chọn: fixture thân ca giả, danh mục và logic chọn thật' {
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($PSCommandPath, [ref]$null, [ref]$null)
    $logic = $ast.EndBlock.Statements | Where-Object {
        $_.Extent.Text -match '(?s)^(?:\$CoChon =|\$YeuCau =|\$script:KetQua =|\$script:CaDaChay =|function Ca |Ca |if \(\$CoChon|\$script:KetQua \||\$dat =|Write-Host \("chay-cong-windows:|if \(\$dat |exit 0)'
    }
    $ids = @()
    $body = foreach ($stmt in $logic) {
        $txt = $stmt.Extent.Text
        if ($txt -match "^Ca '(t\d+) ") {
            $ids += $Matches[1]
            "Ca '$($Matches[1]) fixture' { 'EXEC $($Matches[1])' }"
        } else { $txt }
    }
    $selector = (@($ast.ParamBlock.Extent.Text) + $body) -join "`n"
    $decomposed = 'café'.Normalize([Text.NormalizationForm]::FormD)
    $ignorable = "t$([char]0xAD)9"
    $fixture = Join-Path $TamCa 'selector.ps1'
    foreach ($row in @(
        @{ args = "@{ChiCa=@('T9','t9','t11')}"; ran = 't9,t11'; miss = ''; rc = 0 },
        @{ args = "@{ChiCa=@('$decomposed','T11')}"; unicode = $true; ran = 't11'; miss = "[$decomposed]"; rc = 1 },
        @{ args = "@{ChiCa=@('CAFÉ','T11')}"; unicode = $true; ran = 'café,t11'; miss = ''; rc = 0 },
        @{ args = "@{ChiCa=@('t11','unknown')}"; ran = 't11'; miss = '[unknown]'; rc = 1 },
        @{ args = "@{ChiCa=@('$ignorable')}"; ran = ''; miss = "[$ignorable]"; rc = 1 },
        @{ args = "@{ChiCa=@('$ignorable','T11')}"; ran = 't11'; miss = "[$ignorable]"; rc = 1 },
        @{ args = "@{ChiCa=@('unknown')}"; ran = ''; miss = '[unknown]'; rc = 1 },
        @{ args = '@{ChiCa=@()}'; ran = ''; miss = '[]'; rc = 1 },
        @{ args = '@{ChiCa=$null}'; ran = ''; miss = '[]'; rc = 1 },
        @{ args = '@{ChiCa=@($null,"t9")}'; ran = 't9'; miss = '[]'; rc = 1 },
        @{ args = "@{ChiCa=@('t9','')}"; ran = 't9'; miss = '[]'; rc = 1 },
        @{ args = '@{}'; ran = ($ids -join ','); miss = ''; rc = 0 }
    )) {
        $code = if ($row['unicode']) { $selector.Replace("Ca 't9 fixture' { 'EXEC t9' }", "Ca 'café fixture' { 'EXEC café' }") } else { $selector }
        $command = '[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false); $a=' + $row.args + '; & {' + $code + '} @a; exit $LASTEXITCODE'
        Set-Content -LiteralPath $fixture -Value $command -Encoding utf8NoBOM
        $ra = Doc-Utf8 { & $PwshExe -NoProfile -File $fixture }
        $rc = $LASTEXITCODE
        $ran = @($ra | ForEach-Object { if ($_ -match '^DAT +(\w+) fixture$') { $Matches[1] } }) -join ','
        $executed = ($ra -cmatch '^EXEC ' -creplace '^EXEC ') -join ','
        $bad = @($ra -match '^DO\s+')
        if ($rc -ne $row.rc -or $ran -cne $row.ran -or $executed -cne $ran -or $bad.Count -ne [bool]$row.miss -or
            ($row.miss -and -not $bad[0].Contains($row.miss))) { throw "$($row.args): rc=$rc, ran=$ran, errors=$bad" }
    }
}

# ---- R3 mục 3, phía W (t41–t83). Hàm thật của bên gọi nạp từ AST của W, không chạy script. Mỗi ca cần sổ dùng một tệp hàng đợi JSONL, một mẫu script
# giả (6 lệnh) và một tiến trình RT (`--p5-queue`). Chỉ thay nguồn tick nguyên Doc-TickNguyen, lệnh runner Goi-LenhParser và việc nền Goi-NenParser;
# không còn Doc-Gio giả. Mọi ca đi qua CongBo-KetQuaCaller đúng một lần. Mọi ca giả lập; không ca nào native hay đọc sổ thật.
function Nap-ChuoiW { param([string[]]$Them = @())
    $can = @('Doc-TickNguyen', 'Doc-Gio', 'Moc6', 'Us6', 'Tinh-CutoffDon', 'Doc-DongParser', 'Bang-NguyenVan', 'Tim-DongParser', 'Kiem-SettlingParser', 'Kiem-BanGiaoParser', 'Chay-ChuoiParser', 'CongBo-KetQuaCaller') + $Them
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Script, [ref]$null, [ref]$null)
    $defs = @($ast.EndBlock.Statements | Where-Object { $_ -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $_.Name -in $can })
    $thieu = @($can | Where-Object { $_ -notin $defs.Name })
    if ($thieu.Count -gt 0) { throw "KHONG DO DUOC: W thiếu hàm của bên gọi R3 ($($thieu -join ','))" }
    [scriptblock]::Create(($defs | ForEach-Object { $_.Extent.Text }) -join "`n")
}
function Gui-HangDoiP5 { param($P5, [string]$Op, [hashtable]$Them = @{}, [switch]$QuaScript, [Collections.Generic.List[string]]$Loi = $null)
    $P5.seq++
    $msg = @{ seq = $P5.seq; op = $Op }
    foreach ($k in $Them.Keys) { $msg[$k] = $Them[$k] }
    $json = $msg | ConvertTo-Json -Compress -Depth 5
    if ($QuaScript) {
        $null = & $P5.pyTen @($P5.pyDau + @('-I', '-B', $P5.stub, $P5.queue, $json))
        if ($LASTEXITCODE -ne 0) { throw "p5 stub rc=$LASTEXITCODE ($Op)" }
    } else {
        [IO.File]::AppendAllText($P5.queue, "$json`n", [Text.UTF8Encoding]::new($false))
    }
    $task = $P5.proc.StandardOutput.ReadLineAsync()
    if (-not $task.Wait(15000)) { throw "p5-queue timeout ($Op)" }
    $line = $task.Result
    if (-not $line) { throw "p5-queue closed ($Op)" }
    $rep = $line | ConvertFrom-Json -AsHashtable
    if ($rep['error']) {
        if ($null -ne $Loi) { $Loi.Add("${Op}: $($rep.error)"); return $rep }
        throw "p5-queue lỗi ($Op): $($rep.error)"
    }
    $rep
}
function Mo-HangDoiP5 { param([hashtable]$Ca)
    $pyT = Tim-PyYaml
    $dir = Join-Path $TamCa ("p5-" + [guid]::NewGuid().ToString('N'))
    $null = New-Item -ItemType Directory -Path $dir
    $queue = Join-Path $dir 'queue.jsonl'
    $stub = Join-Path $dir 'p5_lenh.py'
    $stubCode = @'
import json, sys
qpath, raw = sys.argv[1], sys.argv[2]
req = json.loads(raw)
assert req["op"] in ("run", "confirm", "chot", "xac", "ket", "tam-dung"), req["op"]
with open(qpath, "ab") as f:
    f.write((json.dumps(req, ensure_ascii=False) + "\n").encode("utf-8"))
'@
    [IO.File]::WriteAllText($stub, $stubCode, [Text.UTF8Encoding]::new($false))
    $rtPath = Join-Path (Split-Path -Parent $Script) 'packet_loop_parser_runner_test.py'
    $si = [Diagnostics.ProcessStartInfo]::new($pyT.Ten)
    foreach ($a in @($pyT.Dau + @('-X', 'utf8', '-I', '-B', $rtPath, '--p5-queue', $queue))) { $si.ArgumentList.Add([string]$a) }
    $si.UseShellExecute = $false; $si.CreateNoWindow = $true
    $si.RedirectStandardOutput = $true; $si.RedirectStandardError = $true
    $si.StandardOutputEncoding = [Text.UTF8Encoding]::new($false)
    $proc = [Diagnostics.Process]::Start($si)
    $p5 = @{ dir = $dir; queue = $queue; stub = $stub; proc = $proc; pyTen = $pyT.Ten; pyDau = $pyT.Dau; seq = 0 }
    $H = if ($Ca['H']) { [double]$Ca.H } else { 60.0 }
    $null = Gui-HangDoiP5 $p5 'init' @{ C = 100.0; D = 5.0; H = $H }
    $p5
}
function Dong-HangDoiP5 { param($P5)
    try { $null = Gui-HangDoiP5 $P5 'close' } catch { }
    try { if (-not $P5.proc.WaitForExit(3000)) { $P5.proc.Kill($true) } } catch { }
    try { $P5.proc.Dispose() } catch { }
}
$script:ChuoiGia = {
    function Doc-TickNguyen { [long][bigint]::Divide([bigint](Us6 (Moc6 $sim.now)) * [bigint][Diagnostics.Stopwatch]::Frequency, [bigint]1000000) }
    function Noi { param($s) $sim.noi.Add([string]$s) }
    function Write-Host { param([Parameter(ValueFromPipeline)]$Object, $ForegroundColor) $sim.verdicts.Add([string]$Object) }
    function Goi-NenParser { param($Ten, $DoiSo) $sim.nen.Add("$Ten $($DoiSo -join ' ')"); $rep = Gui-HangDoiP5 $sim.p5 'tam-dung' @{ args = @($DoiSo); tam = $(if ($sim.ca['tam']) { $sim.ca.tam } else { 'ok' }) } -QuaScript -Loi $sim.p5_loi; $sim.tam_out = [string]$rep['tam']; "khoi-nen ($($rep['tam']))" }
    function Goi-LenhParser { param([string]$Ten, [string[]]$DoiSo, [double]$HanTuyetDoi)
        $sim.calls.Add($Ten); $sim.args[$Ten] = $DoiSo
        $plan = if ($sim.ca['that']) { $t = Gui-HangDoiP5 $sim.p5 'that' @{ args = $DoiSo; t = $sim.now; ca = $sim.ca.that }; @{ lines = @(if ($sim.ca['doi']) { foreach ($l in $t.lines) { $moi = & $sim.ca.doi $l.text; if ($null -ne $moi) { @{ t = $l.t; text = $moi } } } } else { $t.lines }); rc = $t.rc; exit = $t.t + 0.2; drain = $t.t + 0.3 } } else { Ke-HoachGia $Ten $DoiSo $sim.now $sim.ca }
        $waitTu = if ($plan.ContainsKey('wait_from')) { [double]$plan.wait_from } else { $sim.now }
        $sim.waits.Add([pscustomobject]@{ ten = $Ten; tu = $waitTu; han = $HanTuyetDoi })
        $o = [ordered]@{ ten = $Ten; doi_so = $DoiSo; tick_khoi = $sim.now; lines = [Collections.Generic.List[object]]::new(); rc = $null; exited = $false; xa = $false
            tick_thoat = $null; tick_xa = $null; loi = $null; loi_doc = $null; giet = $false; proc = $null }
        foreach ($l in $plan.lines) { if ($l.t -lt $HanTuyetDoi) { $o.lines.Add([pscustomobject]@{ luong = $(if ($l['luong']) { $l.luong } else { 'out' }); text = $l.text; tick = $l.t }) } } # Only what arrives before the caller's own deadline is ever seen.
        if ($plan.exit -lt $HanTuyetDoi) { $o.exited = $true; $o.tick_thoat = $plan.exit; $o.rc = $plan.rc }
        if ($o.exited -and $plan.drain -lt $HanTuyetDoi) { $o.xa = $true; $o.tick_xa = $plan.drain }
        $runVal = $null; $ir = [array]::IndexOf($DoiSo, '--run'); if ($ir -ge 0) { $runVal = $DoiSo[$ir + 1] }
        if (-not $sim.ca['that']) { $null = Gui-HangDoiP5 $sim.p5 $Ten @{ run = $runVal; effect = @($plan.effect) } -QuaScript -Loi $sim.p5_loi }
        if ($o.xa) { $sim.now = if ($plan.ContainsKey('now_after')) { $plan.now_after } else { $plan.drain } }
        else { $o.giet = $true; $o.proc = $plan['proc']; $sim.now = [math]::Max($sim.now, $HanTuyetDoi) }
        if ($Ten -ceq 'run') { $sim.sau_lenh_tick = [Diagnostics.Stopwatch]::GetTimestamp() }
        $o
    }
}
function Ke-HoachGia { param([string]$Ten, [string[]]$DoiSo, [double]$Now, [hashtable]$Ca)
    # Lịch mặc định của script giả (C = 100 s, D = 5 s, H = 60 s, n = 5), rồi phần ca ghi đè: `at` (mốc dòng tuyệt đối), `exit`, `drain`, `rc`, `effect`,
    # `now_after`, `text` (biến đổi dòng), `cham` (khởi chậm), `admission_at`, `wait_from`, `proc`.
    $v = { param($flag) $i = [array]::IndexOf($DoiSo, $flag); if ($i -ge 0) { $DoiSo[$i + 1] } }
    $C = & $v '--C'; $run = & $v '--run'; $H = if ($Ca['H']) { $Ca.H } else { '60.000000' }; $key = 'b' * 64; $appr = 'a' * 64; $n = 5
    $p = @{ exit = $Now + 0.6; drain = $Now + 0.7; rc = 0; lines = @() }
    switch ($Ten) {
        'run' { $p.lines = @(@{ t = $Now + 1; text = "  parser admission: run $run; C $C; D 5.000000; profile $key; approval $appr" },
                @{ t = $Now + 20; text = "  parser profile: settling — idle; C $C; D 5.000000; run $run; ban_giao khong; H $H; quyet_luc $(Moc6 ($Now + 19))" })
            $p.exit = $Now + 21; $p.drain = $Now + 21.5; $p.effect = @('inflight', 'settling') }
        'confirm' { $p.lines = @(@{ t = $Now + 0.5; text = "  parser confirm: available; run $run; C $C; H $H; seq $n; sha256 $('c' * 64); profile $key; approval $appr" }); $p.effect = @('available') }
        'chot' { $moc = & $v '--moc'; $sha = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.UTF8Encoding]::new($false).GetBytes($moc))).ToLowerInvariant()
            $p.lines = @(@{ t = $Now + 0.5; text = "  parser chot: ben; run $run; C $C; H $H; seq $($n + 1); sha256 $('d' * 64); id 0A0B0C; moc $sha" }); $p.effect = @('ben') }
        'xac' { $p.lines = @(@{ t = $Now + 0.5; text = "  parser xac: xong; run $run; C $C; H $H; seq $($n + 2); muc $($n + 1); xong $($n + 3); sau_dau $(Moc6 ($Now + 0.4))" }); $p.effect = @('xac', 'xong') }
        'ket' { $p.lines = @(@{ t = $Now + 0.5; text = "  parser ket: dat; run $run; C $C; H $H; seq $($n + 4); xong $($n + 3)" }); $p.effect = @('ket') }
    }
    $o = $Ca[$Ten]
    if ($o) {
        if ($o['cham']) { foreach ($l in $p.lines) { $l.t += $o.cham }; $p.exit += $o.cham; $p.drain += $o.cham }
        foreach ($name in 'exit', 'drain', 'rc', 'now_after', 'wait_from', 'proc') { if ($o.ContainsKey($name)) { $p[$name] = $o[$name] } }
        if ($o.ContainsKey('admission_at')) { $p.lines = @(@{ t = $o.admission_at; text = $p.lines[0].text }) }
        if ($o.ContainsKey('effect')) { $p.effect = $o.effect }
        if ($o.ContainsKey('at')) { $p.lines[-1].t = $o.at }
        if ($o['text']) { $p.lines[-1].text = & $o.text $p.lines[-1].text }
        if ($o.ContainsKey('none')) { $p.lines = @() }
        if ($o['xen']) { $xen = @{ t = $Now + @{ 'đầu' = 0.5; 'giữa' = 10; 'cuối' = 20.5 }[$o.xen.cho]; text = $o.xen.text } } else { $xen = $null } # Một dòng thừa trước admission, giữa hai dòng, hay sau settling.
        if ($o['giao']) { $them = @(& $o.giao $run | ForEach-Object { @{ t = $Now + 19.5; text = $_; luong = $o['giao_luong'] } }); $p.lines = @($p.lines[0]) + $(if ($o['giao_sau']) { @($p.lines[-1]) + @(foreach ($l in $them) { $l.t = $Now + 20; $l }) } else { $them + @($p.lines[-1]) }) }
        if ($xen) { $p.lines = @(@($p.lines) + $xen | Sort-Object -Stable { [double]$_.t }) }
    }
    $p
}
function Kiem-ChuoiGia { param([hashtable]$Ca)
    . (Nap-ChuoiW); . $script:ChuoiGia
    $start = if ($Ca.ContainsKey('start')) { [double]$Ca.start } else { 0.0 }
    $logDir = Join-Path $TamCa ("log-" + [guid]::NewGuid().ToString('N'))
    $null = New-Item -ItemType Directory -Path $logDir
    $p5 = Mo-HangDoiP5 $Ca
    try {
        $sim = @{ now = $start; calls = [Collections.Generic.List[string]]::new(); nen = [Collections.Generic.List[string]]::new(); args = @{}
            waits = [Collections.Generic.List[object]]::new(); verdicts = [Collections.Generic.List[string]]::new(); noi = [Collections.Generic.List[string]]::new()
            tam_out = ''; p5 = $p5; ca = $Ca; p5_loi = [Collections.Generic.List[string]]::new(); sau_lenh_tick = $null }
        $py = @{ Interpreter = 'fixture' }; $NhatKy = $logDir; $Goc = $TamCa; $ChiTiet = $false; $KetQua = [Collections.ArrayList]::new()
        $kq = Chay-ChuoiParser $(if ($Ca.ContainsKey('han')) { [double]$Ca.han } else { 100.0 }) $(if ($Ca['them']) { $Ca.them } else { @('-HanGiay', '100') })
        $null = CongBo-KetQuaCaller 'packet-loop selftest' $kq
        $st = Gui-HangDoiP5 $p5 'status'
        [pscustomobject]@{ kq = $kq; sim = $sim; last = [string]$st.last; admission = [string]$st.admission; that = $st; C = $start + $(if ($Ca.ContainsKey('han')) { [double]$Ca.han } else { 100.0 }); step = $KetQua }
    } finally {
        Dong-HangDoiP5 $p5
    }
}
function Doi-ChuoiGia { param($R, [string]$Ten, [string]$TrangThai, [string]$Goi, [bool]$Tam, [string]$Cuoi, [string]$Admission, [string]$LyDo)
    $k = $R.kq
    $loi = @(
        if ($k.trang_thai -cne $TrangThai) { "phán quyết $($k.trang_thai) — $($k.ly_do), cần $TrangThai" }
        if ($LyDo -and $k.ly_do -cne $LyDo) { "lý do $($k.ly_do), cần $LyDo" }
        if (($R.sim.calls -join ',') -cne $Goi) { "lời gọi $($R.sim.calls -join ','), cần $Goi" }
        if ([bool]$R.sim.nen.Count -ne $Tam -or $R.sim.nen.Count -gt 1) { "tam-dung nền: $($R.sim.nen -join ' | ')" }
        if ($R.sim.verdicts.Count -ne 1 -or $R.step.Count -ne 1) { "in phán quyết $($R.sim.verdicts.Count) lần, step $($R.step.Count)" }
        $( $rcMong = switch ($TrangThai) { 'ĐẠT' { 0 } 'ĐỎ' { 1 } 'KHÔNG ĐO ĐƯỢC' { 4 } default { -1 } }
           if ($R.step.Count -eq 1 -and $R.step[0].Rc -ne $rcMong) { "rc $($R.step[0].Rc), cần $rcMong" } )
        if ($R.last -cne $Cuoi) { "mục cuối $($R.last), cần $Cuoi" }
        if ($R.admission -cne $Admission) { "admission kế $($R.admission), cần $Admission" }
        if (@($R.sim.calls | Where-Object { $_ -eq 'ket' }).Count -gt 1) { 'ket gọi hơn một lần' }
        if ($R.sim.calls -contains 'ket' -and $R.sim.nen.Count) { 'tam-dung sau ket' }
        if ($R.sim.p5_loi.Count) { "lỗi hàng đợi: $($R.sim.p5_loi -join ' | ')" }
        foreach ($w in $R.sim.waits) { # No wait before `ket` runs past H (or past C before the settling line); the wait for `ket` stops at C.
            $limit = if ($w.ten -in 'run', 'ket') { $R.C } else { [double]$k.H }
            if ($w.han -gt $limit + 1e-9) { "lần chờ $($w.ten) tới $($w.han) quá $limit" }
            if ($w.ten -eq 'ket' -and [math]::Abs($w.han - $R.C) -gt 1e-9) { "lần chờ ket dừng ở $($w.han), không ở C" }
        }
    )
    if ($loi) { throw "$Ten — $($loi -join '; ')`n$($k.nhat_ky -join "`n")" }
    Write-Host "  $Ten $($k.trang_thai) — $($k.ly_do); gọi $($R.sim.calls -join ','); mục cuối $($R.last); admission $($R.admission)"
}
function Doc-BienNhanGia { param($R, [string]$Lenh, [string]$Co) $a = $R.sim.args[$Lenh]; $a[[array]::IndexOf($a, $Co) + 1] | ConvertFrom-Json -AsHashtable }

Ca 't41 chuoi W: moi buoc dung truoc H => ket, DAT, so khoe (G12)' {
    $r = Kiem-ChuoiGia @{}
    Doi-ChuoiGia $r 't41' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
    $bn = Doc-BienNhanGia $r 'xac' '--bien-nhan'; $bnc = Doc-BienNhanGia $r 'ket' '--bien-nhan-cuoi'
    $chotDong = ($r.kq.dong | Where-Object { $_ -match 'parser chot:' }).Trim(); $xacDong = ($r.kq.dong | Where-Object { $_ -match 'parser xac:' }).Trim()
    if ($bn.chot.dong -cne $chotDong -or $bn.chot.rc -ne 0 -or $bn.chot.xa -ne $true -or $bn.chot.con_ms -le 0 -or $bn.run_id -cne $r.kq.run -or $bn.C -cne $r.kq.C -or $bn.H -cne '60.000000') { throw "bien_nhan lệch: $($bn | ConvertTo-Json -Compress)" }
    if ($bnc.xac.dong -cne $xacDong -or $bnc.xac.rc -ne 0 -or $bnc.xac.xa -ne $true -or $bnc.xac.con_ms -le 0) { throw "bien_nhan_cuoi lệch: $($bnc | ConvertTo-Json -Compress)" }
    $moc = $r.sim.args['chot'][[array]::IndexOf($r.sim.args['chot'], '--moc') + 1] | ConvertFrom-Json -AsHashtable
    if ($moc.settling -cne ($r.kq.dong | Where-Object { $_ -match 'parser profile:' }).Trim() -or $moc.tick_doc -cne '20.000000') { throw "moc_truoc_chot lệch: $($moc | ConvertTo-Json -Compress)" }
}
Ca 't42 runner thoat sau C => DO luc C, khong confirm' {
    $r = Kiem-ChuoiGia @{ run = @{ exit = 101.0; drain = 101.5 } }
    Doi-ChuoiGia $r 't42' 'ĐỎ' 'run' $true 'suspended' 'chan'
    if ($r.sim.now -ne 100) { throw "t42 W ngừng chờ ở $($r.sim.now), không ở C" }
}
Ca 't43 xa cua run sau C => DO luc C' {
    $r = Kiem-ChuoiGia @{ run = @{ drain = 101.0 } }
    Doi-ChuoiGia $r 't43' 'ĐỎ' 'run' $true 'suspended' 'chan'
}
Ca 't44 confirm thoat sau H => DO luc H, khong chot' {
    $r = Kiem-ChuoiGia @{ confirm = @{ exit = 61.0; drain = 61.1 } }
    Doi-ChuoiGia $r 't44' 'ĐỎ' 'run,confirm' $true 'suspended' 'chan'
    if ($r.sim.now -ne 60) { throw "t44 W ngừng chờ ở $($r.sim.now), không ở H" }
}
Ca 't45 chot thoat sau H => DO, khong xac' {
    $r = Kiem-ChuoiGia @{ chot = @{ exit = 61.0; drain = 61.1 } }
    Doi-ChuoiGia $r 't45' 'ĐỎ' 'run,confirm,chot' $true 'suspended' 'chan'
}
Ca 't46 mot truong lech moi bien the => DO, khong ket' {
    $bien = [ordered]@{
        '1' = @(@{ confirm = @{ text = { param($t) $t -replace '; run \w+', ('; run ' + 'f' * 32) } } }, 'run,confirm')
        '2' = @(@{ confirm = @{ text = { param($t) $t -replace 'profile b+', ('profile ' + 'e' * 64) } } }, 'run,confirm')
        '3' = @(@{ confirm = @{ text = { param($t) $t -replace 'approval a+', ('approval ' + 'e' * 64) } } }, 'run,confirm')
        '4' = @(@{ confirm = @{ text = { param($t) $t -replace '; C 100\.000000', '; C 100.000001' } } }, 'run,confirm')
        '5' = @(@{ xac = @{ text = { param($t) $t -replace 'sau_dau \S+', 'sau_dau 60.000000' } } }, 'run,confirm,chot,xac')
        '6' = @(@{ run = @{ text = { param($t) $t -replace 'D 5\.000000', 'D 6.000000' } } }, 'run')
        '7' = @(@{ xac = @{ text = { param($t) $t -replace 'seq 7', 'seq 8' } } }, 'run,confirm,chot,xac')
        '8' = @(@{ xac = @{ text = { param($t) $t -replace 'muc 6', 'muc 5' } } }, 'run,confirm,chot,xac')
        '9' = @(@{ xac = @{ text = { param($t) $t -replace 'xong 8', 'xong 9' } } }, 'run,confirm,chot,xac')
        '10' = @(@{ xac = @{ drain = 61.0 } }, 'run,confirm,chot,xac')
        '11' = @(@{ run = @{ text = { param($t) $t -replace 'quyet_luc \S+', 'quyet_luc 25.000000' } } }, 'run')
    }
    foreach ($ten in $bien.Keys) {
        $r = Kiem-ChuoiGia $bien[$ten][0]
        Doi-ChuoiGia $r "t46($ten)" 'ĐỎ' $bien[$ten][1] $true 'suspended' 'chan'
    }
    # (12) Đối chứng mốc hoàn tất §3.1: cùng hai dòng hợp lệ, run rc 0 và xả trước H; chỉ đổi tick khi W kiểm xong hai dòng.
    $truoc = Kiem-ChuoiGia @{ run = @{ now_after = 59.999999 } }
    $confirmCho = @($truoc.sim.waits | Where-Object ten -eq 'confirm')
    if (($truoc.sim.calls -join ',') -notlike 'run,confirm*' -or $confirmCho.Count -ne 1 -or $confirmCho[0].han -ne 60 -or $truoc.kq.H -cne '60.000000') { throw "t46(12) H − 1 µs: W không nhận H/D hay không gọi confirm với hạn H: $($truoc.sim.calls -join ',')" }
    $dungH = Kiem-ChuoiGia @{ run = @{ now_after = 60.0 } }
    Doi-ChuoiGia $dungH 't46(12) đúng H' 'ĐỎ' 'run' $true 'suspended' 'chan' 'H_qua_truoc_chap_nhan'
    if ($dungH.kq.han -ne 100 -or $dungH.kq.H) { throw "t46(12) đúng H: W không giữ hạn C ($($dungH.kq.han))" }
}
Ca 't47 duong so la named pipe: W khong mo, 0 ket noi' {
    $srvCode = {
        param($PipeName, $State, $Cts)
        $srv = $null
        try {
            $srv = [IO.Pipes.NamedPipeServerStream]::new($PipeName, 'InOut', 4, 'Byte', 'Asynchronous')
            while (-not $Cts.IsCancellationRequested) {
                $t = $srv.WaitForConnectionAsync($Cts.Token)
                $t.GetAwaiter().GetResult()
                [Threading.Monitor]::Enter($State.SyncRoot)
                try { $State.accepted++ } finally { [Threading.Monitor]::Exit($State.SyncRoot) }
                $srv.Disconnect()
            }
        } catch {
            if (-not $Cts.IsCancellationRequested) { $State.err = "$($_.Exception.GetType().Name): $($_.Exception.Message)" }
        } finally { if ($srv) { $srv.Dispose() } }
    }
    $calName = "wp1850-cal-$([guid]::NewGuid().ToString('N'))"
    $calState = [hashtable]::Synchronized(@{ accepted = 0; err = '' })
    $calCts = [Threading.CancellationTokenSource]::new()
    $calPs = [powershell]::Create().AddScript($srvCode).AddArgument($calName).AddArgument($calState).AddArgument($calCts)
    $calAr = $calPs.BeginInvoke()
    try {
        $cli = [IO.Pipes.NamedPipeClientStream]::new('.', $calName, 'InOut')
        try { $cli.Connect(2000); $den = [DateTime]::UtcNow.AddSeconds(5); while ($calState.accepted -lt 1 -and -not $calState.err -and [DateTime]::UtcNow -lt $den) { Start-Sleep -Milliseconds 10 } } finally { $cli.Dispose() } # Đóng trước khi listener kịp nhận thì listener báo ống đang đóng, dù kết nối là thật.
        if ($calState.accepted -lt 1) { throw "t47 hiệu chuẩn listener thất bại: accepted=$($calState.accepted) err=$($calState.err)" }
    } finally { $calCts.Cancel(); $null = $calAr.AsyncWaitHandle.WaitOne(2000); $calPs.Dispose(); $calCts.Dispose() }
    $pipeName = "wp1850-$([guid]::NewGuid().ToString('N'))"
    $state = [hashtable]::Synchronized(@{ accepted = 0; err = '' })
    $cts = [Threading.CancellationTokenSource]::new()
    $ps = [powershell]::Create().AddScript($srvCode).AddArgument($pipeName).AddArgument($state).AddArgument($cts)
    $ar = $ps.BeginInvoke()
    try {
        Set-Variable -Name P5LedgerEndpoint -Value "\\.\pipe\$pipeName" -Option ReadOnly
        $r = Kiem-ChuoiGia @{}
        Doi-ChuoiGia $r 't47' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
        $bn = Doc-BienNhanGia $r 'xac' '--bien-nhan'; $bnc = Doc-BienNhanGia $r 'ket' '--bien-nhan-cuoi'
        if ($r.step[0].Rc -ne 0 -or $bn.chot.rc -ne 0 -or $bnc.xac.rc -ne 0) { throw 't47 biên nhận hoặc RC không đạt G12' }
        Start-Sleep -Milliseconds 200
        if ($state.accepted -ne 0) { throw "t47 W đã mở P5LedgerEndpoint: accepted=$($state.accepted)" }
        if ($state.err) { throw "t47 listener lỗi: $($state.err)" }
    } finally { $cts.Cancel(); $null = $ar.AsyncWaitHandle.WaitOne(2000); $ps.Dispose(); $cts.Dispose() }
}
Ca 't55 runner khoi cham 200 ms: --C dung 6 chu so, khong --D' {
    $r = Kiem-ChuoiGia @{ run = @{ cham = 0.2 } }
    Doi-ChuoiGia $r 't55' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
    $a = $r.sim.args['run']
    if ($a[0] -cne 'run' -or $a[1] -cne '--C' -or $a[2] -cne '100.000000' -or $a[3] -cne '--run' -or $a[4] -cnotmatch '^[0-9a-f]{32}$' -or $a -contains '--D') { throw "t55 argv runner: $($a -join ' ')" }
}
Ca 't56 con 300 ms toi C, run khong thoat => DO luc C, khong san 1 giay' {
    . (Nap-ChuoiW @('Chay-PacketLoop')); . $script:ChuoiGia
    $logDir = Join-Path $TamCa ("t56-" + [guid]::NewGuid().ToString('N'))
    $null = New-Item -ItemType Directory -Path $logDir
    $killLog = Join-Path $logDir 'packet-loop kill-check.log'
    $pyT = Tim-PyYaml
    $ci = [Diagnostics.ProcessStartInfo]::new($pyT.Ten)
    foreach ($a in @($pyT.Dau + @('-I', '-S', '-B', '-c', 'import time; time.sleep(60)'))) { $ci.ArgumentList.Add([string]$a) }
    $ci.UseShellExecute = $false; $ci.CreateNoWindow = $true
    $child = [Diagnostics.Process]::Start($ci)
    $childOwn = [Diagnostics.Process]::GetProcessById($child.Id)
    $ca56 = @{ start = 0.0; han = 100.0; run = @{ admission_at = 10.0; wait_from = 99.7; exit = [double]::PositiveInfinity; drain = [double]::PositiveInfinity; effect = @('inflight'); proc = $child } }
    $p5 = Mo-HangDoiP5 $ca56
    $events = [Collections.Generic.List[string]]::new()
    try {
        $sim = @{ now = 0.0; calls = [Collections.Generic.List[string]]::new(); nen = [Collections.Generic.List[string]]::new(); args = @{}
            waits = [Collections.Generic.List[object]]::new(); verdicts = [Collections.Generic.List[string]]::new(); noi = [Collections.Generic.List[string]]::new()
            tam_out = ''; p5 = $p5; ca = $ca56; p5_loi = [Collections.Generic.List[string]]::new(); sau_lenh_tick = $null; verdict_tre_ms = -1.0 }
        function Write-Host { param([Parameter(ValueFromPipeline)]$Object, $ForegroundColor)
            $nowTick = [Diagnostics.Stopwatch]::GetTimestamp()
            if ($null -ne $sim.sau_lenh_tick -and $sim.verdict_tre_ms -lt 0) { $sim.verdict_tre_ms = ($nowTick - $sim.sau_lenh_tick) * 1000.0 / [Diagnostics.Stopwatch]::Frequency }
            $kc = @(if (Test-Path -LiteralPath $killLog) { Get-Content -LiteralPath $killLog }).Count
            $events.Add("verdict|now=$($sim.now)|kc=$kc|td=$($sim.nen.Count)|childExited=$($childOwn.HasExited)")
            $sim.verdicts.Add([string]$Object)
        }
        function Goi-NenParser { param($Ten, $DoiSo)
            $kcLines = @(if (Test-Path -LiteralPath $killLog) { Get-Content -LiteralPath $killLog })
            $events.Add("tam-dung|kc=$($kcLines.Count)|childExited=$($childOwn.HasExited)|l1=$(if ($kcLines.Count) { $kcLines[0] } else { '' })")
            $sim.nen.Add("$Ten $($DoiSo -join ' ')")
            $rep = Gui-HangDoiP5 $sim.p5 'tam-dung' @{ args = @($DoiSo); tam = 'ok' } -QuaScript -Loi $sim.p5_loi
            "khoi-nen ($($rep['tam']))"
        }
        $ParserGrant = ''; $HanGiay = 100; $PacketLoopArtifactDir = $null; $ChiTiet = $false; $NhatKy = $logDir; $Goc = $TamCa; $KetQua = [Collections.ArrayList]::new()
        $py = @{ Interpreter = 'fixture' }
        Chay-PacketLoop 'packet-loop selftest' @('fixture-selftest')
        $kcAfter = @(if (Test-Path -LiteralPath $killLog) { Get-Content -LiteralPath $killLog })
        $st = Gui-HangDoiP5 $p5 'status'
        $iv = $events.FindIndex([Predicate[string]]{ param($e) $e.StartsWith('verdict|') })
        $it = $events.FindIndex([Predicate[string]]{ param($e) $e.StartsWith('tam-dung|') })
        $w = $sim.waits[0]
        if ($iv -lt 0 -or $it -le $iv -or $events[$iv] -cne 'verdict|now=100|kc=0|td=0|childExited=False') { throw "t56 thứ tự sai: $($events -join ' || ')" }
        if ($events[$it] -notmatch "^tam-dung\|kc=1\|childExited=False\|l1=tick 100\.000000 run=[0-9a-f]{32} pid=$($childOwn.Id) — đã yêu cầu dừng, chưa xác nhận$") { throw "t56 dòng đầu kill-check.log trước tam-dung sai: $($events[$it])" }
        if ($kcAfter.Count -ne 1 -or $childOwn.HasExited) { throw "t56 W đã chờ việc nền trước khi trả về: lines=$($kcAfter.Count), exited=$($childOwn.HasExited)" }
        if ($sim.verdict_tre_ms -lt 0 -or $sim.verdict_tre_ms -ge 500) { throw "t56 W chờ trước khi in phán quyết: tre_ms=$([math]::Round($sim.verdict_tre_ms, 1))" }
        if ($sim.p5_loi.Count) { throw "t56 lỗi hàng đợi: $($sim.p5_loi -join ' | ')" }
        if ($KetQua.Count -ne 1 -or $KetQua[0].Rc -ne 1 -or $KetQua[0].TrangThai -cne 'ĐỎ' -or $st.last -cne 'suspended' -or $st.admission -cne 'chan' -or [math]::Abs($w.han - 100) -gt 1e-9 -or ($w.han - $w.tu) -gt 0.300001) { throw "t56 trạng thái/chờ sai: rc=$($KetQua[0].Rc) last=$($st.last) adm=$($st.admission) tu=$($w.tu) han=$($w.han)" }
        $until = [DateTime]::UtcNow.AddSeconds(15)
        while ([DateTime]::UtcNow -lt $until -and @(Get-Content -LiteralPath $killLog).Count -lt 2) { Start-Sleep -Milliseconds 50 }
        $kcFinal = @(Get-Content -LiteralPath $killLog)
        if ($kcFinal.Count -lt 2 -or $kcFinal[1] -notmatch '— còn sống$') { throw "t56 dòng xác nhận nền thiếu/sai: $($kcFinal -join ' || ')" }
        # Vế kia của dòng xác nhận: tiến trình đã thoát thì phải ghi đã dừng.
        $ngan = [Diagnostics.Process]::Start([Diagnostics.ProcessStartInfo]::new($pyT.Ten, '--version')); $null = $ngan.WaitForExit(10000); $truoc = $kcFinal.Count
        $null = CongBo-KetQuaCaller 'packet-loop selftest' @{ run = 'a' * 32; C = '1.000000'; H = ''; trang_thai = 'ĐỎ'; ly_do = 'thu'; ket = $true; nen = @(); nhat_ky = [Collections.Generic.List[string]]::new(); dong = @(); chua_xa = @([pscustomobject]@{ proc = $ngan; pid = $ngan.Id; tick = '1.000000' }) }
        $until = [DateTime]::UtcNow.AddSeconds(15)
        while ([DateTime]::UtcNow -lt $until -and @(Get-Content -LiteralPath $killLog).Count -lt $truoc + 2) { Start-Sleep -Milliseconds 50 }
        if (@(Get-Content -LiteralPath $killLog)[-1] -notmatch '— đã dừng$') { throw "t56 tiến trình đã thoát mà không ghi đã dừng: $(@(Get-Content -LiteralPath $killLog)[-1])" }
        Microsoft.PowerShell.Utility\Write-Host ("  t56 verdict_tre_ms={0:F2}" -f $sim.verdict_tre_ms)
    } finally {
        Dong-HangDoiP5 $p5
        try { if (-not $childOwn.HasExited) { $childOwn.Kill($true) } } catch { }
        try { $childOwn.Dispose() } catch { }
        try { $child.Dispose() } catch { }
    }
    & {
        . (Nap-ChuoiW @('Goi-LenhParser'))
        $glDir = Join-Path $TamCa ("gl-" + [guid]::NewGuid().ToString('N'))
        $null = New-Item -ItemType Directory -Force -Path (Join-Path $glDir '.claude/dev')
        $pidFile = Join-Path $glDir 'chau.pid'
        $runnerGia = @'
import subprocess, sys, time
m = sys.argv[1]
if m == "ngu": time.sleep(30)
elif m == "ngu5": time.sleep(5)
elif m in ("tran-out", "tran-err"):
    s, b, t = (sys.stdout if m == "tran-out" else sys.stderr), ("x" * 64 + "\n") * 256, time.monotonic() + 8
    while time.monotonic() < t:
        try: s.write(b); s.flush()
        except OSError: break
elif m == "loi": print("dong1", flush=True); time.sleep(0.15)
elif m == "chau": open(sys.argv[2], "w").write(str(subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", "import time; time.sleep(30)"], close_fds=False).pid))
elif m == "cay": open(sys.argv[2], "w").write(str(subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", "import time; time.sleep(30)"], close_fds=False).pid)); time.sleep(30)
elif m == "err-truoc": subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", "import time; time.sleep(0.4); print('cuoi', flush=True)"], stderr=subprocess.DEVNULL)
elif m == "ok": print("o1\no2\no3", flush=True); print("e1", file=sys.stderr, flush=True)
'@
        [IO.File]::WriteAllText((Join-Path $glDir '.claude/dev/packet_loop_parser_runner.py'), $runnerGia, [Text.UTF8Encoding]::new($false))
        $pyExe = ([string](& $pyT.Ten @($pyT.Dau + @('-c', 'import sys; print(sys.executable)')))).Trim()
        if (-not $pyExe) { throw 't56 thiếu Python thật cho Goi-LenhParser' }
        $Goc = $glDir; $py = @{ Interpreter = $pyExe }; [bigint]$F = [Diagnostics.Stopwatch]::Frequency
        $procs = [Collections.Generic.List[object]]::new()
        $doHan = { param([string]$nh, [string[]]$ag, [string]$lg = '')
            $t0 = [Diagnostics.Stopwatch]::GetTimestamp(); $o = Goi-LenhParser $nh $ag (($t0 / [double]$F) + 0.6)
            if ($null -ne $o.proc) { $procs.Add($o.proc) }
            $dt = ([Diagnostics.Stopwatch]::GetTimestamp() - $t0) / [double]$F
            if ($dt -lt 0.45 -or $dt -ge 3.0) { throw "t56[$nh] thời gian lệch hạn: dt=$([math]::Round($dt, 3))s" }
            if (-not $o.giet -or $o.xa -or $null -eq $o.proc) { throw "t56[$nh] sai cờ: giet=$($o.giet) xa=$($o.xa) proc=$($null -ne $o.proc)" }
            if ($lg -and @($o.lines | Where-Object luong -eq $lg).Count -lt 1) { throw "t56[$nh] không đọc được dòng $lg trước hạn" }
            if ($nh -cne 'd' -and -not ($o.proc.WaitForExit(3000) -and $o.proc.HasExited)) { throw "t56[$nh] con chưa chết thật" }
            if ($nh -ceq 'd' -and -not $o.exited) { throw 't56[d] chưa thấy con thoát khi cháu giữ ống' }
            $dt
        }
        try {
            # Chạy trước mọi phép chờ thật: hạn đã qua 1,5 ms ở lượt đọc tick thứ hai: phần còn lại âm không được thành lần chờ vô hạn.
            $stH = @{ ticks = 0 }
            & {
                $hH = [double]([math]::Floor([Diagnostics.Stopwatch]::GetTimestamp() / [double]$F) + 10.0); $hTick = [bigint]::Divide([bigint](Us6 $hH) * $F, [bigint]1000000)
                function Doc-TickNguyen { $stH.ticks++; if ($stH.ticks -le 1) { [long]($hTick - $F) } else { [long]($hTick + [bigint]::Divide($F * [bigint]3, [bigint]2000)) } }
                $t0 = [Diagnostics.Stopwatch]::GetTimestamp(); $o = Goi-LenhParser 'h' @('ngu5') $hH
                if ($null -ne $o.proc) { $procs.Add($o.proc) }
                $dt = ([Diagnostics.Stopwatch]::GetTimestamp() - $t0) / [double]$F
                if ($dt -ge 3.0 -or $o.xa -or -not $o.giet) { throw "t56[h] hạn âm: dt=$([math]::Round($dt, 3))s xa=$($o.xa) giet=$($o.giet)" }
            }
            $dtA = & $doHan 'a' @('ngu'); $dtBo = & $doHan 'b-stdout' @('tran-out') 'out'; $dtBe = & $doHan 'b-stderr' @('tran-err') 'err'
            $stC = @{ ticks = 0; daDong = $false }
            $dtC = & {
                function Doc-TickNguyen {
                    $stC.ticks++
                    if (-not $stC.daDong -and (Get-Variable -Name line -ValueOnly -ErrorAction SilentlyContinue) -ceq 'dong1') {
                        $stC.daDong = $true; (Get-Variable -Name readers -ValueOnly)[0].Close()
                    }
                    [long][Diagnostics.Stopwatch]::GetTimestamp()
                }
                $t0 = [Diagnostics.Stopwatch]::GetTimestamp(); $o = Goi-LenhParser 'c' @('loi') (($t0 / [double]$F) + 5.0)
                if ($null -ne $o.proc) { $procs.Add($o.proc) }
                $dt = ([Diagnostics.Stopwatch]::GetTimestamp() - $t0) / [double]$F
                if (-not $stC.daDong -or -not $o.loi_doc -or $o.xa) { throw "t56[c] sai lỗi đọc: dong=$($stC.daDong) loi='$($o.loi_doc)' xa=$($o.xa)" }
                if ($dt -ge 3.0 -or $stC.ticks -ge 200) { throw "t56[c] quay bận/treo: dt=$([math]::Round($dt, 3))s ticks=$($stC.ticks)" }
                $dt
            }
            $dtD = & $doHan 'd' @('chau', $pidFile)
            if (-not $procs[-1].WaitForExit(2000) -or -not $procs[-1].HasExited -or -not (Test-Path -LiteralPath $pidFile)) { throw 't56[d] con chưa thoát hoặc thiếu PID cháu' }
            $stE = @{ ticks = 0 }
            $dtE = & {
                $hE = [double]([math]::Floor([Diagnostics.Stopwatch]::GetTimestamp() / [double]$F) + 10.0)
                $hTick = [bigint]::Divide([bigint](Us6 $hE) * $F, [bigint]1000000)
                $truoc = [long]($hTick - [bigint]::Divide($F, [bigint]2000))
                function Doc-TickNguyen { $stE.ticks++; if ($stE.ticks -le 3) { $truoc } else { [long]($hTick + $F) } }
                $t0 = [Diagnostics.Stopwatch]::GetTimestamp(); $o = Goi-LenhParser 'e' @('ngu') $hE
                if ($null -ne $o.proc) { $procs.Add($o.proc) }
                $dt = ([Diagnostics.Stopwatch]::GetTimestamp() - $t0) / [double]$F
                if ($stE.ticks -ne 2 -or $dt -ge 3.0 -or $o.xa -or -not $o.giet -or $null -eq $o.proc) { throw "t56[e] sai lượt cuối <1ms: ticks=$($stE.ticks) dt=$([math]::Round($dt, 3))s xa=$($o.xa) giet=$($o.giet)" }
                if (-not ($o.proc.WaitForExit(3000) -and $o.proc.HasExited)) { throw 't56[e] con chưa chết thật' }
                $dt
            }
            # Cả cây phải chết khi con còn sống lúc giết: cháu là bằng chứng, không phải con.
            $cayFile = Join-Path $glDir 'cay.pid'
            $null = & $doHan 'g' @('cay', $cayFile)
            $chauId = [int](Get-Content -LiteralPath $cayFile -Raw).Trim()
            $hetHan = [DateTime]::UtcNow.AddSeconds(3); $chauSong = { try { $q = [Diagnostics.Process]::GetProcessById($chauId); try { -not $q.HasExited } finally { $q.Dispose() } } catch { $false } }
            while ([DateTime]::UtcNow -lt $hetHan -and (& $chauSong)) { Start-Sleep -Milliseconds 20 }
            if (& $chauSong) { try { Stop-Process -Id $chauId -Force } catch { }; throw "t56[g] cháu $chauId còn sống sau khi giết cây" }
            # Con đã thoát và stderr đã đóng, cháu còn giữ stdout và in dòng cuối sau 0,4 s: chưa xả xong khi mới một luồng đóng.
            $oI = Goi-LenhParser 'i' @('err-truoc') (([Diagnostics.Stopwatch]::GetTimestamp() / [double]$F) + 5.0)
            if ($null -ne $oI.proc) { $procs.Add($oI.proc) }
            if (-not $oI.xa -or $oI.giet -or (@($oI.lines | Where-Object luong -eq 'out' | ForEach-Object text) -join ',') -cne 'cuoi') { throw "t56[i] mất dòng stdout cuối: xa=$($oI.xa) giet=$($oI.giet) dòng=$($oI.lines.Count)" }
            $t0 = [Diagnostics.Stopwatch]::GetTimestamp(); $hF = ($t0 / [double]$F) + 5.0
            $oF = Goi-LenhParser 'f' @('ok') $hF; $dtF = ([Diagnostics.Stopwatch]::GetTimestamp() - $t0) / [double]$F
            if ($null -ne $oF.proc) { $procs.Add($oF.proc) }
            $outs = (@($oF.lines | Where-Object luong -eq 'out' | ForEach-Object text) -join ',')
            $errs = (@($oF.lines | Where-Object luong -eq 'err' | ForEach-Object text) -join ',')
            if (-not $oF.exited -or $oF.rc -ne 0 -or -not $oF.xa -or $oF.giet -or $null -ne $oF.proc -or $oF.loi_doc -or $oF.loi -or $outs -cne 'o1,o2,o3' -or $errs -cne 'e1') { throw "t56[f] sai: rc=$($oF.rc) xa=$($oF.xa) giet=$($oF.giet) out='$outs' err='$errs' loi='$($oF.loi_doc)$($oF.loi)'" }
            if (@($oF.lines | Where-Object { $null -eq $_.tick -or $_.tick -ge $hF }).Count -gt 0) { throw 't56[f] thiếu tick hoặc tick sau hạn' }
            Microsoft.PowerShell.Utility\Write-Host ("  t56 gl: a={0:F3}s b-out={1:F3}s b-err={2:F3}s c={3:F3}s({4}t) d={5:F3}s e={6:F3}s({7}t) f={8:F3}s" -f $dtA, $dtBo, $dtBe, $dtC, $stC.ticks, $dtD, $dtE, $stE.ticks, $dtF)
        } finally {
            foreach ($pr in $procs) { try { if (-not $pr.HasExited) { $pr.Kill($true) } } catch { }; try { $pr.Dispose() } catch { } }
            $gpid = 0
            if ((Test-Path -LiteralPath $pidFile) -and [int]::TryParse((Get-Content -LiteralPath $pidFile -Raw).Trim(), [ref]$gpid) -and $gpid -gt 0) {
                try { $gp = [Diagnostics.Process]::GetProcessById($gpid); try { if (-not $gp.HasExited) { $gp.Kill($true) } } finally { $gp.Dispose() } } catch { }
            }
            Remove-Item -LiteralPath $glDir -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
}
Ca 't57 xac ghi xac va xong roi thoat khac 0; tam-dung dat (G7)' {
    $r = Kiem-ChuoiGia @{ xac = @{ rc = 1 } }
    Doi-ChuoiGia $r 't57' 'ĐỎ' 'run,confirm,chot,xac' $true 'suspended' 'chan'
}
Ca 't58 confirm ghi available, thoat sau H; tam-dung loi (G9)' {
    $a = Kiem-ChuoiGia @{ confirm = @{ exit = 61.0 }; tam = 'loi-truoc' }
    Doi-ChuoiGia $a 't58(a)' 'ĐỎ' 'run,confirm' $true 'available' 'chan'
    $b = Kiem-ChuoiGia @{ confirm = @{ exit = 61.0 }; tam = 'loi-sau' }
    Doi-ChuoiGia $b 't58(b)' 'ĐỎ' 'run,confirm' $true 'suspended(rach)' 'chan'
}
# Một bàn giao đúng (Y2) cho `run`: dòng `ban-giao` và trường `ban_giao` của settling nói về cùng một đối tượng. `$Trong`: run nằm trong byte; mỗi ca đổi đúng một thứ.
function Tao-BanGiao { param([string]$Run, [string]$Trong, [int]$Rong = 24) # `$Trong`: phần run trong byte, `{0}` là run đúng; mở đầu bằng `=` thì là trọn văn bản, mỗi ký tự U+00FF thành byte FF.
    $phan = if ($Trong) { $Trong.Replace('{0}', $Run) } else { '"run_id": "' + $Run + '"' }
    $chu = if ($phan.StartsWith('=')) { $phan.Substring(1) } else { '{"cleanup": true, ' + $phan + "}`n" }
    $byte = [byte[]]@(foreach ($manh in ($chu -split "(\u00FF)")) { if ($manh -ceq [string][char]0xFF) { 0xFF } else { [Text.Encoding]::UTF8.GetBytes($manh) } })
    $sha = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($byte)).ToLowerInvariant(); $id = '0A' * $Rong; $cha = '0C' * $Rong # 24 byte trên Windows, 16 trên POSIX.
    @{ khai = "${id}:${cha}:$($byte.Length):$sha"; dong = "  parser ban-giao: published; run $Run; id $id; parent $cha; bytes $($byte.Length); sha256 $sha; hex $([Convert]::ToHexString($byte).ToLowerInvariant())" }
}
function Ca-BanGiao { param([scriptblock]$Dong = { param($t) $t }, [scriptblock]$Khai = { param($t) $t }, [scriptblock]$Settling = { param($t) $t }, [string]$Outcome = 'published', [string]$Trong, [int]$Rong = 24, [switch]$Khong)
    $tao = ${function:Tao-BanGiao}
    $ra = @{ text = { param($t) $null = $t -cmatch '; run (\w+);'; $k = & $Khai (& $tao $Matches[1] $Trong $Rong).khai; & $Settling ($t -replace 'settling — idle', "settling — $Outcome" -replace 'ban_giao khong', "ban_giao $k") }.GetNewClosure() }
    if (-not $Khong) { $ra.giao = { param($run) & $Dong (& $tao $run $Trong $Rong).dong }.GetNewClosure() }
    @{ run = $ra }
}
function Doi-BanGiaoDo { param([string]$Ten, [hashtable]$Ca, [string]$LyDo) Doi-ChuoiGia (Kiem-ChuoiGia $Ca) $Ten 'ĐỎ' 'run' $true 'suspended' 'chan' $LyDo }
Ca 't61 ban giao thieu hay sai byte => DO truoc confirm' {
    Doi-ChuoiGia (Kiem-ChuoiGia (Ca-BanGiao)) 't61 đối chứng' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
    Doi-BanGiaoDo 't61(cụt)' (Ca-BanGiao -Dong { param($t) $t -replace '0a$', '' }) 'ban_giao_bytes'
    Doi-BanGiaoDo 't61(cùng độ dài)' (Ca-BanGiao -Dong { param($t) $t -replace '0a$', '20' }) 'ban_giao_sha256'
    Doi-BanGiaoDo 't61(số byte)' (Ca-BanGiao -Khai { param($k) $k -replace ':\d+:', ':19:' }) 'ban_giao_bytes'
    Doi-BanGiaoDo 't61(số byte dòng giao)' (Ca-BanGiao -Dong { param($t) $t -replace 'bytes \d+', 'bytes 19' }) 'ban_giao_bytes'
    $so = { param($t) $t -replace 'bytes \d+', 'bytes 19' }; $soK = { param($k) $k -replace ':\d+:', ':19:' }; $sha = { param($t) $t -replace 'sha256 \w+', "sha256 $('e' * 64)" }; $shaK = { param($k) $k -replace '\w{64}$', ('e' * 64) }
    Doi-BanGiaoDo 't61(số byte sai như nhau ở hai dòng)' (Ca-BanGiao -Dong $so -Khai $soK) 'ban_giao_bytes'
    Doi-BanGiaoDo 't61(sha sai như nhau ở hai dòng)' (Ca-BanGiao -Dong $sha -Khai $shaK) 'ban_giao_sha256'
    $loi = Ca-BanGiao; $loi.run.giao_luong = 'err'
    Doi-BanGiaoDo 't61(giao trên stderr)' $loi 'ban_giao_thieu'
    Doi-BanGiaoDo 't61(sha settling)' (Ca-BanGiao -Khai { param($k) $k -replace '\w{64}$', ('e' * 64) }) 'ban_giao_sha256'
    Doi-BanGiaoDo 't61(sha dòng giao)' (Ca-BanGiao -Dong { param($t) $t -replace 'sha256 \w+', "sha256 $('e' * 64)" }) 'ban_giao_sha256'
    Doi-BanGiaoDo 't61(không giao)' (Ca-BanGiao -Khong) 'ban_giao_thieu'
    Doi-BanGiaoDo 't61(giao hai lần)' (Ca-BanGiao -Dong { param($t) $t; $t }) 'ban_giao_thieu'
}
Ca 't62 ban giao sai dinh danh doi tuong hay cha => DO truoc confirm' {
    foreach ($rong in 16, 24) { Doi-ChuoiGia (Kiem-ChuoiGia (Ca-BanGiao -Rong $rong)) "t62 đối chứng định danh $rong byte" 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket' }
    Doi-BanGiaoDo 't62(id)' (Ca-BanGiao -Dong { param($t) $t -replace '; id \w+', "; id $('0B' * 24)" }) 'ban_giao_id'
    Doi-BanGiaoDo 't62(cha)' (Ca-BanGiao -Dong { param($t) $t -replace '; parent \w+', "; parent $('0B' * 24)" }) 'ban_giao_parent'
}
Ca 't63 ban giao cua run khac => DO truoc confirm' {
    Doi-BanGiaoDo 't63(dòng)' (Ca-BanGiao -Dong { param($t) $t -replace '; run \w+', "; run $('f' * 32)" }) 'ban_giao_run'
    $sai = 'f' * 32
    $ca = [ordered]@{ 'khác' = "`"run_id`": `"$sai`""; 'lặp' = "`"run_id`": `"$sai`", " + '"run_id": "{0}"'; 'lặp qua ký tự thoát' = "`"run\u005fid`": `"$sai`", " + '"run_id": "{0}"'; 'lặp ngược' = '"run_id": "{0}", ' + "`"run\u005fid`": `"$sai`""
        'vắng' = '"run": "{0}"'; 'lồng' = '"a": {"run_id": "{0}"}'; 'NaN' = '"a": NaN, "run_id": "{0}"'; 'không phải chuỗi' = '"run_id": 1'; 'khác hoa thường' = '"RUN_ID": "{0}"'; 'Infinity' = '"a": Infinity, "run_id": "{0}"'; 'UTF-8 hỏng' = '"a": "' + [char]0xFF + '", "run_id": "{0}"'
        'có BOM' = '=' + [char]0xFEFF + '{"run_id": "{0}"}'; 'gốc là mảng' = '=["{0}"]'; 'ký tự ẩn' = '"run_id": "{0}' + [char]0x200B + '"' }
    foreach ($ten in $ca.Keys) { Doi-BanGiaoDo "t63(run $ten trong byte)" (Ca-BanGiao -Trong $ca[$ten]) 'ban_giao_run_trong' }
    Doi-ChuoiGia (Kiem-ChuoiGia (Ca-BanGiao -Trong '"run\u005fid": "{0}"')) 't63 viết bằng ký tự thoát' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
}
Ca 't68 recovered va idle: khong doi ban giao, co ban giao thi DO' {
    foreach ($loai in 'recovered', 'idle') {
        Doi-ChuoiGia (Kiem-ChuoiGia (Ca-BanGiao -Outcome $loai -Khai { 'khong' } -Khong)) "t68 $loai" 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
        Doi-BanGiaoDo "t68 $loai thừa dòng" (Ca-BanGiao -Outcome $loai -Khai { 'khong' }) 'ban_giao_thua'
        Doi-BanGiaoDo "t68 $loai thừa dòng thụt lạ" (Ca-BanGiao -Outcome $loai -Khai { 'khong' } -Dong { param($t) "`t$($t.Trim())" }) 'ban_giao_thua'
        Doi-BanGiaoDo "t68 $loai thừa dòng có ký tự ẩn đứng trước" (Ca-BanGiao -Outcome $loai -Khai { 'khong' } -Dong { param($t) "$([char]0x200B)$($t.Trim())" }) 'ban_giao_thua'
        Doi-BanGiaoDo "t68 $loai thừa trường" (Ca-BanGiao -Outcome $loai -Khong) 'ban_giao_thua'
    }
    Doi-BanGiaoDo 't68 outcome lạ' (Ca-BanGiao -Outcome 'partial' -Khai { 'khong' } -Khong) 'settling_lech'
}
Ca 't69 published ma dong settling hay dong giao sai dang => DO truoc confirm' {
    Doi-BanGiaoDo 't69(sha rỗng)' (Ca-BanGiao -Khai { param($k) $k -replace '\w{64}$', '' }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(id cụt)' (Ca-BanGiao -Khai { param($k) $k -replace '^0A', '' } -Dong { param($t) $t -replace '; id 0A', '; id ' }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(định danh chữ thường ở cả hai dòng)' (Ca-BanGiao -Khai { param($k) $k -creplace '0A', '0a' } -Dong { param($t) $t -creplace '; id \w+', "; id $('0a' * 24)" }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(trường thừa đuôi)' (Ca-BanGiao -Khai { param($k) "${k}:0" }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(trường thừa đầu)' (Ca-BanGiao -Khai { param($k) "0:$k" }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(hex hoa)' (Ca-BanGiao -Dong { param($t) $i = $t.IndexOf('; hex ') + 6; $t.Substring(0, $i) + $t.Substring($i).ToUpperInvariant() }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(khong)' (Ca-BanGiao -Khai { 'khong' }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(mất trường)' (Ca-BanGiao -Settling { param($t) $t -replace '; ban_giao \S+', '' }) 'settling_lech'
    Doi-BanGiaoDo 't69(dòng giao thiếu id)' (Ca-BanGiao -Dong { param($t) $t -replace '; id \w+', '' }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(token thừa)' (Ca-BanGiao -Dong { param($t) $t -replace 'published;', 'published — idle;' }) 'ban_giao_dang'
    $an = [string][char]0x200B
    foreach ($truong in 'run', 'id', 'parent', 'bytes', 'sha256', 'hex') { $thay = { param($t) $t -creplace "; $truong (\w)", "; $truong `$1$an" }.GetNewClosure(); Doi-BanGiaoDo "t69(ký tự ẩn trong $truong)" (Ca-BanGiao -Dong $thay) 'ban_giao_dang' }
    Doi-BanGiaoDo 't69(ký tự ẩn trong trường settling)' (Ca-BanGiao -Khai { param($k) $k -creplace '^0A', "0A$([char]0x200B)" }) 'ban_giao_dang'
    Doi-BanGiaoDo 't69(ký tự ẩn trong khong)' (Ca-BanGiao -Outcome 'idle' -Khai { "khong$([char]0x200B)" } -Khong) 'ban_giao_thua'
    $sau = Ca-BanGiao; $sau.run.giao_sau = $true
    Doi-BanGiaoDo 't69(giao sau settling)' $sau 'ban_giao_dang'
}
Ca 't86 hai dong duoc so nguyen van: ky tu la o truong nao, dau hay cuoi dong nao cung DO truoc confirm' {
    $an = [string][char]0x200B
    foreach ($truong in 'settling — published', 'C [0-9.]+', 'D [0-9.]+', 'run \w+', 'H [0-9.]+', 'quyet_luc [0-9.]+') {
        $thay = { param($t) $t -creplace "(?<=[:;] )($truong)", "`$1$an" }.GetNewClosure()
        Doi-BanGiaoDo "t86(settling, ký tự ẩn sau $truong)" (Ca-BanGiao -Settling $thay) 'settling_lech'
    }
    foreach ($gia in 'C 99.000000', 'D 4.000000', "run $('f' * 32)") { # Đúng dạng, sai giá trị: C và run là của W, D là của dòng admission.
        $thay = { param($t) $t -creplace "(?<=; )$($gia.Split(' ')[0]) [0-9a-f.]+", $gia }.GetNewClosure()
        Doi-BanGiaoDo "t86(settling, $($gia.Split(' ')[0]) khác)" (Ca-BanGiao -Settling $thay) 'settling_lech'
    }
    foreach ($la in ([ordered]@{ 'ký tự ẩn đứng trước' = [string][char]0x200B; 'ký tự điều khiển đứng trước' = [string][char]1; 'BOM đứng trước' = [string][char]0xFEFF; 'ký tự vô hình nhóm khác đứng trước' = [string][char]0x2800 + [char]0xFE0F }).GetEnumerator()) { # Dòng thứ hai cạnh dòng đúng.
        $giao = { param($t) $t; "$($la.Value)$($t.Trim())" }.GetNewClosure(); $ho = { param($t) $t; "$($la.Value)parser profile: khong-khoe — x; run y" }.GetNewClosure()
        Doi-BanGiaoDo "t86(thêm dòng giao, $($la.Key))" (Ca-BanGiao -Dong $giao) 'ban_giao_thieu'
        Doi-BanGiaoDo "t86(thêm dòng profile, $($la.Key))" (Ca-BanGiao -Dong $ho) 'settling_lech'
    }
    Doi-BanGiaoDo 't86(thêm dòng giao, ký tự ẩn trong từ khóa)' (Ca-BanGiao -Dong { param($t) $t; $t.Replace('ban-giao', "ban$([char]0x200B)-giao") }) 'ban_giao_thieu'
    foreach ($loai in 'published', 'recovered', 'idle') { foreach ($cho in 'đầu', 'giữa', 'cuối') { # Quét đủ mọi dòng stdout, từ dòng đầu tiên tới dòng cuối cùng.
        foreach ($dong in ([ordered]@{ 'giao' = '  parser ban-giao: published'; 'profile' = "$([char]0x200B)parser profile: khong-khoe — x; run y" }).GetEnumerator()) {
            $ca = if ($loai -ceq 'published') { Ca-BanGiao } else { Ca-BanGiao -Outcome $loai -Khai { 'khong' } -Khong }
            $ca.run.xen = @{ cho = $cho; text = $dong.Value }
            Doi-BanGiaoDo "t86($loai, dòng $($dong.Key) thừa ở $cho)" $ca $(if ($dong.Key -ceq 'profile') { 'settling_lech' } elseif ($loai -ceq 'published') { 'ban_giao_thieu' } else { 'ban_giao_thua' })
        }
    } }
    $le = [ordered]@{ 'dấu cách cuối' = { param($t) "$t " }; 'tab cuối' = { param($t) "$t`t" }; 'ký tự ẩn cuối' = { param($t) "$t$([char]0x200B)" }; 'dấu cách không ngắt cuối' = { param($t) "$t$([char]0xA0)" }; 'thừa một dấu cách đầu' = { param($t) " $t" }; 'thiếu một dấu cách đầu' = { param($t) $t.Substring(1) } }
    foreach ($ten in $le.Keys) {
        Doi-BanGiaoDo "t86(settling, $ten)" (Ca-BanGiao -Settling $le[$ten]) 'settling_lech'
        Doi-BanGiaoDo "t86(dòng giao, $ten)" (Ca-BanGiao -Dong $le[$ten]) 'ban_giao_dang'
    }
}
Ca 't84 noi that: runner.run, supervise, settle, stdout, W va so tren HDH gia => ket, DAT' {
    $them = @('-HanGiay', '100', '-PacketLoopArtifactDir', 'D:\a b', '-ChiTiet')
    $r = Kiem-ChuoiGia @{ that = 'published'; them = $them }
    Doi-ChuoiGia $r 't84 published' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
    $giao = @($r.kq.dong | Where-Object { $_ -cmatch '^  parser ban-giao: published; ' })
    $bang = ($r.kq.dong | Where-Object { $_ -cmatch 'ban_giao (\S+);' } | Select-Object -First 1) -creplace '^.*ban_giao (\S+);.*$', '$1'
    if ($giao.Count -ne 1 -or $r.that.moc -cnotmatch [regex]::Escape("ban_giao $bang;")) { throw "t84 mục ben không giữ bàn giao W đã kiểm: $($giao.Count) dòng, $($r.that.moc)" }
    $argv = @($r.that.argv); $dau = [array]::IndexOf($argv, '-HanRun') + 2
    $toi = ConvertTo-Json -Compress -InputObject @($argv | Select-Object -Skip $dau); $goc = ConvertTo-Json -Compress -InputObject $them # Từng phần tử, đúng số lượng và thứ tự.
    if ($dau -lt 2 -or -not [string]::Equals($toi, $goc, [StringComparison]::Ordinal)) { throw "t84 đối số chuyển tiếp tới wrapper: $toi, W nhận $goc" }
    Doi-ChuoiGia (Kiem-ChuoiGia @{ that = 'idle' }) 't84 idle' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
    foreach ($ca in @('run-khac')) { Doi-ChuoiGia (Kiem-ChuoiGia @{ that = $ca }) "t84 $ca" 'ĐỎ' 'run' $false 'suspended' 'chan' 'khong_khoe' }
    # Ranh giới của phép kiểm trước `confirm`: đổi đồng bộ cả hai dòng thì W không thấy, nhưng `chot` dựng lại dòng settling từ sổ nên từ chối; không bao giờ ĐẠT, sổ không mở.
    $byteKhac = { param([string]$Cu, [string]$Moi) # Byte khác, vẫn JSON và vẫn đúng run; số byte và SHA-256 tính lại, sửa ở cả hai dòng.
        $nho = @{}
        { param($t)
            if ($t -cmatch 'bytes (\d+); sha256 (\w+); hex (\w+)$') {
                $cuDai, $cuSha, $hex = $Matches[1], $Matches[2], $Matches[3]; $hexMoi = $hex.Replace([Convert]::ToHexString([Text.Encoding]::ASCII.GetBytes($Cu)).ToLowerInvariant(), [Convert]::ToHexString([Text.Encoding]::ASCII.GetBytes($Moi)).ToLowerInvariant())
                if ($hexMoi -ceq $hex) { throw 'KHONG DO DUOC: byte không đổi' }
                $b = [Convert]::FromHexString($hexMoi); $nho.cu = ":${cuDai}:$cuSha"; $dai = "$($b.Length)"; $sha = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($b)).ToLowerInvariant(); $nho.moi = ":${dai}:$sha"
                $t.Substring(0, $t.IndexOf('bytes ')) + "bytes $dai; sha256 $sha; hex $hexMoi"
            } elseif ($nho.cu) { $t.Replace($nho.cu, $nho.moi) } else { $t }
        }.GetNewClosure()
    }
    foreach ($doi in @('id', { param($t) $t -creplace '(0A){16}', ('0B' * 16) }), @('D', { param($t) $t -creplace '; D 5\.000000;', '; D 4.000000;' }), @('parent', { param($t) $t -creplace '(0C){16}', ('0B' * 16) }), @('byte cùng độ dài', (& $byteKhac 'cleanup' 'cleanuq')), @('byte khác độ dài', (& $byteKhac 'cleanup' 'cleanups')), @('idle', { param($t) if ($t -cnotmatch 'ban-giao:') { $t -creplace 'settling — published', 'settling — idle' -creplace 'ban_giao \S+;', 'ban_giao khong;' } })) {
        Doi-ChuoiGia (Kiem-ChuoiGia @{ that = 'published'; doi = $doi[1] }) "t84 đổi đồng bộ $($doi[0])" 'ĐỎ' 'run,confirm,chot' $true 'suspended' 'chan' 'chot'
    }
    # Trường chỉ sổ xác minh được (H, quyet_luc, idle hay recovered): giá trị khác mà vẫn đúng dạng thì `confirm` hoặc `chot` từ chối.
    $luiMot = { param($t, $truong) [regex]::Replace($t, "(?<=; $truong )[0-9.]+", { param($x) Moc6 ([double]::Parse($x.Value, [cultureinfo]::InvariantCulture) - 0.001) }) }
    Doi-ChuoiGia (Kiem-ChuoiGia @{ that = 'published'; doi = { param($t) if ($t -cmatch 'settling —') { & $luiMot $t 'quyet_luc' } else { $t } }.GetNewClosure() }) 't84 đổi quyet_luc' 'ĐỎ' 'run,confirm,chot' $true 'suspended' 'chan' 'chot'
    Doi-ChuoiGia (Kiem-ChuoiGia @{ that = 'published'; doi = { param($t) if ($t -cmatch 'settling —') { & $luiMot $t 'H' } else { $t } }.GetNewClosure() }) 't84 đổi H' 'ĐỎ' 'run,confirm' $true 'suspended' 'chan' 'confirm_lech'
    Doi-ChuoiGia (Kiem-ChuoiGia @{ that = 'published'; doi = { param($t) & $luiMot $t 'H' }.GetNewClosure() }) 't84 đổi H ở mọi dòng' 'ĐỎ' 'run,confirm,chot' $true 'suspended' 'chan' 'chot'
    Doi-ChuoiGia (Kiem-ChuoiGia @{ that = 'idle'; doi = { param($t) $t -creplace 'settling — idle', 'settling — recovered' } }) 't84 idle thành recovered' 'ĐỎ' 'run,confirm,chot' $true 'suspended' 'chan' 'chot'
}
Ca 't85 wrapper that dung bien nhan: run_id cua grant nam trong byte gui di' {
    . (Nap-ChuoiW @('Chay-PacketLoop'))
    $gui = [Collections.Generic.List[object]]::new(); $runGrant = 'ab' * 16
    function Nhan-BackendParser { @{ run_id = $runGrant; region = 'A'; stage = $null } }
    function Chay-WorkerParser { param($Path, $Leaf, $CleanupMs, $Trace, $Region) $Trace.reason = 'completed'; @{ owner = @{ id = 'A'; handle = [IO.MemoryStream]::new() }; directory = $TamCa; identity = 'A'; root = $TamCa } }
    function Mo-ThuMucParser { param($Path, $Identity, [switch]$Pin) @{ id = $Identity; path = $Path; handle = [IO.MemoryStream]::new() } }
    function Chay-PhaParser { [pscustomobject]@{ Ten = 'x'; Rc = 1; TrangThai = 'ĐỎ'; NhatKy = ''; Reason = 'exit_code' } }
    function Vang-TenParser { $true }
    function Trong-Checkout { $false }
    function Goi-RunnerParser { param($Request, [int]$Ms) $gui.Add($Request); @{} }
    function Noi { param($s) }
    $ParserGrant = 'g'; $HanGiay = 100; $PacketLoopArtifactDir = $null; $ChiTiet = $false; $NhatKy = Join-Path $TamCa ('t85-' + [guid]::NewGuid().ToString('N')); $Goc = $TamCa; $KetQua = [Collections.ArrayList]::new(); $py = @{ Interpreter = 'fixture' }
    Chay-PacketLoop 'packet-loop selftest' @('fixture-selftest') -HanRun (Moc6 ((Doc-Gio) + 95))
    $cong = @($gui | Where-Object { $_.op -eq 'publish' })
    if ($cong.Count -ne 1) { throw "t85 wrapper gửi publish $($cong.Count) lần: $(($gui | ForEach-Object { $_.op }) -join ',')" }
    $chu = [Text.Encoding]::UTF8.GetString([Convert]::FromHexString($cong[0].data)); $bn = $chu | ConvertFrom-Json -AsHashtable
    if (-not [string]::Equals($bn['run_id'], $runGrant, [StringComparison]::Ordinal) -or [regex]::Matches($chu, '"run_id"').Count -ne 1) { throw "t85 biên nhận nêu run_id '$($bn['run_id'])', $([regex]::Matches($chu, '"run_id"').Count) lần; cần run của grant, một lần" }
}
Ca 't65 settling in H 30, confirm o 31 s => DO luc 30 s; W lay H tu dong' {
    $r = Kiem-ChuoiGia @{ H = '30.000000'; confirm = @{ at = 31.0; exit = 31.1; drain = 31.2 } }
    Doi-ChuoiGia $r 't65' 'ĐỎ' 'run,confirm' $true 'suspended' 'chan'
    if ($r.sim.now -ne 30 -or @($r.sim.waits | Where-Object ten -eq 'confirm')[0].han -ne 30) { throw "t65 W không dừng ở H 30 s lấy từ dòng settling ($($r.sim.now))" }
}
Ca 't66 run rc 3 voi dong settling khoe => DO, khong confirm' {
    $r = Kiem-ChuoiGia @{ run = @{ rc = 3 } }
    Doi-ChuoiGia $r 't66' 'ĐỎ' 'run' $true 'suspended' 'chan' 'run_rc_hay_xa'
}
Ca 't67 xac ghi xac va xong, dong toi sau H; tam-dung loi truoc ten (G8)' {
    $r = Kiem-ChuoiGia @{ xac = @{ at = 61.0; exit = 61.1; drain = 61.2 }; tam = 'loi-truoc' }
    Doi-ChuoiGia $r 't67' 'ĐỎ' 'run,confirm,chot,xac' $true 'xong' 'chan'
}
Ca 't70 han don cua wrapper: min(thu hoi + 10 s, HanRun)' {
    . (Nap-ChuoiW)
    $f = 1000000.0
    $voi = Tinh-CutoffDon ([long](92 * $f)) 10000 '95.000000' $f; $khong = Tinh-CutoffDon ([long](92 * $f)) 10000 '' $f
    if ($voi -ne [long](95 * $f) -or $khong -ne [long](102 * $f)) { throw "t70 cutoff gửi đi $voi (cần 95 s), không HanRun $khong (102 s)" }
    if ((Tinh-CutoffDon ([long](92 * $f)) 10000 'NaN' $f) -ne [long](92 * $f)) { throw 't70 HanRun không đọc được phải không còn thời gian dọn' }
    Write-Host "  t70 cutoff gửi đi $($voi / $f) s; bỏ min thì $($khong / $f) s"
}
Ca 't71 confirm da thoat, luong chua xa, con 300 ms toi H => DO luc H' {
    $r = Kiem-ChuoiGia @{ run = @{ exit = 59.6; drain = 59.7 }; confirm = @{ at = 59.75; exit = 59.8; drain = 61.0 } }
    Doi-ChuoiGia $r 't71' 'ĐỎ' 'run,confirm' $true 'suspended' 'chan'
    $w = @($r.sim.waits | Where-Object ten -eq 'confirm')[0]
    if ($w.han -ne 60 -or $r.sim.now -ne 60 -or ($w.han - $w.tu) -gt 0.300001) { throw "t71 chờ xả từ $($w.tu) tới $($w.han)" }
    . (Nap-ChuoiW @('Chay-Cong'))
    [bigint]$F = [Diagnostics.Stopwatch]::Frequency
    $pDir = Join-Path $TamCa ("t71-" + [guid]::NewGuid().ToString('N')); $null = New-Item -ItemType Directory -Path $pDir
    $Goc = $pDir; $NhatKy = $pDir; $HanGiay = 100; $ChiTiet = $false
    foreach ($moc in '59.700000', '59.700001') {
        $probe = @{ tick = [long][bigint]::Divide([bigint](Us6 $moc) * $F, [bigint]1000000); waitExit = -1; waitDrain = -1 }
        function Doc-TickNguyen { $probe.tick }
        function Start-Process {
            $t = [pscustomobject]@{ Probe = $probe; Freq = $F }
            $t | Add-Member ScriptMethod WaitForExit { param($ms) $this.Probe.waitExit = [int]$ms; $true }
            $t | Add-Member ScriptMethod WaitForExitAsync { param($ct)
                $wObj = [pscustomobject]@{ Probe = $this.Probe; Freq = $this.Freq }
                $wObj | Add-Member ScriptMethod Wait { param($ms) $this.Probe.waitDrain = [int]$ms; $this.Probe.tick += [long][bigint]::Divide([bigint]$ms * $this.Freq, [bigint]1000); $false }
                $wObj
            }
            [pscustomobject]@{ Handle = [IntPtr]1; HasExited = $true; ExitCode = 0; P = $t } | ForEach-Object {
                $_ | Add-Member ScriptMethod WaitForExit { param($ms) $this.P.WaitForExit($ms) }
                $_ | Add-Member ScriptMethod WaitForExitAsync { param($ct) $this.P.WaitForExitAsync($ct) }
                $_
            }
        }
        $KetQua = [Collections.ArrayList]::new()
        Chay-Cong -Ten "t71-$moc" -Tep 'fixture' -DoiSo @() -HanTuyetDoi 60
        $stopUs = [long][bigint]::Divide([bigint]$probe.tick * [bigint]1000000, $F)
        if ($moc -ceq '59.700000') {
            if ($probe.waitDrain -ne 300 -or $probe.waitExit -ne 300 -or $stopUs -ne 60000000) { throw "t71 probe 59.700000 sai: exit=$($probe.waitExit) drain=$($probe.waitDrain) stopUs=$stopUs" }
        } else {
            if ($probe.waitDrain -lt 0 -or $probe.waitDrain -gt 299 -or $stopUs -gt 60000000) { throw "t71 probe 59.700001 sai: drain=$($probe.waitDrain) stopUs=$stopUs" }
        }
    }
}
Ca 't72 dong confirm in H khac dong settling => DO, khong chot' {
    $r = Kiem-ChuoiGia @{ confirm = @{ text = { param($t) $t -replace '; H 60\.000000', '; H 61.000000' } } }
    Doi-ChuoiGia $r 't72' 'ĐỎ' 'run,confirm' $true 'suspended' 'chan' 'confirm_lech'
}
Ca 't73 dong settling theo grammar cu => DO, khong confirm' {
    $r = Kiem-ChuoiGia @{ run = @{ text = { param($t) $t -replace '^  parser profile: settling — idle; .*; run (\w+);.*$', '  parser profile: settling — idle; cutoff 60.000; run $1' } } }
    Doi-ChuoiGia $r 't73' 'ĐỎ' 'run' $true 'suspended' 'chan' 'settling_lech'
}
Ca 't76 thu hoi o 80 s, settling in H 90 => DAT; cutoff gui di 90 s' {
    . (Nap-ChuoiW)
    $r = Kiem-ChuoiGia @{ H = '90.000000' }
    Doi-ChuoiGia $r 't76' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
    $f = 1000000.0
    if ((Tinh-CutoffDon ([long](80 * $f)) 10000 '95.000000' $f) -ne [long](90 * $f)) { throw 't76 cutoff gửi đi không phải 90 s' }
}
Ca 't77 chot in dong o 30 s, thoat va xa o 40 s => bien_nhan dung sau khi thoat' {
    $r = Kiem-ChuoiGia @{ chot = @{ at = 30.0; exit = 40.0; drain = 40.0 } }
    Doi-ChuoiGia $r 't77' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
    $c = (Doc-BienNhanGia $r 'xac' '--bien-nhan').chot
    if ($c.tick_doc -cne '30.000000' -or $c.tick_thoat -cne '40.000000' -or [double]$c.tick_dung -lt 40) { throw "t77 tick: $($c | ConvertTo-Json -Compress)" }
}
Ca 't78 dong xac muon chi xuat hien sau H (G5)' {
    $r = Kiem-ChuoiGia @{ xac = @{ text = { param($t) $t -replace '^  parser xac: xong; (run \w+; C \S+; H \S+);.*$', '  parser xac: muon; $1' }; at = 61.0; exit = 61.1; drain = 61.2; rc = 1; effect = @('muon') } }
    Doi-ChuoiGia $r 't78' 'ĐỎ' 'run,confirm,chot,xac' $true 'muon' 'chan'
}
Ca 't79 run tu them suspended, in khong-khoe, thoat 5 => DO, khong confirm, khong tam-dung' {
    $r = Kiem-ChuoiGia @{ run = @{ text = { param($t) $t -replace '^  parser profile: settling — idle; .*; run (\w+);.*$', '  parser profile: khong-khoe — unconfirmed; run $1' }; rc = 5; effect = @('inflight', 'suspended') } }
    Doi-ChuoiGia $r 't79' 'ĐỎ' 'run' $false 'suspended' 'chan' 'khong_khoe'
    $khac = Kiem-ChuoiGia @{ run = @{ text = { param($t) $t -replace '^  parser profile: settling — idle; .*; run \w+;.*$', ('  parser profile: khong-khoe — unconfirmed; run ' + 'f' * 32) }; rc = 5; effect = @('inflight') } }
    Doi-ChuoiGia $khac 't79(run khác)' 'ĐỎ' 'run' $true 'suspended' 'chan' 'khong_khoe'
}
Ca 't80 phan chung cong loai dong cua xac: chi doi token thanh muon => DO line_kind, khong ket' {
    $r = Kiem-ChuoiGia @{ xac = @{ text = { param($t) $t -replace 'parser xac: xong;', 'parser xac: muon;' }; effect = @('muon') } }
    Doi-ChuoiGia $r 't80' 'ĐỎ' 'run,confirm,chot,xac' $true 'muon' 'chan' 'line_kind'
    if ($r.sim.tam_out -cne 'da-chan') { throw "t80 tam-dung trả $($r.sim.tam_out), cần da-chan" }
    $doiChung = Kiem-ChuoiGia @{ xac = @{ text = { param($t) $t } } } # Control: the very same record with the success token back.
    Doi-ChuoiGia $doiChung 't80 đối chứng' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
}
Ca 't81 phan chung cong loai dong cua run: chi doi token sang khong-khoe => DO line_kind, khong confirm' {
    $r = Kiem-ChuoiGia @{ run = @{ text = { param($t) $t -replace 'parser profile: settling —', 'parser profile: khong-khoe —' }; effect = @('inflight', 'suspended') } }
    Doi-ChuoiGia $r 't81' 'ĐỎ' 'run' $false 'suspended' 'chan' 'line_kind'
    $doiChung = Kiem-ChuoiGia @{ run = @{ text = { param($t) $t } } }
    Doi-ChuoiGia $doiChung 't81 đối chứng' 'ĐẠT' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket'
}
Ca 't82 ket gia thieu hay lech sau khi da goi => KHONG DO DUOC, RC 4, so quyet (G11, G13)' {
    $a = Kiem-ChuoiGia @{ ket = @{ rc = 1; effect = @('ket(rach)') } }
    Doi-ChuoiGia $a 't82(a)' 'KHÔNG ĐO ĐƯỢC' 'run,confirm,chot,xac,ket' $false 'ket(rach)' 'chan' 'ket chua ro; so quyet'
    $b = Kiem-ChuoiGia @{ ket = @{ rc = 1 } }
    Doi-ChuoiGia $b 't82(b)' 'KHÔNG ĐO ĐƯỢC' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket chua ro; so quyet'
    $c = Kiem-ChuoiGia @{ ket = @{ text = { param($t) $t -replace 'seq 9', 'seq 10' } } }
    Doi-ChuoiGia $c 't82(c)' 'KHÔNG ĐO ĐƯỢC' 'run,confirm,chot,xac,ket' $false 'ket' 'khoe' 'ket chua ro; so quyet'
}
Ca 't83 ket gia khong thoat, khong ghi gi toi C => KHONG DO DUOC luc C (G14)' {
    $r = Kiem-ChuoiGia @{ ket = @{ none = $true; exit = [double]::PositiveInfinity; drain = [double]::PositiveInfinity; effect = @() } }
    Doi-ChuoiGia $r 't83' 'KHÔNG ĐO ĐƯỢC' 'run,confirm,chot,xac,ket' $false 'xong' 'chan' 'ket chua ro; so quyet'
    if ($r.sim.now -ne 100) { throw "t83 W ngừng chờ ket ở $($r.sim.now), không ở C" }
}

foreach ($d in ($script:Rac + $TamCa)) { Remove-Item -LiteralPath $d -Recurse -Force -ErrorAction SilentlyContinue }
if ($CoChon) {
    foreach ($ma in $YeuCau) { if (-not $script:CaDaChay.Contains($ma)) { $script:KetQua += "DO   [$ma] — ID yêu cầu không được chạy" } }
    foreach ($ma in $script:CaDaChay) { if (-not $YeuCau.Contains($ma)) { $script:KetQua += "DO   [$ma] — ID chạy ngoài yêu cầu" } }
}
$script:KetQua | ForEach-Object { Write-Host $_ }
$dat = @($script:KetQua | Where-Object { $_ -like 'DAT *' }).Count
Write-Host ("chay-cong-windows: {0}/{1} dat" -f $dat, $script:KetQua.Count)
if ($dat -ne $script:KetQua.Count -or $script:KetQua.Count -eq 0) { exit 1 }
exit 0
