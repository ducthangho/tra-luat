# Review đặc tả lượt 1 · `wp2065` r1 · #2065

**`changes_requested`** · 0 P0, 0 P1, 3 P2, 2 P3.

Ý tưởng kẹp M–G–M giảm đáng kể diện mã so với hướng bọc từng tầng của `-7` (+144/−2 dòng thay vì chạm trần +450), và chặn được sự cố hạ tầng 100% tất định một lần hoặc kéo dài trên ca `sr1985_` khi so bản trung tính. Tuy nhiên, còn **ba lỗi P2 mở** cần sửa trước khi đóng băng:

1. **`F01` (`mgm-signature-instability`, P2):** `_gd_dau` chỉ khử `[0-9a-f]{12,64}` nên từ chối điểm một cách hệ thống (đổi thành `TIN_DUNG_GIA`) đối với các đột biến sản phẩm thật có đường dẫn tạm, hex chữ hoa (như `_RE_SPEC_REF` nhận `A–F` qua `b3_oid_hoa`) hoặc hex rút gọn `< 12` ký tự (`m[2][:7]`).
2. **`F02` (`acceptance-observation`, P2 — lớp kế thừa từ `-7`, lên lần tính 3):** Nghiệm thu A2 (`bon_duong.py`), A3 (`rang.py`), A4 (`dot_bien.py`) và ca canh G2 (`_gd_kep_mgm`) đều có lỗ hổng quan sát cho kết quả `ok`/`TIN_DUNG_GIA`/`GIET` giả khi dựng kho sập (`CliSapDo`), khi bỏ hàng canh G2 hoặc khi phá ruột kẹp M–G–M.
3. **`F03` (`mgm-fault-model-contract`, P2):** `BoQua` không có `OSError` vẫn ra `GIET` ở `_chay_mot_luot` (khác `ds1899_` ngay cùng dòng 9323) nên lộ đường 2 ra L1; *Điều được hứa* vế 1 sai câu chữ so với `ngoai_pham_vi`; vế 2 ngầm giả định sự cố đơn luôn hỏng 100% tất định và L1 đánh giá thấp sự cố tranh chấp tài nguyên liên tục một đợt (hàng 7) cộng với gom chữ ký 8 lời gọi git ở `sr1985_goi_d4`.

Hai lỗi **P3** (`F04`, `F05`) về tính chạy được trên máy Executor Windows (A6 `python3 -m ruff`, A3 `song song`, làm rõ bằng chứng P0) và lệch docstring `_sr_cham_ha_tang`.

**Lưu ý ADR-0069 Q4.2 & Q6:** `F02` đưa lớp kế thừa `acceptance-observation` lên **lần tính thứ 3** (2 kế thừa từ `-7` + 1 ở `dac_ta` lượt 1). Phiên điều phối phải dừng vá để xét lại cách làm và ghi một mục sổ `uy_quyen_quyet_dinh.v1` (`loai: xet_lai_cach_lam`) mới neo `lop=acceptance-observation loai=dac_ta luot=1` trước lượt kế tiếp (chưa chạm lần 5 dừng cứng).

---

## Đối tượng, danh tính và phạm vi

- **Áp luật:** `ADR-0060` (M1–M3, M5–M9, M12), `ADR-0068` (INV-12 review theo lớp), `ADR-0069` (Q1–Q6), `ADR-0072` (Q1–Q4), `ADR-0067` (E1–E5), `ADR-0053`, `ADR-0055`, `docs/PROTOCOL_DA_PHIEN.md` (§3.2.1, §7, §8, §8.3, §12).
- **Kho đọc `GOC\kho`:** HEAD `be9e16dc668bdd343e31421550a9f2e7a2a1d2c0` (khớp yêu cầu; worktree sạch; non-shallow).
- **Đặc tả:** `ops/specs/wp2065-r1.md`, SHA-256 `9685658f0d8596caa06b4f989afbbdcfb0d6755c03e2489af4899da33eaebfd1` (khớp yêu cầu).
- **Bốn tệp kèm trong `kho\ops\specs\wp2065\`** (đều khớp SHA-256 đặc tả khai):
  - `noi-dung-r1.patch`: `5a68510d8e0b9d7752b91a7ac0b00a9d8b129b4af8d69733f04fb2d88e136fe5`
  - `bon_duong.py`: `39a8d3779ff92d67267e1bed01a16b898f10414d15d77f084bc6d60e3fff773f`
  - `rang.py`: `437519f02fd4750f17ead4c165d404106029561d7772eb72f367e7edfe0fec08`
  - `dot_bien.py`: `8ecbc741963c47c771ce4f941cd64eae951601a7335c3c8c95c05c4841f322b4`
- **Cây chạy `GOC\cay-H`:** HEAD `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`, bẩn đúng 1 tệp `.claude/dev/packet_loop_test.py` khớp `noi-dung-r1.patch` (`git patch-id --stable`: `4249c4b339278416eaf60644ca0b4c4f80775171`, `git diff --numstat`: `144` thêm / `2` xoá). Không sửa `kho` hay `cay-H`; mọi bản sao thử nghiệm chạy tạm trong `GOC\rv1` rồi dọn sạch.
- **Reviewer (model đã chạy):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Model (tên đọc được): Gemini thế hệ mới (cấu hình mức suy luận rất cao trong phiên chạy; mức bằng chứng họ model: tự khai theo cấu hình phiên, không có biên nhận đo máy độc lập cho model ID phục vụ — yếu hơn `do_may` theo `PROTOCOL §8` / `ADR-0065`).
- **Môi trường đo:** Windows 64-bit, Python `3.12.10` (`MSC v.1943 64 bit AMD64`), Git `2.56.0.windows.4`, chạy tuần tự từng lệnh trong sandbox chuẩn (không gọi mạng, không bypass sandbox theo `PROTOCOL §8.1`).
- **Rào cản sandbox đã đo:** Trong Windows AppContainer sandbox của phiên này, `C:\Program Files\Git\usr\bin\sh.exe` trả mã thoát `3221225794` (`0xC0000142`, `STATUS_DLL_INIT_FAILED`), nên `git push` cục bộ (`git-receive-pack` qua `sh.exe`) trả `rc=128` (`fatal: Could not read from remote repository`). Mọi ca dùng `_d1106_kho` (`sr1985_goi_d4`, 25 ca `sr1985_n1_*`, và 4/15 hàng của `gd2065_kep_mgm`) bị `CliSapDo` ở bước dựng kho trong sandbox này và được tách rõ sang `KHÔNG ĐO ĐƯỢC` cho phần hành vi thật của chúng; toàn bộ các ca không gọi `git push` (`sr1985_n2_dong_nhat_bo_thu`, `sr1985_tiem_loi_git`, 11/15 hàng `gd2065_kep_mgm`, `sr1985_cham_ha_tang`, hai ca `moc_`, và 3 thí nghiệm đột biến thật/phản chứng) đều chạy đầy đủ.

---

## Bảng đo thực tế

Tất cả lệnh chạy Python trên cây H đều đặt `PYTHONPATH=F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065\cay-H\.claude\dev`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, chạy tuần tự từng lệnh một.

| # | Mục tiêu | Lệnh rút gọn | rc | Kết quả phân loại & dòng ra thật |
|---|---|---|---:|---|
| M1 | Preflight SHA, băm tệp | `git -C kho rev-parse HEAD`, SHA-256 `wp2065-r1.md` & 4 tệp `ops/specs/wp2065/*` | 0 | `passed`: `kho` = `be9e16dc...d2c0` (sạch); `wp2065-r1.md` = `9685658f...bfd1`; 4/4 tệp kèm khớp băm; `cay-H` = `c2bd2a89...a7d9` (`M .claude/dev/packet_loop_test.py`) |
| M2 | Kiểm OID ADR-0055, ADR-0053 & A1 | `git cat-file -e L:<adr>`, `L^1:<adr>`, `rev-list --first-parent origin/master`; `git -C cay-H diff HEAD \| git patch-id --stable`; `--numstat` | 0 | `passed`: ADR-0055 (`d2e3052d...`: `0`/`128`/`True`), ADR-0053 (`8ab10079...`: `0`/`128`/`True`), `is-shallow=false`; A1 `patch-id=4249c4b339278416eaf60644ca0b4c4f80775171`, `numstat=144 2 .claude/dev/packet_loop_test.py` |
| M3 | Classifier Review Class | `lease_publish._tinh_lop_tu_write_set([{"type":"exact","path":".claude/dev/packet_loop_test.py"}])` | 0 | `passed`: trả `sensitive` (khớp frontmatter) |
| M4 | Số đếm nền B, H & 2 ca `moc_` | Nạp `packet_loop_test.py` ở `kho` (= `c2bd2a89`) và `cay-H`; chạy `chay_suite` cho 2 ca `moc_` | 0 | `passed`: B có `CASES=2113` (29 `sr1985_`), `MUTANTS=2392` (0 nhắm `sr1985_`); H có `CASES=2114`, `MUTANTS=2403` (4 `gd2065_sp_*` nhắm `sr1985_`, 7 `gd2065_t_*`); 2 ca `moc_` đều `SONG` (`None`) |
| M5 | Chẩn đoán sandbox `git push` | `GIT_TRACE=1 git push origin master` trong `rv1`; `sh.exe -c "echo hi"` | 0 (py) / 128 (git) / 3221225794 (sh) | Xác định nguyên nhân gốc trong sandbox: `git push` gọi `C:/Program Files/Git/usr/bin/sh.exe -c 'git-receive-pack ...'` ⇒ `sh.exe` trả `3221225794` (`0xC0000142`). Không dùng bypass |
| M6 | **A2** (`bon_duong.py`) | `python -W ignore kho\ops\specs\wp2065\bon_duong.py GOC\cay-H` | 1 | `failed` (do sandbox `git push` + lỗi quan sát): 2 `sach` (`N2`, `I`) = `SONG`; 3 `sach` (`G`, `n1_dung`, `n1_mien_kep`) = `TIN_DUNG_GIA` (`CliSapDo: git push rc 128`); 5 lượt tiêm `N2`/`I` (`1 git`, `2 BoQua` ×2, `3 OSError` ×2) đều trả `TIN_DUNG_GIA` với dòng **`sản phẩm nguyên vẹn, không có gì để giết`** (không chạy kẹp M–G–M); `2b BoQua tu OSError` = `BO_QUA`; dừng ở `3 OSError` trên `goi_d4` với `AssertionError` tại `assert len(hit)==1` (4 lượt sau không chạy -> `not_run`) |
| M7 | **A3** (`rang.py 0 4`) | `python -W ignore kho\ops\specs\wp2065\rang.py 0 4` | 0 | 6 `ok` (`tt sach`, 2 `GIOI HAN` trên `N2`/`I`, `H03`, `B05`, `B11`); 3 `LECH` do sandbox `git push` (`GIOI HAN goi_d4`, `D06`, `D13` -> `KHÔNG ĐO ĐƯỢC` hành vi thật) |
| M8 | **A3** (`rang.py 1 4`) | `python -W ignore kho\ops\specs\wp2065\rang.py 1 4` | 0 | 5 `ok` thật (`tt loi luot 1` `N2`/`I` `[1]`, `A02`, `B07`, `B09b`); **1 `ok` GIẢ (`ok tt loi luot 1 goi_d4 TIN_DUNG_GIA []`)** dù `goi_d4` sập dựng kho và tiêm 0 lần; 3 `LECH` do sandbox `git push` (`A05`, `D07`, `D11`) |
| M9 | **A3** (`rang.py 2 4`) | `python -W ignore kho\ops\specs\wp2065\rang.py 2 4` | 0 | 5 `ok` thật (`tt loi 1-3` `N2`/`I` `[1, 2, 3]`, `H04`, `B08`, `B02`); **1 `ok` GIẢ (`ok tt loi 1-3 (keo dai) goi_d4 TIN_DUNG_GIA []`)**; 3 `LECH` do sandbox `git push` (`D03`, `D08`, `X08`) |
| M10 | **A3** (`rang.py 3 4`) | `python -W ignore kho\ops\specs\wp2065\rang.py 3 4` | 0 | 6 `ok` thật (`tt loi 1,2` `N2`/`I` `[1, 2]`, `H05`, `B04`, `B20`, `A02 + loi luot 1` `N2` `[1]`); **1 `ok` GIẢ (`ok tt loi 1,2 goi_d4 TIN_DUNG_GIA []`)**; 2 `LECH` do sandbox `git push` (`D04`, `D10`) |
| M11 | **A4** (`dot_bien.py`, 4 đột biến) | `python -W ignore kho\ops\specs\wp2065\dot_bien.py gd2065_sp_n2 gd2065_sp_i gd2065_t_khong_kep gd2065_t_bo_goc` | 0 | Nền `sr1985_n1_dung` **ĐỎ** (`0/1 đạt`, `CliSapDo: git push rc 128`), `TỔNG: 1 lỗi`, kết quả hàm `(1, ['sr1985_n1_dung'], False, 2)`, nhưng vẫn in **4/4 `ok`** (`gd2065_t_bo_goc`, `gd2065_t_khong_kep`, `gd2065_sp_n2`, `gd2065_sp_i` → `giết 1 ca đích · 3 đối chứng khác họ còn sống`) |
| M12 | **A5** (một phần) | `chay_suite(T.CANONICAL, td, {"gd2065_kep_mgm", "sr1985_cham_ha_tang"})` | 0 | `sr1985_cham_ha_tang => SONG None` (lưu ý: các hàng đụng `G`/`D` trong HT đòi `TIN_DUNG_GIA` nên cũng qua dưới `git push` rc 128); `gd2065_kep_mgm => GIET "AssertionError: gd kẹp lệch: doc_tep_mot_lan ... doc_tep_keo_dai ... that_g ... that_n1 ..."` (11/15 hàng không dùng `git push` đều đạt; 4/15 hàng `_d1106_kho` sập `git push` rc 128 và bị biến thành `GIET` ngay trên `CANONICAL`) |
| M13 | **A6** (Ruff) | `python -m ruff --version`; `shutil.which("ruff")`, `shutil.which("python3")` | 1 | `KHÔNG ĐO ĐƯỢC`: `No module named ruff`; `shutil.which("ruff") = None`; `python3` trỏ stub `WindowsApps\python3.EXE`. Đã kiểm tĩnh AST + rà `import shutil` (L30, L10584, L11942, L18757 — cục bộ trong hàm, không trùng cấp module) |
| M14 | **Thí nghiệm 1** (3 đột biến thật bị từ chối điểm) | Chạy `M-PATH`, `M-SHORT-OID`, `M-UPPER-OID` trên bản sao `packet_loop.py` trong `rv1` qua `_chay_mot_luot` và `chay_suite` | 0 | Cả 3/3: `_chay_mot_luot` = **`GIET`**, `chay_suite` = **`TIN_DUNG_GIA`** (`đỏ không lặp lại cùng dấu hiệu`). Riêng `M-UPPER-OID` làm `kiem-dong-wp` trả `None` ở `b3_oid_hoa` (lọt cổng D4) nhưng vẫn bị `_gd_kep` bác |
| M15 | **Thí nghiệm 2A** (phá ruột kẹp M–G–M; `BoQua` L1; `rang.py` khi `ENOSPC`) | Chạy trong `rv1`: bản `packet_loop_test.py` bỏ cả 3 vế `ra[0]`, `ra[1]/_gd_dau`, `_TinDungGia`; tiêm `BoQua` lượt 1 & 3; tiêm `ENOSPC` ở `_g` cho `N2` | 0 | (1) Bản phá ruột kẹp vẫn ra `TIN_DUNG_GIA` (`sản phẩm nguyên vẹn`) ở đường 2 & 3 như `bon_duong.py`; (2) `_chay_mot_luot` trả `GIET` cho `BoQua` không `OSError` và `chay_suite` trả **`GIET`** dưới L1 (1, 3); (3) `ENOSPC` ở `_g` cho `N2` làm phép kiểm `h == "TIN_DUNG_GIA"` của `rang.py` trả `True` với 0 lần tiêm git |
| M16 | **Thí nghiệm 2B** (A4 sau khi xoá hàng canh G2) | Trên bản sao trong `rv1`, xoá cả `git_keo_dai` và `doc_tep_keo_dai` khỏi `_gd_kep_mgm`, chạy `M.chay` như `dot_bien.py` cho `gd2065_t_bo_goc` | 0 | Vẫn in **`ok gd2065_t_bo_goc → giết 1 ca đích · 3 đối chứng khác họ còn sống`** dù hai hàng canh của `gd2065_t_bo_goc` đã bị xoá sạch |
| M17 | **Thí nghiệm 3** (độ dài đường dẫn & tranh chấp gián đoạn) | Đo `max(len(relpath))` dưới `tmp` cho `sr1985_cham_ha_tang` & `gd2065_kep_mgm`; mô phỏng 1 cửa sổ tranh chấp liên tục làm `ls-tree` hỏng gián đoạn (trúng lượt 1 & 3, lọt lượt 2) trên bản trung tính | 0 | Đường dẫn tương đối dài nhất: `sr1985_cham_ha_tang` = **163**, `gd2065_kep_mgm` = **156** (khớp `chua_do_duoc`); cửa sổ tranh chấp gián đoạn ra **`GIET`** trên `sr1985_tiem_loi_git` |
| M18 | Kiểm cổng ADR-0067 trên `c2bd2a89` | Quét `ops/lease_publish.py` và `.claude/dev/packet_loop.py` | 0 | `lease_publish`: `uy_quyen_thuong_truc=False`, `cap_lease=False`; `packet_loop`: `tu_merge=False`, `delegated_audited=False`, `mien_p3=True`. Xác nhận `pham_vi_e` đúng hiện trạng cổng |
| M19 | Kiểm `dac_ta-1.json` & sạch cây | `python kho\.claude\dev\packet_loop.py kiem-verdict rv1\dac_ta-1.json`; `git status --short --ignored` trên `kho` và `cay-H` | 0 | `passed`: `kiem-verdict HỢP LỆ: wp2065 dac_ta-1 ket_luan=changes_requested`; `kho` sạch hoàn toàn; `cay-H` giữ nguyên 1 tệp `packet_loop_test.py` cùng `patch-id` |

Tóm tắt trạng thái đo trên tập lệnh mục 4 của prompt:
- `passed`: M1–M4, M14–M18, 2 ca `moc_` của A5, 11/15 hàng `gd2065_kep_mgm`, 22/36 hàng `rang.py` (`ok` thật), `sr1985_cham_ha_tang` (`SONG`, có lưu ý caveat sandbox).
- `failed`: M6 (`bon_duong.py` rc=1 vì sandbox `git push` + `assert len(hit)==1`), 4/15 hàng `gd2065_kep_mgm` (sandbox `git push`), 3/36 hàng `rang.py` in `ok` giả (`goi_d4` `[]`).
- `not_run`: 4 lượt cuối của `bon_duong.py` (dừng sớm ở `assert`), 7/11 đột biến còn lại của `dot_bien.py`, 28/29 ca `sr1985_` lẻ ở A5, A7, A8.
- `KHÔNG ĐO ĐƯỢC`: hành vi thật của các ca dùng `_d1106_kho` (`sr1985_goi_d4`, `sr1985_n1_*`, 4 hàng của `gd2065_kep_mgm`) trong Windows AppContainer sandbox (`sh.exe` `0xC0000142`), và A6 (`No module named ruff`).

---

## Finding

### F01 · `mgm-signature-instability` · **P2**

- **Vị trí:** `ops/specs/wp2065-r1.md` (mục `muc_tieu` G1, dòng 97–101; mục `Chọn phương án`, dòng 78–92); `ops/specs/wp2065/noi-dung-r1.patch` (dòng 41, 58: `_gd_dau` và kiểm dấu hiệu ở `_gd_kep` tại `.claude/dev/packet_loop_test.py:9341, 9358`).
- **Nguyên nhân lớp & quét cả lớp:** `_gd_kep` đòi `_gd_dau(ra[1]) == _gd_dau(v1)` với duy nhất một phép thay `_gd_dau = lambda v: re.sub(r"[0-9a-f]{12,64}", "<hex>", str(v))`. Phép so chuỗi thô này **từ chối điểm một cách hệ thống** (`TIN_DUNG_GIA: đỏ không lặp lại cùng dấu hiệu`) mọi đột biến sản phẩm thật phát sinh bất kỳ token biến đổi nào ngoài `[0-9a-f]{12,64}` trong thông điệp `ChotSr1985`. Quét toàn bộ 29 ca `sr1985_` thấy đủ **ba nhánh biểu hiện cùng lớp**:
  1. **Đường dẫn thư mục tạm động** (`tmp`, `km-XXXXXXXX`, `sr-XXXXXXXX`, `c1106-XXXXXXXX`): mọi đột biến làm `_kiem_spec_ref` ném ngoại lệ chứa `root` (ví dụ lỗi bảo mật đọc working tree `(root / duong).read_bytes()` thay vì `git cat-file blob` ⇒ `FileNotFoundError` qua `_sr_pl_do` dòng 21469) hoặc làm `_sr_n1` sai `rc` với `stderr` chứa đường dẫn tệp tạm `cmt.json`/`bb.yaml`/`ls.yaml` (`_sr_n1` dòng 21555). **Bị từ chối 100% ở cả Linux lẫn Windows**, kể cả khi hai lượt chạy trong cùng một mili-giây.
  2. **Hex chữ hoa `[0-9A-F]{40}` (hoặc con trỏ `0x0000...` trên Windows):** Đột biến nới `_RE_SPEC_REF` (`packet_loop.py:3746`) thành `[0-9A-Fa-f]{40}` cho phép `spec_ref` mang OID chữ hoa lọt qua D4 (hàng `b3_oid_hoa` trả `None` thay vì `spec_ref_sai`). `sr1985_n2_dong_nhat_bo_thu` bắt được nhưng vết `vet` mang `o['C'].upper()` (40 hex hoa), không khớp `[0-9a-f]{12,64}`. Hễ M1 và M2 khác giây (100% trên Windows vì N2 mất ~10s/lượt; ngẫu nhiên trên Linux khi sang giây), `o['C'].upper()` đổi ⇒ **`TIN_DUNG_GIA`**. (`rang.py` `H04` không bắt được vì chỉ thay từ `def _kiem_spec_ref` trở xuống, trúng `spec_hash` hằng số thay vì `_RE_SPEC_REF`.)
  3. **Hex rút gọn `< 12` ký tự (`m[2][:7]`..`m[2][:11]`):** Đột biến sửa `commit {m[2][:12]}` thành `commit {m[2][:7]}` (đúng `core.abbrev=7` của kho) tại `packet_loop.py:4578` khiến `sr1985_tiem_loi_git` chứa 7 hex động không khớp `{12,64}` ⇒ **`TIN_DUNG_GIA`** khi M1 và M2 khác giây.
- **Hậu quả cụ thể:** Các đột biến sản phẩm thật — gồm cả lỗi bảo mật nghiêm trọng như đọc working tree thay vì commit ghim và chấp nhận OID chữ hoa qua D4 — bị kẹp M–G–M hạ thành `TIN_DUNG_GIA`, làm bộ đột biến báo lỗi giả hoặc mất răng đúng ở các ca `sr1985_`.
- **Cách tái hiện chạy được (đã chạy tại M14, `rv1`, rc=0):**
  Trên bản sao `packet_loop.py` trong `rv1`, thay một chỗ mỗi lượt rồi so `T._chay_mot_luot` với `T.chay_suite`:
  - `M-PATH`: `rc, b = _git_do(root, "cat-file", "blob", blob[1].decode())` → `rc, b = 0, (root / duong).read_bytes()` trên `sr1985_n2_dong_nhat_bo_thu` ⇒ `_chay_mot_luot`: **`GIET`**, `chay_suite`: **`TIN_DUNG_GIA`** (`đỏ không lặp lại cùng dấu hiệu`, lệch `t2\sr1985_n-...\sr-...` với `t2\km-...\c\sr1985_n-...\sr-...`).
  - `M-SHORT-OID`: `commit {m[2][:12]} không có đúng một tệp thường` → `commit {m[2][:7]} không có đúng một tệp thường` trên `sr1985_tiem_loi_git` ⇒ `_chay_mot_luot`: **`GIET`**, `chay_suite`: **`TIN_DUNG_GIA`** (`714420f` vs `43375d7`).
  - `M-UPPER-OID`: `_RE_SPEC_REF = r"(refs/heads/[^\s@:\\]+)@([0-9a-f]{40})"` → `...@([0-9A-Fa-f]{40})"` trên `sr1985_n2_dong_nhat_bo_thu` ⇒ `_chay_mot_luot`: **`GIET`** (`b3_oid_hoa`: `kiem-dong-wp` trả `None`), `chay_suite`: **`TIN_DUNG_GIA`**.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* `_gd_dau` / `_gd_kep` (`.claude/dev/packet_loop_test.py`), bảng canh `_gd_kep_mgm` (G2), đột biến giàn G3, và `rang.py` (A3); cập nhật mục `muc_tieu` G1 và *Chọn phương án* của đặc tả.
  - *Vá thế nào:* Hai hướng: (a) *Rẻ nhất:* truyền đường dẫn gốc lượt chạy (`tmp`, `d`, `script.parent`) vào `_gd_dau` để thay nguyên đường dẫn tạm và tên thư mục sinh bằng `mkdtemp` (`(?:k[gm]|sr|c1106|d1106)-[A-Za-z0-9_-]+`) thành `<tmp>`, đồng thời chuẩn hoá hex hoa/thường và hex rút gọn tại ngữ cảnh OID/địa chỉ (`(?<![0-9a-fA-F])(?:0x)?[0-9a-fA-F]{7,64}(?![0-9a-fA-F])` hoặc tách chuẩn hoá OID 40-hex không phân biệt hoa thường + `commit [0-9a-fA-F]{4,40}` + `0x[0-9a-fA-F]+`); (b) *Mạnh hơn:* so dấu hiệu có cấu trúc (kiểu ngoại lệ + tên ca + tập tên hàng đỏ trong N2/I/G hoặc `(rc, nhãn kết luận)` ở N1, thay vì so nguyên chuỗi `FileNotFoundError`/`vet`), chỉ so chuỗi đã khử đường dẫn/OID cho phần lý do.
  - *Ca test khoá nó:* Bổ sung 3 hàng đột biến thật tương ứng `M-PATH`, `M-SHORT-OID` (với `kieu="gio"`), `M-UPPER-OID` (với `kieu="gio"`) vào `_gd_kep_mgm` và/hoặc `rang.py` đòi `GIET`; thêm đột biến giàn gỡ chuẩn hoá đường dẫn và hex hoa/ngắn phải bị các hàng mới giết.
  - *Bản vá này có thể đẻ ra gì:* Một regex `[0-9a-fA-F]{7,64}` quá rộng có thể thay cả từ chữ cái ASCII hợp lệ dài ≥7 ký tự (`beef...`, `decade` nếu 6–7) hoặc làm hai dấu hiệu lệch khác nhau trùng nhau; do đó cần giữ hàng `git_o_dot_bien_that` và ưu tiên thay đường dẫn cụ thể + mẫu có ranh giới ngữ cảnh (`commit <hex>`, `0x<hex>`, 40-hex) thay vì gom mọi chuỗi 7 ký tự.

---

### F02 · `acceptance-observation` · **P2** *(lớp kế thừa từ `-7`: lần tính 2 → **3**, cần mục sổ `xet_lai_cach_lam`)*

- **Vị trí:** `ops/specs/wp2065-r1.md` (mục `muc_tieu` G2 dòng 102–104; mục `nghiem_thu` A2–A4 dòng 139–141, 147–150); `ops/specs/wp2065/bon_duong.py` (dòng 10–40); `ops/specs/wp2065/rang.py` (dòng 44); `ops/specs/wp2065/dot_bien.py` (dòng 1–3); `noi-dung-r1.patch` (`_gd_kep_mgm` tại `.claude/dev/packet_loop_test.py:21797–21823`).
- **Nguyên nhân lớp & quét cả lớp:** Cùng lớp nguyên nhân `acceptance-observation` của `-6`/`-7`: phép đo nghiệm thu và ca canh chấp nhận `ok` / `TIN_DUNG_GIA` / `GIET` mà không phân biệt kết quả thật của chốt kẹp với sập hạ tầng (`CliSapDo`) hay nhánh ngắn mạch, không xác minh sự cố tiêm đã xảy ra, và không kiểm nền của chính ca đích. Quét cả 4 nơi trong packet lộ **bốn biểu hiện cùng lớp**:
  1. **A3 (`rang.py:44`) in `ok` giả khi setup sập (`CliSapDo`) với 0 lần tiêm (`[]`):** `rang.py` chỉ so `T._phan_loai_giet(v) == mong`, không kiểm `sorted(st["h"]) == sorted(luots)` và không loại `CliSapDo`. Khi chạy đúng lệnh A3 trên Windows (M8–M10), cả 3 hàng lỗi của `goi_d4` (`tt loi luot 1`, `tt loi 1-3 (keo dai)`, `tt loi 1,2`) đều sập ở `git push` (`CliSapDo`), tiêm **0 lần**, nhưng `rang.py` vẫn in **`ok ... TIN_DUNG_GIA []`**! Độc lập với `git push`, thí nghiệm M15 (`ENOSPC` ở `_g` cho `N2`) cho cùng kết quả `h == "TIN_DUNG_GIA"` là `True` với 0 lần tiêm lỗi git.
  2. **A4 (`dot_bien.py`) + G2 (`_gd_kep_mgm:21819–21823`) cấp `ok` / `GIET` giả kể cả sau khi xoá sạch hàng canh G2:**
     - Khi bất kỳ hàng nào trong 15 hàng của `_gd_kep_mgm` nhận `_TinDungGia("CliSapDo: ...")` do sự cố hạ tầng (ví dụ `that_g`, `that_n1`, `doc_tep_*`), `_gd_kep_mgm` gom vào `lech` rồi ném `AssertionError` trần — **lột bỏ `CliSapDo`** để `_chay_mot_luot` xếp thành **`GIET`**.
     - `dot_bien.py` cố định lượt nền chỉ chạy `["sr1985_n1_dung"]` (không chạy `gd2065_kep_mgm`), còn A4 ghi *"Mã thoát của ba script không phải tiêu chí; đọc từng dòng ra"*.
     - Do đó, bất kỳ sự cố hạ tầng nào ở 1 trong 15 hàng của `gd2065_kep_mgm` đều biến toàn bộ 7 đột biến `gd2065_t_*` thành `ok` dù hàng canh tương ứng không còn tác dụng!
     - Ngoài ra, cột *"thứ làm nó đỏ"* của A4 ghi *"bỏ hàng canh tương ứng của G2"* là **sai** đối với 4 đột biến sản phẩm `gd2065_sp_n2`, `gd2065_sp_i`, `gd2065_sp_g`, `gd2065_sp_n1` (đích của chúng là 4 ca `sr1985_*`, không phải `gd2065_kep_mgm`).
  3. **A2 (`bon_duong.py:10`) chỉ thử ngắn mạch `goc == mut`, không bao giờ chạy vế G hay M2 của kẹp M–G–M, và thiếu `assert` tiêm ở đường 1–2:**
     - `bon_duong.py` gọi `T.chay_suite(T.CANONICAL, ...)`, nên 10/10 lượt lỗi đều thoát ngay ở `if goc == mut:` (`sản phẩm nguyên vẹn, không có gì để giết`). Phá đồng thời cả 3 vế `ra[0]`, `ra[1]/_gd_dau`, và `_TinDungGia` khi kẹp hỏng (M15) vẫn cho `TIN_DUNG_GIA` ở các hàng đường 2 và 3 của `bon_duong.py`!
     - Đường 1 (`nap1` điền `h` nhưng không `assert h`) và đường 2 (`BoQua` không có bộ đếm) không kiểm tra tiêm có trúng không, nên `CliSapDo` cũng in `TIN_DUNG_GIA` im lặng.
  4. **Khoảng trống phủ ghép A2 + A3 + G2 trên 4 đường của `do_nen` 1:** Đường 3 trong **CLI con** (`sr1985_n1_dung` `OSError` khởi chạy git) và 2 ca đường 4 (`sr1985_n1_mien_sai_neo`, `sr1985_n1_mien_sai_tac_gia`) không hề được thử qua kẹp M–G–M thật (script khác `CANONICAL`) ở bất kỳ phép nào trong A2, A3 hay G2 (A2 chỉ đi `goc == mut`; A3 chỉ tiêm `_git_do` trong tiến trình cha ở N2/I/G; G2 chỉ tiêm `doc_tep` trên `n1_mien_kep` và không có hàng đường 3 CLI con).
- **Hậu quả cụ thể:** Bằng chứng nghiệm thu A2–A4 có thể báo đủ dòng `ok`/`TIN_DUNG_GIA` ngay cả khi kẹp M–G–M bị phá hỏng, hàng canh G2 bị xoá, hoặc môi trường sập `CliSapDo`; đồng thời một phần của 4 đường Issue #2065 chưa hề được đo qua vòng kẹp G–M2.
- **Cách tái hiện chạy được:**
  - *A3 (`rang.py`)* — M8–M10 trên Windows: `python -W ignore kho\ops\specs\wp2065\rang.py 1 4` in `ok  tt loi luot 1 goi_d4 TIN_DUNG_GIA []`; M15 trên `N2` (độc lập `git push`): tiêm `ENOSPC` vào `T._g` ⇒ `T._phan_loai_giet(v) == "TIN_DUNG_GIA"` là `True` với 0 lần tiêm git.
  - *A4 (`dot_bien.py`) + G2* — M16 (`rv1`): xoá cả hai hàng `git_keo_dai` và `doc_tep_keo_dai` khỏi `_gd_kep_mgm`, chạy `M.chay(T, ["sr1985_n1_dung"], lambda ds: {"gd2065_t_bo_goc"})` ⇒ vẫn in **`ok  gd2065_t_bo_goc → giết 1 ca đích · 3 đối chứng khác họ còn sống`**.
  - *A2 (`bon_duong.py`)* — M15 (`rv1`): áp cùng lúc `gd2065_t_bo_goc` + `gd2065_t_bo_lap` + `gd2065_t_kep_hong_van_giet` vào bản sao `packet_loop_test.py` ⇒ đường 2 (`N2`, `I`) và đường 3 (`I`) trên `T.CANONICAL` vẫn trả `TIN_DUNG_GIA` (`sản phẩm nguyên vẹn...`).
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* `ops/specs/wp2065/bon_duong.py`, `ops/specs/wp2065/rang.py`, `ops/specs/wp2065/dot_bien.py`, `_gd_kep_mgm` trong `.claude/dev/packet_loop_test.py`, và bảng A2–A4 + G2 của `ops/specs/wp2065-r1.md`.
  - *Vá thế nào:*
    1) `rang.py`: đòi thêm `sorted(st["h"]) == sorted(luots)` cho mọi hàng có `t`, và đòi `not str(v).startswith("CliSapDo:")` cho mọi hàng `TIN_DUNG_GIA`; in `LECH` và thoát `rc=1` nếu lệch.
    2) `dot_bien.py`: đưa đủ tập ca đích của `ten` (vd `gd2065_kep_mgm` và các ca `sr1985_` đích) vào lượt nền, đòi nền xanh 100% trước khi công nhận dòng `ok`; trong bảng A4 tách riêng "thứ làm nó đỏ" cho 7 `gd2065_t_*` (bỏ hàng canh G2) và 4 `gd2065_sp_*` (bỏ/nới chốt tương ứng ở `sr1985_*`).
    3) `_gd_kep_mgm`: ở các hàng không tiêm sự cố (`kieu in (None, "gio")`) hoặc khi `dem["trung"] != mong_trung` kèm `str(v).startswith("CliSapDo:")`, ném `CliSapDo` thay vì `AssertionError` trần để lỗi hạ tầng không biến thành `GIET` cho đột biến giàn.
    4) `bon_duong.py`: thêm lượt chạy trên bản trung tính (`goc + "\n# trung tinh\n"`) qua đủ 4 đường (gồm đường 3 CLI con và cả 3 ca đường 4), thêm `assert` số lần tiêm cho đường 1 và đường 2, và đòi chuỗi lý do khớp vế G/M2 (khác `"sản phẩm nguyên vẹn"` và khác `"CliSapDo:"`); cân nhắc thêm 1 hàng đường 3 CLI con vào `_gd_kep_mgm`.
  - *Ca test khoá nó:* Chạy lại 3 phản chứng trên (M15, M16): `rang.py` với `CliSapDo` ⇒ `LECH` & `rc!=0`; `dot_bien.py` sau khi xoá `git_keo_dai`+`doc_tep_keo_dai` ⇒ đỏ nền hoặc `SONG` (không `ok`); `bon_duong.py` trên bản trung tính khi áp `gd2065_t_bo_goc`/`gd2065_t_bo_lap` ⇒ đỏ.
  - *Bản vá này có thể đẻ ra gì:* Chạy thêm bản trung tính trong `bon_duong.py` và chạy nền `gd2065_kep_mgm` trong `dot_bien.py` làm tăng thời gian A2/A4 (trên Windows mỗi lượt `gd2065_kep_mgm` tốn vài phút); khi nâng `CliSapDo` trong `_gd_kep_mgm`, chỉ nâng ở hàng thực sự gặp `CliSapDo` ngoài ý muốn để không che mất lỗi ở hàng canh `kep_hong` (vốn đòi chuỗi từ `_gd_kep`).

---

### F03 · `mgm-fault-model-contract` · **P2**

- **Vị trí:** `ops/specs/wp2065-r1.md` (mục `Các đường sự cố` hàng 6–7 dòng 69–71; mục `muc_tieu` — *Điều được hứa* & *Giới hạn* L1 dòng 107–115); `noi-dung-r1.patch` (`.claude/dev/packet_loop_test.py:9321–9323`, `_chay_mot_luot` giữ nguyên nhánh `except BoQua`; và `_sr_goi_d4:21584`).
- **Nguyên nhân lớp & quét cả lớp:** Hợp đồng đảm bảo của cơ chế M–G–M (cả trong mã `_chay_mot_luot` lẫn mô hình sự cố ở đặc tả) có ba khe hở cùng lớp về ranh giới "sự cố nào không tạo được `GIET`":
  1. **Đường 2 (`BoQua` không `OSError`) vẫn để hở ở `_chay_mot_luot` dòng 9323 và lộ ra L1:** Dòng 9323 hiện viết `(_TinDungGia if ten.startswith("ds1899_") else str)(f"BỎ QUA không có OSError đo được: {ex}")`. Trong khi `ds1899_` chặn ngay `BoQua` không `OSError` thành `_TinDungGia` tại lượt đầu (miễn nhiễm L1) và Q8 của #1985 vốn khẳng định ca `sr1985_` chỉ `GIET` bằng `ChotSr1985(ten, ...)`, `wp2065` không thêm `"sr1985_"` vào điều kiện cùng dòng mà đẩy sang `_gd_kep` ⇒ dưới L1 (lượt 1 & 3), `BoQua("ht")` vẫn tạo **`GIET`** trên bản trung tính!
  2. **Lời hứa "một sự cố đơn không tạo được `GIET`" ngầm giả định hỏng 100% tất định, và L1 đánh giá thấp sự cố tranh chấp liên tục một đợt + gom chữ ký 8 lệnh git ở `sr1985_goi_d4`:**
     - Đặc tả định nghĩa *"Sự cố đơn là một khoảng thời gian liên tục mà một thao tác hỏng, và thao tác ấy cũng có trong lượt G. Khoảng ấy không phủ cả hai lượt M thì có một lượt M xanh; phủ cả hai thì phủ trọn lượt G ở giữa."* Lập luận này chỉ đúng khi thao tác hỏng **100% mọi lần gọi** trong khoảng ấy. Với **hàng 7** của chính bảng sự cố (*"hết RAM, đĩa hay handle; tiến trình con bị giết"*, và khoá tệp tạm/antivirus trên Windows nhiều phiên song song), **một đợt tranh chấp liên tục duy nhất** phủ trọn M1–G–M2 gây hỏng gián đoạn với xác suất `p ∈ (0, 1)` mỗi lượt ⇒ xác suất ra `GIET` là `p²(1−p)`, đạt tới **`4/27 ≈ 14,8%`** mỗi ca — hoàn toàn không phải *"Hai sự cố riêng"* độc lập như L1 diễn đạt.
     - Ngoài ra, tại `sr1985_goi_d4` (`packet_loop_test.py:21584`), **cả 8 lời gọi git** trong `d1_dat` (4 ở D3 + 4 ở `_kiem_spec_ref`) khi hỏng đều tạo ra **đúng một chữ ký duy nhất** `sr gọi D4: d1_dat: đòi rc 0/1 lời gọi, được 12/1`. Vì vậy thậm chí hai thao tác khác nhau hỏng ở M1 (vd `rev-parse` ở D3) và M2 (vd `cat-file blob` ở D4) vẫn trùng dấu hiệu và ra **`GIET`**.
  3. **Vế 1 của *Điều được hứa* sai câu chữ so với phạm vi thật:** *"Sản phẩm nguyên vẹn (script trùng byte với `CANONICAL`) không bao giờ ra `GIET`, với mọi sự cố."* Câu này thiếu phạm vi *"ở các ca `sr1985_`"* nên mâu thuẫn thẳng với `ngoai_pham_vi` (dòng 127) và bị phản chứng trực tiếp bởi chính ca mới `gd2065_kep_mgm` (M12: trả **`GIET`** trên `T.CANONICAL`).
- **Hậu quả cụ thể:** Đường 2 (`BoQua`) chịu rủi ro L1 không đáng có dù có thể đóng tuyệt đối bằng 1 token ở `_chay_mot_luot`; người đọc và reviewer dựa vào *Điều được hứa* / L1 sẽ đánh giá sai rủi ro tín dụng giả trên máy Windows nhiều tải (nơi tranh chấp tài nguyên xảy ra thành từng đợt liên tục chứ không phải 2 lỗi rời rạc độc lập).
- **Cách tái hiện chạy được:**
  - *`BoQua` không `OSError` ra `GIET` ở `_chay_mot_luot` và L1* — M15 (`rv1`): trên bản trung tính, tiêm `BoQua("ht")` ở lượt 1 & 3 vào `T._g` ⇒ `chay_suite` trả **`GIET`** `'BỎ QUA không có OSError đo được: ht'`.
  - *Cửa sổ tranh chấp liên tục gián đoạn* — M17 (`rv1`): một cửa sổ tranh chấp liên tục phủ M1–G–M2 khiến `ls-tree` hỏng gián đoạn (trúng 1 & 3, lọt 2) trên bản trung tính ⇒ `chay_suite` trả **`GIET`** trên `sr1985_tiem_loi_git`.
  - *Vế 1 *Điều được hứa* trên `CANONICAL`* — M12: `T.chay_suite(T.CANONICAL, td, {"gd2065_kep_mgm"})` ⇒ **`GIET`** ngay trên `T.CANONICAL`.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* `_chay_mot_luot` dòng 9323 (`.claude/dev/packet_loop_test.py`) và các mục *Các đường sự cố*, *Điều được hứa*, *Giới hạn L1* của `ops/specs/wp2065-r1.md`.
  - *Vá thế nào:* (a) Đổi dòng 9323 thành `(_TinDungGia if ten.startswith(("ds1899_", "sr1985_")) else str)(...)` để đóng tuyệt đối `BoQua` không `OSError` tại M1 (giữ đúng tinh thần Q8); (b) Sửa *Điều được hứa* vế 1 thành *"Với các ca `sr1985_`, sản phẩm nguyên vẹn..."*; (c) Sửa định nghĩa "sự cố đơn" nêu rõ điều kiện *"hỏng tất định ở mọi lần gọi trong khoảng thời gian ấy"*, và mở rộng L1 nêu rõ cả **một đợt tranh chấp tài nguyên liên tục nhưng hỏng gián đoạn** (`p²(1−p) ≤ 14,8%`/ca) cùng trường hợp gom chữ ký nhiều lời gọi trong `sr1985_goi_d4` (cân nhắc ghi thêm nguyên nhân/stderr thu gọn trong `_sr_goi_d4` nếu muốn tách chữ ký, hoặc ghi thẳng vào L1).
  - *Ca test khoá nó:* Hàng `boqua_mot_lan` (và 1 hàng `boqua` ở lượt `(1, 3)` trên bản trung tính) trong `_gd_kep_mgm` đòi `TIN_DUNG_GIA` với `dem["trung"] == [1]` (dừng ngay lượt 1, không cần M2); kèm đột biến giàn gỡ `"sr1985_"` khỏi dòng 9323 phải bị giết.
  - *Bản vá này có thể đẻ ra gì:* Chặn `BoQua` ở `_chay_mot_luot` có thể làm thay đổi đường đi của `sr1985_cham_ha_tang` nếu sau này thêm hàng `ht_boqua` (hiện `sr1985_cham_ha_tang` không có hàng `BoQua`, nên không ảnh hưởng 11 hàng HT hiện có); chỉ cần tránh đổi nhánh `BoQua` có `OSError` (`BO_QUA` vẫn giữ nguyên).

---

### F04 · `windows-executor-portability` · **P3**

- **Vị trí:** `ops/specs/wp2065-r1.md` (mục `nghiem_thu` A3 dòng 140, A6 dòng 143; mục `Việc của Executor` bước 1 & 3 dòng 161–165; mục `chua_do_duoc` dòng 209–215).
- **Vấn đề (quét cả lớp điều kiện thực thi của Executor trên Windows):**
  1. **A6 ghi `python3 -m ruff check --select F`:** Executor được chỉ định chạy trên máy Windows (`DESKTOP-T9R33P2` hoặc ASUS). Trên máy Windows thực đo (M13), `python3` trỏ tới stub `WindowsApps\python3.EXE`, `shutil.which("ruff") == None`, và `python -m ruff` trả `rc=1` (`No module named ruff`). Nếu máy Executor không cài sẵn `ruff` (và `chua_do_duoc` chưa ghi điều này), bước 3 *"một phép A không đạt: dừng và trả về người soạn"* sẽ dừng không cần thiết.
  2. **A3 ghi `rang.py k 4, k từ 0 tới 3, song song`:** Chạy 4 tiến trình song song trên máy Windows ít RAM vừa tăng nguy cơ OOM vừa dễ tự kích hoạt tranh chấp tài nguyên (L1); nên cho phép chạy tuần tự `k = 0..3` khi máy thiếu RAM (kết quả 36 dòng không đổi).
  3. **P0 (bước 1 của *Việc của Executor*):** Đã yêu cầu ghi họ model thực phục vụ (`gemini`) và mức bằng chứng theo PROTOCOL §8, nhưng nên nêu tường minh bài học từ F01 của `-7` (đối chiếu đủ 4 trường `provider`/`model_family`/`execution_surface`/`transport` với lease ở cả P0 lẫn lượt thi công; không chấp nhận `agy_model_nguon: khai_bao_cli` hoặc `khong_do_duoc` làm bằng chứng họ model phục vụ — đọc xác minh tại `launcher.py:3364`).
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* Bảng `nghiem_thu` (A3, A6), mục *Việc của Executor* và *chua_do_duoc* trong `ops/specs/wp2065-r1.md`.
  - *Vá thế nào:* Đổi A6 sang `python -m ruff check --select F` (hoặc nêu rõ môi trường có `ruff` và ghi việc kiểm `ruff` trên máy Executor vào P0/`chua_do_duoc`); sửa A3 cho phép chạy tuần tự hoặc song song tuỳ RAM máy; bổ sung câu tường minh ở P0 về 4 trường danh tính lease và cấm nhận `khai_bao_cli`/`khong_do_duoc` thay bằng chứng `served`.
  - *Ca test khoá nó:* Bước P0 trên máy Executor đọc bản ghi thực tế của `launcher.py` (`agy_model_nguon`) và kiểm tra `python -m ruff --version` trước khi chạy A6.
  - *Bản vá này có thể đẻ ra gì:* Chạy A3 tuần tự tốn thêm thời gian wall-clock (~10 phút trên Windows thay vì ~3 phút nếu đủ RAM), nhưng không ảnh hưởng độ đúng của 36 dòng kết quả.

---

### F05 · `spec-patch-docstring-drift` · **P3**

- **Vị trí:** `ops/specs/wp2065/noi-dung-r1.patch` (vùng `_sr_cham_ha_tang`, `.claude/dev/packet_loop_test.py:21701` và `21727`).
- **Vấn đề:** Bản vá đổi dòng 21727 của `_sr_cham_ha_tang` từ `chay_suite(...)` sang `_chay_mot_luot(...)`, nhưng docstring ở dòng 21701 vẫn ghi *"chạy từng ID qua `chay_suite` của chính tệp này"*. (Chỉ là diễn đạt/tài liệu trong mã, xếp P3.)
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* Docstring `_sr_cham_ha_tang` tại `.claude/dev/packet_loop_test.py:21701` (trong `noi-dung-r2.patch`).
  - *Vá thế nào:* Cập nhật câu *"qua `chay_suite`"* thành *"qua `_chay_mot_luot` (đo riêng tầng phân loại một lượt Q8, không qua kẹp M–G–M)"*.
  - *Ca test khoá nó:* Đọc diff của r2 đối chiếu docstring với lời gọi tại dòng 21727 (cập nhật lại `patch-id` và `numstat` ở A1).
  - *Bản vá này có thể đẻ ra gì:* Thay đổi 1 dòng trong patch làm đổi `patch-id` của A1 — phải tính lại đúng `patch-id` và SHA-256 của patch ở revision mới.

---

## Bảng lớp (`ADR-0068` INV-12, `ADR-0069` Q3–Q5)

Lượt 1 của `wp2065` (`doi_chieu = []`, chưa có tỷ lệ hội tụ `|F|/|U|`).

### Các lớp xuất hiện ở lượt này (đưa vào `dac_ta-1.json`)

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Lần tính tích luỹ (`wp2065`) | Nguồn, cách vá chung & phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `mgm-signature-instability` | `["F01"]` | `mo` | `P2` | 1 (mới) | `_gd_dau` / `_gd_kep`: chuẩn hoá đường dẫn tạm, hex hoa/thường và hex rút gọn (hoặc so dấu hiệu cấu trúc); kiểm đóng bằng `M-PATH`, `M-SHORT-OID`, `M-UPPER-OID` đều trả `GIET` qua `chay_suite` kèm đột biến giàn tương ứng |
| `acceptance-observation` | `["F02"]` | `mo` | `P2` | **3** (2 kế thừa + 1) | A2/A3/A4 + `_gd_kep_mgm`: kiểm `st["h"] == luots` & loại `CliSapDo` ở `rang.py`; chạy nền đủ ca đích ở `dot_bien.py` & giữ `CliSapDo` ở `_gd_kep_mgm`; thêm lượt trung tính + `assert` tiêm ở `bon_duong.py` (phủ cả đường 3 CLI con và đường 4); kiểm đóng bằng 3 phản chứng M15–M16 đều đỏ. **Cần mục sổ `xet_lai_cach_lam` mới neo `dac_ta` lượt 1** |
| `mgm-fault-model-contract` | `["F03"]` | `mo` | `P2` | 1 (mới) | Đóng `BoQua` không `OSError` ngay ở `_chay_mot_luot` (như `ds1899_`); thu hẹp vế 1 *Điều được hứa* về `sr1985_`; ghi rõ giả định hỏng 100% tất định ở định nghĩa sự cố đơn và bổ sung tranh chấp gián đoạn một đợt + gom chữ ký `sr1985_goi_d4` vào L1; kiểm đóng bằng hàng `BoQua` lượt `(1, 3)` ra `TIN_DUNG_GIA` với `trung=[1]` và rà lại văn bản đặc tả |
| `windows-executor-portability` | `["F04"]` | `mo` | `P3` | 1 (mới) | Sửa A6 (`python -m ruff` + tiền kiểm trên Windows), A3 (cho phép chạy tuần tự), làm rõ P0 (4 trường lease, không nhận `khai_bao_cli`/`khong_do_duoc`); kiểm đóng bằng đọc r2 + tiền kiểm trên máy Executor |
| `spec-patch-docstring-drift` | `["F05"]` | `mo` | `P3` | 1 (mới) | Sửa docstring `_sr_cham_ha_tang` khớp `_chay_mot_luot` và cập nhật `patch-id` A1; kiểm đóng bằng đối chiếu diff r2 |

### Trạng thái 6 lớp kế thừa từ `-7` (`hinh_dang_ke_thua`, `ADR-0069` Q3)

Đã kiểm lại từ `964b57ca:ops/specs/kiem-dong-wp-spec-ref-7/review/verdict_lop/dac_ta-1..3.json` và mục 5b của `964b57ca:ops/specs/kiem-dong-wp-spec-ref-7-r3.md`: bảng kế thừa trong `wp2065-r1.md` **đếm đúng 6/6 lớp** (và đúng là `executor-identity-evidence` chỉ có 1 lần ở `-7` nên không kế thừa).

| `class_slug` kế thừa | Vào `wp2065` | Lượt `dac_ta` 1 | Tổng tích luỹ | Ghi chú `ADR-0069` Q4 |
|---|---:|---:|---:|---|
| `acceptance-observation` | 2 | **+1 (F02)** | **3** | **Bắt buộc xét lại cách làm + ghi mục sổ `xet_lai_cach_lam` mới neo `dac_ta` 1** (chưa chạm lần 5 dừng cứng) |
| `review-scope-invariant` | 2 | 0 | 2 | Không phát hiện vi phạm mới ở lượt 1 |
| `spec-ref-acceptance-coverage` | 2 | 0 | 2 | Không phát hiện vi phạm mới ở lượt 1 |
| `baseline-population-evidence` | 2 | 0 | 2 | Mọi số đếm `do_nen`, G2, G3, A1, A3, A5, độ dài đường dẫn 156/163 đều khớp tự đo |
| `windows-m3-evidence` | 2 | 0 | 2 | Đặc tả khai đúng `windows: required`, A8 neo M3 (a)–(c) và M9 |
| `spec-ref-source-semantics` | 2 | 0 | 2 | Không sửa `packet_loop.py`, không đổi ngữ nghĩa `spec_ref` |

---

## Bảng hướng săn (8 hướng)

| # | Hướng săn | Đối tượng & phép kiểm | Kết quả |
|---|---|---|---|
| S1 | Sự cố đơn vẫn ra `GIET` & sai câu chữ ở *Điều được hứa* / L1 / L2 | Rà `_chay_mot_luot`, `_gd_kep`, `chay_suite`, 29 ca `sr1985_`, `gd2065_kep_mgm`; chạy thí nghiệm `BoQua` L1 (M15), tranh chấp gián đoạn 1 đợt (M17), `CANONICAL` trên `gd2065_kep_mgm` (M12), rà gom chữ ký 8 lời gọi git ở `_sr_goi_d4` | **Bắt được `F03` (P2):** `BoQua` chưa chặn tại `_chay_mot_luot`; cửa sổ tranh chấp gián đoạn một đợt ra `GIET` (`p²(1−p) ≤ 14,8%`); `sr1985_goi_d4` gom 8 lệnh git về 1 dấu hiệu; vế 1 *Điều được hứa* thiếu phạm vi `sr1985_`. (Với sự cố 100% tất định tuyệt đối trên thao tác chạy y hệt ở G cho đột biến trung tính, thứ tự tuần tự M1 < G < M2 giữ được G đỏ; L2 khai đúng.) |
| S2 | Đột biến sản phẩm thật bị từ chối điểm có hệ thống (dấu hiệu đỏ không ổn định giữa M1 và M2) | Quét toàn bộ chuỗi `ChotSr1985` của N2, I, G, N1 so với `_gd_dau`; chạy thật 3 đột biến `M-PATH`, `M-SHORT-OID`, `M-UPPER-OID` trong `rv1` (M14) | **Bắt được `F01` (P2):** 3/3 đột biến thật ra `GIET` ở `_chay_mot_luot` nhưng bị `chay_suite` bác thành `TIN_DUNG_GIA` (`đỏ không lặp lại cùng dấu hiệu`), kể cả lỗi bảo mật đọc working tree và lỗi lọt OID chữ hoa qua D4 |
| S3 | Răng và lỗ hổng quan sát của A2 (`bon_duong.py`), A3 (`rang.py`), A4 (`dot_bien.py`) và G2 (`_gd_kep_mgm`) | Chạy thật A2, A3 (0..3/4), A4, A5 trên Windows (M6–M12); chạy thí nghiệm phá ruột kẹp M–G–M (M15), `ENOSPC` trên N2 (M15), và xoá 2 hàng canh G2 rồi chạy `dot_bien.py` (M16) | **Bắt được `F02` (P2, `acceptance-observation`):** `rang.py` in `ok` với `[]` khi `CliSapDo`; `dot_bien.py` in `ok` dù đã xoá cả 2 hàng canh của `gd2065_t_bo_goc`; `_gd_kep_mgm` lột `CliSapDo` thành `GIET`; `bon_duong.py` chỉ đi qua `goc == mut` không chạy G/M2; thiếu phủ đường 3 CLI con và 2 ca đường 4 qua kẹp M–G–M; cột "thứ làm nó đỏ" A4 sai với 4 `gd2065_sp_*` |
| S4 | Số đếm ở `do_nen`, G2, G3, A1, A3, A5 và độ dài đường dẫn Windows `chua_do_duoc` | Tự nạp `packet_loop_test.py` ở `c2bd2a89` và `cay-H` (M4), kiểm `patch-id`/`numstat` (M2), đếm hàng `bang`/`rang.py`/`MUTANTS`, đo `max(len(relpath))` thực tế trên Windows (M17) | **Đạt (0 finding):** B có 2113 ca (29 `sr1985_`), 2392 đột biến (0 nhắm `sr1985_`); H có 2114 ca, 2403 đột biến (7 `gd2065_t_*`, 4 `gd2065_sp_*`); G2 = 1+9+5 = 15 hàng; A3 = 22+3+11 = 36 hàng; A5 = 29+1+2 = 32 khoá; đường dẫn dài nhất `156` (mới) và `163` (HT) đều khớp |
| S5 | Thứ tự nghiệm thu A1–A8 theo `ADR-0072` và khả năng chạy trên máy Executor Windows | Đối chiếu A1–A6 (trước review mã), A7 (sau approve), A8 (trước merge) với `ADR-0072` Q1–Q3 & `PROTOCOL §12(a)`; đo `python3`, `ruff` (M13) và đọc `launcher.py:3266–3365` | Thứ tự `ADR-0072` **đúng** (đường mặc định không dùng state `packet_loop.py`); **bắt được `F04` (P3)** về `python3 -m ruff` trên Windows, A3 `song song` trên máy ít RAM, và làm rõ P0 tránh `khai_bao_cli`/`khong_do_duoc` |
| S6 | Trần (`ADR-0053`, `ADR-0055`, `ADR-0069`), `pham_vi_e` (`ADR-0067`), `luat_dung`, `hinh_dang_ke_thua` | Kiểm 3 phép đo OID cho ADR-0055 và ADR-0053 (M2); kiểm `lease_publish.py` & `packet_loop.py` cho cổng `cap_lease`/`tu_merge` (M18); đối chiếu 6 lớp kế thừa từ `964b57ca` | **Đạt (0 finding):** Cả 2 dòng khai OID hợp lệ (trần thực dụng Codex = `min(10, 5) = 5` theo ADR-0069 Q2; kích thước 1 tệp +144/−2 ≪ 6 tệp / +450); `pham_vi_e` khớp đúng hiện trạng cổng (chưa land cổng `cap_lease`/`tu_merge`, #2065 không thuộc Mission có `plan_hash` nên không dùng QĐ2); `luat_dung` không thêm điểm hỏi ngoài E1–E5; 6 lớp kế thừa khớp nguồn |
| S7 | So sánh phương án A/B/C và tác dụng phụ lên `MUTANTS_NHAM_TEST` / `_legacy_main` | Rà bảng *Chọn phương án* so với số đo `-7` r3 (+450/450), đo lại `suite.CANONICAL` trong `_legacy_main:12897–12902` và kiểm docstring bản vá | Số liệu so sánh `-7` (+450) và bản vá (+144) đúng, nhưng bảng *Chọn phương án* bỏ sót đánh đổi **từ chối điểm giả trên đột biến thật** do `_gd_dau` (đã gộp vào `F01`); **bắt được `F05` (P3)** docstring `_sr_cham_ha_tang` lệch `_chay_mot_luot`. (Ghi chú kỹ thuật: `_legacy_main` không gán lại `suite.CANONICAL`, song `mut` của `MUTANTS_NHAM_TEST` đang giữ byte gốc LF nên `gd2065_t_*` hiện không lỗi.) |
| S8 | Rò trạng thái giữa M1 → G → M2 (`_ANH_SACH`, `sys.path`, thư mục `kg-`/`km-`, EOL CRLF/LF) | Kiểm `_gd_kep`, `_sr_nap`, `anh_doctor`, `_legacy_main` và `.gitattributes` | Không phát hiện đường rò tạo `GIET` giả tất định mới: `_sr_nap` nạp mới module `sr_pl`/`sr_bo_thu` mỗi lượt (chỉ thêm `sys.path[0]`, không đổi hành vi vì `launcher` đã ở `sys.modules`), `kg-` và `km-` cùng độ dài tên, `packet_loop.py` giữ LF trên đĩa theo `ADR-0018` |

---

## Chốt Windows (`ADR-0060` M3) cho PR mã tương lai

Phân loại theo đúng thứ tự các bước của `ADR-0060` M3, dừng ở bước đầu tiên khớp:

1. **Bước 1 (làn lưu trữ M8):** Không khớp — PR mã của `wp2065` sửa `.claude/dev/packet_loop_test.py`, không phải PR lưu trữ thụ động chỉ chạm `ops/reviews/**` và `ops/land/**`.
2. **Bước 2 (`required`):** **KHỚP** đồng thời cả ba tiêu chí của bước 2:
   - diff chạm `.claude/dev/**` (`.claude/dev/packet_loop_test.py`);
   - diff thêm/sửa dòng trong tệp `*.py` chứa `subprocess`, `encoding=`, `pathlib`;
   - đặc tả khai `windows: required`.

**Dừng tại bước 2 ⇒ Chốt Windows: `required`.**

Hệ quả cho PR mã tương lai: bắt buộc chạy trên máy Windows của chủ kho qua Desktop Commander theo `ADR-0057`/`0058`/`0059` (đưa ứng viên bằng git bundle theo **M4**, cộng thêm vào Windows CI, không thay), đạt đủ **M3 (a)–(c)** (cặp nền B và ứng viên H cùng máy trong cùng một lệnh, trọn tập test bắt buộc không `skipped`/`not_run`, tập đỏ H ⊆ tập đỏ B, ca đỏ trong write set do chủ kho quyết). Đồng thời theo **M9**, vì diff chạm `.claude/dev/**`, **`full_mutant_audit` là bắt buộc** (K7). Các phép chạy trong sandbox AppContainer ở lượt review đặc tả này **không** thay thế lượt Windows M3 (a)–(c).

---

## Phần chưa đo được

- **Hành vi thực tế của các ca dùng `_d1106_kho` trên Windows ngoài AppContainer:** `sr1985_goi_d4`, 25 ca `sr1985_n1_*`, 4 hàng của `gd2065_kep_mgm` (`doc_tep_mot_lan`, `doc_tep_keo_dai`, `that_g`, `that_n1`), 4 lượt cuối của `bon_duong.py` (đường 3 CLI con và đường 4 `EIO` đọc `cmt.json`), và 11 hàng `rang.py` nhắm `goi_d4`/`n1_*` — tất cả bị chặn ở `git push` trong Windows AppContainer sandbox (`sh.exe` `0xC0000142`).
- **A6 (`ruff check --select F`):** `KHÔNG ĐO ĐƯỢC` vì môi trường Python hiện tại chưa cài `ruff` (`No module named ruff`).
- **A4 đầy đủ 11/11 đột biến:** Mới chạy 4 đột biến đại diện (`gd2065_sp_n2`, `gd2065_sp_i`, `gd2065_t_khong_kep`, `gd2065_t_bo_goc`) cộng thí nghiệm 2B; 7 đột biến còn lại chưa chạy.
- **A5 đầy đủ 32/32 ca:** Đã chạy `gd2065_kep_mgm`, `sr1985_cham_ha_tang` và 2 ca `moc_`; 28 ca `sr1985_` lẻ chưa chạy riêng qua A5.
- **A7, A8 và tiền đề P0 thực:** 16 mảnh `packet_loop_test_manh.py --manh`/`--gom`, `tl.py --selftest`, lượt Windows M3 (a)–(c) ngoài sandbox, `full_mutant_audit` (M9), và gọi thật `launcher.py run ... agy_route.py exec` trên máy DESKTOP/ASUS — chưa chạy (đúng phạm vi review đặc tả offline).
- **125/147 biến thể hành vi còn lại của bảng DB `-7`**, và **trạng thái trực tuyến của Issue #2065 / CI master `c2bd2a89`**: không gọi mạng nên chưa xác minh trực tuyến.

KET_LUAN: changes_requested
