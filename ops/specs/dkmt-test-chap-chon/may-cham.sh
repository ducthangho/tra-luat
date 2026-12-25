#!/usr/bin/env bash
# may-cham.sh <thư mục skill> <dkmt-hostd> <thư mục tạm>: các ca hostd trên một "máy chậm":
# lệnh gửi ở luồng nền đi chậm 3 giây; sau khi thả lệnh đang giữ, ca đứng 3 giây; `dkmt-hostd bridge` mở chậm 7 giây.
set -eu
skill=$(realpath "$1"); hostd=$(realpath "$2"); tam=$(realpath "$3")
t="$skill/scripts/cham_dkmt.py"; trap 'rm -f "$t"' EXIT
sed -e 's/^                box.append(fn(\*args, \*\*kw))/                time.sleep(3); box.append(fn(*args, **kw))/' \
    -e 's/held\.unlink()/held.unlink(); time.sleep(3)/' "$skill/scripts/test_dkmt.py" > "$t"
[ "$(grep -c 'time.sleep(3); box' "$t")" = 1 ]
printf '#!/bin/sh\n[ "$1" = bridge ] && sleep 7\nexec "%s" "$@"\n' "$hostd" > "$tam/hostd-cham"; chmod +x "$tam/hostd-cham"
PYTHONDONTWRITEBYTECODE=1 python3 "$t" --only hostd: --hostd "$tam/hostd-cham"
