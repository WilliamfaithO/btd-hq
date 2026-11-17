# Community intelligence layer (lab project 1)

A context-aware, agent-driven layer that learns, with each person's consent, what everyone in the BTD community is doing and how BTD can help. A Boardy-style super-connector for Africa, grounded in in-person events that give verification and trust online-only networks lack. The R&D engine: turn a growing network of talent into productivity and social impact.

## Honest status

Idea plus a draft schema (`schema.sql`, parse-validated only, not applied). No data pipeline, no users. First real data will come from the Member Card at the next events. Do not claim this exists in any pitch; claim the design and the plan.

## Principles

1. **Consent first.** Nigeria Data Protection Act 2023. Purpose-specific consent ledger. Withdrawal is easy and permanent (suppression table stores hashes, not addresses).
2. **Provenance on every fact:** `stated` (they told us), `observed` (we saw it happen, e.g. attended), `inferred` (a model guessed). Inferred facts are never treated as truth and need the person's confirmation before they drive an introduction.
3. **No sensitive-attribute inference.** No health, religion, politics, sexuality or ethnicity, ever, even if a model could guess it.
4. **Double opt-in introductions.** Contact details are shared only when both people say yes.
5. **Sponsors get aggregates**, never individuals.
6. **Useful before clever.** Start with the one question that creates value: for each person, what are they doing, what do they need, who can help? Collect it at the door (Member Card), at the "ask and offer" round, and in follow-up. Match by hand with Claude's help before any automation.

## Build order

1. Member Card form with consent boxes and three questions (doing now, looking for, can offer), plus the event ask-and-offer sheet. Output: a clean, consented list. (Weeks 1 to 2, no code beyond a form.)
2. Supabase project, apply `schema.sql`, import consented rows, suppression first. (Needs the founder's go on a Supabase project: free tier first.)
3. A weekly "intro round": Claude proposes 5 to 10 introductions from asks and offers; the founder or Abiodun approves; messages go out by WhatsApp or email (drafts, sent by a person).
4. A light web app on Vercel for members to see and edit their own profile and consents.
5. Agents: profile enrichment from public, person-approved links; event follow-up; matching with embeddings (`facts.embedding`), always with a human in the loop.

## Open questions

- What counts as an "outcome" for the 100,000 outcomes goal? (an introduction that led to a conversation, a collaboration, a hire, a sale?)
- Where does the Member Card live (Typeform, Tally, Frontdesk, own app) and who owns the data processor relationship?
- Legal review of the consent text by a Nigerian data-protection lawyer.
