#!/bin/bash
# Chuoi do g3 #1570: buoc 5.1-5.3/5.5 hai ve -> luat 9 head -> luat 9 base -> thoi gian 3 cap -> selftest hai ve.
set -u
G=/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/review1570/g3
export PYTHONDONTWRITEBYTECODE=1
moc() { echo "$(date -u +%FT%TZ) $*" >> $G/tien-do.txt; }
for v in nen sau; do
  cd $G/$v
  python3 -B ops/land_evidence_nguon_test.py > $G/log/5.1-$v.log 2>&1; moc "5.1 $v rc=$?"
  python3 -B ops/gate_output_doi_chieu_test.py > $G/log/5.2-$v.log 2>&1; moc "5.2 $v rc=$?"
  python3 -B ops/land_evidence_nguon.py --root . > $G/log/5.3-$v.log 2>&1; moc "5.3 $v rc=$?"
  python3 -m ruff check --select F --no-cache ops/land_evidence_nguon_test.py > $G/log/5.5-$v.log 2>&1; moc "5.5 $v rc=$?"
done
for v in sau nen; do
  for k in 0 1 2 3 4; do
    cd $G/$v
    PYTHONPATH="$G/$v/ops" python3 ops/reviews/wp1236-r10-soan/quet_dot_bien.py chay $G/khuc-$v/m$k.jsonl ops/land_evidence_nguon_test.py \
      --ra $G/khuc-$v/kq$k.jsonl --song-song 4 --goc ops/land_evidence_nguon.py > $G/khuc-$v/log$k.txt 2>&1
    moc "luat9 $v khuc $k rc=$?"
  done
done
cd $G && python3 -B do_ba_cap.py $G $G/thoi-gian.jsonl > $G/thoi-gian.log 2>&1; moc "thoi gian rc=$?"
for v in nen sau; do cd $G/$v && timeout 3000 python3 scripts/tl.py --selftest > $G/log/selftest-$v.log 2>&1; moc "selftest $v rc=$?"; done
moc "XONG CHUOI"
