#!/usr/bin/env bash
# SessionStart hook: stdout becomes context for the session.
# Gives Claude the date in Lagos, the next event countdown, and open P0 items.
export TZ="Africa/Lagos"
start="${CLAUDE_PROJECT_DIR:-$PWD}"
root="$(git -C "$start" rev-parse --show-toplevel 2>/dev/null || echo "$start")"
cd "$root" 2>/dev/null || exit 0
dept="${start#"$root"}"; dept="${dept#/}"

today="$(date +%Y-%m-%d)"
if [ -n "$dept" ]; then
  echo "BTD department session: $dept. Today in Lagos: $(date '+%a %d %b %Y, %H:%M %Z')."
  open_briefs="$(grep -l '^status: *\(open\|in-progress\|waiting\)' "$start"/briefs/*.md 2>/dev/null | wc -l | tr -d ' ')"
  echo "Open briefs in $dept/briefs: $open_briefs. Last WORKLOG lines:"
  [ -f "$start/WORKLOG.md" ] && tail -3 "$start/WORKLOG.md" | sed 's/^/  /'
  echo "Company rules: $root/CLAUDE.md (loaded). Department rules: $dept/CLAUDE.md. Log finished work with /log; record outside humans with /track."
  exit 0
fi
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
