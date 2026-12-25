#!/usr/bin/env bash
# Chạy các ca fileguard và bridge với một Node khởi động chậm và trả lời chậm (Linux).
#   node-cham.sh <tệp test dkmt_hostd-…> <giây trễ lúc khởi động> <mili giây trễ mỗi câu trả lời>
set -euo pipefail
tam="$(mktemp -d)"
printf '#!/bin/bash\nsleep %q\nexec %q "$@"\n' "$2" "$(readlink -f "$(command -v node)")" >"$tam/node"
chmod +x "$tam/node"
cat >"$tam/tre.js" <<'JS'
const l = console.log;
console.log = (...a) => { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, +process.env.TRE); l(...a); };
JS
PATH="$tam:$PATH" TRE="$3" NODE_OPTIONS="--require $tam/tre.js" "$1" fileguard:: bridge::
