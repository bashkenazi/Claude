# Parsing rules by source

## Notion call notes DB (`collection://350a8833-33de-8078-a0fe-000b4ca83e10`)
SQL: `SELECT url,"Note","date:Date:start","Category","Type","Participants","Broker/Network","Ticker" FROM ... WHERE "date:Date:start" >= ?`.
- `Ticker` is a JSON array holding one Companies-DB page URL → join on the Companies `url`.
- Participants and Type are usually blank; derive from the title:
  - "MU UBS NDR 11.9.26" → format NDR, broker UBS.
  - "DELL - Michael Dell - GS Fireside 9.9.26" → person Michael Dell, format Fireside, broker GS.
  - "Rohan Vohra IR - TensorWave 9.23.26" → person Rohan Vohra, title IR.
  - "AKAM GS Group 9.9.26" → format Group, broker GS.
  - "ANET 3Q26 11.3.26", "COHR 3Q 2026-11-4", "FRMI 3Q26" → earnings-call notes: **exclude** (quarter tag + no person/format words). If the body says it was a call-back or 1x1, include.
- Category Sellside → analyst interaction: "Joe Cardozo - JPM Networking Analyst 10.7.26" → analyst Joe Cardozo, broker JPM, coverage Networking.
- Category Transcripts / Diligence → exclude.
- If the title alone is ambiguous, fetch the page and read the first lines.

## Analyst folders (Ashish, Poojan, Rebecca, Adish)
Search `folderName` + `afterDateTime` (no query — it is refused with a date in a folder); page with `nextOffset`. Work from subject + summary; open the body only when people/format are unclear.
- Subject pattern: `<Company> <IR call|NDR|Mgmt|Fireside> [- broker] - <Name> (<Title>)[, <Name2> (<Title>)] <date>`.
  - "SK Hynix - Citi NDR - Steven Shin & Yoon Kim (IR)" → NDR via Citi, two IR people.
  - "EMC IR call, Ken Wang (IR), 11.13.26" → Elite Material.
  - "ORCL Deal Call - Hilary Maxson (CFO)" → Oracle CFO.
  - "JPM PCB/CCL call, Jerry Tsai (Analyst), ..." → **analyst** interactions (JPM), not company.
  - "ANT analyst call Jefferies, Brent Hill (Analyst)" → analyst.
- Exclude: "<TICKER> 3Q26 Earnings", "Earnings Review", "preview", memos, "Thoughts", "Topics for…" (prep, not a meeting — but "Topics for IR Call" signals an upcoming meeting; check the calendar), forwards of invites, replies.
- `via` = analyst initials (AM Ashish Mehta, PJ Poojan Jhaveri, RC Rebecca Chen, AU Adish Uberoi). Adish (adish@gurbax.net) mostly books and attends IR calls with Bobby; his emails are logistics — use them to confirm a meeting happened or was cancelled (e.g., "CEO no longer coming", "haven't put it on your calendar").

## Calendar
`outlook_calendar_search` query `*`, date window, page with `nextOffset` (25/page).
- Company meeting signals: organizer or attendee on a company domain (ksourk@cleanspark.com → CLSK; tyler.lenhart@cipherdigital.com → CIFR; Chrissy.Nelson@comfortsystemsusa.com → FIX; andrew.gamwell@se.com → Schneider; investorrelations@siemens-energy.com → Siemens Energy; erin.banyas@versigent.com → Versigent), subjects like "CLSK | SRS", "X IR x SRS", "IR Call with SRS", "Post Q4 Intro call", sync.capitalaccess.spglobal.com in attendees.
  - People/title: external attendee names from the invite; titles from the body or signature; else "IR".
  - Format: one company + SRS only → 1x1 (Virtual if Teams/Zoom/tel location, In-person otherwise). Broker Zoom registrations for a company ("Rigaku Holdings CEO Virtual Group Meeting", "Micronics Japan IR") → Group, Virtual.
- Analyst meeting signals: broker-domain organizer with a named analyst and a sector topic ("Evercore TMT Week Ahead" is a recurring broker call — count once per occurrence as analyst contact only if Bobby attends; mark broker Evercore).
- Skip: "No Calls", "Stay: …" hotel holds, internal SRS meetings (all srsfund.com / srsadvisors.com attendees), Turkey Trot style events, broker thematic series ("ASIA TECH CALL SERIES … Key Takeaways") with no company or named analyst Bobby meets.
- `showAs: tentative` future events still count as upcoming (flag tentative).
- Past events count as interactions only if not cancelled.

## tech@srsfund.com (recommendations)
`outlook_email_search` with `mailboxOwnerEmail: tech@srsfund.com`, `afterDateTime`, `order: newest`, page through. Do not combine `query` with sender/date in the shared mailbox.
- **Corpaxe daily digests** (`donotreply@corpaxe.com`): HTML table rows = Date | Event (company, Provider: broker) | Details (company ticker, mgmt titles) | Format (NDR / Conference / Analyst Marketing, In-Person / Virtual) | Location. Read via `read_resource`; parse every row.
- Broker invites: UBS "Semis IR Calls" (list of company + time + execs), GS "In-Person NDR with X", Wolfe "RSVP: NDR with Figma's CFO", MS "Upcoming Corporate Access" lists, Truist "Hosted TTMI CEO Virtual Meetings", Bernstein marketing bullet lists, Stifel bus tours, conference invites.
- Keep only universe companies (match ticker or name; Corpaxe gives tickers). Analyst Marketing / expert calls → not company recs; a named sell-side analyst lunch can go into an "analyst" rec only if it is on Bobby's coverage.
- Virtual = Zoom/Teams/virtual/dial-in/webinar. Everything in-person (NDR city stops, conferences, lunches, bus tours, field trips) → In-person section.
- Record `source_email` (subject + received date) and the RSVP contact if the invite names one, so Bobby can reply.

## Company matching tips
Match on ticker (with/without exchange suffix: "1810.HK", "6871.JP", "268A.JP"), BBG Ticker, company name, and common short names (SK Hynix ↔ 000660 KS, Unimicron ↔ 3037 TT, EMC/Elite Material ↔ 2383 TT, Schneider ↔ SU FP, Siemens Energy ↔ ENR GY). If a company is not in the universe, keep the interaction in `interactions` with `in_universe: false` (it still shows in the log) but never recommend it.
