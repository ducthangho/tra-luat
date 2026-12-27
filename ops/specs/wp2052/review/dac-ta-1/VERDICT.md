# Verdict review đặc tả wp2052 r1

**Đề nghị sửa trước khi đóng băng.** Có 3 finding P2 và 2 finding P3 thuộc 3 lớp nguyên nhân. Không có P0 hoặc P1.

Cơ chế chạy song song khả thi trong write set một tệp. Bản thử đạt các phép kiểm nhắm đích. Những điểm cần sửa tập trung vào độ chính xác của hợp đồng nghiệm thu và phân biệt các đường thoát sớm.

## 1. Định danh phiên review

| Trường | Kết quả |
|---|---|
| Packet | `wp2052`, Issue #2052 |
| Revision / generation | 1 / 1 |
| Lượt | `dac_ta` 1 |
| `reviewed_sha` | `e50e047447675b82b7ce29f5460965af2cfab04b` |
| Tree | `9a8471b1f1a7081bc3f0a380da115264439222e9` |
| SHA-256 đặc tả | `f466aff4e693a8a7ffe25ff19ac58f8d32be70b4586bf9f1cd9f93e67727d509` |
| Mốc soạn | `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff` |
| Write set thi công | `.claude/dev/ci_dang_ky_test.py` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `70813835016c4700ad216885edd0c2a1` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt đang chạy |
| Môi trường | Linux x86_64, Python 3.13.18, sandbox `workspace-write`, thực hiện chỉ đọc |

`git rev-parse HEAD HEAD^{tree}`, `git log -1`, `git remote -v` và `sha256sum ops/specs/wp2052-r1.md` xác nhận đúng checkout, origin và đặc tả. Băm blob Git và tệp trên đĩa trùng nhau.

Đây là lượt đầu của packet mới. `doi_chieu` rỗng theo ADR-0069 Q5. Lịch sử lớp của hai packet trước vẫn được giữ.

## 2. Findings

### F01 · P2 · `child-case-inventory`

**A5 không kiểm được lời khai thêm đúng các ca mới.**

Vị trí `ops/specs/wp2052-r1.md:130,136,171` và `ops/specs/wp2052/do/so_nguyen_van.py:57–67,90,141–146`.

`dung_ca()` lấy mọi tên bắt đầu bằng `MOI`, yêu cầu danh sách đó không rỗng, rồi bỏ toàn bộ các dòng này trước khi so với B. Số tăng của tổng phản chứng cũng được tính từ chính danh sách vừa lấy.

Không có phép so với 46 tên kỳ vọng. Vì vậy, riêng T có thể thiếu một ca mới hoặc thay một tên mới bằng tên khác cùng tiền tố, giữ tổng tự khớp, mà điều kiện `phan_chung` vẫn nhận.

**Bằng chứng tự đo**

- `python3 -B` đọc `ca_wp2052`, `DOT_BIEN_WP2052` và log T1, đối chiếu độc lập tập tên sau khi đổi tiền tố tương ứng, rc 0.
- Kết quả `46 46 46 set()` — số kỳ vọng, số thực tế, số tên phân biệt và hiệu đối xứng. Cặp thử đúng.
- `git show -s --format='%h %b' 6bf044f`, rc 0, xác nhận tiền lệ ngay trong registry. Bỏ tên cuối từng cho kết quả 64/64 xanh. `.claude/dev/ci_dang_ky_test.py:3820–3827` còn ghi nguyên nhân này.
- `ops/specs/wp1963/review/dac-ta-1/VERDICT.md:54–59` ghi nhận tiến trình con từng trả rc 0 dù thiếu 36 dòng ca.

A3 vẫn có thể phát hiện tại CI của PR. Tuy nhiên A5 được chấm trước review mã và dòng 136 đang khai rộng hơn chính phép chấm. Đây là trường hợp **chỉ T sai tập ca**, nằm ngoài giới hạn hai lượt cùng chạy thiếu đã được chấp nhận.

**Đề nghị sửa:** Chọn một trong hai cách trước khi đóng băng. Hoặc so tập tên mới với tập kỳ vọng độc lập, hoặc giới hạn lời khai A5 vào việc giữ ca cũ và chỉ cho phép phần thêm mang đúng tiền tố, giao việc xác minh đủ 46 tên cho A3. Ca khóa cần phân biệt thiếu tên, đổi tên cùng tiền tố và đúng tập tên. Tránh ghim tổng số ca cũ vốn thay đổi theo WP1460.

### F02 · P2 · `sample-group-classification`

**Lời khai thiếu công cụ nào cũng dừng trước khi đo chưa đúng.**

Vị trí `ops/specs/wp2052-r1.md:133`, `ops/specs/wp2052/do/do.sh:23–30`, `.claude/hooks/pretooluse_guard_test.py:128–146,412–424,939`.

Tôi đối chiếu danh sách probe với các bộ thực sự được gọi. Có ít nhất một phụ thuộc trực tiếp bị bỏ sót là `diff`.

Ca `t14_co_khong_ton_tai_phan_biet_duoc_voi_bi_chan` tìm `diff` thật, gọi kiểm phiên bản và trả thất bại khi không tìm được. Ca này vẫn chạy trong chế độ nhẹ của packet.

**Bằng chứng tự đo**

`python3 -B` đọc khối probe dòng 23–27 và đối chiếu các lệnh trong bộ test, rc 0.

| Công cụ | Có trong probe trước đo | Bằng chứng sử dụng |
|---|---|---|
| `diff` | Không | `pretooluse_guard_test.py:417–424` |
| `sh` | Không | `ops/cloud_agent_creds_test.py:154` |
| `sleep` | Không | `ops/cloud_agent_creds_test.py:160` |
| `rg` | Không | G5 của `ci.yml:1116–1123`, `ops/cong_cu.yaml:82–86` |
| `ssh-keygen` | Có | Kiểm khả năng thực thi đúng đường dẫn tuyệt đối |

`grep -n 't14_co_khong_ton_tai'` trên hai log, rc 0, xác nhận ca chạy thật tại B1 dòng 2511 và T1 dòng 173.

`git show -s --format='%h %B' afb3248`, rc 0, xác nhận tiền lệ runner thiếu `rg` khiến CI đỏ. Riêng `rg` thuộc bước chuẩn bị G5, chưa có bằng chứng nó cần thiết cho mọi đường thực thi trực tiếp của `--chay`.

Máy hiện tại có các công cụ trên. Tôi không thay PATH hay dựng dữ liệu phá để mô phỏng thiếu công cụ.

**Đề nghị sửa:** Ghi danh sách đóng những công cụ được cam kết dò trước đo, bổ sung các phụ thuộc bắt buộc của bộ thực chạy, đặc biệt `diff`. Kiểm đường thiếu từng công cụ bằng ca có sẵn hoặc đối chứng do executor dựng. Phân biệt công cụ tùy chọn để tránh loại nhầm môi trường hợp lệ.

### F03 · P2 · `registry-early-exit`

**Mục tiêu 2 gộp hai loại tiền kiểm đỏ có hành vi khác nhau.**

Vị trí `ops/specs/wp2052-r1.md:40,79–83,104,127`, `.claude/dev/ci_dang_ky_test.py:5113–5115,5259–5268,5294–5303`.

Dòng 80 quy định tiền kiểm đỏ thì vẫn chạy đủ bộ và gọi đó là hành vi hiện tại. Trên B có hai đường khác nhau.

| Điều kiện | Hành vi hiện tại |
|---|---|
| Số worker sai, biến đột biến mạnh ngoài miền hoặc kết quả job gom khác `success` | Trả 2 ngay, không lập kế hoạch, không chạy bộ |
| `kiem()` hoặc các chốt workflow báo lỗi, số đăng ký lệch | Bỏ phản chứng, vẫn chạy bộ, kết quả đỏ |

**Bằng chứng tự đo**

- `sed -n '5107,5116p;5259,5304p' .claude/dev/ci_dang_ky_test.py`, rc 0.
- `grep -n 'p661-M4-main-do-truoc-khi-chay'` trên B1 và T1, rc 0. Ca này đạt tại dòng 2274 và 2619 tương ứng. Nó đòi rc 2 và không có dòng lập kế hoạch.
- `git -C <a5> diff cc8e7827c958a4e3ab8d06010f4fad39caaca9ff HEAD -- .claude/dev/ci_dang_ky_test.py`, rc 0. Bản thử giữ nguyên các đường trả 2 tại dòng 5435–5444, chỉ truyền kết quả loại thứ hai vào hàm điều phối tại dòng 5470–5481.

Nếu executor áp dụng dòng 80 cho mọi lỗi tiền kiểm, sẽ phá một chốt đang có ca bảo vệ. A1 và A2 hiện dùng một biến Boolean nên không phân biệt được hai loại.

**Đề nghị sửa:** Định nghĩa rõ đối số `tien_kiem` là kết quả tổng hợp sau các đường trả 2 hiện hữu. Giữ nguyên các đường trả 2, kể cả khi job gom thất bại. Kiểm lại ca `p661-M4-main-do-truoc-khi-chay`, các ca kết quả gom và ca tiền kiểm đỏ của A1. Tránh chuyển lỗi cấu hình thành lượt chạy bộ kéo dài rồi mới đỏ.

### F04 · P3 · `sample-group-classification`

**Phép kiểm bốn nhân chỉ so tiền tố.**

Vị trí `ops/specs/wp2052-r1.md:132`, `ops/specs/wp2052/do/so_nguyen_van.py:73,85,133`.

Dòng 85 dùng phép tìm chuỗi `"\nnhan 4" in db["may"]`. Điều kiện này cũng đúng với số nhân nhiều chữ số bắt đầu bằng 4.

**Bằng chứng tự đo**

`nl -ba ops/specs/wp2052/do/so_nguyen_van.py` và `nproc --all`, rc 0. Máy hiện tại và hai log đều ghi 4. JSON thời gian của cả hai cũng ghi `so_lop_logic=4`, `so_lop_dung_duoc=4`. Tự kiểm máy hai nhân đánh trượt đúng `cong_cu`.

Chưa có mẫu thực tế sai số nhân được bộ chấm nhận trong dữ liệu giao, nên giữ P3.

**Đề nghị sửa:** So nguyên dòng hoặc đọc số nguyên và đòi đúng 4. Ca khóa cần có số nhiều chữ số cùng tiền tố. Giữ nguyên định nghĩa số nhân theo `nproc` để tránh thay đổi tiêu chí hiệu năng.

### F05 · P3 · `sample-group-classification`

**Miền đường dẫn `do.sh` cho phép rộng hơn miền `CHE` che được.**

Vị trí `ops/specs/wp2052/do/do.sh:2,7`, `ops/specs/wp2052/do/so_nguyen_van.py:14–16`, `ops/don_rac_test.py:1388`.

`do.sh` nhận đường dẫn tuyệt đối dưới `/tmp/`. Regex che đường dẫn chỉ tiếp tục qua các ký tự `[\w./-]`. Khi thư mục chứa khoảng trắng hoặc ký tự ngoài tập đó, phần đuôi mang tên lượt có thể còn lại và làm hai log khác nhau.

**Bằng chứng tự đo**

- `grep -n 'DeprecationWarning\|extractall'` trên B1 và T1, rc 0. Hai dòng 2630 và 292 thực sự in đường dẫn checkout khác nhau.
- `python3 -B` so 340 dòng chưa che, rc 0. Có đúng bốn dòng khác nhau, gồm thời gian, PID, băm index và đường dẫn.
- `rg -n 'TemporaryDirectory.*prefix=' ops/gate_output_doi_chieu_test.py` xác nhận tiền lệ dùng thư mục tạm có khoảng trắng tại dòng 642.

Cặp được giao không gặp lỗi này. Chưa đo được một cặp đầy đủ bị đỏ oan, nên giữ P3.

**Đề nghị sửa:** Giới hạn tên thư mục đầu ra vào miền regex hiện có hoặc thay chính xác tiền tố checkout của từng lượt. Kiểm bằng đường dẫn có khoảng trắng và đối chứng giữ lại khác biệt nghiệp vụ phía sau đường dẫn. Không mở rộng regex tới mức nuốt nội dung cảnh báo.

## 3. Bảng lớp

Nguồn lượt hiện tại là `wp2052/dac_ta/1` trên SHA `e50e047447675b82b7ce29f5460965af2cfab04b`.

| `class_slug` | Finding | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng |
|---|---|---|---|---|
| `sample-group-classification` | F02, F04, F05 | P2 | wp1963, wp2043 L1–L3, lượt này | Đồng nhất miền đầu vào được phép, điều kiện probe và phép chấm. Kiểm thiếu công cụ, số nhân, đường dẫn và cặp chuẩn. |
| `child-case-inventory` | F01 | P2 | wp1963 L1 G06, lượt này | Phân biệt tính tự nhất quán với đúng tập tên. Đối chiếu 46 tên và đường chỉ T lệch. |
| `registry-early-exit` | F03 | P2 | Lượt này | Tách lỗi trả 2 khỏi kết quả tiền kiểm đi vào điều phối. Kiểm cả hai đường. |
| `scope-delta-incomplete` | Không | — | wp1963 L1, wp2043 L1–L3 | Đặc tả độc lập và việc thu nhỏ phạm vi đã được khai rõ. Không mở lại. |
| `nested-process-cleanup` | Không | — | wp1963 L1–L4 | Ca thu hồi lồng nhau và đột biến tương ứng đạt trên Linux. Không mở lại trong phạm vi đã đo. |
| `result-collection-on-failure` | Không | — | wp1963 r1 và L1 | A5 loại lượt có rc đỏ, bộ đỏ, tổng đỏ và ca lọt. Không mở lại. |

**Tổng cộng 3 lớp mở, 5 biểu hiện.** Bốn lớp tại `hinh_dang_ke_thua` khớp lịch sử được ghi ở `wp1963-r3.md:207–213`, `wp2043-r2.md:197–206` và các `verdict_lop` trong kho.

`sample-group-classification` được tính hai lần kế thừa. Lượt này là lần thứ ba theo ADR-0069 Q3–Q4, cần một mục sổ `xet_lai_cach_lam` mới neo đúng lượt trước khi tiếp tục vá. Ba finding cùng lớp trong lượt này chỉ tính một lần xuất hiện. Chưa chạm dừng cứng lần thứ năm.

## 4. Bảng đo độc lập

### Băm và số liệu

`sha256sum ops/specs/wp2052/do/* ops/specs/wp2043/do/{registry-7.json,uoc_luong.py}`, rc 0.

| Tệp | SHA-256 | Kết quả |
|---|---|---|
| `do.sh` | `e735a910885f8dc07f637d1254f0d048f2f864fa7db79bd95b5b5f72b1677126` | Khớp |
| `so_nguyen_van.py` | `213f8c7388c4a4142034ce48de6ad5f6718b2f28bce14363cd59cbb66bb20332` | Khớp |
| `registry-7.json` | `644b0734928106f2b752dcff5bf0e7ec80170caa24a8719cd5201a71ac3edea4` | Khớp |
| `uoc_luong.py` | `b491dc652db920051e7c3956258fcabdda899523dcdf01a8aeb08dfd885521d4` | Khớp |

`python3 -B ops/specs/wp2043/do/uoc_luong.py`, rc 0. Cả bảy dòng số liệu khớp. Trung vị cận trên 21,8 phút, nhỏ nhất 18,4 và lớn nhất 37,0 phút.

### Cặp thử

Đặt `D` là thư mục `tac/a5`, `R` là `bo/do2043` đã giao.

```bash
python3 -B ops/specs/wp2052/do/so_nguyen_van.py \
  "$D" "$R/B1" "$R/T1" \
  9446129966eefc534a5d2bf8ffb9f84b328a0524 \
  c5560ac607164b624f43655854f069bca2f93185 p2043-

python3 -B ops/specs/wp2052/do/so_nguyen_van.py --tu-kiem \
  "$D" "$R/B1" "$R/T1" \
  9446129966eefc534a5d2bf8ffb9f84b328a0524 \
  c5560ac607164b624f43655854f069bca2f93185 p2043-
```

Cả hai rc 0.

| Phép đo | B1 | T1 | Đối chiếu |
|---|---:|---:|---|
| Thời gian thực | 3055,602 s | 2371,062 s | T/B = 0,775972 |
| Số bộ | 29 | 29 | Khớp |
| Dòng log bộ | 340 | 340 | Trùng sau `CHE` |
| Ca phản chứng | 2276 | 2323 | +46 và WP1460 |
| Ca cũ bị mất | — | 0 | Khớp |
| Kế hoạch | 4 dòng | 4 dòng | Ba nhẹ, một đủ |
| Mã tổng | 0 | 0 | Khớp |

- Bộ chấm đạt 7/7 dòng.
- `--tu-kiem` đạt nền, 21 đối chứng `HONG` và một đối chứng giới hạn.
- Phát lại 10 đối chứng có sẵn của wp1963 bằng `runpy.run_path()`, rc 0. Chín trường hợp cần loại đều bị loại, gồm chạy nhẹ chỉ ở T, sai SHA, sai công cụ, sai chế độ và mất ca cũ.
- Trường hợp cả hai cùng chạy nhẹ vẫn đạt 7/7. **Đúng giới hạn chủ kho đã chấp nhận**, không tính finding.
- Phản chứng T1 bắt đầu `10:03:54.714Z`, bộ đầu bắt đầu `10:03:54.716Z`. Có chồng lấp thực.

Hai `dau.txt` lịch sử chưa ghi sáu biến môi trường. `do.sh` mới đã thêm việc ghi này và ràng buộc SHA chạy phải thuộc cặp B/T. `doc_dau()` so nguyên khối mô tả máy, chưa kiểm riêng từng giá trị SHA môi trường. Tôi không tìm thấy bằng chứng checkout sai SHA trong cặp giao.

Phiên bản ghim của B thử là PyYAML 6.0.3, còn mốc soạn là 6.0.5. `ghim()` đọc đúng cả hai. Các bản jsonschema 4.26.0, Ruff 0.17.8 và actionlint 1.7.7 khớp. Môi trường thử cũ cần cập nhật PyYAML khi nghiệm thu trên mốc mới.

### A1, A2 và A3

Bản thử `b9666ab680190676518844100e7517cc42e44f44`, tree `5e44156ec26760bafa7ff1ddb34739d928e1300a`.

`python3 -B` nạp module bằng `importlib.util`, gọi `ca_wp2052(m)` và `dot_bien_wp2052()`, rc 0, thời gian thực 36,487 giây.

| Hạng mục | Đặc tả | Đo được |
|---|---:|---:|
| Vai tiến trình con | 3 | 3/3 |
| Nhận kết quả | 12 | 12/12 |
| Điều phối | 8 | 8/8 |
| Chồng lấp thật | 1 | 1/1 |
| Thu hồi lồng nhau | 1 | 1/1 |
| CLI thật | 4 | 4/4 |
| Nền đột biến | 1 | 1/1 |
| Đột biến | 16 | 16/16 |
| **Tổng Linux** | **46** | **46** |

Từng tập ca phải đỏ trong `DOT_BIEN_WP2052` khớp bảng dòng 113–128, gồm cả hai đột biến có hai ca đích. Đột biến `dau-khong-noi` bị giết đúng bởi `long-nhau-het-gio-don-ca-chau`.

Bốn lời gọi CLI nhắm đích trả 2, không có `TỔNG` hay `PHẢN CHỨNG` ở cả stdout và stderr.

Windows suy từ mã có 24 ca A1 và 15 đột biến. Chưa đo trên Windows thật.

### Mục tiêu 1–7 và A4

- `kiem()` trên checkout review và bản thử đều trả `([], 44, 44)`. Có 29 bộ do `chay_moi()` quản lý.
- Sáu khóa `CI_DANG_KY_*` của `do.sh` khớp tập khóa `ci.yml:1135–1140` và giá trị tương ứng một PR có job gom thành công.
- `loi_workflow_dot_bien_du()` trả `[]`. Đường audit giữ hai worker, một bộ nhẹ và ba bộ đủ khi không có diff.
- `doc_so_worker(la_windows=True)` trả 1.
- `loi_json_thoi_gian()` trả `[]` trên cả B1 và T1.
- Gọi `khop()` với hai luật thực của `ops/danh_gia_gate.py:41,94–104` trên cả hai log đều nhận `TỔNG: ĐẠT` và xác nhận không có marker bộ đỏ.
- `git diff --numstat` từ mốc tới bản thử cho đúng một tệp, +189/-9. `git diff --check` rc 0.

Ngoài F03, chưa thấy mục tiêu nào bắt buộc phải đổi workflow hoặc sửa ngoài write set. Bản thử giữ kiểm JSON thời gian, kết quả từng bộ và phép kết hợp hai phía. Phép thu hồi lồng nhau đã đo trên Linux có `/proc`. Chưa xác minh trên POSIX thiếu `/proc`.

## 5. Gate và authority

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, bảng số liệu, cặp thử, tự kiểm, A1/A2 bản thử, CLI nhắm đích, đọc log A4, diff và phạm vi bản thử |
| `passed` | `bash -n` và ShellCheck trên `do.sh`, rc 0 |
| `passed` | `loi_ruff_ci()` trả `([], 3)` |
| `passed` | Ruff 0.17.8, `python3 -B -m ruff check --no-cache --select F` trên tệp registry bản thử và bộ chấm, rc 0 |
| `failed` | Các lời khai và điều kiện nghiệm thu tại F01–F03 |
| `skipped` | Không có ca bị bỏ qua trong các phép kiểm nhắm đích đã chạy |
| `not_run` | `phan_chung()` trọn bộ, `--chay`, cặp nghiệm thu thật, selftest đầy đủ, doctrine-scan, CI, Windows, `full_mutant_audit`, connector, `ai-dang-giu` |

Điều kiện B tại dòng 35 hợp lý về phạm vi kiểm tra. `git diff --name-only` trên bốn tệp bảo vệ từ mốc tới SHA review rỗng. Chưa xác minh lượt `day_du` gần nhất trên GitHub hay lease tương lai do giới hạn offline.

- **E5** — phân loại bảo thủ phù hợp ADR-0067. Giữ nghĩa vụ chủ kho duyệt băm, cấp quyền, audit và duyệt merge theo điều khoản hiện hành.
- **Windows `required`** — ADR-0060 M3 bước 2, do `.claude/dev/**` và khai báo đặc tả.
- **`full_mutant_audit` `required`** — ADR-0060 M9.
- **M5** — review mã offline và gate trước push phải đạt trên đúng T.
- **M6** — PR giữ draft tới khi đủ CI, Windows, connector, severity và đối chiếu SHA theo luật hiện hành.

Các sửa đổi công cụ đo đề nghị ở trên thuộc giai đoạn chỉnh đặc tả trước đóng băng. Phải cập nhật băm tương ứng nếu công cụ thay đổi. Không cần mở rộng write set thi công để xử lý các finding này.

## 6. Tính toàn vẹn checkout

Snapshot đầu và cuối bằng `git status --porcelain=v1 --untracked-files=all --ignored=matching`, `git diff --binary`, `git diff --cached --binary` và băm nội dung tệp đều trùng nhau trên checkout review và a5. Băm các tệp log đầu vào cũng trùng.

Không quan sát thấy delta tracked, untracked hoặc ignored giữa hai mốc. Phép đo này chỉ chứng minh trạng thái tại hai thời điểm quan sát.

Không sửa tệp trong checkout, không commit, không gọi mạng hoặc GitHub. Không tự soạn dữ liệu phá mới.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE:** còn ba P2, hai P3, chưa có ứng viên thi công được review và chưa có bằng chứng các gate bắt buộc trên T.

KET_LUAN: changes_requested
