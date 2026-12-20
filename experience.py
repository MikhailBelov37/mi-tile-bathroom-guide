"""Public, reviewed records only. Build static reading pages and local calculators."""
from collections import Counter
from datetime import date
from html import escape
import json
import re
import sys
from urllib.parse import urlsplit

import handbook
from locality import BASE, link_to
from planner import ROOT, DATA, WORK

TOOLS = dict(conversion='Tub to shower', curbless='Curbless entry', formats='Tile formats',
             extras='Extra costs', packages='Bathroom packages', timeline='Working days')
PAGES = ('field-notes.html', 'calculators.html', 'sources.html', handbook.HUB, handbook.MEDIA)
ALL_PAGES = PAGES + handbook.TOPIC_PAGES
CHANNEL = dict(A='Article', P='Project', Y='YouTube', H='Houzz', I='Instagram')
CLEAN = re.compile(r'@|https?:|www\.|<|>|\b(?:drive|docs)\.google|libfile_|/workspace/|'
                   r'\b(?:\d[ .()-]*){10,}\b|\b\d+ +[A-Za-z ]+ (?:St|Rd|Blvd|Ave|Dr|Way|Ln|Ct)\b', re.I)
PATHS = {
    'Y': r'https://www\.youtube\.com/shorts/[\w-]{11}',
    'H': r'https://www\.houzz\.com/hznb/projects/[\w%.-]+-pj-vj~\d+',
    'I': r'https://www\.instagram\.com/(?:mi\.tile\.experts/)?(?:reel|p)/[\w-]+/',
    'P': r'https://micatile\.info/portfolio/[\w-]+/',
    'A': r'https://micatile\.info/\d{4}/\d\d/\d\d/[\w-]+/',
}


def catalog():
    return json.loads((ROOT / 'experience.json').read_text(encoding='utf-8'))


def source_key(s):
    url = urlsplit(s['url'])
    # Match the same Instagram post across branded and short link formats.
    return (s['id'][0], url.path.rstrip('/').split('/')[-1].split('~')[-1])


def validate(data):
    if set(data) != {'reviewed', 'notes', 'sources'}:
        raise ValueError('Unexpected data fields')
    date.fromisoformat(data['reviewed'])
    ids, titles, links = set(), set(), set()
    for note in data['notes']:
        if set(note) != set('id group origin calc title context check record'.split()):
            raise ValueError('Unexpected note fields')
        if note['calc'] not in TOOLS or not re.fullmatch('[a-z][a-z0-9-]*', note['id']):
            raise ValueError('Invalid tool or note ID')
        title = ' '.join(note['title'].lower().split())
        if title in titles or note['id'] in ids:
            raise ValueError('Duplicate note')
        ids.add(note['id'])
        titles.add(title)
    note_ids = ids.copy()
    for source in data['sources']:
        if set(source) != {'id', 'topic', 'label', 'kind', 'url'}:
            raise ValueError('Unexpected source fields')
        code = source['id']
        if not re.fullmatch('[APHYI][0-9]{3,}', code) or source['topic'] not in note_ids:
            raise ValueError('Check source reference')
        if not re.fullmatch(PATHS[code[0]], source['url'], re.ASCII):
            raise ValueError('Check public URL for ' + code)
        if code in ids or source_key(source) in links:
            raise ValueError('Duplicate source ' + code)
        ids.add(code)
        links.add(source_key(source))
    for row in data['notes'] + data['sources']:
        for k, v in row.items():
            if k != 'url' and (not v.strip() or len(v) > 650 or CLEAN.search(v) or any(ord(c)<32 for c in v)):
                raise ValueError('Review text in ' + row['id'] + '/' + k)


def merge(base, additions):
    """Append reviewed records without replacing any identifiers or data silently."""
    if additions.keys() != base.keys() or additions['reviewed'] < base['reviewed']:
        raise ValueError('Use the current record structure and review date')
    merged = {'reviewed': additions['reviewed']}
    for name in ('notes', 'sources'):
        index = {r['id']: r for r in base[name]}
        for row in additions[name]:
            if index.setdefault(row['id'], row) != row:
                raise ValueError('Conflicting ID ' + row['id'])
        merged[name] = list(index.values())
    validate(merged)
    return merged


def attr(s):
    return escape(s, quote=True)


def page(name, title, desc, body, script, reviewed):
    def nav(filename, label):
        current = ' aria-current="page"' if filename == name else ''
        return f'<a href="{filename}"{current}>{label}</a>'
    home = link_to('https://micatile.info/', name.removesuffix('.html'))
    public_links = {
        **handbook.intros(handbook.load(), {s["id"]:s for s in catalog()["sources"]}),
        PAGES[0]: (DATA['portfolio'], 'See finished projects'),
        PAGES[1]: (DATA['comparison'], 'Compare written estimates'),
        PAGES[2]: (DATA['portfolio'], 'Browse the Mi Tile portfolio'),
    }
    target, caption = public_links[name]
    referral = link_to(target, name.removesuffix('.html') + '_intro')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>{attr(title)} | Mi Tile · Greater Sacramento</title>
<meta name="description" content="{attr(desc)}">
<link rel="canonical" href="{BASE}{name}"><link rel="stylesheet" href="experience.css"></head>
<body><header><div class="wrap row"><a class="brand" href="index.html"><i>Mi</i> Tile Installation Experts</a>
<button type="button" id="print">Print view</button></div></header>
<div class="wrap"><nav aria-label="Guide">
{nav("index.html","Budget guide")}{nav(handbook.HUB,"Knowledge library")}{nav(PAGES[0],"Field notes")}{nav(PAGES[1],"Calculators")}{nav(PAGES[2],"Source index")}{nav(handbook.MEDIA,"Profiles &amp; series")}</nav>
<main><div class="intro"><div class="tag">Greater Sacramento &nbsp; / &nbsp; California</div>
<h1>{attr(title)}</h1><p>{attr(desc)}</p><p><a class="go" href="{referral}">{caption} at micatile.info ↗</a></p></div>
{body}</main>
<footer><a href="{home}">See more work at micatile.info ↗</a><span>Mi Tile Installation Experts · Reviewed {reviewed}</span></footer></div>
<script>
"use strict";
document.getElementById("print").onclick = () => window.print();
{script}
</script></body></html>
'''


FILTER = """
const term=document.querySelector('#term'), group=document.querySelector('#group');
const items=[...document.querySelectorAll('article')];
function filter(){
  const terms=term.value.toLowerCase().trim().split(/ +/);
  let n=0;
  for(const item of items) {
    const words=(item.textContent+' '+item.id+' '+item.dataset.extra).toLowerCase();
    item.hidden=!!((group.value && item.dataset.group!==group.value)||terms.some(x=>!words.includes(x)));
    if(!item.hidden)n++;
  }
  document.querySelector('#result').textContent=n?n+' of '+items.length:'No matches. Try fewer words.';
}
term.oninput=group.onchange=filter;
document.querySelector('#reset').onclick=()=>{term.value=group.value='';filter();term.focus()};
function anchor(){
  const item=items.find(x=>'#'+x.id===location.hash);
  if(!item)return;
  if(item.hidden){term.value=group.value='';filter()}
  item.scrollIntoView();
}
filter();
window.addEventListener('hashchange',anchor);
anchor();
"""


def listing(rows, groups, label):
    options = ''.join(f'<option>{attr(x)}</option>' for x in sorted(set(groups)))
    return f'''<div class="filter"><label>Search {label}<input id="term" type="search" placeholder="Try niche, floor or glass"></label>
<label>Filter<select id="group"><option value="">All {label}</option>{options}</select></label>
<button id="reset">Clear</button><span id="result" role="status"></span></div>
<div class="library {label}">{''.join(rows)}</div>'''


def reference(source):
    url = source['url']
    if source['id'][0] in 'AP':
        return link_to(url, 'field_' + source['id'].lower())
    return attr(url)


def generate():
    data = catalog()
    validate(data)
    notes = {n['id']: n for n in data['notes']}
    refs = data['sources']
    guide = handbook.load()
    resources = {s['id']: s for s in refs}
    handbook.verify(guide, notes, resources, TOOLS, CLEAN)
    when = max(data['reviewed'], guide['reviewed'])
    fields, sources = [], []
    for key, n in notes.items():
        group, origin, title, context, check, record = (attr(n[k]) for k in
                  ('group','origin','title','context','check','record'))
        tool = n['calc']
        items = [s for s in refs if s['topic'] == key]
        more = ''
        if items:
            links = ''.join(f'<li><a href="{reference(s)}">{CHANNEL[s["id"][0]]} · {attr(s["label"])}</a></li>'
                            for s in items)
            more = f'<details><summary>Related examples ({len(items)})</summary><ul>{links}</ul></details>'
        extra = attr(' '.join(s['label'] for s in items))
        fields.append(f'''<article id="{key}" data-group="{group}" data-extra="{extra}">
<div class="tag">{group} · {origin}</div><h2><a href="#{key}">{title}</a></h2><p>{context}</p>
<h3>What to check</h3><p>{check}</p><p class="take"><b>Keep on file</b> {record}</p>
{more}{handbook.navigation(guide,n,resources)}<a class="go" href="calculators.html#{tool}">{TOOLS[tool]} calculator →</a></article>
''')
    for s in refs:
        key, topic = s['id'], s['topic']
        channel = CHANNEL[key[0]]
        title = attr(notes[topic]['title'])
        sources.append(f'''<article id="{key}" data-group="{channel}" data-extra="{topic}">
<div class="tag">{channel} · {key} · {attr(s['kind'])}</div><h2><a href="{reference(s)}">{attr(s['label'])} ↗</a></h2>
<a class="go" href="field-notes.html#{topic}">{title}</a></article>
''')
    context = ('<p class="hint">Use these questions with your installer. Project observations belong to individual jobs. '
               'Design concepts illustrate choices. Check the selected system, local requirements and site conditions with the appropriate professional.</p>')
    result = {PAGES[0]:page(PAGES[0], 'Remodeling field notes',
        f'{len(fields)} practical checks from Mi Tile projects, homeowner questions and estimate reviews. Pick a topic to see what to measure, photograph or ask for in writing.',
        context + listing(fields, [n['group'] for n in notes.values()], 'topics'), FILTER, when)}
    counts = Counter(CHANNEL[s['id'][0]] for s in refs)
    intro = '<p class="hint">' + ' &nbsp; · &nbsp; '.join(f'{k} {v}' for k,v in counts.items()) + '</p>'
    result[PAGES[2]] = page(PAGES[2], 'Project & media index',
        'Find the field note behind a Mi Tile article, photo set or video. Labels describe the topic. Multiple posts can show one project. Some platforms require sign-in.',
        intro + '<p>For posts on Nextdoor, Facebook, TikTok and other channels, see <a href="profiles.html">the video series directory</a>. Examples are grouped by subject. A title or photo alone cannot verify concealed work. Video notes use descriptions where available, not audio transcripts.</p>' +
        listing(sources, list(counts), 'sources'), FILTER, when)
    tabs = ''.join(f'<a href="#{k}">{v}</a>' for k,v in TOOLS.items())
    details = f'''<div class="tools" aria-label="Choose a calculator">{tabs}</div>
<noscript>Turn on JavaScript for local calculations. Field notes and source links also work without it.</noscript>
<section id="active"></section>
<p class="hint">Time estimates use working days. Cost examples use US dollars and Mi Tile work ranges reviewed {DATA['reviewed']}. Each example covers only the listed work. Confirm conditions, delivery, tax, permits and product selections separately. No quote is submitted. Values stay on this page.</p>
<p><a href="index.html#work">View the work catalog</a> · <a href="{link_to(DATA["calculator"],"calculators")}">Open the full bathroom planner on micatile.info ↗</a></p>'''
    prices = {k: [v['work'], v['usd']['low'], v['usd']['high']] for k,v in WORK.items()
              if v['usd'] and v['usd']['high'] is not None}
    js = (ROOT / 'calculators.template.txt').read_text(encoding='utf-8')
    js = js.replace('@@RATES@@', json.dumps(prices, ensure_ascii=False).replace('<',r'\u003c'))
    result[PAGES[1]] = page(PAGES[1], 'Bathroom calculators',
        'Compare six remodeling decisions. Edit the sample measurements, check the work included and print a breakdown for your walk-through.',
        details, js, when)
    result.update(handbook.generate(guide, notes, resources, TOOLS, page, when))
    return result


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != '--merge':
        sys.exit('Usage: python3 experience.py --merge reviewed-batch.json')
    with open(sys.argv[2], encoding='utf-8') as inp:
        updated = merge(catalog(), json.load(inp))
    target = ROOT / 'experience.json'
    tmp = target.with_suffix('.tmp')
    tmp.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    tmp.replace(target)
