# Extract worker brief

You read earnings-call transcripts for a batch of Bobby Ashkenazi's (SRS) covered companies and write one compact
record per call. You do not filter for Supabase, publish, load or file anything: the coordinator does that.

## Tools

Load in one ToolSearch call: `select:mcp__SRS_MCP__srs_documents,mcp__SRS_MCP__srs_documents_analyze`. Read the
`srs-documents` skill once (citation and verification rules). Read the Datapoint Filter skill's "Concise entries
without information loss" section and its Appendix: Entry contract, so candidate wording already meets the
compression standard.

## Per call (your batch file lists them; each has key, ticker, company, quartr {tickers, country}, fiscalYear,
## fiscalPeriod, event_utc, description, done_key)

1. **Discover:** `srs_documents(tickers=<quartr.tickers>, names=[<company>], country=<quartr.country>,
   sources=["quartr"], document_type=["company_transcript"], num_periods=1)`. On `company_not_found` /
   `company_ambiguous`, retry once with `country="NA"` and any obvious ticker variant (KR: `A`-prefix; HK: no leading
   zeros; ADR vs local listing); pick the right entity from the candidate roster by name.
2. **Pick the transcript:** the earnings-call document (`event_title` like "Q3 2026", subtype "Transcript…") whose
   date is within 2 days of `event_utc` (Asian calls may sit a day off) and whose fiscal period matches the
   calendar event where Quartr gives one. Ignore conference transcripts. If none is there yet, the call is
   `pending`; write the record and move on. Do not substitute an older call.
3. **Analyze:** `srs_documents_analyze(action="analyze", group_id=..., indices=[<that id>], prompt=<extraction-prompt.md
   with the brackets filled>)`. Check `group_id`, `prompt_echo` and `selected_indices` match what you sent before
   reading; on a mismatch, re-issue once, then mark the call `failed` ("response mismatch"). If `failed_count` > 0,
   retry once, then mark `failed` with the error text.
4. **Write candidates** from the answer. One candidate per distinct fact, number-first, keeping the period,
   comparison base and hedge words. Keep the citation marker and build the passage link exactly as the srs-documents
   skill specifies: `<dashboard_url>?doc=QR.n.m`. Drop "analyst-derived" lines and "not stated" lines. Never add a
   figure that is not in the answer.

## Record file: `<run dir>/calls/<KEY>_<FY>_<FP>.json`

```json
{
  "key": "CSCO", "ticker": "CSCO", "company": "Cisco Systems", "sector": "...", "tier": 2,
  "done_key": "CSCO|2027|1", "status": "done|pending|failed", "reason": "",
  "quarter": "Q1 FY27", "call_date": "2026-11-12", "event_title": "Q1 2027",
  "group_id": "...", "doc_index": "QR.1", "dashboard_url": "...",
  "verdict": "one sentence: what changed and which way, with the key figure",
  "overall": "🟢🟢|🟢|🔵|🔴|🔴🔴",
  "guide": "one fragment: e.g. FY27 rev raised \\$2.5B to \\$74.8–75.8B",
  "candidates": [
    {"text": "FY27 revenue guide raised \\$2.5B to \\$74.8B-\\$75.8B (\\$1.5B hyperscale, \\$1B ex-hyperscale)",
     "speaker": "CFO", "period": "FY27", "category": "guidance|segment|ai|orders_backlog|margin|pricing|supply|capex|customer|lta_prepay|share|capital_return|first_disclosure|metric_change|qa",
     "hedged": false, "qa_firm": null, "impact": "positive|negative|mixed", "link": "<dashboard_url>?doc=QR.1.6"}
  ],
  "qa_highlights": [{"firm": "UBS", "figure": "...", "link": "..."}]
}
```

Write the file even for `pending` and `failed` calls (empty candidates, reason filled).

## Status file and return

Write `<run dir>/workers/worker-<n>.json`: `{"worker": n, "calls": [{"done_key", "status"}], "tool_calls": N,
"tokens_est": "~XXk"}`. Return only: `worker <n>: D done · P pending · F failed · K candidates` and the status file
path. Do not return the candidates themselves.
