import re, glob
p = "assets/site-cleanup.js"
s = open(p, encoding="utf-8").read()
if "fix-remaining-v4" not in s:
    s += """\n/* fix-remaining-v4 */
;(function(){function f(){document.querySelectorAll('a').forEach(function(a){if(/WhatsApp/.test(a.textContent)&&getComputedStyle(a).position==='fixed'){a.style.width='auto';a.style.height='auto';a.style.borderRadius='999px';a.style.padding='10px 14px';a.style.fontSize='14px';}});var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;while(n=w.nextNode()){n.nodeValue=n.nodeValue.replace(/promises\.We/g,'promises. We').replace(/honestly:agencies/g,'honestly: agencies').replace(/around\\$933for/g,'around $933 for').replace(/is\\$249/g,'is $249').replace(/So what is there to fear\\? DM us now and/g,'No risk to start - message us on WhatsApp and').replace(/help business get found/g,'help businesses get found').replace(/:\\s*\u00b7\\s*\./g,'.');}}[600,2000,4000,7000].forEach(function(t){setTimeout(f,t)});})();
"""
open(p, "w", encoding="utf-8").write(s)
for path in glob.glob("*.html"):
    h = open(path, encoding="utf-8").read()
    h2 = re.sub(r"site-cleanup\.js(\?v=\d+)?", "site-cleanup.js?v=6", h)
    if h2 != h:
        open(path, "w", encoding="utf-8").write(h2)
print("done")
