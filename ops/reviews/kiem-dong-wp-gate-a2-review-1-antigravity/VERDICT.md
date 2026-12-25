Đang chạy song song bộ test và đột biến trên Windows, kiểm tra tĩnh/đối chiếu N13–N14/N19, bộ thu trên toàn bộ ref cục bộ và các đột biến dò răng bổ sung; sẽ tổng hợp verdict khi các tác vụ nền hoàn tất.
Các kiểm tra tĩnh (N13, N14, N19, AST proxy thay ruff chưa cài, edge cases của `doc_noi`/`_cua_ai`/`doc_yaml`) đã xong; bộ test và đột biến dò răng đang chạy lại ngoài sandbox vì sandbox chặn MSYS2 `sh.exe` (`0xC0000022`) khi `git clone`. Đang chờ kết quả từ các tác vụ nền còn lại.
Đã huỷ bản quét cũ bị lặp `doc_noi` 383 lần và khởi chạy bản tối ưu để đo nhanh trên 1.553 ref cục bộ; đang chờ hoàn tất cùng bộ test đầy đủ và các đột biến dò răng.
`task-83` đang chạy tốt (đã qua `#1236`, `#1473`, `#1462`, trung bình ~2–5 giây/Issue trên 1.553 ref cục bộ); `task-68` vẫn đang chạy tuần tự 19 đột biến dò răng cùng lúc với `task-67`. Chờ thông báo hoàn tất.
Đã có kết quả của 15 Issue mục tiêu từ `task-83` (khớp spec 6.1 trên 1.553 ref cục bộ, 0 blob ở hai đường dẫn, 0 `SAI_KIEU`, 0 `unspaced #`); đang chờ phần quét trọn 386 Issue, `task-68` và `task-67` kết thúc.
`task-83` đã quét xong trọn 386 Issue trên 1.553 ref cục bộ: `PICK:OK` 337, `PICK:ql3_lease_hong` 12, `lease_hong` 14, `lease_mo_ho` 20, `khong_thay_lease` 3, 0 ngoại lệ bất ngờ (tổng ~1,9–6,5 giây/Issue). Đang chờ `task-67` và `task-68` hoàn tất.
`task-68` (19 đột biến dò răng bổ sung) đã xong: **8 KILLED**, **11 SURVIVED** (trong đó P08/P09 tương đương, P04 đã bị giết ở `rkdw_tim_khoa`, các mục còn lại chủ yếu là nhánh chưa có vế test ngoài bảng N1–N12 như biên `n=5`, `ops` là tệp, blob hai đường dẫn, `nha_lease` nhiều đường dẫn, giờ cấp một phần và cờ `--full-history`/`--no-renames`/`--no-merges`). Đang chờ `task-67` (bộ test đầy đủ trên Windows) hoàn tất.
`task-67` đã chạy quá 600 giây (gồm 40 ca + 304 đột biến + 9 tự kiểm = 353 tiến trình con qua `ThreadPoolExecutor(4)`, trước đó chia CPU với `task-68` và `task-83`; script chỉ in kết quả ở cuối). Hiện không còn tác vụ nền nào khác tranh CPU, tiếp tục chờ `task-67` kết thúc.
### Định danh & Preflight

- **Vai trò:** Reviewer MÃ lượt 1 — `kiem-dong-wp-gate-a2` (Issue #1879)
- **Provider / Model / Surface / Transport:** `google_antigravity` / `Gemini Helium (XHigh)` / `antigravity` CLI / local (chỉ đọc)
- **SHA ứng viên `H`:** `ae80256d8ee7e92ea1590d2adf86d48c49f2a10e` · **tree:** `760359f3a10d4af757146e32a07822f5625b3f58`
- **Cha / `base_sha`:** `e9f0d38190faeabe34ce207937b002adebd1af89` · **tree:** `83efbabd1b1396b7db82993582177f29cd85aa86`
- **Worktree sau review:** sạch (`git status --short` rỗng, `HEAD` và `tree` không đổi)
- **Đặc tả đóng băng:** `580c07139ba6c7da0c55a438bc1289af7313dec7:ops/specs/kiem-dong-wp-gate-a2-r2.md` · **sha256:** `8c06f7ccc44c3976762513f691bbbec097c972fa3f9496115ddcb65a4e0b725a` (khớp `spec_hash`, `spec_sha256_required`, `spec_blob` `32dc3b54f36ffcd780dfa474ad45e629d60d4df3` trong lease `483739e5bde663fe1c472b74e0bbb75026c6e12f:ops/leases/kiem-dong-wp-gate-a2-r2-g1-claude.yaml`)
- **Diff & trần kích thước:**
  - `git diff --numstat e9f0d38190faeabe34ce207937b002adebd1af89 HEAD`:
    - [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/ops/kiem_dong_wp_gate.py): `+206 / -12`
    - [kiem_dong_wp_gate_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/ops/kiem_dong_wp_gate_test.py): `+280 / -5`
    - Tổng thêm: **486 / 560** (khớp lời khai, trong `nang_tran` mục 7 và lease). Trùng khớp cả khi diff từ `continuation_base` `679d621a0f2a48bc47a15afc313e052aace76070`.
  - `_spec_merge` của [packet_loop.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/.claude/dev/packet_loop.py) đọc đặc tả đạt (64.172 byte). `nang_tran` (`tran_cu`, `tran_moi`) khớp nguyên văn. Mục 3 và mục 5 đều đủ 3 mục.
- **Môi trường:** Windows, Python `3.12.10`, `ruff` không có trên máy.

---

### Phân loại Windows (`ADR-0060` M3, đúng thứ tự) & M9

1. **Làn lưu trữ (M8)?** Không — diff sửa mã `ops/kiem_dong_wp_gate.py` và `ops/kiem_dong_wp_gate_test.py`.
2. **`required`?** **CÓ — dừng tại bước 2:** đặc tả khai `windows: required`, và diff thêm/sửa 6 dòng chứa `subprocess` trong tệp `*.py` (`_chay`, `git` ở [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/ops/kiem_dong_wp_gate.py#L119-L141) và `subprocess.TimeoutExpired` ở [kiem_dong_wp_gate_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/ops/kiem_dong_wp_gate_test.py#L630)).
   - Chốt: **`windows: required`**.
   - **M9 (`full_mutant_audit`):** diff chạm `ops/**/*.py` ⇒ `full_mutant_audit` bắt buộc trên CI.

---

### Kết quả kiểm chứng & đối chiếu lời khai executor

| Hạng mục | Trạng thái | Bằng chứng đo trực tiếp |
|---|---|---|
| `python ops/kiem_dong_wp_gate_test.py --chi-tiet` (Windows) | **passed** (`rc=0`) | `CA: 40/40 dat` · `DOT BIEN: 304/304 bi giet dung ly do` · `TU KIEM PHAN HANG: DAT (9 dot bien)` · `TONG: DAT` (19m07s, 0 fail, 0 skip). Chạy ngoài sandbox vì sandbox chặn MSYS2 `sh.exe` (`NtCreateDirectoryObject ... 0xC0000022`) khi `git clone`. |
| `git diff --numstat` vs `base_sha` | **passed** (`rc=0`) | `206 12` + `280 5` = **486 dòng thêm / 560**. |
| N13 / N14 (đối chiếu bảng đột biến & sửa phần A1) | **passed** | `205` đột biến A1 → `304` (bỏ duy nhất `QL_thieu_lease_la_10`, thêm đúng `100` tên khớp 1-1 bảng N1–N12, `0` đột biến A1 bị đổi, `0` neo sai). Phần A1 của tệp test chỉ có 4 loại sửa mục 5.2 cho phép. `SO_DOT_BIEN = 304`. Mục `MOI` trong [ci_dang_ky_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/.claude/dev/ci_dang_ky_test.py#L89) khớp mẫu đầu ra. |
| N19 (đặc tả, lease, `nang_tran`, `_spec_merge`) | **passed** | `spec_hash`, `spec_sha256_required`, `spec_blob`, `base_sha`, `tran_cu`/`tran_moi` và `_spec_merge` đều khớp. |
| `ruff F` | **`KHONG_DO_DUOC`** (`not_run`) | `ruff` không được cài (`python -m ruff` / `where.exe ruff` không tìm thấy). Kiểm AST proxy thay thế: cú pháp OK, 0 import thừa, 0 biến cục bộ thừa, 0 F541, 0 hàm trùng tên ở cả 2 tệp (không thay thế `ruff` thật). |
| `git fetch origin '+refs/heads/*:refs/remotes/origin/*' '+refs/tags/luu-tru/*:refs/tags/luu-tru/*'` | **`KHONG_DO_DUOC`** (`not_run`) | Sandbox chặn ghi `.git/FETCH_HEAD` (`Permission denied`). Đã chuyển sang đo bằng tập ref cục bộ có sẵn (`1.553` ref: 521 nhánh, 1.032 tag `luu-tru/*`, có `master`, kho không nông). |
| Bộ thu trên Issue thật (ref cục bộ, `nha_lease=None`) | **passed** (trên tập ref cục bộ; phần so `G`/`nha_lease` là `KHONG_DO_DUOC`) | `_quet` 1.553 ref / 1.506 cây / 1.527 blob (11 MB): **2,86 s**; `doc_noi` toàn bộ 1.527 blob: **9,27 s**; 0 blob ở >1 đường dẫn, 0 `SAI_KIEU`, 0 CRLF, 0 `#` dính số. 15 Issue mục tiêu (`tim_lease` nguyên bản, 1,91–6,47 s/Issue): `#1547`→`9ad253b1` (OK), `#1578`→`478c6b2c` (`ql3=lease_hong`), `#1695`→`99c6a3f3` (vắng `nha_lease`), `#1788`→`a5ac037b` (vắng `nha_lease`), `#1446`→`3713b4bf` (`operator`), `#1852`→`9141476f`, `#1236`/`#1473`→`lease_mo_ho` (`Q3.8`), `#1462`→`lease_mo_ho` (`Q3.9`), `#1466`→`lease_mo_ho` (`Q3.7`), `#1674`→`5d0c3fdf` (`ql3=lease_hong`), `#1819`→`khong_thay_lease`, `#1878`→`979c64be`, `#1879`→`f8266161`, `#484`→`lease_hong` (`Q3.4`). Quét trọn **386** Issue (`doc_noi` cache, `_ban_cu`/Q3.4–Q3.10 thật): `PICK:OK` 337, `PICK:ql3_lease_hong` 12, `lease_hong` 14, `lease_mo_ho` 20, `khong_thay_lease` 3, **0 ngoại lệ bất ngờ**. |
| Đột biến dò răng bổ sung (bản sao ngoài repo, 19 probe) | **8 killed / 11 survived** | Bị giết: `P01` (`b.count==1`), `P02` (neo cuối `_DONG_ISSUE`), `P03` (bỏ resolver timestamp ở `doc_noi`, bởi `rkdw_tim_khoa`), `P10` (`hong` check ở `packet_khac`), `P11` (`cua_n` check ở `packet_khac`), `P12` (`strip()` ở `da_bi_thay_the`), `P14` (`_ngay(h)` ở `han`), `P15` (xếp theo `(path, oid)` ở `ke`). Sống: `P08`/`P09` tương đương, `P04` đã bị giết ở `rkdw_tim_khoa`; 7 probe còn lại ghi ở `F02` (P3). |
| N15 (ref mới fetch + `--lay` + đối chiếu M8 `G` / `nha_lease`) | **`KHONG_DO_DUOC`** (`not_run`) | Thiếu fetch mạng và readback `G` / `nha_lease`. |
| N16 (đo xen kẽ 3×3 Linux & ASUS với `--readback`) | **`KHONG_DO_DUOC`** (`not_run`) | Chỉ có số đo `tim_lease` đơn lẻ trên Windows (1,91–6,47 s/Issue, không có nền Linux và `--readback`). |
| N17 (cặp lượt Windows M3(a)(b)(c) nền + ứng viên cùng một lệnh) | **`KHONG_DO_DUOC`** (`not_run`) | Lượt này chỉ chạy ứng viên `H` (chưa chạy cặp với nền `e9f0d38` trong cùng lệnh). |
| N18 (`full_mutant_audit` CI) · N14 (`ci_dang_ky_test.py` trọn bộ) | **`KHONG_DO_DUOC`** (`not_run`) | Không có quyền đọc CI GitHub trong phiên này; chưa chạy trọn suite `ci_dang_ky_test.py` (chỉ xác minh mục `MOI`). |

*Phân tách trạng thái:* `passed` (test 40/40, đột biến 304/304, tự kiểm 9/9, numstat, N13/N14 tĩnh, N19, quét 386 Issue ref cục bộ) · `failed`: không · `skipped`: 0 trong bộ test · `not_run`/`KHONG_DO_DUOC`: `ruff F`, `git fetch`, N15 đầy đủ, N16, N17, N18, `ci_dang_ky_test.py` trọn bộ.

---

### Đánh giá 7 chỗ executor tự chọn

1. **gitlink `ops/leases`** ([kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/ops/kiem_dong_wp_gate.py#L604-L614)): đọc cây `ops` trước rồi kiểm mode `!= b"40000"` — đúng và bắt buộc để không nhầm gitlink thành vắng; có ca test.
2. **blob ở hai đường dẫn** (`nguon` L699 và `cu` ở `_ban_cu` L660): `nguon` lấy `min` theo `_byte` trong ref nhỏ nhất, khớp Q3.10; `_ban_cu` loại theo OID blob khớp chữ Q3.4; kho thật có **0** blob ở >1 đường dẫn.
3. **giờ cấp một phần** (`gio_s = [gio[x] for x in S if x in gio]`, L706): fail-closed (`lease_mo_ho`) khi một phần tử của `S` có giờ hợp lệ sớm hơn lease ngoài `S`, không bao giờ chọn sai; chưa có vế test riêng (xem `F02`).
4. **hạn đọc bằng `_ngay`** (L716): chặt hơn `datetime.strptime(str(v), ...)` của `_d5_lease_until`, cần thiết để `max(han.values())` theo chuỗi đúng thứ tự thời gian; được `P14` xác nhận có răng. (Chấp nhận `0`/`False` falsy qua `or` giống hệt `_d5_lease_until`; 0 blob thật gặp.)
5. **`nha_lease` nhiều đường dẫn** (L714): xếp `duong` theo `_byte` và chọn `nha[0]`, tất định; chưa có vế test riêng (xem `F02`).
6. **gỡ `--lease` trước `main`** ([kiem_dong_wp_gate_test.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/ops/kiem_dong_wp_gate_test.py#L600)): `co[:4] + co[6:]` giữ nguyên `BoiCanh.chay` của A1, bảo toàn N14; `Q3_lease_van_bat_buoc` vẫn bị giết.
7. **năm vế thêm**: đều siết thêm kiểm tra (gitlink `ops/leases`, `da_bi_thay_the: "\ud800"`, `spec_hash: 0x`+5000 `f`, v.v.), không nới A1.

Ghi chú không phải lỗi chặn: dòng 239 tệp test còn `(["--lease", x] if x else [])` thừa vô hại sau khi bỏ `None`; `git()` luôn mở `TemporaryFile` cho `tv` kể cả khi `vao is None`; `_ban_cu` truyền `*nhieu` qua argv (Issue dài nhất `#55` là 2.510 ký tự, xa trần 32.767 của Windows).

---

### Bảng lớp (`ADR-0068`) & Findings

*Lưu ý đếm lượt theo mục 10 đặc tả:* cả `tim-lease-va-ref-mu-sau-don-rac-d4` và `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` đã có **3** lần (đặc tả lượt 1 đã ghi `xet_lai_cach_lam`); hai P3 dưới đây là lần **thứ 4** (cần ghi mục sổ `xet_lai_cach_lam` mới nếu mở vòng vá/xử lý theo lớp; lần thứ 5 là dừng cứng). Theo `ADR-0060` M1, trước khi merge hai P3 phải đóng có bằng chứng hoặc chủ kho miễn neo đúng SHA `ae80256d8ee7e92ea1590d2adf86d48c49f2a10e`.

| ID | `class_slug` | Mức | Đóng/Mở | Vị trí & bằng chứng tự đo | Quét cả lớp |
|---|---|---|---|---|---|
| F01 | `tim-lease-va-ref-mu-sau-don-rac-d4` | P3 | Mở | [kiem_dong_wp_gate.py](file:///C:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-code-1/w/ops/kiem_dong_wp_gate.py#L577): `_DONG_ISSUE` cho phép 0 khoảng trắng trước `#` (`[ \t]*(?:#[^\r\n]*)?`). Đo trực tiếp với `b"packet_issue: 2#1\nlease_id: x\n"` (`N=1`): `doc_noi` đọc thành chuỗi `'2#1'`, nhưng `_cua_ai` trả `"khac"` thay vì `"hong"`. **Nguồn gốc từ chính regex Q3.3 của đặc tả đóng băng** (mã làm đúng đặc tả); **0/1.527** blob thật dính. | Đã quét đủ `doc_noi`/`_cua_ai` (BOM, `+1`, `010`, `02`, `1:2`, `!!merge`, alias merge, khoá vòng, `!!timestamp`, `!!binary`, `9`*5000, `.nan`, NUL, 2 tài liệu, UTF-8 hỏng, `\r`/`\r\n`, chuỗi thoát khoá, `role: yes`, khoá trùng): không phát hiện lỗi P0–P2 nào khác. |
| F02 | `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | P3 | Mở | Trong 19 đột biến dò răng ngoài bảng N1–N12, 7 nhánh không tương đương sống (mã đúng, đặc tả không đòi đột biến riêng): `P13` (`gio_s` một phần trong `S`), `P16` (`nguon` chọn đường dẫn nhỏ nhất khi một blob ở 2 đường dẫn cùng ref), `P18` (`ops` là tệp/symlink không phải cây), `P19` (biên đúng 5 nguồn ở `_ly_do`, `con > 0` vs `con >= 0`), `P20` (`nha_lease` có 2 blob của `S`), `P05` (`--full-history`), `P06` (`--no-renames`). | Đã đối chiếu trọn 100 đột biến A2 (304/304 bị giết) + 204 đột biến A1 + 19 probe bổ sung (`P08`, `P09` tương đương; `P04` đã bị giết ở `rkdw_tim_khoa`; `P07` đặc tả ghi rõ không dựng ca). |
| — | `so-do-nen-troi-va-sai-so-l1-l5` | — | Không phát sinh | Không có sai số nền mới trong phạm vi đo được của phiên này (`#55` khớp 2.510 ký tự; 15 Issue mục tiêu khớp bảng 6.1 khi vắng `nha_lease`). | Số liệu chưa đo lại với fetch mới đã đánh dấu `KHONG_DO_DUOC` ở N15–N18. |
| — | `duong-dan-khong-tuong-thich-windows` | — | Không phát sinh | Toàn bộ 40/40 ca và 304/304 đột biến đạt trên Windows; kiểm `TEN_WIN` trên các đường dẫn trong phần A2 của tệp test sạch. | — |
| — | `ro-token-env-tien-trinh-con-test` | — | Không phát sinh | `chay_con` lọc `BI_MAT` và `ENV_PROBE` trong `chay_mot_ca` chạy trên toàn bộ 353 lượt con không rò biến nào. | — |
| — | `trich-m8-don-rac-va-mien-cong-khong-kha-thi`, `sai-luat-hieu-luc-adr0062`, `write-set-tran-adr0053-va-tham-quyen-e5` | — | Không phát sinh | Không nằm trong phần mã sửa của A2; diff chỉ chạm 2 tệp trong write set, `numstat` 486/560. | — |

Tổng finding mở: **0 P0, 0 P1, 0 P2, 2 P3**. (Đủ điều kiện `APPROVE` lượt review mã; **chưa đủ điều kiện merge** vì còn thiếu N15–N18, `ruff F`, `ci_dang_ky_test.py` trọn bộ và đóng/miễn 2 P3 theo `ADR-0060` M1/M6.)

VERDICT: APPROVE
