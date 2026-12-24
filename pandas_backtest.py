"""Backtest a simple rule on 1-minute candles and compare it with the break-even win rate.

    pip install otcfeed pandas
    python pandas_backtest.py po.EURUSD_otc 3

The rule is only an illustration: RSI(14) below 30 = CALL, above 70 = PUT,
1-minute expiry. Entry is the close of the signal candle, the result is the
close of the next candle. A tie counts as a loss. Signals next to a gap in the
data are skipped.

This is a research example, not trading advice. Past results do not guarantee
future results, and a result from a few dozen trades is mostly chance.
"""
import sys
import time

from otcfeed import OTCFeed, OTCFeedError, to_dataframe

symbol = sys.argv[1] if len(sys.argv) > 1 else "EURUSD_otc"
days = float(sys.argv[2]) if len(sys.argv) > 2 else 3     # free: 3 days, Starter: 30, Pro: 365
PAYOUT = 80                                               # percent paid on a win; set your own

client = OTCFeed()
end = int(time.time())
try:
    df = to_dataframe(client.iter_history(symbol, end - int(days * 86400), end, "1m"))
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")
if df.empty:
    raise SystemExit("no candles for this symbol and period")
print(len(df), "candles from", df.index[0], "to", df.index[-1])

delta = df["close"].diff()
gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
df["rsi"] = 100 - 100 / (1 + gain / loss)

df["next_close"] = df["close"].shift(-1)
no_gap = df["time"].shift(-1) == df["time"] + 60          # the next row really is the next minute
calls = df[no_gap & (df["rsi"] < 30)]
puts = df[no_gap & (df["rsi"] > 70)]

wins = int((calls["next_close"] > calls["close"]).sum() + (puts["next_close"] < puts["close"]).sum())
trades = len(calls) + len(puts)
if trades == 0:
    raise SystemExit("the rule gave no signals in this period")

win_rate = 100 * wins / trades
break_even = 100 * 100 / (100 + PAYOUT)                   # 100 / (100 + payout), in percent
print(f"{trades} trades, {wins} wins, win rate {win_rate:.1f}%")
print(f"break-even win rate at a {PAYOUT}% payout: {break_even:.1f}%")
print("the rule is", "above" if win_rate > break_even else "not above", "break-even in this sample")
if trades < 300:
    print("note: fewer than 300 trades; treat the number as noise, not as evidence")
