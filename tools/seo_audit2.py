import os,re,html
from collections import Counter,defaultdict
from urllib.parse import urlparse,unquote,urljoin
ROOT='.'; BASE='https://shakildigitaltech.com'
files=[]
for d,ds,fs in os.walk(ROOT):
 ds[:]=[x for x in ds if x not in ('.git','node_modules')]
 for f in fs: files.append(os.path.relpath(os.path.join(d,f),ROOT))
fileset=set(files)
htmls=sorted([f for f in files if f.endswith('.html')])
def attrs(tag):
 return {k.lower():html.unescape(v) for k,v in re.findall(r'([\w:-]+)\s*=\s*"([^"]*)"',tag)}
def exists(path):
 p=unquote(path).lstrip('/')
 if p=='' : return 'index.html' in fileset
 if p in fileset: return True
 if p.rstrip('/')+'/index.html' in fileset: return True
 if p.rstrip('/')+'.html' in fileset: return True
 return False
out=['# SEO audit2','',f'html files: {len(htmls)}','']
broken=defaultdict(list); pageinfo={}
for f in htmls:
 s=open(f,encoding='utf-8',errors='ignore').read()
 metas=[attrs(t) for t in re.findall(r'<meta\b[^>]*>',s,re.I)]
 names=Counter((m.get('name') or m.get('property') or m.get('http-equiv') or '').lower() for m in metas if (m.get('name') or m.get('property') or m.get('http-equiv')))
 dup={k:v for k,v in names.items() if v>1}
 links=[attrs(t) for t in re.findall(r'<link\b[^>]*>',s,re.I)]
 hre=[(l.get('hreflang'),l.get('href')) for l in links if l.get('hreflang')]
 hdup=[k for k,v in Counter([h[0] for h in hre]).items() if v>1]
 can=[l.get('href') for l in links if 'canonical' in (l.get('rel') or '')]
 robots=[m.get('content') for m in metas if (m.get('name') or '').lower()=='robots']
 og={ (m.get('property') or '').lower() for m in metas}
 tw={ (m.get('name') or '').lower() for m in metas}
 reqog=['og:title','og:description','og:type','og:url','og:image','og:site_name','og:locale']
 reqtw=['twitter:card','twitter:title','twitter:description','twitter:image']
 missog=[x for x in reqog if x not in og]; misstw=[x for x in reqtw if x not in tw]
 titles=len(re.findall(r'<title\b',s,re.I))
 gtm=Counter(re.findall(r'GTM-[A-Z0-9]+',s)); ver=len(re.findall(r'google-site-verification',s)); schema=len(re.findall(r'application/ld\+json',s))
 pageinfo[f]=dict(robots=robots,hre=hre,can=can)
 issues=[]
 if dup: issues.append(f'dupmeta={dup}')
 if hdup: issues.append(f'duphreflang={hdup}')
 if len(can)>1: issues.append(f'canonicals={can}')
 if titles!=1: issues.append(f'titles={titles}')
 if robots: issues.append(f'robots={robots}')
 if hre: issues.append(f'hreflang={hre}')
 if missog: issues.append(f'missingOG={missog}')
 if misstw: issues.append(f'missingTW={misstw}')
 if any(v>2 for v in gtm.values()): issues.append(f'gtm={dict(gtm)}')
 if ver>1: issues.append(f'verification={ver}')
 if issues: out.append(f'- {f}: '+'; '.join(issues)+f' schema={schema}')
 pageurl='/'+('' if f=='index.html' else f)
 for tag in re.findall(r'<(?:a|link|script|img|source|iframe)\b[^>]*>',s,re.I):
  a=attrs(tag); u=a.get('href') or a.get('src')
  if not u or u.startswith(('#','mailto:','tel:','data:','javascript:','whatsapp:')): continue
  full=urljoin(BASE+pageurl,u); p=urlparse(full)
  if p.netloc not in ('shakildigitaltech.com','www.shakildigitaltech.com'): continue
  if not exists(p.path): broken[p.path].append(f)
out+=['','## Broken internal targets']
for k in sorted(broken): out.append(f'- {k} linked from {sorted(set(broken[k]))}')
out+=['','## Hreflang to noindex']
noindex=set()
for f,i in pageinfo.items():
 if any('noindex' in (r or '') for r in i['robots']): noindex.add('/'+('' if f=='index.html' else f)); noindex.add('/'+f.replace('index.html',''))
out.append(f'noindex paths: {sorted(noindex)}')
for f,i in pageinfo.items():
 for lang,href in i['hre']:
  p=urlparse(href or '').path
  if p in noindex: out.append(f'- {f} hreflang {lang} -> {href}')
open('SEO_FIX2_REPORT.md','w',encoding='utf-8').write('\n'.join(out)+'\n')
print('\n'.join(out))
