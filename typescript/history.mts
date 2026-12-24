// TypeScript: download history with typed candles, stop with Ctrl-C.
//   npm install github:otcfeed/otcfeed-js && npx tsx history.mts
// The file ends in .mts so that Node treats it as an ES module (top-level await) without a "type": "module" package.json.
import { writeFileSync } from "node:fs";
import { OTCFeed, DailyLimitError, PlanError, findMissing, type Candle } from "otcfeed";

const feed = new OTCFeed({ validate: true });
const stop = new AbortController();
process.on("SIGINT", () => stop.abort());

const start = new Date(Date.now() - 3 * 86_400_000);        // 3 days: what a Free key can read
const candles: Candle[] = [];
try {
  for await (const c of feed.iterHistory("EURUSD_otc", start, { signal: stop.signal })) candles.push(c);
} catch (e) {
  if (e instanceof DailyLimitError) console.error("Daily quota used up; it resets at 00:00 UTC.");
  else if (e instanceof PlanError) console.error("Not in your plan:", e.apiMessage);
  else if (!stop.signal.aborted) throw e;
}
writeFileSync("EURUSD_otc.json", JSON.stringify(candles));
console.log(candles.length, "candles;", findMissing(candles).length, "minutes missing;", feed.rateLimit.remainingDay ?? "no daily limit", "requests left today");
