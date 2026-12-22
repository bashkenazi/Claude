-- Idea board: the universe snapshot each run works on (names, research ids, peer group, theme labels, flags).
-- Lets evidence_triggers.sql and combine.sql run inside the database. jobs/idea-board.

create table if not exists public.idea_universe (
  as_of         date not null,
  fs_id         text not null,
  ticker        text not null,
  company       text,
  research_ids  bigint[],
  peer_group    text,
  tier          text,
  src           text,              -- tier12 | evidence | theme
  themes        text[],            -- registry theme keys (labels, any status)
  flags         jsonb,             -- [{flag, side: long|short|both, why}] from market data and exclude_long.json
  created_at    timestamptz default now(),
  primary key (as_of, fs_id)
);
comment on table public.idea_universe is 'Idea board: universe snapshot per run (research ids, peer group, theme labels, flags). jobs/idea-board.';

alter table public.idea_universe enable row level security;
drop policy if exists allow_all_api_access on public.idea_universe;
create policy allow_all_api_access on public.idea_universe for all to anon, authenticated using (true) with check (true);
