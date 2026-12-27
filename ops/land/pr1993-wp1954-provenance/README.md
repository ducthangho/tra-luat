# Bằng chứng sau merge của wp1954 r1/g1 (PR #1993)

- Merge `3bdd0ffd300c3249451ea3722e85651279fc3c19`, cha `09ddad1` (master) và `9b23c645929a84265b2ae18447b85062cf02403e` (ứng viên đã review).
- `ci.yml` run 52035467304 attempt 1: 39/39 job success. Workflow definition lấy từ run 52042100111, gate output lấy từ run 52042014537. Cả bốn mốc §10.2.2 đều passed.
- `provenance.yaml` ghi `gate=not_measured` cho từng job. Mốc Gate output lấy từ `danh-gia-gate-output-52035467304.txt`: 39/39 job có dấu hiệu dương.
- Trong `run.json`, địa chỉ email của tác giả commit đã thay bằng `<email>`. Bản gốc có sha256 `000a3d94d41f57a002bd470261e60004dd9ba405486f49344146b1f176ff983c`.
- Nguồn có thẩm quyền là bản ghi M8 trên Issue #1954.
