#!/usr/bin/env bash
# wp2052: một lượt đo `--chay`. Dùng: do.sh <kho có HEAD là T> <SHA chạy: B hay T> <B> <T> <venv> <thư mục ra: đường tuyệt đối dưới /tmp, chưa có>
# Cây: bản clone mới tại đúng SHA. Môi trường: env -i với danh sách CHO PHÉP, sáu biến CI_DANG_KY_* như bước `test registry` của ci.yml.
# Mọi phép dò gán vào biến trước rồi mới in: `echo "$(lệnh)"` nuốt mã thoát của lệnh.
set -eu
K=$1 X=$2 B=$3 T=$4 V=$5 R=$6
[[ $R =~ ^/tmp/[A-Za-z0-9_./-]+$ && $R != *..* ]] || { echo "thư mục ra phải ở dưới /tmp, chỉ gồm chữ không dấu, số và _ . / -, không có ..: bộ chấm chỉ che được đường dẫn như vậy" >&2; exit 2; }
[ "$X" = "$B" ] || [ "$X" = "$T" ] || { echo "SHA chạy phải là B hay T" >&2; exit 2; }
dau=$(git -C "$K" rev-parse HEAD)
[ "$dau" = "$T" ] || { echo "HEAD của kho không phải T" >&2; exit 2; }
mkdir "$R" "$R/home"
git -c advice.detachedHead=false clone -q --no-local "$K" "$R/cay"
cd "$R/cay"
git checkout -q --detach "$X"
HOME=$R/home git config --global core.abbrev 7
MT=(PATH="$V/bin:/usr/local/bin:/usr/bin:/bin" HOME="$R/home" LANG=C.UTF-8 CI_DANG_KY_WORKERS=2 CI_DANG_KY_SU_KIEN=pull_request
    CI_DANG_KY_GOC="$B" CI_DANG_KY_DAU="$T" CI_DANG_KY_DOT_BIEN_MANH=ops/nhanh_don_duoc_test.py CI_DANG_KY_GOP_KQ=success)
sha=$(git rev-parse HEAD)
cay=$(git rev-parse 'HEAD^{tree}')
la=$(git status --porcelain --ignored)
[ -z "$la" ] && la=0 || la=$(wc -l <<< "$la")
{ echo "sha $sha tree $cay tep_la $la"
  printf '%s\n' "${MT[@]:3}"
  # shellcheck disable=SC2016
  env -i "${MT[@]}" bash --norc -euo pipefail -c '
    python -VV; python -c "import yaml, importlib.metadata as m; print(\"PyYAML\", yaml.__version__, \"jsonschema\", m.version(\"jsonschema\"))"
    for x in python git ruff actionlint shellcheck node diff sh sleep; do p=$(command -v "$x"); echo "$x $p"; done
    test -x /usr/bin/ssh-keygen; echo "ssh-keygen /usr/bin/ssh-keygen"
    git --version; ruff --version; actionlint --version; shellcheck --version; node --version; n=$(nproc); echo "nhan $n"'
  date -u +'bat_dau %FT%TZ'; } > "$R/dau.txt" 2>&1
TIMEFORMAT='thoi_gian real %R user %U sys %S'
{ time { rc=0; env -i "${MT[@]}" python .claude/dev/ci_dang_ky_test.py --chay > "$R/chay.txt" 2>&1 || rc=$?; }; } 2>> "$R/dau.txt"
echo "rc $rc" >> "$R/dau.txt"
cat "$R/dau.txt"
