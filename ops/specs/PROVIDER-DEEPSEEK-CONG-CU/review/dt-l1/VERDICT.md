VERDICT: changes_requested

- Băm đặc tả như được giao (không tự tính lại vì phiên chỉ đọc, không chạy lệnh): `2c66a92c7eb75ad4078ceb83fa416d9eca0d926102a2758a257a03a38dc833d0` (`ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md`, commit `25f962c6796cbfd8a825de225fbf5b479105eabf`).
- Vai reviewer: độc lập, họ Google (`google_antigravity` / `gemini`), CHỈ ĐỌC.

## Bảng lớp

| class_slug | bất biến | số chỗ đã quét | finding | trạng thái | mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `lease-rc9-khong-bao-dam-hieu-luc` | §2.1 chỉ nhận lease còn hiệu lực, chưa bị thay thế, chưa bị thu hồi, khớp bản chiếu đã đăng trên đúng kho chuẩn `ducthangho/tra-luat` (Issue, không phải PR) và không ép kiểu lỏng các trường đường dẫn/định danh | 7 | C01 | mở | P1 |
| `toan-ven-ho-so-va-ro-ri-ngoai-git` | Mọi nội dung gửi tới `api.deepseek.com` hoặc ghi vào hồ sơ đẩy lên kho công khai phải là blob git đã xác minh băm/origin hoặc `--log` mới đã quét bí mật; thân lỗi và tệp cục bộ chưa kiểm không lọt ra ngoài hay vào kho | 7 | C02 | mở | P1 |
| `dem-luot-va-an-toan-api-call` | Yêu cầu chỉ được miễn tính lượt khi chắc chắn chưa tới/chưa được API xử lý; mọi lượt có thể đã gửi phải được tính, không mở đường gọi lượt 4+ và không kẹt/mất lượt oan khi chưa chạm mạng | 5 | C03 | mở | P1 |
| `ap-ban-va-khong-nguyen-van-va-eol` | Bản vá sai dạng, chứa CR hoặc NUL bị từ chối; áp và `kiem` tái lập đúng từng byte điều DeepSeek viết trên nền, không sửa ngầm EOL cuối tệp và không dính glob/CRLF của git | 5 | C04 | mở | P1 |
| `ca-khong-do-dau-ra-hop-dong` | Mọi ca ở §6 phải đỏ đúng vì assertion hợp đồng khi bật đột biến tương ứng, và phủ hết mọi vế hợp đồng của §2 | 12 | C05 | mở | P2 |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | §2.6, §7, §8, diff `ADR-0071` và `MANUAL_SUCCESSOR_HANDOFF_D0.md` phải nói đúng phần công cụ cưỡng chế được, phân loại E4/E5/audit khớp `ADR-0067` và đồng bộ các trường tài liệu | 6 | C06 | mở | P2 |
| `khong-doc-khoa-api` | Công cụ không đọc khoá API từ môi trường, luôn gửi header giả cố định | 2 | — | sạch | — |
| `chot-ho-canon` | `goi` dừng khi `HO_CANON` trên `origin/master` chưa có họ `deepseek`, không khớp nhầm chú thích | 3 | — | sạch | — |
| `ci-dang-ky-va-khai-tran` | Dòng đăng ký `MOI` trong `ci_dang_ky_test.py` khớp `bang_chung_xanh` với đếm > 0; đầu tệp và khối `nang_tran` đúng `ADR-0055`, `ADR-0053`, `ADR-0069` | 5 | — | sạch | — |
| `khop-ranh-gioi-dong-va-chong-lan` | `TIM` khớp trọn dòng, đếm đủ cả lần khớp chồng lấn, đòi đúng 1 chỗ | 2 | — | sạch | — |
| `pham-vi-write-set-va-chuyen-hoa-l2` | Mục tiêu 1–5 chiếu 1–1 vào `write_set`; `review_class: sensitive`, `windows: required` đúng `ADR-0060` M3 bước 2; `nang_tran` dùng cho cỡ tệp (ngoài bốn trục của `ADR-0069` Q2) | 4 | — | sạch | — |

## Findings

### C01 — P1 — `lease-rc9-khong-bao-dam-hieu-luc`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:41-46` (§2.1 mục 2–5).
- **Cơ chế hỏng cụ thể:** §2.1 mục 2 suy luận rằng chỉ cần `kiem_github` của `ops/lease_publish.py` trả mã 9 (`RC_DA_DANG`) là đủ thay toàn bộ kiểm tra hiệu lực lease (không chép luật cổng lease). Kiểm mã nền cho thấy suy luận này **chỉ đúng hẹp cho ca hết hạn** (nhánh `RC_DA_DANG` gọi `kiem(lease, tep, goc, bo_qua_han=True)` nên `doc_lease` tự kiểm `con_han` cho `goi`/`ap` là hợp lý), và **sai** cho các ca còn lại:
  1. **Lease bị thay thế (`da_bi_thay_the`):** Cả `kiem()` lẫn `kiem_github()` đều không từ chối lease mang `da_bi_thay_the`; `_kiem_bia_mo` chỉ kiểm chiều `thay_the_cho` trên lease mới. Kể cả khi lease đã mang `da_bi_thay_the` (hoặc nhánh khác trên `origin` mang bản đã thay), `kiem_github` vẫn trả mã 9.
  2. **Lease đã thu hồi (`ops/thu-hoi/`):** `kiem_github()` không quét `ops/thu-hoi/` (khác `ai-dang-giu`). Dù hiện `SO_THU_HOI_KICH_HOAT = False`, khi có bản ghi thu hồi trên repo thì `kiem_github` vẫn trả mã 9.
  3. **Lease bị sửa sau khi đăng / `packet_issue` là PR:** Chính docstring `kiem_github` nói rõ nhánh mã 9 không so tệp với bản chiếu trong comment bot (nới `write_set`, đổi `spec_hash`, `start_from_sha`, `lease_expires_at_utc` vẫn trả mã 9 nếu còn qua `kiem()`), và bỏ qua `_kiem_loai_so_hieu` nên `packet_issue` trỏ PR vẫn trả mã 9.
  4. **Không ghim kho chuẩn và ép kiểu lỏng:** `doc_lease` dùng `os.environ.setdefault("GITHUB_REPOSITORY", KHO)` nên biến môi trường có sẵn lái được `kiem_github` sang kho khác; không kiểm URL `origin` khớp `KHO_CANONICAL`; ép `str(x)` lên phần tử `write_set` mà không kiểm `list[str]` (chuỗi `"abc"` tách thành `["a", "b", "c"]` nếu `effective_review_class: sensitive`) và không xét `effective_write_set`; ép `str()` lên `packet_id`/`lease_id` (lệch `_lease_id_hop_le`) và không qua `_duong_sach` cho `spec_path`; chỉ kiểm `lease_expires_at_utc`, không xét `lease_until` nếu lease khai hạn ngắn hơn.
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:43-46`
  - `ops/lease_publish.py:938-960` (`_kiem_bia_mo` chỉ kiểm `thay_the_cho`)
  - `ops/lease_publish.py:1165-1240` (`kiem`: không kiểm `da_bi_thay_the`, không quét `ops/thu-hoi/`, dòng 1236 `bo_qua_han`)
  - `ops/lease_publish.py:1353-1415` (`kiem_github`: dòng 1372-1380 tự khai không so bản chiếu và bỏ `_kiem_loai_so_hieu`; dòng 1407 gọi `kiem(..., bo_qua_han=True)`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:172` (`os.environ.setdefault("GITHUB_REPOSITORY", KHO)`), `:183-186` (ép `str()` cho `write_set`/`packet_id`/`lease_id`), `:190` (`spec_path` không qua `_duong_sach`).
- **Đề xuất vá cả lớp (một chỗ):** Sửa §2.1 mục 2–5 và gom toàn bộ kiểm hiệu lực lease vào `doc_lease` sau khi `kiem_github` trả mã 9: (i) ghim cứng `GITHUB_REPOSITORY = KHO` và kiểm URL `origin` khớp `KHO_CANONICAL`; (ii) đối chiếu bản YAML lease tại `oid` khớp nội dung comment bot trên đúng Issue (không phải PR); (iii) quét mọi ref `refs/remotes/origin/*` để từ chối lease mang `da_bi_thay_the` (trên bản hiện tại hoặc bản khác) hoặc có bản ghi `ops/thu-hoi/`; (iv) kiểm chặt `list[str]` cho `write_set` (kèm `effective_write_set` nếu có), `str` qua `_duong_sach` cho `spec_path`, không ép `str()` lên `packet_id`/`lease_id` (và cấm dấu chấm cuối/tên dành riêng Windows), xét cả `lease_until` nếu có.
- **Ca kèm đột biến khoá cả lớp:** Mở rộng `lease_sai` thêm các đầu vào: lease có `da_bi_thay_the`, lease có tệp trong `ops/thu-hoi/`, lease sửa `write_set` hoặc `spec_hash` sau khi đăng (lệch comment bot), `GITHUB_REPOSITORY` đặt thành kho giả, `packet_issue` là PR, `write_set` là chuỗi, `lease_id` sai kiểu/dạng; kèm đột biến bỏ kiểm từng vế bổ sung ở `doc_lease` đều phải làm đỏ `lease_sai`.

### C02 — P1 — `toan-ven-ho-so-va-ro-ri-ngoai-git`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:49-53` (§2.2), `:60` (§2.3 mục 5), `:69` (§2.4 mục 5), `:174-182` (§10).
- **Cơ chế hỏng cụ thể:**
  1. **Đọc thẳng tệp cục bộ `goi-N/log-*.txt` và `goi-N/tra_loi.txt` chưa xác minh với origin hay băm:** `doc_so` chỉ đối chiếu `bien_nhan.json`, bỏ qua toàn bộ `log-*.txt` và `tra_loi.txt`. Khi phát lại hội thoại ở lượt 2/3, `lenh_goi` đọc trực tiếp từ đĩa `--ho-so`, dùng `glob("log-*.txt")` (gom cả tệp mới thả vào hay symlink), không so `log_sha256`/`tra_loi_sha256`, không đối chiếu blob trên `origin` và không chạy lại `_quet_log`. Sửa/thêm tệp cục bộ trong `goi-N/` đưa thẳng nội dung chưa công khai/bí mật tới `api.deepseek.com`, phá §2.2 mục 3, §2.2 mục 4 và §2.3 mục 5. Tương tự, `lenh_kiem` không đòi `goi-N/bien_nhan.json` phải có mặt trên `origin` (chỉ chặn nếu origin có bản khác), nên cặp `bien_nhan.json` + `tra_loi.txt` dựng cục bộ chưa đẩy vẫn làm `kiem` đạt sau land.
  2. **Thân lỗi API/proxy (`e.read(300)`, `str(e.reason)[:300]`) đi thẳng vào `bien_nhan.json` và stderr mà không quét/che:** Khi lỗi HTTP (vd 401/403 từ API phản hồi một phần khoá thật do proxy thay vào) hoặc `URLError` (có thể mang credential proxy), `goi_api` ghi nguyên 300 byte vào `bien_nhan.json` rồi người dùng đẩy lên kho công khai. §10 không khai khoảng trống này.
  3. **Khoảng trống phạm vi quét §2.2 mục 4 và đặc tả trên nhánh lease:** `_quet_log` áp `TRAN_LOG = 400_000` cho *từng tệp* chứ không nêu rõ tổng hay từng tệp (trái L1 của `soan-spec`); chỉ so biến môi trường có `len(v) >= 12` và regex `PAT$` (bỏ sót bí mật < 12 ký tự và tên kiểu `GITHUB_PAT_BACKUP`); đặc tả đọc từ nhánh lease (chưa nằm trên `origin/master`) không qua `pkg_secret_scan.py`/quét env; `pkg_secret_scan.py` chỉ có 6 mẫu (không bắt `sk-...`, `ghp_...`, `github_pat_...` — phần này §10 có nhắc nhưng chưa nhắc ngưỡng 12 ký tự, `PAT$`, hay `bn["loi"]`).
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:51-52`, `:60`, `:181`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:211-220` (`doc_so` chỉ kiểm `bien_nhan.json`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:229-243` (`_quet_log`: `len(b) > TRAN_LOG` từng tệp, `len(v) >= 12`), `:106` (`TEN_BI_MAT` có `PAT$`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:308-313` (`e.read(300)` và `str(e.reason)[:300]` ghi vào `bn["loi"]`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:393-395` (`glob("log-*.txt")` và `tra_loi.txt` đọc từ đĩa, không quét/không băm)
  - `scripts/pkg_secret_scan.py:18-26` (6 mẫu Google/JWT/PEM).
- **Đề xuất vá cả lớp (một chỗ):** Tại `doc_so` (dùng chung cho `goi`, `ap`, `kiem`), đối chiếu trọn gói từng thư mục `goi-N/` với object git trên `origin` (băm `bien_nhan.json`, `tra_loi.txt`, từng `log-*.txt` theo đúng `log_sha256`, từ chối tệp lạ và symlink); khi `goi` lượt 2/3 hoặc `kiem` chạy thì đọc `log-*.txt`/`tra_loi.txt` từ chính blob git trên `origin` (hoặc sau khi đã xác minh khớp từng byte); trong `goi_api`, chỉ ghi mã HTTP + tên lớp lỗi hoặc quét/che `bn["loi"]` qua bộ quét bí mật và `TEN_BI_MAT` trước khi ghi/in; chốt rõ trong §2.2 mục 4 đơn vị `400.000 byte`, ngưỡng quét env và quét cả đặc tả (hoặc khai thẳng các giới hạn còn lại vào §10).
- **Ca kèm đột biến khoá cả lớp:** Ca âm sửa `goi-1/log-1.txt`, thả `goi-2/log-99.txt` chứa chuỗi bí mật, sửa `goi-1/tra_loi.txt` trước lượt kế tiếp, HTTP 401 giả trả body chứa giá trị `CA_THU_TOKEN`, và `kiem` với `goi-1` chưa từng đẩy lên `origin`; kèm đột biến bỏ kiểm blob `log-*.txt`/`tra_loi.txt` và đột biến bỏ che `bn["loi"]`.

### C03 — P1 — `dem-luot-va-an-toan-api-call`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:55-62` (§2.3), `:174-182` (§10).
- **Cơ chế hỏng cụ thể:**
  1. **`URLError` (và HTTP 5xx/504) cho phép gọi lượt 4+ sau khi yêu cầu đã gửi trọn tới API:** `goi_api` chú thích sai rằng `urllib` chỉ bọc lỗi nối và lỗi gửi. Thực tế trong `urllib.request.AbstractHTTPHandler.do_open`, `h.getresponse()` nằm trong khối bắt `OSError` và bọc thành `URLError`; vì vậy `TimeoutError`, `ConnectionResetError`/`RemoteDisconnected` xảy ra **sau khi toàn bộ yêu cầu đã rời máy và đang được DeepSeek xử lý** (chỉ chưa trả status line) đều bị xếp `api_tu_choi` ⇒ không tính lượt, trái §2.3 mục 3 và `ADR-0071` điều c (*"chưa gửi xong vì lỗi nối mạng"*). Ngoài ra HTTP 502/504 từ proxy cũng qua nhánh `HTTPError` → `api_tu_choi` dù yêu cầu có thể đã đi tới máy chủ API. Cả hai không được khai ở §10.
  2. **`doc_so` chỉ dò `origin` trong khoảng `1..len(ra)+1`:** Khi `--ho-so` cục bộ rỗng (`len(ra) == 0`), `doc_so` chỉ hỏi `goi-1/bien_nhan.json`. Nếu `origin` chỉ có `goi-2`/`goi-3` (vd `goi-1` là `api_tu_choi` nên không đẩy, vì §2.3 mục 5 chỉ đòi đẩy *"mọi lượt tính"*), máy khác chạy `goi` không thấy `goi-2` và mở lại đủ 3 lượt mới! Ngoài ra nếu hai nhánh `origin` giữ hai `bien_nhan.json` khác nhau cho cùng `goi-n` (một khớp cục bộ, một lệch), điều kiện `if not bn["_da_day"] and ...` im lặng bỏ qua nhánh lệch. Không khai ở §10.
  3. **Kẹt lease và mất lượt oan trước khi chạm mạng + lỗ phân tích tên/JSON:** `lenh_goi` gọi `d.mkdir(parents=True)` rồi ghi `log-*.txt` trước `ghi()`. Lỗi/chết tiến trình giữa hai bước để lại `goi-N/` thiếu `bien_nhan.json` → `doc_so` coi là `"hong"`, tính mất 1 lượt và đặt `tai_cho = ""` nên vĩnh viễn không đạt `_da_day` (kẹt cả lượt sau). Thêm nữa `p.name[4:].isdecimal()` nhận chữ số Unicode (vd `goi-١`), và `bien_nhan.json` hợp lệ thiếu khoá `"trang_thai"` ném `KeyError` không được bắt.
  4. **Lệch nghĩa `luot` và CRLF trên Windows:** `bn["luot"]` là số lượt *tính* (1..3), còn thông báo `lenh_goi` và `deepseek_kiem.v1["luot"]` lại in số thư mục `n` (`goi-N`); trên Windows với `core.autocrlf=true`, `git hash-object --no-filters` băm CRLF lệch blob LF trên `origin`.
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:57-61`, `:178-179`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:203-219` (`isdecimal`, `hong`, `range(1, len(ra) + 2)`, `bn["trang_thai"]`, `not bn["_da_day"]`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:308-311` (`HTTPError` và `URLError` → `api_tu_choi`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:394` (`bn["trang_thai"]`), `:407-410` (`mkdir` → ghi log → `ghi()`), `:415` và `:448` (`n` thay vì `bn["luot"]`).
- **Đề xuất vá cả lớp (một chỗ):** (i) Tách rõ pha gửi HTTP (chỉ lỗi trước khi hoàn tất gửi byte đầu/body như DNS hoặc connection refused mới là `api_tu_choi`; timeout/reset sau khi gửi — và cân nhắc 502/504 — phải fail-closed tính lượt, hoặc sửa rõ §2.3 mục 3 + `ADR-0071` điều c + §10 nếu chấp nhận miễn 5xx); (ii) trong `doc_so`, liệt kê trọn cây `_thu_muc(l)` bằng `git ls-tree -z --name-only <ref>` trên mọi ref `refs/remotes/origin/*`, báo lỗi nếu cùng `goi-n` có hai OID khác nhau giữa các nhánh `origin`, lọc `re.fullmatch(r"goi-[1-9][0-9]*", p.name)`, dùng `.get("trang_thai")`, chuẩn hoá LF/tách rõ `goi_so` và `luot`; (iii) tạo thư mục tạm đủ `log-*.txt` và `bien_nhan.json` (`dang_goi`) rồi đổi tên nguyên tử sang `goi-N/` để lỗi đĩa trước mạng không sinh `hong` kẹt lease.
- **Ca kèm đột biến khoá cả lớp:** Ca máy chủ giả nhận trọn POST rồi `sleep`/ngắt socket trước status line (phải tính lượt, không được `api_tu_choi`); ca `origin` chỉ có `goi-2` khi `--ho-so` rỗng (phải trả mã 4); ca hai nhánh `origin` lệch `goi-1/bien_nhan.json` (phải trả mã 4); ca `bien_nhan.json` thiếu `"trang_thai"` không sập `KeyError`; ca lỗi khi ghi `log-*.txt` không để lại `goi-N/` kẹt; kèm đột biến khôi phục `except URLError -> api_tu_choi` và đột biến dùng lại `range(1, len(ra) + 2)`.

### C04 — P1 — `ap-ban-va-khong-nguyen-van-va-eol`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:64-70` (§2.4), `:73` (§2.5).
- **Cơ chế hỏng cụ thể:**
  1. **Không từ chối CR (`\r`) và NUL (`\x00`) trong bản vá DeepSeek trả về:** `tinh_dich` chỉ gọi `_van(cu[1], tep)` cho tệp nền, không kiểm `thay`/`chu`. `THAY` chứa `\r` ghi thẳng CRLF (trái §2.4 mục 3 và `INV-05`); `THAY` chứa `\x00` tạo tệp nhị phân (trái §4) và làm `lenh_kiem` sập `ValueError` tại `int(x.split("\t")[0])` do `git diff --numstat` trả `-\t-\t`.
  2. **Sửa ngầm newline cuối tệp với tệp nền không kết thúc `\n` (kể cả tệp rỗng `b""`):** Cờ `thieu = not cu[1].endswith(b"\n")` luôn cắt 1 byte `\n` cuối kết quả thay thế. Nếu `THAY` cố ý thêm dòng trống cuối, xoá dòng cuối (mất `\n` của dòng áp chót) hoặc ghi vào tệp nền rỗng `b""`, byte ghi ra khác điều DeepSeek viết — mà `lenh_kiem` dùng lại chính `tinh_dich` nên vẫn báo `khop: true`.
  3. **`tach_ban_va` nuốt lặng `TEP` treo và nới dòng dấu bằng `.strip()`:** Hai dòng `TEP a.txt` rồi `TEP b.txt`, hoặc dòng `TEP b.txt` cuối phản hồi không có `TIM/THAY/HET`, đều bị bỏ qua không lỗi; `dong[len(dau):].strip()` chấp nhận thiếu dấu cách sau `{dau}` và âm thầm cắt `\r` cuối dòng dấu.
  4. **`lenh_ap` thiếu `:(literal)` và `_git` không cô lập `core.autocrlf`/replace ref + lệch mã thoát:** `_duong_sach` không chặn glob/magic (`[`, `*`, `?`, `:`), còn `checkout-index -q -f -- p` không bọc `:(literal){p}`; `_git` thiếu `-c core.autocrlf=false --no-replace-objects` (dễ làm lệch băm prompt trong `doc_lease` và tạo CRLF khi `ap` trên Windows). Thêm nữa, `_blob` ném `RC_VA=12` khi gặp symlink ở `spec_path`/`--tep`/`kiem` (thay vì `7`/`13`), và `_luot_cuoi` để `FileNotFoundError`/`UnicodeDecodeError` của `tra_loi.txt` rơi ra `RC_LEASE=4`/traceback thay vì `RC_LUOT=11`.
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:65-70`, `:73`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:123-127` (`_git`), `:148-150` (`_duong_sach`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:324-337` (`tach_ban_va`: `strip()`, bỏ rơi `TEP` treo)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:352-357` (`_van(cu[1], tep)`, `thieu`, `van[:-1]`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:364-372` (`_luot_cuoi`), `:435` (`checkout-index` không `:(literal)`), `:447` (`int(x.split("\t")[0])`).
- **Đề xuất vá cả lớp (một chỗ):** Đặt chốt chung ở biên `tach_ban_va`/`tinh_dich`: từ chối `\r` và `\x00` trên mọi chuỗi bản vá, từ chối `TEP` chưa đi kèm `TIM/THAY/HET` (cả khi gặp `TEP` kế tiếp lẫn tại EOF), đòi đúng dấu cách sau `{dau}`; xử lý dứt điểm tệp không kết thúc `\n` (không cắt bừa `\n` cuối của `THAY`, hoặc từ chối tường minh tệp nền thiếu `\n`/rỗng nếu cú pháp cụm chưa biểu diễn được dòng cuối không `\n`); bọc `:(literal){p}` và truyền `-c core.autocrlf=false --no-replace-objects` trong `_git`; bắt `OSError`/`UnicodeDecodeError` ở `_luot_cuoi` về `RC_LUOT` và phân loại mã thoát của `_blob` theo ngữ cảnh.
- **Ca kèm đột biến khoá cả lớp:** Ca `THAY` chứa `\r`, `THAY` chứa `\x00`, hai dòng `TEP` liên tiếp / `TEP` treo cuối văn bản, sửa tệp nền không có `\n` cuối và tệp nền rỗng `b""` (so khớp từng byte), `lenh_ap` với tên tệp `[a]`, và `lenh_kiem` trên `tra_loi.txt` mất/không UTF-8; kèm đột biến bỏ kiểm `\r`/`\x00` trong `THAY`, bỏ chốt `TEP` treo và đột biến cắt `\n` cuối.

### C05 — P2 — `ca-khong-do-dau-ra-hop-dong` *(trùng slug §9)*
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:121-137` (§6).
- **Cơ chế hỏng cụ thể:**
  1. **`ghi_sau_mang` "chết" nhờ lỗi phụ trong luồng server, không phải assertion `dang_goi`:** Trong `ca_tinh_luot`, `c.may.khi_nhan` chạy trong `May.do_POST` (luồng phụ `HTTPServer`). Khi bật đột biến `ghi_sau_mang`, `c.bn(2)` ném `FileNotFoundError` trong luồng phụ, bị `HTTPServer` nuốt và ngắt kết nối; luồng chính nhận `URLError` ⇒ `rc=10` thay vì `rc=11`, nên `GIET` xảy ra chỉ do lệch mã thoát chứ **không** xác nhận `trang_thai == "dang_goi"` (bất kỳ ngoại lệ nào trong `khi_nhan` đều cho cùng kết quả giả).
  2. **Nhiều vế hợp đồng §2 không có ca hoặc đột biến:**
     - §2.1 mục 1 (`fetch` + `ls-remote` khi nhánh cục bộ cũ / nhánh không tồn tại): 0 ca.
     - §2.1 mục 3 (`ap` từ chối lease hết hạn; **`kiem` chấp nhận lease hết hạn** `con_han=False`): 0 ca — xoá `con_han=False` vẫn 47/47 xanh.
     - §2.1 mục 4 (rơi về `base_sha` khi vắng `start_from_sha`): 0 ca.
     - §2.1 mục 5 (`lease_id` sai dạng): 0 ca (`bo_dang_ten` chỉ gỡ `"packet_id"`).
     - §2.2 mục 1 (ADR trùng ≥ 2 tệp): 0 ca (`adr_thieu_duoc_qua` chỉ đổi `!= 1` thành `> 1`, chỉ thử 0 tệp).
     - §2.2 mục 4 (biên đúng `400_000` byte, nhiều `--log` cộng vượt 400.000): 0 ca.
     - §2.3 mục 1, 3, 6 (nội dung `log-*.txt`, `finish_reason` lạ ngoài `stop`/`length`, phát lại `tin[2]`/`tin[4]` assistant ở lượt 3 và phát lại sau `bi_cat`/`dut`): không khẳng định.
     - §2.4 mục 1 (`@@` mang 8 hex của lease khác; 0 đột biến cho `không có cụm nào` / `dòng dấu sai chỗ` / `chưa có tệp`).
     - §2.4 mục 5, 6 (`kiem` từ chối `--commit` sai dạng, kiểm trường `schema` của `deepseek_kiem.v1`, `kiem` từ chối `tra_loi.txt` lệch băm): 0 ca (lệch băm chỉ thử trên `ap`).
  3. **Mô tả bảng 6 rộng hơn assertion thật:** `goi_du` ghi "các trường biên nhận" nhưng chỉ kiểm 7 trường (bỏ qua `schema`, `lease_id`, `lease_oid`, `provider`, `model_family`, `execution_surface`, `transport`, `model_yeu_cau`, `yeu_cau_sha256`, `yeu_cau_byte`, `log_sha256`, `http`, `finish_reason`, `bat_dau`, `xong_luc`); `ban_va_sai` ghi "dòng dữ liệu mở đầu bằng `@@`" nhưng chỉ thử `@@ y\n`, không thử `@@` + 8 hex lease khác. (Chi tiết nhỏ: `ca_log_bi_mat` đặt `CA_THU_TOKEN` không bọc `try/finally`.)
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:125-136`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:544-548` (`May.do_POST` gọi `s.khi_nhan()`), `:634-636` (`ca_goi_du`), `:660` (`c.may.khi_nhan`), `:690-692` (`CA_THU_TOKEN`), `:750-764` (`ca_ap_kiem`), `:783` (`ghi_sau_mang`), `:802` (`bo_dang_ten`), `:806` (`adr_thieu_duoc_qua`).
- **Đề xuất vá cả lớp (một chỗ):** Không bao giờ gọi `c.chot` bên trong luồng HTTP handler; ghi kết quả quan sát được vào list/dict rồi khẳng định ở luồng chính sau khi `c.goi` xong. Bổ sung ma trận `vế §2 → ca → đột biến` trong §6 và viết thêm đúng các ca/đột biến còn khuyết nêu trên để không vế nào của §2 lọt lưới.
- **Ca kèm đột biến khoá cả lớp:** Trong `ca_tinh_luot`, `khi_nhan` chỉ ghi `seen.append(...)` (trả `None` nếu chưa có tệp) và luồng chính gọi `c.chot(seen == ["dang_goi"], ...)` sau `c.goi(11, ...)` — bật `ghi_sau_mang` phải đỏ đúng assertion `seen == ["dang_goi"]`; kèm đột biến xoá `con_han=False` (đỏ `ap_kiem`), bỏ `lease_id` ở `doc_lease` (đỏ `lease_sai`), đổi `!= 1` thành `> 1` với ca ADR trùng (đỏ `nguon_yeu_cau`), bỏ kiểm băm ở `kiem` (đỏ `ap_kiem`).

### C06 — P2 — `thieu-dong-bo-protocol-va-luat-quan-tri` *(trùng slug §9)*
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:75-79` (§2.6), `:92-99` (§3), `:149-161` (§7, §8).
- **Cơ chế hỏng cụ thể:**
  1. **`ADR-0071` điều k (và §2.6) nói quá điều công cụ làm được:** Diff `ADR-0071` điều k ghi công cụ đọc điều b (vế áp nguyên văn), điều c, điều d (trừ vế chạy mọi ca cũ), điều e (vế ghi dòng thêm thật), điều h; nhưng thực tế: (i) điều d **không** kiểm kho công khai (chính §10 thừa nhận), không quét đặc tả trên nhánh lease, không quét lại `goi-N/log-*.txt`/`tra_loi.txt` hay `bn["loi"]`, và bộ quét chỉ biết 6 mẫu; (ii) điều k bỏ sót điều kiện *"và không xoá/bỏ qua biên nhận trước khi đẩy"* (đã ghi ở §10); (iii) điều b/c/e còn vướng các lỗ nêu ở C02–C04 (`URLError`/5xx, `doc_so`, CR/`\x00`/EOF newline, in stdout thay vì tự ghi evidence).
  2. **Sửa điều c của ADR `Accepted` nhưng khai `E5: không chạm`, và gán sai căn cứ `human_audited` trong `ADR-0067`:**
     - Bản gốc `ADR-0071` điều c không có ngoại lệ miễn tính lượt nào; diff thêm ngoại lệ miễn tính cho lỗi HTTP và lỗi nối mạng là thay đổi quy tắc trần cứng của một ADR `Accepted`, không chỉ *"thêm câu giải thích cách đếm"*. Theo `ADR-0067` (*"E4 và E5 định nghĩa theo hậu quả … không rõ thì coi là thuộc"*), cần khai thẳng rủi ro E5/E3 hoặc tách câu hỏi rõ ràng thay vì chốt `E5: không chạm`.
     - §7 và §8 viết *"Hệ quả theo `ADR-0067`: … audit `human_audited`"* dưới mục E4. Theo `ADR-0067` QĐ 3, chủ kho `human_audited` là hệ quả của **E5**, còn **E4** đòi duyệt băm (QĐ 2), cấp lease (QĐ 5) và duyệt merge neo SHA (QĐ 4). (Hiện tại `K4` chưa chuyển sang `delegated_audited` theo bảng chuyển tiếp của `ADR-0067`, nên đòi `human_audited` là đúng thận trọng — nhưng phải ghi đúng căn cứ, không gán nhầm vào E4.)
     - Chi tiết nhỏ cùng lớp: §8 cho E4 chưa nêu cú pháp lệnh `goi` chính xác, cho E2 chưa ghi số dòng vượt (`337`), và §3/§8 chưa nhắc nghĩa vụ chép `nang_tran` vào lease theo `ADR-0053`.
  3. **Thiếu đồng bộ trong `MANUAL_SUCCESSOR_HANDOFF_D0.md`:** Diff thêm `deepseek` vào dòng 46 (`executor`), nhưng mẫu YAML ở dòng 17 vẫn ghi `model_family: claude | openai | gemini | null` (thiếu `deepseek`, lệch `docs/PROTOCOL_DA_PHIEN.md` §7).
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md:75-79`, `:92-99`, `:152-160`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:21-23` (điều c), `:40-44` (điều k), `:57-58` (`MANUAL_SUCCESSOR_HANDOFF_D0.md`)
  - `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md:4`, `:16-17`, `:33-37`
  - `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:33-34`, `:44-50`
  - `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md:33-37`
  - `docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md:17`, `:46`.
- **Đề xuất vá cả lớp (một chỗ):** Đồng bộ lại §2.6, §7, §8 và `ADR-0071` điều k thành bảng ánh xạ chính xác từng vế `cổng đọc / phần vẫn là kỷ luật` (ghi rõ mọi giới hạn của C01–C04 và điều kiện *"không xoá biên nhận trước đẩy"*); sửa §7/§8 gán đúng căn cứ `ADR-0067` (tách lý do `human_audited` do `K4` chưa chuyển tiếp hoặc xếp chạm E5 khi sửa điều c của `ADR-0071` `Accepted`), bổ sung cú pháp lệnh E4, số dòng vượt E2 (`337`) và nhắc chép `nang_tran` vào lease; cập nhật cả dòng 17 (`model_family`) của `MANUAL_SUCCESSOR_HANDOFF_D0.md`.
- **Ca kèm đột biến khoá cả lớp:** Nâng `T5` thành bảng đối chiếu 1–1 từng mệnh đề của `ADR-0071` điều k với mã/ca của §6 (hễ bỏ một ca khoá ở C01–C04 thì mệnh đề tương ứng không còn được khai "có cổng đọc") và kiểm tập `provider`/`model_family` của `MANUAL_SUCCESSOR_HANDOFF_D0.md` khớp `docs/PROTOCOL_DA_PHIEN.md` §7.

## Đã kiểm và sạch
- **Không đọc khoá API (§2.2 mục 5):** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:102` dùng `KHOA_GIA = "Bearer proxy-thay-khoa-that"`, không đọc biến môi trường khoá API trong mã gửi yêu cầu.
- **Chốt `HO_CANON` (§2.3 mục 7):** Regex ở `ban-thu.patch:376-377` khớp dạng một dòng `HO_CANON = {...}` ở `.claude/dev/packet_loop.py:2591` và chặn được `"deepseek"` chỉ nằm trong chú thích cuối dòng. (Gợi ý P3: dùng `ast` hoặc regex chặt theo khoá `"deepseek":` để không bắt oan giá trị của khoá khác và không trượt khi `HO_CANON` xuống dòng.)
- **Đăng ký CI và khai trần (`ci_dang_ky_test.py`, `ADR-0055`, `ADR-0053`, `ADR-0069`):** Dòng mới ở `ban-thu.patch:9` dùng `[1-9]\d*` kèm backref `\1`/`\3`, hợp `bang_chung_xanh` của `.claude/dev/ci_dang_ky_test.py:756` (đếm tĩnh `MOI` 27 + `DA_NOI` 15 = 42, thêm mới thành 43). Ba dòng khai đầu đặc tả (`ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `tran_dung_som: ADR-0069`) khớp `.claude/skills/soan-spec/SKILL.md` §3. Khối `nang_tran` đủ bốn trường (`ai_nang`, `can_cu`, `tran_cu`, `tran_moi`), đánh dấu `# CHƯA DUYỆT`, hợp lệ cho trần kích thước `ADR-0053` vì `ADR-0069` Q3 chỉ thay `nang_tran` trên bốn trục của Q2. Đếm dòng `+` trong `ban-thu.patch` khớp `414 + 363 + 1 + 8 + 1 = 787`.
- **Khớp ranh giới dòng và chồng lấn (`TIM`):** Cách đặt `van = "\n" + van + "\n" * thieu` và đếm `van.startswith("\n" + tim, i)` ở `ban-thu.patch:353-354` bắt đúng ranh giới dòng và cả các lần khớp chồng lấn nhiều dòng (tách biệt với lỗi EOL cuối tệp ở C04).
- **L2, `review_class`, `windows`:** Năm mục tiêu ở §5 chiếu 1–1 vào năm đường dẫn §3; `review_class: sensitive` và `windows: required` khớp `ADR-0060` M3 bước 2 vì chạm `.claude/dev/**`.
- **Phép đo `kiem_github` riêng với ca hết hạn:** Khi lease đã đăng rồi hết hạn, `kiem_github` chạy `kiem(..., bo_qua_han=True)` rồi trả mã 9 (`ops/lease_publish.py:1407`), nên việc `doc_lease` tự kiểm `con_han` cho `goi`/`ap` và bỏ cho `kiem` là đúng với thiết kế của cổng nền.
- **Gợi ý P3 không chặn:** `lenh_goi` nên giới hạn kích thước body SSE tích luỹ trong RAM và sắp `log-*.txt` theo số thay vì chuỗi (`log-10` trước `log-2`); `dung_yeu_cau` nên bỏ phần tử rỗng cuối của `t.split("\n")` khi tệp kết thúc `\n` và chỉ khớp `docs/adr/{so}-*.md`; nhắc `ADR-0060` M9 (`full_mutant_audit`) vì diff chạm `.claude/dev/**` và `ops/*.py`.

## Không đo được
- Không tự tính `sha256` của `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md`, không tự kiểm `git` OID/ancestry/commit hay `ADR-0053`/`ADR-0055` land-OID (chỉ đọc, không chạy lệnh).
- Mọi số đo người soạn nêu trong §1 (`ai-dang-giu` 0 người giữ, gọi thử API SSE 200, 3/3 bản vá thật, kích thước `packet_loop*.py`), §3 (`git diff --numstat` = 787) và §6 (`T1`: `12/12 · 47/47`, `T2`: `42/42 → 43/43`, `T3`, `T4`) chưa được chạy lại trong phiên này.
- Hành vi thực tế của DeepSeek API với hai message `user` liên tiếp (sau lượt `bi_cat`/`dut`), phản hồi SSE/3xx/5xx qua proxy của môi trường, và chạy bộ ca trên Windows (`ADR-0060` M3).
- Tệp `docs/adr/0045-*.md` và `docs/adr/0068-*.md` không đọc trực tiếp được (không rõ tên slug đầy đủ khi không có lệnh liệt kê thư mục); đã đối chiếu qua `docs/PROTOCOL_DA_PHIEN.md` (§1.1, §8.3, §12, §20), `docs/THE_VONG_VA_REVIEW.md` và `docs/adr/0069-dung-som-vong-va.md`.
- Thời điểm `luc` trong JSON cuối quy đổi từ metadata phiên `2026-12-25T20:44:41+07:00` sang UTC (`2026-12-25T13:44:41Z`), không tự gọi đồng hồ hệ thống.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-CONG-CU",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "2c66a92c7eb75ad4078ceb83fa416d9eca0d926102a2758a257a03a38dc833d0",
  "luc": "2026-12-25T13:44:41Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "C01", "class_slug": "lease-rc9-khong-bao-dam-hieu-luc", "muc": "P1"},
    {"id": "C02", "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git", "muc": "P1"},
    {"id": "C03", "class_slug": "dem-luot-va-an-toan-api-call", "muc": "P1"},
    {"id": "C04", "class_slug": "ap-ban-va-khong-nguyen-van-va-eol", "muc": "P1"},
    {"id": "C05", "class_slug": "ca-khong-do-dau-ra-hop-dong", "muc": "P2"},
    {"id": "C06", "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri", "muc": "P2"}
  ],
  "bang_lop": [
    {"class_slug": "lease-rc9-khong-bao-dam-hieu-luc", "finding_ids": ["C01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git", "finding_ids": ["C02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "dem-luot-va-an-toan-api-call", "finding_ids": ["C03"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "ap-ban-va-khong-nguyen-van-va-eol", "finding_ids": ["C04"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "ca-khong-do-dau-ra-hop-dong", "finding_ids": ["C05"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri", "finding_ids": ["C06"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"}
  ],
  "doi_chieu": []
}
```
