// Follow the live price of one pair and print each finished 1-minute candle.
//
//   node stream.mjs po.EURUSD_otc
//
// The live stream is part of the paid plans; a free key gets 403 here.
// Each event is the state of the minute that is still forming (not single ticks).
// The client reconnects by itself; stop with Ctrl+C.
import { AuthError, OTCFeed, OTCFeedError, PlanError } from "otcfeed";

const symbol = process.argv[2] || "EURUSD_otc";
const client = new OTCFeed();
let last = null;

try {
  for await (const tick of client.stream(symbol)) {
    if (last && tick.time !== last.time) {
      console.log("closed candle:", last.time, last.open, last.high, last.low, last.close);
    }
    console.log("  forming", tick.time, "price", tick.close, "payout", tick.payout);
    last = tick;
  }
} catch (e) {
  if (e instanceof PlanError) console.error(`The live stream needs a paid plan (${e.message}). See https://otcfeed.com/pricing`);
  else if (e instanceof AuthError) console.error(`Check OTCFEED_API_KEY (${e.message})`);
  else if (e instanceof OTCFeedError) console.error("OTCFeed error:", e.message);
  else throw e;
  process.exit(1);
}
