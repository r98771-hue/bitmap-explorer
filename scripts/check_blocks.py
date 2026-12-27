#!/usr/bin/env python3
"""Validate site/blocks.bin against site/blocks.json. Exit non-zero if invalid."""
import json
import struct
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
REC = 16
raw = (SITE / "blocks.bin").read_bytes()
man = json.loads((SITE / "blocks.json").read_text())
if len(raw) % REC:
    raise SystemExit("blocks.bin length is not a multiple of 16")
n = len(raw) // REC
if man.get("recordBytes") != REC:
    raise SystemExit("recordBytes mismatch")
if man.get("lastHeight") != n - 1:
    raise SystemExit(f"lastHeight {man.get('lastHeight')} != {n - 1}")
missing = 0
for h in range(n):
    ts = struct.unpack_from("<I", raw, h * REC)[0]
    if ts == 0:
        missing += 1
if missing:
    raise SystemExit(f"missing records: {missing}")
if man.get("missing") not in (0, None):
    raise SystemExit(f"manifest missing={man.get('missing')}")
print(json.dumps({"lastHeight": man["lastHeight"], "missing": missing, "bytes": len(raw), "updated": man.get("updated")}))
