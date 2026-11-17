#!/usr/bin/env bash
# PII guard for the BTD HQ repo.
# Blocks personal data from entering git: data files, other people's emails, Nigerian phone numbers.
#
# Usage: scripts/pii-check.sh [--staged | --changed | --all]
#   --staged   files staged for commit, scanned as staged (git pre-commit hook)
#   --changed  modified and untracked, non-ignored files in the working tree (Claude hook)
#   --all      every tracked file (CI)
# Allowlist: scripts/pii-allowlist.txt ("@domain" suffix lines and exact-address / exact-number lines).
set -uo pipefail

mode="${1:---staged}"
root="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "pii-check: not in a git repo" >&2; exit 0; }
cd "$root"
allow="$root/scripts/pii-allowlist.txt"

case "$mode" in
  --staged)  files="$(git diff --cached --name-only --diff-filter=ACM)" ;;
  --changed) files="$( { git diff --name-only --diff-filter=ACM; git ls-files --others --exclude-standard; } | sort -u )" ;;
  --all)     files="$(git ls-files)" ;;
  *) echo "usage: $0 [--staged|--changed|--all]" >&2; exit 2 ;;
esac

read_file() {
  if [ "$mode" = "--staged" ]; then git show ":$1" 2>/dev/null; else cat -- "$1" 2>/dev/null; fi
}

allowed() {
  # $1 = value (lowercased). Match exact line or "@domain" suffix.
  local v="$1" line
  [ -f "$allow" ] || return 1
  while IFS= read -r line; do
    line="${line%%#*}"; line="$(echo "$line" | tr -d '[:space:]' | tr '[:upper:]' '[:lower:]')"
    [ -z "$line" ] && continue
    if [ "${line:0:1}" = "@" ]; then
      case "$v" in *"$line") return 0 ;; esac
    else
      [ "$v" = "$line" ] && return 0
    fi
  done < "$allow"
  return 1
}

fail=0
while IFS= read -r f; do
  [ -z "$f" ] && continue
  case "$f" in
    data/README.md) ;;
    data/*|*.csv|*.xlsx|*.xls|*.wav|*.mp3|*.m4a|*.mp4|*.mov|.env|.env.*|*.pem|*.key)
      case "$f" in .env.example) ;; *) echo "BLOCKED path (data or secret file): $f"; fail=1; continue ;; esac ;;
  esac
  [ -f "$f" ] || [ "$mode" = "--staged" ] || continue
  content="$(read_file "$f")"
  [ -z "$content" ] && continue
  printf '%s' "$content" | grep -Iq . || continue

  while IFS= read -r e; do
    [ -z "$e" ] && continue
    le="$(echo "$e" | tr '[:upper:]' '[:lower:]')"
    allowed "$le" || { echo "BLOCKED email in $f: $e"; fail=1; }
  done < <(printf '%s' "$content" | grep -Eo '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' | sort -u)

  while IFS= read -r p; do
    [ -z "$p" ] && continue
    allowed "$p" || { echo "BLOCKED phone number in $f: $p"; fail=1; }
  done < <(printf '%s' "$content" | grep -Eo '(\+?234|\b0)[789][01][0-9]{8}\b' | sort -u)
done <<< "$files"

if [ "$fail" -ne 0 ]; then
  echo ""
  echo "PII guard failed. Personal data does not belong in git."
  echo "Move it to data/ (gitignored) or the system of record. If an address is genuinely public company info, add it to scripts/pii-allowlist.txt on purpose."
  exit 1
fi
exit 0
