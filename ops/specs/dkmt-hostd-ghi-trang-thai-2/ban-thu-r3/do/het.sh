S=/tmp/claude-0/s/652141465725/scratchpad; D=$S/proto1874-m/.agents/skills/dieu-khien-may-tinh; export CARGO_TARGET_DIR=$S/tgtM
g(){ echo "== $1 $(date -u +%H:%M:%SZ)"; }
g router; cd $D/rust/dkmt-router; cargo +1.83.0 test --locked 2>&1 | grep "^test result"
cd ../dkmt-hostd; cargo +1.83.0 build --locked 2>&1 | tail -1; cd $D
g test_dkmt; for i in 1 2 3 4 5; do python3 scripts/test_dkmt.py --hostd $S/tgtM/debug/dkmt-hostd > $S/log4/moi6-$i.log 2>&1; grep -E "^FAIL|^test_dkmt" $S/log4/moi6-$i.log | tr '\n' ' '; echo; done
g tach-roi; TMPDIR=$S/dcreal bash $S/log4/lo9.sh $S/tgtM/debug/dkmt-hostd > $S/log4/lo9.log; grep -c "^DAT" $S/log4/lo9.log; tail -5 $S/log4/lo9.log
g zombie; python3 $S/log4/zombie.py
g cargo-test; timeout 200 python3 $S/giu_cong.py 18765 180 & timeout 200 python3 $S/giu_cong.py 18766 180 & sleep 1
cp $S/tgtM/debug/deps/dkmt_hostd-7ea41a7c6cfa97e1 $S/rel/test_moi; bash $S/log4/lap.sh $S/rel/test_moi 10 cuoi | sort | uniq -c
g 60x16; for i in $(seq 60); do $S/rel/test_moi supervisor --test-threads=16 2>&1 | grep "^test result\|panicked" | cut -c1-90; done | sort | uniq -c
g dua; python3 $S/log4/dua.py 12
g dot-bien; cd $S; W=4 python3 mut4.py > log4/mut6.log 2>&1; grep -v "^GIET" log4/mut6.log
g HET
