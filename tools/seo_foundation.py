import os,re,html,glob,datetime,collections
BASE='https://shakildigitaltech.com'
TODAY=datetime.date.today().isoformat()
GENERIC={'','image','img','photo','picture','logo','icon','banner','screenshot','untitled'}
PRESERVE=['GTM-TBQ8DS8K','google-site-verification','info@shakildigitaltech.com','Free Audit','slideshow']
def clean(p):
 p=p.replace(os.sep,'/')
 if p=='index.html' or p.endswith('/index.html'): return BASE+'/'+p[:-10]
 return BASE+'/'+re.sub(r'\.html$','',p)
def txt(s): return html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s or ''))).strip()
def attr(tag,name):
 m=re.search(r'\b'+name+r'\s*=\s*(["\'])(.*?)\1',tag,re.I|re.S)
 return html.unescape(m.group(2)) if m else ''
def set_attr(tag,name,val):
 v=html.escape(val,quote=True)
 if re.search(r'\b'+name+r'\s*=',tag,re.I): return re.sub(r'(\b'+name+r'\s*=\s*)(["\']).*?\2',r'\g<1>"'+v+'"',tag,count=1,flags=re.I|re.S)
 return re.sub(r'\s*/?>$',' '+name+'="'+v+'">',tag)
def audit(files):
 rows=[]; titles=collections.Counter(); descs=collections.Counter()
 for p in files:
  s=open(p,encoding='utf-8',errors='ignore').read()
  t=txt((re.search(r'<title[^>]*>(.*?)</title>',s,re.I|re.S) or [None,''])[1])
  d=''
  for m in re.finditer(r'<meta[^>]+>',s,re.I):
   if attr(m.group(0),'name').lower()=='description': d=attr(m.group(0),'content')
  titles[t.lower()]+=1; descs[d.lower()]+=1
  hs=[int(x) for x in re.findall(r'<h([1-6])\b',s,re.I)]
  imgs=re.findall(r'<img\b[^>]*>',s,re.I)
  rows.append(dict(p=p,s=s,title=t,desc=d,can=len(re.findall(r'rel=["\']canonical',s,re.I)),h1=hs.count(1),hs=hs,skip=sum(1 for a,b in zip(hs,hs[1:]) if b>a+1),imgs=len(imgs),badalt=sum(1 for i in imgs if attr(i,'alt').strip().lower() in GENERIC),nodim=sum(1 for i in imgs if not attr(i,'width') or not attr(i,'height')),lazy=sum(1 for i in imgs if attr(i,'loading').lower()=='lazy'),htmllinks=len(re.findall(r'href=["\'][^"\']*\.html(?:["\'#?])',s,re.I)),http=len(re.findall(r'(?:href|src)=["\']http://(?:www\.)?shakildigitaltech\.com',s,re.I)),og=len(re.findall(r'property=["\']og:title',s,re.I)),robotsmeta=len(re.findall(r'name=["\']robots',s,re.I)),lang=(re.search(r'<html[^>]*lang=["\']([^"\']+)',s,re.I) or [None,''])[1],viewport=bool(re.search(r'name=["\']viewport',s,re.I)),charset_first=bool(re.search(r'<head[^>]*>\s*<meta[^>]+charset',s,re.I)),internal=len(re.findall(r'href=["\'](?:/|https://shakildigitaltech\.com|[a-z0-9-]+(?:\.html)?(?:["\'#?]))',s,re.I)),foreign=len(re.findall(r'\b(?:SAR|AED|Arabic|Riyal|Dirham)\b',s)),preserve={k:s.count(k) for k in PRESERVE},portfolio=len(re.findall(r'href=["\'][^"\']*portfolio[^"\']*\.(?:pdf|zip)',s,re.I))))
 for r in rows: r['duptitle']=titles[r['title'].lower()]>1 and bool(r['title']); r['dupdesc']=descs[r['desc'].lower()]>1 and bool(r['desc'])
 return rows
def summary(rows):
 k=lambda f:sum(f(r) for r in rows)
 return [('Pages checked',len(rows)),('Pages without exactly one canonical',k(lambda r:r['can']!=1)),('Missing/duplicate titles',k(lambda r:not r['title'] or r['duptitle'])),('Missing/duplicate meta descriptions',k(lambda r:not r['desc'] or r['dupdesc'])),('Pages without exactly one H1',k(lambda r:r['h1']!=1)),('Skipped heading levels',k(lambda r:r['skip'])),('Images',k(lambda r:r['imgs'])),('Images missing/generic alt',k(lambda r:r['badalt'])),('Images missing width/height',k(lambda r:r['nodim'])),('Lazy-loaded images',k(lambda r:r['lazy'])),('Internal .html links',k(lambda r:r['htmllinks'])),('Internal http:// links',k(lambda r:r['http'])),('Pages missing Open Graph title',k(lambda r:r['og']==0)),('Pages missing robots meta',k(lambda r:r['robotsmeta']==0)),('Pages not lang=en',k(lambda r:not r['lang'].lower().startswith('en'))),('Pages missing viewport',k(lambda r:not r['viewport'])),('Pages charset not first in head',k(lambda r:not r['charset_first'])),('SAR/AED/Arabic mentions (review)',k(lambda r:r['foreign'])),('Portfolio download links',k(lambda r:r['portfolio']))]
def human(src):
 n=os.path.splitext(os.path.basename(src.split('?')[0]))[0]
 n=re.sub(r'[-_]+',' ',n); n=re.sub(r'\b\d{3,}\b','',n).strip()
 return (n[:1].upper()+n[1:]+' - Shakil Digital') if n else 'Shakil Digital project image'
def dims(src):
 try:
  from PIL import Image
  p=src.split('?')[0].lstrip('/')
  p=re.sub(r'^https?://[^/]+/','',p)
  if os.path.exists(p):
   with Image.open(p) as im: return im.size
 except Exception: pass
 return None
def fix(r,seen_t,seen_d):
 p,s=r['p'],r['s']; url=clean(p); is404=os.path.basename(p)=='404.html' or bool(re.match(r'(demo-|.*-demo\.html$)',os.path.basename(p)))
 s=re.sub(r'English(\s+and\s+|\s*/\s*|\s+or\s+|\s*&\s*|\s*\+\s*)English',r'English\1Arabic',s); s=re.sub(r'bilingual English(?![\w ]*Arabic)','bilingual English and Arabic',s); s=re.sub(r'USD\s*[/•|]\s*(?:AED|SAR)\s*[/•|]\s*USD','USD',s); s=re.sub(r'(?:USD\s*[/•|]\s*(?:AED|SAR)|(?:AED|SAR)\s*[/•|]\s*USD)','USD',s); s=s.replace('Multi-currency toggle (USD)','USD pricing display').replace('Multi-currency (USD)','USD pricing').replace('Multi-currency USD auto-switcher','USD pricing display').replace('multi-currency (USD)','USD pricing'); s=s.replace('Multi-Currency Mode','USD Pricing Mode').replace('Multi-currency mode','USD pricing mode'); s=re.sub(r'EN \+(?=\s*<)','EN + Arabic',s); s=re.sub(r'USD/USD','USD',s)
 if not re.match(r'\s*<!DOCTYPE html>',s,re.I): s='<!DOCTYPE html>\n'+s.lstrip()
 s=re.sub(r'<html([^>]*)>',lambda m:'<html'+(re.sub(r'\blang=["\'][^"\']*["\']','lang="en"',m.group(1),flags=re.I) if 'lang=' in m.group(1).lower() else m.group(1)+' lang="en"')+'>',s,count=1,flags=re.I)
 # headings: first H1, demote extras, never skip a level
 state={'prev':0,'h1':False,'stack':[]}
 def head(m):
  lvl=(state['stack'].pop() if '/' in m.group(1) and state['stack'] else int(m.group(2)))
  if not state['h1']: lvl=1; state['h1']=True
  elif lvl==1 and '/' not in m.group(1): lvl=2
  lvl=min(lvl,state['prev']+1) if state['prev'] else lvl
  state['prev']=lvl; state['stack'].append(lvl) if '/' not in m.group(1) else None
  return m.group(1)+str(lvl)+m.group(3)
 s=re.sub(r'(</?h)([1-6])(\b[^>]*>)',head,s,flags=re.I)
 h1=txt((re.search(r'<h1[^>]*>(.*?)</h1>',s,re.I|re.S) or [None,''])[1])
 title=r['title']
 if not title or r['duptitle'] or title.lower() in seen_t:
  cand=(h1+' | Shakil Digital') if h1 else os.path.splitext(os.path.basename(p))[0].replace('-',' ').title()+' | Shakil Digital'
  if cand.lower() not in seen_t: title=cand
 seen_t.add(title.lower())
 desc=r['desc']
 if not desc or r['dupdesc'] or desc.lower() in seen_d:
  cand=((h1 or title)+' - Shakil Digital. Request a Free Audit: info@shakildigitaltech.com.')[:160]
  if cand.lower() not in seen_d: desc=cand
 seen_d.add(desc.lower())
 if re.search(r'<title[^>]*>.*?</title>',s,re.I|re.S): s=re.sub(r'<title[^>]*>.*?</title>','<title>'+html.escape(title)+'</title>',s,count=1,flags=re.I|re.S)
 else: s=re.sub(r'(<head[^>]*>)',r'\1<title>'+html.escape(title)+'</title>',s,count=1,flags=re.I)
 # remove tags we re-insert once (preserve GSC/GTM untouched)
 s=re.sub(r'\s*<meta[^>]+charset[^>]*>','',s,flags=re.I)
 s=re.sub(r'\s*<meta[^>]+name=["\'](?:viewport|description|robots|twitter:[^"\']+)["\'][^>]*>','',s,flags=re.I)
 s=re.sub(r'\s*<meta[^>]+property=["\']og:[^"\']+["\'][^>]*>','',s,flags=re.I)
 s=re.sub(r'\s*<link[^>]+rel=["\'](?:canonical|alternate)["\'][^>]*>','',s,flags=re.I)
 ogimg=''
 m=re.search(r'<img\b[^>]*>',s,re.I)
 if m and attr(m.group(0),'src'): ogimg=attr(m.group(0),'src'); ogimg=ogimg if ogimg.startswith('http') else BASE+'/'+ogimg.lstrip('/')
 robots='noindex,follow' if is404 else 'index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1'
 block=('<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
  '<meta name="description" content="'+html.escape(desc,quote=True)+'">\n'
  '<meta name="robots" content="'+robots+'">\n'
  '<link rel="canonical" href="'+url+'">\n'
  '<link rel="alternate" hreflang="en" href="'+url+'">\n<link rel="alternate" hreflang="x-default" href="'+url+'">\n'
  '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Shakil Digital">\n'
  '<meta property="og:title" content="'+html.escape(title,quote=True)+'">\n<meta property="og:description" content="'+html.escape(desc,quote=True)+'">\n'
  '<meta property="og:url" content="'+url+'">\n'+(('<meta property="og:image" content="'+html.escape(ogimg,quote=True)+'">\n') if ogimg else '')+
  '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="'+html.escape(title,quote=True)+'">\n<meta name="twitter:description" content="'+html.escape(desc,quote=True)+'">\n')
 s=re.sub(r'(<head[^>]*>)',lambda m:m.group(1)+'\n'+block,s,count=1,flags=re.I)
 # fonts: preconnect + swap
 if 'fonts.googleapis.com' in s:
  if 'rel="preconnect" href="https://fonts.googleapis.com"' not in s: s=s.replace(block,block+'<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n',1)
  s=re.sub(r'(fonts\.googleapis\.com/css2\?[^"\']*?)(["\'])',lambda m:m.group(1)+('' if 'display=' in m.group(1) else '&display=swap')+m.group(2),s)
 # internal links -> clean HTTPS URLs
 def href(m):
  q,v=m.group(1),m.group(2)
  v=re.sub(r'^http://(?:www\.)?shakildigitaltech\.com','https://shakildigitaltech.com',v,flags=re.I)
  v=re.sub(r'^(https://shakildigitaltech\.com)?/?index\.html(?=([#?]|$))',lambda x:(x.group(1) or '')+'/',v,flags=re.I)
  v=re.sub(r'^(https://shakildigitaltech\.com/)?([A-Za-z0-9/_-]+)\.html(?=([#?]|$))',lambda x:(x.group(1) or '/')+x.group(2),v)
  return 'href='+q+v+q
 s=re.sub(r'href=(["\'])([^"\']*)\1',href,s,flags=re.I)
 # images: alt, dimensions (CLS), lazy below the fold
 idx={'n':0}
 def img(m):
  tag=m.group(0); idx['n']+=1; src=attr(tag,'src')
  if attr(tag,'alt').strip().lower() in GENERIC: tag=set_attr(tag,'alt',human(src))
  d=dims(src)
  if d and (not attr(tag,'width') or not attr(tag,'height')): tag=set_attr(set_attr(tag,'width',str(d[0])),'height',str(d[1]))
  tag=set_attr(tag,'decoding','async')
  if idx['n']>2: tag=set_attr(tag,'loading','lazy')
  elif not attr(tag,'loading'): tag=set_attr(tag,'loading','eager')
  return tag
 s=re.sub(r'<img\b[^>]*>',img,s,flags=re.I)
 def iframe(m):
  tag=m.group(0); tag=set_attr(tag,'loading','lazy')
  if not attr(tag,'title'): tag=set_attr(tag,'title','Embedded content - Shakil Digital')
  return tag
 s=re.sub(r'<iframe\b[^>]*>',iframe,s,flags=re.I)
 def script(m):
  tag=m.group(0)
  if 'googletagmanager' in tag or re.search(r'\b(?:async|defer)\b',tag,re.I): return tag
  return re.sub(r'>$',' defer>',tag)
 s=re.sub(r'<script\b[^>]*\bsrc=[^>]*>',script,s,flags=re.I)
 s=re.sub(r'<p>Arabic city pages:[^<]*</p>','',s); s=s.replace('</body>','<nav aria-label="Explore Shakil Digital"><h2>Explore Shakil Digital</h2><p><a href="/">Home</a> - <a href="/local-seo">Local SEO</a> - <a href="/website-design">Website Design</a> - <a href="/packages">Packages (USD)</a> - <a href="/free-audit">Free Audit</a> - <a href="/blog">Blog</a> - <a href="/academy/">Academy</a> - <a href="mailto:info@shakildigitaltech.com">info@shakildigitaltech.com</a></p></nav><!--seo-internal-links--></body>',1) if r['internal']<10 and 'seo-internal-links' not in s else s; open(p,'w',encoding='utf-8').write(s)
open('google0fb4b3b1f1f631e3.html','w').write('google-site-verification: google0fb4b3b1f1f631e3.html'); open('google0fb4b3b1f1f631e3 (1).html','w').write('google-site-verification: google0fb4b3b1f1f631e3.html'); open('404.html','w').write('<!DOCTYPE html><html lang="en"><head><title>Page Not Found | Shakil Digital</title></head><body><h1>Page not found</h1><h2>Find what you need</h2><p><a href="/">Home</a> <a href="/free-audit">Free Audit</a> <a href="mailto:info@shakildigitaltech.com">info@shakildigitaltech.com</a></p></body></html>'); files=sorted([f for f in glob.glob('**/*.html',recursive=True) if not f.startswith(('.github/','tools/')) and not os.path.basename(f).startswith('google')])
before=audit(files); seen_t=set(); seen_d=set()
for r in before: fix(r,seen_t,seen_d)
after=audit(files)
for a,b in zip(before,after):
 for k,v in a['preserve'].items(): assert b['preserve'][k]>=v,(a['p'],k)
 assert b['portfolio']>=a['portfolio'],a['p']
indexable=[r for r in after if os.path.basename(r['p'])!='404.html' and not re.match(r'(demo-|.*-demo\.html$)',os.path.basename(r['p']))]
urls='\n'.join('  <url><loc>'+clean(r['p'])+'</loc><lastmod>'+TODAY+'</lastmod></url>' for r in indexable)
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls+'\n</urlset>\n')
bots=['Googlebot','Bingbot','DuckDuckBot','Applebot','Applebot-Extended','GPTBot','OAI-SearchBot','ChatGPT-User','ClaudeBot','Claude-SearchBot','Claude-User','anthropic-ai','PerplexityBot','Perplexity-User','Google-Extended','CCBot','meta-externalagent','Bytespider']
open('robots.txt','w').write('User-agent: *\nAllow: /\n\n'+'\n\n'.join('User-agent: '+b+'\nAllow: /' for b in bots)+'\n\nSitemap: '+BASE+'/sitemap.xml\n')
open('llms.txt','w').write('# Shakil Digital\n\n> English website for Shakil Digital. Prices in USD. Contact: info@shakildigitaltech.com. Free Audit available via the website.\n\n## Pages\n'+'\n'.join('- ['+r['title']+']('+clean(r['p'])+')' for r in indexable)+'\n')
old='tools/seo_fix.py'
if os.path.exists(old):
 x=open(old).read(); x=x.replace('https://johanbuket1-netizen.github.io/shakil-digital-solutions',BASE); open(old,'w').write(x)
b=dict(summary(before)); a=dict(summary(after))
lines=['# SEO foundation audit - '+TODAY,'','Scope: every HTML page in the repository ('+str(len(files))+' pages). Canonical/sitemap/internal links use clean HTTPS URLs (no .html). English (lang=en), USD, Free Audit, slideshow, info@shakildigitaltech.com, GTM and Search Console meta preserved (asserted in script). No rankings, traffic or Core Web Vitals scores are claimed here; measure CWV in PageSpeed Insights/Search Console after deploy.','','| Check | Before | After |','|---|---:|---:|']
lines+=['| '+k+' | '+str(b[k])+' | '+str(a[k])+' |' for k in b]
lines+=['','## Per page (after)','','| Page | Canonical | Title | H1 | Headings | Images/bad alt | Internal links |','|---|---|---|---:|---|---:|---:|']
for r in after: lines.append('| '+r['p']+' | '+clean(r['p'])+' | '+r['title'].replace('|','/')+' | '+str(r['h1'])+' | '+','.join('H'+str(x) for x in r['hs'][:14])+' | '+str(r['imgs'])+'/'+str(r['badalt'])+' | '+str(r['internal'])+' |')
open('SEO_AUDIT.md','w').write('\n'.join(lines)+'\n')
print('\n'.join(lines[:30]))
