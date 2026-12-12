-- Optional rollback of year-aware keys/RPC shape. This retains the year column/data.
-- Run only if no account has multiple years represented, otherwise the old month-only
-- UI cannot represent the records without ambiguity. This does not delete saved history.
begin;
do $$
begin
  if exists (select user_id from public.bill_history group by user_id having count(distinct year) > 1) then
    raise exception 'Rollback blocked: at least one household has bills from multiple years.';
  end if;
end $$;
alter table public.bill_history drop constraint if exists bill_history_pkey;
alter table public.bill_history add constraint bill_history_pkey primary key (user_id, month);
create or replace function public.kw_load_household()
returns jsonb language sql stable security invoker set search_path = '' as $$
  select jsonb_build_object(
    'rate', p.rate,
    'appliances', coalesce((select jsonb_agg(jsonb_build_object('name',a.name,'watts',a.watts,'qty',a.qty,'hours',a.hours) order by a.id) from public.appliances a where a.user_id=p.user_id),'[]'::jsonb),
    'history', coalesce((select jsonb_agg(jsonb_build_object('month',h.month,'kwh',h.kwh,'bill',h.bill) order by h.month) from public.bill_history h where h.user_id=p.user_id),'[]'::jsonb)
  ) from public.profiles p where p.user_id=(select auth.uid());
$$;
notify pgrst, 'reload schema';
commit;
