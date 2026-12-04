#!/usr/bin/env bash
# Dựng BA clone thường (không worktree) trong MỘT lệnh, cùng các bước, cho phép đo delta mã: <T>/uv và <T>n/uv = ứng viên, <T>n/nen = base.
#   dung_rig.sh <tên rig dưới scratchpad, vd ab10> <SHA ứng viên> <tệp rig.log>
# origin/master của clone được đặt về base (PR sẽ so với base); refs của GitHub thật nằm ở refs/remotes/goc/*.
set -eu
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
K=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2/repo; NEN=f40e2f4885c5f3425504470fcc3355bb1be33ca4; T="$1"; UV="$2"; LOG="$3"
for cap in "$T/uv:$UV" "${T}n/uv:$UV" "${T}n/nen:$NEN"; do
  d="$S/${cap%%:*}"; sha="${cap##*:}"
  git clone --shared -q "$K" "$d"
  git -C "$d" fetch -q "$K" '+refs/remotes/origin/*:refs/remotes/goc/*'
  git -C "$d" checkout -q --detach "$sha"
  git -C "$d" update-ref refs/remotes/origin/master "$NEN"
  git -C "$d" config core.abbrev 7
  echo "${cap%%:*} HEAD=$(git -C "$d" rev-parse HEAD) tree=$(git -C "$d" rev-parse 'HEAD^{tree}') origin/master=$(git -C "$d" rev-parse refs/remotes/origin/master) goc/master=$(git -C "$d" rev-parse refs/remotes/goc/master) shallow=$(git -C "$d" rev-parse --is-shallow-repository) .git=$([ -d "$d/.git" ] && echo thu_muc || echo TEP) sach=$(git -C "$d" status --porcelain | wc -l) abbrev=$(git -C "$d" config core.abbrev) refs=$(git -C "$d" for-each-ref | wc -l)" >> "$LOG"
done
date -u +%FT%TZ >> "$LOG"
