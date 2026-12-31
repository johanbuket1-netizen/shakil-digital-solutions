import re, glob
p = "assets/site-cleanup.js"
s = open(p, encoding="utf-8").read()
s = s.replace("help business get found", "help businesses get found")
if "fix-remaining-v2" not in s:
    s += """\n/* fix-remaining-v2: copy + clipping */
;(function(){function f(){document.querySelectorAll('a').forEach(function(a){if(/WhatsApp/.test(a.textContent)&&getComputedStyle(a).position==='fixed'){a.style.padding='10px 14px';a.style.fontSize='14px';a.style.maxWidth='calc(100vw - 28px)';}});if(document.body)document.body.style.paddingBottom='110px';var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;while(n=w.nextNode()){n.nodeValue=n.nodeValue.replace(/:\\s*\u00b7\\s*\./g,'.').replace(/help business get found/g,'help businesses get found');}}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(f,400)});else setTimeout(f,400);})();
"""
open(p, "w", encoding="utf-8").write(s)
for path in glob.glob("*.html"):
    h = open(path, encoding="utf-8").read()
    h2 = re.sub(r"site-cleanup\.js(\?v=\d+)?", "site-cleanup.js?v=4", h)
    if h2 != h:
        open(path, "w", encoding="utf-8").write(h2)
print("done")
