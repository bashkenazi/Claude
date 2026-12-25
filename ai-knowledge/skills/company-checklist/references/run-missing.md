# Run what's missing: gap to skill map

Read the gaps from `scripts/checklist.py score` (already sorted: initiation-required first, then
initiation-expected, then the rest). For each gap, look up the skill below. One skill often closes
several items, so group by skill and run each skill once.

## Order

1. **Numbers base** (other skills read their output): quarterly-review, then qr-cases-valuation.
2. **Independent data pulls** (can run in parallel, up to 3 at a time): operating-comps,
   meta-numbers, meta-street, meta-technicals, insider-selling, thirteenf-tracker, meta-altdata,
   industry-cycle, supply-demand, analyst-day, meta-readthrough, srs-documents (filings review),
   alphasense-expert-calls / alphasense (expert calls and broker research).
3. **Synthesis** (reads 1 and 2): thesis-builder, thesis-watch, elevator-pitch.
4. **initiation-optimized** only when 10 or more items are still todo after steps 1-3, or Bobby asks
   for a full initiation: it covers the business, competition, filings and write-up items in one pass.
5. Re-run the checklist (fill mode) so the page shows the new state.

## Item to skill

| Items | Skill | Notes |
|---|---|---|
| q2 | quarterly-review | QR from the SRS model; required for an initiation |
| q8 | qr-cases-valuation | the only source for q8: multiples, upside, downside, reward to risk |
| q1 | read the analyst folder model and grade it (references/model-grade.md) | analyst responsible comes from `stock_owner/KEY` |
| c5, c4, i4 | operating-comps | peer operating comps from Visible Alpha |
| q5 | quarterly-review / SRS model vs consensus | our numbers vs Street, % by year |
| q6, s3 | meta-street | revisions, ratings, PT dispersion |
| s2, s6 | meta-technicals | annotated 2-year chart, crowding |
| s6 | thirteenf-tracker | 13F holders |
| o1 | insider-selling | Form 4, 10b5-1, % of holdings sold |
| a4 | meta-altdata | alt data and Asia data; list every dataset we hold |
| y1, y2, y3 | industry-cycle | cyclicals only; mark the section n/a otherwise |
| i8 | supply-demand | only where a model exists or should exist |
| r3 | meta-readthrough | supplier map |
| n3 | analyst-day | only if an analyst day was held in the last 3 years |
| n1, n2, n10 | management-prep, meeting-prep | commentary log by variable, guidance record, question log |
| r4, m1, m3, k1, r2, o2, o3 | srs-documents | 10-K, 10-Qs, proxy; filings review |
| r5, n5 | Canary tools (accounting flags, management background) | direct tool calls, no skill |
| a2 | alphasense-expert-calls, bwg-digest, alphasense | expert calls; log them in the call-notes DBs |
| s5 | alphasense (broker research), web | research and news, past 1-2 years |
| b1-b3, v1-v4, c1, c3, e1, e2, i2, i4, r1 | initiation-optimized | the deep dive covers these |
| q9 | FactSet prices (3-month volume × price) | direct tool call |

## Items only a person can close (who = H)

a1 analyst calls, a3 management calls, a5 current or former holder, n6 does IR manage Street numbers. Do not run anything for these. List them as a to-do with the next step: check
call notes (meta-call-notes, Notion call-notes databases) first, since the call may already have
happened and just not be logged; if not, suggest the corporate-access skill to request the meeting.

## Before running

Show the plan as a short table (skill, items it closes, required for initiation yes/no) and ask
once, unless Bobby said run, go, or clicked Run what's missing. Then run without stopping between
skills. Report each skill's outcome: ran, failed (with the reason), or skipped (with the reason).
