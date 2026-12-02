# -*- coding: utf-8 -*-
"""Render one page per language from template.html + i18n.

    python3 _build/build.py

Writes /index.html (English) and /<code>/index.html for the rest, the
/privacy/ and /terms/ pages under every language, plus sitemap.xml.
Everything under _build/ is ignored by GitHub Pages (Jekyll skips
underscore-prefixed folders) and excluded by pages.yml, so the sources never
ship with the site.

Company facts (USDOT, MC, insurance, address, phone) live in i18n.COMPANY.
Anything left empty there is simply not rendered — the row gets `hidden` and
the JSON-LD field is omitted — and the build prints the list of what is still
empty, so nothing half-filled ever reaches the live site.
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import i18n  # noqa: E402
from lang_uk import D as UK  # noqa: E402
from lang_ro import D as RO  # noqa: E402
from lang_kk import D as KK  # noqa: E402

i18n.T['uk'] = UK
i18n.T['ro'] = RO
i18n.T['kk'] = KK

VER = '6'          # cache-buster for site.css / site.js
SITE = 'https://mayalogisticsinc.com'
TODAY = '2026-12-01'    # lastmod in the sitemap and datePosted of the job postings
JOB_DAYS = 120          # a JobPosting must carry validThrough; refreshed on every build

US_STATES = [
    ('AL', 'Alabama'), ('AK', 'Alaska'), ('AZ', 'Arizona'), ('AR', 'Arkansas'), ('CA', 'California'),
    ('CO', 'Colorado'), ('CT', 'Connecticut'), ('DE', 'Delaware'), ('DC', 'District of Columbia'),
    ('FL', 'Florida'), ('GA', 'Georgia'), ('HI', 'Hawaii'), ('ID', 'Idaho'), ('IL', 'Illinois'),
    ('IN', 'Indiana'), ('IA', 'Iowa'), ('KS', 'Kansas'), ('KY', 'Kentucky'), ('LA', 'Louisiana'),
    ('ME', 'Maine'), ('MD', 'Maryland'), ('MA', 'Massachusetts'), ('MI', 'Michigan'), ('MN', 'Minnesota'),
    ('MS', 'Mississippi'), ('MO', 'Missouri'), ('MT', 'Montana'), ('NE', 'Nebraska'), ('NV', 'Nevada'),
    ('NH', 'New Hampshire'), ('NJ', 'New Jersey'), ('NM', 'New Mexico'), ('NY', 'New York'),
    ('NC', 'North Carolina'), ('ND', 'North Dakota'), ('OH', 'Ohio'), ('OK', 'Oklahoma'), ('OR', 'Oregon'),
    ('PA', 'Pennsylvania'), ('RI', 'Rhode Island'), ('SC', 'South Carolina'), ('SD', 'South Dakota'),
    ('TN', 'Tennessee'), ('TX', 'Texas'), ('UT', 'Utah'), ('VT', 'Vermont'), ('VA', 'Virginia'),
    ('WA', 'Washington'), ('WV', 'West Virginia'), ('WI', 'Wisconsin'), ('WY', 'Wyoming'),
]


def esc(s):
    return (str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;'))


def encode(text):
    """XOR 42 + base64 — the obfuscation used for mailboxes and the phone."""
    import base64
    return base64.b64encode(bytes(b ^ 42 for b in text.encode())).decode()


def hreflangs(langs, sub=''):
    out = []
    for code, path, _name, _loc in langs:
        out.append('<link rel="alternate" hreflang="%s" href="%s%s%s">' % (code, SITE, path, sub))
    out.append('<link rel="alternate" hreflang="x-default" href="%s/%s">' % (SITE, sub))
    return '\n'.join(out)


def switcher(langs, current, label, sub=''):
    """A <details> dropdown: six languages do not fit as pills, and this needs
    no JavaScript to open. `sub` keeps the visitor on the same sub-page."""
    cur_name = next(n for c, _p, n, _l in langs if c == current)
    items = []
    for code, path, name, _loc in langs:
        mark = ' aria-current="true"' if code == current else ''
        items.append('            <li><a href="%s%s" hreflang="%s"%s>%s</a></li>' % (path, sub, code, mark, name))
    return (
        '        <details class="lang">\n'
        '          <summary aria-label="%s">%s</summary>\n'
        '          <ul>\n%s\n          </ul>\n'
        '        </details>' % (label, cur_name, '\n'.join(items))
    )


def phoneblock(code, contact_enc):
    """Nothing here carries the number in readable form — only the encoded blob
    and the translated wording around it. JavaScript fills the link in when the
    application is actually submitted."""
    if not contact_enc:
        return ''
    label, note = i18n.PHONE_TEXT[code]
    return '\n'.join([
        '    <div class="mbox-phone" data-mbox-phone data-p="%s" hidden>' % contact_enc,
        '      <small>%s</small>' % label,
        '      <a href="#" data-mbox-tel></a>',
        '      <span>%s</span>' % note,
        '    </div>',
    ])


def states_options():
    return '\n'.join('              <option value="%s">%s (%s)</option>' % (c, n, c) for c, n in US_STATES)


# ----------------------------------------------------------------------------
# company facts → template variables
# ----------------------------------------------------------------------------
def company_vars(t):
    C = i18n.COMPANY
    year_now = int(TODAY[:4])
    years = year_now - C['founded']
    v = {}
    v['founded'] = C['founded']
    v['year'] = year_now
    v['years_text'] = t['trust_years'].replace('{n}', str(years))
    v['usdot'] = C['usdot'] or ''
    v['mc'] = C['mc'] or ''
    v['usdot_hidden'] = '' if C['usdot'] else ' hidden'
    v['mc_hidden'] = '' if C['mc'] else ' hidden'
    v['dot_line_hidden'] = '' if (C['usdot'] and C['mc']) else ' hidden'
    if C['usdot']:
        v['safer_url'] = ('https://safer.fmcsa.dot.gov/query.asp?searchtype=ANY&query_type=queryCarrierSnapshot'
                          '&query_param=USDOT&query_string=%s' % C['usdot'])
        v['safer_hidden'] = ''
    else:
        v['safer_url'] = 'https://safer.fmcsa.dot.gov/CompanySnapshot.aspx'
        v['safer_hidden'] = ' hidden'
    v['ins_liability'] = C['ins_liability'] or ''
    v['ins_hidden'] = '' if C['ins_liability'] else ' hidden'
    v['ins_cargo_html'] = ('<span class="tcell-2">%s<small>%s</small></span>' % (C['ins_cargo'], t['trust_ins_cargo'])
                           if C['ins_cargo'] else '')
    addr = [p for p in (C['street'], '%s, %s %s' % (C['city'], C['region'], C['zip'])) if p and p.strip(', ')]
    v['address_html'] = '<br>'.join(esc(a.strip()) for a in addr)
    v['addr_hidden'] = '' if C['street'] else ' hidden'
    v['contact_enc'] = i18n.CONTACT_ENC
    v['phone_hidden'] = '' if i18n.CONTACT_ENC else ' hidden'
    v['leads_api'] = i18n.LEADS_API
    return v


def todo_list():
    C = i18n.COMPANY
    out = [k for k in ('usdot', 'mc', 'street', 'zip', 'phone', 'ins_liability', 'ins_cargo') if not C[k]]
    if not i18n.CONTACT_ENC:
        out.append('CONTACT_ENC (direct line)')
    return out


# ----------------------------------------------------------------------------
# JSON-LD: Organization, LocalBusiness, three JobPostings, WebSite
# ----------------------------------------------------------------------------
def jsonld(code, path, t):
    C = i18n.COMPANY
    org_id = SITE + '/#organization'
    biz_id = SITE + '/#localbusiness'
    address = {
        '@type': 'PostalAddress',
        'addressLocality': C['city'],
        'addressRegion': C['region'],
        'addressCountry': 'US',
    }
    if C['street']:
        address['streetAddress'] = C['street']
    if C['zip']:
        address['postalCode'] = C['zip']

    identifiers = []
    if C['usdot']:
        identifiers.append({'@type': 'PropertyValue', 'propertyID': 'USDOT', 'value': C['usdot']})
    if C['mc']:
        identifiers.append({'@type': 'PropertyValue', 'propertyID': 'MC', 'value': 'MC-%s' % C['mc']})

    org = {
        '@type': 'Organization',
        '@id': org_id,
        'name': C['legal_name'],
        'legalName': C['legal_name'],
        'url': SITE + '/',
        'logo': SITE + '/assets/logo.png',
        'image': SITE + '/assets/hero-1600.webp',
        'foundingDate': str(C['founded']),
        'address': address,
        'areaServed': {'@type': 'Country', 'name': 'United States'},
        'knowsLanguage': ['en', 'es', 'ru', 'uk', 'ro'],
        'description': t['desc'],
    }
    if identifiers:
        org['identifier'] = identifiers
    if C['phone']:
        org['telephone'] = C['phone']
        org['contactPoint'] = [{
            '@type': 'ContactPoint', 'telephone': C['phone'], 'contactType': 'recruiting',
            'availableLanguage': ['English', 'Spanish', 'Russian', 'Ukrainian', 'Romanian'],
        }]
    if C['same_as']:
        org['sameAs'] = C['same_as']

    biz = {
        '@type': 'LocalBusiness',
        '@id': biz_id,
        'name': C['legal_name'],
        'parentOrganization': {'@id': org_id},
        'url': SITE + path,
        'image': SITE + '/assets/lot-1600.webp',
        'address': address,
        'priceRange': '$$',
        'openingHoursSpecification': [{
            '@type': 'OpeningHoursSpecification',
            'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
            'opens': '00:00', 'closes': '23:59',
        }],
    }
    if C['phone']:
        biz['telephone'] = C['phone']
    if C['geo']:
        biz['geo'] = {'@type': 'GeoCoordinates', 'latitude': C['geo'][0], 'longitude': C['geo'][1]}

    valid = (datetime.date.fromisoformat(TODAY) + datetime.timedelta(days=JOB_DAYS)).isoformat()
    per_mile = {
        '@type': 'MonetaryAmount', 'currency': 'USD',
        'value': {'@type': 'QuantitativeValue', 'minValue': 0.70, 'maxValue': 0.72, 'unitText': 'MILE'},
    }
    pct = {
        '@type': 'MonetaryAmount', 'currency': 'USD',
        'value': {'@type': 'QuantitativeValue', 'minValue': 30, 'maxValue': 32, 'unitText': 'PERCENT'},
    }
    jobs = []
    for ident, title, body, etype, pay in (
        ('otr-solo', t['job_solo_t'], t['pos_solo'], 'FULL_TIME', per_mile),
        ('otr-team', t['job_team_t'], t['pos_team'], 'FULL_TIME', per_mile),
        ('owner-operator', t['job_oo_t'], t['pos_oo'], 'CONTRACTOR', pct),
    ):
        job = {
            '@type': 'JobPosting',
            '@id': SITE + path + '#job-' + ident,
            'title': title,
            'description': '<p>%s</p><p>%s</p>' % (body, t['job_desc_tail']),
            'datePosted': TODAY,
            'validThrough': valid + 'T23:59:59-05:00',
            'employmentType': etype,
            'hiringOrganization': {'@id': org_id},
            'identifier': {'@type': 'PropertyValue', 'name': C['legal_name'], 'value': ident},
            'jobLocation': {'@type': 'Place', 'address': address},
            'applicantLocationRequirements': {'@type': 'Country', 'name': 'USA'},
            'industry': 'Trucking / Freight transportation',
            'occupationalCategory': '53-3032.00',
            'qualifications': t['job_quals'],
            'baseSalary': pay,
            'directApply': True,
            'url': SITE + path + '#apply',
            'inLanguage': code,
        }
        jobs.append(job)

    site = {
        '@type': 'WebSite',
        '@id': SITE + '/#website',
        'url': SITE + '/',
        'name': C['legal_name'],
        'publisher': {'@id': org_id},
        'inLanguage': [c for c, _p, _n, _l in i18n.LANGS],
    }
    graph = {'@context': 'https://schema.org', '@graph': [org, biz, site] + jobs}
    return json.dumps(graph, ensure_ascii=False, indent=1).replace('</', '<\\/')


def legal_jsonld(code, path, sub, t, title):
    doc = {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        'url': SITE + path + sub,
        'name': title,
        'inLanguage': code,
        'dateModified': TODAY,
        'isPartOf': {'@id': SITE + '/#website'},
        'publisher': {'@id': SITE + '/#organization'},
    }
    return json.dumps(doc, ensure_ascii=False, indent=1).replace('</', '<\\/')


# ----------------------------------------------------------------------------
def render(tpl, t, code):
    page = tpl
    for key, val in t.items():
        page = page.replace('{{%s}}' % key, str(val))
    left = re.findall(r'\{\{(\w+)\}\}', page)
    if left:
        raise SystemExit('!! unfilled placeholders in %s: %s' % (code, sorted(set(left))))
    return page


def legal_body(t, prefix, n):
    """pv_1_t / pv_1_d … → <h2>/<p> pairs. A description may hold several
    paragraphs separated by a blank line."""
    out = []
    for i in range(1, n + 1):
        head = t['%s_%d_t' % (prefix, i)]
        body = t['%s_%d_d' % (prefix, i)]
        out.append('    <h2>%s</h2>' % head)
        for para in body.split('\n\n'):
            out.append('    <p>%s</p>' % para.strip())
    return '\n'.join(out)


def main():
    tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    tpl_page = open(os.path.join(HERE, 'page.html'), encoding='utf-8').read()
    langs = i18n.LANGS
    written = []
    urls = []

    base_keys = set(i18n.T['en'])
    for code in i18n.T:
        diff = set(i18n.T[code]) ^ base_keys
        if diff:
            raise SystemExit('!! %s differs from en in keys: %s' % (code, sorted(diff)))

    def alts(sub=''):
        return '\n'.join(
            '    <xhtml:link rel="alternate" hreflang="%s" href="%s%s%s"/>' % (c, SITE, p, sub)
            for c, p, _n, _l in langs
        ) + '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s/%s"/>' % (SITE, sub)

    def add_url(path, sub, prio):
        urls.append(
            '  <url>\n    <loc>%s%s%s</loc>\n%s\n    <lastmod>%s</lastmod>\n'
            '    <priority>%s</priority>\n  </url>' % (SITE, path, sub, alts(sub), TODAY, prio)
        )

    for code, path, _name, locale in langs:
        t = dict(i18n.T[code])
        t['lang'] = code
        t['path'] = path
        t['locale'] = locale
        t['ver'] = VER
        t['today'] = TODAY
        t['mail_enc'] = i18n.MAIL_ENC
        t['d4y_url'] = i18n.D4Y_URL.get(code, i18n.D4Y_URL['en'])
        t['states'] = states_options()
        t['oo_pct'] = i18n.OO_PCT
        t.update(company_vars(t))
        t['phoneblock'] = phoneblock(code, i18n.CONTACT_ENC)

        # -- home --
        t['hreflangs'] = hreflangs(langs)
        t['langswitch'] = switcher(langs, code, t['lang_label'])
        t['jsonld'] = jsonld(code, path, t)
        page = render(tpl, t, code)
        out = os.path.join(ROOT, 'index.html') if path == '/' else os.path.join(ROOT, path.strip('/'), 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8', newline='\n').write(page)
        written.append((code, out, len(page)))
        add_url(path, '', '1.0' if path == '/' else '0.9')

        # -- privacy / terms --
        for sub, prefix, n in (('privacy/', 'pv', 7), ('terms/', 'tm', 6)):
            p = dict(t)
            p['pg_path'] = path + sub
            p['pg_title'] = t[prefix + '_title']
            p['pg_h1'] = t[prefix + '_title']
            p['pg_desc'] = t[prefix + '_desc']
            p['pg_body'] = legal_body(t, prefix, n)
            p['hreflangs'] = hreflangs(langs, sub)
            p['langswitch'] = switcher(langs, code, t['lang_label'], sub)
            p['jsonld'] = legal_jsonld(code, path, sub, t, p['pg_title'])
            page = render(tpl_page, p, code + '/' + sub)
            out = os.path.join(ROOT, path.strip('/'), sub.strip('/'), 'index.html')
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'w', encoding='utf-8', newline='\n').write(page)
            written.append((code, out, len(page)))
            add_url(path, sub, '0.3')

    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
               '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n%s\n</urlset>\n' % '\n'.join(urls))
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(sitemap)

    for code, out, size in written:
        print('%-3s -> %-42s %6d B' % (code, os.path.relpath(out, ROOT), size))
    print('sitemap.xml -> %d urls, lastmod %s' % (len(urls), TODAY))
    todo = todo_list()
    if todo:
        print('TODO Alex (empty in _build/i18n.py COMPANY, rows hidden until filled): ' + ', '.join(todo))
    print('leads endpoint: %s' % i18n.LEADS_API)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--encode':
        print(encode(sys.argv[2]))
    else:
        main()
