#!/usr/bin/env bash
# Bước 6 (ruff F nền/ứng viên, diff --check, numstat) và phép so R3 của bước 3 — nền và ứng viên trong cùng một lệnh.
#   buoc6.sh <rig, vd ab16> <thư mục log gate> <SHA lượt trước để ghi numstat>
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
T="$1"; G="$2"; TRUOC="$3"; NEN=f40e2f4885c5f3425504470fcc3355bb1be33ca4
TEP="ops/gate_output_doi_chieu.py ops/gate_output_doi_chieu_test.py .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py"
cd "$S" || exit 2
{ echo "# bước 6 — ruff $(python3 -m ruff --version) · $(date -u +%FT%TZ) · nền và ứng viên trong cùng một lệnh"
  for v in nen uv; do
    echo "== ${T}n/$v HEAD=$(git -C ${T}n/$v rev-parse HEAD)"
    for f in $TEP; do echo "$f F=$(cd ${T}n/$v && python3 -m ruff check --select F --output-format concise $f 2>/dev/null | grep -c ': F[0-9]')"; done
  done
  cd ${T}n/uv || exit 2
  echo "== git diff --check $NEN HEAD"; git diff --check $NEN HEAD; echo "rc=$?"
  echo "== numstat so với base (git diff --numstat $NEN HEAD)"; git diff --numstat $NEN HEAD
  git diff --numstat $NEN HEAD | awk '{a+=$1; d+=$2; n++} END {print "tong: +" a " -" d ", " n " tep"}'
  echo "== numstat so với $TRUOC"; git diff --numstat $TRUOC HEAD
  echo "== tên tệp đổi so với base"; git diff --name-only $NEN HEAD
} > $G/b6-ruff.log 2>&1
diff <(grep -v '^rc=' $G/b3-R3-kiem-ho-so-nen.log) <(grep -v '^rc=' $G/b3-R3-kiem-ho-so-uv.log) > $G/b3-R3.diff; echo "R3 diff rc=$? bytes=$(stat -c %s $G/b3-R3.diff) dong nen=$(grep -vc '^rc=' $G/b3-R3-kiem-ho-so-nen.log) dong uv=$(grep -vc '^rc=' $G/b3-R3-kiem-ho-so-uv.log) DAT=$(grep -c '^DAT ' $G/b3-R3-kiem-ho-so-uv.log) DO=$(grep -c '^DO ' $G/b3-R3-kiem-ho-so-uv.log)" | tee $G/b3-R3.tom-tat
