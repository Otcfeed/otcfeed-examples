"""Check how current the symbols are and find missing minutes in a candle range.

    python data_quality.py po.EURUSD_otc

Part 1 uses "status" and "updated" from /v1/symbols to list symbols that are
not LIVE. Part 2 downloads the last 6 hours of 1-minute candles of one symbol
and lists the minutes that have no candle. A missing minute means "no data"
(for example the pair was closed); the API never fills such minutes in.
Two requests in total.
"""
import sys
import time
from collections import Counter
from datetime import datetime, timezone

from otcfeed import OTCFeed, OTCFeedError, find_missing

symbol = sys.argv[1] if len(sys.argv) > 1 else "EURUSD_otc"
HOURS = 6
client = OTCFeed()


def utc(t):
    return datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


try:
    data = client.symbols()
    candles = client.candles(symbol, tf="1m", limit=HOURS * 60)
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")

# ---- part 1: status of every symbol
checked = data["checked"]
print("status worked out at", utc(checked), "UTC")
print("by status:", dict(Counter(s["status"] for s in data["symbols"])))
for wanted in ("STALE", "CLOSED", "UNKNOWN", "DELAYED"):
    rows = [s for s in data["symbols"] if s["status"] == wanted]
    if not rows:
        continue
    print(f"\n{wanted} ({len(rows)}):")
    for s in rows:
        age = "no update yet" if s["updated"] is None else f"last update {int(checked - s['updated'])} s ago"
        print(f"  {s['symbol']:26} {age}")

# ---- part 2: missing minutes of one symbol
print(f"\n{symbol}: {len(candles)} one-minute candles")
if candles:
    # A free key gets data 15 minutes delayed, so measure up to the last candle, not up to now.
    missing = find_missing(candles, "1m")
    span = (candles[-1]["time"] - candles[0]["time"]) // 60 + 1
    print(f"from {utc(candles[0]['time'])} to {utc(candles[-1]['time'])} UTC: "
          f"{len(missing)} of {span} minutes have no candle")
    run_start = prev = None
    for t in missing + [None]:                     # print the gaps as ranges
        if run_start is not None and (t is None or t != prev + 60):
            print(f"  gap {utc(run_start)} to {utc(prev + 60)} ({(prev - run_start) // 60 + 1} min)")
            run_start = None
        if t is not None and run_start is None:
            run_start = t
        prev = t
    incomplete = [c for c in candles if not c.get("complete", True)]
    print(len(incomplete), "candles are marked complete=false")
    print("newest candle is", int(time.time()) - candles[-1]["time"], "s old")
