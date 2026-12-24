// Express: a small backend that gives your own front end candles and a live price.
//   npm install express github:otcfeed/otcfeed-js
//   OTCFEED_API_KEY=otcf_... node server.mjs
// The key is read from the environment and is used only on this server; no route sends it to a browser.
import express from "express";
import { OTCFeed, ApiError } from "otcfeed";

const feed = new OTCFeed();
const app = express();
const SYMBOLS = ["EURUSD_otc", "po.EURUSD_otc"];           // what your users may see
const TIMEFRAMES = ["1m", "5m", "15m", "1h"];
const cache = new Map();                                    // symbol|tf -> { at, candles }

app.get("/api/candles", async (req, res) => {
  const symbol = String(req.query.symbol ?? SYMBOLS[0]);
  const tf = String(req.query.tf ?? "1m");
  if (!SYMBOLS.includes(symbol)) return res.status(400).json({ error: "unknown symbol" });
  if (!TIMEFRAMES.includes(tf)) return res.status(400).json({ error: "unknown timeframe" });
  const key = symbol + "|" + tf;
  const hit = cache.get(key);
  if (hit && Date.now() - hit.at < 15_000) return res.json(hit.candles);
  try {
    const candles = await feed.candles(symbol, { tf, limit: 300 });
    cache.set(key, { at: Date.now(), candles });
    res.json(candles);
  } catch (e) {
    if (hit) return res.json(hit.candles);                  // an older answer is better than none
    res.status(e instanceof ApiError && e.status === 400 ? 400 : 502).json({ error: "market data is not available right now" });
  }
});

// One OTCFeed stream per symbol for all of your visitors (paid plans). Each browser gets server-sent events from YOUR server.
const clients = new Set();
app.get("/api/live", (req, res) => {
  res.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-store" });
  clients.add(res);
  req.on("close", () => clients.delete(res));
});
for (const symbol of SYMBOLS) {
  (async () => {
    try {
      for await (const tick of feed.stream(symbol)) {
        const line = `data: ${JSON.stringify({ symbol, time: tick.time, close: tick.close })}\n\n`;
        for (const res of clients) res.write(line);
      }
    } catch (e) {
      console.error(symbol, "live stream stopped:", e.message);   // for example a Free key: the stream needs a paid plan
    }
  })();
}

const port = Number(process.env.PORT) || 3000;
app.listen(port, process.env.HOST, () => console.log(`http://localhost:${port}/api/candles?symbol=EURUSD_otc`));
