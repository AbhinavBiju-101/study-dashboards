-- Study Dashboards: social layer (XP, levels, classes, titles, daily/weekly/monthly leagues, friends, activity).
-- Run AFTER schema.sql, once, in Supabase: SQL Editor -> New query -> paste -> Run.  Safe to run again.
--
-- Security model: the four tables below have row level security ON and NO policies, and all rights are revoked from the
-- browser roles, so the public anon key cannot read or write them directly.  The browser only calls the security-definer
-- functions at the bottom, and each one checks auth.uid() and returns only what that signed-in user is allowed to see:
--   * your own profile and history
--   * name, avatar, level, XP and streak of ACCEPTED friends (never email addresses)
--   * a stranger only by exact username, and only if they left "discoverable" on
-- XP is never written by the browser: a trigger awards it when a quiz attempt is saved (see award_xp), with caps, and each
-- question can earn XP only once per day (xp_questions).  Leagues (daily / weekly / monthly) are settled by settle_leagues.

create table if not exists public.profiles (
  user_id        uuid primary key references auth.users(id) on delete cascade,
  username       text not null unique check (username ~ '^[a-z0-9_]{3,20}$'),
  display_name   text not null default '' check (char_length(display_name) <= 40),
  avatar         text not null default '' check (char_length(avatar) <= 400),
  tz_min         int  not null default 0 check (tz_min between -840 and 840),      -- minutes east of UTC, so "today" means the user's today
  discoverable   boolean not null default true,
  share_activity text not null default 'basic' check (share_activity in ('off', 'basic', 'full')),
  xp             bigint not null default 0,
  streak         int not null default 0,
  best_streak    int not null default 0,
  last_day       date,
  created_at     timestamptz not null default now()
);

alter table public.profiles add column if not exists global_rank boolean not null default true;   -- appear in the global league boards (needs discoverable too)

create table if not exists public.friendships (
  id         bigint generated always as identity primary key,
  requester  uuid not null references auth.users(id) on delete cascade,
  addressee  uuid not null references auth.users(id) on delete cascade,
  status     text not null default 'pending' check (status in ('pending', 'accepted')),
  created_at timestamptz not null default now(),
  check (requester <> addressee)
);
create unique index if not exists friendships_pair on public.friendships (least(requester, addressee), greatest(requester, addressee));
create index if not exists friendships_addressee on public.friendships (addressee);

create table if not exists public.xp_events (
  id         bigint generated always as identity primary key,
  user_id    uuid not null references auth.users(id) on delete cascade,
  attempt_id text not null,
  ts         timestamptz not null,
  day        date not null,                       -- the user's local day
  kind       text not null default 'quiz',
  xp         int not null,
  unique (user_id, attempt_id)
);
alter table public.xp_events add column if not exists fresh   int not null default 0;   -- questions that earned XP in this attempt
alter table public.xp_events add column if not exists repeats int not null default 0;
alter table public.xp_events add column if not exists meta    jsonb;                       -- breakdown shown in the XP log (subject, correct, bonuses, boost, freezes)   -- questions that had already earned XP that day
create index if not exists xp_events_user_ts on public.xp_events (user_id, ts);

-- one row per question per local day: that question's XP has been paid out for that day
create table if not exists public.xp_questions (
  user_id uuid not null references auth.users(id) on delete cascade,
  day     date not null,
  qid     text not null,
  primary key (user_id, day, qid)
);

alter table public.profiles add column if not exists cls       text;   -- class, chosen from level 3
alter table public.profiles drop constraint if exists profiles_cls_check;
alter table public.profiles add constraint profiles_cls_check check (cls in ('warrior', 'archer', 'wizard', 'engineer', 'striker'));
alter table public.profiles add column if not exists title_key text;                                                        -- the earned title shown on the profile card
alter table public.xp_events add column if not exists perfect boolean not null default false;
alter table public.profiles add column if not exists hidden_unlocked text[] not null default '{}';   -- secret classes this user has discovered
alter table public.profiles add column if not exists card_pattern    text   not null default 'plain'; -- profile card background pattern
alter table public.profiles add column if not exists showcase        text[] not null default '{}';   -- up to 5 titles shown on the card
-- anyone who already picked a (now hidden) class keeps it
update public.profiles set hidden_unlocked = (select array_agg(distinct x) from unnest(hidden_unlocked || array[cls]) x) where cls in ('engineer', 'striker') and not (cls = any (hidden_unlocked));

-- accomplishments ("titles"); the catalogue (names, descriptions) lives in the browser, the criteria in grant_titles()
create table if not exists public.user_titles (
  user_id uuid not null references auth.users(id) on delete cascade,
  key     text not null,
  at      timestamptz not null default now(),
  primary key (user_id, key)
);


-- direct messages between friends (text + optional attachment stored in the private "chat" storage bucket)
create table if not exists public.messages (
  id         bigint generated always as identity primary key,
  sender     uuid not null references auth.users(id) on delete cascade,
  recipient  uuid not null references auth.users(id) on delete cascade,
  body       text not null default '' check (char_length(body) <= 2000),
  att        jsonb,                                  -- {path, name, type, size}
  created_at timestamptz not null default now(),
  read_at    timestamptz,
  deleted    boolean not null default false
);
alter table public.messages add column if not exists edited_at timestamptz;
create table if not exists public.message_reactions (
  message_id bigint not null references public.messages(id) on delete cascade,
  user_id    uuid   not null references auth.users(id) on delete cascade,
  emoji      text   not null check (char_length(emoji) between 1 and 12),
  created_at timestamptz not null default now(),
  primary key (message_id, user_id, emoji)
);
alter table public.messages add column if not exists kind text not null default 'msg';   -- msg | cheer
alter table public.messages add column if not exists meta jsonb;
alter table public.profiles add column if not exists owned      text[] not null default '{}';   -- cosmetics found in chests: theme:x, bg:x, pat:x
alter table public.profiles add column if not exists chat_theme text not null default 'default';
alter table public.profiles add column if not exists chat_bg    text not null default 'none';
alter table public.profiles add column if not exists inv        jsonb not null default '{}';   -- consumables: freeze, xp2_30, xp2_90 (x2 45 min), xp3_60 (x3 15 min), xp3_180 (x3 45 min), lucky
alter table public.profiles add column if not exists boost_mult  int not null default 1;
alter table public.profiles add column if not exists boost_from  timestamptz;
alter table public.profiles add column if not exists boost_until timestamptz;
alter table public.profiles add column if not exists cos        text[] not null default '{}';   -- equipped class cosmetics (max 5, one per slot)
alter table public.profiles add column if not exists cos_by_cls jsonb not null default '{}';    -- what you wore in each class, restored when you switch back
alter table public.profiles add column if not exists loadouts   jsonb not null default '{}';    -- {class: [ {name, ids} | null  x5 ]}
alter table public.profiles add column if not exists duel_extra int  not null default 0;        -- extra XP-earning duels from arena tickets
alter table public.profiles add column if not exists duel_extra_day date;                        -- ...valid for this local day only
create table if not exists public.chest_log (
  user_id uuid not null references auth.users(id) on delete cascade,
  day     date not null,
  rarity  text not null,
  kind    text not null,                      -- theme | bg | pat | title | xp
  key     text,
  xp      int not null default 0,
  primary key (user_id, day)
);
alter table public.chest_log add column if not exists at timestamptz not null default now();
alter table public.chest_log add column if not exists tier text not null default 'daily';   -- daily | silver
do $$ begin
  if not exists (select 1 from pg_index i join pg_attribute a on a.attrelid = i.indrelid and a.attnum = any (i.indkey) where i.indrelid = 'public.chest_log'::regclass and i.indisprimary and a.attname = 'tier') then
    alter table public.chest_log drop constraint chest_log_pkey;
    alter table public.chest_log add primary key (user_id, day, tier);
  end if;
end $$;
alter table public.chest_log enable row level security;
revoke all on public.chest_log from anon, authenticated;
create index if not exists messages_pair on public.messages (least(sender, recipient), greatest(sender, recipient), id);
create index if not exists messages_unread on public.messages (recipient) where read_at is null;

-- where each user stands in the daily / weekly / monthly league ladders
create table if not exists public.league_state (
  user_id     uuid not null references auth.users(id) on delete cascade,
  kind        text not null check (kind in ('day', 'week', 'month')),
  tier        int  not null default 0 check (tier between 0 and 6),
  settled     date not null,                 -- start date of the last period that has been settled
  last_result text,                          -- promoted | demoted | stayed
  last_xp     int,
  primary key (user_id, kind)
);
alter table public.league_state add column if not exists spent int not null default 0;        -- XP cashed in by a league breakthrough during the period below
alter table public.league_state add column if not exists spent_for date;
alter table public.league_state add column if not exists freezes int not null default 0;     -- league freezes allocated to this ladder: each one cancels one demotion

-- the last few results of every ladder (kept to three per ladder)
create table if not exists public.league_history (
  user_id uuid not null references auth.users(id) on delete cascade,
  kind    text not null check (kind in ('day', 'week', 'month')),
  period  date not null,
  tier_from int not null, tier_to int not null, xp int not null,
  result  text not null,                     -- promoted | demoted | stayed | frozen
  primary key (user_id, kind, period)
);
alter table public.league_history enable row level security;
revoke all on public.league_history from anon, authenticated;

create table if not exists public.activity (
  id      bigint generated always as identity primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  ts      timestamptz not null default now(),
  kind    text not null,                          -- quiz | level | streak | league | class
  data    jsonb not null default '{}'
);
create index if not exists activity_user_ts on public.activity (user_id, ts desc);

alter table public.profiles    enable row level security;
alter table public.friendships enable row level security;
alter table public.xp_events   enable row level security;
alter table public.activity    enable row level security;
alter table public.xp_questions enable row level security;
alter table public.league_state enable row level security;
alter table public.user_titles  enable row level security;
alter table public.messages     enable row level security;
alter table public.message_reactions enable row level security;
revoke all on public.message_reactions from anon, authenticated;
revoke all on public.messages from anon, authenticated;
revoke all on public.profiles, public.friendships, public.xp_events, public.activity, public.xp_questions, public.league_state, public.user_titles from anon, authenticated;

-- ---------------------------------------------------------------------------------------------------------------
-- helpers
-- ---------------------------------------------------------------------------------------------------------------
-- Level n starts at 50*n*(n-1) XP: level 2 = 100, 3 = 300, 4 = 600, 5 = 1000, 10 = 4500 ...
create or replace function public.level_of(p_xp bigint) returns int language sql immutable as $$
  select greatest(1, floor((1 + sqrt(1 + p_xp::numeric / 12.5)) / 2))::int
$$;

-- start of the user's current local day / Monday-based week, as a timestamptz
create or replace function public.period_start(p_period text, p_tz int) returns timestamptz language sql stable as $$
  select ((date_trunc(case p_period when 'week' then 'week' when 'month' then 'month' else 'day' end,
                      (now() at time zone 'UTC') + make_interval(mins => p_tz))
           - make_interval(mins => p_tz)) at time zone 'UTC')
$$;


-- ---------------------------------------------------------------------------------------------------------------
-- leagues: seven tiers (0 Bronze, 1 Silver, 2 Gold, 3 Platinum, 4 Diamond, 5 Obsidian, 6 Mythic), a separate ladder for day / week / month.
-- At the end of each period your XP for that period decides the move: at or above the promotion cut-off you go up a tier,
-- below the demotion cut-off you go down one, in between you stay.  Bronze cannot be demoted, Mythic (tier 6, above Obsidian) cannot be promoted.
-- ---------------------------------------------------------------------------------------------------------------
create or replace function public.league_cut(p_kind text, p_tier int, out promote int, out demote int) language sql immutable as $$
  select case p_kind when 'day'  then (array[80, 200, 400, 700, 1100, 3200, null])[p_tier + 1]
                     when 'week' then (array[400, 1000, 2200, 4200, 7000, 20000, null])[p_tier + 1]
                     else             (array[1500, 4000, 9000, 17000, 29000, 80000, null])[p_tier + 1] end,
         case p_kind when 'day'  then (array[null, 40, 100, 200, 350, 550, 1700])[p_tier + 1]
                     when 'week' then (array[null, 200, 500, 1100, 2100, 3500, 10500])[p_tier + 1]
                     else             (array[null, 750, 2000, 4500, 8500, 14500, 45000])[p_tier + 1] end
$$;
create or replace function public.local_today(p_tz int) returns date language sql stable as $$ select ((now() at time zone 'UTC') + make_interval(mins => p_tz))::date $$;
create or replace function public.period_floor(p_kind text, p_d date) returns date language sql immutable as $$
  select case p_kind when 'week' then date_trunc('week', p_d)::date when 'month' then date_trunc('month', p_d)::date else p_d end $$;
create or replace function public.period_next(p_kind text, p_d date) returns date language sql immutable as $$
  select case p_kind when 'week' then p_d + 7 when 'month' then (p_d + interval '1 month')::date else p_d + 1 end $$;
create or replace function public.period_prev(p_kind text, p_d date) returns date language sql immutable as $$
  select case p_kind when 'week' then p_d - 7 when 'month' then (p_d - interval '1 month')::date else p_d - 1 end $$;

-- applies every finished period since the last visit (lazily, whenever the user opens the app)
create or replace function public.settle_leagues(p_user uuid, p_tz int, p_emit boolean) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare k text; cur date; st league_state%rowtype; nxt date; n int; xp int; c record; share text; res text; tfrom int;
begin
  select share_activity into share from profiles where user_id = p_user;
  foreach k in array array['day', 'week', 'month'] loop
    cur := period_floor(k, local_today(p_tz));
    select * into st from league_state where user_id = p_user and kind = k;
    if not found then
      insert into league_state (user_id, kind, tier, settled) values (p_user, k, 0, period_prev(k, cur)) returning * into st;
    end if;
    nxt := period_next(k, st.settled); n := 0; res := null;
    while period_next(k, nxt) <= cur and n < 80 loop
      select coalesce(sum(e.xp), 0) into xp from xp_events e where e.user_id = p_user and e.day >= nxt and e.day < period_next(k, nxt);
      if st.spent_for = nxt then xp := greatest(xp - st.spent, 0); end if;      -- XP cashed in by a breakthrough no longer counts
      select * into c from league_cut(k, st.tier); tfrom := st.tier;
      if c.promote is not null and xp >= c.promote then st.tier := st.tier + 1; res := 'promoted';
      elsif c.demote is not null and xp < c.demote and st.spent_for is distinct from nxt then
        if st.freezes > 0 then st.freezes := st.freezes - 1; res := 'frozen';      -- a league freeze absorbs the demotion
        else st.tier := st.tier - 1; res := 'demoted'; end if;      -- a breakthrough period is safe from demotion
      else res := 'stayed'; end if;
      insert into league_history (user_id, kind, period, tier_from, tier_to, xp, result) values (p_user, k, nxt, tfrom, st.tier, xp, res) on conflict do nothing;
      delete from league_history h where h.user_id = p_user and h.kind = k and h.period not in (select period from league_history where user_id = p_user and kind = k order by period desc limit 3);
      st.last_xp := xp; st.settled := nxt; nxt := period_next(k, nxt); n := n + 1;
    end loop;
    if n >= 80 then st.settled := period_prev(k, cur); end if;
    if n > 0 then
      update league_state set tier = st.tier, settled = st.settled, last_result = res, last_xp = st.last_xp, freezes = st.freezes where user_id = p_user and kind = k;
      if p_emit and res in ('promoted', 'demoted') and share is distinct from 'off' then
        insert into activity (user_id, kind, data) values (p_user, 'league', jsonb_build_object('ladder', k, 'tier', st.tier, 'result', res));
      end if;
    end if;
  end loop;
end $$;

-- card patterns: the tier you must reach to use each one
create or replace function public.pattern_min_tier(p text) returns int language sql immutable as $$
  select case p when 'plain' then 0 when 'dots' then 0 when 'grid' then 0 when 'diagonal' then 0 when 'waves' then 0
    when 'honeycomb' then 1 when 'chevrons' then 2 when 'scales' then 3 when 'stars' then 4 when 'circuit' then 5 when 'rays' then 6 when 'aurora' then 7
    when 'topo' then 99 when 'bubbles' then 99 when 'pixels' then 99 when 'lightning' then 99 when 'galaxy' then 99
    when 'blades' then 99 when 'shields' then 99 when 'arenaring' then 99 when 'flames' then 99 when 'crowns' then 99
    when 'rain' then 99 when 'snowfall' then 99 when 'twinkle' then 99 when 'pulsegrid' then 99 when 'embers' then 99 when 'ripples' then 99 when 'drift' then 99 when 'sweep' then 99 when 'scanner' then 99 when 'matrix' then 99 when 'confetti' then 99 when 'orbits' then 99 when 'aurorafl' then 99 end $$;

-- hidden classes: discovered by completing a secret quest (nothing in the UI says how)
--   engineer: quizzes in 4 different subjects on one day;  striker: three flawless quizzes (10+ new questions, all correct)
create or replace function public.grant_hidden(p_user uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare pr profiles%rowtype; k text; got boolean;
begin
  select * into pr from profiles where user_id = p_user; if not found then return; end if;
  foreach k in array array['engineer', 'striker'] loop
    continue when k = any (pr.hidden_unlocked);
    if k = 'engineer' then
      got := exists (select 1 from (select ((to_timestamp(a.ts / 1000.0) at time zone 'UTC') + make_interval(mins => pr.tz_min))::date d, count(distinct a.subject) c
                                    from attempts a where a.user_id = p_user and a.subject <> 'mixed' group by 1) x where c >= 4);
    else
      got := (select count(*) from xp_events where user_id = p_user and perfect) >= 3;
    end if;
    if got then
      update profiles set hidden_unlocked = array_append(hidden_unlocked, k) where user_id = p_user;
      if pr.share_activity <> 'off' then insert into activity (user_id, kind, data) values (p_user, 'unlock', '{}'::jsonb); end if;
    end if;
  end loop;
end $$;

-- titles: evaluated lazily whenever the profile is read (idempotent). New titles are announced to friends (activity 'title'),
-- unless the "hub.quiet" setting is on (used by the one-off catch-up at the end of this file).
-- duel stats used by the duel titles
create or replace function public.duel_stats(p_user uuid) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
begin
  return (with mine as (
    select d.id, (d.settings ->> 'hp')::int as hp_max, d.result, d.ended_at, (d.winner = p_user) as won,
           case when d.host = p_user then 'host' else 'guest' end as side,
           case when d.host = p_user then d.hp_host else d.hp_guest end as hp_end
      from duels d where d.status = 'done' and p_user in (d.host, d.guest) and d.result <> 'forfeit'
       and (select count(*) from duel_events e where e.duel_id = d.id and e.kind in ('strike', 'heal')) >= 2),
  seq as (select won, ended_at, row_number() over (order by ended_at) - row_number() over (partition by won order by ended_at) grp from mine),
  runs as (select count(*) n from seq where won group by grp)
  select jsonb_build_object(
    'played', (select count(*) from mine),
    'wins',   (select count(*) from mine where won),
    'streak', coalesce((select max(n) from runs), 0),
    'kos',    (select count(*) from mine where won and result = 'ko'),
    'flawless', (select count(*) from mine where won and hp_end >= hp_max),
    'phoenix', (select count(*) from mine m where won and exists (select 1 from duel_events e where e.duel_id = m.id and (case when m.side = 'host' then e.hp_host else e.hp_guest end) * 5 <= m.hp_max)),
    'crits',  (select count(*) from duel_events e join mine m on m.id = e.duel_id where e.actor = p_user and e.crit and e.kind in ('strike', 'heal')),
    'heals',  (select count(*) from duel_events e join mine m on m.id = e.duel_id where e.actor = p_user and e.kind = 'heal')));
end $$;
revoke all on function public.duel_stats(uuid) from public, anon, authenticated;

create or replace function public.grant_titles(p_user uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare pr profiles%rowtype; qn bigint; subj int; fr int; mt int; chests int; cheers int; secs numeric; newk text[]; ds jsonb; mt_d int; mt_w int; mt_m int; mt_min int;
begin
  perform grant_hidden(p_user);
  select * into pr from profiles where user_id = p_user; if not found then return; end if;
  select coalesce(sum(fresh), 0) into qn from xp_events where user_id = p_user;
  select count(distinct subject) into subj from attempts where user_id = p_user and subject <> 'mixed';
  select count(*) into fr from friendships where status = 'accepted' and p_user in (requester, addressee);
  select coalesce(max(tier), 0) into mt from league_state where user_id = p_user;
  select coalesce(max(tier) filter (where kind = 'day'), 0), coalesce(max(tier) filter (where kind = 'week'), 0), coalesce(max(tier) filter (where kind = 'month'), 0), coalesce(min(tier), 0) into mt_d, mt_w, mt_m, mt_min from league_state where user_id = p_user;
  select count(*) into chests from chest_log where user_id = p_user;
  select count(*) into cheers from messages where sender = p_user and kind = 'cheer';
  secs := coalesce((user_stats(p_user) ->> 'secs')::numeric, 0);
  ds := duel_stats(p_user);
  with ins as (
    insert into user_titles (user_id, key)
    select p_user, k from (values
      ('first_steps', exists (select 1 from xp_events where user_id = p_user and xp > 0)),
      ('streak_3',  pr.best_streak >= 3), ('streak_7', pr.best_streak >= 7), ('streak_30', pr.best_streak >= 30), ('streak_100', pr.best_streak >= 100),
      ('flawless',  exists (select 1 from xp_events where user_id = p_user and perfect)),
      ('perfectionist', (select count(*) from xp_events where user_id = p_user and perfect) >= 10),
      ('q_100', qn >= 100), ('q_1000', qn >= 1000), ('q_5000', qn >= 5000),
      ('lv_10', level_of(pr.xp) >= 10), ('lv_20', level_of(pr.xp) >= 20), ('lv_30', level_of(pr.xp) >= 30), ('lv_41', level_of(pr.xp) >= 41), ('lv_46', level_of(pr.xp) >= 46),
      ('polymath', subj >= 5), ('omnivore', subj >= 10), ('social', fr >= 3), ('inner_circle', fr >= 10),
      ('gold', mt >= 2), ('obsidian', mt >= 5), ('obsidian_day', mt_d >= 5), ('obsidian_week', mt_w >= 5), ('obsidian_month', mt_m >= 5), ('mythic', mt >= 6), ('mythic_day', mt_d >= 6), ('mythic_week', mt_w >= 6), ('mythic_month', mt_m >= 6), ('mythic_triple', mt_min >= 6 and (select count(*) from league_state where user_id = p_user) = 3), ('crystal_sovereign', mt >= 6 and level_of(pr.xp) >= 30),
      ('night_owl', exists (select 1 from xp_events where user_id = p_user and xp > 0 and extract(hour from (ts at time zone 'UTC') + make_interval(mins => pr.tz_min)) < 5)),
      ('early_bird', exists (select 1 from xp_events where user_id = p_user and xp > 0 and extract(hour from (ts at time zone 'UTC') + make_interval(mins => pr.tz_min)) between 5 and 6)),
      ('marathon', exists (select 1 from xp_events where user_id = p_user group by day having sum(fresh) >= 100)),
      ('comeback', exists (select 1 from (select day, lag(day) over (order by day) pd from (select distinct day from xp_events where user_id = p_user and xp > 0) z) y where day - pd >= 7)),
      ('hours_10', secs >= 36000),
      ('chest_1', chests >= 1), ('chest_10', chests >= 10), ('chest_30', chests >= 30), ('hype', cheers >= 10),
      ('duel_1', (ds ->> 'played')::int >= 1), ('duel_win_1', (ds ->> 'wins')::int >= 1), ('duel_win_5', (ds ->> 'wins')::int >= 5), ('duel_win_10', (ds ->> 'wins')::int >= 10),
      ('duel_win_25', (ds ->> 'wins')::int >= 25), ('duel_win_50', (ds ->> 'wins')::int >= 50), ('duel_regular', (ds ->> 'played')::int >= 20),
      ('duel_streak_3', (ds ->> 'streak')::int >= 3), ('duel_streak_5', (ds ->> 'streak')::int >= 5), ('duel_ko_10', (ds ->> 'kos')::int >= 10),
      ('duel_untouched', (ds ->> 'flawless')::int >= 1), ('duel_phoenix', (ds ->> 'phoenix')::int >= 1), ('duel_crit_10', (ds ->> 'crits')::int >= 10), ('duel_medic', (ds ->> 'heals')::int >= 25),
      ('chosen', pr.cls is not null), ('secret_engineer', 'engineer' = any (pr.hidden_unlocked)), ('secret_striker', 'striker' = any (pr.hidden_unlocked))) t(k, ok) where ok
    on conflict do nothing returning key)
  select array_agg(key) into newk from ins;
  -- Mythic rewards: a card pattern, a chat background and a chat colour (found nowhere else)
  if exists (select 1 from user_titles where user_id = p_user and key = 'mythic') then
    update profiles set owned = owned || array(select x from unnest(array['pat:crystal', 'bg:mythic', 'theme:mythic']) x where not (x = any (owned))) where user_id = p_user and not (owned @> array['pat:crystal', 'bg:mythic', 'theme:mythic']);
  end if;
  if newk is not null and pr.share_activity <> 'off' and coalesce(current_setting('hub.quiet', true), '') <> '1' then
    insert into activity (user_id, kind, data) select p_user, 'title', jsonb_build_object('k', k) from unnest(newk) k where k not like 'secret_%';
  end if;
end $$;


-- ---------------------------------------------------------------------------------------------------------------
-- XP: awarded by the database when a quiz attempt is saved
--   2 XP per answered question + 3 more per correct one (so right = 5, wrong = 2, skipped = 0)
--   BUT each question (qid) pays XP only once per local day; repeats the same day are worth 0
--   quiz of 10+ fresh answers: +20 for 80% or better, +30 for a perfect score (capped at 300 per quiz)
--   the first paying quiz of each day adds +25 and 5 per streak day (max 7)
--   nothing for quizzes finished faster than one second per answered question
-- ---------------------------------------------------------------------------------------------------------------

-- ---------------------------------------------------------------------------------------------------------------
-- Spaced repetition: what the server remembers per question. XP for an answer scales with how DUE the question was.
--   half-life (stab, days): first answer right = 2, wrong = 0.4. Right: x2.2 (x1.6 if you had half-forgotten it). Wrong: x0.35.
--   A question you got wrong before only recovers slowly (right answers count x0.65 until two in a row); on a topic you have READ
--   a wrong answer cuts the half-life harder (x0.25), on a MASTERED topic harder still (x0.18), and consistently right answers on a
--   mastered topic space out further (x1.25). The client (hub-mastery.js) replays the exact same rules.
-- ctx comes with each answer row (element 5): 0 normal, 1 notes read, 2 topic mastered.
-- ---------------------------------------------------------------------------------------------------------------
create table if not exists public.qmem (
  user_id uuid not null references auth.users(id) on delete cascade,
  qid     text not null,
  n       int  not null default 0,
  c       int  not null default 0,
  streak  int  not null default 0,
  lapses  int  not null default 0,
  stab    real not null default 2,
  last_ts timestamptz not null,
  primary key (user_id, qid)
);
alter table public.qmem enable row level security;
revoke all on public.qmem from anon, authenticated;

create or replace function public.qmem_apply(p_user uuid, p_qid text, p_ok boolean, p_ctx int, p_ts timestamptz) returns numeric
language plpgsql security definer set search_path = public, pg_temp as $$
declare m qmem%rowtype; rc numeric; w numeric; g numeric; mult numeric := case when p_ctx = 2 then 1.5 when p_ctx = 1 then 1.25 else 1 end;
begin
  select * into m from qmem where user_id = p_user and qid = p_qid for update;
  if not found then
    insert into qmem (user_id, qid, n, c, streak, lapses, stab, last_ts) values (p_user, p_qid, 1, case when p_ok then 1 else 0 end, case when p_ok then 1 else 0 end, case when p_ok then 0 else 1 end,
      case when p_ok then 2 else case when p_ctx >= 1 then 0.3 else 0.4 end end, p_ts);
    return least(1.5, 1 * mult);
  end if;
  rc := power(0.5, greatest(0, extract(epoch from p_ts - m.last_ts) / 86400.0) / m.stab);
  w  := least(1.5, greatest(0.1, 1 - rc) * mult);
  if p_ok then
    g := case when rc < 0.5 then 1.6 else 2.2 end;
    if m.lapses > 0 and m.streak < 2 then g := g * 0.65; end if;
    if p_ctx = 2 and m.streak >= 2 then g := g * 1.25; end if;
    update qmem set n = n + 1, c = c + 1, streak = streak + 1, stab = least(365, stab * g), last_ts = greatest(p_ts, last_ts) where user_id = p_user and qid = p_qid;
  else
    g := case p_ctx when 2 then 0.18 when 1 then 0.25 else 0.35 end;
    update qmem set n = n + 1, streak = 0, lapses = lapses + 1, stab = greatest(0.25, stab * g), last_ts = greatest(p_ts, last_ts) where user_id = p_user and qid = p_qid;
  end if;
  return w;
end $$;
revoke all on function public.qmem_apply(uuid, text, boolean, int, timestamptz) from anon, authenticated;

create or replace function public.award_xp(p_user uuid, p_attempt text, p_data jsonb, p_ts timestamptz, p_emit boolean)
returns int language plpgsql security definer set search_path = public, pg_temp as $$
declare
  pr profiles%rowtype;
  ans int; cor int; secs numeric; base int := 0; acc int := 0; daily int := 0; total int;
  fresh_a int := 0; fresh_c int := 0; reps int := 0; wa numeric := 0; wc numeric := 0; wgt numeric; due_n int := 0; cx int; isok boolean;
  d date; first_today boolean; st int; old_lv int; new_lv int; streak_up boolean := false;
  r jsonb; i int := 0; q text; okv text; rows_ jsonb; ins int; gap int; used int := 0; frz int; mult numeric := 1; wk boolean := false;
begin
  select * into pr from profiles where user_id = p_user;
  if not found then return 0; end if;
  if exists (select 1 from xp_events where user_id = p_user and attempt_id = p_attempt) then return 0; end if;

  ans  := least(greatest(coalesce((p_data ->> 'answered')::int, 0), 0), 200);
  cor  := least(greatest(coalesce((p_data ->> 'correct')::int, 0), 0), ans);
  secs := coalesce((p_data ->> 'secs')::numeric, 0);
  d    := ((p_ts at time zone 'UTC') + make_interval(mins => pr.tz_min))::date;
  rows_ := case when jsonb_typeof(p_data -> 'rows') = 'array' then p_data -> 'rows' else '[]'::jsonb end;

  if ans > 0 and secs >= 4 * ans then       -- anti-spam: a run must take at least 4 s per question to earn XP
    if jsonb_array_length(rows_) = 0 then
      fresh_a := ans; fresh_c := cor; wa := ans; wc := cor;                       -- old attempts without per-question detail
    else
      for r in select value from jsonb_array_elements(rows_) loop
        i := i + 1; exit when i > 200;
        okv := case when jsonb_typeof(r) = 'array' then r ->> 3 else null end;
        continue when okv is null or okv not in ('0', '1', 'true', 'false');
        q := case when jsonb_typeof(r) = 'array' and (r ->> 4) is not null then left(r ->> 4, 80)
                  else md5(coalesce(p_data ->> 'subject', '') || '|' || coalesce(r ->> 0, '') || '|' || coalesce(r ->> 1, '') || '|' || coalesce(r ->> 2, '') || '|' || i) end;
        insert into xp_questions (user_id, day, qid) values (p_user, d, q) on conflict do nothing;
        get diagnostics ins = row_count;
        wgt := 1; isok := okv in ('1', 'true');
        if jsonb_typeof(r) = 'array' and (r ->> 4) is not null then      -- questions with a stable id: scale by how due they were, and update the memory
          cx := case when (r ->> 5) ~ '^[0-2]$' then (r ->> 5)::int else 0 end;
          wgt := qmem_apply(p_user, left(r ->> 4, 80), isok, cx, p_ts);
          if wgt >= 0.6 and exists (select 1 from qmem where user_id = p_user and qid = left(r ->> 4, 80) and n > 1) then due_n := due_n + 1; end if;
        end if;
        if ins = 1 then fresh_a := fresh_a + 1; wa := wa + wgt; if isok then fresh_c := fresh_c + 1; wc := wc + wgt; end if; else reps := reps + 1; end if;
      end loop;
      fresh_a := least(fresh_a, ans); fresh_c := least(fresh_c, fresh_a);
    end if;
    base := round(wa * 2 + wc * 3)::int;
    if fresh_a >= 10 and wa >= fresh_a * 0.5 and fresh_c * 100 >= fresh_a * 80 then acc := case when fresh_c = fresh_a then 30 else 20 end; end if;
    base := least(base + acc, 300);
  end if;

  st := pr.streak;
  first_today := base > 0 and not exists (select 1 from xp_events where user_id = p_user and day = d and xp > 0);
  if first_today and (pr.last_day is null or d > pr.last_day) then
    frz := coalesce((pr.inv ->> 'freeze')::int, 0); gap := case when pr.last_day is null then 0 else d - pr.last_day - 1 end;
    if pr.last_day = d - 1 then st := pr.streak + 1;
    elsif gap >= 1 and gap <= frz and pr.streak > 0 then st := pr.streak + 1; used := gap;      -- streak freezes cover the missed days
    else st := 1; end if;
    streak_up := true;
  end if;
  if first_today then daily := 25 + 5 * least(st, 7); end if;
  if pr.boost_until is not null and p_ts >= pr.boost_from and p_ts <= pr.boost_until then mult := greatest(pr.boost_mult, 1); end if;
  if is_bonus_day(d) then wk := true; mult := mult + 0.5; end if;      -- weekend: +50% XP, added on top of any booster (x2 booster -> x2.5, x3 -> x3.5)
  total := round((base + daily) * mult)::int;

  insert into xp_events (user_id, attempt_id, ts, day, xp, fresh, repeats, perfect, meta) values (p_user, p_attempt, p_ts, d, total, fresh_a, reps, fresh_a >= 10 and fresh_c = fresh_a,
    jsonb_build_object('subject', left(coalesce(p_data ->> 'subject', ''), 40), 'answered', ans, 'correct', fresh_c, 'base', base - acc, 'acc', acc, 'due', due_n, 'wavg', case when fresh_a > 0 then round(wa / fresh_a, 2) else 1 end, 'daily', daily, 'mult', mult, 'weekend', wk, 'freeze', used));
  if total > 0 then
    update profiles set xp = xp + total, streak = st, best_streak = greatest(best_streak, st),
                        last_day = case when streak_up then d else last_day end,
                        inv = case when used > 0 then jsonb_set(inv, '{freeze}', to_jsonb(frz - used)) else inv end
     where user_id = p_user;
    old_lv := level_of(pr.xp); new_lv := level_of(pr.xp + total);
    if p_emit and pr.share_activity <> 'off' then
      insert into activity (user_id, kind, data) values (p_user, 'quiz',
        case when pr.share_activity = 'full'
             then jsonb_build_object('xp', total, 'subject', p_data ->> 'subject', 'answered', fresh_a, 'pct', case when fresh_a > 0 then round(100.0 * fresh_c / fresh_a) else 0 end)
             else jsonb_build_object('xp', total) end);
      if new_lv > old_lv then insert into activity (user_id, kind, data) values (p_user, 'level', jsonb_build_object('level', new_lv)); end if;
      if streak_up and st in (3, 7, 14, 30, 60, 100) then insert into activity (user_id, kind, data) values (p_user, 'streak', jsonb_build_object('days', st)); end if;
    end if;
  end if;
  if ans >= 1 then perform streak_sync(p_user); end if;       -- the streak is always rebuilt from the days you were active, so out-of-order or bulk uploads cannot break it
  return total;
end $$;

create or replace function public.attempts_award() returns trigger language plpgsql security definer set search_path = public, pg_temp as $$
begin
  perform award_xp(new.user_id, new.id, new.data, to_timestamp(new.ts / 1000.0), now() - to_timestamp(new.ts / 1000.0) < interval '15 minutes');
  return new;
end $$;
drop trigger if exists attempts_award on public.attempts;
create trigger attempts_award after insert on public.attempts for each row execute function public.attempts_award();

-- ---------------------------------------------------------------------------------------------------------------
-- functions the browser calls (all check auth.uid())
-- ---------------------------------------------------------------------------------------------------------------
-- weekends (Saturday, Sunday) pay double XP
create or replace function public.is_bonus_day(p_d date) returns boolean language sql immutable as $$ select extract(isodow from p_d) in (6, 7) $$;

create or replace function public.social_me(p_tz int default 0) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; tz int := least(greatest(coalesce(p_tz, 0), -840), 840); dn int; sn int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me;
  if not found then return null; end if;
  if pr.tz_min <> tz then update profiles set tz_min = tz where user_id = me; pr.tz_min := tz; end if;
  perform settle_leagues(me, tz, true);
  perform grant_titles(me);
  dn := (select count(*) from chest_log where user_id = me and day = local_today(tz) and chest_log.tier like 'daily%');
  sn := (select count(*) from chest_log where user_id = me and day = local_today(tz) and chest_log.tier like 'silver%');
  return jsonb_build_object('username', pr.username, 'cls', pr.cls, 'title_key', pr.title_key, 'pattern', pr.card_pattern, 'cos', to_jsonb(pr.cos), 'cos_by_cls', pr.cos_by_cls, 'cos_have', to_jsonb(cos_have(me)), 'showcase', to_jsonb(pr.showcase), 'card_stats', to_jsonb(pr.card_stats), 'unlocked', (select to_jsonb(hidden_unlocked) from profiles where user_id = me),
    'titles', (select coalesce(jsonb_agg(jsonb_build_object('k', key, 'at', at) order by at), '[]'::jsonb) from user_titles where user_id = me), 'show_online', pr.show_online, 'display_name', pr.display_name, 'avatar', pr.avatar, 'discoverable', pr.discoverable,
    'share_activity', pr.share_activity, 'xp', pr.xp, 'level', level_of(pr.xp), 'streak', pr.streak, 'best_streak', pr.best_streak, 'last_day', pr.last_day,
    'today_xp', (select coalesce(sum(xp), 0) from xp_events where user_id = me and ts >= period_start('day', tz)),
    'week_xp',  (select coalesce(sum(xp), 0) from xp_events where user_id = me and ts >= period_start('week', tz)),
    'month_xp', (select coalesce(sum(xp), 0) from xp_events where user_id = me and ts >= period_start('month', tz)),
    'owned', (select to_jsonb(owned) from profiles where user_id = me), 'chat_theme', (select chat_theme from profiles where user_id = me), 'chat_bg', (select chat_bg from profiles where user_id = me),
    'chest', jsonb_build_object('goal', (dn + 1) * (150 + 25 * dn), 'n', dn + 1, 'done', dn, 'xp', (select coalesce(sum(xp), 0) from xp_events where user_id = me and day = local_today(tz) and kind <> 'chest'),
      'opened', false, 'step', 50,
      'reward', (select jsonb_build_object('kind', kind, 'key', key, 'rarity', rarity, 'xp', xp) from chest_log where user_id = me and day = local_today(tz) and chest_log.tier like 'daily%' order by at desc limit 1),
      'total', (select count(*) from chest_log where user_id = me)),
    'inv', pr.inv, 'boost', case when pr.boost_until is not null and pr.boost_until > now() then jsonb_build_object('mult', pr.boost_mult, 'until', (extract(epoch from pr.boost_until) * 1000)::bigint, 'from', (extract(epoch from pr.boost_from) * 1000)::bigint) end, 'loadouts', pr.loadouts, 'duels_cap', duel_cap(me, local_today(tz)), 'duels_used', (select count(*) from xp_events x where x.user_id = me and x.kind = 'duel' and x.day = local_today(tz)), 'boost', case when pr.boost_until > now() then jsonb_build_object('mult', pr.boost_mult, 'until', (extract(epoch from pr.boost_until) * 1000)::bigint) end,
    'silver', jsonb_build_object('goal', (sn + 1) * (450 + 25 * sn), 'n', least(sn + 1, 3), 'done', sn, 'max', 3, 'xp', (select coalesce(sum(xp), 0) from xp_events where user_id = me and day = local_today(tz) and kind <> 'chest'),
      'opened', sn >= 3,
      'reward', (select jsonb_build_object('kind', kind, 'key', key, 'rarity', rarity, 'xp', xp) from chest_log where user_id = me and day = local_today(tz) and chest_log.tier like 'silver%' order by at desc limit 1)),
    'global_rank', pr.global_rank, 'ranks', league_ranks(me, tz), 'weekend', is_bonus_day(local_today(tz)),
    'stats',    user_stats(me),
    'tiers',    (select coalesce(jsonb_object_agg(kind, tier), '{}'::jsonb) from league_state where user_id = me));
end $$;

create or replace function public.social_create_profile(p_username text, p_display text, p_avatar text, p_tz int, p_share text default 'basic') returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); u text := lower(trim(coalesce(p_username, '')));
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if u !~ '^[a-z0-9_]{3,20}$' then raise exception 'bad_username'; end if;
  if exists (select 1 from profiles where user_id = me) then raise exception 'profile_exists'; end if;
  if exists (select 1 from profiles where username = u) then raise exception 'username_taken'; end if;
  insert into profiles (user_id, username, display_name, avatar, tz_min, share_activity, xp)
  values (me, u, left(trim(coalesce(p_display, '')), 40), left(coalesce(p_avatar, ''), 400), least(greatest(coalesce(p_tz, 0), -840), 840),
          case when p_share in ('off', 'basic', 'full') then p_share else 'basic' end, 200);
  -- welcome bonus: 200 XP, and a 30 minute double-XP boost (not on weekends, which already pay double)
  insert into xp_events (user_id, attempt_id, ts, day, kind, xp, meta) values (me, 'welcome', now(), local_today(least(greatest(coalesce(p_tz, 0), -840), 840)), 'bonus', 200, '{"welcome":true}'::jsonb);
  if true then
    update profiles set boost_mult = 2, boost_from = now(), boost_until = now() + interval '30 minutes' where user_id = me;
  end if;
  return social_me(p_tz);
end $$;

create or replace function public.social_update_profile(p_username text, p_display text, p_avatar text, p_discoverable boolean, p_share text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); u text := lower(trim(coalesce(p_username, '')));
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  if u !~ '^[a-z0-9_]{3,20}$' then raise exception 'bad_username'; end if;
  if exists (select 1 from profiles where username = u and user_id <> me) then raise exception 'username_taken'; end if;
  update profiles set username = u, display_name = left(trim(coalesce(p_display, '')), 40), avatar = left(coalesce(p_avatar, ''), 400),
         discoverable = coalesce(p_discoverable, true), share_activity = case when p_share in ('off', 'basic', 'full') then p_share else share_activity end
   where user_id = me;
  return social_me((select tz_min from profiles where user_id = me));
end $$;

-- one-off: award XP for quiz history saved before the profile existed (idempotent; no feed entries)
create or replace function public.social_backfill() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); a record; got int := 0;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  for a in select id, ts, data from attempts where user_id = me order by ts asc loop
    got := got + award_xp(me, a.id, a.data, to_timestamp(a.ts / 1000.0), false);
  end loop;
  perform set_config('hub.quiet', '1', true); perform grant_titles(me); perform set_config('hub.quiet', '', true);   -- history is not news
  return jsonb_build_object('awarded', got);
end $$;

alter table public.profiles add column if not exists last_seen timestamptz;
alter table public.profiles add column if not exists show_online boolean not null default true;
create or replace function public.social_friends() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  return coalesce((select jsonb_agg(r order by r ->> 'status', lower(r ->> 'username')) from (
    select jsonb_build_object('username', o.username, 'display_name', o.display_name, 'avatar', o.avatar, 'status', f.status,
             'direction', case when f.requester = me then 'out' else 'in' end, 'since', f.created_at,
             'cls', o.cls, 'title_key', o.title_key, 'xp', case when f.status = 'accepted' then o.xp end, 'level', case when f.status = 'accepted' then level_of(o.xp) end,
             'streak', case when f.status = 'accepted' then o.streak end,
             'last_seen', case when f.status = 'accepted' and o.show_online then o.last_seen end, 'online', f.status = 'accepted' and o.show_online and o.last_seen > now() - interval '90 seconds') as r
      from friendships f join profiles o on o.user_id = case when f.requester = me then f.addressee else f.requester end
     where me in (f.requester, f.addressee)) t), '[]'::jsonb);
end $$;

create or replace function public.social_find(p_username text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); u text := lower(trim(coalesce(p_username, ''))); t profiles%rowtype; f friendships%rowtype; rel text := 'none';
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into t from profiles where username = u;
  if not found then return null; end if;
  if t.user_id = me then rel := 'self'; else
    select * into f from friendships where least(requester, addressee) = least(me, t.user_id) and greatest(requester, addressee) = greatest(me, t.user_id);
    if found then rel := case when f.status = 'accepted' then 'friend' when f.requester = me then 'pending_out' else 'pending_in' end;
    elsif not t.discoverable then return null; end if;
  end if;
  return jsonb_build_object('username', t.username, 'display_name', t.display_name, 'avatar', t.avatar, 'relation', rel);
end $$;

create or replace function public.social_request(p_username text) returns text
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); u text := lower(trim(coalesce(p_username, ''))); t profiles%rowtype; f friendships%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  select * into t from profiles where username = u;
  if not found then raise exception 'not_found'; end if;
  if t.user_id = me then raise exception 'self'; end if;
  select * into f from friendships where least(requester, addressee) = least(me, t.user_id) and greatest(requester, addressee) = greatest(me, t.user_id);
  if found then
    if f.status = 'pending' and f.addressee = me then update friendships set status = 'accepted' where id = f.id; return 'accepted'; end if;   -- they had already asked you
    return 'exists';
  end if;
  if not t.discoverable then raise exception 'not_found'; end if;
  if (select count(*) from friendships where requester = me and status = 'pending') >= 50 then raise exception 'too_many_requests'; end if;
  if (select count(*) from friendships where me in (requester, addressee) and status = 'accepted') >= 200 then raise exception 'too_many_friends'; end if;
  insert into friendships (requester, addressee) values (me, t.user_id);
  return 'sent';
end $$;

create or replace function public.social_respond(p_username text, p_accept boolean) returns text
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_username, '')));
  if t is null then raise exception 'not_found'; end if;
  if p_accept then
    update friendships set status = 'accepted' where requester = t and addressee = me and status = 'pending';
    if not found then raise exception 'not_found'; end if;
    return 'accepted';
  end if;
  delete from friendships where requester = t and addressee = me and status = 'pending';
  return 'declined';
end $$;

create or replace function public.social_remove(p_username text) returns text
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_username, '')));
  if t is null then return 'gone'; end if;
  delete from friendships where (requester = me and addressee = t) or (requester = t and addressee = me);
  return 'removed';
end $$;

create or replace function public.social_leaderboard(p_period text, p_tz int) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); tz int := least(greatest(coalesce(p_tz, 0), -840), 840); s timestamptz;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  s := period_start(case p_period when 'week' then 'week' when 'month' then 'month' else 'day' end, tz);
  return coalesce((select jsonb_agg(r order by (r ->> 'period_xp')::int desc, (r ->> 'xp')::bigint desc, r ->> 'username') from (
    select jsonb_build_object('username', p.username, 'display_name', p.display_name, 'avatar', p.avatar, 'cls', p.cls, 'title_key', p.title_key, 'xp', p.xp, 'level', level_of(p.xp), 'streak', p.streak,
             'is_me', p.user_id = me, 'period_xp', greatest(coalesce((select sum(e.xp) from xp_events e where e.user_id = p.user_id and e.ts >= s), 0) - coalesce((select case when l.spent_for = period_floor(case p_period when 'week' then 'week' when 'month' then 'month' else 'day' end, local_today(tz)) then l.spent end from league_state l where l.user_id = p.user_id and l.kind = case p_period when 'week' then 'week' when 'month' then 'month' else 'day' end), 0), 0),
             'tier', coalesce((select l.tier from league_state l where l.user_id = p.user_id and l.kind = case p_period when 'week' then 'week' when 'month' then 'month' else 'day' end), 0)) as r
      from profiles p
     where p.user_id = me or p.user_id in (select case when requester = me then addressee else requester end from friendships where status = 'accepted' and me in (requester, addressee))) t), '[]'::jsonb);
end $$;

create or replace function public.social_feed(p_limit int default 30) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  return coalesce((select jsonb_agg(r order by (r ->> 'ts') desc) from (
    select jsonb_build_object('id', a.id, 'ts', a.ts, 'kind', a.kind, 'data', a.data, 'username', p.username, 'display_name', p.display_name, 'avatar', p.avatar, 'is_me', p.user_id = me) as r
      from activity a join profiles p on p.user_id = a.user_id
     where (a.user_id = me or a.user_id in (select case when requester = me then addressee else requester end from friendships where status = 'accepted' and me in (requester, addressee)))
       and (a.user_id = me or p.share_activity <> 'off')
     order by a.ts desc limit least(greatest(coalesce(p_limit, 30), 1), 60)) t), '[]'::jsonb);
end $$;

-- one league ladder for the signed-in user: tier, this period's XP, both cut-offs, when the period ends, how the last one went
create or replace function public.social_leagues(p_tz int) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); tz int := least(greatest(coalesce(p_tz, 0), -840), 840); k text; out_ jsonb := '{}'::jsonb; st league_state%rowtype; c record; cur date; xp int; gross int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then return null; end if;
  perform settle_leagues(me, tz, true);
  foreach k in array array['day', 'week', 'month'] loop
    select * into st from league_state where user_id = me and kind = k;
    cur := period_floor(k, local_today(tz));
    select coalesce(sum(e.xp), 0) into xp from xp_events e where e.user_id = me and e.day >= cur and e.day < period_next(k, cur);
    gross := xp; if st.spent_for = cur then xp := greatest(xp - st.spent, 0); end if;
    select * into c from league_cut(k, st.tier);
    out_ := out_ || jsonb_build_object(k, jsonb_build_object('tier', st.tier, 'xp', xp, 'promote', c.promote, 'demote', c.demote, 'break_at', case when c.promote is not null then c.promote * 2 end, 'cashed', case when st.spent_for = cur then st.spent else 0 end,
      'last_result', st.last_result, 'last_xp', st.last_xp, 'freezes', st.freezes,
      'history', (select coalesce(jsonb_agg(jsonb_build_object('period', h.period, 'from', h.tier_from, 'to', h.tier_to, 'xp', h.xp, 'result', h.result) order by h.period desc), '[]'::jsonb) from league_history h where h.user_id = me and h.kind = k),
      'ends_at', ((period_next(k, cur)::timestamp - make_interval(mins => tz)) at time zone 'UTC'),
      'cuts', (select jsonb_agg(jsonb_build_array(x.promote, x.demote) order by t) from generate_series(0, 6) t, lateral league_cut(k, t) x)));
  end loop;
  return out_;
end $$;

-- what the last saved attempt earned (for the "+N XP" toast)
create or replace function public.social_last_award(p_attempt text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); e xp_events%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into e from xp_events where user_id = me and attempt_id = p_attempt;
  if not found then return null; end if;
  return jsonb_build_object('xp', e.xp, 'fresh', e.fresh, 'repeats', e.repeats);
end $$;

-- pick (or change) your class; unlocked at level 3
create or replace function public.social_set_class(p_class text) returns text
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then raise exception 'no_profile'; end if;
  if p_class is not null and p_class not in ('warrior', 'archer', 'wizard', 'engineer', 'striker') then raise exception 'bad_class'; end if;
  if p_class is not null and level_of(pr.xp) < 3 then raise exception 'class_locked'; end if;
  if p_class in ('engineer', 'striker') and not (p_class = any (pr.hidden_unlocked)) then raise exception 'class_secret'; end if;
  if pr.cls is not null and pr.cls is distinct from p_class then      -- remember what you wore, bring back what you wore in the new class
    update profiles set cos_by_cls = jsonb_set(cos_by_cls, array[pr.cls], to_jsonb(pr.cos), true) where user_id = me;
  end if;
  update profiles set cls = p_class,
         cos = case when p_class is null then '{}' else coalesce((select array_agg(x) from jsonb_array_elements_text(cos_by_cls -> p_class) x where x = any (cos_have(me))), '{}') end
   where user_id = me;
  if p_class is not null and pr.cls is null and pr.share_activity <> 'off' then
    insert into activity (user_id, kind, data) values (me, 'class', jsonb_build_object('cls', p_class));
  end if;
  return coalesce(p_class, '');
end $$;

-- card style: background pattern (new ones unlock with each tier) and up to five showcased titles
create or replace function public.social_set_card(p_pattern text, p_showcase text[]) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; sc text[] := coalesce(p_showcase, '{}'); k text;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then raise exception 'no_profile'; end if;
  if pattern_min_tier(p_pattern) is null then raise exception 'bad_pattern'; end if;
  if pattern_min_tier(p_pattern) = 99 then
    if not ('pat:' || p_pattern = any (pr.owned)) then raise exception 'pattern_locked'; end if;
  elsif pattern_min_tier(p_pattern) > least(9, (level_of(pr.xp) - 1) / 5) then raise exception 'pattern_locked'; end if;
  if cardinality(sc) > 5 or (select count(distinct x) from unnest(sc) x) <> cardinality(sc) then raise exception 'bad_showcase'; end if;
  foreach k in array sc loop
    if not exists (select 1 from user_titles where user_id = me and key = k) then raise exception 'title_locked'; end if;
  end loop;
  update profiles set card_pattern = p_pattern, showcase = sc where user_id = me;
end $$;

-- which stats the profile card shows (null = the default eight)
alter table public.profiles add column if not exists card_stats text[];
create or replace function public.social_set_card_stats(p_keys text[]) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); ks text[] := coalesce(p_keys, '{}'); k text;
  allowed text[] := array['streak','best_streak','quizzes','answered','correct','time','accuracy','subjects','titles','level','xp','uniq','active_days','best_day','perfect','chests','friends',
    'duels','duel_wins','duel_rate','duel_streak','duel_kos','duel_crits','read_total','read_best'];
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if cardinality(ks) > 8 or (select count(distinct x) from unnest(ks) x) <> cardinality(ks) then raise exception 'bad_stats'; end if;
  foreach k in array ks loop if not (k = any (allowed)) then raise exception 'bad_stats'; end if; end loop;
  update profiles set card_stats = case when cardinality(ks) = 0 then null else ks end where user_id = me;
end $$;

-- wear one of the titles you have earned (null clears it)
create or replace function public.social_set_title(p_key text) returns text
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if p_key is not null and not exists (select 1 from user_titles where user_id = me and key = p_key) then raise exception 'title_locked'; end if;
  update profiles set title_key = p_key where user_id = me;
  return coalesce(p_key, '');
end $$;

-- lifetime totals from the saved quiz attempts
create or replace function public.user_stats(p_user uuid) returns jsonb language plpgsql stable security definer set search_path = public, pg_temp as $$
declare a jsonb; ds jsonb := duel_stats(p_user);
begin
  select jsonb_build_object('quizzes', count(*), 'answered', coalesce(sum(least(greatest(coalesce((data ->> 'answered')::int, 0), 0), 200)), 0),
    'correct', coalesce(sum(least(greatest(coalesce((data ->> 'correct')::int, 0), 0), 200)), 0),
    'secs', coalesce(sum(least(greatest(coalesce((data ->> 'secs')::numeric, 0), 0), 14400)), 0)::bigint,
    'subjects', count(distinct subject)) into a from attempts where user_id = p_user;
  return a || jsonb_build_object(
    'duels', (ds ->> 'played')::int, 'duel_wins', (ds ->> 'wins')::int, 'duel_streak', (ds ->> 'streak')::int, 'duel_kos', (ds ->> 'kos')::int, 'duel_crits', (ds ->> 'crits')::int,
    'uniq', (select count(distinct qid) from xp_questions where user_id = p_user),
    'read_secs', (select coalesce(sum(secs), 0) from read_log where user_id = p_user),
    'read_best', (select coalesce(max(secs), 0) from read_log where user_id = p_user),
    'active_days', (select count(distinct day) from xp_events where user_id = p_user and xp > 0),
    'best_day', (select coalesce(max(x), 0) from (select sum(xp) x from xp_events where user_id = p_user and kind <> 'chest' group by day) t),
    'chests', (select count(*) from chest_log where user_id = p_user),
    'perfect', (select count(*) from xp_events where user_id = p_user and perfect),
    'friends', (select count(*) from friendships where status = 'accepted' and p_user in (requester, addressee)));
end $$;

-- someone's profile card: friends (and you) get everything, others found by username get the basic card
create or replace function public.social_card(p_username text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); u text := lower(trim(coalesce(p_username, ''))); t profiles%rowtype; f friendships%rowtype; rel text := 'none'; full_ boolean;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into t from profiles where username = u;
  if not found then return null; end if;
  if t.user_id = me then rel := 'self'; else
    select * into f from friendships where least(requester, addressee) = least(me, t.user_id) and greatest(requester, addressee) = greatest(me, t.user_id);
    if found then rel := case when f.status = 'accepted' then 'friend' when f.requester = me then 'pending_out' else 'pending_in' end;
    elsif not t.discoverable then return null; end if;
  end if;
  full_ := rel in ('self', 'friend');
  return jsonb_build_object('username', t.username, 'display_name', t.display_name, 'avatar', t.avatar, 'relation', rel, 'cls', t.cls, 'title_key', t.title_key, 'pattern', t.card_pattern, 'cos', to_jsonb(t.cos), 'showcase', to_jsonb(t.showcase), 'card_stats', to_jsonb(t.card_stats),
    'level', level_of(t.xp), 'xp', case when full_ then t.xp end, 'streak', case when full_ then t.streak end, 'best_streak', case when full_ then t.best_streak end,
    'tiers', (select coalesce(jsonb_object_agg(kind, tier), '{}'::jsonb) from league_state where user_id = t.user_id),
    'ranks', case when full_ then league_ranks(t.user_id, t.tz_min) end,
    'titles', (select coalesce(jsonb_agg(jsonb_build_object('k', key, 'at', at) order by at), '[]'::jsonb) from user_titles where user_id = t.user_id),
    'stats', case when full_ then user_stats(t.user_id) end);
end $$;

-- ---------------------------------------------------------------------------------------------------------------
-- chat: friends only. Messages are never readable directly; these functions check the friendship every time.
-- ---------------------------------------------------------------------------------------------------------------
create or replace function public.are_friends(a uuid, b uuid) returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select exists (select 1 from friendships where status = 'accepted' and least(requester, addressee) = least(a, b) and greatest(requester, addressee) = greatest(a, b)) $$;

create or replace function public.chat_can_read(p_name text) returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select auth.uid() is not null and (
    (storage.foldername(p_name))[1] = auth.uid()::text
    or exists (select 1 from messages m where m.att ->> 'path' = p_name and not m.deleted and auth.uid() in (m.sender, m.recipient) and are_friends(m.sender, m.recipient))) $$;

create or replace function public.social_send(p_to text, p_body text, p_att jsonb default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid; b text := coalesce(p_body, ''); a jsonb := null; m messages%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_to, '')));
  if t is null or not are_friends(me, t) then raise exception 'not_friends'; end if;
  if char_length(b) > 2000 then raise exception 'too_long'; end if;
  if p_att is not null then
    if jsonb_typeof(p_att) <> 'object' or (p_att ->> 'path') is null or (p_att ->> 'path') not like (me::text || '/%') or position('..' in (p_att ->> 'path')) > 0 then raise exception 'bad_attachment'; end if;
    a := jsonb_build_object('path', p_att ->> 'path', 'name', left(coalesce(p_att ->> 'name', 'file'), 120), 'type', left(coalesce(p_att ->> 'type', ''), 80),
                            'size', least(greatest(coalesce((p_att ->> 'size')::bigint, 0), 0), 10485760));
  end if;
  if btrim(b) = '' and a is null then raise exception 'empty'; end if;
  if (select count(*) from messages where sender = me and created_at > now() - interval '1 minute') >= 30 then raise exception 'rate_limited'; end if;
  insert into messages (sender, recipient, body, att) values (me, t, b, a) returning * into m;
  return jsonb_build_object('id', m.id, 'mine', true, 'body', m.body, 'att', m.att, 'at', m.created_at, 'read', false, 'deleted', false, 'kind', 'msg', 'meta', null, 'edited', false, 'reactions', '[]'::jsonb);
end $$;

-- every friend with the latest message and the number of unread ones
create or replace function public.social_inbox() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  return coalesce((select jsonb_agg(x order by (x ->> 'last_at') desc nulls last, x ->> 'username') from (
    select jsonb_build_object('username', p.username, 'display_name', p.display_name, 'avatar', p.avatar, 'cls', p.cls,
      'last_body', case when l.id is null then null when l.deleted then '' when l.kind = 'cheer' then (case when l.meta ->> 'k' = 'nudge' then '👊 Nudge' else '🎉 Cheer' end) else left(l.body, 80) end, 'last_att', l.att is not null and not coalesce(l.deleted, false),
      'last_mine', l.sender = me, 'last_at', l.created_at,
      'last_seen', case when p.show_online then p.last_seen end, 'online', p.show_online and p.last_seen > now() - interval '90 seconds',
      'unread', (select count(*) from messages u where u.sender = p.user_id and u.recipient = me and u.read_at is null and not u.deleted)) as x
    from friendships f join profiles p on p.user_id = case when f.requester = me then f.addressee else f.requester end
    left join lateral (select * from messages m where least(m.sender, m.recipient) = least(me, p.user_id) and greatest(m.sender, m.recipient) = greatest(me, p.user_id) order by m.id desc limit 1) l on true
    where f.status = 'accepted' and me in (f.requester, f.addressee)) q), '[]'::jsonb);
end $$;

-- a conversation: the latest p_limit messages, or only those after p_after (for polling)
create or replace function public.social_thread(p_with text, p_after bigint default 0, p_limit int default 60) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid; lim int := least(greatest(coalesce(p_limit, 60), 1), 200);
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_with, '')));
  if t is null or not are_friends(me, t) then raise exception 'not_friends'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', id, 'mine', sender = me, 'th', (select pf.chat_theme from profiles pf where pf.user_id = z.sender), 'body', case when deleted then '' else body end, 'att', case when deleted then null else att end,
            'at', created_at, 'read', read_at is not null, 'deleted', deleted, 'kind', kind, 'meta', meta, 'edited', edited_at is not null,
            'reactions', case when deleted then '[]'::jsonb else coalesce((select jsonb_agg(jsonb_build_object('e', e, 'n', n, 'mine', mine) order by first_at) from (
                select r.emoji as e, count(*) as n, bool_or(r.user_id = me) as mine, min(r.created_at) as first_at from message_reactions r where r.message_id = z.id group by r.emoji) rr), '[]'::jsonb) end) order by id) from (
      select * from messages m where least(m.sender, m.recipient) = least(me, t) and greatest(m.sender, m.recipient) = greatest(me, t)
        and (coalesce(p_after, 0) = 0 or m.id > p_after) order by m.id desc limit lim) z), '[]'::jsonb);
end $$;

create or replace function public.social_mark_read(p_with text) returns int
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid; n int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_with, '')));
  if t is null then return 0; end if;
  update messages set read_at = now() where sender = t and recipient = me and read_at is null;
  get diagnostics n = row_count; return n;
end $$;

create or replace function public.social_unread() returns int language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  return (select count(*) from messages where recipient = me and read_at is null and not deleted and are_friends(sender, recipient));
end $$;

create or replace function public.social_delete_msg(p_id bigint) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); n int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  update messages set deleted = true, body = '' where id = p_id and sender = me and not deleted;
  get diagnostics n = row_count; return n = 1;
end $$;

create or replace function public.social_edit_msg(p_id bigint, p_body text) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); b text := btrim(coalesce(p_body, '')); n int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if char_length(b) > 2000 then raise exception 'too_long'; end if;
  if b = '' and not exists (select 1 from messages where id = p_id and att is not null) then raise exception 'empty'; end if;
  update messages set body = b, edited_at = now() where id = p_id and sender = me and not deleted and kind = 'msg' and body is distinct from b;
  get diagnostics n = row_count; return n = 1;
end $$;

-- toggles your reaction on a message of a conversation you are in (friends only)
create or replace function public.social_react(p_id bigint, p_emoji text) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); m messages%rowtype; e text := btrim(coalesce(p_emoji, ''));
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if e = '' or char_length(e) > 12 or e ~ '[A-Za-z0-9<>&"'']' then raise exception 'bad_emoji'; end if;
  select * into m from messages where id = p_id and not deleted and me in (sender, recipient);
  if m.id is null or not are_friends(m.sender, m.recipient) then raise exception 'not_friends'; end if;
  if exists (select 1 from message_reactions where message_id = p_id and user_id = me and emoji = e) then
    delete from message_reactions where message_id = p_id and user_id = me and emoji = e; return false;
  end if;
  if (select count(*) from message_reactions where message_id = p_id and user_id = me) >= 8 then raise exception 'too_many_reactions'; end if;
  insert into message_reactions (message_id, user_id, emoji) values (p_id, me, e); return true;
end $$;

-- ---------------------------------------------------------------------------------------------------------------
-- daily chest: earn 150 XP in a day (your day), open it once, get a random cosmetic or title you do not own yet
-- ---------------------------------------------------------------------------------------------------------------
-- COSMETICS-BEGIN (generated by tools/gen_cosmetics.py)
create or replace function public.cos_catalog() returns table (id text, cls text, slot text, rarity text, req text) language sql immutable as $$
  select * from (values
    ('warrior_plume','warrior','head','common','tier:1'),
    ('warrior_horns','warrior','head','rare','title:duel_win_5'),
    ('warrior_laurel','warrior','head','epic','chest'),
    ('warrior_cape','warrior','back','common','tier:2'),
    ('warrior_banner','warrior','back','rare','title:duel_win_25'),
    ('warrior_axes','warrior','back','epic','title:duel_ko_10'),
    ('warrior_medal','warrior','chest','common','tier:3'),
    ('warrior_pauldrons','warrior','chest','rare','chest'),
    ('warrior_embers','warrior','aura','rare','tier:4'),
    ('warrior_bloodmoon','warrior','aura','legendary','tier:6'),
    ('warrior_flameblade','warrior','weapon','rare','tier:5'),
    ('warrior_hammer','warrior','weapon','epic','title:duel_win_50'),
    ('warrior_moonblade','warrior','weapon','legendary','chest'),
    ('warrior_crest','warrior','head','common','tier:2'),
    ('warrior_ironcrown','warrior','head','rare','chest'),
    ('warrior_dragonhelm','warrior','head','legendary','tier:7'),
    ('warrior_backshield','warrior','back','rare','tier:4'),
    ('warrior_dragonwings','warrior','back','legendary','chest'),
    ('warrior_phoenixmantle','warrior','chest','epic','title:duel_phoenix'),
    ('warrior_thunder','warrior','aura','epic','chest'),
    ('warrior_critsparks','warrior','aura','rare','title:duel_crit_10'),
    ('warrior_longsword','warrior','weapon','common','tier:3'),
    ('warrior_battleaxe','warrior','weapon','epic','title:duel_regular'),
    ('warrior_frosthelm','warrior','head','rare','tier:5'),
    ('warrior_frostmantle','warrior','back','epic','chest'),
    ('warrior_rimeplate','warrior','chest','rare','title:streak_7'),
    ('warrior_blizzard','warrior','aura','epic','tier:6'),
    ('warrior_glacier','warrior','weapon','legendary','chest'),
    ('warrior_kabuto','warrior','head','rare','title:duel_win_25'),
    ('warrior_sashimono','warrior','back','epic','chest'),
    ('warrior_doarmor','warrior','chest','rare','title:lv_30'),
    ('warrior_sakura','warrior','aura','epic','title:polymath'),
    ('warrior_katana','warrior','weapon','legendary','chest'),
    ('warrior_bandana','warrior','head','common','tier:1'),
    ('warrior_travelcloak','warrior','back','common','tier:2'),
    ('warrior_studbelt','warrior','chest','common','tier:2'),
    ('warrior_club','warrior','weapon','common','tier:1'),
    ('warrior_greathelm','warrior','head','rare','tier:5'),
    ('warrior_coif','warrior','chest','rare','chest'),
    ('warrior_spear','warrior','weapon','rare','chest'),
    ('warrior_fervor','warrior','aura','epic','chest'),
    ('warrior_sunhelm','warrior','head','epic','tier:8'),
    ('warrior_ivorycape','warrior','back','epic','tier:8'),
    ('warrior_goldplate','warrior','chest','epic','tier:8'),
    ('warrior_halosun','warrior','aura','legendary','tier:9'),
    ('warrior_suncleaver','warrior','weapon','legendary','tier:9'),
    ('warrior_laurelcrown','warrior','head','legendary','tier:9'),
    ('archer_feather','archer','head','common','tier:1'),
    ('archer_leafcrown','archer','head','rare','title:early_bird'),
    ('archer_falcon','archer','head','epic','chest'),
    ('archer_quiver','archer','back','common','tier:2'),
    ('archer_windcloak','archer','back','rare','title:perfectionist'),
    ('archer_wings','archer','back','epic','title:q_1000'),
    ('archer_bandolier','archer','chest','common','tier:3'),
    ('archer_brooch','archer','chest','rare','chest'),
    ('archer_leaffall','archer','aura','rare','tier:4'),
    ('archer_gale','archer','aura','legendary','tier:6'),
    ('archer_vinebow','archer','weapon','rare','tier:5'),
    ('archer_crystalbow','archer','weapon','epic','title:streak_7'),
    ('archer_sunbow','archer','weapon','legendary','chest'),
    ('archer_hood','archer','head','common','tier:2'),
    ('archer_antlers','archer','head','rare','chest'),
    ('archer_phoenixplume','archer','head','legendary','tier:7'),
    ('archer_bowback','archer','back','rare','tier:4'),
    ('archer_flamewings','archer','back','legendary','chest'),
    ('archer_eaglepauldron','archer','chest','epic','title:lv_30'),
    ('archer_glade','archer','aura','epic','chest'),
    ('archer_arrowfield','archer','aura','rare','title:streak_3'),
    ('archer_shortbow','archer','weapon','common','tier:3'),
    ('archer_thornbow','archer','weapon','epic','title:q_100'),
    ('archer_duskhood','archer','head','rare','tier:5'),
    ('archer_ravencloak','archer','back','epic','chest'),
    ('archer_moonsash','archer','chest','rare','title:q_1000'),
    ('archer_fireflies','archer','aura','epic','tier:6'),
    ('archer_moonbow','archer','weapon','legendary','chest'),
    ('archer_antlerwreath','archer','head','rare','title:duel_win_25'),
    ('archer_leafcape','archer','back','epic','chest'),
    ('archer_barkplate','archer','chest','rare','title:lv_30'),
    ('archer_pollen','archer','aura','epic','title:polymath'),
    ('archer_vinebow','archer','weapon','legendary','chest'),
    ('archer_beret','archer','head','common','tier:1'),
    ('archer_satchel','archer','back','common','tier:2'),
    ('archer_arrowband','archer','chest','common','tier:2'),
    ('archer_knife','archer','weapon','common','tier:3'),
    ('archer_scope','archer','head','rare','tier:5'),
    ('archer_crossbow','archer','weapon','rare','chest'),
    ('archer_huntermantle','archer','back','rare','title:q_100'),
    ('archer_windstep','archer','aura','epic','chest'),
    ('archer_constellation','archer','head','epic','tier:8'),
    ('archer_nightcloak','archer','back','epic','tier:8'),
    ('archer_starmantle','archer','chest','epic','tier:8'),
    ('archer_moonlitgale','archer','aura','legendary','tier:9'),
    ('archer_lunarbow','archer','weapon','legendary','tier:9'),
    ('archer_stagantlers','archer','head','legendary','tier:9'),
    ('wizard_crescent','wizard','head','common','tier:1'),
    ('wizard_starhalo','wizard','head','rare','title:night_owl'),
    ('wizard_owl','wizard','head','epic','chest'),
    ('wizard_starcloak','wizard','back','common','tier:2'),
    ('wizard_tome','wizard','back','rare','title:polymath'),
    ('wizard_arcanewings','wizard','back','epic','title:lv_20'),
    ('wizard_amulet','wizard','chest','common','tier:3'),
    ('wizard_runecollar','wizard','chest','rare','chest'),
    ('wizard_runecircle','wizard','aura','rare','tier:4'),
    ('wizard_orbs','wizard','aura','legendary','tier:6'),
    ('wizard_crook','wizard','weapon','rare','tier:5'),
    ('wizard_moonstaff','wizard','weapon','epic','title:omnivore'),
    ('wizard_starstaff','wizard','weapon','legendary','chest'),
    ('wizard_hatband','wizard','head','common','tier:2'),
    ('wizard_thirdeye','wizard','head','rare','chest'),
    ('wizard_astral','wizard','head','legendary','tier:7'),
    ('wizard_ghost','wizard','back','rare','tier:4'),
    ('wizard_constellation','wizard','back','legendary','chest'),
    ('wizard_healsash','wizard','chest','epic','title:duel_medic'),
    ('wizard_starfall','wizard','aura','epic','chest'),
    ('wizard_manamist','wizard','aura','rare','title:streak_3'),
    ('wizard_apprentice','wizard','weapon','common','tier:3'),
    ('wizard_dragonstaff','wizard','weapon','epic','title:chest_30'),
    ('wizard_voidcrown','wizard','head','rare','tier:5'),
    ('wizard_voidrift','wizard','back','epic','chest'),
    ('wizard_voidheart','wizard','chest','rare','title:lv_20'),
    ('wizard_horizon','wizard','aura','epic','tier:6'),
    ('wizard_singularity','wizard','weapon','legendary','chest'),
    ('wizard_alchhat','wizard','head','rare','title:duel_win_25'),
    ('wizard_cauldronpack','wizard','back','epic','chest'),
    ('wizard_vialbelt','wizard','chest','rare','title:lv_30'),
    ('wizard_alchemist','wizard','aura','epic','title:polymath'),
    ('wizard_flaskstaff','wizard','weapon','legendary','chest'),
    ('wizard_flowerpin','wizard','head','common','tier:1'),
    ('wizard_quillpack','wizard','back','common','tier:2'),
    ('wizard_wizscarf','wizard','chest','common','tier:2'),
    ('wizard_birchwand','wizard','weapon','common','tier:1'),
    ('wizard_spectacles','wizard','head','rare','tier:5'),
    ('wizard_crystalball','wizard','weapon','rare','chest'),
    ('wizard_runemantle','wizard','back','rare','title:q_100'),
    ('wizard_sparkstorm','wizard','aura','epic','chest'),
    ('wizard_starcrown','wizard','head','epic','tier:8'),
    ('wizard_orbitbook','wizard','back','epic','tier:8'),
    ('wizard_runesash','wizard','chest','epic','tier:8'),
    ('wizard_galaxyveil','wizard','aura','legendary','tier:9'),
    ('wizard_cosmosstaff','wizard','weapon','legendary','tier:9'),
    ('wizard_twinhalo','wizard','head','legendary','tier:9'),
    ('engineer_goggles','engineer','head','common','tier:1'),
    ('engineer_propeller','engineer','head','rare','title:marathon'),
    ('engineer_antenna','engineer','head','epic','chest'),
    ('engineer_gearpack','engineer','back','common','tier:2'),
    ('engineer_jetpack','engineer','back','rare','title:hours_10'),
    ('engineer_drone','engineer','back','epic','title:chest_10'),
    ('engineer_toolbelt','engineer','chest','common','tier:3'),
    ('engineer_core','engineer','chest','rare','chest'),
    ('engineer_sparks','engineer','aura','rare','tier:4'),
    ('engineer_hologram','engineer','aura','legendary','tier:6'),
    ('engineer_goldwrench','engineer','weapon','rare','tier:5'),
    ('engineer_plasma','engineer','weapon','epic','title:lv_30'),
    ('engineer_tesla','engineer','weapon','legendary','chest'),
    ('engineer_hardhat','engineer','head','common','tier:2'),
    ('engineer_weldmask','engineer','head','rare','chest'),
    ('engineer_holovisor','engineer','head','legendary','tier:7'),
    ('engineer_solar','engineer','back','rare','tier:4'),
    ('engineer_mecharms','engineer','back','legendary','chest'),
    ('engineer_harness','engineer','chest','epic','title:streak_7'),
    ('engineer_orbitgears','engineer','aura','epic','chest'),
    ('engineer_steam','engineer','aura','rare','title:streak_3'),
    ('engineer_steelwrench','engineer','weapon','common','tier:3'),
    ('engineer_lasertorch','engineer','weapon','epic','title:q_100'),
    ('engineer_tophat','engineer','head','rare','tier:5'),
    ('engineer_steampack','engineer','back','epic','chest'),
    ('engineer_gaugevest','engineer','chest','rare','title:hours_10'),
    ('engineer_steamvents','engineer','aura','epic','tier:6'),
    ('engineer_teslawrench','engineer','weapon','legendary','chest'),
    ('engineer_gearcrown','engineer','head','rare','title:duel_win_25'),
    ('engineer_clockwings','engineer','back','epic','chest'),
    ('engineer_chronometer','engineer','chest','rare','title:lv_30'),
    ('engineer_gearring','engineer','aura','epic','title:polymath'),
    ('engineer_pendulum','engineer','weapon','legendary','chest'),
    ('engineer_minelamp','engineer','head','common','tier:1'),
    ('engineer_cablepack','engineer','back','common','tier:2'),
    ('engineer_apron','engineer','chest','common','tier:2'),
    ('engineer_mallet','engineer','weapon','common','tier:1'),
    ('engineer_headset','engineer','head','rare','tier:5'),
    ('engineer_solder','engineer','weapon','rare','chest'),
    ('engineer_circuitvest','engineer','chest','rare','title:q_100'),
    ('engineer_staticfield','engineer','aura','epic','chest'),
    ('engineer_hudvisor','engineer','head','epic','tier:8'),
    ('engineer_dronepair','engineer','back','epic','tier:8'),
    ('engineer_arccore','engineer','chest','epic','tier:8'),
    ('engineer_gearhalo','engineer','aura','legendary','tier:9'),
    ('engineer_plasmaspanner','engineer','weapon','legendary','tier:9'),
    ('engineer_mechcrest','engineer','head','legendary','tier:9'),
    ('striker_headband','striker','head','common','tier:1'),
    ('striker_mohawk','striker','head','rare','title:duel_streak_3'),
    ('striker_flamecrest','striker','head','epic','chest'),
    ('striker_gymbag','striker','back','common','tier:2'),
    ('striker_gloves','striker','back','rare','title:flawless'),
    ('striker_shockcape','striker','back','epic','title:duel_untouched'),
    ('striker_dogtags','striker','chest','common','tier:3'),
    ('striker_belt','striker','chest','rare','chest'),
    ('striker_dust','striker','aura','rare','tier:4'),
    ('striker_lightning','striker','aura','legendary','tier:6'),
    ('striker_redgloves','striker','weapon','rare','tier:5'),
    ('striker_spikes','striker','weapon','epic','title:duel_streak_5'),
    ('striker_goldgloves','striker','weapon','legendary','chest'),
    ('striker_headgear','striker','head','common','tier:2'),
    ('striker_ninja','striker','head','rare','chest'),
    ('striker_dragonhair','striker','head','legendary','tier:7'),
    ('striker_rope','striker','back','rare','tier:4'),
    ('striker_spiritdragon','striker','back','legendary','chest'),
    ('striker_blackbelt','striker','chest','epic','title:hype'),
    ('striker_chirings','striker','aura','epic','chest'),
    ('striker_mats','striker','aura','rare','title:streak_3'),
    ('striker_blueglove','striker','weapon','common','tier:3'),
    ('striker_flamefists','striker','weapon','epic','title:duel_phoenix'),
    ('striker_neonvisor','striker','head','rare','tier:5'),
    ('striker_neonstream','striker','back','epic','chest'),
    ('striker_arcreactor','striker','chest','rare','title:duel_win_50'),
    ('striker_neongrid','striker','aura','epic','tier:6'),
    ('striker_plasmafists','striker','weapon','legendary','chest'),
    ('striker_kasa','striker','head','rare','title:duel_win_25'),
    ('striker_windscarf','striker','back','epic','chest'),
    ('striker_prayerbeads','striker','chest','rare','title:lv_30'),
    ('striker_qiaura','striker','aura','epic','title:polymath'),
    ('striker_windstaff','striker','weapon','legendary','chest'),
    ('striker_shades','striker','head','common','tier:1'),
    ('striker_towel','striker','back','common','tier:2'),
    ('striker_wraps','striker','weapon','common','tier:1'),
    ('striker_sash','striker','chest','common','tier:2'),
    ('striker_topknot','striker','head','rare','tier:5'),
    ('striker_nunchaku','striker','weapon','rare','chest'),
    ('striker_furcollar','striker','back','rare','title:duel_win_10'),
    ('striker_impact','striker','aura','epic','chest'),
    ('striker_flamebrow','striker','head','epic','tier:8'),
    ('striker_chiplumes','striker','back','epic','tier:8'),
    ('striker_emberobi','striker','chest','epic','tier:8'),
    ('striker_fireaura','striker','aura','legendary','tier:9'),
    ('striker_dragonfist','striker','weapon','legendary','tier:9'),
    ('striker_dragonmask','striker','head','legendary','tier:9'),
    ('warrior_catk_inferno','warrior','catk','rare','tier:3'),
    ('warrior_catk_frost','warrior','catk','rare','tier:4'),
    ('warrior_catk_storm','warrior','catk','epic','chest'),
    ('warrior_catk_void','warrior','catk','epic','chest'),
    ('warrior_catk_sakura','warrior','catk','legendary','chest'),
    ('warrior_cheal_sunbeam','warrior','cheal','rare','tier:3'),
    ('warrior_cheal_bloom','warrior','cheal','rare','tier:4'),
    ('warrior_cheal_aurora','warrior','cheal','epic','chest'),
    ('warrior_cheal_starfall','warrior','cheal','epic','chest'),
    ('warrior_cheal_moonlit','warrior','cheal','legendary','chest'),
    ('archer_catk_inferno','archer','catk','rare','tier:3'),
    ('archer_catk_frost','archer','catk','rare','tier:4'),
    ('archer_catk_storm','archer','catk','epic','chest'),
    ('archer_catk_void','archer','catk','epic','chest'),
    ('archer_catk_sakura','archer','catk','legendary','chest'),
    ('archer_cheal_sunbeam','archer','cheal','rare','tier:3'),
    ('archer_cheal_bloom','archer','cheal','rare','tier:4'),
    ('archer_cheal_aurora','archer','cheal','epic','chest'),
    ('archer_cheal_starfall','archer','cheal','epic','chest'),
    ('archer_cheal_moonlit','archer','cheal','legendary','chest'),
    ('wizard_catk_inferno','wizard','catk','rare','tier:3'),
    ('wizard_catk_frost','wizard','catk','rare','tier:4'),
    ('wizard_catk_storm','wizard','catk','epic','chest'),
    ('wizard_catk_void','wizard','catk','epic','chest'),
    ('wizard_catk_sakura','wizard','catk','legendary','chest'),
    ('wizard_cheal_sunbeam','wizard','cheal','rare','tier:3'),
    ('wizard_cheal_bloom','wizard','cheal','rare','tier:4'),
    ('wizard_cheal_aurora','wizard','cheal','epic','chest'),
    ('wizard_cheal_starfall','wizard','cheal','epic','chest'),
    ('wizard_cheal_moonlit','wizard','cheal','legendary','chest'),
    ('engineer_catk_inferno','engineer','catk','rare','tier:3'),
    ('engineer_catk_frost','engineer','catk','rare','tier:4'),
    ('engineer_catk_storm','engineer','catk','epic','chest'),
    ('engineer_catk_void','engineer','catk','epic','chest'),
    ('engineer_catk_sakura','engineer','catk','legendary','chest'),
    ('engineer_cheal_sunbeam','engineer','cheal','rare','tier:3'),
    ('engineer_cheal_bloom','engineer','cheal','rare','tier:4'),
    ('engineer_cheal_aurora','engineer','cheal','epic','chest'),
    ('engineer_cheal_starfall','engineer','cheal','epic','chest'),
    ('engineer_cheal_moonlit','engineer','cheal','legendary','chest'),
    ('striker_catk_inferno','striker','catk','rare','tier:3'),
    ('striker_catk_frost','striker','catk','rare','tier:4'),
    ('striker_catk_storm','striker','catk','epic','chest'),
    ('striker_catk_void','striker','catk','epic','chest'),
    ('striker_catk_sakura','striker','catk','legendary','chest'),
    ('striker_cheal_sunbeam','striker','cheal','rare','tier:3'),
    ('striker_cheal_bloom','striker','cheal','rare','tier:4'),
    ('striker_cheal_aurora','striker','cheal','epic','chest'),
    ('striker_cheal_starfall','striker','cheal','epic','chest'),
    ('striker_cheal_moonlit','striker','cheal','legendary','chest')) v (id, cls, slot, rarity, req) $$;
-- COSMETICS-END

-- consumables (only the daily chest gives them)
create or replace function public.item_catalog() returns table (key text, rarity text) language sql immutable as $$
  select * from (values ('freeze','common'), ('xp2_30','common'), ('freeze2','rare'), ('xp2_90','rare'), ('lucky','rare'), ('xp3_60','epic'), ('xp3_180','legendary'), ('arena','rare'), ('lfreeze','rare')) v (key, rarity) $$;

create or replace function public.chest_items() returns table (item text, rarity text) language sql immutable as $$
  select * from (values
    ('theme:ocean','common'), ('theme:forest','common'), ('theme:berry','common'), ('theme:sunset','rare'), ('theme:midnight','rare'), ('theme:mono','rare'), ('theme:aurora','epic'), ('theme:gold','legendary'),
    ('bg:dots','common'), ('bg:paper','common'), ('bg:grid','common'), ('bg:waves','rare'), ('bg:stars','rare'), ('bg:blueprint','rare'), ('bg:night','epic'),
    ('theme:steel','common'), ('theme:crimson','rare'), ('theme:ember','rare'), ('theme:venom','epic'), ('theme:champion','legendary'),
    ('bg:shields','rare'), ('bg:arena','rare'), ('bg:blades','epic'), ('bg:colosseum','epic'), ('bg:lava','legendary'),
    ('pat:blades','rare'), ('pat:shields','rare'), ('pat:arenaring','epic'), ('pat:flames','epic'), ('pat:crowns','legendary'),
    ('title:rare_gauntlet','rare'), ('title:rare_ghost','epic'), ('title:rare_warbanner','legendary'),
    ('pat:topo','rare'), ('pat:bubbles','rare'), ('pat:pixels','epic'), ('pat:lightning','epic'), ('pat:galaxy','legendary'),
    ('pat:rain','rare'),
    ('pat:snowfall','rare'),
    ('pat:twinkle','rare'),
    ('pat:pulsegrid','rare'),
    ('pat:embers','epic'),
    ('pat:ripples','epic'),
    ('pat:drift','epic'),
    ('pat:sweep','epic'),
    ('pat:scanner','epic'),
    ('pat:matrix','epic'),
    ('pat:confetti','legendary'),
    ('pat:orbits','legendary'),
    ('pat:aurorafl','legendary'),
    ('bg:rain','rare'),
    ('bg:snow','rare'),
    ('bg:cloudsbg','rare'),
    ('bg:petals','rare'),
    ('bg:starfield','epic'),
    ('bg:bubblesbg','epic'),
    ('bg:confettibg','epic'),
    ('bg:fireflybg','epic'),
    ('bg:sunsetwave','epic'),
    ('bg:aurorabg','legendary'),
    ('bg:matrixbg','legendary'),
    ('bg:neongrid','legendary'),
    ('bg:embersbg','legendary'),
    ('theme:rainbow','legendary'),
    ('theme:neon','epic'),
    ('theme:magma','epic'),
    ('theme:current','rare'),
    ('theme:candy','rare'),
    ('theme:toxic','epic'),
    ('theme:sunrise','rare'),
    ('theme:nebula','legendary'),
    ('theme:glacier','epic'),
    ('theme:gilded','legendary'),
    ('theme:chrome','epic'),
    ('theme:rosegold','rare'),
    ('theme:emeraldshine','epic'),
    ('title:rare_clover','rare'), ('title:rare_lucky','rare'), ('title:rare_stardust','epic'), ('title:rare_ticket','epic'), ('title:rare_jackpot','legendary')) v (item, rarity)
  union all select 'cos:' || c.id, c.rarity from cos_catalog() c where c.req = 'chest' $$;

drop function if exists public.social_open_chest();
create or replace function public.social_open_chest(p_tier text default 'daily') returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; today date; xpd int; r double precision; b double precision; rar text; want int; pick text; prk text;
        goal int; n int := 0; ctier text; ik text; amt int; res jsonb;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then raise exception 'no_profile'; end if;
  today := local_today(pr.tz_min);
  if p_tier = 'silver' then      -- up to 3 a day, each costs 50 XP more than the last: 450, then 950, then 1500 XP earned today
    select count(*) into n from chest_log where user_id = me and day = today and chest_log.tier like 'silver%';
    if n >= 3 then raise exception 'chest_opened'; end if;
    goal := 450 * (n + 1) + 25 * n * (n + 1); ctier := case n when 0 then 'silver' else 'silver' || (n + 1) end;
  elsif p_tier = 'daily' then      -- no daily limit: each chest costs 50 XP more than the last (150, 200, 250 ...), so 150 / 350 / 600 / 900 ... XP earned today
    select count(*) into n from chest_log where user_id = me and day = today and chest_log.tier like 'daily%';
    goal := (n + 1) * (150 + 25 * n); ctier := case n when 0 then 'daily' else 'daily' || (n + 1) end;
  else raise exception 'bad_chest'; end if;
  select coalesce(sum(xp), 0) into xpd from xp_events where user_id = me and day = today and kind <> 'chest';
  if xpd < goal then raise exception 'chest_not_ready'; end if;
  b := least(pr.streak, 14) * 0.005; r := random();
  if p_tier = 'silver' then   -- better pool: never common, 1 in 8 legendary, ~1 in 3 epic
    rar := case when r < 0.12 + b / 3 then 'legendary' when r < 0.42 + b / 2 then 'epic' else 'rare' end;
  else
    rar := case when r < 0.02 + b / 4 then 'legendary' when r < 0.10 + b / 2 then 'epic' when r < 0.38 + b then 'rare' else 'common' end;
    if coalesce((pr.inv ->> 'lucky')::int, 0) > 0 then      -- lucky charm: one rarity step up, then it is used up
      rar := case rar when 'common' then 'rare' when 'rare' then 'epic' else 'legendary' end;
      update profiles set inv = jsonb_set(inv, '{lucky}', to_jsonb((inv ->> 'lucky')::int - 1)) where user_id = me;
    end if;
  end if;
  want := case rar when 'common' then 0 when 'rare' then 1 when 'epic' then 2 else 3 end;
  if p_tier = 'daily' and random() < 0.3 then      -- about one daily chest in three holds a consumable
    select 'item:' || ic.key, ic.rarity into pick, prk from item_catalog() ic
     order by abs((case ic.rarity when 'common' then 0 when 'rare' then 1 when 'epic' then 2 else 3 end) - want), random() limit 1;
  end if;
  if pick is null then
    select ci.item, ci.rarity into pick, prk from chest_items() ci
     where (ci.item not like 'cos:%' or split_part(substr(ci.item, 5), '_', 1) = coalesce(pr.cls, ''))
       and not (case when ci.item like 'title:%' then exists (select 1 from user_titles where user_id = me and key = substr(ci.item, 7)) else ci.item = any (pr.owned) end)
     order by abs((case ci.rarity when 'common' then 0 when 'rare' then 1 when 'epic' then 2 else 3 end) - want), (case ci.rarity when 'common' then 0 when 'rare' then 1 when 'epic' then 2 else 3 end), random() limit 1;
  end if;
  if pick is null and p_tier = 'daily' then      -- everything cosmetic found: a consumable instead
    select 'item:' || ic.key, ic.rarity into pick, prk from item_catalog() ic
     order by abs((case ic.rarity when 'common' then 0 when 'rare' then 1 when 'epic' then 2 else 3 end) - want), random() limit 1;
  end if;
  if pick is null then       -- everything found already: XP instead
    insert into xp_events (user_id, attempt_id, ts, day, kind, xp) values (me, 'chest:' || ctier || ':' || today, now(), today, 'chest', ((case when p_tier = 'silver' then 450 else 150 end + 50 * n) * 2 / 5));
    update profiles set xp = xp + ((case when p_tier = 'silver' then 450 else 150 end + 50 * n) * 2 / 5) where user_id = me;
    insert into chest_log (user_id, day, rarity, kind, xp, tier) values (me, today, 'common', 'xp', ((case when p_tier = 'silver' then 450 else 150 end + 50 * n) * 2 / 5), ctier);
    return jsonb_build_object('kind', 'xp', 'xp', ((case when p_tier = 'silver' then 450 else 150 end + 50 * n) * 2 / 5), 'rarity', 'common');
  end if;
  if pick like 'title:%' then
    insert into user_titles (user_id, key) values (me, substr(pick, 7)) on conflict do nothing;
    if pr.share_activity <> 'off' then insert into activity (user_id, kind, data) values (me, 'title', jsonb_build_object('k', substr(pick, 7))); end if;
  elsif pick like 'item:%' then
    ik := case substr(pick, 6) when 'freeze2' then 'freeze' else substr(pick, 6) end; amt := case substr(pick, 6) when 'freeze2' then 2 else 1 end;
    update profiles set inv = jsonb_set(inv, array[ik], to_jsonb(least(coalesce((inv ->> ik)::int, 0) + amt, 99)), true) where user_id = me;
  else
    update profiles set owned = array_append(owned, pick) where user_id = me;
  end if;
  insert into chest_log (user_id, day, rarity, kind, key, tier) values (me, today, prk, split_part(pick, ':', 1), substr(pick, position(':' in pick) + 1), ctier);
  if prk in ('epic', 'legendary') and pr.share_activity <> 'off' then insert into activity (user_id, kind, data) values (me, 'chest', jsonb_build_object('rarity', prk)); end if;
  return jsonb_build_object('kind', split_part(pick, ':', 1), 'key', substr(pick, position(':' in pick) + 1), 'rarity', prk, 'xp', 0);
end $$;

-- activate an XP booster from your items (one booster at a time; the same kind adds time)
create or replace function public.social_use_item(p_item text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; mult int; mins int; active boolean;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me for update; if not found then raise exception 'no_profile'; end if;
  if p_item = 'arena' then      -- arena ticket: ten more duels today can earn XP
    if coalesce((pr.inv ->> 'arena')::int, 0) < 1 then raise exception 'no_item'; end if;
    update profiles set inv = jsonb_set(inv, '{arena}', to_jsonb((inv ->> 'arena')::int - 1)),
           duel_extra = case when duel_extra_day = local_today(tz_min) then duel_extra else 0 end + 10, duel_extra_day = local_today(tz_min) where user_id = me;
    return jsonb_build_object('arena', 10);
  end if;
    select m, t into mult, mins from (values ('xp2_30', 2, 30), ('xp2_90', 2, 45), ('xp3_60', 3, 15), ('xp3_180', 3, 45)) v (k, m, t) where k = p_item;
  if mult is null then raise exception 'bad_item'; end if;
  if coalesce((pr.inv ->> p_item)::int, 0) < 1 then raise exception 'no_item'; end if;
  active := pr.boost_until is not null and pr.boost_until > now();
  if active and pr.boost_mult <> mult then raise exception 'boost_active'; end if;
  update profiles set inv = jsonb_set(inv, array[p_item], to_jsonb((inv ->> p_item)::int - 1)), boost_mult = mult,
         boost_from = case when active then boost_from else now() end,
         boost_until = case when active then boost_until else now() end + make_interval(mins => mins)
   where user_id = me;
  return jsonb_build_object('mult', mult, 'mins', mins);
end $$;

-- XP history: newest first, with the breakdown stored with each event
create or replace function public.social_xp_log(p_before bigint default null, p_limit int default 40) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); lim int := least(greatest(coalesce(p_limit, 40), 1), 100); rows_ jsonb; more boolean;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select coalesce(jsonb_agg(x order by (x ->> 'id')::bigint desc), '[]'::jsonb) into rows_ from (
    select jsonb_build_object('id', e.id, 'ts', (extract(epoch from e.ts) * 1000)::bigint, 'day', e.day, 'kind', e.kind, 'xp', e.xp, 'fresh', e.fresh, 'repeats', e.repeats, 'meta', e.meta) x
      from xp_events e where e.user_id = me and (p_before is null or e.id < p_before) order by e.id desc limit lim) z;
  more := exists (select 1 from xp_events e where e.user_id = me and e.id < coalesce((select min((v ->> 'id')::bigint) from jsonb_array_elements(rows_) v), 0));
  return jsonb_build_object('rows', rows_, 'more', more);
end $$;

-- chat look: the colour of your own bubbles and the chat background (only things you have found)
create or replace function public.social_set_chat(p_theme text, p_bg text) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; th text := coalesce(p_theme, 'default'); bg text := coalesce(p_bg, 'none');
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then raise exception 'no_profile'; end if;
  -- ownership is the gate (mythic items are granted by the Mythic title, not found in chests)
  if th <> 'default' and not ('theme:' || th = any (pr.owned)) then raise exception 'item_locked'; end if;
  if bg <> 'none' and not ('bg:' || bg = any (pr.owned)) then raise exception 'item_locked'; end if;
  update profiles set chat_theme = th, chat_bg = bg where user_id = me;
end $$;


-- class cosmetics: available = found in a chest, or the unlock requirement (tier / title) is met
create or replace function public.cos_have(p_user uuid) returns text[]
language sql stable security definer set search_path = public, pg_temp as $$
  select coalesce(array_agg(c.id order by c.id), '{}') from cos_catalog() c, profiles pr
   where pr.user_id = p_user and (
     'cos:' || c.id = any (pr.owned)
     or (c.req like 'tier:%' and least(9, (level_of(pr.xp) - 1) / 5) >= substr(c.req, 6)::int)
     or (c.req like 'title:%' and exists (select 1 from user_titles t where t.user_id = p_user and t.key = substr(c.req, 7)))) $$;

create or replace function public.social_set_cos(p_ids text[]) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; ids text[] := coalesce(p_ids, '{}'); have text[]; x text; slots text[] := '{}'; sl text;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then raise exception 'no_profile'; end if;
  if cardinality(ids) > 7 or (select count(distinct v) from unnest(ids) v) <> cardinality(ids) then raise exception 'bad_cosmetics'; end if;
  have := cos_have(me);
  foreach x in array ids loop
    select slot into sl from cos_catalog() where id = x and cls = pr.cls;
    if sl is null then raise exception 'bad_cosmetics'; end if;
    if not (x = any (have)) then raise exception 'item_locked'; end if;
    if sl = any (slots) then raise exception 'bad_cosmetics'; end if;
    slots := array_append(slots, sl);
  end loop;
  update profiles set cos = ids, cos_by_cls = jsonb_set(cos_by_cls, array[pr.cls], to_jsonb(ids), true) where user_id = me;
  perform pfp_sync(me);
end $$;

-- loadouts: five named outfits per class
create or replace function public.social_save_loadout(p_slot int, p_name text, p_ids text[]) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; ids text[] := coalesce(p_ids, '{}'); have text[]; x text; slots text[] := '{}'; sl text; arr jsonb; nm text := left(btrim(coalesce(p_name, '')), 24); i int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me for update; if not found or pr.cls is null then raise exception 'no_profile'; end if;
  if p_slot is null or p_slot < 0 or p_slot > 4 then raise exception 'bad_slot'; end if;
  arr := coalesce(pr.loadouts -> pr.cls, '[]'::jsonb);
  while jsonb_array_length(arr) < 5 loop arr := arr || 'null'::jsonb; end loop;
  if p_ids is null then
    arr := jsonb_set(arr, array[p_slot::text], 'null'::jsonb);
  else
    if cardinality(ids) > 7 or (select count(distinct v) from unnest(ids) v) <> cardinality(ids) then raise exception 'bad_cosmetics'; end if;
    have := cos_have(me);
    foreach x in array ids loop
      select slot into sl from cos_catalog() where id = x and cls = pr.cls;
      if sl is null or sl = any (slots) then raise exception 'bad_cosmetics'; end if;
      if not (x = any (have)) then raise exception 'item_locked'; end if;
      slots := array_append(slots, sl);
    end loop;
    if nm = '' then nm := 'Loadout ' || (p_slot + 1); end if;
    arr := jsonb_set(arr, array[p_slot::text], jsonb_build_object('name', nm, 'ids', to_jsonb(ids)));
  end if;
  update profiles set loadouts = jsonb_set(loadouts, array[pr.cls], arr, true) where user_id = me;
  return arr;
end $$;

-- ---------------------------------------------------------------------------------------------------------------
-- friend moments in a chat (level ups, new titles, streaks, big chest finds, league promotions) and cheers / nudges
-- ---------------------------------------------------------------------------------------------------------------
create or replace function public.social_moments(p_with text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_with, '')));
  if t is null or not are_friends(me, t) then raise exception 'not_friends'; end if;
  return coalesce((select jsonb_agg(x order by (x ->> 'ts') ) from (
    select jsonb_build_object('id', a.id, 'ts', a.ts, 'kind', a.kind, 'data', a.data,
      'cheered', exists (select 1 from messages m where m.sender = me and m.kind = 'cheer' and (m.meta ->> 'act')::bigint = a.id and m.meta ->> 'k' = 'cheer'),
      'nudged',  exists (select 1 from messages m where m.sender = me and m.kind = 'cheer' and (m.meta ->> 'act')::bigint = a.id and m.meta ->> 'k' = 'nudge')) as x
    from activity a join profiles p on p.user_id = a.user_id
    where a.user_id = t and p.share_activity <> 'off' and a.ts > now() - interval '14 days'
      and (a.kind in ('level', 'title', 'streak', 'chest') or (a.kind = 'league' and a.data ->> 'result' = 'promoted'))
    order by a.ts desc limit 12) q), '[]'::jsonb);
end $$;

create or replace function public.social_cheer(p_to text, p_act bigint, p_kind text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid; a activity%rowtype; m messages%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if p_kind not in ('cheer', 'nudge') then raise exception 'bad_kind'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_to, '')));
  if t is null or not are_friends(me, t) then raise exception 'not_friends'; end if;
  select * into a from activity where id = p_act and user_id = t and kind in ('level', 'title', 'streak', 'chest', 'league')
     and exists (select 1 from profiles where user_id = t and share_activity <> 'off');
  if a.id is null then raise exception 'not_found'; end if;
  if exists (select 1 from messages where sender = me and kind = 'cheer' and (meta ->> 'act')::bigint = a.id and meta ->> 'k' = p_kind) then raise exception 'already_sent'; end if;
  if (select count(*) from messages where sender = me and created_at > now() - interval '1 minute') >= 30 then raise exception 'rate_limited'; end if;
  insert into messages (sender, recipient, body, kind, meta) values (me, t, '', 'cheer', jsonb_build_object('act', a.id, 'k', p_kind, 'ak', a.kind, 'ad', a.data)) returning * into m;
  return jsonb_build_object('id', m.id, 'mine', true, 'body', '', 'att', null, 'at', m.created_at, 'read', false, 'deleted', false, 'kind', 'cheer', 'meta', m.meta, 'edited', false, 'reactions', '[]'::jsonb);
end $$;

-- private storage bucket for attachments (10 MB each); each person can only upload into their own folder
do $chat$
begin
  if to_regclass('storage.buckets') is not null then
    insert into storage.buckets (id, name, public, file_size_limit) values ('chat', 'chat', false, 10485760)
      on conflict (id) do update set public = false, file_size_limit = 10485760;
    drop policy if exists chat_insert on storage.objects;
    drop policy if exists chat_read   on storage.objects;
    drop policy if exists chat_delete on storage.objects;
    create policy chat_insert on storage.objects for insert to authenticated with check (bucket_id = 'chat' and (storage.foldername(name))[1] = auth.uid()::text);
    create policy chat_read   on storage.objects for select to authenticated using (bucket_id = 'chat' and public.chat_can_read(name));
    create policy chat_delete on storage.objects for delete to authenticated using (bucket_id = 'chat' and (storage.foldername(name))[1] = auth.uid()::text);
  end if;
exception when others then
  raise notice 'Could not set up the chat storage bucket automatically (%). Create a private bucket named "chat" in Storage and re-run this file.', sqlerrm;
end $chat$;

create or replace function public.social_delete_me() returns text
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  delete from friendships where requester = me or addressee = me;
  delete from activity where user_id = me;
  delete from xp_events where user_id = me;
  delete from xp_questions where user_id = me;
  delete from page_reads where user_id = me;
  delete from league_state where user_id = me;
  delete from user_titles where user_id = me;
  delete from messages where sender = me or recipient = me;
  delete from profiles where user_id = me;
  return 'deleted';
end $$;

-- ---------------------------------------------------------------------------------------------------------------
-- duels: two players, the same questions at the same moment. First CORRECT answer wins the question:
--   attack question -> the winner strikes the opponent (20), heal question -> the winner restores their own HP (15).
--   5% crit chance on every successful action (double). A wrong answer locks you out of that question.
--   Ends when someone reaches 0 HP, or when the shared timer / the questions run out (higher HP wins, equal HP = draw).
--   The correct answers live only in duel_questions, which no client can read; the database decides who was first.
-- ---------------------------------------------------------------------------------------------------------------
create table if not exists public.duels (
  id           uuid primary key default gen_random_uuid(),
  code         text not null unique,
  host         uuid not null references auth.users(id) on delete cascade,
  guest        uuid references auth.users(id) on delete set null,
  status       text not null default 'lobby' check (status in ('lobby', 'active', 'done', 'cancelled')),
  settings     jsonb not null,
  hp_host      int not null,
  hp_guest     int not null,
  cur          int not null default 0,
  q_started_at timestamptz,
  started_at   timestamptz,
  ended_at     timestamptz,
  winner       uuid,
  result       text,
  created_at   timestamptz not null default now()
);
create table if not exists public.duel_questions (
  duel_id uuid not null references public.duels(id) on delete cascade,
  idx     int not null,
  kind    text not null check (kind in ('attack', 'heal')),
  body    jsonb not null,
  answer  int not null,
  wrong   uuid[] not null default '{}',
  done    boolean not null default false,
  primary key (duel_id, idx)
);
create table if not exists public.duel_events (
  id      bigint generated always as identity primary key,
  duel_id uuid not null references public.duels(id) on delete cascade,
  idx     int not null,
  kind    text not null,                 -- strike | heal | miss
  actor   uuid,
  amount  int not null default 0,
  crit    boolean not null default false,
  hp_host int not null,
  hp_guest int not null,
  ans     int,
  at      timestamptz not null default now()
);
create index if not exists duel_events_duel on public.duel_events (duel_id, id);
alter table public.duels          enable row level security;
alter table public.duel_questions enable row level security;
alter table public.duel_events    enable row level security;
revoke all on public.duels, public.duel_questions, public.duel_events from anon, authenticated;

create or replace function public.duel_clean(p_set jsonb) returns jsonb language plpgsql immutable as $$
declare ls text := coalesce(p_set ->> 'landscape', 'meadow'); qt int := coalesce((p_set ->> 'q_time')::int, 20); tt int := coalesce((p_set ->> 'total_time')::int, 300); hp int := coalesce((p_set ->> 'hp')::int, 100);
begin
  if ls not in ('meadow', 'desert', 'night', 'snow', 'volcano', 'ruins', 'sky', 'dojo', 'colosseum', 'neon', 'cosmos', 'citadel', 'throne') then raise exception 'bad_settings'; end if;
  if qt not between 8 and 90 or tt not between 60 and 3600 or hp not in (60, 100, 150) then raise exception 'bad_settings'; end if;
  return jsonb_build_object('landscape', ls, 'q_time', qt, 'total_time', tt, 'hp', hp);
end $$;

create or replace function public.duel_player(p_user uuid) returns jsonb language sql stable security definer set search_path = public, pg_temp as $$
  select jsonb_build_object('username', username, 'display_name', display_name, 'avatar', avatar, 'cls', cls, 'level', level_of(xp), 'tier', least(9, (level_of(xp) - 1) / 5), 'title_key', title_key, 'card_pattern', card_pattern, 'cos', to_jsonb(cos))
    from profiles where user_id = p_user $$;

create or replace function public.duel_create(p_settings jsonb, p_questions jsonb) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); st jsonb; n int; i int; q jsonb; o jsonb; d duels%rowtype; cd text; kd text;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  st := duel_clean(coalesce(p_settings, '{}'::jsonb));
  if not arena_ok(me, st ->> 'landscape') then raise exception 'arena_locked'; end if;
  if jsonb_typeof(p_questions) <> 'array' then raise exception 'bad_questions'; end if;
  n := jsonb_array_length(p_questions); if n not between 3 and 60 then raise exception 'bad_questions'; end if;
  for i in 0 .. n - 1 loop
    q := p_questions -> i; o := q -> 'o';
    if jsonb_typeof(o) <> 'array' or jsonb_array_length(o) not between 2 and 6 or char_length(coalesce(q ->> 'q', '')) not between 1 and 800 or (q ->> 'a') !~ '^[0-9]+$' or (q ->> 'a')::int >= jsonb_array_length(o) then raise exception 'bad_questions'; end if;
    if exists (select 1 from jsonb_array_elements(o) e where jsonb_typeof(e) <> 'string' or char_length(e #>> '{}') > 400) then raise exception 'bad_questions'; end if;
  end loop;
  update duels set status = 'cancelled' where host = me and status = 'lobby';     -- one open lobby at a time
  loop
    cd := upper(substr(md5(random()::text || clock_timestamp()::text), 1, 8));
    begin
      insert into duels (code, host, settings, hp_host, hp_guest) values (cd, me, st, (st ->> 'hp')::int, (st ->> 'hp')::int) returning * into d; exit;
    exception when unique_violation then null; end;
  end loop;
  for i in 0 .. n - 1 loop
    q := p_questions -> i; kd := case when i > 0 and random() < 0.25 then 'heal' else 'attack' end;
    insert into duel_questions (duel_id, idx, kind, body, answer) values (d.id, i, kd,
      jsonb_build_object('q', left(q ->> 'q', 800), 'o', q -> 'o', 's', left(coalesce(q ->> 's', ''), 40), 'c', left(coalesce(q ->> 'c', ''), 80), 'g', left(coalesce(q ->> 'g', ''), 80), 'l', left(coalesce(q ->> 'l', ''), 30)), (q ->> 'a')::int);
  end loop;
  return jsonb_build_object('id', d.id, 'code', d.code);
end $$;

create or replace function public.duel_join(p_code text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  select * into d from duels where code = upper(trim(coalesce(p_code, ''))) for update;
  if not found or d.status in ('cancelled') then raise exception 'duel_not_found'; end if;
  if d.host = me or d.guest = me then return jsonb_build_object('id', d.id, 'code', d.code); end if;
  if d.status <> 'lobby' or d.guest is not null then raise exception 'duel_full'; end if;
  update duels set guest = me where id = d.id;
  return jsonb_build_object('id', d.id, 'code', d.code);
end $$;

create or replace function public.duel_set(p_id uuid, p_settings jsonb) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype; st jsonb;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id for update;
  if not found or d.host <> me then raise exception 'duel_not_found'; end if;
  if d.status <> 'lobby' then raise exception 'duel_started'; end if;
  st := duel_clean(coalesce(p_settings, '{}'::jsonb));
  if not arena_ok(me, st ->> 'landscape') then raise exception 'arena_locked'; end if;
  update duels set settings = st, hp_host = (st ->> 'hp')::int, hp_guest = (st ->> 'hp')::int where id = d.id;
  return st;
end $$;

-- netcode: both players must load the arena before the 3-2-1 starts; each answer carries the player's own reaction time; heartbeats detect disconnects
alter table public.duels add column if not exists rematch text;               -- code of the "play again" duel, once someone asked for it
alter table public.duels add column if not exists rematch_by uuid;
alter table public.duels add column if not exists armed_at   timestamptz;
alter table public.duels add column if not exists ready_host boolean not null default false;
alter table public.duels add column if not exists ready_guest boolean not null default false;
alter table public.duels add column if not exists seen_host  timestamptz;
alter table public.duels add column if not exists seen_guest timestamptz;
alter table public.duels add column if not exists rtt_host   int;
alter table public.duels add column if not exists rtt_guest  int;
alter table public.duel_questions add column if not exists ok_by  uuid[] not null default '{}';
alter table public.duel_questions add column if not exists win_by uuid;
alter table public.duel_questions add column if not exists win_ms int;
alter table public.duel_questions add column if not exists win_at timestamptz;
alter table public.duel_events add column if not exists ms int;

-- the duel is on, but the clock does not run until both players have loaded the arena (duel_ready), or 25 s have passed
create or replace function public.duel_arm(p_id uuid) returns void language sql security definer set search_path = public, pg_temp as $$
  update duels set status = 'active', cur = 0, armed_at = now(), ready_host = false, ready_guest = false, seen_host = now(), seen_guest = now(), rtt_host = null, rtt_guest = null,
    q_started_at = now() + interval '1 hour', started_at = now() + interval '1 hour' where id = p_id $$;
revoke all on function public.duel_arm(uuid) from public, anon, authenticated;

create or replace function public.duel_start(p_id uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id for update;
  if not found or d.host <> me then raise exception 'duel_not_found'; end if;
  if d.status <> 'lobby' or d.guest is null then raise exception 'duel_not_ready'; end if;
  perform duel_arm(d.id);
end $$;

-- XP-earning duels per day: 5, plus 10 for each arena ticket used that day
create or replace function public.duel_cap(p_user uuid, p_day date) returns int
language sql stable security definer set search_path = public, pg_temp as $$
  select 5 + coalesce((select case when duel_extra_day = p_day then duel_extra else 0 end from profiles where user_id = p_user), 0) $$;

-- ends a duel: decides the winner (or draw), pays a little XP (max 5 duels a day, none for forfeits), tells friends about wins
create or replace function public.duel_finish(p_id uuid, p_result text, p_forced uuid default null) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare d duels%rowtype; w uuid; l uuid; u uuid; xpv int; acts int; tzm int; dday date;
begin
  select * into d from duels where id = p_id for update; if not found or d.status <> 'active' then return; end if;
  if p_forced is not null then w := p_forced;
  elsif d.hp_host <= 0 and d.hp_guest <= 0 then w := null;
  elsif d.hp_host <= 0 then w := d.guest;
  elsif d.hp_guest <= 0 then w := d.host;
  elsif d.hp_host > d.hp_guest then w := d.host;
  elsif d.hp_guest > d.hp_host then w := d.guest;
  else w := null; end if;
  update duels set status = 'done', winner = w, result = p_result, ended_at = now() where id = d.id;
  select count(*) into acts from duel_events where duel_id = d.id and kind in ('strike', 'heal');
  if p_result <> 'forfeit' and acts >= 2 then
    foreach u in array array[d.host, d.guest] loop
      continue when u is null;
      xpv := case when w is null then 25 when w = u then 40 else 15 end;
      select tz_min into tzm from profiles where user_id = u; dday := local_today(coalesce(tzm, 0));
      if (select count(*) from xp_events x where x.user_id = u and x.kind = 'duel' and x.day = dday) < duel_cap(u, dday) then
        insert into xp_events (user_id, attempt_id, ts, day, kind, xp) values (u, 'duel:' || d.id, now(), dday, 'duel', xpv) on conflict do nothing;
        update profiles set xp = xp + xpv where user_id = u;
        perform streak_sync(u);
      end if;
    end loop;
  end if;
  perform set_config('hub.quiet', '', true);
  perform grant_titles(d.host); if d.guest is not null then perform grant_titles(d.guest); end if;
  if w is not null then
    l := case when w = d.host then d.guest else d.host end;
    insert into activity (user_id, kind, data) select w, 'duel', jsonb_build_object('vs', (select display_name from profiles where user_id = l), 'won', true)
      where (select share_activity from profiles where user_id = w) <> 'off';
  end if;
end $$;

-- moves a running duel forward: question timeouts, the shared timer, running out of questions
create or replace function public.duel_ready(p_id uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id for update;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) or d.status <> 'active' then return; end if;
  if me = d.host then update duels set ready_host = true, seen_host = now() where id = d.id; else update duels set ready_guest = true, seen_guest = now() where id = d.id; end if;
  select * into d from duels where id = d.id;
  if d.ready_host and d.ready_guest and d.q_started_at > now() + interval '10 minutes' then
    update duels set q_started_at = now() + interval '3 seconds', started_at = now() + interval '3 seconds' where id = d.id;       -- the 3-2-1
  end if;
end $$;

create or replace function public.duel_ping(p_id uuid, p_rtt int default null) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype; r int := case when p_rtt is null then null else least(greatest(p_rtt, 0), 5000) end;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) or d.status <> 'active' then return; end if;
  if me = d.host then update duels set seen_host = now(), rtt_host = coalesce(r, rtt_host) where id = d.id; else update duels set seen_guest = now(), rtt_guest = coalesce(r, rtt_guest) where id = d.id; end if;
end $$;

-- the opponent has been gone for 30+ s: claim the win (the server also ends the duel by itself after 60 s)
create or replace function public.duel_claim_timeout(p_id uuid) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype; oseen timestamptz;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id for update;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) or d.status <> 'active' then return false; end if;
  oseen := case when me = d.host then d.seen_guest else d.seen_host end;
  if oseen is not null and oseen > now() - interval '30 seconds' then return false; end if;
  perform duel_finish(d.id, 'forfeit', me); return true;
end $$;

-- a correct answer is provisional until the other player's own report can no longer beat it (their round trip, at most 3 s), then the faster reaction wins
create or replace function public.duel_resolve(p_id uuid, p_force boolean default false) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare d duels%rowtype; q duel_questions%rowtype; other uuid; orr int; wrr int; grace numeric; crit boolean; amt int; mx int; hs boolean; ws boolean;
begin
  select * into d from duels where id = p_id for update; if not found or d.status <> 'active' then return; end if;
  select * into q from duel_questions where duel_id = d.id and idx = d.cur;
  if q.idx is null or q.done or q.win_by is null then return; end if;
  other := case when q.win_by = d.host then d.guest else d.host end;
  if other = any (q.wrong) or other = any (q.ok_by) or p_force then grace := 0;
  else
    orr := coalesce(case when other = d.host then d.rtt_host else d.rtt_guest end, 400); wrr := coalesce(case when q.win_by = d.host then d.rtt_host else d.rtt_guest end, 400);
    grace := least(3.0, 0.2 + greatest(0, orr - wrr) / 1000.0);
  end if;
  if now() < q.win_at + make_interval(secs => grace) then return; end if;
  mx := (d.settings ->> 'hp')::int; ws := (q.win_by = d.host); crit := random() < 0.05;
  update duel_questions set done = true where duel_id = d.id and idx = d.cur;
  if q.kind = 'attack' then
    amt := 20 * (case when crit then 2 else 1 end);
    if ws then update duels set hp_guest = greatest(0, hp_guest - amt) where id = d.id; else update duels set hp_host = greatest(0, hp_host - amt) where id = d.id; end if;
  else
    amt := 15 * (case when crit then 2 else 1 end);
    if ws then update duels set hp_host = least(mx, hp_host + amt) where id = d.id; else update duels set hp_guest = least(mx, hp_guest + amt) where id = d.id; end if;
  end if;
  select * into d from duels where id = d.id;
  insert into duel_events (duel_id, idx, kind, actor, amount, crit, hp_host, hp_guest, ans, ms) values (d.id, d.cur, case when q.kind = 'attack' then 'strike' else 'heal' end, q.win_by, amt, crit, d.hp_host, d.hp_guest, q.answer, q.win_ms);
  if d.hp_host <= 0 or d.hp_guest <= 0 then perform duel_finish(d.id, 'ko');
  else
    update duels set cur = cur + 1, q_started_at = now() + interval '2.5 seconds' where id = d.id;
    perform duel_advance(d.id);
  end if;
end $$;
revoke all on function public.duel_resolve(uuid, boolean) from public, anon, authenticated;

create or replace function public.duel_advance(p_id uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare d duels%rowtype; q duel_questions%rowtype; qt int; tt int; dl timestamptz; guard int := 0; gr numeric;
begin
  select * into d from duels where id = p_id for update; if not found or d.status <> 'active' then return; end if;
  qt := (d.settings ->> 'q_time')::int; tt := (d.settings ->> 'total_time')::int;
  if d.q_started_at > now() + interval '10 minutes' then                    -- waiting for both players to load the arena
    if now() > d.armed_at + interval '25 seconds' then update duels set q_started_at = now() + interval '3 seconds', started_at = now() + interval '3 seconds' where id = d.id returning * into d; else return; end if;
  end if;
  -- someone vanished for a minute while the other is still here: the one who stayed wins
  if d.seen_host < now() - interval '60 seconds' and d.seen_guest > now() - interval '20 seconds' then perform duel_finish(d.id, 'forfeit', d.guest); return; end if;
  if d.seen_guest < now() - interval '60 seconds' and d.seen_host > now() - interval '20 seconds' then perform duel_finish(d.id, 'forfeit', d.host); return; end if;
  loop
    guard := guard + 1; exit when guard > 90;
    if now() >= d.started_at + make_interval(secs => tt) then perform duel_finish(d.id, 'time'); return; end if;
    select * into q from duel_questions where duel_id = d.id and idx = d.cur;
    if q.idx is null then perform duel_finish(d.id, 'questions'); return; end if;
    dl := d.q_started_at + make_interval(secs => qt);
    gr := least(3.0, 0.4 + greatest(coalesce(d.rtt_host, 400), coalesce(d.rtt_guest, 400)) / 1000.0);        -- answers sent just before the buzzer may still be on their way
    if now() < dl + make_interval(secs => gr) then return; end if;
    if q.win_by is not null and not q.done then perform duel_resolve(d.id, true); return; end if;
    update duel_questions set done = true where duel_id = d.id and idx = d.cur;
    insert into duel_events (duel_id, idx, kind, hp_host, hp_guest, ans) values (d.id, d.cur, 'miss', d.hp_host, d.hp_guest, q.answer);
    update duels set cur = cur + 1, q_started_at = dl + gr * interval '1 second' + interval '2.5 seconds' where id = d.id returning * into d;
  end loop;
end $$;

create or replace function public.duel_answer(p_id uuid, p_idx int, p_choice int, p_ms int default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype; q duel_questions%rowtype; qt int; e numeric; m int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  perform duel_advance(p_id);
  select * into d from duels where id = p_id for update;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) then raise exception 'duel_not_found'; end if;
  if d.status <> 'active' then return jsonb_build_object('accepted', false, 'why', 'over'); end if;
  qt := (d.settings ->> 'q_time')::int;
  if me = d.host then update duels set seen_host = now() where id = d.id; else update duels set seen_guest = now() where id = d.id; end if;
  select * into q from duel_questions where duel_id = d.id and idx = d.cur;
  e := extract(epoch from (now() - d.q_started_at)) * 1000;
  if q.idx is null or p_idx <> d.cur or q.done or e < 0 or me = any (q.wrong) or me = any (q.ok_by) then return jsonb_build_object('accepted', false, 'why', 'late'); end if;
  -- the player's own stopwatch counts (it starts when the question appeared on their screen), but we only believe it within 2 s of what we measured
  m := least(greatest(coalesce(p_ms, round(e)::int), round(e)::int - 2000, 0), round(e)::int);
  if m > qt * 1000 + 50 then return jsonb_build_object('accepted', false, 'why', 'late'); end if;
  if p_choice is distinct from q.answer then
    update duel_questions set wrong = array_append(wrong, me) where duel_id = d.id and idx = d.cur;
    if cardinality(q.wrong) + 1 >= 2 then          -- both missed it
      update duel_questions set done = true where duel_id = d.id and idx = d.cur;
      insert into duel_events (duel_id, idx, kind, hp_host, hp_guest, ans) values (d.id, d.cur, 'miss', d.hp_host, d.hp_guest, q.answer);
      update duels set cur = cur + 1, q_started_at = now() + interval '2.5 seconds' where id = d.id;
      perform duel_advance(d.id);
    else
      perform duel_resolve(d.id);                  -- the other player may already be waiting on us
    end if;
    return jsonb_build_object('accepted', true, 'correct', false);
  end if;
  update duel_questions set ok_by = array_append(ok_by, me),
      win_by = case when win_by is null or m < win_ms then me else win_by end, win_ms = case when win_by is null or m < win_ms then m else win_ms end, win_at = coalesce(win_at, now())
   where duel_id = d.id and idx = d.cur;
  perform duel_resolve(d.id);
  return jsonb_build_object('accepted', true, 'correct', true, 'ms', m);
end $$;

create or replace function public.duel_leave(p_id uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id for update;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) then raise exception 'duel_not_found'; end if;
  if d.status = 'lobby' then
    if d.host = me then update duels set status = 'cancelled' where id = d.id; else update duels set guest = null where id = d.id; end if;
  elsif d.status = 'active' then
    perform duel_finish(d.id, 'forfeit', case when me = d.host then d.guest else d.host end);
  end if;
end $$;

create or replace function public.duel_state(p_id uuid, p_after bigint default 0) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype; q duel_questions%rowtype; qt int; tt int; nq int; qj jsonb := null; side text; ev jsonb; starts numeric; left_ms numeric; tl numeric := null; oseen timestamptz;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) then raise exception 'duel_not_found'; end if;
  if d.status = 'active' then
    if me = d.host then update duels set seen_host = now() where id = d.id; else update duels set seen_guest = now() where id = d.id; end if;
    perform duel_advance(p_id); perform duel_resolve(p_id);
  end if;
  select * into d from duels where id = p_id;
  side := case when me = d.host then 'host' else 'guest' end;
  qt := (d.settings ->> 'q_time')::int; tt := (d.settings ->> 'total_time')::int;
  select count(*) into nq from duel_questions where duel_id = d.id;
  if d.status = 'active' then
    select * into q from duel_questions where duel_id = d.id and idx = d.cur;
    if q.idx is not null then
      starts := extract(epoch from (d.q_started_at - now())) * 1000; left_ms := extract(epoch from (d.q_started_at + make_interval(secs => qt) - now())) * 1000;
      qj := jsonb_build_object('idx', q.idx, 'kind', q.kind, 'starts_in', greatest(0, round(starts)), 'left', greatest(0, round(left_ms)), 'waiting', starts > 600000,
        'text', case when starts <= 1500 then q.body ->> 'q' else null end, 'options', case when starts <= 1500 then q.body -> 'o' else null end,      -- sent just before the start so the client can show it on the dot
        'subject', case when starts <= 1500 then q.body ->> 's' else null end, 'section', case when starts <= 1500 then q.body ->> 'c' else null end, 'level', case when starts <= 1500 then q.body ->> 'l' else null end,
        'locked', me = any (q.wrong), 'other_locked', exists (select 1 from unnest(q.wrong) w where w <> me), 'mine_pending', q.win_by = me and not q.done);
    end if;
    tl := least(tt * 1000, greatest(0, round(extract(epoch from (d.started_at + make_interval(secs => tt) - now())) * 1000)));
  end if;
  oseen := case when me = d.host then d.seen_guest else d.seen_host end;
  select coalesce(jsonb_agg(jsonb_build_object('id', e.id, 'idx', e.idx, 'kind', e.kind, 'side', case when e.actor is null then null when e.actor = d.host then 'host' else 'guest' end, 'amount', e.amount, 'crit', e.crit, 'ms', e.ms,
      'hp_host', e.hp_host, 'hp_guest', e.hp_guest, 'ans', e.ans, 'qkind', (select kind from duel_questions x where x.duel_id = e.duel_id and x.idx = e.idx)) order by e.id), '[]'::jsonb)
    into ev from duel_events e where e.duel_id = d.id and e.id > coalesce(p_after, 0);
  return jsonb_build_object('id', d.id, 'code', d.code, 'status', d.status, 'side', side, 'settings', d.settings, 'total', nq, 'cur', d.cur,
    'host', duel_player(d.host), 'guest', case when d.guest is null then null else duel_player(d.guest) end,
    'hp_host', d.hp_host, 'hp_guest', d.hp_guest, 'hp_max', (d.settings ->> 'hp')::int, 'q', qj, 'time_left', tl,
    'opp_ago', case when d.status <> 'active' then 0 when oseen is null then 0 else round(extract(epoch from (now() - oseen)) * 1000) end,
    'ready', jsonb_build_object('host', d.ready_host, 'guest', d.ready_guest),
    'winner', case when d.status <> 'done' then null when d.winner is null then 'draw' when d.winner = d.host then 'host' else 'guest' end, 'result', d.result, 'events', ev,
    'rematch', case when d.rematch is null then null else jsonb_build_object('code', d.rematch, 'mine', d.rematch_by = me) end,
    'duel_xp', case when d.status <> 'done' then null else (select jsonb_build_object('earned', (select x.xp from xp_events x where x.user_id = me and x.attempt_id = 'duel:' || d.id),
       'used', u.n, 'cap', c.cap, 'left', greatest(0, c.cap - u.n))
       from profiles pf cross join lateral (select duel_cap(me, local_today(pf.tz_min)) cap) c
       cross join lateral (select count(*)::int n from xp_events x where x.user_id = me and x.kind = 'duel' and x.day = local_today(pf.tz_min)) u where pf.user_id = me) end);
end $$;

-- the duel you are in right now (lobby or running), if any
create or replace function public.duel_current() returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where status in ('lobby', 'active') and me in (host, coalesce(guest, host)) and created_at > now() - interval '3 hours' order by created_at desc limit 1;
  if not found then return null; end if;
  return jsonb_build_object('id', d.id, 'code', d.code, 'status', d.status);
end $$;

-- only signed-in users may call the functions
do $$
declare f text;
begin
  foreach f in array array['social_me(int)', 'social_create_profile(text,text,text,int,text)', 'social_update_profile(text,text,text,boolean,text)', 'social_backfill()',
    'social_friends()', 'social_find(text)', 'social_request(text)', 'social_respond(text,boolean)', 'social_remove(text)', 'social_leaderboard(text,int)',
    'social_feed(int)', 'social_leagues(int)', 'social_card(text)', 'social_set_cos(text[])', 'social_save_loadout(int, text, text[])', 'social_send(text, text, jsonb)', 'social_inbox()', 'social_thread(text, bigint, int)', 'social_mark_read(text)', 'social_unread()', 'social_delete_msg(bigint)', 'social_edit_msg(bigint, text)', 'social_react(bigint, text)', 'social_set_class(text)', 'social_set_card(text, text[])', 'social_set_title(text)', 'duel_create(jsonb, jsonb)', 'duel_join(text)', 'duel_set(uuid, jsonb)', 'duel_start(uuid)', 'duel_answer(uuid, int, int, int)', 'duel_leave(uuid)', 'duel_state(uuid, bigint)', 'duel_current()', 'social_open_chest(text)', 'social_use_item(text)', 'social_xp_log(bigint, int)', 'social_set_chat(text, text)', 'social_moments(text)', 'social_cheer(text, bigint, text)', 'social_last_award(text)', 'social_delete_me()'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
  revoke all on function public.award_xp(uuid, text, jsonb, timestamptz, boolean) from public, anon, authenticated;
  revoke all on function public.attempts_award() from public, anon, authenticated;
  revoke all on function public.settle_leagues(uuid, int, boolean) from public, anon, authenticated;
  revoke all on function public.grant_titles(uuid) from public, anon, authenticated;
  revoke all on function public.cos_have(uuid) from public, anon, authenticated;
  revoke all on function public.cos_catalog() from public, anon, authenticated;
  revoke all on function public.user_stats(uuid) from public, anon, authenticated;
  revoke all on function public.grant_hidden(uuid) from public, anon, authenticated;
  revoke all on function public.chest_items() from public, anon, authenticated;
  revoke all on function public.duel_clean(jsonb) from public, anon, authenticated;
  revoke all on function public.duel_player(uuid) from public, anon, authenticated;
  revoke all on function public.duel_finish(uuid, text, uuid) from public, anon, authenticated;
  revoke all on function public.duel_advance(uuid) from public, anon, authenticated;
  revoke all on function public.are_friends(uuid, uuid) from public, anon, authenticated;
end $$;


-- one-off catch-up: give everyone the titles they already qualify for, without announcing them to friends
do $$
declare u uuid;
begin
  perform set_config('hub.quiet', '1', true);
  for u in select user_id from profiles loop perform grant_titles(u); end loop;
  perform set_config('hub.quiet', '', true);
end $$;

-- ---------------------------------------------------------------------------------------------------------------
-- global league boards, rank pins, daily quests, weekend double XP
-- ---------------------------------------------------------------------------------------------------------------
-- everyone's XP for a period, counted from the same start (the viewer's period)
create or replace function public.league_rank(p_user uuid, p_kind text, p_tz int) returns int
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare s timestamptz := period_start(p_kind, p_tz); t int; mine int; r int;
begin
  if not exists (select 1 from profiles where user_id = p_user and global_rank and discoverable) then return null; end if;
  select coalesce(max(tier), 0) into t from league_state where user_id = p_user and kind = p_kind;
  select greatest(coalesce(sum(xp), 0) - coalesce((select case when l.spent_for = period_floor(p_kind, local_today(p_tz)) then l.spent end from league_state l where l.user_id = p_user and l.kind = p_kind), 0), 0) into mine from xp_events where user_id = p_user and ts >= s;
  if mine <= 0 then return null; end if;
  select 1 + count(*) into r from (
    select p.user_id, greatest(coalesce(sum(e.xp), 0) - coalesce((select case when l.spent_for = period_floor(p_kind, local_today(p_tz)) then l.spent end from league_state l where l.user_id = p.user_id and l.kind = p_kind), 0), 0) as x from profiles p join xp_events e on e.user_id = p.user_id and e.ts >= s
     where p.global_rank and p.discoverable and p.user_id <> p_user
       and coalesce((select l.tier from league_state l where l.user_id = p.user_id and l.kind = p_kind), 0) = t
     group by p.user_id) q where q.x > mine;
  return r;
end $$;

-- rank within your league tier for day / week / month, only when it is in the top ten
create or replace function public.league_ranks(p_user uuid, p_tz int) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare out_ jsonb := '{}'::jsonb; k text; r int;
begin
  foreach k in array array['day', 'week', 'month'] loop
    r := league_rank(p_user, k, p_tz);
    if r is not null and r <= 10 then out_ := out_ || jsonb_build_object(k, r); end if;
  end loop;
  return out_;
end $$;

create or replace function public.social_set_global(p_on boolean) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  update profiles set global_rank = coalesce(p_on, true) where user_id = auth.uid();
  return coalesce(p_on, true);
end $$;

-- global board: scope 'league' = everyone in your tier of that ladder, 'all' = everyone
create or replace function public.social_global(p_period text, p_tz int, p_scope text default 'league') returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); tz int := least(greatest(coalesce(p_tz, 0), -840), 840); k text := case p_period when 'week' then 'week' when 'month' then 'month' else 'day' end;
        s timestamptz; t int; res jsonb;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  s := period_start(k, tz);
  select coalesce(max(tier), 0) into t from league_state where user_id = me and kind = k;
  with g as (
    select p.user_id, p.username, p.display_name, p.avatar, p.cls, level_of(p.xp) as lvl, coalesce((select l.tier from league_state l where l.user_id = p.user_id and l.kind = k), 0) as tier, greatest(sum(e.xp) - coalesce((select case when l.spent_for = period_floor(k, local_today(tz)) then l.spent end from league_state l where l.user_id = p.user_id and l.kind = k), 0), 0)::int as px
      from profiles p join xp_events e on e.user_id = p.user_id and e.ts >= s
     where p.global_rank and p.discoverable group by p.user_id, p.username, p.display_name, p.avatar, p.cls, p.xp having sum(e.xp) > 0),
  g2 as (select * from g where px > 0),
  f as (select * from g2 where p_scope = 'all' or tier = t),
  r as (select f.*, rank() over (order by px desc) as rk from f)
  select jsonb_build_object('rows', coalesce((select jsonb_agg(jsonb_build_object('rank', rk, 'username', username, 'display_name', display_name, 'avatar', avatar, 'cls', cls, 'level', lvl, 'tier', tier, 'period_xp', px, 'is_me', user_id = me) order by rk, username) from r where rk <= 25 or user_id = me), '[]'::jsonb),
    'total', (select count(*) from r), 'tier', t, 'scope', case when p_scope = 'all' then 'all' else 'league' end,
    'listed', exists (select 1 from profiles where user_id = me and global_rank and discoverable),
    'me', (select jsonb_build_object('rank', rk, 'period_xp', px) from r where user_id = me)) into res;
  return res;
end $$;

-- ---------- daily quests ----------
create table if not exists public.quest_events (
  user_id uuid not null references auth.users(id) on delete cascade,
  day     date not null,
  kind    text not null,
  primary key (user_id, day, kind)
);
alter table public.quest_events enable row level security;

drop function if exists public.quest_pool();
-- fam: at most one quest per family is dealt each day, so the board of 7 is always varied
create or replace function public.quest_pool() returns table (id text, title text, target int, xp int, client boolean, needs_friend boolean, needs_weak boolean, fam text, needs_group boolean) language sql immutable as $$
  select * from (values
    ('answer20', 'Answer 40 questions', 40, 90, false, false, false, 'ans', false),
    ('answer50', 'Answer 100 questions', 100, 220, false, false, false, 'ans', false),
    ('mixed',    'Finish a mixed quiz of 15+ questions', 1, 60, false, false, false, 'quiz', false),
    ('quizzes3', 'Finish 5 quizzes', 5, 110, false, false, false, 'quiz', false),
    ('acc80',    'Score 85% or more on a quiz of 20+ questions', 1, 100, false, false, false, 'quiz', false),
    ('perfect',  'Get a perfect score on a quiz of 12+ questions', 1, 130, false, false, false, 'quiz', false),
    ('subject',  'Finish a quiz of 15+ questions inside one subject', 1, 60, false, false, false, 'subj', false),
    ('subjects2','Take quizzes in 3 different subjects', 3, 100, false, false, false, 'subj', false),
    ('subjects3','Take quizzes in 4 different subjects', 4, 170, false, false, false, 'subj', false),
    ('weak',     'Finish a weak-topics quiz of 10+ questions', 1, 90, false, false, false, 'weak', false),
    ('read_weak','Read a weak topic''s notes to the end, then check yourself', 1, 90, false, false, false, 'weak', false),
    ('weakfix',  'Get 15 answers right in your weak topics', 15, 140, false, false, true, 'weak', false),
    ('weak3',    'Practise 5 different weak topics', 5, 120, false, false, true, 'weak', false),
    ('read10',   'Read your notes actively for 20 minutes', 20, 90, false, false, false, 'read', false),
    ('read25',   'Read your notes actively for 45 minutes', 45, 200, false, false, false, 'read', false),
    ('pages2',   'Finish reading 2 notes pages', 2, 130, false, false, false, 'read', false),
    ('rcheck',   'Complete 3 read-then-check rounds', 3, 120, false, false, false, 'rc', false),
    ('due15',    'Answer 15 questions that were due for review', 15, 130, false, false, false, 'due', false),
    ('due30',    'Answer 30 questions that were due for review', 30, 260, false, false, false, 'due', false),
    ('uniq15',   'Meet 30 questions you have never answered before', 30, 110, false, false, false, 'explore', false),
    ('newtopic', 'Quiz 3 topics you have never quizzed before', 3, 110, false, false, false, 'explore', false),
    ('lecturecheck', 'Pass a lecture quick-check (4 of 5 right)', 1, 100, false, false, false, 'lec', false),
    ('share',    'Share your invite link', 1, 30, true, false, false, 'social', false),
    ('chat',     'Send a message to a friend', 1, 25, false, true, false, 'social', false),
    ('cheer',    'Cheer or nudge a friend', 1, 30, false, true, false, 'social', false),
    ('gchat',    'Say something in a group chat', 1, 30, false, false, false, 'social', true),
    ('duel',     'Play a duel with a friend', 1, 50, false, true, false, 'duelp', false),
    ('duel3',    'Play 3 duels', 3, 140, false, true, false, 'duelp', false),
    ('duelwin',  'Win a duel', 1, 80, false, true, false, 'duelw', false),
    ('duelwin2', 'Win 3 duels', 3, 220, false, true, false, 'duelw', false),
    ('duelcrit', 'Land 3 critical hits in duels', 3, 120, false, true, false, 'duelw', false)
  ) v(id, title, target, xp, client, needs_friend, needs_weak, fam, needs_group)
$$;

-- bonus for clearing the whole quest board
create or replace function public.quest_all_xp() returns int language sql immutable as $$ select 300 $$;

create or replace function public.quest_state(p_user uuid) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare pr profiles%rowtype; d date; s timestamptz; ms bigint; e bigint; fr boolean; q record; prog int; list jsonb := '[]'::jsonb; alldone boolean := true; cl boolean; n int := 0; weak_keys text[]; has_weak boolean; old_keys text[]; has_group boolean;
begin
  select * into pr from profiles where user_id = p_user; if not found then return null; end if;
  d := local_today(pr.tz_min); s := period_start('day', pr.tz_min); ms := (extract(epoch from s) * 1000)::bigint; e := ms + 86400000;
  fr := exists (select 1 from friendships where status = 'accepted' and p_user in (requester, addressee));
  -- weak topics: sections with at least 5 answers before today and under 70% right
  select coalesce(array_agg(k), '{}') into weak_keys from (
    select (r ->> 0) || '|' || (r ->> 1) as k from attempts a, jsonb_array_elements(a.data -> 'rows') r
     where a.user_id = p_user and a.ts < ms and jsonb_typeof(a.data -> 'rows') = 'array' and r ->> 3 in ('0', '1')
     group by 1 having count(*) >= 5 and sum((r ->> 3)::int)::numeric / count(*) < 0.7) w;
  has_weak := coalesce(array_length(weak_keys, 1), 0) > 0;
  select coalesce(array_agg(distinct (r ->> 0) || '|' || (r ->> 1)), '{}') into old_keys from attempts a, jsonb_array_elements(a.data -> 'rows') r
   where a.user_id = p_user and a.ts < ms and jsonb_typeof(a.data -> 'rows') = 'array';
  has_group := exists (select 1 from chat_group_members where user_id = p_user);
  for q in select * from (
      select qp.*, row_number() over (partition by qp.fam order by md5(p_user::text || d::text || qp.id)) fr_n
        from quest_pool() qp where (fr or not qp.needs_friend) and (has_weak or not qp.needs_weak) and (has_group or not qp.needs_group) and (qp.id <> 'lecturecheck' or exists (select 1 from lectures lg where lg.user_id = p_user)) and (qp.id <> 'read_weak' or has_weak)) z
     where z.fr_n = 1 order by md5(p_user::text || d::text || 'x' || z.fam) limit 7 loop
    prog := case q.id
      when 'answer20' then (select coalesce(sum((data ->> 'answered')::int), 0) from attempts where user_id = p_user and ts >= ms and ts < e)
      when 'answer50' then (select coalesce(sum((data ->> 'answered')::int), 0) from attempts where user_id = p_user and ts >= ms and ts < e)
      when 'mixed'    then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and data ->> 'mode' = 'mixed' and coalesce((data ->> 'answered')::int, 0) >= 15)
      when 'subject'  then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and coalesce(data ->> 'mode', 'subject') not in ('mixed', 'readcheck', 'lecture') and coalesce((data ->> 'answered')::int, 0) >= 15)
      when 'rcheck'   then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and data ->> 'mode' = 'readcheck' and coalesce((data ->> 'answered')::int, 0) >= 4)
      when 'pages2'   then (select count(*) from page_reads where user_id = p_user and finished_at >= s and finished_at < s + interval '1 day')
      when 'due15'    then (select coalesce(sum((meta ->> 'due')::int), 0) from xp_events where user_id = p_user and day = d)
      when 'due30'    then (select coalesce(sum((meta ->> 'due')::int), 0) from xp_events where user_id = p_user and day = d)
      when 'lecturecheck' then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and data ->> 'mode' = 'lecture' and coalesce((data ->> 'answered')::int, 0) >= 5 and (data ->> 'correct')::int >= 4)
      when 'read_weak' then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and data ->> 'mode' = 'readcheck' and coalesce((data ->> 'answered')::int, 0) >= 3 and exists (select 1 from jsonb_array_elements(data -> 'rows') rr where (rr ->> 0) || '|' || (rr ->> 1) = any (weak_keys)))
      when 'subjects2' then (select count(distinct subject) from attempts where user_id = p_user and ts >= ms and ts < e and subject <> 'mixed' and coalesce((data ->> 'answered')::int, 0) > 0)
      when 'weak'     then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and data ->> 'preset' = 'weak' and coalesce((data ->> 'answered')::int, 0) >= 10)
      when 'acc80'    then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and coalesce((data ->> 'answered')::int, 0) >= 20 and (data ->> 'correct')::int * 100 >= (data ->> 'answered')::int * 85)
      when 'perfect'  then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and coalesce((data ->> 'answered')::int, 0) >= 12 and (data ->> 'correct')::int = (data ->> 'answered')::int and (data ->> 'answered')::int = (data ->> 'total')::int)
      when 'read10'   then (select coalesce(sum(secs), 0) / 60 from read_log where user_id = p_user and day = d)
      when 'read25'   then (select coalesce(sum(secs), 0) / 60 from read_log where user_id = p_user and day = d)
      when 'weakfix'  then (select count(*) from attempts a, jsonb_array_elements(a.data -> 'rows') r where a.user_id = p_user and a.ts >= ms and a.ts < e and jsonb_typeof(a.data -> 'rows') = 'array' and r ->> 3 = '1' and (r ->> 0) || '|' || (r ->> 1) = any (weak_keys))
      when 'weak3'    then (select count(distinct (r ->> 0) || '|' || (r ->> 1)) from attempts a, jsonb_array_elements(a.data -> 'rows') r where a.user_id = p_user and a.ts >= ms and a.ts < e and jsonb_typeof(a.data -> 'rows') = 'array' and r ->> 3 in ('0', '1') and (r ->> 0) || '|' || (r ->> 1) = any (weak_keys))
      when 'duel'     then (select count(*) from duels where status = 'done' and ended_at >= s and p_user in (host, guest))
      when 'duel3'    then (select count(*) from duels where status = 'done' and ended_at >= s and p_user in (host, guest))
      when 'duelwin'  then (select count(*) from duels where status = 'done' and ended_at >= s and winner = p_user)
      when 'duelwin2' then (select count(*) from duels where status = 'done' and ended_at >= s and winner = p_user)
      when 'chat'     then (select count(*) from messages where sender = p_user and created_at >= s and kind = 'msg')
      when 'cheer'    then (select count(*) from messages where sender = p_user and created_at >= s and kind = 'cheer')
      when 'gchat'    then (select count(*) from group_messages where sender = p_user and created_at >= s)
      when 'quizzes3' then (select count(*) from attempts where user_id = p_user and ts >= ms and ts < e and coalesce((data ->> 'answered')::int, 0) >= 8)
      when 'subjects3' then (select count(distinct subject) from attempts where user_id = p_user and ts >= ms and ts < e and subject <> 'mixed' and coalesce((data ->> 'answered')::int, 0) > 0)
      when 'uniq15'   then (select count(*) from xp_questions x where x.user_id = p_user and x.day = d and not exists (select 1 from xp_questions o where o.user_id = p_user and o.qid = x.qid and o.day < d))
      when 'newtopic' then (select count(distinct (r ->> 0) || '|' || (r ->> 1)) from attempts a, jsonb_array_elements(a.data -> 'rows') r where a.user_id = p_user and a.ts >= ms and a.ts < e and jsonb_typeof(a.data -> 'rows') = 'array' and r ->> 3 in ('0', '1') and not ((r ->> 0) || '|' || (r ->> 1) = any (old_keys)))
      when 'duelcrit' then (select count(*) from duel_events ev join duels dd on dd.id = ev.duel_id where ev.actor = p_user and ev.crit and ev.at >= s)
      else (select count(*) from quest_events where user_id = p_user and day = d and kind = q.id) end;
    prog := least(coalesce(prog, 0), q.target);
    cl := exists (select 1 from xp_events where user_id = p_user and attempt_id = 'quest:' || d || ':' || q.id);
    if prog < q.target then alldone := false; end if;
    n := n + 1;
    list := list || jsonb_build_object('id', q.id, 'title', q.title, 'target', q.target, 'progress', prog, 'xp', q.xp, 'done', prog >= q.target, 'claimed', cl);
  end loop;
  return jsonb_build_object('day', d, 'quests', list, 'all', jsonb_build_object('xp', quest_all_xp(), 'done', n > 0 and alldone, 'claimed', exists (select 1 from xp_events where user_id = p_user and attempt_id = 'quest:' || d || ':all')),
    'ends_at', ((period_next('day', d)::timestamp - make_interval(mins => pr.tz_min)) at time zone 'UTC'));
end $$;

-- active reading time (reported by the notes pages; every ping is capped by the real time since the last one)
create table if not exists public.read_log (
  user_id uuid not null references auth.users(id) on delete cascade,
  day     date not null,
  secs    int  not null default 0,
  xp      int  not null default 0,
  last_at timestamptz,
  primary key (user_id, day)
);
alter table public.read_log enable row level security;


-- per notes page: active seconds, how far down you scrolled, and whether you finished it (feeds the quiz "read / not read" filter)
create table if not exists public.page_reads (
  user_id uuid not null references auth.users(id) on delete cascade,
  page    text not null,                       -- "<slug>:<unit number>", e.g. evs:3 or bajap101:2
  secs    int  not null default 0,
  max_pct real not null default 0,
  first_at timestamptz not null default now(),
  last_at timestamptz not null default now(),
  finished_at timestamptz,
  primary key (user_id, page)
);
alter table public.page_reads enable row level security;
revoke all on public.page_reads from anon, authenticated;
drop function if exists public.social_read_ping(int, text);
create or replace function public.social_read_ping(p_secs int, p_slug text default null, p_page text default null, p_pct real default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; d date; rl read_log%rowtype; credit int; elapsed numeric; newxp int; delta int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then return null; end if;
  d := local_today(pr.tz_min);
  insert into read_log (user_id, day) values (me, d) on conflict do nothing;
  select * into rl from read_log where user_id = me and day = d for update;
  elapsed := case when rl.last_at is null then 70 else extract(epoch from now() - rl.last_at) + 8 end;
  credit := greatest(0, least(coalesce(p_secs, 0), 120, elapsed::int));
  newxp := (rl.secs + credit) * 3 / 60;      -- 3 XP per active minute (whole XP only), no daily limit
  delta := newxp - rl.xp;
  update read_log set secs = secs + credit, xp = newxp, last_at = now() where user_id = me and day = d;
  if p_page is not null and p_page ~ '^[a-z0-9]{2,20}:[0-9]{1,3}$' then
    insert into page_reads (user_id, page, secs, max_pct) values (me, p_page, credit, least(1, greatest(0, coalesce(p_pct, 0))))
      on conflict (user_id, page) do update set secs = page_reads.secs + credit, max_pct = greatest(page_reads.max_pct, excluded.max_pct), last_at = now();
    update page_reads set finished_at = now() where user_id = me and page = p_page and finished_at is null and secs >= 120 and max_pct >= 0.8;
  end if;
  if rl.secs < 60 and rl.secs + credit >= 60 then perform streak_sync(me); end if;
  if delta > 0 then
    insert into xp_events (user_id, attempt_id, ts, day, kind, xp, meta) values (me, 'read:' || d, now(), d, 'read', newxp, jsonb_build_object('secs', rl.secs + credit))
      on conflict (user_id, attempt_id) do update set xp = excluded.xp, meta = excluded.meta;
    update profiles set xp = xp + delta where user_id = me;
  elsif credit > 0 then
    update xp_events set meta = jsonb_build_object('secs', rl.secs + credit) where user_id = me and attempt_id = 'read:' || d;
  end if;
  return jsonb_build_object('secs', rl.secs + credit, 'xp', newxp);
end $$;

create or replace function public.social_page_reads() returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('page', page, 'secs', secs, 'pct', round(max_pct::numeric, 2), 'done', finished_at is not null, 'at', last_at)) from page_reads where user_id = auth.uid()), '[]'::jsonb);
end $$;

-- check-in bonus: 50 XP you claim once every 5 hours
alter table public.profiles add column if not exists bonus_at timestamptz;
create or replace function public.bonus_json(p_at timestamptz) returns jsonb language sql stable as $$
  select jsonb_build_object('xp', 50, 'every_h', 5, 'ready', p_at is null or p_at + interval '5 hours' <= now(),
    'next_at', case when p_at is null or p_at + interval '5 hours' <= now() then null else (extract(epoch from p_at + interval '5 hours') * 1000)::bigint end)
$$;
create or replace function public.social_bonus_claim() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; d date; n int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me for update; if not found then raise exception 'no_profile'; end if;
  if pr.bonus_at is not null and pr.bonus_at + interval '5 hours' > now() then raise exception 'bonus_not_ready'; end if;
  d := local_today(pr.tz_min);
  insert into xp_events (user_id, attempt_id, ts, day, kind, xp, meta) values (me, 'bonus:' || (extract(epoch from now()) * 1000)::bigint, now(), d, 'bonus', 50, '{}'::jsonb);
  update profiles set xp = xp + 50, bonus_at = now() where user_id = me;
  return bonus_json(now());
end $$;

-- every chest you opened, newest first
create or replace function public.social_chest_log(p_before bigint default null, p_limit int default 40) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); lim int := least(greatest(coalesce(p_limit, 40), 1), 100); res jsonb; cnt int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select coalesce(jsonb_agg(x order by (x ->> 'ts')::bigint desc), '[]'::jsonb) into res from (
    select jsonb_build_object('ts', (extract(epoch from c.at) * 1000)::bigint, 'day', c.day, 'tier', case when c.tier like 'silver%' or c.tier = 'rs' then 'silver' when c.tier = 'rg' then 'gold' else 'daily' end, 'kind', c.kind, 'key', c.key, 'rarity', c.rarity, 'xp', c.xp) as x
      from chest_log c where c.user_id = me and (p_before is null or (extract(epoch from c.at) * 1000)::bigint < p_before) order by c.at desc limit lim + 1) t;
  cnt := jsonb_array_length(res);
  return jsonb_build_object('rows', (select coalesce(jsonb_agg(e), '[]'::jsonb) from (select e from jsonb_array_elements(res) with ordinality as t(e, o) order by o limit lim) z), 'more', cnt > lim);
end $$;

create or replace function public.social_quests(p_tz int default 0) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = auth.uid()) then return null; end if;
  return quest_state(auth.uid()) || jsonb_build_object('bonus', (select bonus_json(bonus_at) from profiles where user_id = auth.uid()));
end $$;

create or replace function public.social_quest_event(p_kind text) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if p_kind not in ('read_weak', 'share', 'review', 'insights') then raise exception 'bad_quest'; end if;
  select * into pr from profiles where user_id = me; if not found then return; end if;
  insert into quest_events (user_id, day, kind) values (me, local_today(pr.tz_min), p_kind) on conflict do nothing;
end $$;

create or replace function public.social_quest_claim(p_id text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; st jsonb; q jsonb; amt int; d date; n int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then raise exception 'no_profile'; end if;
  st := quest_state(me); d := (st ->> 'day')::date;
  if p_id = 'all' then
    if not (st -> 'all' ->> 'done')::boolean then raise exception 'quest_not_done'; end if;
    amt := quest_all_xp();
  else
    select x into q from jsonb_array_elements(st -> 'quests') x where x ->> 'id' = p_id;
    if q is null then raise exception 'bad_quest'; end if;
    if not (q ->> 'done')::boolean then raise exception 'quest_not_done'; end if;
    amt := (q ->> 'xp')::int;
  end if;
  insert into xp_events (user_id, attempt_id, ts, day, kind, xp, meta) values (me, 'quest:' || d || ':' || p_id, now(), d, 'quest', amt, jsonb_build_object('quest', p_id))
    on conflict (user_id, attempt_id) do nothing;
  get diagnostics n = row_count;
  if n = 0 then raise exception 'quest_claimed'; end if;
  update profiles set xp = profiles.xp + amt where user_id = me;
  return jsonb_build_object('xp', amt);
end $$;

do $$
declare f text;
begin
  foreach f in array array['social_read_ping(int, text, text, real)', 'social_page_reads()', 'social_bonus_claim()', 'social_chest_log(bigint, int)', 'social_set_global(boolean)', 'social_global(text, int, text)', 'social_quests(int)', 'social_quest_event(text)', 'social_quest_claim(text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
  revoke all on function public.league_rank(uuid, text, int) from public, anon, authenticated;
  revoke all on function public.league_ranks(uuid, int) from public, anon, authenticated;
  revoke all on function public.quest_state(uuid) from public, anon, authenticated;
  revoke all on function public.bonus_json(timestamptz) from public, anon;
end $$;

-- ---------------------------------------------------------------------------------------------------------------
-- league breakthrough: with at least twice the promotion XP for the current period you may cash it in and move up a tier right away.
-- The XP so far is spent (you start the new league at 0 for this period) and the rest of the period is safe from demotion.
-- ---------------------------------------------------------------------------------------------------------------
create or replace function public.social_breakthrough(p_kind text, p_tz int) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); tz int := least(greatest(coalesce(p_tz, 0), -840), 840); st league_state%rowtype; cur date; gross int; net int; c record; share text;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if p_kind not in ('day', 'week', 'month') then raise exception 'bad_league'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  perform settle_leagues(me, tz, true);
  select * into st from league_state where user_id = me and kind = p_kind for update;
  cur := period_floor(p_kind, local_today(tz));
  select coalesce(sum(e.xp), 0) into gross from xp_events e where e.user_id = me and e.day >= cur and e.day < period_next(p_kind, cur);
  net := case when st.spent_for = cur then greatest(gross - st.spent, 0) else gross end;
  select * into c from league_cut(p_kind, st.tier);
  if c.promote is null then raise exception 'league_top'; end if;
  if net < c.promote * 2 then raise exception 'breakthrough_not_ready'; end if;
  update league_state set tier = tier + 1, spent = gross, spent_for = cur, last_result = 'promoted', last_xp = net where user_id = me and kind = p_kind;
  select share_activity into share from profiles where user_id = me;
  if share is distinct from 'off' then insert into activity (user_id, kind, data) values (me, 'league', jsonb_build_object('ladder', p_kind, 'tier', st.tier + 1, 'result', 'promoted', 'breakthrough', true)); end if;
  perform grant_titles(me);
  return jsonb_build_object('tier', st.tier + 1, 'spent', net);
end $$;
revoke all on function public.social_breakthrough(text, int) from public, anon;
grant execute on function public.social_breakthrough(text, int) to authenticated;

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

alter table public.duel_queue add column if not exists summary jsonb not null default '{}'::jsonb;
alter table public.duel_queue add column if not exists pair uuid;
alter table public.duel_queue add column if not exists pair_at timestamptz;
alter table public.duel_queue add column if not exists vote uuid;            -- whose question format this player picked
alter table public.duel_queue add column if not exists skip uuid[] not null default '{}';
alter table public.duel_queue add column if not exists lobby_id uuid;         -- set when the search was started from an open lobby

-- Two searching players are PAIRED first (not matched): each sees both proposals and has 10 s to pick one.
-- Same pick from both -> the duel starts with that player's questions. Otherwise both go back to searching.
create or replace function public.duel_mm_try(p_me uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare a duel_queue%rowtype; b duel_queue%rowtype;
begin
  select * into a from duel_queue where user_id = p_me for update;
  if not found or a.duel_id is not null then return; end if;
  if a.pair is not null then perform duel_mm_resolve(p_me); select * into a from duel_queue where user_id = p_me; if not found or a.pair is not null or a.duel_id is not null then return; end if; end if;
  select * into b from duel_queue o
   where o.user_id <> p_me and o.duel_id is null and o.pair is null and o.beat > now() - interval '15 seconds'
     and not (o.user_id = any (a.skip)) and not (p_me = any (o.skip))
     and (o.lobby_id is null or exists (select 1 from duels l where l.id = o.lobby_id and l.status = 'lobby' and l.guest is null))
     and abs(o.level - a.level) <= 4 + floor(greatest(extract(epoch from (now() - a.since)), extract(epoch from (now() - o.since))) / 4)
   order by abs(o.level - a.level), o.since limit 1 for update skip locked;
  if not found then return; end if;
  update duel_queue set pair = case user_id when a.user_id then b.user_id else a.user_id end, pair_at = now(), vote = null where user_id in (a.user_id, b.user_id);
end $$;
revoke all on function public.duel_mm_try(uuid) from public, anon, authenticated;

-- settles a pair: both agree -> create the duel; disagree / out of time / partner gone -> un-pair and keep searching
create or replace function public.duel_mm_resolve(p_me uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare a duel_queue%rowtype; b duel_queue%rowtype; d duels%rowtype; st jsonb := duel_clean('{}'::jsonb); cd text; i int; q jsonb; n int; src duel_queue%rowtype; host duel_queue%rowtype; guest duel_queue%rowtype;
begin
  select * into a from duel_queue where user_id = p_me for update;
  if not found or a.pair is null or a.duel_id is not null then return; end if;
  select * into b from duel_queue where user_id = a.pair for update;
  if not found or b.pair is distinct from a.user_id or b.beat < now() - interval '15 seconds' then
    update duel_queue set pair = null, pair_at = null, vote = null where user_id = p_me; return;
  end if;
  if a.vote is not null and b.vote is not null and a.vote = b.vote then
    if a.vote = a.user_id then src := a; else src := b; end if;
    if a.since <= b.since then host := a; guest := b; else host := b; guest := a; end if;
    n := least(12, jsonb_array_length(src.qs));
    cd := upper(substr(md5(random()::text || clock_timestamp()::text), 1, 8));
    insert into duels (code, host, guest, status, settings, hp_host, hp_guest) values (cd, host.user_id, guest.user_id, 'lobby', st, (st ->> 'hp')::int, (st ->> 'hp')::int) returning * into d;
    for i in 0 .. n - 1 loop
      q := src.qs -> i;
      insert into duel_questions (duel_id, idx, kind, body, answer) values (d.id, i, case when i > 0 and random() < 0.25 then 'heal' else 'attack' end,
        jsonb_build_object('q', left(q ->> 'q', 800), 'o', q -> 'o', 's', left(coalesce(q ->> 's', ''), 40), 'c', left(coalesce(q ->> 'c', ''), 80), 'g', left(coalesce(q ->> 'g', ''), 80), 'l', left(coalesce(q ->> 'l', ''), 30)), (q ->> 'a')::int);
    end loop;
    perform duel_arm(d.id);
    update duels dd set status = 'cancelled' where dd.status = 'lobby' and dd.guest is null and dd.id in (a.lobby_id, b.lobby_id);
    update duel_queue set duel_id = d.id, code = d.code where user_id in (a.user_id, b.user_id);
    return;
  end if;
  -- both have voted differently, or the 20 s (+1 s grace) ran out
  if (a.vote is not null and b.vote is not null) or now() > a.pair_at + interval '21 seconds' then
    update duel_queue set pair = null, pair_at = null, vote = null, skip = (select array(select distinct x from unnest(skip || case user_id when a.user_id then b.user_id else a.user_id end) x)) where user_id in (a.user_id, b.user_id);
  end if;
end $$;
revoke all on function public.duel_mm_resolve(uuid) from public, anon, authenticated;

drop function if exists public.duel_mm_join(jsonb);
create or replace function public.duel_mm_join(p_questions jsonb, p_summary jsonb default '{}'::jsonb) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); n int; i int; q jsonb; o jsonb; lv int; sm jsonb;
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
  -- what the other player sees when you are paired: subjects, topics, levels, question count (sanitised)
  sm := jsonb_build_object(
    'subjects', coalesce((select jsonb_agg(left(x, 40)) from (select jsonb_array_elements_text(case when jsonb_typeof(p_summary -> 'subjects') = 'array' then p_summary -> 'subjects' else '[]'::jsonb end) x limit 8) z), '[]'::jsonb),
    'topics', coalesce((select jsonb_agg(left(x, 60)) from (select jsonb_array_elements_text(case when jsonb_typeof(p_summary -> 'topics') = 'array' then p_summary -> 'topics' else '[]'::jsonb end) x limit 6) z), '[]'::jsonb),
    'levels', coalesce((select jsonb_agg(left(x, 20)) from (select jsonb_array_elements_text(case when jsonb_typeof(p_summary -> 'levels') = 'array' then p_summary -> 'levels' else '[]'::jsonb end) x limit 8) z), '[]'::jsonb),
    'count', least(12, n));
  -- the question pool shown is the one that would actually be played
  delete from duel_queue where beat < now() - interval '2 minutes';
  update duel_queue set pair = null, pair_at = null, vote = null where pair = me;
  select level_of(xp) into lv from profiles where user_id = me;
  insert into duel_queue (user_id, since, beat, level, qs, summary) values (me, now(), now(), lv, p_questions, sm)
    on conflict (user_id) do update set since = now(), beat = now(), level = excluded.level, qs = excluded.qs, summary = excluded.summary, duel_id = null, code = null, pair = null, pair_at = null, vote = null, skip = '{}';
  perform duel_mm_try(me);
  return duel_mm_status();
end $$;

-- you click one of the two proposals: p_for = 'me' or 'them'
create or replace function public.duel_mm_vote(p_for text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); a duel_queue%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if p_for not in ('me', 'them') then raise exception 'bad_vote'; end if;
  select * into a from duel_queue where user_id = me for update;
  if found and a.pair is not null and a.duel_id is null then
    update duel_queue set vote = case p_for when 'me' then me else a.pair end where user_id = me;
    perform duel_mm_resolve(me);
  end if;
  return duel_mm_status();
end $$;

-- polled every ~1-2 s: keeps you in the queue, tries to pair you, shows the proposals, and tells you when a duel is ready
create or replace function public.duel_mm_status() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); r duel_queue%rowtype; o duel_queue%rowtype; waiting int; op profiles%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into r from duel_queue where user_id = me for update;
  if not found then return jsonb_build_object('state', 'idle'); end if;
  if r.duel_id is not null then
    delete from duel_queue where user_id = me;
    return jsonb_build_object('state', 'matched', 'code', r.code);
  end if;
  if r.lobby_id is not null and r.pair is null and not exists (select 1 from duels l where l.id = r.lobby_id and l.status = 'lobby' and l.guest is null) then
    delete from duel_queue where user_id = me; return jsonb_build_object('state', 'idle');      -- a friend joined (or the lobby closed): stop searching
  end if;
  update duel_queue set beat = now() where user_id = me;
  perform duel_mm_try(me);
  select * into r from duel_queue where user_id = me;
  if r.duel_id is not null then delete from duel_queue where user_id = me; return jsonb_build_object('state', 'matched', 'code', r.code); end if;
  if r.pair is not null then
    select * into o from duel_queue where user_id = r.pair;
    select * into op from profiles where user_id = r.pair;
    return jsonb_build_object('state', 'proposal',
      'opp', jsonb_build_object('username', op.username, 'display_name', op.display_name, 'level', level_of(op.xp), 'cls', op.cls),
      'mine', r.summary, 'theirs', o.summary,
      'my_vote', case when r.vote is null then null when r.vote = me then 'me' else 'them' end,
      'their_vote', case when o.vote is null then null when o.vote = r.pair then 'them' else 'me' end,
      'left_ms', greatest(0, round(extract(epoch from (r.pair_at + interval '20 seconds' - now())) * 1000)));
  end if;
  select count(*) into waiting from duel_queue where beat > now() - interval '15 seconds';
  return jsonb_build_object('state', 'searching', 'waited', round(extract(epoch from (now() - r.since))), 'searching', waiting);
end $$;

create or replace function public.duel_mm_leave() returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  update duel_queue set pair = null, pair_at = null, vote = null where pair = me;
  delete from duel_queue where user_id = me and duel_id is null;
end $$;

-- search for a stranger using the questions of the lobby you already created (you can stop and go back to waiting for friends)
create or replace function public.duel_mm_join_lobby(p_id uuid) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype; lv int; qs jsonb; sm jsonb; n int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id for update;
  if not found or d.host <> me or d.status <> 'lobby' or d.guest is not null then raise exception 'duel_not_found'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('q', body ->> 'q', 'o', body -> 'o', 's', body ->> 's', 'c', body ->> 'c', 'g', body ->> 'g', 'l', body ->> 'l', 'a', answer) order by idx), '[]'::jsonb), count(*)
    into qs, n from duel_questions where duel_id = d.id;
  if n < 3 then raise exception 'bad_questions'; end if;
  sm := jsonb_build_object(
    'subjects', coalesce((select jsonb_agg(x) from (select distinct body ->> 's' x from duel_questions where duel_id = d.id and coalesce(body ->> 's', '') <> '' limit 8) z), '[]'::jsonb),
    'topics', coalesce((select jsonb_agg(x) from (select distinct body ->> 'c' x from duel_questions where duel_id = d.id and coalesce(body ->> 'c', '') <> '' limit 6) z), '[]'::jsonb),
    'levels', coalesce((select jsonb_agg(x) from (select distinct body ->> 'l' x from duel_questions where duel_id = d.id and coalesce(body ->> 'l', '') <> '' limit 8) z), '[]'::jsonb),
    'tree', (select coalesce(jsonb_object_agg(s, grp), '{}'::jsonb) from (
        select s, jsonb_object_agg(g, labs) grp from (
          select s, g, jsonb_agg(c || ' · ' || cnt order by c) labs from (
            select coalesce(nullif(body ->> 's', ''), 'mixed') s, coalesce(body ->> 'g', '') g, coalesce(nullif(body ->> 'c', ''), 'various') c, count(*) cnt
              from duel_questions where duel_id = d.id group by 1, 2, 3) t group by s, g) u group by s) v),
    'count', least(12, n));
  delete from duel_queue where beat < now() - interval '2 minutes';
  update duel_queue set pair = null, pair_at = null, vote = null where pair = me;
  select level_of(xp) into lv from profiles where user_id = me;
  insert into duel_queue (user_id, since, beat, level, qs, summary, lobby_id) values (me, now(), now(), lv, qs, sm, d.id)
    on conflict (user_id) do update set since = now(), beat = now(), level = excluded.level, qs = excluded.qs, summary = excluded.summary, lobby_id = excluded.lobby_id,
      duel_id = null, code = null, pair = null, pair_at = null, vote = null, skip = '{}';
  perform duel_mm_try(me);
  return duel_mm_status();
end $$;

-- "skip opponent": drop the current pairing right away; both of you keep searching, but not for each other
create or replace function public.duel_mm_skip() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); a duel_queue%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into a from duel_queue where user_id = me for update;
  if found and a.pair is not null and a.duel_id is null then
    update duel_queue set pair = null, pair_at = null, vote = null, skip = (select array(select distinct x from unnest(skip || a.pair) x)) where user_id = me;
    update duel_queue set pair = null, pair_at = null, vote = null, skip = (select array(select distinct x from unnest(skip || me) x)) where user_id = a.pair and pair = me;
  end if;
  return duel_mm_status();
end $$;

-- "play again": the first to ask creates a fresh lobby with the same settings and questions; the other one joins it
-- the topics a finished duel was fought over (subject, section, level) so a rematch can draw fresh questions from them
create or replace function public.duel_topics(p_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) then raise exception 'duel_not_found'; end if;
  return jsonb_build_object('count', (select count(*) from duel_questions where duel_id = p_id),
    'sections', coalesce((select jsonb_agg(distinct jsonb_build_object('s', body ->> 's', 'c', body ->> 'c', 'g', body ->> 'g')) from duel_questions where duel_id = p_id), '[]'::jsonb),
    'levels', coalesce((select jsonb_agg(distinct body ->> 'l') from duel_questions where duel_id = p_id and coalesce(body ->> 'l', '') <> ''), '[]'::jsonb),
    'used', coalesce((select jsonb_agg(body ->> 'q') from duel_questions where duel_id = p_id), '[]'::jsonb));
end $$;
drop function if exists public.duel_rematch(uuid);
create or replace function public.duel_rematch(p_id uuid, p_questions jsonb default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); d duels%rowtype; nd duels%rowtype; cd text; opp uuid; n int; i int; q jsonb; o jsonb; fresh boolean := false;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into d from duels where id = p_id for update;
  if not found or me not in (d.host, coalesce(d.guest, d.host)) or d.status <> 'done' then raise exception 'duel_not_found'; end if;
  opp := case when me = d.host then d.guest else d.host end;
  if d.rematch is not null then
    select * into nd from duels where code = d.rematch for update;
    if found and nd.status = 'lobby' and nd.host <> me and nd.guest is null then update duels set guest = me where id = nd.id; end if;
    return jsonb_build_object('code', d.rematch);
  end if;
  if exists (select 1 from duels where status in ('lobby', 'active') and me in (host, coalesce(guest, host)) and created_at > now() - interval '3 hours') then raise exception 'already_in_duel'; end if;
  -- new questions from the same topics, chosen by the browser; without them the old set is replayed
  if p_questions is not null and jsonb_typeof(p_questions) = 'array' then
    n := jsonb_array_length(p_questions);
    if n between 3 and 60 then
      fresh := true;
      for i in 0 .. n - 1 loop
        q := p_questions -> i; o := q -> 'o';
        if jsonb_typeof(o) <> 'array' or jsonb_array_length(o) not between 2 and 6 or char_length(coalesce(q ->> 'q', '')) not between 1 and 800 or (q ->> 'a') !~ '^[0-9]+$' or (q ->> 'a')::int >= jsonb_array_length(o) then raise exception 'bad_questions'; end if;
        if exists (select 1 from jsonb_array_elements(o) e where jsonb_typeof(e) <> 'string' or char_length(e #>> '{}') > 400) then raise exception 'bad_questions'; end if;
      end loop;
    end if;
  end if;
  loop
    cd := upper(substr(md5(random()::text || clock_timestamp()::text), 1, 8));
    begin
      insert into duels (code, host, settings, hp_host, hp_guest) values (cd, me, d.settings, (d.settings ->> 'hp')::int, (d.settings ->> 'hp')::int) returning * into nd; exit;
    exception when unique_violation then null; end;
  end loop;
  if fresh then
    for i in 0 .. n - 1 loop
      q := p_questions -> i;
      insert into duel_questions (duel_id, idx, kind, body, answer) values (nd.id, i, case when i > 0 and random() < 0.25 then 'heal' else 'attack' end,
        jsonb_build_object('q', left(q ->> 'q', 800), 'o', q -> 'o', 's', left(coalesce(q ->> 's', ''), 40), 'c', left(coalesce(q ->> 'c', ''), 80), 'g', left(coalesce(q ->> 'g', ''), 80), 'l', left(coalesce(q ->> 'l', ''), 30)), (q ->> 'a')::int);
    end loop;
  else
    insert into duel_questions (duel_id, idx, kind, body, answer)
      select nd.id, idx, case when idx > 0 and random() < 0.25 then 'heal' else 'attack' end, body, answer from duel_questions where duel_id = d.id order by idx;
  end if;
  update duels set rematch = nd.code, rematch_by = me where id = d.id;
  return jsonb_build_object('code', nd.code);
end $$;

do $$
declare f text;
begin
  foreach f in array array['duel_mm_join_lobby(uuid)', 'duel_mm_skip()', 'duel_rematch(uuid, jsonb)', 'duel_topics(uuid)', 'duel_mm_join(jsonb, jsonb)', 'duel_mm_vote(text)', 'duel_mm_status()', 'duel_mm_leave()'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;

-- ===== Group chats: several friends in one conversation (max 20 members) =====
create table if not exists public.chat_groups (
  id bigserial primary key,
  name text not null check (char_length(name) between 1 and 40),
  owner uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);
create table if not exists public.chat_group_members (
  group_id bigint not null references public.chat_groups(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  joined_at timestamptz not null default now(),
  last_read bigint not null default 0,
  primary key (group_id, user_id)
);
create index if not exists chat_group_members_user on public.chat_group_members(user_id);
create table if not exists public.group_messages (
  id bigserial primary key,
  group_id bigint not null references public.chat_groups(id) on delete cascade,
  sender uuid references auth.users(id) on delete set null,
  kind text not null default 'msg',            -- msg | sys (joined / left / renamed)
  body text not null default '',
  att jsonb,
  created_at timestamptz not null default now(),
  edited_at timestamptz,
  deleted boolean not null default false
);
create index if not exists group_messages_g on public.group_messages(group_id, id);
create table if not exists public.group_reactions (
  message_id bigint not null references public.group_messages(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  emoji text not null, created_at timestamptz not null default now(),
  primary key (message_id, user_id, emoji)
);
alter table public.chat_groups enable row level security; alter table public.chat_group_members enable row level security;
alter table public.group_messages enable row level security; alter table public.group_reactions enable row level security;
revoke all on public.chat_groups, public.chat_group_members, public.group_messages, public.group_reactions from anon, authenticated;

create or replace function public.grp_member(p_g bigint, p_u uuid) returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select exists (select 1 from chat_group_members where group_id = p_g and user_id = p_u) $$;
revoke all on function public.grp_member(bigint, uuid) from public, anon, authenticated;

create or replace function public.grp_sys(p_g bigint, p_body text) returns void language sql security definer set search_path = public, pg_temp as $$
  insert into group_messages (group_id, sender, kind, body) values (p_g, null, 'sys', p_body) $$;
revoke all on function public.grp_sys(bigint, text) from public, anon, authenticated;

-- files shared in a group can be read by every member (as well as the uploader and DM partners as before)
create or replace function public.chat_can_read(p_name text) returns boolean language sql stable security definer set search_path = public, pg_temp as $$
  select auth.uid() is not null and (
    (storage.foldername(p_name))[1] = auth.uid()::text
    or exists (select 1 from messages m where m.att ->> 'path' = p_name and not m.deleted and auth.uid() in (m.sender, m.recipient) and are_friends(m.sender, m.recipient))
    or exists (select 1 from group_messages g where g.att ->> 'path' = p_name and not g.deleted and grp_member(g.group_id, auth.uid()))) $$;

create or replace function public.group_create(p_name text, p_members text[]) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); nm text := btrim(coalesce(p_name, '')); g bigint; u text; t uuid; seen uuid[] := array[me];
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  if char_length(nm) not between 1 and 40 then raise exception 'bad_name'; end if;
  if coalesce(array_length(p_members, 1), 0) not between 1 and 19 then raise exception 'bad_members'; end if;
  if (select count(*) from chat_groups where owner = me and created_at > now() - interval '1 day') >= 10 then raise exception 'rate_limited'; end if;
  insert into chat_groups (name, owner) values (nm, me) returning id into g;
  insert into chat_group_members (group_id, user_id) values (g, me);
  foreach u in array p_members loop
    select user_id into t from profiles where username = lower(trim(u));
    if t is null or not are_friends(me, t) then raise exception 'not_friends'; end if;
    if t = any (seen) then continue; end if;
    seen := seen || t; insert into chat_group_members (group_id, user_id) values (g, t);
  end loop;
  perform grp_sys(g, (select display_name from profiles where user_id = me) || ' created the group');
  return jsonb_build_object('id', g);
end $$;

create or replace function public.group_add(p_id bigint, p_usernames text[]) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); u text; t uuid;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not grp_member(p_id, me) then raise exception 'group_not_found'; end if;
  foreach u in array coalesce(p_usernames, '{}') loop
    select user_id into t from profiles where username = lower(trim(u));
    if t is null or not are_friends(me, t) then raise exception 'not_friends'; end if;
    if grp_member(p_id, t) then continue; end if;
    if (select count(*) from chat_group_members where group_id = p_id) >= 20 then raise exception 'group_full'; end if;
    insert into chat_group_members (group_id, user_id, last_read) values (p_id, t, (select coalesce(max(id), 0) from group_messages where group_id = p_id));
    perform grp_sys(p_id, (select display_name from profiles where user_id = t) || ' was added by ' || (select display_name from profiles where user_id = me));
  end loop;
end $$;

create or replace function public.group_leave(p_id bigint) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); g chat_groups%rowtype; nxt uuid; nm text;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into g from chat_groups where id = p_id for update;
  if not found or not grp_member(p_id, me) then raise exception 'group_not_found'; end if;
  select display_name into nm from profiles where user_id = me;
  delete from chat_group_members where group_id = p_id and user_id = me;
  select user_id into nxt from chat_group_members where group_id = p_id order by joined_at, user_id limit 1;
  if nxt is null then delete from chat_groups where id = p_id; return; end if;
  if g.owner = me then update chat_groups set owner = nxt where id = p_id; end if;
  perform grp_sys(p_id, coalesce(nm, 'Someone') || ' left');
end $$;

create or replace function public.group_remove(p_id bigint, p_username text) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); t uuid;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from chat_groups where id = p_id and owner = me) then raise exception 'not_owner'; end if;
  select user_id into t from profiles where username = lower(trim(coalesce(p_username, '')));
  if t is null or t = me or not grp_member(p_id, t) then raise exception 'group_not_found'; end if;
  delete from chat_group_members where group_id = p_id and user_id = t;
  perform grp_sys(p_id, (select display_name from profiles where user_id = t) || ' was removed');
end $$;

create or replace function public.group_rename(p_id bigint, p_name text) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); nm text := btrim(coalesce(p_name, ''));
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not grp_member(p_id, me) then raise exception 'group_not_found'; end if;
  if char_length(nm) not between 1 and 40 then raise exception 'bad_name'; end if;
  update chat_groups set name = nm where id = p_id;
  perform grp_sys(p_id, (select display_name from profiles where user_id = me) || ' renamed the group to “' || nm || '”');
end $$;

create or replace function public.group_inbox() returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  return coalesce((select jsonb_agg(x order by (x ->> 'last_at') desc nulls last) from (
    select jsonb_build_object('id', g.id, 'name', g.name, 'owner', g.owner = me, 'members', (select count(*) from chat_group_members c where c.group_id = g.id),
      'online', (select count(*) from chat_group_members c join profiles op on op.user_id = c.user_id where c.group_id = g.id and op.user_id <> me and op.show_online and op.last_seen > now() - interval '90 seconds'),
      'last_body', case when l.id is null then null when l.deleted then '' else left(l.body, 80) end, 'last_att', l.att is not null and not coalesce(l.deleted, false),
      'last_kind', l.kind, 'last_mine', l.sender = me, 'last_by', (select display_name from profiles p where p.user_id = l.sender), 'last_at', coalesce(l.created_at, g.created_at),
      'unread', (select count(*) from group_messages u where u.group_id = g.id and u.id > m.last_read and u.kind = 'msg' and not u.deleted and u.sender is distinct from me)) as x
    from chat_group_members m join chat_groups g on g.id = m.group_id
    left join lateral (select * from group_messages z where z.group_id = g.id order by z.id desc limit 1) l on true
    where m.user_id = me) s), '[]'::jsonb);
end $$;

create or replace function public.group_info(p_id bigint) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); g chat_groups%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into g from chat_groups where id = p_id;
  if not found or not grp_member(p_id, me) then raise exception 'group_not_found'; end if;
  return jsonb_build_object('id', g.id, 'name', g.name, 'owner', g.owner = me, 'members', (select jsonb_agg(jsonb_build_object('username', p.username, 'display_name', p.display_name, 'avatar', p.avatar, 'cls', p.cls,
      'owner', p.user_id = g.owner, 'me', p.user_id = me, 'last_seen', case when p.show_online or p.user_id = me then p.last_seen end, 'online', (p.show_online or p.user_id = me) and p.last_seen > now() - interval '90 seconds', 'friend', p.user_id = me or are_friends(me, p.user_id)) order by p.user_id = g.owner desc, c.joined_at)
    from chat_group_members c join profiles p on p.user_id = c.user_id where c.group_id = g.id));
end $$;

create or replace function public.group_thread(p_id bigint, p_limit int default 60) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); lim int := least(greatest(coalesce(p_limit, 60), 1), 200);
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not grp_member(p_id, me) then raise exception 'group_not_found'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', z.id, 'mine', z.sender = me, 'kind', z.kind, 'body', case when z.deleted then '' else z.body end, 'att', case when z.deleted then null else z.att end,
      'at', z.created_at, 'deleted', z.deleted, 'edited', z.edited_at is not null, 'meta', null,
      'from', (select jsonb_build_object('username', p.username, 'display_name', p.display_name, 'avatar', p.avatar, 'th', p.chat_theme) from profiles p where p.user_id = z.sender),
      'reactions', case when z.deleted then '[]'::jsonb else coalesce((select jsonb_agg(jsonb_build_object('e', e, 'n', n, 'mine', mine) order by first_at) from (
          select r.emoji as e, count(*) as n, bool_or(r.user_id = me) as mine, min(r.created_at) as first_at from group_reactions r where r.message_id = z.id group by r.emoji) rr), '[]'::jsonb) end) order by z.id)
    from (select * from group_messages m where m.group_id = p_id order by m.id desc limit lim) z), '[]'::jsonb);
end $$;

create or replace function public.group_send(p_id bigint, p_body text, p_att jsonb default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); b text := coalesce(p_body, ''); a jsonb := null; m group_messages%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not grp_member(p_id, me) then raise exception 'group_not_found'; end if;
  if char_length(b) > 2000 then raise exception 'too_long'; end if;
  if p_att is not null then
    if jsonb_typeof(p_att) <> 'object' or (p_att ->> 'path') is null or (p_att ->> 'path') not like (me::text || '/%') or position('..' in (p_att ->> 'path')) > 0 then raise exception 'bad_attachment'; end if;
    a := jsonb_build_object('path', p_att ->> 'path', 'name', left(coalesce(p_att ->> 'name', 'file'), 120), 'type', left(coalesce(p_att ->> 'type', ''), 80),
                            'size', least(greatest(coalesce((p_att ->> 'size')::bigint, 0), 0), 10485760));
  end if;
  if btrim(b) = '' and a is null then raise exception 'empty'; end if;
  if (select count(*) from group_messages where sender = me and created_at > now() - interval '1 minute') >= 30 then raise exception 'rate_limited'; end if;
  insert into group_messages (group_id, sender, body, att) values (p_id, me, b, a) returning * into m;
  update chat_group_members set last_read = m.id where group_id = p_id and user_id = me;
  return jsonb_build_object('id', m.id, 'mine', true, 'kind', 'msg', 'body', m.body, 'att', m.att, 'at', m.created_at, 'deleted', false, 'edited', false, 'meta', null, 'reactions', '[]'::jsonb,
    'from', (select jsonb_build_object('username', username, 'display_name', display_name, 'avatar', avatar) from profiles where user_id = me));
end $$;

create or replace function public.group_mark_read(p_id bigint) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  update chat_group_members set last_read = coalesce((select max(id) from group_messages where group_id = p_id), 0) where group_id = p_id and user_id = me;
end $$;

create or replace function public.group_delete_msg(p_id bigint) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  update group_messages set deleted = true, body = '', att = null where id = p_id and kind = 'msg' and sender = me and grp_member(group_id, me);
  return found;
end $$;

create or replace function public.group_edit_msg(p_id bigint, p_body text) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); b text := btrim(coalesce(p_body, ''));
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if char_length(b) > 2000 then raise exception 'too_long'; end if;
  update group_messages set body = b, edited_at = now() where id = p_id and kind = 'msg' and sender = me and not deleted and grp_member(group_id, me) and (b <> '' or att is not null);
  return found;
end $$;

create or replace function public.group_react(p_id bigint, p_emoji text) returns boolean
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); m group_messages%rowtype; e text := btrim(coalesce(p_emoji, ''));
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if e = '' or char_length(e) > 12 or e ~ '[A-Za-z0-9<>&"'']' then raise exception 'bad_emoji'; end if;
  select * into m from group_messages where id = p_id and not deleted and kind = 'msg';
  if m.id is null or not grp_member(m.group_id, me) then raise exception 'group_not_found'; end if;
  if exists (select 1 from group_reactions where message_id = p_id and user_id = me and emoji = e) then delete from group_reactions where message_id = p_id and user_id = me and emoji = e; return false; end if;
  insert into group_reactions (message_id, user_id, emoji) values (p_id, me, e); return true;
end $$;

do $$
declare f text;
begin
  foreach f in array array['group_create(text,text[])', 'group_add(bigint,text[])', 'group_leave(bigint)', 'group_remove(bigint,text)', 'group_rename(bigint,text)', 'group_inbox()', 'group_info(bigint)',
    'group_thread(bigint,int)', 'group_send(bigint,text,jsonb)', 'group_mark_read(bigint)', 'group_delete_msg(bigint)', 'group_edit_msg(bigint,text)', 'group_react(bigint,text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;


-- ===== streak: rebuilt from active days (quiz with answers, duel played, 1+ min of reading), bridged by the freezes that were used =====
create or replace function public.streak_sync(p_user uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare pr profiles%rowtype; r record; prev date; run int := 0; best int := 0; lastday date;
begin
  select * into pr from profiles where user_id = p_user; if not found then return; end if;
  for r in select d, bool_or(real) as real from (
      select day as d, true as real from xp_events where user_id = p_user and kind = 'quiz' and coalesce((meta ->> 'answered')::int, 0) >= 1
      union all select day, true from xp_events where user_id = p_user and kind = 'duel'
      union all select day, true from read_log where user_id = p_user and secs >= 60
      union all select e.day - g, false from xp_events e, generate_series(1, 10) g where e.user_id = p_user and g <= coalesce((e.meta ->> 'freeze')::int, 0)) x group by d order by d loop
    if prev is not null and r.d = prev + 1 then run := run + (case when r.real then 1 else 0 end);       -- a day saved by a freeze keeps the streak alive but does not add to it
    elsif r.real then run := 1; else continue; end if;
    best := greatest(best, run); prev := r.d; lastday := r.d;
  end loop;
  if lastday is null then return; end if;
  update profiles set streak = run, best_streak = greatest(pr.best_streak, best), last_day = lastday where user_id = p_user;
end $$;
revoke all on function public.streak_sync(uuid) from public, anon, authenticated;

-- one-off catch-up for everyone
do $$ declare u uuid; begin for u in select user_id from profiles loop perform streak_sync(u); end loop; end $$;

-- existing databases: widen the league tier check to allow Mythic
alter table public.league_state drop constraint if exists league_state_tier_check;
alter table public.league_state add constraint league_state_tier_check check (tier between 0 and 6);

revoke all on function public.social_set_card_stats(text[]) from public, anon;
grant execute on function public.social_set_card_stats(text[]) to authenticated;

do $$
declare f text;
begin
  foreach f in array array['duel_answer(uuid,int,int,int)', 'duel_ready(uuid)', 'duel_ping(uuid,int)', 'duel_claim_timeout(uuid)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
drop function if exists public.duel_answer(uuid, int, int);


-- ===== wave 7: league freeze, duel history, presence, profile pictures =====
-- put a league freeze (from your items) on one ladder; the next demotion there is cancelled automatically
create or replace function public.social_allocate_freeze(p_kind text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if p_kind not in ('day', 'week', 'month') then raise exception 'bad_item'; end if;
  select * into pr from profiles where user_id = me for update; if not found then raise exception 'no_profile'; end if;
  if coalesce((pr.inv ->> 'lfreeze')::int, 0) < 1 then raise exception 'no_item'; end if;
  perform settle_leagues(me, pr.tz_min, true);
  update profiles set inv = jsonb_set(inv, '{lfreeze}', to_jsonb((inv ->> 'lfreeze')::int - 1)) where user_id = me;
  update league_state set freezes = least(freezes + 1, 9) where user_id = me and kind = p_kind;
  return jsonb_build_object('kind', p_kind, 'freezes', (select freezes from league_state where user_id = me and kind = p_kind));
end $$;

-- finished duels, newest first
create or replace function public.social_duel_history(p_limit int default 40) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  return coalesce((select jsonb_agg(x order by (x ->> 'at') desc) from (
    select jsonb_build_object('id', d.id, 'at', d.ended_at,
      'outcome', case when d.winner is null then 'draw' when d.winner = me then 'win' else 'loss' end, 'how', d.result,
      'my_hp', case when d.host = me then d.hp_host else d.hp_guest end, 'opp_hp', case when d.host = me then d.hp_guest else d.hp_host end,
      'questions', (select count(*) from duel_questions q where q.duel_id = d.id), 'secs', extract(epoch from d.ended_at - d.started_at)::int,
      'xp', coalesce((select e.xp from xp_events e where e.user_id = me and e.attempt_id = 'duel:' || d.id), 0),
      'opp', (select jsonb_build_object('username', o.username, 'display_name', o.display_name, 'avatar', o.avatar, 'cls', o.cls)
                from profiles o where o.user_id = case when d.host = me then d.guest else d.host end)) as x
      from duels d where d.status = 'done' and me in (d.host, coalesce(d.guest, d.host)) and d.ended_at is not null
     order by d.ended_at desc limit least(greatest(coalesce(p_limit, 40), 1), 100)) t), '[]'::jsonb);
end $$;

-- "I'm here": called about once a minute while the hub or a dashboard is open
create or replace function public.social_ping() returns void
language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then return; end if;
  update profiles set last_seen = now() where user_id = auth.uid() and (last_seen is null or last_seen < now() - interval '20 seconds');
end $$;

create or replace function public.social_set_online(p_show boolean) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  update profiles set show_online = coalesce(p_show, true) where user_id = auth.uid();
end $$;

-- profile picture: '' (back to the Google photo), a https photo URL, or a generated one:
--   pfp:<class>:<pose>:<view>:<tier>[:<equipped cosmetic ids joined by .>]   pfp:i:<icon>:<colour>
-- the cosmetics part is filled in by the server from what you have equipped for that class (kept in step by pfp_sync)
create or replace function public.pfp_cos(p_user uuid, p_cls text) returns text
language sql stable security definer set search_path = public, pg_temp as $$
  select coalesce(string_agg(c.id, '.' order by c.id), '') from profiles pr, cos_catalog() c
   where pr.user_id = p_user and c.cls = p_cls and c.slot in ('head', 'back', 'chest', 'aura', 'weapon')
     and c.id = any (case when pr.cls = p_cls then pr.cos else coalesce((select array_agg(x) from jsonb_array_elements_text(pr.cos_by_cls -> p_cls) x), '{}') end)
     and c.id = any (cos_have(p_user)) $$;
create or replace function public.pfp_sync(p_user uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare a text; m text[]; cs text;
begin
  select avatar into a from profiles where user_id = p_user;
  m := regexp_match(coalesce(a, ''), '^pfp:(warrior|archer|wizard|engineer|striker):(idle|attack|hit|win|lose):(head|bust|full):([0-9])(:[a-z0-9_.]*)?$');
  if m is null then return; end if;
  cs := pfp_cos(p_user, m[1]);
  update profiles set avatar = 'pfp:' || m[1] || ':' || m[2] || ':' || m[3] || ':' || m[4] || case when cs = '' then '' else ':' || cs end where user_id = p_user;
end $$;
create or replace function public.social_set_avatar(p_avatar text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); a text := coalesce(p_avatar, '');
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  if char_length(a) > 400 then raise exception 'bad_avatar'; end if;
  if a <> '' and a !~ '^https://[^ ]+$' and a !~ '^pfp:(warrior|archer|wizard|engineer|striker):(idle|attack|hit|win|lose):(head|bust|full):[0-9](:[a-z0-9_.]*)?$' and a !~ '^pfp:i:[a-z]{2,12}:[0-9]$' then raise exception 'bad_avatar'; end if;
  update profiles set avatar = a where user_id = me;
  perform pfp_sync(me);
  return social_me((select tz_min from profiles where user_id = me));
end $$;

do $$
declare f text;
begin
  foreach f in array array['social_allocate_freeze(text)', 'social_duel_history(int)', 'social_ping()', 'social_set_online(boolean)', 'social_set_avatar(text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;


-- ===== wave 8: arenas, friend codes =====
-- arenas: some unlock with your league tier (every 5 levels), others with the number of duels you have played
create or replace function public.arena_req(p_ls text) returns int[]       -- {kind, n}: kind 0 = open, 1 = tier n, 2 = n duels played
language sql immutable as $$
  select case p_ls when 'ruins' then array[1, 1] when 'sky' then array[1, 3] when 'dojo' then array[2, 5] when 'colosseum' then array[2, 25]
                   when 'neon' then array[2, 50] when 'cosmos' then array[2, 100] when 'citadel' then array[1, 8] when 'throne' then array[1, 9] else array[0, 0] end $$;
create or replace function public.arena_ok(p_user uuid, p_ls text) returns boolean
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare r int[] := arena_req(p_ls); pr profiles%rowtype;
begin
  if r[1] = 0 then return true; end if;
  select * into pr from profiles where user_id = p_user; if not found then return false; end if;
  if r[1] = 1 then return least(9, (level_of(pr.xp) - 1) / 5) >= r[2]; end if;
  return (select count(*) from duels d where d.status = 'done' and p_user in (d.host, coalesce(d.guest, d.host))) >= r[2];
end $$;

-- friend codes: a code you give out links you to the friend who enters it. For a week after the link goes live you earn
-- 10% of the XP that friend makes. Up to 3 links are live at once; further friends wait in a queue and go live as slots free up.
alter table public.profiles add column if not exists friend_code text;
create unique index if not exists profiles_friend_code on public.profiles (friend_code);
create table if not exists public.friend_links (
  id         bigint generated always as identity primary key,
  giver      uuid not null references auth.users(id) on delete cascade,
  taker      uuid not null unique references auth.users(id) on delete cascade,
  status     text not null default 'queued' check (status in ('queued', 'active', 'ended')),
  created_at timestamptz not null default now(),
  started_at timestamptz, ends_at timestamptz,
  earned     int not null default 0
);
create index if not exists friend_links_giver on public.friend_links (giver, status);
alter table public.friend_links enable row level security;
revoke all on public.friend_links from anon, authenticated;

create or replace function public.link_refresh(p_giver uuid) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
declare n int; r record;
begin
  update friend_links set status = 'ended' where giver = p_giver and status = 'active' and ends_at <= now();
  select count(*) into n from friend_links where giver = p_giver and status = 'active';
  for r in select id from friend_links where giver = p_giver and status = 'queued' order by created_at, id limit greatest(0, 3 - n) loop
    update friend_links set status = 'active', started_at = now(), ends_at = now() + interval '7 days' where id = r.id;
  end loop;
end $$;

alter table public.profiles add column if not exists friend_code_wk date;
-- the week (Monday) a code belongs to, in the owner's own time zone; a new code is issued every week
create or replace function public.code_week(p_tz int) returns date language sql stable as $$
  select date_trunc('week', now() + make_interval(mins => coalesce(p_tz, 0)))::date $$;

create or replace function public.friend_code_of(p_user uuid) returns text
language plpgsql security definer set search_path = public, pg_temp as $$
declare c text; i int := 0; al text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; wk date; pr profiles%rowtype;
begin
  select * into pr from profiles where user_id = p_user; if not found then return null; end if;
  wk := code_week(pr.tz_min);
  if pr.friend_code is not null and pr.friend_code_wk is null then update profiles set friend_code_wk = wk where user_id = p_user; return pr.friend_code; end if;
  if pr.friend_code is not null and pr.friend_code_wk >= wk then return pr.friend_code; end if;
  loop
    c := ''; for i in 1 .. 8 loop c := c || substr(al, 1 + floor(random() * 32)::int, 1); end loop;
    begin update profiles set friend_code = c, friend_code_wk = wk where user_id = p_user; return c;
    exception when unique_violation then null; end;
  end loop;
end $$;

create or replace function public.xp_link_trigger() returns trigger
language plpgsql security definer set search_path = public, pg_temp as $$
declare l friend_links%rowtype; amt int; gt int; who text;
begin
  if new.kind = 'referral' or new.xp <= 0 or new.attempt_id = 'welcome' then return new; end if;
  select * into l from friend_links where taker = new.user_id and status in ('queued', 'active');
  if not found then return new; end if;
  perform link_refresh(l.giver);
  select * into l from friend_links where id = l.id;
  if l.status <> 'active' or l.ends_at <= now() then return new; end if;
  amt := round(new.xp * 0.1)::int; if amt < 1 then return new; end if;
  select tz_min into gt from profiles where user_id = l.giver; select username into who from profiles where user_id = new.user_id;
  insert into xp_events (user_id, attempt_id, ts, day, kind, xp, meta) values (l.giver, 'ref:' || new.id, now(), local_today(coalesce(gt, 0)), 'referral', amt, jsonb_build_object('from', who))
    on conflict do nothing;
  if found then
    update profiles set xp = xp + amt where user_id = l.giver;
    update friend_links set earned = earned + amt where id = l.id;
  end if;
  return new;
end $$;
drop trigger if exists xp_events_link on public.xp_events;
create trigger xp_events_link after insert on public.xp_events for each row execute function public.xp_link_trigger();

create or replace function public.social_friend_codes() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid();
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  perform link_refresh(me);
  return jsonb_build_object('code', friend_code_of(me), 'max', 3, 
    'total', (select coalesce(sum(earned), 0) from friend_links where giver = me),
    'links', (select coalesce(jsonb_agg(jsonb_build_object('username', o.username, 'display_name', o.display_name, 'avatar', o.avatar, 'status', l.status, 'ends_at', l.ends_at, 'earned', l.earned,
                'pos', case when l.status = 'queued' then (select count(*) from friend_links q where q.giver = me and q.status = 'queued' and (q.created_at, q.id) <= (l.created_at, l.id)) end)
                order by (l.status = 'active') desc, l.created_at), '[]'::jsonb)
                from friend_links l join profiles o on o.user_id = l.taker where l.giver = me and l.status in ('active', 'queued')),
    'past', (select count(*) from friend_links where giver = me and status = 'ended'),
    'mine', (select jsonb_build_object('username', o.username, 'display_name', o.display_name, 'status', l.status, 'ends_at', l.ends_at,
                'pos', case when l.status = 'queued' then (select count(*) from friend_links q where q.giver = l.giver and q.status = 'queued' and (q.created_at, q.id) <= (l.created_at, l.id)) end)
               from friend_links l join profiles o on o.user_id = l.giver where l.taker = me));
end $$;

create or replace function public.social_redeem_code(p_code text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); g uuid; l friend_links%rowtype; c text := upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g'));
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if not exists (select 1 from profiles where user_id = me) then raise exception 'no_profile'; end if;
  if exists (select 1 from friend_links where taker = me) then raise exception 'code_used'; end if;
  select user_id into g from profiles where friend_code = c and coalesce(friend_code_wk, code_week(tz_min)) >= code_week(tz_min); if g is null then raise exception 'bad_code'; end if;
  if g = me then raise exception 'own_code'; end if;
  perform link_refresh(g);
  if (select count(*) from friend_links where giver = g and status = 'queued') >= 5 then raise exception 'code_full'; end if;      -- 3 live links + up to 5 waiting
  insert into friend_links (giver, taker) values (g, me) returning * into l;
  -- they become friends too
  insert into friendships (requester, addressee, status) values (g, me, 'accepted') on conflict do nothing;
  update friendships set status = 'accepted' where least(requester, addressee) = least(g, me) and greatest(requester, addressee) = greatest(g, me) and status <> 'accepted';
  perform link_refresh(g);
  select * into l from friend_links where id = l.id;
  return jsonb_build_object('status', l.status, 'giver', (select username from profiles where user_id = g), 'ends_at', l.ends_at);
end $$;
do $$
declare f text;
begin
  foreach f in array array['social_friend_codes()', 'social_redeem_code(text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
  foreach f in array array['arena_req(text)', 'arena_ok(uuid, text)', 'link_refresh(uuid)', 'friend_code_of(uuid)', 'xp_link_trigger()', 'pfp_cos(uuid, text)', 'pfp_sync(uuid)'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f);
  end loop;
end $$;

-- ---------------------------------------------------------------------------------------------------------------
-- Lecture log: what each lecture covered (filled in after class, any date), so the hub can show "taught but not read yet"
-- and offer a quick check on it.
-- ---------------------------------------------------------------------------------------------------------------
create table if not exists public.lectures (
  id         bigint generated always as identity primary key,
  user_id    uuid not null references auth.users(id) on delete cascade,
  day        date not null,
  slug       text not null,
  sections   jsonb not null default '[]'::jsonb,       -- [{ "id": "...", "label": "...", "page": "evs:3" }]
  note       text,
  created_at timestamptz not null default now()
);
create index if not exists lectures_user_day on public.lectures (user_id, day desc);
alter table public.lectures enable row level security;
revoke all on public.lectures from anon, authenticated;

create or replace function public.lecture_add(p_day date, p_slug text, p_sections jsonb, p_note text default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); n int; nid bigint;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  if p_slug is null or p_slug !~ '^[a-z0-9]{2,20}$' then raise exception 'bad_subject'; end if;
  if p_day is null or p_day > current_date + 1 or p_day < current_date - 400 then raise exception 'bad_day'; end if;
  if jsonb_typeof(p_sections) <> 'array' or jsonb_array_length(p_sections) = 0 or jsonb_array_length(p_sections) > 40 then raise exception 'bad_sections'; end if;
  select count(*) into n from lectures where user_id = me and created_at > now() - interval '1 day';
  if n >= 30 then raise exception 'too_many'; end if;
  insert into lectures (user_id, day, slug, sections, note) values (me, p_day, p_slug, p_sections, left(nullif(trim(coalesce(p_note, '')), ''), 300)) returning id into nid;
  return jsonb_build_object('id', nid);
end $$;

create or replace function public.lecture_list(p_limit int default 60) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', id, 'day', day, 'slug', slug, 'sections', sections, 'note', note) order by day desc, id desc)
                     from (select * from lectures where user_id = auth.uid() order by day desc, id desc limit least(greatest(coalesce(p_limit, 60), 1), 200)) x), '[]'::jsonb);
end $$;

create or replace function public.lecture_del(p_id bigint) returns void
language plpgsql security definer set search_path = public, pg_temp as $$
begin
  if auth.uid() is null then raise exception 'not_signed_in'; end if;
  delete from lectures where id = p_id and user_id = auth.uid();
end $$;

grant execute on function public.lecture_add(date, text, jsonb, text), public.lecture_list(int), public.lecture_del(bigint) to authenticated;

-- one-time backfill of the spaced-repetition memory from your existing answers (oldest first), so the new XP rules do not treat everything as unseen
do $$
declare a record; r jsonb;
begin
  if exists (select 1 from public.qmem limit 1) then return; end if;
  for a in select user_id, ts, data from public.attempts where jsonb_typeof(data -> 'rows') = 'array' order by ts loop
    for r in select value from jsonb_array_elements(a.data -> 'rows') loop
      if jsonb_typeof(r) = 'array' and (r ->> 4) is not null and (r ->> 3) in ('0', '1') then
        perform public.qmem_apply(a.user_id, left(r ->> 4, 80), (r ->> 3) = '1', case when (r ->> 5) ~ '^[0-2]$' then (r ->> 5)::int else 0 end, to_timestamp(a.ts / 1000.0));
      end if;
    end loop;
  end loop;
end $$;

-- ===== 7-day reward streak: claim once per day after doing a little studying; miss a day and it restarts.
-- XP rises each day, day 3 = silver chest, day 7 = gold chest (silver, but nothing below epic).
create table if not exists public.reward_streak (
  user_id uuid primary key references auth.users(id) on delete cascade,
  day_n int not null default 0,          -- the day (1..7) you last claimed
  last_day date,
  best int not null default 0,
  total int not null default 0
);
alter table public.reward_streak enable row level security;
revoke all on public.reward_streak from anon, authenticated;

alter table public.reward_streak add column if not exists cycle_start date;

create or replace function public.reward_streak_xp(p_n int) returns int language sql immutable as $$
  select (array[40, 60, 80, 100, 120, 150, 250])[greatest(1, least(7, p_n))] $$;

create or replace function public.reward_streak_need() returns int language sql immutable as $$ select 25 $$;   -- XP to earn today before claiming

-- each cycle shuffles five rewards over days 1, 2, 4, 5, 6 (2 streak freezes, 2 league freezes, one 45-minute x2 booster); day 3 = silver chest, day 7 = gold chest
create or replace function public.reward_streak_plan(p_user uuid, p_cstart date) returns text[]
language sql immutable as $$
  with items(k, o) as (values ('freeze', 1), ('freeze', 2), ('lfreeze', 3), ('lfreeze', 4), ('xp2_90', 5)),
  ranked as (select k, row_number() over (order by md5(p_user::text || p_cstart::text || o::text)) r from items)
  select array[(select k from ranked where r = 1), (select k from ranked where r = 2), 'silver', (select k from ranked where r = 3), (select k from ranked where r = 4), (select k from ranked where r = 5), 'gold'] $$;

create or replace function public.social_reward_state() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; rs reward_streak%rowtype; today date; nxt int; xpd int; live boolean; claimed boolean; cs date; plan text[];
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me; if not found then return null; end if;
  today := local_today(pr.tz_min);
  select * into rs from reward_streak where user_id = me;
  claimed := found and rs.last_day = today;
  live := found and rs.last_day >= today - 1;
  nxt := case when claimed then rs.day_n when live then (rs.day_n % 7) + 1 else 1 end;
  cs := case when found and live and rs.cycle_start is not null and not (not claimed and rs.day_n = 7) then rs.cycle_start else today end;
  plan := reward_streak_plan(me, cs);
  select coalesce(sum(xp), 0) into xpd from xp_events where user_id = me and day = today and kind <> 'chest';
  return jsonb_build_object('next', nxt, 'claimed', claimed, 'streak', case when live then coalesce(rs.day_n, 0) else 0 end,
    'xp_today', xpd, 'need', reward_streak_need(), 'can', (not claimed and xpd >= reward_streak_need()),
    'best', coalesce(rs.best, 0), 'total', coalesce(rs.total, 0),
    'days', (select jsonb_agg(jsonb_build_object('n', g, 'xp', reward_streak_xp(g), 'chest', case when plan[g] in ('silver', 'gold') then plan[g] end, 'item', case when plan[g] not in ('silver', 'gold') then plan[g] end) order by g) from generate_series(1, 7) g));
end $$;

create or replace function public.social_reward_claim() returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare me uuid := auth.uid(); pr profiles%rowtype; rs reward_streak%rowtype; today date; nxt int; xpd int; gain int; have boolean; b double precision; r double precision; rar text; want int;
        pick text; prk text; chest text; cs date; plan text[]; itm text; res jsonb; ctier text; ik text; amt int;
begin
  if me is null then raise exception 'not_signed_in'; end if;
  select * into pr from profiles where user_id = me for update; if not found then raise exception 'no_profile'; end if;
  today := local_today(pr.tz_min);
  select * into rs from reward_streak where user_id = me for update; have := found;
  if have and rs.last_day = today then raise exception 'reward_claimed'; end if;
  select coalesce(sum(xp), 0) into xpd from xp_events where user_id = me and day = today and kind <> 'chest';
  if xpd < reward_streak_need() then raise exception 'reward_not_ready'; end if;
  nxt := case when have and rs.last_day = today - 1 then (rs.day_n % 7) + 1 else 1 end;
  cs := case when nxt = 1 or not have or rs.cycle_start is null then today else rs.cycle_start end;
  plan := reward_streak_plan(me, cs);
  gain := reward_streak_xp(nxt);
  insert into xp_events (user_id, attempt_id, ts, day, kind, xp) values (me, 'rstreak:' || today, now(), today, 'chest', gain);
  update profiles set xp = xp + gain where user_id = me;
  insert into reward_streak (user_id, day_n, last_day, best, total, cycle_start) values (me, nxt, today, nxt, 1, cs)
    on conflict (user_id) do update set day_n = nxt, last_day = today, cycle_start = cs, best = greatest(reward_streak.best, nxt), total = reward_streak.total + 1;
  res := jsonb_build_object('day', nxt, 'xp', gain, 'chest', null);
  chest := case when plan[nxt] in ('silver', 'gold') then plan[nxt] end;
  if chest is null then      -- an item day: streak freeze, league freeze or the 45-minute x2 booster
    itm := plan[nxt];
    update profiles set inv = jsonb_set(inv, array[itm], to_jsonb(least(coalesce((inv ->> itm)::int, 0) + 1, 99)), true) where user_id = me;
    res := res || jsonb_build_object('item', itm);
  end if;
  if chest is not null then
    b := least(pr.streak, 14) * 0.005; r := random();
    if chest = 'silver' then rar := case when r < 0.12 + b / 3 then 'legendary' when r < 0.42 + b / 2 then 'epic' else 'rare' end;
    else rar := case when r < 0.30 + b then 'legendary' else 'epic' end; end if;       -- gold: nothing below epic, about 3 in 10 legendary
    want := case rar when 'rare' then 1 when 'epic' then 2 else 3 end;
    select ci.item, ci.rarity into pick, prk from chest_items() ci
     where (ci.item not like 'cos:%' or split_part(substr(ci.item, 5), '_', 1) = coalesce(pr.cls, ''))
       and (chest = 'silver' or ci.rarity in ('epic', 'legendary')) and ci.rarity <> 'common'
       and not (case when ci.item like 'title:%' then exists (select 1 from user_titles where user_id = me and key = substr(ci.item, 7)) else ci.item = any (pr.owned) end)
     order by abs((case ci.rarity when 'rare' then 1 when 'epic' then 2 else 3 end) - want), random() limit 1;
    ctier := case chest when 'silver' then 'rs' else 'rg' end;
    if pick is null then       -- everything of that grade found already: bonus XP instead
      amt := case chest when 'silver' then 180 else 400 end;
      insert into xp_events (user_id, attempt_id, ts, day, kind, xp) values (me, 'rstreakchest:' || today, now(), today, 'chest', amt);
      update profiles set xp = xp + amt where user_id = me;
      insert into chest_log (user_id, day, rarity, kind, xp, tier) values (me, today, 'common', 'xp', amt, ctier);
      res := res || jsonb_build_object('chest', chest, 'reward', jsonb_build_object('kind', 'xp', 'xp', amt, 'rarity', 'common'));
    else
      if pick like 'title:%' then
        insert into user_titles (user_id, key) values (me, substr(pick, 7)) on conflict do nothing;
      else
        update profiles set owned = array_append(owned, pick) where user_id = me;
      end if;
      insert into chest_log (user_id, day, rarity, kind, key, tier) values (me, today, prk, split_part(pick, ':', 1), substr(pick, position(':' in pick) + 1), ctier);
      if prk in ('epic', 'legendary') and pr.share_activity <> 'off' then insert into activity (user_id, kind, data) values (me, 'chest', jsonb_build_object('rarity', prk)); end if;
      res := res || jsonb_build_object('chest', chest, 'reward', jsonb_build_object('kind', split_part(pick, ':', 1), 'key', substr(pick, position(':' in pick) + 1), 'rarity', prk, 'xp', 0));
    end if;
  end if;
  return res;
end $$;
grant execute on function public.social_reward_state(), public.social_reward_claim() to authenticated;
