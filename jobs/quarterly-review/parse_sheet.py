"""Parse one sheet of a workbook as returned by the Microsoft 365 connector's read_resource
(tab-separated rows, "[N empty rows]" markers, a Formulas block, then "## Stored values").
Returns {row_number: [cell values by column index]} plus stored (unrounded) values by cell ref.
Usage: python3 parse_sheet.py <text file> <sheet name> <out.json>"""
import json, re, sys

def col_idx(ref):
    n = 0
    for ch in ref:
        n = n * 26 + (ord(ch) - 64)
    return n - 1

def parse(path, sheet):
    lines = open(path, encoding='utf-8').read().split('\n')
    start = next(i for i, l in enumerate(lines) if l.startswith('## Sheet: ' + sheet))
    m = re.search(r'\(([A-Z]+)(\d+):([A-Z]+)(\d+)\)', lines[start])
    row = int(m.group(2))
    rows = {}
    i = start + 1
    while i < len(lines) and not lines[i].startswith('Formulas:') and not lines[i].startswith('## '):
        l = lines[i]
        e = re.fullmatch(r'\[(\d+) empty rows?\]', l.strip())
        if e:
            row += int(e.group(1))
        else:
            rows[row] = [c.strip() for c in l.split('\t')]
            row += 1
        i += 1
    stored = {}
    try:
        s = next(k for k, l in enumerate(lines) if l.strip() == f'Sheet {sheet}:' or l.strip() == f'Sheet {sheet} :')
        for l in lines[s + 1:]:
            mm = re.match(r'([A-Z]+)(\d+): (.*)$', l)
            if not mm:
                if l.startswith('Sheet ') or l.startswith('## '):
                    break
                continue
            stored[f'{mm.group(1)}{mm.group(2)}'] = mm.group(3).strip()
    except StopIteration:
        pass
    return rows, stored

if __name__ == '__main__':
    rows, stored = parse(sys.argv[1], sys.argv[2])
    json.dump({'rows': {str(k): v for k, v in rows.items()}, 'stored': stored}, open(sys.argv[3], 'w'))
    print(len(rows), 'rows', len(stored), 'stored values')
