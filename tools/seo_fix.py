import os,re,glob,html,collections,sys,subprocess,struct
from urllib.parse import urljoin,unquote
BASE='https://johanbuket1-netizen.github.io/shakil-digital-solutions/'
MODE=sys.argv[1] if len(sys.argv)>1 else 'audit'
FILES=sorted(p for p in glob.glob('**/*.html',recursive=True) if not p.startswith('tools/'))
def read(p): return open(p,encoding='utf-8',errors='ignore').read()
def write(p,s): open(p,'w',encoding='utf-8').write(s)
def attr(tag,name):
 m=re.search(name+r'\s*=\s*"([^"]*)"',tag,re.I) or re.search(name+r"\s*=\s*'([^']*)'",tag,re.I) or re.search(name+r'\s*=\s*([^\s>]+)',tag,re.I)
 return html.unescape(m.group(1)) if m else ''
def selfurl(p): return BASE+(p[:-10] if p.endswith('index.html') else p)
def norm(u):
 u=u.split('#')[0]
 return u[:-10] if u.endswith('/index.html') else u
def head(s):
 i=s.lower().find('</head>'); return s[:i] if i>=0 else s[:8000]
def title_of(s):
 m=re.search(r'<title[^>]*>(.*?)</title>',s,re.I|re.S); return html.unescape(m.group(1).strip()) if m else ''
def metas(s): return [attr(t,'content') for t in re.findall(r'<meta\b[^>]*>',head(s),re.I) if attr(t,'name').lower()=='description']
def cans(s): return [attr(t,'href') for t in re.findall(r'<link\b[^>]*>',head(s),re.I) if 'canonical' in attr(t,'rel').lower()]
def hres(s): return [(attr(t,'hreflang').lower(),attr(t,'href')) for t in re.findall(r'<link\b[^>]*>',s,re.I) if 'alternate' in attr(t,'rel').lower() and attr(t,'hreflang')]
def lang_of(p,s):
 m=re.search(r'<html\b[^>]*>',s,re.I); l=attr(m.group(0),'lang').lower().split('-')[0] if m else ''
 if l in ('en','ar','ur'): return l
 b=os.path.basename(p); return 'ar' if b.startswith('ar-') or b=='ar.html' else 'ur' if b.startswith('ur-') or b=='ur.html' else 'en'
def skip(p,s): return os.path.basename(p).startswith('google') and 'google-site-verification' in s or 'noindex' in head(s).lower()
def audit(label):
 d={p:read(p) for p in FILES}; url2p={selfurl(p):p for p in FILES}
 dup=sum(1 for s in d.values() if any(v>1 for v in collections.Counter(k for k,v in hres(s)).values()))
 badcan=sum(1 for p,s in d.items() if not skip(p,s) and cans(s)!=[selfurl(p)])
 noreturn=0; badtarget=0
 for p,s in d.items():
  for k,v in hres(s):
   if k=='x-default': continue
   q=url2p.get(norm(urljoin(selfurl(p),v)))
   if not q: badtarget+=1
   elif not any(norm(urljoin(selfurl(q),vv))==selfurl(p) for kk,vv in hres(d[q])): noreturn+=1
 titles=[(len(title_of(s)),p,title_of(s)) for p,s in d.items() if len(title_of(s))>60]
 ms=[(len(m),p,m) for p,s in d.items() for m in metas(s)]
 mc=collections.Counter(m for _,_,m in ms)
 imgs=sum(1 for s in d.values() for t in re.findall(r'<img\b[^>]*>',s,re.I) if not(attr(t,'width') and attr(t,'height')))
 hs=[]
 for p,s in d.items():
  seq=[int(x) for x in re.findall(r'<h([1-6])\b',s,re.I)]
  if any(seq[i]>seq[i-1]+1 for i in range(1,len(seq))) or seq.count(1)!=1: hs.append((p,seq.count(1),seq[:14]))
 print(label,'files',len(FILES),'hreflang_dup_pages',dup,'bad_canonical',badcan,'no_return',noreturn,'bad_target',badtarget,'meta_multi',sum(1 for s in d.values() if len(metas(s))>1),'meta_missing',sum(1 for p,s in d.items() if not skip(p,s) and not metas(s)),'titles_gt60',len(titles),'meta_gt155',sum(1 for n,_,_ in ms if n>155),'meta_dup_values',sum(1 for v in mc.values() if v>1),'img_no_size',imgs,'heading_issues',len(hs),'gsc_files',sum('google-site-verification' in s for s in d.values()),'gtm_occ',sum(s.count('GTM-') for s in d.values()))
 return d,titles,ms,mc,hs
# ---------- stage 1: hreflang / canonical / duplicate meta ----------
def stage1():
 d={p:read(p) for p in FILES}; url2p={selfurl(p):p for p in FILES}
 parent={p:p for p in FILES}
 def find(x):
  while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
  return x
 def union(a,b):
  a,b=find(a),find(b)
  if a!=b: parent[b]=a
 for p,s in d.items():
  for k,v in hres(s):
   if k in ('en','ar','ur'):
    q=url2p.get(norm(urljoin(selfurl(p),v)))
    if q: union(p,q)
 clusters=collections.defaultdict(list)
 for p in FILES: clusters[find(p)].append(p)
 changed=0
 for p,s in d.items():
  if os.path.basename(p).startswith('google') and 'google-site-verification' in s: continue
  orig=s
  if not skip(p,s):
   members=clusters[find(p)]; bylang={}
   for q in sorted(members,key=lambda q:('en ar ur'.split().index(lang_of(q,d[q])) if lang_of(q,d[q]) in ('en','ar','ur') else 9,q)):
    bylang.setdefault(lang_of(q,d[q]),q)
   tags=['<link rel="canonical" href="'+selfurl(p)+'">']
   if len(members)>1 or hres(s):
    for l in ('en','ar','ur'):
     if l in bylang: tags.append('<link rel="alternate" hreflang="'+l+'" href="'+selfurl(bylang[l])+'">')
    xd=bylang.get('en') or bylang.get('ar') or p
    tags.append('<link rel="alternate" hreflang="x-default" href="'+selfurl(xd)+'">')
   s=re.sub(r'[ \t]*<link\b[^>]*>\s*',lambda m:'' if ('canonical' in attr(m.group(0),'rel').lower() or ('alternate' in attr(m.group(0),'rel').lower() and attr(m.group(0),'hreflang'))) else m.group(0),s,flags=re.I)
   block='\n'.join(tags)+'\n'
   s=re.sub(r'(</title>)',r'\1\n'+block.replace('\\','\\\\'),s,count=1,flags=re.I) if '</title>' in s.lower() else s.replace('</head>',block+'</head>',1)
  # duplicate meta description: keep one (homepage gets crafted copy)
  ms=metas(s)
  if len(ms)>1:
   keep='Local SEO, websites & WhatsApp ordering for restaurants in Saudi Arabia & UAE. Free 10-point Google checkup — see what is missing first.' if p=='index.html' else ms[0]
   seen=[0]
   def repl(m):
    if attr(m.group(0),'name').lower()!='description': return m.group(0)
    seen[0]+=1
    return '<meta name="description" content="'+html.escape(keep,quote=True)+'">' if seen[0]==1 else ''
   s=re.sub(r'<meta\b[^>]*>',repl,s,flags=re.I)
  if s!=orig: write(p,s); changed+=1; print('S1',p)
 if os.path.exists('sitemap.xml'):
  s=read('sitemap.xml'); n=s.replace(BASE+'index.html',BASE).replace('/index.html<','/<').replace('/index.html"','/"')
  if n!=s: write('sitemap.xml',n); print('S1 sitemap.xml index URLs normalised')
 print('stage1 changed',changed)
# ---------- stage 2: titles ----------
REPL=[('Shakil Digital Tech & Solutions','Shakil Digital'),('Shakil Digital Tech and Solutions','Shakil Digital'),('Shakil Digital Tech &amp; Solutions','Shakil Digital'),('Saudi Arabia & UAE','Saudi & UAE'),('Saudi Arabia and UAE','Saudi & UAE'),('United Arab Emirates','UAE'),('Google Business Profile','Google Profile'),('Local SEO Services','Local SEO'),('Website Design & Development','Website Design'),('Web Design & Development','Web Design'),('for Restaurants & Cafes','for Restaurants'),('for Restaurants and Cafes','for Restaurants'),('Restaurants & Cafes','Restaurants'),('Restaurants and Cafes','Restaurants'),('Complete Guide','Guide'),('Step-by-Step Guide','Step Guide'),('Step by Step Guide','Step Guide'),('المملكة العربية السعودية','السعودية'),('الإمارات العربية المتحدة','الإمارات'),('للمطاعم والمقاهي','للمطاعم'),('شكيل ديجيتال تك آند سوليوشنز','شكيل ديجيتال')]
def cut_words(t,n):
 if len(t)<=n: return t
 c=t[:n+1].rsplit(' ',1)[0].rstrip(' ,;:—–-|')
 return c if len(c)>=20 else t[:n].rstrip()
def shorten_title(t):
 t=re.sub(r'\s+',' ',t).strip()
 if len(t)<=60: return t
 for a,b in REPL: t=t.replace(a,b)
 if len(t)<=60: return t
 # keep triple-currency price intact: shorten the part before it
 m=re.search(r'(\d[\d,]*\s*SAR.*)$',t)
 if m and len(m.group(1))<45:
  pre=cut_words(t[:m.start()].rstrip(' —–-|:'),60-len(m.group(1))-3)
  return pre+' — '+m.group(1)
 t=re.sub(r'\s*[|—–-]\s*Shakil Digital\s*$','',t)
 t=re.sub(r'\s*[|—–-]\s*شكيل ديجيتال\s*$','',t)
 if len(t)<=60: return t
 for a,b in [(' in Saudi Arabia',' in Saudi'),(' for Small Businesses',' for Small Business'),(' Small Businesses',' Small Business'),(' and ',' & '),(' with ',' + '),(' Your ',' '),('Best ','')]:
  if len(t)>60: t=t.replace(a,b)
 if len(t)<=60: return t.strip()
 parts=[x.strip() for x in re.split(r'\s*[|—–]\s*',t) if x.strip()]
 if len(parts)>1 and len(parts[0])>=30:
  cand=parts[0]
  if len(cand)<=42: cand=cand+' | Shakil Digital'
  if len(cand)<=60: return cand
  t=parts[0]
 seg=[x.strip() for x in re.split(r'[:;,]',t) if x.strip()]
 if len(seg)>1 and 35<=len(seg[0])<=60: return seg[0]
 return cut_words(t,60)
def stage2():
 changed=0
 for p in FILES:
  s=read(p); old=title_of(s)
  if not old: continue
  new={'index.html':'Local SEO & Websites in Saudi & UAE | Shakil Digital','about.html':'About Shakil Digital | Buraydah, Saudi Arabia'}.get(p,shorten_title(old))
  if new==old: continue
  s=re.sub(r'(<title[^>]*>).*?(</title>)',lambda m:m.group(1)+html.escape(new)+m.group(2),s,count=1,flags=re.I|re.S)
  def og(m):
   tag=m.group(0)
   key=(attr(tag,'property') or attr(tag,'name')).lower()
   if key in ('og:title','twitter:title') and attr(tag,'content')==old:
    return re.sub(r'content\s*=\s*"[^"]*"','content="'+html.escape(new,quote=True)+'"',tag,flags=re.I)
   return tag
  s=re.sub(r'<meta\b[^>]*>',og,s,flags=re.I)
  write(p,s); changed+=1; print('S2',p,len(old),'->',len(new),'|',new)
 print('stage2 changed',changed)
def ensure_meta(p,s,ms): return s if ms or skip(p,s) else re.sub(r'(</title>)',lambda m:m.group(1)+'<meta name="description" content="'+html.escape(shorten_meta(([attr(t,'content') for t in re.findall(r'<meta\b[^>]*>',head(s),re.I) if attr(t,'property').lower()=='og:description'] or [title_of(s)+' — Shakil Digital: local SEO, websites and WhatsApp ordering in Saudi Arabia & UAE.'])[0]),quote=True)+'">',s,count=1,flags=re.I)
def shorten_meta(m):
 m=re.sub(r'\s+',' ',m).strip()
 if len(m)<=155: return m
 for a,b in REPL: m=m.replace(a,b)
 if len(m)<=155: return m
 sents=re.split(r'(?<=[.!؟])\s+',m)
 while len(' '.join(sents))>155 and len(sents)>1:
  # drop a trailing sentence without currency/CTA first
  idx=None
  for i in range(len(sents)-1,0,-1):
   if 'SAR' not in sents[i] and 'WhatsApp' not in sents[i]: idx=i; break
  sents.pop(idx if idx is not None else -1)
 m=' '.join(sents)
 if len(m)<=155: return m
 c=m[:156].rsplit(' ',1)[0]
 for sep in (' — ',' – ','; ',', '):
  if sep in m[:156] and m[:156].rfind(sep)>=105: c=m[:m[:156].rfind(sep)]; break
 return c.rstrip(' ,;:—–-')+'…'
def set_meta(s,new):
 seen=[0]
 def repl(m):
  if attr(m.group(0),'name').lower()!='description': return m.group(0)
  seen[0]+=1
  return '<meta name="description" content="'+html.escape(new,quote=True)+'">' if seen[0]==1 else ''
 return re.sub(r'<meta\b[^>]*>',repl,s,flags=re.I)
def img_dims(path):
 try:
  b=__import__('base64').b64decode(path.split(',',1)[1][:100000]) if path.startswith('data:') else open(path,'rb').read(65536)
 except Exception: return None
 if b[:8]==b'\x89PNG\r\n\x1a\n' and len(b)>24: return struct.unpack('>II',b[16:24])
 if b[:6] in (b'GIF87a',b'GIF89a'): return struct.unpack('<HH',b[6:10])
 if b[:2]==b'\xff\xd8':
  i=2
  while i+9<len(b):
   if b[i]!=0xff: i+=1; continue
   marker=b[i+1]
   if marker in (0xc0,0xc1,0xc2): return struct.unpack('>HH',b[i+7:i+11])[::-1]
   if marker in (0xd8,0xd9) or 0xd0<=marker<=0xd7: i+=2; continue
   i+=2+struct.unpack('>H',b[i+2:i+4])[0]
 if b[:4]==b'RIFF' and b[8:12]==b'WEBP': return (1+int.from_bytes(b[24:27],'little'),1+int.from_bytes(b[27:30],'little')) if b[12:16]==b'VP8X' else (struct.unpack('<H',b[26:28])[0]&0x3fff,struct.unpack('<H',b[28:30])[0]&0x3fff) if b[12:16]==b'VP8 ' else (1+(b[21]|(b[22]&0x3f)<<8),1+((b[22]>>6)|(b[23]<<2)|((b[24]&0xf)<<10))) if b[12:16]==b'VP8L' else None
 if path.lower().endswith('.svg'):
  t=b.decode('utf-8','ignore'); m=re.search(r'viewBox\s*=\s*"[\d.\- ]+?([\d.]+)\s+([\d.]+)"',t)
  if m: return (round(float(m.group(1))),round(float(m.group(2))))
 return None
def stage3():
 changed=0
 for p in FILES:
  s=read(p); orig=s; s=ensure_meta(p,s,metas(s)); ms=metas(s)
  if ms and len(ms[0])>155:
   new=shorten_meta(ms[0]); s=set_meta(s,new); print('S3 meta',p,len(ms[0]),'->',len(new))
  def img(m):
   tag=m.group(0)
   if attr(tag,'width') and attr(tag,'height'): return tag
   src=unquote(attr(tag,'src')).split('?')[0]
   local=src if src.startswith('data:') else src[len(BASE):] if src.startswith(BASE) else os.path.normpath(os.path.join(os.path.dirname(p),src)) if not re.match(r'https?://',src) else ''
   dims=img_dims(local) if local and (local.startswith('data:') or os.path.exists(local)) else None
   if not dims: print('S3 img unknown size',p,src); return tag
   add=''
   if not attr(tag,'width'): add+=' width="%d"'%dims[0]
   if not attr(tag,'height'): add+=' height="%d"'%dims[1]
   print('S3 img',p,src,dims)
   return tag[:-1].rstrip('/')+add+'>' if tag.rstrip().endswith('/>') else tag[:-1]+add+'>'
  s=re.sub(r'<img\b[^>]*>',img,s,flags=re.I)
  if s!=orig: write(p,s); changed+=1
 # duplicate meta descriptions: differentiate later copies
 seen={}
 for p in FILES:
  s=read(p); ms=metas(s)
  if not ms: continue
  if ms[0] not in seen: seen[ms[0]]=p; continue
  suffix=re.split(r'\s*[|—–]\s*',title_of(s))[0].strip()
  suffix=cut_words(suffix,38)
  base=ms[0].rstrip('… .')
  new=cut_words(base,155-len(suffix)-3)+' — '+suffix
  write(p,set_meta(s,new)); changed+=1; print('S3 dup-meta',p,'same as',seen[ms[0]],'->',new)
 print('stage3 changed',changed)
def commit(msg):
 subprocess.run(['git','add','-A'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0: print('no commit:',msg); return False
 subprocess.run(['git','-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com','commit','-m',msg],check=True)
 return True
before=audit('BEFORE')
if MODE=='fix':
 stage1(); c1=commit('Fix hreflang clusters, self-canonicals and duplicate meta description')
 stage2(); c2=commit('Shorten page titles over 60 characters')
 stage3(); c3=commit('Shorten long/duplicate meta descriptions and add image dimensions')
 after=audit('AFTER')
 for n,pp,t in after[1]: print('REMAIN title',n,pp,'|',t)
 for n,pp,m in after[2]:
  if n>155: print('REMAIN meta',n,pp,'|',m)
 for pp,h1,seq in after[4]: print('REMAIN headings',pp,'h1',h1,seq)
 assert sum('google-site-verification' in read(p) for p in FILES)==sum('google-site-verification' in s for s in before[0].values()),'GSC changed'
 assert sum(read(p).count('GTM-') for p in FILES)==sum(s.count('GTM-') for s in before[0].values()),'GTM changed'
 if c1 or c2 or c3:
  subprocess.run(['git','push','origin','HEAD:main'],check=True); print('PUSHED')
else:
 for n,pp,t in before[1]: print('TITLE',n,pp,'|',t)
 for n,pp,m in before[2]:
  if n>155 or before[3][m]>1: print('META',n,'dup',before[3][m],pp,'|',m)
 for pp,h1,seq in before[4]: print('HEADINGS',pp,'h1',h1,seq)
