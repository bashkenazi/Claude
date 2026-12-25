# Formatting standard for the quarterly review (Bobby, 2026-12-13)

The same rules are in Notion: OpenClaw Agent Feedback, Quarterly Review Feedback, "Formatting standard". The page code applies them for every company, so a new company only needs the right `u` (unit) on each row.

## Rules

- **Drivers in blue font.** Every driver Bobby can change is blue in every case: an input in My base and My downside, read-only blue text in the analyst cases, bold blue in the PDF. Nothing else is blue except guidance rows.
- **Wrap text; columns never widen.** Fixed widths (screen: label 210px, periods 66px; PDF: label 128pt, the rest split evenly). Labels and text wrap; text cells clip at 4 lines with the full text on hover; numbers right-aligned. Guidance and comment cells: 45 characters or fewer, at most two pipe segments.
- **Numbers:** US$ m 100 or more with no decimals, below 100 one decimal; % one decimal; EPS two decimals. Negatives in parentheses. Beats and gaps signed: +5.3% / (5.4%) for $ lines, +1.2pts / (1.2pts) for margins. nm when the base is negative or a change is beyond ±200%.
- **Columns:** last 8 reported quarters, next 4 estimate quarters, last 2 reported fiscal years, next 3 estimate fiscal years (3Q27A / 4Q27E / FY28E).
- **Consensus under each key line:** "Consensus (VA)", "Consensus y/y" ($ lines; vs last year's actual, or last year's consensus if not reported), "Beat (A) / gap (E) vs consensus". Visible Alpha overwrites consensus with the reported figure after a print, so a reported column that matches exactly is blank; past beats come from the analyst sheet's beat rows, which stay as Gd rows. The sheet's own consensus level rows are dropped (`dropQrCons: /^consensus/i`).
- **Guidance:** "Gd:" rows, italic blue, in the column of the call that gave it. FY guides are number rows by call, revisions marked ↑/↓, reiterations (reit.).
- **Management commentary:** one row per topic from the latest call, "Comment:" prefix, italic grey, in the call's column.
- **Colour:** screen beat and gap rows green/red (Tech Daily). PDF has no green or red: navy header #1F3864 (white bold), section bands #DCE3EE in bold capitals, estimate columns #F2F2F2, navy vertical rules before the first estimate quarter, first fiscal year (heavier) and first estimate year, drivers #1D4ED8 bold, Gd italic #233FBF, comments italic #666666.
- **PDF:** landscape letter, one page wide, header repeats, legend line under the title, footer "SRS · Quarterly Reviews · Internal" with source and page. Hidden rows left out.

## Where the code does it (qr/cases.js)

| Rule | Code |
|---|---|
| Number formats | `nf`, `pf`, `spf`, `ptf`, `fmtU(v, u)`; units `bn` ($m), `p` (%), `pt` (points, a level such as a margin gap), `ps`, `m1`, `n` |
| nm on growth | `gnm` inside `YY`, `QQ`, `G`; a row may return `'nm'` |
| Blue drivers | `isDrv(s, row, c)`; class `dv` (read-only) or `dr` (input); input shows `inDisp(v, u)`, typing accepts 5, 5%, (3) |
| Consensus rows | `consRows(s, row, cols)`, used by the screen and the PDF |
| Column window | `qrWin(I, R)`; override with `PROF.yrs.qr` and `PROF.yrs.qrFy` together |
| Text rows | `qxKind` (gd / cm), `isNumTxt` (right-align numbers), `.clip` (4-line clamp) |
| PDF | `pdfRows` and `makePdf` |

## Fixing the analyst sheet's guidance lines (qr_model/<ID>)

The page names a bare guidance line ("Low", "beat %", "y/y growth") after the last `main` row above it, and `PROF.place` files it by label plus section name. Before publishing, read the rendered QR and fix the doc:

- A guidance block filed under the wrong line (SNOW: product revenue guides under "Total Billings"): move its rows into their own section (`{name, rows}`), make the block's first row `kind: 'main'` with a plain label.
- Cryptic labels: relabel in the doc ("Q - Product Revenue" → "Next-qtr guide · midpoint", "A - Implied EBIT" → "FY guide · implied EBIT").
- Rows that repeat a page line exactly: add their `rid` to `hidden`.
- Long filed text: shorten in `overrides[rid][period]` to 45 characters.
- FY guide by call and commentary: `manual_rows` `{label: 'Gd: …' | 'Comment: …', section, v: {period: text}}`.

## Software (SaaS) template, from SNOW

Product revenue build (NRR, retained vs new-customer revenue, net new customers, customers, >$1m customers, G2K); revenue by region with y/y and % of revenue; RPO, RPO bookings, cRPO, cRPO bookings, deferred revenue, billings; product gross margin; S&M, R&D, G&A as % of revenue; headcount; SBC % of revenue; non-GAAP less GAAP operating margin (`u: 'pt'`); adj. FCF and margin, FCF less SBC, buybacks, net dilution (period-end diluted shares y/y); net cash. No book value. Lines the model only has as history (regions, bookings, headcount, product GM) go in `hist` and in `FLOWS`/`STOCKS`; their estimate columns show "–".
