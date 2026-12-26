import os, re, sys, shutil
from datetime import date

ROOT = os.getcwd()
DOMAIN = 'https://shakildigitaltech.com'
OLD = ['https://johanbuket1-netizen.github.io/shakil-digital-solutions',
       'http://johanbuket1-netizen.github.io/shakil-digital-solutions',
       'https://www.shakildigitaltech.com', 'http://www.shakildigitaltech.com',
       'http://shakildigitaltech.com']
NUM = r'[\d][\d,]*(?:\.\d+)?'
RANGE = NUM + r'(?:\s*[\u2013-]\s*' + NUM + r')?'
EXTS = {'.html', '.xml', '.txt', '.md', '.js', '.json', '.css'}
SKIP = {'.git', '.github', 'tools'}

def is_translated(path, text=''):
    parts = path.split(os.sep)
    base = parts[-1].lower()
    if any(p.lower() in ('ar', 'ur', 'arabic', 'urdu') for p in parts[:-1]):
        return True
    if re.match(r'(ar|ur|arabic|urdu)[-_.]', base):
        return True
    if re.search(r'-(ar|ur)\.html$', base):
        return True
    if base.endswith('.html') and re.search(r'<html[^>]*\blang=["\'](ar|ur)\b', text, re.I):
        return True
    return False

def site_files():
    out = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in SKIP]
        for fn in fns:
            if os.path.splitext(fn)[1].lower() in EXTS:
                out.append(os.path.relpath(os.path.join(dp, fn), ROOT))
    return sorted(out)

def money(v, rate):
    return '$' + format(int(round(float(v.replace(',', '')) / rate)), ',')

def conv_range(m, rate):
    a = m.group(1)
    b = m.group(2)
    if b:
        return money(a, rate) + '\u2013' + money(b, rate)[1:]
    return money(a, rate)

def ar_href(href):
    h = href.strip().lower()
    return bool(re.search(r'(^|/)(ar|ur)([-/._?#]|$)', h))

def clean_line(line):
    # Remove redundant SAR/PKR segments when a USD amount is on the same line;
    # otherwise convert at the site's stated rates: 3.75 SAR = $1, Rs 280 = $1.
    has_usd = ('$' in line) or ('USD' in line)
    if has_usd:
        line = re.sub(r'\s*[\u00b7|/]\s*\u2248?\s*' + RANGE + r'\s*(?:SAR|PKR)\b', '', line)
        line = re.sub(r'\u2248\s*' + RANGE + r'\s*(?:SAR|PKR)\b\s*[\u00b7|/]?', '', line)
        line = re.sub(r'\b' + RANGE + r'\s*(?:SAR|PKR)\b\s*[\u00b7|/\u2248]\s*', '', line)
        line = re.sub(r'\b' + RANGE + r'\s*(?:SAR|PKR)\b', '', line)
        line = re.sub(r'\s*[\u00b7|/]\s*\u2248?\s*(?:Rs\.?|PKR|SAR)\s*' + RANGE, '', line)
        line = re.sub(r'\u2248\s*(?:Rs\.?|PKR|SAR)\s*' + RANGE + r'\s*[\u00b7|/]?', '', line)
        line = re.sub(r'\b(?:Rs\.?|PKR|SAR)\s*' + RANGE + r'\s*[\u00b7|/\u2248]\s*', '', line)
        line = re.sub(r'\b(?:Rs\.?|PKR|SAR)\s*' + RANGE, '', line)
    else:
        line = re.sub(r'(' + NUM + r')(?:\s*[\u2013-]\s*(' + NUM + r'))?\s*SAR\b', lambda m: conv_range(m, 3.75), line)
        line = re.sub(r'\bSAR\s*(' + NUM + r')(?:\s*[\u2013-]\s*(' + NUM + r'))?', lambda m: conv_range(m, 3.75), line)
        line = re.sub(r'(' + NUM + r')(?:\s*[\u2013-]\s*(' + NUM + r'))?\s*(?:PKR|Rs\.?)\b', lambda m: conv_range(m, 280), line)
        line = re.sub(r'\b(?:Rs\.?|PKR)\s*(' + NUM + r')(?:\s*[\u2013-]\s*(' + NUM + r'))?', lambda m: conv_range(m, 280), line)
    return line

def transform(s, path):
    for old in OLD:
        s = s.replace(old, DOMAIN)
    # Schema price pairs before line cleanup
    def schema_pair(m):
        rate = 3.75 if m.group(2) == 'SAR' else 280
        val = int(round(float(m.group(4).replace(',', '')) / rate))
        return m.group(1) + 'USD' + m.group(3) + str(val) + m.group(5)
    s = re.sub(r'("priceCurrency"\s*:\s*")(SAR|PKR)("[\s\S]{0,80}?"price"\s*:\s*")([\d,]+(?:\.\d+)?)(")', schema_pair, s)
    def schema_pair2(m):
        rate = 3.75 if m.group(4) == 'SAR' else 280
        val = int(round(float(m.group(2).replace(',', '')) / rate))
        return m.group(1) + str(val) + m.group(3) + 'USD' + m.group(5)
    s = re.sub(r'("price"\s*:\s*")([\d,]+(?:\.\d+)?)("[\s\S]{0,80}?"priceCurrency"\s*:\s*")(SAR|PKR)(")', schema_pair2, s)
    s = re.sub(r'("priceCurrency"\s*:\s*")(?:SAR|PKR)(")', r'\1USD\2', s)
    s = re.sub(r'("currenciesAccepted"\s*:\s*")[^"]*(")', r'\1USD\2', s)
    s = re.sub(r'("inLanguage"\s*:\s*")(?:ar|ur)[^"]*(")', r'\1en\2', s)
    # hreflang ar/ur
    s = re.sub(r'<link[^>]*hreflang=["\'](?:ar|ur)[^>]*>\s*', '', s, flags=re.I)
    # list items / anchors / buttons / options pointing to ar/ur or SAR/PKR toggles
    s = re.sub(r'<li\b[^>]*>(?:(?!</li>).)*?</li>', lambda m: '' if re.search(r'href=["\'][^"\']*(?:^|/)(?:ar|ur)(?:[-/._?#])', m.group(0), re.I) else m.group(0), s, flags=re.I|re.S)
    def anchor(m):
        return '' if ar_href(m.group(1)) else m.group(0)
    s = re.sub(r'<a\b[^>]*href=["\']([^"\']*)["\'][^>]*>.*?</a>', anchor, s, flags=re.I|re.S)
    s = re.sub(r'<(?:button|option)\b[^>]*(?:data-lang|data-language|data-currency|value)=["\'](?:ar|ur|SAR|PKR)["\'][^>]*>.*?</(?:button|option)>', '', s, flags=re.I|re.S)
    s = re.sub(r'\sdata-(?:price-)?(?:sar|pkr)=["\'][^"\']*["\']', '', s, flags=re.I)
    # Exchange-rate notes and currency-list phrases
    s = re.sub(r'\s*\(1 USD = [^)]*\)', '', s)
    s = re.sub(r'1 USD = 3\.75 SAR / Rs 280[^<.]*\.?', '', s)
    for a, b in [
        ('SAR, PKR and USD', 'USD'), ('USD, SAR, PKR', 'USD'), ('USD, SAR and PKR', 'USD'),
        ('SAR / PKR / USD', 'USD'), ('USD / SAR / PKR', 'USD'), ('SAR, PKR & USD', 'USD'),
        ('in three currencies', 'in USD'), ('three currencies', 'USD'),
        ('(Rs / $ prices included)', '(USD prices)'), ('Rs / $ prices', 'USD prices'),
        ('Rs / $', 'USD'), ('SAR and PKR', 'USD'), ('PKR and SAR', 'USD'),
        ('Saudi Riyals', 'US Dollars'), ('Saudi Riyal', 'US Dollar'),
        ('Pakistani Rupees', 'US Dollars'), ('Pakistani Rupee', 'US Dollar'),
        ('English, Arabic and Urdu', 'English'), ('English, Urdu and Arabic', 'English'),
        ('English and Arabic', 'English'), ('English and Urdu', 'English'),
        ('Arabic and Urdu', 'English'), ('Urdu and Arabic', 'English'),
        ('English + Arabic + Urdu', 'English'), ('English + Arabic', 'English'),
        ('English + Urdu', 'English'), ('in Arabic', 'in English'), ('in Urdu', 'in English'),
    ]:
        s = s.replace(a, b)
    s = '\n'.join(clean_line(x) for x in s.split('\n'))
    # Leftover currency words
    s = re.sub(r'\bSAR\b', 'USD', s)
    s = re.sub(r'\bPKR\b', 'USD', s)
    s = re.sub(r'\bRs\.?\b', 'USD', s)
    s = re.sub(r'\briyals\b', 'dollars', s, flags=re.I)
    s = re.sub(r'\brupees\b', 'dollars', s, flags=re.I)
    s = s.replace('USD, USD', 'USD').replace('USD / USD', 'USD').replace('USD and USD', 'USD')
    # Arabic/Urdu script text on English pages
    s = re.sub(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+', '', s)
    s = re.sub(r'\s(?:lang|dir)=["\'](?:ar|ur|rtl)["\']', '', s, flags=re.I)
    # Tidy artefacts
    s = re.sub(r'<(span|small|em|strong)[^>]*>\s*</\1>', '', s)
    s = re.sub(r'\(\s*[\u00b7/\u2248-]?\s*\)', '', s)
    s = re.sub(r'\s*[\u00b7]\s*[\u00b7]\s*', ' \u00b7 ', s)
    s = re.sub(r'\u2248\s*(?=<|\))', '', s)
    s = re.sub(r'[ \t]{2,}', ' ', s)
    # Canonical for HTML pages
    if path.endswith('.html') and not os.path.basename(path).startswith('google') and os.path.basename(path) != '404.html':
        rel = path.replace(os.sep, '/')
        url = DOMAIN + '/' if rel == 'index.html' else DOMAIN + '/' + (rel[:-len('index.html')] if rel.endswith('/index.html') else rel)
        tag = '<link rel="canonical" href="' + url + '">'
        if re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*>', s, re.I):
            s = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>', tag, s, count=1, flags=re.I)
        elif '</title>' in s:
            s = s.replace('</title>', '</title>\n  ' + tag, 1)
        elif '<head>' in s:
            s = s.replace('<head>', '<head>\n  ' + tag, 1)
    return s

def main():
    files = site_files()
    contents = {}
    for f in files:
        try:
            contents[f] = open(f, encoding='utf-8').read()
        except Exception:
            pass
    keep = [f for f in contents if not is_translated(f, contents[f])]
    before_gtm = sum(contents[f].count('GTM-') for f in keep)
    before_gsc = sum(contents[f].count('google-site-verification') for f in keep)
    deleted = []
    for f in files:
        if f in contents and is_translated(f, contents[f]):
            os.remove(f); deleted.append(f)
    for d in ('ar', 'ur'):
        if os.path.isdir(d):
            shutil.rmtree(d)
    changed = []
    for f in keep:
        if f == 'sitemap.xml':
            continue
        new = transform(contents[f], f)
        if f == 'robots.txt':
            new = re.sub(r'(?im)^Sitemap:.*$', 'Sitemap: ' + DOMAIN + '/sitemap.xml', new)
            if 'Sitemap:' not in new:
                new = new.rstrip() + '\nSitemap: ' + DOMAIN + '/sitemap.xml\n'
        if new != contents[f]:
            open(f, 'w', encoding='utf-8').write(new); changed.append(f)
            contents[f] = new
    # Regenerate sitemap from remaining English HTML pages
    urls = []
    for f in sorted(keep):
        if not f.endswith('.html'):
            continue
        base = os.path.basename(f)
        if base == '404.html' or base.startswith('google'):
            continue
        rel = f.replace(os.sep, '/')
        url = DOMAIN + '/' if rel == 'index.html' else DOMAIN + '/' + (rel[:-len('index.html')] if rel.endswith('/index.html') else rel)
        urls.append(url)
    today = date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm += ['  <url>', '    <loc>' + u + '</loc>', '    <lastmod>' + today + '</lastmod>', '  </url>']
    sm.append('</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
    # Verify
    problems = []
    after_gtm = after_gsc = 0
    for f in site_files():
        t = open(f, encoding='utf-8', errors='ignore').read()
        after_gtm += t.count('GTM-'); after_gsc += t.count('google-site-verification')
        if is_translated(f, t):
            problems.append(f + ': translated page remains')
        if re.search(r'[\u0600-\u06FF]', t):
            problems.append(f + ': Arabic/Urdu script remains')
        if re.search(r'hreflang=["\'](ar|ur)', t, re.I):
            problems.append(f + ': ar/ur hreflang remains')
        if re.search(r'href=["\'][^"\']*(?:^|/)(?:ar|ur)(?:[-/._?#])', t, re.I):
            problems.append(f + ': ar/ur link remains')
        if re.search(r'\b(SAR|PKR|Rs)\b', t):
            problems.append(f + ': SAR/PKR/Rs remains')
        if 'github.io/shakil-digital-solutions' in t:
            problems.append(f + ': old github.io URL remains')
    print('Deleted %d translated files' % len(deleted))
    for f in deleted: print('  deleted', f)
    print('Changed %d files; sitemap URLs %d' % (len(changed), len(urls)))
    print('GTM markers before=%d after=%d; GSC meta before=%d after=%d' % (before_gtm, after_gtm, before_gsc, after_gsc))
    if after_gtm < before_gtm or after_gsc < before_gsc:
        problems.append('GTM or Search Console meta count dropped')
    if problems:
        print('PROBLEMS:'); [print(' ', p) for p in problems]
        sys.exit(1)
    print('Verification passed: English only, USD only, canonical domain ' + DOMAIN)

if __name__ == '__main__':
    main()
