from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlsplit, unquote
import json,xml.etree.ElementTree as ET,re
root=Path(__file__).resolve().parents[1];pages=json.loads((root/'content/pages.json').read_text());errors=[];checked=0
for route,data in pages.items():
 for lang in ['ar','en']:
  local=('/en' if lang=='en' else '')+route;p=root/local.strip('/')/'index.html';s=BeautifulSoup(p.read_text(),'html.parser');checked+=1
  def test(ok,msg):
   if not ok:errors.append(f'{local}: {msg}')
  test(s.html.get('lang')==lang,'language');test(s.html.get('dir')==('rtl' if lang=='ar' else 'ltr'),'direction');test(len(s.select('h1'))==1,'one h1');test(len(s.select('meta[name=description]'))==1,'description');test(len(s.select('link[rel=canonical]'))==1,'canonical count');test(s.select_one('link[rel=canonical]')['href']=='https://enjazati.sa'+local,'canonical');test(len(s.select('link[hreflang]'))==3,'alternates');test(not s.select('.ar,.en'),'inactive translated spans');
  ids=[el['id'] for el in s.select('[id]')];test(len(ids)==len(set(ids)),'duplicate IDs')
  for node in s.select('[href],[src]'):
   u=node.get('href',node.get('src',''))
   if u.startswith('/'):
    path=unquote(urlsplit(u).path);target=root/path.lstrip('/');target=target/'index.html' if path.endswith('/') else target
    test(target.exists(),'missing '+path)
  for sc in s.select('script[type="application/ld+json"]'):
   try:json.loads(sc.string)
   except Exception:test(False,'invalid JSON-LD')
  test('0593064414' not in s.text+p.read_text(),'obsolete branch 2 number')
  test(not re.search('[\U0001F300-\U0001FAFF]',s.get_text()),'emoji')
  if lang=='en':
   for node in s.select('main [aria-label]'):test(not re.search('[\u0600-\u06ff]',node['aria-label']),'untranslated aria label')
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'};urls=ET.parse(root/'sitemap.xml').findall('s:url',ns)
expected=2*sum(p.get('index',True) for p in pages.values());assert len(urls)==expected
print(json.dumps({'pages':checked,'sitemap_urls':len(urls),'errors':errors},ensure_ascii=False,indent=2));assert not errors
