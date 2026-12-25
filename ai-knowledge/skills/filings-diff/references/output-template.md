# Filings Diff page template

Fill in order. Every section and bullet gets the `presentation` skill's sentiment dot. Apply the Global Feedback
toggle's date, datapoint, readability and sourcing rules.

```markdown
# Filings Diff · YYYY-MM-DD

Status: Complete | Partial: N of M filings

## Callouts
**Most positive:** one line each - ticker, the change with figures bolded, form and date, link
**Most negative:** same
**Inflections:** same (a risk that has now happened, a customer crossing 10%, a new large commitment)

## Key Themes
- **Thesis in bold** (what is changing across filings) → benefits: TICKERS · loses: TICKERS, quantified

## By company
### TICKER · Company (Tier N) · FORM filed YYYY-MM-DD vs FORM YYYY-MM-DD
**Risk factors:** N new · N removed · N major rewrites · N moderate
- New: title - what it adds (quote, link)
- Removed: title - what it no longer says
- Rewritten: title - what changed
**Disclosures:**
- Topic - the figure and period vs prior (quote, link) · SB #id or Held: reason
**Gaps:** what was not disclosed or not found

(High companies first, then Medium)

## No material changes
TICKER (form, date), ...

## 📤 Supabase load
N loaded (IDs a-b) · H held (reasons) · D duplicates skipped · F failed

## 📥 Staged rows
(one toggle per ticker holding the entry-contract JSON of its rows)

## Inputs
Feedback toggles read and any rule conflicts · Datapoint Filter version · window and tiers · filings found, diffed,
skipped and why (amendments, 20-F filers, failures) · references that failed

Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls · W workers)
```
