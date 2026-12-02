# Leads → Telegram without a server (Cloudflare Worker)

Alternative to the TMS endpoint. Same contract (`docs/leads-api.md`): the site
posts JSON here, the worker drops bots and sends each application or rate
request to a Telegram chat. Free tier is plenty (100k requests/day).

**Rule from Alex (2026-12-02):** `TELEGRAM_CHAT_ID` is the **work** recruiting chat,
never a personal account — leads must not reach a personal phone.

## Deploy (once, ~5 minutes)

1. Create a bot in Telegram: talk to `@BotFather` → `/newbot` → copy the token.
   Add the bot to the recruiting group (or write to it directly), then get the
   chat id: open `https://api.telegram.org/bot<TOKEN>/getUpdates` after one
   message in the chat and read `chat.id` (a group id is negative).
2. In this folder:

   ```bash
   npm i -g wrangler
   wrangler login
   wrangler secret put TELEGRAM_BOT_TOKEN
   wrangler secret put TELEGRAM_CHAT_ID
   wrangler deploy
   ```

   `wrangler deploy` prints the URL, e.g. `https://maya-leads.<account>.workers.dev`.
   The token and the chat id live only in the worker's secrets — never in this
   repository (it is public) and never in the pages.
3. Put that URL into `LEADS_API` in `_build/i18n.py`, run `python3 _build/build.py`, commit, push.

Optional: set `FORWARD_URL` in `wrangler.toml` to also hand every lead to the
TMS once its `/api/leads` exists — then the worker is the Telegram notifier and
the TMS is the store, and switching `LEADS_API` later changes nothing for the visitor.

## Test

```bash
curl -s -X POST https://maya-leads.<account>.workers.dev \
  -H 'Origin: https://mayalogisticsinc.com' -H 'Content-Type: text/plain' \
  --data '{"type":"driver","lang":"en","page":"https://mayalogisticsinc.com/","utm":{"source":"test"},"hp":"","t":15000,"fields":{"name":"Test Driver","phone":"+1 423 555 0123","state":"TN","run":"company","position":"solo","years":"3-5","cdl_state":"TN","exp":["dry_van"],"available":"2026-12-20","consent":true},"text":"Full name: Test Driver\nPhone: +1 423 555 0123"}'
```

Expected: `{"ok":true,"id":"…"}` and a message in the chat. A body with
`"hp":"x"` or `"t":500` also returns `ok:true` but sends nothing — that is the bot filter.
