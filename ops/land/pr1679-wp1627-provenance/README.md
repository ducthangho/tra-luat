# Dữ kiện land của wp1627 (PR #1679, merge `32fda8a`)

Làn lưu trữ ADR-0060 (M8): bản ghi thụ động. Nguồn có thẩm quyền là biên bản M8 trên Issue #1627.

- `ops/ci_provenance.py thu --run 48988380214 --attempt 1 --wd-run 48992019741 --dg-run 48991960566` (ci.yml, push
  master, head `32fda8a`), collector tại master `6ee8920`, đo 2026-12-12. `provenance.yaml` sha256 `9795eeb2…b1f6a`;
  `danh-gia-gate-output-48988380214.txt` sha256 `eaf89d82…04c0f` (`MOC_GATE_OUTPUT: passed`, 39/39).
- `gate_output_doi_chieu.py kiem-tep` trên thư mục này trả `not_measured` lý do `v4_phu_thuoc_la`: băm collector mới
  (`7a66625d…151ac`, đổi bởi chính wp1627) chưa có trong danh sách cho phép `BO_SINH_V4_PHU`. Biên bản M8 vì thế ghi mốc
  Gate output `not_measured`.
