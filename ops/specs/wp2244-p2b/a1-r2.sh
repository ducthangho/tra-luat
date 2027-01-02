env -i PATH="$PATH" HOME=/khong-co LC_ALL=C GIT_CONFIG_NOSYSTEM=1 GIT_NO_REPLACE_OBJECTS=1 bash --noprofile --norc -euo pipefail -c '
kho=$1 B=$2 T=$3 va=$4
echo "2ae555937c7b272a0aeddc2ae64a8b685ae6c2814acbc5b36fd90d446f3d0a20  $va" | sha256sum -c --status
tam=$(mktemp -d); git clone -q --shared --no-checkout "$kho" "$tam/k"; cd "$tam/k"
for x in "$B" "$T"; do [[ $x =~ ^[0-9a-f]{40}$ ]]; loai=$(git cat-file -t "$x"); [ "$loai" = commit ]; done
cap() { git ls-tree --format="%(objectmode) %(objectname) %(path)" "$1" -- .claude/dev/ci_dang_ky_test.py ops/don_rac_chay_may.ps1 ops/don_rac_test.py; }
[ "$(cap "$B")" = "100644 51bdcc6e8eb642c8b16fbbba847710d6f05ca73f .claude/dev/ci_dang_ky_test.py
100644 00746a7865280ee0e7a0c7decf9d3fcef4702b74 ops/don_rac_test.py" ]
git read-tree "$B"; git apply --cached --whitespace=nowarn "$va"
mong=$(git write-tree); co=$(git rev-parse --verify "$T^{tree}")
if [ "$mong" = "$co" ] && [ "$(cap "$T")" = "100644 d8fdc606615fc46330edb0b73e1ca8b47226e156 .claude/dev/ci_dang_ky_test.py
100644 24160e945a57cd526cd3e188a62c666adca6c851 ops/don_rac_chay_may.ps1
100644 d4d012afe0ffc72b4f4e457364cf7ddb202b2226 ops/don_rac_test.py" ]; then echo "A1 DAT $co"; else echo "A1 DO: T co cay $co, dung ra $mong"; fi
' a1 "$1" "$2" "$3" "$4"
