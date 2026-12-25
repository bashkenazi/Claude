# META tool quirks (from the 2026-11-30 test run)

Every META agent reads this before calling tools. Each line is a real failure and its fix. Add new lines with a date when a run hits a new one.

## Supabase (project hftouzahniiwigcchvje)
- meta_runs.trigger accepts only 'scheduled' or 'manual'; mode only 'live' or 'test'.
- research_evidence columns: id, research_id, field_key, evidence_text, field_impact, event_date, primary_source, secondary_source, created_at, source_type, confidence. There is no datapoint column; the text is evidence_text.
- model_forecasts holds only stale May-2026 quick valuations. Bobby's current house numbers live on the Thesis - Revised pages (Earnings and Valuation sections).
- research.competition_1..3 is empty for most portfolio names; use meta_links instead.
- meta_links: relations supplier_of, customer_of, competitor, same_chain, partner, jv_partner, acquirer_of, investor_in; pct_revenue (percent) and evidence_kind (filing, transcript, expert_call, broker, seed) columns.

## SRS skills manager
- Read META skills with owner private:bobby-ashkenazi. The plain slug bobby-ashkenazi returns 404.
- The installed plugin copy can lag the marketplace by a session; if a file named here is missing locally, read it with skills_manager view.

## Subagents
- Subagents do not have the Agent tool, so only a top-level session can fan out workers. When a META skill runs as a subagent (or the Agent tool is missing), run its workers one after another yourself, most material first, and say how many were covered.
- Parallel agents share the scratchpad: each agent writes only under its own subfolder <scratchpad>/meta/<run>/<agent>/.

## Notion
- Thesis - Revised pages are 60-80k characters: save the fetch to a file and parse it with Python rather than reading it inline.
- Thesis URLs in the Tech Daily thesis_index can predate the 2026-11-23 workspace move; use one if the fetch succeeds, otherwise search the SRS workspace by title.
- Charts cannot be embedded in Notion from these sessions: notion_upload_file only accepts server-side render files or base64 (about 100k characters per chart), and api.notion.com is blocked by the proxy. Save charts as PNGs, copy them to s3-browser/personal/me/meta/charts/ with the s3 tool, list the links on the Notion page, and leave rendering to Tech Daily.
- The Anthropic Output sweep can return 40+ pages a day: fetch at most 15 pages in full (Grok routines and portfolio-relevant titles first); count the rest through the research_evidence and research_ideas rows they loaded.

## FactSet
- GlobalPrices: three years of daily prices fails above about 3 tickers per call (result too large); multi-day requests cap at 50 IDs; shares_outstanding times out in bulk.
- GlobalPrices rejects index identifiers, DXY and USD/TWD or USD/KRW crosses: use ETF proxies (SPY, QQQ, IWM, SOXX, IGV, XLI, EWT, EWY, EWJ, VGK, IEF, SHY, UUP, FXY, USO, CPER, GLD, HYG, VIXY).
- EstimatesConsensus: 900+ IDs with monthly snapshots is too large; use batches of about 450 with quarterly snapshots. Use fixed fiscal-year revisions, not NTM (NTM drifts up as the window rolls).
- Price targets can mix pre- and post-split values (e.g. Mitsui Kinzoku): check splits before quoting upside.
- CompanyScreener: IN with a single value fails (HTTP 400 too few arguments); use EQ for one value. The RBICS Technology and Industrials economies miss names such as PLTR, Innolight, EMC (2383-TW), SHOP, IREN, SoftBank, Montage: always union Companies DB Tier 1-3 names.
- India: the primary FactSet listing is BSE and understates ADV; price the NSE line (e.g. TCS-NSE).
- Market cap in USD: Fundamentals FF_MKT_VAL (last quarter end) is reliable when GlobalPrices market_value times out.
- Earnings surprise history repeats each print monthly and calendar events include duplicates: de-duplicate by fiscal period.
- No supply-chain relationships tool and no short-interest data in these FactSet tools; say so rather than guessing. Japanese earnings dates are not available from Insider Score (US only); use FactSet CalendarEvents and say when no date is confirmed.
- Macroeconomics: ISM is not in the US calendar.

## Visible Alpha
- KPI names vary: Unimicron revenue is 'Sales' (kpi_id 13644238), not 'revenue'; search several names. EPS, operating income and gross margin are often missing; take them from FactSet EstimatesConsensus.
- Fiscal labels differ from FactSet (MDB: VA 2027 Q2 = FactSet 2026 Q2). Label fiscal versus calendar periods explicitly.

## AlphaSense and Canary
- alphasense_genai can time out at 60s on the client with no conversation id. Fallback for the street view: alphasense_doc_search (titles and dates), SRS_MCP.EARNINGS_FEED.V_COMPANY_EVENT_SUMMARY_LATEST (BROKER_PREVIEW, BROKER_REACTION, STREET_REVISIONS), and FactSet ratings and targets. Do not resubmit paid asks.
- Canary key_debates_list does not support Korean tickers.
- Canary flag_screen has no ticker, sector or market-cap filter (a broad call returned 37,583 companies): run accounting, insider and fraud checks per ticker on the top 15 short candidates only.

## Snowflake and S3 data
- SimilarWeb: filter country = 'WW' and metric = 'all_traffic_visits'.
- BWG ENTITY_TIMELINE date column is PUBLISHED_AT.
- Taiwan monthly revenue_ntd is in NT$ thousands.
- RepVue lags: latest month Sep-26 in files to 2026-10-06.
- Master comps CSV location: OneDrive Documents/Trading comps (Microsoft 365 sharepoint_folder_search name Trading comps, then read_resource); newest is Master Comps MM.DD.YY csv.csv. It can be stale (11-03 at the 11-30 test): state its date and use FactSet EstimatesConsensus when it is older than 7 days. If not found, fall back to the Companies DB In Master Comps checkbox.
- 13F data in Tech Daily is a published file (13f/data.json, read with Artifact read and path), not an ArtifactData doc.
- UBS crowding subsectors are a usable fallback for subsector groups when Master comps is stale.

## Call notes
- 212 BA Master rows were bulk-created on 2026-11-23 between 19:00 and 19:05 UTC in the workspace move: treat a note as new only if its Date is within 14 days of the window, ignoring that createdTime batch.
- Skip prep pages with no notes yet (e.g. conference prep stubs).
- Rebecca's notes are often untitled with no Primary Company: infer companies from the body.

## Judgement rules learned in the test
- Street test for longs: sell-side ratings are nearly all Buy, so ratings alone never make a long consensus. A long is variant when our numbers differ from consensus estimates on the key variable (e.g. a price hike not in estimates), even if brokers are Buy.
- Shorts: exclude China A-shares from pitches (not borrowable at SRS); list them separately. Short-crowded names: halve the score for squeeze risk only when there is no catalyst within 90 days or the fundamental factors score below 3.
- Memory and storage shorts conflict with the Hynix and Kioxia longs: pitch at most one, framed as a pair or with a stated reason it diverges.
