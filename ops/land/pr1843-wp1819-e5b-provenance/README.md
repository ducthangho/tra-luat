# Hậu kiểm PR #1843 · #1819 R3 (`E5-B` · Packet `S`)

Merge commit `827aadfa9a8228a18ca0459ad6a50497ae0ad3e8`, tree `6e0df8abc7f727e2f79d37974e48b4369d1596ed`. Hai cha theo thứ tự là `dfbb9045af399a87ebd2cf31766fa7cd2942b0be` và `bc760a6318d2f0d31f7f1f188ffe99ca7bcf202f` (continuation base `da746b724e6c1abae0c375205e6b5e41b4f2289c`, baseline `B0` `30866b0807c382ffc6df4141e51f3938b1680bb0`).

- Run `51282078462`, `push` `master`, attempt `1`. REST và log job từ GitHub xác nhận `39/39` job chạy đúng merge commit `827aadfa9a8228a18ca0459ad6a50497ae0ad3e8` (`suite 138557054617`).
- Workflow definition đo qua `ops/ci_provenance.py do-wd` (`wd-ci.json`, `wd-pr.json`, `wd-prlease.json`), đối chiếu blob Git với SHA-256.
- Thu provenance bằng `ops/ci_provenance.py thu` và đánh giá dấu hiệu dương từng bước bằng `ops/danh_gia_gate.py sinh` (`danh-gia-gate-output-51282078462.txt`), hậu kiểm bằng `ops/gate_output_doi_chieu.py kiem-tep`.
- Trên PR #1843, `ci.yml` run `51266334606` (24/24 success, làn `G5` đủ) và `lease-pr.yml` run `51266334502` (success); chủ kho miễn `K3,K7` tại `https://github.com/ducthangho/tra-luat/pull/1843#issuecomment-7982297343` và duyệt exact-head M7 tại `https://github.com/ducthangho/tra-luat/pull/1843#pullrequestreview-6475296567` (`https://github.com/ducthangho/tra-luat/pull/1843#issuecomment-7984759670`).
