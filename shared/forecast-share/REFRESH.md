# AI build forecast (shared copy): weekly refresh

Artifact: "AI build forecast", slug `ee4034b8-9410-4a93-a23f-7147bd55ed28`. It is a standalone, read-only copy of the Bobby Tech Daily Forecast tab. It has no link to Tech Daily and no database.

Refresh it after the "AI forecast (weekly)" task has updated Tech Daily (Mondays):

1. From Bobby Tech Daily (`1c5dbf57-f845-4522-a1af-9ad046ecd7b9`), read `fc/forecast.json`, `fc/fund.json` and `fc/dp/*.json` (accel, capex, dram, fund, gap, lps, nand, rent, units).
2. Copy them over the files of the same name in `fc/` here.
3. If `fc/forecast-tab.js` changed in Tech Daily, copy it again and redo the shared-copy edits listed in its header comment: data from files only, no database reads or writes, localStorage keys `td-fcs` / `td-fcs-adj`, no ratings filter, plain `#section` hashes.
4. Republish the files to the slug above (patch mode). Leave who can see it unchanged.

Never write to Tech Daily as part of this refresh.
