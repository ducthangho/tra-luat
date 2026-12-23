# Phiếu xin nâng trần kích thước — WP1840 r2 (Pha C / Mission #1745)

- **Packet:** `wp1840` (Issue `#1840`, Workstream `C`, `review_class: sensitive`, `E5`)
- **Chính sách gốc:** `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` (trần mặc định `sensitive`: `6 tệp / 450 dòng thêm`)
- **Phê duyệt của chủ kho:** đã duyệt trong `MCR-1745-25 / Plan r25` tại [#1745#7977220468](https://github.com/ducthangho/tra-luat/issues/1745#issuecomment-7977220468), cài đặt tại Event 199 ([#1745#7977221060](https://github.com/ducthangho/tra-luat/issues/1745#issuecomment-7977221060)).

```yaml
nang_tran:
  ai_nang: ducthangho
  can_cu: "Prototype wp1840 r2 chạy xanh trên base 28594ac54b9dc0b4f418542762ba5c75f8028716 (t94 9/9, t139 102/105 giết thật / 0 tín dụng giả, t151, t258 0 vi phạm AST, t259, t275, t277, t299–t304 và benchmark --mode full oracle.ok=True) đo git diff --numstat = 440 dòng thêm trên 3 tệp (ops/lease_publish.py: +323/-21; ops/lease_publish_test.py: +74/-0; ops/acceptance/wp1160-perf/benchmark.py: +43/-5). Hệ số dự phòng 1,25 cho 440 x 1,25 = 550,0 <= 550. Giữ 1 packet Pha C trong Plan r25; chỉ áp cho wp1840."
  tran_cu:
    tep: 6
    dong_them: 450
  tran_moi:
    tep: 3
    dong_them: 550
```
