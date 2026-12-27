#!/bin/bash
# Đo nền #2028: chạy agy_route_test.py trên một clone sạch, nguồn helper B1 mang mode 0444,
# dưới quyền root đã bỏ ba capability ghi đè quyền tệp. Chỉ chạy trên Linux có capsh.
# Dùng: do_nen.sh <gốc clone sạch> [mode]   (mode mặc định 0444; 0644 là đối chứng)
# Tùy chọn: DOT_BIEN_COPY2=1 thì đổi copyfile của tao_ban về copy2 trên clone trước khi chạy (đột biến N4).
set -u
cd "$1" || exit 2
MODE="${2:-0444}"
TEP=.claude/dev/agy_route_test.py
if [ "${DOT_BIEN_COPY2:-0}" = 1 ]; then
  n=$(grep -c 'shutil.copyfile(nguon_b1' "$TEP")
  [ "$n" = 1 ] || { echo "KHONG_DO_DUOC: chuoi dot bien xuat hien $n lan"; exit 3; }
  sed -i 's/shutil.copyfile(nguon_b1/shutil.copy2(nguon_b1/' "$TEP"
fi
chmod "$MODE" ops/cloud_agent_creds.py
echo "uid=$(id -u) mode=$(stat -c %a ops/cloud_agent_creds.py) head=$(git rev-parse --short HEAD) dot_bien_copy2=${DOT_BIEN_COPY2:-0}"
timeout 900 capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- -c "python3 $TEP"
echo "rc=$?"
