# Phiếu xin nâng trần kích thước — WP1840 r1 (Pha C / Mission #1745)

- **Packet:** `wp1840` (Issue `#1840`, Workstream `C`, `review_class: sensitive`, `E5`)
- **Chính sách gốc:** `ADR-0053` (`8ab10079...`: trần mặc định `sensitive` = `6 tệp / 450 dòng thêm`)
- **Đề nghị nâng trần:** **`3 tệp / 550 dòng thêm`** (`+100` dòng so với trần chuẩn `450`, giữ nguyên `<= 6 tệp`)
- **Đo thực từ prototype r1** (`git diff --numstat 28594ac54b9dc0b4f418542762ba5c75f8028716`):
  - `ops/lease_publish.py`: `+303 / -21`
  - `ops/lease_publish_test.py`: `+62 / -0`
  - `ops/acceptance/wp1160-perf/benchmark.py`: `+37 / -3`
  - **Tổng thêm:** **`402 dòng`** (`402 × 1.25 = 502.5 ≤ 550` — đạt hệ số dự phòng `1.25×` cho Executor).
- **Lý do không tách thêm Packet:**
  1. `_PhienQuetKho` và `_wp1160_benchmark_adapter` trong `ops/lease_publish.py` là một đơn vị kiểm chứng không thể tách rời: nối bộ đọc lạnh `KhoObject` vào `ai-dang-giu` đồng thời chứng minh ngay bằng `benchmark.py --candidate-callable` trên cùng commit.
  2. `ops/acceptance/wp1160-perf/benchmark.py` (`+37 / -3`) bắt buộc cập nhật đồng thời trong cùng commit để `_chay_baseline` tải bản `ops/lease_publish.py` tiền Pha C (`28594ac5...`, có fallback đường cũ khi clone nông); nếu tách riêng, `t300`/`t301` sẽ so Pha C với chính nó và đỏ `O3:W2_invariance_or_baseline`.
  3. Tổng `402` dòng đã dưới `450`, chỉ xin nâng `450 → 550` để bảo đảm hệ số dự phòng `1.25×` (`502.5 ≤ 550`) theo chuẩn review kích thước, tránh phải sửa đặc tả thêm vòng.
