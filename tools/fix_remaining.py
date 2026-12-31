import re, glob

CSS = '''<style id="fix-remaining-v1">
html,body{overflow-x:clip;max-width:100%}
img,video,iframe,table{max-width:100%}
h1,h2,h3,p,li,a,button{overflow-wrap:break-word}
.btn,.button,button{white-space:normal;height:auto;line-height:1.35}
@media(max-width:760px){
 header,.nav{flex-wrap:wrap!important;height:auto!important;min-height:64px}
 header nav,.navlinks{flex-wrap:wrap!important;max-width:100%!important;overflow:visible!important}
 header nav a,.navlinks a{white-space:normal!important}
 body{padding-bottom:104px!important}
 .wa-float{width:52px!important;height:52px!important;right:14px!important;bottom:calc(14px + env(safe-area-inset-bottom))!important;z-index:999}
 .badge{white-space:normal!important;text-align:center}
}
</style>'''

COPY = [
 ("help business get found", "help businesses get found"),
 ("So what is there to fear? DM us now and", "No risk to start - message us on WhatsApp and"),
 ("starter\u2014 the", "starter \u2014 the"),
 ("around$933for", "around $933 for"),
 ("is$249", "is $249"),
 ("honestly:agencies", "honestly: agencies"),
 (": \u00b7 .", "."),
 ("\u00b7 .", "."),
]

changed = []
for path in sorted(glob.glob("*.html")):
    s = open(path, encoding="utf-8").read()
    o = s
    for a, b in COPY:
        s = s.replace(a, b)
    s = re.sub(r"([a-z])\.([A-Z])", r"\1. \2", s)
    s = re.sub(r"([a-z]):([a-z])", r"\1: \2", s)
    s = re.sub(r'href="(https://shakildigitaltech\.com/[a-z0-9-]+)/"', r'href="\1"', s)
    s = re.sub(r'href="(/[a-z0-9-]+)/"', r'href="\1"', s)
    if "fix-remaining-v1" not in s and "</head>" in s:
        s = s.replace("</head>", CSS + "\n</head>", 1)
    if s != o:
        open(path, "w", encoding="utf-8").write(s)
        changed.append(path)

# GitHub Pages serves 404.html for /page/ ; redirect to the canonical no-slash URL.
redir = '''<script>(function(){var p=location.pathname;if(p.length>1&&p.endsWith("/")){location.replace(p.replace(/\/+$/,"")+location.search+location.hash);}})();</script>'''
s = open("404.html", encoding="utf-8").read()
if "location.replace" not in s:
    s = s.replace("<head>", "<head>\n" + redir, 1)
s = s.replace("Page Not Found", "Page Not Found | Shakil Digital")
s = s.replace("The page you are looking for does not exist.", "Sorry, that page could not be found. It may have moved - head back home or message us on WhatsApp and we will point you to the right page.")
open("404.html", "w", encoding="utf-8").write(s)

# Refresh sitemap lastmod so Search Console re-reads it; URLs stay no-slash.
try:
    x = open("sitemap.xml", encoding="utf-8").read()
    x = re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>2027-01-01</lastmod>", x)
    x = re.sub(r"(<loc>https://shakildigitaltech\.com/[a-z0-9-]+)/</loc>", r"\1</loc>", x)
    open("sitemap.xml", "w", encoding="utf-8").write(x)
except FileNotFoundError:
    pass

open("FIX_REMAINING_REPORT.md", "w", encoding="utf-8").write(
    "# Remaining fixes\n\n- Trailing slash: 404.html now redirects /page/ to /page (GitHub Pages has no server redirects); internal links and sitemap normalized to no-slash.\n"
    "- Clipping: injected responsive CSS (nav wrap, no horizontal overflow, WhatsApp float no longer covers content, buttons/badges wrap).\n"
    "- Copy: fixed missing spaces, stray punctuation, footer grammar and 404 copy.\n"
    "- Sitemap: lastmod refreshed to 2027-01-01 for Search Console resubmission.\n\nChanged HTML: " + ", ".join(changed) + "\n")
print("changed", changed)
