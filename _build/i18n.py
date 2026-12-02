# -*- coding: utf-8 -*-
"""Every string on the site, in every language it is published in.

One dictionary per language, identical keys. build.py renders the template
once per language; nothing is translated twice and no page can drift out of
sync with the others.
"""

LANGS = [
    # code, url path, native name, og locale
    ('en', '/',    'English',    'en_US'),
    ('es', '/es/', 'Español',    'es_US'),
    ('ru', '/ru/', 'Русский',    'ru_RU'),
    ('uk', '/uk/', 'Українська', 'uk_UA'),
    ('ro', '/ro/', 'Română',     'ro_RO'),
    ('kk', '/kk/', 'Қазақша',    'kk_KZ'),
]

T = {}

# Where driver applications go. Three mailboxes, each checked against its own
# MX with RCPT TO before being put here (250 = exists; a deliberately fake
# address must come back 550, otherwise the server accepts everything and the
# check proves nothing). The first is the To:, the rest ride as Cc.
#
# They are stored encoded — XOR 42 + base64 — and nowhere in plain text: not in
# the pages, not in this repository, which is public. Harvester bots read HTML
# and source with a regexp; the browser assembles the addresses at the moment
# someone actually uses the form. Regenerate with:
#     python _build/build.py --encode "a@b.com,c@d.com"
MAIL_ENC = 'Q0RMRWpHS1NLRkVNQ1leQ0lZQ0RJBElFRwZOQ1laS15JQmpHS1NLRkVNQ1leQ0lZQ0RJBElFRwZHS1NLRkVNQ1leQ0lZSUVYWmpNR0tDRgRJRUc='


# --- direct line, shown only after the application is filled in -------------
# Alex's rule (2026-12-02): no personal phone or personal data of the owner may
# be reachable from the pages. Only a company line may ever go here.
# The number is a personal one, so it is never written out in plain text: not in
# the HTML, not here in the repository (this repo is public). What is stored is
# the pair "name|digits" XOR-ed with 42 and base64-encoded; the page decodes it
# in JavaScript at the moment the driver submits the form. Harvester bots read
# HTML with a regexp and do not run scripts or submit forms, so there is nothing
# for them to pick up. Empty CONTACT_ENC = no block at all.
CONTACT_ENC = ''   # the owner's personal line: taken off the site in d0a69a8 (spam), stays off until
                   # Alex decides otherwise. A company line goes into COMPANY['phone'] below instead.
                   # To re-enable:  python3 _build/build.py --encode "Name, Owner|9175551234"


# --- where the forms post ---------------------------------------------------
# One constant. The driver application and the shipper quote request are sent
# here as JSON (contract: docs/leads-api.md). If the endpoint does not answer,
# the browser falls back to the mailto flow above, so nothing is ever lost.
# Alternative without the TMS: deploy _build/worker/ to Cloudflare and put the
# worker's URL here instead.
LEADS_API = 'https://app.mayalogisticsinc.com/api/leads'


# --- company facts: trust block + JSON-LD ----------------------------------
# Rendered on every page and inside the Organization / LocalBusiness /
# JobPosting structured data. An empty string = that row is hidden and the
# field is left out of the JSON-LD; build.py prints what is still empty.
COMPANY = dict(
    legal_name='Maya Logistics Inc',
    founded=2007,
    usdot='1708530',        # USDOT (open FMCSA data, relayed by Alex's session 2026-12-02)
    mc='626911',            # MC number (from Alex, 2026-12-02), shown as MC-626911
    street='',              # TODO Alex: street address of the office / yard
    city='Cleveland',
    region='TN',
    zip='',                 # TODO Alex: ZIP, e.g. '37311'
    phone='',               # TODO Alex: company line in E.164, e.g. '+14235550123' — goes into JSON-LD;
                            #            the trust-block phone row shows CONTACT_ENC (above) and stays hidden while it is empty
    ins_liability='',       # TODO Alex: auto liability limit as text, e.g. '$1,000,000'
    ins_cargo='',           # TODO Alex: cargo limit as text, e.g. '$100,000'
    geo=None,               # optional: (lat, lon) of the office for LocalBusiness, e.g. (35.1595, -84.8766)
    same_as=[],             # optional: public profiles, e.g. ['https://www.linkedin.com/company/…']
)

# Owner-operator percentage shown in the terms block. Taken from the existing
# "30–34% of gross" wording on the site.
# TODO Alex: confirm — 30–34% is the company-driver percentage plan; an
# owner-operator lease is usually quoted the other way round (85–90% to the
# truck). Change the text here, it flows into all six languages.
OO_PCT = '30–34%'

# Where "our dispatchers train at Dispatch4You" points, by site language.
D4Y_URL = {
    'en': 'https://dispatch4you.com/en/',
    'ru': 'https://dispatch4you.com/',
    'uk': 'https://dispatch4you.com/',
}

PHONE_TEXT = {
    'en': ('Prefer to call?', 'Call about your application any time.'),
    'es': ('¿Prefiere llamar?', 'Llame por su solicitud cuando quiera.'),
    'ru': ('Хотите позвонить?', 'По анкете можно звонить в любое время.'),
    'uk': ('Хочете зателефонувати?', 'Щодо анкети телефонуйте будь-коли.'),
    'ro': ('Preferați să sunați?', 'Sunați oricând în legătură cu formularul.'),
    'kk': ('Қоңырау шалғыңыз келе ме?', 'Сауалнама бойынша кез келген уақытта қоңырау шалыңыз.'),
}


# ============================== ENGLISH ==============================
T['en'] = dict(
    title="Maya Logistics Inc | CDL-A Jobs | Hiring Truck Drivers — 48 States",
    desc="Maya Logistics Inc is hiring CDL Class A drivers and owner-operators. Top pay 70–72¢ per mile or 30–34% of gross, new 2026 trucks, dry van and power only, all 48 states, dispatch in five languages.",
    og_title="Maya Logistics Inc — Hiring CDL Class A Drivers",
    og_desc="70–72¢ per mile or 30–34% of gross. New 2026 trucks, dry van and power only, all 48 states, dispatch in five languages.",

    nav_menu="Menu",
    nav_positions="Positions",
    nav_pay="Pay",
    nav_req="Requirements",
    nav_platform="Platform",
    nav_company="Company",
    lang_label="Language",

    cta_apply="Become a driver",
    cta_freight="I have freight to move",
    cta_write="Email us",

    hero_eyebrow="Maya Logistics Inc — USA trucking company",
    hero_h1="We're hiring <em>CDL-A drivers</em> and owner-operators.",
    hero_lead="Dry van and power only across all 48 states, run on our own authority since 2007. Two pay plans to choose from, new 2026 trucks, and a dispatcher who actually speaks your language — around the clock.",
    chip_cpm="Top pay <b>70–72¢</b> per mile",
    chip_pct="or <b>30–34%</b> of gross",
    chip_trucks="New <b>2026</b> trucks",
    chip_states="<b>48</b> states",

    pos_eyebrow="Driving positions",
    pos_h2="Pick the way you want to run.",
    pos_lead="Same freight, same dispatch, same 48 states — the difference is how you drive it and how you get paid.",
    pos_solo="You and the truck, coast to coast. Steady miles on 53' dry van and power only loads, paid per mile or on percentage.",
    pos_team="Run as a two-driver team and keep the truck moving. Longer runs, more miles a week, split the way you agree.",
    pos_oo="Bring your own truck under our authority, or pull our trailers power-only. Percentage pay, no forced dispatch.",
    pos_solo_alt="Tractor with a dry van trailer on an evening highway",
    pos_team_alt="Tractor-trailer parked at sunset",
    pos_oo_alt="Tractor on a desert interstate with the American flag",

    pay_eyebrow="Pay &amp; equipment",
    pay_h2="What you get for <em>driving with Maya</em>.",
    pay_lead="No fine print games: you choose the pay plan before you start, and it does not change because the week was slow.",
    pay_cpm_t="Per mile",
    pay_cpm_d="Top pay per mile for company drivers on dry van and power only freight.",
    pay_pct_t="Of gross",
    pay_pct_d="Prefer percentage? Take a share of what the load actually pays instead.",
    pay_new_t="New trucks",
    pay_new_d="New tractors joining the fleet this year, pulling 53' dry vans.",
    pay_lang_t="Languages on dispatch",
    pay_lang_d="English, Spanish, Ukrainian, Russian and Romanian — talk the way you think.",
    pay_disp_t="Your own dispatcher",
    pay_disp_d="One person who knows you and your truck — not a queue and a ticket number. On call 24/7 for loads in transit.",
    pay_eld_t="ELD, no paper logs",
    pay_eld_d="Every unit is ELD-equipped. Hours and location come off the truck itself, so nobody argues about the clock.",
    pay_eq_t="Dry van &amp; power only",
    pay_eq_d="53-foot vans and power-only runs. General freight, no hazmat — no endorsements to chase.",
    pay_48_t="All 48 states",
    pay_48_d="Real coast-to-coast miles. Tell us the area you want to run and we plan around it.",

    req_eyebrow="Requirements",
    req_h2="What you need to start.",
    req_lead="Short list, and we go through it with you on the first call.",
    req_1_t="Class A CDL", req_1_d="Valid, current, issued in any state.",
    req_2_t="DOT medical card", req_2_d="In date on the day you start.",
    req_3_t="Authorized to work in the U.S.", req_3_d="Documents ready for the file.",
    req_4_t="Acceptable driving record", req_4_d="MVR and DOT record we can run before you hit the road.",
    req_5_t="Ready for OTR", req_5_d="Comfortable running the lower 48 and staying out on the road.",
    req_alt="Tractor on a highway through red rock country",

    apply_eyebrow="Driver application",
    apply_h2="Tell us about yourself.",
    apply_lead="Two short steps, and we call you back the same business day. The application goes straight to our dispatch system; if the connection fails, the form turns into an e-mail you can send from Gmail or your mail app.",
    apply_direct="Prefer to write directly?",
    apply_subject="Driver application — Maya Logistics",
    apply_ready="Your application is ready",
    f_name="Full name", f_phone="Phone", f_email="E-mail", f_pos="Position",
    f_cdl="CDL state",
    f_msg="Anything we should know", f_send="Send application",
    f_privacy="We use what you send only to contact you about driving with Maya Logistics.",

    comp_eyebrow="About Maya",
    comp_h2="A carrier, not a middleman.",
    comp_p1="Maya Logistics Inc is an asset-based motor carrier based in Cleveland, Tennessee. We have held our own for-hire interstate authority since 2007 and we run our own trucks with our own drivers — nothing gets re-brokered to somebody else.",
    comp_p2="Dispatch is in-house and works around the clock, so the answer a driver gets and the answer a customer gets are the same answer.",
    comp_since="On the road since", comp_states="States covered", comp_desk="Dispatch desk",
    comp_alt="Tractors lined up on a terminal lot",

    ship_eyebrow="Shippers &amp; brokers",
    ship_h2="Need a truck covered?",
    ship_lead="Send the lane, the commodity, the weight and the pickup window — you get a rate and a truck the same business day, from a carrier that owns the equipment.",
    ship_t1="53' dry van", ship_t2="Power only", ship_t3="Full truckload",
    ship_t4="48 states", ship_t5="ELD tracking on every unit",
    ship_btn="Email a quote request",
    ship_packet="Setting us up? Ask and our full carrier packet goes straight to your compliance team, with your company added as certificate holder.",

    plat_eyebrow="Our technology",
    plat_h2="The dispatch office that runs Maya — <em>built in-house</em>.",
    plat_p1="Most carriers our size run on spreadsheets, paper folders and three group chats. We wrote our own dispatch system instead. Every load, rate confirmation, document, truck position and invoice lives in one place.",
    plat_p2="That is why the answer a driver gets, the answer a broker gets and the number on the invoice are always the same number — nobody is retyping anything from memory.",
    plat_btn="Open the portal",
    win_overview="Overview", win_loads="Loads", win_trucks="Trucks", win_files="Files",
    win_brokers="Brokers", win_tolls="Tolls", win_finance="Finance",
    win_gross="Gross", win_rpm="Rate / mi", win_transit="In transit", win_miles="Miles",
    win_r1="Dallas, TX · free", win_r2="→ Dallas, TX · loaded",
    win_r3="→ Phoenix, AZ · loaded", win_r4="Houston, TX · free",

    f1_t="One board for the whole fleet",
    f1_d="Gross and net for the period, rate per mile, who is loaded and who is empty — plus a day-by-day timeline of every truck: where it sat, where it went, when it frees up.",
    f2_t="Rate con in, load out",
    f2_d="Drop the PDF or a photo of the rate confirmation. The system reads the broker, the rate, the stops, the dates and the miles, then fills the load in by itself.",
    f3_t="Profit known before we book",
    f3_d="Every truck carries its own numbers — fuel mileage, driver pay, truck payment, insurance, permits. Attach a load and you see rate per mile, costs and what is actually left.",
    f4_t="Live tracking from the ELD",
    f4_d="The whole fleet on one map: who is driving, who is on duty, who is parked, and the miles left to delivery. A link to a single truck can go to a customer — they see that truck only.",
    f5_t="Documents that file themselves",
    f5_d="Rate cons, BOLs, PODs, registrations and insurance sorted by truck and by load. A driver photographs a document on the phone and it lands on the right load.",
    f6_t="Broker check before the wheels turn",
    f6_d="An MC number goes into the FMCSA registry check: is the authority active, is the insurance on file, how long in business — next to our own record of how they paid last time.",
    f7_t="Tolls priced for a truck",
    f7_d="Route options with toll roads costed for a five-axle rig, so the price of the road sits in the load's numbers instead of showing up as a surprise at the end of the month.",
    f8_t="Invoicing, and who owes what",
    f8_d="A delivered load becomes an invoice with the BOL and POD attached in one PDF. The list shows what is invoiced, what is paid, and what is overdue — by how many days.",

    who_drv_t="What it gives our drivers",
    who_drv_1="Pickup address, contacts and appointment times one tap away — no calling dispatch to ask.",
    who_drv_2="Photograph the BOL or POD from the phone; it attaches itself and nobody chases you for paperwork.",
    who_drv_3="Pay is figured from the same load numbers you can see, so settlement day holds no surprises.",
    who_drv_4="Documents with an expiry date — CDL, medical card — get flagged before they lapse.",
    who_cus_t="What it gives our customers",
    who_cus_1="A tracking link for your load, showing that truck on a live map — no account, no login.",
    who_cus_2="ETAs computed from the truck's own position and hours, not from an optimistic guess.",
    who_cus_3="The invoice packet arrives complete the first time — invoice, rate con, BOL and POD in one PDF.",
    who_cus_4="One dispatcher who has the whole load history in front of them when you call.",

    cta_h2="Ready to roll with us?",
    cta_lead="Send the application and we will call you back the same business day.",

    foot_about="Asset-based dry van and power only carrier. Cleveland, Tennessee — running all 48 states since 2007.",
    foot_drivers="Drivers", foot_company="Company",
    foot_rights="All rights reserved.", foot_place="Cleveland, Tennessee, USA",

    mbox_title="Write to us", mbox_close="Close", mbox_copy="Copy", mbox_done="Copied",
    mbox_gmail="Open in Gmail", mbox_app="Mail app", mbox_copy_letter="Copy the message",
    mbox_letter="Message", mbox_no_app="No mail app opened. The message is already copied — paste it into your email, or use “Open in Gmail”.",
    mbox_note="Copied to the clipboard.",
)

# ============================== РУССКИЙ ==============================
T['ru'] = dict(
    title="Maya Logistics Inc — работа для водителей CDL класса A по 48 штатам",
    desc="Maya Logistics Inc набирает водителей CDL класса A и owner-operator. 70–72¢ за милю или 30–34% от гросса, новые траки 2026, dry van и power only, все 48 штатов, диспетчер говорит по-русски.",
    og_title="Maya Logistics Inc — набор водителей CDL класса A",
    og_desc="70–72¢ за милю или 30–34% от гросса. Новые траки 2026, dry van и power only, 48 штатов, диспетчер говорит по-русски.",

    nav_menu="Меню",
    nav_positions="Вакансии",
    nav_pay="Оплата",
    nav_req="Требования",
    nav_platform="Платформа",
    nav_company="О компании",
    lang_label="Язык",

    cta_apply="Хочу работать",
    cta_freight="У меня есть груз",
    cta_write="Написать нам",

    hero_eyebrow="Maya Logistics Inc — американский перевозчик",
    hero_h1="Набираем <em>водителей CDL-A</em> и owner-operator.",
    hero_lead="Dry van и power only по всем 48 штатам, работаем под своим авторити с 2007 года. Два варианта оплаты на выбор, новые траки 2026 года и диспетчер, который говорит на вашем языке — круглые сутки.",
    chip_cpm="До <b>70–72¢</b> за милю",
    chip_pct="или <b>30–34%</b> от гросса",
    chip_trucks="Новые траки <b>2026</b>",
    chip_states="<b>48</b> штатов",

    pos_eyebrow="Вакансии",
    pos_h2="Выбирайте, как хотите работать.",
    pos_lead="Грузы, диспетчер и 48 штатов — одни и те же. Разница только в том, как вы едете и как получаете деньги.",
    pos_solo="Вы и трак, от побережья до побережья. Стабильные мили на dry van и power only, оплата за милю или процентом.",
    pos_team="Работа в паре — трак почти не стоит. Длинные рейсы, больше миль за неделю, деление по вашей договорённости.",
    pos_oo="Свой трак под наше авторити или наши трейлеры на power only. Оплата процентом, без принудительной диспетчеризации.",
    pos_solo_alt="Тягач с сухим ваном на вечерней трассе",
    pos_team_alt="Тягач с прицепом на закате",
    pos_oo_alt="Тягач на трассе в пустыне и флаг США",

    pay_eyebrow="Оплата и техника",
    pay_h2="Что вы получаете <em>у Maya</em>.",
    pay_lead="Без игр мелким шрифтом: вариант оплаты выбираете до выхода на линию, и он не меняется из-за того, что неделя вышла слабая.",
    pay_cpm_t="За милю",
    pay_cpm_d="Максимальная ставка за милю для водителей компании на dry van и power only.",
    pay_pct_t="От гросса",
    pay_pct_d="Удобнее процент? Берите долю от того, сколько реально заплатили за груз.",
    pay_new_t="Новые траки",
    pay_new_d="Новые тягачи, которые заходят в парк в этом году, с ванами 53 фута.",
    pay_lang_t="Языков в диспетчерской",
    pay_lang_d="Английский, испанский, украинский, русский, румынский — говорите как думаете.",
    pay_disp_t="Свой диспетчер",
    pay_disp_d="Один человек, который знает вас и вашу машину, — а не очередь и номер заявки. По грузам в рейсе на связи 24/7.",
    pay_eld_t="ELD, без бумажных логов",
    pay_eld_d="ELD на каждой машине. Часы и координаты идут с самого трака — спорить о времени не приходится.",
    pay_eq_t="Dry van и power only",
    pay_eq_d="Ваны 53 фута и рейсы power only. Генеральные грузы, без хазмата — доп. эндорсменты не нужны.",
    pay_48_t="Все 48 штатов",
    pay_48_d="Настоящие мили от океана до океана. Скажите, в каком районе хотите ходить, — будем планировать вокруг этого.",

    req_eyebrow="Требования",
    req_h2="Что нужно, чтобы начать.",
    req_lead="Список короткий, и мы пройдём по нему вместе на первом же созвоне.",
    req_1_t="CDL класса A", req_1_d="Действующий, любого штата.",
    req_2_t="Медкарта DOT", req_2_d="Актуальная на день выхода на линию.",
    req_3_t="Разрешение на работу в США", req_3_d="Документы должны быть готовы в файл.",
    req_4_t="Нормальная история вождения", req_4_d="MVR и записи DOT, которые мы проверим до рейса.",
    req_5_t="Готовность к OTR", req_5_d="Спокойно относитесь к длинным рейсам по 48 штатам.",
    req_alt="Тягач на трассе среди красных скал",

    apply_eyebrow="Анкета водителя",
    apply_h2="Расскажите о себе.",
    apply_lead="Два коротких шага — и мы перезвоним в тот же рабочий день. Анкета уходит прямо в нашу диспетчерскую систему; если связи нет, форма превратится в письмо, которое можно отправить из Gmail или почтовой программы.",
    apply_direct="Проще написать напрямую?",
    apply_subject="Анкета водителя — Maya Logistics",
    apply_ready="Анкета готова",
    f_name="Имя и фамилия", f_phone="Телефон", f_email="E-mail", f_pos="Позиция",
    f_cdl="Штат CDL",
    f_msg="Что ещё нам стоит знать", f_send="Отправить анкету",
    f_privacy="Данные из анкеты используем только для связи по работе в Maya Logistics.",

    comp_eyebrow="О компании",
    comp_h2="Перевозчик, а не посредник.",
    comp_p1="Maya Logistics Inc — американский перевозчик со своим парком, база в Кливленде, штат Теннесси. Своё авторити на межштатные перевозки у нас с 2007 года, ездим на своих траках со своими водителями — никому ничего не перепродаём.",
    comp_p2="Диспетчерская своя и работает круглые сутки, поэтому водитель и заказчик слышат один и тот же ответ.",
    comp_since="На дороге с", comp_states="Штатов", comp_desk="Диспетчерская",
    comp_alt="Тягачи на стоянке терминала",

    ship_eyebrow="Грузовладельцам и брокерам",
    ship_h2="Нужно закрыть трак?",
    ship_lead="Пришлите маршрут, тип груза, вес и окно погрузки — получите ставку и трак в тот же рабочий день, от перевозчика, у которого своя техника.",
    ship_t1="Сухой ван 53'", ship_t2="Power only", ship_t3="Полная загрузка",
    ship_t4="48 штатов", ship_t5="ELD на каждой машине",
    ship_btn="Написать про ставку",
    ship_packet="Нужен сетап? Попросите — полный пакет перевозчика уйдёт прямо вашему комплаенсу, вашу компанию впишем держателем сертификата.",

    plat_eyebrow="Наши технологии",
    plat_h2="Диспетчерская, которую мы <em>написали сами</em>.",
    plat_p1="Компании нашего размера обычно живут на таблицах, папках с бумагами и трёх чатах. Мы вместо этого сделали свою диспетчерскую систему: каждый груз, рейт-кон, документ, положение трака и инвойс лежат в одном месте.",
    plat_p2="Поэтому ответ, который слышит водитель, ответ, который слышит брокер, и цифра в инвойсе — это одна и та же цифра. Никто ничего не переписывает по памяти.",
    plat_btn="Открыть портал",
    win_overview="Обзор", win_loads="Грузы", win_trucks="Траки", win_files="Файлы",
    win_brokers="Брокеры", win_tolls="Толлы", win_finance="Финансы",
    win_gross="Рейт", win_rpm="За милю", win_transit="В работе", win_miles="Мили",
    win_r1="Даллас, TX · свободен", win_r2="→ Даллас, TX · везёт",
    win_r3="→ Финикс, AZ · везёт", win_r4="Хьюстон, TX · свободен",

    f1_t="Весь парк на одном экране",
    f1_d="Рейт и чистыми за период, ставка за милю, кто гружёный, а кто пустой. Плюс лента по дням на каждый трак: где стоял, куда ехал, когда освободится.",
    f2_t="Кинул рейт-кон — получил груз",
    f2_d="Перетащите PDF или фото рейт-кона. Система сама вычитывает брокера, ставку, точки, даты и мили и заполняет карточку груза.",
    f3_t="Прибыль видно до того, как взяли груз",
    f3_d="У каждого трака свои цифры: расход, оплата водителя, платёж за машину, страховка, пермиты. Прицепили груз — сразу видно ставку за милю, расходы и что останется.",
    f4_t="Живой трекинг с ELD",
    f4_d="Весь парк на одной карте: кто едет, кто на дежурстве, кто стоит, сколько миль осталось до выгрузки. Ссылку на один трак можно отдать заказчику — он увидит только его.",
    f5_t="Документы раскладываются сами",
    f5_d="Рейт-коны, BOL, POD, регистрации и страховки — по тракам и по грузам. Водитель фотографирует документ с телефона, и он попадает к нужному грузу.",
    f6_t="Проверка брокера до выезда",
    f6_d="Номер MC уходит в реестр FMCSA: действует ли авторити, есть ли страховка, сколько лет на рынке. Рядом — наша собственная история, как этот брокер платил в прошлый раз.",
    f7_t="Толлы посчитаны под трак",
    f7_d="Варианты маршрута с платными дорогами по тарифу пятиосной машины — стоимость дороги сразу в экономике груза, а не сюрпризом в конце месяца.",
    f8_t="Инвойсы и кто сколько должен",
    f8_d="Выгруженный груз превращается в инвойс с приложенными BOL и POD одним PDF. В списке видно, что выставлено, что оплачено, а что просрочено и на сколько дней.",

    who_drv_t="Что это даёт нашим водителям",
    who_drv_1="Адрес, контакты и время появления — в одно касание, звонить диспетчеру не нужно.",
    who_drv_2="Сфотографировал BOL или POD с телефона — он прикрепился сам, за бумагами никто не бегает.",
    who_drv_3="Оплата считается по тем же цифрам груза, которые вы видите: в день расчёта сюрпризов нет.",
    who_drv_4="Документы со сроком — CDL, медкарта — подсвечиваются заранее, пока не просрочены.",
    who_cus_t="Что это даёт нашим заказчикам",
    who_cus_1="Ссылка на ваш груз с траком на живой карте — без регистрации и логина.",
    who_cus_2="ETA считается по реальному положению трака и его часам, а не по оптимистичной прикидке.",
    who_cus_3="Пакет на оплату приходит полным с первого раза: инвойс, рейт-кон, BOL и POD одним PDF.",
    who_cus_4="Один диспетчер, у которого при вашем звонке перед глазами вся история груза.",

    cta_h2="Готовы выйти на линию?",
    cta_lead="Отправьте анкету — перезвоним в тот же рабочий день.",

    foot_about="Свой парк: сухой ван и power only. Кливленд, штат Теннесси — работаем по всем 48 штатам с 2007 года.",
    foot_drivers="Водителям", foot_company="Компания",
    foot_rights="Все права защищены.", foot_place="Кливленд, Теннесси, США",

    mbox_title="Написать нам", mbox_close="Закрыть", mbox_copy="Скопировать", mbox_done="Готово",
    mbox_gmail="Открыть в Gmail", mbox_app="Почтовая программа", mbox_copy_letter="Скопировать письмо",
    mbox_letter="Текст письма", mbox_no_app="Почтовая программа не открылась. Письмо уже скопировано — вставьте его в свою почту или нажмите «Открыть в Gmail».",
    mbox_note="Скопировано в буфер обмена.",
)

# ============================== ESPAÑOL ==============================
T['es'] = dict(
    title="Maya Logistics Inc | Empleo CDL-A | Contratamos camioneros — 48 estados",
    desc="Maya Logistics Inc contrata conductores CDL Clase A y owner-operators. Pago de 70–72¢ por milla o 30–34% del bruto, camiones nuevos 2026, dry van y power only, los 48 estados, despacho en cinco idiomas.",
    og_title="Maya Logistics Inc — Contratamos conductores CDL Clase A",
    og_desc="70–72¢ por milla o 30–34% del bruto. Camiones nuevos 2026, dry van y power only, los 48 estados, despacho en cinco idiomas.",

    nav_menu="Menú",
    nav_positions="Vacantes",
    nav_pay="Pago",
    nav_req="Requisitos",
    nav_platform="Plataforma",
    nav_company="La empresa",
    lang_label="Idioma",

    cta_apply="Quiero manejar",
    cta_freight="Tengo carga",
    cta_write="Escríbenos",

    hero_eyebrow="Maya Logistics Inc — transportista estadounidense",
    hero_h1="Contratamos <em>conductores CDL-A</em> y owner-operators.",
    hero_lead="Dry van y power only por los 48 estados, con autoridad propia desde 2007. Dos planes de pago a elegir, camiones nuevos 2026 y un despachador que de verdad habla tu idioma — a cualquier hora.",
    chip_cpm="Hasta <b>70–72¢</b> por milla",
    chip_pct="o <b>30–34%</b> del bruto",
    chip_trucks="Camiones nuevos <b>2026</b>",
    chip_states="<b>48</b> estados",

    pos_eyebrow="Vacantes de conductor",
    pos_h2="Elige cómo quieres rodar.",
    pos_lead="La misma carga, el mismo despacho, los mismos 48 estados: la diferencia está en cómo manejas y en cómo cobras.",
    pos_solo="Tú y el camión, de costa a costa. Millas constantes en dry van de 53 pies y power only, con pago por milla o por porcentaje.",
    pos_team="Manejen en pareja y el camión casi no se detiene. Viajes más largos, más millas por semana y el reparto que ustedes acuerden.",
    pos_oo="Trae tu camión bajo nuestra autoridad o jala nuestras cajas en power only. Pago por porcentaje, sin despacho forzado.",
    pos_solo_alt="Tractocamión con caja seca en la carretera al atardecer",
    pos_team_alt="Tractocamión con remolque al atardecer",
    pos_oo_alt="Tractocamión en una carretera del desierto con la bandera de Estados Unidos",

    pay_eyebrow="Pago y equipo",
    pay_h2="Lo que ganas <em>manejando con Maya</em>.",
    pay_lead="Sin letra chica: el plan de pago lo eliges antes de empezar y no cambia porque la semana haya salido floja.",
    pay_cpm_t="Por milla",
    pay_cpm_d="Pago máximo por milla para conductores de la compañía en carga dry van y power only.",
    pay_pct_t="Del bruto",
    pay_pct_d="¿Prefieres porcentaje? Llévate una parte de lo que la carga paga de verdad.",
    pay_new_t="Camiones nuevos",
    pay_new_d="Tractocamiones nuevos que entran a la flota este año, con cajas secas de 53 pies.",
    pay_lang_t="Idiomas en el despacho",
    pay_lang_d="Inglés, español, ucraniano, ruso y rumano: habla como piensas.",
    pay_disp_t="Tu propio despachador",
    pay_disp_d="Una persona que te conoce a ti y a tu camión, no una fila y un número de ticket. Disponible 24/7 para la carga en ruta.",
    pay_eld_t="ELD, sin bitácoras de papel",
    pay_eld_d="Todas las unidades traen ELD. Las horas y la ubicación salen del propio camión, así que nadie discute el reloj.",
    pay_eq_t="Dry van y power only",
    pay_eq_d="Cajas de 53 pies y viajes power only. Carga general, sin materiales peligrosos: no hay endosos que perseguir.",
    pay_48_t="Los 48 estados",
    pay_48_d="Millas reales de costa a costa. Dinos por qué zona quieres rodar y planeamos alrededor de eso.",

    req_eyebrow="Requisitos",
    req_h2="Lo que necesitas para empezar.",
    req_lead="La lista es corta y la repasamos contigo en la primera llamada.",
    req_1_t="CDL Clase A", req_1_d="Vigente, de cualquier estado.",
    req_2_t="Tarjeta médica DOT", req_2_d="Vigente el día en que empiezas.",
    req_3_t="Permiso para trabajar en EE. UU.", req_3_d="Documentos listos para el expediente.",
    req_4_t="Historial de manejo aceptable", req_4_d="MVR y registro DOT que revisamos antes de salir a ruta.",
    req_5_t="Disposición para OTR", req_5_d="Cómodo rodando por los 48 estados y quedándote en carretera.",
    req_alt="Tractocamión en una carretera entre formaciones de roca roja",

    apply_eyebrow="Solicitud de conductor",
    apply_h2="Cuéntanos de ti.",
    apply_lead="Dos pasos cortos y te llamamos el mismo día hábil. La solicitud va directo a nuestro sistema de despacho; si falla la conexión, el formulario se convierte en un correo que puedes enviar desde Gmail o tu programa de correo.",
    apply_direct="¿Prefieres escribir directo?",
    apply_subject="Solicitud de conductor — Maya Logistics",
    apply_ready="Tu solicitud está lista",
    f_name="Nombre completo", f_phone="Teléfono", f_email="Correo", f_pos="Puesto",
    f_cdl="Estado del CDL",
    f_msg="Algo más que debamos saber", f_send="Enviar solicitud",
    f_privacy="Usamos lo que nos envías únicamente para contactarte sobre manejar con Maya Logistics.",

    comp_eyebrow="Sobre Maya",
    comp_h2="Transportista, no intermediario.",
    comp_p1="Maya Logistics Inc es un transportista con flota propia, con base en Cleveland, Tennessee. Tenemos autoridad interestatal propia desde 2007 y rodamos con nuestros camiones y nuestros conductores: no revendemos la carga a nadie.",
    comp_p2="El despacho es nuestro y trabaja las 24 horas, así que la respuesta que recibe el conductor y la que recibe el cliente son la misma respuesta.",
    comp_since="En la carretera desde", comp_states="Estados", comp_desk="Despacho",
    comp_alt="Tractocamiones formados en el patio de la terminal",

    ship_eyebrow="Embarcadores y brokers",
    ship_h2="¿Necesita cubrir un camión?",
    ship_lead="Envíe la ruta, la mercancía, el peso y la ventana de carga: recibe tarifa y camión el mismo día hábil, de un transportista dueño de su equipo.",
    ship_t1="Dry van de 53'", ship_t2="Power only", ship_t3="Carga completa",
    ship_t4="48 estados", ship_t5="Rastreo ELD en cada unidad",
    ship_btn="Pedir una tarifa por correo",
    ship_packet="¿Nos va a dar de alta? Pídalo y el paquete completo del transportista llega directo a su área de cumplimiento, con su empresa agregada como titular del certificado.",

    plat_eyebrow="Nuestra tecnología",
    plat_h2="La oficina de despacho de Maya, <em>hecha en casa</em>.",
    plat_p1="La mayoría de los transportistas de nuestro tamaño trabajan con hojas de cálculo, carpetas de papel y tres chats de grupo. Nosotros escribimos nuestro propio sistema de despacho: cada carga, rate confirmation, documento, posición del camión y factura vive en un solo lugar.",
    plat_p2="Por eso la respuesta que recibe el conductor, la que recibe el broker y la cifra de la factura son siempre la misma cifra: nadie está copiando nada de memoria.",
    plat_btn="Abrir el portal",
    win_overview="Resumen", win_loads="Cargas", win_trucks="Camiones", win_files="Archivos",
    win_brokers="Brokers", win_tolls="Peajes", win_finance="Finanzas",
    win_gross="Bruto", win_rpm="Por milla", win_transit="En ruta", win_miles="Millas",
    win_r1="Dallas, TX · libre", win_r2="→ Dallas, TX · cargado",
    win_r3="→ Phoenix, AZ · cargado", win_r4="Houston, TX · libre",

    f1_t="Toda la flota en una pantalla",
    f1_d="Bruto y neto del periodo, tarifa por milla, quién va cargado y quién está vacío. Además, una línea de tiempo diaria de cada camión: dónde estuvo, a dónde fue y cuándo se desocupa.",
    f2_t="Entra el rate con, sale la carga",
    f2_d="Arrastre el PDF o la foto del rate confirmation. El sistema lee el broker, la tarifa, las paradas, las fechas y las millas, y llena la carga solo.",
    f3_t="La ganancia se ve antes de tomar la carga",
    f3_d="Cada camión trae sus propios números: rendimiento, pago al conductor, mensualidad, seguro, permisos. Al asignar una carga aparece la tarifa por milla, los costos y lo que realmente queda.",
    f4_t="Rastreo en vivo desde el ELD",
    f4_d="Toda la flota en un mapa: quién maneja, quién está en servicio, quién está parado y cuántas millas faltan para la entrega. El enlace de un camión se le puede pasar al cliente, que verá solo ese camión.",
    f5_t="Documentos que se archivan solos",
    f5_d="Rate cons, BOL, POD, tarjetas de circulación y seguros ordenados por camión y por carga. El conductor fotografía el documento con el teléfono y este llega a la carga correcta.",
    f6_t="Revisión del broker antes de rodar",
    f6_d="El número MC va al registro de la FMCSA: si la autoridad está activa, si el seguro está en archivo, cuántos años lleva operando — junto a nuestro propio historial de cómo pagó la última vez.",
    f7_t="Peajes calculados para camión",
    f7_d="Opciones de ruta con las casetas costeadas para una unidad de cinco ejes, de modo que el precio del camino ya está en los números de la carga y no aparece como sorpresa a fin de mes.",
    f8_t="Facturación y quién debe qué",
    f8_d="Una carga entregada se convierte en factura con el BOL y el POD adjuntos en un solo PDF. La lista muestra qué está facturado, qué está pagado y qué está vencido, y por cuántos días.",

    who_drv_t="Lo que le da a nuestros conductores",
    who_drv_1="Dirección de carga, contactos y horarios de cita a un toque: no hay que llamar al despacho para preguntar.",
    who_drv_2="Fotografía el BOL o el POD desde el teléfono; se adjunta solo y nadie te persigue por el papeleo.",
    who_drv_3="El pago se calcula con los mismos números de la carga que tú ves, así que el día de liquidación no hay sorpresas.",
    who_drv_4="Los documentos con vencimiento — CDL, tarjeta médica — se marcan antes de que caduquen.",
    who_cus_t="Lo que le da a nuestros clientes",
    who_cus_1="Un enlace de rastreo de su carga que muestra ese camión en un mapa en vivo: sin cuenta y sin contraseña.",
    who_cus_2="ETA calculado con la posición y las horas reales del camión, no con un cálculo optimista.",
    who_cus_3="El paquete de cobro llega completo a la primera: factura, rate con, BOL y POD en un solo PDF.",
    who_cus_4="Un despachador que, cuando usted llama, tiene delante todo el historial de la carga.",

    cta_h2="¿Listo para rodar con nosotros?",
    cta_lead="Envíe la solicitud y le devolvemos la llamada el mismo día hábil.",

    foot_about="Transportista con flota propia: dry van y power only. Cleveland, Tennessee — por los 48 estados desde 2007.",
    foot_drivers="Conductores", foot_company="Empresa",
    foot_rights="Todos los derechos reservados.", foot_place="Cleveland, Tennessee, EE. UU.",

    mbox_title="Escríbenos", mbox_close="Cerrar", mbox_copy="Copiar", mbox_done="Copiado",
    mbox_gmail="Abrir en Gmail", mbox_app="Programa de correo", mbox_copy_letter="Copiar el mensaje",
    mbox_letter="Texto del mensaje", mbox_no_app="No se abrió ningún programa de correo. El mensaje ya está copiado: péguelo en su correo o use «Abrir en Gmail».",
    mbox_note="Copiado al portapapeles.",
)


# ============================================================================
# 2026-12 additions: trust block, owner-operator terms, two-step application,
# shipper quote form, legal pages, job postings. Same keys in every language;
# build.py refuses to run if a language is missing one.
# ============================================================================
T['en'].update(dict(
    nav_shippers="Shippers",

    trust_eyebrow="Verified carrier",
    trust_h2="Check us before you call.",
    trust_lead="Our authority, insurance and safety record are public. Look us up on the FMCSA register — the numbers below are the ones to search by.",
    trust_usdot="USDOT number", trust_mc="MC number",
    trust_ins="Insurance", trust_ins_liab="auto liability", trust_ins_cargo="cargo",
    trust_since="In business since", trust_years="{n} years under our own authority",
    trust_addr="Office", trust_phone="Phone", trust_phone_show="Show the number",
    trust_phone_note="Dispatch answers around the clock — about a job or a load.",

    oo_eyebrow="Owner-operators",
    oo_h2="The deal, in plain numbers.",
    oo_lead="You bring the truck, we bring the freight, the trailer and the back office. No forced dispatch — you say where you want to run and when you want to be home.",
    oo_pct_t="of gross goes to you",
    oo_pct_d="Percentage of the linehaul on every load, shown to you before you accept it. Settlements weekly.",
    oo_in_t="What is included",
    oo_in_1="Dispatch 24/7, load planning and broker check before you roll",
    oo_in_2="53' dry van trailer for the loads that need one",
    oo_in_3="ELD, tracking and the driver app with all load paperwork",
    oo_in_4="Plates, IFTA filing and permits under our authority",
    oo_out_t="What comes out of the gross",
    oo_out_1="Fuel — you buy it, our fuel-card discounts apply",
    oo_out_2="Occupational accident insurance",
    oo_out_3="Your share of cargo and liability insurance",
    oo_out_4="Escrow deposit, returned when you leave",
    oo_note="The exact figures are put in writing in your lease agreement before you sign — nothing changes after.",
    oo_btn="Apply as an owner-operator",

    apply_pt1="Your own dispatcher calls you back — not a recruiter from a call center.",
    apply_pt2="The PSP and Clearinghouse checks are run only with your consent, and you see the results.",
    apply_pt3="Hired? Orientation in Cleveland, TN, and you are rolling within a week.",

    f_step1="Step 1 of 2 — How to reach you", f_step2="Step 2 of 2 — Your experience",
    f_step1_s="Contact", f_step2_s="Experience",
    f_next="Next step", f_back="Back", f_choose="Choose…",
    f_state="State you live in",
    f_run="How do you want to run?",
    f_run_co="Company driver", f_run_co_d="Our truck, per mile or percentage",
    f_run_oo="Owner-operator", f_run_oo_d="Your truck under our authority",
    f_pos_solo_d="One driver, coast to coast", f_pos_team_d="Two drivers, the truck keeps moving",
    f_years="Years of CDL-A experience",
    f_y0="Less than 1 year", f_y1="1–2 years", f_y3="3–5 years", f_y5="5+ years",
    f_exptype="Experience with",
    f_e_van="Dry van", f_e_reefer="Reefer", f_e_flat="Flatbed", f_e_team="Team driving", f_e_po="Power only",
    f_avail="When can you start?",
    f_truck="Your truck", f_truck_ph="e.g. 2021 Freightliner Cascadia",
    f_consent_l="PSP / Clearinghouse consent", f_yes="yes",
    f_consent="I authorize Maya Logistics Inc to obtain my FMCSA Pre-Employment Screening Program (PSP) record, to run a limited query of the FMCSA Drug &amp; Alcohol Clearinghouse, and to contact me by phone, text or e-mail about this application.",
    f_consent_note="Both checks are required by federal rules (49 CFR §391.23 and Part 382) for every CDL hire. A full Clearinghouse query is run only after a conditional offer, with your separate consent on the FMCSA site.",
    f_sending="Sending…",
    f_fail="Our server did not answer, so the application is ready as an e-mail instead — send it from Gmail or your mail app and it reaches the same people.",
    f_sent_t="Application received",
    f_sent_d="It is already in our dispatch system. We call you back the same business day — or call us now:",
    f_sent_call="Direct line",

    comp_p3_a="Our dispatchers train at the",
    comp_p3_b=" school — the same people who teach dispatch to the industry run our desk, so a driver gets planned miles, not guesses.",

    ship_form_t="Request a rate",
    fs_company="Company", fs_contact="Contact name",
    fs_lane="Lane", fs_lane_ph="Chattanooga, TN → Dallas, TX",
    fs_date="Pickup date", fs_eq="Equipment",
    fs_cargo="Commodity and weight", fs_cargo_ph="e.g. palletized paper, 42,000 lb",
    fs_send="Get a rate",
    ship_sent_t="Request received",
    ship_sent_d="A dispatcher comes back to you with a rate the same business day.",

    foot_legal="Legal", foot_privacy="Privacy policy", foot_terms="Terms of use",

    job_solo_t="CDL-A OTR Truck Driver (Solo) — Dry Van / Power Only",
    job_team_t="CDL-A OTR Team Truck Driver — Dry Van / Power Only",
    job_oo_t="Owner-Operator CDL-A — Dry Van / Power Only, 30–34% of gross",
    job_desc_tail="Dry van and power only freight across all 48 states, new 2026 trucks, ELD on every unit, dispatch in English, Spanish, Russian, Ukrainian and Romanian. Apply on the website — we call back the same business day.",
    job_quals="Valid Class A CDL; current DOT medical card; authorization to work in the U.S.; acceptable MVR and PSP record; ready to run OTR.",

    pg_updated="Last updated", pg_back="Back to the site",

    pv_title="Privacy policy",
    pv_desc="What Maya Logistics Inc collects through the driver application and the quote form, where it is stored and for how long.",
    pv_1_t="Who we are",
    pv_1_d="Maya Logistics Inc, a motor carrier based in Cleveland, Tennessee, runs this website and is responsible for the data you send through it. Questions about this policy go to the mailbox in the footer.",
    pv_2_t="What we collect",
    pv_2_d="Driver application: name, phone, e-mail, state, CDL state, years and type of experience, start date, company driver or owner-operator, your message, and your consent to the PSP and Clearinghouse checks. Freight quote request: company, contact name, phone or e-mail, lane, pickup date, equipment, commodity and weight.\n\nWith every form we also record the page language, the time of submission, the page address and — if you came from an advertisement — its tags (utm). The site sets no cookies and uses no third-party analytics or trackers.",
    pv_3_t="Why we use it",
    pv_3_d="To review your application and call you back, to run the pre-employment checks federal rules require for a CDL driver, and to prepare a rate for a shipper. We do not sell or rent your data and do not use it for advertising.",
    pv_4_t="Where it is stored",
    pv_4_d="Submissions go to the company's transportation management system at app.mayalogisticsinc.com, where only dispatch and recruiting staff can see them. A copy may reach the company mailboxes and the recruiting chat in Telegram. If the server cannot be reached, the form prepares an e-mail that you send yourself to the same mailboxes.",
    pv_5_t="How long we keep it",
    pv_5_d="Applications of drivers who are not hired are kept for up to two years and then deleted. Once you are hired, the data becomes part of the driver qualification file, which federal rules require us to keep for the duration of employment and three years after. Quote requests are kept as long as needed to serve the account.",
    pv_6_t="Who else sees it",
    pv_6_d="FMCSA (PSP record and Clearinghouse query, only with your consent), the providers that run MVR and background checks, our insurer, and the hosting providers that run the site and the TMS. Nobody else.",
    pv_7_t="Your rights",
    pv_7_d="You can ask what we hold about you, ask us to correct or delete it, and withdraw consent at any time by writing to us. We answer within 30 days. Changes to this policy are published on this page with a new date.",

    tm_title="Terms of use",
    tm_desc="Terms for using mayalogisticsinc.com, sending a driver application or requesting a freight rate from Maya Logistics Inc.",
    tm_1_t="About this site",
    tm_1_d="This website presents Maya Logistics Inc, its driving positions and its freight services. The information is given for general guidance: pay figures are ranges that depend on the position, the lanes and the pay plan you choose, and the binding terms are those in your written agreement with the company.",
    tm_2_t="Applications",
    tm_2_d="Submitting an application creates no employment or lease contract. By sending it you confirm that the information is true and that you are authorized to work in the United States. We may decline an application without giving a reason.",
    tm_3_t="Contact consent",
    tm_3_d="By submitting a form you agree that we may call, text or e-mail you about your application or your quote request. You can ask us to stop at any time.",
    tm_4_t="Rate quotes",
    tm_4_d="A rate quote is an offer valid for the pickup date and the conditions stated in it. A load is booked only when we confirm it in writing with a rate confirmation.",
    tm_5_t="Content and liability",
    tm_5_d="Text, photos and the design of this site belong to Maya Logistics Inc or are used under license. The dispatch portal at app.mayalogisticsinc.com has its own terms. The site is provided as is; we are not liable for interruptions or for the content of external sites we link to.",
    tm_6_t="Law and contact",
    tm_6_d="These terms are governed by the laws of the State of Tennessee, USA. Questions go to the mailbox in the footer. Changes are published on this page with a new date.",
))

T['ru'].update(dict(
    nav_shippers="Грузовладельцам",

    trust_eyebrow="Проверенный перевозчик",
    trust_h2="Проверьте нас до звонка.",
    trust_lead="Наше авторити, страховка и история безопасности открыты. Найдите нас в реестре FMCSA — искать по номерам ниже.",
    trust_usdot="Номер USDOT", trust_mc="Номер MC",
    trust_ins="Страховка", trust_ins_liab="auto liability", trust_ins_cargo="cargo",
    trust_since="Работаем с", trust_years="{n} лет под своим авторити",
    trust_addr="Офис", trust_phone="Телефон", trust_phone_show="Показать номер",
    trust_phone_note="Диспетчерская отвечает круглосуточно — по работе или по грузу.",

    oo_eyebrow="Owner-operator",
    oo_h2="Условия — простыми цифрами.",
    oo_lead="Вы приводите трак, мы даём грузы, трейлер и бэк-офис. Без принудительной диспетчеризации: вы говорите, где хотите ходить и когда быть дома.",
    oo_pct_t="от гросса — ваши",
    oo_pct_d="Процент от ставки на каждом грузе, который вы видите до того, как его взять. Расчёт каждую неделю.",
    oo_in_t="Что входит",
    oo_in_1="Диспетчер 24/7, планирование грузов и проверка брокера до выезда",
    oo_in_2="Трейлер dry van 53' на грузы, где он нужен",
    oo_in_3="ELD, трекинг и приложение водителя со всеми документами по грузу",
    oo_in_4="Номера, отчёты IFTA и пермиты под нашим авторити",
    oo_out_t="Что вычитается из гросса",
    oo_out_1="Топливо — покупаете вы, скидки по нашей топливной карте",
    oo_out_2="Страховка occupational accident",
    oo_out_3="Ваша доля в страховке груза и ответственности",
    oo_out_4="Депозит escrow, возвращается при уходе",
    oo_note="Точные цифры фиксируются письменно в лизинговом договоре до подписания — потом ничего не меняется.",
    oo_btn="Подать анкету как owner-operator",

    apply_pt1="Перезванивает ваш будущий диспетчер, а не рекрутер из колл-центра.",
    apply_pt2="Проверки PSP и Clearinghouse делаем только с вашего согласия, и результаты вы видите.",
    apply_pt3="Взяли? Ориентация в Кливленде, TN, и в течение недели вы в рейсе.",

    f_step1="Шаг 1 из 2 — как с вами связаться", f_step2="Шаг 2 из 2 — ваш опыт",
    f_step1_s="Контакты", f_step2_s="Опыт",
    f_next="Дальше", f_back="Назад", f_choose="Выберите…",
    f_state="Штат, где живёте",
    f_run="Как хотите работать?",
    f_run_co="Водитель компании", f_run_co_d="Наш трак, за милю или процентом",
    f_run_oo="Owner-operator", f_run_oo_d="Ваш трак под нашим авторити",
    f_pos_solo_d="Один водитель, от побережья до побережья", f_pos_team_d="Двое водителей, трак не стоит",
    f_years="Стаж с CDL-A",
    f_y0="Меньше года", f_y1="1–2 года", f_y3="3–5 лет", f_y5="Больше 5 лет",
    f_exptype="Есть опыт с",
    f_e_van="Dry van", f_e_reefer="Reefer", f_e_flat="Flatbed", f_e_team="Работа в тиме", f_e_po="Power only",
    f_avail="Когда готовы выйти?",
    f_truck="Ваш трак", f_truck_ph="например, 2021 Freightliner Cascadia",
    f_consent_l="Согласие на PSP / Clearinghouse", f_yes="да",
    f_consent="Разрешаю Maya Logistics Inc запросить мою выписку FMCSA Pre-Employment Screening Program (PSP), сделать ограниченный запрос в FMCSA Drug &amp; Alcohol Clearinghouse и связываться со мной по телефону, SMS или e-mail по этой анкете.",
    f_consent_note="Обе проверки обязательны по федеральным правилам (49 CFR §391.23 и Part 382) при любом найме с CDL. Полный запрос в Clearinghouse делается только после условного оффера и с вашего отдельного согласия на сайте FMCSA.",
    f_sending="Отправляем…",
    f_fail="Наш сервер не ответил, поэтому анкета собрана письмом — отправьте его из Gmail или почтовой программы, оно придёт тем же людям.",
    f_sent_t="Анкета получена",
    f_sent_d="Она уже в нашей диспетчерской системе. Перезвоним в тот же рабочий день — или позвоните сами:",
    f_sent_call="Прямой номер",

    comp_p3_a="Наши диспетчеры учатся в школе",
    comp_p3_b=" — те, кто учит диспетчеров по всей отрасли, ведут и нашу диспетчерскую, поэтому водитель получает спланированные мили, а не догадки.",

    ship_form_t="Запросить ставку",
    fs_company="Компания", fs_contact="Контактное лицо",
    fs_lane="Маршрут", fs_lane_ph="Chattanooga, TN → Dallas, TX",
    fs_date="Дата погрузки", fs_eq="Оборудование",
    fs_cargo="Груз и вес", fs_cargo_ph="например, бумага на паллетах, 42 000 lb",
    fs_send="Получить ставку",
    ship_sent_t="Запрос получен",
    ship_sent_d="Диспетчер вернётся со ставкой в тот же рабочий день.",

    foot_legal="Документы", foot_privacy="Политика конфиденциальности", foot_terms="Условия использования",

    job_solo_t="Водитель CDL-A OTR (Solo) — Dry Van / Power Only",
    job_team_t="Водители CDL-A OTR Team — Dry Van / Power Only",
    job_oo_t="Owner-Operator CDL-A — Dry Van / Power Only, 30–34% от гросса",
    job_desc_tail="Dry van и power only по всем 48 штатам, новые траки 2026, ELD на каждой машине, диспетчер по-английски, по-испански, по-русски, по-украински и по-румынски. Анкета на сайте — перезваниваем в тот же рабочий день.",
    job_quals="Действующий CDL класса A; актуальная медкарта DOT; разрешение на работу в США; приемлемые MVR и PSP; готовность к OTR.",

    pg_updated="Обновлено", pg_back="На сайт",

    pv_title="Политика конфиденциальности",
    pv_desc="Что Maya Logistics Inc собирает через анкету водителя и форму запроса ставки, где это хранится и как долго.",
    pv_1_t="Кто мы",
    pv_1_d="Этот сайт ведёт Maya Logistics Inc, перевозчик из Кливленда, штат Теннесси, и он отвечает за данные, которые вы через сайт отправляете. Вопросы по политике — на ящик в подвале страницы.",
    pv_2_t="Что мы собираем",
    pv_2_d="Анкета водителя: имя, телефон, e-mail, штат, штат CDL, стаж и тип опыта, дата выхода, водитель компании или owner-operator, ваше сообщение и согласие на проверки PSP и Clearinghouse. Запрос ставки: компания, контактное лицо, телефон или e-mail, маршрут, дата погрузки, оборудование, груз и вес.\n\nВместе с каждой формой записываем язык страницы, время отправки, адрес страницы и — если вы пришли с рекламы — её метки (utm). Сайт не ставит cookie и не использует стороннюю аналитику и трекеры.",
    pv_3_t="Зачем",
    pv_3_d="Чтобы рассмотреть анкету и перезвонить, провести проверки, которые федеральные правила требуют при найме водителя с CDL, и подготовить ставку для грузовладельца. Мы не продаём и не передаём данные за деньги и не используем их для рекламы.",
    pv_4_t="Где хранится",
    pv_4_d="Заявки попадают в диспетчерскую систему компании на app.mayalogisticsinc.com, где их видят только диспетчеры и рекрутинг. Копия может уйти на почтовые ящики компании и в рекрутинговый чат в Telegram. Если сервер недоступен, форма собирает письмо, которое вы сами отправляете на те же ящики.",
    pv_5_t="Как долго храним",
    pv_5_d="Анкеты водителей, которых не наняли, храним до двух лет, потом удаляем. После найма данные становятся частью driver qualification file, который по федеральным правилам хранится всё время работы и три года после. Запросы ставок храним, пока нужно для работы с клиентом.",
    pv_6_t="Кто ещё видит",
    pv_6_d="FMCSA (выписка PSP и запрос в Clearinghouse — только с вашего согласия), провайдеры проверок MVR и background, наш страховщик и хостинг-провайдеры сайта и TMS. Больше никто.",
    pv_7_t="Ваши права",
    pv_7_d="Вы можете спросить, что мы о вас храним, попросить исправить или удалить данные и отозвать согласие в любой момент, написав нам. Отвечаем в течение 30 дней. Изменения политики публикуем на этой странице с новой датой.",

    tm_title="Условия использования",
    tm_desc="Условия использования mayalogisticsinc.com, отправки анкеты водителя и запроса ставки у Maya Logistics Inc.",
    tm_1_t="О сайте",
    tm_1_d="Сайт рассказывает о Maya Logistics Inc, вакансиях водителей и услугах перевозки. Информация — общая: цифры оплаты даны диапазонами и зависят от позиции, маршрутов и выбранного плана, а обязательные условия — те, что в вашем письменном договоре с компанией.",
    tm_2_t="Анкеты",
    tm_2_d="Отправка анкеты не создаёт трудового или лизингового договора. Отправляя её, вы подтверждаете, что данные верны и что у вас есть право работать в США. Мы можем отклонить анкету без объяснения причин.",
    tm_3_t="Согласие на связь",
    tm_3_d="Отправляя форму, вы соглашаетесь, что мы можем звонить, писать SMS или e-mail по вашей анкете или запросу ставки. В любой момент можно попросить нас прекратить.",
    tm_4_t="Ставки",
    tm_4_d="Ставка — это предложение, действующее на указанную дату погрузки и на указанных условиях. Груз считается забронированным только после нашего письменного подтверждения (rate confirmation).",
    tm_5_t="Контент и ответственность",
    tm_5_d="Тексты, фото и дизайн сайта принадлежат Maya Logistics Inc или используются по лицензии. У портала app.mayalogisticsinc.com свои условия. Сайт предоставляется как есть; мы не отвечаем за перебои и за содержимое внешних сайтов, на которые ссылаемся.",
    tm_6_t="Право и контакты",
    tm_6_d="Условия регулируются законами штата Теннесси, США. Вопросы — на ящик в подвале страницы. Изменения публикуем на этой странице с новой датой.",
))

T['es'].update(dict(
    nav_shippers="Embarcadores",

    trust_eyebrow="Transportista verificado",
    trust_h2="Verifíquenos antes de llamar.",
    trust_lead="Nuestra autoridad, el seguro y el historial de seguridad son públicos. Búsquenos en el registro de la FMCSA — los números de abajo son los que hay que buscar.",
    trust_usdot="Número USDOT", trust_mc="Número MC",
    trust_ins="Seguro", trust_ins_liab="auto liability", trust_ins_cargo="cargo",
    trust_since="En el negocio desde", trust_years="{n} años con autoridad propia",
    trust_addr="Oficina", trust_phone="Teléfono", trust_phone_show="Mostrar el número",
    trust_phone_note="El despacho contesta a toda hora — por trabajo o por una carga.",

    oo_eyebrow="Owner-operators",
    oo_h2="El trato, en números claros.",
    oo_lead="Usted pone el camión; nosotros, la carga, el remolque y la oficina. Sin despacho forzado: usted dice por dónde quiere rodar y cuándo quiere estar en casa.",
    oo_pct_t="del gross es para usted",
    oo_pct_d="Porcentaje del flete en cada carga, que ve antes de aceptarla. Liquidaciones semanales.",
    oo_in_t="Qué incluye",
    oo_in_1="Despacho 24/7, planificación de cargas y verificación del broker antes de salir",
    oo_in_2="Remolque dry van de 53' para las cargas que lo necesitan",
    oo_in_3="ELD, rastreo y la app del conductor con todos los documentos de la carga",
    oo_in_4="Placas, declaraciones IFTA y permisos bajo nuestra autoridad",
    oo_out_t="Qué se descuenta del gross",
    oo_out_1="Combustible — lo compra usted, con los descuentos de nuestra tarjeta",
    oo_out_2="Seguro de accidentes ocupacionales",
    oo_out_3="Su parte del seguro de carga y responsabilidad",
    oo_out_4="Depósito en escrow, que se devuelve al irse",
    oo_note="Las cifras exactas quedan por escrito en su contrato de arrendamiento antes de firmar — después no cambia nada.",
    oo_btn="Solicitar como owner-operator",

    apply_pt1="Le devuelve la llamada su propio despachador, no un reclutador de un call center.",
    apply_pt2="Las verificaciones PSP y Clearinghouse se hacen solo con su consentimiento, y usted ve los resultados.",
    apply_pt3="¿Contratado? Orientación en Cleveland, TN, y en una semana está rodando.",

    f_step1="Paso 1 de 2 — Cómo contactarle", f_step2="Paso 2 de 2 — Su experiencia",
    f_step1_s="Contacto", f_step2_s="Experiencia",
    f_next="Siguiente", f_back="Atrás", f_choose="Elija…",
    f_state="Estado donde vive",
    f_run="¿Cómo quiere trabajar?",
    f_run_co="Conductor de la empresa", f_run_co_d="Nuestro camión, por milla o porcentaje",
    f_run_oo="Owner-operator", f_run_oo_d="Su camión bajo nuestra autoridad",
    f_pos_solo_d="Un conductor, de costa a costa", f_pos_team_d="Dos conductores, el camión no para",
    f_years="Años de experiencia con CDL-A",
    f_y0="Menos de 1 año", f_y1="1–2 años", f_y3="3–5 años", f_y5="Más de 5 años",
    f_exptype="Experiencia con",
    f_e_van="Dry van", f_e_reefer="Reefer", f_e_flat="Flatbed", f_e_team="Equipo (team)", f_e_po="Power only",
    f_avail="¿Cuándo puede empezar?",
    f_truck="Su camión", f_truck_ph="p. ej. 2021 Freightliner Cascadia",
    f_consent_l="Consentimiento PSP / Clearinghouse", f_yes="sí",
    f_consent="Autorizo a Maya Logistics Inc a obtener mi registro del FMCSA Pre-Employment Screening Program (PSP), a realizar una consulta limitada en el FMCSA Drug &amp; Alcohol Clearinghouse y a contactarme por teléfono, mensaje de texto o correo sobre esta solicitud.",
    f_consent_note="Ambas verificaciones son obligatorias por las normas federales (49 CFR §391.23 y Parte 382) en toda contratación con CDL. La consulta completa del Clearinghouse se hace solo tras una oferta condicional y con su consentimiento aparte en el sitio de la FMCSA.",
    f_sending="Enviando…",
    f_fail="Nuestro servidor no respondió, así que la solicitud quedó lista como correo — envíela desde Gmail o su programa de correo y llega a las mismas personas.",
    f_sent_t="Solicitud recibida",
    f_sent_d="Ya está en nuestro sistema de despacho. Le llamamos el mismo día hábil — o llámenos ahora:",
    f_sent_call="Línea directa",

    comp_p3_a="Nuestros despachadores se forman en la escuela",
    comp_p3_b=" — quienes enseñan despacho a la industria llevan también nuestra oficina, así que el conductor recibe millas planificadas, no suposiciones.",

    ship_form_t="Pedir una tarifa",
    fs_company="Empresa", fs_contact="Nombre de contacto",
    fs_lane="Ruta", fs_lane_ph="Chattanooga, TN → Dallas, TX",
    fs_date="Fecha de recogida", fs_eq="Equipo",
    fs_cargo="Mercancía y peso", fs_cargo_ph="p. ej. papel en tarimas, 42,000 lb",
    fs_send="Obtener tarifa",
    ship_sent_t="Solicitud recibida",
    ship_sent_d="Un despachador le responde con la tarifa el mismo día hábil.",

    foot_legal="Legal", foot_privacy="Política de privacidad", foot_terms="Términos de uso",

    job_solo_t="Conductor CDL-A OTR (Solo) — Dry Van / Power Only",
    job_team_t="Conductores CDL-A OTR Team — Dry Van / Power Only",
    job_oo_t="Owner-Operator CDL-A — Dry Van / Power Only, 30–34% del gross",
    job_desc_tail="Dry van y power only por los 48 estados, camiones nuevos 2026, ELD en cada unidad, despacho en inglés, español, ruso, ucraniano y rumano. Solicite en el sitio — le llamamos el mismo día hábil.",
    job_quals="CDL clase A vigente; tarjeta médica DOT al día; autorización para trabajar en EE. UU.; MVR y PSP aceptables; disponible para OTR.",

    pg_updated="Última actualización", pg_back="Volver al sitio",

    pv_title="Política de privacidad",
    pv_desc="Qué recoge Maya Logistics Inc a través de la solicitud de conductor y el formulario de tarifa, dónde se guarda y por cuánto tiempo.",
    pv_1_t="Quiénes somos",
    pv_1_d="Este sitio lo opera Maya Logistics Inc, transportista con sede en Cleveland, Tennessee, responsable de los datos que usted envía a través de él. Las preguntas sobre esta política van al correo del pie de página.",
    pv_2_t="Qué recogemos",
    pv_2_d="Solicitud de conductor: nombre, teléfono, correo, estado, estado de la CDL, años y tipo de experiencia, fecha de inicio, conductor de empresa u owner-operator, su mensaje y su consentimiento para las verificaciones PSP y Clearinghouse. Solicitud de tarifa: empresa, contacto, teléfono o correo, ruta, fecha de recogida, equipo, mercancía y peso.\n\nCon cada formulario registramos también el idioma de la página, la hora de envío, la dirección de la página y — si llegó desde un anuncio — sus etiquetas (utm). El sitio no usa cookies ni analítica o rastreadores de terceros.",
    pv_3_t="Para qué",
    pv_3_d="Para revisar su solicitud y llamarle, realizar las verificaciones previas que las normas federales exigen para un conductor con CDL y preparar una tarifa para un embarcador. No vendemos ni alquilamos sus datos ni los usamos para publicidad.",
    pv_4_t="Dónde se guarda",
    pv_4_d="Los envíos van al sistema de gestión de transporte de la empresa en app.mayalogisticsinc.com, donde solo los ve el personal de despacho y reclutamiento. Una copia puede llegar a los buzones de la empresa y al chat de reclutamiento en Telegram. Si el servidor no responde, el formulario prepara un correo que usted mismo envía a esos buzones.",
    pv_5_t="Cuánto tiempo",
    pv_5_d="Las solicitudes de conductores no contratados se guardan hasta dos años y luego se borran. Al ser contratado, los datos pasan al driver qualification file, que las normas federales obligan a conservar durante el empleo y tres años después. Las solicitudes de tarifa se guardan mientras haga falta para atender la cuenta.",
    pv_6_t="Quién más los ve",
    pv_6_d="La FMCSA (registro PSP y consulta al Clearinghouse, solo con su consentimiento), los proveedores que hacen el MVR y las verificaciones de antecedentes, nuestra aseguradora y los proveedores de alojamiento del sitio y del TMS. Nadie más.",
    pv_7_t="Sus derechos",
    pv_7_d="Puede preguntar qué guardamos sobre usted, pedir que lo corrijamos o lo borremos y retirar su consentimiento en cualquier momento escribiéndonos. Respondemos en 30 días. Los cambios de esta política se publican en esta página con nueva fecha.",

    tm_title="Términos de uso",
    tm_desc="Términos para usar mayalogisticsinc.com, enviar una solicitud de conductor o pedir una tarifa a Maya Logistics Inc.",
    tm_1_t="Sobre este sitio",
    tm_1_d="Este sitio presenta a Maya Logistics Inc, sus puestos de conductor y sus servicios de transporte. La información es orientativa: las cifras de pago son rangos que dependen del puesto, las rutas y el plan elegido, y las condiciones vinculantes son las de su acuerdo escrito con la empresa.",
    tm_2_t="Solicitudes",
    tm_2_d="Enviar una solicitud no crea un contrato de empleo ni de arrendamiento. Al enviarla confirma que la información es cierta y que está autorizado para trabajar en Estados Unidos. Podemos rechazar una solicitud sin dar motivo.",
    tm_3_t="Consentimiento de contacto",
    tm_3_d="Al enviar un formulario acepta que le llamemos, le escribamos por mensaje de texto o por correo sobre su solicitud o su pedido de tarifa. Puede pedirnos que paremos en cualquier momento.",
    tm_4_t="Tarifas",
    tm_4_d="Una tarifa es una oferta válida para la fecha de recogida y las condiciones indicadas. Una carga queda reservada solo cuando la confirmamos por escrito con un rate confirmation.",
    tm_5_t="Contenido y responsabilidad",
    tm_5_d="Los textos, fotos y el diseño del sitio pertenecen a Maya Logistics Inc o se usan con licencia. El portal app.mayalogisticsinc.com tiene sus propios términos. El sitio se ofrece tal cual; no respondemos por interrupciones ni por el contenido de sitios externos enlazados.",
    tm_6_t="Ley y contacto",
    tm_6_d="Estos términos se rigen por las leyes del Estado de Tennessee, EE. UU. Las preguntas van al correo del pie de página. Los cambios se publican en esta página con nueva fecha.",
))
