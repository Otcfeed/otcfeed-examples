/**
 * Google Sheets: OTC candles and payouts as custom functions.
 * 1. Extensions > Apps Script, paste this file.
 * 2. Project Settings > Script properties: add OTCFEED_API_KEY = otcf_your_key  (the key is not in any cell or URL).
 * 3. In a cell:  =OTCFEED_CANDLES("EURUSD_otc", "5m", 50)   or   =OTCFEED_PAYOUTS("pocketoption")
 * Answers are cached for 5 minutes so a sheet that recalculates often stays inside the daily quota.
 */
function otcfeed_(path) {
  var cache = CacheService.getScriptCache(), hit = cache.get(path);
  if (hit) return JSON.parse(hit);
  var key = PropertiesService.getScriptProperties().getProperty('OTCFEED_API_KEY');
  if (!key) throw new Error('Set the script property OTCFEED_API_KEY first');
  var r = UrlFetchApp.fetch('https://otcfeed.com' + path, { headers: { Authorization: 'Bearer ' + key }, muteHttpExceptions: true });
  var data = JSON.parse(r.getContentText());
  if (r.getResponseCode() !== 200) throw new Error(r.getResponseCode() + ': ' + data.error);
  try { cache.put(path, JSON.stringify(data), 300); } catch (e) {}   // answers over 100 kB are not cached
  return data;
}

/** Candles as rows: time, open, high, low, close. Sheets shows the time in the spreadsheet's time zone (File > Settings); set it to GMT to see UTC. @customfunction */
function OTCFEED_CANDLES(symbol, tf, limit) {
  var d = otcfeed_('/v1/candles?symbol=' + encodeURIComponent(symbol) + '&tf=' + encodeURIComponent(tf || '1m') + '&limit=' + Math.min(Number(limit) || 100, 500));
  return [['time', 'open', 'high', 'low', 'close']].concat(d.candles.map(function (c) { return [new Date(c.time * 1000), c.open, c.high, c.low, c.close]; }));
}

/** Current payouts, highest first: symbol, payout %, open for trading. @customfunction */
function OTCFEED_PAYOUTS(broker) {
  var rows = otcfeed_('/v1/symbols').symbols.filter(function (s) { return s.payout && (!broker || s.broker === broker); });
  rows.sort(function (a, b) { return b.payout.value - a.payout.value; });
  return [['symbol', 'payout %', 'open']].concat(rows.map(function (s) { return [s.symbol, s.payout.value, s.payout.active]; }));
}
