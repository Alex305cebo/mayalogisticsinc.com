# Leads API — contract between mayalogisticsinc.com and the TMS

The static site posts every form to **one endpoint**, the constant
`LEADS_API` in `_build/i18n.py` (default `https://app.mayalogisticsinc.com/api/leads`).
This document is the contract that endpoint must implement. The endpoint's code
lives in the TMS (Next.js) and is **not** part of this repository; the
Cloudflare Worker in `_build/worker/` implements the same contract without the TMS.

## Request

```
POST https://app.mayalogisticsinc.com/api/leads
Origin: https://mayalogisticsinc.com
Content-Type: text/plain;charset=UTF-8      ← body is JSON anyway (see "Why text/plain")
```

Body — one JSON object. Three `type`s:

### `type: "driver"` — driver application

```json
{
  "type": "driver",
  "lang": "ru",
  "page": "https://mayalogisticsinc.com/ru/",
  "referrer": "https://www.google.com/",
  "utm": { "source": "facebook", "medium": "cpc", "campaign": "cdl-dec", "term": "", "content": "", "gclid": "", "fbclid": "", "ref": "" },
  "hp": "",
  "t": 48211,
  "ts": "2026-12-01T18:42:10.512Z",
  "fields": {
    "name": "Ivan Petrov",
    "phone": "+1 423 555 0123",
    "email": "ivan@example.com",
    "state": "TN",
    "run": "company",
    "position": "solo",
    "years": "3-5",
    "cdl_state": "GA",
    "exp": ["dry_van", "reefer"],
    "available": "2026-12-15",
    "truck": "",
    "message": "Prefer Southeast",
    "consent": true
  },
  "text": "Full name: Ivan Petrov\nPhone: +1 423 555 0123\n…"
}
```

| field | type | notes |
|---|---|---|
| `fields.name` | string, required | |
| `fields.phone` | string, required | as typed; normalise server-side |
| `fields.email` | string | optional |
| `fields.state` | 2-letter code, required | state of residence |
| `fields.run` | `company` \| `owner` | company driver or owner-operator |
| `fields.position` | `solo` \| `team` | |
| `fields.years` | `lt1` \| `1-2` \| `3-5` \| `5+` | years of CDL-A experience |
| `fields.cdl_state` | 2-letter code, required | |
| `fields.exp` | array of `dry_van` \| `reefer` \| `flatbed` \| `team` \| `power_only` | may be empty |
| `fields.available` | `YYYY-MM-DD`, required | date the driver can start |
| `fields.truck` | string | only when `run = owner` |
| `fields.message` | string | free text |
| `fields.consent` | `true` required | PSP + Clearinghouse limited query + contact consent (text of the consent is on the page in the applicant's language; store `lang` + `ts` with it) |
| `text` | string | the same answers as human-readable lines in the page language — ready to paste into Telegram or e-mail |

### `type: "shipper"` — rate request

`fields`: `company` (required), `name` (required), `phone` (required), `email`,
`lane` (required, free text "A, ST → B, ST"), `pickup_date` (`YYYY-MM-DD` or empty),
`equipment` (`dry_van` \| `power_only`), `commodity` (free text).
Same envelope (`lang`, `page`, `referrer`, `utm`, `hp`, `t`, `ts`, `text`).

### `type: "event"` — analytics without Google

Sent with `navigator.sendBeacon` (so it may arrive with `Content-Type: text/plain`
and no `Origin` header; the body is still JSON):

```json
{ "type": "event", "event": "form_submitted", "form": "driver", "channel": "mailto",
  "reason": "http-503", "lang": "en", "page": "https://mayalogisticsinc.com/",
  "referrer": "", "utm": { "source": "indeed" }, "ts": "…" }
```

Today only one event exists: `form_submitted` with `channel: "mailto"`, fired
when the POST itself failed and the visitor was handed the e-mail fallback.
A successful POST **is** the event (count leads by `type` + `utm.source`), so
no separate event is sent for it. The site keeps no visit counter and sets no
cookies; `utm` is read from the landing URL and kept in `sessionStorage`.

## Common envelope

| field | meaning |
|---|---|
| `lang` | page language: `en` `es` `ru` `uk` `ro` `kk` |
| `page` | URL of the page without `#hash` |
| `referrer` | `document.referrer`, may be empty |
| `utm` | `source`, `medium`, `campaign`, `term`, `content` (the `utm_` prefix is stripped) plus `gclid`, `fbclid`, `ref`; absent keys were not in the URL |
| `hp` | honeypot: the hidden `website` input. **Must be empty.** Non-empty → respond `200 {"ok":true}` and drop silently (do not teach the bot) |
| `t` | milliseconds between page load and submit. `< 3000` on a driver form is almost always a bot → same silent drop |
| `ts` | client clock, ISO 8601; store server time as well |

## Response

* Success: `200` or `201`, JSON `{"ok": true, "id": "<lead id>"}`. The browser only checks `response.ok`.
* Validation error: `400 {"ok": false, "error": "…"}`. The browser then **falls back to e-mail**, so return 4xx only for genuinely malformed bodies, never for "unknown utm" and the like.
* Anything else (5xx, timeout > 9 s, network failure, CORS failure) → the browser falls back to e-mail and beacons a `form_submitted / mailto` event.

Do the heavy work (Telegram, e-mail, PSP) **after** responding, or within a few
hundred milliseconds: a slow answer looks like a dead server to the visitor.

## CORS

The page origin is `https://mayalogisticsinc.com` (also allow `http://localhost:*`
for the local preview if you like). Respond with:

```
Access-Control-Allow-Origin: https://mayalogisticsinc.com
Vary: Origin
```

### Why `text/plain`

A `Content-Type: application/json` request from another origin triggers a CORS
**preflight** (`OPTIONS`). If the TMS ever fails to answer that preflight, every
lead would silently fall back to e-mail. `text/plain` is a "simple" request:
no preflight, the browser sends it straight away, and the server just does
`JSON.parse(await req.text())`. In Next.js (app router):

```ts
// app/api/leads/route.ts
export async function POST(req: Request) {
  const lead = JSON.parse(await req.text());
  if (lead.hp || (lead.type === 'driver' && lead.t < 3000)) {
    return Response.json({ ok: true }, { headers: CORS });   // silent drop
  }
  // validate per type, store, notify Telegram, …
  return Response.json({ ok: true, id }, { headers: CORS });
}
export async function OPTIONS() { return new Response(null, { headers: CORS }); } // harmless to keep
const CORS = { 'Access-Control-Allow-Origin': 'https://mayalogisticsinc.com', 'Vary': 'Origin' };
```

Still answer `OPTIONS` — some privacy extensions force a preflight.

## What the TMS should do with a lead (recommendation)

**Rule from Alex (2026-12-02): leads are never forwarded to a personal phone** —
no SMS, no call forwarding, no personal Telegram account. Notifications go to the
work Telegram chat and the company mailboxes only. The site itself shows no
personal phone or personal data of the owner, and the endpoint must not leak
any in its responses either.

1. Store it with `received_at`, `ip` (for abuse only), `lang`, `utm`, raw body.
2. Notify the recruiting Telegram chat with `text` + a link to the lead.
3. For `driver`: create a candidate; `consent = true` + `lang` + `ts` is the
   record of the PSP/Clearinghouse limited-query authorisation (keep the page
   text version with it — it is in `_build/i18n.py`, key `f_consent`).
4. For `shipper`: create a quote request assigned to the dispatcher on duty.
5. Weekly: count `driver`/`shipper` leads and `form_submitted/mailto` events by `utm.source` — that is the whole analytics.

## Changing the endpoint

Edit `LEADS_API` in `_build/i18n.py`, run `python3 _build/build.py`, commit.
An empty `LEADS_API` disables posting entirely and leaves only the e-mail flow.
