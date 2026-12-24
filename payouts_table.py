"""Table of the current payouts, highest first.

    python payouts_table.py pocketoption 85

Arguments: BROKER (quotex or pocketoption, default: both) and MIN_PAYOUT
(default 0). One request; works with a free key. Only the current payout is
available, there is no payout history. The payout in your own account can
differ (other expiry times or account levels), so check before you trade.
"""
import sys

from otcfeed import OTCFeed, OTCFeedError

broker = sys.argv[1] if len(sys.argv) > 1 else None
min_payout = float(sys.argv[2]) if len(sys.argv) > 2 else 0

try:
    symbols = OTCFeed().symbols()["symbols"]
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")

rows = []
for s in symbols:
    p = s.get("payout")
    if not p or not p["active"] or p["value"] < min_payout:
        continue                                   # no payout, or closed for trading
    if broker and s["broker"] != broker:
        continue
    rows.append((p["value"], s["symbol"], s["name"], s["status"], 100 * 100 / (100 + p["value"])))

print(f"{'payout':>6}  {'break-even':>10}  {'symbol':26} {'status':8} name")
for value, symbol, name, status, break_even in sorted(rows, reverse=True):
    print(f"{value:>5}%  {break_even:>9.1f}%  {symbol:26} {status:8} {name}")
print(len(rows), "pairs open for trading")
print("break-even = win rate needed to break even at that payout: 100 / (100 + payout)")
