#!/usr/bin/env bash
# Start a clean session in a Herdr agent and prove it is clean.
# Usage: clear-verify.sh <agent-name> <claude|codex>
# Exit: 0 clean · 1 not clean after 2 tries, blocked, or the command was refused (stop and look)
name="$1"; kind="$2"
[ -z "$name" ] || [ -z "$kind" ] && { echo "usage: clear-verify.sh <agent-name> <claude|codex>"; exit 64; }
blocked() { herdr agent get "$name" 2>/dev/null | grep -q '"agent_status":"blocked"'; }
for try in 1 2; do
  # Never type into an open approval or question dialog.
  blocked && { echo "NOT CLEAN: $name is blocked (a dialog is open)"; herdr agent read "$name" --source detection 2>/dev/null | tail -n 8; exit 1; }
  if [ "$kind" = "codex" ]; then
    out=$(MSYS_NO_PATHCONV=1 herdr agent prompt "$name" "/new" 2>&1) || { echo "NOT CLEAN: /new refused: $(echo "$out" | head -c 200)"; exit 1; }
    sleep 2
    blocked && { echo "NOT CLEAN: $name is blocked after /new"; exit 1; }
    herdr agent send-keys "$name" enter >/dev/null 2>&1; sleep 4
    pattern="Context 0% used"
  else
    out=$(MSYS_NO_PATHCONV=1 herdr agent prompt "$name" "/clear" 2>&1) || { echo "NOT CLEAN: /clear refused: $(echo "$out" | head -c 200)"; exit 1; }
    sleep 4
    pattern=" 0% ctx\|ctx (0%)"
  fi
  foot=$(herdr agent read "$name" --source detection 2>/dev/null | tail -n 4)
  if echo "$foot" | grep -q "$pattern"; then echo "CLEAN: $name"; echo "$foot" | tail -n 2; exit 0; fi
  # A suggestion or old text in the input box can swallow the command. Retry only when the
  # agent is idle; if it started working on the swallowed text, stop and let a person look.
  sleep 3
  if ! herdr agent get "$name" 2>/dev/null | grep -qE '"agent_status":"(idle|done)"'; then
    echo "NOT CLEAN: $name is busy (the command may have been taken as a prompt)"; echo "$foot"; exit 1
  fi
  herdr agent send-keys "$name" ctrl+u >/dev/null 2>&1; sleep 1
done
echo "NOT CLEAN: $name"; echo "$foot"; exit 1
