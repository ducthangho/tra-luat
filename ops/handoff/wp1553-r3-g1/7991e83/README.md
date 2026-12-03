# wp1553 r3 g1 — handoff LƯỢT 2, ứng viên `7991e83` (SYMLINK-VA-TEN-THEO-NEN, gộp #1552)

Nhánh này là SỔ SÁCH: chỉ có thư mục `ops/handoff/wp1553-r3-g1/7991e83/`. Không chứa tệp nào của write set. Nhánh mã
`claude/wp1553-r3-g1` CHƯA push, CHƯA có PR (ADR-0060 M5/M12); ứng viên giao bằng bundle.

| | |
|---|---|
| Packet | #1553 (`wp1553`), revision 3, generation 1; gộp #1552 |
| Đặc tả | `ops/specs/wp1553-r3.md` @ `f0984d56162fd4269a41d5d0c2920aa6b3bc574c`, sha256 `2e83c11bfabe33880f750d3efa80cacda949868ce226000198a13461c09c3852` |
| Lease | `wp1553-r3-g1-claude-20261203` (`ops/wp1553-r3-lease` @ `fe3c2e8`), hết hạn `2026-12-06T05:55:55Z` |
| Base | `f40e2f4885c5f3425504470fcc3355bb1be33ca4` |
| Lượt 1 (đã review) | `4ff8491cdfec97a9294a351a9c37314ba22ec0f3`: verdict `changes_requested`, 3 finding P2 (#1553 issuecomment-7383857649, VERDICT.json sha256 `17fac0dd…bde14`) |
| Ứng viên lượt 2 | `7991e8301d847dd0c472f154c8ef1af3988244f4`, tree `aba3039d0f299504cd2ced6fea7e982f5ee7b3ea`; ba commit vá NẰM TRÊN `4ff8491` (`3fae448`, `90eeb26`, `7991e83`), không viết lại lịch sử đã review |
| Diff | so với base: 4 tệp, +550 −92 (**chạm trần 550**); so với lượt 1: 2 tệp (`ops/gate_output_doi_chieu.py` +20 −7, `ops/gate_output_doi_chieu_test.py` +112 −8) |
| Bundle | `wp1553-r3-7991e83.bundle`, 24702 byte, sha256 `907e1a1f406c5a476b299f97a8b872768c81ab8879109d00b2bf5548f9adc9ed` |
| Executor | `session_015GtxrYYtiiFiyR9Hfmo4QE` (Claude Code, container cloud Linux) |

## Trạng thái bản giao này

Giao SỚM theo yêu cầu điều phối (tin 23:00Z ngày 03-12): `handoff.yaml` có đủ `prior_class_status`, bảng U/F, đường vào và điểm lệch; gate bước 1, 2,
3, 5, 6 và phần ca của bước 4 đã xong trên `7991e83`. **Bước 7 (bộ quét ghim) và 11 mảnh đột biến CPython 3.12 của bước 4 đang chạy**, ghi `not_run`;
kết quả sẽ thêm bằng tệp `handoff-bo-sung.yaml` ở một commit mới của nhánh này, không đổi SHA ứng viên. Windows local của executor đã có:
`gate/windows/KET-QUA-WINDOWS.md`.

## Nhập ứng viên (M4)

Cần base `f40e2f4` trong kho nhận. Bundle mang cả bốn commit, không cần bundle lượt 1.

```
git bundle verify wp1553-r3-7991e83.bundle
git fetch wp1553-r3-7991e83.bundle claude/wp1553-r3-g1:claude/wp1553-r3-g1
git rev-parse claude/wp1553-r3-g1 claude/wp1553-r3-g1^{tree} claude/wp1553-r3-g1~3 claude/wp1553-r3-g1~4
# đòi: 7991e8301d847dd0c472f154c8ef1af3988244f4 · aba3039d0f299504cd2ced6fea7e982f5ee7b3ea · 4ff8491cdfec97a9294a351a9c37314ba22ec0f3 · f40e2f4885c5f3425504470fcc3355bb1be33ca4
```

Phép kiểm ở đây: `gate/bundle_verify.log`.

## M3 Windows (đặc tả mục 6 bước 8)

Chạy riêng cho CPython 3.12.10 và 3.13.17, mỗi bản một venv có PyYAML 6.0.3. `<py>` là interpreter của venv; chạy từ gốc clone ứng viên.

```
<py> -B ops/gate_output_doi_chieu_test.py            # bước 1: CA 75/75 · DOT BIEN 203/203 · TU KIEM PHAN HANG: DAT · TONG: DAT (số trên Linux)
<py> -B ops/land_evidence_nguon_test.py              # bước 2
<py> -B <thư mục này>/cong_cu/chay_tap.py . ca cong_d2b_   # 20 ca, dòng `TAP: 20/20 dat`
<py> -B <thư mục này>/cong_cu/probe_bi_danh_ntfs.py <gốc ứng viên> <gốc clone 4ff8491>
```

Executor đã chạy đúng bốn lệnh này trên DESKTOP-T9R33P2 (3.12.10 và 3.13.17) theo chỉ thị chủ kho: cả bốn đạt, xem
`gate/windows/KET-QUA-WINDOWS.md`. Base trên Windows chưa đo. Các điểm dưới đây viết TRƯỚC lượt đo ấy; giữ lại để M3 của điều phối đối chiếu:

- **Vế `u.` của `w01`** (nhãn `dich co trong liet ke ma nen khong mo duoc (seam)`): kỳ vọng viết theo nền, `["symlink"]` trên Win32 (tạo `u.` ra `u`,
  đích vắng) và `["OSError"]` trên POSIX. Vế Win32 chưa từng được chạy.
- **Ca `w13`–`w19`** chỉ chạy cặp tên THƯỜNG (`xb` → `x`, dựng qua seam) trên Windows; hai cặp tên thật có dấu chấm, khoảng trắng cuối bị chốt
  `os.sep == "/"` loại ra vì Win32 không tạo được chúng. Mọi đột biến của lớp chết ở cặp tên thường (`gate/db-chi-tiet-p313.tsv`).
- **`w20`** thay `os.lstat` và đếm lần gọi trên đúng đường dẫn `<p>\t.txt`. Nếu trên Windows thứ tự gọi khác Linux thì vế "từ lần gọi 2" lệch
  kỳ vọng: khi ấy cho tôi dòng `DO:w20…` nguyên văn.
- **`w22`** dựng `os.stat_result` từ 10 phần tử đầu với `st_ino` 0.
- Dạng đích `os.readlink` (đặc tả mục 14): probe in dòng `readlink(lk2 → 'sub/t.txt')` và `MODULE_SEP`.

### Probe cặp bí danh THẬT trên NTFS: `cong_cu/probe_bi_danh_ntfs.py`

Ngoài kho, không phải mã thi công. Trên Windows nó tạo `x`/`x.`, `y`/`y ` (khoảng trắng cuối), `<prov>`/`<prov>.`, `t.txt`/`t.txt.` và
`readback-…json`/`readback-…json.` bằng đường dẫn tiền tố `\\?\`, in `os.lstat` (`st_dev`, `st_ino`) theo tên thường và theo tên nguyên văn,
rồi chạy `_ten`, `_tep_trong`, `kiem_ho_so`, `kiem_v4`, `kiem_tep` (V) và `kiem_mien` (readback) của TỪNG gốc trong một tiến trình con riêng.

- exit 0: dưới bí danh, mọi phép đo trên gốc đầu (ứng viên) fail-closed. exit 1: có `FAIL_OPEN <khoá>`. exit 3: `KHONG_DO_DUOC` kèm lý do
  (không dựng được cặp, hoặc nền không coi cặp là bí danh). exit 4: probe hỏng.
- Gốc thứ hai chỉ để đối chiếu: dòng `TAI_HIEN_W01 trên gốc thứ hai: có|không` và danh sách khoá fail-open của nó.
- **Readback** không có đường fail-open trên NTFS thật: tên có dấu chấm cuối không khớp mẫu `readback-*issuecomment-<id>.json`. Ở `4ff8491`
  probe sẽ in `[]` (đọc đúng tệp khớp mẫu); ở ứng viên nó in `["readback"]`. Đó là hệ quả ĐỐI XỨNG đã khai (cả hai tên của cặp bị loại),
  không phải W01.
- **Vế V** cần quyền tạo symlink; không tạo được thì probe ghi `KHONG_DO_DUOC` cho riêng vế ấy.
- Đã chạy trên Linux: `gate/probe-linux.log` (nền thật: exit 3, đúng vì POSIX coi hai tên là hai mục) và `gate/probe-linux-mo-hinh.log`
  (`--mo-hinh` bọc phép đo trong seam `ntfs` của bộ test: ứng viên exit 0, `4ff8491` tái hiện 4 khoá fail-open). `--mo-hinh` chỉ để soát
  logic của probe. Nhánh `\\?\` của probe đã chạy trên Windows thật trong lượt đo của
  executor (exit 0 ở cả hai bản).

## Tệp trong thư mục

- `handoff.yaml`: handoff §7 lượt 2 (`prior_class_status` cho 6 lớp, bảng U/F, đường vào của W01/W02/W03, điểm lệch L1, L8, L9, L10, gate, bước 7).
- `luot-1/`: `handoff-4ff8491.yaml` (handoff lượt 1: các bảng của lớp `archive-loc-mat-du-lieu-kiem`, L2–L7, đo trên base — còn hiệu lực) và
  `VERDICT-luot1.json` (trích từ comment, băm khớp `17fac0dd…bde14`).
- `cong_cu/`: driver đo của executor (ngoài kho): `chay_tap.py`, `ca_module.py`, `db_chi_tiet.py` (đột biến chết Ở assertion nào),
  `probe_bi_danh_ntfs.py`, `bien_the_d2b.py`, `ma_tran_d2b.py`, `bang_noi_dot_bien.py`, `so_quet.py`, `gate.sh`, `manh.sh`, `manh_du.sh`.
  Ba tệp `.sh` mang đường dẫn tuyệt đối của container executor: để đọc cách đo, không để chạy lại nguyên văn.
- `nen/`: đo trên base `f40e2f4` (từ lượt 1, không đổi).
- `gate/`: log gate mục 6 trên đúng `7991e83` (`b1`–`b6`, `manh/`, `ab-r1187/`, `cong_d2b/`, `rig.log`); `gate/quet-som/`: bộ quét ghim trên 24 đột
  biến của các hàm đã sửa (lượt quét đủ của bước 7 chưa xong); `gate/ca-moi-tren-ma-4ff8491.log`: ca mới chạy trên mã lượt 1 (đỏ = tái hiện W01);
  `gate/db-chi-tiet-p313.tsv`: mỗi đột biến chết ở assertion nào; `gate/he-qua-hardlink.log`; `gate/windows/`: kết quả Windows local.
- `SHA256SUMS`: băm mọi tệp của thư mục này (trừ chính nó).
