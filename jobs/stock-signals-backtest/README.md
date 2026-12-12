# Stock signals backtest (Bobby Tech Daily → Leading indicators)

For each of 144 Tier 1-2 names: which signals came before the stock beat or lagged the other names over the next 13 and 26 weeks, and what marked the end of its trends. The signals are price trend, RSI, revisions, forward P/E against its own history and UBS crowding.

## Where it shows
- **Each stock** (`#stocks/<key>/leadind`): "Stock signals backtest" is the default view. A switch at the top also offers "Fundamental leading indicators".
- **All stocks** (`#leadind`, section "Stock signals backtest"): a table of which signals work across names, plus a board of every stock you can filter and sort.

## Files
| File | What it is |
|---|---|
| `build_bt.py` | Turns the Snowflake export into `bt.json` (statistics, trend runs, markers, current read) |
| `page/bt-tab.js` | The tab's code, published as `li/bt-tab.js` |
| `REFRESH.md` | Step-by-step weekly refresh, followed by the scheduled task "Stock signals backtest refresh" |

`li/li-tab.js` on the artifact loads `li/bt-tab.js`. It adds the switch on each stock's page and the "Stock signals backtest" section on `#leadind`.

## Data (Snowflake, schema `SRS_ANALYSTS.BOBBY_ASHKENAZI`, role MCP_ANALYST)
These are views, so they update by themselves as the vendor tables update:
- `LI_BT_MAP`: stock key → Visible Alpha ticker → Bloomberg ticker (144 names).
- `LI_BT_W`: weekly Friday closes from `SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_DAILY_MARKET_DATA_V`, split-adjusted, local currency, from 2007.
- `LI_BT_KPI`: the revenue and EPS KPI used for each name (`VISIBLE_ALPHA_METADATA_V`).
- `LI_BT_FWD`: next-12-month consensus as of each week. It blends fiscal year y and y+1 by the fraction of the year left, using `VISIBLE_ALPHA_CONSENSUS_HISTORY_V` and the fiscal calendar.
- `LI_BT_P`: the weekly panel of signals and targets, with crowding from `SRS_MCP.SOFTWARE.UBS_CROWDING_HUB_DAILY_V1`.
- `LI_BT_STATS`, `LI_BT_TREND`, `LI_BT_MATURE`: the same statistics computed in SQL, for checking the build.
- Stage `LI_BT_STAGE` (server-side encrypted) holds the JSON exports.

## Method
- Every signal is ranked against the next 13 weeks' log return minus the equal-weight return of all covered names (Spearman rank correlation).
- The t-stat uses n/13, because 13-week windows overlap.
- Verdict:
  - works: |t| ≥ 2 and the same sign in both halves of history;
  - weak: |t| ≥ 1.3 and the same sign in both halves;
  - otherwise no edge.
- Out-of-sample spread: top and bottom fifths are set on the first half of history and measured on the second half.
- Trend runs: 13 or more weeks above or below the 40-week average. The top or bottom is the extreme close inside the run.
- Exhaustion and bottoming markers: signal extremes inside trends already 26 or more weeks old.
- Current read: the stock's working or weak signals that sit in their top or bottom fifth today, weighted by |t|.

## Known gaps
- Compeq (2313 TT) has no Visible Alpha price feed.
- NBIS history starts 2024-10-25; earlier prices are Yandex.
- Revision history mostly starts 2021-22: revenue for 85 names, EPS for 73.
- Crowding covers software names only.
- 13 signals are tested per stock, so expect about one false "weak" result per stock by chance.
