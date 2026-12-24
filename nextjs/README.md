# Next.js

`app/api/candles/route.ts` is a server route; `app/page.tsx` is a client page that calls it.

```
npx create-next-app@latest my-app --ts --app --yes
cd my-app && npm install github:otcfeed/otcfeed-js
echo 'OTCFEED_API_KEY=otcf_your_key' > .env.local      # never NEXT_PUBLIC_
```

Copy the two files over the generated ones (`app/page.tsx`, and the new `app/api/candles/route.ts`) and run `npm run dev`.
The route allows only the symbols you list and keeps each answer for 30 seconds in the server's memory, so many visitors cost few requests.
If you run several server instances, each has its own memory; use a shared store then.

**Needs:** candles only, so it works with the API as it is today.

**Test status (24 December 2026): really run.** A new Next.js 16.5 project was built with `next build`, started with `next start`, the page was opened
in a browser and showed the last close, the route answered with candles and refused other symbols, and the key was searched for in the browser
files (`.next/static`) and the whole build output: it is not there. Run against the API code on one computer, not against otcfeed.com.
