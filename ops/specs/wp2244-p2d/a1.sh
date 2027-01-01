env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "85e5490db0f25d92a22e5de0b7d00407f285518bcb5f603d38f2b732b0e232da  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- ops/don_rac_may_boc.py ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 3e1fd79b3a610f0ce319a218dfc936258776b138 ops/don_rac_may_boc.py
100644 7924999fd0031ad81c70ee0dd1398619c80a93ce ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 a5da3ff85382b526e2501c1e692e9b3f9e5e4444 ops/don_rac_may_boc.py
100644 8213ce8b6c7c2c8848c4d75ca147e5e4b8f67491 ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"

