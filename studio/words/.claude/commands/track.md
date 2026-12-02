---
description: "Record work a human outside Claude is doing (who, what, due). Args: plain words, e.g. 'Chekwube is designing the BTD mark, first concepts by 15 Dec'"
---

Someone outside Claude is doing work for BTD. Record it so nothing is lost.

1. Parse `$ARGUMENTS` into: person, what they are doing, due date (Lagos time, write as "Mon 15 Dec 2026"), and which department it feeds. Ask one short question only if the person or the task is missing.
2. Add a row to the Airtable base "BTD Operations" (appnuNLcPl8I7AvwL), table Tasks (tblxdrWteZ5TUH5VL): Task = what, Owner = "External" (typecast on), Status = "In Progress", Due Date, Event if any, Notes = "Person: <name>. Dept: <dept>. Recorded <date> via /track." If the Airtable tools are not available in this session, say so and do steps 3 and 4 only.
3. Append one line to `ops/people-at-work.md` in the repo root: `YYYY-MM-DD | person | what | due | dept | status`. Names only, never phone numbers or emails (the PII guard blocks them).
4. If a due date exists, offer a calendar check-in on the team calendar the day after it.
