# Hồ sơ review đặc tả độc lập — `wp2192 r1` (Issue `#2192`)

- **Executor (soạn đặc tả):** `google_antigravity` (`gemini`)
- **Reviewer độc lập (chỉ đọc, phiên mới mỗi lượt):** `anthropic_claude` (`claude_code`, `machine/local`, Desktop clone cô lập `F:\tl-work\wp2184-rev6\clone`)
- **Đối tượng được approve:** `ops/specs/wp2192-r1.md` tại commit `c049a222fa34127bdf16184e018f2e96aa876554` (`tree 087a851a37afd8795075a00d4352c0f6289a2a3e`), SHA-256 `d43d56281412307b08f16e9bf7c825f4e67a2b443ac4701bb344e6b95b65b786`
- **Tổng hợp 4 lượt:**
  - Lượt 1 (`84aace54`, `2026-12-31T17:37:58Z`, `9c36640`, `d5fd2146…`): `changes_requested` (1 P1, 3 P2, 3 P3). Sổ `xet_lai_cach_lam`: `#8261228773`.
  - Lượt 2 (`83ca84ae`, `2026-12-31T17:53:11Z`, `26b539b`, `3c38038b…`): `changes_requested` (3 P2, 1 P3; đóng 2/5 lớp). Sổ `xet_lai_cach_lam`: `#8261495613`.
  - Lượt 3 (`a7eb12a1`, `2026-12-31T18:20:29Z`, `9cfd26f`, `8f462b03…`): `changes_requested` (0 P0–P2, 1 P3 `R3-F1`; đóng trọn `N1`–`N4`). Sổ `xet_lai_cach_lam`: `#8262096603`.
  - Lượt 4 (`3605c5bc`, `2026-12-31T18:33:23Z`, `c049a22`, `d43d5628…`): **`approve` (0 P0, 0 P1, 0 P2, 0 P3)**.

---

## Lượt 4 — `3605c5bc` (`approve`)

- `run_id`: `3605c5bc88214d9faa20906c996995b3` · `ma_thoat: 0` · `stderr_byte: 0` · `stdout_sha256: 783795f6db2162bd396f5aa213cea307ec4f0c0c383bcd7e6e7815c3f98e2a6e`

# Review độc lập, Lượt 4: đặc tả `wp2192 r1`

Kết luận: approve. Tôi chỉ đọc. Không có tệp nào trong repo bị sửa hay tạo mới, và `git status --porcelain` vẫn sạch (0 dòng).

## 1. Danh tính và các kiểm nền (tự đo)

| Mục | Kết quả |
|---|---|
| `HEAD` | `c049a222fa34127bdf16184e018f2e96aa876554`, khớp |
| `HEAD^{tree}` | `087a851a37afd8795075a00d4352c0f6289a2a3e`, khớp |
| `sha256(ops/specs/wp2192-r1.md)` | `d43d5628…5b786`, khớp |
| `CR_COUNT` | `0` (32079 byte) |
| `git diff --name-status c1a0188 HEAD` | chỉ một dòng `A ops/specs/wp2192-r1.md` |
| `git diff --check c1a0188 HEAD` | rc=0 |
| Khối YAML metadata | `yaml.safe_load` đọc được, 17 khoá, `review_class: sensitive`, `windows: required` |
| `doctrine-scan --root .` | rc=0, quét 21 tệp, 0 chỗ chép doctrine |
| Diff `9cfd26f..c049a22` | `10 +, 9 -`, một tệp |

Về khối YAML: tệp không có frontmatter `---` ở đầu. Metadata nằm trong khối ```` ```yaml ```` ở dòng 11–39, và tôi kiểm đúng khối đó. Đây là hình dạng sẵn có của tệp, không phải hồi quy của lượt này.

## 2. Đo thực chứng nhánh (c)

Tôi lấy `packet_loop.py` của nền `c1a0188` và áp nguyên văn thân mã §3.1–§3.3 trong bộ nhớ (`exec`). Không có tệp nào được ghi.

**Tính duy nhất của mỏ neo** (mỗi chuỗi xuất hiện đúng 1 lần trên thân đã vá):
- `'            return {}, True'`
- `if m.group(1) == neo:`
- `if c in mien and mien[c] != ly_do:\n return ({}, True)`
- `for idx_ck, p in enumerate(ds_ck):`
- `raise ValueError(f"comment không phải…")`
- `d["user"].get("login") != CHU_KHO or `
- chuỗi tìm của `mc_tac_gia_bo`
- hai dòng `add_argument(... action="append" ...)`

**Lời gọi trực tiếp `_dong_chu_kho`:**
- `""`, `None` và `[]` đều trả `[]`. Tương thích ngược cho caller đơn đúng như §3.1 (2) khai.
- `[""]` và `("",)` ném `ValueError: đường dẫn comment chủ kho rỗng hoặc sai kiểu`.

**Lời gọi `_doc_mien_cong`:** cả `[""]` lẫn `""` đều trả `({}, False)`. Vậy `MIEN` rỗng và `sai_cu_phap_mien is False`.

**`_dk("K5 P3", …)`:** bắt `ValueError` thành dòng `K5 P3: KHÔNG ĐO ĐƯỢC (ValueError: …)`. Dòng này khớp regex `THIEU` ở §3.5 thành `K5`, và không có Traceback.

**Suy ra kỳ vọng của nhánh (c)** với fixture `them=_DEV`, trong đó `ddr` mặc định xanh (`packet_loop_test.py:9426`):
- `K5` thành THIẾU, vì `k5` gọi `_dong_chu_kho` ngay đầu hàm.
- `K6` thành THIẾU, vì ném `ValueError`.
- `K7` vẫn đạt. `bool([""])` là True nên `_dong_chu_kho` ném, nhánh `except ValueError` đặt `mien=False`, rồi run `ddr` xanh làm K7 đạt.

Kết quả: `rc=12`, `THIEU == {"K5","K6"}`, `MIEN == set()`, `MIEN_THUA == set()`. Khớp đúng A2 #7 (c).

Ca này có răng. Trên nền, `""` cho `[]` nên `THIEU == {"K6"}`. Nếu bản thi công lọc `[""]` về `[]` thì ca đỏ.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Lớp | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| `R3-F1` (P3) | `tuong-thich-gop-comment` | ĐÃ VÁ THẬT | Đã chọn phương án (a). Thay đổi hành vi được khai ở ba nơi nhất quán với nhau: `objective` (dòng 18), §3.1 mục (2) (dòng 92) và ca khóa A2 #7 (c) (dòng 191). Hành vi khai đúng với phép đo ở mục 2. Hai nhận xét nhỏ cũng đã xử lý: §1 dòng 50 có ghi "theo số dòng nền `c1a0188`", và bảng A4 dòng 215–216 dùng double backticks bọc chuỗi có backtick đơn, hiển thị đúng. |

## 3. Quét hồi quy của bản vá 10 dòng

- Cả 8 mỏ neo `m2192_*` và 10 đột biến sẵn có vẫn có `count == 1`, nên tính duy nhất không đổi.
- Số ca vẫn là 10, vì nhánh (c) nằm trong ca #7 và không phải ca mới. Ước lượng kích thước diff không đổi.
- `kiem-dong-wp` với `""` vẫn cho `({}, False)`, tương đương nền. Vế "giống từng byte" ở §3.1 chỉ áp cho "đường dẫn tệp hợp lệ", nên không mâu thuẫn.
- `objective` dùng `''`, còn §3.1 dùng `""`. Hai cách viết tương đương về shell.
- Có một quan sát, không xếp thành finding: bảng A4 ghi "Dòng `8332`/`8378`" theo số dòng nền. Sau khi vá §3.2–§3.3 thì số dòng trôi, nhưng `tim` là chuỗi nguyên văn có `count == 1` và §2 đã định nghĩa bộ đếm theo nền, nên executor không bị dẫn sai.

Kết quả quét: 0 finding mới ở mọi mức P0–P3.

## Bảng lớp

| `class_slug` | Finding lượt 3 | Lượt 4: còn mở | Lượt 4: mới | Ghi chú |
|---|---|---|---|---|
| `tuong-thich-gop-comment` | R3-F1 (P3) | 0 | 0 | ĐÃ VÁ THẬT. Sổ `xet_lai_cach_lam` lượt 3 đã ghi tại `#8262096603`. |
| `dieu-kien-va-dau-ra-ca-comment` | 0 | 0 | 0 | Kỳ vọng nhánh (c) khớp phép đo. |
| `doi-chung-va-do-phu-r1` | 0 | 0 | 0 | Ca (c) phân biệt được nền (`{K6}`) với bản mới (`{K5,K6}`). |
| `moc-do-va-bo-dem` | 0 | 0 | 0 | Mỏ neo `count == 1` đo lại đạt. Số dòng được chú thích theo nền. |
| `pham-vi-ca-test` | 0 | 0 | 0 | Vẫn 10 ca `wp2192_*`. |

Tổng: 0 P0, 0 P1, 0 P2, 0 P3 còn mở.

KET_LUAN: approve

---

## Lượt 3 — `a7eb12a1` (`changes_requested`)

- `run_id`: `a7eb12a1af914950bd4617f9f1191c03` · `ma_thoat: 0` · `stderr_byte: 0` · `stdout_sha256: 0c63ecf2a2449e8e9860d7ffdb60fbcebe4065cbd1f294e13a694a6ed8b0765b`

## Kết quả review độc lập wp2192 r1, lượt 3

Kết luận: còn đúng **một finding mới mức P3**. Bốn finding N1–N4 của lượt 2 đều đã vá thật. Prompt yêu cầu không còn P0–P3 nào mới được approve, nên kết luận là `changes_requested`.

### Định danh và cổng (tự đo)
| Kiểm | Kết quả |
|---|---|
| `HEAD` / `HEAD^{tree}` | `9cfd26fc5bb7…` / `d294263ae7da…` ✓ |
| sha256 `ops/specs/wp2192-r1.md` | `8f462b03…eb11da` ✓ (234 dòng) |
| Số ký tự CR | 0 ✓ |
| `git diff --name-status c1a0188 HEAD` | chỉ `A ops/specs/wp2192-r1.md` ✓ |
| `git diff --check` | rc=0 ✓ |
| `doctrine-scan --root .` | rc=0, quét 21 tệp, 0 chỗ chép doctrine ✓ |

Cách đo: tôi dựng bản nháp hoàn toàn trong bộ nhớ, không ghi tệp nào. Bản nháp áp nguyên văn bốn khối mã của §3.1–§3.3 lên `packet_loop.py@c1a0188`, rồi nạp `MUTANTS` thật từ `packet_loop_test.py` (2421 mục).
- `_moc_khop_sai` trên 2421 đột biến sẵn có, cộng `mc_tac_gia_bo` đã cập nhật và 8 đột biến `m2192_*`: **0 mốc lỗi** (trên nền cũng 0).
- Cả 8 chuỗi `tim` của `m2192_*` khớp đúng 1 chỗ trên bản nháp. Trên nền, 7 chuỗi khớp 0 chỗ; `m2192_mien_p3_khu_trung` khớp 1 vì nó neo một dòng không đổi.
- Cả 10 đột biến sẵn có đều khớp 1 chỗ. Trên bản nháp, `'            return {}, True'` chỉ còn ở dòng 3707, tức dòng 3696 của nền dịch xuống 11 dòng.
- Hai dòng `add_argument` của §3.1 (bỏ 2 dấu cách thụt của Markdown) khớp 1 chỗ mỗi dòng. Thân thay mới của `mc_tac_gia_bo` trùng từng ký tự với khối ở §1.
- Chạy ở mức hàm `_doc_mien_cong` (thay `_doc_json` bằng bản giả), mỗi đột biến làm kết quả đổi đúng như dự kiến:
  - `[A,B]` (mâu thuẫn) → `({}, True)`; dưới `ghi_de` thành `{'K6':'ly do B'}`.
  - `[A,A2]` (lũy đẳng) → `{'K6':'ly do A'}`; dưới `chan_luy_dang` thành `({}, True)`.
  - `[P,Q]` → đủ `{K6,K7,K2,K2b}`; dưới `chi_doc_dau` chỉ còn `{K6,K7}`.
  - Comment sai tác giả ở vị trí 0/1/2 → `({}, False)` cả ba. Dưới `chi_kiem_tac_gia_dau`, vị trí 1 và 2 lọt. Dưới `bo_qua`, `mc_tac_gia_bo` mới và `c1106`, cả ba vị trí lọt.
  - Comment có 2 dòng mâu thuẫn: nền trả `{'K6':'B'}` và `{'K6':'B','K7':'A'}`, khớp hàng đo nền ở §2. Bản nháp trả `({}, True)`.
- Số dòng `rg -n`: tất cả 20 mốc ở §2 và A4.1 khớp, gồm `3661 3680 4182 4184 4188 4190 4211 4213 4242 4587 4629 8332 8378` và `723 9709 10302 10306 10310 10323 10334 11329 12780 12918 21735 21736 21742 21744`.

Phần chưa đo: tôi không chạy lại 10 ca CLI A1–A3 đầu-cuối, vì chỉ đọc và không dựng tệp nháp. Các tập đầu ra A1–A3 được tôi kiểm bằng đọc mã:
- `_dk` bắt `ValueError` (dòng 3622).
- `k5` gọi `_dong_chu_kho` trước `if mo` (dòng 4184).
- `_doc_json` gọi `_die` ngoài `_dk` ở dòng 4242 và 4629.
- Định dạng dòng `MIỄN`, `MIỄN-THỪA` và `MIEN_SAI_CU_PHAP` trong `_ap_mien`.

Với bộ đọc ở §3.5, các tập trên nhất quán với mã.

## ĐỐI CHIẾU LƯỢT TRƯỚC
| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| N1 | `doi-chung-va-do-phu-r1` | **ĐÃ VÁ THẬT** | §3.3 dùng `return ({}, True)`. `mc_sai_khong_chan` khớp đúng 1 chỗ trên bản nháp (dòng 3707). Đủ 10 đột biến sẵn có được liệt kê ở §1 và A4.4. `_moc_khop_sai` = 0 lỗi trên 2421+8. |
| N2 | `doi-chung-va-do-phu-r1` | **ĐÃ VÁ THẬT** | (a) A4.2 giao việc đếm mốc cho ca 723; không ca `wp2192_*` nào tự đếm `count`. (b) Thân §3.2–§3.3 nguyên văn, thụt 16/20 dấu cách, dùng `continue`. Cả 8 `tim` khớp 1 chỗ trên bản nháp. |
| N3 | `dieu-kien-va-dau-ra-ca-comment` | **ĐÃ VÁ THẬT** | §3.4 nêu quan hệ K2b–K2, `_DEV` và `phu["K2b"]="K2"`. A1 #3 có `MIEN=={K2,K2b}`. A2 #5 có `{K5,K6,K7}`, khớp vì dòng 4184 chạy trước `if mo` và `_dk` bắt ValueError. D4 dùng `ls.get("lease_until")`, khớp mã. §3.5 đọc `stderr` thô. Mỗi ca A1–A3 có đúng một đáp án. |
| N4 | `moc-do-va-bo-dem` | **ĐÃ VÁ THẬT** | Cả 20 mốc dòng khớp `rg -n` (liệt kê ở trên). |

## Finding mới

**R3-F1**, class `tuong-thich-gop-comment` (mở lại), mức **P3**

Cơ chế: §3.2 xử lý chuỗi rỗng khác nhau tùy kiểu đầu vào. `_dong_chu_kho("")` trả `[]`, nhưng `_dong_chu_kho([""])` ném `ValueError("đường dẫn comment chủ kho rỗng hoặc sai kiểu")`. Sau khi đổi sang `action="append"`, lệnh `--chu-kho-comment ""` cho ra `[""]`. Nền coi `""` là "không có comment" (`not duong`).

Bằng chứng đo trong bộ nhớ:
- Nền: `_dong_chu_kho('') → []`.
- Bản nháp: `_dong_chu_kho('') → []` nhưng `_dong_chu_kho(['']) → ValueError`.
- Hệ quả ở `kiem-merge`:
  - K5 thành `THIẾU K5 … KHÔNG ĐO ĐƯỢC (ValueError…)` ngay cả khi `mo` rỗng, vì dòng 4184 chạy trước `if mo` và `_dk` bắt lỗi ở dòng 3622. Nền thì đạt.
  - K6 thành THIẾU khi loại Windows là `required`/`unknown`, kể cả khi có `--windows-json` hợp lệ.
  - Lệnh có thể từ `rc=0` thành `rc=12`.
- `_doc_mien_cong` và K7 cho kết quả giống nền.

Điều này mâu thuẫn với ba chỗ:
- `objective`: các thay đổi fail-closed được liệt kê chỉ gồm mâu thuẫn, sai tác giả và hỏng cú pháp.
- §3.1: truyền 1 lần thì "giống từng byte so với nền".
- Không ca A1–A4 nào khóa hành vi này.

Mức P3 vì hướng đổi là fail-closed, và không caller thật nào truyền chuỗi rỗng: `kiem_dong_wp_gate.py:763` chỉ truyền khi `mien` khác rỗng, còn 3 chỗ trong test chỉ truyền khi có comment. Dù vậy, đây là một thay đổi hành vi của cổng `sensitive` mà đặc tả không khai.

Dữ liệu git: hành vi này có từ bản nháp đầu `9c36640`. Nó không do bản vá N2 sinh ra; hai lượt trước bỏ sót.

Cách vá, chọn một trong hai:
- **(a)** Khai rõ trong `objective` và §3.1 rằng `--chu-kho-comment ""` nay bị chặn fail-closed (K5/K6 THIẾU), rồi thêm một nhánh vào A2 #7 để khóa: `rc=12`, `THIEU ⊇ {K5,K6}`, `MIEN==set()`.
- **(b)** Cho `[""]` xử lý giống `""` để bảo toàn nền.

Nếu chọn (b) thì đừng làm hỏng bất biến all-or-nothing của `["", c1]`.

Theo `ADR-0068` Q1 mục 7, lớp này đã quá ngưỡng ba lượt, nên khi vá phải ghi sổ `xet_lai_cach_lam`.

### Nhận xét, không tính finding
- §1 dòng 50 ghi "dòng `3696`" theo số dòng của nền. Trên bản sau vá, dòng đó là 3707. Nên ghi rõ "(số dòng nền)".
- Ở bảng A4, `tim` của `m2192_km_bo_append` và `m2192_mdw_bo_append` chứa dấu backtick nằm trong một code span, nên bảng hiển thị bị vỡ. Bản đúng từng ký tự là khối fenced ở §3.1; nên trỏ về đó.
- Khi cấp lease cần lưu ý: §2 ghi `packet_loop_test.py` đang bị `wp2195-r3-g1-google_antigravity` giữ.

## Bảng lớp
| class_slug | Trạng thái lượt 3 | Finding |
|---|---|---|
| `tuong-thich-gop-comment` | **MỞ LẠI** (đã đóng ở lượt 2) | R3-F1 (P3) |
| `pham-vi-ca-test` | đóng (lượt 2), không tái xuất | — |
| `doi-chung-va-do-phu-r1` | **đóng** | N1, N2 đã vá thật |
| `dieu-kien-va-dau-ra-ca-comment` | **đóng** | N3 đã vá thật |
| `moc-do-va-bo-dem` | **đóng** | N4 đã vá thật |

Tổng finding mở: 0 P0 · 0 P1 · 0 P2 · 1 P3.

KET_LUAN: changes_requested

---

## Lượt 2 — `83ca84ae` (`changes_requested`)

- `run_id`: `83ca84aecee14ae4858eb31b2a8f5992` · `ma_thoat: 0` · `stderr_byte: 0` · `stdout_sha256: 82936b799389a4692f08d4711c57a398a7c2fbc5db8a4ec3b7ec673ba4539571`

## Đo xác minh trên cây (nhiệm vụ 1–2)

| Phép đo | Kết quả |
|---|---|
| `HEAD` / `HEAD^{tree}` | `26b539b75bad…` / `f7132fb286cc…` — khớp |
| `sha256 ops/specs/wp2192-r1.md` | `3c38038b…065de` — khớp; số ký tự CR = `0` |
| `git diff --name-status c1a0188 HEAD` | đúng một dòng `A ops/specs/wp2192-r1.md` |
| `git diff --check` | rc=0 |
| `doctrine-scan --root .` | rc=0, "sạch — 21 tệp, 0 chỗ" |
| `wc -l`: `packet_loop.py` / `_test.py` / `kiem_dong_wp_gate.py` | `8446` / `23632` / `848` — khớp §2 |
| Số dòng `rg -n` ở §2 (3661, 3680, 4182/4184, 4188/4190, 4211/4213, 4242, 4587/4629, 8332, 8378) | khớp cả 13 |
| 8 đột biến ở §2 (9709…21744) | khớp số dòng `rg` |
| `_controls1187` / `_controls1174` / `doi_chung =` (A4.1) | đặc tả ghi `11333` / `12784` / `12922`. `rg -n` cho `11329` / `12780` / `12918`. `str.splitlines()` cho `11333` / `12784` / `12922` (23636 dòng so với 23632 dấu LF) |

Có thêm một ca sẵn có liên quan trực tiếp: `case_moc_dot_bien_phai_khop_DUNG_MOT_CHO` (`packet_loop_test.py:723`, dùng `_moc_khop_sai` ở dòng 709). Ca này đòi `than.count(t) == 1` cho MỌI đột biến trong `MUTANTS`, và đọc trên `c.script`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Lớp | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F1 | `doi-chung-va-do-phu-r1` | **VÁ HỜ** | Phần chính đã vá: thân thay mới của `mc_tac_gia_bo` (§1) đọc được `list`/`tuple`, giữ nguyên chuỗi tìm (khớp `21742`), có đòi `GIET`. Nhưng vế "các đột biến sẵn có khác không bị ảnh hưởng" vẫn sai, xem N1: `mc_sai_khong_chan` (`21738`) bị ảnh hưởng mà không có trong danh sách 8. |
| F2 | `tuong-thich-gop-comment` | **ĐÃ VÁ THẬT** | §3.1 nay chỉ hứa "giống từng byte" khi không có mâu thuẫn, và nêu tường minh thay đổi hành vi cho 1 comment. Ca khoá A3 #8 có cả hai biến thể (a) và (b). Khớp phép đo nền ở §2 (`{'K6': 'B'}`). |
| F3 | `doi-chung-va-do-phu-r1` | **ĐÃ VÁ THẬT** (phần nội dung) | A4.1 có `_controls2192` nối vào `doi_chung`, đúng khuôn `_controls1187`/`_controls1174` (cả hai trả `tuple`, cộng được). Số dòng `12922` sai, tính vào F6. |
| F4 | `doi-chung-va-do-phu-r1` | **VÁ SINH LỖI MỚI** | Mỏ neo nguyên dòng kèm `help=` khớp nguyên văn dòng 8332/8378, nên sẽ duy nhất. Nhưng phép kiểm `count == 1` mới được đặt vào `wp2192_mot_comment_tuong_thich`, mà ca này lại là đối chứng của chính những đột biến xoá mỏ neo ấy. Xem N2. |
| F5 | `dieu-kien-va-dau-ra-ca-comment` | **VÁ HỜ** | Đã thêm tiền điều kiện K5/K7, định nghĩa `MIỄN`/`MIỄN-THỪA`, và ngoại lệ A2 #7. A2 #7 khớp mã: `_doc_json:3051` gọi `_die(rc, "KHÔNG ĐO ĐƯỢC: …")` ở dòng 4242/4629, trước mọi `_dk`. Nhưng tập đầu ra vẫn chưa chính xác và có chỗ tự mâu thuẫn, xem N3. |
| F6 | `moc-do-va-bo-dem` | **VÁ HỜ** | Bảng §2 đã theo `wc -l`/`rg -n` và khớp hết. Nhưng A4.1 vẫn dùng bộ đếm `splitlines()` (`11333`/`12784`/`12922` so với `rg` `11329`/`12780`/`12918`), trái với câu "một bộ đếm duy nhất" ở §2. Xem N4. |
| F7 | `pham-vi-ca-test` | **ĐÃ VÁ THẬT** | A1 #1 ghi rõ không kiểm `git diff` trong unit test; việc ấy chỉ còn ở T1 §5. |

## Finding mới (nhiệm vụ 4)

**N1 — `doi-chung-va-do-phu-r1` — P2 — đột biến sẵn có `mc_sai_khong_chan` sẽ mất tính duy nhất của mỏ neo**
- Cơ chế: chuỗi tìm của `mc_sai_khong_chan` (`packet_loop_test.py:21738`) là `'            return {}, True'` (12 dấu cách). Hiện nó chỉ khớp một chỗ, `packet_loop.py:3696`. Khối chặn mâu thuẫn ở §3.3 thêm một dòng `return {}, True` thụt sâu hơn, nên chuỗi 12 dấu cách trở thành chuỗi con của dòng mới.
- Bằng chứng: tôi dựng thử thân mới trong bộ nhớ. Cả dạng lồng theo đoạn mã §3.3 lẫn dạng khớp thụt lề bảng A4 đều cho `count('            return {}, True') == 2`. Vì vậy `moc_dot_bien_phai_khop_DUNG_MOT_CHO` sẽ ĐỎ.
- Hệ quả: A4.4 hứa "giữ xanh toàn bộ" là sai. §1 phải liệt kê `mc_sai_khong_chan` là đột biến bắt buộc đổi mỏ neo (kèm thân mới và đòi `GIET` trên `mc_mot_dong_hong`, `mc_gach_noi`). Bảng 8 đột biến cũng nên quét lại cả họ `mc_*` chạm `_doc_mien_cong`, vì `mc_bo_neo` (`        if m.group(1) == neo:`) cũng phụ thuộc hình dạng mã sẽ viết.

**N2 — `doi-chung-va-do-phu-r1` — P2 — phép kiểm `count == 1` ở A4.2 tự giết đối chứng, và đoạn mã §3.3 mâu thuẫn với mỏ neo A4**
- (a) A4.2 đề xuất đặt phép kiểm `than.count(tim) == 1` cho mọi `m2192_*` vào `wp2192_mot_comment_tuong_thich`. Ca này lại là đối chứng dương của `m2192_km_bo_append`, `m2192_mdw_bo_append` và `m2192_chi_doc_dau`. Giàn gọi `chay_suite(mut, …)` (dòng 12919), nên `c.script` là bản đã đột biến. Ở bản đó `tim` của chính đột biến không còn (count = 0), nên đối chứng ĐỎ và giàn chấm "giết oan đối chứng". Phép kiểm này cũng trùng với `moc_dot_bien_phai_khop_DUNG_MOT_CHO` đã có. Nên bỏ A4.2, hoặc buộc nó đọc tệp canonical và không dùng làm đối chứng.
- (b) Đoạn mã §3.3 lồng `for c in ma:` → `if c in hop_le:` → `if c in mien and …`. Với cấu trúc hiện có (`for x` → `if m.group(1) == neo`), dòng `if c in mien` nằm ở 20 dấu cách. Bảng A4 neo ở 16/20. Đo thử dạng lồng: `count(tim m2192_mien_cong_*) == 0`. Đặc tả cần ghi nguyên văn thân mới, ví dụ thay `if c in hop_le:` bằng một câu chặn sớm kiểu `if c not in hop_le: continue`, để mỏ neo khớp.

**N3 — `dieu-kien-va-dau-ra-ca-comment` — P2 — tập `THIEU`/`MIEN` dự kiến bỏ sót K2b và có nhánh không thể xảy ra**
- Mã: `K2b` chỉ chạy khi `"K2" in dat` (4297). Nếu không, nó vào `phu` và `_ap_mien` (3707) thêm dòng `K2b: không chạy vì K2 không đạt` hễ có `mien` hoặc `sai`. Fixture hiện có cũng cho thấy làm ĐỎ K7 (`_KHONG_DD`, không có run `ci-dot-bien-du`) thì kéo theo K2b: `_MC_BAO["K7"] = "K7,K2b"` (21264), và K2b ở lớp `che_do_dich` gọi `k7_run`, nơi dòng miễn không thay được (4285–4286). Chính A1 #2 của đặc tả cũng ghi "thiếu G5/M9 cho `K2b` & `K7`".
- Mâu thuẫn:
  - A2 #5, A2 #6 (nhánh `mien_cong` và nhánh `full_mutant_audit`) và A3 #8 dùng cùng fixture "diff chạm `packet_loop.py`, không truyền `--dot-bien-du-runs`" với K2 đạt, nhưng đòi `THIEU == {"K6","K7"}` / `{"K7"}`. Theo mã, `K2b` cũng sẽ ĐỎ.
  - A1 #3 cho hai đáp án ("`{K2}` hoặc `{K2,K2b}`", "K2b đạt"). Khi K2 đỏ thì K2b không thể "đạt". Nếu chỉ miễn K2 thì dòng phụ thuộc K2b vào `THIẾU`, nên `rc=12` chứ không phải `0`.
- Cần chốt một đáp án cho mỗi ca, và nêu K2b như một mốc ĐỎ (hoặc mốc phụ thuộc) của fixture.

**N4 — `moc-do-va-bo-dem` — P3 — số dòng A4.1 lệch bộ đếm §2.** Phải sửa: `_controls1187` `11329`, `_controls1174` `12780`, `doi_chung` `12918`.

## Bảng lớp

| class_slug | Lượt 1 | Lượt 2 (này) | Trạng thái |
|---|---|---|---|
| `tuong-thich-gop-comment` | F2 | — | đóng (ĐÃ VÁ THẬT) |
| `pham-vi-ca-test` | F7 | — | đóng (ĐÃ VÁ THẬT) |
| `doi-chung-va-do-phu-r1` | F1, F3, F4 | N1 (P2), N2 (P2); F1 vá hờ, F4 vá sinh lỗi mới | **mở** — lần xuất hiện thứ 4 |
| `dieu-kien-va-dau-ra-ca-comment` | F5 | N3 (P2); F5 vá hờ | **mở** — lần thứ 4 |
| `moc-do-va-bo-dem` | F6 | N4 (P3); F6 vá hờ | **mở** — lần thứ 4 |

Ba lớp kế thừa xuất hiện thêm lần nữa sau khi đã ghi sổ `xet_lai_cach_lam` (`#8261228773`). Theo `ADR-0068` Q1 mục 7, phiên điều phối nên xét lại cách soạn, chứ không vá tiếp từng biểu hiện. Ví dụ: ghi thân mã mới nguyên văn trong đặc tả, rồi sinh mọi số dòng, mỏ neo và tập đầu ra bằng một lượt chạy thật trên bản nháp mã thay vì suy từ đọc mã.

Tôi chỉ đọc. Không sửa hay tạo tệp nào trong kho, không chạy suite. N1 và N2(b) đo bằng mô phỏng chuỗi trong bộ nhớ. N3 suy từ mã và fixture hiện có, chưa chạy CLI.

KET_LUAN: changes_requested

---

## Lượt 1 — `84aace54` (`changes_requested`)

- `run_id`: `84aace54812c43f79398db0d4dd5237b` · `ma_thoat: 0` · `stderr_byte: 0` · `stdout_sha256: d61f954dd713d9a131c8b9411686ed61b21e6deb1e6702b72b9e702016a43178`

# Review đặc tả `wp2192 r1`, lượt 1: 7 finding (1 P1, 3 P2, 3 P3)

Kết luận là `changes_requested`. Lỗi nặng nhất (F1): sau khi đổi sang `action="append"`, đột biến sẵn có `mc_tac_gia_bo` sẽ sập vì `TypeError` chứ không còn chết vì bỏ kiểm tác giả. Như vậy tiêu chí "giữ xanh 4 đột biến sẵn có" ở §4 không thể đạt nếu làm đúng theo chữ của đặc tả.

## 1. Định danh và trạng thái cây (đạt)
| Mục | Kết quả đo |
|---|---|
| `HEAD` | `9c3664076234a4038ffb058d211d1edc86d67d69`, khớp |
| `HEAD^{tree}` | `08b87fe89a15aa1294f7d78fa3b607b2ad6629a4`, khớp |
| sha256 `ops/specs/wp2192-r1.md` | `d5fd2146…128904`, khớp; 0 ký tự `\r`; 179 dòng |
| `git diff --name-status c1a0188 HEAD` | chỉ có `A ops/specs/wp2192-r1.md` |
| `git diff --check c1a0188 HEAD` | rc=0 |
| `doctrine-scan --root .` | rc=0, quét 21 tệp, 0 chỗ chép doctrine |
| Cây làm việc trước và sau review | sạch; chỉ còn các mục đã nằm trong ignore từ trước, tôi không tạo mục nào |
| Ghi chú | `origin/master` cục bộ đã tiến lên `a1d97f0`. `c1a0188` là tổ tiên của nó, và từ `c1a0188` tới đó 3 tệp mục tiêu không đổi byte nào. Các phép đo nền vẫn dùng được. |

## 2. Đối chiếu số dòng, tên hàm và mỏ neo
- **Khớp:** `_dong_chu_kho` 3661, `_doc_mien_cong` 3680, `k5` 4184, `k6` 4190 (spec viết 4190, mã là `def k6(spec)` ở 4188, dòng 4190 là `dong = _dong_chu_kho…`), `k7` 4213, lời gọi ở 4242, `cmd_kiem_dong_wp` 4629, argparse 8332/8378.
- **Bốn đột biến:** `m9_mien_strip` 10302, `m9_mien_tien_to_sha` 10306, `mc_tac_gia_bo` 21742, `mc_mdw_khong_mien` 21744, đều khớp.
- **36 ca `mc_*`/`mdw_*`:** khớp (đếm bằng cách import `CASES`).
- **Kích thước tệp:** `packet_loop.py` 8446 và `kiem_dong_wp_gate.py` 848 khớp. `packet_loop_test.py` thì đếm theo `\n` ra 23632, chỉ có `splitlines()` mới ra 23636 như spec ghi (xem F6).
- **Hành vi nền** `TypeError` khi truyền list vào: tôi đã tái hiện được.
- **Định dạng §3.5:** khớp mã thật.
  - Dòng thiếu in dạng `"  THIẾU  {x}"`. Dòng D2b mở đầu bằng `"D2b "` (dòng 4337).
  - Dòng miễn in dạng `"  MIỄN  {d} (chủ kho: …)"` và `"  MIỄN-THỪA  {ma}"`.
  - Dòng lỗi cú pháp là `"  THIẾU  MIỄN: dòng mien_cong sai cú pháp"`.
  - Regex tách được `D2`/`D2b` và `K2`/`K2b`. Regex `MIỄN` không bắt nhầm `MIỄN-THỪA`/`MIỄN-HỆ-QUẢ`.
- **K6 và K7 ở §3.4:** khớp mã (`chot_can in dong and chot_khong_can in dong`; `tho=True`; `except ValueError: mien = False`).

## 3. Các finding

**F1 · `doi-chung-va-do-phu-r1` · P1: đột biến sẵn có `mc_tac_gia_bo` mất nghĩa sau khi đổi sang `append`**
- **Vị trí:** §1 (gạch đầu dòng "Không thay đổi các đường gọi…"), §3.3 mục 1, §4 dòng cuối A4. Đột biến ở `packet_loop_test.py:21742`.
- **Cơ chế:**
  - Thân thay thế của đột biến là `_doc_json(duong, RC_GATE)[0]["body"].splitlines()`.
  - Sau vá, `duong` là `["c.json"]`, và `_doc_json` gặp list thì ném `TypeError`. Tôi đã đo: `TypeError argument should be a str or an os.PathLike object … not 'list'`.
  - `_doc_json` chỉ bắt `OSError`/`ValueError`/`RecursionError`, và khối `except ValueError` trong `_doc_mien_cong` cũng không bắt `TypeError`.
  - Lời gọi ở dòng 4242 nằm ngoài `_dk`, nên CLI in traceback. `_c1106_ca` thấy banner thì ném `CliSapDo`, tức hai ca `mc_sai_tac_gia`/`mdw_sai_tac_gia` bị chấm là TÍN DỤNG GIẢ và giàn báo ĐỎ.
  - Đặc tả chỉ giữ chuỗi mỏ neo; nó không giữ ý nghĩa của đột biến. "Giữ xanh 4 đột biến sẵn có" vì thế mâu thuẫn với chính hợp đồng `append`.
- **Hướng sửa:** cho phép và bắt buộc cập nhật thân thay thế của `mc_tac_gia_bo` sang bản hiểu list, vẫn chỉ bỏ kiểm tác giả. Ví dụ: `[y.strip() for p in (duong if isinstance(duong, list) else [duong]) for y in _doc_json(p, RC_GATE)[0]["body"].splitlines()]`. Kèm yêu cầu xác nhận đột biến được xếp `GIET` chứ không phải `TIN_DUNG_GIA`. Rà lại cả 3 đột biến còn lại theo cùng tiêu chí. Hai đột biến `m9_*` và `mc_mdw_khong_mien` không bị ảnh hưởng, nhưng spec nên ghi rõ điều đó.

**F2 · `tuong-thich-gop-comment` · P2: chặn mâu thuẫn làm đổi hành vi ngay cả khi chỉ có 1 comment**
- **Vị trí:** §3.1 ("1 comment … giống từng byte") đối chiếu với §3.3 ("Chặn mâu thuẫn giữa các dòng / giữa các comment").
- **Bằng chứng tôi đo trên nền:**
  - Một comment có `mien_cong: H K6 — ly do A` và `mien_cong: H K6 — ly do B` ⇒ `({'K6': 'ly do B'}, False)`, tức dòng sau thắng.
  - Một comment có `K6,K7 — A` và `K6 — B` ⇒ `({'K6': 'B', 'K7': 'A'}, False)`.
  - Theo hợp đồng mới, cả hai ca đều ra `({}, True)` và rc=12.
  - Chưa có ca `mc_*` nào phủ trường hợp này, nên thay đổi sẽ lọt mà không ai thấy.
- **Hướng sửa:** chọn một trong hai cách, rồi thêm ca khoá:
  - (a) Khai thẳng đây là thay đổi hành vi có chủ đích cho cả 1 comment, sửa lại câu "giống từng byte" ở §3.1, và thêm ca `wp2192_mot_comment_mau_thuan`.
  - (b) Chỉ chặn mâu thuẫn giữa các comment, giữ luật dòng sau thắng trong cùng một comment.

**F3 · `doi-chung-va-do-phu-r1` · P2: cột "Ca đối chứng dương" ở A4 không biểu diễn được trong kiến trúc `MUTANTS`**
- **Vị trí:** bảng A4.
- **Cơ chế:**
  - Mỗi mục trong `MUTANTS` chỉ là bộ ba `(tim, thay, phai_chet)`.
  - Giàn #2181 (`packet_loop_test.py` ~12917) tự tính đối chứng bằng `_doi_chung_khac_ho(phai_chet) + _controls1187 + _controls1174`. Với ca `wp2192_*` (không thuộc họ doctrine), kết quả là `DOI_CHUNG_DOCTRINE`.
  - Các đối chứng cùng họ mà spec ghi (`wp2192_mot_comment_tuong_thich`, …) sẽ không được chạy và không được chấm. Nếu bị nhét vào `phai_chet` thì lại bị đòi phải ĐỎ.
  - Câu "0 vắng đích/đối chứng" vì thế không đo được những gì bảng khai.
- **Hướng sửa:** thêm `_controls2192(ten_mut, phai_chet)` theo khuôn `_controls1187`/`_controls1174` và nối vào biểu thức `doi_chung`. Tệp test nằm trong write set nên làm được. Nếu không thì bỏ cột này và nói rõ đối chứng là `DOI_CHUNG_DOCTRINE`.

**F4 · `doi-chung-va-do-phu-r1` · P3: mỏ neo đột biến chưa được khoá nguyên văn**
- `action="append"` đã xuất hiện **14** lần trong `packet_loop.py`. `_phan_loai_dot_bien` chỉ kiểm `t in than`, không kiểm duy nhất, và phép thay chỉ thay chỗ đầu tiên (`replace(…, 1)`).
- Mỏ neo trần của `m2192_km_bo_append`/`m2192_mdw_bo_append` vì thế sẽ trúng nhầm một cờ khác. Các mỏ neo "duyệt hết `ds`" và "`idx == 0`" chỉ là mô tả bằng lời.
- **Hướng sửa:** đòi mỏ neo là nguyên dòng, chứa cả `help=` của đúng cờ, và chỉ được xuất hiện đúng 1 lần; thêm một assert kiểm số lần xuất hiện.

**F5 · `dieu-kien-va-dau-ra-ca-comment` · P2: tiền điều kiện và đầu ra của các ca comment bị khai thiếu hoặc sai**
- **(a) Câu về K5 ở §3.4 sai nếu đọc như điều kiện vô điều kiện.** `len(mien) != 1` chỉ chặn khi `mo` khác rỗng (`if mo and …`), và K5 chỉ chạy khi `"K3" in dat or "K3" in mien`. Giá trị trong `mien_p3` còn phải bằng đúng `mo`, ví dụ cần `--p3-offline p1`. Các ca A1 #3, A2 #6 (`mien_p3: <H7>`) và A3 #9 đều không nêu những tiền điều kiện này.
- **(b) Ca `full_mutant_audit: <H7>` ở A2 #6** chỉ ra `THIẾU K7` khi `_cham_m9` đúng và không có `--dot-bien-du-runs`/`--dot-bien-du-jobs`. Spec chưa nêu.
- **(c) "MIỄN chứa {K2,K2b,K6,K7}" ở A1 #2** đòi cả bốn mốc phải thật sự ĐỎ trong fixture; nếu mốc nào tự đạt thì nó ra `MIỄN-THỪA`. Spec chưa định nghĩa "tập MIỄN" có gồm `MIỄN-THỪA` hay không.
- **(d) A2 #7 (JSON hỏng):** lỗi xảy ra trong `_doc_json` ở dòng 4242, ngoài `_dk`. Kết quả là `_die` in đúng một dòng `KHÔNG ĐO ĐƯỢC: …` rồi thoát rc=12, không có dòng `THIẾU`/`MIỄN` nào. Điều này trái với yêu cầu ở §3.5 là "mỗi ca khẳng định tập THIẾU".
- **Hướng sửa:** mỗi ca ghi rõ ba thứ: fixture làm ĐỎ những mốc nào, cờ phụ cần truyền (`--p3-offline`, …), và tập `THIẾU`/`MIỄN`/`MIỄN-THỪA` kỳ vọng chính xác. Riêng ca JSON hỏng thì ghi dòng `stderr` kỳ vọng.

**F6 · `moc-do-va-bo-dem` · P3: số dòng ở §2 dùng bộ đếm không được khai**
- §2 ghi `packet_loop_test.py: 23636` và gọi là "Đếm dòng UTF-8". Đếm theo `\n` (cách `wc -l` và `rg -n` dùng) ra **23632**. Chỉ `str.splitlines()` mới ra 23636, vì nó tách thêm U+2028/`\f`/….
- Các số dòng của mỏ neo trong cùng bảng lại đo bằng `rg`, tức đếm theo `\n`. Một bảng đang dùng hai bộ đếm.
- **Hướng sửa:** ghi rõ lệnh đếm, hoặc thống nhất về `wc -l` (23632).

**F7 · `pham-vi-ca-test` · P3: A1 #1 đặt việc kiểm `git diff` vào trong một ca `CASES`**
- A1 #1 đòi một ca trong `CASES` tự xác nhận `ops/kiem_dong_wp_gate.py` không đổi so với base. Ca test không biết base, và sẽ đỏ oan sau mọi lần sửa hợp lệ về sau.
- Phép kiểm này đã có ở T1 §5 (`git diff --name-only`).
- **Hướng sửa:** bỏ khỏi ca, chỉ giữ ở T1.

## 4. Bảng lớp
| class_slug | Kế thừa? | Số lần xuất hiện trước lượt này | Finding lượt 1 | Ghi chú |
|---|---|---|---|---|
| `tuong-thich-gop-comment` | có | 2 | F2 (P2) | Lần thứ 3 ⇒ chạm điều kiện "một lớp ở ba lượt review" của `ADR-0068` Q1 mục 7: dừng vá, xét lại cách làm, ghi sổ `xet_lai_cach_lam` |
| `dieu-kien-va-dau-ra-ca-comment` | có | 2 | F5 (P2) | Lần thứ 3, như trên |
| `doi-chung-va-do-phu-r1` | có | 2 | F1 (P1), F3 (P2), F4 (P3) | Lần thứ 3, như trên |
| `moc-do-va-bo-dem` | có | 2 | F6 (P3) | Lần thứ 3, như trên |
| `pham-vi-ca-test` | mới | 0 | F7 (P3) | — |

Lưu ý cho phiên điều phối: cả 4 lớp kế thừa đều xuất hiện lại ở lượt này. Theo `ADR-0068` Q1 mục 7 và PROTOCOL §12, bước tiếp theo là xét lại cách làm, không phải vá tiếp. Tôi chỉ đọc nên không ghi sổ; việc ghi `xet_lai_cach_lam` thuộc về phiên điều phối.

**Tổng:** 1 P1, 3 P2, 3 P3. Còn P1/P2 mở nên không approve được.

KET_LUAN: changes_requested
