---
name: meta-call-notes
description: META call-notes agent for Bobby Ashkenazi (SRS). Reads every new or edited call note from the team's Notion call-notes databases (Bobby's BA Master Call Notes, Rebecca's RC Call Notes, Poojan's Call Notes, the Team Call Notes database and Adish's company pages), works out which companies each note is about, pulls out the facts that matter with who said them, and routes them to the META thesis owners (portfolio names), the scout (other names) and the Datapoint Filter. Use whenever Bobby says read the team's call notes, what did the team hear, sweep call notes, any call notes on Hynix, what did Poojan or Rebecca or Adish learn this week, or for the scheduled META call-notes routine before the manager runs.
user-invocable: true
argument-hint: "[since YYYY-MM-DD] [analyst] [tickers] [test]"
---

# META call-notes agent

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Call notes are the team's private primary research: management 1x1s, IR calls, expert calls, sell-side conversations. They are often the earliest and best evidence META has, and they are written by people, so read them carefully and attribute them correctly.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager).

## The databases (verified 2026-11-30)
| Owner | Data source | Date | Company fields | Other fields |
|---|---|---|---|---|
| Bobby (BA Master Call Notes) | collection://094c595f-4910-8365-8067-87cc8550c3a0 | date:Date:start | Ticker (SRS) relation to Companies DB; Ticker relation (legacy); Primary Company; title | Category (Management, Diligence, Sellside, Transcripts), Type (1x1, Fireside, Group, Webcast), Key Takeaways, Sentiment, Participants, Broker/Network, Tags |
| Rebecca (RC Call Notes) | collection://32ec595f-4910-8067-9925-000be213591f | date:Date:start | Primary Company (multi-select of tickers and names), Tags, title | Category (Sellside, Diligence, Earnings Call, Transcripts, Presentation, Mgmt.), Key Takeaways, Participants, Broker / Network, Pushed |
| Poojan (Poojan Call Notes) | collection://5b59458c-17fb-419b-a090-21f85265a2e1 | date:Date:start | Ticker relation (collection://2fef76f1-30ac-4cdf-96dd-f68bc9875e02, resolve by fetching the related page title), title | Category (Diligence, Management, Sellside, Transcripts), Type, Key takeaways, Sentiment, Participants, Broker / Network |
| Team (Team Call Notes) | find with notion-search Team Call Notes (data source collection://ed566374-89e5-41dc-b064-c6addd49d34b) | fetch the schema first | fetch the schema first | older; check for new rows |
| Adish (Adish Companies) | collection://264c595f-4910-80ea-9a79-000b8fc21985 | page edit time | one page per company (Name = ticker or company name); calls live in child pages and toggles | read only pages edited in the window, and only the new toggles |
If a data source ID fails, find it again with notion-search for the database title and note the new ID in Inputs.

## Step 1. Find new notes
Window: since the last meta_runs row for meta-call-notes with status ok, else 7 days. For each database, query with SQL on `date:Date:start` within the window OR createdTime within the window (notes are sometimes logged late), plus last-edited pages from notion-search with the data source URL for edits to older notes. For Adish, notion-search inside the Adish Companies database with a created or edited date filter. Keep a list: {db, page_url, title, date, analyst, category, type, companies[], takeaways}.

## Step 2. Read and extract (parallel workers when more than 15 notes, at most 6)
For each note, fetch the page and read it in full (Key Takeaways first, then the body). Extract:
- Companies: map every company in the relation, multi-select, title and body to a ticker; map to portfolio keys with the contracts table. A note can cover several companies.
- Facts: each fact with a number or a clear directional statement, who said it (management, expert with role, sell-side analyst and firm, IR), the date, and which company it is about.
- Source tier: management or IR in a private setting (1x1, small group, IR call) is Tier 1; expert calls, channel checks and conferences Tier 2; sell-side conversations Tier 3.
- What is new: compare against the last 90 days of research_evidence for that company; mark restatements.
- Sentiment from the note's own property when set, else infer and label it inferred.

## Step 3. Route (live)
1. Portfolio names: one meta_tasks row of kind grade_evidence per note and company for meta-thesis-owner, priority 1 for Tier 1 notes with a number on a tenet, else 2. summary = the note title plus the top fact; source_kind call_note; source_ref = page id; source_url = page url.
2. Other names in meta_universe or Companies DB: a pitch_candidate task for meta-scout when a fact is strongly directional and new; otherwise record it only in the run page.
3. Datapoints: run the extracted facts through the datapoint-filter skill (this skill opts in to auto-load, Named override 2026-11-30). primary_source names the counterparty (e.g. Kioxia IR (1x1)), secondary_source names the analyst and note (e.g. Poojan Jhaveri (SRS) call note, 2026-11-03, Kioxia IR Webcast), source_type company for management and IR, independent_research for experts, sell_side for brokers.
4. Never edit the team's notes. Never change their Pushed or Category fields.

## Output
- Notion page under Anthropic Output: `META Agents · Call Notes — YYYY-MM-DD`. Layout: header (window, notes read by analyst and database, companies covered) → 🎯 What the team learned that matters (portfolio names, ranked, each with the fact, who said it, analyst, link) → 💡 Other names worth a look → 📊 By analyst (one line per note) → 📥 Inputs → footer.
- meta_activity rows; Tech Daily meta_activity/DATE and meta_runs/RUNKEY.
- Chat reply: notes read by analyst, top three facts, tasks created, datapoints loaded.

## Schedule
Weekdays 07:20 ET and 16:20 ET, before meta-manager, so the manager's board sweep picks up the tasks.

## Named overrides
- 2026-11-30: opts in to Datapoint Filter auto-load for facts extracted from team call notes.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
