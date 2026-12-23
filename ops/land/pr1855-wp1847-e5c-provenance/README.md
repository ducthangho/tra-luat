# Hậu kiểm PR #1855 · #1847 R3 (`E5-C` · Packet `L`)

Merge commit `c0ee6eedbd9d1849a33d0104b75267175e5bb89b`, tree `6a4d5670ca5d9acd43d401f718741cbce491a70b` (`HEAD:ops/mission_start: 6ab853a4e30993af608480b8f7809ae4613b2dc8`). Hai cha theo thứ tự là `8e97a57a78147a46397a629ab02dd42d093f7c80` và `be9d5b41fb12567b4529ef03a123f84e81c8b76b` (continuation base `79714f4311b04cc885468dead4b4c70dec325dde`, baseline `B0` `30866b0807c382ffc6df4141e51f3938b1680bb0`).

- Run `51412390742`, `push` `master`, attempt `1`. REST và log job từ GitHub xác nhận `39/39` job chạy đúng merge commit `c0ee6eedbd9d1849a33d0104b75267175e5bb89b` (`suite 138917481466`).
- Workflow definition đo qua `ops/ci_provenance.py do-wd` (`wd-ci.json` từ `51423675332`, `wd-pr.json` từ `51423681477`, `wd-prlease.json` từ `51423686934`), đối chiếu blob Git với SHA-256.
- Thu provenance bằng `ops/ci_provenance.py thu` (`--wd-run 51423675332 --dg-run 51423220515`) và hậu kiểm `danh-gia-gate-output-51412390742.txt` bằng `ops/gate_output_doi_chieu.py kiem-tep` (`rc=0`).
- Trên PR `#1855`, `ci.yml` run `51396513515` (`24/24` success) và `lease-pr.yml` run `51396513536` (`kiem-lease-pr` success); chủ kho miễn `K3,K7` tại `https://github.com/ducthangho/tra-luat/pull/1855#issuecomment-8004144105`, `packet_loop.py kiem-merge` đạt `rc=0`, và chủ kho duyệt exact-head M7 tại `https://github.com/ducthangho/tra-luat/pull/1855#pullrequestreview-6485205539`.
