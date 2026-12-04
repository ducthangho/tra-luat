# wp1613 — gate-packet-loop ĐỎ trên windows-latest (đặc tả, chờ lease)

## Bằng chứng
- Run 47140816752, job 144375772965 (mảnh 0): `ĐỎ wp1174_admission_valid` và `ĐỎ wp1174_admission_wrong_scope`,
  cả hai báo `WP1174 UNKNOWN: journal Packet path`; dòng tổng `nền: 10/12 đạt`. Diff của PR #1611 không chạm `packet_loop*`.
- Chốt bị kích: `.claude/dev/packet_loop.py:4641`
  `e["state_path"] == str(Path(e["journal_root"]) / f"wp{packet}.json")`.

## Nguyên nhân (lỗi FIXTURE, không lỗi runtime)
`.claude/dev/packet_loop_test.py` ~11432/11443: `root = str(c.tmp.resolve())` → `journal_root=root`, nhưng
`state_path=str(c.tmp / "wp1174.json")` (chưa resolve). Trên runner Windows, TEMP là tên 8.3
(`C:\Users\RUNNER~1\...`); `resolve()` nở ra tên dài ⇒ hai chuỗi lệch ⇒ chốt đúng khi từ chối.
Linux và máy dev không có tên 8.3 nên không tái hiện. Suy luận từ mã + log, CHƯA tái hiện trên Windows có 8.3.

## Write set
- `.claude/dev/packet_loop_test.py` (chỉ fixture `wp1174_admission*`, và các fixture cùng mẫu nếu A/B lộ thêm).
- KHÔNG sửa `packet_loop.py` (chốt đúng).

## Vá
Dựng mọi đường dẫn enrollment từ CÙNG một gốc đã resolve: `base = c.tmp.resolve()`, `state_path=str(base/"wp1174.json")`, v.v.

## Phản chứng bắt buộc
- Ca mới `r1613_*`: Windows dùng tên 8.3 THẬT (`GetShortPathNameW`); volume không cấp 8.3 thì đo bằng junction và IN RA "8.3 KHÔNG ĐO ĐƯỢC"
  (runner `windows-latest` có 8.3 nên A/B đo 8.3 thật); nền khác: symlink. Chạy cả `valid` lẫn `wrong_scope`. Trước vá ĐỎ đúng
  thông báo `journal Packet path`, sau vá XANH. (Sửa sau review Codex r1, P2.)
  qua symlink để `resolve()` đổi chuỗi). Trước vá ĐỎ đúng thông báo `journal Packet path`, sau vá XANH.
- Đột biến: trả `state_path` về `c.tmp/...` ⇒ ca mới ĐỎ.

## Nghiệm thu
A/B Windows (ADR-0060 M3): `workflow_dispatch runner_set=windows-only` trên head vá, mọi mảnh `gate-packet-loop*` xanh,
dòng `nền: N/N` hai số bằng nhau; nền đối chứng là run 47140816752. Review offline Codex approve trước khi đẩy; PR draft.

## Mở rộng r2 (chủ kho duyệt 04-12-2026: "Mở rộng, nâng trần" — +1 lời gọi Codex, trần 3)
A/B 47227990292 (head `80c98cd`): lỗi 8.3 hết; còn 5 mảnh ĐỎ do nguyên nhân THỨ HAI, có sẵn ở run gốc 47140816752:
`wp1315_pending_unflagged_readers` · `_exhausted_budget` · `_predecessor_closure` · `_postimage_exact` · `wp1315_adopted_pending_rejections`
gọi đường native WP1174 mà `packet_loop.py` chặn ngoài Linux (`unsupported native operating system`).
Đo tại chỗ (Windows 11, chạy mọi ca wp1315_/wp1350_) ra đủ **13** ca đỏ cùng lý do — 11 ca `wp1315_*` +
`wp1350_nang_tran_attempts_scoped`/`_rejections`; `wp1350_nang_tran_attempts_legacy` ĐẠT. Khớp tập đỏ trên CI (mỗi mảnh chỉ lộ một ca).
Vá: thêm 13 ca vào `_WP1303_LINUX_CASES` (tiền lệ wp1422). Không đổi `packet_loop.py`. Write set không đổi.
Nghiệm thu: A/B Windows mới, mọi mảnh `gate-packet-loop*` xanh.
