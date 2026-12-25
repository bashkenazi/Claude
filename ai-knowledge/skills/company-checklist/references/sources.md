# Where the evidence is

All Tech Daily reads use the artifact database of **Bobby Tech Daily**
(slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`) with `db_get` / `db_list` (use `as_file: true` for
large docs and parse with Python). KEY is the upper-case ticker as the Stocks tab uses it (e.g.
`LSCC`, `000660_KS`).

## Default: what we have on the Stocks tab

| Collection / file | What it holds | Feeds items |
|---|---|---|
| `stock_std/KEY` | the standard company page: `check` (current answers), `summary`, `believe`, `catalysts`, `comp`, `cycle`, `filings`, `guide`, `segments`, `chart`, `notrun` | every item; start here |
| `stock_std/_index` | `keys`: companies on the standard page | which companies have a page |
| `stock_deep/KEY` | initiation / deep dive (`tabs`, `extra`, `source`) | b, v, c, i, e, r, s5 |
| `stock_mgmt/KEY` | management commentary log (`rows`: date, event type E/C/M/O, variable, tone) | n1, n2, n3 |
| `qlog/KEY` | question log (answered / won't answer / good / open) | n10 |
| `qr_model/ID` | saved quarterly reviews (ID like `LSCC` or `000660_KS`); `source` names the analyst, file and folder | q2, q1, q5 |
| `kpi_profiles/ID` | KPIs and guidance | m1, n2 |
| `stock_scores/latest` | signal scores by ticker | s6, q6 |
| `mgmt/insiders`, `insider_signals/latest` | insider selling, 10b5-1 changes | o1 |
| `questions` (collection), file `mgmt/questions.json` | meeting-prep question lists | n10 |
| `notes` (collection, field `ticker`) | Bobby's notes on the page | any |
| file `qr/cases/KEY.json` | cases and valuation | q8 (the only source) |
| `stock_owner/KEY` | `analyst`: who is responsible, typed by Bobby on the page | q1 |
| file `stk/checklist.json` | the checklist definition (read it live every run) | all |

Outside the page, for items the page does not cover yet:
- **Supabase datapoints** (research ids in `stock_std/KEY.rids`): a4 (count by source_type and date range), s5, i4.
- **Notion thesis page** for the company (search `Company - Thesis`): s1, s3.
- **Notion call-notes databases**: a1, a2, a3, a5, n6. See SKILL.md, Calls and data, for the four databases and the bullet format.
- **Analyst folder models** (SharePoint `Research/<Analyst>/Companies/<TICKER>/Models/SRS Models`, Microsoft 365 `sharepoint_search` "TICKER model", xlsx): q1, q5.
- **Canary**: r5 accounting flags, n5 management background. **FactSet**: q9 3-month ADV (volume × price, USD), q6 NTM revenue and EPS consensus history.

Follow srs-bootstrap for routing (filings and transcripts through srs-documents, broker research
through AlphaSense). Only reach outside the page to grade an item; running a full skill is the
run-missing step, not the fill step.

## A PDF

Read it with the Read tool (or the pdf skill for long files), page ranges of 20. Treat it as one
more source alongside the Stocks tab: an item the PDF answers is cited as `n: "PDF: file name, p.N"`.
If the PDF is about a company with no `stock_std` doc, grade from the PDF alone.

## A Notion page

Fetch with `notion-fetch`; fetch sub-pages and linked databases one level down (thesis, call notes,
datapoints). Check `truncated` and fetch omitted blocks. Cite as `n: "Notion: page title"` with the
page's last-edited date as `d` when the content itself is undated.
