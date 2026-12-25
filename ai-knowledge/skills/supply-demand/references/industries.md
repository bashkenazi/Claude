# Industry profiles

One block per known workbook. Row numbers drift between model versions, so profiles name **sheets and row labels**, with row numbers as of the last file seen. Find the current row numbers in the extract (`r<n> | label | …`), or run `scripts/remap_refs.py` against the last spec. When a new file arrives that isn't listed, build a profile from the extract and suggest adding it here in the chat summary.

Keyword regexes are Postgres `~*` patterns for `research_evidence.evidence_text` and Tech Daily payloads. Ticker lists come from the Companies DB `Sub-sector`; refresh them each run with:
```sql
SELECT "Company","BBG Ticker","Tier","Sub-sector" FROM "collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87" WHERE "Sub-sector" LIKE '%<sub-sector>%'
```
`research.ticker` uses BBG-style tickers (`3037 TT`, `4062 JT`, `000660 KS`, `MU`). Some rows use `INDUSTRY_ABF`-style pseudo-tickers, so include those.

---

## ABF substrates — `abf` (Tech Daily page group: abf)
- **File**: `Request_ABF Model_*.xlsx` (sell-side client model). Source label "Broker model (client request)".
- **Sheets**: `ABF Market Overview` (supply by maker, demand by segment, ASP by application, revenue), `ABF Supply` (capacity k sq ft/yr, utilization, yield, effective supply), `ABF Demand` (area, units, ASP by segment), `T-Glass Model` (material bottleneck), `Panel Area Wastage`, `Chip size chart`. Skip `Disclaimer`, `Copper`, `Summary Charts` (labels only).
- **Balance**: demand ÷ effective supply, both in M mm²/yr (`ABF Market Overview` "Total ABF Substrate Supply" / "Total ABF Substrate Demand"). >100% = undersupply.
- **Demand tree**: units (M) × substrate area per unit by segment. Area per unit = `div` of the area row by the units row in `ABF Demand`. Key segments: AI ASIC, AI GPU, Server CPU, Networking, PC, Others. Fold Auto, Humanoids, Game console and Basestation into Other. AI rows (AI ASIC, AI GPU) get `"ai": true`.
- **Supply tree**: capacity (k sq ft/yr) × utilization (flat 75% in model) × yield (per maker) = effective supply. Makers: Unimicron, Ibiden, AT&S, Shinko, SEMCO, Nan Ya PCB, Kinsus, Others.
- **Build tables**: `ABF Demand` holds area rows (PC, PC GPU, Server, AI GPU, AI ASIC, Networking, Auto, Humanoids, Game console, Basestation, Others, Total), then units in the same order, ASP by application, and revenue (US$ M). The area unit labeled "M mm²" equals m², so use scale 1e-6 → M m²/yr. `ABF Supply` holds capacity by maker, capacity growth, utilization, yield, effective supply in k sq ft, and effective supply in "M sq mm".
- **Hidden assumptions**: effective supply multiplies by a hard-coded **×6** layer conversion (`ABF Supply` row 58); utilization flat 75%; no panel wastage on demand.
- **Levers**: AI ASIC units, AI GPU units, server CPU units, networking units, area per AI unit, industry utilization (abs, base 75), Ibiden capacity, Unimicron capacity.
- **Keywords**: `(\mABF\M|FC-?BGA|IC substrate|T-?glass|glass core|EMIB-?T substrate|substrate (capacity|lead time|shortage|price|yield|utili|gap))`
- **Narrower regex for ticker-only hits**: `substrate|ABF|FC-?BGA|T-?glass`
- **Tickers**: `4062 JT` Ibiden, `3037 TT` Unimicron, `3110 JT`/`3110 JP` Nittobo, `2383 TT` EMC, `4004 JT` Resonac, `009150 KS` SEMCO (keyword required), seeds `3189 TT` Kinsus, `8046 TT` Nan Ya PCB, `ATS AV` AT&S, `2802 JP`/`2802 JT` Ajinomoto, `INDUSTRY_ABF`.
- **Collisions to drop**: InP substrates (optics), display glass substrates (Corning), MLCC rows on SEMCO, BT-only rows unless they speak to BT→ABF conversion.

## DRAM — `dram` (Nomura, DRAM_Supply_Demand_Master_<Mon>_<YYYY>.xlsx; page group: memory)
- Sheets: `Supply Demand DRAM` (rows 121–180: total, commodity r141–157, HBM r161–177, mixes r178–180; vendor y-end kWPM r49/59/68/77–80), `Commodity DRAM Demand` (units / GB per system / mn GB by end market: PC r4–10, mobile r16–22, GP server r28–34, AI server r40–46, other r52), `HBM Demand`, `Sheet1` (HBM wafers by vendor r11–13).
- Unit: mn GB, scale 1e-3 to bn GB. Balance = (commodity demand segments + HBM demand r169) ÷ (commodity production r141 + HBM production r161).
- Hidden assumptions to flag every refresh: commodity bit/wafer growth hard-coded (r148, 15% 2027–28E); utilization >100% (r146); HBM bit/wafer is a plug (r168); "Shortage Ratio" rows are growth differentials; inventory goes negative; 2028E total demand (r129), price (r154) and revenue rows not extended → mask 2028E price.
- AI share: labeled AI = HBM + AI-server DDR (`"ai": true`); general-purpose servers are the partly-AI `flex` bucket; `growth_base` = last actual year.
- Keywords: `\mDRAM\M|HBM\d?E?|DDR5|LPDDR|contract price|wafer (capacity|starts)|\mwpm\M|cleanroom|bit (growth|supply)|1-?gamma`; exclude rows that are mainly NAND.
- Tickers: 005930 KS, 000660 KS, MU, 2408 TT, 688825 CH (CXMT), 2344 TT. Quartr: Samsung, SK hynix, Micron, Nanya (CXMT none → Supabase relays). Split shared-call commentary by [DRAM]/[HBM] product tag.

## NAND — `nand` (Bernstein, NAND_Supply_Demand_<Mon>_<YYYY>.xlsx; page group: memory)
- Sheets: `S&D` (vendor kWPM r26–31, TB per wafer r8–14, vendor bits r42–47, total wafers r25, industry TB/wafer r7; demand by end market in the same sheet), `SR Client Version` (ASP r19, an input). Rows as of the 2026-11-19 file, which added "% of total" rows from r98 down: phone units/GB/bits r92/r94/r96, tablet r100/r102/r104, other embedded r106, PC units r115+r117, GB r119, bits r121, server/storage units r126, GB r128, bits r130, industrial SSD r135+r138, cards r143/r145/r147, USB r150/r152/r154, embedded and SSD share r157/r158.
- Unit: PB, scale 1e-3 to EB. Balance = demand ÷ vendor bits; model states sufficiency = production ÷ demand − 1.
- AI share: the model has no AI line; server/storage SSD is the `flex` bucket (default 100%) and gets `"ai": true`. Vendors quote DC/AI share of bits (Kioxia ~40% → ~60% in two years; Sandisk ~half).
- Both memory models share one unit series for servers, phones and PCs (flag on both tabs).
- Hidden assumptions: TB/wafer fixed steps (~+20%/yr Samsung, SK hynix, Micron; ~+15% Kioxia, YMTC); ASP input, no 2028E; sheet header date can lag the file name; Samsung wafers falling (conversion); no inventory line.
- Keywords: `\mNAND\M|\meSSD|enterprise SSD|\mQLC\M|\mSSD\M|exabyte|BiCS|\d{3}-?layer|HBF`.
- Tickers: 005930 KS, 285A JT, SNDK, 000660 KS, MU, YMTC, 8299 TT. Quartr: Kioxia, Sandisk plus NAND-tagged items from Samsung, SK hynix, Micron. YMTC has no calls.

## HBM
- Carried inside the DRAM tab (separate demand and supply segments). Build a standalone `hbm` tab (page group: memory) only if Bobby supplies a dedicated HBM model.

## MLCC — `mlcc`
- **File**: `Global MLCC client model *.xlsx`.
- **Sheets**: `S&D` (industry revenue, volume by application in bn pcs, price, maker shares, and the "MLCC S-D analysis" block from ~r108), `TAM` (units by end device × MLCC content per device), `UTR & Inventory` (utilization, DIO), `Mix`. Skip the `JP financials*`, `KR & TW financials`, `JP/KOR MLCC monthly`, `Peer valuation`, `CoverSheet`.
- **Balance**: from "MLCC S-D analysis" (demand vs supply in bn pcs). If only volume exists, show demand-only plus UTR as the tightness gauge.
- **Demand tree**: volume (bn pcs) by application (Mobile, PC/Server, Consumer, Automotive, Industrial); content per AI server / per EV is the swing factor.
- **Supply**: capacity by maker (Murata, SEMCO, Yuden, TDK, Yageo, Walsin) and industry UTR.
- **Levers**: AI server MLCC content, server units, auto content, smartphone units, industry utilization, Murata capacity.
- **Keywords**: `(\mMLCC|multilayer ceramic|capacitor (price|lead time|shortage)|book-to-bill.*(MLCC|capacitor)|\mUTR\M)`
- **Tickers**: DB "MLCCs": `6981 JT`, `009150 KS`, `6976 JT`, `6762 JT`; seeds `2327 TT` Yageo, `2492 TT` Walsin, `VSH`, `6971 JT` Kyocera.
- **Page group**: new (e.g. `components`); add an AI-tab or relevant-tab button per SKILL.md step 8.

## Copper foil (HVLP) — `copper-foil`
- **File**: `(GS) Copper foil supply demand *.xlsx`.
- **Sheets**: `PCB CF TAM`, `Supply` (capacity tons/month by maker and grade, yield), `Demand` (tons by application and grade), `AI server`, `Switch`, `General server`.
- **Balance**: leading-edge (HVLP3/4/5) demand ÷ effective supply in tons/month. Legacy foil is a separate, loose market.
- **Levers**: AI server units, foil grams per AI server, HVLP4→5 mix, Mitsui capacity, industry yield.
- **Keywords**: `(HVLP|copper foil|\mRTF\M|VLP foil|Mitsui Kinzoku|Co-?Tech)`
- **Tickers**: `5706 JT` Mitsui; seeds `8358 TT` Co-Tech, `5801 JT` Furukawa, `5821 JT` Fukuda.

## CCL — `ccl`
- **File**: `(GS) CCL - industry model_*_client.xlsx`. The current copy is dated **July 2025**. Flag staleness if the model is >9 months old.
- **Sheets**: `CCL TAM`, `High-end CCL`, `Supply` (sheets/month by maker; "M7+ capacity"), `Cloud`, `By CCL grade`. Skip the 5G/base station sheets unless Bobby asks.
- **Balance**: high-end (M7+) demand vs M7+ capacity if both exist; otherwise demand-only.
- **Keywords**: `(\mCCL\M|copper clad|M[789]\M|M\d\+|low-?Dk|low-?Df|glass (fabric|cloth)|Q-?glass)`
- **Tickers**: `2383 TT` EMC, `4004 JT` Resonac; seeds `6213 TT` ITEQ, `6274 TT` TUC, `600183 CH` Shengyi, `000150 KS` Doosan.

## Taiwan monthly sales — `tw-sales`
- **File**: `Taiwan Monthly_Sales_*.xlsx`. **Not a supply/demand model.** It tracks monthly revenue for Taiwan supply-chain names by end market.
- Treat it as a **demand-signal tab**, with no supply block and no ratio. Ask Bobby once whether he wants this tab before building it.
