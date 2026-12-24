# n8n

Import `workflow.json` (Workflows > Import from file). It asks OTCFeed for the latest RSI every 5 minutes and builds a message when it is below 30 or above 70.

1. Credentials > New > **Header Auth**: name `Authorization`, value `Bearer otcf_your_key`. Choose it in the "OTCFeed RSI" node. The key lives in n8n's credential store, not in the workflow file.
2. Connect the "Message" node to what you use: Telegram, Discord, Slack, email.
3. 288 runs a day need a paid plan; on a Free key set the schedule to 30 minutes (48 requests a day).

OTCFeed webhooks (OTCFeed calling n8n when a candle closes) are not switched on yet; `../webhooks/` shows how the signature will be checked.

**Needs:** the indicator endpoints (developer-platform release). Until then the "OTCFeed RSI" node gets 404.

**Test status (24 December 2026): really run in n8n 1.123 from its command line, with three changes for the test.** The credential and the workflow were
imported and executed against the API code on one computer: the request returned an RSI, the condition let the item through or held it back as it should,
and the message text was built. Changed for the test only: the address (local), the start node (a manual start, because the command line cannot start
from a timer; the 5-minute timer itself was not tested) and the two limits (to make the outcome known). The import through the n8n web page was not tried.
