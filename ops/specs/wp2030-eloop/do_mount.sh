#!/usr/bin/env bash
# do_mount.sh <cây> <số lượt> <nhật ký>: chạy ca t20zn <số lượt> lần, suốt lúc ấy có mount/umount liên tục trong namespace riêng. Cần Linux, root.
# In: dat=<lượt rc 0> do=<lượt rc 3> khac=<rc khác> eloop=<lượt có dòng ghi ELOOP/40> mount=<ít nhất bao nhiêu lần mount trong một lượt>.
# rc 0 khi đo được (mọi lượt đều có mount, không rc lạ), 3 khi không; đạt hay không do đặc tả định từ các số in ra.
set -u
cd "$1" || exit 3
luot=$2 nk=$3 tam=$(mktemp -d) dat=0 do=0 khac=0 eloop=0 it=
: > "$nk"
mkdir "$tam/m"; : > "$tam/dem"
unshare -m --propagation private bash -c 'while mount -t tmpfs none "$1" && umount "$1"; do printf x >> "$2"; done' _ "$tam/m" "$tam/dem" &
tai=$!
trap 'kill $tai 2>/dev/null; wait $tai 2>/dev/null' EXIT
for ((i = 0; i < luot; i++)); do
  a=$(stat -c %s "$tam/dem")
  ra=$(timeout 120 python3 -W ignore -B ops/ci_duong_nhanh_test.py --mot-ca t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do 2>&1); rc=$?
  n=$(($(stat -c %s "$tam/dem") - a))
  printf '%s\n' "luot=$i rc=$rc mount=$n $ra" >> "$nk"
  case $rc in 0) dat=$((dat + 1)) ;; 3) do=$((do + 1)) ;; *) khac=$((khac + 1)) ;; esac
  case $ra in *'OSError[ELOOP/40]'*) eloop=$((eloop + 1)) ;; esac
  if [ -z "$it" ] || [ "$n" -lt "$it" ]; then it=$n; fi
done
echo "dat=$dat do=$do khac=$khac eloop=$eloop mount=$it"
[ "$khac" = 0 ] && [ "${it:-0}" -gt 0 ] || exit 3
