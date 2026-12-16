#!/usr/bin/env bash
# PreToolUse hook (matcher: Bash). Early warning before `git commit` runs.
# The real enforcement is .githooks/pre-commit (run scripts/install-hooks.sh once per clone).
# Exit 2 blocks the tool call and shows stderr to Claude.
input="$(cat)"
cmd="$(printf '%s' "$input" | jq -r '.tool_input.command // empty' 2>/dev/null)"

case "$cmd" in
  *"git commit"*) ;;
  *) exit 0 ;;
esac

root="$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --show-toplevel 2>/dev/null)" || exit 0
cd "$root" || exit 0
[ -x scripts/pii-check.sh ] || exit 0

if ! out="$(scripts/pii-check.sh --changed 2>&1)"; then
  {
    echo "Commit blocked by the PII guard (working tree check):"
    echo "$out"
    echo "Fix: move personal data to data/ (gitignored). Do not bypass the guard."
  } >&2
  exit 2
fi
exit 0
