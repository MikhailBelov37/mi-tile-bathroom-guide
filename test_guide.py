"""Run locally with python3 -m unittest -v. No third-party libraries."""
import csv
import io
import json
import re
import unittest
from decimal import Decimal as D
from urllib.parse import urlsplit

import build
from compare import compare, money
from planner import WORK, ROOT, DATA, parts, totals, price, purchase, details


class CalculatorTests(unittest.TestCase):
    def test_two_bids(self):
        self.assertEqual(compare(18000,1500,19000,0),(19500,19000))
        self.assertEqual(compare('0.10','0.20','0.30',0),(D('.30'),D('.30')))

    def test_unknown_or_malformed(self):
        for x in (None,'','?','1,20','NaN','inf','-1','0.001','1.35e3','1e100','1000000000000'):
            with self.subTest(value=x), self.assertRaises(ValueError):
                money(x)

    def test_examples(self):
        for s,labor,glass,products,total in zip(DATA['scenarios'],[(18285,28050),(38515,57510)],
                                              [(0,0),(6000,8000)],[6116,16544],
                                              [(24401,34166),(61059,82054)]):
            self.assertEqual(parts(s['labor']),labor)
            self.assertEqual(parts(s['package']),glass)
            self.assertEqual(sum(s['products'].values()),products)
            self.assertEqual(totals(s),total)
            self.assertEqual(tuple(s['total_usd']),total)
            self.assertNotIn('W007',s['labor'])
            self.assertFalse('W084' in s['package'] and 'Stock glass' in s['products'])
            for t in s['tiles']:
                self.assertEqual(t['installed_sqft']*(100+t['spare_percent'])*t['example_unit_usd']/100,
                                 s['products'][t['surface']+' tile'])
            factor=max(D(1),D(sum(t['installed_sqft'] for t in s['tiles']))/200)
            for key in ('W078','W080'):
                self.assertEqual(D(str(s['labor'][key])),factor)

    def test_unpriced_or_starting(self):
        for key in ('W021','W094'):
            with self.assertRaises(ValueError):
                price(key,1)

    def test_tiles(self):
        self.assertEqual(purchase(100,12),(120,10,120))
        self.assertEqual(purchase(100,12,True),(125,11,132))
        self.assertEqual(purchase('0.30','0.12'),(D('.36'),3,D('.36')))
        for a,b in [(0,1),(1,0),(-1,0)]:
            with self.assertRaises(ValueError):
                purchase(a,b)

    def test_heating(self):
        self.assertEqual(details(heated=50),(2100,2500))
        self.assertEqual(details(niches=1,edges=10,heated=50),(3250,4500))
        self.assertEqual(details(niches=1),(550,1200))
        self.assertEqual(details(edges=10),(600,800))
        with self.assertRaises(ValueError):
            details(niches=1.5)
        with self.assertRaises(ValueError):
            details()

    def test_pan(self):
        for size,dollars in [(1,600),(15,600),(16,640),(40,1600)]:
            self.assertEqual(details(pan=size),(dollars,dollars))

    def test_legacy_examples(self):
        for w,item in zip(['W071','W074','W047'],DATA['planning_items_usd']):
            self.assertEqual(price(w,1),(item['low'],item['high']))
        self.assertEqual(price('W048',1)[0],DATA['planning_items_usd'][2]['fixed_addition'])


class ContentTests(unittest.TestCase):
    def test_inventory(self):
        for key,n in [('work_items',100),('projects',21),('faq',50)]:
            rows=DATA[key]
            self.assertEqual(len(rows),n)
            self.assertEqual(len({x['id'] for x in rows}),n)
            for obj in rows: self.check_url(obj['source'])
        self.assertEqual(len({w['work'] for w in WORK.values()}),100)
        self.assertEqual(len({q['question'] for q in DATA['faq']}),50)
        self.assertEqual(len({p['source'] for p in DATA['projects']}),21)
        self.assertEqual(len(DATA['areas']),7)
        self.assertEqual(len(DATA['scenarios']),2)
        self.assertEqual(len({x['category'] for x in WORK.values()}),10)
        self.assertEqual(sum(w['usd'] is not None for w in WORK.values()),69)
        self.assertEqual(len({p['city'] for p in DATA['projects']}),6)
        for w in WORK.values():
            r=w['usd']
            if r is not None:
                self.assertGreater(r['low'],0)
                if r['high'] is not None: self.assertGreaterEqual(r['high'],r['low'])

    def check_url(self,url):
        u=urlsplit(url)
        self.assertEqual(u.scheme,'https')
        self.assertIn(u.netloc,{'micatile.info','www.houzz.com'})
        self.assertNotIn('wp-admin',u.path)

    def test_cross_references(self):
        covered=set()
        self.assertEqual({a['city'] for a in DATA['areas']},
                         {'Folsom','Granite Bay','Roseville','Penryn','Rocklin','Loomis','El Dorado Hills'})
        for a in DATA['areas']:
            self.check_url(a['source'])
            self.assertTrue(set(a['faq_ids'])<=build.answers.keys())
            self.assertTrue(set(a['work_ids'])<=WORK.keys())
            nearby=a['city']=='Penryn'
            self.assertEqual(a['examples'],'nearby' if nearby else 'local')
            for k in a['project_ids']:
                p=build.projects[k]
                self.assertEqual(a['city']!=p['city'],nearby)
                self.assertTrue(set(p['related_checks'])<=WORK.keys())
                if not nearby: covered.add(k)
        self.assertEqual(covered,build.projects.keys())

    def test_generated(self):
        build.generate()
        for name,contents in build.files.items():
            self.assertEqual((ROOT/name).read_text(encoding='utf-8'),contents,name)
        page=build.files['index.html']
        data=re.search(r'<script type="application/json" id="data">(.*?)</script>',page,re.S)
        self.assertEqual(json.loads(data.group(1)),DATA)
        self.assertNotRegex(page,r'<(?:script|img|iframe)\s+src=|fetch\(|XMLHttpRequest|localStorage|sendBeacon')
        rows=list(csv.DictReader(io.StringIO(build.files['work.csv'])))
        self.assertEqual(len(rows),100)
        self.assertEqual(sum(r['low_usd']=='' for r in rows),31)
        for r in rows:
            self.assertFalse(any(v.startswith(('=','+','-','@')) for v in r.values()))

    def test_links_and_privacy(self):
        for path in ROOT.glob('*.md'):
            content=path.read_text(encoding='utf-8')
            for url in re.findall(r'\]\(([^)]+)\)',content):
                if '://' in url:
                    if url in {'https://mikhailbelov37.github.io/mi-tile-bathroom-guide/' + page for page in build.experience.PAGES}:
                        self.assertEqual(path.name, 'README.md')
                    else:
                        self.check_url(url)
                else:
                    self.assertTrue((ROOT/url.split('#')[0]).is_file(),(path,url))
        for path in ROOT.glob('*'):
            if path.suffix in ('.json','.md','.csv','.html'):
                self.assertNotRegex(path.read_text(encoding='utf-8'),
                    r'[\w.\-]+@[\w.\-]+\.[a-z]{2,}|docs\.google\.com|drive\.google\.com|/workspace/|libfile_|/wp-admin/|(?:\+1 ?)?\(\d{3}\) ?\d{3}-\d{4}')


if __name__=='__main__':
    unittest.main()
