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
