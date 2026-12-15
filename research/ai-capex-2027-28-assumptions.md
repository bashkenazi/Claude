# 2027-28 AI capex: our assumptions, line by line

As of 2026-12-15. Sources: SRS AI Industry Model (Rebecca, Dec 14; the same numbers as Supabase `ai_model_estimates` load of Dec 7), AI Financings v1 (Nov 20, Tech Daily database), Supabase `ai_funding_plans`, `ai_financings`, `dc_capacity_projects` / `dc_capacity_events` and `research_evidence` (through Dec 15), FactSet consensus (Dec 15) and targeted web checks on the largest campuses.

## Bottom line

1. **Our 2028 is the most aggressive number in the building.** We have $1,457bn of AI capex in 2027 (+73% y/y) and $2,466bn in 2028 (+69%) on 35 and 59 GW of incremental AI IT. Outside views of 2028 have been cut and now sit at or below 2027: SemiAnalysis ~40 GW (vs 49 GW in 2027), BofA bottom-up 37.5 GW, Morgan Stanley US adds flat to down, Mizuho $1.8T capex. Only GS (57 GW) and BNP (45 GW base) are near us. Our own politics tenet is marked "weakening" while the model still has 2028 adds up 67%. Those two can't both be right.
2. **Two SRS models disagree.** Big-5 AI capex is $961bn / $1,374bn (2027 / 2028) in the AI Industry Model and $1,194bn / $1,554bn in AI Financings. Industry AI capex in 2028 is $2,466bn vs $2,171bn, a $295bn gap. We need one house number.
3. **Hyperscalers: we are above consensus everywhere in 2028**, by 20-55% at MSFT, AMZN, GOOGL and META and 35-53% at ORCL. 2027 is close to consensus (−4% to +11%). The 2028 premium is where the risk sits.
4. **Neoclouds: we should not underwrite our CoreWeave number.** We have $77bn (2027) and $152bn (2028) against consensus $46bn / $51bn, and management said 2027 capex is roughly in line with 2026 (~$38bn) on committed backlog. The unsecured market is shut to it (16-17.5% yields). Nebius is at consensus because we have no model of our own. Use ~$40bn for 2027 and haircut 2028, since it is not signing 2028 contracts.
5. **The funding gap is a 2027 problem for consensus and a 2028 problem for us.** On consensus, the big 5 need $123bn of outside money in 2027 and are self-funding in 2028 (−$41bn). On our capex, they need $239bn and $407bn. Neoclouds need $49bn / $33bn on consensus and $81bn / $134bn on ours. xAI/SpaceX needs $150bn / $75bn on consensus. All gaps are before dividends and buybacks.
6. **Where it gets financed:** the hyperscalers in investment grade (IG), plus more and more off-balance-sheet project bonds and leases. Oracle via vendors and customers, and its developers' construction loans. The neoclouds only through IG-rated, GPU-backed delayed-draw term loans (DDTLs) tied to an IG customer contract, plus prepayments and equity. High yield is effectively shut to the AI build, and private credit and project finance have to roughly double in 2027.
7. **Data centers ≥500 MW:** 71 tracked sites with ~113 GW of headline capacity. Our calls: **17 sites / 23 GW Believe** (but 5 GW of that is Hyperion, mostly 2029+), **23 sites / 55 GW Partial** (the gigawatt behind-the-meter campuses where we only credit phase 1), **29 sites / 31 GW not in 2027-28**, and **2 shut** (Trenton OH, PW Digital Gateway VA). Since Nov 25: Trenton formally cancelled, Nscale Monarch WV paused, KY PSC suspended TeraWulf's Muskie power deal for 5 months, the PORTS-Pike gas plant slipped to 2029, Jupiter's air-permit hearing was vacated, Fermi lost TensorWave, and Homer City is now an AWS campus.

---

## 1. Industry assumptions (SRS AI Industry Model)

| Line | 2025 | 2026E | 2027E | 2028E | Our view / what to challenge |
|---|---|---|---|---|---|
| Incremental AI IT GW deployed | 9.2 | 20.7 | 35.2 | 58.8 | **Key assumption.** 2027 matches the Street (BofA 35, GS 35, SA 40-50 ex-China; Apollo/Blue Owl: "even ~30 GW hard"). 2028 is +67% y/y vs SA ~40, BofA 37.5, MS flat. Suggest 2028 at 40-45 GW base. |
| Cumulative installed AI IT GW | 18.5 | 39.2 | 74.4 | 133.2 | Follows from the line above. |
| All-in AI capex per GW ($bn) | 42.0 | 40.8 | 41.4 | 41.9 | Probably low. TD Cowen has AWS at $42bn per net GW, +35% y/y; OEMs asking up to 45% more on signed orders; NVDA passing costs through; AI Financings uses $43.9-44.3bn. Upward bias, which partly offsets fewer GW. |
| of which IT ($bn/GW) | 27.3 | 26.0 | 26.5 | 26.8 | Memory and server price increases are not in this yet. |
| of which shell/power/cooling ($bn/GW) | 14.7 | 14.8 | 15.0 | 15.1 | Behind-the-meter gas and fuel cells push this up at the large campuses. |
| **AI capex ($bn)** | 387 | 844 | **1,457** | **2,466** | AI Financings: $1,536bn / $2,171bn. Mizuho: $1.4T / $1.8T. |
| XPU | 186 | 394 | 677 | 1,143 | |
| Networking | 32 | 73 | 132 | 230 | |
| Memory (HBM) | 36 | 61 | 73 | 103 | |
| Datacenter (shell/power/cooling) | 135 | 306 | 526 | 888 | |
| Lab ARR needed for a 15% ROIC (Oct deck) | | ~$195bn exit | ~$452bn | ~$737bn | Labs are at ~$130bn today (Anthropic >$80bn, OpenAI ~$50bn) and exit 2026 at ~$165-175bn. The ROI tenet is "weakening". This is the demand-side test of the 2028 number. |

## 2. Company capex: SRS vs consensus ($bn, calendar year, total capex)

Consensus = Visible Alpha (as of Nov 24, includes finance leases), with FactSet (Dec 15, cash capex) in brackets. MSFT is calendarized from a June fiscal year and ORCL from a May fiscal year.

| Company | 2027 SRS | 2027 cons. | SRS vs cons. | 2028 SRS | 2028 cons. | SRS vs cons. | SRS AI capex 27 / 28 | Comment |
|---|---|---|---|---|---|---|---|---|
| Microsoft | 255.9 | 245.8 [206.9 cash] | +4% | 324.5 | 271.2 [240.2] | +20% | 228 / 283 | Slowing new third-party signings (Cleveland, Dec 9). $197bn of leases not yet commenced. 2028 premium is the exposure. |
| Amazon | 334.2 | 303.5 [302.5] | +10% | 445.3 | 342.4 [337.8] | +30% | 215 / 315 | Strongest support: Jassy says "meaningfully more" in both 2027 and 2028, 2027-28 capacity largely sold out, $580bn backlog. Believe the direction; 2028 is at JPM's $476bn level. |
| Alphabet | 314.6 | 326.3 [320.1] | −4% | 472.9 | 372.2 [364.6] | +27% | 228 / 378 | Below consensus in 2027 and well above in 2028. TPU external demand (Anthropic, Blackstone JV) is the bull case. |
| Meta | 250.9 | 226.7 [216.3] | +11% | 337.2 | 218.1 [232.7] | **+55%** | 211 / 294 | Largest gap vs the Street. Consensus has 2028 flat. S&P outlook negative, CDS doubled, up to 1.3 GW of Texas leases at risk (SA). **Most exposed number.** |
| Oracle | 98.0 | 96.7 [91.7] | +1% | 124.6 | 92.1 [81.2] | **+35-53%** | 78 / 105 | Management: FY27 $90-95bn gross, ~$70bn net cash, capex steps down after FY28, FCF positive 2H FY28. We are well above management's path in 2028; cut to ~$95bn. |
| xAI / SpaceX | 291.1 | 296.8 [262.8] | −2% | 320.1 | 329.7 [268.8] | −3% | 214 / **55** | **Model error:** 2028 AI capex of $55bn inside $320bn of total capex (10 GW in 2027, then 1.3 GW in 2028). Fix the GW path. |
| CoreWeave | 77.0 | 54.2 [46.0] | +42-67% | 151.6 | 58.0 [51.4] | **+160-195%** | same | Don't underwrite (section 3). |
| Nebius | 41.9 | 41.1 [40.5] | 0% | 42.0 | 41.0 [42.0] | 0% | n/a | Consensus seed, no SRS model. |
| **Big 5 (MSFT, AMZN, GOOGL, META, ORCL)** | **1,254** | 1,199 [1,138] | +5% | **1,705** | 1,296 [1,257] | **+32%** | 961 / 1,374 | |

Watch the history: Visible Alpha consensus a year out has been 25-60% too low on every hyperscaler (CY25: MSFT −27%, META −27%, GOOGL −35%, AMZN −35%, ORCL −61%). That supports being above consensus, but not by 30-55% in a year when financing is visibly tightening.

## 3. Neoclouds: do we underwrite their capex?

| | Guide / management | Consensus 27 / 28 | SRS 27 / 28 | Funding status | Our call |
|---|---|---|---|---|---|
| **CoreWeave** | 2026 $37-39bn. 2027 "in line with 2026" if it builds only for committed backlog. Parent funding for backlog met through 2027: $3bn Jane Street equity, ~$650m ATM, ~$9bn of expected prepayments. Under $20bn of non-parent funding left. | 46 / 51 | 77 / 152 | Unsecured 2030-32s at 75-80c (16-17.5% YTW). Only IG-rated DDTLs work: Meta-backed $4.3bn TLB at S+325 (A- from Fitch), >75% of 2027 capex tied to IG/enterprise customers, ~90% loan-to-cost. SA: ~$35bn of GPU debt needed for 2027; over half of the mappable backlog still needs project loans. Operators say they can't sign new CRWV leases at today's securitization terms. | **Do not underwrite SRS.** Use $40-46bn for 2027 and ~$50bn for 2028, all contingent on IG counterparties. Upside comes from re-contracting old GPUs (~130k in 2027, +~$4bn ARR, no capex), not new capex. |
| **Nebius** | 2027 $40-45bn (~$10bn for post-2027 sites), >1 GW; ~50% from own sites. | 40.5 / 42.0 | 41.9 / 42.0 | $17-20bn of prepayments plus $10-15bn of IG asset-backed financing from the MSFT/META contracts cover 75-85%; $3.5bn 364-day secured facility. Not signing 2028 contracts yet; capex ~$35m/MW vs ~$20m/MW financeable. | **Underwrite 2027 at ~$40bn** (it is funded). Haircut 2028 to $30-35bn until contracts exist. |
| **IREN** | FY27 (Jun) $25-30bn; $14bn secured; ~$8bn more GPU-backed debt expected. | FY27 16.7 / FY28 17.4 (8 analysts) | none | IG GPU financing for the MSFT contract ($3.6bn); non-IG for the rest. | Underwrite the secured ~$14bn plus the MSFT-backed piece. Treat the top of the $25-30bn range as unfunded. |
| **Nscale, Lambda, Crusoe, Fermi, miners** | | | | Nscale paused WV Monarch (Anthropic, ~460 MW) pending project finance, restart targeted Q1 2027. Fermi's MUFG facility needs project financing by Feb 2027. BI cut 2027-30 neocloud capex 40% to $755bn. | Only underwrite sites with an IG or hyperscaler-backstopped tenant and closed project debt (Hut 8, Cipher, TeraWulf with Google backstop). |

## 4. Funding gap: capex minus cash flow from operations ($bn)

Cash flow from operations = FactSet consensus FCF + consensus capex (FCF has fewer contributors than capex, so treat it as approximate). Gap is before dividends and buybacks. The SRS gap holds consensus CFO and swaps in our capex. A positive number is an outside-funding need.

| Company | CFO 2027 | Cons. gap 2027 | SRS gap 2027 | CFO 2028 | Cons. gap 2028 | SRS gap 2028 | How it gets financed (market) |
|---|---|---|---|---|---|---|---|
| Microsoft | 244.0 | −37.1 | 11.9* | 302.8 | −62.6 | 21.8* | Self-funded. Growth comes through operating leases ($197bn not commenced) and owned Aligned, so the funding sits with developers' project finance and DC ABS/CMBS, not MSFT bonds. |
| Amazon | 257.9 | 44.6 | 76.3 | 338.4 | −0.5 | 106.9 | IG bonds ($25bn Jul), $13bn 0.75% convert (Dec), $17.5bn DDTL. GW Ranch and Comanche Peak power is developer-financed. |
| Alphabet | 276.2 | 43.9 | 38.4 | 354.2 | 10.4 | 118.7 | IG in USD, EUR and CAD (long end wider: 40-yr C$ +185bp vs +110bp in May) and $85bn of equity in 2026 (Berkshire, ATM, mandatory). Blackstone TPU JV. Backstops Cipher and TeraWulf project bonds. |
| Meta | 170.3 | 46.0 | 80.6 | 215.0 | 17.7 | 122.2 | IG ($25bn in Nov incl. a debut €9bn bond) plus IG-rated JV project bonds (Hyperion $27.3bn 144A, El Paso $12.3bn). S&P outlook negative; CDS ~75bp vs 35bp in April. |
| Oracle | 66.4 | 25.3 | 31.6 | 86.8 | −5.6 | 37.8 | Capital markets capped: $20bn done in Nov ($10bn equity + $10bn notes), "one and done" for FY27-30. Rest from ~$40bn customer prepayments, ~$45bn customer-provided hardware, ~$25bn vendor financing (Nvidia), and developers' construction loans (Vantage $38bn, quoted at 89-91c; arrangers holding paper). CDS a record ~385bp; operators say lenders won't fund ORCL 1-2 GW projects. **Effectively private credit and project finance.** |
| **Big 5** | **1,014.7** | **122.7** | **238.9** | **1,297.1** | **−40.6** | **407.4** | |
| xAI / SpaceX | 113.2 | 149.6 | 177.9 | 193.5 | 75.3 | 126.6 | GPU-lease SPVs and ABS: Apollo $40bn SPV, $20bn lease-to-own SPV, Project Saturn ($37.9bn of A notes; A3 tranche priced ~8.25%, T+360 vs SpaceX Baa1 unsecured at T+252, only $4bn of $25.2bn placed as 144A). |
| CoreWeave | 19.4 | 26.6 | 57.6 | 33.2 | 18.2 | 118.4 | IG-rated GPU-backed DDTLs (asset-backed / private credit), prepayments, equity. HY unsecured closed. |
| Nebius | 18.1 | 22.4 | 23.8 | 26.8 | 15.2 | 15.2 | Customer prepayments plus IG asset-backed facilities on MSFT/META contracts; converts. |
| **Neoclouds (CRWV + NBIS)** | 37.5 | 49.0 | 81.4 | 60.0 | 33.4 | 133.6 | |

*MSFT SRS capex includes finance leases (Visible Alpha basis), so the SRS gap overstates the cash need.

**Market-level check (AI Financings model, Nov 20):** 2027 sources $1,763bn vs uses $1,536bn (+$227bn surplus). 2028 is −$245bn and 2029 −$555bn. The 2027 mix: hyperscaler OCF $793bn, public credit (IG + HY) $492bn, project finance $349bn (vs $127bn in 2026, ~2.7x), private credit $200bn (2x), equity $100bn. JPM sees ~$450bn of AI debt in 2027 (half hyperscaler parents, half GPU/DC financing) and ~$595bn of funding gaps across 2027-28.

**By market, what has to happen:**

- **Investment grade:** It works but is getting more expensive. AI was 19% of US IG issuance in 2026 YTD; hyperscalers were 32% of 30-year-plus bonds. The AA-A spread premium has collapsed to ~5bp, and hyperscaler 10-year Z-spreads went from 35bp inside the IG index (2025) to 9bp wide of it (2026). Can absorb the consensus gap; the SRS 2028 gap (~$400bn) is ~1.5x the record $277bn of hyperscaler IG issued in 2026 YTD.
- **High yield:** Shut to GPU deals for a month-plus (JPM, Goldman); CoreWeave unsecured at 16-17.5%. Do not assume HY funds any neocloud capex in 2027.
- **Asset-backed / GPU-backed and project finance:** This is where the marginal dollar is. GPU-backed loans were $48bn committed in 2026 vs $7bn in 2025 (~47% of AI-infrastructure debt). It only clears with an IG offtaker (Meta, Microsoft, Google backstop) and is repricing: advance rates down from ~80% to 50-60% for mid-market borrowers; DC project bond spreads +118bp in 3 months vs +18bp for hyperscalers. SocGen is pulling back, and Asian DC credit froze after the BIS rule.
- **Vendor and customer financing:** Oracle's ~$110bn deferral and Nvidia's capital commitments are now load-bearing. Nvidia's neocloud backstops are being pulled (CRWV's $6bn interruptible contract fully interrupted), and it now asks for customer lists before allocating GPUs.

---

## 5. Data centers ≥500 MW, state by state (land, power, shell)

Our calls on what counts toward 2027-28 capacity:
- **Believe:** land owned, power contracted or energizing, shell under construction, IG or self-build tenant.
- **Partial:** real, but only phase 1 or ~1 GW counts by 2028, or one of power, permits or tenant is missing.
- **Not in 27-28:** pending, speculative, no tenant, or blocked.

MW are headline, mixing gross and IT as each source gives them. The Supabase tracker was last broadly refreshed Nov 25; the "What changed" column adds the daily sweep through Dec 15 and web checks.

| Call | Sites | Headline MW |
|---|---|---|
| Believe | 17 | 23,049 (incl. Hyperion 5,000, mostly 2029+) |
| Partial | 23 | 54,894 |
| Not in 27-28 | 29 | 31,450 |
| Shut | 2 | 3,700 |
| **Total** | **71** | **113,093** |

Top states by headline: TX 33.9 GW (only 5.8 GW Believe), OH 12.4 GW (8 GW of it PORTS-Pike), PA 11.1 GW, AZ 6.0 GW (SpaceX, not yet approved), WI 5.0 GW, LA 5.0 GW.

**The SRS US land, power and shell forecast** (Supabase `dc_capacity_forecast_snapshots`, gross GW cumulative): base 54.0 GW end-2027 and 97.6 GW end-2028 (low 12.2 / 45.6, high 60.6 / 115.2). The base case adds 43.6 GW in 2028, which is consistent with the 58.8 GW global AI IT assumption only if most of the Partial campuses deliver phase 1 on time. Our site calls say they mostly won't.

**AL** (1,700 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Project Marvel (Bessemer) | QTS / no tenant named | 1,200 (gross) | progressing | **Partial** | Site prep and blasting since spring; 1.2 GW Alabama Power load. No named tenant; first halls 2028 at best. |
| Red Clay | Lambda / Cloverleaf | 500 (gross) | pending | **Not in 27-28** | Announced Nov 2026; company targets 500 MW by 2031. |

**AR** (1,000 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| West Memphis | Google | 1,000 (gross) | progressing | **Believe** | Self-built; online mid-2027. |

**AZ** (6,000 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Cochise (Colossus 3) | SpaceX/xAI | 6,000 (gross) | pending | **Partial** | P&Z permit 7-2 on Dec 9 with 13 conditions; Board of Supervisors and ACC still needed. SemiAnalysis: ~580 MW 4Q27, ~1.1 GW IT by 4Q28. Underwrite <=1 GW by 2028. |

**FL** (700 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Auburndale Technology Center | Hillwood / no tenant | 700 (gross) | pending | **Not in 27-28** | Warehouse-retrofit permit under city review. |

**GA** (4,200 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Effingham (Project Camellia) | OpenAI | 3,200 (gross) | approved | **Not in 27-28** | PSC approved 3.2 GW contract; Georgia Power delivers 2028-2032; no finance/development partner yet; zoning suit. OpenAI raised ~$11bn vs $30bn+ sought. |
| Cartersville | Digital Realty | 1,000 (IT) | pending | **Not in 27-28** | Pipeline only. |

**IL** (2,000 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Joliet hyperscale campus | unnamed | 1,000 (gross) | progressing | **Partial** | Local approval upheld in court; developer/tenant undisclosed. |
| Richardson | Tract | 1,000 (gross) | pending | **Not in 27-28** | In ComEd queue; no tenant. |

**IN** (2,100 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| NIPSCO-served load | AWS | 1,000 (gross) | approved | **Believe** | FERC approved affiliate PPAs; AWS says 2027-28 capacity largely sold out. |
| NW Indiana (NIPSCO GenCo) | Microsoft | 1,100 (gross) | approved | **Partial** | Power contract signed; MSFT has slowed new third-party signings (Cleveland, Dec 9). |

**KS** (2,400 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Kansas Central expansion | Digital Realty | 1,400 (gross) | pending | **Not in 27-28** | LOI; waits on large-load tariff (mid-2027). |
| Project Helium (Barber Co.) | Google | 1,000 (gross) | pending | **Not in 27-28** | Governor-elect seeks a pause. |

**KY** (1,000 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Muskie campus | TeraWulf / Anthropic | 1,000 (gross) | pending | **Not in 27-28** | KY PSC suspended the Kentucky Power service agreement Dec 13 to May 13, 2027 (hearing Apr 27). WULF plans ~$5bn bonds + ~$1bn equity; Google rent backstop. |

**LA** (5,000 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Hyperion (Richland Parish) | Meta (Blue Owl JV) | 5,000 (gross) | progressing | **Believe** | Under construction; Meta says 2 GW by 2030, full 5 GW ~2032; rent starts Jun 2029. Real, but mostly a 2029+ contributor. |

**MI** (2,745 MW headline, 3 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Stargate Michigan (Saline Twp) | Related / OpenAI via Oracle | 1,000 (IT) | progressing | **Believe** | TD Cowen checks: ~1.4 GW, ahead of plan, first delivery 1H27. Risk is Oracle/OpenAI credit, not construction. |
| Switch Michigan | Switch | 745 (gross) | progressing | **Believe** | Under construction. |
| Project Cannoli | Google (Panattoni) | 1,000 (gross) | delayed | **Partial** | Stop-work order over county drain permits (remediable). |

**MN** (2,000 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Becker (Sherco) | Meta | 1,000 (gross) | progressing | **Believe** | Under construction. |
| Pine Island / Skyway | Google | 1,000 (gross) | delayed | **Partial** | Xcel service approved Oct; local opposition stalling. |

**MO** (1,900 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Project Mica (Northland) | Google | 700 (gross) | progressing | **Partial** | Service case at MO PSC. |
| Project Spade (New Florence) | Google | 1,200 (gross) | pending | **Not in 27-28** | Proposed. |

**NC** (750 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Eco TIP West | no tenant | 750 (gross) | pending | **Not in 27-28** | Court let it proceed outside the county moratorium; county writing new rules. |

**NM** (3,450 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Project Jupiter (Stargate NM) | STACK / OpenAI via Oracle | 2,450 (gross) | delayed | **Not in 27-28** | Shell topped out but no air permit: Nov 23 decision deadline waived, Dec 7 hearing vacated, no new date. Phase 1 microgrid due late 2028 at best. |
| Project Sunshine | Hennessy Capital VII | 1,000 (gross) | pending | **Not in 27-28** | Behind-the-meter gas planned; SPAC developer. |

**OH** (12,430 MW headline, 6 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Prometheus (New Albany) | Meta | 1,000 (IT) | progressing | **Believe** | Partly operating; BTM generation 4Q26. |
| PORTS-Pike | SB Energy / OpenAI | 8,000 (IT) | progressing | **Partial** | SemiAnalysis (Dec 4): first gas plant slipped to Apr 2029; only 800 MW of AEP grid power secured. SoftBank wrote off $2.9bn of turbine deposits. Underwrite 0.8 GW, rest 2029+. |
| Clarington | Bitdeer | 530 (gross) | progressing | **Partial** | Energizing; no AI tenant disclosed (record last dated Nov 2025). |
| Piqua | Meta | 1,100 (IT) | delayed | **Not in 27-28** | City charter amendment bars construction. |
| Ashville | EdgeConneX | 800 (gross) | delayed | **Not in 27-28** | 83% of voters backed referendum halting it. |
| Trenton | AWS | 1,000 (IT) | shut | **Shut** | Amazon cancelled Dec 7 after St. Clair Twp ban. |

**OK** (3,700 MW headline, 4 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Pryor expansion | Google | 1,200 (gross) | progressing | **Believe** | Expanding existing campus. |
| Tulsa | Meta | 1,000 (gross) | progressing | **Believe** | Under construction. |
| Frisco Road | Beltline Energy | 1,000 (gross) | approved | **Not in 27-28** | Rezoned; no tenant. |
| Project Open Sky (Piedmont) | Cloverleaf | 500 (gross) | approved | **Not in 27-28** | Rezoned Dec 3; no tenant. |

**PA** (11,090 MW headline, 6 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Homer City Energy Campus | AWS (PIT100) | 4,400 (gross) | pending | **Partial** | Now an AWS campus (tracker has no tenant). County planning gave preliminary approval 8-1 on Dec 9; final approval pending; phased Dec 2026-2036. Gas plant under construction. |
| Salem Township | QTS | 2,000 (gross) | progressing | **Partial** | 2 GW generation terms with PPL/Blackstone JV. |
| Project Phoenix (Shippingport) | Aligned (Microsoft-owned) | 1,200 (gross) | progressing | **Partial** | Broke ground Sep; DEP air permit for ~1.2 GW Bloom fuel cells (comments closed Dec 14). |
| Hazleton | NP Hazleton | 1,440 (gross) | delayed | **Not in 27-28** | 180-day zoning moratorium. |
| Carlisle hub | PA Data Center Partners | 1,300 (gross) | pending | **Not in 27-28** | Announced only. |
| Scrubgrass | Keel Infrastructure | 750 (gross) | pending | **Not in 27-28** | PJM load studies. |

**TN** (1,000 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Colossus 2 (Memphis) | xAI | 1,000 (gross) | progressing | **Believe** | Epoch: 1,246 MW IT already (largest AI DC), 1,776 MW by 1Q27. Tracker MW is too low. |

**TX** (33,914 MW headline, 20 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Frontier (Shackelford) | Vantage / OpenAI via Oracle | 1,400 (IT) | progressing | **Believe** | Fully permitted; on-site gas expanded to 2.58 GW; first delivery 1H CY27. |
| Stargate Abilene | Crusoe / OpenAI via Oracle | 1,200 (gross) | progressing | **Believe** | 6 of 8 buildings (618 MW) delivered Sep; last two by end-2026. Risk is OpenAI renewal (~5-yr term), not build. |
| El Paso | Meta (BlackRock JV) | 1,000 (IT) | progressing | **Believe** | Under construction since Oct 2025; $12.3bn secured notes. |
| Helios Ph I-III (Dickens) | Galaxy / CoreWeave | 800 (gross) | progressing | **Believe** | Phase I cash-flowing; II/III building; Helios notes +290bp in 3 months. |
| Beacon Point | Hut 8 / Anthropic (NVDA) | 704 (IT) | progressing | **Believe** | Fully leased; $4.3bn Baa2 senior secured notes closed. |
| Rockdale | Riot / AMD-Anthropic | 700 (gross) | progressing | **Believe** | AI/HPC conversion under way. |
| GW Ranch (Pecos) | Pacifico / Amazon | 7,650 (gross) | approved | **Partial** | 7.65 GW TCEQ air permit issued Jan 2026; Phase 1 = 1 GW, first power 1H27. Underwrite ~1 GW by 2028. Tracker note on a post-pause TCEQ permit needs checking. |
| Project Matador (Amarillo) | Fermi America | 6,000 (gross) | progressing | **Partial** | TensorWave lease terminated Nov 13; IG hyperscaler put >$200m up front for an initial 600 MW from 2027; first power late 2Q/early 3Q27; MUFG facility needs project financing by Feb 2027; co-founders ousted. Underwrite <=0.6 GW. |
| Project Kilby (Pecos) | Chevron-Engine No.1 / Microsoft | 2,700 (gross) | pending | **Partial** | 20-yr PPA signed Jun 2026; FID expected end-2026 (not confirmed); first power 2028. |
| Nexus campus | Anthropic (Google-backed) | 1,600 (IT) | delayed | **Partial** | Bridge funded; bond takeout shelved after Texas permit freeze. |
| Comanche Peak (Project Spectrum) | AWS / Vistra | 1,200 (gross) | pending | **Partial** | PUCT revised proposed order Dec 7; protests filed Dec 9; Vistra says construction started. |
| Corsicana | Riot Platforms | 1,000 (gross) | progressing | **Partial** | Power yes, AI tenant not announced. |
| Crusoe Abilene (Microsoft) | Crusoe / Microsoft | 900 (gross) | approved | **Partial** | Cleveland (Dec 9): running well behind the mid-2027 energization target. |
| Matagorda | MARA | 2,000 (gross) | pending | **Not in 27-28** | Planning. |
| Caprock (Midland) | QTS | 1,200 (gross) | pending | **Not in 27-28** | Proposed. |
| Texas Critical Data Centers | New Era Energy & Digital | 1,000 (gross) | pending | **Not in 27-28** | Awaiting approvals. |
| Selene | Galaxy | 900 (gross) | pending | **Not in 27-28** | Power under study. |
| Freestone | CyrusOne / Constellation | 760 (gross) | pending | **Not in 27-28** | Waiting on ERCOT. |
| Caspian | Galaxy | 700 (gross) | pending | **Not in 27-28** | Power under study. |
| Merlin | Galaxy | 500 (gross) | pending | **Not in 27-28** | Planning. |

**VA** (4,700 MW headline, 3 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| EdgeCore Louisa 1 | EdgeCore | 1,100 (gross) | progressing | **Partial** | Columbia filed FERC for a dedicated gas lateral Nov 24. |
| Kings Corridor | Peterson | 900 (gross) | pending | **Not in 27-28** | Staff recommended denial. |
| PW Digital Gateway | QTS / Compass | 2,700 (gross) | shut | **Shut** | Rezoning voided in court. |

**WI** (5,002 MW headline, 3 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Fairwater (Mt Pleasant) | Microsoft | 3,300 (gross) | progressing | **Believe** | Building 1 operating since Jun 2026; building 2 due 2028; 15 more approved locally, but expansion air permits (filed Oct) still pending. Believe 2 buildings; expansion 2029+. |
| Lighthouse (Port Washington) | Vantage / OpenAI via Oracle | 902 (IT) | progressing | **Partial** | Buildings rising; grid connection unapproved after PSC reset. |
| Janesville (ex-GM) | unnamed | 800 (gross) | delayed | **Not in 27-28** | Voters require referendum. |

**WV** (1,012 MW headline, 1 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Maidsville | FirstEnergy | 1,012 (gross) | approved | **Partial** | PSC approved 1,012 MW load; tenant not disclosed. |

**WY** (3,300 MW headline, 2 sites)

| Site | Developer / tenant | MW (basis) | Tracker status | Our call | What we know / what changed |
|---|---|---|---|---|---|
| Project Tembo (Cheyenne) | Google | 2,700 (gross) | progressing | **Partial** | Tracker overstates: Black Hills expects construction to start 2027, campus 2028; 564 MW new gas + 702 MW AEP fuel cells. Downgrade to approved. |
| Pronghorn | GridAI | 600 (gross) | pending | **Not in 27-28** | Gas generation planned; no tenant. |

---

## 6. What to change in the model (proposed, for discussion)

1. **2028 incremental AI GW from 58.8 to 40-45 base.** That takes 2028 AI capex from $2,466bn to ~$1.8-2.0T at a slightly higher $/GW (~$44bn). Keep 2027 at ~35 GW.
2. **One house number:** reconcile the AI Industry Model and AI Financings hyperscaler AI capex ($961bn vs $1,194bn in 2027).
3. **CoreWeave** to $40-46bn (2027) and ~$50bn (2028); **Nebius 2028** to $30-35bn; **Oracle 2028** to ~$95bn (management's step-down); **Meta 2028**: either defend +55% vs the Street or cut toward ~$280bn.
4. **Fix the xAI 2028 AI capex** ($55bn on 1.3 GW vs $320bn total capex).
5. **Tracker hygiene:** Homer City tenant to AWS; Tembo to approved (construction 2027); Colossus 2 MW up to ~1.25 GW IT; Matador note (TensorWave terminated, 600 MW IG hyperscaler); confirm the GW Ranch TCEQ note; refresh the ~45 sites last touched Nov 25.

## Sources

Internal: SRS AI Industry Model (claude.ai/artifact/9oFUGNps867M5LgpQAxP3o, Dec 14), Bobby Tech Daily `ai_models/fin` (AI Financings v1, Nov 20), Supabase `ai_model_estimates`, `ai_funding_plans`, `ai_financings`, `dc_capacity_projects`, `dc_capacity_events`, `research_evidence`, `thesis_tenets`. FactSet consensus CAPEX and FCF (Dec 15): [capex audit](https://my.apps.factset.com/mcp-audit-table/4f82086b-1d3c-4f52-90a7-b5d258d7d0a0), [FCF audit](https://my.apps.factset.com/mcp-audit-table/95b44a02-17e3-434d-aa66-da88ab991bce), [SPCX FCF](https://my.apps.factset.com/mcp-audit-table/faf034e0-25de-46a3-82da-892ac88fc90b), [SPCX capex](https://my.apps.factset.com/mcp-audit-table/99a4ef4a-9cd7-4f22-8f66-a7427301f12f).

Web: [Meta Hyperion 5 GW (DCD)](https://www.datacenterdynamics.com/en/news/meta-expands-data-center-campus-in-richland-parish-louisiana-to-5gw-will-invest-50bn/), [Hyperion timeline (CNBC)](https://www.cnbc.com/2026/07/13/meta-louisiana-data-center-investment-reaches-50-billion-amid-ai-push.html), [Fermi TensorWave termination (Amarillo Tribune)](https://amarillotribune.org/2026/11/13/fermi-america-announces-tensorwave-lease-termination-new-hyperscaler-agreements-and-plans-to-expand-project-matador-campus-to-over-8000-acres/), [Fermi Firebirds plant](https://business-news-today.com/fermi-america-begins-texas-gas-plant-construction-as-50m-nuclear-award-advances-project-matador), [Homer City AWS preliminary approval (ABC23)](https://abc23.com/news/local/homer-city-aws-campus-plan-advances-wednesday-as-indiana-county-panel-votes-1-against), [Project Jupiter hearing postponed (CBS4)](https://cbs4local.com/newsletter-daily/project-jupiter-air-permit-hearing-postponed-no-new-date-set), [Jupiter podcast (El Paso Matters, Dec 14)](https://elpasomatters.org/2026/12/14/podcast-project-jupiter-data-canter-air-permit-delays-dona-ana-commission/), [Fairwater first facility (WTMJ)](https://wtmj.com/news/2026/06/23/microsoft-completes-first-mount-pleasant-data-center-announces-facility-is-operational/), [Fairwater tracker](https://americanbuildout.com/microsoft-fairwater/), [GW Ranch air permit (DCD)](https://www.datacenterdynamics.com/en/news/pacifico-secures-765gw-air-permit-for-gw-ranch-project-in-west-texas/), [OpenAI Effingham power deal (DCD)](https://www.datacenterdynamics.com/en/news/openai-gets-green-light-for-32gw-power-deal-to-supply-planned-data-center-in-effingham-county-georgia/), [Effingham (GPB)](https://www.gpb.org/news/2026/07/22/openai-plans-build-20-billion-data-center-campus-in-effingham-county-and-it-could), [Chevron-Microsoft Kilby PPA (Bloomberg)](https://www.bloomberg.com/news/articles/2026-06-22/microsoft-chevron-sign-20-year-power-deal-for-texas-data-center), [Kilby (Power Engineering)](https://www.power-eng.com/onsite-power/new-co-located-gas-plant-to-power-microsoft-data-center-in-west-texas/), [Project Tembo (Cowboy State Daily)](https://cowboystatedaily.com/2026/07/08/google-revealed-as-owner-of-wyomings-largest-data-center-now-project-tembo/), [Black Hills / Tembo (Energy Digital)](https://energydigital.com/news/black-hills-backs-googles-wyoming-data-centre-with-us-1-8bn).
