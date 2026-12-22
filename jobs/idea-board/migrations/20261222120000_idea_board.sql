-- Idea board (Bobby, 2026-12-22): change labels on evidence_scores, a scoring staging table,
-- one row per fired trigger (idea_triggers) and the combined board (idea_board).
-- Additive only: new nullable columns and new tables. RLS follows the allow-all pattern of the other public tables.

alter table public.evidence_scores add column if not exists change_type text;
alter table public.evidence_scores add column if not exists inflection text;
comment on column public.evidence_scores.change_type is 'Idea board: what is new in this datapoint (pricing, customer_win, customer_loss, share_gain, share_loss, new_product_market, business_model, supply_demand, financing, management_strategy); null = continuation. jobs/idea-board/SCORING.md';
comment on column public.evidence_scores.inflection is 'Idea board: accelerating | decelerating | reversal | none, vs the prior period stated in the datapoint';

create table if not exists public.evidence_scores_staging (
  evidence_id          bigint primary key,
  score                numeric,
  magnitude            numeric,
  pillar               text,
  tier                 smallint,
  publicity            text,
  datapoint_class      text,
  derivation           text,
  change_type          text,
  inflection           text,
  theme_key            text,
  customer             text,
  expected_event_date  date,
  rationale            text,
  batch                text,
  created_at           timestamptz default now()
);
comment on table public.evidence_scores_staging is 'Idea board scorer output before validation and load into evidence_scores (jobs/idea-board/load_scores.sql).';

create table if not exists public.idea_triggers (
  id           bigserial primary key,
  as_of        date not null,
  ticker       text not null,
  fs_id        text,
  research_id  bigint,
  trigger      text not null,       -- evidence_change, earnings_change, revisions, numbers_gap, business_model, technical, insider_buy, insider_sell, cheap, expensive, theme
  direction    text not null,       -- long | short
  strength     smallint not null,   -- 1 notable, 2 strong, 3 extreme
  value        numeric,
  detail       jsonb,
  source       text,
  created_at   timestamptz default now(),
  unique (as_of, ticker, trigger, direction)
);
comment on table public.idea_triggers is 'Idea board: one row per trigger that fired for a name on a date. Each trigger is computed on its own (Bobby: criteria are ORs). jobs/idea-board.';

create table if not exists public.idea_board (
  as_of       date not null,
  ticker      text not null,
  direction   text not null,
  fs_id       text,
  research_id bigint,
  company     text,
  tier        text,                 -- A | B | C
  score       numeric,              -- strongest trigger + 0.5 per other agreeing trigger
  triggers    jsonb,                -- agreeing triggers [{trigger, strength, why}]
  against     jsonb,                -- triggers pointing the other way
  flags       jsonb,                -- Bobby's triage warnings
  themes      text[],
  in_book     boolean,
  created_at  timestamptz default now(),
  primary key (as_of, ticker, direction)
);
comment on table public.idea_board is 'Idea board: combined ranking per name and direction per date, read by the Tech Daily Ideas view. jobs/idea-board.';

alter table public.evidence_scores_staging enable row level security;
alter table public.idea_triggers enable row level security;
alter table public.idea_board enable row level security;
create policy allow_all_api_access on public.evidence_scores_staging for all to anon, authenticated using (true) with check (true);
create policy allow_all_api_access on public.idea_triggers for all to anon, authenticated using (true) with check (true);
create policy allow_all_api_access on public.idea_board for all to anon, authenticated using (true) with check (true);
