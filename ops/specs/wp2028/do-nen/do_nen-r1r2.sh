#!/bin/bash
# Đo #2028 trên một clone SẠCH: đặt mode cho nguồn helper B1 rồi chạy agy_route_test.py. Chỉ dùng trên Linux.
# Dùng: do_nen.sh <gốc clone sạch> <mode: 0444|0644> <che_do: capsh|thuong>
#   capsh  : chạy dưới `capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner` (cần capsh và quyền đổi capability)
#   thuong : chạy thẳng, quyền của người gọi
# Biến DOT_BIEN_COPY2=1: trước khi chạy, đổi đúng câu chép của Ban.tao_ban từ copyfile về copy2 (đột biến N4).
# Mã thoát: mã thoát của bộ test (0 đạt, 1 đỏ, 124 quá hạn …); 3 = KHONG_DO_DUOC (dựng không đúng, không chạy test).
set -u
chet() { echo "KHONG_DO_DUOC: $*"; exit 3; }
[ "$#" -eq 3 ] || chet "can dung 3 doi so, nhan $#"
GOC="$1"; MODE="$2"; CHE_DO="$3"
case "$MODE" in 0444|0644) ;; *) chet "mode khong hop le: $MODE" ;; esac
case "$CHE_DO" in capsh|thuong) ;; *) chet "che do khong hop le: $CHE_DO" ;; esac
cd "$GOC" || chet "khong vao duoc $GOC"
TEP=.claude/dev/agy_route_test.py
NGUON=ops/cloud_agent_creds.py
[ -f "$TEP" ] && [ -f "$NGUON" ] || chet "thieu $TEP hoac $NGUON"
[ -z "$(git status --porcelain --untracked-files=all)" ] || chet "clone khong sach truoc khi dung"
if [ "${DOT_BIEN_COPY2:-0}" = 1 ]; then
  python3 - "$TEP" <<'PY' || chet "khong ap duoc dot bien copy2"
import sys
p = sys.argv[1]
moi = 'shutil.copyfile(nguon_b1, goc / "ops" / "cloud_agent_creds.py")'
cu = 'shutil.copy2(nguon_b1, goc / "ops" / "cloud_agent_creds.py")'
s = open(p, encoding="utf-8").read()
n = s.count(moi)
if n != 1:
    print(f"chuoi M1 xuat hien {n} lan (can dung 1)")
    sys.exit(1)
open(p, "w", encoding="utf-8").write(s.replace(moi, cu))
PY
  # Đột biến chỉ được đổi đúng một dòng của đúng tệp test, và dòng mới phải là câu copy2 của tao_ban.
  [ "$(git diff --numstat)" = "$(printf '1\t1\t%s' "$TEP")" ] || chet "dot bien doi nhieu hon mot dong: $(git diff --numstat | tr '\n' ' ')"
  them=$(git diff -U0 -- "$TEP" | grep '^+[^+]' | sed 's/^+[[:space:]]*//')
  [ "$them" = 'shutil.copy2(nguon_b1, goc / "ops" / "cloud_agent_creds.py")' ] || chet "dong them khong dung: $them"
fi
chmod "$MODE" "$NGUON" || chet "chmod $MODE that bai"
DOC=$(stat -c %a "$NGUON") || chet "khong doc duoc mode"
[ "$DOC" = "${MODE#0}" ] || chet "mode doc lai $DOC khac $MODE"
echo "uid=$(id -u) mode=$DOC che_do=$CHE_DO head=$(git rev-parse HEAD) dot_bien_copy2=${DOT_BIEN_COPY2:-0}"
if [ "$CHE_DO" = capsh ]; then
  command -v capsh >/dev/null || chet "khong co capsh"
  timeout 900 capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- -c "python3 $TEP"
else
  timeout 900 python3 "$TEP"
fi
RC=$?
echo "rc=$RC"
exit "$RC"
