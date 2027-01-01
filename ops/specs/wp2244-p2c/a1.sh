env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "8538155a6aead445dd42047fed8540badf1df7a8ccc64a474b5d035586444fb1  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- ops/don_rac_may_boc.py ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 73610b709d9c3cac710c7161717761fc59b5ad1b ops/don_rac_may_boc.py
100644 4ed695925b0fe30a0e3275052fff765654e2b1aa ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 d7513f37e1fabf6748361443384cf95793aa2e35 ops/don_rac_may_boc.py
100644 62a4eee47e1a31eef7e536c75f4cd208c3673588 ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"

