import os, re, sys, zlib, shutil
TEXT = {'.html','.htm','.xml','.txt','.md','.js','.json','.css','.svg','.php','.csv',''}
FILES = []
for dp, dns, fns in os.walk('.'):
    dns[:] = [d for d in dns if d not in ('.git', '.github', 'tools')]
    for fn in fns:
        if os.path.splitext(fn)[1].lower() in TEXT:
            FILES.append(os.path.join(dp, fn))
def counts(label):
    pats = {'PKR': r'\bpkr\b', 'SAR': r'\bsar\b', 'Rs-amount': r'\brs\.?\s*[\d,]', 'old-email': r'johanbuket1@gmail\.com', 'checkup': r'check-?up', 'arabic-script': r'[\u0600-\u06FF]', 'lang-link': r'href=["\'][^"\']*(?:^|/)(?:ar|ur)(?:[-/._?#])', 'blink-pulse': r'blink|live-dot|pulse-dot|status-dot'}
    out = {}
    for k, p in pats.items():
        n = 0
        for f in FILES:
            try:
                n += len(re.findall(p, open(f, encoding='utf-8', errors='ignore').read(), re.I))
            except Exception:
                pass
        out[k] = n
    print(label, out)
    return out
counts('BEFORE')
for p in FILES:
    try:
        s = open(p, encoding='utf-8').read()
    except Exception:
        continue
    o = s
    # Free Checkup -> Free Audit (all case variants)
    s = re.sub(r'FREE (WEBSITE |SEO )?CHECK-?UP', lambda m: 'FREE ' + (m.group(1) or '') + 'AUDIT', s)
    s = re.sub(r'Free (Website |SEO )?Check-?up', lambda m: 'Free ' + (m.group(1) or '') + 'Audit', s)
    s = re.sub(r'free (website |seo )?check-?up', lambda m: 'free ' + (m.group(1) or '') + 'audit', s)
    s = s.replace('CHECKUP','AUDIT').replace('Checkup','Audit').replace('checkup','audit').replace('CHECK-UP','AUDIT').replace('Check-Up','Audit').replace('check-up','audit'); s = re.sub(r'(<a\b[^>]*href=)["\'][^"\']*(?:wa\.me|whatsapp)[^"\']*["\']([^>]*>(?:(?!</a>).)*?Portfolio(?:(?!</a>).)*?</a>)', r'\1"/portfolio.pdf" download\2', s, flags=re.I|re.S); s = re.sub(r'<url>(?:(?!</url>).)*(?:ar-|ur-)(?:(?!</url>).)*</url>', '', s, flags=re.I|re.S); s = re.sub(r'blink|pulse-dot|status-dot', 'dot', s, flags=re.I)
    # Header language containers and Arabic/Urdu links (any href/text/class)
    s = re.sub(r'<(nav|div|ul)\b[^>]*(?:aria-label=["\']Language["\']|class=["\'][^"\']*(?:lang|language)[^"\']*["\'])[^>]*>.*?</\1>', '', s, flags=re.I|re.S)
    def bad_anchor(m):
        whole, attrs, inner = m.group(0), m.group(1), m.group(2)
        text = re.sub(r'<[^>]+>', ' ', inner).strip()
        if re.search(r'[\u0600-\u06FF]', inner):
            return ''
        if re.search(r'href=["\'][^"\']*(?:^|/)(?:ar|ur)(?:[-/._?#])', attrs, re.I):
            return ''
        if re.fullmatch(r'(?i)arabic|urdu|ar|ur|en\s*\|\s*ar|english\s*\|\s*arabic', text):
            return ''
        if re.search(r'class=["\'][^"\']*(?:lang|arabic|urdu)', attrs, re.I):
            return ''
        return whole
    s = re.sub(r'<li\b[^>]*>(?:(?!</li>).)*?</li>', lambda m: '' if re.search(r'[\u0600-\u06FF]|href=["\'][^"\']*(?:^|/)(?:ar|ur)(?:[-/._?#])|>(?:\s*)(?:Arabic|Urdu|AR|UR)(?:\s*)<', m.group(0), re.I) else m.group(0), s, flags=re.I|re.S)
    s = re.sub(r'<a\b([^>]*)>(.*?)</a>', bad_anchor, s, flags=re.I|re.S)
    # Live green blinking buttons/badges/dots
    s = re.sub(r'<(a|button|div|span)\b[^>]*(?:class|id)=["\'][^"\']*(?:live-dot|live-badge|live-btn|blink|pulse-dot|status-dot|online-dot|green-dot|blinking)[^"\']*["\'][^>]*>.*?</\1>', '', s, flags=re.I|re.S)
    s = re.sub(r'<(span|div|button)\b[^>]*>\s*[\u25cf\u2022]?\s*LIVE\s*</\1>', '', s, flags=re.I)
    # Remove blinking/pulse CSS keyframes and rules
    s = re.sub(r'@keyframes\s+[\w-]*(?:blink|pulse|live)[\w-]*\s*\{(?:[^{}]|\{[^{}]*\})*\}', '', s, flags=re.I)
    s = re.sub(r'[^{}]*\.(?:live-dot|live-badge|blink|pulse-dot|status-dot|online-dot|green-dot)[^{}]*\{[^{}]*\}', '', s, flags=re.I)
    s = re.sub(r'animation\s*:[^;}]*?(?:blink|pulse|live-dot)[^;}]*;?', '', s, flags=re.I)
    if s != o:
        open(p, 'w', encoding='utf-8').write(s)
        print('fixed', p)
os.path.exists('free-checkup.html') and os.rename('free-checkup.html', 'free-audit.html'); os.path.exists('academy/academy-portfolio.pdf') and shutil.copy('academy/academy-portfolio.pdf', 'portfolio.pdf'); print('portfolio.pdf exists', os.path.exists('portfolio.pdf'), 'free-audit exists', os.path.exists('free-audit.html')); after = counts('AFTER')
# PDF text check (decompressed streams)
for dp, dns, fns in os.walk('.'):
    dns[:] = [d for d in dns if d not in ('.git', '.github', 'tools')]
    for fn in fns:
        if fn.lower().endswith('.pdf'):
            raw = open(os.path.join(dp, fn), 'rb').read()
            txt = raw.decode('latin-1', 'ignore')
            for m in re.finditer(rb'stream\r?\n(.*?)\r?\nendstream', raw, re.S):
                try:
                    txt += zlib.decompress(m.group(1)).decode('latin-1', 'ignore')
                except Exception:
                    pass
            hits = re.findall(r'.{0,40}(?:PKR|\bSAR\b|Rs\.?\s*[\d,]|check-?up|johanbuket1@gmail\.com).{0,40}', txt, re.I)
            print('PDF', os.path.join(dp, fn), 'hits', len(hits), hits[:5])
bad = {k: v for k, v in after.items() if v}
if bad:
    print('REMAINING', bad)
    sys.exit(1)
print('FIX2 CLEAN')
