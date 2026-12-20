VERDICT: request_changes

# Review đặc tả lượt 1 — `K4-KET-QUA-TAI-LIEU-VA-M07` r1 (Issue #1806)

## Định danh, preflight & môi trường đo
- **Đặc tả review (`SPEC.md`):** revision `1`, `sha256`: `f8c2380e7ab5ed6032d0e49d0d08a730a15a557efbb6b5ec19fc39d6fb932b9a` (tự kiểm bằng `sha256sum`, khớp nguyên văn định danh giao việc).
- **Kho nền (`cay-kho/`):** chỉ đọc, `HEAD` `deda408bd3a2056063ca2eacb62d7a9d11852971` (merge PR #1805 của packet #1695), tree `b3a0343fb3f65fcf9459c148ef1145946faf55ae`; `git status --porcelain --ignored` sạch trước và sau toàn bộ phép đo; không sửa `cay-kho/` hay `SPEC.md`, không gọi dịch vụ mạng; mọi thử nghiệm và đột biến chạy trên bản sao tạm trong `out/` và dọn ngay sau đo.
- **Lượt review:** đặc tả, lượt `1` (không có lượt trước để đối chiếu; `doi_chieu: []`).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc).
- **Thời điểm & môi trường đo:** `2026-12-20T05:36:52Z`, `Linux 6.18.44-fc-v3140 x86_64`, `uid=0`, `Python 3.13.18` (`PYTHONDONTWRITEBYTECODE=1 python3 -B`), `ruff 0.16.9`.
- **Phân loại Windows (`ADR-0060` M3, theo đúng thứ tự, dừng ở bước đầu tiên khớp):**
  1. Bước 1 (làn lưu trữ M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): không khớp (`write_set` chạm `.claude/dev/launcher_test.py`, `docs/GOI_AGENT_DA_NEN.md`, `.claude/skills/cross-review/SKILL.md`).
  2. Bước 2 (`required` khi diff chạm `.claude/dev/**`, hoặc đặc tả khai `windows: required`): khớp cả hai (`.claude/dev/launcher_test.py` và `SPEC.md:7` `windows: required`).
  ⇒ **Chốt: `windows: required`** (dừng ở bước 2). `full_mutant_audit` (`ADR-0060` M9): **bắt buộc** (chạm `.claude/dev/**`).
- **Kết luận tổng hợp:** **`request_changes`** — có **8 finding mở** (`4 P1`, `3 P2`, `1 P3`) thuộc **4 lớp** (cả bốn slug giữ nguyên theo lịch sử kế thừa từ #1695, không đổi slug theo `ADR-0068`/`ADR-0069`).

---

## Bảng lớp (`ADR-0068` · `ADR-0069`)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | P1 | 1 (`S01`) | `mo` |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | P1 | 3 (`S02`, `S03`, `S04`) | `mo` |
| `sai-luat-luat-dung-va-ma-e` | P1 | 2 (`S05`, `S06`) | `mo` |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | P2 | 2 (`S07`, `S08`) | `mo` |

*(Ghi chú lịch sử lớp theo `ADR-0069` Q3–Q4: cả bốn lớp trên đã có mặt ở packet tiền nhiệm #1695. Theo `ADR-0069` Q3 — xem `S06` bên dưới — ba lớp có ≥2 lần khác `approve` ở #1695 (`tuong-thich-windows-ca-va-dot-bien-launcher`, `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`, `sai-so-lieu-tham-chieu-va-phan-loai-nen`) được kế thừa ở mức đúng `2`, nên lượt `dac_ta-1` này là lần thứ `3` của cả ba lớp ấy và đòi mục sổ `xet_lai_cach_lam` theo Q4/Q6 trước khi sang r2; lớp `sai-luat-luat-dung-va-ma-e` có `1` lần khác `approve` ở #1695 nên không thuộc diện kế thừa `2` của Q3.)*

---

## Chi tiết finding

### `S01` · P1 · `tuong-thich-windows-ca-va-dot-bien-launcher`
- **Chỗ trong đặc tả:** §7 mục 1 (`SPEC.md:72–73`), §8 A4 (`SPEC.md:90`), §14 (`SPEC.md:153`).
- **Cơ chế (đã quét cả lớp trên toàn đặc tả):**
  1. **Đặc tả đòi một cơ chế "thẻ `posix` trên ca" không tồn tại trong `launcher_test.py`.** `SPEC.md:72–73` viết *"Ca mang thẻ `posix` (khi không có `dir_fd` thì `dfd_kq` luôn `None`). Kèm hai đột biến, đều thẻ `posix`"*; A4 (`SPEC.md:90`) đòi *"thẻ `posix` có trên ca và cả hai đột biến"* và dùng phép làm đỏ *"gỡ thẻ `posix` của ca"*; §14 (`SPEC.md:153`) lặp lại *"ca mang thẻ `posix`"*. Trong mã nền `cay-kho/.claude/dev/launcher_test.py:72–75`, decorator `@ca` chỉ nhận đúng một đối số `fn` (`def ca(fn): kiem_registry([*CA, fn]); CA.append(fn); return fn`), `CA` là danh sách hàm thuần, và trong toàn bộ 20.417 dòng có **0** lời gọi `@ca(...)` mang tham số. Phần tử thứ tư `("posix", ly_do)` **chỉ tồn tại ở bảng `DOT_BIEN`** (`launcher_test.py:19927–19940`). Ca POSIX trong `launcher_test.py` bỏ qua trên Windows bằng cách trả về một chuỗi lý do trong thân hàm (như `r1252_mo_thu_muc_luot_dung_mot_lan` ở `launcher_test.py:15720–15721`: `if not m._CO_DIR_FD: return "bo qua: nen khong co dir_fd"`), khi đó `chay_bo_ca` (`20229`) và `cham_mot_ca` (`218`) xếp là `BO QUA` (`bo_qua`). Vì vậy executor không thể thực hiện đúng chữ đặc tả mà không tự chế thêm cơ chế harness ngoài §7.1.
  2. **Mâu thuẫn với `ADR-0060` M3(a) và cổng `packet_loop.py` K6 nếu ca mới trả `BO QUA` (`skipped`) trên Windows.** A4 (`SPEC.md:90`) yêu cầu *"Windows (M3) liệt kê ba thứ ấy là `BO QUA`/`KHONG DO DUOC` có lý do, không `hong`"*. Trong khi đó `ADR-0060` M3(a) quy định *"test bắt buộc bị `skipped`/`not_run` ⇒ không xanh"*, và cổng `packet_loop.py:3978–3983` (`k6`) cưỡng chế `all(x.get("ket_qua") == "passed" for x in ts)` trên `--windows-json`. Nếu lượt M3 kê riêng ID `r1806_dong_fd_khi_doc_kq_nem` ở trạng thái `skipped`/`BO QUA` như A4 viết, chính `kiem-merge` K6 sẽ chặn đỏ (giống đúng bẫy #1748 từng phải mở điều khoản M3(a.1)). Trái lại, trên bản mô phỏng Windows (`_CO_DIR_FD=False`), chạy `lenh_run` thật với `{KET_QUA_FILE}` và tiêm `KeyboardInterrupt` vào `_doc_ket_qua` vẫn chạy sạch qua `try/finally` (`dfd_kq` là `None`, không văng lỗi khi kiểm `if dfd_kq is not None:`), trả `qua` — đúng mẫu `r1695_ket_thuc_som` của #1695 (`5/5` ca `r1695_*` `qua` trên mô phỏng Windows, chỉ các đột biến `DOT_BIEN` mang thẻ `("posix", ...)` báo `KHONG DO DUOC`).
- **Bằng chứng tự đo:**
  - `inspect.signature(lt.ca)` trên `cay-kho/.claude/dev/launcher_test.py:72`: `(fn)`; đếm dòng `@ca(` trên toàn tệp: `0`.
  - Mô phỏng Windows trên bản sao trong `out/` (`LA_WINDOWS=True`, `m._CO_DIR_FD=False`):
    - Ca trả chuỗi lý do (`if not m._CO_DIR_FD: return "bo qua: ..."`): `cham_mot_ca` ⇒ `('bo_qua', 'r1806_win_skip')`.
    - Ca chạy nhánh không `dir_fd` (khẳng định `KeyboardInterrupt` thoát ra sạch và `dfd is None`): `cham_mot_ca` ⇒ `('qua', 'r1806_win_run_both')`.
  - Đối chiếu `cay-kho/.claude/dev/packet_loop.py:3982`: `all(x.get("ket_qua") == "passed" for x in ts)`.
- **Đề xuất sửa (theo lớp `tuong-thich-windows-ca-va-dot-bien-launcher`):**
  - Bỏ cụm sai *"thẻ `posix` trên ca"* ở §7.1, A4, §14 (chỉ giữ thẻ thứ tư `("posix", "khong dir_fd thi dfd_kq luon None (#1806)")` cho hai mục trong `DOT_BIEN`).
  - Chọn tường minh **một** hợp đồng Windows không xung đột K6:
    - *(Khuyến nghị — cùng mẫu #1695 `r1695_ket_thuc_som` + `r1695_bo_dong_fd_phong`):* Trên nền có `_CO_DIR_FD`, ca khẳng định `len(ghims) == 1`, `EBADF`, `getattr(g, "da_dong", False) is True`; trên nền không có `_CO_DIR_FD` (Windows), ca vẫn chạy `lenh_run` với `KeyboardInterrupt` tiêm vào `_doc_ket_qua` và khẳng định ngoại lệ truyền ra nguyên vẹn với `dfd is None` ⇒ ca **`qua` (`passed`)** trên Windows (0 ca `BO QUA` mới, xanh K6); hai đột biến `DOT_BIEN` mang phần tử thứ tư `("posix", ...)` báo `KHONG DO DUOC` có lý do trên Windows (phép làm đỏ của A4: gỡ thẻ `("posix", ...)` của một đột biến ⇒ trên Windows đột biến báo `SAI` vì ca vẫn `qua`).
    - *(Hoặc, nếu cố ý bỏ qua ca trên Windows như `r1252_mo_thu_muc_luot_dung_mot_lan:15720`):* Ghi đúng cơ chế `if not m._CO_DIR_FD: return "bo qua: ..."` (không gọi là "thẻ `posix`"), và ghi rõ trong A4/G2 cách lập `--windows-json` cho K6 sao cho không vi phạm `ADR-0060` M3(a) (`all(ket_qua == "passed")`).

---

### `S02` · P1 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §7 mục 1 (`SPEC.md:69–75`), §8 A2–A3 (`SPEC.md:88–89`).
- **Cơ chế (đã quét đủ các bẫy đo và đường thoát đột biến của mục tiêu 1):**
  1. **Đọc thẳng thuộc tính `da_dong` trên `_FdGhim` gây `AttributeError` ⇒ `"loi"` (tín dụng giả ⇒ `SAI`) trên cả hai đột biến!** Trong `cay-kho/.claude/dev/launcher.py:1239–1245`, `_FdGhim(int)` không có `__init__`/`__new__` khởi tạo `da_dong = False`; thuộc tính `da_dong` chỉ được tạo lười bên trong `dong()` qua `self.__dict__.setdefault("da_dong", False)`. Khi chạy hai đột biến (nơi `dong()` không được gọi), đọc thẳng `ghim.da_dong` ném `AttributeError: '_FdGhim' object has no attribute 'da_dong'`. Trong `launcher_test.py:206–218` (`cham_mot_ca`), chỉ `TinHieuChotCa` là `"giet"`, còn mọi `Exception` khác (gồm `AttributeError`) bị xếp `"loi"` (tín dụng giả), làm `ket_luan_mutant` (`221–236`) kết luận **`SAI`**. Phải bắt buộc đọc an toàn bằng `getattr(ghim, "da_dong", False) is True` (hoặc `ghim.__dict__.get("da_dong") is True`).
  2. **Đột biến giữ ca XANH mà vẫn bỏ việc đóng fd ngay trên đường chạy thường (và trên mọi ngoại lệ khác `KeyboardInterrupt`)!** Ca mô tả ở §7.1 chỉ kiểm đường ném `KeyboardInterrupt`. Tự dựng hai đột biến phản chứng trên `launcher.py:3215–3219` — đổi `finally:` thành `except BaseException: if dfd_kq is not None: dfd_kq.dong(); raise` (`m_except_base_only`) hoặc `except KeyboardInterrupt: ... raise` (`m_except_ki_only`) — thì **cả `r1806_dong_fd_khi_doc_kq_nem` lẫn toàn bộ 5/5 ca `r1695_*` đều XANH (`0/6` ca giết)**, trong khi trên mọi lượt chạy bình thường `dfd_kq` không còn được đóng ngay nữa (bỏ ngỏ cho `__del__`). Tương tự, đột biến đóng `dfd_kq` TRƯỚC `_doc_ket_qua` (`m_close_before_doc`) vẫn giữ `r1806_dong_fd_khi_doc_kq_nem` XANH nếu hàm giả `_doc_ket_qua` không khẳng định `dfd` còn đang mở lúc đi vào. Ngoài ra, nếu `r1806_bo_try_finally_doc_kq` thay khối `try/finally` bằng lời gọi trần `ban_ghi.update(_doc_ket_qua(...))` (bỏ cả `dfd_kq.dong()`), thì hành vi của nó trùng hệt `r1806_bo_dong_trong_finally` (`try: ... finally: pass`) trên mọi đường chạy; muốn hai đột biến cô lập hai tính chất khác nhau thì `r1806_bo_try_finally_doc_kq` nên bỏ vỏ `try/finally` nhưng giữ `if dfd_kq is not None: dfd_kq.dong()` sau lệnh gọi (chỉ hỏng khi `_doc_ket_qua` ném), còn đường chạy thường trong ca sẽ bắt thêm cả đột biến đổi `finally:` sang `except BaseException:`.
  3. **Bẫy `__del__` theo reference counting của CPython và rò trạng thái `gc.disable()` + rò fd khi ca đỏ ở A3:**
     - Tự đo: với `gc.disable()` bật nhưng chỉ giữ số nguyên `int(dfd)` (không giữ tham chiếu mạnh tới đối tượng `_FdGhim` hay ngoại lệ `KeyboardInterrupt`), khi `lenh_run` thoát khung gọi, CPython reference counting giảm refcount xuống `0` và gọi `_FdGhim.__del__` **ngay lập tức** dù `gc` đang tắt ⇒ **8/8 đột biến đều ra `qua`** (ca xanh giả hoàn toàn nhờ `__del__`). Nên thứ thực sự chặn `__del__` là **giữ tham chiếu mạnh tới đối tượng `_FdGhim`** (như A3 nêu), không phải `gc.disable()`.
     - `_co_lap_toan_cuc()` (`launcher_test.py:2169–2203`) **không** lưu/khôi phục trạng thái `gc`. A3 (`SPEC.md:89`) chỉ viết *"`gc.disable()` trước `lenh_run` và chỉ `gc.enable()` sau khẳng định"* mà không yêu cầu đặt khôi phục `gc` (theo trạng thái trước ca) và đóng `ghim.dong()` trong khối `finally:` của ca. Nếu viết tuyến tính sau `bang(...)`, mỗi lần đột biến làm `bang(...)` ném `TinHieuChotCa` (trong `--dot-bien` hoặc `--lap-ca --lan 10`), `gc.enable()` không chạy — để `gc` tắt suốt phần còn lại của tiến trình và rò fd thư mục đang mở.
- **Bằng chứng tự đo (chạy trên bản sao `launcher.py`/`launcher_test.py` trong `out/`, `rc=0`):**
  - Mode `bare_attr_first` (đọc thẳng `g.da_dong`):
    - `neutral`: `qua`; `m_bare_call`: `loi (AttributeError: '_FdGhim' object has no attribute 'da_dong')`; `m_no_try_keep_dong`: `loi (AttributeError)`; `m_bo_dong_finally`: `loi (AttributeError)`; `m_raw_os_close`: `loi (AttributeError)`.
  - Mode `safe_getattr` (giữ `ghims.append(dfd)`, dùng `getattr(g, "da_dong", False)`, chỉ thử đường `KeyboardInterrupt`):
    - `neutral`: `qua`; `m_bare_call`: `giet`; `m_no_try_keep_dong`: `giet`; `m_bo_dong_finally`: `giet`; `m_raw_os_close`: `giet`; **`m_except_base_only`: `qua`**; **`m_except_ki_only`: `qua`**; **`m_close_before_doc`: `qua`**.
    - Toàn bộ 5 ca `r1695_*` trên `m_except_base_only` và `m_except_ki_only`: `5/5 qua` (`0/6` giết).
  - Mode `no_ref_int_only` (`gc.disable()` bật, chỉ lưu `int(dfd)`): `8/8` (`neutral` + 7 đột biến) đều `qua`!
  - Bản mẫu cải tiến `r1806_improved` (chạy hai nhánh: `nem_ki` + `binh_thuong`; giữ `ghims.append(dfd)`; khẳng định `dfd` còn mở lúc vào `_doc_ket_qua`; kiểm `EBADF` và `getattr(g, "da_dong", False) is True`; khôi phục `gc` và đóng `ghim.dong()` trong `finally:`): `neutral` ⇒ `qua`, **7/7 đột biến** (`m_bare_call`, `m_no_try_keep_dong`, `m_bo_dong_finally`, `m_except_base_only`, `m_except_ki_only`, `m_raw_os_close`, `m_close_before_doc`) ⇒ **`giet`** (`TinHieuChotCa`, 0 `loi`).
- **Đề xuất sửa (theo lớp `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`):**
  - Trong §7.1: (a) ghi rõ bắt giữ chính đối tượng `_FdGhim` (từ đối số `dfd` truyền vào `_doc_ket_qua` hoặc bọc `_FdGhim`, không chỉ `int(dfd)`), khẳng định `dfd` còn đang mở lúc vào `_doc_ket_qua`, và đọc trạng thái đóng bằng `getattr(dfd, "da_dong", False) is True` để tránh `AttributeError` (tín dụng giả); (b) kiểm tra đóng ngay trên **cả hai đường** (đường tiêm `KeyboardInterrupt` và đường `_doc_ket_qua` trả về bình thường) để giết luôn đột biến đổi `finally:` thành `except BaseException:`; (c) nêu rõ `r1806_bo_try_finally_doc_kq` giữ `if dfd_kq is not None: dfd_kq.dong()` sau lời gọi trần (cô lập `try/finally`), khác với `r1806_bo_dong_trong_finally` (`finally: pass`).
  - Trong A3: bắt buộc khôi phục `gc` (`if gc_was: gc.enable()`) và dọn `ghim.dong()` trong khối `finally:` của ca (sau khi các khẳng định đã xong hoặc đã ném `TinHieuChotCa`), đồng thời giải thích chính xác rằng giữ tham chiếu tới `_FdGhim` mới chặn `__del__` của CPython (có thể gọi `gc.collect()` trước khẳng định hoặc giữ `gc.disable()` theo Q-quyết định nhưng vẫn phải giữ tham chiếu mạnh tới `_FdGhim`).

---

### `S03` · P1 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §6 gạch đầu dòng 3 (`SPEC.md:64`), §8 S2 (`SPEC.md:94`), §14 (`SPEC.md:150–155`).
- **Cơ chế (đã quét cả phạm vi `doctrine-scan` cho cả mục tiêu 2 và 3):**
  1. **`doctrine-scan --root .` KHÔNG hề quét `docs/GOI_AGENT_DA_NEN.md` (mục tiêu 2)!** Trong `cay-kho/.claude/dev/packet_loop.py:1786–1798`, `cmd_doctrine_scan` chỉ nạp vào `muc_tieu`: `.claude/skills/**/*.md`, `.agents/skills/**/*.md`, `CLAUDE.md`, và các tệp truyền tường minh qua `--path`. Tệp `docs/GOI_AGENT_DA_NEN.md` hoàn toàn nằm ngoài danh sách mặc định. Vì thế S2 ghi cột mục tiêu `2, 3` với lệnh `python .claude/dev/packet_loop.py doctrine-scan --root .` là **mù 100% đối với mục tiêu 2**: có thể chép nguyên văn cả một đoạn luật protocol vào mục mới của `docs/GOI_AGENT_DA_NEN.md` mà S2 vẫn trả `rc=0`.
  2. **§6 khai quá phạm vi canh của `doctrine-scan` (nói canh cả ADR) và S2 né luật L3 bằng lối thoát mềm + thiếu bằng chứng dương:** `SPEC.md:64` viết *"Không chép luật protocol hay ADR vào tài liệu; `doctrine-scan` canh."* Trong mã (`packet_loop.py:1686–1709`, `1814–1835`), `doctrine-scan` chỉ lấy n-gram từ `docs/PROTOCOL_DA_PHIEN.md` (ngưỡng ≥10 từ nguyên văn cho skills/adapter, ≥15 cho `CLAUDE.md`) và danh sách `FORBIDDEN_DOCTRINE_PHRASES` — nó **không đọc `docs/adr/*.md`** và không bắt câu ngắn <10 từ hay câu diễn đạt lại (nợ `INV-20-CHI-DO-CHEP-NGUYEN-VAN` của `ADR-0068`). Ngoài ra S2 chỉ đòi `rc 0` (không đòi bằng chứng dương *"đã quét N tệp, 0 chỗ chép doctrine"* theo `CLAUDE.md`) và dùng vế thoái lui *"nếu không đỏ, ghi thẳng là `doctrine-scan` không canh câu ấy"* thay vì chỉ rõ đột biến ≥10 từ nguyên văn từ `docs/PROTOCOL_DA_PHIEN.md` (ngoài khối mã) + `--path docs/GOI_AGENT_DA_NEN.md`.
- **Bằng chứng tự đo (trên `cay-kho/` và bản sao trong `out/`):**
  - Chép nguyên văn 34 từ từ `docs/PROTOCOL_DA_PHIEN.md` §1 vào bản sao `docs/GOI_AGENT_DA_NEN.md`:
    - `python3 -B cay-kho/.claude/dev/packet_loop.py doctrine-scan --root out/_thu_ds` ⇒ **`rc=0`**, stdout `doctrine-scan: sạch — đã quét 2 tệp, 0 chỗ chép doctrine` (mù hoàn toàn).
    - Thêm `--path out/_thu_ds/docs/GOI_AGENT_DA_NEN.md` ⇒ **`rc=6`**, stderr `[chep-protocol] chép doctrine: '(34 từ) ...'`.
  - Trên nền thật `deda408`: `python3 -B cay-kho/.claude/dev/packet_loop.py doctrine-scan --root cay-kho --path cay-kho/docs/GOI_AGENT_DA_NEN.md` ⇒ **`rc=0`**, stdout `doctrine-scan: sạch — đã quét 13 tệp, 0 chỗ chép doctrine` (xanh sẵn trên nền, dùng được ngay!).
  - Chép nguyên văn 34 từ protocol vào bản sao `.claude/skills/cross-review/SKILL.md` ⇒ **`rc=6`**; chép 8 từ protocol (`Diff ngoài effective write set bị từ chối`) ⇒ **`rc=0`**; chép câu luật 15 từ của `ADR-0069` Q3 (`Chạm trần, hay gặp dừng cứng của Q4, không phải câu hỏi chủ kho.`) ⇒ **`rc=0`**.
- **Đề xuất sửa (theo lớp `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`):**
  - Sửa S2 thành: `python .claude/dev/packet_loop.py doctrine-scan --root . --path docs/GOI_AGENT_DA_NEN.md`, đòi `rc=0` VÀ bằng chứng dương `doctrine-scan: sạch — đã quét 13 tệp, 0 chỗ chép doctrine` (đủ 12 tệp mặc định + `docs/GOI_AGENT_DA_NEN.md`).
  - Cột "làm nó ĐỎ" của S2: đột biến trên bản sao bằng một câu luật nguyên văn ≥10 từ ngoài code fence của `docs/PROTOCOL_DA_PHIEN.md` chép riêng vào **cả hai** vị trí mới (mục mới ở `docs/GOI_AGENT_DA_NEN.md` và đoạn mới ở `.claude/skills/cross-review/SKILL.md`) ⇒ cả hai đều phải ra **`rc=6`**.
  - Sửa §6 gạch đầu dòng 3 và bổ sung §14: ghi rõ `doctrine-scan` chỉ canh n-gram nguyên văn từ `docs/PROTOCOL_DA_PHIEN.md` và `FORBIDDEN_DOCTRINE_PHRASES` (nợ `INV-20-CHI-DO-CHEP-NGUYEN-VAN`); phần "không chép luật ADR / không diễn đạt lại" do reviewer đọc.

---

### `S04` · P2 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §8 D1, D2, S1 (`SPEC.md:91–93`).
- **Cơ chế (đối chiếu đủ năm vế L6(a)–(e) của `.claude/skills/soan-spec/SKILL.md`):**
  1. **D1 thiếu nhiều yêu cầu cốt lõi của Mục tiêu 2 / §3.3 và chỉ đếm từ khoá rời thay vì toàn bộ lời khẳng định (vi phạm L6(b), L6(c)):**
     - D1 hoàn toàn không kiểm: `ma_thoat` (và vế *"không đổi"*), `kiem-merge`, `--offline-run-json`, `--offline-stdout` (Mục tiêu 2 đòi ví dụ lệnh `kiem-merge … --offline-run-json … --offline-ket-qua …`), *"đường dẫn tuyệt đối"*, *"một luồng"*, điều kiện *"chỉ có bốn khoá khi lệnh chứa `{KET_QUA_FILE}`"*, hay toàn bộ tiêu đề `### \`{KET_QUA_FILE}\` — tệp kết quả của lượt, có băm` (chỉ kiểm tiền tố `### \`{KET_QUA_FILE}\`` và không chốt biên kết thúc mục ở tiêu đề `^#{1,3} ` kế tiếp, cũng không nêu tách đoạn tôn trọng code fence khi trong khối mã có dòng trống).
     - D1 chỉ kiểm chuỗi trần `_cho_cay_chet_truoc_bam` thay vì khẳng định có chiều *"sau `_cho_cay_chet_truoc_bam`"*, và không có đột biến đổi hậu tố/đảo nghĩa theo L6(b) (*"đổi hậu tố thì đỏ"*): cả 5 đột biến của D1 chỉ xoá chuỗi hoặc dời mục.
  2. **D2 vi phạm L6(a) (chỉ có vế âm, không có vế dương), vừa lọt sai nghĩa vừa BÁO ĐỎ OAN trên câu đúng sự thật!**
     - D2 chỉ kiểm `0 khớp` ba cụm cấm (`người gọi chọn`, `tự chọn đường dẫn`, `--ket-qua-file`), không đòi bất kỳ vế dương nào khẳng định người gọi không chọn đường dẫn (xoá sạch câu ấy ⇒ vẫn xanh D1 + D2, vi phạm L6(a)).
     - **Báo đỏ oan (false-positive):** viết câu hoàn toàn ĐÚNG hợp đồng *"Launcher luôn tự đặt `<thư mục lượt>/ket-qua.json`; không có cờ `--ket-qua-file` và người gọi không được tự chọn đường dẫn."* ⇒ dính **2 khớp cấm** (`tự chọn đường dẫn` và `--ket-qua-file`) ⇒ **ĐỎ OAN**!
     - **Xanh giả (false-negative):** viết văn bản đảo ngược gần như toàn bộ hợp đồng (`đường dẫn tương đối`, `do user tuỳ chỉnh qua --ket-qua`, `ma_thoat đổi thành 1`, `đọc TRƯỚC _cho_cay_chet_truoc_bam`, `hai luồng`, `--offline-ket-qua chạy độc lập không cần run.json`) ⇒ **đạt cả D1 lẫn D2 (100% XANH)**!
  3. **S1 thiếu các yêu cầu của Mục tiêu 3 và thiếu đột biến L6(b):** Mục tiêu 3 (`SPEC.md:79–81`) đòi nêu `verdict_lop.v1`, `run.json`, `kiem-merge`, `--offline-run-json`, `--offline-ket-qua`, `{KET_QUA_FILE}`, trỏ về mục mới ở `docs/GOI_AGENT_DA_NEN.md`. S1 (`SPEC.md:93`) chỉ kiểm 3 chuỗi `{KET_QUA_FILE}`, `--offline-ket-qua`, `docs/GOI_AGENT_DA_NEN.md` — bỏ sót hẳn `verdict_lop.v1`, `run.json`, `kiem-merge`, `--offline-run-json`; thiếu đột biến *"ngắt dòng lại giữ chữ ⇒ xanh"* và *"đổi hậu tố/đảo nghĩa ⇒ đỏ"* của L6(b).
  4. **Thiếu khai báo vế không áp dụng theo L6:** `soan-spec` L6 quy định *"vế nào không áp dụng thì ghi thẳng vì sao trong tiêu chí"*; D1, D2, S1 chưa ghi vì sao L6(d) (chữ/chữ số — hoặc nên phủ cả `năm`/`5` và `bốn`/`4` nếu kiểm số lượng) và L6(e) (6 vị trí cổng §20) không áp dụng.
- **Bằng chứng tự đo (trên script Python kiểm định D1/D2 trong `out/`):**
  - Văn bản đảo nghĩa đầy đủ (đường dẫn tương đối, user chọn qua `--ket-qua`, `ma_thoat` đổi thành 1, đọc TRƯỚC `_cho_cay_chet_truoc_bam`, hai luồng, không cần `run.json`): **`D1=True, D2=True`**.
  - Câu đúng hợp đồng `"Launcher luôn tự đặt <thư mục lượt>/ket-qua.json; không có cờ --ket-qua-file và người gọi không được tự chọn đường dẫn."`: D2 báo lỗi với **`['tự chọn đường dẫn', '--ket-qua-file']`**.
- **Đề xuất sửa (theo lớp `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`):**
  - **D1:** Chốt biên mục (từ dòng tiêu đề chính xác `### \`{KET_QUA_FILE}\` — tệp kết quả của lượt, có băm` tới trước tiêu đề `^#{1,3} ` kế tiếp, tách đoạn nhận biết code fence); bổ sung đủ vế dương và lời khẳng định trọn vẹn: `đường dẫn tuyệt đối` + `<thư mục lượt>/ket-qua.json`, khẳng định dương *"người gọi không chọn vị trí"* (hoặc *"launcher tự đặt"*), đủ 4 khoá + điều kiện chỉ xuất hiện khi lệnh có `{KET_QUA_FILE}`, đủ 5 trạng thái nguyên từ trong backtick, cụm có chiều *"sau `_cho_cay_chet_truoc_bam`"*, *"một luồng"*, *"`ma_thoat` không đổi"*, và ví dụ `kiem-merge` chứa đủ `--offline-run-json`, `--offline-ket-qua`, kèm nhắc `--offline-stdout`. Bổ sung đột biến đảo hậu tố theo L6(b) (đổi `sau` → `trước` trước `_cho_cay_chet_truoc_bam`, đổi `không đổi` → `đổi` sau `ma_thoat` ⇒ đỏ).
  - **D2:** Chuyển sang cặp **vế dương + vế âm có xét cực tính** (L6(a)): đòi ≥1 khẳng định dương rằng người gọi không chọn vị trí, và chỉ cấm câu khẳng định ngược cực tính (vd regex negative lookbehind `(?<!không )(?<!không được )(người gọi chọn|tự chọn đường dẫn)`, không chặn câu phủ định *"không có cờ `--ket-qua-file`"*).
  - **S1:** Bổ sung `verdict_lop.v1`, `run.json`, `kiem-merge`, `--offline-run-json` vào tập chuỗi bắt buộc (khớp từng mục tiêu 3), thêm đột biến ngắt dòng giữ nghĩa (xanh) và đột biến đảo nghĩa/xoá `verdict_lop.v1` (đỏ). Ghi rõ lý do L6(d)/(e) không áp dụng (hoặc áp L6(d) cho mọi chữ số nếu kiểm) trong D1/D2/S1.

---

### `S05` · P1 · `sai-luat-luat-dung-va-ma-e`
- **Chỗ trong đặc tả:** §10 `luat_dung` (`SPEC.md:117–121`), §11 `pham_vi_e` (`SPEC.md:125–126`), §13 (`SPEC.md:148`).
- **Cơ chế (đã quét toàn bộ đặc tả về điểm dừng, trần và mọi câu nhắc "chủ kho"):**
  1. **Mâu thuẫn trực tiếp với `ADR-0069` Q3 ở §10 dòng 119!** Đặc tả khai `tran_dung_som: ADR-0069` (`SPEC.md:6`). Theo `ADR-0069` Q3 (`docs/adr/0069-dung-som-vong-va.md:41–56`): *"Với đặc tả có dòng khai, ADR này thay đường nâng trần bằng khối `nang_tran` của `ADR-0048`, `ADR-0052`, `ADR-0053` và `ADR-0055` trên bốn trục của Q2, và thay câu của protocol §12 rằng chạm trần mà cần thêm lời gọi hay vòng là E2. **Chạm trần, hay gặp dừng cứng của Q4, không phải câu hỏi chủ kho.**"* Phiên buộc tự chọn đường **thu hẹp** (trục 4, r4) hoặc **tách** (mọi trục và dừng cứng Q4) và ghi mục sổ `uy_quyen_quyet_dinh.v1` loại `khac` theo `ADR-0067`. Trái lại, `SPEC.md:117–119` gộp chung *"các trần của `ADR-0053`, `ADR-0055`, `ADR-0069` (Q2 trần vòng; Q4 lớp lặp lại)"* (bỏ sót luôn Q3!) rồi viết *"E2: chạm trần cứng của các ADR trên, hoặc cần `nang_tran`, thì hỏi chủ kho kèm số đo và phương án tách."* Câu này chỉ thị sai cho executor đi xin `nang_tran` / hỏi chủ kho theo E2 khi chạm trần `ADR-0055` / `ADR-0069` Q2–Q4 (trong khi chỉ trần kích thước của `ADR-0053` nằm ngoài bốn trục Q2 mới còn đường `nang_tran` / E2!).
  2. **Thiếu phần bắt buộc mang theo của mã E2, E3 theo `ADR-0067` và `soan-spec` L7:**
     - `soan-spec` L7 quy định dòng loại (ii) của `luat_dung` phải ghi *"Mã E1, E2 hay E3 của danh sách đóng, **kèm thứ ADR ấy bắt mang theo khi hỏi**"*.
     - Bảng `ADR-0067` (`docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:25–27`) bắt buộc:
       - `E1`: *"gốc rễ, các phương án đã thử và vì sao hỏng, một đề xuất"* (vắng trong §10 dù có vòng `xet_lai_cach_lam`);
       - `E2`: *"mức đã dùng, còn thiếu bao nhiêu, để làm gì"* (§10 ghi sai thành *"số đo và phương án tách"*);
       - `E3`: *"quyết định nào, bằng chứng, hậu quả nếu giữ nguyên"* (§10 chỉ ghi *"kèm phép đo"*).
  3. **Hai câu "chờ/hỏi chủ kho" trong đặc tả không gắn mã E (vi phạm `soan-spec` L7):** `soan-spec` L7 quy định *"Câu nào trong đặc tả nói tới việc hỏi, báo hay chờ chủ kho thì phải mang một mã E"*. Quét toàn bộ `SPEC.md` phát hiện hai câu thiếu mã E:
     - `SPEC.md:125–126` (§11): *"#1806 không thuộc Mission đã duyệt hướng nên đặc tả chờ chủ kho duyệt băm."* (thiếu mã **E2** — quyền duyệt băm đặc tả ngoài Mission chưa được uỷ quyền bởi `ADR-0067` QĐ2).
     - `SPEC.md:148` (§13): *"chủ kho cho phép từng nhánh khi cấp lease."* (thiếu mã **E2** — `ops/lease_publish.py` vẫn đòi `granted_by` chủ kho và `ADR-0067` QĐ5 chỉ áp cho Mission đã duyệt hướng).
     - Ngoài ra, §10 chưa liệt kê các tình huống E2 thật của packet này: thiếu máy Windows M3 / ca đỏ trong write set (M3(c)), thiếu lượt `full_mutant_audit` (M9), thiếu quyền mở Issue khi tách theo Q3, duyệt băm đặc tả / cấp lease / duyệt merge M7 (theo bảng chuyển tiếp `ADR-0067`).
- **Bằng chứng tự đo:** Đối chiếu trực tiếp `SPEC.md:6, 117–126, 148` với `cay-kho/docs/adr/0069-dung-som-vong-va.md:41–56`, `cay-kho/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:23–30, 179–196` và `cay-kho/.claude/skills/soan-spec/SKILL.md:124–148`.
- **Đề xuất sửa (theo lớp `sai-luat-luat-dung-va-ma-e`):**
  - §10 dòng 1: dẫn đủ `protocol §12`, `ADR-0053`, `ADR-0055`, và `ADR-0069` (**Q2 trần; Q3 thu hẹp/tách — không `nang_tran`, không hỏi chủ kho trên bốn trục Q2 và dừng cứng Q4; Q4 lớp lặp lại**).
  - §10 dòng E1–E3: tách rành mạch từng mã kèm đúng bộ thông tin bắt buộc của `ADR-0067`:
    - **E1** (bế tắc sau `xet_lai_cach_lam`): mang theo gốc rễ, các phương án đã thử và vì sao hỏng, một đề xuất.
    - **E2** (chỉ cho trần kích thước `ADR-0053` nếu cần `nang_tran`, hoặc thiếu tài nguyên/quyền: duyệt băm đặc tả ngoài Mission, cấp lease, duyệt merge M7, máy Windows M3 offline/ca đỏ trong write set, thiếu lượt `full_mutant_audit` M9, thiếu quyền mở Issue khi tách theo Q3): mang theo mức đã dùng, còn thiếu bao nhiêu, để làm gì.
    - **E3** (phát hiện mã `launcher.py` sai hoặc bằng chứng đảo ngược quyết định Q1–Q11 của chủ kho; không tự mở rộng `write_set`): mang theo quyết định nào, bằng chứng, hậu quả nếu giữ nguyên.
  - Gắn mã **(E2)** vào hai câu chờ/xin chủ kho ở §11 (`SPEC.md:125–126`) và §13 (`SPEC.md:148`).

---

### `S06` · P2 · `sai-luat-luat-dung-va-ma-e`
- **Chỗ trong đặc tả:** §12 `hinh_dang_ke_thua` (`SPEC.md:128–142`).
- **Cơ chế (đối chiếu đủ 8 bản ghi `verdict_lop_1695/*.json` với `ADR-0069` Q3 & Q4):**
  Số đếm thô lượt khác `approve` trong #1695 của §12 khớp đúng dữ liệu `verdict_lop_1695/` (`3`: `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`, `hop-dong-duong-dan-va-toctou-ket-qua`, `sai-so-lieu-tham-chieu-va-phan-loai-nen`; `2`: `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`, `tuong-thich-windows-ca-va-dot-bien-launcher`; `1`: `ro-ri-fd-ghim-ket-qua-khi-ngoai-le`, `k4-k5-va-mien-cong-che-nhau`, `sai-luat-luat-dung-va-ma-e`). Tuy nhiên cách áp luật `ADR-0069` lên các số đếm ấy có **ba sai lệch**:
  1. **Áp sai luật kế thừa của `ADR-0069` Q3 cho ba lớp có 3 lần ở #1695:** #1806 là packet kế nhiệm gánh phần mục tiêu tài liệu tách từ #1695 r4 theo `ADR-0069` Q3 mục 1 (chính `SPEC.md:35` dẫn *"ADR-0069 Q3 mục 1"*) và mang cờ `tran_dung_som: ADR-0069`. Theo `ADR-0069` Q3 (`docs/adr/0069-dung-som-vong-va.md:60–64`): *"mỗi lớp mà packet cũ đã có từ hai lần xuất hiện trở lên được tính là đã có **đúng hai lần xuất hiện** trong packet kế nhiệm. Đặc tả kế nhiệm liệt kê các lớp ấy ở mục `hinh_dang_ke_thua`. Vì vậy mỗi lần lớp ấy xuất hiện ở packet kế nhiệm đều cần mục sổ mới, và lần thứ ba ở đó là lần thứ năm theo Q4."* §12 giữ nguyên số `3` thành `lần kế tiếp: lần 4; lần 5 là dừng cứng`, khiến ba lớp này chạm dừng cứng ngay ở lượt thứ **2** trong #1806 thay vì lượt thứ **3** như Q3 quy định!
  2. **Bỏ sót nghĩa vụ ghi sổ `xet_lai_cach_lam` ở lần thứ 4 (`ADR-0069` Q4 mục 2):** Ở cả ba hàng ghi `lần 4; lần 5 là dừng cứng` (`SPEC.md:136, 138, 140`), bảng bỏ mất vế `⇒ ghi sổ xet_lai_cach_lam`. Theo `ADR-0069` Q4 mục 2 (`0069-dung-som-vong-va.md:72–73`): *"Từ lần xuất hiện thứ ba, MỖI lần xuất hiện cần một mục sổ `xet_lai_cach_lam` MỚI neo đúng lượt ấy theo Q6. Mục sổ của một lượt không thay cho lượt khác."* (Cả lần 3 lẫn lần 4 đều bắt buộc có mục sổ mới!)
  3. **Đối xử bất nhất với ba lớp có đúng 1 lần xuất hiện và đã đóng ở #1695:** `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` (1 lần ở `ma-1`, đã `dong` ở `ma-3`) được đưa vào bảng với cột `lần kế tiếp: lần 2` (`SPEC.md:139`), trong khi `k4-k5-va-mien-cong-che-nhau` và `sai-luat-luat-dung-va-ma-e` (cùng 1 lần ở `dac_ta-1`, đã `dong` ở `dac_ta-2`) lại bị đẩy ra câu chú thích dưới bảng mà không ghi `lần kế tiếp` (`SPEC.md:142`). Theo `ADR-0069` Q3, chỉ lớp có **≥2 lần** ở packet cũ mới kế thừa thành `2`; các lớp có `1` lần không thuộc diện kế thừa Q3 (nên nếu ghi tham chiếu lịch sử theo L4 thì cả ba lớp `1` lần phải đối xử đồng nhất).
- **Bằng chứng tự đo:**
  - Script Python đọc cả 8 tệp `verdict_lop_1695/*.json` (khớp byte-exact với tag `luu-tru/wp1695-r4-lease-hoso`, `diffs=0`), sắp theo `(luc, loai, luot)` và lọc `ket_luan != "approve"`:
    - `≥2` lần (5 lớp kế thừa Q3 ⇒ khởi điểm `2` trong #1806): `hop-dong-duong-dan-va-toctou-ket-qua` (3: `dac_ta-1,-2,-3`), `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` (3: `dac_ta-1,-2,-3`), `sai-so-lieu-tham-chieu-va-phan-loai-nen` (3: `dac_ta-1,-2,-3`), `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` (2: `ma-1,-3`), `tuong-thich-windows-ca-va-dot-bien-launcher` (2: `ma-1,-3`).
    - `1` lần (3 lớp, đều đã `dong` ở #1695): `ro-ri-fd-ghim-ket-qua-khi-ngoai-le` (`ma-1`, đóng ở `ma-3`), `k4-k5-va-mien-cong-che-nhau` (`dac_ta-1`, đóng ở `dac_ta-2`), `sai-luat-luat-dung-va-ma-e` (`dac_ta-1`, đóng ở `dac_ta-2`).
- **Đề xuất sửa (theo lớp `sai-luat-luat-dung-va-ma-e`):**
  - Tách hai cột rõ ràng trong bảng §12: `số lần ở #1695 (khác approve)` (giữ nguyên số sử `2`/`3`) và `số kế thừa vào #1806 theo ADR-0069 Q3` (= `2` cho cả năm lớp có ≥2 lần ở #1695).
  - Cột `lần kế tiếp trong packet này` cho cả năm lớp kế thừa Q3 ghi thống nhất: *"lần 1 ở #1806 = lần 3 ⇒ ghi sổ `xet_lai_cach_lam` (Q4/Q6); lần 2 = lần 4 ⇒ ghi sổ `xet_lai_cach_lam` mới; lần 3 = lần 5 ⇒ dừng cứng, tách (Q3)"*.
  - Gom cả ba lớp có `1` lần ở #1695 (`ro-ri-fd-ghim-ket-qua-khi-ngoai-le`, `k4-k5-va-mien-cong-che-nhau`, `sai-luat-luat-dung-va-ma-e`) chung vào một ghi chú tham chiếu L4 (nêu rõ không thuộc diện kế thừa `2` của `ADR-0069` Q3 vì `<2` lần ở #1695).

---

### `S07` · P2 · `sai-so-lieu-tham-chieu-va-phan-loai-nen`
- **Chỗ trong đặc tả:** §3 mục 3 (`SPEC.md:38–47`, được Mục tiêu 2 ở `SPEC.md:77` dẫn làm nội dung viết vào `docs/GOI_AGENT_DA_NEN.md`).
- **Cơ chế (đối chiếu từng vế §3.3 với mã thật trên `deda408`):**
  1. **Khai quá mạnh về `_cho_cay_chet_truoc_bam` (`SPEC.md:45`):** §3.3 viết *"tệp chỉ được đọc sau `_cho_cay_chet_truoc_bam` (cả cây tiến trình đã chết)"*. Trong mã `cay-kho/.claude/dev/launcher.py:619–646`, `3141–3145`, `3214–3219`, `_cho_cay_chet_truoc_bam` đợi có hạn (`_HAN_CHO_CAY_TRUOC_BAM_LOG`) và trả `False` (`log_bam_cay_da_chet = False`) khi hết hạn, bị `KeyboardInterrupt`, hoặc nền không dò được — và **`_doc_ket_qua` vẫn chạy sau đó dù `log_bam_cay_da_chet` là `False`** (cùng mốc với vòng băm `stdout.log`/`stderr.log`). Chép câu "(cả cây tiến trình đã chết)" vào `docs/GOI_AGENT_DA_NEN.md` sẽ biến một nỗ lực đợi có hạn thành bảo đảm tuyệt đối mà mã không giữ.
  2. **Thiếu điều kiện hiện diện của 4 khoá và nói lệch thời điểm gán (`SPEC.md:41–43`):** §3.3 viết bốn khoá `ket_qua_*` *"điền lúc thay chỗ giữ (`launcher.py:2882`)"* và lặp *"gán lúc thay chỗ giữ"* ở dòng 43, trong khi:
     - Thiếu hẳn vế đối xứng quan trọng nhất của hợp đồng: **khi lệnh KHÔNG chứa `{KET_QUA_FILE}` (`co_kq == False`) thì `run.json` không có bất kỳ khoá `ket_qua_*` nào** (`launcher.py:2880–2882`, khoá bằng `r1695_ket_thuc_som` + `r1695_luon_ghi_khoa`).
     - Về thời điểm: dòng `2882` điền 4 khoá ngay lúc tạo `ban_ghi` sau `_cap_id` (TRƯỚC kiểm tra/bản chụp prompt ở `2905–2937` và TRƯỚC dòng thay `{KET_QUA_FILE}` trong `lenh_con` ở `2939`). Chính nhờ vậy lỗi prompt (`MA_PROMPT` / thiếu `--prompt-file`) vẫn ghi 4 khoá với `ket_qua_trang_thai: "khong_chay"`, còn lỗi chốt/probe trước `_cap_id` thì không có 4 khoá. (Ngoài ra `{KET_QUA_FILE}` được thay ở mọi lần xuất hiện, kể cả lồng trong đối số như `--out={KET_QUA_FILE}`, giống `{PROMPT_FILE}`.)
  3. **Thiếu vế kết hợp và điều kiện kiểm của `kiem-merge --offline-ket-qua` (`SPEC.md:47`):** §3.3 chỉ viết *"`kiem-merge` nhận `--offline-run-json` đi cặp với `--offline-stdout`, hoặc với `--offline-ket-qua`"*. Trong `cay-kho/.claude/dev/packet_loop.py:3928–3965`, `kiem-merge` nhận `--offline-stdout`, hoặc `--offline-ket-qua`, hoặc **cả hai cùng lúc** (khi đưa cả hai thì cả hai vế phải cùng đạt `and`); với `--offline-ket-qua`, cổng đòi `run.json` có `ket_qua_trang_thai == "co"` và `ket_qua_sha256` khớp SHA-256 tệp, tệp hợp chuẩn `verdict_lop.v1` với `packet_id` khớp lease, `doi_tuong == head` (`loai == "ma"`), `ket_luan == "approve"`, và mọi finding `P3` trong tệp tự đổ vào K5.
- **Bằng chứng tự đo:** Đọc trực tiếp `cay-kho/.claude/dev/launcher.py:619–646`, `1237–1291`, `2880–2940`, `3140–3220` và `cay-kho/.claude/dev/packet_loop.py:3926–3968`, `7965–7968`.
- **Đề xuất sửa (theo lớp `sai-so-lieu-tham-chieu-va-phan-loai-nen`):**
  - Cập nhật §3.3 để Mục tiêu 2 chép đúng hợp đồng thật của mã:
    - ghi rõ thay ở mọi lần xuất hiện trong mọi đối số; không có `{KET_QUA_FILE}` thì `run.json` không có bốn khoá `ket_qua_*`;
    - sửa "điền lúc thay chỗ giữ (`launcher.py:2882`)" thành "điền ngay lúc lập `ban_ghi` sau `_cap_id` (`launcher.py:2882`, trước kiểm tra prompt và thay chỗ giữ ở `2939`; lỗi probe/chốt trước `_cap_id` không có bốn khoá)";
    - sửa "(cả cây tiến trình đã chết)" thành "(đợi cây tiến trình kết thúc có hạn, cùng mốc băm log; kết quả đợi ghi ở `log_bam_cay_da_chet`, tệp vẫn đọc sau khi hết hạn đợi)";
    - bổ sung ở ý `kiem-merge`: nhận `--offline-stdout`, `--offline-ket-qua` hoặc cả hai (`and`), kiểm `ket_qua_trang_thai == "co"`, `ket_qua_sha256`, `verdict_lop.v1` (`packet_id`, `doi_tuong == head`, `ket_luan == "approve"`), và đổ P3 vào K5.

---

### `S08` · P3 · `sai-so-lieu-tham-chieu-va-phan-loai-nen`
- **Chỗ trong đặc tả:** §3 mục 2 (`SPEC.md:37`), §4 (`SPEC.md:51`), §7 mục 3 (`SPEC.md:79`), §8 G1 và khối chạy thử nền (`SPEC.md:95, 102–106`).
- **Cơ chế (các sai lệch trích dẫn dòng, lý do phân loại và nhật ký đo nền trên `deda408`):**
  1. **Lệch 1 dòng khi trích dẫn `.claude/skills/cross-review/SKILL.md`:** `SPEC.md:37` và `SPEC.md:79` đều ghi `dòng 121–127`. Đo trên `deda408`: dòng `121` là dòng trống; đoạn *"Dạng này KHÔNG dùng được khi bọc bằng `launcher.py run`…"* nằm ở dòng **`122–127`**.
  2. **Giải thích sai cơ sở của `review_class: sensitive` ở §4 (`SPEC.md:51`):** §4 viết *"`sensitive`: chạm `.claude/dev/launcher_test.py` (`.claude/dev/**`)"*. Trong `cay-kho/ops/lease_publish.py:59–67, 394–395`, `_BANG_LOP` chỉ liệt kê chính xác `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py` (không có prefix `.claude/dev/`). Cả ba tệp của `write_set` đều ra `sensitive` nhờ **nhánh mặc định fail-closed** của `_tinh_lop_tu_write_set`, còn `.claude/dev/**` là quy tắc của Windows M3 và M9. Kết luận `sensitive` đúng, chỉ phần giải thích trong ngoặc trộn quy tắc M3 với classifier lease.
  3. **Khối chạy thử trên nền `deda408` lúc 05:40Z (`SPEC.md:102–106`) ghi thiếu vế đo được và G1 thiếu `doc-claims-check`:**
     - Dòng 105–106 không ghi số đếm của chuỗi thứ ba `docs/GOI_AGENT_DA_NEN.md` trong đoạn mốc của S1 (tự đo trên `deda408`: `0`), và chưa ghi kết quả chạy thử nền cho A1 (`--lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 1` ⇒ `rc=2`, 0 ca khớp), S2 (với `--path docs/GOI_AGENT_DA_NEN.md` ⇒ `rc=0`, `13 tệp`), và G1 trước khi đóng băng (theo `soan-spec` L6).
     - G1 (`SPEC.md:95`) bỏ qua `python scripts/tl.py doc-claims-check --strict --json`, dù `ci.yml:392–393` chạy bước này làm check bắt buộc và chính nó quét `docs/` (gồm `docs/GOI_AGENT_DA_NEN.md` trong `write_set`, chú ý quy tắc lớp L12 ở protocol §1.1 tránh đặt tên ca `r1806_…` trong backtick ở tài liệu).
- **Bằng chứng tự đo:**
  - `cay-kho/.claude/skills/cross-review/SKILL.md:120–128`: dòng `120` là `` ``` ``, dòng `121` rỗng, dòng `122` mở đoạn `**Dạng này KHÔNG dùng được…`, dòng `127` kết `bản chụp), chứ đừng dán cả prompt vào argv.`.
  - `ops/lease_publish.py:_tinh_lop_tu_write_set([p])` trên từng đường dẫn của `write_set`: cả ba đều trả `'sensitive'` qua fallback dòng `395` (không khớp mục nào trong `_BANG_LOP` dòng `59–67`).
  - `python3 -B cay-kho/scripts/tl.py doc-claims-check --strict --json` trên `cay-kho/` (`deda408`): `rc=0`, `"ok": true`, `"roots": ["CHANGELOG.md", "SKILL.md", "CLAUDE.md", "CONTEXT.md", "references", "docs"]`, `"files_scanned": 136`, `"flags": []`.
- **Đề xuất sửa (theo lớp `sai-so-lieu-tham-chieu-va-phan-loai-nen`):**
  - Sửa `121–127` → `122–127` ở §3.2 và §7.3.
  - Sửa lý do §4 thành đúng kết quả đo của `ops/lease_publish.py` (`_tinh_lop_tu_write_set` fail-closed ⇒ `sensitive`; chạm `.claude/dev/**` kéo `windows: required` theo M3 bước 2 và `full_mutant_audit` theo M9).
  - Thêm `python scripts/tl.py doc-claims-check --strict --json` (`ok=true, flags=[]`) vào G1 và bổ sung đủ số đo chạy thử trên nền `deda408` (A1, S1 đủ 3 chuỗi, S2 với `--path`, G1 nền) trước khi đóng băng.

---

## Đã kiểm và sạch

### 1. Bảng bằng chứng thực thi độc lập
- **Base SHA:** `deda408bd3a2056063ca2eacb62d7a9d11852971` · **Tree:** `b3a0343fb3f65fcf9459c148ef1145946faf55ae` · **SPEC sha256:** `f8c2380e7ab5ed6032d0e49d0d08a730a15a557efbb6b5ec19fc39d6fb932b9a`.
- **Provider / Surface / Transport:** `google_antigravity` (`model_family: gemini`) · `antigravity` · `machine/local` (`Linux 6.18.44-fc-v3140 x86_64`, `uid=0`, `Python 3.13.18`, `ruff 0.16.9`).

| Phép đo | Lệnh (tóm tắt) | Mã thoát | Kết quả (`passed` / `failed` / `skipped` / `not_run`) |
|---|---|---:|---|
| Preflight băm đặc tả, HEAD/tree, sạch kho | `sha256sum SPEC.md`; `git -C cay-kho rev-parse HEAD HEAD^{tree}`; `git -C cay-kho status --porcelain --ignored` | 0 | **passed:** SPEC `f8c2380e…` khớp, HEAD `deda408b…`, tree `b3a0343f…`, kho sạch trước và sau đo · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Hiệu lực dòng khai `ADR-0055`, `ADR-0053`, `ADR-0069`, `windows: required` | `git rev-parse --is-shallow-repository`, `git cat-file -e <L>:<adr>`, `<L>^1:<adr>`, `git rev-list --first-parent origin/master` & `HEAD` | 0 *(parent `128` đúng luật)* | **passed:** `is-shallow=false`; `ADR-0055@d2e3052d…` và `ADR-0053@8ab10079…` đạt 3/3 phép đo hiệu lực (có trên cả `origin/master` lẫn `HEAD`); `tran_dung_som: ADR-0069` và `windows: required` đúng định dạng · `failed: 0`, `skipped: 0`, `not_run: 0` |
| Kiểm dòng trích dẫn & `git grep` §3 trên `deda408` | `git -C cay-kho grep -nE 'KET_QUA_FILE\|offline-ket-qua' -- docs/ .claude/skills/`; đọc dòng `launcher.py`, `GOI_AGENT_DA_NEN.md`, `cross-review/SKILL.md` | 1 *(0 dòng khớp)* / 0 | **passed:** `0` dòng `KET_QUA_FILE`/`offline-ket-qua` trong `docs/` và `.claude/skills/`; khớp `launcher.py:1239–1245`, `1257–1287`, `2882`, `3214–3219` và `GOI_AGENT_DA_NEN.md:588` · **failed (tạo finding `S08`):** `cross-review/SKILL.md` là `122–127`, không phải `121–127` · `skipped: 0`, `not_run: 0` |
| Phản chứng Mục tiêu 1 & A1–A4 trên bản sao trong `out/` | Chạy Python thử `r1806` (3 mode + `r1806_improved`) trên 8 bản `launcher.py` (gốc + 7 đột biến), 5 ca `r1695_*` trên 2 đột biến nền và 2 đột biến `except`, và mô phỏng Windows (`LA_WINDOWS=True`, `_CO_DIR_FD=False`) | 0 | **passed:** phản chứng nền A2 khớp (`10/10 qua` trên `r1695_*`); `r1806_improved` qua nền và giết `7/7` đột biến bằng `TinHieuChotCa` · **failed (chứng minh `S01`, `S02`):** `@ca` không có thẻ `posix`; `bare_attr_first` ra `loi (AttributeError)` 4/4 đột biến; `no_ref_int_only` xanh giả `8/8` dù `gc.disable()`; `m_except_base_only` và `m_except_ki_only` sống `0/6` trước ca chỉ kiểm `KeyboardInterrupt` + 5 ca `r1695_*` · `skipped: 0`, `not_run: 0` |
| Kiểm `doctrine-scan` & `doc-claims-check` trên nền và bản sao đột biến | `packet_loop.py doctrine-scan --root … [--path …]`; `scripts/tl.py doc-claims-check --strict --json` | 0 *(đột biến `6`)* | **passed:** nền `doctrine-scan --root cay-kho` ⇒ `0` (`12 tệp`); kèm `--path docs/GOI_AGENT_DA_NEN.md` ⇒ `0` (`13 tệp`); `doc-claims-check --strict --json` ⇒ `0` (`ok=true`, `136 tệp`, `0 flags`); đột biến 34 từ protocol vào `SKILL.md` và vào `GOI_AGENT_DA_NEN.md` (có `--path`) ⇒ `rc=6` · **failed (chứng minh `S03`):** 34 từ protocol vào `GOI_AGENT_DA_NEN.md` không `--path` ⇒ `rc=0`; 8 từ protocol hoặc 15 từ ADR-0069 vào `SKILL.md` ⇒ `rc=0` · `skipped: 0`, `not_run: 0` |
| Kiểm D1, D2, S1 trên nền `deda408` và mẫu phản chứng | Script Python tách đoạn `cross-review/SKILL.md` và thử phản chứng D1/D2 | 0 | **passed:** S1 đoạn mốc khớp đúng 1 lần, đoạn liền sau có `0/0/0` cho cả 3 chuỗi · **failed (chứng minh `S04`):** văn bản đảo nghĩa đạt `D1=True, D2=True`; câu đúng sự thật bị D2 báo đỏ oan (`tự chọn đường dẫn`, `--ket-qua-file`) · `skipped: 0`, `not_run: 0` |
| Đối chiếu §12 với 8 tệp `verdict_lop_1695/` & tag lưu trữ | So byte `verdict_lop_1695/*.json` với `luu-tru/wp1695-r4-lease-hoso`, đếm theo `ADR-0069` Q4 mục 1 | 0 | **passed:** `0` byte lệch giữa 8 tệp và tag lưu trữ; số đếm thô của #1695 khớp (`3, 3, 3, 2, 2, 1, 1, 1`) · **failed (chứng minh `S06`):** sai luật kế thừa `=2` của Q3, thiếu sổ `xet_lai_cach_lam` ở lần 4 (Q4 mục 2), bất nhất ba lớp `1` lần · `skipped: 0`, `not_run: 0` |
| Classifier `review_class`, CLI `launcher_test.py`, Ruff nền `launcher_test.py` | `ops/lease_publish.py:_tinh_lop_tu_write_set`, kiểm `phan_tich_doi_so`, `ruff check --select F --no-cache` | 0 *(Ruff nền `1`, 5 lỗi F sẵn có)* | **passed:** cả 3 đường dẫn `write_set` ⇒ `sensitive`; `launcher_test.py` chỉ có `--dot-bien`/`--moi-truong`/`--lap-ca`/`--lan`/`--nhat-ky` (khớp chú thích A1); Ruff F nền trên `launcher_test.py` = `5` (khớp số `5→5` ở `VERDICT_MA_4_1695.md`) · `skipped: 0`, `not_run: 0` |
| Kiểm bản ghi `out/dac_ta-1.json` | `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-1.json` | 0 | **passed:** `kiem-verdict HỢP LỆ: K4-KET-QUA-TAI-LIEU-VA-M07 dac_ta-1 ket_luan=changes_requested` · `failed: 0`, `skipped: 0`, `not_run: 0` |

### 2. Các phần của đặc tả đã kiểm và sạch
- **Định danh & tiêu đề (`SPEC.md:1–17`):** `packet_id` khớp `^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$`, đủ ba dòng khai trần hợp lệ (`ADR-0055`, `ADR-0053`, `ADR-0069`) và `windows: required`; trạng thái `proposed` không tự cấp việc; mọi con số kèm thời điểm đo (L5).
- **`write_set` (§5) & chiếu mục tiêu (L2):** đúng 3 đường dẫn repo-relative, không ký tự đại diện, 3 mục tiêu §7 chiếu 1-1 vào 3 tệp trong `write_set`.
- **`ngoai_pham_vi` (§6, trừ vế `doctrine-scan` ở `S03`):** giữ `launcher.py`, `packet_loop.py`, `packet_loop_test.py` ngoài `write_set` nhất quán với mã nền đã kiểm sạch ở #1695 và với Q1.
- **Kích thước & ngân sách (§9):** ước lượng 3 tệp / ~80 dòng thêm nằm rất xa dưới trần `ADR-0053` (≤6 tệp / ≤450 dòng thêm); không `nang_tran`, không ngân sách mềm (đúng L7).
- **Phạm vi E4/E5 (§11):** kết luận *"Không chạm E4, E5"* đúng với bảng `ADR-0067` (chỉ sửa tệp test và 2 tệp tài liệu/skill, không sửa cổng authority, allowlist hay hành động ngoài kho).
- **Lệnh chọn ca A1:** xác nhận `launcher_test.py:20280–20312` quả thực không có cờ chọn một ca nào khác ngoài `--lap-ca <tên> --lan 1`.

---

## Không đo được
- **URL GitHub và trạng thái remote (`#1695` comment `7880879628`, `7881053866`, `7870424016`, `7870423789`; Issue `#1806`; kiểm `ai-dang-giu` trên mọi nhánh `origin/ops/*`):** phiên review không gọi dịch vụ mạng theo quy tắc, nên các URL Issue/comment ở §2, §6, §12 và xung đột lease live ở §13 là `not_measured`.
- **Thực thi thật trên Windows (`ADR-0060` M3):** môi trường review là Linux (`uid=0`), chưa có ứng viên mã; hành vi nhánh không `dir_fd` chỉ đo qua mô phỏng (`LA_WINDOWS=True`, `_CO_DIR_FD=False`), chưa đo trên máy Windows thật.
- **Chạy trọn bộ `scripts/tl.py --selftest`, `launcher_test.py` và `launcher_test.py --dot-bien` trên `deda408`:** chưa cần chạy trọn trong lượt review đặc tả này (`not_run`); chỉ chạy mục tiêu cho 5 ca `r1695_*`, 7 đột biến `launcher.py`, `doctrine-scan` và `doc-claims-check`.

---

## Phụ lục: bản ghi `verdict_lop.v1` (`ADR-0069` Q5)

Khớp nguyên văn tệp `out/dac_ta-1.json` (đã qua `python3 -B cay-kho/.claude/dev/packet_loop.py kiem-verdict out/dac_ta-1.json`, `rc=0`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-KET-QUA-TAI-LIEU-VA-M07",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "f8c2380e7ab5ed6032d0e49d0d08a730a15a557efbb6b5ec19fc39d6fb932b9a",
  "luc": "2026-12-20T05:36:52Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S01",
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "muc": "P1"
    },
    {
      "id": "S02",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P1"
    },
    {
      "id": "S03",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P1"
    },
    {
      "id": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P2"
    },
    {
      "id": "S05",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "muc": "P1"
    },
    {
      "id": "S06",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "muc": "P2"
    },
    {
      "id": "S07",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "muc": "P2"
    },
    {
      "id": "S08",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tuong-thich-windows-ca-va-dot-bien-launcher",
      "finding_ids": [
        "S01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "finding_ids": [
        "S02",
        "S03",
        "S04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "finding_ids": [
        "S05",
        "S06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "finding_ids": [
        "S07",
        "S08"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```
