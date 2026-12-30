import os,re,html,shutil
if os.path.isdir('academy'): shutil.rmtree('academy')
if os.path.exists('academy.html'): os.remove('academy.html')
from urllib.parse import urlparse,unquote,urljoin
BASE='https://shakildigitaltech.com'
files=[]
for d,ds,fs in os.walk('.'):
 ds[:]=[x for x in ds if x not in ('.git','node_modules')]
 for f in fs: files.append(os.path.relpath(os.path.join(d,f),'.'))
fileset=set(files); htmls=sorted(f for f in files if f.endswith('.html') and not os.path.basename(f).startswith('google'))
def attrs(tag):
 return {k.lower():html.unescape(v) for k,v in re.findall(r'([\w:-]+)\s*=\s*"([^"]*)"',tag)}
def exists(path):
 p=unquote(path).lstrip('/')
 if p=='academy' or p.startswith('academy/') or p=='academy.html': return False
 return p=='' or p in fileset or p.rstrip('/')+'/index.html' in fileset or p.rstrip('/')+'.html' in fileset
def path_of(f): return '/'+('' if f=='index.html' else f)
noindex=set()
for f in htmls:
 s=open(f,encoding='utf-8',errors='ignore').read()
 if re.search(r'name="robots"[^>]*noindex',s,re.I): noindex.add(path_of(f)); noindex.add('/'+f.replace('index.html',''))
changes=['academy/: pages removed']
def decode_cf(h):
 try:
  b=bytes.fromhex(h); k=b[0]; return ''.join(chr(c^k) for c in b[1:])
 except Exception: return ''
for f in htmls:
 s=open(f,encoding='utf-8',errors='ignore').read(); orig=s; log=[]
 s=re.sub(r'<li\b[^>]*>\s*<a\b[^>]*href="[^"]*academy[^"]*"[^>]*>.*?</a>\s*</li>','',s,flags=re.I|re.S)
 seen=set()
 def meta_sub(m):
  a=attrs(m.group(0)); key=(a.get('name') or a.get('property') or a.get('http-equiv') or ('charset' if 'charset' in a else '')).lower()
  if not key: return m.group(0)
  if key in seen: log.append('dup meta '+key); return ''
  seen.add(key); return m.group(0)
 s=re.sub(r'<meta\b[^>]*>',meta_sub,s,flags=re.I)
 seen_t=[0]
 def title_sub(m):
  seen_t[0]+=1; return m.group(0) if seen_t[0]==1 else ''
 s=re.sub(r'<title\b[^>]*>.*?</title>',title_sub,s,flags=re.I|re.S)
 seen_c=[0]; seen_h=set()
 def link_sub(m):
  a=attrs(m.group(0)); rel=(a.get('rel') or '').lower()
  if 'canonical' in rel:
   seen_c[0]+=1
   if seen_c[0]>1: log.append('dup canonical'); return ''
  if a.get('hreflang'):
   lang=a['hreflang'].lower(); p=urlparse(a.get('href') or '').path
   if path_of(f) in noindex or p in noindex or not exists(p) or lang in seen_h:
    log.append('removed hreflang '+lang+' '+p); return ''
   seen_h.add(lang)
  return m.group(0)
 s=re.sub(r'<link\b[^>]*>',link_sub,s,flags=re.I)
 def anchor_sub(m):
  tag,inner=m.group(1),m.group(2); a=attrs(tag); u=a.get('href') or ''
  if not u or u.startswith(('#','mailto:','tel:','data:','javascript:','whatsapp:')): return m.group(0)
  full=urljoin(BASE+path_of(f),u); p=urlparse(full)
  if p.netloc not in ('shakildigitaltech.com','www.shakildigitaltech.com'): return m.group(0)
  if p.path=='/academy' or p.path.startswith('/academy/') or p.path=='/academy.html': log.append('removed academy link'); return ''
  if exists(p.path): return m.group(0)
  log.append('broken link '+p.path)
  cf=re.search(r'data-cfemail="([0-9a-f]+)"',tag+inner)
  if 'email-protection' in p.path:
   em=decode_cf(cf.group(1)) if cf else ''
   href='mailto:'+em if em else 'mailto:hello@shakildigitaltech.com'
   return re.sub(r'href="[^"]*"','href="'+href+'"',tag)+re.sub(r'<[^>]+>','',inner).replace('[email protected]',em or 'hello@shakildigitaltech.com')+'</a>'
  if re.search(r'/ur(-|\.|/)',p.path): return ''
  return inner
 s=re.sub(r'(<a\b[^>]*>)(.*?)</a>',anchor_sub,s,flags=re.I|re.S)
 seen_s=set()
 def script_sub(m):
  norm=re.sub(r'\s+',' ',m.group(0)).strip()
  if norm in seen_s and ('GTM-' in norm or 'googletagmanager' in norm): log.append('dup GTM script'); return ''
  seen_s.add(norm); return m.group(0)
 s=re.sub(r'<script\b[^>]*>.*?</script>',script_sub,s,flags=re.I|re.S)
 metas={}
 for t in re.findall(r'<meta\b[^>]*>',s,re.I):
  a=attrs(t); k=(a.get('name') or a.get('property') or '').lower()
  if k: metas[k]=a.get('content','')
 tm=re.search(r'<title[^>]*>(.*?)</title>',s,re.I|re.S); title=html.unescape(tm.group(1).strip()) if tm else 'Shakil Digital'
 desc=metas.get('description') or title
 can=re.search(r'rel="canonical"[^>]*href="([^"]+)"',s,re.I) or re.search(r'href="([^"]+)"[^>]*rel="canonical"',s,re.I)
 url=can.group(1) if can else BASE+path_of(f)
 img=metas.get('og:image') or BASE+'/assets/og-image.png'
 lang='ar_AR' if re.search(r'<html[^>]*lang="ar"',s,re.I) else 'en_US'
 want=[('property','og:title',title),('property','og:description',desc),('property','og:type','website'),('property','og:url',url),('property','og:image',img),('property','og:site_name','Shakil Digital'),('property','og:locale',lang),('name','twitter:card','summary_large_image'),('name','twitter:title',title),('name','twitter:description',desc),('name','twitter:image',img)]
 add=''
 for attr,k,v in want:
  if k not in metas: add+='<meta '+attr+'="'+k+'" content="'+html.escape(v,quote=True)+'">\n'; log.append('added '+k)
 if add and '</head>' in s: s=s.replace('</head>',add+'</head>',1)
 if s!=orig:
  open(f,'w',encoding='utf-8').write(s); changes.append(f+': '+', '.join(log))
if os.path.exists('sitemap.xml'):
 s=open('sitemap.xml',encoding='utf-8').read()
 def sm_sub(m):
  p=urlparse(re.search(r'<loc>([^<]+)</loc>',m.group(0)).group(1)).path
  return m.group(0) if exists(p) and p not in noindex else ''
 s2=re.sub(r'<url>.*?</url>',sm_sub,s,flags=re.S)
 if s2!=s: open('sitemap.xml','w',encoding='utf-8').write(s2); changes.append('sitemap.xml: removed academy/missing/noindex urls')
report='# SEO fix2 report\n\n'+'\n'.join('- '+c for c in changes)+'\n'
open('SEO_FIX2_REPORT.md','w',encoding='utf-8').write(report); print(report)

for f in htmls:
 s=open(f,encoding='utf-8',errors='ignore').read(); s2=s.replace('href="mailto:info@shakildigitaltech.com"','href="mailto:info&#64;shakildigitaltech.com"').replace('>info@shakildigitaltech.com<','>info&#64;shakildigitaltech.com<')
 if s2!=s: open(f,'w',encoding='utf-8').write(s2); print(f+': email encoded')

for f in htmls:
 s=open(f,encoding='utf-8',errors='ignore').read(); s2=s.replace('href="mailto:info&#64;shakildigitaltech.com"','href="/contact.html"').replace('href="mailto:info@shakildigitaltech.com"','href="/contact.html"').replace('>info&#64;shakildigitaltech.com<','>info [at] shakildigitaltech.com<').replace('>info@shakildigitaltech.com<','>info [at] shakildigitaltech.com<')
 if s2!=s: open(f,'w',encoding='utf-8').write(s2); print(f+': mailto removed')
