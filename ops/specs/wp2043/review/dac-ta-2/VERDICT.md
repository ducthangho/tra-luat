## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là `ops/specs/wp2043/review/dac-ta-1/VERDICT.md`, SHA `2cae841f23041fec7fd3294449150100f4d526b3`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | **VÁ HỜ** | Hai log sai SHA `160958288287` và `160991794722` đều bị `ci` và `--tu-kiem ci` loại, rc 1. Tuy nhiên, điều kiện ngoại lệ đường nhanh vẫn nhận commit phải chạy `day_du`. Có tiền lệ thật ở #1566 và #1568. |
| F02 | **ĐÃ VÁ THẬT** | Chạy lại `b7_bo_cam_ghi` có sẵn trên bản sao tạm, rc 0. `B7-xoa` đạt khi `dont_write_bytecode=True`, đỏ dòng 319 khi `False`. Cả 12 log CI thật không có `B7-xoa` trong tập ngoài đích của mutant này. B1 và T1 đều có. Mẫu che B7 đã bỏ. |
| F03 | **ĐÃ VÁ THẬT** | Chạy nguyên văn dòng 22 của `do.sh` với PATH hệ thống, rc 1 tại `actionlint`. Dòng 23 kiểm `/usr/bin/ssh-keygen` bằng `test -x`, rc 0. Chạy đủ probe dòng 21–24 với venv của cặp thử, rc 0, ghi nhận 4 nhân. |
| F04 | **VÁ SINH LỖI MỚI** | Hai nghĩa vụ cũ về log CI và RAM/swap đã được ghi lại. `git diff HEAD^ HEAD` cho thấy đồng thời bỏ yêu cầu đối chiếu phiên bản công cụ với `ci.yml` của B, chưa ghi trong bảng thay đổi. |
| F05 | **ĐÃ VÁ THẬT** | Đo lại `_long_nhau_het_gio()` dưới Bash, rc 0. Tổng CPU quan sát từ `schedstat` là 0,085708 giây, cao hơn `RUSAGE_CHILDREN` 0,077527 giây. A5 đã bỏ ngưỡng và khai đúng giới hạn. Đóng lỗi lời khai, không xác nhận đã đo được CPU cả cây. |

**Đề nghị sửa. Còn 4 finding P2 và 1 finding P3.**

## 1. Định danh và phạm vi

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `cbe78603463c86b258c619f43f3ec7b0f7df6981` |
| Tree | `a7abcc77df67ef06982c2827e3d8f0b37f9f9cc8` |
| Spec blob | `46f5b5243a97528245897593bcfdaf7302d47368` |
| Spec SHA-256 | `c8b29aa344407ada9d130dc037f7f5a79d0702332d2dde2c211b83fcf42af8d4` |
| Mốc soạn | `00e522e5defaf43051eb945a68da48f20251bb0f` |
| Packet | `wp2043`, revision 1, generation dự kiến 1, `dac_ta` 2 |
| Review Class | `sensitive`, đã kiểm bằng `_tinh_lop_tu_write_set()` |
| Write set thi công | `.claude/dev/ci_dang_ky_test.py` |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` |
| Run | `bcd680730b014517b93e808f7ae58a96` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, sandbox `workspace-write`, review chỉ đọc |

`git show HEAD:ops/specs/wp2043-r1.md | sha256sum` và băm bản checkout khớp nhau. Bốn tệp công cụ/dữ liệu trong `ops/specs/wp2043/do/` đều khớp băm công bố.

## 2. Findings

### F01 · P2 · `sample-group-classification`

**Ngoại lệ đường nhanh vẫn có thể nhận sai log nền.**

Vị trí `ops/specs/wp2043-r1.md:85,139,195` và `ops/specs/wp2043/do/so_nguyen_van.py:105–122`.

Dòng 120 chỉ xét quan hệ first-parent và tiền tố đường dẫn của diff gộp. Bộ phân loại thật tại `ops/ci_duong_nhanh.py:334–350,379–396` còn buộc chạy đủ khi sửa đặc tả đã tồn tại, đổi mode hoặc thêm mã ở cấp nông.

Tôi chạy `git log --first-parent`, `git diff --name-only --no-renames`, rồi gọi `chuan_hoa_cap()` và `phan_loai_day_du()` trên bản clone bare tạm ngoài checkout. Lệnh đo rc 0.

| Khoảng Git thật | Số tệp | Điều kiện dòng 120 | Phân loại CI thật theo mã |
|---|---:|---|---|
| `e209579 → 6a4f52d` | 8 | Nhận | `day_du`, sửa `ops/specs/wp1466.md` |
| `6a4f52d → 26a6e2a` | 102 | Nhận | `duong_nhanh` |
| `e209579 → 26a6e2a` | 110 | Nhận | `day_du` |
| `b1db694 → 695916e` | 51 | Nhận | `day_du` |
| `50baf89 → 3163f4d` | 2 | Nhận | `day_du`, mã cấp nông |

Chuỗi #1565 → #1566 → #1568 cho thấy bộ chấm có thể đi lùi quá commit cần lấy. Tôi xác minh được phân loại từ Git và mã, chưa xác minh trạng thái run lịch sử qua GitHub.

Cùng lớp còn thiếu xác minh checkout PR. `nguon_ci()` đọc `ra`, nhưng `cham_ci()` chỉ sử dụng `p["ra"]`. Log dựng và log PR #2042 thật cùng ghi checkout `0050efbaff0d4e4bd4558ca855f110abc8a30ffe`, dù cặp head/base khai khác nhau. Log dựng vẫn đạt `nguon`. Điều này phù hợp mục đích thử công cụ của log dựng nhưng chứng minh giới hạn của phép xác minh nguồn.

**Đề nghị sửa**

- Yêu cầu evidence về chế độ và kết quả của từng lượt cần đi qua trên first-parent, chọn đúng lượt đầy đủ gần nhất.
- Neo checkout PR với OID merge và hai parent theo §10.2.2. Tách phần xác minh bằng receipt khỏi phần bộ chấm thực sự đo được.
- Khóa bằng chuỗi ba commit trên, hai log sai SHA của F01 và trường hợp checkout PR không khớp.
- Không suy rằng thiếu object hoặc thiếu log đồng nghĩa đường nhanh. Khi thiếu evidence, giữ trạng thái chưa đo được.

### F04 · P2 · `scope-delta-incomplete`

**Bảng thay đổi còn thiếu nghĩa vụ ghim phiên bản công cụ.**

Vị trí `ops/specs/wp2043-r1.md:33–45,89,170–176,201`, `ops/specs/wp1963-r3.md:180` và `ops/specs/wp2043/do/so_nguyen_van.py:91–102`.

Các lệnh đã chạy, rc 0:

```bash
git show HEAD^:ops/specs/wp2043-r1.md
git show HEAD^:ops/specs/wp2043/do/so_nguyen_van.py
git diff HEAD^ HEAD -- ops/specs/wp2043/do/so_nguyen_van.py
git show 00e522e:.github/workflows/ci.yml
```

- R3 yêu cầu các công cụ có bản ghim phù hợp với CI.
- Lượt 1 còn có `ghim()` đọc workflow từ chính B và kiểm PyYAML, jsonschema, Ruff, actionlint.
- Lượt 2 chỉ so `db["may"] == dt["may"]`. Phép tự kiểm hai lượt cùng sai bản Ruff cũng đã mất.
- Venv thử hiện có PyYAML 6.0.3, còn mốc soạn ghim 6.0.5. Đây là chênh lệch thực đã đo, dù cặp thử vẫn đúng với nền cũ của nó.

Ngoài ra, câu “cùng bản của mọi công cụ” ở dòng 89 rộng hơn dữ liệu được lưu. `ssh-keygen` chỉ có đường dẫn và khả năng thực thi.

**Đề nghị sửa:** Khôi phục kiểm bản ghim của B hoặc ghi rõ việc bỏ nghĩa vụ này và giới hạn kết luận vào bảng thay đổi. Phân biệt công cụ kiểm phiên bản với công cụ chỉ kiểm hiện diện. Ca khóa cần phân biệt hai lượt cùng sai phiên bản với hai lượt cùng đúng phiên bản. Tránh ghi cứng bản 6.0.5 vì B có thể dịch chuyển.

### F06 · P2 · `sample-group-classification`

**Đường `may` không còn bắt buộc B bỏ qua WP1460 như đặc tả tuyên bố.**

Vị trí `ops/specs/wp2043-r1.md:91,137–139,170–174` và `ops/specs/wp2043/do/so_nguyen_van.py:55–65,91–102,151–159`.

`dung_ca()` cho phép B có một trong hai trạng thái, bỏ qua hoặc chạy WP1460. Điều này cần thiết cho `ci`, nhưng `cham_may()` dùng lại nguyên điều kiện đó.

Tôi gọi `bo_qua_dot_bien_1460()`, `doc_diff()`, `ke_hoach()` và `cham_chung()` trực tiếp bằng `python3 -B`, rc 0.

| Phép đo | Kết quả |
|---|---|
| B1 | `(5, B)`, không ngoại lệ |
| T1 | `None`, không ngoại lệ |
| Hai cây dời lên mốc | B bỏ qua, T chạy |
| Phần phản chứng PR #2041 thật, 2.277 ca, ghép với log dựng 2.323 ca | `phan_chung=True`, dù phía trước đã chạy WP1460 |

Phép cuối chỉ đo predicate dùng chung, không tuyên bố toàn bộ cặp này hợp lệ. Kiểm mã xác nhận `cham_may()` không bổ sung điều kiện WP1460. Lượt trước còn có tự kiểm riêng cho trường hợp B cũng chạy ca này.

Đây là sự nới điều kiện nhận mẫu A5. Nếu B chạy thêm công việc, tỷ lệ T/B có thể tốt lên mà không phản ánh nhóm đã đặc tả. Lịch sử `wp1963` lượt 2 cũng đã đo được đường fallback WP1460 khi đọc Git lỗi.

**Đề nghị sửa:** Tách điều kiện WP1460 theo kiểu. `may` bắt buộc đúng một dòng bỏ qua của B với đúng GỐC, T chạy đúng một lần. `ci` tiếp tục cho phép nền chạy hoặc bỏ qua. Khôi phục phản chứng B chạy WP1460 cho `may`, giữ đối chứng nền `day_du` hợp lệ cho `ci`. Đừng siết cả hai kiểu cùng lúc vì sẽ gây đỏ giả trên CI.

### F07 · P2 · `ci-rerun-authority`

**A1 hướng dẫn chạy lại job xanh mà chưa xác định đường cấp quyền hợp lệ.**

Vị trí `ops/specs/wp2043-r1.md:139,184–186`, `docs/PROTOCOL_DA_PHIEN.md:1156–1189,1326–1344`.

Tôi đối chiếu bằng `sed -n '1153,1194p' docs/PROTOCOL_DA_PHIEN.md` và đọc toàn bộ các dòng chứa `chạy lại` trong đặc tả, rc 0.

Dòng 139 bảo chạy lại job cũ hơn khi công cụ runner thay phiên bản. Trường hợp này hoàn toàn có thể xảy ra khi cả hai job đã xanh, chỉ phép so độc lập bị lệch.

§10.2.3 đường A áp dụng cho run đỏ hoặc bị gián đoạn. Đường C là đo thêm để biết, không thành điều kiện merge. §12 yêu cầu xác định mục đích và allowance trước khi chủ động phát sinh CI. Đặc tả hiện chưa xác định quyền và allowance cho trường hợp này.

**Đề nghị sửa:** Quy định rõ khi cả hai job xanh mà môi trường khác thì giữ A1 ở trạng thái chưa đo được, Dispatcher kiểm evidence sẵn có và áp đường xử lý được cấp theo protocol. Nếu chọn phép đo bổ sung, chốt authority, số attempt và điều kiện nhận trước khi chạy. Ca khóa là hai job xanh khác phiên bản, không tự sinh rerun hay tự miễn A1.

### F08 · P3 · `performance-evidence-scope`

**Bảng mô tả kiểu `ci` dễ khiến người đọc hiểu rằng đã đo được nhanh hơn trên runner.**

Vị trí `ops/specs/wp2043-r1.md:77–81,172,205` và `ops/specs/wp2043/do/so_nguyen_van.py:113–122`.

Chạy `python3 -B` đọc các trường của `cham_ci()` và thời điểm trong log thật, rc 0. Kiểu `ci` có năm dòng chấm, không có dòng thời gian. Riêng #2037 có 29/29 bộ trùng, nhưng khoảng từ `ĐĂNG KÝ` đến `TỔNG` là 3.511,23 giây, so với 2.636,05 giây ở nền. Hai khoảng này chỉ minh họa việc log trùng không chứng minh nhanh hơn.

Dòng 172 và 205 đã khai đúng giới hạn nên xếp P3.

**Đề nghị sửa:** Thu hẹp ô `ci` ở dòng 80 thành xác nhận khối lượng cho các bộ cùng chế độ. Giữ A5 là phép đo tốc độ tại máy. Kiểm lại bảng với cặp #2037, tránh phát sinh thêm ngưỡng tốc độ CI.

## 3. Kết quả kiểm độc lập

### Cặp thử và tự kiểm

Dùng đúng các đường dẫn và OID trong assignment.

```bash
python3 -B ops/specs/wp2043/do/so_nguyen_van.py may "$K" "$M/B1" "$M/T1" "$B" "$T"
python3 -B ops/specs/wp2043/do/so_nguyen_van.py --tu-kiem may "$K" "$M/B1" "$M/T1" "$B" "$T"
python3 -B ops/specs/wp2043/do/so_nguyen_van.py ci "$K" "$L/160961772026.log" "$C" "$T"
python3 -B ops/specs/wp2043/do/so_nguyen_van.py --tu-kiem ci "$K" "$L/160961772026.log" "$C" "$T"
```

| Phép đo | rc | Kết quả |
|---|---:|---|
| `may` | 0 | 8 DAT, 29/29 bộ, 340 dòng |
| `--tu-kiem may` | 0 | Nền và 15/15 DAT |
| `ci` với log dựng | 0 | 5 DAT, 28/29 bộ, 331 dòng |
| `--tu-kiem ci` | 0 | Nền và 14/14 DAT |
| Hai log sai SHA F01 | 1 mỗi lệnh | Đều trượt `nguon`, kể cả khi tự kiểm |

B1 mất 3.055,602 giây, T1 mất 2.371,062 giây, tỷ lệ 0,776. CPU Bash tương ứng 6.293,575 và 6.845,445 giây, chỉ tham khảo.

Cặp thử chiếm tổng cộng 5.426,664 giây, vượt 90 phút cho cả cặp. Khi thi công cần bố trí từng lượt `do.sh` riêng theo hạn phiên, vẫn giữ thứ tự T rồi B và điều kiện cùng máy.

### Log PR thật

Tôi kiểm 4 PR với 8 log `push`, tổng cộng 32 tổ hợp bằng `cham_ci()`. Mỗi PR chỉ nhận đúng một nguồn trong tập log được giao.

| PR | Nền được nhận | Kết quả `bo` | rc toàn lệnh |
|---|---|---|---:|
| #2037 | `08d1752` | DAT 29/29, 340 dòng | 1 |
| #2036 | `08d1752` | TRUOT riêng `ops/don_rac_test.py` | 1 |
| #2041 | `08d1752` | DAT 26/29, 222 dòng | 1 |
| #2042 | `34c8384` | TRUOT riêng `ops/kiem_ho_so_land_test.py` | 1 |

Cả bốn PR đều trượt `ke_hoach` và `phan_chung` đúng kỳ vọng.

Ba bộ khác chế độ của #2041 là `pretooluse_guard_test.py`, `subagent_ghi_detect_test.py` và `ci_provenance_test.py`. Bộ chấm in đủ cả ba. Log dựng chỉ khác chế độ `ci_provenance_test.py`. Dòng 88 đã khai giới hạn này.

`loi_json_thoi_gian()` không báo lỗi trên 15 log đã kiểm.

### Ca `long-nhau`

Bản thử HEAD `5d0ddb69b3c69ca239281b10b142ee6c232f8f52`, tree `1e0cd9726da57de3815ce5bfa022c12b1faee1c1`.

| Phép đo | Kết quả |
|---|---|
| `ca_wp2043()` | 25/25 |
| `dot_bien_wp2043()` | Nền xanh, 16/16 đúng tập |
| `dau-khong-noi` | Giết đúng đích |
| Tập tên độc lập | 46 tên, chênh lệch rỗng với T1 và log dựng |
| Thời gian hai hàm | 36,365 giây, rc 0 |
| Quan sát riêng `_long_nhau_het_gio()` | `True`, 10,153 giây, rc 0 |
| PGID/SID lớp ngoài và cháu | `6/6` và `7/7`, khác nhau |
| PID còn sống sau dọn | Không còn trong ba PID quan sát |

Bản thử có ba hạn 10, 40, 160 giây. Tôi chưa đo được nhánh máy chậm phải dùng lần thứ hai hoặc thứ ba. Không thấy căn cứ mở lại `nested-process-cleanup` trong phạm vi đã đo.

### Phạm vi và cổng

- `git diff --numstat 00e522e HEAD` tại a5 cho một tệp, +189/-9. `git diff --check` rc 0.
- Ruff 0.17.8, lint `--no-cache --select F` riêng tệp registry ở cả hai checkout đều rc 0. `loi_ruff_ci()` trả `([], 3)`.
- Diff bốn tệp bảo vệ từ mốc soạn tới SHA review rỗng.
- A1 tại máy nằm trước review mã, phù hợp M5. A1 trên CI chỉ phát sinh sau push hợp lệ. Cần giữ draft tới khi đủ bằng chứng bắt buộc theo M6, kể cả khi phép so CI chưa đo được.
- Windows `required` theo M3 bước 2. `full_mutant_audit` `required` theo M9.
- Các sửa đổi công cụ đo và bảng nghĩa vụ cần hoàn tất trước đóng băng. Không cần mở rộng write set thi công.

## 4. Bảng lớp

L1 là SHA `2cae841f23041fec7fd3294449150100f4d526b3`. L2 là SHA `cbe78603463c86b258c619f43f3ec7b0f7df6981`.

| `class_slug` | Finding mở | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng |
|---|---|---|---|---|
| `sample-group-classification` | F01, F06 | P2 | wp1963 r1 và L1–L4, wp2043 L1–L2 | Tách điều kiện nhận mẫu máy/CI. Kiểm đúng nguồn, đường nhanh, WP1460 và từng chế độ. F02, F03 đã đóng riêng. |
| `scope-delta-incomplete` | F04 | P2 | wp1963 L1, wp2043 L1–L2 | Đối chiếu đầy đủ nghĩa vụ r3 và phần bị gỡ sau L1, đặc biệt bản ghim công cụ. |
| `process-tree-cpu-accounting` | — | Đóng | wp2043 L1–L2 | Đã xác nhận giới hạn bằng `schedstat` và `RUSAGE_CHILDREN`, kiểm lại việc bỏ ngưỡng. |
| `ci-rerun-authority` | F07 | P2 | Mới L2 | Xác định quyền và allowance cho trạng thái hai job xanh nhưng thiếu phép đo tương đương. |
| `performance-evidence-scope` | F08 | P3 | Mới L2 | Đồng bộ lời khai với năm dòng thực sự được chấm ở kiểu `ci`. |

**4 lớp mở, 5 finding mở.** Tỷ lệ đóng lớp cũ là **1/3 = 33,3%**. Đây là một chuyển tiếp dưới 50%, chưa đủ hai chuyển tiếp liên tiếp.

`sample-group-classification` đã có hai lần kế thừa và hai lần xuất hiện ở wp2043. Theo ADR-0069 Q4, cần **dừng vá để xét lại cách làm và ghi mục sổ mới** neo `lop=sample-group-classification loai=dac_ta luot=2`. Lần xuất hiện tiếp theo của lớp này là dừng cứng.

Đây là lượt Codex thứ hai của revision 1. Không tự cấp lượt thứ ba cho cùng revision. Áp dụng riêng chốt finding ID lặp trên đường state và các trần Q2–Q4 trước khi tiếp tục.

## 5. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, cặp thử, tự kiểm có sẵn, loại hai log sai SHA, probe công cụ trên máy hiện tại, B7, ca và đột biến a5, tập tên, JSON thời gian, lint một tệp |
| `failed` | Các khẳng định F01, F04, F06, F07. Bốn PR đối chứng âm trả rc 1 đúng kỳ vọng |
| `skipped` | Không ghi nhận trong các phép nhắm đích đã gọi |
| `not_run` | Trọn `phan_chung()`, `--chay`, selftest đầy đủ, lint toàn kho, Windows thật, CI mới, audit đầy đủ, connector |
| `not_measured` | B lúc cấp lease, authority trực tuyến, receipt CI thật của T, retry trên máy chậm, hiệu năng runner thật, CPU đầy đủ cả cây |

Snapshot cuối giữ nguyên HEAD, tree, diff và index. Không có tệp untracked mới. Hash nội dung ignored của a5 không đổi. Giới hạn quan sát là hai mốc đầu và cuối, không chứng minh toàn bộ lịch sử ghi. Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
