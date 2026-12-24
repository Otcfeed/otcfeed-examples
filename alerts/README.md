# Alerts

| File | What it does | Needs |
| --- | --- | --- |
| `telegram_alert.py` | A message to your own Telegram chat when the RSI of a closed 5-minute candle leaves 30–70 | The indicator endpoints (developer-platform release). Your own bot token and chat id in the environment |
| `discord_alert.mjs` | A message to your Discord channel when a symbol stops being LIVE or comes back | Symbols only: works with the API as it is today. Your channel's webhook address in the environment |

Both make one request per check. With a Free key (50 requests a day) check every 30 minutes: `--every 1800` / `CHECK_SECONDS=1800`.
The bot token and the webhook address are secrets like the key: environment only.

**Test status (24 December 2026): local stand-in.** Each script was run against the API code on one computer and sent its message to a local
program that imitates the Telegram Bot API or a Discord webhook and writes down what arrives. Checked: the address, the headers, the body
(`chat_id` + `text`; `content`), that the OTCFeed key is not in it, one message per event and none otherwise, and that a failed delivery does not
stop the script. For Discord the status change itself was produced by a stand-in. **No message was sent to Telegram or Discord.**
A real test needs your own bot or channel: set the variables, run `python telegram_alert.py --once --low 50 --high 50` (sends one message at once)
and start `discord_alert.mjs` (it posts at the next status change).
