#!/usr/bin/env bash
# Bước 7, QUÉT LỚP (W06): đối chiếu lượt quét đủ của ứng viên với BỐN mốc trước bằng khoá NỘI DUNG (so_quet.py), không theo số dòng.
#   so_bon_moc.sh <thư mục quét của ứng viên (có kq.jsonl)> <module ứng viên .py> <thư mục ra>
# Mốc: base f40e2f4 (gate-a0fa6fd/quet-nen) · 4ff8491 (gate-4ff8491/quet-uv) · 7991e83 (gate-7991e83/quet-uv) · b866b42 (gate-b866b42/quet-uv).
S=/tmp/claude-0/-home-user-tra-luat/dfca6e7b-d319-55d0-b59d-64da54a7c886/scratchpad
UV="$1"; MUV="$2"; RA="$3"; mkdir -p "$RA"
for cap in "f40e2f4:gate-a0fa6fd/quet-nen" "4ff8491:gate-4ff8491/quet-uv" "7991e83:gate-7991e83/quet-uv" "b866b42:gate-b866b42/quet-uv"; do
  m=${cap%%:*}; d=$S/${cap#*:}
  if [ ! -f "$d/kq.jsonl" ]; then echo "MOC $m: KHONG_DO_DUOC (chưa có kq.jsonl: lượt quét của mốc chưa xong)"; continue; fi
  "$S/venv-p313/bin/python" -B "$S/cong_cu/so_quet.py" "$d" "$S/l5/ma/$m.py" "$UV" "$MUV" > "$RA/so-$m.txt" 2>&1; rc=$?
  echo "MOC $m: rc=$rc · $(grep -c '^DOI_HANG' "$RA/so-$m.txt") dòng DOI_HANG · GIET->khác: $(grep -c '^DOI_HANG	GIET -> ' "$RA/so-$m.txt") · SO_LUONG_LECH: $(grep -c '^SO_LUONG_LECH' "$RA/so-$m.txt") · $(grep '^# nối được' "$RA/so-$m.txt")"
  grep '^DOI_HANG	GIET -> ' "$RA/so-$m.txt" | cut -c1-260
done
