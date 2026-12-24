"""Async Python: indicators for many symbols at once, then a live stream of all of them.
    pip install "otcfeed[async]"

Needs the developer-platform release: the batch request uses the indicator endpoints, and the
stream of many symbols on one connection is not switched on yet. Until then the script says so and stops.
"""
import asyncio

from otcfeed import ApiError, AsyncOTCFeed, PlanError

SYMBOLS = ["EURUSD_otc", "po.EURUSD_otc", "fx.EURUSD"]


async def main() -> None:
    async with AsyncOTCFeed() as feed:                      # reads OTCFEED_API_KEY
        try:
            # one request for all symbols and both indicators
            batch = await feed.indicator_batch(SYMBOLS, ["rsi", {"id": "ema", "params": {"length": 50}}], tf="5m")
            for item in batch["symbols"]:
                print(item["symbol"], [r["latest"] for r in item["results"]])
            print("requests left this minute:", feed.rate_limit["remaining"])
            async for event in feed.stream_many(SYMBOLS, backfill=True):
                if event["event"] == "price":
                    print(event["symbol"], event["close"])
                elif event["event"] == "gap":               # the connection was away for whole minutes
                    print("missed", event["symbol"], event["from"], "to", event["to"])
        except PlanError:
            print("The live stream needs a paid plan.")
        except ApiError as e:
            if e.status != 404:
                raise
            print("This part of the API is not switched on for this server yet.")


asyncio.run(main())
