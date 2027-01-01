env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "c8622c838684b7158417c8bcd67c558e6b6efce22fe8b8c74cdde63c7c18354b  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- ops/don_rac_chay_may.ps1 ops/don_rac_may_boc.py ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 73610b709d9c3cac710c7161717761fc59b5ad1b ops/don_rac_may_boc.py
100644 7c3ea1cbf88fd5c3d9c209820cc728046428645b ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 96b79c8a1a1f5f5e3de292c99c1830e9301293ab ops/don_rac_chay_may.ps1
100644 2506c8f50d9bac3d406c8a7b1f146081e0a8a906 ops/don_rac_may_boc.py
100644 4058835d140330026e41ebe54ec3976dca28918b ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"

