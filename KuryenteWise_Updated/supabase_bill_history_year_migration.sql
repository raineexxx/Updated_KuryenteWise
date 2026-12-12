-- Upgrade existing bill history to year-aware keys. Existing rows receive the current year
-- because their original year cannot be recovered from the old month-only schema.
begin;
alter table public.bill_history add column if not exists year integer;
update public.bill_history set year = extract(year from current_date)::integer where year is null;
alter table public.bill_history alter column year set default extract(year from current_date)::integer;
alter table public.bill_history alter column year set not null;
alter table public.bill_history drop constraint if exists bill_history_pkey;
alter table public.bill_history add constraint bill_history_pkey primary key (user_id, year, month);

create or replace function public.kw_load_household()
returns jsonb language sql stable security invoker set search_path = '' as $$
  select jsonb_build_object(
    'rate', p.rate,
    'appliances', coalesce((select jsonb_agg(jsonb_build_object(
        'name', a.name, 'watts', a.watts, 'qty', a.qty, 'hours', a.hours) order by a.id)
      from public.appliances a where a.user_id = p.user_id), '[]'::jsonb),
    'history', coalesce((select jsonb_agg(jsonb_build_object(
        'year', h.year, 'month', h.month, 'kwh', h.kwh, 'bill', h.bill) order by h.year, h.month)
      from public.bill_history h where h.user_id = p.user_id), '[]'::jsonb)
  ) from public.profiles p where p.user_id = (select auth.uid());
$$;

create or replace function public.kw_save_household(p_rate numeric, p_appliances jsonb, p_history jsonb)
returns void language plpgsql security invoker set search_path = '' as $$
declare owner_id uuid := auth.uid();
begin
  if owner_id is null then raise exception 'Sign in to save your household' using errcode = '42501'; end if;
  insert into public.profiles(user_id, rate) values (owner_id, p_rate)
    on conflict (user_id) do update set rate = excluded.rate, updated_at = now();
  delete from public.appliances where user_id = owner_id;
  insert into public.appliances(user_id, name, watts, qty, hours)
    select owner_id, item->>'name', (item->>'watts')::numeric, (item->>'qty')::integer, (item->>'hours')::numeric
    from jsonb_array_elements(p_appliances) with ordinality as a(item, position) order by position;
  delete from public.bill_history where user_id = owner_id;
  insert into public.bill_history(user_id, year, month, kwh, bill, position)
    select owner_id, coalesce((item->>'year')::integer, extract(year from current_date)::integer),
      (item->>'month')::integer, (item->>'kwh')::numeric, (item->>'bill')::numeric, (position-1)::integer
    from jsonb_array_elements(p_history) with ordinality as h(item, position);
end;
$$;
notify pgrst, 'reload schema';
commit;

-- Rollback note: restore the old (user_id, month) key only after removing any duplicate
-- months across different years; retain the year column/data to avoid discarding history.
