"""Check the publication boundary, content lineage and regenerated views."""
from copy import deepcopy
import unittest
from urllib.parse import parse_qs, urlsplit

import handbook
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
                    self.assertIn(u.hostname, {'micatile.info'} | handbook.GUIDANCE | handbook.SOCIAL)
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


class HandbookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = catalog()
        cls.notes = {x['id']: x for x in records['notes']}
        cls.resources = {x['id']: x for x in records['sources']}
        cls.guide = handbook.load()
        cls.pages = generate()

    def test_all_notes_have_two_way_topic_links(self):
        for key, note in self.notes.items():
            slug, source = handbook.route(self.guide, note)
            field = self.pages['field-notes.html'].split('id="'+key+'"', 1)[1].split('</article>', 1)[0]
            self.assertIn('href="'+slug+'.html', field)
            self.assertIn('href="https://micatile.info/', field)
            self.assertIn('field-notes.html#'+key+'"', self.pages[slug+'.html'])
            self.assertIn(source, self.resources)

    def test_every_guided_question_is_sourced(self):
        self.assertEqual(set(self.pages), set(PAGES) | set(handbook.TOPIC_PAGES))
        for topic, chapter in self.guide['chapters'].items():
            page = self.pages[topic+'.html']
            self.assertIn(topic+'.html',self.pages['library.html'])
            self.assertEqual(len(chapter['cards']), page.count('type="checkbox"'))
            for card in chapter['cards']:
                part = page.split('<article id="'+card['note']+'"', 1)[1].split('</article>', 1)[0]
                for ref in card['refs']:
                    self.assertIn(self.guide['references'][ref][1], part)
                self.assertIn(self.resources[card['source']]['url'], part)
                self.assertIn('Published guidance',part)
                self.assertIn('Mi Tile checklist',part)

    def test_public_website_index(self):
        for key,source in self.resources.items():
            if key.startswith('A'):
                self.assertIn(source['url'],self.pages['library.html'])
        for url in self.guide['profiles'].values():
            self.assertIn(url,self.pages['profiles.html'])

    def test_reject_unknown_and_private_links(self):
        from experience import CLEAN
        for url in ['http://www.epa.gov/mold', 'https://www.epa.gov.invalid/',
                    'https://www.epa.gov/mold?token=secret', 'https://www.epa.gov@localhost/',
                    'https://www.epa.gov/admin/', 'https://www.instagram.com/']:
            with self.assertRaises(ValueError):
                handbook.valid_link(url,handbook.GUIDANCE)
        for bad in ['https://nextdoor.com/messages/', 'https://nextdoor.com/news_feed/']:
            guide = deepcopy(self.guide)
            guide['series'][0]['links']['Nextdoor'] = bad
            with self.assertRaises(ValueError):
                handbook.verify(guide,self.notes,self.resources,TOOLS,CLEAN)
