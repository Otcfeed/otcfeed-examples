"""Telegram: a message to your own chat when the RSI of a closed 5-minute candle leaves 30-70 (--low / --high).
Uses your own bot (from @BotFather). Keys come from the environment, never from the code:
    OTCFEED_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
One request every 5 minutes = 288 a day (paid plan); for a Free key use --every 1800.
Needs the indicator endpoints (part of the developer-platform release).
--once makes a single check and stops. TELEGRAM_API_URL is only for a self-hosted Bot API server or a test.
"""
import argparse
import json
import os
import time
import urllib.request

from otcfeed import DailyLimitError, OTCFeed, OTCFeedError

parser = argparse.ArgumentParser()
parser.add_argument("--symbol", default="EURUSD_otc")
parser.add_argument("--every", type=int, default=300, help="seconds between checks")
parser.add_argument("--low", type=float, default=30)
parser.add_argument("--high", type=float, default=70)
parser.add_argument("--once", action="store_true", help="check one time and stop")
args = parser.parse_args()

feed = OTCFeed()
token, chat = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
api = os.environ.get("TELEGRAM_API_URL", "https://api.telegram.org").rstrip("/")


def tell(text: str) -> None:
    body = json.dumps({"chat_id": chat, "text": text}).encode()
    request = urllib.request.Request(f"{api}/bot{token}/sendMessage", body, {"Content-Type": "application/json"})
    urllib.request.urlopen(request, timeout=15).read()


last_candle = None
while True:
    try:
        answer = feed.indicator(args.symbol, "rsi", tf="5m", latest=True, raw=True)
        value = (answer["latest"] or {}).get("rsi")
        if value is not None and answer["last_closed"] != last_candle and not args.low <= value <= args.high:
            last_candle = answer["last_closed"]             # one message per candle
            tell(f"{args.symbol}: RSI(14) on 5m is {value:.1f}. Data, not advice.")
    except DailyLimitError:
        print("daily quota used up; waiting for 00:00 UTC")
        time.sleep(3600)
    except OTCFeedError as e:
        print("skipped one check:", e)
    except OSError as e:                                    # Telegram could not be reached; the token is never printed
        last_candle = None
        print("the message was not sent:", type(e).__name__)
    if args.once:
        break
    time.sleep(args.every)
