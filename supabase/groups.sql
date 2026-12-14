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
      'owner', p.user_id = g.owner, 'me', p.user_id = me, 'friend', p.user_id = me or are_friends(me, p.user_id)) order by p.user_id = g.owner desc, c.joined_at)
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
      'from', (select jsonb_build_object('username', p.username, 'display_name', p.display_name, 'avatar', p.avatar) from profiles p where p.user_id = z.sender),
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
