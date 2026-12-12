"""Shared helpers for quarterly review builders: read a parsed model sheet (parse_sheet.py output)
and Visible Alpha pulls into period-keyed series, then lay them out on the review's columns.

Period keys: ('Q', fiscal_year, quarter) and ('FY', fiscal_year)."""
import json, re

def num(s):
    """Displayed or stored cell text -> float (percent -> fraction), else None."""
    if s is None:
        return None
    s = str(s).strip().replace('≈', '')
    if not s or s in ('-', 'NA', 'NM') or s.startswith('#'):
        return None
    neg = s.startswith('(') and s.endswith(')')
    s = s.strip('()').replace('$', '').replace(',', '').strip()
    pct = s.endswith('%')
    s = s.rstrip('%')
    try:
        v = float(s)
    except ValueError:
        return None
    if pct:
        v /= 100
    return -v if neg else v

def col_letter(i):
    s = ''
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

class Sheet:
    """A parsed model sheet. period_row holds labels like '2027 Q3' / '2026 A' / '2027 E'."""
    def __init__(self, path, period_row):
        d = json.load(open(path))
        self.rows = {int(k): v for k, v in d['rows'].items()}
        self.stored = d.get('stored', {})
        self.keys = {}
        for i, lab in enumerate(self.rows[period_row]):
            m = re.fullmatch(r'(\d{4}) Q([1-4])', lab or '')
            if m:
                self.keys[i] = ('Q', int(m.group(1)), int(m.group(2)))
                continue
            m = re.fullmatch(r'(\d{4}) [AE]', lab or '')
            if m:
                self.keys[i] = ('FY', int(m.group(1)))

    def cell(self, r, i):
        ref = f'{col_letter(i)}{r}'
        if ref in self.stored:
            v = num(self.stored[ref])
            if v is not None:
                return v
        row = self.rows.get(r, [])
        return num(row[i]) if i < len(row) else None

    def text(self, r, i):
        row = self.rows.get(r, [])
        return row[i] if i < len(row) else ''

    def series(self, r):
        return {k: self.cell(r, i) for i, k in self.keys.items() if self.cell(r, i) is not None}

    def text_series(self, r):
        return {k: self.text(r, i) for i, k in self.keys.items() if self.text(r, i)}

    def label(self, r):
        return ' '.join(x for x in self.rows.get(r, [])[:4] if x)

    def find(self, pattern, after=0):
        rx = re.compile(pattern, re.I)
        for r in sorted(self.rows):
            if r > after and rx.search(self.label(r)):
                return r
        raise KeyError(pattern)

def va_series(va, name, which='a', key_fn=None):
    """which: 'a' reported, 'c' consensus. key_fn maps VA period label -> period key."""
    out = {}
    d = va.get(name)
    if not d:
        return out
    for per, rec in d.get('QTR', {}).items():
        k = key_fn('QTR', per)
        if k and rec.get(which) is not None:
            out[k] = rec[which]
    for per, rec in d.get('FY', {}).items():
        k = key_fn('FY', per)
        if k and rec.get(which) is not None:
            out[k] = rec[which]
    return out

def prior(k, n=4):
    if k[0] == 'FY':
        return ('FY', k[1] - 1)
    y, q = k[1], k[2] - n
    while q < 1:
        q += 4; y -= 1
    return ('Q', y, q)

def yoy(s, base=None):
    base = base or s
    return {k: v / base[prior(k)] - 1 for k, v in s.items()
            if base.get(prior(k)) not in (None, 0) and base[prior(k)] > 0}

def qoq(s):
    return {k: v / s[prior(k, 1)] - 1 for k, v in s.items()
            if k[0] == 'Q' and s.get(prior(k, 1)) not in (None, 0) and s[prior(k, 1)] > 0}

def diff(a, b):
    return {k: a[k] - b[k] for k in a if k in b}

def ratio(a, b):
    return {k: a[k] / b[k] for k in a if b.get(k)}

def scale(s, f):
    return {k: v * f for k, v in s.items()}

def merge(*ss):
    out = {}
    for s in ss:
        for k, v in s.items():
            out.setdefault(k, v)
    return out

def chg(s):
    """level change vs prior quarter (net adds)."""
    return {k: v - s[prior(k, 1)] for k, v in s.items() if k[0] == 'Q' and prior(k, 1) in s}

class Layout:
    def __init__(self, quarters, years, last_actual_q, last_actual_fy, fq_label, month_label):
        self.keys = [('Q',) + q for q in quarters] + [('FY', y) for y in years]
        self.cols = []
        for k in self.keys:
            est = (k > last_actual_q) if k[0] == 'Q' else (k[1] > last_actual_fy)
            if k[0] == 'Q':
                self.cols.append({'label': fq_label(k[1], k[2]) + ('E' if est else 'A'), 'sub': month_label(k),
                                  'est': est, 'fy': False, 'year_start': k[2] == 1})
            else:
                self.cols.append({'label': f'FY{k[1] % 100:02d}' + ('E' if est else 'A'), 'sub': month_label(k),
                                  'est': est, 'fy': True})
        self.last_actual_q = last_actual_q
        self.last_actual_fy = last_actual_fy

    def is_est(self, k):
        if k[0] == 'Q':
            return k > self.last_actual_q
        return k[1] > self.last_actual_fy

    def vals(self, s, only=None):
        """only: 'act' -> actual columns only, 'est' -> estimate columns only, 'q' -> quarters only."""
        out = []
        for k, c in zip(self.keys, self.cols):
            if only == 'act' and c['est'] or only == 'est' and not c['est'] or only == 'q' and c['fy']:
                out.append(None)
            else:
                out.append(s.get(k))
        return out

    def act_then(self, act, est):
        """actual values in actual columns, `est` series in estimate columns."""
        return [est.get(k) if c['est'] else act.get(k) for k, c in zip(self.keys, self.cols)]

def row(label, values, fmt='m', style='sub', indent=None, cons_est=False, note=None):
    r = {'label': label, 'values': values, 'fmt': fmt, 'style': style}
    if indent is not None:
        r['indent'] = indent
    if cons_est:
        r['cons_est'] = True
    if note:
        r['note'] = note
    return r

def comment(label, text, indent=0):
    return {'label': label, 'text': text, 'style': 'comment', 'indent': indent}
