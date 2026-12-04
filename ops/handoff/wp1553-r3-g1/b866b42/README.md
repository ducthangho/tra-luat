# wp1553 r3 g1 — handoff LƯỢT 3, ứng viên `b866b42` (SYMLINK-VA-TEN-THEO-NEN, gộp #1552) — BẢN GIAO SỚM

Nhánh này là SỔ SÁCH: chỉ có thư mục `ops/handoff/wp1553-r3-g1/b866b42/`. Không chứa tệp nào của write set. Nhánh mã
`claude/wp1553-r3-g1` CHƯA push, CHƯA có PR (ADR-0060 M5/M12); ứng viên giao bằng bundle.

| | |
|---|---|
| Packet | #1553 (`wp1553`), revision 3, generation 1; gộp #1552 |
| Đặc tả | `ops/specs/wp1553-r3.md` @ `f0984d56162fd4269a41d5d0c2920aa6b3bc574c`, sha256 `2e83c11bfabe33880f750d3efa80cacda949868ce226000198a13461c09c3852` |
| Lease | `wp1553-r3-g1-claude-20261203` (`ops/wp1553-r3-lease` @ `c0c1c04`), hết hạn `2026-12-06T05:55:55Z`; trần 4 tệp / 700 dòng thêm (`nang_tran_lan_2`) |
| Base | `f40e2f4885c5f3425504470fcc3355bb1be33ca4` |
| Lượt 2 (đã review) | `7991e8301d847dd0c472f154c8ef1af3988244f4`: verdict `changes_requested`, một finding P2 (W04); L8 `can_chu_kho` (#1553 issuecomment-7396044344, VERDICT.json sha256 `f193afd3…08ceda`) |
| Ứng viên lượt 3 | `b866b426e8b8ac4b5c2c6bbe13460263377e29ea`, tree `da301747ee95dba46c98d81f56a8c94606464143`; ba commit NẰM TRÊN `7991e83` (`dc6f822`, `cef9533`, `b866b42`), không viết lại lịch sử đã review |
| Diff | so với base: 4 tệp, +599 −96 (trần 700); so với lượt 2: 2 tệp (`ops/gate_output_doi_chieu.py` +18 −21, `ops/gate_output_doi_chieu_test.py` +70 −22) |
| Bundle | `wp1553-r3-b866b42.bundle`, 30824 byte, sha256 `728e6e4ea2f2dbb546c294e59f7034c4724f69a6bfaa62fec356763f4b0c85ab` |
| Executor | `session_015GtxrYYtiiFiyR9Hfmo4QE` (Claude Code, container cloud Linux) |

## Trạng thái bản giao này

Giao SỚM theo yêu cầu điều phối (tin 00:34Z ngày 04-12). Trên `b866b42` đã xong và ĐẠT: bước 1, 2, 3 (+R3), 5, 6, tập D2b riêng (20 ca hai bản
Python, 79 đột biến), probe NTFS và `cong_d2b` trên Windows thật. **Bước 4 (64 mảnh) và bước 7 (1029 đột biến) đang chạy**, ghi `not_run`;
bước 1 và 2 trên Windows đang chạy. Kết quả sẽ thêm bằng `handoff-bo-sung.yaml` ở một commit mới của nhánh này, không đổi SHA ứng viên.

## Đọc gì trước

1. `handoff.yaml` — mục `duong_vao_w04` (bảng rà 4 chỗ dùng `_ten`, ca và đột biến từng đường vào), `prior_class_status` (6 lớp), `bang_U_F`,
   `diem_lech_chu_dac_ta` (L8 có đoạn `phuong_an_L8` viết để chủ kho duyệt nguyên văn), `dinh_chinh`, `chua_do_duoc` (có TOCTOU).
2. `gate/ca-moi-tren-ma-cu.log` — ca mới trên mã base, 4ff8491, 7991e83: W04 tái hiện trên 7991e83 ở cả sáu biến thể, base không có.
3. `gate/windows/KET-QUA-WINDOWS.md` — W04 trên NTFS thật: 8 khoá `[]` trên 7991e83, cả 8 `["readback"]` trên ứng viên.
4. `gate/db-chi-tiet-p313.tsv` — 199 đột biến `w_`/`m`: assertion đã giết từng cái.

## Bản vá, một đoạn

`_ten(thu_muc)` trả danh mục thô `{tên: lstat | None}`: vắng = không có; None = có trong liệt kê mà chưa gắn được với đúng một mục;
`lstat` = gắn được. Lượt 2 trả tập tên đã lọc, nên tên chưa gắn biến mất trước phép đếm readback (W04). Bốn chỗ dùng `_ten` nay quyết từ chính
lần `lstat` ấy; hàm `_loai` (một `lstat` lần hai theo tên) bị bỏ. `kiem_mien` từ chối khi có tên KHỚP MẪU chưa gắn, trước phép đếm "đúng một".

## Nhập ứng viên (M4)

Cần base `f40e2f4` trong kho nhận. Bundle mang cả bảy commit, không cần bundle lượt trước.

```
git bundle verify wp1553-r3-b866b42.bundle
git fetch wp1553-r3-b866b42.bundle claude/wp1553-r3-g1:claude/wp1553-r3-g1
git rev-parse claude/wp1553-r3-g1 claude/wp1553-r3-g1^{tree} claude/wp1553-r3-g1~3 claude/wp1553-r3-g1~6 claude/wp1553-r3-g1~7
# đòi: b866b426e8b8ac4b5c2c6bbe13460263377e29ea · da301747ee95dba46c98d81f56a8c94606464143 · 7991e8301d847dd0c472f154c8ef1af3988244f4 · 4ff8491cdfec97a9294a351a9c37314ba22ec0f3 · f40e2f4885c5f3425504470fcc3355bb1be33ca4
```

Phép kiểm ở đây: `gate/bundle_verify.log` (nhập vào một kho mới không có ứng viên).

## M3 Windows (đặc tả mục 6 bước 8)

Chạy riêng cho CPython 3.12.10 và 3.13.17, mỗi bản một venv có PyYAML 6.0.3. `<py>` là interpreter của venv; chạy từ gốc clone ứng viên.

```
<py> -B ops/gate_output_doi_chieu_test.py            # bước 1: CA 79/79 · DOT BIEN 211/211 · TU KIEM PHAN HANG: DAT · TONG: DAT (số trên Linux)
<py> -B ops/land_evidence_nguon_test.py              # bước 2: CA 40/40 · DOT BIEN 145/145
<py> -B <thư mục này>/cong_cu/chay_tap.py . ca cong_d2b_   # 20 ca, dòng `TAP: 20/20 dat`
<py> -B <thư mục này>/cong_cu/probe_bi_danh_ntfs.py <gốc ứng viên> <gốc clone 7991e83>   # exit 0; gốc thứ hai phải in 8 dòng FAIL_OPEN của W04
```

Điểm cần biết khi đọc kết quả Windows của ca mới:

- **w23–w25** dùng `os.link` (hardlink thật) và bơm `os.lstat`; cặp bí danh tên THƯỜNG đi qua seam; hai cặp tên thật có dấu chấm, khoảng trắng cuối
  bị chốt `os.sep == "/"` của `_bi_danh` loại ra trên Windows (Win32 không tạo được chúng) — probe NTFS đo đúng hai cặp ấy bằng `\\?\`.
- **w26** dùng `os.link` trong cây provenance.
- **mục `chinh_goc` của w01** tạo symlink `sub/lk` → `..` (đích là thư mục): Windows tự chọn loại symlink thư mục khi đích tồn tại.
- Dạng đích `os.readlink` và `MODULE_SEP`: probe in `readlink(lk2 → 'sub/t.txt')` và `MODULE_SEP`.

## Công cụ đo (`cong_cu/`, driver ngoài kho, không thuộc write set)

`dung_rig.sh` (ba clone một lệnh) · `chay_l3.sh` (mọi gate, chạy lại được sau khi container khởi động lại) · `gate.sh` · `manh.sh` ·
`quet_tiep.py` (bộ quét ghim có điểm dừng, dùng chính `_mot` của công cụ) · `ca_module.py` · `db_chi_tiet.py` · `chay_tap.py` ·
`probe_bi_danh_ntfs.py` · `he_qua_hardlink.py` · `so_quet.py` · `bang_noi_dot_bien.py` · `ma_tran_d2b.py` · `bien_the_d2b.py`.
Các script shell mang đường dẫn scratchpad của phiên executor ở biến `S`; đổi biến ấy khi chạy nơi khác.
