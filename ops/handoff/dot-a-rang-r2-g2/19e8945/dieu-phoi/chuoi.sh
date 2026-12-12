#!/bin/bash
S=/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/do
while pgrep -f "khuc/chay.sh" >/dev/null; do sleep 30; done
bash $S/khuc/chay.sh
cd $S && python3 -B thoi-gian/do_ba_cap.py $S $S/thoi-gian/thoi-gian.jsonl >> $S/thoi-gian/thoi-gian.log 2>&1
echo "chuoi xong $(date -u +%T)" >> $S/khuc/tien-do.txt
