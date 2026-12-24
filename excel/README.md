# Excel

Two ways:

- **Power Query** (`otcfeed.pq`): a refreshable table of candles. Refresh by hand or every few minutes; each refresh is one request.
- **A file**: `otcfeed download EURUSD_otc --days 3 --out EURUSD_otc.xlsx` (Python package with the `files` extra) writes an `.xlsx` you can open directly. Times in the file are UTC.

**Needs:** candles only, so both work with the API as it is today.

## Test status (24 December 2026)

- The file way: **really run**; the `.xlsx` was written and read back with the right number of rows.
- Power Query: **syntax only; not run inside Excel.** The query text was parsed with Microsoft's Power Query parser, and the address, parameters and
  fields it reads were compared with the API answer. Whether Excel accepts the header, the named cell and the privacy level can only be seen in Excel.

## Five-minute test in Excel (needs Excel for Windows or Mac with Power Query)

1. New workbook. Put your key in cell `A1`. Select `A1`, and in the Name Box (left of the formula bar) type `OTCFEED_KEY`, Enter.
2. Data > Get Data > From Other Sources > Blank Query > Advanced Editor. Replace everything with the content of `otcfeed.pq`. Done.
3. If Excel asks how to connect to `https://otcfeed.com`: choose **Anonymous** (the key is already in the header). If it asks for privacy levels: **Organizational** for both.
4. Close & Load. Expected: a table with `time`, `open`, `high`, `low`, `close`, `complete`, `time_utc`, up to 500 rows, newest at the bottom.
5. Right-click the table > Refresh. Expected: no question, new rows after a few minutes.
6. Write down any message Excel shows in steps 3 to 5; that is what this example still needs to be corrected for.
