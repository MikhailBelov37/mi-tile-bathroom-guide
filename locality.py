"""Create public, printable, script-free worksheets from the same data as the calculator."""
from html import escape as esc
from datetime import date
from urllib.parse import urlsplit, urlunsplit, urlencode, parse_qsl

from planner import DATA, WORK

BASE = 'https://mikhailbelov37.github.io/mi-tile-bathroom-guide/'
REPO = 'https://github.com/MikhailBelov37/mi-tile-bathroom-guide'
REGION = 'Greater Sacramento, CA'


def slug(place):
    return place.lower().replace(' ', '-')


def filename(place):
    return 'guide-' + slug(place) + '.html'


def link_to(source, origin):
    u = urlsplit(source)
    if u.scheme != 'https' or u.hostname not in ('micatile.info', 'www.houzz.com'):
        raise ValueError('Review external reference before publishing')
    if u.hostname == 'micatile.info':
        params = dict(parse_qsl(u.query))
        params.update(utm_source='github', utm_medium='referral',
                      utm_campaign='mi_bathroom_guide', utm_content=origin)
        u = u._replace(query=urlencode(params))
    return esc(urlunsplit(u))


def directory(active=''):
    items = []
    for city in sorted(a['city'] for a in DATA['areas']):
        current = ' aria-current="page"' if city == active else ''
        items.append(f'<a href="{filename(city)}"{current}>{esc(city)}</a>')
    return '<div class="places" role="navigation" aria-label="City worksheets">' + ' '.join(items) + '</div>'


def worksheet(area, projects, answers, label):
    city = area['city']
    nearby = area['examples'] == 'nearby'
    source = 'worksheet_' + slug(city)
    title = 'Bathroom remodeling in ' + city + ', CA'
    topic = esc(area['lead_question'])
    note = 'Nearby projects in Loomis and Rocklin' if nearby else 'Projects in ' + esc(city)
    ref = 'Check service area on Houzz' if nearby else 'See the Mi Tile cost calculator'
    reviewed = date.fromisoformat(DATA['reviewed']).strftime('%B %d, %Y')
    intro = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>{esc(title)} | Mi Tile Installation Experts</title>
<meta name="description" content="{topic} Check the work, costs and questions for a bathroom remodel in {esc(city)} with Mi Tile Installation Experts.">
<link rel="canonical" href="{BASE}{filename(city)}">
<link rel="stylesheet" href="worksheet.css">
</head>
<body>
<header><div><a class="name" href="./index.html"><i>Mi</i> <span>Mi Tile<br>Installation Experts</span></a>
<a href="./index.html#compare">Compare bids</a></div></header>
<main>
<div class="intro">
<p class="place">{esc(title)}</p>
<h1>{topic}</h1>
<p class="answer">{esc(area['planning_note'])}</p>
<a class="reference" href="{link_to(area['source'],source)}">{ref}</a>
</div>
<aside><h2>At the walkthrough</h2><p>{esc(area['action'])}</p></aside>
<section><h2>Check these five items</h2>
<p class="note">Mark each item as you verify it in writing. Print a copy to keep your checks. The figures are separate Mi Tile planning examples in USD. Some choices overlap. The homes below have their own scopes and budgets.</p>
<ul>"""
    rows = [intro]
    for code in area['work_ids']:
        w = WORK[code]
        rows.append(f"""<li>
<label><input type="checkbox"><span>{esc(w['work'])}</span></label>
<div class="sum">{esc(label(w))} <small>{esc(w['unit'])}</small></div>
<p>{esc(w['scope'])} <a class="reference" href="{link_to(w['source'],source)}">Source {code}</a></p>
</li>""")
    rows.append(f'</ul><a href="./index.html#work">Browse all work and unit costs</a></section><section><h2>{note}</h2>')
    for k in area['project_ids']:
        p = projects[k]
        rows.append(f"""<article>
<div><p class="place">{esc(p['city'])} · {esc(p['project_type'])}</p>
<h3>{esc(p['title'])}</h3></div>
<div><p>{esc(p['scope'])}</p>
<p class="ask">{esc(p['question'])}</p>
<a href="{link_to(p['source'],source + '_' + k.lower())}">View project photos in {esc(p['city'])}</a></div>
</article>""")
    rows.append('</section><section><h2>Questions for your contractor</h2>')
    for k in area['faq_ids']:
        f = answers[k]
        rows.append(f"""<div class="question"><h3>{esc(f['question'])}</h3>
<p>{esc(f['answer'])} <a class="reference" href="{link_to(f['source'],source)}">Source {k}</a></p></div>""")
    rows.append(f"""<p class="next"><a href="./index.html#tools">Calculate tile quantities</a>
<a href="./index.html#questions">Browse all questions</a></p></section>
<footer><h2>More city worksheets</h2>{directory(city)}
<p>Mi Tile Installation Experts · {REGION}<br>Reviewed {reviewed} · <a href="./index.html#budget">Sample budgets</a></p></footer>
</main></body></html>
""")
    return '\n'.join(rows)


def pages(projects, answers, label, extra=()):
    output = {filename(a['city']): worksheet(a, projects, answers, label) for a in DATA['areas']}
    urls = [''] + sorted(output) + list(extra)
    output['sitemap.xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                             ''.join(f'  <url><loc>{BASE}{path}</loc></url>\n' for path in urls) +
                             '</urlset>\n')
    return output
