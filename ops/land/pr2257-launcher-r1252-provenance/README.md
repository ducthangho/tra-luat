# Bằng chứng sau merge của launcher-r1252 r3/g1 (PR #2257)

- Merge `70d674892e7655cf16a3f21e1f19e4d301c8dd8e`, cha `404dc4ee2d8ebdb91f35f0262a2e9011d89b7b90` và `55313ae77ae2d7ed71ed6749ad5f6d4190105112`.
- `ci.yml` run 53123065193 attempt 1: 39/39 job success. Workflow definition từ run 53128308539, gate output từ run 53128038251. Bốn mốc §10.2.2: passed.
- Thu bằng `ops/ci_provenance.py` của master `0ebd9fb`, 2027-01-01, do phiên khác tải hộ theo lời chủ kho: https://github.com/ducthangho/tra-luat/issues/2230#issuecomment-8280851986. Băm của artifact, `provenance.yaml` và stdout đã đối chiếu khớp; `jobs/` và `jobs.json` trùng bản phiên giữ gói tự thu.
- Đã thay địa chỉ email bằng `<email>` ở `run.json` (2 chỗ); sha256 bản gốc: `43a7b6eb75ee9c6e8fbbf970c4fcb98cf2e2be0ee659e66a950fd8fd79525a01`.
- Nguồn có thẩm quyền là bản ghi M8 trên Issue #2230.
