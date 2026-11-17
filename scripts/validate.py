#!/usr/bin/env python3
"""Validate the Claude Code setup: JSON files parse, agents/skills/commands have valid frontmatter,
required context files exist. Run: python3 -I scripts/validate.py  (exit 1 on any problem)."""
import json
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors = []


def err(msg):
    errors.append(msg)


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        err(f"{path.relative_to(ROOT)}: missing frontmatter")
        return None
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        err(f"{path.relative_to(ROOT)}: bad YAML frontmatter: {e}")
        return None


for name in [".claude/settings.json", ".mcp.json"]:
    p = ROOT / name
    try:
        json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        err(f"{name}: invalid JSON: {e}")

for p in sorted((ROOT / ".claude/agents").glob("*.md")):
    fm = frontmatter(p)
    if fm is not None:
        for key in ("name", "description"):
            if not fm.get(key):
                err(f"{p.relative_to(ROOT)}: frontmatter missing '{key}'")
        if fm.get("name") and fm["name"] != p.stem:
            err(f"{p.relative_to(ROOT)}: name '{fm['name']}' != filename '{p.stem}'")

for p in sorted((ROOT / ".claude/skills").glob("*/SKILL.md")):
    fm = frontmatter(p)
    if fm is not None:
        for key in ("name", "description"):
            if not fm.get(key):
                err(f"{p.relative_to(ROOT)}: frontmatter missing '{key}'")
        if fm.get("name") and fm["name"] != p.parent.name:
            err(f"{p.relative_to(ROOT)}: name '{fm['name']}' != folder '{p.parent.name}'")

for p in sorted((ROOT / ".claude/commands").glob("*.md")):
    fm = frontmatter(p)
    if fm is not None and not fm.get("description"):
        err(f"{p.relative_to(ROOT)}: frontmatter missing 'description'")

required = [
    "CLAUDE.md", "README.md", "context/company.md", "context/mission-and-strategy.md",
    "context/events.md", "context/funding-and-runway.md", "context/team-and-network.md",
    "context/ops-system.md", "context/claims-register.md", "context/open-questions.md",
    "context/decisions.md", "context/assets-index.md", "ops/log.md",
    "ops/templates/event-playbook-template.md", "lab/community-intelligence/schema.sql",
]
for rel in required:
    if not (ROOT / rel).is_file():
        err(f"missing required file: {rel}")

for script in ROOT.glob(".claude/hooks/*.sh"):
    if not script.stat().st_mode & 0o111:
        err(f"{script.relative_to(ROOT)}: not executable")

if errors:
    print("VALIDATION FAILED")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("OK: setup valid")
