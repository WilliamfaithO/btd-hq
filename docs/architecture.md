# Architecture

## Principle

Start with files and forms; add systems only when they earn or save money. Every system has one job and one owner. Personal data lives in as few places as possible.

## Today

| Concern | System |
| --- | --- |
| Tickets and sign-ups | Frontdesk (PartyVerse) |
| People and CRM | Google Sheet in team Drive |
| Strategy, plans, code | This repo |
| Playbooks and reports | Claude Docs (long form), repo `ops/` (working copy) |
| Calendar | Team Google Calendar |
| Email | Zoho (founder), team Gmail |
| Operations assistant | Claude: Project on claude.ai, and Claude Code on this repo |

## Build order (what to build, in order)

1. **Member Card and ask-and-offer capture** (form, no code). Feeds the intelligence layer with consented data.
2. **Supabase (free tier)** as the system of record for people, consents, suppression, attendance. Apply `lab/community-intelligence/schema.sql` after review.
3. **Event ops automation:** a script that reads the Frontdesk export and produces ticket count, checkpoint status and the door list (runs in `scripts/`; data stays out of git).
4. **BTD web app** (`apps/web`): public event pages and member profile, Next.js on Vercel. Only if Frontdesk pages stop being enough.
5. **Media pipeline:** transcript to clips and quote cards with human approval (`apps/` or `scripts/`).
6. **Matching agents** over the people graph, with a human approving every introduction.

## Data flow (target)

Frontdesk export or form submission → ingest script (suppression first) → Supabase (RLS on) → views for ops and media → drafts for the founder to send. Sponsors receive aggregate reports only.

## Security and privacy

RLS on every table; team roles in `team_members`; service-role keys only on the server; no secrets in git; PII guard in the pre-commit hook and CI; audit log for exports; suppression stores hashes.
