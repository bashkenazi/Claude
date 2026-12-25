#!/usr/bin/env python3
"""Print a meeting or conference package: for each company in alphabetical order, its Quarterly Review
(quarterly-review's qr_model document) and then its question list (meeting-prep's questions document).

Export the documents first with ArtifactData list (or get) and out_dir, which writes
<out_dir>/qr_model/<ID>.json and <out_dir>/questions/<ID>.json, then:

  python3 build_package.py --data <out_dir> --out <work>/Package.pdf --title "UBS Global Technology & AI Conference" \
      [--tickers AMD NVDA ...] [--qr-dir DIR] [--questions-dir DIR] [--qr-scripts DIR] [--footer "SRS · UBS package"]

--tickers defaults to every ticker that has a questions document. A ticker with no QR document prints its questions
only (and is listed in the cover table); one with no questions document prints its QR only.
--qr-scripts is the quarterly-review skill's scripts folder (it holds qr_pdf.py); by default the script looks for
a sibling quarterly-review/scripts folder next to this skill, then the QR_SCRIPTS environment variable.
Dropped questions are left out; asked or answered questions print their answer under the question.
"""
import argparse, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_qr_scripts(arg):
    cands = [arg, os.path.join(HERE, "..", "..", "quarterly-review", "scripts"), os.environ.get("QR_SCRIPTS")]
    for c in cands:
        if c and os.path.exists(os.path.join(c, "qr_pdf.py")):
            return os.path.abspath(c)
    sys.exit("qr_pdf.py not found: pass --qr-scripts <quarterly-review skill>/scripts")


ap = argparse.ArgumentParser()
ap.add_argument("--data", help="ArtifactData out_dir holding qr_model/ and questions/")
ap.add_argument("--qr-dir")
ap.add_argument("--questions-dir")
ap.add_argument("--tickers", nargs="*")
ap.add_argument("--out", required=True)
ap.add_argument("--title", default="Meeting package")
ap.add_argument("--subtitle", default="For each company (alphabetical): the Quarterly Review, then the question list with key debates, sections, Key questions first, and what the company has said before each question. (Poojan) / (Bobby) mark questions copied from the team's call notes.")
ap.add_argument("--footer", default="SRS · Meeting package · Internal")
ap.add_argument("--qr-scripts")
a = ap.parse_args()
QD = a.qr_dir or (os.path.join(a.data, "qr_model") if a.data else None)
QS = a.questions_dir or (os.path.join(a.data, "questions") if a.data else None)
if not QS:
    sys.exit("pass --data or --questions-dir")
sys.path.insert(0, find_qr_scripts(a.qr_scripts))
from qr_pdf import company, esc, NAVY, BAND, GREY  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import letter, landscape  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak, KeepTogether, CondPageBreak  # noqa: E402

W = landscape(letter)[0] - 36
H1 = ParagraphStyle('H1', fontName='Helvetica-Bold', fontSize=16, textColor=NAVY, leading=20)
H2 = ParagraphStyle('H2', fontName='Helvetica-Bold', fontSize=12, textColor=colors.white, leading=15)
SEC = ParagraphStyle('SEC', fontName='Helvetica-Bold', fontSize=10.5, textColor=NAVY, spaceBefore=7, spaceAfter=2, leading=13)
SUB = ParagraphStyle('SUB', fontName='Helvetica-Bold', fontSize=8.5, textColor=colors.HexColor('#233FBF'), spaceBefore=4, spaceAfter=1, leading=11)
BODY = ParagraphStyle('B', fontName='Helvetica', fontSize=8.4, leading=10.6)
SAID = ParagraphStyle('SA', parent=BODY, fontSize=7.8, leading=9.8, textColor=colors.HexColor('#333333'), backColor=colors.HexColor('#F2F4F8'), borderPadding=(2, 4, 2, 4), leftIndent=14, spaceBefore=5, spaceAfter=3)
Q = ParagraphStyle('Q', parent=BODY, fontName='Helvetica-Bold', fontSize=8.8, leading=11, leftIndent=14, firstLineIndent=-14, spaceBefore=1)
META = ParagraphStyle('M', fontName='Helvetica-Oblique', fontSize=8, textColor=GREY, leading=10)


def bar(t):
    x = Table([[Paragraph(t, H2)]], colWidths=[W])
    x.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), NAVY), ('LEFTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
    return x


def src_tag(s):
    s = s or ''
    if 'Poojan' in s:
        return " <font size=7 color='#888888'>(Poojan)</font>"
    if 'Bobby call notes' in s or 'BA Master' in s:
        return " <font size=7 color='#888888'>(Bobby)</font>"
    return ''


def questions(d):
    out = [bar(f"{esc(d['ticker'])} — {esc(d.get('name', ''))} · Questions"), Spacer(1, 3)]
    if d.get('meeting'):
        out.append(Paragraph('Meeting: ' + esc(d['meeting']), META))
    deb = d.get('debates') or []
    if deb:
        out.append(Paragraph('Key debates and drivers', SEC))
        rows = [[Paragraph('<b>Debate</b>', BODY), Paragraph('<b>Numbers</b>', BODY), Paragraph('<b>Why it matters</b>', BODY)]] + \
               [[Paragraph('<b>%s</b>' % esc(x['title']), BODY), Paragraph(esc(x.get('numbers', '')), BODY), Paragraph(esc(x.get('why', '')), BODY)] for x in deb]
        t = Table(rows, colWidths=[1.6 * 72, 5.6 * 72, 3.0 * 72], repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BAND), ('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#C8D0DC')), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
        out.append(t)
    if d.get('flow'):
        out += [Spacer(1, 3), Paragraph('<b>Flow:</b> ' + esc(d['flow']), META)]
    if d.get('push'):
        out.append(Paragraph('<b>Push on:</b> ' + esc(d['push']), META))
    items = [i for i in d.get('items', []) if i.get('status', 'open') != 'dropped']
    order = [s['name'] for s in d.get('sections', [])]
    for i in items:
        s = i.get('section') or 'Other'
        if s not in order:
            order.append(s)
    n = 0
    for sn in order:
        sec = [i for i in items if (i.get('section') or 'Other') == sn]
        if not sec:
            continue
        sd = next((s for s in d.get('sections', []) if s['name'] == sn), {})
        subs = list(dict.fromkeys(list(sd.get('subs', [])) + [i['sub'] for i in sec if i.get('sub')]))
        out.append(CondPageBreak(60))
        out.append(Paragraph(esc(sn) + (f" <font size=8 color='#666666'>· {esc(sd['note'])}</font>" if sd.get('note') else ''), SEC))
        groups = [('', [i for i in sec if not i.get('sub')])] + [(sb, [i for i in sec if i.get('sub') == sb]) for sb in subs]
        for sb, xs in groups:
            if not xs:
                continue
            if sb:
                out.append(Paragraph(esc(sb).upper(), SUB))
            for i in sorted(xs, key=lambda x: 0 if x.get('key') else 1):
                n += 1
                tag = (f"<font color='#B7791F'>[Key]</font> " if i.get('key') else '') + (f"[{esc(i['tag'])}] " if i.get('tag') else '')
                blk = [Paragraph(f"{n}. {tag}{esc(i['q'])}{src_tag(i.get('source'))}", Q)]
                if i.get('said'):
                    blk.append(Paragraph('<b>Said:</b> ' + esc(i['said']), SAID))
                if i.get('answer') and i.get('status') in ('asked', 'answered'):
                    blk.append(Paragraph('<b>Answer:</b> ' + esc(i['answer']), SAID))
                blk.append(Spacer(1, 4))
                out.append(KeepTogether(blk))
    return out, n


def load_dir(d):
    out = {}
    if d and os.path.isdir(d):
        for p in glob.glob(os.path.join(d, '*.json')):
            doc = json.load(open(p))
            doc = doc.get('data', doc) if isinstance(doc, dict) and 'data' in doc and 'ticker' not in doc else doc
            out[os.path.splitext(os.path.basename(p))[0].upper()] = doc
    return out


QDOCS, RDOCS = load_dir(QS), load_dir(QD)
norm = lambda t: ''.join(c if c.isalnum() else '_' for c in t.upper())
tickers = sorted({norm(t) for t in (a.tickers or QDOCS.keys())})
missing = [t for t in tickers if t not in QDOCS and t not in RDOCS]
if missing:
    print('no QR or questions document for:', ', '.join(missing), file=sys.stderr)
tickers = [t for t in tickers if t not in missing]
if not tickers:
    sys.exit('nothing to print')

doc = SimpleDocTemplate(a.out, pagesize=landscape(letter), leftMargin=18, rightMargin=18, topMargin=18, bottomMargin=22, title=a.title, author='SRS')
s = [Paragraph(esc(a.title) + ' · Quarterly Review + Questions', H1),
     Paragraph(esc(a.subtitle), ParagraphStyle('s', fontName='Helvetica', fontSize=9, leading=12)), Spacer(1, 8)]
toc = [['Ticker', 'Company', 'Meeting', 'QR last reported', 'Questions (open)']]
for t in tickers:
    qd, rd = QDOCS.get(t, {}), RDOCS.get(t, {})
    toc.append([t, qd.get('name') or rd.get('name', ''), qd.get('meeting', ''), rd.get('last_reported', 'no QR'),
                str(sum(1 for i in qd.get('items', []) if i.get('status', 'open') == 'open')) if qd else 'no list'])
tt = Table([[Paragraph(esc(str(c)), BODY) for c in r] for r in toc], colWidths=[50, 150, 330, 90, 90])
tt.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BAND), ('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#C8D0DC'))]))
s.append(tt)
tot = 0
for t in tickers:
    if t in RDOCS:
        s += [PageBreak()] + company(RDOCS[t])
    if t in QDOCS:
        qs, n = questions(QDOCS[t])
        tot += n
        s += [PageBreak()] + qs


def foot(c, dd):
    c.saveState(); c.setFont('Helvetica', 7); c.setFillColor(colors.grey)
    c.drawString(18, 10, a.footer); c.drawRightString(landscape(letter)[0] - 18, 10, f'Page {dd.page}'); c.restoreState()


doc.build(s, onFirstPage=foot, onLaterPages=foot)
print(a.out, f'{len(tickers)} companies, {tot} questions')
