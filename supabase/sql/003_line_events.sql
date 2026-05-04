-- Mirror ShopSight SQLite crossings into Postgres (server inserts with service role).
-- Run after 001 (profiles optional). Requires auth.users rows for each user_id you sync.

create table if not exists public.line_events (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  store_slug text not null,
  occurred_at timestamptz not null,
  event_type text not null check (event_type in ('entry', 'exit')),
  person_id text not null,
  duration_sec double precision,
  created_at timestamptz not null default now()
);

create index if not exists line_events_user_occurred_idx
  on public.line_events (user_id, occurred_at desc);

alter table public.line_events enable row level security;

drop policy if exists "line_events_select_own" on public.line_events;
create policy "line_events_select_own"
  on public.line_events for select
  using (auth.uid() = user_id);

-- Inserts from ShopSight use the service role (bypasses RLS). App users read via anon + JWT.

create table if not exists public.vehicle_line_events (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  store_slug text not null,
  occurred_at timestamptz not null,
  track_id integer not null,
  label text not null,
  color_guess text not null,
  plate_text text,
  created_at timestamptz not null default now()
);

create index if not exists vehicle_line_events_user_occurred_idx
  on public.vehicle_line_events (user_id, occurred_at desc);

alter table public.vehicle_line_events enable row level security;

drop policy if exists "vehicle_line_events_select_own" on public.vehicle_line_events;
create policy "vehicle_line_events_select_own"
  on public.vehicle_line_events for select
  using (auth.uid() = user_id);
