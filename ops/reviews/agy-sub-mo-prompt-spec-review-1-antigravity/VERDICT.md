## Preflight & Phạm vi đo (Chỉ đọc — Review ĐẶC TẢ lượt 1)

- **Đối tượng review:** [agy-sub-mo-prompt-r1.md] (`sha256`: `7ad952ca4fffb4d09733bb46bdd58e3a8858b383950967986ddc4799b78c3013`) và [bien-ban-p0.md] (`sha256`: `2c982dbb90ad6e68cf072117ef302f94338cbda52a2f6a3c37d4ae3b38e88513`, 2740 byte, 0 CRLF). Cả hai khớp từng byte với `HEAD`.
- **Exact Git OID & tree:** `reviewed_sha`: `93d48caa0f97b5c1dcd568ce749664fa2e404795` · `tree`: `c283dc8fba1a2e8a1a6e4bdf2bc1c0199da9e499`.
- **Chốt mở tạm trên clone:** `git status --short` chỉ có đúng 1 tệp sửa cục bộ `M .claude/dev/agy_route.py` (3 dòng thêm / 1 dòng bớt tại dòng 39). Đã đọc bản gốc tại `HEAD` bằng `git show HEAD:.claude/dev/agy_route.py`: dòng 39 gốc là `P0_BIEN_BAN = O2_CHAP_NHAN = TANG_CUONG_SETTINGS = _CWD_CHAY = None` (trùng `6c047b9`).
- **Danh tính reviewer:** `provider: google_antigravity` · `model`: Gemini Neon (XHigh) (`model_family: gemini`) · `execution_surface: antigravity` · `transport: machine/local` · thao tác hoàn toàn chỉ đọc.
- **Kết quả kiểm nền (tách riêng trạng thái):**
  - `passed`:
    - 4 dòng khai đầu tệp (`ADR-0055@d2e3052…`, `ADR-0053@8ab1007…`, `ADR-0069`, `ADR-0060@36d7c5d…`): cả 3 OID đều đạt đủ 3 phép đo `git cat-file -e <L>:<path>` (`rc=0`), `<L>^1:<path>` (`rc=128`), và thuộc `--first-parent HEAD`.
    - Classifier `ops/lease_publish.py._tinh_lop_tu_write_set` trên 5 tệp `write_set` ⇒ `sensitive` (khớp spec; số tệp 5 ≤ trần 6 tệp của `ADR-0053`).
    - Kiểm tọa độ dòng nguồn trên `6c047b9`/`93d48ca`: [agy_route.py] (`:39`, `:326`, `:489`), [agy_route_test.py] (`:144-145`, `:421`, `:576`, `:687`), [GOI_AGENT_DA_NEN.md] (`:493-495`) khớp.
    - Kiểm tồn tại tệp trong kho và các caller `agy_route.py` tại [launcher.py], [ci_dang_ky_test.py], [launcher_agy_test.py], [launcher_agy_api_test.py], [launcher_agy_run_test.py].
  - `failed`: `git cat-file -t 0bd1f7c` (`rc=128`, object không tồn tại); các lỗi thiết kế/nghiệm thu/biên bản liệt kê dưới đây.
  - `skipped`: 0.
  - `not_run` / `not_measured`: `python ops/lease_publish.py ai-dang-giu --root . <path>` trả `rc=12` (`git ls-remote --heads origin` bị chặn mạng trong sandbox nên không đo được lease đang mở trên remote); kiểm nội dung comment GitHub `#issuecomment-8008505657` (không truy cập mạng).

## Chốt phân loại Windows (ADR-0060 M3 — đúng thứ tự) & M9

1. **Bước 1** (làn lưu trữ M8): Không khớp (diff dự kiến chạm mã `.claude/dev/**` và tài liệu/biên bản).
2. **Bước 2** (chạm `.claude/dev/**`): **Khớp** ([agy_route.py], [agy_route_test.py]) ⇒ **dừng ở Bước 2, chốt `windows: required`**.
3. **ADR-0060 M9:** Chạm `.claude/dev/**` ⇒ **`full_mutant_audit` (`ci-dot-bien-du.yml`) bắt buộc**.

---

## Kiểm tra chi tiết từng nhóm vấn đề (Finding theo lớp)

### 1. Lớp `bien-ban-p0-lech-ma-va-thieu-gioi-han` — Mức cao nhất: **P1**

Biên bản [bien-ban-p0.md] là căn cứ cho lời chấp nhận O2 của chủ kho và tuyên bố *"khai đúng những gì router đang cách ly và những gì không cách ly được"* (dòng 4), nhưng đối chiếu trực tiếp từng mục với `git show HEAD:.claude/dev/agy_route.py` lộ các chỗ lệch và thiếu giới hạn:

- **`F1.1` (P1) — Mục 1 của [bien-ban-p0.md] khai thiếu và khai rộng hơn mã thật:**
  - **Biến môi trường (`dung_env`, `:137-141`, `:229-231`):** Danh sách tên biến bị gỡ là khớp, nhưng Mục 1 thiếu ghi chốt `thu_tu_hieu_luc` (`:74-86`) chỉ nhận `sub` và kiểm mọi nguồn (cờ/tệp/biến) để chặn cấu hình cũ còn `api` (`rc=2`).
  - **Tệp cấu hình (`kiem_nguon_sub`, `:210-291`):**
    1. *Khai thiếu thứ mã thật sự chặn:* Dòng 14–15 chỉ viết *"Có khoá ép provider, `selectedType`/`selectedAuthType`, hoặc `GOOGLE_GENAI_USE_VERTEXAI` ⇒ chặn trước `models`"*, bỏ sót: (a) mọi khoá `GEMINI`/`GOOGLE` kèm `KEY`/`TOKEN`/`CREDENTIALS` trong `.env` (cả hai dạng `KHOA=…` và `KHOA: …`, `_DOTENV_RE`, `_quet_tep:248-250`); (b) mọi khoá chứa `API_KEY`/`APIKEY` hoặc `_la_khoa_cam` (giá trị khác `None`/chuỗi trắng) trong `settings.json` (`_tim_xung_dot_settings:260-269`); (c) chặn fail-closed khi tập thư mục nhà ứng viên rỗng (`:273-275`), thư mục/tệp không đọc được (`OSError`), lỗi UTF-8, hoặc `settings.json` hỏng / không phải JSON object (`:243-256`).
    2. *Khai rộng hơn mã thật về phạm vi leo thư mục:* Dòng 14 ghi *"`.env` và `.gemini/settings.json` (kèm `.gemini/.env`) từ `cwd` tới gốc kho/nhà bao quanh"*, nhưng thực tế mã (`:283-286`) khi `cwd` nằm **ngoài** cả `GOC_KHO` và mọi `homes` (`enclosing` rỗng) chỉ quét đúng `cwd` (không leo lên cha — xem [GOI_AGENT_DA_NEN.md] và [agy_route_test.py]); khi `GOC_KHO` nằm bên trong `HOME`, vòng `while` dừng ngay tại tổ tiên gần nhất (`GOC_KHO`), không quét thư mục trung gian hay `HOME/.env`; các thư mục `cwd..enclosing` không quét `.gemini/antigravity-cli/settings.json`, còn `homes` không quét `.gemini/antigravity-cli/.env`.
    3. *Thời điểm chặn:* Trong `exec`, bước 2 chạy trước cả `--version` (`_chuan_bi_san_b1_b6:369-372`) lẫn `models` (`kiem_sub:420-427`).
  - **Cờ dòng lệnh (`_kiem_doi_so_exec`, `:41-44`, `:330-351`):**
    1. *Khai thiếu:* Bỏ sót việc từ chối 19 subcommand trong `_LENH_CON_CAM` trước prompt (`login`, `logout`, `mcp`, `models`, `usage`, ...), cấm lặp cờ giá trị (trừ `--add-dir`), cấm giá trị bắt đầu bằng `-`, cấm `=` sau cờ bool.
    2. *Khai rộng hơn mã thật:* Dòng 16–17 ghi *"và mọi cờ ngoài danh sách cho phép"*, nhưng sau dấu `--` thứ hai (`sau_sep`, `:334,337`) mã chỉ chặn 7 cờ `_CO_CAM`, không áp allowlist; đồng thời `_CO_GIA_TRI` (`:42`) cho phép `--project`, `--add-dir`, `--agent`, `--resume`/`-r`, `--conversation`.
  - **Binary (`_chuan_bi_san_b1_b6`, `kiem_lai_bien_nhan`, `lenh_exec`):** Thiếu ghi `--version` kiểm qua helper [cloud_agent_creds.py] (chạy rời/lỗi nạp/đầu ra mâu thuẫn ⇒ `rc=2`); không nêu `lenh_exec` (`:477-497`) chạy 3 lệnh `agy` (`--version`, `models`, `-p /usage`) trước `_co_o1_hoac_o2()` và trước `kiem_lai_bien_nhan()`, còn `kiem_lai_bien_nhan` chỉ kiểm lại `binary_sha256` và `env_hash` (không kiểm lại tệp cấu hình).

- **`F1.2` (P1) — Mục 2 của [bien-ban-p0.md] bỏ sót bốn nhóm giới hạn cách ly thật sự:**
  1. **TOCTOU binary `agy` và wrapper trung gian:** Giữa `kiem_lai_bien_nhan` (`:493`) và `subprocess.run` (`:501`) tệp binary vẫn có thể bị tráo; giữa `--version` và `models`/`/usage` không kiểm lại băm binary; khi `agy` là wrapper (`.cmd`/`.bat`/script/symlink — phổ biến trên Windows), `_bam_tep` chỉ băm tệp wrapper, không băm binary/runtime thật mà wrapper gọi.
  2. **TOCTOU của chính tệp biên bản P0:** Giữa thời điểm `_co_o1_hoac_o2()` kiểm băm tệp P0 và thời điểm `subprocess.run` chạy `agy` (cũng như trong suốt phiên `agy`), tệp P0 trên đĩa có thể đổi; băm P0 chống drift biên bản không qua packet mới, không chống chủ thể có quyền ghi song song trên cùng cây kho (người sửa được tệp P0 cũng sửa được `agy_route.py`).
  3. **Đường lọt tệp cấu hình qua cờ được phép và biên quét:** `--project` và `--add-dir` nằm trong allowlist `_CO_GIA_TRI`, nhưng `kiem_nguon_sub` không quét `.env`/`.gemini/*` tại các thư mục mà hai cờ này trỏ tới (cũng không leo cha khi `cwd` ngoài kho/nhà, và dừng ở tổ tiên gần nhất); sau dấu `--` thứ hai trong đối số `agy`, router bỏ allowlist và chỉ chặn 7 cờ `_CO_CAM`.
  4. **Ba lời gọi `agy` chạy trước chốt O2 và giới hạn runtime/tài khoản phía server:** `agy --version`, `agy models`, và `agy -p /usage` vẫn chạy trước chốt `_co_o1_hoac_o2()` (dù P0 sai băm hay chưa duyệt); router không cách ly MCP/plugin/extension/lưu trữ nội bộ của `agy`, cũng không xác minh được phía tài khoản Google/proxy có bật extra usage hay chuyển định tuyến không.

- **`F1.3` (P2) — `GIOI_HAN_CACH_LY` trong [agy_route.py] không đồng bộ với biên bản P0:**
  - `HEAD:.claude/dev/agy_route.py:40` chỉ đặt 1 chuỗi `("cua so TOCTOU doi voi tep cau hinh tren dia giua buoc (2) va luc gui prompt",)` và nhúng vào `bien_nhan_cach_ly.v1["gioi_han"]` (`:319`). Đặc tả mục 5.1 không cập nhật hằng này, nên biên nhận runtime tiếp tục khai thiếu so với biên bản P0 sau khi mở O2.

---

### 2. Lớp `thiet-ke-kiem-bam-p0-ho-bien` — Mức cao nhất: **P1**

Thiết kế kiểm băm trong [agy-sub-mo-prompt-r1.md] (Q2), mục 5.1 (`:70`) và N1–N6 (`:79-84`) bỏ trống hợp đồng kỹ thuật ở các biên an toàn quan trọng:

- **`F2.1` (P1) — Hở đường dẫn và thoát gốc kho qua symlink/junction và đặc thù Windows (`spec:48,83`):**
  1. **Symlink / NTFS junction trong gốc kho trỏ ra ngoài:** Nếu chỉ kiểm `..` hoặc `is_relative_to(GOC_KHO)` trước khi giải liên kết, một symlink `ops/agy/bien-ban-p0.md -> /tmp/gia.md` (hoặc thư mục cha là junction ra ngoài kho) sẽ qua lọt N5. Phải quy định: từ chối đường dẫn có symlink trên mọi tầng từ gốc kho tới đích (trên POSIX dùng `O_NOFOLLOW` / kiểm `lstat` từng tầng; trên cả POSIX lẫn Windows kiểm `resolve(strict=True)` nằm trong `GOC_KHO.resolve(strict=True)`).
  2. **Đường dẫn rooted-without-drive / drive-relative trên Windows:** Trên Windows, `Path("/ops/agy/bien-ban-p0.md").is_absolute()`, `Path("\\ops\\...").is_absolute()`, và `Path("C:ops/...").is_absolute()` đều trả `False`, nhưng `GOC_KHO / p` lại vứt bỏ `GOC_KHO` và thoát khỏi gốc kho. Phải cấm rõ dấu `\`, ổ đĩa (`drive`/`:`), tiền tố `/`, thành phần `.`/`..`/rỗng và ký tự NUL ngay từ bước parse đường dẫn tương đối POSIX.
  3. **Tệp không phải tệp thường (thư mục, FIFO/named pipe, device):** Mở và đọc FIFO/device có thể làm treo vô hạn tiến trình `exec`; bắt buộc kiểm `stat.S_ISREG(st.st_mode)` trước khi đọc (và đặt trần kích thước đọc hợp lý).

- **`F2.2` (P1) — Định dạng hằng `P0_BIEN_BAN`, đọc byte thô (CRLF/LF) và xử lý ngoại lệ chưa đặc tả (`spec:48,80-81,84`):**
  1. Chưa chốt quy tắc parse chặt `P0_BIEN_BAN`: phải là `str`, không `.strip()` (tránh chấp nhận khoảng trắng/xuống dòng thừa quanh hằng), đúng dạng `<rel_path>@<64_hex_thuong>` (đúng một `@` hoặc cấm `@` trong `<rel_path>`, `<rel_path>` không rỗng, băm khớp `^[0-9a-f]{64}$` — từ chối hex HOA, 63/65 ký tự).
  2. Chưa bắt buộc đọc **byte thô** (`read_bytes()` / `rb`): nếu cài đặt đọc qua `read_text()` rồi `.encode()`, tệp đổi LF → CRLF trên Windows sẽ không làm đỏ kiểm băm (đúng lỗi từng bị loại ở `ADR-0068`).
  3. Chưa quy định mọi ngoại lệ `OSError`/sai kiểu phải fail-closed trả `False` (không crash traceback), và chưa chốt có giới hạn `<rel_path>` hay cho phép mọi tệp thường hợp lệ trong `GOC_KHO`.

- **`F2.3` (P2) — Thiếu thiết kế thu hẹp TOCTOU của chính tệp P0 và ranh giới với `kiem_lai_bien_nhan` (`spec:48,70`):**
  - Chưa yêu cầu mở tệp P0 **một lần** (kiểm `stat.S_ISREG(os.fstat(fd).st_mode)` và đọc băm trên chính `fd`) và đặt kiểm P0 sát ngay trước `subprocess.run`.
  - Chưa ghi rõ **KHÔNG đưa kiểm băm P0 vào trong `kiem_lai_bien_nhan()`**: [launcher.py] (`thu-agy-api`) gọi `agy_route.kiem_lai_bien_nhan(bn, mt)`, còn [launcher_agy_api_test.py] chỉ copy `agy_route.py` và `ops/cloud_agent_creds.py` (không copy `ops/agy/bien-ban-p0.md`). Nếu nhét kiểm P0 vào `kiem_lai_bien_nhan()`, `thu-agy-api` và bộ test của nó sẽ vỡ.
  - Chưa khai rõ giới hạn TOCTOU còn lại của chính tệp P0 (xem `F1.2`).

---

### 3. Lớp `bo-sot-anh-huong-fixture-va-dot-bien-test` — Mức cao nhất: **P1**

Bảng nền dòng 39 và mục 5.2 của [agy-sub-mo-prompt-r1.md] chỉ yêu cầu sửa fixture `:144-145` của [agy_route_test.py], bỏ sót các điểm vỡ dây chuyền sẽ làm đỏ ca sẵn có hoặc làm đột biến sống sót:

- **`F3.1` (P1) — Bỏ sót 4 điểm phụ thuộc trực tiếp trong [agy_route_test.py]:**
  1. **`Ban.tao_ban` (`:139-150`):** Tham số mặc định `p0='"P0-TEST"'` không còn hợp lệ theo Q2 và `goc` không có tệp P0 ⇒ toàn bộ ~10 ca dùng `b.chay_o2(...)` sẽ đỏ `rc=2` trừ khi `tao_ban` tạo tệp P0 tạm trong `goc` và gán mặc định `"<rel_path>@<sha256>"`.
  2. **Hai chỗ gán trực tiếp `m.P0_BIEN_BAN = 'P0'` ở `:421` và `:576`:** Spec có ghi nhận ở bảng dòng 39 nhưng không đưa vào cột kết luận hay mục 5.2. Dưới Q2, `'P0'` làm `_co_o1_hoac_o2()` trả `False`:
     - `:421` (`ragy_khong_chay_duoc_agy`) sẽ thoát `rc=2` trước khi tới `subprocess.run`, làm đỏ ca và hỏng đột biến `P3_oserror_rc0`.
     - `:576` (`ragy_b1_san_phien_ban_va_bien_nhan`) sẽ thoát `rc=2` tại `_co_o1_hoac_o2()` **trước** `kiem_lai_bien_nhan(bn, env_cha)`; vì `:577` chỉ kiểm `p2.returncode == 2` (không kiểm thông điệp đổi binary ở stderr), ca xanh giả và **đột biến `B6_bo_kiem_lai_bam` (`:685`) sống sót**.
  3. **`ragy_b1_san_phien_ban_va_bien_nhan:549-550` và `B6_tu_bat_o2_chua_duyet` (`:687`):** Dòng `:549` chạy `b.chay(...)` trên `MODUN_GOC` thật và đòi `rc == 2` (*"chua duyet O2 phai rc 2"*). Khi packet mở O2 trên `MODUN_GOC` với tệp P0 khớp băm, dòng này đỏ ngay (`rc == 0`). Phải chuyển chốt chưa duyệt O2 sang bản sao `tao_ban(..., p0="None", o2="None")` để vẫn giết được `B6_tu_bat_o2_chua_duyet` (`:687`).
  4. **Bộ chạy đột biến `main()` (`:736-746`):** Hiện chỉ copy `agy_route.py` và `ops/cloud_agent_creds.py` vào `agyrt-mut-*`, **không copy `ops/agy/bien-ban-p0.md`**. Mọi ca chạy trực tiếp trên `b.modun` (N1/N6 hoặc `:421`/`:576` nếu dùng hằng thật) khi bị đột biến sẽ thiếu tệp P0 trong thư mục tạm `d`, gây đóng sai / giết giả đột biến.

- **`F3.2` (P2) — Thiếu kiểm tra tương thích với các bộ test khác tiêu thụ `agy_route.py`:**
  - [launcher_agy_test.py], [launcher_agy_api_test.py], và [launcher_agy_run_test.py] đều nạp/copy `agy_route.py`. Spec không đưa chúng vào phạm vi kiểm hồi quy (nhất là trên Windows M3).

---

### 4. Lớp `tieu-chi-nghiem-thu-thieu-rang-va-bo-sot-muc-tieu` — Mức cao nhất: **P1**

Bảng `nghiem_thu` ([agy-sub-mo-prompt-r1.md]) vi phạm L3, L6, mục 4 của [SKILL.md] và `ADR-0060` M3/K7:

- **`F4.1` (P1) — Mục tiêu 5.4 ([GOI_AGENT_DA_NEN.md]) không có tiêu chí nghiệm thu nào (`spec:73,75-90`):**
  - Trái mục 4 `soan-spec` (*"mỗi mục tiêu ≥1 tiêu chí"*): N1–N12 không kiểm `docs/GOI_AGENT_DA_NEN.md`. Executor bỏ qua mục 5.4 hoàn toàn thì toàn bộ bảng nghiệm thu vẫn xanh. Cần thêm tiêu chí theo L6(a)–(b) (nối dòng theo đoạn, có cả vế dương câu mới lẫn vế âm câu cũ, kèm đột biến đổi hậu tố).

- **`F4.2` (P2) — N1–N9 thiếu răng theo L3/L6 và dùng lệnh phụ thuộc POSIX:**
  1. **N3 và N5 gộp nhiều nhánh nhưng chỉ nêu 1 đột biến chung:** N3 gồm xoá tệp + sai định dạng (`@`, độ dài 63, thiếu ca 65 ký tự/hex HOA/nhiều `@`/đường dẫn rỗng/thư mục/`None`/khoảng trắng) nhưng cột *đỏ khi* chỉ có *"đột biến coi thiếu tệp là mở"*; N5 gồm `../` và tuyệt đối (thiếu symlink/junction, đường dẫn Windows `/...`/`\...`/`C:...`, tệp không phải tệp thường) nhưng chỉ có *"đột biến cho phép"*. Mục 5.2 đòi *"đột biến cho từng nhánh"*, nên bảng nghiệm thu phải nêu đủ từng nhánh và đột biến giết nó.
  2. **N1, N2, N4:** Chưa chỉ tên ca test và đột biến cụ thể; N2 chưa chốt `_dem(nk, "run") == 0` và chưa có ca đổi LF → CRLF để bắt lỗi đọc text mode.
  3. **N6 (`sha256sum`) và N7 (`python3`):** Trái [GOI_AGENT_DA_NEN.md] (không giả định Windows có `python3` hay `sha256sum`). N6 chưa có phép đo Python raw-bytes hoặc ca tự động trong `agy_route_test.py` so `P0_BIEN_BAN` của `MODUN_GOC` với `ops/agy/bien-ban-p0.md` thật; N7 chưa nêu phép đo *"không tiến trình sót"*.
  4. **N8 và N9:** *"đỏ khi: đỏ"* (N8) và *"đỏ khi: thiếu"* (N9) là định nghĩa vòng tròn (L3); N8 thiếu lệnh cụ thể của `ci_dang_ky_test.py` và đột biến làm đỏ; N9 kiểm Markdown nhưng vi phạm L6(a)–(b) (các giới hạn trong `bien-ban-p0.md` đều ngắt dòng qua nhiều dòng, chưa có phép nối đoạn và chưa kiểm các giới hạn bổ sung của Class 1).

- **`F4.3` (P2) — N10, N11, N12 thiếu vế bắt buộc của `ADR-0060` và `soan-spec` L6:**
  1. **N10 (Windows M3):** Chỉ ghi vế M3(b) (*"đỏ ứng viên ⊆ nền"*), bỏ sót **M3(a)** (hai lượt dựng trong cùng một lệnh, liệt kê trọn tập test bắt buộc, danh sách test ID kèm kết quả, 0 `skipped`/`not_run`, >0 test) và **M3(c)** (*"ca đỏ thuộc tệp trong write set ⇒ chủ kho quyết"*).
  2. **N11 (`full_mutant_audit`):** Thiếu vế *"mọi job `success`"* đúng head (`ADR-0060` K7).
  3. **N12 (canary sau land):** Thiếu 4 thành phần bắt buộc của `soan-spec` L6 cho tiêu chí hậu land: ai đo, thời điểm đo, lệnh đầy đủ trên `master` sau land (không mở chốt tạm), bằng chứng phải đọc lại (`run.json` có `agy_route_sha256` khớp commit land trên `master`, `rc=0`, stderr `agy_route: duong=sub ...`, stdout JSON hợp lệ), và cột *đỏ khi* đang để trống `—`.

---

### 5. Lớp `so-do-moc-git-va-tham-chieu-sai-lech` — Mức cao nhất: **P2**

Đặc tả vi phạm L5, §3 `soan-spec`, và có tham chiếu sai/treo:

- **`F5.1` (P2) — Mốc commit không tồn tại, thời điểm đo ở tương lai/dùng `x`, và thiếu phép đo nền §3 (`spec:28,31,33,40-41`, `bien-ban-p0.md:8`):**
  1. Dòng 40 ghi `commit 0bd1f7c… trên nhánh`, nhưng `git cat-file -t 0bd1f7c` trả `fatal: Not a valid object name 0bd1f7c` (commit nháp thật là `d45d1518bcc0a51a08ada26b525a5471f04e89c7`, commit bản có URL O2 là `93d48caa0f97b5c1dcd568ce749664fa2e404795`). Băm `2c982dbb…8513` bị rút gọn thay vì 64 hex đầy đủ.
  2. Commit `93d48ca` ghi timestamp `2026-12-23 20:56:36Z`, nhưng đặc tả bên trong lại ghi `21:00–21:10Z 23-12-2026` (dòng 33) và `21:0xZ 23-12` (dòng 31 — ở tương lai so với commit!), cùng `20:5xZ` (dòng 28 — dùng ký tự `x`). [bien-ban-p0.md] thiếu thời điểm đo cạnh `master 6c047b9`.
  3. Mục 1 thiếu đối chiếu tường minh ước lượng `~60–120 dòng thêm, 4 tệp + spec` với cặp trần `ADR-0053` (≤ 6 tệp / ≤ 450 dòng thêm) và thiếu hai phép đo nền bắt buộc của `soan-spec` §3: kiểm giao `write_set` với lease đang mở (`ai-dang-giu`) và xác minh `continuation_base` là tổ tiên nhánh mặc định + đo `review_class` bằng classifier `ops/lease_publish.py`.

- **`F5.2` (P2) — Con trỏ treo sang đặc tả nháp chưa land và nguy cơ rò tệp ngoài `write_set` (`spec:20-21,31,53-59`):**
  1. Dòng 20–21 trỏ *"như `ops/specs/kiem-dong-wp-gate-r1.md` đầu tệp"*, nhưng `git diff --stat 6c047b9..93d48ca` chứng minh [kiem-dong-wp-gate-r1.md] **không tồn tại trên `continuation_base` `6c047b9`** (chỉ có ở commit nháp `8b3e190` của #1864); ngoại lệ Trust Folder Q6 ở tệp ấy cũng chỉ ghi cho packet #1864. Phải ghi tự đủ lệnh `executor`, kiểm `auth status` và quyết định Trust Folder ngay trong đặc tả #1869.
  2. **Kiểm `write_set` (L2):** Tập 5 tệp hiện tại đủ cho phạm vi mã/test/biên bản/docs/spec và nằm trong trần 6 tệp của `ADR-0053`, nhưng: (a) nhánh hiện tại `93d48ca` chứa thêm `ops/specs/kiem-dong-wp-gate-r1.md` (`8b3e190`) ngoài `write_set`, cần ghi rõ nhánh thi công chỉ rẽ từ `continuation_base` và không kéo tệp này vào PR; (b) ghi chú dòng 58 bó hẹp `dòng 493–495` của `docs/GOI_AGENT_DA_NEN.md` trong khi dòng 496 cũng nhắc *"thiếu O1/O2 sai"* cần rà soát đồng bộ; (c) mục 5 (`muc_tieu`) chưa ghi rõ vị trí tệp spec trong `write_set` (tệp đặc tả chính của packet, cập nhật tên nếu lên `r2`).

- **`F5.3` (P3) — Khai sai cờ bị từ chối giữa `launcher.py run` và `agy_route.py` (`spec:24-25`):**
  - Dòng 24–25 ghi *"không `--agent`, không `--dangerously-skip-permissions`: `run` và router từ chối cả hai"*. Đo mã thật: [launcher.py] từ chối `--agent` của `run` nhưng `_AGY_CO_CAM` (`:2815`) không chặn `--dangerously-skip-permissions`; ngược lại [agy_route.py] (`_CO_GIA_TRI`) **cho phép** `--agent` của `agy` và chỉ từ chối `--dangerously-skip-permissions`.

---

### 6. Lớp `khai-bao-e-va-luat-dung-chua-khop-l7` — Mức cao nhất: **P2**

- **`F6.1` (P2) — Điểm chờ chủ kho duyệt băm thiếu mã E và mục `luat_dung` / `pham_vi_e` chưa đủ theo L7 & `ADR-0067` (`spec:11,93-94`):**
  - Dòng 11 và dòng 94 đều nêu *"chủ kho duyệt băm"* nhưng không mang mã **E** (trái L7: *"Câu nào trong đặc tả nói tới việc hỏi, báo hay chờ chủ kho thì phải mang một mã E"*) và không nêu căn cứ theo `ADR-0067` QĐ2: packet gỡ chặn độc lập không thuộc một Mission đã có `plan_hash` được chủ kho duyệt hướng ⇒ không thuộc diện tự đóng băng sau review độc lập mà cần chủ kho duyệt băm (**E2**).
  - Mục 8 (`luat_dung`, dòng 93) mới ghi 1 nhánh E2 (*thiếu quyền mở Issue kế nhiệm*), thiếu các tình huống E1/E2/E3 kèm vật phải mang theo (E2: Windows offline quá hạn / ca đỏ trong write set theo M3(c) / không chạy được `full_mutant_audit`; E1: bế tắc sau xét lại cách làm; E3: phát hiện bằng chứng mâu thuẫn chỉ đạo O2 của chủ kho).

---

## Bảng lớp (ADR-0068 Q1 / PROTOCOL §8.3)

- **Tổng số lớp mở:** **6 lớp** (0 P0 · **4 lớp P1** · **2 lớp P2** · 0 P3).
- **Tổng số biểu hiện mở:** **15 biểu hiện** (0 P0 · 6 P1 · 8 P2 · 1 P3).

| `class_slug` | Finding IDs / biểu hiện | Mức cao nhất còn mở | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---:|---|---|---|
| `bien-ban-p0-lech-ma-va-thieu-gioi-han` | `F1.1` (P1), `F1.2` (P1), `F1.3` (P2) | **P1** | Lượt 1 / `93d48caa0f97b5c1dcd568ce749664fa2e404795` | Đối chiếu mục 1–2 [bien-ban-p0.md] theo từng hàm của `agy_route.py`, bổ sung đủ 4 nhóm giới hạn thiếu, đồng bộ `GIOI_HAN_CACH_LY` ở mục 5.1, và nêu việc chủ kho xác nhận lại khi duyệt băm. | Đối chiếu từng gạch đầu dòng mục 1–2 với `agy_route.py` (`dung_env`, `thu_tu_hieu_luc`, `kiem_nguon_sub`, `_kiem_doi_so_exec`, `_chuan_bi_san_b1_b6`, `kiem_lai_bien_nhan`, `lenh_exec`, `GIOI_HAN_CACH_LY`); 0 câu khai thiếu/rộng hơn mã. |
| `thiet-ke-kiem-bam-p0-ho-bien` | `F2.1` (P1), `F2.2` (P1), `F2.3` (P2) | **P1** | Lượt 1 / `93d48caa0f97b5c1dcd568ce749664fa2e404795` | Thêm hợp đồng kỹ thuật kiểm băm P0: parse chặt `<rel_path>@<64-hex-thuong>` không `.strip()`, chuẩn đường dẫn POSIX (cấm `/`, `\`, ổ đĩa, `..`, `.`, NUL, symlink/junction mọi tầng + `resolve(strict=True)` nằm trong `GOC_KHO.resolve(strict=True)`), mở 1 lần kiểm `S_ISREG` + đọc raw bytes, fail-closed mọi `OSError`, không nhét vào `kiem_lai_bien_nhan()`, khai rõ giới hạn TOCTOU P0. | Đọc mục thiết kế + kiểm từng nhánh biên (symlink, Windows `/...`/`C:...`, FIFO/dir, CRLF/raw bytes, hex HOA, đa `@`, `OSError`, tương thích `thu-agy-api`) đều có quy định tường minh và ánh xạ vào ca test + đột biến. |
| `bo-sot-anh-huong-fixture-va-dot-bien-test` | `F3.1` (P1), `F3.2` (P2) | **P1** | Lượt 1 / `93d48caa0f97b5c1dcd568ce749664fa2e404795` | Cập nhật mục 1 và mục 5.2 bao quát đủ 5 điểm sửa trong `agy_route_test.py` (`tao_ban:139-150`, `:421`, `:549-550`, `:576` kèm chốt stderr cho `B6_bo_kiem_lai_bam`, `main():736-746` copy tệp P0) và bổ sung hồi quy 3 bộ `launcher_agy*_test.py`. | Quét toàn bộ `agy_route_test.py` và `launcher_agy*_test.py` kiểm mọi điểm dùng `P0_BIEN_BAN`, `chay_o2`, `chay`, `tao_ban`, `kiem_lai_bien_nhan` đều đã được mục 5.2 và `nghiem_thu` bao phủ. |
| `tieu-chi-nghiem-thu-thieu-rang-va-bo-sot-muc-tieu` | `F4.1` (P1), `F4.2` (P2), `F4.3` (P2) | **P1** | Lượt 1 / `93d48caa0f97b5c1dcd568ce749664fa2e404795` | Thêm tiêu chí L6 cho mục 5.4 (`GOI_AGENT_DA_NEN.md`); chuẩn hoá N1–N9 dùng lệnh đa nền (`python`, raw bytes), tên ca và đột biến 1-đối-1 cho từng nhánh + nối đoạn L6 cho N9; bổ sung đủ M3(a)+(b)+(c) cho N10, K7 cho N11, và 4 trường hậu land + điều kiện đỏ cho N12. | Kiểm từng mục trong `muc_tieu` có ≥1 tiêu chí, mọi tiêu chí N1–N12+ đạt L3/L6, không phụ thuộc `python3`/`sha256sum` trần, đủ M3(a–c) và K7. |
| `so-do-moc-git-va-tham-chieu-sai-lech` | `F5.1` (P2), `F5.2` (P2), `F5.3` (P3) | **P2** | Lượt 1 / `93d48caa0f97b5c1dcd568ce749664fa2e404795` | Đo lại mốc Git/hash/classifier/lease với thời điểm UTC thật (bỏ `0bd1f7c`, bỏ `x` và giờ tương lai, ghi đủ 64 hex); nội tuyến hướng dẫn `executor` bỏ con trỏ tới `kiem-dong-wp-gate-r1.md`; ghi rõ tách nhánh khỏi `8b3e190`, nới chú thích `docs` sang cả dòng 496; sửa câu cờ `run`/router dòng 24–25. | Chạy lại `git cat-file`, `sha256`, kiểm timestamp ≤ thời điểm commit, 0 con trỏ tới tệp vắng ở `continuation_base`, đối chiếu câu cờ với `launcher.py:2815,2888` và `agy_route.py:42`. |
| `khai-bao-e-va-luat-dung-chua-khop-l7` | `F6.1` (P2) | **P2** | Lượt 1 / `93d48caa0f97b5c1dcd568ce749664fa2e404795` | Gắn mã `E2` kèm căn cứ `ADR-0067` QĐ2 (không thuộc Mission có `plan_hash` duyệt hướng) cho việc chờ chủ kho duyệt băm ở dòng 11 và mục 9; bổ sung đủ tình huống E1/E2/E3 kèm vật mang theo ở mục 8 (`luat_dung`). | Soát mọi câu hỏi/chờ chủ kho trong đặc tả đều gắn mã E đúng `ADR-0067`, không ngân sách mềm, đủ L7. |

VERDICT: REQUEST_CHANGES
