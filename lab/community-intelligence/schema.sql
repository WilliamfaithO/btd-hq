-- BTD community intelligence layer: DRAFT v0 schema (Postgres / Supabase).
-- Principles: consent first (NDPA 2023), provenance on every fact (stated / observed / inferred),
-- suppression is permanent, no sensitive-attribute inference, RLS on every table.
-- Status: draft, validated by parsing only. Not applied to any database.

create extension if not exists pgcrypto;
create extension if not exists vector;

-- Who may use the admin side of the system (BTD team). Auth users map to roles here.
create table team_members (
  user_id uuid primary key references auth.users (id) on delete cascade,
  role text not null check (role in ('founder', 'ops', 'media', 'viewer')),
  created_at timestamptz not null default now()
);

create or replace function is_team_member(min_roles text[] default array['founder', 'ops', 'media', 'viewer'])
returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from team_members t
    where t.user_id = auth.uid() and t.role = any (min_roles)
  );
$$;

-- People in the community. Minimal columns; everything else is a fact with provenance.
create table people (
  id uuid primary key default gen_random_uuid(),
  full_name text not null,
  preferred_name text,
  city text,
  country text default 'NG',
  first_seen_source text not null,          -- e.g. 'frontdesk', 'member_card', 'canex', 'volunteer_form'
  first_seen_at timestamptz not null default now(),
  status text not null default 'active' check (status in ('active', 'paused', 'removed')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Contact channels. Values are the person's own; one row per channel.
create table contact_channels (
  id uuid primary key default gen_random_uuid(),
  person_id uuid not null references people (id) on delete cascade,
  channel text not null check (channel in ('email', 'phone', 'whatsapp', 'instagram', 'x', 'linkedin')),
  value text not null,
  verified boolean not null default false,
  bounced boolean not null default false,
  created_at timestamptz not null default now(),
  unique (channel, value)
);

-- Consent ledger: what a person agreed to, when, how. Append-only; withdrawals are new rows.
create table consents (
  id uuid primary key default gen_random_uuid(),
  person_id uuid not null references people (id) on delete cascade,
  purpose text not null check (purpose in (
    'event_updates', 'community_profile', 'introductions', 'sponsor_aggregate_reports',
    'recording_and_clips', 'research_use')),
  granted boolean not null,
  method text not null,                      -- e.g. 'member_card_form_v1', 'signup_form', 'whatsapp_reply'
  evidence_ref text,                         -- pointer to form submission id, not the content
  recorded_at timestamptz not null default now()
);

create view current_consents as
select distinct on (person_id, purpose) person_id, purpose, granted, method, recorded_at
from consents
order by person_id, purpose, recorded_at desc;

-- Permanent suppression: stores a hash, never the address. Checked before any outreach.
create table suppression (
  id uuid primary key default gen_random_uuid(),
  channel text not null,
  value_hash bytea not null,                 -- sha256 of the lowercased value
  reason text not null default 'removal_request',
  recorded_at timestamptz not null default now(),
  unique (channel, value_hash)
);

-- Events and attendance.
create table events (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique,
  title text not null,
  starts_at timestamptz not null,
  venue text,
  city text default 'Lagos',
  capacity integer,
  created_at timestamptz not null default now()
);

create table attendances (
  id uuid primary key default gen_random_uuid(),
  event_id uuid not null references events (id) on delete cascade,
  person_id uuid not null references people (id) on delete cascade,
  ticket_tier text,
  checked_in boolean not null default false,
  role text not null default 'attendee' check (role in ('attendee', 'speaker', 'volunteer', 'sponsor_rep', 'open_mic')),
  created_at timestamptz not null default now(),
  unique (event_id, person_id, role)
);

-- Facts about people with provenance. Sensitive attributes (health, religion, politics,
-- sexuality, ethnicity) are not collected or inferred; the check below blocks those kinds.
create table facts (
  id uuid primary key default gen_random_uuid(),
  person_id uuid not null references people (id) on delete cascade,
  kind text not null check (kind in (
    'doing_now', 'skills', 'interests', 'looking_for', 'can_offer', 'organization', 'role', 'project')),
  value text not null,
  provenance text not null check (provenance in ('stated', 'observed', 'inferred')),
  source_ref text,                           -- e.g. event slug + timestamp, form id
  confidence real check (confidence is null or (confidence >= 0 and confidence <= 1)),
  needs_confirmation boolean generated always as (provenance = 'inferred') stored,
  confirmed_by_person boolean not null default false,
  embedding vector(1536),
  created_at timestamptz not null default now(),
  check (provenance <> 'inferred' or confirmed_by_person or confidence is not null)
);
create index facts_person_idx on facts (person_id);

-- Asks and offers captured at events ("one ask, one offer").
create table asks_offers (
  id uuid primary key default gen_random_uuid(),
  person_id uuid not null references people (id) on delete cascade,
  event_id uuid references events (id) on delete set null,
  direction text not null check (direction in ('ask', 'offer')),
  text text not null,
  status text not null default 'open' check (status in ('open', 'matched', 'closed')),
  created_at timestamptz not null default now()
);

-- Introductions: always double opt-in before contact details are shared.
create table introductions (
  id uuid primary key default gen_random_uuid(),
  person_a uuid not null references people (id) on delete cascade,
  person_b uuid not null references people (id) on delete cascade,
  reason text not null,
  a_opted_in boolean,
  b_opted_in boolean,
  made_at timestamptz,
  outcome text,
  created_at timestamptz not null default now(),
  check (person_a <> person_b)
);

-- Audit log of who in the team read or exported personal data.
create table audit_log (
  id bigint generated always as identity primary key,
  actor uuid,
  action text not null,
  object text not null,
  detail jsonb,
  at timestamptz not null default now()
);

-- Row level security: on for every table. Team members only; no anonymous access.
alter table team_members enable row level security;
alter table people enable row level security;
alter table contact_channels enable row level security;
alter table consents enable row level security;
alter table suppression enable row level security;
alter table events enable row level security;
alter table attendances enable row level security;
alter table facts enable row level security;
alter table asks_offers enable row level security;
alter table introductions enable row level security;
alter table audit_log enable row level security;

create policy team_read_people on people for select using (is_team_member());
create policy ops_write_people on people for all using (is_team_member(array['founder', 'ops']))
  with check (is_team_member(array['founder', 'ops']));

create policy team_read_channels on contact_channels for select using (is_team_member(array['founder', 'ops']));
create policy ops_write_channels on contact_channels for all using (is_team_member(array['founder', 'ops']))
  with check (is_team_member(array['founder', 'ops']));

create policy team_read_consents on consents for select using (is_team_member());
create policy ops_insert_consents on consents for insert with check (is_team_member(array['founder', 'ops']));

create policy ops_read_suppression on suppression for select using (is_team_member(array['founder', 'ops']));
create policy ops_insert_suppression on suppression for insert with check (is_team_member(array['founder', 'ops']));

create policy team_read_events on events for select using (is_team_member());
create policy ops_write_events on events for all using (is_team_member(array['founder', 'ops']))
  with check (is_team_member(array['founder', 'ops']));

create policy team_read_attendances on attendances for select using (is_team_member());
create policy ops_write_attendances on attendances for all using (is_team_member(array['founder', 'ops']))
  with check (is_team_member(array['founder', 'ops']));

create policy team_read_facts on facts for select using (is_team_member(array['founder', 'ops']));
create policy ops_write_facts on facts for all using (is_team_member(array['founder', 'ops']))
  with check (is_team_member(array['founder', 'ops']));

create policy team_read_asks on asks_offers for select using (is_team_member());
create policy ops_write_asks on asks_offers for all using (is_team_member(array['founder', 'ops']))
  with check (is_team_member(array['founder', 'ops']));

create policy ops_read_intros on introductions for select using (is_team_member(array['founder', 'ops']));
create policy ops_write_intros on introductions for all using (is_team_member(array['founder', 'ops']))
  with check (is_team_member(array['founder', 'ops']));

create policy founder_read_audit on audit_log for select using (is_team_member(array['founder']));
create policy team_insert_audit on audit_log for insert with check (is_team_member());

create policy founder_manage_team on team_members for all using (is_team_member(array['founder']))
  with check (is_team_member(array['founder']));
create policy self_read_team on team_members for select using (user_id = auth.uid());
