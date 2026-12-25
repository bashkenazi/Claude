# Dashboard patterns

Interaction and theming patterns every dashboard should have. `page-template.html` already implements all of them
for its one chart and one table: start from it and keep them. This file is for adding a second chart or filter,
for pages not built from the template, and for choosing the details. Snippets assume the template's library
(Chart.js 4, UMD from the CDN, canvas), the SRS Default theme (`/~srs/themes/srs-default/v1/`, pattern 7) and
its helpers (`$`, `isNum`, `fmt`, `css`, `rgba`, `theme`, `onThemeChange`, `getParam`/`setParam`).

Every pattern works inside the proxy sandbox (`sandbox allow-scripts allow-same-origin ...`, no popups, fetch only
from the page's own folder): none needs a network call, a popup or `target=_blank`. The theme is a
same-origin stylesheet and script, which the sandbox's `connect-src` does not govern (`infra/s3-proxy/s3_proxy.py`,
`_content_sandbox_headers`: no `style-src`, `script-src`, `font-src` or `default-src`).

Sources: **mcp-usage** is `https://apps.srsinvest.com/ops/mcp-usage/` (a repo React app, Recharts,
`apps/utilities/dashboarding/src/sections/ops/McpUsagePage.tsx`, `mcpUsage.ts`, `tableSort.ts`); **roblox** is
`https://apps.srsinvest.com/internet/roblox/` (a single-file bucket page, Chart.js 4.4.1, the same library as the
template). The ideas carry over; the snippets below are the Chart.js form.

## 1. Rolling average

**When:** almost any time series. Raw daily or weekly values are noisy and hide the trend; add the rolling line.
Skip it only for a handful of points or data that is already smoothed.

**Rule**
- Pick the window from the data frequency and noise, and say why in the sidecar body's `## Good to know` (srsdoc v2
  has no separate field for definition choices). Daily: 7 days
  (28 for very noisy data, or to read a monthly level). Weekly: 4 weeks. Monthly: 3 months. Offer 2 or 3 windows
  plus "Off" in a segmented control; do not make the reader choose from ten.
- Draw the raw values faintly (about 40% opacity, thin) and the rolling line prominently (solid, thick, no points).
  mcp-usage draws daily bars at 45% opacity with a 2.5px navy line over them (`McpUsagePage.tsx:96`, `:766-792`).
- Put the window in the series label ("Calls (7-day avg)") and in a note under the chart. Label it trailing.
- Same units and axis as the raw series. A sum becomes the trailing per-day average; a ratio is recomputed over
  the window (sum of numerators over sum of denominators), not an average of daily ratios; "active users" is the
  distinct count over the window (mcp-usage `metricOver`, `mcpUsage.ts:310-345`).
- Leave the first `n-1` points empty rather than averaging a partial window (mcp-usage computes over a lead-in
  before the visible range for the same reason, `mcpUsage.ts:590`). Keep the partial current period in the data
  and label it ("week to date"): a rolling mean over a partial week dips, so mark the last point.

```js
function rolling(vals, n) {   // trailing mean of n points; null until the window is full or if a point is missing
  return vals.map((_, i) => { const w = vals.slice(Math.max(0, i - n + 1), i + 1);
    return i >= n - 1 && w.every(isNum) ? w.reduce((a, b) => a + b, 0) / n : null; });
}
const rollLabel = n => n + "-" + CHART.unit + " avg";          // unit: "day" | "week" | "month"
// two datasets per series; type:"line" lets the rolling line sit over bars
sets.push({label: y.label, data: vals, borderColor: rgba(c, .4), backgroundColor: rgba(c, .3), borderWidth: 1.5, pointRadius: 2});
sets.push({type: "line", label: y.label + " (" + rollLabel(n) + ")", data: rolling(vals, n),
  borderColor: c, borderWidth: 3, pointRadius: 0, spanGaps: false});
```
Template: `rolling` (line 191), `renderChart` (272), `initRoll` (308, the window control, also kept in `?roll=`).

## 2. Sortable tables

**When:** every table with more than a few rows.

**Rule**
- Each header is a real `<button>` inside `<th scope="col">`, with `aria-sort` on the `th` and an arrow on the
  active column. Click sorts, a second click reverses.
- First click: numbers largest first, text A to Z (mcp-usage `nextSort`, `tableSort.ts`).
- Missing values (null, empty, "n/a") sort last in both directions: n/a is not a small number. Numbers compare as
  numbers, never as strings.
- Re-focus the clicked header after re-rendering the header row, or keyboard users lose their place.
- Keep the sort in the URL (`?sort=revenue&dir=desc`, pattern 6).

```js
r.sort((a, b) => {
  const x = a[k], y = b[k];
  if (x == null || x === "") return 1;           // missing always last
  if (y == null || y === "") return -1;
  return (c.type === "num" ? x - y : String(x).localeCompare(String(y))) * dir;
});
sortDir = sortKey === c.key ? -sortDir : (c.type === "num" ? -1 : 1);
```
Template: `renderTable` (239) and the `#thead` click handler. mcp-usage: `SortableTable` (`McpUsagePage.tsx:1109`).

## 3. Click-to-filter legends

**When:** any chart with two or more series, including the raw plus rolling pair.

**Rule**
- Clicking a legend entry hides or shows that series; hidden entries stay in the legend, greyed or struck through,
  so they can be clicked back on (mcp-usage `useLegendToggle`, `McpUsagePage.tsx:165-187`, cursor pointer on the
  legend).
- Chart.js does this by default; keep the default handler, set a pointer cursor and remember the hidden set so it
  survives a re-render (window change, theme change). Say "Click a legend entry to hide or show it" under the chart.
- For stacked share charts, recompute the percentages without the hidden series (mcp-usage `toShares`).
- Legend marker: `usePointStyle` with a small box so it reads as a swatch.

```js
const hiddenSeries = new Set();                                   // keyed by label; applied as dataset.hidden on every render
plugins: { legend: { labels: {color: tick, usePointStyle: true, boxWidth: 8, boxHeight: 8},
  onClick(e, item, legend) {
    Chart.defaults.plugins.legend.onClick.call(this, e, item, legend);
    hiddenSeries[legend.chart.isDatasetVisible(item.datasetIndex) ? "delete" : "add"](item.text);
  },
  onHover: e => { e.native.target.style.cursor = "pointer"; }, onLeave: e => { e.native.target.style.cursor = ""; } } }
```

## 4. Tooltips

**When:** every chart. A reader must be able to get the exact number for any point.

**Rule** (roblox: `interaction` and `tooltip.callbacks` at `roblox/page.html:896-897`, `:1093`, `:1844`)
- One tooltip per x position listing every series: `interaction: {mode: "index", intersect: false}`.
- Format values like the axis and table (thousands separators, units, `%`, a fixed number of decimals) and label
  each row with the series name. Show "n/a" for a null, never 0.
- Title the tooltip with the full period ("Week ending 2026-06-28"), not a clipped axis tick. Put the extra context
  (source row, partial-period flag, change vs prior period) in the callback if it helps.
- Colour the tooltip from the theme variables (pattern 7); the default is white on a dark page.

```js
interaction: {mode: "index", intersect: false},
plugins: { tooltip: { backgroundColor: css("--card"), titleColor: css("--text"), bodyColor: css("--text"),
  borderColor: css("--line"), borderWidth: 1,
  callbacks: { title: items => "Week ending " + items[0].label,
               label: t => " " + t.dataset.label + ": " + (t.parsed.y == null ? "n/a" : fmt(t.parsed.y, 1)) } } }
```

## 5. Full screen per chart

**When:** every chart card, a button in the card header. Dense or wide charts are unreadable at card size.

**Rule** (roblox `enlarge`, `roblox/page.html:285-323` and the `.enl-btn` / `:fullscreen` CSS at `:130-140`)
- Put the button in the card header; the card (title, controls and chart) goes full screen, not just the canvas.
- Use the Fullscreen API on the card, and fall back to a fixed overlay (`.enlarged`) when the API is missing or the
  request is refused. Chart.js is responsive, so the canvas redraws at the new size once the chart box can grow:
  `flex:1; height:auto; min-height:0` in full screen.
- The CSP `sandbox` on published pages has no flag for fullscreen (that is only an iframe `allow` attribute), so a
  top-level page can use it. The fallback overlay is there for old browsers and embedded views.
- Give the card its own background (the browser backdrop is black), a toggle label ("Exit full screen (Esc)"),
  `aria-pressed`, and let Esc close the overlay (the API handles its own Esc).

```html
<section class="card" id="chart-card"> ... <button type="button" class="btn" data-fs="chart-card" aria-label="Full screen">&#x2922;</button> ... </section>
```
```css
.card:fullscreen,.card.enlarged{background:var(--card);display:flex;flex-direction:column;padding:24px;width:100vw;height:100vh}
.card.enlarged{position:fixed;inset:0;z-index:1000}
.card:fullscreen .chartbox,.card.enlarged .chartbox{flex:1;height:auto;min-height:0}
```
```js
document.addEventListener("click", e => {                         // any button[data-fs=<card id>]
  const b = e.target.closest("[data-fs]"); if (!b) return;
  const box = $(b.dataset.fs);
  if (document.fullscreenElement === box) document.exitFullscreen();
  else if (box.classList.contains("enlarged")) box.classList.remove("enlarged");
  else if (box.requestFullscreen) box.requestFullscreen().catch(() => box.classList.add("enlarged"));
  else box.classList.add("enlarged");
});
```
Template: `syncFs` and the click handler (line 198 on); the `.card:fullscreen` CSS is in theme.css. Adding a chart: give its card an `id` and
a `data-fs` button; no other code.

## 6. Filters and emailable views in the URL

**When:** any control that changes what the whole page shows (period, quarter, metric, company, rolling window,
table filter and sort), and any control inside one card whose views a subscriber will want emailed (its metric
tabs, a daily/monthly toggle, a region picker). Then a view can be bookmarked, shared in Slack, reopened as it was
and emailed by Dashboard Subscriptions, which renders only the default view plus the URL query, from an empty
browser profile (pattern 9). A card control nobody will want emailed may keep its state in memory.

**Rule** (mcp-usage writes its view into the URL, `McpUsagePage.tsx:227-265`; the repo rule is
`.claude/rules/apps-url-conventions.md`)
- Real query parameters, never `#` routing: `?quarter=2026Q2&metric=volume`. Short lowercase names; values that
  are readable, not internal indexes.
- Read them once on load, before the first render, and fall back to the default for an unknown or missing value
  (a stale link must not break the page).
- Write them with `history.replaceState` on every change (not `pushState`: filter clicks are not navigation, and
  Back should leave the page). Leave a parameter out when it equals its default, so the plain URL stays clean.
- Wrap `replaceState` in try/catch; the page still works if it throws.
- Do not store these in `localStorage`: it is shared by every page on the origin and is invisible to a shared link.
  (The one exception is the theme choice, pattern 7: a deliberate site-wide preference, not a view of this page.)
- Never name a parameter `at`, `shell` or `srs_theme`: the site reserves them and a subscription drops them.
- Per-chart view state (hidden series) stays out of the URL unless it is the point of the link; an emailed chart
  shows every series.

```js
const PARAMS = {quarter: "", metric: "volume", q: ""};            // name -> default
const URLQ = new URLSearchParams(location.search);
const getParam = k => URLQ.get(k) ?? PARAMS[k];
function setParam(k, v) {
  if (v == null || v === "" || String(v) === PARAMS[k]) URLQ.delete(k); else URLQ.set(k, v);
  const s = URLQ.toString();
  try { history.replaceState(null, "", location.pathname + (s ? "?" + s : "") + location.hash); } catch (e) {}
}
// on load:   select.value = validOrDefault(getParam("quarter"));   on change: setParam("quarter", select.value); render();
```
Template: `PARAMS` (155), `getParam` / `setParam` (183); wired to `?q=` (table filter), `?roll=` (window), `?sort=` and `?dir=`.

## 7. Theme: a versioned stylesheet, light and dark

**When:** always. Every page links one theme version (`themes/README.md`: SRS Default, or SRS Finance for
trade-ops, fund and finance pages; ask the user when the request does not say). A version never changes once
published (ADR 0013), so a page keeps its look until its owner moves it to a newer version.
A dashboard that is a bright slab at night, unreadable grey on white, or in its own colours is broken.

This section is the SRS Default theme. SRS Finance carries its own rules in `themes/srs-finance.html`.

**Rule** (ADR 0013; spec of v1: `infra/docs/specs/2026-10-20-shared-dashboard-theme.md`)
- **Link the theme; do not paste a copy of it into the page.** In `<head>`, in this order: the template's small inline
  `@layer srs-fallback` block (tokens only, so a downloaded or offline copy stays readable), then
  `<link rel="stylesheet" href="/~srs/themes/srs-default/v1/theme.css">`, then
  `<script src="/~srs/themes/srs-default/v1/theme.js"></script>`, then the template's local-preview loader. Both
  files are repo-owned (`infra/s3-proxy/themes/`), built into the site's server and frozen per version; nobody
  uploads them. Page-specific CSS goes in a plain `<style>` after the link and uses
  the tokens (`var(--card)`, `var(--muted)`). Do not restyle the page by editing the fallback.
- **The page owner can change any colour on their page.** The theme is a starting point, not a lock. When
  the owner asks for a different colour (a series, the accent, the background), override that token in the page's
  `<style>` after the theme link. theme.css sits in the `srs-theme` cascade layer, so the page's unlayered rule
  wins without `!important`. Give both modes, and keep each series on its slot so its meaning does not change:
  ```css
  :root { --series-6: #e8710a; }                                       /* light */
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --series-6: #e65c00; } }
  :root[data-theme="dark"] { --series-6: #e65c00; }                    /* dark, forced */
  ```
  Then run `validate_palette.js` on the page's full series set in both modes and tell the owner what it found. If
  it fails, explain which pair collides and offer a passing alternative, but the owner's choice stands. Note the
  override in the sidecar body's "Good to know" so the next editor knows it is deliberate. A theme version is
  frozen: a change to the theme itself ships as a new version, by PR.
- **Tokens.** Base: `--bg` (page), `--card`, `--line`, `--text`, `--muted`, `--accent`, `--on-accent`, `--hl`
  (highlighted row), `--hover`, `--up`, `--down`, `--track` / `--seg` (segmented control), banners `--warn-*` /
  `--bad-*`. Charts: `--series-1` to `--series-6`, `--grid`, `--axis`, `--radius-bar`. Font: `--font`
  (SF on Apple devices, Inter elsewhere). theme.css holds the light values on `:root` and the dark values under
  both `@media (prefers-color-scheme: dark)` and `:root[data-theme="dark"]`; `data-theme="light"` forces light.
- **Components** come with the theme: `.page-header` (sticky, blurred), `.card` (14px corners, soft shadow in
  light, no border), `.seg` (segmented control: buttons with `aria-pressed`, the selected one raised; use it for
  page-level choices such as entity, granularity or the rolling window), `.pill` (accent-coloured primary
  action), `.btn` (quiet icon button), tables (`tr.current` / `tr.hl` for the highlighted row), `.up` / `.down`.
- **Light / Dark belongs to the site's frame.** On apps.srsinvest.com the page sits in the site shell; the
  top bar's icon (Auto / Light / Dark) owns the choice, and the frame stamps the theme on the page's `<html>`
  (`data-theme`, from first paint) and sends every change. theme.js follows it and fires `srs:themechange`, and
  theme.css hides the page's own switch there. Outside the frame (local preview, a downloaded copy) the
  template's Auto / Light / Dark `.seg` (`data-theme-switch`) shows and theme.js keeps the choice in
  `localStorage` under the site's key `srs.portal.theme` (the only thing a page should keep there).
  - Style both modes through `data-theme` (the override pattern above), never `@media (prefers-color-scheme)`
    alone: the media query is the OS, and the viewer may have chosen the other theme.
  - Never add a switch of your own, never set `color-scheme` (theme.css sets it from `data-theme`; a page-level
    value would leave native controls and scrollbars in the wrong theme), and never read or write the
    `srs_theme` URL parameter: it is the frame's, and the site drops it from every link.
- **Charts re-read colours on every theme change.** Canvas does not read CSS: build every colour (series, ticks,
  grid, tooltip) from the variables each time the chart is drawn (the template's `theme()`), and redraw on the
  `srs:themechange` event theme.js fires (the template's `onThemeChange`, which also covers the OS flipping when
  theme.js is missing). Keep the legend hide state across the redraw.
- **Series colours: `--series-1` to `--series-6`, each series on a fixed slot set in the chart's config** (its
  position, in order, unless a role below gives it a slot). Never cycled, never by rank, never re-assigned when a
  filter hides a series. Light mode steps differ
  from dark for some slots; a series keeps its slot (and so its hue) in both modes. Seven or more series: fold the
  rest into "Other" or use small multiples.
- **The up / down colours are for text only** (`--up`, `--down`), never a series, never a fill, and always
  with a sign or arrow beside the colour (`+2.4%`, `-1.1%`, `▲ accelerating`), so colour never carries meaning
  alone. The palette has a red series (slot 4) and an orange (slot 6) that sit close to `--down` (spec section
  6, revised 2026-10-24); the sign or arrow is what keeps a down number from reading as that series, so never
  drop it. Two series that are "good vs bad" (actual vs consensus) are still two ordinary slots.
- **Roles by convention:** when a chart compares a model or signal with what was reported, fix the signal on
  slot 1 (blue) and the actuals on slot 6 (orange) in the chart config, whatever their position; give an estimate
  or nowcast its own slot and a dotted line, and consensus a dashed line.
- **Secondary encoding from slot 3 on.** The six slots pass the dataviz validator on adjacent pairs, but not on all
  pairs: gold and orange (slots 2 and 6) collapse for red-green colour-blind readers and are close for everyone,
  and in dark mode red and orange (slots 4 and 6) are close too. A chart with three or more series that cross
  (lines, scatter) also needs dashes, point styles or direct labels, plus the legend and a table, and must not
  depend on telling slot 2 from slot 6, or slot 4 from slot 6, by colour.
- **Marks.** Bars get a 4px rounded data end and a square baseline (`borderRadius: theme().barRadius,
  borderSkipped: "start"`); lines 2px (2.5px for a rolling line over faint raw values); a recessive grid
  (`--grid`, no vertical gridlines on a category axis).
- **Any colour you add or change** (a diverging scale, a highlight, an owner's override) goes through the `dataviz`
  skill's `validate_palette.js`, against the card colour of each mode (`#ffffff` light, `#1c1c1e` dark), and the
  result goes to the owner. A colour you add on your own initiative must pass; an owner's explicit choice stands.
- Check both modes before publishing: no unreadable text, no invisible series, the chart redraws when you click
  Light and Dark (the page's switch in local preview; the top bar's icon once it is on the site).

```js
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const t = theme();   // {series: [--series-1..6], axis, grid, card, text, line, font, barRadius}
sets.push({label: "Volume", data: vals, backgroundColor: t.series[0], borderRadius: t.barRadius, borderSkipped: "start"});
onThemeChange(renderChart);   // srs:themechange from theme.js, or the OS media query without it
```
Template: the `srs-fallback` block and the theme `<link>` (lines 55 to 75), `theme` (170), `onThemeChange` (176),
`renderChart` (272).

## 8. Readable by agents (the page tool)

**When:** always. SRS MCP's `page` tool opens a page in a headless browser, reads it as an element tree
(headings, controls, legends, table headers) and clicks, selects and types by ref; Insight Agents use it to
browse a dashboard and capture its panels for an email. The template already does all of this; keep it on a
hand-built or customised page.

**Rule**
- Every chart and table is a `<section class="card">` that opens with an `h2` or `h3` naming it. The tool treats a
  heading's ref as its whole panel, and that is what a capture takes. A title drawn on the canvas is not one.
- Controls are native and labelled: `<button>`, `<select>` with a `<label>`, `<input>` with a `<label>` or
  `aria-label`. Toggles carry `aria-pressed`; tabs carry `role="tab"` and `aria-selected`. Never a `div` with a
  click handler.
- Legends are Chart.js's own (the tool reads it from the chart object, as it does ECharts and Plotly legends) or
  HTML buttons with `aria-pressed`. Never a legend painted by custom canvas code: the tool cannot list or click it.
- The page's headline figures are in text (a KPI tile, a table, a caption); a tooltip adds detail (pattern 4). No
  control sits only in a hover menu.
- Same data and URL, same page: the same panels, rows and legend items in the same order and state. Defaults come
  from the data or the URL, never the clock, `Math.random()` or `localStorage`. The tool hashes the tree to check
  that a replay reached the same page, and refuses a ref when it did not.
- Page-wide selections live in real query parameters (pattern 6), so the agent can open a state directly.

**What an agent sees.** Only the page's own folder: the renderer serves nothing else, so data fetched from an API or
another folder is blank to it. An Insight Agent sees the page as rendered from its own folder, and gets as data
only the files beside it that its subscription puts in scope. Pages under `trade-ops/` cannot be subscribed to.

## 9. Section markers for subscriptions

**When:** every card or panel someone could want emailed, and every chart inside one. Dashboard Subscriptions
(`/dashboard-subscriptions/`) emails images of marked sections on a schedule, and finds them by marker only:
never by position, selector or heading text, so adding a card above one cannot change what gets sent.

**Rule** (design `infra/docs/specs/2026-11-03-dashboard-subscriptions-design.md`, "Page markers")
- Put `data-srs-section="<id>"` on the element that already wraps the section (the card, the panel); never add a
  wrapper just for it, which can break a grid. Ids are short, lowercase kebab-case, unique on the page, and name
  the content, not the position (`ccu-daily`, not `chart-2`).
- **Never rename or remove an existing marker**, even when retitling or moving the card: a subscription may be
  using it and will email that section as missing. A section that is gone for good: tell the owner, who checks
  Dashboard Subscriptions first.
- Markers nest: mark the panel and each chart in it, and each is its own image.
- No title attribute: the picker names a section by its first `h1`–`h4` (a picker or button inside the heading
  is left out, unless it is the whole heading), else its id, and the email does not
  print it (the image shows the heading). Put the marker on an element that contains its heading, a nested
  chart's caption included. A section with no heading (a KPI row) shows by its id and emails without one, so
  give it an id that reads as a name; a subscriber can still add a heading as the block's title.
- A section that wraps one chart takes that chart's canvas id (`data-srs-section="ccu-daily"` around
  `<canvas id="ccu-daily">`): one name to keep track of. The canvas id stays the script's handle, so never derive
  the section from it.
- `data-srs-hide` on controls inside a section (pickers, buttons), so the emailed image shows the chart alone.
- A section built in JavaScript sets the marker in code from a stable key, never from its title or index.
- A subscription sees only the page's default view plus its URL query: a view a subscriber will want emailed
  belongs in the URL, not `localStorage` (pattern 6).

```html
<section class="card" id="chart-card" data-srs-section="volume">
  <div class="card-head"><h2>Weekly volume <span id="as-of"></span></h2>
    <div class="controls" data-srs-hide>… <button type="button" class="btn" data-fs="chart-card">&#x2922;</button></div></div>
  …
</section>
```
```js
wrap.dataset.srsSection = block.key;   // a block built in code: its stable key
```

## Checklist before shipping
- Every card and chart a reader could want emailed has a `data-srs-section`; no existing marker was renamed or
  removed; its controls carry `data-srs-hide`.
- Raw faint plus rolling line, window in the label; both on the same axis.
- Table headers sort (first click: numbers high to low); missing values last.
- Legend click hides and shows a series; hidden state survives a theme or window change.
- Hover shows every series at that x, formatted, with a full-period title.
- Each chart card has a full-screen button; Esc exits; the chart refills the screen.
- Reload with `?q=...&roll=...` restores the view; the plain URL is clean.
- Every view a subscriber will want emailed survives this test: click its control, copy the URL into a private
  window, and the same view opens. One that fails can only be emailed at its default.
- Open it with the system set to light, then dark, then click Light and Dark in the header: no unreadable text, no
  invisible series, and every chart redraws in the new colours.
- The page links one theme version's `theme.css` and `theme.js`; any colour of its own is a token override the owner
  asked for, in the page's `<style>` after the link, with both modes and a "Good to know" note; series use
  `--series-1` onward in order; `--up` / `--down` appear only as signed text.
- Run the `dataviz` skill's palette validator on any colour you added
  (`node scripts/validate_palette.js "<hex,...>" --mode light --surface "#ffffff"`, then `--mode dark --surface
  "#1c1c1e"`). Fix every FAIL in a colour you chose; for a colour the owner chose, report the FAIL and the
  alternative, and keep their choice if they confirm it.
- Every chart and table card opens with a heading; every control is a native, labelled element with
  `aria-pressed` / `aria-selected` where it toggles; legends are Chart.js's own or HTML buttons; headline figures
  are in text, not only in a tooltip.
- Two loads with the same data and URL show the same panels, rows and legend items, in the same order and state.
