#!/bin/bash
S=/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/do
cd $S/sau3
for i in 0 1 2 3 4 5 6 7; do
  if grep -q TAP_CON $S/khuc/k$i.log 2>/dev/null; then continue; fi
  PYTHONPATH=$S/sau3/ops PYTHONDONTWRITEBYTECODE=1 python3 -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay $S/khuc/m$i.jsonl ops/gate_output_doi_chieu_test.py --goc ops/gate_output_doi_chieu.py --ra $S/khuc/kq$i.jsonl --song-song 4 > $S/khuc/k$i.log 2>&1
  echo "khuc $i rc=$? $(date -u +%T)" >> $S/khuc/tien-do.txt
done
