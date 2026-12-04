#!/usr/bin/env bash
# Bước 4 trọn bộ cho vế ứng viên trên hai bản python: 16 mảnh ca → gom → 16 mảnh đột biến. `--gom` đọc PACKET_LOOP và KQ_MANH như job CI; ở đây đặt tay
# (PACKET_LOOP=chay KQ_MANH=success) vì không có job CI nào đặt hộ — khai trong handoff.
#   manh_du.sh <rig> <thư mục ra> <số tiến trình>
set -u
S=/tmp/claude-0/-home-user-tra-luat/dfca6e7b-d319-55d0-b59d-64da54a7c886/scratchpad
RIG="$1"; RA="$2"; P="$3"
viec() { for py in p313 p312; do for i in $(seq 0 15); do echo "uv:$py:$1:$i"; done; done; }
bash "$S/cong_cu/manh.sh" "$RIG" "$RA" "$P" $(viec manh)
PACKET_LOOP=chay KQ_MANH=success bash "$S/cong_cu/manh.sh" "$RIG" "$RA" 2 uv:p313:gom:0 uv:p312:gom:0
bash "$S/cong_cu/manh.sh" "$RIG" "$RA" "$P" $(viec db)
echo "MANH_DU_XONG $(date -u +%FT%TZ)" >> "$RA/manh.tong"
