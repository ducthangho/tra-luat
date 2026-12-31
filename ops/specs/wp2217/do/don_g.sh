#!/usr/bin/env bash
# wp2211 r1 (F44 lượt 3 wp2210): đo cách dọn thư mục mktemp của lệnh (g) — rc giữ nguyên, 0 thư mục còn lại,
# thư mục con `khong` chưa tồn tại lúc lệnh con chạy. Thay python3 tt_manh.py bằng lệnh giả thoát rc cho trước.
set -u
R=$(mktemp -d); export TMPDIR="$R"
for rc in 0 1 12; do
  ( G=$(mktemp -d); trap 'rmdir "$G"' EXIT
    env GIT_INDEX_FILE="$G/khong/index" sh -c '[ ! -e "$(dirname "$GIT_INDEX_FILE")" ] || exit 99; exit '"$rc" )
  echo "rc_mong=$rc rc_that=$? con_lai=$(find "$R" -mindepth 1 | wc -l)"
done
echo "doi_chung_cach_cu:"; env GIT_INDEX_FILE="$(mktemp -d)/khong/index" true; echo "con_lai=$(find "$R" -mindepth 1 | wc -l)"
rm -r "$R"; date -u +%FT%TZ
