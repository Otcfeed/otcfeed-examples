// Excel (Power Query): Data > Get Data > From Other Sources > Blank Query > Advanced Editor, paste this.
// Make a named cell "OTCFEED_KEY" holding your key (or replace Key below), then Close & Load.
// The key travels in a header, not in the address. Set the query's privacy level to "Organizational" when Excel asks.
let
    Key    = Excel.CurrentWorkbook(){[Name = "OTCFEED_KEY"]}[Content]{0}[Column1],
    Symbol = "EURUSD_otc",
    Raw    = Json.Document(Web.Contents("https://otcfeed.com", [
                 RelativePath = "v1/candles",
                 Query   = [symbol = Symbol, tf = "5m", limit = "500"],
                 Headers = [Authorization = "Bearer " & Key]])),
    Rows   = Table.FromRecords(Raw[candles]),
    Typed  = Table.TransformColumnTypes(Rows, {{"open", type number}, {"high", type number}, {"low", type number}, {"close", type number}}),
    Result = Table.AddColumn(Typed, "time_utc", each #datetime(1970, 1, 1, 0, 0, 0) + #duration(0, 0, 0, [time]), type datetime)
in
    Result
