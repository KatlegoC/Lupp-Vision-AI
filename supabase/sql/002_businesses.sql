-- Optional: canonical “business” rows per Supabase user (profiles in 001).
-- Crossing rows are also mirrored to Postgres when you run 003_line_events.sql and set
-- SHOPSIGHT_SUPABASE_URL + SHOPSIGHT_SUPABASE_SERVICE_ROLE_KEY on the ShopSight server.

create table if not exists public.businesses (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  name text not null,
  slug text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (user_id, slug)
);

create index if not exists businesses_user_id_idx on public.businesses (user_id);

alter table public.businesses enable row level security;

create policy "businesses_select_own"
  on public.businesses for select
  using (auth.uid() = user_id);

create policy "businesses_insert_own"
  on public.businesses for insert
  with check (auth.uid() = user_id);

create policy "businesses_update_own"
  on public.businesses for update
  using (auth.uid() = user_id);

create policy "businesses_delete_own"
  on public.businesses for delete
  using (auth.uid() = user_id);
