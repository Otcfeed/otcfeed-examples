"""Receive an OTCFeed webhook and check its signature (standard library only).
    OTCFEED_WEBHOOK_SECRET=whsec_... python verify.py        # listens on port 8000 (or PORT)
Header:  OTCFeed-Signature: t=<unix seconds>,v1=<hex>[,v1=<hex>]
v1 is HMAC-SHA256 of "<t>.<raw body>" with your secret. After you rotate the secret, the old one stays valid for 24 hours (second v1).
"""
import hashlib
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = os.environ["OTCFEED_WEBHOOK_SECRET"]
seen = {}                                                    # delivery id -> time; a retry repeats the id


def valid(header: str, body: bytes, tolerance: int = 300) -> bool:
    parts = [p.split("=", 1) for p in header.split(",") if "=" in p]
    t = next((v for k, v in parts if k == "t"), "")
    if not t.isdigit() or abs(time.time() - int(t)) > tolerance:        # old messages are refused (replay)
        return False
    want = hmac.new(SECRET.encode(), t.encode() + b"." + body, hashlib.sha256).hexdigest()
    return any(k == "v1" and hmac.compare_digest(v, want) for k, v in parts)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if not valid(self.headers.get("OTCFeed-Signature", ""), body):
            self.send_response(400); self.end_headers(); return
        event = json.loads(body)
        if event["id"] not in seen:                          # do the work once, answer 200 every time
            seen[event["id"]] = time.time()
            print(event["type"], event["data"])
        self.send_response(200); self.end_headers()


HTTPServer(("", int(os.environ.get("PORT") or 8000)), Handler).serve_forever()
