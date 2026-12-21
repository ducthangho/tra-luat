# Review mã độc lập Antigravity — Lượt 1 · Packet #1808 (`agy-hai-che-do-b-api` R2/g1)

## 1. Danh tính phiên, mỏ neo Git, phạm vi và giới hạn phép đo

| Trường | Giá trị |
|---|---|
| Packet / Revision / Generation | `#1808` (`agy-hai-che-do-b-api`) · R2 · g1 |
| Băm đặc tả đính kèm | `4f34c66ce9546bb25aa6e8a9241501b35480e1a0aff662b0c6df2d3bad0ea7a1` |
| Review Class / Assurance target | `sensitive` · `cross_approved` (Executor `codex`/`openai`, Reviewer `google_antigravity`/`gemini`) |
| Reviewer identity | `provider: google_antigravity` · `model_family: gemini` · `execution_surface: antigravity` · `transport: machine/local` · `independent_from_executor_session: true` · `served_model_id: KHONG_DO_DUOC` (ADR-0065) |
| Nền (immutable baseline) | `30866b0807c382ffc6df4141e51f3938b1680bb0` |
| HEAD thực đo (`git rev-parse HEAD`) | `60a62aa66b1b876013b4f58bdf81580afdd62623` |
| Tree khai báo | `0bc6fba2a8bbde3e4b482525c3827fdfbe43e0e3` (`not_measured` độc lập vì `git rev-parse HEAD^{tree}` ngoài danh sách 4 lệnh được phép) |
| Phạm vi diff (`git diff --numstat`) | 3 tệp, `+450 / -17` (tổng 467 dòng đổi), khớp 100% `write_set`: [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py) (`+132/-2`), [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py) (`+294/-13`), [GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer/docs/GOI_AGENT_DA_NEN.md) (`+24/-2`) |

### Lệnh đã chạy và kết quả

| Lệnh | Mã thoát | Bằng chứng dương | Ghi chú |
|---|---:|---|---|
| `git rev-parse HEAD` | `0` | `60a62aa66b1b876013b4f58bdf81580afdd62623` | Khớp ứng viên giao review (cảnh báo profile PowerShell bị sandbox từ chối không ảnh hưởng stdout git) |
| `git diff --numstat 30866b0807c382ffc6df4141e51f3938b1680bb0 60a62aa66b1b876013b4f58bdf81580afdd62623` | `0` | `132 2 .claude/dev/launcher.py`; `294 13 .claude/dev/launcher_agy_test.py`; `24 2 docs/GOI_AGENT_DA_NEN.md` | Đúng 3 tệp thuộc `write_set`; không tệp ngoài phạm vi |
| `git diff --check 30866b0807c382ffc6df4141e51f3938b1680bb0 60a62aa66b1b876013b4f58bdf81580afdd62623` | `0` | Không có dòng lỗi khoảng trắng/conflict marker | Sạch |
| `git diff 30866b0807c382ffc6df4141e51f3938b1680bb0 60a62aa66b1b876013b4f58bdf81580afdd62623` | `0` | Toàn bộ 609 dòng diff đã đọc đầy đủ cùng bối cảnh [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py), [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py), [agy_route.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/agy_route.py), [GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer/docs/GOI_AGENT_DA_NEN.md), [tl_gws.py](file:///C:/tl-win/wp1808g1/reviewer/scripts/tl_gws.py), [ci_dang_ky_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/ci_dang_ky_test.py) | Đọc chỉ đọc hoàn toàn |

### Giới hạn phép đo (`not_run` / `not_measured`)

- **Chưa chạy bất kỳ bộ test hay tiến trình Python nào** (`not_run` theo ràng buộc phiên review tĩnh chỉ đọc): `launcher_agy_test.py`, `launcher_test.py` (cả `t117`/`t134`/`t140`/`t145`–`t148` và `--dot-bien`), `ci_dang_ky_test.py`, `scripts/tl.py doc-claims-check --path docs/GOI_AGENT_DA_NEN.md --strict --json`. Không suy diễn đã chạy test.
- **Trạng thái cổng chưa hoàn thành ở bước review offline**: M3 Windows (`required`, chủ kho chỉ thị đổi máy nghiệm thu từ ASUS sang `DESKTOP-T9R33P2` theo ADR-0058, giữ nguyên tiêu chí), N12, CI, M9 (`full_mutant_audit: true`) và M7 chưa hoàn thành.
- **Trần kích thước ADR-0053**: số đo thực tế là `+450 / -17` (3 tệp); tệp ADR-0053 chưa đọc trong phiên này nên đối chiếu ngưỡng cứng là `not_measured` (điều phối tự đối chiếu số `450` dòng thêm với ngưỡng ADR-0053).

---

## 2. Thước đo kiểm tra độc lập

Review rà soát toàn bộ diff theo 7 trục độc lập:
1. **Phạm vi & tương thích ngược (§2.1, §3, §4, N7, N8)**: `write_set`, bảo toàn nguyên văn `antigravity`/`agy-thu-tu`/`_XAC_THUC_DA_DO`, thứ tự ưu tiên hết giờ → tìm binary → nạp `agy_route` chung → giao diện riêng → probe, tách biệt `kha_nang` với kết luận/mã thoát (`0/12/13`) và chân trang text.
2. **Nhánh cấu hình & kiểm sống API (§2.2, N3, N4)**: ưu tiên `TL_GEMINI_API_KEY`, từ chối chữ thường trên POSIX và `GEMINI_API_KEY`/`GOOGLE_API_KEY`, cách ly `scripts/tl.py` và `scripts/tl_gws.py` trên nhánh trực tiếp, thứ tự kiểm `tl.py`/`TL_MASTER_KEY`/override/`AGENT_CREDS_FILEID`, `--settings`, tiền tố `agent-creds-exec --gemini`, không dựa vào `.enc` cục bộ hay stderr/stdout rỗng.
3. **Nhánh hạn mức Google (§2.3, N6)**: không chạy probe khi thiếu `--kiem-song`, kiểm `TL_AGY_USAGE_TIMEOUT` trước `models`, bọc `kiem_sub` đúng env `sub`, giữ quyết định trước làm tròn (`0.2` vs `0.2000001`), fail-closed trên mọi trường sai kiểu/biên/nhóm/thiếu trường.
4. **Bảo mật & chống rò bí mật (§2.2, §2.3, N3–N6, N10)**: không in/log/argv giá trị bí mật, không in `ly_do`/stdout/stderr/exception thô, quét canary trên JSON/text/stderr.
5. **Thời hạn, đồng hồ đơn điệu & dọn cây tiến trình (§2.3, N10, N11)**: giới hạn tổng cả chuỗi kể cả khởi động Python, không sửa biến toàn cục `agy_route`, tách hạn thực thi với hạn dọn, thu hồi cây trên cả POSIX lẫn Windows.
6. **Windows (M3 required) & cô lập bộ kiểm thử (N9, N11, kế thừa #1807)**: hành vi Job Object (`KILL_ON_JOB_CLOSE`), độ trễ khởi động Python con trên Windows, cô lập `TEMP`/`TMP`/`TMPDIR` của tiến trình con, độ phủ ca biên và đột biến bắt buộc của §6.
7. **Tài liệu & giới hạn tuyên bố (§5, N13)**: đối chiếu từng mệnh đề trong [GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer/docs/GOI_AGENT_DA_NEN.md) với hành vi thực, phạm vi câu không gọi mạng, phân biệt `doctor` và `agy_route.py exec`.

---

## 3. Các finding (P0–P3)

- **P0:** Không phát hiện.
- **P1:** 1 finding (`F1`).
- **P2:** 3 findings (`F2`, `F3`, `F4`).
- **P3:** 1 finding (`F5`).

---

### [P1] F1 · `windows-dot-bien-don-cay-song-sot-do-job-close` — Đột biến không dọn cây tiến trình chắc chắn sống sót trên Windows (gãy M3/N9/N11/M9)

- **Vị trí:** [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5013-L5040) (`_chay_agy_doctor`), liên kết với `_job_windows` ([launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L849-L898)), và [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L522) (`DOT_BIEN`).
- **Chứng cứ:**
  - Trong `_chay_agy_doctor` (dòng 5020–5036): trên Windows (`os.name == "nt"`), hàm gán tiến trình con `p` vào `job = _job_windows(p.pid)` — nơi đặt cờ `LimitFlags = 0x2000` (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`, dòng 881) — và ở khối `finally:` luôn gọi `ctypes.windll.kernel32.CloseHandle(job)`.
  - Trong [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L522), đột biến kiểm dọn cây trên Windows chỉ thay `_giet_windows(p.pid, job=job)` thành `p.kill()`, giữ nguyên `job = _job_windows(p.pid)` và `CloseHandle(job)`.
  - Biểu hiện cùng lớp: dòng 5036 gọi `ctypes.windll.kernel32.CloseHandle(job)` không khai báo `argtypes = [wintypes.HANDLE]` (khác với `_khoa_danh_tinh` / `_cac_pid_cha_windows`), phụ thuộc kiểu mặc định `c_int` 32-bit nếu `_khoa_danh_tinh` chưa từng chạy trước đó.
- **Phản chứng:** Khi chạy `python .claude/dev/launcher_agy_test.py` trên Windows (nơi `_job_windows(p.pid)` thành công như `DESKTOP-T9R33P2` và `windows-latest`), ở đột biến dòng 522 (`kieu="models", tl=True`): `p.kill()` chỉ giết `tl.py`, nhưng ngay sau đó khối `finally:` gọi `CloseHandle(job)` với `KILL_ON_JOB_CLOSE`, khiến kernel Windows lập tức kết liễu luôn tiến trình cháu `agy`. Khi `_chay_agy_doctor` trả về `(None, "")`, mọi PID trong `log` đã chết, `da_don(1)` trả `True`, `rlagy_treo` xanh và `main()` ném `AssertionError: ('dot bien song', '_giet_windows(p.pid, job=job)')`. Trên Linux lỗi bị che vì `job` là `None`.
- **Gợi ý cách vá:**
  - **Vá ở đâu:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L522) (`DOT_BIEN`) và bổ sung `argtypes` cho `CloseHandle` trong `_chay_agy_doctor` ([launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5034-L5036)).
  - **Vá thế nào:**
    - Ở mã sản phẩm (`_chay_agy_doctor`): đặt `argtypes = [wintypes.HANDLE]` (hoặc tái dùng helper đóng handle an toàn) trước `CloseHandle(job)` để tránh tràn 32-bit trên Windows 64-bit.
    - Ở bộ test (`DOT_BIEN` dòng 522): trên Windows cần vô hiệu hóa cả hai cơ chế diệt cây (`job` và `_giet_windows`) trong đột biến `don` để thực sự mô phỏng hành vi "chỉ giết mẹ `p.kill()`, bỏ rơi cháu", ví dụ:
      ```python
      (
          'job = _job_windows(p.pid) if os.name == "nt" else None\n'
          '        try:\n'
          '            rc = p.wait(timeout=max(0, het_han - time.monotonic()))\n'
          '        except subprocess.TimeoutExpired:\n'
          '            # Hạn dọn riêng. POSIX chưa thu hồi trưởng nhóm nên PID chưa tái sử dụng.\n'
          '            if os.name == "nt":\n'
          '                _giet_windows(p.pid, job=job)',
          'job = None\n'
          '        try:\n'
          '            rc = p.wait(timeout=max(0, het_han - time.monotonic()))\n'
          '        except subprocess.TimeoutExpired:\n'
          '            if os.name == "nt":\n'
          '                p.kill()',
          rlagy_treo, "don",
      ) if os.name == "nt" else ('os.killpg(p.pid, signal.SIGKILL)', 'p.kill()', rlagy_treo, "don")
      ```
  - **Ca test khoá nó:** Chạy trực tiếp `python .claude/dev/launcher_agy_test.py` trên Windows (`DESKTOP-T9R33P2` và `windows-latest`): đột biến Windows phải chết đúng tại `TinHieuChotCa('rlagy_treo', 'don')`, đồng thời khối `finally:` trong `rlagy_treo` dọn sạch tiến trình cháu `agy` qua `thoat.touch()`.
  - **Bản vá này có thể đẻ ra gì:** Nếu thay khối nhiều dòng trong `DOT_BIEN`, cần giữ mỏ neo duy nhất (`NGUON.count(cu) == 1`) và đảm bảo trên Windows khi cháu sống sót trong đột biến, `da_don(3)` ở `finally:` của `rlagy_treo` vẫn dọn hết PID sau `thoat.touch()` để không để lại tiến trình mồ côi.

---

### [P2] F2 · `cli-gia-timeout-race-windows` *(lớp kế thừa #1807 §10)* — Đua thời gian khởi động Python con ở ca cộng dồn `cong` trong `rlagy_treo`

- **Vị trí:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L50) (`GIA`) và [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L437-L473) (`rlagy_treo`).
- **Chứng cứ:**
  - Ở ca `kieu == "cong"`, `goi` kỳ vọng đúng 2 dòng nhật ký (`HAI`: `models` và `/usage`).
  - `rlagy_treo` dùng đồng hồ giả tạo `timeout ≈ 1.0s` (`15 - 14`), nhưng `cho_san_sang` chỉ đợi dòng nhật ký đầu tiên (`1 if kieu == "cong" else len(goi)`) rồi bắt đầu đếm `cho(timeout=min(1.0, 2))`.
  - Ngay lúc `models` vừa ghi dòng 1, `GIA` bước vào `time.sleep(.65)`. Sau đó `models` thoát, `agy_route.py` sinh tiếp tiến trình Python thứ hai cho `/usage`, và `/usage` phải khởi động, import thư viện rồi ghi dòng 2 vào `LOG` — toàn bộ chỉ còn tối đa **0,35 giây** trước khi `p.wait(timeout=1.0)` hết hạn và giết cả cây.
- **Phản chứng:** Trên Windows (đặc biệt khi chạy lạnh hoặc tải CI trên `windows-latest`/`DESKTOP-T9R33P2`), thời gian khởi động một tiến trình `python.exe` mới thường đạt 0,25–0,60 giây. Khi `0.65s + thời gian khởi động /usage > 1.0s`, cây bị giết trước khi `/usage` ghi dòng 2, `ds` chỉ còn 1 dòng (`HAI[:1]`) thay vì 2 (`HAI`) và `rlagy_treo` đỏ oan tại điểm `"cli"` — tái mở đúng lớp `cli-gia-timeout-race-windows` đã nêu ở §10 và trái yêu cầu §6 N10/N11 (*"Tách kiểm độ trễ khởi động fixture khỏi hạn ngắn giả lập"*).
- **Gợi ý cách vá:**
  - **Vá ở đâu:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L49-L55) (`GIA`) và [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L437-L473) (`rlagy_treo`).
  - **Vá thế nào:** Tách độ trễ khởi động bước 2 khỏi cửa sổ 0,35s chật hẹp — ví dụ tăng biên giả lập cho riêng `cong` (vd `han_con = 2.5s`, mỗi bước `GIA` ngủ `1.5s`, `cho(timeout=min(timeout, 3.5))` ⇒ mỗi bước `1.5s < 2.5s`, tổng `3.0s > 2.5s`, và có nguyên `1.0s` biên khởi động cho tiến trình Python thứ 2), hoặc dùng tệp cờ đồng bộ để đợi cả hai tiến trình đã ghi nhật ký sẵn sàng trước khi hết hạn ngắn.
  - **Ca test khoá nó:** Lặp `rlagy_treo` trên Windows (kể cả khi chèn độ trễ khởi động giả ~0,5s trước khi ghi log ở bước `/usage`): ca `cong` vẫn ổn định ghi đủ 2 dòng `HAI` và trả `KHONG_DO_DUOC`; đồng thời đột biến bỏ hạn (`timeout=120`) và đột biến bỏ bao tiến trình vẫn chết đúng điểm `"han"`/`"cli"`.
  - **Bản vá này có thể đẻ ra gì:** Nếu tăng thời gian ngủ của `cong`, tổng thời lượng suite tăng nhẹ (vài giây qua các đột biến chạy `rlagy_treo`) nên cần giữ ngủ vừa phải (~1,4–1,6s) và vẫn nhỏ hơn hẳn `MODELS_TIMEOUT = 120` và `TL_AGY_USAGE_TIMEOUT = 30`.

---

### [P2] F3 · `thieu-doi-chung-va-dot-bien-bat-buoc-spec-n3-n6-n10` — Thiếu đối chứng và đột biến bắt buộc theo các ca biên §6 (N3/N7, N6, N7, N10)

- **Vị trí:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L324-L335) (`rlagy_api`), [L378-L385](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L378-L385) (`rlagy_kq`), [L387-L404](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L387-L404) (`rlagy_giao_dien`), [L406-L431](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L406-L431) (`rlagy_ket`), và [L506-L537](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L506-L537) (`DOT_BIEN`).
- **Chứng cứ & phản chứng cho từng biểu hiện trong cùng lớp:**
  1. **N10 (`rlagy_ket` + `DOT_BIEN`):** Đặc tả §6 N10 yêu cầu *"Chạy đối chứng với cảnh báo thật ở mục cũ, giữ nội dung và mã thoát. ... Đột biến bỏ lọc ở từng vòng chân trang, bỏ lọc khi hết giờ hoặc **lọc luôn mục cũ** phải đỏ."* Hiện `rlagy_ket` chỉ so `lay(ds[:-2]) == lay(ds)` trên **cùng một bản mã** mà không khẳng định `"CANH BAO SOM"` hay `"CHUA DUNG DUOC"` của mục cũ thực sự có mặt trong `sau`. Phản chứng: thay `if k["ten"] in _AGY_BO_SUNG:  # canh bao` (hoặc `# khac phuc`) thành `if True:` để lọc sạch luôn mục cũ ⇒ cả `lay(ds[:-2])` lẫn `lay(ds)` đều mất dòng cảnh báo y hệt nhau ⇒ `lay(ds[:-2]) == lay(ds)` vẫn `True` (xanh giả!). `DOT_BIEN` cũng thiếu đột biến lọc luôn mục cũ.
  2. **N6 (`rlagy_kq` + `DOT_BIEN`):** Đặc tả §6 N6 yêu cầu *"Gài canary vào ly_do, nhom lỗi và ngoại lệ, không được lộ trong text, JSON hoặc stderr. Đột biến so lại chuỗi, bỏ kiểm từng biên, tin tên nhóm sai hay **in ly_do thô** phải đỏ."* Hiện mọi ca trong `rlagy_kq` đều là ca lỗi (thoát sớm ở `KHONG_DO_DUOC` trước dòng dựng `mo`), không có ca nào tiêm `ly_do=CANARY` vào kết quả `kiem_sub` **hợp lệ** (`dung=True` và `dung=False`), và `DOT_BIEN` không có đột biến in `ly_do` thô. Phản chứng: sửa `_AGY_KIEM_SUB` + `_agy_han_muc` nối thêm `kq["ly_do"]` vào `mo` ở nhánh `DUNG_DUOC`/`CO_MAT` ⇒ toàn bộ `rlagy_kq` và `rlagy_han` không bắt được rò `CANARY`.
  3. **N3/N7 (`rlagy_api` + `DOT_BIEN`):** Đặc tả §6 N3/N7 yêu cầu *"Thiếu tl.py hoặc thiếu master đồng thời hỏng nguồn ID ⇒ CHUA_XAC_THUC, không tra ID. ... Đột biến bỏ kiểm tl.py, **đảo điều kiện**, bỏ fallback hay tra nguồn mặc định khi có override phải đỏ."* Ở dòng 328, khi kiểm `TL_MASTER_KEY=""` cùng `b.gws = mal`, `TL_AGENT_CREDS_FILEID` đang được đặt bằng `CANARY` (khác rỗng!), nên nhánh tra `tl_gws.py` không hề bị kích hoạt dù ai đảo thứ tự kiểm ID lên trước kiểm `TL_MASTER_KEY`. `DOT_BIEN` cũng thiếu đột biến đảo thứ tự kiểm `tl.py`/`TL_MASTER_KEY` với tra ID.
  4. **N7 (`DOT_BIEN` + `rlagy_giao_dien`):** Đặc tả §6 N7 yêu cầu *"Đảo ưu tiên THIEU và KHONG_DO_DUOC, trả CO_MAT trước khi kiểm giao diện hoặc **chặn cả hai vì một lỗi riêng** phải đỏ."* `rlagy_giao_dien` có kiểm cách ly lỗi riêng, nhưng `DOT_BIEN` thiếu đột biến đưa điều kiện riêng (`kiem_sub` hoặc `SETTINGS_API`) vào `_nap_agy_route`; ngoài ra `rlagy_giao_dien` mới thử `LoiCauHinh=None`/`del LoiCauHinh`, chưa thử lớp không kế thừa `Exception` (vd `LoiCauHinh=object`).
- **Gợi ý cách vá:**
  - **Vá ở đâu:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py) (`rlagy_ket`, `rlagy_kq`, `rlagy_api`, `rlagy_giao_dien`, `DOT_BIEN`).
  - **Vá thế nào:**
    - Trong `rlagy_ket`: thêm kịch bản mục cũ `CHUA_XAC_THUC` và khẳng định trực tiếp trong `sau` phải có `"CANH BAO SOM"` (khi `canh=True`) và `"CHUA DUNG DUOC"` (khi mục cũ chưa xác thực), kèm đột biến `if k["ten"] in _AGY_BO_SUNG:  # canh bao` → `if True:` và `# khac phuc` → `if True:` trong `DOT_BIEN`.
    - Trong `rlagy_kq`: thêm 2 ca hợp lệ (`dung=True` và `dung=False`, `nhom=NHOM`, `han_muc=".2"`, `ly_do=CANARY`) khẳng định trả `DUOC`/`MAT` và `CANARY` không lọt JSON/text/stderr; thêm đột biến nối `ly_do` vào mô tả (chết tại `"ro"`).
    - Trong `rlagy_api`: thêm bước `TL_MASTER_KEY=""` với `TL_AGENT_CREDS_FILEID=""` trong khi `b.gws` đang chứa `mal`, gọi `thu(CHUA, cam=True)`; thêm đột biến đảo tra ID lên trước kiểm `TL_MASTER_KEY` (chết tại `"nhan"` hoặc `"phu"`).
    - Trong `rlagy_giao_dien` & `DOT_BIEN`: thêm `LoiCauHinh=object` và đột biến thêm `and callable(getattr(route, "kiem_sub", None))` vào `_nap_agy_route` (chết tại `rlagy_giao_dien`, `"giao"`).
  - **Ca test khoá nó:** Chạy `python .claude/dev/launcher_agy_test.py` xác nhận toàn bộ các đột biến mới chết đúng tên ca và điểm chốt `TinHieuChotCa`.
  - **Bản vá này có thể đẻ ra gì:** Đổi `b.env` trong `rlagy_api` có thể làm thay đổi tiền điều kiện của bước kế tiếp trong cùng hàm; cần giữ rõ ràng trạng thái `TL_AGENT_CREDS_FILEID` sau bước kiểm `TL_MASTER_KEY=""`.

---

### [P2] F4 · `cach-ly-thu-muc-tam-test-windows` — Bộ test xóa `TEMP`/`TMP`/`TMPDIR` khỏi môi trường con, phá vỡ cô lập thư mục tạm trên Windows và Cowork

- **Vị trí:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L88-L98) (`San.__init__`) và [L540-L544](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L540-L544) (`chay`).
- **Chứng cứ:**
  - `chay` chạy `patch.dict(os.environ, dict(HOME=tam, USERPROFILE=tam, PATH=tam, ...), clear=True)` — xóa sạch `TEMP`, `TMP`, `TMPDIR`.
  - `San.__init__` dựng `self.env` gồm `PATH`, `TL_AGY_ORDER_FILE`, `SystemRoot` (Windows), `HOME`, `USERPROFILE`, `LOG`, `MONG` — hoàn toàn không có `TEMP`, `TMP`, `TMPDIR`.
  - Tiến trình con `_AGY_KIEM_SUB` nhận `env = route.dung_env(self.env, "sub")` rồi gọi `agy_route.py::_chay` → `tempfile.TemporaryFile()`.
- **Phản chứng:** Khi một tiến trình Python con mới khởi động trên Windows không có `TEMP`/`TMP`/`TMPDIR`, `tempfile._candidate_tempdir_list()` thử `~\AppData\Local\Temp` (không tồn tại trong `tam`), sau đó `%SYSTEMROOT%\Temp` (thường báo `PermissionError` với tài khoản thường trên Windows), `c:\temp`/`c:\tmp`, và cuối cùng rơi về **`os.getcwd()`** — ghi tệp tạm trực tiếp vào checkout kho đang chạy test (hoặc lỗi nếu `cwd` chỉ đọc). Trên môi trường Linux như Cowork có `/tmp` không ghi được, hành vi tương tự làm vỡ cô lập hoặc chết probe.
- **Gợi ý cách vá:**
  - **Vá ở đâu:** [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L97) (`San.__init__`) và [L542](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L542) (`chay`).
  - **Vá thế nào:** Đặt `TEMP=thu_muc, TMP=thu_muc, TMPDIR=thu_muc` trong cả `self.env.update(...)` lẫn `patch.dict(os.environ, ...)` của `chay`.
  - **Ca test khoá nó:** Kiểm chứng trên Windows (máy thường, `DESKTOP-T9R33P2`) và trong phiên `cwd` chỉ đọc rằng `tempfile.gettempdir()` trong tiến trình con `_AGY_KIEM_SUB` trỏ vào `tam` và không tạo tệp tạm nào trong `cwd`.
  - **Bản vá này có thể đẻ ra gì:** Không ảnh hưởng ngữ nghĩa kiểm khóa (`KHOA` chỉ lọc `GEMINI_API_KEY`/`GOOGLE_API_KEY`/`TL_GEMINI_API_KEY`); lưu ý trên Windows `TemporaryDirectory` dọn `tam` sau khi mọi tiến trình con đã thoát (mà `rlagy_treo` đã có `da_don`).

---

### [P3] F5 · `so-sanh-monotonic-xuyen-tien-trinh-va-redirect-none` — Hai điểm mong manh trong mã sản phẩm (`time.monotonic()` xuyên tiến trình và `redirect_stdout(None)`)

- **Vị trí:** [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5052) (`_agy_api`), [L5074](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5074) (`_AGY_KIEM_SUB`), và [L5089](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5089) (`_agy_han_muc`).
- **Chứng cứ:**
  1. `_agy_han_muc` truyền giá trị `time.monotonic()` thô của tiến trình cha (`str(het_han)`) qua `sys.argv[3]` sang tiến trình con `_AGY_KIEM_SUB` để so `if time.monotonic() >= float(sys.argv[3]): sys.exit(1)`. Theo hợp đồng Python/PEP 418, gốc của `time.monotonic()` không được bảo đảm khớp giữa hai tiến trình; và bất kỳ lời gọi/ca test nào dùng đồng hồ đơn điệu giả có gốc khác đồng hồ thực (vd bắt đầu từ `0`) sẽ khiến tiến trình con thoát `1` ngay lập tức trước khi gọi `kiem_sub`.
  2. `_agy_api` dòng 5052 dùng `with contextlib.redirect_stdout(None), contextlib.redirect_stderr(None):` quanh `runpy.run_path(...tl_gws.py)`. Dù `print()` của CPython bỏ qua khi `sys.stdout is None`, mọi lệnh gọi trực tiếp `sys.stdout.write(...)`, `sys.stderr.write(...)` hoặc `sys.stdout.reconfigure(...)` trong `tl_gws.py` sẽ ném `AttributeError: 'NoneType' object has no attribute ...` và biến cấu hình hợp lệ thành `KHONG_DO_DUOC`.
- **Phản chứng:**
  1. Gọi `_do_agy_bo_sung` với `time.monotonic` giả trả `10.0` và `het_han = 25.0` ⇒ tiến trình con thấy `time.monotonic()` thực (vd `> 1000.0`) `>= 25.0` ⇒ thoát `1` ⇒ trả `KHONG_DO_DUOC` dù còn 15 giây.
  2. Đặt `sys.stderr.write("x\n"); AGENT_CREDS_FILEID = "id"` trong `tl_gws.py` giả ⇒ `redirect_stderr(None)` làm ném `AttributeError` ⇒ trả `KHONG_DO_DUOC` thay vì `CO_CREDENTIAL`.
- **Gợi ý cách vá:**
  - **Vá ở đâu:** [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5052) và [L5072-L5089](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5072-L5089).
  - **Vá thế nào:** (1) Bỏ so sánh mốc `time.monotonic()` tuyệt đối ở tiến trình con (cha `_chay_agy_doctor` đã kiểm trước `Popen`, giới hạn `p.wait(timeout=max(0, het_han - time.monotonic()))` và kiểm lại sau khi xong), hoặc nếu muốn kiểm trong con thì truyền độ dài tương đối `con_lai = max(0.0, het_han - time.monotonic())` rồi dựng mốc riêng trong con. (2) Dùng `io.StringIO()` (thay vì `None`) cho `redirect_stdout`/`redirect_stderr` quanh `runpy.run_path`.
  - **Ca test khoá nó:** (1) Test `_agy_han_muc` với đồng hồ đơn điệu giả gốc `0` (`monotonic() -> 0`, `het_han = 15`) vẫn chạy tới `kiem_sub` và trả `DUNG_DUOC`; (2) Test `tl_gws.py` giả có `sys.stderr.write(CANARY); AGENT_CREDS_FILEID="id"` vẫn trả `CO_CREDENTIAL` và không rò `CANARY`.
  - **Bản vá này có thể đẻ ra gì:** Nhớ `import io` ở đầu [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py) (hiện chưa import `io` ở cấp module) hoặc dùng `open(os.devnull, "w")`; đồng thời giữ ổn định mỏ neo của các đột biến hiện có.

---

## 4. Bảng lớp tổng hợp (`ADR-0068` / `ADR-0069` Q5)

> Quy ước: đếm riêng số lớp (11 lớp rà soát: 5 lớp mở, 6 lớp sạch trong phạm vi đọc tĩnh) và số biểu hiện. Không gộp kết quả chưa chạy test thành đạt.

| `class_slug` | Biểu hiện / Finding ID | Chứng cứ (tệp + dòng) | Phản chứng | Mức | Trạng thái |
|---|---|---|---|---|---|
| `windows-dot-bien-don-cay-song-sot-do-job-close` | `F1` (2 biểu hiện: đột biến Windows sống sót; `CloseHandle` thiếu `argtypes`) | [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L881), [L5020-L5036](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5020-L5036); [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L522) | Trên Windows, `CloseHandle(job)` ở `finally:` tự diệt cả cây nhờ `KILL_ON_JOB_CLOSE`, nên đột biến thay `_giet_windows` thành `p.kill()` vẫn qua `da_don(1)` và sống sót | P1 | MỞ |
| `cli-gia-timeout-race-windows` | `F2` (1 biểu hiện, kế thừa #1807 §10) | [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L50), [L437-L473](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L437-L473) | Ca `cong` chỉ chừa `~0.35s` sau `sleep(0.65)` để sinh tiến trình Python `/usage` mới và ghi dòng 2 trên Windows ⇒ dễ bị giết trước khi ghi log (`cli` đỏ oan) | P2 | MỞ |
| `thieu-doi-chung-va-dot-bien-bat-buoc-spec-n3-n6-n10` | `F3` (4 biểu hiện: N10 lọc mục cũ, N6 rò `ly_do` ở nhánh hợp lệ, N3/N7 đảo điều kiện master/ID, N7 đột biến lỗi riêng + `LoiCauHinh=object`) | [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L328), [L378-L431](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L378-L431), [L506-L537](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L506-L537) | Thay `# canh bao`/`# khac phuc` thành `if True:` vẫn qua `rlagy_ket`; nối `ly_do` vào `mo` vẫn qua `rlagy_kq`; đảo tra ID lên trước kiểm `TL_MASTER_KEY` vẫn qua dòng 328 | P2 | MỞ |
| `cach-ly-thu-muc-tam-test-windows` | `F4` (1 biểu hiện) | [launcher_agy_test.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L88-L98), [L540-L544](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher_agy_test.py#L540-L544) | Xóa `TEMP`/`TMP`/`TMPDIR` khiến `tempfile.TemporaryFile()` ở tiến trình con `_AGY_KIEM_SUB` rơi ra ngoài `tam` (về `%SYSTEMROOT%\Temp` hoặc `cwd` trên Windows) | P2 | MỞ |
| `so-sanh-monotonic-xuyen-tien-trinh-va-redirect-none` | `F5` (2 biểu hiện: `het_han` xuyên tiến trình; `redirect_stdout(None)`) | [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5052), [L5074](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5074), [L5089](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5089) | Đồng hồ giả gốc `0` làm con thoát `1` ngay; `sys.stderr.write(...)` trong `tl_gws.py` làm ném `AttributeError` | P3 | MỞ |
| `write-set-va-pham-vi-ngoai-le` | Không có finding | `git diff --numstat` (3 tệp đúng `write_set`, `git diff --check` rc=0) | Đối chiếu §3 và §4: không sửa `agy_route.py`, `tl.py`, `tl_gws.py`, `launcher_test.py`, `ci_dang_ky_test.py` hay CI | — | SẠCH (đã đo tĩnh) |
| `thu-tu-uu-tien-va-cach-ly-giao-dien-agy-route` | Không có finding mã sản phẩm | [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L4976-L4987), [L5043-L5120](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5043-L5120) | Đúng thứ tự §2.1: hết giờ → `_cac_duong_dan` (`THIEU` thắng lỗi nạp) → `_nap_agy_route` (chỉ kiểm 3 giao diện chung) → `SETTINGS_API` riêng của API và `kiem_sub` riêng của hạn mức; giữ nguyên `_do_antigravity`, `_do_agy_thu_tu`, `_XAC_THUC_DA_DO` | — | SẠCH (đọc tĩnh; test `not_run`) |
| `hop-dong-api-va-han-muc-theo-dac-ta` | Không có finding mã sản phẩm | [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5043-L5100); [agy_route.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/agy_route.py#L135-L210); [tl_gws.py](file:///C:/tl-win/wp1808g1/reviewer/scripts/tl_gws.py#L1397-L1402) | Nhánh trực tiếp bỏ qua `tl.py`/`tl_gws.py`, từ chối chữ thường POSIX & `GEMINI_API_KEY`/`GOOGLE_API_KEY`; nhánh gián tiếp khớp `cmd_agent_creds_exec`, không dựa `.enc`; hạn mức kiểm `TL_AGY_USAGE_TIMEOUT` (`0 < x < inf`) trước `models`, tôn trọng `dung` của A trước làm tròn (`0.2` vs `0.2000001`), chặn `han_muc` ngoài `[0,1]`/`NaN`/sai kiểu/nhóm khác | — | SẠCH (đọc tĩnh; test `not_run`) |
| `hop-dong-ket-luan-va-chan-trang-doctor` | Không có finding mã sản phẩm (nợ test ghi ở `F3`) | [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L6100-L6104), [L6377-L6398](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L6377-L6398), [L6568-L6579](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L6568-L6579) | Loại `_AGY_BO_SUNG` khỏi `chua_chung_minh` (cả khi hết giờ), `chua_xac_thuc`, `ok`/`ok_kha_dung`, `_ma_doctor`, và cả hai vòng chân trang `CHUA DUNG DUOC` & `CANH BAO SOM` sau `KET LUAN  :` | — | SẠCH (đọc tĩnh; test `not_run`) |
| `an-ninh-chong-ro-bi-mat-va-loi-tho` | Không có finding mã sản phẩm (nợ test `ly_do` ghi ở `F3`) | [launcher.py](file:///C:/tl-win/wp1808g1/reviewer/.claude/dev/launcher.py#L5018-L5120) | `stdin=DEVNULL`, `stderr=DEVNULL`, không `shell=True`, không truyền bí mật qua argv, không in stdout/stderr/`ly_do`/ngoại lệ thô vào nhãn hay mô tả | — | SẠCH (đọc tĩnh; test `not_run`) |
| `tai-lieu-goi-agent-da-nen-n13` | Không có finding nội dung (`doc-claims-check` chưa chạy) | [GOI_AGENT_DA_NEN.md](file:///C:/tl-win/wp1808g1/reviewer/docs/GOI_AGENT_DA_NEN.md#L446-L448), [L488-L509](file:///C:/tl-win/wp1808g1/reviewer/docs/GOI_AGENT_DA_NEN.md#L488-L509) | Giới hạn đúng câu không gọi mạng về riêng `anthropic-api`; bảng 4 mục, nguồn trực tiếp/gián tiếp, không dựa `.enc`, sàn `TL_AGY_SUB_SAN`, phân biệt `KHONG_DO_DUOC` với `het han muc` và giữa `doctor` với `agy_route.py exec` khớp mã thực. `doc-claims-check --strict --json`: `not_run` | — | SẠCH (đọc tĩnh; `doc-claims-check` `not_run`) |

---

## 5. Kết luận

Do còn **1 finding P1** (`F1` làm hỏng đột biến dọn cây trên Windows — cổng bắt buộc M3/M9), **3 finding P2** (`F2`, `F3`, `F4`) và **1 finding P3** (`F5`), theo ADR-0060 M1 và ADR-0068 ứng viên tại `60a62aa66b1b876013b4f58bdf81580afdd62623` chưa đủ điều kiện phê duyệt.

REQUEST_CHANGES
