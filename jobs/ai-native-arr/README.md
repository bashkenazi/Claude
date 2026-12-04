# AI-native ARR

Latest ARR estimate, growth and last valuation for every AI-native company, built from the SRS ARR claims ledger
("All claims" on https://apps.srsinvest.com/ai/arr_estimates/, `s3://srsinvest-apps/ai/arr_estimates/data.json`).

**Where it lands**
- Supabase (project `hftouzahniiwigcchvje`):
  - `ai_arr_claims`: every claim in the ledger, one row each.
  - `ai_arr_entities`: maps each ledger entity to its company, scope (company_total, product, segment, mix, market), AI-native flag and category.
  - `ai_native_valuations`: last valuation per company, with source and date.
  - `ai_native_arr_latest` (view): one current ARR estimate per company, joined to its valuation, with EV / ARR.
- Bobby Tech Daily › AI › **AI-native ARR** (`#ai/arr`): reads page database doc `ai/arr_native`; UI in `page/arr-native.js` (published as `ai/arr-native.js`).

**Refresh (manual)**
1. Download the ledger to `data/ledger.json` (`s3` download of `ai/arr_estimates/data.json`). Update `data/valuations.json` when a company raises or lists, and `entities.py` when the ledger adds an entity.
2. Build the outputs: `python3 -I build.py data/ledger.json data/valuations.json --asof YYYY-MM-DD`. This writes `out/sql/*.sql` and `out/pagedb/arr_native.json`.
3. Load the data: run `out/sql/01_entities.sql`, `02_claims_*.sql` and `03_valuations.sql` against Supabase. They are idempotent upserts.
4. Update the page: write `out/pagedb/arr_native.json` to the Tech Daily page database (collection `ai`, doc `arr_native`).

**Method (short)**
- **Estimate.** Taken from current arr or run_rate claims; the SRS ARR model is preferred when it has one, then the latest date, then the highest confidence. Where a company has none, annualized revenue is used and labelled as such.
- **YoY.** Compared with the claim nearest 12 months earlier, within ±75 days.
- **3M.** Compared with the claim 3 months back, within ±30 days.
- **Vs prior.** Compared with the latest claim at least 45 days earlier, also shown annualized.
- **Forward.** The nearest forecast at least 45 days ahead.
- **Excluded from the AI-native view.** Big Tech AI segments (shown behind the "Show" filter), market-sizing rows and the OpenAI revenue mix.
