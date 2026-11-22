#!/usr/bin/env bash
# Wait until a Herdr agent is really done.
# Done = status idle/done AND a readable footer with no "shell" in its last 3 lines, on two
# checks 10 s apart. Uses `herdr agent wait` (event-based). It can return early while
# background shells run, so the footer check stays. Falls back to a 20 s poll when it errors.
# Usage: wait-idle.sh <agent-name> [timeout-minutes=120]
# Prints: FIRST-IDLE <time> when idle is first seen, DONE <time> when confirmed.
# Exit: 0 done · 2 blocked (a question or approval is open) · 3 agent not found (renamed?) · 4 timeout
name="$1"; tmin="${2:-120}"
[ -z "$name" ] && { echo "usage: wait-idle.sh <agent-name> [timeout-minutes]"; exit 64; }
deadline=$(( $(date +%s) + tmin * 60 )); first=""

left() { echo $(( deadline - $(date +%s) )); }
timeout_exit() { echo "TIMEOUT: $name not done after $tmin min"; exit 4; }
# Sleep, but never past the deadline.
nap() { local r; r=$(left); [ "$r" -le 0 ] && timeout_exit; [ "$1" -lt "$r" ] && r="$1"; sleep "$r"; }

status_of() {
  local json; json=$(herdr agent get "$name" 2>&1)
  if echo "$json" | grep -q agent_not_found; then echo notfound; return; fi
  printf '%s' "$json" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{try{console.log(JSON.parse(s).result.agent.agent_status)}catch(e){console.log("unknown")}})'
}

# Exits the script on blocked / not found. Returns 0 only when idle/done with a valid footer.
check() {
  local st foot; st=$(status_of)
  case "$st" in
    notfound) echo "NOT FOUND: $name (run: herdr agent list, then herdr agent rename <pane> $name)"; exit 3 ;;
    blocked) echo "BLOCKED: $name waits for an answer"; herdr agent read "$name" --source detection 2>/dev/null | tail -n 15; exit 2 ;;
    idle|done) ;;
    *) return 1 ;;
  esac
  foot=$(herdr agent read "$name" --source detection 2>/dev/null) || return 1
  foot=$(printf '%s\n' "$foot" | grep -v '^[[:space:]]*$' | tail -n 3)
  [ -n "$foot" ] || return 1          # an empty or failed read proves nothing
  ! echo "$foot" | grep -qi "shell"
}

while true; do
  [ "$(left)" -le 0 ] && timeout_exit
  if ! herdr agent wait "$name" --timeout $(( $(left) * 1000 )) >/dev/null 2>&1; then
    nap 20   # agent wait failed or timed out: plain poll
  fi
  [ "$(left)" -le 0 ] && timeout_exit
  if check; then
    [ -z "$first" ] && { first=$(date +%H:%M:%S); echo "FIRST-IDLE $first"; }
    [ "$(left)" -lt 10 ] && timeout_exit   # no time left for a full 10 s confirmation
    sleep 10
    if check; then
      [ "$(left)" -le 0 ] && timeout_exit   # confirmed, but only after the deadline
      echo "DONE $(date +%H:%M:%S) $name (first seen idle $first)"; exit 0
    fi
    first=""   # it resumed work: the first idle was not the end
  else
    nap 15     # busy, or shells still run: avoid a busy loop when agent wait returns at once
  fi
done
