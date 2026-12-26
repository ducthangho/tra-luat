Reviewed commit: 89b17f6ca9f89a79fb2a4632f70477b622fe9272

**Kết quả review độc lập lượt 1 — wp1906-pha2 r1 g1**

Có 2 finding P2 còn mở. Đã ghi [ket-qua.json](../runs/4e38ff2a/ket-qua.json) đúng định dạng `verdict_lop.v1`, UTF-8 không BOM, đủ 12 khóa. `kiem-verdict` trả rc 0. Checkout vẫn sạch.

## 1. A1 — ĐẠT

- SHA-256 đặc tả `338f57e23303518c76bd879d137ff79cd7e2a6348a37b84a9caef31f402c4d5d`.
- SHA-256 bản vá `7dba460cf3260759e0a462e5f29f6c43505b30c7b91eedf6db101aaf4bc6fd54`.
- H có duy nhất cha B `93ada135f6b702c21e6f30efd1395b044def4b2a`.
- `git diff --numstat` đúng ba tệp, lần lượt 21/0, 30/0, 48/1.
- Áp bản vá lên byte gốc của B trong thư mục nháp với `core.autocrlf=false`, cả ba kết quả giống từng byte với H.
- `git diff --check` rc 0.

## 2. A2 — KHÔNG ĐẠT

Đã đối chiếu các phần thêm với `launcher.py` và bốn nhóm ca `r1906_vong_doi`, `r1906_tu_choi`, `r1906_go_moi_duong`, `r1906_phuc_hoi`.

Các cờ, bốn khóa `tam_trust_*`, đường dẫn sổ, ba trạng thái terminal bổ sung và cơ chế ưu tiên mã 18 phù hợp. Có hai phản chứng dưới đây.

### M-01 — `trust-theo-duong-dan` — P2

**Tệp:** `docs/GOI_AGENT_DA_NEN.md:638–639`.

Câu “clone mới luôn như vậy” khẳng định clone mới luôn thiếu trust.

**Phản chứng tự đo:** Trong profile giả, đặt trust cho một đường dẫn chưa tồn tại, sau đó tạo clone sạch mới tại chính đường dẫn ấy. Chạy mẫu PowerShell bỏ `--tam-trust-claude` được rc 0, `trang_thai=xong`, cấu hình giữ nguyên.

`launcher.py:1852–1864` xét đường dẫn workspace đã resolve. Việc tạo clone mới không xóa trust có sẵn theo đường dẫn. `r1906_vong_doi` cũng kiểm tra nhánh giữ trust người dùng.

Người đọc có thể tưởng clone mới mặc nhiên chưa được trust và trust sẽ luôn được gỡ sau lượt.

**Chữa theo lớp:** Mô tả điều kiện theo trạng thái trust thực tế của đường dẫn. Nêu trường hợp tái sử dụng đường dẫn đã được trust. Đã quét cả ba tệp, hai adapter dùng điều kiện “clone chưa được trust” phù hợp.

### M-02 — `dien-giai-ma-thoat` — P2

**Tệp:** `docs/GOI_AGENT_DA_NEN.md:840`.

Bảng diễn giải mã 13 là “công cụ có mặt nhưng chưa xác thực”.

**Phản chứng tự đo:** Gọi trực tiếp `_ma_doctor([], [], True, ['cham'])` tại H trả 13 dù danh sách chưa xác thực rỗng. Đổi `True` thành `False` trả 0.

`launcher.py:6872–6874,7094–7101,7123–7129` phân biệt chưa xác thực với chưa chứng minh được khả dụng. `launcher_test.py:5258–5269` còn kiểm tra trường hợp hết ngân sách trước phép đo xác thực, `xac_thuc_ok=None`, rc 13.

Cách diễn giải hiện tại có thể khiến người đọc xử lý nhầm bằng đăng nhập lại khi phép đo chưa hoàn thành.

**Chữa theo lớp:** Bổ sung nghĩa chưa chứng minh được khả dụng khi dùng `doctor --doi-kha-dung`, phân biệt lỗi chuẩn bị credential và hướng người đọc xem bằng chứng từng probe. Đã quét các nhánh trả mã 13–18 và phần diễn giải tương ứng của ba tệp.

## 3. A3 — ĐẠT trên Windows

Dùng clone sạch, `claude.exe` giả, đặt cả `HOME` và `USERPROFILE` trong thư mục nháp, gỡ hai biến cấu hình được chỉ định.

| Mẫu | run | Dọn | Trạng thái | Thêm/gỡ trust |
|---|---:|---:|---|---|
| PowerShell `.agents` | 0 | 0 | `xong` | true/true |
| Git Bash `.claude` | 0 | 0 | `xong` | true/true |
| Git Bash tài liệu | 0 | 0 | `xong` | true/true |

Cả ba mẫu truyền đúng đường dẫn `prompt.snapshot` cho con và phục hồi dữ liệu cấu hình giả. Đã thêm `-B` theo yêu cầu phiên. Git Bash chạy đạt sau khi loại alias `python3` của WindowsApps không có quyền thực thi khỏi PATH thử nghiệm.

## 4. A4 — ĐẠT

`doctrine-scan --root .` rc 0, quét 20 tệp, 0 chỗ chép doctrine. Các liên kết tương đối mới có đích tại H. Năm tên mục được trỏ đều khớp đúng một tiền tố tiêu đề.

## 5. Protocol, ADR và workflow

Hai adapter thống nhất luật phóng agent, điều kiện trust và ngoại lệ. Lệnh dispatch dùng đúng `runner_set=windows-and-ubuntu`. Đã đối chiếu sự kiện `labeled`, điều kiện nhãn và ma trận CI.

Con trỏ dọn hậu merge phù hợp ADR-0070 D1/D10, gồm rút hạn lease giữa hai đợt. Không phát hiện mâu thuẫn bổ sung.

## 6. Windows và M9

- M3 bước 1 không khớp vì đây không phải làn lưu trữ.
- Bước 2 không khớp vì không chạm đường dẫn, dòng mã thuộc diện bắt buộc hay khai `required`.
- **Bước 3 khớp đầu tiên** vì cả ba tệp đều là Markdown. Windows `not_required`.
- M9 `full_mutant_audit` không bắt buộc. Nghĩa vụ CI vẫn giữ nguyên.

## 7. Săn thêm ngoài tiêu chí

| Giả thuyết | Nơi kiểm tra | Kết luận |
|---|---|---|
| Clone mới tại đường dẫn cũ mất trust | `_doc_trust_claude`, phép chạy clone mới | LỖI M-01 |
| Hết ngân sách probe bị hiểu thành chưa xác thực | `_ma_doctor`, test dòng 5267 | LỖI M-02 |
| Mã 18 đè mã 16 | `r1906_go_moi_duong`, dòng 3848 | KHÔNG PHẢI LỖI |
| `--bo-qua-probe` vượt trust | `lenh_run`, `r1906_tu_choi` | KHÔNG PHẢI LỖI |
| PID tái sử dụng khiến dọn sai sổ | `r1906_phuc_hoi` | KHÔNG PHẢI LỖI |
| Trust có sẵn bị gỡ ngoài ý muốn | `_TrustTam.cap/go`, `r1906_vong_doi` | KHÔNG PHẢI LỖI |

## Bảng lớp

| class_slug | Finding | Mức cao nhất còn mở | Trạng thái |
|---|---|---|---|
| `trust-theo-duong-dan` | M-01 | P2 | Mở |
| `dien-giai-ma-thoat` | M-02 | P2 | Mở |

**Chưa đo được:** Bash trên Linux native, Claude Code thật, CI và selftest đầy đủ của A5. Không suy ra lỗi từ các mục này. Không đọc hoặc sửa cấu hình Claude thật.

KET_LUAN: changes_requested
