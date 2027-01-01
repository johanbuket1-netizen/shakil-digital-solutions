(function(){function fixTrust(){document.querySelectorAll('a[href*="about.html"]').forEach(function(a){a.href='/about'});document.querySelectorAll('a[href*="privacy"]').forEach(function(a){a.href='/privacy-policy'});}fixTrust();new MutationObserver(fixTrust).observe(document.documentElement,{childList:true,subtree:true});})();/* Site cleanup v3: dedupe, USD-only, consistent nav, header/label/contrast fixes. Preserves slideshow, schema, GTM and verification markup. */
(function(){
var css='header,.site-header{flex-wrap:nowrap!important}header nav,.navlinks,.nav-links{flex-wrap:nowrap!important;gap:14px!important}header nav a,.navlinks a{white-space:nowrap}@media(max-width:1280px){header nav a,.navlinks a{font-size:14px!important}header nav,.navlinks{gap:10px!important}}@media(min-width:901px){.menu-btn,.hamburger,.nav-toggle{display:none!important}}@media(max-width:900px){header,.site-header{flex-wrap:wrap!important}header nav,.navlinks{flex-wrap:wrap!important}}.badge,.label,.tag,.pill,[class*=badge],[class*=label]{white-space:normal!important;height:auto!important;max-height:none!important;overflow:visible!important;line-height:1.35!important}.meta,.muted,small{color:#334155!important}.pricing-grid,.packages-grid,.package-grid,.cards,.grid{align-items:stretch!important}.card,.package-card,.pricing-card{display:flex!important;flex-direction:column!important;height:auto}.card .btn,.package-card .btn,.pricing-card .btn,.card a[class*=btn]{margin-top:auto!important}.slide-prev,.slide-next,.slideshow-prev,.slideshow-next,.prev,.next,[aria-label="Previous slide"],[aria-label="Next slide"],.hs-prev,.hs-next{background:#064e3b!important;color:#fff!important;border:2px solid #fff!important;opacity:1!important;z-index:50!important;min-width:44px;min-height:44px}a{color:#065f46}footer a{color:inherit}.clean-header{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:16px 5%;background:#0b2a4a}.clean-header a{color:#fff!important;margin-right:14px;text-decoration:none}.card{padding-bottom:28px!important}';
var st=document.createElement('style');st.id='site-cleanup-style';st.textContent=css;document.head.appendChild(st);
var NAV=[['Home','/'],['Services','/#services'],['Packages','/packages'],['Sheets','/google-sheets-automation'],['Blog','/blog'],['About','/about'],['Contact','/#contact']];
function fixText(s){
 if(/Currency note:/i.test(s))return 'All prices are in USD.';
 if(/SAR\s*&\s*AED figures/i.test(s))return 'Prices are one-time setup unless stated. All prices are in USD. Final scope confirmed on WhatsApp before you pay.';
 s=s.replace(/Johanbuket1@gmail\.com/gi,'info@shakildigitaltech.com');
 s=s.replace(/\+92\s*346\s*6205933/g,'+966 50 425 6210');
 s=s.replace(/Transparent pricing in USD, SAR, and AED/gi,'Transparent pricing in USD');
 s=s.replace(/\(USD\s*\/\s*SAR\s*\/\s*AED\)/gi,'(USD)');
 s=s.replace(/\s*\(\s*~?[\d,]+\s*(?:SAR|AED|CAD|PKR)\s*\/\s*~?[\d,]+\s*(?:SAR|AED|CAD|PKR)\s*\)/gi,'');
 s=s.replace(/\s*[\u00b7\u2022|]\s*~?[\d,]+\s*(?:SAR|AED|CAD|PKR)/gi,'');
 s=s.replace(/Rs\.?\s*[\d,]+\s*\/\s*(\$[\d,]+)/gi,'$1');
 s=s.replace(/^\s*[\d,]+\s*(?:SAR|AED|CAD|PKR)\s*$/i,'');
 s=s.replace(/\b[\d,]+\s*(?:SAR|AED|CAD|PKR)\b/gi,'Contact for pricing');
 s=s.replace(/\b(?:SAR|AED|CAD|PKR)\s*[\/\u2022|]\s*USD\b/gi,'USD');
 s=s.replace(/Contact for pricing\s*\/\s*(?:mo|month|year)/gi,'Contact for pricing');s=s.replace(/or\s+Contact for pricing/gi,'');s=s.replace(/WhatsApp \(Pakistan\):/gi,'');s=s.replace(/WhatsApp \(Saudi Arabia\):/gi,'WhatsApp:');return s;}
function clean(){
 document.querySelectorAll('a[href*="923466205933"]').forEach(function(a){a.href='https://wa.me/966504256210';});
 document.querySelectorAll('a[href^="mailto:Johanbuket1" i]').forEach(function(a){a.href='mailto:info@shakildigitaltech.com';});
 var walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);var nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
 nodes.forEach(function(n){if(n.parentElement&&/SCRIPT|STYLE/.test(n.parentElement.tagName))return;var v=fixText(n.nodeValue);if(v!==n.nodeValue)n.nodeValue=v;});
 document.querySelectorAll('button,option').forEach(function(el){var t=el.textContent.trim();if(/^(SAR|AED|CAD|PKR|Rs\.?)$/i.test(t)||el.classList.contains('region-btn'))el.remove();});
 document.querySelectorAll('header').forEach(function(h,i){if(i>0)h.remove();});
 document.querySelectorAll('footer').forEach(function(f,i){if(i>0)f.remove();});
 document.querySelectorAll('header nav[aria-label="About and Privacy"]').forEach(function(n){n.remove();});
 if(window.innerWidth>900){document.querySelectorAll('button').forEach(function(b){if(b.textContent.trim()==='Menu')b.style.display='none';});}
 var nav=document.querySelector('header nav,header .navlinks,header .nav-links');
 if(nav&&!nav.dataset.cleanNav){nav.dataset.cleanNav='1';nav.innerHTML=NAV.map(function(x){return '<a href="'+x[1]+'">'+x[0]+'</a>';}).join('');}
 if(!nav&&!document.querySelector('.clean-header')){var h=document.createElement('header');h.className='clean-header';h.innerHTML='<a href="/" style="font-weight:800">Shakil Digital</a><nav>'+NAV.map(function(x){return '<a href="'+x[1]+'">'+x[0]+'</a>';}).join('')+'</nav>';document.body.insertBefore(h,document.body.firstChild);}
 var th=[].filter.call(document.querySelectorAll('h2'),function(h){return /ready-made templates/i.test(h.textContent);});if(th.length>1){var ds=th[0];while(ds.parentElement&&ds.parentElement.querySelectorAll('h2').length===1)ds=ds.parentElement;ds.remove();}var hs={};document.querySelectorAll('h3').forEach(function(h){if(!/Buy/.test((h.closest('article')||h.parentElement||h).textContent))return;var t=h.textContent.trim().toLowerCase().replace('restaurant ','').replace('complete google sheets bundle','complete bundle');if(hs[t]){var c=hs[t];while(c.parentElement&&c.parentElement.querySelectorAll('h3').length===1)c=c.parentElement;c.remove();}else hs[t]=h;});var tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);var tn;while(tn=tw.nextNode()){if(tn.textContent.trim()===':')tn.textContent='';}var pl={};document.querySelectorAll('a').forEach(function(a){var k=a.href+'|'+a.textContent.trim();if(pl[k]&&(pl[k].parentElement===a.parentElement||(a.closest('footer')&&pl[k].closest('footer'))))a.remove();else pl[k]=a;});var seen={};document.querySelectorAll('section h2,article h2').forEach(function(h){var t=h.textContent.trim().toLowerCase().replace('restaurant ','').replace('complete google sheets bundle','complete bundle');if(!t)return;var sec=h.closest('section,article');if(seen[t]&&sec&&sec!==seen[t])sec.remove();else seen[t]=sec;});
 document.querySelectorAll('button').forEach(function(b){var t=b.textContent.trim();if(t==='\u2039'||t==='<')b.setAttribute('aria-label','Previous slide');if(t==='\u203a'||t==='>')b.setAttribute('aria-label','Next slide');});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',clean);else clean();
[300,800,1500,3000,6000,10000].forEach(function(ms){setTimeout(clean,ms);});
var timer;new MutationObserver(function(){clearTimeout(timer);timer=setTimeout(clean,250);}).observe(document.documentElement,{childList:true,subtree:true});
})();
/* Fix: Pricing link, USD-only currency, mobile nav/menu */
(function(){
var css='@media(max-width:1100px){html,body{overflow-x:hidden!important}header,.site-header,.clean-header{flex-wrap:wrap!important;max-width:100vw;box-sizing:border-box}header nav,.navlinks,.nav-links,.clean-header nav{display:flex!important;width:100%!important;flex-wrap:wrap!important;white-space:normal!important;gap:8px 14px!important;max-width:100%}header nav a,.clean-header nav a{white-space:nowrap}img,video{max-width:100%!important;height:auto}nav{max-height:calc(100dvh - 120px)!important;overflow-y:auto!important;box-sizing:border-box}[class*=menu],[class*=drawer],[class*=panel]{padding-bottom:96px}}';
var st=document.createElement('style');st.id='pricing-currency-mobile-fix';st.textContent=css;document.head.appendChild(st);
function fixText(s){
if(!/Rs|SAR|AED|CAD|PKR|Contact for pricing/i.test(s))return s;
var o=s;
s=s.replace(/\s*\/\s*Contact for pricing/gi,'');
s=s.replace(/\s*\/\s*(?:Rs\.?|PKR|SAR|AED|CAD)\s*[\d,]+/gi,'');
s=s.replace(/\s*\/\s*[\d,]+\s*(?:SAR|AED|CAD|PKR)\b/gi,'');
s=s.replace(/Rs\.?\s*[\d,]+\s*\/\s*(\$[\d,]+)/gi,'$1');
if(/\$\s*[\d,]/.test(s)){s=s.replace(/\s*\/?\s*Rs\.?\s*[\d,]+/gi,'');s=s.replace(/\s*\/?\s*[\d,]+\s*(?:SAR|AED|CAD|PKR)\b/gi,'');s=s.replace(/\s*\/\s*Contact for pricing/gi,'');}
s=s.replace(/\s+\/\s*$/,'').replace(/^\s*\/\s+/,'').replace(/\s{2,}/g,' ');
return s.trim()?s:o;
}
function fix(){
document.querySelectorAll('a[href]').forEach(function(a){var h=a.getAttribute('href')||'';if(h.indexOf('/shakil-digital-solutions/')>-1){a.setAttribute('href',h.replace('/shakil-digital-solutions/','/'));}});
if(!document.body)return;
var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),ns=[];while(w.nextNode())ns.push(w.currentNode);
ns.forEach(function(n){if(n.parentElement&&/SCRIPT|STYLE|TEXTAREA/.test(n.parentElement.tagName))return;var v=fixText(n.nodeValue);if(v!==n.nodeValue)n.nodeValue=v;});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',fix);else fix();
[300,1000,2500,5000].forEach(function(ms){setTimeout(fix,ms);});
var t;new MutationObserver(function(){clearTimeout(t);t=setTimeout(fix,200);}).observe(document.documentElement,{childList:true,subtree:true});
})();

/* fix-remaining-v2: copy + clipping */
;(function(){function f(){document.querySelectorAll('a').forEach(function(a){if(/WhatsApp/.test(a.textContent)&&getComputedStyle(a).position==='fixed'){a.style.padding='10px 14px';a.style.fontSize='14px';a.style.maxWidth='calc(100vw - 28px)';}});if(document.body)document.body.style.paddingBottom='110px';var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;while(n=w.nextNode()){n.nodeValue=n.nodeValue.replace(/:\s*·\s*\./g,'.').replace(/help businesses get found/g,'help businesses get found');}}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(f,400)});else setTimeout(f,400);})();

/* fix-remaining-v3 */
;(function(){function f(){document.querySelectorAll('a').forEach(function(a){if(/WhatsApp/.test(a.textContent)&&getComputedStyle(a).position==='fixed'){a.style.padding='10px 14px';a.style.fontSize='14px';}});if(document.body)document.body.style.paddingBottom='110px';var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;while(n=w.nextNode()){n.nodeValue=n.nodeValue.replace(/:\s*·\s*\./g,'.').replace(/help business get found/g,'help businesses get found');}}[500,1800,3500,6500].forEach(function(t){setTimeout(f,t)});})();

/* fix-remaining-v4 */
;(function(){function f(){document.querySelectorAll('a').forEach(function(a){if(/WhatsApp/.test(a.textContent)&&getComputedStyle(a).position==='fixed'){a.style.width='auto';a.style.height='auto';a.style.borderRadius='999px';a.style.padding='10px 14px';a.style.fontSize='14px';}});var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;while(n=w.nextNode()){n.nodeValue=n.nodeValue.replace(/promises\.We/g,'promises. We').replace(/honestly:agencies/g,'honestly: agencies').replace(/around\$933for/g,'around $933 for').replace(/is\$249/g,'is $249').replace(/So what is there to fear\? DM us now and/g,'No risk to start - message us on WhatsApp and').replace(/help business get found/g,'help businesses get found').replace(/:\s*·\s*\./g,'.');}}[600,2000,4000,7000].forEach(function(t){setTimeout(f,t)});})();
/* mobile-header-compact-v1 */
;(function(){
var css='@media(max-width:900px){'
+'header.sd-compact{position:sticky!important;top:0!important;z-index:1000!important}'
+'header.sd-compact .nav,header.sd-compact>.container{flex-wrap:nowrap!important;gap:10px!important;align-items:center!important;padding-top:8px!important;padding-bottom:8px!important}'
+'header.sd-compact.clean-header{display:flex!important;flex-wrap:nowrap!important;gap:10px!important;align-items:center!important;padding:8px 16px!important}'
+'header.sd-compact .brand{flex:0 1 auto!important;min-width:0!important;gap:8px!important}'
+'header.sd-compact .brand img{width:38px!important;height:38px!important}'
+'header.sd-compact .brand-text{font-size:.95rem!important;white-space:nowrap!important}'
+'header.sd-compact .brand small,header.sd-compact .brand-text small{display:none!important}'
+'header.sd-compact nav,header.sd-compact .navlinks,header.sd-compact .nav-links{display:none!important;position:absolute!important;top:100%!important;left:0!important;right:0!important;width:auto!important;flex-direction:column!important;flex-wrap:nowrap!important;align-items:stretch!important;gap:0!important;background:#0b2a4a!important;padding:8px 20px 14px!important;box-shadow:0 14px 24px rgba(0,0,0,.28)!important;z-index:999!important}'
+'header.sd-compact.sd-menu-open nav,header.sd-compact.sd-menu-open .navlinks,header.sd-compact.sd-menu-open .nav-links{display:flex!important}'
+'header.sd-compact nav a{padding:11px 2px!important;border-bottom:1px solid rgba(255,255,255,.14)!important;font-size:1rem!important}'
+'header.sd-compact .cta-wrap{flex:0 0 auto!important;gap:8px!important;margin-left:auto!important}'
+'header.sd-compact .cta-wrap .btn,header.sd-compact .clean-cta{padding:.5rem .75rem!important;font-size:.85rem!important;white-space:nowrap!important}'
+'header.sd-compact .menu-btn,header.sd-compact .sd-menu-btn{display:inline-flex!important;align-items:center!important;padding:.5rem .75rem!important;font-size:.85rem!important;white-space:nowrap!important}'
+'header.sd-compact .clean-cta{margin-left:auto!important}'
+'}'
+'@media(max-width:520px){header.sd-compact .brand-text{display:none!important}}';
var st=document.createElement('style');st.id='mobile-header-compact-v1';st.textContent=css;(document.head||document.documentElement).appendChild(st);
function init(){
var h=document.querySelector('header');if(!h)return;
h.classList.add('sd-compact');
var nav=h.querySelector('nav,.navlinks,.nav-links');
var btn=null;
h.querySelectorAll('button').forEach(function(b){if(!btn&&/menu|close/i.test(b.textContent))btn=b;});
if(!btn)btn=h.querySelector('.menu-btn,.hamburger,.nav-toggle');
if(!btn&&nav){btn=document.createElement('button');btn.type='button';btn.className='menu-btn sd-menu-btn';btn.textContent='Menu';h.appendChild(btn);}
if(!btn||btn.dataset.sdMenu)return;
btn.dataset.sdMenu='1';btn.removeAttribute('onclick');btn.onclick=null;
btn.setAttribute('aria-expanded','false');
if(nav&&!nav.id)nav.id='sd-mobile-nav';
if(nav)btn.setAttribute('aria-controls',nav.id);
btn.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();var open=h.classList.toggle('sd-menu-open');btn.setAttribute('aria-expanded',open?'true':'false');btn.textContent=open?'Close':'Menu';});
if(nav)nav.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){h.classList.remove('sd-menu-open');btn.setAttribute('aria-expanded','false');btn.textContent='Menu';});});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){h.classList.remove('sd-menu-open');btn.setAttribute('aria-expanded','false');btn.textContent='Menu';}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
[300,1000,2500,5000].forEach(function(ms){setTimeout(init,ms);});
})();
/* mobile-header-compact-v2: nav element is the header bar on main pages; only .navlinks is the dropdown */
;(function(){
var css='@media(max-width:900px){'
+'header.sd-compact:not(.clean-header)>nav{display:flex!important;position:static!important;flex-direction:row!important;flex-wrap:nowrap!important;align-items:center!important;gap:10px!important;width:auto!important;background:transparent!important;padding-top:8px!important;padding-bottom:8px!important;box-shadow:none!important}'
+'header.sd-compact:not(.clean-header)>nav a{border-bottom:0!important}'
+'header.sd-compact .navlinks a,header.sd-compact.clean-header nav a{padding:11px 2px!important;border-bottom:1px solid rgba(255,255,255,.14)!important;font-size:1rem!important}'
+'header.sd-compact .brand span{display:none!important}'
+'header.sd-compact .brand b{font-size:.95rem!important;white-space:nowrap!important}'
+'header.sd-compact>nav>.btn{padding:.5rem .75rem!important;font-size:.85rem!important;white-space:nowrap!important;margin-left:auto!important}'
+'header.sd-compact button{padding:.5rem .75rem!important;font-size:.85rem!important;white-space:nowrap!important}'
+'}'
+'@media(max-width:520px){header.sd-compact .brand b{display:none!important}}';
var st=document.createElement('style');st.id='mobile-header-compact-v2';st.textContent=css;(document.head||document.documentElement).appendChild(st);
function fix(){var h=document.querySelector('header');if(!h)return;var links=h.querySelector('.navlinks,.nav-links');var btn=null;h.querySelectorAll('button').forEach(function(b){if(!btn&&/menu|close/i.test(b.textContent))btn=b;});if(links&&btn){if(!links.id)links.id='sd-mobile-links';btn.setAttribute('aria-controls',links.id);}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',fix);else fix();
[300,1000,2500,5000].forEach(function(ms){setTimeout(fix,ms);});
})();
