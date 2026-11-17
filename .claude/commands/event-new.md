---
description: "Create a new event file from the playbook template. Args: date (YYYY-MM-DD), speaker, short slug"
---

Create a new event from `$ARGUMENTS` (date, speaker, slug; ask once if any is missing).

1. Copy `ops/templates/event-playbook-template.md` to `ops/events/<date>-<slug>.md`.
2. Add front matter at the top with `event:`, `date:` (YYYY-MM-DD), `status: upcoming`, `speaker:`.
3. Fill the brief (section 2) with everything already known; mark unknowns "open".
4. Compute the countdown dates (T-21 to T+7) from the event date and replace the T labels with real dates, with weekday.
5. Propose calendar milestones for the Tier A rows (create them in Google Calendar only if the founder said calendar writes are fine; otherwise list them).
6. Draft the first messages: venue hold, speaker logistics, three sponsor messages. Drafts only.
7. Append to `ops/log.md` and add any open questions to `context/open-questions.md`.
