// React component: live price through YOUR backend (see ../express/server.mjs). No OTCFeed key here.
import { useEffect, useState } from "react";

export default function PriceTicker({ symbol = "EURUSD_otc" }) {
  const [price, setPrice] = useState(null);
  useEffect(() => {
    let live;
    fetch(`/api/candles?symbol=${encodeURIComponent(symbol)}`).then((r) => r.json()).then((c) => Array.isArray(c) && c.length && setPrice(c.at(-1).close));
    live = new EventSource("/api/live");                    // EventSource is fine here: it talks to your own server
    live.onmessage = (e) => { const d = JSON.parse(e.data); if (d.symbol === symbol) setPrice(d.close); };
    return () => live.close();
  }, [symbol]);
  return <span>{symbol}: {price ?? "…"}</span>;
}
