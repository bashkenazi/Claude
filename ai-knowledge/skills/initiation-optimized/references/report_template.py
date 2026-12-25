"""
Initiation Report — PDF Script Template
========================================
Claude: DO NOT regenerate the boilerplate in this file. 
Only fill in the INJECT blocks with data from your research.

Workflow:
  1. Copy to the run folder as <ticker>_report.py and read it fully
  2. Fill every # INJECT block (search for "INJECT"); leave no placeholder text behind
  3. Tech Daily: python scripts/to_stock_deep.py --script <ticker>_report.py ...
  4. PDF (only when asked): python <ticker>_report.py
  5. If ReportLab raises an error, fix ONLY the data causing it; do not rewrite the helpers

Both the PDF build and to_stock_deep.py refuse to run while placeholder text remains
(set ALLOW_PLACEHOLDERS=1 only to test the template itself).

Output: initiation_<TICKER>.pdf in the current working folder unless OUTPUT_PATH is set.
"""

# ── INJECT: set these four variables ──────────────────────────────────────────
TICKER      = "TICKER"          # e.g. "CRDO"
COMPANY     = "Company Name"    # e.g. "Credo Technology Group"
REPORT_DATE = "March 25, 2026"
PRICE       = "$0.00"           # current price at time of writing
MARKET_CAP  = "$0.0B"
RATING      = "BUY / HOLD / SELL"  # implied by analysis
OUTPUT_PATH = f"initiation_{TICKER}.pdf"   # relative to the run folder
# ──────────────────────────────────────────────────────────────────────

import os, sys, textwrap
from io import BytesIO
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, Image, KeepTogether
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfgen import canvas as pdfcanvas

# ── Page geometry ─────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4
MARGIN_L = MARGIN_R = 18 * mm
MARGIN_T = MARGIN_B = 20 * mm
INNER = PAGE_W - MARGIN_L - MARGIN_R   # usable width ≈ 174mm

# ── Colour palette ────────────────────────────────────────────────────────────
NAVY        = colors.HexColor("#0A1628")
NAVY_LIGHT  = colors.HexColor("#1A2E4A")
STEEL       = colors.HexColor("#2C4A6E")
SILVER      = colors.HexColor("#F4F6F9")
MID_GREY    = colors.HexColor("#DDE2EA")
DARK_GREY   = colors.HexColor("#6B7A8D")
WHITE       = colors.white
BLACK       = colors.black
LRED        = colors.HexColor("#FFF0F0")   # unactualised guidance row
LYELLOW     = colors.HexColor("#FFFBE8")   # estimated year columns
LGREEN      = colors.HexColor("#F0FAF0")   # beat rows
LORANGE     = colors.HexColor("#FFF5E6")   # in-line warning / miss rows
ACCENT_BLUE = colors.HexColor("#1E6EBF")

# ── Typography ────────────────────────────────────────────────────────────────
BASE_FONT       = "Helvetica"
BASE_FONT_BOLD  = "Helvetica-Bold"
BASE_SIZE       = 8.5
HEAD_SIZE       = 10
TITLE_SIZE      = 16

sty = getSampleStyleSheet()

def _s(name, parent="Normal", **kw):
    """Create a named ParagraphStyle without clobbering the global stylesheet."""
    p = parent if isinstance(parent, ParagraphStyle) else sty[parent]
    return ParagraphStyle(name, parent=p, **kw)

# Body styles
cs  = _s("cs",  fontName=BASE_FONT,      fontSize=BASE_SIZE, leading=11, alignment=TA_LEFT)
csb = _s("csb", fontName=BASE_FONT_BOLD, fontSize=BASE_SIZE, leading=11)
csc = _s("csc", parent=cs,             alignment=TA_CENTER)
csr = _s("csr", parent=cs,             alignment=TA_RIGHT)
csj = _s("csj", parent=cs,             alignment=TA_JUSTIFY)
css = _s("css", fontName=BASE_FONT,      fontSize=7.5,  leading=10, textColor=DARK_GREY)

# Heading styles
h1s = _s("h1s", fontName=BASE_FONT_BOLD, fontSize=HEAD_SIZE+3, leading=16,
         textColor=NAVY, spaceBefore=8, spaceAfter=4)
h2s = _s("h2s", fontName=BASE_FONT_BOLD, fontSize=HEAD_SIZE,   leading=14,
         textColor=STEEL, spaceBefore=6, spaceAfter=3)
h3s = _s("h3s", fontName=BASE_FONT_BOLD, fontSize=BASE_SIZE,   leading=12,
         textColor=NAVY_LIGHT, spaceBefore=4, spaceAfter=2)

# Bullet style
bls = _s("bls", fontName=BASE_FONT, fontSize=BASE_SIZE, leading=11,
         leftIndent=12, bulletIndent=4, spaceAfter=1)

def P(t, st=cs):
    """Wrap any value in a Paragraph. Always use this in table cells."""
    return Paragraph(str(t) if t is not None else "", st)

def Pb(t): return P(t, csb)
def Pc(t): return P(t, csc)
def Pr(t): return P(t, csr)
def Ps(t): return P(t, css)
def Ph(t): return P(t, h2s)
def Pbullet(t): return Paragraph(f"• {t}", bls)
def HR(): return HRFlowable(width="100%", thickness=0.5,
                            color=MID_GREY, spaceAfter=4, spaceBefore=4)
def PBREAK(): return PageBreak()
def SP(h=4): return Spacer(1, h)

# ── Table style helpers ───────────────────────────────────────────────────────
_BASE_TS = [
    ("FONTNAME",    (0,0), (-1,-1), BASE_FONT),
    ("FONTSIZE",    (0,0), (-1,-1), BASE_SIZE),
    ("LEADING",     (0,0), (-1,-1), 11),
    ("VALIGN",      (0,0), (-1,-1), "TOP"),
    ("LEFTPADDING", (0,0), (-1,-1), 4),
    ("RIGHTPADDING",(0,0), (-1,-1), 4),
    ("TOPPADDING",  (0,0), (-1,-1), 3),
    ("BOTTOMPADDING",(0,0),(-1,-1), 3),
    ("GRID",        (0,0), (-1,-1), 0.25, MID_GREY),
]

def header_row_style(n_cols, bg=NAVY):
    return [
        ("BACKGROUND",  (0,0), (n_cols-1, 0), bg),
        ("FONTNAME",    (0,0), (n_cols-1, 0), BASE_FONT_BOLD),
        ("TEXTCOLOR",   (0,0), (n_cols-1, 0), WHITE),
    ]

def alt_row_style(n_rows, start=1, even_bg=SILVER, odd_bg=WHITE):
    cmds = []
    for i in range(start, n_rows):
        bg = even_bg if i % 2 == 0 else odd_bg
        cmds.append(("BACKGROUND", (0,i), (-1,i), bg))
    return cmds

def _whiten_header(data):
    """Header cells are Paragraphs, which ignore TEXTCOLOR: re-style row 0 in white."""
    if not data: return data
    hs = ParagraphStyle("hdrw", parent=csb, textColor=WHITE)
    data[0] = [Paragraph(c.text, hs) if isinstance(c, Paragraph) else c for c in data[0]]
    return data

def make_table(data, col_widths, extra_style=None, repeat_header=True):
    """Build a Table with base style + optional extras. data[0] = header row."""
    if not data:
        return Paragraph("No data available.", css)
    data = _whiten_header([list(r) for r in data])
    n_cols = len(data[0])
    ts = TableStyle(_BASE_TS + header_row_style(n_cols) + alt_row_style(len(data)))
    if extra_style:
        ts.add(*extra_style) if isinstance(extra_style[0], str) else [ts.add(*cmd) for cmd in extra_style]
    t = Table(data, colWidths=col_widths, repeatRows=1 if repeat_header else 0)
    t.setStyle(ts)
    return t

def financial_table(data, col_widths, est_col_indices=None):
    """P&L / financial table with LYELLOW on estimated year columns."""
    data = _whiten_header([list(r) for r in data])
    n_cols = len(data[0])
    ts = TableStyle(_BASE_TS + header_row_style(n_cols) + alt_row_style(len(data)))
    if est_col_indices:
        for ci in est_col_indices:
            ts.add("BACKGROUND", (ci, 1), (ci, -1), LYELLOW)
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(ts)
    return t

def divider_row(n_cols, label=""):
    """Single-cell spanning divider row for table sections (e.g. Valuation rows)."""
    return [P(f"<b>{label}</b>", csb)] + [P("") for _ in range(n_cols - 1)]

# ── Header / footer canvas callback ──────────────────────────────────────────
class _HeaderFooter:
    def __init__(self, ticker, company, date):
        self.ticker  = ticker
        self.company = company
        self.date    = date

    def __call__(self, canv, doc):
        canv.saveState()
        # Header rule
        canv.setStrokeColor(NAVY)
        canv.setLineWidth(0.5)
        canv.line(MARGIN_L, PAGE_H - MARGIN_T + 4*mm,
                  PAGE_W - MARGIN_R, PAGE_H - MARGIN_T + 4*mm)
        canv.setFont(BASE_FONT, 7)
        canv.setFillColor(DARK_GREY)
        canv.drawString(MARGIN_L, PAGE_H - MARGIN_T + 5*mm,
                        f"{self.ticker}  |  {self.company}  |  {self.date}  |  INITIATION — CONFIDENTIAL")
        # Footer rule
        canv.line(MARGIN_L, MARGIN_B - 4*mm, PAGE_W - MARGIN_R, MARGIN_B - 4*mm)
        # "Page X of Y" is drawn by _NumberedCanvas once the page count is known
        canv.restoreState()

class _NumberedCanvas(pdfcanvas.Canvas):
    """Defers each page so the footer can say Page X of Y."""
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self._pages = []
    def showPage(self):
        self._pages.append(dict(self.__dict__)); self._startPage()
    def save(self):
        n = len(self._pages)
        for st in self._pages:
            self.__dict__.update(st)
            self.setFont(BASE_FONT, 7); self.setFillColor(DARK_GREY)
            self.drawRightString(PAGE_W - MARGIN_R, MARGIN_B - 8*mm,
                                 f"Page {self._pageNumber} of {n}  |  Research prepared by Claude")
            super().showPage()
        super().save()

# ── Cover page navy header ────────────────────────────────────────────────────
def cover_header_block(ticker, company, price, market_cap, rating, date):
    """Returns a Table that renders as the navy cover header band."""
    data = [
        [Paragraph(f"<font color='white'><b>{company}</b></font>",
                   _s("ch", fontName=BASE_FONT_BOLD, fontSize=TITLE_SIZE,
                      leading=20, textColor=WHITE)),
         Paragraph(f"<font color='white'>{rating}</font>",
                   _s("cr", fontName=BASE_FONT_BOLD, fontSize=12,
                      leading=16, textColor=WHITE, alignment=TA_RIGHT))],
        [Paragraph(f"<font color='#AAC4E8'>{ticker}  ·  Initiation of Coverage  ·  {date}</font>",
                   _s("cs2", fontName=BASE_FONT, fontSize=9, textColor=colors.HexColor("#AAC4E8"))),
         Paragraph(f"<font color='#AAC4E8'>Price: {price}  |  Mkt Cap: {market_cap}</font>",
                   _s("cr2", fontName=BASE_FONT, fontSize=9,
                      textColor=colors.HexColor("#AAC4E8"), alignment=TA_RIGHT))],
    ]
    t = Table(data, colWidths=[INNER * 0.65, INNER * 0.35])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,-1), NAVY),
        ("TOPPADDING",   (0,0), (-1,-1), 10),
        ("BOTTOMPADDING",(0,0), (-1,-1), 10),
        ("LEFTPADDING",  (0,0), (-1,-1), 12),
        ("RIGHTPADDING", (0,0), (-1,-1), 12),
        ("VALIGN",       (0,0), (-1,-1), "MIDDLE"),
    ]))
    return t

# ── Stock chart generator ─────────────────────────────────────────────────────
def build_price_chart(dates, prices, events=None, consensus_pt=None,
                      width_pts=None, height_pts=None):
    """
    Build annotated 2-year weekly price chart. Returns ReportLab Image flowable.

    Parameters
    ----------
    dates        : list of datetime objects (weekly, ~104 points)
    prices       : list of float (closing prices, same length as dates)
    events       : list of dict — each with keys:
                     date (datetime), label (str),
                     type: "beat"|"miss"|"warning"|"upgrade"|"guidance"
    consensus_pt : float or None — dashed horizontal consensus price target line
    width_pts    : float, defaults to INNER (in points)
    height_pts   : float, defaults to INNER * 0.45
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    import numpy as np

    if width_pts is None:  width_pts  = float(INNER)
    if height_pts is None: height_pts = float(INNER * 0.45)
    if events is None:     events     = []

    fig_w = width_pts  / 72   # points → inches
    fig_h = height_pts / 72

    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#F8FAFC")

    # Price line
    ax.plot(dates, prices, color="#1A3A5C", linewidth=1.2, zorder=3)
    ax.fill_between(dates, prices, alpha=0.07, color="#1A3A5C", zorder=2)

    # Event markers
    _COLOURS = {
        "beat":     ("#2E7D32", "^", 7),
        "miss":     ("#C62828", "v", 7),
        "warning":  ("#E65100", "D", 6),
        "upgrade":  ("#1565C0", "o", 6),
        "guidance": ("#6A1B9A", "s", 6),
    }
    for ev in events:
        etype = ev.get("type", "guidance")
        ec, marker, ms = _COLOURS.get(etype, ("#555555", "o", 6))
        # Find nearest price on that date
        diffs = [abs((d - ev["date"]).days) for d in dates]
        idx = int(np.argmin(diffs))
        ax.scatter(dates[idx], prices[idx], color=ec, marker=marker,
                   s=ms**2, zorder=5, linewidths=0)
        # Short label above/below
        offset = max(prices) * 0.015
        ax.annotate(ev.get("label", ""), xy=(dates[idx], prices[idx]),
                    xytext=(0, 8 if etype in ("beat","upgrade") else -12),
                    textcoords="offset points", fontsize=5.5, color=ec,
                    ha="center", va="bottom", zorder=6)

    # Consensus PT dashed line
    if consensus_pt:
        ax.axhline(consensus_pt, color="#1E6EBF",
                   linewidth=0.8, linestyle="--", alpha=0.7, zorder=4,
                   label=f"Consensus PT: ${consensus_pt:.0f}")
        ax.legend(fontsize=6, loc="upper left", framealpha=0.7)

    # Axes formatting
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=30, ha="right", fontsize=6)
    plt.yticks(fontsize=6)
    ax.yaxis.set_major_formatter(lambda x, _: f"${x:,.0f}")
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["left","bottom"]].set_color("#CCCCCC")
    ax.grid(axis="y", color="#E8ECF0", linewidth=0.5, zorder=1)
    ax.set_xlim(dates[0], dates[-1])
    plt.tight_layout(pad=0.3)

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return Image(buf, width=width_pts, height=height_pts)

# ── Validation helper ─────────────────────────────────────────────────────────
def _validate_table_data(data, label):
    """Catch common errors before ReportLab sees them."""
    if not data:
        print(f"[WARN] {label}: empty data, skipping table.")
        return False
    n = len(data[0])
    for i, row in enumerate(data):
        if len(row) != n:
            print(f"[ERROR] {label} row {i}: expected {n} cols, got {len(row)}. Fix before running.")
            return False
        for j, cell in enumerate(row):
            if not isinstance(cell, (Paragraph, str, int, float, type(None))):
                print(f"[WARN] {label} row {i} col {j}: raw {type(cell).__name__} — wrapping in P()")
                data[i][j] = P(str(cell))
    return True

# =============================================================================
# INJECT SECTION — fill everything below this line with research data
# =============================================================================

# ── INJECT 1: Thesis paragraphs (cover page) ─────────────────────────────────
# Write 2-3 paragraphs as plain strings. HTML bold <b>text</b> is supported.
THESIS_PARAGRAPHS = [
    # INJECT: replace with actual thesis
    "INJECT: <b>Investment thesis paragraph 1.</b> Describe the core opportunity, "
    "what is changing, and why the market is mispricing it.",

    "INJECT: Paragraph 2. Expand on the key drivers — end market inflections, "
    "company-specific catalysts, and estimate revision path.",

    "INJECT: Paragraph 3. Frame the risk/reward. State the bull case succinctly and "
    "acknowledge the primary bear case. What resolves the debate?",
]

# ── INJECT 2: Key financial summary (cover page table) ───────────────────────
# Rows: metric name + one value per year column.
# Add valuation rows at bottom separated by a divider row.
# est_cols = 0-based column indices (excluding col 0) that are estimates → LYELLOW
FIN_YEARS    = ["FY20A","FY21A","FY22A","FY23A","FY24A","FY25A","FY26E","FY27E"]
FIN_EST_COLS = [7, 8]   # 0-based index in the full row (col 0 = metric label)

# INJECT: replace placeholder values with real data
FIN_DATA = [
    # Header row — built automatically below, do not add here
    ["Revenue ($M)",     "—","—","—","—","—","—","—","—"],
    ["  YoY Growth",     "—","—","—","—","—","—","—","—"],
    ["Gross Margin %",   "—","—","—","—","—","—","—","—"],
    ["EBITDA ($M)",      "—","—","—","—","—","—","—","—"],
    ["EBITDA Margin %",  "—","—","—","—","—","—","—","—"],
    ["EPS (Non-GAAP)",   "—","—","—","—","—","—","—","—"],
    ["FCF ($M)",         "—","—","—","—","—","—","—","—"],
    # Divider then valuation rows
    ["── Valuation ──",  "","","","","","","",""],
    ["NTM P/E",          "—","—","—","—","—","—","—","—"],
    ["EV/EBITDA",        "—","—","—","—","—","—","—","—"],
    ["EV/Sales",         "—","—","—","—","—","—","—","—"],
]

# ── INJECT 3: Price chart data ────────────────────────────────────────────────
# Replace with real FactSet weekly price series.
# events: list of {"date": datetime(...), "label": "Q3 Beat", "type": "beat"|"miss"|"warning"|"upgrade"|"guidance"}
import datetime as dt
CHART_DATES  = []  # INJECT: list of datetime.date objects, weekly, ~104 points
CHART_PRICES = []  # INJECT: list of floats, closing prices
CHART_EVENTS = []  # INJECT: list of event dicts (see above)
CHART_PT     = None  # INJECT: float consensus price target, or None

# ── INJECT 4: Executive Summary ──────────────────────────────────────────────
EXEC_OVERVIEW = (
    # INJECT: 2-3 sentence company overview
    "INJECT: Company overview: how it makes money, market position, why cover it now."
)
EXEC_CHANGES = [
    # INJECT: 2-4 bullet strings
    "INJECT: Key structural or idiosyncratic change driving the thesis.",
    "INJECT: Whether this is company-level, industry-level, or macro.",
    "INJECT: Why now is the right time.",
]
EXEC_BULL = "INJECT: bull case in one sentence."
EXEC_BEAR = "INJECT: bear case in one sentence."
EXEC_DEBATE = "INJECT: what resolves the debate."

# Key Variables table — cols: #, Variable, Why It Matters, Current Read, Track Via
KEY_VARS_DATA = [
    [Pb("#"), Pb("Variable"), Pb("Why It Matters"), Pb("Current Read"), Pb("Track Via")],
    # INJECT rows:
    [Pc("1"), P("INJECT variable"), P("INJECT why"), P("INJECT read"), P("INJECT how")],
    [Pc("2"), P("INJECT variable"), P("INJECT why"), P("INJECT read"), P("INJECT how")],
    [Pc("3"), P("INJECT variable"), P("INJECT why"), P("INJECT read"), P("INJECT how")],
]

# ── INJECT 5: Business Overview ───────────────────────────────────────────────
BIZ_VALUE_PROP      = "INJECT: value proposition paragraph."
BIZ_CUSTOMER        = "INJECT: customer profile + key suppliers paragraph."
BIZ_SUPPLY_CHAIN    = "INJECT: supply chain position paragraph."
BIZ_CAPEX           = "INJECT: capital allocation paragraph."
BIZ_WHAT_MATTERS    = [
    "INJECT: value prop to customer bullet.",
    "INJECT: competitive advantage bullet.",
    "INJECT: KPI history + sensitivity bullet.",
    "INJECT: what is changing bullet.",
]
BIZ_COST_STRUCTURE = [
    "INJECT: gross margin profile.",
    "INJECT: operating leverage.",
    "INJECT: capital intensity.",
    "INJECT: long-term margin targets vs current.",
]

# Segment Table 1 — Commentary
# Cols: Segment | % Rev | % EBIT | Key Product | Near-Term Commentary | Longer-Term Commentary
SEG_COMMENTARY_DATA = [
    [Pb("Segment"), Pb("% Rev"), Pb("% EBIT"), Pb("Key Product"),
     Pb("Near-Term (FY+1)"), Pb("Longer-Term")],
    # INJECT rows — one per segment:
    [P("Segment A"), Pc("—%"), Pc("N/D"), P("Product"), P("Commentary"), P("Commentary")],
]

# Segment Table 2 — TAM + Market Share
# Cols: Segment | TAM (RC est.) | TAM Growth | Est. Mkt Share | Share Trend
SEG_TAM_DATA = [
    [Pb("Segment"), Pb("TAM (RC Est.)"), Pb("TAM Growth"), Pb("Est. Mkt Share"), Pb("Share Trend")],
    # INJECT rows:
    [P("Segment A"), P("$—B"), P("—% CAGR"), Pc("—%"), P("Stable / Growing / Declining")],
]

# ── INJECT 6: Financial Analysis ──────────────────────────────────────────────

# Guidance beat table
# Cols: Quarter | Rep Rev | vs Own Guide | vs Street | EPS vs Street |
#        Fwd Qtr Guide Given | Street Fwd Est. at Time | Fwd Guide vs Street
GUIDANCE_DATA = [
    [Pb("Quarter"), Pb("Rep. Rev"), Pb("vs Own Guide"), Pb("vs Street"),
     Pb("EPS vs Street"), Pb("Fwd Guide Given"), Pb("Street Fwd Est."), Pb("Fwd vs Street")],
    # INJECT rows — most recent first. Flag unactualised row with bg=LRED via extra_style.
    [Pc("Q4 FY25"), Pr("$—M"), Pc("—"), Pc("—"), Pc("—"), Pr("$—M"), Pr("$—M"), Pc("—")],
    [Pc("Q3 FY25"), Pr("$—M"), Pc("—"), Pc("—"), Pc("—"), Pr("$—M"), Pr("$—M"), Pc("—")],
    [Pc("Q2 FY25"), Pr("$—M"), Pc("—"), Pc("—"), Pc("—"), Pr("$—M"), Pr("$—M"), Pc("—")],
    [Pc("Q1 FY25"), Pr("$—M"), Pc("—"), Pc("—"), Pc("—"), Pr("$—M"), Pr("$—M"), Pc("—")],
]
# INJECT: index of the unactualised (most recent forward guidance) row, 1-based:
GUIDANCE_LRED_ROW = 1

# ── INJECT 7: Inflection Analysis ────────────────────────────────────────────
INFLECTION_END_MARKET = [
    # INJECT: bullet strings with sourcing (date, source)
    "INJECT: TAM expansion / demand inflection datapoint (source, date).",
]
# Management sentiment table — cols: Period | Key Statement/Tone | Significance
MGMT_SENTIMENT_DATA = [
    [Pb("Period"), Pb("Key Statement / Tone"), Pb("Significance")],
    # INJECT rows:
    [Pc("Q4 FY25"), P("INJECT quote or tone"), P("INJECT significance")],
]
INFLECTION_SUPPLY_CHAIN = [
    # INJECT: bullet strings with sourcing
    "INJECT: customer capex commitment / supply chain inflection (source, date).",
]

# ── INJECT 8: Competitive Landscape ──────────────────────────────────────────
PEER_PROSE = [
    # INJECT: one paragraph string per close peer
    "INJECT: Peer 1: business model, size, strategic focus, key differences from subject.",
    "INJECT: Peer 2: business model, size, strategic focus, key differences from subject.",
]
# Competitor financial + valuation table
# Cols: Company | Focus | Mkt Cap | FY[A] Rev | FY[E+1] Rev | FY[E+2] Rev |
#        FY[E+1] EPS | FY[E+2] EPS | FY[E+1] P/E | FY[E+2] P/E | Notes
# Subject company MUST be first row (highlighted)
COMP_TABLE_DATA = [
    [Pb("Company"), Pb("Focus"), Pb("Mkt Cap"), Pb("FY[A] Rev"),
     Pb("FY[E+1] Rev"), Pb("FY[E+2] Rev"), Pb("FY[E+1] EPS"),
     Pb("FY[E+2] EPS"), Pb("FY[E+1] P/E"), Pb("FY[E+2] P/E"), Pb("Notes")],
    # INJECT: subject company first (will be highlighted), then peers
    [Pb(TICKER), P("Subject"), P("$—B"), P("$—M"), P("$—M"), P("$—M"),
     Pr("$—"), Pr("$—"), Pr("—x"), Pr("—x"), P("")],
    [P("Peer 1"),  P("—"),     P("$—B"), P("$—M"), P("$—M"), P("$—M"),
     Pr("$—"), Pr("$—"), Pr("—x"), Pr("—x"), P("")],
]
# Competitive risk by segment
# Cols: Segment | Company Position | Competitor(s) | Risk Level
COMP_RISK_DATA = [
    [Pb("Segment"), Pb("Company Position"), Pb("Competitor(s)"), Pb("Risk Level")],
    # INJECT rows:
    [P("Segment A"), P("INJECT position"), P("INJECT peers"), Pc("High / Med / Low")],
]

# ── INJECT 9: End Market Analysis ────────────────────────────────────────────
# One entry per segment — dict with keys: name, tam, penetration, trends, pricing,
# barriers, risks
END_MARKETS = [
    {
        "name":        "INJECT: Segment Name",
        "tam":         "INJECT: TAM size and methodology.",
        "penetration": "INJECT: current penetration + growth rate.",
        "trends":      ["INJECT: secular trend 1.", "INJECT: secular trend 2."],
        "pricing":     "INJECT: industry pricing power.",
        "barriers":    "INJECT: barriers to entry.",
        "risks":       "INJECT: industry risks.",
    },
]

# ── INJECT 10: Valuation ──────────────────────────────────────────────────────
VALUATION_NARRATIVE = "INJECT: valuation narrative paragraph — current vs. history, premium/discount rationale."

# Historical multiples table
# Cols: Metric | Current | 1yr Avg | 3yr Avg | 5yr Avg
MULT_DATA = [
    [Pb("Metric"), Pb("Current"), Pb("1yr Avg"), Pb("3yr Avg"), Pb("5yr Avg")],
    [P("NTM P/E"),       Pr("—x"), Pr("—x"), Pr("—x"), Pr("—x")],
    [P("EV/EBITDA"),     Pr("—x"), Pr("—x"), Pr("—x"), Pr("—x")],
    [P("EV/Sales"),      Pr("—x"), Pr("—x"), Pr("—x"), Pr("—x")],
    [P("P/FCF"),         Pr("—x"), Pr("—x"), Pr("—x"), Pr("—x")],
]

# Broker PT table
# Cols: Broker | Rating | PT | Methodology | Key Assumptions | Last Updated
BROKER_PT_DATA = [
    [Pb("Broker"), Pb("Rating"), Pb("PT"), Pb("Methodology"), Pb("Key Assumptions"), Pb("Updated")],
    # INJECT rows:
    [P("INJECT"), Pc("Buy"), Pr("$—"), P("DCF / EV/Sales"), P("INJECT assumptions"), Ps("INJECT date")],
]

HOLDER_BULLETS = [
    "INJECT: major institutional holder + recent 13F change.",
    "INJECT: insider ownership % and alignment comment.",
    "INJECT: short interest % float, days to cover, trend.",
]
CATALYST_BULLETS = [
    "INJECT: upcoming earnings date and what to watch.",
    "INJECT: analyst day / product launch / regulatory decision.",
]

# ── INJECT 11: Bull / Bear ────────────────────────────────────────────────────
BULL_POINTS = [
    "INJECT: bull point 1.",
    "INJECT: bull point 2.",
    "INJECT: bull point 3.",
]
BEAR_POINTS = [
    "INJECT: bear point 1.",
    "INJECT: bear point 2.",
    "INJECT: bear point 3.",
]
BULL_BEAR_SYNTHESIS = "INJECT: synthesis paragraph — what is the key variable that resolves the debate."

# ── INJECT 12: Key Questions to Monitor ──────────────────────────────────────
# Format per row: (question_text, why_it_matters, how_to_check)
KEY_QUESTIONS = [
    ("INJECT: what to watch", "INJECT: why it matters", "INJECT: how to check"),
    ("INJECT: what to watch", "INJECT: why it matters", "INJECT: how to check"),
    ("INJECT: what to watch", "INJECT: why it matters", "INJECT: how to check"),
]

# Management table — AFTER key questions
# Cols: Name | Title | Tenure | Start Date | Prior Role | Compensation
MGMT_CHANGES_BULLETS = [
    # INJECT: bullet strings for major changes last 12mo (can be empty list)
]
MGMT_DATA = [
    [Pb("Name"), Pb("Title"), Pb("Tenure"), Pb("Start"), Pb("Prior Role"), Pb("Compensation")],
    # INJECT rows:
    [Pb("INJECT"), P("CEO"), P("— yrs"), Ps("INJECT"), P("INJECT prior role"), P("$—")],
]

# ── INJECT 13: Risk Factors ───────────────────────────────────────────────────
# Cols: Risk | Description | Severity (H/M/L) | Likelihood (H/M/L) | Mitigant
RISK_DATA = [
    [Pb("Risk"), Pb("Description"), Pb("Severity"), Pb("Likelihood"), Pb("Mitigant")],
    # INJECT rows:
    [Pb("INJECT risk name"), P("INJECT description"), Pc("H"), Pc("M"), P("INJECT mitigant")],
]

# ── INJECT 14: Reading Tracker ────────────────────────────────────────────────
# ── INJECT 13b: Primer, our view, our numbers vs consensus, what moves the stock ──────────────
# All optional: leave empty ("" / []) when not filled and log the gap in READING_TRACKER. Tables are lists of
# rows, header row first, plain strings (bold/italic tags allowed). Spec: references/report-template.md §2b, 3b, 7b, 14.
PRIMER_OVERVIEW    = []   # 1-2 paragraph strings
PRIMER_VALUE_CHAIN = []   # Stage | Who (leaders) | What they sell | Pricing power and margins | Where the company sits
PRIMER_ECONOMICS   = []   # bullet strings
PRIMER_CYCLE       = []   # bullet strings
PRIMER_DRIVERS     = []   # Driver | How it reaches revenue or EPS | Sensitivity | Where to track it
PRIMER_GLOSSARY    = []   # Term | Plain meaning | Why it matters for this stock
PRIMER_READING     = []   # Date | Primer | Why read it
VS_STREET_SOURCE   = ""   # which SRS model, or "No SRS model for this name: ..."
VS_STREET_DATA     = []   # Metric | Period | SRS | Consensus | Gap (%) | Driver of the gap | What would prove it
VS_STREET_NOTES    = []   # bullet strings
MOVES_SUMMARY      = []   # bullet strings
MOVES_SIGNALS      = []   # Signal | Verdict | How it works | t-stat | Reading now | Read now
MOVES_LEADING      = []   # Indicator | Leads revenue growth by | Correlation | Latest reading | Source
MOVES_TRENDS       = []   # bullet strings
OUR_VIEW_NOW       = ""   # 2-3 sentences
OUR_VIEW_HISTORY   = []   # Date | What we said or did | Where | Price then | Move since | Right or wrong, and why
OUR_WORK           = []   # Date | Item | Owner | What it holds | Link
DELTA_SINCE        = ""   # update mode only: date of the previous deep dive
DELTA_SUMMARY      = []   # update mode only: bullet strings
DELTA_DATA         = []   # update mode only: Section | Before | Now | Why it changed

# ── INJECT 13c: Thesis and conviction (Thesis tab / Section 1b) ───────────────
# Spec: references/report-template.md §1b and references/thesis-conviction.md. All optional; empty fields are left out.
THESIS_PITCH       = []   # claim-plus-math bullet strings, one per driver; the last reads "Net: <stance>, conviction X/10 (band)"
THESIS_OVERALL     = ""   # "7/10; 8 with <confirming datapoint>, 5 if <breaking datapoint>. <one line on how the number was reached>"
THESIS_CONVICTION  = []   # # | Tenet | Conviction (1-10) | Support (Tier 1 / 2 / 3 counts) | What would break it
# One dict per tenet (3-6), in the order of THESIS_CONVICTION:
# {"title": "Tenet 1 - <falsifiable, quantified stance>", "conviction": 7, "read": "<Investment read, 1-2 sentences>",
#  "bullets": ["<dot> <b>YYYY-MM-DD</b> | Source: ... | <b>figure</b> - context (SB id)"],
#  "subtenets": [{"title": "<customer (x% of revenue) / product / region>", "bullets": [...]}]}
THESIS_TENETS      = []
THESIS_CHANGE_MIND = []   # bullet strings: what would change our mind, tenet by tenet

# List of (category, source, status) tuples
# Status: "Read" | "Not available — [reason]" | "Covered by Notion page [X]"
READING_TRACKER = [
    # INJECT: one row per source attempted
    ("Filings",       "10-K FY2024",            "Read"),
    ("Filings",       "10-Q Q3 FY2024",         "Read"),
    ("Transcripts",   "Q4 FY24 Earnings",       "Read"),
    ("Sell-side",     "GS Initiation",          "Read"),
]


# ── INJECT 15: Products explained (start of Business tab / Section 2) ─────────
PRODUCTS_PRIMER = "INJECT: one plain-English paragraph on what the company sells and where it ends up."
# Cols: Product / family | What it is | What it does for the customer | Where it ends up | % of revenue | Competing products
PRODUCTS_DATA = [
    ["Product / family", "What it is", "What it does for the customer", "Where it ends up", "% of revenue", "Competing products / substitutes"],
    ["INJECT product", "INJECT", "INJECT", "INJECT", "INJECT", "INJECT"],
]

# ── INJECT 16: Market share (start of Competition tab / Section 5) ────────────
# One dict per market; rows = [company, share now, share ~3 yrs ago, trend, why]; subject company first.
MARKET_SHARE_DATA = [
    {"market": "INJECT market", "size": "INJECT size (source, date)", "basis": "revenue",
     "source": "INJECT tracker, date; cross-check", "rows": [["INJECT company", "—%", "—%", "gaining / stable / losing", "INJECT why"]]},
]
MARKET_SHARE_NOTES = ["INJECT: who is gaining or losing share and why."]

# ── INJECT 17: The debate, last 9 months (Debate tab / Section 9) ─────────────
DEBATE_NOW = "INJECT: the debate today in 3-5 sentences: the question, each side's best evidence, what the stock prices in."
# One row per month (or per debate phase), oldest first.
# Cols: Period | Stock move (abs / vs SOX or benchmark) | What the debate was | Datapoints that moved it (source, date) | Where it landed
DEBATE_TIMELINE = [
    ["Period", "Stock move", "What the debate was", "Datapoints that moved it", "Where it landed"],
    ["INJECT Mon-YY", "INJECT", "INJECT", "INJECT", "INJECT"],
]
DEBATE_SHIFTS = ["INJECT: how the debate shifted over the 9 months, and what that says about what matters now."]
# Sell-side tech specialist / desk views from the Tech Specialist folder (dated, attributed)
TECH_SPECIALIST_NOTES = ["INJECT: desk or specialist view (Firm, person, date): the datapoint or positioning read."]

# ── INJECT 18: Datapoints, expert calls, independent research (Datapoints tab) ─
# Every datapoint that passed the Datapoint Filter, newest first.
# Cols: Date | Datapoint | Primary source | Where found (secondary) | Source type | Tenet | Impact
# Tenet = "T1".."T6" from THESIS_TENETS, or "Other". (A 6-column table without Tenet still renders.)
DATAPOINTS = [
    ["Date", "Datapoint", "Primary source", "Where found", "Source type", "Tenet", "Impact"],
    ["INJECT YYYY-MM-DD", "INJECT", "INJECT", "INJECT", "INJECT", "INJECT T1", "positive / negative / mixed"],
]
# Every AlphaSense expert call read in the window, newest first.
# Cols: Date | Expert (role, current/former, company) | Key takeaways (numbers first) | Read for the thesis
EXPERT_CALLS = [
    ["Date", "Expert", "Key takeaways", "Read for the thesis"],
    ["INJECT", "INJECT", "INJECT", "INJECT"],
]
# SemiAnalysis, paid Substacks (Funda AI, TMT Breakout, ...), Citrini, Stratechery and other independents.
# Cols: Date | Source | Piece | View on the company | Key datapoints
INDEPENDENT_RESEARCH = [
    ["Date", "Source", "Piece", "View on the company", "Key datapoints"],
    ["INJECT", "INJECT", "INJECT", "INJECT", "INJECT"],
]

# =============================================================================
# BUILD — do not modify below this line
# =============================================================================

PLACEHOLDER_MARKS = ("INJECT", "Segment A", "$—B", "$—M", "—x", "— yrs", "Peer 1")

def find_placeholders(ns=None):
    """Return the names of fields that still hold template placeholder text."""
    ns = ns if ns is not None else globals()
    hits = []
    def walk(v):
        if isinstance(v, Paragraph): v = v.text
        if isinstance(v, str): return any(m in v for m in PLACEHOLDER_MARKS)
        if isinstance(v, dict): return any(walk(x) for x in v.values())
        if isinstance(v, (list, tuple)): return any(walk(x) for x in v)
        return False
    for k, v in ns.items():
        if k.isupper() and k not in ("PLACEHOLDER_MARKS",) and walk(v):
            hits.append(k)
    return hits

def _rows(data, bold_first_col=False):
    """Wrap a header-first list of lists in Paragraphs (header row bold)."""
    out = []
    for i, r in enumerate(data):
        out.append([c if isinstance(c, Paragraph) else (Pb(c) if i == 0 or (bold_first_col and j == 0) else P(c))
                    for j, c in enumerate(r)])
    return out

def _even(n): return [INNER / n] * n

def _render_products(s):
    if PRODUCTS_PRIMER or PRODUCTS_DATA:
        s.append(P("<b>What the products are</b>", h2s))
        if PRODUCTS_PRIMER: s.append(Paragraph(PRODUCTS_PRIMER, csj)); s.append(SP(4))
        if PRODUCTS_DATA:
            s.append(make_table(_rows(PRODUCTS_DATA, True), _even(len(PRODUCTS_DATA[0])))); s.append(SP(6))

def _render_share(s):
    for ms in MARKET_SHARE_DATA or []:
        s.append(P(f"<b>Market share: {ms.get('market', '')}</b>", h2s))
        meta = " · ".join(f"<b>{k.title()}:</b> {ms[k]}" for k in ("size", "basis", "source") if ms.get(k))
        if meta: s.append(Paragraph(meta, css)); s.append(SP(3))
        rows = _rows([["Company", "Share now", "~3 yrs ago", "Trend", "Why"]] + list(ms.get("rows", [])))
        s.append(make_table(rows, [34*mm, 20*mm, 20*mm, 20*mm, INNER - 94*mm])); s.append(SP(6))
    if MARKET_SHARE_NOTES:
        s.append(P("<b>Share shifts</b>", h2s))
        for b in MARKET_SHARE_NOTES: s.append(Pbullet(b))
        s.append(SP(6))

def _fin_table():
    if not FIN_DATA: return Paragraph("No data available.", css)
    header = _whiten_header([[Pb("Metric")] + [Pb(y) for y in FIN_YEARS]])[0]
    _div = ParagraphStyle("divw", parent=csb, textColor=WHITE)
    rows   = [[P(str(r[0]).strip("─ "), _div) if str(r[0]).startswith("──") else P(r[0])] + [Pr(v) for v in r[1:]]
              for r in FIN_DATA]
    # Mark divider rows
    extra = []
    for i, r in enumerate(FIN_DATA):
        if str(r[0]).startswith("──"):
            extra += [("BACKGROUND", (0, i+1), (-1, i+1), NAVY_LIGHT),
                      ("TEXTCOLOR",  (0, i+1), (-1, i+1), WHITE),
                      ("FONTNAME",   (0, i+1), (-1, i+1), BASE_FONT_BOLD)]
    cw = [38*mm] + [(INNER - 38*mm) / len(FIN_YEARS)] * len(FIN_YEARS)
    ts = TableStyle(_BASE_TS + header_row_style(len(header)) + alt_row_style(len(rows)+1))
    for ci in FIN_EST_COLS:   # full-row index: col 0 = metric label, so FY26E in FIN_YEARS[6] is col 7
        ts.add("BACKGROUND", (ci, 1), (ci, -1), LYELLOW)
    for cmd in extra:         # divider rows last, so they stay navy across estimate columns
        ts.add(*cmd)
    t = Table([header] + rows, colWidths=cw, repeatRows=1)
    t.setStyle(ts)
    return t

def _guidance_table():
    if not GUIDANCE_DATA: return Paragraph("No data available.", css)
    data = _whiten_header([row[:] for row in GUIDANCE_DATA])
    _validate_table_data(data, "Guidance")
    cw = [INNER/8] * 8
    ts = TableStyle(_BASE_TS + header_row_style(8) + alt_row_style(len(data)))
    if 0 < GUIDANCE_LRED_ROW < len(data):
        ts.add("BACKGROUND", (0, GUIDANCE_LRED_ROW), (-1, GUIDANCE_LRED_ROW), LRED)
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(ts)
    return t

def _comp_table():
    if not COMP_TABLE_DATA: return Paragraph("No data available.", css)
    data = _whiten_header([row[:] for row in COMP_TABLE_DATA])
    _validate_table_data(data, "Comp table")
    cw_unit = INNER / 11
    cw = [cw_unit * 1.2, cw_unit * 1.0] + [cw_unit * 0.87] * 9
    ts = TableStyle(_BASE_TS + header_row_style(11) + alt_row_style(len(data)))
    # Highlight subject company row
    ts.add("BACKGROUND",  (0, 1), (-1, 1), colors.HexColor("#EBF2FB"))
    ts.add("FONTNAME",    (0, 1), (-1, 1), BASE_FONT_BOLD)
    ts.add("LINEABOVE",   (0, 1), (-1, 1), 1.0, ACCENT_BLUE)
    ts.add("LINEBELOW",   (0, 1), (-1, 1), 1.0, ACCENT_BLUE)
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(ts)
    return t

def _reading_tracker_table():
    header = _whiten_header([[Pb("Category"), Pb("Source"), Pb("Status")]])[0]
    if not READING_TRACKER: return Paragraph("No sources logged.", css)
    rows   = [[P(c), P(s), P(st)] for c, s, st in READING_TRACKER]
    cw = [30*mm, INNER - 30*mm - 50*mm, 50*mm]
    ts = TableStyle(_BASE_TS + header_row_style(3) + alt_row_style(len(rows)+1))
    for i, (_, _, st) in enumerate(READING_TRACKER):
        if st.startswith("Not"):
            ts.add("BACKGROUND", (0, i+1), (-1, i+1), LORANGE)
    t = Table([header] + rows, colWidths=cw, repeatRows=1)
    t.setStyle(ts)
    return t

def build():
    left = find_placeholders()
    if left and not os.environ.get("ALLOW_PLACEHOLDERS"):
        sys.exit(f"Placeholder text still in: {', '.join(left)}. Fill them (or empty them) before building.")
    hf = _HeaderFooter(TICKER, COMPANY, REPORT_DATE)
    doc = SimpleDocTemplate(
        OUTPUT_PATH, pagesize=A4,
        leftMargin=MARGIN_L, rightMargin=MARGIN_R,
        topMargin=MARGIN_T + 6*mm, bottomMargin=MARGIN_B + 6*mm,
        onFirstPage=hf, onLaterPages=hf,
        title=f"{TICKER} Initiation", author="Claude"
    )

    s = []  # story

    # ── COVER PAGE ────────────────────────────────────────────────────────────────────────
    s.append(cover_header_block(TICKER, COMPANY, PRICE, MARKET_CAP, RATING, REPORT_DATE))
    s.append(SP(10))

    for para in THESIS_PARAGRAPHS:
        s.append(Paragraph(para, csj))
        s.append(SP(5))

    # Price chart
    if CHART_DATES and CHART_PRICES:
        s.append(SP(6))
        s.append(build_price_chart(CHART_DATES, CHART_PRICES,
                                   CHART_EVENTS, CHART_PT))
        s.append(SP(6))
    else:
        s.append(Paragraph("<i>[Price chart: inject CHART_DATES + CHART_PRICES]</i>", css))
        s.append(SP(6))

    s.append(P("<b>Key Financial Summary</b>", h1s))
    s.append(_fin_table())
    s.append(PBREAK())

    # ── CONTENTS ───────────────────────────────────────────────────────────────────────
    s.append(P("Contents", h1s)); s.append(HR())
    for i, name in enumerate(["Executive Summary", "Business Overview", "Financial Analysis", "Inflection Analysis",
                              "Competitive Landscape", "End Market Analysis", "Valuation", "Bull Case vs. Bear Case",
                              "The Debate: Last 9 Months", "Datapoints, Expert Calls and Independent Research",
                              "Key Questions to Monitor + Management", "Risk Factors", "Research Sources"], 1):
        s.append(P(f"{i}  {name}", cs))
    s.append(PBREAK())

    # ── SECTION 1: EXECUTIVE SUMMARY ─────────────────────────────────────────
    s.append(P("1  Executive Summary", h1s)); s.append(HR())
    s.append(P("<b>Company overview</b>", h2s))
    s.append(Paragraph(EXEC_OVERVIEW, csj)); s.append(SP(6))
    s.append(P("<b>What is changing</b>", h2s))
    for b in EXEC_CHANGES: s.append(Pbullet(b))
    s.append(SP(6))
    s.append(P("<b>Bull case</b>", h3s)); s.append(Paragraph(EXEC_BULL, cs))
    s.append(P("<b>Bear case</b>", h3s)); s.append(Paragraph(EXEC_BEAR, cs))
    s.append(P("<b>What resolves the debate</b>", h3s)); s.append(Paragraph(EXEC_DEBATE, cs))
    s.append(SP(8))
    s.append(P("<b>3 Key Variables</b>", h2s))
    _validate_table_data(KEY_VARS_DATA, "Key Variables")
    cw5 = [8*mm, 30*mm, 50*mm, 40*mm, 40*mm]
    s.append(make_table(KEY_VARS_DATA, cw5))
    s.append(PBREAK())

    # ── SECTION 2: BUSINESS OVERVIEW ─────────────────────────────────────────
    s.append(P("2  Business Overview", h1s)); s.append(HR()); _render_products(s)
    for label, text in [
        ("Value proposition",       BIZ_VALUE_PROP),
        ("Customer profile + key suppliers", BIZ_CUSTOMER),
        ("Supply chain position",   BIZ_SUPPLY_CHAIN),
    ]:
        s.append(P(f"<b>{label}</b>", h2s))
        s.append(Paragraph(text, csj)); s.append(SP(6))

    s.append(P("<b>Revenue segments</b>", h2s))
    s.append(P("Table 1 — Commentary", h3s))
    _validate_table_data(SEG_COMMENTARY_DATA, "Segment commentary")
    cw6 = [22*mm, 14*mm, 14*mm, 24*mm, 47*mm, 47*mm]
    s.append(make_table(SEG_COMMENTARY_DATA, cw6)); s.append(SP(6))
    s.append(P("Table 2 — TAM + Market Share", h3s))
    _validate_table_data(SEG_TAM_DATA, "Segment TAM")
    cw5b = [28*mm, 30*mm, 30*mm, 28*mm, 52*mm]
    s.append(make_table(SEG_TAM_DATA, cw5b)); s.append(SP(6))

    s.append(P("<b>Capital allocation</b>", h2s))
    s.append(Paragraph(BIZ_CAPEX, csj)); s.append(SP(6))
    s.append(P("<b>What matters</b>", h2s))
    for b in BIZ_WHAT_MATTERS: s.append(Pbullet(b))
    s.append(SP(6))
    s.append(P("<b>Cost structure + capital intensity</b>", h2s))
    for b in BIZ_COST_STRUCTURE: s.append(Pbullet(b))
    s.append(PBREAK())

    # ── SECTION 3: FINANCIAL ANALYSIS ────────────────────────────────────────
    s.append(P("3  Financial Analysis", h1s)); s.append(HR())
    s.append(P("<b>P&L summary</b>", h2s))
    s.append(_fin_table()); s.append(SP(8))
    s.append(P("<b>Guidance beat table (v4)</b>", h2s))
    s.append(Paragraph(
        "Three views: (1) vs company's own guidance, (2) vs street consensus, "
        "(3) <b>forward guidance surprise</b> — most important column for predicting "
        "near-term estimate revision direction. Red row = most recent unactualised guidance.", css))
    s.append(SP(4)); s.append(_guidance_table())
    s.append(PBREAK())

    # ── SECTION 4: INFLECTION ANALYSIS ───────────────────────────────────────
    s.append(P("4  Inflection Analysis", h1s)); s.append(HR())
    s.append(P("<b>End market + demand inflections</b>", h2s))
    for b in INFLECTION_END_MARKET: s.append(Pbullet(b))
    s.append(SP(6))
    s.append(P("<b>Management sentiment inflections</b>", h2s))
    _validate_table_data(MGMT_SENTIMENT_DATA, "Mgmt sentiment")
    cw3 = [20*mm, 90*mm, 58*mm]
    s.append(make_table(MGMT_SENTIMENT_DATA, cw3)); s.append(SP(6))
    s.append(P("<b>Supply chain / customer / supplier inflections</b>", h2s))
    for b in INFLECTION_SUPPLY_CHAIN: s.append(Pbullet(b))
    s.append(PBREAK())

    # ── SECTION 5: COMPETITIVE LANDSCAPE ─────────────────────────────────────
    s.append(P("5  Competitive Landscape", h1s)); s.append(HR()); _render_share(s)
    for prose in PEER_PROSE:
        s.append(Paragraph(prose, csj)); s.append(SP(5))
    s.append(P("<b>Competitor financial + valuation table</b>", h2s))
    s.append(_comp_table()); s.append(SP(6))
    s.append(P("<b>Competitive risk by segment</b>", h2s))
    _validate_table_data(COMP_RISK_DATA, "Comp risk")
    cw4 = [30*mm, 50*mm, 50*mm, 38*mm]
    s.append(make_table(COMP_RISK_DATA, cw4))
    s.append(PBREAK())

    # ── SECTION 6: END MARKET ANALYSIS ───────────────────────────────────────
    s.append(P("6  End Market Analysis", h1s)); s.append(HR())
    for em in END_MARKETS:
        s.append(P(f"<b>{em['name']}</b>", h2s))
        for label, key in [
            ("TAM + penetration", "tam"), ("Penetration", "penetration"),
            ("Pricing power", "pricing"), ("Barriers to entry", "barriers"),
            ("Industry risks", "risks"),
        ]:
            s.append(P(f"<b>{label}</b>", h3s))
            s.append(Paragraph(em.get(key, "—"), csj))
            s.append(SP(4))
        if em.get("trends"):
            s.append(P("<b>Secular trends</b>", h3s))
            for b in em["trends"]: s.append(Pbullet(b))
        s.append(SP(8))
    s.append(PBREAK())

    # ── SECTION 7: VALUATION ─────────────────────────────────────────────────
    s.append(P("7  Valuation", h1s)); s.append(HR())
    s.append(Paragraph(VALUATION_NARRATIVE, csj)); s.append(SP(6))
    s.append(P("<b>Historical multiples</b>", h2s))
    _validate_table_data(MULT_DATA, "Multiples")
    cw5c = [36*mm, 32*mm, 32*mm, 32*mm, 32*mm]
    s.append(make_table(MULT_DATA, cw5c)); s.append(SP(6))
    s.append(P("<b>Broker price target methodologies</b>", h2s))
    _validate_table_data(BROKER_PT_DATA, "Broker PTs")
    cw6b = [26*mm, 16*mm, 14*mm, 30*mm, 60*mm, 18*mm]
    s.append(make_table(BROKER_PT_DATA, cw6b)); s.append(SP(6))
    s.append(P("<b>Holder base + technical setup</b>", h2s))
    for b in HOLDER_BULLETS: s.append(Pbullet(b))
    s.append(SP(6))
    s.append(P("<b>Catalysts</b>", h2s))
    for b in CATALYST_BULLETS: s.append(Pbullet(b))
    s.append(PBREAK())

    # ── SECTION 8: BULL / BEAR ────────────────────────────────────────────────
    s.append(P("8  Bull Case vs. Bear Case", h1s)); s.append(HR())
    bull_bear_data = [
        [Pb("Bull case"), Pb("Bear case")],
        ["\n".join(f"• {b}" for b in BULL_POINTS),
         "\n".join(f"• {b}" for b in BEAR_POINTS)],
    ]
    bull_bear_data[1] = [P(bull_bear_data[1][0]), P(bull_bear_data[1][1])]
    t = Table(bull_bear_data, colWidths=[INNER/2, INNER/2])
    t.setStyle(TableStyle(_BASE_TS + [
        ("BACKGROUND", (0,0), (0,0), colors.HexColor("#E8F5E9")),
        ("BACKGROUND", (1,0), (1,0), colors.HexColor("#FFEBEE")),
        ("FONTNAME",   (0,0), (-1,0), BASE_FONT_BOLD),
        ("VALIGN",     (0,1), (-1,1), "TOP"),
    ]))
    s.append(t); s.append(SP(8))
    s.append(Paragraph(BULL_BEAR_SYNTHESIS, csj))
    s.append(PBREAK())

    # ── SECTION 9: THE DEBATE, LAST 9 MONTHS ─────────────────────────────────
    s.append(P("9  The Debate: Last 9 Months", h1s)); s.append(HR())
    s.append(P("<b>The debate today</b>", h2s)); s.append(Paragraph(DEBATE_NOW, csj)); s.append(SP(6))
    if DEBATE_TIMELINE:
        s.append(P("<b>How the debate moved</b>", h2s))
        s.append(make_table(_rows(DEBATE_TIMELINE, True), [18*mm, 22*mm, 46*mm, 56*mm, INNER - 142*mm])); s.append(SP(6))
    for label, items in (("What shifted", DEBATE_SHIFTS), ("Tech specialist and desk views", TECH_SPECIALIST_NOTES)):
        if items:
            s.append(P(f"<b>{label}</b>", h2s))
            for b in items: s.append(Pbullet(b))
            s.append(SP(6))
    s.append(PBREAK())

    # ── SECTION 10: DATAPOINTS, EXPERT CALLS, INDEPENDENT RESEARCH ────────────
    s.append(P("10  Datapoints, Expert Calls and Independent Research", h1s)); s.append(HR())
    for label, data, cw in (
        ("Datapoints (newest first)", DATAPOINTS,
         [16*mm, 54*mm, 26*mm, 26*mm, 14*mm, 18*mm, INNER - 154*mm] if DATAPOINTS and len(DATAPOINTS[0]) == 7
         else [18*mm, 62*mm, 30*mm, 30*mm, 16*mm, INNER - 156*mm]),
        ("Expert calls", EXPERT_CALLS, [18*mm, 36*mm, 74*mm, INNER - 128*mm]),
        ("Independent research", INDEPENDENT_RESEARCH, [18*mm, 24*mm, 32*mm, 50*mm, INNER - 124*mm]),
    ):
        if data and len(data) > 1:
            s.append(P(f"<b>{label}</b>", h2s)); s.append(make_table(_rows(data), cw)); s.append(SP(6))
    s.append(PBREAK())

    # ── SECTION 11: KEY QUESTIONS + MANAGEMENT ───────────────────────────────
    s.append(P("11  Key Questions to Monitor", h1s)); s.append(HR())
    kq_data = [[Pb("#"), Pb("What to Watch"), Pb("Why It Matters"), Pb("How to Check")]]
    for i, (q, w, h) in enumerate(KEY_QUESTIONS, 1):
        kq_data.append([Pc(str(i)), P(q), P(w), P(h)])
    _validate_table_data(kq_data, "Key Questions")
    cw4b = [8*mm, 56*mm, 56*mm, 48*mm]
    s.append(make_table(kq_data, cw4b)); s.append(SP(10))

    s.append(P("<b>Management</b>", h2s))
    if MGMT_CHANGES_BULLETS:
        for b in MGMT_CHANGES_BULLETS: s.append(Pbullet(b))
        s.append(SP(4))
    _validate_table_data(MGMT_DATA, "Management")
    cw6c = [30*mm, 30*mm, 16*mm, 18*mm, 38*mm, 36*mm]
    s.append(make_table(MGMT_DATA, cw6c))
    s.append(PBREAK())

    # ── SECTION 12: RISK FACTORS ──────────────────────────────────────────────
    s.append(P("12  Risk Factors", h1s)); s.append(HR())
    _validate_table_data(RISK_DATA, "Risks")
    cw5d = [30*mm, 62*mm, 16*mm, 18*mm, 42*mm]
    s.append(make_table(RISK_DATA, cw5d))
    s.append(PBREAK())

    # ── SECTIONS 1b / 2b / 3b / 7b / 14 and update delta (printed together, before the tracker) ──
    def _extra_table(rows):
        rows = [[P(str(c)) for c in r] for r in rows]
        n = max(len(r) for r in rows); w = 170*mm / n
        return make_table(rows, [w] * n)
    _tb = []
    for tn in THESIS_TENETS or []:
        _tb.append(("p", f"<b>{tn.get('title', '')}</b> (conviction {tn.get('conviction', '')}/10)"))
        _tb.append(("ul", list(tn.get("bullets", []) or [])))
        for st in tn.get("subtenets", []) or []:
            _tb.append(("p", f"<i>{st.get('title', '')}</i>")); _tb.append(("ul", list(st.get("bullets", []) or [])))
        if tn.get("read"): _tb.append(("p", f"<b>Investment read:</b> {tn['read']}"))
    extra = [
        ("Thesis and Conviction", [("ul", THESIS_PITCH), ("p", f"<b>Overall conviction:</b> {THESIS_OVERALL}" if THESIS_OVERALL else ""),
                                   ("t", THESIS_CONVICTION)] + _tb + [("ul", THESIS_CHANGE_MIND)]),
        ("Changes Since the Last Deep Dive", [("p", f"Previous deep dive: {DELTA_SINCE}" if DELTA_SINCE else ""), ("ul", DELTA_SUMMARY), ("t", DELTA_DATA)]),
        ("Industry Primer", [("ps", PRIMER_OVERVIEW), ("t", PRIMER_VALUE_CHAIN), ("ul", PRIMER_ECONOMICS), ("ul", PRIMER_CYCLE),
                             ("t", PRIMER_DRIVERS), ("t", PRIMER_GLOSSARY), ("t", PRIMER_READING)]),
        ("Our Numbers vs Consensus", [("p", VS_STREET_SOURCE), ("t", VS_STREET_DATA), ("ul", VS_STREET_NOTES)]),
        ("What Moves the Stock", [("ul", MOVES_SUMMARY), ("t", MOVES_SIGNALS), ("t", MOVES_LEADING), ("ul", MOVES_TRENDS)]),
        ("Our View History", [("p", OUR_VIEW_NOW), ("t", OUR_VIEW_HISTORY), ("t", OUR_WORK)]),
    ]
    for title, parts in extra:
        body = []
        for kind, v in parts:
            if not v: continue
            if kind == "p": body += [P(v), SP(4)]
            elif kind == "ps": body += [x for t in v for x in (P(t), SP(4))]
            elif kind == "ul": body += [Pbullet(b) for b in v] + [SP(4)]
            elif kind == "t" and len(v) > 1: body += [_extra_table(v), SP(8)]
        if body:
            s.append(P(title, h1s)); s.append(HR()); s += body; s.append(PBREAK())

    # ── SECTION 13: READING TRACKER ───────────────────────────────────────────
    s.append(P("13  Research Sources", h1s)); s.append(HR())
    s.append(_reading_tracker_table())

    doc.build(s, canvasmaker=_NumberedCanvas)
    print(f"✓ PDF written to {OUTPUT_PATH}")

if __name__ == "__main__":
    build()
