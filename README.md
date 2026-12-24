# Examples

All examples read the key from the `OTCFEED_API_KEY` environment variable
(free key: <https://otcfeed.com/signup>). A free key allows 50 requests a day;
each example says how many requests it makes or keeps the number small.

Install the packages with `pip install otcfeed` or `npm install github:otcfeed/otcfeed-js`.

| File | What it does | Needs |
| --- | --- | --- |
| `quickstart.py` | Health, symbols and the latest candles | `otcfeed` |
| `download_history_csv.py` | Saves 1-minute history to CSV | `otcfeed` |
| `pandas_backtest.py` | A simple rule against the break-even win rate `100/(100+payout)` | `otcfeed`, `pandas` |
| `polars_resample.py` | History into Polars, resampled to 15-minute candles | `otcfeed`, `polars` |
| `plot_chart.py` | Candlestick chart saved as `chart.png` | `otcfeed`, `matplotlib` |
| `stream_live.py` | Live price and finished candles of one symbol (paid plans) | `otcfeed` |
| `data_quality.py` | Symbols that are not LIVE, and missing minutes in a range | `otcfeed` |
| `payouts_table.py` | Current payouts, highest first | `otcfeed` |
| `quickstart.mjs` | Quickstart for Node 20.3+ | `otcfeed` (npm) |
| `stream.mjs` | Live price of one symbol for Node 20.3+ (paid plans) | `otcfeed` (npm) |
| `otcfeed_quickstart.ipynb` | Jupyter notebook: quickstart, pandas, a rule worked out in pandas | `otcfeed`, `pandas`, `matplotlib` |
| `jupyter/otcfeed_indicators.ipynb` | Jupyter notebook: candles in pandas, RSI and EMA from the API, chart | `otcfeed`, `pandas`, `matplotlib` |
| `otcfeed.postman_collection.json` | Postman collection (v2.1): data, indicators, quality, sandbox and the live stream; set the variable `api_key` | Postman |
| `async/many_symbols.py` | Async client: one batch request for many symbols, then a stream of all of them | `otcfeed[async]` |
| `typescript/history.mts` | Typed history download with AbortSignal | `otcfeed` (npm), `tsx` |
| `nextjs/` | Server route + client page; the key stays on the server | Next.js |
| `express/server.mjs` | Backend with a cache and a live price for your own pages | `express` |
| `react-with-backend/` | React component that talks to your backend, never to OTCFeed | React |
| `google-sheets/` | `=OTCFEED_CANDLES()` and `=OTCFEED_PAYOUTS()` | Google Sheets |
| `excel/otcfeed.pq` | Refreshable Power Query table | Excel |
| `grafana/README.md` | Panels with the Infinity data source | Grafana |
| `n8n/workflow.json` | RSI check every 5 minutes | n8n |
| `alerts/telegram_alert.py` | RSI alert to your own Telegram bot | your bot token |
| `alerts/discord_alert.mjs` | A message to your Discord channel when a symbol stops being LIVE or comes back | your channel webhook |
| `webhooks/verify.py`, `webhooks/verify.mjs` | Receive a webhook and check its signature | paid plan |
| `php/candles.php` | The latest candles from plain PHP (no package) | PHP 8, curl |

No example puts a key in a URL, in a spreadsheet cell or in browser code.

## What works when

| Group | Examples |
| --- | --- |
| **Works with the API as it is today** (candles, symbols, latest price, payouts, stream of one symbol) | `quickstart.py`, `download_history_csv.py`, `pandas_backtest.py`, `polars_resample.py`, `plot_chart.py`, `data_quality.py`, `payouts_table.py`, `stream_live.py`, `quickstart.mjs`, `stream.mjs`, `otcfeed_quickstart.ipynb`, `typescript/history.mts`, `nextjs/`, `express/`, `react-with-backend/`, `google-sheets/`, `excel/`, `alerts/discord_alert.mjs`, `php/candles.php`, the Price panel in `grafana/` |
| **Needs the developer-platform release** (indicators, quality) | `alerts/telegram_alert.py`, `n8n/workflow.json`, the indicator cells of `jupyter/otcfeed_indicators.ipynb` (the rest of the notebook works without), the RSI, Feed state and Coverage panels in `grafana/`, the batch request in `async/many_symbols.py` |
| **Not switched on yet** | The stream of many symbols on one connection (`stream_many` / `streamMany`), used in `async/many_symbols.py`. Webhook delivery: `webhooks/verify.*` are ready, but OTCFeed sends no webhooks yet |

## Test status

Checked on 24 December 2026 with `tests/examples_integration.py`: every file was started against the real API code
on one computer with sample data (not against otcfeed.com), and what it printed, wrote or sent was compared with what it should.

| Example | Status | What was run |
| --- | --- | --- |
| Python files, both notebooks, command line (`csv`, `parquet`, `xlsx`) | **Really run** | Run with a paid and a free test key; row counts, column names and types, the chart file and the messages checked. The files of the first group were also run against a server without the new endpoints |
| `quickstart.mjs`, `stream.mjs`, `typescript/history.mts` | **Really run** | Node 22; the TypeScript file with `tsx` and through `tsc --strict` |
| `express/server.mjs` | **Really run** | Server started; both routes called; the key searched for in every answer, header, stream and log line: absent |
| `nextjs/` | **Really run** | New `create-next-app` project (Next.js 16.5), `next build`, `next start`, page opened in a browser, route called; the key searched for in the browser files and the whole build output: absent |
| `react-with-backend/` | **Really run** | Component bundled, opened in a browser behind the Express example; price shown and updated live; bundle searched for the key: absent |
| `webhooks/verify.py`, `verify.mjs` | **Really run** against our own signing code | Valid, rotated secret, wrong secret, changed body, old and future time stamp, missing signature, repeated delivery. No webhook was sent by OTCFeed itself (sending is off) |
| `alerts/telegram_alert.py` | **Local stand-in** | Sent to a local program that imitates the Telegram Bot API; address, headers and body checked. Not sent to Telegram |
| `alerts/discord_alert.mjs` | **Local stand-in** | Sent to a local program that imitates a Discord webhook; the status change was produced by a stand-in too. Not sent to Discord |
| `n8n/workflow.json` | **Really run in n8n 1.123** from its command line, with three changes for the test | Imported with the credential and executed: the request got an RSI, the condition and the message worked both ways. Changed for the test: local address, a manual start in place of the 5-minute timer (the timer was not tested), the two limits |
| `google-sheets/Code.gs` | **Logic tested with stand-ins; not run inside Google Sheets** | The functions were run under Node with imitations of the Apps Script services. A real test needs a Google account: see `google-sheets/README.md` |
| `excel/otcfeed.pq` | **Syntax only; not run inside Excel** | Parsed with Microsoft's Power Query parser; the fields it reads exist in the API answer. A real test needs Excel: see `excel/README.md` |
| `grafana/` | **Not run in Grafana** | Only the four addresses and field names of the table were checked against the API |
| `php/candles.php` | **Really run** | PHP 8.5: candles, wrong key, bad symbol |
| `otcfeed.postman_collection.json` | Run with Newman, Postman's command-line runner, on a local test server: 11 requests, 11 passed. The live stream request and the Postman app itself were not run | |

The backtest example shows a method, not a strategy. Past results do not
guarantee future results. OTCFeed is an independent data provider, not
affiliated with or endorsed by Quotex or Pocket Option. Not financial advice.

## What works today

Every example that uses symbols, candles, history, payouts, the health check or the live stream of one symbol (`stream()`, paid plans) works with the API as it is.

These use indicators, data quality, monthly files or the sandbox. The API switches those feature groups on one at a time; where a group is not on yet, the example stops with a 404 error. The current state is on <https://otcfeed.com/docs>: `alerts/telegram_alert.py`, `grafana/README.md`, `jupyter/otcfeed_indicators.ipynb`, `n8n/workflow.json`, `otcfeed.postman_collection.json`.

**Not enabled yet** at the API (the code is ready and will work when the feature is switched on):

- Live prices of many symbols on one connection (`stream_many()` / `streamMany()`): `async/many_symbols.py`. Until then use `stream()` for one symbol.
- Webhooks: `webhooks/README.md`, `webhooks/verify.mjs`, `webhooks/verify.py`. Until then poll `candles()`.

Install the packages with `pip install otcfeed` and `npm install github:otcfeed/otcfeed-js`. The integrations (Next.js, Sheets, Excel, Grafana, n8n) are starting points: test them in your own setup before you rely on them.

## Independence

OTCFeed is an independent data provider. It is not affiliated with, endorsed by or sponsored by Quotex, Pocket Option or any other broker or trading platform. OTC prices are specific to each broker. The data is for research and education and is not financial advice.

Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) · Security: [SECURITY.md](SECURITY.md) · Changes: [CHANGELOG.md](CHANGELOG.md)
