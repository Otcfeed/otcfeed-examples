# Express

`server.mjs` gives your own pages two routes:

- `GET /api/candles?symbol=EURUSD_otc&tf=1m`: candles, kept for 15 seconds, only for the symbols and timeframes you list.
- `GET /api/live`: server-sent events with the live price of your symbols. It opens one OTCFeed stream per symbol for all of your visitors.

```
npm install express github:otcfeed/otcfeed-js
OTCFEED_API_KEY=otcf_your_key node server.mjs          # PORT (default 3000) and HOST are optional
```

**Needs:** candles work with every key. `/api/live` uses the stream of one symbol, which is part of the paid plans; with a Free key the server
writes one line per symbol and keeps serving candles. Works with the API as it is today.

**Test status (24 December 2026): really run.** The server was started, both routes were called, wrong symbols and timeframes got 400,
and the key was searched for in every answer, header, stream line and log line: it is not there. Also run with a Free test key.
Run against the API code on one computer, not against otcfeed.com.
