#!/bin/bash
# chay2.sh <ban> <nhan> <tep test> [doi so ca dich...] — chạy trong thư mục chứa clone <ban>, ghi kq/<ban>.<nhan>.{log,rc,tmp}
# Đặc tả r4 mục 6: tiền kiểm thư mục tạm, capsh bỏ ba capability DAC, stdin /dev/null, rc và thời lượng.
b=$1; n=$2; t=$3; shift 3; out=$PWD/kq/$b.$n
mkdir -p kq; cd "$b" || exit 2
python3 -c 'import os,tempfile,pathlib;d=pathlib.Path(tempfile.gettempdir()).resolve();x=[str(q/".git") for q in (d,*d.parents) if os.path.lexists(q/".git")];print(d,x);raise SystemExit(1 if x else 0)' > "$out.tmp" 2>&1 || { printf '%s\t%s\tKHONG_DO_DUOC\t0\n' "$b" "$n" > "$out.rc"; exit 3; }
s=$(date +%s.%N)
capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- -c "PYTHONDONTWRITEBYTECODE=1 timeout 1500 python3 '$t' $* < /dev/null" > "$out.log" 2>&1
rc=$?
e=$(date +%s.%N)
printf '%s\t%s\t%s\t%.1f\n' "$b" "$n" "$rc" "$(echo "$e - $s" | bc)" > "$out.rc"
