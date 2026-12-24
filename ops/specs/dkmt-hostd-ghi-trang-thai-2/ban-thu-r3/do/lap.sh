# $1 tep, $2 so luot, $3 ten
cd /tmp/claude-0/s/652141465725/scratchpad/proto1874-m/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd
for i in $(seq $2); do L=/tmp/claude-0/s/652141465725/scratchpad/log4/lap-$3-$i.log; $1 $4 > $L 2>&1; echo "$3 $(grep '^test result' $L | cut -c1-42) $(grep -A3 'panicked at' $L | tr '\n' ' ' | cut -c1-420)"; done
