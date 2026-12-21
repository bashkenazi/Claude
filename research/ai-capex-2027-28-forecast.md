# My forecast: 2027-28 AI capex by company, and land, power and shell by state

As of 2026-12-21. This is my own bottom-up forecast, not the house model. Inputs: company guidance and call quotes (stored in Rebecca's AI Industry Model, Dec 14), SRS AI Industry Model (Supabase `ai_model_estimates`, Dec 7), Visible Alpha and FactSet consensus, broker capex estimates in the model, the Supabase data-center tracker (`dc_capacity_projects`, 191 projects) and `research_evidence` through Dec 18, plus web checks for Dominion and PJM. Companion to the Dec 15 assumptions review (`ai-capex-2027-28-assumptions.pdf`).

## Bottom line

1. **Capex for the eight names: $1,499bn in 2027 and $1,646bn in 2028.** That is 6% and 5% below consensus ($1,591bn / $1,725bn) and 10% and 26% below SRS ($1,664bn / $2,218bn). For the whole industry I get **$1.47T of AI capex in 2027 and $1.68T in 2028** (35.7 and 38.9 GW of new AI IT). SRS has $1.46T and $2.47T. **SRS is right on 2027 and about $0.8T too high on 2028.** This is below the $1.8-2.0T I suggested on Dec 15, because xAI and Oracle come in lower when built bottom-up.
2. **Where I differ from consensus.** I am above on **Amazon** (+5% / +8%) and on **Meta in 2028** (+19%). I am below on **xAI** (-26% / -35%), **CoreWeave** (-17% / -21%), **Oracle 2028** (-13%), **Nebius 2028** (-27%) and **Microsoft 2027** (-8%). I am in line on Google.
3. **Land, power and shell: the US adds 22.7 GW of AI IT capacity in 2027 and 28.8 GW in 2028, against SRS's 31.3 and 39.3 GW.** Texas is 11.4 GW of the 19 GW cumulative gap. The key datapoint: since Aug 3, ERCOT has not energized any new load of 75 MW or more. On Dec 3 it asked to restart for nine base-load data centers (~5 GW). Its review of the remaining "studied-load" sites slipped to Oct 8, 2027, with transmission approvals in April 2028.
4. **2027 is short of powered shells.** Company plans need ~26.5 GW of US AI capacity in 2027. The sites support ~22.7 GW. About 4 GW, roughly $165bn of capex at $44bn per GW, is at risk of slipping into 2028. The exposed plans are the site-dependent ones: xAI, OpenAI-linked (Oracle and Stargate) and Microsoft's third-party leases. The two estimates match again in 2028 (28.4 vs 28.8 GW).
5. **Funding: the wall is 2027, not 2028.** At my numbers, capex above consensus cash flow from operations (CFO) is $352bn in 2027 and $145bn in 2028. SRS implies $498bn and $668bn. Of the 2027 gap, ~57% goes to the investment-grade market (Amazon, Google, Meta, Oracle), ~30% is xAI equity and GPU-backed debt, and ~14% is high-yield, asset-backed and customer-backed debt (CoreWeave, Nebius).

## How I built it

- **Capex = AI IT GW energized x all-in $ per GW + non-AI capex.** GW comes from three sources: site evidence (section 5), each company's own capacity guidance, and SemiAnalysis's company capacity tracker as a cross-check. Oracle is the exception: it is built from its fiscal-year capex guidance and calendarized (5/12 of one fiscal year plus 7/12 of the next).
- **$ per GW.** I start from SRS ($26.5bn IT + $15.0bn data center = $41.4bn per IT GW in 2027) and add memory-driven inflation. **Key datapoint:** Amazon raised its 2026 capex from ~$200bn to ~$220bn "on memory costs" (2Q26, Jul 30), roughly +10% on unit cost. Microsoft says H2 FY27 capex accelerates "inclusive of higher memory and storage costs" (Oct 28). TD Cowen puts AWS at ~$42bn per GW all-in. I use:
  - NVIDIA-heavy builders (Microsoft, xAI): $43-48bn per GW.
  - TPU- or Trainium-heavy builders (Google, Amazon): $41-45bn.
  - Meta: $42-44bn.
  - Neoclouds (they lease shells, so pay IT only): $35-39bn.
- **Cross-checks for each company:** Q4'26 exit run-rate, guidance language, SemiAnalysis and broker capex, and whether the funding gap can be closed in the markets open to that company.
- **Basis.** GW are critical IT; multiply by 1.3 for grid or facility power (tracker convention). Capex is on each company's guidance basis: Microsoft and Meta include finance leases, the rest are cash.

## 1. Capex by company ($bn)

| Company | My AI GW 27 / 28 | SRS AI GW 27 / 28 | **My capex 2027** | SRS 2027 | Cons. 2027 | Me vs cons. | **My capex 2028** | SRS 2028 | Cons. 2028 | Me vs cons. |
|---|---|---|---|---|---|---|---|---|---|---|
| MSFT | 4.0 / 4.5 | 5.8 / 7.1 | **225** | 256 | 246 | -8% | **260** | 324 | 271 | -4% |
| AMZN | 6.4 / 7.2 | 5.2 / 7.5 | **320** | 334 | 304 | +5% | **370** | 445 | 342 | +8% |
| GOOGL | 5.4 / 6.5 | 5.5 / 9.0 | **320** | 315 | 326 | -2% | **385** | 473 | 372 | +3% |
| META | 4.6 / 4.9 | 5.1 / 7.0 | **235** | 251 | 227 | +4% | **260** | 337 | 218 | +19% |
| ORCL | 3.4 / 3.0 | 3.4 / 3.4 | **94** | 98 | 97 | -3% | **80** | 125 | 92 | -13% |
| xAI/SPCX | 4.5 / 4.0 | 10.0 / 1.31 | **220** | 291 | 297 | -26% | **215** | 320 | 330 | -35% |
| CRWV | 1.2 / 1.2 | 1.15 / 1.67 | **45** | 77 | 54 | -17% | **46** | 152 | 58 | -21% |
| NBIS | 1.1 / 0.85 | n/a | **40** | 42 | 41 | -3% | **30** | 42 | 41 | -27% |
| **Total, 8 companies** | 30.6 / 32.1 | | **1,499** | 1,664 | 1,591 | -6% | **1,646** | 2,218 | 1,725 | -5% |

SRS AI GW is the model's "incremental AI IT GW deployed" row. SRS's xAI 2028 figure (1.31 GW) is a known placeholder. Consensus is Visible Alpha.

## 2. Company by company: reasoning and the key datapoint

**Microsoft: $225bn in 2027 / $260bn in 2028** (consensus $246bn / $271bn; SRS $256bn / $324bn)

- **Build.** 2027: 4.0 GW x $46bn = $184bn AI, plus $41bn non-AI (CPUs, memory, storage). 2028: 4.5 GW x $48bn = $216bn, plus $44bn.
- **Why.** Q2 FY27 (Oct-Dec) capex is ">$50bn", so the floor is ~$200bn annualized. H2 FY27 accelerates as delayed third-party capacity lands. $225bn is ~$56bn a quarter. Microsoft adds ~1 GW of total capacity a quarter (Q3 and Q4 FY26), and 4.0 GW of AI in 2027 matches that pace. SRS's 5.8 GW is more than SemiAnalysis's *total* Microsoft add of 5.1 GW, which includes non-AI and leased capacity.
- **2028.** SemiAnalysis has 8.8 GW. I use 4.5 GW: Microsoft has slowed new third-party signings (Cleveland, Dec 9) and declined Nscale's ~500 MW option (Nov), and 2028 capacity has to be signed now. Fairwater building 2 and Kilby first power both arrive in 2028. Crusoe Abilene is running late.
- **Key datapoint.** Microsoft has cut calendar-2026 capex twice: from ~$190bn to ~$175bn (lease accounting), then to "approximately $170 billion due to the 3P capacity delays" (Q1 FY27 call, Oct 28). SemiAnalysis's calendar-2027 estimate is $222bn.

**Amazon: $320bn / $370bn** (consensus $304bn / $342bn; SRS $334bn / $445bn)

- **Build.** 2027: 6.4 GW of AI x $41bn = $262bn, plus $58bn other (retail and logistics ~$32bn, non-AI AWS ~$26bn). 2028: 7.2 GW x $43bn = $310bn, plus $60bn.
- **Why.** Amazon's own target is to double power capacity by end-2027 versus 2025. That means ~7.5 GW of total adds in 2027 (TD Cowen ~7 GW, SemiAnalysis ~9 GW), ~85% of it AI. The Trainium mix keeps $ per GW below NVIDIA-heavy peers.
  - Sites that support it: GW Ranch phase 1 (first power 1H27), NIPSCO 1 GW, Homer City (preliminary approval Dec 9), Comanche Peak, Mississippi, North Carolina, and Cipher Black Pearl and Stingray (rent started early).
  - Sites lost: Trenton OH (cancelled Dec 7) and Tucson's Project Blue.
- **2028.** Jassy has said capex will be "meaningfully more" in 2027 and 2028. Backlog is ~$580bn and capacity is sold out. I am above consensus but well below SRS: at $43bn per GW, $445bn needs ~9 GW of AI adds in 2028, a 40% step-up on 2027.
- **Key datapoint.** "we expect to have double the power capacity by the end of 2027 that we had in 2025, and we continue to be on that track" (2Q26, Jul 30). Also: "2026 cash CapEx of approximately $220 billion ... meaningfully more in 2027" (3Q26, Oct 29). SemiAnalysis's 2027 estimate is $321bn.

**Google: $320bn / $385bn** (consensus $326bn / $372bn; SRS $315bn / $473bn)

- **Build.** 2027: 5.4 GW x $43bn = $232bn, plus $88bn other (Intersect power plants, general-purpose compute, Waymo, offices; SRS's figure). 2028: 6.5 GW x $45bn = $292bn, plus $92bn.
- **2027 in line with consensus.** Google raised its 2026 guidance twice, to $195-205bn, and says 2027 will "increase significantly". It owns both its chip (TPU) and its power (Intersect), so it has the fewest outside bottlenecks. My number is +60% y/y.
- **2028 well below SRS.** SRS's 9.0 GW of AI in 2028 is more than SemiAnalysis's *total* Google add (7.7 GW, including non-AI and leased). Google's large new campuses are slow:
  - Tembo WY: construction starts 2027.
  - Cannoli MI: under a stop-work order.
  - Pine Island MN: delayed.
  - Helium KS: the governor-elect wants a pause.
  - Mica MO: still in a service case at the state PSC.
  - West Memphis and Pryor are on track.
- **Key datapoint.** "We continue to expect our CapEx to increase significantly in 2027" (3Q26, Oct 28), set against SRS 2028 GW above SemiAnalysis's total.

**Meta: $235bn / $260bn** (consensus $227bn / $218bn; SRS $251bn / $337bn)

- **Build.** 2027: 4.6 GW owned and leased x $42bn = $193bn, plus $42bn other. Neocloud contracts are operating cost, so they are excluded. 2028: 4.9 GW x $44bn = $216bn, plus $44bn.
- **2027.** 2026 guidance is $135-145bn, and Meta says "our current plans are geared towards maximizing 2026 and 2027 capacity". Under construction: El Paso (1 GW IT, $12.3bn of secured notes), Tulsa, Becker, Prometheus (on-site power from 4Q26) and Gallatin. SemiAnalysis is at $251bn.
- **2028 above consensus.** Consensus has 2028 *down* y/y. That would leave shells Meta has already financed with no servers.
- **2028 below SRS.** SRS implies a $122bn funding gap while S&P has Meta on negative outlook. Up to 1.3 GW of Texas leases are at risk.
- **Key datapoint.** Hyperion, the largest Meta campus, reaches only 2 GW by 2030, and joint-venture rent starts in June 2029. It does not drive 2028; El Paso, Tulsa and Becker do.

**Oracle: $94bn / $80bn calendar year** (consensus $97bn / $92bn; SRS $98bn / $125bn)

- **Build.** FY27 $92.5bn (guidance $90-95bn), FY28 $95bn (peak), FY29 $70bn (step-down). Calendarized, that gives $94bn for 2027 and $80bn for 2028.
- **GW.** Oracle plans ~7 GW over FY27-28, about 3.4 GW in calendar 2027 and 3.0 GW in 2028. Reported capex per GW is only ~$27bn because ~$110bn of upfront cash is shifted to others: $45bn of customer-provided hardware, $40bn of prepayments and $25bn of vendor financing.
- **Key datapoint.** Investor Day (Oct 28): "a period of peak CapEx in fiscal 2027 and 2028, with our CapEx stepping down in fiscal 2029". FY27 guidance was reaffirmed on Dec 14. SRS's $125bn for 2028 contradicts management.

**xAI / SpaceX: $220bn / $215bn** (consensus $297bn / $330bn; SRS $291bn / $320bn; Morgan Stanley $236bn / $240bn)

- **Build.** 2027: 4.5 GW x $43bn = $194bn, plus $26bn other SpaceX capex (Starlink, Starship, early Terrafab). 2028: 4.0 GW x $45bn = $180bn, plus $35bn.
- **Run-rate.** Q4'26 guidance is $35-40bn, or ~$150bn annualized. My 2027 is ~$55bn a quarter, +45% on the exit rate.
- **Sites I can identify add ~2 GW in 2027:**
  - Colossus 2: +0.5 GW, reaching 1.78 GW by 1Q27.
  - Colossus 3 at Cochise: 0.3-0.6 GW in 4Q27, still pending Board of Supervisors and Arizona Corporation Commission approval.
  - Boca Chica: ~748 MW of on-site turbines permitted.
  - Southaven.
- **Unannounced sites.** I add ~2.5 GW for these; xAI had Colossus 2 running before it was public.
- **2028.** SRS's 1.31 GW is a placeholder and SemiAnalysis has 4.8 GW. I use 4.0 GW.
- **Key datapoint.** Musk (Oct 20) is "fairly confident" of an incremental 10 GW in 2027. That needs ~8 GW at sites that are not yet permitted, while the Q4 capex guide implies ~$150bn a year. Range: $180-280bn, the widest of any company.

**CoreWeave: $45bn / $46bn** (consensus $54bn / $58bn; SRS $77bn / $152bn)

- **Build.** 1.2 GW of active power added each year at $37.5-38.5bn per GW. In 2026 CoreWeave spends $37-39bn to add ~1.0 GW (0.85 to more than 1.85 GW), about $38bn per GW. SRS uses $61-69bn per GW, which is the error.
- **Why.** CoreWeave has more than 3.5 GW contracted, with the "substantial majority" online by end-2027, which implies ~+1.25 GW in 2027. Unsecured debt costs 16-17.5%, so growth runs on customer-backed loans (Meta-backed $4.3bn at SOFR+325). Helios I and II (1.63 GW) are now confirmed as ERCOT base load.
- **Key datapoint.** "Should we choose to focus only on our committed backlog, we would expect CapEx for 2027 to remain in line with our 2026 CapEx investment" (3Q26, Nov 10). My $45bn is that backlog plus ~$7bn of new wins.

**Nebius: $40bn / $30bn** (consensus $41bn / $41bn; SRS $42bn / $42bn)

- **Build.** 1.1 GW at ~$36bn per GW (company: ~$35m per MW) = $40bn, the low end of guidance. 2028: 0.85 GW = $30bn.
- **Key datapoint.** Guidance is "$40 billion-$45 billion, sized for more than a gigawatt of new capacity", mostly at owned sites (3Q26, Nov 12). Prepayments ($17-20bn) plus investment-grade asset-backed debt ($10-15bn) fund 75-85% of it. Nebius is not yet signing 2028 contracts, so I do not underwrite 2028 at the 2027 level.

## 3. Funding gap at my numbers ($bn; capex minus consensus CFO)

| Company | CFO 2027 (cons.) | My gap 2027 | SRS gap 2027 | CFO 2028 (cons.) | My gap 2028 | SRS gap 2028 | Main market |
|---|---|---|---|---|---|---|---|
| MSFT | 244 | -19 | +12 | 303 | -43 | +22 | None needed (self-funded); leases |
| AMZN | 258 | +62 | +76 | 338 | +32 | +107 | IG bonds (AA) |
| GOOGL | 276 | +44 | +38 | 354 | +31 | +119 | IG bonds (AA+) |
| META | 170 | +65 | +81 | 215 | +45 | +122 | IG bonds + off-balance-sheet JVs (Hyperion, El Paso) |
| ORCL | 66 | +28 | +32 | 87 | -7 | +38 | IG/BBB bonds, customer prepayments, vendor finance |
| xAI/SPCX | 113 | +107 | +178 | 194 | +22 | +127 | Equity (IPO proceeds) + GPU-backed SPVs |
| CRWV | 19 | +26 | +58 | 33 | +13 | +118 | Customer-backed term loans, HY, GPU ABS |
| NBIS | 18 | +22 | +24 | 27 | +3 | +15 | Prepayments + IG asset-backed |
| **Sum of positive gaps** | | **352** | 498 | | **145** | 668 | |

- **2027, my $352bn:** ~$199bn investment grade (Amazon, Google, Meta, Oracle; Meta partly through joint ventures and private credit), ~$107bn xAI (equity and GPU-backed vehicles), ~$48bn high-yield, asset-backed and customer-backed loans (CoreWeave, Nebius).
- **2028, my $145bn:** ~$108bn investment grade, ~$22bn xAI, ~$16bn neocloud. The gap shrinks because CFO grows faster than capex in my numbers.
- **Not included:** developer and lessor shells (Hyperion-style joint ventures, Stargate sites, Crusoe, Vantage, Applied Digital, Galaxy) are funded off these balance sheets through project finance and private credit.

## 4. Land, power and shell by state: new AI IT GW energized

| State | Tracked sites: 2027 / 2028 adds | Existing-campus allowance 27 / 28 | **My 2027 add** | SRS 2027 | **My 2028 add** | SRS 2028 | My cum. 27-28 vs SRS |
|---|---|---|---|---|---|---|---|
| TX | 4.25 / 6.29 | 1.0 / 0.8 | **5.2** | 9.5 | **7.1** | 14.2 | -11.4 |
| VA | 0.20 / 0.35 | 1.6 / 1.6 | **1.8** | 2.7 | **2.0** | 2.2 | -1.2 |
| OH | 0.90 / 0.95 | 0.6 / 0.5 | **1.5** | 1.3 | **1.5** | 2.4 | -0.8 |
| GA | 0.27 / 0.29 | 1.0 / 1.0 | **1.3** | 1.1 | **1.3** | 1.5 | -0.1 |
| AZ | 0.30 / 0.60 | 0.9 / 0.9 | **1.2** | 0.8 | **1.5** | 1.8 | +0.1 |
| MS | 0.70 / 0.50 | 0.2 / 0.2 | **0.9** | 3.3 | **0.7** | 0.9 | -2.6 |
| PA | 0.35 / 1.35 | 0.3 / 0.3 | **0.7** | 0.7 | **1.6** | 1.5 | +0.1 |
| IN | 0.60 / 0.91 | 0.4 / 0.4 | **1.0** | 0.7 | **1.3** | 1.2 | +0.4 |
| OK | 0.55 / 0.60 | 0.1 / 0.1 | **0.7** | 0.5 | **0.7** | 1.2 | -0.4 |
| WV | 0.00 / 0.40 | 0.0 / 0.0 | **0.0** | 0.1 | **0.4** | 0.9 | -0.7 |
| Other | 3.48 / 5.58 | 5.0 / 5.2 | **8.5** | 10.5 | **10.8** | 11.4 | -2.7 |
| **US total** | 11.6 / 17.8 | 11.1 / 11.0 | **22.7** | 31.3 | **28.8** | 39.3 | -19.2 |

- **Tracked sites** are my site-by-site schedule in section 5, covering about 110 tracker projects grouped into 71 lines. **Existing-campus allowance** covers expansion at established hubs, which the tracker does not cover: Northern Virginia, Phoenix, Atlanta, Columbus, Dallas, Council Bluffs and Des Moines, Omaha, Oregon and Washington, Reno and Las Vegas, Chicago. It is anchored to each region's utility pipeline and is my judgment.
- **SRS** is the AI Industry Model's state rows (AI DC IT GW installed, year-end change). Tracked additions in "Other" states (IT GW, 2027 / 2028): MI 0.62/0.93, TN 0.63/0.35, LA 0.30/0.54, AL 0.20/0.56, MN 0.30/0.45, WI 0.10/0.60, ND 0.33/0.30, AR 0.30/0.30, NC 0.25/0.30, KY 0.10/0.30, WY 0.00/0.30, NY 0.15/0.10, MO 0.00/0.20, SC 0.10/0.10, IL 0.00/0.15, NM 0.10/0.00, FL 0.00/0.10.
- Gross (grid) power is ~1.3x these figures: ~29 GW in 2027 and ~37 GW in 2028.

**Texas: my +5.2 / +7.1 GW against SRS's +9.5 / +14.2. This is the largest single difference in the work.**

- **Key datapoint.** ERCOT has paused new energizations of 75 MW or more since Aug 3, 2026. On Dec 3 its General Counsel asked the PUCT to resume for nine Batch Zero base-load data centers, ~5 GW of peak demand "not all online at once". Other large loads could apply in 1Q27.
- The "studied-load" sites (107 GW) will not get MW allocations until **Oct 8, 2027**, with transmission approvals in **April 2028** (SemiAnalysis, Dec 17). So they add nothing in 2027 and little in 2028.
- Other constraints:
  - TCEQ permits have been frozen since Sep 21, and the governor-elect has pledged a moratorium.
  - 61% of the 177 GW requested has no end customer under contract (ERCOT, Dec 10).
  - Recently energized large loads used only 44-54% of their approved transmission capacity.
  - SemiAnalysis sees ERCOT generation as adequate through 2027 but below its 13.75% reserve margin in 2028.
- **What fills Texas in 2027-28 is the base-load-confirmed list:**
  - Hut 8 Beacon Point: ~700 MW in Q1-27.
  - Galaxy Helios I-II: 1.63 GW.
  - IREN: 3.2 GW (Sweetwater, Childress, Roscoe).
  - Cipher: Colchis 1 GW (2028) and Stingray.
  - CleanSpark: 585 MW.
  - Core Scientific: Denton, Pecos and Hunt.
  - Plus the permitted, self-powered campuses: Frontier/Shackelford, GW Ranch phase 1, El Paso and Boca Chica.

**Other states**

- **Virginia: 1.8 / 2.0 GW (SRS 2.7 / 2.2).** Dominion has 12.2 GW under electric service agreements and 9.8 GW under construction letters of authorization (Q3'26). That supports ~2.5 GW of grid connections a year, ~1.9 GW of IT. PJM's 2028/29 auction cleared 6.8 GW short of its reliability requirement.
- **Ohio: 1.5 / 1.5 (SRS 1.3 / 2.4).** Growth comes from Prometheus and PORTS-Pike, but PORTS-Pike is capped at 800 MW of AEP grid power until its gas plant (now April 2029). Trenton (cancelled), Piqua (charter amendment) and Ashville (referendum) are out. I am below SRS in 2028.
- **Mississippi: 0.9 / 0.7 (SRS 3.3 / 0.9).** I can identify ~0.7 GW for 2027 (AWS Canton and Hinds, xAI Southaven). SRS's 3.3 GW needs another named campus; I would not underwrite it without one.
- **Georgia: 1.3 / 1.3 (SRS 1.1 / 1.5).** Atlanta-area hyperscale growth continues. Effingham (OpenAI, 3.2 GW) does not count before 2028-32 Georgia Power deliveries and a finance partner.
- **Arizona: 1.2 / 1.5.** Phoenix organic growth, plus Cochise at 0.3 / 0.6 GW if its approvals land.
- **Pennsylvania: 0.7 / 1.6.** The 2028 step-up is Homer City (gas plant under construction), Shippingport (fuel cells) and Salem.
- **Indiana 1.0 / 1.3; Oklahoma 0.7 / 0.7; West Virginia 0 / 0.4.** In West Virginia, Nscale Monarch was paused on Dec 9 pending financing, and Maidsville has no named tenant.
- **Michigan, Tennessee, Wisconsin.** Stargate Michigan at Saline (TD Cowen: ahead of plan, first delivery 1H27), Colossus 2, and Fairwater building 2 (2028).

**Reconciliation to company plans**

- In 2027, company plans imply ~26.5 GW of US AI IT, versus 22.7 GW of energizable land, power and shell. The ~3.8 GW shortfall (~$165bn) is where 2027 capex slips.
- In 2028 the two agree (28.4 vs 28.8 GW).
- Globally I have 35.7 GW (2027) and 38.9 GW (2028), against SRS's 35.2 / 58.8 GW.

## 5. Site-by-site schedule (IT MW added)

| State | Site | Capacity user | Tracker MW (basis) | 2027 add (IT MW) | 2028 add (IT MW) | Why (key datapoint) |
|---|---|---|---|---|---|---|
| TX | Frontier (Shackelford) | OpenAI/ORCL | 1,400 (IT) | 500 | 600 | Fully permitted; on-site gas 2.58 GW; first delivery 1H27 |
| TX | Beacon Point (Hut 8) | Anthropic | 704 (IT) | 450 | 254 | ERCOT Base Load confirmed Dec 17; ~700 MW utility capacity to energize Q1-27; $19.6bn leases |
| TX | GW Ranch Phase 1 (Pecos) | AWS | 7,650 (gross) | 300 | 470 | Phase 1 = 1 GW, first power 1H27 (rest of 7.65 GW is 2029+) |
| TX | El Paso | Meta | 1,000 (IT) | 300 | 400 | Under construction since Oct 2025; $12.3bn secured notes |
| TX | Helios I-II (Dickens) | CRWV | 800 (gross) | 250 | 200 | 1.63 GW ERCOT Base Load confirmed Dec 17 (Helios I+II); Helios III studied |
| TX | Rockdale (Riot) | AMD/Anthropic | 700 (gross) | 200 | 200 | AI/HPC conversion under way |
| TX | IREN Childress + Sweetwater | MSFT/IREN | n/d | 350 | 450 | 3.2 GW ERCOT Base Load confirmed Dec 18; IREN FY27 capex $25-30bn, $14bn secured |
| TX | Crusoe Abilene (Microsoft) | MSFT | 900 (gross) | 150 | 400 | Cleveland Dec 9: well behind mid-2027 target |
| TX | Nexus (Anthropic) | Anthropic | 1,600 (IT) | 150 | 400 | Bridge funded; bond takeout shelved after Texas permit freeze |
| TX | Project Matador (Fermi) | IG hyperscaler | 6,000 (gross) | 150 | 300 | TensorWave terminated; 600 MW for IG hyperscaler from 2027; needs project finance by Feb-27 |
| TX | Comanche Peak (Vistra) | AWS | 1,200 (gross) | 100 | 400 | PUCT order revised Dec 7, protests Dec 9; construction started |
| TX | Milam County Stargate (SB Energy) | OpenAI | n/d | 150 | 250 | Part of 1.5 GW with Lordstown; under way |
| TX | Boca Chica AI campus | xAI/SpaceX | n/d | 250 | 250 | TCEQ air permit for ~748 MW BTM turbines |
| TX | Stargate Abilene (final 2 bldgs) | OpenAI/ORCL | 1,200 (gross) | 100 | 0 | 6 of 8 buildings (618 MW) delivered Sep; last two slip into 2027 |
| TX | Kilby (Chevron/Engine No.1) | MSFT | 2,700 (gross) | 0 | 300 | FID expected end-2026; first power 2028 |
| TX | Core Scientific Denton/Pecos/Hunt | CRWV/AMD | 557 (IT) | 210 | 135 | Batch Zero Base Load confirmed (Denton 297, Pecos 300, Hunt 431 MW gross) |
| TX | Cipher Black Pearl/Stingray/Barber Lake | AWS/Google-Fluidstack | 607 (mixed) | 270 | 130 | Rent commenced early (Black Pearl); Stingray Base Load Dec 17 |
| TX | Nscale Texas | MSFT | 240 (IT) | 120 | 0 | MSFT declined ~500 MW expansion option (Nov 2026) |
| TX | CleanSpark Sealy + Brazoria | tbd | 585 (gross) | 150 | 300 | Base Load confirmed Dec 17: Sealy mid-27, Brazoria YE27; no lease yet |
| TX | Corsicana (Riot) | tbd | 1,000 (gross) | 0 | 200 | Power yes, no AI tenant |
| TX | QTS Hall County / Compass / other | colo | n/d | 100 | 150 | Construction continued through TCEQ pause |
| TX | Bryant Ranch (Helix/Vistra) | AI lab | 486 (gross) | 0 | 200 | 486 MW bridge gas; phase 1 $2.3bn |
| TX | Thad Hill (CyrusOne) | tbd | 400 (gross) | 0 | 150 | Awaiting ERCOT |
| TX | Cipher Colchis | tbd | 1,000 (gross) | 0 | 150 | Base Load confirmed; initial power 2028 |
| TX | Studied-load / unpowered sites (Matagorda, Caspian, Selene, Merlin, Freestone, Caprock, Texas Critical, Stampede) | various | 7,460 (gross) | 0 | 0 | Batch Zero studied-load allocations slipped to Oct 8, 2027; transmission approvals Apr 2028 |
| OH | Prometheus (New Albany) | Meta | 1,000 (IT) | 400 | 200 | Partly operating; BTM generation 4Q26 |
| OH | PORTS-Pike | OpenAI/SB Energy | 8,000 (IT) | 200 | 400 | Only 800 MW AEP grid power secured; gas plant slipped to Apr 2029 |
| OH | Clarington/Massillon/Ulysses (Bitdeer, Cipher) | tbd | 951 (gross) | 150 | 200 | Energizing; AI tenants not named |
| OH | Buckeye Lake + Lordstown | colo/OpenAI | n/d | 150 | 150 | Under construction ($2.2bn); Lordstown broke ground 2025 |
| OH | Trenton (AWS), Piqua (Meta), Ashville | - | 2,900 (mixed) | 0 | 0 | Cancelled / blocked by voters or charter |
| PA | Homer City (AWS PIT100) | AWS | 4,400 (gross) | 200 | 600 | Preliminary approval 8-1 Dec 9; gas plant under construction; phased from Dec 2026 |
| PA | Project Phoenix (Shippingport) | Aligned/MSFT | 1,200 (gross) | 100 | 300 | Broke ground Sep; Bloom fuel-cell air permit |
| PA | Salem Twp (QTS) | tbd | 2,000 (gross) | 0 | 200 | 2 GW generation terms with PPL/Blackstone JV |
| PA | CoreWeave Lancaster + Great Stream | CRWV/colo | 600 (mixed) | 50 | 250 | PUC approved transmission LON |
| MI | Stargate Michigan (Saline) | OpenAI/ORCL | 1,000 (IT) | 400 | 500 | TD Cowen: ~1.4 GW, ahead of plan, first delivery 1H27 |
| MI | Switch Michigan | colo | 745 (gross) | 200 | 200 | Under construction |
| MI | Project Cannoli | Google | 1,000 (gross) | 0 | 200 | Stop-work order over drain permits (remediable) |
| MI | Dowagiac | neocloud | 340 (gross) | 20 | 30 | 20 MW phase 1 Q2 2027 |
| IN | NIPSCO-served load | AWS | 1,000 (gross) | 300 | 350 | FERC approved affiliate PPAs |
| IN | NW Indiana (NIPSCO GenCo) | MSFT | 1,100 (gross) | 100 | 250 | Power contract signed; MSFT slowing 3P |
| IN | Google Monrovia + NIPSCO | Google | 730 (gross) | 200 | 310 | Service approved / FERC PPAs |
| MS | xAI Southaven + AWS Canton/Hinds | xAI/AWS | n/d | 700 | 500 | AWS Canton Ph2 under construction; xAI Southaven power plant |
| TN | Colossus 2 (Memphis) | xAI | 1,000 (gross) | 530 | 300 | Epoch: 1,246 MW IT now, 1,776 MW by 1Q27 |
| TN | Gallatin | Meta | 300 (gross) | 100 | 50 | Operating; expanding to 12 halls |
| OK | Pryor expansion | Google | 1,200 (gross) | 300 | 300 | Expanding existing campus |
| OK | Tulsa | Meta | 1,000 (gross) | 250 | 300 | Under construction |
| AZ | Cochise (Colossus 3) | xAI | 6,000 (gross) | 300 | 600 | P&Z 7-2 Dec 9; BoS and ACC still needed; SemiAnalysis ~580 MW 4Q27, ~1.1 GW 4Q28 |
| LA | Hyperion (Richland Parish) | Meta | 5,000 (gross) | 0 | 300 | 2 GW by 2030; JV rent starts Jun 2029 |
| LA | APLD Delta Forge 1 + Hut 8 River Bend | IG hyperscaler | 545 (IT) | 300 | 245 | Leased; delivery mid-27 to 1H28 |
| AL | APLD Delta Forge 2, Columbiana, Nebius B'ham, Marvel | various | n/d | 200 | 560 | DF2 1H28; Columbiana phase 1; QTS Marvel first halls 2028 |
| MN | Becker (Sherco) | Meta | 1,000 (gross) | 300 | 300 | Under construction |
| MN | Pine Island | Google | 1,000 (gross) | 0 | 150 | Xcel approved; local opposition |
| WI | Fairwater bldg 2 | MSFT | 3,300 (gross) | 0 | 300 | Bldg 1 operating since Jun 2026; bldg 2 due 2028; expansion air permits pending |
| WI | Lighthouse (Port Washington) | OpenAI/ORCL | 902 (IT) | 100 | 300 | Grid connection unapproved after PSC reset |
| ND | Polaris Forge 1/2/3 + Center (APLD) | CRWV/IG hyperscaler | 1,330 (IT) | 325 | 300 | PF2 first 75 MW commissioned; PF3 15-yr take-or-pay |
| AR | West Memphis | Google | 1,000 (gross) | 300 | 300 | Self-built; online mid-2027 |
| GA | CleanSpark Sandersville, Core Sci. Dalton (2) | various | 400 (IT) | 265 | 135 | Under construction / contracted |
| GA | Google White Oak (Appling) | Google | n/d | 0 | 150 | $17bn campus confirmed Dec 2; DRI review |
| GA | Effingham (OpenAI) | OpenAI | 3,200 (gross) | 0 | 0 | Georgia Power deliveries 2028-32; no finance partner; zoning suit |
| NC | AWS Richmond + MSFT Catawba | AWS/MSFT | n/d | 250 | 300 | Under construction |
| VA | EdgeCore Louisa, Iron Mountain, GCDC, Devlin | colo/AWS | 1,454 (mixed) | 200 | 350 | Columbia gas lateral filed at FERC Nov 24 |
| KY | Justified (TeraWulf) | Anthropic | 401 (IT) | 100 | 300 | Fluor EPC; deliveries late 2027-2Q28 |
| KY | Muskie (TeraWulf) | Anthropic | 1,000 (gross) | 0 | 0 | KY PSC suspended service agreement to May 2027 |
| WV | Maidsville + Nscale Monarch | tbd/Anthropic | 1,472 (mixed) | 0 | 400 | Monarch paused Dec 9 pending financing; Maidsville tenant undisclosed |
| WY | Project Tembo | Google | 2,700 (gross) | 0 | 300 | Construction starts 2027; campus 2028 |
| NY | Lake Mariner (TeraWulf) | Fluidstack/Core42 | 438 (IT) | 150 | 100 | Operating and expanding |
| MO | Project Mica | Google | 700 (gross) | 0 | 200 | Service case at MO PSC |
| SC | QTS CLT1 | colo | n/d | 100 | 100 | Construction began early 2026 |
| IL | Joliet | tbd | 1,000 (gross) | 0 | 150 | Local approval upheld; tenant undisclosed |
| NM | Jupiter (Stargate NM), Los Lunas IV | OpenAI/Meta | 2,450 (gross) | 100 | 0 | Jupiter: no air permit, hearing vacated; Los Lunas IV active |
| FL | CoreWeave Growler | CRWV | 192 (IT) | 0 | 100 | Pending local approvals |

**Sites of 500 MW or more with nothing in 2027-28.** These are the "Not in 27-28" and "Shut" calls from the Dec 15 review, ~35 GW of headline capacity. Examples:

- Effingham GA, Muskie KY (KY PSC suspension to May 2027), Jupiter NM (no air permit), Helium KS and the Kansas Digital Realty site.
- Texas studied-load sites (Matagorda, Caspian, Selene, Caprock).
- Piqua, Ashville and Trenton OH; PW Digital Gateway VA (rezoning voided).
- Hazleton, Carlisle and Scrubgrass PA; Eco TIP NC; Red Clay AL; Cartersville GA; Richardson IL; Spade MO; Frisco Road and Open Sky OK; Janesville WI; Pronghorn WY.

## 6. What would change my view

- **Upside:**
  - The PUCT resumes energizations broadly in 1Q27, or ERCOT pulls the studied-load timeline forward. Each 1 GW of Texas is ~$44bn of capex.
  - Cochise approvals land in 1Q27, and xAI shows a second large site.
  - Microsoft resumes third-party signing.
  - Google guides 2027 above $340bn in February.
- **Downside:**
  - OpenAI funding. It backs Stargate Michigan, Shackelford, Port Washington and PORTS-Pike through Oracle and SoftBank.
  - Oracle credit (CDS ~385bp).
  - Neocloud project finance: Monarch is paused, and Fermi needs project financing by Feb 2027.
  - Local politics: Mandan ND voter ban (Dec 15), Ashville OH referendum, KY PSC suspension, Texas moratorium pledge.
- **Next checkpoints:**
  - 4Q26 earnings (late Jan to early Feb): first 2027 guides from Google, Meta and Amazon; Microsoft's H2 FY27 commentary.
  - 1Q27 PUCT and ERCOT energization decisions.
  - Cochise Board of Supervisors and Arizona Corporation Commission votes.
  - KY PSC hearing on Muskie, Apr 27, 2027.

## Sources

- Company guidance quotes and dates (MSFT Q1 FY27 Oct 28; AMZN 2Q26 Jul 30 and 3Q26 Oct 29; GOOGL 3Q26 Oct 28; META 2Q26 Jul 29 and 3Q26 Oct 21; ORCL Investor Day Oct 28 and F2Q27 Dec 14; SPCX 3Q26 Oct 20; CRWV 3Q26 Nov 10; NBIS 3Q26 Nov 12): stored in Rebecca's AI Industry Model, `data/hyperscalers.json`, as of Dec 14.
- SRS estimates: Supabase `ai_model_estimates` (model version `ai_industry_model:2026-12-07`), tabs `datacenters` and `dcai`.
- Consensus: Visible Alpha (via the AI Industry Model). CFO is derived from FactSet consensus FCF + capex (Dec 15 review).
- Broker and SemiAnalysis capex: the AI Industry Model's broker tables (SemiAnalysis MSFT $222bn, AMZN $321bn, GOOGL $323bn, META $251bn for 2027; Morgan Stanley SPCX $236bn / $240bn).
- Sites: Supabase `dc_capacity_projects` and `dc_capacity_events` (191 projects), plus the calls in the Dec 15 review.
- ERCOT and Texas: Supabase `research_evidence`:
  - ERCOT Data Center Report and Batch Zero Verification, Dec 10 ([ERCOT release](https://www.ercot.com/news/release/12102026-ercot-publishes-data)).
  - ERCOT General Counsel to the PUCT, Dec 3 (via Blockspace).
  - SemiAnalysis Energy Model, Dec 10 and Dec 17.
  - Citi on Batch Zero, Dec 14; TD Cowen on transmission use; Jefferies on the TCEQ freeze, Nov 5.
  - Company releases on base-load status (Hut 8, Galaxy, Cipher, CleanSpark, Dec 17; IREN, Dec 18).
- PJM: [PJM 2028/29 auction release, Jul 14, 2026](https://www.pjm.com/-/media/DotCom/about-pjm/newsroom/2026-releases/20260714-pjm-capacity-auction-procures-138318-mw-of-generation-resources.pdf). PJM Board on the 2029/30 load forecast, Nov 25 (research_evidence). The 2029/30 auction (Dec 9-15) results were not yet found.
- Dominion: [DCD, 54.9 GW pipeline, 12.2 GW under ESAs](https://datacenterdynamics.com/en/news/dominion-energy-reports-549gw-of-data-center-demand-in-various-stages-of-contracting) and [Baxtel](https://baxtel.com/news/dominion-energy-reports-54-9gw-data-center-pipeline-up-13-since-december).
