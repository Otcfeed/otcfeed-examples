"use client";
// The page talks only to our own /api/candles route. It never sees the OTCFeed key.
import { useEffect, useState } from "react";

type Candle = { time: number; open: number; high: number; low: number; close: number };

export default function Page() {
  const [candles, setCandles] = useState<Candle[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    const load = () => fetch("/api/candles?symbol=EURUSD_otc&tf=5m").then((r) => r.json())
      .then((d) => (d.error ? setError(d.error) : (setError(""), setCandles(d.candles)))).catch(() => setError("network problem"));
    load();
    const timer = setInterval(load, 30_000);
    return () => clearInterval(timer);
  }, []);
  const last = candles.at(-1);
  return <main><h1>EUR/USD (OTC)</h1>{error ? <p>{error}</p> : <p>{last ? `Last close ${last.close}` : "Loading…"}</p>}</main>;
}
