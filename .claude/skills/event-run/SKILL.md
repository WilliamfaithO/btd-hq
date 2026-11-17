---
name: event-run
description: "Run a BTD event end to end from T-21 to T+7 using the playbook template. Use when planning, checking readiness, or closing out an event."
---

# Run an event

Source of truth: `ops/events/<event>.md`, built from `ops/templates/event-playbook-template.md`.

1. **Readiness check.** Compute T-minus from today (Africa/Lagos). For each countdown row due so far, mark done (with proof), at risk, or overdue. Tier A rows without a written confirmation are RED.
2. **Numbers.** Ask for or fetch the Frontdesk ticket count; compare with the 25/50/80% checkpoints; recompute break-even with real costs. Never estimate sales.
3. **Fix the reds first.** For each RED row, prepare the exact message or action so the founder's decision is one word (venue hold, speaker reconfirmation, sponsor chase, switch notice).
4. **Volunteers.** Check that every Tier B owner replied with a tick and a time within 24 hours; reassign to backups if not.
5. **Messages.** Fill the message templates (section 8) for the next due rows. Drafts only.
6. **Day of.** Produce the run-of-show with real clock times, the packing list and the door list checklist.
7. **After.** Within four days: sponsor report, survey results, retro, ledger row, volunteer marks, next event started. Create content tasks with `post-event-content`.
8. Update the event file, `ops/log.md` and `context/open-questions.md`.
