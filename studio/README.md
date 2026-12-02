# The Studio: Claude as the workforce

Each folder under `studio/`, plus `growth/` and `goods/` at the repo root, is a **department**: a folder you open Claude Code in, and it works as that team. It is not a notebook about work other people do. It makes the thing: cuts the video, renders the design, writes the newsletter, builds the campaign, prices the merch.

| Department | Open this folder | Makes |
| --- | --- | --- |
| Video | `studio/video` | Reels, talk clips, event recaps, speaker reels, sponsor recap videos. Runs a local AI video editor (FFmpeg, WhisperX, HyperFrames). |
| Design | `studio/design` | Flyers, carousels, quote cards, decks, merch art, publication layout. Uses Figma, Canva, code-rendered graphics. |
| Words | `studio/words` | Newsletter, the publication, essays, captions, scripts, sponsor and grant copy. |
| Growth | `growth` | Campaigns, ticket funnels, sponsor pipeline, social calendar, analytics. |
| Goods | `goods` | Merch, membership, the printed publication, kits: everything people can buy or hold. |
| HQ | repo root | Strategy, operations, events, coordination across departments. |

## How a department works

1. **It inherits the company.** Claude Code loads every `CLAUDE.md` from the folder you open up to the repo root, so each department always has the company rules, the editorial rule, the claims register and the approval gates. The department's own `CLAUDE.md` adds its craft, tools and workflow.
2. **It has its own settings.** `.claude/settings.json` in the department folder is read when you open that folder: its permissions, its hooks, its skills (for example, video has the editor skill).
3. **Jobs come in as briefs.** `/brief cut three reels from the Fisayo talk` creates `briefs/<date>-<slug>.md` and starts the job. HQ can also drop a brief there for a department to pick up.
4. **It stops at gates, then delivers.** Each department names its review points (rough cut, storyboard, draft, proof). Finished files go to the shared assets folder, never into git if they are media.
5. **It remembers.** `WORKLOG.md` (what happened), `style/learned.md` (what the founder corrected), `style/approved/` (standards the founder signed off; protected).
6. **It reports.** `/log` writes to the department worklog and the company log `ops/log.md`.

## People outside Claude

When a human does work (Chekwube on the identity, a printer on merch, a volunteer editing a clip), say it in any session:

`/track Chekwube is designing the BTD mark and a character, first concepts by Mon 15 Dec`

That adds a row to Airtable Tasks (Owner: External) and a line to `ops/people-at-work.md`. The Friday review reads both.

## Permissions

- Claude reads and writes freely inside the repo.
- Editing a sensitive file (company facts, decisions, claims, money, any `CLAUDE.md`, settings, approved brand or style) always stops and asks you first. The list is `scripts/sensitive-paths.txt`; the guard is `.claude/hooks/guard-sensitive.sh`. It works from every department.
- Sending, posting, spending, printing and ordering need your word in the conversation, as everywhere else in BTD.

## Assets (big files never go in git)

Set one path once, on your computer, in `.claude/settings.local.json` at the repo root (Claude Code keeps it out of git):

```json
{ "env": { "BTD_ASSETS": "/path/to/Google Drive/Shared drives/BTD/Assets" } }
```

Expected layout inside it: `Events/<date-slug>/raw`, `Brand/`, `Media/Video`, `Media/Design`, `Media/Words`, `Goods/`, `Press/`. The video editor keeps its own `Raw/` and `Projects/` inside `studio/video` (gitignored); finished files get copied to `$BTD_ASSETS/Media/Video/`.

## Add a department

`python3 scripts/new-department.py studio/podcast "Podcast desk"`, then write its `CLAUDE.md` (role, standard, tools, workflow, gates, done).

## Running on their own

A department can run without you watching three ways: a scheduled task in the Claude app (cloud; good for drafting, research, calendars), `claude -p "<job>"` from a cron or Task Scheduler entry on your computer (local; needed for video because the editor runs on your machine), or HQ handing it a brief during a session. Anything that leaves the company still waits for your word.
