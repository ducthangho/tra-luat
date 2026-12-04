#!/usr/bin/env bash
# Chạy tiếp phần gate còn thiếu trên 7991e83 sau mỗi lần container khởi động lại. An toàn khi gọi lại: mảnh đã có dòng rc bị bỏ qua, bộ quét tiếp từ điểm dừng.
S=/tmp/claude-0/-home-user-tra-luat/6c4ac791-21bc-5b0f-932d-b09a8580dddc/scratchpad/exec-g2
G=$S/gate-7991e83; U=$S/ab9/uv
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PYTHONIOENCODING=utf-8
cd "$S" || exit 2
if ! grep -q MANH_DU_XONG "$G/manh/manh.tong"; then
  viec=$(for i in $(seq 0 15); do printf "uv:p312:db:%s " "$i"; done)
  ( bash cong_cu/manh.sh "$S/ab9" "$G/manh" 1 $viec; [ "$(grep -c '^uv p312 db ' "$G/manh/manh.tong")" = 16 ] && echo "MANH_DU_XONG $(date -u +%FT%TZ)" >> "$G/manh/manh.tong" ) >> "$G/nohup-manh-tiep.out" 2>&1 &
fi
if ! grep -q "XONG quetuv" "$G/XONG.txt"; then
  ( cd "$U" && PYTHONPATH="$U/ops" "$S/venv313/bin/python" -B "$S/out/cong_cu/quet_tiep.py" "$U" "$G/quet-uv" 3 >> "$G/b7-quet-tiep.log" 2>&1 \
    && s=$(date +%s) && PYTHONPATH="$U/ops" "$S/venv313/bin/python" -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py do ops/gate_output_doi_chieu.py ops/gate_output_doi_chieu_test.py ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl --thu-muc-ra "$G/quet-uv" --song-song 3 > "$G/b7-quet-uv.log" 2>&1; \
    echo "rc=$? giay=$(( $(date +%s) - ${s:-0} )) sha=$(git rev-parse HEAD) lenh=quet_dot_bien.py do … --song-song 3 (nhận lại hàng đã đo qua resume của công cụ; xem b7-quet-tiep.log)" >> "$G/b7-quet-uv.log"; \
    grep -q "^HOAN_TAT" "$G/b7-quet-uv.log" && echo "XONG quetuv $(date -u +%FT%TZ)" >> "$G/XONG.txt" ) >> "$G/nohup-quet-tiep.out" 2>&1 &
fi
wait
