#!/bin/bash
D=$(cd "$(dirname "$0")" && pwd); cd $D/cay
for t in "ops/gate_output_doi_chieu_test.py" "ops/land_evidence_nguon_test.py" "ops/land_evidence_nguon.py --root ."; do
  s=$(date +%s); python3 -B $t > "$D/$(echo $t|tr '/ .' '___').log" 2>&1; rc=$?
  echo "$t rc=$rc giay=$(( $(date +%s)-s )) | $(tail -4 "$D/$(echo $t|tr '/ .' '___').log" | tr '\n' '|')" >> $D/ket-qua.txt
done
echo XONG >> $D/ket-qua.txt
