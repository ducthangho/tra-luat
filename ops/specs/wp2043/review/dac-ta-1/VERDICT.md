# Review đặc tả wp2043 r1 — lượt `dac_ta` 1

**Đề nghị sửa. Có 5 finding P2 thuộc 3 lớp.** Bản thử chạy đúng các ca nhắm đích và tái hiện được bảng số liệu. Tuy nhiên, hợp đồng nghiệm thu còn nhận nhầm log CI, khai sai nguyên nhân biến động và bỏ sót nghĩa vụ của đặc tả tiền nhiệm.

## 1. Định danh

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `2cae841f23041fec7fd3294449150100f4d526b3` |
| Tree | `9ace97fbb2f82e0032f8a239553a79082010821b` |
| Spec SHA-256 | `442dd27b715dbb536c1bd035bd4efc6db15b458557aa00a5792ba75e287dd137` |
| Mốc soạn | `00e522e5defaf43051eb945a68da48f20251bb0f` |
| Revision / generation dự kiến | 1 / 1, chưa cấp lease |
| Review Class | `sensitive`, classifier xác nhận |
| Write set thi công | `.claude/dev/ci_dang_ky_test.py` |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` |
| Run | `d0e06514bdec4bca82549cf582f873da` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, sandbox `workspace-write`, review chỉ đọc |

`git show HEAD:ops/specs/wp2043-r1.md | sha256sum` và băm tệp checkout khớp nhau. `git rev-parse HEAD HEAD^{tree}` khớp ở đầu và cuối lượt.

## 2. Findings

### F01 · P2 · `sample-group-classification`

**Vị trí** — `ops/specs/wp2043-r1.md:74–81,127`, `ops/specs/wp2043/do/so_nguyen_van.py:41–54,63–84,125–131`.

**Bộ chấm nhận log CI của SHA khác B, kể cả log của commit sau B.**

Tôi giữ nguyên B1, T1 và hai OID của cặp thử, chạy lần lượt cả 11 log thật bằng lệnh sau.

```bash
python3 -B ops/specs/wp2043/do/so_nguyen_van.py \
  "$A5" "$B1" "$T1" "$LOG" \
  9446129966eefc534a5d2bf8ffb9f84b328a0524 \
  c5560ac607164b624f43655854f069bca2f93185
```

Các biến đường dẫn lấy từ assignment.

| Job | `CI_DANG_KY_DAU` trong log | Chấm | `--tu-kiem` |
|---|---|---|---|
| 160961772026 | `9446129` | rc 0, 9 DAT | rc 0, 17 DAT |
| 160958288287 | `783301a` | rc 0, 9 DAT | rc 0, 17 DAT |
| 160991794722 | `9bf300c` | rc 0, 9 DAT | rc 0, 17 DAT |
| Tám job còn lại | Các SHA khác | rc 1, `bo_ci` trượt | Không chạy lại |

`git log --first-parent -4 9bf300c` xác nhận thứ tự `783301a → 9446129 → 9bf300c`. Chính B có lượt đầy đủ, nên ngoại lệ đường nhanh không áp dụng cho cả hai log được nhận nhầm.

`cham()` chỉ so tên bộ, chế độ, N và nội dung. Nó không kiểm định danh nguồn log CI. Các phép tự kiểm cũng không canh lỗi này.

Cùng lớp còn có giới hạn ở câu dòng 160 về phát hiện chạy trùng bộ. `doc()` dòng 50 gán vào dictionary theo đường dẫn, nên một khối cùng tên xuất hiện lần nữa có thể ghi đè khối trước. Trên 13 log đã đọc, mỗi log có đúng 29 marker bộ, không thấy sự cố chạy trùng thực tế.

**Đề nghị sửa** — Ràng buộc log với SHA CI kỳ vọng, sự kiện, job và nguồn bằng chứng. Kiểm riêng điều kiện first-parent khi dùng ngoại lệ đường nhanh. Đếm số lần xuất hiện và thứ tự trước khi dựng dictionary. Dùng hai log thật vừa được nhận nhầm làm đối chứng âm.

### F02 · P2 · `sample-group-classification`

**Vị trí** — `ops/specs/wp2043-r1.md:77–80`, `ops/specs/wp2043/do/so_nguyen_van.py:12–17`, `.claude/dev/mcp_gh_test.py:310–339,767–768`.

**Nguyên nhân được khai cho `B7-xoa` sai.** Chênh lệch quan sát được phụ thuộc chế độ ghi bytecode.

Tôi dùng `python3 -B` trên bản sao tạm ngoài checkout, áp đúng đột biến `b7_bo_cam_ghi` có sẵn bằng `ap_dung_dot_bien()`, gọi hai ca gốc và lặp lại với hai trạng thái `sys.dont_write_bytecode`. Lệnh đo rc 0.

| Trạng thái | `B7-xoa` trên mutant | `B7-khong-ghi` trên mutant |
|---|---|---|
| `True` | Đạt | Đỏ đúng đích |
| `False` | Đỏ tại dòng 319 | Đỏ đúng đích |

Hai lần lặp cho cùng kết quả. Bản không đột biến xanh ở cả hai trạng thái. Ca `B7-xoa` còn chủ động ghim mtime bằng `os.utime` ở dòng 314–317.

`grep PYTHONDONTWRITEBYTECODE` trên 11 log cho thấy cả 11 đều có giá trị `1`. Workflow ghim biến này tại `.github/workflows/ci.yml:1078`, còn `do.sh:11–12` loại nó qua `env -i`. Cả hai log tại máy có thêm `B7-xoa`, cả 11 log CI đều không có.

Tôi cũng kiểm câu khẳng định về mọi dòng còn lại.

- Trong **log từng bộ**, sau năm mẫu che, chỉ còn khác biệt của `agy_route_test.py` và `don_rac_test.py` giữa các lượt cùng chế độ. Lịch sử Git xác nhận hai bộ có đổi mã.
- Trong **log phản chứng**, mỗi lượt có 38 dòng chẩn đoán WP1460 mang phiên bản Python. B1 ghi `3.13.18`, CI trên đúng B ghi `3.12.16`. Hai log CI 160961772026 và 160958288287 còn khác dòng `BỎ QUA` do GỐC khác nhau.

Năm mẫu không che mất số ca hay số đột biến trong các log được giao. Riêng `B7-xoa` che một khác biệt thật ở tập ca ngoài đích bị giết. Hai bên vẫn có 42/42 ca và 65/65 tập giết.

**Đề nghị sửa** — Đồng nhất chính sách bytecode với CI hoặc ghi rõ khác biệt và lý do cho phép. Thu hẹp phát biểu ở dòng 80 về đúng phạm vi log từng bộ. Phân biệt biến động môi trường, GỐC và chế độ khi mô tả phần phản chứng.

### F03 · P2 · `sample-group-classification`

**Vị trí** — `ops/specs/wp2043-r1.md:78`, `ops/specs/wp2043/do/do.sh:14–17`, `.claude/dev/ci_dang_ky_test.py:1385–1391`.

**Lời khai thiếu công cụ nào cũng dừng trước khi đo không đúng với `ssh-keygen`.**

Tôi chạy riêng nguyên văn vòng probe dòng 16 bằng Bash với PATH hệ thống.

```bash
env -i PATH=/usr/local/bin:/usr/bin:/bin \
  bash --norc -euo pipefail -c \
  "$(sed -n '16p' ops/specs/wp2043/do/do.sh)"
```

Kết quả có dòng `actionlint` trống nhưng vòng probe vẫn rc 0. Mã thoát của `echo` che mã thoát của `command -v`. Các công cụ khác còn được gọi lấy phiên bản ở dòng tiếp theo. `ssh-keygen` không được gọi lại.

Registry thực tế bắt buộc `/usr/bin/ssh-keygen` trên Linux. Tiền lệ `a63/a2_chay.txt:24,30` ghi `FileNotFoundError` với chính đường dẫn này, bộ WP1633 đỏ. `a2_rc.txt` ghi rc 1 sau 2.763 giây.

Cặp thử hiện tại có đủ công cụ. Lỗi này làm tiền kiểm không thực hiện được cam kết dừng sớm trên trạng thái đã xảy ra.

**Đề nghị sửa** — Kiểm mã thoát từng phép tìm công cụ trước khi in. Xác nhận riêng đường dẫn tuyệt đối và khả năng thực thi của `/usr/bin/ssh-keygen`. Kiểm tương tự việc lấy số nhân và độ sạch checkout. Cập nhật băm công cụ trước khi đóng băng.

### F04 · P2 · `scope-delta-incomplete`

**Vị trí** — `ops/specs/wp2043-r1.md:33–45,127,158–164`, `ops/specs/wp1963-r3.md:41,47,143–151`.

Bảng đổi phạm vi bỏ sót hai nghĩa vụ, trong khi dòng 44 khẳng định bảng r3 còn đúng ngoài các thay đổi đã liệt kê.

| Nghĩa vụ r3 | wp2043 r1 thực tế |
|---|---|
| Dòng 151 yêu cầu CI PR trên T có cùng tập tên ca, chế độ và số đếm từng bộ với T tại máy | A1 chỉ đối chiếu B/T tại máy và CI tham chiếu của B. A6 yêu cầu CI xanh, không yêu cầu đối chiếu nội dung tương ứng. |
| Dòng 41, 47 yêu cầu `do.sh` ghi RAM đỉnh và swap | Công cụ mới bỏ cả hai phép ghi. Bảng thay đổi chỉ nêu bỏ điều kiện swap. |

Tôi đọc lại `git show ad05d3c41f1ea82bb2806dfd1c79c2930c2bc2d8:ops/specs/wp1963-p3-r1.md` và `git show 45e227e:ops/specs/wp1963-r3.md`, rc 0. Hai băm lần lượt khớp `4ce987a4…` và `85697d0a…`.

Đối chiếu `do.sh` hai đời xác nhận tiến trình lấy mẫu và phần tổng hợp RAM đã biến mất. So sánh A1 xác nhận mất yêu cầu CI trên T.

Việc bỏ đối chiếu CI trên T có ý nghĩa thực tế. Chính cặp thử có một bộ khác chế độ giữa CI tham chiếu và phép đo tại máy, lại có khác biệt môi trường ghi bytecode ở F02.

**Đề nghị sửa** — Ghi rõ việc giữ hay bỏ đối chiếu CI PR trên T và việc ngừng thu RAM. Nếu giữ đối chiếu, quy định cách so khi base PR dịch chuyển và cách nhận diện chế độ. Nếu bỏ, ghi rõ giới hạn bằng chứng để chủ kho duyệt đúng phạm vi.

### F05 · P2 · `process-tree-cpu-accounting`

**Vị trí** — `ops/specs/wp2043-r1.md:158–161`, `ops/specs/wp2043/do/do.sh:19–21`.

A5 đặt ngưỡng cho CPU giây **cả cây tiến trình**, trong khi công cụ dùng `%U + %S` của Bash. Các tiến trình cháu bị thu hồi sau khi cha trực tiếp chết có thể không được cộng vào số này.

Tôi chạy `python3 -B` gọi đúng `_long_nhau_het_gio()` của a5 dưới Bash với `TIMEFORMAT` của `do.sh`, đồng thời đọc `/proc/<pid>/schedstat` và `resource.getrusage(RUSAGE_CHILDREN)`. Ca trả `True`, rc 0.

| Phép đo | CPU giây |
|---|---:|
| Tiến trình đối chứng | 0,009671 |
| Tiến trình lớp ngoài | 0,068776 |
| Cháu khác session | 0,009542 |
| Tổng quan sát của ba tiến trình con cháu | 0,087989 |
| `RUSAGE_CHILDREN` của tiến trình chạy ca | 0,079638 |

Ngay tổng quan sát trước khi các tiến trình kết thúc đã lớn hơn phần CPU con được ghi nhận. Đây là đường dừng thật mà A2 và A3 chủ động chạy.

Chưa có bằng chứng phần thiếu đủ lớn để đảo kết quả cặp thử. Sai biệt nằm ở đại lượng mà A5 tuyên bố đã đo.

**Đề nghị sửa** — Dùng phép đo bao trùm nhóm tiến trình và kiểm cả đường thu hồi lồng nhau, hoặc đổi tiêu chí thành CPU do Bash `time` ghi nhận, khai giới hạn và giữ ngưỡng tương ứng.

## 3. Kết quả kiểm độc lập

### Băm và cặp thử

`sha256sum ops/specs/wp2043/do/*` rc 0.

| Tệp | SHA-256 | Kết quả |
|---|---|---|
| `do.sh` | `e2bc847982f45382366d66df221cd3da0a34242253885d22261518e8178488d4` | Khớp |
| `registry-7.json` | `644b0734928106f2b752dcff5bf0e7ec80170caa24a8719cd5201a71ac3edea4` | Khớp |
| `so_nguyen_van.py` | `7ee38e02121f2027acc567678fc8f2294e3273aff679d006dc95380cfa584f15` | Khớp |
| `uoc_luong.py` | `b491dc652db920051e7c3956258fcabdda899523dcdf01a8aeb08dfd885521d4` | Khớp |

`python3 -B ops/specs/wp2043/do/uoc_luong.py` rc 0, tái hiện bảy dòng và trung vị 21,8 phút.

| Chỉ số | B1 | T1 | T/B |
|---|---:|---:|---:|
| Thời gian | 3.055,602 s | 2.371,062 s | 0,776 |
| CPU theo Bash | 6.293,575 s | 6.845,445 s | 1,088 |
| Bộ / dòng | 29 / 340 | 29 / 340 | Khớp sau che |
| Ca phản chứng | 2.276 | 2.323 | +47 |

Bản thử đã đo là `c5560ac607164b624f43655854f069bca2f93185`. Bản dời mốc là `b8174791b78c25bfcdea8b5f782396d45ac07dca`, tree `f67b75ed4ef47c701e1ff3590d59dd7a18357a21`. Hai diff có cùng `git patch-id --stable` là `0b37773faf132b984bf38a62b7c82b02ee8acf49`.

### A1–A4 và mục tiêu 7

| Phép kiểm | Kết quả |
|---|---|
| `so_nguyen_van.py`, log 160961772026 | rc 0, 9 DAT |
| `so_nguyen_van.py --tu-kiem` | rc 0, nền và 16/16 DAT |
| `ca_wp2043` trên a5 | 25/25 |
| `dot_bien_wp2043` | Nền xanh, 16/16 đúng tập |
| Tập tên lấy độc lập | 46 tên, chênh lệch với T1 bằng rỗng |
| Thời gian hai hàm tự kiểm | 36,22 giây, rc 0 |
| Sáu tổ hợp CLI nhắm đích không gọi `--chay` | Đều rc 2, không có dòng tổng |
| `loi_json_thoi_gian` | Không lỗi trên cả 13 log |
| `danh_gia_gate.khop` trên B1/T1 | Đạt cả hai luật |
| `danh_gia_gate.danh_gia` trên 11 log CI | 11 `passed` |

Phép so mới giữ được dòng `SỐ LIỆU: ca=28; đột biến=45` cùng chín dòng `TU KIEM PHAN HANG` có số đếm `2, 7, 2, 9, 2, 5, 15, 9, 9`. Hai biểu hiện G01 của lượt 4 đã được xử lý.

`nhan_phan_chung` kiểm đủ bốn điều kiện đã mô tả. Phát lại phần phản chứng của a2 qua hàm này cho 2.277 dòng trên tổng 2.313, bị từ chối đúng lý do. T1 có 2.323/2.323, được nhận.

**Dọn tiến trình lồng nhau.** Đo trực tiếp trên Linux cho thấy lớp ngoài và cháu có PGID/SID khác nhau, dấu dài 16 và 32 ký tự, quan hệ tiền tố đúng. Cháu bị dừng, tiến trình ngoài cây còn sống. Dấu dài của lớp trong không khớp môi trường của lớp ngoài. `git grep` không tìm thấy bên đọc biến này trong mã thực thi khác.

Ca `long-nhau` phụ thuộc việc cháu kịp ghi PID trong 10 giây. Lần quan sát riêng thấy cháu sau khoảng 0,15 giây. Chưa có bằng chứng chập chờn trên mẫu được giao. Runner quá chậm vẫn có thể làm ca lỗi trước khi đo được tính chất cần kiểm. Nên dùng tín hiệu sẵn sàng và phân biệt lỗi dựng ca với lỗi thu hồi.

### Chạy song song, A5 và A6

- Phản chứng thay đổi `os.environ`, `DA_NOI` và stdout trong interpreter riêng. Qua các đường ghi và fixture đã rà, chưa thấy ghi trực tiếp chung vào checkout hay Git index thật giữa hai phía. Chưa đo toàn bộ tranh chấp dưới tải.
- T1 bắt đầu phản chứng lúc `10:03:54.714Z`, bộ đầu lúc `10:03:54.716Z`. Có chồng lấp thực.
- `ke_hoach()` cho PR này trả ba nhẹ, một đủ. Đường audit thiếu diff cho một nhẹ do mảnh và ba đủ. `loi_workflow_dot_bien_du()` trả `[]`. Windows ép một luồng.
- Một cặp T rồi B đủ để quyết định ngưỡng của **chính cặp đó**. Chưa đủ để chứng minh mức giảm ổn định hoặc tách ảnh hưởng thứ tự chạy. Đặc tả đã giới hạn kết luận trên runner GitHub. Không nâng điểm này thành finding riêng.
- `git diff --numstat` trên bản thử cho một tệp, +186/-9. `git diff --check` rc 0. Kích thước nằm dưới cả trần dự phòng của ADR-0053.
- Ruff 0.17.8, `python3 -B -m ruff check --no-cache --select F .claude/dev/ci_dang_ky_test.py` rc 0 ở cả hai cây. Lint toàn kho rc 1, cùng 10.260 cảnh báo. `loi_ruff_ci()` trả `([], 3)`.

## 4. Authority và điều kiện dừng

- **B:** Diff từ mốc soạn đến SHA đặc tả không thay bốn tệp được ghim. `origin/master` cục bộ là `5fd2701a19aa134b11f5b60f22bce6251d84d320`, cũ hơn mốc soạn. Chưa xác minh được B tại thời điểm cấp lease, CI mới nhất hay người giữ tệp.
- **E5:** Phân loại thận trọng phù hợp ADR-0067. Cần chủ kho duyệt băm, cấp lease, audit và duyệt merge neo SHA. Không tự áp dụng audit uỷ quyền.
- **Windows:** `required` theo M3 bước 2 vì `.claude/dev/**` và dòng khai của đặc tả. Nghĩa vụ Windows local bổ sung cho CI.
- **`full_mutant_audit`:** `required` theo M9.
- **ADR-0069:** Bốn lệnh `packet_loop.py kiem-verdict` cho chuỗi `dac_ta-1` đến `dac_ta-4` của wp1963 đều rc 0. Ba lớp kế thừa được liệt kê đúng theo cách đếm bảo thủ đã công bố.

## 5. Bảng lớp

Nguồn lượt hiện tại là `2cae841f23041fec7fd3294449150100f4d526b3`. Lịch sử wp1963 lấy từ bốn verdict L1–L4, lần lượt trên `21261f4`, `b166ef4`, `32a82a6`, `45e227e`.

| `class_slug` | ID | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `sample-group-classification` | F01, F02, F03 | P2 | wp1963 r1, L1–L4, lượt này | Khóa nguồn log, môi trường và probe công cụ. Loại hai log sai SHA, xác minh B7 theo chế độ bytecode, kiểm tiền lệ thiếu công cụ. |
| `scope-delta-incomplete` | F04 | P2 | wp1963 L1, tái mở lượt này | Đối chiếu từng nghĩa vụ r1/r3 với A1–A6, công bố đầy đủ phần bỏ và phần giữ. |
| `process-tree-cpu-accounting` | F05 | P2 | Mới | Đo đúng phạm vi CPU hoặc thu hẹp lời khai. Đối chứng bằng ca thu hồi lồng nhau. |

**Ba lớp mở, năm finding mở.**

Hai lớp kế thừa còn lại đã kiểm riêng.

| Lớp | Kết quả |
|---|---|
| `nested-process-cleanup` | Đóng trong phạm vi Linux đã đo. Ca dương và đột biến ghi đè dấu cho kết quả đúng. |
| `result-collection-on-failure` | Đóng trong phạm vi nghiệm thu đã xét. A5 loại mẫu đỏ, phép phát lại a2 xác nhận nhận diện kết quả thiếu. |

`swap-sample-evidence` không còn điều kiện nghiệm thu tương ứng. `ruff-evidence-scope` đã được đối chiếu riêng theo từng phạm vi.

Theo ADR-0069 Q3–Q4, `sample-group-classification` có hai lần kế thừa và xuất hiện lần thứ ba ở lượt này. **Dừng vá để xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` mới** với `lop=sample-group-classification loai=dac_ta luot=1`. Chưa chạm dừng cứng lần năm. Tỷ lệ hội tụ lượt đầu của packet mới là `N/A`.

## 6. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, cặp thử đúng nguồn, tự kiểm có sẵn, ca và đột biến a5, tập tên, consumer, kế hoạch PR/audit, lint một tệp, delta lint toàn kho, chuỗi verdict tiền nhiệm |
| `failed` | Các khẳng định F01–F05, bare lint toàn kho ở cả hai cây với cùng nợ nền |
| `skipped` | Không ghi nhận trong các phép thử nhắm đích đã gọi |
| `not_run` | Trọn `phan_chung()`, `--chay`, selftest đầy đủ, Windows thật, CI mới, `full_mutant_audit`, connector |
| `not_measured` | Authority trực tuyến, lease, B thực, hiệu năng lặp lại trên runner GitHub, RAM đỉnh và thu hồi khi lớp ngoài bị giết đột ngột |

Snapshot cuối giữ nguyên HEAD/tree, không có diff tracked, staged hay untracked. Thư mục ignored `.codex/` đã hiện diện từ đầu. Không sửa checkout, không commit, không ghi GitHub, không gọi mạng.

KET_LUAN: changes_requested
