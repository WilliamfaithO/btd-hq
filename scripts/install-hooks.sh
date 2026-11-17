#!/usr/bin/env bash
# One-time per clone: point git at the repo's hooks so the PII guard runs on every commit.
set -e
root="$(git rev-parse --show-toplevel)"
cd "$root"
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit scripts/*.sh .claude/hooks/*.sh
echo "Hooks installed. Test: scripts/pii-check.sh --all"
