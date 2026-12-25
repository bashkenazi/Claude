# Sources: how to reach each one

Read at Step 0 by the coordinator and by every worker. SRS MCP and the connectors come first; the browser is for
what only a logged-in browser can read. Every source gets a line in the worker's source log, read or not.

## Load in one go

`ToolSearch` with
`select:mcp__SRS_MCP__alphasense_doc_search,mcp__SRS_MCP__alphasense_genai,mcp__SRS_MCP__alphasense_check,mcp__SRS_MCP__srs_documents,mcp__SRS_MCP__va_company_data,mcp__Microsoft_365__outlook_email_search,mcp__Microsoft_365__read_resource,mcp__Notion__notion-fetch,mcp__Notion__notion-search,mcp__Supabase__execute_sql,ArtifactData`
plus the FactSet tools you need (`mcp__FactSet__FactSet_EstimatesConsensus`, `_Fundamentals`, `_GlobalPrices`,
`_People`, `_Ownership`, `_CalendarEvents`) and, when connected, Canary (`key_debates_list`, `key_debates_detail`,
`flag_screen`, `insider_trading`) and InsiderScore (`get_insider_transactions`, `tenb5_plans`,
`company_fund_holders`). Workers load only what their stream needs.

## Tool map

| Source | Tool | Notes |
|---|---|---|
| Broker research, expert calls | `alphasense_doc_search` (find, free) → `alphasense_genai` (read, paid) | Read the `alphasense` skill before the first search and follow its batching limits |
| Filings, transcripts, slides, investor days | `srs_documents` (Quartr) | Read the `srs-documents` skill first; one entry point for all company documents |
| KPI consensus and actuals | `va_company_data` | Segment KPIs, NTM estimates; read the `va-financials` skill for field names |
| Estimates, surprises, PTs, prices, people, ownership | FactSet MCP | `meanBefore` on the forward quarter = Street at the time of the call |
| Tech Specialist, Research, SemiAnalysis folders; newsletters | Microsoft 365 Outlook | Recipes below |
| Paywalled web (SemiAnalysis, Substack, Citrini, X, AlphaSense web, VA web) | Claude in Chrome or built-in browser | Uses Bobby's own logins; recipes below |
| Live theses, datapoints, call notes | Notion MCP | IDs in SKILL.md Step 1 |
| Stored datapoints | Supabase `research_evidence` via `research_directory` | Per the Datapoint Filter's Auto-load policy |
| Debates, accounting flags, insiders | Canary, InsiderScore | Optional; log when not connected |
| BWG, Third Bridge, Cleveland expert notes | `srs_documents` | W3; same entry point as Quartr documents |
| OneDrive Daily Research broker PDFs | Microsoft 365 `sharepoint_search` → `read_resource` | W2 |
| Analysts' folders (Poojan, Rebecca, Adish) | Microsoft 365 Outlook, `folderName` = the analyst's name | W4 |
| Our own work: sent mail, Teams, Slack, OneDrive models | Microsoft 365 `outlook_email_search`, `chat_message_search`, `sharepoint_search`; Slack `slack_search_public_and_private` | W8; `our-view.md` §1 |
| What moves the stock: stock signals backtest, leading indicators | claude-artifacts `read_file` on Tech Daily `li/bt.json`, `li/data.json` | Coordinator; `our-view.md` §3 |
| Industry primers | AlphaSense (primer, industry overview), trackers, SemiAnalysis and Substack explainers | W9; `our-view.md` §4 |

## AlphaSense: broker notes (W2) and expert calls (W3)

- Search with `alphasense_doc_search` by company name and each alias, `date_from` = window start, paging until no
  results remain. Broker notes: research document types. Expert calls: `document_types=["expert_calls"]`.
- Save every search result as JSON in `<run>/alphasense/`. Keep expert calls whose tagged company is the subject
  (exact name match: Credo Ai is not Credo Technology). Calls tagged to a customer, supplier or peer are kept when
  the title, summary or keywords discuss the subject.
- Before reading, drop calls already summarised on the thesis page's **Expert Calls** section (reuse that summary)
  and any broker note that is a pure rating or price-target change with no new content.
- Read with `alphasense_genai`, batching document IDs as the `alphasense` skill allows. The extraction prompt is in
  `worker-brief.md`. `alphasense_check` reports job status.
- **Browser fallback** (only if the API refuses a document): open it at research.alpha-sense.com, wait 3s, then run
  `document.querySelector('iframe[src*="document-viewer"]')?.contentDocument?.body?.innerText` in the page. For a
  10-K keep Items 1, 1A and 7 only; for a 10-Q keep Item 2 (MD&A) and Item 1A.
- Priority brokers for initiations: Goldman Sachs, Morgan Stanley, JPMorgan, BofA, Barclays, Jefferies, Piper
  Sandler, Needham, Nomura, SMBC.

## Company documents (W1, W7)

`srs_documents` with the ticker: document types filings, earnings transcripts, conference transcripts, investor
day and slides; `num_periods` large enough to cover eight quarters. For a theme ("who is gaining share in X") pass
`topics=[...]`. Non-US issuers: annual and half-year reports. 10-K: Items 1, 1A, 7 only (statements are in FactSet,
pay is in the proxy). 10-Q: MD&A and risk factors only.

## Outlook (W4, W5)

Outlook search rules that matter here: with `folderName`, a date cannot be combined with `query`; without
`folderName`, `query` + `sender` + `afterDateTime` all work. Page every search to the end (`nextOffset` or
`nextCursor`). Read bodies with `mcp__Microsoft_365__read_resource` on the message URI; if a body is saved to a file,
strip the HTML with a script and read only the relevant parts. Ignore forwarded prior editions below a
"From:/Sent:" line.

**Tech Specialist folder (W4).** For each search term (ticker, company name, each alias, and the 3-5 most important
peers, customers and suppliers): `outlook_email_search(folderName="Tech Specialist", query=<term>, limit=25)`, no
date, page by cursor, keep emails dated inside the window. Cross-check with
`outlook_email_search(query=<company name>, afterDateTime=<window start>)` across all folders and keep hits from the
Tech Specialist and Research folders that the folder search missed. Triage as tech-email-digest-new does: skip
event invites, reminders, surveys, buy-side bogey results and flow-only desk notes; read TMTB wraps in full.

**Research folder (W4).** Same pattern with `folderName="Research"`; if the name lookup fails, list folders with
`read_resource` on `mail:///folders/` and use the folder ID
`AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAPlPT-HAAA=`.

**SemiAnalysis (W5).** Senders `semianalysis@substack.com` and `email@semianalysis.com`; folder ID
`AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAVFx8cwAAA=`.
Search each sender with `query` = company name (then each alias and key product) and `afterDateTime` = window
start. Also read sector pieces (memory, optics, networking, datacenter power, foundry) that discuss the company
even when the subject line does not name it. Read for the driver, the magnitude and who wins and loses.

**Paid Substacks (W5).** Sweep all of them at once: `outlook_email_search(sender="substack.com", query=<company
name or ticker>, afterDateTime=<window start>)`, then each alias. Tech senders seen in the inbox (2026-12):
Funda AI `fundaai@substack.com`, TMT Breakout `tmtbreakout@substack.com` (Morning and EOD Wraps, Podcast Intel),
Irrational Analysis `irrationalanalysis@substack.com`, Chipstrat `chipstrat@substack.com`, Vik's Newsletter
`viksnewsletter@substack.com`, Tech Taiwan `cwnewsroom@substack.com`, Interconnects `robotic@substack.com`, Clouded
Judgement `cloudedjudgement@substack.com`, MMMT `makemoneymaketime@substack.com`. Any other Substack sender that
mentions the company counts too. Stratechery: sender `email@stratechery.com`.

## Browser (W5, W6; W2/W3 fallback)

Use Claude in Chrome (`mcp__claude-in-chrome__*`, read the `chrome-browser` skill first) or the built-in browser
(`mcp__Claude_Browser__*`, read the `built-in-browser` skill first). Both act with Bobby's own logins. Read page text
(get_page_text or equivalent), never screenshots, unless a chart is the content. Never enter or change
credentials; if a site asks for a login, log it as a gap.

- **Citrini Research** (a Substack publication at citriniresearch.com; no email copies found as of 2026-12, so the
  Substack sender sweep also checks for any Citrini sender): open the archive for the window, search the company,
  ticker and theme, and read every post that discusses the company or its sector basket in full.
- **SemiAnalysis archive:** semianalysis.com search for the company and its key products, for pieces older than the
  inbox or cut off behind the paywall in email.
- **Substack:** open each paid post found in email at its web URL when the email copy is truncated ("Read more",
  "Keep reading"). Substack search (substack.com/search) for the company finds publications Bobby has not
  forwarded; read paid ones only where he is subscribed.
- **X:** x.com search for `$TICKER` and the company name, sorted by top, over the window; and the key analysts that
  cover the space. Keep posts with a datapoint or a sourced claim; treat the rest as sentiment only.
- **Visible Alpha web** (`insights.visiblealpha.com/company/{TICKER}/`) only when `va_company_data` lacks a KPI.
- **IR site:** supplementals, fact sheets, investor day slides not in Quartr.

## Headless browser (no logged-in browser)

Cloud sessions have Chromium and Playwright pre-installed (`require('playwright')`, `chromium.launch()` with no
options). Use it when no Claude in Chrome or built-in browser is connected. It has no logins: it reads public pages
only, and it must never sign in or be given credentials. Tested 2026-12-12: SemiAnalysis archive and post pages,
Citrini, Substack publications and x.com all load; paid posts return their free part with a paywall marker.

```js
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto(URL, {waitUntil: 'domcontentloaded', timeout: 30000}); await p.waitForTimeout(2500);
  const text = await p.evaluate(() => document.body.innerText);
  const links = await p.evaluate(() => [...new Set([...document.querySelectorAll('a[href*="/p/"]')].map(a => a.href))]);
  const paywalled = /paid subscribers|Keep reading with a|This post is for paid/i.test(text);
  require('fs').writeFileSync(OUT, JSON.stringify({url: URL, paywalled, links, text})); await b.close(); })();
```

Write the script in the run folder, save each page to `<run>/web/`, and read only the relevant parts.

- **Archives:** `newsletter.semianalysis.com/archive`, `citriniresearch.com/archive`, `<pub>.substack.com/archive`
  (scroll with `p.mouse.wheel` until posts older than the window start appear). List every post in the window
  with title and date, keep those that discuss the company, its peers or its sector.
- **Each kept post:** if the email copy exists (Outlook recipes above), read that, since it is the full text. Else
  open the post: free posts are read in full; for paywalled posts use the free part and log the rest as
  "Paywalled, no logged-in browser".
- **X without login** shows little; rely on the Grok bot's X pages in Notion (twitter-digest output) and log X as
  partial.

## Web search (W6, W7)

Short, varied queries; prefer primary sources (company releases, filings, trade press) over aggregators. Every
web-sourced datapoint names its page and date.
