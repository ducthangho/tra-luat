**Kết luận `changes_requested`** cho wp2195 r3/g1, lượt review mã 1. Có 4 finding thuộc 3 lớp, gồm 2 P2 và 2 P3.

Đã ghi [ket-qua.json](F:/tl-win/session_015Gtxrc8QRTPAKLNxuzaxUG/wp2195/runs/751fc6a5/ket-qua.json), đủ 12 khóa. `kiem-verdict` xác nhận **HỢP LỆ**, rc=0.

## 1. Đối tượng review

- HEAD `e56af527e504456cb6edbcb37838bdeec16efe36`
- Tree `7643c690d992ac5b9a2e7b78b7ddc4eefb6ab1bc`
- Cha `c1a018839ce381536be8330ded708785b876ce40`
- Lease `wp2195-r3-g1-google_antigravity`
- Review Class `sensitive`
- Reviewer `openai_codex / openai / codex_cli / machine`, run `751fc6a5`, sandbox `workspace-write`, checkout được giữ chỉ đọc.

Băm đặc tả, bản vá và hai script nghiệm thu đều khớp. HEAD, tree và trạng thái sạch giữ nguyên ở cuối lượt.

## 2. Findings

### M01 — P2 — Bước chép tệp hỏng vẫn cấp điểm

**Vị trí** [packet_loop_test.py:9366–9372](.claude/dev/packet_loop_test.py#L9366), `_gd_ban_sp`.

`Path.glob("*.py")` có thể nuốt lỗi liệt kê thư mục. Hàm tiếp tục ghi script và chạy ca mặc dù thiếu tệp đi kèm, vi phạm điều kiện G1.

**Tái hiện đã chạy** bằng `rv_glob.py`, tiêm đúng một `PermissionError` vào `os.scandir` trên thư mục chứa đột biến B02.

| Lượt bị lỗi | G có `launcher.py` | M₂ có `launcher.py` | Kết quả |
|---|---|---|---|
| G | Không | Có | `GIET` |
| M₂ | Có | Không | `GIET` |

Đây là đột biến thật được cấp điểm khi đối chứng không còn cùng tập tệp. Chưa chứng minh được đột biến trung tính nhận điểm qua đường này.

**Cách sửa và kiểm đóng lớp** — Liệt kê tệp bằng thao tác truyền lỗi ra ngoài, dùng chung danh sách tệp nguồn cho hai lượt và kiểm tra kết quả chép. Tiêm lỗi liệt kê trước từng lượt, đòi `TIN_DUNG_GIA`. Giữ đối chứng B02 không tiêm vẫn `GIET`. Tránh buộc mọi fixture phải có một tên tệp phụ cố định.

### M02 — P2 — Ca canh xanh khi sự cố CLI con chưa xảy ra

**Vị trí** [dòng 21800–21823](.claude/dev/packet_loop_test.py#L21800) và [21855–21862](.claude/dev/packet_loop_test.py#L21855), `_gd_tiem`, `_gd_kep_mgm`.

`den()` ghi `dem["trung"]` trước khi CLI con xác nhận đã tiêm lỗi. Thiếu tệp dấu làm phát sinh `CliSapDo`, sau đó được phân loại `TIN_DUNG_GIA`, đúng hạng mà hàng canh đang đòi.

**Tái hiện đã chạy** — Đổi riêng điều kiện `"check-ref-format" in argv` trong `_GD_CON` thành điều kiện không bao giờ khớp.

| Phép đo | Tiêm thật | Vô hiệu hóa |
|---|---:|---:|
| Mã thoát CLI con | 12 | 0 |
| Tệp dấu | Có | Không |
| `dem["trung"]` | `[1]` | `[1]` |
| Số lượt | 3 | 1 |
| Hạng | `TIN_DUNG_GIA` | `TIN_DUNG_GIA` |

`gd2065_kep_mgm` vẫn xanh đủ **14 hàng**. `gd2065_kep_canh` và `cham2181_khoa` cũng xanh. Đường `doc_tep` một lần có cùng cơ chế.

**Cách sửa và kiểm đóng lớp** — Tách việc chọn lượt khỏi xác nhận sự cố. Chỉ ghi lượt trúng sau khi đọc được tệp dấu. Kiểm thêm số lượt và nguyên nhân bác của từng hàng. Đột biến vô hiệu hóa riêng `git_con` hoặc `doc_tep` phải làm ca canh đỏ. Giữ nguyên cách xử lý `BoQua` và lỗi thật ở bước kẹp.

### M03 — P3 — Ca canh bỏ lọt kết quả mất thông điệp hai lượt M

**Vị trí** [dòng 21921–21926](.claude/dev/packet_loop_test.py#L21921), 21948 và 21957–21962.

Với kết quả `GIET`, ca canh truyền tiền tố rỗng vào `startswith`. Nhánh chạy chung nhiều tên ca còn bỏ dữ liệu ghi trình tự lượt.

**Tái hiện đã chạy** — Thay kết quả thành công của `_gd_kep` bằng `return "wrong"` trong bộ thử scratch. `gd2065_kep_canh` vẫn xanh. Khóa băm riêng vẫn có thể phát hiện thay đổi mã nguồn này.

**Cách sửa và kiểm đóng lớp** — Cho hai lượt M mang thông điệp phân biệt, kiểm cả hai trong kết quả và kiểm trình tự cho từng tên ca. Đột biến bỏ một thông điệp, đảo thứ tự hoặc trả chuỗi cố định phải bị bắt. Tránh khóa vào OID và đường dẫn tạm biến động.

### M04 — P3 — Rò trạng thái tiến trình sau ca canh

**Vị trí** [dòng 21471–21482](.claude/dev/packet_loop_test.py#L21471), 9366–9379 và 21837–21862.

`_sr_nap` vốn thêm đường dẫn vào `sys.path` mà không hoàn nguyên. Các lượt kẹp và ca canh mới khuếch đại tác động này.

**Tái hiện đã chạy** — `gd2065_kep_mgm` nguyên vẹn xanh sau 191,2 giây, để lại **21 mục mới trong `sys.path`**, cả 21 thư mục đã biến mất. Sau B02, `PathFinder.find_spec("packet_loop")` chọn bản đột biến trong thư mục M₂. Nạp lại bộ gốc cũng đổi giá trị thử `GIT_AUTHOR_NAME` thành `tl-test`.

**Cách sửa và kiểm đóng lớp** — Hoàn nguyên `sys.path` trong `finally` tại nơi nạp module, cô lập thay đổi môi trường Git khi nạp lại bộ gốc. So trạng thái trước/sau cả lượt xanh và lượt ném ngoại lệ. Giữ nguyên khả năng tìm dependency của script và cơ chế cô lập Git hiện hành.

## 3. Bảng lớp

Nguồn chung là lượt `ma-1`, SHA nêu ở mục 1.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng |
|---|---|---|---|---|
| `clamp-companion-copy-integrity` | M01 | P2 | Mở | Lỗi liệt kê ở G/M₂, đối chứng sạch |
| `guard-clamp-test-coverage` | M02, M03 | P2 | Mở | Vô hiệu hóa tiêm, bỏ thông điệp, kiểm trình tự |
| `guard-process-state-leak` | M04 | P3 | Mở | So đường dẫn import và môi trường trước/sau |

`guard-clamp-test-coverage` đã xuất hiện ở hai lượt review đặc tả theo hồ sơ r3. Lượt này đưa lớp tới lần thứ ba, cần checkpoint `xet_lai_cach_lam` theo ADR-0069 Q4. Không tự mở revision vượt trần.

## 4. Bằng chứng tự đo

Windows, Python 3.12.10, `-B`, `PYTHONUTF8=1`, TEMP/TMP trong `rvma`. Các script phản chứng nằm tại [rvma/r1](F:/tl-win/session_015Gtxrc8QRTPAKLNxuzaxUG/wp2195/rvma/r1).

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `git diff --numstat`, `git patch-id --stable` | 0 | Một tệp, +282/−7, patch-id `6655eca33a3094992c4576f7cea4fdc49a349cd2` |
| `rv_probes.py` | 0 | 2.487 mỏ neo của 2.438 đột biến khớp đúng một chỗ, 10/10 ca nhắm đích xanh |
| `rv_run2208.py` | 0 | Ba đột biến #2208 và `gd2065_sp_i` giết đúng đích, mỗi lần ba đối chứng xanh |
| `rv_canh.py` | 0 | `gd2065_t_canh_khong_doi_lop` bị giết đúng đích, tái hiện M02–M03 |
| `rv_glob.py`, `rv_mgmprobe.py`, `rv_confirm.py`, `rv_baseline.py` | 0 | Tái hiện các finding như trên |
| Ruff 0.17.8, `check --no-cache --select F` | 1/1 | Nền và ứng viên cùng 13 lỗi, hiệu đa tập rỗng hai chiều |
| `loi_ruff_ci()` | 0 | 3 phép kiểm, không lỗi |
| `packet_loop.py kiem-verdict` | 0 | JSON hợp lệ |

**Ảnh hưởng #2208** — Nền mới thêm 9 dòng, xóa 5 dòng trong tệp test so với `f2745ad6`. Không phát hiện xung đột mỏ neo hoặc thay đổi thứ tự tương đối của các ca và đột biến cũ.

**KHÔNG ĐO ĐƯỢC** — Model/effort thực sự phục vụ từng request, xác nhận lease trực tuyến và bộ Windows M3 đầy đủ.

**`not_run`** — Toàn bộ NT A2–A5 trên Windows, full mutant audit, CI và các gate hậu merge. Số liệu Linux trong handoff được giữ riêng, chưa tự chạy lại. Các lỗi dựng scratch ban đầu do thiếu fixture đã được bổ sung và chạy lại thành công.

## 5. Chốt Windows

Theo ADR-0060 M3, bước 1 không khớp vì đây là thay đổi mã test. **Bước 2 khớp**, do diff chạm `.claude/dev/**` và đặc tả khai `windows: required`. Dừng phân loại tại đây.

**Windows `required`**. M9 cũng khớp. Lời miễn riêng #2195 được ghi nhận theo chỉ thị giao việc. Các phép thử tập trung trên Windows chưa đủ để tuyên bố M3 xanh.

KET_LUAN: changes_requested
