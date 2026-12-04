#!/usr/bin/env bash
# Gate bước 4 (đặc tả wp1553 r3 mục 6): packet_loop_test ĐỦ bằng bộ chạy mảnh của kho (`packet_loop_test_manh.py`: 16 mảnh nền + gom + 16 mảnh đột biến),
# theo mẫu `ab_du.sh` của handoff wp1236 đợt C. Mỗi việc = <vế>:<bản python>:<pha>:<chỉ số>; pha = manh | db | gom. Chạy lại thì bỏ qua việc đã có kết quả.
#   manh.sh <rig có nen/ và uv/> <thư mục ra> <số tiến trình> <việc>...
set -u
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
RIG="$1"; RA="$2"; P="$3"; shift 3
mkdir -p "$RA"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PYTHONIOENCODING=utf-8 RIG RA S
mot() {
  IFS=: read -r ve py pha i <<< "$1"
  grep -q "^$ve $py $pha $i rc=" "$RA/manh.tong" 2>/dev/null && return 0
  mkdir -p "$RA/$ve-$py/manh"
  cd "$RIG/$ve" || return 2
  h="$(git rev-parse HEAD)"; t0=$(date +%s)
  case "$pha" in
    manh) "$S/venv$( [ "$py" = p312 ] && echo 31210 || echo 313 )/bin/python" -B .claude/dev/packet_loop_test_manh.py --manh "$i/16" --ra "$RA/$ve-$py/manh/manh-$i.json" > "$RA/$ve-$py/manh-$i.log" 2>&1 ;;
    db)   "$S/venv$( [ "$py" = p312 ] && echo 31210 || echo 313 )/bin/python" -B .claude/dev/packet_loop_test_manh.py --dot-bien "$i/16" > "$RA/$ve-$py/db-$i.log" 2>&1 ;;
    gom)  "$S/venv$( [ "$py" = p312 ] && echo 31210 || echo 313 )/bin/python" -B .claude/dev/packet_loop_test_manh.py --gom "$RA/$ve-$py/manh" --n 16 > "$RA/$ve-$py/gom.log" 2>&1 ;;
  esac
  echo "$ve $py $pha $i rc=$? HEAD=$h cay_sach=$(git status --porcelain | wc -l) $(( $(date +%s) - t0 ))s $(date -u +%FT%TZ)" >> "$RA/manh.tong"
}
export -f mot
printf '%s\n' "$@" | xargs -P "$P" -I{} bash -c 'mot {}'
echo "LO_XONG $# viec $(date -u +%FT%TZ)" >> "$RA/manh.tong"
