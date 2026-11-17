# BTD HQ

Private operating repo for BarTime Debrief (BAR-TIME DEBRIEF LTD, Lagos): events, media, and the innovation lab. Run with Claude Code. Start with `CLAUDE.md` (rules and map), then `context/open-questions.md`.

## First-time setup (once per clone)

```bash
bash scripts/install-hooks.sh        # PII guard runs on every commit
python3 -I scripts/validate.py       # checks the Claude Code setup
claude                               # then run /status
```

Make sure the GitHub repo is PRIVATE. It holds company and relationship context. Contacts and other personal data never go in git: they live in `data/` (gitignored) and the team Drive.

## Layout

See the table in `CLAUDE.md`. In short: `context/` is what we know, `ops/` is how we run it, `lab/` is R&D, `apps/` is code, `.claude/` is the Claude Code setup (agents, skills, commands, hooks).

## Slash commands

`/status`, `/event-new`, `/sponsor-draft`, `/weekly-review`, `/decide`, `/log`, `/question`. Subagents: `cto`, `coo-events`, `revenue-lead`, `researcher`, `media-editor`, `data-steward`, `reviewer`.
