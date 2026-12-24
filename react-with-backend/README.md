# React with a secure backend

A React page must not hold the OTCFeed key: everything in a browser bundle can be read by every visitor,
and OTCFeed refuses browser calls from other websites. The pattern is:

```
browser (React)  ──►  your server (Express, Next.js, …)  ──►  OTCFeed
                 no key                              key from the environment
```

1. Start `../express/server.mjs` (it has `/api/candles` and `/api/live`).
2. Use `PriceTicker.jsx` in your React app. In development, point your dev server's proxy at `http://localhost:3000`.

**Needs:** candles and the stream of one symbol (the stream is part of the paid plans). Works with the API as it is today.

**Test status (24 December 2026): really run.** The component was bundled, opened in a browser behind the Express example, showed the price of two
symbols and followed the live updates. The bundle holds no key and no OTCFeed address. Run against the API code on one computer, not against otcfeed.com.
