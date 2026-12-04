-- AI-native ARR (Bobby Tech Daily > AI > AI-native ARR), 2026-12-04.
-- Source ledger: apps.srsinvest.com/ai/arr_estimates "All claims" table (Snowflake SRS_MCP.GEN_AI.ARR_CLAIMS via data.json tile arr_claims).

create table if not exists public.ai_arr_entities (
  entity            text primary key,          -- exactly as in the claims ledger
  company_key       text not null,             -- company the claim rolls up to (e.g. 'anthropic')
  company_name      text not null,
  scope             text not null,             -- company_total | product | segment | mix | market
  is_ai_native      boolean not null default false,
  category          text                        -- Frontier lab | China lab | App | Inference / infra | Neocloud | Big Tech segment | China Big Tech segment | Market sizing
);
comment on table public.ai_arr_entities is 'Maps each ENTITY in the ARR claims ledger to a company, its scope (company total vs product/segment) and whether it is AI-native.';

create table if not exists public.ai_arr_claims (
  claim_id          text primary key,
  entity            text not null,
  metric            text,                      -- arr | run_rate | recognized_revenue | market_size
  horizon           text,                      -- current | forecast
  period_months     int,
  value_low_usd_m   numeric,
  value_high_usd_m  numeric,
  annual_low_usd_m  numeric,
  annual_high_usd_m numeric,
  annual_mid_usd_m  numeric generated always as ((annual_low_usd_m + annual_high_usd_m) / 2) stored,
  as_of_date        date,
  as_of_label       text,
  published_at      date,
  gross_net         text,
  original_value    text,
  source_name       text,
  source_type       text,
  source_url        text,
  quote             text,
  note              text,
  confidence        text,
  recap_of          text,
  source_page       text not null default 'https://apps.srsinvest.com/ai/arr_estimates/',
  ledger_generated_at timestamptz,
  loaded_at         timestamptz not null default now()
);
create index if not exists ai_arr_claims_entity_idx on public.ai_arr_claims (entity, as_of_date);
comment on table public.ai_arr_claims is 'Every ARR / run-rate / revenue claim from the SRS ARR estimates ledger (apps.srsinvest.com/ai/arr_estimates, All claims). One row per claim, values in USD m, annualized. Refreshed by upsert on claim_id.';

create table if not exists public.ai_native_valuations (
  company_key        text primary key,
  company_name       text not null,
  valuation_usd_bn   numeric,
  valuation_date     date,
  round              text,
  lead_investors     text,
  total_raised_usd_bn numeric,
  source_name        text,
  source_url         text,
  confidence         text,
  note               text,
  updated_at         timestamptz not null default now()
);
comment on table public.ai_native_valuations is 'Last valuation (post-money, or market cap if listed) for each AI-native company in the ARR tab.';

alter table public.ai_arr_entities enable row level security;
alter table public.ai_arr_claims enable row level security;
alter table public.ai_native_valuations enable row level security;
