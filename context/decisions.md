# Decision log

Append new decisions at the bottom with `/decide`. Format: date, decision, why, who decided, how to reverse.

## 2026-11-16: Set up BTD HQ as a private repo with Claude Code
- Decision: one private GitHub repo `btd-hq` is the canonical home for context, ops, lab and apps. Claude Code runs it with subagents, skills, commands and hooks. Personal data stays out of git (gitignored `data/` plus a PII guard).
- Why: the founder wants one place for building, deploying and operating, with Claude fully context-aware. The GitHub account's existing repos are public, so privacy must be explicit.
- Decided by: William-Faith Obi (request), Claude (design).
- Reverse: nothing is irreversible; the repo can be deleted.

## 2026-11-16: Priority order is money first
- Decision: cash in 30 days, then the Fisayo event, then the playbook, then the lab.
- Why: stated cash constraint. Claude's recommendation; confirm with the founder.

## 2026-11-16: Autonomy line
- Decision: Claude acts freely on internal work; external sends, spend, publishing, legal and bank filings, production deploys and personal data sharing need the founder's explicit go (see `CLAUDE.md`).
- Reverse: the founder can loosen it at any time.

## 2026-11-17: Defer creating the Supabase project
- Decision: do not create the Supabase project yet. Create it when the first consented Member Card data exists (target: the next event after Fisayo), on the free tier.
- Why: nothing earns or saves money from it this week; the free tier pauses idle projects; the schema is still a parse-checked draft that needs review. Supabase is the future system of record for people, consents and suppression, not a needed piece for the Fisayo event.
- Decided by: Claude (founder gave a go to create it if needed). Reverse: create it any time; founder go already given.
