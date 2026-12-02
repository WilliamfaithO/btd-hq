#!/usr/bin/env python3
"""Scaffold (or repair) a BTD department workspace.

A department is a folder you open Claude Code in. It inherits the company CLAUDE.md
(loaded from the parent folders) and adds its own CLAUDE.md, settings, commands,
briefs inbox, worklog and style memory.

Usage: python3 scripts/new-department.py <path> "<Department name>"
Example: python3 scripts/new-department.py studio/podcast "Podcast desk"

Never overwrites an existing file. Writes CLAUDE.md only as a stub if missing.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = '"$(git -C "$CLAUDE_PROJECT_DIR" rev-parse --show-toplevel)"'

SETTINGS = {
    "$schema": "https://json.schemastore.org/claude-code-settings.json",
    "env": {"TZ": "Africa/Lagos"},
    "permissions": {
        "allow": [
            "Bash(git status:*)", "Bash(git diff:*)", "Bash(git log:*)", "Bash(git add:*)",
            "Bash(git commit:*)", "Bash(git switch:*)", "Bash(git branch:*)",
            "Bash(ls:*)", "Bash(python3:*)", "Bash(node:*)", "Bash(npm run:*)", "Bash(npx:*)",
            "Bash(ffmpeg:*)", "Bash(ffprobe:*)", "Bash(jq:*)", "WebSearch", "WebFetch",
        ],
        "ask": ["Bash(git push:*)", "Bash(npm install:*)", "Bash(pip install:*)", "Bash(brew install:*)"],
        "deny": [
            "Bash(git push --force:*)", "Bash(git push -f:*)", "Bash(git reset --hard:*)",
            "Bash(rm -rf:*)", "Bash(git commit --no-verify:*)", "Bash(git commit -n:*)",
            "Read(./.env)", "Read(./.env.*)", "Read(./**/.env)", "Read(./**/.env.*)",
        ],
    },
    "hooks": {
        "SessionStart": [{"hooks": [{"type": "command", "command": f"bash {R}/.claude/hooks/session-start.sh"}]}],
        "PreToolUse": [
            {"matcher": "Bash", "hooks": [{"type": "command", "command": f"bash {R}/.claude/hooks/guard-commit.sh"}]},
            {"matcher": "Edit|Write|MultiEdit|NotebookEdit",
             "hooks": [{"type": "command", "command": f"bash {R}/.claude/hooks/guard-sensitive.sh"}]},
        ],
    },
}

COMMANDS = {
    "track.md": """---
description: "Record work a human outside Claude is doing (who, what, due). Args: plain words, e.g. 'Chekwube is designing the BTD mark, first concepts by 15 Dec'"
---

Someone outside Claude is doing work for BTD. Record it so nothing is lost.

1. Parse `$ARGUMENTS` into: person, what they are doing, due date (Lagos time, write as "Mon 15 Dec 2026"), and which department it feeds. Ask one short question only if the person or the task is missing.
2. Add a row to the Airtable base "BTD Operations" (appnuNLcPl8I7AvwL), table Tasks (tblxdrWteZ5TUH5VL): Task = what, Owner = "External" (typecast on), Status = "In Progress", Due Date, Event if any, Notes = "Person: <name>. Dept: <dept>. Recorded <date> via /track." If the Airtable tools are not available in this session, say so and do steps 3 and 4 only.
3. Append one line to `ops/people-at-work.md` in the repo root: `YYYY-MM-DD | person | what | due | dept | status`. Names only, never phone numbers or emails (the PII guard blocks them).
4. If a due date exists, offer a calendar check-in on the team calendar the day after it.
""",
    "brief.md": """---
description: "Open a new job in this department. Args: what you want made, for whom, by when"
---

Create `briefs/YYYY-MM-DD-<slug>.md` from `briefs/_template.md` using `$ARGUMENTS`. Fill what is known, mark the rest `?`. Then start the job by this department's CLAUDE.md workflow, stopping at its review gates.
""",
    "log.md": """---
description: "Append a line to the company action log. Args: what happened and the result"
---

Append `YYYY-MM-DD HH:MM WAT | <department> | what | result` to `ops/log.md` at the repo root, and the same line to this department's `WORKLOG.md`. One line each. No personal data.
""",
}

BRIEF_TEMPLATE = """---
status: open        # open | in-progress | waiting | done | dropped
requested_by: ?
due: ?
feeds: ?            # event / sponsor / publication / product / growth campaign
---

# <What we are making>

## The job
What, for whom, where it will live (platform, print, email, deck).

## Inputs
Files, links, recordings, transcripts (paths in $BTD_ASSETS, never pasted personal data).

## Done means
The exact deliverable, size and format, and where it gets delivered.

## Gates
Which steps need the founder's eye before the next one (default: this department's CLAUDE.md).

## Log
- YYYY-MM-DD: opened
"""


def write(path: pathlib.Path, text: str) -> None:
    if path.exists():
        print(f"kept    {path.relative_to(ROOT)}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(f"created {path.relative_to(ROOT)}")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dept = ROOT / sys.argv[1]
    name = sys.argv[2]
    write(dept / ".claude" / "settings.json", json.dumps(SETTINGS, indent=2) + "\n")
    for fname, text in COMMANDS.items():
        write(dept / ".claude" / "commands" / fname, text)
    write(dept / "briefs" / "_template.md", BRIEF_TEMPLATE)
    write(dept / "WORKLOG.md", f"# {name} worklog\n\nFormat: `YYYY-MM-DD HH:MM WAT | what | result`. Newest at the bottom.\n\n")
    write(dept / "style" / "README.md",
          f"# {name}: style memory\n\nLearned preferences go in `learned.md` (one line each, dated, with the job that taught it). "
          "Founder-approved standards go in `approved/` and are protected by the sensitive-file guard.\n")
    write(dept / "CLAUDE.md", f"# {name}\n\nTODO: role, standard, tools, workflow, gates, definition of done.\n")


if __name__ == "__main__":
    main()
