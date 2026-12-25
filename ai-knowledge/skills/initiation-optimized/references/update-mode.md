# Update mode: what changed since the last deep dive

Use when Bobby says "update deep dive on X", "refresh the deep dive on X" or "what changed on X", or asks for a deep
dive on a name whose `init` tabs are under 120 days old (Step 0 item 4b). The goal is the same report, current, at a
fraction of the cost, plus a clear account of what changed.

## Steps

1. **Previous run.** `ArtifactData get` collection `stock_deep` for the key. The `init` note gives the previous date
   (`Initiation (YYYY-MM-DD)`); the `init-mgmt` reading tracker lists what was read. If the old run folder still
   exists, re-read its notes files. If neither exists, run a full deep dive and say why.
2. **Window.** From the previous run date to today. Our own work (W8) and the numbers (Step 2) are always refreshed
   in full; they are cheap.
3. **Workers.** Launch only the streams with new material in the window: run the free searches first
   (`alphasense_doc_search`, Outlook and Slack searches, `srs_documents` listings) and skip a stream with nothing new.
   Never re-read a document the previous tracker marks as read.
4. **Skills.** Re-run only the sweep skills that are stale by their own "Done if" rule.
5. **Rebuild the report.** Start from the previous values: copy the previous run's `<ticker>_report.py` if it exists;
   otherwise rebuild each field from the existing tabs. Change only what the new material changes. Keep the debate
   timeline and extend it by the new months. Keep the previous tenets unless the new material breaks one or Bobby
   edited them (in chat or on a newer Revised page), and re-rate every tenet's conviction.
6. **Delta.** Fill `DELTA_SINCE`, `DELTA_SUMMARY` and `DELTA_DATA`: for every key variable, the rating and price,
   each our-vs-consensus gap, each tenet's conviction and the overall conviction, each bull and bear point and each
   key question, show Before and Now when they differ and why (source, date). Lead `DELTA_SUMMARY` with the one
   change that matters most.
7. **Publish** as Step 5 (with `--prev`), which puts the `Init · Changes` tab first. Hand the changed claims to
   thesis-watch. Report back with the delta first.
