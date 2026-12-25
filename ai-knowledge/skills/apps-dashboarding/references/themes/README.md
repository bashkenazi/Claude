# Themes

Every page links exactly one theme version. When the request does not name one, ask the user which, with a
recommendation: **SRS Finance** for trade-ops, fund or finance pages, **SRS Default** for everything else. There is
no unthemed option.

| Theme | Links | Start from | Look |
|---|---|---|---|
| SRS Default | `/~srs/themes/srs-default/v1/theme.css` + `theme.js` | `../page-template.html` | Apple-style: system font (Inter elsewhere), 14px rounded cards, a six-slot series palette, an Auto / Light / Dark switch in local preview |
| SRS Finance (trade ops) | `/~srs/themes/srs-finance/v1/theme.css` + `theme.js` | `srs-finance.html` | Navy SRS top bar, Spectral headings with the orange square and rule, square panels, top-bordered KPI cards, uppercase navy table headers, square status chips, cyan/orange bars. The look of Reconciliations, Commissions and Trade Confirmations |

## Versions

- A version never changes once published. A page linking `v1` keeps its look until its owner asks to move it; then
  change `v1` to the newer version in both links and check the page in both modes.
- A change to a theme, even one colour, ships as a new version folder in the repo
  (`infra/s3-proxy/themes/<theme>/v<N>/`) by PR, with its hash pinned in `scripts/tests/test_dashboard_themes.py`.
  It is served at `/~srs/themes/<theme>/v<N>/` on apps.srsinvest.com and every content host once merged. Never
  upload a theme file to a bucket, and never paste a theme into a page.
- A colour one page needs is a token override in that page (`../dashboard-patterns.md` section 7), not a new
  version.

## Rules for both

- Light / Dark is the site's, never a page-level switch. SRS Default: dark under the OS media query and
  `:root[data-theme="dark"]`, charts redrawn on `srs:themechange` (`../dashboard-patterns.md` section 7). SRS
  Finance: dark under `:root[data-theme="dark"]` only (no stamp is light, as on the trade-ops pages); its
  `theme.js` fires the same `srs:themechange` when the frame changes the theme.
- Never mix the two on one page: their tokens differ (`--text`, `--muted`, `--series-*` against `--tx`, `--tx2`,
  `--cyan`, `--orange`).
- Any colour you add or change goes through the `dataviz` skill's `validate_palette.js` in both modes, and the
  result goes to the owner; the owner's choice stands.

## Token reference

`srs-default.v1.css` and `srs-finance.v1.css` here are byte-for-byte copies of the published v1 stylesheets, for
reading token names and values. They are reference only: pages link the hosted files.
