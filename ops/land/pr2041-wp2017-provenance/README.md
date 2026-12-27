# Bằng chứng sau merge của wp2017 r3/g1 (PR #2041)

- Merge `567f97b39007abead3470b6d8f01b8d7d1872129`, cha `69737571b1fb7417834a764fd46484404a3b5f93` (master) và `cc72d7de75ff8012328c220827b64adc5213c318` (ứng viên đã review).
- `ci.yml` run 52092580691 attempt 1: 39/39 job success. Workflow definition lấy từ run 52103535603, gate output lấy từ run 52103459523.
- `provenance.yaml` ghi `gate=not_measured` cho từng job. Mốc Gate output lấy từ `danh-gia-gate-output-52092580691.txt`.
- Trong `run.json`, địa chỉ email của tác giả commit đã thay bằng `<email>`. Bản gốc có sha256 `64754ab9ed547876da1f2e0a9d305f2ef86bd8077624a49516a7dd384628014b`.
- Nguồn có thẩm quyền là bản ghi M8 trên Issue #2017.
