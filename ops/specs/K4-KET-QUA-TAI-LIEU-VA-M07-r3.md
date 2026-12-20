# K4-KET-QUA-TAI-LIEU-VA-M07 r3 — tài liệu `{KET_QUA_FILE}` và `--offline-ket-qua`; khoá `finally` đóng fd ghim quanh `_doc_ket_qua`
packet_id: K4-KET-QUA-TAI-LIEU-VA-M07
revision: 3
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái `proposed`. Chưa đóng băng, chưa có lease. Dùng ngày 20-12-2026, giờ UTC.
Nền đo và review theo handoff là `deda408bd3a2056063ca2eacb62d7a9d11852971` (PR #1805).
Lúc 06:50Z, `origin/master` đã tới `119bb69bdd89f30ad730d882351a0cddcdccc3a4`, thêm một mục trước
`{PROMPT_FILE}`. Số dòng §3 chỉ áp dụng cho nền đo. Dùng mốc văn bản khi dựng nháp.
Đo lại trước mỗi bước công bố theo L5. Giữ Q1–Q11 của phiên `session_015GtxraFkPSaDHtQF83oYdM`.

## 0. Sửa so với r2

Đặc tả r2 tại `0e4deae` có SHA-256 `cf294396baa495c16c4f4314e0a1a802250b8451a19f9227a05afe8772b5d6c4`.
Hai lượt đặc tả của Google Antigravity (`f2bfd246`, `13f44dc8`) đều `changes_requested`.
Hồ sơ tại `ccc0845553bdc3a1105746fcab7ef11d0764a3ad`, dưới `ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07/review/`.
Lúc 06:50Z, đối chiếu hai bản ghi theo lớp cho thấy lượt 2 đóng hai trong bốn lớp mở của lượt 1.
Giữ các phần đã đóng S01–S03, S06–S08. Đây là revision cuối trong phạm vi hiện tại theo ADR-0069 Q2.
Codex soạn đặc tả, Google Antigravity review độc lập. Chưa có lời gọi Codex review r3.

| Finding lượt 2 | Thay đổi |
|---|---|
| S04 P2, VÁ HỜ | Theo [sổ #1806](https://github.com/ducthangho/tra-luat/issues/1806#issuecomment-7881976317), bỏ kiểm cực tính. D1 và S1 chỉ đo cấu trúc. Reviewer kiểm nghĩa theo §8.3. Có cả đoạn skill và cách dựng nháp. |
| S05 P3, VÁ SINH LỖI MỚI | §10 dẫn tên nguồn luật, giới hạn E2 về ca Windows theo M3(c). |

## 1. `packet_id` · `packet_issue`

- `packet_id`: `K4-KET-QUA-TAI-LIEU-VA-M07`
- `packet_issue`: #1806

## 2. `nguon_cap_viec`

Packet khắc phục, kế nhiệm #1695. Nguồn: bản ghi M8 của #1695
https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7880879628 (`no_con_mo` mục 1, 2). Ba mục nợ còn lại
xử lý ngoài packet theo Q1, ghi ở https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7881053866.

## 3. Vấn đề (đo trên nền `deda408`)

1. **M07 vế 2** (P3, lớp `thieu-ca-va-dot-bien-nghiem-thu-dac-ta`; review mã lượt 4 của #1695, Google Antigravity, launcher
   run `ef607e39`, verdict ở tag `luu-tru/wp1695-r4-lease-hoso`, `ops/specs/K4-VERDICT-CO-BAM/review/ma-4-antigravity/`).
   `.claude/dev/launcher.py:3214–3219` gọi `_doc_ket_qua` trong `try`, đóng fd ghim `dfd_kq` trong `finally`. Đo lúc 06:48:26–06:50:53Z:
   hai đột biến (bỏ `try/finally` giữ lời gọi trần; `finally: pass`) đều SỐNG trước năm ca `r1695_*` (10/10 lượt `qua`).
   `_FdGhim` (`launcher.py:1239–1245`) tạo `da_dong` lười trong `dong()` và đặt `__del__ = dong`.
2. **Tài liệu.** Đo 06:46Z bằng `git grep` trên `deda408`: 0 dòng chứa `KET_QUA_FILE` hoặc `offline-ket-qua` trong `docs/` và
   `.claude/skills/`. Mục `{PROMPT_FILE}` ở `docs/GOI_AGENT_DA_NEN.md:588–604`, mục kế tiếp
   `### Neo theo *kho*, không theo đường dẫn` ở dòng 606. Đoạn "Dạng này KHÔNG dùng được khi bọc bằng `launcher.py run`" ở
   `.claude/skills/cross-review/SKILL.md:122–127`.
3. **Hợp đồng cần tài liệu hoá** (đọc lại từ mã `deda408`):
   - `launcher.py:2880`: `co_kq` đúng khi một đối số bất kỳ của lệnh chứa `{KET_QUA_FILE}`. Chỗ giữ được thay ở MỌI lần xuất
     hiện, kể cả lồng trong đối số, bằng đường dẫn tuyệt đối `<thư mục lượt>/ket-qua.json` (`_TEN_KET_QUA`). Người gọi không
     có cờ chọn vị trí.
   - `launcher.py:2881–2882`: khi `co_kq`, bốn khoá `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai`
     (giá trị đầu `khong_chay`) điền ngay lúc lập bản ghi lượt sau `_cap_id`, TRƯỚC khi kiểm prompt và trước khi thay chỗ giữ
     trong lệnh con. Lỗi chốt hay probe trước `_cap_id` không có bốn khoá. Lệnh không có `{KET_QUA_FILE}` thì `run.json`
     không có khoá `ket_qua_*` nào.
   - `launcher.py:1257–1291`, `_doc_ket_qua` trả: `co` (tệp thường, đọc được; kèm băm và số byte của đúng lần đọc), `vang`
     (`FileNotFoundError`), `khong_hop_le` (không phải tệp thường: symlink, thư mục, FIFO; hoặc nền không có `dir_fd` mà danh
     tính thư mục lượt đổi, hay reparse point, hay `(st_dev, st_ino)` lệch), `khong_doc_duoc` (tệp thường mà mở hay đọc lỗi).
     Cộng `khong_chay` ⇒ năm giá trị.
   - `launcher.py:3141–3145`, `619–646`: `_cho_cay_chet_truoc_bam` đợi cây tiến trình chết, CÓ HẠN; hết hạn, bị ngắt hay nền
     không dò được thì ghi `log_bam_cay_da_chet = False`. `launcher.py:3214–3219`: tệp vẫn được đọc sau phép đợi ấy, cùng
     mốc với băm `stdout.log`/`stderr.log`, một lần, một luồng (`_doc_fd_tron`). `ma_thoat` không đổi theo trạng thái tệp.
   - `packet_loop.py:3926–3968`: `kiem-merge` nhận `--offline-run-json` cùng `--offline-stdout`, `--offline-ket-qua`, hoặc cả
     hai (khi có cả hai thì cả hai vế phải đạt). Với `--offline-ket-qua`: `run.json` có `ket_qua_trang_thai == "co"` và
     `ket_qua_sha256` khớp băm tệp; tệp là `verdict_lop.v1` hợp lệ nội tại, `packet_id` khớp lease, `doi_tuong` là head,
     `ket_luan == "approve"`; P3 mở trong tệp đổ vào K5.

## 4. `review_class`

`sensitive`. Đo: `ops/lease_publish.py` `_tinh_lop_tu_write_set` trên từng đường dẫn của `write_set` trả `sensitive` qua
nhánh mặc định fail-closed (không đường nào có trong `_BANG_LOP`, `ops/lease_publish.py:59–67`, `394–395`; đo của reviewer
lượt 1, mục S08). Windows M3: `required` theo bước 2 vì diff chạm `.claude/dev/**` (và dòng `windows: required`);
`full_mutant_audit` bắt buộc theo M9.

## 5. `write_set`

- `.claude/dev/launcher_test.py`
- `docs/GOI_AGENT_DA_NEN.md`
- `.claude/skills/cross-review/SKILL.md`

## 6. `ngoai_pham_vi`

- Không sửa `.claude/dev/launcher.py`, `.claude/dev/packet_loop.py`: mã đã đúng (ca nháp xanh trên nền, §8.2).
- Không sửa `packet_loop_test.py`: các ca `cong_c_k4v_*` của #1695 đã phủ K4.
- Không thêm công cụ đo vào kho: `kiem_tai_lieu.py`, `dot_bien_tai_lieu.py` là bằng chứng của đặc tả (§8.1), chạy ngoài giàn.
- Tài liệu không chép luật protocol. `doctrine-scan` chỉ canh n-gram nguyên văn từ `docs/PROTOCOL_DA_PHIEN.md` (≥10 từ với
  skill, ≥15 với `CLAUDE.md`) và `FORBIDDEN_DOCTRINE_PHRASES`; nó không đọc `docs/adr/` và không bắt câu ngắn hay diễn đạt
  lại (nợ `INV-20-CHI-DO-CHEP-NGUYEN-VAN` của `ADR-0068`). Phần ấy do reviewer đọc.
- Tài liệu không ghi tên ca test trong dấu nháy ngược (quy tắc L12 của `doc-claims-check`).
- Windows M3 và `full_mutant_audit` của mã đã land ở `deda408`: đo ngoài packet (#1695 issuecomment-7881053866).

## 7. `muc_tieu`

1. `.claude/dev/launcher_test.py` — một ca `r1806_dong_fd_khi_doc_kq_nem` và bốn đột biến, theo bản nháp
   `bang-chung/ca_nhap.py` (§8.1). Ca:
   - thay `m._doc_ket_qua` của module thử (`_tai_launcher_thu`) bằng hàm bọc: ghi lại `dfd` nhận được (giữ tham chiếu mạnh
     tới `_FdGhim`), khi `dfd` khác `None` thì `os.fstat(dfd)` (fd phải còn mở lúc vào), ném `KeyboardInterrupt` ở vòng
     `nem=True`, ngược lại gọi hàm gốc;
   - hai vòng `nem=False`, `nem=True`, mỗi vòng chạy `lenh_run` thật qua `_r1695_trong` với `{KET_QUA_FILE}` trong lệnh con;
     đòi đúng một lần gọi hàm bọc; `nem=True` thì `KeyboardInterrupt` ra khỏi `lenh_run`; `nem=False` thì lượt trả `0`;
   - có `dir_fd`: `getattr(g, "da_dong", False) is True` và `os.fstat(int(g))` ném `OSError` `EBADF`; không `dir_fd`: `g is None`;
   - `gc.disable()` trong ca; `finally` của ca khôi phục hàm gốc, gọi `dong()` cho mọi fd còn giữ, trả `gc` về trạng thái trước ca.
   Kèm `import gc` ở đầu tệp (nền chưa import). Bốn đột biến trên `.claude/dev/launcher.py`, đích `r1806_dong_fd_khi_doc_kq_nem`,
   mỗi cái mang phần tử thứ tư `("posix", "khong dir_fd thi dfd_kq luon None (#1806)")`:
   - `r1806_bo_try_finally_doc_kq`: bỏ `try/finally`, giữ lời gọi đóng sau lời gọi đọc (chỉ hỏng đường ngoại lệ);
   - `r1806_bo_dong_trong_finally`: `finally: pass` (hỏng cả hai đường);
   - `r1806_finally_thanh_except`: `except BaseException:` đóng rồi `raise` (chỉ hỏng đường thường);
   - `r1806_dong_truoc_doc`: đóng `dfd_kq` trước lời gọi đọc.
2. `docs/GOI_AGENT_DA_NEN.md` — mục `### \`{KET_QUA_FILE}\` — tệp kết quả của lượt, có băm` đặt NGAY SAU mục `{PROMPT_FILE}`
   (trước `### Neo theo *kho*, không theo đường dẫn`), nội dung theo §3 mục 3, theo bản nháp `bang-chung/muc_nhap.md` (§8.1).
   Câu chữ có thể đổi. Cần cả D1 và đối chiếu nghĩa §8.3.
3. `.claude/skills/cross-review/SKILL.md` — một đoạn ngay sau đoạn kết bằng `bản chụp), chứ đừng dán cả prompt vào argv.`
   (dòng 127): dặn reviewer ghi `verdict_lop.v1` vào `{KET_QUA_FILE}`, đưa `run.json` và tệp ấy cho
   `kiem-merge --offline-run-json … --offline-ket-qua …`, trỏ về mục mới của `docs/GOI_AGENT_DA_NEN.md`. Chỉ hướng dẫn cú pháp. Cần S1 và đối chiếu §8.3.

## 8. `nghiem_thu`

| id | mục tiêu | phép đo | làm nó ĐỎ |
|---|---|---|---|
| A1 | 1 | `launcher_test.py --lap-ca r1806_dong_fd_khi_doc_kq_nem --lan 3` và lượt chạy trọn: ca `qua` 3/3, Linux | nền: `--lap-ca` không có ID ⇒ rc 2 (đã đo); xoá ca ⇒ đỏ |
| A2 | 1 | `launcher_test.py --dot-bien`: bốn đột biến `r1806_*` mỗi cái GIẾT `r1806_dong_fd_khi_doc_kq_nem` bằng `TinHieuChotCa` của chính ca ấy | một đột biến sống, hay chết bằng lỗi khác (tín dụng giả) ⇒ đỏ |
| A3 | 1 | ca không xanh nhờ `__del__`: `r1806_bo_dong_trong_finally` (không ai đóng fd tường minh) phải làm ca đỏ 10/10 lượt `--lap-ca … --lan 10` trên bản sao đã áp đột biến | 1 lượt xanh ⇒ ca dựa vào `__del__` ⇒ đỏ |
| A4 | 1 | không `dir_fd`: ca `qua` (Windows thật trong M3; trên Linux mô phỏng `_CO_DIR_FD = False` bằng cách bọc `_tai_launcher_thu`); bốn đột biến báo `KHONG DO DUOC` có lý do | ca `hong` hay `BO QUA` trên Windows ⇒ đỏ (K6 đòi mọi ca `passed`); gỡ phần tử `("posix", …)` của một đột biến ⇒ trên Windows nó báo `SAI` vì ca vẫn `qua` |
| D1 | 2 | `python -I bang-chung/kiem_tai_lieu.py <gốc kho>` in `D1 DAT` theo quy ước dưới bảng | thiếu mục, sai vị trí, sai danh sách, thiếu khoá hay tách hai cờ sang hai khối đều đỏ |
| S1 | 3 | cùng lệnh in `S1 DAT` khi đoạn ngay sau mốc §7.3 có đủ `verdict_lop.v1`, `{KET_QUA_FILE}`, `--offline-run-json`, `--offline-ket-qua`, `docs/GOI_AGENT_DA_NEN.md` | đổi hậu tố từng tên, chen hoặc tách đoạn, thay đoạn bằng khối mã đều đỏ |
| R1 | 2, 3 | reviewer ghi bảng §8.3 trên văn bản thực và thử phản chứng từng hàng | thiếu, đảo nghĩa, mâu thuẫn ở bất cứ câu nào hoặc thiếu bằng chứng đối chiếu thì chưa đạt |
| S2 | 2, 3 | `python .claude/dev/packet_loop.py doctrine-scan --root . --path docs/GOI_AGENT_DA_NEN.md`: rc 0 và dòng `doctrine-scan: sạch — đã quét 13 tệp, 0 chỗ chép doctrine` | chép một câu 14 từ ngoài khối mã của `docs/PROTOCOL_DA_PHIEN.md` vào mục mới ⇒ rc 6; vào đoạn skill mới ⇒ rc 6 (đã đo cả hai, §8.2) |
| G1 | mọi | `python scripts/tl.py --selftest` N/N; `python scripts/tl.py doc-claims-check --strict --json` `ok: true`, `flags: []`; `launcher_test.py` trọn bộ: tập đỏ trên head ⊆ tập đỏ trên nền; `--dot-bien` không đột biến sống ngoài tập sống của nền; Ruff F trên `launcher_test.py` bằng nền (5); `git diff --check` sạch; `git diff --numstat` trong trần `ADR-0053` | bất kỳ vế nào lệch ⇒ đỏ |
| G2 | mọi | Windows M3 cặp nền/ứng viên (`ADR-0060` M3); `full_mutant_audit` M9 trên ứng viên | M3: ca mới không `passed` trên Windows ⇒ đỏ; M9: run không success ⇒ đỏ |

**Quy ước D1 và S1 (L6 a–c).** Đọc Markdown theo dạng đang dùng của kho. Dùng tiêu đề ATX cấp 1–3 để cắt mục.
Không cắt mục hay tách đoạn theo nội dung khối rào (dấu huyền hoặc dấu ngã, ít nhất ba dấu). Khối mã đứng riêng.
Gộp khoảng trắng trong từng đoạn, dừng ở dòng trống hoặc biên khối. Tên kỹ thuật phải nguyên vẹn.
Không ghép hai đoạn để đủ tên. Mốc skill duy nhất là cuối đoạn §7.3.
D1 đòi đồng thời các điều sau trong tài liệu.

- Đúng một dòng tiêu đề nguyên văn như dòng đầu `muc_nhap.md`, ngay sau mục có tiêu đề bắt đầu bằng `` ### `{PROMPT_FILE}` ``.
- Trong mục có đúng năm gạch đầu dòng ngoài mã. Mỗi gạch mở bằng một nhãn nguyên từ, có thể bọc trong dấu huyền.
  Tập nhãn đúng bằng `khong_chay`, `co`, `vang`, `khong_hop_le`, `khong_doc_duoc`, mỗi nhãn một lần.
- Trong phần văn bản ngoài khối mã của mục có đủ `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai`.
- Có ít nhất một khối mã ví dụ đóng rào chứa cả `--offline-run-json` và `--offline-ket-qua`.

Nền thiếu nội dung phải đỏ, nháp đủ phải xanh. L6(d) không áp dụng vì đếm trực tiếp từng tên và từng gạch,
không khớp số viết trong văn xuôi. L6(e) không áp dụng vì không có tuyên bố cổng vắng trên toàn kho.

### 8.1 Bằng chứng của đặc tả

Tại `ops/specs/K4-KET-QUA-TAI-LIEU-VA-M07/bang-chung/`, SHA-256 đo 06:51Z.

- `ca_nhap.py` `9a4871e20340845ffac04f6b88fc0c9ba0665f69577a0c360fba098a5ba41219`
- `dot_bien_tai_lieu.py` `1b9e7b3e924aff3bea12dbefc72da15cf46243701bbf847571d30482ac943761`
- `dung_nhap.py` `d221ab9b7bdb05488255a819dab0efb97a6240af6b4ee4dd5eaf5563f91c2ee6`
- `kiem_tai_lieu.py` `61417c7e9761f0194bfb1e01abc91aeb45ab2cc5f7f9d0ed2f36a7cac83b68c4`
- `muc_nhap.md` `f418d7b472c5b0cc67687e80e1825dff9415d7cc104396673cb395b2e0be9c96`
- `skill_nhap.md` `24ecf0354e789f9efb05f98ea9355b1cb4690156ed7a30fdff52b063361b2a34`

Từ thư mục chứa `bang-chung/`, chạy `python -I bang-chung/dung_nhap.py <bản sao sạch deda408>` trên Linux UTF-8.
Công cụ chèn ba đoạn nháp và dựng bốn mục trong `DOT_BIEN` trên bản sao ngoài cây làm việc.
Chạy D1/S1 trên nền và nháp, rồi `python -I bang-chung/dot_bien_tai_lieu.py <gốc nháp>`.
Với A2 chạy `chay_dot_bien()` của module `launcher_test` trên nháp, chỉ giữ các mục `r1806_*` trong
`DOT_BIEN`, đặt `DOT_BIEN_HOOK` và `DOT_BIEN_HARNESS` rỗng trong bộ nhớ. Để lặp từng ca, áp riêng
cặp thay thế của từng mục vào bản sao tạm của `.claude/dev/launcher.py` cạnh bộ thử rồi dùng `--lap-ca`.

### 8.2 Đã đo trên Linux ngày 20-12-2026 (UTC)

- 06:48:26–06:50:53, A1 nền khớp 0 ca, rc 2. Nháp qua 3/3 lượt. Hai đột biến đầu của §7.1
  sống trước năm ca `r1695_*` (10/10 lượt qua).
- Cùng đợt, A2 giết 4/4 đột biến bằng `TinHieuChotCa` của ca mới, 0 lỗi chấm. Theo thứ tự §7.1,
  bỏ try làm rò ở `nem=True`, bỏ đóng và đổi sang except làm rò ở `nem=False`, đóng trước đọc gây
  `Bad file descriptor`. A3 bỏ đóng làm đỏ 10/10 lượt. A4 mô phỏng `_CO_DIR_FD=False` cho ca `qua`,
  đặt `LA_WINDOWS=True` khi chấm cho 4/4 mục `KHONG DO DUOC` kèm lý do.
- 06:51:03, D1 và S1 cùng đỏ trên nền (rc 1), cùng đạt trên nháp (rc 0). Đúng 35/35 đột biến.
  D1 có 22 đỏ (tiêu đề, vị trí, biên mục, từng trạng thái, nhãn lặp hoặc thừa, hậu tố, vị trí nhãn,
  từng khoá, từng cờ và rào mã) và 3 xanh (từ đệm, ngắt dòng, thêm dòng `#`, tiêu đề và gạch trong mã).
  S1 có 8 đỏ (từng tên, chen đoạn, tách đoạn, thay bằng mã) và 2 xanh (ngắt dòng, từ đệm).
- 06:48–06:49, S2 nền và nháp cùng rc 0, quét 13 tệp và 0 chỗ chép. 06:50:09–06:50:11, chèn riêng
  14 từ cách nhau bằng khoảng trắng đầu §1 protocol (từ “Hệ” đến `awaiting_land`) vào mỗi phần mới
  cho rc 6 ở cả hai lần.
- 06:48–06:50, G1 từng phần. Lượt đầu thiếu đối tượng Git `f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd`
  của ADR-0060. Sau khi fetch commit ấy, `doc-claims-check --strict --json` trên cả hai cây cùng rc 0,
  `ok: true`, `flags: []`, 136 tệp. Ruff F nền và nháp cùng 5 lỗi. `git diff --check` sạch.
  06:51:03 dựng lại cho cùng diff, `launcher_test.py` +63 (gồm 17 dòng bảng), tài liệu +34, skill +5,
  tổng 3 tệp, +102 dòng, không xoá dòng nào.

### 8.3 Nghĩa từng câu do reviewer đối chiếu

Reviewer ghi câu và vị trí thực tế cho từng hàng, tự đặt phản chứng và ghi kết quả, kể cả khi D1/S1 xanh.
Đọc cả câu ngoài bảng để bắt mâu thuẫn. Các dòng sau trỏ vào nháp, không phải kết luận review.
Ví dụ đổi `vang` thành mô tả đọc thành công mà giữ nhãn thì R1 đỏ dù D1 xanh.

| Gạch §3 mục 3 | Dòng nháp | Những điều cần kiểm với mã |
|---|---|---|
| 1 | `muc_nhap.md` 3–6 | Mọi lần thay kể cả lồng, đường tuyệt đối trong thư mục lượt, người gọi không chọn vị trí |
| 2 | 8–10 | Có và không có chỗ giữ, đủ khoá và giá trị đầu, thứ tự so với cấp ID, kiểm prompt và thay chỗ giữ, lỗi trước cấp ID |
| 3 | 12–18 | Đối chiếu riêng từng trạng thái, băm và byte cùng lần đọc, phân biệt vắng, không hợp lệ và lỗi đọc trên cả hai nền |
| 4 | 20–22 | Đợi hữu hạn, hết hạn, ngắt hoặc không dò được vẫn đọc, cờ log, mốc băm, một lần một luồng, mã thoát |
| 5 | 24–33 | Ví dụ và tổ hợp cờ, cả hai vế cùng đạt khi khai cả hai, trạng thái, băm, tính hợp lệ, packet, head, kết luận và P3 sang K5 |
| §7 mục 3 | `skill_nhap.md` 1–4 | Yêu cầu ghi verdict review mã vào đúng chỗ giữ, chuyển đúng cặp tệp cho cổng và trỏ đúng mục |

## 9. `tran_*`

Dòng khai ở đầu tệp: `ADR-0055` (trần lời gọi Codex), `ADR-0053` (trần kích thước `sensitive`), `ADR-0069` (dừng sớm). Bản
nháp đo +102 dòng (06:51Z) thêm trên 3 tệp (§8.2). Không khối `nang_tran`. Review do Google Antigravity thực hiện; không ngân sách mềm.

## 10. `luat_dung`

- Điểm dừng theo protocol §12, ADR-0053, ADR-0055 và ADR-0069 Q2 (trần), Q3 (thu hẹp hoặc tách), Q4 (lớp lặp).
- E1 (bế tắc sau `xet_lai_cach_lam`): mang theo gốc rễ, các phương án đã thử và vì sao hỏng, một đề xuất.
- E2 (tài nguyên hay quyền chủ kho giữ; không gồm trần của Q2): duyệt băm đặc tả, cấp lease và cho phép nhánh, duyệt merge
  M7, máy Windows cho M3 không có hay ca đỏ thuộc tệp trong `write_set` theo ADR-0060 M3(c), lượt `full_mutant_audit` không chạy được, thiếu quyền mở Issue mới khi tách
  theo Q3. Mang theo mức đã dùng, còn thiếu bao nhiêu, để làm gì.
- E3 (bằng chứng đảo một quyết định Q1–Q11, kể cả: ca mới không xanh được trên mã `launcher.py` hiện hành, tức mã sai):
  dừng, không tự mở rộng `write_set`. Mang theo quyết định nào, bằng chứng, hậu quả nếu giữ nguyên.

## 11. `pham_vi_e`

Không chạm E4, E5: packet thêm ca test và tài liệu, không đổi cổng merge, không đổi luật. #1806 không thuộc Mission đã
duyệt hướng nên đặc tả chờ chủ kho duyệt băm (E2).

## 12. `hinh_dang_ke_thua`

Đối chiếu lúc 06:50Z. Chép từ tám bản `verdict_lop.v1` của #1695 (tag `luu-tru/wp1695-r4-lease-hoso`). Đếm theo `ADR-0069` Q4 mục 1 (chỉ lượt
khác `approve`); kế thừa theo Q3: lớp có từ hai lần ở #1695 tính là đúng hai lần ở #1806.

| lớp | lần ở #1695 (lượt) | kế thừa vào #1806 | #1806 đến nay | lần kế tiếp |
|---|---|---|---|---|
| `tuong-thich-windows-ca-va-dot-bien-launcher` | 2 (mã-1, mã-3) | 2 | dac_ta-1 (S01) ⇒ lần 3, sổ -7881326624 | lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng, tách |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | 3 (đặc tả-1, -2, -3) | 2 | dac_ta-1 (S02–S04) ⇒ lần 3, sổ -7881326718, dac_ta-2 (S04) ⇒ lần 4, sổ -7881976317 | lần 5 ⇒ dừng cứng, tách |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | 3 (đặc tả-1, -2, -3) | 2 | dac_ta-1 (S07, S08) ⇒ lần 3, sổ -7881326831 | lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng, tách |
| `thieu-ca-va-dot-bien-nghiem-thu-dac-ta` | 2 (mã-1, mã-3) | 2 | chưa | lần 3 ⇒ sổ; lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng |
| `hop-dong-duong-dan-va-toctou-ket-qua` | 3 (đặc tả-1, -2, -3) | 2 | chưa | lần 3 ⇒ sổ; lần 4 ⇒ sổ mới; lần 5 ⇒ dừng cứng |
| `sai-luat-luat-dung-va-ma-e` | 1 (đặc tả-1) | không (dưới hai) | dac_ta-1 (S05, S06) ⇒ lần 1, dac_ta-2 (S05) ⇒ lần 2 | lần 3 ⇒ sổ |

Lớp chỉ có một lần ở #1695 và đã đóng, không kế thừa theo Q3, ghi để tham chiếu (L4): `ro-ri-fd-ghim-ket-qua-khi-ngoai-le`
(mã-1, đóng ở mã-3), `k4-k5-va-mien-cong-che-nhau` (đặc tả-1, đóng ở đặc tả-2).

## 13. Thứ tự và lease

Base dự kiến: `deda408`. Đo `ai-dang-giu` cho ba đường dẫn của `write_set` sau `git fetch --prune` trước khi cấp lease.
Nhánh dự kiến: `ops/lease-k4-ket-qua-tai-lieu-va-m07-r3-g1-codex` (lease) và `agent/k4-ket-qua-tai-lieu-va-m07-r3-g1-codex`
(ứng viên); chủ kho cho phép từng nhánh khi cấp lease (E2).

## 14. `chua_do_duoc`

- Máy không đo nghĩa của bất kỳ câu nào, kể cả phủ định, nội dung sau nhãn, tính đúng của ví dụ và hướng
  dẫn trong skill. R1 do reviewer đối chiếu theo §8.3. Bộ đo chỉ xử lý dạng Markdown nêu ở §8.
- `doctrine-scan` không bảo đảm bắt câu từ ADR, câu ngắn hoặc diễn đạt lại (§6).
- A1 và A2 trọn bộ, A4 trên Windows thật, G1 trọn bộ và G2 chưa đo trên ứng viên. Khi có ứng viên,
  executor ghi log và so nền cùng ID, đọc báo cáo M3 và kết quả run M9. Mô phỏng ở §8.2 chỉ kiểm nhánh dự phòng.
