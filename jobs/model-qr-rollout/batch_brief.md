# Tier 2/3 model QR batch brief (shared by batch agents)

Run Bobby Ashkenazi's (SRS) model quarterly review for your assigned tickers and save each to Bobby Tech Daily.
1. Invoke the skill `bobby-ashkenazi:model-quarterly-review` (Skill tool) and follow it, with the changes below. Scripts are in the skill's base directory.
2. Work folder: scratchpad/qr_<batch>/ (scratchpad = /tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad). Copy the skill's references/supplements/ AND scratchpad/qr_t1/supplements/ into your folder first; write new supplements there.
3. Model locations: scratchpad/rr/models_found.md (folder, file, QR sheet #). If lastModified is "n/a" or says "newest in search index", list the folder and confirm the highest version before reading.
4. Microsoft 365 calls strictly sequential. Another batch agent uses the same connector; on HTTP 429 wait ~60s and retry.
5. LIGHTER filings check for Tier 2-3 (Bobby's choice): one srs_documents_analyze pass on the latest earnings call / release only, asking for (a) reporting-basis changes (new or recast segments) and (b) next-quarter and full-year guidance. File only those, plus hide old-basis rows. Skip customer/KPI deep dives.
6. Visible Alpha: pull consensus for revenue and EPS only (va_company_data kpi_data with min_year to keep output small), merge with scripts/qr_consensus.py. If the model already carries VA rows, keep them.
7. Doc ticker = the Companies DB "Ticker" given in your list (doc id = ticker with non-alphanumerics as "_"). Bobby Tech Daily = https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc, collection qr_model. Check whether a doc exists first (get); pass if_version if so. Save in ArtifactData batches of up to ~8 docs as you go (so a container restart loses little), each batch ≤ 1 MiB.
8. Keep progress in scratchpad/qr_<batch>/progress.md (one line per ticker: done/failed + note) so a restart can resume.
9. No PDFs. Do not touch tickers outside your list.
10. Final reply: the skill's report-back table (ticker | model file (analyst, saved) | last reported | rows | note), standard lines each model lacks (one line per ticker), failures. Also write it to scratchpad/qr_<batch>/report.md and new model locations to models_additions.md.
11. Other batch agents write read_resource dumps to the same tool-results folder: always copy a dump by its exact filename from the tool result, never "newest file", and check the dump's tab title matches your ticker.
12. qr_t2b/fix_hdr.py and fix_seq.py fix models whose header labels are mistyped (e.g. "2024 Q3" for 3Q25) or use an unrecognised layout; reuse them if needed.
