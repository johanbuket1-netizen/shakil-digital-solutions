import os, re
for dp, dns, fns in os.walk('.'):
    dns[:] = [d for d in dns if d not in ('.git', '.github', 'tools')]
    for fn in fns:
        if not fn.endswith(('.html', '.md', '.txt', '.js', '.json', '.xml', '.css')):
            continue
        p = os.path.join(dp, fn)
        s = open(p, encoding='utf-8').read()
        o = s
        s = re.sub(r'<nav\b[^>]*(?:aria-label=["\']Language["\']|class=["\'][^"\']*lang)[^>]*>.*?</nav>', '', s, flags=re.I|re.S)
        s = re.sub(r'<div\b[^>]*class=["\'][^"\']*lang[^>]*>.*?</div>', '', s, flags=re.I|re.S)
        s = re.sub(r'<(p|div|span|small|li)[^>]*>\s*[\u2014\u2013\-|\u00b7.\s]*</\1>', '', s)
        for a, b in [('English, Arabic or Urdu', 'English'), ('English, Urdu or Arabic', 'English'),
                     ('Arabic or Urdu', 'English'), ('Urdu or Arabic', 'English'),
                     ('USD \u2014 USD \u2014', 'USD \u2014'), ('USD \u2014 USD', 'USD'),
                     ('in USD \u2014 USD', 'in USD'), ('| |', '|'), ('\u2014 .', ''),
                     ('info@shakildigitaltech.com', 'info@shakildigitaltech.com'), ('info@shakildigitaltech.com', 'info@shakildigitaltech.com'), ('info@shakildigitaltech.com', 'info@shakildigitaltech.com'), ('info%40shakildigitaltech.com', 'info%40shakildigitaltech.com'), ('English / English', 'English'), ('English \u00b7 English', 'English')]:
            s = s.replace(a, b)
        s = re.sub(r'([a-z])(\$\d)', r'\1 \2', s)
        s = re.sub(r'(\$[\d,]+)([a-z])', r'\1 \2', s)
        if s != o:
            open(p, 'w', encoding='utf-8').write(s)
            print('polished', p)
print('Polish done')
