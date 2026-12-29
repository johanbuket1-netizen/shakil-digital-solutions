import os, re, glob
BASE='https://shakildigitaltech.com'
changed=[]
# Remove duplicate verification copy, keep the original verification file.
dup='google0fb4b3b1f1f631e3 (1).html'
if os.path.exists(dup) and os.path.exists('google0fb4b3b1f1f631e3.html'):
    os.remove(dup); changed.append(dup+' (removed)')
for path in glob.glob('**/*.html', recursive=True):
    if path.startswith(('.git/','tools/')) or 'google0fb4b3b1f1f631e3' in path: continue
    s=open(path,encoding='utf-8',errors='ignore').read(); o=s
    s=re.sub(r'Johanbuket1@gmail\.com','info@shakildigitaltech.com',s,flags=re.I)
    s=s.replace('+92 346 6205933','+966 50 425 6210').replace('923466205933','966504256210')
    s=re.sub(r'Currency note:[^<]*','All prices are in USD.',s)
    s=s.replace('Transparent pricing in USD, SAR, and AED','Transparent pricing in USD')
    s=re.sub(r'\b[\d,]+\s*SAR\s*[\u00b7\u2022|]\s*Rs\.?\s*[\d,]+\s*[\u00b7\u2022|]\s*(\$[\d,]+)',r'\1',s)
    s=re.sub(r'\bRs\.?\s*[\d,]+\s*[\u00b7\u2022|]\s*(\$[\d,]+)',r'\1',s)
    if os.path.basename(path)=='maintenance-demo.html':
        s=re.sub(r'>\s*[\d,]+\s*(?:SAR|AED|CAD)\s*<','>Contact for pricing<',s)
        s=re.sub(r'<button[^>]*>\s*(?:SAR|AED|CAD|PKR)\s*</button>','',s)
        s=re.sub(r'<option[^>]*>\s*(?:SAR|AED|CAD|PKR)\s*</option>','',s)
    # Dedupe identical appended style/script blocks by id
    for marker in ['site-cleanup.js']:
        pass
    if 'site-cleanup.js' not in s and '</body>' in s:
        s=s.replace('</body>','<script src="/assets/site-cleanup.js?v=10" defer></script>\n</body>',1)
    if s!=o:
        open(path,'w',encoding='utf-8').write(s); changed.append(path)
# Regenerate sitemaps from existing indexable pages: no duplicates, no 404s, include Sheets page.
exclude={'404.html','google0fb4b3b1f1f631e3.html','maintenance-demo.html','calculators-demo.html','demo-cafe-website.html','demo-restaurant-website.html','demo-sheets-dashboard.html','seo-demo.html','links.html'}
urls=[]
for path in sorted(glob.glob('*.html')):
    if path in exclude: continue
    url=BASE+'/' if path=='index.html' else BASE+'/'+path[:-5]
    if url not in urls: urls.append(url)
for path in sorted(glob.glob('academy/**/*.html',recursive=True)):
    if os.path.basename(path)=='index.html':
        url=BASE+'/'+os.path.dirname(path)+'/';
    else:
        url=BASE+'/'+path[:-5]
    if url not in urls: urls.append(url)
assert BASE+'/google-sheets-automation' in urls
assert urls.count(BASE+'/')==1
xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+u+'</loc></url>\n' for u in urls)+'</urlset>\n'
for name in ['sitemap.xml','sitemap-main.xml']:
    open(name,'w',encoding='utf-8').write(xml); changed.append(name)
# robots: single sitemap reference
robots='User-agent: *\nAllow: /\n\nSitemap: '+BASE+'/sitemap.xml\n'
open('robots.txt','w',encoding='utf-8').write(robots); changed.append('robots.txt')
print('Changed:',', '.join(changed))
print('Sitemap URLs:',len(urls))
