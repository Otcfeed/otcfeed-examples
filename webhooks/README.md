# Webhook receivers

`verify.py` (standard library) and `verify.mjs` (Node, no packages) receive an OTCFeed webhook, check the signature and handle a repeated delivery once.

```
OTCFEED_WEBHOOK_SECRET=whsec_... python verify.py        # port 8000, or PORT
OTCFEED_WEBHOOK_SECRET=whsec_... node verify.mjs
```

**Not switched on yet:** OTCFeed does not send webhooks today. The receivers are ready for the day it does.

**Test status (24 December 2026): really run against our own signing code.** Both receivers were started and got requests signed by the same function
the server will use: a valid one (200), one signed with a new and the old secret after a rotation (200), one signed with another secret only, a changed body,
a time stamp 301 seconds old and 301 seconds ahead, no signature, a nonsense signature (all 400), and a repeated delivery (200, handled once).
No webhook was delivered by OTCFeed itself over the internet.
