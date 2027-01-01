# Bằng chứng sau merge của wp2208 r1/g1 (PR #2221)

- Merge `c1a018839ce381536be8330ded708785b876ce40`, cha `c606708c21d2e6bff9c2dd82247e6ce8ca4e0e78` và `3bed8f39f72bd153d56ecb47296ca34ad80e156a`.
- `ci.yml` run 53002797245 attempt 1: 39/39 job success. Workflow definition từ run 53075448548, gate output từ run 53009427285. Bốn mốc §10.2.2: passed.
- Thu bằng `ops/ci_provenance.py` của master `5e15b3d`, 2027-01-01, trong container cloud.
- Đã thay địa chỉ email bằng `<email>` ở: {'run.json': 3}; sha256 bản gốc của `run.json`: `09bb0e294ffc7c6130aac59b121d0eb35b4711449095071ec4f6fb236b813c4f`.
- `launcher-windows.yml` run 53002797297 đỏ ở job Ubuntu, bước tự đột biến: 1111/1112, đột biến `r1252_bo_xu_ly_ngat_truoc` không bị bắt. Cùng kết quả ở run 52929364225 trên `29fca337`, trước PR này; theo dõi ở #2230.
- Nguồn có thẩm quyền là bản ghi M8 trên Issue #2208.
