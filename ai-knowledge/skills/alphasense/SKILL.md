---
name: alphasense
description: Research AlphaSense — broker research and expert calls (Tegus) — with cited answers, or list the documents available before analyzing them. Use for quick research questions, "what's the latest note on X", everything published in a date range, and monitoring for new broker research or expert calls. Drives alphasense_genai (cited GenSearch answers), alphasense_doc_search (free document search, up to 250 documents) and alphasense_check (free company and run lookups). For SRS-ingested full text (Quartr, Retail Eye, Cleveland, BWG, Third Bridge) use srs-documents.
user-invocable: true
argument-hint: "research question, 'latest note on X', or monitoring request"
---

# AlphaSense research

Use the SRS MCP connector's `alphasense_doc_search`, `alphasense_check` and `alphasense_genai` tools. Load deferred tools when necessary. If none of the three is listed for this user after loading, say AlphaSense isn't available on their SRS MCP access and stop — do not substitute another connector.

AlphaSense is where we read **broker research** and **expert calls** (their Tegus transcript library). It also holds news, filings and transcripts, but for those our own `srs-documents` sources are the default.

**Expert-call questions use both sources.** Our own expert calls (BWG, Cleveland, Third Bridge) live in `srs_documents`, not here. When a question is about what experts are saying, or tests a theme or thesis, and the user hasn't named one source, run `srs_documents` (see the `srs-documents` skill) **and** `alphasense_genai` in the same turn, then combine the two. A named broker ("what did Jefferies say") is AlphaSense alone; "check Third Bridge" is `srs_documents` alone.

**Those three names are the whole contract.** `alphasense_genai` asks a question and generates a cited answer; `alphasense_doc_search` lists documents and generates nothing; `alphasense_check` resolves companies and retrieves runs. They were previously called `alphasense` and `alphasense_search` — never call either old name. AlphaSense's own connector, if the user also has it, exposes an `alphasense_search` that is its GenAI tool, the opposite of our document search. Do not mix the two connectors: this skill's instructions, IDs and conversation IDs apply only to the SRS MCP tools.

**One tool spends money and owns the answer pane; everything free is text-only or read-only.** `alphasense_genai(action="ask")` is the only paid call and the only one that opens the answer pane. `alphasense_doc_search` opens a read-only document list. `alphasense_check` opens nothing, which is what makes it safe to call while an answer is still generating. Tool access and vendor entitlements are checked for the authenticated user; never supply an email or impersonate another user.

## Choose the flow

**Default to one step: `alphasense_genai(action="ask")` with no search first.** Search first only when one of the conditions below is in the request itself. Naming AlphaSense, broker research or expert calls is not one of them.

| Search first when the request… | Example | Flow |
|---|---|---|
| **Restricts** the document type: *only*, *just*, *nothing but*, *restrict to* | "only expert calls", "just sell-side notes" | `alphasense_doc_search` with that `document_types`, then ask with `document_ids`. An ask without IDs applies **no** type filter. |
| Names a **broker, analyst or report** | "what did Jefferies say…", "the Cowen survey" | See *Named broker or report* below. |
| Asks for **the latest** or **everything in a window** | "the most recent note on X", "this week's research on Y", "all expert calls since June" | `alphasense_doc_search` over that window, sorted by date, then ask with the chosen `document_ids`. |
| Asks **what is available**, or is **monitoring** | "what research is there on X?", "anything new on X today?" | `alphasense_doc_search` alone; the list is the answer. Monitoring with no matches: say so and stop. |

Everything else is one step, including requests that **mention** a document type without restricting to it: *include*, *check*, *cover*, *with*, *what do analysts / experts say*. Put the type in the prompt instead: "Why has LongHorn been doing so well? Include expert calls." becomes `alphasense_genai(prompt="Why has LongHorn Steakhouse been outperforming? Include expert call commentary.")`. A theme or thesis check ("is fitness the new status symbol?") is one step too.

### Named broker or report

A broker is the document's **publisher**, shown in each result's `source` field. On its own it is a good keyword, but a keyword that ANDs a broker name with a topic (`jefferies AND downgrade`) can return nothing even when each word alone finds the note. So:

1. Resolve the company with `alphasense_check`.
2. `alphasense_doc_search(company_id=..., keyword="<broker name>", document_types=["broker_research"], date_preset=<a window that covers the event>, sort="DATE")`. The broker name is the **whole** keyword (`keyword="jefferies"`): it returns that broker's notes on the company. Never add the topic to it.
3. If that returns nothing, search once more with no keyword and pick rows by `source`.
4. Pick the rows whose `source` is that broker and whose title or date fits the request.
5. Ask with those `document_ids`, and put the topic ("the downgrade", "the bookings cut") in the **prompt**.

A specific report title works as a quoted keyword on its own (`"7th annual streaming video survey"`).

### When a search comes back empty

Zero matches from a multi-term keyword is usually the keyword, not the corpus. Before telling the user nothing exists, search **once** more with fewer terms: drop the keyword and scope by company and type, or keep the one distinctive term. Then say what was searched both times. Never fall back to an unrestricted ask after an empty restricted search.

Pass only real IDs from a search result in `document_ids`, 1 to 500 of them. Never invent IDs or use row numbers.

The client or a scheduled routine owns monitoring frequency and remembers previously processed document IDs. These tools do not create schedules. De-duplicate repeated results before analyzing them again.

## Keyword, company, or both

**`alphasense_doc_search` takes `keyword`, `company_id`, or both — a keyword alone is a complete search** across every company, so a topic, phrase or report title needs no company lookup. Keywords use AlphaSense smart synonyms; wrap a phrase in double quotes for an exact match (`"7th annual streaming video survey"`), and combine terms with AND / OR / NOT and parentheses (`earnings AND (cash OR inventory)`).

To scope to a company, pass its id — never a ticker or a name. Resolve one first with `alphasense_check`, which is free and opens no pane:

```text
alphasense_check(action="company", ticker="NFLX")
alphasense_check(action="company", company="Netflix")
```

One match comes back resolved — use its id and search straight away; an exact ticker or name is not a reason to stop and confirm. Several come back as candidates: prefer the row flagged `exact_name_match`, and if two carry it or none does, ask the user — the tail of that list is usually SPVs and single-name ETFs sharing the search term. Never guess or invent an id; an id AlphaSense does not know is refused rather than searched for.

## Search inputs

The inputs are typed: `company_id`, `keyword`, `document_types`, `date_preset`, `date_from`, `date_to`, `timezone`, `sort`, `descending` and `max_documents`. `ticker` and `company` are rejected as unknown fields. Use the tool schema for allowed values; never send a raw `filters` object.

```text
alphasense_doc_search(company_id="<id from alphasense_check>", date_preset="TODAY", sort="DATE")
alphasense_doc_search(company_id="<id>", keyword="\"streaming survey\"", document_types=["broker_research"], max_documents=25)
alphasense_doc_search(keyword="GLP-1 pricing", document_types=["expert_calls"], date_from="2026-06-01")
```

`TODAY` means the calendar day in the given timezone, defaulting to `Europe/London`. Read the resolved date window from the response; do not assume a default boundary. Explicit dates use `date_from` and `date_to`; do not combine them with a preset.

**Document types.** `document_types` is a list of any of `broker_research`, `expert_calls` and `all`:

| You want | Send |
|---|---|
| Broker research and expert calls (the default) | omit it, or `["broker_research", "expert_calls"]` |
| Broker research only | `["broker_research"]` |
| Expert calls (Tegus) only | `["expert_calls"]` |
| Every document type, including news and filings | `["all"]` — `all` beside anything else still means everything |

An empty result under the default means no broker research or expert calls matched, not that nothing exists. Say which filter was in force before concluding, and widen with `["all"]` if the question warrants it. Numeric taxonomy ids (see `references/document-types.md`) are still accepted for a narrower cut, but reach for them only when the three choices cannot express the request.

**How many documents.** One call returns up to `max_documents` documents — 25 to 250, default 250 — and there is no next page. Keep the default when the request is "everything" or "the latest": the list is wide, and the model's copy is trimmed. Use `max_documents=25` when you are checking whether one specific document exists (a named report): it answers the question without filling the context with 250 rows. `has_more=true` means more matched than came back; narrow the search — a tighter date range, a keyword, one document type — rather than looking for a page 2. `total_count` is an upper bound, counted before AlphaSense removes duplicates, so fewer documents than it reports is not missing documents.

The document list shows titles, dates, sources, snippets, IDs, links and counts, flat or grouped by source. It is read-only: nothing in it sends documents anywhere. To analyze documents, pass their IDs to `alphasense_genai` yourself. A search error is not zero matches.

## GenSearch

```text
alphasense_genai(action="ask", prompt="What are analysts saying about Netflix's advertising growth?")
alphasense_genai(action="ask", prompt="Summarise the main points of disagreement across these notes.", document_ids=["<actual-id-1>", "<actual-id-2>"])
```

Preserve the user's question, adding only the context needed to make it understandable. Our terms "channel checks" or "channel commentary" can be rendered as "expert calls" for AlphaSense; named SRS BWG, Cleveland, Retail Eye or Third Bridge material belongs in `srs-documents`.

`alphasense_genai` has no company argument and needs none: name the company **in the prompt** and AlphaSense infers it. Put period, topic and "include expert calls" in the prompt too. Only a real restriction (*only* broker research, *only* expert calls) needs `alphasense_doc_search` first and `document_ids`. Never pass undocumented arguments such as `filters`.

Leave `mode` unset: it defaults to `auto`. `fast` is refused. Only if the user explicitly asks for it, send `mode="thinkLonger"` or `mode="deepResearch"` — do not offer them, and do not ask for another credit confirmation when they are requested. GenSearch uses vendor credits; search and retrieval of an existing run do not. Do not assert exact charges from local estimates or a transport error.

## Long-running answers and recovery

`ask` waits about two and a half minutes. If the answer lands in that window it comes back in the tool result. If it does not, `ask` returns **successfully** with `status="running"` and a `conversation_id`, and the answer pane carries on polling until the answer appears. A `running` result is not a failure and not a reason to ask again.

```text
alphasense_check(action="status", conversation_id="<returned-conversation-id>")
alphasense_check(action="history", conversation_id="<returned-conversation-id>")
```

Retrieval lives on `alphasense_check`, not on `alphasense_genai`, and that is the point: calling `alphasense_genai` again — for any action — opens a **second** answer pane beside the one already waiting, and a payload in that second pane reads like a result when it is not one. That is how the same question ended up submitted, and charged, twice.

**Keep the `conversation_id`.** It is the only handle to a run, it is returned by every `ask` and `status` result, and there is no way to list a caller's conversations. If you lose it, the run is reachable only through the AlphaSense web UI.

`status` retrieves the current state of a conversation; `history` walks every turn in it. Both are free and open no pane — but free is not a reason to poll. Use them to pick a conversation back up, not to watch one that is already on screen.

- `running` or `delayed`: **the run is NOT FINISHED.** If the answer pane is showing, it is doing the waiting: tell the user we are waiting on it and end the turn — do not sit in a `status`/`history` poll loop. On a client without widgets (Claude Code, a scheduled routine), check again with `alphasense_check(action="status")` after a pause of a minute or more, a few times at most. Either way, never submit another generation because it is slow.
- A pane that finished after your turn ended says so: you have not seen that answer. When the user asks about it, fetch it with `alphasense_check(action="history")` before answering.
- `error`: report the supplied classification. Authentication or entitlement failures need correction, not alternate shared-account credentials.
- `done`: use the completed answer and its citations. Text explicitly marked `partial` arrived before the run finished and must not be presented as a finished answer.

**There is no idempotent retry.** Every `ask` starts a new paid generation, and nothing de-duplicates an identical one. If a response is lost, recover it with `alphasense_check(action="status")` or `history` using the conversation id — never resubmit to find out.

Pass `conversation_id` for follow-ups. With no new IDs, a document-scoped conversation keeps its scope; an explicit document list replaces it for that turn. A follow-up hides the previous turn at the conversation id, so read earlier turns with `history`. For an auditable comparison, request both sides in one turn so the claims have citations from that turn. A conversation is readable only while the caller's own AlphaSense account can see it — entitlement is the vendor's decision, not ours.

## Present results

The answer pane is the answer surface. Do not repeat its full answer or add credit totals underneath it; a brief acknowledgment or clarification is enough. On clients without widgets, present the returned markdown with citation links intact. Never renumber citation markers or supplement missing figures from memory. For a document list, cite the source and title.

**Cite AlphaSense in your own text, exactly as AlphaSense wrote it.** When you use anything from an AlphaSense answer in your own write-up (a synthesis with SRS Documents, a table, a comparison, a follow-up), put AlphaSense's citation for that statement right after it, copied verbatim from the answer, link included: `[3 • BofA Global Research](https://…)`. A figure or quote with no AlphaSense citation is uncited: say so rather than attach another statement's link. Don't invent labels, shorten the link, or swap in a document title; pass AlphaSense's citation through unchanged. Combined answers keep each source's own citations side by side (`TB.3.5` for Third Bridge, AlphaSense's `[n • Source](…)` for broker research and Tegus calls).

Check the response's conversation ID and prompt against the request. A mismatch is a retrieval problem: recover the correct conversation, not a reason to submit another paid request.

Sources are documents **cited**, not all documents searched. Snippets and linked citations do not establish that you inspected the entire source. Users can open links in AlphaSense subject to their entitlements; do not promise unavailable full text or claim broker-research access that has not been verified for this user.
