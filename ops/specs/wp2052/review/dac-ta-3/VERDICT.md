# Review đặc tả wp2052 r2 — lượt `dac_ta` 3

**Approve đặc tả.** F06 đã vá thật. F01–F05 không mở lại. Không phát hiện finding mới thuộc P0–P3 trong phạm vi đã kiểm.

Cơ chế chạy song song khả thi trong write set một tệp. Giới hạn của phép đo A5 đã được ghi rõ, phù hợp quyết định của chủ kho.

## 1. Định danh

| Trường | Kết quả |
|---|---|
| Packet | `wp2052`, Issue #2052 |
| Revision / generation dự kiến | 2 / 1 |
| `reviewed_sha` | `7b5b7f800da89921cac9fed7220d62eaed3bbd7c` |
| Tree | `8f1fbf039b1e1149a918b596ae8fdec73c150800` |
| Spec blob | `b3e18ea27123cb39a927089f4e8c855b266d9311` |
| Spec SHA-256 | `017e32828d8d544c93eb1e4d5320af77958d40af21595e1a0d2b3d58a36a2622` |
| Mốc soạn | `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff` |
| Write set thi công | `.claude/dev/ci_dang_ky_test.py` |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `7c6df25ae6aa4b7190d014ec9ac556a3` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, sandbox `workspace-write`, thực hiện chỉ đọc |

`git show HEAD:ops/specs/wp2052-r2.md | sha256sum` và băm bản checkout khớp nhau.

Đã đọc `git diff -M a3c4197e1c54f93c268f3b83646d33797f1904b0 HEAD`, rc 0. Diff gồm bốn tệp, +334/-10 dòng.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `ops/specs/wp2052/review/dac-ta-2/VERDICT.md`, SHA `a3c4197e1c54f93c268f3b83646d33797f1904b0`. Băm đặc tả cũ đo lại đúng `af2a019656e4ddebd23ec174bdff88daa60e914097374076f56548a0edb207f8`.

### F06 — ĐÃ VÁ THẬT

`class_slug` là `sample-group-classification`.

Vị trí kiểm tại `ops/specs/wp2052/do/so_nguyen_van.py:118–119,145,148–149` và `ops/specs/wp2052-r2.md:32,35,136–140`.

Tôi chạy `git log --all --format='sha %H tree %T'` rồi dùng `python3 -B` gọi các phép thay có sẵn của hai revision trên định danh Git thật. Rc 0.

| Định danh lịch sử | Phép thay r1 đổi được | Phép thay r2 đổi được |
|---|---|---|
| SHA `00001342b7a0838558e50708b81bcc30d1a50495` | Không | Có |
| Tree `0000611cd6d845392e538a8289ce6f94e814418a` | Không | Có |

- Quét 11.694 commit, cả hai phép thay SHA và tree đều đổi được 11.694/11.694 lần. Tập ký tự đầu bao phủ đủ 16 chữ số hex.
- Phép thay GỐC WP1460 trên log B1 đổi `9446129` thành `0446129`.
- Cả ba dùng chung `_doi_ma`. Ký tự `0` thành `1`, mọi ký tự hex khác thành `0`.
- `--tu-kiem` chỉ xuất hiện tại dòng 32, 35 và 136 của đặc tả. Không còn câu nào buộc nó đạt để nghiệm thu.
- So byte xác nhận mục tiêu 1–7, objective, write set và toàn bộ hàm `cham()` giữ nguyên. So AST xác nhận `_doi_ma` là hàm duy nhất được thêm hoặc thay đổi.

F06 đóng bằng cả sửa cơ chế và kiểm chứng trên miền OID có tiền lệ.

### Xác nhận F01–F05

| ID | Trạng thái | Bằng chứng tự đo |
|---|---|---|
| F01 | Không mở lại | 46 tên từ bản thử, `CA_MOI` và T1 khớp tuyệt đối. Hai đối chứng thiếu và đổi tên trượt đúng `phan_chung`. |
| F02 | Không mở lại | Khối dò đủ mười công cụ trả 0. Chạy riêng trên môi trường Python hệ thống thiếu `actionlint` trả 1 trước bước đo. |
| F03 | Không mở lại | Mười dòng của ba đường trả 2 trùng byte giữa nền và bản thử. Ca `p661-M4-main-do-truoc-khi-chay` đạt trên B1 và T1. |
| F04 | Không mở lại | Hai đối chứng máy 2 nhân và 40 nhân đều trượt đúng `cong_cu`. |
| F05 | Không mở lại | Điều kiện Bash nhận B1/T1, rc 0. Tiền tố có khoảng trắng lấy từ `ops/gate_output_doi_chieu_test.py:642` bị từ chối, rc 2. |

## 3. BẢNG LỚP

Theo ADR-0069 Q5, lượt này có một lớp cần đối chiếu từ lượt liền trước và không có finding mới.

| `class_slug` | Finding lượt này | Mức mở | Trạng thái | Nguồn và phép kiểm đóng lớp |
|---|---|---|---|---|
| `sample-group-classification` | `[]` | — | `dong` | wp1963, wp2043 L1–L3, wp2052 L1–L2. F06 đã đóng bằng phép thay chung, quét OID lịch sử, kiểm lại cặp chuẩn và các đối chứng. |

**Tổng cộng 0 lớp mở, 0 biểu hiện mở.** Tỷ lệ đóng lớp theo §12 là **1/1 = 100%**.

### Quét các lớp lịch sử khác

| Lớp | Kết quả |
|---|---|
| `scope-delta-incomplete` | Không mở lại. Dòng 33–35 và 171–176 xác định phạm vi nghiệm thu và giới hạn đã chấp nhận. |
| `nested-process-cleanup` | Không mở lại. Ca thu hồi lồng nhau và đột biến ghi đè dấu đạt trên Linux có `/proc`. |
| `result-collection-on-failure` | Không mở lại. Kiểm rc tổng, rc từng bộ, tổng kết và kết quả phản chứng. |
| `child-case-inventory` | Không mở lại. Đối chiếu độc lập đủ 46 tên. |
| `registry-early-exit` | Không mở lại. Ba đường trả 2 được bảo toàn. |

Bốn lớp kế thừa tại `hinh_dang_ke_thua` phù hợp lịch sử trong kho. `sample-group-classification` giữ hai lần kế thừa và hai lần xuất hiện tại wp2052. Lượt này không tăng bộ đếm theo ADR-0069 Q4.

## 4. Bằng chứng đo độc lập

### Băm và số liệu lịch sử

`sha256sum ops/specs/wp2052/do/* ops/specs/wp2043/do/{registry-7.json,uoc_luong.py}`, rc 0.

| Tệp | SHA-256 | Kết quả |
|---|---|---|
| `do.sh` | `ae933de78f34a1d43b84a1c96df8e1920463931386b6b13876dab0b607c46735` | Khớp |
| `so_nguyen_van.py` | `1e73995e01a7bb943d71eb0220ac4210ad3240d18ed78491dcb026d6339fcee6` | Khớp |
| `registry-7.json` | `644b0734928106f2b752dcff5bf0e7ec80170caa24a8719cd5201a71ac3edea4` | Khớp |
| `uoc_luong.py` | `b491dc652db920051e7c3956258fcabdda899523dcdf01a8aeb08dfd885521d4` | Khớp |

`python3 -B ops/specs/wp2043/do/uoc_luong.py`, rc 0. Bảy dòng khớp bảng. Trung vị cận trên 21,8 phút, nhỏ nhất 18,4 và lớn nhất 37,0 phút.

### A5 — Cặp thử

Đặt `P` là thư mục `tac/a5`, `D` là `bo/do2043` được giao.

```bash
python3 -B ops/specs/wp2052/do/so_nguyen_van.py \
  "$P" "$D/B1" "$D/T1" \
  9446129966eefc534a5d2bf8ffb9f84b328a0524 \
  c5560ac607164b624f43655854f069bca2f93185 p2043-

python3 -B ops/specs/wp2052/do/so_nguyen_van.py --tu-kiem \
  "$P" "$D/B1" "$D/T1" \
  9446129966eefc534a5d2bf8ffb9f84b328a0524 \
  c5560ac607164b624f43655854f069bca2f93185 p2043-
```

Cả hai lệnh rc 0.

| Phép đo | B1 | T1 |
|---|---:|---:|
| Thời gian thực | 3055,602 s | 2371,062 s |
| Bộ chạy | 29 | 29 |
| Dòng log bộ | 340 | 340 |
| Ca phản chứng | 2276 | 2323 |
| Worker | 2 | 2 |
| Nhân logic / dùng được | 4/4 | 4/4 |
| Mã thoát | 0 | 0 |

T/B = **0,775972**. Bộ chấm đạt **7/7 `DAT`**. Tự kiểm đạt nền, 24/24 `HONG` và 1/1 `GIOI_HAN`.

Kiểm độc lập cho thấy:

- SHA và tree trong hai `dau.txt` khớp cả object Git lẫn checkout thực tế của từng lượt.
- Bốn dòng log thô khác nhau ở thời gian, PID, băm index và đường dẫn. Sau `CHE`, cả 340 dòng khớp.
- B bỏ qua WP1460 đúng một lần. T chạy đúng một lần và thêm đủ 46 ca.
- Phản chứng T bắt đầu lúc `10:03:54.714Z`, bộ đầu lúc `10:03:54.716Z`. Hai phía thực sự chồng nhau.
- Phát lại mười đối chứng có sẵn của `wp1963/do/so_log.py`. Chín trường hợp cần loại đều bị loại, bao gồm chỉ T chạy nhẹ, sai SHA, sai công cụ, sai chế độ và mất ca cũ.
- Trường hợp cả hai cùng chạy nhẹ vẫn đạt bảy dòng, đúng giới hạn chủ kho chấp nhận.

Chưa tìm thấy trường hợp xanh giả hoặc đỏ giả khác trên dữ liệu và đối chứng đã kiểm.

### Môi trường đo

`bash -n` và `shellcheck` trên `do.sh` đều rc 0. Chạy riêng khối thiết lập biến và dò công cụ, đối chiếu với YAML thật tại `.github/workflows/ci.yml:1135–1140`, rc 0. Hiệu đối xứng tập khóa là `set()`.

| Biến | Giá trị mô phỏng PR |
|---|---|
| `CI_DANG_KY_WORKERS` | `2` |
| `CI_DANG_KY_SU_KIEN` | `pull_request` |
| `CI_DANG_KY_GOC` | B |
| `CI_DANG_KY_DAU` | T |
| `CI_DANG_KY_DOT_BIEN_MANH` | `ops/nhanh_don_duoc_test.py` |
| `CI_DANG_KY_GOP_KQ` | `success` |

**Lưu ý khi nghiệm thu thật:** Venv của cặp thử dùng PyYAML 6.0.3. Mốc soạn ghim 6.0.5. Bộ chấm đọc đúng phiên bản theo từng B. Hai log lịch sử cũng chưa ghi khối sáu biến mới. Cặp thử chỉ có giá trị tham khảo.

### A1, A2, A3 — Bản thử

HEAD `b9666ab680190676518844100e7517cc42e44f44`, tree `5e44156ec26760bafa7ff1ddb34739d928e1300a`. Parent đúng mốc soạn.

`python3 -B` nạp module bằng `importlib.util`, gọi `ca_wp2052(m)` và `dot_bien_wp2052()`, rc 0. Thời gian hai hàm 36,276 giây.

| Hạng mục | Kết quả |
|---|---:|
| Vai tiến trình con | 3/3 |
| Nhận kết quả | 12/12 |
| Điều phối | 8/8 |
| Chồng lấp thật | 1/1 |
| Thu hồi lồng nhau | 1/1 |
| CLI thật | 4/4 |
| Nền đột biến | 1/1 |
| Đột biến đúng tập đích | 16/16 |
| **Tổng Linux** | **46/46** |

Đối chiếu từng tập đích của bảng A2 với `DOT_BIEN_WP2052` trả `True`. Bốn lời gọi CLI đều trả 2, không có `TỔNG` hoặc `PHẢN CHỨNG` trong stdout và stderr.

Kết quả đối chiếu tập tên là `46 46 46 46 set() set()`.

### Mục tiêu 1–7 và A4

- `git -C "$P" diff --numstat <mốc> HEAD` cho một tệp, +189/-9. `git diff --check` rc 0.
- `kiem()` trên hai cây trả `([], 44, 44)`. Có 29 bộ do `chay_moi()` quản lý.
- `loi_env_registry()` và `loi_workflow_dot_bien_du()` đều trả `[]`.
- Kế hoạch PR có ba bộ nhẹ và một bộ đủ trong bốn bộ lập kế hoạch riêng. Đường audit có một bộ nhẹ và ba bộ đủ.
- `doc_so_worker()` với tên nền `nt` trả 1 cho cả tám giá trị worker hợp lệ.
- `bo_qua_dot_bien_1460()` trả `(5, mốc)` trên nền và `None` trên bản thử.
- `loi_json_thoi_gian()` trả `[]` với B1 và T1. `nhan_phan_chung()` nhận khối phản chứng thật của T1.
- `khop()` với hai luật thật tại `ops/danh_gia_gate.py:41,94–104` nhận `TỔNG: ĐẠT` và xác nhận không có marker bộ đỏ trên cả hai log.

Không phát hiện mục tiêu nào buộc executor sửa ngoài write set, bỏ phép kiểm hiện hữu hoặc nới điều kiện đạt.

## 5. Gate và authority

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, diff, số liệu lịch sử, cặp thử, tự kiểm, F06, A1/A2, bốn CLI, tập 46 tên, consumer A4 và kiểm workflow nhắm đích |
| `passed` | `loi_ruff_ci()` trả `([], 3)` trên cả hai cây |
| `passed` | Ruff 0.17.8, `python3 -B -m ruff check --no-cache --select F` trên registry bản thử và bộ chấm, rc 0 |
| `failed` | Không có phép kiểm nội dung còn thất bại. Một lần nạp consumer thiếu đường dẫn import đã được chạy lại đúng môi trường, rc 0 |
| `skipped` | Không có ca bị bỏ qua trong các phép kiểm nhắm đích đã chạy |
| `not_run` | Trọn `phan_chung()`, `--chay`, cặp nghiệm thu thực tế, selftest đầy đủ, doctrine-scan, CI mới, Windows, `full_mutant_audit`, connector, `ai-dang-giu` |
| `not_measured` | Lease tương lai, lượt `day_du` gần nhất trên master, readback GitHub hai mục sổ, POSIX thiếu `/proc` |

Điều kiện B tại dòng 36 có thể thực hiện. Diff bốn tệp bảo vệ từ mốc soạn đến SHA review rỗng. Ref `origin/master` trong sandbox cũ hơn mốc soạn, nên chưa thể xác nhận B thực tế lúc cấp lease.

- **E5** được phân loại phù hợp ADR-0067. Chủ kho vẫn cần duyệt băm, cấp lease, audit và duyệt merge neo SHA.
- **Windows `required`** theo ADR-0060 M3 bước 2, do `.claude/dev/**` và khai báo đặc tả. Windows local cộng thêm vào Windows CI.
- **`full_mutant_audit` `required`** theo M9.
- **M5** yêu cầu review mã offline approve và gate trước push đạt trên đúng T.
- **M6** giữ PR ở draft đến khi đủ các bằng chứng bắt buộc trên đúng SHA.

Đây là lượt review đặc tả đầu tiên của revision 2. Không phát sinh điều kiện dừng cứng mới theo ADR-0069 Q4.

## 6. Tính toàn vẹn checkout

Snapshot đầu và cuối của checkout review và bản thử khớp về HEAD, tree, trạng thái tracked, untracked, ignored, diff và index. Băm các tệp ignored hiện hữu cùng bốn log đầu vào giữ nguyên.

Không quan sát thấy delta giữa hai mốc. Phép đo này chỉ chứng minh trạng thái tại hai thời điểm quan sát.

Không sửa checkout, không commit, không gọi mạng hay ghi GitHub.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu duyệt băm, lease, ứng viên thi công, review mã, audit và bằng chứng các gate bắt buộc trên T.**

KET_LUAN: approve
