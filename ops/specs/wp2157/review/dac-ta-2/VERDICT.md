## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 tại `a015f5eabb98e044870a2119390b4645edccb102`. Đối chiếu trên r2 tại `39cdfa71d1ed24dd35906bb888b74dab96d8e47a`.

| Finding | Phân loại | Bằng chứng tự đo trên r2 |
|---|---|---|
| G01 · P2 | **ĐÃ VÁ THẬT** | 25/25 ca A2 rc 0, 21/21 đột biến `GIET` đúng đích. Gán riêng `launcher=sai` hoặc `che_do=sai` vẫn qua `t2151c`. Đổi đồng thời hai `if:` vẫn qua `t2151b` nhưng bị `y12`, `y13` bắt. S:108 đã giới hạn đúng lời khai. |
| G02 · P3 | **VÁ HỜ** | Đã mô tả đúng ngoại lệ lỗi nội bộ trên push. Tuy nhiên, chú thích mới P:71 vẫn sai với diff đo được có đường dẫn chứa `\`. Fixture Git thật cho `cu_do=do_duoc`, `day_du/chay`. |
| G03 · P3 | **VÁ SINH LỖI MỚI** | Đã bổ sung mốc cắt, danh sách run và sửa khoảng thời gian. Tính lại 30 giá trị thành công cho trung vị **639,5 giây**, khác 658 giây tại S:68. |

**Kết quả lượt 2: 0 P0, 0 P1, 0 P2, 2 P3 còn mở.** Chưa tìm thấy phản chứng khiến hai bước nghỉ và `gate` vẫn xanh trong phạm vi lời hứa của packet. Tôi đề nghị sửa hai sai lệch có thể tái hiện trước khi đóng băng đặc tả.

## A. Bảng finding

Quy ước S là `ops/specs/wp2157-r2.md`, P là `ops/specs/wp2157/ban-ma.patch`, C là `ops/ci_duong_nhanh.py` sau áp patch, D là `ops/specs/wp2157/so-lieu.tsv`.

| Mã | Mức | `class_slug` | Tệp:dòng | Sai gì và phép đo tái hiện | Cách vá theo lớp |
|---|---|---|---|---|---|
| G02 | P3 | `mo-ta-phan-loai-va-buoc-chay` | P:71 · C:144,157–166,431–445 · S:97–98 | Chú thích mới khẳng định diff đo được, khác rỗng và ngoài tập thì `bo_qua`. Tạo duy nhất tệp có tên `odd\name` trên Linux, chạy `main` với merge ref thật. Git đo được diff, nhưng `_duong_dan_sach` từ chối và output là `chay`. | Thêm điều kiện mọi đường dẫn đều hợp lệ vào chú thích và hàng `bo_qua` của bảng. Giữ ngoại lệ đường dẫn lạ. Cập nhật lại hash patch và tree dựng thử. |
| G03 | P3 | `mau-do-ci-thieu-moc` | S:68 · D:4–39 | Hai phần tử thứ 15 và 16 của mẫu thành công đã sắp xếp là 621 và 658. `statistics.median` trả 639,5. Hai giá trị này đều được xác nhận bằng REST. | Ghi trung vị 639,5 giây hoặc 640 giây nếu làm tròn. Dẫn xuất các số tổng hợp từ cùng một phép tính trên TSV. |

Hai biểu hiện vẫn thuộc các lớp cũ, giữ nguyên ID theo ADR-0069 Q5. Không phát sinh lớp mới.

### Phản chứng G02

Đầu ra thực tế của fixture Git chỉ thêm một đường dẫn chứa dấu gạch chéo ngược:

```text
DUONG_NHANH: DAY_DU vi diff co 1 tep ngoai allowlist: 'odd\\name'
che_do=day_du
LAUNCHER: chay (diff rong / KHONG DO DUOC / duong dan la => fail-closed)
launcher=chay
```

Dòng `BONG_PHAN_LOAI` của cùng lượt ghi `cu_do=do_duoc`.

Hành vi thực thi an toàn. Sai lệch nằm ở điều kiện mô tả.

### Phép đo G03

```python
import statistics
from pathlib import Path

rows = Path("ops/specs/wp2157/so-lieu.tsv").read_text().splitlines()
seconds = sorted(
    int(row.split("\t")[-1])
    for row in rows
    if row.startswith("push\t") and row.split("\t")[-2] == "success"
)
print(len(seconds), seconds[14:16], statistics.median(seconds))
```

Kết quả `30 [621, 658] 639.5`.

Đọc ngược REST của [run 51729758372](https://github.com/ducthangho/tra-luat/actions/runs/51729758372) và [run 51961724235](https://github.com/ducthangho/tra-luat/actions/runs/51961724235) xác nhận lần lượt 621 và 658 giây.

## B. Bảng lớp

| `class_slug` | Finding và biểu hiện | Mức mở | Nguồn | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|---|
| `nghiem-thu-lenh-va-do-phu` | G01 · lời khai độ phủ | Đóng | wp2151 lượt 1–4, wp2157 lượt 1 | Đối chiếu từng đột biến với ca đích và thử các biến thể ngoài bảng. R2 đã đạt phạm vi khai báo. |
| `mo-ta-phan-loai-va-buoc-chay` | G02 · điều kiện bỏ qua còn thiếu | P3 | wp2157 lượt 1–2 | Đồng bộ bảng và chú thích với hàm. Kiểm lại diff sạch, diff đường dẫn lạ, lỗi nội bộ và điều kiện chạy bước. |
| `mau-do-ci-thieu-moc` | G03 · trung vị sai | P3 | wp2157 lượt 1–2 | Tính lại toàn bộ bảng từ TSV và so với dữ liệu gốc. |

- Ba lớp được đối chiếu, một lớp đóng, hai lớp mở với hai biểu hiện còn lại.
- Tỷ lệ hội tụ theo §12 là **1/3 = 33,3%**. Đây là chuyển tiếp đầu tiên của wp2157, chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.
- G02 và G03 có hai lần xuất hiện tại wp2157. Chưa chạm lần thứ ba.
- `k2-nhan-dispatch-thay-pr` vẫn được chuyển sang #2156. Không ghi nhận đã vá K2.
- Các lớp kế thừa về neo đột biến, index A1, nối dây launcher và thẩm quyền miễn chưa thấy hồi quy.

## C. Bằng chứng và giới hạn

### 1. Định danh và tính toàn vẹn

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2157-r1-spec` |
| `reviewed_sha` | `39cdfa71d1ed24dd35906bb888b74dab96d8e47a` |
| Tree đặc tả | `489f46c1324cefcf6ea398904446a0d11c4ab1f5` |
| Base, `origin/master` | `a62219acf95f7f60efe40d9696d8965aea2927a8` |
| Revision / generation | 2 / 1 |
| SHA-256 đặc tả | `c72e039effcb24549bb28eba4ca61a8970d24d9773b908340220b73dd1ee02e2` |
| SHA-256 patch | `91658802e7f0f3552a8973f3b61e742d35dfdc3d610bb96515b8f6287c321fd3` |
| Tree sau áp patch | `ad679d025e61be5ad6e1761215cb41c92c70fb1b` |
| Review Class | `sensitive` |

`git apply --check`, `git apply --check --index`, `git apply --index`, `git write-tree`, `git diff --cached --check` và kiểm tra áp ngược đều rc 0.

| Tệp | Thêm | Xóa | Classifier |
|---|---:|---:|---|
| `.github/workflows/ci.yml` | 22 | 0 | sensitive |
| `ops/ci_duong_nhanh.py` | 24 | 1 | sensitive |
| `ops/ci_duong_nhanh_test.py` | 112 | 16 | sensitive |
| **Tổng** | **158** | **17** | **sensitive** |

Đúng write set và trần ADR-0053. Ba tệp khớp từng byte với cây `tG`.

Patch r1 trùng wp2151 r4. `diff -u` hai patch trả rc 1 đúng kỳ vọng, có một dòng chú thích và dòng metadata `index` thay đổi. So trực tiếp hai tree chỉ đổi chú thích C:144. Tree r1 dựng lại đúng `c69623aa70d83d776d5e973b3bcab7604470673b`.

### 2. Quét lời hứa và các đường nghỉ

| Tình huống | Kết quả |
|---|---|
| Sửa, xóa, đổi tên, đổi mode, diff hỗn hợp có đường dẫn lạ trên từng tệp kích hoạt | 15/15 `day_du/chay` |
| Master đổi tên thành `launcher_test.py`, PR sửa tên cũ | Hợp diff chứa cả hai tên, `day_du/chay` |
| Thiếu SHA | `day_du/chay` |
| Đường dẫn xuống dòng, chứa `\` | `day_du/chay` |
| Unicode hoặc byte UTF-8 lỗi ngoài tập | `day_du/bo_qua` |
| PR diff rỗng | `duong_nhanh/chay`, hai bước nghỉ |
| PR chỉ thêm hồ sơ hợp lệ | `duong_nhanh/bo_qua` |
| PR nhánh khác chỉ thêm hồ sơ | `duong_nhanh/chay`, hai bước nghỉ |
| Push bình thường của packet | `day_du/bo_qua`, `packet_loop=chay` |
| Ép lỗi nội bộ trên push và PR | rc 0, `day_du/chay` |
| PR thường, output vắng | Có Ubuntu, fallback `day_du` |
| PR nhãn `windows`, output vắng hoặc `day_du` | Ubuntu và Windows |
| Dispatch `windows-only` | Chỉ Windows khi chạy đầy đủ, Ubuntu khi đường nhanh |

Hai bước mới đứng cuối `gate`, vị trí 37–38, cùng điều kiện, không có `continue-on-error`.

Không thấy nhánh phân loại riêng cho fork. Toàn job `chuan-bi` thất bại khiến job phụ thuộc thiếu kết quả thành công. Chưa chạy fork hoặc gây hỏng job thật trên GitHub.

Bảng `gioi_han_da_biet` phù hợp cơ chế K2 đã đọc. `_kiem_ci` chọn run mới nhất theo workflow, repository và head. K2b có nhánh tính lại khi thiếu G5 đầy đủ. Tôi không yêu cầu packet này sửa cơ chế chọn run.

### 3. Nghiệm thu A1–A5

| Tiêu chí | Kết quả tự đo |
|---|---|
| A1 | Tree khớp. Bốn đối chứng thêm, xóa, sửa nội dung, đổi mode đều làm tree khác. |
| A2 | 25/25 ca tập trung xanh. 765 neo dựng được, 765 tên phân biệt, 21/21 đột biến đúng bảng bị giết đúng đích. |
| A3 | Đếm lại B có 151 ca và 745 đột biến, cây vá có 154 và 765. `t93`, `t94b` rc 0. Chưa chạy bộ đầy đủ. |
| A4 | Fixture packet sinh đúng dòng `LAUNCHER: chay vi diff cham '.github/workflows/ci.yml'`. Registry có 506 ca. Hàm tổng kết tạo đúng `504/504` cùng hậu tố. |
| A5 | Fixture push sinh đúng dòng `LAUNCHER: bo_qua vi push`. `packet_loop=chay`, chế độ đầy đủ phù hợp yêu cầu các job chạy. Chưa có merge thật. |

Không tìm thấy tiêu chí vốn không thể đỏ.

Log Ubuntu [run 52410162202](https://github.com/ducthangho/tra-luat/actions/runs/52410162202) xác nhận đúng hai ca bỏ qua `t62`, `r484`. Run lịch sử có 500 ca, khác registry 506 tại mốc hiện hành. S:178–179 phân biệt đúng hai dữ kiện này.

### 4. Kiểm lại bảng số đo

| Phép đo | Kết quả |
|---|---|
| PR chạm launcher tới `82cec991`, theo first-parent | 15 |
| Tính thêm #2148 | 16 |
| Run push mẫu 1 | 36, khớp danh sách REST |
| Bước chung Ubuntu | 30 xanh, 4 đỏ, 2 hủy |
| Khoảng thời gian 30 bước xanh | 501–792 giây |
| Trung vị | **639,5 giây, lệch S:68** |
| Mẫu 2 | 18 run, gồm 16 xanh, 1 đỏ, 1 hủy |
| Thời điểm `gate` xong trong 16 run xanh | 16,9–36,2 phút |
| Thời điểm cả run xong | 38,7–110,0 phút |
| 300 run `ci.yml` | 7 dispatch, 4 hủy, 3 đỏ, 0 xanh |
| 100 PR gần nhất | 6 đích khác master |

Phép cộng 792 giây vẫn đúng trên cả 16 run xanh. Biên nhỏ nhất thuộc #1880. Đọc thời điểm chưa làm tròn của [run 51539092678](https://github.com/ducthangho/tra-luat/actions/runs/51539092678) cho phần dư **5 giây**. Dự báo không tăng thời gian chờ có cơ sở trong mẫu, nhưng biên rất hẹp.

Đọc thêm [run 52035467262](https://github.com/ducthangho/tra-luat/actions/runs/52035467262), [51973627423](https://github.com/ducthangho/tra-luat/actions/runs/51973627423), [52440910898](https://github.com/ducthangho/tra-luat/actions/runs/52440910898) và [52481766803](https://github.com/ducthangho/tra-luat/actions/runs/52481766803) cho kết quả khớp TSV.

Ruleset master đọc được sáu context bắt buộc, gồm `gate (ubuntu-latest)`.

### 5. Lời miễn và sổ xét lại

[Issue #2157](https://github.com/ducthangho/tra-luat/issues/2157) chứa đúng câu miễn được trích. S:35–46 tách đúng phạm vi chính sách với từng dòng miễn neo SHA.

Thử bộ đọc của `packet_loop.py` bằng comment giả lập cho kết quả sau.

- Câu miễn chung không miễn K6, K7 hoặc D2.
- Hai dòng đúng H được nhận cho Windows và full mutant audit.
- `mien_cong` đúng M được nhận cho D2 trên M, không nhận trên H.

Chưa có căn cứ ghi `owner_waived` cho H hoặc M tương lai.

[Sổ xét lại lượt 1](https://github.com/ducthangho/tra-luat/issues/2157#issuecomment-8184514776) **đạt ADR-0067 và ADR-0069 Q6**. Đã kiểm toàn thân comment, đúng một khối YAML, 12 khóa, kiểu dữ liệu, nháy kép của SHA và hash, vai `review`, đủ E1–E5, slug và lượt khớp.

`created_at == updated_at == 2026-12-29T11:50:43Z`, sau verdict lượt 1 lúc `11:47:59Z`. Không thấy comment bác.

### 6. Trạng thái phép kiểm

Môi trường Linux, Git 2.43.0, Python 3.12.3, PyYAML 6.0.5, jsonschema 4.26.0, actionlint 1.7.7, ShellCheck 0.12.0, Ruff 0.17.8.

| Trạng thái | Lệnh hoặc phép đo | Bằng chứng |
|---|---|---|
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | 25 ca A2 và `t93`, `t94b`, từng ca rc 0 |
| `passed` | Dựng `DOT_BIEN`, chạy `chay_mot_dot_bien` | 765 neo, 21/21 mục A2 `GIET` |
| `passed` | `actionlint .github/workflows/ci.yml` | rc 0 |
| `passed` | `ops/lease_publish_test.py --chi-ca=` với `t161_`, `t162_`, `t33_` | Mỗi lệnh rc 0, 1/1 đạt |
| `passed` | `kiem()` và `loi_ruff_ci()` | `([],44,44)` và `([],3)` |
| `passed` | Phản chứng `env -u` | Bộ đọc Ruff từ chối bước 38 |
| `passed` | Launcher `--lap-ca` cho `t152`, `r1474` | Mỗi ca rc 0, 1/1 |
| `passed` | `ruff check --no-cache --select F` hai tệp Python sửa | rc 0 |
| `passed` | `packet_loop.py kiem-verdict` | Bốn bản ghi wp2151 và hai bản ghi wp2157 hợp lệ, rc 0 |
| `failed` | Đối chiếu G02, G03 | Hai sai lệch nêu ở bảng finding |
| `failed` | Ruff trên `scripts/tl.py` | rc 1, 12 F821, tệp không đổi |
| `skipped` | Launcher `t62`, `r484` | rc 0, mỗi ca 0/1 chạy, đúng giới hạn nền |
| `not_run` | Toàn lệnh `ci_dang_ky_test.py`, bộ nặng A3, toàn bộ launcher, Windows, full mutant audit | Theo giới hạn review |
| `not_measured` | A4 và A5 thật, thời lượng 558 giây của lần chạy trước | Chưa có T và M thật, không chạy lại bộ launcher |

Bốn đột biến phụ `t20zo` ban đầu gặp lỗi quyền socket Unix. Chạy lại riêng trong môi trường được phép đều trả `GIET`.

### 7. Danh tính và checkout

- Reviewer `openai_codex / codex_cli / machine`.
- Run `e688383808ed427f937c14bc0560bb82`.
- Model và effort phục vụ theo receipt cuối run chưa đo được.
- Sandbox `workspace-write`, checkout được giao chỉ dùng để đọc.
- HEAD, tree, index, hash tập tệp tracked và hiện vật ignored quan sát được khớp đầu cuối. Không sửa kho, không push, không ghi GitHub.
- Bản ghi `verdict_lop.v1` đã kiểm hợp lệ tại `$TMPDIR/dac_ta-2.json`. Đã dọn cây thử 153 MB.

## D. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required`, diff mã chạm `.github/workflows/ci.yml`.

Dừng tại bước 2. `_phan_loai_windows` trả `required` trên cả commit đặc tả và cây mã dựng thử.

**Windows `required`. Full mutant audit `required` cho diff mã theo M9.** `_cham_m9` trả `False` trên riêng diff đặc tả và `True` trên diff mã.

Đề nghị sửa G02 và G03. Cả hai đều là P3 có bằng chứng tái hiện, chưa có miễn neo SHA. Không cần thay đổi logic thực thi để xử lý hai finding này.

KET_LUAN: changes_requested