#!/usr/bin/env bash
# Phản chứng cho ba bộ kiểm của đặc tả r4 (mục 6a). Chạy: bash phan_chung_r4.sh <base 40 hex>; dòng cuối `TONG: <đạt>/<tổng>`.
# (1) `kiem_out.py --mot-dong` trên log M_S3; (2) tra rc khớp khoá chính xác của `kiem_tat_ca.sh`; (3) chép hiện vật vào clone làm lệch cây.
DO="$(cd "$(dirname "$0")" && pwd)"; BASE=$1; T=$(mktemp -d); dat=0; tong=0
chk() { tong=$((tong+1)); if [ "$2" = "$3" ]; then dat=$((dat+1)); echo "DAT  $1: [$2]"; else echo "KHONG DAT  $1: duoc=[$2] can=[$3]"; fi; }
PE="PermissionError: [Errno 13] Permission denied: '"; GT="/pr9001-thu-provenance/danh-gia-gate-output-44669622916.txt'"
md() { python3 -I "$DO/kiem_out.py" "$1" 4 4 --mot-dong "HONG:$2:$PE" "$GT" | tail -1; }
for g in a123_thu_tu_va_dinh_dang:a123 w14_dung_muc_kiem_ho_so_thu_muc:w14; do
  ca=${g%%:*}; k=${g##*:}; L="$DO/log-r4/m_gate.$k.log"; d=$(head -c -1 "$L")
  chk "$k goc" "$(md "$L" "$ca")" "KIEM: DAT"
  printf '%s\nEXTRA\n' "$d" > "$T/x"; chk "$k them EXTRA" "$(md "$T/x" "$ca")" "KIEM: KHONG DAT"
  printf 'Traceback (most recent call last):\n%s\n' "$d" > "$T/x"; chk "$k them Traceback dau" "$(md "$T/x" "$ca")" "KIEM: KHONG DAT"
  printf '%s\n\n' "$d" > "$T/x"; chk "$k them dong rong" "$(md "$T/x" "$ca")" "KIEM: KHONG DAT"
  printf '%s\r\n' "$d" > "$T/x"; chk "$k CRLF" "$(md "$T/x" "$ca")" "KIEM: KHONG DAT"
  printf '%s' "$d" > "$T/x"; chk "$k thieu LF cuoi" "$(md "$T/x" "$ca")" "KIEM: KHONG DAT"
  printf '%s\n' "${d/HONG:$ca:/HONG:${ca}x:}" > "$T/x"; chk "$k sai ID ca" "$(md "$T/x" "$ca")" "KIEM: KHONG DAT"
done
R() { awk -F'\t' -v b="$1" -v n="$2" '$1==b && $2==n {c++; r=$3} END {if (c==1) print r}' "$3"; }
chk "R goc" "$(R m_gate a123 "$DO/do-r4.tsv")" "4"
sed 's/^m_gate\ta123\t/m_gate\ta1234\t/' "$DO/do-r4.tsv" > "$T/t"; chk "R khoa them hau to" "$(R m_gate a123 "$T/t")" ""
{ cat "$DO/do-r4.tsv"; printf 'm_gate\ta123\t97\t0\n'; } > "$T/t"; chk "R trung dong" "$(R m_gate a123 "$T/t")" ""
{ printf 'm_gate\ta12\t97\t0\n'; cat "$DO/do-r4.tsv"; } > "$T/t"; chk "R khoa gan giong dung truoc" "$(R m_gate a123 "$T/t")" "4"
grep -v '^m_gate	a123	' "$DO/do-r4.tsv" > "$T/t"; chk "R thieu dong" "$(R m_gate a123 "$T/t")" ""
git clone -q "$DO/../../../.." "$T/c" 2>/dev/null && git -C "$T/c" checkout -q --detach "$BASE" || { echo "KHONG DO DUOC: clone"; exit 2; }
( cd "$T/c" && git apply "$DO/ban-thu.diff" && git add -A ) && chk "T(H) voi \$DO ngoai clone" "$(git -C "$T/c" write-tree)" "5c7fed3fdf79f803883953eca2a2643e99353974"
( cd "$T/c" && cp "$DO/ban-thu.diff" . && git add -A ) && chk "chep hien vat vao clone lam lech cay" "$(git -C "$T/c" write-tree | grep -vx 5c7fed3fdf79f803883953eca2a2643e99353974 | wc -l)" "1"
echo "TONG: $dat/$tong"
[ "$dat" -eq "$tong" ]
