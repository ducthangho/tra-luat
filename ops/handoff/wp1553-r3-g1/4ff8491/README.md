# wp1553 r3 g1 — handoff ứng viên `4ff8491` (SYMLINK-VA-TEN-THEO-NEN, gộp #1552)

Nhánh này là SỔ SÁCH: chỉ có thư mục `ops/handoff/wp1553-r3-g1/4ff8491/`. Không chứa tệp nào của write set. Nhánh mã
`claude/wp1553-r3-g1` CHƯA push, CHƯA có PR (ADR-0060 M5/M12); ứng viên giao bằng bundle.

| | |
|---|---|
| Packet | #1553 (`wp1553`), revision 3, generation 1; gộp #1552 |
| Đặc tả | `ops/specs/wp1553-r3.md` @ `f0984d56162fd4269a41d5d0c2920aa6b3bc574c`, sha256 `2e83c11bfabe33880f750d3efa80cacda949868ce226000198a13461c09c3852` |
| Lease | `wp1553-r3-g1-claude-20261203` (`ops/wp1553-r3-lease` @ `fe3c2e8`), hết hạn `2026-12-06T05:55:55Z` |
| Base | `f40e2f4885c5f3425504470fcc3355bb1be33ca4` |
| Ứng viên | `4ff8491cdfec97a9294a351a9c37314ba22ec0f3`, tree `5508505ee40fd8817973b6eb849b8d501c8c3991`, một commit, cha = base |
| Bản trước | `a0fa6fd` (chưa giao cho ai): thay sau khi bước 7 chỉ ra năm đột biến sống ở mã mới; `4ff8491` chỉ khác ở `ops/gate_output_doi_chieu_test.py` (+13 −6). Xem `lich_su_ung_vien` trong `handoff.yaml` |
| Bundle | `wp1553-r3-4ff8491.bundle`, 16541 byte, sha256 `ba0ec9704f96820f352a4185ca8e6b54fcb8837ab26fdeba80d88abdec8becff` |
| Executor | `session_015GtxrYYtiiFiyR9Hfmo4QE` (Claude Code, container cloud Linux) |

## Nhập ứng viên (M4)

Cần base `f40e2f4` trong kho nhận (clone nền từ GitHub, `master` lúc cấp lease):

```
git bundle verify wp1553-r3-4ff8491.bundle
git fetch wp1553-r3-4ff8491.bundle claude/wp1553-r3-g1:claude/wp1553-r3-g1
git rev-parse claude/wp1553-r3-g1 claude/wp1553-r3-g1^{tree} claude/wp1553-r3-g1^
# đòi: 4ff8491cdfec97a9294a351a9c37314ba22ec0f3 · 5508505ee40fd8817973b6eb849b8d501c8c3991 · f40e2f4885c5f3425504470fcc3355bb1be33ca4
```

Phép kiểm ở đây: `gate/bundle_verify.log` (verify rc 0; nhập vào một clone của base ra đúng ba hash trên).

## Tập test tập trung cho M3 Windows (đặc tả mục 6 bước 8)

Chạy riêng cho CPython 3.12.10 và 3.13.17, mỗi bản một venv có PyYAML 6.0.3, nền và ứng viên dựng trong cùng một lệnh. `<py>` là
interpreter của venv; chạy từ gốc clone.

```
<py> -B ops/gate_output_doi_chieu_test.py            # bước 1: CA N/N · DOT BIEN M/M · TU KIEM PHAN HANG: DAT · TONG: DAT
<py> -B ops/land_evidence_nguon_test.py              # bước 2
<py> -B <thư mục này>/cong_cu/chay_tap.py . ca cong_d2b_   # tập cong_d2b_* (gồm X1 = cong_d2b_x1_hai_tang_windows); in ID + kết quả, dòng `TAP: N/N dat`
```

- `chay_tap.py` là driver ngoài kho: nạp `packet_loop_test.py` của gốc cho trước rồi gọi `chay_suite` với `chi_chay`. Nó in từng test ID
  kèm `DAT` / `DO` / `BO_QUA`, thoát 0 chỉ khi mọi ca yêu cầu đều chạy và đạt. Trên nền (base) tập `cong_d2b_` có 17 ca, trên ứng viên 20.
- `chay_tap.py . db d2b_` chạy 79 đột biến `d2b_*` bằng đúng `_phan_loai_giet` và nhánh 3 của `_legacy_main` (không bắt buộc cho M3).
- Trên ứng viên, bộ test module không còn chốt `os.name == "posix"` ở ca symlink nào và `CHI_POSIX` rỗng: mọi ca và mọi đột biến chạy
  trên Windows. Nền không tạo được symlink thì ca ĐỎ (`HONG`), không bỏ qua (T10). Một vế con duy nhất giữ chốt nền, có lý do cơ chế
  ghi tại chỗ: vế "đích mang dấu chéo ngược, tên thật có trong thư mục" của `w01` (`if os.sep == "/"`, Windows không tạo được tên tệp
  mang `\`).
- Vế mới của `w01` (nhãn `dich co trong liet ke ma nen khong mo duoc (seam)`) tạo tệp tên `u.` rồi bật seam NTFS. Trên Win32 thật tên ấy bị cắt
  thành `u` ngay lúc tạo, nên kỳ vọng `symlink` vẫn đúng nhưng đi đường khác (đích `u.` không có trong liệt kê). Chưa đo trên Windows.
- Ghi lại dạng đích `os.readlink` quan sát được trên mỗi bản (đặc tả mục 14). Chỗ nhìn nhanh: ca `cong_d2b_c4_symlink`, biến thể
  `link_hop_le_co_gach` (thư mục `lkn`, link `c` → `sub/danh-gia-gate-output-3.txt/x`).

## Tệp trong thư mục

- `handoff.yaml`: handoff §7 (bảng đường vào, bảng mệnh đề → mã → ca → đột biến, A/B, numstat, điểm lệch chữ đặc tả, bước 7 và sổ cái,
  phần chưa đo).
- `cong_cu/`: driver đo của executor (ngoài kho, không phải mã thi công): `chay_tap.py`, `ca_module.py`, `bien_the_d2b.py`,
  `ma_tran_d2b.py`, `bang_noi_dot_bien.py`, `so_quet.py`, `gate.sh`, `manh.sh`, `manh_du.sh`. Hai tệp `.sh` mang đường dẫn tuyệt đối
  của container executor: để đọc cách đo, không để chạy lại nguyên văn.
- `nen/`: đo trên base `f40e2f4` trước khi sửa mã (suite module và tập `cong_d2b_*` trên hai interpreter; ca mới của ứng viên chạy trên
  mã base để chứng minh "đỏ đúng màu chưa làm").
- `gate/`: log gate mục 6 trên đúng `4ff8491`: `b1`–`b7` theo số bước; `manh/` (bước 4: `manh.tong` + log từng mảnh); `ab-r1187/` (A/B của
  đột biến đỏ sẵn); `cong_d2b/` (tập `cong_d2b_*`); `ma_tran_h2.log`, `ma_tran_c4*.log` (đột biến × biến thể); `bang_noi_dot_bien.tsv` (R2);
  `rig.log` (ba clone dựng trong một lệnh). Bước 4 ghi `failed` vì một đột biến đỏ sẵn trên base (delta 0); xem `tests` trong `handoff.yaml`. `gate/quet/`: `kq.jsonl` của bộ quét ghim ở hai vế và `b7-so-quet.log` (đối chiếu
  theo nội dung + sổ cái). `gate/luot-a0fa6fd/`: kết quả của ứng viên trước, giữ làm căn cứ cho việc đổi ứng viên.
- `SHA256SUMS`: băm mọi tệp của thư mục này (trừ chính nó).
