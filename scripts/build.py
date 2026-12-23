#!/usr/bin/env python3
"""Builds the static site into the repo root. Edit this file, content/ or assets/; never the generated HTML."""
import json, re, shutil, html
from pathlib import Path
R = Path(__file__).resolve().parent.parent
URL = 'https://stablekept.com'; MAIL = 'support@stablekept.com'; TODAY = '2026-12-22'
e = html.escape
pages = []

L = {
 'en': dict(home='/', nav=[('/horse-care-schedule/','Care planner'),('/horse-cost-calculator/','Cost calculator'),('/guides/','Guides')], skip='Skip to content', other=('/de/','Deutsch','de'), foot='Horse care and cost log, in development for iPhone and Android.', privacy='Privacy', contact='Contact', support='/support/', sname='Support', guides='/guides/', gname='Guides', src='Sources', upd='Last checked', note='General information, not veterinary advice. Your vet and farrier know your horse.'),
 'de': dict(home='/de/', nav=[('/de/pferdekosten-rechner/','Kostenrechner'),('/de/ratgeber/','Ratgeber')], skip='Zum Inhalt', other=('/','English','en'), foot='Pflege- und Kostenbuch für Pferde, in Entwicklung für iPhone und Android.', privacy='Datenschutz (EN)', contact='Kontakt', support='/de/support/', sname='Hilfe', guides='/de/ratgeber/', gname='Ratgeber', src='Quellen', upd='Zuletzt geprüft', note='Allgemeine Informationen, kein tierärztlicher Rat. Tierarzt und Hufschmied kennen dein Pferd.'),
}

def top(l, hero=False, alt=None):
    x = L[l]; nav = ''.join(f'<a href="{h}">{t}</a>' for h, t in x['nav'])
    o = (alt or x['other'][0], x['other'][1], x['other'][2])
    return f'<header class="top"><div class="w"><a class="brand" href="{x["home"]}"><img src="/assets/img/icon-192.png" width="36" height="36" alt=""> Stablekept</a><nav aria-label="{"Hauptmenü" if l=="de" else "Main"}">{nav}</nav><a class="lang" href="{o[0]}" hreflang="{o[2]}" lang="{o[2]}">{o[1]}</a></div></header>'

def page(path, l, title, desc, body, alt=None, ld=None, hero=False, noindex=False, updated=TODAY):
    x = L[l]; links = ''
    if alt:
        pair = {l: path, ('de' if l == 'en' else 'en'): alt}
        links = ''.join(f'<link rel="alternate" hreflang="{k}" href="{URL}{v}">' for k, v in sorted(pair.items())) + f'<link rel="alternate" hreflang="x-default" href="{URL}{pair["en"]}">'
    head = top(l, hero, alt)
    lds = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>' if ld else ''
    main = f'<div class="hero">{head}<main id="main">{body[0]}</div>{body[1]}</main>' if hero else f'{head}<main id="main">{body}</main>'
    doc = f'''<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{URL}{path}">'}{links}
<meta property="og:type" content="website"><meta property="og:site_name" content="Stablekept"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{URL}{path}"><meta property="og:image" content="{URL}/assets/img/og.png"><meta property="og:locale" content="{'de_DE' if l=='de' else 'en_US'}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{'#17402f' if hero else '#f1f3ee'}"><link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/sofia-cond-800.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/assets/css/site.css">{lds}</head>
<body><a class="skip" href="#main">{x['skip']}</a>
{main}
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

for d in ['guides', 'de', 'horse-care-schedule', 'horse-cost-calculator', 'privacy', 'impressum', 'support']: shutil.rmtree(R / d, ignore_errors=True)
G = {l: guides(l) for l in L}
for l in L:
    for m in G[l]:
        for h in held: m['body'] = re.sub(rf'<a href="{re.escape(h)}">(.*?)</a>', r'\1', m['body'], flags=re.S)
    if not G[l]: L[l]['nav'] = [n for n in L[l]['nav'] if n[0] != L[l]['guides']]  # hide the hub until guides exist

# ---------- home ----------
H = json.loads((R / 'content/home.json').read_text())
def home(l):
    c = H[l]; g = G[l][:6]
    shot = lambda n, a: f'<img class="shot" src="/assets/img/{n}-390.webp" srcset="/assets/img/{n}-390.webp 390w,/assets/img/{n}-780.webp 780w" sizes="330px" width="390" height="844" loading="lazy" alt="{e(a)}">'
    rules = lambda r: '<ul class="rules">' + ''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in r) + '</ul>'
    subj = c['mail_subject'].replace(' ', '%20')
    hero = f'''<div class="w hg"><div><h1>{e(c['h1'])}</h1><p class="lede">{e(c['lede'])}</p><div class="row"><a class="btn" href="{c['cta_href']}">{e(c['cta'])}</a><a class="btn line" href="mailto:{MAIL}?subject={subj}">{e(c['notify'])}</a></div></div>
<div><p class="say" id="say" aria-live="polite">{e(c['demo']['down'])}</p><div class="fence" id="demo" data-t="{e(json.dumps(c['demo'], ensure_ascii=False))}" style="--n:5;min-height:368px"></div><button class="btn" id="lift" type="button" style="width:100%">{e(c['demo']['lift'])}</button></div></div>'''
    tools = ''.join(f'<li><a href="{h}"><b>{e(t)}</b><span>{e(d)}</span><span class="go" aria-hidden="true">→</span></a></li>' for h, t, d in c['tools'] + [[f"{L[l]['guides']}{m['slug']}/", m['h1'], m['short']] for m in g])
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in c['faq'])
    rest = f'''<section class="b"><div class="w two">{shot('today', c['alt1'])}<div><h2>{e(c['s1'])}</h2><p style="margin-top:20px">{e(c['s1p'])}</p>{rules(c['s1r'])}</div></div></section>
<section class="b"><div class="w two"><div><h2>{e(c['s2'])}</h2><p style="margin-top:20px">{e(c['s2p'])}</p>{rules(c['s2r'])}</div>{shot('costs', c['alt2'])}</div></section>
<section class="b"><div class="w"><h2>{e(c['s3'])}</h2><ul class="links">{tools}</ul></div></section>
<section class="b"><div class="w two top"><h2>{e(c['s4'])}</h2><div>{faq}</div></div></section>'''
    ld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Stablekept', 'url': URL + L[l]['home'], 'inLanguage': l}, {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Stablekept', 'url': URL + '/', 'logo': URL + '/assets/img/icon-512.png'}]
    page(L[l]['home'], l, c['title'], c['desc'], (hero, rest), alt=L[l]['other'][0], ld=ld, hero=True)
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
<h2>From a plan to a record</h2><p>A schedule tells you what is next. A record tells the next vet what already happened. Stablekept, the app we are building, keeps both for every horse and adds up what each visit cost.</p></div>''',
 ld={'@context':'https://schema.org','@type':'WebApplication','name':'Horse care schedule planner','url':URL+'/horse-care-schedule/','applicationCategory':'LifestyleApplication','operatingSystem':'Any','offers':{'@type':'Offer','price':'0','priceCurrency':'USD'}})

# ---------- calculator ----------
def calc(l, path, alt):
    c = H[l]['calc']
    f = ''.join(f'<div class="f c"><label for="{k}">{e(t)}<small>{e(s)}</small></label><input id="{k}" name="{k}" type="number" inputmode="decimal" min="0" step="any" value="{v}"></div>' for k, t, s, v in c['fields'])
    cur = ''.join(f'<option{" selected" if x==c["cur"] else ""}>{x}</option>' for x in ['USD','EUR','GBP','CHF','CAD','AUD'])
    page(path, l, c['title'], c['desc'], f'''<div class="w doc"><h1>{e(c['h1'])}</h1><p class="lede">{e(c['lede'])}</p><div class="tool" id="calc" data-l="{e(json.dumps(c['labels'], ensure_ascii=False))}"><div><div class="f c"><label for="cur">{e(c['curl'])}</label><select id="cur">{cur}</select></div>{f}<p class="src" style="margin-top:14px">{e(c['ex'])}</p></div>
<div class="res"><p style="margin:0">{e(c['year'])}</p><p class="big" id="tot" aria-live="polite"></p><p id="mon" style="color:var(--ink2);margin-top:8px"></p><div id="bars"></div></div></div>{c['body']}</div>''', alt=alt, ld={'@context':'https://schema.org','@type':'WebApplication','name':c['h1'],'url':URL+path,'applicationCategory':'FinanceApplication','operatingSystem':'Any','inLanguage':l,'offers':{'@type':'Offer','price':'0','priceCurrency':c['cur']}})
calc('en', '/horse-cost-calculator/', '/de/pferdekosten-rechner/'); calc('de', '/de/pferdekosten-rechner/', '/horse-cost-calculator/')

# ---------- guides ----------
for l in L:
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
for l in L:
    c = S[l]; mail = f'<a href="mailto:{MAIL}">{MAIL}</a>'
    body = ''.join(f'<h2>{e(h)}</h2>' + ''.join(f'<p>{t}</p>' for t in ps) for h, ps in c['sections'])
    page(L[l]['support'], l, c['title'], c['desc'], f'<div class="w doc"><h1>{e(c["h1"])}</h1><p class="lede">{e(c["lede"])}</p><p><a class="btn" href="mailto:{MAIL}?subject=Stablekept%20Support">{e(c["cta"])}</a></p><p>{mail}</p>{body}</div>', alt=L[{'en': 'de', 'de': 'en'}[l]]['support'])

# ---------- legal ----------
page('/privacy/', 'en', 'Privacy Policy | Stablekept', 'What this website does with your data: no cookies, no analytics, no account. Planner entries stay in your browser.', f'''<div class="w doc"><h1>Privacy</h1><p class="lede">This page covers the website stablekept.com. The app gets its own policy before it is released.</p>
<h2>Controller</h2><p>Mendi Tekstilwaren, Dilara Demir Caglar, Fauststrasse 44a, 81827 München, Germany. <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2>What we collect</h2><p>This site sets no cookies, runs no analytics and loads no third-party fonts or scripts. There is no account and no form.</p>
<h2>Planner and calculator</h2><p>Both run entirely in your browser. The planner saves your entries in your browser's local storage so they are there next time. They are never sent to us. Clear the site data in your browser to remove them.</p>
<h2>Hosting</h2><p>The site is hosted on GitHub Pages (GitHub, Inc., USA). GitHub processes technical access data such as your IP address to deliver the pages and keep the service secure. Legal basis: legitimate interest, Art. 6(1)(f) GDPR. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>.</p>
<h2>Email</h2><p>If you write to us, we use your message and address to answer you and delete them when they are no longer needed.</p>
<h2>Your rights</h2><p>You can ask for access, correction, deletion or restriction, object to processing, and complain to a data protection authority.</p><p class="src">Last updated: 22 December 2026</p></div>''')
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
