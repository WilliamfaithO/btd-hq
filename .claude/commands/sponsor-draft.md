---
description: "Draft a sponsor or funder message for a target in the tracker. Args: target name"
---

Draft outreach for `$ARGUMENTS` using the `sponsor-outreach` skill and the `revenue-lead` agent.

1. Find the target in `ops/sponsors/tracker.md`; if missing, add a row (status idea).
2. Check `context/claims-register.md`: use only safe claims. Cite attendance only as the founder's stated range.
3. Draft one primary email and a shorter WhatsApp version in the founder's voice, with one clear ask.
4. Run the `reviewer` agent on the draft and fix what it finds.
5. Save as a draft in the founder's Zoho mailbox if the connector is available; otherwise write it into `ops/sponsors/drafts/<target>.md` (no personal contact details).
6. Update the tracker row to `drafted` with next step "founder to send". Never send.
