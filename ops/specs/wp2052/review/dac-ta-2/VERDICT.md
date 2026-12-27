# Review đặc tả wp2052 r1 — lượt 2

**Đề nghị sửa trước khi đóng băng.** Năm finding cũ đã được vá thật. Phát hiện thêm một P2 về khả năng tự kiểm A5 báo đỏ oan trên dạng Git OID đã xuất hiện trong kho.

Không có P0 hoặc P1. Cơ chế chạy song song khả thi trong write set một tệp.

## 1. Định danh

| Trường | Kết quả |
|---|---|
| Packet | `wp2052`, Issue #2052 |
| Revision / generation | 1 / 1 |
| `reviewed_sha` | `a3c4197e1c54f93c268f3b83646d33797f1904b0` |
| Tree | `a3ed101849f4f9ef7907481fa20d110ae24354d9` |
| Spec blob | `1247e61288c307be61eeb2e17e7be6caf19670d5` |
| Spec SHA-256 | `af2a019656e4ddebd23ec174bdff88daa60e914097374076f56548a0edb207f8` |
| Mốc soạn | `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff` |
| Write set thi công | `.claude/dev/ci_dang_ky_test.py` |
| Review Class | `sensitive`, khớp `_tinh_lop_tu_write_set()` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `7a1ec6b1b5f344c6995fa9caef3cfdf1` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, sandbox `workspace-write`, thực hiện chỉ đọc |

Đã đọc `git diff e50e047447675b82b7ce29f5460965af2cfab04b HEAD`, rc 0. Diff gồm năm tệp, +381/-13 dòng. Băm đặc tả trong Git và checkout trùng nhau.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `ops/specs/wp2052/review/dac-ta-1/VERDICT.md`, SHA `e50e047447675b82b7ce29f5460965af2cfab04b`. Tôi xác nhận băm đặc tả lượt trước là `f466aff4e693a8a7ffe25ff19ac58f8d32be70b4586bf9f1cd9f93e67727d509`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | **ĐÃ VÁ THẬT** | `python3 -B` gọi `ca_wp2052`, `dot_bien_wp2052`, đọc bốn ca CLI bằng AST và đối chiếu `CA_MOI` với T1. Rc 0, kết quả `46 46 46 46 set() set()`. Hai đối chứng thiếu tên và đổi tên cùng tiền tố đều trượt đúng `phan_chung`. |
| F02 | **ĐÃ VÁ THẬT** | Chạy riêng khối dò công cụ của `do.sh:25–29` với `env -i`, rc 0. Đủ mười công cụ đã khai, gồm `diff`, `sh`, `sleep`. Kiểm mã xác nhận `set -eu`, `-euo pipefail` và phép gán nhận mã thoát của `command -v`. Dòng 134 đã giới hạn đúng danh sách cam kết. |
| F03 | **ĐÃ VÁ THẬT** | `git -C <a5> diff cc8e7827c958a4e3ab8d06010f4fad39caaca9ff HEAD` và `python3 -B` so byte dòng 5259–5268 của B với 5435–5444 của bản thử, rc 0. Cả 10 dòng trùng nhau. Ca `p661-M4-main-do-truoc-khi-chay` đạt ở cả hai log. |
| F04 | **ĐÃ VÁ THẬT** | `so_nguyen_van.py --tu-kiem`, rc 0. Cả máy 2 nhân và 40 nhân đều trượt đúng `cong_cu`. Dòng 93 đã so nguyên dòng `nhan 4`. |
| F05 | **ĐÃ VÁ THẬT** | Chạy riêng điều kiện Bash ở `do.sh:7`. Hai đường dẫn B1/T1 được nhận, rc 0. Tiền tố có khoảng trắng lấy từ `ops/gate_output_doi_chieu_test.py:642` bị từ chối, rc 2. Miền đường dẫn được nhận phù hợp mẫu `CHE`. |

F06 dưới đây là biểu hiện có sẵn trong bộ tự kiểm trước lượt vá này. Nó thuộc cùng lớp phân loại mẫu với F02, F04 và F05.

## 3. Finding mới

### F06 · P2 · `sample-group-classification`

**Tự kiểm SHA và tree có thể làm A5 đỏ oan khi OID hợp lệ bắt đầu bằng `0000`.**

**Vị trí** `ops/specs/wp2052-r1.md:35,137`, `ops/specs/wp2052/do/so_nguyen_van.py:144–145,177–183`.

Hai đối chứng có sẵn tại dòng 144–145 thay bốn ký tự đầu của SHA hoặc tree bằng `0000`. Khi giá trị thật đã mang tiền tố ấy, phép thay giữ nguyên dữ liệu.

Dòng 180 yêu cầu mọi đầu vào được chọn phải thay đổi và tập dòng trượt phải khớp đích. Vì vậy, đối chứng sẽ thất bại ngay cả khi cặp nguyên vẹn đạt đủ bảy dòng. A5 bắt buộc `--tu-kiem` trả 0.

**Bằng chứng tự đo**

Tôi chạy `git log --all --format='sha %H tree %T'`, rồi dùng `python3 -B` và `runpy.run_path()` áp nguyên hai hàm có sẵn `HONG[15]`, `HONG[16]` lên các dòng định danh Git. Rc 0, đã quét 11.693 commit.

| Đối chứng | Giá trị thật không đổi sau phép thay |
|---|---|
| `HONG[15]` — SHA | `00001342b7a0838558e50708b81bcc30d1a50495` |
| `HONG[16]` — tree | `0000611cd6d845392e538a8289ce6f94e814418a` |

Tree thứ hai thuộc commit `811b12589153dce63d3c0cae6a36a98d4ded87aa`.

`git merge-base --is-ancestor 0000134 cc8e7827c958a4e3ab8d06010f4fad39caaca9ff` trả 0. Commit `0000134` đổi chính `.claude/dev/ci_dang_ky_test.py`.

Cả hai phép thay trên định danh thật đều cho `v != w` bằng `False`. Trên B1/T1, cả hai đều thay đổi dữ liệu và đánh trượt đúng `cay`.

**Giới hạn bằng chứng:** Hai OID lịch sử chứng minh tiền lệ của dạng đầu vào gây lỗi. Tôi chưa có cặp nghiệm thu wp2052 thực tế mang các tiền tố ấy. Không có bằng chứng B1/T1 bị đỏ oan.

Xếp P2 vì đây là điều kiện đỏ giả tất định của một phép nghiệm thu bắt buộc, với dạng OID đã xuất hiện trong kho. B và T không có điều kiện hợp lệ nào cấm tiền tố này.

**Đề nghị sửa chung:** Để mỗi đối chứng chọn giá trị thay thế chắc chắn khác giá trị đang đọc. Rà cùng cơ chế ở đối chứng GỐC WP1460 dòng 141 và những phép thay hằng khác. Giữ nguyên điều kiện phát hiện đối chứng không tác động tại dòng 180.

Kiểm lại bằng hai OID lịch sử trên và cặp chuẩn. Cập nhật băm bộ chấm trong đặc tả trước khi đóng băng.

## 4. BẢNG LỚP

Nguồn lượt 1 là `e50e047447675b82b7ce29f5460965af2cfab04b`. Lượt 2 là `a3c4197e1c54f93c268f3b83646d33797f1904b0`.

| `class_slug` | Finding | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `child-case-inventory` | F01 đã đóng | — | wp1963 L1, wp2052 L1 | Danh sách đóng độc lập, so đủ 46 tên, kiểm thiếu và đổi tên. Đạt. |
| `registry-early-exit` | F03 đã đóng | — | wp2052 L1 | Tách ba đường trả 2 khỏi tiền kiểm tổng hợp. So byte và kiểm ca điều phối. Đạt. |
| `sample-group-classification` | F02, F04, F05 đã đóng. F06 mở | P2 | wp1963, wp2043 L1–L3, wp2052 L1–L2 | Đồng nhất miền đầu vào hợp lệ với phép chấm và tự kiểm. Cần bảo đảm đối chứng luôn thay đổi giá trị trên toàn miền OID. |

**Tổng cộng một lớp mở, một finding mới, hai biểu hiện SHA và tree.**

Tỷ lệ đóng lớp theo §12 là **2/3 = 66,7%**. Không tính lớp `sample-group-classification` vào tử số vì còn F06.

### Các lớp kế thừa khác

| Lớp | Kết quả quét |
|---|---|
| `scope-delta-incomplete` | Không mở lại. Dòng 32–34 xác lập đặc tả độc lập, ghi rõ phần nghiệm thu đã thu nhỏ và giới hạn chủ kho chấp nhận. |
| `nested-process-cleanup` | Không mở lại. Ca thu hồi lồng nhau và đột biến ghi đè dấu đều đạt trên Linux có `/proc`. |
| `result-collection-on-failure` | Không mở lại. Bộ chấm kiểm rc tổng, rc từng bộ, dòng tổng và ca phản chứng. Đối chứng có bộ rc khác 0 trượt đúng `dat`. |

Bốn lớp trong `hinh_dang_ke_thua` phù hợp lịch sử các verdict đã đọc.

Theo ADR-0069 Q3–Q4, `sample-group-classification` có hai lần kế thừa và hai lần xuất hiện tại wp2052. Lượt này cần mục sổ mới neo `lop=sample-group-classification loai=dac_ta luot=2`. Mục sổ lượt 1 không thay được mục sổ lượt này. Lần xuất hiện tiếp theo của lớp là dừng cứng.

## 5. Bảng đo độc lập

### Băm và số liệu

`sha256sum ops/specs/wp2052/do/* ops/specs/wp2043/do/{registry-7.json,uoc_luong.py}`, rc 0.

| Tệp | SHA-256 | Kết quả |
|---|---|---|
| `do.sh` | `ae933de78f34a1d43b84a1c96df8e1920463931386b6b13876dab0b607c46735` | Khớp |
| `so_nguyen_van.py` | `2c528c7669836e8a1070a2df6bb2dd514597d1731042277afbb3d53f940a512b` | Khớp |
| `registry-7.json` | `644b0734928106f2b752dcff5bf0e7ec80170caa24a8719cd5201a71ac3edea4` | Khớp |
| `uoc_luong.py` | `b491dc652db920051e7c3956258fcabdda899523dcdf01a8aeb08dfd885521d4` | Khớp |

`python3 -B ops/specs/wp2043/do/uoc_luong.py`, rc 0. Bảy dòng số liệu khớp bảng. Trung vị cận trên 21,8 phút, nhỏ nhất 18,4 và lớn nhất 37,0 phút.

### A5 — Cặp thử

Đặt `A` là thư mục `tac/a5`, `D` là `bo/do2043` được giao.

```bash
python3 -B ops/specs/wp2052/do/so_nguyen_van.py \
  "$A" "$D/B1" "$D/T1" \
  9446129966eefc534a5d2bf8ffb9f84b328a0524 \
  c5560ac607164b624f43655854f069bca2f93185 p2043-

python3 -B ops/specs/wp2052/do/so_nguyen_van.py --tu-kiem \
  "$A" "$D/B1" "$D/T1" \
  9446129966eefc534a5d2bf8ffb9f84b328a0524 \
  c5560ac607164b624f43655854f069bca2f93185 p2043-
```

Cả hai lệnh rc 0.

| Phép đo | B1 | T1 | Đối chiếu |
|---|---:|---:|---|
| Thời gian thực | 3055,602 s | 2371,062 s | T/B = 0,775972 |
| Số bộ | 29 | 29 | Khớp |
| Dòng log bộ | 340 | 340 | Trùng sau `CHE` |
| Ca phản chứng | 2276 | 2323 | +46 và WP1460 |
| Số luồng bộ | 2 | 2 | Khớp |
| Lớp logic / dùng được | 4/4 | 4/4 | Khớp |
| Mã thoát | 0 | 0 | Khớp |

- Bộ chấm đạt **7/7** dòng.
- `--tu-kiem` đạt nền, **24/24 `HONG`** và **1/1 `GIOI_HAN`**.
- So độc lập 340 dòng log thô thấy bốn dòng khác nhau, tương ứng thời gian, PID, băm index và đường dẫn. Sau `CHE` không còn khác biệt.
- Phát lại mười đối chứng có sẵn của wp1963. Chín trường hợp cần loại đều bị loại, gồm chạy nhẹ chỉ ở T, sai SHA, sai công cụ, sai chế độ và mất ca cũ.
- Trường hợp cả hai cùng chạy nhẹ vẫn đạt bảy dòng, đúng giới hạn chủ kho chấp nhận. Không tính finding.

Không tìm thấy đường xanh giả khác trên các đối chứng có sẵn đã chạy.

### Môi trường đo

`python3 -B` đọc YAML và chạy riêng phần thiết lập biến, dò công cụ của `do.sh`, rc 0. Tập khóa chênh lệch với `ci.yml:1135–1140` là `set()`.

| Biến | Giá trị mô phỏng PR |
|---|---|
| `CI_DANG_KY_WORKERS` | `2` |
| `CI_DANG_KY_SU_KIEN` | `pull_request` |
| `CI_DANG_KY_GOC` | B |
| `CI_DANG_KY_DAU` | T |
| `CI_DANG_KY_DOT_BIEN_MANH` | `ops/nhanh_don_duoc_test.py` |
| `CI_DANG_KY_GOP_KQ` | `success` |

`bash -n` và `shellcheck` trên `do.sh` đều rc 0.

Máy thử hiện có PyYAML 6.0.3. Mốc soạn ghim 6.0.5. Bộ chấm đọc đúng hai phiên bản theo từng B. Cần dùng môi trường đúng phiên bản khi nghiệm thu thực tế.

Hai log lịch sử chưa chứa khối sáu biến môi trường mới. Tôi đã kiểm riêng mã ghi biến và điều kiện HEAD của `do.sh` hiện hành.

### A1, A2, A3 — Bản thử

- HEAD `b9666ab680190676518844100e7517cc42e44f44`.
- Tree `5e44156ec26760bafa7ff1ddb34739d928e1300a`.
- Parent đúng mốc soạn `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`.

`python3 -B` nạp module bằng `importlib.util`, gọi `ca_wp2052(m)` và `dot_bien_wp2052()`, rc 0. Thời gian hai hàm 36,342 giây.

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
| **Tổng Linux** | **46** | **46/46** |

Đối chiếu từng tập ca đích ở bảng A2 dòng 114–129 với `DOT_BIEN_WP2052` cho kết quả bằng nhau, gồm cả hai đột biến có hai ca đích.

Bốn lời gọi CLI đều trả mã 2, không có `TỔNG` hoặc `PHẢN CHỨNG` trong stdout và stderr.

Windows suy từ mã có 24 ca tự kiểm và 15 đột biến. Chưa đo trên Windows thật.

### Mục tiêu 1–7 và A4

- `kiem()` trên hai cây đều trả `([], 44, 44)`. Có 29 bộ do `chay_moi()` quản lý.
- Ba đường trả 2 giữ nguyên. SHA-256 khối mười dòng là `08b511d8777d0930abf58eee4ef1d31617da73edc8ae37e146369f1ded521077`.
- `loi_env_registry()` và `loi_workflow_dot_bien_du()` đều trả `[]` trên hai cây.
- Kế hoạch PR có ba bộ nhẹ và một bộ đủ trong bốn bộ được lập kế hoạch riêng. Đường audit có một bộ nhẹ và ba bộ đủ.
- `doc_so_worker(la_windows=True)` trả 1.
- `bo_qua_dot_bien_1460()` trên cây nền trả `(5, B)`, trên bản thử trả `None`.
- `loi_json_thoi_gian()` trả `[]` với cả B1 và T1.
- `khop()` sử dụng hai luật thật của `ops/danh_gia_gate.py:41,94–104` nhận `TỔNG: ĐẠT` và xác nhận không có marker bộ đỏ trên cả hai log.
- `git diff --numstat` từ mốc soạn tới bản thử cho đúng một tệp, +189/-9. `git diff --check` rc 0.

Chưa phát hiện mục tiêu nào buộc executor thay đổi workflow, bỏ phép kiểm hiện hữu hoặc nới điều kiện đạt. Bản thử chứng minh tính khả thi của write set trong phạm vi đã đo.

## 6. Gate và authority

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, số liệu lịch sử, cặp thử, tự kiểm trên B1/T1, A1/A2, bốn CLI, tập 46 tên, kiểm consumer A4, phạm vi và diff bản thử |
| `passed` | `loi_ruff_ci()` trả `([], 3)` trên cả hai cây |
| `passed` | Ruff 0.17.8, `python3 -B -m ruff check --no-cache --select F` trên registry bản thử và bộ chấm, rc 0 |
| `failed` | Tính đúng của hai phép tự kiểm định danh trên OID có tiền lệ tại F06 |
| `skipped` | Không có ca bị bỏ qua trong các phép kiểm nhắm đích đã chạy |
| `not_run` | Trọn `phan_chung()`, `--chay`, cặp nghiệm thu thực tế, selftest đầy đủ, doctrine-scan, CI mới, Windows, `full_mutant_audit`, connector, `ai-dang-giu` |
| `not_measured` | Lease tương lai, lượt `day_du` gần nhất trên GitHub, readback độc lập mục sổ `8120403995`, POSIX thiếu `/proc` |

Điều kiện B tại dòng 35 có thể thực hiện. `git diff --name-only` từ mốc soạn tới SHA review trên bốn tệp bảo vệ rỗng, rc 0. Việc xác nhận B thực tế vẫn phải tiến hành lúc cấp lease.

- **E5** — Phân loại bảo thủ phù hợp ADR-0067. Giữ nghĩa vụ chủ kho duyệt băm, cấp lease, audit và duyệt merge neo SHA.
- **Windows `required`** — ADR-0060 M3 bước 2, do `.claude/dev/**` và khai báo đặc tả.
- **`full_mutant_audit` `required`** — ADR-0060 M9.
- **M5** — Review mã offline và gate trước push phải đạt trên đúng T.
- **M6** — Giữ draft tới khi đủ bằng chứng CI, Windows, connector, severity và đối chiếu SHA theo luật hiện hành.

Đây là lượt Codex review đặc tả thứ hai của revision 1. Không gọi lượt thứ ba trên cùng revision. Áp ADR-0069 Q2–Q4 khi xử lý tiếp.

## 7. Tính toàn vẹn checkout

Snapshot đầu và cuối bằng `git status --porcelain --ignored --untracked-files=all`, `git diff --exit-code`, `git diff --cached --exit-code`, băm nội dung ignored và băm bốn tệp log đầu vào cho kết quả trùng nhau.

Không quan sát thấy delta trên checkout review hoặc bản thử giữa hai mốc. HEAD và tree giữ nguyên. Phép đo này chỉ chứng minh trạng thái tại hai thời điểm quan sát.

Không sửa checkout, không commit, không gọi mạng hoặc GitHub. Chỉ sử dụng các đối chứng có sẵn và dữ liệu Git lịch sử.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu xử lý F06, ứng viên thi công được review và bằng chứng các gate bắt buộc trên T.**

KET_LUAN: changes_requested
