# SNOW — Strategy & Product Map (draft for the earnings review, Part B)

*As of 3QFY27 (print 2026-12-02; UBS conference 2026-12-03). Sources: FY26 10-K (QR.27), Investor Day 2026-06-02 transcript and slides (QR.16, QR.17), 3QFY27 call (QR.2), UBS conference (QR.1), plus web sources for product descriptions. Citation links open the SRS documents dashboard.*


---

## 1. Strategy in one paragraph

Snowflake wants to be the **"agentic control plane"** for the enterprise ([QR.16.5](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.5)). Its premise is that *"agents are only as powerful as the data and context they reason from, and the governance and security that surround them"* ([QR.2.0](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.0)). The plan has three steps:
1. Get all of a company's data onto Snowflake by making migration and ingestion cheap and fast.
2. Make that data "AI-ready" with governance and business context.
3. Monetize the data through Snowflake's own agents, CoCo for builders and CoWork for business users, on top of the core analytics engine.

Management explicitly does **not** compete on models. Competing with the labs on LLM quality *"is a failing strategy"* ([QR.16.6](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.6)), so Snowflake stays model-neutral. Pricing remains pure consumption, with no seats ([QR.27.13](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.13), [QR.16.18](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.18)).

**The pitch:** the platform is "easy, connected, trusted" ([QR.1.2](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.2), [QR.17.7](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.7)).

**The flywheel, as management describes it on the Q3 call** ([QR.2.2](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.2)):
1. AI raises demand for the core platform as workloads consolidate.
2. CoCo and CoWork bring new users and new work.
3. AI adopters consume more across the whole platform.

**The identity shift:** the CEO says *"Headless is who we were"* ([QR.1.5](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.5)). Snowflake is moving from a back-end engine to products that business users touch directly: business analytics, apps, workflows and forward-deployed engineers (FDEs).

## 2. How the products fit: the stack, bottom to top

| Layer | Strategic job | Products |
|---|---|---|
| **1. Get data in** | Win the migration and own the data | Snowflake AIM / SnowConvert + Datometry (migrations), Openflow (ingest), Datastream (Kafka), Snowpark Connect (Spark), zero-copy (SAP, Salesforce, Workday) |
| **2. Store it, openly** | Remove the lock-in objection | Native storage, Iceberg V3 + Horizon Catalog, Snowflake Storage for Iceberg |
| **3. Process it** | The core revenue engine | Gen2 / Adaptive warehouses, Interactive Tables & Warehouses, Snowpark, Snowflake Postgres (transactions) |
| **4. Govern + context** | Make the data "AI-ready" (the moat in management's framing) | Horizon (governance), Horizon Context / semantic views / ontology, Cortex Sense, Trust Center |
| **5. AI + agents** | New users and new workloads | **CoCo** (builders), **CoWork** (business users), Cortex AI Gateway / AISQL / Cortex Agents, Natoma (MCP gateway), Managed MCP server |
| **6. Apps + ecosystem** | Network effects | Marketplace / data sharing, App Runtime, Streamlit, Observe (observability) |

The core analytics engine is still what gets billed. Under management's flywheel, layers 1, 2 and 4 pull workloads onto that engine and layer 5 adds new consumption on top of it. When agents query Snowflake through MCP, for example from Claude Code, the usage is **booked as analytics revenue** ([QR.1.11](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.11)).

## 3. Product map

Every product listed is billed on consumption (credits for compute, plus storage and data transfer) unless the row says otherwise.

| Product | What it does (plain English) | Strategic role | Budget it targets / displaces | Status & traction |
|---|---|---|---|---|
| **Core warehouse (Gen2 / Adaptive)** | Runs SQL analytics on data; Adaptive removes manual "T-shirt" sizing of compute ([QR.2.28](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.28)) | The engine everything else feeds | Teradata, Oracle, Redshift, BigQuery, Synapse | Adaptive: 1.6x faster analytics vs Gen1 ([QR.17.24](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.24)); priced for "revenue neutrality" ([QR.16.32](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.32)) |
| **Interactive Tables / Warehouses** | Low-latency, high-concurrency queries for apps and dashboards | Opens a new workload | "ClickHouse-type" real-time analytics ([QR.16.33](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.33)) | GA in FY26 ([QR.27.18](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.18)) |
| **Snowflake AIM (SnowConvert, Datometry)** | AI-driven migration; Datometry runs Teradata workloads without rewriting the code ([QR.16.29](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.29)) | Layer 1: the main way new data comes onto the platform | 11 named legacy sources, incl. Databricks SQL ([QR.17.20](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.20)) | 55% of Q3 migrations used AI tools (Q2: 43%) ([QR.2.12](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.12)); migrations cut from 3+ years to ~1 ([QR.1.29](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.29)); Cisco moved 1.2PB a year early ([QR.2.14](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.14)) |
| **Openflow** | Managed connectors that move data in from SaaS apps, databases and files (built on Apache NiFi, from the Datavolo deal) | Layer 1 ingest; replaces a third-party tool | Fivetran / Informatica-type ingestion | GA in FY26 ([QR.27.18](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.18)); hybrid/multicloud added at Summit 2026 ([CIO Dive](https://www.ciodive.com/news/snowflake-summit-ai-data-cloud-agents-integrations-openai/749726/)) |
| **Datastream** | Kafka-compatible streaming into the lake; seconds-fresh data ([QR.17.21](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.21)) | Layer 1, real-time | Confluent / Kafka; claimed "10 times cheaper" ([QR.16.25](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.25)) | "Early but quite promising" ([QR.16.24](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.24)); "coming soon" as of Q3 ([QR.2.22](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.22)) |
| **Snowpark / Snowpark Connect** | Runs Python/Java and Spark code inside Snowflake | Wins data-engineering pipelines | Databricks / Spark | CEO: rebuilding Spark as Snowpark *"didn't go well"* ([QR.1.12](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.12)). The pivot is Spark Connect: Spark pipelines run with fewer code changes ([QR.2.23](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.23)) |
| **Iceberg + Horizon Catalog** | Open table format, so data in the customer's own storage is still governed and queryable | Removes the lock-in objection; Snowflake can read and write Iceberg even on Databricks ([QR.16.59](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.59)) | Databricks Unity / lakehouse | Snowflake-managed Iceberg storage GA at Summit ([QR.16.28](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.28)). The 10-K concedes it means "less customer lock-in" ([QR.27.24](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.24)) |
| **Snowflake Postgres (Crunchy Data)** | Managed transactional Postgres database next to the analytics data | New "Transactions" category; agents need a database they can write to | Aurora / RDS, standalone Postgres vendors | Crunchy bought for $164.5M, Jun-25 ([QR.27.21](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.21)); GA Q1 FY27 ([QR.27.20](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.20)); mirroring GA in Q3 ([QR.2.20](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.20)) |
| **Horizon Context / semantic views / Cortex Sense** | Business definitions, ontology and runtime context so agents answer correctly | Layer 4, the moat: "the differentiation is the access to the right data" ([QR.16.58](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.58)) | Semantic layers in BI tools (dbt, LookML) | CEO calls the semantic layer *"the battleground right now"* ([QR.1.14](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.14)). Snowflake's own eval: 86% accuracy vs 24% for a frontier coding agent on Snowflake SQL MCP ([QR.17.15](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.15)) |
| **CoCo (Cortex Code)** | Coding agent for data work: build pipelines, migrate, deploy; runs in Snowsight, IDE, terminal, desktop, Excel ([QR.17.10](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.10)) | Builder flywheel: faster build → more workloads | Claude Code / Cursor for data teams ([QR.16.9](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.9)) | GA Q1 FY27; used by **32% of users** ([QR.2.7](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.7)), near saturation at the account level ([QR.2.8](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.8)); "outperformed any historical product launch" ([QR.1.21](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.21)); CoCo Bots in private preview |
| **CoWork (ex-Snowflake Intelligence)** | Personal work agent for business users: ask questions, automate work, build live dashboards ([QR.17.11](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.11)) | End-user flywheel: brings non-technical users onto the platform | **BI**, a ~$40B spend pool ([QR.1.20](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.20), [QR.2.17](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.17)) | **8,500+ accounts, +2,700 in Q3** ([QR.2.15](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.15)); CoWork-only users = 21% of user growth (Q2: 5%) ([QR.2.16](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.16)). Pure consumption, admin caps ~$10–15/user/month vs ~$200 for a BI seat ([QR.1.19](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.19)) |
| **Cortex AI (AISQL, Agents, AI Gateway)** | Lets customers call third-party LLMs from SQL and build agents, under one set of controls for models, tools and spend ([QR.2.25](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.25)) | Model-neutral access to AI | Hyperscaler AI platforms (Bedrock, Vertex) | Cortex Agents GA FY26 ([QR.27.18](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.18)); Nebius and OCI added for GPU capacity ([QR.2.35](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.35)) |
| **Natoma (acquired)** | MCP gateway: connects agents to 100+ business systems with policies ([QR.16.22](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.22)) | Connectivity half of the "control plane" | Standalone agent-governance tools | Acquired 2026 ([QR.2.30](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.30)) |
| **Marketplace / data sharing / zero-copy** | Share live data across companies without copying it; zero-copy links to SAP, Salesforce, Workday | Network effects and data gravity | ETL from SaaS apps | 44% of customers share data ([QR.2.26](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.26)); SAP and Salesforce GA, Workday in private preview ([QR.17.27](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.27)) |
| **Observe (acquired)** | Observability (logs, metrics, traces) on Snowflake storage | Adjacent workload; sold in the largest Q3 deal | Datadog / Splunk ([QR.27.28](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.28)) | ~$596M deal, Feb-26 ([QR.27.27](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.27)) |
| **App Runtime / Streamlit** | Build and host web apps next to the data | Applications layer | Internal app platforms | App Runtime GA in Q3 ([QR.2.21](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.21)) |
| *De-emphasized:* **Native Apps, SPCS for 3rd parties** | Third-party apps running inside customer accounts | Was the "app store" push | — | Native Apps now has a "very slimmed-down team" ([QR.16.36](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.36)); SPCS for third parties "has not gone the way we envisioned" ([QR.16.37](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.37)) |

**Not covered in the sources used:** product-level revenue, and launch dates for most items. Both are marked as gaps.

## 4. Go-to-market and partnerships that serve the strategy

- **Hyperscalers: "both need to partner and compete"** ([QR.16.45](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.45)).
  - Microsoft: a multi-billion-dollar Azure commitment over ~5 years, plus joint selling ([QR.2.32](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.32)).
  - AWS Marketplace: $3B+ in annual transactions ([QR.2.34](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.34)).
  - A substantial majority of the business still runs on AWS ([QR.27.47](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.47)).
- **Model labs (OpenAI, Anthropic): partners and the biggest threat.**
  - OpenAI's analytics skills call Snowflake's MCP SQL connector ([QR.16.43](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.43)).
  - Yet the CEO calls the two labs *"the people to be truly fearful of"* ([QR.1.43](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.43)).
  - The 10-K flags that labs may vertically integrate into the data layer ([QR.27.49](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.27.49)).
- **Sales motion.**
  - Comp has tilted to new logos, which delivered ~5,000 net new customers in two years ([QR.2.38](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.38)).
  - FDEs and fixed-price partner migrations speed up time to consumption; ramp time fell from 10 to 7 months ([QR.16.41](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.41)).
- **Proof point: the largest Q3 deal.** A ~$100M/yr, 3-year contract with a top bank spans data engineering, analytics, CoCo, CoWork, Observe and FDEs ([QR.1.27](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.27)). It shows the full stack being sold as one platform.

## 5. Strategy → numbers: where it shows up

| Strategic bet | KPI to track each quarter | Latest |
|---|---|---|
| AI pulls workloads onto the core | Product revenue growth, NRR | +45% y/y, 4th straight acceleration; NRR 129% ([QR.2.41](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.41), [QR.2.42](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.42)) |
| Migrations bring data on | % of migrations using AI tools, # migrations | 55% (Q2: 43%) |
| CoWork reaches business users | CoWork accounts, CoWork-only share of new users | 8,500+ / 21% |
| CoCo drives builder usage | % of users on CoCo | 32% |
| Land new logos | Net new customers | ~5,000 over two years |
| AI costs more to serve | Product gross margin | FY27 guide 73.5% vs ~75–76% historically ([QR.2.47](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.47), [QR.17.46](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.46)) |
| Efficiency: growth without headcount | Non-GAAP OP %, GAAP profit date | ~17% in Q3; GAAP profitable in 4QFY28 ([QR.2.43](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.43), [QR.2.51](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.2.51)) |
| TAM | Management TAM | $225B → $460B by FY31 ([QR.17.44](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.17.44)) |

## 6. What changed in strategy emphasis (Investor Day Jun-26 → Q3 call / UBS Dec-26)

- **Rebrand to agents.** Snowflake Intelligence became **CoWork** and Cortex Code became **CoCo**. The story moved from "AI Data Cloud" to the "agentic control plane."
- **From "show me" to traction on CoWork.**
  - In June, CoWork was *"work to do to sell it and prove ourselves"* ([QR.16.17](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.16.17)).
  - By Q3 it was in 8,500+ accounts, with CoWork-only users at 21% of new users.
  - *Watch:* monetization is capped by design at ~$10–15 per user per month.
- **Back to the core.** At UBS, management stressed that the beat came from core analytics, driven by AI-assisted migrations and agent-driven queries, and not only from new products ([QR.1.45](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.45)).
- **Retreats admitted.**
  - Snowpark-as-Spark-replacement gave way to Spark Connect.
  - Native Apps and third-party SPCS were scaled back.
  - The admitted retreats make the remaining claims more credible.
- **More capacity partners.** Microsoft, Nebius and OCI were added for AI compute, and the AI margin drag is now quantified in the gross-margin guide.

## 7. Investor read / open questions

1. **Semantic-layer battleground.** Does Horizon Context / Cortex Sense become the default context layer, or do BI vendors, Databricks and the labs own it? The CEO calls it *"the battleground."*
2. **CoWork economics.** At ~$10–15 per user per month against a ~$40B BI pool, is CoWork a revenue line or mostly a funnel into core consumption? Management discloses no CoWork revenue.
3. **Databricks.**
   - The analyst at UBS cited a ~$2B Databricks warehouse run-rate, up from $1.5B in August ([QR.1.42](https://apps.srsinvest.com/srs-documents-tool/bcc0e390aa2b4787/?doc=QR.1.42)). The CEO did not rebut it.
   - Iceberg interoperability cuts both ways.
4. **Lab disintermediation.** If agents built by the labs query Snowflake through MCP, Snowflake still books the usage as analytics, but it loses the user relationship. Does CoCo/CoWork adoption keep the relationship in Snowflake's hands?
5. **Margin cost of the strategy.** The AI mix pressures product gross margin (73.5% guide). Watch whether efficiency gains elsewhere, in headcount and SBC, keep the GAAP-profitability-by-4QFY28 target intact.

---
*Web sources used for product descriptions: [Snowflake — Postgres press release](https://www.snowflake.com/en/news/press-releases/snowflake-makes-enterprise-data-ai-ready-with-snowflake-postgres-and-advanced-innovations-for-open-data-interoperability), [Snowflake — Intelligence & Cortex Code control-plane release](https://www.snowflake.com/en/news/press-releases/snowflake-expands-snowflake-intelligence-and-cortex-code-to-power-the-control-plane-for-the-agentic-enterprise/), [CIO Dive — Summit 2026](https://www.ciodive.com/news/snowflake-summit-ai-data-cloud-agents-integrations-openai/749726/), [The New Stack — Openflow](https://thenewstack.io/how-snowflake-redefined-its-data-stack-with-an-ai-first-strategy/), [Forrester — Summit 2026](https://www.forrester.com/blogs/snowflake-summit-2026-the-race-has-shifted-from-building-ai-to-operating-it/) (search snippet only; host blocked in this session), [IT Brief — Q3 FY27](https://itbrief.com.au/story/snowflake-raises-outlook-as-ai-products-drive-growth).*
