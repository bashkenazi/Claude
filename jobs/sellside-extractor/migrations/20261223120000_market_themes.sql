-- Themes: cross-company claims that independent datapoints strengthen or weaken over time
-- (datapoint-filter v1.4, "Themes"). Project hftouzahniiwigcchvje, schema public.
-- Adds two tables and one view; touches no existing table. research_evidence keeps its nine-field contract:
-- themes link to evidence rows, they never add columns to them.

create table public.market_themes (
  id              bigserial primary key,
  theme_key       text not null unique,        -- snake_case, stable, e.g. 'cpo_pull_forward'
  title           text not null,               -- short label for pages
  claim           text not null,               -- falsifiable statement
  mechanism       text,                        -- how it moves the numbers
  dimensions      text[] not null default '{}',-- field_key values it moves: growth_driver, margin_driver, ...
  tickers         text[] not null default '{}',-- names whose numbers it moves (2+)
  measures        text,                        -- series or recurring datapoints that confirm or challenge it
  kill_condition  text,                        -- what would make us drop it
  status          text not null default 'new'
                  check (status in ('new', 'emerging', 'established', 'retired')),
                  -- new: one firm so far; emerging: a second firm or independent evidence;
                  -- established: Bobby confirms it, or 3+ firms over 90 days; retired: kill condition hit or Bobby drops it.
                  -- "Gaining traction" is a weekly flag computed in theme_stats, not a status.
  origin          text not null default 'system'
                  check (origin in ('bobby', 'system')),  -- system-discovered is the default; Bobby's list is optional seeding
  thesis_key      text,                        -- optional link to an existing thesis tenet
  tenet_key       text,
  first_seen      date not null,
  emerging_at     timestamptz,                 -- new -> emerging
  established_at  timestamptz,
  retired_at      timestamptz,
  notes           text,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);

-- One row per (theme, report): who raised or addressed the theme, with what stance, backed by which rows.
create table public.theme_mentions (
  id              bigserial primary key,
  theme_id        bigint not null references public.market_themes (id),
  firm            text not null,               -- broker or publisher, normalized ('Morgan Stanley')
  report_title    text,
  report_date     date not null,
  drive_item_id   text,                        -- source PDF when from the sell-side folder
  source_skill    text not null,               -- 'sellside-folder-digest', ...
  run_id          bigint,                      -- sellside_runs.id when from that job
  stance          text not null check (stance in ('supports', 'challenges', 'mixed')),
  claim_as_stated text not null,               -- the firm's own framing, attributed
  quotes          jsonb not null default '[]', -- exact excerpts
  evidence_ids    bigint[] not null default '{}', -- research_evidence rows that back it (may be empty)
  independent     boolean not null default false, -- true when evidence_ids hold evidence not already counted for this theme
  created_at      timestamptz not null default now(),
  unique (theme_id, firm, report_date, report_title)
);

create index theme_mentions_theme_idx on public.theme_mentions (theme_id, report_date desc);

-- Rolling stats for pages and flags. Broker breadth = distinct firms (shared opinion, not confirmation);
-- independent = mentions carrying evidence not already counted for the theme.
-- Week-over-week: each measure as of today vs as of 7 days ago, over the same trailing 90-day window.
create view public.theme_stats as
with w as (
  select t.id, t.theme_key, t.title, t.status, t.first_seen,
         m.firm, m.stance, m.independent, m.report_date
  from public.market_themes t
  left join public.theme_mentions m on m.theme_id = t.id
)
select id, theme_key, title, status, first_seen,
  count(distinct firm) filter (where report_date >= current_date - 90)                                        as breadth_90d,
  count(distinct firm) filter (where report_date >= current_date - 97 and report_date < current_date - 7)     as breadth_90d_prior_wk,
  count(distinct firm)                                                                                         as breadth_all,
  count(*) filter (where stance = 'supports'   and report_date >= current_date - 90)                           as supports_90d,
  count(*) filter (where stance = 'supports'   and report_date >= current_date - 97 and report_date < current_date - 7) as supports_90d_prior_wk,
  count(*) filter (where stance = 'challenges' and report_date >= current_date - 90)                           as challenges_90d,
  count(*) filter (where stance = 'challenges' and report_date >= current_date - 97 and report_date < current_date - 7) as challenges_90d_prior_wk,
  count(*) filter (where stance = 'mixed'      and report_date >= current_date - 90)                           as mixed_90d,
  count(*) filter (where independent and report_date >= current_date - 90)                                    as independent_90d,
  count(*) filter (where independent and report_date >= current_date - 97 and report_date < current_date - 7) as independent_90d_prior_wk,
  count(*) filter (where report_date >= current_date - 7)                                                      as mentions_7d,
  max(report_date)                                                                                             as last_mention
from w
group by id, theme_key, title, status, first_seen;

-- Only the connector's privileged role uses these tables; no API access (same as the sell-side ledger).
alter table public.market_themes enable row level security;
alter table public.theme_mentions enable row level security;
alter view public.theme_stats set (security_invoker = true);
