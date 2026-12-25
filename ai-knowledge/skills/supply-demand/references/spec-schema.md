# Tab spec schema (input to `scripts/build_tab.py`)

Series objects take exactly one value source: `ref` ("Sheet!r23"), `sum` (list of refs), `div` ([numerator ref, denominator ref]), or `values` (a literal, only for things not in the model). Optional: `scale` (multiply), `pct: true` (the value is a fraction, shown as %), `dp` (decimals in tables), `mask` (periods to blank).

The last spec for each tab is stored in Bobby Tech Daily at `sd/specs/<slug>_spec.json`; start a refresh from it.

```json
{
  "slug": "abf",                       // url hash + data file name; stable across runs
  "name": "ABF substrates",            // tab title
  "short_name": "ABF",                 // nav label
  "group": "Substrates",
  "summary": "Two or three sentences, **bold** numbers.",
  "refreshed": "2026-11-08",
  "model": {"file": "Request_ABF Model_070626.xlsx", "as_of": "2026-07-06", "source": "Broker model (client request)"},
  "periods": ["2022","2023","2024","2025","2026E","2027E","2028E","2029E","2030E"],
  "first_forecast": "2026E",
  "table_periods": ["2024","2025","2026E","2027E","2028E","2030E"],

  "balance": {"unit": "M m²/yr", "demand_label": "Demand", "supply_label": "Effective supply",
              "note": "Demand ÷ effective supply; above 100% = undersupply"},

  "demand": {"label": "Demand by end market", "unit": "M m²/yr",
    "segments": [ {"id": "ai_asic", "name": "AI ASIC", "ref": "ABF Demand!r9", "scale": 1e-6} ]},
  "supply": {"label": "Effective supply by maker", "unit": "M m²/yr",
    "segments": [ {"id": "unimicron", "name": "Unimicron", "ref": "ABF Supply!r58", "scale": 1e-6} ]},
  // segments must sum to the model's total; omit "supply" for a demand-only tab

  "demand_build": {
    "base_year": "2025", "formula": "Units × ABF area per unit = demand (area); units × ASP = revenue",
    "units_unit": "M units", "units_dp": 1, "content_label": "ABF area per unit", "content_unit": "m² per unit", "content_dp": 3,
    "value_unit": "M m²/yr", "value_dp": 2, "price_unit": "US$/substrate", "price_dp": 1, "revenue_unit": "US$ M",
    "blended": {"ref": "ABF Market Overview!r46"},
    "total_note": "…",
    "series_note": "Caption for the units × density → bits → share table",
    "ai_row_note": "Label on the AI as a percent of bits row, e.g. HBM + AI-server DDR",
    "rows": [ {"name": "AI ASIC", "ai": true, "units": {"ref": "ABF Demand!r23"},
               "content": {"div": ["ABF Demand!r9", "ABF Demand!r23"], "scale": 1e-6},
               "value": {"ref": "ABF Demand!r9", "scale": 1e-6},
               "price": {"ref": "ABF Demand!r36"}, "revenue": {"ref": "ABF Demand!r49"},
               "note": "Key assumption, numbers bold, datapoint view where it differs"} ]
  },
  "supply_build": {
    "base_year": "2025", "formula": "Capacity × utilization × yield = effective supply", "cap_unit": "k sq ft/yr", "cap_dp": 0,
    "total_note": "…",
    "cols": [ {"key": "tbw", "label": "TB per wafer", "unit": "TB", "dp": 1, "yoy": true} ],   // optional extra per-vendor columns
    "eff_label": "Share of bits",                                                          // optional label for the effective-share column
    "rows": [ {"name": "Unimicron", "capacity": {"ref": "ABF Supply!r3"}, "util": {"ref": "ABF Supply!r25"},
               "yield": {"ref": "ABF Supply!r35"}, "effective": {"ref": "ABF Supply!r58", "scale": 1e-6},
               "plans": "Announced capacity/capex/timing from datapoints, with SB refs"} ]
  },

  "ai_share": {
    "title": "How much of DRAM demand is AI?", "intro": "…", "takeaway": "**Reconciliation:** …",
    "explicit": [ {"seg": "hbm", "label": "HBM"}, {"seg": "ai", "label": "AI-server DDR (ex-HBM)"} ],
    "flex": {"seg": "gp", "label": "General-purpose server", "short": "general-purpose server",
             "slider_label": "Share of general-purpose server bits that serve AI", "default": 0},
    "growth_base": "2025",                       // optional: row treating all flex growth since this year as AI
    "all_server": ["gp", "hbm", "ai"], "all_server_label": "All server (general-purpose + AI + HBM)",
    "views": [ {"date": "2026-12-01", "who": "Kioxia (Exec Chairman, UBS)", "says": "DC/AI from **~40%** to **~60%** of bits over two years.",
                "model": "Model **51%** 2026E → **62%** 2028E", "ref": "SB #70632"} ]
  },

  "explainer": {
    "intro": "What unit the balance is measured in and why (1–2 sentences)",
    "equations": [ {"name": "Demand", "result": "ABF area demand", "result_unit": "M m²/yr",
                    "factors": [ {"label": "Units", "detail": "by chip generation", "ex": "Rubin 2027E: **6.96M**"} ],
                    "ex_result": "**1.01M m²** for Rubin in 2027E…", "note": "one or two sentences"} ],
                   // a factor label starting with ÷ or × suppresses the auto "×" operator before it
    "sensitivities": "Which assumptions move the ratio most",
    "caveats": ["Hard-coded constants, flat assumptions, one-sided factors, shared inputs, with sheet/row in `code`"]
  },

  "commentary": {
    "window": "2025-11-09 to 2026-11-09",
    "note": "Where the statements come from (one sentence)",
    "vendors": [ {"name": "Ibiden", "ticker": "4062 JT",
                  "dash": "https://apps.srsinvest.com/srs-documents-tool/<group_id>/",
                  "coverage": "3 earnings-call transcripts (Quartr), plus SRS IR 1x1 notes",
                  "events": [ {"date": "2026-10-30", "event": "2Q FY3/27 results call", "source": "Quartr transcript | Quartr deck | SRS call notes | SRS notes / broker relay | Broker / press relay | Company",
                               "items": [ {"tag": "supply|demand|pricing|utilization|inventory|lead times|LTA",
                                           "text": "**¥151bn** to fill the rest of Gama Cell 6…", "cite": "QR.1.0 or SB #12345"} ] } ] } ]
  },

  "drivers": {
    "demand_note": "…", "demand": [ {"name": "…", "unit": "…", "ref": "…", "note": "…"} ],
    "supply_note": "…", "supply": [ {"name": "…", "unit": "%", "ref": "…", "pct": true, "note": "…"} ]
  },
  "price": [ {"name": "Blended ABF ASP", "unit": "US$/unit", "ref": "ABF Market Overview!r46"} ],
  "price_note": "…",

  "levers": [
    {"id": "ai_asic_units", "label": "AI ASIC units", "side": "demand", "applies": ["ai_asic"], "mode": "pct",
     "min": -40, "max": 40, "step": 5, "base_text": "Model: **23.5M** in 2027E"},
    {"id": "util", "label": "Industry utilization", "side": "supply", "applies": "*", "mode": "abs",
     "base": 75, "min": 60, "max": 95, "step": 1, "unit": "%", "base_text": "Model holds **75%** flat"}
  ],
  // optional "from": "2027E" to start a lever later than first_forecast

  "callouts": [ {"kind": "big|pos|neg|inf|sd|contra", "impact": "vpos|pos|mix|neg|vneg", "text": "…**bold**…"} ],
  "themes": [ {"title": "…", "text": "…", "benefits": ["4062 JT"], "loses": ["INTC"]} ],
  "crosscheck": [ {"side": "supply", "driver": "…", "model": "…", "evidence": "…", "verdict": "above|below|inline|mixed", "refs": ["SB #65767"]} ],
  "dp_window": "2026-05-09 to 2026-11-08 · 150 most recent of 500 matches",
  "datapoints": {
    "supply": [ {"date": "2026-10-30", "tickers": ["3037 TT"], "impact": "pos", "text": "…", "source": "…", "ref": "SB #65929"} ],
    "demand": [ ]
  },
  "inputs": {"read": ["…"], "failed": [], "conflicts": []},
  "generated": "Generated 2026-11-08 09:40 ET · ~180k tokens est. (165k in / 15k out · 31 tool calls)"
}
```
