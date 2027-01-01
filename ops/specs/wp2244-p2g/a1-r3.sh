env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "d8cd90fbf0c5f20682c07119825511e0772702dd1e2d3ab62549cc38c47a4b75  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- ops/don_rac_may_boc.py ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 73610b709d9c3cac710c7161717761fc59b5ad1b ops/don_rac_may_boc.py
100644 4ed695925b0fe30a0e3275052fff765654e2b1aa ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 bb2d0f9a587ab03230291b8aed9bd5155a59eebf ops/don_rac_may_boc.py
100644 b1f1e08d9e9aba5cb993040ce6504d6b7442f965 ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"

