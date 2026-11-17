#!/usr/bin/env bash
# SessionStart hook: stdout becomes context for the session.
# Gives Claude the date in Lagos, the next event countdown, and open P0 items.
export TZ="Africa/Lagos"
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0

today="$(date +%Y-%m-%d)"
echo "BTD HQ session start. Today in Lagos: $(date '+%a %d %b %Y, %H:%M %Z')."

next_file=""; next_date=""
for f in ops/events/*.md; do
  [ -f "$f" ] || continue
  d="$(grep -m1 '^date:' "$f" | sed 's/^date:[[:space:]]*//; s/[[:space:]]*$//')"
  s="$(grep -m1 '^status:' "$f" | sed 's/^status:[[:space:]]*//; s/[[:space:]]*$//')"
  [ "$s" = "upcoming" ] || continue
  [ -n "$d" ] || continue
  if [ "$d" \> "$today" ] || [ "$d" = "$today" ]; then
    if [ -z "$next_date" ] || [ "$d" \< "$next_date" ]; then next_date="$d"; next_file="$f"; fi
  fi
done

if [ -n "$next_file" ]; then
  days=$(( ( $(date -d "$next_date" +%s) - $(date -d "$today" +%s) ) / 86400 ))
  echo "Next event: $next_file on $next_date (T-$days). Read it before doing event work."
else
  echo "No upcoming event file in ops/events/. Create one with /event-new."
fi

if [ -f context/open-questions.md ]; then
  n="$(grep -c '^- \[P0\]' context/open-questions.md)"
  echo "Open P0 questions in context/open-questions.md: $n"
  grep '^- \[P0\]' context/open-questions.md | head -5 | sed 's/^/  /'
fi

echo "Start with /status. Rules and map: CLAUDE.md. Log meaningful work in ops/log.md."
exit 0
