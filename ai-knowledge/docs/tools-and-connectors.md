# Tools and connectors

The skills name tools the way Claude sees them: `mcp__<Server>__<tool>`. An MCP server is a connector.
Another AI that connects to the same MCP server gets the same tools, usually with the same tool names
without the `mcp__<Server>__` prefix. Some skills name SRS MCP tools bare (`srs_documents`,
`va_company_data`).

| Claude prefix | Service | Used for | Who to ask for access |
|---|---|---|---|
| `mcp__SRS_MCP__` | SRS internal MCP server | `srs_documents` (+ `_analyze`): Quartr, BWG, Third Bridge, Cleveland, Retail Eye; `alphasense_genai`, `alphasense_doc_search`, `alphasense_check`; `va_company_data` (Visible Alpha); `snowflake`; `s3` (apps.srsinvest.com); `quartr`; `render`; `skills_manager` / `_edit`; `notion_upload_file`; `slack_upload_file`; `srs_feedback` | SRS data team |
| `mcp__FactSet__` | FactSet | Prices, fundamentals, estimates, calendar, screener, ownership, M&A, people | FactSet / SRS admin |
| `mcp__Insider_Score__` | InsiderScore / Verity | Insider trades, 10b5-1, buybacks, ATMs, lockups, 13F, filings, proxies, transcripts | Vendor |
| `mcp__Canary_Data__` | Canary | Accounting and fraud flags, business quality, KPIs, 13F, podcasts | Vendor |
| `mcp__Notion__` | Notion | Read and write pages and databases (outputs, call notes, Companies DB, feedback) | Notion workspace admin |
| `mcp__Supabase__` | Supabase | `execute_sql`, `list_tables`, migrations on project `hftouzahniiwigcchvje` | Bobby (owner) |
| `mcp__Microsoft_365__` | Outlook, OneDrive, SharePoint, Teams | Email folders, drafts, OneDrive files (`read_resource`) | SRS IT |
| `mcp__Slack__` | Slack | Read and post messages | SRS IT |
| `mcp__YipitData__`, `mcp__ETR_AI__`, `mcp__Ramp_Data__` | Alt-data vendors | Consumer, IT-spend and corporate-spend data | Vendors |
| `mcp__Hex__` | Hex | Notebooks and data apps | SRS |
| `mcp__Claude_Browser__` | Claude desktop browser | Two skills use it to open sign-in pages | Use the other AI's browser tool |

## Claude-only tools that skills mention

| In a skill | What it does | Substitute elsewhere |
|---|---|---|
| `Agent` tool, "workers", "subagents", `subagent_type` | Runs parallel helpers, each with its own brief | Run the steps one after another (META contract rule 4 already allows this), or use the platform's parallel agents (Codex cloud tasks, Agents SDK handoffs) |
| `Workflow` tool | Scripted multi-agent orchestration | Same as above |
| `Artifact`, `ArtifactData`, claude.ai/artifact links | Claude-hosted interactive pages and their small data store | Publish to apps.srsinvest.com with SRS MCP `s3` (already the default per `srs-bootstrap`); keep state in Supabase |
| `ToolSearch` / "load via tool_search" | Loads tools that are not loaded yet | Skip it; other platforms load connector tools directly |
| `skills_manager` "owner private:bobby-ashkenazi" | Reads the master copy of a skill | Read `skills/<name>/SKILL.md` in this repo |
| Scratchpad paths, `~/.claude/...` | Local temp files | Use the platform's sandbox or working directory |

## Data licensing

FactSet, AlphaSense, Visible Alpha, Third Bridge, BWG, YipitData, ETR and others license their data to SRS.
Some contracts restrict which AI tools may process the data. Confirm with SRS compliance before connecting a
new AI vendor to each source.
