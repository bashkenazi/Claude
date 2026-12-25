# Extraction prompt (srs_documents_analyze)

Fill the brackets and pass this as `prompt` with `action: "analyze"`, `indices: [<the one QR id>]`. Always name the
company and the quarter: the tool answers per document and the name anchors it.

```
[Company] ([TICKER]) [Qn FYyy] earnings call held [YYYY-MM-DD]. List every quantified, forward-relevant datapoint
management stated, one per line, figure first, with the period, the comparison base and the speaker's role, quoting
numbers and hedge words ("expects", "targets", "roughly", "about") exactly as stated. Cover: guidance (next quarter
and full year, the prior guide and the size of any raise or cut); long-term targets restated or changed; segment,
product, geography and end-market growth; AI revenue, AI orders and AI backlog; orders, backlog, RPO, book-to-bill;
gross and operating margin drivers with figures; pricing actions; supply constraints, lead times, inventory,
capacity and utilization; capex and capacity decisions; customer concentration and named customers or partners;
LTAs, prepayments, deposits and purchase commitments; competitive share statements; capital return. Then list
first-time disclosures, and any metric management stopped disclosing or redefined. Then list the 3 analyst Q&A
exchanges that revealed the most new information, each with the questioner's firm and the answer's key figure.
Mark anything an analyst computed rather than management stated as "analyst-derived". Say "not stated" for a
category with no figure rather than inferring one. Do not summarize prepared remarks that contain no figure.
```

Tested 2026-11-17 on Cisco Q1 FY27 (`QR.1`): ~6k characters back, ~75 cited passages, guidance with raise split,
segment orders, AI revenue target change, pricing points and first-time disclosures all captured.
