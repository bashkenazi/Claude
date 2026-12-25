# Model drivers (assumptions.json, sites.json)

All values are keyed by period: `2026` (reference, est.), `4Q26`, `2027`, `2028`, `2029`. Each driver has `src` (SB ids), `why`, `conf` (low/med/high) where relevant.

## 1. Capex (`capex.<operator>.v`, $bn, FactSet basis = cash PP&E capex)
- **Bottom-up for the eight biggest spenders** (Amazon, Microsoft, Google, Meta, Oracle, SpaceX, CoreWeave, Nebius): capex = AI IT GW bought × all-in $ per GW + non-AI capex.
- **$ per GW** starts from SRS ($26.5bn IT + $15.0bn data center = $41.4bn per IT GW, 2027) plus memory-driven inflation (Amazon raised 2026 capex ~$200bn → ~$220bn on memory costs; TD Cowen AWS ~$42bn/GW). Bands: NVIDIA-heavy $43-48bn (Microsoft 46/48); TPU/Trainium $41-45bn (Amazon 41/43, Google 43/45); Meta $42-44bn; SpaceX $43-45bn; neoclouds $35-39bn (CoreWeave 37.5/38.5, Nebius 36/35).
- **Dec 2026 build** (AI GW 2027 / 2028; non-AI $bn): Amazon 6.4 / 7.2, 58 / 60; Microsoft 4.0 / 4.5, 41 / 44; Google 5.4 / 6.5, 88 / 92; Meta 4.6 / 4.9, 42 / 44; SpaceX 4.5 / 4.0, 26 / 35 (SpaceX non-AI); CoreWeave 1.2 / 1.2; Nebius 1.1 / 0.85.
- **Basis:** Microsoft's build is on its own basis incl. finance leases ($225bn / $260bn); convert to FactSet cash at the same % gap to consensus (company-basis consensus 245.8 / 271.2 → FactSet Street 207.7 / 244.3) = $190bn / $234bn. Meta: −1% for finance-lease principal.
- **Oracle:** fiscal guidance calendarized, CY = 5/12 × FY(t) + 7/12 × FY(t+1) (FY27 $92.5bn, FY28 ~$95bn peak, FY29 ~$70bn → CY27 $94bn, CY28 $80bn).
- **2029:** the baseline's 2028→29 growth applied to the new 2028, unless a datapoint says otherwise. 4Q26 is near-actual; change only on guidance.
- Other operators (Stargate, Crusoe, Lambda, IREN, Nscale, Rest) from their own guidance and sites. Rest = China big four, sovereigns, tier-2 clouds, enterprise, colo own-account; set so global sits between Mizuho and SemiAnalysis totals.
- Street comparison: `one_page.street_capex` (AMZN, MSFT, GOOGL, META, ORCL, SPCX, CRWV, NBIS, IREN). Rebecca: `one_page.srs_capex_co`.
- `ai_share.<operator>`: share of capex that is AI data center. Hyperscalers 0.85-0.9, neoclouds ~1, SpaceX 0.85, Rest 0.75.
- Check: AI capex per GW of new homes ~$37-45bn/GW in a balanced year; above ~$45bn (2027: ~$48bn) means capex is buying chips that have no home yet.

## 2. Funding gap (`funding.<operator>`, $bn)
- `cfo`: FactSet consensus cash from operations (FCF + capex) for 2027 and 2028. Gap = capex − CFO; only positive gaps need outside money.
- `mkt`: IG (Amazon, Google, Meta, Oracle; Microsoft self-funds), EQ (SpaceX: IPO equity and GPU-backed vehicles), HY (CoreWeave, Nebius: customer-backed term loans, high yield, GPU ABS, IG asset-backed). `mk` is the one-line market description shown in the tab.
- Developers and lessors (Stargate sites, Crusoe, Vantage, Applied Digital, Galaxy, Hyperion-style JVs) are financed off these balance sheets through project finance and private credit and are not in the gap (`funding_note`).
- Dec 2026: $348bn (2027) / $140bn (2028); IG $193bn, SpaceX $107bn, neocloud $48bn in 2027.

## 3. Accelerators (`accel.<vendor>`)
- `v`: vendor revenue $bn (NVIDIA = data-center revenue incl. networking; AMD = DC GPU; Broadcom = custom XPU). Street: `one_page.chip_street` (nvda_dc, amd_gpu, avgo_xpu).
- `accel_share`: share of `v` that is the accelerator package (NVIDIA ~0.84, others 1).
- `asp_k`: $k per unit; `kw`: all-in IT kW per unit (SemiAnalysis: GB300 2.22, Rubin 3.29, Feynman ~4.5); `hbm_gb`, `ddr_gb`: GB per unit.
- Units = v × accel_share ÷ asp_k (m). GW = units × kw.
- `hbm_overhead` (1.35) = yield, inventory, networking HBM.

## 4. CoWoS (`cowos`)
- `wafers_k` (industry, TSMC + OSAT), `accel_per_wafer` (Fubon: 220k wpm ≈ 31.2M accelerators ≈ 11.8 a wafer a year), `other_use` (switches etc.). If CoWoS-packaged units > capacity, units are cut to capacity. China domestic is excluded.

## 5. Land, power, shell (`lps.<operator>`, `sites.json`)
- `v`: GW critical IT energized in the period (global). `us_v`: US GW by period (used when present; `us` is then only the displayed average share). Global = US + rest of world; rest of world is carried from operator targets.
- **US 2027-28 = site-by-site schedule** (`sites.json`):
  - Each tracked site (every `ai.dc_capacity` site over ~100 MW plus material sites the tracker lacks) has `add.2027`, `add.2028` in IT MW energized in that year, set from its permits, power, financing and construction datapoints; `ops` splits it to operators; `why` + `src` carry the reason and SB ids.
  - `allowance.by_state` (GW): expansions at operating campuses the tracker does not list (Dec 2026: TX 0.8/0.5, VA 1.6/1.6, GA 1.0/1.0, AZ 0.9/0.9, OH 0.6/0.5, IN 0.4/0.4, PA 0.3/0.3, MS 0.2/0.2, OK 0.1/0.1, TN 0.3/0.1, Other 5.0/5.2). `allowance.by_op` gives each operator's share; both sum to the same total.
  - Operator US GW = its tracked sites + its allowance. The engine spreads the allowance over states by iterative proportional fitting (rows = operator allowance, columns = state allowance, 'Other' spread by the tracker pipeline mix, the old operator × state split as the starting pattern).
  - 4Q26 uses the old tracker split (sites weighted by `status_prob`, start year from the note, ramp max(300 MW, 40%)/yr capped at 1.5 GW, gross ÷ 1.3, operator mix 70/30 with the all-site mix). 2029 = 50% the 2028 state mix + 50% that tracker split, scaled to each operator's 2029 US GW.
  - Dec 2026 totals: US 23.1 / 29.1 GW (tracked 11.9 / 18.3 + allowance 11.2 / 10.8); Texas 5.4 / 7.6.
- **Texas gating rules (ERCOT, Dec 2026):** ERCOT has paused energizing new loads ≥75 MW since Aug 3, 2026. Sites confirmed as Batch Zero **base load** (Dec 17-18: Beacon Point, Helios I-II, IREN 3.2 GW, Cipher Stingray/Colchis, CleanSpark Sealy/Brazoria 585 MW, Core Scientific) energize on their own schedule. **Studied-load** sites get 0 MW until allocations (Oct 8, 2027) and transmission approvals (Apr 2028), so nothing before late 2028. TCEQ permits frozen since Sep 21: on-site generation awaiting an air permit caps a site at its permitted MW (e.g. Starbase 700 MW in 2027 on a 780 MW permit). ERCOT is short of reserve margin in 2028: expect curtailment conditions. Recheck whenever ERCOT, the PUCT or TCEQ acts.
- **Plans vs shells** (`lps_plan_us`): US capacity the capex pays for (each operator's AI GW × US share, plus the rest): 26.5 / 28.4 GW. Plans minus US homes = shortfall (2027 +3.4 GW, mostly SpaceX, Oracle, Meta; 2028 roughly balanced but spare shells sit with developers without a tenant). Update it whenever capex GW change.
- `lps_ai_share`: share of new capacity hosting accelerators. `replace_in_place`: GW of new chips installed by retiring old GPUs.
- `house_tol` (0.15): chips beyond homes that can wait in staging; the rest is deferred and vendor spend, units, GW, HBM cut pro rata.
- Comparisons: `street_lps` (SRS dc_outlook base, MS, Goldman, Jefferies, SemiAnalysis) and Rebecca `one_page.gw_srs`.

## 6. Rental (`rental.<family>`)
- `now`: latest 1-yr reserved index (Compute Desk); `v`: period-average path. Tightness: +5% if uncut gap > 10% of chips wanted, -8% if homes exceed chips.
- Install base (`nv_units_hist`, `nv_mix_fwd`): NVIDIA GPUs by family; blended = Σ average installed × price ÷ Σ installed. Like-for-like holds the end-2026 mix.
- No AMD or TPU price lines until a traded index exists.

## 7. Memory
- DRAM (`dram`): 2026 end-market bases from the Nomura model (gp_server, pc, mobile, other, bn GB), grown at our rates; + AI-server DDR (units × ddr_gb) + HBM (units × hbm_gb × overhead). Supply 2026 = demand ÷ `supply_ratio2026` (1.08), grown at `supply_growth`.
- HBM supply = 2026 HBM demand grown at `hbm_supply.growth`.
- NAND (`nand`): non-AI server, PC, phone, other from the Bernstein model 2026 bases; AI SSD = average installed AI GW × factor (2026 factor calibrated to 685EB server SSD) × `eb_rel`. Supply 2026 1,326EB grown at `supply_growth`.
- Price call: demand ÷ supply > 103% up, < 97% down, else flat (`price_rule`).

## Calibration checks (run after any change)
- NVIDIA units vs UBS/Fubon/Rebecca; NVIDIA $ per GW ~$22-26bn.
- Broadcom ~$10bn content per GW.
- Accelerator $ ÷ AI capex 45-55% (lower when homes bind).
- US LPS 2027-28 = tracked sites + allowance exactly; Texas vs ERCOT base-load MW; global LPS vs Citi absorption, BofA installed adds, SemiAnalysis; US vs SRS dc_outlook base.
- Funding gap vs the Street-implied gap (shown in the tab).
- HBM demand vs $TAM ÷ price per GB; DRAM 2027 growth vs 24-34% Street range; eSSD 2027 +45-65%.
