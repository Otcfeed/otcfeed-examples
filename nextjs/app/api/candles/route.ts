// Next.js (App Router) server route: the browser calls /api/candles, this code calls OTCFeed.
// The key stays on the server (OTCFEED_API_KEY in .env.local, without the NEXT_PUBLIC_ prefix).
import { NextResponse } from "next/server";
import { OTCFeed, ApiError, type Candle, type Timeframe } from "otcfeed";

const ALLOWED = new Set(["EURUSD_otc", "po.EURUSD_otc", "fx.EURUSD"]);   // your visitors choose only from your list
const TF = new Set(["1m", "5m", "15m", "1h"]);
const KEEP_MS = 30_000;                         // one OTCFeed request per symbol and timeframe every 30 s, however many visitors
const cache = new Map<string, { at: number; candles: Candle[] }>();     // per server process; use a shared store if you run many instances

let feed: OTCFeed | undefined;                  // made on the first request, so a build without the key does not fail

export async function GET(request: Request) {
  const q = new URL(request.url).searchParams;
  const symbol = q.get("symbol") ?? "EURUSD_otc";
  const tf = q.get("tf") ?? "5m";
  if (!ALLOWED.has(symbol) || !TF.has(tf)) return NextResponse.json({ error: "unknown symbol or timeframe" }, { status: 400 });
  const key = symbol + "|" + tf;
  const hit = cache.get(key);
  if (hit && Date.now() - hit.at < KEEP_MS) return NextResponse.json({ symbol, tf, candles: hit.candles });
  try {
    feed ??= new OTCFeed();                     // reads process.env.OTCFEED_API_KEY
    const candles = await feed.candles(symbol, { tf: tf as Timeframe, limit: 200 });
    cache.set(key, { at: Date.now(), candles });
    return NextResponse.json({ symbol, tf, candles });
  } catch (e) {
    if (hit) return NextResponse.json({ symbol, tf, candles: hit.candles });       // an older answer is better than none
    const status = e instanceof ApiError && e.status === 429 ? 503 : 502;          // never pass our key's errors through in detail
    return NextResponse.json({ error: "market data is not available right now" }, { status });
  }
}
