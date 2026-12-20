"""Generate the topic checklists and cross-channel directory from reviewed, public data."""
from datetime import date
from html import escape as esc
import json
import re
from urllib.parse import urlsplit

from planner import ROOT
from locality import link_to

TOPICS = ('hiring', 'waterproofing', 'shower-design', 'leak-repair',
          'tile-work', 'estimates', 'interiors')
TOPIC_PAGES = tuple(k + '.html' for k in TOPICS)
HUB = 'library.html'
MEDIA = 'profiles.html'
GUIDANCE = frozenset("""consumer.ftc.gov cdn-global.laticrete.com www.oatey.com cslb.ca.gov web.cslb.ca.gov www.cslb.ca.gov
www2.cslb.ca.gov development.saccounty.gov dreamline.com sacramentoready.saccounty.gov
tcnatile.com www.ceramictilefoundation.org www.cityofsacramento.gov www.custombuildingproducts.com
www.epa.gov www.jm.com www.naturalstoneinstitute.org www.schluter.com www.hvi.org""".split())
SOCIAL = frozenset("""nextdoor.com share.google www.biggerpockets.com www.facebook.com
www.houzz.com www.instagram.com www.linkedin.com www.pinterest.com www.reddit.com
www.threads.com www.thumbtack.com www.tiktok.com www.youtube.com""".split())


def load():
    return json.loads((ROOT / 'library.json').read_text(encoding='utf-8'))


def route(data, note):
    return data['overrides'].get(note['id'], data['routes'][note['group']])


def valid_link(url, hosts):
    parts = urlsplit(url)
    if (parts.scheme != 'https' or parts.netloc not in hosts or not parts.path.startswith('/')
            or parts.fragment or any(ord(x) < 33 for x in url)
            or re.search(r'(?i)/(?:(?:wp-)?admin|messages|settings|edit|login|studio|drafts?|inbox|manage)(?:/|$)|[<>"\\]', url)
            or (parts.query and url != 'https://www.custombuildingproducts.com/wp-content/themes/custombuildingproducts/product_pdf.php?id=656')):
        raise ValueError('Unreviewed external destination')


def verify(data, notes, resources, tools, clean):
    def check_text(value):
        if not value.strip() or clean.search(value) or any(ord(x) < 32 for x in value):
            raise ValueError('Review public wording')
    date.fromisoformat(data['reviewed'])
    chapters, refs = data['chapters'], data['references']
    if set(chapters) != set(TOPICS) or set(data['overrides']) - set(notes):
        raise ValueError('Unmapped chapter or field note')
    def internal(code):
        if code not in resources or code[0] not in 'AP':
            raise ValueError('An article or project is required')
    for note in notes.values():
        name, code = route(data, note)
        if name not in chapters:
            raise ValueError('Unmapped topic')
        internal(code)
    for label, url in data['profiles'].items():
        check_text(label)
        valid_link(url, SOCIAL)
    for label, url in refs.values():
        valid_link(url, GUIDANCE)
        check_text(label)
    for entry in data['series']:
        check_text(entry['title'])
        internal(entry['resource'])
        if entry['note'] not in notes:
            raise ValueError('Unmapped publication')
        for platform, url in entry['links'].items():
            check_text(platform)
            valid_link(url, SOCIAL)
            if urlsplit(url).hostname == 'nextdoor.com' and not re.fullmatch('/p/[A-Za-z0-9_-]+/?', urlsplit(url).path):
                raise ValueError('Use a verified company post')
    used, questions = set(), set()
    for key, chapter in chapters.items():
        internal(chapter['source'])
        check_text(chapter['title'])
        check_text(chapter['intro'])
        if (chapter['tool'] not in tools or not chapter['cards'] or key in chapter['related']
                or not set(chapter['related']) <= set(TOPICS)):
            raise ValueError('Bad topic link')
        for card in chapter['cards']:
            internal(card['source'])
            if (not card['refs'] or set(card['refs']) - set(refs)
                    or card['note'] not in notes or route(data, notes[card['note']])[0] != key
                    or card['question'] in questions):
                raise ValueError('Check guidance and cross-references')
            used.update(card['refs'])
            questions.add(card['question'])
            for field in ('question', 'check', 'guidance'):
                check_text(card[field])
    if used != set(refs):
        raise ValueError('Unlinked external reference')


def external(pair):
    label, url = pair
    return f'<a href="{esc(url)}">{esc(label)} ↗</a>'


def site_link(source, campaign, label=None):
    title = label or source['label']
    return f'<a href="{link_to(source["url"], campaign)}">{esc(title)} ↗</a>'


def note_link(n):
    return f'<a href="field-notes.html#{n["id"]}">{esc(n["title"])}</a>'


def navigation(data, note, resources):
    slug, code = route(data, note)
    chapter = data['chapters'][slug]
    suffix = '#' + note['id'] if any(c['note']==note['id'] for c in chapter['cards']) else ''
    direct = next((s for s in resources.values() if s['topic'] == note['id'] and s['id'][0] == 'A'), None)
    main = direct or next((s for s in resources.values() if s['topic']==note['id'] and s['id'][0]=='P'), resources[code])
    return (f'<div class="related"><a href="{slug}.html{suffix}">{esc(chapter["title"])}</a>'
            f'{site_link(main, "note_"+note["id"], "Mi Tile · " + main["label"])}</div>')


def intros(data, resources):
    targets = {HUB: ('https://micatile.info/posts/', 'Read the Mi Tile articles'),
               MEDIA: ('https://micatile.info/portfolio/', 'Explore completed projects')}
    for slug, ch in data['chapters'].items():
        targets[slug+'.html'] = resources[ch['source']]['url'], 'Read the related Mi Tile article'
    return targets


PROGRESS = """
const rows=[...document.querySelectorAll('input[type=checkbox]')];
function count(){
  document.querySelector('#checked').textContent=rows.filter(box=>box.checked).length+' of '+rows.length+' reviewed';
}
for(const box of rows)box.onchange=count;
document.querySelector('#restart').onclick=()=>{for(const box of rows)box.checked=false;count()};
window.addEventListener('pageshow',count);
count();
"""

FIND = """
const query=document.querySelector('#lookup'), matches=document.querySelector('#matches');
const list=[...matches.querySelectorAll('li')];
function find(){
 const words=query.value.trim().toLowerCase().split(/\\s+/);
 let found=0;
 matches.hidden=!query.value.trim();
 for(const item of list){
   const content=(item.textContent+' '+item.dataset.terms).toLowerCase();
   item.hidden=!words.every(word=>content.includes(word));
   if(!item.hidden) found++;
 }
 document.querySelector('#found').textContent=matches.hidden?'':found?found+' results':'No matches. Try one word or browse below.';
}
query.oninput=find;
document.querySelector('#clear').onclick=()=>{query.value='';find();query.focus()};
find();
"""


def generate(data, notes, resources, tools, page, when):
    chapters, refs = data['chapters'], data['references']
    out = {}
    directory, terms = [], []
    total = sum(len(ch['cards']) for ch in chapters.values())
    for i,(key,ch) in enumerate(chapters.items(),1):
        title = esc(ch['title'])
        tool = ch['tool']
        members = [n for n in notes.values() if route(data,n)[0] == key]
        count = len(ch['cards'])
        directory.append(f"""<article class="chapter"><div class="tag">{i:02} &nbsp; / &nbsp; {count} questions · {len(members)} field notes</div>
<h2><a href="{key}.html">{title}</a></h2><p>{esc(ch['intro'])}</p>
<a class="go" href="{key}.html">Open checklist →</a></article>""")
        start = f"""<div class="hint"><a href="{HUB}">All topics</a> &nbsp; / &nbsp;
<a href="calculators.html#{tool}">{tools[tool]} calculator</a> &nbsp; / &nbsp; <a href="#further">More field notes</a>
<p>Mark the questions you’ve discussed. Print this page to keep your checks. Selections stay in this page and may reset on reload.</p>
<div class="row review"><b role="status" id="checked">Review checklist</b><button type="button" id="restart">Clear checks</button></div></div>"""
        items = []
        for j,card in enumerate(ch['cards'],1):
            nid = card['note']
            references = ' · '.join(external(refs[k]) for k in card['refs'])
            related = site_link(resources[card['source']],key+'_'+nid)
            items.append(f"""<article id="{nid}" class="question"><div class="row"><a class="tag" href="#{nid}">Question {j:02}</a>
<label class="mark"><input type="checkbox" autocomplete="off" aria-label="Reviewed question {j}"> Reviewed</label></div>
<h2>{esc(card['question'])}</h2>
<h3>Published guidance</h3><p>{esc(card['guidance'])}</p><p class="credit">{references}</p>
<h3>Mi Tile checklist</h3><p>{esc(card['check'])}</p>
<div class="related">{note_link(notes[nid])}{related}</div></article>""")
        more = ''.join('<li>'+note_link(n)+'</li>' for n in members)
        onward = ' · '.join(f'<a href="{k}.html">{esc(chapters[k]["title"])}</a>' for k in ch['related'])
        tail = f"""<section id="further" class="block"><h2>More field notes on this topic</h2><ul class="columns">{more}</ul></section>
<p class="hint">Next questions &nbsp; {onward}</p>
<p>Use the current instructions for the exact product and the requirements of your local authority. The questions above are Mi Tile’s reading of the linked material. A project example illustrates one installation.</p>"""
        name = key+'.html'
        out[name] = page(name,ch['title'],ch['intro'],start+'<div class="library">'+''.join(items)+'</div>'+tail,PROGRESS,when)
    for n in notes.values():
        key,_ = route(data,n)
        matched = [c for c in chapters[key]['cards'] if c['note']==n['id']]
        labels = ' '.join(s['label'] for s in resources.values() if s['topic']==n['id'])
        text = ' '.join(c['question']+' '+c['guidance']+' '+' '.join(refs[r][0] for r in c['refs']) for c in matched)
        words = esc(' '.join([n['group'],n['context'],n['check'],labels,text]))
        path = f'{key}.html' + ('#'+n['id'] if matched else '')
        terms.append(f'<li data-terms="{words}">{note_link(n)} <a class="jump" href="{path}">Checklist →</a></li>')
    articles = ''.join('<li>'+site_link(s,'read_'+s['id'].lower())+'</li>' for s in
                       sorted((x for x in resources.values() if x['id'].startswith('A')), key=lambda x:x['url'],reverse=True))
    directory.append(f"""<article class="chapter end"><div class="tag">Mi Tile &nbsp; / &nbsp; On location</div>
<h2><a href="{MEDIA}">Find the original post</a></h2><p>Compare layouts in motion, see a project on site or browse the same story on your preferred channel.</p><a class="go" href="{MEDIA}">Profiles &amp; video series →</a></article>""")
    content = f"""<div class="filter"><label>Find a field note<input type="search" id="lookup" placeholder="Try valve depth or glass"></label><button id="clear" type="button">Clear</button><span id="found" role="status"></span></div>
<ul id="matches" hidden>{''.join(terms)}</ul>
<div class="library">{''.join(directory)}</div>
<section class="block" id="articles"><h2>Articles from Mi Tile</h2><ul class="columns">{articles}</ul></section>
<section class="block" id="method"><h2>How to read this library</h2>
<p>Mi Tile field notes draw on projects, design studies, estimate reviews and common homeowner questions. Only a labeled project describes work at a specific site. Client discussions are summarized without personal details.</p>
<p>Each checklist pairs a summary of published guidance with our own questions for a walk-through. Government resources, industry explanations and product manuals serve different purposes. A manufacturer’s example applies to the named system. Verify current instructions and local rules before work starts.</p>
<p><a href="sources.html">Explore projects and media</a> · <a href="{link_to('https://micatile.info/faq/', 'library_faq')}">More homeowner questions at Mi Tile ↗</a></p></section>"""
    out[HUB]=page(HUB,'Remodeling knowledge library',
        f'Start with a question for your contractor. Explore {total} guided checks, {len(notes)} field notes and {len(refs)} US references, with examples from Greater Sacramento and beyond.',
        content,FIND,when)
    channels=''.join('<li>'+external(entry)+'</li>' for entry in data['profiles'].items())
    series=[]
    for row in data['series']:
        links=''.join(external(pair) for pair in row['links'].items())
        project = site_link(resources[row['resource']],'series_'+row['note'])
        series.append(f"""<article id="{row['note']}"><h2>{esc(row['title'])}</h2>
<div class="related">{note_link(notes[row['note']])}{project}</div><div class="social">{links}</div></article>""")
    out[MEDIA] = page(MEDIA,'Mi Tile profiles and video series',
        'Find the original post behind a remodeling tip. Some platforms require sign-in. Posts may move or expire. Use the field note or website link if a channel is unavailable.',
        '<h2>Company and professional profiles</h2><ul class="channels">'+channels+'</ul>'
        '<div class="block"><h2>One subject, several channels</h2><p>Each group covers one idea. Several posts may use the same footage. Design studies illustrate choices and may include renderings.</p></div>'
        '<div class="library">'+''.join(series)+'</div>', '', when)
    return out
