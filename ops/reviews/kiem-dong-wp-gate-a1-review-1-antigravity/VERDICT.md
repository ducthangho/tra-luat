Đã hoàn tất đối chiếu tĩnh `Q1`, `QR`, `QL`, `Q2`, `Q4`, `Q5`, `2.1`, `N1–N27`, kiểm tra `ruff --select F` (`All checks passed!`), đo `git diff --numstat c423bf0 HEAD` (`1542 / 1550` dòng thêm) và kiểm `N31` cục bộ. Đang chờ hai tác vụ nền chạy xong trên Windows: bộ test gốc `python ops/kiem_dong_wp_gate_test.py` và loạt đột biến độc lập của reviewer trên bản sao ngoài repo (lần chạy đầu của bộ test trong sandbox bị chặn MSYS `sh.exe` khi `git clone` cục bộ với mã `0xC0000022`, nên đã chạy lại ngoài sandbox).
Đang chờ bộ test gốc `python ops/kiem_dong_wp_gate_test.py` (chạy nền trên Windows) hoàn tất. Trong lúc đó, loạt đột biến độc lập và quét lớp tĩnh đã phát hiện chắc chắn một lỗi chặn trên Windows tại [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L240) (`ops/leases/con/wp1.yml` chứa tên thiết bị dành riêng `con` của Windows, làm `git fast-import` báo `fatal: invalid path`) cùng vài điểm cần kiểm chứng thêm sau khi bộ test gốc trả kết quả.
Đang chờ tác vụ kiểm chứng bản sửa `ops/leases/nhanh_con/wp1.yml` trên bản sao ngoài repo (kèm đột biến bỏ `100755`) hoàn tất. Bộ test gốc `python ops/kiem_dong_wp_gate_test.py` trên Windows đã kết thúc với `rc=1`: `CA: 27/28 dat`, `DOT BIEN: 197/205 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DO` — toàn bộ lỗi đều từ đường dẫn `ops/leases/con/wp1.yml` tại [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L240).
## Biên bản Review MÃ — Lượt 1 (`kiem-dong-wp-gate-a1`, Issue `#1878`)

### 0. Preflight, định danh, Windows M3 và kết quả kiểm

- **Exact `reviewed_sha`:** `a5874c0bc474094fd73e64d260d1b761eea943a9` (hai commit `e2ae84a` + `a5874c0` trên cha/base `c423bf06d88f3fbf4b915995f9545c6619d6cdbd`; `continuation_base` `77408e2547f1bec84a1e60bcb70f5f7a5da02ab4` là tổ tiên của `c423bf0`, `rc=0`)
- **Exact `HEAD^{tree}`:** `4ebbe9db4db126cdbb8711c9b5209ba45175c6af`
- **Worktree đầu/cuối:** sạch (`git status --short` rỗng, không ghi/sửa tệp trong repo; mọi script dò và bản sao đột biến nằm ở `C:\Users\admin\.gemini\antigravity-cli\brain\b19d036a-9080-4284-9d3e-e831117233a7\scratch\`)
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, `model` (lựa chọn phiên): `Gemini Helium (XHigh)` (`serving_model`/`serving_effort`: `KHONG_DO_DUOC` theo `ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, chỉ đọc, môi trường Windows (`Python 3.13.1`, `os.name='nt'`)
- **Phân loại Windows (`ADR-0060` M3, đúng thứ tự):**
  1. Không phải PR làn lưu trữ M8 → xét tiếp.
  2. Diff chạm `.claude/dev/ci_dang_ky_test.py` (`.claude/dev/**`), thêm mã Python dùng `os.name`, `subprocess`, `os.sep`, `pathlib`, `encoding=`, và đặc tả/lease khai `windows: required` ⇒ **`required`** (khớp `packet_loop._phan_loai_windows` = `required`; M9 `_cham_m9` = `True`).

**Kết quả kiểm (`passed` / `failed` / `skipped` / `not_run` / `KHONG_DO_DUOC`):**

| nhóm | lệnh / phép kiểm | rc | bằng chứng dương / kết quả |
|---|---|---:|---|
| `passed` | `git diff --numstat c423bf0 HEAD` | `0` | `.claude/dev/ci_dang_ky_test.py` `1/0`, [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate.py) `654/0`, [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py) `887/0` ⇒ tổng **1.542 / trần 1.550** (dư **8 dòng**; hai tệp mới LF thuần, `has_CR=False`, `ends_LF=True`) |
| `passed` | `python -m ruff check --select F ops/kiem_dong_wp_gate.py ops/kiem_dong_wp_gate_test.py` | `0` | `All checks passed!` |
| `passed` | Kiểm SHA-256 đặc tả `e6971a85:ops/specs/kiem-dong-wp-gate-a1-r2.md` & đối chiếu lease `d0136c1` | `0` | `2bbfde35f8fbde7b5b6b59734c2b5511dee0729516efb6ff3552b1ef0c1dcd19` (79.634 byte, khớp `lease.spec_hash`), `write_set_hash` khớp `538c0821b676c1d4672b0504a062f0043f05b941c16d693a090171c8532130fe`, `packet_loop._spec_merge` khớp nguyên byte, mục 3 == mục 5 (4 mục), mã không chạm tệp 4 |
| `passed` | Đối chiếu tập tên đột biến đặc tả §6 ↔ `DOT_BIEN` trong test | `0` | **205/205** tên duy nhất khớp 1–1 (`in spec not test = []`, `in test not spec = []`); `28` ca `rkdw_*`; `9` `TU_KIEM` |
| `passed` | Đối chiếu parity `doc_yaml` ↔ `packet_loop._yaml_cay` (12 ca biên), `thu_mien` ↔ `packet_loop._doc_mien_cong` (14 ca biên), `git for-each-ref` CRLF, `GIT_CONFIG_GLOBAL=/dev/null`, HTTP `308`, `MOI`/`tim` của [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/.claude/dev/ci_dang_ky_test.py) | `0` | `doc_yaml` khớp `SAME` 12/12; `thu_mien` khớp đúng hành vi 14/14; `for-each-ref` `has CR: False`; `git config` với `/dev/null` `rc=0, stderr=b''`; `308` bị bác (`readback_hong HTTP 400`, không theo chuyển hướng); `MOI` và `tim()` nhận tệp test |
| `passed` | Dọn tệp tạm sau chạy (`C:\WINDOWS\TEMP`) | `0` | `leftover kdwg dirs: []` |
| `failed` | `python ops/kiem_dong_wp_gate_test.py` (ngoài sandbox, Windows, `6m8s`) | `1` | `CA: 27/28 dat`, `DOT BIEN: 197/205 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DO` — cả **9** lỗi (`rkdw_lease_blob` + 8 đột biến của nó) đều do `fatal: invalid path 'ops/leases/con/wp1.yml'` (**F01**) |
| `skipped` | — | — | `0` |
| `not_run` | `python .claude/dev/ci_dang_ky_test.py` trọn bộ (N27 phần sau); N29 cặp lượt ASUS (`T1` hai lượt + `T2` ứng viên) | — | Không chạy trọn `ci_dang_ky_test.py` (>17 phút trên Ubuntu); chỉ kiểm trực tiếp `MOI`, `tim()` và `rkdw_dang_ky` (đạt) |
| `KHONG_DO_DUOC` | N28 (readback thật của `#1852`, `#1806`, `#1758`, `#1769`, `#1790`, `#1507`, `#1846`), N30 (`ci-dot-bien-du.yml` / K7), nội dung `issuecomment-8025909735` (duyệt `nang_tran` trong lease), `serving_model`/`serving_effort` (`ADR-0065`) | — | Sandbox không truy cập mạng GitHub |

*(Ghi chú môi trường: lần chạy đầu `python ops/kiem_dong_wp_gate_test.py` trong sandbox bị chặn ở `git clone` cục bộ do MSYS `sh.exe` trả `NtCreateDirectoryObject(\BaseNamedObjects\msys-2.0S5-...): 0xC0000022`, ra `CA: 5/28`, `DOT BIEN: 34/205`, `TU KIEM: DO`; nên đã chạy lại ngoài sandbox và thu kết quả thật trên Windows ở bảng trên.)*

---

### 1. Findings

#### `F01` — **P1** — `duong-dan-khong-tuong-thich-windows`
- **Vị trí:** [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L240)
- **Cơ chế:** `rkdw_lease_blob` dựng đường dẫn giả `ops/leases/con/wp1.yml`. `con` là tên thiết bị dành riêng của Windows (`CON`); Git for Windows mặc định `core.protectNTFS=true` (đã đo `git config --show-origin --get core.protectNTFS` ⇒ `rc=1`, tức dùng mặc định biên dịch sẵn), nên `git fast-import` dừng ngay với `fatal: invalid path 'ops/leases/con/wp1.yml'`.
- **Tác động:** Chặn cả N26 lẫn N29 (M3 `required` trên Windows): **1/28** ca (`rkdw_lease_blob`) và **8/205** đột biến (`QL_nhan_symlink`, `QL_nhan_oid_khong_phai_commit`, `QL_nuot_yaml_hong`, `QL_bo_type_issue`, `QL_bo_so_issue`, `QL_nhan_ten_khong_chuoi`, `QL_nhan_ten_khoang_trang`, `QL_nhan_bool_rev`) đều `HONG`.
- **Quét cả lớp:** Đã duyệt AST toàn bộ hằng chuỗi có `/` hoặc `\` ở cả hai tệp mới để tìm `con|prn|aux|nul|com[1-9]|lpt[1-9]` (kèm/không phần mở rộng) ⇒ **duy nhất 1 chỗ** là `ops/leases/con/wp1.yml` tại dòng 240.
- **Bằng chứng sửa thử (bản sao ngoài repo):** Đổi `ops/leases/con/wp1.yml` → `ops/leases/nhanh_con/wp1.yml` cho `control_rename_con rc=0 kq=DAT`, và đột biến bỏ `100755` cho `mut_no_100755 rc=0 kq=TIN_HIEU rkdw_lease_blob`.
- **Hướng vá:** Đổi tên thư mục con trong `rkdw_lease_blob` sang tên không dành riêng (vd `nhanh_con`), không tốn thêm dòng nào.

#### `F02` — **P3** — `ro-token-env-tien-trinh-con-test`
- **Vị trí:** [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L844-L858) (so với dòng [L829-L832](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L829-L832))
- **Cơ chế:** `chay_con()` gọi `subprocess.run([sys.executable, "-B", str(goc / T), "--ca", ca, str(kq)], stdin=subprocess.DEVNULL, capture_output=True, timeout=900)` mà **không** truyền `env=` đã lọc token. Việc gỡ `GITHUB_PAT`, `GH_TOKEN`, `GITHUB_TOKEN` chỉ xảy ra sau khi tiến trình con đã khởi động và nạp mô-đun (`C = nap_mo_dun("kdwg", P)`), bên trong `chay_mot_ca()`.
- **Bằng chứng tự đo (`ENV_PROBE` trong bản sao ngoài repo):** Truyền `GITHUB_PAT`, `GH_TOKEN`, `GITHUB_TOKEN` giả vào env cha ⇒ `import_tokens=['GITHUB_PAT', 'GH_TOKEN', 'GITHUB_TOKEN']` ở thời điểm nạp mô-đun; bên trong `CA` (`rkdw_env_probe`) cả ba đã bị gỡ (`DAT`).
- **Tác động:** Trên SHA hiện hành không có mã nào đọc token lúc import và không có lời gọi mạng thật (`Web` gắn `127.0.0.1`, `no_proxy=127.0.0.1`), nhưng tiến trình con về mặt OS vẫn thừa hưởng ba biến token thật lúc khởi động (đặc biệt khi chạy kèm bản sao đột biến).
- **Hướng vá:** Truyền `env={k: v for k, v in os.environ.items() if k.upper() not in ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN")}` ngay trong `chay_con()` (+1 dòng; vẫn lọt trần 1.550).

#### `F03` — **P3** — `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` *(kế thừa ở lần 2 → nay là lần 3; lưu ý `ADR-0068` Q1 mục 7: cần ghi sổ `xet_lai_cach_lam` khi chạm lần 3)*
Ba đột biến độc lập lên mã sản phẩm **sống sót (`SONG`)** — mã sản phẩm đều **đúng**, chỉ bộ test thiếu vế khoá trực tiếp:
1. `RV_M17_sai_khuon_ignore_order` (`ops/kiem_dong_wp_gate.py:528`): bỏ điều kiện `khoa > C[x][0]` (`if any(x in C and khoa > C[x][0] for x in dots):` → `if any(x in C for x in dots):`). `rkdw_don_rac_duong_rong` ([L348-L357](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L348-L357)) chỉ thử biên nhận YAML *mới hơn* `C[1], C[2]` và khi `C` rỗng, chưa thử biên nhận YAML *cũ hơn* biên nhận JSON hợp lệ `C[d]`.
2. `RV_M4b_mien_html_u2028_line_idx` (`ops/kiem_dong_wp_gate.py:548`): đổi đối chiếu offset sang lấy dòng theo chỉ số `splitlines()`. `rkdw_mien` ([L371](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L371)) chỉ đặt `"<!-- a\u2028b -->\r\n" + D5` với `mien_cong:` ở cột 0 (`d.index("mien_cong:") == 0`), nên phép cắt `goc[0:0]` vẫn rỗng. Thêm khoảng trắng dẫn đầu (`"   " + D5`) sẽ giết lỗi `zip()`/chỉ số dòng.
3. `RV_M22_chay_no_close_before_xoa` (`ops/kiem_dong_wp_gate.py:574`): gọi `_xoa(td, canh)` bên trong `with open(...)` trước khi đóng hai tệp đầu ra. `rkdw_goi_cong` ([L511-L526](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate_test.py#L511-L526)) không kiểm `j["canh_bao"] == []` ở lượt bình thường, nên lỗi xoá lần đầu bị lần `_xoa` ở `finally` che khuất.
- **Lưu ý trần kích thước:** Tổng hiện tại là `1.542 / 1.550` (chỉ dư **8 dòng**). Cần gói gọn sửa `F01–F03` trong tối đa 8 dòng thêm (hoặc nén nội dòng không bỏ ca/đột biến nào).

---

### 2. Đột biến bản vá độc lập (chạy ngoài repo)

Lệnh: `python C:\Users\admin\.gemini\antigravity-cli\brain\b19d036a-9080-4284-9d3e-e831117233a7\scratch\my_mutations.py` (ngoài sandbox để `git clone` chạy được; không soạn nội dung thoát cây):

| tên đột biến | ca đích | kết quả | ghi chú |
|---|---|---|---|
| `RV_M3_dot_null_bool_packet` | `rkdw_don_rac_duong_rong` | **GIET** | `packet: true` với `dot: null`, `N=1` bị bắt (ghi chú 1 của review đặc tả 2) |
| `RV_M4_mien_html_u2028_zip` | `rkdw_mien` | **GIET** | Bắt điều kiện `<!--` thô trên đoạn trước |
| `RV_M4b_mien_html_u2028_line_idx` | `rkdw_mien` | **SONG** | **F03 (1/3)**: thiếu khoảng trắng dẫn đầu sau `<!-- a\u2028b -->\r\n` |
| `RV_M5_lay_no_normpath` | `rkdw_lay` | **GIET** | Bỏ `os.path.normpath` ở `main()` bị bắt qua `str(rong) + os.sep` (ghi chú 3) |
| `RV_M6_replace_slash_not_ossep` | `rkdw_quyet_dinh` | **GIET** | Đổi `td + os.sep` → `td + "/"` làm lộ đường dẫn Windows (ghi chú 4) |
| `RV_M7_comments_p_case_sensitive` | `rkdw_readback_tep` | **GIET** | Bắt `Comments_P9.json` |
| `RV_M15_ap_adr0060_splitlines` | `rkdw_ap_2_dong_va_sai_mau` | **GIET** | Bắt `KHAI(L + "\r")` |
| `RV_M17_sai_khuon_ignore_order` | `rkdw_don_rac_duong_rong` | **SONG** | **F03 (2/3)**: thiếu biên nhận YAML cũ hơn `C[d]` |
| `RV_M20_doc_blob_no_100755` | `rkdw_lease_blob` | **HONG** | Đụng **F01** (`ops/leases/con/wp1.yml`); sau đổi thành `nhanh_con` thì **GIET** |
| `RV_M21_goi_cong_crlf_m8` | `rkdw_goi_cong` | **GIET** | Đổi `\n`→`\r\n` khi ghi `m8.yaml` bị bắt |
| `RV_M22_chay_no_close_before_xoa` | `rkdw_goi_cong` | **SONG** | **F03 (3/3)**: không khẳng định `canh_bao == []` ở lượt thường |
| `RV_M23_mien_token_in_env_check` | `rkdw_lay` | **GIET** | Lộ `TOKEN-P` ra stderr bị bắt |
| `ENV_PROBE` | `rkdw_env_probe` (mới) | **import có token / CA sạch** | **F02**: `import_tokens=['GITHUB_PAT', 'GH_TOKEN', 'GITHUB_TOKEN']` |

---

### 3. Đối chiếu hợp đồng `Q1, QR, QL, Q2, Q4, Q5, 2.1`, `N1–N31` và 6 ghi chú review đặc tả 2

- **Q1 (`Q1.1–Q1.6`), `N18–N21`:** Khớp đặc tả (`doc_doi_so` chặn số `0`/`01`/`+1`/Unicode `١`, `--repo` sai/`.`/`..`/`\n`, cờ lặp/lạ/viết tắt/lạc chế độ; `doc_readback` JSON nghiêm không BOM, kiểm `issue.json` trước `pull_request`, `user: null` bỏ qua, `user` vắng/`login.strip()==""` hỏng; `lay()` dùng `urllib` GET, `_KhongChuyenHuong`, thử lại 3 lần 5xx/`TimeoutError`, trần 100 trang, kiểm `islink` trước mọi phép khác, `os.rmdir` trước `os.rename` trên Windows, stdout rỗng, stderr chỉ in mã HTTP hoặc tên lớp ngoại lệ).
- **QR (`QR.1–QR.4`), `N7`:** Khớp (`rev-parse --is-shallow-repository` tách `git_loi` với `kho_nong`, so `R`/`C` hai chiều bỏ `^{}` và `origin/HEAD`, kiểm `refs/heads/master`, in đủ lệnh `CHUA_REF`, timeout 120s).
- **QL (`QL.1–QL.4`), `N8–N10`:** Khớp mã sản phẩm (`tach_lease`, `doc_blob` chỉ `100644`/`100755`, `doc_lease` kiểm `type is int`, `v == v.strip()`, `tim_lease` nhận `nha_lease` đã lọc 40 hex). **Lỗi tại test `N9`: F01.**
- **Q2 (`Q2.1–Q2.6`), `N1–N6`:** Khớp (`spec_hash` 64 hex thường, `_duong_sach`, `spec_ref` + `check-ref-format` + `spec_sha256_required`, không rơi về nguồn khác, legacy tách `mat`/`co`, `ap_adr0060` tách ở `b"\n"` không chấp nhận `\r` và kiểm đủ 3 phép đo).
- **Q4 (`Q4.0–Q4.6`), `N11–N17`, `N14b`, `N16b`:** Khớp (`khoi_rao` khớp `_che_khong_render` sau CRLF→LF, giữ độ dài khi che rào và HTML; `doc_yaml` khớp `_yaml_cay`; `thu_m8` đúng bước 1→2→3 với danh sách cho phép `_MAU_PACKET`; `thu_don_rac` đúng thứ tự bước 1→2→3→4, tách `sai_khuon`, `dot` vắng/`""`/`0`/`false` khỏi `null`; `thu_mien` cắt theo offset `dau` trên `goc`, kiểm `tu[0] == M`, cảnh báo dòng `mien_cong:` rỗng/sai). Điểm thiếu răng ở test: **F03**.
- **Q5 (`Q5.1–Q5.4`), `2.1`, `N22–N27`:** Khớp (đúng thứ tự `readback → QR → don_rac.v1 → lease → M8 → Q2 → miễn → cổng`, `18` khoá đóng, `4` mã `DO` + `13` mã `KHONG_DO_DUOC`, ghi stdout/stderr ra tệp trong `td`, `CREATE_NEW_PROCESS_GROUP` + `taskkill /T /F`, đóng tệp trước `_xoa` trong `finally`, thay `td + os.sep` bằng `<tam>/`, `rkdw_goi_cong` và `rkdw_dang_ky` đạt trên Windows).
- **N28–N30:** `KHONG_DO_DUOC` / `not_run` (xem mục 0).
- **N31:** SHA-256, `_spec_merge`, mục 3==5 và diff không chạm tệp 4 đều đạt. Ghi nhận thực tế ngoài diff ứng viên: trong lease `d0136c1`, `nang_tran.{ai_nang, tran_cu, tran_moi}` khớp đặc tả §7, còn `nang_tran.can_cu` ghi tham chiếu (`chép nguyên từ mục 7 đặc tả r2 ...`) thay vì chép nguyên văn đoạn `can_cu` của §7 (và URL `duyet` `issuecomment-8025909735` là `KHONG_DO_DUOC`).
- **6 ghi chú triển khai của review đặc tả 2:** (1) `type(p) is int and p == so` đã làm đúng (`RV_M3` GIET); (2) cắt theo offset `goc[dau:...]` đã làm đúng (nhưng test thiếu ca dẫn đầu khoảng trắng — **F03**); (3) `os.path.normpath` đã đặt ở `main()` (`RV_M5` GIET); (4) `td + os.sep` đã làm đúng (`RV_M6` GIET); (5) `\u200b` và YAML/JSON hỏng đã fail-closed; (6) `continuation_base` `77408e2` đã xác nhận là tổ tiên `c423bf0` (`rc=0`).
- **Ghi chú kỹ thuật nhỏ không mở finding:** `_diet_cay()` ([L104-L114](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate.py#L104-L114)) gọi `p.kill()` sau `subprocess.run(["taskkill", ...])` nên nếu `taskkill` ném `TimeoutExpired` thì bỏ qua `p.kill()` (đặt `p.kill()` trong `finally:` an toàn hơn); `lay()` ([L276-L279](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate.py#L276-L279)) nếu bị gọi trực tiếp (không qua `main()`) chưa tự `normpath`, và trên Python 3.13 Windows `os.path.islink` trả `False` với junction (`os.path.isjunction` tồn tại — đặc tả Q1.6 chỉ yêu cầu `os.path.islink`).

---

### 4. Bảng lớp (`ADR-0068` Q1 / `PROTOCOL §8.3`)

- **Tổng số lớp mở:** **3 lớp** (**0 P0 · 1 P1 · 0 P2 · 2 P3**).
- **Cảnh báo `ADR-0068` Q1 mục 7:** Lớp `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` kế thừa từ `#1864` ở mức `2` → nay xuất hiện lần **3**, phiên giữ việc cần ghi mục sổ `xet_lai_cach_lam` (đặc biệt khi kết hợp ràng buộc dư 8 dòng của trần `1.550`).

| `class_slug` | `finding_ids` / biểu hiện | mức cao nhất còn mở | lượt / SHA | lần xuất hiện | trạng thái | hướng vá chung | phép kiểm đóng lớp |
|---|---|---:|---:|---:|---|---|---|
| `duong-dan-khong-tuong-thich-windows` | `F01` (`ops/leases/con/wp1.yml` tại `kiem_dong_wp_gate_test.py:240`) | **P1** | `code-1` @ `a5874c0b` | `1` *(mới)* | `mo` | Đổi thành phần đường dẫn dành riêng Windows (`con`) sang tên an toàn (vd `nhanh_con`); đã quét AST không còn chỗ thứ hai | `python ops/kiem_dong_wp_gate_test.py` trên Windows đạt `CA: 28/28`, `DOT BIEN: 205/205`, `TU KIEM PHAN HANG: DAT`, `TONG: DAT` |
| `ro-token-env-tien-trinh-con-test` | `F02` (`chay_con` dòng `857` truyền env còn token tới lúc `chay_mot_ca` gỡ) | **P3** | `code-1` @ `a5874c0b` | `1` *(mới)* | `mo` | Lọc `GITHUB_PAT`, `GH_TOKEN`, `GITHUB_TOKEN` (không phân biệt hoa/thường) ngay trong `env=` của `chay_con()` | `ENV_PROBE` cho `import_tokens=[]` |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F03` (`RV_M17`, `RV_M4b`, `RV_M22` sống sót) | **P3** | `code-1` @ `a5874c0b` | **3** *(2 kế thừa + 1)* | `mo` | Thêm biên nhận YAML cũ hơn `C[d]`, thêm dẫn đầu khoảng trắng sau `<!-- a\u2028b -->\r\n`, kiểm `canh_bao == []` ở lượt thường `rkdw_goi_cong` (giữ tổng ≤ `1.550`) | Cả ba đột biến `RV_M17`, `RV_M4b`, `RV_M22` chuyển sang `GIET` |
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | *(0 finding mở; 13/13 `N14b`, 16/16 `N16b`, 12/12 `N17`, `N18–N19` đạt trên Windows)* | `null` | `code-1` @ `a5874c0b` | `3` *(kế thừa)* | `dong` | Đã đối chiếu khớp `Q4.0–Q4.6`, parity `doc_yaml`/`thu_mien` | Chạy xanh toàn bộ `N11–N19`, `N14b`, `N16b` |
| `sai-luat-hieu-luc-adr0062` | *(0 finding mở; `N1–N6` đạt, `RV_M15` GIET)* | `null` | `code-1` @ `a5874c0b` | `2` *(kế thừa)* | `dong` | Đã đối chiếu khớp `Q2.1–Q2.6` | Chạy xanh `N1–N6` |
| `write-set-tran-adr0053-va-tham-quyen-e5` | *(0 finding mở trên SHA ứng viên; numstat `1.542 / 1.550`; ghi chú `nang_tran.can_cu` ở lease `d0136c1`)* | `null` | `code-1` @ `a5874c0b` | `2` *(kế thừa)* | `dong` | Giữ `numstat ≤ 1.550` sau khi vá `F01–F03` | `git diff --numstat c423bf0 HEAD` ≤ `1.550` |
| `so-do-nen-troi-va-sai-so-l1-l5` | *(0 finding mở)* | `null` | `code-1` @ `a5874c0b` | `2` *(kế thừa)* | `dong` | SHA, tree, `spec_hash`, `write_set_hash`, `H1` tổ tiên `c423bf0` khớp | Preflight + `N31` cục bộ |
| `tim-lease-va-ref-mu-sau-don-rac-d4` | *(0 finding mở ở A1; `N7`, `N8`, `N10` đạt; phần quét chuyển A2)* | `null` | `code-1` @ `a5874c0b` | `2` *(kế thừa)* | `dong` | Giữ nguyên `QR.1–QR.4`, `QL.1–QL.4` | Chạy xanh `N7–N10` |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | *(0 finding mở; `N20–N25` đạt, `RV_M5`/`RV_M6`/`RV_M21`/`RV_M23` GIET)* | `null` | `code-1` @ `a5874c0b` | `0` *(kế thừa)* | `dong` | Đã đối chiếu khớp `Q1`, `Q5`, `2.1` | Chạy xanh `N20–N25` |

---

Chưa thể approve vì còn **1 P1 mở (`F01`)** làm bộ test đỏ trên Windows (`CA: 27/28`, `DOT BIEN: 197/205`, `TONG: DO`), cùng **2 P3 mở (`F02`, `F03`)**; phần mã sản phẩm [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/ops/kiem_dong_wp_gate.py) và dòng `MOI` ở [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-1b/w/.claude/dev/ci_dang_ky_test.py) đều khớp đặc tả đóng băng `2bbfde35…` (dư 8 dòng dưới trần `1.550`). Lưu ý `N28`, `N30` và `issuecomment-8025909735` là `KHONG_DO_DUOC` trong sandbox, và `N29` / trọn `ci_dang_ky_test.py` là `not_run`.

VERDICT: REQUEST_CHANGES
