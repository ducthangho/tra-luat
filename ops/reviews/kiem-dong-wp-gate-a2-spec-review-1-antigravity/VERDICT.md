Đang chờ script kiểm chứng chỉ đọc (`verify_a2.py`) đo xong toàn bộ 1.547 ref cục bộ và đối chiếu các số liệu mục 1, mục 6.1 của đặc tả [kiem-dong-wp-gate-a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md).
Đang chờ script kiểm chứng sâu (`verify_a2_deep.py`) hoàn tất kiểm tra các trường hợp biên `#1674`, `#1595`, `#1466`, `#1695`, `#1788`, `#1899`, 4 blob có `<<`, 13 blob lỗi `_yaml_cay` không phải anchor và 26 bia mộ xuyên Issue trên mirror cục bộ.
Đang chờ `verify_a2_quick.py` hoàn tất kiểm tra 34 tag chú thích, các blob mốc `#1547/#1578/#1695/#1788/#1446/#1852/#1462/#1236/#1473/#1819` và 13 trường hợp `da_bi_thay_the`.
Đang chờ `verify_a2_ablation.py` hoàn tất đối chiếu số Issue đổi kết quả khi tắt luật *bản sau* và *bia mộ*.
## Biên bản Review ĐẶC TẢ — Lượt 1 ([kiem-dong-wp-gate-a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md))

### 0. Preflight, định danh & bằng chứng tự đo (chỉ đọc)

- **Đối tượng review:** [kiem-dong-wp-gate-a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md) (367 dòng, 43.283 byte, LF thuần, `crlf=False`) — packet `KIEM-DONG-WP-GATE-A2` (`kiem-dong-wp-gate-a2`, `revision: 1`, Issue `#1879`).
- **Exact `reviewed_sha`:** `f6792f293fc998e84e5ff79789dfb6995b39765f`
- **Exact `HEAD^{tree}`:** `f4c747f61f8b903db74ddf725c9cff695d7f7671`
- **SHA-256 đặc tả:** `293909b8a673ed1775e46ecfe79d216102930433147c04a9692d0c2da5a38bdc`
- **`continuation_base`:** `679d621a0f2a48bc47a15afc313e052aace76070` (tổ tiên của `HEAD`, `rc=0`; khớp `refs/remotes/origin/master` trong mirror cục bộ).
- **Trạng thái worktree đầu/cuối:** sạch (`## HEAD (no branch)`, không tệp nào đổi; script dò chỉ nằm trong thư mục scratch ngoài repo).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `model` (cấu hình phiên): `Gemini Helium (XHigh)`, `serving_model`/`serving_effort`: `KHONG_DO_DUOC` (`ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, sandbox không mạng.
- **Phân loại Windows (`ADR-0060` M3, đúng thứ tự):** (1) không phải PR làn lưu trữ M8 → xét tiếp; (2) đặc tả khai `windows: required` (và mã A2 dự kiến chạm `ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_gate_test.py` dùng `subprocess`/`os.name`) ⇒ **`required`**.
- **Lưu ý `nang_tran` (`ADR-0053`):** khối `nang_tran` mục 7 (**3 tệp / 890 dòng thêm**, tệp 1–2 ≤ 500, tệp 3 ≤ 390; thực tế tệp 3 = **367 dòng**) **CHƯA được chủ kho duyệt** (`E2`, chặn cấp lease; không phải lỗi đặc tả).

| nhóm | phép kiểm / lệnh | rc | kết quả / bằng chứng dương |
|---|---|---:|---|
| `passed` | `python -B .claude/dev/packet_loop.py adr-song --root .` | `0` | `sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])` |
| `passed` | `python -B .claude/dev/packet_loop.py doctrine-scan --root .` | `0` | `sạch — đã quét 20 tệp, 0 chỗ chép doctrine` |
| `passed` | `_spec_merge` + `_che_khong_render` trên `f6792f29` | `0` | `PASS, len= 43283`, `errs: []` |
| `passed` | `lease_publish._tinh_lop_tu_write_set` trên 3 đường dẫn mục 3 | `0` | `sensitive` (cả bộ và từng tệp) |
| `passed` | Ba OID đầu tệp (`ADR-0055`, `0053`, `0060`) + `--is-shallow-repository` + `continuation_base` | `0` | cả ba `at_oid=0`, `at_p1=128`, `p1_type=commit`, `in_fp_679d621=True`; `is_shallow=false`; `679d621` là tổ tiên `HEAD` (`rc=0`) |
| `passed` | Đối chiếu A1 tại `679d621`, `ci_dang_ky_test.py`, `a1-r2` (`e6971a85`) | `0` | `numstat`: `1/0` `ci_dang_ky_test.py`, `654/0` `kiem_dong_wp_gate.py`, `894/0` `kiem_dong_wp_gate_test.py`; `MOI` dòng 89; `28` `rkdw_*`, `205` `DOT_BIEN`, `9` `TU_KIEM`, `SO_DOT_BIEN = 205`, `QL_thieu_lease_la_10` có 1 chỗ; `a1-r2` sha256 `2bbfde35…cd19`; `N1–N12` có **77** tên đột biến duy nhất (`205 - 1 + 77 = 281`, `28 + 12 = 40`, `40 + 281 = 321` ID) |
| `passed` (mirror cục bộ) | Quét toàn bộ **1.547** ref cục bộ (`518` nhánh + `1.029` tag `luu-tru/*`), **719** cây `ops/leases`, **1.525** blob `.yaml` + chạy mẫu Q3.2–Q3.10 trong bộ nhớ | `0` | Khớp R\* cộng đúng **2 nhánh mới hơn** (`ops/dkmt-may-tat` `9c6bece4` lúc `20:45:55Z` #1895 và `ops/kiem-dong-wp-gate-a2-spec-r1` `f6792f29` lúc `21:04:56Z`): `1.547/1.547` commit (`1.513` commit + `34` tag chú thích); `ops/leases` `1.500` cây / `47` vắng / `0` khác; mọi mục mode `100644`, `0` symlink, `0` thư mục con, `0` `.yml`, `0` blob ở ≥2 đường dẫn; `_yaml_cay` bác **89 = 76 neo + 13 khoá trùng/không chuỗi** (bác `478c6b2c` của `#1578` với `YAML có anchor/alias`); `18` Issue có neo (`10` cuối + `8` chỉ cũ); `packet_issue`: `1.524` `int`, `1` vắng (`411191c2`, nhắc số đứng riêng `355`, `484`, `972`), `107` kiểu JSON `"packet_issue":`; `role`: `1.322` `executor`, `156` `reviewer` (`68` thiếu `revision`/`generation`), `39` `operator`, `5` `executor_dispatcher`, `1` `operator_dispatcher`, `2` vắng (`#1176`); timestamps có ở `1.476` / `938` / `1.525`; `#1547` chuỗi không merge `bdfada88 → f516e521 → cf122307 → 9ad253b1`, `ops/wp1547-r2-spec` (`62ef68df`) là tổ tiên `H` (`rc=0`); `411191c2` và `384` Issue (`346` chọn được khi khớp JSON `lease_id`, `21` `lease_mo_ho`, `14` `lease_hong`, `3` `khong_thay_lease`; `101` Issue `>=1500`: `100` chọn được, `1` `lease_mo_ho` `#1595`; `12` blob chọn được bị `_yaml_cay` bác: `#334 #463 #1170 #1187 #1239 #1578 #1643 #1674 #1830 #1832 #1840 #1882`); `chỉ nhận executor` đổi `9`, `bỏ giờ cấp` đổi `5` (`#238 #297 #324 #1236 #1473`); các blob mốc `#1547` (`9ad253b1`), `#1578` (`478c6b2c`), `#1695` (`56a095fd`/`99c6a3f3`), `#1788` (`cf983205`/`a5ac037b`), `#1446` (`3713b4bf`), `#1852` (`9141476f`), `#1236`, `#1473`, `#1462`, `#1466`, `#1819` khớp mô tả |
| `failed` (probe phát hiện lỗi) | Đối chiếu Q3.7 mục 2 trên `#1674` → `#1729` (`4effd8f7`), kiểm Q3.3–Q3.9, đối chiếu `N1–N12`, đối chiếu ablation mục 1 | `0` | Xem chi tiết 3 lớp bên dưới (`F02` **P2**, `F06` **P2**, `F07` **P3**) |
| `skipped` | — | — | `0` |
| `not_run` | `python ops/kiem_dong_wp_gate_test.py` (chạy nền A1) và `ci_dang_ky_test.py` | — | Không chạy lại trong lượt review đặc tả chỉ đọc (mục 1 ghi A1 chạy `28/28`, `205/205`, `9`) |
| `KHONG_DO_DUOC` | `git fetch origin …` & `git ls-remote` sống (`403` bị chính sách sandbox chặn, `.git/FETCH_HEAD` `Permission denied`); băm `R*` `d65cec29…`; `G` (6.000 comment REST), đối chiếu `M8` (`63/5/5/6/0`), `bỏ nha_lease` (`2`), `A1 thật` trên `#1852/#1788/#1695/#1446/#1547/#1578/#1840`; URL `#1879`, `#1864` (`8024265232`, `8020087743`, `8020088319`); `ai-dang-giu` sống; thời gian Windows & kết quả `kiem_dong_wp_gate_test.py` nền trên ASUS; model G4 trên subscription; `serving_model`/`serving_effort` | — | Sandbox không có mạng GitHub, không ghi `.git/`, không truy cập host ASUS |

---

### 1. Kiểm tra đủ 7 biểu hiện F02 (verdict lượt 3) & 7 hàng A1 chuyển sang A2

| mục kiểm (verdict 3 / A1 §4) | đối chiếu trong [kiem-dong-wp-gate-a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md) | trạng thái |
|---|---|---|
| `#1547` (Q3(f) vs N20) | Q3.4 chọn `9ad253b1` theo chuỗi lịch sử không merge `bdfada88 → f516e521 → cf122307 → 9ad253b1` (tổ tiên `H`, độc lập ref cũ); `N6 (a), (b)` + `N15` | Đã giải |
| YAML anchor/alias (`88` → `76 + 13 = 89`) & `#1578` (`478c6b2c`) | Q3.3 bộ đọc nới nhận neo/alias lúc quét, lease được chọn vẫn qua QL.3 (`_yaml_cay`) ⇒ `lease_hong` kèm `lease_nguon`; `N5` + `N15` (`#1578`) | Đã giải *(còn kẽ hở không vô hướng ở `F02`)* |
| `R` khác rỗng vắng `refs/heads/master` | Q3.1 dựa QR.4 của A1 (`ref_lech` trước khi quét); `N2` có vế và đột biến `Q3_quet_khi_vang_master` | Đã giải *(lưu ý trùng neo với `QR_bo_kiem_master` tại `F06`)* |
| `ma_ly_do` cho vai & `#1446` | Q3.5: vắng/`executor`/`operator` là ứng viên; 3 vai bị bỏ trước khi kiểm trường; còn lại ⇒ `lease_hong`; 0 ứng viên ⇒ `khong_thay_lease`; `N7`, `N12`, `N15` (`#1446` → `px-ask-r5-g1-operator`) | Đã giải |
| mode symlink & `ops/leases` không phải cây | Q3.2 bỏ symlink/gitlink/`.nhap`, `ops/leases` không phải cây ⇒ `lease_hong`; `N2`, `N3` | Đã giải |
| `lease_id` | Q3.6 chặt (`str`, không khoảng trắng đầu/cuối, không rỗng) ở `N8`; **nhưng** Q3.7 mục 2 (*"dòng `lease_id` của một blob không phải của N"*) thiếu văn phạm ⇒ gãy trên `#1674` → `#1729` (kiểu JSON) | **Còn hở (`F02`, `F06`)** |
| `1852.0` (`1_852`, `0x1`) | Q3.3 bắt `type(packet_issue) is int`, `1.0` rơi vào *blob không rõ chủ* ⇒ `lease_hong` (`N4`); `1_852` ghi ở Q3.3 và §12 nhưng thiếu trong vế `N4` | Gần xong *(thiếu `1_852` ở `N4`, `F06`)* |
| `#1695` (rút hạn nhánh khác) & thời gian quét Windows | Q3.9 + `N11` + `N15` (`#1695`, `#1788`); mục 6.2 + `N16` (Linux + ASUS, đỏ khi thiếu nền hoặc lệch trung vị > 60 s) | Đã giải |

*(Ghi chú: [kiem_dong_wp_gate_a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md) tuân thủ đủ `soan-spec` §4, `ADR-0067` L7 ở mục 8–9 không có ngân sách mềm, `ADR-0069` §10 giữ đúng slug kế thừa 2/2 từ `#1864` và 1/1 từ A1.)*

---

### 2. Chi tiết các finding mở (0 P0 · 0 P1 · 2 P2 · 1 P3)

#### `F02` — `tim-lease-va-ref-mu-sau-don-rac-d4` — **P2** *(lần xuất hiện 3/5 theo `ADR-0069` Q4 — cần mục sổ `xet_lai_cach_lam`)*

1. **Q3.7 mục 2 bỏ ngỏ văn phạm `"dòng lease_id của một blob không phải của N"` — gãy thật trên `#1674` → `#1729` (kiểu JSON) và có nguy cơ khớp nhầm văn xuôi.**
   - **Vị trí:** [kiem-dong-wp-gate-a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md#L158) (Q3.7 mục 2).
   - **Bằng chứng tự đo:**
     - `#1674` (`5d0c3fdf`, `wp1674-r3-g3-claude`) khai `da_bi_thay_the: wp1729-r1-g1-claude`. Blob đích `4effd8f7` (`ops/leases/wp1729-r1-g1-claude.yaml`, Issue `#1729`) viết kiểu JSON: **`  "lease_id": "wp1729-r1-g1-claude",`** (thụt đầu dòng, nháy kép quanh cả khoá lẫn giá trị, dấu phẩy cuối). Kho có **107** blob kiểu JSON có `"lease_id"`. Một regex YAML phẳng (`^lease_id:\s*…`) trả sai **`lease_mo_ho`** cho `#1674` thay vì chọn `5d0c3fdf` (rồi `lease_hong` ở QL.3 như mục 1 khai: 12 blob `_yaml_cay` bác và chỉ `#1595` là `lease_mo_ho` từ `#1500`).
     - Ngược lại, các blob `#770` (`4ce07dda`), `#775` (`0df60f8a`), `#484` (`be321d5e`) chứa chuỗi con `lease_id <target>` bên trong `granted_on_instruction_readback`; khớp lỏng hoặc khớp chuỗi con sẽ cho bia mộ mù lọt qua.
     - Ngoài ra chưa rõ tập *"một blob không phải của N"* có bao gồm blob bị Q3.4 loại / blob đi qua đường nhanh / *blob hỏng của N* hay không (phải loại trừ *blob của N* và *blob hỏng của N*, đồng thời chốt có quét toàn bộ blob Q3.2 của Issue khác kể cả bản đã bị Q3.4 thay thế hay không), và ở Q3.7 mục 2 chưa chốt đích lấy từ **chỉ blob được chọn** hay từ **mọi blob còn lại của A** (lời dẫn Q3.7 định nghĩa đích trên mọi blob còn lại của A; ví dụ thật `#1788` có `cf983205` `da_bi_thay_the: None` còn `a5ac037b` có `da_bi_thay_the: k4-verdict-co-bam-r4-g1-claude`).
   - **Cách vá:** Chốt regex/luật chính xác cho dòng `lease_id` (tách bằng `b"\n"`, hỗ trợ thụt đầu dòng, nháy đơn/kép hoặc không nháy cho khoá/giá trị, dấu phẩy JSON cuối, `# comment` YAML, so bằng nguyên chuỗi chứ không khớp tiền tố/chuỗi con; hoặc dùng giá trị `lease_id` từ bộ đọc nới cho các blob không đi đường nhanh kèm regex chính xác cho blob đi đường nhanh), chốt tập blob được xét, và chốt Q3.7 mục 2 xét đích trên riêng blob được chọn hay trên mọi blob còn lại của A.

2. **Q3.3–Q3.9 mâu thuẫn/hở ở giá trị không vô hướng của 14 trường và các biên bộ đọc nới.**
   - **Vị trí:** [kiem-dong-wp-gate-a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md#L115-L120), [Q3.5](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md#L144-L148), [Q3.6](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md#L152-L154), [Q3.9](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md#L171-L177).
   - **Biểu hiện:** Q3.3 ghi *"Giá trị không vô hướng là sai kiểu"* (khác *"không đọc được"*): nếu báo lỗi ngay trong bộ đọc thì `role: reviewer` có `spec_hash: []` thành `lease_hong` (ngược Q3.5 *"bỏ, trước khi kiểm trường nào khác"*); nếu giữ lại để tầng sau xử lý thì Q3.6 không kiểm `spec_hash`, `spec_path`, `spec_ref`, `spec_sha256_required` và phép gom tập *danh tính* ở Q3.9 gặp `list`/`dict` sẽ ném `TypeError` → `loi_bat_ngo` thay vì `lease_hong`. Cùng bề mặt Q3.3/Q3.9: (a) đường nhanh Q3.3 chưa ghi rõ tách dòng chỉ ở `b"\n"` (không dùng `splitlines()` vốn tách `\u2028`/`\x85`/`\v`/`\f`); (b) chưa ghi rõ xử lý khoá không phải chuỗi ở mức đỉnh và alias vòng (`RecursionError`/`ConstructorError` → không đọc được, không dựng giá trị cho khoá ngoài 14 trường); (c) kiểm `<<` nên ghi theo `tag == "tag:yaml.org,2002:merge"` thay vì chuỗi `"<<":`; (d) Q3.9 bước (1) nên kiểm mode tệp thường tại `<nha_lease>:<đường dẫn>` như `doc_blob` (tránh symlink trùng nội dung blob). *(Trên mirror thật 1.525 blob: 0 không vô hướng, 0 khoá đỉnh không chuỗi, 0 `<<` thật — 4 blob chỉ nhắc `<<` trong chuỗi.)*

3. **Hai lưu ý hợp đồng phụ (cùng lớp):** Q3.4 nên ghi rõ chỉ dựng cạnh `old → new` theo từng `path` từ bản ghi `M` có `old_oid != new_oid` và khác `0{40}` (bỏ `A`/`D`/chỉ đổi mode), chỉ truyền commit OID đã lột tag; Q3.10 nên ghi cách chọn `<OID40>` cho tối đa 5 nguồn trong `ly_do` khi một blob ở nhiều ref (tên ref nhỏ nhất theo byte). *(Lưu ý triển khai: `rkdw_dau_ra` quét literal `KhongDoDuoc("(\w+)"` nên `tim_lease` phải gọi literal `"khong_thay_lease"`, `"lease_mo_ho"`.)*

- **Bản vá này có thể đẻ ra gì:** Siết chặt regex `lease_id` ở Q3.7 mục 2 chỉ ảnh hưởng trường hợp đích viết kỳ dị; cần kèm ca dương kiểu JSON/nháy đơn/có comment và ca âm văn xuôi/tiền tố để không lọt bia mộ mù.

---

#### `F06` — `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` — **P2** *(lần xuất hiện 3/5 theo `ADR-0069` Q4 — cần mục sổ `xet_lai_cach_lam`)*

Các mệnh đề hợp đồng còn thiếu ca/đột biến tương ứng (`soan-spec` L3/L6):

1. **`N10` (`rkdw_tim_bia_mo`):** thiếu vế đích là lease Issue 2 viết **kiểu JSON** (`  "lease_id": "wp2-r1-g1",`), nháy đơn/kép kèm `# comment`, cùng vế âm (chỉ xuất hiện trong `# lease_id: ...`, trong văn xuôi `granted_on_instruction_readback`, hoặc là tiền tố `wp2-r1` của `wp2-r1-g1`) và đột biến tương ứng (khớp `F02` mục 1).
2. **`N12` (`rkdw_tim_ket_qua`):** Q3.10 đòi `ly_do` của cả `lease_mo_ho` **lẫn `lease_hong`** nêu luật đã dừng và tối đa 5 nguồn `<OID40>:<đường dẫn>` (thừa thì ghi số còn lại), nhưng `N12` chỉ kiểm `lease_mo_ho`.
3. **`N4` (`rkdw_tim_chu`) vs §12 dòng 294:** §12 khai `packet_issue: 1852.0, 1_852` do `N4` khoá, nhưng `N4` chỉ nêu `1.0` và `0x1`, thiếu `1_852`. (Thêm lưu ý nhỏ: với `N = 1`, `ls()` mặc định có `revision: 1`, `generation: 1` nên `packet_issue: true` vẫn khớp `1` trong byte; dùng `N = 2` nếu muốn cô lập.)
4. **`N5` (`rkdw_tim_yaml`):** Q3.3 nêu *"Giá trị không vô hướng là sai kiểu"* nhưng ngoài `packet_issue: [1]` ở `N4`, không ca nào kiểm trường không vô hướng trong 13 trường còn lại (nhất là `role: reviewer` có `spec_hash: []` và ứng viên có `spec_ref: {}` — khớp `F02` mục 2).
5. **`N8` (`rkdw_tim_truong`):** chỉ liệt kê `revision` (`true`, `"1"`, vắng, `null`, `0`), không liệt kê `generation` dù Q3.6 ràng buộc cả hai.
6. **`N2` (`rkdw_tim_ref`):** `Q3_quet_khi_vang_master` kiểm quy tắc mà Q3.1 giao hẳn cho `so_ref()` (QR.4) của A1 — vốn **đã có** đột biến `QR_bo_kiem_master` tại `ops/kiem_dong_wp_gate_test.py:623`. Cần chốt rõ: hoặc `tim_lease` tự canh `"refs/heads/master" in R` để `Q3_quet_khi_vang_master` giết riêng chốt ấy, hoặc ghi rõ nó tái dùng chốt của `so_ref()` và tránh đột biến trùng neo.

*(Ghi chú P3 kèm theo: có thể thêm `#1674` vào §6.1 để ghim ca thật JSON-style + neo YAML, và ghi rõ `nền` ở §6.3 cũng có `0 skipped, 0 not_run` như ứng viên.)*

---

#### `F07` — `so-do-nen-troi-va-sai-so-l1-l5` — **P3** *(lần xuất hiện 3/5 theo `ADR-0069` Q4 vì lượt này `REQUEST_CHANGES` — cần mục sổ `xet_lai_cach_lam`)*

- **Vị trí:** [kiem-dong-wp-gate-a2-r1.md](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a2-spec-1/w/ops/specs/kiem-dong-wp-gate-a2-r1.md#L64) (mục 1, hàng *tắt từng luật của mục 2*).
- **Chênh lệch tự đo (đã tách riêng 2 nhánh mới `#1895` và `a2-spec-r1`):**
  - `bỏ bản sau`: đặc tả ghi **8**; tự đo trên mirror ra **7** (`#643 #651 #1401 #1507 #1509 #1547 #1802`; hai nhánh mới không có đường dẫn nhiều blob).
  - `bỏ bia mộ`: đặc tả ghi **9**; tự đo trên mirror ra **12** (`#368 #391 #421 #538 #541 #782 #1466 #1578 #1595 #1655 #1656 #1657`, trong đó `#421`, `#538`, `#782`, `#1655`, `#1656`, `#1657` đều đổi `packet_id` giữa chừng; nếu chỉ tắt mục 1 mà giữ mục 2 thì ra **10**).
  - Ba số còn lại khớp hoặc ngoài sandbox: `chỉ nhận executor` = **9** (khớp), `bỏ giờ cấp` = **5** (khớp), `bỏ nha_lease` = `KHONG_DO_DUOC` (thiếu `G`).
- **Cách vá:** Ghi rõ danh sách Issue và định nghĩa *"đổi kết quả"* (`(trạng thái, blob)` hay chỉ `trạng thái`, và tắt mục 1 hay cả mục 1+2 của Q3.7) theo đúng `soan-spec` L1/L5, rồi cập nhật lại số đếm của bản mẫu `P` trên `R*`. Con số này không chống đỡ lời khai thẩm quyền nên xếp **P3**.

---

### 3. Bảng lớp (`ADR-0068` Q1 / `PROTOCOL §8.3`)

- **Tổng số lớp đang mở:** **3 lớp** (**0 P0 · 0 P1 · 2 P2 · 1 P3**).
- **Lớp `ADR-0069` chạm mốc 3/5 ở lượt này (cần 3 mục sổ `xet_lai_cach_lam` neo `(loai: dac_ta, luot: 1)` của A2 khi lượt trả `REQUEST_CHANGES`):** `tim-lease-va-ref-mu-sau-don-rac-d4`, `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6`, `so-do-nen-troi-va-sai-so-l1-l5`.
- **Trạng thái `nang_tran` (`ADR-0053`):** 3 tệp / 890 dòng — **CHƯA DUYỆT** (cổng E2 trước cấp lease).

| `class_slug` | `finding_ids` / biểu hiện | mức cao nhất còn mở | lượt / SHA | lần xuất hiện (`ADR-0069`) | trạng thái | hướng vá chung | phép kiểm đóng lớp |
|---|---|---|---:|---:|---|---|---|
| `tim-lease-va-ref-mu-sau-don-rac-d4` | `F02` (Q3.7 mục 2 thiếu văn phạm `"dòng lease_id"` → gãy `#1674`/`#1729` JSON và nguy cơ khớp văn xuôi; Q3.3–Q3.9 không vô hướng vs Q3.5/Q3.9 `TypeError`, `b"\n"`, khoá không chuỗi, alias vòng, `tag merge`, mode `nha_lease`; chi tiết nhỏ Q3.4/Q3.10) | **P2** | `dac_ta-1` @ `f6792f29` | **3/5** *(2 kế thừa + 1; cần `xet_lai_cach_lam`)* | `mo` | Khoá văn phạm dòng `lease_id` (YAML + JSON) & miền *"blob không phải của N"* + phạm vi đích ở Q3.7 mục 2; thống nhất xử lý không vô hướng và các biên bộ đọc nới Q3.3–Q3.9 | `#1674` đi qua Q3.7 mục 2 đúng (chọn `5d0c3fdf` → `lease_hong` ở QL.3), không khớp văn xuôi/tiền tố, không `loi_bat_ngo` với trường không vô hướng |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F06` (`N10` thiếu JSON/decoy/đột biến `lease_id`; `N12` thiếu `ly_do` của `lease_hong`; `N4` thiếu `1_852` so §12; `N5` thiếu trường không vô hướng ngoài `packet_issue`; `N8` thiếu `generation`; `N2` `Q3_quet_khi_vang_master` trùng neo `QR_bo_kiem_master`) | **P2** | `dac_ta-1` @ `f6792f29` | **3/5** *(2 kế thừa + 1; cần `xet_lai_cach_lam`)* | `mo` | Khép 1–1 mọi mệnh đề Q3.1–Q3.10 với ca + đột biến không trùng neo | Đủ vế và đột biến ở `N2`, `N4`, `N5`, `N8`, `N10`, `N12`; cập nhật lại tổng đột biến & `SO_DOT_BIEN` tương ứng |
| `so-do-nen-troi-va-sai-so-l1-l5` | `F07` (hàng ablation mục 1: `bỏ bản sau` 7 đo vs 8 khai; `bỏ bia mộ` 12/10 đo vs 9 khai; thiếu định nghĩa so và danh sách Issue) | **P3** | `dac_ta-1` @ `f6792f29` | **3/5** *(2 kế thừa + 1; cần `xet_lai_cach_lam`)* | `mo` | Ghi rõ định nghĩa đổi kết quả, phạm vi Q3.7 và danh sách Issue của từng phép tắt luật | Chạy lại bản mẫu `P` trên `R*` khớp nguyên văn từng số và danh sách Issue |
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | — *(phần A1)* | `null` | `dac_ta-1` @ `f6792f29` | 2/5 *(không tăng)* | `dong` *(ngoài phạm vi)* | A2 không đọc M8/miễn | §4 |
| `sai-luat-hieu-luc-adr0062` | — *(phần A1)* | `null` | `dac_ta-1` @ `f6792f29` | 2/5 *(không tăng)* | `dong` *(ngoài phạm vi)* | A2 không sửa Q2 | §4 |
| `write-set-tran-adr0053-va-tham-quyen-e5` | — *(khối `nang_tran` 3 tệp / 890 dòng `CHƯA DUYỆT` là cổng E2 trước cấp lease)* | `null` | `dac_ta-1` @ `f6792f29` | 2/5 *(không tăng)* | `dong` *(chờ E2)* | Đủ 4 trường `ADR-0053`, 3↔3, `soan-spec` L7 | Chủ kho duyệt băm kèm `nang_tran` trước cấp lease |
| `duong-dan-khong-tuong-thich-windows` | — *(chốt `TEN_WIN` vẫn áp ở §5.2)* | `null` | `dac_ta-1` @ `f6792f29` | 1/5 *(không tăng)* | `dong` | Giữ `TEN_WIN` cho kho giả A2 | `nap()` |
| `ro-token-env-tien-trinh-con-test` | — *(chốt `ENV_PROBE` vẫn áp ở §10)* | `null` | `dac_ta-1` @ `f6792f29` | 1/5 *(không tăng)* | `dong` | Giữ `ENV_PROBE` | `chay_mot_ca()` |

---

### 4. Phần chưa đo được (`KHONG_DO_DUOC`)

- `git fetch origin '+refs/heads/*:refs/remotes/origin/*' '+refs/tags/luu-tru/*:refs/tags/luu-tru/*'` và `git ls-remote` sống trên GitHub (`403` do chính sách sandbox, `.git/FETCH_HEAD` `Permission denied`), cùng băm `R*` `d65cec29fc8df4921a0629208bad0edee878b8bd59ede9a7acaf7e44f8c2ac94` (mọi phép đo ở trên chạy trên mirror cục bộ `1.547` ref).
- Tập comment REST `G` (6.000 comment), đối chiếu `M8` (`63/5/5/6/0`), ablation `bỏ nha_lease` (`2`), và kết quả `A1 thật` trên `#1852`, `#1788`, `#1695`, `#1446`, `#1547`, `#1578`, `#1840`.
- Nội dung URL `#1879` và các comment trên `#1864` (`8024265232`, `8020087743`, `8020088319`).
- `ai-dang-giu` sống trên kho; thời gian quét và cặp lượt Windows trên ASUS (`N16`, `N17`); sự có mặt của model G4 trên subscription; `serving_model` / `serving_effort` (`ADR-0065`).

---

Vì còn **2 lớp P2** (`F02`, `F06`) và **1 lớp P3** (`F07`) đang mở (cả ba đều chạm lần xuất hiện **3/5** theo `ADR-0069` Q4 mục 2 và cần 3 mục sổ `xet_lai_cach_lam` khi sang r2; khối `nang_tran` 3 tệp / 890 dòng vẫn `CHƯA DUYỆT`):

VERDICT: REQUEST_CHANGES
