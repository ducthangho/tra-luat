#!/usr/bin/env bash
# Bằng chứng phụ cho MỘT ứng viên (ngoài gate mục 6): probe, vi sai, ca mới trên mã cũ, lý do chết của đột biến, tập D2b riêng.
#   bang_chung_phu.sh <rig, vd ab16> <thư mục log gate> <SHA ngắn của ứng viên>
# Gốc cũ để đối chiếu: ab12n/uv (b866b42), ab14n/uv (d3f6c85). Mã cũ để đặt tệp test mới lên: l4/ma-{b866b42,160a604,d3f6c85}.
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
T="$1"; G="$2"; UVN="$3"; U=$T"n/uv"; OLD=ab12n/uv; P=venv-p313/bin/python; K=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2/repo
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PYTHONIOENCODING=utf-8
cd "$S" || exit 2
$P -B cong_cu/probe_w05.py $U $OLD > $G/probe-w05.log 2>&1
for p in p312 p313; do for co in "" "--stat"; do echo "#### venv-$p $co | goc cu b866b42"; venv-$p/bin/python -B cong_cu/probe_goc.py $OLD $co; echo "#### venv-$p $co | ung vien $UVN"; venv-$p/bin/python -B cong_cu/probe_goc.py $U $co; done; done > $G/probe-goc.log 2>&1
for p in p312 p313; do echo "#### venv-$p: b866b42 -> $UVN"; venv-$p/bin/python -B cong_cu/probe_goc_vi_sai.py $OLD $U; echo "#### venv-$p: b866b42 -> d3f6c85"; venv-$p/bin/python -B cong_cu/probe_goc_vi_sai.py $OLD ab14n/uv; done > $G/probe-goc-vi-sai.log 2>&1
$P -B cong_cu/probe_goc_tep.py $OLD ab14n/uv $U > $G/probe-goc-tep.log 2>&1
$P -B cong_cu/probe_vai_khac.py $U > $G/probe-vai-khac.log 2>&1
$P -B cong_cu/he_qua_hardlink.py $U > $G/he-qua-hardlink.log 2>&1
for p in p312 p313; do venv-$p/bin/python -B cong_cu/probe_ngoai_le_khac.py $U; done > $G/probe-ngoai-le-khac.log 2>&1
for p in p312 p313; do venv-$p/bin/python -B cong_cu/vi_sai_ten.py $OLD/ops/gate_output_doi_chieu.py $U/ops/gate_output_doi_chieu.py 400; echo "exit=$?"; done > $G/vi-sai-ten.log 2>&1
$P -B cong_cu/probe_bi_danh_ntfs.py $U $OLD --mo-hinh > $G/probe-linux-mo-hinh.log 2>&1; echo "exit=$?" >> $G/probe-linux-mo-hinh.log
$P -B cong_cu/probe_bi_danh_ntfs.py $U $OLD > $G/probe-linux.log 2>&1; echo "exit=$?" >> $G/probe-linux.log
echo "PROBE_XONG $(date -u +%FT%TZ)" >> $G/phu-xong.txt
TS=$(sha256sum $U/ops/gate_output_doi_chieu_test.py | cut -c1-16)
for v in b866b42 160a604 d3f6c85; do cp $U/ops/gate_output_doi_chieu_test.py l4/ma-$v/ops/gate_output_doi_chieu_test.py; done
{ echo "== mã sản phẩm b866b42 (git archive b866b42 ops) + tệp test của $UVN (sha256 ${TS}…), <py313> ca_module.py <gốc> w13 w14 w15 w16 w18 w19 w21 w22 w23 w24 w25 w26 w27"
  $P -B cong_cu/ca_module.py l4/ma-b866b42 w13 w14 w15 w16 w18 w19 w21 w22 w23 w24 w25 w26 w27 2>&1 | cut -c1-1200
  echo "== mã sản phẩm 160a604 (phương án B, CHƯA có commit vai gốc) + tệp test của $UVN, ca w27"
  $P -B cong_cu/ca_module.py l4/ma-160a604 w27 2>&1 | cut -c1-1200
  echo "== mã sản phẩm d3f6c85 (có commit vai gốc, CHƯA có commit vá ô gốc-tệp-thường) + tệp test của $UVN, ca w27"
  $P -B cong_cu/ca_module.py l4/ma-d3f6c85 w27 2>&1 | cut -c1-1200
} > $G/ca-moi-tren-ma-cu.log 2>&1
echo "CA_CU_XONG $(date -u +%FT%TZ)" >> $G/phu-xong.txt
( cd $S/$U && { $S/$P -B $S/out/cong_cu/db_day_du.py . $G/db-day-du w_ m; echo "rc=$? sha=$(git rev-parse HEAD) lenh=<p313> -B cong_cu/db_day_du.py . <thư mục ra> w_ m"; } > $G/db-day-du-p313.tsv 2>&1 )
echo "DB_XONG $(date -u +%FT%TZ)" >> $G/phu-xong.txt
mkdir -p $G/cong_d2b; cd $S/$T/uv || exit 2
chay() { local ten="$1" py="$2" nhan="$3"; shift 3; local s=$(date +%s); "$py" -B $S/out/cong_cu/chay_tap.py . "$@" > $G/cong_d2b/$ten.log 2>&1; echo "rc=$? giay=$(( $(date +%s) - s )) sha=$(git rev-parse HEAD) lenh=<$nhan> -B cong_cu/chay_tap.py . $*" >> $G/cong_d2b/$ten.log; }
chay ca-p312 $S/venv31210/bin/python p312 ca cong_d2b_ & chay ca-p313 $S/venv313/bin/python p313 ca cong_d2b_; wait
chay db-p313 $S/venv313/bin/python p313 db d2b_
echo "D2B_XONG $(date -u +%FT%TZ)" >> $G/phu-xong.txt
