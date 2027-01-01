---
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
schema_version: 1
packet_id: gate-ops-actionlint
packet_issue: 2273
revision: 1
status: proposed
base_sha: 9fa3d8521efab83263d13ea6df6efa799e5373a3
ban_ma_sha256: a87e129d14a584da42b2caf97587004e09d2f02f1c05dc0e6ec98156d262110a
spec_hash: null
review_class: sensitive
risk: sensitive
environment: local
depends_on: [2228]
hinh_dang_ke_thua: khong_ap_dung
---

# gate-ops-actionlint r1 — Job `gate-ops` tự cài `actionlint`

## nguon_cap_viec

Phiên hỏi chủ kho ngày 02-01-2027 (giờ Việt Nam): "Bạn có đồng ý cho tôi mở gói sửa lỗi này, tự đóng băng đặc tả khi Codex approve, và cấp lease 24 giờ cho Claude trên hai tệp `.github/workflows/ci.yml` và `ops/ci_duong_nhanh_test.py` không?" Chủ kho trả lời: "Đồng ý". Merge hỏi riêng theo SHA.

## 1. Hiện trạng (đo 02-01-2027, giờ Việt Nam)

- PR #2271, run 53181659682, job `gate-ops (ubuntu-latest)`, check bắt buộc: đỏ ở bước `don-ref selftest (chốt xoá ref)` với `KHÔNG ĐO ĐƯỢC: thiếu actionlint` và `don_ref: 179/180`. PR ấy chỉ sửa `.claude/dev/agy_route.py` và bộ thử của nó.
- Trong job này, chỉ `ops/chay_lease_publish_test.sh` (bước `lease-publish selftest`) cài `actionlint`: nó gọi `ops/cai_actionlint.sh`, script ấy ghi thư mục cài vào `GITHUB_PATH`. Bước `don-ref selftest` ngay sau dùng nhờ bản đó.
- PR #2241 (gói #2228) cho bước `lease-publish selftest` nghỉ khi PR không chạm nhóm `lease`. Bước `don-ref selftest` không được nghỉ, nên đỏ ở mọi PR có mã mà nhóm ấy nghỉ. Lượt `push` luôn chạy đủ nên `master` vẫn xanh.
- Cũng ở run ấy, mọi job khác không có job nào đỏ; job `gate` có sáu bước khác được nghỉ hay bỏ qua mà các bước sau vẫn đạt.

## 2. muc_tieu

Bản vá viết sẵn ở `ban-ma-r1.patch` cạnh tệp này; người thi công áp bằng `git apply`.

- **M1** (`.github/workflows/ci.yml`). Job `gate-ops` có bước `cài actionlint cho G5 (cài xong đo lại)`, chạy `bash ops/cai_cong_cu.sh actionlint`, đứng sau hai bước cài shellcheck và rg, cùng điều kiện với chúng (chỉ bỏ ở đường nhanh), không đọc `nghi`. Bản ghim lấy từ `ops/cong_cu.yaml`, nên không thêm dòng `AL_VER:` (ca `t152` của `.claude/dev/launcher_test.py` đếm số dòng ấy). Hai chú thích cũ nói `don-ref` nhờ bước lease-publish được sửa cho đúng; bước liệt kê của đường nhanh thêm một dòng cho bước mới.
- **M2** (`ops/ci_duong_nhanh_test.py`). Bốn bảng khoá workflow nhận bước mới. Ca `y17` thêm một phép kiểm: bước có thẻ `nghi` mà gọi thẳng một tệp `.sh` có nhắc `cai_actionlint.sh` thì trong cùng job, trước bước ấy, phải có một bước mà thân `run` đúng từng chữ là `bash ops/cai_cong_cu.sh actionlint` và `if` không đọc `nghi`. Hai đột biến mới giết đúng ca ấy: thay `actionlint` bằng `rg`, và thêm `echo` trước lệnh.

## 3. write_set

- `.github/workflows/ci.yml` (+10, −3)
- `ops/ci_duong_nhanh_test.py` (+10, −2)

2 tệp, 20 dòng thêm, trong trần thường. Lúc đo chưa lease nào giữ hai tệp; lúc cấp lease đo lại.

## 4. ngoai_pham_vi

- Cho bước `lease-publish selftest` chạy trở lại ở mọi PR: cũng hết lỗi nhưng mất phần tiết kiệm của #2228.
- Một phép kiểm tổng quát cho mọi loại phụ thuộc ngầm giữa các bước (`GITHUB_ENV`, tệp tạm, gói cài thêm). Đã tìm bằng chuỗi `GITHUB_PATH`, `GITHUB_ENV`: trong các script của kho mà bước được nghỉ gọi, chỉ bộ cài `actionlint` ghi biến của runner. Phép kiểm ở M2 chỉ nhắm đúng trường hợp ấy.
- Sửa `ops/don_ref_chot_test.sh`, `ops/chay_lease_publish_test.sh`, `ops/ci_duong_nhanh.py`.
- Bỏ lần cài trùng khi bước `lease-publish selftest` chạy: script ấy vẫn tự cài, thêm vài giây.

## 5. nghiem_thu

| # | Tiêu chí | Đỏ khi | Lúc chạy |
|---|---|---|---|
| A1 | Chạy đúng các lệnh `run` của job `gate-ops` lấy từ `ci.yml` cho ca nhóm `lease` nghỉ, `PATH` không có sẵn `actionlint`, `GITHUB_PATH` áp như runner: bước cài rc 0, `don_ref: 180/180` | mã nền: `don_ref: 179/180`, rc 1 | trước review |
| A2 | Mọi ca của `ops/ci_duong_nhanh_test.py` đạt | một ca đỏ | trước review |
| A3 | Trọn bảng `DOT_BIEN` của bộ ấy bị giết đúng ca đích, kể cả hai đột biến mới | đột biến sống hay chết sai ca | trước review |
| A4 | `actionlint .github/workflows/ci.yml` rc 0; sổ `ci_dang_ky_test` không báo bộ nào lạc; ruff nhóm F sạch | có dòng lỗi | trước review |
| A5 | Blob sau khi áp đúng `fab1e7759034bce5f0f3353342daf4a75d6c1f7a` (`ci.yml`) và `71089578fc88649a01abbdb05025ce7b89121f33` (`ci_duong_nhanh_test.py`), nếu hai tệp trên `master` chưa đổi so với `base_sha` | lệch một byte | sau khi áp |
| A6 | CI của PR xanh trên đúng head, gồm năm check bắt buộc | một job đỏ | trước merge |

PR của gói này sửa `ci.yml` nên mọi nhóm đều chạy, CI của nó không tự phơi lại lỗi; A1 là phép đo thay thế. Ca thật đầu tiên sau merge là phép đo A8 của #2228, ghi ở gói đó.

Chủ kho đã miễn cho mọi packet của kế hoạch CI: CI Windows, đo trên máy Windows, full mutant audit, chờ CI hậu merge. Trước merge vẫn ghi các dòng miễn theo đúng SHA trên PR.

## luat_dung

Trần và lớp lặp theo `ADR-0069`. `master` đổi một tệp của write set trước khi áp mà `git apply` không áp được thì ra revision mới. Thiếu quyền merge là E2: dừng, hỏi chủ kho kèm head.

## pham_vi_e

Không chạm E4, E5: thêm một bước cài công cụ vào một job CI và một phép kiểm vào bộ thử; không nới điều kiện của gate nào, không đổi người có quyền, cổng cấp lease hay cổng merge. Không đảo quyết định nào của chủ kho.

## Lịch sử review đặc tả

- dac_ta/1, `changes_requested`: N01 (P2, lớp `kiem-lenh-cai-actionlint`) — phép kiểm ở M2 chỉ tìm chuỗi con nên nhận cả `echo …`. Đã đổi sang so nguyên văn `run`, thêm một đột biến. Verdict: https://github.com/ducthangho/tra-luat/issues/2273#issuecomment-8289034871

## Hoàn tác

`git revert` một commit.

## chua_do_duoc

- Runner Windows: lượt gọi tay có Windows cũng chạy bước mới. Chưa đo.
- Ca thật trên GitHub Actions với nhóm `lease` nghỉ: chỉ có sau merge.
