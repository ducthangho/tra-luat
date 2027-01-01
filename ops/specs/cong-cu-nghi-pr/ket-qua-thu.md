# Kết quả thử bản vá r1 (`fdb5b7ca…`)

Máy cloud Linux, Python 3.13.18, 01-01-2027, từ 20:05 giờ Việt Nam. Mọi phép đo ở bảng dưới chạy trên cây **G**: `master` 8d44ed2 ghép `7416ebc` (head của PR #2241), rồi áp bản vá r1. Chỗ nào dùng cây khác thì mục ấy tự ghi. Sau lượt review đầu, bản vá chỉ đổi một dòng chú thích trong `ci.yml`; A1, A4, phép áp thử 798 neo và sáu ca `t56`, `t111`, `y04`, `y12`, `y13`, `y17` đã chạy lại sau lần đổi ấy, các dòng khác đo trước đó.

| # | Lệnh | Cây | Kết quả |
|---|---|---|---|
| A1 | `python3 ops/cong_cu_chon_test.py` | G | `CA: 13/13 dat`, `DOT BIEN: 80/80 bi giet dung ly do`, `TONG: DAT` |
| A2 | `danh_gia` của `ops/danh_gia_gate.py` trên bốn log dựng tay | G | dòng `MẢNH NGHỈ` và `GOM NGHỈ`: `not_measured`, thiếu dấu hiệu dương; dòng chạy đủ của mảnh và của gom, có thêm dòng `G5 CHON: chạy đủ`: `passed` |
| A3 | `python3 ops/ci_duong_nhanh_test.py` với `CI_DUONG_NHANH_CHE_DO=duong_nhanh` (chỉ ca, không đột biến) | G | `TONG: DAT`, rc 0 |
| A3 | `chay_tap_dot_bien` trên 111 đột biến nhắm `ci.yml` | G | 111 trên 111 bị giết, không lỗi |
| A3 | áp thử từng đột biến trong bảng lên tệp của cây, không chạy | G | 798 trên 798 neo còn áp được |
| A4 | `kiem`, `loi_phu_thuoc`, `loi_ruff_ci`, `loi_g5_workflow` của sổ | G | đều rỗng; đăng ký 46 trên 46 |
| A4 | `actionlint .github/workflows/ci.yml` | G | rc 0 |
| A5 | `CONG_CU_TEST_BAN_KINH=manh python3 ops/cong_cu_test.py` | G | `cong_cu_test: 61/61 đạt`, rc 0 |
| A6 | Tám mảnh và gom qua dòng lệnh thật, PR giả sửa `.claude/dev/launcher.py` và `CLAUDE.md` | G | tám mảnh rc 0; gom `GOM NGHỈ 8/8` rc 0; thiếu phiếu 5, job mảnh `failure`, thư mục phiếu là liên kết: mỗi lượt rc 1; không có thư mục mảnh ở `day_du` thì rc 1; `duong_nhanh` in `GOM: KHÔNG ĐO` rc 0 như cũ. Số run khác, và chuỗi sự kiện sai dạng ở mảnh và gom: ca trong `cong_cu_chon_test.py` |
| A6 | Gọi `quyet_dinh` trên commit chỉ chạm một tệp: `ops/yaml.py`, `ops/lease_publish_test/__init__.py`, `.github/workflows/x.yml`, `ops/.gitattributes`, `.githooks/eol_policy.py`, `moi/x.py`, `RELEASE_MANIFEST.json`, `ops/yaml.notes.py`, `ops/json.bak/README.md`, `ops/la.py`, `ops/canary/__init__.py` | G | cả mười một chạy đủ |
| A6 | Như trên với `ops/specs/la.py`, `docs/a.md` | G | cả hai nghỉ |
| A6 | `quyet_dinh` với chuỗi `<SHA> master Master`, `<SHA> Master master` và chuỗi rỗng, trên commit chỉ sửa `docs/a.md` | G | cả ba chạy đủ |
| A7 | `phan_chung()` của sổ | G | chưa có kết quả lúc viết; tiêu chí này đo trước khi cấp lease. Bản r3 của #2259 trên cây ghép của nó: `PHẢN CHỨNG: 2381/2381 đỏ đúng` |

## Ví dụ cho từng loại thay đổi của §10.1 (mục 7 điểm 1)

Gọi `quyet_dinh` trên cây G, mỗi lượt một commit chỉ chạm một tệp. 24 trên 24 đúng như bảng. Đây là ví dụ đã đo, không phải danh sách đủ; luật là M2 và M3 của đặc tả. Tệp `ops/leases/x.yaml` đi một mình thì bộ phân loại trước đó đã cho đường nhanh, không tới tệp bọc.

| Loại | Nghỉ | Chạy đủ |
|---|---|---|
| đường dẫn mới trong `ops/` |  | `ops/la.py` |
| bộ chọn, catalog, runner | `ops/ci_duong_nhanh.py`, `.claude/dev/ci_dang_ky_test.py` | `ops/cong_cu_chon.py`, `ops/cong_cu_test.py` |
| trạng thái dùng chung | `.claude/settings.json`, `.claude/hooks/session-start.sh`, `ops/leases/x.yaml` | `ops/cong_cu.yaml`, `ops/cai_cong_cu.sh` |
| workflow |  | `.github/workflows/ci.yml` |
| security | `.claude/hooks/pretooluse_guard.py`, `scripts/pkg_secret_scan.py` | `.githooks/pre-push` |
| release, manifest, package | `scripts/tl_core/release.py`, `scripts/deploy-package.sh`, `VERSION` | `RELEASE_MANIFEST.json`, `requirements.txt` |
| EOL |  | `.gitattributes`, `docs/.gitattributes` |
| chính sách gate | `.claude/dev/packet_loop.py`, `ops/danh_gia_gate.py`, `docs/PROTOCOL_DA_PHIEN.md` |  |

## Dò tệp mà bộ thử đọc

Cây: `master` 70d6748, không phải cây G. Móc `sys.addaudithook` vào mọi tiến trình Python con, ghi đường dẫn nằm trong kho thật cùng tên ca đang chạy. Chạy trọn ca nền và trọn 62 đột biến của mảnh 3 (62 trên 62 bị giết). Ngoài 9 tệp của bảng, nội dung tệp khác chỉ được đọc trong `t16` và `t18`. Móc không thấy tệp do `bash` hay `git` tự mở. Chưa dò lại trên cây G.

## Thử trên lịch sử

138 merge vào `master` từ 20-12-2026 giờ Việt Nam tới 70d6748. Từng merge được lấy ra thật rồi gọi `quyet_dinh` của bản vá r1, chuỗi sự kiện lấy cha thứ nhất làm SHA gốc. Đường nhanh tính bằng `phan_loai_tu_diff`. Kết quả: 9 đường nhanh, 31 phải chạy đủ, 98 được nghỉ. Cả 31 lý do đều là `PR chạm …` hoặc `PR thêm hay bớt …`, không có lỗi đo nào. Đếm riêng bằng danh sách được phép: 8 trong 31 chạy đủ chỉ vì thêm hay bớt một mục nạp được ngay trong `ops/`; đưa `.claude/dev/launcher.py` vào vùng thì còn 85 được nghỉ.

## Thời lượng CI

Mọi số ở mục 1 và mục 6 về phút máy, trung vị và job xong cuối lấy từ các run trên GitHub của `master` và PR trong khoảng 30-12-2026 tới 01-01-2027, không từ cây G.
