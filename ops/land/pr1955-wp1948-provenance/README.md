# Bằng chứng sau merge của wp1948 r1/g1 (PR #1955)

- Merge `3a2435b832eb44b299084d4f0906544ae62bb7ed`, cha `04fd3eeffdd54a2f2ae3b509c7d669e0771c94d0` và `5a15c15b0f346983d03da709449f742426e4469a`.
- `ci.yml` run 51977818415 attempt 1: 39/39 job success. Workflow definition từ run 51984437539, gate output từ run 51984272431. Bốn mốc §10.2.2: passed.
- `provenance.yaml` để `gate=not_measured` ở từng job; mốc Gate output lấy từ `danh-gia-gate-output-51977818415.txt` (39/39 job có dấu hiệu dương).
- `run.json` đã thay địa chỉ email của tác giả commit bằng `<email>`; sha256 bản gốc `c4b197603cf2b93c63d10530a3ac2f299d4ac7e5ea0c3ecf656384af2f742dd9`.
- Nguồn có thẩm quyền là bản ghi M8 trên Issue #1948.
