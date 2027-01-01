-- Read-only inspection for the isolated pilot project, after the existing migration.
-- Inspect the results; this does not replace the existing two-user RLS fixture.
begin read only;

select c.relrowsecurity as rls_enabled,
       has_table_privilege('anon', c.oid, 'SELECT, INSERT, UPDATE, DELETE') as anon_table_access,
       has_any_column_privilege('anon', c.oid, 'SELECT, INSERT, UPDATE') as anon_column_access,
       has_table_privilege('authenticated', c.oid, 'SELECT') as authenticated_select,
       has_table_privilege('authenticated', c.oid, 'DELETE') as authenticated_delete,
       has_column_privilege('authenticated', c.oid, 'payload', 'INSERT') as authenticated_payload_insert,
       has_column_privilege('authenticated', c.oid, 'payload', 'UPDATE') as authenticated_payload_update,
       has_column_privilege('authenticated', c.oid, 'user_id', 'UPDATE') as authenticated_owner_update,
       has_column_privilege('authenticated', c.oid, 'updated_at', 'UPDATE') as authenticated_timestamp_update
from pg_class c join pg_namespace n on n.oid = c.relnamespace
where n.nspname = 'public' and c.relname = 'govprep_learner_backups';

select policyname, permissive, roles, cmd, qual, with_check
from pg_policies
where schemaname = 'public' and tablename = 'govprep_learner_backups'
order by policyname;

select conname, pg_get_constraintdef(oid) as definition
from pg_constraint
where conrelid = to_regclass('public.govprep_learner_backups')
order by conname;

select tgname, tgenabled, pg_get_triggerdef(oid) as definition
from pg_trigger
where tgrelid = to_regclass('public.govprep_learner_backups') and not tgisinternal
order by tgname;

rollback;
