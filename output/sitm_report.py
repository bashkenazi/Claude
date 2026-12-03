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
TICKER      = "SITM"          # e.g. "CRDO"
COMPANY     = "SiTime Corporation"    # e.g. "Credo Technology Group"
REPORT_DATE = "December 2, 2026"
PRICE       = "$463.50 (pre-3:1 split)"           # current price at time of writing
MARKET_CAP  = "$14.0B"
RATING      = "BUY"  # implied by analysis
OUTPUT_PATH = "/home/user/Claude/output/initiation_SITM.pdf"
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
# INJECT SECTION — SiTime (SITM-US). All per-share figures are PRE 3:1 split.
# =============================================================================

# ── INJECT 1: Thesis ──────────────────────────────────────────────────────────
THESIS_PARAGRAPHS = [
    "<b>MEMS timing has crossed from niche to AI-infrastructure bottleneck; the numbers have re-based, the multiple has not.</b> "
    "SiTime's revenue run-rate has gone from $84M (3Q25) to $299M (3Q26) on data-center/AI share gains (CED +202% y/y) plus the "
    "Renesas timing business (TPD, closed 7/1/26). NG GM rose from 58.8% to 70.7%. NTM EPS consensus is up 4x in a year, yet the stock trades at ~26x NTM P/E.",

    "<b>Visibility is unusually high for a semi.</b> Management says CY27 is largely booked with backlog into CY28, 2027 forecasts at its largest accounts "
    "are up 2-5x, and TPD wafer supply is constrained through 2027 (3Q26 call / Notion review, 11/4/26). Street CY27 revenue of $1.44B (+59%) and EPS $18.14 look achievable if supply holds, though beats are narrowing (+2.1% in 3Q26).",

    "<b>Implied rating: BUY (moderate conviction).</b> At $463.50 the stock sits near our internal base case ($450; bear $300 / bull $670) and well below the "
    "$699 mean broker PT. Risks: Apple (14-15% of revenue) is qualifying a quartz alternative and a second MEMS source; the Bosch fab agreement expires ~Feb/Mar 2027; insiders have sold outside 10b5-1 plans. "
    "The debate resolves on CY27 delivery: holding ~70% GM while ramping supply.",
]

# ── INJECT 2: Financial summary ──────────────────────────────────────────────
FIN_YEARS    = ["FY21A","FY22A","FY23A","FY24A","FY25A","FY26E","FY27E","FY28E"]
FIN_EST_COLS = [7, 8, 9]   # template maps c-1 → table column; highlights FY26E-FY28E
FIN_DATA = [
    ["Revenue ($M)",       "218.8","283.6","144.0","202.7","326.7","906.4","1,437.1","1,750.7"],
    ["  YoY Growth",       "+88%","+30%","-49%","+41%","+61%","+177%","+59%","+22%"],
    ["Gross Margin %",     "63.7%","64.5%","57.0%","51.6%","53.6%","~69%*","n/a","n/a"],
    ["EBITDA ($M)",        "40.7","28.1","-83.4","-74.4","-20.3","389.4","617.7","788.2"],
    ["EBITDA Margin %",    "18.6%","9.9%","-57.9%","-36.7%","-6.2%","43.0%","43.0%","45.0%"],
    ["EPS (GAAP hist / NG est)", "1.53","1.03","-3.63","-4.05","-1.72","12.72","18.14","21.81"],
    ["FCF ($M)",           "28.2","8.0","-0.9","-13.0","35.1","n/a","n/a","n/a"],
    ["Note: history GAAP; FY25 NG GM 59.3%, NG EPS $3.13; *FY26E GM derived from 1-3Q26A + 4Q guide; ests FactSet NG, pre-split","","","","","","","",""],
    ["── Valuation ──", "","","","","","","",""],
    ["P/E (NG)",           "n/m","n/m","n/m","n/m","148x","36.4x","25.6x","21.3x"],
    ["EV/EBITDA",          "n/m","n/m","n/m","n/m","n/m","38.5x","24.3x","19.0x"],
    ["EV/Sales",           "—","—","—","—","45.9x","16.5x","10.4x","8.6x"],
]

# ── INJECT 3: Price chart (FactSet weekly closes, pre-split) ─────────────────
import datetime as dt
_W24 = [212.38, 231.88, 252.61, 216.65, 220.86]
_W25 = [234.35, 231.38, 250.97, 247.61, 204.2, 179.88, 177.41, 179.93, 155.15, 174.84, 167.03, 178.26, 152.41, 119.23, 130.0, None,
        153.04, 163.82, 190.01, 210.67, 197.59, 196.07, 205.84, 210.27, 228.3, 212.93, None, 206.4, 215.4, 190.16, 193.09, 199.57,
        221.44, 240.98, 241.67, 234.77, 260.0, 312.85, 292.76, 308.17, 277.65, 272.67, 268.11, 289.64, 326.94, 282.58, 267.87, 297.7,
        352.05, 362.05, 366.61, 377.11]
_W26 = [369.96, 342.2, 371.44, 342.9, 363.11, 418.69, 420.23, 406.97, 397.88, 327.35, 326.13, 325.32, 327.2, None, 420.32, 503.63,
        570.26, 558.63, 833.08, 774.06, 728.56, 710.2, 625.68, 729.89, None, 672.19, None, 628.94, 554.97, 554.46, 535.2, 725.28,
        711.91, 614.83, 557.86, 612.09, 635.66, 614.27, 662.27, 709.44, 612.37, 472.14, 460.22, 447.06, 416.915, 444.54, 361.24, 413.31]
_ALL = _W24 + _W25 + _W26
_d0 = dt.datetime(2024, 11, 29)
CHART_DATES, CHART_PRICES = [], []
for _i, _p in enumerate(_ALL):
    if _p is not None:
        CHART_DATES.append(_d0 + dt.timedelta(weeks=_i)); CHART_PRICES.append(_p)
CHART_DATES.append(dt.datetime(2026, 12, 1)); CHART_PRICES.append(463.50)
CHART_EVENTS = [
    {"date": dt.datetime(2025, 11, 5),  "label": "3Q25 beat/raise", "type": "beat"},
    {"date": dt.datetime(2026, 2, 5),   "label": "4Q25 beat", "type": "beat"},
    {"date": dt.datetime(2026, 5, 7),   "label": "1Q26 beat; +29% guide", "type": "beat"},
    {"date": dt.datetime(2026, 7, 1),   "label": "TPD closes", "type": "guidance"},
    {"date": dt.datetime(2026, 8, 6),   "label": "2Q26 beat; +62% guide", "type": "beat"},
    {"date": dt.datetime(2026, 11, 5),  "label": "3Q26 small beat; -12%", "type": "miss"},
    {"date": dt.datetime(2026, 11, 12), "label": "Apple quartz alt (NDR)", "type": "warning"},
]
CHART_PT = 699.0

# ── INJECT 4: Executive summary ──────────────────────────────────────────────
EXEC_OVERVIEW = (
    "SiTime is the leading supplier of MEMS-based (silicon) timing devices: oscillators, resonators and clock ICs, sold fabless via distributors "
    "(Arrow 26%, Pernas 25% of FY25 revenue) and direct to OEMs, with Bosch as sole MEMS fab and TSMC for CMOS. It addresses an $11-12B timing TAM "
    "(SAM $3-4B) still dominated by quartz (Epson, TXC, Murata, Rakon). The July 2026 acquisition of Renesas' timing business (TPD) added clock "
    "generators and buffers; FY26E revenue is $906M (+177%), with consensus at $1.44B for FY27. Coverage is timely: the stock is -44% from its May peak "
    "while NTM EPS keeps rising, and a 3:1 split takes effect 12/7/26."
)
EXEC_CHANGES = [
    "Company-level: AI/data-center (CED) is now the largest segment ($127M in 3Q26, +202% y/y); MEMS gains share as link speeds rise (800G/1.6T optics, NPO/CPO).",
    "M&amp;A: TPD ($86M in 3Q26) turns SiTime into a full timing-solutions vendor (clocks + oscillators), raising content per board; wafer supply is the constraint through 2027.",
    "Margin step-change: NG GM 58.8% to 70.7% and NG op margin 18.5% to 43.4% in four quarters; 4Q26 guided ~70% GM.",
    "Why now: valuation has de-rated to ~26x NTM P/E (5y avg ~88x, distorted by trough EPS) after a 44% drawdown driven by beat deceleration and Apple risk.",
]
EXEC_BULL = ("CY27 is largely booked, largest-account forecasts are up 2-5x and optical content grows, so revenue and EPS beat $1.44B / $18.14 and the stock re-rates toward $670-800.")
EXEC_BEAR = ("Beats are shrinking, Apple dual-sources/moves to quartz, Bosch terms reset in 2027 and AI capex normalises, so ~70% GM and 43% op margin prove peak and the stock falls toward $300.")
EXEC_DEBATE = ("4Q26 print (~Feb 2027): CY27 revenue framework, GM durability at ~70%, TPD supply additions, Bosch renewal terms and Apple socket outcome.")

KEY_VARS_DATA = [
    [Pb("#"), Pb("Variable"), Pb("Why It Matters"), Pb("Current Read"), Pb("Track Via")],
    [Pc("1"), P("CY27 revenue vs $1.44B consensus"), P("Drives EPS ($18.14) and multiple; stock trades on revisions"), P("Mgmt: CY27 largely booked, backlog into CY28; beat size fell to +2.1% in 3Q26"), P("4Q26 guide; FactSet revisions; distributor/channel checks")],
    [Pc("2"), P("Non-GAAP gross margin"), P("Each 100bp on FY27E ≈ $14M EBIT"), P("70.7% in 3Q26; ~70% 4Q26 guide; expert floor ~60%"), P("Quarterly prints; mix CED vs MIC; TPD mix")],
    [Pc("3"), P("Apple share (14-15% of rev)"), P("Largest single-customer risk; ASP leverage"), P("Apple developing quartz alternative for 1 of 2 modem chips; sampling another MEMS vendor"), P("Mgmt commentary; teardowns; MIC segment trend")],
    [Pc("4"), P("Supply: TPD wafers + Bosch MEMS"), P("Constrains upside; Bosch is sole MEMS fab"), P("TPD wafers tight through 2027; Bosch agreement expires ~Feb/Mar 2027"), P("8-K on Bosch renewal; capex; inventory ($112M)")],
    [Pc("5"), P("AI/optical content per port"), P("Supports CED growth and premium ASPs ($10-20 vs quartz &lt;$1)"), P("Funnel $10B; semis funnel &gt;$4B; XPO/NPO/CPO multipliers cited"), P("Hyperscaler capex; optics peers (CRDO, COHR); expert calls")],
]

# ── INJECT 5: Business ────────────────────────────────────────────────────────
BIZ_VALUE_PROP = (
    "SiTime replaces quartz crystals and oscillators with MEMS resonators paired with CMOS. The pitch is better stability under heat, vibration and shock, "
    "lower jitter, programmability (one die covers many frequencies, which shortens lead times) and smaller size. In high-speed data-center links, "
    "timing errors cost bandwidth, so customers pay up: SiTime ASPs are ~$10-20 vs ≤$1 for TXC and ~$30 for Rakon's high-end parts (Third Bridge, ex-Rakon adviser, 5/18/26)."
)
BIZ_CUSTOMER = (
    "Sales run mostly through distribution (Arrow 26% and Pernas 25% of FY25 revenue); Apple was ~17% of FY25 and 14-15% now. Data-center customers include "
    "hyperscalers, switch/NIC/optics vendors and AI accelerator makers; NVIDIA reference designs name 'SiTime or Epson' (TB former sales exec, 5/15/26). "
    "Key suppliers: Bosch (sole MEMS wafer fab; agreement expires ~Feb/Mar 2027) and TSMC (CMOS). TPD brought Renesas wafer supply, constrained through 2027. "
    "Revenue by ship-to: Hong Kong 36%, Taiwan 26%."
)
BIZ_SUPPLY_CHAIN = (
    "SiTime sits at the component layer of the AI hardware chain, selling into NICs, switches, optical modules, accelerators and servers. Timing is a "
    "tiny share of BOM cost but a reliability-critical part, which supports pricing. Being fabless keeps capex low but concentrates risk at Bosch."
)
BIZ_CAPEX = (
    "Capex was $52.5M in FY25 (16% of sales) and $11.2M in 3Q26, mostly test capacity. The balance sheet carries a $1.35B 0% convertible due 2031 against "
    "~$324M cash and short-term investments (net debt ~$1.0B after TPD). Shares rose from 26.4M to 30.2M in 2026 with TPD. No buyback; the 3:1 split "
    "(record 12/3, trading 12/7/26) widens liquidity. 3Q26 OCF was -$6.6M on working-capital build (DSO 61, inventory $112M, Renesas A/R $69.8M)."
)
BIZ_WHAT_MATTERS = [
    "Value to customer: lower jitter and better stability in high-speed links; programmability cuts qualification and lead time.",
    "Competitive advantage: the only scaled MEMS timing vendor (TB experts: 'only successful MEMS player'); 15+ years of process IP with Bosch; Microchip not investing; Stathera very early.",
    "KPI sensitivity: quarterly revenue $84M to $299M in four quarters; each 1pt of GM on FY27E $1.44B ≈ $14M EBIT ≈ $0.40 EPS (pre-split, derived).",
    "What is changing: AI optics content (XPO/NPO/CPO), TPD clocks, and mix shift from mobile (MIC) to data center (CED).",
]
BIZ_COST_STRUCTURE = [
    "Gross margin: NG 58.8% (3Q25) to 70.7% (3Q26); GAAP history 51-65% (FY20-25). Expert view: ~60% is the floor to watch.",
    "Operating leverage: NG op margin 18.5% to 43.4% as revenue tripled; consensus EBITDA margin 43-45% FY26-28E.",
    "Capital intensity: fabless; capex ~11-16% of sales historically, falling as a share of a larger revenue base.",
    "Long-term targets: no formal model found in sources reviewed (gap); consensus implies margins hold near current levels.",
]
SEG_COMMENTARY_DATA = [
    [Pb("Segment"), Pb("% Rev (3Q26)"), Pb("% EBIT"), Pb("Key Product"), Pb("Near-Term (FY+1)"), Pb("Longer-Term")],
    [P("CED (Comms, Enterprise, Datacenter)"), Pc("42.6%"), Pc("N/D"), P("Super-TCXO, differential oscillators, network sync"), P("$127.3M, +202% y/y; largest-account 2027 forecasts up 2-5x"), P("Optics content (NPO/CPO); 1.6T/3.2T speed upgrades favour MEMS")],
    [P("TPD (ex-Renesas timing)"), Pc("28.9%"), Pc("N/D"), P("Clock generators, buffers, jitter attenuators"), P("$86.3M; wafer-constrained through 2027"), P("Cross-sell clocks + oscillators as a platform")],
    [P("MIC (Mobile, IoT, Consumer)"), Pc("16.6%"), Pc("N/D"), P("Low-power resonators/oscillators (Apple modem)"), P("$49.5M; Apple qualifying quartz alt + 2nd MEMS source"), P("Share loss risk at Apple; IoT/wearables steady")],
    [P("AIA (Auto, Industrial, Aero)"), Pc("11.9%"), Pc("N/D"), P("Ruggedised oscillators, Endura"), P("$35.5M; industrial recovery"), P("ADAS / aerospace design-wins; long cycles")],
]
SEG_TAM_DATA = [
    [Pb("Segment"), Pb("TAM (RC Est.)"), Pb("TAM Growth"), Pb("Est. Mkt Share"), Pb("Share Trend")],
    [P("Total timing"), P("$11-12B (mgmt)"), P("n/a in sources"), Pc("~8% (FY26E rev / TAM, derived)"), P("Growing")],
    [P("SAM (MEMS-addressable)"), P("$3-4B (mgmt)"), P("n/a"), Pc("~25% (derived)"), P("Growing")],
    [P("Data-center timing"), P("n/a"), P("n/a"), Pc("~50%+ (expert guess, TB 5/15/26)"), P("Growing")],
]

# ── INJECT 6: Guidance beat table (most recent first) ───────────────────────
GUIDANCE_DATA = [
    [Pb("Quarter"), Pb("Rep. Rev"), Pb("vs Own Guide"), Pb("vs Street"),
     Pb("EPS vs Street"), Pb("Fwd Guide Given"), Pb("Street Fwd Est."), Pb("Fwd vs Street")],
    [Pc("4Q26E"), Pr("Pending"), Pc("Guide $336M mid"), Pc("Cons ~$337M*"), Pc("Guide ~$4.76 vs cons ~$4.93*"), Pr("—"), Pr("—"), Pc("Rpts ~Feb-27")],
    [Pc("3Q26"), Pr("$298.7M"), Pc("+3.0%"), Pc("+2.1%"), Pc("+10.8%"), Pr("$331-341M"), Pr("$314.0M"), Pc("+7.0%")],
    [Pc("2Q26"), Pr("$157.4M"), Pc("+8.6%"), Pc("+7.5%"), Pc("+20.0%"), Pr("$285-295M"), Pr("$178.5M"), Pc("+62.5% (incl. TPD)")],
    [Pc("1Q26"), Pr("$113.6M"), Pc("+10.8%"), Pc("+9.7%"), Pc("+24.1%"), Pr("$140-150M"), Pr("$112.3M"), Pc("+29.1%")],
    [Pc("4Q25"), Pr("$113.3M"), Pc("+11.6%"), Pc("+11.2%"), Pc("+26.4%"), Pr("$101-104M"), Pr("$91.0M"), Pc("+12.7%")],
    [Pc("3Q25"), Pr("$83.6M"), Pc("+7.2%"), Pc("+7.0%"), Pc("+22.5%"), Pr("$100-103M"), Pr("$82.5M"), Pc("+23.1%")],
    [Pc("2Q25"), Pr("$69.5M"), Pc("n/a"), Pc("+7.5%"), Pc("+67.9%"), Pr("$77-79M"), Pr("$72.8M"), Pc("+7.1%")],
    [Pc("1Q25"), Pr("$60.3M"), Pc("+11.7%"), Pc("+11.7%"), Pc("+117%"), Pr("n/a"), Pr("n/a"), Pc("n/a")],
    [Pc("4Q24"), Pr("$68.1M"), Pc("+6.4%"), Pc("+6.4%"), Pc("+14.3%"), Pr("$53-55M"), Pr("$51.1M"), Pc("+5.6%")],
]
GUIDANCE_LRED_ROW = 1

# ── INJECT 7: Inflection ──────────────────────────────────────────────────────
INFLECTION_END_MARKET = [
    "CED revenue $127.3M in 3Q26, +202% y/y; data center is now the largest end market (3Q26 results / Notion review, 11/4/26).",
    "Mgmt: 2027 forecasts at the largest accounts up 2-5x; opportunity funnel $10B, semis funnel &gt;$4B (3Q26 call, 11/4/26).",
    "Optics content multipliers: XPO/NPO/CPO architectures carry more timing devices per port than pluggables (3Q26 call).",
    "Expert (former SiTime VP, 11/26/26, via AlphaSense): MEMS gaining share as data-center link speeds rise.",
    "Counterpoint: expert calls say quartz is 'good enough' for many sockets and growth should slow (TB 5/15/26, 5/18/26).",
]
MGMT_SENTIMENT_DATA = [
    [Pb("Period"), Pb("Key Statement / Tone"), Pb("Significance")],
    [Pc("3Q26 (11/4/26)"), P("Very confident: CY27 largely booked, backlog into CY28; 4Q26 guide $331-341M, GM ~70%"), P("High visibility, but stock fell 12% on a smaller beat")],
    [Pc("3Q26 (11/4/26)"), P("TPD wafer supply constrained through 2027"), P("Caps near-term upside; supply adds are a 2027 lever")],
    [Pc("Stifel NDR (11/12/26)"), P("Disclosed Apple is developing a quartz alternative for one of two modem chips and sampling another MEMS supplier"), P("Thesis tenet 4 downgraded; Apple is 14-15% of revenue")],
    [Pc("2Q26 (8/6/26)"), P("Guided 3Q26 $285-295M incl. first full TPD quarter, +62.5% vs street"), P("Street had not modelled TPD; peak of the move")],
]
INFLECTION_SUPPLY_CHAIN = [
    "Hyperscaler and AI accelerator capex continues to drive optics and switch upgrades (800G to 1.6T); SiTime named in NVIDIA reference designs alongside Epson (TB 5/15/26).",
    "Optics peer Credo trades at 18.5x FY1 P/E with FY2 revenue +57% (FactSet 12/1/26): the AI-connectivity chain is still in growth.",
    "Supply: Bosch sole-source MEMS fab; agreement expires ~Feb/Mar 2027 (Notion thesis). TPD wafer supply tight through 2027.",
]

# ── INJECT 8: Competitive ─────────────────────────────────────────────────────
PEER_PROSE = [
    "<b>Seiko Epson (6724-JP):</b> largest quartz timing vendor and SiTime's main rival in data-center reference designs; timing is a small part of a ¥915B diversified company. Trades ~12x FY1 P/E.",
    "<b>TXC (3042-TW):</b> high-volume, low-ASP (≤$1) quartz crystals and oscillators; FY26E revenue $463M. Price-led competitor in consumer and mobile.",
    "<b>Murata (6981-JP):</b> passive components leader with resonator exposure; scale and Apple relationships make it a possible quartz alternative.",
    "<b>Microchip (MCHP):</b> has MEMS and quartz timing plus clocks, but experts say it is not investing in MEMS timing (TB 6/3/26). Planning a DC Solutions IPO carve-out (Evercore, 12/1/26).",
    "<b>Texas Instruments (TXN):</b> BAW resonator timing; a TI-Stathera tie-up is viewed as a ~10-year threat (TB 6/3/26).",
    "<b>Skyworks (SWKS):</b> timing/clocks via the former Silicon Labs timing business; consensus implies the Qorvo merger has closed (inferred from estimates).",
    "<b>Rakon (RAK-NZ):</b> high-end quartz (~$30 ASPs) for telecom and space; not covered by FactSet.",
]
def _pe(p, e): return f"{p/e:.1f}x"
COMP_TABLE_DATA = [
    [Pb("Company"), Pb("Focus"), Pb("Mkt Cap"), Pb("FY[A] Rev"),
     Pb("FY1 Rev"), Pb("FY2 Rev"), Pb("FY1 EPS"),
     Pb("FY2 EPS"), Pb("FY1 P/E"), Pb("FY2 P/E"), Pb("Notes")],
    [Pb("SITM"), P("MEMS timing"), P("$14.0B"), P("$327M"), P("$906M"), P("$1,437M"), Pr("$12.72"), Pr("$18.14"), Pr(_pe(463.5,12.72)), Pr(_pe(463.5,18.14)), P("FY Dec; pre-split")],
    [P("TXN"),  P("Analog / BAW"),   P("$269.6B"), P("n/a"), P("$22.40B"), P("$26.44B"), Pr("$9.06"), Pr("$11.66"), Pr(_pe(295.0,9.06)), Pr(_pe(295.0,11.66)), P("FY Dec")],
    [P("MCHP"), P("MCU / timing"),   P("$35.1B"),  P("n/a"), P("$6.40B"),  P("$7.39B"),  Pr("$3.63"), Pr("$4.44"),  Pr(_pe(64.42,3.63)), Pr(_pe(64.42,4.44)), P("FY Mar-27/28")],
    [P("CRDO"), P("AI connectivity"),P("$22.0B"),  P("n/a"), P("$2.52B"),  P("$3.96B"),  Pr("$6.33"), Pr("$9.87"),  Pr(_pe(117.02,6.33)), Pr(_pe(117.02,9.87)), P("FY Apr-27/28")],
    [P("SWKS"), P("RF / timing"),    P("$19.8B"),  P("n/a"), P("$7.42B"),  P("$7.90B"),  Pr("$5.72"), Pr("$7.54"),  Pr(_pe(84.35,5.72)), Pr(_pe(84.35,7.54)), P("FY Sep-27/28")],
    [P("Murata"), P("Passives"),     P("¥10.25T"), P("n/a"), P("$14.02B"), P("$16.74B"), Pr("$1.39"), Pr("$2.04"),  Pr(_pe(34.58,1.39)), Pr(_pe(34.58,2.04)), P("USD; FY Mar")],
    [P("Epson"), P("Quartz timing"), P("¥915B"),   P("n/a"), P("$9.38B"),  P("$9.41B"),  Pr("$1.43"), Pr("$1.39"),  Pr(_pe(17.75,1.43)), Pr(_pe(17.75,1.39)), P("USD; FY Mar")],
    [P("TXC"),  P("Quartz timing"),  P("TWD45.5B"),P("n/a"), P("$463M"),   P("$525M"),   Pr("$0.21"), Pr("$0.28"),  Pr(_pe(4.16,0.213)), Pr(_pe(4.16,0.275)), P("USD; FY Dec")],
    [P("Rakon"), P("Hi-end quartz"), P("n/a"),     P("n/a"), P("n/a"),     P("n/a"),     Pr("n/a"),   Pr("n/a"),    Pr("n/a"), Pr("n/a"), P("No FactSet data")],
]
COMP_RISK_DATA = [
    [Pb("Segment"), Pb("Company Position"), Pb("Competitor(s)"), Pb("Risk Level")],
    [P("CED / data center"), P("Leader in MEMS; ~50%+ DC share (expert guess); in NVIDIA ref designs"), P("Epson, Microchip, TXN (BAW), Skyworks"), Pc("Med")],
    [P("TPD clocks"), P("Newly acquired; supply-constrained"), P("Skyworks, TXN, Microchip, ADI"), Pc("Med")],
    [P("MIC / Apple"), P("Incumbent on two modem chips"), P("Quartz (Murata/Epson/TXC), second MEMS source"), Pc("High")],
    [P("AIA"), P("Niche ruggedised MEMS"), P("Microchip, Rakon, Epson"), Pc("Low")],
]

# ── INJECT 9: End markets ─────────────────────────────────────────────────────
END_MARKETS = [
    {"name": "Communications, Enterprise &amp; Datacenter (CED)",
     "tam": "Part of the $11-12B timing TAM (mgmt); no segment TAM disclosed in sources reviewed.",
     "penetration": "CED $127.3M in 3Q26 (+202% y/y); expert estimate ~50%+ of DC MEMS-addressable sockets.",
     "trends": ["AI cluster scale-out lifts port counts and link speeds; tighter jitter specs favour MEMS.",
                "Co-packaged and near-packaged optics (CPO/NPO/XPO) add timing devices per port.",
                "Hyperscalers and NVIDIA qualify two sources (SiTime or Epson)."],
     "pricing": "Strong: SiTime ASPs ~$10-20 vs quartz ≤$1; GM rose to 70.7% with CED mix.",
     "barriers": "MEMS process IP, Bosch fab relationship, long qualification cycles.",
     "risks": "AI capex digestion; second-sourcing to Epson; customer inventory build (DSO 61)."},
    {"name": "Mobile, IoT &amp; Consumer (MIC)",
     "tam": "n/a in sources; consumer timing is the most price-competitive part of the TAM.",
     "penetration": "$49.5M in 3Q26; Apple ~14-15% of total revenue.",
     "trends": ["Apple dual-sourcing and pushing on price (TB 5/15/26).", "Low-power resonators in wearables and IoT."],
     "pricing": "Weak to moderate: Apple has pricing leverage; quartz alternatives are cheap.",
     "barriers": "Size and power advantages; qualification at Apple.",
     "risks": "Apple quartz alternative for one modem chip and a second MEMS vendor (Stifel NDR 11/12/26)."},
    {"name": "Automotive, Industrial &amp; Aerospace (AIA)",
     "tam": "n/a in sources.",
     "penetration": "$35.5M in 3Q26.",
     "trends": ["ADAS and EV electronics need vibration-resistant timing.", "Aerospace/defense ruggedised parts."],
     "pricing": "Good: reliability-driven sockets with long lives.",
     "barriers": "AEC-Q qualification, multi-year design cycles.",
     "risks": "Industrial cycle; auto inventory corrections."},
]

# ── INJECT 10: Valuation ──────────────────────────────────────────────────────
VALUATION_NARRATIVE = (
    "At $463.50 (pre-split) SiTime trades at 25.6x CY27E NG EPS of $18.14, 26.2x NTM, 10.4x CY27E EV/Sales and 24.3x CY27E EV/EBITDA (EV ~$15.0B "
    "incl. ~$1.0B net debt). The 1-, 3- and 5-year average NTM P/E of 63x, 93x and 88x are inflated by trough EPS in 2023-24, so the history mostly shows "
    "the multiple compressing as earnings arrive. On sales, the stock is ~10x NTM vs 19x/17x/15x 1-, 3- and 5-year averages (price/sales proxy). "
    "Brokers use 22-48x normalised or CY28 EPS ($475-800). Our internal scenarios are bear $300 (~16x CY28E), base $450 (~21x) and bull $670 (~31x). "
    "A premium to analog (TXN 25x FY2) is justified by ~59% FY27 growth and ~43% EBITDA margins, but the stock needs CY27 upside to re-rate."
)
MULT_DATA = [
    [Pb("Metric"), Pb("Current"), Pb("1yr Avg"), Pb("3yr Avg"), Pb("5yr Avg")],
    [P("NTM P/E"),             Pr("26.2x"), Pr("63.1x"), Pr("92.9x"), Pr("88.4x")],
    [P("EV/EBITDA (CY27E)"),   Pr("24.3x"), Pr("n/a"),   Pr("n/a"),   Pr("n/a")],
    [P("EV/Sales (NTM)*"),     Pr("10.8x"), Pr("19.3x"), Pr("17.0x"), Pr("15.0x")],
    [P("P/FCF"),               Pr("n/m"),   Pr("n/m"),   Pr("n/m"),   Pr("n/m")],
]
BROKER_PT_DATA = [
    [Pb("Broker"), Pb("Rating"), Pb("PT"), Pb("Methodology"), Pb("Key Assumptions"), Pb("Updated")],
    [P("Goldman Sachs"), Pc("Buy"), Pr("$800"), P("48x normalised EPS"), P("Normalised EPS $16.75; PT cut from $900"), Ps("11/5/26")],
    [P("Needham"), Pc("Buy"), Pr("$600"), P("30x CY28 NG EPS"), P("CY28 EPS $20; PT was $900 in Aug"), Ps("11/5/26")],
    [P("UBS"), Pc("Buy"), Pr("$475"), P("22x CY28E EPS"), P("CY28 EPS $21.66; 3-turn premium to peers; cut $750→$650→$475"), Ps("11/23/26")],
    [P("Barclays"), Pc("OW"), Pr("n/a"), P("n/a"), P("Upgraded to Overweight"), Ps("5/7/26")],
    [P("Seaport"), Pc("Buy"), Pr("n/a"), P("n/a"), P("Upgraded to Buy"), Ps("11/6/26")],
    [P("FactSet consensus"), Pc("13 Buy/OW"), Pr("$699"), P("Mean of 12 PTs"), P("Median $695; range $425-900; 7 cut, 1 raised"), Ps("12/2/26")],
]
HOLDER_BULLETS = [
    "Top 13F holders (9/30/26): Fidelity 14.2%, BlackRock 7.1%, Vanguard 8.0% combined, SSgA 2.8%, Whale Rock 2.5% (3.7% of its portfolio), Geode 1.8%, T. Rowe 1.7%. Q/Q changes not pulled (gap).",
    "Insiders: CEO Vashist holds ~346k shares (~1.1%), down from ~434k after ~76k sold in 12 months, incl. 12k outside a 10b5-1 plan (9/9/26). MegaChips (related party) sold 400k outside a plan (5/14/26), leaving 3.02M (~10%).",
    "46 insider sale transactions in 12 months; several non-plan sellers (Assaderaghi, Bonnot, Pangrazio and directors). No insider buying found.",
    "Short interest: not pulled (gap). Internal Long/Short screen (11/23/26) flagged SITM as a short idea on beat deceleration and insider selling.",
]
CATALYST_BULLETS = [
    "12/7/26: 3-for-1 split takes effect (record date 12/3); price ~$155 post-split.",
    "~Early Feb 2027: 4Q26 results vs $331-341M guide (cons ~$337M); first formal CY27 framework.",
    "~Feb/Mar 2027: Bosch MEMS supply agreement renewal (terms, pricing, capacity).",
    "2027: Apple modem socket decision; TPD wafer capacity additions; hyperscaler capex budgets.",
]

# ── INJECT 11: Bull / Bear ────────────────────────────────────────────────────
BULL_POINTS = [
    "Booked visibility: CY27 largely booked and backlog into CY28; largest accounts' 2027 forecasts up 2-5x (3Q26 call).",
    "Structural share gains: the only scaled MEMS timing vendor; higher link speeds and optics push sockets from quartz to MEMS.",
    "Platform: TPD adds clocks, so SiTime can sell the full timing tree per board; supply adds in 2027 unlock more revenue.",
    "Margins: NG GM 70.7% and op margin 43.4% at only ~$1.2B annualised revenue; operating leverage continues.",
    "Valuation: ~26x NTM P/E after a 44% drawdown, below its own history and the $699 mean PT.",
]
BEAR_POINTS = [
    "Beat deceleration: 3Q26 revenue beat only +2.1% vs a +7-12% run; stock -12% on the print.",
    "Apple: qualifying a quartz alternative and a second MEMS vendor on a 14-15%-of-revenue account.",
    "Supply concentration: Bosch is sole MEMS fab with the agreement up in early 2027; TPD wafers constrained.",
    "Quality of earnings: OCF -$6.6M in 3Q26, DSO 61, inventory $112M; $1.35B convert; heavy non-plan insider selling.",
    "Cycle risk: AI capex digestion would hit CED (43% of revenue) when margins and estimates are at highs; experts call AI a bubble and quartz 'good enough'.",
]
BULL_BEAR_SYNTHESIS = (
    "The variable that resolves the debate is whether CY27 revenue lands above $1.44B at ~70% GM. Backlog and supply constraints argue estimates are "
    "conservative; beat deceleration, Apple and Bosch argue they are full. With the stock near our $450 base case and 26x NTM P/E, risk/reward "
    "is modestly positive (+45% to bull vs -35% to bear). We would add on evidence of supply additions and a clean Bosch renewal."
)

# ── INJECT 12: Key questions + management ────────────────────────────────────
KEY_QUESTIONS = [
    ("How much of CY27 is booked, and at what GM?", "Separates backlog-driven visibility from optimism", "4Q26 call; mgmt meetings; backlog disclosure"),
    ("Apple modem socket: outcome and timing?", "14-15% of revenue; ASP precedent", "Mgmt commentary; teardowns; MIC trend"),
    ("Bosch renewal terms (~Feb/Mar 2027)?", "Sole MEMS fab; capacity and wafer cost", "8-K / 10-K; supplier commentary"),
    ("TPD wafer capacity additions in 2027?", "Caps revenue upside", "Capex, inventory, Renesas transition updates"),
    ("Is CED growth end-demand or channel fill?", "DSO 61 and distributor concentration (51%)", "Distributor inventory; Arrow commentary; OCF"),
    ("Why are insiders selling outside 10b5-1 plans?", "Signal on management's view of value", "Form 4s; InsiderScore; proxy"),
]
MGMT_CHANGES_BULLETS = [
    "No C-suite departures found in sources reviewed (FactSet roster 12/1/26). TPD integration added Renesas staff (scale not disclosed).",
    "Notable insider selling: CEO ~76k shares in 12 months (12k non-plan on 9/9/26); MegaChips 400k non-plan (5/14/26).",
    "Tenure, start dates and compensation not pulled; see the latest proxy (gap).",
]
MGMT_DATA = [
    [Pb("Name"), Pb("Title"), Pb("Tenure"), Pb("Start"), Pb("Prior Role"), Pb("Compensation")],
    [Pb("Rajesh Vashist"), P("Chairman, President &amp; CEO"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a (proxy)")],
    [Pb("Elizabeth Howe"), P("CFO &amp; EVP Finance"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a (proxy)")],
    [Pb("Piyush Sevalia"), P("Chief Business Officer"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a")],
    [Pb("Fariborz Assaderaghi"), P("EVP Engineering &amp; Ops"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a")],
    [Pb("Atul Shingal"), P("EVP Operations"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a")],
    [Pb("Lionel Bonnot"), P("EVP Worldwide Sales"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a")],
    [Pb("Markus Lutz"), P("CTO"), P("n/a"), Ps("n/a"), P("Co-founder"), P("n/a")],
    [Pb("Aaron Partridge"), P("Chief Scientist"), P("n/a"), Ps("n/a"), P("Co-founder"), P("n/a")],
    [Pb("Vincent Pangrazio"), P("Chief Legal Officer"), P("n/a"), Ps("n/a"), P("n/a"), P("n/a")],
]

# ── INJECT 13: Risks ──────────────────────────────────────────────────────────
RISK_DATA = [
    [Pb("Risk"), Pb("Description"), Pb("Severity"), Pb("Likelihood"), Pb("Mitigant")],
    [Pb("Apple share loss"), P("Quartz alternative for one modem chip; second MEMS source being sampled"), Pc("M"), Pc("H"), P("Apple falling as a share of revenue; CED growth offsets")],
    [Pb("Bosch supply"), P("Sole MEMS fab; agreement expires ~Feb/Mar 2027"), Pc("H"), Pc("L"), P("15+ year relationship; SiTime is a meaningful customer")],
    [Pb("AI capex digestion"), P("CED is 43% of revenue at peak growth"), Pc("H"), Pc("M"), P("Backlog into CY28; diversification via TPD/AIA")],
    [Pb("Margin normalisation"), P("GM 70.7% vs ~60% expert floor; pricing pressure from quartz and Apple"), Pc("M"), Pc("M"), P("Mix shift to CED; programmability premium")],
    [Pb("Working capital / channel"), P("OCF -$6.6M in 3Q26; DSO 61; inventory $112M; two distributors ~51% of revenue"), Pc("M"), Pc("M"), P("TPD integration timing; Renesas A/R $69.8M transitional")],
    [Pb("Insider selling"), P("Non-plan sales by CEO, officers, directors and MegaChips"), Pc("L"), Pc("H"), P("Partly 10b5-1; post-run diversification")],
    [Pb("Balance sheet"), P("$1.35B 0% convert due 2031; dilution risk"), Pc("L"), Pc("L"), P("0% coupon; rising FCF expected")],
    [Pb("Competitive"), P("TXN/Stathera, Microchip, Epson in DC sockets"), Pc("M"), Pc("L"), P("Experts see no credible near-term MEMS threat")],
]

# ── INJECT 14: Reading tracker ────────────────────────────────────────────────
READING_TRACKER = [
    ("Framework", "Notion initiation feedback page", "Not available — 404"),
    ("Framework", "Notion Research Context page", "Not available — 404"),
    ("Internal", "Notion: SITM Thesis - Revised (11/5/26, tenet 4 update 11/12)", "Read"),
    ("Internal", "Notion: SITM 3Q26 Earnings Review (11/4/26)", "Read"),
    ("Internal", "Notion: Long/Short Ideas (11/23/26)", "Read"),
    ("Filings", "10-K FY25 / 10-Q 3Q26", "Covered by Notion thesis (Quartr filings); not read directly"),
    ("Transcripts", "3Q26 earnings call", "Covered by Notion 3Q26 review (full Q&amp;A)"),
    ("Transcripts", "Prior-quarter calls (1Q26, 2Q26)", "Not read — time constraint"),
    ("Investor Day", "Analyst/investor day", "Not available — none found"),
    ("Estimates", "FactSet consensus, surprise, guidance history, NTM series", "Read"),
    ("Prices", "FactSet daily/weekly/monthly prices, shares outstanding", "Read"),
    ("Ownership", "FactSet 13F holders; insider transactions", "Read"),
    ("Management", "FactSet company people (roster)", "Read; tenure and compensation not pulled"),
    ("Sell-side", "AlphaSense GenSearch: GS, UBS, Needham, Barclays, Seaport, Stifel, Nomura", "Read (summaries)"),
    ("Expert calls", "Third Bridge: 8 found, 4 analysed (6/3, 5/18, 5/15/26, 12/10/25)", "Read"),
    ("Expert calls", "AlphaSense expert call, former SiTime VP (11/26/26)", "Read (summary)"),
    ("Visible Alpha", "VA segment/KPI consensus", "Not available — no VA UI; FactSet used"),
    ("Channel checks", "BWG, Cleveland Research", "Not available — 0 documents"),
    ("Peers", "Peer transcripts (Epson, TXC, MCHP)", "Not read"),
    ("Peers", "FactSet peer prices and estimates", "Read; Rakon not covered"),
    ("Positioning", "Short interest", "Not available — not pulled"),
    ("Alt data", "Canary, Insider Score", "Not used"),
    ("Browser", "Chrome / AlphaSense UI / IR site", "Not available — no browser in session"),
]

# =============================================================================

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

# ── NEW FIELDS: Products explained + Industry market share (added 2026-12-03) ──
PRODUCTS_PRIMER = (
    "Every electronic system needs a heartbeat: a part that ticks at a precise, steady rate so that "
    "processors, memory and network links all stay in step. For 70 years that part has been a sliver of "
    "quartz crystal that vibrates when electricity is applied (the same thing inside a quartz watch). "
    "SiTime makes the same heartbeat out of silicon: a microscopic vibrating structure (MEMS, micro-electro-"
    "mechanical system) paired with a control chip that corrects for heat and vibration. Silicon timing is "
    "smaller, tougher, programmable (one chip can be set to any frequency) and holds its rhythm better when "
    "temperatures swing, which matters in hot, fast AI servers and optical links where a tiny timing error "
    "(jitter) causes data errors. Since buying Renesas' timing business in July 2026, SiTime also sells "
    "clock ICs: chips that take one heartbeat and turn it into many clean, synchronised copies for every "
    "part of a server or switch."
)
PRODUCTS_DATA = [
    ["Product / family", "What it is", "What it does for the customer", "Where it ends up", "% of revenue", "Competing products / substitutes"],
    ["MEMS oscillators (differential, Super-TCXO, Elite/Epoch)",
     "A tiny silicon chip that ticks at an exact rate, like a quartz watch crystal but made of silicon",
     "Keeps processors, switches and optical links in step; lower jitter means faster, error-free data links",
     "AI servers, network switches, optical transceivers (800G/1.6T), telecom gear",
     "~43% (CED segment, 3Q26; RC maps CED to this family)",
     "Quartz oscillators (Epson, TXC, NDK, Kyocera); Microchip DSC MEMS"],
    ["Clock ICs (FemtoClock, VersaClock, jitter attenuators, network synchronizers; ex-Renesas TPD)",
     "A chip that takes one timing signal and makes many clean copies at the frequencies each part needs",
     "Distributes and cleans timing across a whole board or rack; synchronises networks to the nanosecond",
     "AI servers and racks, data-center networking, 5G/telecom, industrial",
     "~29% (TPD, 3Q26)",
     "Skyworks (ex-Silicon Labs timing), Texas Instruments, Microchip, Analog Devices"],
    ["Low-power MEMS resonators and oscillators",
     "The bare silicon 'tuning fork' (resonator) or a low-power oscillator, often packaged inside a customer's chip",
     "Keeps time in phones, wearables and IoT devices while using very little battery and board space",
     "Apple devices (incl. modem), wearables, hearables, IoT",
     "~17% (MIC segment, 3Q26)",
     "32 kHz quartz crystals; Apple qualifying a quartz alternative and a second MEMS source"],
    ["Ruggedised and precision oscillators (Endura, automotive grade)",
     "Oscillators built to survive shock, vibration and extreme temperatures",
     "Keeps timing accurate in cars, factories, aircraft and defence systems where quartz can crack or drift",
     "ADAS and car electronics, industrial automation, aerospace and defence",
     "~12% (AIA segment, 3Q26)",
     "Rakon, Microchip, quartz OCXO/TCXO makers (NDK, Epson)"],
]

MARKET_SHARE_DATA = [
    {"market": "Total timing market (resonators + oscillators + clock ICs)",
     "size": "$11-12B late 2026 (SiTime 10-Q, Nov-26; UBS conf. Dec-26) vs ~$8B c.2023 (Needham, Nov-24). Split: resonators ~$4B, oscillators ~$4B, clock ICs ~$3B (UBS, Dec-25)",
     "basis": "revenue",
     "source": "TXC investor conference Mar-24 (2022 vendor shares); SiTime filings; UBS Aug-25; Microchip expert call Mar-26; RC derived",
     "rows": [
        ["SiTime", "~10% (RC derived: 3Q26 revenue $298.7M x4 incl. TPD / $11.5B)", "~2% (RC derived: CY23 revenue $144M / ~$8B); &lt;5% per Needham Jun-24", "Gaining fast", "Renesas TPD acquisition (Jul-26) plus AI data-center MEMS ramp"],
        ["TXC", "n/a (no 2026 figure found)", "11.1% (2022, TXC Mar-24)", "Stable to gaining in AI optics", "20%+ share of AI optical-communication timing (Jefferies, Aug-26)"],
        ["Seiko Epson", "n/a", "9.5% (2022, TXC Mar-24)", "Stable; strong at the high end", "49% share of high-precision oscillators for AI servers/data centers (Nomura, Sep-26)"],
        ["NDK (Nihon Dempa Kogyo)", "n/a", "8.8% (2022, TXC Mar-24)", "Stable", "Quartz crystals and precision oscillators; telecom, auto"],
        ["Kyocera", "n/a", "7.8% (2022, TXC Mar-24)", "Stable", "High-volume quartz crystals for consumer and auto"],
        ["Microchip", "8-10% per Microchip expert (Mar-26) vs ~2-3% RC derived ($250-350M total timing incl. atomic clocks / $11.5B; UBS Aug-25)", "n/a", "Stable", "Sources conflict; expert figure likely includes atomic/system timing"],
        ["Others (Skyworks, TI, ADI, KDS, Murata, Rakon, Chinese quartz)", "remainder", "~63% (2022, implied)", "n/a", "Fragmented; no vendor-level 2026 data found"],
     ]},
    {"market": "MEMS timing (silicon oscillators and resonators)",
     "size": "~$1B (2024, UBS Aug-25); a small slice of the $11-12B timing market, which is still mostly quartz",
     "basis": "revenue",
     "source": "UBS initiation Aug-25; William Blair Jun-20; expert calls Mar-26",
     "rows": [
        ["SiTime", "85-90% (UBS, Aug-25)", "&gt;85% (William Blair Jun-20 put Microchip, the only meaningful rival, under 15%)", "Stable / dominant", "6th-7th generation MEMS plus compensation algorithms; 4B+ units shipped (Investor presentation Oct-26)"],
        ["Microchip (DSC / ex-Discera)", "10-15% (~$15-20M MEMS revenue, UBS Aug-25)", "&lt;15% (William Blair, Jun-20)", "Stable", "Earlier-generation MEMS; experts say performance trails SiTime"],
        ["Emerging (Stathera, others)", "~0%", "~0%", "Entering", "Experts see 2-3 years to technical parity (expert call, Mar-26)"],
     ]},
    {"market": "Clock ICs (clock generators, buffers, jitter attenuators, network synchronizers)",
     "size": "~$3B (UBS Aug-25 and Dec-25)",
     "basis": "revenue",
     "source": "SiTime 3Q26 results; UBS Aug-25; RC derived. No third-party vendor share table found",
     "rows": [
        ["SiTime (ex-Renesas TPD)", "~11% (RC derived: TPD $86.3M 3Q26 x4 / $3B)", "~0% (business then owned by Renesas)", "Gaining (acquired); supply-constrained to 2027", "Renesas/IDT was described as the clock leader; revenue inflection expected mid-2027 (Goldman, Sep-26)"],
        ["Skyworks (ex-Silicon Labs timing)", "n/a (timing not broken out)", "n/a", "Stable to gaining in AI", "1.6T networking and AI rack design wins (Skyworks, Nov-26)"],
        ["Texas Instruments", "n/a", "n/a", "Gaining per channel check", "Cited as share gainer across analog sockets incl. timing (channel check, Sep-26)"],
        ["Microchip", "~3-4% (RC derived: $100-120M component timing / $3B; includes some oscillators)", "n/a", "Stable", "Zarlink/Symmetricom heritage in network sync"],
        ["Analog Devices", "n/a", "n/a", "n/a", "Network synchronization and jitter cleaning"],
     ]},
]

MARKET_SHARE_NOTES = [
    "<b>MEMS is still a small slice of timing.</b> Quartz is about 90% of the $11-12B market; SiTime's long-run story is converting quartz sockets, not winning share inside MEMS, where it already holds 85-90% (UBS, Aug-25).",
    "<b>AI is where share is moving.</b> SiTime expects its share of 1.6T optical-module timing to double to ~80% (Goldman Communacopia, Sep-26), and 1.6T parts carry 20-30% higher ASPs (UBS, Mar-26). Quartz incumbents are also winning here: Epson ~49% of high-precision AI-server oscillators (Nomura, Sep-26), TXC 20%+ of AI optical timing (Jefferies, Aug-26).",
    "<b>The Renesas deal took SiTime from ~2% to ~10% of total timing overnight</b> (RC derived) and made it a top-two clock IC vendor alongside Skyworks, TI and Microchip.",
    "<b>Where SiTime is losing:</b> Apple is qualifying a quartz alternative and a second MEMS source for at least one socket (MIC, 14-15% of revenue).",
    "<b>Data conflicts to resolve:</b> (1) The $1B MEMS market (UBS) is inconsistent with SiTime's ~$330M pre-acquisition revenue at 85-90% share, so the $1B is likely addressable MEMS rather than actual sales. (2) Microchip's total timing share is 8-10% per its own expert but ~2-3% bottom-up. (3) Vendor shares for quartz are 2022 data; no 2025-26 tracker (Yole, TrendForce, Omdia) surfaced in AlphaSense.",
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
