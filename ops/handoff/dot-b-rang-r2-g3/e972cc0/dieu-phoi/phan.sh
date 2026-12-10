#!/bin/bash
# Chay MOT phan manifest (v k p) bang lenh chay cua bo quet ghim; ghi kq/log rieng.
G=/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/review1570/g3
v=$1; k=$2; p=$3
cd $G/$v
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$G/$v/ops" timeout 580 python3 ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay $G/khuc-$v/m$k.p$p ops/land_evidence_nguon_test.py \
  --ra $G/khuc-$v/kq$k.p$p.jsonl --song-song 4 --goc ops/land_evidence_nguon.py > $G/khuc-$v/log$k.p$p.txt 2>&1
rc=$?; echo "$(date -u +%FT%TZ) luat9 $v khuc $k phan $p rc=$rc" >> $G/tien-do.txt
grep -E '^TONG' $G/khuc-$v/log$k.p$p.txt; echo rc=$rc
