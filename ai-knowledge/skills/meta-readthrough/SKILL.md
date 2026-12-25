---
name: meta-readthrough
description: META supply-chain read-through agent for Bobby Ashkenazi (SRS). Builds and maintains the map of customers, suppliers and competitors around every portfolio name (the AI hardware chain from TSMC, SK Hynix, Kioxia, Ibiden, Unimicron, Elite Material and Coherent to hyperscalers, Oracle, Anthropic and Fermi, plus the software names), then turns any event on a linked company into read-through tasks for the right thesis owner and idea candidates for the scout. Use when Bobby says run read-throughs, who else does this affect, read-through from NVDA earnings, map the supply chain for Ibiden, update the supply chain map, or what does this mean for my names.
user-invocable: true
argument-hint: "[build|event] [ticker or event] [test]"
---

# META read-through

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Bobby's book is mostly one chain. A datapoint on a customer, supplier or competitor usually matters to several of his names, and most of his edge comes from connecting them first. This skill keeps the map and applies it.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager). Starting map: `references/seed-links.md`.

## Mode build (monthly, or when Bobby asks; run it once before the first event run)
1. Load seed-links.md and the current meta_links table. If meta_links is empty, load every seed row with source 'seed (unverified)'.
2. For each portfolio name, confirm and extend: top customers with % of revenue (10-K and 20-F disclosures, transcripts via srs_documents, Visible Alpha segment KPIs), key suppliers, direct competitors (research.competition_1..3 in Supabase), and same-chain peers (Taiwan monthly node roll-ups in the alt-data catalog). Use FactSet where it has supply-chain relationships.
3. Strength: 3 = above 10% of revenue or sole or dual source; 2 = material, named by management; 1 = same chain or indirect.
4. Upsert meta_links with source and note; replace 'seed (unverified)' with the confirming source. Never delete a seed link without saying why in the run page.

## Mode event (default; called by meta-manager or Bobby)
Input: an event (a print, guide, datapoint, Asia monthly print, capex change) on any ticker.
1. Find every portfolio name within two hops in meta_links (a direct link, or a shared customer or supplier).
2. For each, write one line: through which link, which tenet it touches, direction and size of the implication, and whether the market already knows (check the last 30 days of research_evidence and meta_signals for the same fact).
3. Two-hop or strength 1 links are only worth a task when the event is large (guide change above 5%, capex change above 10%, a pricing change).
4. Write meta_tasks of kind readthrough to meta-thesis-owner for each portfolio name hit (priority 2 for strength 3 links, else 3), and pitch_candidate tasks to meta-scout when the event points at a non-portfolio name in meta_universe that the market has not caught up with.
5. Live mode also writes meta_activity and a short section to the caller's page, or a Notion page `META Agents · Read-through — <event> — YYYY-MM-DD` when run on its own.

## Output in chat
One line per portfolio name hit: `KEY <dot> via <link>: <implication with the number>`.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
