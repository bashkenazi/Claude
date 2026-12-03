"""
Initiation Report — PDF Script Template
========================================
Claude: DO NOT regenerate the boilerplate in this file. 
Only fill in the INJECT blocks with data from your research.

Workflow:
  1. Read this file fully
  2. Fill every # INJECT block (search for "INJECT")
  3. Run: python report_template.py
  4. If ReportLab raises an error, fix ONLY the data causing it — do not rewrite the helpers

Output: /home/claude/initiation_<TICKER>.pdf
"""

# ── INJECT: set these four variables ──────────────────────────────────────────
TICKER      = "IT"
COMPANY     = "Gartner, Inc."
REPORT_DATE = "December 2, 2026"
PRICE       = "$179.21"
MARKET_CAP  = "$11.3B"
RATING      = "HOLD (neg. bias) | Implied ~$185"
OUTPUT_PATH = "/home/user/Claude/output/initiation_IT.pdf"
# ──────────────────────────────────────────────────────────────────────────────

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
    if not data: return data
    hs = ParagraphStyle("hdrw", parent=csb, textColor=WHITE)
    data[0] = [Paragraph(c.text, hs) if isinstance(c, Paragraph) else c for c in data[0]]
    return data

def make_table(data, col_widths, extra_style=None, repeat_header=True):
    """Build a Table with base style + optional extras. data[0] = header row."""
    if not data:
        return Paragraph("No data available.", css)
    _whiten_header(data)
    n_cols = len(data[0])
    ts = TableStyle(_BASE_TS + header_row_style(n_cols) + alt_row_style(len(data)))
    if extra_style:
        ts.add(*extra_style) if isinstance(extra_style[0], str) else [ts.add(*cmd) for cmd in extra_style]
    t = Table(data, colWidths=col_widths, repeatRows=1 if repeat_header else 0)
    t.setStyle(ts)
    return t

def financial_table(data, col_widths, est_col_indices=None):
    """P&L / financial table with LYELLOW on estimated year columns."""
    _whiten_header(data)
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
        canv.drawRightString(PAGE_W - MARGIN_R, MARGIN_B - 8*mm,
                             f"Page {doc.page}  |  Research prepared by Claude")
        canv.restoreState()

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
        ax.axhline(consensus_pt, color="#"+ACCENT_BLUE.hexval()[2:] if hasattr(ACCENT_BLUE,'hexval') else "#1E6EBF",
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
THESIS_PARAGRAPHS = [
    "<b>HOLD with a negative structural bias; implied value ~$185 (11x FY27E EPS of $16.73), ~3% upside vs $179.21.</b> "
    "Gartner's core seat-based research franchise (Insights, 78% of FY25 revenue, 77% contribution margin) has gone from "
    "high-single-digit contract value (CV) growth to ~2.5% (2.8% ex-federal at Q3'26, decelerating from 3.3%). GTS wallet retention "
    "fell from ~101% (Q1'25) to 96-98%, new-business bookings are running -3% to -8% y/y, and expert calls describe seat cuts of "
    "10-50% at renewal as clients substitute LLM/Deep-Research tools. Our structural view is unchanged: much of the "
    "commoditised research workflow is exposed to AI substitution.",

    "The stock has de-rated from ~40x NTM P/E (Nov-24) to ~10.8x today, roughly in line with the sell-side mean "
    "(PT $202; 3 Buy/OW, 11 Hold, 4 UW/Sell). Earnings are holding up better than revenue. Adj. EPS beat consensus by 7-26% in each of the "
    "last nine quarters, FY26 EPS guidance was raised to >=$14.65, and buybacks of $1.7B over the last twelve months cut shares 15% y/y. That makes a short at "
    "~11x a low-conviction trade, unlike at the 30-35x where we would have been sellers.",

    "The debate resolves on (1) whether ex-federal CV re-accelerates to the 4%+ management walked back at Q3'26, (2) GTS wallet "
    "retention and quota-bearing headcount trends, and (3) the FY27 guide (~Feb-27), where analyst re-hiring pressures margins "
    "while revenue is guided roughly flat. A FY27 revenue guide below ~$6.66B consensus with CV growth under 3% would put the "
    "stock in value-trap territory; stable CV with continued buybacks supports ~$200."
]

# ── INJECT 2: Key financial summary (cover page table) ───────────────────────
FIN_YEARS    = ["FY20A","FY21A","FY22A","FY23A","FY24A","FY25A","FY26E","FY27E"]
FIN_EST_COLS = [8, 9]   # template helper offsets by one -> highlights FY26E / FY27E

FIN_DATA = [
    ["Revenue ($M)",       "4,099","4,734","5,476","5,907","6,267","6,497","6,433","6,661"],
    ["  YoY Growth",       "n/a","15.5%","15.7%","7.9%","6.1%","3.7%","-1.0%","3.5%"],
    ["Gross Margin %",     "61.9%","65.0%","65.6%","64.5%","64.5%","65.3%","n/a","n/a"],
    ["EBITDA ($M)*",       "758","1,216","1,379","1,339","1,388","1,395","1,643","1,699"],
    ["EBITDA Margin %*",   "18.5%","25.7%","25.2%","22.7%","22.1%","21.5%","25.5%","25.5%"],
    ["EPS (Non-GAAP)",     "n/a","n/a","n/a","n/a","n/a","13.21","15.09","16.73"],
    ["EPS (GAAP dil.)",    "2.96","9.21","9.96","11.08","16.00","9.65","n/a","n/a"],
    ["FCF ($M)",           "819","1,253","993","1,053","1,383","1,175","1,235g","n/a"],
    ["── Valuation ──",    "","","","","","","",""],
    ["NTM P/E (Nov)",      "n/a","43.0x","36.2x","36.6x","39.5x","17.3x","10.8x","n/a"],
    ["EV/NTM EBITDA",      "n/a","n/a","n/a","n/a","n/a","n/a","7.5x","n/a"],
    ["EV/Sales (FY26E)",   "n/a","n/a","n/a","n/a","n/a","n/a","2.0x","n/a"],
]
# *EBITDA actuals = FactSet reported operating EBITDA; estimates = FactSet consensus adjusted EBITDA (not like-for-like).
# FY25 adj EPS = sum of reported quarterly adj EPS. 'g' = company guidance minimum.

# ── INJECT 3: Price chart data ────────────────────────────────────────────────
import datetime as dt
_W = [
("2024-11-29",517.93),("2024-12-06",517.37),("2024-12-13",508.46),("2024-12-20",491.25),("2024-12-27",486.96),
("2025-01-03",485.97),("2025-01-10",489.0),("2025-01-17",515.7),("2025-01-24",528.53),("2025-01-31",542.83),
("2025-02-07",529.29),("2025-02-14",514.67),("2025-02-21",487.9),("2025-02-28",498.32),("2025-03-07",482.1),
("2025-03-14",457.41),("2025-03-21",430.38),("2025-03-28",418.25),("2025-04-04",383.24),("2025-04-11",399.88),
("2025-04-25",416.09),("2025-05-02",427.49),("2025-05-09",432.5),("2025-05-16",448.29),("2025-05-23",438.36),
("2025-05-30",436.42),("2025-06-06",422.55),("2025-06-13",404.97),("2025-06-20",392.94),("2025-06-27",402.76),
("2025-07-11",374.4),("2025-07-18",355.4),("2025-07-25",356.64),("2025-08-01",328.54),("2025-08-08",229.0),
("2025-08-15",238.69),("2025-08-22",249.9),("2025-08-29",251.19),("2025-09-05",245.91),("2025-09-12",247.33),
("2025-09-19",256.39),("2025-09-26",264.09),("2025-10-03",257.2),("2025-10-10",239.45),("2025-10-17",235.73),
("2025-10-24",250.21),("2025-10-31",248.34),("2025-11-07",230.57),("2025-11-14",231.03),("2025-11-21",234.18),
("2025-11-28",232.74),("2025-12-05",229.77),("2025-12-12",233.89),("2025-12-19",250.76),("2025-12-26",252.61),
("2026-01-02",237.03),("2026-01-09",248.02),("2026-01-16",230.67),("2026-01-23",231.76),("2026-01-30",209.61),
("2026-02-06",156.33),("2026-02-13",158.58),("2026-02-20",153.73),("2026-02-27",157.2),("2026-03-06",169.0),
("2026-03-13",166.74),("2026-03-20",161.41),("2026-03-27",155.42),("2026-04-10",143.72),("2026-04-17",154.62),
("2026-04-24",150.55),("2026-05-01",146.4),("2026-05-08",158.65),("2026-05-15",146.23),("2026-05-22",160.01),
("2026-05-29",162.2),("2026-06-05",164.02),("2026-06-12",148.17),("2026-06-26",134.96),("2026-07-10",133.24),
("2026-07-17",140.19),("2026-07-24",140.5),("2026-07-31",151.02),("2026-08-07",185.6),("2026-08-14",181.09),
("2026-08-21",195.9),("2026-08-28",198.39),("2026-09-04",186.42),("2026-09-11",179.59),("2026-09-18",185.78),
("2026-09-25",187.9),("2026-10-02",184.8),("2026-10-09",191.15),("2026-10-16",205.35),("2026-10-23",230.28),
("2026-10-30",228.79),("2026-11-06",190.1),("2026-11-13",192.15),("2026-11-20",174.49),("2026-11-27",186.56),
("2026-12-01",179.21),
]
CHART_DATES  = [dt.datetime.strptime(d, "%Y-%m-%d") for d, _ in _W]
CHART_PRICES = [p for _, p in _W]
CHART_EVENTS = [
    {"date": dt.datetime(2025,8,5),  "label": "Q2'25 guide cut -30%",  "type": "warning"},
    {"date": dt.datetime(2025,11,4), "label": "Q3'25",                 "type": "guidance"},
    {"date": dt.datetime(2026,2,3),  "label": "FY26 guide -3.8% vs St", "type": "miss"},
    {"date": dt.datetime(2026,5,5),  "label": "Q1'26 guide trim",      "type": "guidance"},
    {"date": dt.datetime(2026,8,4),  "label": "Q2'26 beat +23%",       "type": "beat"},
    {"date": dt.datetime(2026,11,3), "label": "Q3'26 CV decel -17%",   "type": "miss"},
]
CHART_PT     = 202.0   # FactSet mean PT, 12 brokers (12/2/26)

# ── INJECT 4: Executive Summary ──────────────────────────────────────────────
EXEC_OVERVIEW = (
    "Gartner sells subscription research and advisory seats (Business & Technology Insights; FY25 revenue $5.07B, 77% contribution margin) "
    "to >13,000 enterprises in ~90 countries through two sales forces: GTS (IT leaders, ~$4.03B CV) and GBS (functional leaders, ~$1.31B CV). "
    "It also runs Conferences ($645M, 50% contribution margin) and Consulting ($553M, 34%). Total CV is $5.34B, 77% of contracts are multi-year, and the model converts ~18-20% of revenue to FCF. "
    "We cover it now because a ~67% drawdown from the Jan-25 peak has reset the multiple to ~11x NTM EPS, while the main question, AI substitution of seat-based research, is still open."
)
EXEC_CHANGES = [
    "<b>Company-level demand deceleration:</b> CV growth went from +7% (Q1'25) to +2.5% (Q3'26). Ex-federal growth fell from ~8% to 2.8%, and management no longer expects a ~4% exit rate in 2026 (Q3'26 call, 11/3/26).",
    "<b>Industry-level AI substitution:</b> experts report seats cut 10-50% at renewal, renewal price increases compressed to 3-5% from 10-15%, and IDC/Forrester offering MCP data access ahead of Gartner (AlphaSense/BWG, Apr-Nov 2026). Management says ~40% of 2025 interactions were AI-related and that there is no AI pricing (BofA conf., 3/12/26).",
    "<b>Macro/federal:</b> DOGE-driven federal cancellations (<50% of federal CV retained; ~300bp CV headwind) are now largely in the base. Federal is 2-3% of CV.",
    "<b>Capital return as the offset:</b> $2B of buybacks in FY25 and $1.7B LTM, with shares down 15% y/y and gross leverage 1.8x vs a 2.0-2.5x target. EPS can compound around 10%+ on ~2% revenue growth.",
]
EXEC_BULL = ("CV troughs at ~2.5% as federal laps, AskGartner (higher renewal rates) and the ~85% client retention prove the moat, and a ~9% FCF yield "
             "with continued buybacks drives >12% EPS CAGR. Re-rating to 13-14x gives $220-235.")
EXEC_BEAR = ("AI tools commoditise core research. Seat counts fall at renewal, wallet retention stays below 100%, CV goes flat to negative in 2027, "
             "and the analyst re-hiring cycle compresses margins. 9-10x on stalled EPS gives ~$150-165.")
EXEC_DEBATE = ("The FY27 guide (~early Feb-27) and Q4'26 CV/NCVI. Watch whether ex-federal CV growth holds at or above 3%, GTS wallet retention recovers toward 100%, "
               "and the FY27 EBITDA margin guide absorbs the cost rebuild.")

KEY_VARS_DATA = [
    [Pb("#"), Pb("Variable"), Pb("Why It Matters"), Pb("Current Read"), Pb("Track Via")],
    [Pc("1"), P("Ex-federal CV growth / NCVI"), P("CV leads Insights revenue by 2-4 qtrs; Insights is ~88% of contribution profit"),
     P("2.8% ex-fed (Q3'26) vs 3.3% (Q2); NCVI $57M vs $14M y/y; ~4% exit target withdrawn"), P("Quarterly CV disclosure; Q4'26 print + FY27 guide")],
    [Pc("2"), P("GTS wallet retention & seat counts (AI substitution)"), P("Tests whether LLM tools are cutting seats; GTS is ~75% of CV"),
     P("GTS WR 98% / GBS 99% (Q3'26) vs 101/105 (Q1'25); experts cite 10-50% seat cuts at renewal"), P("Earnings WR/client retention; Third Bridge/BWG channel checks")],
    [Pc("3"), P("Sales capacity & productivity vs cost rebuild"), P("Quota-bearing headcount (QBH) drives future CV; 2027 analyst hiring pressures margin"),
     P("QBH 4,929 (-1.8% y/y); new business GTS -4% / GBS -3%; headcount -7% since FY25"), P("QBH and NCVI per QBH; FY27 EBITDA margin guide vs 25.5% consensus")],
]

# ── INJECT 5: Business Overview ───────────────────────────────────────────────
BIZ_VALUE_PROP = (
    "Gartner sells peer-validated, vendor-neutral research and analyst access (inquiry calls, Magic Quadrants, benchmarks, peer communities) "
    "that helps enterprise executives make technology and functional decisions and de-risk them internally. Experts describe ~90% of the "
    "content as proprietary data (Third Bridge, ex-MVP Sales, 11/17/26), with CIO seats priced at ~$140K. The value is increasingly the analyst "
    "interaction and benchmark data rather than the documents, which are the part most exposed to LLM synthesis (AskGartner was rolled out free in 2025)."
)
BIZ_CUSTOMER = (
    "Clients are >13,000 enterprises (12,680 at Q3'26: 11,229 GTS, 4,458 GBS) with CV per enterprise of ~$421K. GTS sells to CIOs and IT leaders. GBS sells to "
    "functional leaders (HR, finance, supply chain, marketing, sales, legal). There is no meaningful supplier dependency. The cost base is analysts and "
    "salespeople (19,460 employees at Q3'26, -7% vs FY25). Federal was ~$280M of CV entering 2025 and is now 2-3% of CV after DOGE cuts."
)
BIZ_SUPPLY_CHAIN = (
    "Gartner sits between enterprise buyers and technology vendors. Vendors pay for reach (Conferences, the former Digital Markets unit sold 2/5/26 for ~$110M after a "
    "$150M goodwill impairment) while buyers pay for advice. The sales-driven model depends on quota-bearing headcount (GTS 3,704 / GBS 1,280 at FY25; total 4,929 at "
    "Q3'26). Pricing is set through annual list increases (~3% in 2026, the low end of 3-4%), and the 'Team Leader' seat moved from ~$80K to $120K (internal notes)."
)
BIZ_CAPEX = (
    "Capex is light (~$100-115M/yr, <2% of revenue). FCF of $1.18B in FY25 and ~$1.3B LTM goes almost entirely to buybacks: $2B in FY25, $1.7B LTM, "
    "$1.1B authorisation remaining, and 63.1M shares vs 82.4M at end-2021. Debt is $3.0B fixed (maturities 2028-2035), cash $1.6B, gross leverage 1.8x vs a 2.0-2.5x target, so there is "
    "~$0.5-1.5B of incremental capacity. There is no dividend. FY26 FCF guide is >=$1.235B."
)
BIZ_WHAT_MATTERS = [
    "Value to the customer is decision support plus peer benchmark data. The risk is that 'good-enough' AI synthesis replaces the document library for junior seats while senior/CIO seats persist (BWG: 'seats 4-7 at risk').",
    "Competitive advantage: brand, Magic Quadrant influence over vendors, proprietary inquiry data and the largest analyst bench. IDC, Forrester and Info-Tech are sub-scale (FORR $172M market cap).",
    "KPI history: CV growth +7% (Q1'25), +5%, +3%, +1% (Q4'25), +1%, +2%, +2.5% (Q3'26). Each 1pt of CV growth is ~$53M of annualised revenue at ~77% contribution margin.",
    "What is changing: AI substitution, federal reset, slower price increases (3% vs historical 4-5%+), sales force contraction, and a 2027 analyst hiring cycle.",
]
BIZ_COST_STRUCTURE = [
    "Gross margin is ~65% (FY25 65.3%), stable since FY21. Insights contribution margin is 77-78%, Conferences 50%, Consulting 34%.",
    "Operating leverage: Q3'26 EBITDA +7.5% on revenue +2%, driven by headcount cuts (-7%) and the DM sale. Sustaining this requires CV re-acceleration.",
    "Capital intensity is very low (capex ~1.8% of revenue) and working capital is favourable (upfront billing). FCF conversion is ~18-21% of revenue.",
    "No formal long-term margin target. The 12-16% Insights growth target is 'on hold' (Baird conf., 6/4/26), replaced by a >12% 3-year EPS CAGR target. FY26 EBITDA guide is >=$1.615B (~25%).",
]

SEG_COMMENTARY_DATA = [
    [Pb("Segment"), Pb("% Rev"), Pb("% EBIT"), Pb("Key Product"), Pb("Near-Term (FY+1)"), Pb("Longer-Term")],
    [P("Business & Tech Insights"), Pc("78%"), Pc("~88%*"), P("GTS/GBS research seats, AskGartner"),
     P("Q3'26 revenue +1.7%, CV +2.5%, WR 98/99%. FY26 guide implies ~flat-to-low-single-digit growth; 2027 consensus implies ~4% CV (GS 4.5%)."),
     P("Core AI substitution risk; seat model 'broken' per buyers. Upside if AskGartner lifts retention.")],
    [P("Conferences"), Pc("10%"), Pc("~7%*"), P("Symposium/Xpo, functional conferences"),
     P("Strong: Q2'26 +12%, Q3'26 +15% ($86M). FY26 guide >=$695M."),
     P("Least AI-exposed; in-person peer networking. Margin ~50%.")],
    [P("Consulting"), Pc("9%"), Pc("~4%*"), P("Contract optimisation, IT consulting"),
     P("Q3'26 $126M (+2%); backlog $217M (+9%). Utilisation <=50% vs 66% target (expert)."),
     P("Low-margin, lumpy; experts see structural pressure.")],
    [P("Other (Digital Markets)"), Pc("4%"), Pc("n/a"), P("Capterra/GetApp/Software Advice"),
     P("Sold 2/5/26 for ~$110M; excluded from FY26 guide."),
     P("Exited after ~-20% decline and $150M impairment.")],
]
SEG_TAM_DATA = [
    [Pb("Segment"), Pb("TAM (RC Est.)"), Pb("TAM Growth"), Pb("Est. Mkt Share"), Pb("Share Trend")],
    [P("Insights (GTS+GBS)"), P("Not sourced"), P("Not sourced"), Pc("Leader"), P("Declining: lost share in IT/marketing per ex-sales (TB, 10/16/26); IDC 'new mojo' (BWG)")],
    [P("Conferences"), P("Not sourced"), P("Not sourced"), Pc("n/a"), P("Growing (+12-15% y/y 2026)")],
    [P("Consulting"), P("Not sourced"), P("Not sourced"), Pc("Small"), P("Stable")],
]

# ── INJECT 6: Financial Analysis ──────────────────────────────────────────────
GUIDANCE_DATA = [
    [Pb("Quarter"), Pb("Rep. Rev"), Pb("vs Own Guide"), Pb("vs Street"),
     Pb("EPS vs Street"), Pb("Fwd Guide Given"), Pb("Street Fwd Est."), Pb("Fwd vs Street")],
    [Pc("Q3'26"), Pr("$1,505M"), Pc("Annual only"), Pc("+1.2%"), Pc("$3.59 vs $2.84 (+26%)"), P("FY26 >=$6,405M"), Pr("$6,415M"), Pc("-0.2%")],
    [Pc("Q2'26"), Pr("$1,676M"), Pc("Annual only"), Pc("+1.7%"), Pc("$4.37 vs $3.76 (+16%)"), P("FY26 >=$6,394M**"), Pr("$6,428M"), Pc("-0.5%")],
    [Pc("Q1'26"), Pr("$1,511M"), Pc("Annual only"), Pc("-0.2%"), Pc("$3.32 vs $2.95 (+13%)"), P("FY26 >=$6,405M"), Pr("$6,512M"), Pc("-1.6%")],
    [Pc("Q4'25"), Pr("$1,753M"), Pc("FY25 +0.3% vs $6,475M"), Pc("+0.2%"), Pc("$3.94 vs $3.51 (+12%)"), P("FY26 >=$6,455M"), Pr("$6,710M"), Pc("-3.8%")],
    [Pc("Q3'25"), Pr("$1,524M"), Pc("Annual only"), Pc("+0.2%"), Pc("$2.76 vs $2.43 (+14%)"), P("FY25 >=$6,475M"), Pr("$6,490M"), Pc("-0.2%")],
    [Pc("Q2'25"), Pr("$1,687M"), Pc("Annual only"), Pc("+0.7%"), Pc("$3.53 vs $3.30 (+7%)"), P("FY25 >=$6,455M"), Pr("$6,575M"), Pc("-1.8%")],
    [Pc("Q1'25"), Pr("$1,534M"), Pc("Annual only"), Pc("-0.0%"), Pc("$2.98 vs $2.72 (+10%)"), P("FY25 >=$6,535M"), Pr("$6,553M"), Pc("-0.3%")],
    [Pc("Q4'24"), Pr("$1,715M"), Pc("FY24 +0.7% vs $6,225M"), Pc("+1.5%"), Pc("$5.45 vs $3.25 (+68%)"), P("FY25 ~$6,555M (Notion)"), Pr("n/a"), Pc("n/a")],
    [Pc("Q3'24"), Pr("$1,484M"), Pc("Annual only"), Pc("+0.6%"), Pc("$2.50 vs $2.37 (+5%)"), P("FY24 >=$6,225M"), Pr("$6,232M"), Pc("-0.1%")],
]
GUIDANCE_LRED_ROW = 1
# ** FactSet guidance record; call stated ~$6,375M plus ~1% FX-neutral. Gartner guides only annually (minimums).

# ── INJECT 7: Inflection Analysis ────────────────────────────────────────────
INFLECTION_END_MARKET = [
    "Negative demand inflection in 2025: GTS new business fell 8% in Q2'25 and the FY25 revenue guide was cut to >=$6.455B (Q2'25 call, 8/5/25). The stock fell ~30% in a week.",
    "FY26 initial guide of >=$6.455B came in 3.8% below consensus, and management described federal as 'terrible renewal rates' (Q4'25 call, 2/3/26). The stock fell ~25%.",
    "A brief stabilisation in Q2'26 (revenue +1.7% vs consensus, EPS $4.37) drove a +23% rally (8/4/26). It reversed at Q3'26 when ex-federal CV slowed to 2.8% and the ~4% exit rate was withdrawn (11/3/26).",
    "Buyer surveys: a Third Bridge panel cited 47% of clients expecting to reduce Gartner spend (vs 33% prior) (TB, 5/1/26). A BWG spend poll scored 4.7/10, with 30% price increases driving churn (BWG, 4/22/26).",
    "Some stabilisation: renewals at +5-10% with normal analyst-relations budgets (BWG, 10/16/26). An ex-buyer called Gartner the 'least to be challenged' of the research firms (TB, 4/22/26).",
]
MGMT_SENTIMENT_DATA = [
    [Pb("Period"), Pb("Key Statement / Tone"), Pb("Significance")],
    [Pc("Q1'25"), P("CV +7% (ex-fed +8%), WR 101/105. Guide: revenue >=$6.535B, EPS >=$11.70."), P("Last 'normal' quarter before the deceleration.")],
    [Pc("Q2'25"), P("'Not reduced demand, closing deals takes longer.' Federal dollar retention ~47%."), P("Framed as timing; it turned out to be structural.")],
    [Pc("Q3'25"), P("Promised high-single-digit CV growth in 2026; AskGartner rolled out free."), P("Over-promise; later withdrawn.")],
    [Pc("Q4'25"), P("FY26 guide below consensus; 'terrible renewal rates' in federal; AskGartner users renew at higher rates."), P("Reset year. Credibility damaged.")],
    [Pc("Q1'26"), P("'We do not offer discounts.' March slowdown attributed to the Iran war; 250bp federal headwind."), P("Defensive; external factors blamed.")],
    [Pc("Mar-Jun 26"), P("~40% of interactions AI-related; no AI pricing (BofA, 3/12). 12-16% Insights target 'on hold'; new >12% EPS CAGR target (Baird, 6/4)."), P("Shift from growth targets to EPS/buyback framing.")],
    [Pc("Q3'26"), P("'Remain incredibly optimistic' but ~4% CV exit no longer expected; Middle East war and tech layoffs cited. Price increase ~3%."), P("Tone-reality gap; pricing power weakening.")],
]
INFLECTION_SUPPLY_CHAIN = [
    "Client consolidation: client retention is 85.4% and enterprises are -1.8% y/y. Experts describe 'paralysis' rather than dissatisfaction, with clients holding off on decisions about AI (TB ex-MVP Sales, 11/17/26).",
    "Competitor channel: IDC and Forrester are offering MCP/LLM data access ahead of Gartner (BWG, 10/16/26), which accelerates the move toward data-licensing models.",
    "Federal: <50% of federal CV retained in 2025; federal revenue down ~$58M (10-K FY25). Federal is now 2-3% of CV, so the headwind laps in 2026.",
    "Vendor side: Digital Markets (vendor lead-gen) declined ~20% and was divested 2/5/26, a read-across from AI-driven change in software discovery.",
]

# ── INJECT 8: Competitive Landscape ──────────────────────────────────────────
PEER_PROSE = [
    "<b>Forrester (FORR):</b> the closest listed pure-play, but sub-scale ($172M market cap; FY25 revenue $397M, FY26E $356M, -10%). Its contract value has been declining for several years and it is a lead indicator of seat-model stress. Trades at ~12x FY26E EPS.",
    "<b>IDC (private) and Info-Tech (private):</b> IDC is cited by buyers as having a 'new mojo', with earlier MCP data access (BWG, Apr/Oct-26). Info-Tech competes on price for mid-market IT. Neither has public financials.",
    "<b>Accenture (ACN), McKinsey and ISG:</b> they compete with Gartner Consulting and partly for advisory wallet. ACN trades at 15.5x FY27E with a $135B market cap.",
    "<b>Data/benchmark comparables (VRSK, SPGI, FDS):</b> subscription data franchises valued at 16-26x. Gartner's discount reflects negative growth momentum and AI risk to content rather than to data. Re-rating requires showing data-like retention.",
]
COMP_TABLE_DATA = [
    [Pb("Company"), Pb("Focus"), Pb("Mkt Cap"), Pb("FY[A] Rev"),
     Pb("FY[E+1] Rev"), Pb("FY[E+2] Rev"), Pb("FY[E+1] EPS"),
     Pb("FY[E+2] EPS"), Pb("FY[E+1] P/E"), Pb("FY[E+2] P/E"), Pb("Notes")],
    [Pb("IT"), P("Research seats"), P("$11.3B"), P("$6,497M"), P("$6,433M"), P("$6,661M"), Pr("$15.09"), Pr("$16.73"), Pr("11.9x"), Pr("10.7x"), Ps("FY25A/26E/27E")],
    [P("FORR"), P("Research"), P("$0.17B"), P("$397M"), P("$356M"), P("$355M"), Pr("$0.80"), Pr("$0.82"), Pr("11.9x"), Pr("11.5x"), Ps("FY25A/26E/27E")],
    [P("ACN"), P("Consulting"), P("$134.7B"), P("$74,183M"), P("$77,356M"), P("$81,235M"), Pr("$14.65"), Pr("$15.91"), Pr("15.5x"), Pr("14.3x"), Ps("FY Aug; 26A/27E/28E")],
    [P("VRSK"), P("Data/analytics"), P("$25.9B"), P("$3,073M"), P("$3,217M"), P("$3,435M"), Pr("$7.70"), Pr("$8.70"), Pr("26.2x"), Pr("23.2x"), Ps("FY25A/26E/27E")],
    [P("SPGI"), P("Data/ratings"), P("$133.5B"), P("$15,336M"), P("$14,845M"), P("$15,685M"), Pr("$17.90"), Pr("$20.14"), Pr("25.7x"), Pr("22.9x"), Ps("FY25A/26E/27E")],
    [P("FDS"), P("Fin. data"), P("$11.4B"), P("$2,476M"), P("$2,620M"), P("$2,778M"), Pr("$19.67"), Pr("$21.74"), Pr("16.4x"), Pr("14.9x"), Ps("FY Aug; 26A/27E/28E")],
]
COMP_RISK_DATA = [
    [Pb("Segment"), Pb("Company Position"), Pb("Competitor(s)"), Pb("Risk Level")],
    [P("GTS (IT research)"), P("Dominant; Magic Quadrant franchise; WR 98%"), P("IDC, Forrester, Info-Tech, LLMs/Deep Research"), Pc("High")],
    [P("GBS (functional)"), P("Growing niche leader; WR 99%"), P("Consultancies, peer networks, LLMs"), Pc("Med-High")],
    [P("Conferences"), P("Leading IT Symposium franchise"), P("Industry/vendor events"), Pc("Low")],
    [P("Consulting"), P("Small, contract-optimisation niche"), P("ACN, McKinsey, ISG, Vertice"), Pc("Med")],
]

# ── INJECT 9: End Market Analysis ────────────────────────────────────────────
END_MARKETS = [
    {
        "name": "Enterprise IT research & advisory (GTS)",
        "tam": "No credible third-party TAM sourced in this session. Gartner GTS CV is ~$4.03B (Q3'26), by far the largest in the category; FORR revenue is <$0.4B.",
        "penetration": "Mature: 11,229 GTS enterprises, CV +2.1% y/y, new business -4%. Seats per client are declining (experts cite cuts of 10-50% at renewal).",
        "trends": ["AI/LLM tools substituting document research; ~40% of client interactions now AI-related (BofA conf., 3/12/26).",
                   "Shift from seat licensing to data/API access (MCP); peers are moving first (BWG, 10/16/26).",
                   "Tech-sector layoffs reducing the IT-leader seat base (Q3'26 call)."],
        "pricing": "Weakening: list price increases of ~3% in 2026 vs 3-4% target; renewal increases 3-5% vs 10-15% historically (BWG, 7/16/26). Management says no discounting.",
        "barriers": "High for brand/Magic Quadrant and analyst bench; low for synthesised content, where LLMs lower the bar.",
        "risks": "AI substitution, IT budget reallocation to AI spend, procurement scrutiny of seats ('we are going too fast for Gartner').",
    },
    {
        "name": "Functional leader research (GBS)",
        "tam": "Not sourced. GBS CV is ~$1.31B (+3.7% y/y at Q3'26), across HR, finance, supply chain, legal, marketing and sales.",
        "penetration": "Lower penetration than GTS (4,458 enterprises); historically double-digit growth (+11% in Q1'25), now +3-4%.",
        "trends": ["Marketing seats under pressure (TB ex-sales, 10/16/26).", "Functional AI copilots competing for budget."],
        "pricing": "Similar to GTS; ~3% list increase.",
        "barriers": "Peer communities and benchmark data; less entrenched than GTS.",
        "risks": "Discretionary-budget sensitivity; AI substitution in lower-tier seats.",
    },
    {
        "name": "Conferences & Consulting",
        "tam": "Not sourced.",
        "penetration": "Conferences growing +12-15% in 2026. Consulting backlog $217M (+9%).",
        "trends": ["In-person peer networking proving AI-resilient.", "Consulting utilisation <=50% vs 66% target (expert, 11/20/26)."],
        "pricing": "Conferences: solid. Consulting: competitive.",
        "barriers": "Conferences: brand and network. Consulting: low.",
        "risks": "Macro/travel budgets, geopolitical disruption (Middle East cited at Q3'26).",
    },
]

# ── INJECT 10: Valuation ──────────────────────────────────────────────────────
VALUATION_NARRATIVE = (
    "IT trades at 10.8x NTM EPS ($16.59) and ~7.5x EV/NTM EBITDA (EV ~$12.7B = $11.3B market cap + $3.0B debt - $1.6B cash). That is a ~60-70% discount to its "
    "2021-2024 range of 36-43x and below data peers (VRSK/SPGI ~23-26x, FDS ~15x). It is in line with sub-scale FORR (~12x). The de-rating is fully explained by CV "
    "deceleration and AI-substitution risk: NTM EPS has actually risen from $13.10 (Nov-24) to $16.59, helped by buybacks. "
    "<b>Implied value ~$185 (11x FY27E EPS $16.73), range $167-$201 at 10-12x, so HOLD.</b> The sell-side clusters at 10-12.5x 2027E EPS (mean PT $202; range $170-$231). "
    "At ~11x with a ~9% FCF yield the stock is no longer the short it was at 30-35x, but there is no catalyst for a re-rating until CV re-accelerates. "
    "Note: historical multiples below are point-in-time November readings (price / FactSet NTM consensus), not monthly averages."
)
MULT_DATA = [
    [Pb("Metric"), Pb("Current"), Pb("1yr Avg"), Pb("3yr Avg"), Pb("5yr Avg")],
    [P("NTM P/E"),       Pr("10.8x"), Pr("14.1x"), Pr("22.5x"), Pr("28.1x")],
    [P("EV/EBITDA (NTM)"), Pr("7.5x"), Pr("n/a"), Pr("n/a"), Pr("n/a")],
    [P("EV/Sales (FY26E)"), Pr("2.0x"), Pr("n/a"), Pr("n/a"), Pr("n/a")],
    [P("P/FCF (LTM)"),   Pr("8.7x"), Pr("n/a"), Pr("n/a"), Pr("n/a")],
]
BROKER_PT_DATA = [
    [Pb("Broker"), Pb("Rating"), Pb("PT"), Pb("Methodology"), Pb("Key Assumptions"), Pb("Updated")],
    [P("UBS"), Pc("Neutral"), Pr("$220"), P("8x NTM+1 EV/EBITDA"), P("~10% FCF yield"), Ps("Nov-26")],
    [P("Deutsche"), Pc("Hold"), Pr("$210"), P("DCF"), P("13.25% WACC"), Ps("Nov-26")],
    [P("Goldman"), Pc("Neutral"), Pr("$207"), P("10.75x NTM+1 EPS"), P("2027 CV forecast cut to 4.5%"), Ps("Nov-26")],
    [P("RBC"), Pc("Sector Perf."), Pr("$198"), P("~12x 2027E EPS"), P("—"), Ps("Nov-26")],
    [P("Jefferies"), Pc("Hold"), Pr("$197"), P("12.5x 2027E EPS"), P("CV <=5% by end-2027"), Ps("Nov-26")],
    [P("Wells Fargo"), Pc("UW"), Pr("$175"), P("11x 2027E EPS"), P("Continued CV pressure"), Ps("Nov-26")],
    [P("BofA"), Pc("Underperf."), Pr("$170"), P("10x 2027E P/E"), P("AI substitution risk"), Ps("Nov-26")],
    [P("William Blair"), Pc("Outperf."), Pr("n/a"), P("n/a"), P("Mid-to-high-single-digit CV in 2027; AI fears overblown"), Ps("Nov-26")],
    [P("Consensus (FactSet)"), Pc("Hold"), Pr("$202"), P("Mean of 12"), P("1 Buy, 2 OW, 11 Hold, 2 UW, 2 Sell"), Ps("12/2/26")],
]
HOLDER_BULLETS = [
    "Top holders (13F, 9/30/26): BAMCO/Baron 10.1% (-1.2M shares over 6M), Independent Franchise Partners 7.8% (+0.3M), AQR 6.5% (+0.5M), Vanguard ~11.6% combined, BlackRock 6.2% (-0.9M). Harris/Oakmark cut 1.1M shares to 3.2%. Long-only quality holders are trimming while quant/value funds are adding.",
    "Insiders: director Stephen Pagliuca bought ~43.3K shares on 12/10/25 (~$10M at ~$230; holding 111.6K). Since then only small executive sales (Rinello, Herkes, Genovese, Kranich, Jain; each <3.5K shares). No cluster buying at the $133-160 lows.",
    "Short interest / days to cover: not pulled this session (gap). Technicals: the stock is ~67% below its Jan-25 peak ($543), rebounded from the $133 low (7/10/26), and is below the post-Q2 high of $230.",
]
CATALYST_BULLETS = [
    "Q4'26 earnings and FY27 guidance (~early Feb-27; date not confirmed). Key items: CV exit rate, NCVI, FY27 revenue guide vs $6.66B consensus, EBITDA margin vs 25.5% consensus, and the buyback pace.",
    "Q1'27 renewal season (CV and wallet retention): first clean read with federal lapped.",
    "No investor day held in the last 24 months; an investor event at the Oct-26 IT Symposium (via UBS) is the closest. A 2027 investor day with new targets would be a catalyst.",
    "AI product monetisation (AskGartner pricing or an AI module). None today per management (BofA conf., 3/12/26).",
]

# ── INJECT 11: Bull / Bear ────────────────────────────────────────────────────
BULL_POINTS = [
    "Valuation reset: 10.8x NTM P/E, ~9% FCF yield, 7.5x EV/EBITDA. This prices in a lot of AI damage.",
    "Federal headwind laps (2-3% of CV); NCVI improved to $57M from $14M y/y.",
    "Buyback engine: shares -15% y/y, leverage 1.8x vs 2.0-2.5x target, so >12% EPS CAGR is achievable on low revenue growth.",
    "Nine straight quarters of adj. EPS beats (+7% to +26%) and FY26 guide raised at Q3'26 (EPS >=$14.65).",
    "Conferences +12-15% and AskGartner users renew at higher rates. Some buyers see Gartner as 'least to be challenged'.",
]
BEAR_POINTS = [
    "CV still decelerating ex-federal (3.3% to 2.8%); ~4% exit withdrawn and new business negative for 2 years.",
    "Experts: seats cut 10-50% at renewal, renewal increases 3-5% vs 10-15%, GTS 'haemorrhage', 'seat model broken'.",
    "No AI monetisation; peers moving first on MCP/data access. AskGartner is free.",
    "Sales capacity shrinking (QBH -1.8%, headcount -7%), so future CV capacity is lower. The 2027 analyst rebuild pressures margins.",
    "Quality long-only holders (Baron, Harris, BlackRock) are trimming. Executives are selling and there are no insider buys at the lows.",
]
BULL_BEAR_SYNTHESIS = (
    "The key variable is ex-federal CV growth through the Q1'27 renewal cycle. The bear case is mostly priced at ~11x, but the bull case needs CV "
    "back above 4%, which management has just stopped promising. With consensus PT $202 (~13% upside) and our implied ~$185, risk/reward is balanced. We would "
    "turn negative (short) on a FY27 guide implying CV under 2% or EPS growth under 8%, and constructive only on GTS wallet retention back above 100% and positive new business."
)

# ── INJECT 12: Key Questions to Monitor ──────────────────────────────────────
KEY_QUESTIONS = [
    ("Does ex-federal CV growth stabilise at or above 2.8% at Q4'26?", "Third consecutive deceleration would confirm structural decline", "Q4'26 release (~Feb-27)"),
    ("GTS wallet retention: back toward 100% or below 97%?", "Direct measure of seat cuts from AI substitution", "Quarterly WR disclosure; expert calls"),
    ("New business growth (GTS -4%, GBS -3%): turning positive?", "Leading indicator of 2027 CV", "Earnings call; QBH x productivity"),
    ("FY27 EBITDA margin guide vs 25.5% consensus", "Analyst re-hiring cost could cap EPS growth", "FY27 guide"),
    ("Any AI pricing or data/API product?", "Only route to monetise AI rather than be displaced", "Product announcements; conference commentary"),
    ("Buyback pace and leverage (1.8x vs 2.0-2.5x)", "Main EPS lever; ~$1.1B authorisation left", "10-Q; board authorisations"),
    ("Price increase realisation (3% vs 3-4%)", "Pricing power test", "Call commentary; BWG checks"),
]
MGMT_CHANGES_BULLETS = [
    "Sales leadership turnover: John Rinello (EVP GBS) and Dick van Ham (GTS sales) in role since Jan-25; former EVP GBS Alwyn Dawkins departed (announced 1/6/25).",
    "Yvonne Genovese became EVP Business & Technology Insights (Feb-25). New directors Edward Bousa and Daniela Rus joined Jan-26.",
    "FY25 pay: bonus paid at 119.6% (50% EBITDA / 50% revenue, ex-federal, FX-neutral), while PSUs on CV vested at only 82.1% (CV $5,047M vs $5,186M target). CEO pay ratio 151:1 (DEF 14A, 4/15/26).",
    "*Start dates for Hall/Safian are from public record and were not verified via FactSet People this session.",
]
MGMT_DATA = [
    [Pb("Name"), Pb("Title"), Pb("Tenure"), Pb("Start"), Pb("Prior Role"), Pb("Compensation")],
    [Pb("Eugene Hall"), P("Chairman & CEO"), P("~22 yrs*"), Ps("2004*"), P("Automatic Data Processing (ADP) executive*"), P("$19.23M (FY25)")],
    [Pb("Craig Safian"), P("EVP & CFO"), P("~12 yrs*"), Ps("2014*"), P("Internal (Gartner finance)*"), P("$6.52M")],
    [Pb("Robin Kranich"), P("EVP & CHRO"), P("n/a"), Ps("n/a"), P("Internal"), P("$4.35M")],
    [Pb("Scott Hensel"), P("EVP Global Services & Delivery"), P("n/a"), Ps("n/a"), P("Internal"), P("$4.35M")],
    [Pb("Thomas Kim"), P("EVP & CLO"), P("n/a"), Ps("n/a"), P("n/a"), P("$3.86M")],
    [Pb("Yvonne Genovese"), P("EVP Insights"), P("<2 yrs in role"), Ps("Feb-25"), P("Gartner research leader"), P("n/a")],
    [Pb("John Rinello"), P("EVP GBS Sales"), P("<2 yrs in role"), Ps("Jan-25"), P("Gartner sales"), P("n/a")],
    [Pb("David Cohen"), P("SVP Investor Relations"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a")],
]

# ── INJECT 13: Risk Factors ───────────────────────────────────────────────────
RISK_DATA = [
    [Pb("Risk"), Pb("Description"), Pb("Severity"), Pb("Likelihood"), Pb("Mitigant")],
    [Pb("AI substitution"), P("LLM/Deep Research tools replace document research; seat cuts at renewal (10-50% per experts)"), Pc("H"), Pc("H"), P("Proprietary inquiry data, AskGartner, peer benchmarks")],
    [Pb("CV deceleration"), P("Ex-fed CV 2.8% and slowing; new business negative"), Pc("H"), Pc("M"), P("Federal lapping; 77% multi-year contracts")],
    [Pb("Pricing power erosion"), P("Price increase ~3% vs history; renewals +3-5%"), Pc("M"), Pc("M"), P("No-discount policy; seat mix")],
    [Pb("Margin rebuild"), P("2027 analyst hiring compresses EBITDA margin from ~25%"), Pc("M"), Pc("M"), P("Sales headcount discipline; DM exit")],
    [Pb("Sales capacity"), P("QBH -1.8%, attrition; lower future bookings capacity"), Pc("M"), Pc("M"), P("Hiring flexibility")],
    [Pb("Macro / geopolitics"), P("Tech layoffs, Middle East war, tariffs cited"), Pc("M"), Pc("M"), P("Diversified global client base (~90 countries)")],
    [Pb("Balance sheet / goodwill"), P("$3.0B debt; goodwill 38% of assets; prior $150M DM impairment"), Pc("L"), Pc("L"), P("Fixed-rate debt to 2028+; 1.8x leverage")],
    [Pb("Upside risk (to bear view)"), P("CV re-accelerates; buybacks drive >12% EPS CAGR; re-rating"), Pc("M"), Pc("L"), P("—")],
]

# ── INJECT 14: Reading Tracker ────────────────────────────────────────────────
READING_TRACKER = [
    ("Notion", "Initiation feedback page (Step 0)", "Not available — 404; Step 0 skipped"),
    ("Notion", "Gartner Thesis page", "Read"),
    ("Notion", "Research Context page", "Not available — 404"),
    ("Notion", "Company_Datapoints database", "Not available — invalid data source URL"),
    ("Filings", "10-K FY2025", "Read (SRS documents)"),
    ("Filings", "10-Q Q3 FY2026", "Read (SRS documents)"),
    ("Filings", "DEF 14A (4/15/26)", "Read (SRS documents)"),
    ("Transcripts", "Q1'25-Q3'26 earnings calls (7)", "Read (SRS documents/AlphaSense)"),
    ("Transcripts", "BofA conf. 3/12/26; Baird conf. 6/4/26", "Read"),
    ("Transcripts", "Investor day (last 24 months)", "Not available — none held; Oct-26 Symposium event via UBS only"),
    ("Sell-side", "GS, BofA, UBS, WFC, JEF, W. Blair, DB, RBC post-Q3'26", "Read (AlphaSense GenSearch)"),
    ("Sell-side", "MS, JPM, Barclays, Baird, Evercore, BMO post-Q3'26", "Not available — not surfaced"),
    ("Expert calls", "Third Bridge x5 (Mar-Nov 26); AlphaSense expert 11/20/26", "Read"),
    ("Channel checks", "BWG x3 (Apr, Jul, Oct 26)", "Read"),
    ("Quant", "FactSet fundamentals, consensus, prices, surprises, guidance", "Read"),
    ("Quant", "FactSet ownership, insider transactions, people", "Read"),
    ("Quant", "Visible Alpha KPIs (va_company_data)", "Not available — not used; KPIs from transcripts"),
    ("Quant", "Canary / Insider Score", "Not available — not used this run"),
    ("Quant", "Short interest", "Not available — not pulled"),
    ("Peers", "FORR/ACN/VRSK/SPGI/FDS consensus (FactSet)", "Read"),
    ("Peers", "Peer transcripts", "Not available — not read"),
    ("Industry", "Third-party TAM for IT research/advisory", "Not available — not sourced"),
]

# =============================================================================
# BUILD — do not modify below this line
# =============================================================================

def _fin_table():
    header = [Pb("Metric")] + [Pb(y) for y in FIN_YEARS]
    rows   = [[P(r[0])] + [Pr(v) for v in r[1:]] for r in FIN_DATA]
    # Mark divider rows
    extra = []
    for i, r in enumerate(FIN_DATA):
        if str(r[0]).startswith("──"):
            extra += [("BACKGROUND", (0, i+1), (-1, i+1), NAVY_LIGHT),
                      ("TEXTCOLOR",  (0, i+1), (-1, i+1), WHITE),
                      ("FONTNAME",   (0, i+1), (-1, i+1), BASE_FONT_BOLD)]
    cw = [38*mm] + [(INNER - 38*mm) / len(FIN_YEARS)] * len(FIN_YEARS)
    ts = TableStyle(_BASE_TS + header_row_style(len(header)) + alt_row_style(len(rows)+1) + extra)
    for ci in [i+1 for i in range(len(FIN_YEARS)) if (i+1) in [c-1 for c in FIN_EST_COLS]]:
        ts.add("BACKGROUND", (ci, 1), (ci, -1), LYELLOW)
    t = Table([header] + rows, colWidths=cw, repeatRows=1)
    t.setStyle(ts)
    return t

def _guidance_table():
    data = [row[:] for row in GUIDANCE_DATA]
    _validate_table_data(data, "Guidance")
    cw = [INNER/8] * 8
    ts = TableStyle(_BASE_TS + header_row_style(8) + alt_row_style(len(data)))
    ts.add("BACKGROUND", (0, GUIDANCE_LRED_ROW), (-1, GUIDANCE_LRED_ROW), LRED)
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(ts)
    return t

def _comp_table():
    data = [row[:] for row in COMP_TABLE_DATA]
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
    header = [Pb("Category"), Pb("Source"), Pb("Status")]
    rows   = [[P(c), P(s), P(st)] for c, s, st in READING_TRACKER]
    cw = [30*mm, INNER - 30*mm - 50*mm, 50*mm]
    ts = TableStyle(_BASE_TS + header_row_style(3) + alt_row_style(len(rows)+1))
    for i, (_, _, st) in enumerate(READING_TRACKER):
        if st.startswith("Not"):
            ts.add("BACKGROUND", (0, i+1), (-1, i+1), LORANGE)
    t = Table([header] + rows, colWidths=cw, repeatRows=1)
    t.setStyle(ts)
    return t

# ── NEW FIELDS: Products explained + industry market share (backfill 2026-12-03) ──
PRODUCTS_PRIMER = (
    "Gartner sells expert opinion on technology and business decisions, mostly as an annual subscription per person (a \"seat\"). "
    "A CIO, CFO or HR head who has to pick a software vendor, set an IT budget or restructure a team can read Gartner's research, "
    "book calls with its analysts, compare notes with peers at other companies, and use its rankings of vendors (the Magic Quadrant), "
    "which many companies use inside their buying process. Think of it as a membership that gives a manager an outside panel of specialists "
    "on call. Around that core it runs large paid conferences (e.g. Symposium/Xpo) and a smaller consulting arm that helps clients negotiate "
    "IT contracts and plan projects. Clients pay up front each year, so revenue is recurring and visible, but every seat must be renewed, "
    "which is where AI chat tools now compete for the budget."
)
PRODUCTS_DATA = [
    ["Product / family", "What it is", "What it does for the customer", "Where it ends up", "% of revenue", "Competing products / substitutes"],
    ["Global Technology Sales (GTS) research seats",
     "An annual per-person subscription to Gartner's IT research, analyst calls and vendor rankings, sold to CIOs and their teams",
     "Helps IT leaders choose vendors, benchmark costs and plan strategy with less risk; Magic Quadrants feed procurement",
     "Large and mid-size enterprises and governments, IT departments",
     "~60% (RC est.: ~77% of Insights CV, GS Mar-24)",
     "Forrester, IDC, Info-Tech (about half the price), peer networks; ChatGPT, Copilot, Perplexity, Claude for routine research"],
    ["Global Business Sales (GBS) research seats",
     "The same subscription model for non-IT leaders: HR, finance, supply chain, marketing, legal, sales",
     "Gives functional heads benchmarks, peer data and playbooks for their own function",
     "Functional leadership teams in enterprises",
     "~18% (RC est.: ~23% of Insights CV)",
     "McKinsey/BCG content, CEB-style peer councils, function-specific research firms, AI tools"],
    ["AskGartner (inside the seats)",
     "A GenAI chat interface over Gartner's own research, bundled into subscriptions",
     "Makes the research faster to search and summarise, aimed at keeping users from switching to generic AI",
     "All research seat holders",
     "Bundled, not priced separately",
     "Forrester AI Access (in Teams/Copilot), general-purpose AI assistants"],
    ["Conferences",
     "Paid in-person events (Symposium/Xpo and functional conferences) plus exhibitor fees",
     "Networking with peers, analysts and vendors; vendors pay to reach buyers",
     "Executives attending; technology vendors exhibiting",
     "10% (FY25 $645M)",
     "Vendor and industry events; least exposed to AI substitution"],
    ["Consulting",
     "Project work, mostly IT contract optimisation (renegotiating software and services contracts) and IT strategy",
     "Cuts what clients pay vendors and supports large IT projects",
     "Enterprises and governments with big IT contracts",
     "9% (FY25 $552M)",
     "Accenture, Deloitte, McKinsey, BCG, specialist sourcing advisers"],
    ["Digital Markets (sold Feb-26)",
     "Software review and lead-generation websites (Capterra, GetApp, Software Advice)",
     "Sold leads to software vendors",
     "Small software vendors",
     "~4% (FY25 $227M 'Other'); exited",
     "G2, TrustRadius, Google search"],
]
MARKET_SHARE_DATA = [
    {"market": "Syndicated research subscriptions, named providers (revenue)",
     "size": "~$5.7B across the three providers with figures (FY25); IDC (private) not disclosed",
     "basis": "Research/subscription revenue, FY25",
     "source": "FactSet segments (Gartner Insights $5,073M FY25); Forrester Q3-26 deck (research $296M FY25); Info-Tech ~$300M per ex-Info-Tech director expert call (2-Nov-26). RC derived",
     "rows": [
        ["Gartner (Insights)", "~89% (RC derived)", "n/a (peer 2022 research revenue not pulled)", "Stable to slightly losing", "Brand, Magic Quadrant in procurement, 3-5% annual price rises; but research revenue fell -1% in FY25 ($5,126M to $5,073M)"],
        ["Info-Tech Research Group", "~5% (RC derived, expert est.)", "n/a", "Gaining (mid-market)", "Practical implementation blueprints at ~half Gartner's price; but high churn (766 new logos vs 730 lost in a year, expert)"],
        ["Forrester (Research)", "~5% (RC derived)", "n/a", "Losing", "Total revenue $538M (2022) to $397M (2025); FY26 guide $350-360M; CV -3.5% (Q3-26)"],
        ["IDC (Blackstone-owned)", "n/a", "n/a", "n/a", "Private; strong in market-size trackers rather than advisory seats. Not in the denominator"],
        ["Others (HFS, Everest, ISG, Statista, boutiques)", "n/a", "n/a", "Niche gainers", "HFS and Everest growing in AI operations and services-provider ratings; not sized"],
     ]},
    {"market": "Gartner vs Forrester, the two listed pure plays (total revenue)",
     "size": "$6.9B combined FY25",
     "basis": "Total company revenue",
     "source": "FactSet FF_SALES FY22 and FY25. RC derived",
     "rows": [
        ["Gartner", "94% ($6,497M FY25)", "91% ($5,476M FY22)", "Gaining vs Forrester", "Gartner 16x Forrester's size in FY25 vs 10x in FY22"],
        ["Forrester", "6% ($397M FY25)", "9% ($538M FY22)", "Losing", "Platform transition to Forrester Decisions; small-vendor clients shed"],
     ]},
    {"market": "Gartner's own addressable market (management definition)",
     "size": "~$200B total: ~$55B technology research and advisory + ~$145B functional (mgmt, JPM conference 17-Nov-22)",
     "basis": "Gartner revenue vs mgmt TAM",
     "source": "Gartner at JPM Ultimate Services Conference (17-Nov-22); FactSet segments; GS (26-Mar-24) for GTS ~77% of CV. RC derived",
     "rows": [
        ["Gartner GTS (tech research)", "~7% of ~$55B (RC derived, FY25)", "~6-7% (FY22, same method)", "Stable", "Penetration of a loosely defined TAM; mostly spend that would otherwise go to consultants or in-house staff"],
        ["Gartner GBS (functional research)", "~1% of ~$145B (RC derived)", "~1% (FY22)", "Was gaining (double-digit 2023); now slowing", "The growth runway management points to; AI tools compete hardest here for junior seats"],
        ["Everyone else (consultants, in-house teams, other research)", "~92% of total TAM", "n/a", "n/a", "TAM includes consulting and internal spend, so 'share' here is penetration, not head-to-head share"],
     ]},
]
MARKET_SHARE_NOTES = [
    "<b>Gartner is the scale leader by a wide margin:</b> about 16x Forrester and ~20x Info-Tech by revenue (ex-Info-Tech director expert call, 2-Nov-26). Among listed peers its share rose from ~91% to ~94% in FY22-FY25, mainly because Forrester shrank.",
    "<b>Share is not the problem; the size of the pie is.</b> Gartner's research revenue fell ~1% in FY25 and contract value growth ex-federal slowed to 2.8% in Q3-26. The risk is that subscription spend shrinks as clients cut seats, not that a rival research firm takes them.",
    "<b>AI substitution, mostly at the low end:</b> experts estimate only 2-3% of clients leave Gartner entirely for AI (expert, 26-Oct-26), but 30-50% of SMB and junior research-only seats could be at risk (Info-Tech director, 12-Nov-26). CIO-level seats stay protected by analyst access and Magic Quadrant use in procurement (IDC director, 28-Oct-26).",
    "<b>Info-Tech is the main research-firm share taker</b> in the mid-market at about half the price, but its own churn is high. Forrester is responding with AI Access embedded in Teams and Copilot (~$10M bookings in 9 months, Sidoti 31-Jul-26).",
    "<b>Gaps:</b> no third-party tracker sizes the IT research and advisory market; IDC and Info-Tech revenues are private (Info-Tech is an expert estimate); FY22 research revenue for Forrester and Info-Tech not pulled. All shares are RC derived and should be read as indicative.",
]


def build():
    hf = _HeaderFooter(TICKER, COMPANY, REPORT_DATE)
    doc = SimpleDocTemplate(
        OUTPUT_PATH, pagesize=A4,
        leftMargin=MARGIN_L, rightMargin=MARGIN_R,
        topMargin=MARGIN_T + 6*mm, bottomMargin=MARGIN_B + 6*mm,
        onFirstPage=hf, onLaterPages=hf,
        title=f"{TICKER} Initiation", author="Claude"
    )

    s = []  # story

    # ── COVER PAGE ────────────────────────────────────────────────────────────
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
    s.append(P("2  Business Overview", h1s)); s.append(HR())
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
    s.append(P("5  Competitive Landscape", h1s)); s.append(HR())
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

    # ── SECTION 9: KEY QUESTIONS + MANAGEMENT ────────────────────────────────
    s.append(P("9  Key Questions to Monitor", h1s)); s.append(HR())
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

    # ── SECTION 10: RISK FACTORS ──────────────────────────────────────────────
    s.append(P("10  Risk Factors", h1s)); s.append(HR())
    _validate_table_data(RISK_DATA, "Risks")
    cw5d = [30*mm, 62*mm, 16*mm, 18*mm, 42*mm]
    s.append(make_table(RISK_DATA, cw5d))
    s.append(PBREAK())

    # ── SECTION 11: READING TRACKER ───────────────────────────────────────────
    s.append(P("11  Research Sources", h1s)); s.append(HR())
    s.append(_reading_tracker_table())

    doc.build(s)
    print(f"✓ PDF written to {OUTPUT_PATH}")

if __name__ == "__main__":
    build()
