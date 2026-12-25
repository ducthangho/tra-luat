VERDICT: changes_requested

- Băm đặc tả như được giao (không tự tính lại vì phiên chỉ đọc, không chạy lệnh terminal): `f19fb04465fd28f1e6952f5878dbbccd78cd7a9bf65cf9fc5ea4753e66db7b3f` (`ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md`, commit `148bb643bbd70ec06bc008b883f3a322207453d8`).
- Vai reviewer: độc lập, họ Google (`google_antigravity` / `gemini`), CHỈ ĐỌC.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Kiểm lại hai vế người soạn bác ở `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:214-219` (§11):
- **Vế `URLError` (C03):** **Đồng ý với người soạn** (bác khẳng định lượt 1 về `getresponse()`). Trong `urllib.request.AbstractHTTPHandler.do_open` của CPython, khối `try ... except OSError as err: raise URLError(err)` chỉ bọc `h.request(...)`, KHÔNG bọc `r = h.getresponse()`. Khi máy chủ nhận trọn yêu cầu rồi đóng mà không trả dòng trạng thái, `urllib` ném `http.client.RemoteDisconnected` (lọt vào nhánh `dut`), không ném `URLError`. Tuy nhiên, `h.request(...)` vẫn gửi cả phần thân yêu cầu (`than`, tối đa `2.500.000` byte cộng khung JSON) bên trong khối `URLError`, nên `TimeoutError`/`ConnectionResetError`/`BrokenPipeError` khi đang gửi thân qua proxy (hoặc ở lần gọi thứ hai sau redirect 307) vẫn bị bọc thành `URLError` và miễn tính lượt sai nguyên tắc.
- **Vế `checkout-index` (C04):** **Đồng ý với người soạn.** Trong mã nguồn Git (`builtin/checkout-index.c`), đối số đường dẫn vị trí của `git checkout-index -- <path>` được tra thẳng trong index qua `index_name_pos`, không phân tích pathspec hay glob; truyền `:(literal)m[o]i.txt` sẽ khiến Git đi tìm tệp tên bắt đầu bằng `:(literal)`. Trên kho `tra-luat`, `.gitattributes:7` đặt `* text=auto eol=lf` nên checkout văn bản thường ra LF bất kể `core.autocrlf` (riêng `*.cmd`/`*.bat` ra CRLF theo `.gitattributes:12-13`, khớp `INV-05`).

| Finding lượt 1 | Lớp | Nhãn | Bằng chứng tự đọc trên r2 và bản thử |
|---|---|---|---|
| C01 | `lease-rc9-khong-bao-dam-hieu-luc` | VÁ HỜ | `doc_lease` đã so `dung_than`, ghim `KHO`/`MAU_ORIGIN`, siết kiểu (`ban-thu.patch:173-204`). Nhưng §2.1 mục 4 dựa hẳn vào `ai-dang-giu`, trong khi `ops/lease_publish.py:2874-2887` chỉ bỏ qua blob mang `da_bi_thay_the` mà không xoá `lease_id` khỏi `nguoi_giu`: bản gốc `L1` (không bia mộ) còn nằm trên nhánh khác sẽ vẫn qua cả `dung_than` lẫn `ai-dang-giu` (`NGƯỜI_GIỮ 1: L1`) khi `L2` đã hết hạn hoặc không giữ cùng tệp. Ngoài ra còn thiếu kiểm hình dạng JSON của `trang`, không ghim `GH_HOST`, `git fetch` thiếu `--prune`, chưa kiểm `m[3]` là tệp thường và `lease_until`. |
| C02 | `toan-ven-ho-so-va-ro-ri-ngoai-git` | VÁ HỜ | Đã đóng cả ba lỗ chính của lượt 1: `doc_so` đọc `goi-N` từ object git trên origin và kiểm băm (`ban-thu.patch:224-251`), bỏ thân lỗi (`ban-thu.patch:343-348`), chốt trần tổng `400.000` byte, env `>= 8` ký tự, `PAT(?!H)` (`ban-thu.patch:257-275`). Còn hở hai đường: `doc_lease` gọi thẳng `git merge-base --is-ancestor` bỏ qua `_git()`, thiếu `--no-replace-objects` (`ban-thu.patch:205`); `goi_api` dùng `urllib.request.urlopen` mặc định cho phép redirect `307` gửi lại toàn bộ thân POST sang đích khác (`ban-thu.patch:326`). |
| C03 | `dem-luot-va-an-toan-api-call` | VÁ HỜ | Đồng ý bác về `do_open`/`getresponse()`. Đã sửa 5xx/408, `doc_so` quét trọn `refs/remotes/origin`, dựng tạm rồi `rename` nguyên tử, tách `goi`/`luot`. Nhưng sót đúng lỗi đã nêu ở lượt 1: `doc_so` không đòi khoá `trang_thai` hay lược đồ tối thiểu của `bien_nhan.json` (`ban-thu.patch:245-249`), còn `lenh_goi` vẫn đọc thẳng `x["bn"]["trang_thai"]` và `.decode()` không bắt lỗi (`ban-thu.patch:423-425`), gây sập `KeyError`/`UnicodeDecodeError`. Đồng thời `doc_so` bỏ qua `refs/tags/luu-tru/*` dù `doc_lease` có fetch (`ban-thu.patch:178,227`), `fetch` thiếu `--prune`, `cat-file --batch-check` lặng lẽ bỏ qua `_thu_muc(l)` không phải `tree` (`ban-thu.patch:230`), `URLError` vẫn miễn lỗi giữa lúc `h.request()` gửi thân và `400 <= code < 500` vẫn miễn HTTP `499`. |
| C04 | `ap-ban-va-khong-nguyen-van-va-eol` | ĐÃ VÁ THẬT | Đồng ý bác về `checkout-index` và `.gitattributes`. `tach_ban_va` kiểm CR/NUL toàn văn bản qua `_van`, bỏ `.strip()`, chặn `TEP` treo cả giữa lẫn cuối (`ban-thu.patch:352-375`). `dung_yeu_cau` chặn tệp write set rỗng/thiếu `\n` cuối trước khi gọi API và đã bỏ hẳn nhánh cắt `\n` ngầm. `_git` thêm `--no-replace-objects`, `_luot_cuoi` bắt non-UTF-8/CR/NUL về mã 12 (`ban-thu.patch:405`), `_blob` trả `(mode, None)` nên không còn lệch mã khi gặp symlink. Vài chi tiết còn lại chỉ là P3 không phá bất biến lõi. |
| C05 | `ca-khong-do-dau-ra-hop-dong` | VÁ HỜ | Đã chuyển assertion `ghi_sau_mang` về luồng chính (`ban-thu.patch:708-715`), kiểm đủ khoá `deepseek_goi.v1` (`ban-thu.patch:678-680`), bọc `try/finally` cho env test, nâng lên 14 ca / 71 đột biến. Nhưng vẫn thiếu ca và đột biến khoá các vế tường minh của §2: HTTP `408` (bỏ `and e.code != 408` vẫn 71/71 xanh), `kiem` kiểm **mode** (`100644`→`100755`), nhánh dương rơi về `base_sha`, bia mộ đối xứng còn bản cũ chưa gắn bia mộ, `GITHUB_REPOSITORY` giả, `hong` trong `goi` (thiếu `trang_thai`, sửa `log-*.txt`, tệp lạ, không kể lại). |
| C06 | `thieu-dong-bo-protocol-va-luat-quan-tri` | VÁ HỜ | Đã sửa `E5`, căn cứ `human_audited` (QĐ3 `ADR-0067`), nhắc chép `nang_tran` vào lease và thêm `deepseek` vào dòng `model_family` của tệp D0 (`ban-thu.patch:59,68`). Tuy nhiên `ADR-0071` điều k (`ban-thu.patch:42-46`) vẫn thiếu điều kiện thứ ba (*chạy `kiem` trên commit cuối*, vì cổng merge không tự gọi `kiem`), thiếu điều kiện *không xoá/ghi đè nhánh hồ sơ đã đẩy* và chưa khai rằng *đặc tả trên nhánh lease không qua quét bí mật*; điều c vẫn viết *"chưa gửi trọn vì lỗi nối mạng"* rộng hơn bảo đảm của `URLError` (liên đới C03). |

## Bảng lớp

| class_slug | bất biến | số chỗ đã quét | finding | trạng thái | mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `lease-rc9-khong-bao-dam-hieu-luc` | §2.1 chỉ nhận lease còn hiệu lực, chưa bị thay thế/thu hồi/rút, khớp bản chiếu đã đăng trên đúng kho chuẩn `ducthangho/tra-luat` và không ép kiểu lỏng | 8 | C01 | mở | P1 |
| `toan-ven-ho-so-va-ro-ri-ngoai-git` | Mọi nội dung gửi tới `api.deepseek.com` hoặc ghi vào hồ sơ công khai phải là blob git đã xác minh băm/origin/ancestry (không replace) hoặc `--log` đã quét bí mật; không rò thân lỗi hay redirect ngoài ý muốn | 8 | C02 | mở | P2 |
| `dem-luot-va-an-toan-api-call` | Yêu cầu chỉ được miễn tính lượt khi chắc chắn chưa tới/chưa được API xử lý; mọi `goi-N` hỏng/thiếu khoá phải thành `hong` (không sập) và mọi nơi lưu hồ sơ (kể cả tag lưu trữ) phải được tính đủ | 8 | C03 | mở | P2 |
| `ap-ban-va-khong-nguyen-van-va-eol` | Bản vá sai dạng, chứa CR/NUL bị từ chối; áp và `kiem` tái lập đúng từng byte điều DeepSeek viết trên nền, không sửa ngầm EOL và không dính glob/CRLF | 6 | — | đóng | — |
| `ca-khong-do-dau-ra-hop-dong` | Mọi ca ở §6 phải đỏ đúng vì assertion hợp đồng ở luồng chính khi bật đột biến, và phủ đủ mọi vế hợp đồng của §2 | 14 | C05 | mở | P2 |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | §2.6, §7, §8, diff `ADR-0071` và `MANUAL_SUCCESSOR_HANDOFF_D0.md` nói đúng phần công cụ cưỡng chế được, đúng điều kiện đi kèm và khớp `ADR-0067`/`PROTOCOL_DA_PHIEN.md` §7 | 6 | C06 | mở | P2 |
| `khong-doc-khoa-api` | Công cụ không đọc khoá API từ môi trường, luôn gửi header giả cố định | 2 | — | sạch | — |
| `chot-ho-canon` | `goi` dừng khi `HO_CANON` trên `origin/master` chưa có họ `deepseek`, không khớp nhầm chú thích | 3 | — | sạch | — |
| `ci-dang-ky-va-khai-tran` | Dòng đăng ký `MOI` khớp `bang_chung_xanh` với đếm > 0; đầu đặc tả và `nang_tran` đúng `ADR-0055`, `ADR-0053`, `ADR-0069` | 5 | — | sạch | — |
| `khop-ranh-gioi-dong-va-chong-lan` | `TIM` khớp trọn dòng, đếm đủ cả khớp chồng lấn, đòi đúng 1 chỗ | 2 | — | sạch | — |
| `pham-vi-write-set-va-chuyen-hoa-l2` | Mục tiêu 1–5 chiếu 1–1 vào `write_set`; `review_class: sensitive`, `windows: required` đúng `ADR-0060` M3 bước 2; L1–L7 của `soan-spec` giữ vững | 5 | — | sạch | — |

## Findings

### C01 — P1 — `lease-rc9-khong-bao-dam-hieu-luc`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:45-50` (§2.1 mục 1, 3, 4, 5).
- **Cơ chế hỏng cụ thể:**
  1. **Lease đã bị thay thế đối xứng vẫn lọt qua cả `dung_than` lẫn `ai-dang-giu`:** Giả sử `L1` (blob `B1`, còn hạn 24h, giữ `a.txt`) đã được đăng; sau đó `L1` bị thay bằng `L2` theo đúng luật bia mộ đối xứng — một nhánh `origin/ops/l1` cập nhật `L1` thành blob `B2` mang `da_bi_thay_the: L2`, còn `L2` mang `thay_the_cho: L1` nhưng **đã hết hạn sớm hơn `L1`** hoặc **không giữ `a.txt`** (thu hẹp/đổi `write_set`). Nếu bản gốc `B1` của `L1` vẫn còn trên bất kỳ nhánh nào khác trên `origin` (vd `origin/master` hoặc nhánh `ops/hs` tách trước khi thay), khi gọi `goi`/`ap` bằng ref chứa `B1`:
     - §2.1 mục 3 (`dung_than`) **đạt** vì `B1` đúng từng chữ bản chiếu lúc đăng;
     - §2.1 mục 4 (`ai-dang-giu a.txt`) khử trùng theo `(blob, duong)` nên đọc cả `B1` lẫn `B2`: `B1` không có `da_bi_thay_the` ⇒ ghi `nguoi_giu["L1"] = None`; `B2` cho `_bia_mo_doi_xung == True` ⇒ chỉ in nhãn `ĐÃ_BỊ_THAY_THẾ` rồi bỏ qua, **không xoá `"L1"` khỏi `nguoi_giu`**; `L2` hết hạn hoặc không chạm `a.txt` ⇒ bị bỏ qua. Kết quả vẫn là `NGƯỜI_GIỮ 1: L1` (rc=11). Tương tự với `status: withdrawn` (chính `ca_sau_land` ở `ban-thu.patch:883` dùng cách rút này) nếu còn bản `B1` trên nhánh khác.
  2. **Lỗ cùng lớp ở biên đọc GitHub/git trong `doc_lease`:** `lp._doc_gh` không được kiểm cấu trúc danh sách trang/dict/kiểu `user`/`body` trước khi duyệt (`ban-thu.patch:192-194`), nên JSON lệch dạng gây `AttributeError`/`TypeError` ngoài `except (lp.Chan, OSError)` thay vì mã 4 (so với `lp._kiem_comment_da_co`); biến `GH_HOST` không được ghim/cấm nên vẫn lái được `gh api` sang host khác; `git fetch` thiếu `--prune` khiến ref `refs/remotes/origin/*` của nhánh đã xoá ở lại máy cục bộ, có thể chặn oan lease hợp lệ (tạo người giữ ma trong `ai-dang-giu`); `doc_lease` đọc `cay / m[3]` qua `lp._doc_yaml` mà không kiểm `m[3]` tại `oid` là blob thường (không symlink `120000`); không nêu rõ hành vi với `lease_until` (hiện chỉ kiểm `lease_expires_at_utc`, khớp `ops/lease_publish.py` nhưng nên ghi thẳng vào §2.1 mục 4). Ghi chú thêm: khi cờ `SO_THU_HOI_KICH_HOAT` (`ops/lease_publish.py:1444`) bật `True`, `_kiem_so_rong_khi_chua_kich_hoat` (`ops/lease_publish.py:2488-2492`) sẽ thôi chặn mà `_lenh_ai_dang_giu_than` hiện chưa áp sổ thu hồi vào phán quyết sản phẩm.
  3. **Về `packet_issue` trỏ PR (§11):** Chấp nhận lý lẽ của người soạn cho lease đăng qua cổng hiện hành (`_kiem_loai_so_hieu` đã chặn trước khi đăng comment); chỉ còn rủi ro phụ nếu có comment bot khớp mẫu tồn tại sẵn trên PR (gọi thêm `lp._kiem_loai_so_hieu` chỉ tốn một dòng).
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:45-48`, `:215`
  - `ops/lease_publish.py:855-859` (khử trùng theo `(blob, duong)`), `:911-935` (`_bia_mo_doi_xung`), `:1444` (`SO_THU_HOI_KICH_HOAT = False`), `:2488-2492`, `:2865-2887` (`_lenh_ai_dang_giu_than`: `da_chet` không gỡ `lease_id` khỏi `nguoi_giu`)
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:163-169` (`_kiem_hieu_luc`), `:178` (`fetch` thiếu `--prune`), `:186` (`lp._doc_yaml(cay / m[3])`), `:192-194` (không kiểm cấu trúc `trang`), `:789` (chỉ thử bia mộ một chiều), `:883` (`status="withdrawn"`).
- **Đề xuất vá cả lớp (một chỗ):** Sửa §2.1 mục 1, 3, 4 và tập trung chốt tại `doc_lease`/`_kiem_hieu_luc`: (i) thêm `--prune` vào `git fetch` (và ghi chú rõ ở §2.1 mục 4 điều kiện nhánh cục bộ không tụt sau `origin/*` và dùng trường `lease_expires_at_utc`); (ii) trước khi tin `ai-dang-giu`, quét mọi blob `ops/leases/*.ya?ml` trên `refs/remotes/origin/*` và từ chối nếu bất kỳ bản nào cùng `lease_id` mang `da_bi_thay_the` (hoặc `status: withdrawn`) hoặc có mặt trong `ops/thu-hoi/` (đồng thời ghi rõ sự phụ thuộc `SO_THU_HOI_KICH_HOAT`); (iii) kiểm `trang` đúng dạng list-of-list dict có `user.login`/`body` kiểu `str`, ghim/chặn `GH_HOST` và đọc `m[3]` qua `_blob` đòi `mode in THUONG`.
- **Ca kèm đột biến khoá cả lớp:** Mở rộng `lease_sai` thêm: (a) `L1` giữ bản gốc `B1` trên `origin/master`, bản `B2` mang `da_bi_thay_the: L2` trên `origin/ops/l1`, và `L2` mang `thay_the_cho: L1` nhưng hết hạn (hoặc chỉ giữ `b.txt`) — `goi` với `origin/master:ops/leases/l1.yaml` phải trả mã 4; (b) tương tự với `B2` mang `status: withdrawn`; (c) `gh` giả trả dict/`body: null` không sập; (d) `GH_HOST` đặt host giả bị chặn. Đột biến bỏ quét `da_bi_thay_the` chéo ref và đột biến bỏ kiểm kiểu `trang` phải làm đỏ `lease_sai`.

### C02 — P2 — `toan-ven-ho-so-va-ro-ri-ngoai-git`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:51` (§2.1 mục 7), `:56-61` (§2.2 mục 3, 5, 6).
- **Cơ chế hỏng cụ thể:**
  1. **Kiểm tổ tiên nền bỏ qua `--no-replace-objects`:** `_git()` luôn truyền `--no-replace-objects`, nhưng `doc_lease` gọi thẳng `subprocess.run(["git", "-C", str(goc), "merge-base", "--is-ancestor", nen, "refs/remotes/origin/master"])` không có `--no-replace-objects`. Nếu trong `goc` có `refs/replace/<nen>` trỏ tới một commit trên `origin/master`, phép `merge-base` trả 0 (cho rằng `nen` đã công khai) trong khi `_blob()` (đi qua `_git()` có `--no-replace-objects`) đọc commit `nen` thật chưa công khai và gửi nội dung sang `api.deepseek.com`.
  2. **`urlopen` mặc định đi theo redirect HTTP `3xx` (kể cả `307`):** `goi_api` dùng `urllib.request.urlopen(hoi, ...)` có `HTTPRedirectHandler` mặc định. Nếu API hoặc proxy trả `307 Temporary Redirect` tới một URL/host khác, `urllib` tự POST lại nguyên thân yêu cầu (mã kho, đặc tả, log) tới đích mới; nếu lần gọi thứ hai lỗi ở `h.request()`, `URLError` còn phân loại nhầm thành `api_tu_choi` dù yêu cầu đầu đã rời máy.
  (Chi tiết P3 cùng lớp: `_quet_log` ghi tệp tạm bằng `write_text` không `newline="\n"` làm nở CRLF trên Windows — vẫn dưới `MAX_BYTES` 2 MB của `scripts/pkg_secret_scan.py:32` — và decode `errors="replace"` khiến tệp nhị phân/NUL truyền vào `--log` bị thay ký tự âm thầm thay vì từ chối.)
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:51`, `:57`, `:61`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:205` (`subprocess.run` không `--no-replace-objects` cho `merge-base`), `:269` (`write_text` không `newline="\n"`), `:326` (`urllib.request.urlopen` mặc định).
- **Đề xuất vá cả lớp (một chỗ):** Đưa lệnh `merge-base --is-ancestor` ở `doc_lease` đi qua `_git(..., rc_ok=(0, 1))` (luôn có `--no-replace-objects`, tách rõ `rc=1` với lỗi git khác), và tạo `opener` tắt `HTTPRedirectHandler` (mọi `3xx` biến thành `HTTPError` → `dut`, không gửi lại thân sang host khác) trong `goi_api`; ghi rõ hai chốt này ở §2.1 mục 7 và §2.2 mục 3/6.
- **Ca kèm đột biến khoá cả lớp:** Trong `nguon_cong_khai`, tạo `refs/replace/<nen_cuc_bo>` trỏ về `c.nen` (trên `origin/master`) và đòi `goi` vẫn trả mã 7; trong `tinh_luot`, cho máy chủ giả trả `307` kèm `Location` tới cổng thứ hai và khẳng định cổng thứ hai nhận 0 yêu cầu (lượt ra `dut`, mã 11). Kèm đột biến bỏ `--no-replace-objects` khỏi `merge-base` và đột biến dùng lại `urlopen` mặc định phải làm đỏ hai ca trên.

### C03 — P2 — `dem-luot-va-an-toan-api-call`
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:64-70` (§2.3 mục 2, 3, 5), `:203-212` (§10).
- **Cơ chế hỏng cụ thể:**
  1. **Sót đúng lỗi `KeyError: 'trang_thai'` của lượt 1 và chưa kiểm lược đồ `bien_nhan.json` (plus `UnicodeDecodeError`):** §2.3 mục 3 quy định *"thiếu khoá hay JSON hỏng: lượt ấy là `hong`, vẫn tính, không dùng được, không được kể lại"*. Thực tế `doc_so` chỉ truy cập `bn["log_sha256"]` và `bn["tra_loi_sha256"]` (`ban-thu.patch:245-249`); một `bien_nhan.json` chỉ có hai khoá ấy (thiếu `trang_thai`, `schema`, `lease_id`, `goi`, `luot`, `nen`) vẫn được đánh `nguyen = True`, rồi `lenh_goi` đọc thẳng `x["bn"]["trang_thai"]` (`ban-thu.patch:424`) gây traceback `KeyError` (trái §2.3 mục 3 và §2.5). Tương tự, `tra_loi.txt` hoặc `log-*.txt` không phải UTF-8 nhưng khớp băm sẽ làm `lenh_goi` sập `UnicodeDecodeError` tại `ban-thu.patch:423,425` (dù `_luot_cuoi` đã bọc `_van`).
  2. **`doc_so` bỏ sót `refs/tags/luu-tru/*`, ref chết và entry không phải `tree`:** `doc_lease` fetch cả `+refs/tags/luu-tru/*:refs/tags/luu-tru/*` (`ban-thu.patch:178`), nhưng `doc_so` chỉ duyệt `refs/remotes/origin` (`ban-thu.patch:227`). Khi nhánh hồ sơ được lưu vào `luu-tru/*` rồi xoá theo `ADR-0070`: sau land thì `kiem` báo sai *"chưa có lời gọi nào"*; còn giữa lease thì bộ đếm mất `goi-N` cũ (cho phép gọi thêm tới 3 lượt nữa), và §10 chỉ khai *"bỏ biên nhận trước khi đẩy"*. Ngược lại, vì `fetch` thiếu `--prune`, ref `refs/remotes/origin/<đã-xoá>` cũ vẫn ở lại làm `doc_so` kẹt vĩnh viễn *"lệch nhau giữa các nhánh"*. Thêm nữa `if x.startswith("tree ")` (`ban-thu.patch:230`) âm thầm bỏ qua nhánh có `_thu_muc(l)` là blob/symlink/gitlink thay vì fail-closed.
  3. **`URLError` và `HTTP 499` vẫn mở khe miễn lượt sau khi thân đã rời máy:** Dù `do_open` không bọc `getresponse()` (đồng ý §11), `h.request()` gửi trọn thân yêu cầu (tới `2.500.000` byte) trong khối bắt `OSError → URLError`. Nếu `TimeoutError`, `ConnectionResetError` hoặc `BrokenPipeError` xảy ra giữa/cuối lúc gửi thân qua proxy đang chuyển tiếp, `goi_api` vẫn xếp `api_tu_choi` (không tính lượt) dù §2.3 mục 5 viết *"tức thân yêu cầu chưa gửi trọn"*. Tương tự, `400 <= e.code < 500 and e.code != 408` miễn cả HTTP `499` (proxy/nginx đóng kết nối khi thượng nguồn có thể vẫn đang xử lý).
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:65-68`, `:207`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:178` (`fetch` có `luu-tru/*`, không `--prune`), `:227-233` (`doc_so`), `:245-249` (chỉ kiểm 2 khoá), `:343-348` (`4xx != 408` và `URLError`), `:423-425` (`.decode()` và `x["bn"]["trang_thai"]`).
- **Đề xuất vá cả lớp (một chỗ):** Trong `doc_so`: (i) duyệt cả `refs/remotes/origin` (sau `fetch --prune`) lẫn `refs/tags/luu-tru/*` (với tag lưu trữ đúng prefix kho, hoặc khai rõ ở §2.3 mục 2/§10 nếu cố ý không đọc tag lưu trữ), từ chối entry `_thu_muc(l)` khác `tree`/vắng; (ii) kiểm `type(bn) is dict`, `bn.get("schema") == "deepseek_goi.v1"`, `bn.get("lease_id")`, `bn.get("goi") == n`, `bn.get("nen") == l["nen"]`, `type(bn.get("log_sha256")) is list`, `type(bn.get("tra_loi_sha256")) is str`, `bn.get("trang_thai")` thuộc tập đóng, và mọi tệp UTF-8 LF sạch — sai một điều là `hong` (không sập `lenh_goi`). Trong `goi_api` và §2.3 mục 5: chỉ miễn `URLError` mang `reason` chắc chắn trước khi gửi (`socket.gaierror`, `ConnectionRefusedError`) hoặc tách pha `connect`/`send`, và loại trừ thêm `499` (hoặc ghi thẳng giới hạn `URLError`/499 vào §10 và `ADR-0071` điều c).
- **Ca kèm đột biến khoá cả lớp:** Bổ sung vào `ho_so` và `tinh_luot`: (a) `goi-1/bien_nhan.json` hợp lệ JSON nhưng thiếu `trang_thai` hoặc sai `schema` ⇒ `goi-2` chạy được, tính `goi-1` là 1 lượt `hong` và không kể lại (không sập `KeyError`); (b) `goi-1` chỉ còn trên `refs/tags/luu-tru/...` sau khi xoá nhánh ⇒ `doc_so` vẫn đếm; (c) HTTP `408` và `499` đều tính lượt (`dut`, mã 11); (d) lỗi `URLError(TimeoutError())` sau bước nối bị tính lượt (`dut`) hoặc khai đúng ở §10. Kèm đột biến quay về `x["bn"]["trang_thai"]`, bỏ kiểm `luu-tru/*`, bỏ `e.code not in (408, 499)`.

### C05 — P2 — `ca-khong-do-dau-ra-hop-dong` *(trùng slug §9)*
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:131-177` (§6).
- **Cơ chế hỏng cụ thể:** Ma trận §6 đã tốt hơn hẳn lượt 1, nhưng vẫn còn các vế tường minh của §2 không có ca khẳng định hoặc đột biến tương ứng (xoá chốt vẫn 71/71 xanh):
  1. §2.1 mục 3 (*"chỉ hỏi kho chuẩn"*): `ca_lease_sai` không đặt `GITHUB_REPOSITORY` giả (`ban-thu.patch:490` giữ nguyên `"ducthangho/tra-luat"`), không có đột biến đổi `KHO` về biến môi trường (và chưa thử `GH_HOST`).
  2. §2.1 mục 4 (*"bia mộ"*): `ban-thu.patch:789` chỉ thử bia mộ một chiều (`da_bi_thay_the: "L2"` không có `L2` ⇒ rc=12), chưa có ca bia mộ đối xứng kèm bản cũ `B1` trên nhánh khác (để lộ lỗi C01) và chưa có ca `ops/thu-hoi/` khác rỗng.
  3. §2.1 mục 7 (*"rơi về `base_sha`"*): `ca_nguon_cong_khai` (`ban-thu.patch:781-782`) chỉ thử `base_sha` âm (`rc=7`), không có ca dương rơi về `base_sha` khi vắng `start_from_sha` (và không đột biến bỏ `or lease.get("base_sha")`).
  4. §2.3 mục 2, 3, 7 (*`hong`, thiếu khoá, kể lại*): `ca_ho_so` chỉ chạy `ap` khi sửa `tra_loi.txt`, chưa kiểm `goi` sau lượt `hong` (tính lượt, không kể lại), chưa thử sửa `log-*.txt`/thêm tệp lạ trong `goi-1` đã đẩy lên origin, chưa thử `bien_nhan.json` thiếu `trang_thai` hay JSON hỏng, và chưa kiểm phát lại sau lượt `dut`/`bi_cat`.
  5. §2.3 mục 5 (*"HTTP 4xx trừ 408"*): không có ca HTTP `408` và không có đột biến bỏ `and e.code != 408`.
  6. §2.4 mục 6 (*"cả mode"*): `ca_ap_kiem` không thử commit đổi mode (`100644`→`100755`) và không có đột biến so mỗi nội dung bỏ qua mode.
  7. Ghi nhận nhỏ lệch bảng §6: hàng `2.4.1` liệt kê `bo_chot_cr` bên cạnh `ban_va_sai`, trong khi ở `DB` (`ban-thu.patch:941`) `bo_chot_cr` chỉ nhắm `nguon_yeu_cau` (giết được nhờ dùng chung `_van`).
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:139-163`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:490`, `:695-745`, `:781-802`, `:855-875`, `:941`.
- **Đề xuất vá cả lớp (một chỗ):** Thêm đúng sáu nhóm ca/đột biến còn khuyết vào `ops/deepseek_ban_va_test.py` và cập nhật bảng §6 cho khớp 1–1 với trường `ca đích` của `DB` (sửa dòng `bo_chot_cr`, thêm các đột biến `bo_408`, `kiem_bo_mode`, `bo_base_sha`, `bo_quet_bia_mo_cheo_ref`, `dung_env_repo`).
- **Ca kèm đột biến khoá cả lớp:** Tối thiểu: HTTP `408` phải ra mã 11 (`dut`) và giết `bo_408`; commit đổi mode `a.txt` sang `100755` phải làm `kiem` ra mã 13 và giết `kiem_bo_mode`; ca `start_from_sha=None, base_sha=c.nen` phải ra mã 0 và giết `bo_base_sha`; `goi` sau `goi-1` thiếu `trang_thai`/sửa `log-1.txt` trên origin phải tính lượt và không kể lại.

### C06 — P2 — `thieu-dong-bo-protocol-va-luat-quan-tri` *(trùng slug §9)*
- **Chỗ trong đặc tả:** `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:86-90` (§2.6), `:185-190` (§8), và diff `ADR-0071` ở `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:22-23`, `:42-46`.
- **Cơ chế hỏng cụ thể:**
  1. **`ADR-0071` điều k vẫn nói hẹp hơn điều kiện thật để các chốt có hiệu lực:** Điều k viết *"Từ #1927, `ops/deepseek_ban_va.py` đọc: điều b, vế áp nguyên văn (`kiem`); điều c; ... Các vế ấy chỉ giữ được khi phiên gọi API qua công cụ và không bỏ biên nhận trước khi đẩy."* Vẫn thiếu ba vế thật: (a) cổng merge (`kiem-merge`) chưa tự gọi `ops/deepseek_ban_va.py kiem`, nên điều b và vế đếm dòng thêm thật ở điều e chỉ giữ được khi **phiên/reviewer chạy `kiem` trên đúng commit cuối trước khi merge**; (b) **không xoá hoặc force-push nhánh hồ sơ đã đẩy trên origin** (liên đới `doc_so` chưa đọc `luu-tru/*` ở C03); (c) **đặc tả trên nhánh lease không qua quét bí mật** (§2.2 mục 3 miễn quét, nhưng điều k không liệt kê vế này vào phần kỷ luật 0 cổng, khác với điều *"kho có đang công khai không"*).
  2. **Điều c liên đới C03:** Câu *"chưa gửi trọn vì lỗi nối mạng"* trong `ADR-0071` điều c (`ban-thu.patch:22-23`) rộng hơn bảo đảm của `except URLError` nếu C03 chưa thu hẹp `URLError` (và chưa xét `499`).
  (Chi tiết P3 cùng lớp: §8 bullet 4 khi mang câu hỏi `E5` theo `ADR-0067` nên ghi rõ cả *lý do* sửa điều c và kèm diff nguyên văn của `ADR-0071`, plus số vượt tường minh `472`; `MANUAL_SUCCESSOR_HANDOFF_D0.md` dòng 48–49 nên nhắc thêm `deepseek: api_ban_va / machine`.)
- **Bằng chứng tệp:dòng:**
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md:86-90`, `:185-190`
  - `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch:22-23`, `:42-46`
  - `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md:16-19`, `:33-37`
  - `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:31` (E5 đòi *"diff, lý do, ai được thêm quyền gì"*).
- **Đề xuất vá cả lớp (một chỗ):** Sửa §2.6 và diff `ADR-0071` điều k thành đủ điều kiện (*gọi API qua công cụ, không bỏ/xoá biên nhận trên origin, chạy `kiem` trên đúng commit cuối*), thêm *"quét bí mật đặc tả trên nhánh lease"* và *"ngưỡng biến môi trường 8 ký tự"* vào phần còn là kỷ luật; đồng bộ câu điều c với quyết định vá C03; bổ sung lý do sửa điều c vào mục mang theo của §8.
- **Ca kèm đột biến khoá cả lớp:** Mở rộng `T5` trong §6 để đối chiếu 1–1 từng mệnh đề và từng điều kiện đi kèm của `ADR-0071` điều k (kể cả điều kiện chạy `kiem`, miễn quét đặc tả trên nhánh lease và ngoại lệ điều c khớp đúng mã `goi_api`).

## Đã kiểm và sạch
- **Không đọc khoá API (§2.2 mục 5):** `ban-thu.patch` dùng `KHOA_GIA = "Bearer proxy-thay-khoa-that"` cố định, không đọc biến môi trường khoá API khi gửi.
- **Không ghi thân lỗi API/proxy (§2.2 mục 6):** `goi_api` (`ban-thu.patch:343-348`) chỉ ghi `HTTP <code>` hoặc tên lớp lỗi (`type(e.reason).__name__` / `type(e).__name__`); `scripts/pkg_secret_scan.py:67` chỉ in `<đường-dẫn>:<dòng>: <tên-mẫu>`.
- **Chốt `HO_CANON` (§2.3 mục 8):** Regex ở `ban-thu.patch:410` khớp dạng một dòng `HO_CANON = {...}` ở `.claude/dev/packet_loop.py:2591` và chặn được `"deepseek"` chỉ nằm trong chú thích cuối dòng.
- **Đăng ký CI và khai trần (`ci_dang_ky_test.py`, `ADR-0055`, `ADR-0053`, `ADR-0069`):** Dòng mới ở `ban-thu.patch:9` có 4 nhóm với `([1-9]\d*)/(\1)` và `([1-9]\d*)/(\3)`, khớp `bang_chung_xanh` của `.claude/dev/ci_dang_ky_test.py` (cùng mẫu với các bộ test `doc_receipt_thu_hoi_test.py`, `agy_route_test.py`, `launcher_agy*_test.py`); đếm tĩnh `MOI` (27) + `DA_NOI` (15) = 42, thêm mới thành 43. Ba dòng khai đầu đặc tả khớp `.claude/skills/soan-spec/SKILL.md` §3. Khối `nang_tran` đủ bốn trường (`ai_nang`, `can_cu`, `tran_cu`, `tran_moi`), đánh dấu `# CHƯA DUYỆT`, hợp lệ cho trần kích thước `ADR-0053` vì `ADR-0069` Q3 chỉ thay `nang_tran` trên bốn trục của Q2. Đếm dòng `+` của `ban-thu.patch`: `436 + 474 + 1 + 9 + 2 = 922` (khớp §3).
- **Đồng bộ `MANUAL_SUCCESSOR_HANDOFF_D0.md` với protocol §7:** `ban-thu.patch:59` (`model_family`) và `:68` (`executor`) khớp `docs/PROTOCOL_DA_PHIEN.md` §7 (`deepseek` không có mặt ở `reviewer` hay `land_operator`).
- **Phân loại E4/E5/QĐ2–QĐ5, `review_class`, `windows`, L1–L7:** `review_class: sensitive` và `windows: required` khớp `ADR-0060` M3 bước 2 (chạm `.claude/dev/**`); §5 chiếu 1–1 vào §3; §8 gán đúng `human_audited` theo QĐ3 của `ADR-0067` (vì chạm E5); §9 ghi đúng *"mười ba ca đi qua `main()`"* trên tổng 14 ca; `400.000 byte` đã khai rõ là tổng trong một lượt (L1); mọi số đo nền mang mốc UTC (L5); không tự đặt ngân sách mềm (L7).
- **Lớp `ap-ban-va-khong-nguyen-van-va-eol` (C04) đã đóng & `khop-ranh-gioi-dong-va-chong-lan`:** `van = "\n" + _van(...)` và `van.startswith("\n" + tim, i)` bắt đúng ranh giới dòng và cả khớp chồng lấn; `tach_ban_va` nghiêm ngặt không `.strip()`, chặn CR/NUL toàn chuỗi và chặn `TEP` treo; `git rm` dùng `:(literal)`, `git checkout-index` nhận tên literal, `git ls-tree` hỗ trợ `:(literal)`.
- **Gợi ý P3 không chặn:**
  - `goi_api` chưa giới hạn dung lượng/số dòng tích luỹ từ SSE stream (`MAX_TOKENS = 200_000`) và chưa chặn lone surrogate JSON (`\uD800`).
  - `tinh_dich` vẫn cho phép tạo/làm rỗng tệp `b""` (trái nhẹ cách diễn đạt *"tệp rỗng ... không nhận"* ở §4, dù §2.4 mục 4 chỉ chặn tệp nền rỗng).
  - `ghi(d)` sau `goi_api` (`ban-thu.patch:446`) ghi đè `bien_nhan.json` trực tiếp thay vì ghi tạm rồi `os.replace`.
  - `lenh_ap` không kiểm `HEAD` của `a.cay` có bằng `l["nen"]` không (rủi ro sót thay đổi cũ chỉ lộ ra khi chạy `kiem`) và chưa kiểm tệp ignored trùng tên `MOI`.
  - `HO_CANON` regex một dòng có thể trượt nếu sau này `HO_CANON` xuống dòng hoặc khớp nhầm giá trị thay vì khoá `"deepseek":`.
  - `dung_yeu_cau` nên lọc `docs/adr/{so}-*.md` đúng như §2.2 mục 1 và kiểm `dac_ta[1]` khác `None` trước khi băm `spec_hash` (để symlink trả mã 4 thay vì 7).
  - Nhắc thêm `ADR-0060` M9 (`full_mutant_audit` bắt buộc vì chạm `.claude/dev/**` và `ops/*.py`).
  - `doc_lease` nên nói rõ chỉ kiểm `lease_expires_at_utc` (không kiểm `lease_until`, khớp `docs/PROTOCOL_DA_PHIEN.md` §4) và `packet_id`/`lease_id` cấm tên dành riêng Windows (`CON`, `NUL`, ...); `lenh_kiem` cân nhắc `numstat` nếu tệp có thuộc tính `-diff` (tránh `int("-")`).

## Không đo được
- Không tự tính `sha256` của `ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r2.md`, không tự kiểm OID `c404dd5`, OID land của `ADR-0053`/`ADR-0055` hay `git diff --numstat` (chỉ đọc, không chạy lệnh).
- Mọi số đo người soạn khai ở §1 (`ai-dang-giu` 0 người giữ, API SSE 200, 3/3 bản vá thật, `dung_than` trên `wp1899-r3-g1-claude`, đo `RemoteDisconnected`, kích thước `packet_loop*.py`), §3 (`922` dòng) và §6 (`T1`: `14/14 · 71/71`, `T2`: `42/42 → 43/43`, `T3`, `T4`) chưa được chạy lại trong phiên này.
- Hành vi thực tế của DeepSeek API với hai message `user` liên tiếp (sau lượt `dut`/`bi_cat`/`hong`), mã HTTP proxy trả khi ngắt/hết giờ, và chạy bộ ca trên Windows (`ADR-0060` M3).
- Không đọc trực tiếp được `docs/adr/0045-*.md` và `docs/adr/0068-*.md` (không có công cụ liệt kê thư mục để biết slug đầy đủ); đã đối chiếu qua `docs/PROTOCOL_DA_PHIEN.md` (§1.1, §7, §8, §8.3, §12, §20), `docs/THE_VONG_VA_REVIEW.md` và `docs/adr/0069-dung-som-vong-va.md`.
- Thời điểm `luc` trong JSON cuối quy đổi từ metadata phiên `2026-12-25T21:10:35+07:00` sang UTC (`2026-12-25T14:10:35Z`), không tự gọi đồng hồ hệ thống.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-CONG-CU",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "f19fb04465fd28f1e6952f5878dbbccd78cd7a9bf65cf9fc5ea4753e66db7b3f",
  "luc": "2026-12-25T14:10:35Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "C01", "class_slug": "lease-rc9-khong-bao-dam-hieu-luc", "muc": "P1"},
    {"id": "C02", "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git", "muc": "P2"},
    {"id": "C03", "class_slug": "dem-luot-va-an-toan-api-call", "muc": "P2"},
    {"id": "C05", "class_slug": "ca-khong-do-dau-ra-hop-dong", "muc": "P2"},
    {"id": "C06", "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri", "muc": "P2"}
  ],
  "bang_lop": [
    {"class_slug": "lease-rc9-khong-bao-dam-hieu-luc", "finding_ids": ["C01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git", "finding_ids": ["C02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "dem-luot-va-an-toan-api-call", "finding_ids": ["C03"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "ap-ban-va-khong-nguyen-van-va-eol", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "ca-khong-do-dau-ra-hop-dong", "finding_ids": ["C05"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri", "finding_ids": ["C06"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "C01", "class_slug": "lease-rc9-khong-bao-dam-hieu-luc", "nhan": "VÁ HỜ", "bang_chung": "doc_lease da so dung_than va siet kieu (ban-thu.patch:173-204), nhung ai-dang-giu khong go lease_id khoi nguoi_giu khi con ban goc B1 khong bia mo tren nhanh khac va L2 het han/khac write_set (ops/lease_publish.py:855-859,2865-2887); thieu kiem trang, GH_HOST, fetch --prune, m[3] regular blob."},
    {"finding_id_truoc": "C02", "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git", "nhan": "VÁ HỜ", "bang_chung": "doc_so doc object git/bam, goi_api bo than loi, _quet_log tran tong 400000 va env>=8 (ban-thu.patch:224-275,343-348), nhung merge-base bo qua _git() thieu --no-replace-objects (ban-thu.patch:205) va urlopen mac dinh cho phep redirect 307 (ban-thu.patch:326)."},
    {"finding_id_truoc": "C03", "class_slug": "dem-luot-va-an-toan-api-call", "nhan": "VÁ HỜ", "bang_chung": "Dong y bac do_open/getresponse(); da sua 5xx/408, doc_so quet origin, doi ten nguyen tu. Nhung doc_so khong doi trang_thai/schema nen lenh_goi van sap KeyError/UnicodeDecodeError (ban-thu.patch:245-249,423-425); bo qua refs/tags/luu-tru/*, fetch thieu --prune, cat-file bo qua entry khac tree (ban-thu.patch:178,227-230); URLError van mien loi khi h.request() gui than va 4xx mien HTTP 499."},
    {"finding_id_truoc": "C04", "class_slug": "ap-ban-va-khong-nguyen-van-va-eol", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Dong y bac checkout-index va .gitattributes (.gitattributes:7,12-13); tach_ban_va kiem CR/NUL, bo .strip(), chan TEP treo (ban-thu.patch:352-375); dung_yeu_cau chan nen rong/thieu LF cuoi; _git them --no-replace-objects; _luot_cuoi bat loi decode ve ma 12 (ban-thu.patch:405)."},
    {"finding_id_truoc": "C05", "class_slug": "ca-khong-do-dau-ra-hop-dong", "nhan": "VÁ HỜ", "bang_chung": "Da dua assertion ghi_sau_mang ve luong chinh (ban-thu.patch:708-715), kiem du khoa bien nhan, nang 14/71. Van thieu ca/dot bien cho HTTP 408, kiem mode, nhanh duong base_sha, bia mo doi xung con ban B1, GITHUB_REPOSITORY gia, hong trong goi (thieu trang_thai, sua log-*.txt, khong ke lai); dong bo_chot_cr lech ca dich (ban-thu.patch:941)."},
    {"finding_id_truoc": "C06", "class_slug": "thieu-dong-bo-protocol-va-luat-quan-tri", "nhan": "VÁ HỜ", "bang_chung": "Da sua E5, can cu human_audited (QD3 ADR-0067), nhac chep nang_tran vao lease va them deepseek vao model_family cua D0 (ban-thu.patch:59,68). Nhung ADR-0071 dieu k (ban-thu.patch:42-46) van thieu dieu kien chay kiem tren commit cuoi, khong xoa nhanh ho so da day, va mien quet bi mat dac ta tren nhanh lease; dieu c chua khop gioi han URLError/499."}
  ]
}
```
