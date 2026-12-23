#!/usr/bin/env python3
"""Build both static languages from shared components and reviewed content."""
import argparse, hashlib, html, json, re, shutil
from pathlib import Path
from urllib.parse import quote, urlsplit, parse_qs
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
ORIGIN='https://enjazati.sa'
PAGES=json.loads((ROOT/'content/pages.json').read_text())
SOCIALS=[('instagram','Instagram','https://www.instagram.com/enjazati.est/'),('x','X','https://x.com/enjazati_est'),('tiktok','TikTok','https://www.tiktok.com/@enjazti'),('whatsapp','WhatsApp','https://wa.me/966560262818')]
NAME=['مجموعة إنجازاتي','Enjazati Group']
def esc(x):return html.escape(str(x),quote=True)
def icon(name):
 s=(ROOT/'assets/icons'/f'{name}.svg').read_text();s=re.sub(r'<title>.*?</title>','',s);s=re.sub(r' class="[^"]*"','',s)
 return s.replace('<svg ', '<svg class="icon" aria-hidden="true" focusable="false" ',1).replace('stroke-width="2"','stroke-width="1.75"')
def tr(i,ar,en):return en if i else ar
def href(route,i):return ('/en' if i else '')+route
def link(route,label,i,cls=''):return f'<a class="{cls}" href="{href(route,i)}">{label}</a>'
def wa(ar,en,i,number='966560262818',cls='btn'):
 return f'<a class="{cls}" href="https://wa.me/{number}?text={quote(en if i else ar)}">{icon("whatsapp")}{tr(i,"تحدث معنا","Talk to us")}</a>'
def brand(i,estate=False):
 return f'<a class="brand" href="{href("/real-estate/" if estate else "/",i)}"><img src="/assets/brand/{"estate-original.svg" if estate else "enjazati-original.png"}" width="64" height="64" alt=""><span>{tr(i,"إنجازاتي العقارية","Enjazati Real Estate") if estate else NAME[i]}<small>{tr(i,"ضمن مجموعة إنجازاتي","Part of Enjazati Group") if estate else tr(i,"للأفراد والأعمال والعقار","Individuals · Business · Real estate")}</small></span></a>'
def header(route,i):
 items=[('/individuals/',['للأفراد','Individuals']),('/business/',['للأعمال','Business']),('/real-estate/',['للعقار','Real estate']),('/services/',['ابحث عن خدمة','Find a service']),('/branches/',['فروعنا','Our branches'])]
 nav=''.join(f'<a href="{href(r,i)}"'+(' aria-current="page"' if route==r else ' aria-current="location"' if route.startswith(r) else '')+f'>{labels[i]}</a>' for r,labels in items)
 alt=route if i else '/en'+route
 return f'''<a class="skip" href="#main">{tr(i,'انتقل إلى المحتوى','Skip to content')}</a><header><div class="wrap navrow">{brand(i)}<nav id="nav" aria-label="{tr(i,'القائمة الرئيسية','Main navigation')}">{nav}{link('/contact/',tr(i,'تواصل معنا','Contact'),i,'nav-contact')}</nav><div class="nav-actions"><a id="lang" class="language" href="{alt}" lang="{'ar' if i else 'en'}" hreflang="{'ar-SA' if i else 'en-SA'}">{tr(i,'English','العربية')}</a><button id="menu" type="button" aria-label="{tr(i,'القائمة','Menu')}" aria-controls="nav" aria-expanded="false">{icon('menu')}</button></div></div></header>'''
def footer(i):
 links=''.join(link(r,tr(i,a,e),i) for r,a,e in [('/about/','عن إنجازاتي','About'),('/contact/','تواصل معنا','Contact'),('/branches/','الفروع','Branches'),('/tools/','الأدوات والحاسبات','Calculators'),('/blog/','أدلة تهمك','Guides'),('/privacy/','الخصوصية','Privacy')])
 social=''.join(f'<a href="{url}" aria-label="{name}" target="_blank" rel="noopener noreferrer">{icon(key)}</a>' for key,name,url in SOCIALS)
 return f'''<footer><div class="wrap footer-top"><div>{brand(i)}<p>{tr(i,'خطوتك أوضح. وإنجازك أقرب.','A clearer next step. A little less to do.')}</p><a class="footer-phone" dir="ltr" href="tel:+966135711444">013 571 1444</a></div><div class="footlinks">{links}</div><div class="footer-estate">{brand(i,True)}<div class="socialgrid">{social}</div></div></div><div class="wrap footer-bottom"><span>© 2026 {NAME[i]}</span><span>{tr(i,'منشأة خدمات خاصة ومستقلة، لا تمثل أي جهة حكومية.','An independent private service business, not a government agency.')}</span></div></footer>'''
def localize(source,i,context='Enjazati services'):
 s=BeautifulSoup(source,'html.parser');lang='en' if i else 'ar'
 for el in list(s.select('[lang]')):
  if el.parent is None:continue
  if el.get('lang')!=lang:el.decompose()
  else:
   el.attrs.pop('lang',None)
   classes=[x for x in el.get('class',[]) if x not in ['ar','en']]
   if classes:el['class']=classes
   elif el.has_attr('class'):del el['class']
   if el.name=='span' and not el.attrs:el.unwrap()
 for svg in s.select('svg'):
  classes=svg.get('class',[])
  if 'icon' not in classes:classes.append('icon')
  if 'lucide-arrow-up-right' in classes:classes.append('arrow')
  svg['class']=classes;svg['aria-hidden']='true';svg['focusable']='false'
 for opt in s.select('option[data-ar]'):opt.string=opt.get('data-en' if i else 'data-ar',opt.text)
 for a in s.select('a[href]'):
  url=a['href']
  if i and url.startswith('/'):
   route=re.split('[?#]',url)[0]
   if route in PAGES:a['href']='/en'+url
  if 'wa.me/' in url and 'text=' in url:
   if i:
    msg=a.get('data-wa-en')
    if not msg:
     article=a.find_parent('article')
     specific=article.h3.get_text(' ',strip=True) if article and article.h3 else context
     msg='Hello, I would like help with '+specific+'.'
    a['href']=url.split('?')[0]+'?text='+quote(msg)
  a.attrs.pop('data-wa-en',None)
 for el in s.select('[aria-label]'):
  label=el['aria-label']
  if ' / ' in label:el['aria-label']=label.split(' / ')[i]
  elif label=='اقتراحات البحث':el['aria-label']='Search suggestions' if i else label
 for img in s.select('img'):
  if ' / ' in img.get('alt',''):img['alt']=img['alt'].split(' / ')[i]
  img['decoding']='async'
 for form in s.select('form[action="/services/"]'):form['action']=href('/services/',i)
 for el in s.select('[data-en-placeholder]'):el['placeholder']=el['data-en-placeholder'] if i else el['placeholder'];del el['data-en-placeholder']
 for ns in s.select('noscript'):
  if ' / ' in ns.text and len(ns.contents)==1:ns.string=ns.text.split(' / ')[i]
 return str(s).replace('viewbox=','viewBox=')
def schemas(route,i,page):
 local=href(route,i);out=[]
 if route=='/':
  out=[{'@context':'https://schema.org','@graph':[{'@type':'Organization','@id':ORIGIN+'/#organization','name':'مجموعة إنجازاتي','alternateName':['Enjazati Group','Enjazati','إنجازاتي','إنجازاتي للخدمات الإلكترونية'],'url':ORIGIN+'/','logo':ORIGIN+'/assets/brand/enjazati-original.png','telephone':'+966135711444','sameAs':[u for _,_,u in SOCIALS[:3]],'contactPoint':{'@type':'ContactPoint','telephone':'+966560262818','contactType':'customer service','availableLanguage':['Arabic','English']}},{'@type':'WebSite','@id':ORIGIN+'/#website','name':'مجموعة إنجازاتي | Enjazati Group','url':ORIGIN+'/','inLanguage':['ar-SA','en-SA'],'publisher':{'@id':ORIGIN+'/#organization'}}]}]
 else:
  crumbs=[{'@type':'ListItem','position':1,'name':NAME[i],'item':ORIGIN+href('/',i)}]
  parent='/'+route.strip('/').split('/')[0]+'/'
  if parent!=route and parent in PAGES:crumbs.append({'@type':'ListItem','position':2,'name':PAGES[parent]['title'][i],'item':ORIGIN+href(parent,i)})
  crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':page['title'][i],'item':ORIGIN+local})
  out.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':crumbs})
 for schema in page.get('schemas',[]):
  d=json.loads(json.dumps(schema))
  if d.get('@type')=='LocalBusiness':
   d['parentOrganization']={'@id':ORIGIN+'/#organization'};d['url']=ORIGIN+local;d['name']=page['title'][i]
   d['logo']=ORIGIN+'/assets/brand/'+('estate-original.svg' if 'real-estate' in route else 'enjazati-original.png')
  out.append(d)
 return ''.join('<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False).replace('<','\\u003c')+'</script>' for d in out)
def build(dest):
 for route,page in PAGES.items():
  source=(ROOT/'content'/f'{page["key"]}.html').read_text()
  for i in [0,1]:
   lang='en' if i else 'ar';local=href(route,i);title=page['title'][i]+(' | '+NAME[i] if route!='/' else '')
   description=page['description'][i];index=page.get('index',True)
   alternates=''.join(f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{path}">' for code,path in [('ar-SA',route),('en-SA','/en'+route),('x-default',route)])
   styles='/assets/portal/site.css';version=hashlib.sha256((ROOT/styles[1:]).read_bytes()).hexdigest()[:10]
   page_styles=''
   if route in ['/', '/individuals/']:
    home_css='assets/portal/home.css' if route=='/' else 'assets/portal/individuals.css'
    home_version=hashlib.sha256((ROOT/home_css).read_bytes()).hexdigest()[:10]
    page_styles=f'<link rel="stylesheet" href="/{home_css}?v={home_version}">'
   js=''.join(f'<script src="/assets/portal/{n}?v={hashlib.sha256((ROOT/"assets/portal"/n).read_bytes()).hexdigest()[:10]}" defer></script>' for n in ['site.js']+page.get('scripts',[]))
   body=localize(source,i,page['title'][i])
   template=(ROOT/'templates/base.html').read_text()
   values={'lang':lang,'dir':'ltr' if i else 'rtl','title':esc(title),'description':esc(description),'canonical':ORIGIN+local,'robots':'index,follow' if index else 'noindex,follow','locale':'en_SA' if i else 'ar_SA','alternate_locale':'ar_SA' if i else 'en_SA','alternates':alternates,'font':'inter-latin' if i else 'enj-arabic-v2','version':version,'page_styles':page_styles,'schemas':schemas(route,i,page),'header':header(route,i),'main':body,'footer':footer(i),'scripts':js,'page_class':('estate-page' if 'real-estate' in route else '')}
   for key,val in values.items():template=template.replace('{{'+key+'}}',val)
   if route=='/':template=template.replace('<head>','<head>\n<meta name="domain-verification" content="2b02f9e23731a0443098587d357c2336376cb03bfa19fcff8e3007a37a3d1b1a">',1)
   p=dest/local.strip('/')/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text("\n".join(line.rstrip() for line in template.splitlines())+"\n")
 urls=[]
 for route,page in sorted(PAGES.items()):
  if page.get('index',True):
   for i in [0,1]:
    alts=''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{ORIGIN}{r}"/>' for l,r in [('ar-SA',route),('en-SA','/en'+route),('x-default',route)])
    urls.append(f'<url><loc>{ORIGIN}{href(route,i)}</loc>{alts}</url>')
 (dest/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'+'\n'.join(urls)+'\n</urlset>\n')
 shutil.copy(dest/'404/index.html',dest/'404.html')
 if dest!=ROOT:
  for folder in ['assets']:shutil.copytree(ROOT/folder,dest/folder,dirs_exist_ok=True)
  for name in ['CNAME','robots.txt','google8e68141ccb2d62d2.html','2b02f9e23731a0443098587d357c2336376cb03bfa19fcff8e3007a37a3d1b1a.txt','social-preview.jpg','favicon.ico','favicon.svg','apple-touch-icon.png','favicon-48x48.png','favicon-96x96.png','favicon-192x192.png','favicon-512x512.png']:
   shutil.copy(ROOT/name,dest/name)
  (dest/'preview-v2').mkdir(exist_ok=True);shutil.copy(ROOT/'preview-v2/index.html',dest/'preview-v2/index.html')
 print(f'Built {len(PAGES)*2} pages in {dest}')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--output');args=ap.parse_args();build(Path(args.output).resolve() if args.output else ROOT)
