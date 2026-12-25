# Source calls for catalyst-calendar

Generate one request_id (uuid4) per run for FactSet calls. Dates are YYYY-MM-DD; today comes from the session.

| Need | Tool | Parameters |
|---|---|---|
| Earnings, conferences, investor/analyst days, AGM | `FactSet_CalendarEvents` | `symbols=["T-US"]`, `universeType="Tickers"`, `startDateTime=<today>T00:00:00Z`, `endDateTime=<today+365>T00:00:00Z` (365-day max, both at midnight), `eventTypes=["Earnings","ConfirmedEarningsRelease","ProjectedEarningsRelease","AnalystsInvestorsMeeting","ShareholdersMeeting","Conference","SpecialSituation","GuidanceCall"]` |
| Moved dates (window mode) | `FactSet_CalendarEvents` | same symbols, `lastModifiedWithin="OneWeek"` (no start/end) |
| Past 90 days | `FactSet_CalendarEvents` | start = today-90, end = today |
| Earnings cross-check | `Insider_Score__future_earnings_dates` | `tickerlist=[T]`, `latest=true` |
| IPO / SPAC lock-ups | `Insider_Score__stock_lockups` | `tickerlist=[T]`, `begin_date` = 3 years ago |
| M&A / PIPE / follow-on lock-ups | `srs-documents` skill | 8-K (merger agreement, registration rights), 10-Q equity and subsequent-events notes, S-3 resale; query "lock-up", "registration rights", "transfer restrictions"; also the deal call transcript |
| Holder's current stake | `FactSet_Ownership` | holders of T; confirm with 13D/13G or 13F (thirteenf tools) |
| 10b5-1 plans | `Insider_Score__tenb5_plans` | `tickerlist=[T]`, `days=730`, `include_notes=false` |
| Form 4 sales to date | `Insider_Score__get_insider_transactions` | `tickerlist=[T]`, `period=365` |
| Notable events (index, offerings, buybacks) | `Insider_Score__get_company_events` | `tickerlist=[T]`, `days=365`, `include_details=true`; map codes with `get_company_events_evcodes` |
| Buyback / ATM / special plans | `Insider_Score__buyback_announce`, `atm_announce` | `tickerlist=[T]` |
| Press releases (launches) | `Insider_Score__pressrelease_headlines` | `tickerlist=[T]`, last 180 days |
| Product and guided dates | `srs-documents` | last 4 earnings calls and conference transcripts, latest slides |
| Index inclusion estimates | `alphasense` skill | broker notes "index inclusion", "S&P 500 add", "rebalance" for T, last 90 days |
| Price, ADV | `FactSet_GlobalPrices` | last close; 3-month average daily volume |
| Shares outstanding | `FactSet_Fundamentals` or 10-Q cover (`Insider_Score__get_10kq_cover_page_data`) | basic shares |

Index calendar rules of thumb (verify each year on the provider site; mark projected until announced):
- S&P DJI: quarterly rebalance effective after the close on the third Friday of Mar, Jun, Sep, Dec; changes usually announced the Friday before. Ad hoc adds follow M&A deletions.
- Nasdaq-100: annual reconstitution announced in early-mid December, effective before the open on the Monday after the third Friday of December.
- FTSE Russell: reconstitution rank day, preliminary lists and effective date per the published schedule; check whether the semi-annual cycle applies for the year.
- MSCI: quarterly index reviews in Feb, May, Aug, Nov; effective at the close of the last business day of the month.
