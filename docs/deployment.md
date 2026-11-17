# Deployment

## Conventions

- One Vercel project per app, root directory `apps/<name>`. Preview deploys on every branch; production only on the founder's go.
- Supabase: one project for production, a branch or local stack for development. Migrations are files in `apps/<name>/supabase/migrations/` (or `lab/` until an app exists). Never hand-edit production.
- Environment variables live in Vercel and Supabase, and `.env.local` locally. `.env*` is gitignored and denied to Claude in `.claude/settings.json`.
- CI (`.github/workflows/ci.yml`) runs the PII guard and the setup validator on every push.

## Current blockers (as of 16 Nov 2026)

- No GitHub repo yet: the GitHub account's repos are public and the CLI token is invalid. The founder creates a PRIVATE repo `btd-hq`, then Claude pushes.
- Vercel: connected but no team exists, so projects cannot be created through the connector. Create a team (free Hobby is fine) in the Vercel dashboard, then link the GitHub repo.
- Supabase: connected, no project created. Creating a project may cost money; the free tier first, with the founder's go.

## First deploy checklist

1. Private repo pushed; `bash scripts/install-hooks.sh` run on every clone.
2. Vercel team created; GitHub integration installed; project created with root `apps/web`.
3. Supabase project created (free tier); schema reviewed, applied through a migration file.
4. Env vars set in Vercel (Supabase URL and anon key only on the client; service role only on the server).
5. Preview deploy checked on a real phone over mobile data.
6. Founder approves the production deploy.
