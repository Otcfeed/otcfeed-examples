"""Quickstart: health, symbols and the latest candles of one pair.

    pip install otcfeed
    export OTCFEED_API_KEY=otcf_your_key      # free key: https://otcfeed.com/signup
    python quickstart.py
"""
from datetime import datetime, timezone

from otcfeed import OTCFeed, OTCFeedError

client = OTCFeed()                  # reads OTCFEED_API_KEY

try:
    health = client.health()        # works without a key
    print("delay of the data feed:", health["lag_seconds"], "seconds")

    symbols = client.symbols()["symbols"]
    print(len(symbols), "symbols, for example:", ", ".join(s["symbol"] for s in symbols[:5]))

    candles = client.candles("EURUSD_otc", tf="1m", limit=5)
    for c in candles:
        when = datetime.fromtimestamp(c["time"], tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        print(when, "UTC  open", c["open"], "high", c["high"], "low", c["low"], "close", c["close"])
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")
