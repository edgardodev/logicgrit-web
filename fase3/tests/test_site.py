import base64
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from pages import PAGES, route
from build_site import LEGAL, ORIGIN

ROOT = HERE.parent
OUT = ROOT/'dist/release'


class Tags(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag,dict(attrs)))

    def attrs(self, tag):
        return [a for item,a in self.tags if item==tag]


class Site(unittest.TestCase):
    def test_links(self):
        pages = {'/'+str(p.parent.relative_to(OUT)).strip('.')+'/': Tags(p) for p in OUT.rglob('index.html')}
        pages['/'] = pages.pop('//')
        for path,tags in pages.items():
            ids = [a['id'] for _,a in tags.tags if 'id' in a]
            self.assertEqual(len(ids),len(set(ids)),path)
            self.assertEqual(len(tags.attrs('h1')),1,path)
            for a in tags.attrs('a'):
                target = urlsplit(urljoin(ORIGIN+path,a['href']))
                if target.hostname == 'logicgrit.com':
                    self.assertIn(target.path,pages)
                    if target.fragment:
                        self.assertIn(target.fragment,[el.get('id') for _,el in pages[target.path].tags],(path,target))
            for _,a in tags.tags:
                if 'src' in a:
                    self.assertTrue((OUT/a['src'].lstrip('/')).is_file(),a)
                self.assertFalse(any(k.startswith('on') for k in a))

    def test_metadata(self):
        sitemap = ET.parse(OUT/'sitemap.xml')
        locs = {el.text for el in sitemap.findall('.//{*}loc')}
        self.assertEqual(len(locs),20)
        titles,descriptions=set(),set()
        for key in (None,*PAGES):
            for lang in ('es','en'):
                path=route(key,lang)
                file=OUT/path.strip('/')/'index.html'
                tags=Tags(file)
                url=ORIGIN+path
                self.assertIn(url,locs)
                canon=[a['href'] for a in tags.attrs('link') if a['rel']=='canonical']
                self.assertEqual(canon,[url])
                alternates={a['hreflang']:a['href'] for a in tags.attrs('link') if 'hreflang' in a}
                self.assertEqual(alternates,{k:ORIGIN+route(key,k if k!='x-default' else 'en')
                                            for k in ('es','en','x-default')})
                meta={a.get('name',a.get('property')):a.get('content') for a in tags.attrs('meta')}
                self.assertEqual(meta['og:url'],url)
                titles.add(meta['og:title'])
                descriptions.add(meta['description'])
                text=file.read_text()
                self.assertNotIn('noindex',text)
                self.assertIn('Edgardo Luis Florez Otero',text)
                self.assertNotIn('eva system',text.lower())
                self.assertNotIn('localStorage',text)
                ld=re.search(r'<script type="application/ld\+json">(.*?)</script>',text).group(1)
                self.assertEqual(json.loads(ld)['@graph'][1]['url'],url)
                token='sha256-'+base64.b64encode(hashlib.sha256(ld.encode()).digest()).decode()
                for content in (text,(OUT/'_headers').read_text(),(OUT/'vercel.json').read_text()):
                    self.assertIn(token,content)
        self.assertEqual(len(titles),18)
        self.assertEqual(len(descriptions),18)

    def test_legal_and_separation(self):
        for folder in ('preview','release'):
            root = OUT.parent/folder
            for name in (*[d+'/index.html' for d in LEGAL],'assets/logicgrit-logo.png','assets/logicgrit-mark.png'):
                self.assertEqual((root/name).read_bytes(),(ROOT/name).read_bytes())
            self.assertFalse(list(root.rglob('*.py')))
            self.assertFalse(list(root.rglob('*.sqlite')))
            for p in root.rglob('index.html'):
                if p.parent.name not in LEGAL:
                    text=p.read_text()
                    self.assertEqual('noindex' in text,folder=='preview')
                    self.assertEqual('data-test="true"' in text,folder=='preview')

    def test_release_allowlist(self):
        allowed = {'index.html', 'robots.txt', 'sitemap.xml', '_headers', 'vercel.json',
                   'styles/legal.css', 'styles/styles.css', 'assets/logicgrit-logo.png',
                   'assets/logicgrit-mark.png', 'assets/logicgrit-symbol.webp',
                   'assets/logicgrit-logo.webp', 'assets/logicgrit-mark.webp'}
        allowed.update(f'{name}/index.html' for name in LEGAL)
        allowed.update(route(key, lang).lstrip('/') + 'index.html'
                       for key in (None, *PAGES) for lang in ('es', 'en'))
        for page in OUT.rglob('index.html'):
            allowed.update(re.findall(r'/((?:assets/site-)[a-f0-9]{12}\.(?:css|js))"', page.read_text()))
        files = set()
        for path in OUT.rglob('*'):
            self.assertFalse(path.is_symlink(), path)
            if path.is_file():
                files.add(path.relative_to(OUT).as_posix())
        self.assertEqual(files, allowed)
