#!/usr/bin/env bash
# wp1963: một lượt đo `--chay`. Dùng: do.sh <kho có HEAD là T> <SHA chạy: B hay T> <B> <T> <venv> <thư mục ra, chưa có>
# Cây: bản clone mới tại đúng SHA. Môi trường: env -i với danh sách CHO PHÉP, sáu biến CI_DANG_KY_* như bước `test registry` của ci.yml.
set -eu
K=$1 X=$2 B=$3 T=$4 V=$5 R=$6
mkdir "$R" "$R/home"
git -c advice.detachedHead=false clone -q --no-local "$K" "$R/cay"
cd "$R/cay"
git checkout -q --detach "$X"
HOME=$R/home git config --global core.abbrev 7
MT=(PATH="$V/bin:/usr/local/bin:/usr/bin:/bin" HOME="$R/home" LANG=C.UTF-8 CI_DANG_KY_WORKERS=2 CI_DANG_KY_SU_KIEN=pull_request
    CI_DANG_KY_GOC="$B" CI_DANG_KY_DAU="$T" CI_DANG_KY_DOT_BIEN_MANH=ops/nhanh_don_duoc_test.py CI_DANG_KY_GOP_KQ=success)
{ echo "sha $(git rev-parse HEAD) tree $(git rev-parse 'HEAD^{tree}') tep_la $(git status --porcelain --ignored | wc -l)"
  env -i "${MT[@]}" bash -c 'python -VV; ruff --version; actionlint --version | head -1; ssh-keygen -? 2>&1 | head -1; nproc'
  date -u +'bat_dau %FT%TZ'; } > "$R/dau.txt" 2>&1
(while sleep 5; do free -m | awk '/^Mem/{r=$3} /^Swap/{print r, $3}'; done) > "$R/ram.txt" & RAM=$!
trap 'kill $RAM 2>/dev/null' EXIT
TIMEFORMAT='thoi_gian real %R user %U sys %S'
{ time { rc=0; env -i "${MT[@]}" python .claude/dev/ci_dang_ky_test.py --chay > "$R/chay.txt" 2>&1 || rc=$?; }; } 2>> "$R/dau.txt"
echo "rc $rc" >> "$R/dau.txt"
awk '{if($1>r)r=$1; if($2>s)s=$2} END{print "ram_dinh_mib", r+0, "swap_mib", s+0}' "$R/ram.txt" >> "$R/dau.txt"
cat "$R/dau.txt"
