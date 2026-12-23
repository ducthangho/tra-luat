tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: AGY-SUB-MO-PROMPT
packet_id: agy-sub-mo-prompt
ban: r2
thay_the_ban: r1   # sha256 7ad952ca4fffb4d09733bb46bdd58e3a8858b383950967986ddc4799b78c3013 (agy spec lượt 1 REQUEST_CHANGES, 6 lớp)
packet_issue: 1869
trang_thai: nhap              # NHÁP — E2: chủ kho duyệt băm (căn cứ ADR-0067 QĐ2: packet không thuộc Mission có plan_hash đã duyệt hướng).
---

# `agy-sub-mo-prompt` — mở đường gửi prompt của `agy_route.py exec` qua lối O2 (biên bản P0) — bản **r2**

> Chủ kho, phiên `session_015Gtxrcf3umP9p6Gtbm8ooN` (23-12-2026): "Open unblock packet"; "Q1-Q5 theo khuyến nghị. Codex hết
> quota nên dùng agy thay (sub)"; "Unlock reviewer clone". Lời chấp nhận O2: Issue #1869 comment `8008505657`.

## 0. Cách chạy (tự đủ, không trỏ đặc tả khác)

- **Executor** `claude`, model `claude-opus-5-6`, subscription. Trước lượt, trong đúng env của lượt:
  `claude --setting-sources "" auth status --json` phải ra `loggedIn: true`, `authMethod` ∈ {`claude.ai`, `oauth_token`},
  `apiProvider: "firstParty"`. Lệnh: `python3 .claude/dev/launcher.py run --workspace <clone> --expected-repo
  ducthangho/tra-luat --expected-root-commit 394e93468fc8d84ec20938e6df8fb7ab72b2cc37 --expected-head <base>
  --prompt-file <p> --expected-prompt-sha256 <h> --run-root <r> --name <n> --agent claude --json -- env -u ANTHROPIC_API_KEY
  -u ANTHROPIC_AUTH_TOKEN -u TL_ANTHROPIC_API_KEY -u TL_MASTER_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY -u TL_GEMINI_API_KEY
  claude -p <prompt> --model claude-opus-5-6 --permission-mode acceptEdits --output-format json`. Trust Folder: chủ kho
  cho phép (Q5 "theo khuyến nghị") ghi tạm `hasTrustDialogAccepted` cho đúng thư mục clone của lượt trong `~/.claude.json`,
  gỡ ngay sau lượt. `acceptEdits` chặn ghi `.claude/**` ⇒ executor ghi bản vá ra tệp ngoài cây, phiên điều phối áp tay.
- **Reviewer** `google_antigravity`, `gemini-4-neon-xhigh`, đường `sub` trên ASUS qua `dkmt-router`, giữ
  `D:\tl-win\KHOA.txt`: `python .claude/dev/launcher.py run … --json -- python .claude/dev/agy_route.py exec --thu-tu sub --
  -p <prompt> --model gemini-4-neon-xhigh --output-format json`. `launcher.py run` từ chối `--agent` khi gọi
  `agy_route.py`; `agy_route.py` từ chối `--dangerously-skip-permissions` (cờ ngoài danh sách cho phép). **Mở chốt tạm
  (chủ kho duyệt "Unlock reviewer clone"):** khi SHA được review CHƯA chứa bản vá của packet, script
  `mo_cho_review.py` sửa cục bộ dòng hằng của clone reviewer (đặt `P0_BIEN_BAN` theo băm thật của
  `ops/agy/bien-ban-p0.md` trong clone và `O2_CHAP_NHAN = O2_GIOI_HAN_DA_KHAI`); không commit, không đẩy; biên nhận ghi rõ.
  Từ SHA có bản vá, dùng nguyên mã ứng viên. Biên nhận review khai `provider: google_antigravity`, `model_family:
  gemini`, `execution_surface: antigravity`, `transport: machine/local`, kèm `run.json`; `verdict_lop.v1` chỉ hai khoá
  `reviewer: {provider, model_family}`.
- **Nhánh thi công:** rẽ từ `continuation_base`, không kéo các tệp khác của nhánh soạn spec (vd
  `ops/specs/kiem-dong-wp-gate-r1.md`) vào PR. Lease ở nhánh `ops/` riêng (cổng `LEASE_VAO_MAC_DINH`, #1852).

## 1. Phép đo nền (đo 2026-12-23T21:15Z, `origin/master` `bc3ae80`)

| đo cái gì | nơi / lệnh | kết quả |
|---|---|---|
| chốt | `.claude/dev/agy_route.py:39` `P0_BIEN_BAN = O2_CHAP_NHAN = TANG_CUONG_SETTINGS = _CWD_CHAY = None`; `_co_o1_hoac_o2` (`:326`); dừng trước prompt (`:489`) | đường gửi prompt luôn đóng |
| nơi đặt hằng | `rg -n 'P0_BIEN_BAN\|O2_CHAP_NHAN' --glob '!*_test.py'` | chỉ `agy_route.py` |
| `GIOI_HAN_CACH_LY` | `agy_route.py:40`, nhúng vào `bien_nhan_cach_ly.v1["gioi_han"]` (`:319`) | MỘT chuỗi; lệch biên bản P0 (bảy giới hạn) |
| test phụ thuộc | `agy_route_test.py`: `tao_ban` (`:139-150`, mặc định `p0='"P0-TEST"'`, thay NGUYÊN VĂN dòng 39); `:421` và `:576` gán `m.P0_BIEN_BAN='P0'`; `:549-550` đòi `rc==2` "chua duyet O2" trên `MODUN_GOC`; bộ đột biến `main()` (`:736-746`) chỉ chép `agy_route.py` + `ops/cloud_agent_creds.py`; đột biến `B6_tu_bat_o2_chua_duyet` (`:687`), `B6_bo_kiem_lai_bam` (`:685`), `P3_oserror_rc0` | mở O2 ⇒ năm chỗ trên phải sửa cùng packet |
| test khác nạp `agy_route.py` | `.claude/dev/launcher_agy_test.py`, `launcher_agy_api_test.py`, `launcher_agy_run_test.py`; `launcher.py` `thu-agy-api` gọi `agy_route.kiem_lai_bien_nhan` | không sửa; phải xanh lại (N13) |
| biên bản P0 | `ops/agy/bien-ban-p0.md` r2 trên nhánh soạn spec (nháp đầu `d45d1518bcc0a51a08ada26b525a5471f04e89c7`, 2026-12-23T20:54:15Z) | bảy giới hạn, URL O2 |
| lease | `ops/lease_publish.py ai-dang-giu --root .` sau `fetch '+refs/heads/*'` cho đủ 5 đường dẫn write set | `NGƯỜI_GIỮ 0` cả năm |
| lớp review | `ops/lease_publish.py::_tinh_lop_tu_write_set` trên 5 đường dẫn | `sensitive` |
| base | `git merge-base --is-ancestor 6c047b9 origin/master` | tổ tiên; `continuation_base` dự kiến `bc3ae80` |
| kích thước | ước lượng | ~150–250 dòng thêm trên 4 tệp mã/tài liệu (+ tệp spec ~170) ⇒ 5 tệp, dưới cặp trần `ADR-0053` (6 tệp / 450 dòng thêm) |

## 2. Quyết định

| mã | quyết định |
|---|---|
| Q1 | Mở bằng O2. `TANG_CUONG_SETTINGS` giữ `None`. |
| Q2 | **Hợp đồng kiểm băm P0** (hàm riêng, ví dụ `_p0_hop_le()`), dùng trong `_co_o1_hoac_o2()`: (a) `P0_BIEN_BAN` phải là `str`, không `.strip()`, khớp `^([A-Za-z0-9._/-]+)@([0-9a-f]{64})$` (đúng một `@`); (b) đường dẫn là POSIX tương đối: cấm rỗng, cấm `\`, cấm `:`, cấm bắt đầu `/`, cấm thành phần `.`/`..`/rỗng, cấm NUL; (c) gốc là `GOC_KHO` (thư mục kho chứa `agy_route.py`); mọi tầng từ gốc tới đích kiểm `lstat` không phải symlink/junction, và `resolve(strict=True)` nằm trong `GOC_KHO.resolve(strict=True)`; (d) mở tệp MỘT lần, `fstat` phải `S_ISREG`, kích thước ≤ 64 KiB, băm SHA-256 trên byte thô đọc từ chính `fd`; (e) mọi ngoại lệ (`OSError`, `ValueError`, sai kiểu) ⇒ `False`, không traceback; (f) kiểm sát ngay trước khi gửi prompt (giữ vị trí chốt hiện tại ở `lenh_exec`), KHÔNG đưa vào `kiem_lai_bien_nhan()` (vì `thu-agy-api` dùng hàm ấy và bộ test của nó không có tệp P0). |
| Q3 | `O2_CHAP_NHAN = O2_GIOI_HAN_DA_KHAI`; so bằng `==` đúng kiểu `str`. |
| Q4 | `GIOI_HAN_CACH_LY` liệt kê đủ bảy giới hạn của biên bản P0 mục 2 (cùng thứ tự). |
| Q5 | Reviewer agy `sub` trên ASUS, mở chốt tạm như mục 0. |
| Q6 | Biên bản P0 r2 mở rộng giới hạn từ ba lên bảy (kết quả review lượt 1). Lời chấp nhận O2 nguyên văn là cụm `cach ly theo danh muc, chua chung minh day du`; chủ kho xác nhận cụm ấy bao trùm bảy giới hạn khi duyệt băm đặc tả này (E2). |

## 3. `write_set`

- `.claude/dev/agy_route.py`
- `.claude/dev/agy_route_test.py`
- `ops/agy/bien-ban-p0.md`
- `docs/GOI_AGENT_DA_NEN.md` (đoạn "đường gửi prompt của `exec` chỉ mở khi …" và dòng mã thoát kế tiếp nhắc "thiếu O1/O2")
- `ops/specs/agy-sub-mo-prompt-r2.md` (tệp này; chỉ lượt soạn spec ghi)

## 4. `ngoai_pham_vi`

- `.claude/dev/launcher.py` và ba tệp `launcher_agy*_test.py` — không sửa; chỉ chạy lại (N13).
- O1 / `TANG_CUONG_SETTINGS`; đường API (`thu-agy-api`).
- Thu hẹp các giới hạn ở P0 mục 2 (ví dụ quét thư mục của `--project`/`--add-dir`, băm binary sau wrapper): packet riêng.

## 5. `muc_tieu`

1. `.claude/dev/agy_route.py` — đặt `P0_BIEN_BAN` (Q2a, băm thật của biên bản r2 ở SHA ứng viên) và `O2_CHAP_NHAN` (Q3); hàm kiểm Q2; `GIOI_HAN_CACH_LY` theo Q4.
2. `.claude/dev/agy_route_test.py` — sửa năm chỗ ở mục 1 hàng "test phụ thuộc": `tao_ban` tự tạo tệp P0 tạm trong `goc` và mặc định `"<rel>@<sha>"`; `:421`, `:576` dùng P0 hợp lệ (để `:576` lại tới được `kiem_lai_bien_nhan` và đòi đúng thông điệp đổi binary); `:549-550` chuyển sang `tao_ban(p0="None", o2="None")`; `main()` chép thêm `ops/agy/bien-ban-p0.md`; thêm ca N1–N9 và đột biến cho từng nhánh.
3. `ops/agy/bien-ban-p0.md` — bản r2.
4. `docs/GOI_AGENT_DA_NEN.md` — đoạn gửi prompt nói: đường gửi prompt mở qua O2, biên bản `ops/agy/bien-ban-p0.md`, kèm bảy giới hạn tóm tắt.

## 6. `nghiem_thu` (mỗi tiêu chí: phép đo làm nó ĐỎ; ca `ragy_p0_*` trong `agy_route_test.py`)

| # | tiêu chí | đỏ khi (đột biến) |
|---|---|---|
| N1 | `ragy_p0_hop_le_gui_prompt`: P0 khớp băm ⇒ `exec` (agy giả) gửi prompt, `_dem(nk,"run")==1` | `P0_luon_dong` (`_p0_hop_le` trả `False`) |
| N2 | `ragy_p0_doi_byte_dong`: đổi một byte, và riêng ca đổi LF→CRLF ⇒ `rc=2`, stderr `dung truoc prompt`, `_dem(nk,"run")==0` | `P0_bo_kiem_bam` · `P0_doc_text_mode` (đọc `read_text().encode()`) |
| N3 | `ragy_p0_hang_sai_dinh_dang`: mỗi giá trị `None`, `""`, `" ops/agy/bien-ban-p0.md@<sha>"` (khoảng trắng), thiếu `@`, hai `@`, băm 63 / 65 ký tự, băm HOA, đường dẫn rỗng ⇒ đóng | `P0_strip` · `P0_hex_hoa` · `P0_bo_kiem_do_dai` · `P0_cho_hai_at` |
| N4 | `ragy_p0_duong_dan_thoat`: `../x`, `/abs`, `\x`, `C:x`, `a/./b`, `a//b`, NUL ⇒ đóng | `P0_bo_cam_cham_cham` · `P0_bo_cam_tuyet_doi` · `P0_bo_cam_backslash_o_dia` |
| N5 | `ragy_p0_symlink_va_khong_thuong` (POSIX; Windows `BỎ QUA` có ghi lý do): tệp P0 là symlink ra ngoài kho, thư mục cha là symlink, đích là thư mục, đích là FIFO ⇒ đóng, không treo (trần thời gian của ca) | `P0_theo_symlink` · `P0_bo_s_isreg` |
| N6 | `ragy_p0_thieu_tep_va_oserror`: không có tệp, lỗi quyền đọc ⇒ đóng, không traceback | `P0_oserror_mo` |
| N7 | `ragy_o2_khac_chuoi`: `O2_CHAP_NHAN` đổi một ký tự / sai kiểu ⇒ đóng | `O2_bo_so_chuoi` |
| N8 | `ragy_p0_hang_khop_tep_that`: `P0_BIEN_BAN` của `MODUN_GOC` khớp sha256 byte thô của `ops/agy/bien-ban-p0.md` của cây (tính bằng Python `hashlib`, không `sha256sum`) | sửa biên bản mà không đổi hằng |
| N9 | `ragy_gioi_han_khop_bien_ban`: `GIOI_HAN_CACH_LY` có đủ 7 mục; biên bản mục 2 (nối dòng trong mục, gom khoảng trắng) có đủ 7 mục đánh số 1–7 và cụm `cach ly theo danh muc, chua chung minh day du`, và mục 3 chứa `#issuecomment-8008505657` | bớt một giới hạn ở một bên |
| N10 | các ca có sẵn sau khi sửa: `ragy_khong_chay_duoc_agy` và `ragy_b1_san_phien_ban_va_bien_nhan` xanh; đột biến có sẵn `B6_tu_bat_o2_chua_duyet`, `B6_bo_kiem_lai_bam`, `P3_oserror_rc0` vẫn GIET đúng ca đích | một đột biến có sẵn sống/HONG |
| N11 | `python .claude/dev/agy_route_test.py` (`python` hoặc `python3`) xanh trọn, dòng tổng khớp regex `MOI`, bảng đột biến giết hết, không HONG; sau bộ test `pgrep`/`Get-CimInstance` không còn tiến trình agy giả của bộ | ca đỏ / sống / tiến trình sót |
| N12 | `python .claude/dev/ci_dang_ky_test.py --chay .claude/dev/agy_route_test.py` (cú pháp chạy một tệp của bộ ấy) xanh | dòng tổng đổi định dạng |
| N13 | `launcher_agy_test.py`, `launcher_agy_api_test.py`, `launcher_agy_run_test.py` xanh trên ứng viên, delta đỏ so nền = 0 | hồi quy |
| N14 | `docs/GOI_AGENT_DA_NEN.md`: lấy đoạn chứa "đường gửi prompt của `exec`" (nối dòng trong đoạn, bỏ backtick, gom khoảng trắng). Vế âm: không còn `chỉ mở khi có O1 hoặc biên bản P0`; vế dương: chứa `mở qua O2` VÀ `ops/agy/bien-ban-p0.md`. L6(b): ngắt dòng lại vẫn xanh, đổi `O2` thành `O1` thì đỏ | thiếu một vế |
| N15 | Windows M3 `required` (chạm `.claude/dev/**`): ASUS, hai lượt nền `bc3ae80`/ứng viên dựng trong cùng một lệnh, mỗi lượt chạy N11 và N13, có danh sách test ID kèm kết quả, 0 `skipped`/`not_run` ngoài ca đã khai `BỎ QUA` Windows (N5), >0 ca; đỏ ứng viên ⊆ đỏ nền; ca đỏ thuộc write set ⇒ chủ kho quyết (E2) | thiếu vế (a)/(b)/(c) |
| N16 | `full_mutant_audit` (`ADR-0060` M9, K7): run `ci-dot-bien-du.yml` `success` đúng head, MỌI job `success` | run đỏ / một job đỏ |
| N17 | Canary sau land: phiên điều phối, trong 24h sau merge, trên ASUS, clone `master` ở merge commit, KHÔNG mở chốt tạm: `python .claude/dev/launcher.py run … -- python .claude/dev/agy_route.py exec --thu-tu sub -- -p "OK?" --model gemini-4-neon-xhigh --output-format json`. Bằng chứng đọc lại: `run.json` có `agy_route_sha256` = sha256 `agy_route.py` ở merge commit, `ma_thoat 0`; stderr có `agy_route: duong=sub`; stdout là JSON hợp lệ có `response`. Ghi lên Issue #1869. `chưa đo được` tới lúc ấy | rc≠0 / thiếu một bằng chứng |

**Chạy thử trên nền `bc3ae80`** (L6): N1–N9 là ca MỚI ⇒ "chưa làm"; N8, N9 đo trên nền: hằng `None` ⇒ ĐỎ; N10–N13 xanh
sẵn theo hành vi cũ (sẽ đổi ở N10 do sửa fixture); N14 vế dương ĐỎ trên nền.

## 7. `nang_tran` — RỖNG (ADR-0069 Q3: chạm trần thì thu hẹp/tách).

## 8. `luat_dung`

- PROTOCOL §12, `ADR-0069` Q2–Q4, `ADR-0060`.
- **E2** — duyệt băm đặc tả này (`ADR-0067` QĐ2: không thuộc Mission có `plan_hash` duyệt hướng); mang theo: băm, verdict
  approve, câu Q6.
- **E2** — Windows ASUS offline quá 24h, hoặc ca đỏ thuộc write set ở N15; mang theo: log hai lượt, tập test ID đỏ.
- **E2** — không chạy được `full_mutant_audit`; mang theo: run id và lỗi.
- **E2** — thiếu quyền mở Issue kế nhiệm khi phải tách (`ADR-0069` Q3); mang theo: trục đã chạm, mức đã dùng, phần còn lại.
- **E3** — phát hiện bằng chứng mâu thuẫn với lời chấp nhận O2 (vd chủ kho rút lại); mang theo: bằng chứng.

## 9. `pham_vi_e` — Không chạm E4, E5.

## 10. `hinh_dang_ke_thua` — `khong_ap_dung`.

## 11. `chua_do_duoc` — N17; lượt review đặc tả chạy với chốt mở tạm trong clone reviewer (mục 0).

## 12. Review đặc tả lượt 1 (agy `gemini-4-neon-xhigh`, đường `sub` trên ASUS, r1 `93d48ca`) — REQUEST_CHANGES, xử lý ở r2

| class_slug | mức | xử lý |
|---|---|---|
| `bien-ban-p0-lech-ma-va-thieu-gioi-han` | P1 | biên bản P0 viết lại theo mã `bc3ae80` (mục 1.1–1.5), giới hạn từ ba lên bảy; `GIOI_HAN_CACH_LY` đồng bộ (Q4, N9) |
| `thiet-ke-kiem-bam-p0-ho-bien` | P1 | Q2 hợp đồng (a)–(f); N3–N6 |
| `bo-sot-anh-huong-fixture-va-dot-bien-test` | P1 | mục 1 + mục tiêu 2 kê năm chỗ; N10, N13 |
| `tieu-chi-nghiem-thu-thieu-rang-va-bo-sot-muc-tieu` | P1 | N14 cho tài liệu; mỗi nhánh một đột biến có tên; Python thay `sha256sum`; N15–N17 đủ vế |
| `so-do-moc-git-va-tham-chieu-sai-lech` | P2 | mốc đo lại 21:15Z; SHA đầy đủ; mục 0 tự đủ; nhánh thi công rẽ từ base; sửa câu cờ bị từ chối |
| `khai-bao-e-va-luat-dung-chua-khop-l7` | P2 | mã E2/E3 kèm vật mang theo |
