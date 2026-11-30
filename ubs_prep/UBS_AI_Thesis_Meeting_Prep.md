# UBS Global Technology & AI Conference — AI Thesis Meeting Prep
*Scottsdale, Dec 1–3, 2026. Prepared 2026-11-30.*

**Sources:** company transcripts and filings from Quartr via SRS `srs_documents` (calls through Nov 24, 2026), Bobby's Notion thesis pages, and, for Zhipu only, AlphaSense broker and press items (labelled as such). "Not addressed" means management has not spoken to the point in the documents reviewed.

**Tags:** T1 = token demand / frontier ARR · T2 = intelligence per $ / cost to serve · T3 = US infrastructure, China, BIS, RASA · T4 = deposits vs RPO · FIN = circular financing · REPRICE = compute repricing · '28 = 2028 growth · AGENT = agentic CPU demand

---

## What changes in the AI thesis

**Out-of-date figures to update in the AI Industry Thesis page (Tenet 4):**

| Company | Thesis says | Latest disclosed |
|---|---|---|
| COHR | ~$70M contract liabilities | **$333M** at 9/30/26 (from ~$63M at 6/30). Mgmt: "Almost every LTA that we've signed" includes a prepayment or NRE |
| MU | ~$100bn RPO, $22bn deposits ($18bn cash) | RPO **~$150B**; customer commitments **$32B**; cash deposits on balance sheet **$12.7B** |
| DELL | $51.3bn AI backlog, no prepays | AI backlog **$132.3B** (verified, Q3 FY27 call 11/24); still no prepayment disclosure |
| CRWV | $99.4bn take-or-pay backlog | Backlog **~$133B**; prepayments on **70%** of deals this year; but **$1.9bn** of deferred revenue reclassified "as contracts became cancellable" |
| NBIS | Deferred revenue +$3.2bn in a quarter | **+$3,434.0M** in Q3; >90% of Q3 TCV carried a prepayment |
| INTC | Notion logs "$1.2B YTD prepayments received" | 10-Q shows the $1.2bn was paid **by Intel to suppliers**. Customer deposits are the separate $1.7bn |

**Cross-company themes:**
- **The deposits test splits the supply chain.** Customer cash is growing at the core: MU, COHR, NBIS and CRWV (70% of deals). Little or no customer cash at AAOI (the LTA came with "no commitment of capital"), CRDO (zero; Credo itself is funding supplier deposits), DELL (undisclosed, called "non-cancelable") and LRCX (down payments at a 4-year low). NVDA has $390bn of purchase commitments against $2.8bn of customer advances.
- **REPRICE is happening now, which is bullish near-term.** NVDA: Hopper "recontracted at up to twice their original price… B300 rates have risen more than 60%". CRWV: +25% in July, then another +10%; Ampere/Hopper +30-50% q/q. NBIS: >$25M/MW. Zhipu raised API prices ~101%. This supports compute demand, but it raises lab costs, which is the repricing risk in your bear case.
- **AGENT is confirmed across the board.** NVDA: agentic is "~80% of tokens" and CPU revenue will "more than double in FY28". AMD: server revenue to "double year over year in 2027"; CPU:GPU at "1:1… going to continue to grow". INTC: CPU supply constrained "throughout 2027 and into 2028". DELL: traditional servers +235%. TSMC: allocating to balance "the CPU, GPU, XPU ratio".
- **'28 is where every company hedges.** No 2028 numbers from LRCX ("not going to put my neck out"), MSFT, DELL or AMD. COHR is the exception: "we don't see any big oversupply situation into 2028". CRWV: "not sold out through 2028". Goldman models 2028 DRAM prices -19% (Notion).
- **T3: no company has quantified the BIS remote-access rule or RASA.** NVDA is "still going to spend some time studying those". Use these meetings to get numbers.
- **FIN: new circularity examples.** TSMC authorised up to **$500M** in OpenAI preferred, alongside a $500M Anthropic placement (6-K, 11/10). NVDA's OpenAI support is now $118bn of guarantees, including $105bn of credit support for PORTS-Pike (~4.25GW). AMD/OpenAI/Meta warrants: none vested, $4.5bn of contra-revenue unrecognised. Amazon warrant at AAOI.

---

# YOUR MEETINGS

## FROG — JFrog · Tue Dec 1, 2:15–2:45pm MT · CFO Ed Grabscheid (with Poojan)
*Poojan's prep page: "UBS Conf – JFrog (FROG) – Group Prep" (Notion, 11/23). There is no FROG thesis page.*

1. **[T1] Do artifact/binary volumes track AI coding volume?**
   Said: CEO: "the tsunami of binaries… has materialized and is now accelerating." No volume figure: "We are not yet ready to disclose the breakdown." (Q3 call 11/5)
2. **Is AI-generated code lifting cloud consumption?**
   Said: Cloud revenue was $101.5M, +60% (57% of revenue), with strong usage above minimum commitments. But "any usage above contractual annual commitments is excluded from our guidance." FY cloud growth guide is 52–54%. (Q3 call)
3. **Is the AI model registry/catalog being adopted for model governance?**
   Said: No metrics. Artifactory is expanding "to become your MCP Registry, your skill registry." (Q3 call)
4. **Could labs or GitHub own the software supply chain?**
   Said: Anthropic and OpenAI are "honored customers… complementary." "If OpenAI and Anthropic would like to build a JFrog, they can… But why should they?" GitHub not addressed. (Q3 call; swampUP 9/2)
5. **Advanced Security attach on AI-generated code?**
   Said: Grabscheid: 80% of new $1M+ customers and 40% of new lands came with security. Security KPIs promised at year-end. (swampUP)
6. **Does pricing hold up if developer headcount shrinks?**
   Said: Grabscheid: "we actually generate revenue off of data consumption and servers. The only thing that we do on a per seat… is security." Also: "There will be some type of pricing change." (Canaccord 8/12; swampUP)
7. **Customers' 2027 developer headcount plans?**
   Said: Not addressed. Closest is a reference to customers' "reduction of headcount or shifts in the way that they manage expenses." (Canaccord)
8. **[T3] Governance of Chinese open-source models; impact of a US ban?**
   Said: Not addressed. Curation can screen open-source models. (Canaccord)
9. **Gross margin as cloud mix rises?**
   Said: 83.6% (vs 83.9%), "stable… even as the cloud became an increasingly larger share." FY guide 83–83.5%. (Q3 call)
10. **Are AI budgets crowding out other software spend?**
    Said: Grabscheid: "budgets are shifting in order to support AI spend. So they're offsetting it with other areas." He expects "less… forgiveness and overspend of those budgets in 2027." (Canaccord)

**Push on:** Beats rely on overage above commitments, yet the CFO himself expects less overspend in 2027. Ask for any quantified AI-artifact volume.

---

## AXON — Wed Dec 2, 12:55–1:25pm MT · IR (Erik Lapinski, Missy Kettelkamp) (with Rebecca)
*Bobby's Notion: AXON Thesis – Revised.*

1. **[T1] How fast is token spend growing?**
   Said: Not addressed. AI products "have already passed $100 million in annual recurring revenue." AI technology license costs rose $4.7M in Q3 SG&A and $12.4M in 9M R&D. (Q3 call 11/5; 10-Q)
2. **[T2] Which models do you use, and how has cost to serve trended?**
   Said: Not addressed. Software gross margin is "above 80%" and software & services is "75-ish percent." (RBC 11/18)
3. **AI Era booking pipeline after >$750M in year one?**
   Said: The ~$750M figure is from the Q4'25 call (Notion). AI Era grew "almost 700%" in Q2. Newer-product bookings are >$1B YTD and "could see that number double in Q4." (Q2 call 8/5; Q3 call)
4. **Adoption of the $550/month tier?**
   Said: The top OSP will include AI Era at $550/month vs a ~$150 average (TD Cowen meeting 11/24, Notion). Bagley: "much more important that we become their AI provider… than… take price day one." (GS 9/8)
5. **Frontier-lab disruption risk?**
   Said: Not addressed directly. Isner on translators: "we are so far beyond that." (Q3 call)
6. **Government budget exposure?**
   Said: "federal procurement move a bit slower around funding and election cycles." Axon is "1%-5% of the police budget." (Q3 call; GS)
7. **Data sovereignty constraints on model choice?**
   Said: Not addressed (nothing on CJIS, FedRAMP or model choice).
8. **Agentic use cases (911, translation)?**
   Said: 911 "ARR has doubled… this year," and translation is "really popular." Draft One is slowed because "we have to get the prosecutors to sign off." (Q3 call; RBC)
9. **Drones and robotics?**
   Said: A further $1.2B into Skydio (37% stake). About $130M of revenue and $200M of Dedrone bookings slipped. Smith: "millions, maybe tens of millions of autonomous drones." (Q3 call; RBC)
10. **Customer ROI evidence?**
    Said: Draft One "can save officers up to four hours a week." With Prepared, calls agents had to handle "went down by 33%." (GS)

**Push on:** No disclosure on AI cost to serve or the models behind the products. Q3 normalized bookings were +20%+ vs >30% expected (Notion).

---

## COHR — Coherent · Wed Dec 2, 1:35–2:05pm MT · CTO Julie Sheridan Eng, SVP IR Paul Silverstein (with Rebecca)
*Note: COHR ends at 2:05pm and your flight from PHX leaves at 3:05pm.*

1. **[T4] Book-to-bill vs contract liabilities: why so little cash, and what are the cancellation terms?**
   Said: Contract liabilities are now **$333M** ($172M current, $161M non-current), up from ~$63M, adding $269.3M to operating cash flow. "Almost every LTA that we've signed" includes a prepayment or NRE so customers "have skin in the game." "Calendar 2027 is basically booked out," and customers are booking CY28. LTAs carry "minimum demand guarantees… take-or-pay agreements." Cancellation terms not addressed. (Q1 FY27 call and 10-Q 11/4; Q4 call 8/12)
2. **InP 6-inch capacity and LTAs?**
   Said: Internal InP capacity doubled y/y, a quarter early, and will "more than double again" by end-CY27. Zurich 6-inch starts 1H CY27, with yields above 3-inch. InP is "our primary constraint." A new PhotonLink LTA is worth ~**$20B over five years**, ramping early CY28. (Q1 call; Q4 call)
3. **1.6T ramp and pricing?**
   Said: The ramp is "even faster than what we thought, say, three months ago." Data center revenue was +17% q/q and +85% y/y. No volume or price given; only "pricing optimization." (Q4 call; Q1 call)
4. **CPO / OCS timing for scale-up?**
   Said: CPO scale-out ramps in the Dec-2026 quarter, scale-up CPO/NPO in 2H CY27, and chip-to-chip in "2029, 2030." PhotonLink revenue should exceed $100M in the Mar-qtr and reach $250M a quarter before end-CY27. Content is ~$15,000 per 100T chip. OCS TAM is "at least $4 billion by 2030." (Q1 call; ECOC 9/21)
5. **[T3] Share vs Innolight/Eoptolink; China risk?**
   Said: Share not addressed. Called restrictions on Chinese transceiver imports "speculative," but said COHR "would certainly" benefit. China revenue was $305.1M (vs $177.7M). Shipments to Huawei stopped pending a BIS inquiry. (Q4 call; 10-Q)
6. **['28] Is datacom growth sustainable into 2028?**
   Said: "No signs of attenuation in demand… we don't see any big oversupply situation into 2028." Targets: first $3B quarter by end-FY27, first $4B quarter in FY28, FY27 pro forma growth >60%. (Q1 call)
7. **Customer concentration?**
   Said: No 10% customer disclosed. The 10-Q says the NVIDIA capacity agreement "could affect revenue concentration."
8. **[AGENT] Is agentic AI driving front-end networking demand?**
   Said: Not addressed. Pluggables stay "dominant for scale-out over coming years." (Q1 call)
9. **Materials / SiC strategy?**
   Said: Strategy not addressed. The SiC LLC is ~75% owned (Denso and MELCO ~12.5% each) and holds $581M of restricted cash. (10-Q)
10. **Gross margin path?**
    Said: 40.6% in Q1, Q2 guided 40–42%, first >45% quarter before end-CY28 ("a stop along the way"). Drivers: new products and 6-inch InP, then pricing, then cost. (Q1 call)

**Push on:** $333M is real but small against a CY27 that is "booked out". Ask how much of the backlog is take-or-pay and what the cancellation economics are. Ask about share vs Chinese vendors, which management has not discussed.

---

## AMD · UBS confirmed, time TBC
1. **[AGENT] Agentic server CPU demand; supply at TSMC?**
   Said: Agentic AI is "creating a substantial increase in CPU demand." Server revenue expected to "double year over year in 2027" (prior >70%). "Demand is higher than supply"; wafers, substrates, packaging and memory are secured. (Q3 call 11/3)
2. **[T4] What is firm in the 12GW warrant-based LTAs; any cash?**
   Said: Warrants to OpenAI and Meta for up to 160M shares each. No cash down disclosed. (Q3 10-Q) Notion: OpenAI is binding on the first 1GW of 6GW; the CFO cited $15–20bn per GW net of contra-revenue.
3. **[FIN] Why warrants? What if OpenAI under-delivers?**
   Said: Rationale not addressed. Vesting requires purchase milestones, stock-price targets and technical/commercial conditions; none vested at Q3. $4.5bn of unrecognised contra-revenue, and a $1.2bn non-cash remeasurement charge in Q3. (10-Q; Q3 call)
4. **MI450/Helios ramp; customers beyond OpenAI?**
   Said: MI455X shipped in volume in Q3. Anthropic, Meta, Microsoft, OpenAI and Oracle brought Helios online. "Big step-up in Q4," when DC AI should pass server CPU. (Q3 call)
5. **[T2] Memory capacity for KV-cache inference; TCO vs NVDA?**
   Said: MI455X "leads in compute FLOPS, memory capacity"; "extremely good" on TCO. KV cache not addressed. (Q3 call)
6. **[REPRICE] HBM cost impact on GPU gross margin?**
   Said: "Working with our customers to ensure that those costs are shared." Q4 gross margin ~55% (Q3 56%). On 2027: "I actually do not have that visibility." (Q3 call)
7. **[AGENT] CPU:GPU ratios in agentic deployments?**
   Said: "Today… 1:1 sort of ratio, and it's going to continue to grow" (originally 1:4). (GS 9/11)
8. **['28] Visibility for 2027–28?**
   Said: 2027 revenue growth ">80%"; DC CPU to "about double"; DC AI "significantly more than double." Nothing on 2028. (Q3 call)
9. **[T3] China / MI308 exposure?**
   Said: Not on the call. 10-Q: some MI308 licenses granted, a 25% import tariff on MI325, "no assurance" on future licenses.
10. **Rack-scale execution (ZT)?**
    Said: ZT manufacturing sold to Sanmina, and AMD does not sell completed Helios systems. It has third-party component purchase commitments, and inventory rose ~$3bn to $11.5bn. (10-Q; Q3 call)

**Push on:** Nothing firm is disclosed beyond 1GW, inventory is up $3bn, and management has no 2027 gross-margin visibility.

---

## MSFT · UBS confirmed, time TBC
1. **[T1] OpenAI's share of Azure AI; is OpenAI moving to other clouds?**
   Said: Share not disclosed. OpenAI revenue (incl. rev-share) was $10.0bn in Q1 FY27. Commercial RPO is **$677bn** (+73%); the prior quarter's RPO was +25% ex-OpenAI. Other clouds not addressed. (10-Q 10/28; Q4 call 7/29)
2. **Capacity constraints; Fairwater 3.3GW late '27?**
   Said: "Demand continues to exceed available supply," with some supply shifting into H2. Fairwater not addressed. (Q1 call)
3. **[ROI] How do you measure AI capex returns, and what would slow spend?**
   Said: No metric. Each dollar "has the potential to support more revenue and higher returns." Q2 capex >$50bn; calendar-year ~**$170bn**. Slowdown triggers not addressed. (Q1 call)
4. **Copilot adoption and ROI?**
   Said: No seat update; the last disclosure was >30M paid seats. Daily users up nearly 50% q/q. Hood flagged "weaker sales execution" in E3. (Q1 call)
5. **[T2] Models-as-a-service growth and margins?**
   Said: Foundry revenue more than tripled; open-source model revenue up **10x**. Token pricing was "higher… than we expected." Cloud gross margin 66%. (Q1 call)
6. **[FIN] Why lease from neoclouds; what share is leased?**
   Said: Share not disclosed. "Some 3P GPU-as-a-service contracts… delayed to H2." IR called neoclouds a "release valve" (IR callback 11/18, Notion). (Q1 call)
7. **[FIN] Off-balance-sheet / lease commitments?**
   Said: **$364.6bn** of leases not yet commenced (FY27–FY34); finance lease liabilities $71.0bn. (10-Q)
8. **[T1] Inference token growth?**
   Said: Not addressed directly. Foundry customers above 1T annualised tokens are up 4x. (Q4 call)
9. **Maia?**
   Said: Maia 200 delivers up to 1.7x tokens/watt; Maia 300 targets +40% vs GPUs. No timeline. (Q1 call; Ignite 11/17)
10. **[T3] Chinese tenants / RASA?**
    Said: Not addressed; generic export-control risk language only. (10-Q)

**Push on:** OpenAI's share of the $677bn RPO, and the $364.6bn of leases not yet commenced against "release valve" neocloud capacity.

---

## NVDA · UBS confirmed, time TBC
1. **[T1] How much demand traces to OpenAI/Anthropic; 2028 visibility?**
   Said: "major frontier labs [to] contribute approximately 15% of our data center revenue this year" (no split by lab). FY28 growth "approximately 75%… up from 70%." Cloud backlog "$2.5 trillion, up from $2 trillion." Agentic demand is "moving to the 2028 as well." (Q3 FY27 call 11/17)
2. **[FIN] OpenAI backstop: amounts, terms, why?**
   Said: Total guarantees **$118bn**, including "$105 billion in credit support" for PORTS-Pike (~4.25GW, 20-year leases to OpenAI, exclusive to NVIDIA), plus an option on ~3.8GW more. First phase FY2029. The guarantee lapses on a build delay or once OpenAI reaches a satisfactory credit rating. Partners "are instrumental in financing the build-out." The $250bn/$100bn figures not addressed. (Q3 call; Q2 10-Q) Notion: WSJ (8/14) reported the backstop cut to about half of 10GW.
3. **[T4] Customer cash for Rubin vs purchase commitments?**
   Said: Purchase commitments "$390 billion" (Q2: $279bn). Customer advances balance $2.8bn (Q2 10-Q). The 10-Q also discloses extended payment terms of 90 days to 1 year for IG customers. Rubin deposits not addressed.
4. **[T3] Chinese tenants; BIS/RASA; the ≥51% rule?**
   Said: Q3 Hopper sales to China were $2.4bn; now "no longer shipping," with none in guidance. On the new rules: "we are still going to spend some time studying those." RASA appears only as a risk factor. (Q3 call)
5. **[REPRICE] Rubin pricing and gross margin with HBM inflation?**
   Said: Rubin "about $40,000" vs Blackwell "about $25,000" (GS 9/10). Q4 gross margin 71–72%, "the bottom," rising to 72–73% in FY28. "We've secured memory." (Q3 call)
6. **[T2] Efficiency vs volume?**
   Said: Vera Rubin delivers "10x more tokens per watt over GB300." Token prices down "nearly 60% since May"; OpenRouter volume up "35x year-over-year." (Q3 call)
7. **[REPRICE] Are labs paying more per GW?**
   Said: "Hopper GPUs have recontracted at up to twice their original price… B300 rates have risen more than 60%." A 1GW data center is "probably like $60 billion" and earns ~$50bn a year in revenue. (Q3 call; GS)
8. **[AGENT] Vera CPU attach vs GPU inference?**
   Said: CPU demand is "far outstripping supply"; CPU revenue to "more than double in fiscal year 2028." Agentic is "approximately 80% of tokens." Vera adopted by CoreWeave, Meta, Nscale and OpenAI. (Q3 call)
9. **TPU/Trainium share?**
   Said: Not addressed by name. "Our share of Anthropic is growing very quickly"; general-purpose beats specialised. (GS) Notion: UBS sees NVDA at 49% of CoWoS in 2027E.
10. **['28 / FIN] 2028 GW with secured power; is the compute multiplier real?**
    Said: Australia "2 GW… by end of calendar 2027"; Feynman in 2028. Compute multiplier not addressed; closest is "moving NVIDIA Compute from technology to an investable asset." (Q3 call; GS)

**Push on:** $390bn of commitments vs $2.8bn of customer advances, and no quantification of the BIS rule. Who carries the PORTS-Pike risk if OpenAI's credit doesn't improve?

---

## CRDO — Credo · CRDO Q2 FY27 callback Wed Dec 2, 9:30am MT (dial-in, with Rebecca)
1. **ZeroFlap volumes: path from ~100k units?**
   Said: "By the end of this fiscal year, we will be producing hundreds of thousands of units per month," then "double and then even triple by the end of fiscal year 2028." Management did not say "millions." (GS 9/10)
2. **$600M FY27 optical; optical share?**
   Said: "More than $600 million of optical revenue in fiscal 2027," with ZF, SiPho PICs and optical DSPs each >$100M. FY27 growth >85% on a >$1.3B base. AECs "remain our largest business." (Q1 call 9/1)
3. **Meta all-optical without ZF: a pattern?**
   Said: Not addressed; "it's going to be heterogeneous." Notion: Meta did not proceed after the 2nd-stage evaluation (4/14), and SemiAnalysis cut Meta 1.6T AEC from $610M to $25M.
4. **AEC longevity vs CPO?**
   Said: "For short connections where copper can be used, the debate is over." "Playing a role in a big way in scale-up." NPO wins ramp in FY28. (GS; Q1 call)
5. **[T1] xAI 2027 ramp?**
   Said: Not addressed. Notion: xAI fell from 39% to 28% of revenue (F3Q26 to F1Q27).
6. **Trainium 3 ramp and AEC share?**
   Said: Not addressed. End customers were 33/28/13/10% of revenue. (10-Q)
7. **[T4] LTAs / prepayments?**
   Said: None; RPO is only **$4.2M**. Credo has paid **$88.4M** of supplier capacity deposits, owes $102.4M more in FY27, and has $222.2M of purchase commitments. "We're the ones making commitments to our supply chain partners." (10-Q; Evercore 6/4)
8. **Content per GW with Rubin?**
   Said: Not addressed. OmniConnect is worth "thousands of dollars of Credo content per GPU" from FY28. A straight doubling at 1.6T is "probably a little too aggressive." (Q1 call; Evercore)
9. **Gross margin as optics grows?**
   Said: 68% in Q1, Q2 guided 67–69%. FY27 "broadly consistent," and optics have "a very similar gross margin profile." (Q1 call)
10. **['28] FY28 visibility?**
    Said: Q2 ~+11% q/q, then "call it 20% into Q3, 30% into Q4." "A billion-dollar quarter is within our sights within early fiscal 2028." (GS)

**Push on:** Management is silent on Meta, xAI 2027 and Trainium 3. Customer cash flows the wrong way for your thesis: Credo is funding supplier deposits with zero customer prepays.

---

# OTHER COMPANIES (team meetings / not on your calendar)

## TSMC (2330)
1. **[T1] Share of 2027 allocation tracing to OpenAI/Anthropic?**
   Said: Not addressed; "all the AI players are working with TSMC." Separately, a board resolution authorised up to $500M in OpenAI preferred, alongside a $500M Anthropic placement. (3Q26 call 10/15; 6-K 11/10, Notion)
2. **[T4] Prepayments / contract liabilities?**
   Said: Not addressed. The 6-K shows no such line.
3. **['28] AI growth in the 2028 plan; what would slow CoWoS?**
   Said: The "mid to high 50s" 2024–29 AI accelerator CAGR "probably will be higher." Demand still exceeds supply. No CoWoS figures. (3Q26 call)
4. **[T2] Efficiency vs wafer demand?**
   Said: More efficient open models "result in more and more demand for leading-edge silicon." (3Q26 call)
5. **[AGENT] Agentic CPU demand?**
   Said: "demand from agentic AI CPUs continue to increase." Wafers allocated to balance "the CPU, GPU, XPU ratio." (3Q26; 2Q26)
6. **ASIC vs GPU mix; pricing power?**
   Said: No mix. "CoWoS is still the number one choice"; "no ceiling for TSMC's profitability." (2Q26; 3Q26)
7. **[REPRICE] 2027 price increases?**
   Said: No figure; pricing is "very strategic." Overseas margin dilution ~2%, widening to 3–4%. Nikkei (7/21) reported +5–10% base pricing plus 15–20% on HPC. (3Q26; Notion)
8. **[T3] China / BIS order changes?**
   Said: Not addressed (both calls predate the rule). China was 5% of 3Q26 revenue vs 8% a year earlier. (6-K)
9. **[FIN] Credit risk on financing-dependent customers?**
   Said: "TSMC don't do this kind of financial arrangement"; concentration is "not our concern." (2Q26)
10. **Binding constraint?**
    Said: Packaging is "so tight that now it's limiting my customers' growth." "Tool price inflation is real." N2 capacity to "more than double in 2027." (2Q26; 3Q26)

**Push on:** The OpenAI and Anthropic equity stakes look like circularity at the foundry level. No prepayment or BIS disclosure.

## MU
1. **[T4] Deposit trend; terms if prices fall?**
   Said: Customer commitments **$32B**, "the vast majority of which are cash deposits." Cash deposits on the balance sheet **$12.7B** ($12.3B received in FQ4), returned "towards the latter half of each agreement's term" if minimums are met. Falling-price terms not addressed. (FQ4 call 9/30)
2. **[T4] Is the RPO fixed-price?**
   Said: RPO **~$150B**; every SCA is take-or-pay. Only SCAs with a pricing framework (fixed, or floor and ceiling) are counted, so it is "inherently conservative." About 1/4 of SCA revenue reprices at market. (FQ4 call)
3. **1H27 pricing?**
   Said: "A more moderate rate of price increases"; FQ1 is the FY27 gross-margin floor. 2027 is "75%… sold out." (FQ4; CEO 11/18)
4. **HBM4?**
   Said: The "vast majority" of CY27 HBM supply is contracted "with significant price increases." Share expected around Micron's DRAM share. (FQ4; post-call)
5. **[T2] Memory per token / KV cache?**
   Said: No metric. "AI context memory storage used for KV cache offload" is widening the SSD market. (FQ4; webinar 10/21)
6. **[AGENT] Server DRAM?**
   Said: Server units "high teens" growth in CY26 and CY27. Agentic workloads run on CPUs with large LP/DDR/SSD attach. (FQ4; post-call)
7. **['28] Greenfield timing?**
   Said: ID1 mid-CY27, ID2 late CY28, Japan late CY28, NY CY30. "2027 and 2028 will be even tighter than 2026." (FQ4; CEO 11/18)
8. **CXMT?**
   Said: Not named; Micron is "at least two nodes ahead of the China competition." (post-call)
9. **PC/phone demand destruction?**
   Said: Revenue is growing "despite potential double-digit overall unit declines." (FQ4)
10. **Deferral or cancellation risk?**
    Said: "We do not see customers being able to get out of it." (CEO 11/18)

**Push on:** What happens to deposits if price falls (Goldman models 2028 DRAM prices -19%, Notion)?

## LRCX
1. **[T4] Why are down payments at a 4-year low?**
   Said: They fell ~$300M to "the lowest level we've seen in nearly 4 years." They came "from smaller customers… in the China region," and "we don't need down payments." They fell again in the September quarter. Deferred revenue $2.66B. (F3Q26 4/22; F1Q27 10/21)
2. **['28] WFE outlook?**
   Said: 2027 WFE ">$200 billion," ~+30%, "led by DRAM." No 2028 figure, though Lam has "customer visibility extending through 2028." (F1Q27; AGM 11/3)
3. **Memory capacity vs migration?**
   Said: DRAM spending is "focused on technology additions and upgrades." The $40B NAND conversion finishes "by the end of next year." (F1Q27; GS 9/10)
4. **Lead times and oversupply?**
   Said: Lead times "stretching out a little bit." "Fundamentally sold out"; oversupply is "pretty far in the back." On 2028: "not going to put my neck out." (GS; Citi 9/9)
5. **Slot prepayments?**
   Said: Not addressed.
6. **What would cut memory capex?**
   Said: Not addressed. DRAM de-speccing is "short-term noise." (Citi)
7. **NAND?**
   Said: "Conversion driven"; new capacity "maybe like second half of 2028 and beyond." (Citi)
8. **HBM / packaging tools?**
   Said: Advanced packaging "growing north of 70% this year"; Aether ramping in HBM high-volume manufacturing. (Citi; F1Q27)
9. **[T3] China?**
   Said: 35% of September-quarter revenue, guided "significantly lower." There is "a set of customers… we cannot sell to any longer." (10-Q; F1Q27)
10. **Geography?**
    Said: Korea 20%, Taiwan 18%, Japan 9%, US 8%. Investing in "all the new US fab locations." (10-Q; GS)

## INTC
1. **[T4] The $1.7bn deposits?**
   Said: Customers paid $1.7bn under Q1'26 long-term arrangements (cash in Q2), unnamed; $1.2bn sits in long-term liabilities. **Correction:** the separate $1.2bn of prepayments was paid **by Intel to suppliers**. (10-Q 10/29)
2. **[AGENT] Agentic vs refresh demand?**
   Said: "Demand for 2027 is significant, especially in CPU dense agentic rack scale." Server units ">30% in both 2026 and 2027," supply-limited. (Q3 call)
3. **[AGENT] CPU:GPU ratio?**
   Said: Moving "in the direction of CPUs… a four to six increase in CPU requirements." Constrained "throughout 2027 and into 2028." (DB 8/26; Q3 call)
4. **Pricing / supply?**
   Said: Server ASP +54% on volume +10%, mostly mix. Substrate shortage and Intel 3 constraints. The Fab 28 accident costs ~$300M of Q4 revenue. (10-Q; Q3 call)
5. **[T4] EMIB customers putting cash down?**
   Said: "Couple of customer ready to announce in next two quarter," worth "multiple U.S. billion dollars per customer per year" from 2H27. No prepayments. Notion: Microsoft is the first EMIB customer.
6. **14A money down?**
   Said: "We will not disclose customer details." 0.9 PDK shipped; production 2028.
7. **Memory inflation on units?**
   Said: PC TAM -~12% in 2026 and -~10% in 2027; Q4 CCG down >20% q/q.
8. **[T3] Government / China?**
   Said: Not addressed on the call. 10-Q: 132M escrowed shares, $13.7bn derivative liability.
9. **[FIN] Capex funding?**
   Said: $23bn equity offering (Aug '26); NVDA $5.0bn and SoftBank $2.0bn (2025); Brookfield $5.0bn; Apollo Ireland buyout $14.2bn; CHIPS $1.9bn. 2026 capex $20bn; FCF unlikely positive in 2027.
10. **['28] Rollover risk?**
    Said: Not addressed. "Fierce competition… every fabless company race[s]" into CPUs.

## CRWV — CoreWeave (team meeting; moved to Tue 1:35pm)
1. **[T4] Backlog mix, credit, prepaid?**
   Said: Backlog ~**$133bn** (+138% y/y); RPO $132.3bn, 36% within 24 months. >75% of committed capex through 2027 is tied to IG/enterprise customers. Prepayments on **70%** of deals this year, ~$9bn expected in the next 3 months. Deferred revenue $10.0bn. **$1.9bn** reclassified to customer liabilities "as contracts became cancellable." (Q3 call 11/10; 10-Q)
2. **[FIN] SPVs and cost of debt?**
   Said: $17.6bn of DDTLs at 225–550bp over SOFR. Weighted average cost of debt 7.9% (-250bp); next IG DDTL ~7–7.5%. Will "not use the unsecured debt market… at current yields."
3. **[REPRICE] Pricing vs 2025?**
   Said: +~25% across SKUs in July, then another +10%. New 4–5 year deals at $20–25M/MW; short-term deals >$40M/MW.
4. **OpenAI protection?**
   Said: Not addressed. Customer B 30% of Q3 revenue, Customer A 24%. 10-Q: OpenAI commitment up to ~$6.5bn, Meta ~$21.0bn.
5. **Delivery and penalties?**
   Said: "No material risks to our 2027 deliveries." 453MW undelivered at one leased site (2026–28).
6. **[FIN] H100 re-lease vs 6-year depreciation?**
   Said: Ampere/Hopper pricing +30–50% q/q. ~130k GPUs roll off in 2027 and 170k in 2028, worth ~$4bn annualised at current pricing. 6-year life "might end up being conservative" (JPM 5/19, Notion).
7. **[T3] Chinese tenants / RASA?** Said: Not addressed.
8. **[T1] Inference mix?** Said: No split; managed inference has >$250M of booked ARR.
9. **[FIN] NVDA circularity?** Said: NVDA bought $2.0bn of stock at $87.20 (Jan '26); backstop $6.3bn through Apr-2032 (Notion).
10. **['28] Uncontracted 2028?** Said: "Largely sold out through 2027… not sold out through 2028." 4.6GW of contracted power, committed "in advance of securing customer contracts."

## NBIS — Nebius (team meeting, Wednesday)
1. **[T4] Deferred revenue jump?**
   Said: **+$3,434.0M** in Q3, to ~$9.4bn. >90% of Q3 TCV carried a prepayment, covering ">100% of the capital needed." Microsoft can terminate after a grace period, with the upfront payment refunded less liquidated damages (20-F, Notion). (Q3 call/6-K 11/12)
2. **MSFT / Meta?**
   Said: Both "can be used for further asset-backed financing." The CEO called them "not our core business." Notion: MSFT up to $17.39bn with 40% upfront; Meta's second contract up to ~$27bn, starting 1H27.
3. **[FIN] Funding?**
   Said: $5.75bn of converts, ~$1.0bn ATM at $229.1, a $775M ABS at SOFR+250. 75–85% of 2027 capex to be funded by prepayments and ABS.
4. **[REPRICE] Pricing / margins?**
   Said: Q3 deals >$25M/MW (from $20–25M). Adjusted EBITDA margin 47.5%, including ~$325M of non-recurring revenue; FY guide ~40%.
5. **['28] Power?**
   Said: 5GW contracted by year-end; 2027 capex "sized for more than a gigawatt." 2028 not addressed.
6. **[T3] Chinese tenants?** Said: Not addressed; Token Factory serves "Chinese models." (Citi 9/9)
7. **Inference mix?** Said: Token Factory on track for multi-hundred-million-dollar ARR.
8. **[FIN] Residuals?** Said: Break-even assumes "five-year depreciation"; older-chip demand "very robust."
9. **['28] Uncontracted build?** Said: "We're building capacity which will be sold later." 1H28 orders are arriving.
10. **[T1] Frontier labs?** Said: Not addressed. "The high majority of the $12 billion is coming from AI natives."

## DELL
1. **[T4] Backlog with no prepayments; cancellation; neocloud share?**
   Said: Record **$132.3B** AI backlog (verified), $60.2B of Q3 orders, $180B over four quarters. "No customers reschedule business. The backlog continues to be very firm." At Citi the backlog was called "locked in, it is non-cancelable." No prepayment or customer-mix disclosure. (Q3 call 11/24; Citi 9/10)
2. **[FIN] Neocloud credit / DFS?**
   Said: Orders vetted at PO and before production, with end-user contracts reviewed "fully unredacted." DFS financing is "selective and short-term"; financing receivables +$500M vs $22B shipped. Neocloud orders need an Anthropic, OpenAI, MSFT, Google or Meta contract behind them. (Q3; Citi; GS 9/9)
3. **[REPRICE] Memory pass-through?**
   Said: "Yes, costs are going up. Yes, we price all that through." AI margin "mid-single digits." ISG operating margin 17.0%. (GS; Q3)
4. **[AGENT] Traditional server refresh?**
   Said: Record $15B, +235%; agentic/inference is "by far the fastest growing part," with ~2x ASPs. (Q3)
5. **Enterprise on-prem?**
   Said: 7,500+ AI Factory customers, but "the vast majority of customers remain in proof of concept." (Q3)
6. **PC demand?**
   Said: CSG $12.9B, 5.5% operating margin. Consumer units -18% to -20%; next year soft but "manageable." (Q3; Citi)
7. **xAI / CoreWeave concentration?** Said: Not addressed. Fubon: 60% of SpaceX's 24k 2027 racks go via Dell (broker, Notion).
8. **Working capital?** Said: "Negative cash conversion cycle"; no double ordering seen. Q3 operating cash flow $4.5B.
9. **['28]?** Said: No FY28 guide; "the gap between component supply and end-user demand continues to widen." FY27: $202B revenue, $78B AI servers.
10. **[T3] Chinese tenants?** Said: Not addressed; every order is vetted for "trade and export compliance."

## FLEX
1. **Share vs Celestica?** Said: Celestica not named. Flex is "one or two in most of these design cycles." Wins: AMD Helios compute tray, NVIDIA 800VDC. (BofA 6/2; Q1 7/29)
2. **[T4] Power and cooling backlog/deposits?** Said: No dollar figures. CPI "2027 is 90% booked out, 2028 is 70% booked out." Cooling is "still nascent."
3. **Rack-integration ramp?** Said: CPI $2.2B (+35%); a "big ramp in Memphis." Cerebras CS-3 is the one named customer.
4. **[T4] Prepayments?** Said: "Generally, our model requires our customers to participate" in inventory. Inventory +39% y/y. (Q2 10/28)
5. **['28] Power limits?** Said: "We're power constrained"; 12–18 months to get power; "data centers will just move around."
6. **TPU/ASIC?** Said: Not addressed.
7. **Margins?** Said: CPI 10.7% (+240bps); power ~16%; FY27 CPI guide 11.5–11.7%.
8. **[T3] US capacity?** Said: Georgetown TX (+50MW), Dallas, Iowa. FY27 capex $1.5–1.6B, about 2/3 for FY28 capacity.
9. **['28] Visibility past 2027?** Said: No FY28 guide. Post-spin FY29: 7%+ operating margin, mid-single-digit growth.
10. **Neocloud exposure?** Said: Not quantified. An analyst put the top two customers at 60–70%; not confirmed.

**Push on:** Critical power and cooling spins into **Axiom** in early 2027. Be clear which entity holds the AI power thesis.

## GLM — Zhipu / Z.ai (2513 HK)
*No earnings-call transcript. Sources: H1'26 results (8/31), IR call 7/28 (Notion), press and broker via AlphaSense.*
1. **[T1] Revenue run-rate and split?** Said: H1 revenue RMB953.9m (+399.7%); API RMB825.2m (86.5%). ARR >$1B in July (>90% API, >70% domestic). Press: YE26 ARR target raised to $3bn.
2. **[T1] Coding share?** Said: "Coding is >60% of ARR" (IR call). MaaS token volume up >40x YTD.
3. **[T2] API gross margin?** Said: 24.6% (from -0.4%), driven by scale, "upward pricing adjustments" and lower inference cost. Average API price **+~101%**. Overseas margin >50%.
4. **[T2] Months behind US?** Said: US models "remain ahead"; GLM 5.2 is "very similar to Opus 4.8" at ~1/6 of the price. Jefferies: the gap widened to 20% in Sept.
5. **[T3] Hardware / BIS?** Said: Inference on 100,000+ domestic chips; the constraint is "memory capacity and bandwidth of domestic chips." B300s incoming. BIS rule not addressed.
6. **[T3] Outside China?** Said: <30% of ARR is overseas. GLM-5.3 on Amazon Bedrock (rev share, 10/6, press).
7. **US ban?** Said: The Entity List blocks large US firms, but "if model capability is strong enough" it can find other routes.
8. **Distillation?** Said: Not addressed by management. Press links the GLM-5.5 delay to anti-distillation safeguards; an executive called the reports "fake news."
9. **Capacity?** Said: "Demand is >10x existing inference compute." The ~$5bn September raise "resolved" bottlenecks (press). Compute prepayments RMB1,243.7m.
10. **[T2] Price elasticity?** Said: Price +~101% while volume rose 40x. "In the LT price will keep going up."

**Push on:** The cheap Chinese model is raising prices. That weakens the "intelligence per $ deflation" bear argument against frontier pricing.

## HUBS — HubSpot
1. **[T1] Token spend with labs?** Said: Not disclosed; hosting costs incl. "AI inferencing costs" are rising. (10-Q 11/4)
2. **Seats?** Said: Active core seats +34%, but upgrades are "more than offset by headwinds"; NRR 101%. 10-Q risk factor: credits "may substitute for… seat and hub spend."
3. **AI ARR / credits?** Said: No AI ARR. Credit consumption "up nearly 2.5x since the beginning of the year."
4. **[T2] Gross margin / cost per task?** Said: 83% (vs 84%). "COGS growth will outpace revenue growth in 2027." (Analyst Day 9/17)
5. **[T2] Routing to open models?** Said: "we've switched to open weight models, and that has brought the cost down."
6. **Easy button vs labs?** Said: "The most popular CRM connector on both ChatGPT and Claude"; "headless is additive."
7. **AI search / inbound?** Said: Inbound "remains under pressure as AI changes how buyers discover software."
8. **Seat to consumption?** Said: Hybrid model; credit usage 2–3x higher in the EMEA pilot; "no timeline for migration."
9. **Own productivity?** Said: "Nearly all of our developers are using agentic coding"; AI handles "the majority of our support tickets."
10. **SMB ROI?** Said: Customer Agent "resolved over 2 million support issues in Q3."

*(Notion: conviction cut from 6/10 to 4/10 on 11/10.)*

## AAOI — Applied Optoelectronics
1. **[T4] Prepayments vs "sold out"?** Said: "The customer made no commitment of capital as part of this LTA." Advances only $1.9M. "Sold out at least through second half of next year," meeting "less than 80%" of demand. (Q3 11/5; Rosenblatt 8/18)
2. **[FIN] Amazon warrant?** Said: Up to 7.95M shares at $23.6956, vesting on $4B of purchases over 10 years. Top customers 41/28/23%; top 10 = 99%.
3. **800G/1.6T?** Said: 800G $47.5M (missed because the customer moved to 1.6T faster). Capacity of >1M units a month targeted by YE27. LTA gives a minimum 10% share of that customer's 1.6T.
4. **[T3] Texas?** Said: Customers "pay a premium" for US-made product; ~30% of end-2027 output.
5. **[FIN] Capex / ATM?** Said: Q3 capex $501M. ATM: 13.08M shares for $1,591.6M net, plus a new $550M ATM (Notion).
6. **CPO?** Said: Pitched as a laser opportunity; volume "late Q3 next year."
7. **InP?** Said: "Fine through 2027"; DSPs are the binding constraint.
8. **Pricing?** Said: The LTA includes price step-downs. Gross margin 28.7%; Q4 guided 29.5–31% (below the prior 32–33%).
9. **['28]?** Said: The LTA is worth $1–1.5B (Jun-26 to May-29). A second LTA "five times bigger" is in final stages.
10. **Hyperscaler dependence?** Said: The customer's faster move to 1.6T left AAOI short of materials in Q4.

---
*Unverified items to treat with care: press- and broker-sourced Zhipu figures; Notion items marked as such. The DELL $132.3B backlog was re-verified against the Q3 FY27 transcript. Analysis of the NBIS and AXON Q3 shareholder letters failed on file format, so some detail may be missing.*
