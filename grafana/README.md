# Grafana

Use the **Infinity** data source plugin (it reads JSON over HTTP).

1. Connections > Data sources > Infinity > add.
2. Authentication: **Bearer Token**, paste your `otcf_…` key. Grafana stores it encrypted on the server; it is not in the dashboard JSON and not sent to browsers.
3. Allowed hosts: `https://otcfeed.com`.
4. In a panel: Type **JSON**, Source **URL**, Method **GET**

   | Panel | URL | Rows / root | Columns |
   | --- | --- | --- | --- |
   | Price | `https://otcfeed.com/v1/candles?symbol=EURUSD_otc&tf=1m&limit=500` | `candles` | `time` (type *Timestamp (epoch s)*), `close` (Number) |
   | RSI | `https://otcfeed.com/v1/indicator?symbol=EURUSD_otc&id=rsi&tf=1m&limit=500` | `values` | `time`, `rsi` |
   | Feed state | `https://otcfeed.com/v1/freshness?broker=quotex` | `symbols` | `symbol`, `status`, `age_seconds` |
   | Coverage | `https://otcfeed.com/v1/quality?symbol=EURUSD_otc` | `last_24h` | `raw_calendar_coverage_percent`, `observed_minutes`, `feed_interruption_minutes`, `unknown_minutes` |

5. Set the dashboard refresh to 30 s or slower. Every panel refresh is one request: four panels at 30 s are 8 requests a minute, inside every paid plan; a Free key (50 a day) is only enough to try it once.

**Needs:** the Price panel works with the API as it is today. The RSI, Feed state and Coverage panels need the developer-platform release (indicators, quality).

**Test status (24 December 2026): not run in Grafana.** Only this was checked: each of the four addresses answers, and the row and column names in the
table exist in the answer. The steps in Grafana itself (Infinity settings, token storage, panel display) were not tried.
