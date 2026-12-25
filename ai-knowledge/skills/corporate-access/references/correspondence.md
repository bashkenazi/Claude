# Correspondence catalog

Bobby wants every direct email between him and a company in his universe catalogued, so he can see the relationship history when he opens that company on the IR contacts tab. Blasts don't count. Substantive emails keep their body; scheduling emails get one line.

## Where it lives
- `ca_correspondence/<TICKER>`: `{rows:[{date, dir:"in"|"out", frm, to, subject, kind, body, src}]}`, newest first.
  - `frm` / `to`: "Name (Title)" where known; abbreviate SRS people to first names.
  - `kind`: `substantive` (numbers, guidance clarifications, answers to questions, model feedback, views), `relationship` (intros, congrats, "great to meet you", contact handoffs), `scheduling` (meeting setup, invites, reschedules, logistics).
  - `body`: substantive emails get the meaningful text copied verbatim. Strip greetings, signatures, disclaimers, "External sender" banners and quoted history, but keep the question Bobby asked if the reply answers it (prefix "Bobby asked: …"). Note attachments in brackets. Relationship and scheduling emails get a one-line summary only.
  - `src`: `body` once the full message has been read, `preview` if only the search summary was used. Upgrade any `preview` substantive row to `body` on a later run.
- `ca_snapshot/corr_index`: `{by_ticker:{TICKER:{n, n_sub, last, last_sub}}, updated}`. Rewrite it whenever any correspondence doc changes.

## Finding emails (Bobby's own mailbox)
Domains come from each company's IR Email (and any alternates in IR Source). If there are none, use the company's corporate domain. Never guess a domain that also belongs to another company.
1. Inbound: `outlook_email_search` with `sender: "<domain>"` and `limit: 25`, no folder and no query. Page only while results continue.
2. Outbound: `recipient: "<known address>"` for each named IR contact. Recipient needs a full address, not a domain.
3. Incremental runs: add `afterDateTime` = last run − 1 day. Do not combine it with `recipient` and `folderName`.
4. Dedupe by `internetMessageId`.

## What is a blast (exclude)
Exclude an email if any of these is true:
- The sender is `noreply`, `no-reply`, `donotreply`, `ir@`, `investor@` or `news@` and the body has no personal greeting to Bobby.
- The sender's domain is an IR or distribution platform: q4inc, notified, gcs-web, businesswire, prnewswire, globenewswire, mailchimp, sendgrid, cision, issuerdirect, investorroom.
- The subject is a press release, "Save the date", "Webcast", "Earnings release", "Invitation to" sent to a list, a newsletter, or "Quarterly update".
- Bobby (or tech@) is only in BCC, or there are more than 15 recipients, or there is an unsubscribe link.
- It is a calendar-only forward with no text ("FW: <meeting>", "-----Original Appointment-----"). Log these as `scheduling` only if Bobby is a named attendee.

Keep it when Bobby is in To/CC, the sender is a person at the company, and the thread is a conversation: a reply, a question, a follow-up or an intro. Emails to Adish, Ashish, Poojan or Rebecca with Bobby copied count. Note the team member in `to`.

## Reading bodies (cost control)
Classify from the search summary first. Read the full body (`read_resource`, ~2–3k tokens) only for emails that look substantive. Never read scheduling emails.

## Budget
Backfill (two years of history) covers up to 15 companies per run, Tier 1 first, and goes in the same order as the IR contact fill. It costs about 30–40k tokens per run while it lasts, roughly 3 weeks. After that the incremental run checks only emails since the last run for domains already known, at about 5–10k tokens a day.
