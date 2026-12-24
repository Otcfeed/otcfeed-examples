"""Follow the live price of one pair and print each finished 1-minute candle.

    python stream_live.py po.EURUSD_otc

The live stream is part of the paid plans; a free key gets 403 here.
Each event is the state of the minute that is still forming (not single
ticks). When "time" changes, the previous minute is finished. The client
reconnects by itself; stop with Ctrl+C.
"""
import sys

from otcfeed import AuthError, OTCFeed, OTCFeedError, PlanError

symbol = sys.argv[1] if len(sys.argv) > 1 else "EURUSD_otc"
client = OTCFeed()
last = None

try:
    for tick in client.stream(symbol):
        if last and tick["time"] != last["time"]:
            print("closed candle:", last["time"], last["open"], last["high"], last["low"], last["close"])
        print("  forming", tick["time"], "price", tick["close"], "payout", tick.get("payout"))
        last = tick
except PlanError as e:
    raise SystemExit(f"The live stream needs a paid plan ({e}). See https://otcfeed.com/pricing")
except AuthError as e:
    raise SystemExit(f"Check OTCFEED_API_KEY ({e})")
except OTCFeedError as e:
    raise SystemExit(f"OTCFeed error: {e}")
except KeyboardInterrupt:
    pass
