-- Run only in a disposable Supabase local/test database AFTER the migration.
-- Synthetic users and their backups are rolled back. Do not run on production.
begin;
insert into auth.users (id) values
 ('11111111-1111-4111-8111-111111111111'),
 ('22222222-2222-4222-8222-222222222222');
set local role authenticated;
select set_config('request.jwt.claim.sub', '11111111-1111-4111-8111-111111111111', true);
select set_config('request.jwt.claims', '{"sub":"11111111-1111-4111-8111-111111111111","role":"authenticated"}', true);
insert into public.govprep_learner_backups (payload) values ('{"test":"A"}');
do $$
begin
  if (select count(*) from public.govprep_learner_backups) <> 1 then
    raise exception 'Owner cannot read own backup';
  end if;
  begin
    insert into public.govprep_learner_backups (user_id,payload)
      values ('22222222-2222-4222-8222-222222222222','{}');
    raise exception 'Cross-user insert unexpectedly allowed';
  exception when insufficient_privilege then null;
  end;
end $$;
select set_config('request.jwt.claim.sub', '22222222-2222-4222-8222-222222222222', true);
select set_config('request.jwt.claims', '{"sub":"22222222-2222-4222-8222-222222222222","role":"authenticated"}', true);
do $$
declare affected integer;
begin
  if exists (select 1 from public.govprep_learner_backups) then
    raise exception 'Cross-user read unexpectedly allowed';
  end if;
  update public.govprep_learner_backups set payload = '{}';
  get diagnostics affected = row_count;
  if affected <> 0 then raise exception 'Cross-user update allowed'; end if;
  delete from public.govprep_learner_backups;
  get diagnostics affected = row_count;
  if affected <> 0 then raise exception 'Cross-user deletion allowed'; end if;
end $$;
insert into public.govprep_learner_backups (payload) values ('{"test":"B"}');
update public.govprep_learner_backups set payload = '{"test":"B updated"}';
do $$
begin
  if (select payload->>'test' from public.govprep_learner_backups) <> 'B updated' then
    raise exception 'Owner update failed';
  end if;
end $$;
delete from public.govprep_learner_backups;
reset role;
set local role anon;
select set_config('request.jwt.claim.sub', '', true);
select set_config('request.jwt.claims', '{"role":"anon"}', true);
do $$
begin
  begin
    perform count(*) from public.govprep_learner_backups;
    raise exception 'Anonymous read unexpectedly allowed';
  exception when insufficient_privilege then null;
  end;
end $$;
reset role;
rollback;
