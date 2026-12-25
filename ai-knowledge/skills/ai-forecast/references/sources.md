# Sources and triage

## What moves a number (in order of weight)
1. Company guidance, filings, earnings calls (capex guides, GW targets, unit or capacity disclosures).
2. Signed contracts, leases, PPAs, permits, zoning votes, utility and grid filings, regulator orders (ERCOT, PUCT, TCEQ, state PSCs, FERC), court orders: these move site lines in `sites.json` and the state split.
3. Reported data: Taiwan monthly sales (TSMC, Quanta, Wiwynn, Wistron, Hon Hai, Alchip, GUC, Unimicron, Nan Ya PCB, ASPEED, Delta, AVC), Korea memory exports, transacted GPU prices (Ornn), indices (Silicon Data, Compute Desk).
4. Supply-chain checks with numbers (CoWoS wafers by customer, rack counts, units by program) from two or more firms that agree.
5. Single broker estimates and model updates (SemiAnalysis Datacenter, Energy and Accelerator models count more than a single note; Epoch AI for site IT power).

## Site lines (sites.json)
- **Move a site** on: a regulator or grid decision (ERCOT base-load/studied-load status, PUCT order, PSC approval or suspension, TCEQ or state air permit), a utility service agreement, a county or zoning vote, a signed lease or tenant named in a filing, project financing closed or failed, a construction halt, structural or contractor problem, or a company delivery date (e.g. Oracle: Abilene fully delivered; Shackelford from Jan 2027).
- **Timing from one firm** (a SemiAnalysis or UBS site check that conflicts with company guidance): use it when it names the gating item (permit, stabilizer, pipeline in-service date) and say which source you followed; otherwise log it under "waiting".
- **Untenanted shells** stay under Rest until a tenant is named in a filing or by two sources.

## What waits
- One expert call, one press report or one broker's estimate that conflicts with what we hold: log it under "waiting", act when a second source agrees or the company confirms.
- Headline targets with no capacity basis (e.g. "20GW possible", Musk's +10 GW in 2027): use the funded/permitted part.

## What is ignored
- Restatements of numbers we already hold, opinion without a number, consumer-device datapoints unless they move DRAM/NAND end markets.

## Line → datapoints
| Line | Topic query (Supabase `evidence_text ~*`) |
|---|---|
| Capex | `capex|capital expenditure` and a year and a $ figure, operators named; also `memory cost|per GW|\$/GW` for $ per GW |
| Funding gap | `bond|notes|term loan|delayed.draw|ABS|asset.backed|private credit|prepayment|vendor financ|free cash flow|operating cash` with an operator or developer |
| Accelerator $ and units | `CoWoS|units|racks|NVL72|TPU|Trainium|MI4[05]0|Rubin|Blackwell` |
| LPS by operator/state | `[0-9.]+ ?(GW|MW)` with operator or `data cent|campus|interconnect|permit|zoning|moratorium` |
| Site schedule | every `sites.json` site name and developer (e.g. `Frontier|Shackelford|Beacon Point|Helios|Starbase|Colossus|Cochise|Lighthouse|Saline|Jupiter|Hyperion|Monarch|Matador|Corsicana|Homer City|PORTS`), plus `ERCOT|Batch Zero|base load|studied load|PUCT|TCEQ|air permit|energiz|service agreement|PSC` |
| Rental | `rental|per hour|/hr|\$/GPU|spot index|reserved` (also `ai.gpu_market`) |
| HBM/DRAM/NAND | `HBM|DRAM|NAND|eSSD|SSD|exabyte` with `bit|EB|wafers|demand|supply` |
| Taiwan monthly | `(Month) (revenue|sales)` for `% TT` tickers and TSM |

Always: `research_evidence.id > watermark_sb`, joined to `research` for ticker, newest first, saved to a file. Cited-id texts for dps.json can be read in one call through the Supabase REST endpoint with the project's publishable key (read-only), rather than paging them through the conversation.

## Comparison sources (shown, never blended in)
- Street: FactSet capex consensus and Visible Alpha chip consensus as carried in `ai.one_page` (refresh date shown); FactSet CFO consensus for the funding gap.
- Rebecca's AI Industry Model (`ai.one_page`, `ai.srs_model`): comparison row only.
- SemiAnalysis, Morgan Stanley, Goldman, Jefferies US GW: `street_lps`.
