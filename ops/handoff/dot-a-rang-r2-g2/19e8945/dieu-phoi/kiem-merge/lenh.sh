#!/bin/bash
# kiem-merge K0–K7 cho PR #1673 tại 19e8945; K = thư mục này (gói: ops/handoff/dot-a-rang-r2-g2/19e8945/dieu-phoi/kiem-merge)
set -u
K=${K:-$(cd "$(dirname "$0")" && pwd)}; A=$K/ra; H=19e8945af39dd76c15d8f90ef898fd5ba3559fb0
# thu readback: python3 -I $K/thu_kiem_merge.py $A $H 1673 7641716465 48907944090
# (đối số comment 7641716465 chỉ để thoả vị trí bắt buộc của script; KHÔNG truyền --chu-kho-comment vào kiem-merge)
CHUNG=(--root . --repo ducthangho/tra-luat --head $H --base 5fbf6db913338ea02f50a6222e8cc1ab926e3b80 --spec ops/specs/dot-a-rang-r2.md --lease $K/lease.yaml --workflow-runs $A/workflow-runs.json --check-runs $A/check-runs.json --connector $A/connector.json --offline-run-json $K/offline-run.json --offline-stdout $K/offline-stdout.log --pr 1673 --workflow-jobs $A/workflow-jobs-48907909287.json)
DB=(--dot-bien-du-runs $A/dot-bien-du-runs.json --dot-bien-du-jobs $A/dot-bien-du-jobs-48907944090.json)
python3 .claude/dev/packet_loop.py kiem-merge "${CHUNG[@]}" --windows-json $K/windows.json "${DB[@]}"; echo "duong rc=$?"
python3 .claude/dev/packet_loop.py kiem-merge "${CHUNG[@]}" --windows-json $K/windows.json; echo "am bo K7 rc=$?"
python3 .claude/dev/packet_loop.py kiem-merge "${CHUNG[@]}" "${DB[@]}"; echo "am bo windows rc=$?"
