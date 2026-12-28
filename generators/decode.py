"""Reassemble the two largest generators from their compressed source parts.

texlib.py and gen_bedrock.py are stored as gzip+base64 parts (*_src.b64.NNN)
so every file stays small. Run this once after cloning, before the generators:

    python generators/decode.py
"""
import glob
import gzip
import base64
import os
import re

here = os.path.dirname(__file__)
groups = {}
for p in glob.glob(os.path.join(here, "*_src.b64*")):
    m = re.match(r"(.+)_src\.b64(?:\.(\d+))?$", os.path.basename(p))
    if not m:
        continue
    base, part = m.group(1), m.group(2) or "000"
    groups.setdefault(base, []).append((part, p))
for base, parts in groups.items():
    parts.sort()
    b64 = "".join(open(p).read().strip() for _, p in parts)
    raw = gzip.decompress(base64.b64decode(b64))
    out = os.path.join(here, base + ".py")
    with open(out, "wb") as f:
        f.write(raw)
    print("decoded", out, len(raw), "bytes")
