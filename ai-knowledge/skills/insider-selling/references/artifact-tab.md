# Bobby Tech Daily — Stocks › Insider selling sub-tab

Bobby Tech Daily: `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`. Its Stocks tab has one page per company, routed as `#stocks/<key>/<sub>`. Extra per-company sub-tabs come from the page's shared database (the same way the `dd-*` tabs come from the `stock_deep` collection). This skill uses the collection `insider_selling`; the companion `pay-governance` skill uses `pay_governance`. One renderer (`assets/insider_tab.js`, v4) draws the single Insider selling sub-tab, including the pay and governance section from `pay_governance` (layout agreed with Bobby 2026-12-24).

## Every run: write the record

Load `ArtifactData` (through ToolSearch if it is deferred). Then `set` one document:

- collection: `insider_selling`
- doc_id: the company's Stocks **key** (`D.stocks.companies[].key`, e.g. `CRDO`, `000660-KS`). Doc ids cannot contain spaces, so never use the display ticker `000660 KS`; the renderer also tries `t` and `bbg` with spaces turned into dashes.
- data: the script's `artifact_doc`, plus
  - `verdict`: the one-line verdict shown above the summary
  - `read`: the summary bullets (strings), trend changes first
  - each `insiders[]` row gets `trend_note`: one or two sentences on that person's pattern and whether it changed
  - `notion_url`: the Thesis - Revised page URL (or the Anthropic Output page)
  - `generated`: "YYYY-MM-DD HH:MM ET"
- Write it from a file (`file_path`) rather than inline, and `get` it first: an existing document needs its `version` as `if_version`.

pay-governance writes the same way to collection `pay_governance` (same doc id): its script's `artifact_doc` plus `read`, `notion_url` and `generated`.

`set` replaces the previous run, which is intended: the tab shows the current read. Keep the record lean: drop the `events` lists of insiders who have no rating, and round numbers.

Do not republish the page for a normal run. The page listens to the collection live.

## First run only: install the renderer

Check whether the page already has it. Read the artifact (`Artifact` action `read`, `path: "index.html"`, saved to the scratchpad) and search the file for `/* insider-selling v`. If the marker is found with the same version as `assets/insider_tab.js`, skip this section; if an older version is found, replace that block with the new file's contents.

**Upgrading an older version:** replace the old block with the v4 file. If a v3 install added a `paygov` tab and a `pgView` route, remove both lines: v4 shows pay and governance inside the Insider selling tab.

If it is missing, make these four edits to the saved `index.html` with a script (the page is ~16 MB; never rewrite it by hand) and republish to the same `url`:

1. Insert the full contents of `assets/insider_tab.js` immediately before the line `// ================= STOCKS: one page per Tier 1-2 company =================`.
2. In `function renderStocks()`, change its first `sdStart();` (next to `sscStart();`) to `sdStart(); isStart();`. Change only the one inside `renderStocks`.
3. After `sdTabs(cur).forEach((x, i) => tabs.splice(2 + i, 0, x));`, add:
   `if (isDoc(cur)) { const qi = tabs.findIndex(t => t[0] === 'insiders'); tabs.splice(qi < 0 ? tabs.length : qi, 0, ['inssell', 'Insider selling']); }`
4. Before `if (sub === 'insiders') { stockMgView(cur, $('sk-body')); return; }`, add:
   `if (sub === 'inssell') { isView(cur, $('sk-body')); return; }`

The page is at the 16 MB limit. Check the size after editing; if it would exceed 16,777,216 bytes (16 MiB), stop and tell Bobby rather than trimming other tabs (the Tech Daily storage move, which takes per-company payloads out of the page, fixes this).

If an anchor string is not found exactly, the page has been rebuilt since this was written. Find the equivalent spot (the `stock_deep` listener, the `tabs` array, the `sub ===` routing) and make the same change there. If the structure looks materially different, stop and tell Bobby.

Before republishing, take a fresh `read` of the URL so the publish builds on the live version. Afterwards, open `#stocks/<key>/inssell` and check that it renders, including the window chips and a click-through on one name. The existing "Questions & insiders" tab stays as it is; this tab sits next to it.

Companies without a Stocks page: skip the artifact and say so in the reply.
