# THE-VONG-VA-REVIEW r4 — tái sinh RELEASE_MANIFEST.json sau khi r3 merge làm đỏ CI master
packet_id: THE-VONG-VA-REVIEW
revision: 4
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

Trạng thái: `proposed`, chưa đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4).
Soạn 12-12-2026 sau khi r3 (sha256 `be471c5e…1389`, PR #1676, head `ae956247`) merge vào master thành
`6ee8920afd98c1b3474f2f1dff893236079cabfb` (gọi là M). r4 không thay r3: r3 giữ nguyên, đã merge; r4 chỉ thêm một bước
land còn thiếu. Mọi số đo dưới đây đo ngày 12-12-2026 (UTC) tại M, trừ chỗ ghi khác. Phải đo lại trên base thật của lease.

## 0. Phạm vi cam kết, đọc trước

r4 CHỈ tái sinh `RELEASE_MANIFEST.json` bằng chính công cụ của kho, để CI master trên commit merge của r4 xanh. Không
đổi tệp nào khác, không bump `VERSION`, không sửa `CHANGELOG.md`, không đổi luật hay mã.

## 1. `packet_id` · `packet_issue`

`THE-VONG-VA-REVIEW`, Issue #1675 (dùng chung với r3). Đặc tả nằm ở `ops/specs/THE-VONG-VA-REVIEW-r4.md` trên nhánh sổ
sách, lease khai `spec_ref` ghim OID và `spec_path`, nên diff của ứng viên đúng một tệp.

## 2. `nguon_cap_viec`

- Hậu kiểm r3 thất bại: `ci.yml` push master run 48989267278 trên M, job `gate (ubuntu-latest)` 150679864636, bước
  `release-verify strict (lane LAND — manifest committed)` rc 2. `failed` chỉ có `AGENTS.md`: manifest ghi 5997 byte,
  sha256 `298c160f…`; tệp tại M 6128 byte, sha256 `3ec44b82…`. `package_hash_expected` `31423e7b…`, `package_hash_current`
  `11351991…`. Lượt CI master ngay trước trên `32fda8a7` (run 48988380214) xanh 39/39.
- Nguyên nhân: `AGENTS.md` nằm trong manifest; write set của r3 không có `RELEASE_MANIFEST.json`, và bước verify
  manifest committed chỉ chạy trên push master nên CI PR không bắt được. Lỗi soạn đặc tả r3, không phải lỗi mã.
- Chủ kho chọn cách sửa ngày 12-12-2026 15:39Z, nguyên văn: "PR tái sinh manifest".
- Căn cứ vai: `ADR-0017` (tệp phái sinh `RELEASE_MANIFEST.json` thuộc phiên land tuần tự). Tiền lệ: PR #733
  (`3fad559c3`, tái sinh manifest sau ba PR worker làm đỏ master) và `4dc4fe9a3` (land #1224).

## 3. `review_class`

`sensitive`, đo bằng `_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên `["RELEASE_MANIFEST.json"]`. Hệ quả theo
protocol §8: lượt review mã phải đạt `cross_approved` (Codex, chỉ đọc, đúng SHA) hoặc `human_audited`.

## 4. `write_set`

Một tệp: `RELEASE_MANIFEST.json`. Nội dung là đầu ra nguyên vẹn của
`python scripts/tl.py release-manifest --out RELEASE_MANIFEST.json --json` chạy ở gốc kho tại base B của lease, không
sửa tay byte nào. Đo tại M trên máy Windows của chủ kho (clone `core.autocrlf=false`): lệnh rc 0, so với manifest đang
commit chỉ khác `content_hash`, `package_hash` (ra `11351991…`, khớp số CI tính), `total_bytes` (9611509) và mục
`files[]` của `AGENTS.md`; `file_count` 187 không đổi. Nếu B mới hơn M, phần khác có thể gồm thêm tệp mà master đã đổi.

## 5. `ngoai_pham_vi`

Mọi tệp khác; `VERSION`, `CHANGELOG.md`, `changelog.d/**`, header `SKILL.md`; chốt ratchet đếm gói (số tệp không đổi);
sửa bước CI để CI PR bắt được lệch manifest (đề xuất riêng, không làm ở đây).

## 6. `muc_tieu`

- M1: `RELEASE_MANIFEST.json` tại ứng viên H khớp cây của H theo `release-verify --strict`.
- M2: CI master trên commit merge của r4 xanh, gồm bước verify manifest committed.

## 7. `nghiem_thu`

B là base của lease (đầu `origin/master` lúc dựng), H là ứng viên. Lệnh chạy ở gốc kho tại H.

| # | mục tiêu | phép đo và điều kiện ĐẠT | trên nền | đột biến làm nó ĐỎ |
|---|---|---|---|---|
| R1 | M1 | `git diff --name-only B H` ra đúng một dòng `RELEASE_MANIFEST.json` | đỏ (0 dòng) | thêm một tệp thứ hai vào commit |
| R2 | M1 | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` rc 0, `ok` true, `failed` rỗng, `package_hash_match` true | đỏ tại M: rc 2, đã đo trên CI | sửa một chữ số sha256 của mục `AGENTS.md` |
| R3 | M1 | tất định: `release-manifest --out <tệp tạm ngoài kho>` tại H rồi so byte với `RELEASE_MANIFEST.json`: bằng nhau | đỏ tại M (khác `AGENTS.md`) | thêm một khoảng trắng vào manifest |
| R4 | chung | `git diff --check B H` rc 0 | xanh sẵn (bất biến) | thêm khoảng trắng cuối dòng |
| R5 | M1 | check bắt buộc của CI `success` trên đúng head của PR | chưa đo được tới sau push | không áp dụng |
| R6 | M2 | `ci.yml` push master trên commit merge của r4: run `success`, job `gate (ubuntu-latest)` bước verify manifest `success` | đỏ trên M | không áp dụng; đo sau merge, là điều kiện `landed` |

R2 và R3 đo trên máy Windows (clone `core.autocrlf=false`) trước push; R6 là phép đo Linux trên CI sau merge.

## 8. `tran_*` và kích thước

- Trần lời gọi Codex: theo dòng khai `ADR-0055` ở đầu tệp, đếm riêng cho r4. Ước lượng một lời gọi.
- Kích thước: một tệp, dưới cả hai cặp số của `ADR-0053`.
- Windows: theo `ADR-0060` M3 rơi vào bước 4 (`unknown`, tệp `*.json` không ở vùng miễn), reviewer chốt. Đề xuất
  `not_required`: tệp dữ liệu sinh tất định, không mã, không dòng nào của bước 2; R2 và R3 vẫn đo trên Windows.
- `full_mutant_audit`: không bắt buộc theo M9.

## 9. `luat_dung`

- Điều kiện merge theo `ADR-0060` (M5 một push, M6 draft và connector, M7 chủ kho duyệt neo SHA).
- Đóng băng: chủ kho duyệt băm tệp này (E2).
- r3 không `landed` cho tới khi R6 đạt. Biên bản M8 ghi cả hai revision; WP #1675 chỉ đóng sau R6 và `kiem-dong-wp` rc 0.

## 10. `pham_vi_e`

Không chạm E4, không chạm E5.

## 11. `hinh_dang_ke_thua`

r4 khắc phục hậu kiểm thất bại của r3. Lớp mới: `write-set-thieu-tep-phai-sinh` (đặc tả r3 sót tệp phái sinh mà diff
kéo theo). Lớp này ghi vào biên bản M8 để các đặc tả sau tự kiểm `git grep` tên tệp trong `RELEASE_MANIFEST.json`.

## 12. `chua_do_duoc`

- R6 chỉ đo được sau merge.
- Nếu master đổi thêm tệp nằm trong manifest giữa lúc dựng và lúc merge, H phải dựng lại trên base mới (một push thêm
  theo M5) hoặc làm r5.
