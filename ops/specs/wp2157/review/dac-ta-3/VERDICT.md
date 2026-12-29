## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu verdict lượt 2 tại `39cdfa71d1ed24dd35906bb888b74dab96d8e47a` với r3 tại `a8823a1b1ac7e767cfcf242fbb0158de8960a52b`.

| Finding | Phân loại | Bằng chứng tự đo trên r3 |
|---|---|---|
| G02 · P3 | **VÁ HỜ** | S:98 và P:71 đã sửa đúng. Diff Git chứa `odd\name` cho `day_du/chay`. Tuy nhiên, P:34–35,86 vẫn mô tả sai thời điểm chạy. Hai lượt PR lịch sử đã chạy launcher trước merge. Ép lỗi phân loại trên push cho `day_du/chay`. |
| G03 · P3 | **ĐÃ VÁ THẬT** | Tính lại 30 giá trị thành công trong TSV, hai phần tử giữa là 621 và 658, trung vị **639,5 giây**. Khoảng 501–792 giây và các số tổng hợp của mẫu 2 đều khớp. |
| G01 · P2 | **Không hồi quy** | 25/25 ca A2 đạt, 21/21 đột biến bị giết đúng đích. Gán riêng `launcher=sai` hoặc `che_do=sai` vẫn qua `t2151c`. S:108 đã khai đúng giới hạn này. |

**Kết quả lượt 3 — 0 P0, 0 P1, 0 P2, 3 P3 còn mở.**

Chưa tìm thấy phản chứng khiến cả hai bước launcher nghỉ mà `gate (ubuntu-latest)` vẫn xanh trong chính lượt PR vào master có diff chạm tập kích hoạt, với workflow đã vá.

## A. Bảng finding

Quy ước S là `ops/specs/wp2157-r3.md`, P là `ops/specs/wp2157/ban-ma.patch`, C là `ops/ci_duong_nhanh.py` sau áp patch, W là `.claude/dev/chay-cong-windows_test.ps1`.

| Mã | Mức | `class_slug` | Tệp:dòng | Sai gì và phép đo tái hiện | Cách vá theo lớp |
|---|---|---|---|---|---|
| G02 | P3 | `mo-ta-phan-loai-va-buoc-chay` | P:34–35,86 · C:437 · S:56,99–104 | Chú thích nói trước đây bộ test chỉ chạy sau merge, và push thì bước nghỉ. Có PR thực tế đã chạy trước merge. Push gặp lỗi nội bộ vẫn chạy. Thông báo push còn viện dẫn workflow có bộ lọc không khớp cả ba tệp của packet. | Đồng bộ chú thích và lý do log với bảng sự kiện, ngoại lệ và bộ lọc thực tế. Giữ nguyên hành vi phân loại. Kiểm lại neo đột biến phụ thuộc chuỗi log, hash và tree. |
| G04 | P3 | `mo-ta-phan-loai-va-buoc-chay` | S:90,108 · `.github/workflows/ci.yml:78–91` · C:1228 | S:90 gọi `launcher` là output thứ sáu của **job**. PyYAML đọc được bảy output của job. `launcher` đứng thứ sáu trong `GITHUB_OUTPUT` của **bước** phân loại. | Ghi rõ sáu khóa của bước và bảy khóa của job, trong đó `os` do job tính. Kiểm hai danh sách riêng, tránh sửa nhầm `KHOA_OUTPUT` hoặc đột biến khóa thứ bảy. |
| G05 | P3 | `nghiem-thu-lenh-va-do-phu` | S:117 · W:1206–1208,1257–1259,1389–1404 | S:117 nói `t32` thiếu thêm hai tên bước. Bộ so chấp nhận `<USES>actions/setup-python` qua `$NepCaiDat`. Chỉ bước chạy test phát sinh tên thiếu mới. Dấu vân job là phép kiểm riêng. | Sửa mô tả ngoài phạm vi theo hai phép kiểm của `t32`. Giữ nguyên write set. Đối chiếu danh sách đích và dấu vân trước/sau để tránh biến việc sửa mô tả thành yêu cầu sửa gương Windows. |

### G02 — Phản chứng lịch sử và push

Đã đọc job và log của hai run `pull_request` trên head cuối của các PR lịch sử.

| PR | Run launcher | Kết quả phần chung Ubuntu | Thời điểm kết thúc UTC | Merge UTC |
|---|---|---|---|---|
| #1849 | [51363171095](https://github.com/ducthangho/tra-luat/actions/runs/51363171095) | 484/484 | 23-12, 15:14:40 | 23-12, 17:42:39 |
| #1909 | [51702698136](https://github.com/ducthangho/tra-luat/actions/runs/51702698136) | 493/493 | 25-12, 01:43:40 | 25-12, 05:10:15 |

Cả hai đều chạy trước merge. P:34 có thể mô tả chính xác rằng `ci.yml` trước đây chưa chạy bộ này và PR thông thường thiếu phép đo bắt buộc ấy.

Ép `phan_loai` ném `RuntimeError` trong fixture push cho kết quả:

```text
che_do=day_du
packet_loop=chay
launcher=chay
```

Hai điều kiện YAML đều cho chạy trên Linux.

Ngoài ra, `.github/workflows/launcher-windows.yml:28–32` chỉ nhận push master khớp `.claude/dev/**` hoặc chính workflow launcher. Cả ba tệp của wp2157 đều ngoài bộ lọc này. Do đó lý do log tại C:437 cần giới hạn theo điều kiện thực tế.

### G04 — Hai hợp đồng output

Đọc độc lập `KHOA_OUTPUT`, lệnh ghi `GITHUB_OUTPUT` và mapping YAML cho kết quả sau.

```text
Bước phan-loai: che_do, goc, dau, hop, packet_loop, launcher
Job chuan-bi:   os, che_do, goc, dau, hop, packet_loop, launcher
```

Đột biến `bong_output_them_khoa_thu_bay` đang đúng với hợp đồng của bước. Không cần đổi tên lần nữa.

### G05 — Phép đo bộ gương

Chạy trực tiếp phần Python nhúng của `Doc-DichCi` và `Doc-DauVanCi` trên B và cây vá. Đối chiếu kết quả với điều kiện của `Tim-ThieuGuong`.

| Thành phần mới | Kết quả |
|---|---|
| `actions/setup-python@v5` | Được `$NepCaiDat` chấp nhận |
| `.claude/dev/launcher_test.py` | Thiếu gương |
| Ba biến `PYTHON*` rỗng | Khác giá trị hằng trong script Windows |
| Hai phiên bản gói pip | Đã có trong script |
| Số tên bước mới có mục thiếu | **1** |
| Dấu vân `gate` | `94eb767f58db` → `3a220583c132` |
| Dấu vân đang ghim | `2ac14592d704` |

Cả hai cây đều lệch dấu vân đã ghim. Chưa chạy trọn PowerShell `t32`. Kết quả trên dựa vào bộ trích xuất thật và đối chiếu các nhánh quyết định của bộ so.

## B. Bảng lớp

Nguồn lượt 1 là `a015f5eabb98e044870a2119390b4645edccb102`, lượt 2 là `39cdfa71d1ed24dd35906bb888b74dab96d8e47a`, lượt 3 là SHA review ghi dưới đây.

| `class_slug` | Finding | Mức mở | Lịch sử | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|---|
| `mo-ta-phan-loai-va-buoc-chay` | G02, G04 | P3 | wp2157 lượt 1–3 | Đối chiếu mọi lời mô tả với giá trị hàm, output bước, output job, điều kiện YAML, bộ lọc workflow và lịch sử chạy. |
| `mau-do-ci-thieu-moc` | G03 | Đóng | wp2157 lượt 1–2 | Tính lại bảng từ TSV, đối chiếu Git, trạng thái job và log mẫu. |
| `nghiem-thu-lenh-va-do-phu` | G05 | P3 | wp2151 lượt 1–4, wp2157 lượt 1 và 3 | G01 vẫn đóng. Lớp tái mở vì lời khai mới phát hiện về độ phủ `t32`. Kiểm riêng từng cơ chế của bộ so. |

**Ba lớp được đối chiếu, hai lớp mở, ba finding mở.**

- Tỷ lệ đóng lớp từ lượt 2 sang lượt 3 là **1/2 = 50%**. Chuyển tiếp trước là 1/3. Chưa chạm hai chuyển tiếp liên tiếp dưới 50%.
- `mo-ta-phan-loai-va-buoc-chay` xuất hiện lần thứ ba.
- `nghiem-thu-lenh-va-do-phu` xuất hiện lần thứ tư theo cách đếm kế thừa của ADR-0069 Q3.
- Hai lớp trên cần mục sổ `xet_lai_cach_lam` mới neo lượt này theo Q4–Q6.
- Vòng vá chỉ còn P3 không giảm số lớp P3, từ hai xuống hai. Áp checkpoint theo ADR-0060 M1 và ADR-0067.
- Đây là revision đặc tả thứ ba đã review. Nếu cần revision tiếp theo thì áp ADR-0069 Q3 về thu hẹp hoặc tách.

Các lớp kế thừa về neo đột biến, index A1, nối dây launcher và thẩm quyền miễn chưa thấy hồi quy. `k2-nhan-dispatch-thay-pr` vẫn thuộc #2156.

## C. Bằng chứng và phần chưa đo

### 1. Định danh

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2157-r1-spec` |
| `reviewed_sha` | `a8823a1b1ac7e767cfcf242fbb0158de8960a52b` |
| Tree đặc tả | `3396774a467296fa54d2c9470c08306f3d35183a` |
| Base `origin/master` | `a62219acf95f7f60efe40d9696d8965aea2927a8` |
| Revision / generation | 3 / 1 |
| SHA-256 đặc tả | `302d5ba9cfe3ab07b2646c0e73fdc2fd359041d5f42fe26d50cec36e34d20e18` |
| SHA-256 patch | `acc27e14a2087a4a96e5e1440c7c2c002e80931c56fea1270051f69b2dc799fc` |
| Tree sau áp patch | `a5caf77575d4d2dad29e347591dbd28a4173f255` |
| Review Class | `sensitive` |

### 2. Patch và A1

Dựng một cây giới hạn bằng `git archive` trong `$TMPDIR`, dùng index và object Git riêng.

`git apply --check`, `git apply --check --index`, `git apply --index`, `git write-tree`, `git diff --cached --check` và kiểm tra áp ngược đều rc 0 sau khi đồng bộ stat của index với cây archive.

| Tệp | Thêm | Xóa | Classifier |
|---|---:|---:|---|
| `.github/workflows/ci.yml` | 22 | 0 | sensitive |
| `ops/ci_duong_nhanh.py` | 24 | 1 | sensitive |
| `ops/ci_duong_nhanh_test.py` | 112 | 16 | sensitive |
| **Tổng** | **158** | **17** | **sensitive** |

Đúng write set, đúng trần ADR-0053. Ba tệp khớp từng byte với cây `tG`.

| Phiên bản | Tree dựng lại |
|---|---|
| wp2151 r4 | `c69623aa70d83d776d5e973b3bcab7604470673b` |
| wp2157 r2 | `ad679d025e61be5ad6e1761215cb41c92c70fb1b` |
| wp2157 r3 | `a5caf77575d4d2dad29e347591dbd28a4173f255` |

`diff -u` hai patch r2/r3 trả rc 1 đúng kỳ vọng. Khác dòng metadata `index` và một dòng chú thích. So trực tiếp các tree bằng `git diff -U0` xác nhận chỉ C:144 thay đổi.

### 3. Quét lời hứa chạy launcher

| Tình huống | Kết quả tự đo |
|---|---|
| Sửa, xóa, đổi tên ra ngoài tập, đổi mode, diff hỗn hợp trên từng tệp kích hoạt | 15/15 `day_du/chay` |
| Thiếu SHA | `day_du/chay` |
| Đường dẫn chứa `\` hoặc xuống dòng | `day_du/chay` |
| Unicode, byte UTF-8 lỗi ngoài tập, tên `.bak` | `day_du/bo_qua` |
| PR diff rỗng | `duong_nhanh/chay`, hai bước nghỉ |
| PR chỉ thêm hồ sơ hợp lệ | `duong_nhanh/bo_qua` |
| PR nhánh khác hoặc thiếu tên nhánh, chỉ thêm hồ sơ | `duong_nhanh/chay`, hai bước nghỉ |
| Dispatch chỉ thêm hồ sơ | `duong_nhanh/chay`, hai bước nghỉ |
| Dispatch có diff ngoài hồ sơ | `day_du/chay` |
| Ép lỗi nội bộ trên PR, push và dispatch | rc 0, `day_du/chay` |
| PR thường, output vắng | Ubuntu, fallback `day_du` |
| PR nhãn `windows`, output vắng hoặc `day_du` | Ubuntu và Windows |
| Dispatch `windows-only` | Chỉ Windows khi đầy đủ, chỉ Ubuntu khi đường nhanh |

Hai bước mới ở vị trí 37–38, cùng `if:`, không có `continue-on-error`. Bộ phân loại lấy hợp ba diff và sử dụng `--no-renames`.

Không thấy nhánh đặc cách cho fork. Job `chuan-bi` thất bại toàn bộ khiến job phụ thuộc thiếu kết quả thành công. Chưa tạo run fork hoặc gây lỗi job thật trên GitHub.

Bảng giá trị hàm tại S:92–104 và bảng giới hạn S:123–129 phù hợp mã. `_kiem_ci` vẫn chọn run mới nhất theo workflow, repository và head. K2b có nhánh tính lại khi thiếu G5 đầy đủ. Không yêu cầu wp2157 sửa K2 hoặc ruleset.

### 4. Nghiệm thu A1–A5

| Tiêu chí | Kết quả |
|---|---|
| A1 | Tree và patch khớp. Thay nội dung, thêm, xóa hoặc đổi mode làm tree khác. |
| A2 | 25/25 ca tập trung đạt, 765 neo dựng được, 765 tên phân biệt, 21/21 đột biến `GIET` đúng đích. |
| A3 | Đếm độc lập B có 151 ca và 745 đột biến, cây vá có 154 và 765. `t93`, `t94b` rc 0. Chưa chạy bộ đầy đủ. |
| A4 | Fixture PR sinh đúng `LAUNCHER: chay vi diff cham '.github/workflows/ci.yml'`. Registry có 506 ca. Hàm tổng kết tạo đúng `504/504` và hậu tố. |
| A5 | Fixture push sinh đúng tiền tố `LAUNCHER: bo_qua vi push`, `packet_loop=chay`, chế độ đầy đủ. Chưa có merge thật. |

Không tìm thấy tiêu chí A1–A5 vốn không thể đỏ.

Đổi đồng thời hai điều kiện sang `launcher == 'chay'` vẫn qua `t2151b`, bị `y12` và `y13` bắt. Dùng `env -u` khiến bộ đọc Ruff từ chối bước 38.

Log [run 52410162202](https://github.com/ducthangho/tra-luat/actions/runs/52410162202) xác nhận đúng hai ca bỏ qua `t62` và `r484`. Run lịch sử có 500 ca, khác registry 506 ca tại mốc hiện hành. S:178–179 phân biệt đúng hai dữ kiện.

### 5. Kiểm lại số đo

| Phép đo | Kết quả |
|---|---|
| PR chạm launcher tới `82cec991`, theo first-parent | 15 |
| Tính thêm #2148 | 16 |
| Mẫu 1 | 36 push, 30 xanh, 4 đỏ, 2 hủy |
| Khoảng thời gian thành công | 501–792 giây |
| Trung vị | 639,5 giây |
| Mẫu 2 | 18 run, 16 xanh, 1 đỏ, 1 hủy |
| Thời điểm `gate` xong trong 16 run xanh | 16,9–36,2 phút |
| Thời điểm cả run xong | 38,7–110,0 phút |
| Biên nhỏ nhất sau khi cộng 792 giây | #1880, 6 giây theo số làm tròn trong TSV |
| 100 PR gần nhất tại mốc 11:22Z | 6 đích khác master |

Đã đối chiếu kết luận bước hoặc job của **54/54 run** trong TSV với GitHub, không thấy lệch. Log của [51729758372](https://github.com/ducthangho/tra-luat/actions/runs/51729758372) và [51961724235](https://github.com/ducthangho/tra-luat/actions/runs/51961724235) phù hợp hai giá trị giữa 621 và 658 giây.

Chưa tái lập độc lập truy vấn toàn bộ 300 run tại S:131. Công cụ GitHub cung cấp kết luận job và log nhưng thiếu trường thời gian trong bản tóm tắt job. Chưa xác nhận toàn bộ thời lượng gốc bằng REST.

### 6. Lời miễn

[Issue #2157](https://github.com/ducthangho/tra-luat/issues/2157) chứa đúng câu miễn được trích. S:35–46 tách đúng phạm vi chính sách, dòng miễn neo H và dòng miễn neo M.

Thử bộ đọc `packet_loop.py` bằng comment giả lập:

- Câu miễn chung không miễn K6, K7 hay D2.
- Hai dòng đúng H được nhận cho Windows và full mutant audit.
- `mien_cong` đúng M được nhận cho D2 trên M, không nhận trên H.
- Thay dấu `—` bằng `-` khiến lời miễn sai cú pháp.

Chưa có căn cứ ghi `owner_waived` cho H hoặc M tương lai.

Đã đọc lại [sổ xét lại lượt 1](https://github.com/ducthangho/tra-luat/issues/2157#issuecomment-8184514776). Mục này neo G01 lượt 1, không thay mục sổ của lượt 3.

### 7. Trạng thái phép kiểm

Môi trường Linux, Git 2.43.0, Python 3.12.3, PyYAML 6.0.5, jsonschema 4.26.0, actionlint 1.7.7, ShellCheck 0.12.0, Ruff 0.17.8.

| Trạng thái | Lệnh hoặc phép đo | Bằng chứng |
|---|---|---|
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | 25 ca A2 và `t93`, `t94b`, từng ca rc 0 |
| `passed` | Dựng `DOT_BIEN`, chạy `chay_mot_dot_bien` | 765 neo, 21/21 mục A2 `GIET` |
| `passed` | `actionlint .github/workflows/ci.yml` | rc 0 |
| `passed` | `ops/lease_publish_test.py --chi-ca=` với `t161_`, `t162_`, `t33_` | Từng lệnh rc 0, 1/1 đạt |
| `passed` | `kiem()`, `loi_ruff_ci()` | `([],44,44)` và `([],3)` |
| `passed` | `ruff check --no-cache --select F` hai tệp Python sửa | rc 0 |
| `passed` | Launcher `--lap-ca` với `t152`, `r1474`, `t01` | Từng lệnh rc 0, 1/1 |
| `passed` | `packet_loop.py kiem-verdict` | Sáu bản ghi lịch sử và bản ghi lượt 3 hợp lệ, rc 0 |
| `failed` | Đối chiếu mô tả | G02, G04, G05 |
| `skipped` | Launcher `t62`, `r484` | Từng lệnh rc 0, 0/1 chạy, đúng giới hạn nền |
| `not_run` | Toàn lệnh `ci_dang_ky_test.py`, A3 đầy đủ, toàn bộ launcher, Windows, full mutant audit, bare Ruff trên `scripts/tl.py` | Theo giới hạn review |
| `not_measured` | A4, A5 thực tế, thời lượng 558 giây của lần chạy trước | Chưa có T và M thực tế |

Bốn đột biến phụ `t20zo` gặp lỗi quyền tạo socket Unix trong sandbox. Chạy lại riêng với quyền được cấp, cả bốn đều trả `GIET`.

### 8. Danh tính và checkout

- Reviewer `openai_codex / codex_cli / machine`, theo `run.json`.
- Run `3e844beeea094a5c948d85968055eda2`.
- Model và effort phục vụ theo receipt cuối run `KHONG_DO_DUOC`.
- Sandbox `workspace-write`, checkout được giao chỉ dùng để đọc.
- HEAD, tree, index, hash tập tệp và hiện vật ignored quan sát được khớp đầu cuối.
- Bản ghi `verdict_lop.v1` tại `$TMPDIR/dac_ta-3.json`, SHA-256 `acc85ec31b92b3eb3b8932d24a102a7cde2ac7a5f6dfcac8ae75978dc4e1b2ed`.
- Đã dọn cây thử. Không sửa kho, không push, không ghi GitHub.

## D. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required`, diff mã chạm `.github/workflows/ci.yml`.

Dừng tại bước 2. `_phan_loai_windows` trả `required` trên cả commit đặc tả và cây mã dựng thử.

**Windows `required`. Full mutant audit `required` cho diff mã theo M9.** `_cham_m9` trả `False` trên riêng diff đặc tả và `True` trên diff mã.

Đề nghị xử lý ba P3 theo bảng lớp trước khi đóng băng. Chưa có miễn P3 neo SHA. Phần logic thực thi trong phạm vi cam kết chưa có finding cần thay đổi.

KET_LUAN: changes_requested