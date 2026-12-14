-- ===== Quick match: duel a stranger who is also looking for a match =====
-- Each player in the queue brings their own question pool (drawn from the bank in the browser). When two are paired,
-- the one who waited longer is the host and their pool is used. Pairing prefers a similar level and widens with waiting time.
create table if not exists public.duel_queue (
  user_id uuid primary key references auth.users(id) on delete cascade,
  since timestamptz not null default now(),
  beat timestamptz not null default now(),
  level int not null default 1,
  qs jsonb not null,
  duel_id uuid,
  code text
);
alter table public.duel_queue enable row level security;
revoke all on public.duel_queue from anon, authenticated;

create or replace function public.duel_mm_try(p_me uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare a duel_queue%rowtype; b duel_queue%rowtype; d duels%rowtype; st jsonb := duel_clean('{}'::jsonb); cd text; i int; q jsonb; n int; host duel_queue%rowtype; guest duel_queue%rowtype;
begin
  select * into a from duel_queue where user_id = p_me for update;
  if not found or a.duel_id is not null then return; end if;
  select * into b from duel_queue o
   where o.user_id <> p_me and o.duel_id is null and o.beat > now() - interval '15 seconds'
     and abs(o.level - a.level) <= 4 + floor(greatest(extract(epoch from (now() - a.since)), extract(epoch from (now() - o.since))) / 4)
   order by abs(o.level - a.level), o.since limit 1 for update skip locked;
  if not found then return; end if;
  if a.since <= b.since then host := a; guest := b; else host := b; guest := a; end if;
  n := least(12, jsonb_array_length(host.qs));
  cd := upper(substr(md5(random()::text || clock_timestamp()::text), 1, 8));
  insert into duels (code, host, guest, status, settings, hp_host, hp_guest, cur, q_started_at, started_at)
    values (cd, host.user_id, guest.user_id, 'active', st, (st ->> 'hp')::int, (st ->> 'hp')::int, 0, now() + interval '4 seconds', now() + interval '4 seconds') returning * into d;
  for i in 0 .. n - 1 loop
    q := host.qs -> i;
    insert into duel_questions (duel_id, idx, kind, body, answer) values (d.id, i, case when i > 0 and random() < 0.25 then 'heal' else 'attack' end,
      jsonb_build_object('q', left(q ->> 'q', 800), 'o', q -> 'o', 's', left(coalesce(q ->> 's', ''), 40), 'c', left(coalesce(q ->> 'c', ''), 80), 'l', left(coalesce(q ->> 'l', ''), 30)), (q ->> 'a')::int);
  end loop;
  update duel_queue set duel_id = d.id, code = d.code where user_id in (a.user_id, b.user_id);
end $$;
revoke all on function public.duel_mm_try(uuid) from public, anon, authenticated;

create or replace function public.duel_mm_join(p_questions jsonb) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); n int; i int; q jsonb; o jsonb; lv int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  if jsonb_typeof(p_questions) <> 'array' then raise exception 'bad_questions'; end if;
  n := jsonb_array_length(p_questions); if n not between 6 and 40 then raise exception 'bad_questions'; end if;
  for i in 0 .. n - 1 loop
    q := p_questions -> i; o := q -> 'o';
    if jsonb_typeof(o) <> 'array' or jsonb_array_length(o) not between 2 and 6 or char_length(coalesce(q ->> 'q', '')) not between 1 and 800 or (q ->> 'a') !~ '^[0-9]+$' or (q ->> 'a')::int >= jsonb_array_length(o) then raise exception 'bad_questions'; end if;
    if exists (select 1 from jsonb_array_elements(o) e where jsonb_typeof(e) <> 'string' or char_length(e #>> '{}') > 400) then raise exception 'bad_questions'; end if;
  end loop;
  if exists (select 1 from duels where status in ('lobby', 'active') and me in (host, coalesce(guest, host)) and created_at > now() - interval '3 hours') then raise exception 'already_in_duel'; end if;
  delete from duel_queue where beat < now() - interval '2 minutes';
  select level_of(xp) into lv from profiles where user_id = me;
  insert into duel_queue (user_id, since, beat, level, qs) values (me, now(), now(), lv, p_questions)
    on conflict (user_id) do update set since = now(), beat = now(), level = excluded.level, qs = excluded.qs, duel_id = null, code = null;
  perform duel_mm_try(me);
  return duel_mm_status();
end $$;

-- polled every ~2 s: keeps you in the queue, tries to pair you, and tells you when a duel is ready
create or replace function public.duel_mm_status() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); r duel_queue%rowtype; waiting int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into r from duel_queue where user_id = me for update;
  if not found then return jsonb_build_object('state', 'idle'); end if;
  if r.duel_id is not null then
    delete from duel_queue where user_id = me;
    return jsonb_build_object('state', 'matched', 'code', r.code);
  end if;
  update duel_queue set beat = now() where user_id = me;
  perform duel_mm_try(me);
  select * into r from duel_queue where user_id = me;
  if r.duel_id is not null then delete from duel_queue where user_id = me; return jsonb_build_object('state', 'matched', 'code', r.code); end if;
  select count(*) into waiting from duel_queue where beat > now() - interval '15 seconds';
  return jsonb_build_object('state', 'searching', 'waited', round(extract(epoch from (now() - r.since))), 'searching', waiting);
end $$;

create or replace function public.duel_mm_leave() returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  delete from duel_queue where user_id = me and duel_id is null;
end $$;

do $$
declare f text;
begin
  foreach f in array array['duel_mm_join(jsonb)', 'duel_mm_status()', 'duel_mm_leave()'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
