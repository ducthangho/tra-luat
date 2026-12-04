#!/usr/bin/env bash
# Đo chập chờn của hệ quả (4): chạy LẶP bộ ca của module trong lúc /tmp bị khuấy. Hai vế dựng trong MỘT lệnh, cùng các bước:
#   uv  = ứng viên (mã B + bộ test có thư mục tạm riêng)        dc = ĐỐI CHỨNG (cùng mã B, bộ test của b866b42: thư mục tạm là /tmp dùng chung)
#   lap_chap_chon.sh <thư mục ra> <số lượt> <tệp module B> <tệp test ứng viên>
set -u
S=/tmp/claude-0/-home-user-tra-luat/dfca6e7b-d319-55d0-b59d-64da54a7c886/scratchpad
RA="$1"; N="$2"; MOD="$3"; TST="$4"; K=/home/user/tra-luat
for v in uv dc; do
  git clone -q "$K" "$RA/$v" && git -C "$RA/$v" checkout -q --detach b866b426e8b8ac4b5c2c6bbe13460263377e29ea && git -C "$RA/$v" config core.abbrev 7
  cp "$MOD" "$RA/$v/ops/gate_output_doi_chieu.py"
done
cp "$TST" "$RA/uv/ops/gate_output_doi_chieu_test.py"
for v in uv dc; do echo "$v module=$(sha256sum < $RA/$v/ops/gate_output_doi_chieu.py | cut -c1-16) test=$(sha256sum < $RA/$v/ops/gate_output_doi_chieu_test.py | cut -c1-16)" >> "$RA/ket-qua.txt"; done
for i in $(seq 1 "$N"); do
  for v in uv dc; do
    "$S/venv-p313/bin/python" -B "$S/cong_cu/khuay_tmp.py" 200 > "$RA/khuay-$v-$i.log" 2>&1 &
    kp=$!
    ( cd "$RA/$v" && PYTHONDONTWRITEBYTECODE=1 "$S/venv-p313/bin/python" -B "$S/cong_cu/ca_module.py" . 2>&1 | grep "^DO\|^HONG\|CA TAP" | cut -c1-160 > "$RA/$v-$i.log" )
    kill $kp 2>/dev/null; wait $kp 2>/dev/null
    echo "luot $i $v: $(tail -1 $RA/$v-$i.log) | do: $(grep -o '^\(DO\|HONG\):[a-z0-9_]*' $RA/$v-$i.log | tr '\n' ' ')" >> "$RA/ket-qua.txt"
  done
done
echo "XONG $(date -u +%FT%TZ)" >> "$RA/ket-qua.txt"
