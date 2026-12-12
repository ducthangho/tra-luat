#!/bin/bash
S=/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/do
cd $S/sau3 && {
echo "# nghiem thu dieu phoi tren $(git rev-parse HEAD) tree $(git rev-parse HEAD^{tree}) — $(date -u +%FT%TZ)"
echo "test sha256 $(sha256sum ops/gate_output_doi_chieu_test.py | cut -c1-64)"
echo "== 1 gate_output_doi_chieu_test"; PYTHONDONTWRITEBYTECODE=1 python3 -B ops/gate_output_doi_chieu_test.py 2>&1 | tail -4; echo "rc=${PIPESTATUS[0]}"
echo "== 2 land_evidence_nguon_test"; PYTHONDONTWRITEBYTECODE=1 python3 -B ops/land_evidence_nguon_test.py 2>&1 | tail -4; echo "rc=${PIPESTATUS[0]}"
echo "== 3 land_evidence_nguon --root ."; python3 -B ops/land_evidence_nguon.py --root . 2>&1 | tail -2; echo "rc=${PIPESTATUS[0]}"
echo "== 4 selftest"; python3 scripts/tl.py --selftest 2>&1 | grep -E '^== tl selftest'
echo "== 5 ruff F"; echo "head: $(python3 -m ruff check --select F --no-cache ops/gate_output_doi_chieu_test.py 2>&1 | tail -1)"; echo "base: $(cd ../nen && python3 -m ruff check --select F --no-cache ops/gate_output_doi_chieu_test.py 2>&1 | tail -1)"
echo "== 6 diff"; git diff --check 5fbf6db HEAD; echo "diff --check rc=$?"; git diff --numstat 5fbf6db...HEAD
echo "# xong $(date -u +%FT%TZ)"; } > $S/nghiem-thu-19e8945.txt 2>&1
