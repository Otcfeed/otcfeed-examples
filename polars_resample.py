"""Polars: 1-minute history into a Polars DataFrame, resampled to 15-minute candles.

    pip install otcfeed polars
    python polars_resample.py po.EURUSD_otc 3

Arguments: SYMBOL (default EURUSD_otc) and DAYS (default 3; a Free key has the last 3 days).
Three days of 1-minute candles are one request. Minutes without data are absent,
so a 15-minute row can be built from fewer than 15 minutes: the "minutes" column says how many.
"""
import sys
import time

import polars as pl

from otcfeed import OTCFeed, OTCFeedError, to_polars

symbol = sys.argv[1] if len(sys.argv) > 1 else "EURUSD_otc"
days = float(sys.argv[2]) if len(sys.argv) > 2 else 3

client = OTCFeed()                                          # reads OTCFEED_API_KEY
end = int(time.time())
try:
    df = to_polars(client.iter_history(symbol, end - int(days * 86400), end, "1m"))
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")
if df.is_empty():
    raise SystemExit("no candles for this symbol and period")
df = df.filter(pl.col("complete"))                          # leave out the minute that is still forming
print(df.height, "one-minute candles; columns:", ", ".join(f"{name} ({kind})" for name, kind in df.schema.items()))

bars = (
    df.group_by_dynamic("datetime", every="15m")
    .agg(
        pl.col("open").first(),
        pl.col("high").max(),
        pl.col("low").min(),
        pl.col("close").last(),
        pl.len().alias("minutes"),
    )
    .sort("datetime")
)
print(bars.height, "candles of 15 minutes;", bars.filter(pl.col("minutes") < 15).height, "of them have missing minutes")
print(bars.tail(5))
