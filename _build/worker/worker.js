// Cloudflare Worker: leads endpoint for mayalogisticsinc.com without the TMS.
// Implements docs/leads-api.md — receives the JSON a form posts, drops bots,
// and forwards a readable message to a Telegram chat. Optionally forwards the
// raw lead to another URL (e.g. the TMS) when FORWARD_URL is set.
//
// Secrets (wrangler secret put …): TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
// Vars (wrangler.toml):            ALLOWED_ORIGIN, FORWARD_URL (optional)

const JSON_HEADERS = { 'content-type': 'application/json;charset=UTF-8' };

function cors(env, origin) {
  const allowed = (env.ALLOWED_ORIGIN || 'https://mayalogisticsinc.com').split(',').map((s) => s.trim());
  const ok = allowed.includes(origin) ? origin : allowed[0];
  return {
    'Access-Control-Allow-Origin': ok,
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
  };
}

function esc(s) {
  return String(s ?? '').replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
}

function fmt(lead) {
  const f = lead.fields || {};
  const utm = lead.utm || {};
  const src = [utm.source, utm.medium, utm.campaign].filter(Boolean).join(' / ') || (lead.referrer || 'direct');
  const head = lead.type === 'driver' ? '🚛 <b>Driver application</b>'
    : lead.type === 'shipper' ? '📦 <b>Rate request</b>'
    : `📊 <b>Event</b> ${esc(lead.event)}`;
  const lines = [head, `lang: ${esc(lead.lang)} · source: ${esc(src)}`];
  if (lead.type === 'event') {
    lines.push(`form: ${esc(lead.form)} · channel: ${esc(lead.channel)} · ${esc(lead.reason || '')}`);
  } else if (lead.text) {
    lines.push('', `<pre>${esc(lead.text).slice(0, 3000)}</pre>`);
  } else {
    for (const [k, v] of Object.entries(f)) lines.push(`${esc(k)}: ${esc(Array.isArray(v) ? v.join(', ') : v)}`);
  }
  if (f.phone) lines.push('', `📞 ${esc(f.phone)}`);
  lines.push(`<i>${esc(lead.page)}</i>`);
  return lines.join('\n');
}

async function telegram(env, text) {
  if (!env.TELEGRAM_BOT_TOKEN || !env.TELEGRAM_CHAT_ID) return;
  const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendMessage`, {
    method: 'POST',
    headers: JSON_HEADERS,
    body: JSON.stringify({ chat_id: env.TELEGRAM_CHAT_ID, text, parse_mode: 'HTML', disable_web_page_preview: true }),
  });
  if (!r.ok) throw new Error('telegram ' + r.status + ' ' + (await r.text()).slice(0, 200));
}

export default {
  async fetch(request, env, ctx) {
    const origin = request.headers.get('Origin') || '';
    const headers = { ...JSON_HEADERS, ...cors(env, origin) };

    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers });
    if (request.method !== 'POST') return new Response(JSON.stringify({ ok: false, error: 'POST only' }), { status: 405, headers });

    let lead;
    try {
      lead = JSON.parse(await request.text());
    } catch (e) {
      return new Response(JSON.stringify({ ok: false, error: 'bad json' }), { status: 400, headers });
    }
    if (!lead || !['driver', 'shipper', 'event'].includes(lead.type)) {
      return new Response(JSON.stringify({ ok: false, error: 'unknown type' }), { status: 400, headers });
    }

    // Bots: honeypot filled, or a driver form "filled in" under three seconds.
    // Say OK and do nothing, so the bot learns nothing.
    const bot = Boolean(lead.hp) || (lead.type === 'driver' && typeof lead.t === 'number' && lead.t < 3000);
    const id = crypto.randomUUID();
    if (bot) return new Response(JSON.stringify({ ok: true, id }), { status: 200, headers });

    if (lead.type !== 'event') {
      const f = lead.fields || {};
      const need = lead.type === 'driver' ? ['name', 'phone'] : ['company', 'name', 'phone'];
      const missing = need.filter((k) => !String(f[k] || '').trim());
      if (missing.length) {
        return new Response(JSON.stringify({ ok: false, error: 'missing ' + missing.join(',') }), { status: 400, headers });
      }
    }

    const work = (async () => {
      try { await telegram(env, fmt(lead)); } catch (e) { console.error(e); }
      if (env.FORWARD_URL) {
        try {
          await fetch(env.FORWARD_URL, { method: 'POST', headers: JSON_HEADERS, body: JSON.stringify({ ...lead, id, ip: request.headers.get('CF-Connecting-IP') }) });
        } catch (e) { console.error(e); }
      }
    })();
    // Answer at once; Telegram and the forward finish in the background.
    ctx.waitUntil(work);
    return new Response(JSON.stringify({ ok: true, id }), { status: 200, headers });
  },
};
