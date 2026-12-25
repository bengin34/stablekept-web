#!/usr/bin/env python3
"""Builds the static site into the repo root. Edit this file, content/ or assets/; never the generated HTML."""
import json, re, shutil, html
from datetime import date, timedelta
from pathlib import Path
R = Path(__file__).resolve().parent.parent
URL = 'https://stablekept.com'; MAIL = 'support@stablekept.com'; APP = 'https://apps.apple.com/app/id6850884285'; TODAY = '2026-12-22'
e = html.escape
pages = []

L = {
 'en': dict(home='/', nav=[('/horse-care-schedule/','Care planner'),('/horse-cost-calculator/','Cost calculator'),('/horse-flu-vaccination-checker/','Flu jab checker'),('/guides/','Guides')], skip='Skip to content', other=('/de/','Deutsch','de'), foot='Horse care and cost log for iPhone.', privacy='Privacy', contact='Contact', support='/support/', sname='Support', guides='/guides/', gname='Guides', src='Sources', upd='Last checked', note='General information, not veterinary advice. Your vet and farrier know your horse.'),
 'de': dict(home='/de/', nav=[('/de/pferdekosten-rechner/','Kostenrechner'),('/de/influenza-impfung-turnier-rechner/','Impfrechner'),('/de/ratgeber/','Ratgeber')], skip='Zum Inhalt', other=('/','English','en'), foot='Pflege- und Kostenbuch für Pferde auf dem iPhone.', privacy='Datenschutz (EN)', contact='Kontakt', support='/de/support/', sname='Hilfe', guides='/de/ratgeber/', gname='Ratgeber', src='Quellen', upd='Zuletzt geprüft', note='Allgemeine Informationen, kein tierärztlicher Rat. Tierarzt und Hufschmied kennen dein Pferd.'),
}

C = json.loads((R / 'content/checker.json').read_text())
for k, skip, contact in [('fr', 'Aller au contenu', 'Contact'), ('nl', 'Naar de inhoud', 'Contact'), ('sv', 'Till innehållet', 'Kontakt'), ('es', 'Ir al contenido', 'Contacto'), ('it', 'Vai al contenuto', 'Contatto'), ('tr', 'İçeriğe geç', 'İletişim')]:
    L[k] = {**L['en'], 'nav': [], 'skip': skip, 'contact': contact, 'foot': C[k]['foot'], 'other': ('/horse-flu-vaccination-checker/', 'English', 'en'), 'sname': 'Support (EN)', 'privacy': 'Privacy (EN)'}
FULL = ['en', 'de']  # languages with a whole site; the others only have the flu jab checker

def top(l, hero=False, alt=None):
    x = L[l]; nav = ''.join(f'<a href="{h}">{t}</a>' for h, t in x['nav'])
    o = (alt or x['other'][0], x['other'][1], x['other'][2])
    return f'<header class="top"><div class="w"><a class="brand" href="{x["home"]}"><img src="/assets/img/icon-192.png" width="36" height="36" alt=""> Stablekept</a><nav aria-label="{"Hauptmenü" if l=="de" else "Main"}">{nav}</nav><a class="lang" href="{o[0]}" hreflang="{o[2]}" lang="{o[2]}">{o[1]}</a></div></header>'

def page(path, l, title, desc, body, alt=None, ld=None, hero=False, noindex=False, updated=TODAY):
    x = L[l]; links = ''
    if alt:
        pair = alt if isinstance(alt, dict) else {l: path, ('de' if l == 'en' else 'en'): alt}
        links = ''.join(f'<link rel="alternate" hreflang="{k}" href="{URL}{v}">' for k, v in sorted(pair.items())) + f'<link rel="alternate" hreflang="x-default" href="{URL}{pair["en"]}">'
    head = top(l, hero, alt.get(L[l]['other'][2]) if isinstance(alt, dict) else alt)
    lds = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>' if ld else ''
    doc = f'''<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{URL}{path}">'}{links}
<meta property="og:type" content="website"><meta property="og:site_name" content="Stablekept"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{URL}{path}"><meta property="og:image" content="{URL}/assets/img/og.png"><meta property="og:locale" content="{dict(en='en_US', de='de_DE', fr='fr_FR', nl='nl_NL', sv='sv_SE', es='es_ES', it='it_IT', tr='tr_TR')[l]}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{'#17402f' if hero else '#f1f3ee'}"><link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/sofia-cond-800.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/css/site.css">{lds}</head>
<body{' class="home"' if hero else ''}><a class="skip" href="#main">{x['skip']}</a>
{head}<main id="main">{body}</main>
<footer><div class="w"><a class="brand" href="{x['home']}">Stablekept</a><span>{x['foot']}</span><a href="{x['support']}">{x['sname']}</a><a href="/privacy/">{x['privacy']}</a><a href="/impressum/">Impressum</a><a href="mailto:{MAIL}">{x['contact']}</a></div></footer>
<script src="/assets/js/site.js" defer></script></body></html>
'''
    out = R / (path.strip('/') or '.') / 'index.html' if path.endswith('/') else R / path.strip('/')
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text(doc)
    if not noindex: pages.append((path, updated))

held = []  # drafts: not published, links to them become plain text
def guides(l):
    out = []
    for f in sorted((R / 'content/guides' / l).glob('*.html')):
        first, _, body = f.read_text().partition('\n'); m = json.loads(first); m['slug'] = f.stem
        if m.get('draft'): held.append(f"{L[l]['guides']}{f.stem}/"); continue
        m['body'] = body; out.append(m)
    return out

for d in ['fr', 'nl', 'sv', 'es', 'it', 'tr', 'horse-flu-vaccination-checker', 'guides', 'de', 'horse-care-schedule', 'horse-cost-calculator', 'privacy', 'impressum', 'support']: shutil.rmtree(R / d, ignore_errors=True)
G = {l: guides(l) for l in FULL}
for l in FULL:
    for m in G[l]:
        for h in held: m['body'] = re.sub(rf'<a href="{re.escape(h)}">(.*?)</a>', r'\1', m['body'], flags=re.S)
    if not G[l]: L[l]['nav'] = [n for n in L[l]['nav'] if n[0] != L[l]['guides']]  # hide the hub until guides exist

# ---------- home ----------
H = json.loads((R / 'content/home.json').read_text())
TODAY_D = date(2026, 12, 22)  # the sample yard's fixed day, same as the app screens
YARD = [  # invented horses: days until farrier, vaccination, dentist, vet check
 ('Quintessa', 31, 120, 140, 202), ('Halcyon Days', 24, 88, 260, 150), ('Oro Viejo', 38, 151, 77, 95), ('Marlene', 29, 60, 210, 230),
 ('Kasimir', 40, 133, 188, 61), ('Bluebell', 22, 170, 98, 180), ('Falada', -4, 75, 205, 118), ('Fjalar', 35, 44, 160, 200),
 ('Pepper', 27, 101, 245, 84), ('Donna Clara', 33, 162, 52, 190), ('Moritz', 19, 92, 230, 142), ('Sultan', 36, 57, 121, 265)]
SPAN = (42, 182, 365, 365)
PAINT = ['oxford', 'turf', 'ochre', 'plum', 'teal', 'slate']

def pole(state, frac, color, extra=''):
    return f'<i class="pole {state}" style="--c:var(--{"down" if state == "down" else color});--f:{100 if state == "down" else round(frac * 100)}%{extra}"></i>'

def mini(states, color):  # one small fence; states = [(state, painted part)]
    n = len(states); k = 0; out = ''
    for i, (s, f) in enumerate(states):
        out += pole(s, f, color, f';--i:{i}' if s != 'down' else f';--i:{n}')
    return f'<span class="mf" style="--n:{n}" aria-hidden="true">{out}</span>'

def home(l):
    c = H[l]; g = G[l][:6]; d = c['demo']; t = d['t']
    img = lambda n, w, h, sizes, a, small=390, big=780, x='loading="lazy"': f'<img src="/assets/img/{n}-{small}.webp" srcset="/assets/img/{n}-{small}.webp {small}w,/assets/img/{n}-{big}.webp {big}w" sizes="{sizes}" width="{w}" height="{h}" {x} alt="{e(a)}">'
    # first state of the live fence without script; site.js redraws it, selftest.mjs checks both agree
    rails = ''.join(f'<li class="{s}" style="--i:{i}"><div class="lab"><b>{e(it["name"])}</b><span>{e(tx)}</span><button type="button" hidden aria-label="{e(it["name"])}: {e(t["done"])}">{e(t["done"])}</button></div>{pole(s, f, "oxford", ";--k:" + str(len(d["items"]) - i))}</li>' for i, (it, (s, f, tx)) in enumerate(zip(d['items'], d['first'])))
    hero = f'''<div class="w h"><div class="ht"><h1>{e(c['h1'])}</h1><p class="lede">{e(c['lede'])}</p><div class="row"><a class="btn" href="{APP}">{e(c['notify'])}</a><a class="btn line" href="{c['cta_href']}">{e(c['cta'])}</a></div></div>
{img('jump', 1500, 1058, '(max-width:860px) 92vw, 640px', d['jumpalt'], 760, 1500, 'class="jump" fetchpriority="high"')}
<div class="run" id="demo" data-t="{e(json.dumps({k: d[k] for k in ('base', 'items', 't')}, ensure_ascii=False))}" style="--n:{len(d['items'])}"><ul>{rails}</ul></div>
<div class="time"><p class="say" id="say" role="status">{e(d['say'])}</p><p class="hint" id="hint" hidden>{e(d['hint'])}</p><div class="sl" hidden><label for="wk">{e(d['slide'])}</label><input type="range" id="wk" min="0" max="26" value="0"><output for="wk" id="wko">{e(t['now'])}</output></div></div></div>'''
    r, y, dn, co, mo, en = (c[k] for k in ('ring', 'yard', 'done', 'cost', 'more', 'end'))
    legend = ''.join(f'<li>{mini([(s, .85 if s == "ok" else .08)], "oxford")}<h3>{e(h)}</h3><p>{e(p)}</p></li>' for s, h, p in r['rows'])
    day = lambda n: (lambda x: f'{x.day}.{x.month}.' if l == 'de' else f'{x:%b} {x.day}')(TODAY_D + timedelta(n))
    rows = ''.join(f'<tr><th scope="row">{h}</th>{"".join(f"<td>{day(n)}</td>" for n in ds)}</tr>' for h, *ds in YARD)
    yard = ''.join(f'<li>{mini([("down" if n < 0 else "ok", min(1, n / s)) for n, s in zip(ds, SPAN)], PAINT[i % 6])}<b>{h}</b></li>' for i, (h, *ds) in enumerate(YARD))
    steps = ''.join(f'<li class="{n}"><div class="ph">{img(n, 390, 844, "(max-width:860px) 80vw, 340px", a)}</div><h3>{e(h)}</h3><p>{e(p)}</p></li>' for n, h, p, a in dn['steps'])
    bars = ''.join(f'<li><b>{e(n)}</b><span>{e(v)}</span>{pole("ok", 1, col, f";width:{x / co["bars"][0][2] * 100:.1f}%")}</li>' for n, v, x, col in co['bars'])
    more = ''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in mo['rows'])
    tools = ''.join(f'<li><a href="{h}"><b>{e(tt)}</b><span>{e(dd)}</span></a></li>' for h, tt, dd in c['tools'] + [[f"{L[l]['guides']}{m['slug']}/", m['h1'], m['short']] for m in g])
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in c['faq'])
    rest = f'''<section class="ring"><div class="w"><h2>{e(r['h'])}</h2><ul class="leg">{legend}</ul></div><figure>{img('ring', 1600, 900, '100vw', r['alt'], 800, 1600)}<figcaption class="w">{e(r['cap'])}</figcaption></figure></section>
<section class="yard"><div class="w"><h2>{e(y['h'])}</h2><p class="lede">{e(y['p'])}</p><div class="cmp"><table><caption>{e(y['cap'])}</caption><thead><tr>{"".join(f'<th scope="col">{e(x)}</th>' for x in y['cols'])}</tr></thead><tbody>{rows}</tbody></table><div><ul class="yd">{yard}</ul><p>{e(y['after'])}</p></div></div></div></section>
<section class="done"><div class="w"><h2>{e(dn['h'])}</h2><ol>{steps}<li class="up"><div class="ph">{mini([("ok", 1), ("ok", .6), ("soon", .05), ("ok", .5), ("ok", .42), ("ok", .38)], "oxford")}</div><h3>{e(dn['last'][0])}</h3><p>{e(dn['last'][1])}</p></li></ol></div></section>
<section class="cost"><div class="w"><div class="two"><h2>{e(co['h'])}</h2><p>{e(co['p'])}</p></div><p class="big">{e(co['sum'])}</p><ul class="bars">{bars}</ul><p>{e(co['note'])}</p></div></section>
<section class="more"><div class="w"><div class="ph">{img('horse', 390, 844, '(max-width:860px) 80vw, 440px', mo['alt'])}</div><div><h2>{e(mo['h'])}</h2><dl>{more}</dl></div></div></section>
<section class="tools"><div class="w"><h2>{e(c['s3'])}</h2><ul>{tools}</ul></div></section>
<section class="faq"><div class="w"><h2>{e(c['s4'])}</h2><div>{faq}</div></div></section>
<section class="end"><div class="w"><div><h2>{e(en['h'])}</h2><p class="lede">{e(en['p'])}</p><a class="btn" href="{APP}">{e(c['notify'])}</a></div>{mini([("ok", 1)] * 4, "oxford")}</div></section>'''
    ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Stablekept', 'url': URL + L[l]['home'], 'inLanguage': l}, {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Stablekept', 'url': URL + '/', 'logo': URL + '/assets/img/icon-512.png'}]
    page(L[l]['home'], l, c['title'], c['desc'], f'<section class="hero">{hero}</section>{rest}', alt=L[l]['other'][0], ld=ld, hero=True)
home('en'); home('de')

# ---------- planner ----------
P = [('farrier','Farrier',7,'w',40,'Trim or shoes'),('vacc','Vaccinations',12,'m',300,'Core vaccines are annual (AAEP)'),('fec','Egg count',6,'m',170,'Once or twice a year (AAEP)'),('dent','Dentist',12,'m',200,'Usually with the annual exam'),('vet','Vet check',12,'m',120,'Annual physical exam')]
rows = ''.join(f'<div class="f" data-k="{k}" data-n="{n}" data-ago="{a}"><span class="l">{n}<small>{h}</small></span><input type="date" id="{k}-d" aria-label="{n}: last done"><div class="iv"><input type="number" id="{k}-n" min="1" max="60" value="{v}" aria-label="{n}: repeat every"><select id="{k}-u" aria-label="{n}: unit"><option value="w"{" selected" if u=="w" else ""}>weeks</option><option value="m"{" selected" if u=="m" else ""}>months</option></select></div></div>' for k, n, v, u, a, h in P)
page('/horse-care-schedule/', 'en', 'Horse Care Schedule Planner: Free, With Calendar Export', 'Enter when the farrier, vet, dentist and vaccines were last done. See what is due next and add every date to your calendar. Free, no account.', f'''<div class="w doc"><h1>Horse care schedule planner</h1><p class="lede">Enter when each job was last done. A level rail is in order, a tilted one is due soon, one on the ground is overdue.</p>
<div class="tool" id="planner"><div><div class="f c" style="border-top:0"><label for="hname">Horse</label><input id="hname" type="text" maxlength="40" placeholder="Name" autocomplete="off"></div>{rows}<p class="src" style="margin-top:14px">The dates shown first are examples. Your entries stay in this browser.</p></div>
<div class="res"><p class="say" id="psay" aria-live="polite"></p><div class="fence" id="pf"></div><button class="btn" id="ics" type="button" style="width:100%">Add to my calendar</button><p class="src" style="margin-top:10px">Downloads one .ics file with repeating reminders a week ahead. Works with Apple, Google and Outlook calendars.</p></div></div>
<h2>Where the starting intervals come from</h2><div class="scroll"><table><tr><th>Care</th><th>Starting point</th><th>Source</th></tr>
<tr><td>Farrier</td><td>Every 6 to 8 weeks in summer, 6 to 12 in winter</td><td><a href="https://extension.umn.edu/horse-health/caring-your-horses-hooves">University of Minnesota Extension</a></td></tr>
<tr><td>Core vaccines (US)</td><td>Annually for tetanus, EEE/WEE, West Nile and rabies in previously vaccinated adults</td><td><a href="https://aaep.org/wp-content/uploads/2020/05/Revised-Adult-Horse-Vaccine-Chart-FINAL-2026.pdf">AAEP chart, 2026</a></td></tr>
<tr><td>Fecal egg count</td><td>Once or twice a year, then deworm by result</td><td><a href="https://aaep.org/guidelines-resources/internal-parasite-control-guidelines/">AAEP parasite guidelines</a></td></tr>
<tr><td>Dental and vet check</td><td>Together at an annual exam</td><td><a href="https://extension.umn.edu/horse-ownership/caring-horses-budget">University of Minnesota Extension</a></td></tr></table></div>
<p>These are starting points for healthy adult horses. Foals, broodmares, seniors and horses that travel to shows often need a different plan. Vaccination rules also differ by country and competition body. {L['en']['note']}</p>
<h2>From a plan to a record</h2><p>A schedule tells you what is next. A record tells the next vet what already happened. <a href="{APP}">Stablekept for iPhone</a> keeps both for every horse and adds up what each visit cost.</p></div>''',
 ld={'@context':'https://schema.org','@type':'WebApplication','name':'Horse care schedule planner','url':URL+'/horse-care-schedule/','applicationCategory':'LifestyleApplication','operatingSystem':'Any','offers':{'@type':'Offer','price':'0','priceCurrency':'USD'}})

# ---------- calculator ----------
def calc(l, path, alt):
    c = H[l]['calc']
    f = ''.join(f'<div class="f c"><label for="{k}">{e(t)}<small>{e(s)}</small></label><input id="{k}" name="{k}" type="number" inputmode="decimal" min="0" step="any" value="{v}"></div>' for k, t, s, v in c['fields'])
    cur = ''.join(f'<option{" selected" if x==c["cur"] else ""}>{x}</option>' for x in ['USD','EUR','GBP','CHF','CAD','AUD'])
    page(path, l, c['title'], c['desc'], f'''<div class="w doc"><h1>{e(c['h1'])}</h1><p class="lede">{e(c['lede'])}</p><div class="tool" id="calc" data-l="{e(json.dumps(c['labels'], ensure_ascii=False))}"><div><div class="f c"><label for="cur">{e(c['curl'])}</label><select id="cur">{cur}</select></div>{f}<p class="src" style="margin-top:14px">{e(c['ex'])}</p></div>
<div class="res"><p style="margin:0">{e(c['year'])}</p><p class="big" id="tot" aria-live="polite"></p><p id="mon" style="color:var(--ink2);margin-top:8px"></p><div id="bars"></div></div></div>{c['body']}</div>''', alt=alt, ld={'@context':'https://schema.org','@type':'WebApplication','name':c['h1'],'url':URL+path,'applicationCategory':'FinanceApplication','operatingSystem':'Any','inLanguage':l,'offers':{'@type':'Offer','price':'0','priceCurrency':c['cur']}})
calc('en', '/horse-cost-calculator/', '/de/pferdekosten-rechner/'); calc('de', '/de/pferdekosten-rechner/', '/horse-cost-calculator/')

# ---------- flu vaccination checker (FN and FEI rules; sources and dates in content/checker.json) ----------
SRC = {'fn': 'https://www.pferdezucht-rheinland.de/images/pdf/Durchfuehrungsbestimmungen_zur_Impfpflicht_LPO_2024-1.pdf', 'fei': 'https://inside.fei.org/sites/default/files/FEI%20Rules/2027%20Veterinary%20Regulations%20-%20clean_0.pdf'}
for l, c in C.items():
    a = c['app']; d = lambda x, y: c['days'].replace('{a}', str(x)).replace('{b}', str(y))
    t = {**{k: a[k] for k in ('ok', 'early', 'late', 'first', 'book', 'bookOn', 'again', 'tooLate', 'lapsed', 'short')}, 'empty': c['empty'], 'future': c['future']}
    opt = lambda o, sel: ''.join(f'<option value="{k}"{" selected" if k == sel else ""}>{e(v)}</option>' for k, v in o.items())
    row = lambda *x: f'<tr><th scope="row">{e(x[0])}</th><td>{e(x[1])}</td><td>{e(x[2])}</td></tr>'
    langs = ' '.join(f'<a href="{o["path"]}" hreflang="{k}" lang="{k}">{o["name"]}</a>' for k, o in C.items() if k != l)
    page(c['path'], l, c['title'], c['desc'], f'''<div class="w doc"><h1>{e(c['h1'])}</h1><p class="lede">{e(c['lede'])}</p>
<div class="tool" id="flu" data-t="{e(json.dumps(t, ensure_ascii=False))}"><div><div class="f c" style="border-top:0"><label for="fr">{e(c['rule'])}</label><select id="fr">{opt(a['rules'], 'fn' if l == 'de' else 'fei')}</select></div><div class="f c"><label for="fl">{e(c['last'])}</label><input id="fl" type="date"></div><div class="f c"><label for="fj">{e(a['stepq'])}</label><select id="fj">{opt(a['steps'], '3')}</select></div><div class="f c"><label for="fs">{e(a['date'])}</label><input id="fs" type="date"></div><p class="src" style="margin-top:14px">{e(c['private'])}</p></div>
<div class="res"><div class="mf" aria-hidden="true"><i class="pole ok" id="fp" style="--c:var(--oxford);--f:100%"></i></div><div aria-live="polite"><p class="say" id="fsay" style="margin-top:22px"></p><div id="fout" style="margin-top:14px"></div></div></div></div>
<h2>{e(c['h2'])}</h2><div class="scroll"><table><tr>{''.join(f'<th scope="col">{e(x)}</th>' for x in c['cols'])}</tr>{row(c['second'], d(21, 60), d(28, 70))}{row(c['third'], c['t_fei'], c['six'])}{row(c['later'], c['l_fei'], c['six'])}{row(c['start'], c['s_fei'], c['s_fn'])}</table></div><p>{e(c['note'])}</p>
<h2>{e(c['ah'])}</h2><p>{e(c['ap'])}</p><p><a class="btn" href="{APP}">{e(c['ab'])}</a></p>
<h2>{e(c['src'])}</h2><ul class="src"><li><a href="{SRC['fei']}">{e(a['src']['fei'])}</a></li><li><a href="{SRC['fn']}">{e(a['src']['fn'])}</a></li></ul><p class="src langs">{langs}</p></div>''',
     alt={k: o['path'] for k, o in C.items()}, updated='2026-12-25', ld={'@context':'https://schema.org','@type':'WebApplication','name':c['h1'],'url':URL+c['path'],'applicationCategory':'SportsApplication','operatingSystem':'Any','inLanguage':l,'offers':{'@type':'Offer','price':'0','priceCurrency':'EUR'}})

# ---------- guides ----------
for l in FULL:
    x = L[l]; base = x['guides']; o = 'de' if l == 'en' else 'en'; have = {m['slug'] for m in G[o]}
    items = ''.join(f'<li><a href="{base}{m["slug"]}/"><b>{e(m["h1"])}</b><span>{e(m["short"])}</span><span class="go" aria-hidden="true">→</span></a></li>' for m in G[l])
    if G[l]: page(base, l, H[l]['gt'], H[l]['gd'], f'<div class="w doc"><h1>{e(H[l]["gh"])}</h1><p class="lede">{e(H[l]["gd"])}</p><ul class="links">{items}</ul></div>', alt=L[o]['guides'] if G[o] else None)
    for m in G[l]:
        p = f'{base}{m["slug"]}/'; alt = f'{L[o]["guides"]}{m["alt"]}/' if m.get('alt') in have else None
        src = ''.join(f'<li><a href="{e(s["url"])}">{e(s["name"])}</a></li>' for s in m['sources'])
        ld = [{'@context':'https://schema.org','@type':'Article','headline':m['h1'],'description':m['description'],'dateModified':m['updated'],'inLanguage':l,'mainEntityOfPage':URL+p,'image':URL+'/assets/img/og.png','author':{'@type':'Organization','name':'Stablekept','url':URL+'/'},'publisher':{'@type':'Organization','name':'Stablekept'}},
              {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':x['gname'],'item':URL+base},{'@type':'ListItem','position':2,'name':m['h1'],'item':URL+p}]}]
        page(p, l, m['title'], m['description'], f'<article class="w doc"><p class="crumb"><a href="{base}">{x["gname"]}</a></p><h1>{e(m["h1"])}</h1><p class="lede">{e(m["short"])}</p>{m["body"]}<h2>{x["src"]}</h2><ul class="src">{src}</ul><p class="src">{x["upd"]}: {m["updated"]}. {x["note"]}</p></article>', alt=alt, ld=ld, updated=m['updated'])

# ---------- support (App Store support URL; button names must match the app's src/i18n) ----------
S = json.loads((R / 'content/support.json').read_text())
for l in FULL:
    c = S[l]; mail = f'<a href="mailto:{MAIL}">{MAIL}</a>'
    body = ''.join(f'<h2>{e(h)}</h2>' + ''.join(f'<p>{t}</p>' for t in ps) for h, ps in c['sections'])
    page(L[l]['support'], l, c['title'], c['desc'], f'<div class="w doc"><h1>{e(c["h1"])}</h1><p class="lede">{e(c["lede"])}</p><p><a class="btn" href="mailto:{MAIL}?subject=Stablekept%20Support">{e(c["cta"])}</a></p><p>{mail}</p>{body}</div>', alt=L[{'en': 'de', 'de': 'en'}[l]]['support'])

# ---------- legal ----------
page('/privacy/', 'en', 'Privacy Policy | Stablekept', 'How the Stablekept app and website handle data: your horses stay on your device. No account, no ads, no analytics.', f'''<div class="w doc"><h1>Privacy</h1><p class="lede">This policy covers the <a href="{APP}">Stablekept app for iPhone</a> and the website stablekept.com. In short: your horses, notes and costs stay on your device. There is no account, no advertising and no analytics.</p>
<h2>Controller</h2><p>Mendi Tekstilwaren, Dilara Demir Caglar, Fauststrasse 44a, 81827 München, Germany. <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2>The app: what stays on your device</h2><p>The app keeps what you enter in its own storage on your device. We have no server for it and cannot see it:</p><ul><li>horses, with photos, passport and microchip numbers</li><li>care schedule, providers, timeline, notes, costs and shows</li><li>the “If you can’t reach me” card, with phone numbers and insurance details</li><li>photos and PDFs you add to an entry</li><li>your settings</li></ul><p>“Erase everything” in Settings deletes this data, and so does deleting the app. A backup of your device, for example with iCloud, may include it. Apple’s settings and <a href="https://www.apple.com/legal/privacy/">Apple’s privacy policy</a> apply to that backup.</p>
<h2>The app: what leaves your device when you choose</h2><ul><li><strong>Care summary and card.</strong> They go where you send them from the share sheet.</li><li><strong>Backup file.</strong> It holds all your entries, photos and documents and is not encrypted. Keep it somewhere safe.</li><li><strong>Calendar.</strong> “Add to calendar” opens your device’s own form with the date filled in. The app does not read your calendar.</li></ul>
<h2>The app: permissions</h2><p>Reminders are planned on your device, without a push server. The app reads only the pictures and files you pick. It does not use your location, contacts, camera or microphone.</p>
<h2>The app: subscriptions</h2><p>Stablekept Pro is sold by Apple through the App Store. We never receive your payment details. You can manage or cancel it in <a href="https://apps.apple.com/account/subscriptions">your Apple subscriptions</a>. Apple’s <a href="https://www.apple.com/legal/internet-services/itunes/dev/stdeula/">standard licence agreement</a> applies to the app.</p><p>To check whether a subscription is active, the app uses RevenueCat, Inc., 1032 E Brandon Blvd #3003, Brandon, FL 33511, USA, as our processor. RevenueCat receives a random app user ID, the purchase data from the App Store (such as product, dates and transaction) and technical data such as device type, system version, IP address and the country derived from it. It does not receive your horses, notes, costs or photos.</p><p>Legal basis: performance of the contract, Art. 6(1)(b) GDPR. The data is stored in the USA under the EU Standard Contractual Clauses in <a href="https://www.revenuecat.com/dpa/">RevenueCat’s data processing agreement</a>, which also sets when it is deleted once we stop using the service. See <a href="https://www.revenuecat.com/privacy/">RevenueCat’s privacy policy</a>.</p>
<h2>The app: diagnostics</h2><p>The app contains no analytics, advertising or crash reporting service. If you allow it in the iOS settings, Apple shares crash and usage statistics with developers. See <a href="https://www.apple.com/legal/privacy/data/en/device-analytics/">Apple’s device analytics notice</a>.</p>
<h2>The website</h2><p>This site sets no cookies, runs no analytics and loads no third-party fonts or scripts. There is no account and no form.</p><p>The planner, calculator and flu jab checker run entirely in your browser. The planner saves your entries in your browser's local storage so they are there next time. They are never sent to us. Clear the site data in your browser to remove them.</p>
<h2>Website hosting</h2><p>The site is hosted on GitHub Pages (GitHub, Inc., USA). GitHub processes technical access data such as your IP address to deliver the pages and keep the service secure. Legal basis: legitimate interest, Art. 6(1)(f) GDPR. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>.</p>
<h2>Email</h2><p>If you write to us, we use your message and address to answer you and delete them when they are no longer needed.</p>
<h2>Children</h2><p>The app and the website are not directed at children.</p>
<h2>Your rights</h2><p>You can view, correct, export and delete what the app stores yourself, in the app. For anything else, write to us. You can ask for access, correction, deletion, restriction or a copy of your data, object to processing, and complain to a data protection authority. Ours is the <a href="https://www.lda.bayern.de/">Bayerisches Landesamt für Datenschutzaufsicht</a>.</p>
<h2>Changes</h2><p>We update this page when the app or the website changes how it handles data.</p><p class="src">Last updated: 25 December 2026</p></div>''')
page('/impressum/', 'de', 'Impressum | Stablekept', 'Anbieterkennzeichnung nach § 5 DDG für stablekept.com.', f'''<div class="w doc"><h1>Impressum</h1><p class="lede">Angaben gemäß § 5 DDG</p><p>Mendi Tekstilwaren<br>Dilara Demir Caglar<br>Fauststrasse 44a<br>81827 München<br>Deutschland</p><h2>Kontakt</h2><p>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a><br>Telefon: +49 176 41590534</p><h2>Verantwortlich für den Inhalt</h2><p>Dilara Demir Caglar, Anschrift wie oben.</p><h2>Verbraucherstreitbeilegung</h2><p>Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p></div>''')
page('/404.html', 'en', 'Page not found | Stablekept', 'This page does not exist.', '<div class="w doc"><h1>Refusal at this fence.</h1><p class="lede">That page does not exist.</p><p><a class="btn" href="/">Back to the start</a></p></div>', noindex=True)

(R/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{URL}{p}</loc><lastmod>{u}</lastmod></url>\n' for p, u in pages) + '</urlset>\n')
(R/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n'); (R/'CNAME').write_text('stablekept.com\n'); (R/'.nojekyll').write_text('')

# ---------- checks ----------
bad = 0
for f in R.rglob('*.html'):
    if 'content' in f.parts: continue
    s = f.read_text()
    for h in set(re.findall(r'(?:href|src)="(/[^"#?]*)', s)):
        t = R / h.strip('/'); t = t / 'index.html' if h.endswith('/') else t
        if not t.exists(): print('BROKEN', f.relative_to(R), h); bad += 1
    d = html.unescape(re.search(r'name="description" content="([^"]*)', s)[1]); ti = html.unescape(re.search(r'<title>(.*?)</title>', s)[1])
    if len(ti) > 62: print('LONG TITLE', len(ti), ti)
    if len(d) > 165: print('LONG DESC', len(d), f.relative_to(R))
    if s.count('<h1') != 1: print('H1', f); bad += 1
print(len(pages), 'pages,', bad, 'problems'); raise SystemExit(bool(bad))
