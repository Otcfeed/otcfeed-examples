"""Plot a candlestick chart of the latest candles.

    pip install otcfeed matplotlib
    python plot_chart.py po.EURUSD_otc 5m 120

Arguments: SYMBOL (default EURUSD_otc), TF (default 1m), COUNT (default 120).
Saves chart.png; add --show to open a window as well.
"""
import sys
from datetime import datetime, timezone

import matplotlib
if "--show" not in sys.argv:
    matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from otcfeed import TIMEFRAMES, OTCFeed, OTCFeedError

args = [a for a in sys.argv[1:] if not a.startswith("--")]
symbol = args[0] if len(args) > 0 else "EURUSD_otc"
tf = args[1] if len(args) > 1 else "1m"
count = int(args[2]) if len(args) > 2 else 120

try:
    candles = OTCFeed().candles(symbol, tf=tf, limit=count)
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")
if not candles:
    raise SystemExit("no candles for this symbol")

width = TIMEFRAMES[tf] / 86400 * 0.7                      # candle body width in days
fig, ax = plt.subplots(figsize=(11, 5))
for c in candles:
    x = mdates.date2num(datetime.fromtimestamp(c["time"], tz=timezone.utc))
    color = "#1a9850" if c["close"] >= c["open"] else "#d73027"
    ax.vlines(x, c["low"], c["high"], color=color, linewidth=1)
    ax.bar(x, abs(c["close"] - c["open"]) or 1e-9, width, bottom=min(c["open"], c["close"]), color=color)
ax.xaxis_date(tz=timezone.utc)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M", tz=timezone.utc))
ax.set_title(f"{symbol}  {tf}  (UTC)")
ax.grid(alpha=0.25)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig("chart.png", dpi=130)
print("saved chart.png with", len(candles), "candles")
if "--show" in sys.argv:
    plt.show()
