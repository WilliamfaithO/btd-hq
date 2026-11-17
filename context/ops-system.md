# Operating system v1

Designed 11 Nov 2026, status checked 13 Nov. Re-verify scheduled-task status before relying on it.

## Four stores, one job each

1. **Frontdesk (PartyVerse):** tickets, payments, website sign-ups. Source of truth for who paid.
2. **Google Sheet CRM (team Drive):** every person, segment, status, last touch. Refreshed from a Frontdesk export. Contains personal data: it lives in Drive, never in git.
3. **Claude Docs and this repo:** playbooks, plans, scripts, reports, code. Repo is canonical for what Claude Code touches.
4. **Team Google Calendar:** every dated milestone.

## Five loops

| Loop | Cadence | Status (13 Nov) |
| --- | --- | --- |
| Daily digest: inboxes, calendar, ticket page, what is due | 7:43 AM Lagos daily | Blocked twice on 11 Nov by an approval check |
| Monday plan | 8:17 AM Lagos Mondays | Blocked the same way |
| Friday review | 4:47 PM Lagos Fridays | Running; first run 13 Nov |
| Event loop: copy template at T-21, generate checklist, calendar, message pack | Per event | Template v1 exists (`ops/templates/`) |
| Relationship loop: every new contact gets a row, a first message within 48 hours, a next-touch date | Continuous | Manual |

## Hands (what Claude can and cannot touch)

- Email: Claude drafts in the founder's Zoho company mailbox and sends only on his word.
- Calendar, Drive, Docs: Claude writes directly.
- Social and WhatsApp: no connector. Claude writes, a person pastes. A scheduler (Typefully, Windsor.ai) would close the gap.
- Tickets: no connector. The founder exports from Frontdesk, or Claude reads it through a browser.
- Code and infra: this repo, Vercel, Supabase (connectors exist; no Vercel team and no Supabase project yet).

## Reliability tiers (from the playbook template)

- Tier A: if it fails, the event fails (door, sound, venue, speaker). Never rests on a volunteer alone.
- Tier B: important, recoverable (design, social, hospitality). Volunteer plus a named backup.
- Tier C: nice to have.

## Drafts waiting (as of 11 Nov; verify before use)

- Invitation draft for the emailable contacts: the blast went out 12 Nov in 5 batches (confirmed 13 Nov).
- Cask and Crate sponsor email: still an unsent draft. Per the founder, make it a general sponsor email with the one-pager attached.
