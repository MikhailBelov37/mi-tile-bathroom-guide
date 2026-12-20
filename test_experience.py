"""Check the publication boundary, content lineage and regenerated views."""
from copy import deepcopy
import unittest
from urllib.parse import parse_qs, urlsplit

from experience import BASE, TOOLS, PAGES, catalog, generate, merge, validate
from planner import ROOT
from test_worksheets import Document


class FieldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = catalog()
        cls.pages = generate()

    def test_coverage(self):
        self.assertEqual(set(TOOLS), {x['calc'] for x in self.data['notes']})
        self.assertEqual(set('APHYI'), {x['id'][0] for x in self.data['sources']})
        for key in ('notes','sources'):
            self.assertEqual(len({x["id"] for x in self.data[key]}),len(self.data[key]))
        self.assertGreaterEqual(len(self.data['notes']),100)
        self.assertGreaterEqual(len(self.data['sources']),287)

    def test_references(self):
        docs = {name:Document(content) for name,content in self.pages.items()}
        for name,doc in docs.items():
            self.assertEqual(len(doc.tags['h1']),1)
            self.assertEqual([v['href'] for v in doc.tags['link'] if v['rel']=='canonical'],[BASE+name])
            self.assertTrue(set(PAGES).issubset(doc.values('a','href')))
            anchors = [v['id'] for tags in doc.tags.values() for v in tags if 'id' in v]
            self.assertEqual(len(anchors),len(set(anchors)))
            for link in doc.values('a','href'):
                u=urlsplit(link)
                if u.netloc:
                    self.assertEqual(u.scheme,'https')
                    self.assertIn(u.hostname, {'micatile.info','www.youtube.com','www.instagram.com','www.houzz.com'})
                    continue
                target=u.path or name
                self.assertTrue((ROOT / target).is_file())
                if u.fragment:
                    if target==PAGES[1]:
                        self.assertIn(u.fragment,TOOLS)
                    else:
                        self.assertIn('id="'+u.fragment+'"', (ROOT/target).read_text(encoding='utf-8'))
        self.assertCountEqual(docs[PAGES[0]].values('article','id'),[n['id'] for n in self.data['notes']])
        self.assertCountEqual(docs[PAGES[2]].values('article','id'),[s['id'] for s in self.data['sources']])

    def test_attribution(self):
        for name,page in self.pages.items():
            destinations = [urlsplit(href) for href in Document(page).values('a','href')
                            if urlsplit(href).hostname == 'micatile.info']
            self.assertGreaterEqual(len(destinations),2)
            for dest in destinations:
                params = parse_qs(dest.query)
                self.assertEqual(set(params),{'utm_source','utm_medium','utm_campaign','utm_content'},name)
                self.assertEqual(params['utm_source'],['github'])
                self.assertEqual(params['utm_medium'],['referral'])
                self.assertEqual(params['utm_campaign'],['mi_bathroom_guide'])
                self.assertEqual(len(params['utm_content']),1)
            self.assertTrue(any(parse_qs(d.query)['utm_content'] == [name.removesuffix('.html')+'_intro']
                                for d in destinations))

    def test_boundary(self):
        for k,v in [('url','https://example.com/'),('url',self.data['sources'][0]['url']+'?token=123'),
                    ('label','1'+'23 Main'+' St'),('label','a'+'@'+'example.com'),
                    ('topic','unknown-note'),('label','<script>'),('unexpected','value')]:
            bad=deepcopy(self.data)
            bad['sources'][0][k]=v
            with self.assertRaises(ValueError):
                validate(bad)

    def test_merge(self):
        self.assertEqual(merge(self.data,self.data),self.data)
        new={k:deepcopy(v[:1]) if isinstance(v,list) else v for k,v in self.data.items()}
        new['sources'][0]['id']='A999999'
        with self.assertRaises(ValueError):
            merge(self.data,new)
        new['sources']=[]
        new['notes'][0]['title']='Updated entry'
        with self.assertRaises(ValueError):
            merge(self.data,new)
        new['notes'][0]['id']='test-only'
        self.assertEqual(len(merge(self.data,new)['notes']),len(self.data['notes'])+1)
        validate(self.data)

    def test_offline(self):
        for page in self.pages.values():
            self.assertNotRegex(page, r'<(?:script|img|iframe)\s+src=|fetch\(|XMLHttpRequest|localStorage|sendBeacon|@@[A-Z]+@@')
        self.assertTrue((ROOT/'experience.css').is_file())
