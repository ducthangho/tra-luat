env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "3aaf224140747d9509add496bd99b4d09a5e33f79487b1ca88e60f0ab6101bbd  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- .claude/dev/ci_dang_ky_test.py ops/don_rac_chay_may.ps1 ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 51bdcc6e8eb642c8b16fbbba847710d6f05ca73f .claude/dev/ci_dang_ky_test.py
100644 00746a7865280ee0e7a0c7decf9d3fcef4702b74 ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 d8fdc606615fc46330edb0b73e1ca8b47226e156 .claude/dev/ci_dang_ky_test.py
100644 875b2fd9acfe0c9c9836a8db9be658056cc6e238 ops/don_rac_chay_may.ps1
100644 1515debfa8f2e479103f26790d8571091bd5fbfb ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"
