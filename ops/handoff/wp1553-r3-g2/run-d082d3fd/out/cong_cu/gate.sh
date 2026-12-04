#!/usr/bin/env bash
# Gate mục 6 đặc tả wp1553 r3 — chạy trong clone thường của ĐÚNG SHA ứng viên. Mỗi bước ghi log riêng + dòng `rc=`.
#   gate.sh <thư mục rig có nen/ và uv/> <thư mục log> <bước>...
# bước: nhanh (1,2,3,5,6) · pl312 · pl313 (bước 4) · quet (bước 7, nền và ứng viên trong cùng lệnh) · quetuv (bước 7, chỉ ứng viên)
set -u
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
RIG="$1"; LOG="$2"; shift 2
mkdir -p "$LOG"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PYTHONIOENCODING=utf-8
chay() {  # chay <tên log> <thư mục> <lệnh...>
  local ten="$1" dir="$2"; shift 2
  local s; s=$(date +%s)
  ( cd "$dir" && "$@" ) > "$LOG/$ten.log" 2>&1
  local rc=$?
  echo "rc=$rc giay=$(( $(date +%s) - s )) sha=$(git -C "$dir" rev-parse HEAD) lenh=$*" >> "$LOG/$ten.log"
}
for buoc in "$@"; do
  case "$buoc" in
    nhanh)
      for n in p312 p313; do
        chay "b1-module-$n" "$RIG/uv" "$S/venv$( [ "$n" = p312 ] && echo 31210 || echo 313 )/bin/python" -B ops/gate_output_doi_chieu_test.py &
      done; wait
      for n in p312 p313; do
        chay "b2-land-evidence-test-$n" "$RIG/uv" "$S/venv$( [ "$n" = p312 ] && echo 31210 || echo 313 )/bin/python" -B ops/land_evidence_nguon_test.py &
      done; wait
      chay "b3-land-evidence-nguon" "$RIG/uv" "$S/venv313/bin/python" -B ops/land_evidence_nguon.py --root .
      for v in nen uv; do
        chay "b3-R3-kiem-ho-so-$v" "$RIG/$v" bash -c "ls ops/land/*-land-evidence.yaml | sort | xargs $S/venv313/bin/python -B ops/gate_output_doi_chieu.py kiem-ho-so | sed \"s#$RIG/$v/##g\""
      done
      chay "b5-ci-dang-ky" "$RIG/uv" python3 -B .claude/dev/ci_dang_ky_test.py   # python3 hệ thống (3.13.18): venv đo chỉ có PyYAML, thiếu jsonschema mà ca wp1460 của bộ này cần
      chay "b5-selftest" "$RIG/uv" python3 scripts/tl.py --selftest
      ;;
    pl312|pl313)
      n=${buoc#pl}
      chay "b4-packet-loop-p$n" "$RIG/uv" "$S/venv-p$n/bin/python" -B .claude/dev/packet_loop_test.py
      ;;
    cdk)
      chay "b5-ci-dang-ky" "$RIG/uv" python3 -B .claude/dev/ci_dang_ky_test.py
      ;;
    quetuv)   # chỉ vế ứng viên: vế nền dùng lại khi base, công cụ, kho đột biến và bản python không đổi (neo băm trong dòng HOAN_TAT)
      PYTHONPATH="$RIG/uv/ops" chay "b7-quet-uv" "$RIG/uv" "$S/venv313/bin/python" -B "$RIG/uv/ops/reviews/wp1236-r10-soan/quet_dot_bien.py" do ops/gate_output_doi_chieu.py ops/gate_output_doi_chieu_test.py ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl --thu-muc-ra "$LOG/quet-uv" --song-song 2
      ;;
    quet)   # PYTHONPATH=<gốc>/ops: tiến trình con của bộ quét chạy bằng "python -c", nên sys.path không có thư mục ops/ như khi chạy tệp test trực tiếp (ca wc15 nạp danh_gia_gate_test)
      for v in nen uv; do
        PYTHONPATH="$RIG/$v/ops" chay "b7-quet-$v" "$RIG/$v" "$S/venv313/bin/python" -B "$RIG/uv/ops/reviews/wp1236-r10-soan/quet_dot_bien.py" do ops/gate_output_doi_chieu.py ops/gate_output_doi_chieu_test.py ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl --thu-muc-ra "$LOG/quet-$v" --song-song 2 &
      done; wait
      ;;
  esac
done
echo "XONG $* $(date -u +%FT%TZ)" >> "$LOG/XONG.txt"
