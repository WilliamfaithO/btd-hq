# data/

Everything in this folder except this file is gitignored on purpose.

Put here: contact exports, the CRM sheet download, volunteer form responses, recordings, raw transcripts that name individuals.

Why: these files hold other people's personal data (names, emails, phone numbers). The Nigeria Data Protection Act 2023 applies. Git history is permanent, so a leak cannot be undone.

Where the data of record lives:
- Contacts: Frontdesk export, the team Drive sheet "BTD CRM - contacts (cleaned 11 Nov 2026)", and later Supabase (`lab/community-intelligence/schema.sql`).
- Recordings and transcripts: team Drive.

In a Claude Code cloud session, files here do not persist unless you re-fetch them. Pull them again from Drive when needed, and write results (counts, summaries without personal details) back to `ops/` or `context/`.
