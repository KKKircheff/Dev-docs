#!/usr/bin/env bash
# Send one prompt to a crew agent in one call: clear + verify, set the mode, prompt, confirm.
# Usage: send-step.sh [--keep] <agent-name> <claude|codex> <mode-footer|-> <prompt text>
#   --keep       keep the session (revision rounds, re-checks); no clear
#   mode-footer  footer text to reach first, e.g. "plan mode on"; "-" = leave the mode alone
# Prints the footer line before the clear (log its ctx % in state.md).
# Exit: 0 sent and accepted · 1 clear failed · 5 mode not reached · 6 prompt failed or not
#       accepted · 7 blocked (an approval or question is open: look before you answer)
S="$(cd "$(dirname "$0")" && pwd)"
keep=0; [ "$1" = "--keep" ] && { keep=1; shift; }
name="$1"; kind="$2"; mode="$3"; text="$4"
[ -z "$name" ] || [ -z "$kind" ] || [ -z "$mode" ] || [ -z "$text" ] && {
  echo "usage: send-step.sh [--keep] <agent-name> <claude|codex> <mode-footer|-> <prompt text>"; exit 64; }
export MSYS_NO_PATHCONV=1

field() { herdr agent get "$name" 2>/dev/null | grep -oE "\"$1\":\"?[a-z0-9]+" | head -n 1 | sed -E 's/.*:"?//'; }
show() { herdr agent read "$name" --source detection 2>/dev/null | tail -n "$1"; }

echo "BEFORE: $(herdr agent read "$name" --source detection 2>/dev/null | grep -E 'ctx|Context' | tail -n 1)"
[ "$(field agent_status)" = "blocked" ] && { echo "BLOCKED: $name asks a question or an approval"; show 12; exit 7; }
if [ "$keep" = 0 ]; then
  bash "$S/clear-verify.sh" "$name" "$kind" || exit 1
fi
if [ "$mode" != "-" ]; then
  bash "$S/set-mode.sh" "$name" "$mode" >/dev/null || { echo "MODE NOT REACHED: $mode"; exit 5; }
fi
[ "$(field agent_status)" = "blocked" ] && { echo "BLOCKED: $name asks a question or an approval"; show 12; exit 7; }

seq0=$(field state_change_seq)
if ! out=$(herdr agent prompt "$name" "$text" 2>&1); then
  if echo "$out" | grep -q agent_blocked; then echo "BLOCKED: $name asks a question or an approval"; show 12; exit 7; fi
  echo "PROMPT FAILED: $name"; echo "$out" | head -c 400; echo; exit 6
fi
# Codex keeps long prompts in its input box: press enter again (only after a sent prompt).
[ "$kind" = "codex" ] && { sleep 3; herdr agent send-keys "$name" enter >/dev/null 2>&1; }
sleep 4
st=$(field agent_status); seq1=$(field state_change_seq)
case "$st" in
  blocked) echo "BLOCKED: $name asks a question or an approval"; show 12; exit 7 ;;
  working) echo "SENT: $name is working" ;;
  idle|done)
    # Accepted only if the state changed since the prompt (a very short answer is already done).
    if [ -n "$seq0" ] && [ -n "$seq1" ] && [ "$seq1" != "$seq0" ]; then echo "SENT: $name is $st (already answered)"
    else echo "NOT ACCEPTED: $name is $st and its state did not change"; show 6; exit 6; fi ;;
  *) echo "NOT ACCEPTED: $name is ${st:-unknown} after the prompt"; show 6; exit 6 ;;
esac
