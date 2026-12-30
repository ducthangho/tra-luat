# REVIEW MÃ lượt 1, wp2172 (tư vấn, không phải K4)

**Approve, 0 finding. Tôi chưa tự đo được N2 và N3.** Lệnh đo bị từ chối quyền trong phiên này. Kết luận dựa trên N1, đọc mã và phép dò `copyfile`.

## ĐỊNH DANH
| mục | giá trị |
|---|---|
| H | `05df836582744cb2e756bd89cc11ba0947ad005a` |
| cây của H | `7b87c993b8fa9f41cc76b0163c26e8db709fbb4b` |
| base (cha trực tiếp, bằng `origin/master` của bản sao) | `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` |
| băm đặc tả r2 tại `0acde9e` | `5e70d5f18bd36cc53df03cb72bd56e57fce4890599bf2fb28d722e31b2807520`, khớp prompt và lease |

HEAD, cây và trạng thái sạch của thư mục làm việc không đổi ở cuối lượt.

## ĐO
**N1: đạt.** Trên clone tạm của base:
- `git apply ban-thu.diff` rc 0.
- Sau `git add -A`, `git write-tree` ra `7b87c993…`, bằng `H^{tree}`.
- Ba tệp của write set không đổi giữa `5cba795` và base.

**N2: `not_measured`.** Lệnh dựng clone và chạy `chay2.sh` bị từ chối quyền trước khi chạy, nên không có rc. Máy có `capsh` và quyền root. Tôi không tìm cách chạy vòng.

**N3: `not_measured`**, cùng lý do.

**Log do phiên điều phối khai** (`do-truoc-review-05df836/`; tôi chỉ đọc, không coi là phép đo của mình):
- **N2:** tám lượt trên H đều rc 0. Bốn lượt trọn bộ có đúng dòng tổng, bốn lượt `--mot-ca` có log đúng 1 byte.
- **N3:** `m_s1`, `m_s4a`, `m_s4b` rc 1, `m_s3` rc 4 ở cả hai ca. Đường dẫn `PermissionError` và câu gây lỗi khớp chữ ký đặc tả.

**`not_run`:** lượt trọn bộ `gate_output_doi_chieu_test.py` (theo lịch chạy sau approve) và selftest.

**Write set và commit:**
- Diff đúng ba tệp `M`, không đổi mode; `git diff --check` rc 0.
- Commit message chỉ nêu tên công cụ (Antigravity, Claude), không có tên hay phiên bản model.

**Windows theo M3:**
- Bước 1 không khớp, vì đây không phải làn lưu trữ.
- Bước 2 khớp, vì diff chạm `.claude/dev/**`. Phân loại là **`required`**.
- M9 cũng đòi `full_mutant_audit`.
- Cả hai chỉ được miễn khi chủ kho xác nhận bằng câu mới nêu đúng H (đường E). Đây là điều kiện merge còn lại, không phải finding.

## FINDINGS
Không có finding P0, P1, P2 hay P3.

**Bốn dòng đổi:** đúng như M1, mỗi dòng chỉ thay cách chép.

**Quét lớp "chép mode của checkout"**, liệt kê mọi lời gọi `shutil.copy*` bằng AST:

| vị trí | kết quả |
|---|---|
| `idiom_py_test.py:340`, `canh_do_lien_tiep_test.py:685` và `:687`, `gate_output_doi_chieu_test.py:485` | đã dùng `copyfile` |
| `gate_output_doi_chieu_test.py:305`, `:437`, `:731`, `:2124` | nguồn là `prov.yaml` do test tự ghi, không mang mode của checkout |
| `gate_output_doi_chieu_test.py:1857` | nguồn nằm trong bản sao của `ho_so_tam`, nay mang mode theo `umask` |
| `gate_output_doi_chieu_test.py:816` | vốn đã là `copyfile`, nguồn do test ghi |

**Hành vi khác của `copyfile`:**
- **Quyền:** nguồn `0444` cho đích `0644`; `copy2` cho `0444`. Mọi tệp nguồn được chép đều là `100644`, nên không mất bit thực thi.
- **Symlink:** `copytree(symlinks=True)` tự tạo symlink, không qua `copy_function`, nên giữ nguyên. Các tệp nguồn không có symlink nào.
- **Metadata:** `mtime` không còn được giữ ở S1 và S3. Không thấy chỗ nào trong ba tệp dựa vào `mtime`.
- **Đích có sẵn:** S4b ghi đè tệp do S4a vừa tạo, nên ghi được.

**Ghi chú ngoài phạm vi:** `copytree` vẫn chép mode của *thư mục*; nguồn `0555` cho đích `0555`. Đặc tả mục 2 định nghĩa bản `ro` chỉ bằng `chmod` trên tệp, và Git không lưu mode thư mục. Vì vậy r2 không phải phủ chỗ này, và H không làm nó xấu hơn base.

## BẢNG LỚP
Lượt 1 nên không có đối chiếu lượt trước. Không lớp mới nào mở.

| class_slug kế thừa | finding ở lượt này |
|---|---|
| `mien-ci-hau-merge-thieu-neo` | không |
| `dot-bien-khong-khoa-diem-thay` | không |
| `goc-tam-lam-do-gia-launcher` | không |
| `mien-thieu-dieu-kien-ghi-ho` | không |
| `dong-ky-vong-duong` | không |
| `doi-base-bo-sot-dau-vao` | không |
| `doi-chieu-thieu-dinh-danh-luot-do` | không |
| `lich-do-khong-phan-tang` | không |
| `hop-dong-packet-thieu-mission` | không |

"Không" nghĩa là không thấy lớp ấy tái xuất ở H. Với các lớp gắn với việc chạy N2 và N3, tôi chỉ đối chiếu log được khai.

## BẢN GHI VERDICT
- Tệp: `/tmp/wp2172-mc1/ma-1-claude.json`
- `kiem-verdict`: rc 0, `HỢP LỆ: wp2172 ma-1 ket_luan=approve`
- `bang_lop` trong JSON để rỗng, vì ADR-0069 Q5 không cho ghi lớp không có finding ở lượt 1.
- Đã xoá thư mục đo tạm của tôi; không có `/tmp/.git`. Không đăng gì lên GitHub.

KET_LUAN: approve
