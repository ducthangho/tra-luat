#!/bin/bash
# Một lượt Claude Code qua Common Launch cho wp1765. Đối số: LOAI(soan|review|thicong) WS HEAD REF PROMPT PROMPT_SHA RUN_ROOT NAME MODEL ADD_DIR PHUT
# Mọi dòng NHAT_KY ghi UTC và rc. Dừng (rc khác 0) nếu ghi trust hay đọc lại môi trường không đạt.
# v2: trap EXIT gỡ trust kể cả khi bị dừng; launcher.py chạy từ checkout B0 riêng (LCH), không từ $WS.
set -u
LOAI=$1 WS=$2 HEAD=$3 REF=$4 PROMPT=$5 PSHA=$6 RR=$7 NAME=$8 MODEL=$9 ADD=${10} PHUT=${11}
R=$(cd "$(dirname "$0")" && pwd); TL=/home/user/tra-luat/scripts/tl.py; CL=/opt/claude-code/bin/claude
LCH=/tmp/claude-0/s/348471248706/scratchpad/b0-launcher/.claude/dev/launcher.py
GO="env -u ANTHROPIC_API_KEY -u TL_ANTHROPIC_API_KEY python3 $TL agent-creds-exec --claude -- env -u ANTHROPIC_BASE_URL -u ANTHROPIC_API_KEY -u TL_ANTHROPIC_API_KEY PYTHONDONTWRITEBYTECODE=1"
SET="{\"disableAllHooks\":false,\"hooks\":{\"PreToolUse\":[{\"matcher\":\"Bash\",\"hooks\":[{\"type\":\"command\",\"command\":\"python3 $WS/.claude/hooks/pretooluse_guard.py\"}]}]}}"
case $LOAI in
  soan)    TOOLS=(--permission-mode acceptEdits --allowedTools Read Write Edit Glob Grep --disallowedTools Bash WebFetch WebSearch NotebookEdit) ;;
  review)  TOOLS=(--allowedTools Read Grep Glob Bash --disallowedTools Write Edit NotebookEdit WebFetch WebSearch) ;;
  thicong) TOOLS=(--permission-mode acceptEdits --allowedTools Read Write Edit Glob Grep Bash --disallowedTools WebFetch WebSearch) ;;
  *) echo "LOAI sai"; exit 2 ;;
esac
nk(){ echo "NHAT_KY $(date -u +%FT%TZ) $*"; }
go_trust(){ nk trust-go; python3 -I "$R/trust2.py" go "$WS"; nk trust-go-rc=$?; }
trap go_trust EXIT
nk trust-ghi; python3 -I "$R/trust2.py" ghi "$WS"; rc=$?; nk trust-ghi-rc=$rc; [ $rc = 0 ] || exit 3
nk env-con; $GO python3 -I "$R/kiem_env.py"; rc=$?; nk env-con-rc=$rc
nk auth-status; $GO $CL auth status 2>&1 | grep -E '"(authMethod|apiProvider|loggedIn)"'; nk auth-status-rc=${PIPESTATUS[0]}
cd "$WS" && PYTHONDONTWRITEBYTECODE=1 python3 -B "$LCH" run --workspace "$WS" --expected-repo ducthangho/tra-luat \
  --expected-root-commit 394e93468fc8d84ec20938e6df8fb7ab72b2cc37 --expected-head "$HEAD" --expected-ref "$REF" --require-clean \
  --prompt-file "$PROMPT" --expected-prompt-sha256 "$PSHA" --deadline-utc "$(date -u -d "+$PHUT min" +%Y-%m-%dT%H:%M:%SZ)" \
  --run-root "$RR" --name "$NAME" --chup-workspace --agent claude --json -- \
  $GO $CL -p --model "$MODEL" --output-format json --setting-sources user --settings "$SET" --strict-mcp-config --add-dir "$ADD" "${TOOLS[@]}" -- "$(cat "$PROMPT")" > "$RR.launch.out" 2> "$RR.launch.err"
LRC=$?; nk launcher-rc=$LRC
exit $LRC
