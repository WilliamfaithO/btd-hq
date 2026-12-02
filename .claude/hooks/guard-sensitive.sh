#!/usr/bin/env bash
# PreToolUse hook (matcher: Edit|Write|MultiEdit|NotebookEdit).
# Any edit to a sensitive file stops and asks the founder first, from any department.
# Patterns live in scripts/sensitive-paths.txt (one glob per line, repo-relative).
input="$(cat)"
path="$(printf '%s' "$input" | jq -r '.tool_input.file_path // .tool_input.notebook_path // empty' 2>/dev/null)"
[ -z "$path" ] && exit 0

root="$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --show-toplevel 2>/dev/null)" || exit 0
list="$root/scripts/sensitive-paths.txt"
[ -f "$list" ] || exit 0

# Make the path repo-relative.
case "$path" in
  /*) abs="$path" ;;
  *)  abs="${CLAUDE_PROJECT_DIR:-$PWD}/$path" ;;
esac
abs="$(cd "$(dirname "$abs")" 2>/dev/null && pwd)/$(basename "$abs")"
rel="${abs#"$root"/}"
[ "$rel" = "$abs" ] && exit 0   # outside the repo: not ours to guard

while IFS= read -r pat; do
  pat="${pat%%#*}"; pat="$(echo "$pat" | sed 's/[[:space:]]*$//')"
  [ -z "$pat" ] && continue
  # shellcheck disable=SC2053
  if [[ "$rel" == $pat ]]; then
    jq -n --arg r "Sensitive file ($rel matches '$pat'). Founder approval needed before changing it." \
      '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",permissionDecisionReason:$r}}'
    exit 0
  fi
done < "$list"
exit 0
