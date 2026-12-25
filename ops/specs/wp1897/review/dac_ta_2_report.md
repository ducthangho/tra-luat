# Báo cáo Review Đặc tả Độc lập — `wp1897` r2 (Lượt 2 — `dac_ta-2`)

## 1. Thông tin định danh, preflight và môi trường đo

| Trường | Giá trị đo trực tiếp |
|---|---|
| Packet / Issue / Pha | `wp1897` · `revision: 2` · Issue `#1897` · Pha `B2b-1` của Mission `#1814` (`ruff 0.15.15 → 0.17.8`) |
| Loại / Lượt review | `dac_ta-2` (lượt 2 — đối chiếu đầy đủ `7` finding / `4` lớp từ `dac_ta-1`) |
| Tệp đặc tả được review | `C:\Users\ThangHD\tl-work\wp1897-bundle-d2\wp1897-r2.md` |
| `spec_sha256` (đo trực tiếp) | `687cdaaa0c57a96513a4b40ae7c7fe332fbe5b1f2540056519e142ae2b976e68` (`24.824` byte, UTF-8, LF, không BOM — khớp chỉ thị) |
| Bản ghi lượt trước (`dac_ta-1`) | `C:\Users\ThangHD\tl-work\wp1897-bundle-d2\dac_ta_1_ket_qua.json` (`sha256: 2a17071e54a9282d1c3a624f6f181d5c5c077ef2d7b3a16bea9aa12f0b9f32df` — khớp `wp1897-r2.md:17`) |
| Repo clone chỉ-đọc | `C:\Users\ThangHD\tl-work\wp1897-review` |
| Exact `base_sha` (`HEAD`) | `679d621a0f2a48bc47a15afc313e052aace76070` (khớp đặc tả và chỉ thị) |
| Exact `HEAD^{tree}` | `d031619d6abad89397755ef389f7d4b7f1215eac` (khớp đặc tả và chỉ thị) |
| `immutable_acceptance_baseline` (`B0`) | `30866b0807c382ffc6df4141e51f3938b1680bb0` (`git cat-file -t` = `commit`, `rc=0`) |
| Delta nền `9e72107b9b02..679d621a0f2a` | `2` PR merge (`#1898`, `#1896`), `5` tệp đổi (`.claude/dev/ci_dang_ky_test.py` `+1` dòng ở `L89`; `.claude/dev/launcher.py` `3 +-`; `.claude/dev/launcher_agy_test.py` `21 +-`; `ops/kiem_dong_wp_gate.py` `+654`; `ops/kiem_dong_wp_gate_test.py` `+894`) |
| Trạng thái worktree đầu/cuối | `git -C C:\Users\ThangHD\tl-work\wp1897-review status --porcelain --ignored` = `0` dòng (chỉ đọc tuyệt đối; không ghi bất kỳ tệp nào trong clone; mọi mô phỏng chạy trong thư mục tạm ngoài repo và đã dọn sạch) |
| Thời điểm UTC | `2026-12-24T20:44:00Z` |
| Reviewer identity | `provider: google_antigravity` · `model_family: gemini` · `execution_surface: antigravity` · `transport: machine/local` |
| Môi trường đo | Windows (`Python 3.12.10` `-B`); `actionlint 1.7.7` có mặt; `pwsh 7` có mặt (`Parser::ParseFile` AST khả dụng, module cmdlet hạn chế trong sandbox); `ruff` không cài trên `PATH` máy đo; không gọi mạng LIVE |
| Kết luận (`ket_luan`) | **`changes_requested`** (`0` P0, `0` P1, **`1` P2**, **`1` P3** — đóng `2/4` lớp cũ, còn mở `2` lớp với tổng `2` finding) |

---

## 2. Chốt phân loại Review Class và Windows (`ADR-0060` M3)

- **Review Class:** `sensitive` — xác minh trực tiếp qua `ops/lease_publish.py::_tinh_lop_tu_write_set(ws10)` trên `master@679d621a0f2a`: trả `'sensitive'` cho cả tổ hợp lẫn đơn lẻ `10/10` tệp. Đặc tả khai `review_class: sensitive` — **ĐẠT**.
- **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
  1. Bước 1 (làn lưu trữ M8): không khớp.
  2. Bước 2 (`*.ps1`, `*.sh`, `.claude/dev/**`, `.github/workflows/**`, và đặc tả khai `windows: required`): **KHỚP → dừng tại bước 2 ⇒ `windows: required`**. Đặc tả khai `windows: required` — **ĐẠT** về nhãn phân loại, nhưng **A3.5, `pham_vi_e` và `luat_dung` vẫn thiếu vế bắt buộc của M3(c) + cổng `packet_loop.py kiem-merge` K6** đối với ca đỏ `t32` thuộc tệp write set `.claude/dev/chay-cong-windows_test.ps1` (xem `wp1897-r1-d1-f05`).

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`dac_ta-1` → `dac_ta-2`, theo `PROTOCOL_DA_PHIEN.md` §8, §8.3 và `ADR-0069` Q5)

Tổng quan chuyển tiếp `dac_ta-1` (`4` lớp mở, `7` finding) → `dac_ta-2`:
- Đã đóng hoàn toàn **`2/4` lớp** (`|F|/|U| = 2/4 = 50%`, không dưới ngưỡng `< 50%` của `ADR-0069` Q4 mục 4):
  - `thieu-cap-nhat-dau-van-chay-cong-windows` → **`dong`**
  - `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te` → **`dong`**
- Còn mở **`2/4` lớp** (`1` P2 mang sang từ `f05` + `1` P3 mới cùng lớp `so-lieu-nen-trong-dac-ta-lech-kho-that`):
  - `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` → **`mo`** (`P2`, `wp1897-r1-d1-f05`)
  - `so-lieu-nen-trong-dac-ta-lech-kho-that` → **`mo`** (`P3`, `wp1897-r2-d2-f01`)

| `finding_id_truoc` | `class_slug` | Mức `dac_ta-1` | Nhãn đối chiếu | Bằng chứng tự đo trên `wp1897-r2.md` & `master@679d621a0f2a` |
|---|---|---|---|---|
| `wp1897-r1-d1-f01` | `thieu-cap-nhat-dau-van-chay-cong-windows` | P1 | **ĐÃ VÁ THẬT** | Mục tiêu 5 (`L69`), Bằng chứng (`L46`), `ngoai_pham_vi` (`L80`), A1 (`L87`) và A3.5 (`L102`) đã bổ sung đủ `3` dòng cho `.claude/dev/chay-cong-windows_test.ps1` (`L1207`, `L1343` `'gate' = '2ac14592d704'`, `L1346` `'gate-registry' = 'ee363521ea67'`), cập nhật tổng diff thành `+71/-71` dòng (`L26, L35, L63`), và khai rõ nợ nền `gate-ops` ở `L1345` (`3382603e4cb1` vs `23ab765cb2b8`). Tự chạy `Doc-DauVanCi` và `Doc-DichCi` trên `ci.yml` bản vá tại `679d621a0f2a` xác nhận khớp 100%. |
| `wp1897-r1-d1-f02` | `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te` | P1 | **ĐÃ VÁ THẬT** | Khối `nang_tran` (`L33-38`) đã viết lại trung thực theo Đường B: tách rõ `5` tệp lõi bị CI GitHub khóa chéo nguyên tử (`ci.yml`, `ci-dot-bien-du.yml`, `ci_dang_ky_test.py`, `ci_duong_nhanh_test.py`, `pretooluse_guard_test.py`) khỏi `5` tệp đồng bộ không bị CI khóa chéo (`chay-cong-windows*.ps1`, `codex_cloud_setup.sh`, `khoa_cong_cu.json`, `test_khoa_thuc_te.py`), nêu lý do tránh cửa sổ drift tạm của Mission `#1814`, kèm ước lượng `+71/-71` dòng (`< 16%` trần `450` dòng thêm của `ADR-0053`, đo `2026-12-24T20:21:58Z` trên `master@679d621a0f2a`). Đã xác minh trên kho: `ci_dang_ky_test.py` có `0` tham chiếu `tool_manager`/`chay-cong-windows`, `ci.yml` chỉ nhắc `chay-cong-windows` ở dòng chú thích `L1147`, và `codex_cloud_setup_test.py` không kiểm pin `ruff`. |
| `wp1897-r1-d1-f03` | `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te` | P2 | **ĐÃ VÁ THẬT** | Đã bổ sung đủ các mục bắt buộc `pham_vi_e` (`L22-26`), `luat_dung` (`L112-122`) và `chua_do_duoc` (`L124-128`) theo `.claude/skills/soan-spec/SKILL.md` §4 & L7; tách rõ mã `E2` cho nâng trần `nang_tran` `ADR-0053` + cấp lease (khi cổng `ops/lease_publish.py` chưa đổi — đã xác minh `0` dòng `uy_quyen`/`cap_lease` trên `679d621a0f2a`) khỏi mã `E5` fail-closed cho việc sửa `.github/workflows/ci.yml` và `.github/workflows/ci-dot-bien-du.yml` (Quyết định 2 & 4 `ADR-0067`). *(Ghi chú bổ trợ không chặn lớp này: khi `E5: CÓ chạm`, `ADR-0067` QĐ3 và QĐ5 cũng áp cho human audit và cấp lease ngay cả sau khi packet đổi cổng land.)* |
| `wp1897-r1-d1-f04` | `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` | P2 | **ĐÃ VÁ THẬT** | A4 (`L105-108`) đã bổ sung đủ cả 3 điểm thiếu: (1) `actionlint` bắt buộc fail-closed trên `ci.yml` và `ci-dot-bien-du.yml` kèm phép làm ĐỎ (`rc=0`, `0` cảnh báo — đã xác minh trực tiếp bằng `actionlint 1.7.7`); (2) số job chuẩn theo chế độ nền: `ci.yml` `39` job Ubuntu-only / `69` job hai nền + `lease-pr.yml` `1` job + `launcher-windows.yml` `2` job khi có nhãn `windows` (tổng `72` job hai nền hoặc `40` job nếu miễn CI Windows); (3) bắt buộc `full_mutant_audit` (`ci-dot-bien-du.yml`, `ADR-0060` M9 / `kiem-merge` K7) hoặc dòng miễn hợp lệ `full_mutant_audit: <head> mien` (`E2`). |
| `wp1897-r1-d1-f05` | `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` | P2 | **VÁ HỜ** | A3 (`L96-102`) đã bổ sung đo ghép cặp `base` vs `candidate`, `.claude/hooks/pretooluse_guard_test.py`, điều kiện tiên quyết (`ruff 0.17.8`, `actionlint`, `pwsh >= 7.1`) và tách nhánh Linux-only cho `ops/ci_duong_nhanh_test.py`. **Tuy nhiên ở A3.5 (`L102`), `pham_vi_e` (`L26`) và `luat_dung` (`L120`), đặc tả hiểu sai `ADR-0060` M3(c) và bỏ sót cổng máy `packet_loop.py kiem-merge` K6:** vì `.claude/dev/chay-cong-windows_test.ps1` nằm TRONG `write_set` và `t32` vẫn ĐỎ trên `candidate` do nợ nền `gate-ops`, vế `0 hồi quy mới` chỉ đạt **M3(b)**; theo **M3(c)**, `ADR-0067` (*Thay những gì*) và `.claude/dev/packet_loop.py:3960-3968` (`K6`), agent KHÔNG được tự chấp nhận ca đỏ thuộc tệp write set mà **bắt buộc hỏi chủ kho mã `E2` xin `windows: <head> mien` (hoặc `mien_cong: <H> K6 — <lý do>`)**. Xem chi tiết mục 5 (`wp1897-r1-d1-f05`). |
| `wp1897-r1-d1-f06` | `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` | P2 | **ĐÃ VÁ THẬT** | A1 (`L86-88`) đã bổ sung vế dương đếm từng tệp (`L6(a)+(c)`), giải trình `L6(b),(d),(e)`, `git diff --check`, `git diff --numstat` và phép làm ĐỎ (`L3`); A2.2 (`L91`) đã chỉ đích danh bộ ba hàm `loi_ruff_ci(ci)` + `loi_workflow_dot_bien_du(dbd, ci)` + `loi_vung_thiet_lap(ci)` kèm điều kiện `actionlint` trên `PATH` (`ci_dang_ky_test.py:5286`, khớp chính xác); A2.5 (`L94`) đã tách rõ *bare Ruff lint* theo `PROTOCOL_DA_PHIEN.md` §8.2 trên đúng `4` tệp `.py` trong write set với `ruff --version == "ruff 0.17.8"` và phép làm ĐỎ `F841`. |
| `wp1897-r1-d1-f07` | `so-lieu-nen-trong-dac-ta-lech-kho-that` | P3 | **ĐÃ VÁ THẬT** | Cả `3` biểu hiện cụ thể của `f07` đã được sửa khớp kho thật `master@679d621a0f2a`: (1) `theo_doi_nguon.json` sửa sang `"2026-12-24T08:37:00Z"` / hết hạn `"2026-12-31T08:37:00Z"` (`L47, L79`); (2) `bang_dot_bien()` sửa thành `60` tổng gồm `59` cấu trúc/cách ly + `1` `A3` (`L48, L90`); (3) bổ sung mốc giờ UTC `2026-12-24T19:03Z` cho thí nghiệm thực nghiệm (`L40`). **Tuy nhiên**, lượt soạn `r2` lại đưa vào/giữ lại `4` trích dẫn số dòng/số lượng/trạng thái lệch kho thật `master@679d621a0f2a` thuộc **cùng lớp `so-lieu-nen-trong-dac-ta-lech-kho-that`** (`wp1897-r2-d2-f01`, P3), nên lớp này vẫn `mo` theo §8.3. |

---

## 4. Kết quả kiểm chứng trực tiếp trên `master@679d621a0f2a`

### 4.1. Kiểm tra đủ 12 mục `.claude/skills/soan-spec/SKILL.md` §4 và các ADR

| Hạng mục | Vị trí trong `wp1897-r2.md` | Kết quả kiểm chứng |
|---|---|---|
| 1. `packet_id` · `packet_issue` · `revision` | `L1, L7-9` | Đạt — qua ngữ pháp K1 (`_spec_merge` trong `packet_loop.py:3547-3586`: H1 `# WP1897 r2 — ...`, `packet_id: wp1897`, `revision: 2`, LF, đóng rào code fence) |
| 2. `nguon_cap_viec` | `L13-20` | Đạt — neo Mission `#1814`, `plan_hash`, `#1897`, `dac_ta-1` sha256 + `ket_qua_sha256`, `base_sha`, `B0` |
| 3. `review_class` | `L10, L20` | Đạt — `sensitive` (`10/10` tệp trả `'sensitive'`) |
| 4. `write_set` | `L51-62` | Đạt — đúng `10` đường dẫn tường minh, không wildcard, không thêm/xóa tệp |
| 5. `ngoai_pham_vi` | `L76-81` | Có `1` lỗi thực tế P3 (`L78`: gọi `.claude/dev/launcher.py:3772` là nợ `PyYAML` trần trong khi đã ghim `PyYAML==6.0.3` — xem `wp1897-r2-d2-f01`) |
| 6. `muc_tieu` (L2) | `L63-74` | Đạt — 10/10 mục chiếu 1–1 đúng 10 tệp write set; **71/71 số dòng khớp chính xác 100%** trên `master@679d621a0f2a` |
| 7. `nghiem_thu` (L3, L6) | `L83-109` | A1, A2, A4 đạt; **A3.5 (`L102`) thiếu chốt `ADR-0060` M3(c) + `kiem-merge` K6 (`wp1897-r1-d1-f05`, P2)**; A3.4 (`L101`) lệch trích dẫn `chay-cong-windows.ps1:692`, `17` symlink, `ci.yml:765` (`wp1897-r2-d2-f01`, P3) |
| 8. `tran_*` (`ADR-0055`, `ADR-0053`, `ADR-0069`) | `L3-5, L31-39` | Đạt — đúng 1 dòng `ADR-0055@d2e3052d...`, 0 dòng `ADR-0052`, 1 dòng `ADR-0053@8ab10079...`, 1 dòng `tran_dung_som: ADR-0069`; `p1=0`, `p2=128` đo được (phép đo 3 `rev-list --first-parent` `CHƯA ĐO ĐƯỢC` do shallow clone); khối `nang_tran` đủ 4 trường và trung thực cơ chế |
| 9. `luat_dung` (L7) | `L112-122` | Không ngân sách mềm; mang danh sách đóng `E1, E2, E3, E5`; **thiếu `K6` (`windows: <head> mien`)** ở mục `E2` (`L120`) khớp `wp1897-r1-d1-f05` |
| 10. `pham_vi_e` (L7, `ADR-0067`) | `L22-26` | Đủ `E4` (`KHÔNG chạm`), `E5` (`CÓ chạm`, fail-closed), tách `E2`; **thiếu `K6` (`windows: <head> mien`)** ở danh sách miễn cổng `E2` (`L26`) khớp `wp1897-r1-d1-f05` |
| 11. `hinh_dang_ke_thua` (L4) | `L28-30` | Đạt — `khong_ap_dung` |
| 12. `chua_do_duoc` | `L124-128` | Đạt — nêu đủ 3 phần chưa đo được ở phiên soạn đặc tả |

### 4.2. Đối chiếu từng số dòng của 10 tệp write set trên `master@679d621a0f2a`

Quét toàn kho `git grep -n -E '0\.15\.15|01515'` trên `679d621a0f2a` cho thấy ngoài vùng lịch sử (`2.462` dòng dưới `ops/{reviews,land,specs,acceptance,issues,evidence}/`), chỉ có đúng **`12` tệp sống**: đúng `10` tệp write set + đúng `2` tệp mock cô lập (`.claude/dev/launcher_test.py:10919-11128` và `ops/cloud_agent_creds_test.py:918-919` — đều giữ nguyên số dòng trên `679d621a0f2a`). Không bỏ sót tệp sống nào.

| # | Tệp write set | Tổng dòng tệp | EOL / BOM | Vị trí dòng đặc tả nêu (`wp1897-r2.md`) | Kết quả đối chiếu trực tiếp trên `679d621a0f2a` |
|---|---|---|---|---|---|
| 1 | `.github/workflows/ci.yml` | `1234` | LF / không BOM | `6` (`193, 196, 207, 1085, 1108, 1111`) | **6/6 khớp 100%** |
| 2 | `.github/workflows/ci-dot-bien-du.yml` | `232` | LF / không BOM | `2` (`82, 84`) | **2/2 khớp 100%** |
| 3 | `ops/codex_cloud_setup.sh` | `108` | LF / không BOM | `1` (`75`) | **1/1 khớp 100%** |
| 4 | `.claude/dev/chay-cong-windows.ps1` | `710` | LF / không BOM | `1` (`382`) | **1/1 khớp 100%** |
| 5 | `.claude/dev/chay-cong-windows_test.ps1` | `1727` | LF / không BOM | `3` (`1207, 1343, 1346`; giữ nợ `1345`) | **3/3 khớp 100%** (`L1207` `$NepCaiDat`; `L1343` `'gate'`; `L1346` `'gate-registry'`; `L1345` `'gate-ops'`) |
| 6 | `ops/ci_duong_nhanh_test.py` | `5283` | LF / không BOM | `8` (`2289, 2323, 2629, 2688, 2730, 2820, 2904, 2911`) | **8/8 khớp 100%** |
| 7 | `.claude/hooks/pretooluse_guard_test.py` | `1170` | LF / không BOM | `9` (`102, 110, 118, 121, 123, 366, 608, 613, 959`) | **9/9 khớp 100%** |
| 8 | `.claude/dev/ci_dang_ky_test.py` | `5307` | LF / không BOM | `39` (`455, 655, 871, 874, 4037, 4040, 4041, 4046, 4063, 4064, 4065, 4067, 4070, 4084, 4088-4094, 4096-4100, 4117-4119, 4125, 4137, 4138, 4140, 4141, 4147, 4152, 4201, 4285, 4288`) | **39/39 khớp 100%** (đã dịch chuẩn `+1` dòng sau PR `#1896` thêm `L89`; `L874` `BAM_GATE_REGISTRY`; `L878` `BAM_GATE_NHANH`; `L5286` `loi_actionlint(WF_DOT_BIEN_DU)`) |
| 9 | `ops/tool_manager/khoa_cong_cu.json` | `16` | LF / không BOM | `1` (`13`) | **1/1 khớp 100%** (`11` mục tổng, giữ nguyên `10` mục còn lại) |
| 10 | `ops/tool_manager/test_khoa_thuc_te.py` | `349` | LF / không BOM | `1` (`20`) | **1/1 khớp 100%** (`KY_VONG["ruff"]`) |

Tổng cộng: **`71/71` dòng mục tiêu** (`+71/-71`) khớp tuyệt đối trên `master@679d621a0f2a`.

### 4.3. Kiểm chứng mô phỏng trực tiếp (trên bản sao tạm ngoài repo, không sửa `wp1897-review`)

| Phép kiểm | Kết quả đo trên `master@679d621a0f2a` | Đối chiếu đặc tả |
|---|---|---|
| `ci_dang_ky_test.bam_gate_registry(wf_new)` | `04baa0e310ff9682467d727b89b0a7d9f599130c997aea57f9905d71edae7889` (cũ `3a7d54b2...`) | **KHỚP 100%** |
| `ci_dang_ky_test.bam_gate_nhanh(wf_new)` | `00fcbf572255b6279934b41cc7982054a318873277133c0f6fe927225937a912` (không đổi) | **KHỚP 100%** |
| Patched `ci_dang_ky_test`: `loi_ruff_ci`, `loi_vung_thiet_lap`, `loi_workflow_dot_bien_du`, `loi_g5_workflow`, `loi_env_registry`, `loi_gate_nhanh` | Lần lượt `([], 3)`, `[]`, `[]`, `[]`, `[]`, `[]` (chứng minh bản vá đồng bộ `ci.yml` + `ci-dot-bien-du.yml` + `ci_dang_ky_test.py` qua sạch mọi hợp đồng cấu trúc) | **ĐẠT** |
| `actionlint 1.7.7` trên `ci.yml` và `ci-dot-bien-du.yml` sau vá | Cả hai **`rc=0`**, `0` lỗi/cảnh báo | **ĐẠT** |
| `Doc-DauVanCi` trên `ci.yml` sau vá | `gate=2ac14592d704`, `gate-registry=ee363521ea67`, `gate-ops=23ab765cb2b8` (nợ nền lệch `L1345` `3382603e4cb1`), 6 job còn lại & `<workflow>` giữ nguyên | **KHỚP 100%** |
| `Doc-DichCi` trên `ci.yml` sau vá | Phát `'cài Ruff 0.17.8 và in probe dương\t<KHONG-DICH>\t'` + `'<PIN>\truff==0.17.8'` (khớp `L1207` và `chay-cong-windows.ps1:382`) + `'don-ref selftest...'` (nợ nền) | **KHỚP 100%** |
| PowerShell AST `Parser::ParseFile` trên `chay-cong-windows.ps1` & `chay-cong-windows_test.ps1` | `PS_AST_ERR=0,0` | **ĐẠT** |
| `ops.tool_manager` bản vá (không chạy 3 ca đột biến `A4` theo giới hạn thời gian) | `RUN=46 FAIL=0 ERR=0 SKIP=0` (`rc=0`; tổng cộng cả `3` ca `A4` là `20 + 18 + 11 = 49` ca; `len(bang_dot_bien()) == 60` gồm `59` cấu trúc/cách ly + `1` `A3`) | **ĐẠT** |
| `ops/ci_duong_nhanh_test.py` bản vá (`t58`, `y01..y16`) | `17/17` ca kiểm `ci.yml` đạt `rc=0` (`y13b` kiểm thêm `launcher-windows.yml`, không đụng Ruff) | **ĐẠT** |
| Đếm job workflow trên `679d621a0f2a` | `ci.yml` (`39` Ubuntu-only / `69` hai nền), `lease-pr.yml` (`1`), `launcher-windows.yml` (`2` khi có nhãn `windows`; tổng `72` hai nền / `40` Ubuntu-only) | **KHỚP 100%** |
| Trích dẫn vị trí dòng/số đếm ngoài write set | `chay-cong-windows.ps1:692` (thật: `L684`, `L692` là dòng trống), `17` symlink (thật: `27` điểm gọi tạo symlink; `15` `symlink_to` + `1` `os.symlink`), `launcher.py:3772` (thật: đã ghim `PyYAML==6.0.3`, không trần), `chay-cong-windows_test.ps1:1300-1315` (thật: hàm `L1293-1322`, thân Python `L1296-1315`) | **LỆCH (`wp1897-r2-d2-f01`, P3)** |

---

## 5. Danh sách Finding còn mở sau `dac_ta-2` (`2` finding thuộc `2` lớp)

### `wp1897-r1-d1-f05` — **P2** (mang sang từ `dac_ta-1`, nhãn `VÁ HỜ`) · Lớp: `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc`
- **Vị trí đặc tả:** `wp1897-r2.md:26` (`pham_vi_e`), `wp1897-r2.md:102` (`A3.5`), `wp1897-r2.md:120` (`luat_dung`).
- **Mô tả:** Đặc tả sửa phần lớn `f05` nhưng **vá hờ phần xử lý nợ nền `gate-ops` của `t32` dưới hợp đồng `ADR-0060` M3(c) và cổng `packet_loop.py kiem-merge` K6**:
  1. `.claude/dev/chay-cong-windows_test.ps1` là tệp số `5` **nằm trong `write_set`**, và vì đặc tả cố ý giữ nguyên `L1345` (`gate-ops`), ca `t32` của tệp này **chắc chắn vẫn ĐỎ trên `candidate`**.
  2. `wp1897-r2.md:102` (A3.5) kết luận *"tập ca đỏ trên candidate là tập con/bằng tập ca đỏ của base (`0` hồi quy mới theo `ADR-0060` M3(b)/(c))"* — đánh đồng vế **M3(b)** (không hồi quy) với **M3(c)**.
  3. Đo trực tiếp văn bản chuẩn và mã cổng trên `master@679d621a0f2a`:
     - `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:62` (M3(c)): **`(c) ca đỏ thuộc tệp trong write set ⇒ chủ kho quyết.`**
     - `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:234-235`: **`Vế "(c) ca đỏ thuộc tệp trong write set ⇒ chủ kho quyết" giữ nguyên: agent không có quyền chấp nhận ca đỏ ấy, nên câu hỏi mang mã E2 và dòng windows: <head> mien vẫn là câu trả lời của chủ kho.`**
     - `.claude/dev/packet_loop.py:3960-3968` (`k6`): khi `loai == "required"` và vắng `windows: <head> mien` (hoặc `mien_cong: <H> K6 — <lý do>`), cổng đòi **`all(x.get("ket_qua") == "passed" for x in ts)`** — tức nếu `t32` được ghi trung thực là `failed` trong `--windows-json` theo A3.5, **`kiem-merge` K6 sẽ CHẶN CỨNG (`RC_GATE=12`)** trừ khi có dòng miễn hợp lệ của `@ducthangho`.
  4. Cả `pham_vi_e` (`L26`) lẫn `luat_dung` (`L120`) chỉ liệt kê miễn cổng `(K3 / K7 full_mutant_audit / CI Windows)` mà **bỏ sót hẳn `K6` (`windows: <head> mien`)**.
- **Tác động:** Nếu đóng băng `r2`, phiên thi công/land gặp mâu thuẫn trực tiếp giữa A3.5 và cổng `kiem-merge` K6 (hoặc phát sinh nguy cơ loại bỏ `t32` khỏi `--windows-json` trái M3(a)/M3(c)).
- **Hướng khắc phục:**
  1. Ở A3.5 (`L102`), tách rõ: phép đo ghép cặp `base` vs `candidate` chứng minh **M3(b)** (`gate` và `gate-registry` hết lệch, `0` hồi quy mới, chỉ còn đúng nợ nền `gate-ops` ở `t32`); đồng thời vì `t32` thuộc tệp write set `.claude/dev/chay-cong-windows_test.ps1`, theo **M3(c)**, `ADR-0067` và `packet_loop.py kiem-merge` **K6**, agent không tự chấp nhận ca đỏ này mà báo chủ kho `@ducthangho` mã **`E2`** kèm bằng chứng ghép cặp M3(b) để xin quyết định **`windows: <head> mien`** (hoặc `mien_cong: <head> K6 — <lý do>`) neo đúng exact head SHA.
  2. Bổ sung `K6` (`windows: <head> mien` cho nợ nền `t32` `gate-ops` theo M3(c)) vào mục `E2` ở `pham_vi_e` (`L26`) và `luat_dung` (`L120`).

---

### `wp1897-r2-d2-f01` — **P3** (mới ở `dac_ta-2`) · Lớp: `so-lieu-nen-trong-dac-ta-lech-kho-that`
- **Vị trí đặc tả:** `wp1897-r2.md:46, 78, 101, 138`.
- **Mô tả:** Bốn trích dẫn vị trí dòng / số đếm / trạng thái tệp nền trong `wp1897-r2.md` lệch khỏi byte thật của `master@679d621a0f2a` (cùng cơ chế với `f07` ở `dac_ta-1`, phần lớn do chép từ văn xuôi cũ mà chưa đo lại trực tiếp):
  1. **`wp1897-r2.md:101` (A3.4):** ghi `chay-cong-windows.ps1:692 khai KHÔNG CHẠY` và `ci.yml:765 if: runner.os == 'Linux'`. Đo trực tiếp trên `master@679d621a0f2a`:
     - `.claude/dev/chay-cong-windows.ps1:692` là **dòng trống** (sau `}` ở `L691`, trước `# ─── tổng kết ───` ở `L693`); dòng `KHÔNG CHẠY` cho `ci-duong-nhanh selftest` nằm tại **`L684`**.
     - Trong `.github/workflows/ci.yml`, `if: runner.os == 'Linux'` nằm tại **`L762`** (còn `L765` là `run: python ops/ci_duong_nhanh_test.py` của bước `L761–765`).
  2. **`wp1897-r2.md:101` (A3.4):** ghi `ops/ci_duong_nhanh_test.py` *"tạo `17` symlink"*. Đo trực tiếp trên `master@679d621a0f2a`: tệp có `15` lần xuất hiện `symlink_to` (`2` trong hàm trợ giúp `def _symlink` tại `L399, L401` + `13` lệnh gọi trực tiếp), `1` lần `os.symlink` (`L1772`), và `13` lời gọi `_symlink(...)` ⇒ **`27` điểm gọi tạo symlink** (tổng `symlink_to` + `os.symlink` thô là `16`; không chỉ số nào bằng `17`).
  3. **`wp1897-r2.md:78, 138` (`ngoai_pham_vi` và `Liên kết sau packet này`):** ghi *"vá nợ `PyYAML` trần ở `ops/vm/cap-nhat-cong-cu.ps1:403`, `.claude/dev/launcher.py:3772`"*. Đo trực tiếp trên `master@679d621a0f2a`: chỉ `ops/vm/cap-nhat-cong-cu.ps1:403` cài `PyYAML` trần; còn **`.claude/dev/launcher.py:3772` đã ghim sẵn `PyYAML==6.0.3`** (`"cai": {"*": "python -m pip install PyYAML==6.0.3   (dung so voi ci.yml)"}`) — thuộc danh sách nâng pin `6.0.3 → 6.0.5` của `B2b-2`, không phải nợ `PyYAML` trần.
  4. **`wp1897-r2.md:46`:** ghi `Doc-DauVanCi (.claude/dev/chay-cong-windows_test.ps1:1300-1315)`. Đo trực tiếp trên `master@679d621a0f2a`: `function Doc-DauVanCi` nằm tại **`L1293–1322`** và đoạn Python nhúng nằm tại **`L1296–1315`** (`L1300` nằm giữa thân `def nor(x):`).
- **Hướng khắc phục:** Sửa cả 4 trích dẫn theo đúng byte thật của `master@679d621a0f2a`: `chay-cong-windows.ps1:684`, `ci.yml:761-765` (`if: runner.os == 'Linux'` tại `L762`), `27` điểm gọi tạo symlink (`13` `_symlink(...)` + `13` `.symlink_to(...)` + `1` `os.symlink(...)`), tách `.claude/dev/launcher.py:3772` (đang ghim `PyYAML==6.0.3`) khỏi *"nợ `PyYAML` trần"* (`ops/vm/cap-nhat-cong-cu.ps1:403`), và sửa `Doc-DauVanCi` sang `L1293-1322` (thân Python `L1296-1315`).

---

## 6. Bảng lớp (`ADR-0068` / `PROTOCOL_DA_PHIEN.md` §8.3)

Tổng quan: **`2` lớp đã đóng · `2` lớp còn mở** (`2` finding mở: `1` P2, `1` P3; `0` P0, `0` P1).

| `class_slug` | `finding_ids` (lượt 2) | Trạng thái | Mức cao nhất còn mở | Số lần xuất hiện (`ADR-0069` Q4) | Cách vá chung cho cả lớp | Phép kiểm đóng lớp |
|---|---|---|---|---:|---|---|
| `thieu-cap-nhat-dau-van-chay-cong-windows` | `[]` | `dong` | `null` | 1 (`dac_ta-1`) | Đã đóng — cập nhật đủ `L1207`, `L1343`, `L1346`, tổng `+71/-71` và khai rõ nợ nền `L1345` | Đã kiểm chứng `Doc-DauVanCi` & `Doc-DichCi` khớp 100% trên `679d621a0f2a` |
| `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te` | `[]` | `dong` | `null` | 1 (`dac_ta-1`) | Đã đóng — tách trung thực `5` tệp lõi CI vs `5` tệp đồng bộ trong `nang_tran.can_cu`, tách `E2`/`E5`, bổ sung `pham_vi_e`, `luat_dung`, `chua_do_duoc` | Đã đối chiếu `ADR-0053`, `ADR-0067`, `soan-spec/SKILL.md` §4 & L7, `ops/lease_publish.py`, `ci_dang_ky_test.py` |
| `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` | `wp1897-r1-d1-f05` | `mo` | `P2` | 2 (`dac_ta-1`, `dac_ta-2`) | Đồng bộ trọn vẹn A3.5, `pham_vi_e` và `luat_dung` với cả 3 vế `ADR-0060` M3(a)–(c), `ADR-0067` và cổng máy `packet_loop.py kiem-merge` K6 | Đối chiếu `r3`: A3.5 tách rõ M3(b) không hồi quy khỏi M3(c)+K6 bắt buộc hỏi chủ kho `E2` xin `windows: <head> mien` (hoặc `mien_cong: <H> K6 — ...`) cho `t32` thuộc tệp write set; `pham_vi_e` & `luat_dung` có `K6` |
| `so-lieu-nen-trong-dac-ta-lech-kho-that` | `wp1897-r2-d2-f01` | `mo` | `P3` | 2 (`dac_ta-1`, `dac_ta-2`) | Tự đo trực tiếp trên `base_sha` MỌI trích dẫn tệp:dòng, số đếm và trạng thái tệp nền trước khi đóng băng (kể cả số liệu ngoài write set và số liệu chép lại từ báo cáo review) | Đối chiếu trực tiếp trên `679d621a0f2a`: `chay-cong-windows.ps1:684`, `ci.yml:762`/`761-765`, `27` điểm tạo symlink, `launcher.py:3772` không gán "trần", `Doc-DauVanCi` `L1293-1322` (`L1296-1315`) |

---

## 7. Phần chưa đo được và giới hạn kiểm chứng (`chua_do_duoc`)

1. **Phép đo 3 của `ADR-0053` và `ADR-0055` (`git rev-list --first-parent origin/master | grep -qx <L>` trên clone không shallow):** `CHƯA ĐO ĐƯỢC` vì clone chỉ-đọc `C:\Users\ThangHD\tl-work\wp1897-review` là shallow (`--is-shallow-repository = true`, `29` commit first-parent). Phép đo 1 (`rc=0`) và 2 (`rc=128`) đã đo và đạt; cả hai OID khớp `.claude/skills/soan-spec/SKILL.md:174, 182`.
2. **Thực thi `ruff==0.17.8` (bare lint `scripts/tl.py`, `ops/tool_manager/`, `pretooluse_guard.py --kiem-bang`):** `CHƯA ĐO ĐƯỢC` trên máy đo hiện tại vì `ruff` không có trên `PATH` và không gọi mạng LIVE. Các con số đối chứng tĩnh (`12` F821 ở `CLAUDE.md`, `26` lệnh có bảng cờ không rỗng trong `pretooluse_guard.py::_CO_CHO_PHEP`, `49 = 20 + 18 + 11` ca unittest `ops.tool_manager`) đã xác minh khớp.
3. **Các bộ đột biến dài nhiều phút (`scripts/tl.py --selftest`, `ci_dang_ky_test.py phan_chung()`, trọn bộ `ops/ci_duong_nhanh_test.py`, 3 ca `A4` đột biến của `ops.tool_manager`):** `NOT_RUN` theo giới hạn thời gian của chỉ thị `dac_ta-2`.
4. **Chạy trọn `chay-cong-windows_test.ps1` bằng `pwsh`:** `CHƯA ĐO ĐƯỢC` trọn bộ trong sandbox do module cmdlet PowerShell bị hạn chế; đã kiểm AST `Parser::ParseFile` (`0` lỗi cho cả 2 tệp `.ps1`) và chạy trực tiếp đoạn Python nhúng nguyên văn của `Doc-DauVanCi` và `Doc-DichCi` trên `ci.yml` gốc và bản vá.
5. **Trạng thái GitHub Issue/PR/comment/ref từ xa (`#1814`, `#1894`, `#1897`, `ops/lease_publish.py ai-dang-giu` trên mọi nhánh remote `origin/ops/*`):** `CHƯA ĐO ĐƯỢC` do ràng buộc ngoại tuyến không gọi mạng LIVE.