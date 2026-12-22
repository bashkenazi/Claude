#!/usr/bin/env python3
"""Load idea-board rows into Supabase through the REST API (the idea tables allow API writes).

  SUPABASE_URL=https://<ref>.supabase.co SUPABASE_KEY=<publishable key> \
    load_rest.py --out OUT --as-of 2026-12-22 [--tables idea_triggers,idea_board,idea_universe]

For each table: deletes the rows for the date, inserts OUT/rows_<table>.json in chunks, then checks the row count.
The key comes from the environment and is never written to disk.
"""
import argparse
import json
import os
import urllib.error
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--as-of', required=True)
ap.add_argument('--tables', default='idea_triggers,idea_board')
a = ap.parse_args()
URL, KEY = os.environ['SUPABASE_URL'].rstrip('/'), os.environ['SUPABASE_KEY']


def call(method, path, body=None, prefer=None):
    h = {'apikey': KEY, 'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'}
    if prefer:
        h['Prefer'] = prefer
    req = urllib.request.Request(f'{URL}/rest/v1/{path}', method=method, headers=h,
                                 data=None if body is None else json.dumps(body, default=float).encode())
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.headers.get('Content-Range'), r.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f'{method} {path}: HTTP {e.code} {e.read()[:500]!r}')


for t in a.tables.split(','):
    rows = json.load(open(os.path.join(a.out, f'rows_{t}.json')))
    call('DELETE', f'{t}?as_of=eq.{a.as_of}', prefer='return=minimal')
    for i in range(0, len(rows), 200):
        call('POST', t, rows[i:i + 200], prefer='return=minimal')
    _, rng, _ = call('HEAD', f'{t}?as_of=eq.{a.as_of}&select=*', prefer='count=exact')
    n = int((rng or '*/0').split('/')[-1])
    print(f'{t}: wrote {len(rows)}, table has {n} for {a.as_of}', '' if n == len(rows) else ' <-- MISMATCH')
