"""Check public pages and their discovery paths with the Python standard library."""
import unittest
from html.parser import HTMLParser
from urllib.parse import urlsplit, parse_qs
from xml.etree import ElementTree

import build
import locality
from planner import DATA, ROOT


class Document(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.tags = {}
        self.feed(body)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.setdefault(tag, []).append(dict(attrs))

    def values(self, tag, name):
        return [x[name] for x in self.tags.get(tag, []) if x.get(name)]


class WorksheetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.generate()
        cls.home = Document(build.files['index.html'])
        cls.urls = {locality.filename(a['city']) for a in DATA['areas']}
        cls.sheets = {name: Document(build.files[name]) for name in cls.urls}

    def test_public_paths(self):
        paths = self.urls | set(build.experience.PAGES)
        self.assertEqual(paths, {h for h in self.home.values('a', 'href') if h.endswith('.html')})
        xml = ElementTree.fromstring(build.files['sitemap.xml'])
        links = [el.text for el in xml.findall('{*}url/{*}loc')]
        self.assertCountEqual(links, [locality.BASE] + [locality.BASE + x for x in paths.union(build.experience.handbook.TOPIC_PAGES)])
        for name, page in self.sheets.items():
            self.assertEqual(len(page.tags['h1']), 1)
            self.assertEqual([x['href'] for x in page.tags['link'] if x['rel']=='canonical'],[locality.BASE + name])
            self.assertTrue(self.urls.issubset(set(page.values('a','href'))))

    def test_print_sheets(self):
        titles = set()
        for c in DATA['areas']:
            name = locality.filename(c['city'])
            body, page = build.files[name], self.sheets[name]
            self.assertTrue({'script','form','iframe','object'}.isdisjoint(page.tags))
            self.assertEqual(page.values('input','type'),['checkbox']*5)
            self.assertEqual(len(page.tags['article']),len(c['project_ids']))
            self.assertEqual(len(c['faq_ids']),3)
            self.assertIn(locality.esc(c['lead_question']),body)
            for k in c['work_ids']+c['faq_ids']:
                self.assertIn('Source '+k+'<',body)
            for k in c['project_ids']:
                self.assertIn(build.projects[k]['source'],body)
            titles.add(next(m['content'] for m in page.tags['meta'] if m.get('name')=='description'))
        self.assertEqual(len(titles),len(self.sheets))
        self.assertNotIn('View project photos in Penryn',build.files['guide-penryn.html'])

    def test_navigation(self):
        for p in self.sheets.values():
            for h in p.values('a','href') + ['worksheet.css']:
                u = urlsplit(h)
                if u.netloc:
                    self.assertEqual(u.scheme,'https')
                    self.assertIn(u.hostname, {'micatile.info','www.houzz.com'})
                    if u.hostname=='micatile.info':
                        args = parse_qs(u.query)
                        self.assertEqual(set(args),{'utm_source','utm_medium','utm_campaign','utm_content'})
                        self.assertEqual(args['utm_campaign'],['mi_bathroom_guide'])
                        self.assertTrue(args['utm_content'][0].startswith('worksheet_'))
                else:
                    self.assertIn(u.path.removeprefix('./'),self.urls | {'index.html','worksheet.css'})
                    self.assertTrue((ROOT/u.path).is_file())
                    if u.fragment:
                        self.assertIn(u.fragment,self.home.values('section','id'))

    def test_link_safety(self):
        for value in ['javascript:alert(1)','http://micatile.info/', 'https://unknown.example/']:
            with self.assertRaises(ValueError):
                locality.link_to(value,'test')
        self.assertTrue(locality.link_to(DATA['calculator'],'costs').endswith('#mi-estimate'))


if __name__=='__main__':
    unittest.main()
