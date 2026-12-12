#!/usr/bin/env python3
"""Tech Daily data payload: split it out of index.html into data/p<N>.txt files, and read it back.

Why (Bobby, 2026-12-08): the artifact caps one page at 16 MiB, and the page with its data embedded had reached
16.6 MB. The page now keeps only a small manifest in <script id="data">; the big tabs ship beside it as plain-text
parts that an inline loader (LOADER below, placed right after the data block) fetches before the page code runs and
merges back into the same <script id="data"> element, so the page code (JSON.parse of #data) is unchanged.

  externalize(payload, out_dir) -> inline dict   writes out_dir/data/p0.txt … and returns the manifest payload
  read_payload(html_text, parts_dir)            the full payload of a built or live page (parts read from parts_dir)

CLI:  python3 -I payload.py dump <page.html> <parts_dir> <out.json>   (full payload of a page, for checks)
"""
import hashlib
import json
import re
import sys
from pathlib import Path

PART_BYTES = 3_000_000          # each part stays under the 4 MB that one artifact read_file call returns
SMALL_KEY_BYTES = 50_000        # keys smaller than this stay inline
INLINE_KEYS = ("since", "built_at")
DATA_RE = re.compile(r'<script id="data"[^>]*>(.*?)</script>', re.S)

LOADER = (
    "<script>/* data loader v1 */(function(){var el=document.getElementById('data');if(!el)return;"
    "try{var d=JSON.parse(el.textContent),x=d.__ext;if(!x)return;var s='';"
    "for(var i=0;i<x.parts.length;i++){var r=new XMLHttpRequest();"
    "r.open('GET',x.parts[i]+'?v='+encodeURIComponent(x.stamp),false);r.send(null);"
    "if(r.status!==200&&r.status!==0)throw new Error(x.parts[i]+' returned '+r.status);s+=r.responseText;}"
    "if(s.length!==x.bytes)throw new Error('data parts are '+s.length+' bytes, expected '+x.bytes);"
    "var e=JSON.parse(s);for(var k in e)d[k]=e[k];delete d.__ext;el.textContent=JSON.stringify(d);}"
    "catch(err){console.error('Tech Daily data loader',err);var b=document.createElement('div');"
    "b.style.cssText='background:#b3261e;color:#fff;padding:10px 14px;font:14px system-ui,sans-serif';"
    "b.textContent='Tech Daily data did not load ('+err.message+'). Reload the page.';"
    "(document.body||document.documentElement).insertBefore(b,(document.body||document.documentElement).firstChild);}"
    "})();</script>"
)


def externalize(payload, out_dir):
    """Move every key over SMALL_KEY_BYTES into data/p<N>.txt under out_dir; return the inline manifest payload."""
    out_dir = Path(out_dir)
    inline, ext = {}, {}
    for k, v in payload.items():
        size = len(json.dumps(v, ensure_ascii=False).encode())
        (inline if k in INLINE_KEYS or size < SMALL_KEY_BYTES else ext)[k] = v
    if not ext:
        return inline
    blob = json.dumps(ext, ensure_ascii=True, separators=(",", ":"))  # ASCII, so byte and character counts agree
    d = out_dir / "data"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("p*.txt"):
        old.unlink()
    parts = []
    for n, i in enumerate(range(0, len(blob), PART_BYTES)):
        (d / f"p{n}.txt").write_text(blob[i:i + PART_BYTES], encoding="ascii")
        parts.append(f"data/p{n}.txt")
    inline["__ext"] = {"v": 1, "parts": parts, "keys": sorted(ext), "bytes": len(blob),
                       "stamp": hashlib.sha256(blob.encode()).hexdigest()[:16]}
    return inline


def read_payload(html_text, parts_dir=None):
    """Full payload of a page. A page with a manifest needs its parts in parts_dir (as data/pN.txt or pN.txt)."""
    m = DATA_RE.search(html_text)
    if not m:
        return {}
    d = json.loads(m.group(1).replace("<\\/", "</"))
    x = d.pop("__ext", None)
    if not x:
        return d
    if not parts_dir:
        raise SystemExit("payload: this page keeps its data in %s; give the folder holding them" % ", ".join(x["parts"]))
    parts_dir, s = Path(parts_dir), ""
    for p in x["parts"]:
        f = next((c for c in (parts_dir / p, parts_dir / Path(p).name) if c.exists()), None)
        if not f:
            raise SystemExit(f"payload: missing {p} in {parts_dir}; download every data/p*.txt of the page first")
        s += f.read_text(encoding="ascii")
    if len(s) != x["bytes"]:
        raise SystemExit(f"payload: parts are {len(s):,} bytes, manifest says {x['bytes']:,}; re-download them")
    d.update(json.loads(s))
    return d


def payload_bytes(html_text):
    """Size of the page's data: inline block plus its external parts (per the manifest)."""
    m = DATA_RE.search(html_text)
    if not m:
        return 0
    try:
        x = json.loads(m.group(1).replace("<\\/", "</")).get("__ext") or {}
    except Exception:
        x = {}
    return len(m.group(1)) + int(x.get("bytes") or 0)


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "dump":
        p = read_payload(Path(sys.argv[2]).read_text(encoding="utf-8"), sys.argv[3])
        Path(sys.argv[4]).write_text(json.dumps(p, ensure_ascii=False))
        print(f"wrote {sys.argv[4]}: {len(p)} keys, {len(p.get('bobby') or [])} reviews")
    else:
        raise SystemExit(__doc__)
