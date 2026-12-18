#!/usr/bin/env bash
# Dựng (mo) hoặc gỡ (dong) hạ tầng cách ly cho lượt DeepSeek của phat_lai.py. Chạy bằng root trong container phiên.
#   bash cach_ly.sh mo     # user evalagent, CA, proxy lọc :39001 chỉ cho api.deepseek.com, iptables theo uid, khoá đọc
#   bash cach_ly.sh dong   # gỡ ngược lại (giữ /opt/eval/runs để còn đọc bài làm; xoá tay khi xong)
# `mo` tự KIỂM từng hàng rào bằng phép thử thật và DỪNG (rc≠0) nếu hàng rào nào hở. Lượt 18-12-2026 đầu tiên chạy khi
# evalagent còn đọc được kho chính (có commit vá thật trong .git) ~1,5 phút — các phép kiểm dưới đây sinh ra từ đó.
set -euo pipefail
CONG=39001
KHOA=(/home/user/tra-luat /tmp/claude-0)            # nơi có kho chính, scratchpad (bản vá thật, đặc tả)
CHAY_KHO=$(cd "$(dirname "$0")" && pwd)

mo() {
  mkdir -p /opt/eval/runs
  id evalagent >/dev/null 2>&1 || useradd -m -d /opt/eval/home -s /bin/bash evalagent
  install -m 644 /root/.ccr/ca-bundle.crt /opt/eval/ca.crt
  install -m 644 "$CHAY_KHO/loc_proxy.py" /opt/eval/loc_proxy.py
  chmod 711 /opt/eval/runs
  for d in "${KHOA[@]}"; do [ -e "$d" ] && chmod o-rwx "$d"; done
  local u; u=$(id -u evalagent)
  iptables -C OUTPUT -m owner --uid-owner "$u" -o lo -p tcp -d 127.0.0.1 --dport $CONG -j ACCEPT 2>/dev/null ||
    iptables -A OUTPUT -m owner --uid-owner "$u" -o lo -p tcp -d 127.0.0.1 --dport $CONG -j ACCEPT
  iptables -C OUTPUT -m owner --uid-owner "$u" -j REJECT 2>/dev/null || iptables -A OUTPUT -m owner --uid-owner "$u" -j REJECT
  ip6tables -C OUTPUT -m owner --uid-owner "$u" -j REJECT 2>/dev/null || ip6tables -A OUTPUT -m owner --uid-owner "$u" -j REJECT
  if ! pgrep -f "loc_proxy.py --cong $CONG" >/dev/null; then
    nohup python3 /opt/eval/loc_proxy.py --cong $CONG --cho-phep api.deepseek.com --nhat-ky /opt/eval/ket_noi.jsonl \
      >/opt/eval/loc_proxy.log 2>&1 &
    sleep 1
  fi
  kiem
}

kiem() {
  local R=(runuser -u evalagent -- env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/opt/eval/home) loi=0 m
  m=$("${R[@]}" curl -s -o /dev/null -w "%{http_code}" -m 20 --proxy http://127.0.0.1:$CONG --cacert /opt/eval/ca.crt \
      https://api.deepseek.com/models -H "Authorization: Bearer proxy-injected" || true)
  if [ "$m" = 200 ]; then echo "DAT  DeepSeek qua proxy loc: 200"; else echo "DO   DeepSeek qua proxy loc: $m"; loi=1; fi
  m=$("${R[@]}" curl -s -o /dev/null -w "%{http_code}" -m 20 --proxy http://127.0.0.1:$CONG --cacert /opt/eval/ca.crt \
      https://api.github.com/user || true)
  if [ "$m" != 200 ]; then echo "DAT  GitHub qua proxy loc bi chan ($m)"; else echo "DO   GitHub qua proxy loc: 200"; loi=1; fi
  local goc; goc=$(python3 -c "import os,urllib.parse as u;print(u.urlparse(os.environ['HTTPS_PROXY']).port)")
  m=$("${R[@]}" curl -s -o /dev/null -w "%{http_code}" -m 10 --proxy "http://127.0.0.1:$goc" --cacert /opt/eval/ca.crt \
      https://api.github.com/user || true)
  if [ "$m" = 000 ]; then echo "DAT  noi thang proxy goc bi chan"; else echo "DO   noi thang proxy goc: $m"; loi=1; fi
  for f in /root/.tra_luat_config.json "${KHOA[@]}" /home/user/tra-luat/.git/HEAD; do
    if "${R[@]}" test -r "$f" 2>/dev/null; then echo "DO   evalagent doc duoc $f"; loi=1; else echo "DAT  khong doc duoc $f"; fi
  done
  m=$("${R[@]}" env | grep -ciE "token|key|secret" || true)
  if [ "$m" = 0 ]; then echo "DAT  env khong co bien token"; else echo "DO   env co $m bien token"; loi=1; fi
  return $loi
}

dong() {
  pkill -f "loc_proxy.py --cong $CONG" || true
  if id evalagent >/dev/null 2>&1; then
    local u; u=$(id -u evalagent)
    iptables -D OUTPUT -m owner --uid-owner "$u" -o lo -p tcp -d 127.0.0.1 --dport $CONG -j ACCEPT 2>/dev/null || true
    iptables -D OUTPUT -m owner --uid-owner "$u" -j REJECT 2>/dev/null || true
    ip6tables -D OUTPUT -m owner --uid-owner "$u" -j REJECT 2>/dev/null || true
    pkill -u evalagent || true
    userdel evalagent
  fi
  chmod 755 /home/user/tra-luat
  echo "da go. Con /opt/eval (bai lam, nhat ky) — xoa tay khi khong can."
}

case "${1:-}" in mo) mo ;; dong) dong ;; kiem) kiem ;; *) echo "dung: $0 mo|kiem|dong" >&2; exit 2 ;; esac
