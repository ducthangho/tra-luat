#!/bin/bash
# chay.sh <bien: rw|ro> <tep test tuong doi>
b=$1; t=$2; ten=$(echo "$t" | tr '/.' '__'); out=$PWD/kq/$b.$ten
mkdir -p kq; cd $b
s=$(date +%s.%N)
capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- -c "PYTHONDONTWRITEBYTECODE=1 timeout 1500 python3 '$t' < /dev/null" > $out.log 2>&1
rc=$?
e=$(date +%s.%N)
printf '%s\t%s\t%s\t%.1f\n' "$b" "$t" "$rc" "$(echo "$e - $s" | bc)" > $out.rc
