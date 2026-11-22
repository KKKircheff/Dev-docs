#!/usr/bin/env bash
# Cycle a Claude Code agent's permission mode until the footer shows the target.
# Usage: set-mode.sh <agent-name> "<footer text>"   e.g. "plan mode on", "auto mode on"
# Exit: 0 reached · 1 not reached after 6 presses
name="$1"; target="$2"
[ -z "$name" ] || [ -z "$target" ] && { echo "usage: set-mode.sh <agent-name> \"plan mode on\""; exit 64; }
for i in 0 1 2 3 4 5 6; do
  foot=$(herdr agent read "$name" --source detection 2>/dev/null | tail -n 2)
  if echo "$foot" | grep -qi "$target"; then echo "MODE OK: $target"; echo "$foot"; exit 0; fi
  [ "$i" -lt 6 ] && { herdr agent send-keys "$name" shift+tab >/dev/null 2>&1; sleep 1; }
done
echo "MODE NOT REACHED: $target"; echo "$foot"; exit 1
