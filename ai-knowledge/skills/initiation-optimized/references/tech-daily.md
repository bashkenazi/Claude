# Bobby Tech Daily: Initiation tabs on the Stocks page

Bobby Tech Daily is `https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc` (the same artifact as `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`). Its Stocks tab has one page per company, routed as `#stocks/<KEY>/<sub>`. Each company's extra tabs come from the page's shared database, collection `stock_deep`, one document per company (doc id = the Stocks key, e.g. `CRDO`, `000660-KS`; never a space). Every tab in the document shows as a sub-tab with route `dd-<tab key>`, and the page listens to the collection live, so writing the document is enough: never republish the page for an initiation.

An initiation adds up to fifteen tabs, keys starting `init`: Changes since last run (`init-delta`, update mode only), Initiation (`init`), Init · Thesis & conviction (`init-thesis`), Init · Our view (`init-ours`), Init · Business (`init-biz`), Init · Primer (`init-primer`), Init · What moves it (`init-moves`), Init · Guidance (`init-fin`), Init · Inflections (`init-infl`), Init · Competition & share (`init-comp`), Init · Valuation (`init-val`), Init · Bull/bear & risks (`init-debate`), Init · Debate (9 mo) (`init-hist`), Init · Datapoints & experts (`init-dp`), Init · Mgmt & sources (`init-mgmt`). A tab whose fields are all empty is left out. The block format the page renders is `h`, `p`, `note`, `ul` (items with `d` indent and `h`), `table` (`cols`, `rows`) and `toggle` (`title`, `b`); bold, italics and line breaks only. `scripts/to_stock_deep.py` produces all of it from the filled report script.

## Write it

Load `ArtifactData` (through ToolSearch if it is deferred).

1. **Read what is there.** `ArtifactData get` collection `stock_deep`, doc id = the key, with `out_dir` set to the working folder. Other skills keep tabs in the same document (thesis deep dive, tenet ranking, insider selling), so an existing document must be merged, not replaced. Note its `version`.
2. **Is the company on the Stocks list?** Bobby's tier 1-2 names already have a page. A company not on the list gets one automatically when its document carries an `extra` card. If unsure, pass `--extra` anyway; the page ignores it for listed names.
3. **Build** (the script refuses to run while template placeholder text remains, and names the fields):
   ```bash
   python scripts/to_stock_deep.py --script <ticker>_report.py --out <KEY>.json --date YYYY-MM-DD \
     [--prev <the file from step 1>] \
     [--extra '{"name":"SiTime","bbg":"SITM US","tier":2,"sector":"Semis","sub":"Timing","thesis":{"stance":"Buy (initiation YYYY-MM-DD, moderate conviction)","tenets":[]}}']
   ```
   With `--prev`, the other skills' tabs and the document's title, source and `extra` are kept, and only the `init` tabs are replaced (a re-run updates them in place). Put the overall conviction in `thesis.stance` (e.g. `"Buy (initiation YYYY-MM-DD, conviction 7/10)"`); the tenets and their scores are on the Thesis & conviction tab, and `thesis.tenets` stays empty unless the page's tenet format is confirmed.
4. **Write:** `ArtifactData set` (or one `batch` of `set` writes for several tickers) with `file_path` = the JSON, and `if_version` = the version from step 1 when the document existed. If a write is refused for version, re-read, rebuild with `--prev`, write again.
5. **Link:** give `#stocks/<KEY>/dd-init` and `#stocks/<KEY>/dd-init-thesis` on the Tech Daily URL.
