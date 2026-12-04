#!/usr/bin/env bash
# Gate mục 6 trên MỘT ứng viên, chạy lại được sau mỗi lần container khởi động lại: việc đã có kết quả bị bỏ qua (XONG.txt, manh.tong, diem-dung.jsonl).
#   chay_l3.sh <tên rig, vd ab11> <thư mục log gate>
# Thứ tự: [nhanh (bước 1,2,3,5,6 + R3) ‖ bước 7 quét 2 luồng] rồi [bước 4: mảnh ca P312+P313, gom, mảnh đột biến P313, P312 — 2 tiến trình].
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
T="$1"; G="$2"; U="$S/$T/uv"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PYTHONIOENCODING=utf-8
cd "$S" || exit 2
touch "$G/XONG.txt" "$G/manh.khoi"; mkdir -p "$G/manh" "$G/quet-uv"
(  # ---- bước 7
  if ! grep -q "XONG quetuv" "$G/XONG.txt"; then
    cd "$U" || exit 2
    if [ ! -s "$G/quet-uv/tat_ca.jsonl" ]; then   # sinh manifest ĐÚNG như lệnh `do` của công cụ (sinh + hoi_quy, nối lại)
      PYTHONPATH="$U/ops" "$S/venv313/bin/python" -B - "$G/quet-uv" > "$G/b7-sinh.log" 2>&1 <<'PY'
import importlib.util, json, sys
from pathlib import Path
ra = Path(sys.argv[1]); cc = Path("ops/reviews/wp1236-r10-soan/quet_dot_bien.py")
sp = importlib.util.spec_from_file_location("quet_goc", cc); Q = importlib.util.module_from_spec(sp); sys.modules["quet_goc"] = Q; sp.loader.exec_module(Q)
ms = Q.sinh(Path("ops/gate_output_doi_chieu.py").read_text(encoding="utf-8"))
(ra / "manifest.jsonl").write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in ms), encoding="utf-8")
Q.hoi_quy("ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl", "-", "ops/gate_output_doi_chieu.py", ra / "hoi_quy.jsonl")
(ra / "tat_ca.jsonl").write_text((ra / "manifest.jsonl").read_text(encoding="utf-8") + (ra / "hoi_quy.jsonl").read_text(encoding="utf-8"), encoding="utf-8")
PY
    fi
    PYTHONPATH="$U/ops" "$S/venv313/bin/python" -B "$S/out/cong_cu/quet_tiep.py" "$U" "$G/quet-uv" 2 >> "$G/b7-quet-tiep.log" 2>&1 \
      && s=$(date +%s) && PYTHONPATH="$U/ops" "$S/venv313/bin/python" -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py do ops/gate_output_doi_chieu.py ops/gate_output_doi_chieu_test.py ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl --thu-muc-ra "$G/quet-uv" --song-song 2 > "$G/b7-quet-uv.log" 2>&1
    echo "rc=$? giay=$(( $(date +%s) - ${s:-0} )) sha=$(git rev-parse HEAD) lenh=quet_dot_bien.py do … --song-song 2 (hàng đã đo nhận lại qua resume của công cụ; xem b7-quet-tiep.log)" >> "$G/b7-quet-uv.log"
    grep -q "^HOAN_TAT" "$G/b7-quet-uv.log" && echo "XONG quetuv $(date -u +%FT%TZ)" >> "$G/XONG.txt"
  fi ) >> "$G/nohup-quet.out" 2>&1 &
(  # ---- nhanh rồi bước 4
  grep -q "XONG nhanh" "$G/XONG.txt" || bash "$S/out/cong_cu/gate.sh" "$S/${T}n" "$G" nhanh
  if ! grep -q "^MANH_DU_XONG" "$G/manh/manh.tong" 2>/dev/null; then
    ca=$(for p in p312 p313; do for i in $(seq 0 15); do printf "uv:%s:manh:%s " "$p" "$i"; done; done)
    bash "$S/out/cong_cu/manh.sh" "$S/$T" "$G/manh" 2 $ca
    PACKET_LOOP=chay KQ_MANH=success bash "$S/out/cong_cu/manh.sh" "$S/$T" "$G/manh" 2 uv:p312:gom:0 uv:p313:gom:0
    db=$(for p in p313 p312; do for i in $(seq 0 15); do printf "uv:%s:db:%s " "$p" "$i"; done; done)
    bash "$S/out/cong_cu/manh.sh" "$S/$T" "$G/manh" 2 $db
    [ "$(grep -c '^uv p31[23] \(manh\|db\) [0-9]* rc=' "$G/manh/manh.tong")" = 64 ] && echo "MANH_DU_XONG $(date -u +%FT%TZ)" >> "$G/manh/manh.tong"
  fi ) >> "$G/nohup-buoc4.out" 2>&1 &
wait
