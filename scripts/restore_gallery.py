#!/usr/bin/env python3
"""Download the live gallery pages that are intentionally not stored in this repo.

Surge replaces the whole project directory, so these files must be present
before deploy. Abort if a download is not the expected large HTML page.
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
BASE = "https://bitmap-gallery.surge.sh"
FILES = {
    "index.html": 50_000_000,
    "cz.html": 50_000_000,
}


def fetch(name: str) -> bytes:
    req = urllib.request.Request(f"{BASE}/{name}", headers={"User-Agent": "bitmap-gallery-updater"})
    with urllib.request.urlopen(req, timeout=120) as r:
        if r.status != 200:
            raise SystemExit(f"{name}: HTTP {r.status}")
        return r.read()


def main():
    for name, minimum in FILES.items():
        data = fetch(name)
        if len(data) < minimum:
            raise SystemExit(f"{name}: downloaded {len(data)} bytes, refusing to deploy")
        head = data[:200].lstrip().lower()
        if not (head.startswith(b"<!doctype") or head.startswith(b"<html")):
            raise SystemExit(f"{name}: downloaded content is not HTML, refusing to deploy")
        (SITE / name).write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        print(f"restored {name} {len(data)} bytes sha256={digest}")


if __name__ == "__main__":
    main()
