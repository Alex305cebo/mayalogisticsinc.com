// Four behaviours: the mobile menu, the two lead forms (driver application and
// shipper quote), the "write to us" dialog, and the phone that is revealed on
// demand. The site is static (GitHub Pages). Forms POST to the leads endpoint
// written on <body data-leads-api> (one constant in _build/i18n.py); if that
// endpoint does not answer, the same data is turned into an e-mail and the
// dialog below opens, so no application is ever lost.
(function () {
  /* ---------------- mobile menu ---------------- */
  var burger = document.querySelector('[data-nav-toggle]');
  var nav = document.getElementById('menu');

  if (burger && nav) {
    var closeNav = function () {
      nav.classList.remove('open');
      burger.setAttribute('aria-expanded', 'false');
    };
    burger.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) closeNav();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') closeNav();
    });
    // A resize past the breakpoint would otherwise leave the panel stuck open.
    addEventListener('resize', function () {
      if (innerWidth > 960) closeNav();
    });
  }

  /* ---------------- language menu ---------------- */
  // <details> stays open until it is clicked again; close it on any click outside.
  var lang = document.querySelector('details.lang');
  if (lang) {
    document.addEventListener('click', function (e) {
      if (lang.open && !lang.contains(e.target)) lang.open = false;
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') lang.open = false;
    });
  }

  /* ---------------- shared helpers ---------------- */
  function decode(enc) {
    // XOR 42 + base64: the mailboxes and the phone are never in the page as text.
    try {
      var raw = atob(enc), out = '';
      for (var i = 0; i < raw.length; i++) out += String.fromCharCode(raw.charCodeAt(i) ^ 42);
      return out;
    } catch (e) { return ''; }
  }

  // The direct line is a personal number. It is assembled here, in the browser,
  // only when someone asks for it (trust block) or has sent an application.
  // Harvesters read HTML with a regexp; they do not run scripts or submit forms.
  function revealPhone(el) {
    var enc = el.getAttribute('data-p');
    var link = el.matches('[data-mbox-tel],[data-phone-link]') ? el : el.querySelector('[data-mbox-tel]');
    if (!enc || !link || link.dataset.ready) return;
    var parts = decode(enc).split('|');
    var d = parts[1] || '';
    if (!d) return;
    link.href = 'tel:+1' + d;
    link.textContent = (parts[0] ? parts[0] + ' — ' : '') + '(' + d.slice(0, 3) + ') ' + d.slice(3, 6) + '-' + d.slice(6);
    link.dataset.ready = '1';
  }

  // Trust block: "Show the number" → the number, as a tel: link.
  var phoneLink = document.querySelector('[data-phone-link]');
  if (phoneLink) {
    phoneLink.addEventListener('click', function (e) {
      if (!phoneLink.dataset.ready) {
        e.preventDefault();
        revealPhone(phoneLink);
      }
    });
  }

  /* ---------------- mail dialog ---------------- */
  var box = document.getElementById('mailbox');
  if (!box) return;

  // Applications go to all mailboxes: the first as To, the others as Cc.
  var BOXES = (function () {
    var enc = document.body.getAttribute('data-mail-enc');
    var s = enc ? decode(enc) : '';
    return s ? s.split(',') : [];
  })();
  var TO = BOXES[0] || '';
  var CC = BOXES.slice(1).join(',');

  var q = function (sel) { return box.querySelector(sel); };
  var elTitle = q('[data-mbox-title]');
  var elSub = q('[data-mbox-sub]');
  var elAddr = q('[data-mbox-addr]');
  var elBody = q('[data-mbox-body]');
  var elGmail = q('[data-mbox-gmail]');
  var elMailto = q('[data-mbox-mailto]');
  var elNote = q('[data-mbox-note]');
  var copyAddr = q('[data-mbox-copy-addr]');
  var copyBody = q('[data-mbox-copy-body]');
  var elPhone = q('[data-mbox-phone]');
  var elFallback = q('[data-mbox-fallback]');

  function fallbackCopy(text, done) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.cssText = 'position:fixed;left:-9999px';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); done(); } catch (err) { /* nothing else to try */ }
    document.body.removeChild(ta);
  }

  function copy(text, button) {
    var done = function () {
      elNote.hidden = false;
      if (button) {
        var was = button.textContent;
        button.textContent = button.dataset.done || 'OK';
        setTimeout(function () { button.textContent = was; }, 1600);
      }
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text, done); });
    } else {
      fallbackCopy(text, done);
    }
  }

  function openBox(opts) {
    elAddr.textContent = BOXES.join(String.fromCharCode(10));
    elSub.textContent = opts.subject || '';
    elSub.hidden = !opts.subject;
    if (opts.title) elTitle.textContent = opts.title;

    elBody.value = opts.body || '';
    elBody.hidden = !opts.body;
    if (copyBody) copyBody.hidden = !opts.body;

    elGmail.href = 'https://mail.google.com/mail/u/0/?view=cm&fs=1&tf=1&to=' +
      encodeURIComponent(TO) + (CC ? '&cc=' + encodeURIComponent(CC) : '') +
      '&su=' + encodeURIComponent(opts.subject || '') +
      '&body=' + encodeURIComponent(opts.body || '');

    elMailto.href = 'mailto:' + TO +
      '?cc=' + encodeURIComponent(CC) +
      '&subject=' + encodeURIComponent(opts.subject || '') +
      '&body=' + encodeURIComponent(opts.body || '');

    if (elPhone) {
      elPhone.hidden = !opts.phone;
      if (opts.phone) revealPhone(elPhone);
    }

    elNote.hidden = true;
    if (elFallback) elFallback.hidden = true;
    if (box.showModal) box.showModal(); else box.setAttribute('open', '');
  }

  if (copyAddr) copyAddr.addEventListener('click', function () { copy(elAddr.textContent, copyAddr); });
  if (copyBody) copyBody.addEventListener('click', function () { copy(elBody.value, copyBody); });

  // A mailto: with no mail client registered opens nothing and reports nothing —
  // the click just dies. So: copy the message first (inside the click, while the
  // browser still allows it), let the mailto try, and if the page never lost
  // focus a second later, say plainly that nothing opened.
  if (elMailto) {
    elMailto.addEventListener('click', function () {
      copy(elBody.value || elAddr.textContent);
      var left = false;
      var mark = function () { left = true; };
      addEventListener('blur', mark);
      addEventListener('visibilitychange', mark);
      setTimeout(function () {
        removeEventListener('blur', mark);
        removeEventListener('visibilitychange', mark);
        if (!left && elFallback) elFallback.hidden = false;
      }, 1200);
    });
  }

  // Any mailto link marked data-mail opens the dialog instead of dying quietly.
  // Without JS the link still behaves as an ordinary mailto, so nothing is lost.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-mail]');
    if (!a) return;
    e.preventDefault();
    openBox({
      subject: a.dataset.subject || '',
      body: a.dataset.body || '',
      title: a.dataset.mailTitle || ''
    });
  });

  // Links that used to read "info@..." in the markup get their text here.
  Array.prototype.forEach.call(document.querySelectorAll('[data-mail-addr]'), function (a) {
    a.textContent = TO;
  });

  /* ---------------- lead forms: driver application + shipper quote ----------------
     POST JSON to the leads endpoint (contract: docs/leads-api.md). The body goes
     as text/plain so that no CORS preflight stands between the driver and the
     server; the server parses it as JSON anyway. Failure of any kind — no
     endpoint, no network, 5xx, timeout — falls back to the e-mail dialog with
     the same data, and a best-effort "form_submitted" event is beaconed so the
     source (utm) is still counted. */
  var API = document.body.getAttribute('data-leads-api') || '';
  var LANG = document.body.getAttribute('data-lang') || document.documentElement.lang || '';
  var LOADED = Date.now();

  // utm_* / gclid / fbclid from the first page the visitor landed on, kept for
  // the session so a click to /privacy/ and back does not lose the source.
  var UTM = (function () {
    var keys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid', 'ref'];
    var out = {}, found = false;
    try {
      var sp = new URLSearchParams(location.search);
      keys.forEach(function (k) {
        var v = sp.get(k);
        if (v) { out[k.replace(/^utm_/, '')] = v.slice(0, 120); found = true; }
      });
      if (found) {
        sessionStorage.setItem('ml_utm', JSON.stringify(out));
      } else {
        var saved = sessionStorage.getItem('ml_utm');
        if (saved) out = JSON.parse(saved);
      }
    } catch (e) { /* storage blocked: nothing to remember, nothing lost */ }
    return out;
  })();

  function fieldValues(form) {
    // Both a machine-readable map (for the API) and human lines (for the e-mail).
    var data = {}, lines = [], seen = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.name || el.type === 'submit' || el.type === 'button' || el.name === 'website') return;
      var label = el.dataset.label || el.name;
      if (el.type === 'radio') {
        if (!el.checked) return;
        data[el.name] = el.value;
        lines.push(label + ': ' + (el.dataset.text || el.value));
      } else if (el.type === 'checkbox') {
        if (!el.checked) { if (!(el.name in data)) data[el.name] = el.name === 'consent' ? false : []; return; }
        if (el.name === 'consent') {
          data.consent = true;
          lines.push(label + ': ' + (el.dataset.text || 'yes'));
        } else {
          (data[el.name] = data[el.name] || []).push(el.value);
          if (!seen[el.name]) { seen[el.name] = []; lines.push({ k: el.name, label: label }); }
          seen[el.name].push(el.dataset.text || el.value);
        }
      } else {
        var v = (el.value || '').trim();
        data[el.name] = v;
        var shown = v;
        if (v && el.tagName === 'SELECT' && el.selectedIndex >= 0) shown = el.options[el.selectedIndex].text;
        lines.push(label + ': ' + (shown || '—'));
      }
    });
    var text = lines.map(function (l) {
      return typeof l === 'string' ? l : l.label + ': ' + (seen[l.k].join(', ') || '—');
    }).join('\n');
    return { data: data, text: text };
  }

  function payload(form, type) {
    var v = fieldValues(form);
    var hp = form.querySelector('[name="website"]');
    return {
      type: type,
      lang: LANG,
      page: location.href.split('#')[0],
      referrer: document.referrer || '',
      utm: UTM,
      hp: hp ? hp.value : '',
      t: Date.now() - LOADED,
      ts: new Date().toISOString(),
      fields: v.data,
      text: v.text
    };
  }

  function postLead(body, ok, fail) {
    if (!API || !window.fetch) return fail('no-endpoint');
    var ctl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 9000);
    fetch(API, {
      method: 'POST',
      mode: 'cors',
      headers: { 'Content-Type': 'text/plain;charset=UTF-8' },
      body: JSON.stringify(body),
      signal: ctl ? ctl.signal : undefined
    }).then(function (r) {
      clearTimeout(timer);
      if (!r.ok) return fail('http-' + r.status);
      ok();
    }, function (err) {
      clearTimeout(timer);
      fail(err && err.name === 'AbortError' ? 'timeout' : 'network');
    });
  }

  // Analytics without Google: one event, same endpoint, carries the utm.
  function beacon(form, type, channel, reason) {
    if (!API) return;
    var ev = {
      type: 'event', event: 'form_submitted', form: type, channel: channel, reason: reason || '',
      lang: LANG, page: location.href.split('#')[0], referrer: document.referrer || '', utm: UTM,
      ts: new Date().toISOString()
    };
    try {
      if (navigator.sendBeacon) navigator.sendBeacon(API, JSON.stringify(ev));
    } catch (e) { /* best effort */ }
  }

  function setStatus(form, text, kind) {
    var st = form.querySelector('[data-status]');
    if (!st) return;
    st.textContent = text || '';
    st.hidden = !text;
    st.className = 'form-status' + (kind ? ' is-' + kind : '');
  }

  function showDone(form) {
    Array.prototype.forEach.call(form.querySelectorAll('fieldset, .fsteps, :scope > .fields, :scope > .step-nav, :scope > h3, :scope > .form-note'), function (el) {
      el.hidden = true;
    });
    setStatus(form, '');
    var done = form.querySelector('[data-done]');
    if (done) {
      done.hidden = false;
      var ph = done.querySelector('[data-done-phone]');
      if (ph && ph.getAttribute('data-p')) { ph.hidden = false; revealPhone(ph); }
      done.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
  }

  var mobile = window.matchMedia ? window.matchMedia('(max-width: 640px)') : { matches: false };

  Array.prototype.forEach.call(document.querySelectorAll('[data-lead-form]'), function (form) {
    var type = form.dataset.leadForm;
    var steps = form.querySelectorAll('.step');
    var dots = form.querySelectorAll('[data-step-dot]');
    var current = 1;

    // -- two steps on the phone, one long form on a desktop --
    function showStep(n) {
      current = n;
      Array.prototype.forEach.call(steps, function (fs) {
        var on = !mobile.matches || Number(fs.dataset.step) === n;
        fs.classList.toggle('is-off', !on);
      });
      Array.prototype.forEach.call(dots, function (d) {
        d.classList.toggle('on', Number(d.dataset.stepDot) <= n);
      });
    }
    function validStep(n) {
      var fs = form.querySelector('.step[data-step="' + n + '"]');
      if (!fs) return true;
      var bad = null;
      Array.prototype.forEach.call(fs.querySelectorAll('input, select, textarea'), function (el) {
        if (!bad && !el.checkValidity()) bad = el;
      });
      if (bad) {
        bad.reportValidity();
        bad.focus();
        return false;
      }
      return true;
    }
    if (steps.length) {
      showStep(1);
      if (mobile.addEventListener) mobile.addEventListener('change', function () { showStep(current); });
      var next = form.querySelector('[data-next]');
      var back = form.querySelector('[data-back]');
      if (next) next.addEventListener('click', function () {
        if (!validStep(1)) return;
        showStep(2);
        form.querySelector('.step[data-step="2"]').scrollIntoView({ block: 'start', behavior: 'smooth' });
      });
      if (back) back.addEventListener('click', function () {
        showStep(1);
        form.querySelector('.step[data-step="1"]').scrollIntoView({ block: 'start', behavior: 'smooth' });
      });
    }

    // -- owner-operator: ask about the truck --
    var ooOnly = form.querySelectorAll('[data-oo-only]');
    function syncRun() {
      var run = form.querySelector('[name="run"]:checked');
      Array.prototype.forEach.call(ooOnly, function (el) { el.hidden = !(run && run.value === 'owner'); });
    }
    Array.prototype.forEach.call(form.querySelectorAll('[name="run"]'), function (r) { r.addEventListener('change', syncRun); });
    syncRun();

    // -- the date picker cannot go into the past --
    var date = form.querySelector('input[type="date"]');
    if (date && !date.min) date.min = new Date().toISOString().slice(0, 10);

    // -- submit --
    var busy = false;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      if (!form.checkValidity()) {
        // the invalid field may sit on the other (hidden) step: show it first,
        // otherwise the browser has nowhere to draw the message
        if (steps.length) {
          showStep(1); if (!validStep(1)) return;
          showStep(2); if (!validStep(2)) return;
        }
        form.reportValidity();
        return;
      }
      var body = payload(form, type);
      var btn = form.querySelector('[data-submit]');
      var was = btn ? btn.textContent : '';
      busy = true;
      if (btn) { btn.disabled = true; btn.textContent = form.dataset.sending || '…'; }
      setStatus(form, form.dataset.sending || '', 'wait');

      var mailFallback = function (reason) {
        busy = false;
        if (btn) { btn.disabled = false; btn.textContent = was; }
        setStatus(form, form.dataset.fail || '', 'warn');
        beacon(form, type, 'mailto', reason);
        openBox({
          subject: form.dataset.subject || (type === 'driver' ? 'Driver application' : 'Freight quote request'),
          body: body.text,
          title: form.dataset.sentTitle || '',
          phone: type === 'driver'      // the direct line is earned by filling the form in
        });
      };

      postLead(body, function () {
        busy = false;
        showDone(form);
      }, mailFallback);
    });
  });
})();
