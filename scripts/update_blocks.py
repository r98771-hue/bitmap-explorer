#!/usr/bin/env python3
"""Append Bitcoin blocks newer than site/blocks.bin from mempool.space.

Never alters existing records. On any fetch error or missing height, exits
non-zero and leaves the existing files untouched.
"""
import datetime
import json
import os
import struct
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
BIN = SITE / "blocks.bin"
MAN = SITE / "blocks.json"
API = "https://mempool.space/api"
REC = 16

dry = "--dry-run" in sys.argv


def get(url, js=True):
    err = None
    for i in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "bitmap-gallery-updater"})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = r.read()
                return json.loads(d) if js else d.decode().strip()
        except Exception as e:
            err = e
            time.sleep(2 * (i + 1))
    raise SystemExit(f"fetch failed {url}: {err}")


def main():
    old = BIN.read_bytes()
    if len(old) % REC != 0:
        raise SystemExit("blocks.bin length is not a multiple of record size; aborting")
    n = len(old) // REC
    start = n
    man = json.loads(MAN.read_text())
    if man.get("recordBytes") != REC:
        raise SystemExit("manifest recordBytes mismatch; aborting")
    if man.get("lastHeight") != n - 1:
        raise SystemExit("manifest/bin mismatch; aborting")
    tip = int(get(f"{API}/blocks/tip/height", False))
    end = tip
    print(f"file has 0..{n-1} ({n} blocks, {len(old)} B); chain tip {tip}; will add {start}..{end} ({max(0, end - start + 1)} blocks)")
    if end < start:
        print("nothing to add")
        return
    recs = {}
    top = end
    while top >= start:
        batch = get(f"{API}/v1/blocks/{top}")
        if not isinstance(batch, list):
            raise SystemExit("unexpected API response; aborting, nothing written")
        for b in batch:
            h = b["height"]
            if start <= h <= end:
                fee = (b.get("extras") or {}).get("medianFee")
                recs[h] = struct.pack(
                    "<IIIf",
                    int(b["timestamp"]),
                    int(b["tx_count"]),
                    int(b["size"]),
                    float("nan") if fee is None else float(fee),
                )
        top -= 15
        time.sleep(0.4)
    missing = [h for h in range(start, end + 1) if h not in recs]
    if missing:
        raise SystemExit(f"missing heights {missing[:10]}, aborting, nothing written")
    new = b"".join(recs[h] for h in range(start, end + 1))
    out = old + new
    if out[: len(old)] != old:
        raise SystemExit("existing records would change; aborting")
    if len(out) != (end + 1) * REC:
        raise SystemExit("unexpected output length; aborting")
    print(f"new file 0..{end} ({end + 1} blocks, {len(out)} B, +{len(new)} B)")
    if dry:
        print("dry run: nothing written")
        return
    tmp = BIN.with_suffix(".bin.tmp")
    tmp.write_bytes(out)
    os.replace(tmp, BIN)
    man["lastHeight"] = end
    man["missing"] = 0
    man["updated"] = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
    MAN.write_text(json.dumps(man, ensure_ascii=False) + "\n")
    print("written")


if __name__ == "__main__":
    main()
