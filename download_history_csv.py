"""Download the 1-minute history of one pair to a CSV file.

    python download_history_csv.py po.EURUSD_otc 3

Arguments: SYMBOL (default EURUSD_otc) and DAYS (default 3). A free key has
the last 3 days; Starter 30 days; Pro 365 days. One request returns up to
5000 candles, so 3 days of 1-minute candles is a single request.
The same from the command line:  python -m otcfeed download po.EURUSD_otc --days 3 --out file.csv
"""
import csv
import sys
import time

from otcfeed import OTCFeed, OTCFeedError

symbol = sys.argv[1] if len(sys.argv) > 1 else "EURUSD_otc"
days = float(sys.argv[2]) if len(sys.argv) > 2 else 3
out = symbol + "_1m.csv"

client = OTCFeed()
end = int(time.time())
start = end - int(days * 86400)

try:
    with open(out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time_utc", "open", "high", "low", "close"])
        count = 0
        for c in client.iter_history(symbol, start, end, "1m"):
            writer.writerow([c["time"], c["open"], c["high"], c["low"], c["close"]])
            count += 1
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")

print(count, "candles saved to", out)
print("time_utc is the start of the minute in Unix seconds (UTC). Minutes without data are absent.")
