# Hậu kiểm PR #1835 · #1821 R3 §2 (`E5-A`)

Merge commit `da746b724e6c1abae0c375205e6b5e41b4f2289c`, tree `a05a7577b772fafd525b004fe001ad2630468051`. Hai cha theo thứ tự là `30866b0807c382ffc6df4141e51f3938b1680bb0` và `5cc5c08ec19d372659c04f7da7c0530944421f33`.

- Run `51112569130`, `push` `master`, attempt `1`. REST và log job từ GitHub xác nhận 39/39 job chạy đúng merge commit `da746b724e6c1abae0c375205e6b5e41b4f2289c` (`suite 138095362746`).
- Workflow definition đo qua `ops/ci_provenance.py do-wd` (`wd-ci.json`, `wd-pr.json`, `wd-prlease.json`), đối chiếu blob Git với SHA-256.
- Thu provenance bằng `ops/ci_provenance.py thu` và đánh giá dấu hiệu dương từng bước bằng `ops/danh_gia_gate.py sinh` (`danh-gia-gate-output-51112569130.txt`), hậu kiểm bằng `ops/gate_output_doi_chieu.py kiem-tep`.
- Trên PR #1835, `ci.yml` run `51098913423` (39/39 success) và `lease-pr.yml` run `51098913228` (success); chủ kho miễn `K3` tại `#1835#issuecomment-7957235853` và duyệt exact-head tại `#1835#pullrequestreview-6464216557`.
