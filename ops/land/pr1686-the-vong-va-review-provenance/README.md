# Dữ kiện land của THE-VONG-VA-REVIEW r4 (PR #1686, merge `cabcfff`)

Làn lưu trữ ADR-0060 (M8): bản ghi thụ động. Nguồn có thẩm quyền là biên bản M8 trên Issue #1675.

- `ops/ci_provenance.py thu --run 49005222658 --attempt 1 --wd-run 49011116498 --dg-run 49010874200` (ci.yml, push
  master, head `cabcfff`), collector tại master `cabcfff`, đo 2026-12-12. `provenance.yaml` sha256 `af1e16dd…e06f9`;
  `danh-gia-gate-output-49005222658.txt` sha256 `fefbce67…869c1` (`MOC_GATE_OUTPUT: passed`, 39/39).
- `gate_output_doi_chieu.py kiem-tep` trên thư mục này trả `not_measured` lý do `v4_phu_thuoc_la` (nợ
  `WP1627-BO-SINH-V4-PHU`). Biên bản M8 vì thế ghi mốc Gate output `not_measured`.
