# META alt-data catalog (verified 2026-11-30)

Every alt-data source reachable through Bobby's connectors, what it measures, which portfolio names it covers, and the query that works. Rules: aggregate in SQL, never pull raw rows; every number you cite must match the tool output exactly; alt data is source tier 2 but confidence low in research_evidence terms (Datapoint Filter holds low-confidence rows, so alt data goes to meta_signals, not research_evidence).

## Coverage matrix (Y data, h history only, blank none)
| Source | TSM | Hynix | Kioxia | Unimicron | EMC | ORCL | ANT | COHR | MDB | FRMI | Ibiden | FROG | CRWD | AAPL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Taiwan monthly revenue (S3) | Y | | | Y | Y | | | | | | | | | |
| Korea memory exports (S3) | | Y | | | | | | | | | | | | |
| UBS crowding (S3, via meta-technicals) | Y (ADR) | Y | Y | Y | Y | Y | | Y | Y | Y | Y | Y | Y | Y |
| ETR TSIS (spend intentions) | | | | | | Y | h | | Y | | | Y | Y | h |
| Earnings feed (Snowflake) | | | | | | Y | | | Y | | | Y | Y | Y |
| Revelio workforce | Y | Y | | Y | | Y | Y | Y | Y | | Y | Y | Y | Y |
| Alphamatician job postings | Y (ADR) | | | | | Y | | Y | Y | Y | | | Y | Y |
| RepVue sales orgs | | | | | | Y | | | Y | | | | Y | Y |
| SimilarWeb (domain) | | | | | | Y | Y | | Y | | | Y | Y | |
| Visible Alpha KPIs | Y | Y | Y | Y | Y | Y | Y | Y | Y | Y | Y | Y | Y | Y |
| YipitData | | | | | | Y (OCI) | Y | | marketplace | | | marketplace | marketplace | Y |
| Ramp | | | | | | | Y | | Y | | | | | |
| Canary card transactions | | | | | | | Y | | | | | | Y | Y |
| Canary KPI snapshot / quality grade | Y | | Y | | | Y | | | Y | Y | | | | |
| Insider Score (lockups, pledges, ATM, buybacks) | | | | | | Y | Y | Y | Y | Y | | Y | Y | Y |
| BWG / Cleveland / Third Bridge (via srs_documents) | Y | Y | Y | Y | Y | Y | Y | Y | Y | thin | Y | Y | Y | Y |
Not available: M_Science (not connected; Customize, Connectors), Placer (needs re-authorization in claude.ai connector settings). Say so in Inputs whenever a run would have used them; do not fabricate.

## Positioning: UBS crowding
UBS Quant Answers crowding scores, internal use only. S3 key ai/crowding/data.json (page apps.srsinvest.com/ai/crowding/), refreshed weekdays about 7 AM ET by the ubs_crowding_daily workflow; source table SRS_MCP.SANDBOX.UBS_CROWDING_SCORES is not readable with Bobby's role, so use S3. 388-name universe. Field guide and usage: the meta-technicals skill.

## Asia monthly data
- Taiwan monthly revenue (MOPS, 868 tickers, node roll-ups): S3 key ai/taiwan_monthly/data.json via the SRS MCP s3 tool (action download, keys [...], run the returned curl script). series['2330'|'3037'|'2383'] -> {months, revenue_ntd, yoy_pct, yoy_3mma_pct}. Refreshes daily days 1-25; companies report by the 10th. Read the sibling .srsdoc for lineage. Also use the node roll-ups (substrates, CCL, ODM, test) as read-through for portfolio names.
- Korea Customs memory exports (DRAM, flash, memory ICs; Hynix vs Samsung fab-region share; 10-day and 20-day tentative prints): S3 ai/korean_memory/spec.json and ai/korean_memory/insights.json. Korea publishes the 1st-10th on about the 11th, 1st-20th on about the 21st, full month on the 1st.
- Country trade (FactSet Macroeconomics, data_type as_reported_economics): Korea exports KR.FTEXP, Korea export index KR.EXPN, Taiwan exports TW.FTEXP, Taiwan export orders TWFT0987155.
- Japan: no monthly company data; use Visible Alpha KPIs, Canary kpi_snapshot (JP/285A works) and Third Bridge calls.
- Snowflake SRS_MCP.SANDBOX (TW_MONTHLY_REVENUE, KOREA_CUSTOMS_*) is not authorized for Bobby's role: use the S3 copies.

## Other SRS AI hub pages on S3 (read the .srsdoc beside each)
ai/ folders: ramp_ai, ai_web_signals, silicon_data, gpu_spot_rental, ai_server_trade, dc_buildout, openrouter, arr_estimates, vercel_gateway, stripe_ai_index, databricks_ai_index, lab_sdk_downloads, github_coauthor_commits, epoch, crowding, aggregate_ai_datapoints. Relevant for ANTH (openrouter, arr_estimates, lab_sdk_downloads, vercel_gateway, stripe_ai_index), ORCL and FRMI (dc_buildout, gpu_spot_rental), TSM, Hynix, Kioxia, Ibiden, Unimicron, EMC, COHR (ai_server_trade, silicon_data). Discover current keys with s3 list before reading.

## Snowflake (SRS MCP snowflake tool)
- ETR current: select ticker,cut,survey_month,net_score,pervasion,unique_respondents,ns_delta_yoy from SRS_MCP.ETR.TSIS_COMPANY_MCP_CURRENT where ticker in (...) order by ticker, survey_month desc (fractions; cuts All Respondents, Global 2000, Fortune 500; 71 software tickers, quarterly). History: SRS_MCP.ETR.NET_SCORE_FINAL (tickers like 'ORCL US'; Anthropic as vendor='Anthropic', ticker 'PRIVATE'; use file_date).
- Earnings feed: SRS_MCP.EARNINGS_FEED.V_COMPANY_EVENT_SUMMARY_LATEST (summary_type BROKER_PREVIEW, BROKER_REACTION, STREET_REVISIONS, WHY_IT_MOVED, TRANSCRIPT_SUMMARY, EVENT_SUMMARY, INVESTOR_DAY_SUMMARY; positioning_score, key_debates, setup_positioning) and STOCK_REACTIONS (move_pct, open_move_pct, move_2d_pct). 146 tracked names.
- Revelio: SRS_VENDORS.HUMAN_CAPITAL.REVELIO_ROLE_BREAKDOWN_LATEST_V. Company names: 'Taiwan Semiconductor Manufacturing Co., Ltd.', 'SK hynix, Inc.', 'Unimicron Technology Corp.', 'Oracle Corp.', 'Anthropic PBC', 'Coherent Corp.' (not 'Coherent, Inc.'), 'MongoDB, Inc.', 'IBIDEN Co., Ltd.', 'JFrog Ltd.', 'CrowdStrike Holdings, Inc.', 'Apple, Inc.'. Pattern: select month, round(sum(count)) hc, round(sum(inflow)) hires, round(sum(outflow)) departures from ... where company='X' and month>='2025-01' group by 1 order by 1. Weight salary by count. Estimates: round and say so. Resolve new names first and ask if ambiguous.
- Alphamatician job postings and Glassdoor, RepVue (10 views incl. REPVUE_SALES_ORG_TRENDS_CURRENT_V: quota attainment, inbound leadflow, product-market fit, sales headcount; filter company_ticker; month is MM/DD/YY text so parse before max), all in SRS_VENDORS.HUMAN_CAPITAL. Run show views in schema SRS_VENDORS.HUMAN_CAPITAL for exact names.
- SimilarWeb in SRS_VENDORS.TRAFFIC: filter on domain (claude.ai, oracle.com, cloud.oracle.com, mongodb.com, cloud.mongodb.com, crowdstrike.com, falcon.crowdstrike.com, jfrog.com; comparables chatgpt.com, platform.openai.com).
- Visible Alpha in SRS_VENDORS.FUNDAMENTALS: KPIs, metadata, daily market data (price and volume; a fallback for ADV). Japan tickers use JP not JT.
- Expert and channel research timelines: SRS_MCP.BWG.ENTITY_TIMELINE (entity_ticker forms '2330', 'A000660', '285A', 'ANT'), SRS_MCP.CLEVELAND.RESEARCH_ENTITY_TIMELINE (Hynix has no ticker; match name), SRS_MCP.THIRD_BRIDGE.TARGET_COMPANIES (Anthropic by target_name). Use these to detect new documents; read full text through srs_documents per srs-bootstrap.

## Connectors
- YipitData: call get_started(topic) first. Products: Anthropic (ANT), Apple (AAPL), Cloud (AMZN, MSFT, GOOG, ORCL), Cloud Infrastructure Tracker, AI Demand Tracker, B2B and Consumer Generative AI. Key-metric series only for cloud (AWS, Azure, GCP); ANT, AAPL, OCI are reports (search_reports, fetch_report). MDB, CRWD, FROG appear in Cloud Marketplace reports (spend share, adoption). Give portal links exactly as returned.
- Ramp: ramp_rate_resolve_vendor (mongodb, anthropic resolve; Oracle, CrowdStrike, JFrog, Apple do not), ramp_rate_get_vendor_profile(vendor_slug), ai_index_get_adoption(months) for AI adoption share by vendor.
- Canary: transactions_fetch(company 'AAPL:NASDAQ' / 'CRWD:NASDAQ' / 'ANT:NASDAQ', dataset 'watchlist_summary' | 'quarterly_revenue_predictions' | 'earnings_preview' | 'customer_health' | 'wallet_share'); ANT's year-on-year base is distorted, flag it. kpi_snapshot(country, ticker, document_type 'call_transcript') works for US, TW/2330, JP/285A, not KR. business_quality_score(ticker, country) A-F. flag_screen(category or flag_types, since, countries, severities, per_page) for shorts; post-filter sector. key_debates_list and key_debates_detail for meta-street.
- Insider Score: stock_lockups(tickerlist) (ANT releases about 303M, 303M, 353M, 353M shares on 2026-12-15, 2027-01-05, 2027-01-19, 2027-02-02), pledged_shares(pledge_status open) (ORCL Ellison 413M, 13.2% of shares outstanding), atm_announce(days, tickerlist), atm_sales(industry exact label e.g. Technology), buyback_quarterly(quarters ["Q4'26"]), tenb5_plans, get_insider_transactions. All accept days or begin_date/end_date, industry, mcap_low/mcap_high.
- FactSet: GlobalPrices (prices, returns, volume), EstimatesConsensus, CompanyScreener (universe, see meta-universe), Ownership, Metrics, Macroeconomics.
- Visible Alpha: the va-financials skill (actuals, consensus, beat/miss).
