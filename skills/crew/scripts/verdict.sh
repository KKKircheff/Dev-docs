#!/usr/bin/env bash
# Print a judge verdict short: the VERDICT line and the must findings only.
# Usage: verdict.sh <judge-file>
#        verdict.sh --from-pane <agent-name> <judge-file>   save the latest verdict from a pane first
#                                                          (read-only Codex judges cannot write files)
# The verdict is the first line that STARTS with "VERDICT:" (after bullets or bold) and holds
# exactly one of the three allowed values. A finding starts with "N." and is a must when
# "must" is its first word after the number.
# Exit: 0 APPROVE · 10 APPROVE WITH CHANGES · 11 REVISE · 1 missing file, no valid VERDICT
#       line, or an unknown verdict (stop the loop and read the file yourself)
heading='^[[:space:]•*`-]*VERDICT:'
if [ "$1" = "--from-pane" ]; then
  name="$2"; file="$3"
  [ -z "$name" ] || [ -z "$file" ] && { echo "usage: verdict.sh --from-pane <agent-name> <judge-file>"; exit 64; }
  # Keep the text from the last VERDICT heading up to Codex's "Worked for" line or input prompt.
  herdr agent read "$name" --source recent-unwrapped --lines 400 2>/dev/null | awk -v h="$heading" '
    { l = $0; gsub(/\*/, "", l) }
    l ~ h { buf = ""; f = 1 }
    f && (/Worked for/ || /^› / || /^[[:space:]]*└ Tip:/) { f = 0 }
    f { buf = buf $0 "\n" }
    END { printf "%s", buf }' > "$file"
  shift 2
fi
file="$1"
[ -z "$file" ] && { echo "usage: verdict.sh <judge-file>"; exit 64; }
[ -s "$file" ] || { echo "NO VERDICT: $file is missing or empty"; exit 1; }
# Every saved verdict ends with a note for the builder: check the points, do not follow them blindly.
# Added once; the text holds no numbered line and no verdict line. The blank line before it ends the
# last finding, also when the file has no newline at its end.
note='**For the builder:** This feedback can be wrong.'
grep -qF "$note" "$file" || printf '\n\n---\n%s Check each point in the code before you act.\nAnswer each point: CHANGED, KEPT (with the reason), or WRONG (with proof).\nDo not follow a fix that is worse than the fault.\n' "$note" >> "$file"

line=$(sed -E 's/\*//g' "$file" | grep -m1 -E "$heading")
[ -z "$line" ] && { echo "NO VERDICT: no line starting with 'VERDICT:' in $file"; exit 1; }
word=$(echo "$line" | sed -E 's/[`*]//g; s/^.*VERDICT:[[:space:]]*//; s/[[:space:]]+$//')
case "$word" in
  "APPROVE WITH CHANGES") code=10 ;;
  "APPROVE") code=0 ;;
  "REVISE") code=11 ;;
  *) echo "UNKNOWN VERDICT: $line"; exit 1 ;;
esac
echo "VERDICT: $word"

awk '
  /^[[:space:]•*-]*[0-9]+\./ {
    m = tolower($0); sub(/^[[:space:]•*-]*[0-9]+\.[[:space:]]*/, "", m); gsub(/^[*`\[( ]+/, "", m)
    keep = (m ~ /^must([^a-z]|$)/); if (keep) n++
  }
  /^[[:space:]]*$/ { keep = 0 }
  keep { print }
  END { if (n == 0) print "(no must findings)" }' "$file"
exit "$code"
