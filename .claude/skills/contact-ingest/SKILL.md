---
name: contact-ingest
description: "Clean and ingest a contact export (Frontdesk, forms, Canex) into the CRM safely. Use when new contact lists arrive. Personal data never goes into git."
---

# Contact ingest

1. Work only in `data/` (gitignored) or the Drive sheet. Never put rows in a tracked file.
2. Normalise: trim, lowercase emails, standardise Nigerian phone numbers to +234 format, dedupe on email then phone.
3. Apply the suppression list first: anyone who asked to be removed is excluded everywhere, permanently.
4. Tag source, segment and date added; set Email_OK only where the person signed up or consented.
5. Flag bounces, role addresses and suspected typos; do not guess corrections silently.
6. Output counts only into `context/` or `ops/` (for example "185 rows, 164 emailable"), with no names or contact details.
7. Note each new person's consent basis. If unclear, mark "no outreach" until the founder decides.
8. Log the ingest in `ops/log.md`.
