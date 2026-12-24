// Discord: post to a channel webhook when a symbol stops being LIVE or comes back.
//   OTCFEED_API_KEY=otcf_... DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/... node discord_alert.mjs
// The Discord address is a secret too: keep it in the environment.
// One request per check. The default is one check a minute (paid plans); with a Free key (50 requests a day) set CHECK_SECONDS=1800.
import { OTCFeed, DailyLimitError, OTCFeedError } from "otcfeed";

const feed = new OTCFeed();
const hook = process.env.DISCORD_WEBHOOK_URL;
if (!hook) throw new Error("Set DISCORD_WEBHOOK_URL");
const SYMBOLS = ["EURUSD_otc", "po.EURUSD_otc"];
const every = Math.max(5, Number(process.env.CHECK_SECONDS) || 60) * 1000;
const state = new Map();
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

while (true) {
  let wait = every;
  try {
    const { symbols } = await feed.symbols();
    for (const s of symbols) {
      if (!SYMBOLS.includes(s.symbol)) continue;
      const before = state.get(s.symbol);
      if (before && before !== s.status) {
        const sent = await fetch(hook, { method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ content: `${s.symbol}: ${before} → ${s.status}` }) });
        if (!sent.ok) { console.error("Discord answered", sent.status); continue; }   // keep the old state: try again at the next check
      }
      state.set(s.symbol, s.status);
    }
  } catch (e) {
    if (e instanceof DailyLimitError) { console.error("daily quota used up; waiting an hour"); wait = 3_600_000; }
    else if (e instanceof OTCFeedError || e instanceof TypeError) console.error("skipped one check:", e.message);
    else throw e;
  }
  await sleep(wait);
}
