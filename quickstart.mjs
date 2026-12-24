// Quickstart: health, symbols and the latest candles of one pair.
//
//   npm install github:otcfeed/otcfeed-js
//   export OTCFEED_API_KEY=otcf_your_key      # free key: https://otcfeed.com/signup
//   node quickstart.mjs
import { OTCFeed, OTCFeedError } from "otcfeed";

const client = new OTCFeed();          // reads OTCFEED_API_KEY

try {
  const health = await client.health();              // works without a key
  console.log("delay of the data feed:", health.lag_seconds, "seconds");

  const { symbols } = await client.symbols();
  console.log(symbols.length, "symbols, for example:", symbols.slice(0, 5).map((s) => s.symbol).join(", "));

  const candles = await client.candles("EURUSD_otc", { tf: "1m", limit: 5 });
  for (const c of candles) {
    const when = new Date(c.time * 1000).toISOString().slice(0, 16).replace("T", " ");
    console.log(when, "UTC  open", c.open, "high", c.high, "low", c.low, "close", c.close);
  }
} catch (e) {
  if (!(e instanceof OTCFeedError)) throw e;
  console.error("OTCFeed error:", e.message);
  process.exit(1);
}
