| Finding kế thừa từ wp2151 | `class_slug` | Kết quả đối chiếu wp2157 r1 | Bằng chứng tự đo |
|---|---|---|---|
| F02 | `k2-nhan-dispatch-thay-pr` | **Không còn là finding trong phạm vi mới** | S:85–87,124–134 giới hạn lời hứa vào lượt PR của chính nó. Kiểm mã `_kiem_ci` xác nhận K2 vẫn chọn run theo head. Khe này được chuyển sang #2156, chưa được vá. |
| F06 | `nghiem-thu-lenh-va-do-phu` | **Còn tái diễn — G01** | Đổi đồng thời hai `if:` cho `t2151b` rc 0, `y12` và `y13` rc 3, đúng lời khai mới. Tuy nhiên, ghi sai riêng `launcher` hoặc `che_do` vẫn qua `t2151c`. |
| F07 | `so-xet-lai-khong-dung-khuon-q6` | **Sổ chọn tách mới đạt** | Đọc toàn thân comment `8183849100`, đúng một khối YAML, 12 khóa, SHA và băm đặc tả r4 khớp, `created_at == updated_at`. Hai comment cũ vẫn sai khuôn, không tính là đã phục hồi neo lịch sử. |

# Review đặc tả wp2157 r1 — lượt 1

**Kết luận đề nghị sửa.** Có 1 P2 và 2 P3. Chưa tìm thấy phản chứng khiến cả hai bước nghỉ mà `gate` vẫn xanh trong chính lượt PR vào master có diff chạm tập kích hoạt, với workflow đã vá.

## A. Bảng finding

Quy ước S là `ops/specs/wp2157-r1.md`, P là `ops/specs/wp2157/ban-ma.patch`, C là `ops/ci_duong_nhanh.py`, T là `ops/ci_duong_nhanh_test.py`. Dòng C và T tính sau khi áp patch.

| Mã | Mức | `class_slug` | Tệp:dòng | Sai gì và phép đo tái hiện | Cách vá theo lớp |
|---|---|---|---|---|---|
| G01 | **P2** | `nghiem-thu-lenh-va-do-phu` | S:111,143 · T:5815–5819 | `t2151c` chỉ kiểm kết quả chạy/nghỉ, chưa kiểm đúng từng giá trị output như đặc tả ghi. Cho `main` ghi `launcher=sai` riêng khi diff chứa `launcher_test.py`, cả 25 ca A2 vẫn rc 0. Thay riêng `che_do=sai`, `t2151c` cũng rc 0. | Sửa lời khai thành kiểm kết quả phối hợp của hai output. Nếu giữ cam kết kiểm chính xác từng giá trị thì phải sửa ca và thêm phản chứng cho từng output trong revision mới. |
| G02 | P3 | `mo-ta-phan-loai-va-buoc-chay` | S:95–103,186 · P:71,81–86,104–109 · C:144,431–445,1207–1215 | Bảng ghi `push → bo_qua` thiếu ngoại lệ lỗi nội bộ. Ép `phan_loai` ném `RuntimeError` trên push cho rc 0, `day_du/chay`. Chú thích `Chi push nghi` cũng sai với PR sạch ngoài tập và lượt đường nhanh. `launcher-windows.yml` có bộ lọc đường dẫn nên không đo mọi push. | Phân biệt giá trị hàm phân loại, output cuối của `main` và điều kiện chạy bước. Ghi rõ ngoại lệ lỗi nội bộ, output vắng và giới hạn bộ lọc push. |
| G03 | P3 | `mau-do-ci-thieu-moc` | S:60–73,218 | Mẫu lịch sử thiếu mốc cắt và danh sách run. Từ 00:00 UTC ngày 23/12 đến B có **16** PR chạm launcher, trước #2148 có 15. Trong 30 bước Ubuntu thành công của các push từ ngày ấy, thời gian là **501–792 giây**, vượt khoảng 501–702 ghi trong bảng. | Neo từng mẫu bằng thời điểm UTC, tập PR/run, tiêu chí loại và cách làm tròn. Giữ `3/14` làm mốc so sánh khi công bố đúng tập 14 PR đã chọn. |

### G01 — Phản chứng chạy được

Trong cây tạm, chèn riêng từng biến thể ngay trước dòng in `ly_do_la` của `main`, sau khi đã tính kết quả phân loại.

```python
if doi and doi[0] and ".claude/dev/launcher_test.py" in doi[0]:
    la = "sai"
```

Biến thể thứ hai thay phép gán trên bằng `che_do = "sai"`.

| Biến thể | Output thật đọc từ `GITHUB_OUTPUT` | `t2151c` | Các ca A2 khác |
|---|---|---:|---|
| Nguyên bản | `day_du/chay` | 0 | 24/24 rc 0 |
| Sai `launcher` | `day_du/sai` | **0** | 24/24 rc 0 |
| Sai `che_do` | `sai/chay` | **0** | Chưa chạy lại 24 ca còn lại cho biến thể này |

Nguyên nhân nằm ở T:5819.

```python
return kv["launcher"] != "bo_qua" and kv["che_do"] != "duong_nhanh"
```

Cả hai giá trị sai vẫn thỏa biểu thức. G01 là lỗi mô tả độ phủ nghiệm thu. Bản vá nguyên trạng chưa biểu hiện lỗi output này trong các phép đo của tôi.

Vì chủ kho đã duyệt dùng lại nguyên patch r4, phương án sửa ít ảnh hưởng nhất là chỉnh S:111 cho đúng phạm vi phép đo.

## B. Bảng lớp theo ADR-0068

Nguồn kế thừa là wp2151 lượt 4 tại `15126a59260358a07f76429dceac35541b200077`. Nguồn lượt hiện tại là wp2157 r1 tại `a015f5eabb98e044870a2119390b4645edccb102`.

| `class_slug` | Finding | Mức mở | Phép kiểm đóng lớp |
|---|---|---|---|
| `nghiem-thu-lenh-va-do-phu` | G01 | P2 | Đối chiếu toàn bộ lời khai về trách nhiệm từng ca với các phản chứng output, điều kiện, lệnh và môi trường. |
| `mo-ta-phan-loai-va-buoc-chay` | G02 | P3 | Đối chiếu bảng sự kiện và chú thích với kết quả hàm, `main`, output vắng và YAML thật. |
| `mau-do-ci-thieu-moc` | G03 | P3 | Tính lại đúng các số trong bảng từ cùng mốc thời gian và cùng danh sách run. |

**3 lớp mở, 3 finding.** Lớp G01 đã mang sang hai lần xuất hiện theo ADR-0069 Q3. Lượt này là lần thứ ba theo cách đếm kế thừa, cần mục sổ `xet_lai_cach_lam` mới trước khi tiếp tục vá.

Không tính tỷ lệ đóng lớp giữa hai packet như một chuyển tiếp review liên tiếp. Việc chuyển K2 sang #2156 không được tính là đã vá thật F02.

## C. Bằng chứng đo

### 1. Đúng đối tượng và bản vá

| Thuộc tính | Kết quả |
|---|---|
| Repository | `https://github.com/ducthangho/tra-luat` |
| Branch | `ops/wp2157-r1-spec` |
| `reviewed_sha` | `a015f5eabb98e044870a2119390b4645edccb102` |
| Tree đặc tả | `b3def48e530dd829ddc85f563283b0af3d1f125c` |
| Base và `origin/master` | `a62219acf95f7f60efe40d9696d8965aea2927a8` |
| Revision / generation | 1 / 1 |
| SHA-256 đặc tả | `c9e139fc2b63c7528c3920077d89f64ea25ba330b98a0e2f9a353adfafc2c71b` |
| SHA-256 patch | `476072358678cd05a0a3c9f9b98001fdcc8ff7c3eb869888045ad456373fded8` |
| Tree sau áp patch | `c69623aa70d83d776d5e973b3bcab7604470673b` |

`git apply --check`, `git apply --check --index`, `git apply --index`, `git write-tree`, `git diff --cached --check` và `git apply --reverse --check` đều rc 0 sau khi làm mới index tạm.

Patch wp2151 r4 và wp2157 r1 trùng từng byte. Ba tệp dựng lại cũng trùng từng byte với cây `tG`.

| Tệp | Thêm | Xóa | Classifier |
|---|---:|---:|---|
| `.github/workflows/ci.yml` | 22 | 0 | `sensitive` |
| `ops/ci_duong_nhanh.py` | 24 | 1 | `sensitive` |
| `ops/ci_duong_nhanh_test.py` | 112 | 16 | `sensitive` |
| **Tổng** | **158** | **17** | **`sensitive`** |

Đúng write set, trong trần 6 tệp và 450 dòng thêm của ADR-0053.

### 2. Quét lời hứa và các đường nghỉ

Đã dựng fixture Git bằng object và index tạm ngoài checkout, dùng classifier thật.

| Tình huống | Kết quả |
|---|---|
| Sửa, xóa, đổi tên ra ngoài tập, đổi mode từng tệp kích hoạt | Cả 12 trường hợp đều `day_du/chay` |
| Master đổi tên đường dẫn cũ thành `launcher_test.py`, PR sửa tên cũ | `day_du/chay` |
| Thiếu SHA, diff không đo được | `day_du/chay` |
| Đường dẫn xuống dòng hoặc chứa `\` | `day_du/chay` |
| Unicode và byte UTF-8 lỗi ngoài tập | `day_du/bo_qua` |
| Các đường dẫn trên đi cùng tệp kích hoạt | `day_du/chay` |
| PR vào master, diff rỗng hợp lệ | `duong_nhanh/chay`, hai bước nghỉ |
| PR vào master chỉ đổi hồ sơ | `duong_nhanh/bo_qua` |
| PR vào nhánh khác, diff mã | `day_du/chay` |
| PR vào nhánh khác hoặc dispatch chỉ đổi hồ sơ | `duong_nhanh/chay`, hai bước nghỉ |
| Push bình thường của diff packet | `day_du/bo_qua` |
| Push gặp lỗi nội bộ | `day_du/chay`, G02 |
| PR thường, output vắng | Ma trận Ubuntu, fallback `day_du`, điều kiện cho chạy |
| PR có nhãn `windows`, output vắng hoặc `day_du` | Ma trận Ubuntu và Windows |
| Dispatch `windows-only`, `day_du` | Chỉ Windows |
| Dispatch `windows-only`, `duong_nhanh` | Ubuntu do thứ tự ưu tiên biểu thức |
| Fork | Không có nhánh phân loại riêng theo fork. Chưa chạy fork thật |
| Toàn job `chuan-bi` thất bại | `gate` phụ thuộc `chuan-bi`, không có bằng chứng `gate` thành công |

Hai bước mới đứng thứ 37 và 38, cùng điều kiện, không có `continue-on-error`. Điều kiện fail-closed cho output vắng phù hợp lời hứa của packet.

Bảng `gioi_han_da_biet` phù hợp cơ chế chọn run đã đọc. K2b tính lại khi thiếu G5 đầy đủ theo các điều kiện hiện hành. Tôi không yêu cầu packet này sửa K2.

### 3. Test tập trung và đột biến

Môi trường Linux, Git 2.43.0, Python 3.12.3, PyYAML 6.0.5, jsonschema 4.26.0, actionlint 1.7.7, ShellCheck 0.12.0 và Ruff 0.17.8.

| Trạng thái | Lệnh hoặc phép đo | Bằng chứng |
|---|---|---|
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | 25/25 ca A2, gồm 17 ca `y*`, từng ca rc 0 |
| `passed` | Dựng từng phép biến đổi `DOT_BIEN` | 765 neo, 0 hỏng, 765 tên phân biệt |
| `passed` | `chay_mot_dot_bien` | 21/21 đột biến A2 trả `GIET` đúng tập ca đích |
| `passed` | `actionlint .github/workflows/ci.yml` | rc 0, có ShellCheck |
| `passed` | `ops/lease_publish_test.py --chi-ca=` với `t161_`, `t162_`, `t33_` | Mỗi lệnh rc 0, 1/1 đạt |
| `passed` | `kiem()` và `loi_ruff_ci()` | `([], 44, 44)` và `([], 3)` |
| `passed` | Phản chứng thêm `env -u` vào lệnh launcher | Bộ đọc Ruff từ chối đúng bước 38 |
| `passed` | `t93`, `t94b` | Từng ca rc 0 |
| `passed` | Launcher `--lap-ca` cho `t152`, `r1474` | Từng ca rc 0, 1/1 |
| `passed` | `ruff check --no-cache --select F` hai tệp Python sửa | rc 0 |
| `passed` | `packet_loop.py kiem-verdict` | Bốn bản ghi lịch sử và bản ghi lượt này đều rc 0 |
| `failed` | Phản chứng G01 | Output sai vẫn qua ca kiểm |
| `failed` | Ruff trên `scripts/tl.py` | rc 1, 12 F821, tệp không đổi |
| `skipped` | Launcher `t62`, `r484` | rc 0 nhưng mỗi ca 0/1 chạy, đúng giới hạn Windows |
| `not_measured` | `.claude/dev/ci_dang_ky_test.py` toàn lệnh | Đã in `44/44`, `RUFF CI: 3/3`. Tôi dừng phần đột biến phụ kéo dài, rc 130 |
| `not_run` | Bộ nặng A3, toàn bộ launcher, Windows, full mutant audit | Theo giới hạn review |
| `not_measured` | Canary PR A4, CI hậu merge A5 thật | Chưa có T và M thật |

Bốn đột biến phụ dùng socket Unix ban đầu gặp lỗi quyền sandbox. Chạy lại riêng trong môi trường được phép, cả bốn trả `GIET`.

**Đối chiếu trách nhiệm ca**

| Biến thể | `t2151b` | `y12` | `y13` |
|---|---:|---:|---:|
| Đổi đồng thời hai `if:` | 0 | 3 | 3 |
| Đổi `shell: bash` thành `shell: sh` | 0 | 0 | 3 |

`t2151a`, `t2151b`, `y12` và `y13` phù hợp mô tả mới. `t2151c` còn G01.

### 4. Đánh giá A1–A5

| Tiêu chí | Nhận xét |
|---|---|
| A1 | Tree dựng thử khớp. Đã dùng đúng index tạm. Chưa có T thật để kết luận nghiệm thu. |
| A2 | 21 đột biến đều bị giết đúng đích. Còn G01 và thiếu rc 0 của toàn lệnh đăng ký. |
| A3 | Đếm lại B có 151 ca và 745 đột biến, cây vá có 154 và 765. Marker và đường bỏ đột biến được kiểm bằng `t93`, `t94b`. |
| A4 | Diff packet sinh đúng `LAUNCHER: chay vi diff cham '.github/workflows/ci.yml'`. Registry có 506 ca. Hàm tổng kết sinh đúng `504/504` cùng hậu tố đã ghi. |
| A5 | Push bình thường sinh đúng dòng `bo_qua`. Fixture provenance có 38 bước, hai bước cuối nghỉ cho `passed` với 36 bước chạy. Bỏ hẳn hai bước cho `not_measured`. |

Chưa thấy tiêu chí nào vốn không thể đỏ. G01 cho thấy một khẳng định về độ phủ rộng hơn phép đo. Tôi không xác nhận lại thời lượng 558 giây của lần chạy launcher trước.

### 5. Kiểm lại số liệu GitHub

Đã đọc GitHub bằng các thao tác chỉ đọc.

- Bốn run [51688486209](https://github.com/ducthangho/tra-luat/actions/runs/51688486209), [51973627423](https://github.com/ducthangho/tra-luat/actions/runs/51973627423), [52429116601](https://github.com/ducthangho/tra-luat/actions/runs/52429116601), [52440910898](https://github.com/ducthangho/tra-luat/actions/runs/52440910898) đều có job Ubuntu đỏ. Hai run cuối cùng đỏ `r1122` với cùng biểu hiện.
- Log [52410162202](https://github.com/ducthangho/tra-luat/actions/runs/52410162202) xác nhận đúng hai ca bỏ qua `t62`, `r484`.
- 300 run `ci.yml` gần nhất có 7 dispatch, 4 hủy, 3 đỏ, 0 xanh. Khớp S:134.
- 100 PR gần nhất có 6 PR đích khác master. Khớp S:105.
- Ruleset master có `gate (ubuntu-latest)` trong sáu context bắt buộc. `CHECK_BAT_BUOC` của K2 chứa năm context thuộc `ci.yml`.

Phép đo tái hiện G03 dùng `git log --first-parent --since=2026-12-23T00:00:00Z` trên hai tệp launcher. Đã kiểm thêm diff ba chấm của từng PR.

| Mốc | Số PR |
|---|---:|
| Đến `82cec991191d436ff5d2133abd31df8851af2cf5`, trước #2148 | 15 |
| Đến B, gồm #2148 | 16 |
| Bắt đầu từ 11:23:10 UTC ngày 23/12, trước #2148 | 14 |

Có thể tái tạo 14 bằng một cửa sổ hẹp hơn, loại #1829. Đặc tả chưa ghi cửa sổ đó.

Trong 36 bước test chung Ubuntu của các run push từ 00:00 UTC ngày 23/12, tôi đo được 30 thành công, 4 thất bại, 2 hủy. Khoảng của 30 bước thành công là 501–792 giây. Sáu PR xanh gần nhất thuộc nhóm chạm launcher cho `gate` kết thúc sau 19,73–29,87 phút và cả run sau 47,03–106,55 phút. Nhận định về khả năng hấp thụ thời gian tăng thêm vẫn hợp lý trong mẫu này.

### 6. Lời miễn và sổ chọn tách

[Issue #2157](https://github.com/ducthangho/tra-luat/issues/2157) chứa đúng câu miễn được trích. S:35–46 tách đúng phạm vi chính sách và dòng miễn neo SHA.

Đã thử bộ đọc với comment giả lập của chủ kho.

| Dữ liệu | Kết quả |
|---|---|
| Chỉ câu miễn chung | Không miễn K6, K7 hay D2 |
| Hai dòng miễn đúng H | Nhận K6 và K7 |
| `mien_cong` đúng M | Nhận D2 trên M, không nhận trên H |
| Sai tác giả | Không cấp miễn |

Chưa có căn cứ ghi `owner_waived` cho H hoặc M tương lai.

[Sổ chọn tách](https://github.com/ducthangho/tra-luat/issues/2151#issuecomment-8183849100) đạt khuôn ADR-0067 và ADR-0069 Q3 mục 2. Comment có `loai: khac`, đủ 12 khóa, đúng r4, đúng SHA và SHA-256, đủ E1–E5, không có chữ ký nằm ngoài khối, không thấy dòng bác. Hai tỷ lệ đóng lớp `1/3` và `0/2` khớp lịch sử.

Sổ này ghi quyết định tách. Nó không thay thế sổ `xet_lai_cach_lam` của lượt 3 cũ.

### 7. Danh tính và tính toàn vẹn

- Reviewer `openai_codex / codex_cli / machine`, run `bbdd3acd4b8a4d15bd56e54e63a6c8b3`.
- Model và effort phục vụ theo receipt cuối run chưa đo được.
- Sandbox `workspace-write`. Checkout được giao chỉ dùng để đọc.
- HEAD, tree, diff, index và băm tập tệp ignored đầu cuối khớp. Không sửa kho, không push, không ghi GitHub.
- Bản ghi `verdict_lop.v1` đã kiểm hợp lệ và lưu tại `$TMPDIR/dac_ta-1.json`. Cây thử riêng đã được dọn.

## D. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required`, bản vá chạm `.github/workflows/ci.yml`.

Dừng tại bước 2. `_phan_loai_windows` trả `required` trên cả commit đặc tả và cây mã dựng thử.

**Windows `required`. Full mutant audit `required` cho diff mã theo M9.** `_cham_m9` trả `False` cho riêng diff đặc tả và `True` cho diff mã.

Chưa đủ điều kiện approve đặc tả vì còn G01 mức P2. Cần xử lý checkpoint lớp kế thừa theo ADR-0069 trước vòng vá tiếp theo.

KET_LUAN: changes_requested