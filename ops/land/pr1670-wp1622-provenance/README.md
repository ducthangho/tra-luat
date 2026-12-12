# Dữ kiện land của wp1622 (PR #1670, merge `a9b3c3d`)

Làn lưu trữ ADR-0060 (M8): bản ghi thụ động. Nguồn có thẩm quyền là biên bản M8 trên Issue #1622; tệp ở đây là dữ kiện
mà biên bản trỏ tới.

- Gốc thư mục: `ops/ci_provenance.py thu --run 48750821253 --attempt 1 --wd-run 48759661259 --dg-run 48759419657`
  (ci.yml, push master, head `a9b3c3d`), đo 2026-12-11. `provenance.yaml` sha256 `378dac35…877cd`;
  `danh-gia-gate-output-48750821253.txt` sha256 `87a96994…c32ed`.
- `n13/`: `thu --run 48754968325 --attempt 1 --wd-run 48988624516 --job-van-hanh canh --buoc-van-hanh "Run python3
  ops/canh_do_lien_tiep.py"` bằng collector tại master `d4da932` (sau khi wp1627 merge), đo 2026-12-12.
  `provenance.yaml` sha256 `d8c52ef6…c1e6c`; `buoc-van-hanh.payload.txt` sha256 `f7a0ea0c…c7c7f`.
