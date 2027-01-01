env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "0016f1aa90eee7bcdb54fc3df191df6365732cd5fc1f4130007982ad2b76b63e  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- ops/don_rac_may_boc.py ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 73610b709d9c3cac710c7161717761fc59b5ad1b ops/don_rac_may_boc.py
100644 4ed695925b0fe30a0e3275052fff765654e2b1aa ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 e55944d80b899a77f3f7393608bcbd9941708ba6 ops/don_rac_may_boc.py
100644 d953aae4e2bdd7cfefdc3bd6b1364e8fb7209078 ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"

