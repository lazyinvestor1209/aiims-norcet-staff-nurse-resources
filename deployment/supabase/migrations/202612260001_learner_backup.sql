-- Opt-in future backup foundation; do not run against production until reviewed.
-- This does not store or protect the existing public question bank.
begin;

create table public.govprep_learner_backups (
  user_id uuid primary key default auth.uid() references auth.users(id) on delete cascade,
  format_version integer not null default 1 check (format_version = 1),
  payload jsonb not null check (
    jsonb_typeof(payload) = 'object' and octet_length(payload::text) <= 2097152
  ),
  updated_at timestamptz not null default now()
);

alter table public.govprep_learner_backups enable row level security;
revoke all on table public.govprep_learner_backups from public, anon, authenticated;
grant select, delete on table public.govprep_learner_backups to authenticated;
grant insert (user_id, format_version, payload) on table public.govprep_learner_backups to authenticated;
grant update (format_version, payload) on table public.govprep_learner_backups to authenticated;

create policy learner_backup_read_own
  on public.govprep_learner_backups for select to authenticated
  using ((select auth.uid()) = user_id);
create policy learner_backup_insert_own
  on public.govprep_learner_backups for insert to authenticated
  with check ((select auth.uid()) = user_id);
create policy learner_backup_update_own
  on public.govprep_learner_backups for update to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
create policy learner_backup_delete_own
  on public.govprep_learner_backups for delete to authenticated
  using ((select auth.uid()) = user_id);

create function public.govprep_backup_touch()
returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at := pg_catalog.now();
  return new;
end;
$$;
revoke all on function public.govprep_backup_touch() from public, anon, authenticated;
create trigger govprep_backup_touch before update on public.govprep_learner_backups
  for each row execute function public.govprep_backup_touch();

commit;
