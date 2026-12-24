# Google Sheets

`Code.gs` adds two functions to a spreadsheet:

- `=OTCFEED_CANDLES("EURUSD_otc", "5m", 50)`: time, open, high, low, close.
- `=OTCFEED_PAYOUTS("pocketoption")`: symbol, payout %, open for trading; highest first.

The key is kept in the script's properties, not in a cell or an address. Answers are kept for 5 minutes, so a sheet that recalculates often stays inside the daily quota.

**Needs:** candles and symbols only, so it works with the API as it is today.

## Test status (24 December 2026)

**Logic tested with stand-ins; not run inside Google Sheets.** The functions were run under Node with imitations of `UrlFetchApp`, `CacheService` and
`PropertiesService` against the API code: rows and header, the 5-minute cache, the cap of 500 rows, readable errors for a wrong symbol, a missing key and
a wrong key, and no key in any address. What only a real sheet can show: the permission question, how dates are displayed, and Google's own limits.

## Five-minute test in Google Sheets (needs a Google account)

1. New spreadsheet > Extensions > Apps Script. Replace the content of `Code.gs` with this file. Save.
2. Project Settings (the gear) > Script properties > Add: `OTCFEED_API_KEY` = your key. Save.
3. Back in the sheet, cell `A1`: `=OTCFEED_CANDLES("EURUSD_otc", "5m", 50)`. Expected: a header row and up to 50 rows; column A is a date and time.
4. Cell `H1`: `=OTCFEED_PAYOUTS("pocketoption")`. Expected: symbols with payout numbers, highest first.
5. Cell `L1`: `=OTCFEED_CANDLES("nothing", "5m", 5)`. Expected: an error whose text starts with `400:`.
6. The times are shown in the spreadsheet's time zone (File > Settings). Compare the last row with the clock; set the zone to GMT if you want UTC.
7. Write down anything that differs from the expected results.
