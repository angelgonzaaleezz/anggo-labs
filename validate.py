"""Essential static checks, without installing dependencies."""
import json,re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlparse,unquote
from xml.etree import ElementTree
ROOT=Path(__file__).parent.resolve()
class Parser(HTMLParser):
 def __init__(self): super().__init__();self.tags=[]
 def handle_starttag(self,tag,attrs): self.tags.append((tag,dict(attrs)))
def local(url):
 u=urlparse(url)
 assert u.path.startswith('/test-project/'),url
 p=ROOT/unquote(u.path[len('/test-project/'):])
 if p.is_dir(): p=p/'index.html'
 assert p.is_file(),str(p)
pages=list(ROOT.rglob('index.html'))
assert len(pages)==3*(5+len(json.loads((ROOT/'data/extensions.json').read_text())))
for p in pages:
 parser=Parser();parser.feed(p.read_text()); tags=parser.tags
 assert sum(t=='h1' for t,a in tags)==1,p
 assert len([a for t,a in tags if t=='link' and a.get('hreflang') in ('ca','es','en')])==3,p
 assert any(a.get('name')=='description' and a.get('content') for t,a in tags if t=='meta'),p
 assert any(a.get('rel')=='canonical' for t,a in tags if t=='link'),p
 base='https://example.invalid/test-project/'+str(p.relative_to(ROOT)).removesuffix('index.html')
 for t,a in tags:
  for key in ('href','src'):
   v=a.get(key,'')
   if v and not v.startswith(('#','https:','http:','data:')): local(urljoin(base,v))
  if t=='option' and a.get('data-lang'): local(urljoin(base,a['value']))
  if t=='select': assert a.get('aria-label') or any(x.get('for')==a.get('id') for k,x in tags if k=='label'),p
  if t=='input': assert a.get('aria-label') or a.get('id'),p
  if 'download' in a: local(urljoin(base,a['href']))
loc=[json.loads((ROOT/f'locales/{l}.json').read_text()) for l in ['ca','es','en']]
assert all(set(x)==set(loc[0]) for x in loc)
manifest=json.loads((ROOT/'manifest.webmanifest').read_text())
for icon in manifest['icons']: assert (ROOT/icon['src']).is_file()
files=json.loads(re.search(r'const FILES=(.*);', (ROOT/'sw.js').read_text()).group(1))
for f in files: local(urljoin('https://example.invalid/test-project/',f))
ElementTree.parse(ROOT/'sitemap.xml')
assert (ROOT/'404.html').is_file()
print(f'OK: {len(pages)} pages, relative links under a subdirectory, metadata, translations, manifest, {len(files)} precache URLs, sitemap and 404.')
