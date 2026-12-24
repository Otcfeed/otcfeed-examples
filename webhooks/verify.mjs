// Receive an OTCFeed webhook in Node.js and check its signature (no packages).
//   OTCFEED_WEBHOOK_SECRET=whsec_... node verify.mjs
import { createHmac, timingSafeEqual } from "node:crypto";
import { createServer } from "node:http";

const SECRET = process.env.OTCFEED_WEBHOOK_SECRET;
if (!SECRET) throw new Error("Set OTCFEED_WEBHOOK_SECRET");
const seen = new Set();

export function valid(header, body, tolerance = 300) {
  const parts = String(header).split(",").map((p) => p.split("="));
  const t = parts.find(([k]) => k === "t")?.[1] ?? "";
  if (!/^\d+$/.test(t) || Math.abs(Date.now() / 1000 - Number(t)) > tolerance) return false;
  const want = Buffer.from(createHmac("sha256", SECRET).update(t + ".").update(body).digest("hex"));
  return parts.some(([k, v]) => k === "v1" && v?.length === want.length && timingSafeEqual(Buffer.from(v), want));
}

createServer((req, res) => {
  const chunks = [];
  req.on("data", (c) => chunks.push(c)).on("end", () => {
    const body = Buffer.concat(chunks);                     // the raw bytes, before any JSON parsing
    if (!valid(req.headers["otcfeed-signature"], body)) return res.writeHead(400).end();
    const event = JSON.parse(body);
    if (!seen.has(event.id)) { seen.add(event.id); console.log(event.type, event.data); }
    res.writeHead(200).end();
  });
}).listen(Number(process.env.PORT) || 8000);
