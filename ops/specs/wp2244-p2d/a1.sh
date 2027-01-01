env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "53ca8fbf0422ef1d63e6475dba364dc549ea037feecdb3d9c7eec50c661b157a  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- ops/don_rac_may_boc.py ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 3e1fd79b3a610f0ce319a218dfc936258776b138 ops/don_rac_may_boc.py
100644 7924999fd0031ad81c70ee0dd1398619c80a93ce ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 a5da3ff85382b526e2501c1e692e9b3f9e5e4444 ops/don_rac_may_boc.py
100644 4c26b21de8b84346320725f6d678e2911ba7c1a4 ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"

