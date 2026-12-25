import os,re,glob,html,collections,json,sys
BASE='https://johanbuket1-netizen.github.io/shakil-digital-solutions/'
files=sorted(p for p in glob.glob('**/*.html',recursive=True) if not p.startswith('tools/'))
def attr(tag,name):
 m=re.search(name+r'\s*=\s*"([^"]*)"',tag,re.I) or re.search(name+r"\s*=\s*'([^']*)'",tag,re.I) or re.search(name+r'\s*=\s*([^\s>]+)',tag,re.I)
 return html.unescape(m.group(1)) if m else ''
def selfurl(p):
 return BASE+(p[:-10] if p.endswith('index.html') else p)
data={}
for p in files:
 s=open(p,encoding='utf-8',errors='ignore').read()
 head=s[:s.lower().find('</head>')] if '</head>' in s.lower() else s[:8000]
 title=html.unescape(re.search(r'<title[^>]*>(.*?)</title>',s,re.I|re.S).group(1).strip()) if re.search(r'<title[^>]*>(.*?)</title>',s,re.I|re.S) else ''
 metas=[attr(t,'content') for t in re.findall(r'<meta\b[^>]*>',head,re.I) if attr(t,'name').lower()=='description']
 cans=[attr(t,'href') for t in re.findall(r'<link\b[^>]*>',head,re.I) if 'canonical' in attr(t,'rel').lower()]
 hres=[(attr(t,'hreflang'),attr(t,'href')) for t in re.findall(r'<link\b[^>]*>',head,re.I) if 'alternate' in attr(t,'rel').lower() and attr(t,'hreflang')]
 lang=attr(re.search(r'<html\b[^>]*>',s,re.I).group(0),'lang') if re.search(r'<html\b[^>]*>',s,re.I) else ''
 imgs=[t for t in re.findall(r'<img\b[^>]*>',s,re.I) if not(attr(t,'width') and attr(t,'height'))]
 hs=[int(x) for x in re.findall(r'<h([1-6])\b',s,re.I)]
 h2=[re.sub(r'<[^>]+>','',x).strip() for x in re.findall(r'<h2\b[^>]*>(.*?)</h2>',s,re.I|re.S)]
 data[p]=dict(title=title,metas=metas,cans=cans,hres=hres,lang=lang,imgs=imgs,hs=hs,h2=h2,self=selfurl(p),gsc=('google-site-verification' in head),gtm=('GTM-' in s))
print('FILES',len(files),'GSC',sum(d['gsc'] for d in data.values()),'GTM',sum(d['gtm'] for d in data.values()))
for p,d in data.items():
 flags=[]
 c=collections.Counter(k for k,v in d['hres'])
 if any(v>1 for v in c.values()):flags.append('HREFLANG_DUP '+str(d['hres']))
 if d['hres'] and not any(v==d['self'] for k,v in d['hres']):flags.append('HREFLANG_NO_SELF '+str(d['hres'])+' self='+d['self'])
 if len(d['cans'])!=1 or (d['cans'] and d['cans'][0]!=d['self']):flags.append('CANON '+str(d['cans'])+' self='+d['self'])
 if len(d['metas'])!=1:flags.append('META_COUNT '+str(len(d['metas']))+' '+str(d['metas']))
 if flags:print('HIGH',p,d['lang'],' | '.join(flags))
# return links
url2p={d['self']:p for p,d in data.items()}
for p,d in data.items():
 for k,v in d['hres']:
  q=url2p.get(v)
  if q and not any(vv==d['self'] for kk,vv in data[q]['hres']):print('NO_RETURN',p,'->',q,k,v)
  if v not in url2p:print('HREFLANG_TARGET_NOT_CANONICAL_PAGE',p,k,v)
print('---TITLES>60')
for p,d in data.items():
 if len(d['title'])>60:print(len(d['title']),p,'|',d['title'])
print('---META>155 or dup')
mc=collections.Counter(m for d in data.values() for m in d['metas'])
for p,d in data.items():
 for m in d['metas']:
  if len(m)>155 or mc[m]>1:print(len(m),'dup',mc[m],p,'|',m)
print('---IMG_NO_SIZE')
for p,d in data.items():
 for t in d['imgs']:print(p,t[:220])
print('---HEADINGS')
h2c=collections.Counter(x for d in data.values() for x in d['h2'] if x)
for p,d in data.items():
 seq=d['hs'];bad=any(seq[i]>seq[i-1]+1 for i in range(1,len(seq)))
 if bad or seq.count(1)!=1:print(p,'h1',seq.count(1),'seq',seq[:20])
print('DUP_H2',[(k,v) for k,v in h2c.most_common(15) if v>1])
print('LANGS',collections.Counter(d['lang'] for d in data.values()))
