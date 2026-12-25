# Báo cáo Review Đặc tả Độc lập — `wp1897` r3 (Lượt 3 — `dac_ta-3`)

## 1. Thông tin định danh, preflight và môi trường đo

| Trường | Giá trị đo trực tiếp |
|---|---|
| Packet / Issue / Pha | `wp1897` · `revision: 3` · Issue `#1897` · Pha `B2b-1` của Mission `#1814` (`ruff 0.15.15 → 0.17.8`) |
| Loại / Lượt review | `dac_ta-3` (lượt 3 — đối chiếu đóng `2` finding / `2` lớp còn mở từ `dac_ta-2` và rà hồi quy toàn bộ `wp1897-r3.md`) |
| Tệp đặc tả được review | `C:\Users\ThangHD\tl-work\wp1897-bundle-d3\wp1897-r3.md` |
| `spec_sha256` (đo trực tiếp) | `8f98ebb733f8c9a07b5de99613a7a19763b12b7a67a290771d00f4ff0d1dab29` (`27.146` byte, UTF-8, LF, không BOM, kết thúc bằng `\n` — khớp chỉ thị) |
| Bản ghi lượt liền trước (`dac_ta-2`) | `C:\Users\ThangHD\tl-work\wp1897-bundle-d3\dac_ta_2_ket_qua.json` (`sha256: 913b08970aa0d619b71688e9f99059d1d8ce40e0710ad4e1a9ddc334e4360f96` — khớp `wp1897-r3.md:17`; `doi_tuong: 687cdaaa0c57a96513a4b40ae7c7fe332fbe5b1f2540056519e142ae2b976e68`) |
| Repo clone chỉ-đọc | `C:\Users\ThangHD\tl-work\wp1897-review` |
| Exact `base_sha` (`HEAD`) | `679d621a0f2a48bc47a15afc313e052aace76070` (khớp đặc tả và chỉ thị) |
| Exact `HEAD^{tree}` | `d031619d6abad89397755ef389f7d4b7f1215eac` (khớp đặc tả và chỉ thị) |
| `immutable_acceptance_baseline` (`B0`) | `30866b0807c382ffc6df4141e51f3938b1680bb0` (`git cat-file -t` = `commit`, `rc=0`) |
| Trạng thái worktree đầu/cuối | `git -C C:\Users\ThangHD\tl-work\wp1897-review status --porcelain --ignored` = `0` dòng (chỉ đọc tuyệt đối; không ghi/sửa bất kỳ tệp nào trong clone; mọi tệp thử tạm đặt ngoài repo và đã dọn sạch) |
| Thời điểm UTC | `2026-12-24T21:03:00Z` |
| Reviewer identity | `provider: google_antigravity` · `model_family: gemini` · `execution_surface: antigravity` · `transport: machine/local` |
| Môi trường đo | Windows (`Python 3.12` `-B`, `pwsh 7`, `actionlint 1.7.7`); `ruff` không cài trên `PATH` máy đo; ngoại tuyến, không gọi mạng LIVE |
| Kết luận (`ket_luan`) | **`approve`** (`0` P0, `0` P1, `0` P2, `0` P3 — đóng trọn `2/2` lớp còn mở của `dac_ta-2`, tổng `4/4` lớp lịch sử của `wp1897` đã đóng; `0` hồi quy hay lỗi mới) |

---

## 2. Chốt phân loại Review Class và Windows (`ADR-0060` M3)

- **Review Class:** `sensitive` — xác minh trực tiếp bằng `ops/lease_publish.py::_tinh_lop_tu_write_set` trên `master@679d621a0f2a`: trả `'sensitive'` cho cả tổ hợp `10` tệp lẫn từng tệp đơn lẻ (`10/10`). Đặc tả khai `review_class: sensitive` (`L10, L20`) — **ĐẠT**.
- **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
  1. Bước 1 (làn lưu trữ M8): không khớp.
  2. Bước 2 (`*.ps1`, `*.sh`, `.claude/dev/**`, `.github/workflows/**`, và đặc tả khai `windows: required`): **KHỚP → dừng tại bước 2 ⇒ `windows: required`**.
  3. Toàn bộ vế M3(a)–(c) và cổng `packet_loop.py kiem-merge` K6 (`windows: <head> mien` / `mien_cong: <head> K6 — <lý do>`) cho nợ nền `gate-ops` ở ca `t32` thuộc tệp `write_set` `.claude/dev/chay-cong-windows_test.ps1` nay đã được thể hiện đầy đủ và chính xác tại `pham_vi_e` (`L26`), `A3.5` (`L113-116`) và `luat_dung` (`L129`) — **ĐẠT**.

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`dac_ta-2` → `dac_ta-3`, theo `PROTOCOL_DA_PHIEN.md` §8, §8.3 và `ADR-0069` Q5)

Tổng quan chuyển tiếp `dac_ta-2` (`2` lớp mở, `2` finding) → `dac_ta-3`:
- Đã đóng hoàn toàn **`2/2` lớp còn mở** (`|F|/|U| = 2/2 = 100%`):
  - `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` → **`dong`** (`0` finding còn mở)
  - `so-lieu-nen-trong-dac-ta-lech-kho-that` → **`dong`** (`0` finding còn mở)
- Không phát sinh finding hay hồi quy mới (`0` P0–P3). Cả `4/4` lớp lịch sử từ `dac_ta-1` đến `dac_ta-3` đều đã đóng.

| `finding_id_truoc` | `class_slug` | Mức `dac_ta-2` | Nhãn đối chiếu | Bằng chứng tự đo trên `wp1897-r3.md` & `master@679d621a0f2a` |
|---|---|---|---|---|
| `wp1897-r1-d1-f05` | `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` | P2 | **ĐÃ VÁ THẬT** | `wp1897-r3.md` đã đồng bộ trọn vẹn cả 3 vị trí (`pham_vi_e` `L26`, `A3.5` `L113-116`, `luat_dung` `L129`) cùng `ngoai_pham_vi` (`L88`): tách rõ **vế M3(b)** (`docs/adr/0060-dieu-kien-merge-va-moc-ready.md:63`, chứng minh `gate`/`gate-registry` khớp và `0` hồi quy mới trên nền `gate-ops`) khỏi **vế M3(c) & cổng `kiem-merge` K6** (`docs/adr/0060-dieu-kien-merge-va-moc-ready.md:64`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:246-247`, `.claude/dev/packet_loop.py:3972-3982`), khẳng định agent không có quyền tự chấp nhận ca đỏ `t32` thuộc tệp write set `.claude/dev/chay-cong-windows_test.ps1` mà bắt buộc báo chủ kho `@ducthangho` mã `E2` kèm bằng chứng ghép cặp M3(b) để xin dòng miễn `windows: <head> mien` (được `k6` tại `L3977` nhận) hoặc `mien_cong: <head> K6 — <lý do>` (được `MIEN_MA_K` / `_MIEN_RE` / `_doc_mien_cong` / `_ap_mien` tại `L3467-3474, L4015, L4068` nhận) neo đúng exact head SHA. Đã tự đo từng số dòng nguồn trên `master@679d621a0f2a`: tất cả khớp 100%. |
| `wp1897-r2-d2-f01` | `so-lieu-nen-trong-dac-ta-lech-kho-that` | P3 | **ĐÃ VÁ THẬT** | Cả `4/4` trích dẫn lệch của `dac_ta-2` đều đã được sửa chính xác theo byte thật của `master@679d621a0f2a`: (1) `A3.4` (`L112`) sửa thành `.github/workflows/ci.yml:761-765` với `if: runner.os == 'Linux'` tại `L762`, và `.claude/dev/chay-cong-windows.ps1:684` (`KHÔNG CHẠY` cho `ci-duong-nhanh selftest`); (2) `A3.4` (`L112`) sửa thành `27` điểm gọi tạo symlink (`13` `_symlink(...)`, `13` `.symlink_to(...)` trực tiếp và `1` `os.symlink(...)` — xác minh lại trực tiếp bằng `ast.parse` trên `ops/ci_duong_nhanh_test.py`: đúng `13 + 13 + 1 = 27`, ngoài `2` `.symlink_to` nằm trong `def _symlink` ở `L399, L401`); (3) `ngoai_pham_vi` (`L86`) và `Liên kết sau packet này` (`L141`) đã tách `.claude/dev/launcher.py:3772` (*đã ghim `PyYAML==6.0.3`*) khỏi nợ cài `PyYAML` trần tại `ops/vm/cap-nhat-cong-cu.ps1:403`; (4) `Bằng chứng` (`L53`) sửa `function Doc-DauVanCi` thành `.claude/dev/chay-cong-windows_test.ps1:1293-1322` (thân Python nhúng `L1296-1315`). Quét tự động toàn bộ `19/19` trích dẫn `file:line` trong `wp1897-r3.md` đều khớp byte thật trên `master@679d621a0f2a`. |

---

## 4. Kiểm chứng toàn diện `wp1897-r3.md` trên `master@679d621a0f2a` (rà hồi quy & lỗi mới)

### 4.1. Cú pháp K1, dòng khai trần và đủ 12 mục `.claude/skills/soan-spec/SKILL.md` §4

| Hạng mục kiểm chứng | Kết quả tự đo trực tiếp |
|---|---|
| Ngữ pháp K1 (`packet_loop.py::_che_khong_render` & `_spec_merge`) | `CHE_KHONG_RENDER_ERRORS=[]`, `HAS_CR=False`, `HAS_BOM=False`, `DECL_ERRS=[]`, `H1_ERRS=[]`, `K1_packet_id=['wp1897']` (`MATCH=True`), `K1_revision=['3']` (`MATCH=True`) — **ĐẠT** |
| Dòng khai trần (`ADR-0055`, `ADR-0053`, `ADR-0069`) | Đúng `1` dòng `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (`p1=0, p2=128`), `0` dòng `ADR-0052`, `1` dòng `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` (`p1=0, p2=128`), `1` dòng `tran_dung_som: ADR-0069` — **ĐẠT** |
| Đủ 12 mục `soan-spec/SKILL.md` §4 & L1–L7 | Đủ toàn bộ `packet_id`/`revision`/`packet_issue`, `nguon_cap_viec`, `review_class`, `write_set`, `ngoai_pham_vi`, `muc_tieu` (L2), `nghiem_thu` (L3, L6), `tran_*` + `nang_tran`, `luat_dung` (L7, không ngân sách mềm), `pham_vi_e` (`E4` không chạm, `E5` có chạm fail-closed, `E2` tách riêng kèm `K6`), `hinh_dang_ke_thua` (`khong_ap_dung`), `chua_do_duoc` — **ĐẠT** |

### 4.2. Đối chiếu mọi trích dẫn `file:line`, số dòng mục tiêu và băm/dấu vân

- **Toàn bộ `19/19` trích dẫn `file:line` trong `wp1897-r3.md`:**
  - `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:63` (`M3(b)`) và `:64` (`M3(c)`) — **KHỚP 100%**.
  - `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:246-247` (vế M3(c) giữ nguyên, mã `E2`, dòng `windows: <head> mien`) — **KHỚP 100%**.
  - `.claude/dev/packet_loop.py:3972-3982` (`def k6(spec)` đến dòng `_die` cuối hàm) — **KHỚP 100%**.
  - `.claude/dev/ci_dang_ky_test.py:89` (`ops/kiem_dong_wp_gate_test.py`) và `:5286` (`loi_actionlint(WF_DOT_BIEN_DU)`) — **KHỚP 100%**.
  - `.claude/dev/chay-cong-windows_test.ps1:1293-1322` (`function Doc-DauVanCi`, thân Python nhúng `L1296-1315`) và `:1345` (`'gate-ops' = '3382603e4cb1'`) — **KHỚP 100%**.
  - `.github/workflows/ci.yml:761-765` (`if: runner.os == 'Linux'` tại `L762`) và `.claude/dev/chay-cong-windows.ps1:684` (`KHÔNG CHẠY` cho `ci-duong-nhanh selftest`) — **KHỚP 100%**.
  - `.claude/dev/launcher.py:3772` (`PyYAML==6.0.3`) và `ops/vm/cap-nhat-cong-cu.ps1:403` (`PyYAML` trần) — **KHỚP 100%**.
  - `.claude/dev/launcher_test.py:10919-11128` (`6` dòng mock) và `ops/cloud_agent_creds_test.py:918-919` (`2` dòng mock) — **KHỚP 100%**.
- **Toàn bộ `71/71` dòng mục tiêu trên đúng `10/10` tệp write set (quét toàn kho `git grep -l -E '0\.15\.15|01515'` trả đúng `12` tệp sống = `10` tệp write set + `2` tệp mock cô lập):**
  - `.github/workflows/ci.yml`: `6/6` (`193, 196, 207, 1085, 1108, 1111`), LF, không BOM.
  - `.github/workflows/ci-dot-bien-du.yml`: `2/2` (`82, 84`), LF, không BOM.
  - `ops/codex_cloud_setup.sh`: `1/1` (`75`), LF, không BOM.
  - `.claude/dev/chay-cong-windows.ps1`: `1/1` (`382`), LF, không BOM.
  - `.claude/dev/chay-cong-windows_test.ps1`: `3/3` (`1207, 1343, 1346`; giữ `1345` `gate-ops`), LF, không BOM.
  - `ops/ci_duong_nhanh_test.py`: `8/8` (`2289, 2323, 2629, 2688, 2730, 2820, 2904, 2911`), LF, không BOM.
  - `.claude/hooks/pretooluse_guard_test.py`: `9/9` (`102, 110, 118, 121, 123, 366, 608, 613, 959`), LF, không BOM.
  - `.claude/dev/ci_dang_ky_test.py`: `39/39` (`38` dòng `0.15.15` + `L874` `BAM_GATE_REGISTRY`; giữ `L878` `BAM_GATE_NHANH`), LF, không BOM.
  - `ops/tool_manager/khoa_cong_cu.json`: `1/1` (`13`, `11` mục tổng), LF, không BOM.
  - `ops/tool_manager/test_khoa_thuc_te.py`: `1/1` (`20`, `KY_VONG["ruff"]`), LF, không BOM.
- **Kiểm chứng nhanh các số liệu nền & hành vi trên bản sao trong bộ nhớ / thư mục tạm ngoài repo:**
  - `ci_dang_ky_test.bam_gate_registry(ci_new)` = `04baa0e310ff9682467d727b89b0a7d9f599130c997aea57f9905d71edae7889` (cũ `3a7d54b26d667dab3d3dbc10cb98eb6697d42e12e903b65252736b55ab90abe2`); `bam_gate_nhanh(ci_new)` = `00fcbf572255b6279934b41cc7982054a318873277133c0f6fe927225937a912` (không đổi) — **KHỚP 100%**.
  - `Doc-DauVanCi` trên `ci.yml` bản vá: duy nhất `gate` (`63dc12af15ef` → `2ac14592d704`) và `gate-registry` (`25db60055731` → `ee363521ea67`) đổi; `gate-ops` giữ `23ab765cb2b8` (nợ nền lệch `L1345` `3382603e4cb1`) — **KHỚP 100%**.
  - `actionlint 1.7.7` trên bản vá tạm ngoài repo của `.github/workflows/ci.yml` và `.github/workflows/ci-dot-bien-du.yml`: cả hai **`rc=0`**, `0` cảnh báo — **ĐẠT**.
  - Đếm job workflow trên `679d621a0f2a`: `ci.yml` = `39` job (Ubuntu-only) / `69` job (2 nền, gồm `30` job Windows vì `gate-cong-cu` loại mảnh `1..7` và `gate-cong-cu-gop` loại `windows-latest`), `lease-pr.yml` = `1`, `launcher-windows.yml` = `2` (`72` tổng hai nền / `40` Ubuntu-only); số workflow ghim `PyYAML==6.0.3` = `11` (`ops/cong_cu.yaml:49` cũng có lệnh cài `PyYAML==6.0.3`) — **KHỚP 100%**.
  - `ops/tool_manager/theo_doi_nguon.json`: `checked_at_utc = "2026-12-24T08:37:00Z"`, `ruff.latest_released = "0.17.8"`; tổng ca `unittest` `ops.tool_manager` = `20 + 18 + 11 = 49`; `len(bang_dot_bien()) == 60` (`59` + `1` `A3`); `pretooluse_guard._CO_CHO_PHEP` có `26` chương trình không rỗng; `ops/ci_duong_nhanh_test.py` có đủ `t58` và `y01..y16` (`18` hàm gồm `y13b`) — **KHỚP 100%**.
  - Các mục `docs/PROTOCOL_DA_PHIEN.md` được trích dẫn (§3.2 `L218`, §4 `L315`, §8.2 `L941`, §13 `L1411`) đều tồn tại và khớp nội dung — **KHỚP 100%**.

- **Tự kiểm `kiem-verdict` (`ADR-0069` Q5):** `python -B .claude/dev/packet_loop.py kiem-verdict --truoc C:\Users\ThangHD\tl-work\wp1897-bundle-d3\dac_ta_2_ket_qua.json C:\Users\ThangHD\tl-work\wp1897-runs-d3\5d4ff617\ket-qua.json` từ `C:\Users\ThangHD\tl-work\wp1897-review` trả **`rc=0`** với đầu ra dương `kiem-verdict HỢP LỆ: wp1897 dac_ta-3 ket_luan=approve`.

---

## 5. Danh sách Finding còn mở sau `dac_ta-3`

**Không có (`0` finding: `0` P0, `0` P1, `0` P2, `0` P3).**

---

## 6. Bảng lớp (`ADR-0068` / `ADR-0069` Q5 / `PROTOCOL_DA_PHIEN.md` §8.3)

### 6.1. Bảng lớp của lượt `dac_ta-3` (khớp ràng buộc chéo Q5 trong `ket-qua.json` — phủ đúng tập lớp `mo` ở `dac_ta-2` hợp lớp có finding lượt 3)

| `class_slug` | `finding_ids` (lượt 3) | Trạng thái | Mức cao nhất còn mở | Số lần xuất hiện (`ADR-0069` Q4) | Phép kiểm đóng lớp trên `wp1897-r3.md` & `master@679d621a0f2a` |
|---|---|---|---|---:|---|
| `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` | `[]` | `dong` | `null` | 2 (`dac_ta-1`, `dac_ta-2`) | Đã kiểm trực tiếp `pham_vi_e` (`L26`), `A3.5` (`L113-116`), `luat_dung` (`L129`) và `ngoai_pham_vi` (`L88`): tách đủ M3(b) khỏi M3(c)+K6, trích đúng `0060:63-64`, `0067:246-247`, `packet_loop.py:3972-3982`, nêu rõ mã `E2` và cả hai cú pháp miễn hợp lệ (`windows: <head> mien`, `mien_cong: <head> K6 — <lý do>`) |
| `so-lieu-nen-trong-dac-ta-lech-kho-that` | `[]` | `dong` | `null` | 2 (`dac_ta-1`, `dac_ta-2`) | Đã kiểm trực tiếp `19/19` trích dẫn `file:line`, `71/71` dòng mục tiêu, AST `27` điểm tạo symlink (`13 + 13 + 1`), `launcher.py:3772` vs `cap-nhat-cong-cu.ps1:403`, `Doc-DauVanCi` `L1293-1322` (`L1296-1315`), `chay-cong-windows.ps1:684`, `ci.yml:761-765`/`L762` — khớp 100% |

### 6.2. Ghi chú lịch sử các lớp đã đóng từ lượt trước (`dac_ta-2`, không lặp lại trong `bang_lop` của `verdict_lop.v1` theo Q5 ràng buộc chéo 3)

- `thieu-cap-nhat-dau-van-chay-cong-windows`: đã đóng ở `dac_ta-2` (`1` lần xuất hiện ở `dac_ta-1`); xác nhận không hồi quy ở `r3` (`L53, L77, L88, L95, L113-116`, `Doc-DauVanCi` khớp 100%).
- `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te`: đã đóng ở `dac_ta-2` (`1` lần xuất hiện ở `dac_ta-1`); xác nhận không hồi quy ở `r3` (`pham_vi_e` `L22-26`, `nang_tran` `L32-40`, `luat_dung` `L123-131`, `chua_do_duoc` `L133-137`).

---

## 7. Phần chưa đo được và giới hạn kiểm chứng (`chua_do_duoc`)

1. **Phép đo 3 của `ADR-0053` và `ADR-0055` (`git rev-list --first-parent origin/master | grep -qx <L>` trên clone không shallow):** `CHƯA ĐO ĐƯỢC` vì clone chỉ-đọc `C:\Users\ThangHD\tl-work\wp1897-review` là shallow (`--is-shallow-repository = true`). Phép đo 1 (`rc=0`) và 2 (`rc=128`) đã tự đo và đạt.
2. **Thực thi trực tiếp `ruff==0.17.8` (bare lint `scripts/tl.py`, `ops/tool_manager/`, `pretooluse_guard.py --kiem-bang`):** `CHƯA ĐO ĐƯỢC` trên máy đo hiện tại vì `ruff` không cài trên `PATH` và không gọi mạng LIVE.
3. **Các bộ đột biến dài nhiều phút (`scripts/tl.py --selftest`, `ci_dang_ky_test.py phan_chung()`, trọn bộ `ops/ci_duong_nhanh_test.py`, vòng `A4` `60` đột biến của `ops.tool_manager`):** `NOT_RUN` theo giới hạn thời gian của chỉ thị `dac_ta-3` (nền `679d621a0f2a` giữ nguyên so với `dac_ta-2`).
4. **Trạng thái GitHub Issue/PR/comment/ref từ xa (`#1814`, `#1894`, `#1897`, `ops/lease_publish.py ai-dang-giu` trên remote):** `CHƯA ĐO ĐƯỢC` do ràng buộc ngoại tuyến không gọi mạng LIVE.
5. **Tự kiểm `kiem-verdict`:** sẽ chạy ngay sau khi ghi `ket-qua.json` và đối chiếu `rc=0` từ `C:\Users\ThangHD\tl-work\wp1897-review` trước khi kết thúc phiên.