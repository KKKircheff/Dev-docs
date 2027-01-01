#!/usr/bin/env bash
# Find the builder's plan by its content and copy it into the crew folder.
# Claude Code keeps plans in ~/.claude/plans/, shared by every session. The pane cannot be
# trusted for the path (the screen renders markdown, so "\." shows as "."), and "newest file"
# can be another session's plan. The builder brief makes the plan's first line
# "Task: <absolute task path>"; this script picks the newest plan whose Task: value is
# exactly this task file (compared as a normalised absolute path).
# Usage: find-plan.sh <task-path> <dest-plan-file>   (a relative task path is made absolute)
# Exit: 0 copied · 1 no plan names this task (ask the builder to fix its Task: line)
task="$1"; dest="$2"
[ -z "$task" ] || [ -z "$dest" ] && { echo "usage: find-plan.sh <task-path> <dest-plan-file>"; exit 64; }
# Plans live in the builder account's config dir: ~/.claude/plans or, for a claude1 builder
# (CLAUDE_CONFIG_DIR=~/.claude-second), ~/.claude-second/plans. CREW_PLANS_DIR overrides both.
dirs="${CREW_PLANS_DIR:-$HOME/.claude/plans $HOME/.claude-second/plans}"
dir="$dirs"

# Normalise: "\" → "/", no backticks/bold, "/c/x" → "c:/x", "/./" → "/", lower case, trimmed.
norm() { sed -E -e 's#\\#/#g' -e 's/[`*]//g' -e 's#^[[:space:]]+|[[:space:]]+$##g' \
  -e 's#^/([A-Za-z])/#\1:/#' -e 's#/\./#/#g' -e 's#/+#/#g' | tr 'A-Z' 'a-z'; }
case "$task" in /*|[A-Za-z]:*) abs="$task" ;; *) abs="$(pwd -W 2>/dev/null || pwd)/${task#./}" ;; esac
key=$(printf '%s\n' "$abs" | norm)

plan=""
while IFS= read -r f; do
  # The value after the first "Task:" in the first 5 lines, normalised, must equal the key.
  val=$(head -n 5 "$f" | sed -e 's/[`*]//g' | grep -m1 -E '^[[:space:]]*Task:' | sed -E 's/^[[:space:]]*Task:[[:space:]]*//' | norm)
  # A relative Task: value is read against the current folder (the project root).
  case "$val" in ""|[a-z]:*) ;; *) val=$(printf '%s\n' "$(pwd -W 2>/dev/null || pwd)/${val#./}" | norm) ;; esac
  [ -n "$val" ] && [ "$val" = "$key" ] && { plan="$f"; break; }
done < <(for d in $dirs; do ls "$d"/*.md 2>/dev/null; done | xargs -r ls -t 2>/dev/null)
[ -z "$plan" ] && { echo "NO PLAN: no file in $dir has 'Task: $abs' in its first lines"; exit 1; }
cp "$plan" "$dest" || exit 1
echo "PLAN: $plan -> $dest ($(wc -l < "$dest" | tr -d ' ') lines)"
