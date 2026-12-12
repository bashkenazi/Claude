# Thesis watch (Bobby Tech Daily → Stocks → Thesis watch)

Each thesis claim (the META thesis-owner tenets, plus key variables from a deep dive) is tied to one number we can check. Each claim has:
- a green and a red threshold;
- a source and a check cadence;
- kill criteria for the position.

## Files
| File | What it is |
|---|---|
| `SKILL.md` | The `thesis-watch` skill (also saved to Bobby's SRS skills): seed and check modes, document shape, status rule, alerts, sources |
| `page/tw-tab.js` | The page code, published as `li/tw-tab.js`. It is loaded by `li/li-tab.js` and adds a "Thesis watch" sub-tab on each Stocks page (`#stocks/<key>/tw`), with a board of all watched names |

## Data
Tech Daily database collection `thesis_watch`, one document per Stocks key. The skill writes it; the page reads it live.

## Schedule
The scheduled task "Thesis watch check" runs weekdays at 07:47 ET in a fresh cloud session. It:
- pulls the readings that are due;
- updates the documents;
- sends Bobby one Slack DM only when a claim changes state or a kill criterion trips.

## Status rule
For a "higher is better" metric (mirrored for "lower is better"):
- 🟢 at or above the green threshold, 🟢🟢 more than half the threshold gap above it;
- 🔴 at or below the red threshold, 🔴🔴 more than half the gap below it;
- neutral in between.
