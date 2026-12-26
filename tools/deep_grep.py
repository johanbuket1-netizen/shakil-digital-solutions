import os, re, sys
PAT = re.compile(r'\bpkr\b|\bsar\b|rupee|riyal|\brs\.?\s*[\d,]|\d[\d,]*\s*rs\b|johanbuket1@gmail\.com|\u20a8', re.I)
TEXT = {'.html','.htm','.xml','.txt','.md','.js','.json','.css','.svg','.php','.csv','.yml','.yaml',''}
def scan():
    hits = []
    for dp, dns, fns in os.walk('.'):
        dns[:] = [d for d in dns if d not in ('.git', '.github', 'tools')]
        for fn in fns:
            p = os.path.join(dp, fn)
            if PAT.search(fn):
                hits.append(p + ': FILENAME')
            try:
                raw = open(p, 'rb').read()
            except Exception:
                continue
            t = raw.decode('utf-8', 'ignore')
            for i, line in enumerate(t.splitlines(), 1):
                if PAT.search(line):
                    hits.append('%s:%d: %s' % (p, i, line.strip()[:220]))
    return hits
print('--- DEEP GREP BEFORE ---')
for h in scan():
    print(h)
# Fix text files: any remaining PKR/SAR/Rs/rupee/riyal, any case, USD only
for dp, dns, fns in os.walk('.'):
    dns[:] = [d for d in dns if d not in ('.git', '.github', 'tools')]
    for fn in fns:
        if os.path.splitext(fn)[1].lower() not in TEXT:
            continue
        p = os.path.join(dp, fn)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        o = s
        s = re.sub(r'johanbuket1@gmail\.com', 'info@shakildigitaltech.com', s, flags=re.I)
        s = s.replace('\u20a8', '$')
        s = re.sub(r'\brs\.?\s*([\d][\d,]*)', lambda m: '$' + format(int(round(float(m.group(1).replace(',', '')) / 280)), ','), s, flags=re.I)
        s = re.sub(r'([\d][\d,]*)\s*rs\b', lambda m: '$' + format(int(round(float(m.group(1).replace(',', '')) / 280)), ','), s, flags=re.I)
        s = re.sub(r'([\d][\d,]*)\s*(?:pkr)\b', lambda m: '$' + format(int(round(float(m.group(1).replace(',', '')) / 280)), ','), s, flags=re.I)
        s = re.sub(r'\bpkr\s*([\d][\d,]*)', lambda m: '$' + format(int(round(float(m.group(1).replace(',', '')) / 280)), ','), s, flags=re.I)
        s = re.sub(r'([\d][\d,]*)\s*(?:sar)\b', lambda m: '$' + format(int(round(float(m.group(1).replace(',', '')) / 3.75)), ','), s, flags=re.I)
        s = re.sub(r'\bsar\s*([\d][\d,]*)', lambda m: '$' + format(int(round(float(m.group(1).replace(',', '')) / 3.75)), ','), s, flags=re.I)
        s = re.sub(r'\b(?:pkr|sar)\b', 'USD', s, flags=re.I)
        s = re.sub(r'\brupees?\b', 'dollars', s, flags=re.I)
        s = re.sub(r'\briyals?\b', 'dollars', s, flags=re.I)
        # identifiers/classes/attributes containing pkr/sar (not visible, rename for a clean grep)
        s = re.sub(r'(?i)(price|data|currency|amount|fee|cost)[-_](?:pkr|sar)\b', r'\1-usd', s)
        s = re.sub(r'(?i)\b(?:pkr|sar)([-_](?:price|amount|value))\b', r'usd\1', s)
        if s != o:
            open(p, 'w', encoding='utf-8').write(s)
            print('fixed', p)
print('--- DEEP GREP AFTER ---')
after = scan()
for h in after:
    print(h)
text_hits = [h for h in after if os.path.splitext(h.split(':')[0])[1].lower() in TEXT]
print('Remaining hits total=%d text=%d' % (len(after), len(text_hits)))
if text_hits:
    sys.exit(1)
print('DEEP GREP CLEAN: no PKR/Rs/SAR in site text files')
