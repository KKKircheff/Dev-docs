#!/usr/bin/env bash
# Protect the user's unstaged work around a build.
# Usage: tree-check.sh files  <plan-file> <files-list>      pull the plan's FILES: list out
#        tree-check.sh before <snapshot-file>
#        tree-check.sh after  <snapshot-file> <files-list>
#   snapshot-file  per-file content hashes of every changed or untracked file before the build
#   files-list     the plan's files, one repo path per line (a line ending in "/" = a folder)
# "after" flags files that changed during the build but are not on the plan list, and the index.
# Exit: 0 clean · 1 index not empty or a file changed off the plan (stop, tell the user)
#       · 64 usage error, empty files-list, bad snapshot, or a git error (stop and look)
set -o pipefail
mode="$1"; snap="$2"; list="$3"
header="# tree-check snapshot v1"
fail() { echo "ERROR: $*"; exit 64; }

# One clean path per line: no bullets, backticks, bold, CR, "./" or surrounding spaces.
clean_paths() { sed -E 's/\r$//; s/[`*]//g; s/^[[:space:]]*([-+][[:space:]]+|[0-9]+\.[[:space:]]+)?//; s/[[:space:]]+$//; s#^\./##' | grep -v '^$'; }

if [ "$mode" = "files" ]; then
  [ -f "$snap" ] && [ -n "$list" ] || { echo "usage: tree-check.sh files <plan-file> <files-list>"; exit 64; }
  # The block after the last "FILES:" heading (bold or indented is fine) up to a blank line.
  awk '{ l = $0; gsub(/[*`#\r]/, "", l) }
    l ~ /^[[:space:]]*FILES:[[:space:]]*$/ { buf = ""; f = 1; next }
    f && l !~ /[^[:space:]]/ { f = 0 }
    f { buf = buf $0 "\n" }
    END { printf "%s", buf }' "$snap" | clean_paths > "$list"
  n=$(wc -l < "$list" | tr -d ' ')
  [ "$n" -gt 0 ] || { echo "EMPTY: no FILES: list in $snap"; exit 64; }
  echo "FILES: $n paths -> $list"; cat "$list"; exit 0
fi
case "$mode" in before|after) ;; *) echo "usage: tree-check.sh files|before|after ..."; exit 64 ;; esac
[ -z "$snap" ] && { echo "usage: tree-check.sh before|after <snapshot-file> [files-list]"; exit 64; }
if [ "$mode" = "after" ]; then
  [ -f "$list" ] || fail "missing files-list: $list"
  [ -n "$(clean_paths < "$list")" ] || fail "empty files-list: $list"
  [ "$(head -n 1 "$snap" 2>/dev/null)" = "$header" ] || fail "no valid snapshot: $snap (run 'before' first)"
fi
case "$snap" in /*|[A-Za-z]:*) ;; *) snap="$PWD/$snap" ;; esac
case "$list" in ""|/*|[A-Za-z]:*) ;; *) list="$PWD/$list" ;; esac
top=$(git rev-parse --show-toplevel) || fail "not inside a git repo"
cd "$top" || fail "cannot cd to $top"

# Header, then one line per changed or untracked file: <hash or DELETED><TAB><path>
hashes() {
  echo "$header"
  git status --porcelain=v1 -z -uall | while IFS= read -r -d '' rec; do
    xy="${rec:0:2}"; p="${rec:3}"
    case "$xy" in R*|C*|?R|?C) IFS= read -r -d '' _ ;; esac   # skip the rename source
    if [ -f "$p" ]; then h=$(git hash-object -- "$p") || exit 1; printf '%s\t%s\n' "$h" "$p"
    else printf 'DELETED\t%s\n' "$p"; fi
  done | sort -k2
}
# Snapshot rows without the header. No rows (a clean tree) is fine: grep exit 1; 2 = error.
rows() { grep -v '^#' "$1"; [ $? -le 1 ]; }

index=$(git diff --cached --name-only) || fail "cannot read the index"
if [ "$mode" = "before" ]; then
  hashes > "$snap" || { rm -f "$snap"; fail "snapshot failed (git status or hash-object)"; }
  echo "SNAPSHOT: $(rows "$snap" | wc -l | tr -d ' ') changed/untracked files -> $snap"
  if [ -n "$index" ]; then echo "INDEX NOT EMPTY:"; echo "$index"; exit 1; fi
  echo "INDEX: empty"; exit 0
fi

now=$(mktemp) || fail "mktemp failed"
hashes > "$now" || { rm -f "$now"; fail "second snapshot failed (git status or hash-object)"; }
on_plan() {
  local f="$1" l
  while IFS= read -r l; do
    case "$l" in */) [ "${f#"$l"}" != "$f" ] && return 0 ;; *) [ "$f" = "$l" ] && return 0 ;; esac
  done < <(clean_paths < "$list")
  return 1
}
snap_rows=$(rows "$snap") || { rm -f "$now"; fail "cannot read $snap"; }
now_rows=$(rows "$now") || { rm -f "$now"; fail "cannot read the second snapshot"; }
rm -f "$now"
# Load both snapshots into maps; every row must be <hash><TAB><path>.
declare -A B A
load() {
  local -n m="$1"; local h p
  while IFS=$'\t' read -r h p; do
    [ -z "$h$p" ] && continue
    [ -n "$h" ] && [ -n "$p" ] || fail "bad snapshot row: '$h' '$p'"
    m["$p"]="$h"
  done <<< "$2"
}
load B "$snap_rows"; load A "$now_rows"
bad=0; ok=0
# A path missing from a snapshot is at its HEAD state (CLEAN).
while IFS= read -r p; do
  [ -z "$p" ] && continue
  b="${B[$p]:-CLEAN}"; a="${A[$p]:-CLEAN}"
  [ "$a" = "$b" ] && continue
  if on_plan "$p"; then ok=$((ok + 1)); else echo "OFF-PLAN CHANGE: $p ($b -> $a)"; bad=1; fi
done < <(printf '%s\n' "${!B[@]}" "${!A[@]}" | sort -u)
echo "ON-PLAN CHANGED: $ok files"
if [ -n "$index" ]; then echo "INDEX NOT EMPTY:"; echo "$index"; bad=1; else echo "INDEX: empty"; fi
exit "$bad"
