"""Regenerate the public reading copies from guide.json without contacting the web."""
import csv
import io
import json
import sys
import locality
import experience
from itertools import groupby

from planner import DATA as d, WORK, ROOT, amount, price, totals, parts

files = {}
projects = {p['id']: p for p in d['projects']}
answers = {q['id']: q for q in d['faq']}


def cost(pair):
    lo, hi = pair
    fmt = lambda n: amount(n).removesuffix('.00')
    if hi is None:
        return 'From ' + fmt(lo)
    return fmt(lo) if lo == hi else fmt(lo) + '–' + fmt(hi)


def label(w):
    r = w['usd']
    return 'Confirm scope' if not r else cost((r['low'], r['high']))


def link(url, origin):
    body, _, anchor = url.partition('#')
    return body + '?utm_source=github&utm_medium=referral&utm_campaign=mi_bathroom_guide&utm_content=' + origin + ('#' + anchor if anchor else '')


def city_file(city):
    return city.lower().replace(' ', '-') + '.md'


def doc(name, title, lines):
    footer = '[Guide](README.md) · [Budget examples](COSTS.md) · [Work catalog](CATALOG.md) · [Questions](FAQ.md)'
    intro = f"Mi Tile Installation Experts · Greater Sacramento · {d['reviewed']}"
    files[name] = '\n'.join([f'# {title}', '', intro, '', *lines, '', footer]).strip() + '\n'


def table(rows):
    return ['| Work | Planning amount | Check before comparing |', '| --- | --- | --- |'] + [
        f"| [{w['id']}]({w['source']}) {w['work']} | {label(w)} · {w['unit']} | {w['scope']} |" for w in rows]


def generate():
    catalog = ['Use the item code to open its public reference. A row can be a separate charge, a package component or a question to ask. Adding the entire list would double-count work and conflicting alternatives.',
               '', 'Dollar amounts are preliminary Mi Tile figures in USD. “Confirm scope” leaves the price open. A starting price has no stated ceiling. See [the calculation notes](METHOD.md) for assumptions and limits.']
    for title, work in groupby(WORK.values(), lambda r: r['category']):
        catalog.extend(['', '## ' + title, '', *table(work)])
    doc('CATALOG.md', 'Bathroom work and tile installation costs', catalog)
    csvfile = io.StringIO(newline='')
    writer = csv.writer(csvfile, lineterminator='\n')
    writer.writerow(['id','category','work','unit','low_usd','high_usd','basis','scope','source','reviewed'])
    for w in WORK.values():
        r = w['usd'] or {'basis': 'scope_review'}
        writer.writerow([w[k] for k in ('id','category','work','unit')] +
                        [r.get('low'),r.get('high'),r['basis'],w['scope'],w['source'],d['reviewed']])
    files['work.csv'] = csvfile.getvalue()

    faq = ['These are questions to take to a walkthrough. Each answer links to the relevant Mi Tile calculator, project or planning guide.']
    for topic, questions in groupby(answers.values(), lambda r: r['topic']):
        faq.extend(['','## ' + topic])
        for f in questions:
            faq.extend(['', '### ' + f['id'] + ' · ' + f['question'], '', f["answer"] + ' [Reference](' + f['source'] + ')'])
    doc('FAQ.md','Bathroom remodeling questions for homeowners',faq)
    listings = ['A project here means a published portfolio entry. Several bathrooms can belong to one home. A portfolio entry can cover just one surface. All prices in the guide are independent of the homes pictured.']
    for city, group in groupby(sorted(projects.values(),key=lambda p:p['city']),lambda p:p['city']):
        listings.extend(['', '## [' + city + '](' + city_file(city) + ')'])
        for p in group:
            listings.extend(['',f"### [{p['title']}]({p['source']})", '', p['scope'], '', '**Ask the bidder**', '', p['question'], '', 'Related checks in the [catalog](CATALOG.md) · '+', '.join(p['related_checks'])])
    doc('PROJECTS.md','Bathrooms in the Greater Sacramento portfolio',listings)
    for c in d['areas']:
        city = c['city']
        nearby = c['examples']=='nearby'
        lines = ['## ' + c['lead_question'],'',c['planning_note'],'',c['action'],'']
        if nearby:
            lines.extend(['[Check the listed service area on Houzz](' + c['source'] + ')',''])
        lines.append('## Nearby work in other cities' if nearby else f'## Portfolio examples in {city}')
        for code in c['project_ids']:
            p = projects[code]
            lines.extend(['',f"### [{p['city']} · {p['title']}]({p['source']})", '', p['scope'], '', '**At the walkthrough**', '', p['question']])
        lines.extend(['','## Items to discuss', '', 'These are separate planning references. No project price is inferred. Confirm overlapping work, materials, access and product selections before combining any lines.', '', *table(WORK[w] for w in c['work_ids']), '', '## Common questions'])
        for key in c['faq_ids']:
            f = answers[key]
            lines.extend(['', '### ' + f['question'],'', f['answer'] + ' [Source](' + f['source'] + ')'])
        origin = city_file(city)[:-3]
        lines.extend(['',f"[Plan a bathroom]({link(d['calculator'],origin)}) · [Compare estimates with Mi Tile]({link(d['comparison'],origin)})"])
        doc(city_file(city), 'Bathroom remodeling in ' + city + ', CA', lines)

    costs = ['## What might a bathroom remodel cost in Greater Sacramento?', '',
             'These two scenarios come from the [Mi Tile calculator](' + d['calculator'] + '). They show what is possible with the listed inputs. Neither is a city average, a quote or the cost of a pictured home. Both exclude the optional permit budget. Confirm product prices, tax, delivery, access and concealed conditions.', '',
             '| Scope | Small bathroom | Primary bathroom |', '| --- | ---: | ---: |']
    for key, title in [('labor','Work and design'),('package','Custom glass package'),('products','Products and supplies'),('total','**Planning total**')]:
        row = [title]
        for s in d['scenarios']:
            if key=='products':
                n = sum(s[key].values())
                value = cost((n,n))
            elif key=='total':
                value = '**'+cost(totals(s))+'**'
            else:
                value = cost(parts(s[key])) if s[key] else 'Stock glass below'
            row.append(value)
        costs.append('| ' + ' | '.join(row) + ' |')
    costs.extend(['', 'The small scenario separates a stock glass purchase from installation. The primary scenario includes glass and labor once in a custom package. The two scenarios also differ in design, fixtures, floor construction and tile format. Floor area alone cannot explain the price gap.'])
    for s in d['scenarios']:
        costs.extend(['','## '+s['name'],'',s['summary'],'','| Work and packages | Quantity | Unit price | Extended |','| --- | ---: | ---: | ---: |'])
        for code,qty in {**s['labor'],**s['package']}.items():
            w=WORK[code]
            costs.append(f"| {code} {w['work']} | {qty} | {label(w)} | {cost(price(code,qty))} |")
        costs.extend(['','| Product allowances | USD |','| --- | ---: |'])
        for name,v in s['products'].items():
            costs.append(f'| {name} | {cost((v,v))} |')
        costs.extend(['','**Planning total · '+cost(totals(s))+'**', '', 'Tile purchases use these sample inputs before carton rounding.'])
        for t in s['tiles']:
            costs.append(f"\n- {t['surface']} · {t['installed_sqft']} sq ft plus {t['spare_percent']}% at {cost((t['example_unit_usd'],)*2)} per sq ft")
    costs.extend(['','See [the catalog](CATALOG.md) for units. Grout and silicone use one 200 sq ft planning unit minimum, then scale in proportion to area. For 310 sq ft the factor is 1.55. Pan setting has a separate 15 sq ft minimum.','', '[Try the full Mi Tile calculator](' + link(d['calculator'],'costs') + ')'])
    doc('COSTS.md','Bathroom remodeling costs in Greater Sacramento', costs)
    app=(ROOT/'workbook.template.txt').read_text(encoding='utf-8')
    data=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    files.update(experience.generate())
    files.update(locality.pages(projects, answers, label, experience.ALL_PAGES))
    files['index.html']=(app.replace('@@GUIDE@@',data)
                         .replace('@@CITY_LINKS@@',locality.directory())
                         .replace('@@BASE@@',locality.BASE)
                         .replace('@@REPO@@',locality.REPO))


if __name__=='__main__':
    generate()
    check = '--check' in sys.argv
    for name, contents in files.items():
        path = ROOT / name
        if check:
            if not path.exists() or path.read_text(encoding='utf-8') != contents:
                sys.exit(f'Out of date: {name}')
        else:
            path.write_text(contents,encoding='utf-8')
    print(len(files), 'generated files checked' if check else 'files generated')
