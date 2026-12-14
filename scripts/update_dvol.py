#!/usr/bin/env python3
"""Keep data/dvol/ in sync with Deribit's BTC DVOL index (hourly closes).

Source: Deribit public API, public/get_volatility_index_data (no key needed).
Output: one small JSON file per UTC year plus a manifest, so closed years never
change and a daily run only rewrites the current year's file.

Shard format (btc_dvol_1h_YYYY.json):
  {"t0": <ms, first hour in file>, "step": 3600000, "c": [close, close, null, ...]}
  c[i] is the DVOL close of the hourly bar that STARTS at t0 + i*step;
  null marks an hour Deribit did not publish. Only completed bars are stored.

Standard library only. Run: python scripts/update_dvol.py [--full]
"""
import json
import math
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

API = "https://www.deribit.com/api/v2/public/get_volatility_index_data"
HOUR = 3_600_000
OUT_DIR = os.environ.get("DVOL_DIR", os.path.join(os.path.dirname(__file__), "..", "data", "dvol"))
OVERLAP_HOURS = 48  # re-fetch the last two days so late revisions are picked up
USER_AGENT = "btc-options-sandbox-data/1.0"


def year_of(ts):
    return datetime.fromtimestamp(ts / 1000, tz=timezone.utc).year


def fetch_range(start, end):
    """All hourly bars with start <= ts <= end. The API pages backwards."""
    out = {}
    cursor = end
    for _ in range(200):  # hard stop; a full backfill needs ~51 pages
        url = f"{API}?currency=BTC&resolution=3600&start_timestamp={start}&end_timestamp={cursor}"
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    payload = json.load(r)
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt * 2)
        result = payload.get("result") or {}
        rows = result.get("data") or []
        for row in rows:
            ts, close = int(row[0]), float(row[4])
            if start <= ts <= end and math.isfinite(close) and 1 < close < 500:
                out[ts] = round(close, 2)
        nxt = result.get("continuation")
        if not rows or not nxt or nxt >= cursor or nxt < start:
            break
        cursor = int(nxt)
        time.sleep(0.25)  # stay far below Deribit's public rate limits
    return out


def load_existing():
    bars = {}
    if not os.path.isdir(OUT_DIR):
        return bars
    for name in sorted(os.listdir(OUT_DIR)):
        if not (name.startswith("btc_dvol_1h_") and name.endswith(".json")):
            continue
        with open(os.path.join(OUT_DIR, name)) as f:
            shard = json.load(f)
        t0, step = shard["t0"], shard["step"]
        for i, v in enumerate(shard["c"]):
            if v is not None:
                bars[t0 + i * step] = v
    return bars


def write_if_changed(path, text):
    old = None
    if os.path.exists(path):
        with open(path) as f:
            old = f.read()
    if old == text:
        return False
    with open(path, "w") as f:
        f.write(text)
    return True


def main():
    full = "--full" in sys.argv
    now = int(time.time() * 1000)
    last_complete = (now // HOUR) * HOUR - HOUR  # bar [t, t+1h) is complete once t+1h <= now

    bars = {} if full else load_existing()
    start = 0 if not bars else max(bars) - OVERLAP_HOURS * HOUR
    fresh = fetch_range(start, last_complete)
    if not fresh and not bars:
        sys.exit("Deribit returned no DVOL data; nothing written.")
    bars.update(fresh)

    os.makedirs(OUT_DIR, exist_ok=True)
    by_year = {}
    for ts in sorted(bars):
        by_year.setdefault(year_of(ts), []).append(ts)

    changed = []
    for year, stamps in by_year.items():
        t0 = stamps[0]
        n = (stamps[-1] - t0) // HOUR + 1
        closes = [bars.get(t0 + i * HOUR) for i in range(n)]
        text = json.dumps({"t0": t0, "step": HOUR, "c": closes}, separators=(",", ":"))
        name = f"btc_dvol_1h_{year}.json"
        if write_if_changed(os.path.join(OUT_DIR, name), text + "\n"):
            changed.append(name)

    stamps = sorted(bars)
    manifest = {
        "source": "Deribit DVOL (BTC), public/get_volatility_index_data, hourly close",
        "attribution": "DVOL data: Deribit",
        "units": "annualized implied volatility, percent",
        "years": sorted(by_year),
        "first": stamps[0],
        "last": stamps[-1],
        "bars": len(stamps),
    }
    if write_if_changed(os.path.join(OUT_DIR, "manifest.json"), json.dumps(manifest, indent=1) + "\n"):
        changed.append("manifest.json")

    last = datetime.fromtimestamp(stamps[-1] / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
    print(f"DVOL bars: {len(stamps)} · last completed bar {last} UTC · changed: {', '.join(changed) or 'none'}")


if __name__ == "__main__":
    main()
