# Customer lens (step 5c)

Bobby, 2026-12-12: every industry tab gets a **Customers** sub-tab that answers three questions:
1. **What share of industry demand is each customer**, and how is that changing (by value and by volume)?
2. **What share does each supplier have at each customer**, and who is gaining or losing?
3. **What does each supplier depend on** (its customer exposure)?

Every supplier-share line carries the Supabase `SB #id` of the datapoint behind it, so the page's Source drawer, Read and Strong/Weak buttons work on it. A share with no SB id does not go on the page.

## Files

| File | What |
|---|---|
| `sd/specs/<slug>_customers_spec.json` | The customer spec: segment → customer mapping by model cell, metadata, and the curated supplier block. Kept between runs; on a refresh read it, remap rows if the workbook moved (`scripts/remap_refs.py`), and update the curated block |
| `sd/data/<slug>-customers.json` | What the page reads (built by `scripts/build_customers.py`). The page shows the Customers sub-tab only when this file exists |

## 1. Customer share of demand (from the model)

Customer shares always come from model cells, never typed in.
- Map **every** demand segment in the tab (`tab.demand.segments`) in `segments`. A segment either splits into members (customers) weighted by model rows, or goes whole to one customer (`"customer": "Other …"`).
- Member weights are model rows: `ref`, `sum`, `mul` (e.g. a chip's area × its layer count) or `values` (only for something the model lacks; say so in `method`).
- `value_rows` names the `demand_build` rows whose `revenue` is that segment's value, so value share = segment revenue × the member's share of the segment.
- Show both bases. **Value** is the right basis for "who matters to the suppliers' P&L"; volume (area, bits, units) understates high-priced AI parts. Label them in `basis_labels` (ABF: By value / By area; memory: By value / By bits).
- Group a customer's segments together (NVIDIA = AI GPU + Grace/Vera CPUs + PC GPU). When a chip vendor buys the part for its customer (Broadcom and MediaTek buy Google TPU substrates; Broadcom builds Meta MTIA), name the end customer and say who buys in `buys`.
- Cross-check against what customers or suppliers disclose about purchase share (e.g. Intel CFO: Intel and NVIDIA each buy low-20s% of ABF, Broadcom mid-teens, AMD ~10%) and write the result in `curated.crosscheck` with SB ids.

ABF broker model: `python3 -I scripts/build_customers.py <xlsx> x x x --scan-abf` lists every chip block per sheet (vendor header, `Total (M sq mm)` row × `H (layer count)` row) as ready-made members. Server, PC CPU and PC GPU sheets list vendors as the chips (Intel, AMD, Apple, Others), so each chip row is its own member there. The live ABF spec is `sd/specs/abf_customers_spec.json` (built 2026-12-12; vendor map: Nvidia + Nvidia CPU → NVIDIA, Google → Google (TPU), Amazon → Trainium, Meta → MTIA, Other ASIC → MSFT/China/OpenAI, Tomahawk → Broadcom (switches); Others sheet whole to "Other").

Memory (DRAM/NAND/HBM): customers are the demand segments' buyers. HBM by GPU/ASIC vendor (NVIDIA, AMD, Google/Broadcom, AWS, others) from the model's HBM demand rows; server DRAM/SSD by hyperscaler where the model splits it, otherwise "Hyperscalers and server OEMs"; mobile by phone OEM (Apple, Samsung, Chinese OEMs) where split; PC by OEM. Use bits as the volume basis.

## 2. Supplier share at each customer (from Supabase)

```sql
select e.id, e.event_date, r.ticker, left(e.evidence_text, 330) ev, left(e.primary_source, 60) src, e.source_url
from research_evidence e left join research r on r.id = e.research_id
where e.event_date >= current_date - 365
  and e.evidence_text ~* '<supplier names regex>'
  and e.evidence_text ~* '(share|allocation|sole|second source|qualif|split|supplier|% of (revenue|sales)|largest customer|main supplier)'
  and e.evidence_text ~* '<customer and program names regex>'
order by e.event_date desc limit 150;
```
Then build `curated.matrix`: one row per customer **program** (e.g. NVIDIA Blackwell, NVIDIA Rubin, NVIDIA Vera, Google TPU v9), cells `{supplier: [share text, trend]}` with trend `up` / `down` / `new` / `flat` / `?` (disputed), a one-line `note` on what's changing, and `ev` (newest first: date, compact text with bolded numbers, source, `SB #id`, impact). Show conflicting claims side by side and say they conflict; never average them.

`curated.exposure`: per supplier, which customers it depends on (share of its revenue or of its ABF/DRAM sales), with SB ids. `curated.changing`: 4-7 cross-customer bullets (who is gaining, who is losing, who is paying for capacity), each with SB ids.

## 3. Fill the gaps (required, every run)

For every customer with ≥ 2% of demand (either basis) and for every supplier in the supply table, check that the matrix or exposure has a sourced line. For each gap:
1. Ask AlphaSense once for all gaps together (`alphasense_genai`, sources from the last 12 months, ask for numbers with source and date and to say plainly when no split exists).
2. Keep only claims with a citation dated within 12 months. Drop claims citing old notes (an AlphaSense answer often fills gaps with 3-4-year-old notes) or with no citation.
3. Check each kept claim against stored evidence (same company, same fact, last 180 days). If stored, use that SB id.
4. New claims go through the **datapoint-filter** skill's admission test and are loaded to `research_evidence` with `loaded_by = 'supply-demand'` and `source_url` = the AlphaSense citation link (Bobby, 2026-12-12: this step is authorized to load, so every line on the Customers tab links to a stored datapoint). A bare supplier relationship with no number or consequence fails the filter; leave it off.
5. What still has no source after this goes in `curated.gaps` with the date checked, e.g. "No 2026 source gives a Tomahawk supplier split (AlphaSense and Supabase checked 2026-12-12)". Also record the model's age and whether a newer model exists in the folders.

## 4. Build and check

```
python3 -I scripts/build_customers.py "<file>" /tmp/sd_out/data/<slug>.json /tmp/<slug>_customers_spec.json /tmp/sd_out/data/<slug>-customers.json
```
The log prints each segment's customer split for the third year and flags any year where shares don't add to 100%. Check the split against the model's own vendor rows, and the value shares against the cross-check disclosures. Then publish `sd/data/<slug>-customers.json` and `sd/specs/<slug>_customers_spec.json` with the page (step 8).
