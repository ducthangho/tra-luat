#!/usr/bin/env bash
# Bước 4 trọn bộ cho vế ứng viên trên hai bản python: 16 mảnh ca → gom → 16 mảnh đột biến. `--gom` đọc PACKET_LOOP và KQ_MANH như job CI; ở đây đặt tay
# (PACKET_LOOP=chay KQ_MANH=success) vì không có job CI nào đặt hộ — khai trong handoff.
#   manh_du.sh <rig> <thư mục ra> <số tiến trình>
set -u
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
RIG="$1"; RA="$2"; P="$3"
viec() { for py in p313 p312; do for i in $(seq 0 15); do echo "repo:$py:$1:$i"; done; done; }
bash "$S/out/cong_cu/manh.sh" "$RIG" "$RA" "$P" $(viec manh)
PACKET_LOOP=chay KQ_MANH=success bash "$S/out/cong_cu/manh.sh" "$RIG" "$RA" 2 repo:p313:gom:0 repo:p312:gom:0
bash "$S/out/cong_cu/manh.sh" "$RIG" "$RA" "$P" $(viec db)
echo "MANH_DU_XONG $(date -u +%FT%TZ)" >> "$RA/manh.tong"
