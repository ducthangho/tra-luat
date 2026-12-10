#!/bin/bash
# Tiep chuoi do g3 #1570 sau khi phien khoi dong lai: luat 9 head khuc 2-4 -> luat 9 base 0-4 -> thoi gian -> selftest.
set -u
G=/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/review1570/g3
export PYTHONDONTWRITEBYTECODE=1
moc() { echo "$(date -u +%FT%TZ) $*" >> $G/tien-do.txt; }
moc "TIEP CHUOI (chuoi2) sau khoi dong lai phien"
chay() { v=$1; k=$2; [ -s $G/khuc-$v/kq$k.jsonl ] && grep -q '^TONG' $G/khuc-$v/log$k.txt 2>/dev/null && { moc "luat9 $v khuc $k da co, bo qua"; return; }
  rm -f $G/khuc-$v/kq$k.jsonl; cd $G/$v
  PYTHONPATH="$G/$v/ops" python3 ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay $G/khuc-$v/m$k.jsonl ops/land_evidence_nguon_test.py \
    --ra $G/khuc-$v/kq$k.jsonl --song-song 4 --goc ops/land_evidence_nguon.py > $G/khuc-$v/log$k.txt 2>&1
  moc "luat9 $v khuc $k rc=$?"; }
for k in 2 3 4; do chay sau $k; done
for k in 0 1 2 3 4; do chay nen $k; done
cd $G && rm -f $G/thoi-gian.jsonl && python3 -B do_ba_cap.py $G $G/thoi-gian.jsonl > $G/thoi-gian.log 2>&1; moc "thoi gian rc=$?"
for v in nen sau; do cd $G/$v && timeout 3000 python3 scripts/tl.py --selftest > $G/log/selftest-$v.log 2>&1; moc "selftest $v rc=$?"; done
moc "XONG CHUOI"
